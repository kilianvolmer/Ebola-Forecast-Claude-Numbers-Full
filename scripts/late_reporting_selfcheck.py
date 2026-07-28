#!/usr/bin/env python3
"""Self-check for forecasts/future_underreporting/<date>_full.csv."""
import csv
import sys
from collections import defaultdict
from pathlib import Path

path = Path(sys.argv[1])
EXPECT = ["forecast_date", "anchor_date", "current_week_ending", "country",
          "metric", "quantity", "horizon", "horizon_week_ending",
          "median", "lo50", "hi50", "lo90", "hi90"]

rows = list(csv.DictReader(path.open()))
hdr = list(rows[0].keys())
ok = True


def fail(msg):
    global ok
    ok = False
    print("FAIL:", msg)


print(f"file: {path}")
print(f"header ok: {hdr == EXPECT}")
if hdr != EXPECT:
    fail(f"header mismatch: {hdr}")

by = defaultdict(dict)
per_country = defaultdict(int)
for r in rows:
    per_country[r["country"]] += 1
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        v = float(r[k])
        if not (0.0 < v < 1.0):
            fail(f"{r['country']}/{r['metric']}/{r['quantity']}{r['horizon']} {k}={v} not in (0,1)")
        if len(r[k].split(".")[1]) != 3:
            fail(f"not 3dp: {r[k]}")
    lo90, lo50, med, hi50, hi90 = (float(r[k]) for k in ("lo90", "lo50", "median", "hi50", "hi90"))
    if not (lo90 <= lo50 <= med <= hi50 <= hi90):
        fail(f"ordering {r['country']}/{r['metric']}/{r['quantity']}{r['horizon']}: "
             f"{lo90} {lo50} {med} {hi50} {hi90}")
    by[(r["country"], r["metric"])][(r["quantity"], r["horizon"])] = med

print(f"rows per country: {dict(per_country)}")
for c, n in per_country.items():
    if n != 18:
        fail(f"{c} has {n} rows, expected 18")

for key, d in by.items():
    u = d[("unreported_this_week", "0")]
    late = [d[("late_report_fraction", f"+{k}")] for k in range(1, 5)]
    still = [d[("still_unreported_fraction", f"+{k}")] for k in range(1, 5)]
    s = sum(late) + still[3]
    if abs(s - u) > 0.0015:
        fail(f"{key}: sum(late)+still_+4 = {s:.4f} != unreported {u:.4f}")
    run = 0.0
    for k in range(4):
        run += late[k]
        if abs(still[k] - (u - run)) > 0.0015:
            fail(f"{key}: still_+{k+1} = {still[k]:.4f} != {u - run:.4f}")
    if any(still[i] < still[i + 1] - 1e-9 for i in range(3)):
        fail(f"{key}: still_unreported not non-increasing: {still}")
    print(f"  {key[0]:7} {key[1]:6}  unreported={u:.3f}  late={late}  still={still}  "
          f"identity_sum={s:.3f}")

# single-valued metadata columns
for col in ("forecast_date", "current_week_ending"):
    vals = {r[col] for r in rows}
    print(f"{col}: {sorted(vals)}")
    if len(vals) != 1:
        fail(f"{col} not unique")
print("anchor_date by country:",
      {c: sorted({r['anchor_date'] for r in rows if r['country'] == c}) for c in per_country})
print("horizon_week_ending map:",
      sorted({(r["horizon"], r["horizon_week_ending"]) for r in rows}))
print()
print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")
sys.exit(0 if ok else 1)
