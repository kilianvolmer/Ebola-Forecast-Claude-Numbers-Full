#!/usr/bin/env python3.13
"""Prices every named judgment call one at a time against the SHIPPED answer, round 2026-11-24.

For each variant: re-estimate, re-simulate (same seed, 60k paths) and report the % change in the
published medians at +1 and +4 for both metrics.  This is what makes each PARAMS entry a
quantified judgment call rather than an assertion.
"""
import copy, datetime as dt, importlib.util, json
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location("m", REPO / "reasoning/code/numbers_model_2026-11-24.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
OUT = REPO / "reasoning/code/numbers_windowcheck_2026-11-24.json"

FD, CO, N, SEED = dt.date(2026, 11, 24), dt.date(2026, 11, 24), 60_000, 20261124
fr = M.frame(FD, cutoff=CO)

def med(P):
    e = M.estimate(fr, P=P)
    s = M.simulate(fr, e, n_paths=N, seed=SEED, P=P)
    return {"L0": e["L0"], "r_fit": e["r_fit"], "r0": e["r0"], "rho": e["rho"],
            "c1": float(np.median(s["new_cases"][:, 0])), "c4": float(np.median(s["new_cases"][:, 3])),
            "d1": float(np.median(s["new_deaths"][:, 0])), "d4": float(np.median(s["new_deaths"][:, 3])),
            "cc4": float(np.median(s["cum_cases"][:, 3])), "cd4": float(np.median(s["cum_deaths"][:, 3]))}

base = copy.deepcopy(M.PARAMS)
B = med(base)
print("BASE", {k: round(v, 4) for k, v in B.items()})

VARIANTS = {
    "GROWTH_PERSISTENCE_WEIGHT=0.35": {"GROWTH_PERSISTENCE_WEIGHT": 0.35},
    "GROWTH_PERSISTENCE_WEIGHT=0.50": {"GROWTH_PERSISTENCE_WEIGHT": 0.50},
    "GROWTH_PERSISTENCE_WEIGHT=0.80": {"GROWTH_PERSISTENCE_WEIGHT": 0.80},
    "GROWTH_PERSISTENCE_WEIGHT=1.00 (flat)": {"GROWTH_PERSISTENCE_WEIGHT": 1.00},
    "GROWTH_DROP_MAX_INFLUENCE=True": {"GROWTH_DROP_MAX_INFLUENCE": True},
    "GROWTH_WEIGHTS drop W=10": {"GROWTH_WEIGHTS": {14: .17, 21: .22, 28: .28, 42: .165, 56: .165}},
    "LEVEL_WEIGHTS pure 7d": {"LEVEL_WEIGHTS": {7: 1.0}},
    "LEVEL_WEIGHTS pure 28d": {"LEVEL_WEIGHTS": {28: 1.0}},
    "LEVEL_WEIGHTS long-lean": {"LEVEL_WEIGHTS": {14: .3, 21: .3, 28: .4}},
    "DIP_REBOUND_ADJ=1.14 (Q7 taken at face value)": {"DIP_REBOUND_ADJ": 1.14},
    "DIP_REBOUND_ADJ=1.07 (half of Q7)": {"DIP_REBOUND_ADJ": 1.07},
    "RHO_WEIGHTS 7d only": {"RHO_WEIGHTS": {7: 1.0}},
    "RHO_WEIGHTS 28d only": {"RHO_WEIGHTS": {28: 1.0}},
    "RHO_WEIGHTS long-lean": {"RHO_WEIGHTS": {14: .2, 28: .4, 56: .4}},
    "RHO_ADJ=1.015": {"RHO_ADJ": 1.015},
    "RHO_BETA=+0.010/wk": {"RHO_BETA": 0.010},
    "RHO_BETA=+0.014/wk (10-wk slope)": {"RHO_BETA": 0.0141},
    "RHO_SLOPE_SD=0.030": {"RHO_SLOPE_SD": 0.030},
    "DAMP=1.00 (no damping)": {"DAMP": 1.00},
    "DAMP=0.70": {"DAMP": 0.70},
    "WEEKDAY_SHRINK=0.00": {"WEEKDAY_SHRINK": 0.00},
    "WEEKDAY_SHRINK=1.00": {"WEEKDAY_SHRINK": 1.00},
    "LEVEL_LOGSD=0.070 (last round)": {"LEVEL_LOGSD": 0.070},
    "LEVEL_LOGSD=0.090": {"LEVEL_LOGSD": 0.090},
    "GROWTH_SD=0.0160 (last round)": {"GROWTH_SD": 0.0160},
    "GROWTH_SD=0.0220": {"GROWTH_SD": 0.0220},
    "WIN_SHOCK_SD=0.105 (last round)": {"WIN_SHOCK_SD": 0.105},
    "WIN_SHOCK_SD=0.075": {"WIN_SHOCK_SD": 0.075},
    "K_DAY_CASES=35 (last round)": {"K_DAY_CASES": 35.0},
    "K_DAY_DEATHS=80 (last round)": {"K_DAY_DEATHS": 80.0},
    "MISS_PROB=0.00": {"MISS_PROB": 0.00},
    "MISS_PROB=0.10": {"MISS_PROB": 0.10},
    "DUMP_HAZARD=0.000": {"DUMP_HAZARD": 0.0},
    "DUMP_HAZARD=0.006": {"DUMP_HAZARD": 0.006},
    "RW_SD=0.0100": {"RW_SD": 0.0100},
    "RW_SD=0.0200": {"RW_SD": 0.0200},
    "REGIME_SHIFT_SD=0.000": {"REGIME_SHIFT_SD": 0.0},
    "DEATH_CASE_NOISE_SHARE=0.60": {"DEATH_CASE_NOISE_SHARE": 0.60},
}

R = {"base": B, "variants": {}}
for name, ch in VARIANTS.items():
    P = copy.deepcopy(base); P.update(ch)
    v = med(P)
    R["variants"][name] = {
        "L0": round(v["L0"], 4), "r_fit": round(v["r_fit"], 6), "rho": round(v["rho"], 5),
        "d_c1_pct": round(100 * (v["c1"] / B["c1"] - 1), 2),
        "d_c4_pct": round(100 * (v["c4"] / B["c4"] - 1), 2),
        "d_d1_pct": round(100 * (v["d1"] / B["d1"] - 1), 2),
        "d_d4_pct": round(100 * (v["d4"] / B["d4"] - 1), 2),
        "d_cumc4_pct": round(100 * (v["cc4"] / B["cc4"] - 1), 2),
        "d_cumd4_pct": round(100 * (v["cd4"] / B["cd4"] - 1), 2)}
    print(f"{name:46s} c+1 {R['variants'][name]['d_c1_pct']:+6.2f}%  c+4 {R['variants'][name]['d_c4_pct']:+6.2f}%"
          f"  d+1 {R['variants'][name]['d_d1_pct']:+6.2f}%  d+4 {R['variants'][name]['d_d4_pct']:+6.2f}%"
          f"  cumC+4 {R['variants'][name]['d_cumc4_pct']:+5.2f}%")

OUT.write_text(json.dumps(R, indent=1, default=str))
print("written", OUT)
