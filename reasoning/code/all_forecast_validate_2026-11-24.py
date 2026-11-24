#!/usr/bin/env python3
"""Self-check for the 2026-11-24 combined forecast set.  Re-reads the five PUBLISHED CSVs
and checks every structural requirement, including re-deriving the 32 turning-point
boundary probabilities from the published Numbers quantiles by linear interpolation.
Run: python3 -I reasoning/code/all_forecast_validate_2026-11-24.py"""
import csv, math, datetime as dt
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
FD="2026-11-24"; AD="2026-11-20"; CWE="2026-11-22"; CTRY="DRC"
HOR=["2026-11-29","2026-12-06","2026-12-13","2026-12-20"]; DFA=["9","16","23","30"]
ANCHOR={"cases":11762,"deaths":5775}
QL=[0.05,0.10,0.15,0.20,0.25,0.30,0.35,0.40,0.45,0.50,0.55,0.60,0.65,0.70,0.75,0.80,0.85,0.90,0.95]
HDR_Q=["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
       "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
FAIL=[]
def ck(cond,msg):
    if not cond: FAIL.append(msg)
def load(p):
    with open(ROOT/p) as f:
        r=csv.reader(f); hdr=next(r); return hdr,[row for row in r]

# ---------------- 1. NUMBERS ----------------
hdr,rows=load(f"forecasts/all/numbers/{FD}_full.csv")
ck(hdr==["forecast_date","anchor_date","days_from_anchor","country","metric","type","horizon",
         "horizon_date"]+HDR_Q, "numbers header")
ck(len(rows)==16, f"numbers rows={len(rows)}")
N={}
for r in rows:
    ck(r[0]==FD and r[1]==AD and r[3]==CTRY, "numbers frame "+str(r[:4]))
    k=int(r[6][1:])-1
    ck(r[2]==DFA[k] and r[7]==HOR[k], "numbers horizon "+str(r[:8]))
    q=[int(x) for x in r[8:]]
    ck(all(q[i]<=q[i+1] for i in range(18)), f"numbers ordering {r[4]}/{r[5]}/{r[6]}")
    ck(all(x>=0 for x in q), "numbers non-negative")
    N[(r[4],r[5],k)]=q
for m in ("cases","deaths"):
    a=ANCHOR[m]
    for k in range(4):
        ck(all(x>=a for x in N[(m,"cumulative",k)]), f"cumulative>=anchor {m} +{k+1}")
        if k: ck(all(x>=y for x,y in zip(N[(m,"cumulative",k)],N[(m,"cumulative",k-1)])),
                 f"cumulative non-decreasing {m} +{k+1}")
    ck(all(c==a+n for c,n in zip(N[(m,"cumulative",0)],N[(m,"new",0)])),
       f"+1 cumulative == anchor + +1 new at every quantile ({m})")
print("NUMBERS medians  cases new",[N[("cases","new",k)][9] for k in range(4)],
      " cum",[N[("cases","cumulative",k)][9] for k in range(4)])
print("                 deaths new",[N[("deaths","new",k)][9] for k in range(4)],
      " cum",[N[("deaths","cumulative",k)][9] for k in range(4)])

# ---------------- 2. TURNING POINTS ----------------
hdr,rows=load(f"forecasts/all/turning_points/{FD}_full.csv")
ck(hdr==["forecast_date","anchor_date","days_from_anchor","country","metric","event","horizon",
         "horizon_date","probability"], "tp header")
ck(len(rows)==40, f"tp rows={len(rows)}")
T={}
for r in rows:
    ck(r[0]==FD and r[1]==AD and r[3]==CTRY, "tp frame")
    k=int(r[6][1:])-1
    ck(r[2]==DFA[k] and r[7]==HOR[k], "tp horizon")
    ck(len(r[8].split(".")[1])==2, "tp 2dp "+r[8])
    v=float(r[8]); ck(0.0<=v<=1.0, "tp range")
    T[(r[4],r[5],k)]=v
for m in ("cases","deaths"):
    for k in range(4):
        a=T[(m,"any_substantial_change",k)]
        ck(abs(T[(m,"continued_trend",k)]+a-1.0)<1e-9, f"tp sums {m}+{k+1}")
        ck(abs(T[(m,"plateau",k)]+T[(m,"peak_decline",k)]+T[(m,"reacceleration",k)]-a)<1e-9,
           f"tp any decomposition {m}+{k+1}")
# re-derive the 32 boundary probabilities from the PUBLISHED numbers quantiles
# values re-typed from the generator TRACE so the re-derivation is genuinely independent
L0={"cases":449.58,"deaths":240.53}; GH={"cases":0.973222,"deaths":0.996605}; BRANCH={"cases":"A","deaths":"A"}
EXP={"cases":[8.99275,7.0,7.0,7.0],"deaths":[8.94925,7.0,7.0,7.0]}
P_=math.log(1.075); B_=0.090; U_=0.040
def F(q,x):
    if x<=q[0]: return 0.05
    if x>=q[-1]: return 0.95
    for i in range(18):
        if q[i]<=x<=q[i+1]:
            if q[i+1]==q[i]: return QL[i]
            return QL[i]+(QL[i+1]-QL[i])*(x-q[i])/(q[i+1]-q[i])
    return 0.5
worst=0.0
for m in ("cases","deaths"):
    for k in range(4):
        g=GH[m]; l0=L0[m]; f=EXP[m][k]/7.0; mk=(k+1)*math.log(g); mrg=B_*(k+1)
        q=N[(m,"new",k)]
        if BRANCH[m]=="A":
            # branch A: reaccel is the FIXED +7.5% bar, peak_decline the compounding one
            pk=l0*math.exp(mk-mrg)*f; ct=l0*math.exp(min(mk+U_,P_))*f; rc=l0*math.exp(P_)*f
            d={"peak_decline":F(q,pk),
               "continued_trend":F(q,ct)-F(q,pk),
               "plateau":F(q,rc)-F(q,ct),
               "reacceleration":1.0-F(q,rc)}
        else:
            pk=l0*math.exp(-P_)*f; ct=l0*math.exp(max(mk-U_,-P_))*f; rc=l0*math.exp(mk+mrg)*f
            d={"peak_decline":F(q,pk),
               "plateau":F(q,ct)-F(q,pk),
               "continued_trend":F(q,rc)-F(q,ct),
               "reacceleration":1.0-F(q,rc)}
        for e,v in d.items():
            gap=abs(v-T[(m,e,k)]); worst=max(worst,gap)
            ck(gap<=0.05, f"tp re-derive {m} {e} +{k+1}: csv {T[(m,e,k)]:.2f} vs derived {v:.3f}")
print(f"TURNING POINTS: all 32 boundary probabilities re-derived from the published Numbers "
      f"quantiles; largest gap {worst:.3f}")

# ---------------- 3. SPILLOVER ----------------
hdr,rows=load(f"forecasts/all/spread/{FD}_full.csv")
ck(hdr==["forecast_date","anchor_date","days_from_anchor","source_countries","neighbour_country",
         "event","horizon","horizon_date","probability"], "spread header")
ck(len(rows)==80, f"spread rows={len(rows)}")
NB=["Angola","Burundi","Central African Republic","Republic of the Congo","Rwanda",
    "South Sudan","Tanzania","Uganda","Zambia"]
S={}
for r in rows:
    ck(r[0]==FD and r[1]==AD and r[3]==CTRY, "spread frame")
    k=int(r[6][1:])-1; ck(r[2]==DFA[k] and r[7]==HOR[k], "spread horizon")
    ck(len(r[8].split(".")[1])==3, "spread 3dp")
    S[(r[4],r[5],k)]=float(r[8])
ck(sorted(set(r[4] for r in rows))==sorted(NB+["ANY_NEIGHBOUR"]), "spread neighbour set")
for c in NB+["ANY_NEIGHBOUR"]:
    for ev in ("imported_case","local_transmission"):
        v=[S[(c,ev,k)] for k in range(4)]
        ck(all(v[i]<=v[i+1] for i in range(3)), f"spread non-decreasing {c} {ev}")
        ck(all(0<=x<=1 for x in v), "spread range")
    ck(all(S[(c,"local_transmission",k)]<=S[(c,"imported_case",k)] for k in range(4)),
       f"local<=imported {c}")
for ev in ("imported_case","local_transmission"):
    for k in range(4):
        mx=max(S[(c,ev,k)] for c in NB); sm=min(1.0,sum(S[(c,ev,k)] for c in NB))
        A=S[("ANY_NEIGHBOUR",ev,k)]
        ck(mx-1e-9<=A<=sm+1e-9, f"ANY bounds {ev} +{k+1}: {mx} <= {A} <= {sm}")
print("SPILLOVER imported +1..+4 ANY:",[S[("ANY_NEIGHBOUR","imported_case",k)] for k in range(4)],
      " Uganda:",[S[("Uganda","imported_case",k)] for k in range(4)])

# ---------------- 4. UNDERREPORTING ----------------
hdr,rows=load(f"forecasts/all/underreporting/{FD}_full.csv")
ck(hdr==["forecast_date","anchor_date","country","metric","quantity"]+HDR_Q, "ur header")
ck(len(rows)==6, f"ur rows={len(rows)}")
U={}
for r in rows:
    ck(r[0]==FD and r[1]==AD and r[2]==CTRY, "ur frame")
    v=[float(x) for x in r[5:]]
    ck(all(v[i]<=v[i+1]+1e-12 for i in range(18)), f"ur ordering {r[3]}/{r[4]}")
    U[(r[3],r[4])]=v
    dp=3 if r[4]!="underreporting_factor" else 2
    ck(all(len(x.split(".")[1])==dp for x in r[5:]), f"ur dp {r[4]}")
nt=0
for m in ("cases","deaths"):
    rr=U[(m,"reporting_rate")]; ur=U[(m,"underreporting_rate")]; uf=U[(m,"underreporting_factor")]
    ck(all(0<x<=1 for x in rr), "ur reporting_rate in (0,1]")
    for i in range(19):
        j=18-i
        ck(abs(ur[i]-(1.0-rr[j]))<=0.0011, f"ur 1-r {m} idx{i}: {ur[i]} vs {1-rr[j]:.3f}"); nt+=1
        ck(abs(uf[i]-(1.0/rr[j]))<=0.011, f"ur 1/r {m} idx{i}: {uf[i]} vs {1/rr[j]:.2f}"); nt+=1
print(f"UNDERREPORTING: {nt} monotone-transform checks; medians "
      f"cases r={U[('cases','reporting_rate')][9]} deaths r={U[('deaths','reporting_rate')][9]}")

# ---------------- 5. LATE REPORTING ----------------
hdr,rows=load(f"forecasts/all/future_underreporting/{FD}_full.csv")
ck(hdr==["forecast_date","anchor_date","current_week_ending","country","metric","quantity",
         "horizon","horizon_week_ending"]+HDR_Q, "lr header")
ck(len(rows)==18, f"lr rows={len(rows)}")
L={}
for r in rows:
    ck(r[0]==FD and r[1]==AD and r[2]==CWE and r[3]==CTRY, "lr frame")
    if r[6]=="0": ck(r[7]==CWE, "lr horizon 0 week")
    else:
        k=int(r[6][1:])-1; ck(r[7]==HOR[k], f"lr horizon week {r[6]}")
    v=[float(x) for x in r[8:]]
    ck(all(v[i]<=v[i+1]+1e-12 for i in range(18)), f"lr ordering {r[4]}/{r[5]}/{r[6]}")
    ck(all(0.0<=x<=1.0 for x in v), "lr fraction range")
    ck(all(len(x.split(".")[1])==3 for x in r[8:]), "lr 3dp")
    L[(r[4],r[5],r[6])]=v
for m in ("cases","deaths"):
    u=L[(m,"unreported_this_week","0")]
    prev=u
    for k in range(1,5):
        s=L[(m,"still_unreported_fraction",f"+{k}")]
        ck(all(a<=b+1e-12 for a,b in zip(s,prev)), f"lr still non-increasing {m} +{k}")
        ck(all(a<=b+1e-12 for a,b in zip(s,u)), f"lr still<=unreported {m} +{k}")
        prev=s
    med_sum=sum(L[(m,"late_report_fraction",f"+{k}")][9] for k in range(1,5)) \
            + L[(m,"still_unreported_fraction","+4")][9]
    print(f"LATE REPORTING {m}: unreported {u[9]:.3f}; sum(late medians)+still_+4 = {med_sum:.3f} "
          f"(gap {abs(u[9]-med_sum):.3f}, medians-of-sums vs sums-of-medians)")

# ---------------- 6. CROSS-FILE SHARED FRAME ----------------
frames=set()
for p,cols in ((f"forecasts/all/numbers/{FD}_full.csv",(0,1,2,7)),
               (f"forecasts/all/turning_points/{FD}_full.csv",(0,1,2,7)),
               (f"forecasts/all/spread/{FD}_full.csv",(0,1,2,7))):
    _,rs=load(p)
    frames.add(frozenset((r[cols[0]],r[cols[1]],r[cols[2]],r[cols[3]]) for r in rs))
ck(len(frames)==1, "shared frame (forecast_date, anchor_date, days_from_anchor, horizon_date) identical")
_,ur=load(f"forecasts/all/underreporting/{FD}_full.csv")
ck(all(r[0]==FD and r[1]==AD for r in ur), "ur shares forecast_date/anchor_date")
_,lr=load(f"forecasts/all/future_underreporting/{FD}_full.csv")
ck(all(r[0]==FD and r[1]==AD for r in lr), "lr shares forecast_date/anchor_date")
for k in range(4):
    ck(any(r[6]==f"+{k+1}" and r[7]==HOR[k] for r in lr), f"lr horizon_week_ending == horizon_date +{k+1}")

print("\n==================== SELF-CHECK ====================")
if FAIL:
    print(f"{len(FAIL)} FAILURES:")
    for f_ in FAIL: print("  !", f_)
else:
    print("ALL CHECKS PASS")
