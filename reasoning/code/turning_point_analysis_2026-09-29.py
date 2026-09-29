#!/usr/bin/env python3
"""
Turning-point / regime-change EVIDENCE script -- DRC, 2026 Bundibugyo EVD outbreak.

forecast_date       : 2026-09-29
information cutoff  : 2026-09-29T01:00Z
scope               : DRC only (country = 'DRC')

This script computes every empirical quantity quoted in
`reasoning/2026-09-29_turning-point-forecast-full.md`.  It reads ONLY
in-repository current-outbreak data:

    data/processed/DRC_numerical_data_daily.csv
    data/processed/DRC_numerical_data_daily_metadata.json
    data/processed/outdated_INSP_reports.csv

It writes a machine-readable evidence blob to
    reasoning/code/_turning_point_evidence_2026-09-29.json

Nothing here forecasts counts.  It produces the growth read, the
estimator ladder, the Rt proxy, the change-point search, the terminal
significance tests and the reporting-artifact diagnostics that the
companion script `turning_point_forecast_2026-09-29.py` turns into
regime probabilities.

Method provenance (all cited in the reasoning file):
  * gamma generation interval mean 15.3 d, sd 9.3 d  -- WHO Ebola Response
    Team, NEJM 2014.
  * R from growth rate r: R = (1 + r/b)^a            -- Wallinga & Lipsitch 2007.
  * instantaneous Rt, renewal equation, Gamma(1,5) prior, 14-day window
                                                     -- Cori et al. 2013.
  * P(R>1) trend classes                             -- CDC MMWR 2024;73(46).
  * binary segmentation + F-test change-points       -- Eales et al.
  * quasi-Poisson dispersion on log-linear fits      -- standard GLM practice.
"""

import csv
import json
import math
import os
from datetime import date, timedelta

import numpy as np
from scipy import stats

# --------------------------------------------------------------------------
# Named parameters -- every judgement call in this file is one of these.
# --------------------------------------------------------------------------
PARAMS = dict(
    FORECAST_DATE="2026-09-29",
    INFO_CUTOFF="2026-09-29T01:00Z",
    COUNTRY="DRC",
    # generation interval (EVD) -- WHO Ebola Response Team, NEJM 2014
    GI_MEAN=15.3,
    GI_SD=9.3,
    # Cori Rt
    CORI_WINDOW=14,
    CORI_PRIOR_MEAN=5.0,      # Gamma(shape=1, scale=5) -> mean 5
    CORI_PRIOR_SHAPE=1.0,
    # de-spiker
    DESPIKE_HALFWIN=5,
    DESPIKE_THRESH=2.0,
    DESPIKE_REDISTRIBUTE_DAYS=7,
    # growth-fit windows (days, ending at the anchor)
    FIT_WINDOWS=(7, 10, 14, 21, 28, 35),
    # change-point search
    CP_WINDOW_START="2026-08-15",   # clean window: gap-free daily, no de-spike events
    CP_MINSEGS=(8, 11, 14),
    # death-deficit counterfactual lags (days)
    DEATH_LAGS=(7, 10, 14),
    # how many preceding trailing-7 blocks define the "historical" deaths/case ratio
    DEATH_RATIO_BLOCKS=4,
)

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
CSV_PATH = os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")
META_PATH = os.path.join(REPO, "data/processed/DRC_numerical_data_daily_metadata.json")
OUTDATED_PATH = os.path.join(REPO, "data/processed/outdated_INSP_reports.csv")
OUT_JSON = os.path.join(REPO, "reasoning/code/_turning_point_evidence_2026-09-29.json")

CUTOFF = date(2026, 9, 29)


# --------------------------------------------------------------------------
# 1. Load
# --------------------------------------------------------------------------
def load_series():
    rows = []
    with open(CSV_PATH) as fh:
        for r in csv.DictReader(fh):
            if r["nom"] != "DRC":
                continue
            d = date.fromisoformat(r["date"])
            if d > CUTOFF:
                continue

            def g(k):
                v = r.get(k, "")
                return int(v) if v not in ("", None) else None

            rows.append(dict(
                date=d,
                cases=g("national_cumulative_confirmed_cases"),
                deaths=g("national_cumulative_confirmed_deaths"),
                recov=g("national_cumulative_recovered_cases"),
                susp=g("national_cumulative_suspected_cases"),
                iso=g("national_suspected_cases_in_isolation"),
                uinv=g("national_suspected_cases_under_investigation"),
            ))
    rows.sort(key=lambda x: x["date"])
    return rows


ROWS = load_series()
BY_DATE = {r["date"]: r for r in ROWS}


def cum(metric, d):
    """Cumulative value of `metric` on exactly date d (None if absent)."""
    r = BY_DATE.get(d)
    return None if r is None else r[metric]


def audit():
    out = {}
    for m in ("cases", "deaths", "recov"):
        vals = [(r["date"], r[m]) for r in ROWS if r[m] is not None]
        bad = [str(vals[i][0]) for i in range(1, len(vals)) if vals[i][1] < vals[i - 1][1]]
        out[f"monotone_{m}"] = "OK" if not bad else bad
    out["rows_missing_case_or_death"] = [
        str(r["date"]) for r in ROWS if r["cases"] is None or r["deaths"] is None
    ]
    gaps = []
    for i in range(1, len(ROWS)):
        dd = (ROWS[i]["date"] - ROWS[i - 1]["date"]).days
        if dd > 1:
            gaps.append((str(ROWS[i - 1]["date"]), str(ROWS[i]["date"]), dd))
    out["calendar_gaps"] = gaps
    viol = [str(r["date"]) for r in ROWS
            if None not in (r["cases"], r["deaths"], r["recov"])
            and r["deaths"] + r["recov"] > r["cases"]]
    out["deaths_plus_recov_gt_cases"] = viol or "none"
    out["n_rows"] = len(ROWS)
    out["first_date"] = str(ROWS[0]["date"])
    out["last_date"] = str(ROWS[-1]["date"])
    return out


# --------------------------------------------------------------------------
# 2. Daily incidence (interpolating only across calendar gaps) + de-spiking
# --------------------------------------------------------------------------
def daily_incidence(metric):
    """Daily increments on a complete calendar grid.

    Gaps in the reported series are filled by spreading the increment
    evenly -- this is used ONLY for the daily-resolution estimators
    (GLM fits, Rt, change-points).  Every weekly block figure quoted in
    the reasoning file is a straight difference of two dated cumulative
    values and does not touch this reconstruction.
    """
    pts = [(r["date"], r[metric]) for r in ROWS if r[metric] is not None]
    grid, vals = [], []
    for i in range(1, len(pts)):
        d0, v0 = pts[i - 1]
        d1, v1 = pts[i]
        n = (d1 - d0).days
        per = (v1 - v0) / n
        for k in range(1, n + 1):
            grid.append(d0 + timedelta(days=k))
            vals.append(per)
    return grid, np.array(vals, dtype=float)


def despike(grid, vals):
    hw = PARAMS["DESPIKE_HALFWIN"]
    thr = PARAMS["DESPIKE_THRESH"]
    nd = PARAMS["DESPIKE_REDISTRIBUTE_DAYS"]
    out = vals.copy()
    events = []
    for i in range(len(vals)):
        lo, hi = max(0, i - hw), min(len(vals), i + hw + 1)
        nb = np.concatenate([vals[lo:i], vals[i + 1:hi]])
        if len(nb) == 0:
            continue
        base = float(np.median(nb))
        if base > 0 and vals[i] > thr * base:
            excess = vals[i] - base
            out[i] = base
            j0 = max(0, i - nd)
            if i > j0:
                out[j0:i] += excess / (i - j0)
            events.append(dict(date=str(grid[i]), raw=float(vals[i]),
                               baseline=base, excess=float(excess)))
    return out, events


# --------------------------------------------------------------------------
# 3. Weekly blocks -- reconstruction-free (differences of dated cumulatives)
# --------------------------------------------------------------------------
def trailing_blocks(metric, anchor, n=8):
    """n trailing-7-day blocks ending at `anchor`, from dated cumulatives only."""
    out = []
    for k in range(n, -1, -1):
        d_end = anchor - timedelta(days=7 * k)
        d_beg = d_end - timedelta(days=7)
        ve, vb = cum(metric, d_end), cum(metric, d_beg)
        if ve is None or vb is None:
            out.append(dict(end=str(d_end), total=None, per_day=None))
        else:
            out.append(dict(end=str(d_end), total=ve - vb, per_day=(ve - vb) / 7.0))
    # week-over-week ratios
    for i in range(1, len(out)):
        a, b = out[i]["per_day"], out[i - 1]["per_day"]
        out[i]["ratio_prev"] = (a / b) if (a and b) else None
    return out


def sunday_blocks(metric, last_sunday, n=8):
    out = []
    for k in range(n, -1, -1):
        d_end = last_sunday - timedelta(days=7 * k)
        d_beg = d_end - timedelta(days=7)
        ve, vb = cum(metric, d_end), cum(metric, d_beg)
        if ve is None or vb is None:
            out.append(dict(end=str(d_end), total=None))
        else:
            out.append(dict(end=str(d_end), total=ve - vb, per_day=(ve - vb) / 7.0))
    for i in range(1, len(out)):
        a = out[i].get("per_day")
        b = out[i - 1].get("per_day")
        out[i]["ratio_prev"] = (a / b) if (a and b) else None
    return out


def span_growth(metric, anchor, weeks):
    """Weekly multiplicative growth implied by comparing the trailing-7 block
    at the anchor with the trailing-7 block `weeks` weeks earlier."""
    a_e, a_b = anchor, anchor - timedelta(days=7)
    p_e, p_b = anchor - timedelta(days=7 * weeks), anchor - timedelta(days=7 * weeks + 7)
    try:
        now = cum(metric, a_e) - cum(metric, a_b)
        then = cum(metric, p_e) - cum(metric, p_b)
    except TypeError:
        return None
    if not then:
        return None
    total = now / then
    return dict(weeks=weeks, total_ratio=total, per_week=total ** (1.0 / weeks))


# --------------------------------------------------------------------------
# 4. Growth fits: OLS-on-logs and Poisson GLM (IRLS) with quasi-Poisson phi
# --------------------------------------------------------------------------
def ols_log_growth(y):
    t = np.arange(len(y), dtype=float)
    yy = np.maximum(y, 0.5)
    b, a = np.polyfit(t, np.log(yy), 1)
    return b  # per-day log growth


def poisson_glm(y):
    """log-link Poisson GLM on t, fitted by IRLS.  Returns (r, se_r, phi)."""
    t = np.arange(len(y), dtype=float)
    X = np.column_stack([np.ones_like(t), t])
    beta = np.array([math.log(max(np.mean(y), 0.5)), 0.0])
    for _ in range(80):
        eta = X @ beta
        mu = np.exp(np.clip(eta, -30, 30))
        W = np.diag(mu)
        z = eta + (y - mu) / np.maximum(mu, 1e-9)
        try:
            beta_new = np.linalg.solve(X.T @ W @ X, X.T @ W @ z)
        except np.linalg.LinAlgError:
            break
        if np.max(np.abs(beta_new - beta)) < 1e-10:
            beta = beta_new
            break
        beta = beta_new
    eta = X @ beta
    mu = np.exp(np.clip(eta, -30, 30))
    dof = max(len(y) - 2, 1)
    phi = float(np.sum((y - mu) ** 2 / np.maximum(mu, 1e-9)) / dof)
    cov = np.linalg.inv(X.T @ np.diag(mu) @ X) * max(phi, 1.0)
    return float(beta[1]), float(math.sqrt(max(cov[1, 1], 0.0))), phi


def R_wallinga(r):
    """R = (1 + r/b)^a for a gamma GI with mean/sd in PARAMS."""
    m, s = PARAMS["GI_MEAN"], PARAMS["GI_SD"]
    a = (m / s) ** 2
    b = m / s ** 2
    base = 1.0 + r / b
    return float(base ** a) if base > 0 else float("nan")


def fit_ladder(grid, y, anchor):
    idx = {d: i for i, d in enumerate(grid)}
    iA = idx[anchor]
    out = []
    for w in PARAMS["FIT_WINDOWS"]:
        seg = y[iA - w + 1: iA + 1]
        if len(seg) < w:
            continue
        r, se, phi = poisson_glm(seg)
        lo, hi = r - 1.96 * se, r + 1.96 * se
        out.append(dict(
            window=w,
            r_per_day=r,
            weekly=math.exp(7 * r),
            weekly_lo=math.exp(7 * lo),
            weekly_hi=math.exp(7 * hi),
            phi=phi,
            R_WL=R_wallinga(r),
            exp14r=math.exp(14 * r),
            ols_weekly=math.exp(7 * ols_log_growth(seg)),
        ))
    return out


# --------------------------------------------------------------------------
# 5. Cori Rt
# --------------------------------------------------------------------------
def gi_pmf(maxd=45):
    m, s = PARAMS["GI_MEAN"], PARAMS["GI_SD"]
    a = (m / s) ** 2
    scale = s ** 2 / m
    edges = np.arange(0, maxd + 1)
    cdf = stats.gamma.cdf(edges, a=a, scale=scale)
    w = np.diff(cdf)
    w = np.concatenate([[0.0], w])          # w[0] = 0: no same-day transmission
    return w / w.sum()


def cori_rt(grid, y, dates):
    w = gi_pmf()
    tau = PARAMS["CORI_WINDOW"]
    a0, b0 = PARAMS["CORI_PRIOR_SHAPE"], PARAMS["CORI_PRIOR_MEAN"]
    idx = {d: i for i, d in enumerate(grid)}
    lam = np.zeros(len(y))
    for t in range(len(y)):
        s = 0.0
        for k in range(1, min(len(w), t + 1)):
            s += w[k] * y[t - k]
        lam[t] = s
    out = []
    for d in dates:
        if d not in idx:
            continue
        t = idx[d]
        I = float(np.sum(y[t - tau + 1: t + 1]))
        L = float(np.sum(lam[t - tau + 1: t + 1]))
        if L <= 0:
            continue
        a = a0 + I
        b = 1.0 / (1.0 / b0 + L)
        mean = a * b
        lo, hi = stats.gamma.ppf([0.025, 0.975], a=a, scale=b)
        p_gt1 = float(1 - stats.gamma.cdf(1.0, a=a, scale=b))
        if p_gt1 > 0.90:
            cls = "Growing"
        elif p_gt1 > 0.75:
            cls = "Likely growing"
        elif p_gt1 > 0.25:
            cls = "Not changing"
        elif p_gt1 > 0.10:
            cls = "Likely declining"
        else:
            cls = "Declining"
        out.append(dict(date=str(d), Rt=float(mean), lo=float(lo), hi=float(hi),
                        p_gt1=p_gt1, cdc_class=cls))
    return out


# --------------------------------------------------------------------------
# 6. Change-point search (binary segmentation on log de-spiked daily incidence)
# --------------------------------------------------------------------------
def segment_rss(t, ly):
    if len(t) < 3:
        return 0.0, 0.0
    b, a = np.polyfit(t, ly, 1)
    res = ly - (a + b * t)
    return float(np.sum(res ** 2)), float(b)


def change_point(grid, y, start, anchor, minseg):
    i0 = grid.index(start)
    i1 = grid.index(anchor)
    seg = np.maximum(y[i0:i1 + 1], 0.5)
    ds = grid[i0:i1 + 1]
    t = np.arange(len(seg), dtype=float)
    ly = np.log(seg)
    rss0, b0 = segment_rss(t, ly)
    n = len(seg)
    best = None
    ntests = 0
    for c in range(minseg, n - minseg):
        ntests += 1
        r1, b1 = segment_rss(t[:c], ly[:c])
        r2, b2 = segment_rss(t[c:], ly[c:])
        rss1 = r1 + r2
        if best is None or rss1 < best[0]:
            best = (rss1, c, b1, b2)
    if best is None:
        return None
    rss1, c, b1, b2 = best
    df1, df2 = 2, n - 4
    F = ((rss0 - rss1) / df1) / (rss1 / max(df2, 1))
    p = float(1 - stats.f.cdf(F, df1, max(df2, 1)))
    return dict(minseg=minseg, cp_date=str(ds[c]), n_points=n, n_tests=ntests,
                pre_weekly=math.exp(7 * b1), post_weekly=math.exp(7 * b2),
                whole_weekly=math.exp(7 * b0), F=float(F), p_raw=p,
                p_bonf=float(min(1.0, p * ntests)))


def forced_split(grid, y, start, anchor, cp_date):
    i0, i1 = grid.index(start), grid.index(anchor)
    seg = np.maximum(y[i0:i1 + 1], 0.5)
    ds = grid[i0:i1 + 1]
    c = ds.index(cp_date)
    t = np.arange(len(seg), dtype=float)
    ly = np.log(seg)
    _, b1 = segment_rss(t[:c], ly[:c])
    _, b2 = segment_rss(t[c:], ly[c:])
    return dict(cp_date=str(cp_date), pre_weekly=math.exp(7 * b1),
                post_weekly=math.exp(7 * b2))


# --------------------------------------------------------------------------
# 7. Overdispersed terminal test on weekly blocks
# --------------------------------------------------------------------------
def overdispersed_wow(now_total, prev_total, phi):
    """Two-sample test for a change in a Poisson rate with dispersion phi."""
    n1, n2 = prev_total, now_total
    var = phi * (n1 + n2)
    if var <= 0:
        return None
    z = (n2 - n1) / math.sqrt(var)
    p = float(2 * (1 - stats.norm.cdf(abs(z))))
    return dict(prev=n1, now=n2, ratio=(n2 / n1 if n1 else None),
                phi=phi, z=float(z), p=p)


def local_phi(grid, y, anchor, lookback=28):
    i = grid.index(anchor)
    seg = y[i - lookback + 1: i + 1]
    # residual dispersion about a rolling 7-day mean
    res, mus = [], []
    for j in range(len(seg)):
        lo = max(0, j - 3)
        hi = min(len(seg), j + 4)
        mu = float(np.mean(seg[lo:hi]))
        mus.append(mu)
        res.append(seg[j] - mu)
    res, mus = np.array(res), np.array(mus)
    return float(np.sum(res ** 2 / np.maximum(mus, 1e-9)) / max(len(seg) - 1, 1))


# --------------------------------------------------------------------------
# 8. Confounder diagnostics
# --------------------------------------------------------------------------
def like_for_like_partial(metric, anchor, last_sunday):
    """Partial current week (last_sunday+1 .. anchor) vs the same weekdays
    one week earlier -- both from dated cumulatives only."""
    n_days = (anchor - last_sunday).days
    if n_days <= 0:
        return None
    now = cum(metric, anchor) - cum(metric, last_sunday)
    p_end = anchor - timedelta(days=7)
    p_beg = last_sunday - timedelta(days=7)
    if cum(metric, p_end) is None or cum(metric, p_beg) is None:
        return None
    prev = cum(metric, p_end) - cum(metric, p_beg)
    return dict(n_days=n_days, now=now, now_per_day=now / n_days,
                prev=prev, prev_per_day=prev / n_days,
                ratio=(now / prev) if prev else None)


def within_week_droop(grid, y, anchor):
    i = grid.index(anchor)
    wk = y[i - 6: i + 1]
    first4, last3 = float(np.mean(wk[:4])), float(np.mean(wk[4:]))
    return dict(first4=first4, last3=last3, ratio=last3 / first4 if first4 else None,
                daily=[float(v) for v in wk])


def leave_one_out(grid, y, anchor):
    i = grid.index(anchor)
    wk = np.array(y[i - 6: i + 1], dtype=float)
    prev = float(np.mean(y[i - 13: i - 6]))
    loo = []
    for j in range(7):
        keep = np.delete(wk, j)
        loo.append(float(np.mean(keep)))
    two_lowest = float(np.mean(np.sort(wk)[2:]))
    return dict(week_mean=float(np.mean(wk)), prev_week_mean=prev,
                loo_min=min(loo), loo_max=max(loo),
                drop_two_lowest_mean=two_lowest,
                drop_two_lowest_ratio=two_lowest / prev if prev else None)


def day_of_week(grid, y, anchor, lookback=28):
    i = grid.index(anchor)
    seg = y[i - lookback + 1: i + 1]
    ds = grid[i - lookback + 1: i + 1]
    m = float(np.mean(seg))
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    out = {}
    for k, nm in enumerate(names):
        vals = [seg[j] for j in range(len(seg)) if ds[j].weekday() == k]
        out[nm] = float(np.mean(vals) / m) if vals else None
    return out


def mirror_only(mirror_last):
    """Recompute the terminal read on the fallback-free GitHub-mirror horizon."""
    out = {}
    for m in ("cases", "deaths"):
        blocks = trailing_blocks(m, mirror_last, n=4)
        out[m] = blocks
        s1 = span_growth(m, mirror_last, 1)
        s2 = span_growth(m, mirror_last, 2)
        out[m + "_span1"] = s1
        out[m + "_span2"] = s2
        # fortnight test
        a = cum(m, mirror_last) - cum(m, mirror_last - timedelta(days=14))
        b = (cum(m, mirror_last - timedelta(days=14))
             - cum(m, mirror_last - timedelta(days=28)))
        out[m + "_fortnight"] = dict(prev=b, now=a, ratio=a / b if b else None)
    return out


def death_deficit(anchor):
    """Counterfactual: hold deaths-per-case at its preceding-blocks mean and
    let only the lagged case rate move.  Compare with observed deaths."""
    nb = PARAMS["DEATH_RATIO_BLOCKS"]
    ratios = []
    for k in range(1, nb + 1):
        e = anchor - timedelta(days=7 * k)
        b = e - timedelta(days=7)
        c = cum("cases", e) - cum("cases", b)
        d = cum("deaths", e) - cum("deaths", b)
        if c:
            ratios.append(d / c)
    ratio = float(np.mean(ratios)) if ratios else None
    obs = (cum("deaths", anchor) - cum("deaths", anchor - timedelta(days=7))) / 7.0
    out = dict(hist_deaths_per_case=ratio, observed_deaths_per_day=obs, implied={})
    for L in PARAMS["DEATH_LAGS"]:
        e = anchor - timedelta(days=L)
        b = e - timedelta(days=7)
        if cum("cases", e) is None or cum("cases", b) is None:
            continue
        cpd = (cum("cases", e) - cum("cases", b)) / 7.0
        imp = ratio * cpd
        out["implied"][f"lag{L}"] = dict(lagged_cases_per_day=cpd,
                                         implied_deaths_per_day=imp,
                                         deficit=obs - imp,
                                         pct=100 * (obs - imp) / imp if imp else None)
    # incremental deaths per case, last two weeks
    for lbl, k in (("last_week", 0), ("prev_week", 1)):
        e = anchor - timedelta(days=7 * k)
        b = e - timedelta(days=7)
        c = cum("cases", e) - cum("cases", b)
        d = cum("deaths", e) - cum("deaths", b)
        out[f"incremental_dpc_{lbl}"] = d / c if c else None
    return out


def unresolved_pool():
    """cases - deaths - recovered on every row that carries all three."""
    out = []
    for r in ROWS:
        if None not in (r["cases"], r["deaths"], r["recov"]):
            out.append(dict(date=str(r["date"]),
                            pool=r["cases"] - r["deaths"] - r["recov"],
                            outcomes_over_cases=(r["deaths"] + r["recov"]) / r["cases"]))
    return out[-8:]


def isolation_history(anchor, n=6):
    """7-day mean isolation occupancy and confirmations per occupied bed."""
    out = []
    for k in range(n, -1, -1):
        e = anchor - timedelta(days=7 * k)
        b = e - timedelta(days=7)
        vals = [BY_DATE[d]["iso"] for d in BY_DATE
                if b < d <= e and BY_DATE[d]["iso"] is not None]
        if not vals:
            out.append(dict(end=str(e), n_days=0))
            continue
        occ = float(np.mean(vals))
        ce, cb = cum("cases", e), cum("cases", b)
        cpd = (ce - cb) / 7.0 if (ce is not None and cb is not None) else None
        out.append(dict(end=str(e), n_days=len(vals), occupancy=occ,
                        cases_per_day=cpd,
                        yield_per_bed=(cpd / occ) if (cpd and occ) else None))
    return out


def weekly_growth_autocorr(metric, anchor, n=8):
    blocks = trailing_blocks(metric, anchor, n=n)
    pd = [b["per_day"] for b in blocks if b["per_day"]]
    g = [math.log(pd[i] / pd[i - 1]) for i in range(1, len(pd))]
    g = np.array(g)
    if len(g) < 3:
        return None
    gm = g - g.mean()
    r1 = float(np.sum(gm[1:] * gm[:-1]) / np.sum(gm ** 2))
    return dict(growths=[float(x) for x in g], sd=float(g.std(ddof=1)),
                lag1_autocorr=r1, se_approx=1.0 / math.sqrt(len(g)))


def robust_dref(metric, anchor):
    """Median of seven views of the weekly log-growth (Theil-Sen-like)."""
    views, labels = [], []
    for w in (1, 2, 3, 4):
        s = span_growth(metric, anchor, w)
        if s:
            views.append(math.log(s["per_week"]))
            labels.append(f"{w}-week span")
    blocks = trailing_blocks(metric, anchor, n=5)
    pd = [b["per_day"] for b in blocks if b["per_day"]]
    for k in (3, 4, 5):
        if len(pd) >= k:
            seg = np.log(np.array(pd[-k:]))
            b, _ = np.polyfit(np.arange(k, dtype=float), seg, 1)
            views.append(float(b))
            labels.append(f"{k}-block slope")
    v = np.array(views)
    return dict(views=dict(zip(labels, [float(x) for x in v])),
                median=float(np.median(v)), spread=float(v.std(ddof=1)),
                median_weekly=float(math.exp(np.median(v))))


def run_test(metric, anchor, n=8):
    blocks = trailing_blocks(metric, anchor, n=n)
    rs = [b.get("ratio_prev") for b in blocks if b.get("ratio_prev")]
    falling = sum(1 for r in rs if r < 1)
    # run of consecutive falling weeks at the right edge
    run = 0
    for r in reversed(rs):
        if r < 1:
            run += 1
        else:
            break
    return dict(n_weeks=len(rs), n_falling=falling, terminal_falling_run=run,
                p_coinflip_terminal_run=0.5 ** run)


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------
def main():
    ev = dict(params=PARAMS)
    ev["audit"] = audit()

    meta = json.load(open(META_PATH))
    ev["provenance"] = dict(
        mirror={k: dict(col=v["column"], latest_date=v["latest_date"],
                        latest_value=v["latest_value"])
                for k, v in meta["github"]["files"].items()},
        insp_fallback_anchor_row=meta["insp_fallback"],
        recent_gap_fallbacks=[x for x in meta["insp_gap_fallbacks"]
                              if x.get("date", "") >= "2026-09-19"],
        conflict_dates=[x["date"] for x in meta["github_parser_conflicts"]][-6:],
    )
    with open(OUTDATED_PATH) as fh:
        ev["provenance"]["superseded_reports"] = list(csv.DictReader(fh))

    anchor = date(2026, 9, 26)
    last_sunday = date(2026, 9, 20)
    mirror_last = date(2026, 9, 21)
    ev["anchor"] = dict(date=str(anchor), cases=cum("cases", anchor),
                        deaths=cum("deaths", anchor),
                        last_complete_sunday=str(last_sunday),
                        mirror_last=str(mirror_last))

    # --- de-spiking -------------------------------------------------------
    ev["daily"] = {}
    series = {}
    for m in ("cases", "deaths"):
        grid, raw = daily_incidence(m)
        ds, events = despike(grid, raw)
        series[m] = (grid, ds, raw)
        ev["daily"][m] = dict(
            n=len(grid), first=str(grid[0]), last=str(grid[-1]),
            despike_events=events,
            terminal_14_raw=[float(x) for x in raw[-14:]],
            terminal_14_despiked=[float(x) for x in ds[-14:]],
            despike_identical_since_2026_08_02=bool(
                np.allclose(raw[grid.index(date(2026, 8, 2)):],
                            ds[grid.index(date(2026, 8, 2)):])),
        )

    # --- weekly blocks ----------------------------------------------------
    ev["blocks_trailing7"] = {m: trailing_blocks(m, anchor, n=8) for m in ("cases", "deaths")}
    ev["blocks_sunday"] = {m: sunday_blocks(m, last_sunday, n=8) for m in ("cases", "deaths")}
    ev["spans"] = {m: {f"{w}w": span_growth(m, anchor, w) for w in (1, 2, 3, 4)}
                   for m in ("cases", "deaths")}
    ev["partial_week"] = {m: like_for_like_partial(m, anchor, last_sunday)
                          for m in ("cases", "deaths")}

    # --- estimator ladder -------------------------------------------------
    ev["fits"] = {}
    for m in ("cases", "deaths"):
        grid, ds, _ = series[m]
        ev["fits"][m] = fit_ladder(grid, ds, anchor)

    # --- Cori Rt ----------------------------------------------------------
    rt_dates = [anchor - timedelta(days=7 * k) for k in range(5, -1, -1)]
    ev["rt"] = {}
    for m in ("cases", "deaths"):
        grid, ds, _ = series[m]
        ev["rt"][m] = cori_rt(grid, ds, rt_dates)

    # --- change points ----------------------------------------------------
    start = date.fromisoformat(PARAMS["CP_WINDOW_START"])
    ev["change_points"] = {}
    for m in ("cases", "deaths"):
        grid, ds, _ = series[m]
        ev["change_points"][m] = [change_point(grid, ds, start, anchor, ms)
                                  for ms in PARAMS["CP_MINSEGS"]]
    # re-test the split the 2026-09-22 run located (2026-09-02, pointing down)
    ev["forced_splits"] = {}
    for m in ("cases", "deaths"):
        grid, ds, _ = series[m]
        ev["forced_splits"][m] = [
            forced_split(grid, ds, date(2026, 8, 8), anchor, date(2026, 9, 2)),
            forced_split(grid, ds, date(2026, 8, 8), anchor, date(2026, 9, 12)),
        ]

    # --- terminal significance -------------------------------------------
    ev["terminal_tests"] = {}
    for m in ("cases", "deaths"):
        grid, ds, _ = series[m]
        phi = local_phi(grid, ds, anchor)
        b = trailing_blocks(m, anchor, n=3)
        wk_now, wk_prev = b[-1]["total"], b[-2]["total"]
        fn_now = cum(m, anchor) - cum(m, anchor - timedelta(days=14))
        fn_prev = (cum(m, anchor - timedelta(days=14))
                   - cum(m, anchor - timedelta(days=28)))
        ev["terminal_tests"][m] = dict(
            phi=phi,
            week=overdispersed_wow(wk_now, wk_prev, phi),
            fortnight=overdispersed_wow(fn_now, fn_prev, phi),
        )

    # --- confounders ------------------------------------------------------
    ev["confounders"] = {}
    for m in ("cases", "deaths"):
        grid, ds, _ = series[m]
        ev["confounders"][m] = dict(
            within_week_droop=within_week_droop(grid, ds, anchor),
            leave_one_out=leave_one_out(grid, ds, anchor),
            day_of_week=day_of_week(grid, ds, anchor),
            run_test=run_test(m, anchor),
            autocorr=weekly_growth_autocorr(m, anchor),
            robust_dref=robust_dref(m, anchor),
        )
    ev["mirror_only"] = mirror_only(mirror_last)
    ev["death_deficit"] = death_deficit(anchor)
    ev["unresolved_pool"] = unresolved_pool()
    ev["isolation"] = isolation_history(anchor)

    # new-case tile cross-check: the INSP fallback rows 2026-09-23..25 parsed a
    # tile into `recovered` whose values equal the cumulative case increments.
    tile = []
    for d in (date(2026, 9, 23), date(2026, 9, 24), date(2026, 9, 25)):
        inc = cum("cases", d) - cum("cases", d - timedelta(days=1))
        tile.append(dict(date=str(d), case_increment=inc))
    ev["new_case_tile_crosscheck"] = tile

    with open(OUT_JSON, "w") as fh:
        json.dump(ev, fh, indent=1, default=str)

    # ---------------- human-readable digest ------------------------------
    print("ANCHOR", ev["anchor"])
    print("\nAUDIT", json.dumps(ev["audit"], indent=1, default=str))
    for m in ("cases", "deaths"):
        print(f"\n=== {m.upper()} trailing-7 blocks (reconstruction-free) ===")
        for b in ev["blocks_trailing7"][m]:
            print(f"  {b['end']}  tot={b['total']}  /day={b['per_day'] and round(b['per_day'],2)}"
                  f"  x prev={b.get('ratio_prev') and round(b['ratio_prev'],3)}")
        print(f"--- {m} Sunday-aligned blocks ---")
        for b in ev["blocks_sunday"][m]:
            print(f"  {b['end']}  tot={b['total']}  x prev={b.get('ratio_prev') and round(b['ratio_prev'],3)}")
        print(f"--- {m} spans ---", {k: (v and round(v['per_week'], 4))
                                     for k, v in ev["spans"][m].items()})
        print(f"--- {m} partial week ---", ev["partial_week"][m])
        print(f"--- {m} fits ---")
        for f in ev["fits"][m]:
            print(f"  {f['window']:3d}d  x{f['weekly']:.3f} [{f['weekly_lo']:.3f},{f['weekly_hi']:.3f}]"
                  f"  phi={f['phi']:.2f}  R_WL={f['R_WL']:.3f}  exp14r={f['exp14r']:.3f}"
                  f"  ols=x{f['ols_weekly']:.3f}")
        print(f"--- {m} Rt ---")
        for r in ev["rt"][m]:
            print(f"  {r['date']}  Rt={r['Rt']:.3f} [{r['lo']:.3f},{r['hi']:.3f}]"
                  f"  P(R>1)={r['p_gt1']:.3f}  {r['cdc_class']}")
        print(f"--- {m} change points ---")
        for c in ev["change_points"][m]:
            if c:
                print(f"  minseg={c['minseg']} cp={c['cp_date']} pre=x{c['pre_weekly']:.3f}"
                      f" post=x{c['post_weekly']:.3f} F={c['F']:.2f} p={c['p_raw']:.4f}"
                      f" bonf={c['p_bonf']:.3f} (ntests={c['n_tests']})")
        print(f"--- {m} forced splits ---", ev["forced_splits"][m])
        print(f"--- {m} terminal tests ---", json.dumps(ev["terminal_tests"][m], default=str))
        print(f"--- {m} confounders ---")
        cc = ev["confounders"][m]
        print("   droop:", {k: (round(v, 3) if isinstance(v, float) else v)
                            for k, v in cc["within_week_droop"].items() if k != "daily"},
              "daily:", [round(x, 1) for x in cc["within_week_droop"]["daily"]])
        print("   LOO:", {k: round(v, 3) for k, v in cc["leave_one_out"].items() if v})
        print("   DOW:", {k: round(v, 3) for k, v in cc["day_of_week"].items() if v})
        print("   run:", cc["run_test"])
        print("   autocorr:", {k: (round(v, 4) if isinstance(v, float) else
                                   [round(x, 4) for x in v] if isinstance(v, list) else v)
                               for k, v in cc["autocorr"].items()})
        print("   d_ref:", {k: round(v, 4) for k, v in cc["robust_dref"]["views"].items()},
              "median", round(cc["robust_dref"]["median"], 4),
              "= x", round(cc["robust_dref"]["median_weekly"], 4),
              "spread", round(cc["robust_dref"]["spread"], 4))
    print("\n=== MIRROR-ONLY (through 2026-09-21) ===")
    print(json.dumps(ev["mirror_only"], indent=1, default=str))
    print("\n=== DEATH DEFICIT ===")
    print(json.dumps(ev["death_deficit"], indent=1, default=str))
    print("\n=== UNRESOLVED POOL ===")
    print(json.dumps(ev["unresolved_pool"], indent=1, default=str))
    print("\n=== ISOLATION / YIELD ===")
    print(json.dumps(ev["isolation"], indent=1, default=str))
    print("\n=== NEW-CASE TILE CROSSCHECK ===", ev["new_case_tile_crosscheck"])
    print("\nwrote", OUT_JSON)


if __name__ == "__main__":
    main()


# --------------------------------------------------------------------------
# ADDENDUM (run separately): right-edge de-spike sensitivity.
# The +-5-day median de-spiker fires on the ANCHOR DAY for deaths
# (2026-09-26: raw 49, baseline 20, excess 29 pushed back over the previous
# 7 days).  That is a right-edge intervention and it makes the daily-
# resolution death estimators look steeper than the raw data do.  The
# weekly block figures, the span arithmetic, d_ref and the week/fortnight
# tests are all computed from dated CUMULATIVE differences and are
# untouched.  This addendum recomputes the affected estimators on the RAW
# daily series so both readings can be reported.
# --------------------------------------------------------------------------
def despike_sensitivity():
    anchor = date(2026, 9, 26)
    start = date.fromisoformat(PARAMS["CP_WINDOW_START"])
    rt_dates = [anchor - timedelta(days=7 * k) for k in range(2, -1, -1)]
    out = {}
    for m in ("cases", "deaths"):
        grid, raw = daily_incidence(m)
        ds, _ = despike(grid, raw)
        rec = {}
        for lbl, y in (("despiked", ds), ("raw", raw)):
            rec[lbl] = dict(
                fits=[{k: v for k, v in f.items()
                       if k in ("window", "weekly", "weekly_lo", "weekly_hi", "phi")}
                      for f in fit_ladder(grid, y, anchor)],
                rt=cori_rt(grid, y, rt_dates),
                cp=[change_point(grid, y, start, anchor, ms)
                    for ms in PARAMS["CP_MINSEGS"]],
            )
        out[m] = rec
    return out


if __name__ == "__main__" and os.environ.get("DESPIKE_SENS"):
    s = despike_sensitivity()
    for m in ("cases", "deaths"):
        print(f"\n########## {m.upper()} ##########")
        for lbl in ("despiked", "raw"):
            print(f"  --- {lbl} ---")
            for f in s[m][lbl]["fits"]:
                print(f"    {f['window']:3d}d x{f['weekly']:.3f} "
                      f"[{f['weekly_lo']:.3f},{f['weekly_hi']:.3f}] phi={f['phi']:.2f}")
            for r in s[m][lbl]["rt"]:
                print(f"    Rt {r['date']} = {r['Rt']:.3f} "
                      f"[{r['lo']:.3f},{r['hi']:.3f}] P(R>1)={r['p_gt1']:.3f} {r['cdc_class']}")
            for c in s[m][lbl]["cp"]:
                if c:
                    print(f"    cp minseg={c['minseg']} {c['cp_date']} "
                          f"x{c['pre_weekly']:.3f}->x{c['post_weekly']:.3f} "
                          f"p={c['p_raw']:.4f} bonf={c['p_bonf']:.3f}")
