#!/usr/bin/env python3
"""Emit forecasts/turning_points/2026-07-28_full.csv with coherence self-checks.
Probabilities are the analyst's judgement, informed by
  scripts/turning_point_analysis_2026-07-28.py and
  scripts/turning_point_confounders_2026-07-28.py
and documented in reasoning/2026-07-28_turning-point-forecast-full.md
"""
import csv, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
OUT_DIR = ROOT / "forecasts/turning_points"
FORECAST_DATE = "2026-07-28"

ANCHOR = {"DRC": dt.date(2026, 7, 25), "Uganda": dt.date(2026, 7, 21)}
HORIZONS = [("+1", dt.date(2026, 8, 2)), ("+2", dt.date(2026, 8, 9)),
            ("+3", dt.date(2026, 8, 16)), ("+4", dt.date(2026, 8, 23))]

# (plateau, peak_decline, reacceleration) per horizon; continued_trend = 1 - sum
P = {
    ("DRC", "cases"):    {"+1": (0.22, 0.05, 0.18),
                          "+2": (0.27, 0.11, 0.18),
                          "+3": (0.30, 0.17, 0.16),
                          "+4": (0.31, 0.22, 0.14)},
    ("DRC", "deaths"):   {"+1": (0.18, 0.03, 0.14),
                          "+2": (0.24, 0.06, 0.15),
                          "+3": (0.28, 0.12, 0.15),
                          "+4": (0.30, 0.19, 0.13)},
    ("Uganda", "cases"): {"+1": (0.04, 0.01, 0.04),
                          "+2": (0.05, 0.02, 0.06),
                          "+3": (0.05, 0.03, 0.07),
                          "+4": (0.06, 0.03, 0.08)},
    ("Uganda", "deaths"):{"+1": (0.02, 0.01, 0.02),
                          "+2": (0.03, 0.01, 0.03),
                          "+3": (0.03, 0.02, 0.04),
                          "+4": (0.04, 0.02, 0.05)},
}

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "event", "horizon", "horizon_date", "probability"]

OUT_DIR.mkdir(parents=True, exist_ok=True)
path = OUT_DIR / f"{FORECAST_DATE}_full.csv"
v = 1
while path.exists():
    v += 1
    path = OUT_DIR / f"{FORECAST_DATE}_full_v{v}.csv"

rows = []
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        tab = P[(country, metric)]
        for event in ("continued_trend", "any_substantial_change",
                      "plateau", "peak_decline", "reacceleration"):
            for h, hd in HORIZONS:
                pl, pk, re_ = tab[h]
                anyc = pl + pk + re_
                val = {"continued_trend": 1 - anyc, "any_substantial_change": anyc,
                       "plateau": pl, "peak_decline": pk, "reacceleration": re_}[event]
                rows.append([FORECAST_DATE, ANCHOR[country].isoformat(),
                             (hd - ANCHOR[country]).days, country, metric, event,
                             h, hd.isoformat(), f"{val:.2f}"])

with open(path, "w", newline="") as f:
    w = csv.writer(f); w.writerow(HEADER); w.writerows(rows)

# ------------------------------------------------------------------ self-check
ok = True
def chk(cond, msg):
    global ok
    if not cond:
        ok = False; print("FAIL:", msg)

idx = {}
for r in rows:
    idx[(r[3], r[4], r[5], r[6])] = float(r[8])

for country in ("DRC", "Uganda"):
    n = sum(1 for r in rows if r[3] == country)
    chk(n == 40, f"{country} has {n} rows, expected 40")
    for metric in ("cases", "deaths"):
        for h, _ in HORIZONS:
            ct = idx[(country, metric, "continued_trend", h)]
            an = idx[(country, metric, "any_substantial_change", h)]
            pl = idx[(country, metric, "plateau", h)]
            pk = idx[(country, metric, "peak_decline", h)]
            re_ = idx[(country, metric, "reacceleration", h)]
            chk(abs(ct + an - 1) <= 0.01, f"{country}/{metric}/{h}: ct+any={ct+an}")
            chk(abs(an - (pl + pk + re_)) <= 0.01,
                f"{country}/{metric}/{h}: any={an} vs sum={pl+pk+re_}")
            for nm, p in (("ct", ct), ("any", an), ("pl", pl), ("pk", pk), ("re", re_)):
                chk(0.0 <= p <= 1.0, f"{country}/{metric}/{h}/{nm} out of range: {p}")
                chk(0.0 < p < 1.0, f"{country}/{metric}/{h}/{nm} degenerate 0/1: {p}")
    for h, _ in HORIZONS:
        chk(idx[(country, "deaths", "any_substantial_change", h)]
            <= idx[(country, "cases", "any_substantial_change", h)] + 1e-9,
            f"{country}/{h}: deaths any > cases any")

chk(len(rows) == 80, f"total rows {len(rows)}")
with open(path) as f:
    hdr = f.readline().strip()
chk(hdr == ",".join(HEADER), f"header mismatch: {hdr}")

print(("ALL CHECKS PASSED" if ok else "CHECKS FAILED") + f" -> {path} ({len(rows)} rows)")
print("\nany_substantial_change summary:")
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        s = "  ".join(f"{h} {idx[(country,metric,'any_substantial_change',h)]:.2f}"
                      for h, _ in HORIZONS)
        print(f"  {country:<7}{metric:<7}{s}")
