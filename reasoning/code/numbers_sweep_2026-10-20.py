#!/usr/bin/env python3.13
"""Parameter selection by PROPER SCORING RULE, on the same rolling origins as the backtest.

PART F  weighted interval score (WIS) over the 19 published quantile levels, swept over
        GROWTH_PERSISTENCE_WEIGHT -- the criterion that actually matches what is published,
        together with the median-crossing rate and coverage.
PART G  death-band width parameters (RHO_EPS_SD, K_DAY_DEATHS).
PART H  final confirmation run at the chosen set.
"""
import datetime as dt, importlib.util, math, copy
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("nm", HERE / "numbers_model_2026-10-20.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

FULL = M.load_series(dt.date(2026, 12, 31))
SER = {d: (c, k) for d, c, k in FULL}
ORIGINS = []
d = dt.date(2026, 6, 30)
while d <= dt.date(2026, 10, 13):
    ORIGINS.append(d); d += dt.timedelta(days=7)

QLEV = np.array([5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]) / 100.0

def setup(origin):
    obs = [o for o in FULL if o[0] <= origin]
    hs = M.horizons_for(origin)
    anchor_date = obs[-1][0]
    db = M.day_bounds_for(anchor_date, hs)
    targets = []
    for j, h in enumerate(hs):
        start = anchor_date if j == 0 else h - dt.timedelta(days=7)
        if h in SER and start in SER:
            targets.append((j, SER[h][0] - SER[start][0], SER[h][1] - SER[start][1]))
    return obs, db, targets

def pinball(q, lev, y):
    return np.mean(np.where(y >= q, lev * (y - q), (1 - lev) * (q - y)))

def run(P, n=30000, seed0=9001):
    rec = []
    for i, o in enumerate(ORIGINS):
        obs, db, targets = setup(o)
        est = M.estimate(obs, P)
        nc, nd = M.simulate(est, db, n, seed0 + i, P)
        for (j, oc, od) in targets:
            for nm, sim, y in (("cases", nc[:, j], oc), ("deaths", nd[:, j], od)):
                q = np.percentile(sim, QLEV * 100)
                med = float(np.median(sim))
                rec.append(dict(metric=nm, h=j, y=y, med=med,
                                wis=pinball(q, QLEV, y),
                                rwis=pinball(q, QLEV, y) / max(y, 1),   # scale-free
                                above=int(y > med),
                                c50=int(q[4] <= y <= q[14]), c90=int(q[0] <= y <= q[18]),
                                pit=float((sim < y).mean() + 0.5*(sim == y).mean())))
    return rec

print("PART F - WIS sweep over GROWTH_PERSISTENCE_WEIGHT -------------------------------")
print(f"{'wt':>5} {'rWIS c':>8} {'rWIS d':>8} {'frac>med c':>11} {'cov50 c':>8} {'cov90 c':>8} "
      f"{'bias c':>8}")
rows = []
for wt in (0.00, 0.20, 0.35, 0.50, 0.65, 0.80, 1.00):
    P = copy.deepcopy(M.PARAMS); P["GROWTH_PERSISTENCE_WEIGHT"] = wt
    r = run(P, n=20000, seed0=9001)
    c = [x for x in r if x["metric"] == "cases"]; dd = [x for x in r if x["metric"] == "deaths"]
    lg = np.array([math.log(x["y"]/x["med"]) for x in c if x["y"] > 0 and x["med"] > 0])
    rows.append((wt, np.mean([x["rwis"] for x in c]), np.mean([x["rwis"] for x in dd]),
                 np.mean([x["above"] for x in c]), np.mean([x["c50"] for x in c]),
                 np.mean([x["c90"] for x in c]), lg.mean()))
    print(f"{wt:5.2f} {rows[-1][1]:8.4f} {rows[-1][2]:8.4f} {rows[-1][3]:11.2f} "
          f"{rows[-1][4]:8.2f} {rows[-1][5]:8.2f} {rows[-1][6]:+8.3f}")
best = min(rows, key=lambda r: r[1] + r[2])
print(f"  -> combined relative WIS minimised at GROWTH_PERSISTENCE_WEIGHT = {best[0]:.2f}")

print("\nPART F2 - WIS by horizon at the three candidate weights --------------------------")
for wt in (0.20, 0.50, 0.65):
    P = copy.deepcopy(M.PARAMS); P["GROWTH_PERSISTENCE_WEIGHT"] = wt
    r = run(P, n=20000, seed0=1234)
    line = [f"wt {wt:.2f}:"]
    for j in range(4):
        c = [x for x in r if x["metric"] == "cases" and x["h"] == j]
        line.append(f"+{j+1} rWIS {np.mean([x['rwis'] for x in c]):.4f}")
    print("   " + "  ".join(line))

print("\nPART G - death-band width -------------------------------------------------------")
P0 = copy.deepcopy(M.PARAMS); P0["GROWTH_PERSISTENCE_WEIGHT"] = best[0]
for eps in (0.020, 0.025, 0.035, 0.045):
    for kd in (90.0, 45.0):
        P = copy.deepcopy(P0); P["RHO_EPS_SD"] = eps; P["K_DAY_DEATHS"] = kd
        r = run(P, n=20000, seed0=555)
        dd = [x for x in r if x["metric"] == "deaths"]
        print(f"   RHO_EPS_SD {eps:.3f}  K_DAY_DEATHS {kd:5.1f}: cov50 {np.mean([x['c50'] for x in dd]):.2f}"
              f"  cov90 {np.mean([x['c90'] for x in dd]):.2f}  rWIS {np.mean([x['rwis'] for x in dd]):.4f}")

print("\nPART H - confirmation at the chosen set -----------------------------------------")
PF = copy.deepcopy(P0)
r = run(PF, n=40000, seed0=20261020)
for nm in ("cases", "deaths"):
    sel = [x for x in r if x["metric"] == nm]
    lg = np.array([math.log(x["y"]/x["med"]) for x in sel if x["y"] > 0 and x["med"] > 0])
    print(f"   {nm}: n={len(sel)}  bias {lg.mean():+.3f}  MAE {np.abs(lg).mean():.3f}  "
          f"cov50 {np.mean([x['c50'] for x in sel]):.2f}  cov90 {np.mean([x['c90'] for x in sel]):.2f}  "
          f"frac>med {np.mean([x['above'] for x in sel]):.2f}")
    for j in range(4):
        s2 = [x for x in sel if x["h"] == j]
        l2 = np.array([math.log(x["y"]/x["med"]) for x in s2 if x["y"] > 0 and x["med"] > 0])
        print(f"      +{j+1}: n={len(s2):2d} bias {l2.mean():+.3f}  cov50 {np.mean([x['c50'] for x in s2]):.2f}"
              f"  cov90 {np.mean([x['c90'] for x in s2]):.2f}")
    p = np.array([x["pit"] for x in sel])
    print(f"      PIT deciles: {np.histogram(p, bins=10, range=(0,1))[0].tolist()}")
print(f"\nCHOSEN GROWTH_PERSISTENCE_WEIGHT = {best[0]:.2f}")
