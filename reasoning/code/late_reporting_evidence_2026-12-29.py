#!/usr/bin/env python3
"""
=====================================================================
late_reporting_evidence_2026-12-29.py
=====================================================================
MEASUREMENT ONLY.  This script sets no forecast parameter and produces no
published number.  It reads the repository and writes every quantity that
section 3 of reasoning/2026-12-29_future-underreporting-full.md tabulates to

    reasoning/code/_late_evidence_2026-12-29.json

so that the nowcast script (late_reporting_nowcast_2026-12-29.py) and the
self-check (late_reporting_selfcheck_2026-12-29.py) read the SAME measured
numbers, and so that a reader can re-derive every table in the write-up.

Current-outbreak figures come ONLY from
    data/processed/DRC_numerical_data_daily.csv
    data/processed/DRC_numerical_data_daily_metadata.json
    data/processed/outdated_INSP_reports.csv
and from prior in-repo forecast / reasoning files.

What is NEW in this run's evidence, relative to 2026-12-22:
  * the cohort week (Mon 2026-12-21 - Sun 2026-12-27) is the CHRISTMAS week,
    so the series finally contains a direct, in-repo test of a major holiday
    on this reporting feed (holiday_check_xmas);
  * the cohort week is 7/7 covered: 5 days by cumulative differencing
    (Mon-Fri, anchor Fri 2026-12-25) and BOTH weekend days by the second
    route (sitreps N226 / N227 in the metadata fallback blocks);
  * the horizon-0 closing report (N227 dated Sun 2026-12-27) is OBSERVED
    rather than bet on, for the first time in this series;
  * the previous cohort week (2026-12-14 - 2026-12-20) is now complete in
    the CSV, so the 2026-12-22 run's completion, its second-route Saturday
    and its Sunday factor can all be scored exactly (prior_score).
=====================================================================
"""
from __future__ import annotations

import csv
import hashlib
import json
import statistics
from datetime import date, timedelta
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"
META = ROOT / "data/processed/DRC_numerical_data_daily_metadata.json"
OUTDATED = ROOT / "data/processed/outdated_INSP_reports.csv"
OUT_JSON = ROOT / "reasoning/code/_late_evidence_2026-12-29.json"

FORECAST_DATE = date(2026, 12, 29)          # pipeline runtime contract
INFO_CUTOFF = "2026-12-29T01:14Z"           # shared issue time

CASES = "national_cumulative_confirmed_cases"
DEATHS = "national_cumulative_confirmed_deaths"
RECOV = "national_cumulative_recovered_cases"
POOL = "national_suspected_cases_in_isolation"
UNDERINV = "national_suspected_cases_under_investigation"

DOW = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


# ---------------------------------------------------------------- loading ---
def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def load_rows():
    rows = {}
    for r in csv.DictReader(DAILY.open()):
        d = date.fromisoformat(r["date"])
        rows[d] = {k: (int(v) if v not in ("", None) else None)
                   for k, v in r.items() if k not in ("nom", "date")}
    return dict(sorted(rows.items()))


def val(rows, d, col):
    return rows.get(d, {}).get(col)


def cum_on_or_before(rows, d, col):
    """latest (date, value) on or before d with a non-null value in col"""
    best = None
    for k in rows:
        if k <= d and rows[k].get(col) is not None:
            best = (k, rows[k][col])
    return best


def week_total(rows, wk_end, col):
    """difference of cumulative values at the week boundaries (never a sum of
    daily increments, so interior gaps cost resolution, never mass)"""
    a = cum_on_or_before(rows, wk_end - timedelta(days=7), col)
    b = cum_on_or_before(rows, wk_end, col)
    if a is None or b is None:
        return None
    if a[0] != wk_end - timedelta(days=7) or b[0] != wk_end:
        return None
    return b[1] - a[1]


def daily_increments(rows, col):
    """single-day increments only (previous day present and non-null)"""
    out = {}
    for d in rows:
        p = d - timedelta(days=1)
        if rows[d].get(col) is not None and val(rows, p, col) is not None:
            out[d] = rows[d][col] - rows[p][col]
    return out


# ---------------------------------------------------------------- frame -----
def frame(rows):
    cwe = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
    assert cwe.weekday() == 6 and cwe <= FORECAST_DATE
    cws = cwe - timedelta(days=6)
    cand = [d for d in rows if d <= FORECAST_DATE
            and (rows[d].get(CASES) is not None or rows[d].get(DEATHS) is not None)]
    anchor_date = max(cand)
    return dict(
        forecast_date=str(FORECAST_DATE), info_cutoff=INFO_CUTOFF,
        current_week_ending=str(cwe), cohort_start=str(cws),
        anchor_date=str(anchor_date),
        anchor_dow=DOW[anchor_date.weekday()],
        anchor_cases=val(rows, anchor_date, CASES),
        anchor_deaths=val(rows, anchor_date, DEATHS),
        feed_staleness_days=(FORECAST_DATE - anchor_date).days,
        n_flow_obs_csv=max(0, min((anchor_date - cws).days + 1, 7)),
        horizons={f"+{k}": str(cwe + timedelta(days=7 * k)) for k in range(1, 5)},
        n_rows=len(rows), first_row=str(min(rows)), last_row=str(max(rows)),
    )


# ------------------------------------------------- 3.1 weekly totals --------
def weekly_table(rows, cwe, n=12):
    out = []
    for i in range(n, 0, -1):
        we = cwe - timedelta(days=7 * i)
        c, d = week_total(rows, we, CASES), week_total(rows, we, DEATHS)
        pool = [val(rows, we - timedelta(days=j), POOL) for j in range(7)]
        pool = [p for p in pool if p is not None]
        out.append(dict(week_ending=str(we), cases=c, deaths=d,
                        dc=round(d / c, 3) if c and d else None,
                        mean_pool=round(statistics.mean(pool), 1) if pool else None,
                        gauge=round(statistics.mean(pool) / c, 3) if pool and c else None))
    return out


def block(rows, wk_end, ndays, col):
    """Mon..Mon+ndays-1 flow inside the week ending wk_end, by differencing"""
    start = wk_end - timedelta(days=6)
    a = cum_on_or_before(rows, start - timedelta(days=1), col)
    b = cum_on_or_before(rows, start + timedelta(days=ndays - 1), col)
    if a is None or b is None:
        return None
    if a[0] != start - timedelta(days=1) or b[0] != start + timedelta(days=ndays - 1):
        return None
    return b[1] - a[1]


# ------------------------------------------- 3.2 dual-route reconciliation --
def second_route(meta):
    """every day for which the metadata records a parsed INSP value.

    Since sitrep N206 the grid cell the PDF parser reads carries the DAY'S NEW
    count rather than the cumulative total, so these are daily increments.
    """
    out = {}
    for blk in meta.get("insp_gap_fallbacks", []) + [meta.get("insp_fallback", {})]:
        if not blk or "date" not in blk:
            continue
        v = blk.get("values", {})
        if CASES in v and DEATHS in v:
            out[date.fromisoformat(blk["date"])] = dict(
                cases=int(v[CASES]), deaths=int(v[DEATHS]),
                pool=int(v[POOL]) if POOL in v else None,
                recovered=int(v[RECOV]) if RECOV in v else None,
                report=blk.get("report_number"), pdf=blk.get("pdf_url"),
                post=blk.get("post_url"),
                missing_columns=blk.get("missing_columns", []),
                source="insp_fallback_block")
    for blk in meta.get("github_parser_conflicts", []):
        d = date.fromisoformat(blk["date"])
        diffs = {x["column"]: x for x in blk["differences"]}
        if CASES in diffs and DEATHS in diffs:
            out.setdefault(d, dict(
                cases=int(diffs[CASES]["parser_value"]),
                deaths=int(diffs[DEATHS]["parser_value"]),
                pool=None, recovered=None,
                report=blk.get("report_number"), pdf=blk.get("pdf_url"),
                post=blk.get("post_url"), missing_columns=[],
                source="github_parser_conflict"))
    return dict(sorted(out.items()))


# Since sitrep N206 (2026-12-06) the grid cell the PDF parser reads carries the
# DAY'S NEW count instead of the cumulative total.  Only days at or after that
# layout change can be reconciled against the mirror's daily increment; earlier
# fallback blocks carry cumulative totals and are a different quantity.
LAYOUT_CHANGE = date(2026, 12, 6)


def reconcile(rows, sr):
    inc_c, inc_d = daily_increments(rows, CASES), daily_increments(rows, DEATHS)
    recs, match, resid_c, resid_d, tot_c, tot_d = [], 0, 0, 0, 0, 0
    for d, v in sr.items():
        if d < LAYOUT_CHANGE:
            continue
        assert v["cases"] < 1000 and v["deaths"] < 1000, \
            f"{d}: parser value looks cumulative, not a daily increment"
        mc, md_ = inc_c.get(d), inc_d.get(d)
        if mc is None or md_ is None:
            continue
        ok = (mc == v["cases"] and md_ == v["deaths"])
        match += ok
        resid_c += mc - v["cases"]
        resid_d += md_ - v["deaths"]
        tot_c += v["cases"]
        tot_d += v["deaths"]
        recs.append(dict(date=str(d), dow=DOW[d.weekday()], sitrep=v["report"],
                         parser_cases=v["cases"], parser_deaths=v["deaths"],
                         mirror_cases=mc, mirror_deaths=md_, match=ok))
    return dict(rows=recs, n=len(recs), n_match=match,
                residual_cases=resid_c, residual_deaths=resid_d,
                parser_sum_cases=tot_c, parser_sum_deaths=tot_d,
                residual_pct_cases=round(100 * resid_c / tot_c, 3) if tot_c else None,
                residual_pct_deaths=round(100 * resid_d / tot_d, 3) if tot_d else None)


# ------------------------------------------------- 3.3 day-of-week factors --
def dow_factors(rows, weeks):
    """factor = daily increment / that week's mean daily flow, over COMPLETE
    weeks that are fully observed in the CSV"""
    acc = {m: {i: [] for i in range(7)} for m in ("cases", "deaths")}
    for we in weeks:
        for metric, col in (("cases", CASES), ("deaths", DEATHS)):
            tot = week_total(rows, we, col)
            if tot is None or tot <= 0:
                continue
            mean = tot / 7.0
            inc = daily_increments(rows, col)
            for j in range(7):
                d = we - timedelta(days=6 - j)
                if d in inc:
                    acc[metric][j].append(inc[d] / mean)
    return {m: {DOW[i]: round(statistics.median(v), 3) for i, v in acc[m].items() if v}
            for m in acc}, \
           {m: {DOW[i]: [round(x, 3) for x in v] for i, v in acc[m].items() if v}
            for m in acc}


# ------------------------------------------------ 3.5 lumpy-dump detector ---
def dump_detector(rows, cwe, nweeks, ratio_thr=2.0, excess_thr=30):
    flags, tot, mx = [], 0, None
    for metric, col in (("cases", CASES), ("deaths", DEATHS)):
        inc = daily_increments(rows, col)
        lo = cwe - timedelta(days=7 * nweeks - 1)
        window = {d: v for d, v in inc.items() if lo <= d <= cwe}
        s = sum(window.values())
        for d, v in sorted(window.items()):
            trail = [inc[d - timedelta(days=j)] for j in range(1, 8)
                     if d - timedelta(days=j) in inc]
            if len(trail) < 4:
                continue
            med = statistics.median(trail)
            if med > 0 and v / med >= ratio_thr and v - med >= excess_thr:
                flags.append(dict(metric=metric, date=str(d), value=v,
                                  trailing_median=med, ratio=round(v / med, 3),
                                  excess=round(v - med, 1)))
        tot += s
        mx = mx
    return flags, tot


def dump_detail(rows, cwe, nweeks):
    out = {}
    for metric, col in (("cases", CASES), ("deaths", DEATHS)):
        inc = daily_increments(rows, col)
        lo = cwe - timedelta(days=7 * nweeks - 1)
        window = {d: v for d, v in inc.items() if lo <= d <= cwe}
        flagged = 0
        for d, v in window.items():
            trail = [inc[d - timedelta(days=j)] for j in range(1, 8)
                     if d - timedelta(days=j) in inc]
            if len(trail) < 4:
                continue
            med = statistics.median(trail)
            if med > 0 and v / med >= 2.0 and v - med >= 30:
                flagged += v - med
        out[metric] = dict(window_weeks=nweeks, window_total=sum(window.values()),
                           flagged_excess=flagged,
                           pct=round(100 * flagged / sum(window.values()), 3)
                           if window else None)
    return out


# ------------------------------------- 3.6 Little's-law congestion gauge ----
def little(rows, cohort_end, baseline_end, ndays, sr=None):
    """multiplier = (pool_now/pool_then) / (flow_now/flow_then).

    > 1 means more suspects are waiting per confirmation than in the baseline
    week, i.e. a SLOWER pipeline.  Pool days whose value is flagged anomalous
    by the caller are dropped before averaging.
    """
    def pool_mean(we, n):
        start = we - timedelta(days=6)
        vals = [val(rows, start + timedelta(days=j), POOL) for j in range(n)]
        vals = [v for v in vals if v is not None]
        return statistics.mean(vals) if vals else None

    def flow(we, n):
        c = block(rows, we, n, CASES)
        if c is None and sr is not None:
            # complete the block with second-route days where the CSV stops
            start = we - timedelta(days=6)
            a = cum_on_or_before(rows, start - timedelta(days=1), CASES)
            b = cum_on_or_before(rows, min(we, max(rows)), CASES)
            if a and b and a[0] == start - timedelta(days=1):
                c = b[1] - a[1]
                d = b[0]
                while d < start + timedelta(days=n - 1):
                    d += timedelta(days=1)
                    if d in sr:
                        c += sr[d]["cases"]
                    else:
                        return None
        return c

    p0, p1 = pool_mean(baseline_end, ndays), pool_mean(cohort_end, ndays)
    f0, f1 = flow(baseline_end, ndays), flow(cohort_end, ndays)
    if None in (p0, p1, f0, f1) or f0 == 0 or p0 == 0:
        return None
    return dict(ndays=ndays, baseline=str(baseline_end),
                pool_then=round(p0, 1), pool_now=round(p1, 1),
                flow_then=f0, flow_now=f1,
                multiplier=round((p1 / p0) / (f1 / f0), 3))


# ----------------------------------------------------- 3.11 holiday check ---
def holiday_day_test(rows, sr, d, dowf, week_end):
    """observed day vs its day-of-week expectation inside its OWN week.

    The week mean is taken from the full (dual-route) week total, so a holiday
    day is compared with the week it sits in rather than with a trend.
    """
    out = {}
    for metric, col in (("cases", CASES), ("deaths", DEATHS)):
        inc = daily_increments(rows, col)
        obs = inc.get(d)
        route = "csv"
        if obs is None and d in sr:
            obs = sr[d][metric]
            route = f"second_route_N{sr[d]['report']}"
        tot = full_week_total(rows, sr, week_end, col)
        if obs is None or tot is None:
            continue
        f = dowf[metric][DOW[d.weekday()]]
        exp = tot / 7.0 * f
        out[metric] = dict(observed=obs, route=route, dow=DOW[d.weekday()],
                           dow_factor=f, week_total=tot,
                           expected=round(exp, 1),
                           pct_dev=round(100 * (obs - exp) / exp, 1))
    return out


def full_week_total(rows, sr, we, col):
    """week total by cumulative differencing, completed with second-route days
    where the CSV's confirmed columns stop short."""
    start = we - timedelta(days=6)
    a = cum_on_or_before(rows, start - timedelta(days=1), col)
    if a is None or a[0] != start - timedelta(days=1):
        return None
    b = cum_on_or_before(rows, we, col)
    if b is None:
        return None
    tot = b[1] - a[1]
    metric = "cases" if col == CASES else "deaths"
    d = b[0]
    while d < we:
        d += timedelta(days=1)
        if d in sr:
            tot += sr[d][metric]
        else:
            return None
    return tot


def legacy_holiday_check(rows):
    """the two DRC public holidays inside the series, as in every earlier run"""
    out = []
    for name, d in (("Independence Day", date(2026, 6, 30)),
                    ("Parents' Day", date(2026, 8, 1)),
                    ("Christmas Day", date(2026, 12, 25))):
        row = dict(holiday=name, date=str(d), dow=DOW[d.weekday()])
        for metric, col in (("cases", CASES), ("deaths", DEATHS)):
            inc = daily_increments(rows, col)
            if d not in inc:
                continue
            nb = [inc[d + timedelta(days=j)] for j in (-2, -1, 1, 2)
                  if d + timedelta(days=j) in inc]
            if not nb:
                continue
            m = statistics.mean(nb)
            row[metric] = dict(value=inc[d], neighbours=nb,
                               neighbour_mean=round(m, 1),
                               pct_dev=round(100 * (inc[d] - m) / m, 1))
        out.append(row)
    return out


# -------------------------------------------------- 3.9 revision triangle ---
def revision_triangle(rows, prior_vintage_cells):
    """re-check every cell the PREVIOUS write-up documented against today's file"""
    checked, restated = 0, []
    for d_str, cols in prior_vintage_cells.items():
        d = date.fromisoformat(d_str)
        for col, was in cols.items():
            checked += 1
            now = val(rows, d, col)
            if now != was:
                restated.append(dict(date=d_str, column=col, was=was, now=now))
    return dict(cells_checked=checked, restatements=restated,
                clean=len(restated) == 0)


# ------------------------------------------------------------ prior score ---
def score_prior(rows, sr):
    """score the 2026-12-22 run against what the series now shows."""
    prev_cwe = date(2026, 12, 20)
    c = week_total(rows, prev_cwe, CASES)
    d = week_total(rows, prev_cwe, DEATHS)
    inc_c, inc_d = daily_increments(rows, CASES), daily_increments(rows, DEATHS)
    sun = prev_cwe
    sat = prev_cwe - timedelta(days=1)
    return dict(
        prior_cohort_week=str(prev_cwe),
        realised_week=dict(cases=c, deaths=d, dc=round(d / c, 3)),
        prior_completed=dict(cases=420.8, deaths=239.6),
        completion_error_pct=dict(
            cases=round(100 * (420.8 - c) / c, 2),
            deaths=round(100 * (239.6 - d) / d, 2)),
        # the 2026-12-22 run read Saturday 2026-12-19 off the SECOND ROUTE at
        # 71 / 43; the mirror has since published it
        second_route_saturday=dict(
            date=str(sat), predicted=dict(cases=71, deaths=43),
            realised=dict(cases=inc_c.get(sat), deaths=inc_d.get(sat)),
            exact=(inc_c.get(sat) == 71 and inc_d.get(sat) == 43)),
        sunday_factor=dict(
            date=str(sun),
            realised_increment=dict(cases=inc_c.get(sun), deaths=inc_d.get(sun)),
            realised_factor=dict(
                cases=round(inc_c[sun] / (c / 7.0), 3) if c and sun in inc_c else None,
                deaths=round(inc_d[sun] / (d / 7.0), 3) if d and sun in inc_d else None),
            prior_published_factor=dict(cases=1.033, deaths=0.912)),
        # the horizon-0 availability bet of the 2026-12-22 run: P(cut = day 6),
        # i.e. P(a sitrep dated Sun 2026-12-20 exists)
        horizon0_bet=dict(bet=0.98, sunday_report_exists=(sun in sr),
                          sitrep=sr.get(sun, {}).get("report")),
    )


# ------------------------------------------------------------------- main ---
def main():
    rows = load_rows()
    meta = json.loads(META.read_text())
    sr = second_route(meta)
    F = frame(rows)
    cwe = date.fromisoformat(F["current_week_ending"])
    cws = date.fromisoformat(F["cohort_start"])
    anchor = date.fromisoformat(F["anchor_date"])

    # ---- complete weeks available for day-of-week estimation ---------------
    complete_weeks = []
    we = cwe - timedelta(days=7)
    while len(complete_weeks) < 10:
        if week_total(rows, we, CASES) is not None and \
           all((we - timedelta(days=j)) in daily_increments(rows, CASES) for j in range(7)):
            complete_weeks.append(we)
        we -= timedelta(days=7)
        if we < date(2026, 9, 1):
            break
    complete_weeks = sorted(complete_weeks)
    dowf, dowraw = dow_factors(rows, complete_weeks)
    dowf_excl, _ = dow_factors(rows, [w for w in complete_weeks
                                      if w != date(2026, 11, 22)])

    # ---- cohort week, both routes ------------------------------------------
    cohort_days = []
    for j in range(7):
        d = cws + timedelta(days=j)
        rec = dict(date=str(d), dow=DOW[d.weekday()])
        for metric, col in (("cases", CASES), ("deaths", DEATHS)):
            inc = daily_increments(rows, col)
            if d in inc:
                rec[metric], rec[metric + "_route"] = inc[d], "csv"
            elif d in sr:
                rec[metric] = sr[d][metric]
                rec[metric + "_route"] = f"second_route_N{sr[d]['report']}"
            else:
                rec[metric], rec[metric + "_route"] = None, None
        rec["pool"] = val(rows, d, POOL)
        rec["recovered"] = val(rows, d, RECOV)
        rec["sitrep"] = sr.get(d, {}).get("report")
        cohort_days.append(rec)

    cohort_full = {m: full_week_total(rows, sr, cwe, c)
                   for m, c in (("cases", CASES), ("deaths", DEATHS))}
    cohort_monfri = dict(cases=block(rows, cwe, 5, CASES),
                         deaths=block(rows, cwe, 5, DEATHS))

    # ---- like-for-like blocks ----------------------------------------------
    lfl = []
    for we in [cwe - timedelta(days=7 * i) for i in range(5, -1, -1)]:
        lfl.append(dict(week_ending=str(we),
                        monfri_cases=block(rows, we, 5, CASES),
                        monfri_deaths=block(rows, we, 5, DEATHS),
                        full_cases=full_week_total(rows, sr, we, CASES),
                        full_deaths=full_week_total(rows, sr, we, DEATHS)))

    # ---- dispersion & trailing edge ----------------------------------------
    disp = []
    for we in [cwe - timedelta(days=7 * i) for i in range(5, -1, -1)]:
        row = dict(week_ending=str(we))
        for metric, col in (("cases", CASES), ("deaths", DEATHS)):
            inc = daily_increments(rows, col)
            v = [inc.get(we - timedelta(days=6 - j)) for j in range(5)]
            if all(x is not None for x in v):
                row[metric] = v
                row[metric + "_cv"] = round(statistics.pstdev(v) / statistics.mean(v), 3)
        disp.append(row)

    trailing = {}
    for metric, col in (("cases", CASES), ("deaths", DEATHS)):
        inc = daily_increments(rows, col)
        mf = cohort_monfri[metric]
        wk_mean = mf / 5.0 * (5.0 / 7.0) if mf else None   # per-day from Mon-Fri
        wk_mean = mf / sum(dowf[metric][DOW[j]] for j in range(5)) if mf else None
        ent = {}
        for j, lbl in ((4, "Fri"), (5, "Sat"), (6, "Sun")):
            d = cws + timedelta(days=j)
            obs = inc.get(d) if d in inc else (sr[d][metric] if d in sr else None)
            if obs is None or wk_mean is None:
                continue
            exp = wk_mean * dowf[metric][DOW[d.weekday()]]
            ent[lbl] = dict(date=str(d), observed=obs, expected=round(exp, 1),
                            pct_dev=round(100 * (obs - exp) / exp, 1),
                            route="csv" if d in inc else "second_route")
        trailing[metric] = dict(implied_day_mean_from_monfri=round(wk_mean, 2)
                                if wk_mean else None, **ent)

    # ---- congestion gauge ---------------------------------------------------
    # the 2026-12-26 pool value (229) is an order-of-magnitude outlier against a
    # 42-day range of ~650-2200 and sits in a sitrep whose indicator set is
    # SHORT (no recovered column).  It is recorded and excluded from the gauge.
    pool_cohort = [(str(cws + timedelta(days=j)),
                    val(rows, cws + timedelta(days=j), POOL)) for j in range(7)]
    pool_vals_42 = [val(rows, cwe - timedelta(days=j), POOL) for j in range(42)]
    pool_vals_42 = [p for p in pool_vals_42 if p is not None]
    gauges = {}
    for bl in (date(2026, 11, 15), date(2026, 12, 20), date(2026, 12, 13),
               date(2026, 12, 6), date(2026, 11, 29), date(2026, 11, 22),
               date(2026, 11, 8), date(2026, 11, 1), date(2026, 10, 25),
               date(2026, 10, 18), date(2026, 10, 11), date(2026, 10, 4)):
        g5 = little(rows, cwe, bl, 5)
        gauges[str(bl)] = dict(monfri=g5["multiplier"] if g5 else None)

    little_readings = []
    g = little(rows, cwe, date(2026, 11, 15), 5)
    if g:
        little_readings.append(("Mon-Fri vs pre-episode 2026-11-15", g))
    # Tue-Fri (drops the Monday, which carries any weekend catch-up)
    def tue_fri(we):
        start = we - timedelta(days=5)
        a = cum_on_or_before(rows, start - timedelta(days=1), CASES)
        b = cum_on_or_before(rows, start + timedelta(days=3), CASES)
        if not a or not b or a[0] != start - timedelta(days=1) \
           or b[0] != start + timedelta(days=3):
            return None, None
        vals = [val(rows, start + timedelta(days=j), POOL) for j in range(4)]
        vals = [v for v in vals if v is not None]
        return b[1] - a[1], statistics.mean(vals) if vals else None
    f1, p1 = tue_fri(cwe)
    f0, p0 = tue_fri(date(2026, 11, 15))
    g_tf = None
    if None not in (f1, p1, f0, p0):
        g_tf = dict(ndays=4, baseline="2026-11-15", pool_then=round(p0, 1),
                    pool_now=round(p1, 1), flow_then=f0, flow_now=f1,
                    multiplier=round((p1 / p0) / (f1 / f0), 3))
        little_readings.append(("Tue-Fri vs pre-episode 2026-11-15", g_tf))
    # full week, second route for the cohort's weekend, pool excluding 12-26
    def full_gauge(we_now, we_then):
        c1 = full_week_total(rows, sr, we_now, CASES)
        c0 = full_week_total(rows, sr, we_then, CASES)
        pv1 = [val(rows, we_now - timedelta(days=j), POOL) for j in range(7)]
        pv1 = [v for v in pv1 if v is not None and v > 400]     # drop 12-26 = 229
        pv0 = [val(rows, we_then - timedelta(days=j), POOL) for j in range(7)]
        pv0 = [v for v in pv0 if v is not None]
        if None in (c0, c1) or not pv0 or not pv1:
            return None
        p1_, p0_ = statistics.mean(pv1), statistics.mean(pv0)
        return dict(ndays=7, baseline=str(we_then), pool_then=round(p0_, 1),
                    pool_now=round(p1_, 1), flow_then=c0, flow_now=c1,
                    pool_days_used_now=len(pv1),
                    multiplier=round((p1_ / p0_) / (c1 / c0), 3))
    g_full = full_gauge(cwe, date(2026, 11, 15))
    if g_full:
        little_readings.append(("Mon-Sun (2nd route) vs pre-episode 2026-11-15", g_full))

    clean_baselines = [gauges[str(b)]["monfri"] for b in
                       (date(2026, 10, 4), date(2026, 10, 11), date(2026, 10, 18),
                        date(2026, 10, 25), date(2026, 11, 1), date(2026, 11, 8))
                       if gauges[str(b)]["monfri"] is not None]

    # ---- death-attribution signals -----------------------------------------
    dc_rows = []
    for we in [cwe - timedelta(days=7 * i) for i in range(5, -1, -1)]:
        fc = full_week_total(rows, sr, we, CASES)
        fd = full_week_total(rows, sr, we, DEATHS)
        mc, md_ = block(rows, we, 5, CASES), block(rows, we, 5, DEATHS)
        rec_a = cum_on_or_before(rows, we - timedelta(days=7), RECOV)
        rec_b = cum_on_or_before(rows, we - timedelta(days=2), RECOV)
        dc_rows.append(dict(
            week_ending=str(we), full_cases=fc, full_deaths=fd,
            full_dc=round(fd / fc, 3) if fc and fd else None,
            monfri_cases=mc, monfri_deaths=md_,
            monfri_dc=round(md_ / mc, 3) if mc and md_ else None,
            recov_monfri_per_day=round((rec_b[1] - rec_a[1]) / 5.0, 1)
            if rec_a and rec_b and rec_a[0] == we - timedelta(days=7) else None))

    cfr_rows = []
    for d in [anchor - timedelta(days=7 * i) for i in range(5, -1, -1)]:
        c, de = val(rows, d, CASES), val(rows, d, DEATHS)
        rv = val(rows, d, RECOV)
        if None in (c, de, rv):
            continue
        cfr_rows.append(dict(date=str(d), cum_cfr=round(de / c, 4),
                             resolved_cfr=round(de / (de + rv), 4),
                             unresolved_share=round((c - de - rv) / c, 4)))
    for i in range(1, len(cfr_rows)):
        cfr_rows[i]["cfr_drift_per_day"] = round(
            (cfr_rows[i]["cum_cfr"] - cfr_rows[i - 1]["cum_cfr"]) / 7.0, 6)

    # the d:c anomaly of the cohort week, measured two equivalent ways
    prev4 = [r for r in dc_rows if r["week_ending"] != str(cwe)][-4:]
    dc_base = statistics.mean([r["full_dc"] for r in prev4])
    oc, od = cohort_full["cases"], cohort_full["deaths"]
    dc_anomaly = dict(
        base_dc_prev4=round(dc_base, 4),
        base_weeks=[r["week_ending"] for r in prev4],
        observed_cases=oc, observed_deaths=od,
        observed_dc=round(od / oc, 4),
        implied_deaths=round(dc_base * oc, 1),
        death_excess=round(od - dc_base * oc, 1),
        death_excess_share=round((od - dc_base * oc) / od, 4),
        implied_cases=round(od / dc_base, 1),
        case_deficit=round(oc - od / dc_base, 1),
        case_deficit_share=round((oc - od / dc_base) / (od / dc_base), 4))

    # ---- r views ------------------------------------------------------------
    cur = cohort_full
    prev = {m: full_week_total(rows, sr, cwe - timedelta(days=7), c)
            for m, c in (("cases", CASES), ("deaths", DEATHS))}
    prev2 = {m: full_week_total(rows, sr, cwe - timedelta(days=14), c)
             for m, c in (("cases", CASES), ("deaths", DEATHS))}
    prev4_full = {m: [full_week_total(rows, sr, cwe - timedelta(days=7 * i), c)
                      for i in range(1, 5)]
                  for m, c in (("cases", CASES), ("deaths", DEATHS))}
    prev8_full = {m: [full_week_total(rows, sr, cwe - timedelta(days=7 * i), c)
                      for i in range(5, 9)]
                  for m, c in (("cases", CASES), ("deaths", DEATHS))}
    r_views = {}
    for m in ("cases", "deaths"):
        v = {}
        v["full_week_on_previous"] = round(cur[m] / prev[m], 3)
        v["monfri_like_for_like"] = round(
            cohort_monfri[m] / block(rows, cwe - timedelta(days=7), 5,
                                     CASES if m == "cases" else DEATHS), 3)
        v["two_weeks_full"] = round((cur[m] / prev2[m]) ** 0.5, 3)
        v["vs_prev4_mean"] = round(cur[m] / statistics.mean(prev4_full[m]), 3)
        v["prev4_on_prev4_per_week"] = round(
            (statistics.mean(prev4_full[m]) / statistics.mean(prev8_full[m])) ** 0.25, 3)
        v["mean_of_five"] = round(statistics.mean(list(v.values())), 3)
        r_views[m] = v

    # ---- holiday evidence ---------------------------------------------------
    xmas = {}
    for d in (date(2026, 12, 24), date(2026, 12, 25), date(2026, 12, 26),
              date(2026, 12, 27)):
        xmas[str(d)] = holiday_day_test(rows, sr, d, dowf, cwe)

    # ---- cadence / provenance ----------------------------------------------
    sitreps = {str(d): v["report"] for d, v in sr.items()
               if cws - timedelta(days=14) <= d <= cwe}
    outdated = list(csv.DictReader(OUTDATED.open()))
    row_cov = sum(1 for j in range(42) if (cwe - timedelta(days=j)) in rows)
    conf_cov = sum(1 for j in range(42)
                   if val(rows, cwe - timedelta(days=j), CASES) is not None)

    # ---- data quality -------------------------------------------------------
    mono = []
    for col in (CASES, DEATHS, RECOV):
        prevv, prevd = None, None
        for d in rows:
            v = rows[d].get(col)
            if v is None:
                continue
            if prevv is not None and v < prevv:
                mono.append(dict(column=col, date=str(d), value=v,
                                 previous=prevv, previous_date=str(prevd)))
            prevv, prevd = v, d

    # ---- revision triangle vs the 2026-12-22 vintage ------------------------
    # every cumulative cell the 2026-12-22 write-up printed for the days it could
    # see, plus the weekly totals it tabulated
    prior_cells = {
        "2026-12-13": {CASES: 13278, DEATHS: 6635, RECOV: 3729, POOL: 1102},
        "2026-12-14": {CASES: 13346, DEATHS: 6678, RECOV: 3760, POOL: 1104},
        "2026-12-15": {CASES: 13392, DEATHS: 6710, RECOV: 3782, POOL: 1135},
        "2026-12-16": {CASES: 13445, DEATHS: 6741, RECOV: 3790, POOL: 1135},
        "2026-12-17": {CASES: 13493, DEATHS: 6767, RECOV: 3805, POOL: 1143},
        "2026-12-18": {CASES: 13566, DEATHS: 6800, RECOV: 3815, POOL: 1036},
        "2026-12-06": {CASES: 12840, DEATHS: 6384, RECOV: 3612, POOL: 970},
        "2026-11-29": {CASES: 12366, DEATHS: 6082, RECOV: 3421, POOL: 1194},
        "2026-11-22": {CASES: 11886, DEATHS: 5832, RECOV: 3282, POOL: 2124},
        "2026-11-15": {CASES: 11432, DEATHS: 5593, RECOV: 3109, POOL: 1681},
    }
    prior_weekly = {"2026-10-04": (487, 224), "2026-10-11": (463, 233),
                    "2026-10-18": (486, 221), "2026-10-25": (508, 285),
                    "2026-11-01": (472, 239), "2026-11-08": (458, 228),
                    "2026-11-15": (442, 239), "2026-11-22": (454, 239),
                    "2026-11-29": (480, 250), "2026-12-06": (474, 302),
                    "2026-12-13": (438, 251)}
    tri = revision_triangle(rows, prior_cells)
    wk_restated = []
    for ws, (c0, d0) in prior_weekly.items():
        we_ = date.fromisoformat(ws)
        c1, d1 = week_total(rows, we_, CASES), week_total(rows, we_, DEATHS)
        tri["cells_checked"] += 2
        if (c1, d1) != (c0, d0):
            wk_restated.append(dict(week_ending=ws, was=[c0, d0], now=[c1, d1]))
    tri["weekly_restatements"] = wk_restated
    tri["clean"] = tri["clean"] and not wk_restated

    evid = dict(
        generated_by="reasoning/code/late_reporting_evidence_2026-12-29.py",
        md5=dict(daily=md5(DAILY), metadata=md5(META), outdated=md5(OUTDATED)),
        frame=F,
        weekly=weekly_table(rows, cwe, 12),
        cohort_days=cohort_days,
        cohort_full=cohort_full, cohort_monfri=cohort_monfri,
        like_for_like=lfl,
        second_route=dict(
            days={str(d): dict(cases=v["cases"], deaths=v["deaths"],
                               sitrep=v["report"], pdf=v["pdf"], post=v["post"],
                               pool=v["pool"], recovered=v["recovered"],
                               missing_columns=v["missing_columns"],
                               source=v["source"]) for d, v in sr.items()},
            reconciliation=reconcile(rows, sr)),
        dow_factors=dowf, dow_factors_excl_congested=dowf_excl,
        dow_factors_raw=dowraw,
        complete_weeks_used=[str(w) for w in complete_weeks],
        dispersion=disp, trailing_edge=trailing,
        dump_detector=dict(w4=dump_detail(rows, cwe, 4),
                           w8=dump_detail(rows, cwe, 8),
                           flags4=dump_detector(rows, cwe, 4)[0],
                           flags8=dump_detector(rows, cwe, 8)[0]),
        little=dict(readings=[dict(label=l, **g) for l, g in little_readings],
                    mean_multiplier=round(statistics.mean(
                        [g["multiplier"] for _, g in little_readings]), 3),
                    by_baseline=gauges,
                    clean_baseline_mean=round(statistics.mean(clean_baselines), 3),
                    pool_cohort_week=pool_cohort,
                    pool_42d_min=min(pool_vals_42), pool_42d_max=max(pool_vals_42),
                    pool_anomaly_note=("2026-12-26 pool = 229 is an order-of-magnitude "
                                       "outlier and sits in a SHORT sitrep (N226, no "
                                       "recovered column); excluded from the gauge")),
        death_signals=dict(by_week=dc_rows, cfr=cfr_rows, dc_anomaly=dc_anomaly),
        r_views=r_views,
        holiday=dict(xmas_days=xmas, legacy=legacy_holiday_check(rows)),
        cadence=dict(sitreps_recent=sitreps,
                     outdated_entries=len(outdated),
                     outdated_last_report_date=outdated[-1]["report_date"],
                     outdated_days_before_anchor=(
                         anchor - date.fromisoformat(outdated[-1]["report_date"])).days,
                     row_coverage_42d=row_cov, confirmed_coverage_42d=conf_cov,
                     underinv_last=max((str(d) for d in rows
                                        if rows[d].get(UNDERINV) is not None),
                                       default=None)),
        data_quality=dict(monotonicity_violations=mono,
                          n_rows=len(rows)),
        revision_triangle=tri,
        prior_score=score_prior(rows, sr),
    )
    OUT_JSON.write_text(json.dumps(evid, indent=1, default=str))

    # ----------------------------------------------------------- printout ---
    print(f"forecast_date {F['forecast_date']}  cutoff {INFO_CUTOFF}")
    print(f"anchor_date   {F['anchor_date']} ({F['anchor_dow']})  "
          f"cases {F['anchor_cases']}  deaths {F['anchor_deaths']}  "
          f"staleness {F['feed_staleness_days']} d")
    print(f"cohort week   {F['cohort_start']} .. {F['current_week_ending']}  "
          f"({F['n_flow_obs_csv']}/7 in the CSV)")
    print(f"horizons      {F['horizons']}")
    print(f"\ncohort days (route in brackets):")
    for r in cohort_days:
        print(f"  {r['date']} {r['dow']}  cases {r['cases']} [{r['cases_route']}]  "
              f"deaths {r['deaths']} [{r['deaths_route']}]  pool {r['pool']}  "
              f"recov {r['recovered']}  sitrep N{r['sitrep']}")
    print(f"\ncohort week totals: cases {cohort_full['cases']}  "
          f"deaths {cohort_full['deaths']}  d:c "
          f"{cohort_full['deaths'] / cohort_full['cases']:.3f}")
    print(f"Mon-Fri: cases {cohort_monfri['cases']}  deaths {cohort_monfri['deaths']}")
    print("\nlike-for-like:")
    for r in lfl:
        print(f"  {r['week_ending']}  Mon-Fri {r['monfri_cases']}/{r['monfri_deaths']}"
              f"   full {r['full_cases']}/{r['full_deaths']}")
    print("\ndual-route reconciliation:", json.dumps(
        {k: v for k, v in evid["second_route"]["reconciliation"].items()
         if k != "rows"}))
    for r in evid["second_route"]["reconciliation"]["rows"]:
        print("   ", r)
    print("\ncomplete weeks used for day-of-week factors:",
          evid["complete_weeks_used"])
    print("\nday-of-week factors:", json.dumps(dowf))
    print("\ntrailing edge:", json.dumps(trailing))
    print("\nlittle's law:", json.dumps(
        {k: v for k, v in evid["little"].items() if k != "by_baseline"}))
    print("\nby baseline:", json.dumps(gauges))
    print("\ndump detector:", json.dumps(evid["dump_detector"]))
    print("\nd:c anomaly:", json.dumps(dc_anomaly))
    print("\ndeath signals by week:", json.dumps(dc_rows))
    print("\ncfr:", json.dumps(cfr_rows))
    print("\nr views:", json.dumps(r_views))
    print("\nChristmas-week holiday test:", json.dumps(xmas, indent=1))
    print("\nlegacy holiday check:", json.dumps(evid["holiday"]["legacy"]))
    print("\ncadence:", json.dumps(evid["cadence"]))
    print("\ndata quality:", json.dumps(evid["data_quality"]))
    print("\nrevision triangle:", json.dumps(tri))
    print("\nPRIOR SCORE:", json.dumps(evid["prior_score"], indent=1))
    print(f"\nwrote {OUT_JSON}")


if __name__ == "__main__":
    main()
