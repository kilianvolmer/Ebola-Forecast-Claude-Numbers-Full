#!/usr/bin/env python3
"""
Scores the 2026-08-25 combined forecast against what the repo has since recorded,
and prints the derived cross-deliverable quantities quoted in
reasoning/2026-09-01_all-forecast-full.md.

Run:  python3 scripts/all_forecast_prior_score_2026-09-01.py
"""
from __future__ import annotations

import csv
import math
import os
import sys
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bdbv_data_20260901 as B                                   # noqa: E402

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
D = B.load()
CASES, DEATHS = D["CASES"], D["DEATHS"]


def rd(sub, day):
    with open(os.path.join(ROOT, "forecasts/all", sub, f"{day}_full.csv"), newline="") as fh:
        return list(csv.DictReader(fh))


print("=" * 92)
print("A. SCORING THE 2026-08-25 PRIOR  (its +1 horizon was 2026-08-30, block 08-22..08-30)")
print("=" * 92)
prior = rd("numbers", "2026-08-25")
P = {(r["country"], r["metric"], r["type"], r["horizon"]):
     {k: float(r[k]) for k in ("median", "lo50", "hi50", "lo90", "hi90")} for r in prior}

obs_c30 = CASES[date(2026, 8, 30)]
d29 = DEATHS[date(2026, 8, 29)]
d_rate = (DEATHS[date(2026, 8, 29)] - DEATHS[date(2026, 8, 24)]) / 5
obs_d30 = d29 + d_rate
print(f"observed 2026-08-30 cumulative confirmed cases  = {obs_c30}          (repo, repaired grid row)")
print(f"observed 2026-08-29 cumulative confirmed deaths = {d29}; "
      f"08-30 completed at {d_rate:.2f}/day -> {obs_d30:.0f}")


def band(v, p):
    if v < p["lo90"]:
        return "BELOW lo90"
    if v < p["lo50"]:
        return "below lo50, inside 90%"
    if v <= p["hi50"]:
        return "inside 50%"
    if v <= p["hi90"]:
        return "above hi50, inside 90%"
    return "ABOVE hi90"


for met, obs, base in (("cases", obs_c30, CASES[date(2026, 8, 21)]),
                       ("deaths", obs_d30, 2606)):
    p = P[("DRC", met, "cumulative", "+1")]
    print(f"\n  DRC cumulative {met} @ +1 : prior {p['median']:.0f} "
          f"[{p['lo50']:.0f}-{p['hi50']:.0f}] ({p['lo90']:.0f}-{p['hi90']:.0f})"
          f"   observed {obs:.0f}  ->  {band(obs, p)}   "
          f"error {100*(p['median']/obs-1):+.1f}%")
    pn = P[("DRC", met, "new", "+1")]
    print(f"  DRC new {met} over the 9-day block: prior {pn['median']:.0f} "
          f"[{pn['lo50']:.0f}-{pn['hi50']:.0f}] ({pn['lo90']:.0f}-{pn['hi90']:.0f})"
          f"   observed {obs-base:.0f}  ->  {band(obs-base, pn)}")

print("\n  prior's estimate of the week ending 2026-08-23 : 617.2 (shrunk-dow adjusted, its section 3.2)")
w23 = B.interp(CASES, date(2026, 8, 23)) - CASES[date(2026, 8, 16)]
print(f"  actual week ending 2026-08-23                  : {w23:.0f}"
      f"   -> the prior over-read the partial week by {100*(617.2/w23-1):+.1f}%")

L0_prior = 624.0
w30 = CASES[date(2026, 8, 30)] - B.interp(CASES, date(2026, 8, 23))
a1 = (w30 / L0_prior) ** (7 / 9)
print(f"\n  prior's latent level L0 = {L0_prior:.0f}/wk; realised w/e 08-30 = {w30:.0f}"
      f"  -> realised a_1 = ({w30:.0f}/{L0_prior:.0f})^(7/9) = {a1:.4f}")
print(f"  prior's continued_trend band was [0.9826, 1.0751) -> the outcome landed "
      f"{'BELOW it (a non-growth regime)' if a1 < 0.9826 else 'inside it'}")
tpp = rd("turning_points", "2026-08-25")
g = {(r["metric"], r["event"], r["horizon"]): float(r["probability"])
     for r in tpp if r["country"] == "DRC"}
print(f"  the prior put plateau+peak_decline at +1 = "
      f"{g[('cases','plateau','+1')]+g[('cases','peak_decline','+1')]:.2f} "
      f"and continued_trend at {g[('cases','continued_trend','+1')]:.2f} — "
      f"the realised regime was the {g[('cases','plateau','+1')]+g[('cases','peak_decline','+1')]:.2f} branch")
print("  DIAGNOSIS: three consecutive rounds (08-11, 08-18, 08-25) over-forecast DRC cases. "
      "The prior hedged a measured deceleration back toward flat; the deceleration was real.")

print("\n" + "=" * 92)
print("B. DERIVED CROSS-DELIVERABLE QUANTITIES FOR 2026-09-01")
print("=" * 92)
cur = rd("turning_points", "2026-09-01")
T = {(r["country"], r["metric"], r["event"], r["horizon"]): float(r["probability"]) for r in cur}
print("  P(level at +k is materially BELOW now) = continued_trend + peak_decline")
for c in ("DRC", "Uganda"):
    for met in ("cases", "deaths"):
        s = "  ".join(f"+{k}:{T[(c,met,'continued_trend',f'+{k}')]+T[(c,met,'peak_decline',f'+{k}')]:.2f}"
                      for k in (1, 2, 3, 4))
        print(f"    {c:<7}{met:<7}{s}")

num = rd("numbers", "2026-09-01")
Nm = {(r["country"], r["metric"], r["type"], r["horizon"]):
      {k: int(r[k]) for k in ("median", "lo50", "hi50", "lo90", "hi90")} for r in num}
print("\n  numbers: DRC 90% interval widths")
BL = {"+1": 9, "+2": 7, "+3": 7, "+4": 7}
for met in ("cases", "deaths"):
    raw = [Nm[("DRC", met, "new", f"+{k}")]["hi90"] - Nm[("DRC", met, "new", f"+{k}")]["lo90"]
           for k in (1, 2, 3, 4)]
    eq = [w * 7 / BL[f"+{k}"] for w, k in zip(raw, (1, 2, 3, 4))]
    rel = [Nm[("DRC", met, "new", f"+{k}")]["hi90"] / Nm[("DRC", met, "new", f"+{k}")]["lo90"]
           for k in (1, 2, 3, 4)]
    cw = [Nm[("DRC", met, "cumulative", f"+{k}")]["hi90"] -
          Nm[("DRC", met, "cumulative", f"+{k}")]["lo90"] for k in (1, 2, 3, 4)]
    print(f"    new {met:<7} absolute {['%d' % w for w in raw]}  "
          f"7d-equivalent {['%.0f' % w for w in eq]}  ratio hi90/lo90 {['%.2f' % r for r in rel]}")
    print(f"    cum {met:<7} width {cw}  "
          f"+4 width / median = {cw[3]/Nm[('DRC',met,'cumulative','+4')]['median']:.3f}")

ur = rd("underreporting", "2026-09-01")
U = {(r["country"], r["metric"], r["quantity"]): float(r["median"]) for r in ur}
inc_c = Nm[("DRC", "cases", "cumulative", "+4")]["median"] - CASES[date(2026, 8, 28)]
inc_d = Nm[("DRC", "deaths", "cumulative", "+4")]["median"] - DEATHS[date(2026, 8, 28)]
print(f"\n  incremental reported death:case over the window = {inc_d}/{inc_c} = {inc_d/inc_c:.4f}")
print(f"  x rho_cases/rho_deaths = {U[('DRC','cases','reporting_rate')]:.3f}/"
      f"{U[('DRC','deaths','reporting_rate')]:.3f} -> TRUE CFR "
      f"{inc_d/inc_c*U[('DRC','cases','reporting_rate')]/U[('DRC','deaths','reporting_rate')]:.3f}")
print(f"  rho_deaths/rho_cases = "
      f"{U[('DRC','deaths','reporting_rate')]/U[('DRC','cases','reporting_rate')]:.3f} "
      f"(prior round 1.136)")

lr = rd("future_underreporting", "2026-09-01")
L = {(r["country"], r["metric"], r["quantity"], r["horizon"]): float(r["median"]) for r in lr}
print("\n  late reporting vs permanent undercount")
for c in ("DRC", "Uganda"):
    for met in ("cases", "deaths"):
        s4 = L[(c, met, "still_unreported_fraction", "+4")]
        ur_ = U[(c, met, "underreporting_rate")]
        rec = L[(c, met, "unreported_this_week", "0")] - s4
        print(f"    {c:<7}{met:<7} unreported_now {L[(c,met,'unreported_this_week','0')]:.3f} = "
              f"recoverable {rec:.3f} + permanent-ish {s4:.3f};  "
              f"still_+4 / underreporting_rate = {s4/ur_:.3f}")

sp = rd("spread", "2026-09-01")
S = {(r["neighbour_country"], r["event"], r["horizon"]): float(r["probability"]) for r in sp}
spp = rd("spread", "2026-08-25")
S0 = {(r["neighbour_country"], r["event"], r["horizon"]): float(r["probability"]) for r in spp}
print(f"\n  spillover ANY imported +4: prior {S0[('ANY_NEIGHBOUR','imported_case','+4')]:.4f} "
      f"-> now {S[('ANY_NEIGHBOUR','imported_case','+4')]:.4f} "
      f"({100*(S[('ANY_NEIGHBOUR','imported_case','+4')]/S0[('ANY_NEIGHBOUR','imported_case','+4')]-1):+.1f}%)")
print(f"  spillover ANY local    +4: prior {S0[('ANY_NEIGHBOUR','local_transmission','+4')]:.4f} "
      f"-> now {S[('ANY_NEIGHBOUR','local_transmission','+4')]:.4f}")
print(f"  Uganda 4-week P(>=1 new confirmed case) = 1 - continued_trend(+4) = "
      f"{1 - T[('Uganda','cases','continued_trend','+4')]:.2f}")
