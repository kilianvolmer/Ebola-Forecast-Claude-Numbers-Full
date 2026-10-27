#!/usr/bin/env python3.13
"""Sensitivity of the SHIPPED 2026-10-27 answer to every window set and to the three knobs that
were reconsidered this round.  Each block re-runs the shipped estimator + simulator under the
alternative, prints the resulting medians, and scores the alternative on the same rolling origins
as the backtest, so no choice here is a matter of taste alone.

Blocks: growth-window set, level-window set, rho-window set, GROWTH_PERSISTENCE_WEIGHT,
        RHO_SLOPE_SD / RHO_EPS_SD (the ratio-uncertainty knobs raised this round).
"""
import datetime as dt, importlib.util, math, copy
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("nm", HERE / "numbers_model_2026-10-27.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

FD = dt.date(2026, 10, 27)
FULL = M.load_series(dt.date(2026, 12, 31)); SER = {d: (c, k) for d, c, k in FULL}
ORIGINS = []; d = dt.date(2026, 6, 30)
while d <= dt.date(2026, 10, 20): ORIGINS.append(d); d += dt.timedelta(days=7)
QLEV = np.array([5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]) / 100.0

def score(P, idx=0):
    """central-path bias/MAE on the rolling origins; idx 0 = cases, 1 = deaths"""
    b, a = [], []
    for o in ORIGINS:
        obs = [x for x in FULL if x[0] <= o]; hs = M.horizons_for(o); ad = obs[-1][0]
        db = M.day_bounds_for(ad, hs); est = M.estimate(obs, P); cp = M.central_path(est, db, P)
        for j, h in enumerate(hs):
            st = ad if j == 0 else h - dt.timedelta(days=7)
            if h in SER and st in SER:
                y = SER[h][idx] - SER[st][idx]
                if y > 0 and cp[j][idx] > 0:
                    v = math.log(y / cp[j][idx]); b.append(v); a.append(abs(v))
    return float(np.mean(b)), float(np.mean(a))

def cov_wis(P, metric="cases", n=15000, seed0=4040):
    c50 = []; c90 = []; w = []
    for i, o in enumerate(ORIGINS):
        obs = [x for x in FULL if x[0] <= o]; hs = M.horizons_for(o); ad = obs[-1][0]
        db = M.day_bounds_for(ad, hs); est = M.estimate(obs, P)
        nc, nd = M.simulate(est, db, n, seed0 + i, P)
        sims = nc if metric == "cases" else nd
        k = 0 if metric == "cases" else 1
        for j, h in enumerate(hs):
            st = ad if j == 0 else h - dt.timedelta(days=7)
            if h in SER and st in SER:
                y = SER[h][k] - SER[st][k]
                q = np.percentile(sims[:, j], QLEV * 100)
                c50.append(int(q[4] <= y <= q[14])); c90.append(int(q[0] <= y <= q[18]))
                w.append(float(np.mean(2*np.where(y < q, 1-QLEV, QLEV)*np.abs(y-q))) / max(y, 1))
    return float(np.mean(c50)), float(np.mean(c90)), float(np.mean(w))

OBS = M.load_series(FD)
HS = M.horizons_for(FD)

def run_now(P):
    est = M.estimate(OBS, P)
    db = M.day_bounds_for(est["anchor_date"], HS)
    nc, nd = M.simulate(est, db, 60000, 20261027, P)
    cumc = est["anchor_cases"] + np.cumsum(nc, axis=1)
    cumd = est["anchor_deaths"] + np.cumsum(nd, axis=1)
    return est, nc, nd, cumc, cumd

print("A. GROWTH-WINDOW WEIGHT SETS -------------------------------------------------------")
SETS = {
 "SHIPPED {10:.10,14:.15,21:.20,28:.25,42:.15,56:.15}": {10:.10,14:.15,21:.20,28:.25,42:.15,56:.15},
 "long-weighted {21:.10,28:.15,35:.20,42:.25,56:.30}":  {21:.10,28:.15,35:.20,42:.25,56:.30},
 "short-weighted {10:.30,14:.30,21:.25,28:.15}":        {10:.30,14:.30,21:.25,28:.15},
 "equal {10,14,21,28,42,56}":                           {10:1/6,14:1/6,21:1/6,28:1/6,42:1/6,56:1/6},
 "two rounds ago {14:.20,21:.25,28:.25,56:.30}":        {14:.20,21:.25,28:.25,56:.30},
}
print(f"{'set':54s} {'r_fit wk':>9} {'r0 wk':>8} {'+1':>6} {'+4':>6} {'+4 cum':>8} "
      f"{'BT bias':>8} {'BT MAE':>7}")
for lab, ws in SETS.items():
    P = copy.deepcopy(M.PARAMS); P["GROWTH_WEIGHTS"] = ws
    est, nc, nd, cumc, cumd = run_now(P); bb, aa = score(P)
    print(f"{lab:54s} {math.exp(7*est['r_fit']):9.4f} {math.exp(7*est['r0']):8.4f} "
          f"{np.median(nc[:,0]):6.0f} {np.median(nc[:,3]):6.0f} {np.median(cumc[:,3]):8.0f} "
          f"{bb:+8.3f} {aa:7.3f}")

print("\nB. LEVEL-WINDOW WEIGHT SETS (this round's live question) ---------------------------")
LSETS = {
 "SHIPPED {7:.20,10:.30,14:.30,21:.20}":  {7:.20,10:.30,14:.30,21:.20},
 "prev round {7:.40,10:.25,14:.20,21:.15}": {7:.40,10:.25,14:.20,21:.15},
 "equal {7,10,14,21}":                    {7:.25,10:.25,14:.25,21:.25},
 "no-7 {10:.35,14:.35,21:.30}":           {10:.35,14:.35,21:.30},
 "pure 7-day {7:1.0}":                    {7:1.0},
 "long-leaning {7:.2,14:.3,21:.3,28:.2}": {7:.20,14:.30,21:.30,28:.20},
}
print(f"{'set':42s} {'L0/day':>8} {'/week':>7} {'+1':>6} {'+4':>6} {'+4 cum':>8} "
      f"{'BT bias':>8} {'BT MAE':>7} {'cov50':>6}")
for lab, ws in LSETS.items():
    P = copy.deepcopy(M.PARAMS); P["LEVEL_WEIGHTS"] = ws
    est, nc, nd, cumc, cumd = run_now(P); bb, aa = score(P); c50, c90, _ = cov_wis(P)
    print(f"{lab:42s} {est['L0']:8.3f} {est['L0']*7:7.1f} {np.median(nc[:,0]):6.0f} "
          f"{np.median(nc[:,3]):6.0f} {np.median(cumc[:,3]):8.0f} {bb:+8.3f} {aa:7.3f} {c50:6.2f}")

print("\nC. RHO-WINDOW WEIGHT SETS (the other live question) --------------------------------")
RSETS = {
 "SHIPPED {7:.35,10:.30,14:.25,21:.10}":  {7:.35,10:.30,14:.25,21:.10},
 "prev round {7:.20,14:.30,21:.30,28:.20}": {7:.20,14:.30,21:.30,28:.20},
 "equal {7,10,14,21}":                    {7:.25,10:.25,14:.25,21:.25},
 "pure 7-day {7:1.0}":                    {7:1.0},
 "pure 21-day {21:1.0}":                  {21:1.0},
 "long {14:.25,21:.25,28:.25,42:.25}":    {14:.25,21:.25,28:.25,42:.25},
}
print(f"{'set':42s} {'rho':>7} {'+1 d':>6} {'+4 d':>6} {'+4 cum d':>9} "
      f"{'BT bias':>8} {'BT MAE':>7} {'cov50':>6}")
for lab, ws in RSETS.items():
    P = copy.deepcopy(M.PARAMS); P["RHO_WEIGHTS"] = ws
    est, nc, nd, cumc, cumd = run_now(P); bb, aa = score(P, idx=1)
    c50, c90, _ = cov_wis(P, metric="deaths")
    print(f"{lab:42s} {est['rho']:7.4f} {np.median(nd[:,0]):6.0f} {np.median(nd[:,3]):6.0f} "
          f"{np.median(cumd[:,3]):9.0f} {bb:+8.3f} {aa:7.3f} {c50:6.2f}")

print("\nD. GROWTH_PERSISTENCE_WEIGHT -------------------------------------------------------")
print(f"{'wt':>5} {'r0 wk':>8} {'+1':>6} {'+4':>6} {'+4 cum':>8}")
for wt in (0.00, 0.35, 0.50, 0.65, 1.00):
    P = copy.deepcopy(M.PARAMS); P["GROWTH_PERSISTENCE_WEIGHT"] = wt
    est, nc, nd, cumc, cumd = run_now(P)
    print(f"{wt:5.2f} {math.exp(7*est['r0']):8.4f} {np.median(nc[:,0]):6.0f} "
          f"{np.median(nc[:,3]):6.0f} {np.median(cumc[:,3]):8.0f}")

print("\nE. RATIO-UNCERTAINTY KNOBS raised this round ---------------------------------------")
print(f"{'slope_sd':>9} {'eps_sd':>7} {'+4 d lo90':>10} {'+4 d hi90':>10} {'+4 d logsd':>11} "
      f"{'BT d cov50':>11} {'BT d cov90':>11}")
for ssd in (0.010, 0.020, 0.030):
    for esd in (0.025, 0.045, 0.065):
        P = copy.deepcopy(M.PARAMS); P["RHO_SLOPE_SD"] = ssd; P["RHO_EPS_SD"] = esd
        est, nc, nd, cumc, cumd = run_now(P)
        lo, hi = np.percentile(nd[:, 3], [5, 95]); med = np.median(nd[:, 3])
        c50, c90, _ = cov_wis(P, metric="deaths")
        print(f"{ssd:9.3f} {esd:7.3f} {lo:10.0f} {hi:10.0f} "
              f"{math.log(hi/lo)/(2*1.6449):11.3f} {c50:11.2f} {c90:11.2f}")
