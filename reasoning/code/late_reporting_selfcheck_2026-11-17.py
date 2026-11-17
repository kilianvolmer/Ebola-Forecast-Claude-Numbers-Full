#!/usr/bin/env python3
"""
Self-check for forecasts/future_underreporting/2026-11-17_full.csv.

Re-derives the frame from data/processed/DRC_numerical_data_daily.csv (it does NOT
take the frame from the CSV under test) and verifies every requirement in the task
spec against the written file.  Exit 0 iff all checks pass.

Interpreter: /usr/bin/python3.13
"""
import csv
import hashlib
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"
CSV = ROOT / "forecasts/future_underreporting/2026-11-17_full.csv"

FORECAST_DATE = date(2026, 11, 17)
HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
          "horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,"
          "median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QCOLS = HEADER.split(",")[8:]           # lo90 ... hi90, in ascending-quantile order
MEDIAN_TOL = 0.025                      # Jensen-type quantile gap tolerance

fails, n = [], 0


def check(label, cond, detail=""):
    global n
    n += 1
    if cond:
        print(f"  PASS  {label}" + (f"   [{detail}]" if detail else ""))
    else:
        print(f"  FAIL  {label}" + (f"   [{detail}]" if detail else ""))
        fails.append(label)


# ------------------------------------------------- frame from the series ----
rows_series = {date.fromisoformat(r["date"]): r for r in csv.DictReader(DAILY.open())}
cum = sorted(d for d in rows_series
             if rows_series[d]["national_cumulative_confirmed_cases"]
             or rows_series[d]["national_cumulative_confirmed_deaths"])
anchor_date = cum[-1]
anchor_cases = int(rows_series[anchor_date]["national_cumulative_confirmed_cases"])
anchor_deaths = int(rows_series[anchor_date]["national_cumulative_confirmed_deaths"])
cwe = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
horizons = {k: cwe + timedelta(days=7 * k) for k in range(5)}
# the contract's +1..+4 = the first four Sundays strictly after forecast_date
sundays_after, d = [], FORECAST_DATE + timedelta(days=1)
while len(sundays_after) < 4:
    if d.weekday() == 6:
        sundays_after.append(d)
    d += timedelta(days=1)

print("FRAME re-derived from data/processed/DRC_numerical_data_daily.csv")
print(f"  anchor_date {anchor_date}  cases {anchor_cases}  deaths {anchor_deaths}")
print(f"  current_week_ending {cwe} ({cwe.strftime('%A')})")
print(f"  horizons +1..+4 {[str(horizons[k]) for k in range(1, 5)]}")
print()

check("anchor_date = 2026-11-14", anchor_date == date(2026, 11, 14), str(anchor_date))
check("anchor cases/deaths = 11376/5568",
      (anchor_cases, anchor_deaths) == (11376, 5568), f"{anchor_cases}/{anchor_deaths}")
check("current_week_ending = 2026-11-15 and is a Sunday <= forecast_date",
      cwe == date(2026, 11, 15) and cwe.weekday() == 6 and cwe <= FORECAST_DATE)
check("2026-11-02 verified absent from the series", date(2026, 11, 2) not in rows_series)
check("horizon_week_ending +k = current_week_ending + 7k matches the four Sundays "
      "strictly after forecast_date",
      [horizons[k] for k in range(1, 5)] == sundays_after,
      ", ".join(str(s) for s in sundays_after))

# ------------------------------------------------------------- the CSV ----
raw = CSV.read_text().splitlines()
check("header byte-identical to the required schema", raw[0] == HEADER)
data = list(csv.DictReader(CSV.open()))
check("exactly 18 data rows", len(data) == 18, str(len(data)))
check("country = DRC on every row", all(r["country"] == "DRC" for r in data))
check("forecast_date = 2026-11-17 on every row",
      all(r["forecast_date"] == "2026-11-17" for r in data))
check("anchor_date column matches the re-derived anchor",
      all(r["anchor_date"] == str(anchor_date) for r in data))
check("current_week_ending column matches the re-derived value",
      all(r["current_week_ending"] == str(cwe) for r in data))

grid = {}
for r in data:
    grid[(r["metric"], r["quantity"], r["horizon"])] = r
expected = set()
for m in ("cases", "deaths"):
    expected.add((m, "unreported_this_week", "0"))
    for k in range(1, 5):
        expected.add((m, "late_report_fraction", f"+{k}"))
        expected.add((m, "still_unreported_fraction", f"+{k}"))
check("the 2 x (1 + 4 + 4) metric x quantity x horizon grid is exactly complete",
      set(grid) == expected, f"{len(grid)} cells")

check("horizon = 0 exactly for unreported_this_week",
      all((r["horizon"] == "0") == (r["quantity"] == "unreported_this_week")
          for r in data))
ok_hwe = True
for r in data:
    k = 0 if r["horizon"] == "0" else int(r["horizon"])
    ok_hwe &= (r["horizon_week_ending"] == str(horizons[k]))
check("horizon_week_ending = current_week_ending + 7k on every row", ok_hwe)

ok_rng = ok_dp = ok_asc = True
for r in data:
    prev = -1.0
    for c in QCOLS:
        s = r[c]
        v = float(s)
        ok_dp &= (len(s.split(".")[1]) == 3)
        ok_rng &= (0.0 <= v <= 1.0)
        ok_asc &= (v >= prev - 1e-12)
        prev = v
check("every fraction in [0, 1]", ok_rng)
check("every fraction printed to exactly 3 decimal places", ok_dp)
check("lo90 <= lo80 <= ... <= lo10 <= median <= hi10 <= ... <= hi90 on all 18 rows",
      ok_asc)

# still_unreported non-increasing in k, and <= unreported_this_week, at EVERY level
ok_mono = ok_le = True
worst_mono = worst_le = 0.0
for m in ("cases", "deaths"):
    u = grid[(m, "unreported_this_week", "0")]
    for c in QCOLS:
        prev = float(u[c])
        for k in range(1, 5):
            v = float(grid[(m, "still_unreported_fraction", f"+{k}")][c])
            if v > prev + 1e-12:
                ok_mono = False
                worst_mono = max(worst_mono, v - prev)
            if v > float(u[c]) + 1e-12:
                ok_le = False
                worst_le = max(worst_le, v - float(u[c]))
            prev = v
check("still_unreported non-increasing in k at every one of the 19 quantile levels",
      ok_mono, f"worst violation {worst_mono:.4f}")
check("still_unreported_+k <= unreported_this_week at every quantile level",
      ok_le, f"worst violation {worst_le:.4f}")

# median coherence (approximate, per the task spec)
for m in ("cases", "deaths"):
    u = float(grid[(m, "unreported_this_week", "0")]["median"])
    lt = [float(grid[(m, "late_report_fraction", f"+{k}")]["median"]) for k in range(1, 5)]
    sl = [float(grid[(m, "still_unreported_fraction", f"+{k}")]["median"]) for k in range(1, 5)]
    g1 = abs(sum(lt) + sl[3] - u)
    g2 = max(abs(sl[k - 1] - (u - sum(lt[:k]))) for k in range(1, 5))
    check(f"{m}: |sum(late) + still_+4 - unreported| <= {MEDIAN_TOL} on the medians",
          g1 <= MEDIAN_TOL, f"gap {g1:.4f}")
    check(f"{m}: worst |still_+k - (unreported - sum(late<=+k))| <= {MEDIAN_TOL}",
          g2 <= MEDIAN_TOL, f"gap {g2:.4f}")

print()
print(f"CSV md5 {hashlib.md5(CSV.read_bytes()).hexdigest()}")
print(f"{n - len(fails)}/{n} checks pass")
if fails:
    print("FAILED: " + "; ".join(fails))
    sys.exit(1)
sys.exit(0)
