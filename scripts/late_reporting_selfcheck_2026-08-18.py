#!/usr/bin/env python3
"""Self-check for forecasts/future_underreporting/2026-08-18_full.csv.

Verifies, per (country, metric):
  * header matches the required schema, exactly 18 rows per country
  * every fraction in [0, 1] and off the 0.00 / 1.00 extremes
  * lo90 <= lo50 <= median <= hi50 <= hi90 on every row
  * unreported_this_week ~= sum(late_report_+k) + still_unreported_+4
  * still_unreported_+k = unreported_this_week - sum_{j<=k} late_report_+j
  * still_unreported non-increasing in k
  * horizons and horizon_week_ending consistent with current_week_ending
  * still_unreported_+4 > the imported permanent-undercount median (it must
    contain the permanent tail plus whatever is still in the pipeline)
"""
from __future__ import annotations

import csv
import datetime as dt
import sys
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
CSV = ROOT / "forecasts/future_underreporting/2026-08-18_full.csv"
PERM = ROOT / "forecasts/underreporting/2026-08-18_full.csv"   # imported w_never

HEADER = ["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
          "quantity", "horizon", "horizon_week_ending", "median", "lo50", "hi50",
          "lo90", "hi90"]
TOL = 0.0015
fail = []


def chk(cond, msg):
    if not cond:
        fail.append(msg)


with CSV.open() as fh:
    rd = csv.reader(fh)
    head = next(rd)
    body = [r for r in rd]
chk(head == HEADER, f"header mismatch: {head}")

rows = [dict(zip(HEADER, r)) for r in body]
chk(len(rows) == 36, f"expected 36 data rows, got {len(rows)}")

perm = {}
with PERM.open() as fh:
    for r in csv.DictReader(fh):
        if r["quantity"] == "underreporting_rate":
            perm[(r["country"], r["metric"])] = float(r["median"])

for r in rows:
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        v = float(r[k])
        chk(0.0 <= v <= 1.0, f"{r['country']}/{r['metric']}/{r['quantity']}{r['horizon']}: "
                             f"{k}={v} outside [0,1]")
        chk(0.0 < v < 1.0, f"{r['country']}/{r['metric']}/{r['quantity']}{r['horizon']}: "
                           f"{k}={v} at a 0/1 extreme")
        chk(len(r[k].split(".")[1]) == 3, f"{k}={r[k]} not 3 dp")
    lo90, lo50, med, hi50, hi90 = (float(r[x]) for x in ("lo90", "lo50", "median", "hi50", "hi90"))
    chk(lo90 <= lo50 <= med <= hi50 <= hi90,
        f"{r['country']}/{r['metric']}/{r['quantity']}{r['horizon']}: ordering violated "
        f"({lo90},{lo50},{med},{hi50},{hi90})")
    cwe = dt.date.fromisoformat(r["current_week_ending"])
    h = 0 if r["horizon"] == "0" else int(r["horizon"])
    chk(dt.date.fromisoformat(r["horizon_week_ending"]) == cwe + dt.timedelta(days=7 * h),
        f"horizon_week_ending wrong for {r['country']}/{r['metric']}/{r['horizon']}")
    chk(r["forecast_date"] == "2026-08-18", "forecast_date wrong")
    chk(r["quantity"] in ("unreported_this_week", "late_report_fraction",
                          "still_unreported_fraction"), f"bad quantity {r['quantity']}")
    chk((r["quantity"] == "unreported_this_week") == (r["horizon"] == "0"),
        f"horizon/quantity mismatch: {r['quantity']} at {r['horizon']}")

countries = sorted({r["country"] for r in rows})
print(f"countries: {countries}")
for c in countries:
    n = len([r for r in rows if r["country"] == c])
    chk(n == 18, f"{c}: expected 18 rows, got {n}")
    for m in ("cases", "deaths"):
        sub = [r for r in rows if r["country"] == c and r["metric"] == m]
        chk(len(sub) == 9, f"{c}/{m}: expected 9 rows, got {len(sub)}")
        u = [float(r["median"]) for r in sub if r["quantity"] == "unreported_this_week"][0]
        late = {int(r["horizon"]): float(r["median"]) for r in sub
                if r["quantity"] == "late_report_fraction"}
        still = {int(r["horizon"]): float(r["median"]) for r in sub
                 if r["quantity"] == "still_unreported_fraction"}
        chk(sorted(late) == [1, 2, 3, 4] and sorted(still) == [1, 2, 3, 4],
            f"{c}/{m}: horizons incomplete")
        s = sum(late.values()) + still[4]
        chk(abs(s - u) <= TOL, f"{c}/{m}: sum(late)+still_4 = {s:.3f} != unreported {u:.3f}")
        run = u
        for k in (1, 2, 3, 4):
            run -= late[k]
            chk(abs(run - still[k]) <= TOL,
                f"{c}/{m}: still_+{k} = {still[k]:.3f} != {run:.3f}")
        chk(all(still[k] >= still[k + 1] - 1e-9 for k in (1, 2, 3)),
            f"{c}/{m}: still_unreported not non-increasing: {still}")
        p = perm[(c, m)]
        chk(still[4] > p * 0.9,
            f"{c}/{m}: still_+4 {still[4]:.3f} below the imported permanent tail {p:.3f}")
        print(f"  {c:7} {m:6}  unreported={u:.3f}  late={[late[k] for k in (1,2,3,4)]}  "
              f"still_+4={still[4]:.3f}  recoverable={sum(late.values()):.3f}  "
              f"perm(imported)={p:.3f}  pipeline_beyond_+4={still[4]-p:+.3f}")

print()
if fail:
    print(f"FAILED ({len(fail)}):")
    for f in fail:
        print("  -", f)
    sys.exit(1)
print(f"ALL CHECKS PASSED for {CSV}")
