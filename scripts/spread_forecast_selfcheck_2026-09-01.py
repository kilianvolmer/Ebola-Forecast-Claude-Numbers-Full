#!/usr/bin/env python3
"""
Independent self-check of forecasts/spread/2026-09-01_full.csv.

Deliberately does NOT import the model.  Every expectation below is
re-derived from the task specification and from data/processed/, so a bug
shared with the model cannot pass unnoticed.
"""
import csv
import datetime as dt
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(REPO, "forecasts", "spread", "2026-09-01_full.csv")
DRC = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")

HDR = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
       "neighbour_country", "event", "horizon", "horizon_date", "probability"]
NEIGHBOURS = ["Republic of the Congo", "Central African Republic",
              "South Sudan", "Rwanda", "Burundi", "Tanzania", "Zambia",
              "Angola", "Kenya"]
EVENTS = ["imported_case", "local_transmission"]
FORECAST_DATE = dt.date(2026, 9, 1)
ANCHOR = dt.date(2026, 8, 30)
SOURCES = "DRC;Uganda"

fails, notes = [], []


def check(cond, msg):
    (notes if cond else fails).append(msg)


rows = list(csv.reader(open(CSV)))
head, body = rows[0], rows[1:]
check(head == HDR, f"header matches spec exactly ({head == HDR})")
check(len(body) == 80, f"row count is 80 (got {len(body)})")

# --- horizons re-derived from scratch: Sundays on/after forecast_date -------
exp_h, d = [], FORECAST_DATE
while len(exp_h) < 4:
    if d.weekday() == 6:
        exp_h.append(d)
    d += dt.timedelta(days=1)
check(exp_h == [dt.date(2026, 9, 6), dt.date(2026, 9, 13),
                dt.date(2026, 9, 20), dt.date(2026, 9, 27)],
      f"horizon dates are the next four Sundays: {[str(x) for x in exp_h]}")

# --- the anchor must be a real, latest in-repo DRC observation date ---------
drc_dates = [dt.date.fromisoformat(r["date"])
             for r in csv.DictReader(open(DRC)) if r.get("date")]
check(ANCHOR == max(drc_dates),
      f"anchor {ANCHOR} is the newest date in DRC_numerical_data_daily.csv "
      f"({max(drc_dates)})")
check(ANCHOR.weekday() == 6, f"anchor {ANCHOR} is a Sunday")
check(ANCHOR <= FORECAST_DATE, "anchor is on or before forecast_date")

# --- parse ------------------------------------------------------------------
P, seen = {}, {}
for r in body:
    fd, ad, dfa, src, country, ev, hz, hd, p = r
    seen[country] = seen.get(country, 0) + 1
    if fd != FORECAST_DATE.isoformat():
        fails.append(f"forecast_date {fd} wrong")
    if ad != ANCHOR.isoformat():
        fails.append(f"anchor_date {ad} wrong")
    if src != SOURCES:
        fails.append(f"source_countries {src!r} wrong")
    if ev not in EVENTS:
        fails.append(f"event {ev!r} unknown")
    k = int(hz[1:]) - 1
    if hd != exp_h[k].isoformat():
        fails.append(f"horizon_date {hd} != {exp_h[k]} for {hz}")
    if int(dfa) != (exp_h[k] - ANCHOR).days:
        fails.append(f"days_from_anchor {dfa} wrong for {hz}")
    if len(p.split(".")[-1]) != 2:
        fails.append(f"probability {p!r} not 2 dp")
    P[(country, ev, k)] = float(p)

# --- country set ------------------------------------------------------------
check(set(seen) == set(NEIGHBOURS) | {"ANY_NEIGHBOUR"},
      "country set is exactly the nine neighbours plus ANY_NEIGHBOUR")
check(all(v == 8 for v in seen.values()),
      f"every country has exactly 8 rows ({sorted(set(seen.values()))})")
for bad in ("DRC", "Uganda", "France", "Germany", "Sudan"):
    check(bad not in seen, f"{bad} does not appear as a neighbour_country")

# --- probability coherence --------------------------------------------------
for c in list(NEIGHBOURS) + ["ANY_NEIGHBOUR"]:
    for ev in EVENTS:
        v = [P[(c, ev, k)] for k in range(4)]
        check(all(0.0 <= x <= 1.0 for x in v), f"{c}/{ev} inside [0,1]")
        check(all(v[k] >= v[k - 1] for k in range(1, 4)),
              f"{c}/{ev} non-decreasing +1..+4  {v}")
        check(all(0.0 < x < 1.0 for x in v),
              f"{c}/{ev} strictly interior (no 0.00 or 1.00)")
    for k in range(4):
        check(P[(c, "local_transmission", k)] <= P[(c, "imported_case", k)],
              f"{c} local <= imported at +{k+1}")

# --- ANY_NEIGHBOUR bounds ---------------------------------------------------
# The aggregate is 1 - prod_i (1 - p_i) evaluated on the model's UNROUNDED
# probabilities, then clamped into [max_i, sum_i] of the published values.  It
# cannot be reproduced exactly from the published column, because eight or nine
# of the nine values sit on the 0.01 rare-event floor and the floor is an
# artefact of 2-dp rounding, not a probability.  So the hard test is the
# specification's own bound, plus a floor-free lower bound: applying
# independence to only those countries whose published value clears the floor
# can never exceed the true aggregate.
FLOOR = 0.01
for ev in EVENTS:
    for k in range(4):
        col = [P[(n, ev, k)] for n in NEIGHBOURS]
        a = P[("ANY_NEIGHBOUR", ev, k)]
        check(max(col) - 1e-9 <= a <= sum(col) + 1e-9,
              f"ANY {ev} +{k+1}: max {max(col):.2f} <= {a:.2f} <= sum "
              f"{sum(col):.2f}")
        lo = 1.0
        for x in col:
            if x > FLOOR + 1e-9:
                lo *= (1 - x)
        lo = 1 - lo
        indep = 1.0
        for x in col:
            indep *= (1 - x)
        indep = 1 - indep
        check(a >= lo - 1e-9,
              f"ANY {ev} +{k+1} = {a:.2f} >= floor-free independence "
              f"{lo:.3f}   [independence over all published values, "
              f"floor included, would read {indep:.3f}]")

print(f"checked {CSV}")
for n in notes:
    print("  ok   :", n)
for f in fails:
    print("  FAIL :", f)
print(f"\n{len(notes)} passed, {len(fails)} failed -> "
      f"{'PASS' if not fails else 'FAIL'}")
sys.exit(1 if fails else 0)
