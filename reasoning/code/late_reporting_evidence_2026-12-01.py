#!/usr/bin/env python3
"""
EVIDENCE ONLY -- measures, sets no parameter.
Late-reporting (backfill) nowcast, 2026 Bundibugyo EVD outbreak, DRC.
forecast_date = 2026-12-01, information cutoff 2026-12-01T01:00Z.

Every number printed here is derived from files under data/processed/ and
forecasts/ in this repository.  Section numbers match
reasoning/2026-12-01_future-underreporting-full.md.

Writes reasoning/code/_late_evidence_2026-12-01.json.
"""
import csv
import hashlib
import json
import statistics as st
from datetime import date, timedelta
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"
META = ROOT / "data/processed/DRC_numerical_data_daily_metadata.json"
OUTDATED = ROOT / "data/processed/outdated_INSP_reports.csv"
OUT = ROOT / "reasoning/code/_late_evidence_2026-12-01.json"

FORECAST_DATE = date(2026, 12, 1)
CASE_COL = "national_cumulative_confirmed_cases"
DEATH_COL = "national_cumulative_confirmed_deaths"
REC_COL = "national_cumulative_recovered_cases"
ISO_COL = "national_suspected_cases_in_isolation"
INV_COL = "national_suspected_cases_under_investigation"

E = {}


def load():
    rows = {}
    for r in csv.DictReader(DAILY.open()):
        if r["nom"] != "DRC":
            continue
        d = date.fromisoformat(r["date"])
        rows[d] = {k: (int(v) if v not in ("", None) else None)
                   for k, v in r.items() if k not in ("nom", "date")}
    return rows


R = load()
DATES = sorted(R)


def val(d, col):
    return R[d][col] if d in R else None


def last_on_or_before(d, col):
    for dd in reversed([x for x in DATES if x <= d]):
        if R[dd][col] is not None:
            return dd
    return None


def span(a, b, col):
    """cumulative difference between the last reported value <= b and <= a"""
    da, db = last_on_or_before(a, col), last_on_or_before(b, col)
    if da is None or db is None:
        return None
    return R[db][col] - R[da][col]


def day_inc(d, col):
    """single-day increment ending on d, only if d-1 is also reported"""
    p = d - timedelta(days=1)
    if d in R and p in R and R[d][col] is not None and R[p][col] is not None:
        return R[d][col] - R[p][col]
    return None


# ---------------------------------------------------------------- 0. frame ---
cwe = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert cwe.weekday() == 6 and cwe <= FORECAST_DATE
cws = cwe - timedelta(days=6)
anchor = max(d for d in DATES if (R[d][CASE_COL] is not None
                                  or R[d][DEATH_COL] is not None)
             and d <= FORECAST_DATE)
E["frame"] = dict(
    forecast_date=str(FORECAST_DATE), info_cutoff="2026-12-01T01:00Z",
    current_week_ending=str(cwe), cohort_start=str(cws),
    anchor_date=str(anchor), anchor_dow=anchor.strftime("%A"),
    anchor_cases=val(anchor, CASE_COL), anchor_deaths=val(anchor, DEATH_COL),
    feed_staleness_days=(FORECAST_DATE - anchor).days,
    n_rows=len(DATES), first_row=str(DATES[0]), last_row=str(DATES[-1]),
    cohort_flow_days_observed=max(0, min((anchor - cws).days + 1, 7)),
    horizon_0_report_observed=bool(anchor >= cwe),
)
print("=== 0. FRAME ===")
for k, v in E["frame"].items():
    print(f"  {k:28s} {v}")

# ------------------------------------------------- 1. data-quality checks ---
mono = {c: 0 for c in (CASE_COL, DEATH_COL, REC_COL)}
prev = {c: None for c in mono}
for d in DATES:
    for c in mono:
        v = R[d][c]
        if v is None:
            continue
        if prev[c] is not None and v < prev[c]:
            mono[c] += 1
        prev[c] = v
order = sum(1 for d in DATES
            if R[d][CASE_COL] is not None and R[d][DEATH_COL] is not None
            and R[d][DEATH_COL] > R[d][CASE_COL])
missing_recent = [str(d) for d in
                  [DATES[0] + timedelta(days=i)
                   for i in range((DATES[-1] - DATES[0]).days + 1)]
                  if d >= date(2026, 10, 19)
                  and (d not in R or R[d][CASE_COL] is None)]
E["quality"] = dict(monotonicity_violations=mono, ordering_violations=order,
                    missing_confirmed_days_since_2026_10_19=missing_recent,
                    coverage=f"{(DATES[-1] - date(2026,10,19)).days + 1 - len(missing_recent)}"
                             f"/{(DATES[-1] - date(2026,10,19)).days + 1}")
print("\n=== 1. DATA QUALITY ===")
print("  monotonicity violations:", mono, " ordering violations:", order)
print("  missing confirmed days since 2026-10-19:", missing_recent or "none")

# -------------------------------------------- 3.1 weekly report-date totals ---
weeks = []
w = cwe
while w >= date(2026, 9, 27):
    s = w - timedelta(days=6)
    c = span(s - timedelta(days=1), w, CASE_COL)
    dd = span(s - timedelta(days=1), w, DEATH_COL)
    iso = [R[x][ISO_COL] for x in DATES if s <= x <= w and R[x][ISO_COL] is not None]
    days = sum(1 for x in DATES if s <= x <= w and R[x][CASE_COL] is not None)
    weeks.append(dict(week_ending=str(w), cases=c, deaths=dd,
                      dc=round(dd / c, 3) if c else None, days_present=days,
                      iso_mean=round(st.mean(iso), 1) if iso else None, iso_n=len(iso),
                      gauge=round(st.mean(iso) / c, 3) if iso and c else None))
    w -= timedelta(days=7)
weeks.reverse()
E["weekly"] = weeks
print("\n=== 3.1 WEEKLY REPORT-DATE TOTALS (cumulative differences) ===")
print("  week_end     cases deaths   d:c  days  iso_mean(n)  gauge")
for x in weeks:
    print(f"  {x['week_ending']}  {x['cases']:5d} {x['deaths']:6d} {x['dc']:5.3f} "
          f"{x['days_present']:4d}  {x['iso_mean']:7.1f}({x['iso_n']})  {x['gauge']:6.3f}")

# like-for-like Mon-Fri blocks
mf = []
w = cwe
while w >= date(2026, 9, 27):
    s = w - timedelta(days=6)
    fri = s + timedelta(days=4)
    c = span(s - timedelta(days=1), fri, CASE_COL)
    dd = span(s - timedelta(days=1), fri, DEATH_COL)
    iso = [R[x][ISO_COL] for x in DATES if s <= x <= fri and R[x][ISO_COL] is not None]
    mf.append(dict(week_ending=str(w), cases=c, deaths=dd,
                   dc=round(dd / c, 3) if c else None,
                   iso_mean=round(st.mean(iso), 1) if iso else None, iso_n=len(iso),
                   gauge=round(st.mean(iso) / c, 3) if iso and c else None))
    w -= timedelta(days=7)
mf.reverse()
E["mon_fri"] = mf
print("\n  LIKE-FOR-LIKE Mon-Fri blocks")
print("  week_end     cases deaths   d:c  iso_mean(n)  gauge")
for x in mf:
    print(f"  {x['week_ending']}  {x['cases']:5d} {x['deaths']:6d} {x['dc']:5.3f}  "
          f"{x['iso_mean']:7.1f}({x['iso_n']})  {x['gauge']:6.3f}")

# cohort-week daily detail
coh = []
for i in range(7):
    d = cws + timedelta(days=i)
    coh.append(dict(date=str(d), dow=d.strftime("%a"),
                    cases=day_inc(d, CASE_COL), deaths=day_inc(d, DEATH_COL),
                    iso=val(d, ISO_COL), recovered=val(d, REC_COL)))
E["cohort_days"] = coh
print("\n  COHORT WEEK daily increments (Mon", cws, "-> Sun", cwe, ")")
for x in coh:
    print(f"   {x['date']} {x['dow']}  cases {x['cases']:+4d}  deaths {x['deaths']:+4d}"
          f"  iso {x['iso']:5d}  recovered {x['recovered']:5d}")

# ------------------------------------------- 3.1b Saturday / Sunday factors ---
sat, sun = [], []
w = cwe
while w >= date(2026, 9, 27):
    s = w - timedelta(days=6)
    fri, sa = s + timedelta(days=4), s + timedelta(days=5)
    rec = dict(week_ending=str(w))
    for metric, col in (("cases", CASE_COL), ("deaths", DEATH_COL)):
        mfv = span(s - timedelta(days=1), fri, col)
        satv = day_inc(sa, col)
        sunv = day_inc(w, col)
        msv = span(s - timedelta(days=1), sa, col)
        rec[metric] = dict(
            sat=satv, sat_factor=round(satv / (mfv / 5), 3) if satv is not None and mfv else None,
            sun=sunv, sun_factor=round(sunv / (msv / 6), 3) if sunv is not None and msv else None)
    sat.append(rec)
    w -= timedelta(days=7)
sat.reverse()
E["weekend_factors"] = sat
print("\n=== 3.1b SATURDAY / SUNDAY FACTORS ===")
print("  week_end     Sat c/d      SatFac c/d     Sun c/d      SunFac c/d")
for x in sat:
    print(f"  {x['week_ending']}  {str(x['cases']['sat']):>4}/{str(x['deaths']['sat']):<4} "
          f" {x['cases']['sat_factor']:6.3f}/{x['deaths']['sat_factor']:<6.3f} "
          f" {str(x['cases']['sun']):>4}/{str(x['deaths']['sun']):<4} "
          f" {x['cases']['sun_factor']:6.3f}/{x['deaths']['sun_factor']:<6.3f}")
summ = {}
for metric in ("cases", "deaths"):
    for which, key in (("sat", "sat_factor"), ("sun", "sun_factor")):
        v = [x[metric][key] for x in sat if x[metric][key] is not None]
        summ[f"{metric}_{which}"] = dict(n=len(v), mean=round(st.mean(v), 3),
                                         median=round(st.median(v), 3),
                                         shrunk_median=round(1 + 0.75 * (st.median(v) - 1), 3),
                                         lo=min(v), hi=max(v))
E["weekend_factor_summary"] = summ
for k, v in summ.items():
    print(f"  {k:14s} n={v['n']} mean {v['mean']:.3f} median {v['median']:.3f} "
          f"-> shrunk {v['shrunk_median']:.3f}   span {v['lo']:.3f}-{v['hi']:.3f}")

# ------------------------------------------------------ 3.1c trend views r ---
def wk(i, col):
    """i=0 -> cohort week, i=1 -> previous ..."""
    end = cwe - timedelta(days=7 * i)
    return span(end - timedelta(days=7), end, col)


def wk_mf(i, col):
    end = cwe - timedelta(days=7 * i)
    s = end - timedelta(days=6)
    return span(s - timedelta(days=1), s + timedelta(days=4), col)


views = {}
for metric, col in (("cases", CASE_COL), ("deaths", DEATH_COL)):
    one = wk(0, col) / wk(1, col)
    lfl = wk_mf(0, col) / wk_mf(1, col)
    two = (wk_mf(0, col) / wk_mf(2, col)) ** 0.5
    last4 = sum(wk(i, col) for i in range(4))
    prev4 = sum(wk(i, col) for i in range(4, 8))
    four = (last4 / prev4) ** 0.25
    views[metric] = dict(one_week_complete=round(one, 3), like_for_like_mon_fri=round(lfl, 3),
                         two_weeks_mon_fri=round(two, 3), four_on_four=round(four, 3),
                         last4=last4, prev4=prev4,
                         mean=round(st.mean([one, lfl, two, four]), 3))
E["trend_views"] = views
print("\n=== 3.1c TREND VIEWS (weekly growth factor r) ===")
for m, v in views.items():
    print(f"  {m:6s} complete-week {v['one_week_complete']:.3f}  Mon-Fri lfl "
          f"{v['like_for_like_mon_fri']:.3f}  2wk Mon-Fri {v['two_weeks_mon_fri']:.3f}  "
          f"4-on-4 {v['four_on_four']:.3f} ({v['last4']}/{v['prev4']})  mean {v['mean']:.3f}")

# ------------------------------------------------- 3.2 day-of-week factors ---
dow = {m: {i: [] for i in range(7)} for m in ("cases", "deaths")}
w = cwe - timedelta(days=7)          # EXCLUDE the cohort week: factors are priors
while w >= date(2026, 9, 27):
    s = w - timedelta(days=6)
    for metric, col in (("cases", CASE_COL), ("deaths", DEATH_COL)):
        tot = span(s - timedelta(days=1), w, col)
        incs = [day_inc(s + timedelta(days=i), col) for i in range(7)]
        if tot and all(x is not None for x in incs):
            for i, x in enumerate(incs):
                dow[metric][i].append(x / (tot / 7))
    w -= timedelta(days=7)
dowf = {m: {["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][i]:
            round(st.mean(dow[m][i]), 3) for i in range(7)} for m in dow}
E["dow_factors"] = dowf
E["dow_n_weeks"] = {m: len(dow[m][0]) for m in dow}
print("\n=== 3.2 DAY-OF-WEEK FACTORS (weeks BEFORE the cohort week) ===")
for m in dowf:
    print(f"  {m:6s} n={len(dow[m][0])}  " + "  ".join(f"{k} {v:.3f}" for k, v in dowf[m].items()))

# ---------------------------------------- 3.3 dispersion + trailing edge ------
disp = []
w = cwe
while w >= date(2026, 9, 27):
    s = w - timedelta(days=6)
    rec = dict(week_ending=str(w))
    ok = True
    for metric, col in (("cases", CASE_COL), ("deaths", DEATH_COL)):
        incs = [day_inc(s + timedelta(days=i), col) for i in range(5)]
        if any(x is None for x in incs):
            ok = False
            break
        rec[metric] = dict(days=incs, mean=round(st.mean(incs), 1),
                           cv=round(st.pstdev(incs) / st.mean(incs), 3))
    if ok:
        disp.append(rec)
    w -= timedelta(days=7)
disp.reverse()
E["dispersion_mon_fri"] = disp
print("\n=== 3.3 Mon-Fri DISPERSION (5 single days, like-for-like) ===")
for x in disp:
    print(f"  {x['week_ending']}  cases {x['cases']['days']} CV {x['cases']['cv']:.3f}"
          f"   deaths {x['deaths']['days']} CV {x['deaths']['cv']:.3f}")

# A SECOND day-of-week prior that also EXCLUDES the congested week to 2026-11-22,
# because that week's own Thu/Fri shortfall contaminates the prior and would flatter
# the cohort week's trailing-edge reading.  Both readings are reported.
dow2 = {m: {i: [] for i in range(7)} for m in ("cases", "deaths")}
w = cwe - timedelta(days=14)
while w >= date(2026, 9, 27):
    s_ = w - timedelta(days=6)
    for metric, col in (("cases", CASE_COL), ("deaths", DEATH_COL)):
        tot = span(s_ - timedelta(days=1), w, col)
        incs = [day_inc(s_ + timedelta(days=i), col) for i in range(7)]
        if tot and all(x is not None for x in incs):
            for i, x in enumerate(incs):
                dow2[metric][i].append(x / (tot / 7))
    w -= timedelta(days=7)
dowf2 = {m: {["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][i]:
             round(st.mean(dow2[m][i]), 3) for i in range(7)} for m in dow2}
E["dow_factors_excl_congested_week"] = dowf2
E["dow2_n_weeks"] = {m: len(dow2[m][0]) for m in dow2}
for m in dowf2:
    print(f"  {m:6s} (excl. wk to 11-22) n={len(dow2[m][0])}  "
          + "  ".join(f"{k} {v:.3f}" for k, v in dowf2[m].items()))

# trailing edge: Thu+Fri against the day-of-week expectation built on EARLIER weeks
te = {}
for metric, col in (("cases", CASE_COL), ("deaths", DEATH_COL)):
    incs = [day_inc(cws + timedelta(days=i), col) for i in range(7)]
    wkmean = sum(incs) / 7.0
    exp_tf = (dowf[metric]["Thu"] + dowf[metric]["Fri"]) / 2 * wkmean
    obs_tf = (incs[3] + incs[4]) / 2
    exp_sat_sun = (dowf[metric]["Sat"] + dowf[metric]["Sun"]) / 2 * wkmean
    obs_sat_sun = (incs[5] + incs[6]) / 2
    exp_tf2 = (dowf2[metric]["Thu"] + dowf2[metric]["Fri"]) / 2 * wkmean
    te[metric] = dict(expected_thu_fri_excl_congested=round(exp_tf2, 1),
                      pct_excl_congested=round(100 * (obs_tf / exp_tf2 - 1), 1),
                      week_mean=round(wkmean, 2), expected_thu_fri=round(exp_tf, 1),
                      observed_thu_fri=round(obs_tf, 1),
                      pct=round(100 * (obs_tf / exp_tf - 1), 1),
                      expected_sat_sun=round(exp_sat_sun, 1),
                      observed_sat_sun=round(obs_sat_sun, 1),
                      pct_sat_sun=round(100 * (obs_sat_sun / exp_sat_sun - 1), 1))
E["trailing_edge"] = te
print("\n  TRAILING EDGE of the cohort week vs its own day-of-week expectation")
for m, v in te.items():
    print(f"  {m:6s} week mean {v['week_mean']:.2f}/d;  Thu+Fri expected {v['expected_thu_fri']:.1f}/d"
          f" observed {v['observed_thu_fri']:.1f}/d -> {v['pct']:+.1f}%;  "
          f"Sat+Sun expected {v['expected_sat_sun']:.1f}/d observed "
          f"{v['observed_sat_sun']:.1f}/d -> {v['pct_sat_sun']:+.1f}%")
    print(f"         same Thu+Fri test on the prior that EXCLUDES the congested week to "
          f"11-22: expected {v['expected_thu_fri_excl_congested']:.1f}/d -> "
          f"{v['pct_excl_congested']:+.1f}%")

# ---------------------------------------------- 3.4 lumpy-backfill detector ---
det = {}
for metric, col in (("cases", CASE_COL), ("deaths", DEATH_COL)):
    rec = {}
    for wname, nweeks in (("4w", 4), ("8w", 8)):
        start = cwe - timedelta(days=7 * nweeks - 1)
        flagged, tot = 0, 0
        for d in [x for x in DATES if start <= x <= cwe]:
            inc = day_inc(d, col)
            if inc is None:
                continue
            tot += inc
            hist = [day_inc(d - timedelta(days=j), col) for j in range(1, 8)]
            hist = [h for h in hist if h is not None]
            if len(hist) < 4:
                continue
            med = st.median(hist)
            if med > 0 and inc >= 2.0 * med and inc - med >= 30:
                flagged += inc - med
        rec[wname] = dict(flagged_excess=flagged, total=tot,
                          pct=round(100 * flagged / tot, 2) if tot else None)
    incs = [(day_inc(cws + timedelta(days=i), col), cws + timedelta(days=i)) for i in range(7)]
    mx, mxd = max(incs)
    hist = [day_inc(mxd - timedelta(days=j), col) for j in range(1, 8)]
    hist = [h for h in hist if h is not None]
    med = st.median(hist)
    rec["cohort_max_day"] = dict(date=str(mxd), inc=mx, trailing_median=med,
                                 ratio=round(mx / med, 3), excess=mx - med,
                                 flagged=bool(mx >= 2.0 * med and mx - med >= 30))
    det[metric] = rec
E["dump_detector"] = det
print("\n=== 3.4 LUMPY-BACKFILL DETECTOR (ratio >= 2.0x trailing-7d median AND excess >= 30) ===")
for m, v in det.items():
    print(f"  {m:6s} 4w {v['4w']['flagged_excess']}/{v['4w']['total']} = {v['4w']['pct']}% ;"
          f"  8w {v['8w']['flagged_excess']}/{v['8w']['total']} = {v['8w']['pct']}% ;"
          f"  cohort max {v['cohort_max_day']['date']} +{v['cohort_max_day']['inc']} vs median "
          f"{v['cohort_max_day']['trailing_median']} ratio {v['cohort_max_day']['ratio']:.3f} "
          f"excess {v['cohort_max_day']['excess']:+d} -> "
          f"{'FLAG' if v['cohort_max_day']['flagged'] else 'no flag'}")
# largest single-day death increment since the 314 batch
post = [(day_inc(d, DEATH_COL), str(d)) for d in DATES if d > date(2026, 10, 30)
        and day_inc(d, DEATH_COL) is not None]
E["max_daily_death_since_314_batch"] = dict(value=max(post)[0], date=max(post)[1],
                                            days_since_batch=(anchor - date(2026, 10, 30)).days)
print(f"  largest single-day death increment after 2026-10-30: {max(post)[0]} on {max(post)[1]}"
      f"  (batch pending {E['max_daily_death_since_314_batch']['days_since_batch']} days)")

# ------------------------------------------- 3.5 congestion / Little's law ----
def block(i, days, col):
    """i weeks back from the cohort week; days = list of weekday offsets 0..6"""
    end = cwe - timedelta(days=7 * i)
    s = end - timedelta(days=6)
    lo, hi = s + timedelta(days=min(days)), s + timedelta(days=max(days))
    confs = span(lo - timedelta(days=1), hi, col)
    iso = [R[x][ISO_COL] for x in DATES if lo <= x <= hi and R[x][ISO_COL] is not None]
    return confs, (st.mean(iso) if iso else None), len(iso), iso


MONFRI, TUEFRI, FULL = list(range(5)), list(range(1, 5)), list(range(7))
little = {}
for label, days, base_i in (("Mon-Fri vs wk to 2026-11-15 (pre-episode)", MONFRI, 2),
                            ("Tue-Fri vs wk to 2026-11-15 (pre-episode)", TUEFRI, 2),
                            ("full week vs wk to 2026-11-15 (pre-episode)", FULL, 2),
                            ("Mon-Fri week on week (vs the congested wk to 11-22)", MONFRI, 1)):
    c0, p0, n0, _ = block(0, days, CASE_COL)
    c1, p1, n1, _ = block(base_i, days, CASE_COL)
    little[label] = dict(pool_then=round(p1, 1), pool_now=round(p0, 1),
                         pool_ratio=round(p0 / p1, 3), conf_then=c1, conf_now=c0,
                         conf_ratio=round(c0 / c1, 3),
                         multiplier=round((p0 / p1) / (c0 / c1), 3), n_then=n1, n_now=n0)
E["little"] = little
print("\n=== 3.5 CONGESTION GAUGE / LITTLE'S-LAW READINGS ===")
for k, v in little.items():
    print(f"  {k}")
    print(f"      pool {v['pool_then']} -> {v['pool_now']} ({100*(v['pool_ratio']-1):+.1f}%)  "
          f"confirmations {v['conf_then']} -> {v['conf_now']} ({100*(v['conf_ratio']-1):+.1f}%)"
          f"  -> multiplier {v['multiplier']:.3f}")
pool_now = [R[d][ISO_COL] for d in DATES if cws <= d <= cwe and R[d][ISO_COL] is not None]
pool_prev = [R[d][ISO_COL] for d in DATES
             if cws - timedelta(days=7) <= d <= cwe - timedelta(days=7)
             and R[d][ISO_COL] is not None]
E["pool_detail"] = dict(
    cohort_week=pool_now, cohort_week_cv=round(st.pstdev(pool_now) / st.mean(pool_now), 3),
    prev_week=pool_prev, prev_week_cv=round(st.pstdev(pool_prev) / st.mean(pool_prev), 3),
    series_max=max(R[d][ISO_COL] for d in DATES if R[d][ISO_COL] is not None),
    series_max_date=str(max((d for d in DATES if R[d][ISO_COL] is not None),
                            key=lambda d: R[d][ISO_COL])),
    biggest_one_day_fall=min(((R[d][ISO_COL] - R[d - timedelta(days=1)][ISO_COL]), str(d))
                             for d in DATES if d - timedelta(days=1) in R
                             and R[d][ISO_COL] is not None
                             and R[d - timedelta(days=1)][ISO_COL] is not None),
    investigation_col_last=str(last_on_or_before(anchor, INV_COL)),
    investigation_stale_days=(anchor - last_on_or_before(anchor, INV_COL)).days,
)
print(f"  cohort-week pool {pool_now} CV {E['pool_detail']['cohort_week_cv']:.3f}")
print(f"  previous-week pool {pool_prev} CV {E['pool_detail']['prev_week_cv']:.3f}")
print(f"  series max pool {E['pool_detail']['series_max']} on {E['pool_detail']['series_max_date']}; "
      f"biggest one-day fall {E['pool_detail']['biggest_one_day_fall']}")
print(f"  {INV_COL} last value {E['pool_detail']['investigation_col_last']} "
      f"({E['pool_detail']['investigation_stale_days']} days stale) -> "
      f"testing/case-finding volume UNOBSERVABLE")

# ------------------------------------------- 3.6 death-attribution signals ----
cfr, rescfr, unres, recs = [], [], [], []
w = cwe
while w >= date(2026, 10, 4):
    c, d_, rc = val(w, CASE_COL), val(w, DEATH_COL), val(w, REC_COL)
    if None not in (c, d_, rc):
        cfr.append((str(w), round(d_ / c, 4)))
        rescfr.append((str(w), round(d_ / (d_ + rc), 4)))
        unres.append((str(w), round(1 - (d_ + rc) / c, 4)))
    w -= timedelta(days=7)
cfr.reverse(); rescfr.reverse(); unres.reverse()
drift = [(cfr[i][0], round((cfr[i][1] - cfr[i - 1][1]) / 7, 6)) for i in range(1, len(cfr))]
w = cwe
while w >= date(2026, 10, 4):
    s = w - timedelta(days=6)
    recs.append((str(w), round(span(s - timedelta(days=1), s + timedelta(days=4), REC_COL) / 5, 1)))
    w -= timedelta(days=7)
recs.reverse()
E["death_signals"] = dict(cum_cfr=cfr, cfr_drift_per_day=drift, resolved_cfr=rescfr,
                          unresolved_share=unres, recoveries_mon_fri_per_day=recs,
                          dc_mon_fri=[(x["week_ending"], x["dc"]) for x in mf],
                          dc_full_week=[(x["week_ending"], x["dc"]) for x in weeks])
print("\n=== 3.6 DEATH-ATTRIBUTION SIGNALS ===")
print("  Mon-Fri death:case  " + "  ".join(f"{a[-5:]} {b:.3f}" for a, b in E["death_signals"]["dc_mon_fri"]))
print("  cumulative CFR      " + "  ".join(f"{a[-5:]} {b:.4f}" for a, b in cfr))
print("  CFR drift /day      " + "  ".join(f"{a[-5:]} {b:+.6f}" for a, b in drift))
print("  resolved-outcome CFR" + "  ".join(f" {a[-5:]} {b:.4f}" for a, b in rescfr))
print("  unresolved share    " + "  ".join(f"{a[-5:]} {b:.4f}" for a, b in unres))
print("  recoveries Mon-Fri  " + "  ".join(f"{a[-5:]} {b:.1f}" for a, b in recs))

# --------------------------------- 3.7 cadence / provenance / re-issues -------
meta = json.loads(META.read_text())
outd = list(csv.DictReader(OUTDATED.open()))
E["provenance"] = dict(
    github_latest={k: v["latest_date"] for k, v in meta["github"]["files"].items()},
    insp_fallback_date=meta["insp_fallback"]["date"],
    insp_fallback_report_number=meta["insp_fallback"]["report_number"],
    insp_fallback_pdf=meta["insp_fallback"]["pdf_url"],
    anchor_pdf_is_corrige="corrige" in meta["insp_fallback"]["pdf_url"].lower(),
    n_parser_conflicts=len(meta["github_parser_conflicts"]),
    last_parser_conflict=max(c["date"] for c in meta["github_parser_conflicts"]),
    n_gap_fallbacks=len(meta["insp_gap_fallbacks"]),
    last_gap_fallback=max(c["date"] for c in meta["insp_gap_fallbacks"]),
    n_outdated_reports=len(outd),
    last_outdated=dict(report_date=outd[-1]["report_date"], moved_at=outd[-1]["moved_at"][:10],
                       days_before_anchor=(anchor - date.fromisoformat(outd[-1]["report_date"])).days),
)
print("\n=== 3.7 CADENCE / PROVENANCE ===")
print(f"  mirror latest dates: {E['provenance']['github_latest']}")
print(f"  anchor sitrep N{E['provenance']['insp_fallback_report_number']} "
      f"({E['provenance']['insp_fallback_date']}); corrige re-issue: "
      f"{E['provenance']['anchor_pdf_is_corrige']}")
print(f"  parser conflicts {E['provenance']['n_parser_conflicts']} "
      f"(last {E['provenance']['last_parser_conflict']}); gap fallbacks "
      f"{E['provenance']['n_gap_fallbacks']} (last {E['provenance']['last_gap_fallback']})")
print(f"  outdated_INSP_reports.csv entries {E['provenance']['n_outdated_reports']}, "
      f"last report_date {E['provenance']['last_outdated']['report_date']} "
      f"({E['provenance']['last_outdated']['days_before_anchor']} days before anchor)")
# Sundays / Saturdays ingested
sundays = [(str(cwe - timedelta(days=7 * i)),
            val(cwe - timedelta(days=7 * i), CASE_COL) is not None) for i in range(8)]
saturdays = [(str(cwe - timedelta(days=7 * i + 1)),
              val(cwe - timedelta(days=7 * i + 1), CASE_COL) is not None) for i in range(8)]
E["cadence"] = dict(sundays=sundays, saturdays=saturdays)
print("  Sundays ingested (most recent first):  " + " ".join(f"{d[-5:]}:{'Y' if o else 'N'}" for d, o in sundays))
print("  Saturdays ingested (most recent first):" + " ".join(f"{d[-5:]}:{'Y' if o else 'N'}" for d, o in saturdays))

# ---------------------------- 3.8 revision triangle vs the 2026-11-24 vintage --
VINTAGE = {   # cells documented in reasoning/2026-11-24_future-underreporting-full.md
    "cum_cases": {"2026-11-15": 11432, "2026-11-16": 11504, "2026-11-17": 11613,
                  "2026-11-18": 11680, "2026-11-19": 11723, "2026-11-20": 11762},
    "cum_deaths": {"2026-11-15": 5593, "2026-11-16": 5630, "2026-11-17": 5678,
                   "2026-11-18": 5715, "2026-11-19": 5752, "2026-11-20": 5775},
    "cum_recovered": {"2026-11-16": 3142, "2026-11-17": 3148, "2026-11-18": 3190,
                      "2026-11-19": 3215, "2026-11-20": 3240},
    "iso": {"2026-11-16": 1743, "2026-11-17": 1743, "2026-11-18": 1722,
            "2026-11-19": 2079, "2026-11-20": 2036},
    "weekly_cases": {"2026-10-04": 487, "2026-10-11": 463, "2026-10-18": 486,
                     "2026-10-25": 508, "2026-11-01": 472, "2026-11-08": 458,
                     "2026-11-15": 442},
    "weekly_deaths": {"2026-10-04": 224, "2026-10-11": 233, "2026-10-18": 221,
                      "2026-10-25": 285, "2026-11-01": 239, "2026-11-08": 228,
                      "2026-11-15": 239},
}
COLMAP = {"cum_cases": CASE_COL, "cum_deaths": DEATH_COL,
          "cum_recovered": REC_COL, "iso": ISO_COL}
rest, checked = [], 0
for key, cells in VINTAGE.items():
    for ds, expect in cells.items():
        d = date.fromisoformat(ds)
        if key.startswith("weekly_"):
            col = CASE_COL if key.endswith("cases") else DEATH_COL
            got = span(d - timedelta(days=7), d, col)
        else:
            got = val(d, COLMAP[key])
        checked += 1
        if got != expect:
            rest.append(dict(cell=f"{key}@{ds}", vintage=expect, now=got))
E["revision_triangle"] = dict(cells_checked=checked, restatements=rest,
                              n_restatements=len(rest),
                              backfilled=[d for d in ("2026-10-07", "2026-10-08", "2026-11-02")
                                          if val(date.fromisoformat(d), CASE_COL) is not None],
                              still_absent=[d for d in ("2026-10-07", "2026-10-08", "2026-11-02")
                                            if val(date.fromisoformat(d), CASE_COL) is None])
print("\n=== 3.8 REVISION TRIANGLE vs the 2026-11-24 vintage ===")
print(f"  {checked} cells re-checked; restatements {len(rest)}: {rest or 'none'}")
print(f"  still absent: {E['revision_triangle']['still_absent']}; "
      f"back-filled: {E['revision_triangle']['backfilled'] or 'none'}")

# ------------------- 9. scoring the 2026-11-24 run against what has arrived ----
prior_completed = dict(cases=461.523865, deaths=254.37465386666668)
prior_N = dict(cases=464.30737129269903, deaths=256.44257829631255)
prior_M = dict(cases=0.9940050353175541, deaths=0.9919361112207488)
realised_prev_week = dict(cases=wk(1, CASE_COL), deaths=wk(1, DEATH_COL))
realised_cohort_week = dict(cases=wk(0, CASE_COL), deaths=wk(0, DEATH_COL))
score = {}
for m in ("cases", "deaths"):
    score[m] = dict(
        prior_completion=round(prior_completed[m], 1),
        realised_week_to_2026_11_22=realised_prev_week[m],
        completion_error_pct=round(100 * (prior_completed[m] / realised_prev_week[m] - 1), 1),
        prior_implied_N_cohort_11_22=round(prior_N[m], 1),
        prior_implied_next_week_flow=round(prior_N[m] * prior_M[m], 1),
        realised_week_to_2026_11_29=realised_cohort_week[m],
        next_week_flow_error_pct=round(
            100 * (prior_N[m] * prior_M[m] / realised_cohort_week[m] - 1), 1))
E["scoring_prior"] = score
print("\n=== 9. SCORING THE 2026-11-24 RUN ===")
for m, v in score.items():
    print(f"  {m:6s} completion of wk to 11-22: predicted {v['prior_completion']:.1f}, "
          f"realised {v['realised_week_to_2026_11_22']} -> {v['completion_error_pct']:+.1f}%")
    print(f"         its implied eventually-reported cohort N {v['prior_implied_N_cohort_11_22']:.0f}"
          f" => expected report-date flow next week {v['prior_implied_next_week_flow']:.1f}; "
          f"realised {v['realised_week_to_2026_11_29']} -> {v['next_week_flow_error_pct']:+.1f}%")
# the weekend-factor calls it made
E["scoring_weekend"] = dict(
    predicted=dict(sat=dict(cases=0.981, deaths=0.984), sun=dict(cases=1.015, deaths=1.007)),
    realised=dict(sat=dict(cases=sat[-2]["cases"]["sat_factor"],
                           deaths=sat[-2]["deaths"]["sat_factor"]),
                  sun=dict(cases=sat[-2]["cases"]["sun_factor"],
                           deaths=sat[-2]["deaths"]["sun_factor"])))
print(f"  weekend factors for wk to 11-22: predicted Sat {0.981}/{0.984} Sun {1.015}/{1.007}; "
      f"realised Sat {sat[-2]['cases']['sat_factor']}/{sat[-2]['deaths']['sat_factor']} "
      f"Sun {sat[-2]['cases']['sun_factor']}/{sat[-2]['deaths']['sun_factor']}")

E["file_md5"] = dict(daily=hashlib.md5(DAILY.read_bytes()).hexdigest(),
                     metadata=hashlib.md5(META.read_bytes()).hexdigest())
OUT.write_text(json.dumps(E, indent=1, default=str))
print(f"\nwrote {OUT.relative_to(ROOT)}")
