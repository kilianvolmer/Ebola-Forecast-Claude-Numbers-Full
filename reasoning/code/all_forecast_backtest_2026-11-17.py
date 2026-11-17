#!/usr/bin/env python3
"""Scores EVERY published round's +1 `new` forecast against what the repo series has since
recorded, and classifies each realised +1 under that round's own turning-point rules where
they can be reconstructed.  Also sweeps the spillover hazard's two judgment parameters.
Run: python3 -I reasoning/code/all_forecast_backtest_2026-11-17.py"""
import csv, math, glob, datetime as dt
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CUTOFF=dt.date(2026,11,17)
rows=[]
with open(ROOT/"data/processed/DRC_numerical_data_daily.csv") as f:
    for r in csv.DictReader(f):
        d=dt.date.fromisoformat(r["date"])
        if d>CUTOFF: continue
        def g(k):
            v=r.get(k,"")
            return int(v) if v not in ("",None) else None
        rows.append((d,g("national_cumulative_confirmed_cases"),g("national_cumulative_confirmed_deaths")))
rows.sort()
def daily(i):
    pts=[(d,v) for d,v,_ in [(a,b,c) for a,b,c in rows]] if i==1 else [(d,v) for d,_,v in rows]
    pts=[(d,v) for d,v in pts if v is not None]
    out={}
    for (d0,v0),(d1,v1) in zip(pts,pts[1:]):
        n=(d1-d0).days
        for j in range(1,n+1): out[d0+dt.timedelta(days=j)]=(v1-v0)/n
    return out
DC,DD=daily(1),daily(2)
LAST=max(DC)
def blk(m,lo,hi):
    s=0.0; d=lo
    while d<=hi: s+=m.get(d,0.0); d+=dt.timedelta(days=1)
    return s
# DOW profile measured at the CURRENT anchor (one consistent profile for scaling partials)
ANCHOR=dt.date(2026,11,14)
def dow_mult(dmap):
    tot=[0.0]*7; wt=[0.0]*7
    for d,v in dmap.items():
        a=(ANCHOR-d).days
        if 0<=a<112:
            w=0.5**(a/28.0); tot[d.weekday()]+=w*v; wt[d.weekday()]+=w
    m=[tot[i]/wt[i] for i in range(7)]; gm=sum(m)/7
    return [x/gm for x in m]
MC,MD=dow_mult(DC),dow_mult(DD)
def expo(mult,lo,hi):
    s=0.0; d=lo
    while d<=hi: s+=mult[d.weekday()]; d+=dt.timedelta(days=1)
    return s

print(f"{'round':<12}{'metric':<8}{'block':<26}{'median':>8}{'realised':>10}{'logerr':>9}{'logsd':>8}{'z':>7}  in90")
recs={"cases":[],"deaths":[]}
for p in sorted(glob.glob(str(ROOT/"forecasts/all/numbers/*_full.csv"))):
    fd=Path(p).name.split("_")[0]
    with open(p) as f:
        rs=[r for r in csv.DictReader(f)]
    for metric,m,mult in (("cases",DC,MC),("deaths",DD,MD)):
        r=next((x for x in rs if x["metric"]==metric and x["type"]=="new" and x["horizon"]=="+1"),None)
        if not r: continue
        a=dt.date.fromisoformat(r["anchor_date"]); h=dt.date.fromisoformat(r["horizon_date"])
        lo=a+dt.timedelta(days=1)
        if lo>LAST: continue
        hi_obs=min(h,LAST)
        obs=blk(m,lo,hi_obs)
        ef=expo(mult,lo,h); eo=expo(mult,lo,hi_obs)
        if eo<=0: continue
        scaled=obs*ef/eo
        med=float(r["median"]); l9=float(r["lo90"]); h9=float(r["hi90"])
        sd=(math.log(h9)-math.log(l9))/3.28970725
        le=math.log(scaled/med); z=le/sd
        partial = "" if hi_obs==h else f" (partial to {hi_obs})"
        print(f"{fd:<12}{metric:<8}{str(lo)+'..'+str(h):<26}{med:>8.0f}{scaled:>10.1f}{le:>+9.4f}{sd:>8.3f}{z:>+7.2f}  "
              f"{'yes' if l9<=scaled<=h9 else 'NO'}{partial}")
        if hi_obs==h: recs[metric].append((fd,le,z))
print()
for metric in ("cases","deaths"):
    v=recs[metric]
    if not v: continue
    le=[x[1] for x in v]; zz=[x[2] for x in v]
    print(f"{metric}: n={len(v)} complete +1 blocks | mean log err {sum(le)/len(le):+.4f} | "
          f"RMS log err {math.sqrt(sum(x*x for x in le)/len(le)):.4f} | "
          f"RMS(z) {math.sqrt(sum(x*x for x in zz)/len(zz)):.3f} "
          f"(calibrated = 1.00; sampling sd of RMS(z) ~ {1/math.sqrt(2*len(v)):.2f})")

# ---- spillover hazard sweeps -------------------------------------------------------
print("\n=== SPILLOVER HAZARD SWEEPS (Uganda imported by +4) ===")
import random
random.seed(7)
EXPOSURE=1873.0      # median cumulative new DRC cases to +4, from the published Numbers CSV
AC=11376; EARLY=1048; EVD=9
def ug_p4(nig=0.5, ken=0.5, posture=0.85, early=0.03, xi_sd=0.35, w=1.0, n=200000):
    a=0.5+early*EVD+ken+nig; b=(AC-EARLY)+early*EARLY
    hit=0
    for _ in range(n):
        lam=random.gammavariate(a,1.0/b)
        xi=math.exp(xi_sd*random.gauss(0,1)-0.5*xi_sd**2)
        if random.random() < 1-math.exp(-lam*xi*w*posture*EXPOSURE): hit+=1
    return hit/n
for v in (0.0,0.25,0.5,0.75,1.0):
    print(f"  nigeria_transit_weight={v:.2f} -> {ug_p4(nig=v):.3f}")
for v in (0.70,0.85,1.00):
    print(f"  posture_Uganda={v:.2f}       -> {ug_p4(posture=v):.3f}")
for v in (0.0,0.03,0.10):
    print(f"  early_discount={v:.2f}        -> {ug_p4(early=v):.3f}")
