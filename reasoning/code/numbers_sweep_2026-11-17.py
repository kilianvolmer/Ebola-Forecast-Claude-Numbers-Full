#!/usr/bin/env python3.13
"""Regime-split sweeps for the 2026-11-17 round.

PART D2  LEVEL_WEIGHTS, split into the Jul-Aug DECLINE and Sep-Nov PLATEAU regimes.  The
         all-origin backtest (PART D) prefers longer level windows on relWIS; this part asks
         whether that preference is STABLE across regimes, which is the reason the equal
         five-window blend is kept.
PART W2  interval-width grid: WIN_SHOCK_SD x GROWTH_SD x GROWTH_DF, judged on cov50/cov90
         against nominal 0.50/0.90 as well as relWIS.
PART R2  RHO_WEIGHTS and RHO_BETA split by regime.
Reported confirmed counts only.
"""
import datetime as dt, importlib.util, json
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
bspec = importlib.util.spec_from_file_location("bt", REPO / "reasoning/code/numbers_backtest_2026-11-17.py")
# the backtest module runs its own sweeps on import, so re-implement the thin harness here
mspec = importlib.util.spec_from_file_location("m", REPO / "reasoning/code/numbers_model_2026-11-17.py")
M = importlib.util.module_from_spec(mspec); mspec.loader.exec_module(M)

LAST = dt.date(2026, 11, 14)
ORIGINS = [dt.date(2026, 11, 10) - dt.timedelta(days=7 * k) for k in range(0, 20)]
ORIGINS = [o for o in ORIGINS if o >= dt.date(2026, 7, 14)]
ORIGINS.reverse()
PLATEAU_FROM = dt.date(2026, 9, 1)
N_BT = 40_000
full_cases, full_deaths = M.load_series(dt.date(2026, 12, 31))
OUT = {}


def observed(series, anchor, horizons, h, typ):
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
    return series[hv] - series[bv] if hv > bv else None


def wis(q, y, levels=M.QLEVELS):
    return sum(2 * ((y - v) * a if y >= v else (v - y) * (1 - a)) for a, v in zip(levels, q)) / len(levels)


def run(P, n=N_BT, seed0=2117):
    recs = []
    for i, od in enumerate(ORIGINS):
        fr = M.frame(od, cutoff=od)
        est = M.estimate(fr, P)
        sim = M.simulate(fr, est, n_paths=n, seed=seed0 + 23 * i, P=P)
        for metric in ("cases", "deaths"):
            series = full_cases if metric == "cases" else full_deaths
            arr = sim[f"new_{metric}"]
            for h in range(4):
                y = observed(series, fr["anchor_date"], fr["horizons"], h, "new")
                if y is None:
                    continue
                q = np.quantile(arr[:, h], M.QLEVELS)
                recs.append({"origin": od, "metric": metric, "h": h + 1, "obs": float(y),
                             "median": float(q[9]), "rel_wis": wis(q, y) / max(y, 1.0),
                             "log_bias": float(np.log(max(q[9], .5) / max(y, .5))),
                             "in50": float(q[4]) <= y <= float(q[14]),
                             "in90": float(q[0]) <= y <= float(q[18])})
    return recs


def summ(recs, metric, regime=None):
    r = [x for x in recs if x["metric"] == metric]
    if regime == "plateau":
        r = [x for x in r if x["origin"] >= PLATEAU_FROM]
    elif regime == "decline":
        r = [x for x in r if x["origin"] < PLATEAU_FROM]
    if not r:
        return None
    return {"n": len(r), "bias": float(np.mean([x["log_bias"] for x in r])),
            "relWIS": float(np.mean([x["rel_wis"] for x in r])),
            "cov50": float(np.mean([x["in50"] for x in r])),
            "cov90": float(np.mean([x["in90"] for x in r]))}


def line(tag, s):
    if s:
        print(f"  {tag:<46} n={s['n']:>3} bias {s['bias']:+.4f} relWIS {s['relWIS']:.4f}"
              f" cov50 {s['cov50']:.2f} cov90 {s['cov90']:.2f}")


print("=== PART D2: LEVEL_WEIGHTS by regime (cases/new) ===")
OUT["D2"] = {}
for name, lw in (("equal5 7/10/14/21/28 [SHIPPED]", {7: .2, 10: .2, 14: .2, 21: .2, 28: .2}),
                 ("equal4 7/10/14/21", {7: .25, 10: .25, 14: .25, 21: .25}),
                 ("long-lean 14:.3/21:.3/28:.4", {14: .3, 21: .3, 28: .4}),
                 ("pure 28d", {28: 1.0}),
                 ("pure 7d", {7: 1.0}),
                 ("equal6 +42", {7: 1/6, 10: 1/6, 14: 1/6, 21: 1/6, 28: 1/6, 42: 1/6})):
    P = dict(M.PARAMS); P["LEVEL_WEIGHTS"] = lw
    r = run(P)
    for reg in (None, "decline", "plateau"):
        s = summ(r, "cases", reg)
        line(f"{name} [{reg or 'all'}]", s)
        OUT["D2"][f"{name}_{reg or 'all'}"] = s

print("\n=== PART W2: interval width grid (cases & deaths, all origins) ===")
OUT["W2"] = {}
for ws, gs, df in ((0.125, 0.0180, 5), (0.115, 0.0170, 5), (0.105, 0.0160, 5),
                   (0.095, 0.0150, 5), (0.105, 0.0160, 4), (0.105, 0.0160, 8),
                   (0.105, 0.0170, 5), (0.105, 0.0150, 5)):
    P = dict(M.PARAMS); P["WIN_SHOCK_SD"] = ws; P["GROWTH_SD"] = gs; P["GROWTH_DF"] = df
    r = run(P)
    for metric in ("cases", "deaths"):
        s = summ(r, metric)
        line(f"ws={ws:.3f} gs={gs:.4f} df={df} {metric}", s)
        OUT["W2"][f"{ws}_{gs}_{df}_{metric}"] = s

print("\n=== PART R2: RHO settings by regime (deaths/new) ===")
OUT["R2"] = {}
for name, upd in (("shipped weights, beta=0", {}),
                  ("beta=+0.006", {"RHO_BETA": 0.006}),
                  ("short weights 7:.5/10:.3/14:.2", {"RHO_WEIGHTS": {7: .5, 10: .3, 14: .2}}),
                  ("long weights 14:.2/28:.3/42:.3/56:.2",
                   {"RHO_WEIGHTS": {14: .2, 28: .3, 42: .3, 56: .2}})):
    P = dict(M.PARAMS); P.update(upd)
    r = run(P)
    for reg in (None, "plateau"):
        s = summ(r, "deaths", reg)
        line(f"{name} [{reg or 'all'}]", s)
        OUT["R2"][f"{name}_{reg or 'all'}"] = s

(REPO / "reasoning/code/numbers_sweep_2026-11-17.json").write_text(json.dumps(OUT, indent=2, default=str))
print("\nwrote numbers_sweep_2026-11-17.json")
