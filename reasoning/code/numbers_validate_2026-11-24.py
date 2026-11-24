#!/usr/bin/env python3.13
"""Independent self-check of forecasts/numbers/2026-11-24_full.csv.

Re-derives the anchor and the horizons from the raw series WITHOUT importing the model, then
tests every condition in the task specification.  Prints a pass/fail count.
"""
import csv, datetime as dt, sys
from pathlib import Path

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
CSVP = REPO / "forecasts/numbers/2026-11-24_full.csv"
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
FD, CUTOFF = dt.date(2026, 11, 24), dt.date(2026, 11, 24)

QN = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
HDR = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
       + ",".join(QN))

ok = fail = 0
def chk(cond, msg):
    global ok, fail
    if cond: ok += 1
    else:
        fail += 1
        print("FAIL:", msg)

# --- re-derive anchor and horizons independently --------------------------------------------
cases, deaths = {}, {}
with SERIES.open() as fh:
    for r in csv.DictReader(fh):
        if r["nom"] != "DRC": continue
        d = dt.date.fromisoformat(r["date"])
        if d > CUTOFF: continue
        if r["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(r["national_cumulative_confirmed_deaths"])
anchor = max(max(cases), max(deaths))
A = {"cases": cases[max(d for d in cases if d <= anchor)],
     "deaths": deaths[max(d for d in deaths if d <= anchor)]}
hs, d = [], FD + dt.timedelta(days=1)
while len(hs) < 4:
    if d.weekday() == 6: hs.append(d); d += dt.timedelta(days=7)
    else: d += dt.timedelta(days=1)
print("re-derived anchor", anchor, A, "horizons", [h.isoformat() for h in hs])
chk(anchor == dt.date(2026, 11, 20), "anchor date")
chk(A == {"cases": 11762, "deaths": 5775}, "anchor values")
chk([h.isoformat() for h in hs] == ["2026-11-29","2026-12-06","2026-12-13","2026-12-20"], "horizons")

raw = CSVP.read_text().splitlines()
chk(raw[0] == HDR, f"header exact match\n  got {raw[0]}\n  want {HDR}")
rows = list(csv.DictReader(CSVP.open()))
chk(len(rows) == 16, f"16 data rows (got {len(rows)})")
chk(all(r["country"] == "DRC" for r in rows), "country == DRC on every row")
chk(all(r["forecast_date"] == "2026-11-24" for r in rows), "forecast_date on every row")
chk(all(r["anchor_date"] == "2026-11-20" for r in rows), "anchor_date on every row")

seen = set()
by = {}
for r in rows:
    key = (r["metric"], r["type"], r["horizon"])
    chk(key not in seen, f"duplicate row {key}")
    seen.add(key); by[key] = r
    k = int(r["horizon"][1:]) - 1
    chk(r["horizon_date"] == hs[k].isoformat(), f"horizon_date for {key}")
    chk(int(r["days_from_anchor"]) == (hs[k] - anchor).days, f"days_from_anchor for {key}")
    v = [int(r[q]) for q in QN]
    chk(all(x >= 0 for x in v), f"non-negative for {key}")
    chk(all(v[i] <= v[i+1] for i in range(len(v)-1)), f"quantiles ascending for {key}")
chk(len(seen) == 16, "all 16 metric x type x horizon combinations present")
for m in ("cases", "deaths"):
    for t in ("new", "cumulative"):
        for h in ("+1","+2","+3","+4"):
            chk((m, t, h) in seen, f"missing {(m,t,h)}")

# --- window lengths: +1 is the bridging interval, +2..+4 are 7 days -------------------------
chk(int(by[("cases","new","+1")]["days_from_anchor"]) == 9, "+1 bridging interval is 9 days")
for h, want in (("+2", 16), ("+3", 23), ("+4", 30)):
    chk(int(by[("cases","new",h)]["days_from_anchor"]) == want, f"{h} days_from_anchor == {want}")
    prev = {"+2": "+1", "+3": "+2", "+4": "+3"}[h]
    chk(int(by[("cases","new",h)]["days_from_anchor"])
        - int(by[("cases","new",prev)]["days_from_anchor"]) == 7, f"{h} covers 7 days")

# --- cumulative identities -------------------------------------------------------------------
for m in ("cases", "deaths"):
    for q in QN:
        chk(int(by[(m,"cumulative","+1")][q]) == A[m] + int(by[(m,"new","+1")][q]),
            f"+1 cumulative == anchor + +1 new at {q} for {m}")
    for h in ("+1","+2","+3","+4"):
        chk(all(int(by[(m,"cumulative",h)][q]) >= A[m] for q in QN),
            f"cumulative >= anchor at {h} for {m}")
    for a, b in (("+1","+2"),("+2","+3"),("+3","+4")):
        for q in QN:
            chk(int(by[(m,"cumulative",b)][q]) >= int(by[(m,"cumulative",a)][q]),
                f"cumulative non-decreasing {a}->{b} at {q} for {m}")
    # sanity: medians imply a plausible weekly rate
    for h in ("+2","+3","+4"):
        chk(0 < int(by[(m,"new",h)]["median"]) < 5000, f"{m} {h} median in a sane range")

print(f"\n{ok} checks passed, {fail} failed")
sys.exit(1 if fail else 0)
