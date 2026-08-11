#!/usr/bin/env python3
"""
Independent self-check of forecasts/numbers/2026-08-11_full.csv.

Reads ONLY the emitted CSV plus the in-repo data files -- it does not import the
generator -- so it re-derives the anchors from data/processed/ and re-verifies
every constraint in the task spec.

Run:  python3 scripts/numbers_forecast_selfcheck_2026-08-11.py
"""

import csv
import os
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSVP = os.path.join(ROOT, "forecasts", "numbers", "2026-08-11_full.csv")
DRC_CSV = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
UG_CASES = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_cases.csv")
UG_VALS = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_numerical_values.csv")

HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,"
          "horizon,horizon_date,median,lo50,hi50,lo90,hi90")
fails = []


def check(cond, msg):
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond:
        fails.append(msg)


# --- re-derive the anchors straight from the repository -----------------------
drc = []
for r in csv.DictReader(open(DRC_CSV)):
    c, d_ = (r["national_cumulative_confirmed_cases"].strip(),
             r["national_cumulative_confirmed_deaths"].strip())
    if not c or not d_:
        continue
    y, m, dd = r["date"].split("-")
    dt = date(int(y), int(m), int(dd))
    if int(d_) > int(c):          # internal-consistency screen kills the 08-06 mis-parse
        continue
    drc.append((dt, int(c), int(d_)))
drc.sort()
A_DATE, A_C, A_D = drc[-1]
ug = list(csv.DictReader(open(UG_CASES)))
snap = list(csv.DictReader(open(UG_VALS)))
UA_DATE = date(*(int(x) for x in ug[-1]["date"].split("-")))
UA_C, UA_D = int(ug[-1]["cumulative_confirmed_cases"]), int(snap[-1]["cumulative_deaths"])

print("re-derived anchors from data/processed/:")
print(f"   DRC    {A_DATE}  {A_C} cases / {A_D} deaths")
print(f"   Uganda {UA_DATE}  {UA_C} cases / {UA_D} deaths")

raw = open(CSVP).read().splitlines()
print("\nchecks:")
check(raw[0] == HEADER, "header matches the required schema exactly")

rows = list(csv.DictReader(open(CSVP)))
check(len(rows) == 32, f"32 rows total (got {len(rows)})")
for c in ("DRC", "Uganda"):
    check(sum(1 for r in rows if r["country"] == c) == 16, f"16 rows for {c}")
check({r["metric"] for r in rows} == {"cases", "deaths"}, "metric in {cases, deaths}")
check({r["type"] for r in rows} == {"new", "cumulative"}, "type in {new, cumulative}")
check({r["horizon"] for r in rows} == {"+1", "+2", "+3", "+4"}, "horizon in {+1..+4}")
check({r["forecast_date"] for r in rows} == {"2026-08-11"}, "forecast_date = 2026-08-11")

HD = ["2026-08-16", "2026-08-23", "2026-08-30", "2026-09-06"]
check(all(date(*(int(x) for x in h.split("-"))).strftime("%A") == "Sunday" for h in HD),
      "all four horizon dates are Sundays")
check(all(h >= "2026-08-11" for h in HD), "all horizon dates on/after forecast_date")
check(sorted({r["horizon_date"] for r in rows}) == HD, "horizon dates are the next four Sundays")

anch = {"DRC": (str(A_DATE), A_C, A_D), "Uganda": (str(UA_DATE), UA_C, UA_D)}
for c, (ad, _, _) in anch.items():
    check(all(r["anchor_date"] == ad for r in rows if r["country"] == c),
          f"{c} anchor_date = {ad} (matches the newest in-repo record)")
for r in rows:
    ad = date(*(int(x) for x in r["anchor_date"].split("-")))
    hd = date(*(int(x) for x in r["horizon_date"].split("-")))
    if int(r["days_from_anchor"]) != (hd - ad).days:
        fails.append("days_from_anchor mismatch " + str(r))
check(not any("days_from_anchor" in f for f in fails), "days_from_anchor = horizon_date - anchor_date")

ordering = allnn = True
for r in rows:
    v = [int(r[k]) for k in ("median", "lo50", "hi50", "lo90", "hi90")]
    if not (v[3] <= v[1] <= v[0] <= v[2] <= v[4]):
        ordering = False
    if min(v) < 0:
        allnn = False
check(ordering, "lo90 <= lo50 <= median <= hi50 <= hi90 on every row")
check(allnn, "all values are non-negative integers")

idx = {(r["country"], r["metric"], r["type"], r["horizon"]): r for r in rows}
check(len(idx) == 32, "one row per country x metric x type x horizon")

for c in ("DRC", "Uganda"):
    for i, m in enumerate(("cases", "deaths")):
        run = anch[c][1 + i]
        for k in range(1, 5):
            n = idx[(c, m, "new", f"+{k}")]
            cu = idx[(c, m, "cumulative", f"+{k}")]
            run += int(n["median"])
            check(int(cu["median"]) == run,
                  f"{c} {m}: cumulative median at +{k} = anchor + sum of new medians ({run})")
            check(min(int(cu[q]) for q in ("median", "lo50", "hi50", "lo90", "hi90")) >= anch[c][1 + i],
                  f"{c} {m}: every cumulative bound at +{k} >= anchor")
        for t in ("new", "cumulative"):
            w50 = [int(idx[(c, m, t, f'+{k}')]["hi50"]) - int(idx[(c, m, t, f'+{k}')]["lo50"])
                   for k in range(1, 5)]
            w90 = [int(idx[(c, m, t, f'+{k}')]["hi90"]) - int(idx[(c, m, t, f'+{k}')]["lo90"])
                   for k in range(1, 5)]
            check(all(b >= a for a, b in zip(w50, w50[1:])), f"{c} {m} {t}: 50% width non-decreasing {w50}")
            check(all(b >= a for a, b in zip(w90, w90[1:])), f"{c} {m} {t}: 90% width non-decreasing {w90}")

print("\nimplied CFR on the median path (data-supported band: incremental 0.44-0.58 over the last "
      "6 de-spiked weeks; naive cumulative 0.455 at the anchor):")
for k in range(1, 5):
    cc = int(idx[("DRC", "cases", "cumulative", f"+{k}")]["median"])
    cd = int(idx[("DRC", "deaths", "cumulative", f"+{k}")]["median"])
    nc = int(idx[("DRC", "cases", "new", f"+{k}")]["median"])
    nd = int(idx[("DRC", "deaths", "new", f"+{k}")]["median"])
    print(f"   +{k}  cumulative {cd/cc:.4f}   incremental {nd/nc:.4f}")
    check(0.44 <= cd / cc <= 0.52, f"+{k} cumulative CFR in [0.44, 0.52]")
    check(0.42 <= nd / nc <= 0.60, f"+{k} incremental CFR in [0.42, 0.60]")

for k in range(1, 5):
    for c, m in (("Uganda", "cases"), ("Uganda", "deaths")):
        check(int(idx[(c, m, "new", f"+{k}")]["hi90"]) >= 1,
              f"{c} {m} new +{k}: a zero median does not collapse hi90 to 0")

print("\n" + ("ALL CHECKS PASS" if not fails else f"{len(fails)} FAILURES"))
sys.exit(1 if fails else 0)
