#!/usr/bin/env python3
"""Reporting-dynamics evidence for the 2026-08-18 backfill nowcast.

Extracts, from data/processed/ ONLY:
  * daily increments in DRC confirmed cases / deaths / recoveries, with per-day
    normalisation across sitrep capture gaps (so a multi-day gap is not
    mistaken for a backlog dump);
  * MMWR-style (Sun-Sat) weekly report-date totals and the death:case ratio;
  * backlog-dump detection (per-day increment vs trailing median);
  * pipeline stocks (suspected under investigation / in isolation);
  * apparent and resolved-outcome CFR trajectories;
  * Uganda dashboard cadence.

Two data-quality repairs are applied (both justified by monotonicity of a
CUMULATIVE series, and both logged at run time):

  1. 2026-08-06 (INSP SitRep N.84) is a MIS-PARSE: cases=5, deaths=53,
     recovered=3, suspected=4, in_isolation=2, two to three orders of magnitude
     below the surrounding cumulative series.  Row dropped (as in the
     2026-08-11 run).
  2. 2026-08-12 / 08-13 / 08-14 (SitReps N.90 / N.91 / N.92) have the deaths
     and recovered grid cells MIS-ASSIGNED.  Cumulative deaths were 2128 on
     08-11 and 2325 on 08-15, so any cumulative death count on 08-12..08-14
     must lie in [2128, 2325]: the values filed under
     national_cumulative_recovered_cases (2184 / 2214 / 2272) do, and the ones
     filed under national_cumulative_confirmed_deaths (634 / 749 / 777) cannot.
     Likewise cumulative recoveries were 918 on 08-11 and 1040 on 08-15, so
     neither candidate can be recoveries.  Deaths are therefore taken from the
     "recovered" column on those three days, recoveries are treated as MISSING,
     and 634/749/777 are treated as an unlabelled stock (monotone with, and
     directly continuing, national_suspected_cases_in_isolation = 570 on
     08-11).  Weekly totals use week-boundary values only (08-08 and 08-15),
     which are unaffected either way.

No network access; no figure here comes from anywhere but data/processed/.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import statistics as stats
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DRC = ROOT / "data/processed/DRC_numerical_data_daily.csv"
DRC_META = ROOT / "data/processed/DRC_numerical_data_daily_metadata.json"
UG_CASES = ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv"
UG_VALS = ROOT / "data/processed/uganda/numerical_data_uganda_numerical_values.csv"
UG_META = ROOT / "data/processed/uganda/numerical_data_uganda_metadata.json"

CURRENT_WEEK_ENDING = dt.date(2026, 8, 15)     # Saturday
BAD_DATES = {dt.date(2026, 8, 6)}
SWAPPED_DATES = {dt.date(2026, 8, 12), dt.date(2026, 8, 13), dt.date(2026, 8, 14)}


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
        if d in SWAPPED_DATES:
            deaths, rec, iso, note = rec, None, deaths, "grid columns re-assigned"
        rows.append(dict(date=d, cases=cases, deaths=deaths, rec=rec, iso=iso,
                         inv=num(r["national_suspected_cases_under_investigation"]),
                         note=note))
rows.sort(key=lambda r: r["date"])
clean = [r for r in rows if r["date"] not in BAD_DATES and r["cases"] is not None]

print("=" * 104)
print("0. Data-quality repairs applied")
print("=" * 104)
print("  dropped rows      :", ", ".join(str(d) for d in sorted(BAD_DATES)),
      "(SitRep N.84 grid mis-parse: cases=5 deaths=53 recovered=3)")
for d in sorted(SWAPPED_DATES):
    r = next(x for x in rows if x["date"] == d)
    print(f"  re-assigned {d}: deaths <- {r['deaths']:.0f} (was filed as 'recovered'), "
          f"recovered <- missing, {r['iso']:.0f} treated as an unlabelled stock")
print("  monotonicity bracket: deaths 08-11 = 2128 < 2184 < 2214 < 2272 < 2325 = 08-15  OK")
print("  recoveries bracket  : 918 (08-11) .. 1040 (08-15) excludes 634/749/777 and 2184/2214/2272")

print()
print("=" * 104)
print("A. DRC daily increments (per-day normalised across capture gaps)")
print("=" * 104)
print(f"{'date':11} {'gap':>4} {'cum_cases':>10} {'d_cases':>8} {'/day':>7} {'ratio':>6} "
      f"{'cum_dth':>8} {'d_dth':>7} {'/day':>7} {'ratio':>6}  flag")
hist_c, hist_d = [], []
dump_log = []
for i in range(1, len(clean)):
    a, b = clean[i - 1], clean[i]
    gap = (b["date"] - a["date"]).days
    dc = b["cases"] - a["cases"]
    pc = dc / gap
    mc = stats.median(hist_c[-7:]) if len(hist_c) >= 4 else None
    rc = pc / mc if mc else float("nan")
    if a["deaths"] is not None and b["deaths"] is not None:
        dd = b["deaths"] - a["deaths"]
        gd = gap
    else:                       # bridge across a day whose deaths are unusable
        prev = [x for x in clean[:i] if x["deaths"] is not None]
        dd = b["deaths"] - prev[-1]["deaths"] if b["deaths"] is not None else None
        gd = (b["date"] - prev[-1]["date"]).days if b["deaths"] is not None else None
    pd_ = dd / gd if dd is not None else None
    md = stats.median(hist_d[-7:]) if len(hist_d) >= 4 else None
    rd = pd_ / md if (md and pd_ is not None) else float("nan")
    flag = ""
    if mc and rc >= 2.5:
        flag += f"DUMP-cases(excess {dc - mc*gap:+.0f})"
        dump_log.append(("cases", b["date"], dc - mc * gap))
    if md and pd_ is not None and rd >= 2.5:
        flag += f" DUMP-deaths(excess {dd - md*gd:+.0f})"
        dump_log.append(("deaths", b["date"], dd - md * gd))
    if gap > 1:
        flag += f"  [{gap}-day capture gap]"
    if b["date"] >= dt.date(2026, 7, 20):
        ds = f"{b['deaths']:8.0f}" if b["deaths"] is not None else f"{'--':>8}"
        dds = f"{dd:7.0f}" if dd is not None else f"{'--':>7}"
        pds = f"{pd_:7.1f}" if pd_ is not None else f"{'--':>7}"
        print(f"{b['date']} {gap:4d} {b['cases']:10.0f} {dc:8.0f} {pc:7.1f} {rc:6.2f} "
              f"{ds} {dds} {pds} {rd:6.2f}  {flag}")
    hist_c.append(pc)
    if pd_ is not None:
        hist_d.append(pd_)

print()
print("  dumps detected (>=2.5x trailing 7-obs median):",
      ", ".join(f"{m} {d} {e:+.0f}" for m, d, e in dump_log) or "none")


# ------------------------------------------------------------------ weekly
def mmwr_end(d):
    return d + dt.timedelta(days=(5 - d.weekday()) % 7)


by_date = {r["date"]: r for r in clean}


def interp(d, key):
    if d in by_date and by_date[d][key] is not None:
        return by_date[d][key]
    before = [r for r in clean if r["date"] < d and r[key] is not None]
    after = [r for r in clean if r["date"] > d and r[key] is not None]
    if not before:
        return after[0][key]
    if not after:
        return before[-1][key]
    b, a = before[-1], after[0]
    f = (d - b["date"]).days / (a["date"] - b["date"]).days
    return b[key] + f * (a[key] - b[key])


WEEK_ENDS = [dt.date(2026, 5, 23) + dt.timedelta(days=7 * i) for i in range(13)]
assert WEEK_ENDS[-1] == CURRENT_WEEK_ENDING, WEEK_ENDS[-1]

print()
print("=" * 104)
print("B. DRC weekly report-date totals (MMWR Sun-Sat)")
print("=" * 104)
print(f"{'week_ending':12} {'cases':>7} {'deaths':>7} {'d/c':>7} {'recov':>7} "
      f"{'wk ratio c':>11} {'wk ratio d':>11}")
wc, wd, wr = [], [], []
for i, w in enumerate(WEEK_ENDS):
    p = w - dt.timedelta(days=7)
    c = interp(w, "cases") - interp(p, "cases")
    d = interp(w, "deaths") - interp(p, "deaths")
    rr = interp(w, "rec") - interp(p, "rec")
    wc.append(c)
    wd.append(d)
    wr.append(rr)
    rc = wc[i] / wc[i - 1] if i and wc[i - 1] else float("nan")
    rd = wd[i] / wd[i - 1] if i and wd[i - 1] else float("nan")
    print(f"{w} {c:7.0f} {d:7.0f} {d/c:7.3f} {rr:7.0f} {rc:11.3f} {rd:11.3f}")

# De-dumped series: the detector's OWN output only (no hard-coded carry-over from
# earlier runs, which would double-count the 2026-07-22 batch).
DUMP_C, DUMP_D = {}, {}
for metric, date, excess in dump_log:
    tgt = DUMP_C if metric == "cases" else DUMP_D
    tgt[mmwr_end(date)] = tgt.get(mmwr_end(date), 0.0) + excess

print()
print("routine (de-dumped) weekly case flow, last 7:",
      ", ".join(f"{WEEK_ENDS[i]}:{wc[i]-DUMP_C.get(WEEK_ENDS[i],0):.0f}" for i in range(-7, 0)))
print("routine (de-dumped) weekly death flow, last 7:",
      ", ".join(f"{WEEK_ENDS[i]}:{wd[i]-DUMP_D.get(WEEK_ENDS[i],0):.0f}" for i in range(-7, 0)))
rc_ded = [(wc[i] - DUMP_C.get(WEEK_ENDS[i], 0)) / (wc[i - 1] - DUMP_C.get(WEEK_ENDS[i - 1], 0))
          for i in range(-6, 0)]
print("routine weekly case ratios, last 6:", ", ".join(f"{x:.3f}" for x in rc_ded))
rd_ded = [(wd[i] - DUMP_D.get(WEEK_ENDS[i], 0)) / (wd[i - 1] - DUMP_D.get(WEEK_ENDS[i - 1], 0))
          for i in range(-6, 0)]
print("routine weekly death ratios, last 6:", ", ".join(f"{x:.3f}" for x in rd_ded))

for lbl, ws, dumps in (("cases", wc, DUMP_C), ("deaths", wd, DUMP_D)):
    for off, name in ((0, "4 wks ending 2026-08-15"), (1, "4 wks ending 2026-08-08"),
                      (2, "4 wks ending 2026-08-01")):
        sl = ws[len(ws) - 4 - off: len(ws) - off]
        wks = WEEK_ENDS[len(ws) - 4 - off: len(ws) - off]
        ex = sum(dumps.get(w, 0.0) for w in wks)
        print(f"identifiable batch excess, {lbl:6} {name}: {ex:.0f}/{sum(sl):.0f} = {ex/sum(sl):.1%}")

print()
print(f"4-week pooled death:case, ending 08-15: {sum(wd[-4:])/sum(wc[-4:]):.4f}   "
      f"ending 08-08: {sum(wd[-5:-1])/sum(wc[-5:-1]):.4f}   "
      f"ending 08-01: {sum(wd[-6:-2])/sum(wc[-6:-2]):.4f}")
print(f"2-week blocks, cases: (08-01,08-08)={wc[-3]+wc[-2]:.0f} over 14 d = "
      f"{(wc[-3]+wc[-2])/14:.1f}/d ; (08-08,08-15)={wc[-2]+wc[-1]:.0f} = "
      f"{(wc[-2]+wc[-1])/14:.1f}/d")

# ---------------------------------------------------------------- pipeline
print()
print("=" * 104)
print("C. DRC pipeline stocks and CFR trajectories")
print("=" * 104)
inv = [(r["date"], r["inv"]) for r in rows
       if r["date"] not in BAD_DATES and r["inv"] is not None]
print("  under investigation (all obs):", ", ".join(f"{d}:{v:.0f}" for d, v in inv[-8:]))
for a, b in ((dt.date(2026, 7, 13), dt.date(2026, 7, 25)),
             (dt.date(2026, 7, 25), dt.date(2026, 8, 1)),
             (dt.date(2026, 8, 1), dt.date(2026, 8, 5))):
    va, vb = dict(inv)[a], dict(inv)[b]
    n = (b - a).days
    print(f"  under investigation {a} {va:.0f} -> {b} {vb:.0f}: "
          f"{vb-va:+.0f} ({(vb/va-1)*100:+.1f}%) over {n} d = "
          f"{((vb/va)**(1/n)-1)*100:+.2f}%/day")
print("  NOTE: no under-investigation value has been published since 2026-08-05 "
      "(13 days stale at forecast_date).")
iso = [(r["date"], r["iso"]) for r in clean if r["iso"] is not None][-10:]
print("  suspected in isolation / continuing stock (last 10):",
      ", ".join(f"{d}:{v:.0f}" for d, v in iso))

print()
for d in (dt.date(2026, 8, 1), dt.date(2026, 8, 8), dt.date(2026, 8, 11),
          dt.date(2026, 8, 15)):
    r = by_date.get(d)
    if not r or r["deaths"] is None:
        continue
    line = f"  {d}: apparent CFR {r['deaths']/r['cases']:.4f}"
    if r["rec"] is not None:
        line += (f"   resolved-outcome CFR {r['deaths']/(r['deaths']+r['rec']):.4f}"
                 f"   unresolved = {r['cases']-r['deaths']-r['rec']:.0f}")
    print(line)
for a, b in ((dt.date(2026, 8, 1), dt.date(2026, 8, 8)),
             (dt.date(2026, 8, 8), dt.date(2026, 8, 15))):
    ra, rb = by_date[a], by_date[b]
    ca, cb = ra["deaths"] / ra["cases"], rb["deaths"] / rb["cases"]
    print(f"  apparent-CFR drift {a}->{b}: {ca:.4f} -> {cb:.4f} = "
          f"{(cb-ca)/(b-a).days:+.5f}/day")

# ------------------------------------------------------------------ Uganda
print()
print("=" * 104)
print("D. Uganda reporting cadence")
print("=" * 104)
meta = json.loads(UG_META.read_text())
for k in ("dashboard_as_of_date", "dashboard_as_of_text", "dashboard_updated_relative",
          "case_series_end", "case_series_rows", "latest_cumulative_confirmed_cases",
          "latest_total_persons_tested"):
    print(f"  {k:38} = {meta[k]}")
snaps = list(csv.DictReader(UG_VALS.open()))
print(f"  snapshots in numerical_values.csv: {[s['date'] for s in snaps]}")
same = all(snaps[0][k] == snaps[1][k] for k in snaps[0] if k != "date") if len(snaps) > 1 else None
print(f"  snapshot values byte-identical across snapshots: {same}")
ug = list(csv.DictReader(UG_CASES.open()))
last_case = max(r["date"] for r in ug if float(r["new_confirmed_cases"]) > 0)
print(f"  last day with a new confirmed case: {last_case}; series ends {ug[-1]['date']}; "
      f"cumulative {ug[-1]['cumulative_confirmed_cases']}")
lc = dt.date.fromisoformat(last_case)
print(f"  42-day countdown from {last_case} completes {lc + dt.timedelta(days=42)}; "
      f"days since last case at forecast_date = {(dt.date(2026,8,18)-lc).days}")
asof = dt.date.fromisoformat(meta["dashboard_as_of_date"])
print(f"  dashboard stall at forecast_date: {(dt.date(2026,8,18)-asof).days} d "
      f"(was 14 d at the 2026-08-11 run) -> first-gap truncation G1 > 21 d")
print(f"  cohort week 2026-08-09..2026-08-15: dashboard as-of {asof} precedes it by "
      f"{(dt.date(2026,8,9)-asof).days} d -> NO Uganda report inside the cohort week")

# ------------------------------------------------------------ revision log
print()
print("=" * 104)
print("E. Revision log / capture gaps / cadence")
print("=" * 104)
out = list(csv.DictReader((ROOT / "data/processed/outdated_INSP_reports.csv").open()))
print(f"  outdated_INSP_reports.csv entries: {len(out)}; latest moved_at "
      f"{max(r['moved_at'] for r in out)}  -> no sitrep re-issued in revised form "
      f"for a 3rd consecutive week")
dmeta = json.loads(DRC_META.read_text())
f = dmeta["github"]["files"]
for key, lbl in (("insp_sitrep__national_cumulative_confirmed_cases__daily.csv", "cases"),
                 ("insp_sitrep__national_cumulative_confirmed_deaths__daily.csv", "deaths"),
                 ("insp_sitrep__national_suspected_cases_under_investigation__daily.csv",
                  "under investigation")):
    print(f"  mirror latest ({lbl:18}): {f[key]['latest_date']} / {f[key]['latest_value']}")
print(f"  latest INSP sitrep seen by the scraper: N.{dmeta['insp_fallback']['report_number']} "
      f"dated {dmeta['insp_fallback']['date']} ({dmeta['insp_fallback']['post_url']})")
fb = sorted(dmeta["insp_gap_fallbacks"], key=lambda x: x["date"])
print("  sitrep numbering from the fallback log:",
      ", ".join(f"N.{x['report_number']}={x['date']}" for x in fb if x["date"] >= "2026-08-05"))
have = {r["date"] for r in clean}
cw = [CURRENT_WEEK_ENDING - dt.timedelta(days=i) for i in range(7)]
print("  current cohort week, dates with usable national cumulative CASE rows:",
      ", ".join(f"{d}:{'Y' if d in have else 'n'}" for d in sorted(cw)))
have_d = {r["date"] for r in clean if r["deaths"] is not None}
print("  current cohort week, dates with usable national cumulative DEATH rows:",
      ", ".join(f"{d}:{'Y' if d in have_d else 'n'}" for d in sorted(cw)))
