#!/usr/bin/env python3
"""
Late-reporting (backfill) nowcast for the most recent reporting week.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-12-01.

Writes forecasts/future_underreporting/2026-12-01_full.csv (18 rows, DRC only).

=====================================================================
DENOMINATOR
=====================================================================
Every published fraction is a share of the EVENTUALLY-REPORTED cohort: the cases
(by symptom-onset date) and deaths (by date of death) occurring in the cohort week
that WILL eventually be reported as confirmed.  Never-reported events are the
separate underreporting task and are NOT in this denominator -- the (1 - w_never)
factor that runs before 2026-11-24 carried is absent here, as it was in the
2026-11-24 run.  w_never is imported only to reconcile with the pre-2026-11-24
legacy basis and for one context line on the implied counts.

=====================================================================
MODEL  (structure unchanged from 2026-11-24)
=====================================================================
For an event occurring on day i of the cohort week, the delay from occurrence to
FIRST appearance in an INSP sitrep, AMONG EVENTS THAT ARE EVER REPORTED, is

    delay ~ (1 - w_slow) * Gamma(mean mu1, CV c1)      routine detect->confirm->publish
          +      w_slow  * Gamma(mean mu2, CV c2)      retrospective / batch pathway

The report that closes week +k has a data cut at day  cut_k = 6 + 7k - L, with
publication lag L ~ U(LAG_LO, LAG_HI).  Onset days inside the week are weighted by
the within-week occurrence growth r.

    C_k = SUM_i weight_i * F_delay(cut_k - i)

    unreported_this_week      = 1 - C_0
    late_report_fraction(+k)  = C_k - C_{k-1}
    still_unreported(+k)      = 1 - C_k

Every parameter is DRAWN, so the published intervals are genuine delay uncertainty,
not Poisson noise.  The three identities hold EXACTLY on every sample path, so the
published marginal quantiles inherit  still_k non-increasing in k  and
still_k <= unreported_this_week  at every quantile level.

Every judgement call below is a named constant carrying the evidence it rests on.
Evidence arithmetic: reasoning/code/late_reporting_evidence_2026-12-01.py
Write-up:            reasoning/2026-12-01_future-underreporting-full.md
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
EVID_JSON = ROOT / "reasoning/code/_late_evidence_2026-12-01.json"
OUT_CSV = ROOT / "forecasts/future_underreporting/2026-12-01_full.csv"
OUT_JSON = ROOT / "reasoning/code/_late_params_2026-12-01.json"

FORECAST_DATE = date(2026, 12, 1)          # pipeline runtime contract
INFO_CUTOFF = "2026-12-01T01:00Z"          # shared issue time
N_DRAWS = 400_000
SEED = 20261201

# =====================================================================
# JUDGEMENT CALLS  (each argued in reasoning/2026-12-01_future-underreporting-full.md)
# =====================================================================

# Values carried from the 2026-11-24 run, for the attribution block below.
PRIOR = dict(cases=dict(w_slow=0.185, w_slow_sd=0.098, mu1=9.8,
                        mu1_lo90=6.4, mu1_hi90=14.6),
             deaths=dict(w_slow=0.448, w_slow_sd=0.142, mu1=7.1,
                         mu1_lo90=4.3, mu1_hi90=10.8))
PRIOR_R = 1.00
PRIOR_P_CUT = {6: 0.965, 5: 0.035}

# --- the PRE-EPISODE mu1 baseline that the multiplier is applied to -------------
# 8.2 d (cases) / 5.9 d (deaths) is the calibration that stood from the 2026-10-06
# run through the 2026-11-17 run, i.e. the state of the pipeline up to and including
# the week ending 2026-11-15, BEFORE the suspect-pool congestion episode of
# 2026-11-16 .. 2026-11-22.  It is anchored to the published mean-delay benchmarks
# for a mature DRC EVD response (11.0 / 11.6 / 11.9 d; see the write-up section 1.2).
MU1_BASE = dict(cases=8.2, deaths=5.9)

# --- the Little's-law reading, now measured against the PRE-EPISODE week ---------
# The 2026-11-24 run measured the gauge WEEK ON WEEK and got 1.491 (a congesting
# pipeline).  Measuring week on week again would now give 0.562 -- a violent whipsaw
# produced by comparing against the congested week itself.  This run therefore
# measures the CUMULATIVE reading against the same pre-episode reference week that
# MU1_BASE is calibrated to (the week ending 2026-11-15), which is the like-for-like
# question "where is the pipeline now relative to the state 8.2/5.9 describes?".
# Three windows (evidence script section 3.5):
#     Mon-Fri   pool 1180.2 -> 1168.8 (-1.0%),  confirmations 326 -> 368 (+12.9%)
#                                                                   -> 0.877
#     Tue-Fri   pool 1312.5 -> 1170.8 (-10.8%), confirmations 274 -> 299 (+9.1%)
#                                                                   -> 0.817
#     full week pool 1323.3 -> 1180.0 (-10.8%), confirmations 442 -> 480 (+8.6%)
#                                                                   -> 0.821
LITTLE_READINGS = (0.877, 0.817, 0.821)
LITTLE_RATIO = float(np.mean(LITTLE_READINGS))      # 0.838

# Weight HELD at 0.40, the same weight the 2026-11-24 run used on the upward reading.
# Using a different weight in the two directions would be a ratchet, so the weight is
# symmetric and the one new judgement call is the FLOOR below.
LITTLE_WEIGHT = 0.40

# FLOOR on the multiplier.  The unfloored value is 1 + 0.40 * (0.838 - 1) = 0.935,
# which would put mu1 at 7.67 d (cases) / 5.52 d (deaths) -- i.e. a pipeline FASTER
# than it has ever been calibrated in this series, and an implied mean delay below the
# published benchmark band for a mature DRC EVD response.  The floor refuses that on
# one week's reading, for three reasons:
#   (a) part of the throughput rise is MECHANICAL CATCH-UP of the congested week's
#       deficit, not a faster steady state: the cohort week's Thu+Fri runs +27.4%
#       (cases) / +22.0% (deaths) ABOVE its own day-of-week expectation, exactly
#       reversing the -35.2% / -14.6% deficit of the week before.  Catch-up inflates
#       the Little's-law denominator and so depresses the gauge;
#   (b) the pool's one-day fall of -963 on 2026-11-23 (2124 -> 1161) is the largest in
#       the whole series and is unexplained by any confirmation spike (that day's case
#       increment is +69, an ordinary Monday), so the pool LEVEL is not safely
#       comparable across the break;
#   (c) nothing structural improved: ECDC's 26 November update still reports
#       "continuous review and harmonisation", "gaps in epidemiological information
#       and limited follow-up of contacts" and an outbreak "likely larger than
#       reported", and national_suspected_cases_under_investigation -- the only in-repo
#       gauge of testing / case-finding volume -- is 116 days stale, so a
#       testing scale-up cannot be separated from a genuine speed-up.
# The floor is NOT hidden: the lower tail of the mu1 band carries the full unfloored
# reading (8.2 * 0.838 = 6.87 d sits inside the published 6.5-12.5), and the
# sensitivity block prices floor-off explicitly.
MU1_MULT_FLOOR = 1.00
MU1_MULT = max(MU1_MULT_FLOOR, 1.0 + LITTLE_WEIGHT * (LITTLE_RATIO - 1.0))   # 1.000

PARAMS = {
    "cases": dict(
        # mu1 9.8 -> 8.2: the congestion episode that drove the 2026-11-24 rise has
        # CLEARED, and every direct measure of the confirmation channel reverses with
        # the gauge (evidence script 3.3 / 3.5):
        #   * Mon-Fri suspect pool 1864.6 -> 1168.8 (-37.3%) on confirmations
        #     326 -> 330 -> 368, i.e. back to the pre-episode level (1180.2) with
        #     12.9% MORE throughput than the pre-episode week;
        #   * Mon-Fri case dispersion CV 0.380 -> 0.107, the LOWEST of the eight
        #     comparable five-single-day blocks (it was the highest last week);
        #   * the trailing edge flips from -35.2% to +27.4% against the day-of-week
        #     expectation built on the weeks before the episode;
        #   * the cohort week is observed 7/7 and the horizon-0 report (sitrep N199,
        #     2026-11-29) is IN the repository -- no imputed day anywhere.
        # Band 6.5-12.5 (lo/med 0.793, hi/med 1.524), tightened on the lower side and
        # the upper side relative to 6.4-14.6 because the week is fully observed, but
        # deliberately asymmetric: 6.5 carries the full unfloored gauge reading
        # (8.2 * 0.838 = 6.87) and 12.5 carries "the episode has not really cleared"
        # (8.2 * 1.491 = 12.2).
        mu1_med=round(MU1_BASE["cases"] * MU1_MULT, 1), mu1_lo90=6.5, mu1_hi90=12.5,
        c1=0.65,
        # mu2 / c2 HELD for a third run: the evidence this week bears on the LENGTH of
        # the routine pathway and on nothing about the length of the retrospective one,
        # which stays unmeasurable on the permitted evidence.
        mu2_med=24.0, mu2_lo90=15.0, mu2_hi90=36.0, c2=0.50,
        # --- w_slow: weight on the lumpy retrospective pathway ---
        # 0.185 -> 0.175 (-0.010), sd 0.098 -> 0.094.  The 2026-11-24 rise of +0.013
        # was made on a dispersion spike; that spike has gone, so most of it unwinds.
        # FOR the unwind:
        #   * Mon-Fri case dispersion CV 0.380 -> 0.107, the lowest of eight blocks;
        #   * dump detector 0.0% at BOTH 4 and 8 weeks on BOTH metrics; the cohort
        #     week's largest single day (+87, Thu 2026-11-26) has ratio 1.338 and
        #     excess +22, well under the 2.0 / 30 flag;
        #   * THIRD consecutive week with zero new github/parser conflicts (11 in all,
        #     last 2026-11-06);
        #   * EIGHTH consecutive clean vintage step: 36 documented cells and aggregates
        #     from the 2026-11-24 write-up re-checked, 0 restatements, 0 back-fills;
        #   * ECDC's 26 November update (12 021 / 5 904, data to 24 November) matches
        #     the repository EXACTLY at 2026-11-24.
        # AGAINST going all the way back to 0.172:
        #   * the anchor sitrep is a CORRECTED RE-ISSUE for a SECOND consecutive week
        #     (N190 ...corrige..., now N199 "SitRep_N199_29-11-2026_corrige_VF.pdf"),
        #     and that channel is invisible to outdated_INSP_reports.csv (still 5
        #     entries, unchanged for an eighth week, last report_date 59 days back);
        #   * the -963 one-day fall in the suspect pool is the largest in the series
        #     and shows the pipeline moves large blocks that the published cumulative
        #     series never exposes -- which is what w_slow is for.
        w_slow_mean=0.175, w_slow_sd=0.094,
    ),
    "deaths": dict(
        # mu1 7.1 -> 5.9, the same unwind: the pool gauge is a property of the shared
        # pipeline.  The death channel's own trailing edge is +22.0% against its
        # day-of-week expectation and its Mon-Fri dispersion CV falls 0.218 -> 0.115.
        mu1_med=round(MU1_BASE["deaths"] * MU1_MULT, 1), mu1_lo90=4.7, mu1_hi90=9.0,
        c1=0.70,
        mu2_med=20.5, mu2_lo90=13.0, mu2_hi90=31.5, c2=0.55,
        # --- w_slow HELD at 0.448 (sd held at 0.142) for a second run ---
        # CONFIRMING (the retrospective pathway is unchanged in kind):
        #   * the 314-death Ituri harmonisation batch (2026-10-30, sitrep N169: parser
        #     5372 - mirror 5058 = 314 exactly, the mirror value retained) is STILL NOT
        #     ABSORBED at THIRTY days -- the largest single-day death increment anywhere
        #     after 2026-10-30 is still 48 (2026-11-17), and this week's largest is 47.
        #     314 deaths is 1.26 weeks of national death flow (cohort week = 250);
        #   * ECDC, 26 November: data "under continuous review and harmonisation";
        #     "gaps in epidemiological information and limited follow-up of contacts";
        #     the outbreak is "likely larger than reported";  contact follow-up 85.1%
        #     of identified contacts, still short of the 95% threshold;
        #   * the SUNDAY death factor is low for a fourth consecutive week (0.639,
        #     0.944, 0.701, 0.608, 0.696): weekend death reporting is systematically
        #     thin, so death attribution leans on later report days;
        #   * the structural floor is unchanged -- WHO DON622 put most recent deaths in
        #     communities (307 of 482 = 63.7%), and a community death is confirmed
        #     post-mortem and attributed back retrospectively.
        # AGAINST any further RISE (which is why the mean does not move up):
        #   * Mon-Fri death:case retraces 0.552 -> 0.524, back into the middle of its
        #     0.444-0.620 range after two weeks at the top;
        #   * the cumulative-CFR drift decelerates for a second reading
        #     (+0.000286 -> +0.000214 -> +0.000157 per day);
        #   * Mon-Fri death dispersion CV 0.218 -> 0.115;
        #   * unresolved share of confirmed cases still improving (0.2332 -> 0.2315).
        # sd HELD at 0.142: the two readings of the 314 batch remain inseparable on the
        # permitted evidence -- a one-off whole-outbreak Ituri cleaning exercise (little
        # bearing on THIS week's cohort) versus a recurring pathway (full bearing) --
        # and thirty days of non-absorption still does not separate them.
        w_slow_mean=0.448, w_slow_sd=0.142,
    ),
}

# --- within-week occurrence growth r (weekly factor) -------------------------
# Four views (evidence script 3.1c), both weeks now COMPLETE so no imputed day enters
# any of them:
#   one week, complete        cases 480/454 = 1.057   deaths 250/239 = 1.046
#   like-for-like Mon-Fri     cases 368/330 = 1.115   deaths 193/182 = 1.060
#   two weeks Mon-Fri         cases (368/326)^.5 = 1.062  deaths (193/178)^.5 = 1.041
#   four weeks on the previous four, per week   cases 0.987   deaths 0.994
# Case views span 0.987-1.115, mean 1.056.  r moves 1.00 -> 1.04, i.e. BELOW the mean
# of the views, because the Mon-Fri jump is partly report-date CATCH-UP of the
# congested week rather than occurrence growth, and the longest view (4-on-4) is flat
# to falling.  As in every earlier run r is SHARED and CASE-LED: reading the death
# report-date moves as occurrence growth would double-count them against w_slow.
# The band is widened to 0.90-1.20 because the four views disagree more than usual.
R_MED, R_LO90, R_HI90 = 1.04, 0.90, 1.20

# --- report availability -----------------------------------------------------
# Day 0 = Mon 2026-11-23.  INSP publishes daily; the report closing week +k has data
# cut 6 + 7k - L, L ~ U(0.5, 2.0) d.
# For k = 0 THE CLOSING REPORT IS OBSERVED.  anchor_date = 2026-11-29 EQUALS
# current_week_ending: the series carries 2026-11-29 at 12366 / 6082, the metadata's
# insp_fallback block names sitrep N199 dated 2026-11-29, and the github mirror
# reaches 2026-11-29 on all four live columns.  This is the first run of the series in
# which the horizon-0 report needs no bet at all, so P_CUT is degenerate at day 6.
# (The last five runs bet on this at P = 0.93, 0.96, 0.97, 0.975, 0.965 and all five
# resolved correctly; this week it is simply observed.)
P_CUT = {6: 1.0}
LAG_LO, LAG_HI = 0.5, 2.0   # publication lag L ~ U(lo, hi) days, HELD: the lag is
                            # INSP's internal data cut, which the feed cannot show.

# --- weekend completion factors ----------------------------------------------
# NOT USED this week: the cohort week is observed 7/7, so the implied-count block uses
# the raw observed flow with no imputation.  They are re-estimated and recorded for the
# next run, and they are how the 2026-11-24 run's completion call is scored.
# Rule (unchanged from 2026-11-24): 1 + 0.75 * (median of all observations - 1).
SAT_FACTOR = dict(cases=0.930, deaths=0.965)     # medians 0.907 / 0.954 over n = 10
SUN_FACTOR = dict(cases=0.985, deaths=0.910)     # medians 0.980 / 0.880 over n = 10
SAT_RANGE = dict(cases=(0.573, 1.564), deaths=(0.597, 2.042))
SUN_RANGE = dict(cases=(0.667, 1.496), deaths=(0.608, 1.436))

# --- permanent never-captured fraction: IMPORTED, and used ONLY for the legacy-basis
# reconciliation and the context note on the implied counts.  It enters NO published
# value (see the DENOMINATOR note at the top).
WNEVER_SRC_PREFERRED = "2026-12-01_full.csv"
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
    cum = [x for x in cum if x[0] <= FORECAST_DATE]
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
    """Report-date flow in the cohort week; completed only if days are missing."""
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
    evid = json.loads(EVID_JSON.read_text())

    print(f"forecast_date        = {FORECAST_DATE}   (info cutoff {INFO_CUTOFF})")
    print(f"anchor_date          = {frame['anchor_date']} "
          f"({frame['anchor_date'].strftime('%A')})  cases {frame['anchor_cases']}  "
          f"deaths {frame['anchor_deaths']}")
    print(f"current_week_ending  = {frame['current_week_ending']}  "
          f"(cohort {frame['cohort_start']} .. {frame['current_week_ending']}: "
          f"{frame['n_flow_obs']}/7 days of FLOW observed by cumulative differencing)")
    print(f"horizon-0 report OBSERVED (anchor == current_week_ending); "
          f"P(cut day) = {P_CUT}")
    print("horizons             = "
          + "  ".join(f"+{k} {frame['horizons'][k]}" for k in range(1, 5)))
    print(f"Little's-law readings vs the PRE-EPISODE week to 2026-11-15 "
          f"{LITTLE_READINGS} -> ratio {LITTLE_RATIO:.3f}, weight {LITTLE_WEIGHT}, "
          f"floor {MU1_MULT_FLOOR} -> mu1 multiplier {MU1_MULT:.3f} "
          f"(unfloored {1 + LITTLE_WEIGHT * (LITTLE_RATIO - 1):.3f})")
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

    # ------------------- reconciliation with the pre-2026-11-24 legacy basis ----
    print("\n=== Reconciliation with the legacy (w_never-inclusive) basis ===")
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

    # ------------------------------------------------ sensitivity of the headline
    print("\n=== Sensitivity of unreported_this_week (common RNG stream) ===")
    sens = {}
    for label, kw in (("r = 0.90", dict(r_override=0.90)),
                      ("r = 1.04 (published)", dict(r_override=1.04)),
                      ("r = 1.20", dict(r_override=1.20)),
                      ("cut = day 6 (published, observed)", dict(cut0_override=6)),
                      ("cut = day 5 (counterfactual)", dict(cut0_override=5)),
                      ("last run's 0.965/0.035 cut mixture", dict(pcut_override=PRIOR_P_CUT))):
        g = np.random.default_rng(SEED + 7)
        row = {m: float(np.median(run(m, g, verbose=False, **kw)["unrep"]))
               for m in ("cases", "deaths")}
        sens[label] = row
        print(f"  {label:38s} cases {row['cases']:.4f}   deaths {row['deaths']:.4f}")

    # mu1 weight / floor sensitivity: the single biggest judgement call this week
    print("\n=== Sensitivity to the Little's-law weight and the floor (this week's call) ===")
    wsens = {}
    for wgt, floor in ((0.0, 1.00), (0.40, 1.00), (0.40, 0.00), (0.70, 0.00),
                       (1.00, 0.00), (0.40, 1.1963)):
        mult = max(floor, 1.0 + wgt * (LITTLE_RATIO - 1.0))
        g = np.random.default_rng(SEED + 23)
        row = {}
        for metric in ("cases", "deaths"):
            pset = dict(PARAMS[metric], mu1_med=round(MU1_BASE[metric] * mult, 2))
            out = run(metric, g, params=pset, verbose=False)
            row[metric] = (float(np.median(out["unrep"])),
                           float(np.median(out["still"][4])))
        wsens[f"weight={wgt} floor={floor}"] = dict(mult=mult, **row)
        print(f"  weight {wgt:5.3f} floor {floor:5.3f} -> mult {mult:.3f}, mu1 "
              f"{MU1_BASE['cases'] * mult:5.2f} / {MU1_BASE['deaths'] * mult:4.2f} d:  "
              f"cases unrep {row['cases'][0]:.4f} still4 {row['cases'][1]:.4f}   "
              f"deaths unrep {row['deaths'][0]:.4f} still4 {row['deaths'][1]:.4f}")
    print("  (the last line is last week's multiplier 1.196 held, i.e. 'the congestion "
          "episode never cleared')")

    # ------------------------------- attribution of this week's parameter revision
    print("\n=== Attribution of the 2026-11-24 -> 2026-12-01 parameter revision ===")
    attrib = {}
    variants = {
        "published (this run)": {},
        "mu1 held at 2026-11-24": {m: dict(PARAMS[m], mu1_med=PRIOR[m]["mu1"],
                                           mu1_lo90=PRIOR[m]["mu1_lo90"],
                                           mu1_hi90=PRIOR[m]["mu1_hi90"]) for m in PARAMS},
        "w_slow held at 2026-11-24": {m: dict(PARAMS[m], w_slow_mean=PRIOR[m]["w_slow"],
                                              w_slow_sd=PRIOR[m]["w_slow_sd"])
                                      for m in PARAMS},
        "2026-11-24 params entirely": {m: dict(PARAMS[m], mu1_med=PRIOR[m]["mu1"],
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
        out = run(m, g, params=variants["2026-11-24 params entirely"][m],
                  r_override=PRIOR_R, pcut_override=PRIOR_P_CUT, verbose=False)
        row[m] = float(np.median(out["unrep"]))
        lastrun[m] = dict(unrep=row[m], still4=float(np.median(out["still"][4])),
                          late=[float(np.median(out["late"][k])) for k in range(1, 5)])
    attrib["2026-11-24 params + its r + its cut"] = row
    print(f"  {'2026-11-24 params + its r + its cut':34s} cases {row['cases']:.4f} "
          f"({row['cases'] - base_val['cases']:+.4f})   deaths {row['deaths']:.4f} "
          f"({row['deaths'] - base_val['deaths']:+.4f})")
    print("  (that last line is the 2026-11-24 forecast re-run on THIS week's code -- "
          "the exact like-for-like week-on-week move)")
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
              f"no imputation needed")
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
        cohort_flow_days_observed=frame["n_flow_obs"],
        horizons={str(k): str(v) for k, v in frame["horizons"].items()},
        params=PARAMS, mu1_base=MU1_BASE, little_readings=list(LITTLE_READINGS),
        little_ratio=LITTLE_RATIO, little_weight=LITTLE_WEIGHT,
        mu1_mult_floor=MU1_MULT_FLOOR,
        mu1_mult_unfloored=1 + LITTLE_WEIGHT * (LITTLE_RATIO - 1), mu1_mult=MU1_MULT,
        r=[R_MED, R_LO90, R_HI90], p_cut={str(k): v for k, v in P_CUT.items()},
        lag=[LAG_LO, LAG_HI], sat_factor=SAT_FACTOR, sun_factor=SUN_FACTOR,
        wnever_source=src.name, wnever_md5=md5, wnever=wnever,
        n_draws=N_DRAWS, seed=SEED, summary=summary, reconciliation=recon,
        sensitivity=sens, weight_sensitivity=wsens, attribution=attrib, counts=counts,
        evidence_md5=evid["file_md5"],
        csv_md5=hashlib.md5(OUT_CSV.read_bytes()).hexdigest()), indent=1, default=str))
    print(f"\nwrote {OUT_JSON.relative_to(ROOT)}")
    print(f"CSV md5 {hashlib.md5(OUT_CSV.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
