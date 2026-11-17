#!/usr/bin/env python3.13
"""Prints, term by term, every arithmetic line quoted in the 2026-11-17 write-up, plus the
pro-rated score of the 2026-11-10 round's +1 horizon.  Nothing here is typed by hand: every
number is recomputed from the series and the shipped model module.
"""
import csv, datetime as dt, importlib.util, math
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location("m", REPO / "reasoning/code/numbers_model_2026-11-17.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

FD = dt.date(2026, 11, 17)
fr = M.frame(FD, cutoff=FD)
est = M.estimate(fr)
P = M.PARAMS
anchor = fr["anchor_date"]
cases, deaths = fr["cases"], fr["deaths"]

print("=" * 92)
print("1. GROWTH:  r_fit = sum_W  GROWTH_WEIGHTS[W] * qp_fit(W)")
num = 0.0
for W, w in P["GROWTH_WEIGHTS"].items():
    r = est["growth_fits"][W]
    num += w * r
    print(f"   {w:.2f} x ({r:+.7f})  =  {w*r:+.9f}        [W = {W:>2} d]")
print(f"   r_fit = {num:+.9f} /day      weekly factor x{math.exp(7*num):.5f}")
print(f"   r0 = (1 - {P['GROWTH_PERSISTENCE_WEIGHT']}) x r_fit = {1-P['GROWTH_PERSISTENCE_WEIGHT']:.2f}"
      f" x ({num:+.9f}) = {est['r0']:+.9f} /day   weekly x{math.exp(7*est['r0']):.5f}")

print("\n" + "=" * 92)
print("2. LEVEL:  each trailing-window mean rate re-centred from its midpoint to the anchor at r0")
print(f"   {'window':>8}{'raw c/day':>12}{'xexp(r0 W/2)':>15}{'re-centred':>13}{'weight':>9}{'contribution':>15}")
tot = 0.0
for W in sorted(est["level_windows"]):
    v = est["level_windows"][W]
    f = math.exp(est["r0"] * W / 2.0)
    tot += v["weight"] * v["recentred"]
    print(f"   {W:>6} d{v['raw']:>12.4f}{f:>15.6f}{v['recentred']:>13.4f}"
          f"{v['weight']:>9.2f}{v['weight']*v['recentred']:>15.5f}")
print(f"   L0 = {tot:.5f} cases/day   =  {7*tot:.2f} per week")
sat = [(cases[anchor - dt.timedelta(days=7*k)] - cases[anchor - dt.timedelta(days=7*(k+1))])
       for k in range(3)]
print(f"   last three Saturday-grid weeks: {sat}   mean {np.mean(sat):.1f}")
print(f"   L0 per week / latest week = {7*tot/sat[0]:.4f} ; / mean of last three = {7*tot/np.mean(sat):.4f}")

print("\n" + "=" * 92)
print("3. DEATH RATIO:  rho = sum_W RHO_WEIGHTS[W] * (deaths rate / cases rate over W days)")
num = 0.0
for W, w in P["RHO_WEIGHTS"].items():
    r = est["rho_windows"][W]
    num += w * r
    print(f"   {w:.2f} x {r:.6f}  =  {w*r:.6f}            [W = {W:>2} d]")
print(f"   rho = {num:.6f}  (x RHO_ADJ = {P['RHO_ADJ']:.3f})  ->  {est['rho']:.6f}")
print(f"   rho x L0 = {est['rho']:.6f} x {est['L0']:.5f} = {est['rho']*est['L0']:.3f} deaths/day"
      f"  ( = {7*est['rho']*est['L0']:.1f} per week)")
satd = [(deaths[anchor - dt.timedelta(days=7*k)] - deaths[anchor - dt.timedelta(days=7*(k+1))])
        for k in range(3)]
print(f"   last three Saturday-grid death weeks: {satd};  realised ratios "
      f"{[round(satd[k]/sat[k], 4) for k in range(3)]}")
print(f"   cumulative confirmed CFR for context: {deaths[anchor]}/{cases[anchor]} = "
      f"{deaths[anchor]/cases[anchor]:.4f}")

print("\n" + "=" * 92)
print("4. DETERMINISTIC CENTRAL PATH (no noise)")
lam = math.log(P["DAMP"]) / 7.0
dfa = [(h - anchor).days for h in fr["horizons"]]
bounds = [0] + dfa
tot_c = tot_d = 0.0
for i in range(4):
    c = d = 0.0
    for t in range(bounds[i] + 1, bounds[i + 1] + 1):
        day = anchor + dt.timedelta(days=t)
        drift = est["r0"] * (math.exp(lam * t) - 1.0) / lam
        c += est["L0"] * math.exp(drift) * est["weekday_cases"][day.weekday()]
        tl = max(t - P["DEATH_LAG_DAYS"], 0)
        dl = est["r0"] * (math.exp(lam * tl) - 1.0) / lam if tl else 0.0
        d += est["rho"] * est["L0"] * math.exp(dl) * est["weekday_deaths"][day.weekday()]
    nd = bounds[i + 1] - bounds[i]
    tot_c += c; tot_d += d
    print(f"   +{i+1} {fr['horizons'][i]}  {nd}d   cases {c:8.2f} ({7*c/nd:6.1f}/wk)   "
          f"deaths {d:7.2f} ({7*d/nd:5.1f}/wk)   ratio {d/c:.4f}")
print(f"   sum: cases {tot_c:.1f} -> cumulative {fr['anchor_cases']+tot_c:.0f};  "
      f"deaths {tot_d:.1f} -> cumulative {fr['anchor_deaths']+tot_d:.0f}")

print("\n" + "=" * 92)
print("5. SCORE OF THE 2026-11-10 ROUND (its +1 horizon 2026-11-15; the series reaches 2026-11-14,")
print("   so it is scored pro-rated to the 7 of its 8 days that are observed)")
prev = {r["metric"] + r["type"] + r["horizon"]: r for r in
        csv.DictReader((REPO / "forecasts/numbers/2026-11-10_full.csv").open())
        if r["country"] == "DRC"}
pa = dt.date(2026, 11, 7)
for metric, ser in (("cases", cases), ("deaths", deaths)):
    row = prev[metric + "new+1"]
    obs = ser[anchor] - ser[pa]
    got, full = (anchor - pa).days, 8
    band = None
    qn = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
          "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
    qv = [int(row[q]) * got / full for q in qn]
    lv = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
    for j in range(len(qv) - 1):
        if qv[j] <= obs <= qv[j + 1]:
            band = f"{lv[j]}th-{lv[j+1]}th"
    med = int(row["median"]) * got / full
    print(f"   {metric:>6}: observed {obs} over {got} d (2026-11-08..2026-11-14); its median "
          f"{int(row['median'])} x {got}/{full} = {med:.1f};  obs/median = {obs/med:.3f}")
    print(f"           in 50%? {qv[4] <= obs <= qv[14]}   in 90%? {qv[0] <= obs <= qv[18]}"
          f"   percentile band {band}")
    print(f"           its +1 50% [{qv[4]:.0f},{qv[14]:.0f}]  90% [{qv[0]:.0f},{qv[18]:.0f}]")

print("\n" + "=" * 92)
print("6. THE SHIPPED CSV, read back")
shipped = [r for r in csv.DictReader((REPO / "forecasts/numbers/2026-11-17_full.csv").open())]
for r in shipped:
    nd = int(r["days_from_anchor"]) - (0 if r["horizon"] == "+1"
                                       else int(next(x for x in shipped
                                                     if x["metric"] == r["metric"] and x["type"] == r["type"]
                                                     and x["horizon"] == f"+{int(r['horizon'][1:])-1}")["days_from_anchor"]))
    extra = f"   = {7*int(r['median'])/nd:6.1f}/week" if r["type"] == "new" else ""
    print(f"   {r['metric']:>6} {r['type']:<10} {r['horizon']} {r['horizon_date']}  "
          f"median {int(r['median']):>6}  50% [{int(r['lo50']):>6},{int(r['hi50']):>6}]  "
          f"90% [{int(r['lo90']):>6},{int(r['hi90']):>6}]{extra}")
print("\n   relative 90% width (hi90-lo90)/median:")
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        w = []
        for h in (1, 2, 3, 4):
            r = next(x for x in shipped if x["metric"] == metric and x["type"] == typ
                     and x["horizon"] == f"+{h}")
            w.append(100 * (int(r["hi90"]) - int(r["lo90"])) / int(r["median"]))
        print(f"   {metric:>6} {typ:<10} " + "  ".join(f"+{i+1}: {v:5.1f}%" for i, v in enumerate(w)))
