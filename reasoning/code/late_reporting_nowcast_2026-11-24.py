#!/usr/bin/env python3
"""
Late-reporting (backfill) nowcast for the most recent reporting week.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-11-24.

Writes forecasts/future_underreporting/2026-11-24_full.csv (18 rows, DRC only).

=====================================================================
DENOMINATOR -- THE ONE STRUCTURAL CHANGE FROM THE 2026-11-17 RUN
=====================================================================
The task defines the cohort as "cases with symptom onset (deaths with date of death)
in the 7 days ending current_week_ending THAT WILL EVENTUALLY BE REPORTED AS
CONFIRMED", and says still_unreported_+4 is "the share arriving after four weeks
(VERY LATE reports, NOT never-reported ones)".

The 2026-11-17 run (and the runs before it) multiplied every published fraction by
(1 - w_never), i.e. it reported shares of ALL TRUE events, so its still_+4 of 0.471
(cases) was ~93% permanent undercount and only ~0.032 genuine very-late reporting.
That is the other task's quantity.  THIS RUN USES THE DENOMINATOR THE TASK DEFINES:
every fraction below is a share of the EVENTUALLY-REPORTED cohort, and the
(1 - w_never) factor is dropped from the published numbers.

The change is a pure re-expression plus this week's parameter moves, and it is
verifiable: the 2026-11-17 run's own "pipeline-beyond-+4" bridge was 0.032 (cases) /
0.071 (deaths) against (1 - w_never) = 0.560 / 0.716, i.e. 0.057 / 0.099 on THIS
denominator.  The DIAGNOSTICS below print both bases so the 18-run series can be
reconciled; w_never is imported for that reconciliation and for the implied counts'
context only, and enters NO published value.

=====================================================================
MODEL  (unchanged in structure)
=====================================================================
For an event occurring on day i of the cohort week, the delay from occurrence to
FIRST appearance in an INSP sitrep, AMONG EVENTS THAT ARE EVER REPORTED, is

    delay ~ (1 - w_slow) * Gamma(mean mu1, CV c1)      routine detect->confirm->publish
          +      w_slow  * Gamma(mean mu2, CV c2)      retrospective / batch pathway

The report that closes week +k has a data cut at day  cut_k = 6 + 7k - L, with
publication lag L ~ U(LAG_LO, LAG_HI).  Onset days inside the week are weighted by
the within-week occurrence growth r.

    C_k = SUM_i weight_i * F_delay(cut_k - i)          (no w_never factor)

    unreported_this_week      = 1 - C_0
    late_report_fraction(+k)  = C_k - C_{k-1}
    still_unreported(+k)      = 1 - C_k

Every parameter is DRAWN, so the published intervals are genuine delay uncertainty,
not Poisson noise.  The three identities hold EXACTLY on every sample path, so the
published marginal quantiles inherit  still_k non-increasing in k  and
still_k <= unreported_this_week  at every quantile level.

Every judgement call below is a named constant carrying the evidence it rests on.
Evidence arithmetic: reasoning/code/late_reporting_evidence_2026-11-24.py
Write-up:            reasoning/2026-11-24_future-underreporting-full.md
Interpreter:         /usr/bin/python3.13  (numpy 2.5.3, scipy 1.18.1)
"""
import csv
import hashlib
import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"
UNDERREP_DIR = ROOT / "forecasts/underreporting"
EVID_JSON = ROOT / "reasoning/code/_late_evidence_2026-11-24.json"
OUT_CSV = ROOT / "forecasts/future_underreporting/2026-11-24_full.csv"
OUT_JSON = ROOT / "reasoning/code/_late_params_2026-11-24.json"

FORECAST_DATE = date(2026, 11, 24)         # pipeline runtime contract
INFO_CUTOFF = "2026-11-24T01:00Z"          # shared issue time
N_DRAWS = 400_000
SEED = 20261124

# =====================================================================
# JUDGEMENT CALLS  (each argued in reasoning/2026-11-24_future-underreporting-full.md)
# =====================================================================

# Values carried from the 2026-11-17 run, for the attribution block below.
PRIOR = dict(cases=dict(w_slow=0.172, w_slow_sd=0.090, mu1=8.2,
                        mu1_lo90=5.9, mu1_hi90=11.4),
             deaths=dict(w_slow=0.448, w_slow_sd=0.142, mu1=5.9,
                         mu1_lo90=3.4, mu1_hi90=8.9))
PRIOR_R = 0.99
PRIOR_P_CUT = {6: 0.975, 5: 0.025}

# --- the Little's-law multiplier that drives BOTH metrics' mu1 this week -----
# Measured, not chosen (evidence script section 3.5).  Three like-for-like readings of
# (pending-pool ratio) / (confirmation-throughput ratio):
#     Mon-Fri week on week   pool 1180.2 -> 1864.6 (+58.0%), confs 326 -> 330 (+1.2%)
#                                                                  -> 1.561
#     Tue-Fri (drops the anomalous 651 of 2026-11-09)
#                            pool 1312.5 -> 1895.0 (+44.4%), confs 274 -> 258 (-5.8%)
#                                                                  -> 1.533
#     two weeks, per week    pool 1029.5 -> 1864.6, confs 346 -> 330
#                                                                  -> 1.378
LITTLE_READINGS = (1.561, 1.533, 1.378)
LITTLE_RATIO = float(np.mean(LITTLE_READINGS))      # 1.491

# How much of that reading to take.  The 2026-11-17 run took ~1/8 of a 1.40 reading.
# RAISED TO 0.40 because the three things that justified the small weight last week
# have each changed sign or been joined by a confirming reading:
#   (1) SECOND consecutive week, same direction, larger magnitude.  The pool set a new
#       series maximum again (2079 on 2026-11-19 against 1681), +81% in two weeks, on
#       confirmations that are flat (+1.2% Mon-Fri) to falling (-5.8% Tue-Fri).
#   (2) Last week every DIRECT measure of the confirmation channel improved, which is
#       why the move was held to ~1/8.  This week they move WITH the gauge:
#         * Mon-Fri case dispersion CV 0.190 -> 0.425, the HIGHEST of the seven
#           comparable five-single-day blocks (median of the earlier six 0.186);
#         * the trailing edge collapses: Thu+Fri average 41.0 cases/day against the
#           63.3/day the day-of-week factors predict from the week's own mean, a
#           -35.2% shortfall (deaths -14.6%).
#   (3) The cohort-week pool readings are no longer erratic (CV 0.095 against 0.319
#       the week before), so the pool mean is far better determined than last week's.
# NOT RAISED FURTHER because three brakes survive intact:
#   (a) the pool counts SUSPECTS, most of whom are never confirmed; a widening alert
#       net inflates it without lengthening the delay for true cases, and
#       national_suspected_cases_under_investigation -- the only gauge of testing /
#       case-finding volume -- has had no value since 2026-08-04, now 108 days stale,
#       so that confounder is entirely unobservable;
#   (b) one repeated consecutive reading inside the cohort week (1743, 1743) is
#       consistent with a carried-forward cell, so the pool mean is partly stale;
#   (c) the trailing-edge shortfall is measured on exactly the two days nearest the
#       feed edge, so part of it is the feed's OWN right-truncation rather than the
#       confirmation channel's -- which is still evidence of delay, but means the
#       magnitude is not cleanly identified.  Beesley et al. (2022) counsel against
#       chasing an indirectly identified parameter; 0.40 of the reading, with the
#       upper tail of the band opened to carry the full reading, is that counsel here.
LITTLE_WEIGHT = 0.40
MU1_MULT = 1.0 + LITTLE_WEIGHT * (LITTLE_RATIO - 1.0)      # 1.196

PARAMS = {
    "cases": dict(
        # mu1: 8.2 -> 8.2 * MU1_MULT.  Band widened in BOTH directions in log terms:
        # lo/med 0.720 -> 0.653 (the pool move could be alert-net widening alone, in
        # which case mu1 did not move at all or fell), hi/med 1.390 -> 1.490 (the upper
        # tail carries the full 1.561 reading, 8.2 x 1.561 = 12.8 d, with room above).
        mu1_med=round(8.2 * MU1_MULT, 1), mu1_lo90=6.4, mu1_hi90=14.6, c1=0.65,
        # mu2 / c2 HELD: this week's evidence bears on the WEIGHT of the retrospective
        # pathway and on the LENGTH of the routine one, not on the length of the
        # retrospective one, which stays unmeasurable on the permitted evidence.
        mu2_med=24.0, mu2_lo90=15.0, mu2_hi90=36.0, c2=0.50,
        # --- w_slow: weight on the lumpy retrospective pathway ---
        # 0.172 -> 0.185 (+0.013), sd 0.090 -> 0.098.
        # FOR a rise:
        #   * Mon-Fri case dispersion CV 0.425 is the HIGHEST of the seven comparable
        #     blocks and +124% on the week (0.190); the cohort-week maximum day
        #     (+109, Tue 2026-11-17) has ratio 1.758 and excess +47 against its
        #     trailing 7-day median of 62 -- below the 2.0 dump flag, but the largest
        #     single-day ratio the cohort week has shown in this series;
        #   * the ANCHOR SITREP IS ITSELF A CORRECTED RE-ISSUE: the insp_fallback PDF
        #     for N190 / 2026-11-20 is "SitRep_N190_20-11-2026_corrige_VF-1.pdf".
        #     INSP re-issues corrected daily reports, and that channel is NOT in
        #     outdated_INSP_reports.csv (still 5 entries, last moved 46 days before
        #     the anchor), so the repository's re-issue log understates it;
        #   * ECDC's dated update of 19 November 2026 still states that "Data reported
        #     by DRC on confirmed cases and deaths are under continuous review and
        #     harmonisation".
        # AGAINST a larger rise:
        #   * the dump detector is 0.0% at BOTH 4 and 8 weeks on BOTH metrics, and the
        #     last flagged dump in the published series is 2026-07-22, 121 days back;
        #   * ZERO new github/parser conflicts for a second consecutive week;
        #   * SEVENTH consecutive clean vintage step: 54 documented cells and
        #     aggregates re-checked against the 2026-11-17 write-up, 0 restatements,
        #     0 new absences;
        #   * ECDC's 19 November figures (11504 / 5630, data to 16 November) match the
        #     repository EXACTLY at 2026-11-16 -- the one cohort-week day that has any
        #     external corroboration at this cutoff;
        #   * MOST OF THE DISPERSION SIGNAL IS ALREADY PRICED INTO mu1.  The gauge and
        #     the dispersion share one cause (a congested confirmation channel); the
        #     gauge is a LEVEL statistic and goes to mu1, the dispersion is a SHAPE
        #     statistic and gets only a modest share here.  Double-counting it would
        #     move the headline twice on one observation.
        w_slow_mean=0.185, w_slow_sd=0.098,
    ),
    "deaths": dict(
        # mu1: 5.9 -> 5.9 * MU1_MULT.  The pending-pool gauge is shared between the
        # metrics, so the same multiplier applies; the death channel's own trailing-edge
        # shortfall is smaller (-14.6% against the case channel's -35.2%), which is
        # priced into the band rather than the median.
        mu1_med=round(5.9 * MU1_MULT, 1), mu1_lo90=4.3, mu1_hi90=10.8, c1=0.70,
        mu2_med=20.5, mu2_lo90=13.0, mu2_hi90=31.5, c2=0.55,
        # --- w_slow HELD at 0.448 (sd held at 0.142) ---
        # Last week's large move (0.404 -> 0.448) was made on a documented, quantified
        # retrospective batch.  This week CONFIRMS it and adds nothing new in kind, so
        # the disciplined action is a hold, not an extension.
        # CONFIRMING:
        #   * the 314-death Ituri harmonisation batch (2026-10-30, sitrep N169: parser
        #     5372 - mirror 5058 = 314 exactly) is STILL NOT ABSORBED 21 days on -- the
        #     largest single-day death increment anywhere after 2026-10-30 is 48, and
        #     314 is 1.31 weeks of national death flow (complete week to 2026-11-15 =
        #     239).  A large retrospective death-attribution backlog remains pending;
        #   * Mon-Fri death:case HOLDS at 0.552 against 0.546 (two-week pooled 0.549),
        #     at the top of its range rather than retracing;
        #   * the cumulative-CFR drift is positive for a SIXTH consecutive reading and
        #     accelerating: +0.000296/day (week to 2026-11-15) -> +0.000349/day;
        #   * death dispersion rose 0.197 -> 0.244 (6th of 7 comparable blocks);
        #   * the structural floor is unchanged: ECDC's 19 November update puts contact
        #     follow-up at 81.6% of identified contacts in the affected provinces
        #     (83.1% on 16 November) against the 95% threshold, and says there are
        #     "gaps in epidemiological information and limited follow-up of contacts".
        # AGAINST any extension (why the mean does not rise):
        #   * outcome ascertainment IMPROVED again -- resolved-outcome CFR -0.00213,
        #     unresolved share of confirmed cases -0.00525, recoveries up to 26.2/day
        #     (the best Mon-Fri reading since 2026-10-18);
        #   * no NEW batch, no new conflict, detector 0.0%, 7th clean vintage step;
        #   * the death channel is the LESS disrupted of the two this week (-14.6%
        #     trailing-edge shortfall against -35.2%), i.e. the case channel is moving
        #     toward the death channel's slowness, not the other way round.
        # sd HELD at 0.142: the two readings of the batch remain inseparable on the
        # permitted evidence -- a one-off whole-outbreak Ituri cleaning exercise (little
        # bearing on THIS week's cohort) versus a recurring pathway (full bearing) --
        # and 21 days of non-absorption does not separate them.
        w_slow_mean=0.448, w_slow_sd=0.142,
    ),
}

# --- within-week occurrence growth r (weekly factor) -------------------------
# Four views (evidence script 3.1c).  The cohort week is 5/7, so the completed view
# uses the Sat+Sun completion below; the other three use no imputed day at all.
#   one week, completed       cases 461.5/442 = 1.044   deaths 254.4/239 = 1.064
#   like-for-like Mon-Fri     cases 330/326   = 1.012   deaths 182/178   = 1.022
#   two weeks Mon-Fri         cases (330/346)^.5 = 0.977  deaths (182/176)^.5 = 1.017
#   four weeks on the previous four, rate-matched   cases 0.985   deaths 0.998
# Case views span 0.977-1.044, mean 1.005, so r moves 0.99 -> 1.00.  As in every
# earlier run r is SHARED and CASE-LED: reading the death report-date moves as
# occurrence growth would double-count them against w_slow.  The sensitivity block
# shows the whole plausible band is worth well under 0.01 on the headline.
R_MED, R_LO90, R_HI90 = 1.00, 0.87, 1.14

# --- report availability -----------------------------------------------------
# Day 0 = Mon 2026-11-16.  INSP publishes daily; the report closing week +k has data
# cut 6 + 7k - L, L ~ U(0.5, 2.0) d.
# For k = 0: anchor_date (2026-11-20, a FRIDAY) is TWO days before current_week_ending
# (2026-11-22), so the report expected to close the cohort week -- N192 dated
# 2026-11-22 -- is not in the repository, and neither is N191 (2026-11-21).
# FOR the cut being day 6:
#   * sitrep numbering is daily and unbroken on every recorded point from N148 =
#     2026-10-09 to N190 = 2026-11-20: FORTY-THREE consecutive daily reports, every
#     number matching its date offset exactly;
#   * SIX consecutive Sundays are now confirmed published AND ingested (2026-10-11,
#     10-18, 10-25, 11-01, 11-08 and 11-15);
#   * the last four runs made this exact bet at P = 0.93, 0.96, 0.97 and 0.975 and ALL
#     FOUR resolved correctly; the series now carries 2026-11-15 at 11432 / 5593.
# AGAINST, and why P falls from 0.975:
#   * TWO unobserved days instead of one, and the feed itself slipped -- this is only
#     the second FRIDAY anchor of the series (the first since 2026-10-06) and it ends
#     a run of seven consecutive ingested Saturdays;
#   * ECDC, the one independent dated feed, has published nothing after 19 November
#     (data to 16 November) at this cutoff, so days 2-6 of the cohort week have no
#     external corroboration either;
#   * 2026-11-02 (sitrep N172) demonstrably existed and NEVER reached this repository;
#     that row is now 18 days old and has joined 2026-10-07 / 10-08 as a permanent
#     resolution loss.
P_CUT = {6: 0.965, 5: 0.035}              # horizon-0 data-cut day -> probability
LAG_LO, LAG_HI = 0.5, 2.0                 # publication lag L ~ U(lo, hi) days, carried

# --- completion of the cohort week's missing Saturday AND Sunday --------------
# The CSV carries fractions and does not depend on this; it enters only the
# implied-count arithmetic and one of the four r views.
# Saturday factor = Sat increment / that week's Mon-Fri mean;
# Sunday  factor = Sun increment / that week's Mon-Sat mean (the earlier runs' definition).
# Eight observations each (evidence script 3.1b).  The 2026-11-17 run used the shrunk
# MEAN and its Sunday call missed by +27.5% (cases) / +49.8% (deaths), because the mean
# is dragged by three mid-October outliers (1.408 / 1.496 / 1.398).  A leave-one-out
# back-test of the two rules over all four factor sets gives mean 31.9% vs median 31.5%
# mean absolute error -- near-tied, with the median marginally ahead and far more
# robust -- so this run switches to  1 + 0.75 * (median - 1).
SAT_FACTOR = dict(cases=0.981, deaths=0.984)
SUN_FACTOR = dict(cases=1.015, deaths=1.007)
# low/high completions use the full observed span of each metric's own factors
SAT_RANGE = dict(cases=(0.573, 1.564), deaths=(0.597, 2.042))
SUN_RANGE = dict(cases=(0.827, 1.496), deaths=(0.639, 1.436))

# --- permanent never-captured fraction: IMPORTED, and used ONLY for the legacy-basis
# reconciliation and the context note on the implied counts.  It enters NO published
# value in this run (see the DENOMINATOR note at the top).
WNEVER_SRC_PREFERRED = "2026-11-24_full.csv"
WNEVER_SD_INFLATION_PER_WEEK_STALE = 1.15

# =====================================================================


def load_frame():
    """anchor, cohort week and horizon grid, re-derived from the series itself."""
    rows = list(csv.DictReader(DAILY.open()))
    cum = []
    for r in rows:
        c = r["national_cumulative_confirmed_cases"]
        d_ = r["national_cumulative_confirmed_deaths"]
        if c or d_:
            cum.append((date.fromisoformat(r["date"]),
                        int(c) if c else None, int(d_) if d_ else None))
    cum.sort()
    anchor_date = cum[-1][0]
    anchor_cases = [v for _, v, _ in cum if v is not None][-1]
    anchor_deaths = [v for _, _, v in cum if v is not None][-1]
    cwe = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
    assert cwe.weekday() == 6 and cwe <= FORECAST_DATE
    cws = cwe - timedelta(days=6)
    n_flow_obs = max(0, min((anchor_date - cws).days + 1, 7))
    return dict(anchor_date=anchor_date, anchor_cases=anchor_cases,
                anchor_deaths=anchor_deaths, current_week_ending=cwe,
                cohort_start=cws, n_flow_obs=n_flow_obs,
                horizons={k: cwe + timedelta(days=7 * k) for k in range(5)})


def read_wnever_file(src, anchor_date):
    out = {}
    for r in csv.DictReader(src.open()):
        if r["country"] == "DRC" and r["quantity"] == "underreporting_rate":
            stale_days = (anchor_date - date.fromisoformat(r["anchor_date"])).days
            weeks = max(0.0, stale_days / 7.0)
            infl = WNEVER_SD_INFLATION_PER_WEEK_STALE ** weeks
            sd = (float(r["hi90"]) - float(r["lo90"])) / 3.29   # normal-equivalent sd
            out[r["metric"]] = dict(mean=float(r["median"]), sd=sd * infl, raw_sd=sd,
                                    anchor=r["anchor_date"], stale_days=stale_days,
                                    inflation=infl)
    return out


def load_wnever(anchor_date):
    src = UNDERREP_DIR / WNEVER_SRC_PREFERRED
    if not src.exists():
        src = sorted(UNDERREP_DIR.glob("*_full.csv"))[-1]
    md5 = hashlib.md5(src.read_bytes()).hexdigest()
    return src, md5, read_wnever_file(src, anchor_date)


def lognormal_draws(rng, med, lo90, hi90, n):
    s = (np.log(hi90) - np.log(lo90)) / (2 * 1.6448536269514722)
    return np.exp(np.log(med) + s * rng.standard_normal(n))


def beta_draws(rng, mean, sd, n):
    v = sd ** 2
    m = min(max(mean, 1e-6), 1 - 1e-6)
    if v >= m * (1 - m):
        return np.clip(rng.normal(mean, sd, n), 1e-6, 1 - 1e-6)
    k = m * (1 - m) / v - 1
    return rng.beta(m * k, (1 - m) * k, n)


def gamma_cdf(x, mean, cv):
    shape = 1.0 / cv ** 2
    scale = mean * cv ** 2
    return stats.gamma.cdf(np.maximum(x, 0.0), a=shape, scale=scale)


def draw_cut0(rng, n, pcut=None):
    pcut = P_CUT if pcut is None else pcut
    u = rng.random(n)
    days = sorted(pcut, reverse=True)
    out = np.full(n, float(days[-1]))
    acc = 0.0
    for dd in days:
        lo, hi = acc, acc + pcut[dd]
        out[(u >= lo) & (u < hi)] = float(dd)
        acc = hi
    return out


def weekly_pmf(p, r, lag=(LAG_LO + LAG_HI) / 2, nweeks=8, pcut=None):
    """q_j at central parameters: P(first reported in report-week j), ever-reported."""
    cut0 = sum(day * pr for day, pr in (pcut or P_CUT).items())
    w = np.array([r ** (j / 7.0) for j in range(7)])
    w /= w.sum()
    qs, prev = [], 0.0
    for k in range(nweeks):
        cut = (cut0 if k == 0 else 6.0 + 7.0 * k) - lag
        F = ((1 - p["w_slow_mean"]) * gamma_cdf(cut - np.arange(7), p["mu1_med"], p["c1"])
             + p["w_slow_mean"] * gamma_cdf(cut - np.arange(7), p["mu2_med"], p["c2"]))
        c = float((w * F).sum())
        qs.append(c - prev)
        prev = c
    return qs


def run(metric, rng, params=None, r_override=None, cut0_override=None,
        pcut_override=None, verbose=True):
    p = params or PARAMS[metric]
    n = N_DRAWS
    mu1 = lognormal_draws(rng, p["mu1_med"], p["mu1_lo90"], p["mu1_hi90"], n)
    mu2 = lognormal_draws(rng, p["mu2_med"], p["mu2_lo90"], p["mu2_hi90"], n)
    w_slow = beta_draws(rng, p["w_slow_mean"], p["w_slow_sd"], n)
    r = (lognormal_draws(rng, R_MED, R_LO90, R_HI90, n) if r_override is None
         else np.full(n, float(r_override)))
    lag = rng.uniform(LAG_LO, LAG_HI, n)
    cut0_day = (np.full(n, float(cut0_override)) if cut0_override is not None
                else draw_cut0(rng, n, pcut_override))

    i = np.arange(7)[:, None]                 # onset day inside the cohort week
    wts = r[None, :] ** (i / 7.0)
    wts = wts / wts.sum(axis=0, keepdims=True)

    C = np.empty((5, n))
    for k in range(5):
        cut = (cut0_day if k == 0 else np.full(n, 6.0 + 7.0 * k)) - lag
        avail = cut[None, :] - i
        F = ((1.0 - w_slow)[None, :] * gamma_cdf(avail, mu1[None, :], p["c1"])
             + w_slow[None, :] * gamma_cdf(avail, mu2[None, :], p["c2"]))
        C[k] = (wts * F).sum(axis=0)          # <-- NO (1 - w_never) factor
    C = np.maximum.accumulate(C, axis=0)      # pathwise monotone cumulation

    unrep = 1.0 - C[0]
    late = {k: C[k] - C[k - 1] for k in range(1, 5)}
    still = {k: 1.0 - C[k] for k in range(1, 5)}
    md = (1 - w_slow) * mu1 + w_slow * mu2

    if verbose:
        qs = weekly_pmf(p, R_MED)
        print(f"\n--- DRC {metric} ---")
        print(f"  central: mu1={p['mu1_med']} ({p['mu1_lo90']}-{p['mu1_hi90']}) c1={p['c1']}"
              f"  mu2={p['mu2_med']} c2={p['c2']}  w_slow={p['w_slow_mean']} "
              f"(sd {p['w_slow_sd']})  implied mean delay "
              f"{(1 - p['w_slow_mean']) * p['mu1_med'] + p['w_slow_mean'] * p['mu2_med']:.2f} d")
        print(f"  MC mean delay: median {np.median(md):.2f} d  "
              f"90% {np.percentile(md, 5):.2f}-{np.percentile(md, 95):.2f}")
        print("  weekly PMF q_j (ever-reported, central params): "
              + "  ".join(f"q{j}={v:.3f}" for j, v in enumerate(qs)))
        print("  C_k medians: " + "  ".join(f"C{k}={np.median(C[k]):.3f}" for k in range(5)))
    return dict(C=C, unrep=unrep, late=late, still=still, md=md,
                qs=weekly_pmf(p, R_MED))


QLEVELS = [("lo90", 5), ("lo80", 10), ("lo70", 15), ("lo60", 20), ("lo50", 25),
           ("lo40", 30), ("lo30", 35), ("lo20", 40), ("lo10", 45), ("median", 50),
           ("hi10", 55), ("hi20", 60), ("hi30", 65), ("hi40", 70), ("hi50", 75),
           ("hi60", 80), ("hi70", 85), ("hi80", 90), ("hi90", 95)]

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
          "horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,"
          "median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90").split(",")


def qrow(sample):
    q = np.percentile(sample, [lv for _, lv in QLEVELS])
    q = np.clip(q, 0.0, 1.0)
    q = np.maximum.accumulate(q)      # exact ascending order after rounding
    return [f"{v:.3f}" for v in q]


def cohort_flow(frame):
    """Report-date flow in the cohort week, completed for the missing Sat and Sun."""
    rows = {date.fromisoformat(r["date"]): r for r in csv.DictReader(DAILY.open())}
    cwe, cws = frame["current_week_ending"], frame["cohort_start"]
    out = {}
    for metric, col in (("cases", "national_cumulative_confirmed_cases"),
                        ("deaths", "national_cumulative_confirmed_deaths")):
        obs_end = max(k for k in rows if k <= cwe and rows[k][col])
        n_obs = (obs_end - cws).days + 1
        lb = max(k for k in rows if k < cws and rows[k][col])   # left boundary
        obs = int(rows[obs_end][col]) - int(rows[lb][col])

        def complete(sf, uf):
            if n_obs >= 7:
                return obs
            sat = sf * obs / n_obs if n_obs <= 5 else 0.0
            six = obs + sat
            return six + uf * six / 6.0
        out[metric] = dict(
            observed=obs, observed_days=n_obs, obs_end=str(obs_end), left_bound=str(lb),
            completed=complete(SAT_FACTOR[metric], SUN_FACTOR[metric]),
            lo=complete(SAT_RANGE[metric][0], SUN_RANGE[metric][0]),
            hi=complete(SAT_RANGE[metric][1], SUN_RANGE[metric][1]))
    return out


def main():
    rng = np.random.default_rng(SEED)
    frame = load_frame()
    src, md5, wnever = load_wnever(frame["anchor_date"])

    print(f"forecast_date        = {FORECAST_DATE}   (info cutoff {INFO_CUTOFF})")
    print(f"anchor_date          = {frame['anchor_date']} "
          f"({frame['anchor_date'].strftime('%A')})  cases {frame['anchor_cases']}  "
          f"deaths {frame['anchor_deaths']}")
    print(f"current_week_ending  = {frame['current_week_ending']}  "
          f"(cohort {frame['cohort_start']} .. {frame['current_week_ending']}: "
          f"{frame['n_flow_obs']}/7 days of FLOW observed by cumulative differencing)")
    print(f"horizon-0 report NOT observed; P(cut day) = {P_CUT}")
    print("horizons             = "
          + "  ".join(f"+{k} {frame['horizons'][k]}" for k in range(1, 5)))
    print(f"Little's-law readings {LITTLE_READINGS} -> ratio {LITTLE_RATIO:.3f}, "
          f"weight {LITTLE_WEIGHT} -> mu1 multiplier {MU1_MULT:.3f}")
    print(f"draws = {N_DRAWS}  seed = {SEED}  r = {R_MED} (90% {R_LO90}-{R_HI90})")
    print(f"w_never (NOT used in any published value; legacy reconciliation only) from "
          f"forecasts/underreporting/{src.name} md5 {md5}")
    print(f"   its anchor {wnever['cases']['anchor']}, {wnever['cases']['stale_days']} d "
          f"behind this anchor; medians cases {wnever['cases']['mean']:.3f} "
          f"deaths {wnever['deaths']['mean']:.3f}")

    rows, res = [], {}
    for metric in ("cases", "deaths"):
        res[metric] = run(metric, rng)
        base = [str(FORECAST_DATE), str(frame["anchor_date"]),
                str(frame["current_week_ending"]), "DRC", metric]
        rows.append(base + ["unreported_this_week", "0", str(frame["horizons"][0])]
                    + qrow(res[metric]["unrep"]))
        for k in range(1, 5):
            rows.append(base + ["late_report_fraction", f"+{k}", str(frame["horizons"][k])]
                        + qrow(res[metric]["late"][k]))
        for k in range(1, 5):
            rows.append(base + ["still_unreported_fraction", f"+{k}",
                                str(frame["horizons"][k])] + qrow(res[metric]["still"][k]))

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(HEADER)
        w.writerows(rows)
    print(f"\nwrote {OUT_CSV.relative_to(ROOT)}  ({len(rows)} data rows)")

    # ------------------------------- diagnostics, medians and identities ------
    summary = {}
    print("\n=== Published medians (share of the EVENTUALLY-REPORTED cohort) ===")
    for metric in ("cases", "deaths"):
        r_ = res[metric]
        u = float(np.median(r_["unrep"]))
        lt = [float(np.median(r_["late"][k])) for k in range(1, 5)]
        sl = [float(np.median(r_["still"][k])) for k in range(1, 5)]
        print(f"  {metric:6s} unreported_this_week {u:.3f} "
              f"(50% {np.percentile(r_['unrep'], 25):.3f}-{np.percentile(r_['unrep'], 75):.3f}, "
              f"90% {np.percentile(r_['unrep'], 5):.3f}-{np.percentile(r_['unrep'], 95):.3f})")
        print(f"         late  +1..+4 {' '.join(f'{v:.3f}' for v in lt)}")
        print(f"         still +1..+4 {' '.join(f'{v:.3f}' for v in sl)}")
        print(f"         median identity: sum(late)+still_+4 = {sum(lt) + sl[3]:.3f} "
              f"vs unreported {u:.3f}  (gap {sum(lt) + sl[3] - u:+.3f})")
        for k in range(1, 5):
            print(f"           still_+{k} vs unreported - sum(late<=+{k}): "
                  f"{sl[k - 1]:.3f} vs {u - sum(lt[:k]):.3f}  "
                  f"(gap {sl[k - 1] - (u - sum(lt[:k])):+.3f})")
        rec = sum(lt)
        print(f"         recoverable within 4 weeks (sum late +1..+4) = {rec:.3f}; "
              f"of it, {100 * sum(lt[:2]) / rec:.0f}% arrives within two weeks")
        print(f"         very-late share (still_+4) = {sl[3]:.3f}")
        summary[metric] = dict(unreported=u, late=lt, still=sl, recoverable=rec,
                               mean_delay_median=float(np.median(r_["md"])),
                               mean_delay_lo90=float(np.percentile(r_["md"], 5)),
                               mean_delay_hi90=float(np.percentile(r_["md"], 95)),
                               q=r_["qs"],
                               C_med=[float(np.median(r_["C"][k])) for k in range(5)],
                               unrep_lo90=float(np.percentile(r_["unrep"], 5)),
                               unrep_hi90=float(np.percentile(r_["unrep"], 95)),
                               unrep_lo50=float(np.percentile(r_["unrep"], 25)),
                               unrep_hi50=float(np.percentile(r_["unrep"], 75)))

    # ------------------- reconciliation with the 17-run legacy (w_never) basis ---
    print("\n=== Reconciliation with the legacy (w_never-inclusive) basis ===")
    print("    legacy_x = x * (1 - w_never) for C_k, i.e. legacy still_+4 = "
          "w_never + (1 - w_never) * still_+4 here")
    recon = {}
    for metric in ("cases", "deaths"):
        wn = wnever[metric]["mean"]
        s = summary[metric]
        leg_u = 1 - (1 - s["unreported"]) * (1 - wn)
        leg_s4 = wn + (1 - wn) * s["still"][3]
        leg_late = [(1 - wn) * v for v in s["late"]]
        recon[metric] = dict(w_never=wn, legacy_unreported=leg_u, legacy_still4=leg_s4,
                             legacy_late=leg_late)
        print(f"  {metric:6s} w_never {wn:.3f}:  this run on the LEGACY basis would be "
              f"unreported {leg_u:.3f}, still_+4 {leg_s4:.3f}, "
              f"late +1..+4 {' '.join(f'{v:.3f}' for v in leg_late)}")
    print("  cross-check -- the 2026-11-17 run's own 'pipeline-beyond-+4' bridge, "
          "re-expressed on THIS denominator (approximate: its bridge was taken at "
          "MEDIANS of a right-skewed Beta, so it is a sanity check, not an identity; "
          "the exact like-for-like comparison is the attribution block below):")
    print("    cases  0.032 / (1 - 0.440) = 0.057   vs this run's still_+4 "
          f"{summary['cases']['still'][3]:.3f}")
    print("    deaths 0.071 / (1 - 0.284) = 0.099   vs this run's still_+4 "
          f"{summary['deaths']['still'][3]:.3f}")

    # ------------------------------------------------ sensitivity of the headline
    print("\n=== Sensitivity of unreported_this_week (common RNG stream) ===")
    sens = {}
    for label, kw in (("r = 0.87", dict(r_override=0.87)),
                      ("r = 1.00 (published)", dict(r_override=1.00)),
                      ("r = 1.14", dict(r_override=1.14)),
                      ("cut = day 6 with certainty", dict(cut0_override=6)),
                      ("cut = day 5 with certainty", dict(cut0_override=5)),
                      ("published 0.965/0.035 cut mixture", dict(pcut_override=P_CUT)),
                      ("last run's 0.975/0.025 mixture", dict(pcut_override=PRIOR_P_CUT))):
        g = np.random.default_rng(SEED + 7)
        row = {m: float(np.median(run(m, g, verbose=False, **kw)["unrep"]))
               for m in ("cases", "deaths")}
        sens[label] = row
        print(f"  {label:38s} cases {row['cases']:.4f}   deaths {row['deaths']:.4f}")
    # mu1 weight sensitivity: the single biggest judgement call this week
    print("\n=== Sensitivity to the Little's-law weight (the week's main call) ===")
    wsens = {}
    for wgt in (0.0, 0.125, 0.25, 0.40, 0.60, 1.0):
        mult = 1.0 + wgt * (LITTLE_RATIO - 1.0)
        g = np.random.default_rng(SEED + 23)
        row = {}
        for metric in ("cases", "deaths"):
            pset = dict(PARAMS[metric], mu1_med=round(PRIOR[metric]["mu1"] * mult, 2))
            out = run(metric, g, params=pset, verbose=False)
            row[metric] = (float(np.median(out["unrep"])),
                           float(np.median(out["still"][4])))
        wsens[f"{wgt}"] = row
        print(f"  weight {wgt:5.3f} -> mu1 {PRIOR['cases']['mu1'] * mult:5.2f} / "
              f"{PRIOR['deaths']['mu1'] * mult:4.2f} d:  cases unrep "
              f"{row['cases'][0]:.4f} still4 {row['cases'][1]:.4f}   deaths unrep "
              f"{row['deaths'][0]:.4f} still4 {row['deaths'][1]:.4f}")

    # ------------------------------- attribution of this week's parameter revision
    print("\n=== Attribution of the 2026-11-17 -> 2026-11-24 parameter revision ===")
    attrib = {}
    variants = {
        "published (this run)": {},
        "mu1 held at 2026-11-17": {m: dict(PARAMS[m], mu1_med=PRIOR[m]["mu1"],
                                           mu1_lo90=PRIOR[m]["mu1_lo90"],
                                           mu1_hi90=PRIOR[m]["mu1_hi90"]) for m in PARAMS},
        "w_slow held at 2026-11-17": {m: dict(PARAMS[m], w_slow_mean=PRIOR[m]["w_slow"],
                                              w_slow_sd=PRIOR[m]["w_slow_sd"])
                                      for m in PARAMS},
        "2026-11-17 params entirely": {m: dict(PARAMS[m], mu1_med=PRIOR[m]["mu1"],
                                               mu1_lo90=PRIOR[m]["mu1_lo90"],
                                               mu1_hi90=PRIOR[m]["mu1_hi90"],
                                               w_slow_mean=PRIOR[m]["w_slow"],
                                               w_slow_sd=PRIOR[m]["w_slow_sd"])
                                       for m in PARAMS},
    }
    base_val = {}
    for label, pset in variants.items():
        g = np.random.default_rng(SEED + 13)
        row = {m: float(np.median(run(m, g, params=pset.get(m), verbose=False)["unrep"]))
               for m in ("cases", "deaths")}
        attrib[label] = row
        if label == "published (this run)":
            base_val = row
        print(f"  {label:34s} cases {row['cases']:.4f} "
              f"({row['cases'] - base_val['cases']:+.4f})   deaths {row['deaths']:.4f} "
              f"({row['deaths'] - base_val['deaths']:+.4f})")
    g = np.random.default_rng(SEED + 13)
    row, lastrun = {}, {}
    for m in ("cases", "deaths"):
        out = run(m, g, params=variants["2026-11-17 params entirely"][m],
                  r_override=PRIOR_R, pcut_override=PRIOR_P_CUT, verbose=False)
        row[m] = float(np.median(out["unrep"]))
        lastrun[m] = dict(unrep=row[m], still4=float(np.median(out["still"][4])),
                          late=[float(np.median(out["late"][k])) for k in range(1, 5)])
    attrib["2026-11-17 params + its r + its cut"] = row
    print(f"  {'2026-11-17 params + its r + its cut':34s} cases {row['cases']:.4f} "
          f"({row['cases'] - base_val['cases']:+.4f})   deaths {row['deaths']:.4f} "
          f"({row['deaths'] - base_val['deaths']:+.4f})")
    print("  (that last line is the 2026-11-17 forecast RE-EXPRESSED on THIS "
          "denominator -- the exact like-for-like week-on-week move)")
    print("\n  Full like-for-like week-on-week table (same denominator, same code):")
    for m in ("cases", "deaths"):
        lr, cur = lastrun[m], summary[m]
        print(f"    {m:6s} unreported  {lr['unrep']:.3f} -> {cur['unreported']:.3f}  "
              f"({cur['unreported'] - lr['unrep']:+.3f})")
        print(f"           still_+4    {lr['still4']:.3f} -> {cur['still'][3]:.3f}  "
              f"({cur['still'][3] - lr['still4']:+.3f})")
        print(f"           late +1..+4 "
              + " ".join(f"{a:.3f}->{b:.3f}" for a, b in zip(lr["late"], cur["late"])))
    attrib["last_run_like_for_like"] = lastrun

    # -------------------------------------------------------- implied counts ----
    print("\n=== Implied counts (context only; the CSV carries fractions) ===")
    flow = cohort_flow(frame)
    counts = {}
    for metric in ("cases", "deaths"):
        f = flow[metric]
        qs = res[metric]["qs"]
        M = sum(qs[k] * R_MED ** (-k) for k in range(len(qs)))
        n_ever = f["completed"] / M          # EVENTUALLY-REPORTED cohort size
        lt = summary[metric]["late"]
        counts[metric] = dict(
            observed=f["observed"], observed_days=f["observed_days"],
            completed=f["completed"], completed_lo=f["lo"], completed_hi=f["hi"],
            M=M, n_ever=n_ever,
            on_time=n_ever * summary[metric]["C_med"][0],
            late=[n_ever * v for v in lt],
            still4=n_ever * summary[metric]["still"][3],
            n_true_context=n_ever / (1 - wnever[metric]["mean"]))
        c = counts[metric]
        print(f"  {metric:6s} report-date flow {f['observed']} over {f['observed_days']} d "
              f"(left boundary {f['left_bound']}, last observed {f['obs_end']}); "
              f"completed {f['completed']:.1f} (range {f['lo']:.1f}-{f['hi']:.1f})")
        print(f"         M = sum q_k r^-k = {M:.3f};  implied EVENTUALLY-REPORTED cohort "
              f"N ~ {n_ever:.0f}")
        print(f"         on time ~{c['on_time']:.0f}; late +1..+4 ~"
              f"{' / '.join(f'{v:.0f}' for v in c['late'])} (total {sum(c['late']):.0f}); "
              f"still missing after +4 ~{c['still4']:.0f}")
        print(f"         [context, not published] dividing by (1 - w_never) gives a TRUE "
              f"cohort of ~{c['n_true_context']:.0f}")

    OUT_JSON.write_text(json.dumps(dict(
        forecast_date=str(FORECAST_DATE), info_cutoff=INFO_CUTOFF,
        denominator="eventually-reported cohort (NO w_never factor)",
        anchor_date=str(frame["anchor_date"]), anchor_cases=frame["anchor_cases"],
        anchor_deaths=frame["anchor_deaths"],
        current_week_ending=str(frame["current_week_ending"]),
        horizons={str(k): str(v) for k, v in frame["horizons"].items()},
        params=PARAMS, little_readings=list(LITTLE_READINGS),
        little_ratio=LITTLE_RATIO, little_weight=LITTLE_WEIGHT, mu1_mult=MU1_MULT,
        r=[R_MED, R_LO90, R_HI90], p_cut={str(k): v for k, v in P_CUT.items()},
        lag=[LAG_LO, LAG_HI], sat_factor=SAT_FACTOR, sun_factor=SUN_FACTOR,
        wnever_source=src.name, wnever_md5=md5, wnever=wnever,
        n_draws=N_DRAWS, seed=SEED, summary=summary, reconciliation=recon,
        sensitivity=sens, weight_sensitivity=wsens, attribution=attrib, counts=counts,
        csv_md5=hashlib.md5(OUT_CSV.read_bytes()).hexdigest()), indent=1, default=str))
    print(f"\nwrote {OUT_JSON.relative_to(ROOT)}")
    print(f"CSV md5 {hashlib.md5(OUT_CSV.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
