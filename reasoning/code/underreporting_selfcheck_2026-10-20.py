#!/usr/bin/env python3
"""
SELF-CHECK for forecasts/underreporting/2026-10-20_full.csv.

Validity, coherence, schema, precision and anchor-provenance checks on the published CSV.
Re-derives anchor_date and the anchor values INDEPENDENTLY from
data/processed/DRC_numerical_data_daily.csv (it does NOT import the generator), so a
mistake in the generator cannot be laundered through this file.

Exit 0 and "ALL CHECKS PASS" means every assertion below held.
"""

import csv
import datetime as dt
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CSV_PATH = os.path.join(REPO, "forecasts", "underreporting", "2026-10-20_full.csv")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")

FORECAST_DATE = "2026-10-20"
CUTOFF_DATE = dt.date(2026, 10, 20)      # information cutoff 2026-10-20T01:00Z
COUNTRY = "DRC"

QNAMES = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
          "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HEADER = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + QNAMES

n_checks = 0
fails = []


def check(cond, msg):
    global n_checks
    n_checks += 1
    if not cond:
        fails.append(msg)


# ------------------------------------------------------------------ independent anchor
anchor_date, aC, aD = None, None, None
with open(DRC_CSV) as fh:
    for r in csv.DictReader(fh):
        if r.get("nom") != "DRC" or not r.get("date"):
            continue
        day = dt.date.fromisoformat(r["date"])
        if day > CUTOFF_DATE:
            continue
        c = r.get("national_cumulative_confirmed_cases") or ""
        d = r.get("national_cumulative_confirmed_deaths") or ""
        if c.strip() == "" and d.strip() == "":
            continue                      # reports NEITHER cases NOR deaths
        if anchor_date is None or day > anchor_date:
            anchor_date = day
            aC = float(c) if c.strip() else None
            aD = float(d) if d.strip() else None
ANCHOR = anchor_date.isoformat()
print(f"independently re-derived anchor_date = {ANCHOR}   "
      f"confirmed cases {aC:.0f}   confirmed deaths {aD:.0f}")
check(ANCHOR == "2026-10-18", f"anchor_date re-derivation gave {ANCHOR}")
check(aC == 9552, f"anchor cases re-derivation gave {aC}")
check(aD == 4602, f"anchor deaths re-derivation gave {aD}")

# -------------------------------------------------------------------------- read CSV
with open(CSV_PATH) as fh:
    rows = list(csv.reader(fh))
head, data = rows[0], rows[1:]

check(head == HEADER, f"header mismatch:\n  got {head}\n  want {HEADER}")
check(len(head) == 24, f"expected 24 columns, got {len(head)}")
check("horizon" not in head, "a 'horizon' column is present")
check("days_from_anchor" not in head, "a 'days_from_anchor' column is present")
check(len(data) == 6, f"expected 6 data rows, got {len(data)}")

seen = set()
table = {}
for r in data:
    check(len(r) == 24, f"row has {len(r)} fields: {r[:5]}")
    fd, ad, ctry, metric, quantity = r[:5]
    check(fd == FORECAST_DATE, f"forecast_date {fd}")
    check(ad == ANCHOR, f"anchor_date {ad} != re-derived {ANCHOR}")
    check(ctry == COUNTRY, f"country {ctry}")
    check(metric in ("cases", "deaths"), f"metric {metric}")
    check(quantity in ("reporting_rate", "underreporting_rate",
                       "underreporting_factor"), f"quantity {quantity}")
    key = (metric, quantity)
    check(key not in seen, f"duplicate row {key}")
    seen.add(key)
    table[key] = r[5:]

for m in ("cases", "deaths"):
    for q in ("reporting_rate", "underreporting_rate", "underreporting_factor"):
        check((m, q) in table, f"missing row {(m, q)}")

# ------------------------------------------------ range, ordering, precision, transforms
for (metric, quantity), vals in table.items():
    fv = [float(v) for v in vals]
    # precision as PRINTED
    for v in vals:
        dec = len(v.split(".")[1]) if "." in v else 0
        want = 2 if quantity == "underreporting_factor" else 3
        check(dec == want,
              f"{metric}/{quantity}: '{v}' printed to {dec} dp, want {want}")
    # ordering
    for i in range(len(fv) - 1):
        check(fv[i] <= fv[i + 1] + 1e-12,
              f"{metric}/{quantity}: not ascending at {QNAMES[i]}->{QNAMES[i+1]} "
              f"({fv[i]} > {fv[i+1]})")
    # ranges
    if quantity == "reporting_rate":
        for nm, v in zip(QNAMES, fv):
            check(0.0 < v <= 1.0, f"{metric}/reporting_rate {nm}={v} outside (0,1]")
    elif quantity == "underreporting_rate":
        for nm, v in zip(QNAMES, fv):
            check(0.0 <= v < 1.0, f"{metric}/underreporting_rate {nm}={v} outside [0,1)")
    else:
        for nm, v in zip(QNAMES, fv):
            check(v >= 1.0, f"{metric}/underreporting_factor {nm}={v} < 1")

# the three quantities are ONE distribution under the monotone transforms
for metric in ("cases", "deaths"):
    rr = [float(v) for v in table[(metric, "reporting_rate")]]
    ur = [float(v) for v in table[(metric, "underreporting_rate")]]
    uf = [float(v) for v in table[(metric, "underreporting_factor")]]
    n = len(rr)
    for i in range(n):                       # bounds SWAP sides
        j = n - 1 - i
        check(abs(ur[i] - (1.0 - rr[j])) <= 5e-4,
              f"{metric}: underreporting_rate[{QNAMES[i]}]={ur[i]} != "
              f"1-reporting_rate[{QNAMES[j]}]={1 - rr[j]:.3f}")
        check(abs(uf[i] - (1.0 / rr[j])) <= 5e-3,
              f"{metric}: underreporting_factor[{QNAMES[i]}]={uf[i]} != "
              f"1/reporting_rate[{QNAMES[j]}]={1 / rr[j]:.2f}")
    check(abs(ur[9] - (1.0 - rr[9])) <= 5e-4, f"{metric}: median of underreporting_rate")
    check(abs(uf[9] - (1.0 / rr[9])) <= 5e-3, f"{metric}: median of underreporting_factor")

# --------------------------------------------------------- case/death asymmetry, direction
rc = [float(v) for v in table[("cases", "reporting_rate")]]
rd = [float(v) for v in table[("deaths", "reporting_rate")]]
fc = [float(v) for v in table[("cases", "underreporting_factor")]]
fd_ = [float(v) for v in table[("deaths", "underreporting_factor")]]
check(rc[9] < rd[9], "case reporting-rate median is not below the death one")
check(fc[9] > fd_[9], "case underreporting factor is not above the death one")
rel_c, rel_d = rc[18] / rc[0], rd[18] / rd[0]
check(rel_c > rel_d,
      f"case 90% interval is not RELATIVELY wider ({rel_c:.2f}x vs {rel_d:.2f}x)")
print(f"relative 90% reporting-rate width: cases {rel_c:.3f}x   deaths {rel_d:.3f}x")
print(f"absolute 90% reporting-rate width: cases {rc[18] - rc[0]:.3f}   "
      f"deaths {rd[18] - rd[0]:.3f}")
print(f"cases : reporting_rate median {rc[9]:.3f}  factor {fc[9]:.2f}  "
      f"90% factor [{fc[0]:.2f}, {fc[18]:.2f}]")
print(f"deaths: reporting_rate median {rd[9]:.3f}  factor {fd_[9]:.2f}  "
      f"90% factor [{fd_[0]:.2f}, {fd_[18]:.2f}]")
print(f"implied true cases  at the median: {aC / rc[9]:,.0f}  "
      f"90% [{aC / rc[18]:,.0f}, {aC / rc[0]:,.0f}]")
print(f"implied true deaths at the median: {aD / rd[9]:,.0f}  "
      f"90% [{aD / rd[18]:,.0f}, {aD / rd[0]:,.0f}]")


# ------------------------------------------------------- provenance / continuity checks
# (a) the anchor row matches the SitRep-grid entry recorded in the metadata, so the
#     published anchor is traceable to a named INSP SitRep;
# (b) the previous run's anchor row (2026-10-10) is still carried unchanged, so no
#     pre-anchor value was revised under this run's feet;
# (c) all three cumulative series are monotone non-decreasing over the whole file.
import json
META = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily_metadata.json")
meta = json.load(open(META))
fb = meta.get("insp_fallback") or {}
check(fb.get("date") == ANCHOR,
      f"metadata insp_fallback date {fb.get('date')} != anchor {ANCHOR}")
check(float(fb["values"]["national_cumulative_confirmed_cases"]) == aC,
      "anchor cases do not match the metadata SitRep entry")
check(float(fb["values"]["national_cumulative_confirmed_deaths"]) == aD,
      "anchor deaths do not match the metadata SitRep entry")
print(f"anchor row traces to INSP SitRep n.{fb.get('report_number')} "
      f"({fb.get('post_url')})")

series = {"C": [], "D": [], "R": []}
prev_anchor = {}
with open(DRC_CSV) as fh:
    for r in csv.DictReader(fh):
        if r.get("nom") != "DRC" or not r.get("date"):
            continue
        day = dt.date.fromisoformat(r["date"])
        if day > CUTOFF_DATE:
            continue
        for k, col in (("C", "national_cumulative_confirmed_cases"),
                       ("D", "national_cumulative_confirmed_deaths"),
                       ("R", "national_cumulative_recovered_cases")):
            v = (r.get(col) or "").strip()
            if v:
                series[k].append((day, float(v)))
                if r["date"] == "2026-10-10":
                    prev_anchor[k] = float(v)
check(prev_anchor.get("C") == 8978.0,
      f"2026-10-10 cases now {prev_anchor.get('C')}, the 2026-10-13 run published 8978")
check(prev_anchor.get("D") == 4336.0,
      f"2026-10-10 deaths now {prev_anchor.get('D')}, the 2026-10-13 run published 4336")
check(prev_anchor.get("R") == 2356.0,
      f"2026-10-10 recovered now {prev_anchor.get('R')}, prior run published 2356")
for k, xs in series.items():
    for i in range(len(xs) - 1):
        check(xs[i + 1][1] >= xs[i][1],
              f"series {k} decreases at {xs[i + 1][0]}")
print("previous run's anchor row (2026-10-10) unchanged; all cumulative series monotone")

# ------------------------------------------------------------------------------ report
print(f"\n{n_checks} checks run, {len(fails)} failed")
if fails:
    for f in fails:
        print("  FAIL:", f)
    sys.exit(1)
print("ALL CHECKS PASS")
