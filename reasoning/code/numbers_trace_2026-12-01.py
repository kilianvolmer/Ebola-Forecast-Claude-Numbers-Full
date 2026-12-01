#!/usr/bin/env python3.13
"""Prints, term by term, every arithmetic line quoted in reasoning/2026-12-01_numbers-forecast-full.md,
plus the scoring of the 2026-11-24 round against what the series went on to report.

Nothing here feeds the forecast; it exists so a reader can check each number by hand.
"""
import csv, datetime as dt, importlib.util, math
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location("m", REPO / "reasoning/code/numbers_model_2026-12-01.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

cases, deaths = M.load_series(dt.date(2026, 12, 1))
A = dt.date(2026, 11, 29)
print("=" * 94)
print("1. ANCHOR")
print(f"   latest date <= cutoff with either cumulative metric: {A} ({A.strftime('%A')})")
print(f"   anchor cases  = {cases[A]}")
print(f"   anchor deaths = {deaths[A]}")
print(f"   horizons = first four Sundays strictly after 2026-12-01")
hs = [dt.date(2026, 12, 6), dt.date(2026, 12, 13), dt.date(2026, 12, 20), dt.date(2026, 12, 27)]
print(f"   days_from_anchor = {[(h - A).days for h in hs]}  (the +1 interval is EXACTLY 7 days)")

print("\n" + "=" * 94)
print("2. SCORING THE 2026-11-24 ROUND  (anchor 2026-11-20: 11762 / 5775; +1 = 2026-11-29, 9 days)")
prev = dt.date(2026, 11, 20)
oc, od = cases[A] - cases[prev], deaths[A] - deaths[prev]
print(f"   observed new cases  2026-11-21..2026-11-29 = {cases[A]} - {cases[prev]} = {oc}")
print(f"   observed new deaths 2026-11-21..2026-11-29 = {deaths[A]} - {deaths[prev]} = {od}")
pr = {r["metric"] + r["type"] + r["horizon"]: r
      for r in csv.DictReader((REPO / "forecasts/numbers/2026-11-24_full.csv").open())}
QL = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]
QN = M.QNAMES
for metric, obs in (("cases", oc), ("deaths", od)):
    row = pr[metric + "new+1"]
    v = [float(row[c]) for c in QN]
    med = v[9]
    # linear interpolation of the observation's percentile in the published ladder
    pct = None
    for i in range(18):
        if v[i] <= obs <= v[i + 1]:
            pct = QL[i] + (QL[i + 1] - QL[i]) * (obs - v[i]) / max(v[i + 1] - v[i], 1e-9)
            break
    print(f"   {metric:6s}: published median {med:.0f}  observed {obs}  obs/median = "
          f"{obs/med:.4f}  percentile {pct:.1f}  in50 {v[4] <= obs <= v[14]}  in90 {v[0] <= obs <= v[18]}")
print(f"   the same round's +2 median (week ending 2026-12-06) was "
      f"{pr['casesnew+2']['median']} cases / {pr['deathsnew+2']['median']} deaths; "
      f"this round's +1 median for that same week is 461 / 241")

print("\n" + "=" * 94)
print("3. LEVEL  L0")
tot = 0.0
for W in (7, 10, 14, 21, 28):
    lo = A - dt.timedelta(days=W)
    raw = (cases[A] - cases[lo]) / W
    print(f"   W={W:2d}: ({cases[A]} - {cases[lo]}) / {W} = {cases[A]-cases[lo]:5d} / {W:2d} = {raw:8.4f} cases/day")
est = M.estimate(M.frame(dt.date(2026, 12, 1)))
print(f"   r_fit (weighted quasi-Poisson fits)             = {est['r_fit']:+.6f} /day")
print(f"   r0 = (1 - 0.65) * r_fit = 0.35 * {est['r_fit']:+.6f}  = {est['r0']:+.6f} /day"
      f"   (weekly factor {math.exp(est['r0']*7):.6f})")
for W, d_ in sorted(est["level_windows"].items()):
    print(f"   W={W:2d}: recentred {d_['raw']:.4f} * exp({est['r0']:+.6f} * {W}/2) = {d_['recentred']:.4f}")
    tot += 0.2 * d_["recentred"]
print(f"   L0 = equal-weight mean of the five recentred rates = {tot:.4f} cases/day")
print(f"   L0 * 7 = {tot*7:.2f} reported confirmed cases per week")

print("\n" + "=" * 94)
print("4. GROWTH  r_fit, term by term")
WTS = {10: 0.10, 14: 0.15, 21: 0.20, 28: 0.25, 42: 0.15, 56: 0.15}
s = 0.0
for W, w in WTS.items():
    r = est["growth_fits"][W]
    s += w * r
    print(f"   W={W:2d}  weight {w:.2f}  r = {r:+.6f}/day  (weekly x{math.exp(7*r):.4f})  "
          f"contribution {w*r:+.7f}")
print(f"   r_fit = {s:+.6f}/day   -> r0 = 0.35 * r_fit = {0.35*s:+.6f}/day")

print("\n" + "=" * 94)
print("5. DEATH RATIO  rho")
num = 0.0
for W, w in ((7, 0.25), (14, 0.25), (28, 0.30), (56, 0.20)):
    lo = A - dt.timedelta(days=W)
    rc = (cases[A] - cases[lo]) / W
    rd = (deaths[A] - deaths[lo]) / W
    print(f"   W={W:2d}  weight {w:.2f}  rho = {rd:7.4f} / {rc:7.4f} = {rd/rc:.6f}  "
          f"contribution {w*rd/rc:.6f}")
    num += w * rd / rc
print(f"   rho = {num:.6f}")
print(f"   rho * L0 * 7 = {num:.6f} * {tot*7:.2f} = {num*tot*7:.2f} reported confirmed deaths per week")
print(f"   cross-check, four independent estimators of the weekly death level:")
for W in (7, 14, 21, 28):
    lo = A - dt.timedelta(days=W)
    print(f"      trailing {W:2d}d x 7 = {(deaths[A]-deaths[lo])/W*7:.1f}")
print(f"      mean of the last 3 anchor-grid weeks = {(250+239+239)/3:.1f}")
print(f"      mean of the last 5 anchor-grid weeks = {(250+239+239+228+239)/5:.1f}")

print("\n" + "=" * 94)
print("6. ANCHOR-GRID WEEKS (Sunday grid, newest first)")
for k in range(10):
    hi, lo = A - dt.timedelta(days=7*k), A - dt.timedelta(days=7*(k+1))
    print(f"   week ending {hi}: cases {cases[hi]-cases[lo]:4d}   deaths {deaths[hi]-deaths[lo]:4d}"
          f"   rho {(deaths[hi]-deaths[lo])/(cases[hi]-cases[lo]):.4f}")

print("\n" + "=" * 94)
print("7. ANCHOR-DAY RELATIVE (is 2026-11-29 an outlier?)")
base = (cases[A - dt.timedelta(days=1)] - cases[A - dt.timedelta(days=8)]) / 7
inc = cases[A] - cases[A - dt.timedelta(days=1)]
print(f"   2026-11-29 increment = {cases[A]} - {cases[A-dt.timedelta(days=1)]} = {inc}")
print(f"   its own trailing 7-day mean (2026-11-22..2026-11-28) = "
      f"({cases[A-dt.timedelta(days=1)]} - {cases[A-dt.timedelta(days=8)]}) / 7 = {base:.4f}")
print(f"   relative = {inc} / {base:.4f} = {inc/base:.4f}")
print(f"   record's 27 Sundays: mean 0.9794, sd 0.3151 -> z = {(inc/base - 0.9794)/0.3151:+.3f}")

print("\n" + "=" * 94)
print("8. CSV CROSS-CHECK: +1 cumulative = anchor + +1 new, at every quantile")
rows = {(r["metric"], r["type"], r["horizon"]): r
        for r in csv.DictReader((REPO / "forecasts/numbers/2026-12-01_full.csv").open())}
for m, a in (("cases", cases[A]), ("deaths", deaths[A])):
    n1 = rows[(m, "new", "+1")]; c1 = rows[(m, "cumulative", "+1")]
    ok = all(int(c1[c]) == a + int(n1[c]) for c in M.QNAMES)
    print(f"   {m}: {a} + [{n1['lo90']} .. {n1['hi90']}] = [{c1['lo90']} .. {c1['hi90']}]   all 19 match: {ok}")
