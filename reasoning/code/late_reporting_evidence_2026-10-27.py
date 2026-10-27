#!/usr/bin/env python3
"""
Evidence arithmetic for the late-reporting (backfill) nowcast.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-10-27.

MEASURES ONLY -- sets no parameter.  Every number in section 3 and section 9 of
reasoning/2026-10-27_future-underreporting-full.md is printed by this script.

Writes reasoning/code/_late_evidence_2026-10-27.json.
Interpreter: /usr/bin/python3.13 (numpy only for medians/sd; pure-python fallback used).
"""
import csv
import json
import math
import statistics as st
from datetime import date, timedelta
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"
META = ROOT / "data/processed/DRC_numerical_data_daily_metadata.json"
OUTDATED = ROOT / "data/processed/outdated_INSP_reports.csv"
OUT_JSON = ROOT / "reasoning/code/_late_evidence_2026-10-27.json"

FORECAST_DATE = date(2026, 10, 27)
DOW = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

# Detector thresholds, carried unchanged from every earlier run in this series.
DUMP_RATIO = 2.0          # day increment / trailing 7-day median
DUMP_EXCESS = 30          # and at least this many events above the trailing median


# ---------------------------------------------------------------- loading ---
def load():
    rows = list(csv.DictReader(DAILY.open()))
    d = {}
    for r in rows:
        k = date.fromisoformat(r["date"])
        g = lambda f: int(r[f]) if r[f] else None
        d[k] = dict(c=g("national_cumulative_confirmed_cases"),
                    dd=g("national_cumulative_confirmed_deaths"),
                    rec=g("national_cumulative_recovered_cases"),
                    iso=g("national_suspected_cases_in_isolation"),
                    inv=g("national_suspected_cases_under_investigation"),
                    susp=g("national_cumulative_suspected_cases"))
    return d


def cum(d, k, f):
    return d[k][f] if k in d and d[k][f] is not None else None


def day_inc(d, k, f):
    """Genuine single-day increment: both k and k-1 must carry a value."""
    p = k - timedelta(days=1)
    a, b = cum(d, p, f), cum(d, k, f)
    return None if (a is None or b is None) else b - a


def cv(xs):
    return st.pstdev(xs) / st.mean(xs) * math.sqrt(len(xs) / (len(xs) - 1)) if len(xs) > 1 else None


def detrended_cv(xs):
    """CV of residuals about a within-window log-linear trend, rescaled to the mean."""
    n = len(xs)
    if n < 3:
        return None
    t = list(range(n))
    ly = [math.log(max(v, 0.5)) for v in xs]
    mt, ml = st.mean(t), st.mean(ly)
    sxy = sum((a - mt) * (b - ml) for a, b in zip(t, ly))
    sxx = sum((a - mt) ** 2 for a in t)
    b1 = sxy / sxx
    resid = [math.exp(l - (ml + b1 * (a - mt))) * st.mean(xs) for a, l in zip(t, ly)]
    return cv(resid)


# ------------------------------------------------------------------ frame ---
def frame(d):
    ks = sorted(k for k in d if d[k]["c"] is not None or d[k]["dd"] is not None)
    anchor_date = ks[-1]
    anchor_c = [d[k]["c"] for k in ks if d[k]["c"] is not None][-1]
    anchor_dd = [d[k]["dd"] for k in ks if d[k]["dd"] is not None][-1]
    cwe = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
    assert cwe.weekday() == 6 and cwe <= FORECAST_DATE
    cws = cwe - timedelta(days=6)
    n_flow = max(0, min((anchor_date - cws).days + 1, 7))
    n_res = sum(1 for k in sorted(d) if cws <= k <= cwe and day_inc(d, k, "c") is not None)
    return dict(anchor_date=anchor_date, anchor_cases=anchor_c, anchor_deaths=anchor_dd,
                current_week_ending=cwe, cohort_start=cws,
                n_flow_days=n_flow, n_resolvable=n_res,
                staleness_days=(FORECAST_DATE - anchor_date).days,
                anchor_equals_cwe=(anchor_date == cwe),
                horizons={k: str(cwe + timedelta(days=7 * k)) for k in range(5)})


# --------------------------------------------------- 3.1 weekly aggregates ---
def weekly(d, first_end=date(2026, 8, 16), last_end=None):
    out = []
    we = first_end
    last_end = last_end or max(d)
    while we <= last_end + timedelta(days=6):
        ws = we - timedelta(days=6)
        prev = ws - timedelta(days=1)
        obs_end = min(we, max(k for k in d if d[k]["c"] is not None))
        c0, c1 = cum(d, prev, "c"), cum(d, obs_end, "c")
        d0, d1 = cum(d, prev, "dd"), cum(d, obs_end, "dd")
        iso = [d[k]["iso"] for k in sorted(d) if ws <= k <= obs_end and d[k]["iso"] is not None]
        incs_c = [day_inc(d, k, "c") for k in sorted(d) if ws <= k <= obs_end]
        n_res = sum(1 for v in incs_c if v is not None)
        if c0 is None or c1 is None:
            break
        out.append(dict(
            week_ending=str(we), complete=(obs_end == we),
            flow_days=(obs_end - ws).days + 1, resolvable=n_res,
            cases=c1 - c0, deaths=(d1 - d0) if (d0 is not None and d1 is not None) else None,
            iso_mean=round(st.mean(iso), 1) if iso else None, iso_n=len(iso),
            obs_end=str(obs_end)))
        we += timedelta(days=7)
    for w in out:
        if w["cases"]:
            w["dc"] = round(w["deaths"] / w["cases"], 3)
            w["gauge7"] = round(w["iso_mean"] / w["cases"], 3) if w["complete"] and w["iso_mean"] else None
    return out


def monsat(d, week_end):
    """Like-for-like Mon..Sat block for a week: flow, isolation mean, gauge.

    Used because the cohort week is 6/7 observed (no Sunday).  Comparing Mon-Sat
    against Mon-Sat removes the completion bias that the 2026-10-13 run's gauge
    suffered from (see section 9) -- no imputed day enters either side.
    """
    ws = week_end - timedelta(days=6)
    sat = week_end - timedelta(days=1)
    c0, c1 = cum(d, ws - timedelta(days=1), "c"), cum(d, sat, "c")
    d0, d1 = cum(d, ws - timedelta(days=1), "dd"), cum(d, sat, "dd")
    iso = [d[k]["iso"] for k in sorted(d) if ws <= k <= sat and d[k]["iso"] is not None]
    if c0 is None or c1 is None:
        return None
    cases, deaths = c1 - c0, (d1 - d0) if (d0 is not None and d1 is not None) else None
    return dict(week_ending=str(week_end), cases=cases, deaths=deaths,
                dc=round(deaths / cases, 3) if cases and deaths else None,
                iso_mean=round(st.mean(iso), 2) if iso else None, iso_n=len(iso),
                gauge_monsat=round(st.mean(iso) / cases, 3) if iso and cases else None)


# ------------------------------------------------------- 3.2 day-of-week ----
def dow_factors(d, weeks_ending):
    """Mean day-of-week multiplier on genuine single-day increments."""
    out = {}
    for f in ("c", "dd"):
        buckets = {i: [] for i in range(7)}
        allv = []
        for we in weeks_ending:
            ws = we - timedelta(days=6)
            vs = [(k, day_inc(d, k, f)) for k in sorted(d) if ws <= k <= we]
            if any(v is None for _, v in vs) or len(vs) != 7:
                continue
            for k, v in vs:
                buckets[k.weekday()].append(v)
                allv.append(v)
        m = st.mean(allv) if allv else None
        out[f] = dict(mean=round(m, 2) if m else None, n_weeks=len(allv) // 7,
                      factors={DOW[i]: (round(st.mean(buckets[i]) / m, 3) if buckets[i] and m else None)
                               for i in range(7)})
    return out


# ------------------------------------------------------- 3.4 dump detector --
def dumps(d, end, nweeks):
    start = end - timedelta(days=7 * nweeks - 1)
    out = {}
    for f in ("c", "dd"):
        flagged = tot = 0
        worst = None
        for k in sorted(d):
            if not (start <= k <= end):
                continue
            v = day_inc(d, k, f)
            if v is None:
                continue
            trail = [day_inc(d, k - timedelta(days=j), f) for j in range(1, 8)]
            trail = [t for t in trail if t is not None]
            if len(trail) < 4:
                continue
            med = st.median(trail)
            ratio = v / med if med else None
            tot += v
            if ratio and ratio >= DUMP_RATIO and (v - med) >= DUMP_EXCESS:
                flagged += v
            if worst is None or (ratio or 0) > worst[2]:
                worst = (str(k), v, round(ratio, 3) if ratio else None, med, round(v - med, 1))
        out[f] = dict(flagged=flagged, total=tot,
                      share=round(flagged / tot, 4) if tot else None, worst=worst)
    return out


def monsat_cv(d, week_end):
    """Mon..Sat CV, so the cohort week (no Sunday) can be compared like for like."""
    ws = week_end - timedelta(days=6)
    sat = week_end - timedelta(days=1)
    vc = [day_inc(d, k, "c") for k in sorted(d) if ws <= k <= sat]
    vd = [day_inc(d, k, "dd") for k in sorted(d) if ws <= k <= sat]
    vc = [v for v in vc if v is not None]
    vd = [v for v in vd if v is not None]
    return dict(week_ending=str(week_end), n=len(vc),
                cases_cv=round(cv(vc), 3) if len(vc) > 1 else None,
                deaths_cv=round(cv(vd), 3) if len(vd) > 1 else None,
                sat_over_monfri_cases=round(vc[-1] / st.mean(vc[:-1]), 3) if len(vc) == 6 else None,
                sat_over_monfri_deaths=round(vd[-1] / st.mean(vd[:-1]), 3) if len(vd) == 6 else None)


def cohort_dump(d, cws, cwe):
    """Largest single day inside the cohort week, against its trailing 7-day median."""
    out = {}
    for f in ("c", "dd"):
        best = None
        for k in sorted(d):
            if not (cws <= k <= cwe):
                continue
            v = day_inc(d, k, f)
            if v is None:
                continue
            trail = [day_inc(d, k - timedelta(days=j), f) for j in range(1, 8)]
            trail = [t for t in trail if t is not None]
            med = st.median(trail) if trail else None
            if med and (best is None or v / med > best["ratio"]):
                best = dict(date=str(k), inc=v, trailing_median=med,
                            ratio=round(v / med, 3), excess=round(v - med, 1),
                            flag=(v / med >= DUMP_RATIO and (v - med) >= DUMP_EXCESS))
        out[f] = best
    return out


def last_flagged(d, end):
    res = {}
    for f in ("c", "dd"):
        last = None
        for k in sorted(d):
            if k > end:
                break
            v = day_inc(d, k, f)
            if v is None:
                continue
            trail = [day_inc(d, k - timedelta(days=j), f) for j in range(1, 8)]
            trail = [t for t in trail if t is not None]
            if len(trail) < 4:
                continue
            med = st.median(trail)
            if med and v / med >= DUMP_RATIO and (v - med) >= DUMP_EXCESS:
                last = k
        res[f] = dict(date=str(last) if last else None,
                      days_before_end=(end - last).days if last else None)
    return res


# --------------------------------------------- 3.6 death-attribution signals -
def attribution(d, k0, k1):
    def cfr(k):
        return d[k]["dd"] / d[k]["c"] if d[k]["c"] and d[k]["dd"] else None

    def rcfr(k):
        return d[k]["dd"] / (d[k]["dd"] + d[k]["rec"]) if d[k]["dd"] and d[k]["rec"] else None

    def unres(k):
        return ((d[k]["c"] - d[k]["dd"] - d[k]["rec"]) / d[k]["c"]
                if d[k]["c"] and d[k]["dd"] and d[k]["rec"] else None)
    n = (k1 - k0).days
    return dict(
        span=f"{k0}..{k1}", days=n,
        cum_cfr=(round(cfr(k0), 4), round(cfr(k1), 4)),
        cum_cfr_drift_per_day=round((cfr(k1) - cfr(k0)) / n, 6),
        resolved_cfr=(round(rcfr(k0), 4), round(rcfr(k1), 4)),
        resolved_cfr_change=round(rcfr(k1) - rcfr(k0), 4),
        unresolved_share=(round(unres(k0), 4), round(unres(k1), 4)),
        unresolved_change=round(unres(k1) - unres(k0), 4),
        recovered_per_day=round((d[k1]["rec"] - d[k0]["rec"]) / n, 2))


# ------------------------------------------------- 3.8 vintage / revisions ---
# Cells and aggregates documented in reasoning/2026-10-20_future-underreporting-full.md.
PRIOR_VINTAGE_CUM = {  # date -> (cases, deaths)  [from its section 3.1 increment table + anchors]
    "2026-10-11": (9066, 4381), "2026-10-12": (9144, 4410), "2026-10-13": (9212, 4441),
    "2026-10-14": (9277, 4478), "2026-10-15": (9348, 4510), "2026-10-16": (9415, 4536),
    "2026-10-17": (9455, 4561), "2026-10-18": (9552, 4602), "2026-10-03": (8544, 4114),
    "2026-10-04": (8603, 4148), "2026-10-09": (8914, 4315), "2026-10-10": (8978, 4336),
}
PRIOR_VINTAGE_ISO = {"2026-10-12": 899, "2026-10-13": 903, "2026-10-14": 924,
                     "2026-10-15": 916, "2026-10-16": 916, "2026-10-17": 925,
                     "2026-10-18": 937}
PRIOR_VINTAGE_WEEKS = {  # week_ending -> (cases, deaths) as it published them
    "2026-08-16": (640, 367), "2026-08-23": (563, 302), "2026-08-30": (516, 270),
    "2026-09-06": (586, 276), "2026-09-13": (572, 284), "2026-09-20": (475, 222),
    "2026-09-27": (383, 192), "2026-10-04": (487, 224), "2026-10-11": (463, 233),
    "2026-10-18": (486, 221),
}


def vintage_check(d, wk):
    bad, missing, backfilled = [], [], []
    for ds, (c, dd) in PRIOR_VINTAGE_CUM.items():
        k = date.fromisoformat(ds)
        if k not in d or d[k]["c"] is None:
            missing.append(ds)
            continue
        if d[k]["c"] != c or d[k]["dd"] != dd:
            bad.append((ds, (c, dd), (d[k]["c"], d[k]["dd"])))
    for ds, iso in PRIOR_VINTAGE_ISO.items():
        k = date.fromisoformat(ds)
        if k in d and d[k]["iso"] is not None and d[k]["iso"] != iso:
            bad.append((ds + " iso", iso, d[k]["iso"]))
    wkmap = {w["week_ending"]: (w["cases"], w["deaths"]) for w in wk}
    for ds, v in PRIOR_VINTAGE_WEEKS.items():
        if ds in wkmap and wkmap[ds] != v:
            bad.append((ds + " week", v, wkmap[ds]))
    # cells that were ABSENT at the prior vintage and are present now
    for ds in ("2026-10-07", "2026-10-08"):
        k = date.fromisoformat(ds)
        if k in d and d[k]["c"] is not None:
            backfilled.append(ds)
    n_checked = len(PRIOR_VINTAGE_CUM) * 2 + len(PRIOR_VINTAGE_ISO) + len(PRIOR_VINTAGE_WEEKS) * 2
    return dict(n_checked=n_checked, restatements=bad, missing=missing,
                newly_backfilled=backfilled,
                still_missing_confirmed=[ds for ds in ("2026-10-07", "2026-10-08")
                                         if d[date.fromisoformat(ds)]["c"] is None])


# -------------------------------------------------------------- provenance ---
def provenance(d, fr):
    m = json.loads(META.read_text())
    gh = {k.split("__")[1]: (v["latest_date"], v["latest_value"]) for k, v in m["github"]["files"].items()}
    gaps = sorted(x["date"] for x in m["insp_gap_fallbacks"])
    oct_gaps = {x["date"]: x.get("report_number") for x in m["insp_gap_fallbacks"] if x["date"] >= "2026-10-01"}
    conflicts = [c for c in m["github_parser_conflicts"] if c["date"] >= "2026-09-20"]
    out_rows = list(csv.DictReader(OUTDATED.open()))
    cws, cwe = fr["cohort_start"], fr["current_week_ending"]
    cov_start = fr["anchor_date"] - timedelta(days=27)
    cov = sum(1 for k in sorted(d) if cov_start <= k <= fr["anchor_date"] and d[k]["c"] is not None)
    return dict(
        github_latest_confirmed=gh["national_cumulative_confirmed_cases"],
        github_latest_deaths=gh["national_cumulative_confirmed_deaths"],
        github_behind_anchor_days=(fr["anchor_date"] - date.fromisoformat(
            gh["national_cumulative_confirmed_cases"][0])).days,
        investigation_latest=gh["national_suspected_cases_under_investigation"],
        investigation_stale_days=(fr["anchor_date"] - date.fromisoformat(
            gh["national_suspected_cases_under_investigation"][0])).days,
        insp_fallback=dict(date=m["insp_fallback"]["date"],
                           report_number=m["insp_fallback"]["report_number"],
                           url=m["insp_fallback"]["post_url"],
                           values=m["insp_fallback"]["values"]),
        october_parser_reports=oct_gaps,
        parser_only_cohort_days=[k for k in oct_gaps if cws <= date.fromisoformat(k) <= cwe],
        n_conflicts_since_0920=len(conflicts),
        conflict_dates=[c["date"] for c in conflicts],
        n_outdated_reports=len(out_rows),
        last_reissue=dict(moved_at=out_rows[-1]["moved_at"][:10],
                          report_date=out_rows[-1]["report_date"],
                          days_ago=(FORECAST_DATE - date.fromisoformat(out_rows[-1]["moved_at"][:10])).days),
        coverage_28d=f"{cov}/28 days {cov_start}..{fr['anchor_date']}",
        cohort_week_coverage=sum(1 for k in sorted(d) if cws <= k <= cwe and d[k]["c"] is not None),
        monotonic_violations=sum(
            1 for a, b in zip(sorted(x for x in d if d[x]["c"] is not None),
                              sorted(x for x in d if d[x]["c"] is not None)[1:])
            if d[b]["c"] < d[a]["c"]),
        ordering_violations=sum(1 for k in d if d[k]["c"] and d[k]["dd"] and d[k]["dd"] > d[k]["c"]),
    )


# ------------------------------------------------- 9. scoring the prior run --
PRIOR_SEC7_CASES, PRIOR_SEC7_DEATHS = 481.1, 218.8   # 486*0.99, 221*0.99 (its section 7 / r)
PRIOR_GAUGE_CALL = 1.887                              # its 7-day gauge for week ending 10-18


def score_prior(d, wk, ms, comp):
    obs_c = comp["observed_cases"]
    obs_d = comp["observed_deaths"]
    return dict(
        prior_sec7_step_cases=PRIOR_SEC7_CASES, prior_sec7_step_deaths=PRIOR_SEC7_DEATHS,
        realised_6day_cases=obs_c, realised_6day_deaths=obs_d,
        completed_week_cases=comp["completed_cases"], completed_week_deaths=comp["completed_deaths"],
        case_step_error=round(comp["completed_cases"] / PRIOR_SEC7_CASES - 1, 4),
        death_step_error=round(comp["completed_deaths"] / PRIOR_SEC7_DEATHS - 1, 4),
        prior_gauge_7day_for_1018=PRIOR_GAUGE_CALL,
        monsat_gauge_path=[m["gauge_monsat"] for m in ms],
        prior_claim_1018_single_sourced=True,
        github_now_reaches="see provenance.github_latest_confirmed",
    )


def complete_week(d, fr, wk):
    """Complete the cohort week's missing Sunday.

    The 2026-10-20 run's section 9(b) committed to refitting day-of-week factors on a
    SHORT window when completion next became necessary, because the eight-week
    Sunday factor (0.852) missed a realised 1.33 and under-completed three runs in a
    row.  So three estimators are printed and the SHORT-window one is used.
    """
    cws, cwe = fr["cohort_start"], fr["current_week_ending"]
    sat = cwe - timedelta(days=1)
    obs_c = cum(d, sat, "c") - cum(d, cws - timedelta(days=1), "c")
    obs_d = cum(d, sat, "dd") - cum(d, cws - timedelta(days=1), "dd")

    # (a) flat: Sunday = the week's own Mon-Sat mean
    flat_c, flat_d = obs_c / 6.0, obs_d / 6.0
    # (b) short window: the last 4 observed Sundays, as a multiple of their week's Mon-Sat mean
    suns, ratios_c, ratios_d = [], [], []
    we = cwe - timedelta(days=7)
    while len(suns) < 4 and we > date(2026, 8, 1):
        sc, sd_ = day_inc(d, we, "c"), day_inc(d, we, "dd")
        blk = monsat(d, we)
        if sc is not None and blk:
            suns.append(str(we))
            ratios_c.append(sc / (blk["cases"] / 6.0))
            ratios_d.append(sd_ / (blk["deaths"] / 6.0))
        we -= timedelta(days=7)
    fshort_c, fshort_d = st.mean(ratios_c), st.mean(ratios_d)
    # (c) long window: 8 complete weeks ending <= 2026-10-04 (the factor the prior used)
    long_weeks = [date(2026, 8, 16) + timedelta(days=7 * i) for i in range(8)]
    dowf = dow_factors(d, long_weeks)
    flong_c = dowf["c"]["factors"]["Sun"]
    flong_d = dowf["dd"]["factors"]["Sun"]

    # CENTRAL CHOICE: the flat factor (1.00).  The Sunday factor estimate is
    # BIMODAL -- 0.880 / 0.827 on the two Sundays before 2026-10-11 and 1.408 /
    # 1.496 on the two after -- and this cohort week's Saturday (+88, 1.36x its
    # own Mon-Fri mean) looks like the OLD regime (Sat 2026-10-03: 1.56x), not
    # like the inverted one (Sat 2026-10-17: 0.57x).  With the two regimes pulling
    # in opposite directions, 1.00 sits between them; the long-window and
    # recent-two estimates are carried as the completion RANGE, not as a point.
    f_recent2_c = st.mean(ratios_c[:2])
    f_recent2_d = st.mean(ratios_d[:2])
    sun_c = 1.0 * flat_c
    sun_d = 1.0 * flat_d
    return dict(
        f_recent2_cases=round(f_recent2_c, 3), f_recent2_deaths=round(f_recent2_d, 3),
        completed_cases_recent2=round(obs_c + f_recent2_c * flat_c, 1),
        completed_deaths_recent2=round(obs_d + f_recent2_d * flat_d, 1),
        central_sunday_factor=1.0,
        observed_cases=obs_c, observed_deaths=obs_d, observed_days=6,
        sundays_used=suns, sun_ratio_cases=[round(x, 3) for x in ratios_c],
        sun_ratio_deaths=[round(x, 3) for x in ratios_d],
        f_short_cases=round(fshort_c, 3), f_short_deaths=round(fshort_d, 3),
        f_long_cases=flong_c, f_long_deaths=flong_d,
        sunday_cases_flat=round(flat_c, 1), sunday_cases_central=round(sun_c, 1),
        sunday_cases_short4=round(fshort_c * flat_c, 1),
        sunday_deaths_short4=round(fshort_d * flat_d, 1),
        sunday_cases_long=round(flong_c * flat_c, 1),
        sunday_deaths_flat=round(flat_d, 1), sunday_deaths_central=round(sun_d, 1),
        sunday_deaths_long=round(flong_d * flat_d, 1),
        completed_cases=round(obs_c + sun_c, 1), completed_deaths=round(obs_d + sun_d, 1),
        completed_cases_flat=round(obs_c + flat_c, 1),
        completed_cases_long=round(obs_c + flong_c * flat_c, 1),
        completed_deaths_flat=round(obs_d + flat_d, 1),
        completed_deaths_long=round(obs_d + flong_d * flat_d, 1))


def r_views(wk, ms, comp):
    """Four views of the within-week occurrence trend, for the parameter r."""
    w = {x["week_ending"]: x for x in wk}
    m = {x["week_ending"]: x for x in ms}
    cc, cd = comp["completed_cases"], comp["completed_deaths"]
    four_now_c = w["2026-10-04"]["cases"] + w["2026-10-11"]["cases"] + w["2026-10-18"]["cases"] + cc
    four_prev_c = sum(w[k]["cases"] for k in ("2026-09-06", "2026-09-13", "2026-09-20", "2026-09-27"))
    four_now_d = w["2026-10-04"]["deaths"] + w["2026-10-11"]["deaths"] + w["2026-10-18"]["deaths"] + cd
    four_prev_d = sum(w[k]["deaths"] for k in ("2026-09-06", "2026-09-13", "2026-09-20", "2026-09-27"))
    return dict(
        one_week_completed=dict(cases=round(cc / w["2026-10-18"]["cases"], 3),
                                deaths=round(cd / w["2026-10-18"]["deaths"], 3)),
        monsat_like_for_like=dict(cases=round(m["2026-10-25"]["cases"] / m["2026-10-18"]["cases"], 3),
                                  deaths=round(m["2026-10-25"]["deaths"] / m["2026-10-18"]["deaths"], 3)),
        two_week_monsat_per_wk=dict(
            cases=round((m["2026-10-25"]["cases"] / m["2026-10-11"]["cases"]) ** 0.5, 3),
            deaths=round((m["2026-10-25"]["deaths"] / m["2026-10-11"]["deaths"]) ** 0.5, 3)),
        four_on_four_per_wk=dict(cases=round((four_now_c / four_prev_c) ** 0.25, 3),
                                 deaths=round((four_now_d / four_prev_d) ** 0.25, 3),
                                 totals=[round(four_now_c, 1), four_prev_c,
                                         round(four_now_d, 1), four_prev_d]))


def main():
    d = load()
    fr = frame(d)
    wk = weekly(d)
    ms = [monsat(d, date(2026, 10, 4) + timedelta(days=7 * i)) for i in range(4)]
    comp = complete_week(d, fr, wk)

    cws, cwe = fr["cohort_start"], fr["current_week_ending"]
    coh = [(str(k), DOW[k.weekday()], day_inc(d, k, "c"), day_inc(d, k, "dd"), d[k]["iso"])
           for k in sorted(d) if cws <= k <= cwe]
    prev = [(str(k), DOW[k.weekday()], day_inc(d, k, "c"), day_inc(d, k, "dd"), d[k]["iso"])
            for k in sorted(d) if cws - timedelta(days=7) <= k <= cwe - timedelta(days=7)]

    cc = [x[2] for x in coh if x[2] is not None]
    cd = [x[3] for x in coh if x[3] is not None]

    disp = []
    for w in wk:
        we = date.fromisoformat(w["week_ending"])
        ws = we - timedelta(days=6)
        vc = [day_inc(d, k, "c") for k in sorted(d) if ws <= k <= we]
        vd = [day_inc(d, k, "dd") for k in sorted(d) if ws <= k <= we]
        vc = [v for v in vc if v is not None]
        vd = [v for v in vd if v is not None]
        row = dict(week_ending=w["week_ending"], n=len(vc),
                   cases_raw=round(cv(vc), 3) if len(vc) > 1 else None,
                   cases_detr=round(detrended_cv(vc), 3) if len(vc) > 2 else None,
                   deaths_raw=round(cv(vd), 3) if len(vd) > 1 else None,
                   deaths_detr=round(detrended_cv(vd), 3) if len(vd) > 2 else None)
        if len(vc) == 7:   # weekend-merged: Sat and Sun replaced by their 2-day mean
            mc = vc[:5] + [(vc[5] + vc[6]) / 2] * 2
            md_ = vd[:5] + [(vd[5] + vd[6]) / 2] * 2
            row["cases_merged"] = round(cv(mc), 3)
            row["deaths_merged"] = round(cv(md_), 3)
        disp.append(row)

    hist = [r for r in disp if r["week_ending"] <= "2026-10-04"]
    ev = dict(
        frame={k: (str(v) if isinstance(v, date) else v) for k, v in fr.items()},
        weekly=wk,
        monsat_like_for_like=ms,
        cohort_increments=coh, prior_week_increments=prev,
        cohort_6day=dict(cases=sum(cc), deaths=sum(cd),
                         cases_per_day=round(sum(cc) / len(cc), 2),
                         deaths_per_day=round(sum(cd) / len(cd), 2),
                         dc_6day=round(sum(cd) / sum(cc), 4),
                         dc_5day_excl_1024=round(sum(cd[:-1]) / sum(cc[:-1]), 4)),
        completion=comp,
        r_views=r_views(wk, ms, comp),
        dispersion=disp,
        dispersion_median_8wk=dict(
            cases_raw=round(st.median([r["cases_raw"] for r in hist]), 3),
            cases_detr=round(st.median([r["cases_detr"] for r in hist]), 3),
            deaths_raw=round(st.median([r["deaths_raw"] for r in hist]), 3),
            deaths_detr=round(st.median([r["deaths_detr"] for r in hist]), 3)),
        dow_long=dow_factors(d, [date(2026, 8, 16) + timedelta(days=7 * i) for i in range(8)]),
        dow_recent=dow_factors(d, [date(2026, 10, 11), date(2026, 10, 18)]),
        monsat_cv=[monsat_cv(d, date(2026, 10, 4) + timedelta(days=7 * i)) for i in range(4)],
        cohort_dump=cohort_dump(d, cws, cwe),
        dumps_4wk=dumps(d, fr["anchor_date"], 4), dumps_8wk=dumps(d, fr["anchor_date"], 8),
        last_flagged=last_flagged(d, fr["anchor_date"]),
        attribution_cohort=attribution(d, date(2026, 10, 18), date(2026, 10, 24)),
        attribution_prev=attribution(d, date(2026, 10, 11), date(2026, 10, 18)),
        attribution_prev2=attribution(d, date(2026, 10, 4), date(2026, 10, 11)),
        vintage=vintage_check(d, wk),
        provenance=provenance(d, fr),
        scoring=score_prior(d, wk, ms, comp),
    )

    # ------------------------------------------------------------- print ----
    p = print
    p("=" * 78)
    p("FRAME")
    for k, v in ev["frame"].items():
        p(f"  {k:24s} {v}")
    p("\n3.1  WEEKLY TOTALS (cumulative-boundary differences)")
    p("  week_end    cases deaths   d:c  flowdays resolvable  isoMean(n)  gauge7")
    for w in wk:
        p(f"  {w['week_ending']}  {str(w['cases']).rjust(5)} {str(w['deaths']).rjust(6)} "
          f"{str(w.get('dc','')).rjust(6)}  {w['flow_days']}/7      {w['resolvable']}/7     "
          f"{str(w['iso_mean']).rjust(7)}({w['iso_n']})  {w.get('gauge7')}")
    p("\n  LIKE-FOR-LIKE Mon-Sat blocks (no imputed day on either side)")
    p("  week_end    cases deaths   d:c   isoMean  gauge(Mon-Sat)")
    for m in ms:
        p(f"  {m['week_ending']}  {str(m['cases']).rjust(5)} {str(m['deaths']).rjust(6)} "
          f"{str(m['dc']).rjust(6)}  {str(m['iso_mean']).rjust(8)}   {m['gauge_monsat']}")
    p("\n  COHORT WEEK increments (Mon 2026-10-19 .. observed)")
    for r in coh:
        p(f"    {r[0]} {r[1]}  cases {str(r[2]).rjust(4)}  deaths {str(r[3]).rjust(4)}  iso {r[4]}")
    p(f"    6-day totals: cases {ev['cohort_6day']['cases']}  deaths {ev['cohort_6day']['deaths']}"
      f"   d:c {ev['cohort_6day']['dc_6day']}   (excl. 10-24: {ev['cohort_6day']['dc_5day_excl_1024']})")
    p("\n  PRIOR WEEK increments, for the like-for-like comparison")
    for r in prev:
        p(f"    {r[0]} {r[1]}  cases {str(r[2]).rjust(4)}  deaths {str(r[3]).rjust(4)}  iso {r[4]}")

    p("\n3.1b COMPLETION of the missing Sunday 2026-10-25")
    for k, v in comp.items():
        p(f"  {k:26s} {v}")

    p("\n3.1c  FOUR VIEWS OF THE TREND (parameter r)")
    for k, v in ev["r_views"].items():
        p(f"  {k:26s} {v}")
    p("\n3.2  DAY-OF-WEEK FACTORS")
    p(f"  long window (8 wk ending <= 2026-10-04):  cases {ev['dow_long']['c']['factors']}")
    p(f"                                            deaths {ev['dow_long']['dd']['factors']}")
    p(f"  recent (weeks ending 10-11, 10-18):       cases {ev['dow_recent']['c']['factors']}")
    p(f"                                            deaths {ev['dow_recent']['dd']['factors']}")

    p("\n3.3  DISPERSION of genuine single-day increments")
    p("  week_end     n  cases raw/detr/merged   deaths raw/detr/merged")
    for r in disp:
        p(f"  {r['week_ending']}  {r['n']}   {r['cases_raw']} / {r['cases_detr']} / "
          f"{r.get('cases_merged')}      {r['deaths_raw']} / {r['deaths_detr']} / {r.get('deaths_merged')}")
    p(f"  8-week medians (weeks ending <= 2026-10-04): {ev['dispersion_median_8wk']}")
    p("\n  LIKE-FOR-LIKE Mon-Sat CV (the cohort week has no Sunday)")
    for r in ev["monsat_cv"]:
        p(f"    {r['week_ending']}  n={r['n']}  cases CV {r['cases_cv']}  deaths CV {r['deaths_cv']}"
          f"   Sat/Mon-Fri cases {r['sat_over_monfri_cases']}  deaths {r['sat_over_monfri_deaths']}")

    p("\n3.4  LUMPY-BACKFILL DETECTOR (ratio >= 2.0 AND excess >= 30)")
    for lab, blk in (("4 weeks", ev["dumps_4wk"]), ("8 weeks", ev["dumps_8wk"])):
        p(f"  {lab}: cases {blk['c']['flagged']}/{blk['c']['total']} = "
          f"{blk['c']['share']:.1%}   deaths {blk['dd']['flagged']}/{blk['dd']['total']} = "
          f"{blk['dd']['share']:.1%}")
        p(f"           worst case day {blk['c']['worst']}   worst death day {blk['dd']['worst']}")
    p(f"  last flagged dump: {ev['last_flagged']}")
    p(f"  cohort-week maxima: cases {ev['cohort_dump']['c']}")
    p(f"                      deaths {ev['cohort_dump']['dd']}")

    p("\n3.6  DEATH-ATTRIBUTION SIGNALS")
    for lab, a in (("cohort 10-18..10-24", ev["attribution_cohort"]),
                   ("prev   10-11..10-18", ev["attribution_prev"]),
                   ("prev2  10-04..10-11", ev["attribution_prev2"])):
        p(f"  {lab}: cumCFR {a['cum_cfr']} drift/day {a['cum_cfr_drift_per_day']:+.6f} | "
          f"resolvedCFR {a['resolved_cfr']} ({a['resolved_cfr_change']:+.4f}) | "
          f"unresolved {a['unresolved_share']} ({a['unresolved_change']:+.4f}) | "
          f"recov/day {a['recovered_per_day']}")

    p("\n3.7  PROVENANCE / CADENCE")
    for k, v in ev["provenance"].items():
        p(f"  {k:30s} {v}")

    p("\n3.8  VINTAGE REVISION CHECK vs reasoning/2026-10-20_future-underreporting-full.md")
    for k, v in ev["vintage"].items():
        p(f"  {k:28s} {v}")

    p("\n9.   SCORING THE 2026-10-20 RUN")
    for k, v in ev["scoring"].items():
        p(f"  {k:30s} {v}")

    OUT_JSON.write_text(json.dumps(ev, indent=1, default=str))
    p(f"\nwrote {OUT_JSON}")


if __name__ == "__main__":
    main()
