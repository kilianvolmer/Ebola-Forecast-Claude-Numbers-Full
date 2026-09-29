#!/usr/bin/env python3
"""
Independent validator for forecasts/numbers/2026-09-29_full.csv.

Re-reads the FINISHED CSV from disk (it shares no code and no state with the
generator) and re-derives the anchor independently from the in-repo series,
then checks:

  1. the header matches the required decile schema exactly, in order;
  2. exactly 16 data rows, one per metric x type x horizon, country = DRC;
  3. forecast_date / anchor_date / horizon_date / days_from_anchor are right
     (horizons = the first four Sundays strictly after forecast_date;
      days_from_anchor = horizon_date - anchor_date);
  4. every value is a non-negative integer;
  5. quantile ordering lo90 <= lo80 <= ... <= lo10 <= median <= hi10 <= ... <= hi90;
  6. cumulative >= anchor at every quantile and non-decreasing across horizons;
  7. cumulative(+1) == anchor + new(+1) at EVERY quantile;
  8. sanity: new(+1) covers the bridging interval, +2..+4 cover 7 days each.

Exit status 0 = all checks pass, 1 = at least one failure.
"""
import csv
import os
import sys
from datetime import date, timedelta

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
CSV_PATH = os.path.join(REPO, "forecasts/numbers/2026-09-29_full.csv")
SERIES = os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")
FORECAST_DATE = date(2026, 9, 29)
CUTOFF = date(2026, 9, 29)

QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
         "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70",
         "hi80", "hi90"]
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country",
          "metric", "type", "horizon", "horizon_date"] + QCOLS

fails = []
oks = []


def check(cond, msg):
    (oks if cond else fails).append(msg)


def d(s):
    y, m, dd = s.split("-")
    return date(int(y), int(m), int(dd))


# ---- independent anchor from the in-repo series --------------------------
cases, deaths = {}, {}
with open(SERIES) as f:
    for r in csv.DictReader(f):
        if r["nom"].strip() != "DRC":
            continue
        t = d(r["date"])
        if t > CUTOFF:
            continue
        if r["national_cumulative_confirmed_cases"].strip():
            cases[t] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip():
            deaths[t] = int(r["national_cumulative_confirmed_deaths"])
anchor_date = max(set(cases) | set(deaths))
ANCH = {"cases": cases[max(t for t in cases if t <= anchor_date)],
        "deaths": deaths[max(t for t in deaths if t <= anchor_date)]}
print(f"independent anchor: {anchor_date}  cases {ANCH['cases']}  deaths {ANCH['deaths']}")

# ---- expected horizons ---------------------------------------------------
sundays, t = [], FORECAST_DATE + timedelta(days=1)
while len(sundays) < 4:
    if t.weekday() == 6:
        sundays.append(t)
        t += timedelta(days=7)
    else:
        t += timedelta(days=1)
print("expected horizon dates:", [str(s) for s in sundays])

# ---- read the finished CSV ----------------------------------------------
if not os.path.exists(CSV_PATH):
    print("FAIL: %s does not exist" % CSV_PATH)
    sys.exit(1)
with open(CSV_PATH, newline="") as f:
    raw = list(csv.reader(f))
check(raw[0] == HEADER, "header matches the required decile schema exactly")
if raw[0] != HEADER:
    print("  got:      ", raw[0])
    print("  expected: ", HEADER)
body = raw[1:]
check(len(body) == 16, "exactly 16 data rows (got %d)" % len(body))

rows = [dict(zip(raw[0], r)) for r in body]
check(all(len(r) == len(HEADER) for r in body), "every row has the full column count")

# ---- 2. coverage of metric x type x horizon ------------------------------
want = {(m, ty, "+%d" % h) for m in ("cases", "deaths")
        for ty in ("new", "cumulative") for h in (1, 2, 3, 4)}
got = {(r["metric"], r["type"], r["horizon"]) for r in rows}
check(got == want, "rows cover metric x type x horizon exactly once each")
check(all(r["country"] == "DRC" for r in rows), "country is DRC on every row")
check(all(r["forecast_date"] == str(FORECAST_DATE) for r in rows),
      "forecast_date is %s on every row" % FORECAST_DATE)
check(all(r["anchor_date"] == str(anchor_date) for r in rows),
      "anchor_date matches the independently derived %s" % anchor_date)

# ---- 3. dates / spans ----------------------------------------------------
for r in rows:
    h = int(r["horizon"].lstrip("+"))
    exp_hd = sundays[h - 1]
    check(r["horizon_date"] == str(exp_hd),
          "%s %s %s horizon_date == %s" % (r["metric"], r["type"], r["horizon"], exp_hd))
    check(int(r["days_from_anchor"]) == (exp_hd - anchor_date).days,
          "%s %s %s days_from_anchor == %d"
          % (r["metric"], r["type"], r["horizon"], (exp_hd - anchor_date).days))
span1 = (sundays[0] - anchor_date).days
check(span1 != 7, "+1 is a bridging interval of %d days (not a plain week)" % span1)
for i in (1, 2, 3):
    check((sundays[i] - sundays[i - 1]).days == 7,
          "+%d covers exactly 7 days" % (i + 1))

# ---- 4/5. integers, non-negative, ordered --------------------------------
V = {}
for r in rows:
    key = (r["metric"], r["type"], r["horizon"])
    vals = []
    for c in QCOLS:
        s = r[c]
        ok_int = s.lstrip("-").isdigit()
        check(ok_int, "%s %s is an integer literal (%r)" % (key, c, s))
        v = int(s) if ok_int else -1
        check(v >= 0, "%s %s >= 0" % (key, c))
        vals.append(v)
    V[key] = vals
    check(all(vals[j] >= vals[j - 1] for j in range(1, len(vals))),
          "%s quantiles ascend lo90..hi90" % (key,))

# ---- 6. cumulative >= anchor, non-decreasing across horizons -------------
for m in ("cases", "deaths"):
    for h in (1, 2, 3, 4):
        v = V[(m, "cumulative", "+%d" % h)]
        check(all(x >= ANCH[m] for x in v),
              "%s cumulative +%d >= anchor %d at every quantile" % (m, h, ANCH[m]))
    for h in (2, 3, 4):
        a = V[(m, "cumulative", "+%d" % (h - 1))]
        b = V[(m, "cumulative", "+%d" % h)]
        check(all(y >= x for x, y in zip(a, b)),
              "%s cumulative non-decreasing +%d -> +%d at every quantile"
              % (m, h - 1, h))

# ---- 7. the +1 identity --------------------------------------------------
for m in ("cases", "deaths"):
    n1 = V[(m, "new", "+1")]
    c1 = V[(m, "cumulative", "+1")]
    bad = [(QCOLS[i], ANCH[m] + n1[i], c1[i]) for i in range(len(QCOLS))
           if ANCH[m] + n1[i] != c1[i]]
    check(not bad, "%s: cumulative(+1) == anchor + new(+1) at every quantile" % m)
    for q, exp, got_ in bad:
        print("    mismatch %s %s: anchor+new=%d  csv=%d" % (m, q, exp, got_))

# ---- report --------------------------------------------------------------
print()
for m in oks:
    print("  ok   %s" % m)
print()
if fails:
    for m in fails:
        print("  FAIL %s" % m)
    print("\n%d check(s) FAILED, %d passed" % (len(fails), len(oks)))
    sys.exit(1)
print("ALL %d CHECKS PASSED" % len(oks))

# ---- echo the table ------------------------------------------------------
print()
print("%-8s %-11s %-4s %-11s %8s %8s %8s %8s %8s"
      % ("metric", "type", "h", "date", "lo90", "lo50", "median", "hi50", "hi90"))
for m in ("cases", "deaths"):
    for ty in ("new", "cumulative"):
        for h in (1, 2, 3, 4):
            r = next(x for x in rows if (x["metric"], x["type"], x["horizon"])
                     == (m, ty, "+%d" % h))
            print("%-8s %-11s %-4s %-11s %8s %8s %8s %8s %8s"
                  % (m, ty, r["horizon"], r["horizon_date"], r["lo90"],
                     r["lo50"], r["median"], r["hi50"], r["hi90"]))
