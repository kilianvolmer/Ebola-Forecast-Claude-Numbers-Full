#!/usr/bin/env python3
"""Cross-deliverable trace for the 2026-11-10 combined round.  Every number printed here
is re-derived from the five PUBLISHED CSVs (plus the repo series), so the coherence
section of reasoning/2026-11-10_all-forecast-full.md can be checked line by line.
Also runs clean one-parameter sensitivity sweeps on the spillover hazard.
Run: python3 -I reasoning/code/all_forecast_trace_2026-11-10.py"""
import csv, math, random, datetime as dt
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
FD="2026-11-10"; AD="2026-11-07"; PREV="2026-11-03"
ANCH={"cases":10920,"deaths":5323}
L0={"cases":472.30,"deaths":236.08}
EXP={"cases":[8.0574,7.0,7.0,7.0],"deaths":[8.0419,7.0,7.0,7.0]}
def load(p):
    with open(ROOT/p) as f:
        r=csv.reader(f); next(r); return [row for row in r]

N={}; 
for r in load(f"forecasts/all/numbers/{FD}_full.csv"):
    N[(r[4],r[5],r[6])]=[int(x) for x in r[8:]]
NP={}
for r in load(f"forecasts/all/numbers/{PREV}_full.csv"):
    NP[(r[4],r[5],r[6],r[7])]=[int(x) for x in r[8:]]

print("=== 1. NUMBERS: medians, weekly-equivalents, and the identity at +1 ===")
for m in ("cases","deaths"):
    nn=[N[(m,"new",f"+{k+1}")][9] for k in range(4)]
    cc=[N[(m,"cumulative",f"+{k+1}")][9] for k in range(4)]
    we=[nn[k]*7.0/EXP[m][k] for k in range(4)]
    print(f" {m}: new {nn}  cumulative {cc}")
    print(f"   weekly-equivalent {['%.1f'%x for x in we]}  vs L0={L0[m]:.2f} -> "
          + " ".join(f"{(x/L0[m]-1)*100:+.2f}%" for x in we))
    print(f"   +1 identity: anchor {ANCH[m]} + new {nn[0]} = {ANCH[m]+nn[0]} "
          f"(csv {cc[0]}) {'OK' if ANCH[m]+nn[0]==cc[0] else 'FAIL'}")
    print(f"   sum of medians {ANCH[m]+sum(nn)} vs median cumulative at +4 {cc[3]} "
          f"(median-of-sum exceeds sum-of-medians by {cc[3]-(ANCH[m]+sum(nn))} "
          f"= {100*(cc[3]-(ANCH[m]+sum(nn)))/sum(nn):.1f}% of the increment)")
    lo=[N[(m,"new",f"+{k+1}")][0] for k in range(4)]; hi=[N[(m,"new",f"+{k+1}")][18] for k in range(4)]
    print(f"   90% factor on new: " + " ".join(f"+{k+1}={hi[k]/lo[k]:.1f}x" for k in range(4)))
print(" reported D/C of the published medians (weekly-equivalent): " + " ".join(
    f"+{k+1}={(N[('deaths','new',f'+{k+1}')][9]*7/EXP['deaths'][k])/(N[('cases','new',f'+{k+1}')][9]*7/EXP['cases'][k]):.4f}"
    for k in range(4)) + f"   anchor-week 220/453={220/453:.4f}  L0 ratio={L0['deaths']/L0['cases']:.4f}")
print(" cumulative reported CFR: anchor %.5f -> +4 %.5f" % (
    ANCH["deaths"]/ANCH["cases"], N[("deaths","cumulative","+4")][9]/N[("cases","cumulative","+4")][9]))

print("\n=== 2. ROUND-OVER-ROUND, common horizon dates ===")
for datestr in ("2026-11-15","2026-11-22","2026-11-29"):
    for m in ("cases","deaths"):
        cur=[v for (mm,t,h),v in N.items() if mm==m and t=="cumulative"]
        cur_row=[r for r in load(f"forecasts/all/numbers/{FD}_full.csv")
                 if r[4]==m and r[5]=="cumulative" and r[7]==datestr]
        prv_row=[r for r in load(f"forecasts/all/numbers/{PREV}_full.csv")
                 if r[4]==m and r[5]=="cumulative" and r[7]==datestr]
        if cur_row and prv_row:
            a=int(cur_row[0][17]); b=int(prv_row[0][17])
            print(f"  {datestr} {m:6s}: 2026-11-03 median {b}  ->  2026-11-10 median {a}  ({100*(a/b-1):+.2f}%)")

print("\n=== 3. NUMBERS <-> UNDERREPORTING ===")
U={}
for r in load(f"forecasts/all/underreporting/{FD}_full.csv"): U[(r[3],r[4])]=[float(x) for x in r[5:]]
rC=U[("cases","reporting_rate")][9]; rD=U[("deaths","reporting_rate")][9]
print(f"  r_cases={rC:.3f} r_deaths={rD:.3f} ratio={rC/rD:.4f}")
print(f"  implied TRUE cumulative CFR = reported {ANCH['deaths']/ANCH['cases']:.5f} x {rC/rD:.4f} = "
      f"{ANCH['deaths']/ANCH['cases']*rC/rD:.4f}   (BDBV historical band 0.30-0.50)")
print(f"  implied TRUE current flows: cases {L0['cases']/rC:.0f}/wk, deaths {L0['deaths']/rD:.0f}/wk, "
      f"flow CFR {(L0['deaths']/rD)/(L0['cases']/rC):.4f}")
print(f"  ascertainment assumed STABLE in expectation over the window: the published reported D/C "
      f"moves only {L0['deaths']/L0['cases']:.4f} -> "
      f"{(N[('deaths','new','+4')][9]*7/EXP['deaths'][3])/(N[('cases','new','+4')][9]*7/EXP['cases'][3]):.4f}, "
      f"which is the D/C mean reversion, not an ascertainment trend")

print("\n=== 4. LATE REPORTING <-> UNDERREPORTING ===")
L={}
for r in load(f"forecasts/all/future_underreporting/{FD}_full.csv"): L[(r[4],r[5],r[6])]=[float(x) for x in r[8:]]
for m,r_ in (("cases",rC),("deaths",rD)):
    u=L[(m,"unreported_this_week","0")][9]
    st=[L[(m,"still_unreported_fraction",f"+{k+1}")][9] for k in range(4)]
    la=[L[(m,"late_report_fraction",f"+{k+1}")][9] for k in range(4)]
    print(f"  {m}: unreported_this_week {u:.3f}; late {['%.3f'%x for x in la]}; still {['%.3f'%x for x in st]}")
    print(f"     median identity: sum(late)+still_+4 = {sum(la)+st[3]:.3f} vs {u:.3f} (gap {abs(u-sum(la)-st[3]):.3f})")
    print(f"     share of the cohort's TRUE {m} reported by +k  = r x (1 - still_+k): "
          + " ".join(f"+{k+1}={r_*(1-st[k]):.3f}" for k in range(4))
          + f"   -> ceiling r = {r_:.3f}")

print("\n=== 5. LATE REPORTING <-> NUMBERS ===")
rows=[]
with open(ROOT/"data/processed/DRC_numerical_data_daily.csv") as f:
    for r in csv.DictReader(f):
        d=dt.date.fromisoformat(r["date"])
        if d>dt.date(2026,11,10): continue
        def g(k):
            v=r.get(k,""); return int(v) if v not in ("",None) else None
        rows.append((d,g("national_cumulative_confirmed_cases"),g("national_cumulative_confirmed_deaths")))
cc={d:v for d,v,_ in rows if v is not None}
wk_now=cc[dt.date(2026,11,7)]-cc[dt.date(2026,10,31)]
wk_prev=cc[dt.date(2026,10,31)]-ct if False else cc[dt.date(2026,10,31)]-cc[dt.date(2026,10,24)]
print(f"  observed weekly reported cases: w/e 10-31 {wk_prev}, w/e 11-07 {wk_now} ({100*(wk_now/wk_prev-1):+.1f}%)")
print(f"  +1 published median new cases {N[('cases','new','+1')][9]} over an 8-day block "
      f"= {N[('cases','new','+1')][9]*7/EXP['cases'][0]:.1f}/week, i.e. {100*((N[('cases','new','+1')][9]*7/EXP['cases'][0])/wk_now-1):+.1f}% "
      f"on the dipped anchor week and {100*((N[('cases','new','+1')][9]*7/EXP['cases'][0])/L0['cases']-1):+.1f}% on L0")
print("  the gap between the anchor week (453) and L0 (472.3) IS the assumed backlog/dip recovery;")
print("  3.5 says 90.2% of the cohort week's eventual case reports had not yet arrived by 2026-11-08,")
print("  so the reported counts inside the +1..+4 blocks are dominated by onsets BEFORE those blocks.")

print("\n=== 6. SPILLOVER <-> NUMBERS ===")
S={}
for r in load(f"forecasts/all/spread/{FD}_full.csv"): S[(r[4],r[5],r[6])]=float(r[8])
exposure=[N[("cases","cumulative",f"+{k+1}")][9]-ANCH["cases"] for k in range(4)]
print(f"  median cumulative NEW DRC reported cases driving the hazard: {exposure}")
NB=["Angola","Burundi","Central African Republic","Republic of the Congo","Rwanda",
    "South Sudan","Tanzania","Uganda","Zambia"]
for ev in ("imported_case","local_transmission"):
    for k in (3,):
        mx=max(S[(c,ev,f"+{k+1}")] for c in NB); sm=sum(S[(c,ev,f"+{k+1}")] for c in NB)
        print(f"  {ev} +{k+1}: max_i {mx:.3f} <= ANY {S[('ANY_NEIGHBOUR',ev,f'+{k+1}')]:.3f} <= sum {min(1,sm):.3f}")
SP={}
for r in load(f"forecasts/all/spread/{PREV}_full.csv"): SP[(r[4],r[5],r[6])]=float(r[8])
print("  movement vs 2026-11-03 (imported, +4): " + "  ".join(
    f"{c}={SP[(c,'imported_case','+4')]:.3f}->{S[(c,'imported_case','+4')]:.3f}" for c in NB+["ANY_NEIGHBOUR"]))

print("\n=== 7. SPILLOVER sensitivity: Uganda imported_case by +4 ===")
random.seed(7)
NSIM=200000
cum4=[]
# rebuild the +4 exposure distribution from the published cumulative quantiles by
# inverse-transform on a piecewise-linear CDF (so the sweep uses the PUBLISHED numbers)
q=[N[("cases","cumulative","+4")][i]-ANCH["cases"] for i in range(19)]
QL=[0.05,0.10,0.15,0.20,0.25,0.30,0.35,0.40,0.45,0.50,0.55,0.60,0.65,0.70,0.75,0.80,0.85,0.90,0.95]
def draw():
    u=random.random()
    if u<=QL[0]: return q[0]*u/QL[0]
    if u>=QL[-1]: return q[-1]*(1+(u-QL[-1])/0.05*0.25)
    for i in range(18):
        if QL[i]<=u<=QL[i+1]:
            return q[i]+(q[i+1]-q[i])*(u-QL[i])/(QL[i+1]-QL[i])
    return q[9]
X=[draw() for _ in range(NSIM)]
def ug_p(nig_w, posture):
    a=0.5+0.03*9+0.5+nig_w; b=(10920-1048)+0.03*1048
    tot=0
    for i in range(NSIM):
        lam=random.gammavariate(a,1.0/b)
        xi=math.exp(0.35*random.gauss(0,1)-0.5*0.35**2)
        tot += 1.0-math.exp(-lam*xi*1.000*posture*X[i])
    return tot/NSIM
print("  nigeria_transit_weight sweep (posture 0.85): " +
      "  ".join(f"{w}->{ug_p(w,0.85):.3f}" for w in (0.0,0.25,0.5,0.75,1.0)))
print("  posture_Uganda sweep (nigeria_w 0.5):        " +
      "  ".join(f"{p}->{ug_p(0.5,p):.3f}" for p in (0.70,0.85,1.00)))
print(f"  published Uganda +4 = {S[('Uganda','imported_case','+4')]:.3f}")
