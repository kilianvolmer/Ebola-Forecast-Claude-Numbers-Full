#!/usr/bin/env python3
"""Evidence extraction for the late-reporting / backfill nowcast.

Reads the in-repo processed series and prints:
  * daily report-date increments for DRC confirmed cases and deaths
  * MMWR-style (Sun-Sat) weekly aggregates
  * backlog-dump detection (increment vs trailing baseline)
  * the pending-investigation stock trend
  * Uganda case series / snapshot summary

No network access. Source files:
  data/processed/DRC_numerical_data_daily.csv
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
"""
import csv
import datetime as dt
import statistics
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DRC = ROOT / "data/processed/DRC_numerical_data_daily.csv"
UG_CASES = ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv"


def mmwr_week_end(d: dt.date) -> dt.date:
    """Saturday ending the MMWR-style (Sun-Sat) week containing d."""
    # Python weekday(): Mon=0 ... Sat=5, Sun=6
    days_to_sat = (5 - d.weekday()) % 7
    return d + dt.timedelta(days=days_to_sat)


def num(x):
    x = (x or "").strip()
    return float(x) if x else None


rows = []
with DRC.open() as fh:
    for r in csv.DictReader(fh):
        if not r.get("date"):
            continue
        rows.append(
            {
                "date": dt.date.fromisoformat(r["date"]),
                "cases": num(r["national_cumulative_confirmed_cases"]),
                "deaths": num(r["national_cumulative_confirmed_deaths"]),
                "recov": num(r["national_cumulative_recovered_cases"]),
                "susp": num(r["national_cumulative_suspected_cases"]),
                "iso": num(r["national_suspected_cases_in_isolation"]),
                "inv": num(r["national_suspected_cases_under_investigation"]),
            }
        )
rows.sort(key=lambda r: r["date"])

print("=" * 96)
print("DRC daily report-date increments (INSP sitreps), gaps annotated")
print("=" * 96)
print(f"{'date':12} {'dow':4} {'cum_cases':>9} {'d_cases':>7} {'/day':>6} "
      f"{'cum_dth':>8} {'d_dth':>6} {'/day':>6} {'gap':>4} {'under_inv':>9}")
for prev, cur in zip(rows, rows[1:]):
    gap = (cur["date"] - prev["date"]).days
    dc = cur["cases"] - prev["cases"]
    dd = cur["deaths"] - prev["deaths"]
    inv = "" if cur["inv"] is None else f"{cur['inv']:9.0f}"
    print(
        f"{cur['date']} {cur['date'].strftime('%a'):4} {cur['cases']:9.0f} {dc:7.0f} "
        f"{dc/gap:6.1f} {cur['deaths']:8.0f} {dd:6.0f} {dd/gap:6.1f} {gap:4d} {inv:>9}"
    )

print()
print("=" * 96)
print("MMWR-style weekly aggregates (Sun-Sat), report-date basis")
print("=" * 96)
weeks = {}
for prev, cur in zip(rows, rows[1:]):
    gap = (cur["date"] - prev["date"]).days
    dc = (cur["cases"] - prev["cases"]) / gap
    dd = (cur["deaths"] - prev["deaths"]) / gap
    # spread an increment spanning a gap evenly over the days it covers
    for i in range(gap):
        day = prev["date"] + dt.timedelta(days=i + 1)
        w = mmwr_week_end(day)
        a = weeks.setdefault(w, {"c": 0.0, "d": 0.0, "n": 0})
        a["c"] += dc
        a["d"] += dd
        a["n"] += 1
print(f"{'week_ending':12} {'days':>4} {'new_cases':>9} {'new_deaths':>10} {'wk_growth_cases':>15}")
prev_c = None
for w in sorted(weeks):
    a = weeks[w]
    g = "" if prev_c in (None, 0) else f"{a['c']/prev_c:15.2f}"
    print(f"{w} {a['n']:4d} {a['c']:9.1f} {a['d']:10.1f} {g}")
    prev_c = a["c"]

print()
print("=" * 96)
print("Backlog-dump detection: daily increment vs trailing 7-day mean (per-day rate)")
print("=" * 96)
rates = []
for prev, cur in zip(rows, rows[1:]):
    gap = (cur["date"] - prev["date"]).days
    rates.append(
        {
            "date": cur["date"],
            "gap": gap,
            "c_rate": (cur["cases"] - prev["cases"]) / gap,
            "d_rate": (cur["deaths"] - prev["deaths"]) / gap,
            "c_inc": cur["cases"] - prev["cases"],
            "d_inc": cur["deaths"] - prev["deaths"],
        }
    )
print(f"{'date':12} {'d_cases':>7} {'base_c':>7} {'excess_c':>8} {'ratio':>6} | "
      f"{'d_dth':>6} {'base_d':>7} {'excess_d':>8} {'ratio':>6}")
for i, r in enumerate(rates):
    if i < 7:
        continue
    win = rates[i - 7 : i]
    bc = statistics.median([x["c_rate"] for x in win])
    bd = statistics.median([x["d_rate"] for x in win])
    ec = r["c_inc"] - bc * r["gap"]
    ed = r["d_inc"] - bd * r["gap"]
    flag = "  <== DUMP" if (bc and r["c_rate"] / bc > 2.5) or (bd and r["d_rate"] / bd > 2.5) else ""
    print(
        f"{r['date']} {r['c_inc']:7.0f} {bc:7.1f} {ec:8.1f} "
        f"{(r['c_rate']/bc if bc else float('nan')):6.2f} | "
        f"{r['d_inc']:6.0f} {bd:7.1f} {ed:8.1f} "
        f"{(r['d_rate']/bd if bd else float('nan')):6.2f}{flag}"
    )

print()
print("=" * 96)
print("Pending-investigation stock and case/death ratios")
print("=" * 96)
for r in rows[-16:]:
    print(
        f"{r['date']} under_investigation={r['inv']} in_isolation={r['iso']} "
        f"susp_cum={r['susp']} cum_cases={r['cases']:.0f} cum_deaths={r['deaths']:.0f} "
        f"CFR_apparent={r['deaths']/r['cases']:.3f}"
    )

print()
print("=" * 96)
print("Uganda")
print("=" * 96)
ug = []
with UG_CASES.open() as fh:
    for r in csv.DictReader(fh):
        ug.append((dt.date.fromisoformat(r["date"]), int(r["new_confirmed_cases"]), int(r["cumulative_confirmed_cases"])))
last_new = max(d for d, n, c in ug if n > 0)
print(f"series {ug[0][0]} .. {ug[-1][0]}   cumulative={ug[-1][2]}")
print(f"last day with a new confirmed case: {last_new} "
      f"({(dt.date(2026,7,28)-last_new).days} days before 2026-07-28)")
ugw = {}
for d, n, c in ug:
    ugw.setdefault(mmwr_week_end(d), 0)
    ugw[mmwr_week_end(d)] += n
print("weekly (Sun-Sat) new confirmed:", {str(k): v for k, v in sorted(ugw.items())})
