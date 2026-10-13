#!/usr/bin/env python3
"""Sensitivity of the central path to the GROWTH_WINDOW_WEIGHTS choice (round 2026-10-13).

The window set is a judgment call, so it is tested the same way every other judgment
call in this round was: by replaying the generator over the rolling origins and scoring
the central path, and by printing what each set implies for the shipped forecast.
"""
import datetime, importlib.util, math, os
import numpy as np

HERE = "/home/user/Ebola-Forecast-Claude-Numbers-Full/reasoning/code"
spec = importlib.util.spec_from_file_location("bt", os.path.join(HERE, "numbers_backtest_2026-10-13.py"))
bt = importlib.util.module_from_spec(spec); spec.loader.exec_module(bt)
nm = bt.nm

SETS = {
    "SHIPPED 10/14/21/28/42/56 .10/.15/.20/.25/.15/.15":
        {10: .10, 14: .15, 21: .20, 28: .25, 42: .15, 56: .15},
    "prior round 14/21/28/56 .20/.25/.30/.25":
        {14: .20, 21: .25, 28: .30, 56: .25},
    "long-weighted 14/21/28/42/56 .10/.15/.20/.25/.30":
        {14: .10, 21: .15, 28: .20, 42: .25, 56: .30},
    "short-weighted 10/14/21/28 .30/.30/.25/.15":
        {10: .30, 14: .30, 21: .25, 28: .15},
    "equal 10/14/21/28/42/56":
        {10: 1/6, 14: 1/6, 21: 1/6, 28: 1/6, 42: 1/6, 56: 1/6},
}

obs = nm.load_series(datetime.date(2026, 10, 13))
ad, A_C, A_D, hz = nm.frame(obs, datetime.date(2026, 10, 13))

print("=" * 100)
print("Each window set: fitted blend, shrunk r0, implied central path, and rolling-origin central bias")
print("=" * 100)
for name, ws in SETS.items():
    P = dict(nm.PARAMS); P["GROWTH_WINDOW_WEIGHTS"] = ws
    est = nm.estimate(obs, ad, P)
    T = (hz[-1] - ad).days
    mu, s = [], 0.0
    for k in range(1, T + 1):
        s += P["DAMP"] ** ((k - 1) / 7.0)
        mu.append(est["L0"] * math.exp(est["r0"] * s))
    b = [(x - ad).days for x in hz]
    seg, prev = [], 0
    for bb in b:
        seg.append(sum(mu[prev:bb])); prev = bb
    cum4 = A_C + sum(seg)
    # rolling-origin central bias
    errs, late = [], []
    for o in bt.ORIGINS:
        t = bt.targets(o)
        if not t: continue
        obs_o, ad_o, h_o, tg = t
        e_o = nm.estimate(obs_o, ad_o, P)
        cp = bt.central_path(e_o, ad_o, h_o, P)
        for i, mi, wsd, hd, actual in tg:
            if mi != 0 or cp[i][0] <= 0 or actual <= 0: continue
            errs.append(math.log(actual / cp[i][0]))
            if i >= 2: late.append(math.log(actual / cp[i][0]))
    print(f"\n{name}")
    print(f"   r_fit={est['r_fit']:+.6f}/d (x{math.exp(est['r_fit']*7):.4f}/wk)  "
          f"r0={est['r0']:+.6f}/d (x{math.exp(est['r0']*7):.4f}/wk)  L0={est['L0']:.2f}/day")
    print(f"   central new cases  +1..+4: {[round(x) for x in seg]}   cum cases +4 = {cum4:.0f}")
    print(f"   rolling-origin central bias (cases): all={np.mean(errs):+.3f}  +3/+4={np.mean(late):+.3f}  MAE={np.mean(np.abs(errs)):.3f}")

print()
print("=" * 100)
print("Named scenarios carried forward from the trailing-7-day rate at the anchor")
print("=" * 100)
cum = nm.daily_cum(obs)
r7 = (cum[ad][0] - cum[ad - datetime.timedelta(days=7)][0]) / 7.0
print(f"trailing-7-day rate at the anchor = {r7:.3f} cases/day (midpoint 3.5 d before the anchor)")
b = [(x - ad).days for x in hz]
P = dict(nm.PARAMS)
est = nm.estimate(obs, ad, P)
sim = nm.simulate(est, ad, hz, P, n_paths=120000, seed=99)
for lab, wf in (("14-day QP fit (x1.0435/wk)", 1.0435),
                ("21-day QP fit (x1.0887/wk)", 1.0887),
                ("flat persistence (x1.000/wk)", 1.000),
                ("SHIPPED median", None),
                ("56-day QP fit (x0.9614/wk)", 0.9614),
                ("42-day QP fit (x0.9471/wk)", 0.9471),
                ("8-week weekly regression (x0.952/wk)", 0.952),
                ("5-week weekly regression (x0.926/wk)", 0.926)):
    if wf is None:
        med = [int(np.median(sim["new_c"][:, i])) for i in range(4)]
        cum4 = 8978 + sum(med)
        print(f"  {lab:<40} {med}  pct [50, 50, 50, 50]  cum+4={cum4}")
        continue
    r = math.log(wf) / 7.0
    seg, prev = [], 0
    for bb in b:
        seg.append(sum(r7 * math.exp(r * (k + 3.5)) for k in range(prev, bb)))
        prev = bb
    pct = [round(100 * float(np.mean(sim["new_c"][:, i] < seg[i]))) for i in range(4)]
    cum4 = 8978 + sum(seg)
    cpct = round(100 * float(np.mean(sim["cum_c"][:, 3] < cum4)))
    print(f"  {lab:<40} {[round(x) for x in seg]}  pct {pct}  cum+4={cum4:.0f} (pct {cpct})")
