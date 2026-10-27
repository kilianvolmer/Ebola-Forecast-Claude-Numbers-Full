#!/usr/bin/env python3.13
"""Parameter selection by PROPER SCORING RULE for the round 2026-10-27 numbers forecast.

Same rolling origins as numbers_backtest_2026-10-27.py; the scored object is the FULL published
quantile set (weighted interval score over the 19 levels), which is what is actually shipped.

PART F   WIS over GROWTH_PERSISTENCE_WEIGHT, whole record AND split into the Jul-Aug growth
         regime and the Sep-Oct plateau regime (the regime we are forecasting from).
PART F2  WIS by horizon at the candidate weights.
PART L   LEVEL_WEIGHTS candidate sets -- this round's live question, because the 7-day window is
         the one outlier among all window lengths (the 2026-10-17/-10-18 pair splits inside it).
PART R   RHO_WEIGHTS candidate sets, scored on deaths by WIS and by central bias/MAE.
PART H   confirmation run at the chosen set.
"""
import datetime as dt, importlib.util, math, copy
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("nm", HERE / "numbers_model_2026-10-27.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

FULL = M.load_series(dt.date(2026, 12, 31))
SER = {d: (c, k) for d, c, k in FULL}
ORIGINS = []
d = dt.date(2026, 6, 30)
while d <= dt.date(2026, 10, 20):
    ORIGINS.append(d); d += dt.timedelta(days=7)
PLATEAU = [o for o in ORIGINS if o >= dt.date(2026, 9, 1)]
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
    return float(np.mean(np.where(y >= q, lev * (y - q), (1 - lev) * (q - y))))

def run(P, n=20000, seed0=9001):
    rec = []
    for i, o in enumerate(ORIGINS):
        obs, db, targets = setup(o)
        est = M.estimate(obs, P)
        nc, nd = M.simulate(est, db, n, seed0 + i, P)
        for (j, oc, od) in targets:
            for nm, sim, y in (("cases", nc[:, j], oc), ("deaths", nd[:, j], od)):
                q = np.percentile(sim, QLEV * 100)
                med = float(np.median(sim))
                rec.append(dict(origin=o, metric=nm, h=j, y=y, med=med,
                                rwis=pinball(q, QLEV, y) / max(y, 1),
                                above=int(y > med),
                                c50=int(q[4] <= y <= q[14]), c90=int(q[0] <= y <= q[18]),
                                pit=float((sim < y).mean() + 0.5 * (sim == y).mean())))
    return rec

def central(P):
    """deterministic central path bias/MAE, split by metric"""
    out = {"cases": [], "deaths": []}
    for o in ORIGINS:
        obs, db, targets = setup(o)
        est = M.estimate(obs, P); cp = M.central_path(est, db, P)
        for (j, oc, od) in targets:
            if oc > 0 and cp[j][0] > 0: out["cases"].append(math.log(oc / cp[j][0]))
            if od > 0 and cp[j][1] > 0: out["deaths"].append(math.log(od / cp[j][1]))
    return out

print("PART F - WIS over GROWTH_PERSISTENCE_WEIGHT -------------------------------------")
print(f"{'wt':>5} {'rWIS c':>8} {'rWIS d':>8} {'frac>med':>9} {'cov50':>7} {'cov90':>7} "
      f"{'bias all':>9} {'bias Sep-Oct':>13}")
rows = []
for wt in (0.00, 0.20, 0.35, 0.50, 0.65, 0.80, 1.00):
    P = copy.deepcopy(M.PARAMS); P["GROWTH_PERSISTENCE_WEIGHT"] = wt
    r = run(P)
    c = [x for x in r if x["metric"] == "cases"]; dd = [x for x in r if x["metric"] == "deaths"]
    lg = np.array([math.log(x["y"]/x["med"]) for x in c if x["y"] > 0 and x["med"] > 0])
    lp = np.array([math.log(x["y"]/x["med"]) for x in c
                   if x["y"] > 0 and x["med"] > 0 and x["origin"] in PLATEAU])
    rows.append((wt, np.mean([x["rwis"] for x in c]), np.mean([x["rwis"] for x in dd])))
    print(f"{wt:5.2f} {rows[-1][1]:8.4f} {rows[-1][2]:8.4f} {np.mean([x['above'] for x in c]):9.2f} "
          f"{np.mean([x['c50'] for x in c]):7.2f} {np.mean([x['c90'] for x in c]):7.2f} "
          f"{lg.mean():+9.3f} {lp.mean():+13.3f}")
best = min(rows, key=lambda r: r[1] + r[2])
print(f"  -> combined relative WIS minimised at GROWTH_PERSISTENCE_WEIGHT = {best[0]:.2f}"
      f"  (n plateau origins = {len(PLATEAU)})")

print("\nPART F2 - WIS by horizon at the candidate weights --------------------------------")
for wt in (0.20, 0.35, 0.50, 0.65):
    P = copy.deepcopy(M.PARAMS); P["GROWTH_PERSISTENCE_WEIGHT"] = wt
    r = run(P, seed0=1234)
    line = [f"wt {wt:.2f}:"]
    for j in range(4):
        c = [x for x in r if x["metric"] == "cases" and x["h"] == j]
        line.append(f"+{j+1} {np.mean([x['rwis'] for x in c]):.4f}")
    print("   " + "  ".join(line))

print("\nPART L - LEVEL_WEIGHTS candidate sets -------------------------------------------")
LSETS = {
 "SHIPPED  {7:.20,10:.30,14:.30,21:.20}": {7:0.20,10:0.30,14:0.30,21:0.20},
 "prev rnd {7:.40,10:.25,14:.20,21:.15}": {7:0.40,10:0.25,14:0.20,21:0.15},
 "equal    {7,10,14,21}":                 {7:0.25,10:0.25,14:0.25,21:0.25},
 "no-7     {10:.35,14:.35,21:.30}":       {10:0.35,14:0.35,21:0.30},
 "pure 7-day {7:1.0}":                    {7:1.0},
 "very recent {7:.6,10:.4}":              {7:0.60,10:0.40},
 "long-leaning {7:.2,14:.3,21:.3,28:.2}": {7:0.20,14:0.30,21:0.30,28:0.20},
}
print(f"   {'set':40s} {'bias':>8} {'MAE':>7} {'rWIS c':>8} {'cov50':>7} {'L0 now':>8} {'/week':>7}")
obs_now = M.load_series(dt.date(2026, 10, 27))
for lab, ws in LSETS.items():
    P = copy.deepcopy(M.PARAMS); P["LEVEL_WEIGHTS"] = ws
    cen = central(P)["cases"]
    r = run(P, n=15000, seed0=321)
    c = [x for x in r if x["metric"] == "cases"]
    e = M.estimate(obs_now, P)
    print(f"   {lab:40s} {np.mean(cen):+8.3f} {np.mean(np.abs(cen)):7.3f} "
          f"{np.mean([x['rwis'] for x in c]):8.4f} {np.mean([x['c50'] for x in c]):7.2f} "
          f"{e['L0']:8.3f} {e['L0']*7:7.1f}")

print("\nPART R - RHO_WEIGHTS candidate sets (scored on DEATHS) ---------------------------")
RSETS = {
 "SHIPPED  {7:.25,10:.25,14:.25,21:.25}":  {7:0.25,10:0.25,14:0.25,21:0.25},
 "prev rnd {7:.20,14:.30,21:.30,28:.20}":  {7:0.20,14:0.30,21:0.30,28:0.20},
 "short    {7:.35,10:.30,14:.25,21:.10}":  {7:0.35,10:0.30,14:0.25,21:0.10},
 "shorter  {7:.40,10:.30,14:.30}":         {7:0.40,10:0.30,14:0.30},
 "pure 7-day {7:1.0}":                     {7:1.0},
 "pure 14-day {14:1.0}":                   {14:1.0},
 "long     {14:.25,21:.25,28:.25,42:.25}": {14:0.25,21:0.25,28:0.25,42:0.25},
}
print(f"   {'set':40s} {'bias':>8} {'MAE':>7} {'rWIS d':>8} {'cov50':>7} {'cov90':>7} {'rho now':>8}")
for lab, ws in RSETS.items():
    P = copy.deepcopy(M.PARAMS); P["RHO_WEIGHTS"] = ws
    cen = central(P)["deaths"]
    r = run(P, n=15000, seed0=654)
    dd = [x for x in r if x["metric"] == "deaths"]
    e = M.estimate(obs_now, P)
    print(f"   {lab:40s} {np.mean(cen):+8.3f} {np.mean(np.abs(cen)):7.3f} "
          f"{np.mean([x['rwis'] for x in dd]):8.4f} {np.mean([x['c50'] for x in dd]):7.2f} "
          f"{np.mean([x['c90'] for x in dd]):7.2f} {e['rho']:8.4f}")

print("\nPART H - confirmation at the shipped set ----------------------------------------")
r = run(copy.deepcopy(M.PARAMS), n=40000, seed0=20261027)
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
    sp = [x for x in sel if x["origin"] in PLATEAU]
    lsp = np.array([math.log(x["y"]/x["med"]) for x in sp if x["y"] > 0 and x["med"] > 0])
    print(f"      Sep-Oct plateau origins only: n={len(sp)} bias {lsp.mean():+.3f}")
