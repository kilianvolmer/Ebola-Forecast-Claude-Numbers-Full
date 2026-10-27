#!/usr/bin/env python3.13
"""Rolling-origin backtest of the shipped procedure (numbers_model_2026-10-27.py).

At each historical pseudo-forecast date the model sees ONLY the series truncated at that date,
re-derives the anchor and the four Sunday horizons by the shipped rules, runs the shipped
estimator and simulator, and is scored against whatever the series has since reported.
A window is scored only if both its boundaries are reported dates (no interpolation in scoring).

PART A  sweeps GROWTH_PERSISTENCE_WEIGHT on the deterministic central path
PART B  scores the full predictive distribution with the shipped parameters
PART C  sweeps GROWTH_SD x WIN_SHOCK_SD on coverage
PART D  sweeps the level-window weight set
PART E  sweeps RHO_ADJ on death bias
PART F  sweeps RHO_WEIGHTS (the ratio-window set)
PART G  sweeps RHO_EPS_SD x K_DAY_DEATHS on the DEATH band coverage
"""
import datetime as dt, importlib.util, math, json, copy
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("nm", HERE / "numbers_model_2026-10-27.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

FULL = M.load_series(dt.date(2026, 12, 31))
SER = {d: (c, k) for d, c, k in FULL}
LAST = max(SER)

ORIGINS = []
d = dt.date(2026, 6, 30)
while d <= dt.date(2026, 10, 20):
    ORIGINS.append(d); d += dt.timedelta(days=7)
print(f"origins: {len(ORIGINS)}  ({ORIGINS[0]} .. {ORIGINS[-1]})   series ends {LAST}")

def setup(origin):
    obs = [o for o in FULL if o[0] <= origin]
    if len(obs) < 20:
        return None
    hs = M.horizons_for(origin)
    anchor_date = obs[-1][0]
    db = M.day_bounds_for(anchor_date, hs)
    targets = []
    for j, h in enumerate(hs):
        start = anchor_date if j == 0 else h - dt.timedelta(days=7)
        if h in SER and start in SER:
            targets.append((j, SER[h][0] - SER[start][0], SER[h][1] - SER[start][1]))
    return obs, hs, db, targets

# ---------------------------------------------------------------- PART A
print("\nPART A - GROWTH_PERSISTENCE_WEIGHT, deterministic central path ------------------")
print(f"{'wt':>5} {'n':>4} {'case bias':>10} {'case +3/+4':>11} {'case MAE':>9} "
      f"{'death bias':>11} {'death MAE':>10}")
bestA = None
for wt in (0.00, 0.20, 0.30, 0.40, 0.45, 0.50, 0.55, 0.60, 0.70, 0.85, 1.00):
    P = copy.deepcopy(M.PARAMS); P["GROWTH_PERSISTENCE_WEIGHT"] = wt
    cb, db_, cb34, ca, da = [], [], [], [], []
    for o in ORIGINS:
        s = setup(o)
        if not s: continue
        obs, hs, dbounds, targets = s
        est = M.estimate(obs, P)
        cp = M.central_path(est, dbounds, P)
        for (j, oc, od) in targets:
            if oc > 0 and cp[j][0] > 0:
                v = math.log(oc / cp[j][0]); cb.append(v); ca.append(abs(v))
                if j >= 2: cb34.append(v)
            if od > 0 and cp[j][1] > 0:
                v = math.log(od / cp[j][1]); db_.append(v); da.append(abs(v))
    print(f"{wt:5.2f} {len(cb):4d} {np.mean(cb):+10.3f} {np.mean(cb34):+11.3f} {np.mean(ca):9.3f} "
          f"{np.mean(db_):+11.3f} {np.mean(da):10.3f}")
    sc = abs(np.mean(cb)) + np.mean(ca)
    if bestA is None or sc < bestA[1]:
        bestA = (wt, sc)
print(f"  -> |bias| + MAE minimised at GROWTH_PERSISTENCE_WEIGHT = {bestA[0]:.2f}")

# ---------------------------------------------------------------- distribution scorer
def score_dist(P, n=30000, seed0=777):
    recs = []
    for i, o in enumerate(ORIGINS):
        s = setup(o)
        if not s: continue
        obs, hs, dbounds, targets = s
        est = M.estimate(obs, P)
        nc, nd = M.simulate(est, dbounds, n, seed0 + i, P)
        for (j, oc, od) in targets:
            for nm, sim, ob in (("cases", nc[:, j], oc), ("deaths", nd[:, j], od)):
                med = float(np.median(sim))
                pit = float((sim < ob).mean() + 0.5 * (sim == ob).mean())
                lo50, hi50 = np.percentile(sim, [25, 75])
                lo90, hi90 = np.percentile(sim, [5, 95])
                recs.append(dict(metric=nm, h=j, obs=ob, med=med, pit=pit,
                                 c50=int(lo50 <= ob <= hi50), c90=int(lo90 <= ob <= hi90),
                                 lg=math.log(ob / med) if ob > 0 and med > 0 else float('nan')))
    return recs

def summarise(recs, label):
    print(f"\n  {label}")
    print(f"    {'':14s} {'n':>4} {'bias':>8} {'MAE':>7} {'cov50':>7} {'cov90':>7}")
    for nm in ("cases", "deaths"):
        sel = [r for r in recs if r["metric"] == nm]
        lg = np.array([r["lg"] for r in sel]); lg = lg[np.isfinite(lg)]
        print(f"    {nm+', all':14s} {len(sel):4d} {lg.mean():+8.3f} {np.abs(lg).mean():7.3f} "
              f"{np.mean([r['c50'] for r in sel]):7.2f} {np.mean([r['c90'] for r in sel]):7.2f}")
        for j in range(4):
            s2 = [r for r in sel if r["h"] == j]
            if not s2: continue
            l2 = np.array([r["lg"] for r in s2]); l2 = l2[np.isfinite(l2)]
            print(f"    {'  +'+str(j+1):14s} {len(s2):4d} {l2.mean():+8.3f} {np.abs(l2).mean():7.3f} "
                  f"{np.mean([r['c50'] for r in s2]):7.2f} {np.mean([r['c90'] for r in s2]):7.2f}")
    for nm in ("cases", "deaths"):
        p = np.array([r["pit"] for r in recs if r["metric"] == nm])
        print(f"    PIT deciles {nm}: {np.histogram(p, bins=10, range=(0,1))[0].tolist()}")

# ---------------------------------------------------------------- PART B
print("\nPART B - full predictive distribution ---------------------------------------------")
# The SHIPPED parameter set is M.PARAMS as it stands (GROWTH_PERSISTENCE_WEIGHT chosen in
# numbers_sweep_2026-10-27.py PART F by proper scoring rule + the Sep-Oct period split, NOT by
# PART A's |bias|+MAE scalarisation above).  Both are scored so the difference is visible.
P0 = copy.deepcopy(M.PARAMS)
summarise(score_dist(P0), f"SHIPPED (persistence {P0['GROWTH_PERSISTENCE_WEIGHT']:.2f})")
PA = copy.deepcopy(M.PARAMS); PA["GROWTH_PERSISTENCE_WEIGHT"] = bestA[0]
summarise(score_dist(PA), f"PART-A |bias|+MAE optimum (persistence {bestA[0]:.2f}) - not shipped")

# ---------------------------------------------------------------- PART C
print("\nPART C - GROWTH_SD x WIN_SHOCK_SD coverage sweep ---------------------------------")
print(f"{'g_sd':>7} {'w_sd':>7} {'c50':>6} {'c90':>6} {'c90 +1':>7} {'c90 +4':>7} {'d50':>6} {'d90':>6}")
for gsd in (0.014, 0.018, 0.022, 0.028):
    for wsd in (0.105, 0.125, 0.140, 0.175):
        P = copy.deepcopy(P0); P["GROWTH_SD"] = gsd; P["WIN_SHOCK_SD"] = wsd
        rs = score_dist(P, n=20000, seed0=4242)
        c = [r for r in rs if r["metric"] == "cases"]; dd = [r for r in rs if r["metric"] == "deaths"]
        c1 = [r for r in c if r["h"] == 0]; c4 = [r for r in c if r["h"] == 3]
        print(f"{gsd:7.3f} {wsd:7.3f} {np.mean([r['c50'] for r in c]):6.2f} "
              f"{np.mean([r['c90'] for r in c]):6.2f} {np.mean([r['c90'] for r in c1]):7.2f} "
              f"{np.mean([r['c90'] for r in c4]):7.2f} {np.mean([r['c50'] for r in dd]):6.2f} "
              f"{np.mean([r['c90'] for r in dd]):6.2f}")

# ---------------------------------------------------------------- PART D
print("\nPART D - level-window weight sets, deterministic central path --------------------")
SETS = {
 "shipped {7:.40,10:.25,14:.20,21:.15}": {7:0.40,10:0.25,14:0.20,21:0.15},
 "pure 7-day baseline      {7:1.0}": {7:1.0},
 "flat {7,10,14,21} equal":          {7:0.25,10:0.25,14:0.25,21:0.25},
 "long-leaning {7:.2,14:.3,21:.3,28:.2}": {7:0.20,14:0.30,21:0.30,28:0.20},
 "very recent {7:.6,10:.4}":         {7:0.60,10:0.40},
}
for lab, ws in SETS.items():
    P = copy.deepcopy(P0); P["LEVEL_WEIGHTS"] = ws
    cb, ca = [], []
    for o in ORIGINS:
        s = setup(o)
        if not s: continue
        obs, hs, dbounds, targets = s
        est = M.estimate(obs, P); cp = M.central_path(est, dbounds, P)
        for (j, oc, od) in targets:
            if oc > 0 and cp[j][0] > 0:
                v = math.log(oc / cp[j][0]); cb.append(v); ca.append(abs(v))
    print(f"   {lab:42s} n={len(cb):3d}  bias {np.mean(cb):+.3f}  MAE {np.mean(ca):.3f}")

# ---------------------------------------------------------------- PART E
print("\nPART E - RHO_ADJ sweep (death bias, central path) --------------------------------")
for adj in (0.96, 0.98, 1.00, 1.02, 1.04):
    P = copy.deepcopy(P0); P["RHO_ADJ"] = adj
    db_ = []
    for o in ORIGINS:
        s = setup(o)
        if not s: continue
        obs, hs, dbounds, targets = s
        est = M.estimate(obs, P); cp = M.central_path(est, dbounds, P)
        for (j, oc, od) in targets:
            if od > 0 and cp[j][1] > 0:
                db_.append(math.log(od / cp[j][1]))
    print(f"   RHO_ADJ {adj:.3f}: death central bias {np.mean(db_):+.4f}  (n={len(db_)})")
print("\nDONE")

# ---------------------------------------------------------------- PART F
print("\nPART F - RHO_WEIGHTS (ratio-window set), deterministic death path ---------------")
RSETS = {
 "shipped {7:.25,10:.25,14:.25,21:.25}":  {7:0.25,10:0.25,14:0.25,21:0.25},
 "prev round {7:.20,14:.30,21:.30,28:.20}": {7:0.20,14:0.30,21:0.30,28:0.20},
 "short {7:.40,10:.30,14:.30}":           {7:0.40,10:0.30,14:0.30},
 "long  {14:.25,21:.25,28:.25,42:.25}":   {14:0.25,21:0.25,28:0.25,42:0.25},
 "pure 7-day {7:1.0}":                    {7:1.0},
 "pure 21-day {21:1.0}":                  {21:1.0},
}
for lab, ws in RSETS.items():
    P = copy.deepcopy(P0); P["RHO_WEIGHTS"] = ws
    db_, da = [], []
    for o in ORIGINS:
        s_ = setup(o)
        if not s_: continue
        obs, hs, dbounds, targets = s_
        est = M.estimate(obs, P); cp = M.central_path(est, dbounds, P)
        for (j, oc, od) in targets:
            if od > 0 and cp[j][1] > 0:
                v = math.log(od / cp[j][1]); db_.append(v); da.append(abs(v))
    print(f"   {lab:42s} n={len(db_):3d}  death bias {np.mean(db_):+.3f}  MAE {np.mean(da):.3f}")

# ---------------------------------------------------------------- PART G
print("\nPART G - RHO_EPS_SD x K_DAY_DEATHS, DEATH band coverage -------------------------")
print(f"{'eps':>7} {'k_d':>6} {'d50':>6} {'d90':>6} {'d50 +1':>7} {'d50 +4':>7} {'c50':>6} {'c90':>6}"
      f" {'d WIS':>8}")
QL = np.array([5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95], float) / 100.0
def wis(sim, obs_):
    q = np.percentile(sim, QL * 100)
    return float(np.mean(2 * np.where(obs_ < q, (1 - QL), QL) * np.abs(obs_ - q)))
for eps in (0.025, 0.040, 0.050, 0.065, 0.085):
    for kd in (40.0, 60.0, 90.0):
        P = copy.deepcopy(P0); P["RHO_EPS_SD"] = eps; P["K_DAY_DEATHS"] = kd
        rs = []
        for i, o in enumerate(ORIGINS):
            s_ = setup(o)
            if not s_: continue
            obs, hs, dbounds, targets = s_
            est = M.estimate(obs, P)
            nc, nd = M.simulate(est, dbounds, 20000, 909 + i, P)
            for (j, oc, od) in targets:
                for nm, sim, ob in (("cases", nc[:, j], oc), ("deaths", nd[:, j], od)):
                    lo50, hi50 = np.percentile(sim, [25, 75]); lo90, hi90 = np.percentile(sim, [5, 95])
                    rs.append(dict(metric=nm, h=j, c50=int(lo50 <= ob <= hi50),
                                   c90=int(lo90 <= ob <= hi90),
                                   wis=wis(sim, ob) / max(ob, 1)))
        d = [r for r in rs if r["metric"] == "deaths"]; c = [r for r in rs if r["metric"] == "cases"]
        d1 = [r for r in d if r["h"] == 0]; d4 = [r for r in d if r["h"] == 3]
        print(f"{eps:7.3f} {kd:6.0f} {np.mean([r['c50'] for r in d]):6.2f} "
              f"{np.mean([r['c90'] for r in d]):6.2f} {np.mean([r['c50'] for r in d1]):7.2f} "
              f"{np.mean([r['c50'] for r in d4]):7.2f} {np.mean([r['c50'] for r in c]):6.2f} "
              f"{np.mean([r['c90'] for r in c]):6.2f} {np.mean([r['wis'] for r in d]):8.4f}")
print("\nDONE (parts F,G)")
