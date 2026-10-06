#!/usr/bin/env python3
"""Second diagnostic pass: rolling 7-day totals, EWMA level, week-over-week
ratios, and level-estimator spread. forecast_date 2026-10-06."""
import csv, math, os
from datetime import date, timedelta
REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
SERIES = os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")
CUTOFF = date(2026, 10, 6)
def d(s):
    y,m,dd = s.split("-"); return date(int(y),int(m),int(dd))
cases, deaths = {}, {}
for r in csv.DictReader(open(SERIES)):
    if r["nom"].strip()!="DRC": continue
    t=d(r["date"])
    if t>CUTOFF: continue
    if r["national_cumulative_confirmed_cases"].strip(): cases[t]=int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"].strip(): deaths[t]=int(r["national_cumulative_confirmed_deaths"])
A = max(set(cases)|set(deaths))

print("ROLLING 7-DAY TOTALS (cases / deaths) and week-over-week ratio")
print(f"{'ending':>12} {'c7':>5} {'d7':>5} {'d/c':>6} {'c7/c7prev':>10} {'d7/d7prev':>10}")
for k in range(27, -1, -1):
    t = A - timedelta(days=k); p = t - timedelta(days=7); pp = t - timedelta(days=14)
    if t in cases and p in cases and t in deaths and p in deaths:
        c7 = cases[t]-cases[p]; d7 = deaths[t]-deaths[p]
        if pp in cases and pp in deaths:
            c7p = cases[p]-cases[pp]; d7p = deaths[p]-deaths[pp]
            print(f"{str(t):>12} {c7:>5} {d7:>5} {d7/c7:>6.3f} {c7/c7p:>10.3f} {d7/d7p:>10.3f}")
        else:
            print(f"{str(t):>12} {c7:>5} {d7:>5} {d7/c7:>6.3f}")

print()
print("EWMA LEVEL ESTIMATES AT ANCHOR (daily rate, gap-aware)")
ts = sorted(cases)
daily = []   # (date, cases/day, deaths/day)
for i in range(1, len(ts)):
    p, t = ts[i-1], ts[i]; span=(t-p).days
    dc=(cases[t]-cases[p])/span
    dd=((deaths[t]-deaths[p])/span) if (t in deaths and p in deaths) else None
    for j in range(span):
        daily.append((p+timedelta(days=j+1), dc, dd))
for hl in (4, 5, 7, 10, 14):
    lam = math.log(2)/hl
    wsum=cs=ds=0.0
    for t, dc, dd in daily:
        age=(A-t).days
        if age<0 or age>60: continue
        w=math.exp(-lam*age)
        wsum+=w; cs+=w*dc; ds+=w*(dd if dd is not None else 0)
    print(f"  half-life {hl:>2}d: cases {cs/wsum:6.2f}/d  deaths {ds/wsum:6.2f}/d  ratio {ds/cs:.3f}")

print()
print("SIMPLE TRAILING-MEAN LEVEL ESTIMATORS, RE-CENTRED TO ANCHOR")
print("  (window mean centred at W/2 days before anchor, carried forward at r)")
for r_ in (-0.010, -0.005, -0.0036, 0.0, +0.005):
    out=[]
    for W in (7,10,14,21):
        p=A-timedelta(days=W)
        m=(cases[A]-cases[p])/W
        out.append(f"W{W}:{m*math.exp(r_*W/2):5.1f}")
    print(f"  r={r_:+.4f}/d -> " + "  ".join(out))

print()
print("LAST 14 DAILY CASE INCREMENTS and their log-sd about a 7d local mean")
vals=[]
for i in range(len(ts)-14, len(ts)):
    p,t=ts[i-1],ts[i]; vals.append((t,cases[t]-cases[p]))
print("  ", [(str(t)[5:], v) for t,v in vals])
m=sum(v for _,v in vals)/14
ls=math.sqrt(sum((math.log(v/m))**2 for _,v in vals)/13)
print(f"   mean {m:.1f}/d, log-sd of daily increments {ls:.4f} "
      f"(Poisson-only would be {1/math.sqrt(m):.4f})")
# implied NB k from overdispersion of daily counts
var = sum((v-m)**2 for _,v in vals)/13
k = m*m/max(1e-9,(var-m))
print(f"   daily var {var:.1f}, mean {m:.1f} -> implied NB k = {k:.1f}")
vals=[]
for i in range(len(ts)-14, len(ts)):
    p,t=ts[i-1],ts[i]
    if p in deaths and t in deaths: vals.append((t,deaths[t]-deaths[p]))
m=sum(v for _,v in vals)/len(vals); var=sum((v-m)**2 for _,v in vals)/(len(vals)-1)
print(f"   deaths: mean {m:.1f}/d var {var:.1f} -> implied NB k = {m*m/max(1e-9,(var-m)):.1f}")
