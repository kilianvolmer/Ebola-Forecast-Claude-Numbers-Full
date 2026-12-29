#!/usr/bin/env python3
"""
SCORING ADDENDUM for forecast_date 2026-12-29: scores the 2026-12-22 round's +1 block TWO
ways - (a) the standard DOW-rescale of the 7 observed days of 9, as every previous round has
done, and (b) using the GRID-PROVISIONAL reads for 2026-12-26/27 (47/34 and 59/26), which this
round's evidence (the exact 2026-12-19 validation) says are the two missing days' actual new
confirmed counts.  Also classifies the realised regime under the 2026-12-22 round's own rules
under both readings, and tracks its published cumulative path.
Run: python3 -I reasoning/code/all_forecast_score_2026-12-29.py
"""
import csv, math, datetime as dt
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
rows=[]
with open(ROOT/"data/processed/DRC_numerical_data_daily.csv") as f:
    for r in csv.DictReader(f):
        d=dt.date.fromisoformat(r["date"])
        g=lambda k:(int(r[k]) if r.get(k) not in ("",None) else None)
        rows.append((d,g("national_cumulative_confirmed_cases"),g("national_cumulative_confirmed_deaths")))
rows.sort()
def daily(i):
    pts=[(d,v[i-1]) for d,*v in rows if v[i-1] is not None]; o={}
    for (d0,v0),(d1,v1) in zip(pts,pts[1:]):
        n=(d1-d0).days
        for j in range(1,n+1): o[d0+dt.timedelta(days=j)]=(v1-v0)/n
    return o
DC,DD=daily(1),daily(2); A=dt.date(2026,12,25)
def blk(m,lo,hi):
    s=0.0;d=lo
    while d<=hi: s+=m.get(d,0.0); d+=dt.timedelta(days=1)
    return s
def dmult(dm):
    t=[0.0]*7;w=[0.0]*7
    for d,v in dm.items():
        a=(A-d).days
        if 0<=a<112:
            q=0.5**(a/28.0); t[d.weekday()]+=q*v; w[d.weekday()]+=q
    m=[t[i]/w[i] for i in range(7)]; gm=sum(m)/7
    return [x/gm for x in m]
MC,MD=dmult(DC),dmult(DD)
def expo(mu,lo,hi):
    s=0.0;d=lo
    while d<=hi: s+=mu[d.weekday()]; d+=dt.timedelta(days=1)
    return s
LO=dt.date(2026,12,19); HI=dt.date(2026,12,27); OBS_HI=A
GP={"cases":47+59,"deaths":34+26}
L0P={"cases":430.07,"deaths":241.29}; GHP={"cases":0.96167,"deaths":0.96922}
P_=math.log(1.075); U=0.040; B=0.090
num=dict((r["metric"],r) for r in csv.DictReader(open(ROOT/"forecasts/all/numbers/2026-12-22_full.csv"))
         if r["type"]=="new" and r["horizon"]=="+1")
cum=dict((r["metric"],r) for r in csv.DictReader(open(ROOT/"forecasts/all/numbers/2026-12-22_full.csv"))
         if r["type"]=="cumulative" and r["horizon"]=="+1")
tp=list(csv.DictReader(open(ROOT/"forecasts/all/turning_points/2026-12-22_full.csv")))
ANCH={"cases":14001,"deaths":7066}
for metric,dm,mu in (("cases",DC,MC),("deaths",DD,MD)):
    obs=blk(dm,LO,OBS_HI)
    ex_full=expo(mu,LO,HI); ex_obs=expo(mu,LO,OBS_HI)
    scaled=obs*ex_full/ex_obs                     # reading (a)
    withgp=obs+GP[metric]                         # reading (b)
    med=float(num[metric]["median"]); l90=float(num[metric]["lo90"]); h90=float(num[metric]["hi90"])
    sd=(math.log(h90)-math.log(l90))/3.28970725
    print(f"\n{metric.upper()}  published +1 median {med:.0f}  90% [{l90:.0f},{h90:.0f}]  sd {sd:.4f}")
    for lab,v in (("(a) DOW-rescaled 7 of 9 days",scaled),("(b) with grid-provisional 12-26/27",withgp)):
        le=math.log(v/med)
        print(f"   {lab:38s} block {v:7.1f}  log err {le:+.4f}  z {le/sd:+.2f}  in90 {l90<=v<=h90}")
        W=v*7.0/ex_full; c=math.log(W/L0P[metric]); m1=math.log(GHP[metric])
        reg=("reacceleration" if c>P_ else "peak_decline" if c<=m1-B
             else "continued_trend" if c<=min(m1+U,P_) else "plateau")
        pub={r["event"]:float(r["probability"]) for r in tp if r["metric"]==metric and r["horizon"]=="+1"}
        rank=sorted(["continued_trend","plateau","peak_decline","reacceleration"],key=lambda e:-pub[e]).index(reg)+1
        print(f"        weekly-equiv {W:7.2f}  c {c:+.5f}  bars peak<={m1-B:+.5f} cont<={min(m1+U,P_):+.5f} "
              f"reac>{P_:+.5f}  => {reg}  (published {pub[reg]:.2f}, rank {rank} of 4)")
    cm=float(cum[metric]["median"]); cl=float(cum[metric]["lo90"]); ch=float(cum[metric]["hi90"])
    print(f"   cumulative at 2026-12-27: published median {cm:.0f} [{cl:.0f},{ch:.0f}];  series at 2026-12-25 "
          f"{ANCH[metric]};  + grid-provisional = {ANCH[metric]+GP[metric]}  "
          f"(log err {math.log((ANCH[metric]+GP[metric])/cm):+.4f}, in90 {cl<=ANCH[metric]+GP[metric]<=ch})")
