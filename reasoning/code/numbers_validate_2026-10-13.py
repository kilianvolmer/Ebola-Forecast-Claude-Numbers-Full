#!/usr/bin/env python3
"""Independent self-check of forecasts/numbers/2026-10-13_full.csv.

Re-derives the anchor and the four horizons FROM THE SERIES (not from the CSV) and then
tests every condition the output contract imposes.  Exits non-zero on any failure.
"""
import csv, datetime, os, sys

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
CSV = os.path.join(ROOT, "forecasts/numbers/2026-10-13_full.csv")
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
FORECAST_DATE = datetime.date(2026, 10, 13)
CUTOFF = datetime.date(2026, 10, 13)

HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
          "lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QCOLS = HEADER.split(",")[8:]

fails, checks = [], 0
def chk(cond, msg):
    global checks
    checks += 1
    if not cond:
        fails.append(msg)

# ---- independently re-derive the frame ------------------------------------------
obs = []
with open(SERIES) as f:
    for r in csv.DictReader(f):
        if r["nom"] != "DRC":
            continue
        d = datetime.date.fromisoformat(r["date"])
        if d > CUTOFF:
            continue
        c, k = r["national_cumulative_confirmed_cases"].strip(), r["national_cumulative_confirmed_deaths"].strip()
        if c or k:
            obs.append((d, int(c) if c else None, int(k) if k else None))
obs.sort()
anchor_date = obs[-1][0]
A = {"cases": next(c for d, c, k in reversed(obs) if c is not None),
     "deaths": next(k for d, c, k in reversed(obs) if k is not None)}
hz, d = [], FORECAST_DATE + datetime.timedelta(days=1)
while len(hz) < 4:
    if d.weekday() == 6:
        hz.append(d)
    d += datetime.timedelta(days=1)

print(f"re-derived anchor_date={anchor_date} cases={A['cases']} deaths={A['deaths']}")
print(f"re-derived horizons={[str(h) for h in hz]} days_from_anchor={[(h-anchor_date).days for h in hz]}")
chk(anchor_date == datetime.date(2026, 10, 10), "anchor_date")
chk(A["cases"] == 8978 and A["deaths"] == 4336, "anchor values")
chk([(h - anchor_date).days for h in hz] == [8, 15, 22, 29], "days_from_anchor")
chk((hz[0] - anchor_date).days == 8, "+1 bridging interval is 8 days")
for i in range(1, 4):
    chk((hz[i] - hz[i - 1]).days == 7, f"+{i+1} window is 7 days")

# ---- file ------------------------------------------------------------------------
raw = open(CSV).read().rstrip("\n").split("\n")
chk(raw[0] == HEADER, "header matches exactly")
rows = list(csv.DictReader(open(CSV)))
chk(len(rows) == 16, f"16 data rows (got {len(rows)})")

seen = {}
for r in rows:
    chk(r["forecast_date"] == "2026-10-13", "forecast_date")
    chk(r["country"] == "DRC", "country")
    chk(r["anchor_date"] == anchor_date.isoformat(), "anchor_date field")
    chk(r["metric"] in ("cases", "deaths"), "metric")
    chk(r["type"] in ("new", "cumulative"), "type")
    chk(r["horizon"] in ("+1", "+2", "+3", "+4"), "horizon")
    i = int(r["horizon"][1:]) - 1
    chk(r["horizon_date"] == hz[i].isoformat(), f"horizon_date {r['horizon']}")
    chk(int(r["days_from_anchor"]) == (hz[i] - anchor_date).days, "days_from_anchor field")
    key = (r["metric"], r["type"], r["horizon"])
    chk(key not in seen, f"duplicate row {key}")
    seen[key] = r
    vals = []
    for q in QCOLS:
        s = r[q]
        chk(s == str(int(s)), f"{key} {q} integer literal")
        v = int(s)
        chk(v >= 0, f"{key} {q} non-negative")
        vals.append(v)
    for a, b, qa, qb in zip(vals, vals[1:], QCOLS, QCOLS[1:]):
        chk(a <= b, f"{key} ordering {qa}<={qb} ({a}>{b})")

chk(len(seen) == 16, "one row per metric x type x horizon")

# ---- structural identities --------------------------------------------------------
for metric in ("cases", "deaths"):
    a = A[metric]
    for qi, q in enumerate(QCOLS):
        n1 = int(seen[(metric, "new", "+1")][q])
        c1 = int(seen[(metric, "cumulative", "+1")][q])
        chk(c1 == a + n1, f"{metric} +1 cumulative == anchor + new at {q} ({c1} vs {a+n1})")
        prev = a
        for h in ("+1", "+2", "+3", "+4"):
            c = int(seen[(metric, "cumulative", h)][q])
            chk(c >= a, f"{metric} {h} cumulative >= anchor at {q}")
            chk(c >= prev, f"{metric} {h} cumulative non-decreasing at {q}")
            prev = c

# ---- plausibility guards -----------------------------------------------------------
for metric in ("cases", "deaths"):
    for h in ("+1", "+2", "+3", "+4"):
        med_new = int(seen[(metric, "new", h)]["median"])
        chk(med_new > 0, f"{metric} {h} median new > 0")
cm = int(seen[("cases", "cumulative", "+4")]["median"])
dm = int(seen[("deaths", "cumulative", "+4")]["median"])
chk(0.30 < dm / cm < 0.65, f"implied +4 cumulative CFR plausible ({dm/cm:.3f})")

print(f"\n{checks} checks, {len(fails)} failures")
for m in fails[:40]:
    print("  FAIL:", m)
sys.exit(1 if fails else 0)
