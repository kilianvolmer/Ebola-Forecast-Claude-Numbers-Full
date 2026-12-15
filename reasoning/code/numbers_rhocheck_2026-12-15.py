#!/usr/bin/env python3
"""Round 2026-12-15: two focused questions the main diagnostics could not settle.

R1  THE DIP.  The last two reported days print 0.75x (cases) and 0.65x (deaths) of their own
    trailing 7-day base -- the 9.2nd and 5.2nd percentiles of the record.  Does a dip like that
    rebound?  The whole-record regression in diag Q2 is contaminated by the exponential phase
    (mean forward/base = 1.14 over all origins), so it is re-run on PLATEAU origins only
    (2026-09-01 onward), where the series has no trend.

R2  THE RATIO LEVEL.  Weekly rho oscillates hard (ac1 = -0.60).  A trailing-window ratio and the
    last observation therefore both mis-state the current level.  This fits log(weekly rho) on
    week index over N weeks and reads the FITTED value at the anchor week -- a level and a trend
    estimated jointly -- for N = 6..16, and prices what each implies for the next four windows.

R3  RHO REALISATION.  Across rolling origins, how much of the slope estimated at the origin is
    actually realised over the following 8 and 29 days?  (Sets RHO_DAMP.)
"""
import csv, json, math, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
CUTOFF = dt.date(2026, 12, 15)
PLATEAU_START = dt.date(2026, 9, 1)     # the series has been flat in cases since ~2026-09
OUT = REPO / "reasoning/code/numbers_rhocheck_2026-12-15.json"


def load():
    cases, deaths = {}, {}
    for r in csv.DictReader(SERIES.open()):
        if r["nom"] != "DRC":
            continue
        d = dt.date.fromisoformat(r["date"])
        if d > CUTOFF:
            continue
        if r["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    return cases, deaths


def wrate(s, a, W):
    his = [d for d in s if d <= a]; los = [d for d in s if d <= a - dt.timedelta(days=W)]
    if not his or not los:
        return None
    hi, lo = max(his), max(los); sp = (hi - lo).days
    return (s[hi] - s[lo]) / sp if sp > 0 else None


def fwd(s, a, W):
    his = [d for d in s if d <= a + dt.timedelta(days=W)]; los = [d for d in s if d <= a]
    if not his or not los:
        return None
    hi, lo = max(his), max(los); sp = (hi - lo).days
    return (s[hi] - s[lo]) / sp if sp > 0 else None


def main():
    cases, deaths = load()
    anchor = max(cases)
    R = {"anchor": str(anchor)}

    # ---- R1 dip-rebound, plateau origins only -------------------------------------------
    def dip(s, nlast, horizon, start):
        rows = []
        for d in sorted(s):
            if d < start:
                continue
            last = wrate(s, d, nlast)
            base = wrate(s, d - dt.timedelta(days=nlast), 7)
            nx = fwd(s, d, horizon)
            if last and base and base > 0 and nx:
                rows.append((d, last / base, nx / base))
        if len(rows) < 20:
            return None
        x = np.array([r[1] for r in rows]); y = np.array([r[2] for r in rows])
        b = np.polyfit(np.log(x), np.log(y), 1)
        cur_last = wrate(s, anchor, nlast); cur_base = wrate(s, anchor - dt.timedelta(days=nlast), 7)
        cur = cur_last / cur_base
        lo = x <= np.quantile(x, 0.25)
        return {"n": len(rows), "start": str(start),
                "mean_fwd_all": round(float(y.mean()), 4),
                "mean_fwd_lowest_quartile": round(float(y[lo].mean()), 4),
                "median_fwd_lowest_quartile": round(float(np.median(y[lo])), 4),
                "mean_dip_lowest_quartile": round(float(x[lo].mean()), 4),
                "ols_log_slope": round(float(b[0]), 4), "ols_log_int": round(float(b[1]), 4),
                "corr": round(float(np.corrcoef(np.log(x), np.log(y))[0, 1]), 4),
                "current_dip": round(float(cur), 4),
                "current_base7": round(float(cur_base), 4),
                "fitted_fwd_over_base": round(float(math.exp(b[1] + b[0] * math.log(cur))), 4),
                "fitted_fwd_rate": round(float(cur_base * math.exp(b[1] + b[0] * math.log(cur))), 3)}
    for nm, s in (("cases", cases), ("deaths", deaths)):
        for nl in (1, 2, 3):
            for H in (8, 29):
                R[f"R1_{nm}_{nl}d_fwd{H}"] = dip(s, nl, H, PLATEAU_START)

    # ---- R2 fitted weekly rho at the anchor ----------------------------------------------
    rw = []
    for i in range(18):
        hi = anchor - dt.timedelta(days=7 * i)
        c = wrate(cases, hi, 7); d_ = wrate(deaths, hi, 7)
        if c and d_ is not None and c > 0:
            rw.append(d_ / c)
    fits = {}
    for N in (6, 8, 10, 12, 14, 16, 18):
        if len(rw) < N:
            continue
        y = np.log(np.asarray(rw[:N]))
        x = np.arange(N - 1, -1, -1, dtype=float)       # increasing in time, anchor week = N-1
        A = np.vstack([np.ones_like(x), x]).T
        b, *_ = np.linalg.lstsq(A, y, rcond=None)
        res = y - A @ b
        s2 = float(res @ res) / max(N - 2, 1)
        sx = float(((x - x.mean()) ** 2).sum())
        se_b = math.sqrt(s2 / sx)
        # se of the fitted value AT the anchor week
        xa = float(x[0])                     # x[0] is the ANCHOR week (x increases with recency)
        se_fit = math.sqrt(s2 * (1.0 / N + (xa - x.mean()) ** 2 / sx))
        fits[N] = {"slope": round(float(b[1]), 5), "t": round(float(b[1] / se_b), 3),
                   "fitted_rho_at_anchor": round(float(math.exp(b[0] + b[1] * xa)), 4),
                   "se_log_fit": round(float(se_fit), 4),
                   "resid_sd": round(float(math.sqrt(s2)), 4)}
    R["R2_weekly_rho_newest_first"] = [round(v, 4) for v in rw]
    R["R2_fits"] = fits
    R["R2_last_obs"] = round(rw[0], 4)
    R["R2_mean_last2"] = round(float(np.mean(rw[:2])), 4)
    R["R2_mean_last4"] = round(float(np.mean(rw[:4])), 4)
    R["R2_mean_last8"] = round(float(np.mean(rw[:8])), 4)

    # ---- R3 realisation of the estimated slope -------------------------------------------
    def slope_at(o, N=10):
        v = []
        for k in range(N):
            hi = o - dt.timedelta(days=7 * k)
            c = wrate(cases, hi, 7); d_ = wrate(deaths, hi, 7)
            if c and d_ is not None and c > 0:
                v.append(d_ / c)
        if len(v) < N:
            return None
        y = np.log(np.asarray(v)); x = np.arange(N - 1, -1, -1, dtype=float)
        return float(np.polyfit(x, y, 1)[0])
    rows = []
    o = dt.date(2026, 8, 29)
    while o <= anchor - dt.timedelta(days=29):
        sl = slope_at(o)
        base = wrate(deaths, o, 7) / wrate(cases, o, 7) if wrate(cases, o, 7) else None
        if sl is not None and base:
            for H in (8, 15, 22, 29):
                rc, rd = fwd(cases, o, H), fwd(deaths, o, H)
                if rc and rd is not None:
                    rows.append({"origin": str(o), "H": H, "est": round(sl, 5),
                                 "realised_per_week": round(math.log((rd / rc) / base) / (H / 7.0), 5)})
        o += dt.timedelta(days=7)
    R["R3_rows"] = rows
    for H in (8, 15, 22, 29):
        sub = [r for r in rows if r["H"] == H]
        if len(sub) >= 4:
            x = np.array([r["est"] for r in sub]); y = np.array([r["realised_per_week"] for r in sub])
            R[f"R3_H{H}"] = {"n": len(sub), "mean_est": round(float(x.mean()), 5),
                             "mean_realised": round(float(y.mean()), 5),
                             "ols_slope": round(float(np.polyfit(x, y, 1)[0]), 4),
                             "corr": round(float(np.corrcoef(x, y)[0, 1]), 4)}

    # ---- R4 what the realised rho did over the 8 days after each recent origin -----------
    R["R4_recent"] = []
    for k in range(10):
        o = anchor - dt.timedelta(days=7 * (k + 2))
        base = wrate(deaths, o, 7) / wrate(cases, o, 7)
        rc, rd = fwd(cases, o, 8), fwd(deaths, o, 8)
        if rc:
            R["R4_recent"].append({"origin": str(o), "rho7_at_origin": round(base, 4),
                                   "rho_next8": round(rd / rc, 4),
                                   "ratio": round((rd / rc) / base, 4)})

    # ---- R5 mean reversion: regress log(rho_next8 / rho7_origin) on log(rho7_origin) --------
    pts = []
    o = dt.date(2026, 9, 5)
    while o <= anchor - dt.timedelta(days=8):
        c7, d7 = wrate(cases, o, 7), wrate(deaths, o, 7)
        rc, rd = fwd(cases, o, 8), fwd(deaths, o, 8)
        if c7 and d7 is not None and rc and rd is not None and c7 > 0:
            pts.append((d7 / c7, (rd / rc) / (d7 / c7)))
        o += dt.timedelta(days=1)          # daily origins, overlapping
    x = np.log(np.array([p[0] for p in pts])); y = np.log(np.array([p[1] for p in pts]))
    b = np.polyfit(x, y, 1)
    cur = wrate(deaths, anchor, 7) / wrate(cases, anchor, 7)
    R["R5_meanreversion"] = {
        "n_daily_origins": len(pts), "window": "2026-09-05..anchor-8d",
        "ols_slope": round(float(b[0]), 4), "ols_int": round(float(b[1]), 4),
        "corr": round(float(np.corrcoef(x, y)[0, 1]), 4),
        "current_rho7": round(float(cur), 4),
        "implied_next8_rho": round(float(cur * math.exp(b[1] + b[0] * math.log(cur))), 4),
        "mean_log_ratio": round(float(y.mean()), 4)}

    # ---- R6 the dip, conditioned on the MODEL'S OWN level blend -----------------------------
    #      R1 compares the forward rate with the PRE-DIP 7-day base, which is not what the model
    #      uses.  The model's level is a five-window blend that already contains the dip.  This
    #      asks the question the model actually faces: given a dip of size x at the anchor, what
    #      does the forward rate do relative to THAT blend?
    LW = {7: .2, 10: .2, 14: .2, 21: .2, 28: .2}
    for nm, s_ in (("cases", cases), ("deaths", deaths)):
        rows = []
        for d in sorted(s_):
            if d < PLATEAU_START:
                continue
            last = wrate(s_, d, 2); base = wrate(s_, d - dt.timedelta(days=2), 7)
            if not (last and base and base > 0):
                continue
            num = den = 0.0
            for W, w in LW.items():
                r = wrate(s_, d, W)
                if r:
                    num += w * r; den += w
            L0 = num / den
            rows.append((d, last / base, L0, fwd(s_, d, 8), fwd(s_, d, 29)))
        cur = [r for r in rows if r[0] == anchor][0]
        out = {"live_dip": round(cur[1], 4), "live_L0_blend": round(cur[2], 3)}
        for H, idx in ((8, 3), (29, 4)):
            ok = [r for r in rows if r[idx] is not None]
            x = np.log([r[1] for r in ok]); y = np.log([r[idx] / r[2] for r in ok])
            b = np.polyfit(x, y, 1)
            out[f"fwd{H}"] = {"n": len(ok), "slope": round(float(b[0]), 4),
                              "corr": round(float(np.corrcoef(x, y)[0, 1]), 4),
                              "mean_fwd_over_L0": round(float(math.exp(y.mean())), 4),
                              "fitted_at_live_dip": round(
                                  float(math.exp(b[1] + b[0] * math.log(cur[1]))), 4)}
        deeper = [str(r[0]) for r in rows if r[1] <= cur[1] and r[3] is not None]
        out["n_plateau_origins_with_dip_at_least_this_deep"] = len(deeper)
        out["those_origins"] = deeper
        R[f"R6_{nm}"] = out

    OUT.write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: v for k, v in R.items() if k != "R3_rows"}, indent=1, default=str))


if __name__ == "__main__":
    main()
