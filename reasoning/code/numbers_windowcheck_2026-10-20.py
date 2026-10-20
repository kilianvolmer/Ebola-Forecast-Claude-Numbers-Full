#!/usr/bin/env python3.13
"""How much does the GROWTH_WEIGHTS window set drive the shipped answer?

Re-runs the shipped estimator and simulator under five different growth-window weight sets and
under three level-window weight sets, and reports the resulting +4 medians.  Also scores each
set on the same rolling origins as the backtest, so the choice is not purely a matter of taste.
"""
import datetime as dt, importlib.util, math, copy
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("nm", HERE / "numbers_model_2026-10-20.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

FULL = M.load_series(dt.date(2026, 12, 31)); SER = {d: (c, k) for d, c, k in FULL}
ORIGINS = []; d = dt.date(2026, 6, 30)
while d <= dt.date(2026, 10, 13): ORIGINS.append(d); d += dt.timedelta(days=7)

def score(P):
    b, a = [], []
    for o in ORIGINS:
        obs = [x for x in FULL if x[0] <= o]; hs = M.horizons_for(o); ad = obs[-1][0]
        db = M.day_bounds_for(ad, hs); est = M.estimate(obs, P); cp = M.central_path(est, db, P)
        for j, h in enumerate(hs):
            st = ad if j == 0 else h - dt.timedelta(days=7)
            if h in SER and st in SER:
                v = math.log((SER[h][0]-SER[st][0]) / cp[j][0]); b.append(v); a.append(abs(v))
    return np.mean(b), np.mean(a)

obs = M.load_series(dt.date(2026, 10, 20))
SETS = {
 "SHIPPED {10:.10,14:.15,21:.20,28:.25,42:.15,56:.15}": {10:.10,14:.15,21:.20,28:.25,42:.15,56:.15},
 "previous round's {14:.20,21:.25,28:.25,56:.30}":      {14:.20,21:.25,28:.25,56:.30},
 "long-weighted {21:.10,28:.15,35:.20,42:.25,56:.30}":  {21:.10,28:.15,35:.20,42:.25,56:.30},
 "short-weighted {10:.30,14:.30,21:.25,28:.15}":        {10:.30,14:.30,21:.25,28:.15},
 "equal {10,14,21,28,42,56}":                           {10:1/6,14:1/6,21:1/6,28:1/6,42:1/6,56:1/6},
}
print("GROWTH-WINDOW WEIGHT SETS -----------------------------------------------------------")
print(f"{'set':54s} {'r_fit wk':>9} {'r0 wk':>8} {'+1':>6} {'+4':>6} {'+4 cum':>8} "
      f"{'BT bias':>8} {'BT MAE':>7}")
for lab, ws in SETS.items():
    P = copy.deepcopy(M.PARAMS); P["GROWTH_WEIGHTS"] = ws
    est = M.estimate(obs, P)
    hs = M.horizons_for(dt.date(2026,10,20)); db = M.day_bounds_for(est["anchor_date"], hs)
    nc, nd = M.simulate(est, db, 60000, 20261020, P)
    cum = est["anchor_cases"] + np.cumsum(nc, axis=1)
    bb, aa = score(P)
    print(f"{lab:54s} {math.exp(7*est['r_fit']):9.4f} {math.exp(7*est['r0']):8.4f} "
          f"{np.median(nc[:,0]):6.0f} {np.median(nc[:,3]):6.0f} {np.median(cum[:,3]):8.0f} "
          f"{bb:+8.3f} {aa:7.3f}")

LSETS = {
 "SHIPPED {7:.40,10:.25,14:.20,21:.15}": {7:.40,10:.25,14:.20,21:.15},
 "pure 7-day {7:1.0}":                   {7:1.0},
 "long-leaning {7:.2,14:.3,21:.3,28:.2}":{7:.20,14:.30,21:.30,28:.20},
}
print("\nLEVEL-WINDOW WEIGHT SETS ------------------------------------------------------------")
print(f"{'set':42s} {'L0/day':>8} {'+1':>6} {'+4':>6} {'+4 cum':>8} {'BT bias':>8} {'BT MAE':>7}")
for lab, ws in LSETS.items():
    P = copy.deepcopy(M.PARAMS); P["LEVEL_WEIGHTS"] = ws
    est = M.estimate(obs, P)
    hs = M.horizons_for(dt.date(2026,10,20)); db = M.day_bounds_for(est["anchor_date"], hs)
    nc, nd = M.simulate(est, db, 60000, 20261020, P)
    cum = est["anchor_cases"] + np.cumsum(nc, axis=1)
    bb, aa = score(P)
    print(f"{lab:42s} {est['L0']:8.3f} {np.median(nc[:,0]):6.0f} {np.median(nc[:,3]):6.0f} "
          f"{np.median(cum[:,3]):8.0f} {bb:+8.3f} {aa:7.3f}")
