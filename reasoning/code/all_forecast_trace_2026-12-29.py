#!/usr/bin/env python3
"""
TRACE / SENSITIVITY for the 2026-12-29 combined set.  Re-derives every cross-deliverable
number quoted in reasoning/2026-12-29_all-forecast-full.md FROM THE PUBLISHED CSVs, and runs
clean one-parameter sweeps on the central mechanism arithmetic (no Monte Carlo, so each sweep
isolates the choice).

Run: python3 -I reasoning/code/all_forecast_trace_2026-12-29.py
"""
import csv, math, datetime as dt
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; TAG = "2026-12-29"
def load(p):
    with open(ROOT/p) as f: return list(csv.DictReader(f))
NUM = load(f"forecasts/all/numbers/{TAG}_full.csv")
TP  = load(f"forecasts/all/turning_points/{TAG}_full.csv")
SP  = load(f"forecasts/all/spread/{TAG}_full.csv")
UR  = load(f"forecasts/all/underreporting/{TAG}_full.csv")
LR  = load(f"forecasts/all/future_underreporting/{TAG}_full.csv")
ANCHOR_C, ANCHOR_D = 14001, 7066

# ---------- constants recomputed from the repo (same code as the generator) ----------
rows=[]
with open(ROOT/"data/processed/DRC_numerical_data_daily.csv") as f:
    for r in csv.DictReader(f):
        d=dt.date.fromisoformat(r["date"])
        gv=lambda k:(int(r[k]) if r.get(k) not in ("",None) else None)
        rows.append((d,gv("national_cumulative_confirmed_cases"),gv("national_cumulative_confirmed_deaths")))
rows.sort()
def daily(i):
    pts=[(d,v[i]) for d,*v in [(a,b,c) for a,b,c in rows] if v[i] is not None]
    o={}
    for (d0,v0),(d1,v1) in zip(pts,pts[1:]):
        n=(d1-d0).days
        for j in range(1,n+1): o[d0+dt.timedelta(days=j)]=(v1-v0)/n
    return o
DC,DD=daily(0),daily(1); A=dt.date(2026,12,25)
def blk(m,lo,hi):
    s=0.0;d=lo
    while d<=hi: s+=m.get(d,0.0); d+=dt.timedelta(days=1)
    return s
def dmult(dm):
    t=[0.0]*7; w=[0.0]*7
    for d,v in dm.items():
        a=(A-d).days
        if 0<=a<112:
            ww=0.5**(a/28.0); t[d.weekday()]+=ww*v; w[d.weekday()]+=ww
    m=[t[i]/w[i] for i in range(7)]; gm=sum(m)/7
    return [x/gm for x in m]
MC,MD=dmult(DC),dmult(DD)
def est(dm,e):
    return dict(m7=blk(dm,e-dt.timedelta(days=6),e),prev7=blk(dm,e-dt.timedelta(days=13),e-dt.timedelta(days=7)),
                m14=blk(dm,e-dt.timedelta(days=13),e)/2.0,m28=blk(dm,e-dt.timedelta(days=27),e)/4.0)
LW=dict(m7=0.60,prev7=0.13,m14=0.10,m28=0.17)
EC,ED=est(DC,A),est(DD,A)
L0C=sum(LW[k]*EC[k] for k in LW); L0D=sum(LW[k]*ED[k] for k in LW); DCNOW=L0D/L0C
HOR=[dt.date(2027,1,3),dt.date(2027,1,10),dt.date(2027,1,17),dt.date(2027,1,24)]
BLO=[A+dt.timedelta(days=1)]+[h+dt.timedelta(days=1) for h in HOR[:-1]]
def expo(mu,lo,hi):
    s=0.0;d=lo
    while d<=hi: s+=mu[d.weekday()]; d+=dt.timedelta(days=1)
    return s
EXC=[expo(MC,l,h)/7.0 for l,h in zip(BLO,HOR)]; EXD=[expo(MD,l,h)/7.0 for l,h in zip(BLO,HOR)]
S_I,S_O=621.0/1738.0,65.0/1738.0; S_N=1-S_I-S_O          # 27-day window shares
G_I,G_N,G_O=0.98155,1.01416,0.97923                      # shrunk 3-window WLS attractors
PP=[-0.012423,-0.024846,-0.037269,-0.049692]             # PP_DRIFT, cases
HOL_M=[math.exp(-0.057),math.exp(0.000),1.0,1.0]; HOL_B=0.75
def hol(N):
    out=[];carry=0.0
    for k in range(4):
        out.append(max(0.0,N[k]*HOL_M[k]+carry)); carry=HOL_B*N[k]*(1.0-HOL_M[k])
    return out

print("=== A. CENTRAL MECHANISM ARITHMETIC, reproduced ===")
def central(wbloc=0.10, pp=PP, l0=L0C, dct=0.578, phi=0.58, dcn=DCNOW, holiday=True):
    """Returns POST-holiday weekly-equivalent paths, exactly as the generator's central path."""
    R=[S_I*G_I**k+S_N*G_N**k+S_O*G_O**k for k in (1,2,3,4)]
    pre_c=[l0*(R[k]**wbloc)*math.exp(pp[k]) for k in range(4)]
    rho=[dct+(dcn-dct)*phi**k for k in (1,2,3,4)]
    pre_d=[a*b for a,b in zip(pre_c,rho)]
    if not holiday:
        return pre_c,pre_d,rho
    nc=hol([pre_c[k]*EXC[k] for k in range(4)]); nd=hol([pre_d[k]*EXD[k] for k in range(4)])
    return [nc[k]/EXC[k] for k in range(4)],[nd[k]/EXD[k] for k in range(4)],rho
WK,WKD,RHO=central()
print(f"  L0_cases {L0C:.3f}  L0_deaths {L0D:.3f}  DC_NOW {DCNOW:.5f}")
print(f"  central weekly cases  {[round(x,2) for x in WK]}")
print(f"  rho                   {[round(x,5) for x in RHO]}")
print(f"  central weekly deaths {[round(x,2) for x in WKD]}")
print(f"  -> NEW cases  {[round(WK[k]*EXC[k],1) for k in range(4)]}")
print(f"  -> NEW deaths {[round(WKD[k]*EXD[k],1) for k in range(4)]}")
pub_nc=[int(r["median"]) for r in NUM if r["metric"]=="cases" and r["type"]=="new"]
pub_nd=[int(r["median"]) for r in NUM if r["metric"]=="deaths" and r["type"]=="new"]
print(f"  published medians NEW cases {pub_nc}  deaths {pub_nd}")

print("\n=== B. ONE-PARAMETER SWEEPS on the central path (mechanism only) ===")
def show(tag,wk,wkd):
    print(f"  {tag:46s} wkly cases {[round(x,1) for x in wk]}  +1 {100*(wk[0]/WK[0]-1):+.2f}%  +4 {100*(wk[3]/WK[3]-1):+.2f}%")
show("ADOPTED (W_BLOC 0.10, W_COND 0.50, holiday on)",WK,WKD)
w_,wd_,_=central(holiday=False); show("HOLIDAY MECHANISM OFF",w_,wd_)
for wb in (0.0,0.05,0.15,0.20):
    w,wd,_=central(wbloc=wb); show(f"W_BLOC = {wb}",w,wd)
for shr,lab in ((0.0,"POSTPEAK_SHRINK = 0 (no drift at all)"),(1.0,"POSTPEAK_SHRINK = 1.0")):
    w,wd,_=central(pp=[p*(shr/0.5) for p in PP]); show(lab,w,wd)
# W_COND sweep: rebuild the drift for other conditional weights
PP_UNC=[-0.02946,-0.05097,-0.05590,-0.07723]; PP_CON=[-0.04214,-0.07940,-0.09416,-0.09983]
for wc in (0.0,0.25,0.75,1.0):
    bl=[wc*c+(1-wc)*u for c,u in zip(PP_CON,PP_UNC)]
    be=sum((k+1)*bl[k] for k in range(4))/sum((k+1)**2 for k in range(4))
    w,wd,_=central(pp=[0.5*be*(k+1) for k in range(4)]); show(f"W_COND = {wc} (drift {be:+.5f}/k)",w,wd)
for lab,l0 in (("L0 = m7 (435)",435.0),("L0 = prev7 (408)",408.0),("L0 = m14 (421.5)",421.5),
               ("L0 = m28 (436.75)",436.75),("L0 = monsun w/e 12-20 (431)",431.0),
               ("L0 = cohort Mon-Fri (416.1)",416.06),("L0 = Mon-grid m7 (413)",413.0),
               ("L0 = Thu-grid m7 (453)",453.0)):
    w,wd,_=central(l0=l0); show(lab,w,wd)
print("  -- deaths-side (central case path held fixed) --")
for dct,phi in ((0.53220,0.58),(0.53715,0.58),(0.54229,0.58),(0.56403,0.58),(0.565,0.55),
                (0.578,0.58),(0.578,0.30),(0.578,0.80),(0.58285,0.58),(0.59577,0.58),(DCNOW,1.0)):
    _,wd,rho=central(dct=dct,phi=phi)
    print(f"    dc_target {dct:.5f} phi {phi:.2f}: rho {[round(x,4) for x in rho]}  "
          f"weekly deaths {[round(x,1) for x in wd]}  +1 {100*(wd[0]/WKD[0]-1):+.2f}%")

print("\n=== C. WEEKLY-GRID COUNTERFACTUAL (the alignment question of this round) ===")
print("  If the weekly grid ended on each weekday instead of Friday, the blended L0 and the")
print("  resulting +1 weekly-equivalent central path would be:")
for off in range(7):
    e=A-dt.timedelta(days=off)
    ec=est(DC,e); ed=est(DD,e)
    l0c=sum(LW[k]*ec[k] for k in LW); l0d=sum(LW[k]*ed[k] for k in LW)
    w,wd,_=central(l0=l0c,dcn=l0d/l0c)
    print(f"    w/e {e} ({e.strftime('%a')}): m7 {ec['m7']:.0f} L0 {l0c:.1f} D/C {l0d/l0c:.4f} "
          f"-> +1 weekly cases {w[0]:.1f} ({100*(w[0]/WK[0]-1):+.1f}% vs adopted), deaths {wd[0]:.1f}")

print("\n=== D. NUMBERS <-> TURNING POINTS ===")
P=math.log(1.075);B=0.090;U=0.040;CUT=(P-U)/4.0
GHC,GHD=0.99664,1.01770
for metric,gh,l0,EX in (("cases",GHC,L0C,EXC),("deaths",GHD,L0D,EXD)):
    br="A" if math.log(gh)<=CUT else "B"
    print(f"  {metric}: ghat {gh:.5f} branch {br} (cut {math.exp(CUT):.5f})")
    for k in range(4):
        mk=(k+1)*math.log(gh); mg=B*(k+1)
        if br=="A": tp_,tc_,tr_=l0*math.exp(mk-mg),l0*math.exp(min(mk+U,P)),l0*math.exp(P)
        else:       tp_,tc_,tr_=l0*math.exp(-P),l0*math.exp(max(mk-U,-P)),l0*math.exp(mk+mg)
        print(f"    +{k+1} bars as NEW counts: peak {tp_*EX[k]:.1f}  cont {tc_*EX[k]:.1f}  reac {tr_*EX[k]:.1f}"
              f"   published median NEW {(pub_nc if metric=='cases' else pub_nd)[k]}")

print("\n=== E. NUMBERS <-> SPILLOVER (shared exposure) ===")
cumc=[int(r["median"]) for r in NUM if r["metric"]=="cases" and r["type"]=="cumulative"]
print(f"  median cumulative NEW DRC cases over the four blocks = {[c-ANCHOR_C for c in cumc]}")
print("  (equal, to the unit, to the Numbers CSV median cumulative minus the anchor)")
for c in ("Uganda","South Sudan","Rwanda","Central African Republic","ANY_NEIGHBOUR"):
    v=[r["probability"] for r in SP if r["neighbour_country"]==c and r["event"]=="imported_case"]
    print(f"    {c:26s} imported {v}")

print("\n=== F. LATE REPORTING <-> UNDERREPORTING (the partition) ===")
for m in ("cases","deaths"):
    r_=float(next(r for r in UR if r["metric"]==m and r["quantity"]=="reporting_rate")["median"])
    st=[float(next(r for r in LR if r["metric"]==m and r["quantity"]=="still_unreported_fraction"
                   and r["horizon"]==f"+{k}")["median"]) for k in (1,2,3,4)]
    un=float(next(r for r in LR if r["metric"]==m and r["quantity"]=="unreported_this_week")["median"])
    print(f"  {m}: r={r_:.3f}  unreported_this_week={un:.3f}  still={[round(x,3) for x in st]}")
    print(f"       share of the cohort's TRUE {m} reported by +k = r x (1-still): "
          + "  ".join(f"+{k+1}={r_*(1-st[k]):.3f}" for k in range(4))
          + f"   ceiling {r_:.3f}, never reported {1-r_:.3f}")

_w12c=[blk(DC,A-dt.timedelta(days=7*i+6),A-dt.timedelta(days=7*i)) for i in range(12)]
_w12d=[blk(DD,A-dt.timedelta(days=7*i+6),A-dt.timedelta(days=7*i)) for i in range(12)]
DC12=sum(_w12d)/sum(_w12c)
print("\n=== G. NUMBERS <-> UNDERREPORTING (reported D/C vs the two ascertainment rates) ===")
rC=float(next(r for r in UR if r["metric"]=="cases" and r["quantity"]=="reporting_rate")["median"])
rD=float(next(r for r in UR if r["metric"]=="deaths" and r["quantity"]=="reporting_rate")["median"])
print(f"  r_C={rC:.3f} r_D={rD:.3f} ratio={rC/rD:.4f}")
print(f"  implied TRUE cumulative CFR at the anchor = {ANCHOR_D/ANCHOR_C:.5f} x {rC/rD:.4f} = {ANCHOR_D/ANCHOR_C*rC/rD:.4f}")
for k in range(4):
    print(f"    +{k+1}: published reported D/C of the medians = {pub_nd[k]}/{pub_nc[k]} = {pub_nd[k]/pub_nc[k]:.4f}"
          f"  -> implied TRUE CFR {pub_nd[k]/pub_nc[k]*rC/rD:.4f}")
cum_d=[int(r["median"]) for r in NUM if r["metric"]=="deaths" and r["type"]=="cumulative"]
print(f"  cumulative reported CFR: anchor {ANCHOR_D/ANCHOR_C:.5f} -> +4 {cum_d[3]/cumc[3]:.5f}")
print(f"  implied TRUE weekly flows at the anchor: cases {L0C/rC:.0f}/wk deaths {L0D/rD:.0f}/wk "
      f"flow CFR {(L0D/rD)/(L0C/rC):.4f}; using the 12-week ratio-of-sums D/C {DC12:.5f} instead {DC12*rC/rD:.4f}")
