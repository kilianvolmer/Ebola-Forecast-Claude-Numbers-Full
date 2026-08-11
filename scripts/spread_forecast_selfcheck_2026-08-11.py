#!/usr/bin/env python3
"""Independent self-check of forecasts/spread/2026-08-11_full.csv.

Re-reads the emitted CSV from disk (it does NOT import the model) and verifies
every constraint in the task spec:
  * header matches exactly
  * probabilities parse, lie in [0,1], are given to 2 dp
  * cumulative -> non-decreasing across +1..+4 for every neighbour x event
  * local_transmission <= imported_case at every neighbour x horizon
  * ANY_NEIGHBOUR satisfies max_i p_i <= ANY <= sum_i p_i per event x horizon
  * 8 rows per neighbour + 8 ANY_NEIGHBOUR rows = 80
  * neighbour set is exactly the nine specified; no source country appears
  * anchor/forecast/horizon dates and days_from_anchor are internally consistent
  * horizon dates are Sundays on/after forecast_date
"""
import csv
import datetime as dt
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(REPO, "forecasts", "spread", "2026-08-11_full.csv")

HDR = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
       "neighbour_country", "event", "horizon", "horizon_date", "probability"]
NEIGHBOURS = {"Republic of the Congo", "Central African Republic", "South Sudan",
              "Rwanda", "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"}
EVENTS = ("imported_case", "local_transmission")
HORIZONS = ("+1", "+2", "+3", "+4")
FORECAST_DATE = dt.date(2026, 8, 11)
ANCHOR = dt.date(2026, 8, 8)
SOURCES = "DRC;Uganda"

fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


with open(CSV_PATH) as fh:
    rdr = csv.reader(fh)
    header = next(rdr)
    rows = [r for r in rdr]

check(header == HDR, f"header mismatch: {header}")
check(len(rows) == 80, f"row count {len(rows)} != 80")

p = {}
per_country = {}
for r in rows:
    fd, ad, dfa, src, country, ev, hz, hd, prob = r
    per_country[country] = per_country.get(country, 0) + 1
    check(fd == FORECAST_DATE.isoformat(), f"bad forecast_date {fd}")
    check(ad == ANCHOR.isoformat(), f"bad anchor_date {ad}")
    check(src == SOURCES, f"bad source_countries {src}")
    check(ev in EVENTS, f"bad event {ev}")
    check(hz in HORIZONS, f"bad horizon {hz}")
    check(country in NEIGHBOURS or country == "ANY_NEIGHBOUR",
          f"unexpected neighbour_country {country}")
    check(country not in ("DRC", "Uganda"),
          f"source country {country} appears as a neighbour row")
    hdate = dt.date.fromisoformat(hd)
    check(hdate.weekday() == 6, f"horizon_date {hd} is not a Sunday")
    check(hdate >= FORECAST_DATE, f"horizon_date {hd} precedes forecast_date")
    check(int(dfa) == (hdate - ANCHOR).days,
          f"days_from_anchor {dfa} != {(hdate - ANCHOR).days} for {hd}")
    check(len(prob.split(".")[-1]) == 2, f"probability {prob} not 2 dp")
    v = float(prob)
    check(0.0 <= v <= 1.0, f"probability {v} out of [0,1]")
    p[(country, ev, hz)] = v

check(set(per_country) == NEIGHBOURS | {"ANY_NEIGHBOUR"},
      f"country set mismatch: {sorted(per_country)}")
for c, n in per_country.items():
    check(n == 8, f"{c} has {n} rows, expected 8")

for c in NEIGHBOURS | {"ANY_NEIGHBOUR"}:
    for ev in EVENTS:
        vals = [p[(c, ev, h)] for h in HORIZONS]
        check(all(vals[i] >= vals[i - 1] for i in range(1, 4)),
              f"{c} {ev} not non-decreasing: {vals}")
    for h in HORIZONS:
        check(p[(c, "local_transmission", h)] <= p[(c, "imported_case", h)],
              f"{c} {h}: local > imported")

for ev in EVENTS:
    for h in HORIZONS:
        col = [p[(c, ev, h)] for c in NEIGHBOURS]
        a = p[("ANY_NEIGHBOUR", ev, h)]
        check(max(col) - 1e-9 <= a <= sum(col) + 1e-9,
              f"ANY {ev} {h}: {a} outside [{max(col):.2f}, {sum(col):.2f}]")

print(f"checked {len(rows)} rows in {CSV_PATH}")
if fails:
    for f in fails:
        print("  FAIL:", f)
    sys.exit(1)
print("  ALL CHECKS PASS")
