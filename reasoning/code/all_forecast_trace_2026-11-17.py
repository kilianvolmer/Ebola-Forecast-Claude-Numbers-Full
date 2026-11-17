#!/usr/bin/env python3
"""Coherence trace for the 2026-11-17 combined set.  Re-derives every cross-deliverable
number quoted in reasoning/2026-11-17_all-forecast-full.md FROM THE PUBLISHED CSVs, and
runs clean one-parameter sensitivity sweeps on (a) the central-path mechanism and (b) the
spillover hazard.  Run: python3 -I reasoning/code/all_forecast_trace_2026-11-17.py"""
import csv, math, datetime as dt
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
FD="2026-11-17"; AD="2026-11-14"; CWE="2026-11-15"
AC, ADTH = 11376, 5568
EXPC=[8.06787,7.0,7.0,7.0]; EXPD=[8.02569,7.0,7.0,7.0]
L0C, L0D = 460.69, 241.11
def load(p):
    with open(ROOT/p) as f:
        r=csv.reader(f); next(r); return [row for row in r]

N={}
for r in load(f"forecasts/all/numbers/{FD}_full.csv"):
    N[(r[4],r[5],int(r[6][1:])-1)]=[int(x) for x in r[8:]]
print("=== 1. NUMBERS ===")
mc=[N[("cases","new",k)][9] for k in range(4)]
md=[N[("deaths","new",k)][9] for k in range(4)]
cc=[N[("cases","cumulative",k)][9] for k in range(4)]
cd=[N[("deaths","cumulative",k)][9] for k in range(4)]
print(f"new cases medians   {mc}   weekly-equiv {[round(mc[k]*7/EXPC[k],2) for k in range(4)]}"
      f"   vs L0 {[f'{100*(mc[k]*7/EXPC[k]/L0C-1):+.2f}%' for k in range(4)]}")
print(f"new deaths medians  {md}   weekly-equiv {[round(md[k]*7/EXPD[k],2) for k in range(4)]}"
      f"   vs L0 {[f'{100*(md[k]*7/EXPD[k]/L0D-1):+.2f}%' for k in range(4)]}")
print(f"+1 identity: cases {AC}+{mc[0]}={AC+mc[0]} vs csv {cc[0]}  |  deaths {ADTH}+{md[0]}={ADTH+md[0]} vs csv {cd[0]}")
print(f"+4 median cumulative cases {cc[3]} vs anchor+sum(medians) {AC+sum(mc)} "
      f"(+{cc[3]-AC-sum(mc)} = {100*(cc[3]-AC-sum(mc))/(cc[3]-AC):.1f}% of the increment)")
print(f"+4 median cumulative deaths {cd[3]} vs anchor+sum(medians) {ADTH+sum(md)} "
      f"(+{cd[3]-ADTH-sum(md)} = {100*(cd[3]-ADTH-sum(md))/(cd[3]-ADTH):.1f}%)")
print(f"naive 'repeat the trailing week': cases 456*{EXPC[0]:.5f}/7 = {456*EXPC[0]/7:.1f} "
      f"(published {mc[0]}, {100*(mc[0]/(456*EXPC[0]/7)-1):+.1f}%);  "
      f"deaths 245*{EXPD[0]:.5f}/7 = {245*EXPD[0]/7:.1f} (published {md[0]}, "
      f"{100*(md[0]/(245*EXPD[0]/7)-1):+.1f}%)")
print(f"flat-L0-no-drift cumulative at +4: {AC+round(L0C*EXPC[0]/7)+3*round(L0C)} vs published {cc[3]}")
print(f"reported D/C of the published medians (weekly-equiv): "
      f"{[round((md[k]*7/EXPD[k])/(mc[k]*7/EXPC[k]),4) for k in range(4)]}")
print(f"cumulative reported CFR: anchor {ADTH/AC:.5f} -> +4 {cd[3]/cc[3]:.5f}")
for k in range(4):
    lo,hi=N[("cases","new",k)][0],N[("cases","new",k)][18]
    lo2,hi2=N[("deaths","new",k)][0],N[("deaths","new",k)][18]
    print(f"  +{k+1} 90% new cases [{lo},{hi}] factor {hi/lo:.2f}, logsd {(math.log(hi)-math.log(lo))/3.28971:.4f}"
          f" | deaths [{lo2},{hi2}] factor {hi2/lo2:.2f}, logsd {(math.log(hi2)-math.log(lo2))/3.28971:.4f}")
for k in range(4):
    c=N[("cases","cumulative",k)]; d=N[("deaths","cumulative",k)]
    print(f"  +{k+1} 90% cumulative cases [{c[0]},{c[18]}] ({100*(c[0]/c[9]-1):+.1f}% / {100*(c[18]/c[9]-1):+.1f}%)"
          f" | deaths [{d[0]},{d[18]}] ({100*(d[0]/d[9]-1):+.1f}% / {100*(d[18]/d[9]-1):+.1f}%)")

print("\n=== 2. CENTRAL-PATH SENSITIVITY (mechanism arithmetic only) ===")
PP=[-0.01931,-0.02880,-0.03387,-0.04374]
def path(sI,sO,gI,gN,gO,W):
    sN=1-sI-sO
    out=[]
    for k in (1,2,3,4):
        R=sI*gI**k+sN*gN**k+sO*gO**k
        out.append(L0C*(R**W)*math.exp(PP[k-1]))
    return out
new_comp=dict(sI=0.4716,sO=0.0671,gI=0.98532,gN=0.98526,gO=0.96771)
old_comp=dict(sI=0.463,  sO=0.084,  gI=0.97800,gN=1.04250,gO=1.05790)  # carried 10-31 read
for tag,kw,W in (("adopted (fresh ECDC composition, W_BLOC=0.20)",new_comp,0.20),
                 ("W_BLOC=0 (no provincial mechanism at all)",new_comp,0.0),
                 ("W_BLOC=0.35 on the fresh composition",new_comp,0.35),
                 ("LAST ROUND's carried 10-31 composition, W_BLOC=0.35",old_comp,0.35)):
    p=path(W=W,**kw)
    print(f"  {tag:<52} weekly-equiv {[round(x,2) for x in p]}  +1 NEW {p[0]*EXPC[0]/7:.1f}")
for s in (0.0,0.25,0.5,0.75,1.0):
    p=[L0C*math.exp(s*b*2) for b in PP]   # PP already = 0.5*bias; s=0.5 reproduces adopted
    print(f"  POSTPEAK_SHRINK={s:.2f} (bloc off): weekly-equiv {[round(x,1) for x in p]}")

print("\n=== 3. TURNING POINTS <- NUMBERS ===")
T={}
for r in load(f"forecasts/all/turning_points/{FD}_full.csv"):
    T[(r[4],r[5],int(r[6][1:])-1)]=float(r[8])
QL=[0.05,0.10,0.15,0.20,0.25,0.30,0.35,0.40,0.45,0.50,0.55,0.60,0.65,0.70,0.75,0.80,0.85,0.90,0.95]
def F(q,x):
    if x<=q[0]: return 0.05
    if x>=q[-1]: return 0.95
    for i in range(18):
        if q[i]<=x<=q[i+1]:
            return QL[i] if q[i+1]==q[i] else QL[i]+0.05*(x-q[i])/(q[i+1]-q[i])
    return 0.5
GH={"cases":0.986290,"deaths":1.000530}; L0={"cases":L0C,"deaths":L0D}
EX={"cases":EXPC,"deaths":EXPD}; P_=math.log(1.075); B_=0.090; U_=0.040
for m in ("cases","deaths"):
    print(f"  {m}: ghat={GH[m]:.5f}  L0={L0[m]:.2f}  branch A")
    for k in range(4):
        f=EX[m][k]/7.0; mk=(k+1)*math.log(GH[m]); q=N[(m,"new",k)]
        pk=L0[m]*math.exp(mk-B_*(k+1))*f; ct=L0[m]*math.exp(min(mk+U_,P_))*f; rc=L0[m]*math.exp(P_)*f
        print(f"    +{k+1}: bars new<= {pk:.1f} / {ct:.1f} / {rc:.1f}  ->  "
              f"peak {F(q,pk):.3f}[{T[(m,'peak_decline',k)]:.2f}] "
              f"cont {F(q,ct)-F(q,pk):.3f}[{T[(m,'continued_trend',k)]:.2f}] "
              f"plat {F(q,rc)-F(q,ct):.3f}[{T[(m,'plateau',k)]:.2f}] "
              f"reac {1-F(q,rc):.3f}[{T[(m,'reacceleration',k)]:.2f}]")

print("\n=== 4. SPILLOVER <- NUMBERS ===")
S={}
for r in load(f"forecasts/all/spread/{FD}_full.csv"):
    S[(r[4],r[5],int(r[6][1:])-1)]=float(r[8])
print(f"  median cumulative new DRC cases from the Numbers CSV: "
      f"{[N[('cases','cumulative',k)][9]-AC for k in range(4)]}")
NB=["Uganda","South Sudan","Rwanda","Central African Republic","Burundi",
    "Republic of the Congo","Tanzania","Zambia","Angola"]
for ev in ("imported_case","local_transmission"):
    for k in range(4):
        mx=max(S[(c,ev,k)] for c in NB); sm=sum(S[(c,ev,k)] for c in NB)
        print(f"  {ev} +{k+1}: ANY={S[('ANY_NEIGHBOUR',ev,k)]:.3f}  bounds [{mx:.3f}, {min(1,sm):.3f}]")
print("  imported by +4 per neighbour: "+" ".join(f"{c}={S[(c,'imported_case',3)]:.3f}" for c in NB))

print("\n=== 5. UNDERREPORTING <-> NUMBERS <-> LATE REPORTING ===")
U={}
for r in load(f"forecasts/all/underreporting/{FD}_full.csv"):
    U[(r[3],r[4])]=[float(x) for x in r[5:]]
rC=U[("cases","reporting_rate")][9]; rD=U[("deaths","reporting_rate")][9]
print(f"  r_C={rC:.3f}  r_D={rD:.3f}  ratio={rC/rD:.4f}")
print(f"  reported cumulative CFR {ADTH/AC:.5f} -> implied TRUE cumulative CFR {ADTH/AC*rC/rD:.4f}")
print(f"  implied true current flows: cases {L0C/rC:.0f}/wk, deaths {L0D/rD:.0f}/wk, flow CFR {(L0D/rD)/(L0C/rC):.4f}")
Lr={}
for r in load(f"forecasts/all/future_underreporting/{FD}_full.csv"):
    Lr[(r[4],r[5],r[6])]=[float(x) for x in r[8:]]
for m,rr in (("cases",rC),("deaths",rD)):
    u=Lr[(m,"unreported_this_week","0")][9]
    st=[Lr[(m,"still_unreported_fraction",f"+{k}")][9] for k in range(1,5)]
    la=[Lr[(m,"late_report_fraction",f"+{k}")][9] for k in range(1,5)]
    print(f"  {m}: unreported_this_week={u:.3f}  late={[round(x,3) for x in la]}  still={[round(x,3) for x in st]}")
    print(f"       identity on medians: sum(late)+still_+4 = {sum(la)+st[3]:.3f} vs {u:.3f} (gap {abs(u-sum(la)-st[3]):.3f})")
    print(f"       share of the cohort's TRUE {m} reported by +k = r*(1-still_k): "
          + " ".join(f"+{k+1}={rr*(1-st[k]):.3f}" for k in range(4))
          + f"   (ceiling r={rr:.3f})")
# late reporting <-> numbers: backlog arriving inside the +1 block
for m,lev,ex in (("cases",456.0,EXPC[0]),("deaths",245.0,EXPD[0])):
    u=Lr[(m,"unreported_this_week","0")][9]; la1=Lr[(m,"late_report_fraction","+1")][9]
    coh = lev/ (1-u) if u<1 else None
    print(f"  {m}: the +1 block (8 d) contains the cohort's '+1' backfill. Published median NEW "
          f"{(mc if m=='cases' else md)[0]} vs naive repeat {lev*ex/7:.1f}; cohort late_+1 median "
          f"{la1:.3f} of a cohort whose reported-so-far part is {1-u:.3f}.")
