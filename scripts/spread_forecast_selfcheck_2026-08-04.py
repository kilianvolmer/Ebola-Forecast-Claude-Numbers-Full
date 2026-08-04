#!/usr/bin/env python3
"""Independent self-check of forecasts/spread/2026-08-04_full.csv.

Re-reads the emitted CSV from scratch (no model code) and verifies every
coherence rule required by the forecast specification.
"""
import csv
import datetime as dt
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(REPO, "forecasts", "spread", "2026-08-04_full.csv")

HDR = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
       "neighbour_country", "event", "horizon", "horizon_date", "probability"]
NEIGHBOURS = {"Republic of the Congo", "Central African Republic", "South Sudan",
              "Rwanda", "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"}
EVENTS = ("imported_case", "local_transmission")
HORIZ = {"+1": "2026-08-09", "+2": "2026-08-16", "+3": "2026-08-23",
         "+4": "2026-08-30"}
FORECAST_DATE, ANCHOR = "2026-08-04", "2026-08-02"
SOURCES = "DRC;Uganda"

fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


with open(CSV) as fh:
    rdr = csv.reader(fh)
    hdr = next(rdr)
    rows = [r for r in rdr]

check(hdr == HDR, f"header mismatch: {hdr}")
check(len(rows) == 80, f"row count {len(rows)} != 80")

P = {}
counts = {}
for r in rows:
    (fd, ad, dfa, src, country, ev, hz, hd, prob) = r
    check(fd == FORECAST_DATE, f"forecast_date {fd}")
    check(ad == ANCHOR, f"anchor_date {ad}")
    check(src == SOURCES, f"source_countries {src}")
    check(ev in EVENTS, f"bad event {ev}")
    check(hz in HORIZ, f"bad horizon {hz}")
    check(hd == HORIZ[hz], f"horizon_date {hd} != {HORIZ[hz]} for {hz}")
    check(int(dfa) == (dt.date.fromisoformat(hd) - dt.date.fromisoformat(ad)).days,
          f"days_from_anchor {dfa} wrong for {hd}")
    check(country in NEIGHBOURS or country == "ANY_NEIGHBOUR",
          f"unexpected neighbour_country {country}")
    check(country not in ("DRC", "Uganda", "DR Congo"),
          f"source country appears as neighbour: {country}")
    p = float(prob)
    check(0.0 <= p <= 1.0, f"probability {p} out of [0,1]")
    check(len(prob.split(".")[1]) == 2, f"probability {prob} not 2 dp")
    P[(country, ev, hz)] = p
    counts[country] = counts.get(country, 0) + 1

check(set(counts) == NEIGHBOURS | {"ANY_NEIGHBOUR"},
      f"country set mismatch: {sorted(set(counts) ^ (NEIGHBOURS | {'ANY_NEIGHBOUR'}))}")
for c, n in counts.items():
    check(n == 8, f"{c} has {n} rows, expected 8")

ks = ["+1", "+2", "+3", "+4"]
for c in counts:
    for ev in EVENTS:
        v = [P[(c, ev, k)] for k in ks]
        for i in range(1, 4):
            check(v[i] >= v[i - 1] - 1e-12,
                  f"{c} {ev} decreasing {ks[i-1]}->{ks[i]}: {v[i-1]} -> {v[i]}")
    for k in ks:
        check(P[(c, "local_transmission", k)] <= P[(c, "imported_case", k)] + 1e-12,
              f"{c} {k}: local {P[(c,'local_transmission',k)]} > imported "
              f"{P[(c,'imported_case',k)]}")

for ev in EVENTS:
    for k in ks:
        col = [P[(c, ev, k)] for c in NEIGHBOURS]
        a = P[("ANY_NEIGHBOUR", ev, k)]
        check(max(col) - 1e-12 <= a <= sum(col) + 1e-12,
              f"ANY {ev} {k}: {a} not in [{max(col):.2f}, {sum(col):.2f}]")

interior = [v for (c, e, k), v in P.items() if v in (0.0, 1.0)]
check(not interior, f"{len(interior)} probabilities at exactly 0.00 or 1.00")

print(f"rows: {len(rows)}   countries: {len(counts)}   "
      f"probability range: {min(P.values()):.2f}-{max(P.values()):.2f}")
for ev in EVENTS:
    print(f"  {ev:20s} ANY = " +
          " ".join(f"{k}:{P[('ANY_NEIGHBOUR', ev, k)]:.2f}" for k in ks))
top = sorted(NEIGHBOURS, key=lambda c: -P[(c, "imported_case", "+4")])[:3]
print("  top-3 imported_case +4: " +
      ", ".join(f"{c} {P[(c,'imported_case','+4')]:.2f}" for c in top))

if fails:
    print(f"\nSELF-CHECK FAILED ({len(fails)}):")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("\nSELF-CHECK PASSED: all coherence rules satisfied.")
