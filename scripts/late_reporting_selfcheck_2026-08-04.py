#!/usr/bin/env python3
"""Self-check for forecasts/future_underreporting/2026-08-04_full.csv.

Verifies: header, row counts, horizon/week-ending grid, range [0,1],
quantile ordering, and both coherence identities.
"""
import csv
import datetime as dt
import sys
from pathlib import Path

CSV = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full/"
           "forecasts/future_underreporting/2026-08-04_full.csv")

HEADER = ["forecast_date", "anchor_date", "current_week_ending", "country",
          "metric", "quantity", "horizon", "horizon_week_ending",
          "median", "lo50", "hi50", "lo90", "hi90"]
WEEK_END = dt.date(2026, 8, 1)
fails = []


def chk(cond, msg):
    print(("  OK   " if cond else "  FAIL ") + msg)
    if not cond:
        fails.append(msg)


with CSV.open() as fh:
    rd = csv.reader(fh)
    hdr = next(rd)
    rows = [r for r in rd if r]

print("Header")
chk(hdr == HEADER, f"header matches schema exactly ({len(hdr)} cols)")

recs = [dict(zip(HEADER, r)) for r in rows]
for r in recs:
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        r[k] = float(r[k])

print("\nStructure")
countries = sorted({r["country"] for r in recs})
chk(countries == ["DRC", "Uganda"], f"countries = {countries}")
chk(len(recs) == 36, f"36 total data rows (got {len(recs)})")
for c in countries:
    sub = [r for r in recs if r["country"] == c]
    chk(len(sub) == 18, f"{c}: 18 rows")
    for m in ("cases", "deaths"):
        s2 = [r for r in sub if r["metric"] == m]
        chk(len(s2) == 9, f"{c}/{m}: 9 rows (1 + 4 + 4)")
        chk(len([r for r in s2 if r["quantity"] == "unreported_this_week"]) == 1,
            f"{c}/{m}: exactly 1 unreported_this_week row")
        chk(sorted(r["horizon"] for r in s2 if r["quantity"] == "late_report_fraction")
            == ["+1", "+2", "+3", "+4"], f"{c}/{m}: late_report horizons +1..+4")
        chk(sorted(r["horizon"] for r in s2 if r["quantity"] == "still_unreported_fraction")
            == ["+1", "+2", "+3", "+4"], f"{c}/{m}: still_unreported horizons +1..+4")

print("\nDates / grid")
chk(all(r["forecast_date"] == "2026-08-04" for r in recs), "forecast_date = 2026-08-04 on every row")
chk(all(r["current_week_ending"] == "2026-08-01" for r in recs), "current_week_ending = 2026-08-01")
anch = {r["country"]: r["anchor_date"] for r in recs}
chk(anch == {"DRC": "2026-08-02", "Uganda": "2026-07-28"}, f"anchor_date per country = {anch}")
bad = [r for r in recs
       if r["horizon_week_ending"] !=
       (WEEK_END + dt.timedelta(days=7 * (0 if r["horizon"] == "0" else int(r["horizon"])))).isoformat()]
chk(not bad, "horizon_week_ending = current_week_ending + 7*horizon on every row")
chk(all(r["horizon"] == "0" for r in recs if r["quantity"] == "unreported_this_week"),
    "unreported_this_week always at horizon 0")

print("\nRanges and quantile ordering")
chk(all(0.0 <= r[k] <= 1.0 for r in recs for k in ("median", "lo50", "hi50", "lo90", "hi90")),
    "every fraction in [0,1]")
chk(all(0.0 < r[k] < 1.0 for r in recs for k in ("median", "lo50", "hi50", "lo90", "hi90")),
    "no 0.000 / 1.000 extremes")
bad = [(r["country"], r["metric"], r["quantity"], r["horizon"]) for r in recs
       if not (r["lo90"] <= r["lo50"] <= r["median"] <= r["hi50"] <= r["hi90"])]
chk(not bad, f"lo90 <= lo50 <= median <= hi50 <= hi90 on all 36 rows{'' if not bad else f' -- {bad}'}")

print("\nCoherence identities")
for c in countries:
    for m in ("cases", "deaths"):
        sub = [r for r in recs if r["country"] == c and r["metric"] == m]
        u = next(r["median"] for r in sub if r["quantity"] == "unreported_this_week")
        late = {int(r["horizon"]): r["median"] for r in sub
                if r["quantity"] == "late_report_fraction"}
        still = {int(r["horizon"]): r["median"] for r in sub
                 if r["quantity"] == "still_unreported_fraction"}
        tot = sum(late.values()) + still[4]
        chk(abs(tot - u) <= 0.0015,
            f"{c}/{m}: sum(late +1..+4)={sum(late.values()):.3f} + still_+4={still[4]:.3f} "
            f"= {tot:.3f} vs unreported={u:.3f}")
        for k in range(1, 5):
            exp = u - sum(late[j] for j in range(1, k + 1))
            chk(abs(exp - still[k]) <= 0.0015,
                f"{c}/{m}: still_+{k} = {still[k]:.3f} vs unreported - cum.late = {exp:.3f}")
        chk(all(still[k] >= still[k + 1] - 1e-9 for k in range(1, 4)),
            f"{c}/{m}: still_unreported non-increasing "
            f"({', '.join(f'{still[k]:.3f}' for k in range(1, 5))})")
        chk(all(v >= 0 for v in late.values()), f"{c}/{m}: all late_report_fraction >= 0")

print()
if fails:
    print(f"{len(fails)} CHECK(S) FAILED")
    sys.exit(1)
print("ALL CHECKS PASSED")
