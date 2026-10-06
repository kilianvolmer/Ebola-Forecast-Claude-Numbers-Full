#!/usr/bin/env python3
"""Score this task's own previous rounds against what the DRC series has since
reported.  forecast_date 2026-10-06."""
import csv, math, os
from datetime import date, timedelta
REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
def d(s):
    y,m,dd = s.split("-"); return date(int(y),int(m),int(dd))
cases, deaths = {}, {}
for r in csv.DictReader(open(os.path.join(REPO,"data/processed/DRC_numerical_data_daily.csv"))):
    if r["nom"].strip()!="DRC": continue
    t=d(r["date"])
    if r["national_cumulative_confirmed_cases"].strip(): cases[t]=int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"].strip(): deaths[t]=int(r["national_cumulative_confirmed_deaths"])
LAST = max(cases)
QN=["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
    "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QP=[5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]

def rat(obs, med):
    return "n/a" if med <= 0 else f"{obs/med:.3f}"


def pct(row, val, scale=1.0):
    """Approximate percentile of `val` within the row's quantile ladder.
    Older rounds shipped a reduced ladder (lo90/lo50/median/hi50/hi90)."""
    names=[n for n in QN if n in row]
    ps=[QP[QN.index(n)] for n in names]
    xs=[float(row[n])*scale for n in names]
    if val<=xs[0]: return f"<{ps[0]}"
    if val>=xs[-1]: return f">{ps[-1]}"
    for i in range(len(xs)-1):
        if xs[i]<=val<=xs[i+1]:
            f=(val-xs[i])/max(1e-9,(xs[i+1]-xs[i]))
            return f"{ps[i]+f*(ps[i+1]-ps[i]):.0f}"
    return "?"

for rd in ("2026-09-15","2026-09-22","2026-09-29"):
    f=os.path.join(REPO,f"forecasts/numbers/{rd}_full.csv")
    if not os.path.exists(f): continue
    rows=list(csv.DictReader(open(f)))
    a=d(rows[0]["anchor_date"])
    print(f"\n=== round {rd}  anchor {a}: cases {cases[a]}, deaths {deaths[a]} ===")
    for r in rows:
        if r["type"]!="new" or r["country"].strip()!="DRC": continue
        h=d(r["horizon_date"]); m=r["metric"]; sr=cases if m=="cases" else deaths
        prev = a if r["horizon"]=="+1" else h-timedelta(days=7)
        nday=(h-prev).days
        if h in sr:
            obs=sr[h]-sr[prev]
            print(f"  {m:>6} {r['horizon']} {h} ({nday}d): obs {obs:>4}  median {r['median']:>4}  "
                  f"ratio {rat(obs, r[chr(39)+chr(39)]) if False else rat(obs, float(r['median']))}  pctile {pct(r,obs)}")
        elif prev in sr and LAST>prev:
            got=(LAST-prev).days
            obs=sr[LAST]-sr[prev]; sc=got/nday
            print(f"  {m:>6} {r['horizon']} {h} ({nday}d): PARTIAL {got}d obs {obs:>4}  "
                  f"pro-rated median {float(r['median'])*sc:>6.1f}  ratio {obs/max(1e-9,float(r['median'])*sc):.3f}  "
                  f"pctile(pro-rated) {pct(r,obs,1/sc) if False else pct(r,obs/sc)}")
