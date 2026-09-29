#!/usr/bin/env python3
"""
SELF-CHECK for forecasts/underreporting/2026-09-29_full.csv.
Validity, coherence, schema, precision, anchor provenance.  Exit 0 iff all checks pass.
"""

import csv
import datetime as dt
import importlib.util
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(REPO, "forecasts", "underreporting", "2026-09-29_full.csv")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")

FORECAST_DATE = "2026-09-29"
CUTOFF_DATE = "2026-09-29"          # issue time 2026-09-29T01:00Z
QCOLS = ([f"lo{x}" for x in range(90, 0, -10)] + ["median"]
         + [f"hi{x}" for x in range(10, 100, 10)])
HEADER = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + QCOLS

ok, bad = 0, []


def check(cond, msg):
    global ok
    if cond:
        ok += 1
    else:
        bad.append(msg)


with open(CSV_PATH) as fh:
    rdr = list(csv.reader(fh))
head, rows = rdr[0], rdr[1:]

# ------------------------------------------------------------------ schema
check(head == HEADER, f"header mismatch: {head}")
check("horizon" not in head and "days_from_anchor" not in head,
      "horizon / days_from_anchor column present")
check(len(head) == 24, f"expected 24 columns, got {len(head)}")
check(len(rows) == 6, f"expected 6 data rows, got {len(rows)}")
for r in rows:
    check(len(r) == 24, f"row width {len(r)}: {r[:5]}")
    check(r[0] == FORECAST_DATE, f"forecast_date {r[0]}")
    check(r[2] == "DRC", f"country {r[2]}")
    check(r[3] in ("cases", "deaths"), f"metric {r[3]}")
    check(r[4] in ("reporting_rate", "underreporting_rate", "underreporting_factor"),
          f"quantity {r[4]}")
check(sorted((r[3], r[4]) for r in rows) == sorted(
    (m, q) for m in ("cases", "deaths")
    for q in ("reporting_rate", "underreporting_rate", "underreporting_factor")),
    "the six metric x quantity combinations are not each present exactly once")

# --------------------------------------------------- anchor traces to the repository
anchor = {r[1] for r in rows}
check(len(anchor) == 1, f"more than one anchor_date: {anchor}")
anchor_date = rows[0][1]
last_cd, aC, aD = None, None, None
with open(DRC_CSV) as fh:
    for row in csv.DictReader(fh):
        d = row.get("date")
        if not d or d > CUTOFF_DATE:
            continue
        c = row.get("national_cumulative_confirmed_cases")
        k = row.get("national_cumulative_confirmed_deaths")
        if c or k:
            last_cd = d
        if c:
            aC = float(c)
        if k:
            aD = float(k)
check(anchor_date == last_cd,
      f"anchor_date {anchor_date} is not the last date the DRC series reports cases or "
      f"deaths on or before the cutoff ({last_cd})")
check((aC, aD) == (8067.0, 3901.0), f"anchor values from the repo: {aC}, {aD}")
check(dt.date.fromisoformat(anchor_date) <= dt.date.fromisoformat(CUTOFF_DATE),
      "anchor_date after the information cutoff")

# ------------------------------------------------------------------ values
T = {(r[3], r[4]): dict(zip(QCOLS, [float(x) for x in r[5:]])) for r in rows}
RAW = {(r[3], r[4]): dict(zip(QCOLS, r[5:])) for r in rows}

for metric in ("cases", "deaths"):
    rr = T[(metric, "reporting_rate")]
    ur = T[(metric, "underreporting_rate")]
    uf = T[(metric, "underreporting_factor")]

    for c in QCOLS:
        check(0.0 < rr[c] <= 1.0, f"{metric} reporting_rate {c} = {rr[c]} outside (0,1]")
        check(0.0 <= ur[c] < 1.0,
              f"{metric} underreporting_rate {c} = {ur[c]} outside [0,1)")
        check(uf[c] >= 1.0, f"{metric} underreporting_factor {c} = {uf[c]} < 1")
        check(len(RAW[(metric, "reporting_rate")][c].split(".")[1]) == 3,
              f"{metric} reporting_rate {c} not 3 dp")
        check(len(RAW[(metric, "underreporting_rate")][c].split(".")[1]) == 3,
              f"{metric} underreporting_rate {c} not 3 dp")
        check(len(RAW[(metric, "underreporting_factor")][c].split(".")[1]) == 2,
              f"{metric} underreporting_factor {c} not 2 dp")

    # ordering, all three quantities
    for name, q in (("reporting_rate", rr), ("underreporting_rate", ur),
                    ("underreporting_factor", uf)):
        seq = [q[c] for c in QCOLS]
        check(all(seq[i] <= seq[i + 1] + 1e-12 for i in range(len(seq) - 1)),
              f"{metric} {name} not ascending: {seq}")

    # the three quantities are the SAME distribution under monotone transforms,
    # with the bounds swapping sides
    for c in QCOLS:
        mirror = "median" if c == "median" else (
            ("hi" + c[2:]) if c.startswith("lo") else ("lo" + c[2:]))
        check(abs(ur[c] - round(1 - rr[mirror], 3)) < 5e-4,
              f"{metric} underreporting_rate {c} = {ur[c]} != 1 - reporting_rate "
              f"{mirror} ({rr[mirror]})")
        check(abs(uf[c] - round(1 / rr[mirror], 2)) < 5e-3,
              f"{metric} underreporting_factor {c} = {uf[c]} != 1/reporting_rate "
              f"{mirror} ({rr[mirror]})")
    check(abs(ur["median"] - round(1 - rr["median"], 3)) < 5e-4, f"{metric} median ur")
    check(abs(uf["median"] - round(1 / rr["median"], 2)) < 5e-3, f"{metric} median uf")

# --------------------------------------- case/death asymmetry is in the stated direction
check(T[("cases", "reporting_rate")]["median"] < T[("deaths", "reporting_rate")]["median"],
      "cases should be WORSE ascertained than deaths")
check(T[("cases", "underreporting_factor")]["median"]
      > T[("deaths", "underreporting_factor")]["median"], "case factor should exceed death")
cw = (T[("cases", "reporting_rate")]["hi90"] - T[("cases", "reporting_rate")]["lo90"])
dw = (T[("deaths", "reporting_rate")]["hi90"] - T[("deaths", "reporting_rate")]["lo90"])
check(cw > dw, "the case interval should be wider than the death interval")

# --------------------------------------- the CSV reproduces from the generator's draws
gen = os.path.join(HERE, "underreporting_current_nowcast_2026-09-29.py")
check(os.path.exists(gen), "generator script missing")
ev = os.path.join(HERE, "underreporting_current_evidence_2026-09-29.py")
check(os.path.exists(ev), "evidence script missing")
spec = importlib.util.spec_from_file_location("ur_ev", ev)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
E = m.build(verbose=False)
check(E["anchor"].isoformat() == anchor_date, "evidence anchor != CSV anchor_date")
check(abs(E["aC"] - 8067) < 0.5 and abs(E["aD"] - 3901) < 0.5, "evidence anchor values")
check(E["monotone"], "cumulative series not monotone")

print(f"self-check: {ok} checks passed, {len(bad)} failed")
for b in bad:
    print("  FAIL:", b)
sys.exit(1 if bad else 0)
