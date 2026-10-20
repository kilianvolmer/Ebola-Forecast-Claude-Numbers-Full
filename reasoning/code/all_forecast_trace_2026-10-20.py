#!/usr/bin/env python3
"""Cross-deliverable arithmetic trace for the 2026-10-20 round: every number quoted in the
reasoning file's coherence section is produced here from the PUBLISHED CSVs."""
import csv, math
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
Q = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
     "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QL= [0.05,0.10,0.15,0.20,0.25,0.30,0.35,0.40,0.45,0.50,
     0.55,0.60,0.65,0.70,0.75,0.80,0.85,0.90,0.95]
AC, AD = 9552, 4602
L0 = {"cases":485.5,"deaths":224.0}; GH = {"cases":1.0035,"deaths":0.9834}

num={}
for r in csv.DictReader(open(REPO/"forecasts/all/numbers/2026-10-20_full.csv")):
    num[(r["metric"],r["type"],int(r["horizon"][1:])-1)] = [int(r[c]) for c in Q]
tp={}
for r in csv.DictReader(open(REPO/"forecasts/all/turning_points/2026-10-20_full.csv")):
    tp[(r["metric"],r["event"],int(r["horizon"][1:])-1)] = float(r["probability"])
ur={}
for r in csv.DictReader(open(REPO/"forecasts/all/underreporting/2026-10-20_full.csv")):
    ur[(r["metric"],r["quantity"])] = [float(r[c]) for c in Q]
lr={}
for r in csv.DictReader(open(REPO/"forecasts/all/future_underreporting/2026-10-20_full.csv")):
    key=(r["metric"],r["quantity"]) if r["quantity"]=="unreported_this_week" \
        else (r["metric"],r["quantity"],int(r["horizon"][1:])-1)
    lr[key]=[float(r[c]) for c in Q]
sp={}
for r in csv.DictReader(open(REPO/"forecasts/all/spread/2026-10-20_full.csv")):
    sp[(r["neighbour_country"],r["event"],int(r["horizon"][1:])-1)]=float(r["probability"])

print("="*78); print("1. NUMBERS -- medians, weekly-equivalents (all blocks are full Mon..Sun weeks)")
for m in ("cases","deaths"):
    med=[num[(m,"new",k)][9] for k in range(4)]
    print(f"  {m:6s} new medians {med}  vs L0 {L0[m]}  ratios "
          f"{[round(x/L0[m],4) for x in med]}  4-week change {med[3]/L0[m]-1:+.3%}")
    cum=[num[(m,"cumulative",k)][9] for k in range(4)]
    a = AC if m=="cases" else AD
    print(f"         cumulative medians {cum}; anchor+sum(new medians)={a+sum(med)} "
          f"(median-of-sum exceeds sum-of-medians by {cum[3]/(a+sum(med))-1:+.3%})")
    print(f"         +1 identity: {a} + {num[(m,'new',0)][9]} = {a+num[(m,'new',0)][9]} "
          f"== {num[(m,'cumulative',0)][9]} -> {a+num[(m,'new',0)][9]==num[(m,'cumulative',0)][9]}")
    ls=[round((math.log(num[(m,'new',k)][18])-math.log(num[(m,'new',k)][0]))/3.28971,4) for k in range(4)]
    print(f"         predictive log-sd {ls}")
print("  published median block D/C ratios:",
      [round(num[('deaths','new',k)][9]/num[('cases','new',k)][9],4) for k in range(4)],
      " anchor-week observed 221/486 = 0.4547, 2-wk 454/949 = 0.4784, 4-wk 870/1819 = 0.4783")

print("="*78); print("2. TURNING POINTS re-derived from the published NUMBERS quantiles")
def F(v,x):
    if x<=v[0]:  return 0.05*x/max(v[0],1)
    if x>=v[-1]: return 1-0.05*v[-1]/max(x,1)
    for i in range(18):
        if v[i]<=x<=v[i+1]:
            f=(x-v[i])/(v[i+1]-v[i]) if v[i+1]>v[i] else 0
            return QL[i]+f*(QL[i+1]-QL[i])
for m in ("cases","deaths"):
    lg=math.log(GH[m])
    for k in range(4):
        t=(k+1)
        lp=(lg-0.090)*t; hc=min(lg*t+0.040, math.log(1.075)); hp=math.log(1.075)
        xp,xc,xl = L0[m]*math.exp(lp), L0[m]*math.exp(hc), L0[m]*math.exp(hp)
        v=num[(m,"new",k)]
        Fp,Fc,Fl=F(v,xp),F(v,xc),F(v,xl)
        print(f"  {m:6s} +{k+1}: peak<= {xp:7.1f} -> F={Fp:.3f} (pub {tp[(m,'peak_decline',k)]}) | "
              f"cont<= {xc:7.1f} -> F-Fp={Fc-Fp:.3f} (pub {tp[(m,'continued_trend',k)]}) | "
              f"plat<= {xl:7.1f} -> {Fl-Fc:.3f} (pub {tp[(m,'plateau',k)]}) | "
              f"reac {1-Fl:.3f} (pub {tp[(m,'reacceleration',k)]})")

print("="*78); print("3. LATE REPORTING <-> UNDERREPORTING: share of the cohort's TRUE events reported by +k")
for m in ("cases","deaths"):
    rr=ur[(m,"reporting_rate")][9]
    u0=lr[(m,"unreported_this_week")][9]
    print(f"  {m:6s} reporting_rate median {rr:.3f}; at week end {rr*(1-u0):.3f} of true events reported")
    for k in range(4):
        st=lr[(m,"still_unreported_fraction",k)][9]
        print(f"         +{k+1}: still {st:.3f} -> rr*(1-still) = {rr*(1-st):.3f}")
    s=sum(lr[(m,'late_report_fraction',k)][9] for k in range(4))+lr[(m,'still_unreported_fraction',3)][9]
    print(f"         median identity: sum(late)+still_+4 = {s:.3f} vs unreported_this_week {u0:.3f} "
          f"(gap {s-u0:+.3f})")

print("="*78); print("4. UNDERREPORTING -> implied TRUE CFR")
rc, rd = ur[("cases","reporting_rate")], ur[("deaths","reporting_rate")]
rep_cfr_cum = AD/AC; rep_cfr_wk = 221/486
print(f"  reported cumulative CFR {AD}/{AC} = {rep_cfr_cum:.4f}; anchor-week {rep_cfr_wk:.4f}")
print(f"  r_C/r_D at the median = {rc[9]:.3f}/{rd[9]:.3f} = {rc[9]/rd[9]:.4f}")
print(f"  implied TRUE CFR (cumulative) = {rep_cfr_cum*rc[9]/rd[9]:.4f}; (anchor week) "
      f"= {rep_cfr_wk*rc[9]/rd[9]:.4f}   [BDBV historical band 0.30-0.50]")
print(f"  implied true weekly incidence at the anchor: cases {486/rc[9]:.0f}/wk, deaths {221/rd[9]:.0f}/wk"
      f"  -> ratio {221/rd[9]/(486/rc[9]):.4f}")

print("="*78); print("5. SPILLOVER: exposure, bounds, drivers")
cumnew=[num[("cases","cumulative",k)][9]-AC for k in range(4)]
print(f"  median cumulative DRC reported confirmed cases over the blocks: {cumnew}")
for ev in ("imported_case","local_transmission"):
    for k in range(4):
        per=[sp[(n,ev,k)] for n in ["Angola","Burundi","Central African Republic",
             "Republic of the Congo","Rwanda","South Sudan","Tanzania","Uganda","Zambia"]]
        a=sp[("ANY_NEIGHBOUR",ev,k)]
        print(f"  {ev:19s} +{k+1}: max_i {max(per):.3f} <= ANY {a:.3f} <= sum_i {sum(per):.3f}  "
              f"-> {max(per)<=a<=min(1,sum(per))}")
