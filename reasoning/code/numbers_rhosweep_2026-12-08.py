#!/usr/bin/env python3.13
"""RHO SWEEP, round 2026-12-08.  -> numbers_rhosweep_2026-12-08.json

Re-prices the ratio block on the rolling-origin backtest WITH the a-priori cap RHO_BETA_CAP in
force, so the verdict is not decided by the three July origins at which the slope estimator reads
an impossible 0.13-0.21/week.  Also sweeps RHO_DAMP, because numbers_rhocheck shows the drift
signal decays fast (76% of the estimated slope realised at 8 days, 12% at 29).
"""
import json, math, datetime as dt, importlib.util
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location(
    "m8", REPO / "reasoning/code/numbers_model_2026-12-08.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
spec2 = importlib.util.spec_from_file_location(
    "bt8", REPO / "reasoning/code/numbers_backtest_2026-12-08.py")

LAG, N_PATHS = 3, 30_000
QS = np.array(M.QLEVELS)
FC, FD = M.load_series(dt.date(2026, 12, 8))
LAST = max(FC)
ORIGINS = []
d = dt.date(2026, 7, 14)
while d <= dt.date(2026, 12, 8):
    ORIGINS.append(d); d += dt.timedelta(days=7)


def obs_inc(series, s_excl, e_incl):
    a = [x for x in series if x <= s_excl]
    if not a: return None
    eff = min(e_incl, LAST)
    if eff <= s_excl: return None
    return (series[max(x for x in series if x <= eff)] - series[max(a)],
            (eff - s_excl).days, (e_incl - s_excl).days)


def wis(lad, y):
    tot = abs(y - lad[9]) / 2.0; wsum = 0.5
    for i in range(9):
        a = QS[i]; lo, hi = lad[i], lad[18 - i]; al = 2 * a
        tot += (al / 2.0) * ((hi - lo) + (2 / al) * max(lo - y, 0) + (2 / al) * max(y - hi, 0))
        wsum += al / 2.0
    return tot / wsum


def run(params, seed0=7):
    rows = []
    for oi, fd in enumerate(ORIGINS):
        fr = M.frame(fd, cutoff=fd - dt.timedelta(days=LAG))
        if (fr["anchor_date"] - min(fr["cases"])).days < 56: continue
        est = M.estimate(fr, P=params)
        sim = M.simulate(fr, est, n_paths=N_PATHS, seed=seed0 * 100000 + oi, P=params)
        q = M.quantiles(sim); a = fr["anchor_date"]
        for k, h in enumerate(fr["horizons"]):
            st = a if k == 0 else h - dt.timedelta(days=7)
            for metric, src in (("cases", FC), ("deaths", FD)):
                got = obs_inc(src, st, h)
                if got is None: continue
                y, dobs, dwant = got
                if dobs < dwant: continue
                lad = q[(metric, "new")][:, k].astype(float)
                rows.append({"origin": str(fd), "h": k + 1, "metric": metric, "obs": int(y),
                             "logratio": math.log(max(y, 1) / max(lad[9], 1)),
                             "in50": bool(lad[4] <= y <= lad[14]),
                             "in90": bool(lad[0] <= y <= lad[18]),
                             "relwis": wis(lad, y) / max(y, 1),
                             "abserr": abs(y - lad[9]) / max(y, 1)})
    return rows


def summ(rows, metric, cond=lambda r: True):
    s = [r for r in rows if r["metric"] == metric and cond(r)]
    if not s: return None
    return {"n": len(s), "bias": round(float(np.mean([r["logratio"] for r in s])), 4),
            "relMAE": round(float(np.mean([r["abserr"] for r in s])), 4),
            "relWIS": round(float(np.mean([r["relwis"] for r in s])), 4),
            "cov50": round(float(np.mean([r["in50"] for r in s])), 4),
            "cov90": round(float(np.mean([r["in90"] for r in s])), 4)}


VARIANTS = {
    "V0_flat_no_drift":             dict(RHO_RECENTRE=False, RHO_BETA=0.0),
    "V1_keep35_damp085":            dict(RHO_PERSISTENCE_WEIGHT=0.65),
    "V2_keep55_damp085":            dict(),
    "V3_keep55_damp070":            dict(RHO_DAMP=0.70),
    "V4_keep55_damp060":            dict(RHO_DAMP=0.60),
    "V5_keep75_damp070":            dict(RHO_PERSISTENCE_WEIGHT=0.25, RHO_DAMP=0.70),
    "V6_keep35_damp070":            dict(RHO_PERSISTENCE_WEIGHT=0.65, RHO_DAMP=0.70),
    "V7_keep55_damp085_nocap":      dict(RHO_BETA_CAP=None),
    "V8_keep55_damp085_cap0020":    dict(RHO_BETA_CAP=0.020),
}
OUT = {}
PLAT = lambda r: r["origin"] >= "2026-10-06"
POST = lambda r: r["origin"] >= "2026-09-01"
for name, over in VARIANTS.items():
    p = dict(M.PARAMS); p.update(over)
    rr = run(p)
    OUT[name] = {
        "deaths_all": summ(rr, "deaths"), "deaths_post_sep": summ(rr, "deaths", POST),
        "deaths_plateau": summ(rr, "deaths", PLAT),
        "cases_all": summ(rr, "cases"), "cases_plateau": summ(rr, "cases", PLAT),
        "deaths_by_h": {h: summ(rr, "deaths", (lambda hh: (lambda r: r["h"] == hh))(h))
                        for h in (1, 2, 3, 4)},
    }
    a, ps, pl = OUT[name]["deaths_all"], OUT[name]["deaths_post_sep"], OUT[name]["deaths_plateau"]
    print(f"{name:28} ALL b{a['bias']:+.4f} W{a['relWIS']:.4f} c50 {a['cov50']:.2f} | "
          f"POST-SEP b{ps['bias']:+.4f} W{ps['relWIS']:.4f} | "
          f"PLATEAU b{pl['bias']:+.4f} W{pl['relWIS']:.4f}")

(REPO / "reasoning/code/numbers_rhosweep_2026-12-08.json").write_text(json.dumps(OUT, indent=1))
print("\nwrote numbers_rhosweep_2026-12-08.json")
