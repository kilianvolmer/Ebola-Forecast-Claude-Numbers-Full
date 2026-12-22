#!/usr/bin/env python3
"""
Late-reporting (backfill) nowcast for the most recent reporting week.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-12-22.

Writes forecasts/future_underreporting/2026-12-22_full.csv (18 rows, DRC only).

=====================================================================
DENOMINATOR
=====================================================================
Every published fraction is a share of the EVENTUALLY-REPORTED cohort: the cases
(by symptom-onset date) and deaths (by date of death) occurring in the cohort week
that WILL eventually be reported as confirmed.  Never-reported events belong to the
separate underreporting task and are NOT in this denominator.  w_never is imported
only to reconcile with the pre-2026-11-24 legacy basis and for one context line on
the implied counts; it enters NO published value.

=====================================================================
FRAME THIS WEEK -- the anchor is a FRIDAY, two days short of the cohort Sunday
=====================================================================
forecast_date = 2026-12-22 (Tuesday).  current_week_ending = 2026-12-20, the latest
Sunday on or before forecast_date, so the cohort week is Mon 2026-12-14 -> Sun
2026-12-20 and the horizon grid is 12-27 / 2027-01-03 / 01-10 / 01-17.
anchor_date = 2026-12-18 is a FRIDAY: the cumulative counter spans Sun 2026-12-13
-> Fri 2026-12-18, i.e. 5 of the 7 cohort days of flow are observed in the CSV
(288 cases / 165 deaths).  The 2026-12-19 row exists but its CONFIRMED columns are
blank (it carries recovered 3849 and suspects-in-isolation 909 only).

A SECOND in-repo route reaches cohort day 6.  Since N206 the INSP grid cell the PDF
parser reads carries the DAY's new count, and the metadata file's `insp_fallback`
block for 2026-12-19 records sitrep N219's parsed values: cases 71, deaths 43.  Over
the 13 days where both routes exist the parser value equals the mirror's own daily
increment on 12 of 13 days on both metrics (the exception, 2026-12-13, is +1 case
and +1 death in the mirror).  The Saturday value is therefore used as a documented
SECOND-ROUTE observation for the trend and implied-count blocks.  It enters no
published fraction except through r, which is drawn over a wide band anyway.

=====================================================================
MODEL  (structure unchanged since 2026-11-24)
=====================================================================
For an event occurring on day i of the cohort week, the delay from occurrence to
FIRST appearance in an INSP sitrep, AMONG EVENTS THAT ARE EVER REPORTED, is

    delay ~ (1 - w_slow) * Gamma(mean mu1, CV c1)      routine detect->confirm->publish
          +      w_slow  * Gamma(mean mu2, CV c2)      retrospective / batch / blocked-
                                                        access / community pathway

The report that closes week +k has a data cut at day  cut_k = 6 + 7k - L - H_k, with
publication lag L ~ U(LAG_LO, LAG_HI) and a NEW end-of-year term H_k (see HOLIDAY_*).
Onset days inside the week are weighted by the within-week occurrence growth r.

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
META = ROOT / "data/processed/DRC_numerical_data_daily_metadata.json"
UNDERREP_DIR = ROOT / "forecasts/underreporting"
EVID_JSON = ROOT / "reasoning/code/_late_evidence_2026-12-22.json"
OUT_CSV = ROOT / "forecasts/future_underreporting/2026-12-22_full.csv"
OUT_JSON = ROOT / "reasoning/code/_late_params_2026-12-22.json"

FORECAST_DATE = date(2026, 12, 22)         # pipeline runtime contract
INFO_CUTOFF = "2026-12-22T00:58Z"          # shared issue time
N_DRAWS = 400_000
SEED = 20261222

# =====================================================================
# JUDGEMENT CALLS  (each argued in reasoning/2026-12-22_future-underreporting-full.md)
# =====================================================================

# Values carried from the 2026-12-15 run, for the attribution block below.
PRIOR = dict(cases=dict(w_slow=0.197, w_slow_sd=0.108, mu1=8.2,
                        mu1_lo90=6.4, mu1_hi90=12.8),
             deaths=dict(w_slow=0.475, w_slow_sd=0.160, mu1=5.9,
                         mu1_lo90=4.6, mu1_hi90=9.2))
PRIOR_R = 0.96
PRIOR_P_CUT = {6: 0.98, 5: 0.02}

# --- the PRE-EPISODE mu1 baseline that the multiplier is applied to -------------
# 8.2 d (cases) / 5.9 d (deaths) is the calibration that has stood since the
# 2026-10-06 run: the state of the pipeline through the week ending 2026-11-15,
# before the suspect-pool congestion episode of 2026-11-16 .. 2026-11-22.  It is
# anchored to the published mean-delay benchmarks for a mature DRC EVD response
# (Akhmetzhanov 2019: 11.6 d; Tariq 2019; Mizumoto 2019: 11.02 d).
MU1_BASE = dict(cases=8.2, deaths=5.9)

# --- the Little's-law reading, measured against the SAME pre-episode week --------
# Three windows (evidence script, gauge_pre_episode), all against the week ending
# 2026-11-15, confirmations compared like-for-like:
#   Mon-Fri   pool 1180.2 -> 1110.6 (-5.9%),  confirmations 326 -> 288 (-11.7%) -> 1.065
#   Tue-Fri   pool 1312.5 -> 1112.2 (-15.3%), confirmations 274 -> 220 (-19.7%) -> 1.055
#   Mon-Sat   pool 1263.7 -> 1077.0 (-14.8%), confirmations 386 -> 359 (-7.0%)  -> 0.916
#             (Mon-Sat uses the SECOND-ROUTE Saturday, cases 71)
# The two sub-1 readings of 2026-12-08 (0.984) and 2026-12-15 (0.876) have REVERTED
# to ~1.01, which is what the 2026-12-15 run's multi-baseline analysis predicted:
# the sub-1 values were a property of the elevated 2026-11-15 baseline pool, not of
# the pipeline.  The floor does NOT bind this week.
LITTLE_READINGS = (1.065, 1.055, 0.916)
LITTLE_RATIO = float(np.mean(LITTLE_READINGS))      # 1.012

# Weight HELD at 0.40 for a fifth run -- symmetric, so it can neither ratchet the
# delay up nor talk it down.
LITTLE_WEIGHT = 0.40

# FLOOR on the multiplier, HELD at 1.00 (introduced 2026-12-01).  It does NOT bind
# this week (unfloored 1 + 0.40 * (1.012 - 1) = 1.0048), so mu1 is set by the gauge
# rather than by the floor for the first time since 2026-11-24.  The SAME gauge
# against the six clean pre-congestion baselines reads 1.340 (Mon-Fri) / 1.251
# (Mon-Sat); applying those would RAISE mu1 by a third.  The floor + 0.40 weight
# remain the conservative middle.
MU1_MULT_FLOOR = 1.00
MU1_MULT = max(MU1_MULT_FLOOR, 1.0 + LITTLE_WEIGHT * (LITTLE_RATIO - 1.0))   # 1.005
GAUGE_CLEAN_BASELINE_MEAN = 1.340        # documented, NOT applied (Mon-Fri)
GAUGE_CLEAN_BASELINE_MEAN_MONSAT = 1.251

# --- the access / insecurity increment to w_slow (CARRIED from 2026-12-15) ------
# Al Jazeera, 11 December 2026 (retrieved 2026-12-22): fighting in Ituri cut SEVEN
# health zones off from humanitarian aid for ABOUT TWO WEEKS, during which health
# workers could not monitor ~1 000 contacts or carry out safe burials.  Nothing at
# this cutoff reports that access has been restored, and the dated material
# published since says the opposite:
#   * WHO regional release, 15 December 2026: security has "dramatically
#     deteriorated" since November 2026 across North Kivu, Ituri and Haut-Uele; the
#     Director-General asked the UN Security Council for a six-month truce.
#   * Al Jazeera, 18 December 2026: Tedros in Kinshasa calls for "a pause in
#     hostilities or a truce ... in all affected areas"; more than 130 attacks on
#     health facilities since May; MSF reports its Ebola treatment centre in Beni
#     hit by TWO ARSON ATTACKS on 17 DECEMBER -- inside the cohort week; at least
#     34 000 people displaced in November, more than 1 000 of them at high risk; an
#     IRC survey of 334 Beni households finds nearly 45% delayed or avoided seeking
#     medical care.
# The three factors are HELD exactly as built on 2026-12-15, deliberately
# conservative: a tenth of national incidence, half the week, half the credibility.
ACCESS_SHARE_NATIONAL = 0.10   # share of national weekly incidence plausibly in the
                               # access-constrained zones (ECDC 17 Dec: 69 of 178
                               # health zones affected across eight provinces; four
                               # of the eight have active violence).
ACCESS_WEEK_OVERLAP = 0.50     # share of the 7 cohort days under constrained access.
                               # The blackout's end is still unstated and the 17 Dec
                               # arson attacks fall inside the cohort week, but no
                               # in-repo file can date the exposure, so half is kept.
ACCESS_CREDIBILITY = 0.50      # press + agency reporting with no in-repo counterpart;
                               # half into the centre, the rest into the sd.
ACCESS_WSLOW_DELTA = round(ACCESS_SHARE_NATIONAL * ACCESS_WEEK_OVERLAP
                           * ACCESS_CREDIBILITY, 3)                       # 0.025

# --- NEW this week: the contact-follow-up deterioration -------------------------
# ECDC dated updates for this event report the share of identified case contacts
# under follow-up in the affected provinces:
#     26 Nov 85.1%  |  3 Dec 81.2%  |  10 Dec 81.6%  |  17 Dec 74.4%
# (https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17,
#  data to 16 December, retrieved 2026-12-22; the 10 Dec page gives 81.6%.)
# The 17 December value covers the cohort week and is the lowest of the four.  A
# case under contact follow-up is detected on the fast pathway; a case NOT under
# follow-up is detected on presentation or post-mortem, i.e. the SLOW pathway.  The
# increment is built, not asserted:
CFU_DROP = round(0.816 - 0.744, 3)   # 0.072 -- the one-week fall in the share of
                                     # identified contacts under follow-up
CFU_PASSTHROUGH = 0.25               # share of that fall that converts into
                                     # slow-pathway DETECTION of this week's cohort.
                                     # It is well below 1 because the indicator is a
                                     # share of CONTACTS, not of cases, and most new
                                     # cases already arise outside contact lists
                                     # (Africa CDC, 15 Nov 2026), so the marginal
                                     # effect on the case mix is a fraction of the
                                     # headline move.
CFU_CREDIBILITY = 0.60               # the series bounces (85.1 -> 81.2 -> 81.6 ->
                                     # 74.4); one week's fall can reverse, as it did
                                     # between 3 and 10 December.  The rest of the
                                     # uncertainty goes into the widened sd.
CFU_WSLOW_DELTA = round(CFU_DROP * CFU_PASSTHROUGH * CFU_CREDIBILITY, 3)  # 0.011

# --- the residual death:case unwind --------------------------------------------
# History of the death weight: 0.448 structural base; +0.027 added 2026-12-08 on the
# d:c spike (Mon-Sat 0.638, outside the whole observed range); -0.025 unwound
# 2026-12-15 when that spike normalised, offsetting the access increment exactly.
# Only +0.002 of the spike-driven weight therefore survives.  This week the level
# signal has gone NEGATIVE: Mon-Fri d:c 0.573 against the previous week's 0.601 and
# the previous four blocks' mean 0.591, i.e. the cohort's 288 cases imply 173.1 /
# 170.1 deaths against 165 observed -- an excess of -8.1 / -5.1.  The remaining
# +0.002 is therefore unwound in full.
DC_FINAL_UNWIND = -0.002

PARAMS = {
    "cases": dict(
        # mu1 8.2 d.  The gauge multiplier is 1.005, so mu1 is unchanged at one
        # decimal -- but for a different reason than the last two weeks: the gauge
        # itself has returned to ~1, rather than being held up by the floor.
        # Band HELD at 6.4-12.8: it spans the pre-episode Mon-Sat reading at full
        # weight (8.2 * 0.916 = 7.51) and the clean-baseline reading at full weight
        # (8.2 * 1.340 = 10.99) with margin on both sides.
        mu1_med=round(MU1_BASE["cases"] * MU1_MULT, 1), mu1_lo90=6.4, mu1_hi90=12.8,
        c1=0.65,
        # mu2 / c2 HELD for a sixth run.  Nothing at this cutoff bears on how LONG
        # the slow pathway is, only on how much mass travels it.
        mu2_med=24.0, mu2_lo90=15.0, mu2_hi90=36.0, c2=0.50,
        # --- w_slow 0.197 -> 0.208 (+0.011 = CFU_WSLOW_DELTA), sd 0.108 -> 0.112 --
        # FOR the rise:
        #   * contact follow-up 81.6% -> 74.4% in one week (ECDC, 17 Dec), the lowest
        #     of the four dated values and covering the cohort week;
        #   * the access/insecurity increment is carried in full: nothing reports the
        #     seven Ituri zones reconnected, WHO (15 Dec) calls security "dramatically
        #     deteriorated", and an Ebola treatment centre in Beni was burned on
        #     17 December -- inside the cohort week;
        #   * the reported case flow is falling faster than the deaths-to-cases ratio
        #     or the suspect pool suggest it should (Mon-Fri 288, -12.6% on the
        #     previous four Mon-Fri blocks), which is the Johnson et al. (Wellcome
        #     Open Res 10:614) warning about "a misleading impression of declining
        #     trends in recent data".
        # AGAINST a larger rise -- every data-hygiene channel is clean, and the
        # trailing edge is THICK rather than truncated:
        #   * the anchor Friday (+73 cases) runs +43.5% / +36.9% ABOVE its
        #     day-of-week expectation and the second-route Saturday (+71) +30.7% /
        #     +29.7% above its own, the opposite of last week's -21.1% / -22.6%;
        #   * dump detector 0.0% at BOTH 4 and 8 weeks on BOTH metrics; the cohort's
        #     largest day (Fri +73) fails both legs (ratio 1.377, excess +20);
        #   * ELEVENTH consecutive clean vintage step: 48 documented cells and
        #     aggregates from the 2026-12-15 write-up re-checked, 0 restatements;
        #   * outdated_INSP_reports.csv unchanged for an ELEVENTH week (78 days);
        #   * no corrige in the cohort week (one plain re-upload, N217-1);
        #   * the dual-route reconciliation is near-exact: 12 of 13 days match on
        #     both metrics, total residual +1 case / +1 death over 807 / 467;
        #   * ECDC's 17 December update (13 392 / 6 710, data to 15 December) matches
        #     the repository EXACTLY at 2026-12-15, i.e. cohort day 2.
        # sd 0.108 -> 0.112 carries CFU_PASSTHROUGH (0.10 -> +0.004; 0.50 -> +0.022)
        # on top of the access-share uncertainty already in the 0.108.
        w_slow_mean=round(0.197 + CFU_WSLOW_DELTA, 3), w_slow_sd=0.112,
    ),
    "deaths": dict(
        # mu1 5.9 d, same gauge, same multiplier.  Band HELD at 4.6-9.2
        # (5.9 * 0.916 = 5.40; 5.9 * 1.340 = 7.91; both well inside).
        mu1_med=round(MU1_BASE["deaths"] * MU1_MULT, 1), mu1_lo90=4.6, mu1_hi90=9.2,
        c1=0.70,
        mu2_med=20.5, mu2_lo90=13.0, mu2_hi90=31.5, c2=0.55,
        # --- w_slow 0.475 -> 0.484 (+0.011 CFU, -0.002 residual d:c unwind) -------
        #  UP   the same contact-follow-up collapse, which bears harder on deaths: an
        #       unmonitored contact who dies at home is confirmed post-mortem and
        #       attributed retrospectively.  Safe burials were halted in the cut-off
        #       zones; an Ebola treatment centre in Beni burned on 17 December; an IRC
        #       survey finds ~45% of Beni households delaying or avoiding care; 34 000
        #       people displaced in November.  The structural floor stands (WHO DON622:
        #       63.7% of recent deaths occurring in communities).  Outcome
        #       ascertainment is ALSO slowing: recoveries Mon-Fri 28.8 -> 20.6 -> 17.2
        #       per day over three weeks, and the unresolved share has stopped falling
        #       (-0.0101, -0.0030, -0.0005).
        #  DOWN the d:c level signal is now BELOW its recent base (excess -5.1 deaths
        #       against the previous four blocks' mean d:c, after +40.4 and +4.1), so
        #       the last +0.002 of the 2026-12-08 spike increment is unwound; death
        #       dispersion has normalised (Mon-Fri CV 0.253 -> 0.168, 3rd lowest of six);
        #       the death trailing edge is thick (+13.3% Friday, +39.7% second-route
        #       Saturday); and the CFR drift has halved (+0.000464 -> +0.000222/day).
        # sd HELD at 0.160: last week's width carried two opposing legs of similar
        # size; this week it carries CFU_PASSTHROUGH and the open question of whether
        # the d:c normalisation is complete or merely paused.
        w_slow_mean=round(0.475 + CFU_WSLOW_DELTA + DC_FINAL_UNWIND, 3),
        w_slow_sd=0.160,
    ),
}

# --- within-week occurrence growth r (weekly factor) -------------------------
# Five case views (evidence script, r_views):
#   Mon-Fri like-for-like                 288/318            = 0.906
#   Mon-Sat like-for-like (second route)  359/370            = 0.970
#   two weeks, Mon-Fri                    (288/302)^0.5      = 0.977
#   Mon-Fri vs the previous FOUR blocks' mean                = 0.874
#   four complete weeks on the previous four, per week       = 0.995
# Mean of the five 0.944 (deaths 0.919).  A sixth view, available only this week
# because the second-route Saturday completes six days: the cohort week completed
# with the Sunday factor is ~421 cases against 438 for the complete week ending
# 2026-12-13, i.e. 0.961.
# r = 0.95 sits between the five-view mean and that completed-week view.
# The upper tail matters: if deteriorating access and contact follow-up are
# suppressing REPORTING, part of the apparent decline is an artefact and the true r
# is nearer 1.  1.05 carries that; 0.85 carries a genuine decline steeper than any
# single view.  r is SHARED and CASE-LED, as in every earlier run: reading the death
# report-date movement as occurrence growth would double-count it against w_slow.
R_MED, R_LO90, R_HI90 = 0.95, 0.85, 1.05

# --- report availability -----------------------------------------------------
# Day 0 = Mon 2026-12-14.  INSP publishes daily; the report closing week +k has data
# cut 6 + 7k - L - H_k, L ~ U(0.5, 2.0) d.
# For k = 0 the closing report (dated Sun 2026-12-20) is NOT observed, the anchor
# being Fri 2026-12-18.  P(cut = day 6) is HELD at 0.98:
#   * sitrep numbering is daily and unbroken THROUGH THE COHORT SATURDAY: N214 =
#     12-14 ... N219 = 12-19 (the last via the metadata insp_fallback block), i.e.
#     72 consecutive daily reports since N148 = 2026-10-09 (219 - 148 = 71 numbers
#     over 71 days);
#   * TWELVE consecutive Sundays before the cohort Sunday carry confirmed values;
#   * daily row coverage over the 42 days before the cohort Sunday is 42/42
#     (41/42 carrying confirmed values: 2026-12-19 is the one blank);
#   * the SEVEN earlier horizon-0 bets in this series (0.93, 0.96, 0.97, 0.975,
#     0.965, 0.975, 0.98) have ALL resolved correctly -- last week's included:
#     N213 dated 2026-12-13 exists and is in the repository.
# It is NOT raised despite that record, because 2026-12-19 showed for the first time
# since 2026-10-08 that a published sitrep can fail to reach the series' confirmed
# columns.  That is an ingestion failure rather than a reporting failure -- the
# published quantity is what INSP reports, not what the mirror ingests -- but it is
# a reminder that the chain has more than one link.
P_CUT = {6: 0.98, 5: 0.02}
LAG_LO, LAG_HI = 0.5, 2.0   # publication lag L ~ U(lo, hi) days, HELD: the lag is
                            # INSP's internal data cut, which the feed cannot show.

# --- NEW this week: the end-of-year term -------------------------------------
# Horizon +1 (week ending 2026-12-27) contains Christmas Day (Friday 25 December)
# and the weekend after it; horizon +2 (ending 2027-01-03) contains New Year's Day.
# Catch-up reporting -- chasing, confirming and entering events that occurred in the
# cohort week -- plausibly slows over those two weeks, pushing mass from +1 / +2
# into +3 / +4.  It is applied as a reduction of the effective data cut at k = 1
# and k = 2 only, so the cohort is assumed to have caught up by +3.
# It is kept SMALL and one-sided, because the in-repo evidence does not support a
# large effect:
#   * INSP has published on EVERY weekend day in the series, and the day-of-week
#     factors show no weekend deficit at all (Sunday 1.071 for cases);
#   * the two DRC public holidays inside the series that can be tested show no clean
#     dip (Independence Day 2026-06-30 and Parents' Day 2026-08-01, evidence script
#     holiday_check);
#   * and there is a counter-effect of unknown size: ECDC describes the DRC data as
#     "under continuous review and harmonisation", and end-of-year harmonisation
#     exercises tend to RELEASE backlog rather than hold it.
# HOLIDAY_SHIFT_DAYS is drawn U(0, HOLIDAY_SHIFT_MAX) per path: central 0.5 d, i.e.
# half a day of catch-up lost in each of the two holiday weeks.
HOLIDAY_SHIFT_MAX = 1.0
HOLIDAY_WEEKS = (1, 2)

# --- weekend completion factors ----------------------------------------------
# USED for the implied-count block ONLY (the cohort Sunday is unobserved).
# Rule UNCHANGED since 2026-11-24: 1 + 0.75 * (median of ALL observations - 1).
# The 2026-12-15 run published 1.002 / 0.958 and the realised Sunday 2026-12-13 came
# in at 68 / 37, factors 1.087 / 1.032, so the rule under-predicted by -7.8% /
# -7.2% -- far better than the -21.5% / -27.1% of the week before, and in the same
# direction.  The medians are simply re-estimated on the enlarged sample.
SAT_FACTOR = dict(cases=0.942, deaths=0.974)     # 1 + 0.75*(0.922-1), (0.965-1)
SUN_FACTOR = dict(cases=1.033, deaths=0.912)     # 1 + 0.75*(1.044-1), (0.882-1)
SUN_FACTOR_LAST5 = dict(cases=1.002, deaths=0.868)   # 1+0.75*(median(last5)-1)
SAT_RANGE = dict(cases=(0.576, 1.329), deaths=(0.641, 1.318))
SUN_RANGE = dict(cases=(0.700, 1.397), deaths=(0.644, 1.299))

# The SECOND-ROUTE Saturday (metadata insp_fallback, sitrep N219, 2026-12-19).
SECOND_ROUTE_SAT = dict(cases=71, deaths=43)

# --- permanent never-captured fraction: IMPORTED, used ONLY for the legacy-basis
# reconciliation and one context line on the implied counts.  Enters NO published
# value (see DENOMINATOR at the top).
WNEVER_SRC_PREFERRED = "2026-12-22_full.csv"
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


def weekly_pmf(p, r, lag=(LAG_LO + LAG_HI) / 2, nweeks=8, pcut=None,
               holiday=HOLIDAY_SHIFT_MAX / 2.0):
    """q_j at central parameters: P(first reported in report-week j), ever-reported."""
    cut0 = sum(day * pr for day, pr in (pcut or P_CUT).items())
    w = np.array([r ** (j / 7.0) for j in range(7)])
    w /= w.sum()
    qs, prev = [], 0.0
    for k in range(nweeks):
        cut = (cut0 if k == 0 else 6.0 + 7.0 * k) - lag
        if k in HOLIDAY_WEEKS:
            cut -= holiday
        F = ((1 - p["w_slow_mean"]) * gamma_cdf(cut - np.arange(7), p["mu1_med"], p["c1"])
             + p["w_slow_mean"] * gamma_cdf(cut - np.arange(7), p["mu2_med"], p["c2"]))
        c = float((w * F).sum())
        qs.append(max(c - prev, 0.0))
        prev = max(c, prev)
    return qs


def run(metric, rng, params=None, r_override=None, cut0_override=None,
        pcut_override=None, holiday_max=None, verbose=True):
    p = params or PARAMS[metric]
    n = N_DRAWS
    hmax = HOLIDAY_SHIFT_MAX if holiday_max is None else holiday_max
    mu1 = lognormal_draws(rng, p["mu1_med"], p["mu1_lo90"], p["mu1_hi90"], n)
    mu2 = lognormal_draws(rng, p["mu2_med"], p["mu2_lo90"], p["mu2_hi90"], n)
    w_slow = beta_draws(rng, p["w_slow_mean"], p["w_slow_sd"], n)
    r = (lognormal_draws(rng, R_MED, R_LO90, R_HI90, n) if r_override is None
         else np.full(n, float(r_override)))
    lag = rng.uniform(LAG_LO, LAG_HI, n)
    hol = rng.uniform(0.0, hmax, n) if hmax > 0 else np.zeros(n)
    cut0_day = (np.full(n, float(cut0_override)) if cut0_override is not None
                else draw_cut0(rng, n, pcut_override))

    i = np.arange(7)[:, None]                 # onset day inside the cohort week
    wts = r[None, :] ** (i / 7.0)
    wts = wts / wts.sum(axis=0, keepdims=True)

    C = np.empty((5, n))
    for k in range(5):
        cut = (cut0_day if k == 0 else np.full(n, 6.0 + 7.0 * k)) - lag
        if k in HOLIDAY_WEEKS:
            cut = cut - hol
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


def cohort_flow(frame, sun_factor=None, use_second_route=True):
    """Report-date flow in the cohort week; completed when days are missing.

    CSV-observed days are Mon..Fri this week.  The SECOND-ROUTE Saturday (sitrep
    N219 via the metadata insp_fallback block) is added when use_second_route, so
    only the Sunday needs completing.
    """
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
        sr = SECOND_ROUTE_SAT[metric] if use_second_route else None

        def complete(sf, uf):
            days, tot = n_obs, float(obs)
            if days < 6:
                if sr is not None:
                    tot += sr                      # observed by the second route
                else:
                    tot += sf * tot / days         # dow-scaled Saturday
                days = 6
            if days >= 7:
                return tot
            return tot + uf * tot / 6.0            # the Sunday
        out[metric] = dict(
            observed=obs, observed_days=n_obs, obs_end=str(obs_end), left_bound=str(lb),
            second_route_sat=sr,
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
          f"{frame['n_flow_obs']}/7 days of FLOW observed by cumulative differencing, "
          f"+1 more day by the second route)")
    assert frame["n_flow_obs"] == 5, "frame changed: the cohort week is no longer 5/7"
    assert frame["anchor_date"] < frame["current_week_ending"]
    assert frame["anchor_date"].strftime("%a") == "Fri"
    print(f"horizon-0 report NOT observed (anchor {frame['anchor_date']} is a Friday, "
          f"two days short of current_week_ending); P(cut day) = {P_CUT}")
    print("horizons             = "
          + "  ".join(f"+{k} {frame['horizons'][k]}" for k in range(1, 5)))
    print(f"Little's-law readings vs the PRE-EPISODE week to 2026-11-15 "
          f"{LITTLE_READINGS} -> ratio {LITTLE_RATIO:.3f}, weight {LITTLE_WEIGHT}, "
          f"floor {MU1_MULT_FLOOR} -> mu1 multiplier {MU1_MULT:.4f} "
          f"(unfloored {1 + LITTLE_WEIGHT * (LITTLE_RATIO - 1):.4f} -- the floor does "
          f"NOT bind this week; the SAME gauge against clean pre-congestion baselines "
          f"reads {GAUGE_CLEAN_BASELINE_MEAN} Mon-Fri / "
          f"{GAUGE_CLEAN_BASELINE_MEAN_MONSAT} Mon-Sat)")
    print(f"access increment to w_slow = {ACCESS_SHARE_NATIONAL} x {ACCESS_WEEK_OVERLAP}"
          f" x {ACCESS_CREDIBILITY} = {ACCESS_WSLOW_DELTA} (carried)")
    print(f"contact-follow-up increment = {CFU_DROP} x {CFU_PASSTHROUGH} x "
          f"{CFU_CREDIBILITY} = {CFU_WSLOW_DELTA} (new; deaths also take "
          f"{DC_FINAL_UNWIND} residual d:c unwind)")
    print(f"end-of-year term: cut at +{HOLIDAY_WEEKS} reduced by U(0, "
          f"{HOLIDAY_SHIFT_MAX}) d")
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
    for label, kw in (("r = 0.85", dict(r_override=0.85)),
                      ("r = 0.95 (published)", dict(r_override=0.95)),
                      ("r = 1.05", dict(r_override=1.05)),
                      ("cut = day 6 (Sunday report exists)", dict(cut0_override=6)),
                      ("cut = day 5 (Sunday report missing)", dict(cut0_override=5)),
                      ("published 0.98/0.02 cut mixture", dict(pcut_override=P_CUT)),
                      ("a weaker 0.93/0.07 cut bet", dict(pcut_override={6: 0.93, 5: 0.07})),
                      ("end-of-year term OFF", dict(holiday_max=0.0)),
                      ("end-of-year term x1.5 (max 1.5 d)", dict(holiday_max=1.5))):
        g = np.random.default_rng(SEED + 7)
        out = {m: run(m, g, verbose=False, **kw) for m in ("cases", "deaths")}
        row = {m: float(np.median(out[m]["unrep"])) for m in out}
        row.update({m + "_late1": float(np.median(out[m]["late"][1])) for m in out})
        row.update({m + "_still4": float(np.median(out[m]["still"][4])) for m in out})
        sens[label] = row
        print(f"  {label:38s} cases {row['cases']:.4f} (late+1 {row['cases_late1']:.3f}, "
              f"still4 {row['cases_still4']:.3f})   deaths {row['deaths']:.4f} "
              f"(late+1 {row['deaths_late1']:.3f}, still4 {row['deaths_still4']:.3f})")

    # mu1 weight / floor sensitivity (the rule that moves mu1)
    print("\n=== Sensitivity to the Little's-law weight, the floor and the baseline ===")
    wsens = {}
    for wgt, floor, note in ((0.0, 1.00, "no move"),
                             (0.40, 1.00, "PUBLISHED (floor does not bind)"),
                             (0.40, 0.00, "floor OFF: identical, the gauge is above 1"),
                             (1.00, 0.00, "pre-episode baseline at full weight"),
                             (0.40, 1.136, "clean baselines at 0.40 weight"),
                             (0.40, 1.340, "clean baselines at FULL weight"),
                             (0.40, 0.916, "the single most adverse window (Mon-Sat)")):
        mult = max(floor, 1.0 + wgt * (LITTLE_RATIO - 1.0))
        g = np.random.default_rng(SEED + 23)
        row = {}
        for metric in ("cases", "deaths"):
            pset = dict(PARAMS[metric], mu1_med=round(MU1_BASE[metric] * mult, 2))
            out = run(metric, g, params=pset, verbose=False)
            row[metric] = (float(np.median(out["unrep"])),
                           float(np.median(out["still"][4])))
        wsens[f"weight={wgt} floor={floor}"] = dict(mult=mult, note=note, **row)
        print(f"  weight {wgt:5.3f} floor {floor:6.4f} -> mult {mult:.4f}, mu1 "
              f"{MU1_BASE['cases'] * mult:5.2f} / {MU1_BASE['deaths'] * mult:4.2f} d:  "
              f"cases unrep {row['cases'][0]:.4f} still4 {row['cases'][1]:.4f}   "
              f"deaths unrep {row['deaths'][0]:.4f} still4 {row['deaths'][1]:.4f}   "
              f"[{note}]")

    # the contact-follow-up increment: the week's one new parameter
    print("\n=== Sensitivity to the contact-follow-up increment (new this week) ===")
    csens = {}
    for pt, label in ((0.00, "no CFU increment (= last week's w_slow + unwind)"),
                      (0.10, "passthrough 0.10"),
                      (0.25, "PUBLISHED: passthrough 0.25, credibility 0.60"),
                      (0.50, "passthrough 0.50"),
                      (1.00, "full passthrough: every lost contact becomes a slow case")):
        delta = round(CFU_DROP * pt * CFU_CREDIBILITY, 4)
        g = np.random.default_rng(SEED + 31)
        row = {}
        for metric in ("cases", "deaths"):
            base_w = 0.197 if metric == "cases" else 0.475 + DC_FINAL_UNWIND
            pset = dict(PARAMS[metric], w_slow_mean=round(base_w + delta, 4))
            out = run(metric, g, params=pset, verbose=False)
            row[metric] = dict(w_slow=round(base_w + delta, 4),
                               unrep=float(np.median(out["unrep"])),
                               still4=float(np.median(out["still"][4])),
                               late1=float(np.median(out["late"][1])))
        csens[f"passthrough={pt}"] = dict(label=label, delta=delta, **row)
        print(f"  passthrough {pt:.2f} -> delta {delta:+.4f}  ({label:52s})  "
              f"cases w_slow {row['cases']['w_slow']:.3f} unrep {row['cases']['unrep']:.4f} "
              f"still4 {row['cases']['still4']:.4f} | deaths w_slow "
              f"{row['deaths']['w_slow']:.3f} unrep {row['deaths']['unrep']:.4f} "
              f"still4 {row['deaths']['still4']:.4f}")

    # the carried access increment, priced on both metrics
    print("\n=== Sensitivity to the carried access/insecurity increment ===")
    asens = {}
    for share, label in ((0.00, "no access increment at all"),
                         (0.05, "constrained zones = 5% of national incidence"),
                         (0.10, "PUBLISHED: 10%, half the week, half credibility"),
                         (0.20, "constrained zones = 20% of national incidence"),
                         (0.40, "full 7/28 of an Ituri still at ~40% of incidence")):
        delta = round(share * ACCESS_WEEK_OVERLAP * ACCESS_CREDIBILITY, 4)
        g = np.random.default_rng(SEED + 37)
        row = {}
        for metric in ("cases", "deaths"):
            base_w = (0.172 + CFU_WSLOW_DELTA if metric == "cases"
                      else 0.450 + CFU_WSLOW_DELTA + DC_FINAL_UNWIND)
            pset = dict(PARAMS[metric], w_slow_mean=round(base_w + delta, 4))
            out = run(metric, g, params=pset, verbose=False)
            row[metric] = dict(w_slow=round(base_w + delta, 4),
                               unrep=float(np.median(out["unrep"])),
                               still4=float(np.median(out["still"][4])))
        asens[f"share={share}"] = dict(label=label, delta=delta, **row)
        print(f"  share {share:.2f} -> delta {delta:+.4f}  ({label:46s})  "
              f"cases w_slow {row['cases']['w_slow']:.3f} unrep {row['cases']['unrep']:.4f} "
              f"| deaths w_slow {row['deaths']['w_slow']:.3f} "
              f"unrep {row['deaths']['unrep']:.4f}")

    # death w_slow: the range its legs span
    print("\n=== Sensitivity to the death w_slow (published 0.484) ===")
    dsens = {}
    for wv, sdv, label in ((0.448, 0.142, "pre-2026-12-08 structural level"),
                           (0.459, 0.160, "structural + CFU only (no access)"),
                           (0.473, 0.160, "0.475 with the residual d:c unwind, no CFU"),
                           (0.484, 0.160, "PUBLISHED (access +0.025, CFU +0.011, d:c -0.002)"),
                           (0.509, 0.160, "CFU at full passthrough"),
                           (0.550, 0.165, "the full d:c excess of three weeks ago")):
        g = np.random.default_rng(SEED + 41)
        pset = dict(PARAMS["deaths"], w_slow_mean=wv, w_slow_sd=sdv)
        out = run("deaths", g, params=pset, verbose=False)
        dsens[f"w_slow={wv} sd={sdv}"] = dict(
            label=label, unrep=float(np.median(out["unrep"])),
            still4=float(np.median(out["still"][4])),
            late=[float(np.median(out["late"][k])) for k in range(1, 5)])
        v = dsens[f"w_slow={wv} sd={sdv}"]
        print(f"  w_slow {wv:.3f} sd {sdv:.3f}  ({label:46s})  unrep {v['unrep']:.4f}  "
              f"late+1 {v['late'][0]:.3f}  still4 {v['still4']:.4f}")

    # ------------------------------- attribution of this week's parameter revision
    print("\n=== Attribution of the 2026-12-15 -> 2026-12-22 parameter revision ===")
    attrib = {}
    variants = {
        "published (this run)": {},
        "w_slow held at 2026-12-15": {m: dict(PARAMS[m], w_slow_mean=PRIOR[m]["w_slow"],
                                              w_slow_sd=PRIOR[m]["w_slow_sd"])
                                      for m in PARAMS},
        "mu1 held at 2026-12-15": {m: dict(PARAMS[m], mu1_med=PRIOR[m]["mu1"],
                                           mu1_lo90=PRIOR[m]["mu1_lo90"],
                                           mu1_hi90=PRIOR[m]["mu1_hi90"])
                                   for m in PARAMS},
        "2026-12-15 params entirely": {m: dict(PARAMS[m], mu1_med=PRIOR[m]["mu1"],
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
        out = run(m, g, params=variants["2026-12-15 params entirely"][m],
                  r_override=PRIOR_R, pcut_override=PRIOR_P_CUT, holiday_max=0.0,
                  verbose=False)
        row[m] = float(np.median(out["unrep"]))
        lastrun[m] = dict(unrep=row[m], still4=float(np.median(out["still"][4])),
                          late=[float(np.median(out["late"][k])) for k in range(1, 5)])
    attrib["2026-12-15 params + its r + its cut + no holiday term"] = row
    print(f"  {'12-15 params + its r + cut + no hol':34s} cases {row['cases']:.4f} "
          f"({row['cases'] - base_val['cases']:+.4f})   deaths {row['deaths']:.4f} "
          f"({row['deaths'] - base_val['deaths']:+.4f})")
    print("  (that last line is the 2026-12-15 forecast re-run on THIS week's code -- "
          "the exact like-for-like week-on-week move; it should reproduce its published "
          "0.924 / 0.908)")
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
    flow_nosr = cohort_flow(frame, use_second_route=False)
    counts = {}
    for metric in ("cases", "deaths"):
        f = flow[metric]
        qs = res[metric]["qs"]
        M = sum(qs[k] * R_MED ** (-k) for k in range(len(qs)))
        n_ever = f["completed"] / M          # EVENTUALLY-REPORTED cohort size
        lt = summary[metric]["late"]
        counts[metric] = dict(
            observed=f["observed"], observed_days=f["observed_days"],
            second_route_sat=f["second_route_sat"],
            completed=f["completed"], completed_lo=f["lo"], completed_hi=f["hi"],
            completed_last5_sun_factor=flow5[metric]["completed"],
            completed_without_second_route=flow_nosr[metric]["completed"],
            n_ever_last5_sun_factor=flow5[metric]["completed"] / M,
            M=M, n_ever=n_ever,
            on_time=n_ever * summary[metric]["C_med"][0],
            late=[n_ever * v for v in lt],
            still4=n_ever * summary[metric]["still"][3],
            n_true_context=n_ever / (1 - wnever[metric]["mean"]))
        c = counts[metric]
        print(f"  {metric:6s} report-date flow {f['observed']} over {f['observed_days']} d "
              f"(left boundary {f['left_bound']}, last observed {f['obs_end']}) "
              f"+ second-route Saturday {f['second_route_sat']}; completed with the "
              f"Sunday factor {SUN_FACTOR[metric]} -> {f['completed']:.1f}  "
              f"[range {f['lo']:.1f}-{f['hi']:.1f}; at the last-5 Sunday factor "
              f"{SUN_FACTOR_LAST5[metric]} -> {flow5[metric]['completed']:.1f}; "
              f"ignoring the second route entirely -> "
              f"{flow_nosr[metric]['completed']:.1f}]")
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
        second_route_sat=SECOND_ROUTE_SAT,
        horizons={str(k): str(v) for k, v in frame["horizons"].items()},
        params=PARAMS, mu1_base=MU1_BASE, little_readings=list(LITTLE_READINGS),
        little_ratio=LITTLE_RATIO, little_weight=LITTLE_WEIGHT,
        mu1_mult_floor=MU1_MULT_FLOOR,
        mu1_mult_unfloored=1 + LITTLE_WEIGHT * (LITTLE_RATIO - 1), mu1_mult=MU1_MULT,
        gauge_clean_baseline_mean=GAUGE_CLEAN_BASELINE_MEAN,
        gauge_clean_baseline_mean_monsat=GAUGE_CLEAN_BASELINE_MEAN_MONSAT,
        access=dict(share_national=ACCESS_SHARE_NATIONAL,
                    week_overlap=ACCESS_WEEK_OVERLAP,
                    credibility=ACCESS_CREDIBILITY, delta=ACCESS_WSLOW_DELTA),
        cfu=dict(drop=CFU_DROP, passthrough=CFU_PASSTHROUGH,
                 credibility=CFU_CREDIBILITY, delta=CFU_WSLOW_DELTA,
                 ecdc_series={"2026-11-26": 0.851, "2026-12-03": 0.812,
                              "2026-12-10": 0.816, "2026-12-17": 0.744}),
        dc_final_unwind=DC_FINAL_UNWIND,
        holiday=dict(shift_max=HOLIDAY_SHIFT_MAX, weeks=list(HOLIDAY_WEEKS)),
        r=[R_MED, R_LO90, R_HI90], p_cut={str(k): v for k, v in P_CUT.items()},
        lag=[LAG_LO, LAG_HI], sat_factor=SAT_FACTOR, sun_factor=SUN_FACTOR,
        sun_factor_last5=SUN_FACTOR_LAST5,
        wnever_source=src.name, wnever_md5=md5, wnever=wnever,
        n_draws=N_DRAWS, seed=SEED, summary=summary, reconciliation=recon,
        sensitivity=sens, weight_sensitivity=wsens, cfu_sensitivity=csens,
        access_sensitivity=asens, death_wslow_sensitivity=dsens,
        attribution=attrib, counts=counts,
        evidence_daily_md5=evid["hygiene"]["daily_md5"],
        evidence_meta_md5=evid["hygiene"]["meta_md5"],
        csv_md5=hashlib.md5(OUT_CSV.read_bytes()).hexdigest()), indent=1, default=str))
    print(f"\nwrote {OUT_JSON.relative_to(ROOT)}")
    print(f"CSV md5 {hashlib.md5(OUT_CSV.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
