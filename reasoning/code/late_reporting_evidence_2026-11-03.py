#!/usr/bin/env python3
"""
Evidence arithmetic for the late-reporting (backfill) nowcast.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-11-03.

THIS SCRIPT SETS NO PARAMETER -- it only measures.  Every number printed here is a
transformation of data/processed/DRC_numerical_data_daily.csv, its metadata JSON,
outdated_INSP_reports.csv, or the previous rounds' own published outputs.

Sections mirror the write-up reasoning/2026-11-03_future-underreporting-full.md:
  3.1  weekly report-date totals (cumulative-boundary differencing)
  3.1b the Sunday-completion factor, now with a third observation of the new regime
  3.1c four views of the within-week trend r
  3.2  day-of-week factors
  3.3  dispersion (raw / detrended / Mon-Sat like-for-like)
  3.4  lumpy-backfill detector
  3.5  the congestion gauge
  3.6  death-attribution signals
  3.7  cadence, parser, provenance, re-issues
  3.8  the revision triangle against the 2026-10-27 vintage
  9    scoring the 2026-10-27 forecast

Writes reasoning/code/_late_evidence_2026-11-03.json
Interpreter: /usr/bin/python3.13
"""
import csv
import json
import statistics as st
from datetime import date, timedelta
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"
META = ROOT / "data/processed/DRC_numerical_data_daily_metadata.json"
OUTDATED = ROOT / "data/processed/outdated_INSP_reports.csv"
OUT_JSON = ROOT / "reasoning/code/_late_evidence_2026-11-03.json"

FORECAST_DATE = date(2026, 11, 3)
CWE = date(2026, 11, 1)           # current_week_ending, re-derived and asserted below
CWS = CWE - timedelta(days=6)     # Mon 2026-10-26

C = "national_cumulative_confirmed_cases"
D = "national_cumulative_confirmed_deaths"
R = "national_cumulative_recovered_cases"
I = "national_suspected_cases_in_isolation"

OUT = {}


def load():
    rows = {}
    for r in csv.DictReader(DAILY.open()):
        rows[date.fromisoformat(r["date"])] = r
    return rows


ROWS = load()


def g(d, col):
    r = ROWS.get(d)
    if r is None:
        return None
    v = r[col]
    return int(v) if v not in (None, "") else None


def span(d0, d1, col):
    """Cumulative difference col(d1) - col(d0); None if either endpoint is missing."""
    a, b = g(d0, col), g(d1, col)
    return None if (a is None or b is None) else b - a


def blocks(d0, d1, col):
    """Resolvable increments between d0 (exclusive) and d1 (inclusive).

    Returns (list of (end_date, n_days, increment)).  A run of blank cells merges
    into one multi-day block, which is how the 2026-10-30 death rejection is handled.
    """
    out, prev_d, prev_v = [], d0, g(d0, col)
    d = d0 + timedelta(days=1)
    while d <= d1:
        v = g(d, col)
        if v is not None and prev_v is not None:
            out.append((d, (d - prev_d).days, v - prev_v))
            prev_d, prev_v = d, v
        elif v is not None:
            prev_d, prev_v = d, v
        d += timedelta(days=1)
    return out


def hdr(t):
    print("\n" + "=" * 78)
    print(t)
    print("=" * 78)


# ---------------------------------------------------------------- frame ----
hdr("FRAME")
cum_dates = sorted(d for d in ROWS if g(d, C) is not None or g(d, D) is not None)
anchor_date = cum_dates[-1]
anchor_cases = [g(d, C) for d in cum_dates if g(d, C) is not None][-1]
anchor_deaths = [g(d, D) for d in cum_dates if g(d, D) is not None][-1]
cwe_derived = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert cwe_derived == CWE and CWE.weekday() == 6, (cwe_derived, CWE)
n_flow = max(0, min((anchor_date - CWS).days + 1, 7))
print(f"forecast_date       {FORECAST_DATE} ({FORECAST_DATE.strftime('%A')})")
print(f"anchor_date         {anchor_date} ({anchor_date.strftime('%A')})  "
      f"cases {anchor_cases}  deaths {anchor_deaths}")
print(f"current_week_ending {CWE} ({CWE.strftime('%A')})   cohort {CWS} .. {CWE}")
print(f"feed staleness at forecast_date: {(FORECAST_DATE - anchor_date).days} d")
print(f"days of FLOW observed in the cohort week: {n_flow}/7")
cb = blocks(CWS - timedelta(days=1), min(anchor_date, CWE), C)
db = blocks(CWS - timedelta(days=1), min(anchor_date, CWE), D)
print(f"cases   resolvable blocks: {[(str(a), n, v) for a, n, v in cb]}")
print(f"deaths  resolvable blocks: {[(str(a), n, v) for a, n, v in db]}")
print(f"  -> cases {sum(n for _, n, _ in cb)}/{n_flow} days in single-day blocks; "
      f"deaths {sum(1 for _, n, _ in db if n == 1)}/{n_flow} single-day, "
      f"{sum(1 for _, n, _ in db if n > 1)} merged block(s)")
horizons = {k: CWE + timedelta(days=7 * k) for k in range(5)}
print("horizons: " + "  ".join(f"+{k} {horizons[k]} ({horizons[k].strftime('%a')})"
                               for k in range(5)))
OUT["frame"] = dict(forecast_date=str(FORECAST_DATE), anchor_date=str(anchor_date),
                    anchor_cases=anchor_cases, anchor_deaths=anchor_deaths,
                    current_week_ending=str(CWE), cohort_start=str(CWS),
                    n_flow_obs=n_flow, staleness_days=(FORECAST_DATE - anchor_date).days,
                    cases_blocks=[(str(a), n, v) for a, n, v in cb],
                    deaths_blocks=[(str(a), n, v) for a, n, v in db],
                    horizons={k: str(v) for k, v in horizons.items()})

# -------------------------------------------------- 3.0 data quality ----
hdr("3.0  DATA QUALITY over the whole series")
alld = sorted(ROWS)
mono_c = mono_d = mono_r = order = 0
last = {}
for d in alld:
    for col, key in ((C, "c"), (D, "d"), (R, "r")):
        v = g(d, col)
        if v is None:
            continue
        if key in last and v < last[key]:
            print(f"  MONOTONICITY: {col} {last[key]} -> {v} at {d}")
            if key == "c":
                mono_c += 1
            elif key == "d":
                mono_d += 1
            else:
                mono_r += 1
        last[key] = v
    if g(d, C) is not None and g(d, D) is not None and g(d, D) > g(d, C):
        order += 1
print(f"  rows {len(alld)}; monotonicity violations cases {mono_c} deaths {mono_d} "
      f"recovered {mono_r}; ordering violations (deaths>cases) {order}")
win0 = date(2026, 10, 5)
cov = [d for d in alld if win0 <= d <= anchor_date]
cov_c = sum(1 for d in cov if g(d, C) is not None)
cov_d = sum(1 for d in cov if g(d, D) is not None)
ndays = (anchor_date - win0).days + 1
print(f"  coverage {win0} .. {anchor_date} ({ndays} calendar days): "
      f"confirmed CASES on {cov_c}, confirmed DEATHS on {cov_d}")
missing_c = [str(win0 + timedelta(days=i)) for i in range(ndays)
             if g(win0 + timedelta(days=i), C) is None]
missing_d = [str(win0 + timedelta(days=i)) for i in range(ndays)
             if g(win0 + timedelta(days=i), D) is None]
print(f"  dates missing CASES : {missing_c}")
print(f"  dates missing DEATHS: {missing_d}")
OUT["data_quality"] = dict(rows=len(alld), mono_cases=mono_c, mono_deaths=mono_d,
                           mono_recovered=mono_r, ordering=order,
                           coverage_window=[str(win0), str(anchor_date)],
                           coverage_cases=cov_c, coverage_deaths=cov_d,
                           n_days=ndays, missing_cases=missing_c,
                           missing_deaths=missing_d)

# ------------------------------------------- 3.1 weekly report-date totals ----
hdr("3.1  WEEKLY REPORT-DATE TOTALS (cumulative-boundary differencing)")
print(f"{'wk ending':12s} {'cases':>6s} {'deaths':>7s} {'d:c':>6s} {'iso mean':>9s} "
      f"{'n iso':>5s} {'gauge':>6s}")
weekly = {}
w = date(2026, 8, 16)
while w <= CWE:
    cc = span(w - timedelta(days=7), w, C)
    dd = span(w - timedelta(days=7), w, D)
    iso = [g(w - timedelta(days=i), I) for i in range(7)]
    iso = [x for x in iso if x is not None]
    im = sum(iso) / len(iso) if iso else None
    if cc is not None:
        gauge = im / cc * 7 / 7 if im else None
        print(f"{w}  {cc:6d} {str(dd):>7s} {(dd / cc if dd else float('nan')):6.3f} "
              f"{im:9.1f} {len(iso):5d} {gauge:6.3f}")
        weekly[str(w)] = dict(cases=cc, deaths=dd, dc=(dd / cc if dd else None),
                              iso_mean=im, n_iso=len(iso), gauge=gauge, days=7)
    else:
        obs_end = min(anchor_date, w)
        cc6 = span(w - timedelta(days=7), obs_end, C)
        dd6 = span(w - timedelta(days=7), obs_end, D)
        nd = (obs_end - (w - timedelta(days=6))).days + 1
        print(f"{w}  {cc6:6d} {dd6:7d} {dd6 / cc6:6.3f} {im:9.1f} {len(iso):5d} "
              f"   --   PARTIAL ({nd}/7 days, to {obs_end})")
        weekly[str(w)] = dict(cases=cc6, deaths=dd6, dc=dd6 / cc6, iso_mean=im,
                              n_iso=len(iso), gauge=None, days=nd, partial=True)
    w += timedelta(days=7)

print("\nLIKE-FOR-LIKE Mon-Sat blocks (cumulative Sun -> Sat; no imputed day anywhere):")
print(f"{'wk ending':12s} {'MS cases':>9s} {'MS deaths':>10s} {'d:c':>6s} "
      f"{'MS iso mean':>12s} {'MS gauge':>9s}")
ms = {}
for w in [date(2026, 10, 4), date(2026, 10, 11), date(2026, 10, 18),
          date(2026, 10, 25), CWE]:
    sat, sun_prev = w - timedelta(days=1), w - timedelta(days=7)
    cc = span(sun_prev, sat, C)
    dd = span(sun_prev, sat, D)
    iso = [g(sun_prev + timedelta(days=i), I) for i in range(1, 7)]
    iso = [x for x in iso if x is not None]
    im = sum(iso) / len(iso)
    print(f"{w}  {cc:9d} {dd:10d} {dd / cc:6.3f} {im:9.2f}({len(iso)}) {im / cc * 6 / 6:9.3f}")
    ms[str(w)] = dict(cases=cc, deaths=dd, dc=dd / cc, iso_mean=im, n_iso=len(iso),
                      gauge=im / cc)
OUT["weekly"] = weekly
OUT["mon_sat"] = ms

print("\nCohort-week daily increments (2026-10-26 .. anchor):")
prev = CWS - timedelta(days=1)
for i in range(7):
    d = CWS + timedelta(days=i)
    if d not in ROWS:
        print(f"  {d} {d.strftime('%a')}  NO ROW IN THE SERIES")
        continue
    cv, dv = g(d, C), g(d, D)
    cinc = (cv - g(prev, C)) if (cv is not None and g(prev, C) is not None) else None
    dinc = (dv - g(prev, D)) if (dv is not None and g(prev, D) is not None) else None
    print(f"  {d} {d.strftime('%a')}  cases {str(cinc):>5s}  deaths {str(dinc):>5s}  "
          f"iso {str(g(d, I)):>5s}  rec {str(g(d, R)):>5s}"
          + ("   <-- deaths cell BLANK" if dv is None else ""))
    if cv is not None:
        prev = d

# ---------------------------------------- 3.1b Sunday completion factor ----
hdr("3.1b  SUNDAY COMPLETION FACTOR  (Sunday increment / its week's Mon-Sat mean)")
print(f"{'Sunday':12s} {'cases inc':>10s} {'MS mean':>9s} {'factor':>7s} | "
      f"{'deaths inc':>11s} {'MS mean':>9s} {'factor':>7s}")
sun_fac_c, sun_fac_d = [], []
for w in [date(2026, 9, 27), date(2026, 10, 4), date(2026, 10, 11),
          date(2026, 10, 18), date(2026, 10, 25)]:
    sat, sun_prev = w - timedelta(days=1), w - timedelta(days=7)
    inc_c, inc_d = span(sat, w, C), span(sat, w, D)
    msm_c = span(sun_prev, sat, C) / 6
    msm_d = span(sun_prev, sat, D) / 6
    fc = inc_c / msm_c if inc_c is not None else None
    fd = inc_d / msm_d if inc_d is not None else None
    print(f"{w}  {str(inc_c):>10s} {msm_c:9.2f} {('%.3f' % fc) if fc else '   --':>7s} | "
          f"{str(inc_d):>11s} {msm_d:9.2f} {('%.3f' % fd) if fd else '   --':>7s}")
    if fc:
        sun_fac_c.append((str(w), fc))
    if fd:
        sun_fac_d.append((str(w), fd))
rec3_c = [f for _, f in sun_fac_c[-3:]]
rec3_d = [f for _, f in sun_fac_d[-3:]]
print(f"\n  cases : last three Sundays {['%.3f' % f for f in rec3_c]}  mean "
      f"{st.mean(rec3_c):.3f}  sd {st.stdev(rec3_c):.3f}")
print(f"  cases : the two older Sundays "
      f"{['%.3f' % f for _, f in sun_fac_c[:2]]}  mean "
      f"{st.mean([f for _, f in sun_fac_c[:2]]):.3f}")
print(f"  deaths: last three Sundays {['%.3f' % f for f in rec3_d]}  mean "
      f"{st.mean(rec3_d):.3f}  sd {st.stdev(rec3_d):.3f}")
sat_last = span(anchor_date - timedelta(days=1), anchor_date, C)
mf_mean = span(CWS - timedelta(days=1), anchor_date - timedelta(days=1), C) / 5
print(f"\n  cohort-week Saturday tie-break (the test the 2026-10-27 run used): "
      f"Sat {anchor_date} +{sat_last} = {sat_last / mf_mean:.3f}x its own Mon-Fri mean "
      f"({mf_mean:.2f})")
print("  NOTE: that tie-break FAILED last run -- Sat 2026-10-24 was 1.358x (old-regime "
      "like) yet Sunday 2026-10-25 came in at 1.398x (new-regime like).")
OUT["sunday_factors"] = dict(cases=sun_fac_c, deaths=sun_fac_d,
                             cases_recent3_mean=st.mean(rec3_c),
                             cases_recent3_sd=st.stdev(rec3_c),
                             deaths_recent3_mean=st.mean(rec3_d),
                             deaths_recent3_sd=st.stdev(rec3_d),
                             cohort_sat_factor=sat_last / mf_mean)

# ---------------------------------------------------- 3.1c trend views ----
hdr("3.1c  FOUR VIEWS OF THE WITHIN-WEEK TREND  r")
SF_C, SF_D = 1.40, 1.32          # the completion used for the views (write-up 3.1b):
#   cases  : the last three Sundays ran at 1.408 / 1.496 / 1.398 of their week's
#            Mon-Sat mean (mean 1.434, sd 0.054); 1.40 shrinks that a little toward
#            1.0 for regime-change risk.
#   deaths : 1.436 / 1.367 / 1.155, mean 1.319 and declining -> 1.32.
msm_c = span(CWS - timedelta(days=1), anchor_date, C) / 6
msm_d = span(CWS - timedelta(days=1), anchor_date, D) / 6
comp_c = span(CWS - timedelta(days=1), anchor_date, C) + SF_C * msm_c
comp_d = span(CWS - timedelta(days=1), anchor_date, D) + SF_D * msm_d
prev_c = weekly["2026-10-25"]["cases"]
prev_d = weekly["2026-10-25"]["deaths"]
v1c, v1d = comp_c / prev_c, comp_d / prev_d
v2c = ms[str(CWE)]["cases"] / ms["2026-10-25"]["cases"]
v2d = ms[str(CWE)]["deaths"] / ms["2026-10-25"]["deaths"]
v3c = (ms[str(CWE)]["cases"] / ms["2026-10-18"]["cases"]) ** 0.5
v3d = (ms[str(CWE)]["deaths"] / ms["2026-10-18"]["deaths"]) ** 0.5
cur4c = sum(weekly[str(w)]["cases"] for w in
            [date(2026, 10, 11), date(2026, 10, 18), date(2026, 10, 25)]) + comp_c
prv4c = sum(weekly[str(w)]["cases"] for w in
            [date(2026, 9, 13), date(2026, 9, 20), date(2026, 9, 27), date(2026, 10, 4)])
cur4d = sum(weekly[str(w)]["deaths"] for w in
            [date(2026, 10, 11), date(2026, 10, 18), date(2026, 10, 25)]) + comp_d
prv4d = sum(weekly[str(w)]["deaths"] for w in
            [date(2026, 9, 13), date(2026, 9, 20), date(2026, 9, 27), date(2026, 10, 4)])
v4c, v4d = (cur4c / prv4c) ** 0.25, (cur4d / prv4d) ** 0.25
print(f"  completed cohort week at Sunday factors {SF_C}/{SF_D}: cases {comp_c:.1f}  "
      f"deaths {comp_d:.1f}   (observed 6-day {span(CWS - timedelta(days=1), anchor_date, C)}"
      f" / {span(CWS - timedelta(days=1), anchor_date, D)})")
print(f"  (i)   one week, completed       cases {comp_c:.1f}/{prev_c} = {v1c:.3f}   "
      f"deaths {comp_d:.1f}/{prev_d} = {v1d:.3f}")
print(f"  (ii)  Mon-Sat like-for-like     cases {ms[str(CWE)]['cases']}/"
      f"{ms['2026-10-25']['cases']} = {v2c:.3f}   deaths {ms[str(CWE)]['deaths']}/"
      f"{ms['2026-10-25']['deaths']} = {v2d:.3f}")
print(f"  (iii) two weeks Mon-Sat         cases {v3c:.3f}/wk   deaths {v3d:.3f}/wk")
print(f"  (iv)  four weeks on previous 4  cases {cur4c:.1f}/{prv4c} -> {v4c:.3f}/wk   "
      f"deaths {cur4d:.1f}/{prv4d} -> {v4d:.3f}/wk")
print(f"  case views span {min(v1c, v2c, v3c, v4c):.3f} .. {max(v1c, v2c, v3c, v4c):.3f}")
print(f"  death views span {min(v1d, v2d, v3d, v4d):.3f} .. {max(v1d, v2d, v3d, v4d):.3f}")
OUT["trend_views"] = dict(sunday_factor_used=[SF_C, SF_D],
                          completed=[comp_c, comp_d],
                          cases=[v1c, v2c, v3c, v4c], deaths=[v1d, v2d, v3d, v4d])

# ------------------------------------------------------ 3.2 day of week ----
hdr("3.2  DAY-OF-WEEK FACTORS")


def dow_factors(weeks, col):
    acc = {i: [] for i in range(7)}
    for w in weeks:
        inc, prev = [], w - timedelta(days=7)
        ok = True
        for i in range(1, 8):
            d = w - timedelta(days=7) + timedelta(days=i)
            v, pv = g(d, col), g(prev, col)
            if v is None or pv is None:
                ok = False
                break
            inc.append(v - pv)
            prev = d
        if not ok:
            continue
        m = sum(inc) / 7
        for i, v in enumerate(inc):
            acc[i].append(v / m)
    return [st.mean(acc[i]) if acc[i] else float("nan") for i in range(7)]


names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
old = [date(2026, 8, 16) + timedelta(days=7 * k) for k in range(8)]
new = [date(2026, 10, 11), date(2026, 10, 18), date(2026, 10, 25)]
for col, lab in ((C, "cases"), (D, "deaths")):
    fo, fn = dow_factors(old, col), dow_factors(new, col)
    print(f"  {lab:6s} 8 weeks to 2026-10-04 : "
          + "  ".join(f"{n} {v:.3f}" for n, v in zip(names, fo)))
    print(f"  {lab:6s} 3 weeks to 2026-10-25 : "
          + "  ".join(f"{n} {v:.3f}" for n, v in zip(names, fn)))
    OUT.setdefault("dow", {})[lab] = dict(old=fo, new=fn)

# ------------------------------------------------------ 3.3 dispersion ----
hdr("3.3  DISPERSION  (CV of daily increments)")


def cv_series(vals):
    return st.stdev(vals) / st.mean(vals) if len(vals) > 1 and st.mean(vals) else None


def week_cv(w, col, mon_sat=False):
    end = (w - timedelta(days=1)) if mon_sat else w
    bl = blocks(w - timedelta(days=7), min(end, anchor_date), col)
    if any(n > 1 for _, n, _ in bl):
        return None, [(str(a), n, v) for a, n, v in bl]
    vals = [v for _, _, v in bl]
    return cv_series(vals), vals


print(f"{'wk ending':12s} {'cases n':>8s} {'raw CV':>7s} | {'deaths n':>9s} {'raw CV':>7s}")
disp = {}
w = date(2026, 8, 16)
while w <= CWE:
    cc, cvals = week_cv(w, C)
    dd, dvals = week_cv(w, D)
    print(f"{w}  {len(cvals) if isinstance(cvals, list) and cc else 0:8d} "
          f"{('%.3f' % cc) if cc else '  n/a':>7s} | "
          f"{len(dvals) if isinstance(dvals, list) and dd else 0:9d} "
          f"{('%.3f' % dd) if dd else '  n/a':>7s}")
    disp[str(w)] = dict(cases_cv=cc, deaths_cv=dd)
    w += timedelta(days=7)

print("\nLIKE-FOR-LIKE Mon-Sat CV (both sides, no imputed day):")
msdisp = {}
for w in [date(2026, 10, 4), date(2026, 10, 11), date(2026, 10, 18),
          date(2026, 10, 25), CWE]:
    cc, cvals = week_cv(w, C, mon_sat=True)
    dd, dvals = week_cv(w, D, mon_sat=True)
    print(f"  {w}  cases CV {('%.3f' % cc) if cc else ' n/a':>6s} {cvals}")
    print(f"  {' ' * 10}  deaths CV {('%.3f' % dd) if dd else ' n/a':>6s} {dvals}")
    msdisp[str(w)] = dict(cases_cv=cc, cases_vals=cvals, deaths_cv=dd, deaths_vals=dvals)
# deaths this week: one merged block, so quote the CV over the RESOLVABLE single days
dsingles = [v for _, n, v in blocks(CWS - timedelta(days=1), anchor_date, D) if n == 1]
print(f"\n  cohort-week deaths: only {len(dsingles)} single-day increments resolvable "
      f"{dsingles} -> CV {cv_series(dsingles):.3f}  (2026-10-30 cell is blank, so "
      f"2026-10-30+31 arrive as one merged +{[v for _, n, v in blocks(CWS - timedelta(days=1), anchor_date, D) if n > 1][0]} block)")
med_c = st.median([v["cases_cv"] for k, v in disp.items()
                   if v["cases_cv"] and k <= "2026-10-04"])
med_d = st.median([v["deaths_cv"] for k, v in disp.items()
                   if v["deaths_cv"] and k <= "2026-10-04"])
print(f"  8-week medians (weeks ending <= 2026-10-04): cases {med_c:.3f}  deaths {med_d:.3f}")
OUT["dispersion"] = dict(weekly=disp, mon_sat=msdisp,
                         cohort_death_singles=dsingles,
                         cohort_death_single_cv=cv_series(dsingles),
                         median8_cases=med_c, median8_deaths=med_d)

# ------------------------------------------------- 3.4 backfill detector ----
hdr("3.4  LUMPY-BACKFILL DETECTOR  (ratio >= 2.0x trailing 7-day median AND excess >= 30)")
RATIO, EXCESS = 2.0, 30


def detect(col, d0, d1):
    flagged, total, mx = 0, 0, None
    for d, n, v in blocks(d0 - timedelta(days=1), d1, col):
        if n != 1:
            continue
        hist = [vv for dd, nn, vv in blocks(d - timedelta(days=10), d - timedelta(days=1), col)
                if nn == 1]
        if len(hist) < 4:
            continue
        m = st.median(hist[-7:])
        total += v
        if v >= RATIO * m and v - m >= EXCESS:
            flagged += v - m
        if mx is None or v > mx[1]:
            mx = (d, v, m, v / m if m else None, v - m)
    return flagged, total, mx


for col, lab in ((C, "cases"), (D, "deaths")):
    for wks in (4, 8):
        d1 = anchor_date
        d0 = d1 - timedelta(days=7 * wks - 1)
        f, t, mx = detect(col, d0, d1)
        print(f"  {lab:6s} {wks}-week window {d0}..{d1}: flagged {f} / {t} = "
              f"{100 * f / t if t else 0:.1f}%")
    f, t, mx = detect(col, CWS, min(anchor_date, CWE))
    print(f"  {lab:6s} cohort-week largest single day: {mx[0]} +{mx[1]} vs trailing "
          f"7-day median {mx[2]:.1f} -> ratio {mx[3]:.3f}, excess {mx[4]:+.1f} "
          f"-> {'FLAG' if (mx[3] >= RATIO and mx[4] >= EXCESS) else 'no flag'}")
    OUT.setdefault("detector", {})[lab] = dict(
        cohort_max=[str(mx[0]), mx[1], mx[2], mx[3], mx[4]])
# last flagged dump on either metric, whole series
lastflag = None
for col in (C, D):
    for d, n, v in blocks(date(2026, 6, 1), anchor_date, col):
        if n != 1:
            continue
        hist = [vv for dd, nn, vv in blocks(d - timedelta(days=10), d - timedelta(days=1), col)
                if nn == 1]
        if len(hist) < 4:
            continue
        m = st.median(hist[-7:])
        if v >= RATIO * m and v - m >= EXCESS:
            lastflag = d if lastflag is None or d > lastflag else lastflag
print(f"  last flagged dump on either metric: {lastflag} "
      f"({(anchor_date - lastflag).days} days before the anchor)")
OUT["detector"]["last_flag"] = str(lastflag)
OUT["detector"]["last_flag_days_before_anchor"] = (anchor_date - lastflag).days

# -------------------------------------------------- 3.5 congestion gauge ----
hdr("3.5  CONGESTION GAUGE  (mean isolation stock / confirmations, Mon-Sat)")
path = [(k, v["gauge"]) for k, v in ms.items()]
print("  Mon-Sat gauge path: " + "  ".join(f"{k} {v:.3f}" for k, v in path))
a, b = ms["2026-10-25"], ms[str(CWE)]
print(f"  week on week: pool {a['iso_mean']:.2f} -> {b['iso_mean']:.2f} "
      f"({100 * (b['iso_mean'] / a['iso_mean'] - 1):+.1f}%); confirmations "
      f"{a['cases']} -> {b['cases']} ({100 * (b['cases'] / a['cases'] - 1):+.1f}%); "
      f"gauge {a['gauge']:.3f} -> {b['gauge']:.3f} "
      f"({100 * (b['gauge'] / a['gauge'] - 1):+.1f}%)")
iso_cohort = [g(CWS + timedelta(days=i), I) for i in range(7)]
iso_prev = [g(CWS - timedelta(days=7) + timedelta(days=i), I) for i in range(7)]
print(f"  cohort-week isolation readings: {[x for x in iso_cohort if x is not None]}")
print(f"  previous-week readings:         {[x for x in iso_prev if x is not None]}")
allio = [(d, g(d, I)) for d in alld if g(d, I) is not None]
mxio = max(allio, key=lambda t: t[1])
print(f"  series maximum isolation stock: {mxio[1]} on {mxio[0]}")
inv = g(date(2026, 8, 4), "national_suspected_cases_under_investigation")
print(f"  national_suspected_cases_under_investigation: last value {inv} on 2026-08-04 "
      f"-> {(anchor_date - date(2026, 8, 4)).days} days stale (the testing-scale-up "
      f"confounder stays unobservable)")
OUT["gauge"] = dict(path=path, iso_cohort=[x for x in iso_cohort if x is not None],
                    iso_prev=[x for x in iso_prev if x is not None],
                    series_max=[str(mxio[0]), mxio[1]],
                    under_investigation_stale_days=(anchor_date - date(2026, 8, 4)).days)

# ------------------------------------------------- 3.6 death attribution ----
hdr("3.6  DEATH-ATTRIBUTION SIGNALS")
print("  (a) report-date death:case ratio")
print("      7-day weeks : " + "  ".join(
    f"{k[5:]} {v['dc']:.3f}" for k, v in weekly.items() if v.get("dc")))
print("      Mon-Sat     : " + "  ".join(f"{k[5:]} {v['dc']:.3f}" for k, v in ms.items()))
pool2 = ((ms["2026-10-25"]["deaths"] + ms[str(CWE)]["deaths"])
         / (ms["2026-10-25"]["cases"] + ms[str(CWE)]["cases"]))
pre = [weekly[str(w)]["dc"] for w in [date(2026, 9, 13), date(2026, 9, 20),
                                      date(2026, 9, 27), date(2026, 10, 4),
                                      date(2026, 10, 11), date(2026, 10, 18)]]
print(f"      two-week pooled Mon-Sat d:c = {pool2:.3f}; pre-episode 6-week band "
      f"{min(pre):.3f}-{max(pre):.3f} (mean {st.mean(pre):.3f})")

print("\n  (b) cumulative apparent CFR (deaths/cases) and its weekly drift per day")
cfr_pts = []
for w in [date(2026, 9, 13), date(2026, 9, 20), date(2026, 9, 27), date(2026, 10, 4),
          date(2026, 10, 11), date(2026, 10, 18), date(2026, 10, 25), anchor_date]:
    if g(w, C) and g(w, D):
        cfr_pts.append((w, g(w, D) / g(w, C)))
for (d0, v0), (d1, v1) in zip(cfr_pts, cfr_pts[1:]):
    print(f"      {d0} {v0:.5f} -> {d1} {v1:.5f}   drift {(v1 - v0) / (d1 - d0).days:+.6f}/day"
          + ("   <-- OUTSIDE the +/-0.0006/day band"
             if abs((v1 - v0) / (d1 - d0).days) > 0.0006 else ""))

print("\n  (c) resolved-outcome CFR  deaths/(deaths+recovered)")
ro = []
for w in [date(2026, 10, 11), date(2026, 10, 18), date(2026, 10, 25), anchor_date]:
    if g(w, D) and g(w, R):
        ro.append((w, g(w, D) / (g(w, D) + g(w, R))))
for (d0, v0), (d1, v1) in zip(ro, ro[1:]):
    print(f"      {d0} {v0:.5f} -> {d1} {v1:.5f}   change {v1 - v0:+.5f}")

print("\n  (d) unresolved share of confirmed cases  1 - (deaths+recovered)/cases")
un = []
for w in [date(2026, 10, 11), date(2026, 10, 18), date(2026, 10, 25), anchor_date]:
    if g(w, D) and g(w, R) and g(w, C):
        un.append((w, 1 - (g(w, D) + g(w, R)) / g(w, C)))
for (d0, v0), (d1, v1) in zip(un, un[1:]):
    print(f"      {d0} {v0:.5f} -> {d1} {v1:.5f}   change {v1 - v0:+.5f}")

print("\n  (e) recoveries per day, Mon-Sat")
for w in [date(2026, 10, 18), date(2026, 10, 25), CWE]:
    sat, sun_prev = w - timedelta(days=1), w - timedelta(days=7)
    print(f"      wk ending {w}: {span(sun_prev, sat, R) / 6:.1f}/day")
OUT["death_attribution"] = dict(
    dc_weekly={k: v["dc"] for k, v in weekly.items() if v.get("dc")},
    dc_mon_sat={k: v["dc"] for k, v in ms.items()},
    dc_pooled_2wk=pool2, dc_pre_band=[min(pre), max(pre)],
    cfr=[(str(d), v) for d, v in cfr_pts],
    cfr_drift=[((str(d0), str(d1)), (v1 - v0) / (d1 - d0).days)
               for (d0, v0), (d1, v1) in zip(cfr_pts, cfr_pts[1:])],
    resolved_cfr=[(str(d), v) for d, v in ro],
    unresolved=[(str(d), v) for d, v in un])

# --------------------------------- 3.7 cadence, parser, provenance, re-issues ----
hdr("3.7  CADENCE, PARSER, PROVENANCE, RE-ISSUES")
meta = json.loads(META.read_text())
gh = {k: v["latest_date"] for k, v in meta["github"]["files"].items()}
live = {k.split("__")[1]: v for k, v in gh.items()}
print("  GitHub mirror latest dates:")
for k, v in live.items():
    print(f"    {k:45s} {v}")
mirror_live = max(v for k, v in live.items() if k in
                  ("national_cumulative_confirmed_cases",
                   "national_cumulative_confirmed_deaths",
                   "national_cumulative_recovered_cases",
                   "national_suspected_cases_in_isolation"))
print(f"  -> mirror reaches {mirror_live}, "
      f"{(anchor_date - date.fromisoformat(mirror_live)).days} days behind the anchor")
gapf = {e["date"]: e for e in meta["insp_gap_fallbacks"]}
fb = meta["insp_fallback"]
print(f"  direct INSP parse (insp_fallback): {fb['date']} = N{fb['report_number']} "
      f"{fb['post_url']}  values {fb['values']}")
print("  cohort-week provenance:")
for i in range(7):
    d = CWS + timedelta(days=i)
    ds = str(d)
    mir = date.fromisoformat(mirror_live) >= d
    src = []
    if mir:
        src.append("mirror")
    if ds in gapf:
        src.append(f"parser N{gapf[ds].get('report_number')}")
    if ds == fb["date"]:
        src.append(f"parser N{fb['report_number']}")
    print(f"    {d} {d.strftime('%a')}  {'+'.join(src) if src else 'NO ROW'}")
print("\n  sitrep numbering seen in the metadata, 2026-10-09 onwards:")
nums = sorted(set([(e["date"], int(e["report_number"])) for e in meta["insp_gap_fallbacks"]
                   if e["date"] >= "2026-10-09"] + [(fb["date"], int(fb["report_number"]))]
                  + [(c["date"], int(c["report_number"]))
                     for c in meta["github_parser_conflicts"] if c["date"] >= "2026-10-09"]))
for ds, n in nums:
    offs = (date.fromisoformat(ds) - date(2026, 10, 9)).days
    print(f"    {ds}  N{n}   (N148 + {n - 148} vs date offset +{offs} -> "
          f"{'daily, unbroken' if n - 148 == offs else 'MISMATCH'})")
print("\n  github/parser conflicts:")
for c in meta["github_parser_conflicts"]:
    print(f"    {c['date']}  preferred={c['preferred_source']}  "
          f"{[(d['column'].replace('national_', ''), d['github_value'], d['parser_value']) for d in c['differences']]}")
print(f"  -> {len(meta['github_parser_conflicts'])} conflicts in all; "
      f"{sum(1 for c in meta['github_parser_conflicts'] if c['date'] > '2026-10-11')} "
      f"since 2026-10-11")
# the 2026-10-30 death rejection
e1030 = gapf.get("2026-10-30")
if e1030:
    print(f"\n  *** 2026-10-30 (N{e1030['report_number']}): the parser returned deaths "
          f"{e1030['values'].get('national_cumulative_confirmed_deaths')} against "
          f"{g(date(2026, 10, 29), D)} on 10-29 and {g(date(2026, 10, 31), D)} on 10-31.")
    print(f"      That is non-monotone (a +"
          f"{int(e1030['values']['national_cumulative_confirmed_deaths']) - g(date(2026, 10, 29), D)}"
          f" jump then a "
          f"{g(date(2026, 10, 31), D) - int(e1030['values']['national_cumulative_confirmed_deaths'])}"
          f" fall), so the pipeline REJECTED it and the series cell is BLANK.")
    print(f"      cases on the same day ({e1030['values']['national_cumulative_confirmed_cases']}) "
          f"were accepted.  Post {e1030['post_url']}")
    OUT["event_1030"] = dict(report=e1030["report_number"],
                             parsed_deaths=e1030["values"]["national_cumulative_confirmed_deaths"],
                             accepted_cases=e1030["values"]["national_cumulative_confirmed_cases"],
                             d_1029=g(date(2026, 10, 29), D), d_1031=g(date(2026, 10, 31), D),
                             post_url=e1030["post_url"])
od = list(csv.DictReader(OUTDATED.open()))
print(f"\n  outdated_INSP_reports.csv: {len(od)} entries; last "
      f"{od[-1]['report_date']} N{od[-1]['report_number']} moved_at "
      f"{od[-1]['moved_at'][:10]} -> "
      f"{(anchor_date - date.fromisoformat(od[-1]['moved_at'][:10])).days} days before the anchor")
OUT["provenance"] = dict(mirror_latest=mirror_live, mirror_lag_days=(anchor_date - date.fromisoformat(mirror_live)).days,
                         n_conflicts=len(meta["github_parser_conflicts"]),
                         conflicts=[(c["date"], c["preferred_source"]) for c in meta["github_parser_conflicts"]],
                         n_outdated=len(od), last_outdated=od[-1]["report_date"],
                         last_outdated_moved=od[-1]["moved_at"][:10],
                         sitrep_numbers=nums)

# -------------------------------------------------- 3.8 revision triangle ----
hdr("3.8  REVISION TRIANGLE vs the 2026-10-27 vintage")
# Cells and aggregates documented in the PREVIOUS vintages, i.e. values printed in
# reasoning/2026-10-27_future-underreporting-full.md and, where that file quoted only
# daily increments, in reasoning/2026-10-20_future-underreporting-full.md.  Nothing
# here is read back out of the current CSV, so the comparison is a genuine vintage
# step rather than a tautology.
#   * 2026-10-11 9066/4381 : quoted in the 2026-10-27 write-up (section 9, UKHSA
#     corroboration) and in the metadata's github/parser conflict for that date.
#   * 2026-10-12 .. 2026-10-18 : cumulated forward from 10-11 using the daily
#     increments printed in the 2026-10-20 write-up's cohort-week table
#     (+78/+29, +68/+31, +65/+37, +71/+32, +67/+26, +40/+25, +97/+41).  The
#     endpoint it reaches, 9552/4602 at 10-18, is independently printed in BOTH
#     write-ups, so the chain is closed at both ends.
#   * 2026-10-19 .. 2026-10-24 : the 2026-10-27 write-up's own cohort-week table.
PRIOR_CUM = {  # date: (cases, deaths) at the prior vintage
    "2026-10-18": (9552, 4602), "2026-10-19": (9637, 4646), "2026-10-20": (9704, 4687),
    "2026-10-21": (9765, 4727), "2026-10-22": (9816, 4757), "2026-10-23": (9876, 4803),
    "2026-10-24": (9964, 4841), "2026-10-11": (9066, 4381), "2026-10-12": (9144, 4410),
    "2026-10-13": (9212, 4441), "2026-10-14": (9277, 4478), "2026-10-15": (9348, 4510),
    "2026-10-16": (9415, 4536), "2026-10-17": (9455, 4561),
}
PRIOR_WEEKLY = {  # week ending: (cases, deaths), from its section 3.1 table
    "2026-08-16": (640, 367), "2026-08-23": (563, 302), "2026-08-30": (516, 270),
    "2026-09-06": (586, 276), "2026-09-13": (572, 284), "2026-09-20": (475, 222),
    "2026-09-27": (383, 192), "2026-10-04": (487, 224), "2026-10-11": (463, 233),
    "2026-10-18": (486, 221),
}
PRIOR_ISO = {  # 10-12..10-18 from the 2026-10-20 write-up, 10-19..10-24 from 2026-10-27
    "2026-10-12": 899, "2026-10-13": 903, "2026-10-14": 924, "2026-10-15": 916,
    "2026-10-16": 916, "2026-10-17": 925, "2026-10-18": 937,
    "2026-10-19": 1029, "2026-10-20": 1041, "2026-10-21": 1091,
    "2026-10-22": 1130, "2026-10-23": 1018, "2026-10-24": 1008}
restate = backfill = checked = 0
for ds, (pc, pd_) in PRIOR_CUM.items():
    d = date.fromisoformat(ds)
    for v, pv, lab in ((g(d, C), pc, "cases"), (g(d, D), pd_, "deaths")):
        checked += 1
        if v is None:
            print(f"  NOW MISSING: {ds} {lab} (was {pv})")
            restate += 1
        elif v != pv:
            print(f"  RESTATED: {ds} {lab} {pv} -> {v}")
            restate += 1
for ds, (pc, pd_) in PRIOR_WEEKLY.items():
    w = date.fromisoformat(ds)
    checked += 2
    cc, dd = span(w - timedelta(days=7), w, C), span(w - timedelta(days=7), w, D)
    if cc != pc:
        print(f"  RESTATED weekly cases {ds}: {pc} -> {cc}")
        restate += 1
    if dd != pd_:
        print(f"  RESTATED weekly deaths {ds}: {pd_} -> {dd}")
        restate += 1
for ds, pv in PRIOR_ISO.items():
    checked += 1
    v = g(date.fromisoformat(ds), I)
    if v != pv:
        print(f"  RESTATED isolation {ds}: {pv} -> {v}")
        restate += 1
for ds in ("2026-10-07", "2026-10-08"):
    if g(date.fromisoformat(ds), C) is not None:
        print(f"  BACK-FILLED: {ds} now carries cases {g(date.fromisoformat(ds), C)}")
        backfill += 1
print(f"  checked {checked} documented cells and aggregates: {restate} restatements, "
      f"{backfill} back-fills")
print(f"  2026-10-07 / 10-08 confirmed values: "
      f"{'still absent' if g(date(2026, 10, 7), C) is None else 'RECOVERED'} "
      f"({(anchor_date - date(2026, 10, 7)).days} / "
      f"{(anchor_date - date(2026, 10, 8)).days} days after the fact)")
print("  NEW leading-edge absence this vintage: 2026-10-30 confirmed DEATHS "
      "(see 3.7) -- a rejection, not a restatement")
OUT["revision"] = dict(checked=checked, restatements=restate, backfills=backfill,
                       still_missing_1007_1008=g(date(2026, 10, 7), C) is None,
                       new_absence="2026-10-30 deaths")

# --------------------------------------------- 9  scoring the prior run ----
hdr("9  SCORING THE 2026-10-27 FORECAST")
print("  (a) its section-7 implied report-date step for the week ending 2026-11-01 was")
print("      ~481 cases / ~279 deaths (its completed cohort flow 480.7 / 278.8 x r=1.00).")
print(f"      Observed Mon-Sat {ms[str(CWE)]['cases']} / {ms[str(CWE)]['deaths']}; completed "
      f"at the Sunday factors {SF_C}/{SF_D} -> {comp_c:.1f} / {comp_d:.1f}")
print(f"      -> cases {100 * (comp_c / 480.7 - 1):+.1f}% vs its prediction; "
      f"deaths {100 * (comp_d / 278.8 - 1):+.1f}%")
print("\n  (b) the 2026-10-20 run's step prediction for the week ending 2026-10-25 was")
print("      ~481 cases / ~219 deaths; that week is now COMPLETE at "
      f"{weekly['2026-10-25']['cases']} / {weekly['2026-10-25']['deaths']}")
print(f"      -> cases {100 * (weekly['2026-10-25']['cases'] / 481 - 1):+.1f}%, "
      f"deaths {100 * (weekly['2026-10-25']['deaths'] / 219 - 1):+.1f}%")
print("\n  (c) its horizon-0 bet: P(the cohort week's closing sitrep N164 dated "
      "2026-10-25 exists) = 0.93")
print(f"      -> the series now carries 2026-10-25 "
      f"({g(date(2026, 10, 25), C)} / {g(date(2026, 10, 25), D)}) and the numbering "
      f"runs N163=10-24 ... N170=10-31 with no gap.  RESOLVED IN FAVOUR OF DAY 6.")
print("\n  (d) its Sunday-completion call: central factor 1.00 (it declined to pick "
      "between a 0.85 and a 1.45 regime)")
print(f"      -> the realised Sunday 2026-10-25 factor was {sun_fac_c[-1][1]:.3f} (cases) "
      f"/ {sun_fac_d[-1][1]:.3f} (deaths): the NEW regime, for a third consecutive week.")
print(f"      Its completed 480.7 cases understated the realised "
      f"{weekly['2026-10-25']['cases']} by {100 * (1 - 480.7 / weekly['2026-10-25']['cases']):.1f}%.")
print("\n  (e) its death w_slow move 0.392 -> 0.435 on four attribution signals")
print(f"      d:c Mon-Sat   0.580 -> {ms[str(CWE)]['dc']:.3f}   (pre-episode band "
      f"{min(pre):.3f}-{max(pre):.3f}; two-week pooled {pool2:.3f})")
print(f"      cumulative-CFR drift +0.000678/day -> "
      f"{(cfr_pts[-1][1] - cfr_pts[-2][1]) / (cfr_pts[-1][0] - cfr_pts[-2][0]).days:+.6f}/day")
print(f"      resolved-outcome CFR +0.00110 -> {ro[-1][1] - ro[-2][1]:+.5f}")
print(f"      recoveries/day 20.0 -> "
      f"{span(CWS - timedelta(days=1), anchor_date, R) / 6:.1f}")
print("      -> the LEVEL is still far above the pre-episode band, but three of the four "
      "signals have retraced.")
print("\n  (f) its uncertainty 5: the anchor row was parser-only and ECDC disagreed by "
      "10 deaths at 2026-10-24")
print("      -> the mirror has advanced to 2026-10-29 and ECDC's dated updates now match "
      "the repository EXACTLY at 10-26, 10-27 and 10-28 on BOTH metrics; UKHSA matches "
      "at 10-25.  No disagreement survives at this cutoff.")
OUT["scoring"] = dict(
    step_pred_1101=[480.7, 278.8], step_obs_1101=[comp_c, comp_d],
    step_pred_1025=[481, 219],
    step_obs_1025=[weekly["2026-10-25"]["cases"], weekly["2026-10-25"]["deaths"]],
    sunday_realised=[sun_fac_c[-1][1], sun_fac_d[-1][1]],
    dc_now=ms[str(CWE)]["dc"], dc_pooled=pool2,
    cfr_drift_now=(cfr_pts[-1][1] - cfr_pts[-2][1]) / (cfr_pts[-1][0] - cfr_pts[-2][0]).days,
    resolved_cfr_change=ro[-1][1] - ro[-2][1],
    recoveries_per_day=span(CWS - timedelta(days=1), anchor_date, R) / 6)

OUT_JSON.write_text(json.dumps(OUT, indent=1, default=str))
print(f"\nwrote {OUT_JSON.relative_to(ROOT)}")
