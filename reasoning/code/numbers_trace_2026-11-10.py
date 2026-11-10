#!/usr/bin/env python3.13
"""Arithmetic trace for reasoning/2026-11-10_numbers-forecast-full.md.

Re-derives, term by term, every number quoted in the write-up's section 5 and section 7:
the weighted growth fit, the shrunk drift, the re-centred level blend, the death ratio, the
deterministic central path, the relative interval widths, and the pro-rated score of the
2026-11-03 round against the series as it now stands.  Prints only; writes nothing.
"""
import csv, datetime as dt, importlib.util, math
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location("m", REPO/"reasoning/code/numbers_model_2026-11-10.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

FD = dt.date(2026, 11, 10)
fr = M.frame(FD, cutoff=FD); est = M.estimate(fr)
P = M.PARAMS
A_C, A_D, anchor, hs = fr["anchor_cases"], fr["anchor_deaths"], fr["anchor_date"], fr["horizons"]

print("=== 1. weighted growth fit r_fit ===")
tot = 0.0
for W, w in P["GROWTH_WEIGHTS"].items():
    r = est["growth_fits"][W]
    tot += w * r
    print(f"   {w:.2f} x ({r:+.7f})  = {w*r:+.9f}      [W={W:>2}, weekly x{math.exp(7*r):.4f}]")
print(f"   r_fit = {tot:+.9f} /day   (weekly x{math.exp(7*tot):.5f})")
print(f"   r0 = (1 - {P['GROWTH_PERSISTENCE_WEIGHT']}) x r_fit = {est['r0']:+.9f} /day"
      f"   (weekly x{math.exp(7*est['r0']):.5f})")

print("\n=== 2. re-centred level blend L0 ===")
s = 0.0
print("   window    raw rate   exp(r0*W/2)   re-centred   weight   contribution")
for W, v in est["level_windows"].items():
    f = math.exp(est["r0"] * W / 2.0)
    s += v["weight"] * v["recentred"]
    print(f"   {W:>3} d    {v['raw']:8.4f}    {f:.6f}    {v['recentred']:9.4f}    "
          f"{v['weight']:.2f}     {v['weight']*v['recentred']:9.5f}")
print(f"   L0 = {s:.5f} cases/day  = {7*s:.2f} per week")
print(f"   vs last observed Saturday week 453 ({7*s/453-1:+.1%}) and the mean of the last three"
      f" Saturday weeks {(453+503+509)/3:.1f} ({7*s/((453+503+509)/3)-1:+.1%})")

print("\n=== 3. death ratio rho ===")
t = 0.0
for W, w in P["RHO_WEIGHTS"].items():
    t += w * est["rho_windows"][W]
    print(f"   {w:.2f} x {est['rho_windows'][W]:.6f} = {w*est['rho_windows'][W]:.6f}   [W={W}]")
print(f"   rho = {t:.6f}  (x RHO_ADJ {P['RHO_ADJ']:.2f} = {est['rho']:.6f})")
print(f"   rho x L0 = {est['rho']*est['L0']:.3f} deaths/day = {7*est['rho']*est['L0']:.1f} per week")
print(f"   vs last observed Saturday week 220 ({7*est['rho']*est['L0']/220-1:+.1%});"
      f"  cumulative confirmed CFR {A_D/A_C:.4f}")

print("\n=== 4. deterministic central path ===")
lam = math.log(P["DAMP"]) / 7.0
dfa = [(h - anchor).days for h in hs]; bounds = [0] + dfa
for i in range(4):
    tc = td = 0.0
    for t in range(bounds[i] + 1, bounds[i+1] + 1):
        day = anchor + dt.timedelta(days=t)
        lvl = est["L0"] * math.exp(est["r0"] * (math.exp(lam*t) - 1.0) / lam)
        tc += lvl * est["weekday_cases"][day.weekday()]
        tl = max(t - P["DEATH_LAG_DAYS"], 0)
        dl = est["r0"] * (math.exp(lam*tl) - 1.0) / lam if tl else 0.0
        td += est["rho"] * est["L0"] * math.exp(dl) * est["weekday_deaths"][day.weekday()]
    print(f"   +{i+1} {hs[i]}  {bounds[i+1]-bounds[i]}d   cases {tc:7.2f} ({7*tc/(bounds[i+1]-bounds[i]):6.1f}/wk)"
          f"   deaths {td:7.2f} ({7*td/(bounds[i+1]-bounds[i]):6.1f}/wk)   ratio {td/tc:.4f}")

print("\n=== 5. shipped quantiles: relative 90% widths ===")
rows = {(r["metric"], r["type"], r["horizon"]): r
        for r in csv.DictReader((REPO/"forecasts/numbers/2026-11-10_full.csv").open())}
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        out = []
        for h in range(1, 5):
            r = rows[(metric, typ, f"+{h}")]
            med = int(r["median"]); w = int(r["hi90"]) - int(r["lo90"])
            out.append(f"+{h} {w/med:6.1%}")
        print(f"   {metric:>6}/{typ:<10} " + "   ".join(out))

print("\n=== 6. the 2026-11-03 round scored against the series as it now stands ===")
prev = {(r["metric"], r["type"], r["horizon"]): r
        for r in csv.DictReader((REPO/"forecasts/numbers/2026-11-03_full.csv").open())}
cases, deaths = M.load_series(dt.date(2026, 12, 31))
QN = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
print("   its +1 horizon was 2026-11-08, one day past the end of the series, so it is scored")
print("   PRO-RATED to the 7 of its 8 days that are observed (2026-11-01 .. 2026-11-07):")
for metric, ser in (("cases", cases), ("deaths", deaths)):
    obs = ser[dt.date(2026, 11, 7)] - ser[dt.date(2026, 10, 31)]
    r = prev[(metric, "new", "+1")]
    q = [int(r[k]) * 7/8 for k in QN]
    med = q[9]
    lvl = next((f"{int(100*a)}th-{int(100*b)}th" for a, b, lo, hi in
                zip(M.QLEVELS[:-1], M.QLEVELS[1:], q[:-1], q[1:]) if lo <= obs <= hi), "outside")
    print(f"   {metric:>6}: observed {obs:>4}  pro-rated median {med:7.1f}  obs/median {obs/med:.3f}"
          f"  in 50% {q[4] <= obs <= q[14]}  in 90% {q[0] <= obs <= q[18]}  percentile band {lvl}")
    print(f"           cumulative: series now {ser[dt.date(2026,11,7)]}, its +1 cumulative median was"
          f" {prev[(metric,'cumulative','+1')]['median']} for 2026-11-08 (one day longer)")
