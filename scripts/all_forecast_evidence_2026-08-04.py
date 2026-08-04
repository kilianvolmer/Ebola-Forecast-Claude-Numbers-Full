"""Evidence / diagnostics pass for the combined ("all") 2026-08-04 forecast.
Reads ONLY in-repo data. Prints the weekly de-spiked series, growth diagnostics,
CFR diagnostics and surveillance-intensity diagnostics used by the forecast."""
import csv, math, datetime as dt
from pathlib import Path

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
drc_p = REPO/"data/processed/DRC_numerical_data_daily.csv"
ug_p  = REPO/"data/processed/uganda/numerical_data_uganda_cases.csv"

rows=[]
with open(drc_p) as f:
    for r in csv.DictReader(f):
        d=dt.date.fromisoformat(r["date"])
        def g(k):
            v=r[k].strip()
            return int(v) if v else None
        rows.append((d,g("national_cumulative_confirmed_cases"),g("national_cumulative_confirmed_deaths"),
                     g("national_cumulative_recovered_cases"),g("national_suspected_cases_in_isolation"),
                     g("national_suspected_cases_under_investigation")))
rows.sort()
print("DRC rows:",len(rows),"first",rows[0][0],"last",rows[-1][0])

# linear interpolation of cumulative series onto every calendar day
def interp(idx):
    known={d:v for d,v,*_ in [(r[0],r[idx]) for r in rows] if v is not None}
    ds=sorted(known)
    out={}
    cur=ds[0]
    while cur<=ds[-1]:
        if cur in known: out[cur]=float(known[cur])
        else:
            prev=max(x for x in ds if x<cur); nxt=min(x for x in ds if x>cur)
            f=(cur-prev).days/(nxt-prev).days
            out[cur]=known[prev]+f*(known[nxt]-known[prev])
        cur+=dt.timedelta(days=1)
    return out
cases=interp(1); deaths=interp(2)
last=max(cases)
print("anchor",last,"cases",cases[last],"deaths",deaths[last])

# Sunday week-endings
def sundays(a,b):
    d=a
    while d.weekday()!=6: d+=dt.timedelta(days=1)
    out=[]
    while d<=b: out.append(d); d+=dt.timedelta(days=7)
    return out
we=sundays(min(cases)+dt.timedelta(days=6),last)
print("\nweek_ending | newC | newD | ratioC | ratioD | D/C")
prevC=prevD=None; series=[]
for w in we:
    p=w-dt.timedelta(days=7)
    if p<min(cases): continue
    nc=cases[w]-cases[p]; nd=deaths[w]-deaths[p]
    rc=nc/prevC if prevC else float('nan'); rd=nd/prevD if prevD else float('nan')
    print(f"{w} | {nc:8.1f} | {nd:7.1f} | {rc:5.3f} | {rd:5.3f} | {nd/nc:5.3f}")
    series.append((w,nc,nd)); prevC,prevD=nc,nd

# --- de-spike the 2026-07-22 batch -------------------------------------------
print("\ndaily new confirmed (obs-to-obs, spread over gap days), last 25 days:")
obs=[(r[0],r[1],r[2]) for r in rows if r[1] is not None]
for i in range(1,len(obs)):
    d0,c0,k0=obs[i-1]; d1,c1,k1=obs[i]
    if (last-d1).days<=25:
        n=(d1-d0).days
        print(f"  {d0}->{d1} ({n}d): +{c1-c0} cases (+{(c1-c0)/n:.1f}/d), +{k1-k0} deaths (+{(k1-k0)/n:.1f}/d)")

BATCH_C, BATCH_D = 294, 201   # excess of the 2026-07-22 sitrep batch (see reasoning)
print("\nde-spiked weekly series (07-22 batch excess removed from w/e 2026-07-26):")
ds=[]
for w,nc,nd in series:
    if w==dt.date(2026,7,26): nc-=BATCH_C; nd-=BATCH_D
    ds.append((w,nc,nd))
prevC=prevD=None
for w,nc,nd in ds[-8:]:
    rc=nc/prevC if prevC else float('nan'); rd=nd/prevD if prevD else float('nan')
    print(f"  {w}: cases {nc:7.1f} (x{rc:5.3f})  deaths {nd:6.1f} (x{rd:5.3f})  phi={nd/nc:5.3f}")
    prevC,prevD=nc,nd

C=[x[1] for x in ds]; D=[x[2] for x in ds]
print("\ngeometric weekly growth (cases):")
for n in (1,2,3,4,6):
    if len(C)>n: print(f"  {n}-week: {(C[-1]/C[-1-n])**(1/n):.4f}  (doubling {math.log(2)/ (math.log((C[-1]/C[-1-n])**(1/n))/7) if C[-1]!=C[-1-n] else float('inf'):.1f} d)")
print("geometric weekly growth (deaths):")
for n in (1,2,3,4):
    if len(D)>n: print(f"  {n}-week: {(D[-1]/D[-1-n])**(1/n):.4f}")

# log-linear fit to last 14 / 21 days of de-spiked daily new cases
def daily_despiked():
    out={}
    d=min(cases)+dt.timedelta(days=1)
    while d<=last:
        out[d]=cases[d]-cases[d-dt.timedelta(days=1)]
        d+=dt.timedelta(days=1)
    # spread the batch excess out of 07-22 (interpolated days around it keep their share)
    out[dt.date(2026,7,22)]-=BATCH_C
    return out
dd=daily_despiked()
def loglin(ndays):
    xs=[];ys=[]
    for i in range(ndays):
        d=last-dt.timedelta(days=i)
        v=dd[d]
        if v>0: xs.append(-i); ys.append(math.log(v))
    n=len(xs); mx=sum(xs)/n; my=sum(ys)/n
    b=sum((x-mx)*(y-my) for x,y in zip(xs,ys))/sum((x-mx)**2 for x in xs)
    a=my-b*mx
    return b, math.exp(a)
for nd_ in (14,21,28):
    r,lvl=loglin(nd_)
    print(f"log-linear last {nd_}d: r={r:+.4f}/day  weekly x{math.exp(7*r):.3f}  fitted level at anchor {lvl:.1f}/day")
print("trailing 7d mean (de-spiked):", sum(dd[last-dt.timedelta(days=i)] for i in range(7))/7)
print("trailing 14d mean (de-spiked):", sum(dd[last-dt.timedelta(days=i)] for i in range(14))/14)
print("trailing 3d mean:", sum(dd[last-dt.timedelta(days=i)] for i in range(3))/3)

# Rt proxy, Wallinga-Lipsitch with gamma GT mean 15.4 sd 9.3
def Rt(r):
    mu,sd=15.4,9.3; k=(mu/sd)**2; th=sd**2/mu
    return (1+r*th)**k
for lab,g in (("1-wk",C[-1]/C[-2]),("2-wk",(C[-1]/C[-3])**0.5),("3-wk",(C[-1]/C[-4])**(1/3)),("4-wk",(C[-1]/C[-5])**0.25)):
    r=math.log(g)/7; print(f"Rt proxy ({lab} growth x{g:.3f}): {Rt(r):.3f}")

# CFR diagnostics
c=cases[last]; k=deaths[last]; rec=[r[3] for r in rows if r[3] is not None][-1]
print(f"\nCFR: naive {k/c:.4f}; resolved D/(D+R) {k/(k+rec):.4f} (R={rec}); "
      f"lag5 {k/cases[last-dt.timedelta(days=5)]:.4f}; lag7 {k/cases[last-dt.timedelta(days=7)]:.4f}; "
      f"lag10 {k/cases[last-dt.timedelta(days=10)]:.4f}")
print("cases with no recorded outcome:", c-k-rec)
print("\nsuspected in isolation (last 20):", [(str(r[0]),r[4]) for r in rows[-20:]])
print("\nsuspects under investigation (last 12):", [(str(r[0]),r[5]) for r in rows[-12:] if r[5]])

# Uganda
ug=list(csv.DictReader(open(ug_p)))
lastug=ug[-1]
zeros=0
for r in reversed(ug):
    if int(r["new_confirmed_cases"])==0: zeros+=1
    else: break
lastcase=[r for r in ug if int(r["new_confirmed_cases"])>0][-1]
print(f"\nUganda: last row {lastug['date']} cum={lastug['cumulative_confirmed_cases']}; "
      f"{zeros} consecutive zero reporting-days; last new case {lastcase['date']} "
      f"(+{(dt.date(2026,8,4)-dt.date.fromisoformat(lastcase['date'])).days} d to forecast_date)")
