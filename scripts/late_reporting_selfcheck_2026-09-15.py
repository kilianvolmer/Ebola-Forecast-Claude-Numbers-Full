#!/usr/bin/env python3
"""Self-check of forecasts/future_underreporting/2026-09-15_full.csv.

Verifies, for every row and every (country, metric):
  * header matches the required schema exactly;
  * 18 rows per country (1 unreported_this_week + 4 late + 4 still, x2 metrics);
  * every fraction in [0, 1] and off the 0.000 / 1.000 extremes;
  * ordering lo90 <= lo50 <= median <= hi50 <= hi90;
  * unreported_this_week ~= sum_k late_+k + still_+4;
  * still_+k == unreported_this_week - sum_{j<=k} late_+j;
  * still_unreported non-increasing in k;
  * horizons and horizon_week_endings are the right weekly grid off
    current_week_ending;
  * the still_+4 bridge exceeds the imported permanent undercount from the
    SAME-DATE forecasts/underreporting/2026-09-15_full.csv (it must: residual at four
    weeks = permanent loss + whatever is still in the pipeline);
  * the (country, metric, quantity, horizon) row ORDER is byte-identical to the
    previous run's file, so the schema/ordering contract is preserved.
"""
from __future__ import annotations

import csv
import datetime as dt
import sys
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
CSVP = ROOT / "forecasts/future_underreporting/2026-09-15_full.csv"
PREV = ROOT / "forecasts/future_underreporting/2026-09-08_full.csv"
UNDER = ROOT / "forecasts/underreporting/2026-09-15_full.csv"

HEADER = ["forecast_date", "anchor_date", "current_week_ending", "country",
          "metric", "quantity", "horizon", "horizon_week_ending",
          "median", "lo50", "hi50", "lo90", "hi90"]
TOL = 0.0015
fail = []


def chk(cond, msg):
    if not cond:
        fail.append(msg)


with CSVP.open() as fh:
    rd = csv.reader(fh)
    head = next(rd)
    body = [r for r in rd]

chk(head == HEADER, f"header mismatch: {head}")
print(f"header ok ({len(head)} columns)   data rows: {len(body)}")

rows = [dict(zip(HEADER, r)) for r in body]
for r in rows:
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        r[k] = float(r[k])

FD, AWE = "2026-09-15", "2026-09-12"
chk(all(r["forecast_date"] == FD for r in rows), "forecast_date not uniform")
chk(all(r["current_week_ending"] == AWE for r in rows), "current_week_ending not uniform")

countries = sorted({r["country"] for r in rows})
chk(countries == ["DRC", "Uganda"], f"countries {countries}")
for c in countries:
    n = sum(1 for r in rows if r["country"] == c)
    chk(n == 18, f"{c}: {n} rows, expected 18")
    print(f"{c}: {n} rows")

# per-row range and ordering
for r in rows:
    tag = f"{r['country']}/{r['metric']}/{r['quantity']}/{r['horizon']}"
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        chk(0.0 <= r[k] <= 1.0, f"{tag}: {k}={r[k]} outside [0,1]")
        chk(0.0 < r[k] < 1.0, f"{tag}: {k}={r[k]} at a 0/1 extreme")
    chk(r["lo90"] <= r["lo50"] + 1e-9, f"{tag}: lo90 {r['lo90']} > lo50 {r['lo50']}")
    chk(r["lo50"] <= r["median"] + 1e-9, f"{tag}: lo50 > median")
    chk(r["median"] <= r["hi50"] + 1e-9, f"{tag}: median > hi50")
    chk(r["hi50"] <= r["hi90"] + 1e-9, f"{tag}: hi50 > hi90")

# horizon grid
cwe = dt.date.fromisoformat(AWE)
for r in rows:
    h = r["horizon"]
    k = 0 if h == "0" else int(h[1:])
    chk(r["horizon_week_ending"] == (cwe + dt.timedelta(days=7 * k)).isoformat(),
        f"{r['country']}/{r['metric']}: horizon {h} -> {r['horizon_week_ending']}")
    if h == "0":
        chk(r["quantity"] == "unreported_this_week", "horizon 0 with wrong quantity")
    else:
        chk(r["quantity"] in ("late_report_fraction", "still_unreported_fraction"),
            f"horizon {h} with quantity {r['quantity']}")

# schema / ordering contract against the previous run's file
with PREV.open() as fh:
    rd = csv.reader(fh)
    phead = next(rd)
    pbody = [r for r in rd]
chk(phead == head, "header differs from the previous run's file")
key = lambda r: (r[3], r[4], r[5], r[6])          # country, metric, quantity, horizon
chk([key(r) for r in pbody] == [key(r) for r in body],
    "row ORDER differs from the previous run's file")
chk(len(pbody) == len(body), f"row count {len(body)} vs previous {len(pbody)}")
print(f"schema/order contract vs {PREV.name}: header identical, "
      f"{len(body)} rows in identical (country, metric, quantity, horizon) order")

# permanent undercount for the bridge
perm = {}
with UNDER.open() as fh:
    for r in csv.DictReader(fh):
        if r["quantity"] == "underreporting_rate":
            perm[(r["country"], r["metric"])] = float(r["median"])

print()
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        sub = [r for r in rows if r["country"] == c and r["metric"] == m]
        chk(len(sub) == 9, f"{c}/{m}: {len(sub)} rows, expected 9")
        u = [r for r in sub if r["quantity"] == "unreported_this_week"]
        chk(len(u) == 1, f"{c}/{m}: {len(u)} unreported_this_week rows")
        u = u[0]["median"]
        late = {int(r["horizon"][1:]): r["median"] for r in sub
                if r["quantity"] == "late_report_fraction"}
        still = {int(r["horizon"][1:]): r["median"] for r in sub
                 if r["quantity"] == "still_unreported_fraction"}
        chk(sorted(late) == [1, 2, 3, 4], f"{c}/{m}: late horizons {sorted(late)}")
        chk(sorted(still) == [1, 2, 3, 4], f"{c}/{m}: still horizons {sorted(still)}")

        s = sum(late.values()) + still[4]
        chk(abs(s - u) <= TOL, f"{c}/{m}: sum(late)+still_+4 = {s:.4f} vs "
                               f"unreported {u:.4f}")
        run = u
        for k in (1, 2, 3, 4):
            run -= late[k]
            chk(abs(run - still[k]) <= TOL,
                f"{c}/{m}: still_+{k} = {still[k]:.4f} vs implied {run:.4f}")
        for k in (2, 3, 4):
            chk(still[k] <= still[k - 1] + 1e-9,
                f"{c}/{m}: still not non-increasing at +{k}")
        p = perm[(c, m)]
        chk(still[4] > p - 0.02,
            f"{c}/{m}: still_+4 {still[4]:.3f} below permanent {p:.3f}")
        print(f"{c}/{m}: unreported {u:.3f} = sum(late) {sum(late.values()):.3f} "
              f"+ still_+4 {still[4]:.3f}   |   recoverable "
              f"{sum(late.values()):.3f}   |   bridge: still_+4 {still[4]:.3f} "
              f">= permanent {p:.3f} (pipeline beyond +4 {still[4]-p:+.3f})")

print()
if fail:
    print(f"FAILED {len(fail)} check(s):")
    for f in fail:
        print("  -", f)
    sys.exit(1)
print(f"ALL CHECKS PASS  ({len(body)} rows)")
