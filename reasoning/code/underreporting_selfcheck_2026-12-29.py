#!/usr/bin/env python3
"""
SELF-CHECK for forecasts/underreporting/2026-12-29_full.csv.

Independent by construction: this script does NOT import the generator or the evidence
module.  It re-reads the published CSV and the repository from scratch and re-derives
everything it needs -- including the anchor -- from the raw files.

Checks:
  A  schema: header matches the specification EXACTLY; 6 rows; no horizon columns
  B  domains: reporting_rate in (0,1]; underreporting_rate in [0,1); factor >= 1
  C  coherence: per metric the three quantities are the SAME distribution under the
     monotone transforms, with the bounds SWAPPING sides, at every column
  D  ordering: lo90 <= lo80 <= ... <= lo10 <= median <= hi10 <= ... <= hi90
  E  precision: rates to 3 dp, factor to 2 dp, as published text
  F  provenance: forecast_date, country, and anchor_date re-derived from the CSV TEXT of
     data/processed/DRC_numerical_data_daily.csv by the task's rule; anchor values re-read
  G  sanity: the case reporting rate is below the death reporting rate (the two metrics
     are missed by different mechanisms and to different degrees)
  H  continuity: the header and row layout match the previous publication; the anchor
     sits two days behind the series end; both metrics moved in the documented direction
"""

import csv
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
CSV_PATH = os.path.join(REPO, "forecasts", "underreporting", "2026-12-29_full.csv")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")

FORECAST_DATE = "2026-12-29"
CUTOFF = dt.date(2026, 12, 29)
COUNTRY = "DRC"

QNAMES = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
          "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HEADER = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + QNAMES

PASS, FAIL = [], []


def chk(cond, label):
    (PASS if cond else FAIL).append(label)


# ------------------------------------------------------------------ read the CSV text
with open(CSV_PATH, newline="") as fh:
    raw = list(csv.reader(fh))
head, body = raw[0], raw[1:]

# --- A  schema -----------------------------------------------------------------------
chk(head == HEADER, "A1 header matches the specification exactly")
chk(len(head) == 24, "A2 header has exactly 24 columns")
chk(not any(c in head for c in ("horizon", "days_from_anchor")),
    "A3 no horizon / days_from_anchor columns")
chk(len(body) == 6, f"A4 exactly 6 data rows (got {len(body)})")
chk(all(len(r) == 24 for r in body), "A5 every row has 24 fields")

metrics = ["cases", "deaths"]
quants = ["reporting_rate", "underreporting_rate", "underreporting_factor"]
expected = [(m, q) for m in metrics for q in quants]
got = [(r[3], r[4]) for r in body]
chk(got == expected, "A6 rows are metric x quantity in the specified order")

# --- F  provenance -------------------------------------------------------------------
chk(all(r[0] == FORECAST_DATE for r in body), "F1 forecast_date on every row")
chk(all(r[2] == COUNTRY for r in body), "F2 country = DRC on every row")

with open(DRC_CSV, newline="") as fh:
    drc = [r for r in csv.DictReader(fh) if r["nom"] == "DRC"]
CC = "national_cumulative_confirmed_cases"
DD = "national_cumulative_confirmed_deaths"
anchor, aC, aD = None, None, None
for r in drc:
    d = dt.date.fromisoformat(r["date"])
    if d > CUTOFF:
        continue
    if r[CC].strip() or r[DD].strip():
        anchor, aC, aD = d, r[CC].strip(), r[DD].strip()
chk(anchor == dt.date(2026, 12, 25),
    f"F3 anchor_date re-derived independently from the CSV text = {anchor}")
chk(all(r[1] == anchor.isoformat() for r in body),
    "F4 every published row carries that anchor_date")
chk(anchor <= CUTOFF, "F5 anchor is at or before the information cutoff")
chk((aC, aD) == ("14001", "7066"),
    f"F6 anchor values re-read from the repository = {aC} cases / {aD} deaths")
later = [r["date"] for r in drc
         if dt.date.fromisoformat(r["date"]) > anchor
         and dt.date.fromisoformat(r["date"]) <= CUTOFF]
chk(all(not (dict((x["date"], x) for x in drc)[d][CC].strip()
             or dict((x["date"], x) for x in drc)[d][DD].strip()) for d in later),
    f"F7 no later row on/before the cutoff reports a confirmed case or death "
    f"count (rows checked: {later or 'none'})")

# --- parse values --------------------------------------------------------------------
V = {}
TXT = {}
for r in body:
    V[(r[3], r[4])] = [float(x) for x in r[5:]]
    TXT[(r[3], r[4])] = r[5:]

# --- B  domains ----------------------------------------------------------------------
for m in metrics:
    for i, name in enumerate(QNAMES):
        rr = V[(m, "reporting_rate")][i]
        ur = V[(m, "underreporting_rate")][i]
        uf = V[(m, "underreporting_factor")][i]
        chk(0.0 < rr <= 1.0, f"B {m} reporting_rate {name} in (0,1]")
        chk(0.0 <= ur < 1.0, f"B {m} underreporting_rate {name} in [0,1)")
        chk(uf >= 1.0, f"B {m} underreporting_factor {name} >= 1")

# --- C  coherence under the monotone transforms --------------------------------------
# underreporting_rate[loX]   = 1 - reporting_rate[hiX]
# underreporting_factor[hiX] = 1 / reporting_rate[loX]
# i.e. the transformed vector is the REVERSED reporting-rate vector.
for m in metrics:
    rr = V[(m, "reporting_rate")]
    ur = V[(m, "underreporting_rate")]
    uf = V[(m, "underreporting_factor")]
    rev = rr[::-1]
    for i, name in enumerate(QNAMES):
        chk(abs(ur[i] - round(1.0 - rev[i], 3)) < 1e-9,
            f"C {m} underreporting_rate {name} = 1 - reporting_rate "
            f"{QNAMES[len(QNAMES) - 1 - i]} exactly at printed precision")
        chk(abs(uf[i] - round(1.0 / rev[i], 2)) < 1e-9,
            f"C {m} underreporting_factor {name} = 1 / reporting_rate "
            f"{QNAMES[len(QNAMES) - 1 - i]} exactly at printed precision")
    chk(abs(ur[9] - round(1.0 - rr[9], 3)) < 1e-9, f"C {m} medians map to medians (rate)")
    chk(abs(uf[9] - round(1.0 / rr[9], 2)) < 1e-9, f"C {m} medians map to medians (factor)")

# --- D  ordering ---------------------------------------------------------------------
for key, vals in V.items():
    chk(all(vals[i] <= vals[i + 1] + 1e-12 for i in range(len(vals) - 1)),
        f"D {key[0]} {key[1]} ascending lo90..hi90")

# --- E  precision --------------------------------------------------------------------
for (m, q), txt in TXT.items():
    dp = 2 if q == "underreporting_factor" else 3
    chk(all(("." in t and len(t.split(".")[1]) == dp) for t in txt),
        f"E {m} {q} printed to {dp} decimal places")

# --- H  continuity with the previous publication, and the two-day anchor gap ---------
PREV = os.path.join(REPO, "forecasts", "underreporting", "2026-12-22_full.csv")
with open(PREV, newline="") as fh:
    prev = list(csv.reader(fh))
chk(prev[0] == head, "H1 header identical to the 2026-12-22 published file's header")
chk([(r[3], r[4]) for r in prev[1:]] == got,
    "H2 same metric x quantity rows as the previous publication")
series_end = max(dt.date.fromisoformat(r["date"]) for r in drc
                 if dt.date.fromisoformat(r["date"]) <= CUTOFF)
chk(series_end == dt.date(2026, 12, 27),
    f"H3 series end on/before the cutoff re-derived = {series_end}")
chk((series_end - anchor).days == 2,
    "H4 the anchor sits exactly two days behind the series end, as documented")
prevV = {(r[3], r[4]): [float(x) for x in r[5:]] for r in prev[1:]}
chk(V[("cases", "reporting_rate")][9] > prevV[("cases", "reporting_rate")][9],
    "H5 the case reporting rate moved UP against the previous run, as documented")
chk(V[("deaths", "reporting_rate")][9] > prevV[("deaths", "reporting_rate")][9],
    "H6 the death reporting rate moved UP against the previous run, as documented")

# --- G  sanity -----------------------------------------------------------------------
chk(V[("cases", "reporting_rate")][9] < V[("deaths", "reporting_rate")][9],
    "G1 case reporting rate < death reporting rate at the median")
chk(V[("cases", "underreporting_factor")][9] > V[("deaths", "underreporting_factor")][9],
    "G2 case underreporting factor > death underreporting factor at the median")
for m in metrics:
    chk(V[(m, "reporting_rate")][0] < V[(m, "reporting_rate")][9]
        < V[(m, "reporting_rate")][18],
        f"G3 {m} median strictly inside its 90% interval")
    chk(V[(m, "reporting_rate")][18] <= 0.97 + 1e-9,
        f"G4 {m} hi90 respects the RHO_MAX = 0.97 cap")

# ------------------------------------------------------------------------------ report
print(f"SELF-CHECK  {CSV_PATH}")
print(f"  anchor re-derived independently: {anchor}  ({aC} cases / {aD} deaths)")
print(f"  cases : reporting_rate median {V[('cases', 'reporting_rate')][9]:.3f}  "
      f"90% [{V[('cases', 'reporting_rate')][0]:.3f}, "
      f"{V[('cases', 'reporting_rate')][18]:.3f}]  -> factor "
      f"{V[('cases', 'underreporting_factor')][9]:.2f} "
      f"[{V[('cases', 'underreporting_factor')][0]:.2f}, "
      f"{V[('cases', 'underreporting_factor')][18]:.2f}]")
print(f"  deaths: reporting_rate median {V[('deaths', 'reporting_rate')][9]:.3f}  "
      f"90% [{V[('deaths', 'reporting_rate')][0]:.3f}, "
      f"{V[('deaths', 'reporting_rate')][18]:.3f}]  -> factor "
      f"{V[('deaths', 'underreporting_factor')][9]:.2f} "
      f"[{V[('deaths', 'underreporting_factor')][0]:.2f}, "
      f"{V[('deaths', 'underreporting_factor')][18]:.2f}]")
print(f"\n  {len(PASS)} checks PASSED, {len(FAIL)} FAILED")
for f in FAIL:
    print("   FAIL:", f)
sys.exit(1 if FAIL else 0)
