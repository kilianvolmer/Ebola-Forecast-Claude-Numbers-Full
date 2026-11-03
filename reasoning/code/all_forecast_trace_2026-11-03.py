#!/usr/bin/env python3
"""Cross-deliverable coherence arithmetic + sensitivities + scoring of the 2026-10-27 round.
Every number quoted in section 9 of reasoning/2026-11-03_all-forecast-full.md is produced here,
re-read from the PUBLISHED CSVs.  Run: python3 -I reasoning/code/all_forecast_trace_2026-11-03.py"""
import csv, math, random, datetime as dt
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
FD="2026-11-03"; AD=dt.date(2026,10,31)
ANCHOR_C, ANCHOR_D = 10467, 5103
def load(p):
    with open(ROOT/p) as f:
        r=csv.reader(f); next(r); return [row for row in r]
num=load(f"forecasts/all/numbers/{FD}_full.csv")
tp =load(f"forecasts/all/turning_points/{FD}_full.csv")
sp =load(f"forecasts/all/spread/{FD}_full.csv")
ur =load(f"forecasts/all/underreporting/{FD}_full.csv")
lr =load(f"forecasts/all/future_underreporting/{FD}_full.csv")
M={(r[4],r[5],r[6]):[int(x) for x in r[8:]] for r in num}
UR={(r[3],r[4]):[float(x) for x in r[5:]] for r in ur}
LR={(r[4],r[5],r[6]):[float(x) for x in r[8:]] for r in lr}
SP={(r[4],r[5],r[6]):float(r[8]) for r in sp}
TP={(r[4],r[5],r[6]):float(r[8]) for r in tp}
EXPC=[8.0625,7.0,7.0,7.0]; EXPD=[8.0899,7.0,7.0,7.0]
L0C, L0D, DCNOW = 499.09, 263.26, 0.52749

print("="*78); print("9.0  Frame and anchor")
print(f"  anchor {AD} cases {ANCHOR_C} deaths {ANCHOR_D}; current reported CFR "
      f"{ANCHOR_D/ANCHOR_C:.5f}; L0_cases {L0C:.2f}/wk  L0_deaths {L0D:.2f}/wk  D/C now {DCNOW:.5f}")

print("="*78); print("9.1  Numbers <-> turning points")
for m,L0,EX in (("cases",L0C,EXPC),("deaths",L0D,EXPD)):
    med=[M[(m,"new",f"+{k+1}")][9] for k in range(4)]
    wk=[med[k]*7.0/EX[k] for k in range(4)]
    print(f"  {m}: published NEW medians {med} -> weekly-equivalent {[round(x,1) for x in wk]}"
          f" -> vs L0 {[f'{x/L0-1:+.2%}' for x in wk]}")
    for k in range(4):
        print(f"     +{k+1}  cont {TP[(m,'continued_trend',f'+{k+1}')]:.2f} "
              f"plat {TP[(m,'plateau',f'+{k+1}')]:.2f} peak {TP[(m,'peak_decline',f'+{k+1}')]:.2f} "
              f"reac {TP[(m,'reacceleration',f'+{k+1}')]:.2f}  | any "
              f"{TP[(m,'any_substantial_change',f'+{k+1}')]:.2f}")

print("="*78); print("9.2  Numbers <-> underreporting (reported counts; ascertainment stable in expectation)")
rC=UR[("cases","reporting_rate")][9]; rD=UR[("deaths","reporting_rate")][9]
print(f"  median reporting rates: cases {rC:.3f}  deaths {rD:.3f}  ratio r_C/r_D {rC/rD:.4f}")
print(f"  implied TRUE cumulative CFR at the anchor: {ANCHOR_D/ANCHOR_C:.5f} x {rC/rD:.4f} = "
      f"{ANCHOR_D/ANCHOR_C*rC/rD:.4f}  (BDBV historical band 0.30-0.50)")
print(f"  implied TRUE current weekly flow: cases {L0C/rC:.0f}/wk  deaths {L0D/rD:.0f}/wk  "
      f"-> flow CFR {(L0D/rD)/(L0C/rC):.4f}")
for k in range(4):
    cc=M[("cases","cumulative",f"+{k+1}")][9]; dd=M[("deaths","cumulative",f"+{k+1}")][9]
    nc=M[("cases","new",f"+{k+1}")][9]; nd=M[("deaths","new",f"+{k+1}")][9]
    print(f"  +{k+1}: median cumulative reported CFR {dd/cc:.4f} (anchor {ANCHOR_D/ANCHOR_C:.4f}); "
          f"block reported D/C {nd/nc*EXPC[k]/EXPD[k]:.4f} (wk-equiv basis)")

print("="*78); print("9.3  Late reporting <-> underreporting  (they PARTITION the missing reports)")
for m in ("cases","deaths"):
    r=UR[(m,"reporting_rate")][9]
    u=LR[(m,"unreported_this_week","0")][9]
    print(f"  {m}: eventual reporting rate {r:.3f}; unreported_this_week {u:.3f}")
    for k in range(1,5):
        s=LR[(m,"still_unreported_fraction",f"+{k}")][9]
        print(f"     share of the cohort's TRUE {m} reported by +{k}: {r:.3f} x (1 - {s:.3f}) = {r*(1-s):.3f}")
    print(f"     ... rising to the eventual {r:.3f}; the never-reported share is "
          f"{1-r:.3f} and belongs to 3.4, not 3.5")

print("="*78); print("9.4  Late reporting <-> numbers  (backlog arriving inside the +1 block)")
for m,EX,L0 in (("cases",EXPC,L0C),("deaths",EXPD,L0D)):
    u=LR[(m,"unreported_this_week","0")][9]; l1=LR[(m,"late_report_fraction","+1")][9]
    coh=L0              # steady-state: eventually-reported cohort size ~= the current weekly level
    print(f"  {m}: cohort (2026-10-26..11-01) eventually-reported size ~ {coh:.0f}; "
          f"{u:.3f} of it ({coh*u:.0f}) is unreported at 2026-11-01; "
          f"{l1:.3f} ({coh*l1:.0f}) arrives in the week to 2026-11-08")
    med1=M[(m,"new",f"+1")][9]
    print(f"     published +1 block (8 d, 2026-11-01..11-08) median {med1} = {med1*7/EX[0]:.1f}/wk-equiv; "
          f"the cohort's {coh*l1:.0f} late reports are {coh*l1/med1:.1%} of it, the rest being "
          f"first reports of later onsets - consistent with a stationary delay mix")
    w0=1-u
    print(f"     steady-state closure: w0+late(+1..+4)+still(+4) = {w0:.3f}+"
          f"{sum(LR[(m,'late_report_fraction',f'+{k}')][9] for k in range(1,5)):.3f}+"
          f"{LR[(m,'still_unreported_fraction','+4')][9]:.3f} = "
          f"{w0+sum(LR[(m,'late_report_fraction',f'+{k}')][9] for k in range(1,5))+LR[(m,'still_unreported_fraction','+4')][9]:.3f}"
          f"  (1.000 would be exact for medians of a single scenario)")

print("="*78); print("9.5  Spillover <-> numbers")
medcum=[M[("cases","cumulative",f"+{k+1}")][9]-ANCHOR_C for k in range(4)]
print(f"  exposure used by the hazard = the SAME paths' cumulative new DRC confirmed cases;")
print(f"  median cumulative new = {medcum} (= Numbers median cumulative minus the anchor, to the unit)")
for c in ["Uganda","South Sudan","Rwanda","Central African Republic","ANY_NEIGHBOUR"]:
    print(f"    {c:26s} imported {[SP[(c,'imported_case',f'+{k+1}')] for k in range(4)]}"
          f"  local {[SP[(c,'local_transmission',f'+{k+1}')] for k in range(4)]}")

print("="*78); print("Spillover sensitivity (Uganda imported by +4)")
# re-run the Uganda arm only, against the published +4 exposure distribution
random.seed(99)
N=200000
LAM_B=(ANCHOR_C-1048)+0.03*1048
# exposure distribution approximated by a lognormal matched to the published +4 cumulative-new
q=[M[("cases","cumulative",f"+4")][i]-ANCHOR_C for i in (0,9,18)]
mu=math.log(q[1]); sg=(math.log(q[2])-math.log(q[0]))/3.28971
for ntw in (0.0,0.25,0.5,0.75,1.0):
    a=0.5+0.03*9+0.5+ntw
    hit=0
    for _ in range(N):
        lam=random.gammavariate(a,1.0/LAM_B)
        xi=math.exp(0.35*random.gauss(0,1)-0.5*0.35**2)
        X=math.exp(mu+sg*random.gauss(0,1))
        if random.random()<1-math.exp(-lam*xi*1.0*0.85*X): hit+=1
    print(f"  nigeria_transit_weight={ntw:4.2f} -> Uganda imported +4 = {hit/N:.3f}")
for post in (0.70,0.85,1.00):
    a=0.5+0.03*9+0.5+0.5; hit=0
    for _ in range(N):
        lam=random.gammavariate(a,1.0/LAM_B)
        xi=math.exp(0.35*random.gauss(0,1)-0.5*0.35**2)
        X=math.exp(mu+sg*random.gauss(0,1))
        if random.random()<1-math.exp(-lam*xi*1.0*post*X): hit+=1
    print(f"  POSTURE[Uganda]={post:4.2f}      -> Uganda imported +4 = {hit/N:.3f}")

print("="*78); print("Scoring the 2026-10-27 round (its +1 = 2026-11-01, block 2026-10-25..11-01)")
rows=[]
with open(ROOT/"data/processed/DRC_numerical_data_daily.csv") as f:
    for r in csv.DictReader(f):
        d=dt.date.fromisoformat(r["date"])
        if d>dt.date(2026,11,3): continue
        g=lambda k:(int(r[k]) if r.get(k) not in ("",None) else None)
        rows.append((d,g("national_cumulative_confirmed_cases"),g("national_cumulative_confirmed_deaths")))
rows.sort()
cum={d:(c,dd) for d,c,dd in rows}
obs_c=10467-9964; obs_d=5103-4841         # 2026-10-25..10-31, exactly 7 days (Sun-Sat)
prev={"cases":dict(med=551,lo90=398,hi90=769,exp_full=7.9749,L0=482.5,gh=0.99874,branch="A"),
      "deaths":dict(med=305,lo90=201,hi90=460,exp_full=8.0906,L0=285.4,gh=1.06684,branch="B")}
for m,o in (("cases",obs_c),("deaths",obs_d)):
    p=prev[m]; sc=o*p["exp_full"]/7.0            # scale the 7 observed days to the 8-day block
    err=math.log(sc/p["med"]); sd=(math.log(p["hi90"])-math.log(p["lo90"]))/3.28971
    print(f"  {m}: observed 7 of 8 days = {o}; DOW-scaled realised block {sc:.1f}; "
          f"published median {p['med']}; log err {err:+.4f}; log-sd {sd:.3f}; z {err/sd:+.2f}; "
          f"90% band [{p['lo90']},{p['hi90']}] -> {'IN' if p['lo90']<=sc<=p['hi90'] else 'OUT'}")
    W=sc*7.0/p["exp_full"]; c=math.log(W/p["L0"]); mk=math.log(p["gh"])
    P_=math.log(1.075)
    if p["branch"]=="A":
        reg=("reacceleration" if c>P_ else "peak_decline" if c<=mk-0.090 else
             "continued_trend" if c<=min(mk+0.040,P_) else "plateau")
    else:
        reg=("peak_decline" if c<-P_ else "reacceleration" if c>=mk+0.090 else
             "continued_trend" if c>=max(mk-0.040,-P_) else "plateau")
    print(f"     realised weekly-equivalent {W:.1f} vs L0 {p['L0']} -> c={c:+.4f} -> realised +1 regime "
          f"'{reg}' (prior round assigned it "
          f"{ {'cases':{'reacceleration':0.36,'peak_decline':0.31,'continued_trend':0.26,'plateau':0.07},'deaths':{'peak_decline':0.52,'plateau':0.15,'continued_trend':0.16,'reacceleration':0.17}}[m][reg]:.2f})")
print("  spillover: prior round ANY_NEIGHBOUR imported by +1 (2026-11-01) = 0.164, Uganda = 0.102.")
print("            No DRC land-border neighbour recorded a new confirmed BDBV case in the window")
print("            (CDC 2026-10-31 still lists Uganda 20/2 with its last confirmed case in July;")
print("            no case in Rwanda, South Sudan, Burundi, CAR, RoC, Tanzania, Zambia or Angola).")
print("            Outcome = no event, consistent with a 0.16 probability; no parameter is")
print("            revised on one non-event, but lambda_U falls mechanically (+503 DRC cases, 0 events).")
print("  underreporting / late reporting: not directly scoreable - no onset-dated line list and no")
print("            serosurvey/capture-recapture exists in the repo or publicly at the cutoff.")
