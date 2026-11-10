#!/usr/bin/env python3.13
"""Rolling-origin backtest of the shipped procedure, round 2026-11-10.

Replays the EXACT procedure (same frame rule, same estimator, same Monte Carlo) at historical
pseudo-forecast dates -- Tuesdays, as 2026-11-10 is -- and scores every (origin, horizon) pair
whose horizon date is covered by the series as it now stands.

PART A  coverage and bias of the shipped parameter set
PART B  sweep GROWTH_PERSISTENCE_WEIGHT
PART C  sweep WIN_SHOCK_SD and GROWTH_SD (interval width)
PART D  sweep LEVEL_WEIGHTS sets
PART R  sweep RHO_WEIGHTS sets
Scored by weighted interval score (WIS) over the 19 published quantile levels, plus central
bias, MAE and empirical coverage of the 50% and 90% intervals.
"""
import datetime as dt, importlib.util, math, json, copy
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location("m", REPO / "reasoning/code/numbers_model_2026-11-10.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

LAST = dt.date(2026, 11, 7)
ORIGINS = [dt.date(2026, 11, 3) - dt.timedelta(days=7 * k) for k in range(1, 20)]
# start where every window in every sweep (longest = 56 d) is fully available:
# the series begins 2026-05-14, so the anchor must be >= 2026-07-09.
ORIGINS = [o for o in ORIGINS if o >= dt.date(2026, 7, 14)]
ORIGINS.reverse()
N_BT = 40_000      # paths per backtest origin (the shipped run uses 200 000)

full_cases, full_deaths = M.load_series(dt.date(2026, 12, 31))

def observed(series, anchor, horizons, h, typ):
    """What the series NOW reports for horizon index `h` (0-based); None if not yet covered.

    `new` at +1 is the increment from the ANCHOR to the first horizon (the bridging interval);
    `new` at +2..+4 is the increment from the PREVIOUS HORIZON to this one (7 days).
    """
    hdate = horizons[h]
    if hdate > LAST:
        return None
    base_date = anchor if h == 0 else horizons[h - 1]
    hv = max((d for d in series if d <= hdate), default=None)
    bv = max((d for d in series if d <= base_date), default=None)
    if hv is None or bv is None:
        return None
    if typ == "cumulative":
        return series[hv]
    if hv <= bv:
        return None
    return series[hv] - series[bv]

def wis(qvals, y, levels=M.QLEVELS):
    """Weighted interval score == mean pinball loss over the quantile levels (x2)."""
    s = 0.0
    for a, q in zip(levels, qvals):
        s += 2 * ((y - q) * a if y >= q else (q - y) * (1 - a))
    return s / len(levels)

def run(P, origins=ORIGINS, n=N_BT, seed0=909):
    recs = []
    for i, od in enumerate(origins):
        fr = M.frame(od, cutoff=od)
        est = M.estimate(fr, P)
        sim = M.simulate(fr, est, n_paths=n, seed=seed0 + 17 * i, P=P)
        for mi, metric in enumerate(("cases", "deaths")):
            series = full_cases if metric == "cases" else full_deaths
            for typ in ("new", "cumulative"):
                key = f"{typ.replace('cumulative','cum')}_{metric}"
                arr = sim[key]
                for h in range(4):
                    y = observed(series, fr["anchor_date"], fr["horizons"], h, typ)
                    if y is None:
                        continue
                    q = np.quantile(arr[:, h], M.QLEVELS)
                    med = float(q[9])
                    recs.append({"origin": od.isoformat(), "metric": metric, "type": typ,
                                 "h": h + 1, "obs": float(y), "median": med,
                                 "wis": wis(q, y), "rel_wis": wis(q, y) / max(abs(y), 1.0),
                                 "log_bias": math.log(max(med, .5) / max(y, .5)),
                                 "in50": float(q[4]) <= y <= float(q[14]),
                                 "in90": float(q[0]) <= y <= float(q[18])})
    return recs

def summarise(recs, metric=None, typ="new", label=""):
    r = [x for x in recs if x["type"] == typ and (metric is None or x["metric"] == metric)]
    if not r:
        return None
    return {"label": label, "n": len(r),
            "log_bias": float(np.mean([x["log_bias"] for x in r])),
            "mae_rel": float(np.mean([abs(x["median"] - x["obs"]) / max(x["obs"], 1) for x in r])),
            "rel_wis": float(np.mean([x["rel_wis"] for x in r])),
            "cov50": float(np.mean([x["in50"] for x in r])),
            "cov90": float(np.mean([x["in90"] for x in r]))}

def show(s):
    print(f"  {s['label']:<34} n={s['n']:>3}  bias {s['log_bias']:+.4f}  relMAE {s['mae_rel']:.4f}"
          f"  relWIS {s['rel_wis']:.4f}  cov50 {s['cov50']:.2f}  cov90 {s['cov90']:.2f}")

OUT = {}
print(f"origins ({len(ORIGINS)}): {ORIGINS[0]} .. {ORIGINS[-1]}")

print("\n=== PART A: shipped parameter set ===")
base = run(M.PARAMS)
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        s = summarise(base, metric, typ, f"{metric}/{typ}")
        show(s); OUT[f"A_{metric}_{typ}"] = s
print("  -- by horizon (new) --")
for h in (1, 2, 3, 4):
    for metric in ("cases", "deaths"):
        r = [x for x in base if x["type"] == "new" and x["metric"] == metric and x["h"] == h]
        if r:
            print(f"    +{h} {metric:<7} n={len(r):>2} bias {np.mean([x['log_bias'] for x in r]):+.4f}"
                  f"  cov50 {np.mean([x['in50'] for x in r]):.2f}  cov90 {np.mean([x['in90'] for x in r]):.2f}")
            OUT[f"A_h{h}_{metric}"] = {"n": len(r), "bias": float(np.mean([x['log_bias'] for x in r])),
                                       "cov50": float(np.mean([x['in50'] for x in r])),
                                       "cov90": float(np.mean([x['in90'] for x in r]))}

print("\n=== PART B: GROWTH_PERSISTENCE_WEIGHT ===")
OUT["B"] = {}
for g in (0.35, 0.50, 0.65, 0.80, 1.0):
    P = dict(M.PARAMS); P["GROWTH_PERSISTENCE_WEIGHT"] = g
    r = run(P)
    for metric in ("cases", "deaths"):
        s = summarise(r, metric, "new", f"persist={g:.2f} {metric}")
        show(s); OUT["B"][f"{g}_{metric}"] = s

print("\n=== PART C: WIN_SHOCK_SD / GROWTH_SD (width) ===")
OUT["C"] = {}
for ws, gs in ((0.100, 0.0200), (0.125, 0.0200), (0.150, 0.0200),
               (0.125, 0.0160), (0.125, 0.0240), (0.125, 0.0180)):
    P = dict(M.PARAMS); P["WIN_SHOCK_SD"] = ws; P["GROWTH_SD"] = gs
    r = run(P)
    s = summarise(r, None, "new", f"winshock={ws:.3f} growthsd={gs:.4f}")
    show(s); OUT["C"][f"{ws}_{gs}"] = s

print("\n=== PART D: LEVEL_WEIGHTS ===")
OUT["D"] = {}
for name, lw in (("shipped equal5 7/10/14/21/28", {7: .2, 10: .2, 14: .2, 21: .2, 28: .2}),
                 ("equal4 7/10/14/21", {7: .25, 10: .25, 14: .25, 21: .25}),
                 ("7-heavy 7:.40/10:.25/14:.20/21:.15", {7: .40, 10: .25, 14: .20, 21: .15}),
                 ("long-lean 14:.3/21:.3/28:.4", {14: .3, 21: .3, 28: .4}),
                 ("pure 7d", {7: 1.0}), ("equal6 +42", {7: 1/6, 10: 1/6, 14: 1/6, 21: 1/6, 28: 1/6, 42: 1/6})):
    P = dict(M.PARAMS); P["LEVEL_WEIGHTS"] = lw
    r = run(P)
    s = summarise(r, "cases", "new", name)
    show(s); OUT["D"][name] = s

print("\n=== PART R: RHO_WEIGHTS ===")
OUT["R"] = {}
for name, rw in (("shipped 7:.25/14:.25/28:.30/56:.20", {7: .25, 14: .25, 28: .30, 56: .20}),
                 ("prev round 7:.35/10:.30/14:.25/21:.10", {7: .35, 10: .30, 14: .25, 21: .10}),
                 ("long 14:.20/28:.30/42:.30/56:.20", {14: .20, 28: .30, 42: .30, 56: .20}),
                 ("short 7:.50/10:.30/14:.20", {7: .50, 10: .30, 14: .20}),
                 ("equal 7/14/28/56", {7: .25, 14: .25, 28: .25, 56: .25})):
    P = dict(M.PARAMS); P["RHO_WEIGHTS"] = rw
    r = run(P)
    s = summarise(r, "deaths", "new", name)
    show(s); OUT["R"][name] = s

print("\n=== PART J: GROWTH_DROP_MAX_INFLUENCE (robust growth fits) ===")
OUT["J"] = {}
for flag in (False, True):
    P = dict(M.PARAMS); P["GROWTH_DROP_MAX_INFLUENCE"] = flag
    r = run(P)
    for metric in ("cases", "deaths"):
        s_ = summarise(r, metric, "new", f"drop_influential={flag} {metric}")
        show(s_); OUT["J"][f"{flag}_{metric}"] = s_

(REPO / "reasoning/code/numbers_backtest_2026-11-10.json").write_text(json.dumps(OUT, indent=2, default=str))
print("\nwrote numbers_backtest_2026-11-10.json")
