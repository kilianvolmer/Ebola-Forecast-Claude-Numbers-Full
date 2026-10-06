#!/usr/bin/env python3
"""
Turning-point / regime-probability EVIDENCE pass -- DRC, 2026 Bundibugyo EVD outbreak.

forecast_date : 2026-10-06
cutoff        : 2026-10-06T01:00Z
series        : data/processed/DRC_numerical_data_daily.csv  (the ONLY source of
                current-outbreak case/death figures)

This script computes, for new reported confirmed cases and new confirmed deaths:

  * a provenance / monotonicity / gap audit of the cumulative series
  * de-spiking diagnostics (symmetric +-5-day median, x2 threshold)
  * reconstruction-free weekly blocks (differences of dated cumulative values)
  * span arithmetic (1/2/3/4-week log growth) and log-linear block slopes
  * the robust reference growth `d_ref` (median of seven views)
  * OLS-on-logs and Poisson-GLM growth ladders with quasi-Poisson dispersion
  * Wallinga-Lipsitch R from r, and Cori instantaneous Rt with CDC MMWR classes
  * binary-segmentation change-point search with Bonferroni-corrected F-tests
  * overdispersed week / fortnight tests and a runs test
  * a within-week droop (right-truncation) test and a day-of-week audit
  * death deficit against the lagged case rate; unresolved-pool / recovery read
  * scoring of the 2026-09-29 prior forecast against what has since been reported

It writes a machine-readable blob to
`reasoning/code/_turning_point_evidence_2026-10-06.json`, consumed by
`reasoning/code/turning_point_forecast_2026-10-06.py`.

Nothing here is a forecast. No operational biological or clinical detail is used.
"""

import csv
import json
import math
import os
from datetime import date, timedelta

import numpy as np
from scipy import stats

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
META = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily_metadata.json")
OUT = os.path.join(ROOT, "reasoning/code/_turning_point_evidence_2026-10-06.json")

FORECAST_DATE = date(2026, 10, 6)
CUTOFF_NOTE = "2026-10-06T01:00Z"

# ---------------------------------------------------------------- generation interval
# EVD serial interval ~ generation interval, gamma, mean 15.3 d, SD 9.3 d
# (WHO Ebola Response Team, NEJM 2014).  Used unchanged in every prior run in this
# repository so the Rt series stays comparable across runs.
GI_MEAN, GI_SD = 15.3, 9.3
GI_SHAPE = (GI_MEAN / GI_SD) ** 2            # a = 2.7066
GI_RATE = GI_MEAN / (GI_SD ** 2)             # b = 0.17691 / day

CORI_WINDOW = 14          # sliding window for the Cori Rt, days
CORI_PRIOR_SHAPE = 1.0    # Gamma(1, 5) prior on R, as in EpiEstim's default
CORI_PRIOR_SCALE = 5.0


# ================================================================= load + audit
def load_series():
    rows = list(csv.DictReader(open(SERIES)))
    cases, deaths, recov, iso = {}, {}, {}, {}
    for r in rows:
        d = date.fromisoformat(r["date"])
        for col, store in (
            ("national_cumulative_confirmed_cases", cases),
            ("national_cumulative_confirmed_deaths", deaths),
            ("national_cumulative_recovered_cases", recov),
            ("national_suspected_cases_in_isolation", iso),
        ):
            v = (r.get(col) or "").strip()
            if v:
                store[d] = int(float(v))
    return cases, deaths, recov, iso, len(rows)


def audit(cases, deaths, recov, iso, nrows):
    a = {"n_rows": nrows}
    for name, s in (("cases", cases), ("deaths", deaths), ("recovered", recov)):
        ds = sorted(s)
        a[f"monotone_{name}"] = all(s[ds[i]] <= s[ds[i + 1]] for i in range(len(ds) - 1))
        a[f"last_{name}"] = [ds[-1].isoformat(), s[ds[-1]]]
    all_dates = sorted(set(cases) | set(deaths) | set(recov) | set(iso))
    a["first_date"] = all_dates[0].isoformat()
    a["last_date"] = all_dates[-1].isoformat()
    a["rows_missing_cases"] = [d.isoformat() for d in all_dates if d not in cases]
    a["rows_missing_deaths"] = [d.isoformat() for d in all_dates if d not in deaths]
    gaps = [(all_dates[i].isoformat(), all_dates[i + 1].isoformat())
            for i in range(len(all_dates) - 1)
            if (all_dates[i + 1] - all_dates[i]).days > 1]
    a["calendar_gaps"] = gaps
    a["last_gap"] = gaps[-1] if gaps else None
    # consecutive gap-free run ending at the last date
    run, i = 1, len(all_dates) - 1
    while i > 0 and (all_dates[i] - all_dates[i - 1]).days == 1:
        run += 1
        i -= 1
    a["gapfree_run_days"] = run
    a["gapfree_run_from"] = all_dates[i].isoformat()
    # deaths + recovered <= cases
    viol = [d.isoformat() for d in all_dates
            if d in cases and d in deaths and d in recov
            and deaths[d] + recov[d] > cases[d]]
    a["viol_deaths_plus_recov_gt_cases"] = viol
    return a


def meta_audit():
    m = json.load(open(META))
    out = {"mirror": {}, "insp_fallback": None, "parser_conflicts_recent": [],
           "n_parser_conflicts": len(m.get("github_parser_conflicts", []))}
    for k, v in m["github"]["files"].items():
        short = k.replace("insp_sitrep__", "").replace("__daily.csv", "")
        out["mirror"][short] = [v.get("latest_date"), v.get("latest_value")]
    fb = m.get("insp_fallback") or {}
    out["insp_fallback"] = {kk: fb.get(kk) for kk in
                            ("needed", "date", "values", "post_url", "report_number")}
    for c in m.get("github_parser_conflicts", []):
        if c["date"] >= "2026-09-20":
            out["parser_conflicts_recent"].append(
                {"date": c["date"], "report": c.get("report_number"),
                 "diffs": [[x["column"].replace("national_", ""), x["github_value"],
                            x["parser_value"], x["resolution"]] for x in c["differences"]]})
    sup = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/outdated_INSP_reports.csv"))))
    out["supersessions"] = [[s["moved_at"][:10], s["report_date"], s["report_number"],
                             s["superseded_by_filename"]] for s in sup]
    out["n_supersessions"] = len(sup)
    return out


# ================================================================= daily grid + de-spike
def daily_grid(cum):
    """Daily NEW counts on a gap-free grid.  Gaps are filled by distributing the
    cumulative difference evenly across the missing days.  Used ONLY by the
    daily-resolution estimators (GLM / Rt / change-point); never by a weekly block."""
    ds = sorted(cum)
    g = {}
    for i in range(1, len(ds)):
        d0, d1 = ds[i - 1], ds[i]
        n = (d1 - d0).days
        inc = cum[d1] - cum[d0]
        for j in range(n):
            g[d0 + timedelta(days=j + 1)] = inc / n
    return g


def despike(grid, half=5, thresh=2.0):
    """Symmetric +-`half`-day median baseline; any day above `thresh` x baseline has
    its excess redistributed over the preceding 7 days."""
    ds = sorted(grid)
    v = {d: float(grid[d]) for d in ds}
    events = []
    for i, d in enumerate(ds):
        lo, hi = max(0, i - half), min(len(ds), i + half + 1)
        nb = [v[x] for j, x in enumerate(ds[lo:hi], start=lo) if j != i]
        base = float(np.median(nb)) if nb else v[d]
        if base > 0 and v[d] > thresh * base:
            excess = v[d] - base
            events.append({"date": d.isoformat(), "raw": v[d], "baseline": base,
                           "excess": excess})
            v[d] = base
            back = [x for x in ds[max(0, i - 7):i]]
            if back:
                for x in back:
                    v[x] += excess / len(back)
    return v, events


# ================================================================= weekly blocks
def blocks(cum, anchor, n=8, step=7):
    """Trailing-`step`-day blocks ending at `anchor`, newest first.
    Each entry is a difference of two DATED CUMULATIVE VALUES -- no reconstruction."""
    out = []
    for k in range(n):
        end = anchor - timedelta(days=step * k)
        start = end - timedelta(days=step)
        if end in cum and start in cum:
            out.append({"end": end.isoformat(), "start": start.isoformat(),
                        "total": cum[end] - cum[start],
                        "per_day": (cum[end] - cum[start]) / step})
        else:
            out.append(None)
    return out


def sunday_weeks(cum, n=10):
    """Complete Mon-Sun weeks, newest first, from dated cumulative values."""
    ds = sorted(cum)
    last = ds[-1]
    sun = last - timedelta(days=(last.weekday() + 1) % 7)
    if sun == last:
        pass
    out = []
    for k in range(n):
        end = sun - timedelta(days=7 * k)
        start = end - timedelta(days=7)
        if end in cum and start in cum:
            out.append({"week_ending": end.isoformat(), "total": cum[end] - cum[start],
                        "per_day": (cum[end] - cum[start]) / 7.0})
    return out


def spans(blks):
    """log weekly growth implied by comparing block 0 with block k."""
    out = {}
    b0 = blks[0]
    for k in (1, 2, 3, 4):
        bk = blks[k] if k < len(blks) else None
        if b0 and bk and bk["total"] > 0 and b0["total"] > 0:
            out[f"{k}w"] = math.log(b0["total"] / bk["total"]) / k
    return out


def block_slope(blks, k):
    """OLS log-linear slope per week through the last k block levels."""
    ys, xs = [], []
    for i in range(k):
        b = blks[i] if i < len(blks) else None
        if b and b["total"] > 0:
            ys.append(math.log(b["total"]))
            xs.append(-i)
    if len(ys) < 3:
        return None
    sl, _, _, _, _ = stats.linregress(xs, ys)
    return sl


def robust_dref(blks):
    """Median of seven views: the 1/2/3/4-week backward spans and the log-linear
    slopes through the last 3, 4 and 5 trailing-7 block levels."""
    sp = spans(blks)
    views = {f"span_{k}": v for k, v in sp.items()}
    for k in (3, 4, 5):
        s = block_slope(blks, k)
        if s is not None:
            views[f"slope_{k}blk"] = s
    vals = sorted(views.values())
    return float(np.median(vals)), views


# ================================================================= growth ladders
def ols_log_growth(v, anchor, ndays):
    """OLS of log(max(y,0.5)) on day index over the last ndays; returns weekly factor."""
    xs, ys = [], []
    for i in range(ndays):
        d = anchor - timedelta(days=i)
        if d in v:
            xs.append(-i)
            ys.append(math.log(max(v[d], 0.5)))
    if len(xs) < 5:
        return None
    sl, ic, r, p, se = stats.linregress(xs, ys)
    lo, hi = sl - 1.96 * se, sl + 1.96 * se
    return {"n": len(xs), "r_per_day": sl, "weekly": math.exp(7 * sl),
            "weekly_lo": math.exp(7 * lo), "weekly_hi": math.exp(7 * hi), "p": p}


def poisson_glm_growth(v, anchor, ndays):
    """Poisson GLM log E[y] = a + b t by IRLS, with a quasi-Poisson dispersion
    correction on the standard error.  Returns the weekly growth factor + 95% CI."""
    xs, ys = [], []
    for i in range(ndays):
        d = anchor - timedelta(days=i)
        if d in v:
            xs.append(float(-i))
            ys.append(max(float(v[d]), 0.0))
    if len(xs) < 6:
        return None
    x = np.array(xs)
    y = np.array(ys)
    X = np.column_stack([np.ones_like(x), x])
    beta = np.array([math.log(max(y.mean(), 0.5)), 0.0])
    for _ in range(100):
        eta = X @ beta
        mu = np.exp(np.clip(eta, -20, 20))
        W = np.diag(mu)
        z = eta + (y - mu) / np.maximum(mu, 1e-9)
        try:
            beta_new = np.linalg.solve(X.T @ W @ X, X.T @ W @ z)
        except np.linalg.LinAlgError:
            return None
        if np.max(np.abs(beta_new - beta)) < 1e-10:
            beta = beta_new
            break
        beta = beta_new
    eta = X @ beta
    mu = np.exp(np.clip(eta, -20, 20))
    cov = np.linalg.inv(X.T @ np.diag(mu) @ X)
    dof = max(len(x) - 2, 1)
    phi = float(np.sum((y - mu) ** 2 / np.maximum(mu, 1e-9)) / dof)   # quasi-Poisson
    se = math.sqrt(max(cov[1, 1], 0) * max(phi, 1.0))
    b = float(beta[1])
    return {"n": len(x), "r_per_day": b, "dispersion": phi,
            "weekly": math.exp(7 * b),
            "weekly_lo": math.exp(7 * (b - 1.96 * se)),
            "weekly_hi": math.exp(7 * (b + 1.96 * se)),
            "R_WL": (1 + b / GI_RATE) ** GI_SHAPE if 1 + b / GI_RATE > 0 else None}


# ================================================================= Cori Rt
def gi_pmf(kmax=60):
    """Discretised generation-interval pmf w_s, s = 1..kmax, from the gamma GI."""
    cdf = stats.gamma.cdf(np.arange(0, kmax + 1), a=GI_SHAPE, scale=1.0 / GI_RATE)
    w = np.diff(cdf)
    w = w / w.sum()
    return w


def cori_rt(v, anchor, offsets=(0, 7, 14, 21, 28)):
    """Instantaneous Rt (Cori et al. 2013) on the de-spiked daily grid, with the
    CDC MMWR 2024 trend class from P(R>1)."""
    ds = sorted(v)
    idx = {d: i for i, d in enumerate(ds)}
    y = np.array([v[d] for d in ds])
    w = gi_pmf()
    out = {}
    for off in offsets:
        t_end = anchor - timedelta(days=off)
        if t_end not in idx:
            continue
        te = idx[t_end]
        ts = te - CORI_WINDOW + 1
        if ts < 1:
            continue
        I_sum = float(y[ts:te + 1].sum())
        L_sum = 0.0
        for t in range(ts, te + 1):
            s_max = min(t, len(w))
            L_sum += float(np.dot(y[t - s_max:t][::-1], w[:s_max]))
        if L_sum <= 0:
            continue
        a = CORI_PRIOR_SHAPE + I_sum
        scale = 1.0 / (1.0 / CORI_PRIOR_SCALE + L_sum)
        mean = a * scale
        lo, hi = stats.gamma.ppf([0.025, 0.975], a=a, scale=scale)
        p_gt1 = float(stats.gamma.sf(1.0, a=a, scale=scale))
        if p_gt1 > 0.90:
            cls = "Growing"
        elif p_gt1 > 0.75:
            cls = "Likely growing"
        elif p_gt1 >= 0.25:
            cls = "Not changing"
        elif p_gt1 >= 0.10:
            cls = "Likely declining"
        else:
            cls = "Declining"
        out[t_end.isoformat()] = {"Rt": float(mean), "lo": float(lo), "hi": float(hi),
                                  "P_R_gt_1": p_gt1, "class": cls}
    return out


# ================================================================= change points
def changepoint_search(v, anchor, window_days=56, min_segs=(8, 11, 14)):
    """Binary segmentation on log de-spiked daily incidence inside a clean window;
    single-split F-test with a Bonferroni correction over the admissible splits."""
    xs, ys, dates = [], [], []
    for i in range(window_days - 1, -1, -1):
        d = anchor - timedelta(days=i)
        if d in v:
            dates.append(d)
            xs.append(float(-i))
            ys.append(math.log(max(v[d], 0.5)))
    x = np.array(xs)
    y = np.array(ys)
    n = len(x)
    res = {}

    def rss(xa, ya):
        if len(xa) < 3:
            return None
        sl, ic, *_ = stats.linregress(xa, ya)
        return float(np.sum((ya - (ic + sl * xa)) ** 2)), sl

    full = rss(x, y)
    for ms in min_segs:
        best = None
        cands = list(range(ms, n - ms))
        for k in cands:
            r1 = rss(x[:k], y[:k])
            r2 = rss(x[k:], y[k:])
            if r1 is None or r2 is None:
                continue
            rss_split = r1[0] + r2[0]
            if best is None or rss_split < best["rss"]:
                best = {"k": k, "rss": rss_split, "date": dates[k].isoformat(),
                        "slope_before": r1[1], "slope_after": r2[1]}
        if best is None or full is None:
            continue
        df1, df2 = 2, n - 4
        F = ((full[0] - best["rss"]) / df1) / (best["rss"] / df2)
        p = float(stats.f.sf(F, df1, df2))
        res[f"minseg_{ms}"] = {
            "cp_date": best["date"], "F": float(F), "p_raw": p,
            "p_bonf": min(1.0, p * len(cands)), "n_candidates": len(cands),
            "weekly_before": math.exp(7 * best["slope_before"]),
            "weekly_after": math.exp(7 * best["slope_after"]),
        }
    return res


def forced_split(v, anchor, cp, window_days=56):
    """Growth after a pre-specified split date (used to re-test last run's break)."""
    xs, ys = [], []
    for i in range(window_days - 1, -1, -1):
        d = anchor - timedelta(days=i)
        if d in v and d >= cp:
            xs.append(float(-i))
            ys.append(math.log(max(v[d], 0.5)))
    if len(xs) < 6:
        return None
    sl, ic, r, p, se = stats.linregress(xs, ys)
    return {"from": cp.isoformat(), "n": len(xs), "weekly": math.exp(7 * sl),
            "weekly_lo": math.exp(7 * (sl - 1.96 * se)),
            "weekly_hi": math.exp(7 * (sl + 1.96 * se)), "p": p}


# ================================================================= significance tests
def od_ratio_test(a, b, phi):
    """Compare two period totals a (recent) and b (previous) under an overdispersed
    Poisson: z on the log ratio with Var(log x) ~ phi / x."""
    if a <= 0 or b <= 0:
        return None
    lr = math.log(a / b)
    se = math.sqrt(phi * (1.0 / a + 1.0 / b))
    z = lr / se
    return {"a": a, "b": b, "ratio": a / b, "log_ratio": lr, "z": z,
            "p": float(2 * stats.norm.sf(abs(z))), "phi": phi}


def runs_test(seq):
    """Wald-Wolfowitz runs test on the signs of consecutive weekly log-growths."""
    s = [1 if x > 0 else 0 for x in seq]
    n1, n0 = sum(s), len(s) - sum(s)
    if n1 == 0 or n0 == 0:
        return None
    runs = 1 + sum(1 for i in range(1, len(s)) if s[i] != s[i - 1])
    mu = 2 * n1 * n0 / (n1 + n0) + 1
    var = (2 * n1 * n0 * (2 * n1 * n0 - n1 - n0)) / (((n1 + n0) ** 2) * (n1 + n0 - 1))
    z = (runs - mu) / math.sqrt(var) if var > 0 else 0.0
    return {"runs": runs, "exp": mu, "z": z, "p": float(2 * stats.norm.sf(abs(z)))}


def droop_test(cum, anchor):
    """Right-truncation check: mean of the last 3 days of the terminal week vs the
    first 4.  A ratio well below 1 is the signature of a drooping right edge."""
    days = []
    for i in range(6, -1, -1):
        d = anchor - timedelta(days=i)
        p = d - timedelta(days=1)
        if d in cum and p in cum:
            days.append((d, cum[d] - cum[p]))
    if len(days) < 7:
        return None
    first4 = np.mean([x[1] for x in days[:4]])
    last3 = np.mean([x[1] for x in days[4:]])
    return {"first4_mean": float(first4), "last3_mean": float(last3),
            "ratio_last3_over_first4": float(last3 / first4) if first4 else None,
            "terminal_day": days[-1][0].isoformat(), "terminal_value": days[-1][1],
            "week_max": max(x[1] for x in days), "daily": [[d.isoformat(), n] for d, n in days]}


def dow_audit(cum, anchor, nweeks=6):
    """Mean new count by day of week over the last nweeks (reporting rhythm)."""
    acc = {i: [] for i in range(7)}
    for i in range(7 * nweeks):
        d = anchor - timedelta(days=i)
        p = d - timedelta(days=1)
        if d in cum and p in cum:
            acc[d.weekday()].append(cum[d] - cum[p])
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    return {names[i]: [len(acc[i]), float(np.mean(acc[i])) if acc[i] else None]
            for i in range(7)}


# ================================================================= main
def main():
    cases, deaths, recov, iso, nrows = load_series()
    A = audit(cases, deaths, recov, iso, nrows)
    M = meta_audit()

    anchor = max(max(cases), max(deaths))
    assert anchor <= FORECAST_DATE
    anchor_vals = {"cases": cases[anchor], "deaths": deaths[anchor]}

    horizons = []
    d = FORECAST_DATE + timedelta(days=1)
    while len(horizons) < 4:
        if d.weekday() == 6:          # Sunday
            horizons.append(d)
        d += timedelta(days=1)

    raw_c, raw_d = daily_grid(cases), daily_grid(deaths)
    v_c, ev_c = despike(raw_c)
    v_d, ev_d = despike(raw_d)

    blk_c = blocks(cases, anchor)
    blk_d = blocks(deaths, anchor)
    dref_c, views_c = robust_dref(blk_c)
    dref_d, views_d = robust_dref(blk_d)

    # weekly log-growth history from the trailing-7 blocks (newest first)
    def wlog(blks):
        out = []
        for i in range(len(blks) - 1):
            if blks[i] and blks[i + 1] and blks[i]["total"] > 0 and blks[i + 1]["total"] > 0:
                out.append(math.log(blks[i]["total"] / blks[i + 1]["total"]))
        return out

    wg_c, wg_d = wlog(blk_c), wlog(blk_d)

    # overdispersion from the GLM on a 28-day window
    glm_c = {n: poisson_glm_growth(v_c, anchor, n) for n in (10, 14, 21, 28, 35, 42)}
    glm_d = {n: poisson_glm_growth(v_d, anchor, n) for n in (10, 14, 21, 28, 35, 42)}
    phi_c = glm_c[28]["dispersion"] if glm_c[28] else 2.0
    phi_d = glm_d[28]["dispersion"] if glm_d[28] else 1.5

    week_test_c = od_ratio_test(blk_c[0]["total"], blk_c[1]["total"], phi_c)
    week_test_d = od_ratio_test(blk_d[0]["total"], blk_d[1]["total"], phi_d)
    fort_c = od_ratio_test(blk_c[0]["total"] + blk_c[1]["total"],
                           blk_c[2]["total"] + blk_c[3]["total"], phi_c)
    fort_d = od_ratio_test(blk_d[0]["total"] + blk_d[1]["total"],
                           blk_d[2]["total"] + blk_d[3]["total"], phi_d)

    # ---- death deficit against the lagged case rate
    def death_deficit(lag):
        num = blk_d[0]["total"]
        end = anchor - timedelta(days=lag)
        start = end - timedelta(days=7)
        if end not in cases or start not in cases:
            return None
        lagged_cases = cases[end] - cases[start]
        # reference incremental deaths/case over the 4 weeks before the terminal 2
        ref_num = blk_d[2]["total"] + blk_d[3]["total"]
        e2 = anchor - timedelta(days=14 + lag)
        s2 = e2 - timedelta(days=14)
        if e2 not in cases or s2 not in cases:
            return None
        ref_den = cases[e2] - cases[s2]
        if ref_den <= 0 or lagged_cases <= 0:
            return None
        ratio_now = num / lagged_cases
        ratio_ref = ref_num / ref_den
        return {"lag": lag, "deaths_week": num, "lagged_cases": lagged_cases,
                "ratio_now": ratio_now, "ratio_ref": ratio_ref,
                "deficit_pct": 100.0 * (ratio_now / ratio_ref - 1.0)}

    deficits = [x for x in (death_deficit(l) for l in (7, 10, 14)) if x]

    # ---- unresolved confirmed pool and recovery rate
    pool = []
    for i in range(0, 21):
        dd = anchor - timedelta(days=i)
        if dd in cases and dd in deaths and dd in recov:
            pool.append([dd.isoformat(), cases[dd] - deaths[dd] - recov[dd]])
    rec_blk = blocks(recov, anchor, n=4)
    iso_recent = [[d.isoformat(), iso[d]] for d in sorted(iso) if d >= anchor - timedelta(days=21)]

    # ---- prior-forecast scoring (2026-09-29 run; anchor 2026-09-26)
    prior_anchor = date(2026, 9, 26)
    prior = {}
    for nm, cum, dref_prior in (("cases", cases, -0.1296), ("deaths", deaths, -0.1034)):
        a_end, a_start = prior_anchor, prior_anchor - timedelta(days=7)
        anchor_week = cum[a_end] - cum[a_start]
        # the same calendar span, advanced as far as the series now allows
        nd = (anchor - prior_anchor).days
        now_end, now_start = anchor, anchor - timedelta(days=7)
        now_week = cum[now_end] - cum[now_start]
        lr = math.log(now_week / anchor_week)
        per_week = lr * 7.0 / nd
        prior[nm] = {"prior_anchor_week": anchor_week, "latest_week": now_week,
                     "days_elapsed": nd, "log_growth_total": lr,
                     "log_growth_per_week": per_week, "prior_d_ref": dref_prior,
                     "S_vs_prior_dref": per_week - dref_prior}
        # like-for-like six-day comparison avoiding the 09-26 batch day in both
        s6a, e6a = prior_anchor - timedelta(days=6), prior_anchor
        s6b, e6b = anchor - timedelta(days=6), anchor
        prior[nm]["six_day_prev"] = cum[e6a] - cum[s6a]
        prior[nm]["six_day_now"] = cum[e6b] - cum[s6b]
        # the prior run's +1 horizon week (Mon 2026-09-28 .. Sun 2026-10-04):
        # 5 of its 7 days are reported, so the week is scaled up pro rata.
        h1s, h1e = date(2026, 9, 27), date(2026, 10, 4)
        obs_end = min(anchor, h1e)
        days_obs = (obs_end - h1s).days
        part = cum[obs_end] - cum[h1s]
        proj = part * 7.0 / days_obs
        g = math.log(proj / anchor_week) * 7.0 / 8.0        # 8 days anchor-week-end -> 10-04
        prior[nm]["h1_week_days_observed"] = days_obs
        prior[nm]["h1_week_partial"] = part
        prior[nm]["h1_week_projected"] = proj
        prior[nm]["h1_growth_per_week"] = g
        prior[nm]["h1_S_vs_prior_dref"] = g - dref_prior
        prior[nm]["h1_class_under_prior_rules"] = (
            "peak_decline" if g - dref_prior < -0.09 else
            ("reacceleration" if (g - dref_prior > 0.09 and g > 0.06) else
             ("plateau" if g - dref_prior > 0.09 else "continued_trend")))

    out = {
        "forecast_date": FORECAST_DATE.isoformat(),
        "cutoff": CUTOFF_NOTE,
        "anchor_date": anchor.isoformat(),
        "anchor": anchor_vals,
        "horizons": [[f"+{i+1}", h.isoformat(), (h - anchor).days] for i, h in enumerate(horizons)],
        "audit": A,
        "meta": M,
        "despike_cases_events": ev_c[-6:],
        "despike_deaths_events": ev_d[-6:],
        "despike_cases_in_terminal_28d": [e for e in ev_c
                                          if e["date"] >= (anchor - timedelta(days=28)).isoformat()],
        "despike_deaths_in_terminal_28d": [e for e in ev_d
                                           if e["date"] >= (anchor - timedelta(days=28)).isoformat()],
        "blocks_cases": blk_c, "blocks_deaths": blk_d,
        "sunday_weeks_cases": sunday_weeks(cases), "sunday_weeks_deaths": sunday_weeks(deaths),
        "d_ref_cases": dref_c, "d_ref_views_cases": views_c,
        "d_ref_deaths": dref_d, "d_ref_views_deaths": views_d,
        "weekly_log_growths_cases": wg_c, "weekly_log_growths_deaths": wg_d,
        "sd_weekly_log_growth_cases": float(np.std(wg_c[:8], ddof=1)),
        "sd_weekly_log_growth_deaths": float(np.std(wg_d[:8], ddof=1)),
        "mean_weekly_log_growth_8w_cases": float(np.mean(wg_c[:8])),
        "mean_weekly_log_growth_8w_deaths": float(np.mean(wg_d[:8])),
        "lag1_autocorr_cases": float(np.corrcoef(wg_c[:-1], wg_c[1:])[0, 1]) if len(wg_c) > 3 else None,
        "lag1_autocorr_deaths": float(np.corrcoef(wg_d[:-1], wg_d[1:])[0, 1]) if len(wg_d) > 3 else None,
        "runs_cases": runs_test(wg_c), "runs_deaths": runs_test(wg_d),
        "ols_cases": {n: ols_log_growth(v_c, anchor, n) for n in (10, 14, 21, 28, 35)},
        "ols_deaths": {n: ols_log_growth(v_d, anchor, n) for n in (10, 14, 21, 28, 35)},
        "glm_cases": glm_c, "glm_deaths": glm_d,
        "cori_cases": cori_rt(v_c, anchor), "cori_deaths": cori_rt(v_d, anchor),
        "cori_cases_raw": cori_rt({k: float(x) for k, x in raw_c.items()}, anchor, offsets=(0,)),
        "cori_deaths_raw": cori_rt({k: float(x) for k, x in raw_d.items()}, anchor, offsets=(0,)),
        "changepoints_cases": changepoint_search(v_c, anchor),
        "changepoints_deaths": changepoint_search(v_d, anchor),
        "forced_split_0902_cases": forced_split(v_c, anchor, date(2026, 9, 2)),
        "forced_split_0902_deaths": forced_split(v_d, anchor, date(2026, 9, 2)),
        "week_test_cases": week_test_c, "week_test_deaths": week_test_d,
        "fortnight_test_cases": fort_c, "fortnight_test_deaths": fort_d,
        "droop_cases": droop_test(cases, anchor), "droop_deaths": droop_test(deaths, anchor),
        "dow_cases": dow_audit(cases, anchor), "dow_deaths": dow_audit(deaths, anchor),
        "death_deficits": deficits,
        "unresolved_pool": pool,
        "recovery_blocks": rec_blk,
        "isolation_recent": iso_recent,
        "prior_scoring": prior,
        "gi": {"mean": GI_MEAN, "sd": GI_SD, "shape": GI_SHAPE, "rate": GI_RATE},
    }

    # raw-series (no de-spiking) sensitivity for the key estimators
    out["raw_sensitivity"] = {
        "glm_cases_14": poisson_glm_growth({k: float(x) for k, x in raw_c.items()}, anchor, 14),
        "glm_cases_21": poisson_glm_growth({k: float(x) for k, x in raw_c.items()}, anchor, 21),
        "glm_deaths_14": poisson_glm_growth({k: float(x) for k, x in raw_d.items()}, anchor, 14),
        "glm_deaths_21": poisson_glm_growth({k: float(x) for k, x in raw_d.items()}, anchor, 21),
        "cp_cases": changepoint_search({k: float(x) for k, x in raw_c.items()}, anchor),
        "cp_deaths": changepoint_search({k: float(x) for k, x in raw_d.items()}, anchor),
    }

    json.dump(out, open(OUT, "w"), indent=1, default=str)
    print(f"wrote {OUT}")

    # ------------------------------------------------------------------ console report
    print(f"\nanchor {anchor} cases={anchor_vals['cases']} deaths={anchor_vals['deaths']}")
    print("horizons:", out["horizons"])
    print("\naudit:", {k: v for k, v in A.items() if k.startswith(("monotone", "gapfree", "viol", "rows_missing"))})
    print("mirror:", M["mirror"])
    print("supersessions:", M["n_supersessions"], M["supersessions"][-2:])
    print("recent parser conflicts:", len(M["parser_conflicts_recent"]))

    print("\nTrailing-7 blocks (cases):", [(b["end"], b["total"], round(b["per_day"], 2)) for b in blk_c if b])
    print("Trailing-7 blocks (deaths):", [(b["end"], b["total"], round(b["per_day"], 2)) for b in blk_d if b])
    print("\nSunday weeks cases:", [(w["week_ending"], w["total"]) for w in out["sunday_weeks_cases"][:6]])
    print("Sunday weeks deaths:", [(w["week_ending"], w["total"]) for w in out["sunday_weeks_deaths"][:6]])
    print("\nd_ref cases %.4f  (x%.4f/wk)  views %s" % (dref_c, math.exp(dref_c),
          {k: round(v, 4) for k, v in views_c.items()}))
    print("d_ref deaths %.4f  (x%.4f/wk)  views %s" % (dref_d, math.exp(dref_d),
          {k: round(v, 4) for k, v in views_d.items()}))
    print("\nweekly log growths cases (newest first):", [round(x, 4) for x in wg_c])
    print("weekly log growths deaths(newest first):", [round(x, 4) for x in wg_d])
    print("sd(cases)=%.3f sd(deaths)=%.3f  mean8(cases)=%.4f mean8(deaths)=%.4f  ac1 %s / %s"
          % (out["sd_weekly_log_growth_cases"], out["sd_weekly_log_growth_deaths"],
             out["mean_weekly_log_growth_8w_cases"], out["mean_weekly_log_growth_8w_deaths"],
             round(out["lag1_autocorr_cases"], 3), round(out["lag1_autocorr_deaths"], 3)))
    print("runs cases:", out["runs_cases"], " deaths:", out["runs_deaths"])

    print("\nGLM cases:")
    for n, g in glm_c.items():
        if g:
            print("  %2dd  x%.3f [%.3f, %.3f]  phi=%.2f  R_WL=%s" %
                  (n, g["weekly"], g["weekly_lo"], g["weekly_hi"], g["dispersion"],
                   round(g["R_WL"], 3) if g["R_WL"] else None))
    print("GLM deaths:")
    for n, g in glm_d.items():
        if g:
            print("  %2dd  x%.3f [%.3f, %.3f]  phi=%.2f" % (n, g["weekly"], g["weekly_lo"], g["weekly_hi"], g["dispersion"]))

    print("\nCori Rt cases:", {k: (round(v["Rt"], 3), round(v["P_R_gt_1"], 3), v["class"]) for k, v in out["cori_cases"].items()})
    print("Cori Rt deaths:", {k: (round(v["Rt"], 3), round(v["P_R_gt_1"], 3), v["class"]) for k, v in out["cori_deaths"].items()})
    print("Cori raw (anchor only) cases:", out["cori_cases_raw"], "deaths:", out["cori_deaths_raw"])

    print("\nchange points cases:", json.dumps(out["changepoints_cases"], indent=1, default=str))
    print("change points deaths:", json.dumps(out["changepoints_deaths"], indent=1, default=str))
    print("forced split 2026-09-02 cases:", out["forced_split_0902_cases"])
    print("forced split 2026-09-02 deaths:", out["forced_split_0902_deaths"])

    print("\nweek test cases:", week_test_c, "\nweek test deaths:", week_test_d)
    print("fortnight cases:", fort_c, "\nfortnight deaths:", fort_d)
    print("\ndroop cases:", out["droop_cases"])
    print("droop deaths:", out["droop_deaths"])
    print("\ndow cases:", out["dow_cases"])
    print("dow deaths:", out["dow_deaths"])
    print("\ndeath deficits:", deficits)
    print("pool (newest first):", pool[:10])
    print("recovery blocks:", [(b["end"], b["total"]) for b in rec_blk if b])
    print("isolation:", iso_recent[-10:])
    print("\ndespike events cases (terminal 28d):", out["despike_cases_in_terminal_28d"])
    print("despike events deaths(terminal 28d):", out["despike_deaths_in_terminal_28d"])
    print("\nraw sensitivity:", json.dumps(out["raw_sensitivity"], indent=1, default=str)[:1800])
    print("\nPRIOR SCORING:", json.dumps(prior, indent=1))


if __name__ == "__main__":
    main()
