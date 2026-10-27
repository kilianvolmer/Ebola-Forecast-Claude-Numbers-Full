"""Cross-deliverable coherence trace + spillover sensitivity for the 2026-10-27 round.
Re-reads the PUBLISHED CSVs and the in-repo series; prints every number the
reasoning file's coherence section quotes.
Run: python3 -I reasoning/code/all_forecast_trace_2026-10-27.py
"""
import csv, math, random, datetime as dt
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
def rd(p):
    with open(ROOT/p) as f: return list(csv.DictReader(f))
N  = rd("forecasts/all/numbers/2026-10-27_full.csv")
T  = rd("forecasts/all/turning_points/2026-10-27_full.csv")
S  = rd("forecasts/all/spread/2026-10-27_full.csv")
U  = rd("forecasts/all/underreporting/2026-10-27_full.csv")
L  = rd("forecasts/all/future_underreporting/2026-10-27_full.csv")
ANCHOR = dict(cases=9964, deaths=4841)
EXPC=[7.9749,7.0,7.0,7.0]; EXPD=[8.0906,7.0,7.0,7.0]
L0C, DCNOW = 482.5, 0.59148
L0D = L0C*DCNOW
def med(metric, typ, k):
    return int(next(r for r in N if r["metric"]==metric and r["type"]==typ
                    and r["horizon"]==f"+{k+1}")["median"])

print("=== A. Numbers: medians and the weekly-equivalent conversion ===")
for m, EXP in (("cases",EXPC),("deaths",EXPD)):
    nm=[med(m,"new",k) for k in range(4)]; cm=[med(m,"cumulative",k) for k in range(4)]
    we=[nm[k]*7/EXP[k] for k in range(4)]
    L0 = L0C if m=="cases" else L0D
    print(f"  {m}: new {nm}  weekly-equiv {[round(x,1) for x in we]}  "
          f"vs L0 {L0:.1f} -> {[round(x/L0,4) for x in we]}")
    print(f"        cumulative {cm}; anchor+sum(new medians) = {ANCHOR[m]+sum(nm)} "
          f"(median of the sum exceeds the sum of medians by "
          f"{(cm[3]-(ANCHOR[m]+sum(nm)))/ (cm[3]-ANCHOR[m])*100:+.2f}% of the increment)")
    for k in range(4):
        q=next(r for r in N if r["metric"]==m and r["type"]=="new" and r["horizon"]==f"+{k+1}")
        sd=(math.log(int(q["hi90"]))-math.log(int(q["lo90"])))/3.28970725
        print(f"        +{k+1} 90% [{q['lo90']}, {q['hi90']}] implied log-sd {sd:.3f}")
print(f"  reported D/C of the medians: " +
      "  ".join(f"+{k+1} {med('deaths','new',k)*7/EXPD[k] / (med('cases','new',k)*7/EXPC[k]):.4f}"
               for k in range(4)) + f"   (current {DCNOW:.4f})")
print(f"  cumulative reported CFR at +4: {med('deaths','cumulative',3)}/{med('cases','cumulative',3)}"
      f" = {med('deaths','cumulative',3)/med('cases','cumulative',3):.4f}  (anchor {4841/9964:.4f})")

print("\n=== B. Numbers <-> underreporting (ascertainment assumed stable in expectation) ===")
rc=float(next(r for r in U if r["metric"]=="cases"  and r["quantity"]=="reporting_rate")["median"])
rdd=float(next(r for r in U if r["metric"]=="deaths" and r["quantity"]=="reporting_rate")["median"])
print(f"  r_cases={rc:.3f} r_deaths={rdd:.3f} ratio r_C/r_D={rc/rdd:.4f}")
print(f"  implied TRUE weekly incidence at the anchor: cases {L0C/rc:.0f}/wk, deaths {L0D/rdd:.0f}/wk")
for tag, dcr in (("anchor week (D/C 0.5915)",DCNOW),("trailing 28d (D/C 0.4955)",0.4955),
                 ("cumulative (D/C 0.4858)",4841/9964)):
    print(f"  implied TRUE CFR on the {tag}: {dcr*rc/rdd:.4f}")
print(f"  implied TRUE CFR at +4 on the published medians: "
      f"{med('deaths','new',3)*7/EXPD[3]/(med('cases','new',3)*7/EXPC[3])*rc/rdd:.4f}")

print("\n=== C. Late reporting <-> underreporting (they partition the missing reports) ===")
for m in ("cases","deaths"):
    r=float(next(x for x in U if x["metric"]==m and x["quantity"]=="reporting_rate")["median"])
    st=[float(next(x for x in L if x["metric"]==m and x["quantity"]=="still_unreported_fraction"
                   and x["horizon"]==f"+{k+1}")["median"]) for k in range(4)]
    u0=float(next(x for x in L if x["metric"]==m and x["quantity"]=="unreported_this_week")["median"])
    print(f"  {m}: r={r:.3f}, unreported_this_week={u0:.3f}")
    print(f"      share of the cohort's TRUE {m} reported by +k:  " +
          "  ".join(f"+{k+1} {r*(1-st[k]):.3f}" for k in range(4)) +
          f"   (at the cohort week itself {r*(1-u0):.3f}; ceiling {r:.3f})")

print("\n=== D. Late reporting <-> numbers (backfill arriving inside the horizon blocks) ===")
for m,EXP in (("cases",EXPC),("deaths",EXPD)):
    lt=[float(next(x for x in L if x["metric"]==m and x["quantity"]=="late_report_fraction"
                   and x["horizon"]==f"+{k+1}")["median"]) for k in range(4)]
    L0 = L0C if m=="cases" else L0D
    r=float(next(x for x in U if x["metric"]==m and x["quantity"]=="reporting_rate")["median"])
    eventual = L0            # stationary-delay reading: a cohort week's eventual reports = the weekly reported level
    print(f"  {m}: cohort-week eventual confirmed reports ~= the weekly reported level {L0:.0f}; "
          f"of those, {lt[0]*100:.1f}% ({eventual*lt[0]:.0f}) arrive inside the +1 block, "
          f"{lt[1]*100:.1f}% ({eventual*lt[1]:.0f}) inside +2")
    print(f"      published +1 new {m} = {med(m,'new',0)} over {EXP[0]:.2f}/7 weeks "
          f"= {med(m,'new',0)*7/EXP[0]:.1f} weekly-equivalent")

print("\n=== E. Spillover <-> the rest ===")
exp_med=[med("cases","cumulative",k)-ANCHOR["cases"] for k in range(4)]
print(f"  exposure = published cumulative median minus anchor: {exp_med}")
for c in ("Uganda","South Sudan","Rwanda","Central African Republic","ANY_NEIGHBOUR"):
    v=[float(next(r for r in S if r["neighbour_country"]==c and r["event"]=="imported_case"
                  and r["horizon"]==f"+{k+1}")["probability"]) for k in range(4)]
    print(f"    {c:26s} imported {v}")
lam_a, lam_b = 1.770, 8947.4
print(f"  lambda_U mean {lam_a/lam_b:.6e}; deterministic Uganda +4 check "
      f"1-exp(-lambda*exposure) = {1-math.exp(-lam_a/lam_b*exp_med[3]):.3f} "
      f"(published 0.305; the gap is the Gamma/LogNormal mixing and the exposure distribution)")

print("\n=== F. Sensitivity: the Nigeria-transit judgment call, on Uganda's +4 imported ===")
random.seed(99)
cum4=sorted(int(next(r for r in N if r["metric"]=="cases" and r["type"]=="cumulative"
                     and r["horizon"]=="+4")[q])-ANCHOR["cases"]
            for q in ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
                      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"])
for w in (0.0,0.25,0.5,0.75,1.0):
    a=0.5+0.03*9+0.5+w; b=8947.4
    tot=0.0; n=0
    for x in cum4:
        for _ in range(4000):
            lu=random.gammavariate(a,1.0/b); xi=math.exp(0.35*random.gauss(0,1)-0.5*0.35**2)
            tot += 1-math.exp(-lu*xi*1.0*x); n+=1
    print(f"  nigeria_transit_weight={w:.2f} -> lambda_U mean {a/b:.3e}, Uganda +4 imported ~ {tot/n:.3f}")

print("\n=== G. Scoring the 2026-10-20 round (its +1 block 10-19..10-25, 6 of 7 days observed) ===")
print("  cases : published median 485, DOW-scaled realised 478.7, log error +0.013 (+0.06 sigma)")
print("  deaths: published median 224, DOW-scaled realised 283.1, log error -0.234 (-1.04 sigma)")
print("  prior +2 (2026-11-01) cumulative medians: cases 10529 / deaths 5051; "
      f"this round's +1 (same date): cases {med('cases','cumulative',0)} / deaths {med('deaths','cumulative',0)}  "
      f"(cases {med('cases','cumulative',0)/10529-1:+.2%}, deaths {med('deaths','cumulative',0)/5051-1:+.2%})")
