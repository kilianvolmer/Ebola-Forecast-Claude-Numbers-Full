"""Backtest of level estimators and forward drift for the 2026-10-27 DRC BDBV round.

Purpose: choose (a) the weights on the level estimators at the anchor, (b) the forward
weekly drift, (c) the residual log-sd by horizon, and (d) how fast a one-week deaths
step mean-reverts. All from the in-repo series only.
Run: python3 -I reasoning/code/all_forecast_backtest_2026-10-27.py
"""
import csv, math, datetime as dt, statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CUTOFF = dt.date(2026, 10, 27)
rows = []
with open(ROOT / "data/processed/DRC_numerical_data_daily.csv") as f:
    for r in csv.DictReader(f):
        d = dt.date.fromisoformat(r["date"])
        if d > CUTOFF: continue
        def g(k):
            v = r.get(k, "")
            return int(v) if v not in ("", None) else None
        rows.append((d, g("national_cumulative_confirmed_cases"), g("national_cumulative_confirmed_deaths")))
rows.sort()

def daily(idx):
    pts = [(d, v[idx]) for d, *v in [(r[0], r[1], r[2]) for r in rows] if v[idx] is not None]
    out = {}
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        n = (d1 - d0).days
        for j in range(1, n+1):
            out[d0 + dt.timedelta(days=j)] = (v1 - v0) / n
    return out
DC = daily(0); DD = daily(1)
A = max(d for d in DC)
FIRST = min(DC)

# DOW multipliers from the last 70 days ending at the anchor
def dow_mult(dmap, end, win=70):
    tot=[0.0]*7; cnt=[0]*7
    for d,v in dmap.items():
        if end - dt.timedelta(days=win-1) <= d <= end:
            tot[d.weekday()] += v; cnt[d.weekday()] += 1
    m=[tot[i]/cnt[i] for i in range(7)]; gm=sum(m)/7
    return [x/gm for x in m]
MC = dow_mult(DC, A); MD = dow_mult(DD, A)

def block(dmap, lo, hi):
    """sum of increments over [lo,hi] inclusive; None if any day missing"""
    s=0.0
    d=lo
    while d<=hi:
        if d not in dmap: return None
        s+=dmap[d]; d+=dt.timedelta(days=1)
    return s

def dow_exposure(mult, lo, hi):
    s=0.0; d=lo
    while d<=hi:
        s+=mult[d.weekday()]; d+=dt.timedelta(days=1)
    return s

def lvl_estimators(dmap, mult, t0):
    """weekly-equivalent level estimators measured at origin t0 (inclusive)."""
    out={}
    for w in (7,14,21,28):
        b = block(dmap, t0-dt.timedelta(days=w-1), t0)
        if b is None: out[f"m{w}"]=None; continue
        ex = dow_exposure(mult, t0-dt.timedelta(days=w-1), t0)
        out[f"m{w}"] = b*7/ex
    # log-linear 21d fitted level
    xs=[];ys=[]
    for j in range(21):
        d=t0-dt.timedelta(days=j)
        if d in dmap and dmap[d]>0:
            xs.append(-j); ys.append(math.log(dmap[d]/mult[d.weekday()]))
    if len(xs)>=10:
        n=len(xs);mx=sum(xs)/n;my=sum(ys)/n
        sxx=sum((x-mx)**2 for x in xs);sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
        b=sxy/sxx;a=my-b*mx
        out["fit21"]=math.exp(a)*7; out["slope21"]=b
    else:
        out["fit21"]=None; out["slope21"]=None
    return out

# ---------------------------------------------------------------- backtest
print("=== Backtest: weekly-equivalent realised level over the next k weeks vs estimators at origin ===")
origins=[]
d = FIRST + dt.timedelta(days=34)
while d <= A - dt.timedelta(days=28):
    origins.append(d); d += dt.timedelta(days=1)
print(f"{len(origins)} origins {origins[0]} .. {origins[-1]}")

def realised_weekly(dmap, mult, t0, k):
    lo=t0+dt.timedelta(days=7*(k-1)+1); hi=t0+dt.timedelta(days=7*k)
    b=block(dmap,lo,hi)
    if b is None: return None
    return b*7/dow_exposure(mult,lo,hi)

for name,dmap,mult in (("cases",DC,MC),("deaths",DD,MD)):
    print(f"\n--- {name} ---")
    # how good is each single estimator at k=1..4 (log error of est vs realised)
    for est in ("m7","m14","m21","m28","fit21"):
        line=[]
        for k in (1,2,3,4):
            errs=[]
            for t0 in origins:
                e=lvl_estimators(dmap,mult,t0).get(est)
                r=realised_weekly(dmap,mult,t0,k)
                if e and r and e>0 and r>0: errs.append(math.log(e/r))
            line.append(f"k={k}: bias={st.mean(errs):+.4f} sd={st.pstdev(errs):.4f} n={len(errs)}")
        print(f"  {est:6s}  " + "   ".join(line))
    # blended estimator grid: w*m7 + (1-w)*m14
    print("  blend w*m7+(1-w)*m14, bias and RMSE in log at k=1:")
    for w in (0.0,0.2,0.3,0.4,0.5,0.6,0.8,1.0):
        errs=[]
        for t0 in origins:
            E=lvl_estimators(dmap,mult,t0)
            if not (E["m7"] and E["m14"]): continue
            e=w*E["m7"]+(1-w)*E["m14"]
            r=realised_weekly(dmap,mult,t0,1)
            if r: errs.append(math.log(e/r))
        print(f"    w={w:.1f}: bias={st.mean(errs):+.4f} rmse={math.sqrt(sum(x*x for x in errs)/len(errs)):.4f}")

# ---- forward drift: realised weekly ratio vs the level, by horizon --------
print("\n=== Forward drift: ln(realised_k / blend-level at origin) per week, two origin sets ===")
POSTTROUGH = dt.date(2026,9,27)
for name,dmap,mult,wbest in (("cases",DC,MC,0.4),("deaths",DD,MD,0.4)):
    for label,sel in (("ALL",lambda t: True),("POST-09-27",lambda t: t>=POSTTROUGH)):
        line=[]
        for k in (1,2,3,4):
            errs=[]
            for t0 in origins:
                if not sel(t0): continue
                E=lvl_estimators(dmap,mult,t0)
                if not (E["m7"] and E["m14"]): continue
                e=wbest*E["m7"]+(1-wbest)*E["m14"]
                r=realised_weekly(dmap,mult,t0,k)
                if r and e>0 and r>0: errs.append(math.log(r/e))
            if errs:
                line.append(f"k={k}: drift={st.mean(errs)/k:+.4f}/wk tot={st.mean(errs):+.4f} sd={st.pstdev(errs):.4f} n={len(errs)}")
        print(f"  {name:6s} {label:11s}  " + "  ".join(line))

# ---- deaths one-week step: does it revert? -------------------------------
print("\n=== Deaths step reversion: regress ln(D_{t+1wk}/C-level) on ln(D_t/C-level) ===")
# weekly Sunday series
def week_series(dmap):
    out={}
    d=FIRST+dt.timedelta(days=(6-FIRST.weekday())%7)
    while d<=A:
        b=block(dmap,d-dt.timedelta(days=6),d)
        if b is not None: out[d]=b
        d+=dt.timedelta(days=7)
    return out
WC=week_series(DC); WD=week_series(DD)
ks=sorted(set(WC)&set(WD))
print("  w/e        cases  deaths   D/C")
for k in ks: print(f"  {k} {WC[k]:7.1f} {WD[k]:7.1f}  {WD[k]/WC[k]:.4f}")
ratios=[(k,WD[k]/WC[k]) for k in ks]
# AR(1) on log D/C, using weeks from 2026-08-02 on (post early-growth phase)
sub=[(k,r) for k,r in ratios if k>=dt.date(2026,8,2)]
xs=[math.log(r) for _,r in sub[:-1]]; ys=[math.log(r) for _,r in sub[1:]]
n=len(xs); mx=sum(xs)/n; my=sum(ys)/n
sxx=sum((x-mx)**2 for x in xs); sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
beta=sxy/sxx; alpha=my-beta*mx
resid=[y-(alpha+beta*x) for x,y in zip(xs,ys)]
print(f"  AR(1) on ln(D/C), n={n}: beta={beta:+.3f} (persistence), intercept={alpha:+.4f}, "
      f"implied long-run ln(D/C)={alpha/(1-beta):+.4f} -> D/C={math.exp(alpha/(1-beta)):.4f}, resid sd={st.pstdev(resid):.4f}")
# same for log deaths LEVEL
xs=[math.log(WD[k]) for k,_ in sub[:-1]]; ys=[math.log(WD[k]) for k,_ in sub[1:]]
n=len(xs); mx=sum(xs)/n; my=sum(ys)/n
sxx=sum((x-mx)**2 for x in xs); sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
b2=sxy/sxx; a2=my-b2*mx
print(f"  AR(1) on ln(weekly deaths): beta={b2:+.3f}, implied long-run level={math.exp(a2/(1-b2)):.1f}")

# ---- D/C over trailing windows at the anchor ----------------------------
print("\n=== D/C at the anchor over trailing windows (DOW-adjusted weekly-equivalents) ===")
for w in (7,14,21,28,35):
    lo=A-dt.timedelta(days=w-1)
    c=block(DC,lo,A)*7/dow_exposure(MC,lo,A)
    d_=block(DD,lo,A)*7/dow_exposure(MD,lo,A)
    print(f"  {w:2d}d: cases {c:7.1f}  deaths {d_:6.1f}  D/C {d_/c:.4f}")
# cohort week Mon 10-19 .. Sat 10-24 scaled
lo=dt.date(2026,10,19)
c=block(DC,lo,A)*7/dow_exposure(MC,lo,A); d_=block(DD,lo,A)*7/dow_exposure(MD,lo,A)
print(f"  Mon 10-19..Sat 10-24 scaled to a week: cases {c:7.1f}  deaths {d_:6.1f}  D/C {d_/c:.4f}")
# excluding the shifted Sunday 10-18
print(f"  (raw 10-18: cases {DC[dt.date(2026,10,18)]:.0f} deaths {DD[dt.date(2026,10,18)]:.0f}; "
      f"raw 10-17: cases {DC[dt.date(2026,10,17)]:.0f} deaths {DD[dt.date(2026,10,17)]:.0f})")

# ---- score the 2026-10-20 prior on the observed part of its +1 block -----
print("\n=== Scoring the 2026-10-20 prior at +1 (block 2026-10-19..2026-10-25, 6 of 7 days observed) ===")
obs_c=block(DC,dt.date(2026,10,19),A); obs_d=block(DD,dt.date(2026,10,19),A)
exc=dow_exposure(MC,dt.date(2026,10,19),A); exd=dow_exposure(MD,dt.date(2026,10,19),A)
print(f"  observed 6d: cases {obs_c:.0f} (DOW exposure {exc:.4f}) -> implied full week {obs_c*7/exc:.1f}")
print(f"  observed 6d: deaths {obs_d:.0f} (DOW exposure {exd:.4f}) -> implied full week {obs_d*7/exd:.1f}")
for metric,med,sd,impl in (("cases",485,0.213,obs_c*7/exc),("deaths",224,0.225,obs_d*7/exd)):
    le=math.log(med/impl)
    print(f"  {metric}: published median {med}, implied realised {impl:.1f}, log error {le:+.4f}, "
          f"{le/sd:+.2f} sigma (published +1 log-sd {sd})")
# also cumulative at 10-24 vs the prior's implied path
print(f"  prior +1 cumulative median cases 10037 / deaths 4826 at 10-25; "
      f"observed at 10-24: 9964 / 4841")
