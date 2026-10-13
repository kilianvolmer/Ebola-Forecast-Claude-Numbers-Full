#!/usr/bin/env python3
"""
Self-check for forecasts/future_underreporting/2026-10-13_full.csv.

Re-derives the frame from data/processed/DRC_numerical_data_daily.csv rather than
trusting the CSV, then verifies every requirement in the task spec.
Exit status 0 iff all checks pass.
"""
import csv
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
CSV = ROOT / "forecasts/future_underreporting/2026-10-13_full.csv"
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"
FORECAST_DATE = date(2026, 10, 13)
MEDIAN_TOL = 0.025

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
          "horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,"
          "median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
         "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

fails = []


def ck(cond, msg):
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond:
        fails.append(msg)


def main():
    # ---- re-derive the frame from the series ------------------------------
    rows = list(csv.DictReader(DAILY.open()))
    dates = [date.fromisoformat(r["date"]) for r in rows
             if r["national_cumulative_confirmed_cases"] or r["national_cumulative_confirmed_deaths"]]
    anchor = max(dates)
    cwe = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
    print(f"re-derived from the series: anchor_date {anchor}, current_week_ending {cwe}")

    raw = CSV.read_text().splitlines()
    print("\n--- schema ---")
    ck(raw[0] == HEADER, "header byte-identical to the required schema")
    data = list(csv.DictReader(CSV.open()))
    ck(len(data) == 18, f"18 data rows (got {len(data)})")
    ck(all(r["country"] == "DRC" for r in data), "country = DRC on every row")
    ck(all(r["forecast_date"] == "2026-10-13" for r in data), "forecast_date = 2026-10-13")
    ck(all(r["anchor_date"] == str(anchor) for r in data),
       f"anchor_date = {anchor} on every row (re-derived, not taken from the CSV)")
    ck(all(r["current_week_ending"] == str(cwe) for r in data),
       f"current_week_ending = {cwe} on every row (re-derived)")

    print("\n--- grid completeness ---")
    want = set()
    for m in ("cases", "deaths"):
        want.add((m, "unreported_this_week", "0"))
        for k in range(1, 5):
            want.add((m, "late_report_fraction", f"+{k}"))
            want.add((m, "still_unreported_fraction", f"+{k}"))
    got = {(r["metric"], r["quantity"], r["horizon"]) for r in data}
    ck(got == want, "the 2 x (1 + 4 + 4) metric x quantity x horizon grid is exactly complete")
    ok = True
    for r in data:
        k = 0 if r["horizon"] == "0" else int(r["horizon"])
        ok &= r["horizon_week_ending"] == str(cwe + timedelta(days=7 * k))
    ck(ok, "horizon_week_ending = current_week_ending + 7k on every row")
    ck(all(r["horizon_week_ending"] in
           ("2026-10-11", "2026-10-18", "2026-10-25", "2026-11-01", "2026-11-08") for r in data),
       "horizon weeks are 2026-10-11 and the four Sundays after forecast_date")

    print("\n--- value ranges, precision and ordering ---")
    ok_rng = ok_dp = ok_ord = True
    for r in data:
        for c in QCOLS:
            v = r[c]
            ok_dp &= (len(v.split(".")[1]) == 3 if "." in v else False)
            ok_rng &= 0.0 <= float(v) <= 1.0
        vals = [float(r[c]) for c in QCOLS]
        ok_ord &= all(vals[i] <= vals[i + 1] + 1e-12 for i in range(len(vals) - 1))
    ck(ok_rng, "every fraction in [0, 1]")
    ck(ok_dp, "every fraction printed to exactly 3 decimal places")
    ck(ok_ord, "lo90 <= lo80 <= ... <= lo10 <= median <= hi10 <= ... <= hi90 on all 18 rows")

    print("\n--- coherence, per metric ---")
    for m in ("cases", "deaths"):
        g = {(r["quantity"], r["horizon"]): r for r in data if r["metric"] == m}
        u = g[("unreported_this_week", "0")]
        # still_unreported non-increasing in k and <= unreported, at EVERY level
        mono = le = True
        for c in QCOLS:
            s = [float(g[("still_unreported_fraction", f"+{k}")][c]) for k in range(1, 5)]
            mono &= all(s[i] >= s[i + 1] - 1e-12 for i in range(3))
            le &= all(x <= float(u[c]) + 1e-12 for x in s)
        ck(mono, f"{m}: still_unreported non-increasing in k at all 19 quantile levels")
        ck(le, f"{m}: still_unreported <= unreported_this_week at all 19 quantile levels")
        um = float(u["median"])
        lt = [float(g[("late_report_fraction", f"+{k}")]["median"]) for k in range(1, 5)]
        sl = [float(g[("still_unreported_fraction", f"+{k}")]["median"]) for k in range(1, 5)]
        gap = abs(sum(lt) + sl[3] - um)
        ck(gap <= MEDIAN_TOL,
           f"{m}: |sum(late +1..+4) + still_+4 - unreported| = {gap:.3f} <= {MEDIAN_TOL} "
           f"(medians; exact pathwise by construction)")
        worst = max(abs(sl[k - 1] - (um - sum(lt[:k]))) for k in range(1, 5))
        ck(worst <= MEDIAN_TOL,
           f"{m}: worst per-horizon |still_+k - (unreported - sum late<=+k)| = {worst:.3f} "
           f"<= {MEDIAN_TOL}")
        print(f"         {m}: unreported {um:.3f} (90% {float(u['lo90']):.3f}-"
              f"{float(u['hi90']):.3f}); late {lt}; still {sl}")

    print("\n" + ("ALL CHECKS PASS" if not fails else f"{len(fails)} CHECK(S) FAILED"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
