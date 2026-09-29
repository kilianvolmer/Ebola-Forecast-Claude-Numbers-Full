#!/usr/bin/env python3
"""
Validator for forecasts/numbers/2026-09-29_full.csv.

Checks every item in the task self-check list.  Exits non-zero on failure.
Pure standard library.
"""

import csv
import datetime as dt
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CSV_PATH = os.path.join(REPO, "forecasts", "numbers", "2026-09-29_full.csv")
SERIES_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")

HEADER = (
    "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
    "horizon_date,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
    "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90"
)
QORDER = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
          "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70",
          "hi80", "hi90"]

FORECAST_DATE = "2026-09-29"
CUTOFF = dt.date(2026, 9, 29)

fails, checks = [], []


def ck(cond, msg):
    checks.append((bool(cond), msg))
    if not cond:
        fails.append(msg)


def main():
    # ---- recompute the anchor independently from the series --------------
    cases, deaths = [], []
    with open(SERIES_CSV, newline="") as fh:
        for r in csv.DictReader(fh):
            if r["nom"].strip() != "DRC":
                continue
            d = dt.date.fromisoformat(r["date"].strip())
            if d > CUTOFF:
                continue
            if r["national_cumulative_confirmed_cases"].strip():
                cases.append((d, int(r["national_cumulative_confirmed_cases"])))
            if r["national_cumulative_confirmed_deaths"].strip():
                deaths.append((d, int(r["national_cumulative_confirmed_deaths"])))
    cases.sort(); deaths.sort()
    exp_anchor = max(cases[-1][0], deaths[-1][0])
    exp_anchor_cases = [v for d, v in cases if d <= exp_anchor][-1]
    exp_anchor_deaths = [v for d, v in deaths if d <= exp_anchor][-1]

    # ---- expected horizons -----------------------------------------------
    fd = dt.date.fromisoformat(FORECAST_DATE)
    h = fd + dt.timedelta(days=1)
    while h.weekday() != 6:
        h += dt.timedelta(days=1)
    exp_hdates = [h + dt.timedelta(days=7 * i) for i in range(4)]
    exp_dfa = [(x - exp_anchor).days for x in exp_hdates]

    # ---- header -----------------------------------------------------------
    with open(CSV_PATH, newline="") as fh:
        raw = fh.read()
    lines = raw.rstrip("\n").split("\n")
    ck(lines[0] == HEADER, "header matches exactly")
    ck(len(lines) - 1 == 16, "exactly 16 data rows (got %d)" % (len(lines) - 1))

    rows = list(csv.DictReader(raw.splitlines()))
    ck(len(rows) == 16, "parsed 16 rows")

    # ---- per-row checks ----------------------------------------------------
    by = {}
    for r in rows:
        ck(r["country"] == "DRC", "country is DRC")
        ck(r["forecast_date"] == FORECAST_DATE, "forecast_date == %s" % FORECAST_DATE)
        ck(r["anchor_date"] == str(exp_anchor),
           "anchor_date == %s (row has %s)" % (exp_anchor, r["anchor_date"]))
        vals = [int(r[q]) for q in QORDER]
        ck(all(v >= 0 for v in vals),
           "all quantiles >= 0 (%s %s %s)" % (r["metric"], r["type"], r["horizon"]))
        ck(all(vals[i] <= vals[i + 1] for i in range(len(vals) - 1)),
           "quantiles ascending (%s %s %s)" % (r["metric"], r["type"], r["horizon"]))
        by[(r["metric"], r["type"], r["horizon"])] = r

    # ---- coverage of the 16 cells -----------------------------------------
    for m in ("cases", "deaths"):
        for t in ("new", "cumulative"):
            for i in range(4):
                ck(("+%d" % (i + 1)) in [k[2] for k in by if k[0] == m and k[1] == t],
                   "cell present: %s %s +%d" % (m, t, i + 1))

    # ---- horizon dates and day offsets -------------------------------------
    for i in range(4):
        hz = "+%d" % (i + 1)
        for m in ("cases", "deaths"):
            for t in ("new", "cumulative"):
                r = by[(m, t, hz)]
                ck(r["horizon_date"] == str(exp_hdates[i]),
                   "%s %s %s horizon_date == %s" % (m, t, hz, exp_hdates[i]))
                ck(int(r["days_from_anchor"]) == exp_dfa[i],
                   "%s %s %s days_from_anchor == %d" % (m, t, hz, exp_dfa[i]))

    # ---- interval structure: +1 spans the bridging interval ----------------
    ck(exp_dfa[0] == (exp_hdates[0] - exp_anchor).days,
       "+1 bridging interval is %d days" % exp_dfa[0])
    for i in (1, 2, 3):
        ck(exp_dfa[i] - exp_dfa[i - 1] == 7, "+%d covers 7 days" % (i + 1))

    # ---- cumulative coherence ----------------------------------------------
    for m, av in (("cases", exp_anchor_cases), ("deaths", exp_anchor_deaths)):
        n1 = by[(m, "new", "+1")]
        c1 = by[(m, "cumulative", "+1")]
        for q in QORDER:
            ck(int(c1[q]) == av + int(n1[q]),
               "%s +1 cumulative[%s] == anchor + new[%s] (%s vs %s)"
               % (m, q, q, c1[q], av + int(n1[q])))
        prev = None
        for i in range(4):
            r = by[(m, "cumulative", "+%d" % (i + 1))]
            for q in QORDER:
                ck(int(r[q]) >= av, "%s cum +%d [%s] >= anchor %d" % (m, i + 1, q, av))
                if prev is not None:
                    ck(int(r[q]) >= int(prev[q]),
                       "%s cum non-decreasing +%d->%d [%s]" % (m, i, i + 1, q))
            prev = r

    # ---- plausibility guards (not hard spec, but catch gross errors) -------
    for m in ("cases", "deaths"):
        for i in range(4):
            r = by[(m, "new", "+%d" % (i + 1))]
            ck(int(r["hi90"]) >= int(r["median"]) >= int(r["lo90"]),
               "%s new +%d median inside 90%% band" % (m, i + 1))
    cc = by[("cases", "cumulative", "+4")]
    dd = by[("deaths", "cumulative", "+4")]
    ck(int(dd["median"]) < int(cc["median"]),
       "cumulative deaths < cumulative cases at +4")

    # ---- report -------------------------------------------------------------
    npass = sum(1 for ok, _ in checks if ok)
    print("anchor recomputed from series : %s  cases=%d  deaths=%d"
          % (exp_anchor, exp_anchor_cases, exp_anchor_deaths))
    print("horizons                      : %s" % [str(x) for x in exp_hdates])
    print("days_from_anchor              : %s" % exp_dfa)
    print()
    print("checks passed: %d / %d" % (npass, len(checks)))
    if fails:
        print("\nFAILURES (%d):" % len(fails))
        for f in fails[:40]:
            print("  -", f)
        sys.exit(1)
    print("\nALL CHECKS PASSED")
    print()
    print("CSV contents:")
    for ln in lines:
        print("  " + ln)


if __name__ == "__main__":
    main()
