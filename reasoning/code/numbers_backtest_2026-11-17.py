#!/usr/bin/env python3.13
"""Rolling-origin backtest of the shipped procedure, round 2026-11-17.

Replays the EXACT procedure (same frame rule, same estimator, same Monte Carlo) at historical
pseudo-forecast dates -- Tuesdays, as 2026-11-17 is -- and scores every (origin, horizon) pair
whose horizon date is covered by the series as it now stands.

PART A   coverage and bias of the shipped parameter set, all origins and by horizon
PART A2  the same, split into the July-August DECLINE regime and the Sept-Nov PLATEAU regime
PART B   sweep GROWTH_PERSISTENCE_WEIGHT (all origins and plateau-only)
PART C   sweep WIN_SHOCK_SD / GROWTH_SD / LEVEL_LOGSD (interval width)
PART D   sweep LEVEL_WEIGHTS sets
PART R   sweep RHO_WEIGHTS sets and RHO_BETA
PART K   sweep K_DAY_CASES / K_DAY_DEATHS
PART J   price the GROWTH_DROP_MAX_INFLUENCE robustness variant

Scored by weighted interval score (WIS) over the 19 published quantile levels, plus central
log bias, relative MAE and empirical coverage of the 50% and 90% intervals.
Reported confirmed counts only.
"""
import datetime as dt, importlib.util, math, json
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location("m", REPO / "reasoning/code/numbers_model_2026-11-17.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

LAST = dt.date(2026, 11, 14)                      # last date the series reports
# Tuesdays, newest first, then reversed.  The series begins 2026-05-14, so an origin whose
# anchor is earlier than 2026-07-09 cannot support the longest (56-day) window.
ORIGINS = [dt.date(2026, 11, 10) - dt.timedelta(days=7 * k) for k in range(0, 20)]
ORIGINS = [o for o in ORIGINS if o >= dt.date(2026, 7, 14)]
ORIGINS.reverse()
PLATEAU_FROM = dt.date(2026, 9, 1)                # the regime split used in PART A2 / PART B
N_BT = 40_000                                     # paths per backtest origin (shipped: 200 000)

full_cases, full_deaths = M.load_series(dt.date(2026, 12, 31))


def observed(series, anchor, horizons, h, typ):
    """What the series NOW reports for horizon index `h` (0-based); None if not yet covered.

    `new` at +1 is the increment from the ANCHOR to the first horizon (the bridging interval);
    `new` at +2..+4 is the increment from the PREVIOUS HORIZON to this one (7 days).
    Only FULLY observed windows are scored (no pro-rating here).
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


def run(P, origins=ORIGINS, n=N_BT, seed0=1117):
    recs = []
    for i, od in enumerate(origins):
        fr = M.frame(od, cutoff=od)
        est = M.estimate(fr, P)
        sim = M.simulate(fr, est, n_paths=n, seed=seed0 + 17 * i, P=P)
        for metric in ("cases", "deaths"):
            series = full_cases if metric == "cases" else full_deaths
            for typ in ("new", "cumulative"):
                arr = sim[f"{typ.replace('cumulative', 'cum')}_{metric}"]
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


def summarise(recs, metric=None, typ="new", label="", plateau=None):
    r = [x for x in recs if x["type"] == typ and (metric is None or x["metric"] == metric)]
    if plateau is True:
        r = [x for x in r if dt.date.fromisoformat(x["origin"]) >= PLATEAU_FROM]
    elif plateau is False:
        r = [x for x in r if dt.date.fromisoformat(x["origin"]) < PLATEAU_FROM]
    if not r:
        return None
    return {"label": label, "n": len(r),
            "log_bias": float(np.mean([x["log_bias"] for x in r])),
            "mae_rel": float(np.mean([abs(x["median"] - x["obs"]) / max(x["obs"], 1) for x in r])),
            "rel_wis": float(np.mean([x["rel_wis"] for x in r])),
            "cov50": float(np.mean([x["in50"] for x in r])),
            "cov90": float(np.mean([x["in90"] for x in r]))}


def show(s):
    if s is None:
        return
    print(f"  {s['label']:<40} n={s['n']:>3}  bias {s['log_bias']:+.4f}  relMAE {s['mae_rel']:.4f}"
          f"  relWIS {s['rel_wis']:.4f}  cov50 {s['cov50']:.2f}  cov90 {s['cov90']:.2f}")


OUT = {}
print(f"origins ({len(ORIGINS)}): {ORIGINS[0]} .. {ORIGINS[-1]}   scored against series to {LAST}")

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

print("\n=== PART A2: regime split (plateau = origins from 2026-09-01) ===")
OUT["A2"] = {}
for metric in ("cases", "deaths"):
    for pl, nm in ((False, "decline Jul-Aug"), (True, "plateau Sep-Nov")):
        s = summarise(base, metric, "new", f"{metric} {nm}", plateau=pl)
        show(s); OUT["A2"][f"{metric}_{nm}"] = s

print("\n=== PART B: GROWTH_PERSISTENCE_WEIGHT ===")
OUT["B"] = {}
for g in (0.35, 0.50, 0.65, 0.80, 1.0):
    P = dict(M.PARAMS); P["GROWTH_PERSISTENCE_WEIGHT"] = g
    r = run(P)
    for metric in ("cases", "deaths"):
        s = summarise(r, metric, "new", f"persist={g:.2f} {metric} ALL")
        show(s); OUT["B"][f"{g}_{metric}_all"] = s
        s = summarise(r, metric, "new", f"persist={g:.2f} {metric} plateau", plateau=True)
        show(s); OUT["B"][f"{g}_{metric}_plateau"] = s

print("\n=== PART C: interval width (WIN_SHOCK_SD / GROWTH_SD / LEVEL_LOGSD) ===")
OUT["C"] = {}
for ws, gs, ll in ((0.125, 0.0180, 0.075),     # last round's shipped set
                   (0.115, 0.0170, 0.070),     # this round's shipped set
                   (0.100, 0.0170, 0.070), (0.130, 0.0170, 0.070),
                   (0.115, 0.0150, 0.070), (0.115, 0.0200, 0.070),
                   (0.115, 0.0170, 0.060), (0.115, 0.0170, 0.080)):
    P = dict(M.PARAMS); P["WIN_SHOCK_SD"] = ws; P["GROWTH_SD"] = gs; P["LEVEL_LOGSD"] = ll
    r = run(P)
    for metric in ("cases", "deaths"):
        s = summarise(r, metric, "new", f"ws={ws:.3f} gs={gs:.4f} ll={ll:.3f} {metric}")
        show(s); OUT["C"][f"{ws}_{gs}_{ll}_{metric}"] = s

print("\n=== PART D: LEVEL_WEIGHTS ===")
OUT["D"] = {}
for name, lw in (("shipped equal5 7/10/14/21/28", {7: .2, 10: .2, 14: .2, 21: .2, 28: .2}),
                 ("equal4 7/10/14/21", {7: .25, 10: .25, 14: .25, 21: .25}),
                 ("7-heavy 7:.40/10:.25/14:.20/21:.15", {7: .40, 10: .25, 14: .20, 21: .15}),
                 ("long-lean 14:.3/21:.3/28:.4", {14: .3, 21: .3, 28: .4}),
                 ("pure 7d", {7: 1.0}), ("pure 28d", {28: 1.0}),
                 ("equal6 +42", {7: 1/6, 10: 1/6, 14: 1/6, 21: 1/6, 28: 1/6, 42: 1/6})):
    P = dict(M.PARAMS); P["LEVEL_WEIGHTS"] = lw
    r = run(P)
    s = summarise(r, "cases", "new", name)
    show(s); OUT["D"][name] = s

print("\n=== PART R: RHO_WEIGHTS and RHO_BETA ===")
OUT["R"] = {}
for name, rw in (("shipped 7:.25/14:.25/28:.30/56:.20", {7: .25, 14: .25, 28: .30, 56: .20}),
                 ("short 7:.50/10:.30/14:.20", {7: .50, 10: .30, 14: .20}),
                 ("long 14:.20/28:.30/42:.30/56:.20", {14: .20, 28: .30, 42: .30, 56: .20}),
                 ("equal 7/14/28/56", {7: .25, 14: .25, 28: .25, 56: .25}),
                 ("28-heavy 14:.2/28:.5/56:.3", {14: .2, 28: .5, 56: .3})):
    P = dict(M.PARAMS); P["RHO_WEIGHTS"] = rw
    r = run(P)
    s = summarise(r, "deaths", "new", name)
    show(s); OUT["R"][name] = s
for b in (-0.010, 0.0, 0.006, 0.012):
    P = dict(M.PARAMS); P["RHO_BETA"] = b
    r = run(P)
    s = summarise(r, "deaths", "new", f"RHO_BETA={b:+.3f}")
    show(s); OUT["R"][f"beta_{b}"] = s

print("\n=== PART K: counting-noise k ===")
OUT["K"] = {}
for kc, kd in ((30.0, 62.0), (35.0, 80.0), (45.0, 100.0), (25.0, 55.0)):
    P = dict(M.PARAMS); P["K_DAY_CASES"] = kc; P["K_DAY_DEATHS"] = kd
    r = run(P)
    for metric in ("cases", "deaths"):
        s = summarise(r, metric, "new", f"k_cases={kc} k_deaths={kd} {metric}")
        show(s); OUT["K"][f"{kc}_{kd}_{metric}"] = s

print("\n=== PART J: GROWTH_DROP_MAX_INFLUENCE (robust growth fits) ===")
OUT["J"] = {}
for flag in (False, True):
    P = dict(M.PARAMS); P["GROWTH_DROP_MAX_INFLUENCE"] = flag
    r = run(P)
    for metric in ("cases", "deaths"):
        s = summarise(r, metric, "new", f"drop_influential={flag} {metric}")
        show(s); OUT["J"][f"{flag}_{metric}"] = s
        s = summarise(r, metric, "new", f"drop_influential={flag} {metric} plateau", plateau=True)
        show(s); OUT["J"][f"{flag}_{metric}_plateau"] = s

(REPO / "reasoning/code/numbers_backtest_2026-11-17.json").write_text(json.dumps(OUT, indent=2, default=str))
print("\nwrote numbers_backtest_2026-11-17.json")
