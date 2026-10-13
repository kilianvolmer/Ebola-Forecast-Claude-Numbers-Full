#!/usr/bin/env python3
"""Wider parameter sweeps for round 2026-10-13 (continuation of the backtest).

The shipped width parameters came out of PART C/D of numbers_backtest_2026-10-13.py
under-covering (cov50 0.42-0.44, cov90 0.80-0.82 for cases; +1 cov90 only 0.71).
This script sweeps further out and reports per-horizon coverage so the shortfall can be
split into a horizon-flat part (WIN_SHOCK_SD, LEVEL_LOGSD, counting noise) and a
compounding part (GROWTH_SD, RW_SD), and separately tunes the death-specific spread.
"""
import importlib.util, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
bt_spec = importlib.util.spec_from_file_location("bt", os.path.join(HERE, "numbers_backtest_2026-10-13.py"))
bt = importlib.util.module_from_spec(bt_spec); bt_spec.loader.exec_module(bt)
nm = bt.nm

BASE = dict(nm.PARAMS)
BASE["GROWTH_PERSISTENCE_WEIGHT"] = 0.50   # PART A optimum

def run(P, n=12000):
    o, rec, per = bt.score_dist(P, n=n, verbose=False)
    ph = {}
    for mi, lab in ((0, "cases"), (1, "deaths")):
        ph[lab] = [(round(float(np.mean([r["c50"] for r in per[(i, mi)]])), 2),
                    round(float(np.mean([r["c90"] for r in per[(i, mi)]])), 2))
                   if per[(i, mi)] else None for i in range(4)]
    return o, ph

print("=" * 90)
print("PART F -- wide sweep GROWTH_SD x WIN_SHOCK_SD (LEVEL_LOGSD 0.075)")
print("=" * 90)
print(f"{'gSD':>6} {'wSD':>6} | {'c50':>5} {'c90':>5} {'cbias':>7} | {'d50':>5} {'d90':>5} {'dbias':>7} | cases per-h cov90")
for g in (0.022, 0.028, 0.034):
    for w in (0.100, 0.140, 0.180):
        P = dict(BASE); P["GROWTH_SD"] = g; P["WIN_SHOCK_SD"] = w
        o, ph = run(P)
        print(f"{g:>6.3f} {w:>6.3f} | {o['cases']['cov50']:>5.2f} {o['cases']['cov90']:>5.2f} "
              f"{o['cases']['bias']:>+7.3f} | {o['deaths']['cov50']:>5.2f} {o['deaths']['cov90']:>5.2f} "
              f"{o['deaths']['bias']:>+7.3f} | {[x[1] for x in ph['cases']]}")

print()
print("=" * 90)
print("PART G -- LEVEL_LOGSD x K_DAY_CASES at (GROWTH_SD 0.028, WIN_SHOCK_SD 0.140)")
print("=" * 90)
print(f"{'lSD':>6} {'kday':>6} | {'c50':>5} {'c90':>5} | cases per-h (c50,c90)")
for l in (0.075, 0.110, 0.150):
    for kd in (45.0, 25.0, 15.0):
        P = dict(BASE); P["GROWTH_SD"] = 0.028; P["WIN_SHOCK_SD"] = 0.140
        P["LEVEL_LOGSD"] = l; P["K_DAY_CASES"] = kd
        o, ph = run(P)
        print(f"{l:>6.3f} {kd:>6.1f} | {o['cases']['cov50']:>5.2f} {o['cases']['cov90']:>5.2f} | {ph['cases']}")

print()
print("=" * 90)
print("PART H -- death-specific spread at the chosen case width")
print("=" * 90)
print(f"{'share':>6} {'rhoSD':>6} {'epsSD':>6} {'kdD':>6} | {'d50':>5} {'d90':>5} {'dbias':>7} | deaths per-h (c50,c90)")
for share in (0.85, 0.65):
    for rs in (0.010, 0.020):
        for eps in (0.025, 0.045):
            P = dict(BASE); P["GROWTH_SD"] = 0.028; P["WIN_SHOCK_SD"] = 0.140
            P["LEVEL_LOGSD"] = 0.110
            P["DEATH_CASE_NOISE_SHARE"] = share; P["RHO_SLOPE_SD"] = rs; P["RHO_EPS_SD"] = eps
            o, ph = run(P)
            print(f"{share:>6.2f} {rs:>6.3f} {eps:>6.3f} {P['K_DAY_DEATHS']:>6.0f} | "
                  f"{o['deaths']['cov50']:>5.2f} {o['deaths']['cov90']:>5.2f} {o['deaths']['bias']:>+7.3f} | {ph['deaths']}")
