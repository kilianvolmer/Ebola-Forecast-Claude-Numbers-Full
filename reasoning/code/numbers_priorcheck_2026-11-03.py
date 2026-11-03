#!/usr/bin/env python3.13
"""Score every prior round of this task against what the series NOW reports.

A horizon is scored when the series covers it.  The +1 bridging interval of a round whose
horizon date is not yet covered is PRO-RATED to the days that are covered, so the most recent
round still contributes evidence.
"""
import csv, datetime as dt, json, math
from pathlib import Path
import numpy as np
REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
LAST = dt.date(2026, 10, 31)
cases, deaths = {}, {}
with (REPO/"data/processed/DRC_numerical_data_daily.csv").open() as fh:
    for r in csv.DictReader(fh):
        if r["nom"] != "DRC": continue
        d = dt.date.fromisoformat(r["date"])
        if r["national_cumulative_confirmed_cases"].strip(): cases[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip(): deaths[d] = int(r["national_cumulative_confirmed_deaths"])
QN = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QL = [.05,.10,.15,.20,.25,.30,.35,.40,.45,.50,.55,.60,.65,.70,.75,.80,.85,.90,.95]

def val(series, d):
    ds = [x for x in series if x <= d]
    return series[max(ds)] if ds else None

recs = []
for f in sorted((REPO/"forecasts/numbers").glob("*_full.csv")):
    if f.name.startswith("2026-11-03"): continue
    rows = list(csv.DictReader(f.open()))
    # rounds before 2026-09-29 published only {median, lo50, hi50, lo90, hi90}; the 19-quantile
    # schema came in with 2026-09-29.  Score whichever levels a round actually published.
    if "lo80" in rows[0]:
        qn, ql = QN, QL
    else:
        qn, ql = ["lo90", "lo50", "median", "hi50", "hi90"], [.05, .25, .50, .75, .95]
    i50, i90lo, i90hi, imed = ql.index(.25), 0, len(ql) - 1, ql.index(.50)
    drc = [r for r in rows if r["country"] == "DRC"]
    hs = sorted({dt.date.fromisoformat(r["horizon_date"]) for r in drc})
    anchor = dt.date.fromisoformat(drc[0]["anchor_date"])
    for r in rows:
        # rounds up to 2026-09-22 also published Uganda rows; this task is DRC only, and the
        # series loaded here is the DRC one, so score DRC rows and nothing else.
        if r["country"] != "DRC":
            continue
        series = cases if r["metric"] == "cases" else deaths
        hd = dt.date.fromisoformat(r["horizon_date"])
        h = int(r["horizon"][1:])
        base_date = anchor if h == 1 else hs[h-2]
        q = np.array([float(r[k]) for k in qn])
        anch = val(series, anchor)
        if hd <= LAST:                                  # fully observed
            hv, bv = val(series, hd), val(series, base_date)
            obs = hv if r["type"] == "cumulative" else hv - bv
            frac = 1.0
        elif h == 1 and base_date < LAST:               # partly observed: pro-rate
            obs_days = (LAST - base_date).days
            tot = int(r["days_from_anchor"])
            if obs_days <= 0 or obs_days >= tot: continue
            frac = obs_days / tot
            obs = (val(series, LAST) - val(series, base_date)) if r["type"] == "new" else val(series, LAST)
            q = q * frac if r["type"] == "new" else anch + (q - anch) * frac
        else:
            continue
        med = float(q[imed])
        recs.append({"round": f.name[:10], "metric": r["metric"], "type": r["type"],
                     "h": h, "frac": frac, "obs": float(obs), "median": med,
                     "ratio": obs/med if med else None,
                     "log_bias": math.log(max(med,.5)/max(obs,.5)),
                     "in50": float(q[i50]) <= obs <= float(q[len(ql)-1-i50]),
                     "in90": float(q[i90lo]) <= obs <= float(q[i90hi]),
                     "n_levels": len(ql)})

print("=== per-round, `new`, median vs observed (obs/median) ===")
rounds = sorted({x["round"] for x in recs})
print(f"{'round':<12}" + "".join(f"{'c+'+str(h):>8}" for h in (1,2,3,4))
      + "   " + "".join(f"{'d+'+str(h):>8}" for h in (1,2,3,4)))
for rd in rounds:
    line = f"{rd:<12}"
    for metric in ("cases","deaths"):
        for h in (1,2,3,4):
            m = [x for x in recs if x["round"]==rd and x["metric"]==metric and x["type"]=="new" and x["h"]==h]
            line += f"{m[0]['ratio']:>8.3f}" if m else f"{'-':>8}"
        line += "   "
    print(line)

def summ(sel, label):
    r = [x for x in recs if sel(x) and x["ratio"] is not None]
    if not r: return
    print(f"  {label:<30} n={len(r):>3}  mean obs/median {np.mean([x['ratio'] for x in r]):.4f}"
          f"  bias {np.mean([x['log_bias'] for x in r]):+.4f}"
          f"  cov50 {np.mean([x['in50'] for x in r]):.2f}  cov90 {np.mean([x['in90'] for x in r]):.2f}")

print("\n=== pooled over all prior rounds ===")
for metric in ("cases","deaths"):
    for typ in ("new","cumulative"):
        summ(lambda x, m=metric, t=typ: x["metric"]==m and x["type"]==t, f"{metric}/{typ}")
print("  -- `new` by horizon --")
for h in (1,2,3,4):
    summ(lambda x, h=h: x["type"]=="new" and x["h"]==h, f"all metrics, +{h}")
print("  -- `new`, last 6 rounds only --")
recent = rounds[-6:]
for metric in ("cases","deaths"):
    summ(lambda x, m=metric: x["metric"]==m and x["type"]=="new" and x["round"] in recent,
         f"{metric}/new, rounds {recent[0]}+")

print("\n=== the 2026-10-27 round in detail (its +1 is pro-rated to the 7 of 8 days observed) ===")
for x in [y for y in recs if y["round"]=="2026-10-27" and y["h"]==1]:
    print(f"  {x['metric']:>6}/{x['type']:<10} frac {x['frac']:.3f}  observed {x['obs']:.0f}"
          f"  median {x['median']:.1f}  obs/median {x['ratio']:.4f}"
          f"  in50 {x['in50']}  in90 {x['in90']}")
json.dump(recs, (REPO/"reasoning/code/numbers_priorcheck_2026-11-03.json").open("w"), indent=2, default=str)
print("\nwrote numbers_priorcheck_2026-11-03.json")
