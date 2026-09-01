#!/usr/bin/env python3
"""Self-check for forecasts/future_underreporting/2026-09-01_full.csv.

Verifies, per (country, metric):
  * header matches the required schema exactly
  * 18 rows per country (9 per metric = 1 + 4 + 4), 36 total
  * every fraction in [0, 1] and away from the 0.000 / 1.000 extremes
  * ordering lo90 <= lo50 <= median <= hi50 <= hi90 on every row
  * unreported_this_week ~= sum_k late_report_+k + still_unreported_+4
  * still_unreported_+k = unreported_this_week - sum_{j<=k} late_report_+j
  * still_unreported non-increasing in k
  * horizons and horizon_week_ending consistent with current_week_ending
  * the bridge still_unreported_+4 >= the permanent undercount imported from
    forecasts/underreporting/2026-09-01_full.csv
"""
import csv
import datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
CSVP = ROOT / "forecasts/future_underreporting/2026-09-01_full.csv"
PERM = ROOT / "forecasts/underreporting/2026-09-01_full.csv"

HEADER = ["forecast_date", "anchor_date", "current_week_ending", "country",
          "metric", "quantity", "horizon", "horizon_week_ending",
          "median", "lo50", "hi50", "lo90", "hi90"]
TOL = 0.0015
fails = []


def chk(cond, msg):
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond:
        fails.append(msg)


with CSVP.open() as fh:
    rdr = csv.reader(fh)
    head = next(rdr)
    rows = [dict(zip(head, r)) for r in rdr]

print(f"file: {CSVP}")
chk(head == HEADER, f"header matches schema ({len(head)} columns)")
chk(len(rows) == 36, f"36 data rows (found {len(rows)})")

perm = {}
with PERM.open() as fh:
    for r in csv.DictReader(fh):
        if r["quantity"] == "underreporting_rate":
            perm[(r["country"], r["metric"])] = float(r["median"])

for c in ("DRC", "Uganda"):
    n = sum(1 for r in rows if r["country"] == c)
    chk(n == 18, f"{c}: 18 rows (found {n})")

cwe = dt.date.fromisoformat(rows[0]["current_week_ending"])
chk(cwe == dt.date(2026, 8, 29), f"current_week_ending = {cwe} (Saturday: {cwe.weekday() == 5})")
chk(all(r["forecast_date"] == "2026-09-01" for r in rows), "forecast_date = 2026-09-01 on every row")
chk(all(r["current_week_ending"] == "2026-08-29" for r in rows),
    "current_week_ending identical on every row")

# per-row numeric checks
bad_range = bad_order = bad_extreme = bad_week = 0
for r in rows:
    v = {k: float(r[k]) for k in ("median", "lo50", "hi50", "lo90", "hi90")}
    if not all(0.0 <= x <= 1.0 for x in v.values()):
        bad_range += 1
    if not (v["lo90"] <= v["lo50"] <= v["median"] <= v["hi50"] <= v["hi90"]):
        bad_order += 1
    if any(x <= 0.0 or x >= 1.0 for x in v.values()):
        bad_extreme += 1
    k = 0 if r["horizon"] == "0" else int(r["horizon"])
    if dt.date.fromisoformat(r["horizon_week_ending"]) != cwe + dt.timedelta(days=7 * k):
        bad_week += 1
chk(bad_range == 0, f"every fraction in [0,1] ({bad_range} violations)")
chk(bad_order == 0, f"lo90 <= lo50 <= median <= hi50 <= hi90 ({bad_order} violations)")
chk(bad_extreme == 0, f"no 0.000 / 1.000 extremes ({bad_extreme} violations)")
chk(bad_week == 0, f"horizon_week_ending = current_week_ending + 7k ({bad_week} violations)")

# quantity / horizon grid
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        sub = [r for r in rows if r["country"] == c and r["metric"] == m]
        got = sorted((r["quantity"], r["horizon"]) for r in sub)
        want = sorted([("unreported_this_week", "0")]
                      + [("late_report_fraction", f"+{k}") for k in range(1, 5)]
                      + [("still_unreported_fraction", f"+{k}") for k in range(1, 5)])
        chk(got == want, f"{c}/{m}: quantity x horizon grid complete (9 rows)")

# coherence
print("\ncoherence identities (medians):")
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        sub = {(r["quantity"], r["horizon"]): float(r["median"])
               for r in rows if r["country"] == c and r["metric"] == m}
        u = sub[("unreported_this_week", "0")]
        late = [sub[("late_report_fraction", f"+{k}")] for k in range(1, 5)]
        still = [sub[("still_unreported_fraction", f"+{k}")] for k in range(1, 5)]
        s = sum(late) + still[3]
        chk(abs(s - u) <= TOL,
            f"{c}/{m}: sum(late)+still_+4 = {s:.3f} vs unreported {u:.3f} "
            f"(|diff| {abs(s-u):.4f})")
        ok = all(abs(still[k - 1] - (u - sum(late[:k]))) <= TOL for k in range(1, 5))
        chk(ok, f"{c}/{m}: still_+k = unreported - cumsum(late) for k = 1..4")
        chk(all(still[i] >= still[i + 1] - 1e-9 for i in range(3)),
            f"{c}/{m}: still_unreported non-increasing "
            f"({still[0]:.3f} >= {still[1]:.3f} >= {still[2]:.3f} >= {still[3]:.3f})")
        chk(still[3] >= perm[(c, m)] - TOL,
            f"{c}/{m}: bridge still_+4 {still[3]:.3f} >= permanent undercount "
            f"{perm[(c, m)]:.3f} (pipeline beyond +4 = {still[3]-perm[(c,m)]:+.3f})")

# anchors
print("\nanchors:")
for c in ("DRC", "Uganda"):
    a = {r["anchor_date"] for r in rows if r["country"] == c}
    chk(len(a) == 1, f"{c}: single anchor_date {a}")

print("\n" + ("ALL CHECKS PASSED" if not fails else f"{len(fails)} CHECK(S) FAILED"))
for f in fails:
    print("  - " + f)
raise SystemExit(1 if fails else 0)
