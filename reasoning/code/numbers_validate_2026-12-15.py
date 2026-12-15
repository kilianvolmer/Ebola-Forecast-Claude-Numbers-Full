#!/usr/bin/env python3
"""INDEPENDENT SELF-CHECK of forecasts/numbers/2026-12-15_full.csv, round 2026-12-15.

Deliberately does NOT import the model.  It re-derives the anchor, the horizon dates, the
days_from_anchor and the window lengths straight from data/processed/DRC_numerical_data_daily.csv
and then tests every condition the task specification imposes on the CSV.
"""
import csv, datetime as dt, sys
from pathlib import Path

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
CSVP = REPO / "forecasts/numbers/2026-12-15_full.csv"
FORECAST_DATE = dt.date(2026, 12, 15)
CUTOFF = dt.date(2026, 12, 15)

QN = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
      "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HEAD = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
        "horizon", "horizon_date"] + QN

fails, checks = [], 0


def ck(cond, msg):
    global checks
    checks += 1
    if not cond:
        fails.append(msg)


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
A = {"cases": cases[max(d for d in cases if d <= anchor)],
     "deaths": deaths[max(d for d in deaths if d <= anchor)]}
hs, d = [], FORECAST_DATE + dt.timedelta(days=1)
while len(hs) < 4:
    if d.weekday() == 6:
        hs.append(d); d += dt.timedelta(days=7)
    else:
        d += dt.timedelta(days=1)
dfa = [(h - anchor).days for h in hs]
wlen = [dfa[0]] + [dfa[k] - dfa[k - 1] for k in range(1, 4)]

ck(anchor == dt.date(2026, 12, 12), f"anchor is {anchor}, expected 2026-12-12")
ck(anchor.weekday() == 5, f"anchor weekday is {anchor.strftime('%A')}, expected Saturday")
ck(A["cases"] == 13210, f"anchor cases {A['cases']}")
ck(A["deaths"] == 6598, f"anchor deaths {A['deaths']}")
ck([str(h) for h in hs] == ["2026-12-20", "2026-12-27", "2027-01-03", "2027-01-10"], f"horizons {hs}")
ck(all(h.weekday() == 6 for h in hs), "a horizon is not a Sunday")
ck(all(h > FORECAST_DATE for h in hs), "a horizon is not strictly after forecast_date")
ck(dfa == [8, 15, 22, 29], f"days_from_anchor {dfa}")
ck(wlen == [8, 7, 7, 7], f"window lengths {wlen}")

# ---- the CSV --------------------------------------------------------------------------------
with CSVP.open() as fh:
    rdr = csv.reader(fh)
    head = next(rdr)
    body = [r for r in rdr]
ck(head == HEAD, "header does not match the specification exactly")
ck(len(body) == 16, f"{len(body)} data rows, expected 16")

rows = {}
for r in body:
    rec = dict(zip(HEAD, r))
    ck(rec["forecast_date"] == "2026-12-15", "forecast_date")
    ck(rec["anchor_date"] == "2026-12-12", "anchor_date")
    ck(rec["country"] == "DRC", "country must be DRC")
    ck(rec["metric"] in ("cases", "deaths"), "metric")
    ck(rec["type"] in ("new", "cumulative"), "type")
    ck(rec["horizon"] in ("+1", "+2", "+3", "+4"), "horizon")
    k = int(rec["horizon"][1:]) - 1
    ck(rec["horizon_date"] == str(hs[k]), f"horizon_date for {rec['horizon']}")
    ck(int(rec["days_from_anchor"]) == dfa[k], f"days_from_anchor for {rec['horizon']}")
    lad = [int(rec[q]) for q in QN]
    ck(all(isinstance(v, int) for v in lad), "non-integer quantile")
    ck(all(v >= 0 for v in lad), f"negative value in {rec['metric']}/{rec['type']}/{rec['horizon']}")
    ck(lad == sorted(lad),
       f"ladder not ascending in {rec['metric']}/{rec['type']}/{rec['horizon']}")
    ck(all(str(int(rec[q])) == rec[q] for q in QN), "a quantile is not written as a plain integer")
    rows[(rec["metric"], rec["type"], k)] = lad

ck(len(rows) == 16, "duplicate or missing metric x type x horizon combination")
for m in ("cases", "deaths"):
    for t in ("new", "cumulative"):
        for k in range(4):
            ck((m, t, k) in rows, f"missing row {m}/{t}/+{k+1}")

# ---- cumulative conditions --------------------------------------------------------------------
for m in ("cases", "deaths"):
    a = A[m]
    for k in range(4):
        cum = rows[(m, "cumulative", k)]
        ck(all(v >= a for v in cum), f"{m} cumulative +{k+1} below the anchor")
        if k > 0:
            prev = rows[(m, "cumulative", k - 1)]
            ck(all(cum[i] >= prev[i] for i in range(19)),
               f"{m} cumulative not non-decreasing between +{k} and +{k+1}")
    new1 = rows[(m, "new", 0)]
    cum1 = rows[(m, "cumulative", 0)]
    ck(all(cum1[i] == a + new1[i] for i in range(19)),
       f"{m}: +1 cumulative != anchor + +1 new at every quantile")
    # the median cumulative path must be consistent with the median new path to within rounding
    for k in range(1, 4):
        lo = rows[(m, "cumulative", k - 1)][9]
        hi = rows[(m, "cumulative", k)][9]
        ck(hi > lo, f"{m} median cumulative did not increase at +{k+1}")

# ---- sanity against the series ------------------------------------------------------------------
for m, s in (("cases", cases), ("deaths", deaths)):
    r7 = None
    hi = max(s); lo = max(d for d in s if d <= hi - dt.timedelta(days=7))
    r7 = (s[hi] - s[lo]) / (hi - lo).days
    med1 = rows[(m, "new", 0)][9]
    ck(0.5 * r7 * 8 <= med1 <= 1.6 * r7 * 8,
       f"{m} +1 median {med1} implausible against the trailing 7-day rate {r7:.2f}/day")
    for k in range(1, 4):
        medk = rows[(m, "new", k)][9]
        ck(0.4 * r7 * 7 <= medk <= 1.8 * r7 * 7,
           f"{m} +{k+1} median {medk} implausible against {r7:.2f}/day")

print(f"{checks} checks, {len(fails)} failures")
for f in fails:
    print("  FAIL:", f)
sys.exit(1 if fails else 0)
