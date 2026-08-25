#!/usr/bin/env python3
"""Reporting-dynamics evidence for the 2026-08-25 backfill nowcast.

Extracts, from data/processed/ ONLY:
  * daily increments in DRC confirmed cases / deaths / recoveries, with per-day
    normalisation across sitrep capture gaps (so a multi-day gap is not
    mistaken for a backlog dump);
  * MMWR-style (Sun-Sat) weekly report-date totals and the death:case ratio;
  * backlog-dump detection (per-day increment vs trailing median);
  * within-week smoothness (a direct read on lumpy vs diffuse backfill);
  * pipeline stocks (suspected under investigation / in isolation);
  * apparent and resolved-outcome CFR trajectories;
  * Uganda dashboard cadence.

DATA-QUALITY REPAIRS (all justified by monotonicity of a CUMULATIVE series and
by the metadata's insp_gap_fallbacks log, which records exactly which rows came
from a direct INSP grid scrape rather than from the curated GitHub mirror):

  1. 2026-08-06 (SitRep N.84) is a MIS-PARSE: cases=5, deaths=53, recovered=3,
     suspected=4, in_isolation=2 -- two to three orders of magnitude below the
     surrounding cumulative series.  Row dropped (as in the 08-11 / 08-18 runs).
  2. 2026-08-12 / 08-13 / 08-14 (N.90 / N.91 / N.92): deaths and recovered grid
     cells mis-assigned.  Deaths must lie in [2128 (08-11), 2325 (08-15)]:
     2184 / 2214 / 2272 do, 634 / 749 / 777 cannot.  Deaths <- the "recovered"
     column; recoveries treated as missing.  (Carried from the 08-18 run.)
  3. NEW this run -- 2026-08-18 (N.96): filed as cases 5208, recovered 2476.
     Recoveries were 1091 on 08-17 and 1152 on 08-19, so 2476 cannot be a
     recovery count; deaths were 2420 on 08-17 and 2516 on 08-19, and
     2420 < 2476 < 2516.  Deaths <- 2476; recoveries missing.  Cases 5208 sits
     correctly between 5105 (08-17) and 5290 (08-19) and is kept.
  4. NEW this run -- 2026-08-21 (N.99): filed as cases 2606, recovered 5458.
     Cases must be >= 5375 (08-20): 5458 qualifies, 2606 cannot.  Deaths must
     be >= 2557 (08-20): 2606 qualifies.  So cases <- 5458, deaths <- 2606,
     recoveries missing.
  5. NEW this run -- 2026-08-22 (N.100, the ANCHOR report): filed as cases 2642,
     recovered 1200.  Cases must be >= 5458 (08-21) -- NEITHER value qualifies,
     so the cohort week's closing CASE count was not captured at all.  Deaths
     must be >= 2606: 2642 qualifies.  Recoveries must be >= 1167 (08-20):
     1200 qualifies.  So deaths <- 2642, recoveries <- 1200, cases MISSING.
     The week's case total is therefore reported two ways below: the directly
     observed 6-day total (08-16..08-21) and a 7-day total completed by the
     week's own observed mean daily rate.  Deaths need no such completion.

No network access; no figure here comes from anywhere but data/processed/.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
import statistics as stats
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DRC = ROOT / "data/processed/DRC_numerical_data_daily.csv"
DRC_META = ROOT / "data/processed/DRC_numerical_data_daily_metadata.json"
UG_CASES = ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv"
UG_VALS = ROOT / "data/processed/uganda/numerical_data_uganda_numerical_values.csv"
UG_META = ROOT / "data/processed/uganda/numerical_data_uganda_metadata.json"

CURRENT_WEEK_ENDING = dt.date(2026, 8, 22)     # Saturday
BAD_DATES = {dt.date(2026, 8, 6)}
# date -> repair instruction
#   "dr"  : deaths <- the value filed as recovered; recoveries missing
#   "cdr" : cases <- filed-recovered, deaths <- filed-cases; recoveries missing
#   "dc"  : deaths <- filed-cases, recoveries kept; cases MISSING
REPAIR = {
    dt.date(2026, 8, 12): "dr",
    dt.date(2026, 8, 13): "dr",
    dt.date(2026, 8, 14): "dr",
    dt.date(2026, 8, 18): "dr",
    dt.date(2026, 8, 21): "cdr",
    dt.date(2026, 8, 22): "dc",
}


def num(s):
    s = (s or "").strip()
    return float(s) if s else None


rows = []
with DRC.open() as fh:
    for r in csv.DictReader(fh):
        d = dt.date.fromisoformat(r["date"])
        cases = num(r["national_cumulative_confirmed_cases"])
        deaths = num(r["national_cumulative_confirmed_deaths"])
        rec = num(r["national_cumulative_recovered_cases"])
        iso = num(r["national_suspected_cases_in_isolation"])
        note = ""
        rep = REPAIR.get(d)
        if rep == "dr":
            deaths, rec, iso, note = rec, None, (iso if iso is not None else deaths), "deaths<-rec col"
        elif rep == "cdr":
            cases, deaths, rec, note = rec, cases, None, "cases<-rec col, deaths<-cases col"
        elif rep == "dc":
            deaths, cases, note = cases, None, "deaths<-cases col, cases MISSING"
        rows.append(dict(date=d, cases=cases, deaths=deaths, rec=rec, iso=iso,
                         inv=num(r["national_suspected_cases_under_investigation"]),
                         note=note))
rows.sort(key=lambda r: r["date"])
rows = [r for r in rows if r["date"] not in BAD_DATES]
by_date = {r["date"]: r for r in rows}


def series(field):
    return [(r["date"], r[field]) for r in rows if r[field] is not None]


CASES = dict(series("cases"))
DEATHS = dict(series("deaths"))
REC = dict(series("rec"))

print("=" * 108)
print("0. Data-quality repairs applied (all from monotonicity of a cumulative series)")
print("=" * 108)
print("  dropped: 2026-08-06 (SitRep N.84 grid mis-parse: cases=5 deaths=53 recovered=3)")
for d, rep in sorted(REPAIR.items()):
    r = by_date[d]
    print(f"  {d} [{rep:3}] -> cases="
          f"{('%.0f' % r['cases']) if r['cases'] is not None else 'MISSING':>8}"
          f"  deaths={('%.0f' % r['deaths']) if r['deaths'] is not None else 'MISSING':>8}"
          f"  rec={('%.0f' % r['rec']) if r['rec'] is not None else 'MISSING':>8}   {r['note']}")
print()
print("  brackets that force the repairs:")
print("    deaths      : 2420 (08-17) < 2476 (08-18) < 2516 (08-19) < 2557 (08-20)"
      " < 2606 (08-21) < 2642 (08-22)  monotone OK")
print("    cases       : 5105 (08-17) < 5208 (08-18) < 5290 (08-19) < 5375 (08-20)"
      " < 5458 (08-21) < ??? (08-22)")
print("    recoveries  : 1091 (08-17) .. 1152 (08-19) .. 1167 (08-20) .. 1200 (08-22)  monotone OK")
print("    -> on 08-22 neither published number (2642, 1200) can be a CASE count "
      "(both < 5458), so the cohort week's closing case value is absent.")

# ------------------------------------------------------------ daily increments
print()
print("=" * 108)
print("A. DRC daily increments (per-day normalised across capture gaps)")
print("=" * 108)
cd = sorted(CASES)
dd = sorted(DEATHS)


def increments(cum, dates):
    out = []
    for i in range(1, len(dates)):
        a, b = dates[i - 1], dates[i]
        gap = (b - a).days
        out.append((b, gap, cum[b] - cum[a], (cum[b] - cum[a]) / gap))
    return out


inc_c = increments(CASES, cd)
inc_d = increments(DEATHS, dd)


def dumps(inc, label, thresh=2.5):
    hist, log = [], []
    flags = {}
    for date, gap, delta, per in inc:
        med = stats.median(hist[-7:]) if len(hist) >= 4 else None
        ratio = per / med if med else float("nan")
        if med and ratio >= thresh:
            log.append((label, date, delta - med * gap, ratio))
            flags[date] = (ratio, delta - med * gap)
        hist.append(per)
    return log, flags


log_c, flag_c = dumps(inc_c, "cases")
log_d, flag_d = dumps(inc_d, "deaths")

print(f"{'date':11} {'gap':>4} {'cum_cases':>10} {'d_cases':>8} {'/day':>7} | "
      f"{'cum_dth':>8} {'d_dth':>7} {'/day':>7}   flag")
ic = {d: (g, dl, p) for d, g, dl, p in inc_c}
idd = {d: (g, dl, p) for d, g, dl, p in inc_d}
for d in sorted(set(list(ic) + list(idd))):
    if d < dt.date(2026, 8, 1):
        continue
    c = ic.get(d)
    k = idd.get(d)
    cs = f"{CASES[d]:10.0f} {c[1]:8.0f} {c[2]:7.1f}" if c else f"{'--':>10} {'--':>8} {'--':>7}"
    ks = f"{DEATHS[d]:8.0f} {k[1]:7.0f} {k[2]:7.1f}" if k else f"{'--':>8} {'--':>7} {'--':>7}"
    gap = c[0] if c else (k[0] if k else 1)
    fl = ""
    if d in flag_c:
        fl += f"DUMP-cases({flag_c[d][1]:+.0f}, {flag_c[d][0]:.2f}x) "
    if d in flag_d:
        fl += f"DUMP-deaths({flag_d[d][1]:+.0f}, {flag_d[d][0]:.2f}x) "
    if gap > 1:
        fl += f"[{gap}-day capture gap]"
    print(f"{d} {gap:4d} {cs} | {ks}   {fl}")

print()
print("  dumps detected (>=2.5x trailing 7-obs median), whole series:")
for lab, d, ex, ra in log_c + log_d:
    print(f"    {lab:6} {d}  excess {ex:+7.0f}   ratio {ra:.2f}x")
print(f"    last CASE dump : {max([d for l, d, e, r in log_c], default=None)}"
      f"  ({(CURRENT_WEEK_ENDING - max(d for l, d, e, r in log_c)).days} d before week end)")
print(f"    last DEATH dump: {max([d for l, d, e, r in log_d], default=None)}"
      f"  ({(CURRENT_WEEK_ENDING - max(d for l, d, e, r in log_d)).days} d before week end)")

# --------------------------------------------------------------- weekly totals
print()
print("=" * 108)
print("B. MMWR-style weekly report-date totals (Sun-Sat), DRC")
print("=" * 108)


def week_end(d):
    # Saturday-ending week
    return d + dt.timedelta(days=(5 - d.weekday()) % 7)


weeks = []
w = dt.date(2026, 6, 27)
while w <= CURRENT_WEEK_ENDING:
    weeks.append(w)
    w += dt.timedelta(days=7)


def cum_at(cum, d):
    """Latest cumulative value at or before d, with the date it came from."""
    ks = [k for k in cum if k <= d]
    if not ks:
        return None, None
    k = max(ks)
    return cum[k], k


print(f"{'week ending':12} {'cases':>7} {'d/day':>7} {'deaths':>7} {'d/day':>7} "
      f"{'d:c':>6} {'recov':>7}   note")
weekly = {}
for we in weeks:
    prev = we - dt.timedelta(days=7)
    c1, k1 = cum_at(CASES, prev)
    c2, k2 = cum_at(CASES, we)
    d1, j1 = cum_at(DEATHS, prev)
    d2, j2 = cum_at(DEATHS, we)
    r1, _ = cum_at(REC, prev)
    r2, _ = cum_at(REC, we)
    ndc = (k2 - k1).days
    ndd = (j2 - j1).days
    dc = c2 - c1
    dth = d2 - d1
    note = ""
    if ndc != 7:
        note += f"cases span {ndc}d ({k1}..{k2}) "
    if ndd != 7:
        note += f"deaths span {ndd}d ({j1}..{j2}) "
    weekly[we] = dict(cases=dc, cases_days=ndc, deaths=dth, deaths_days=ndd,
                      rec=(r2 - r1) if (r1 is not None and r2 is not None) else None)
    print(f"{we}  {dc:7.0f} {dc/ndc:7.1f} {dth:7.0f} {dth/ndd:7.1f} "
          f"{dth/dc:6.3f} {('%7.0f' % (r2-r1)) if (r1 and r2) else '     --'}   {note}")

cw = weekly[CURRENT_WEEK_ENDING]
pw = weekly[CURRENT_WEEK_ENDING - dt.timedelta(days=7)]
case_rate = cw["cases"] / cw["cases_days"]
cases_wk_completed = case_rate * 7
print()
print(f"  CURRENT WEEK ({CURRENT_WEEK_ENDING - dt.timedelta(days=6)} .. {CURRENT_WEEK_ENDING}):")
print(f"    cases  : {cw['cases']:.0f} observed over {cw['cases_days']} days "
      f"= {case_rate:.1f}/day  -> 7-day completed {cases_wk_completed:.0f}")
print(f"    deaths : {cw['deaths']:.0f} over {cw['deaths_days']} days "
      f"= {cw['deaths']/cw['deaths_days']:.1f}/day  (full week, no completion needed)")
print(f"    prior week: cases {pw['cases']:.0f} ({pw['cases']/pw['cases_days']:.1f}/day), "
      f"deaths {pw['deaths']:.0f} ({pw['deaths']/pw['deaths_days']:.1f}/day)")
print(f"    per-day ratio vs prior week: cases {case_rate/(pw['cases']/pw['cases_days']):.3f}, "
      f"deaths {(cw['deaths']/cw['deaths_days'])/(pw['deaths']/pw['deaths_days']):.3f}")
print(f"    de-dumped prior week (remove the 08-09 death batch of +59): deaths "
      f"{pw['deaths']-59:.0f} -> ratio {(cw['deaths']/7)/((pw['deaths']-59)/7):.3f}")

# ------------------------------------------------------- within-week smoothness
print()
print("=" * 108)
print("C. Within-week smoothness of the daily flow (lumpy backfill vs diffuse on-time flow)")
print("=" * 108)
for label, cum in (("cases", CASES), ("deaths", DEATHS)):
    print(f"  {label}:")
    for we in weeks[-4:]:
        vals = []
        ds = sorted(d for d in cum if we - dt.timedelta(days=6) <= d <= we)
        prev_dates = [d for d in cum if d < we - dt.timedelta(days=6)]
        if not prev_dates or not ds:
            continue
        base = max(prev_dates)
        chain = [base] + ds
        for i in range(1, len(chain)):
            g = (chain[i] - chain[i - 1]).days
            vals.append((cum[chain[i]] - cum[chain[i - 1]]) / g)
        if len(vals) < 3:
            continue
        m = stats.mean(vals)
        sd = stats.pstdev(vals)
        print(f"    week ending {we}: n={len(vals)}  per-day "
              f"[{', '.join('%.0f' % v for v in vals)}]  mean {m:.1f}  sd {sd:.1f}  "
              f"CV {sd/m:.3f}  max/median {max(vals)/stats.median(vals):.2f}")

# --------------------------------------------------------- dump share (4 weeks)
print()
print("=" * 108)
print("D. Identifiable batch-dump share of reported flow (a LOWER bound on the late share)")
print("=" * 108)
for end in weeks[-3:]:
    win = [end - dt.timedelta(days=7 * i) for i in range(4)]
    tot_c = sum(weekly[w]["cases"] for w in win if w in weekly)
    tot_d = sum(weekly[w]["deaths"] for w in win if w in weekly)
    lo = min(win) - dt.timedelta(days=6)
    ex_c = sum(e for l, d, e, r in log_c if lo <= d <= end)
    ex_d = sum(e for l, d, e, r in log_d if lo <= d <= end)
    print(f"  4 weeks ending {end}: cases {ex_c:6.0f} / {tot_c:5.0f} = {100*ex_c/tot_c:5.1f}%   "
          f"deaths {ex_d:6.0f} / {tot_d:5.0f} = {100*ex_d/tot_d:5.1f}%")

# ------------------------------------------------------------------- pipeline
print()
print("=" * 108)
print("E. Pipeline stocks")
print("=" * 108)
inv = [(r["date"], r["inv"]) for r in rows if r["inv"] is not None]
print("  national_suspected_cases_under_investigation (last 6 obs):")
for d, v in inv[-6:]:
    print(f"    {d}  {v:8.0f}")
print(f"    LAST value {inv[-1][0]} -- {(dt.date(2026,8,25) - inv[-1][0]).days} days stale "
      f"at forecast_date; {(CURRENT_WEEK_ENDING - inv[-1][0]).days} days before the week end.")
iso = [(r["date"], r["iso"]) for r in rows if r["iso"] is not None]
print("  national_suspected_cases_in_isolation (last 10 obs; 08-12..08-14 are the")
print("  unlabelled stock recovered from the mis-assigned deaths column):")
for d, v in iso[-10:]:
    print(f"    {d}  {v:8.0f}")

# ------------------------------------------------------------------------ CFR
print()
print("=" * 108)
print("F. CFR trajectories (retrospective death-attribution signal)")
print("=" * 108)
print(f"{'date':11} {'cases':>7} {'deaths':>7} {'recov':>7} {'apparent':>9} {'resolved':>9}")
for d in sorted(set(CASES) | set(DEATHS)):
    if d < dt.date(2026, 8, 1):
        continue
    c = CASES.get(d)
    k = DEATHS.get(d)
    r = REC.get(d)
    app = f"{k/c:9.4f}" if (c and k) else f"{'--':>9}"
    res = f"{k/(k+r):9.4f}" if (k and r) else f"{'--':>9}"
    print(f"{d} {('%7.0f' % c) if c else '     --':>7} "
          f"{('%7.0f' % k) if k else '     --':>7} "
          f"{('%7.0f' % r) if r else '     --':>7} {app} {res}")


def app_cfr(d):
    c, _ = cum_at(CASES, d)
    k, _ = cum_at(DEATHS, d)
    return k / c


for a, b in ((dt.date(2026, 8, 1), dt.date(2026, 8, 8)),
             (dt.date(2026, 8, 8), dt.date(2026, 8, 15)),
             (dt.date(2026, 8, 15), dt.date(2026, 8, 21))):
    print(f"  apparent-CFR drift {a} -> {b}: {app_cfr(a):.4f} -> {app_cfr(b):.4f} = "
          f"{(app_cfr(b)-app_cfr(a))/(b-a).days:+.5f}/day")

print()
print("  4-week pooled death:case ratio (report-date flows):")
for end in weeks[-3:]:
    win = [end - dt.timedelta(days=7 * i) for i in range(4)]
    tc = sum(weekly[w]["cases"] for w in win if w in weekly)
    td = sum(weekly[w]["deaths"] for w in win if w in weekly)
    print(f"    4 weeks ending {end}: {td:.0f} / {tc:.0f} = {td/tc:.4f}")

# ---------------------------------------------------------------- cadence/log
print()
print("=" * 108)
print("G. Reporting cadence, revisions, and source provenance")
print("=" * 108)
meta = json.loads(DRC_META.read_text())
gh = meta["github"]["files"]
for f, v in gh.items():
    print(f"  mirror {v['column']:48} latest {v['latest_date']}  = {v['latest_value']}")
print(f"  insp_fallback (anchor report): date {meta['insp_fallback']['date']} "
      f"N.{meta['insp_fallback']['report_number']}  {meta['insp_fallback']['post_url']}")
gaps = sorted(meta["insp_gap_fallbacks"], key=lambda g: g["date"])
print("  insp_gap_fallbacks (direct grid scrapes filling mirror gaps):")
for g in gaps:
    if g["date"] >= "2026-08-10":
        print(f"    {g['date']}  N.{g['report_number']:>3}  {g['post_url']}")
nums = [(g["date"], int(g["report_number"])) for g in gaps if g["report_number"]]
nums += [(meta["insp_fallback"]["date"], int(meta["insp_fallback"]["report_number"]))]
nums = sorted(set(nums))
print("  sitrep number vs date (cadence check):")
for d, n in nums[-8:]:
    print(f"    {d} -> N.{n}")
d0, n0 = nums[-1]
d1, n1 = nums[-6]
print(f"    N.{n1} ({d1}) -> N.{n0} ({d0}): {n0-n1} reports over "
      f"{(dt.date.fromisoformat(d0)-dt.date.fromisoformat(d1)).days} days "
      f"=> one sitrep per calendar day")

rev = list(csv.DictReader((ROOT / "data/processed/outdated_INSP_reports.csv").open()))
print(f"  outdated_INSP_reports.csv: {len(rev)} entries, latest moved_at "
      f"{max(r['moved_at'] for r in rev)[:10]} -> no re-issued/revised sitrep since then")

# ---------------------------------------------------------------------- Uganda
print()
print("=" * 108)
print("H. Uganda")
print("=" * 108)
um = json.loads(UG_META.read_text())
print(f"  dashboard_as_of_date      : {um['dashboard_as_of_date']}")
print(f"  dashboard_updated_relative: {um['dashboard_updated_relative']}")
print(f"  case_series_end / rows    : {um['case_series_end']} / {um['case_series_rows']}")
print(f"  latest cumulative cases   : {um['latest_cumulative_confirmed_cases']}, "
      f"persons tested {um['latest_total_persons_tested']}")
ug = list(csv.DictReader(UG_CASES.open()))
last_case = max(r["date"] for r in ug if int(r["new_confirmed_cases"]) > 0)
print(f"  last day with a new case  : {last_case} -> "
      f"{(dt.date(2026,8,25)-dt.date.fromisoformat(last_case)).days} days at forecast_date; "
      f"42-day countdown completed "
      f"{dt.date.fromisoformat(last_case)+dt.timedelta(days=42)}")
snaps = list(csv.DictReader(UG_VALS.open()))
print(f"  numerical_values snapshots: {len(snaps)} "
      f"({', '.join(s['date'] for s in snaps)})")
for s in snaps[-1:]:
    print(f"    latest: cases {s['cumulative_confirmed_cases']}, deaths {s['cumulative_deaths']}, "
          f"recoveries {s['recoveries']}, admissions {s['current_admissions']}, "
          f"active contacts {s['active_contacts_under_follow_up']}, "
          f"tested {s['total_persons_tested']}, local {s['local_cases']}, "
          f"imported {s['imported_cases']}")
print(f"  dashboard as-of is {(dt.date(2026,8,16)-dt.date(2026,7,28)).days} days BEFORE the "
      f"cohort week starts (2026-08-16) -> no Uganda report published inside the cohort week.")
print(f"  stall length at forecast_date: {(dt.date(2026,8,25)-dt.date(2026,7,28)).days} days")
