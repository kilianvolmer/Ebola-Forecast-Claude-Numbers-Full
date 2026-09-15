#!/usr/bin/env python3
"""Revision / reporting triangle for the in-repo DRC daily series.

The repository's own git history holds EIGHT weekly snapshots of
data/processed/DRC_numerical_data_daily.csv (the "Sync processed from
kilianvolmer/Ebola-Data-Claude" commits).  Each snapshot is a vintage of the
same report-date series, so the set of them IS a revision triangle: rows =
report date, columns = as-of vintage.  That is the closest thing to a reporting
triangle the repository contains, and it lets three things be MEASURED rather
than assumed:

  1. whether an already-published cumulative value is ever restated
     (structural assumption of the delay model);
  2. how fast previously-EMPTY leading-edge cells fill in;
  3. chain-ladder-style development factors for the weekly report-date total of
     an epi week, from its first vintage to its latest.

Caveat, stated here and carried into the write-up: this is DATA-AVAILABILITY
backfill in the aggregator/mirror, not occurrence-to-report epidemiological
delay.  It bounds and shapes the horizon-0 estimate but is not identical to it.
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import subprocess
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
REL = "data/processed/DRC_numerical_data_daily.csv"
CASES = "national_cumulative_confirmed_cases"
DEATHS = "national_cumulative_confirmed_deaths"
RECOV = "national_cumulative_recovered_cases"


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args],
                          capture_output=True, text=True, check=True).stdout


commits = []
for line in git("log", "--format=%H %cI", "--", REL).strip().splitlines():
    h, iso = line.split()
    commits.append((h, dt.date.fromisoformat(iso[:10])))
commits.reverse()                                    # oldest first

vint = []
for h, cdate in commits:
    blob = git("show", f"{h}:{REL}")
    d = {}
    for r in csv.DictReader(io.StringIO(blob)):
        day = dt.date.fromisoformat(r["date"])
        d[day] = tuple(int(r[c]) if r[c].strip() else None
                       for c in (CASES, DEATHS, RECOV))
    vint.append((cdate, max(d), d))

print("=" * 78)
print("vintages of " + REL)
print("=" * 78)
for cdate, last, d in vint:
    print(f"  as-of {cdate}  rows {len(d):3}  last report date {last}")

# ------------------------------------------------------------------ 1  restatements
print("\n" + "=" * 78)
print("1  RESTATEMENTS: a cell non-empty in vintage v and DIFFERENT in v+1")
print("=" * 78)
names = ("cases", "deaths", "recov")
nrest = 0
for (d0, _, a), (d1, _, b) in zip(vint, vint[1:]):
    for day in sorted(set(a) & set(b)):
        for i, nm in enumerate(names):
            if a[day][i] is not None and b[day][i] is not None \
                    and a[day][i] != b[day][i]:
                nrest += 1
                print(f"  {d0} -> {d1}   {day}  {nm:6} {a[day][i]} -> {b[day][i]}")
print(f"  total restatements across seven vintage steps: {nrest}")

# ------------------------------------------------------------------ 2  fills
print("\n" + "=" * 78)
print("2  FILLS: a cell EMPTY (or its row absent) in vintage v, present in v+1")
print("=" * 78)
for (d0, l0, a), (d1, _, b) in zip(vint, vint[1:]):
    fills, newrows = [], []
    for day in sorted(b):
        if day > l0:
            newrows.append(day)
            continue
        prev = a.get(day)
        for i, nm in enumerate(names):
            if b[day][i] is not None and (prev is None or prev[i] is None):
                fills.append((day, nm, b[day][i]))
    print(f"\n  {d0} -> {d1}:  {len(newrows)} new leading-edge rows "
          f"({newrows[0] if newrows else '-'} .. {newrows[-1] if newrows else '-'}), "
          f"{len(fills)} back-fills of already-existing report dates")
    for day, nm, v in fills:
        print(f"      fill  {day}  {nm:6} <- {v}")

# ------------------------------------------------------------------ 3  weekly development
print("\n" + "=" * 78)
print("3  CHAIN-LADDER DEVELOPMENT of the weekly report-date total")
print("=" * 78)


def week_end(d):
    # MMWR-style Sun..Sat: the Saturday on or after d
    return d + dt.timedelta(days=(5 - d.weekday()) % 7)


def interp_at(d, day, idx):
    """cumulative value at `day` in vintage dict d: observed or interpolated."""
    have = sorted(x for x in d if d[x][idx] is not None)
    if not have:
        return None, "none"
    if day in d and d[day][idx] is not None:
        return float(d[day][idx]), "obs"
    before = [x for x in have if x < day]
    after = [x for x in have if x > day]
    if not before or not after:
        return None, "none"
    a, b = before[-1], after[0]
    f = (day - a).days / (b - a).days
    return d[a][idx] + f * (d[b][idx] - d[a][idx]), "interp"


weeks = []
w = dt.date(2026, 6, 27)
while w <= dt.date(2026, 9, 12):
    weeks.append(w)
    w += dt.timedelta(days=7)

for idx, nm in ((0, "cases"), (1, "deaths")):
    print(f"\n--- {nm}: weekly total by vintage (row = epi week ending, "
          f"col = as-of).  'x' = week not yet closed in that vintage")
    hdr = "  week end   " + "".join(f"{v[0].strftime('%m-%d'):>10}" for v in vint)
    print(hdr)
    devs = []
    for we in weeks:
        cells = []
        for cdate, last, d in vint:
            if last < we:
                cells.append(None)
                continue
            v1, s1 = interp_at(d, we, idx)
            v0, s0 = interp_at(d, we - dt.timedelta(days=7), idx)
            cells.append(None if v0 is None or v1 is None else v1 - v0)
        row = "".join("         x" if c is None else f"{c:10.1f}" for c in cells)
        print(f"  {we}  {row}")
        obs = [c for c in cells if c is not None]
        if len(obs) >= 2 and obs[0] > 0:
            devs.append((we, obs[0], obs[-1], obs[-1] / obs[0]))
    print(f"\n  first-vintage -> latest development factors ({nm}):")
    for we, first, latest, f in devs:
        print(f"    week ending {we}:  {first:7.1f} -> {latest:7.1f}   "
              f"factor {f:.4f}   ({100*(f-1):+.1f}%)")
    if devs:
        fs = [f for *_, f in devs]
        print(f"    mean factor {sum(fs)/len(fs):.4f}; "
              f"range {min(fs):.4f}-{max(fs):.4f}")
        # one-step development: vintage at first close -> one week later
        one = []
        for we in weeks:
            cells = []
            for cdate, last, d in vint:
                if last < we:
                    cells.append(None)
                    continue
                v1, _ = interp_at(d, we, idx)
                v0, _ = interp_at(d, we - dt.timedelta(days=7), idx)
                cells.append(None if v0 is None or v1 is None else v1 - v0)
            obs = [c for c in cells if c is not None]
            if len(obs) >= 2 and obs[0] > 0:
                one.append(obs[1] / obs[0])
        print(f"    ONE-STEP (first close -> +1 vintage) factors: "
              + ", ".join(f"{x:.4f}" for x in one))
        print(f"    one-step mean {sum(one)/len(one):.4f}")

# ------------------------------------------------------------------ 4  leading-edge completeness
print("\n" + "=" * 78)
print("4  LEADING-EDGE completeness of each vintage's own final week")
print("=" * 78)
print("  For each vintage v, its most recent CLOSED epi week W(v): the weekly")
print("  total as v saw it, and as the latest vintage sees it now.")
for idx, nm in ((0, "cases"), (1, "deaths")):
    print(f"\n  --- {nm}")
    for cdate, last, d in vint:
        we = last if last.weekday() == 5 else last - dt.timedelta(days=(last.weekday() - 5) % 7)
        v1, s1 = interp_at(d, we, idx)
        v0, s0 = interp_at(d, we - dt.timedelta(days=7), idx)
        n1, _ = interp_at(vint[-1][2], we, idx)
        n0, _ = interp_at(vint[-1][2], we - dt.timedelta(days=7), idx)
        if None in (v0, v1, n0, n1):
            continue
        then, now = v1 - v0, n1 - n0
        print(f"    as-of {cdate}: week ending {we}  then {then:7.1f} ({s0}/{s1})"
              f"  now {now:7.1f}   ratio {then/now if now else float('nan'):.4f}")

# ------------------------------------------------------------------ 5  daily cell availability at the leading edge
print("\n" + "=" * 78)
print("5  How complete was each vintage's own final week, cell-wise?")
print("=" * 78)
for cdate, last, d in vint:
    we = last if last.weekday() == 5 else last - dt.timedelta(days=(last.weekday() - 5) % 7)
    days = [we - dt.timedelta(days=6 - i) for i in range(7)]
    then_c = sum(1 for x in days if d.get(x) and d[x][0] is not None)
    then_d = sum(1 for x in days if d.get(x) and d[x][1] is not None)
    now = vint[-1][2]
    now_c = sum(1 for x in days if now.get(x) and now[x][0] is not None)
    now_d = sum(1 for x in days if now.get(x) and now[x][1] is not None)
    print(f"  as-of {cdate}  week ending {we}:  case cells {then_c}/7 -> {now_c}/7 ; "
          f"death cells {then_d}/7 -> {now_d}/7")
