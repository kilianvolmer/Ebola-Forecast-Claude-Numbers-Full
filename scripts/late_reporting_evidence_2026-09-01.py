#!/usr/bin/env python3
"""
Reporting-delay / backfill evidence assembly for forecast_date 2026-09-01.

Reads ONLY in-repo files under data/processed/ (plus the prior-run forecast CSVs
for the permanent-undercount import and the prior-run comparison).

Sections
  0. Mechanical column re-identification of the DRC daily grid scrapes
     (monotonicity brackets on a cumulative series).
  A. Repaired daily series + per-day-normalised increments
  B. MMWR (Sun-Sat) weekly report-date aggregates
  C. Within-week dispersion (smoothness) of the daily flow
  D. One-day batch-dump detection
  E. Pipeline stocks (suspected under investigation / in isolation)
  F. CFR trajectories (apparent, resolved-outcome, death:case ratios)
  G. Sitrep cadence + revision evidence (without git: compare against the
     values written down in the 2026-08-25 reasoning file)
  H. Uganda cadence / staleness
"""
import csv, json, os, datetime as dt
from statistics import mean, pstdev

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
DRC = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
DRC_META = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily_metadata.json")
OUTDATED = os.path.join(ROOT, "data/processed/outdated_INSP_reports.csv")
UG_CASES = os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_cases.csv")
UG_VALS = os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_numerical_values.csv")
UG_META = os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_metadata.json")

FORECAST_DATE = dt.date(2026, 9, 1)
COHORT_START = dt.date(2026, 8, 23)   # Sunday
COHORT_END = dt.date(2026, 8, 29)     # Saturday
D = dt.date

def p(*a):
    print(*a)

# ---------------------------------------------------------------- load raw
rows = []
with open(DRC) as f:
    for r in csv.DictReader(f):
        rows.append(r)

def num(v):
    v = (v or "").strip()
    return int(v) if v else None

RAW = {}
for r in rows:
    d = dt.date.fromisoformat(r["date"])
    RAW[d] = dict(
        cases=num(r["national_cumulative_confirmed_cases"]),
        deaths=num(r["national_cumulative_confirmed_deaths"]),
        rec=num(r["national_cumulative_recovered_cases"]),
        susp=num(r["national_cumulative_suspected_cases"]),
        iso=num(r["national_suspected_cases_in_isolation"]),
        inv=num(r["national_suspected_cases_under_investigation"]),
    )
DATES = sorted(RAW)

p("=" * 78)
p("SECTION 0 — mechanical column re-identification (monotonicity brackets)")
p("=" * 78)
p(f"DRC daily file: {len(DATES)} rows, {DATES[0]} -> {DATES[-1]}")

# Rows whose values came from a direct INSP grid scrape (per metadata) are the
# ones that can carry mis-assigned columns.
meta = json.load(open(DRC_META))
scrape_dates = set()
for blk in ([meta.get("insp_fallback", {})] + meta.get("insp_gap_fallbacks", [])):
    if blk.get("date"):
        scrape_dates.add(dt.date.fromisoformat(blk["date"]))
p("dates filled by a DIRECT INSP grid scrape (metadata):",
  ", ".join(str(x) for x in sorted(scrape_dates)))
p("mirror latest_date per metadata:",
  {k: v["latest_date"] for k, v in meta["github"]["files"].items()
   if k.startswith("insp_sitrep__national_cumulative")})

# --- manual drop: 2026-08-06 (orders of magnitude below the series)
DROP = {D(2026, 8, 6)}

# Build a "known good" skeleton from rows that are internally consistent,
# then assign each published number on a defective row to the unique metric
# whose bracket it satisfies.
def bracket(series, d, key):
    """nearest known value before / after date d for metric key"""
    lo = hi = None
    for x in reversed([q for q in DATES if q < d]):
        if series.get(x, {}).get(key) is not None:
            lo = series[x][key]; break
    for x in [q for q in DATES if q > d]:
        if series.get(x, {}).get(key) is not None:
            hi = series[x][key]; break
    return lo, hi

# start from raw, remove the dropped row and the values we already know are junk
FIX = {d: dict(v) for d, v in RAW.items() if d not in DROP}

# Defective rows identified by the prior run + this run, re-derived here.
# For each we list the published (column -> value) pairs and test them against
# every metric's bracket built from the UNAMBIGUOUS mirror rows only.
mirror_ok = {}
for d in DATES:
    if d in DROP:
        continue
    v = RAW[d]
    # a row is treated as unambiguous if cases > deaths > rec and all three present
    if v["cases"] and v["deaths"] and v["rec"] and v["cases"] > v["deaths"] > v["rec"]:
        mirror_ok[d] = v

p(f"\nunambiguous (cases>deaths>recovered, all present) rows: {len(mirror_ok)}")

# The early series (before 2026-07-01) simply has no recovered column yet; those
# rows are not defective, they are sparse. Adjudication is applied only from
# 2026-07-01 onward, where all three metrics are routinely published.
ADJ_FROM = D(2026, 7, 1)
DEFECT = [d for d in DATES if d not in DROP and d not in mirror_ok and d >= ADJ_FROM]
p("rows needing adjudication (from 2026-07-01):", ", ".join(str(x) for x in DEFECT))

REPAIRED = {d: dict(cases=v["cases"], deaths=v["deaths"], rec=v["rec"],
                    susp=v["susp"], iso=v["iso"], inv=v["inv"])
            for d, v in mirror_ok.items()}
for d in DATES:
    if d < ADJ_FROM and d not in DROP and d not in REPAIRED:
        v = RAW[d]
        REPAIRED[d] = dict(cases=v["cases"], deaths=v["deaths"], rec=v["rec"],
                           susp=v["susp"], iso=v["iso"], inv=v["inv"])

import itertools

def trailing_rate(d, key):
    """median per-day increment over the 7 days before d, from mirror rows"""
    pts = [(x, mirror_ok[x][key]) for x in sorted(mirror_ok) if x < d][-6:]
    if len(pts) < 2:
        return None
    rates = [(pts[i][1] - pts[i - 1][1]) / (pts[i][0] - pts[i - 1][0]).days
             for i in range(1, len(pts))]
    rates.sort()
    return rates[len(rates) // 2]

p("\nadjudication of each defective row (published value -> admissible metric):")
for d in DEFECT:
    v = RAW[d]
    pub = [(k, v[k]) for k in ("cases", "deaths", "rec") if v[k] is not None]
    if not pub:
        REPAIRED[d] = dict(cases=None, deaths=None, rec=None,
                           susp=v["susp"], iso=v["iso"], inv=v["inv"])
        continue
    lines, adm = [], {}
    for col, val in pub:
        ok = []
        for key in ("cases", "deaths", "rec"):
            lo, hi = bracket(mirror_ok, d, key)
            if (lo is None or val >= lo) and (hi is None or val <= hi):
                ok.append(key)
        # structural constraint: recovered can never exceed cases - deaths
        if "rec" in ok:
            lo_c, _ = bracket(mirror_ok, d, "cases")
            lo_d, _ = bracket(mirror_ok, d, "deaths")
            if lo_c is not None and lo_d is not None and val > lo_c - lo_d:
                ok.remove("rec")
        adm[(col, val)] = ok
        lines.append(f"    col '{col}' = {val:>6}  admissible: {ok if ok else 'NONE (junk)'}")
    # choose the injective assignment minimising implied daily-rate anomaly
    keys = ["cases", "deaths", "rec"]
    best, best_cost = None, None
    live = [(c, val) for (c, val) in adm if adm[(c, val)]]
    for perm in itertools.permutations(keys, len(live)):
        if any(perm[i] not in adm[live[i]] for i in range(len(live))):
            continue
        cost = 0.0
        for i, (c, val) in enumerate(live):
            key = perm[i]
            lo, _ = bracket(mirror_ok, d, key)
            lod = [x for x in sorted(mirror_ok) if x < d]
            gap = (d - lod[-1]).days if lod else 1
            tr = trailing_rate(d, key)
            if lo is not None and tr is not None and tr > 0:
                cost += abs(((val - lo) / gap) - tr) / tr
        if best_cost is None or cost < best_cost:
            best, best_cost = perm, cost
    assign = {}
    if best:
        for i, (c, val) in enumerate(live):
            assign[best[i]] = val
    for i, (c, val) in enumerate(live):
        if len(adm[(c, val)]) > 1:
            j = lines.index(f"    col '{c}' = {val:>6}  admissible: {adm[(c,val)]}")
            lines[j] += f"  <-- resolved to '{best[i]}' by rate plausibility"
    p(f"  {d} (scrape={d in scrape_dates}):")
    for L in lines:
        p(L)
    p(f"    => assigned {assign}   (rate-anomaly cost {best_cost:.2f})" if best
      else f"    => assigned {{}} (all junk)")
    REPAIRED[d] = dict(cases=assign.get("cases"), deaths=assign.get("deaths"),
                       rec=assign.get("rec"), susp=v["susp"], iso=v["iso"], inv=v["inv"])

p(f"\n  {D(2026,8,6)}: DROPPED entirely (raw 5/53/3/4/-/2, two to three orders of")
p("    magnitude below the surrounding series 08-04 3973/1801/776 and 08-08 4209/1916/828)")

# monotonicity audit
p("\nmonotonicity audit of the repaired series:")
bad = 0
for key in ("cases", "deaths", "rec"):
    prev = None
    for d in sorted(REPAIRED):
        v = REPAIRED[d][key]
        if v is None:
            continue
        if prev is not None and v < prev[1]:
            p(f"  VIOLATION {key}: {prev[0]}={prev[1]} -> {d}={v}")
            bad += 1
        prev = (d, v)
p(f"  violations: {bad}")

# ---------------------------------------------------------------- A
p("\n" + "=" * 78)
p("SECTION A — repaired daily series, 2026-08-08 onward, with per-day increments")
p("=" * 78)
p(f"{'date':<12}{'dow':<5}{'cases':>7}{'d(c)':>7}{'/day':>7}{'deaths':>8}{'d(d)':>6}"
  f"{'/day':>7}{'rec':>7}{'iso':>6}")
prev = {}
for d in sorted(REPAIRED):
    if d < D(2026, 8, 8):
        continue
    v = REPAIRED[d]
    out = [f"{str(d):<12}{d.strftime('%a'):<5}"]
    for key, w in (("cases", 7), ("deaths", 8)):
        cur = v[key]
        if cur is None:
            out.append(f"{'-':>{w}}{'-':>7}{'-':>7}" if key == "cases" else f"{'-':>{w}}{'-':>6}{'-':>7}")
        else:
            lo = prev.get(key)
            if lo is None:
                out.append(f"{cur:>{w}}{'-':>7}{'-':>7}" if key == "cases" else f"{cur:>{w}}{'-':>6}{'-':>7}")
            else:
                gap = (d - lo[0]).days
                inc = cur - lo[1]
                pd_ = inc / gap
                wid = 7 if key == "cases" else 6
                out.append(f"{cur:>{w}}{inc:>{wid}}{pd_:>7.1f}")
            prev[key] = (d, cur)
    out.append(f"{(v['rec'] if v['rec'] is not None else '-'):>7}")
    out.append(f"{(v['iso'] if v['iso'] is not None else '-'):>6}")
    p("".join(out))

# ---------------------------------------------------------------- B
p("\n" + "=" * 78)
p("SECTION B — MMWR (Sun-Sat) weekly report-date aggregates")
p("=" * 78)

def week_end(d):
    # Saturday-ending
    return d + dt.timedelta(days=(5 - d.weekday()) % 7)

def cum_at(key, d, allow_interp=True):
    """cumulative value at date d; interpolate linearly if missing"""
    v = REPAIRED.get(d, {}).get(key)
    if v is not None:
        return v, "obs"
    if not allow_interp:
        return None, "missing"
    lo, hi = None, None
    for x in reversed([q for q in sorted(REPAIRED) if q < d]):
        if REPAIRED[x][key] is not None:
            lo = (x, REPAIRED[x][key]); break
    for x in [q for q in sorted(REPAIRED) if q > d]:
        if REPAIRED[x][key] is not None:
            hi = (x, REPAIRED[x][key]); break
    if lo and hi:
        f = (d - lo[0]).days / (hi[0] - lo[0]).days
        return lo[1] + f * (hi[1] - lo[1]), f"interp {lo[0]}({lo[1]})-{hi[0]}({hi[1]})"
    return None, "missing"

weeks = []
we = week_end(D(2026, 6, 21))
while we <= COHORT_END:
    prev_we = we - dt.timedelta(days=7)
    row = {"we": we}
    for key in ("cases", "deaths", "rec"):
        a, sa = cum_at(key, prev_we)
        b, sb = cum_at(key, we)
        row[key] = (b - a) if (a is not None and b is not None) else None
        row[key + "_src"] = f"{sa} -> {sb}"
    weeks.append(row)
    we += dt.timedelta(days=7)

p(f"{'week ending':<13}{'cases':>8}{'/day':>8}{'deaths':>8}{'/day':>7}{'d:c':>7}{'rec':>7}")
for r in weeks:
    c, d_, rc = r["cases"], r["deaths"], r["rec"]
    p(f"{str(r['we']):<13}{(round(c) if c else 0):>8}{(c/7 if c else 0):>8.1f}"
      f"{(round(d_) if d_ else 0):>8}{(d_/7 if d_ else 0):>7.1f}"
      f"{(d_/c if c else 0):>7.3f}{(round(rc) if rc else 0):>7}")
p("\nboundary provenance for the last three weeks:")
for r in weeks[-3:]:
    p(f"  {r['we']}  cases: {r['cases_src']}")
    p(f"  {r['we']}  deaths: {r['deaths_src']}")

cur = weeks[-1]
prv = weeks[-2]
p(f"\ncohort week ending {cur['we']}: cases ~{cur['cases']:.1f}, deaths {cur['deaths']:.0f},"
  f" recoveries {cur['rec']:.0f}")
p(f"previous week      {prv['we']}: cases {prv['cases']:.0f}, deaths {prv['deaths']:.0f},"
  f" recoveries {prv['rec']:.0f}")
p(f"per-day ratio cases {cur['cases']/prv['cases']:.3f}   deaths {cur['deaths']/prv['deaths']:.3f}")

# hard bracket on the cohort-week case total (closing boundary is interpolated)
lo_c = REPAIRED[D(2026, 8, 28)]["cases"] - REPAIRED[D(2026, 8, 22)]["cases"]
hi_c = REPAIRED[D(2026, 8, 30)]["cases"] - REPAIRED[D(2026, 8, 22)]["cases"]
p(f"\ncohort-week CASE total hard bracket [08-28 value, 08-30 value] = [{lo_c}, {hi_c}];"
  f" linear interpolation gives {cur['cases']:.1f}")
p("  (the 08-29 cumulative case value was not captured; 08-30 = 6100 was, so the")
p("   closing boundary is bracketed rather than extrapolated - unlike last run.)")

# ---------------------------------------------------------------- C
p("\n" + "=" * 78)
p("SECTION C — within-week dispersion of the daily flow (smoothness)")
p("=" * 78)
p("per-day-normalised increments: an increment spanning g days is split evenly")
p("over those g days, and only days INSIDE the week are counted.")

def perday_series(key, a, b):
    """list of (date, per-day increment) for days a..b inclusive"""
    pts = [(d, REPAIRED[d][key]) for d in sorted(REPAIRED)
           if REPAIRED[d][key] is not None]
    out = {}
    for i in range(1, len(pts)):
        d0, v0 = pts[i - 1]
        d1, v1 = pts[i]
        g = (d1 - d0).days
        per = (v1 - v0) / g
        for k in range(1, g + 1):
            dd = d0 + dt.timedelta(days=k)
            if a <= dd <= b:
                out[dd] = per
    return [out[k] for k in sorted(out)], sorted(out)

for key in ("cases", "deaths"):
    p(f"\n{key}:")
    p(f"  {'week ending':<13}{'n':>3}{'mean':>8}{'sd':>7}{'CV':>7}{'max/med':>9}   values")
    we = week_end(D(2026, 7, 26))
    while we <= COHORT_END:
        vals, ds = perday_series(key, we - dt.timedelta(days=6), we)
        if len(vals) >= 4:
            m = mean(vals); s = pstdev(vals) * (len(vals) / (len(vals) - 1)) ** .5
            md = sorted(vals)[len(vals) // 2]
            p(f"  {str(we):<13}{len(vals):>3}{m:>8.1f}{s:>7.1f}{s/m:>7.3f}{max(vals)/md:>9.2f}   "
              + ", ".join(f"{v:.0f}" for v in vals))
        we += dt.timedelta(days=7)

# ---------------------------------------------------------------- D
p("\n" + "=" * 78)
p("SECTION D — one-day batch-dump detection")
p("=" * 78)
p("a 'dump' = a single-day increment exceeding 2.0x the trailing 7-day median")
p("of per-day increments AND exceeding it by >= 30 events")
for key in ("cases", "deaths"):
    p(f"\n{key}:")
    vals, ds = perday_series(key, D(2026, 6, 15), D(2026, 8, 30))
    ser = list(zip(ds, vals))
    dumps = []
    for i in range(7, len(ser)):
        d, v = ser[i]
        trail = sorted(x[1] for x in ser[i - 7:i])
        med = trail[len(trail) // 2]
        if med > 0 and v > 2.0 * med and (v - med) >= 30:
            dumps.append((d, v, med, v - med))
    for d, v, med, ex in dumps:
        p(f"  {d}: {v:.0f}/day vs trailing median {med:.1f}  excess {ex:.0f}")
    if not dumps:
        p("  none")
    # 4-week window share
    for wend in (COHORT_END, COHORT_END - dt.timedelta(days=7)):
        wstart = wend - dt.timedelta(days=27)
        exc = sum(ex for d, v, m, ex in dumps if wstart <= d <= wend)
        tot = sum(v for d, v in ser if wstart <= d <= wend)
        p(f"  4 weeks ending {wend}: identifiable batch excess {exc:.0f} / {tot:.0f}"
          f" = {100*exc/tot:.1f}%")
    if dumps:
        p(f"  last {key} dump: {dumps[-1][0]}  ({(COHORT_END - dumps[-1][0]).days} days before week end)")

# ---------------------------------------------------------------- E
p("\n" + "=" * 78)
p("SECTION E — pipeline stocks")
p("=" * 78)
inv = [(d, REPAIRED[d]["inv"]) for d in sorted(REPAIRED) if REPAIRED[d]["inv"] is not None]
p("suspected cases UNDER INVESTIGATION (last 8):")
for d, v in inv[-8:]:
    p(f"  {d}  {v}")
p(f"  -> last value {inv[-1][0]} ({inv[-1][1]}); {(FORECAST_DATE - inv[-1][0]).days} days stale at"
  f" forecast_date, {(COHORT_END - inv[-1][0]).days} days before the cohort week ends")
iso = [(d, REPAIRED[d]["iso"]) for d in sorted(REPAIRED) if REPAIRED[d]["iso"] is not None]
p("\nsuspected cases IN ISOLATION (last 14):")
for d, v in iso[-14:]:
    p(f"  {d}  {v}")
p(f"  series max = {max(v for _, v in iso)} on "
  f"{[d for d, v in iso if v == max(x[1] for x in iso)]}")
cohort_iso = [(d, v) for d, v in iso if COHORT_START <= d <= COHORT_END]
prev_iso = [(d, v) for d, v in iso if COHORT_START - dt.timedelta(days=7) <= d < COHORT_START]
if cohort_iso and prev_iso:
    p(f"  cohort-week mean {mean(v for _, v in cohort_iso):.0f} vs previous week"
      f" {mean(v for _, v in prev_iso):.0f}")

# ---------------------------------------------------------------- F
p("\n" + "=" * 78)
p("SECTION F — CFR trajectories")
p("=" * 78)
p(f"{'date':<12}{'cases':>8}{'deaths':>8}{'rec':>7}{'apparent':>10}{'resolved':>10}{'unresolved':>12}")
for d in [D(2026, 8, 1), D(2026, 8, 8), D(2026, 8, 15), D(2026, 8, 22), D(2026, 8, 29)]:
    c, _ = cum_at("cases", d)
    dd, _ = cum_at("deaths", d)
    rc, _ = cum_at("rec", d)
    if c and dd and rc:
        p(f"{str(d):<12}{c:>8.0f}{dd:>8.0f}{rc:>7.0f}{dd/c:>10.4f}{dd/(dd+rc):>10.4f}"
          f"{c-dd-rc:>12.0f}")
p("\napparent-CFR drift per day between those anchors:")
anch = []
for d in [D(2026, 8, 1), D(2026, 8, 8), D(2026, 8, 15), D(2026, 8, 22), D(2026, 8, 29)]:
    c, _ = cum_at("cases", d); dd, _ = cum_at("deaths", d)
    anch.append((d, dd / c))
for i in range(1, len(anch)):
    p(f"  {anch[i-1][0]} -> {anch[i][0]}: {anch[i-1][1]:.4f} -> {anch[i][1]:.4f}"
      f"  = {(anch[i][1]-anch[i-1][1])/7:+.5f}/day")

p("\n4-week pooled death:case ratio (rolling):")
for i in range(3, len(weeks)):
    w4 = weeks[i - 3:i + 1]
    cc = sum(x["cases"] for x in w4); ddd = sum(x["deaths"] for x in w4)
    p(f"  4 weeks ending {w4[-1]['we']}: {ddd:.0f}/{cc:.0f} = {ddd/cc:.4f}")

# ---------------------------------------------------------------- G
p("\n" + "=" * 78)
p("SECTION G — cadence and revision evidence")
p("=" * 78)
nums = []
for blk in ([meta.get("insp_fallback", {})] + meta.get("insp_gap_fallbacks", [])):
    if blk.get("date") and blk.get("report_number"):
        nums.append((dt.date.fromisoformat(blk["date"]), int(blk["report_number"]),
                     blk.get("post_url", "")))
nums.sort()
p("INSP sitrep numbers observed in the metadata (date, N, url):")
for d, n, u in nums:
    if d >= D(2026, 8, 12):
        p(f"  {d}  N{n:>4}  {u}")
if len(nums) >= 2:
    d0, n0, _ = nums[0]; d1, n1, _ = nums[-1]
    p(f"  span {d0} N{n0} -> {d1} N{n1}: {n1-n0} report numbers over {(d1-d0).days} days"
      f" = {(n1-n0)/max(1,(d1-d0).days):.2f} sitreps/day")
last_in_week = [x for x in nums if COHORT_START <= x[0] <= COHORT_END]
if last_in_week:
    p(f"  horizon-0 report (last sitrep published INSIDE the cohort week):"
      f" N{last_in_week[-1][1]} dated {last_in_week[-1][0]}")

p("\noutdated_INSP_reports.csv (superseded / re-issued sitreps):")
with open(OUTDATED) as f:
    od = list(csv.DictReader(f))
for r in od:
    p(f"  moved_at {r['moved_at'][:10]}  report_date {r['report_date']}  N{r['report_number']}")
p(f"  -> {len(od)} entries, latest moved_at {max(r['moved_at'] for r in od)[:10]};"
  f" unchanged since 2026-07-28 (fifth consecutive run)")

p("\nrevision check WITHOUT git — compare today's file against the values written")
p("down in reasoning/2026-08-25_future-underreporting-full.md section 1.1:")
LASTRUN = {D(2026,8,15): (4945, 2325, 1040), D(2026,8,16): (5021, None, 1061),
           D(2026,8,17): (5105, 2420, 1091), D(2026,8,18): (5208, 2476, None),
           D(2026,8,19): (5290, 2516, 1152), D(2026,8,20): (5375, 2557, 1167),
           D(2026,8,21): (5458, 2606, None), D(2026,8,22): (None, 2642, 1200)}
for d, (c, dd, rc) in LASTRUN.items():
    now = REPAIRED.get(d, {})
    flag = []
    for key, old in (("cases", c), ("deaths", dd), ("rec", rc)):
        new = now.get(key)
        if old != new:
            flag.append(f"{key}: {old} -> {new}")
    p(f"  {d}: {'UNCHANGED' if not flag else '  |  '.join(flag)}")

# ---------------------------------------------------------------- H
p("\n" + "=" * 78)
p("SECTION H — Uganda")
p("=" * 78)
um = json.load(open(UG_META))
p(json.dumps(um, indent=2))
with open(UG_CASES) as f:
    uc = list(csv.DictReader(f))
p(f"\ncase series: {len(uc)} rows, {uc[0]['date']} -> {uc[-1]['date']},"
  f" cumulative {uc[-1]['cumulative_confirmed_cases']}")
lastcase = [r for r in uc if int(r["new_confirmed_cases"]) > 0][-1]
lc = dt.date.fromisoformat(lastcase["date"])
p(f"last day with a new confirmed case: {lc}  ->  {(FORECAST_DATE-lc).days} days before"
  f" forecast_date; 42-day countdown completed {lc + dt.timedelta(days=42)}")
zero_weeks = []
we = week_end(dt.date.fromisoformat(uc[0]["date"]))
byd = {dt.date.fromisoformat(r["date"]): int(r["new_confirmed_cases"]) for r in uc}
while we <= dt.date.fromisoformat(uc[-1]["date"]):
    days = [we - dt.timedelta(days=k) for k in range(7)]
    have = [d for d in days if d in byd]
    if len(have) == 7:
        zero_weeks.append((we, sum(byd[d] for d in have)))
    we += dt.timedelta(days=7)
p("complete observed epi weeks (last 8): " +
  ", ".join(f"{w} = {n}" for w, n in zero_weeks[-8:]))
p(f"epi weeks with NO Uganda data at all: from {week_end(dt.date.fromisoformat(uc[-1]['date'])) } "
  f"through {COHORT_END}")
n_dark = 0
we = week_end(dt.date.fromisoformat(uc[-1]["date"])) + dt.timedelta(days=7)
while we <= COHORT_END:
    n_dark += 1
    we += dt.timedelta(days=7)
p(f"  -> {n_dark} complete epi weeks with no data (weeks ending "
  f"{week_end(dt.date.fromisoformat(uc[-1]['date']))+dt.timedelta(days=7)} .. {COHORT_END})")
with open(UG_VALS) as f:
    uv = list(csv.DictReader(f))
p(f"\nsnapshot rows: {len(uv)}  dates {[r['date'] for r in uv]}")
p(f"latest snapshot: {uv[-1]}")
asof = dt.date.fromisoformat(um["dashboard_as_of_date"])
p(f"\ndashboard as-of {asof}; stall = {(FORECAST_DATE-asof).days} days at forecast_date;"
  f" relative text = {um['dashboard_updated_relative']!r}")
p(f"as-of date sits {(COHORT_START-asof).days} days BEFORE the cohort week starts"
  f" ({COHORT_START}) -> no Uganda report was published inside the cohort week")
p(f"last refresh on the cohort-week clock (day 0 = {COHORT_START}): day {(asof-COHORT_START).days}")
p("\ncomparison with the 2026-08-25 run: total_persons_tested was revised 2482 -> 3525 then;"
  f" today it is {uv[-1]['total_persons_tested']} (no further revision this week)")
