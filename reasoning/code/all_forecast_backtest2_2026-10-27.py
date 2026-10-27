"""Phase-split backtest + D/C dynamics for the 2026-10-27 DRC BDBV round.
Run: python3 -I reasoning/code/all_forecast_backtest2_2026-10-27.py
"""
import csv, math, datetime as dt, statistics as st
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
CUTOFF = dt.date(2026,10,27)
rows=[]
with open(ROOT/"data/processed/DRC_numerical_data_daily.csv") as f:
    for r in csv.DictReader(f):
        d=dt.date.fromisoformat(r["date"])
        if d>CUTOFF: continue
        def g(k):
            v=r.get(k,"");  return int(v) if v not in ("",None) else None
        rows.append((d,g("national_cumulative_confirmed_cases"),g("national_cumulative_confirmed_deaths")))
rows.sort()
def daily(i):
    pts=[(r[0],r[i]) for r in rows if r[i] is not None]; out={}
    for (d0,v0),(d1,v1) in zip(pts,pts[1:]):
        n=(d1-d0).days
        for j in range(1,n+1): out[d0+dt.timedelta(days=j)]=(v1-v0)/n
    return out
DC=daily(1); DD=daily(2); A=max(DC)
def dow_mult(dmap,end,win=70):
    tot=[0.]*7;cnt=[0]*7
    for d,v in dmap.items():
        if end-dt.timedelta(days=win-1)<=d<=end: tot[d.weekday()]+=v;cnt[d.weekday()]+=1
    m=[tot[i]/cnt[i] for i in range(7)];gm=sum(m)/7;return [x/gm for x in m]
MC=dow_mult(DC,A);MD=dow_mult(DD,A)
def block(dm,lo,hi):
    s=0.;d=lo
    while d<=hi:
        if d not in dm: return None
        s+=dm[d];d+=dt.timedelta(days=1)
    return s
def expo(m,lo,hi):
    s=0.;d=lo
    while d<=hi: s+=m[d.weekday()];d+=dt.timedelta(days=1)
    return s
def lvl(dm,m,t0,w):
    b=block(dm,t0-dt.timedelta(days=w-1),t0)
    return None if b is None else b*7/expo(m,t0-dt.timedelta(days=w-1),t0)
def real(dm,m,t0,k):
    lo=t0+dt.timedelta(days=7*(k-1)+1);hi=t0+dt.timedelta(days=7*k)
    b=block(dm,lo,hi); return None if b is None else b*7/expo(m,lo,hi)

PHASES=[("GROWTH  <=08-16", dt.date(2026,6,18), dt.date(2026,8,16)),
        ("DECLINE 08-17..09-27", dt.date(2026,8,17), dt.date(2026,9,27)),
        ("FLAT    09-28..", dt.date(2026,9,28), A)]
W7=0.5   # blend weight on the 7-day level (RMSE-optimal region 0.5-0.8 for both metrics)
print("=== Forward drift ln(realised_k / blend) per week, by phase of the ORIGIN ===")
for name,dm,m in (("cases",DC,MC),("deaths",DD,MD)):
    print(f"--- {name} (blend {W7:.1f}*m7+{1-W7:.1f}*m14) ---")
    for lab,p0,p1 in PHASES:
        out=[]
        for k in (1,2,3,4):
            errs=[]
            t0=p0
            while t0<=min(p1,A-dt.timedelta(days=7*k)):
                e7=lvl(dm,m,t0,7);e14=lvl(dm,m,t0,14);r=real(dm,m,t0,k)
                if e7 and e14 and r:
                    e=W7*e7+(1-W7)*e14
                    errs.append(math.log(r/e))
                t0+=dt.timedelta(days=1)
            if errs: out.append(f"k={k}: {st.mean(errs)/k:+.4f}/wk (tot {st.mean(errs):+.4f}, sd {st.pstdev(errs):.4f}, n={len(errs)})")
        print(f"   {lab:22s} " + "  ".join(out))

print("\n=== Non-overlapping weekly ratios of the weekly series, last 8 weeks ===")
def week_series(dm):
    out={};d=dt.date(2026,8,2)
    while d<=A:
        b=block(dm,d-dt.timedelta(days=6),d)
        if b is not None: out[d]=b
        d+=dt.timedelta(days=7)
    return out
WC=week_series(DC);WD=week_series(DD)
ks=sorted(WC)
for i in range(1,len(ks)):
    k=ks[i];p=ks[i-1]
    print(f"  {k}: cases {WC[k]:6.1f} ratio {WC[k]/WC[p]:.3f} | deaths {WD[k]:6.1f} ratio {WD[k]/WD[p]:.3f}")
# the partial current week, DOW-scaled
lo=dt.date(2026,10,19)
pc=block(DC,lo,A)*7/expo(MC,lo,A); pd_=block(DD,lo,A)*7/expo(MD,lo,A)
print(f"  2026-10-25 (6/7 days, DOW-scaled): cases {pc:6.1f} ratio {pc/WC[dt.date(2026,10,18)]:.3f} | "
      f"deaths {pd_:6.1f} ratio {pd_/WD[dt.date(2026,10,18)]:.3f}")

print("\n=== D/C AR(1) forecast from the current partial week ===")
sub=[(k,WD[k]/WC[k]) for k in ks]+[(dt.date(2026,10,25),pd_/pc)]
xs=[math.log(r) for _,r in sub[:-1]];ys=[math.log(r) for _,r in sub[1:]]
n=len(xs);mx=sum(xs)/n;my=sum(ys)/n
sxx=sum((x-mx)**2 for x in xs);sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
beta=sxy/sxx;alpha=my-beta*mx
resid=[y-(alpha+beta*x) for x,y in zip(xs,ys)]
print(f"  fit incl. the partial week: beta={beta:+.4f} alpha={alpha:+.4f} "
      f"long-run D/C={math.exp(alpha/(1-beta)):.4f} resid sd={st.pstdev(resid):.4f} n={n}")
cur=math.log(pd_/pc); path=[]
for k in range(1,5):
    cur=alpha+beta*cur; path.append(math.exp(cur))
print("  D/C path +1..+4: " + " ".join(f"{p:.4f}" for p in path))

print("\n=== AR(1) on ln(weekly deaths level) incl. the partial week ===")
lv=[WD[k] for k in ks]+[pd_]
xs=[math.log(v) for v in lv[:-1]];ys=[math.log(v) for v in lv[1:]]
n=len(xs);mx=sum(xs)/n;my=sum(ys)/n
sxx=sum((x-mx)**2 for x in xs);sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
b2=sxy/sxx;a2=my-b2*mx
print(f"  beta={b2:+.4f} long-run={math.exp(a2/(1-b2)):.1f} resid sd="
      f"{st.pstdev([y-(a2+b2*x) for x,y in zip(xs,ys)]):.4f}")
cur=math.log(pd_);p2=[]
for k in range(1,5):
    cur=a2+b2*cur;p2.append(math.exp(cur))
print("  deaths level path +1..+4: " + " ".join(f"{p:.1f}" for p in p2))

print("\n=== AR(1) on ln(weekly cases level) incl. the partial week ===")
lv=[WC[k] for k in ks]+[pc]
xs=[math.log(v) for v in lv[:-1]];ys=[math.log(v) for v in lv[1:]]
n=len(xs);mx=sum(xs)/n;my=sum(ys)/n
sxx=sum((x-mx)**2 for x in xs);sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
b3=sxy/sxx;a3=my-b3*mx
print(f"  beta={b3:+.4f} long-run={math.exp(a3/(1-b3)):.1f} resid sd="
      f"{st.pstdev([y-(a3+b3*x) for x,y in zip(xs,ys)]):.4f}")
cur=math.log(pc);p3=[]
for k in range(1,5):
    cur=a3+b3*cur;p3.append(math.exp(cur))
print("  cases level path +1..+4: " + " ".join(f"{p:.1f}" for p in p3))

print("\n=== Level estimators at the anchor 2026-10-24 ===")
for name,dm,m in (("cases",DC,MC),("deaths",DD,MD)):
    e={w:lvl(dm,m,A,w) for w in (7,14,21,28)}
    print(f"  {name}: m7={e[7]:.1f} m14={e[14]:.1f} m21={e[21]:.1f} m28={e[28]:.1f}")
    lo=dt.date(2026,10,19)
    print(f"          Mon-Sat cohort-week scaled = {block(dm,lo,A)*7/expo(m,lo,A):.1f}; "
          f"last complete Mon-Sun week (10-12..10-18) = {block(dm,dt.date(2026,10,12),dt.date(2026,10,18)):.0f}")
print(f"  DOW cases : {' '.join(f'{x:.4f}' for x in MC)}")
print(f"  DOW deaths: {' '.join(f'{x:.4f}' for x in MD)}")
print("\n=== Block DOW exposures for this round's horizons ===")
H=[dt.date(2026,11,1),dt.date(2026,11,8),dt.date(2026,11,15),dt.date(2026,11,22)]
prev=A
for i,h in enumerate(H):
    lo=prev+dt.timedelta(days=1)
    print(f"  +{i+1} {lo}..{h} n={(h-lo).days+1} expC={expo(MC,lo,h):.4f} expD={expo(MD,lo,h):.4f}")
    prev=h
