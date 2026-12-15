#!/usr/bin/env python3
"""TRACE, round 2026-12-15.  Prints, term by term, every arithmetic line quoted in
reasoning/2026-12-15_numbers-forecast-full.md, so each published number can be followed back to
the series without re-deriving anything by hand.

 1  the 2026-12-08 round, scored against what the series has since printed
 2  the level block:  L0 from the five windows
 3  the growth block: r_fit -> r0
 4  the ratio block:  beta, the window blend, the fitted blend, rho0
 5  the central path, window by window, against the published medians
 6  the 8-day +1 window priced against a 7-day one
 7  the holiday decomposition
"""
import csv, json, math, datetime as dt, importlib.util
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location(
    "m15", REPO / "reasoning/code/numbers_model_2026-12-15.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
P = M.PARAMS
QN = M.QNAMES
QL = M.QLEVELS

cases, deaths = M.load_series(dt.date(2026, 12, 15))
anchor = max(cases)
fr = M.frame(dt.date(2026, 12, 15))
est = M.estimate(fr)

print("=" * 92)
print("1.  THE 2026-12-08 ROUND, SCORED")
print("=" * 92)
prev = REPO / "forecasts/numbers/2026-12-08_full.csv"
for row in csv.DictReader(prev.open()):
    if row["type"] != "new" or row["horizon"] != "+1":
        continue
    hd = dt.date.fromisoformat(row["horizon_date"])      # 2026-12-13
    ad = dt.date.fromisoformat(row["anchor_date"])       # 2026-12-05
    s = cases if row["metric"] == "cases" else deaths
    hi = max(d for d in s if d <= hd)
    obs = s[hi] - s[ad]
    span_obs, span_full = (hi - ad).days, (hd - ad).days
    pro = obs * span_full / span_obs
    lad = np.array([float(row[q]) for q in QN])
    pct = float(np.interp(pro, lad, QL))
    print(f"  {row['metric']:6s} window ({ad}, {hd}] = {span_full} d; observed through {hi} "
          f"= {span_obs} d")
    print(f"         {s[hi]} - {s[ad]} = {obs} over {span_obs} d  ->  "
          f"{obs} x {span_full}/{span_obs} = {pro:.2f} pro-rated to {span_full} d")
    print(f"         published median {row['median']}, 50% band [{row['lo50']}, {row['hi50']}], "
          f"90% band [{row['lo90']}, {row['hi90']}]")
    print(f"         obs/median = {pro/float(row['median']):.4f}, percentile "
          f"{pct*100:.1f}, in50 = {float(row['lo50']) <= pro <= float(row['hi50'])}, "
          f"in90 = {float(row['lo90']) <= pro <= float(row['hi90'])}")
print("  the ratio it implied:  deaths 266 / cases 452 over the 7 observed days = "
      f"{266/452:.4f};  the round's central rho over that window was 0.5724")

print()
print("=" * 92)
print("2.  THE LEVEL BLOCK")
print("=" * 92)
num = den = 0.0
for W, w in sorted(P["LEVEL_WEIGHTS"].items()):
    lo = max(d for d in cases if d <= anchor - dt.timedelta(days=W))
    raw = (cases[anchor] - cases[lo]) / (anchor - lo).days
    rec = raw * math.exp(est["r0"] * W / 2.0)
    num += w * rec; den += w
    print(f"  W={W:3d}  ({cases[anchor]} - {cases[lo]})/{(anchor-lo).days} = {raw:7.4f}/day"
          f"   x exp(r0*W/2) = x{math.exp(est['r0']*W/2):.5f} -> {rec:7.4f}   weight {w}")
print(f"  L0 = {num/den:.5f} cases/day   x7 = {num/den*7:.2f}   x8 = {num/den*8:.2f}")
print(f"  model L0 = {est['L0']:.5f}  (DIP_REBOUND_ADJ = {P['DIP_REBOUND_ADJ']})")

print()
print("=" * 92)
print("3.  THE GROWTH BLOCK")
print("=" * 92)
num = den = 0.0
for W, w in sorted(P["GROWTH_WEIGHTS"].items()):
    r = est["growth_fits"][W]
    num += w * r; den += w
    print(f"  W={W:3d}  r = {r:+.6f}/day  (weekly x{math.exp(7*r):.4f})   weight {w}")
print(f"  r_fit = {num/den:+.6f}/day (weekly x{math.exp(7*num/den):.4f})")
print(f"  r0    = (1 - {P['GROWTH_PERSISTENCE_WEIGHT']}) x r_fit = {est['r0']:+.6f}/day "
      f"(weekly x{math.exp(7*est['r0']):.5f})")

print()
print("=" * 92)
print("4.  THE RATIO BLOCK")
print("=" * 92)
num = den = 0.0
for n, w in sorted(P["RHO_SLOPE_WEIGHTS"].items()):
    s = est["rho_slopes"][n]
    num += w * s; den += w
    print(f"  slope over {n:2d} weeks = {s:+.5f}/week   weight {w}")
print(f"  beta_fit_raw = {num/den:+.6f}/week   cap {P['RHO_BETA_CAP']} "
      f"-> beta_fit = {est['rho_beta_fit']:+.6f}")
print(f"  beta = (1 - {P['RHO_PERSISTENCE_WEIGHT']}) x beta_fit = {est['rho_beta']:+.6f}/week")
print("  -- level A, recentred trailing windows --")
num = den = 0.0
for W, w in sorted(P["RHO_WEIGHTS"].items()):
    v = est["rho_windows"][W]
    num += w * v["recentred"]; den += w
    print(f"    W={W:3d}  raw {v['raw']:.5f}  x exp(beta*W/14) = "
          f"x{math.exp(est['rho_beta']*W/14):.5f} -> {v['recentred']:.5f}   weight {w}")
print(f"    window blend = {num/den:.5f}   (model {est['rho_window_blend']:.5f})")
print("  -- level B, the regression fitted AT the anchor week --")
for n, v in sorted(est["rho_fitted_levels"].items()):
    print(f"    N={n:2d} weeks -> fitted rho at anchor = {v:.5f}")
print(f"    fitted blend = {est['rho_fitted_blend']:.5f}")
print(f"  rho0 = (1 - {P['RHO_FIT_BLEND']}) x {est['rho_window_blend']:.5f} + "
      f"{P['RHO_FIT_BLEND']} x {est['rho_fitted_blend']:.5f} = {est['rho']:.5f}")

print()
print("=" * 92)
print("5.  THE CENTRAL PATH AND THE PUBLISHED MEDIANS")
print("=" * 92)
pp = json.loads((REPO / "reasoning/code/numbers_params_2026-12-15.json").read_text())
dfa = pp["days_from_anchor"]; wl = pp["window_days"]
lam = math.log(P["DAMP"]) / 7.0
lam_r = math.log(P["RHO_DAMP"]) / 7.0


def cum_damp(t):
    return (math.exp(lam * t) - 1.0) / lam


def damped_weeks(t):
    return ((math.exp(lam_r * t) - 1.0) / lam_r) / 7.0


print(f"  anchor {anchor}: cases {fr['anchor_cases']}, deaths {fr['anchor_deaths']}")
tot_c = tot_d = 0.0
for k in range(4):
    t0 = 0 if k == 0 else dfa[k - 1]
    t1 = dfa[k]
    # the deterministic case count of the window: L0 * sum over days of exp(r0 * cumdamp(t))
    mc = sum(est["L0"] * math.exp(est["r0"] * cum_damp(t)) for t in range(t0 + 1, t1 + 1))
    md = sum(est["L0"] * math.exp(est["r0"] * cum_damp(t)) *
             est["rho"] * math.exp(est["rho_beta"] * damped_weeks(t))
             for t in range(t0 + 1, t1 + 1))
    tot_c += mc; tot_d += md
    print(f"  +{k+1} ({wl[k]} d to {pp['horizons'][k]}): deterministic cases {mc:7.1f}, "
          f"deaths {md:6.1f}   | published medians "
          f"{pp['medians']['new_cases'][k]:4d} / {pp['medians']['new_deaths'][k]:3d}"
          f"   | holiday-free medians "
          f"{pp['holiday_free_counterfactual']['new_cases_median'][k]:4d} / "
          f"{pp['holiday_free_counterfactual']['new_deaths_median'][k]:3d}")
print(f"  four-window deterministic totals: cases {tot_c:.1f}, deaths {tot_d:.1f}")
print(f"  published cumulative medians at +4: {pp['medians']['cum_cases'][3]} cases "
      f"({fr['anchor_cases']} + {pp['medians']['cum_cases'][3]-fr['anchor_cases']}), "
      f"{pp['medians']['cum_deaths'][3]} deaths "
      f"({fr['anchor_deaths']} + {pp['medians']['cum_deaths'][3]-fr['anchor_deaths']})")

print()
print("=" * 92)
print("6.  THE 8-DAY +1 WINDOW")
print("=" * 92)
w1 = [anchor + dt.timedelta(days=i + 1) for i in range(dfa[0])]
print("  days:", ", ".join(f"{d.strftime('%a')} {d}" for d in w1))
wd = est["weekday_cases"]
print(f"  sum of shrunk weekday case relatives over the 8 days = "
      f"{sum(wd[d.weekday()] for d in w1):.4f} against 8.0000 "
      f"(+{100*(sum(wd[d.weekday()] for d in w1)/8-1):.2f}%)")
print(f"  +1 median {pp['medians']['new_cases'][0]} over 8 days = "
      f"{pp['medians']['new_cases'][0]*7/8:.1f} per 7 days; "
      f"deaths {pp['medians']['new_deaths'][0]} -> {pp['medians']['new_deaths'][0]*7/8:.1f}")
r7c = (cases[anchor] - cases[max(d for d in cases if d <= anchor - dt.timedelta(days=7))]) / 7
r7d = (deaths[anchor] - deaths[max(d for d in deaths if d <= anchor - dt.timedelta(days=7))]) / 7
print(f"  naive 8-day persistence: cases {r7c:.3f}/day x 8 = {r7c*8:.1f}; "
      f"deaths {r7d:.3f}/day x 8 = {r7d*8:.1f}")

print()
print("=" * 92)
print("7.  THE HOLIDAY DECOMPOSITION")
print("=" * 92)
nh = pp["holiday_free_counterfactual"]
for k in range(4):
    a, b = nh["new_cases_median"][k], pp["medians"]["new_cases"][k]
    c, d2 = nh["new_deaths_median"][k], pp["medians"]["new_deaths"][k]
    print(f"  +{k+1}  holiday window {str(pp['holiday_windows'][f'+{k+1}']):5s}  "
          f"cases {a:4d} -> {b:4d} ({100*(b/a-1):+5.1f}%)   "
          f"deaths {c:3d} -> {d2:3d} ({100*(d2/c-1):+5.1f}%)")
print(f"  +4 cumulative is conserved: holiday-free {nh['cum_cases_median'][3]} cases / "
      f"{nh['cum_deaths_median'][3]} deaths  vs shipped "
      f"{pp['medians']['cum_cases'][3]} / {pp['medians']['cum_deaths'][3]}")
print(f"  50% widths, holiday-free vs shipped:  cases {nh['cases_50pct_width_pct']} vs "
      f"{pp['widths_pct_of_median']['cases_50']}")
print(f"                                        deaths {nh['deaths_50pct_width_pct']} vs "
      f"{pp['widths_pct_of_median']['deaths_50']}")
