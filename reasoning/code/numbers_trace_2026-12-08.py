#!/usr/bin/env python3.13
"""TRACE, round 2026-12-08: prints term by term every arithmetic line quoted in the reasoning
file, plus the score of the 2026-12-01 round against what has since been reported.
"""
import csv, math, datetime as dt, importlib.util
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location(
    "m8", REPO / "reasoning/code/numbers_model_2026-12-08.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

A = dt.date(2026, 12, 5)
cases, deaths = M.load_series(dt.date(2026, 12, 8))
fr = M.frame(dt.date(2026, 12, 8)); est = M.estimate(fr)
P = M.PARAMS

print("=" * 92)
print("1. THE 2026-12-01 ROUND, SCORED (its +1 window 2026-11-30..12-06, 6 of 7 days observed)")
print("=" * 92)
prev = {r["metric"] + r["type"] + r["horizon"]: r for r in
        csv.DictReader((REPO / "forecasts/numbers/2026-12-01_full.csv").read_text().splitlines())}
QN = M.QNAMES
QS = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]
for metric, s in (("cases", cases), ("deaths", deaths)):
    obs = s[A] - s[dt.date(2026, 11, 29)]
    pro = obs * 7 / 6
    r = prev[metric + "new+1"]
    lad = [float(r[q]) for q in QN]
    pct = float(np.interp(pro, lad, QS))
    print(f"  {metric:6}: observed 6 of 7 days = {obs}; pro-rated {obs} x 7/6 = {pro:.1f}; "
          f"median {r['median']}; ratio {pro/float(r['median']):.4f}; "
          f"percentile {pct:.1f}; in50 {lad[4] <= pro <= lad[14]}; in90 {lad[0] <= pro <= lad[18]}")
print("  NOTE the +1 window is NOT yet complete (2026-12-06 unreported at the cutoff); the")
print("  pro-rating assumes the 7th day runs at the 6-day mean, which is the same convention")
print("  evidence PART P uses for every partly observed window.")

print()
print("=" * 92)
print("2. THE ANCHOR AND THE FRAME")
print("=" * 92)
print(f"  anchor_date {fr['anchor_date']} ({fr['anchor_date'].strftime('%A')}), "
      f"cases {fr['anchor_cases']}, deaths {fr['anchor_deaths']}")
for k, h in enumerate(fr["horizons"]):
    lo = fr["anchor_date"] if k == 0 else fr["horizons"][k-1]
    print(f"  +{k+1}  {h} ({h.strftime('%A')})  days_from_anchor {(h-A).days:2d}  "
          f"window ({lo} , {h}] = {(h-lo).days} days")

print()
print("=" * 92)
print("3. LEVEL  L0  (cases/day at the anchor)")
print("=" * 92)
print(f"  r0 = (1 - {P['GROWTH_PERSISTENCE_WEIGHT']}) x {est['r_fit']:.6f} = {est['r0']:.6f}/day")
num = 0.0
for W in sorted(P["LEVEL_WEIGHTS"]):
    lo = A - dt.timedelta(days=W)
    v = est["level_windows"][W]
    print(f"  W={W:2d}: ({cases[A]} - {cases[lo]})/{W} = {cases[A]-cases[lo]:4d}/{W:2d} "
          f"= {v['raw']:8.4f}  x exp(r0*W/2)={math.exp(est['r0']*W/2):.6f} -> {v['recentred']:8.4f}"
          f"   weight {v['weight']}")
    num += v["weight"] * v["recentred"]
print(f"  L0 = {num:.4f} cases/day;  L0 x 7 = {num*7:.2f}/week;  L0 x 8 = {num*8:.2f} over the "
      f"+1 bridging window")
print(f"  sanity: last 5 Saturday weeks 440/497/445/456/453 mean "
      f"{np.mean([440,497,445,456,453]):.1f}; last 5 Sunday weeks 480/454/442/458/472 mean "
      f"{np.mean([480,454,442,458,472]):.1f}")

print()
print("=" * 92)
print("4. GROWTH  r_fit")
print("=" * 92)
num = den = 0.0
for W, w in P["GROWTH_WEIGHTS"].items():
    r = est["growth_fits"][W]
    print(f"  W={W:2d}  w={w:.2f}  r={r:+.6f}  (weekly x{math.exp(7*r):.4f})  "
          f"contribution {w*r:+.7f}")
    num += w * r; den += w
print(f"  r_fit = {num:+.6f} / {den:.2f} = {num/den:+.6f}/day  (weekly x{math.exp(7*num/den):.4f})")
print(f"  r0 = 0.35 x r_fit = {est['r0']:+.6f}/day  (weekly x{math.exp(7*est['r0']):.5f})")

print()
print("=" * 92)
print("5. THE RATIO BLOCK")
print("=" * 92)
print("  5a. measured slopes of log(weekly rho) on week number, ANCHOR-ALIGNED (Saturday) grid")
num = den = 0.0
for n, w in P["RHO_SLOPE_WEIGHTS"].items():
    s = est["rho_slopes"][n]
    print(f"      {n:2d} weeks  w={w:.2f}  slope {s:+.5f}/week   contribution {w*s:+.6f}")
    num += w * s; den += w
print(f"      beta_fit(raw) = {num/den:+.6f}/week   cap +-{P['RHO_BETA_CAP']} -> "
      f"{est['rho_beta_fit']:+.6f}  (the cap does not bind)")
print(f"      beta = (1 - {P['RHO_PERSISTENCE_WEIGHT']}) x {est['rho_beta_fit']:+.6f} = "
      f"{est['rho_beta']:+.6f}/week")
print("  5b. rho level, each trailing window recentred to the anchor by x exp(beta*W/14)")
num = 0.0
for W in sorted(P["RHO_WEIGHTS"]):
    lo = A - dt.timedelta(days=W)
    v = est["rho_windows"][W]
    print(f"      W={W:2d}: ({deaths[A]}-{deaths[lo]})/({cases[A]}-{cases[lo]}) = "
          f"{deaths[A]-deaths[lo]:4d}/{cases[A]-cases[lo]:4d} = {v['raw']:.5f}"
          f"  x exp({est['rho_beta']:.6f}*{W}/14)={math.exp(est['rho_beta']*W/14):.6f}"
          f" -> {v['recentred']:.5f}  w {v['weight']}")
    num += v["weight"] * v["recentred"]
print(f"      rho0 = {num:.5f}")
print(f"      rho0 x L0 x 7 = {num:.5f} x {est['L0']*7:.2f} = {num*est['L0']*7:.2f} deaths/week")
lam = math.log(P["RHO_DAMP"]) / 7.0
dmp = lambda d: ((math.exp(lam*d)-1.0)/lam)/7.0
print("  5c. the central rho path (damped at %.2f/week), evaluated at each window's midpoint"
      % P["RHO_DAMP"])
mids = [4.0, 11.5, 18.5, 25.5]
for k, m in enumerate(mids):
    print(f"      +{k+1}: midpoint {m:4.1f} d = {dmp(m):.4f} damped weeks -> "
          f"rho = {est['rho']:.5f} x exp({est['rho_beta']:.6f} x {dmp(m):.4f}) = "
          f"{est['rho']*math.exp(est['rho_beta']*dmp(m)):.5f}")
print("  5d. cross-checks on the deaths LEVEL (deaths/week), independent of the rho route")
for W in (7, 10, 14, 21, 28, 56):
    lo = A - dt.timedelta(days=W)
    print(f"      trailing {W:2d} d x 7 = {(deaths[A]-deaths[lo])/W*7:6.1f}")
print(f"      mean of the last 3 Saturday weeks (276,246,242) = {np.mean([276,246,242]):.1f}")
print(f"      mean of the last 5 Saturday weeks (276,246,242,245,220) = "
      f"{np.mean([276,246,242,245,220]):.1f}")
print(f"      deaths' OWN five-window blend, recentred at its own shrunk growth rate:")
rfd = 0.35 * 0.009611
tot = 0.0
for W in (7, 10, 14, 21, 28):
    lo = A - dt.timedelta(days=W)
    raw = (deaths[A]-deaths[lo])/W
    rec = raw*math.exp(rfd*W/2)
    tot += rec/5
    print(f"         W={W:2d} raw {raw:6.3f} -> recentred {rec:6.3f}")
print(f"         blend {tot:.3f}/day = {tot*7:.1f}/week   (the shipped rho route gives "
      f"{est['rho']*est['L0']*7:.1f})")

print()
print("=" * 92)
print("6. THE 8-DAY +1 WINDOW")
print("=" * 92)
days = [A + dt.timedelta(days=i) for i in range(1, 9)]
wd = est["weekday_cases"]
print("   ", ", ".join(f"{d} {d.strftime('%a')} rel {wd[d.weekday()]:.4f}" for d in days[:4]))
print("   ", ", ".join(f"{d} {d.strftime('%a')} rel {wd[d.weekday()]:.4f}" for d in days[4:]))
tot = sum(wd[d.weekday()] for d in days)
print(f"    sum of the 8 shrunk weekday relatives = {tot:.4f} against a flat 8.0000 "
      f"(+{100*(tot-8)/8:.2f}%)")
print(f"    L0 x 8 x {tot/8:.5f} = {est['L0']*tot:.2f} cases before any shock or miss")

print()
print("=" * 92)
print("7. CUMULATIVE COHERENCE")
print("=" * 92)
rows = list(csv.DictReader((REPO / "forecasts/numbers/2026-12-08_full.csv").read_text().splitlines()))
g = {(r["metric"], r["type"], r["horizon"]): [int(r[q]) for q in QN] for r in rows}
for m, a in (("cases", 12758), ("deaths", 6332)):
    ok = g[(m, "cumulative", "+1")] == [a + x for x in g[(m, "new", "+1")]]
    print(f"  {m}: +1 cumulative == anchor + +1 new at all 19 quantiles: {ok}")
    s = a + sum(g[(m, "new", f'+{k}')][9] for k in (1, 2, 3, 4))
    print(f"       anchor + sum of the four NEW medians = {s}; "
          f"published +4 cumulative median = {g[(m,'cumulative','+4')][9]}; "
          f"gap {g[(m,'cumulative','+4')][9]-s:+d} (median of a sum != sum of medians)")
