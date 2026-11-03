#!/usr/bin/env python3
"""Backtest / parameter selection for forecast_date 2026-11-03.
(a) level-estimator comparison across origins  (b) EWMA day-of-week profile
(c) provincial (bloc) decomposition  (d) ghat with the trailing-7 week as the latest level
(e) D/C ratio AR(1)
Run: python3 -I reasoning/code/all_forecast_backtest_2026-11-03.py
"""
import csv,math,datetime as dt
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CUT=dt.date(2026,11,3); ANCHOR=dt.date(2026,10,31)
rows=[]
with open(ROOT/"data/processed/DRC_numerical_data_daily.csv") as f:
    for r in csv.DictReader(f):
        d=dt.date.fromisoformat(r["date"])
        if d>CUT: continue
        g=lambda k:(int(r[k]) if r.get(k) not in ("",None) else None)
        rows.append((d,g("national_cumulative_confirmed_cases"),g("national_cumulative_confirmed_deaths")))
rows.sort()
def daily(idx):
    pts=[(r[0],r[idx]) for r in rows if r[idx] is not None]
    out={}
    for (d0,v0),(d1,v1) in zip(pts,pts[1:]):
        n=(d1-d0).days
        for j in range(1,n+1): out[d0+dt.timedelta(days=j)]=(v1-v0)/n
    return out
DC,DD=daily(1),daily(2)
FIRST=min(DC)
def blk(dm,lo,hi):
    s=0.0;d=lo
    while d<=hi:
        if d not in dm: return None
        s+=dm[d];d+=dt.timedelta(days=1)
    return s

# ---------- (b) EWMA day-of-week profile ----------
HL=28.0  # half-life in days
def dow_ewma(dm,end,win=112):
    tot=[0.0]*7;wt=[0.0]*7
    for d,v in dm.items():
        a=(end-d).days
        if 0<=a<win:
            w=0.5**(a/HL); tot[d.weekday()]+=w*v; wt[d.weekday()]+=w
    m=[tot[i]/wt[i] for i in range(7)];gm=sum(m)/7
    return [x/gm for x in m]
names="Mon Tue Wed Thu Fri Sat Sun".split()
MC_E=dow_ewma(DC,ANCHOR); MD_E=dow_ewma(DD,ANCHOR)
print("EWMA(hl=28d) DOW cases ", " ".join(f"{names[i]}{MC_E[i]:6.3f}" for i in range(7)))
print("EWMA(hl=28d) DOW deaths", " ".join(f"{names[i]}{MD_E[i]:6.3f}" for i in range(7)))
def expo(mult,lo,hi):
    s=0.0;d=lo
    while d<=hi: s+=mult[d.weekday()];d+=dt.timedelta(days=1)
    return s
HOR=[dt.date(2026,11,8),dt.date(2026,11,15),dt.date(2026,11,22),dt.date(2026,11,29)]
BLO=[ANCHOR+dt.timedelta(days=1)]+[h+dt.timedelta(days=1) for h in HOR[:-1]]
print("block +1 exposure (8 d, two Sundays): cases EWMA %.4f  deaths EWMA %.4f"%(
      expo(MC_E,BLO[0],HOR[0]),expo(MD_E,BLO[0],HOR[0])))

# ---------- (a) level-estimator backtest ----------
# For each Saturday origin, compare estimators against the realised NEXT 7 days (Sun..Sat).
def ests(dm,mult,o):
    e={}
    e["m7"]=blk(dm,o-dt.timedelta(days=6),o)
    e["m14"]=blk(dm,o-dt.timedelta(days=13),o)
    e["m28"]=blk(dm,o-dt.timedelta(days=27),o)
    e["m14"]=e["m14"]/2 if e["m14"] else None
    e["m28"]=e["m28"]/4 if e["m28"] else None
    # last complete Mon-Sun week strictly before the origin
    back=o
    while back.weekday()!=6: back-=dt.timedelta(days=1)
    e["lastwk"]=blk(dm,back-dt.timedelta(days=6),back)
    # partial Mon..origin, DOW-scaled with the EWMA profile at that origin
    mon=o-dt.timedelta(days=o.weekday())
    if mon<=o and mon!=o:
        mE=dow_ewma(dm,o)
        b=blk(dm,mon,o)
        e["cohort"]=b*7.0/expo(mE,mon,o) if b is not None else None
    else: e["cohort"]=None
    return e
BLENDS={
 "OLD (cohort.35 lastwk.25 m14.20 m28.20)":{"cohort":.35,"lastwk":.25,"m14":.20,"m28":.20},
 "NEW (m7 .40 lastwk .20 m14 .15 m28 .25)":{"m7":.40,"lastwk":.20,"m14":.15,"m28":.25},
 "m7 only":{"m7":1.0},
 "m7 .50 m28 .50":{"m7":.50,"m28":.50},
 "m7 .30 lastwk .20 m14 .20 m28 .30":{"m7":.30,"lastwk":.20,"m14":.20,"m28":.30},
}
print("\n--- level-estimator backtest: Saturday origins, target = next 7 days (Sun..Sat) ---")
for tag,dm in (("cases",DC),("deaths",DD)):
    origins=[]
    o=dt.date(2026,8,8)
    while o<=ANCHOR-dt.timedelta(days=7):
        if blk(dm,o-dt.timedelta(days=27),o) is not None and blk(dm,o+dt.timedelta(days=1),o+dt.timedelta(days=7)) is not None:
            origins.append(o)
        o+=dt.timedelta(days=7)
    print(f"  {tag}: {len(origins)} Saturday origins {origins[0]} .. {origins[-1]}")
    res={b:[] for b in BLENDS}
    for o in origins:
        e=ests(dm,None,o); real=blk(dm,o+dt.timedelta(days=1),o+dt.timedelta(days=7))
        for b,w in BLENDS.items():
            if any(e.get(k) is None for k in w): continue
            pred=sum(w[k]*e[k] for k in w)
            res[b].append(math.log(real/pred))
    for b in BLENDS:
        v=res[b]
        if not v: continue
        bias=sum(v)/len(v); rms=math.sqrt(sum(x*x for x in v)/len(v))
        print(f"    {b:42s} n={len(v):2d} bias {bias:+.4f}  RMS {rms:.4f}")

# ---------- (d) ghat variants ----------
print("\n--- ghat with latest weekly level = trailing-7 (Sun..Sat ending anchor) ---")
PEAK=dt.date(2026,8,16); CWE=dt.date(2026,11,1)
for tag,dm in (("cases",DC),("deaths",DD)):
    # 9 weekly levels: 8 Mon-Sun weeks to 2026-10-25, then the trailing Sun-Sat week to the anchor
    w=[]
    end=dt.date(2026,10,25)
    for i in range(8,0,-1):
        hi=end-dt.timedelta(days=7*(i-1)); lo=hi-dt.timedelta(days=6)
        w.append(blk(dm,lo,hi))
    w.append(blk(dm,ANCHOR-dt.timedelta(days=6),ANCHOR))
    e={}
    e["r7_7"]=w[-1]/w[-2]
    e["w2"]=((w[-1]+w[-2])/(w[-3]+w[-4]))**0.5
    e["w3"]=((w[-1]+w[-2]+w[-3])/(w[-4]+w[-5]+w[-6]))**(1/3)
    e["w4"]=((w[-1]+w[-2]+w[-3]+w[-4])/(w[-5]+w[-6]+w[-7]+w[-8]))**0.25
    peak=blk(dm,PEAK-dt.timedelta(days=6),PEAK); nwk=(CWE-PEAK).days/7
    e["postpeak"]=(w[-1]/peak)**(1/nwk)
    for t,k in (("reg4",4),("reg6",6)):
        ys=[math.log(v) for v in w[-k:]];xs=list(range(k))
        mx=sum(xs)/k;my=sum(ys)/k
        sxx=sum((x-mx)**2 for x in xs);sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
        e[t]=math.exp(sxy/sxx)
    g=sum(e.values())/len(e)
    print(f"  {tag}: levels {[round(x,1) for x in w]}")
    print(f"     "+" ".join(f"{k}={v:.4f}" for k,v in e.items())+f"  -> ghat {g:.5f}  ln {math.log(g):+.5f}")
    print(f"     branch-A non-degenerate at all 4 horizons iff ln g <= (ln1.075-0.040)/4 = {(math.log(1.075)-0.040)/4:.5f}"
          f"  -> {'A' if math.log(g)<=(math.log(1.075)-0.040)/4 else 'B'}")

# ---------- (e) D/C ratio series + AR(1) ----------
print("\n--- reported D/C weekly ratio (Mon-Sun weeks, last entry = trailing Sun-Sat week) ---")
ser=[]
end=dt.date(2026,8,2)
while end<=dt.date(2026,10,25):
    lo=end-dt.timedelta(days=6)
    ser.append((end,blk(DD,lo,end)/blk(DC,lo,end)));end+=dt.timedelta(days=7)
ser.append((ANCHOR,blk(DD,ANCHOR-dt.timedelta(days=6),ANCHOR)/blk(DC,ANCHOR-dt.timedelta(days=6),ANCHOR)))
for d,v in ser: print(f"   {d} {v:.4f}")
ls=[math.log(v) for _,v in ser]
n=len(ls)-1
mx=sum(ls[:-1])/n; my=sum(ls[1:])/n
sxx=sum((x-mx)**2 for x in ls[:-1]); sxy=sum((x-mx)*(y-my) for x,y in zip(ls[:-1],ls[1:]))
b=sxy/sxx; a=my-b*mx
lr=math.exp(a/(1-b)) if abs(1-b)>1e-9 else float('nan')
resid=[ (y-(a+b*x)) for x,y in zip(ls[:-1],ls[1:])]
sd=math.sqrt(sum(r*r for r in resid)/(len(resid)-2))
print(f"   AR(1) on ln(D/C): beta={b:.4f} long-run={lr:.4f} resid log-sd={sd:.4f}")
print(f"   12-week arithmetic mean of the completed weeks to 2026-10-25: "
      f"{sum(v for _,v in ser[1:-1])/len(ser[1:-1]):.4f}")
print(f"   current (trailing-7) D/C = {ser[-1][1]:.4f}")
