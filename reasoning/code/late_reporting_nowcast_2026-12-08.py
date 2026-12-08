#!/usr/bin/env python3
"""
Late-reporting (backfill) nowcast for the most recent reporting week.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-12-08.

Writes forecasts/future_underreporting/2026-12-08_full.csv (18 rows, DRC only).

=====================================================================
DENOMINATOR
=====================================================================
Every published fraction is a share of the EVENTUALLY-REPORTED cohort: the cases
(by symptom-onset date) and deaths (by date of death) occurring in the cohort week
that WILL eventually be reported as confirmed.  Never-reported events are the
separate underreporting task and are NOT in this denominator -- the (1 - w_never)
factor that runs before 2026-11-24 carried is absent here, as it was in the
2026-11-24 and 2026-12-01 runs.  w_never is imported only to reconcile with the
pre-2026-11-24 legacy basis and for one context line on the implied counts.

=====================================================================
FRAME THIS WEEK -- the anchor is a SATURDAY
=====================================================================
forecast_date = 2026-12-08 (Tuesday).  current_week_ending = 2026-12-06, the latest
Sunday on or before forecast_date, so the cohort week is Mon 2026-11-30 -> Sun
2026-12-06 and the horizon grid is 12-13 / 12-20 / 12-27 / 2027-01-03.
anchor_date = 2026-12-05 is a SATURDAY: the cumulative counter spans Sun 2026-11-29
-> Sat 2026-12-05, i.e. 6 of the 7 cohort days of flow are observed and the cohort
SUNDAY is not in the data.  Two consequences, both handled explicitly:
  (1) the report that closes the cohort week (dated 2026-12-06) is NOT observed, so
      the horizon-0 cut returns to a BET -- P_CUT below, as in every run before
      2026-12-01;
  (2) the implied-count block must complete the week with the Sunday factor.  That
      block is CONTEXT ONLY; it enters no published fraction.

=====================================================================
MODEL  (structure unchanged from 2026-11-24 / 2026-12-01)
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

C is cumulated pathwise with np.maximum.accumulate, so the identities hold EXACTLY
on every sample path; the published columns are the marginal quantiles.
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
EVID_JSON = ROOT / "reasoning/code/_late_evidence_2026-12-08.json"
OUT_CSV = ROOT / "forecasts/future_underreporting/2026-12-08_full.csv"
OUT_JSON = ROOT / "reasoning/code/_late_params_2026-12-08.json"

FORECAST_DATE = date(2026, 12, 8)          # pipeline runtime contract
INFO_CUTOFF = "2026-12-08T01:00Z"          # shared issue time
N_DRAWS = 400_000
SEED = 20261208

# =====================================================================
# JUDGEMENT CALLS  (each argued in reasoning/2026-12-08_future-underreporting-full.md)
# =====================================================================

# Values carried from the 2026-12-01 run, for the attribution block below.
PRIOR = dict(cases=dict(w_slow=0.175, w_slow_sd=0.094, mu1=8.2,
                        mu1_lo90=6.5, mu1_hi90=12.5),
             deaths=dict(w_slow=0.448, w_slow_sd=0.142, mu1=5.9,
                         mu1_lo90=4.7, mu1_hi90=9.0))
PRIOR_R = 1.04
PRIOR_P_CUT = {6: 1.0}          # the 2026-12-01 run OBSERVED its closing report

# --- the PRE-EPISODE mu1 baseline that the multiplier is applied to -------------
# 8.2 d (cases) / 5.9 d (deaths) is the calibration that stood from the 2026-10-06
# run through the 2026-11-17 run and was RESTORED by the 2026-12-01 run: the state of
# the pipeline up to and including the week ending 2026-11-15, before the suspect-pool
# congestion episode of 2026-11-16 .. 2026-11-22.  It is anchored to the published
# mean-delay benchmarks for a mature DRC EVD response (11.0 / 11.6 / 11.9 d).
MU1_BASE = dict(cases=8.2, deaths=5.9)

# --- the Little's-law reading, measured against the SAME pre-episode week --------
# Three windows (evidence script section 3.5), all against the week ending
# 2026-11-15, the state MU1_BASE is calibrated to:
#   Mon-Fri   pool 1180.2 -> 1165.2  (-1.3%),  confirmations 326 -> 302 (-7.4%)
#                                                                   -> 1.066
#   Tue-Fri   pool 1312.5 -> 1157.2 (-11.8%),  confirmations 274 -> 242 (-11.7%)
#                                                                   -> 0.998
#   Mon-Sat   pool 1263.7 -> 1140.8  (-9.7%),  confirmations 386 -> 392 (+1.6%)
#                                                                   -> 0.889
# The full-week window of earlier runs becomes Mon-Sat this week, because the cohort
# Sunday is not observed; the base week is taken on the SAME Mon-Sat block, so the
# comparison stays like-for-like.
LITTLE_READINGS = (1.066, 0.998, 0.889)
LITTLE_RATIO = float(np.mean(LITTLE_READINGS))      # 0.984

# Weight HELD at 0.40 for a third run -- symmetric in both directions, so it can
# neither ratchet the delay up nor talk it down.
LITTLE_WEIGHT = 0.40

# FLOOR on the multiplier, HELD at 1.00 (introduced 2026-12-01).  This week it is
# almost exactly non-binding: the unfloored value is 1 + 0.40 * (0.984 - 1) = 0.994,
# worth under 0.001 on the headline (priced in the weight/floor sensitivity block).
# Holding it costs almost nothing and keeps the rule stable; and the gauge's own
# windows disagree far more than last week (0.889 .. 1.066, spread 0.177 against
# 0.060), so no window deserves to drive mu1 on its own.
MU1_MULT_FLOOR = 1.00
MU1_MULT = max(MU1_MULT_FLOOR, 1.0 + LITTLE_WEIGHT * (LITTLE_RATIO - 1.0))   # 1.000

PARAMS = {
    "cases": dict(
        # mu1 HELD at 8.2 d.  The congestion gauge has gone quiet: the mean of the
        # three pre-episode windows is 0.984, i.e. the confirmation pipeline is within
        # 2% of the state 8.2 d describes.  Supporting direct measures:
        #   * Mon-Fri case dispersion CV 0.107 -> 0.096, the LOWEST of the nine
        #     comparable five-single-day blocks;
        #   * the suspect pool drains smoothly inside the week (1197 -> 1019, -14.9%,
        #     CV 0.068) with NO block movement: the largest one-day fall inside the
        #     cohort week is -77, against -963 two weeks ago;
        #   * no trailing-edge deficit at the feed edge: Thu+Fri run -3.7% / -8.0%
        #     against the day-of-week expectation and the ANCHOR Saturday runs
        #     +33.4% / +31.2% ABOVE it -- the opposite sign to right-truncation.
        # Band widened from 6.5-12.5 to 6.4-12.8 for two reasons that both belong to
        # mu1 rather than to any other parameter: the three gauge windows disagree by
        # 0.177 (0.889 .. 1.066) against 0.060 last week, and the two week-on-week
        # windows read 1.068 (Mon-Sat) and 1.215 (Mon-Fri) because last week's
        # throughput base was itself inflated by catch-up.  6.4 carries the Mon-Sat
        # gauge taken at full weight (8.2 * 0.889 = 7.29) with margin; 12.8 carries
        # the Mon-Fri week-on-week reading at full weight (8.2 * 1.215 = 9.96) plus
        # the deterioration in contact follow-up noted by ECDC on 3 December
        # (85.1% -> 81.2%).
        mu1_med=round(MU1_BASE["cases"] * MU1_MULT, 1), mu1_lo90=6.4, mu1_hi90=12.8,
        c1=0.65,
        # mu2 / c2 HELD for a fourth run: this week's evidence bears on the WEIGHT of
        # the retrospective pathway (deaths) and on nothing about its LENGTH, which
        # stays unmeasurable on the permitted evidence.
        mu2_med=24.0, mu2_lo90=15.0, mu2_hi90=36.0, c2=0.50,
        # --- w_slow: weight on the lumpy retrospective pathway ---
        # 0.175 -> 0.172, sd 0.094 -> 0.092.  This completes the unwind of the
        # 2026-11-24 dispersion-spike rise (0.172 -> 0.185 -> 0.175 -> 0.172).
        # FOR the last step down:
        #   * Mon-Fri case dispersion CV 0.096, the lowest of NINE blocks;
        #   * dump detector 0.0% at BOTH 4 and 8 weeks on BOTH metrics;
        #   * FOURTH consecutive week with zero new github/parser conflicts (11 in
        #     all, last 2026-11-06);
        #   * NINTH consecutive clean vintage step: 48 documented cells and aggregates
        #     from the 2026-12-01 write-up re-checked, 0 restatements, 0 back-fills;
        #   * ECDC's 3 December update (12 484 / 6 162, data up to 1 December) matches
        #     the repository EXACTLY at 2026-12-01;
        #   * the suspect pool now moves smoothly: largest one-day fall inside the
        #     cohort week -77, against the -963 of 2026-11-23 that held w_slow up.
        # AGAINST cutting further:
        #   * the cohort week's largest single day, Sat 2026-12-05 +90, PASSES the
        #     excess leg of the dump test (+30 over a trailing median of 60) while
        #     failing the ratio leg (1.500 < 2.0).  Six earlier days did the same
        #     (2026-07-06, 07-25, 07-27, 08-11, 10-03, 11-17), so the pattern is
        #     recurring and benign -- but it is why w_slow stops at the pre-episode
        #     baseline rather than going below it;
        #   * the anchor sitrep is a CORRECTED RE-ISSUE for a THIRD consecutive week
        #     (N190, N199, now "SitRep_N205_05-12-2026_corrige_VF.pdf"), a channel
        #     invisible to outdated_INSP_reports.csv (still 5 entries, unchanged for a
        #     NINTH week, last report_date 65 days before the anchor).
        w_slow_mean=0.172, w_slow_sd=0.092,
    ),
    "deaths": dict(
        # mu1 HELD at 5.9 d with the shared gauge.  The death channel's own routine
        # measures are quiet to mildly adverse: Mon-Fri dispersion CV 0.115 -> 0.153
        # (mid-range of nine blocks), Thu+Fri +2.0% / +0.2% against the day-of-week
        # expectation, the anchor Saturday -4.9% / -6.3%.
        mu1_med=round(MU1_BASE["deaths"] * MU1_MULT, 1), mu1_lo90=4.6, mu1_hi90=9.2,
        c1=0.70,
        mu2_med=20.5, mu2_lo90=13.0, mu2_hi90=31.5, c2=0.55,
        # --- w_slow RAISED 0.448 -> 0.475 (+0.027), sd 0.142 -> 0.152 ---
        # This is the week's one substantive parameter move, and it is made on a
        # signal that sits OUTSIDE the entire observed range rather than inside it:
        #   * Mon-Sat death:case 0.638 -- the HIGHEST of the ten comparable Mon-Sat
        #     blocks, 0.058 above the previous maximum (0.580, wk to 2026-10-25) and
        #     0.119 above last week (0.519).  Mon-Fri d:c 0.685 is likewise outside
        #     the whole 0.444-0.620 Mon-Fri range;
        #   * Mon-Sat deaths 250, +17.4% above the previous four weeks' Mon-Sat mean
        #     (213.0), while Mon-Sat CASES are -1.7% against their own previous-four
        #     mean (392 vs 398.8).  Holding the previous week's d:c the cohort's 392
        #     cases imply 203.4 deaths: an excess of +46.6 in six days (+40.4 at the
        #     previous four weeks' mean d:c);
        #   * cumulative-CFR drift +0.000671/day, the largest of the eight readings in
        #     the series table and 2.4x the next largest (+0.000486);
        #   * the 314-death Ituri harmonisation batch (2026-10-30, sitrep N169: parser
        #     5372 - mirror 5058 = 314 exactly, the mirror value retained) is STILL not
        #     absorbed as a lump at THIRTY-SIX days -- the largest single-day death
        #     increment after 2026-10-30 is 49 (2026-12-03) and the dump detector is
        #     0.0% -- which is precisely what a heavy retrospective pathway delivered
        #     as a DRIP rather than a DUMP looks like;
        #   * ECDC, 3 December 2026: contact follow-up has fallen to 81.2% of
        #     identified contacts, from 85.1% on 26 November, against a 95% threshold;
        #     data remain "under continuous review and harmonisation" and the outbreak
        #     is "likely larger than currently reported" because of "gaps in
        #     epidemiological information and limited follow-up of contacts".  Weaker
        #     contact follow-up means more deaths outside known chains, which are
        #     confirmed post-mortem and attributed back retrospectively.
        # WHY THE WEIGHT AND NOT THE LENGTH.  The same week shows a broad
        # outcome-ascertainment CATCH-UP -- recoveries Mon-Fri 28.8/day (highest of the
        # ten blocks), the unresolved share falling 0.2319 -> 0.2218 (its largest
        # weekly fall in the table) and the resolved-outcome CFR easing 0.6400 ->
        # 0.6378.  A catch-up delivers retrospective mass SOONER, so mu2 is held at
        # 20.5 d rather than lengthened; what the evidence moves is how much mass
        # travels that pathway.
        # SIZE.  +0.027 is about twice the typical step in this series (+/-0.010 to
        # 0.013).  It is taken because the d:c signal is outside the observed range
        # rather than inside it, and it is deliberately NOT taken to the full implied
        # excess: +46.6 deaths on a 250-death six-day block is ~19% of the block, which
        # at face value would justify a far larger move.
        # sd 0.142 -> 0.152: the permitted evidence cannot separate "retrospective
        # attribution of OLDER deaths arriving now" from "a genuine rise in mortality
        # among THIS week's confirmed cases"; both produce a high d:c and a steep CFR
        # drift, and only the first belongs in w_slow.  The extra width carries that.
        w_slow_mean=0.475, w_slow_sd=0.152,
    ),
}

# --- within-week occurrence growth r (weekly factor) -------------------------
# Five views (evidence script 3.1c).  The cohort week is 6/7, so the like-for-like
# complete-block view is Mon-Sat, not the full week:
#   Mon-Sat like-for-like   cases 392/432 = 0.907    deaths 250/224 = 1.116
#   Mon-Fri like-for-like   cases 302/368 = 0.821    deaths 207/193 = 1.073
#   two weeks Mon-Sat       cases (392/386)^.5 = 1.004   deaths 1.073
#   Mon-Sat vs the previous FOUR Mon-Sat blocks' mean   cases 0.983  deaths 1.174
#   four complete weeks on the previous four, per week  cases 0.987  deaths 0.994
# The two week-on-week views (0.907, 0.821) both measure against the week ending
# 2026-11-29, whose throughput was itself inflated by catch-up of the congested week
# (+27.4% trailing edge) -- the mirror image of last week's problem, and the reason
# r is NOT set at their average.  The three views with a longer or wider base average
# 0.991.  r is set at 0.97, between the two groups and leaning to the longer base,
# moving 1.04 -> 0.97.  Band 0.86-1.09 because the five views span 0.821-1.004.
# As in every earlier run r is SHARED and CASE-LED.  That matters more than usual this
# week: the death views read 0.994-1.174, but reading the death report-date surge as
# occurrence growth would double-count it against the w_slow rise above.
R_MED, R_LO90, R_HI90 = 0.97, 0.86, 1.09

# --- report availability -----------------------------------------------------
# Day 0 = Mon 2026-11-30.  INSP publishes daily; the report closing week +k has data
# cut 6 + 7k - L, L ~ U(0.5, 2.0) d.
# For k = 0 the closing report (dated Sun 2026-12-06) is NOT observed, because the
# anchor is Sat 2026-12-05.  The bet returns, at the highest probability the series
# has used:
#   * TEN consecutive Sundays are present and ingested before the cohort Sunday
#     (2026-09-27 .. 2026-11-29), and eleven consecutive Saturdays;
#   * sitrep numbering is daily and unbroken: N199 = 2026-11-29 -> N205 = 2026-12-05,
#     six numbers for six days, each matching its date offset exactly, i.e. 58
#     consecutive daily reports since N148 = 2026-10-09;
#   * daily publication coverage over the 42 days before the cohort Sunday is 41/42,
#     and the single gap (Monday 2026-11-02) is not a weekend day;
#   * the five earlier horizon-0 bets in this series (0.93, 0.96, 0.97, 0.975, 0.965)
#     ALL resolved correctly.
# The residual 0.025 is for a missed or late-ingested Sunday, which would move the cut
# back to day 5 and raise the headline by ~0.034 / 0.039 (priced below).
P_CUT = {6: 0.975, 5: 0.025}
LAG_LO, LAG_HI = 0.5, 2.0   # publication lag L ~ U(lo, hi) days, HELD: the lag is
                            # INSP's internal data cut, which the feed cannot show.

# --- weekend completion factors ----------------------------------------------
# USED this week, for the implied-count block ONLY (the cohort Sunday is unobserved).
# Rule UNCHANGED from 2026-11-24: 1 + 0.75 * (median of ALL observations - 1).
#   Saturday  medians 0.920 / 0.962 over n = 11 -> 0.940 / 0.972   (not needed: the
#             cohort Saturday IS observed, at +90 / +43)
#   Sunday    medians 0.980 / 0.880 over n = 10 -> 0.985 / 0.910
# KNOWN BIAS, documented rather than patched: applied to the last observed Sunday
# (2026-11-29) these factors over-predicted by +47.8% (cases) and +30.7% (deaths), and
# the last FIVE death Sunday factors are all below 1 (0.639, 0.944, 0.701, 0.608,
# 0.696) while the all-observations median is held up by an October regime
# (1.436, 1.367, 1.155, 1.074) that has not recurred since 2026-10-25.  The last-5
# shrunk medians would be 0.968 (cases) / 0.772 (deaths).  The rule is NOT changed
# mid-stream on one week; both completions are reported, and because this quantity is
# CONTEXT ONLY it changes no published fraction.
SAT_FACTOR = dict(cases=0.940, deaths=0.972)
SUN_FACTOR = dict(cases=0.985, deaths=0.910)
SUN_FACTOR_LAST5 = dict(cases=0.968, deaths=0.772)
SAT_RANGE = dict(cases=(0.573, 1.564), deaths=(0.597, 2.042))
SUN_RANGE = dict(cases=(0.667, 1.496), deaths=(0.608, 1.436))

# --- permanent never-captured fraction: IMPORTED, and used ONLY for the legacy-basis
# reconciliation and the context note on the implied counts.  It enters NO published
# value (see the DENOMINATOR note at the top).
WNEVER_SRC_PREFERRED = "2026-12-08_full.csv"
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


def cohort_flow(frame, sun_factor=None):
    """Report-date flow in the cohort week; completed when days are missing."""
    sun_factor = sun_factor or SUN_FACTOR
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
                return float(obs)
            sat = sf * obs / n_obs if n_obs <= 5 else 0.0
            six = obs + sat
            return six + uf * six / 6.0
        out[metric] = dict(
            observed=obs, observed_days=n_obs, obs_end=str(obs_end), left_bound=str(lb),
            completed=complete(SAT_FACTOR[metric], sun_factor[metric]),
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
    print(f"current_week_ending  = {frame['current_week_ending']} "
          f"({frame['current_week_ending'].strftime('%A')})  "
          f"(cohort {frame['cohort_start']} .. {frame['current_week_ending']}: "
          f"{frame['n_flow_obs']}/7 days of FLOW observed by cumulative differencing)")
    assert frame["n_flow_obs"] == 6, "frame changed: the cohort week is no longer 6/7"
    assert frame["anchor_date"] < frame["current_week_ending"]
    print(f"horizon-0 report NOT observed (anchor {frame['anchor_date']} is a Saturday, "
          f"one day short of current_week_ending); P(cut day) = {P_CUT}")
    print("horizons             = "
          + "  ".join(f"+{k} {frame['horizons'][k]}" for k in range(1, 5)))
    print(f"Little's-law readings vs the PRE-EPISODE week to 2026-11-15 "
          f"{LITTLE_READINGS} -> ratio {LITTLE_RATIO:.3f}, weight {LITTLE_WEIGHT}, "
          f"floor {MU1_MULT_FLOOR} -> mu1 multiplier {MU1_MULT:.3f} "
          f"(unfloored {1 + LITTLE_WEIGHT * (LITTLE_RATIO - 1):.4f})")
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
    for label, kw in (("r = 0.86", dict(r_override=0.86)),
                      ("r = 0.97 (published)", dict(r_override=0.97)),
                      ("r = 1.09", dict(r_override=1.09)),
                      ("cut = day 6 (Sunday report exists)", dict(cut0_override=6)),
                      ("cut = day 5 (Sunday report missing)", dict(cut0_override=5)),
                      ("published 0.975/0.025 cut mixture", dict(pcut_override=P_CUT)),
                      ("a weaker 0.93/0.07 cut bet", dict(pcut_override={6: 0.93, 5: 0.07})),
                      ("last run's degenerate cut (observed)", dict(pcut_override=PRIOR_P_CUT))):
        g = np.random.default_rng(SEED + 7)
        row = {m: float(np.median(run(m, g, verbose=False, **kw)["unrep"]))
               for m in ("cases", "deaths")}
        sens[label] = row
        print(f"  {label:38s} cases {row['cases']:.4f}   deaths {row['deaths']:.4f}")

    # mu1 weight / floor sensitivity (the rule that moves mu1)
    print("\n=== Sensitivity to the Little's-law weight and the floor ===")
    wsens = {}
    for wgt, floor in ((0.0, 1.00), (0.40, 1.00), (0.40, 0.00), (1.00, 0.00),
                       (0.40, 1.0664), (0.40, 1.086)):
        mult = max(floor, 1.0 + wgt * (LITTLE_RATIO - 1.0))
        g = np.random.default_rng(SEED + 23)
        row = {}
        for metric in ("cases", "deaths"):
            pset = dict(PARAMS[metric], mu1_med=round(MU1_BASE[metric] * mult, 2))
            out = run(metric, g, params=pset, verbose=False)
            row[metric] = (float(np.median(out["unrep"])),
                           float(np.median(out["still"][4])))
        wsens[f"weight={wgt} floor={floor}"] = dict(mult=mult, **row)
        print(f"  weight {wgt:5.3f} floor {floor:5.3f} -> mult {mult:.4f}, mu1 "
              f"{MU1_BASE['cases'] * mult:5.2f} / {MU1_BASE['deaths'] * mult:4.2f} d:  "
              f"cases unrep {row['cases'][0]:.4f} still4 {row['cases'][1]:.4f}   "
              f"deaths unrep {row['deaths'][0]:.4f} still4 {row['deaths'][1]:.4f}")
    print("  (floor 1.0664 = the Mon-Fri gauge window at FULL weight; floor 1.086 = "
          "the Mon-Sat week-on-week reading at 0.40 weight)")

    # death w_slow sensitivity: this week's one substantive move
    print("\n=== Sensitivity to the death w_slow move (0.448 -> 0.475) ===")
    dsens = {}
    for wv, sdv, label in ((0.448, 0.142, "held at 2026-12-01"),
                           (0.475, 0.152, "published"),
                           (0.500, 0.152, "the d:c signal taken further"),
                           (0.550, 0.160, "full implied excess (~19% of the block)")):
        g = np.random.default_rng(SEED + 31)
        pset = dict(PARAMS["deaths"], w_slow_mean=wv, w_slow_sd=sdv)
        out = run("deaths", g, params=pset, verbose=False)
        dsens[f"w_slow={wv} sd={sdv}"] = dict(
            label=label, unrep=float(np.median(out["unrep"])),
            still4=float(np.median(out["still"][4])),
            late=[float(np.median(out["late"][k])) for k in range(1, 5)])
        v = dsens[f"w_slow={wv} sd={sdv}"]
        print(f"  w_slow {wv:.3f} sd {sdv:.3f}  ({label:38s})  unrep {v['unrep']:.4f}  "
              f"late+1 {v['late'][0]:.3f}  still4 {v['still4']:.4f}")

    # ------------------------------- attribution of this week's parameter revision
    print("\n=== Attribution of the 2026-12-01 -> 2026-12-08 parameter revision ===")
    attrib = {}
    variants = {
        "published (this run)": {},
        "w_slow held at 2026-12-01": {m: dict(PARAMS[m], w_slow_mean=PRIOR[m]["w_slow"],
                                              w_slow_sd=PRIOR[m]["w_slow_sd"])
                                      for m in PARAMS},
        "mu1 band held at 2026-12-01": {m: dict(PARAMS[m], mu1_lo90=PRIOR[m]["mu1_lo90"],
                                                mu1_hi90=PRIOR[m]["mu1_hi90"])
                                        for m in PARAMS},
        "2026-12-01 params entirely": {m: dict(PARAMS[m], mu1_med=PRIOR[m]["mu1"],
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
        out = run(m, g, params=variants["2026-12-01 params entirely"][m],
                  r_override=PRIOR_R, pcut_override=PRIOR_P_CUT, verbose=False)
        row[m] = float(np.median(out["unrep"]))
        lastrun[m] = dict(unrep=row[m], still4=float(np.median(out["still"][4])),
                          late=[float(np.median(out["late"][k])) for k in range(1, 5)])
    attrib["2026-12-01 params + its r + its cut"] = row
    print(f"  {'2026-12-01 params + its r + its cut':34s} cases {row['cases']:.4f} "
          f"({row['cases'] - base_val['cases']:+.4f})   deaths {row['deaths']:.4f} "
          f"({row['deaths'] - base_val['deaths']:+.4f})")
    print("  (that last line is the 2026-12-01 forecast re-run on THIS week's code -- "
          "the exact like-for-like week-on-week move; it should reproduce its published "
          "0.923 / 0.905)")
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
    flow5 = cohort_flow(frame, SUN_FACTOR_LAST5)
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
            completed_last5_sun_factor=flow5[metric]["completed"],
            n_ever_last5_sun_factor=flow5[metric]["completed"] / M,
            M=M, n_ever=n_ever,
            on_time=n_ever * summary[metric]["C_med"][0],
            late=[n_ever * v for v in lt],
            still4=n_ever * summary[metric]["still"][3],
            n_true_context=n_ever / (1 - wnever[metric]["mean"]))
        c = counts[metric]
        print(f"  {metric:6s} report-date flow {f['observed']} over {f['observed_days']} d "
              f"(left boundary {f['left_bound']}, last observed {f['obs_end']}); "
              f"completed with the Sunday factor {SUN_FACTOR[metric]} -> "
              f"{f['completed']:.1f}  [range {f['lo']:.1f}-{f['hi']:.1f}; at the "
              f"last-5 Sunday factor {SUN_FACTOR_LAST5[metric]} -> "
              f"{flow5[metric]['completed']:.1f}]")
        print(f"         M = sum q_k r^-k = {M:.3f};  implied EVENTUALLY-REPORTED cohort "
              f"N ~ {n_ever:.0f}  (at the last-5 Sunday factor, "
              f"{c['n_ever_last5_sun_factor']:.0f})")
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
        anchor_dow=frame["anchor_date"].strftime("%A"),
        current_week_ending=str(frame["current_week_ending"]),
        cohort_flow_days_observed=frame["n_flow_obs"],
        horizons={str(k): str(v) for k, v in frame["horizons"].items()},
        params=PARAMS, mu1_base=MU1_BASE, little_readings=list(LITTLE_READINGS),
        little_ratio=LITTLE_RATIO, little_weight=LITTLE_WEIGHT,
        mu1_mult_floor=MU1_MULT_FLOOR,
        mu1_mult_unfloored=1 + LITTLE_WEIGHT * (LITTLE_RATIO - 1), mu1_mult=MU1_MULT,
        r=[R_MED, R_LO90, R_HI90], p_cut={str(k): v for k, v in P_CUT.items()},
        lag=[LAG_LO, LAG_HI], sat_factor=SAT_FACTOR, sun_factor=SUN_FACTOR,
        sun_factor_last5=SUN_FACTOR_LAST5,
        wnever_source=src.name, wnever_md5=md5, wnever=wnever,
        n_draws=N_DRAWS, seed=SEED, summary=summary, reconciliation=recon,
        sensitivity=sens, weight_sensitivity=wsens, death_wslow_sensitivity=dsens,
        attribution=attrib, counts=counts,
        evidence_md5=evid["file_md5"],
        csv_md5=hashlib.md5(OUT_CSV.read_bytes()).hexdigest()), indent=1, default=str))
    print(f"\nwrote {OUT_JSON.relative_to(ROOT)}")
    print(f"CSV md5 {hashlib.md5(OUT_CSV.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
