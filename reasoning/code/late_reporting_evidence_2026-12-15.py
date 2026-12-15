#!/usr/bin/env python3
"""
EVIDENCE ONLY -- measures, sets no parameter.
Late-reporting (backfill) nowcast, 2026 Bundibugyo EVD outbreak, DRC.
forecast_date = 2026-12-15, information cutoff 2026-12-15T00:00Z.

Every number printed here is derived from files under data/processed/ and
forecasts/ in this repository.  Section numbers match
reasoning/2026-12-15_future-underreporting-full.md.

FRAME THIS WEEK.  anchor_date = 2026-12-12 is a SATURDAY (as it was last week)
while current_week_ending = 2026-12-13 is the Sunday that closes the cohort week,
so the cohort week (Mon 2026-12-07 -> Sun 2026-12-13) is observed 6/7 by
cumulative differencing.  Blocks that would otherwise assume a complete week are
computed on the Mon-Sat sub-block instead, and say so.

NEW THIS WEEK (sections 3.5b and 3.7b):
  * the congestion gauge is re-measured against EVERY available baseline week,
    not only the pre-episode week, because its reading turns out to be driven by
    the choice of baseline rather than by the current state;
  * the seven new github/parser conflicts are reconciled against the daily
    increments of the mirror series, to classify them as a sitrep LAYOUT change
    rather than a data disagreement.

Writes reasoning/code/_late_evidence_2026-12-15.json.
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
OUT = ROOT / "reasoning/code/_late_evidence_2026-12-15.json"

FORECAST_DATE = date(2026, 12, 15)
INFO_CUTOFF = "2026-12-15T00:00Z"
CASE_COL = "national_cumulative_confirmed_cases"
DEATH_COL = "national_cumulative_confirmed_deaths"
REC_COL = "national_cumulative_recovered_cases"
ISO_COL = "national_suspected_cases_in_isolation"
INV_COL = "national_suspected_cases_under_investigation"
DOWN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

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
NOBS = max(0, min((anchor - cws).days + 1, 7))          # 6 this week
E["frame"] = dict(
    forecast_date=str(FORECAST_DATE), info_cutoff=INFO_CUTOFF,
    current_week_ending=str(cwe), current_week_ending_dow=cwe.strftime("%A"),
    cohort_start=str(cws),
    anchor_date=str(anchor), anchor_dow=anchor.strftime("%A"),
    anchor_cases=val(anchor, CASE_COL), anchor_deaths=val(anchor, DEATH_COL),
    feed_staleness_days=(FORECAST_DATE - anchor).days,
    n_rows=len(DATES), first_row=str(DATES[0]), last_row=str(DATES[-1]),
    cohort_flow_days_observed=NOBS,
    horizon_0_report_observed=bool(anchor >= cwe),
    horizons={str(k): str(cwe + timedelta(days=7 * k)) for k in range(5)},
)
print("=== 0. FRAME ===")
for k, v in E["frame"].items():
    print(f"  {k:30s} {v}")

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
                  if d >= date(2026, 11, 2)
                  and (d not in R or R[d][CASE_COL] is None)]
ndays = (DATES[-1] - date(2026, 11, 2)).days + 1
E["quality"] = dict(monotonicity_violations=mono, ordering_violations=order,
                    missing_confirmed_days_since_2026_11_02=missing_recent,
                    coverage=f"{ndays - len(missing_recent)}/{ndays}")
print("\n=== 1. DATA QUALITY ===")
print("  monotonicity violations:", mono, " ordering violations:", order)
print("  missing confirmed days since 2026-11-02:", missing_recent or "none",
      f" coverage {E['quality']['coverage']}")

# -------------------------------------------- 3.1 weekly report-date totals ---
weeks = []
w = cwe
while w >= date(2026, 10, 4):
    s = w - timedelta(days=6)
    c = span(s - timedelta(days=1), w, CASE_COL)
    dd = span(s - timedelta(days=1), w, DEATH_COL)
    iso = [R[x][ISO_COL] for x in DATES if s <= x <= w and R[x][ISO_COL] is not None]
    days = sum(1 for x in DATES if s <= x <= w and R[x][CASE_COL] is not None)
    weeks.append(dict(week_ending=str(w), cases=c, deaths=dd,
                      dc=round(dd / c, 3) if c else None, days_present=days,
                      complete=days >= 7,
                      iso_mean=round(st.mean(iso), 1) if iso else None, iso_n=len(iso),
                      gauge=round(st.mean(iso) / c, 3) if iso and c else None))
    w -= timedelta(days=7)
weeks.reverse()
E["weekly"] = weeks
print("\n=== 3.1 WEEKLY REPORT-DATE TOTALS (cumulative differences) ===")
print("  week_end     cases deaths   d:c  days  iso_mean(n)  gauge")
for x in weeks:
    tag = "" if x["complete"] else "  <-- PARTIAL (Mon-Sat only)"
    print(f"  {x['week_ending']}  {x['cases']:5d} {x['deaths']:6d} {x['dc']:5.3f} "
          f"{x['days_present']:4d}  {x['iso_mean']:7.1f}({x['iso_n']})  {x['gauge']:6.3f}{tag}")


def blockspan(i, lo_off, hi_off, col):
    """weeks-back i, weekday offsets lo..hi inside that week"""
    end = cwe - timedelta(days=7 * i)
    s = end - timedelta(days=6)
    return span(s + timedelta(days=lo_off) - timedelta(days=1),
                s + timedelta(days=hi_off), col)


for name, hi_off in (("mon_fri", 4), ("mon_sat", 5)):
    blocks = []
    w = cwe
    while w >= date(2026, 10, 4):
        i = (cwe - w).days // 7
        s = w - timedelta(days=6)
        hi = s + timedelta(days=hi_off)
        c = blockspan(i, 0, hi_off, CASE_COL)
        dd = blockspan(i, 0, hi_off, DEATH_COL)
        iso = [R[x][ISO_COL] for x in DATES if s <= x <= hi and R[x][ISO_COL] is not None]
        blocks.append(dict(week_ending=str(w), cases=c, deaths=dd,
                           dc=round(dd / c, 3) if c else None,
                           iso_mean=round(st.mean(iso), 1) if iso else None,
                           iso_n=len(iso),
                           gauge=round(st.mean(iso) / c, 3) if iso and c else None))
        w -= timedelta(days=7)
    blocks.reverse()
    E[name] = blocks
    print(f"\n  LIKE-FOR-LIKE {'Mon-Fri' if hi_off == 4 else 'Mon-Sat'} blocks")
    print("  week_end     cases deaths   d:c  iso_mean(n)  gauge")
    for x in blocks:
        print(f"  {x['week_ending']}  {x['cases']:5d} {x['deaths']:6d} {x['dc']:5.3f}  "
              f"{x['iso_mean']:7.1f}({x['iso_n']})  {x['gauge']:6.3f}")
mf, ms = E["mon_fri"], E["mon_sat"]

coh = []
for i in range(7):
    d = cws + timedelta(days=i)
    coh.append(dict(date=str(d), dow=d.strftime("%a"),
                    cases=day_inc(d, CASE_COL), deaths=day_inc(d, DEATH_COL),
                    iso=val(d, ISO_COL), recovered=val(d, REC_COL)))
E["cohort_days"] = coh
print(f"\n  COHORT WEEK daily increments (Mon {cws} -> Sun {cwe}; {NOBS}/7 observed)")
for x in coh:
    if x["cases"] is None:
        print(f"   {x['date']} {x['dow']}  ***NOT YET REPORTED (beyond anchor {anchor})***")
        continue
    print(f"   {x['date']} {x['dow']}  cases {x['cases']:+4d}  deaths {x['deaths']:+4d}"
          f"  iso {x['iso']:5d}  recovered {x['recovered']:5d}")
obs_c = [x["cases"] for x in coh if x["cases"] is not None]
obs_d = [x["deaths"] for x in coh if x["deaths"] is not None]
obs_i = [x["iso"] for x in coh if x["iso"] is not None]
E["cohort_observed"] = dict(days=len(obs_c), cases=sum(obs_c), deaths=sum(obs_d),
                            iso_mean=round(st.mean(obs_i), 2),
                            iso_cv=round(st.pstdev(obs_i) / st.mean(obs_i), 3),
                            dc=round(sum(obs_d) / sum(obs_c), 3))
print(f"   {len(obs_c)}-day total  cases {sum(obs_c)}  deaths {sum(obs_d)}  "
      f"d:c {sum(obs_d)/sum(obs_c):.3f}  iso mean {st.mean(obs_i):.1f}")

# ------------------------------------------- 3.1b Saturday / Sunday factors ---
wf = []
w = cwe
while w >= date(2026, 9, 27):
    s = w - timedelta(days=6)
    fri, sa = s + timedelta(days=4), s + timedelta(days=5)
    rec = dict(week_ending=str(w))
    for metric, col in (("cases", CASE_COL), ("deaths", DEATH_COL)):
        mfv = span(s - timedelta(days=1), fri, col) if last_on_or_before(fri, col) and \
            last_on_or_before(fri, col) >= fri else None
        satv = day_inc(sa, col)
        sunv = day_inc(w, col)
        msv = span(s - timedelta(days=1), sa, col) if last_on_or_before(sa, col) and \
            last_on_or_before(sa, col) >= sa else None
        rec[metric] = dict(
            sat=satv, sat_factor=round(satv / (mfv / 5), 3) if satv is not None and mfv else None,
            sun=sunv, sun_factor=round(sunv / (msv / 6), 3) if sunv is not None and msv else None)
    wf.append(rec)
    w -= timedelta(days=7)
wf.reverse()
E["weekend_factors"] = wf
print("\n=== 3.1b SATURDAY / SUNDAY FACTORS ===")
print("  week_end     Sat c/d      SatFac c/d     Sun c/d      SunFac c/d")


def f3(x):
    return "  n/a " if x is None else f"{x:6.3f}"


for x in wf:
    print(f"  {x['week_ending']}  {str(x['cases']['sat']):>4}/{str(x['deaths']['sat']):<4} "
          f" {f3(x['cases']['sat_factor'])}/{f3(x['deaths']['sat_factor'])} "
          f" {str(x['cases']['sun']):>4}/{str(x['deaths']['sun']):<4} "
          f" {f3(x['cases']['sun_factor'])}/{f3(x['deaths']['sun_factor'])}")
summ = {}
for metric in ("cases", "deaths"):
    for which, key in (("sat", "sat_factor"), ("sun", "sun_factor")):
        v = [x[metric][key] for x in wf if x[metric][key] is not None]
        v5 = v[-5:]
        summ[f"{metric}_{which}"] = dict(
            n=len(v), mean=round(st.mean(v), 3), median=round(st.median(v), 3),
            shrunk_median=round(1 + 0.75 * (st.median(v) - 1), 3),
            median_last5=round(st.median(v5), 3),
            shrunk_median_last5=round(1 + 0.75 * (st.median(v5) - 1), 3),
            lo=min(v), hi=max(v), values=v)
E["weekend_factor_summary"] = summ
for k, v in summ.items():
    print(f"  {k:14s} n={v['n']} mean {v['mean']:.3f} median {v['median']:.3f} "
          f"-> shrunk {v['shrunk_median']:.3f}   (last5 median {v['median_last5']:.3f} "
          f"-> shrunk {v['shrunk_median_last5']:.3f})   span {v['lo']:.3f}-{v['hi']:.3f}")

# ------------------------------------------------------ 3.1c trend views r ---
def wk(i, col):
    end = cwe - timedelta(days=7 * i)
    return span(end - timedelta(days=7), end, col)


views = {}
for metric, col in (("cases", CASE_COL), ("deaths", DEATH_COL)):
    ms_now, ms_1, ms_2 = (blockspan(0, 0, 5, col), blockspan(1, 0, 5, col),
                          blockspan(2, 0, 5, col))
    mf_now, mf_1, mf_2 = (blockspan(0, 0, 4, col), blockspan(1, 0, 4, col),
                          blockspan(2, 0, 4, col))
    ms_prev4 = [blockspan(i, 0, 5, col) for i in range(1, 5)]
    last4 = sum(wk(i, col) for i in range(1, 5))          # complete weeks only
    prev4 = sum(wk(i, col) for i in range(5, 9))
    views[metric] = dict(
        mon_sat_lfl=round(ms_now / ms_1, 3),
        mon_fri_lfl=round(mf_now / mf_1, 3),
        mon_sat_two_weeks=round((ms_now / ms_2) ** 0.5, 3),
        mon_fri_two_weeks=round((mf_now / mf_2) ** 0.5, 3),
        mon_sat_vs_prev4_mean=round(ms_now / st.mean(ms_prev4), 3),
        four_on_four_complete=round((last4 / prev4) ** 0.25, 3),
        last4=last4, prev4=prev4,
        blocks=dict(mon_sat_now=ms_now, mon_sat_prev=ms_1, mon_sat_prev4=ms_prev4,
                    mon_fri_now=mf_now, mon_fri_prev=mf_1, mon_fri_2wk=mf_2))
    v = views[metric]
    v["mean_of_views"] = round(st.mean([v["mon_sat_lfl"], v["mon_fri_lfl"],
                                        v["mon_sat_two_weeks"],
                                        v["mon_sat_vs_prev4_mean"],
                                        v["four_on_four_complete"]]), 3)
E["trend_views"] = views
print("\n=== 3.1c TREND VIEWS (weekly growth factor r) -- Mon-Sat is the like-for-like "
      "view this week, the cohort week being 6/7 ===")
for m, v in views.items():
    print(f"  {m:6s} Mon-Sat lfl {v['mon_sat_lfl']:.3f} ({v['blocks']['mon_sat_now']}/"
          f"{v['blocks']['mon_sat_prev']})   Mon-Fri lfl {v['mon_fri_lfl']:.3f} "
          f"({v['blocks']['mon_fri_now']}/{v['blocks']['mon_fri_prev']})")
    print(f"         2wk Mon-Sat {v['mon_sat_two_weeks']:.3f}  2wk Mon-Fri "
          f"{v['mon_fri_two_weeks']:.3f}  Mon-Sat vs prev-4 mean "
          f"{v['mon_sat_vs_prev4_mean']:.3f} (prev4 {v['blocks']['mon_sat_prev4']})")
    print(f"         4-on-4 complete weeks {v['four_on_four_complete']:.3f} "
          f"({v['last4']}/{v['prev4']})   MEAN of the five views {v['mean_of_views']:.3f}")

# ------------------------------------------------- 3.2 day-of-week factors ---
def dow_prior(skip_weeks, exclude_congested):
    acc = {m: {i: [] for i in range(7)} for m in ("cases", "deaths")}
    w = cwe - timedelta(days=7 * skip_weeks)
    while w >= date(2026, 9, 27):
        if exclude_congested and str(w) == "2026-11-22":
            w -= timedelta(days=7)
            continue
        s = w - timedelta(days=6)
        for metric, col in (("cases", CASE_COL), ("deaths", DEATH_COL)):
            tot = span(s - timedelta(days=1), w, col)
            incs = [day_inc(s + timedelta(days=i), col) for i in range(7)]
            if tot and all(x is not None for x in incs):
                for i, x in enumerate(incs):
                    acc[metric][i].append(x / (tot / 7))
        w -= timedelta(days=7)
    return ({m: {DOWN[i]: round(st.mean(acc[m][i]), 3) for i in range(7)} for m in acc},
            {m: len(acc[m][0]) for m in acc})


dowf, dow_n = dow_prior(1, False)
dowf2, dow2_n = dow_prior(1, True)
E["dow_factors"] = dowf
E["dow_n_weeks"] = dow_n
E["dow_factors_excl_congested_week"] = dowf2
E["dow2_n_weeks"] = dow2_n
print("\n=== 3.2 DAY-OF-WEEK FACTORS (complete weeks BEFORE the cohort week) ===")
for m in dowf:
    print(f"  {m:6s} all n={dow_n[m]}             " + "  ".join(f"{k} {v:.3f}" for k, v in dowf[m].items()))
for m in dowf2:
    print(f"  {m:6s} excl. wk to 11-22 n={dow2_n[m]}  "
          + "  ".join(f"{k} {v:.3f}" for k, v in dowf2[m].items()))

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
for m in ("cases", "deaths"):
    cvs = sorted(x[m]["cv"] for x in disp)
    cur = disp[-1][m]["cv"]
    print(f"  {m:6s} cohort CV {cur:.3f} ranks {cvs.index(cur)+1} of {len(cvs)} "
          f"(1 = lowest); range {cvs[0]:.3f}-{cvs[-1]:.3f}")
    E.setdefault("dispersion_rank", {})[m] = dict(cv=cur, rank=cvs.index(cur) + 1,
                                                  n=len(cvs), lo=cvs[0], hi=cvs[-1])

te = {}
for metric, col in (("cases", CASE_COL), ("deaths", DEATH_COL)):
    incs = [day_inc(cws + timedelta(days=i), col) for i in range(6)]
    rec = dict(observed_days=6, block_total=sum(incs))
    for tag, ff in (("all_weeks", dowf[metric]), ("excl_congested", dowf2[metric])):
        s6 = sum(ff[DOWN[i]] for i in range(6))
        wkmean = sum(incs) / s6
        rec[tag] = dict(
            implied_week_mean=round(wkmean, 2),
            exp_thu_fri=round((ff["Thu"] + ff["Fri"]) / 2 * wkmean, 1),
            obs_thu_fri=round((incs[3] + incs[4]) / 2, 1),
            pct_thu_fri=round(100 * ((incs[3] + incs[4]) / 2 /
                                     ((ff["Thu"] + ff["Fri"]) / 2 * wkmean) - 1), 1),
            exp_sat=round(ff["Sat"] * wkmean, 1), obs_sat=incs[5],
            pct_sat=round(100 * (incs[5] / (ff["Sat"] * wkmean) - 1), 1),
            exp_fri=round(ff["Fri"] * wkmean, 1), obs_fri=incs[4],
            pct_fri=round(100 * (incs[4] / (ff["Fri"] * wkmean) - 1), 1))
    te[metric] = rec
E["trailing_edge"] = te
print("\n  TRAILING EDGE of the cohort week vs its own day-of-week expectation "
      "(Mon-Sat block, implied week mean)")
for m, v in te.items():
    for tag in ("all_weeks", "excl_congested"):
        a = v[tag]
        print(f"  {m:6s} [{tag:14s}] week mean {a['implied_week_mean']:.2f}/d;  "
              f"Thu+Fri exp {a['exp_thu_fri']:.1f} obs {a['obs_thu_fri']:.1f} "
              f"-> {a['pct_thu_fri']:+.1f}%;   Fri exp {a['exp_fri']:.1f} obs {a['obs_fri']} "
              f"-> {a['pct_fri']:+.1f}%;   Sat(=ANCHOR) exp {a['exp_sat']:.1f} "
              f"obs {a['obs_sat']} -> {a['pct_sat']:+.1f}%")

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
    incs = [(day_inc(cws + timedelta(days=i), col), cws + timedelta(days=i))
            for i in range(7) if day_inc(cws + timedelta(days=i), col) is not None]
    mx, mxd = max(incs)
    hist = [day_inc(mxd - timedelta(days=j), col) for j in range(1, 8)]
    hist = [h for h in hist if h is not None]
    med = st.median(hist)
    rec["cohort_max_day"] = dict(date=str(mxd), inc=mx, trailing_median=med,
                                 ratio=round(mx / med, 3), excess=mx - med,
                                 flagged=bool(mx >= 2.0 * med and mx - med >= 30),
                                 ratio_test=bool(mx >= 2.0 * med),
                                 excess_test=bool(mx - med >= 30))
    det[metric] = rec
E["dump_detector"] = det
print("\n=== 3.4 LUMPY-BACKFILL DETECTOR (ratio >= 2.0x trailing-7d median AND excess >= 30) ===")
for m, v in det.items():
    cm = v["cohort_max_day"]
    print(f"  {m:6s} 4w {v['4w']['flagged_excess']}/{v['4w']['total']} = {v['4w']['pct']}% ;"
          f"  8w {v['8w']['flagged_excess']}/{v['8w']['total']} = {v['8w']['pct']}% ;"
          f"  cohort max {cm['date']} +{cm['inc']} vs median {cm['trailing_median']} "
          f"ratio {cm['ratio']:.3f} ({'pass' if cm['ratio_test'] else 'fail'}) "
          f"excess {cm['excess']:+d} ({'pass' if cm['excess_test'] else 'fail'}) -> "
          f"{'FLAG' if cm['flagged'] else 'no flag'}")
post = [(day_inc(d, DEATH_COL), str(d)) for d in DATES if d > date(2026, 10, 30)
        and day_inc(d, DEATH_COL) is not None]
E["max_daily_death_since_314_batch"] = dict(value=max(post)[0], date=max(post)[1],
                                            days_since_batch=(anchor - date(2026, 10, 30)).days,
                                            top5=sorted(post, reverse=True)[:5])
print(f"  largest single-day death increment after 2026-10-30: {max(post)[0]} on {max(post)[1]}"
      f"  (batch pending {E['max_daily_death_since_314_batch']['days_since_batch']} days); "
      f"top5 {sorted(post, reverse=True)[:5]}")

# ------------------------------------------- 3.5 congestion / Little's law ----
def block(i, lo_off, hi_off, col):
    end = cwe - timedelta(days=7 * i)
    s = end - timedelta(days=6)
    lo, hi = s + timedelta(days=lo_off), s + timedelta(days=hi_off)
    confs = span(lo - timedelta(days=1), hi, col)
    iso = [R[x][ISO_COL] for x in DATES if lo <= x <= hi and R[x][ISO_COL] is not None]
    return confs, (st.mean(iso) if iso else None), len(iso)


little = {}
for label, lo_off, hi_off, base_i in (
        ("Mon-Fri vs wk to 2026-11-15 (pre-episode)", 0, 4, 4),
        ("Tue-Fri vs wk to 2026-11-15 (pre-episode)", 1, 4, 4),
        ("Mon-Sat vs wk to 2026-11-15 (pre-episode)", 0, 5, 4),
        ("Mon-Sat week on week (vs wk to 2026-12-06)", 0, 5, 1),
        ("Mon-Fri week on week (vs wk to 2026-12-06)", 0, 4, 1)):
    c0, p0, n0 = block(0, lo_off, hi_off, CASE_COL)
    c1, p1, n1 = block(base_i, lo_off, hi_off, CASE_COL)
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
PRE = ["Mon-Fri vs wk to 2026-11-15 (pre-episode)",
       "Tue-Fri vs wk to 2026-11-15 (pre-episode)",
       "Mon-Sat vs wk to 2026-11-15 (pre-episode)"]
E["little_pre_episode_mean"] = round(st.mean([little[k]["multiplier"] for k in PRE]), 4)
E["little_pre_episode_spread"] = round(max(little[k]["multiplier"] for k in PRE)
                                       - min(little[k]["multiplier"] for k in PRE), 4)
print(f"  mean of the three PRE-EPISODE windows = {E['little_pre_episode_mean']:.3f} "
      f"(spread {E['little_pre_episode_spread']:.3f})")

# --- 3.5b NEW: the gauge against EVERY available baseline week ---------------
base_sweep = []
for bi in range(1, 11):
    b = cwe - timedelta(days=7 * bi)
    rec = dict(baseline_week_ending=str(b))
    ok = True
    for tag, lo, hi in (("mon_sat", 0, 5), ("mon_fri", 0, 4)):
        try:
            c0, p0, _ = block(0, lo, hi, CASE_COL)
            c1, p1, _ = block(bi, lo, hi, CASE_COL)
            if None in (c0, c1, p0, p1) or c1 == 0 or p1 == 0:
                ok = False
                break
            rec[tag] = dict(pool_then=round(p1, 1), pool_now=round(p0, 1),
                            conf_then=c1, conf_now=c0,
                            multiplier=round((p0 / p1) / (c0 / c1), 3))
        except Exception:
            ok = False
            break
    if ok:
        base_sweep.append(rec)
mults = [x["mon_sat"]["multiplier"] for x in base_sweep]
clean = [x for x in base_sweep
         if x["baseline_week_ending"] not in ("2026-11-22", "2026-11-15", "2026-12-06",
                                              "2026-11-29")]
E["gauge_baseline_sweep"] = dict(
    rows=base_sweep, mon_sat_min=min(mults), mon_sat_max=max(mults),
    clean_baselines=[x["baseline_week_ending"] for x in clean],
    clean_mon_sat=[x["mon_sat"]["multiplier"] for x in clean],
    clean_mon_sat_mean=round(st.mean([x["mon_sat"]["multiplier"] for x in clean]), 3),
    clean_mon_fri=[x["mon_fri"]["multiplier"] for x in clean],
    clean_mon_fri_mean=round(st.mean([x["mon_fri"]["multiplier"] for x in clean]), 3))
print("\n=== 3.5b THE GAUGE AGAINST EVERY BASELINE WEEK (cases) ===")
print("  baseline_wk   Mon-Sat pool_then->now  conf_then->now  mult | Mon-Fri mult")
for x in base_sweep:
    a, b = x["mon_sat"], x["mon_fri"]
    print(f"  {x['baseline_week_ending']}   {a['pool_then']:7.1f}->{a['pool_now']:7.1f}"
          f"   {a['conf_then']:4d}->{a['conf_now']:4d}   {a['multiplier']:6.3f} | "
          f"{b['multiplier']:6.3f}")
print(f"  Mon-Sat multiplier spans {min(mults):.3f} .. {max(mults):.3f} ACROSS BASELINES; "
      f"the pre-episode week (2026-11-15) gives {little[PRE[2]]['multiplier']:.3f}")
print(f"  'clean' (pre-congestion, Oct-early Nov) baselines "
      f"{E['gauge_baseline_sweep']['clean_baselines']} give Mon-Sat "
      f"{E['gauge_baseline_sweep']['clean_mon_sat']} (mean "
      f"{E['gauge_baseline_sweep']['clean_mon_sat_mean']:.3f}), Mon-Fri mean "
      f"{E['gauge_baseline_sweep']['clean_mon_fri_mean']:.3f}")

pool_now = [R[d][ISO_COL] for d in DATES if cws <= d <= cwe and R[d][ISO_COL] is not None]
pool_prev = [R[d][ISO_COL] for d in DATES
             if cws - timedelta(days=7) <= d <= cwe - timedelta(days=7)
             and R[d][ISO_COL] is not None]
falls = sorted(((R[d][ISO_COL] - R[d - timedelta(days=1)][ISO_COL]), str(d))
               for d in DATES if d - timedelta(days=1) in R
               and R[d][ISO_COL] is not None
               and R[d - timedelta(days=1)][ISO_COL] is not None)
E["pool_detail"] = dict(
    cohort_week=pool_now, cohort_week_cv=round(st.pstdev(pool_now) / st.mean(pool_now), 3),
    cohort_week_trend=f"{pool_now[0]} -> {pool_now[-1]} ({100*(pool_now[-1]/pool_now[0]-1):+.1f}%)",
    prev_week=pool_prev, prev_week_cv=round(st.pstdev(pool_prev) / st.mean(pool_prev), 3),
    series_max=max(R[d][ISO_COL] for d in DATES if R[d][ISO_COL] is not None),
    biggest_one_day_falls=falls[:3],
    biggest_fall_in_cohort_week=min((R[d][ISO_COL] - R[d - timedelta(days=1)][ISO_COL], str(d))
                                    for d in DATES if cws <= d <= cwe
                                    and d - timedelta(days=1) in R
                                    and R[d][ISO_COL] is not None
                                    and R[d - timedelta(days=1)][ISO_COL] is not None),
    investigation_col_last=str(last_on_or_before(anchor, INV_COL)),
    investigation_stale_days=(anchor - last_on_or_before(anchor, INV_COL)).days)
print(f"  cohort-week pool {pool_now} CV {E['pool_detail']['cohort_week_cv']:.3f}  "
      f"trend {E['pool_detail']['cohort_week_trend']}")
print(f"  previous-week pool {pool_prev} CV {E['pool_detail']['prev_week_cv']:.3f}")
print(f"  three biggest one-day pool falls in the series: {falls[:3]}; "
      f"biggest inside the cohort week {E['pool_detail']['biggest_fall_in_cohort_week']}")
print(f"  {INV_COL} last value {E['pool_detail']['investigation_col_last']} "
      f"({E['pool_detail']['investigation_stale_days']} days stale) -> "
      f"testing/case-finding volume UNOBSERVABLE")

# ------------------------------------------- 3.6 death-attribution signals ----
cfr, rescfr, unres, recs = [], [], [], []
anchors = []
w = anchor
while w >= date(2026, 10, 10):
    anchors.append(w)
    w -= timedelta(days=7)
anchors.reverse()
for w in anchors:
    c, d_, rc = val(w, CASE_COL), val(w, DEATH_COL), val(w, REC_COL)
    if None not in (c, d_, rc):
        cfr.append((str(w), round(d_ / c, 4)))
        rescfr.append((str(w), round(d_ / (d_ + rc), 4)))
        unres.append((str(w), round(1 - (d_ + rc) / c, 4)))
drift = [(cfr[i][0], round((cfr[i][1] - cfr[i - 1][1]) / 7, 6)) for i in range(1, len(cfr))]
for i in range(len(E["mon_fri"])):
    we = date.fromisoformat(E["mon_fri"][i]["week_ending"])
    j = (cwe - we).days // 7
    recs.append((str(we), round(blockspan(j, 0, 4, REC_COL) / 5, 1)))
E["death_signals"] = dict(cum_cfr=cfr, cfr_drift_per_day=drift, resolved_cfr=rescfr,
                          unresolved_share=unres, recoveries_mon_fri_per_day=recs,
                          dc_mon_fri=[(x["week_ending"], x["dc"]) for x in mf],
                          dc_mon_sat=[(x["week_ending"], x["dc"]) for x in ms],
                          deaths_mon_sat=[(x["week_ending"], x["deaths"]) for x in ms],
                          cases_mon_sat=[(x["week_ending"], x["cases"]) for x in ms])
print("\n=== 3.6 DEATH-ATTRIBUTION SIGNALS  (CFR series anchored on the ANCHOR weekday) ===")
print("  Mon-Fri death:case  " + "  ".join(f"{a[-5:]} {b:.3f}" for a, b in E["death_signals"]["dc_mon_fri"]))
print("  Mon-Sat death:case  " + "  ".join(f"{a[-5:]} {b:.3f}" for a, b in E["death_signals"]["dc_mon_sat"]))
print("  Mon-Sat deaths      " + "  ".join(f"{a[-5:]} {b:4d}" for a, b in E["death_signals"]["deaths_mon_sat"]))
print("  Mon-Sat cases       " + "  ".join(f"{a[-5:]} {b:4d}" for a, b in E["death_signals"]["cases_mon_sat"]))
print("  cumulative CFR      " + "  ".join(f"{a[-5:]} {b:.4f}" for a, b in cfr))
print("  CFR drift /day      " + "  ".join(f"{a[-5:]} {b:+.6f}" for a, b in drift))
print("  resolved-outcome CFR" + "  ".join(f" {a[-5:]} {b:.4f}" for a, b in rescfr))
print("  unresolved share    " + "  ".join(f"{a[-5:]} {b:.4f}" for a, b in unres))
print("  recoveries Mon-Fri  " + "  ".join(f"{a[-5:]} {b:.1f}" for a, b in recs))
ms4 = [b for _, b in E["death_signals"]["deaths_mon_sat"][-5:-1]]
E["death_excess"] = dict(
    cohort_mon_sat_deaths=ms[-1]["deaths"], prev4_mon_sat_mean=round(st.mean(ms4), 1),
    pct_vs_prev4=round(100 * (ms[-1]["deaths"] / st.mean(ms4) - 1), 1),
    cohort_mon_sat_cases=ms[-1]["cases"],
    prev4_mon_sat_cases_mean=round(st.mean([x["cases"] for x in ms[-5:-1]]), 1),
    cases_pct_vs_prev4=round(100 * (ms[-1]["cases"]
                                    / st.mean([x["cases"] for x in ms[-5:-1]]) - 1), 1),
    implied_at_prev_week_dc=round(ms[-2]["dc"] * ms[-1]["cases"], 1),
    excess_vs_prev_week_dc=round(ms[-1]["deaths"] - ms[-2]["dc"] * ms[-1]["cases"], 1),
    prev4_dc_mean=round(st.mean([x["dc"] for x in ms[-5:-1]]), 3),
    implied_at_prev4_dc=round(st.mean([x["dc"] for x in ms[-5:-1]]) * ms[-1]["cases"], 1),
    excess_vs_prev4_dc=round(ms[-1]["deaths"]
                             - st.mean([x["dc"] for x in ms[-5:-1]]) * ms[-1]["cases"], 1),
    dc_rank_mon_sat=sorted(x["dc"] for x in ms).index(ms[-1]["dc"]) + 1, n_blocks=len(ms))
print(f"  cohort Mon-Sat deaths {ms[-1]['deaths']} vs previous-4 Mon-Sat mean "
      f"{st.mean(ms4):.1f} -> {E['death_excess']['pct_vs_prev4']:+.1f}%  "
      f"(cases {ms[-1]['cases']} vs {E['death_excess']['prev4_mon_sat_cases_mean']} -> "
      f"{E['death_excess']['cases_pct_vs_prev4']:+.1f}%)")
print(f"  at the PREVIOUS week's Mon-Sat d:c ({ms[-2]['dc']:.3f}) the cohort's "
      f"{ms[-1]['cases']} cases imply {E['death_excess']['implied_at_prev_week_dc']:.1f} deaths "
      f"-> excess {E['death_excess']['excess_vs_prev_week_dc']:+.1f}")
print(f"  at the previous FOUR weeks' mean Mon-Sat d:c "
      f"({E['death_excess']['prev4_dc_mean']:.3f}) -> implied "
      f"{E['death_excess']['implied_at_prev4_dc']:.1f}, excess "
      f"{E['death_excess']['excess_vs_prev4_dc']:+.1f}")
print(f"  cohort Mon-Sat d:c {ms[-1]['dc']:.3f} ranks {E['death_excess']['dc_rank_mon_sat']} "
      f"of {E['death_excess']['n_blocks']} (1 = lowest)")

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
                       days_before_anchor=(anchor - date.fromisoformat(outd[-1]["report_date"])).days))
print("\n=== 3.7 CADENCE / PROVENANCE ===")
print(f"  mirror latest dates: {E['provenance']['github_latest']}")
print(f"  anchor sitrep N{E['provenance']['insp_fallback_report_number']} "
      f"({E['provenance']['insp_fallback_date']}); corrige re-issue: "
      f"{E['provenance']['anchor_pdf_is_corrige']}  pdf {E['provenance']['insp_fallback_pdf']}")
print(f"  parser conflicts {E['provenance']['n_parser_conflicts']} "
      f"(last {E['provenance']['last_parser_conflict']}); gap fallbacks "
      f"{E['provenance']['n_gap_fallbacks']} (last {E['provenance']['last_gap_fallback']})")
print(f"  outdated_INSP_reports.csv entries {E['provenance']['n_outdated_reports']}, "
      f"last report_date {E['provenance']['last_outdated']['report_date']} "
      f"({E['provenance']['last_outdated']['days_before_anchor']} days before anchor)")

# --- 3.7b NEW: classify the seven new parser conflicts -----------------------
PRIOR_CONFLICTS = 11          # count documented in the 2026-12-08 write-up
new_conf = [c for c in meta["github_parser_conflicts"]
            if date.fromisoformat(c["date"]) > date(2026, 11, 6)]
cls = []
for c in new_conf:
    d = date.fromisoformat(c["date"])
    rec = dict(date=c["date"], report_number=c.get("report_number"),
               preferred=c["preferred_source"], items=[])
    for diff in c["differences"]:
        col = diff["column"]
        gh = int(diff["github_value"])
        pv = int(diff["parser_value"])
        inc = day_inc(d, col)
        rec["items"].append(dict(column=col, github=gh, parser=pv, mirror_daily_inc=inc,
                                 parser_equals_daily_increment=(inc is not None and pv == inc),
                                 resolution=diff["resolution"]))
    rec["all_parser_values_are_daily_increments"] = all(
        it["parser_equals_daily_increment"] for it in rec["items"])
    cls.append(rec)
E["new_parser_conflicts"] = dict(
    prior_count=PRIOR_CONFLICTS, now=len(meta["github_parser_conflicts"]),
    n_new=len(new_conf), first_new=new_conf[0]["date"] if new_conf else None,
    rows=cls,
    all_explained_as_layout_change=all(x["all_parser_values_are_daily_increments"]
                                       for x in cls) if cls else None)
print("\n=== 3.7b THE SEVEN NEW PARSER CONFLICTS, RECONCILED ===")
print(f"  conflicts {PRIOR_CONFLICTS} -> {len(meta['github_parser_conflicts'])} "
      f"({len(new_conf)} new, first {new_conf[0]['date'] if new_conf else '-'}) "
      f"after four clean weeks")
for x in cls:
    s = "; ".join(f"{it['column'].replace('national_cumulative_','')} gh={it['github']} "
                  f"parser={it['parser']} mirror_daily_inc={it['mirror_daily_inc']} "
                  f"{'MATCH' if it['parser_equals_daily_increment'] else 'NO-MATCH'}"
                  for it in x["items"])
    print(f"  {x['date']} N{x['report_number']} [{x['preferred']}] {s}")
print(f"  every parser value equals the mirror's own daily increment: "
      f"{E['new_parser_conflicts']['all_explained_as_layout_change']}  -> a sitrep LAYOUT "
      f"change from N206 (the grid cell now carries the DAY's new count), not a data "
      f"disagreement; the mirror's cumulative values were retained throughout")

sundays = [(str(cwe - timedelta(days=7 * i)),
            val(cwe - timedelta(days=7 * i), CASE_COL) is not None) for i in range(11)]
saturdays = [(str(cwe - timedelta(days=7 * i + 1)),
              val(cwe - timedelta(days=7 * i + 1), CASE_COL) is not None) for i in range(11)]
E["cadence"] = dict(sundays=sundays, saturdays=saturdays,
                    consecutive_sundays_before_cohort=next(
                        (i - 1 for i, (_, o) in enumerate(sundays) if i >= 1 and not o),
                        len(sundays) - 1))
print("  Sundays ingested (most recent first):  " + " ".join(f"{d[-5:]}:{'Y' if o else 'N'}" for d, o in sundays))
print("  Saturdays ingested (most recent first):" + " ".join(f"{d[-5:]}:{'Y' if o else 'N'}" for d, o in saturdays))
print(f"  consecutive Sundays present BEFORE the cohort Sunday: "
      f"{E['cadence']['consecutive_sundays_before_cohort']}")
span6 = [cwe - timedelta(days=i) for i in range(1, 43)]
present = sum(1 for d in span6 if val(d, CASE_COL) is not None)
E["recent_daily_coverage"] = dict(days=len(span6), present=present,
                                  missing=[str(d) for d in span6 if val(d, CASE_COL) is None])
print(f"  daily coverage over the 42 days before the cohort Sunday: {present}/42, "
      f"missing {E['recent_daily_coverage']['missing'] or 'none'}")
# sitrep numbering continuity over the cohort week
nums = {c["date"]: c.get("report_number") for c in meta["github_parser_conflicts"]}
nums[meta["insp_fallback"]["date"]] = meta["insp_fallback"]["report_number"]
cohort_nums = [(str(cws + timedelta(days=i)), nums.get(str(cws + timedelta(days=i))))
               for i in range(7)]
E["sitrep_numbering_cohort_week"] = cohort_nums
print("  sitrep numbers observed inside the cohort week: "
      + " ".join(f"{d[-5:]}:N{n}" for d, n in cohort_nums if n))

# ---------------------------- 3.8 revision triangle vs the 2026-12-08 vintage --
VINTAGE = {   # cells documented in reasoning/2026-12-08_future-underreporting-full.md
              # and in reasoning/code/_late_evidence_2026-12-08.json
    "cum_cases": {"2026-11-29": 12366, "2026-11-30": 12426, "2026-12-01": 12484,
                  "2026-12-02": 12550, "2026-12-03": 12617, "2026-12-04": 12668,
                  "2026-12-05": 12758},
    "cum_deaths": {"2026-11-29": 6082, "2026-11-30": 6122, "2026-12-01": 6162,
                   "2026-12-02": 6209, "2026-12-03": 6258, "2026-12-04": 6289,
                   "2026-12-05": 6332},
    "cum_recovered": {"2026-11-30": 3451, "2026-12-01": 3474, "2026-12-02": 3512,
                      "2026-12-03": 3543, "2026-12-04": 3565, "2026-12-05": 3596},
    "iso": {"2026-11-30": 1197, "2026-12-01": 1244, "2026-12-02": 1194,
            "2026-12-03": 1117, "2026-12-04": 1074, "2026-12-05": 1019},
    "weekly_cases": {"2026-10-04": 487, "2026-10-11": 463, "2026-10-18": 486,
                     "2026-10-25": 508, "2026-11-01": 472, "2026-11-08": 458,
                     "2026-11-15": 442, "2026-11-22": 454, "2026-11-29": 480},
    "weekly_deaths": {"2026-10-04": 224, "2026-10-11": 233, "2026-10-18": 221,
                      "2026-10-25": 285, "2026-11-01": 239, "2026-11-08": 228,
                      "2026-11-15": 239, "2026-11-22": 239, "2026-11-29": 250},
    "mon_sat_cases": {"2026-11-15": 386, "2026-11-22": 389, "2026-11-29": 432,
                      "2026-12-06": 392},
    "mon_sat_deaths": {"2026-11-15": 214, "2026-11-22": 217, "2026-11-29": 224,
                       "2026-12-06": 250},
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
        elif key.startswith("mon_sat_"):
            col = CASE_COL if key.endswith("cases") else DEATH_COL
            s = d - timedelta(days=6)
            got = span(s - timedelta(days=1), s + timedelta(days=5), col)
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
print("\n=== 3.8 REVISION TRIANGLE vs the 2026-12-08 vintage ===")
print(f"  {checked} cells re-checked; restatements {len(rest)}: {rest or 'none'}")
print(f"  still absent: {E['revision_triangle']['still_absent']}; "
      f"back-filled: {E['revision_triangle']['backfilled'] or 'none'}")

# ------------------- 9. scoring the 2026-12-08 run against what has arrived ----
# from reasoning/code/_late_params_2026-12-08.json (counts block + its parameters)
PRIOR = dict(cases=dict(n_ever=434.4473487241328, M=1.05042264539888, observed=392,
                        completed=456.3533333333333),
             deaths=dict(n_ever=272.72687359342086, M=1.0556959894458022, observed=250,
                         completed=287.9166666666667))
PRIOR_R = 0.97
PRIOR_SUN = dict(cases=0.985, deaths=0.910)
PRIOR_SUN_LAST5 = dict(cases=0.968, deaths=0.772)
SUN_SHRUNK = PRIOR_SUN
score = {}
for m, col in (("cases", CASE_COL), ("deaths", DEATH_COL)):
    # (a) how the PREVIOUS cohort week (ending 2026-12-06) actually completed
    prev_ms = blockspan(1, 0, 5, col)
    prev_sun = day_inc(cwe - timedelta(days=7), col)
    prev_full = blockspan(1, 0, 6, col)
    # (b) the cohort week now, and the flow the prior run implied for it
    ms_now = blockspan(0, 0, 5, col)
    completed_now = ms_now + SUN_SHRUNK[m] * ms_now / 6.0
    exp_flow_flat = PRIOR[m]["n_ever"] * PRIOR[m]["M"]
    exp_flow_r = PRIOR[m]["n_ever"] * PRIOR_R * PRIOR[m]["M"]
    score[m] = dict(
        prior_completed_prev_week=round(PRIOR[m]["completed"], 1),
        realised_prev_week_full=prev_full,
        completion_err_pct=round(100 * (PRIOR[m]["completed"] / prev_full - 1), 1),
        prior_sun_factor=SUN_SHRUNK[m],
        prior_sun_predicted=round(SUN_SHRUNK[m] * prev_ms / 6.0, 1),
        prior_sun_last5_predicted=round(PRIOR_SUN_LAST5[m] * prev_ms / 6.0, 1),
        realised_sun=prev_sun,
        realised_sun_factor=round(prev_sun / (prev_ms / 6.0), 3),
        sun_err_pct=round(100 * (SUN_SHRUNK[m] * prev_ms / 6.0 / prev_sun - 1), 1),
        sun_last5_err_pct=round(100 * (PRIOR_SUN_LAST5[m] * prev_ms / 6.0 / prev_sun - 1), 1),
        prior_n_ever=round(PRIOR[m]["n_ever"], 1), prior_M=round(PRIOR[m]["M"], 4),
        expected_cohort_week_flow_flat=round(exp_flow_flat, 1),
        expected_cohort_week_flow_at_r=round(exp_flow_r, 1),
        realised_mon_sat=ms_now,
        realised_week_completed_at_carried_sun_factor=round(completed_now, 1),
        err_flat_pct=round(100 * (exp_flow_flat / completed_now - 1), 1),
        err_at_r_pct=round(100 * (exp_flow_r / completed_now - 1), 1))
E["scoring_prior"] = score
print("\n=== 9. SCORING THE 2026-12-08 RUN ===")
for m, v in score.items():
    print(f"  {m:6s} (a) it completed its 6/7 cohort week to "
          f"{v['prior_completed_prev_week']:.1f}; the week ending 2026-12-06 is now "
          f"COMPLETE at {v['realised_prev_week_full']} -> completion error "
          f"{v['completion_err_pct']:+.1f}%")
    print(f"         (b) its Sunday factor {v['prior_sun_factor']} predicted "
          f"{v['prior_sun_predicted']:.1f} for 2026-12-06; realised {v['realised_sun']} "
          f"(factor {v['realised_sun_factor']:.3f}) -> {v['sun_err_pct']:+.1f}%  "
          f"[its last-5 alternative {PRIOR_SUN_LAST5[m]} would have been "
          f"{v['sun_last5_err_pct']:+.1f}%]")
    print(f"         (c) its implied cohort N {v['prior_n_ever']:.0f} x M {v['prior_M']:.3f} "
          f"x r {PRIOR_R} => expected THIS week's report-date flow "
          f"{v['expected_cohort_week_flow_at_r']:.1f}; realised Mon-Sat "
          f"{v['realised_mon_sat']} -> completed {v['realised_week_completed_at_carried_sun_factor']:.1f}"
          f"  => error {v['err_at_r_pct']:+.1f}% (flat {v['err_flat_pct']:+.1f}%)")

E["file_md5"] = dict(daily=hashlib.md5(DAILY.read_bytes()).hexdigest(),
                     metadata=hashlib.md5(META.read_bytes()).hexdigest())
OUT.write_text(json.dumps(E, indent=1, default=str))
print(f"\nwrote {OUT.relative_to(ROOT)}")
