#!/usr/bin/env python3
"""
Self-check for forecasts/future_underreporting/2026-09-29_full.csv.

Verifies every constraint the task states:
  * exact header, 18 data rows, DRC only
  * metric / quantity / horizon grid complete and correct
  * horizon_week_ending == current_week_ending + 7k
  * every fraction in [0, 1], printed to 3 dp
  * quantile ordering lo90 <= lo80 <= ... <= lo10 <= median <= hi10 <= ... <= hi90
  * still_unreported non-increasing in k AND <= unreported_this_week at EVERY level
  * the two coherence identities hold approximately for the medians
  * anchor / week framing matches the daily series
"""
import csv
from datetime import date, timedelta
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
CSV = ROOT / "forecasts/future_underreporting/2026-09-29_full.csv"
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
          "horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,"
          "median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QCOLS = HEADER.split(",")[8:]
MED_TOL = 0.025          # medians need only hold the identities approximately

fails, warns = [], []


def check(cond, msg):
    (fails if not cond else []).append(msg) if not cond else None
    print(("  PASS  " if cond else "  FAIL  ") + msg)


raw = CSV.read_text().rstrip("\n").split("\n")
print("=== header and shape ===")
check(raw[0] == HEADER, "header matches the required schema exactly")
rows = list(csv.DictReader(CSV.open()))
check(len(rows) == 18, f"18 data rows (got {len(rows)})")
check({r["country"] for r in rows} == {"DRC"}, "country is DRC only")
check({r["forecast_date"] for r in rows} == {"2026-09-29"}, "forecast_date = 2026-09-29")

print("\n=== framing against the daily series ===")
cum = [(date.fromisoformat(r["date"]), r["national_cumulative_confirmed_cases"],
        r["national_cumulative_confirmed_deaths"])
       for r in csv.DictReader(DAILY.open())]
anchor = max(d for d, c, dd in cum if c or dd)
fd = date(2026, 9, 29)
cwe = fd - timedelta(days=(fd.weekday() + 1) % 7)
check({r["anchor_date"] for r in rows} == {str(anchor)},
      f"anchor_date = {anchor} (latest series date with a cumulative value)")
check({r["current_week_ending"] for r in rows} == {str(cwe)},
      f"current_week_ending = {cwe} (latest Sunday on or before forecast_date)")
ok = True
for r in rows:
    k = 0 if r["horizon"] == "0" else int(r["horizon"])
    if r["horizon_week_ending"] != str(cwe + timedelta(days=7 * k)):
        ok = False
check(ok, "horizon_week_ending = current_week_ending + 7k on every row")

print("\n=== grid completeness ===")
want = set()
for m in ("cases", "deaths"):
    want.add((m, "unreported_this_week", "0"))
    for k in range(1, 5):
        want.add((m, "late_report_fraction", f"+{k}"))
        want.add((m, "still_unreported_fraction", f"+{k}"))
got = {(r["metric"], r["quantity"], r["horizon"]) for r in rows}
check(got == want, "metric x quantity x horizon grid is exactly the 18 required cells")

print("\n=== values, ordering, range ===")
rng_ok = dp_ok = ord_ok = True
for r in rows:
    vals = [r[c] for c in QCOLS]
    for v in vals:
        if not (0.0 <= float(v) <= 1.0):
            rng_ok = False
        if len(v.split(".")[-1]) != 3:
            dp_ok = False
    f = [float(v) for v in vals]
    if any(f[i] > f[i + 1] + 1e-12 for i in range(len(f) - 1)):
        ord_ok = False
        print("    ordering breach:", r["metric"], r["quantity"], r["horizon"], f)
check(rng_ok, "every fraction is in [0, 1]")
check(dp_ok, "every fraction is printed to 3 decimal places")
check(ord_ok, "lo90 <= lo80 <= ... <= lo10 <= median <= hi10 <= ... <= hi90 on every row")

print("\n=== monotonicity of still_unreported at every quantile level ===")
idx = {(r["metric"], r["quantity"], r["horizon"]): r for r in rows}
mono_ok = cap_ok = True
for m in ("cases", "deaths"):
    u = idx[(m, "unreported_this_week", "0")]
    for c in QCOLS:
        prev = float(u[c])
        for k in range(1, 5):
            v = float(idx[(m, "still_unreported_fraction", f"+{k}")][c])
            if v > prev + 1e-9:
                mono_ok = False
                print(f"    breach {m} {c} +{k}: {v} > {prev}")
            prev = v
        if float(idx[(m, "still_unreported_fraction", "+1")][c]) > float(u[c]) + 1e-9:
            cap_ok = False
check(mono_ok, "still_unreported non-increasing in k at every quantile level")
check(cap_ok, "still_unreported <= unreported_this_week at every quantile level")

print("\n=== coherence identities on the medians (approximate by construction) ===")
for m in ("cases", "deaths"):
    u = float(idx[(m, "unreported_this_week", "0")]["median"])
    late = [float(idx[(m, "late_report_fraction", f"+{k}")]["median"]) for k in range(1, 5)]
    still = [float(idx[(m, "still_unreported_fraction", f"+{k}")]["median"]) for k in range(1, 5)]
    g = abs(sum(late) + still[3] - u)
    check(g <= MED_TOL,
          f"{m}: sum(late +1..+4) + still_+4 = {sum(late)+still[3]:.3f} vs "
          f"unreported {u:.3f}  (|gap| {g:.4f} <= {MED_TOL})")
    for k in range(1, 5):
        g = abs(u - sum(late[:k]) - still[k - 1])
        check(g <= MED_TOL,
              f"{m}: still_+{k} = unreported - sum(late<=+{k}) to {g:.4f}")

print("\n=== headline ===")
for m in ("cases", "deaths"):
    u = idx[(m, "unreported_this_week", "0")]
    print(f"  DRC {m:6s} unreported_this_week {u['median']}  "
          f"(50% {u['lo50']}-{u['hi50']}, 90% {u['lo90']}-{u['hi90']})")
    print("           late  " + " ".join(
        idx[(m, "late_report_fraction", f"+{k}")]["median"] for k in range(1, 5)))
    print("           still " + " ".join(
        idx[(m, "still_unreported_fraction", f"+{k}")]["median"] for k in range(1, 5)))

print(f"\n{'ALL CHECKS PASSED' if not fails else str(len(fails)) + ' FAILURES'}")
