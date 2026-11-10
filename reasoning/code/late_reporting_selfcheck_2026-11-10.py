#!/usr/bin/env python3
"""
Self-check for forecasts/future_underreporting/2026-11-10_full.csv.

Re-derives the frame from data/processed/DRC_numerical_data_daily.csv (it does NOT
take the frame from the CSV being checked) and verifies every requirement in the
task spec.  Exit 0 iff all checks pass.

Interpreter: /usr/bin/python3.13
"""
import csv
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
CSV_PATH = ROOT / "forecasts/future_underreporting/2026-11-10_full.csv"
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"
FORECAST_DATE = date(2026, 11, 10)
MEDIAN_TOL = 0.025            # Jensen-type quantile gap tolerance on the medians

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
          "horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,"
          "median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
         "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

fails, checks = [], 0


def ok(cond, msg):
    global checks
    checks += 1
    if cond:
        print(f"  PASS  {msg}")
    else:
        print(f"  FAIL  {msg}")
        fails.append(msg)


# ---------------------------------------------------- re-derive the frame
rows_d = list(csv.DictReader(DAILY.open()))
cum = [(date.fromisoformat(r["date"]), r["national_cumulative_confirmed_cases"],
        r["national_cumulative_confirmed_deaths"]) for r in rows_d]
usable = [d for d, c, dd in cum if c or dd]
anchor_date = max(usable)
cwe = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
horizons = {k: cwe + timedelta(days=7 * k) for k in range(5)}

print(f"re-derived from the series: anchor_date {anchor_date}  current_week_ending {cwe}")
print(f"horizons +1..+4: " + "  ".join(str(horizons[k]) for k in range(1, 5)))
print()

raw = CSV_PATH.read_text()
lines = raw.rstrip("\n").split("\n")
ok(lines[0] == HEADER, "header is byte-identical to the required schema")
rows = list(csv.DictReader(CSV_PATH.open()))
ok(len(rows) == 18, f"exactly 18 data rows (got {len(rows)})")
ok(cwe.weekday() == 6 and cwe <= FORECAST_DATE,
   f"current_week_ending {cwe} is the latest Sunday on or before forecast_date")
ok(all(r["forecast_date"] == str(FORECAST_DATE) for r in rows),
   f"forecast_date = {FORECAST_DATE} on every row")
ok(all(r["anchor_date"] == str(anchor_date) for r in rows),
   f"anchor_date = {anchor_date} on every row, matching the series")
ok(all(r["current_week_ending"] == str(cwe) for r in rows),
   f"current_week_ending = {cwe} on every row, matching the series")
ok(all(r["country"] == "DRC" for r in rows), "country = DRC on every row")
ok(set(r["metric"] for r in rows) == {"cases", "deaths"}, "metrics are exactly {cases, deaths}")

# horizon grid completeness
want = set()
for m in ("cases", "deaths"):
    want.add((m, "unreported_this_week", "0"))
    for k in range(1, 5):
        want.add((m, "late_report_fraction", f"+{k}"))
        want.add((m, "still_unreported_fraction", f"+{k}"))
got = set((r["metric"], r["quantity"], r["horizon"]) for r in rows)
ok(got == want, "the 2 x (1 + 4 + 4) metric x quantity x horizon grid is exactly complete")

# horizon_week_ending
bad = [r for r in rows
       if r["horizon_week_ending"] != str(horizons[int(r["horizon"].lstrip("+"))])]
ok(not bad, "horizon_week_ending = current_week_ending + 7k on every row")
ok([str(horizons[k]) for k in range(1, 5)]
   == ["2026-11-15", "2026-11-22", "2026-11-29", "2026-12-06"],
   "+1..+4 are the four Sundays strictly after forecast_date")

# values in [0,1], 3 dp, ascending
bad_range, bad_dp, bad_order = [], [], []
for r in rows:
    vals = []
    for c in QCOLS:
        s = r[c]
        if len(s.split(".")[-1]) != 3 or "." not in s:
            bad_dp.append((r["metric"], r["quantity"], r["horizon"], c, s))
        v = float(s)
        if not (0.0 <= v <= 1.0):
            bad_range.append((r["metric"], r["quantity"], r["horizon"], c, s))
        vals.append(v)
    if any(vals[i] > vals[i + 1] + 1e-12 for i in range(len(vals) - 1)):
        bad_order.append((r["metric"], r["quantity"], r["horizon"]))
ok(not bad_range, "every fraction is in [0, 1]")
ok(not bad_dp, "every fraction is printed to exactly 3 decimal places")
ok(not bad_order, "lo90 <= lo80 <= ... <= lo10 <= median <= hi10 <= ... <= hi90 on all 18 rows")

# still_unreported monotone in k and <= unreported, at EVERY quantile level
idx = {(r["metric"], r["quantity"], r["horizon"]): r for r in rows}
mono, bounded = [], []
for m in ("cases", "deaths"):
    unrep = idx[(m, "unreported_this_week", "0")]
    for c in QCOLS:
        prev = None
        for k in range(1, 5):
            v = float(idx[(m, "still_unreported_fraction", f"+{k}")][c])
            if prev is not None and v > prev + 1e-12:
                mono.append((m, c, k))
            if v > float(unrep[c]) + 1e-12:
                bounded.append((m, c, k))
            prev = v
ok(not mono, "still_unreported is non-increasing in k at every one of the 19 quantile levels")
ok(not bounded, "still_unreported_+k <= unreported_this_week at every quantile level")

# median coherence (approximate: quantiles do not add)
print()
for m in ("cases", "deaths"):
    u = float(idx[(m, "unreported_this_week", "0")]["median"])
    lt = [float(idx[(m, "late_report_fraction", f"+{k}")]["median"]) for k in range(1, 5)]
    sl = [float(idx[(m, "still_unreported_fraction", f"+{k}")]["median"]) for k in range(1, 5)]
    gap = abs(sum(lt) + sl[3] - u)
    ok(gap <= MEDIAN_TOL,
       f"{m}: |sum(late +1..+4) + still_+4 - unreported| = {gap:.4f} <= {MEDIAN_TOL}")
    worst = max(abs(sl[k - 1] - (u - sum(lt[:k]))) for k in range(1, 5))
    ok(worst <= MEDIAN_TOL,
       f"{m}: worst per-horizon |still_+k - (unreported - sum_j<=k late_+j)| = "
       f"{worst:.4f} <= {MEDIAN_TOL}")

# the run contract handed to this run, re-asserted against the series-derived frame
print()
ok(str(anchor_date) == "2026-11-07",
   "anchor_date re-derived from the series is 2026-11-07, as the run contract states")
ok(str(cwe) == "2026-11-08",
   "current_week_ending re-derived from the series is 2026-11-08 (Mon 11-02 .. Sun 11-08)")
anchor_row = [r for r in rows_d if r["date"] == str(anchor_date)][0]
ok(anchor_row["national_cumulative_confirmed_cases"] == "10920"
   and anchor_row["national_cumulative_confirmed_deaths"] == "5323",
   "the anchor row carries cumulative 10920 cases / 5323 deaths")
ok(not any(r["date"] == "2026-11-02" for r in rows_d),
   "the 2026-11-02 row really is absent from the series (the gap this run documents)")

print()
print(f"{checks - len(fails)}/{checks} checks passed")
if fails:
    print("FAILURES:")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("ALL CHECKS PASS")
sys.exit(0)
