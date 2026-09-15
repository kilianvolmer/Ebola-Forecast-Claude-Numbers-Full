#!/usr/bin/env python3
"""Reporting-delay / backfill EVIDENCE extraction, forecast_date 2026-09-15.

Reads ONLY data/processed/ (plus the prior run's write-up values, hard-coded in
section G, for the revision check).  No network access.

Cohort week: MMWR-style Sun 2026-09-06 .. Sat 2026-09-12.

Sections
  0  load + mechanical validation of the daily series (monotonicity, ordering,
     coverage, calendar gaps) + the metadata mis-parse audit
  A  MMWR (Sun-Sat) weekly report-date totals, DRC
  B  within-week per-day increments and genuine-vs-smeared dispersion
  C  batch ("dump") detection and the recoverable-share lower bound
  D  pipeline stocks (suspected under investigation / in isolation)
  E  death-attribution signals (apparent CFR, weekly d:c, resolved-outcome CFR)
  F  sitrep cadence from the metadata fallback logs
  G  revision check against the values written down in the 2026-09-08 file
  H  Uganda cadence / staleness
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import statistics as st
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DRC_CSV = ROOT / "data/processed/DRC_numerical_data_daily.csv"
DRC_META = ROOT / "data/processed/DRC_numerical_data_daily_metadata.json"
OUTDATED = ROOT / "data/processed/outdated_INSP_reports.csv"
UG_CASES = ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv"
UG_SNAP = ROOT / "data/processed/uganda/numerical_data_uganda_numerical_values.csv"
UG_META = ROOT / "data/processed/uganda/numerical_data_uganda_metadata.json"

FORECAST_DATE = dt.date(2026, 9, 15)
WEEK_END = dt.date(2026, 9, 12)           # Saturday; cohort week Sun 09-06 .. Sat 09-12

COLS = ["national_cumulative_confirmed_cases",
        "national_cumulative_confirmed_deaths",
        "national_cumulative_recovered_cases",
        "national_cumulative_suspected_cases",
        "national_cumulative_suspected_deaths",
        "national_suspected_cases_in_isolation",
        "national_suspected_cases_under_investigation"]
SHORT = {"national_cumulative_confirmed_cases": "cases",
         "national_cumulative_confirmed_deaths": "deaths",
         "national_cumulative_recovered_cases": "recov"}


def hr(t):
    print("\n" + "=" * 78)
    print(t)
    print("=" * 78)


# --------------------------------------------------------------- 0  load
hr("0  DRC daily series -- load and mechanical validation")
rows = []
with DRC_CSV.open() as fh:
    for r in csv.DictReader(fh):
        d = dt.date.fromisoformat(r["date"])
        vals = {}
        for c in COLS:
            v = r[c].strip()
            vals[c] = int(v) if v else None
        rows.append((d, vals))
rows.sort()
print(f"rows {len(rows)}   span {rows[0][0]} .. {rows[-1][0]}")
print(f"latest values: cases {rows[-1][1]['national_cumulative_confirmed_cases']}  "
      f"deaths {rows[-1][1]['national_cumulative_confirmed_deaths']}  "
      f"recov {rows[-1][1]['national_cumulative_recovered_cases']}")

series = {c: {d: v[c] for d, v in rows if v[c] is not None} for c in COLS}
print("\ncoverage of the three cumulative counters (2026-08-01 onward):")
ndays_aug = sum(1 for d, _ in rows if d >= dt.date(2026, 8, 1))
for c in ("national_cumulative_confirmed_cases",
          "national_cumulative_confirmed_deaths",
          "national_cumulative_recovered_cases"):
    have = [d for d in series[c] if d >= dt.date(2026, 8, 1)]
    missing = sorted(d for d, _ in rows if d >= dt.date(2026, 8, 1) and d not in series[c])
    print(f"  {SHORT[c]:6}: {len(have)} of {ndays_aug} days"
          f"   missing {[m.isoformat() for m in missing]}")

viol = []
for c in ("national_cumulative_confirmed_cases",
          "national_cumulative_confirmed_deaths",
          "national_cumulative_recovered_cases"):
    ds = sorted(series[c])
    for a, b in zip(ds, ds[1:]):
        if series[c][b] < series[c][a]:
            viol.append((SHORT[c], a, series[c][a], b, series[c][b]))
print(f"\nmonotonicity violations on cases/deaths/recovered: {len(viol)}")
for v in viol:
    print("   ", v)

order = []
for d, v in rows:
    a = v["national_cumulative_confirmed_cases"]
    b = v["national_cumulative_confirmed_deaths"]
    c = v["national_cumulative_recovered_cases"]
    if a is not None and b is not None and not (a > b):
        order.append((d, "cases<=deaths", a, b))
    if b is not None and c is not None and not (b > c):
        order.append((d, "deaths<=recov", b, c))
print(f"cases>deaths>recovered ordering violations: {len(order)}")
for v in order:
    print("   ", v)

allday = {d for d, _ in rows}
gaps = []
d = rows[0][0]
while d <= rows[-1][0]:
    if d not in allday:
        gaps.append(d)
    d += dt.timedelta(days=1)
print(f"\ncalendar days with NO row at all inside the span: {len(gaps)} -> "
      f"{[g.isoformat() for g in gaps]}")

CASES = "national_cumulative_confirmed_cases"
DEATHS = "national_cumulative_confirmed_deaths"
RECOV = "national_cumulative_recovered_cases"
ISO = "national_suspected_cases_in_isolation"
UNDER = "national_suspected_cases_under_investigation"

meta = json.loads(DRC_META.read_text())
hr("0b  metadata mis-parse audit: what the INSP fallback grid offered vs what "
   "the processed file kept")
fb = meta["insp_fallback"]
print(f"  insp_fallback date {fb['date']}  sitrep N.{fb['report_number']}")
print(f"    grid values offered: {fb['values']}")
fbd = dt.date.fromisoformat(fb["date"])
for k, v in fb["values"].items():
    kept = series.get(k, {}).get(fbd)
    print(f"    {k:<46} offered {v:>8}   kept in processed file: {kept}")
print("  (a value offered by the grid scrape but NOT kept is one the pipeline "
      "rejected, e.g. on monotonicity.)")


def val(metric, d):
    return series[metric].get(d)


def interp(metric, d):
    """(value, 'obs'|'interp'|'none', lo, hi) for a cumulative counter."""
    if d in series[metric]:
        return series[metric][d], "obs", series[metric][d], series[metric][d]
    ds = sorted(series[metric])
    before = [x for x in ds if x < d]
    after = [x for x in ds if x > d]
    if not before or not after:
        return None, "none", None, None
    a, b = before[-1], after[0]
    va, vb = series[metric][a], series[metric][b]
    f = (d - a).days / (b - a).days
    return va + f * (vb - va), f"interp({a}..{b})", va, vb


# --------------------------------------------------------------- A  weekly
hr("A  MMWR-style weekly report-date totals (Sun..Sat), DRC")
weeks = []
we = dt.date(2026, 6, 27)
while we <= WEEK_END:
    weeks.append(we)
    we += dt.timedelta(days=7)

print(f"{'week ending':<12} {'cases':>8} {'deaths':>8} {'d:c':>6} {'recov':>7} "
      f"{'open src':>18} {'close src':>18}")
weekly = {}
for we in weeks:
    ws = we - dt.timedelta(days=7)          # previous Saturday = opening boundary
    out = {}
    for metric, tag in ((CASES, "cases"), (DEATHS, "deaths"), (RECOV, "recov")):
        v0, s0, _, _ = interp(metric, ws)
        v1, s1, lo1, hi1 = interp(metric, we)
        out[tag] = (None if v0 is None or v1 is None else v1 - v0, s0, s1)
    weekly[we] = out
    c = out["cases"][0]
    dd = out["deaths"][0]
    rc = out["recov"][0]
    print(f"{we.isoformat():<12} {('' if c is None else f'{c:.1f}'):>8} "
          f"{('' if dd is None else f'{dd:.1f}'):>8} "
          f"{('' if not c else f'{dd/c:.3f}'):>6} "
          f"{('' if rc is None else f'{rc:.1f}'):>7} "
          f"{out['cases'][1]:>18} {out['cases'][2]:>18}")

print("\nper-day flow and week-on-week ratio:")
prev = None
for we in weeks:
    c = weekly[we]["cases"][0]
    dd = weekly[we]["deaths"][0]
    if c is None:
        continue
    line = f"  {we}  cases/day {c/7:7.2f}   deaths/day {dd/7:7.2f}"
    if prev:
        line += f"   ratio vs prev: cases {c/prev[0]:.3f}  deaths {dd/prev[1]:.3f}"
    print(line)
    prev = (c, dd)

# --------------------------------------------------------------- B  within week
hr("B  cohort week per-day increments (Sun 2026-09-06 .. Sat 2026-09-12)")
cohort = [WEEK_END - dt.timedelta(days=6 - i) for i in range(7)]
print(f"{'date':<12} {'dow':<4} {'cases inc':>22} {'deaths inc':>22}")
genuine = {"cases": [], "deaths": []}
for d in cohort:
    line = f"{d.isoformat():<12} {d.strftime('%a'):<4}"
    for metric, tag in ((CASES, "cases"), (DEATHS, "deaths")):
        ds = sorted(series[metric])
        before = [x for x in ds if x < d]
        if d in series[metric] and before:
            p = before[-1]
            inc = series[metric][d] - series[metric][p]
            span = (d - p).days
            if span == 1:
                genuine[tag].append(inc)
                line += f"{('+%d (genuine)' % inc):>22}"
            else:
                line += f"{('+%d /%dd = %.1f/d' % (inc, span, inc/span)):>22}"
        else:
            line += f"{'(no value)':>22}"
    print(line)

hr("B2  genuine single-day dispersion by week (cases and deaths)")
print(f"{'week ending':<12} {'metric':<7} {'n gen':>6} {'mean':>8} {'sd':>7} {'CV':>7}")
for we in weeks[-6:]:
    for metric, tag in ((CASES, "cases"), (DEATHS, "deaths")):
        days = [we - dt.timedelta(days=6 - i) for i in range(7)]
        incs = []
        for d in days:
            ds = sorted(series[metric])
            before = [x for x in ds if x < d]
            if d in series[metric] and before and (d - before[-1]).days == 1:
                incs.append(series[metric][d] - series[metric][before[-1]])
        if len(incs) >= 2:
            m, s = st.mean(incs), st.stdev(incs)
            print(f"{we.isoformat():<12} {tag:<7} {len(incs):>6} {m:>8.1f} {s:>7.1f} "
                  f"{s/m:>7.3f}   values {incs}")
        else:
            print(f"{we.isoformat():<12} {tag:<7} {len(incs):>6} "
                  f"{'-- not a statistic --':>24}")

# --------------------------------------------------------------- C  dumps
hr("C  batch / dump detection (per-day increment > 2.0x trailing 7-day median "
   "AND >= 30 events above it)")


def per_day_increments(metric):
    ds = sorted(series[metric])
    out = []
    for a, b in zip(ds, ds[1:]):
        span = (b - a).days
        out.append((b, (series[metric][b] - series[metric][a]) / span, span))
    return out


dumps = {}
for metric, tag in ((CASES, "cases"), (DEATHS, "deaths")):
    inc = per_day_increments(metric)
    found = []
    for i, (d, v, span) in enumerate(inc):
        if span != 1:
            continue
        trail = [x for _, x, sp in inc[max(0, i - 7):i]]
        if len(trail) < 4:
            continue
        med = st.median(trail)
        if v > 2.0 * med and (v - med) >= 30:
            found.append((d, v, med, v - med))
    dumps[tag] = found
    print(f"\n{tag}: {len(found)} dumps")
    for d, v, med, ex in found:
        print(f"   {d}  +{v:.0f}  (trailing median {med:.0f}, excess {ex:.0f})")

print("\nnear-misses inside the cohort week (ratio to trailing 7-day median):")
for metric, tag in ((CASES, "cases"), (DEATHS, "deaths")):
    inc = per_day_increments(metric)
    for i, (d, v, span) in enumerate(inc):
        if d not in cohort or span != 1:
            continue
        trail = [x for _, x, sp in inc[max(0, i - 7):i]]
        med = st.median(trail) if trail else float("nan")
        print(f"   {tag:6} {d}  +{v:.0f}  trailing median {med:.0f}  "
              f"ratio {v/med:.2f}  excess {v-med:+.0f}")

print("\nrecoverable-share LOWER BOUND from visible batch excess:")
for tag in ("cases", "deaths"):
    for nweeks, label in ((4, "4 weeks"), (8, "8 weeks")):
        w0 = WEEK_END - dt.timedelta(days=7 * nweeks)
        tot = sum(weekly[we][tag][0] for we in weeks[-nweeks:]
                  if weekly[we][tag][0] is not None)
        ex = sum(x for d, _, _, x in dumps[tag] if d > w0)
        print(f"   {tag:6} {label}: {ex:.0f} / {tot:.0f} = {100*ex/tot:.1f}%")
    if dumps[tag]:
        last = dumps[tag][-1][0]
        print(f"   {tag:6} last dump {last} = {(WEEK_END-last).days} d before week end")
    sp = [(b[0] - a[0]).days for a, b in zip(dumps[tag], dumps[tag][1:])]
    if sp:
        print(f"   {tag:6} dump spacing (d): {sp}   median {st.median(sp):.0f}")

# --------------------------------------------------------------- D  pipeline
hr("D  pipeline stocks")
for metric, name in ((UNDER, "suspected under investigation"), (ISO, "suspected in isolation")):
    ds = sorted(series[metric])
    print(f"\n{name}: last value {series[metric][ds[-1]]} on {ds[-1]} "
          f"({(FORECAST_DATE-ds[-1]).days} d stale at forecast_date, "
          f"{(WEEK_END-ds[-1]).days} d vs week end)")
    print("  last 12 readings: " + ", ".join(
        f"{d.strftime('%m-%d')}={series[metric][d]}" for d in ds[-12:]))
    print(f"  series max {max(series[metric].values())} on "
          f"{max(series[metric], key=lambda d: series[metric][d])}")

print("\nisolation-stock weekly mean vs weekly confirmations:")
for we in weeks[-6:]:
    days = [we - dt.timedelta(days=6 - i) for i in range(7)]
    vv = [series[ISO][d] for d in days if d in series[ISO]]
    c = weekly[we]["cases"][0]
    if vv and c:
        print(f"  {we}  iso mean {st.mean(vv):7.1f} (n={len(vv)})   cases {c:6.1f}   "
              f"stock/cases {st.mean(vv)/c:.3f}")

# --------------------------------------------------------------- E  CFR
hr("E  death-attribution signals")
print("apparent cumulative CFR (deaths/cases) at week ends, and its drift:")
prev = None
for we in weeks:
    c, sc, _, _ = interp(CASES, we)
    dd, sd, _, _ = interp(DEATHS, we)
    if c is None or dd is None:
        continue
    cfr = dd / c
    line = f"  {we}  cases {c:8.1f}  deaths {dd:8.1f}  CFR {cfr:.4f}"
    if prev:
        line += f"   drift {(cfr-prev)/7:+.5f}/day"
    print(line)
    prev = cfr

print("\nresolved-outcome CFR = deaths / (deaths + recoveries), and unresolved:")
for we in weeks[-6:]:
    c, sc, _, _ = interp(CASES, we)
    dd, sd, _, _ = interp(DEATHS, we)
    rc, sr, _, _ = interp(RECOV, we)
    if None in (c, dd, rc):
        print(f"  {we}  -- recoveries unavailable ({sr}) --")
        continue
    print(f"  {we}  resolved CFR {dd/(dd+rc):.4f}   unresolved "
          f"{c-dd-rc:8.1f} of {c:8.1f} = {(c-dd-rc)/c:.3f}   recov src {sr}")

print("\nweekly death:case ratio, and 4-week pooled:")
for we in weeks[-6:]:
    c = weekly[we]["cases"][0]
    dd = weekly[we]["deaths"][0]
    if c:
        print(f"  {we}  weekly d:c {dd/c:.4f}", end="")
        i = weeks.index(we)
        w4 = weeks[max(0, i - 3):i + 1]
        cc = sum(weekly[w]["cases"][0] for w in w4 if weekly[w]["cases"][0])
        ddd = sum(weekly[w]["deaths"][0] for w in w4 if weekly[w]["deaths"][0])
        print(f"   4-week pooled {ddd/cc:.4f}")

# --------------------------------------------------------------- F  cadence
hr("F  sitrep cadence (from the metadata fallback logs)")
recs = []
for blk in ("insp_fallback",):
    e = meta.get(blk)
    if e:
        recs.append(e)
recs += meta.get("insp_gap_fallbacks", [])
recs += meta.get("insp_parser_preferred_overrides", [])
seen = {}
for e in recs:
    if e.get("report_number"):
        seen[dt.date.fromisoformat(e["date"])] = int(e["report_number"])
for e in meta.get("github_parser_conflicts", []):
    if e.get("report_number"):
        seen.setdefault(dt.date.fromisoformat(e["date"]), int(e["report_number"]))
ks = sorted(seen)
print("date -> sitrep number (all dates recorded in the metadata):")
for d in ks:
    print(f"   {d}  N.{seen[d]}")
if len(ks) >= 2:
    a, b = ks[0], ks[-1]
    print(f"\nN.{seen[a]} = {a}  ->  N.{seen[b]} = {b}: "
          f"{seen[b]-seen[a]} report numbers across {(b-a).days} days = "
          f"{(seen[b]-seen[a])/(b-a).days:.3f} sitreps/day")
inside = [d for d in ks if WEEK_END - dt.timedelta(days=6) <= d <= WEEK_END]
print(f"\nsitreps recorded INSIDE the cohort week: "
      f"{[(d.isoformat(), seen[d]) for d in inside]}")
print(f"latest metadata fallback: date {meta['insp_fallback']['date']} "
      f"N.{meta['insp_fallback']['report_number']} "
      f"{meta['insp_fallback']['post_url']}")
print("\nmirror latest_date per indicator (GitHub curated feed):")
for fn, f in meta["github"]["files"].items():
    print(f"   {f['column']:<46} {f['latest_date']}  = {f['latest_value']}")

hr("F2  outdated_INSP_reports.csv (retrospective re-issues)")
n_out = 0
with OUTDATED.open() as fh:
    for r in csv.DictReader(fh):
        n_out += 1
        print("  ", r["moved_at"][:10], r["filename"], "superseded_by",
              r["superseded_by_filename"])
print(f"  entries: {n_out}")

# --------------------------------------------------------------- G  revisions
hr("G  revision check against the 2026-09-08 write-up")
# Values as written down in reasoning/2026-09-08_future-underreporting-full.md
# (sections 1.1, 3.1 and 3.2) -- what the data file said one week ago.
PRIOR_DAILY = {          # date -> (cases, deaths, recov) as used last run
    "2026-08-29": (6041, 2911, 1366),
    "2026-08-30": (6100, 2950, 1383),
    "2026-08-31": (6186, 3007, 1409),
    "2026-09-01": (6250, 3039, 1439),
    "2026-09-02": (6342, 3072, 1475),
    "2026-09-03": (6436, 3095, 1495),
    "2026-09-04": (6522, 3134, 1516),
    "2026-09-05": (6604, 3175, 1548),
}
PRIOR_WEEKLY = {         # week ending -> (cases, deaths) as published last run
    "2026-07-25": (856, 475), "2026-08-01": (548, 252), "2026-08-08": (546, 303),
    "2026-08-15": (651, 365), "2026-08-22": (569, 317), "2026-08-29": (527, 269),
    "2026-09-05": (563, 264),
}
print("daily cells: prior write-up vs today's file")
for k, (pc, pd_, pr) in PRIOR_DAILY.items():
    d = dt.date.fromisoformat(k)
    now = (series[CASES].get(d), series[DEATHS].get(d), series[RECOV].get(d))
    tag = "same" if (pc, pd_, pr) == now else "CHANGED"
    print(f"   {k}  prior {str((pc, pd_, pr)):<24} now {str(now):<24} {tag}")
print("\nweekly totals: prior write-up vs today's recomputation")
for k, (pc, pd_) in PRIOR_WEEKLY.items():
    we = dt.date.fromisoformat(k)
    nc = weekly[we]["cases"][0]
    nd = weekly[we]["deaths"][0]
    print(f"   {k}  prior cases {pc:>7} deaths {pd_:>5}   now cases "
          f"{('' if nc is None else f'{nc:.1f}'):>7} deaths "
          f"{('' if nd is None else f'{nd:.1f}'):>5}"
          f"   {'same' if (nc == pc and nd == pd_) else 'REVISED'}")

# --------------------------------------------------------------- H  Uganda
hr("H  Uganda")
um = json.loads(UG_META.read_text())
print(json.dumps(um, indent=2))
ug = []
with UG_CASES.open() as fh:
    for r in csv.DictReader(fh):
        ug.append((dt.date.fromisoformat(r["date"]), int(r["new_confirmed_cases"]),
                   int(r["cumulative_confirmed_cases"])))
last_case = max(d for d, n, _ in ug if n > 0)
print(f"\ncase series rows {len(ug)}  span {ug[0][0]} .. {ug[-1][0]}  cumulative {ug[-1][2]}")
print(f"last day with a new case: {last_case}  "
      f"({(FORECAST_DATE-last_case).days} d before forecast_date; "
      f"42-day countdown completed {last_case + dt.timedelta(days=42)})")
ug_asof = dt.date.fromisoformat(um["dashboard_as_of_date"])
print(f"dashboard as-of {ug_asof} = {(FORECAST_DATE - ug_asof).days} d "
      f"stale at forecast_date; "
      f"{(WEEK_END - dt.timedelta(days=6) - ug_asof).days} d "
      f"before the cohort week starts (day "
      f"{-(WEEK_END - dt.timedelta(days=6) - ug_asof).days} on the cohort clock)")
print("\nsnapshot rows:")
with UG_SNAP.open() as fh:
    for r in csv.DictReader(fh):
        print("  ", {k: v for k, v in r.items() if v})
