#!/usr/bin/env python3.13
"""Independent self-check of forecasts/numbers/2026-11-17_full.csv.

Re-derives the anchor and the horizons FROM THE SERIES (not from the model module), then tests
every condition in the task specification.  Exits non-zero on any failure.
"""
import csv, datetime as dt, sys
from pathlib import Path

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
CSVP = REPO / "forecasts/numbers/2026-11-17_full.csv"
SER  = REPO / "data/processed/DRC_numerical_data_daily.csv"
FD   = dt.date(2026, 11, 17)
CUT  = dt.date(2026, 11, 17)

HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
          "lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QN = HEADER.split(",")[8:]
fails, checks = [], 0
def ck(cond, msg):
    global checks
    checks += 1
    if not cond:
        fails.append(msg)

# ---- re-derive the frame from the series ------------------------------------------------------
cases, deaths = {}, {}
with SER.open() as fh:
    for r in csv.DictReader(fh):
        if r["nom"] != "DRC": continue
        d = dt.date.fromisoformat(r["date"])
        if d > CUT: continue
        if r["national_cumulative_confirmed_cases"].strip(): cases[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip(): deaths[d] = int(r["national_cumulative_confirmed_deaths"])
anchor = max(max(cases), max(deaths))
A = {"cases": cases[max(d for d in cases if d <= anchor)],
     "deaths": deaths[max(d for d in deaths if d <= anchor)]}
hs, d = [], FD + dt.timedelta(days=1)
while len(hs) < 4:
    if d.weekday() == 6: hs.append(d)
    d += dt.timedelta(days=1)
dfa = [(h - anchor).days for h in hs]
print(f"re-derived: anchor {anchor} cases {A['cases']} deaths {A['deaths']}")
print(f"re-derived: horizons {[h.isoformat() for h in hs]}  days_from_anchor {dfa}")
ck(anchor == dt.date(2026, 11, 14), "anchor_date is not 2026-11-14")
ck(A["cases"] == 11376, "anchor cases != 11376")
ck(A["deaths"] == 5568, "anchor deaths != 5568")
ck(dfa == [8, 15, 22, 29], f"days_from_anchor {dfa} != [8,15,22,29]")

# ---- the CSV ---------------------------------------------------------------------------------
blob = CSVP.read_bytes()
ck(b"\r" not in blob, "file contains CR: line endings are not LF")
raw = blob.decode().splitlines()
ck(raw[0] == HEADER, "header does not match the specification exactly")
ck(len(raw) == 17, f"expected 17 lines (header + 16 rows), found {len(raw)}")
rows = list(csv.DictReader(CSVP.open()))
ck(len(rows) == 16, f"expected 16 data rows, found {len(rows)}")

seen = set()
by = {}
for r in rows:
    key = (r["metric"], r["type"], r["horizon"])
    ck(key not in seen, f"duplicate row {key}")
    seen.add(key); by[key] = r
    ck(r["forecast_date"] == "2026-11-17", f"{key}: forecast_date")
    ck(r["anchor_date"] == "2026-11-14", f"{key}: anchor_date")
    ck(r["country"] == "DRC", f"{key}: country")
    ck(r["metric"] in ("cases", "deaths"), f"{key}: metric")
    ck(r["type"] in ("new", "cumulative"), f"{key}: type")
    h = int(r["horizon"][1:])
    ck(r["horizon"] in ("+1", "+2", "+3", "+4"), f"{key}: horizon label")
    ck(r["horizon_date"] == hs[h-1].isoformat(), f"{key}: horizon_date")
    ck(int(r["days_from_anchor"]) == dfa[h-1], f"{key}: days_from_anchor")
    vals = []
    for q in QN:
        s = r[q]
        ck(s.lstrip("-").isdigit(), f"{key}/{q}: not an integer ({s!r})")
        v = int(s)
        ck(v >= 0, f"{key}/{q}: negative ({v})")
        vals.append(v)
    ck(all(a <= b for a, b in zip(vals, vals[1:])),
       f"{key}: quantiles not ascending -> {vals}")
ck(seen == {(m, t, f"+{h}") for m in ("cases", "deaths") for t in ("new", "cumulative")
            for h in (1, 2, 3, 4)}, "metric x type x horizon grid incomplete")

# ---- the cross-row identities ------------------------------------------------------------------
for metric in ("cases", "deaths"):
    for q in QN:
        n1 = int(by[(metric, "new", "+1")][q]); c1 = int(by[(metric, "cumulative", "+1")][q])
        ck(c1 == A[metric] + n1,
           f"{metric}/{q}: +1 cumulative {c1} != anchor {A[metric]} + +1 new {n1}")
        prev = A[metric]
        for h in (1, 2, 3, 4):
            c = int(by[(metric, "cumulative", f"+{h}")][q])
            ck(c >= A[metric], f"{metric}/{q}/+{h}: cumulative {c} < anchor {A[metric]}")
            ck(c >= prev, f"{metric}/{q}/+{h}: cumulative {c} < previous horizon {prev}")
            prev = c
        # cumulative median must be at least anchor + the +1 new median at every later horizon
    # a path-coherence sanity bound: the +4 cumulative median should lie near anchor + sum of
    # the four new medians (they need not be equal -- quantiles do not add)
    s = A[metric] + sum(int(by[(metric, "new", f"+{h}")]["median"]) for h in (1, 2, 3, 4))
    c4 = int(by[(metric, "cumulative", "+4")]["median"])
    ck(abs(c4 - s) / max(s, 1) < 0.02,
       f"{metric}: +4 cumulative median {c4} far from anchor+sum(new medians) {s}")
    print(f"  {metric}: anchor+sum(new medians) = {s};  published +4 cumulative median = {c4}"
          f"  (difference {c4-s:+d}, as expected since quantiles do not add)")

# ---- empirical reality checks on the +1 band ---------------------------------------------------
for metric, series in (("cases", cases), ("deaths", deaths)):
    r = by[(metric, "new", "+1")]
    lo, hi, med = int(r["lo90"]), int(r["hi90"]), int(r["median"])
    recent = []
    for k in range(4):                       # the last four observed 7-day increments
        a = anchor - dt.timedelta(days=7*(k+1)); b = anchor - dt.timedelta(days=7*k)
        if a in series and b in series:
            recent.append((series[b] - series[a]) * dfa[0] / 7.0)   # scaled to the 8-day window
    ck(all(lo <= x <= hi for x in recent),
       f"{metric}: a recent 8-day-equivalent week {recent} falls outside the +1 90% interval")
    print(f"  {metric} +1: 90% [{lo},{hi}] median {med};  last four weeks scaled to 8 d = "
          f"{[round(x) for x in recent]}")
    # the median should be within +-25% of the most recent scaled week
    ck(abs(med / recent[0] - 1) < 0.25,
       f"{metric}: +1 median {med} is >25% from the latest scaled week {recent[0]:.0f}")

# ---- interval widths must not shrink with horizon ----------------------------------------------
for metric in ("cases", "deaths"):
    w = [int(by[(metric, "new", f"+{h}")]["hi90"]) - int(by[(metric, "new", f"+{h}")]["lo90"])
         for h in (2, 3, 4)]
    ck(all(a <= b for a, b in zip(w, w[1:])),
       f"{metric}: 90% width of `new` not non-decreasing over +2..+4 -> {w}")
    wc = [int(by[(metric, "cumulative", f"+{h}")]["hi90"]) - int(by[(metric, "cumulative", f"+{h}")]["lo90"])
          for h in (1, 2, 3, 4)]
    ck(all(a <= b for a, b in zip(wc, wc[1:])),
       f"{metric}: 90% width of `cumulative` not non-decreasing -> {wc}")
    print(f"  {metric}: 90% widths  new(+2..+4) {w}   cumulative(+1..+4) {wc}")

print(f"\n{checks} checks, {len(fails)} failures")
for f in fails: print("  FAIL:", f)
sys.exit(1 if fails else 0)
