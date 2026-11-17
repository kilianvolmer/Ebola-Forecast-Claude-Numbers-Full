#!/usr/bin/env python3.13
"""How much does the shipped answer depend on each judgment call?  Round 2026-11-17.
Re-runs the whole procedure with one parameter changed at a time and reports the % move in the
+1 and +4 `new` medians and the +4 cumulative median."""
import datetime as dt, importlib.util, json
from pathlib import Path
import numpy as np
REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location("m", REPO/"reasoning/code/numbers_model_2026-11-17.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
FD = dt.date(2026, 11, 17); N = 60_000
fr = M.frame(FD, cutoff=FD)

def run(P):
    est = M.estimate(fr, P)
    sim = M.simulate(fr, est, n_paths=N, seed=777, P=P)
    q = lambda a, h: float(np.quantile(a[:, h], 0.5))
    return {"L0": est["L0"], "r0": est["r0"], "rho": est["rho"],
            "c1": q(sim["new_cases"], 0), "c4": q(sim["new_cases"], 3),
            "d1": q(sim["new_deaths"], 0), "d4": q(sim["new_deaths"], 3),
            "C4": q(sim["cum_cases"], 3), "D4": q(sim["cum_deaths"], 3)}

base = run(M.PARAMS)
print(f"BASE  L0 {base['L0']:.3f}  r0 {base['r0']:+.6f}  rho {base['rho']:.4f}  |  "
      f"cases +1 {base['c1']:.0f} +4 {base['c4']:.0f} cum+4 {base['C4']:.0f}  |  "
      f"deaths +1 {base['d1']:.0f} +4 {base['d4']:.0f} cum+4 {base['D4']:.0f}")
print()
print(f"{'variant':<42}{'L0':>8}{'rho':>8}{'c+1':>7}{'c+4':>7}{'cum c+4':>9}{'d+1':>7}{'d+4':>7}{'cum d+4':>9}   (% vs base)")
OUT = {"base": base, "variants": {}}
VAR = [
    ("LEVEL_WEIGHTS equal4 7/10/14/21",                 dict(LEVEL_WEIGHTS={7:.25,10:.25,14:.25,21:.25})),
    ("LEVEL_WEIGHTS 7-heavy .4/.25/.2/.15",             dict(LEVEL_WEIGHTS={7:.4,10:.25,14:.2,21:.15})),
    ("LEVEL_WEIGHTS long-lean 14:.3/21:.3/28:.4",       dict(LEVEL_WEIGHTS={14:.3,21:.3,28:.4})),
    ("LEVEL_WEIGHTS pure 7d",                           dict(LEVEL_WEIGHTS={7:1.0})),
    ("LEVEL_WEIGHTS pure 28d",                          dict(LEVEL_WEIGHTS={28:1.0})),
    ("GROWTH_DROP_MAX_INFLUENCE True (robust fits)",    dict(GROWTH_DROP_MAX_INFLUENCE=True)),
    ("GROWTH_PERSISTENCE_WEIGHT 0.00 (full trend)",     dict(GROWTH_PERSISTENCE_WEIGHT=0.0)),
    ("GROWTH_PERSISTENCE_WEIGHT 0.50",                  dict(GROWTH_PERSISTENCE_WEIGHT=0.50)),
    ("GROWTH_PERSISTENCE_WEIGHT 0.80",                  dict(GROWTH_PERSISTENCE_WEIGHT=0.80)),
    ("GROWTH_PERSISTENCE_WEIGHT 1.00 (flat)",           dict(GROWTH_PERSISTENCE_WEIGHT=1.0)),
    ("GROWTH_WEIGHTS drop 10d, reweight",               dict(GROWTH_WEIGHTS={14:.20,21:.25,28:.25,42:.15,56:.15})),
    ("DAMP 0.70",                                       dict(DAMP=0.70)),
    ("DAMP 1.00 (no damping)",                          dict(DAMP=1.00)),
    ("RHO_WEIGHTS short 7:.5/10:.3/14:.2",              dict(RHO_WEIGHTS={7:.5,10:.3,14:.2})),
    ("RHO_WEIGHTS prev 7:.35/10:.3/14:.25/21:.1",       dict(RHO_WEIGHTS={7:.35,10:.3,14:.25,21:.1})),
    ("RHO_WEIGHTS long 14:.2/28:.3/42:.3/56:.2",        dict(RHO_WEIGHTS={14:.2,28:.3,42:.3,56:.2})),
    ("RHO_BETA +0.010/week (ratio drifting up)",        dict(RHO_BETA=+0.010)),
    ("RHO_BETA -0.010/week (ratio reverting)",          dict(RHO_BETA=-0.010)),
    ("RHO_SLOPE_SD 0.025 (last round)",                 dict(RHO_SLOPE_SD=0.025)),
    ("WEEKDAY_SHRINK 0.00 (no weekday effect)",         dict(WEEKDAY_SHRINK=0.0)),
    ("WEEKDAY_SHRINK 1.00 (full measured effect)",      dict(WEEKDAY_SHRINK=1.0)),
    ("WIN_SHOCK_SD 0.090",                              dict(WIN_SHOCK_SD=0.090)),
    ("WIN_SHOCK_SD 0.125 (last round)",                 dict(WIN_SHOCK_SD=0.125)),
    ("GROWTH_SD 0.0180 (last round)",                   dict(GROWTH_SD=0.0180)),
    ("GROWTH_SD 0.0140",                                dict(GROWTH_SD=0.0140)),
    ("K_DAY_CASES 30 / K_DAY_DEATHS 62 (last round)",   dict(K_DAY_CASES=30.0, K_DAY_DEATHS=62.0)),
    ("RHO_EPS_SD 0.025 (last round)",                   dict(RHO_EPS_SD=0.025)),
    ("DUMP_HAZARD 0.000 (no reclassification)",         dict(DUMP_HAZARD=0.0)),
    ("DUMP_HAZARD 0.008 (double)",                      dict(DUMP_HAZARD=0.008)),
    ("MISS_PROB 0.00",                                  dict(MISS_PROB=0.0)),
    ("DEATH_ONLY_MISS_PROB 0.035 (last round)",         dict(DEATH_ONLY_MISS_PROB=0.035)),
    ("LEVEL_LOGSD 0.075 (last round)",                  dict(LEVEL_LOGSD=0.075)),
    ("RHO_WEIGHTS 28-heavy 14:.2/28:.5/56:.3",          dict(RHO_WEIGHTS={14:.2,28:.5,56:.3})),
    ("RHO_BETA +0.006/week (long-window slope)",        dict(RHO_BETA=+0.006)),
    ("LEVEL_WEIGHTS equal6 +42",                        dict(LEVEL_WEIGHTS={7:1/6,10:1/6,14:1/6,21:1/6,28:1/6,42:1/6})),
]
for name, chg in VAR:
    P = dict(M.PARAMS); P.update(chg)
    r = run(P)
    pc = lambda k: 100*(r[k]/base[k]-1)
    print(f"{name:<42}{r['L0']:>8.3f}{r['rho']:>8.4f}"
          f"{r['c1']:>7.0f}{r['c4']:>7.0f}{r['C4']:>9.0f}{r['d1']:>7.0f}{r['d4']:>7.0f}{r['D4']:>9.0f}"
          f"   [{pc('c1'):+5.1f}%,{pc('c4'):+5.1f}%,{pc('C4'):+5.1f}% | "
          f"{pc('d1'):+5.1f}%,{pc('d4'):+5.1f}%,{pc('D4'):+5.1f}%]")
    OUT["variants"][name] = {**r, "pct": {k: pc(k) for k in ("c1","c4","C4","d1","d4","D4")}}
(REPO/"reasoning/code/numbers_windowcheck_2026-11-17.json").write_text(json.dumps(OUT, indent=2, default=str))
print("\nwrote numbers_windowcheck_2026-11-17.json")
