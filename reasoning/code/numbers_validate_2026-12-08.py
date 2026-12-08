#!/usr/bin/env python3.13
"""INDEPENDENT SELF-CHECK of forecasts/numbers/2026-12-08_full.csv.

Re-derives the anchor, the horizons, the window lengths and the row set from the RAW series
WITHOUT importing the model, then tests every condition in the task specification.
Prints PASS/FAIL per check and exits non-zero on any failure.
"""
import csv, datetime as dt, sys
from pathlib import Path

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
CSVP = REPO / "forecasts/numbers/2026-12-08_full.csv"
FD = dt.date(2026, 12, 8)
CUT = dt.date(2026, 12, 8)

QN = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
      "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HEAD = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
        + ",".join(QN))

fails, checks = [], 0
def ck(cond, msg):
    global checks
    checks += 1
    if not cond:
        fails.append(msg)

# --- re-derive the frame from the raw series -------------------------------------------------
cases, deaths = {}, {}
with SERIES.open() as fh:
    for r in csv.DictReader(fh):
        if r["nom"] != "DRC":
            continue
        d = dt.date.fromisoformat(r["date"])
        if d > CUT:
            continue
        if r["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(r["national_cumulative_confirmed_deaths"])
anchor = max(max(cases), max(deaths))
ac, ad = cases[anchor], deaths[anchor]
hs, d = [], FD + dt.timedelta(days=1)
while len(hs) < 4:
    if d.weekday() == 6:
        hs.append(d); d += dt.timedelta(days=7)
    else:
        d += dt.timedelta(days=1)
dfa = [(h - anchor).days for h in hs]
wins = [dfa[0]] + [dfa[k] - dfa[k - 1] for k in range(1, 4)]

ck(anchor == dt.date(2026, 12, 5), f"anchor_date {anchor}")
ck((ac, ad) == (12758, 6332), f"anchor values {ac}/{ad}")
ck(dfa == [8, 15, 22, 29], f"days_from_anchor {dfa}")
ck(wins == [8, 7, 7, 7], f"window lengths {wins}")
ck(all(h.weekday() == 6 for h in hs), "all horizons are Sundays")
ck(hs[0] > FD, "+1 strictly after forecast_date")

# --- the CSV ---------------------------------------------------------------------------------
raw = CSVP.read_text().splitlines()
ck(raw[0] == HEAD, "header matches specification exactly")
rows = list(csv.DictReader(raw))
ck(len(rows) == 16, f"16 rows, got {len(rows)}")

seen = set()
by = {}
for r in rows:
    ck(r["forecast_date"] == "2026-12-08", "forecast_date")
    ck(r["anchor_date"] == "2026-12-05", "anchor_date column")
    ck(r["country"] == "DRC", "country == DRC")
    ck(r["metric"] in ("cases", "deaths"), "metric domain")
    ck(r["type"] in ("new", "cumulative"), "type domain")
    ck(r["horizon"] in ("+1", "+2", "+3", "+4"), "horizon domain")
    k = int(r["horizon"][1]) - 1
    ck(r["horizon_date"] == str(hs[k]), f"horizon_date for {r['horizon']}")
    ck(int(r["days_from_anchor"]) == dfa[k], f"days_from_anchor for {r['horizon']}")
    key = (r["metric"], r["type"], r["horizon"])
    ck(key not in seen, f"duplicate row {key}")
    seen.add(key)
    v = [int(r[q]) for q in QN]
    ck(all(x >= 0 for x in v), f"non-negative {key}")
    ck(all(str(int(r[q])) == r[q] for q in QN), f"integers, no decimals {key}")
    ck(v == sorted(v), f"ascending ladder {key}")
    by[key] = v

ck(len(seen) == 16, "all 16 metric x type x horizon combinations present")
for m in ("cases", "deaths"):
    for t in ("new", "cumulative"):
        for h in ("+1", "+2", "+3", "+4"):
            ck((m, t, h) in seen, f"missing {(m, t, h)}")

# --- the cumulative conditions ---------------------------------------------------------------
for m, a in (("cases", ac), ("deaths", ad)):
    for h in ("+1", "+2", "+3", "+4"):
        ck(all(x >= a for x in by[(m, "cumulative", h)]),
           f"{m} cumulative {h} >= anchor")
    for i in range(3):
        lo = by[(m, "cumulative", f"+{i+1}")]
        hi = by[(m, "cumulative", f"+{i+2}")]
        ck(all(y >= x for x, y in zip(lo, hi)),
           f"{m} cumulative non-decreasing +{i+1} -> +{i+2}")
    ck(by[(m, "cumulative", "+1")] == [a + x for x in by[(m, "new", "+1")]],
       f"{m}: +1 cumulative == anchor + +1 new at ALL 19 quantiles")

# --- row ordering identical to the previous round's file -------------------------------------
prev = list(csv.DictReader((REPO / "forecasts/numbers/2026-12-01_full.csv").read_text().splitlines()))
ck([(r["metric"], r["type"], r["horizon"]) for r in rows]
   == [(r["metric"], r["type"], r["horizon"]) for r in prev],
   "row ordering identical to forecasts/numbers/2026-12-01_full.csv")
ck(raw[0] == (REPO / "forecasts/numbers/2026-12-01_full.csv").read_text().splitlines()[0],
   "header identical to the previous round's file")

# --- the arithmetic quoted in the reasoning file ----------------------------------------------
ck(cases[dt.date(2026, 12, 5)] - cases[dt.date(2026, 11, 28)] == 440, "Sat week cases = 440")
ck(deaths[dt.date(2026, 12, 5)] - deaths[dt.date(2026, 11, 28)] == 276, "Sat week deaths = 276")
ck(cases[dt.date(2026, 12, 5)] - cases[dt.date(2026, 11, 29)] == 392, "6-day cases = 392")
ck(deaths[dt.date(2026, 12, 5)] - deaths[dt.date(2026, 11, 29)] == 250, "6-day deaths = 250")
ck(cases[dt.date(2026, 11, 29)] - cases[dt.date(2026, 11, 22)] == 480, "Sun week 11-29 cases 480")
ck(deaths[dt.date(2026, 11, 29)] - deaths[dt.date(2026, 11, 22)] == 250, "Sun week 11-29 deaths 250")
ck(abs((440 / 7) - 62.857) < 0.01, "W=7 case rate 62.857")
ck(abs((276 / 7) - 39.4286) < 0.01, "W=7 death rate 39.4286")
ck(abs(276 / 440 - 0.62727) < 1e-4, "W=7 rho 0.62727")
ck(abs((deaths[dt.date(2026, 12, 5)] - deaths[dt.date(2026, 11, 21)]) /
       (cases[dt.date(2026, 12, 5)] - cases[dt.date(2026, 11, 21)]) - 0.55710) < 1e-4,
   "W=14 rho 0.55710")

print(f"{checks} checks, {len(fails)} failures")
for f in fails:
    print("  FAIL:", f)
sys.exit(1 if fails else 0)
