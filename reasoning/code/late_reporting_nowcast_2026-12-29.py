#!/usr/bin/env python3
"""
=====================================================================
late_reporting_nowcast_2026-12-29.py
=====================================================================
PRODUCES EVERY VALUE IN forecasts/future_underreporting/2026-12-29_full.csv.

No forecast number is typed into this script.  Every published fraction is a
Monte-Carlo quantile of a delay model whose parameters are named constants
below, each one documented with the in-repo measurement (from
reasoning/code/_late_evidence_2026-12-29.py / .json) or cited public source it
rests on.

=====================================================================
DENOMINATOR -- read this first
=====================================================================
Every published fraction is a share of the cohort's events that will EVENTUALLY
be reported as confirmed.  Events that are NEVER captured are excluded; they
are the separate forecasts/underreporting/ deliverable.  There is therefore NO
(1 - w_never) factor anywhere in the published path.  w_never is imported only
for the legacy-basis reconciliation table and one context line on implied
counts, and the self-check proves mechanically that it touches nothing
published.

=====================================================================
MODEL
=====================================================================
Per metric, over events that are ever reported:

    delay ~ (1 - w_slow) * Gamma(mean mu1, CV c1)
            +    w_slow  * Gamma(mean mu2, CV c2)

  * mu1 / c1  the fast pathway: a case already in the system (a contact under
              follow-up, a patient presenting at a treatment centre) confirmed
              and entered on the routine daily cadence.
  * mu2 / c2  the slow pathway: a case or death arising outside follow-up, in a
              zone with constrained access, or a community death confirmed
              post-mortem and attributed back retrospectively.
  * w_slow    the share travelling the slow pathway.

Onset days inside the cohort week are weighted by the within-week occurrence
growth r.  A report-availability grid turns the delay into weekly reporting
probabilities; holiday terms shift the effective data cut of the cohort week
itself (k = 0, Christmas) and of the New Year week (k = +1).

Structure after McGough, Johansson, Lipsitch & Menzies (2020), Nowcasting by
Bayesian Smoothing, PLoS Comput Biol 16(4):e1007735 -- a delay-probability
vector over a reporting triangle, with the vector supplied from literature plus
in-repo calibration rather than learned from a reference-time triangle, because
this repository carries no reference-date x report-date triangle (uncertainty
10.7 in the write-up).

=====================================================================
WHAT CHANGED FROM THE 2026-12-22 RUN  (all scored in section 9 of the
reasoning file; each is a named constant below)
=====================================================================
 1. P_CUT = {6: 1.0}.  The cohort week's CLOSING report -- sitrep N227 dated
    Sun 2026-12-27 -- is OBSERVED in the metadata, so for the first time in
    this series the horizon-0 data cut is a measurement, not a bet.
 2. CFU_NOW 0.744 -> 0.786 (ECDC, 23 December 2026).  The contact-follow-up
    fall that bought +0.011 last week has partly reversed, exactly as last
    week's CFU_CREDIBILITY = 0.60 discount anticipated; the increment unwinds
    to +0.004 on both metrics (0.030 x 0.25 x 0.60 = 0.0045, 3 dp).
 3. A new, measured deaths-to-cases anomaly replaces last week's (retired)
    flow-versus-pool argument on the case side, and is SPLIT between the two
    metrics instead of being loaded entirely onto deaths.
 4. The end-of-year term is re-scoped: a small term on the cohort week itself
    (Christmas falls on cohort day 5) and on +1 (New Year) only; +2 is
    released, because the in-repo Christmas test shows the holiday
    redistributes reported counts inside the week rather than losing them.
 5. The weekend completion rule's documented trigger has fired (a THIRD
    consecutive same-direction under-prediction), so the shrink factor moves
    0.75 -> 0.90.  It changes nothing published: the cohort week is 7/7
    observed this week, so no completion is needed at all.
=====================================================================
"""
from __future__ import annotations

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
EVID_JSON = ROOT / "reasoning/code/_late_evidence_2026-12-29.json"
OUT_CSV = ROOT / "forecasts/future_underreporting/2026-12-29_full.csv"
OUT_JSON = ROOT / "reasoning/code/_late_params_2026-12-29.json"

FORECAST_DATE = date(2026, 12, 29)         # pipeline runtime contract
INFO_CUTOFF = "2026-12-29T01:14Z"          # shared issue time
N_DRAWS = 400_000
SEED = 20261229

CASES = "national_cumulative_confirmed_cases"
DEATHS = "national_cumulative_confirmed_deaths"

# =====================================================================
# The 2026-12-22 run, for the attribution block in section 4.9
# =====================================================================
PRIOR = dict(cases=dict(w_slow=0.208, w_slow_sd=0.112, mu1=8.2,
                        mu1_lo90=6.4, mu1_hi90=12.8, c1=0.65,
                        mu2_med=24.0, mu2_lo90=15.0, mu2_hi90=36.0, c2=0.50),
             deaths=dict(w_slow=0.484, w_slow_sd=0.160, mu1=5.9,
                         mu1_lo90=4.6, mu1_hi90=9.2, c1=0.70,
                         mu2_med=20.5, mu2_lo90=13.0, mu2_hi90=31.5, c2=0.55))
PRIOR_R = 0.95
PRIOR_P_CUT = {6: 0.98, 5: 0.02}
PRIOR_HOLIDAY_WEEKS = (1, 2)
PRIOR_HOLIDAY_MAX = 1.0

# =====================================================================
# mu1: the fast pathway, and the congestion gauge that scales it
# =====================================================================
# MU1_BASE is the pre-episode level carried unchanged since 2026-11-24.  It is
# NOT re-derived weekly; what moves weekly is the multiplier below.
MU1_BASE = dict(cases=8.2, deaths=5.9)

# Little's law, W = L / lambda: with L the stock of suspects in isolation and
# lambda the confirmation flow, the mean wait W scales as (L/lambda).  The gauge
# is that ratio now against the same ratio in a baseline week:
#     multiplier = (pool_now / pool_then) / (flow_now / flow_then)
# > 1 = more suspects waiting per confirmation = a SLOWER pipeline.
# Measured against the SAME pre-episode baseline week (ending 2026-11-15) and
# the same three windows as every run since 2026-12-01
# (evidence JSON -> little.readings):
LITTLE_READINGS = (0.842, 0.767, 0.748)   # Mon-Fri / Tue-Fri / Mon-Sun(2nd route)
LITTLE_RATIO = float(np.mean(LITTLE_READINGS))        # 0.786
LITTLE_WEIGHT = 0.40        # sixth run at 0.40.  Beesley et al. (2022),
                            # PLoS Comput Biol 18:e1010115, counsel against
                            # chasing short runs of movement in an indirectly
                            # identified parameter; the gauge is such a
                            # parameter, so only 40% of it is passed through.

# THE FLOOR.  The gauge reads 0.786 -- the LOWEST of the series -- because the
# suspect pool fell from a Mon-Fri mean of 1110.6 to 889.6 (-19.9%) while the
# Mon-Fri confirmation flow rose slightly (288 -> 292, +1.4%).  That fall has
# two readings with OPPOSITE implications for delay:
#   (a) a faster pipeline -- fewer suspects waiting per confirmation; or
#   (b) a NARROWER ALERT NET -- fewer suspects registered at all.
# Nothing in the repository separates them: national_suspected_cases_under_
# investigation has been frozen since 2026-08-05 (142 days).  Everything else
# available points at (b): the cohort week is the Christmas week; its Saturday
# sitrep (N226) is demonstrably ABBREVIATED -- it carries no recovered-cases
# column at all and a pool value of 229 against a 42-day range of 846-2208;
# contact follow-up is still below its late-November level (78.6% against
# 85.1% on 26 November); and every qualitative source describes surveillance
# degrading rather than accelerating.  Crediting a 21% speed-up in the delay
# would require believing (a).  The floor is agnostic instead: no speed-up is
# credited, no slow-down is invented.
# It held twice before and was tested once -- the 2026-12-15 run held it against
# a reading of 0.876 and the gauge then reverted to 1.012 a week later, which is
# the only out-of-sample test the rule has had.  Section 4.8 prices the
# unfloored alternative in full.
MU1_MULT_FLOOR = 1.00
MU1_MULT = max(MU1_MULT_FLOOR, 1 + LITTLE_WEIGHT * (LITTLE_RATIO - 1))
MU1_MULT_UNFLOORED = 1 + LITTLE_WEIGHT * (LITTLE_RATIO - 1)       # 0.9144

# The same gauge against the six clean pre-congestion baselines
# (2026-10-04 ... 2026-11-08), documented but NOT applied:
GAUGE_CLEAN_BASELINE_MEAN = 1.058
GAUGE_MOST_ADVERSE_WINDOW = 0.748     # sets the LOW end of the mu1 band

# =====================================================================
# w_slow: the share of the cohort travelling the slow reporting pathway
# =====================================================================
# --- (a) the access / insecurity increment -- CARRIED, fifth run -------------
# Built on 2026-12-15 from the Reuters/Al Jazeera report that renewed clashes
# cut SEVEN Ituri health zones off from medical supplies and outside assistance
# for about two weeks, during which ~1000 contacts could not be monitored.
# It is neither raised nor unwound this week:
#   NOT UNWOUND -- nothing at this cutoff reports those zones reconnected; the
#     latest opened source (ECDC, 23 December) still describes "gaps in
#     epidemiological information and limited contact follow-up" and judges the
#     outbreak "likely larger than currently reported"; the health-zone count is
#     unchanged at 69 of 178.
#   NOT RAISED -- every element of it remains uncorroborated in the repository,
#     which carries no sub-national breakdown at all, and the one quantified
#     surveillance indicator available (contact follow-up) has IMPROVED.
ACCESS_SHARE_NATIONAL = 0.10   # assumed share of national weekly incidence in
                               # the constrained zones.  Soft: the repository
                               # has no provincial split.  Priced 0-40% in 4.8.
ACCESS_WEEK_OVERLAP = 0.50     # share of the 7 cohort days under constrained
                               # access.  The blackout was reported as "about
                               # two weeks" from ~11 December with no stated end.
ACCESS_CREDIBILITY = 0.50      # press + agency reporting with no in-repo
                               # counterpart, so half weight.
ACCESS_WSLOW_DELTA = round(ACCESS_SHARE_NATIONAL * ACCESS_WEEK_OVERLAP
                           * ACCESS_CREDIBILITY, 3)                 # 0.025

# --- (b) the contact-follow-up increment -- UNWOUND from +0.011 to +0.004 ----
# ECDC's dated updates give the share of identified case contacts under
# follow-up in the affected provinces:
#     26 Nov 85.1% | 3 Dec 81.2% | 10 Dec 81.6% | 17 Dec 74.4% | 23 Dec 78.6%
# The 2026-12-22 run priced the 81.6 -> 74.4 fall, discounting it by
# CFU_CREDIBILITY = 0.60 on the explicit ground that "the series bounces; one
# week's fall can reverse".  It reversed.  The SAME rule, same baseline, same
# two discounts, now reads off the 23 December value, which is the dated value
# covering the start of the cohort week.
CFU_BASE = 0.816               # ECDC, 10 December 2026 -- the last reading
                               # before the deterioration
CFU_NOW = 0.786                # ECDC, 23 December 2026 (data to 21/22 Dec)
CFU_DROP = round(CFU_BASE - CFU_NOW, 3)                             # 0.030
CFU_PASSTHROUGH = 0.25         # the indicator is a share of CONTACTS, not of
                               # cases; most new cases already arise outside
                               # known contact lists, so the marginal effect on
                               # the case mix is a fraction of the headline move.
CFU_CREDIBILITY = 0.60         # the series bounces -- as it has just
                               # demonstrated.  Held at 0.60 for that reason.
CFU_WSLOW_DELTA = round(CFU_DROP * CFU_PASSTHROUGH * CFU_CREDIBILITY, 3)
# = round(0.030 x 0.25 x 0.60, 3) = round(0.0045, 3) = 0.004

# --- (c) NEW: the deaths-to-cases anomaly, SPLIT between the metrics ---------
# Measured (evidence JSON -> death_signals.dc_anomaly).  The cohort week's full
# dual-route totals are 398 cases / 247 deaths, d:c = 0.621, against a
# previous-four-complete-weeks mean d:c of 0.5742 (weeks ending 2026-11-29,
# 12-06, 12-13, 12-20).  The same anomaly stated two equivalent ways:
#     deaths:  247 - 0.5742 x 398 = +18.4 excess deaths  (+7.47% of the week)
#     cases:   398 - 247 / 0.5742 = -32.1 deficit cases  (-7.47% of implied)
# Either way the week's cases and deaths have moved apart by ~7.5%.  A national
# cumulative series cannot say which side moved: the repository carries no onset
# date, no date of death and no provincial split.  Both readings are reporting
# delay -- case confirmation running late, or death attribution running back
# over older cases -- so the anomaly is priced as w_slow and SPLIT.
DC_ANOMALY_SHARE = 0.0747      # measured, both metrics (same number by
                               # construction)
DC_PASSTHROUGH = 0.20          # CALIBRATION: the 2026-12-08 run measured an
                               # anomaly of +40.4 deaths on a 302-death week
                               # (13.38%) and put +0.027 on the death w_slow,
                               # i.e. a passthrough of 0.027/0.1338 = 0.202.
                               # The same passthrough is reused so that this
                               # week's increment is on the same scale as the
                               # one the series has already published once.
# The split.  In the 2026-12-08 episode the anomaly arrived as a DEATH SPIKE on
# a flat case count, and 100% of it was loaded onto deaths.  This week it
# arrives the other way round: against the previous four complete weeks' means,
# deaths are only 5.6% low (247 vs 261.75) while cases are 12.7% low (398 vs
# 455.75).  The excess movement is on the CASE side, so the majority share goes
# there -- but not all of it, because the one directly observed restatement in
# the whole series this week is a DEATH one (2026-12-24: the mirror's cumulative
# total rose by 47 where the same sitrep's "new today" cell read 43, a +4
# retrospective death addition; evidence JSON -> second_route.reconciliation).
DC_SPLIT_CASES = 0.55
DC_SPLIT_DEATHS = 0.45
DC_WSLOW_DELTA_CASES = round(DC_ANOMALY_SHARE * DC_PASSTHROUGH * DC_SPLIT_CASES, 3)
DC_WSLOW_DELTA_DEATHS = round(DC_ANOMALY_SHARE * DC_PASSTHROUGH * DC_SPLIT_DEATHS, 3)

# --- (d) the structural bases, carried unchanged ----------------------------
# cases  0.172: the pre-access, pre-CFU level the series has carried since
#               2026-11-24.
# deaths 0.448: the structural level, floored by the fact that the majority of
#               recent EVD deaths in this outbreak occur in communities rather
#               than in treatment centres and are therefore confirmed
#               post-mortem and attributed retrospectively (WHO DON622, carried
#               from earlier runs as a magnitude benchmark).
WSLOW_STRUCTURAL = dict(cases=0.172, deaths=0.448)

WSLOW = dict(
    cases=round(WSLOW_STRUCTURAL["cases"] + ACCESS_WSLOW_DELTA
                + CFU_WSLOW_DELTA + DC_WSLOW_DELTA_CASES, 3),
    deaths=round(WSLOW_STRUCTURAL["deaths"] + ACCESS_WSLOW_DELTA
                 + CFU_WSLOW_DELTA + DC_WSLOW_DELTA_DEATHS, 3),
)

PARAMS = {
    "cases": dict(
        # mu1 8.2 d: MU1_MULT is at the floor (unfloored 0.914), so the base is
        # carried.  The BAND is widened at the low end only, 6.4 -> 6.1, so that
        # it still spans the most adverse single gauge window at FULL weight
        # (8.2 x 0.748 = 6.13); the top is held at 12.8, which spans the
        # clean-baseline reading at full weight (8.2 x 1.058 = 8.68) with a
        # large margin for the "narrower net" reading, under which the true
        # delay is LONGER than the gauge suggests.
        mu1_med=round(MU1_BASE["cases"] * MU1_MULT, 1), mu1_lo90=6.1, mu1_hi90=12.8,
        c1=0.65,
        # mu2 / c2 HELD for a seventh run.  Neither the contact-follow-up
        # reversal nor the d:c anomaly says anything about how LONG the slow
        # pathway is, only how much mass travels it; that ambiguity belongs in
        # w_slow's sd, not in mu2.
        mu2_med=24.0, mu2_lo90=15.0, mu2_hi90=36.0, c2=0.50,
        # w_slow 0.208 -> 0.209: the CFU unwind (-0.007) is slightly more than
        # offset by the new d:c case-deficit share (+0.008).
        # sd 0.112 -> 0.115, widened for the new DC_SPLIT judgment (priced over
        # its whole 0-1 range in 4.8).
        w_slow_mean=WSLOW["cases"], w_slow_sd=0.115,
    ),
    "deaths": dict(
        mu1_med=round(MU1_BASE["deaths"] * MU1_MULT, 1), mu1_lo90=4.4, mu1_hi90=9.2,
        c1=0.70,
        mu2_med=20.5, mu2_lo90=13.0, mu2_hi90=31.5, c2=0.55,
        # w_slow 0.484 -> 0.484: CFU unwind (-0.007) against the d:c death-excess
        # share (+0.007) -- they cancel to the third decimal.  The 2026-12-22 run unwound the last +0.002 of the
        # 2026-12-08 d:c increment on a measured excess of -5.1; one week later
        # the excess is +18.4, so that unwind was a week early and the increment
        # returns -- smaller, and now sharing the anomaly with the case side.
        # sd 0.160 -> 0.162 for the same DC_SPLIT judgment.
        w_slow_mean=WSLOW["deaths"], w_slow_sd=0.162,
    ),
}

# =====================================================================
# within-week occurrence growth r (weekly factor)
# =====================================================================
# Five case views (evidence JSON -> r_views.cases):
#   full week on previous (both dual-route)      398/431          = 0.923
#   Mon-Fri like-for-like                        292/288          = 1.014
#   two weeks, full                              (398/438)^0.5    = 0.953
#   full week vs the previous FOUR weeks' mean   398/455.75       = 0.873
#   four weeks on the previous four, per week                     = 1.000
# mean of the five = 0.953 (deaths 1.021).  r is HELD at 0.95, as in the
# 2026-12-22 run, which the five-view mean supports almost exactly.
# The band's UPPER tail still carries more weight than the lower: if the
# Christmas week, the constrained zones and the contact-follow-up shortfall are
# suppressing REPORTING, part of the apparent case decline is an artefact and
# the true r is nearer 1.  r is SHARED and CASE-LED: reading the death
# report-date movement (views 0.944-1.133) as occurrence growth would
# double-count it against the w_slow argument above.  It is counted once, as
# delay.  Charniga et al. (2024), arXiv:2405.08841, is the reason r is carried
# explicitly rather than folded into the delay distribution.
R_MED, R_LO90, R_HI90 = 0.95, 0.85, 1.05

# =====================================================================
# report availability and the horizon-0 data cut
# =====================================================================
# Day 0 = Mon 2026-12-21.  INSP publishes daily; the report closing week +k has
# an effective data cut of (6 + 7k) - L - H_k days after day 0, with L the
# publication lag.
#
# FOR THE FIRST TIME IN THIS SERIES THE HORIZON-0 CUT IS OBSERVED, NOT BET ON.
# The report closing the cohort week is sitrep N227 dated Sunday 2026-12-27;
# the metadata records its post URL, its PDF and its parsed values (59 cases /
# 26 deaths).  Sitrep numbering is daily and unbroken through the cohort Sunday
# -- N221 = 12-21 ... N227 = 12-27, the 79th consecutive daily report since
# N148 = 2026-10-09 (227 - 148 = 79 numbers over 79 days).  So:
P_CUT = {6: 1.0}
# The EIGHT earlier horizon-0 bets in this series (0.93, 0.96, 0.97, 0.975,
# 0.965, 0.975, 0.98, 0.98) all resolved correctly, the last of them this week:
# N220 dated 2026-12-20 exists.  That record is why the bet was at 0.98; it is
# not why P_CUT is 1.0 here -- the report itself is in the repository.
LAG_LO, LAG_HI = 0.5, 2.0   # publication lag L ~ U(lo, hi) days, HELD for a
                            # seventh run.  This is INSP's INTERNAL data cut
                            # inside the report -- how far back the figures in a
                            # report dated day D actually reach -- which no
                            # amount of feed freshness can reveal.

# =====================================================================
# the holiday terms -- re-scoped, and for the first time tested in-repo
# =====================================================================
# The cohort week (Mon 2026-12-21 - Sun 2026-12-27) CONTAINS Christmas Day
# (Friday 25 December) and Boxing Day, so this is the first week in the series
# for which the feed itself can be asked what a major holiday does to it.
#
# WHAT THE TEST SAYS (evidence JSON -> holiday.xmas_days): each day of the
# holiday block against its day-of-week expectation inside its own week --
#     24 Dec  cases +24.1%   deaths +33.7%
#     25 Dec  cases  +2.8%   deaths +43.8%
#     26 Dec  cases -12.2%   deaths  -4.7%
#     27 Dec  cases  -0.6%   deaths -28.6%
# Mean over the four days: cases +3.5%, deaths +11.1%.  There is NO net holiday
# deficit in the reported daily counts -- a bulge on the 24th/25th and a dip on
# the 26th/27th, i.e. the holiday REDISTRIBUTES reported counts inside the week
# rather than losing them.  That is consistent with the two DRC public holidays
# testable earlier in the series (Independence Day, Parents' Day), neither of
# which shows a dip, and with the complete absence of a weekend deficit in this
# feed (Saturday factor 0.942, Sunday 1.044).
#
# WHAT STILL JUSTIFIES A SMALL TERM: the 26 December report (N226) is visibly
# ABBREVIATED.  The metadata records only three of the four live indicators for
# it -- the recovered-cases column is absent entirely -- and its suspect-pool
# value is 229 against a 42-day range of 846-2208.  A report that drops a whole
# indicator is a report compiled under reduced staffing, and the quantity this
# model needs is not the count printed on the day but how far back that day's
# figures reach.
#
# Hence TWO small, separately named terms:
COHORT_HOLIDAY_MAX = 0.5    # k = 0 only.  Christmas falls on cohort day 5 and
                            # Boxing Day on day 6, so the LAST TWO DAYS of the
                            # cohort week -- the ones that dominate horizon 0 --
                            # are compiled over the holiday.  Drawn U(0, 0.5),
                            # central 0.25 d.  Priced 0 / 0.5 / 1.0 in 4.8.
HOLIDAY_SHIFT_MAX = 0.75    # k = +1 only (week ending 2027-01-03, containing
                            # New Year's Day on Friday 1 January).  Cut from the
                            # 2026-12-22 run's 1.0 d because the in-repo
                            # Christmas test above did not find the effect that
                            # term was priced against.
HOLIDAY_WEEKS = (1,)        # +2 (week ending 2027-01-10) is RELEASED: last
                            # week's run applied the term to +1 and +2; nothing
                            # in the 2027-01-04 .. 01-10 week is a holiday, and
                            # the Christmas test gives no reason to assume a
                            # fortnight-long drag.
#
# COUNTER-EFFECT, not modelled, stated.  ECDC describes the DRC data as "under
# continuous review and harmonisation", and end-of-year harmonisation exercises
# tend to RELEASE backlog rather than hold it, which would move mass the other
# way.  (ECDC has itself paused: its 23 December update says the next is
# 7 January.  That is ECDC's own cadence, not INSP's, and is weak corroboration
# only -- INSP has published daily throughout.)  The two effects are not
# separable here, which is why both terms are capped low and drawn from zero.

# =====================================================================
# weekend completion factors -- NOT USED THIS WEEK
# =====================================================================
# The cohort week is 7/7 observed: Mon-Fri by cumulative differencing to the
# anchor, and BOTH weekend days by the second route (sitreps N226 and N227 in
# the metadata fallback blocks).  No completion is required for the implied
# count block, and these factors therefore enter NOTHING, published or
# contextual.  They are re-estimated and recorded only because the rule's
# documented trigger has fired.
#
# THE TRIGGER.  The rule was 1 + 0.75 x (median of all observations - 1).  It
# has now under-predicted the cohort Sunday THREE times running in the same
# direction on both metrics:
#     2026-11-29  -21.5% / -27.1%
#     2026-12-13   -7.8% /  -7.2%
#     2026-12-20  (published 1.033 / 0.912 against realised 1.169 / 1.033)
# The 2026-12-22 run wrote the trigger down explicitly: "a third consecutive
# under-prediction in the same direction should move the shrink factor from
# 0.75 toward 1.0".  It has, so it does.
WEEKEND_SHRINK = 0.90       # was 0.75
# Observed day-of-week medians over the n = 10 complete weeks used throughout
# (evidence JSON -> dow_factors), NOT carried from the previous run.
SUN_MEDIAN_OBS = dict(cases=1.044, deaths=1.032)
SAT_MEDIAN_OBS = dict(cases=0.942, deaths=1.011)
SUN_FACTOR = {m: round(1 + WEEKEND_SHRINK * (v - 1), 3)
              for m, v in SUN_MEDIAN_OBS.items()}
SAT_FACTOR = {m: round(1 + WEEKEND_SHRINK * (v - 1), 3)
              for m, v in SAT_MEDIAN_OBS.items()}

# The SECOND-ROUTE weekend (metadata insp_fallback / insp_gap_fallbacks).
SECOND_ROUTE_SAT = dict(cases=47, deaths=34)    # sitrep N226, 2026-12-26
SECOND_ROUTE_SUN = dict(cases=59, deaths=26)    # sitrep N227, 2026-12-27

# =====================================================================
# permanent never-captured fraction: IMPORTED, used ONLY for the legacy-basis
# reconciliation and one context line on implied counts.  Enters NO published
# value (see DENOMINATOR at the top).
# =====================================================================
WNEVER_SRC_PREFERRED = "2026-12-29_full.csv"
WNEVER_SD_INFLATION_PER_WEEK_STALE = 1.15

# =====================================================================


def load_frame():
    """anchor, cohort week and horizon grid, re-derived from the series itself"""
    rows = list(csv.DictReader(DAILY.open()))
    cum = []
    for r in rows:
        c, d_ = r[CASES], r[DEATHS]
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
            sd = (float(r["hi90"]) - float(r["lo90"])) / 3.29   # normal-equiv sd
            out[r["metric"]] = dict(mean=float(r["median"]), sd=sd * infl, raw_sd=sd,
                                    anchor=r["anchor_date"], stale_days=stale_days,
                                    inflation=infl)
    return out


def load_wnever(anchor_date):
    src = UNDERREP_DIR / WNEVER_SRC_PREFERRED
    if not src.exists():
        src = sorted(UNDERREP_DIR.glob("*_full.csv"))[-1]
    return src, hashlib.md5(src.read_bytes()).hexdigest(), \
        read_wnever_file(src, anchor_date)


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
               holiday=HOLIDAY_SHIFT_MAX / 2.0,
               cohort_holiday=COHORT_HOLIDAY_MAX / 2.0,
               holiday_weeks=HOLIDAY_WEEKS):
    """q_j at central parameters: P(first reported in report-week j),
    over events that are EVER reported."""
    cut0 = sum(day * pr for day, pr in (pcut or P_CUT).items())
    w = np.array([r ** (j / 7.0) for j in range(7)])
    w /= w.sum()
    qs, prev = [], 0.0
    for k in range(nweeks):
        cut = (cut0 - cohort_holiday) if k == 0 else 6.0 + 7.0 * k
        cut -= lag
        if k in holiday_weeks:
            cut -= holiday
        F = ((1 - p["w_slow_mean"]) * gamma_cdf(cut - np.arange(7),
                                                p["mu1_med"], p["c1"])
             + p["w_slow_mean"] * gamma_cdf(cut - np.arange(7),
                                            p["mu2_med"], p["c2"]))
        c = float((w * F).sum())
        qs.append(max(c - prev, 0.0))
        prev = max(c, prev)
    return qs


def run(metric, rng, params=None, r_override=None, cut0_override=None,
        pcut_override=None, holiday_max=None, cohort_holiday_max=None,
        holiday_weeks=None, verbose=True):
    p = params or PARAMS[metric]
    n = N_DRAWS
    hmax = HOLIDAY_SHIFT_MAX if holiday_max is None else holiday_max
    chmax = COHORT_HOLIDAY_MAX if cohort_holiday_max is None else cohort_holiday_max
    hweeks = HOLIDAY_WEEKS if holiday_weeks is None else holiday_weeks

    mu1 = lognormal_draws(rng, p["mu1_med"], p["mu1_lo90"], p["mu1_hi90"], n)
    mu2 = lognormal_draws(rng, p["mu2_med"], p["mu2_lo90"], p["mu2_hi90"], n)
    w_slow = beta_draws(rng, p["w_slow_mean"], p["w_slow_sd"], n)
    r = (lognormal_draws(rng, R_MED, R_LO90, R_HI90, n) if r_override is None
         else np.full(n, float(r_override)))
    lag = rng.uniform(LAG_LO, LAG_HI, n)
    hol = rng.uniform(0.0, hmax, n) if hmax > 0 else np.zeros(n)
    chol = rng.uniform(0.0, chmax, n) if chmax > 0 else np.zeros(n)
    cut0_day = (np.full(n, float(cut0_override)) if cut0_override is not None
                else draw_cut0(rng, n, pcut_override))

    i = np.arange(7)[:, None]                 # onset day inside the cohort week
    wts = r[None, :] ** (i / 7.0)
    wts = wts / wts.sum(axis=0, keepdims=True)

    C = np.empty((5, n))
    for k in range(5):
        cut = (cut0_day - chol) if k == 0 else np.full(n, 6.0 + 7.0 * k)
        cut = cut - lag
        if k in hweeks:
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
        qs = weekly_pmf(p, R_MED, pcut=pcut_override, holiday=hmax / 2.0,
                        cohort_holiday=chmax / 2.0, holiday_weeks=hweeks)
        print(f"\n--- DRC {metric} ---")
        print(f"  central: mu1={p['mu1_med']} ({p['mu1_lo90']}-{p['mu1_hi90']}) "
              f"c1={p['c1']}  mu2={p['mu2_med']} c2={p['c2']}  "
              f"w_slow={p['w_slow_mean']} (sd {p['w_slow_sd']})  implied mean delay "
              f"{(1 - p['w_slow_mean']) * p['mu1_med'] + p['w_slow_mean'] * p['mu2_med']:.2f} d")
        print(f"  MC mean delay: median {np.median(md):.2f} d  "
              f"90% {np.percentile(md, 5):.2f}-{np.percentile(md, 95):.2f}")
        print("  weekly PMF q_j: " + "  ".join(f"q{j}={v:.3f}"
                                               for j, v in enumerate(qs)))
        print("  C_k medians: " + "  ".join(f"C{k}={np.median(C[k]):.3f}"
                                            for k in range(5)))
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
    """Report-date flow in the cohort week.

    Mon-Fri come from the cumulative series by differencing; the two weekend
    days come from the SECOND ROUTE (sitreps N226 / N227 in the metadata),
    which has matched the mirror's own daily increment on 18 of the 20 days
    where both routes exist since the N206 layout change.  No day is completed
    by a day-of-week factor this week.
    """
    rows = {date.fromisoformat(r["date"]): r for r in csv.DictReader(DAILY.open())}
    cwe, cws = frame["current_week_ending"], frame["cohort_start"]
    out = {}
    for metric, col in (("cases", CASES), ("deaths", DEATHS)):
        obs_end = max(k for k in rows if k <= cwe and rows[k][col])
        n_obs = (obs_end - cws).days + 1
        lb = max(k for k in rows if k < cws and rows[k][col])   # left boundary
        obs = int(rows[obs_end][col]) - int(rows[lb][col])
        sr_sat = SECOND_ROUTE_SAT[metric]
        sr_sun = SECOND_ROUTE_SUN[metric]
        out[metric] = dict(observed_csv=obs, observed_days_csv=n_obs,
                           obs_end=str(obs_end), left_bound=str(lb),
                           second_route_sat=sr_sat, second_route_sun=sr_sun,
                           completed=obs + sr_sat + sr_sun,
                           completion_method="dual route, 7/7 observed")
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
          f"{frame['n_flow_obs']}/7 days of FLOW observed by cumulative "
          f"differencing, the remaining 2 by the second route)")
    assert frame["n_flow_obs"] == 5, "frame changed: the cohort week is no longer 5/7 in the CSV"
    assert frame["anchor_date"] < frame["current_week_ending"]
    assert frame["anchor_date"].strftime("%a") == "Fri"
    print(f"horizon-0 closing report IS OBSERVED: sitrep N227 dated "
          f"{frame['current_week_ending']} is in the metadata; P(cut day) = {P_CUT}")
    print("horizons             = "
          + "  ".join(f"+{k} {frame['horizons'][k]}" for k in range(1, 5)))
    print(f"Little's-law readings vs the PRE-EPISODE week to 2026-11-15 "
          f"{LITTLE_READINGS} -> ratio {LITTLE_RATIO:.3f}, weight {LITTLE_WEIGHT}, "
          f"floor {MU1_MULT_FLOOR} -> mu1 multiplier {MU1_MULT:.4f} "
          f"(unfloored {MU1_MULT_UNFLOORED:.4f} -- THE FLOOR BINDS; the same "
          f"gauge against clean pre-congestion baselines reads "
          f"{GAUGE_CLEAN_BASELINE_MEAN})")
    print(f"w_slow cases  = {WSLOW_STRUCTURAL['cases']} (structural) "
          f"+ {ACCESS_WSLOW_DELTA} (access) + {CFU_WSLOW_DELTA} (CFU) "
          f"+ {DC_WSLOW_DELTA_CASES} (d:c case share) = {WSLOW['cases']}")
    print(f"w_slow deaths = {WSLOW_STRUCTURAL['deaths']} (structural) "
          f"+ {ACCESS_WSLOW_DELTA} (access) + {CFU_WSLOW_DELTA} (CFU) "
          f"+ {DC_WSLOW_DELTA_DEATHS} (d:c death share) = {WSLOW['deaths']}")
    print(f"w_never imported from {src.name} (md5 {md5}) -- "
          f"LEGACY RECONCILIATION ONLY: {wnever}")

    res = {m: run(m, rng) for m in ("cases", "deaths")}

    # ---------------------------------------------------------------- CSV ---
    cwe = frame["current_week_ending"]
    lines = [",".join(HEADER)]
    stem = [str(FORECAST_DATE), str(frame["anchor_date"]), str(cwe), "DRC"]
    for metric in ("cases", "deaths"):
        R = res[metric]
        lines.append(",".join(stem + [metric, "unreported_this_week", "0",
                                      str(cwe)] + qrow(R["unrep"])))
        for k in range(1, 5):
            lines.append(",".join(stem + [metric, "late_report_fraction", f"+{k}",
                                          str(frame["horizons"][k])]
                                  + qrow(R["late"][k])))
        for k in range(1, 5):
            lines.append(",".join(stem + [metric, "still_unreported_fraction",
                                          f"+{k}", str(frame["horizons"][k])]
                                  + qrow(R["still"][k])))
    OUT_CSV.write_text("\n".join(lines) + "\n")
    print(f"\nwrote {OUT_CSV}  ({len(lines) - 1} data rows)")

    # ------------------------------------------------- implied counts (7) ---
    flow = cohort_flow(frame)
    implied = {}
    for metric in ("cases", "deaths"):
        qs = res[metric]["qs"]
        M = sum(q * R_MED ** (-k) for k, q in enumerate(qs))
        comp = flow[metric]["completed"]
        N = comp / M
        implied[metric] = dict(
            observed_csv=flow[metric]["observed_csv"],
            second_route_sat=flow[metric]["second_route_sat"],
            second_route_sun=flow[metric]["second_route_sun"],
            completed_week=comp, M=round(M, 4), N=round(N, 1),
            on_time=round(N * qs[0], 1),
            late={f"+{k}": round(N * qs[k], 1) for k in range(1, 5)},
            very_late=round(N * (1 - sum(qs[:5])), 1))
    print("\nimplied counts (context only):", json.dumps(implied, indent=1))

    # -------------------------------------------- legacy-basis bridge (5) ---
    legacy = {}
    for metric in ("cases", "deaths"):
        wn = wnever[metric]["mean"]
        R = res[metric]
        legacy[metric] = dict(
            w_never=wn,
            unreported=round(float(np.median(1 - (1 - wn) * R["C"][0])), 3),
            still4=round(float(np.median(1 - (1 - wn) * R["C"][4])), 3),
            late={f"+{k}": round(float(np.median((1 - wn) * R["late"][k])), 3)
                  for k in range(1, 5)},
            true_cohort=round(implied[metric]["N"] / (1 - wn), 0))
    print("\nlegacy-basis reconciliation (NOT published):", json.dumps(legacy, indent=1))

    # ------------------------------------------------------ sensitivity ----
    sens = {}
    for label, kw in (
            ("r=0.85", dict(r_override=0.85)),
            ("r=0.95 (published)", dict(r_override=0.95)),
            ("r=1.05", dict(r_override=1.05)),
            ("cut day 6 (published, OBSERVED)", dict(cut0_override=6)),
            ("cut day 5 (counterfactual: no Sunday report)",
             dict(cut0_override=5)),
            ("2026-12-22's 0.98/0.02 bet", dict(pcut_override=PRIOR_P_CUT)),
            ("cohort-week holiday term OFF", dict(cohort_holiday_max=0.0)),
            ("cohort-week holiday U(0,1.0)", dict(cohort_holiday_max=1.0)),
            ("New Year term OFF", dict(holiday_max=0.0)),
            ("New Year term U(0,1.5)", dict(holiday_max=1.5)),
            ("2026-12-22 holiday scoping (+1 and +2, 1.0 d)",
             dict(holiday_max=1.0, holiday_weeks=(1, 2))),
    ):
        r2 = np.random.default_rng(SEED + 7)
        sens[label] = {m: dict(
            unrep=round(float(np.median(run(m, r2, verbose=False, **kw)["unrep"])), 4))
            for m in ("cases", "deaths")}
        r2 = np.random.default_rng(SEED + 7)
        for m in ("cases", "deaths"):
            o = run(m, r2, verbose=False, **kw)
            sens[label][m]["late1"] = round(float(np.median(o["late"][1])), 4)
            sens[label][m]["still4"] = round(float(np.median(o["still"][4])), 4)

    def variant(metric, **over):
        p = dict(PARAMS[metric]); p.update(over)
        r2 = np.random.default_rng(SEED + 11)
        o = run(metric, r2, params=p, verbose=False)
        return dict(unrep=round(float(np.median(o["unrep"])), 4),
                    late1=round(float(np.median(o["late"][1])), 4),
                    still4=round(float(np.median(o["still"][4])), 4))

    mu1_sens = {}
    for label, mult in (("w=0 (no gauge move)", 1.0),
                        ("published: floor 1.00", MU1_MULT),
                        ("floor OFF (gauge at weight 0.40)", MU1_MULT_UNFLOORED),
                        ("gauge at FULL weight", LITTLE_RATIO),
                        ("most adverse single window, full weight",
                         GAUGE_MOST_ADVERSE_WINDOW),
                        ("clean baselines at 0.40 weight",
                         1 + LITTLE_WEIGHT * (GAUGE_CLEAN_BASELINE_MEAN - 1)),
                        ("clean baselines at full weight",
                         GAUGE_CLEAN_BASELINE_MEAN)):
        mu1_sens[label] = dict(
            multiplier=round(mult, 4),
            cases=variant("cases", mu1_med=round(MU1_BASE["cases"] * mult, 2)),
            deaths=variant("deaths", mu1_med=round(MU1_BASE["deaths"] * mult, 2)))

    cfu_sens = {}
    for pt in (0.0, 0.10, CFU_PASSTHROUGH, 0.50, 1.00):
        dlt = round(CFU_DROP * pt * CFU_CREDIBILITY, 4)
        cfu_sens[f"passthrough={pt}"] = dict(
            increment=dlt,
            cases=variant("cases", w_slow_mean=round(
                WSLOW["cases"] - CFU_WSLOW_DELTA + dlt, 4)),
            deaths=variant("deaths", w_slow_mean=round(
                WSLOW["deaths"] - CFU_WSLOW_DELTA + dlt, 4)))

    dc_sens = {}
    for sc in (0.0, 0.25, DC_SPLIT_CASES, 0.75, 1.0):
        dc = round(DC_ANOMALY_SHARE * DC_PASSTHROUGH * sc, 4)
        dd = round(DC_ANOMALY_SHARE * DC_PASSTHROUGH * (1 - sc), 4)
        dc_sens[f"split_cases={sc}"] = dict(
            delta_cases=dc, delta_deaths=dd,
            cases=variant("cases", w_slow_mean=round(
                WSLOW["cases"] - DC_WSLOW_DELTA_CASES + dc, 4)),
            deaths=variant("deaths", w_slow_mean=round(
                WSLOW["deaths"] - DC_WSLOW_DELTA_DEATHS + dd, 4)))
    dc_sens["anomaly absent (passthrough 0)"] = dict(
        delta_cases=0.0, delta_deaths=0.0,
        cases=variant("cases", w_slow_mean=round(
            WSLOW["cases"] - DC_WSLOW_DELTA_CASES, 4)),
        deaths=variant("deaths", w_slow_mean=round(
            WSLOW["deaths"] - DC_WSLOW_DELTA_DEATHS, 4)))

    access_sens = {}
    for share in (0.0, 0.05, ACCESS_SHARE_NATIONAL, 0.20, 0.40):
        dlt = round(share * ACCESS_WEEK_OVERLAP * ACCESS_CREDIBILITY, 4)
        access_sens[f"share={share}"] = dict(
            increment=dlt,
            cases=variant("cases", w_slow_mean=round(
                WSLOW["cases"] - ACCESS_WSLOW_DELTA + dlt, 4)),
            deaths=variant("deaths", w_slow_mean=round(
                WSLOW["deaths"] - ACCESS_WSLOW_DELTA + dlt, 4)))

    # ---------------------------------------- week-on-week attribution (4.9)
    attrib = {}
    for label, p_over, kw in (
            ("published (this run)", {}, {}),
            ("w_slow held at 2026-12-22",
             dict(cases=dict(w_slow_mean=PRIOR["cases"]["w_slow"]),
                  deaths=dict(w_slow_mean=PRIOR["deaths"]["w_slow"])), {}),
            ("mu1 band held at 2026-12-22",
             dict(cases=dict(mu1_lo90=PRIOR["cases"]["mu1_lo90"]),
                  deaths=dict(mu1_lo90=PRIOR["deaths"]["mu1_lo90"])), {}),
            ("2026-12-22 cut bet + its holiday scoping", {},
             dict(pcut_override=PRIOR_P_CUT, cohort_holiday_max=0.0,
                  holiday_max=PRIOR_HOLIDAY_MAX,
                  holiday_weeks=PRIOR_HOLIDAY_WEEKS)),
            ("ALL 2026-12-22 parameters",
             dict(cases=dict(w_slow_mean=PRIOR["cases"]["w_slow"],
                             w_slow_sd=PRIOR["cases"]["w_slow_sd"],
                             mu1_lo90=PRIOR["cases"]["mu1_lo90"]),
                  deaths=dict(w_slow_mean=PRIOR["deaths"]["w_slow"],
                              w_slow_sd=PRIOR["deaths"]["w_slow_sd"],
                              mu1_lo90=PRIOR["deaths"]["mu1_lo90"])),
             dict(pcut_override=PRIOR_P_CUT, cohort_holiday_max=0.0,
                  holiday_max=PRIOR_HOLIDAY_MAX,
                  holiday_weeks=PRIOR_HOLIDAY_WEEKS)),
    ):
        row = {}
        for m in ("cases", "deaths"):
            p = dict(PARAMS[m]); p.update(p_over.get(m, {}))
            r2 = np.random.default_rng(SEED + 13)
            o = run(m, r2, params=p, verbose=False, **kw)
            row[m] = dict(unrep=round(float(np.median(o["unrep"])), 4),
                          late1=round(float(np.median(o["late"][1])), 4),
                          still4=round(float(np.median(o["still"][4])), 4))
        attrib[label] = row

    print("\nsensitivity:", json.dumps(sens, indent=1))
    print("\nmu1 sensitivity:", json.dumps(mu1_sens, indent=1))
    print("\nCFU sensitivity:", json.dumps(cfu_sens, indent=1))
    print("\nd:c split sensitivity:", json.dumps(dc_sens, indent=1))
    print("\naccess sensitivity:", json.dumps(access_sens, indent=1))
    print("\nattribution:", json.dumps(attrib, indent=1))

    # ----------------------------------------------------- params record ---
    out = dict(
        generated_by="reasoning/code/late_reporting_nowcast_2026-12-29.py",
        forecast_date=str(FORECAST_DATE), info_cutoff=INFO_CUTOFF,
        seed=SEED, n_draws=N_DRAWS,
        denominator="eventually-reported cohort (NO w_never factor)",
        frame={k: (str(v) if not isinstance(v, (int, dict)) else v)
               for k, v in frame.items()},
        horizons={f"+{k}": str(v) for k, v in frame["horizons"].items() if k},
        params=PARAMS,
        wslow_decomposition=dict(
            structural=WSLOW_STRUCTURAL,
            access=dict(share=ACCESS_SHARE_NATIONAL, overlap=ACCESS_WEEK_OVERLAP,
                        credibility=ACCESS_CREDIBILITY, delta=ACCESS_WSLOW_DELTA),
            cfu=dict(base=CFU_BASE, now=CFU_NOW, drop=CFU_DROP,
                     passthrough=CFU_PASSTHROUGH, credibility=CFU_CREDIBILITY,
                     delta=CFU_WSLOW_DELTA,
                     source="ECDC dated updates 10 Dec / 23 Dec 2026"),
            dc=dict(anomaly_share=DC_ANOMALY_SHARE, passthrough=DC_PASSTHROUGH,
                    split_cases=DC_SPLIT_CASES, split_deaths=DC_SPLIT_DEATHS,
                    delta_cases=DC_WSLOW_DELTA_CASES,
                    delta_deaths=DC_WSLOW_DELTA_DEATHS),
            total=WSLOW),
        mu1=dict(base=MU1_BASE, readings=list(LITTLE_READINGS),
                 ratio=round(LITTLE_RATIO, 4), weight=LITTLE_WEIGHT,
                 floor=MU1_MULT_FLOOR, multiplier=round(MU1_MULT, 4),
                 unfloored=round(MU1_MULT_UNFLOORED, 4),
                 floor_binds=bool(MU1_MULT > MU1_MULT_UNFLOORED),
                 clean_baseline_mean=GAUGE_CLEAN_BASELINE_MEAN,
                 most_adverse_window=GAUGE_MOST_ADVERSE_WINDOW),
        r=dict(med=R_MED, lo90=R_LO90, hi90=R_HI90, shared=True, case_led=True),
        availability=dict(p_cut=P_CUT, observed=True,
                          closing_sitrep="N227 dated 2026-12-27",
                          lag_lo=LAG_LO, lag_hi=LAG_HI),
        holiday=dict(cohort_week_max=COHORT_HOLIDAY_MAX,
                     catchup_max=HOLIDAY_SHIFT_MAX,
                     catchup_weeks=list(HOLIDAY_WEEKS)),
        weekend_rule=dict(shrink=WEEKEND_SHRINK, sat=SAT_FACTOR, sun=SUN_FACTOR,
                          used=False,
                          note="cohort week is 7/7 observed; factors enter nothing"),
        second_route=dict(sat=SECOND_ROUTE_SAT, sun=SECOND_ROUTE_SUN),
        cohort_flow=flow, implied_counts=implied,
        legacy_basis=legacy,
        wnever_source=dict(file=src.name, md5=md5, values=wnever),
        sensitivity=dict(headline=sens, mu1=mu1_sens, cfu=cfu_sens,
                         dc_split=dc_sens, access=access_sens,
                         attribution=attrib),
        evidence_md5=evid["md5"],
        published=dict(
            {m: dict(unreported_this_week=float(np.median(res[m]["unrep"])),
                     late={f"+{k}": float(np.median(res[m]["late"][k]))
                           for k in range(1, 5)},
                     still={f"+{k}": float(np.median(res[m]["still"][k]))
                            for k in range(1, 5)},
                     C_medians=[float(np.median(res[m]["C"][k])) for k in range(5)],
                     q=res[m]["qs"])
             for m in ("cases", "deaths")}),
        csv_md5=hashlib.md5(OUT_CSV.read_bytes()).hexdigest(),
    )
    OUT_JSON.write_text(json.dumps(out, indent=1, default=str))
    print(f"\nwrote {OUT_JSON}")
    print(f"CSV md5 = {out['csv_md5']}")

    print("\n--- headline ---")
    for m in ("cases", "deaths"):
        u = res[m]["unrep"]
        print(f"  {m:6s} unreported_this_week median "
              f"{np.median(u):.3f}  50% {np.percentile(u, 25):.3f}-"
              f"{np.percentile(u, 75):.3f}  90% {np.percentile(u, 5):.3f}-"
              f"{np.percentile(u, 95):.3f}")
        print("          late  " + "  ".join(
            f"+{k}={np.median(res[m]['late'][k]):.3f}" for k in range(1, 5)))
        print("          still " + "  ".join(
            f"+{k}={np.median(res[m]['still'][k]):.3f}" for k in range(1, 5)))


if __name__ == "__main__":
    main()
