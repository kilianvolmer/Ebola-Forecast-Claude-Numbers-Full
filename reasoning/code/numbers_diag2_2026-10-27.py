#!/usr/bin/env python3.13
"""Supplementary diagnostics for the DRC reported-confirmed numbers forecast, round 2026-10-27.

Adds, to numbers_diag_2026-10-27.py:
  L  TRUE-SUNDAY weekly totals (the horizon grid is Sunday-to-Sunday; the anchor this round is a
     SATURDAY, so the anchor-aligned weeks of diag section E are Saturday-ending and are NOT the
     windows being forecast).
  M  Trend in the reported deaths/cases ratio (weighted log-linear fit on weekly ratios).
  N  The still-open windows of the previous rounds, scored on the DAYS SO FAR (partial), since no
     new Sunday-ending window has closed since the 2026-10-20 round.
  O  Weekday profile of reported increments (is a Saturday anchor systematically high or low?).
Reads only data/processed/DRC_numerical_data_daily.csv and forecasts/numbers/*_full.csv.
"""
import csv, json, math, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
CUTOFF = dt.date(2026, 10, 27)
RECLASS_DATE = dt.date(2026, 7, 22)

obs = []
with open(REPO / "data/processed/DRC_numerical_data_daily.csv") as f:
    for r in csv.DictReader(f):
        if r["nom"] != "DRC":
            continue
        d = dt.date.fromisoformat(r["date"])
        if d > CUTOFF:
            continue
        c, k = r["national_cumulative_confirmed_cases"].strip(), r["national_cumulative_confirmed_deaths"].strip()
        if c and k:
            obs.append((d, int(c), int(k)))
obs.sort()
SER = {d: (c, k) for d, c, k in obs}
ANCHOR, AC, AD = obs[-1]
day0 = obs[0][0]
xs = np.array([(d - day0).days for d, _, _ in obs], float)
ci = np.interp(np.arange(0, (ANCHOR - day0).days + 1), xs, np.array([c for _, c, _ in obs], float))
di = np.interp(np.arange(0, (ANCHOR - day0).days + 1), xs, np.array([k for _, _, k in obs], float))
def cum(d, a=None):
    return float((ci if a is None else a)[(d - day0).days])
def win(end, n, a=None):
    return cum(end, a) - cum(end - dt.timedelta(days=n), a)

print("L. TRUE-SUNDAY weekly totals (the grid the horizons live on) ---------------")
print("   NOTE: the anchor 2026-10-24 is a SATURDAY, so the last complete Sunday week")
print("   ends 2026-10-18 and the current Sunday week (ending 2026-10-25) is 6/7 reported.")
last_sun = ANCHOR - dt.timedelta(days=(ANCHOR.weekday() - 6) % 7)
if last_sun > ANCHOR:
    last_sun -= dt.timedelta(days=7)
sun_weeks = []
for j in range(11, -1, -1):
    e = last_sun - dt.timedelta(days=7 * j)
    wc, wd = win(e, 7), win(e, 7, di)
    sun_weeks.append((e, wc, wd))
    print(f"   week ending {e} (Sun): cases {wc:6.0f}  deaths {wd:5.0f}  ratio {wd/wc:.3f}")
wc_arr = np.array([w[1] for w in sun_weeks]); wd_arr = np.array([w[2] for w in sun_weeks])
for nw in (3, 4, 5, 6, 8, 10, 12):
    b = np.polyfit(np.arange(nw, dtype=float), np.log(wc_arr[-nw:]), 1)
    bd = np.polyfit(np.arange(nw, dtype=float), np.log(wd_arr[-nw:]), 1)
    print(f"   last {nw:2d} Sunday weeks: cases x{math.exp(b[0]):.4f}/wk   deaths x{math.exp(bd[0]):.4f}/wk")
part_c = cum(ANCHOR) - cum(last_sun)
part_d = cum(ANCHOR, di) - cum(last_sun, di)
nd = (ANCHOR - last_sun).days
print(f"   PARTIAL current Sunday week {last_sun}+1 .. {ANCHOR} ({nd} of 7 days): "
      f"cases {part_c:.0f} ({part_c/nd:.2f}/d)  deaths {part_d:.0f} ({part_d/nd:.2f}/d)  "
      f"ratio {part_d/part_c:.3f}")
print(f"   -> 7-day pro-rata would be cases {part_c/nd*7:.0f}, deaths {part_d/nd*7:.0f}")

print("\nM. TREND IN THE REPORTED DEATHS/CASES RATIO ---------------------------------")
for nw in (3, 4, 5, 6, 8, 10, 12):
    y = np.log(wd_arr[-nw:] / wc_arr[-nw:])
    b = np.polyfit(np.arange(nw, dtype=float), y, 1)
    resid = y - np.polyval(b, np.arange(nw, dtype=float))
    sd = resid.std(ddof=2) if nw > 2 else float("nan")
    print(f"   last {nw:2d} Sunday weeks: ratio x{math.exp(b[0]):.4f}/wk  "
          f"(relative {100*(math.exp(b[0])-1):+.2f}%/wk)  log-sd {sd:.3f}")
# anchor-aligned (Saturday-ending) ratio windows
print("   trailing-window ratios at the anchor:",
      "  ".join(f"{n}d {win(ANCHOR,n,di)/win(ANCHOR,n):.4f}" for n in (7, 10, 14, 21, 28, 42, 56)))
# how much of the 7-day ratio jump is the deaths numerator vs the case denominator?
r7, r28 = win(ANCHOR, 7, di) / win(ANCHOR, 7), win(ANCHOR, 28, di) / win(ANCHOR, 28)
print(f"   7d ratio {r7:.4f} vs 28d {r28:.4f}: 7d deaths/day {win(ANCHOR,7,di)/7:.2f} vs "
      f"28d {win(ANCHOR,28,di)/28:.2f} (x{(win(ANCHOR,7,di)/7)/(win(ANCHOR,28,di)/28):.3f}); "
      f"7d cases/day {win(ANCHOR,7)/7:.2f} vs 28d {win(ANCHOR,28)/28:.2f} "
      f"(x{(win(ANCHOR,7)/7)/(win(ANCHOR,28)/28):.3f})")

print("\nN. PRIOR ROUNDS: windows still open, scored on the days observed so far ------")
QC = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
for path in sorted((REPO / "forecasts/numbers").glob("*_full.csv"))[-4:]:
    rows = list(csv.DictReader(path.open()))
    rnd = rows[0]["forecast_date"]
    ad = dt.date.fromisoformat(rows[0]["anchor_date"])
    for r in rows:
        if r["type"] != "new":
            continue
        hd = dt.date.fromisoformat(r["horizon_date"])
        start = ad if r["horizon"] == "+1" else hd - dt.timedelta(days=7)
        if hd <= ANCHOR or start > ANCHOR or start not in SER:
            continue          # closed windows are scored by numbers_priorcheck; skip them
        idx = 0 if r["metric"] == "cases" else 1
        span = (hd - start).days
        seen = (ANCHOR - start).days
        if seen <= 0:
            continue
        got = SER[ANCHOR][idx] - SER[start][idx]
        proj = got / seen * span
        med = float(r["median"])
        print(f"   {rnd} {r['metric']:6s} {r['horizon']} -> {hd}: {seen}/{span} days observed, "
              f"{got:4.0f} so far, pro-rata {proj:6.1f} vs median {med:6.0f}  "
              f"ratio {proj/med:.3f}")

print("\nO. WEEKDAY PROFILE OF 1-DAY REPORTED INCREMENTS (last 56 days) ---------------")
names = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
buckets = {i: [] for i in range(7)}
bd = {i: [] for i in range(7)}
for i in range(1, len(obs)):
    d1, d2 = obs[i-1][0], obs[i][0]
    if (d2 - d1).days != 1 or (ANCHOR - d2).days >= 56:
        continue
    buckets[d2.weekday()].append(obs[i][1] - obs[i-1][1])
    bd[d2.weekday()].append(obs[i][2] - obs[i-1][2])
allc = [v for b in buckets.values() for v in b]
alld = [v for b in bd.values() for v in b]
for i in range(7):
    if not buckets[i]:
        continue
    print(f"   {names[i]}: n={len(buckets[i]):2d}  cases mean {np.mean(buckets[i]):6.2f} "
          f"(x{np.mean(buckets[i])/np.mean(allc):.3f} of overall)   "
          f"deaths mean {np.mean(bd[i]):5.2f} (x{np.mean(bd[i])/np.mean(alld):.3f})")
print(f"   overall mean cases {np.mean(allc):.2f}/d, deaths {np.mean(alld):.2f}/d over {len(allc)} 1-day steps")

json.dump({"anchor": [ANCHOR.isoformat(), AC, AD],
           "sunday_weeks": [[w[0].isoformat(), w[1], w[2]] for w in sun_weeks],
           "partial_week": {"from": last_sun.isoformat(), "to": ANCHOR.isoformat(),
                            "days": nd, "cases": part_c, "deaths": part_d}},
          open(REPO / "reasoning/code/numbers_diag2_2026-10-27.json", "w"), indent=1)
print("\nwrote reasoning/code/numbers_diag2_2026-10-27.json")
