#!/usr/bin/env python3
"""Evidence pass for the DRC reported-confirmed numbers forecast, round 2026-12-15.

Reads ONLY data/processed/DRC_numerical_data_daily.csv (the reference series) and the prior
forecast CSVs under forecasts/numbers/.  Forecasts REPORTED CONFIRMED counts only.
No clinical, laboratory, biological or operational content anywhere.

PARTS
  A  trailing-window daily rates (cases, deaths) at the anchor
  B  weekly increments on the Sunday grid and the anchor-aligned (Saturday) grid
  C  quasi-Poisson interval-censored growth fits, cases and deaths
  D  weekday relatives with sampling error
  E  deaths/cases ratio by trailing window, by 14-day block, weekly on the anchor grid
  F  log(weekly rho) on week-index slopes at 4..16 weeks
  G  dispersion: quasi-Poisson phi and NegBin k per day at several windows
  H  reporting gaps / missing-day census / Sunday reporting
  I  anchor-day outlier test (z against same-weekday record)
  J  right-truncation check (last 2 and 3 days vs trailing base)
  K  leave-one-day-out jackknife on the growth fit
  L  step test: last 12 days vs the 14 before
  M  autocorrelation of weekly log changes (cases, deaths, rho)
  N  outcome balance: death share of resolved, resolved per new case (14-day blocks)
  O  mean reversion after a high rho7 episode
  P  scoring of all prior rounds' `new` rows against the realised series
  Q  death-lag scan (CV of weekly deaths / lagged weekly cases)
  R  no-trend moving-block bootstrap on the detrended weekly rho
"""
import csv, json, math, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
CUTOFF = dt.date(2026, 12, 15)
OUT = REPO / "reasoning/code/numbers_evidence_2026-12-15.json"


def load(cutoff=CUTOFF):
    cases, deaths = {}, {}
    with SERIES.open() as fh:
        for r in csv.DictReader(fh):
            if r["nom"] != "DRC":
                continue
            d = dt.date.fromisoformat(r["date"])
            if d > cutoff:
                continue
            if r["national_cumulative_confirmed_cases"].strip():
                cases[d] = int(r["national_cumulative_confirmed_cases"])
            if r["national_cumulative_confirmed_deaths"].strip():
                deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    return cases, deaths


def wrate(series, anchor, W):
    his = [d for d in series if d <= anchor]
    los = [d for d in series if d <= anchor - dt.timedelta(days=W)]
    if not his or not los:
        return None
    hi, lo = max(his), max(los)
    span = (hi - lo).days
    return (series[hi] - series[lo]) / span if span > 0 else None


def wincr(series, anchor, W):
    his = [d for d in series if d <= anchor]
    los = [d for d in series if d <= anchor - dt.timedelta(days=W)]
    if not his or not los:
        return None
    return series[max(his)] - series[max(los)]


def qp_growth(series, anchor, W):
    ds = sorted(d for d in series if anchor - dt.timedelta(days=W) <= d <= anchor)
    iv = []
    for a, b in zip(ds, ds[1:]):
        n = (b - a).days
        iv.append(((b - anchor).days - (n - 1) / 2.0, n, series[b] - series[a]))
    if len(iv) < 4 or sum(y for _, _, y in iv) <= 0:
        return None
    r = 0.0
    a0 = math.log(max(sum(y for _, _, y in iv) / sum(n for _, n, _ in iv), 1e-6))
    for _ in range(200):
        g = np.zeros(2); H = np.zeros((2, 2))
        for mid, n, y in iv:
            mu = n * math.exp(a0 + r * mid)
            g += np.array([y - mu, mid * (y - mu)])
            H += np.array([[mu, mid * mu], [mid * mu, mid * mid * mu]])
        try:
            step = np.linalg.solve(H, g)
        except np.linalg.LinAlgError:
            return None
        a0 += step[0]; r += step[1]
        if max(abs(step)) < 1e-12:
            break
    return r if abs(r) < 0.25 else None


def qp_phi(series, anchor, W):
    """Over-dispersion of daily increments relative to Poisson over the last W days."""
    ds = sorted(d for d in series if anchor - dt.timedelta(days=W) <= d <= anchor)
    inc = [(series[b] - series[a]) / (b - a).days for a, b in zip(ds, ds[1:]) if (b - a).days == 1]
    if len(inc) < 5:
        return None, None
    m = float(np.mean(inc)); v = float(np.var(inc, ddof=1))
    phi = v / m if m > 0 else None
    k = (m * m / (v - m)) if v > m else None       # NegBin k per day
    return phi, k


def weekly_grid(series, end, n=18):
    """Weekly increments ending on `end`, `end`-7, ... newest first."""
    out = []
    for i in range(n):
        hi = end - dt.timedelta(days=7 * i)
        v = wincr(series, hi, 7)
        if v is None:
            break
        out.append(v)
    return out


def main():
    cases, deaths = load()
    anchor = max(max(cases), max(deaths))
    E = {"anchor_date": str(anchor), "anchor_weekday": anchor.strftime("%A"),
         "anchor_cases": cases[anchor], "anchor_deaths": deaths[anchor],
         "n_rows": len(cases), "first_date": str(min(cases)), "cutoff": str(CUTOFF)}

    # --- A ------------------------------------------------------------------------------
    Ws = [5, 7, 9, 10, 12, 14, 18, 21, 24, 28, 35, 42, 56, 84]
    E["A_case_rate"] = {W: (round(wrate(cases, anchor, W), 4) if wrate(cases, anchor, W) else None)
                        for W in Ws}
    E["A_death_rate"] = {W: (round(wrate(deaths, anchor, W), 4) if wrate(deaths, anchor, W) else None)
                         for W in Ws}

    # --- B ------------------------------------------------------------------------------
    sun = anchor - dt.timedelta(days=(anchor.weekday() - 6) % 7)
    if sun > anchor:
        sun -= dt.timedelta(days=7)
    E["B_sunday_grid_end"] = str(sun)
    E["B_cases_sunday"] = weekly_grid(cases, sun)
    E["B_cases_saturday"] = weekly_grid(cases, anchor)
    E["B_deaths_sunday"] = weekly_grid(deaths, sun)
    E["B_deaths_saturday"] = weekly_grid(deaths, anchor)

    # --- C ------------------------------------------------------------------------------
    E["C_growth_cases"] = {W: (round(qp_growth(cases, anchor, W), 6)
                               if qp_growth(cases, anchor, W) is not None else None)
                           for W in [10, 14, 21, 28, 42, 56]}
    E["C_growth_deaths"] = {W: (round(qp_growth(deaths, anchor, W), 6)
                                if qp_growth(deaths, anchor, W) is not None else None)
                            for W in [10, 14, 21, 28, 42, 56]}

    # --- D ------------------------------------------------------------------------------
    def wd(series, days=56):
        ds = sorted(d for d in series if anchor - dt.timedelta(days=days) <= d <= anchor)
        b = {i: [] for i in range(7)}
        for a, c in zip(ds, ds[1:]):
            if (c - a).days == 1:
                b[c.weekday()].append(series[c] - series[a])
        allv = [x for v in b.values() for x in v]
        g = float(np.mean(allv))
        rel = {i: (float(np.mean(b[i])) / g if b[i] else 1.0) for i in range(7)}
        m = float(np.mean(list(rel.values())))
        rel = {i: v / m for i, v in rel.items()}
        sd_rel = float(np.std(list(rel.values()), ddof=1))
        # per-cell sampling se under the observed dispersion
        ncell = float(np.mean([len(b[i]) for i in range(7)]))
        se = float(np.std(allv, ddof=1)) / math.sqrt(ncell) / g
        return {"rel": {str(i): round(v, 4) for i, v in rel.items()},
                "spread_sd": round(sd_rel, 4), "cell_se": round(se, 4)}
    E["D_weekday_cases"] = wd(cases)
    E["D_weekday_deaths"] = wd(deaths)

    # --- E ------------------------------------------------------------------------------
    rho_win = {}
    for W in [7, 14, 21, 28, 42, 56, 84, 112]:
        rc, rd = wrate(cases, anchor, W), wrate(deaths, anchor, W)
        rho_win[W] = round(rd / rc, 4) if rc and rd is not None else None
    E["E_rho_by_window"] = rho_win

    blocks = []
    hi = anchor
    while True:
        lo = hi - dt.timedelta(days=14)
        if lo < min(cases):
            break
        c = wincr(cases, hi, 14); d_ = wincr(deaths, hi, 14)
        if c and d_ is not None:
            blocks.append({"end": str(hi), "cases": c, "deaths": d_, "rho": round(d_ / c, 4)})
        hi = lo
    E["E_rho_14d_blocks_newest_first"] = blocks

    rw = []
    for i in range(18):
        hi = anchor - dt.timedelta(days=7 * i)
        c = wincr(cases, hi, 7); d_ = wincr(deaths, hi, 7)
        if c and d_ is not None and c > 0:
            rw.append({"end": str(hi), "cases": c, "deaths": d_, "rho": round(d_ / c, 4)})
    E["E_rho_weekly_saturday_newest_first"] = rw

    rws = []
    for i in range(18):
        hi = sun - dt.timedelta(days=7 * i)
        c = wincr(cases, hi, 7); d_ = wincr(deaths, hi, 7)
        if c and d_ is not None and c > 0:
            rws.append({"end": str(hi), "cases": c, "deaths": d_, "rho": round(d_ / c, 4)})
    E["E_rho_weekly_sunday_newest_first"] = rws

    # --- F ------------------------------------------------------------------------------
    rhos = [x["rho"] for x in rw]
    def slope(v, n):
        if len(v) < n:
            return None, None
        y = np.log(np.asarray(v[:n], dtype=float))
        x = np.arange(n - 1, -1, -1, dtype=float)
        A = np.vstack([np.ones_like(x), x]).T
        b, res, *_ = np.linalg.lstsq(A, y, rcond=None)
        yh = A @ b
        s2 = float(np.sum((y - yh) ** 2)) / max(n - 2, 1)
        sx = float(np.sum((x - x.mean()) ** 2))
        se = math.sqrt(s2 / sx) if sx > 0 else None
        return float(b[1]), (float(b[1] / se) if se else None)
    E["F_rho_slopes_saturday"] = {n: [round(x, 5) if x is not None else None
                                      for x in slope(rhos, n)]
                                  for n in [4, 6, 8, 10, 12, 14, 16]}
    rhos_sun = [x["rho"] for x in rws]
    E["F_rho_slopes_sunday"] = {n: [round(x, 5) if x is not None else None
                                    for x in slope(rhos_sun, n)]
                                for n in [4, 6, 8, 10, 12, 14, 16]}
    # case weekly trend slopes, both grids
    E["F_case_slopes_saturday"] = {n: [round(x, 5) if x is not None else None
                                       for x in slope(E["B_cases_saturday"], n)]
                                   for n in [4, 6, 8, 10, 12]}
    E["F_case_slopes_sunday"] = {n: [round(x, 5) if x is not None else None
                                     for x in slope(E["B_cases_sunday"], n)]
                                 for n in [4, 6, 8, 10, 12]}
    E["F_death_slopes_saturday"] = {n: [round(x, 5) if x is not None else None
                                        for x in slope(E["B_deaths_saturday"], n)]
                                    for n in [4, 6, 8, 10, 12]}

    # --- G ------------------------------------------------------------------------------
    E["G_dispersion_cases"] = {W: [round(x, 3) if x is not None else None
                                   for x in qp_phi(cases, anchor, W)]
                               for W in [14, 21, 28, 35, 56, 84]}
    E["G_dispersion_deaths"] = {W: [round(x, 3) if x is not None else None
                                    for x in qp_phi(deaths, anchor, W)]
                                for W in [14, 21, 28, 35, 56, 84]}

    # --- H ------------------------------------------------------------------------------
    allday = [min(cases) + dt.timedelta(days=i) for i in range((anchor - min(cases)).days + 1)]
    blank = [d for d in allday if d not in cases and d not in deaths]
    E["H_n_days"] = len(allday)
    E["H_blank_days"] = [str(d) for d in blank]
    E["H_blank_last60"] = [str(d) for d in blank if d > anchor - dt.timedelta(days=60)]
    E["H_cases_only_blank"] = [str(d) for d in allday if d in deaths and d not in cases]
    E["H_deaths_only_blank"] = [str(d) for d in allday if d in cases and d not in deaths]
    suns = [d for d in allday if d.weekday() == 6]
    E["H_sundays_total"] = len(suns)
    E["H_sundays_reported"] = sum(1 for d in suns if d in cases)
    E["H_sundays_last12_reported"] = sum(1 for d in suns[-12:] if d in cases)

    # --- I ------------------------------------------------------------------------------
    def anchor_z(series):
        ds = sorted(series)
        inc = {}
        for a, b in zip(ds, ds[1:]):
            if (b - a).days == 1:
                inc[b] = series[b] - series[a]
        if anchor not in inc:
            return None
        rel = []
        for d, v in inc.items():
            base = wrate(series, d - dt.timedelta(days=1), 7)
            if base and base > 0 and d.weekday() == anchor.weekday():
                rel.append((d, v / base))
        vals = np.array([r for _, r in rel])
        base = wrate(series, anchor - dt.timedelta(days=1), 7)
        mine = inc[anchor] / base if base else None
        return {"increment": inc[anchor], "base7": round(base, 3) if base else None,
                "relative": round(mine, 4) if mine else None,
                "n_sameweekday": len(vals), "mean": round(float(vals.mean()), 4),
                "sd": round(float(vals.std(ddof=1)), 4),
                "z": round(float((mine - vals.mean()) / vals.std(ddof=1)), 3) if mine else None,
                "pct_below": round(float((vals < mine).mean()), 3) if mine else None}
    E["I_anchor_cases"] = anchor_z(cases)
    E["I_anchor_deaths"] = anchor_z(deaths)

    # --- J ------------------------------------------------------------------------------
    def trunc(series, nlast):
        ds = sorted(series)
        out = []
        for i in range(len(ds)):
            d = ds[i]
            lastv = wrate(series, d, nlast)
            base = wrate(series, d - dt.timedelta(days=nlast), 7)
            if lastv and base and base > 0:
                out.append((d, lastv / base))
        vals = np.array([v for _, v in out])
        mine = out[-1][1]
        return {"ratio": round(mine, 4), "n": len(vals),
                "pct_below": round(float((vals < mine).mean()), 3)}
    E["J_trunc_cases_2d"] = trunc(cases, 2)
    E["J_trunc_cases_3d"] = trunc(cases, 3)
    E["J_trunc_deaths_2d"] = trunc(deaths, 2)
    E["J_trunc_deaths_3d"] = trunc(deaths, 3)

    # --- K ------------------------------------------------------------------------------
    GW = {10: 0.10, 14: 0.15, 21: 0.20, 28: 0.25, 42: 0.15, 56: 0.15}
    def wfit(series, drop=None):
        num = den = 0.0
        s = {k: v for k, v in series.items() if k != drop} if drop else series
        for W, w in GW.items():
            r = qp_growth(s, anchor, W)
            if r is not None:
                num += w * r; den += w
        return num / den if den else None
    full = wfit(cases)
    worst, worstd = full, None
    for d in sorted(cases)[-60:]:
        if d == min(cases):
            continue
        r = wfit(cases, drop=d)
        if r is not None and abs(r - full) > abs(worst - full):
            worst, worstd = r, d
    E["K_growth_full"] = round(full, 6)
    E["K_growth_jackknife_worst"] = round(worst, 6)
    E["K_growth_jackknife_day"] = str(worstd)

    # --- L ------------------------------------------------------------------------------
    def step(series):
        r12 = wrate(series, anchor, 12)
        r26 = wrate(series, anchor - dt.timedelta(days=12), 14)
        phi, _ = qp_phi(series, anchor, 56)
        if not r12 or not r26:
            return None
        n1, n2 = 12.0, 14.0
        se = math.sqrt((r12 / n1 + r26 / n2))
        z = (r12 - r26) / se if se > 0 else None
        return {"last12": round(r12, 3), "prev14": round(r26, 3),
                "ratio": round(r12 / r26, 4), "z_poisson": round(z, 3),
                "z_overdisp": round(z / math.sqrt(phi), 3) if phi and phi > 0 else None,
                "phi": round(phi, 3) if phi else None}
    E["L_step_cases"] = step(cases)
    E["L_step_deaths"] = step(deaths)

    # --- M ------------------------------------------------------------------------------
    def ac1(v):
        v = np.asarray(v, dtype=float)
        if len(v) < 5:
            return None
        lg = np.diff(np.log(v[::-1]))
        if len(lg) < 3:
            return None
        return round(float(np.corrcoef(lg[:-1], lg[1:])[0, 1]), 4)
    E["M_ac1_cases_weekly"] = ac1(E["B_cases_saturday"])
    E["M_ac1_deaths_weekly"] = ac1(E["B_deaths_saturday"])
    E["M_ac1_rho_weekly"] = ac1(rhos)
    E["M_ac1_cases_weekly_last16"] = ac1(E["B_cases_saturday"][:16])

    # --- N ------------------------------------------------------------------------------
    rec = {}
    with SERIES.open() as fh:
        for r in csv.DictReader(fh):
            if r["nom"] != "DRC":
                continue
            d = dt.date.fromisoformat(r["date"])
            if d <= CUTOFF and r["national_cumulative_recovered_cases"].strip():
                rec[d] = int(r["national_cumulative_recovered_cases"])
    ob = []
    hi = anchor
    while True:
        lo = hi - dt.timedelta(days=14)
        if lo < min(cases):
            break
        c = wincr(cases, hi, 14); d_ = wincr(deaths, hi, 14); rr = wincr(rec, hi, 14)
        if c and d_ is not None and rr is not None:
            resolved = d_ + rr
            ob.append({"end": str(hi), "new_cases": c, "deaths": d_, "recovered": rr,
                       "death_share_resolved": round(d_ / resolved, 4) if resolved else None,
                       "resolved_per_case": round(resolved / c, 4),
                       "pool_change": c - resolved})
        hi = lo
    E["N_outcome_balance_newest_first"] = ob

    # --- O ------------------------------------------------------------------------------
    ds = sorted(cases)
    rho7 = []
    for d in ds:
        rc, rd = wrate(cases, d, 7), wrate(deaths, d, 7)
        if rc and rd is not None and rc > 0:
            rho7.append((d, rd / rc))
    vals = np.array([v for _, v in rho7])
    cur = rho7[-1][1]
    E["O_rho7_current"] = round(cur, 4)
    E["O_rho7_pct"] = round(float((vals < cur).mean()), 4)
    p90 = float(np.quantile(vals, 0.90))
    E["O_rho7_p90"] = round(p90, 4)
    eps = []
    i = 0
    while i < len(rho7):
        if rho7[i][1] > p90:
            d0, v0 = rho7[i]
            d1 = d0 + dt.timedelta(days=7)
            nxt = [v for d, v in rho7 if d == d1]
            if nxt:
                eps.append(round(nxt[0] / v0, 4))
            i += 7
        else:
            i += 1
    E["O_highrho_followweek_ratios"] = eps
    E["O_highrho_mean"] = round(float(np.mean(eps)), 4) if eps else None
    E["O_highrho_median"] = round(float(np.median(eps)), 4) if eps else None
    E["O_highrho_n_below1"] = int(sum(1 for x in eps if x < 1)) if eps else None

    # --- P: score all prior rounds -------------------------------------------------------
    QN = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
          "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
    QL = [0.05,0.10,0.15,0.20,0.25,0.30,0.35,0.40,0.45,0.50,
          0.55,0.60,0.65,0.70,0.75,0.80,0.85,0.90,0.95]
    scored = []
    for f in sorted((REPO / "forecasts/numbers").glob("*_full.csv")):
        for row in csv.DictReader(f.open()):
            if row["country"] != "DRC" or row["type"] != "new":
                continue
            hd = dt.date.fromisoformat(row["horizon_date"])
            ad = dt.date.fromisoformat(row["anchor_date"])
            prev = ad if row["horizon"] == "+1" else hd - dt.timedelta(days=7)
            s = cases if row["metric"] == "cases" else deaths
            obs_hi = [d for d in s if d <= hd]
            obs_lo = [d for d in s if d <= prev]
            if not obs_hi or not obs_lo or max(obs_hi) <= prev:
                continue
            hi_d, lo_d = max(obs_hi), max(obs_lo)
            span_full = (hd - prev).days
            span_obs = (hi_d - lo_d).days
            obs = s[hi_d] - s[lo_d]
            partial = span_obs < span_full
            obs_pr = obs * span_full / span_obs
            med = float(row["median"])
            if not all(q in row and row[q] for q in QN):
                # the earliest rounds published only median/lo50/hi50/lo90/hi90
                lad, ql = None, None
            else:
                lad = np.array([float(row[q]) for q in QN])
                ql = QL
            if lad is None:
                pct = None
            else:
                pct = float(np.interp(obs_pr, lad, ql)) if lad[0] <= obs_pr <= lad[-1] else (
                    0.0 if obs_pr < lad[0] else 1.0)
            scored.append({"file": f.name, "metric": row["metric"], "horizon": row["horizon"],
                           "horizon_date": str(hd), "obs": obs, "span_obs": span_obs,
                           "span_full": span_full, "partial": partial,
                           "obs_prorated": round(obs_pr, 2), "median": med,
                           "ratio": round(obs_pr / med, 4),
                           "pct": (round(pct, 4) if pct is not None else None),
                           "in50": bool(float(row["lo50"]) <= obs_pr <= float(row["hi50"])),
                           "in90": bool(float(row["lo90"]) <= obs_pr <= float(row["hi90"]))})
    E["P_scored"] = scored
    for m in ("cases", "deaths"):
        full_only = [s for s in scored if s["metric"] == m and not s["partial"]]
        lr = np.log([s["ratio"] for s in full_only])
        E[f"P_summary_{m}"] = {"n": len(full_only), "mean_log": round(float(lr.mean()), 4),
                               "sd_log": round(float(lr.std(ddof=1)), 4),
                               "cov50": round(float(np.mean([s["in50"] for s in full_only])), 4),
                               "cov90": round(float(np.mean([s["in90"] for s in full_only])), 4)}

    # --- Q: death lag --------------------------------------------------------------------
    lagres = {}
    for L in [0, 1, 2, 3, 5, 7, 10, 14]:
        rs = []
        for i in range(14):
            hi = anchor - dt.timedelta(days=7 * i)
            d_ = wincr(deaths, hi, 7)
            c = wincr(cases, hi - dt.timedelta(days=L), 7)
            if c and d_ is not None and c > 0:
                rs.append(d_ / c)
        if len(rs) >= 8:
            lagres[L] = round(float(np.std(rs, ddof=1) / np.mean(rs)), 4)
    E["Q_death_lag_cv"] = lagres

    # --- R: no-trend moving-block bootstrap on weekly rho --------------------------------
    rr = np.asarray(rhos[::-1], dtype=float)           # oldest first
    lr = np.log(rr)
    x = np.arange(len(lr), dtype=float)
    b = np.polyfit(x, lr, 1)
    resid = lr - np.polyval(b, x)
    rng = np.random.default_rng(7)
    L = 3
    obs_last4 = float(np.mean(rr[-4:]))
    cnt = 0
    NB = 20000
    for _ in range(NB):
        out = []
        while len(out) < len(lr):
            st = rng.integers(0, max(len(resid) - L, 1))
            out.extend(resid[st:st + L])
        sim = np.exp(float(np.mean(lr)) + np.asarray(out[:len(lr)]))
        if float(np.mean(sim[-4:])) >= obs_last4:
            cnt += 1
    E["R_bootstrap"] = {"obs_last4_mean_rho": round(obs_last4, 4),
                        "p_no_trend": round(cnt / NB, 5), "n_weeks": len(rr),
                        "fitted_log_slope_per_week": round(float(b[0]), 5)}

    OUT.write_text(json.dumps(E, indent=1, default=str))
    print(json.dumps({k: v for k, v in E.items() if not k.startswith("P_scored")},
                     indent=1, default=str))


if __name__ == "__main__":
    main()
