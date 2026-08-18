#!/usr/bin/env python3
"""
INDEPENDENT validator for forecasts/numbers/2026-08-18_full.csv.

Does not import the generator.  Re-derives both anchors straight from
data/processed/ using its own rules, then checks every constraint the task
imposes against the emitted CSV alone.

Run:  python3 scripts/numbers_forecast_selfcheck_2026-08-18.py
"""

import csv
import os
import sys
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, "forecasts", "numbers", "2026-08-18_full.csv")
DRC_CSV = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
UG_CASES = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_cases.csv")
UG_VALS = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_numerical_values.csv")

FORECAST_DATE = date(2026, 8, 18)
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]

fails = []


def check(cond, msg):
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond:
        fails.append(msg)


def d(s):
    y, m, dd = s.split("-")
    return date(int(y), int(m), int(dd))


# ------------------------------------------------ re-derive the anchors, independently
def drc_anchor():
    """Newest DRC row that survives three independent sanity rules:
       (1) confirmed cases and deaths both present,
       (2) confirmed deaths <= confirmed cases,
       (3) both cumulative columns >= every earlier surviving row (monotone).
       Rule (2) rejects 2026-08-06 (5 cases / 53 deaths).  Rule (3) rejects the
       2026-08-12/13/14 deaths values, which the scraper stored transposed with
       the recovered column (634/749/777 against 2128 on 08-11)."""
    best = None
    with open(DRC_CSV) as f:
        for r in csv.DictReader(f):
            c = r["national_cumulative_confirmed_cases"].strip()
            dd_ = r["national_cumulative_confirmed_deaths"].strip()
            if not c or not dd_:
                continue
            c, dd_ = int(c), int(dd_)
            if dd_ > c:
                continue
            if best and (c < best[1] or dd_ < best[2]):
                continue
            best = (d(r["date"]), c, dd_)
    return best


A_DT, A_C, A_D = drc_anchor()
print(f"re-derived DRC anchor from data/processed/: {A_DT}  {A_C} cases / {A_D} deaths")

ug = list(csv.DictReader(open(UG_CASES)))
snap = list(csv.DictReader(open(UG_VALS)))
U_DT = d(ug[-1]["date"])
U_C = int(ug[-1]["cumulative_confirmed_cases"])
U_D = int(snap[-1]["cumulative_deaths"])
print(f"re-derived Uganda anchor from data/processed/: {U_DT}  {U_C} cases / {U_D} deaths\n")

# ------------------------------------------------------------------- the CSV
raw = list(csv.reader(open(CSV_PATH)))
check(raw[0] == HEADER, "header matches the required schema exactly")
rows = [dict(zip(HEADER, r)) for r in raw[1:]]
check(len(rows) == 32, f"32 body rows (got {len(rows)})")

for c in ("DRC", "Uganda"):
    n = sum(1 for r in rows if r["country"] == c)
    check(n == 16, f"{c}: 16 rows (got {n})")

combos = {(r["country"], r["metric"], r["type"], r["horizon"]) for r in rows}
want = {(c, m, t, f"+{k}") for c in ("DRC", "Uganda") for m in ("cases", "deaths")
        for t in ("new", "cumulative") for k in (1, 2, 3, 4)}
check(combos == want, "exactly one row per country x metric x type x horizon")

check(all(r["forecast_date"] == "2026-08-18" for r in rows), "forecast_date = 2026-08-18 on every row")

# ---- horizon dates: the next four Sunday week-endings on/after forecast_date
exp, h = [], FORECAST_DATE
while len(exp) < 4:
    if h.weekday() == 6:
        exp.append(h)
    h += timedelta(days=1)
got = sorted({d(r["horizon_date"]) for r in rows})
check(got == exp, f"horizon dates are the next four Sundays on/after forecast_date: {exp}")
check(all(x.weekday() == 6 for x in got), "all horizon dates are Sundays")

order = {f"+{k}": exp[k - 1] for k in range(1, 5)}
check(all(d(r["horizon_date"]) == order[r["horizon"]] for r in rows),
      "horizon label +1..+4 maps to the horizon dates in ascending order")

# ---- anchors and days_from_anchor
check(all(d(r["anchor_date"]) == A_DT for r in rows if r["country"] == "DRC"),
      f"DRC anchor_date = {A_DT} (independently re-derived)")
check(all(d(r["anchor_date"]) == U_DT for r in rows if r["country"] == "Uganda"),
      f"Uganda anchor_date = {U_DT} (independently re-derived)")
check(all(int(r["days_from_anchor"]) == (d(r["horizon_date"]) - d(r["anchor_date"])).days
          for r in rows), "days_from_anchor = horizon_date - anchor_date on every row")

# ---- ordering, integrality, non-negativity
bad = []
for r in rows:
    try:
        v = [int(r[k]) for k in ("lo90", "lo50", "median", "hi50", "hi90")]
    except ValueError:
        bad.append((r["country"], r["metric"], r["type"], r["horizon"], "non-integer"))
        continue
    if not (v[0] <= v[1] <= v[2] <= v[3] <= v[4]) or min(v) < 0:
        bad.append((r["country"], r["metric"], r["type"], r["horizon"], v))
check(not bad, f"lo90 <= lo50 <= median <= hi50 <= hi90, integer, >= 0 everywhere ({bad})")

# ---- widening with horizon
idx = {(r["country"], r["metric"], r["type"], r["horizon"]): r for r in rows}
bad = []
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        for t in ("new", "cumulative"):
            for k in range(2, 5):
                a = idx[(c, m, t, f"+{k-1}")]
                b = idx[(c, m, t, f"+{k}")]
                for lo, hi, lab in (("lo50", "hi50", "50%"), ("lo90", "hi90", "90%")):
                    wa = int(a[hi]) - int(a[lo])
                    wb = int(b[hi]) - int(b[lo])
                    if wb < wa:
                        bad.append((c, m, t, k, lab, wa, wb))
check(not bad, f"50% and 90% widths non-decreasing with horizon ({bad})")

# ---- cumulative identity and floor
anchors = {("DRC", "cases"): A_C, ("DRC", "deaths"): A_D,
           ("Uganda", "cases"): U_C, ("Uganda", "deaths"): U_D}
bad = []
for (c, m), anc in anchors.items():
    run = anc
    for k in range(1, 5):
        run += int(idx[(c, m, "new", f"+{k}")]["median"])
        cum = idx[(c, m, "cumulative", f"+{k}")]
        if int(cum["median"]) != run:
            bad.append((c, m, k, int(cum["median"]), run))
        if min(int(cum[q]) for q in ("lo90", "lo50", "median", "hi50", "hi90")) < anc:
            bad.append((c, m, k, "below anchor"))
check(not bad, f"cumulative median = anchor + running sum of new medians, and every bound >= anchor ({bad})")

# ---- no collapsed upside
bad = [(r["country"], r["metric"], r["horizon"]) for r in rows
       if r["type"] == "new" and int(r["hi90"]) < 1]
check(not bad, f"every `new` row keeps hi90 >= 1 (no zero median collapses the upside) ({bad})")

# ---- implied CFR stays in a data-supported band
print("\n  implied CFR on the DRC median path (data band: naive cumulative 0.4702 at the")
print("  anchor and rising; weekly incremental 0.500/0.500/0.525 for the last three full")
print("  weeks; trailing-14 incremental 0.558; trailing-21 0.527)")
bad = []
for k in range(1, 5):
    cc = int(idx[("DRC", "cases", "cumulative", f"+{k}")]["median"])
    cd = int(idx[("DRC", "deaths", "cumulative", f"+{k}")]["median"])
    nc = int(idx[("DRC", "cases", "new", f"+{k}")]["median"])
    nd = int(idx[("DRC", "deaths", "new", f"+{k}")]["median"])
    print(f"    +{k}  cumulative {cd/cc:.4f}   incremental {nd/nc:.4f}")
    if not (0.45 <= cd / cc <= 0.53):
        bad.append(("cum", k, cd / cc))
    if not (0.44 <= nd / nc <= 0.60):
        bad.append(("inc", k, nd / nc))
check(not bad, f"implied cumulative CFR in [0.45,0.53] and incremental in [0.44,0.60] ({bad})")

# every 90%-interval corner must also imply a non-absurd CFR
bad = []
for k in range(1, 5):
    lo_c = int(idx[("DRC", "cases", "cumulative", f"+{k}")]["lo90"])
    hi_c = int(idx[("DRC", "cases", "cumulative", f"+{k}")]["hi90"])
    lo_d = int(idx[("DRC", "deaths", "cumulative", f"+{k}")]["lo90"])
    hi_d = int(idx[("DRC", "deaths", "cumulative", f"+{k}")]["hi90"])
    if not (0.30 <= lo_d / hi_c <= 0.75 and 0.30 <= hi_d / lo_c <= 0.75):
        bad.append((k, lo_d / hi_c, hi_d / lo_c))
check(not bad, f"CFR implied by the corners of the 90% boxes stays inside [0.30,0.75] ({bad})")

# ---- deaths never exceed cases
bad = [(r["country"], r["horizon"]) for r in rows
       if r["type"] == "cumulative" and r["metric"] == "deaths"
       and int(r["median"]) > int(idx[(r["country"], "cases", "cumulative", r["horizon"])]["median"])]
check(not bad, f"cumulative deaths <= cumulative cases on the median path ({bad})")

# ---- Uganda medians are the frozen ledger
check(all(int(idx[("Uganda", m, "cumulative", f"+{k}")]["median"]) == anchors[("Uganda", m)]
          for m in ("cases", "deaths") for k in range(1, 5)),
      "Uganda cumulative medians stay at the frozen ledger 20 / 2")

print("\n" + ("ALL CHECKS PASS" if not fails else f"{len(fails)} CHECK(S) FAILED"))
sys.exit(1 if fails else 0)
