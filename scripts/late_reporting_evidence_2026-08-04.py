#!/usr/bin/env python3
"""Evidence extraction for the 2026-08-04 late-reporting / backfill nowcast.

Reads the in-repo processed series and prints:
  * daily report-date increments for DRC confirmed cases and deaths
  * MMWR-style (Sun-Sat) weekly aggregates
  * backlog-dump detection (increment vs trailing baseline)
  * the pending-investigation stock trend and its growth rate
  * apparent / resolved-outcome CFR trajectories
  * Uganda case series / snapshot summary and publication cadence

No network access. Source files:
  data/processed/DRC_numerical_data_daily.csv          (through 2026-08-02)
  data/processed/uganda/numerical_data_uganda_cases.csv (through 2026-07-28)
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
"""
import csv
import datetime as dt
import statistics
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DRC = ROOT / "data/processed/DRC_numerical_data_daily.csv"
UG_CASES = ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv"
UG_SNAP = ROOT / "data/processed/uganda/numerical_data_uganda_numerical_values.csv"

FORECAST_DATE = dt.date(2026, 8, 4)
CURRENT_WEEK_ENDING = dt.date(2026, 8, 1)


def mmwr_week_end(d: dt.date) -> dt.date:
    """Saturday ending the MMWR-style (Sun-Sat) week containing d."""
    return d + dt.timedelta(days=(5 - d.weekday()) % 7)


def num(x):
    x = (x or "").strip()
    return float(x) if x else None


rows = []
with DRC.open() as fh:
    for r in csv.DictReader(fh):
        if not r.get("date"):
            continue
        rows.append({
            "date": dt.date.fromisoformat(r["date"]),
            "cases": num(r["national_cumulative_confirmed_cases"]),
            "deaths": num(r["national_cumulative_confirmed_deaths"]),
            "recov": num(r["national_cumulative_recovered_cases"]),
            "susp": num(r["national_cumulative_suspected_cases"]),
            "iso": num(r["national_suspected_cases_in_isolation"]),
            "inv": num(r["national_suspected_cases_under_investigation"]),
        })
rows.sort(key=lambda r: r["date"])
print(f"DRC series {rows[0]['date']} .. {rows[-1]['date']}  ({len(rows)} rows)")

print()
print("=" * 100)
print("DRC daily report-date increments, last 20 sitrep dates")
print("=" * 100)
print(f"{'date':12} {'dow':4} {'cum_cases':>9} {'d_cases':>7} {'/day':>6} "
      f"{'cum_dth':>8} {'d_dth':>6} {'/day':>6} {'gap':>4} {'recov':>6} {'under_inv':>9}")
for prev, cur in list(zip(rows, rows[1:]))[-20:]:
    gap = (cur["date"] - prev["date"]).days
    dc = cur["cases"] - prev["cases"]
    dd = cur["deaths"] - prev["deaths"]
    inv = "" if cur["inv"] is None else f"{cur['inv']:.0f}"
    rec = "" if cur["recov"] is None else f"{cur['recov']:.0f}"
    print(f"{cur['date']} {cur['date'].strftime('%a'):4} {cur['cases']:9.0f} {dc:7.0f} "
          f"{dc/gap:6.1f} {cur['deaths']:8.0f} {dd:6.0f} {dd/gap:6.1f} {gap:4d} "
          f"{rec:>6} {inv:>9}")

print()
print("=" * 100)
print("MMWR-style weekly aggregates (Sun-Sat), report-date basis")
print("=" * 100)
weeks = {}
for prev, cur in zip(rows, rows[1:]):
    gap = (cur["date"] - prev["date"]).days
    dc = (cur["cases"] - prev["cases"]) / gap
    dd = (cur["deaths"] - prev["deaths"]) / gap
    for i in range(gap):
        day = prev["date"] + dt.timedelta(days=i + 1)
        w = mmwr_week_end(day)
        a = weeks.setdefault(w, {"c": 0.0, "d": 0.0, "n": 0})
        a["c"] += dc
        a["d"] += dd
        a["n"] += 1
print(f"{'week_ending':12} {'days':>4} {'new_cases':>9} {'new_deaths':>10} "
      f"{'growth_c':>9} {'growth_d':>9} {'d/c':>6}")
prev_c = prev_d = None
for w in sorted(weeks):
    a = weeks[w]
    g = "" if not prev_c else f"{a['c']/prev_c:9.2f}"
    gd = "" if not prev_d else f"{a['d']/prev_d:9.2f}"
    print(f"{w} {a['n']:4d} {a['c']:9.1f} {a['d']:10.1f} {g} {gd} {a['d']/a['c']:6.3f}")
    prev_c, prev_d = a["c"], a["d"]

# exact cumulative differences at the two week boundaries of interest
def at(d):
    return next(r for r in rows if r["date"] == d)

print()
print("Exact week totals from cumulative endpoints:")
for w0, w1, lbl in [(dt.date(2026, 7, 18), dt.date(2026, 7, 25), "wk ending 2026-07-25"),
                    (dt.date(2026, 7, 25), dt.date(2026, 8, 1), "wk ending 2026-08-01")]:
    a, b = at(w0), at(w1)
    print(f"  {lbl}: cases {b['cases']:.0f}-{a['cases']:.0f} = {b['cases']-a['cases']:.0f}   "
          f"deaths {b['deaths']:.0f}-{a['deaths']:.0f} = {b['deaths']-a['deaths']:.0f}   "
          f"recov {b['recov']:.0f}-{a['recov']:.0f} = {b['recov']-a['recov']:.0f}")

print()
print("=" * 100)
print("Backlog-dump detection: daily increment vs trailing 7-obs median per-day rate")
print("=" * 100)
rates = []
for prev, cur in zip(rows, rows[1:]):
    gap = (cur["date"] - prev["date"]).days
    rates.append({"date": cur["date"], "gap": gap,
                  "c_rate": (cur["cases"] - prev["cases"]) / gap,
                  "d_rate": (cur["deaths"] - prev["deaths"]) / gap,
                  "c_inc": cur["cases"] - prev["cases"],
                  "d_inc": cur["deaths"] - prev["deaths"]})
print(f"{'date':12} {'d_cases':>7} {'base_c':>7} {'excess_c':>8} {'ratio':>6} | "
      f"{'d_dth':>6} {'base_d':>7} {'excess_d':>8} {'ratio':>6}")
dumps = []
for i, r in enumerate(rates):
    if i < 7:
        continue
    win = rates[i - 7:i]
    bc = statistics.median([x["c_rate"] for x in win])
    bd = statistics.median([x["d_rate"] for x in win])
    ec = r["c_inc"] - bc * r["gap"]
    ed = r["d_inc"] - bd * r["gap"]
    rc = r["c_rate"] / bc if bc else float("nan")
    rd = r["d_rate"] / bd if bd else float("nan")
    dump = (bc and rc > 2.5) or (bd and rd > 2.5)
    if dump:
        dumps.append((r["date"], ec, ed, rc, rd))
    if r["date"] >= dt.date(2026, 6, 25):
        print(f"{r['date']} {r['c_inc']:7.0f} {bc:7.1f} {ec:8.1f} {rc:6.2f} | "
              f"{r['d_inc']:6.0f} {bd:7.1f} {ed:8.1f} {rd:6.2f}"
              f"{'  <== DUMP' if dump else ''}")
print()
print("All detected dumps (ratio > 2.5x trailing median):")
for d, ec, ed, rc, rd in dumps:
    print(f"  {d}  excess_cases={ec:+.0f} ({rc:.2f}x)  excess_deaths={ed:+.0f} ({rd:.2f}x)")

print()
print("=" * 100)
print("Pending pipeline, recoveries and CFRs")
print("=" * 100)
print(f"{'date':12} {'under_inv':>9} {'in_iso':>7} {'susp':>6} {'recov':>6} "
      f"{'CFR_app':>8} {'CFR_res':>8}")
for r in rows[-18:]:
    inv = "" if r["inv"] is None else f"{r['inv']:.0f}"
    res = r["deaths"] / (r["deaths"] + r["recov"]) if r["recov"] else float("nan")
    print(f"{r['date']} {inv:>9} {r['iso'] or 0:7.0f} {r['susp'] or 0:6.0f} "
          f"{r['recov'] or 0:6.0f} {r['deaths']/r['cases']:8.3f} {res:8.3f}")

inv_pts = [(r["date"], r["inv"]) for r in rows if r["inv"] is not None]
print()
print("Under-investigation stock growth:")
for (d0, v0), (d1, v1) in [(inv_pts[0], inv_pts[-1]),
                           (next(p for p in inv_pts if p[0] == dt.date(2026, 7, 13)),
                            next(p for p in inv_pts if p[0] == dt.date(2026, 7, 25))),
                           (next(p for p in inv_pts if p[0] == dt.date(2026, 7, 25)),
                            inv_pts[-1])]:
    nd = (d1 - d0).days
    print(f"  {d0} {v0:.0f} -> {d1} {v1:.0f}: {v1-v0:+.0f} ({(v1/v0-1)*100:+.1f}%) "
          f"over {nd} d = {((v1/v0)**(1/nd)-1)*100:+.2f}%/day")

print()
print("=" * 100)
print("Uganda")
print("=" * 100)
ug = []
with UG_CASES.open() as fh:
    for r in csv.DictReader(fh):
        ug.append((dt.date.fromisoformat(r["date"]), int(r["new_confirmed_cases"]),
                   int(r["cumulative_confirmed_cases"])))
last_new = max(d for d, n, c in ug if n > 0)
print(f"series {ug[0][0]} .. {ug[-1][0]}   cumulative={ug[-1][2]}   rows={len(ug)}")
print(f"last day with a new confirmed case: {last_new} ({last_new.strftime('%a')}), "
      f"{(FORECAST_DATE - last_new).days} days before forecast_date; "
      f"42-day countdown completes {last_new + dt.timedelta(days=42)}")
ugw = {}
for d, n, c in ug:
    ugw[mmwr_week_end(d)] = ugw.get(mmwr_week_end(d), 0) + n
print("weekly (Sun-Sat) new confirmed:")
for k in sorted(ugw):
    print(f"  {k}: {ugw[k]}")
print()
print("Snapshot rows (publication cadence evidence):")
with UG_SNAP.open() as fh:
    for r in csv.DictReader(fh):
        print(f"  as_of {r['date']} ({dt.date.fromisoformat(r['date']).strftime('%a')}): "
              f"cases={r['cumulative_confirmed_cases']} deaths={r['cumulative_deaths']} "
              f"recov={r['recoveries']} admissions={r['current_admissions']} "
              f"active_contacts={r['active_contacts_under_follow_up']} "
              f"contacts_listed={r['contacts_listed_all_time']} "
              f"completed21d={r['contacts_completed_21_day_follow_up']} "
              f"tested={r['total_persons_tested']}")
