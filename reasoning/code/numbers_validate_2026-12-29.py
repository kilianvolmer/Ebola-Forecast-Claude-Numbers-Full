#!/usr/bin/env python3
"""INDEPENDENT SELF-CHECK of forecasts/numbers/2026-12-29_full.csv.

Deliberately does NOT import numbers_model_2026-12-29.py: it re-derives the anchor, the horizon
dates, the window lengths and days_from_anchor straight from
data/processed/DRC_numerical_data_daily.csv, then tests every condition the task specification
puts on the CSV.  Exits non-zero on any failure.
"""
import csv, sys, datetime as dt
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
CSV = REPO / "forecasts/numbers/2026-12-29_full.csv"
FORECAST_DATE = dt.date(2026, 12, 29)
CUTOFF = dt.date(2026, 12, 29)

HDR = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
       "lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
       "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
LADDER = HDR.split(",")[8:]

ok = fail = 0
def check(cond, msg):
    global ok, fail
    if cond:
        ok += 1
    else:
        fail += 1
        print("FAIL:", msg)

# ---- re-derive the frame from the series ---------------------------------------------------
cases, deaths = {}, {}
for r in csv.DictReader(SERIES.open()):
    if r["nom"] != "DRC":
        continue
    d = dt.date.fromisoformat(r["date"])
    if d > CUTOFF:
        continue
    if r["national_cumulative_confirmed_cases"].strip():
        cases[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"].strip():
        deaths[d] = int(r["national_cumulative_confirmed_deaths"])
anchor = max(max(cases), max(deaths))
anchor_val = {"cases": cases[max(d for d in cases if d <= anchor)],
              "deaths": deaths[max(d for d in deaths if d <= anchor)]}
hs, d = [], FORECAST_DATE + dt.timedelta(days=1)
while len(hs) < 4:
    if d.weekday() == 6:
        hs.append(d)
    d += dt.timedelta(days=1)
print("re-derived anchor %s  cases %d  deaths %d" % (anchor, anchor_val["cases"], anchor_val["deaths"]))
print("re-derived horizons", [(str(h), (h - anchor).days) for h in hs])
check(anchor == dt.date(2026, 12, 25), "anchor date")
check(anchor_val == {"cases": 14001, "deaths": 7066}, "anchor values")
check([str(h) for h in hs] == ["2027-01-03", "2027-01-10", "2027-01-17", "2027-01-24"], "horizons")
check([(h - anchor).days for h in hs] == [9, 16, 23, 30], "days_from_anchor")
for _d in (dt.date(2026, 12, 26), dt.date(2026, 12, 27)):
    check(_d not in cases and _d not in deaths, "%s carries no confirmed counts" % _d)
check(dt.date(2026, 12, 19) in cases and cases[dt.date(2026, 12, 19)] == 13637,
      "2026-12-19, blank at the 2026-12-22 sync, has since been filled (13637)")

raw = CSV.read_text().splitlines()
check(raw[0] == HDR, "header matches exactly")
rows = list(csv.DictReader(CSV.open()))
check(len(rows) == 16, "16 rows, got %d" % len(rows))

seen = set()
by = {}
for r in rows:
    key = (r["metric"], r["type"], r["horizon"])
    check(key not in seen, "duplicate row %s" % (key,))
    seen.add(key); by[key] = r
    check(r["forecast_date"] == "2026-12-29", "forecast_date")
    check(r["anchor_date"] == "2026-12-25", "anchor_date")
    check(r["country"] == "DRC", "country")
    check(r["metric"] in ("cases", "deaths"), "metric")
    check(r["type"] in ("new", "cumulative"), "type")
    k = int(r["horizon"][1:])
    check(1 <= k <= 4, "horizon label")
    check(r["horizon_date"] == str(hs[k - 1]), "horizon_date for %s" % r["horizon"])
    check(int(r["days_from_anchor"]) == (hs[k - 1] - anchor).days, "days_from_anchor row")
    vals = [r[q] for q in LADDER]
    check(all(v.lstrip("-").isdigit() for v in vals), "all integers %s" % (key,))
    iv = [int(v) for v in vals]
    check(all(v >= 0 for v in iv), "non-negative %s" % (key,))
    check(all(iv[i] <= iv[i + 1] for i in range(len(iv) - 1)), "ascending ladder %s" % (key,))
check(len(seen) == 16, "16 distinct metric x type x horizon combinations")
for m in ("cases", "deaths"):
    for t in ("new", "cumulative"):
        for k in range(1, 5):
            check((m, t, "+%d" % k) in seen, "missing row %s %s +%d" % (m, t, k))

# window lengths: +1 bridges anchor -> first Sunday, +2..+4 are exactly 7 days
check((hs[0] - anchor).days == 9, "+1 bridging window is 9 days")
for k in range(1, 4):
    check((hs[k] - hs[k - 1]).days == 7, "+%d window is 7 days" % (k + 1))

# cumulative coherence
for m in ("cases", "deaths"):
    base = anchor_val[m]
    for q in LADDER:
        c1 = int(by[(m, "cumulative", "+1")][q]); n1 = int(by[(m, "new", "+1")][q])
        check(c1 == base + n1, "+1 cumulative = anchor + new at %s (%s)" % (q, m))
        prev = None
        for k in range(1, 5):
            c = int(by[(m, "cumulative", "+%d" % k)][q])
            check(c >= base, "cumulative >= anchor at %s +%d (%s)" % (q, k, m))
            if prev is not None:
                check(c >= prev, "cumulative non-decreasing across horizons at %s (%s)" % (q, m))
            prev = c
    # medians of cumulative must be consistent with a positive increment path
    for k in range(2, 5):
        check(int(by[(m, "cumulative", "+%d" % k)]["median"])
              >= int(by[(m, "cumulative", "+%d" % (k - 1))]["median"]), "median cum rises (%s)" % m)

# sanity: medians plausible against the trailing rate (not a spec condition, a tripwire)
for m, s in (("cases", cases), ("deaths", deaths)):
    lo = max(d for d in s if d <= anchor - dt.timedelta(days=28))
    rate28 = (s[anchor] - s[lo]) / (anchor - lo).days
    for k in range(1, 5):
        span = (hs[0] - anchor).days if k == 1 else 7
        med = int(by[(m, "new", "+%d" % k)]["median"])
        check(0.4 * rate28 * span <= med <= 2.0 * rate28 * span,
              "tripwire: %s +%d median %d vs 28-day rate implies %.0f" % (m, k, med, rate28 * span))

print("\n%d checks passed, %d failed" % (ok, fail))
sys.exit(1 if fail else 0)
