#!/usr/bin/env python3.13
"""Finer sweeps with a period split, round 2026-11-10.

PART B2  GROWTH_PERSISTENCE_WEIGHT, finely, split into the July-August DECLINE origins and the
         September-October PLATEAU origins (the regime we are actually forecasting from)
PART D2  LEVEL_WEIGHTS, same split
PART R2  RHO_WEIGHTS, same split, deaths only
PART H   horizon-by-horizon coverage of the finally chosen set
"""
import datetime as dt, importlib.util, math, json
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location("m", REPO / "reasoning/code/numbers_model_2026-11-10.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
bt = importlib.util.spec_from_file_location("b", REPO / "reasoning/code/numbers_backtest_2026-11-10.py")
# (re-implement the small helpers rather than exec the backtest, which would re-run everything)

LAST = dt.date(2026, 11, 7)
ORIGINS = [dt.date(2026, 11, 3) - dt.timedelta(days=7 * k) for k in range(1, 20)]
ORIGINS = [o for o in ORIGINS if o >= dt.date(2026, 7, 14)]
ORIGINS.reverse()
SPLIT = dt.date(2026, 9, 1)       # origins on/after this are the plateau regime
N_BT = 40_000
full_cases, full_deaths = M.load_series(dt.date(2026, 12, 31))

def observed(series, anchor, horizons, h, typ):
    hdate = horizons[h]
    if hdate > LAST: return None
    base = anchor if h == 0 else horizons[h - 1]
    hv = max((d for d in series if d <= hdate), default=None)
    bv = max((d for d in series if d <= base), default=None)
    if hv is None or bv is None: return None
    if typ == "cumulative": return series[hv]
    return series[hv] - series[bv] if hv > bv else None

def wis(q, y):
    return sum(2 * ((y - v) * a if y >= v else (v - y) * (1 - a))
               for a, v in zip(M.QLEVELS, q)) / len(M.QLEVELS)

def run(P, n=N_BT, seed0=4242):
    recs = []
    for i, od in enumerate(ORIGINS):
        fr = M.frame(od, cutoff=od)
        est = M.estimate(fr, P)
        sim = M.simulate(fr, est, n_paths=n, seed=seed0 + 31 * i, P=P)
        for metric in ("cases", "deaths"):
            series = full_cases if metric == "cases" else full_deaths
            arr = sim[f"new_{metric}"]
            for h in range(4):
                y = observed(series, fr["anchor_date"], fr["horizons"], h, "new")
                if y is None: continue
                q = np.quantile(arr[:, h], M.QLEVELS)
                recs.append({"origin": od, "metric": metric, "h": h + 1, "obs": float(y),
                             "median": float(q[9]), "rel_wis": wis(q, y) / max(abs(y), 1.0),
                             "log_bias": math.log(max(float(q[9]), .5) / max(y, .5)),
                             "in50": float(q[4]) <= y <= float(q[14]),
                             "in90": float(q[0]) <= y <= float(q[18])})
    return recs

def summ(recs, metric, period=None):
    r = [x for x in recs if x["metric"] == metric and
         (period is None or (x["origin"] >= SPLIT if period == "plateau" else x["origin"] < SPLIT))]
    if not r: return None
    return {"n": len(r), "bias": float(np.mean([x["log_bias"] for x in r])),
            "relMAE": float(np.mean([abs(x["median"]-x["obs"])/max(x["obs"],1) for x in r])),
            "relWIS": float(np.mean([x["rel_wis"] for x in r])),
            "cov50": float(np.mean([x["in50"] for x in r])),
            "cov90": float(np.mean([x["in90"] for x in r]))}

def line(tag, s):
    print(f"    {tag:<22} n={s['n']:>3} bias {s['bias']:+.4f} relMAE {s['relMAE']:.4f} "
          f"relWIS {s['relWIS']:.4f} cov50 {s['cov50']:.2f} cov90 {s['cov90']:.2f}")

OUT = {}
print(f"origins: {len(ORIGINS)}  decline(<{SPLIT}) = "
      f"{sum(1 for o in ORIGINS if o < SPLIT)}   plateau(>={SPLIT}) = {sum(1 for o in ORIGINS if o >= SPLIT)}")

print("\n=== PART B2: GROWTH_PERSISTENCE_WEIGHT, by regime ===")
OUT["B2"] = {}
for g in (0.35, 0.50, 0.65, 0.80, 1.00):
    P = dict(M.PARAMS); P["GROWTH_PERSISTENCE_WEIGHT"] = g
    r = run(P)
    print(f"  persist = {g:.2f}")
    for metric in ("cases", "deaths"):
        for per in (None, "decline", "plateau"):
            s = summ(r, metric, per)
            if s: line(f"{metric}/{per or 'all'}", s); OUT["B2"][f"{g}_{metric}_{per or 'all'}"] = s

print("\n=== PART D2: LEVEL_WEIGHTS, by regime (cases) ===")
OUT["D2"] = {}
for name, lw in (("equal5 7/10/14/21/28", {7: .2, 10: .2, 14: .2, 21: .2, 28: .2}),
                 ("equal4 7/10/14/21", {7: .25, 10: .25, 14: .25, 21: .25}),
                 ("long-lean 14/21/28", {14: .3, 21: .3, 28: .4}),
                 ("equal6 +42", {7: 1/6, 10: 1/6, 14: 1/6, 21: 1/6, 28: 1/6, 42: 1/6})):
    P = dict(M.PARAMS); P["LEVEL_WEIGHTS"] = lw
    r = run(P)
    print(f"  {name}")
    for per in (None, "decline", "plateau"):
        s = summ(r, "cases", per)
        if s: line(per or "all", s); OUT["D2"][f"{name}_{per or 'all'}"] = s

print("\n=== PART R2: RHO_WEIGHTS, by regime (deaths) ===")
OUT["R2"] = {}
for name, rw in (("straddle 7/14/28/56", {7: .25, 14: .25, 28: .30, 56: .20}),
                 ("short 7/10/14", {7: .50, 10: .30, 14: .20}),
                 ("prev 7/10/14/21", {7: .35, 10: .30, 14: .25, 21: .10}),
                 ("long 14/28/42/56", {14: .20, 28: .30, 42: .30, 56: .20})):
    P = dict(M.PARAMS); P["RHO_WEIGHTS"] = rw
    r = run(P)
    print(f"  {name}")
    for per in (None, "decline", "plateau"):
        s = summ(r, "deaths", per)
        if s: line(per or "all", s); OUT["R2"][f"{name}_{per or 'all'}"] = s


print("\n=== PART W2: interval width -- LEVEL_LOGSD x WIN_SHOCK_SD x GROWTH_SD ===")
OUT["W2"] = {}
for ll, ws, gs in ((0.060, 0.125, 0.0180), (0.070, 0.125, 0.0180), (0.080, 0.125, 0.0180),
                   (0.070, 0.100, 0.0180), (0.070, 0.150, 0.0180),
                   (0.070, 0.125, 0.0160), (0.070, 0.125, 0.0200), (0.070, 0.125, 0.0240),
                   (0.060, 0.110, 0.0200), (0.060, 0.100, 0.0220)):
    P = dict(M.PARAMS); P["LEVEL_LOGSD"] = ll; P["WIN_SHOCK_SD"] = ws; P["GROWTH_SD"] = gs
    r = run(P)
    print(f"  lvl={ll:.3f} win={ws:.3f} grw={gs:.4f}")
    for metric in ("cases", "deaths"):
        s_ = summ(r, metric, None)
        line(metric, s_); OUT["W2"][f"{ll}_{ws}_{gs}_{metric}"] = s_
    for h in (1, 4):
        rr = [x for x in r if x["h"] == h and x["metric"] == "cases"]
        print(f"      cases +{h}: cov50 {np.mean([x['in50'] for x in rr]):.2f} "
              f"cov90 {np.mean([x['in90'] for x in rr]):.2f}")

print("\n=== PART J2: GROWTH_DROP_MAX_INFLUENCE by regime ===")
OUT["J2"] = {}
for flag in (False, True):
    P = dict(M.PARAMS); P["GROWTH_DROP_MAX_INFLUENCE"] = flag
    r = run(P)
    print(f"  drop_influential = {flag}")
    for metric in ("cases", "deaths"):
        for per in (None, "decline", "plateau"):
            s_ = summ(r, metric, per)
            if s_: line(f"{metric}/{per or 'all'}", s_); OUT["J2"][f"{flag}_{metric}_{per or 'all'}"] = s_

(REPO / "reasoning/code/numbers_sweep_2026-11-10.json").write_text(json.dumps(OUT, indent=2, default=str))
print("\nwrote numbers_sweep_2026-11-10.json")
