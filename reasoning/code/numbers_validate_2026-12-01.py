#!/usr/bin/env python3.13
"""Independent self-check of forecasts/numbers/2026-12-01_full.csv.

Deliberately does NOT import the model: it re-derives the anchor, the horizons and the window
lengths straight from data/processed/DRC_numerical_data_daily.csv and tests every condition in
the specification against the shipped CSV.  Prints PASS/FAIL per check and a final count.
"""
import csv, datetime as dt, sys
from pathlib import Path

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
CSVP = REPO / "forecasts/numbers/2026-12-01_full.csv"
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
FORECAST_DATE = dt.date(2026, 12, 1)
CUTOFF = dt.date(2026, 12, 1)

fails, checks = [], 0
def ck(cond, msg):
    global checks
    checks += 1
    if not cond:
        fails.append(msg)

# ---- re-derive the frame from the raw series --------------------------------------------------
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
A = {"cases": cases[max(d for d in cases if d <= anchor)],
     "deaths": deaths[max(d for d in deaths if d <= anchor)]}
hs, d = [], FORECAST_DATE + dt.timedelta(days=1)
while len(hs) < 4:
    if d.weekday() == 6:
        hs.append(d); d += dt.timedelta(days=7)
    else:
        d += dt.timedelta(days=1)
print("re-derived anchor", anchor, A, "horizons", [str(h) for h in hs])

EXP_HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
              "horizon_date,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
              "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QCOLS = EXP_HEADER.split(",")[8:]

raw = CSVP.read_text().splitlines()
ck(raw[0] == EXP_HEADER, f"header mismatch:\n got {raw[0]}\n exp {EXP_HEADER}")
ck(len(raw) == 17, f"expected 17 lines (header + 16 rows), got {len(raw)}")

rows = list(csv.DictReader(CSVP.open()))
ck(len(rows) == 16, f"expected 16 rows, got {len(rows)}")

seen = set()
by_key = {}
for r in rows:
    ck(r["forecast_date"] == "2026-12-01", "forecast_date wrong in " + str(r))
    ck(r["anchor_date"] == anchor.isoformat(), "anchor_date wrong in " + str(r))
    ck(r["country"] == "DRC", "country must be DRC")
    ck(r["metric"] in ("cases", "deaths"), "bad metric")
    ck(r["type"] in ("new", "cumulative"), "bad type")
    ck(r["horizon"] in ("+1", "+2", "+3", "+4"), "bad horizon")
    k = int(r["horizon"][1:]) - 1
    ck(r["horizon_date"] == hs[k].isoformat(),
       f"horizon_date {r['horizon_date']} != {hs[k]}")
    ck(int(r["days_from_anchor"]) == (hs[k] - anchor).days,
       f"days_from_anchor {r['days_from_anchor']} != {(hs[k]-anchor).days}")
    key = (r["metric"], r["type"], r["horizon"])
    ck(key not in seen, f"duplicate row {key}")
    seen.add(key)
    v = [int(r[c]) for c in QCOLS]
    ck(all(x >= 0 for x in v), f"negative value in {key}")
    ck(all(float(r[c]).is_integer() for c in QCOLS), f"non-integer in {key}")
    ck(all(v[i] <= v[i + 1] for i in range(len(v) - 1)),
       f"quantile ladder not ascending in {key}: {v}")
    by_key[key] = v

ck(len(seen) == 16, "the 16 metric x type x horizon combinations are not all present")
for m in ("cases", "deaths"):
    for t in ("new", "cumulative"):
        for h in ("+1", "+2", "+3", "+4"):
            ck((m, t, h) in by_key, f"missing row {(m, t, h)}")

# ---- window lengths ---------------------------------------------------------------------------
ck((hs[0] - anchor).days == 7, "the +1 bridging interval should be 7 days at this anchor")
for k in range(1, 4):
    ck((hs[k] - hs[k - 1]).days == 7, f"+{k+1} window is not 7 days")

# ---- cumulative coherence ---------------------------------------------------------------------
for m in ("cases", "deaths"):
    n1 = by_key[(m, "new", "+1")]
    c1 = by_key[(m, "cumulative", "+1")]
    for i in range(19):
        ck(c1[i] == A[m] + n1[i],
           f"{m}: +1 cumulative q{i} = {c1[i]} != anchor {A[m]} + new {n1[i]}")
    prev = None
    for h in ("+1", "+2", "+3", "+4"):
        c = by_key[(m, "cumulative", h)]
        ck(all(x >= A[m] for x in c), f"{m} {h}: a cumulative quantile is below the anchor")
        if prev is not None:
            ck(all(c[i] >= prev[i] for i in range(19)),
               f"{m}: cumulative quantiles not non-decreasing from the previous horizon at {h}")
        prev = c

# ---- medians are plausible against the series -------------------------------------------------
last7_c = cases[anchor] - cases[anchor - dt.timedelta(days=7)]
last7_d = deaths[anchor] - deaths[anchor - dt.timedelta(days=7)]
for m, obs in (("cases", last7_c), ("deaths", last7_d)):
    med = by_key[(m, "new", "+1")][9]
    ck(0.5 * obs < med < 2.0 * obs,
       f"{m}: +1 median {med} is implausible against the last observed week {obs}")

print(f"\n{checks} checks, {len(fails)} failures")
for f in fails:
    print("FAIL:", f)
sys.exit(1 if fails else 0)
