#!/usr/bin/env python3
"""
Evidence measures for the late-reporting (backfill) nowcast.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-12-22.

This script SETS NO PARAMETER.  It measures, prints and writes
reasoning/code/_late_evidence_2026-12-22.json, which the nowcast script reads
for documentation and which the self-check re-validates.

FRAME THIS WEEK -- the anchor is a FRIDAY, two days short of the cohort Sunday
----------------------------------------------------------------------------
forecast_date       2026-12-22 (Tuesday)
current_week_ending 2026-12-20 (the latest Sunday on or before forecast_date)
cohort week         Mon 2026-12-14 .. Sun 2026-12-20
anchor_date         2026-12-18 (Friday) -- the latest date on or before the cutoff
                    on which DRC_numerical_data_daily.csv carries a cumulative
                    CONFIRMED value.  The 2026-12-19 row EXISTS but carries only
                    recovered (3849) and suspects-in-isolation (909); its confirmed
                    columns are blank.
So 5 of the 7 cohort days of flow are observed in the CSV by differencing.

A SECOND, in-repo route reaches cohort day 6.  Since sitrep N206 (2026-12-06) the
INSP grid cell the PDF parser reads carries the DAY's new count rather than the
cumulative total (documented in the 2026-12-15 run, section 3.7b).  The metadata
file's `insp_fallback` block for 2026-12-19 records sitrep N219's parsed values
(cases 71, deaths 43) -- i.e. SATURDAY 2026-12-19's daily increment -- and its
post/pdf URLs.  The combiner could not use them as cumulative values, which is why
the CSV row is blank.  This script reconciles the two routes over every day where
both exist and reports the Saturday value as a SECOND-ROUTE observation, clearly
separated from the CSV-derived flow.
"""
import csv
import hashlib
import json
from datetime import date, timedelta
from pathlib import Path
from statistics import mean, median, pstdev

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"
META = ROOT / "data/processed/DRC_numerical_data_daily_metadata.json"
OUTDATED = ROOT / "data/processed/outdated_INSP_reports.csv"
OUT_JSON = ROOT / "reasoning/code/_late_evidence_2026-12-22.json"
PRIOR_PARAMS = ROOT / "reasoning/code/_late_params_2026-12-15.json"

FORECAST_DATE = date(2026, 12, 22)
CWE = date(2026, 12, 20)            # re-derived below and asserted
CWS = date(2026, 12, 14)

CASES = "national_cumulative_confirmed_cases"
DEATHS = "national_cumulative_confirmed_deaths"
REC = "national_cumulative_recovered_cases"
POOL = "national_suspected_cases_in_isolation"

E = {}


def load():
    D = {}
    for r in csv.DictReader(DAILY.open()):
        dt = date.fromisoformat(r["date"])
        D[dt] = {k: (int(r[k]) if r[k] not in ("", None) else None)
                 for k in (CASES, DEATHS, REC, POOL)}
    return D


D = load()
DATES = sorted(D)


def val(dt, k):
    return D[dt][k] if dt in D and D[dt][k] is not None else None


def inc(dt, k):
    """single-day increment; None unless BOTH dt and dt-1 carry the column."""
    p = dt - timedelta(days=1)
    a, b = val(p, k), val(dt, k)
    return None if (a is None or b is None) else b - a


def span(a, b, k):
    """cumulative difference between two dates (never a sum of increments)."""
    x, y = val(a, k), val(b, k)
    return None if (x is None or y is None) else y - x


# ---------------------------------------------------------------- 0. frame
cwe = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert cwe == CWE and cwe.weekday() == 6
cum_dates = [d for d in DATES if d <= FORECAST_DATE
             and (D[d][CASES] is not None or D[d][DEATHS] is not None)]
anchor = max(cum_dates)
E["frame"] = dict(
    forecast_date=str(FORECAST_DATE), current_week_ending=str(cwe),
    cohort_start=str(CWS), anchor_date=str(anchor), anchor_dow=anchor.strftime("%a"),
    anchor_cases=val(anchor, CASES), anchor_deaths=val(anchor, DEATHS),
    feed_staleness_days=(FORECAST_DATE - anchor).days,
    n_cohort_days_observed_csv=(anchor - CWS).days + 1,
    last_row_date=str(DATES[-1]),
    last_row_has_confirmed=D[DATES[-1]][CASES] is not None,
    horizons={str(k): str(cwe + timedelta(days=7 * k)) for k in range(5)},
)

# ---------------------------------------------------------------- 1. hygiene
mono = {k: 0 for k in (CASES, DEATHS, REC)}
prev = {k: None for k in mono}
for d in DATES:
    for k in mono:
        v = D[d][k]
        if v is not None:
            if prev[k] is not None and v < prev[k]:
                mono[k] += 1
            prev[k] = v
order = sum(1 for d in DATES if val(d, CASES) is not None and val(d, DEATHS) is not None
            and val(d, DEATHS) > val(d, CASES))
missing_conf = [str(d) for d in DATES if D[d][CASES] is None or D[d][DEATHS] is None]
win = [CWE - timedelta(days=i) for i in range(1, 43)]
E["hygiene"] = dict(
    n_rows=len(DATES), first=str(DATES[0]), last=str(DATES[-1]),
    monotonicity_violations={k: v for k, v in mono.items()}, ordering_violations=order,
    rows_missing_confirmed=missing_conf,
    calendar_gaps_since_sep=[str(DATES[0] + timedelta(days=i))
                             for i in range((DATES[-1] - DATES[0]).days + 1)
                             if (DATES[0] + timedelta(days=i)) not in D
                             and (DATES[0] + timedelta(days=i)) >= date(2026, 9, 1)],
    coverage_42d_before_cohort_sunday=sum(1 for d in win if d in D),
    coverage_42d_confirmed=sum(1 for d in win if val(d, CASES) is not None),
    daily_md5=hashlib.md5(DAILY.read_bytes()).hexdigest(),
    meta_md5=hashlib.md5(META.read_bytes()).hexdigest(),
)

# ------------------------------------------------- 2. weekly report-date totals
weeks = []
we = date(2026, 10, 4)
while we <= CWE:
    pv = we - timedelta(days=7)
    c, d_ = span(pv, we, CASES), span(pv, we, DEATHS)
    pool = [val(we - timedelta(days=i), POOL) for i in range(7)]
    pool = [p for p in pool if p is not None]
    weeks.append(dict(week_ending=str(we), cases=c, deaths=d_,
                      dc=round(d_ / c, 3) if (c and d_) else None,
                      pool_mean=round(mean(pool), 1) if pool else None,
                      gauge=round(mean(pool) / c, 3) if (pool and c) else None))
    we += timedelta(days=7)
E["weekly_totals"] = weeks

# ------------------------------------------------------- 3. like-for-like blocks
def block(we_, ndays):
    """Mon..Mon+ndays-1 of the week ending we_, by cumulative difference."""
    lb = we_ - timedelta(days=7)
    end = we_ - timedelta(days=7 - ndays)
    return span(lb, end, CASES), span(lb, end, DEATHS)


blocks = []
for we_ in [CWE - timedelta(days=7 * i) for i in range(5, -1, -1)]:
    mf_c, mf_d = block(we_, 5)
    ms_c, ms_d = block(we_, 6)
    blocks.append(dict(week_ending=str(we_), monfri_cases=mf_c, monfri_deaths=mf_d,
                       monfri_dc=round(mf_d / mf_c, 3) if (mf_c and mf_d) else None,
                       monsat_cases=ms_c, monsat_deaths=ms_d,
                       monsat_dc=round(ms_d / ms_c, 3) if (ms_c and ms_d) else None))
E["blocks"] = blocks

coh_mf_c, coh_mf_d = block(CWE, 5)
prev4_mf_c = [b["monfri_cases"] for b in blocks[-5:-1]]
prev4_mf_d = [b["monfri_deaths"] for b in blocks[-5:-1]]
prev4_ms_c = [b["monsat_cases"] for b in blocks[-5:-1]]
prev4_ms_d = [b["monsat_deaths"] for b in blocks[-5:-1]]

# ---------------------------------- 4. second-route Saturday (metadata, N219)
meta = json.loads(META.read_text())
fb = meta["insp_fallback"]
sat_parser_c = int(fb["values"][CASES])
sat_parser_d = int(fb["values"][DEATHS])
assert fb["date"] == "2026-12-19"

conflicts = meta["github_parser_conflicts"]
recon = []
for c in conflicts:
    dt = date.fromisoformat(c["date"])
    if dt < date(2026, 12, 6):
        continue
    v = {x["column"]: x["parser_value"] for x in c["differences"]}
    recon.append(dict(date=c["date"], report_number=c["report_number"],
                      pdf=c["pdf_url"].rsplit("/", 1)[-1],
                      parser_cases=int(v[CASES]), parser_deaths=int(v[DEATHS]),
                      mirror_inc_cases=inc(dt, CASES), mirror_inc_deaths=inc(dt, DEATHS)))
recon_exact = sum(1 for r in recon if r["parser_cases"] == r["mirror_inc_cases"]
                  and r["parser_deaths"] == r["mirror_inc_deaths"])
recon_resid_c = sum((r["mirror_inc_cases"] - r["parser_cases"]) for r in recon)
recon_resid_d = sum((r["mirror_inc_deaths"] - r["parser_deaths"]) for r in recon)
E["dual_route"] = dict(
    n_days=len(recon), n_exact=recon_exact,
    residual_cases=recon_resid_c, residual_deaths=recon_resid_d,
    parser_sum_cases=sum(r["parser_cases"] for r in recon),
    parser_sum_deaths=sum(r["parser_deaths"] for r in recon),
    rows=recon,
    saturday_2026_12_19=dict(report_number=fb["report_number"], cases=sat_parser_c,
                             deaths=sat_parser_d, pdf_url=fb["pdf_url"],
                             post_url=fb["post_url"],
                             csv_confirmed_blank=True,
                             pool=val(date(2026, 12, 19), POOL),
                             recovered=val(date(2026, 12, 19), REC)),
)

coh_ms_c = coh_mf_c + sat_parser_c       # SECOND-ROUTE 6-day view
coh_ms_d = coh_mf_d + sat_parser_d
E["cohort"] = dict(
    monfri_cases=coh_mf_c, monfri_deaths=coh_mf_d,
    monfri_dc=round(coh_mf_d / coh_mf_c, 3),
    monsat_cases_secondroute=coh_ms_c, monsat_deaths_secondroute=coh_ms_d,
    monsat_dc_secondroute=round(coh_ms_d / coh_ms_c, 3),
    monfri_vs_prev4_mean_cases=round(coh_mf_c / mean(prev4_mf_c) - 1, 4),
    monfri_vs_prev4_mean_deaths=round(coh_mf_d / mean(prev4_mf_d) - 1, 4),
    monsat_vs_prev4_mean_cases=round(coh_ms_c / mean(prev4_ms_c) - 1, 4),
    monsat_vs_prev4_mean_deaths=round(coh_ms_d / mean(prev4_ms_d) - 1, 4),
    daily=[dict(date=str(CWS + timedelta(days=i)),
                dow=(CWS + timedelta(days=i)).strftime("%a"),
                cases=inc(CWS + timedelta(days=i), CASES),
                deaths=inc(CWS + timedelta(days=i), DEATHS),
                pool=val(CWS + timedelta(days=i), POOL),
                rec=val(CWS + timedelta(days=i), REC)) for i in range(6)],
)

# ------------------------------------------------------- 5. day-of-week factors
def dow_factors(exclude_congested):
    acc = {k: {i: [] for i in range(7)} for k in (CASES, DEATHS)}
    we_ = date(2026, 10, 11)
    while we_ <= CWE - timedelta(days=7):
        if exclude_congested and we_ == date(2026, 11, 22):
            we_ += timedelta(days=7)
            continue
        days = [we_ - timedelta(days=6 - i) for i in range(7)]
        for k in (CASES, DEATHS):
            incs = [inc(d, k) for d in days]
            if all(x is not None for x in incs):
                m = mean(incs)
                for i, x in enumerate(incs):
                    acc[k][i].append(x / m)
        we_ += timedelta(days=7)
    return {k: [round(mean(acc[k][i]), 3) for i in range(7)] for k in acc}, \
           len(acc[CASES][0])


f_all, n_all = dow_factors(False)
f_exc, n_exc = dow_factors(True)
E["dow_factors"] = dict(labels=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
                        cases_all=f_all[CASES], deaths_all=f_all[DEATHS], n_all=n_all,
                        cases_excl_congested=f_exc[CASES],
                        deaths_excl_congested=f_exc[DEATHS], n_excl=n_exc)

# ------------------------------------------------ 6. trailing-edge (truncation)
def trailing(fac, k, obs_block, ndays, obs_last, idx_last):
    """implied week mean from the observed block, then expectation for one day."""
    wmean = obs_block / sum(fac[:ndays])
    expd = wmean * fac[idx_last]
    return dict(week_mean=round(wmean, 2), expected=round(expd, 1), observed=obs_last,
                pct=round(obs_last / expd - 1, 4))


te = {}
for tag, F in (("all", f_all), ("excl_congested", f_exc)):
    fc, fd = F[CASES], F[DEATHS]
    te[tag] = dict(
        cases_fri=trailing(fc, CASES, coh_mf_c, 5, inc(anchor, CASES), 4),
        deaths_fri=trailing(fd, DEATHS, coh_mf_d, 5, inc(anchor, DEATHS), 4),
        cases_thu_fri=dict(expected=round(coh_mf_c / sum(fc[:5]) * sum(fc[3:5]), 1),
                           observed=inc(anchor - timedelta(days=1), CASES) + inc(anchor, CASES),
                           pct=round((inc(anchor - timedelta(days=1), CASES) + inc(anchor, CASES))
                                     / (coh_mf_c / sum(fc[:5]) * sum(fc[3:5])) - 1, 4)),
        deaths_thu_fri=dict(expected=round(coh_mf_d / sum(fd[:5]) * sum(fd[3:5]), 1),
                            observed=inc(anchor - timedelta(days=1), DEATHS) + inc(anchor, DEATHS),
                            pct=round((inc(anchor - timedelta(days=1), DEATHS) + inc(anchor, DEATHS))
                                      / (coh_mf_d / sum(fd[:5]) * sum(fd[3:5])) - 1, 4)),
        # second-route Saturday against the same Mon-Fri-implied week mean
        cases_sat_secondroute=dict(expected=round(coh_mf_c / sum(fc[:5]) * fc[5], 1),
                                   observed=sat_parser_c,
                                   pct=round(sat_parser_c / (coh_mf_c / sum(fc[:5]) * fc[5]) - 1, 4)),
        deaths_sat_secondroute=dict(expected=round(coh_mf_d / sum(fd[:5]) * fd[5], 1),
                                    observed=sat_parser_d,
                                    pct=round(sat_parser_d / (coh_mf_d / sum(fd[:5]) * fd[5]) - 1, 4)),
    )
E["trailing_edge"] = te

# ------------------------------------------------------------- 7. dispersion
disp = []
for we_ in [CWE - timedelta(days=7 * i) for i in range(5, -1, -1)]:
    days = [we_ - timedelta(days=6 - i) for i in range(5)]      # Mon..Fri
    row = dict(week_ending=str(we_))
    for k, tag in ((CASES, "cases"), (DEATHS, "deaths")):
        xs = [inc(d, k) for d in days]
        if all(x is not None for x in xs):
            row[tag] = xs
            row[tag + "_cv"] = round(pstdev(xs) / mean(xs), 3)
    disp.append(row)
E["dispersion_monfri"] = disp

# -------------------------------------------------------- 8. lumpy-dump detector
def dumps(nweeks):
    out = {}
    for k, tag in ((CASES, "cases"), (DEATHS, "deaths")):
        tot = excess = 0
        flagged = []
        for i in range(nweeks * 7):
            d = anchor - timedelta(days=i)
            x = inc(d, k)
            if x is None:
                continue
            tot += x
            hist = [inc(d - timedelta(days=j), k) for j in range(1, 8)]
            hist = [h for h in hist if h is not None]
            if len(hist) < 4:
                continue
            m = median(hist)
            if m > 0 and x >= 2.0 * m and (x - m) >= 30:
                excess += x - m
                flagged.append((str(d), x, m))
        out[tag] = dict(total=tot, excess=excess,
                        share=round(excess / tot, 4) if tot else None, flagged=flagged)
    return out


E["dump_detector"] = dict(w4=dumps(4), w8=dumps(8))
big = []
for i in range(6):
    d = CWS + timedelta(days=i)
    for k, tag in ((CASES, "cases"), (DEATHS, "deaths")):
        x = inc(d, k)
        if x is None:
            continue
        hist = [inc(d - timedelta(days=j), k) for j in range(1, 8)]
        hist = [h for h in hist if h is not None]
        big.append((tag, str(d), x, median(hist), round(x / median(hist), 3), x - median(hist)))
E["cohort_largest_days"] = dict(
    cases=max([b for b in big if b[0] == "cases"], key=lambda z: z[2]),
    deaths=max([b for b in big if b[0] == "deaths"], key=lambda z: z[2]))

# ------------------------------------------------ 9. Little's-law congestion gauge
def pool_mean(we_, ndays):
    days = [we_ - timedelta(days=6 - i) for i in range(ndays)]
    xs = [val(d, POOL) for d in days if val(d, POOL) is not None]
    return mean(xs) if xs else None


gauge = []
for we_ in [date(2026, 10, 4) + timedelta(days=7 * i) for i in range(11)]:
    base_mf_c, _ = block(we_, 5)
    base_ms_c, _ = block(we_, 6)
    g = dict(baseline_week=str(we_))
    pm_then, pm_now = pool_mean(we_, 5), pool_mean(CWE, 5)
    if base_mf_c and pm_then:
        g["monfri"] = round((pm_now / pm_then) / (coh_mf_c / base_mf_c), 3)
        g["monfri_pool"] = [round(pm_then, 1), round(pm_now, 1)]
        g["monfri_conf"] = [base_mf_c, coh_mf_c]
    ps_then, ps_now = pool_mean(we_, 6), pool_mean(CWE, 6)
    if base_ms_c and ps_then:
        g["monsat_secondroute"] = round((ps_now / ps_then) / (coh_ms_c / base_ms_c), 3)
        g["monsat_pool"] = [round(ps_then, 1), round(ps_now, 1)]
        g["monsat_conf"] = [base_ms_c, coh_ms_c]
    gauge.append(g)
E["gauge_all_baselines"] = gauge

PRE = "2026-11-15"
pre = [g for g in gauge if g["baseline_week"] == PRE][0]
# the three windows the series has used since 2026-12-01, same construction
tf_then = mean([val(date(2026, 11, 15) - timedelta(days=6 - i), POOL) for i in range(1, 5)])
tf_now = mean([val(CWS + timedelta(days=i), POOL) for i in range(1, 5)])
tf_base = span(date(2026, 11, 9) - timedelta(days=1) + timedelta(days=1),
               date(2026, 11, 13), CASES)   # Tue..Fri of the week to 11-15
tf_coh = span(date(2026, 12, 15) - timedelta(days=1), date(2026, 12, 18), CASES)
E["gauge_pre_episode"] = dict(
    baseline=PRE, monfri=pre["monfri"], monsat_secondroute=pre.get("monsat_secondroute"),
    tuefri=round((tf_now / tf_then) / (tf_coh / tf_base), 3),
    tuefri_pool=[round(tf_then, 1), round(tf_now, 1)], tuefri_conf=[tf_base, tf_coh],
)
clean = [g for g in gauge if g["baseline_week"] in
         ("2026-10-04", "2026-10-11", "2026-10-18", "2026-10-25", "2026-11-01", "2026-11-08")]
E["gauge_clean_baseline_mean"] = dict(
    monfri=round(mean([g["monfri"] for g in clean]), 3),
    monsat_secondroute=round(mean([g["monsat_secondroute"] for g in clean]), 3))

pool_cohort = [val(CWS + timedelta(days=i), POOL) for i in range(6)]
E["pool_cohort"] = dict(values=pool_cohort,
                        cv=round(pstdev(pool_cohort) / mean(pool_cohort), 3),
                        largest_fall=min(pool_cohort[i + 1] - pool_cohort[i]
                                         for i in range(len(pool_cohort) - 1)),
                        min_since=str(min((d for d in DATES if d >= date(2026, 10, 1)
                                           and val(d, POOL) is not None
                                           and val(d, POOL) <= 909), default=None)),
                        n_days_lower_since_oct=sum(1 for d in DATES if d >= date(2026, 10, 1)
                                                   and val(d, POOL) is not None
                                                   and val(d, POOL) < 909))

# ------------------------------------------------------- 10. death-attribution
dsig = []
for we_ in [CWE - timedelta(days=7 * i) for i in range(5, -1, -1)]:
    mf_c, mf_d = block(we_, 5)
    rec = span(we_ - timedelta(days=7), we_ - timedelta(days=2), REC)
    dsig.append(dict(week_ending=str(we_),
                     monfri_dc=round(mf_d / mf_c, 3) if (mf_c and mf_d) else None,
                     rec_per_day_monfri=round(rec / 5, 1) if rec else None))
E["death_signals"] = dsig

cfr = []
for d in [anchor - timedelta(days=7 * i) for i in range(5, -1, -1)]:
    c, dd, r = val(d, CASES), val(d, DEATHS), val(d, REC)
    if None in (c, dd, r):
        cfr.append(dict(date=str(d)))
        continue
    p = d - timedelta(days=7)
    drift = None
    if val(p, CASES):
        drift = round((dd / c - val(p, DEATHS) / val(p, CASES)) / 7, 6)
    cfr.append(dict(date=str(d), cum_cfr=round(dd / c, 4), drift_per_day=drift,
                    resolved_cfr=round(dd / (dd + r), 4),
                    unresolved_share=round(1 - (dd + r) / c, 4)))
E["cfr_series"] = cfr

prev4_dc = [b["monfri_dc"] for b in blocks[-5:-1]]
E["death_excess"] = dict(
    prev_week_dc=blocks[-2]["monfri_dc"], prev4_mean_dc=round(mean(prev4_dc), 3),
    implied_at_prev_week=round(coh_mf_c * blocks[-2]["monfri_dc"], 1),
    implied_at_prev4=round(coh_mf_c * mean(prev4_dc), 1),
    observed=coh_mf_d,
    excess_vs_prev_week=round(coh_mf_d - coh_mf_c * blocks[-2]["monfri_dc"], 1),
    excess_vs_prev4=round(coh_mf_d - coh_mf_c * mean(prev4_dc), 1),
)

# --------------------------------------------------------------- 11. weekend
sat, sun = {"cases": [], "deaths": []}, {"cases": [], "deaths": []}
we_ = date(2026, 10, 11)
while we_ <= CWE - timedelta(days=7):
    days = [we_ - timedelta(days=6 - i) for i in range(7)]
    for k, tag in ((CASES, "cases"), (DEATHS, "deaths")):
        incs = [inc(d, k) for d in days]
        if all(x is not None for x in incs):
            m = mean(incs)
            sat[tag].append(incs[5] / m)
            sun[tag].append(incs[6] / m)
    we_ += timedelta(days=7)
E["weekend_factors"] = {
    tag: dict(sat_n=len(sat[tag]), sat_median=round(median(sat[tag]), 3),
              sat_range=[round(min(sat[tag]), 3), round(max(sat[tag]), 3)],
              sun_n=len(sun[tag]), sun_median=round(median(sun[tag]), 3),
              sun_range=[round(min(sun[tag]), 3), round(max(sun[tag]), 3)],
              sun_last5=[round(x, 3) for x in sun[tag][-5:]])
    for tag in ("cases", "deaths")}

# -------------------------------------------- 12. trend views for parameter r
def complete_week(we_, k):
    return span(we_ - timedelta(days=7), we_, k)


r_views = dict(
    cases=dict(
        monfri_like_for_like=round(coh_mf_c / blocks[-2]["monfri_cases"], 3),
        monsat_like_for_like_secondroute=round(coh_ms_c / blocks[-2]["monsat_cases"], 3),
        monfri_two_weeks=round((coh_mf_c / blocks[-3]["monfri_cases"]) ** 0.5, 3),
        monfri_vs_prev4_mean=round(coh_mf_c / mean(prev4_mf_c), 3),
        complete_weeks_4on4=round((sum(complete_week(CWE - timedelta(days=7 * i), CASES)
                                       for i in range(1, 5))
                                   / sum(complete_week(CWE - timedelta(days=7 * i), CASES)
                                         for i in range(5, 9))) ** 0.25, 3),
    ),
    deaths=dict(
        monfri_like_for_like=round(coh_mf_d / blocks[-2]["monfri_deaths"], 3),
        monsat_like_for_like_secondroute=round(coh_ms_d / blocks[-2]["monsat_deaths"], 3),
        monfri_two_weeks=round((coh_mf_d / blocks[-3]["monfri_deaths"]) ** 0.5, 3),
        monfri_vs_prev4_mean=round(coh_mf_d / mean(prev4_mf_d), 3),
        complete_weeks_4on4=round((sum(complete_week(CWE - timedelta(days=7 * i), DEATHS)
                                       for i in range(1, 5))
                                   / sum(complete_week(CWE - timedelta(days=7 * i), DEATHS)
                                         for i in range(5, 9))) ** 0.25, 3),
    ))
for k in r_views:
    r_views[k]["mean_of_five"] = round(mean(list(r_views[k].values())), 3)
E["r_views"] = r_views

# ------------------------------------------------------ 13. cadence / provenance
outd = list(csv.DictReader(OUTDATED.open()))
nums = {c["date"]: c["report_number"] for c in conflicts}
cohort_reports = []
for i in range(7):
    d = CWS + timedelta(days=i)
    rn = nums.get(str(d))
    cohort_reports.append((str(d), rn))
cohort_reports[-1] = (str(CWE), None)        # Sunday 12-20: unobserved
E["cadence"] = dict(
    mirror_latest={k: v["latest_date"] for k, v in meta["github"]["files"].items()},
    mirror_latest_values={k: v["latest_value"] for k, v in meta["github"]["files"].items()},
    insp_fallback_date=fb["date"], insp_fallback_report=fb["report_number"],
    insp_fallback_pdf=fb["pdf_url"],
    n_gap_fallbacks=len(meta["insp_gap_fallbacks"]),
    last_gap_fallback=meta["insp_gap_fallbacks"][-1]["date"],
    n_parser_conflicts=len(conflicts),
    n_outdated_reports=len(outd), last_outdated=outd[-1]["report_date"],
    days_since_last_outdated=(anchor - date.fromisoformat(outd[-1]["report_date"])).days,
    cohort_sitreps=cohort_reports,
    sundays_present=sum(1 for i in range(1, 13)
                        if (CWE - timedelta(days=7 * i)) in D
                        and val(CWE - timedelta(days=7 * i), CASES) is not None),
    saturdays_present=sum(1 for i in range(1, 13)
                          if (CWE - timedelta(days=7 * i - 1)) in D
                          and val(CWE - timedelta(days=7 * i - 1), CASES) is not None),
    corrige_in_cohort_week=[r["pdf"] for r in recon if "corrig" in r["pdf"].lower()
                            and r["date"] >= "2026-12-14"],
    reupload_in_cohort_week=[r["pdf"] for r in recon
                             if r["date"] >= "2026-12-14" and "_VF" not in r["pdf"]],
)

# -------------------------------------- 14. revision triangle vs 12-15 vintage
prior = json.loads(PRIOR_PARAMS.read_text()) if PRIOR_PARAMS.exists() else {}
checks, fails = 0, []
VINTAGE = {           # cells documented in reasoning/2026-12-15_future-underreporting-full.md
    "cum_cases": {"2026-12-06": 12840, "2026-12-07": 12888, "2026-12-08": 12956,
                  "2026-12-09": 13037, "2026-12-10": 13105, "2026-12-11": 13158,
                  "2026-12-12": 13210},
    "cum_deaths": {"2026-12-06": 6384, "2026-12-07": 6416, "2026-12-08": 6445,
                   "2026-12-09": 6495, "2026-12-10": 6545, "2026-12-11": 6575,
                   "2026-12-12": 6598},
    "cum_rec": {"2026-12-06": 3612, "2026-12-12": 3721},
    "pool": {"2026-12-06": 970, "2026-12-12": 1082},
    "weekly_cases": {"2026-10-04": 487, "2026-10-11": 463, "2026-10-18": 486,
                     "2026-10-25": 508, "2026-11-01": 472, "2026-11-08": 458,
                     "2026-11-15": 442, "2026-11-22": 454, "2026-11-29": 480,
                     "2026-12-06": 474},
    "weekly_deaths": {"2026-10-04": 224, "2026-10-11": 233, "2026-10-18": 221,
                      "2026-10-25": 285, "2026-11-01": 239, "2026-11-08": 228,
                      "2026-11-15": 239, "2026-11-22": 239, "2026-11-29": 250,
                      "2026-12-06": 302},
    "monsat_cases": {"2026-11-15": 386, "2026-11-22": 389, "2026-11-29": 432,
                     "2026-12-06": 392, "2026-12-13": 370},
    "monsat_deaths": {"2026-11-15": 214, "2026-11-22": 217, "2026-11-29": 224,
                      "2026-12-06": 250, "2026-12-13": 214},
}
for kind, cells in VINTAGE.items():
    for ds, v in cells.items():
        d = date.fromisoformat(ds)
        checks += 1
        if kind == "cum_cases":
            got = val(d, CASES)
        elif kind == "cum_deaths":
            got = val(d, DEATHS)
        elif kind == "cum_rec":
            got = val(d, REC)
        elif kind == "pool":
            got = val(d, POOL)
        elif kind == "weekly_cases":
            got = span(d - timedelta(days=7), d, CASES)
        elif kind == "weekly_deaths":
            got = span(d - timedelta(days=7), d, DEATHS)
        elif kind == "monsat_cases":
            got = block(d, 6)[0]
        else:
            got = block(d, 6)[1]
        if got != v:
            fails.append((kind, ds, v, got))
E["revision_triangle"] = dict(cells_checked=checks, restatements=len(fails), detail=fails)

# scoring the 2026-12-15 run: its cohort week is now COMPLETE
prev_cohort_we = date(2026, 12, 13)
pc_c = complete_week(prev_cohort_we, CASES)
pc_d = complete_week(prev_cohort_we, DEATHS)
sun_c = inc(prev_cohort_we, CASES)
sun_d = inc(prev_cohort_we, DEATHS)
E["prior_round_scoring"] = dict(
    prior_completion_cases=431.8, prior_completion_deaths=248.2,
    realised_cases=pc_c, realised_deaths=pc_d,
    completion_error_cases=round(431.8 / pc_c - 1, 4),
    completion_error_deaths=round(248.2 / pc_d - 1, 4),
    realised_sunday_cases=sun_c, realised_sunday_deaths=sun_d,
    realised_sunday_factor_cases=round(sun_c / (pc_c / 7), 3),
    realised_sunday_factor_deaths=round(sun_d / (pc_d / 7), 3),
    prior_sunday_factor=[1.002, 0.958],
    prior_sunday_factor_error_cases=round(1.002 / (sun_c / (pc_c / 7)) - 1, 4),
    prior_sunday_factor_error_deaths=round(0.958 / (sun_d / (pc_d / 7)) - 1, 4),
    prior_horizon0_bet=0.98,
    prior_horizon0_resolved=str(date(2026, 12, 13)) in [c["date"] for c in conflicts],
    prior_implied_N_cases=403, prior_implied_M_cases=1.072,
    prior_implied_N_deaths=230, prior_implied_M_deaths=1.079, prior_r=0.96,
    predicted_next_week_flow_cases=round(403 * 1.072 * 0.96, 1),
    predicted_next_week_flow_deaths=round(230 * 1.079 * 0.96, 1),
    realised_next_week_flow_monfri_cases=coh_mf_c,
    realised_next_week_flow_monsat_secondroute_cases=coh_ms_c,
    realised_next_week_flow_monfri_deaths=coh_mf_d,
    realised_next_week_flow_monsat_secondroute_deaths=coh_ms_d,
)

# ------------------------------------------------------------- 15. holiday check
hol = {}
for h, nm in ((date(2026, 6, 30), "Independence Day"), (date(2026, 8, 1), "Parents Day")):
    row = {}
    for k, tag in ((CASES, "cases"), (DEATHS, "deaths")):
        xs = [inc(h + timedelta(days=o), k) for o in range(-3, 4)]
        base = [x for i, x in enumerate(xs) if x is not None and i != 3]
        row[tag] = dict(series=xs, on_day=xs[3],
                        pct_vs_neighbours=(round(xs[3] / mean(base) - 1, 4)
                                           if xs[3] is not None and base else None))
    hol[nm] = dict(date=str(h), dow=h.strftime("%a"), **row)
E["holiday_check"] = hol

OUT_JSON.write_text(json.dumps(E, indent=1, default=str))

# --------------------------------------------------------------------- print
def p(t):
    print("\n" + "=" * 78 + "\n" + t + "\n" + "=" * 78)


p("FRAME")
print(json.dumps(E["frame"], indent=1))
p("HYGIENE")
print(json.dumps(E["hygiene"], indent=1))
p("WEEKLY REPORT-DATE TOTALS")
for w in E["weekly_totals"]:
    print(w)
p("LIKE-FOR-LIKE BLOCKS")
for b in E["blocks"]:
    print(b)
print("\nCOHORT:", json.dumps(E["cohort"], indent=1))
p("DUAL-ROUTE RECONCILIATION (parser day-new vs mirror increment)")
for r in E["dual_route"]["rows"]:
    print(r)
print({k: v for k, v in E["dual_route"].items() if k != "rows"})
p("DOW FACTORS")
print(json.dumps(E["dow_factors"], indent=1))
p("TRAILING EDGE")
print(json.dumps(E["trailing_edge"], indent=1))
p("DISPERSION (Mon-Fri)")
for r in E["dispersion_monfri"]:
    print(r)
p("DUMP DETECTOR")
print(json.dumps(E["dump_detector"], indent=1))
print(E["cohort_largest_days"])
p("GAUGE, ALL BASELINES")
for g in E["gauge_all_baselines"]:
    print(g)
print("\npre-episode:", E["gauge_pre_episode"])
print("clean-baseline mean:", E["gauge_clean_baseline_mean"])
print("pool in cohort week:", E["pool_cohort"])
p("DEATH SIGNALS")
for r in E["death_signals"]:
    print(r)
for r in E["cfr_series"]:
    print(r)
print(E["death_excess"])
p("WEEKEND FACTORS")
print(json.dumps(E["weekend_factors"], indent=1))
p("r VIEWS")
print(json.dumps(E["r_views"], indent=1))
p("CADENCE")
print(json.dumps(E["cadence"], indent=1))
p("REVISION TRIANGLE")
print(E["revision_triangle"])
p("PRIOR-ROUND SCORING")
print(json.dumps(E["prior_round_scoring"], indent=1))
p("HOLIDAY CHECK")
print(json.dumps(E["holiday_check"], indent=1))
print("\nwrote", OUT_JSON)
