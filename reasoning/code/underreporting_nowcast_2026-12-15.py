#!/usr/bin/env python3
"""
PRESENT-STATE UNDERREPORTING (ascertainment) NOWCAST -- DR Congo, 2026 Bundibugyo EVD.
forecast_date 2026-12-15   |   anchor_date 2026-12-12   |   country: DRC only.

Builds ONE Monte-Carlo distribution for the reporting rate rho = (ever reported)/(true)
per metric, then emits the three coherent monotone transforms of that SAME distribution:

    reporting_rate        = rho            in (0, 1]
    underreporting_rate   = 1 - rho        in [0, 1)
    underreporting_factor = 1 / rho        >= 1

The third is literally Gibbons' multiplication factor, "MF = 100/(percentage reported)".
Because the transforms are monotone, quantiles map directly and the bounds SWAP sides:
    underreporting_rate   loX = 1 - reporting_rate hiX
    underreporting_factor hiX = 1 / reporting_rate loX
Rounding is done ONCE, on reporting_rate, and the other two rows are derived from the
ROUNDED reporting-rate quantiles, so the three rows are the same distribution exactly at
the printed precision.

EVERY current-outbreak figure is recomputed from data/processed/ by
`underreporting_evidence_2026-12-15.py`.  Nothing about this outbreak's case or death
counts is hard-coded or taken from the web.  Every EXTERNAL number below is a benchmark,
a surveillance-performance indicator, a composition SHARE, a CONTACT-pool share, or an
external MODEL-BASED ASCERTAINMENT ESTIMATE, each cited inline and, with URL and fetch
date, in reasoning/2026-12-15_underreporting-full.md.

Every judgement call is a NAMED CONSTANT in the PARAMETERS block, with its evidence and
the direction each piece of evidence pushed it.

THE HEADLINE OF THIS RUN.  The AFRO channel -- unretrievable for five runs, opened last
run on a fifteen-week-old document -- delivered a CURRENT one.  WHO AFRO Weekly External
Situation Report 29 (data as of 2026-11-29, retrieved from IRIS and decoded) is the
newest situation report in the series and it carries the two things this build has been
short of for months: a CURRENT death-location split and, for the first time with
published denominators, a measurement of the DEATH-SIDE pipeline.
  (1) TWO measured community-death shares -- week 47 (158/241) and week 48 (157/250,
      62.8%) -- replace twelve days of carried value.  Week 48's denominator cross-walks
      EXACTLY to the ledger and the report's cumulative row matches ALL FOUR ledger
      columns.  Directly measured segments of `s` rise 26.3% -> 32.7%; the carried tail
      falls 654 deaths / 18 d -> 516 / 13 d.
  (2) THE CARRIED-FORWARD RULE IS SCORED A SECOND TIME AND IT ERRED: last run carried
      0.61661; the measured value over the first 404 deaths of that ground is 0.63852,
      an error of +0.02191 (3.55% relative) against +0.00228 the first time.  The rule
      under-states the community share, so the interval cut this leg earns is small.
  (3) `q` MOVES PROPERLY FOR THE FIRST TIME.  Safe-and-dignified-burial completion is
      1236/1374 (90.0%) in week 48 after 1241/1312 (94.6%) in week 47, with 871
      post-mortem swabs tested in the week (5.50 SDB requests and 3.48 post-mortem swabs
      per confirmed death).  S1's August "49% SDB-team coverage" -- the explicit reason
      `q` was held down for fifteen runs -- is superseded.
  (4) THE CASE-SIDE QUESTION THE LEDGER OPENED LAST RUN IS PARTLY ANSWERED.  SitRep 29
      measures the share of confirmed CASES first identified at death: 32% (wk 46),
      35% (wk 47), 33% (wk 48), "a share that has not improved since October" -- STABLE.
      A detection-composition shift big enough to drive the CFR up would have moved it.
      Meanwhile p_obs's drift DECELERATED (seven-reading span 0.0045 -> 0.0022, no longer
      monotone) and the 7-day incremental CFR FELL 0.6273 -> 0.5885.
  (5) PROVENANCE IS THE BEST IT HAS EVER BEEN.  Seven NEW mirror-vs-scrape conflicts
      (2026-12-06 .. 12-12) are not disagreements at all: all 14 rejected parser values
      equal the ledger's OWN daily increments, i.e. an independent parse of seven primary
      SitRep PDFs reproduces the mirror's increments 14/14.  FOUR external sources each
      match a DIFFERENT ledger row exactly.
  (6) AGAINST ALL OF THAT: the composition shift INTENSIFIED.  Nord-Kivu took 60.4% of
      the week's new cases and 61.8% of its new deaths, leads cases for a second week,
      and is the worst province on contact follow-up (73.2%) and now below Ituri on
      safe-burial completion (88.5% vs 97.4%).  Contact follow-up deteriorated on BOTH
      independent series.  And X1 did NOT update, so D6's vintage lag grows 1 d -> 8 d.
"""

import csv
import datetime as dt
import importlib.util
import os

import numpy as np

SEED = 20261215
N = 400_000
rng = np.random.default_rng(SEED)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
FORECAST_DATE = "2026-12-15"
COUNTRY = "DRC"
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")

# ========================================================================== PARAMETERS
# "PRIOR" = the value published by the 2026-12-01 run.

# --- p_obs: delay-adjusted CFR among ASCERTAINED cases ------------------------------
# CENTRE is computed from the repository, not set here (0.5088 this run, 0.5064 last).
# Only its logit spread is a judgement.
# PRIOR 0.182 (widened last run because the estimator had stopped being a plateau).
# CUT to 0.180 -- a small, partial reversal, because the thing that was widened for has
# half-resolved while a different disagreement has grown.
#   (-) narrowing, and these just outweigh:
#       * THE DRIFT DECELERATED.  Last run the seven newest expanding-window readings
#         spanned 0.0045 and were MONOTONE up; this run they span 0.0022 and are not
#         monotone (0.5076, 0.5076, 0.5073, 0.5083, 0.5095, 0.5094, 0.5088 -- it turned
#         back down over the last two days).
#       * THE 7-DAY INCREMENTAL CFR FELL, 0.6273 -> 0.5885, so the quantity that was
#         pulling the cumulative estimator up has eased; p_obs rose only +0.0024.
#       * the joint deaths+recoveries Poisson MLE agrees to FOUR decimals for a NINTH
#         consecutive run (0.5088 vs 0.5088) at kappa_hat 0.6073;
#       * the estimator re-run at last run's anchor returns 0.5064, reproducing the
#         2026-12-08 publication exactly -- a ninth clean retrospective reproduction;
#       * provenance: a FIFTH consecutive zero-day frontier gap, a NINTH clean
#         retrospective validation, zero monotonicity breaks, FOUR external sources each
#         matching a different ledger row exactly, and 14/14 increment reconciliation.
#   (+) widening:
#       * the free-delay Poisson back-calculation still sits ENTIRELY ABOVE the applied
#         value and its range WIDENED, 0.511-0.542 -> 0.513-0.559 (span 0.031 -> 0.046),
#         with the three shortest windows reading 0.540, 0.549 and 0.559.  The short
#         windows can read the recent period; the cumulative estimator cannot.
#       * the delay-pmf battery spread widened slightly: 0.5046 (fast) .. 0.5212 (slow),
#         onset-basis 0.5171.
#   Net: -0.002.
P_OBS_LOGIT_SD = 0.180

# --- p_bench: BDBV CFR under COMPLETE ascertainment ---------------------------------
# PRIOR mean 0.370, sd 0.082.  BOTH HELD for an ELEVENTH run.
# A targeted search on 2026-12-15 again found no new BDBV CFR study, no serosurvey and no
# capture-recapture analysis for this outbreak; no WHO RRA v6 and no new DON exist.  WHO
# AFRO SitRep 29 restates the outbreak's own crude CFR (49.2% as of 2026-11-29) and its
# resolved-outcome CFR (64.0%), both of which this build already computes from the
# ledger; neither is a complete-ascertainment benchmark.  The mean rests on B3g
# (de Padua & Akhmetzhanov, EID 2026;32(10)), the only ascertainment-ADJUSTED BDBV CFR:
# 0.314 (95% CrI 0.218-0.428) pre-intervention, 0.251 post, ~15% of cases
# under-ascertained, which pools the two primary BDBV investigations at
# (39+34)/((116+62)/0.85) = 0.349 rather than their uncorrected 73/178 = 0.410; held up
# from there by B3c's in-ETC 0.50 at Isiro and B3f's +3.8 pp/day diagnostic-delay
# coefficient, and kept near the case-weighted pool rather than the outbreak-level
# meta-analytic pools (B3d 0.328, B3e 0.34, B3f 0.248).  X1's structural CFR per
# INFECTION reads 0.49-0.54 (30%), 0.41-0.62 (90%) at this vintage -- i.e. it STILL
# implies essentially no CFR excess at all.  Still not adopted, because X1's own
# limitations page says the case-fatality ratio rests on "weakly-informed priors, often
# from other outbreaks", that posteriors "largely track those priors", and that "every
# estimate is a model-based extrapolation under strong assumptions, not a measurement".
# Carried as uncertainty #1 -- still the single most influential assumption in the build.
P_BENCH_MEAN, P_BENCH_SD = 0.370, 0.082

# --- rho_d leg 1: confirmed / KNOWN deaths (Gibbons "underreporting") ---------------
# PRIOR 0.844 (sd 0.074).  The CENTRE is RE-DERIVED each run from the arithmetic below
# and lands on 0.849 this run; the sd is CUT to 0.072.
#
# Structure (unchanged): deaths inside a treatment centre are confirmed by construction,
# so with s = the share of CONFIRMED deaths occurring OUTSIDE a treatment centre, a = the
# treatment-centre share of KNOWN deaths and q = P(a known out-of-centre death is EVER
# confirmed),
#     (1-a)q / (a + (1-a)q) = s   =>   a = q(1-s) / (s + q(1-s)),
#     confirmed/known = a + (1-a)q.
#
# `s` is a CONFIRMED-DEATH-WEIGHTED CUMULATIVE average whose WEIGHTS come from the
# repository (evidence section 9) and whose SHARES are external measurements plus two
# named interpolation judgements.
#
# *** THE BIG CHANGE THIS RUN.  For three runs the build carried "uncertainty #5": a
# search snippet attributed to an August WHO AFRO sitrep the statement that 171 of 302
# weekly confirmed deaths (56.6%) occurred in the community -- BELOW S1's 0.59 and well
# below the 0.62 this build was applying to the first 2606 deaths -- but the primary PDF
# could not be decoded, so, under this build's own rule about single unreplicated
# readings, it moved nothing and was recorded as a standing risk that `s` was too HIGH.
# This run the PDF WAS retrieved and decoded.  The sentence is verbatim ("Mortality
# remains high, with 302 confirmed deaths reported during the last seven days, including
# 171 (56.6%) in the community and 131 (43.4%) in BVD treatment facilities"), its
# definition MATCHES this build's (community = "both deaths at home and at non-BVD health
# facilities", i.e. outside a BVD treatment facility), and its 7-day denominator
# CROSS-WALKS EXACTLY to the ledger: D(2026-08-23) - D(2026-08-16) = 302.  Two things
# follow, and both are applied:
#   (i)  the week 2026-08-17 .. 2026-08-23 becomes its OWN MEASURED segment at 0.56623
#        (it was inside the interpolated gap);
#   (ii) the late-August LEVEL is now measured TWICE, two days apart, by two independent
#        sources with the same definition -- S1's 0.590 (as of 2026-08-21) and AFRO15's
#        0.56623 (7 d to 2026-08-23).  The pre-window extrapolation is therefore anchored
#        on their MEAN, 0.57811, instead of on the single MMWR snapshot. ***
S_SHARE_S1 = 0.59           # MMWR S1 indicator, as of 2026-08-21 (measured)
S_LATE_AUG_RULE = "mean of S1 (0.590) and AFRO sitrep 15 (0.56623)"
S_SHARE_DON619 = 264 / 372  # = 0.70968  (measured; denominator cross-walked EXACTLY)
S_SHARE_DON622 = 307 / 482  # = 0.63693  (measured; denominator cross-walked EXACTLY)
# DON625's and DON630's shares are rebased by the evidence script onto the LEDGER's own
# increments (511 and 718 deaths against the reports' stated 512 and 720), so weight and
# share share a denominator.  DON630's window overlaps DON625's AND -- new this run --
# SitRep 29's week 47, so it is deconvolved TWICE and its ground shrinks to
# 2026-11-04 .. 2026-11-15 (395 deaths, derived share 0.60822).
#
# *** THE BIG CHANGE THIS RUN.  WHO AFRO Weekly External Situation Report 29 (data as of
# 2026-11-29, retrieved from IRIS and decoded) supplies TWO measured weekly shares:
#     week 47 (2026-11-16 .. 11-22): 158 of 241 confirmed deaths in the community;
#     week 48 (2026-11-23 .. 11-29): 157 of 250 = 62.8%, "the proportion of deaths
#       occurring in the community was 63% (157 of 250), after 66% in week 47".
# Week 48's death denominator cross-walks EXACTLY to the ledger (D(11-29) - D(11-22) =
# 250); week 47's is off by 2, so the SHARE is used with the LEDGER's weight, which is
# this build's standing rule.  The report's cumulative row matches ALL FOUR ledger
# columns (12 366 / 6 082 / 3 421 / 1 194) and its two weekly CASE counts match the
# ledger's own increments exactly. ***
S_SHARE_W47 = 158 / 241     # = 0.65560  (MEASURED, AFRO SitRep 29)
S_SHARE_W48 = 157 / 250     # = 0.62800  (MEASURED, AFRO SitRep 29; denominator EXACT)
# S_EARLY_UPLIFT is HELD at 0.03 for a second run, on the unchanged structural argument
# for the first 2378 deaths (S2's "critical four-week detection gap"; S4's ~40 tests/day
# early capacity against SitRep 29's 32 laboratories; S1's 49% SDB coverage against
# SitRep 29's 90-95% SDB completion; far lower treatment capacity early on).
S_EARLY_UPLIFT = 0.03
# The 2026-08-24 .. 2026-09-24 segment is still bracketed by measurements at BOTH ends.
S_GAP_RULE = "midpoint of AFRO15 (left) and DON619 (right)"
# The tail is now 2026-11-30 .. anchor: 516 deaths over 13 days (7.8% of the cumulative
# total), carrying the NEWEST measured share, week 48's 0.62800.  Last run's tail was 654
# deaths over 18 days carrying 0.61661.
S_TAIL_RULE = "carries SitRep 29's week-48 share"
# q = P(a known out-of-centre death is EVER confirmed).
# PRIOR 0.775.  RAISED to 0.790 -- the largest move this parameter has ever taken, and
# the first taken on a DIRECT measurement of the step it describes.
#   For fifteen runs q rested on S1 (2026-08-21): 72% of validated alerts laboratory
#   tested, shaded UP by 0.05 because the target is EVER confirmed and fatal alerts
#   attract post-mortem swabbing, and shaded DOWN explicitly by "S1's 49% SDB coverage".
#   WHO AFRO SitRep 29 measures the DEATH-side branch directly, with denominators:
#       * safe-and-dignified-burial completion 1241/1312 = 94.6% in week 47 and
#         1236/1374 = 90.0% in week 48 (two-week pooled 92.2%) -- the 49% that held this
#         parameter down is superseded by a figure nearly twice as high;
#       * 871 post-mortem swabs TESTED in week 48 (191 positive, 21.9%) against 250
#         confirmed deaths -- 3.48 post-mortem swabs per confirmed death, and 5.50 SDB
#         requests per confirmed death;
#       * "All alerts were verified" (28 967 of them), corroborating EPI-WIN's ~100%;
#       * 32 testing laboratories against two at the onset.
#   CAPPED at +0.015 -- far less than the measured indicator moved -- because:
#       (a) SDB completion is conditional on a REQUEST being made; requests that are
#           never raised are exactly the deaths this leg cannot see;
#       (b) completed burial != swabbed != result linked to the national ledger (SitRep
#           29 itself records a body "neither swabbed nor secured" on 29 November);
#       (c) THE DIRECTION INSIDE THE MEASUREMENT IS DOWN: 94.6% -> 90.0%, refusals
#           63 -> 83, Tshopo 37.2%, Haut-Uele 73.2%, and Nord-Kivu -- which took 60% of
#           the week's cases and deaths -- fell to 88.5% against Ituri's 97.4%.
Q_OUT_ETU_CONF = 0.790
# Blend weight on the mechanistic build against the mature-response analogue 0.878
# (B4's >=0.931 strict bound on the confirmed share of known DRC 2018-20 deaths, B13's
# 93.6% oral-swab completion for community deaths).  HELD at 0.75/0.25.
CONF_KNOWN_BLEND_W, CONF_KNOWN_ANALOGUE = 0.75, 0.878
# Published centre = the blend, shaded down by the same 0.005 the previous runs applied so
# that the published value sits on the mechanistic side of the blend.  HELD.
CONF_KNOWN_SHADE = 0.005
# PRIOR sd 0.072.  CUT to 0.071 -- a deliberately small cut, because this week brought
# this leg both its biggest evidence gain and its first measured failure.
#   (-0.004) THE MEASUREMENT BASE IMPROVED ON EVERY AXIS.  Directly measured segments of
#       `s` rise 26.3% -> 32.7% of cumulative deaths; the newest measured share is 13
#       days stale instead of 18; the carried tail falls 654 deaths / 18 d -> 516 / 13 d
#       (10.3% -> 7.8% of the weight); 'unmeasured' (gap + tail) falls 28.5% -> 25.3%;
#       and `q` -- the other input to this leg -- moves off a 113-day-old proxy onto a
#       primary measurement with published denominators.  The +3.3 pp EPI-WIN-vs-DON630
#       tension that was explicitly held open last run is RESOLVED: the two weeks either
#       side of it measure 65.6% and 62.8%, so the chart label was right.
#   (+0.003) THE CARRIED-FORWARD RULE ERRED, AND THIS IS THE RULE STILL APPLIED TO 7.8%
#       OF THE WEIGHT.  The 2026-12-08 run carried DON630's 0.61661; SitRep 29 measures
#       the first 404 deaths of that ground at 0.63852 -- error +0.02191 (3.55%
#       relative), TEN TIMES the +0.00228 scored on 2026-11-24, and in the direction that
#       says the carried share is too LOW.  Two scorings now average +0.0121.
#   (0.000) SDB completion is FALLING inside its own measurement (94.6% -> 90.0%) with
#       refusals up 63 -> 83 and the new epicentre province below the national figure.
#   NOT released, which is why the cut stops at 0.001: ECDC still states that DRC case
#   and death data are "under continuous review and harmonisation"; the week-47 and the
#   two newest DON denominators are off the ledger by 2, 1 and 2 deaths; 36.0% of `s`'s
#   weight is still a pre-window EXTRAPOLATION resting on a 0.03 uplift judgement; and
#   the step q actually describes -- laboratory confirmation of a swabbed community death
#   and its linkage into the national ledger -- is still not measured end to end.
CONF_KNOWN_SD = 0.071

# --- rho_d leg 2: KNOWN / TRUE deaths (Gibbons "under-ascertainment") ---------------
# PRIOR 0.836 (sd 0.084).  MEAN RAISED to 0.838; sd HELD at 0.084.
# Deaths that never generate any alert at all.  The net of one genuinely new upward
# measurement against a worsening composition:
#   1. UP (+0.0035).  THE MORTALITY-SURVEILLANCE NET IS QUANTIFIED FOR THE FIRST TIME.
#      WHO AFRO SitRep 29, week 48: 1374 safe-burial requests and 871 post-mortem swabs
#      TESTED against 250 confirmed deaths -- 5.50 requests and 3.48 post-mortem swabs
#      per confirmed death -- with 28 967 alerts reported and "All alerts were verified".
#      This leg asks what fraction of true deaths ever enters the system at all, and
#      until now NOTHING measured it.  A system examining three and a half times as many
#      bodies as it confirms is casting a wide net.  Capped well below what the raw
#      ratios would suggest, because the denominator (true BVD deaths) is still unknown
#      and most of those swabs are negative by construction.
#   2. DOWN (-0.0015).  THE COMPOSITION SHIFT INTENSIFIED AND IS NOW MEASURED ON BOTH
#      STREAMS.  Between ECDC's 2026-12-03 and 2026-12-10 updates Nord-Kivu took 285 of
#      472 new cases (60.4%) and 175 of 283 new deaths (61.8%) against Ituri's 171 and
#      100; SitRep 29 puts it ahead of Ituri on cases for a SECOND consecutive week and
#      gives it 55% of the deaths of the last three weeks.  It is the worst province on
#      contact follow-up (73.2% vs Ituri's 83.1%) and has now fallen below Ituri on
#      safe-burial completion (88.5% vs 97.4%).  Ituri's cumulative case share falls
#      66.46% -> 65.54%.  The penalty is SMALLER on the death side than the case side
#      because S9 finds Nord-Kivu zones have HIGHER adjusted odds of a reported death
#      than Ituri zones (OR 1.46, 95% CrI 0.99-2.14, ~1.25-fold on the death:case
#      ascertainment ratio).
#   3. DOWN (-0.0005).  CONTACT FOLLOW-UP DETERIORATED ON BOTH INDEPENDENT SERIES: WHO
#      AFRO measures 80.8% of contacts seen in week 47 -> 79.1% in week 48 ("more than
#      one in five contacts was not reached each day"), and ECDC's thirteenth reading
#      takes its post-dip level 82.65% -> 82.34%.  Strikes and unpaid field-worker
#      allowances, community refusals of swabbing and burial, and an attempted arson at
#      a health centre in Beni on 29 November are named as active constraints.
#   Held up structurally, as before, by X3's "Deaths are considered a more reliable
#   indicator of epidemic growth, given higher relative ascertainment of fatal outcomes",
#   and by the fact that ~57-71% of CONFIRMED deaths are community deaths, which proves
#   community deaths reach and pass through the system at scale rather than vanishing.
#   Net +0.002.  The SD IS HELD: the new evidence bounds the WIDTH of the alert net but
#   still does not measure its DENOMINATOR, and the composition risk grew.
KNOWN_TRUE_MEAN, KNOWN_TRUE_SD = 0.838, 0.084

# --- structural shock on rho_d -------------------------------------------------------
# PRIOR 0.092.  NARROWED to 0.089 -- the largest cut this parameter has taken, because
# the series has just been corroborated at a level that no previous week reached.
#     * *** THE SEVEN NEW mirror-vs-scrape "conflicts" (2026-12-06 .. 12-12) ARE NOT
#       DISAGREEMENTS.  All FOURTEEN rejected parser values -- seven case values and
#       seven death values -- equal the ledger's OWN daily increment for that column and
#       date, exactly.  The SitRep grid published new cases / new deaths where the parser
#       expected cumulative totals.  An INDEPENDENT parse of seven primary INSP SitRep
#       PDFs (n.206-212) therefore reproduces the GitHub mirror's INCREMENTS 14 times out
#       of 14, over the seven most recent days, including four days after the newest
#       external publication.  Every previous corroboration in this build matched
#       CUMULATIVE totals, which a shared upstream could explain; matching increments
#       day by day is a far stronger test, and it passes. ***
#     * FOUR independent external sources each match a DIFFERENT ledger row exactly:
#       ECDC's 2026-12-10 update (12 956 / 6 445 / 1 073 / 3 658, data to 2026-12-08 --
#       all four columns, for a FOURTH consecutive week), WHO DON632 (2026-12-02 row,
#       all four), WHO AFRO SitRep 29 (2026-11-29 row, all four, PLUS both of its weekly
#       confirmed-case counts against the ledger's own increments), and X1's stated
#       denominator at 2026-12-04.  ECDC's eight-province split sums EXACTLY to 12 956
#       and 6 445.
#     * a FIFTH consecutive ZERO-day frontier gap; the standing insp_fallback
#       (2026-12-12, SitRep n.212) again supplies an EMPTY values dict, so no scrape
#       value enters this run's series at all;
#     * the 2026-12-08 run's anchor row (2026-12-05) is UNCHANGED in all four columns --
#       a NINTH consecutive clean retrospective validation -- as are seven other spot
#       dates; all seven new days are mirror-carried; ZERO backward steps;
#     * ZERO harmonisation-type (level) conflicts in 43 days.
#   WIDENING, and why the cut is 0.003 rather than larger: ECDC still repeats that DRC
#     case and death data are "under continuous review and harmonisation"; and the
#     non-circular cross-check on rho_d has LOOSENED again -- inverting the identity
#     through D6 gives 0.701 against the D2 build's 0.725, a gap of 0.024 (3.3%) where
#     last run it was 0.018 and the run before 0.010.  The gap is a disagreement about
#     the LEVEL, not about the ledger, which is why it restrains rather than reverses
#     this cut.
RHO_D_SHOCK_SD = 0.089

# --- D4: external analogue prior on the EVD CASE reporting rate ---------------------
# MEAN HELD at Beta(0.608, 0.133) for a SIXTEENTH run; weight RESTORED to 0.17 (it was
# already 0.17; see the weights block for the D1/D6 move).
# D4 is by construction an EXTERNAL analogue, quasi-independent of this outbreak's own
# data, and nothing external to this outbreak changed this week: no new BDBV CFR study,
# serosurvey or capture-recapture analysis exists.  Anchors: Gignoux capture-recapture
# 0.26 (0.34 on the union of lists); CDC/Meltzer 0.40; B6's Sierra Leone districts
# 0.27-0.68 in Oct 2014 rising to >=0.83 by Mar 2015; Scarpino 0.83; B12's DRC-specific
# 0.68-0.96; B9's 6% unrecognised symptomatic EVD; B3g's species-matched 0.85 (95% CrI
# 0.68-0.97) with a serosurvey cross-check at 0.79.  B6's "maturing response" premise --
# the main reason the mean sits as high as 0.608 -- is again pulled BOTH ways by THIS
# outbreak's evidence (laboratories 2 -> 32, all alerts verified, SDB completion ~90-95%
# against the epicentre moving into the worst-surveilled province and contact follow-up
# deteriorating on two independent series), and that evidence belongs in D5 and in the
# shocks, not here.
D4_MEAN, D4_SD = 0.608, 0.133

# --- D5: this outbreak's own surveillance funnel (two Gibbons legs) -----------------
# leg A = P(a true symptomatic BDBV case ever becomes a validated alert / reaches care).
# PRIOR Beta(0.743, 0.117).  The MEAN is re-derived by the SAME established formula on a
# THIRTEENTH contact-follow-up reading and comes back at 0.743 again; sd HELD at 0.117.
# ECDC publishes "% of identified case contacts under follow-up in the affected
# provinces" -- the SAME indicator, same source, now THIRTEEN consecutive readings:
#     2026-10-30 87.2   2026-11-03 84.0   2026-11-05 83.9   2026-11-06 82.7
#     2026-11-09 69.8   2026-11-11 79.7   2026-11-12 85.5   2026-11-13 80.9
#     2026-11-16 83.1   2026-11-19 81.6   2026-11-26 85.1   2026-12-03 81.2
#     2026-12-10 81.6   <-- NEW
# The 69.8% sits 6.05 sd below the mean of the other TWELVE.  The robust level is the mean
# of the EIGHT post-dip readings, 82.34% (82.44% on seven last run).
# WHO AFRO SitRep 29 measures the same construct independently and with its own
# denominators -- 80.8% of contacts seen in week 47, 79.1% in week 48, 30 216 of 38 832
# seen on 29 November, Nord-Kivu 73.2% against Ituri's 83.1% -- i.e. 3.2 pp BELOW the
# ECDC level and falling.  The ECDC series alone sets the ratio, because CONTACT_FU_PREV
# (the baseline the original mean was set against) is an ECDC reading and mixing sources
# across the numerator and denominator of a RATIO would bias it; substituting the
# two-source mean would move leg A by only -0.001 (0.743 -> 0.742) because the damping
# term is 0.5 x 0.20.  AFRO's series is used as corroboration of the LEVEL and of the
# DIRECTION, and as the reason the sd is held rather than cut.
CONTACT_FU_PREV = 0.872    # ECDC 2026-10-30, the reading the ORIGINAL leg-A mean was set on
CONTACT_FU_RULE = "mean of the eight readings published after the 2026-11-09 outlier"
# X3 (IHR Emergency Committee, 2026-08-28): "only approximately 20% of BVD cases being
# identified through the follow up of listed contacts", independently re-measured by WHO's
# Rapid Risk Assessment v5 (2026-11-25, cut-off 2026-11-08): "more than 80% of newly
# reported infections continue to be detected outside known contact lists".  So contact
# follow-up is the detection route for about a fifth of cases; degrading it cannot degrade
# the other four-fifths.  HELD at 0.20, now 27 days stale.
F_CONTACT_ROUTE = 0.20
# Half of the loss is assumed to be recovered, because the target is EVER becoming a
# validated alert: a case missed while a contact can still present later through the
# ordinary alert route.  HELD at 0.50; the damping is what kept the 2026-11-10 error to
# -0.002 on rho_c instead of -0.017.
EVER_RECOVERY = 0.50
D5_LEGA_PRIOR_MEAN = 0.75   # the pre-dip anchor value both multipliers scale
# The security term is UNCHANGED: the WHO DG (2026-11-17) says "more than 1000 contacts
# were lost to follow-up" in the Cantine-Aloya attack; WHO DON622's last published
# national contact pool is 30 130 under follow-up.  Both are CONTACT counts, not case or
# death counts; only their RATIO enters (0.03319), damped by the same two factors as the
# follow-up term.  The 94 WHO-verified attacks on health care are a CUMULATIVE count of
# attacks with no denominator in contacts, cases or deaths, so they cannot be turned into
# a share; they are carried on the DEATH side and in RHO_C_SHOCK_SD instead.
APPLY_SECURITY_TERM = True
# PRIOR sd 0.117.  HELD for a third run.  Two considerations that cancel:
#   (-) the ECDC indicator has now produced EIGHT post-dip readings inside a 79.7-85.5
#       band, and WHO AFRO's SitRep 29 -- a SEPARATE series with its own published
#       denominators (30 216 of 38 832 contacts seen on 29 November) -- brackets the same
#       quantity only 3.2 pp below the ECDC level, so the LEVEL is now corroborated by
#       two independent measurement systems rather than asserted from one;
#   (+) both of those series point DOWN (AFRO 80.8% -> 79.1% week on week; ECDC's
#       post-dip level 82.65% -> 82.34%), the national figure hides a worsening
#       COMPOSITION (Nord-Kivu 60.4% of the week's new cases at 73.2% of contacts seen,
#       on a contact workload comparable to Ituri's), and SitRep 29 adds a new weakness
#       the ECDC indicator cannot see: only 49.5% of investigated suspected cases were
#       isolated and transferred within 24 hours (50.6% the week before), "the main
#       weakness of the alert-management cascade".
D5_LEGA_SD = 0.117
# leg B = P(ever confirmed | validated alert).  MEAN RAISED 0.785 -> 0.790; sd CUT
# 0.073 -> 0.071.
#   MEAN +0.005, for the same reason and with the same cap as q above, but now resting on
#   a measurement rather than on an adjacent indicator: SitRep 29 reports that ALL 28 967
#   alerts of week 48 were verified and 3149 (10.9%) were validated and investigated as
#   suspected cases, that 4167 samples of all types were tested in the week across 32
#   laboratories, and that safe-burial completion ran 90-95%.  Capped at +0.005 because
#   the cascade's measured weak point has MOVED rather than closed: only 49.5% of
#   investigated suspects reach isolation within 24 hours, and S1's "72% of validated
#   alerts laboratory-tested" is still the only direct reading of the live-patient
#   testing step (113 days old).
#   SD -0.002.  The census direction assignment has now held for a THIRD week: the
#   isolation census sits at 1082 against its 2026-11-21 peak of 2208 (-51%) and has
#   held a plateau (970, 1013, 1073, 1082, 1053, 1083, 1082) at a funnel ratio of 16.8 d
#   against 34.7 d at the peak.  An administrative re-count would have produced a step
#   and then a flat level at the OLD ratio.  The cut stops at 0.002 because the left-hand
#   funnel is still dark (129-154 days) so the INFLOW cannot be observed, and because a
#   suspect discharged as NEGATIVE was never a missed case.
D5_LEGB_MEAN, D5_LEGB_SD = 0.790, 0.071

# --- D6: an external MODEL-BASED ascertainment estimate for THIS outbreak -----------
# X1: epiforecasts "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak",
# dev build.  RE-READ 2026-12-15 and UNCHANGED: still the TENTH vintage, data cut-off
# 2026-12-04, pages last updated 2026-12-08.  No eleventh vintage exists at this cutoff,
# so the SAME ratio is now carried across EIGHT days instead of one.
# Verified this vintage (re-read): infections to date, reported and unreported, "30%
# 24 565-29 106, 60% 22 120-32 170, 90% 18 602-38 353"; 12 668 laboratory-confirmed cases
# by the cut-off; "roughly 1.5-3.0x as many infections"; p_drc_national 30% 0.509-0.615;
# death_ascertainment 30% 0.877-0.912; death_confirmation 30% 0.368-0.462; structural CFR
# per infection 30% 0.49-0.54; delay-corrected confirmed-case CFR median 48.3% (90% CrI
# 45.2-51.4%); worst R-hat 1.017, lowest bulk ESS 58, lowest tail ESS 97, 0 divergences.
# ONLY THE RATIO IS USED.  No case or death count is taken from the web.  (That X1's
# 12 668 equals the repository's 2026-12-04 row exactly is recorded as corroboration.)
#     median  = midpoint of the 30% interval = (24565+29106)/2 = 26835.5 ; /12668 = 2.1184
#     90% low = 18602/12668 = 1.4684 ;  90% high = 38353/12668 = 3.0275
D6_MULT_MED = 26835.5 / 12668.0
# X1's OWN implied log-sd, from its two 90% tails against its median (unchanged vintage):
D6_X1_IMPLIED_LOGSD = 0.2200
# PRIOR total log-sd 0.262, of which the extra (non-X1) component was 0.143.
# The extra component is WIDENED 0.143 -> 0.155, reversing last run's cut on exactly the
# ground last run named, because that ground has reversed:
#   * THE STATIONARITY ASSUMPTION IS BACK, AND WORSE THAN IT WAS.  Last run the vintage
#     lag was ONE day and 0.011 was given back for it.  There is no new vintage, so the
#     lag is EIGHT days and the ratio measured at 2026-12-04 must be carried across a
#     week in which the ledger added 542 confirmed cases (+4.3%) and 266 deaths.  That is
#     worse than the five-day lag that earned +0.014 two runs ago, hence a slightly
#     larger extra component than the 0.154 then applied... except that the convergence
#     diagnostics are unchanged-and-acceptable rather than deteriorating, which is worth
#     a little back: 0.155.
#   * X1's own limitations (re-read 2026-12-15) are unchanged: "every estimate is a
#     model-based extrapolation under strong assumptions, not a measurement"; most
#     quantities "rest on weakly-informed priors, often from other outbreaks" and "their
#     posteriors largely track those priors"; ascertainment is "one value over the
#     window" although it "probably rose"; "We do not have a line list, information on
#     case definitions or reporting completeness".
#   Total: sqrt(0.2200^2 + 0.155^2) = 0.2691.
D6_MULT_LOGSD = 0.269
# TARGET ALIGNMENT.  X1's ratio is (confirmed BY the cut-off) / (infections to date); this
# task's target is (EVER confirmed) / (true cases with ONSET by the anchor).  Two
# corrections, both raising the ratio:
#   (i)  cases already onset but not yet confirmed will still be confirmed -- the evidence
#        script puts the in-transit pool at 3.4% (7 d), 4.9% (10 d) or 6.8% (14 d) of the
#        confirmed total at the anchor confirmation rate of 64.6/day;
#   (ii) X1's "infections to date" includes people infected but not yet symptomatic, which
#        this task's onset-based denominator excludes: ~2.5-3.5% at a ~7-day incubation.
# Combined (1+0.034..0.068)/(1-0.025..0.035) = 1.061-1.107, midpoint 1.084 -> HELD at
# 1.08: the anchor confirmation rate moved only 62.9 -> 64.6/day.  Truncated to
# [1.00, 1.20].
# NOTE this is the one place where the late-reporting task's object (the backfill pool)
# enters this one, and only to translate an external quantity.
D6_TRANSIT_ADJ_MEAN, D6_TRANSIT_ADJ_SD = 1.08, 0.05
D6_TRANSIT_ADJ_LO, D6_TRANSIT_ADJ_HI = 1.00, 1.20

# --- combination ---------------------------------------------------------------------
# Weights 0.26/0.17/0.17/0.15/0.25 -> 0.27 D1 / 0.17 D1b / 0.17 D4 / 0.15 D5 / 0.24 D6.
#   D6 is CUT 0.25 -> 0.24, reversing last run's rise on exactly the ground last run named
#   and that has now reversed: its vintage lag is EIGHT days instead of one, because X1
#   did not update.  The move is symmetric with last run's and is taken for that reason,
#   NOT for the level of the multiplier (which is unchanged).
#   The 0.01 goes back to D1, for a second reason that is independent of D6: the question
#   last run opened against D1 -- is the CFR rise a real severity signal, or is case
#   ascertainment deteriorating? -- has been PARTLY ANSWERED by a primary document with
#   denominators.  WHO AFRO SitRep 29 measures the share of confirmed CASES first
#   identified at death at 32% / 35% / 33% in weeks 46 / 47 / 48 and states it "has not
#   improved since October": STABLE.  A detection-composition shift large enough to move
#   the cumulative CFR would have moved that share.  Add that the 7-day incremental CFR
#   FELL 0.6273 -> 0.5885 and the expanding window's drift decelerated, and D1's input is
#   better identified than it was last week.
#   D1b, D4 and D5 are held.  D1b's grid is RE-CUT this run and now starts 2026-05-31,
#   covering 12 928 of the 13 210 cumulative cases (97.9%).  The FIRST window clips again
#   (p_obs,w = 0.3387 < p_bench, 992 cases = 7.5% of the total), which assigns the UPPER
#   bound rho_c,w = rho_d to the outbreak's least-ascertained phase: the residual bias is
#   still UP, explicit and bounded.  The LAST window reads p_obs,w = 0.5604, the highest
#   of any window since the outbreak's second.
W_D1, W_D1B, W_D4, W_D5, W_D6 = 0.27, 0.17, 0.17, 0.15, 0.24

# --- structural shock on rho_c -------------------------------------------------------
# PRIOR 0.170.  CUT to 0.168.
#   NARROWING -- the two items last run put at the top of its OWN widening list have both
#   moved, and the provenance base is the strongest it has been:
#     * "THE LEDGER HAS OPENED A QUESTION IT CANNOT ANSWER" (is the CFR rise severity or
#       deteriorating case ascertainment?).  It is now PARTLY ANSWERED, and not by this
#       build's own arithmetic: WHO AFRO SitRep 29 measures the share of confirmed cases
#       first identified at death -- 32% (wk 46), 35% (wk 47), 33% (wk 48), "a share that
#       has not improved since October".  Stable.  On top of that the 7-day incremental
#       CFR FELL 0.6273 -> 0.5885 and the expanding window's seven-reading span halved to
#       0.0022 and stopped being monotone.
#     * PROVENANCE: 14/14 rejected parser values equal the ledger's own daily increments,
#       so an independent parse of seven primary SitRep PDFs reproduces the mirror's
#       increments day by day; FOUR external sources each match a different ledger row
#       exactly; a fifth zero-gap week; a ninth clean retrospective validation; zero
#       monotonicity breaks; 43 days without a level conflict.
#     * the alert cascade is re-measured a second time with denominators (all 28 967
#       week-48 alerts verified), corroborating EPI-WIN's ~100% three weeks later; the
#       isolation census has now held its drained plateau for a THIRD week.
#   WIDENING, and why the cut stops at 0.002:
#     * THE COMPOSITION SHIFT INTENSIFIED AND IS NOW MEASURED ON BOTH STREAMS.  Nord-Kivu
#       took 60.4% of the week's new cases and 61.8% of its new deaths (ECDC 12-03 ->
#       12-10), leads cases for a SECOND consecutive week, is the worst province on
#       contact follow-up (73.2%) and has now fallen below Ituri on safe-burial
#       completion.  A cumulative national ascertainment estimate cannot track that.
#     * CONTACT FOLLOW-UP DETERIORATED ON BOTH INDEPENDENT SERIES, and SitRep 29 adds a
#       weakness the ECDC indicator cannot see: only 49.5% of investigated suspected
#       cases reach isolation within 24 hours, down from 50.6%.
#     * the free-delay back-calculation still sits entirely ABOVE the applied p_obs and
#       its range widened to 0.513-0.559.
#     * the left-hand funnel is dark for 129-154 days; D1b's first window clips again;
#       S9's zone-level heterogeneity (OR 1.46, 95% CrI 0.99-2.14) is unresolved and S5
#       confirms there is no zone-level ascertainment data with which to resolve it.
RHO_C_SHOCK_SD = 0.168

RHO_MAX = 0.97      # no EVD surveillance system in an insecure setting is near-complete


# ============================================================================ helpers
def beta_from_mean_sd(mean, sd, n):
    v = sd ** 2
    k = mean * (1 - mean) / v - 1.0
    if k <= 0:
        raise ValueError(f"Beta infeasible for mean={mean}, sd={sd}")
    return rng.beta(mean * k, (1 - mean) * k, n)


def logit(p):
    return np.log(p / (1 - p))


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def conf_known_from_s_q(s, q):
    """Gibbons leg 1 from the out-of-treatment-centre share of CONFIRMED deaths.

    s = share of CONFIRMED deaths occurring outside a treatment centre
    q = P(a KNOWN out-of-centre death is EVER confirmed)
    Deaths inside a centre are confirmed by construction, so with a = the centre share of
    KNOWN deaths,  (1-a)q / (a + (1-a)q) = s  =>  a = q(1-s)/(s + q(1-s)),
    and confirmed/known = a + (1-a)q.
    """
    a = q * (1.0 - s) / (s + q * (1.0 - s))
    return a + (1.0 - a) * q, a


def weighted_s(w, s_afro, s_625, s_630, s_w47, s_w48):
    """Death-weighted CUMULATIVE out-of-treatment-centre share of CONFIRMED deaths.

    `w` is the dict of segment weights from the evidence script -- confirmed-death
    increments read off the repository.  The SHARES are the seven external measurements
    (AFRO15, DON619, DON622, DON625, AFRO29 week 47, AFRO29 week 48, plus DON630
    twice-deconvolved) and the two named interpolation judgements declared in the
    PARAMETERS block.  TEN segments; the two AFRO29 weeks are NEW this run.
    Returns (s, table) where table lists (label, weight, share, basis).
    """
    late_aug = 0.5 * (S_SHARE_S1 + s_afro)          # S_LATE_AUG_RULE
    s_pre = late_aug + S_EARLY_UPLIFT
    s_gap = 0.5 * (s_afro + S_SHARE_DON619)         # S_GAP_RULE
    segs = [
        ("start..2026-08-16 (2-source base + uplift)", w["pre"], s_pre, "extrapolated"),
        ("2026-08-17..2026-08-23 (AFRO15)", w["afro15"], s_afro, "MEASURED"),
        ("2026-08-24..2026-09-24 (interpolated)", w["gap"], s_gap, "interpolated"),
        ("2026-09-25..2026-10-06 (DON619)", w["don619"], S_SHARE_DON619, "MEASURED"),
        ("2026-10-07..2026-10-20 (DON622)", w["don622"], S_SHARE_DON622, "MEASURED"),
        ("2026-10-21..2026-11-03 (DON625)", w["don625"], s_625, "MEASURED"),
        ("2026-11-04..2026-11-15 (DON630 x2 deconv.)", w["don630"], s_630, "derived"),
        ("2026-11-16..2026-11-22 (AFRO29 wk47, NEW)", w["afro29w47"], s_w47, "MEASURED"),
        ("2026-11-23..2026-11-29 (AFRO29 wk48, NEW)", w["afro29w48"], s_w48, "MEASURED"),
        ("2026-11-30..anchor (carries wk48)", w["tail"], s_w48, "carried"),
    ]
    tot = sum(x[1] for x in segs)
    return sum(x[1] * x[2] for x in segs) / tot, segs


QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
QNAMES = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
          "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HEADER = (["forecast_date", "anchor_date", "country", "metric", "quantity"] + QNAMES)


def qline(x):
    return np.percentile(x, QLEVELS)


def summarise(name, x):
    q = qline(x)
    print(f"    {name:34s} median {q[9]:.3f}   50% [{q[4]:.3f},{q[14]:.3f}]   "
          f"90% [{q[0]:.3f},{q[18]:.3f}]")
    return q


# ============================================================================== build
def main():
    spec = importlib.util.spec_from_file_location(
        "ev", os.path.join(HERE, "underreporting_evidence_2026-12-15.py"))
    ev = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ev)
    E = ev.build(verbose=False)

    anchor_date = E["anchor"].isoformat()
    aC, aD, p_obs_c = E["aC"], E["aD"], E["p_obs"]
    W_wt, W_pobs = E["W_wt"], E["W_pobs"]

    print("=" * 78)
    print(f"UNDERREPORTING NOWCAST  forecast_date {FORECAST_DATE}  anchor {anchor_date}")
    print(f"anchor values: confirmed cases {aC:.0f}, confirmed deaths {aD:.0f}  "
          f"(crude CFR {aD / aC:.4f})")
    print(f"p_obs (delay-adjusted CFR among ascertained cases, M1/B1) = {p_obs_c:.4f}"
          f"   [prior run 0.5064; the drift DECELERATED -- seven-reading span "
          f"{E['expanding_recent_range'][1] - E['expanding_recent_range'][0]:.4f} "
          f"against 0.0045, and no longer monotone]")
    print(f"anchor row is scrape-supplied: {E['anchor_is_scrape']} "
          f"({E['frontier_gap_days']} d past the frontier; mirror frontier "
          f"{E['mirror_frontier']})   post-frontier scrape rows: "
          f"{E['provisional'] or 'NONE'}   insp_fallback {E['insp_fallback_date']} "
          f"(SitRep n.{E['insp_fallback_report']}) empty: {E['insp_fallback_empty']}")
    print(f"previous run's anchor row (2026-12-05) revised? "
          f"{E['prior_anchor_revised'] or 'no column changed'}   "
          f"all previous anchors stable: {E['prior_anchors_stable']}   "
          f"new days scrape-supplied: {E['new_days_scraped'] or 'NONE'}")
    print(f"*** the SEVEN new mirror-vs-scrape conflicts RECONCILE: "
          f"{E['new_conflict_reconciled']}/{E['new_conflict_values']} rejected parser "
          f"values equal the ledger's OWN daily increment exactly "
          f"({E['increment_corroboration']}); harmonisation-type level conflicts: "
          f"{len(E['new_conflict_level'])} ***")
    print(f"AFRO SitRep 29 week-48 death denominator EXACT: {E['afro29_w48_exact']} "
          f"(week 47 off by {E['afro29_w47_diff']:+.0f}); its cumulative row matches all "
          f"four columns: {E['afro29_all_four_match']}; its weekly CASE counts match the "
          f"ledger's increments: {E['afro29_weekly_cases_match']}")
    print(f"s coverage: MEASURED {100 * E['s_measured_frac']:.1f}% (26.3% last run), "
          f"derived {100 * E['s_derived_frac']:.1f}%, interpolated "
          f"{100 * E['s_weights']['gap'] / aD:.1f}%, extrapolated "
          f"{100 * E['s_extrapolated_frac']:.1f}%, carried "
          f"{100 * E['s_weights']['tail'] / aD:.1f}%   'unmeasured' (gap+tail) "
          f"{100 * E['s_unmeasured_frac']:.1f}% (28.5% last run)")
    print(f"newest MEASURED death-location share {E['don_staleness_days']} d stale "
          f"(18 d last run); newest BDBV DON: DON{E['newest_bdbv_don']} (no new DON, no "
          f"new split); DON{E['first_absent_don']}+ VERIFIED absent; newest AFRO sitrep "
          f"{E['afro_newest_sitrep']}")
    print(f"carried-forward rule, SCORED A SECOND TIME: carried "
          f"{E['carry_rule_2_carried']:.5f} vs measured "
          f"{E['carry_rule_2_measured']:.5f} over {E['carry_rule_2_deaths']:.0f} deaths "
          f"-> error {E['carry_rule_2_error']:+.5f}  (first scoring {E['prior_tail_measured_share'] - E['prior_carried_share']:+.5f})"
          f"   (applied again here to a {E['tail_days']}-day, "
          f"{E['s_weights']['tail']:.0f}-death tail)")
    print(f"2026-10-30 harmonisation gap = {E['anomaly_1030']['harmonisation_gap']:.0f} "
          f"(= ECDC's stated 314: {E['anomaly_1030']['equals_ecdc_314']}); repeated: "
          f"{E['anomaly_1030']['repeated']}; monotonicity breaks: "
          f"{sum(len(v) for v in E['monotonicity'].values())}")
    print(f"external rows matching the repository exactly: ECDC 2026-12-08 "
          f"{E['ecdc_agree']}, WHO DON632 2026-12-02 {E['don632_agree']}, AFRO SitRep 29 "
          f"2026-11-29 {E['afro29_agree']}, X1 denominator at {E['x1_cutoff']} "
          f"{E['x1_denominator_matches']} (vintage lag {E['x1_vintage_lag_days']} d, "
          f"X1 did NOT update)   provincial splits sum to the ledger row: "
          f"{E['prov_split_consistent']}   -> {E['n_external_rows_matched']} independent "
          f"sources, 4 different rows")
    print(f"composition: Ituri case share {100 * E['ituri_case_share']:.2f}% "
          f"(66.46% last run), Nord-Kivu {100 * E['nk_case_share']:.2f}%; in the week "
          f"between the two ECDC readings Nord-Kivu took "
          f"{100 * E['nk_week_case_share']:.1f}% of new cases and "
          f"{100 * E['nk_week_death_share']:.1f}% of new deaths")
    print(f"ECDC contact follow-up, thirteen readings "
          f"{[f'{100 * v:.1f}%' for _, v in E['contact_fu']]}")
    print(f"   dip z-score {E['dip_z']:+.2f}   robust level "
          f"{100 * E['contact_fu_now']:.2f}%   ratio {E['contact_fu_ratio']:.5f}")
    print(f"WHO AFRO's INDEPENDENT contact-follow-up series: week 47 "
          f"{100 * E['afro_contacts_seen'][47]:.1f}% -> week 48 "
          f"{100 * E['afro_contacts_seen'][48]:.1f}% (Nord-Kivu "
          f"{100 * E['afro_contacts_seen_prov']['Nord-Kivu']:.1f}%, Ituri "
          f"{100 * E['afro_contacts_seen_prov']['Ituri']:.1f}%) -- DETERIORATING")
    print(f"*** DEATH-SIDE PIPELINE MEASURED: SDB completion "
          f"{100 * E['sdb_completion']['w47']:.1f}% (wk47) -> "
          f"{100 * E['sdb_completion']['w48']:.1f}% (wk48), pooled "
          f"{100 * E['sdb_mean_2wk']:.1f}%, against S1's 49% in August; "
          f"{E['postmortem_swabs_w48'][1]} post-mortem swabs tested in the week "
          f"({E['pm_swabs_per_confirmed_death']:.2f} per confirmed death) and "
          f"{E['sdb_requests_per_confirmed_death']:.2f} SDB requests per confirmed "
          f"death ***")
    print(f"CASE DETECTION: community deaths were "
          f"{100 * E['community_death_per_case'][48]:.0f}% of confirmed cases in week 48 "
          f"({100 * E['community_death_per_case'][47]:.0f}% wk47, "
          f"{100 * E['community_death_per_case'][46]:.0f}% wk46) -- 'has not improved "
          f"since October', i.e. STABLE")
    print(f"isolation census at the anchor {E['iso_recent'][-1]:.0f} (peak "
          f"{E['iso_peak']:.0f} in the 17-day window); funnel ratio "
          f"{E['funnel_anchor']:.2f} d (16.21 d last run) -- a drained PLATEAU for a "
          f"third week")
    print(f"M7 streams: cases/day {E['m7']['confirmed cases/day'][0]:.1f} -> "
          f"{E['m7']['confirmed cases/day'][1]:.1f} "
          f"({100 * E['m7']['confirmed cases/day'][2]:+.1f}%), deaths/day "
          f"{E['m7']['confirmed deaths/day'][0]:.1f} -> "
          f"{E['m7']['confirmed deaths/day'][1]:.1f} "
          f"({100 * E['m7']['confirmed deaths/day'][2]:+.1f}%)  -> still DIVERGED, but "
          f"the 7-day incremental CFR FELL "
          f"{E['inc_cfr7']:.4f} against 0.6273 last run")
    print("=" * 78)

    # ------------------------------------------------- rho_d leg 1 arithmetic, printed
    S_OUT_ETU, s_table = weighted_s(E["s_weights"], E["s_afro15"], E["s_625"],
                                    E["s_630_resid"], E["s_w47"], E["s_w48"])
    print("\nrho_d LEG 1 ARITHMETIC (confirmed / known deaths)")
    print(f"    the late-August LEVEL is measured TWICE: S1 {S_SHARE_S1:.5f} "
          f"(2026-08-21) and AFRO15 {E['s_afro15']:.5f} (7 d to 2026-08-23) -> "
          f"two-source mean {0.5 * (S_SHARE_S1 + E['s_afro15']):.5f}  [held]")
    print(f"    the DON630 residual is deconvolved TWICE and now covers only "
          f"2026-11-04..11-15: {E['s_630_resid_prior_rule']:.5f} (last run's published "
          f"value, over 480 deaths) -> {E['s_630_resid']:.5f} (over "
          f"{E['resid_deaths']:.0f})")
    print("    death-weighted CUMULATIVE out-of-treatment-centre share of CONFIRMED "
          "deaths, on SEVEN measured segments:")
    for lbl, w, sh, basis in s_table:
        print(f"       {lbl:44s} deaths {w:7.0f}  x share {sh:.5f}  = {w * sh:9.1f}"
              f"   [{basis}]")
    print(f"       {'TOTAL':44s} deaths "
          f"{sum(x[1] for x in s_table):7.0f}  -> s = {S_OUT_ETU:.5f}"
          f"   [prior run s = 0.62506]")
    ck_mech, a_share = conf_known_from_s_q(S_OUT_ETU, Q_OUT_ETU_CONF)
    ck_blend = (CONF_KNOWN_BLEND_W * ck_mech
                + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE)
    CONF_KNOWN_MEAN = round(ck_blend - CONF_KNOWN_SHADE, 3)
    print(f"    q (P(known out-of-centre death EVER confirmed))       = "
          f"{Q_OUT_ETU_CONF:.3f}   [prior run 0.775; moved on SitRep 29's measured SDB "
          f"completion {100 * E['sdb_mean_2wk']:.1f}%]")
    print(f"    => a (treatment-centre share of KNOWN deaths)         = {a_share:.5f}")
    print(f"    => confirmed/known (mechanistic)                      = {ck_mech:.5f}")
    print(f"    blended {CONF_KNOWN_BLEND_W:.2f}/{1 - CONF_KNOWN_BLEND_W:.2f} with the "
          f"mature-response analogue {CONF_KNOWN_ANALOGUE:.3f} = {ck_blend:.5f}")
    print(f"    published centre (blend - {CONF_KNOWN_SHADE:.3f})      = "
          f"{CONF_KNOWN_MEAN:.3f}   [prior run 0.849]   sd {CONF_KNOWN_SD:.3f} "
          f"[prior 0.072 -- coverage gain, less what the carry-rule error costs]")
    # decomposition of the centre's move, so the write-up can attribute it
    ck_old_s_old_q = round(CONF_KNOWN_BLEND_W * conf_known_from_s_q(0.62506, 0.775)[0]
                           + 0.25 * CONF_KNOWN_ANALOGUE - CONF_KNOWN_SHADE, 3)
    ck_new_s_old_q = round(CONF_KNOWN_BLEND_W * conf_known_from_s_q(S_OUT_ETU, 0.775)[0]
                           + 0.25 * CONF_KNOWN_ANALOGUE - CONF_KNOWN_SHADE, 3)
    print(f"    ATTRIBUTION of the centre: last run's s and q -> {ck_old_s_old_q:.3f}; "
          f"this run's s with last run's q -> {ck_new_s_old_q:.3f}; both new -> "
          f"{CONF_KNOWN_MEAN:.3f}  (so s contributes "
          f"{ck_new_s_old_q - ck_old_s_old_q:+.3f} and q "
          f"{CONF_KNOWN_MEAN - ck_new_s_old_q:+.3f})")

    # ------------------------------------------- D5 leg A arithmetic, printed in full
    CONTACT_FU_NOW = E["contact_fu_now"]          # robust level, from the evidence script
    fu_ratio = CONTACT_FU_NOW / CONTACT_FU_PREV
    lega_fu_mult = 1.0 - (1.0 - EVER_RECOVERY) * F_CONTACT_ROUTE * (1.0 - fu_ratio)
    frac_lost = E["security_contacts_lost_frac"] if APPLY_SECURITY_TERM else 0.0
    lega_sec_mult = 1.0 - (1.0 - EVER_RECOVERY) * F_CONTACT_ROUTE * frac_lost
    D5_LEGA_MEAN = round(D5_LEGA_PRIOR_MEAN * lega_fu_mult * lega_sec_mult, 3)
    print("\nD5 LEG A ARITHMETIC (P(a true symptomatic case EVER becomes a validated "
          "alert))")
    print(f"    rule: {CONTACT_FU_RULE}")
    print(f"    ECDC contact follow-up: {100 * CONTACT_FU_PREV:.1f}% (2026-10-30) -> "
          f"post-dip readings {[f'{100 * v:.1f}%' for v in E['contact_fu_post_dip']]} "
          f"-> level {100 * CONTACT_FU_NOW:.2f}%; ratio = {fu_ratio:.5f}  "
          f"[last run 0.94545]")
    print(f"    share of cases detected via the contact route (X3/RRA v5) = "
          f"{F_CONTACT_ROUTE:.2f}")
    print(f"    share of the loss recovered because the target is EVER    = "
          f"{EVER_RECOVERY:.2f}")
    print(f"    => follow-up multiplier 1 - (1-{EVER_RECOVERY:.2f})*"
          f"{F_CONTACT_ROUTE:.2f}*(1-{fu_ratio:.5f}) = {lega_fu_mult:.5f}")
    print(f"    security term: contacts lost at Cantine-Aloya / national contact "
          f"pool = {frac_lost:.5f}")
    print(f"    => security multiplier  1 - (1-{EVER_RECOVERY:.2f})*"
          f"{F_CONTACT_ROUTE:.2f}*{frac_lost:.5f} = {lega_sec_mult:.5f}")
    print(f"    => leg A mean {D5_LEGA_PRIOR_MEAN:.3f} x {lega_fu_mult:.5f} x "
          f"{lega_sec_mult:.5f} = {D5_LEGA_MEAN:.3f}   [prior run 0.743]   sd "
          f"{D5_LEGA_SD:.3f} [held]")
    two_src = 0.5 * (CONTACT_FU_NOW + E["afro_contacts_seen"][48])
    print(f"    CROSS-CHECK: WHO AFRO's independent series reads "
          f"{100 * E['afro_contacts_seen'][48]:.1f}% for week 48; a two-source 'now' of "
          f"{100 * two_src:.2f}% would give leg A "
          f"{D5_LEGA_PRIOR_MEAN * (1 - (1 - EVER_RECOVERY) * F_CONTACT_ROUTE * (1 - two_src / CONTACT_FU_PREV)) * lega_sec_mult:.4f} "
          f"-- a 0.001 move, which is why the ECDC-only ratio is kept and AFRO is used "
          f"as corroboration")
    print(f"    without the security term it would be "
          f"{D5_LEGA_PRIOR_MEAN * lega_fu_mult:.4f}; undamped (EVER_RECOVERY = 0) "
          f"{D5_LEGA_PRIOR_MEAN * (1 - F_CONTACT_ROUTE * (1 - fu_ratio)) * (1 - F_CONTACT_ROUTE * frac_lost):.4f}; "
          f"scaling the WHOLE funnel by the follow-up ratio "
          f"{D5_LEGA_PRIOR_MEAN * fu_ratio:.4f}")

    # ----------------------------------------------------------------- shared draws
    p_obs = expit(rng.normal(logit(p_obs_c), P_OBS_LOGIT_SD, N))
    p_bench = beta_from_mean_sd(P_BENCH_MEAN, P_BENCH_SD, N)

    # rho_d -- Gibbons two-leg product (D2)
    conf_known = beta_from_mean_sd(CONF_KNOWN_MEAN, CONF_KNOWN_SD, N)
    known_true = beta_from_mean_sd(KNOWN_TRUE_MEAN, KNOWN_TRUE_SD, N)
    rho_d = expit(logit(np.clip(conf_known * known_true, 1e-6, 1 - 1e-6))
                  + rng.normal(0.0, RHO_D_SHOCK_SD, N))
    rho_d = np.clip(rho_d, 1e-6, RHO_MAX)

    print("\nSIGNALS")
    summarise("p_obs (delay-adj. CFR, asc.)", p_obs)
    summarise("p_bench (BDBV, complete asc.)", p_bench)
    summarise("confirmed/known (deaths)", conf_known)
    summarise("known/true (deaths)", known_true)

    # --- D1: cumulative CFR-ratio identity (M2 generalised) ------------------------
    d1 = np.clip(rho_d * p_bench / p_obs, 1e-6, 1.0 - 1e-9)

    # --- D1b: the same identity per 4-week window, harmonic recombination (M4) -----
    shift = logit(p_obs) - logit(p_obs_c)
    inv = np.zeros(N)
    for w_i in range(len(W_wt)):
        pw = expit(logit(W_pobs[w_i]) + shift)
        r_w = np.clip(p_bench / pw, 1e-6, 1.0)          # rho_c,w / rho_d
        inv += W_wt[w_i] / r_w
    harm = W_wt.sum() / inv
    d1b = np.clip(rho_d * harm, 1e-6, 1.0 - 1e-9)
    print("\nD1b WINDOW DECOMPOSITION (at the p_bench prior mean, no shock)")
    inv0 = 0.0
    inv_nc = 0.0
    nclip = 0
    for w_i in range(len(W_wt)):
        r0 = min(1.0, P_BENCH_MEAN / W_pobs[w_i])
        nclip += int(r0 >= 1.0)
        inv0 += W_wt[w_i] / r0
        inv_nc += W_wt[w_i] / (P_BENCH_MEAN / W_pobs[w_i])
        print(f"    window {w_i + 1}: dC={W_wt[w_i]:6.0f}  p_obs,w={W_pobs[w_i]:.4f}  "
              f"rho_c,w/rho_d={r0:.4f}"
              f"{'  (CLIPPED at 1)' if r0 >= 1.0 else ''}")
    print(f"    windows CLIPPED this run: {nclip}")
    print(f"    harmonic recombination (clipped)   = {W_wt.sum() / inv0:.4f}")
    print(f"    harmonic recombination (unclipped) = {W_wt.sum() / inv_nc:.4f}")
    print(f"    cumulative form (D1)               = {P_BENCH_MEAN / p_obs_c:.4f}")
    print(f"    => D1b is {100 * (1 - (W_wt.sum() / inv0) / (P_BENCH_MEAN / p_obs_c)):.1f}%"
          f" below D1.")
    print(f"    cases covered by the window grid: {W_wt.sum():.0f} of {aC:.0f} "
          f"({100 * W_wt.sum() / aC:.1f}%).  The FIRST window ({W_wt[0]:.0f} cases = "
          f"{100 * W_wt[0] / aC:.1f}%, p_obs,w = {W_pobs[0]:.4f} < p_bench) CLIPS, "
          f"assigning the UPPER bound rho_c,w = rho_d to the least-ascertained phase: the "
          f"residual bias is UP, explicit and bounded.  The LAST window "
          f"(p_obs,w = {W_pobs[-1]:.4f}) is the highest of any window since the "
          f"outbreak's second -- the ledger signal, localised in time.")

    # --- D4: external analogue prior ----------------------------------------------
    d4 = beta_from_mean_sd(D4_MEAN, D4_SD, N)

    # --- D5: this outbreak's measured surveillance funnel --------------------------
    d5 = (beta_from_mean_sd(D5_LEGA_MEAN, D5_LEGA_SD, N)
          * beta_from_mean_sd(D5_LEGB_MEAN, D5_LEGB_SD, N))

    # --- D6: external model-based ascertainment estimate for THIS outbreak ---------
    mult = np.exp(rng.normal(np.log(D6_MULT_MED), D6_MULT_LOGSD, N))
    adj = np.clip(rng.normal(D6_TRANSIT_ADJ_MEAN, D6_TRANSIT_ADJ_SD, N),
                  D6_TRANSIT_ADJ_LO, D6_TRANSIT_ADJ_HI)
    d6 = np.clip(adj / mult, 1e-6, 1.0 - 1e-9)
    print(f"\nD6: multiplier median {D6_MULT_MED:.4f}x [UNCHANGED -- X1 did not "
          f"update, vintage lag {E['x1_vintage_lag_days']} d], log-sd "
          f"{D6_MULT_LOGSD:.3f} [prior 0.262] = sqrt({D6_X1_IMPLIED_LOGSD:.4f}^2 + "
          f"0.155^2); implied 90% multiplier range "
          f"{D6_MULT_MED * np.exp(-1.645 * D6_MULT_LOGSD):.2f}-"
          f"{D6_MULT_MED * np.exp(1.645 * D6_MULT_LOGSD):.2f}x; transit adjustment "
          f"{D6_TRANSIT_ADJ_MEAN:.2f} [held; the anchor confirmation rate moved 62.9 -> "
          f"{E['case_rate7']:.1f}/day]")

    for nm, x in (("D1  CFR-ratio rho_c", d1), ("D1b window-decomposed rho_c", d1b),
                  ("D4  analogue rho_c", d4), ("D5  surveillance-funnel rho_c", d5),
                  ("D6  external model rho_c", d6)):
        summarise(nm, x)

    # --- combine on the logit scale ------------------------------------------------
    lc = (W_D1 * logit(d1) + W_D1B * logit(d1b) + W_D4 * logit(d4)
          + W_D5 * logit(d5) + W_D6 * logit(d6))
    rho_c = np.clip(expit(lc + rng.normal(0.0, RHO_C_SHOCK_SD, N)), 1e-6, RHO_MAX)

    print("\nCOMBINED")
    qc = summarise("rho_c  (CASES)", rho_c)
    qd = summarise("rho_d  (DEATHS)", rho_d)

    # ----------------------------------------------------------- coherence diagnostics
    print("\nCOHERENCE / CROSS-CHECKS")
    print(f"    realised rho_d/rho_c (median of ratio)   = "
          f"{np.median(rho_d / rho_c):.3f}")
    print(f"    identity requires p_obs/p_bench          = "
          f"{p_obs_c / P_BENCH_MEAN:.3f}")
    eff = p_obs_c * np.median(rho_c) / np.median(rho_d)
    print(f"    => effective complete-ascertainment CFR  = {eff:.3f}   "
          f"(p_bench prior mean {P_BENCH_MEAN:.3f})")
    print(f"    pure CFR route rho_c = rho_d * p_bench/p_obs = "
          f"{np.median(rho_d) * P_BENCH_MEAN / p_obs_c:.3f}")
    print(f"    non-circular cross-checks on rho_d: via D4 "
          f"{D4_MEAN * p_obs_c / P_BENCH_MEAN:.3f}, via D6 "
          f"{np.median(d6) * p_obs_c / P_BENCH_MEAN:.3f}, D2 build "
          f"{np.median(rho_d):.3f}")
    print(f"    implied TRUE cases  ~ {aC / np.median(rho_c):,.0f}   "
          f"90% [{aC / qc[18]:,.0f}, {aC / qc[0]:,.0f}]   "
          f"({aC / np.median(rho_c) - aC:,.0f} never reported)")
    print(f"    implied TRUE deaths ~ {aD / np.median(rho_d):,.0f}   "
          f"90% [{aD / qd[18]:,.0f}, {aD / qd[0]:,.0f}]   "
          f"({aD / np.median(rho_d) - aD:,.0f} never reported)")
    print(f"    implied TRUE crude CFR = "
          f"{(aD / np.median(rho_d)) / (aC / np.median(rho_c)):.3f}  "
          f"(reported crude {aD / aC:.3f})")
    print(f"    relative 90% width: cases {qc[18] / qc[0]:.2f}x   "
          f"deaths {qd[18] / qd[0]:.2f}x")
    print(f"    absolute 90% width: cases {qc[18] - qc[0]:.3f} [prior 0.300]  "
          f"deaths {qd[18] - qd[0]:.3f} [prior 0.313]")
    print(f"    external model's infection median at its {E['x1_cutoff']} cut-off: "
          f"{D6_MULT_MED * E['C_at_x1_cutoff']:,.0f}; this estimate's true-CASE median "
          f"at that SAME date (confirmed {E['C_at_x1_cutoff']:,.0f} / rho_c): "
          f"{E['C_at_x1_cutoff'] / np.median(rho_c):,.0f} -- lower, as it must be, "
          f"because this task's denominator excludes asymptomatic and pre-symptomatic "
          f"infection.  At the anchor itself this estimate's true-case median is "
          f"{aC / np.median(rho_c):,.0f}.")

    # ------------------------------------------------------------------- sensitivity
    def rerun(**kw):
        pb = kw.get("p_bench", p_bench)
        po = kw.get("p_obs", p_obs)
        ck = kw.get("conf_known", conf_known)
        kt = kw.get("known_true", known_true)
        d4_ = kw.get("d4", d4)
        d6_ = kw.get("d6", d6)
        d5_ = kw.get("d5", d5)
        w = kw.get("w", (W_D1, W_D1B, W_D4, W_D5, W_D6))
        rd = np.clip(expit(logit(np.clip(ck * kt, 1e-6, 1 - 1e-6))
                           + rng.normal(0.0, RHO_D_SHOCK_SD, N)), 1e-6, RHO_MAX)
        a1 = np.clip(rd * pb / po, 1e-6, 1.0 - 1e-9)
        sh = logit(po) - logit(p_obs_c)
        iv = np.zeros(N)
        for wi in range(len(W_wt)):
            pw = expit(logit(W_pobs[wi]) + sh)
            iv += W_wt[wi] / np.clip(pb / pw, 1e-6, 1.0)
        a1b = np.clip(rd * (W_wt.sum() / iv), 1e-6, 1.0 - 1e-9)
        l = (w[0] * logit(a1) + w[1] * logit(a1b) + w[2] * logit(d4_)
             + w[3] * logit(d5_) + w[4] * logit(d6_))
        rc = np.clip(expit(l + rng.normal(0.0, RHO_C_SHOCK_SD, N)), 1e-6, RHO_MAX)
        return float(np.median(rc)), float(np.median(rd))

    print("\nSENSITIVITY (medians)")
    print("  p_bench ->  rho_c")
    for v in (0.248, 0.286, 0.314, 0.349, 0.370, 0.390, 0.410, 0.450, 0.490, 0.518):
        print(f"    {v:.3f}  {rerun(p_bench=np.full(N, v))[0]:.3f}"
              f"{'   <- applied mean' if abs(v - P_BENCH_MEAN) < 1e-9 else ''}"
              f"{'   <- X1 structural CFR/infection midpoint' if abs(v - 0.518) < 1e-9 else ''}")
    print("  p_obs ->  rho_c")
    for v in (0.460, 0.4963, 0.4995, 0.5046, 0.5064, 0.5088, 0.5171, 0.5212, 0.559):
        print(f"    {v:.4f}  {rerun(p_obs=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - p_obs_c) < 1e-4 else ''}"
              f"{'   <- last run' if abs(v - 0.5064) < 1e-9 else ''}"
              f"{'   <- crude (undelay-adjusted)' if abs(v - 0.4995) < 1e-9 else ''}"
              f"{'   <- top of the free-delay back-calculation range' if abs(v - 0.559) < 1e-9 else ''}")
    print("  D6 multiplier (infections / confirmed) ->  rho_c")
    for m in (1.4, 1.4684, 1.8, 2.0508, D6_MULT_MED, 2.25, 3.0275, 3.5, 4.0):  # noqa
        print(f"    {m:.4f}x  "
              f"{rerun(d6=np.clip(D6_TRANSIT_ADJ_MEAN / m, 1e-6, 1.0 - 1e-9) * np.ones(N))[0]:.3f}"
              f"{'   <- applied median' if abs(m - D6_MULT_MED) < 1e-3 else ''}"
              f"{'   <- ninth vintage' if abs(m - 2.0508) < 1e-9 else ''}"
              f"{'   <- IHR EC 2026-08-28 three- to four-fold' if m in (3.5, 4.0) else ''}")
    print("  D4 mean ->  rho_c")
    for v in (0.50, 0.55, 0.608, 0.70, 0.79, 0.85):
        print(f"    {v:.3f}  {rerun(d4=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - D4_MEAN) < 1e-9 else ''}")
    print("  D5 leg A mean (the contact-follow-up / security lever) ->  rho_c")
    for v in sorted({0.550, 0.650, round(D5_LEGA_PRIOR_MEAN * fu_ratio, 4), 0.735,
                     0.742, D5_LEGA_MEAN, 0.750, 0.800}):
        d5v = np.full(N, v) * beta_from_mean_sd(D5_LEGB_MEAN, D5_LEGB_SD, N)
        print(f"    {v:.4f}  {rerun(d5=d5v)[0]:.3f}"
              f"{'   <- applied' if abs(v - D5_LEGA_MEAN) < 1e-9 else ''}"
              f"{'   <- indicator at face value' if abs(v - round(D5_LEGA_PRIOR_MEAN * fu_ratio, 4)) < 1e-9 else ''}"
              f"{'   <- two-source (ECDC+AFRO) alternative' if abs(v - 0.742) < 1e-9 else ''}"
              f"{'   <- pre-dip anchor' if abs(v - 0.750) < 1e-9 else ''}")
    print("  D5 leg B mean (the alert-pipeline lever) ->  rho_c")
    for v in (0.72, 0.75, 0.785, D5_LEGB_MEAN, 0.80, 0.85):
        d5v = beta_from_mean_sd(D5_LEGA_MEAN, D5_LEGA_SD, N) * np.full(N, v)
        print(f"    {v:.3f}  {rerun(d5=d5v)[0]:.3f}"
              f"{'   <- applied' if abs(v - D5_LEGB_MEAN) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(v - 0.785) < 1e-9 else ''}")
    print("  D6 weight ->  rho_c")
    for wd6 in (0.0, 0.12, 0.24, 0.25, 0.35, 0.50):  # 0.25 was last run's
        rest = 1.0 - wd6
        base = np.array([W_D1, W_D1B, W_D4, W_D5], float)
        base = base / base.sum() * rest
        print(f"    {wd6:.2f}  {rerun(w=(base[0], base[1], base[2], base[3], wd6))[0]:.3f}"
              f"{'   <- applied' if abs(wd6 - W_D6) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(wd6 - 0.25) < 1e-9 else ''}")
    print("  s (cumulative out-of-centre share of confirmed deaths) -> conf/known -> rho_d")
    for s_ in (0.566, 0.59, 0.605, 0.62506, round(S_OUT_ETU, 5), 0.64, 0.65, 0.70, 0.75):
        v, _ = conf_known_from_s_q(s_, Q_OUT_ETU_CONF)
        bl = round(CONF_KNOWN_BLEND_W * v + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE
                   - CONF_KNOWN_SHADE, 3)
        print(f"    s={s_:.5f} -> conf/known {bl:.3f} -> rho_d "
              f"{rerun(conf_known=np.full(N, bl))[1]:.3f}"
              f"{'   <- applied' if abs(s_ - round(S_OUT_ETU, 5)) < 1e-9 else ''}"
              f"{'   <- last run' if abs(s_ - 0.62506) < 1e-9 else ''}")
    print("  q (P(known out-of-centre death EVER confirmed)) -> conf/known -> rho_d")
    for q_ in (0.72, 0.75, 0.775, Q_OUT_ETU_CONF, 0.80, 0.85, 0.922):
        v, _ = conf_known_from_s_q(S_OUT_ETU, q_)
        bl = round(CONF_KNOWN_BLEND_W * v + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE
                   - CONF_KNOWN_SHADE, 3)
        print(f"    q={q_:.3f} -> conf/known {bl:.3f} -> rho_d "
              f"{rerun(conf_known=np.full(N, bl))[1]:.3f}"
              f"{'   <- applied' if abs(q_ - Q_OUT_ETU_CONF) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(q_ - 0.775) < 1e-9 else ''}"
              f"{'   <- SitRep 29 two-week SDB completion at FACE VALUE' if abs(q_ - 0.922) < 1e-9 else ''}")
    print("  confirmed/known ->  rho_d")
    for v in (0.800, 0.820, 0.835, 0.849, CONF_KNOWN_MEAN, 0.878, 0.930):
        print(f"    {v:.3f}  {rerun(conf_known=np.full(N, v))[1]:.3f}"
              f"{'   <- applied' if abs(v - CONF_KNOWN_MEAN) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(v - 0.849) < 1e-9 else ''}")
    print("  known/true ->  rho_d")
    for v in (0.760, 0.800, 0.836, KNOWN_TRUE_MEAN, 0.880, 0.895, 0.910):
        print(f"    {v:.3f}  {rerun(known_true=np.full(N, v))[1]:.3f}"
              f"{'   <- applied' if abs(v - KNOWN_TRUE_MEAN) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(v - 0.836) < 1e-9 else ''}"
              f"{'   <- X1 death_ascertainment 30% midpoint' if abs(v - 0.895) < 1e-9 else ''}")
    print("  CONF_KNOWN_SD (this run's one death-side interval move) -> rho_d 90%")
    for v in (0.068, 0.071, 0.072, 0.076):
        rd = np.clip(expit(logit(np.clip(
            beta_from_mean_sd(CONF_KNOWN_MEAN, v, N) * known_true, 1e-6, 1 - 1e-6))
            + rng.normal(0.0, RHO_D_SHOCK_SD, N)), 1e-6, RHO_MAX)
        q = qline(rd)
        print(f"    {v:.3f}  median {q[9]:.3f}  90% [{q[0]:.3f},{q[18]:.3f}]  "
              f"width {q[18] - q[0]:.3f}"
              f"{'   <- applied' if abs(v - CONF_KNOWN_SD) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(v - 0.072) < 1e-9 else ''}")

    # --------------------------------------------------------------------- write CSV
    rows = []
    for metric, q in (("cases", qc), ("deaths", qd)):
        rr = [round(float(v), 3) for v in q]                 # rounded ONCE
        ur = [round(1.0 - rr[len(rr) - 1 - i], 3) for i in range(len(rr))]
        uf = [round(1.0 / rr[len(rr) - 1 - i], 2) for i in range(len(rr))]
        for quantity, vals, fmt in (("reporting_rate", rr, "%.3f"),
                                    ("underreporting_rate", ur, "%.3f"),
                                    ("underreporting_factor", uf, "%.2f")):
            rows.append([FORECAST_DATE, anchor_date, COUNTRY, metric, quantity]
                        + [fmt % v for v in vals])

    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(HEADER)
        w.writerows(rows)
    print(f"\nWROTE {OUT_CSV}  ({len(rows)} rows)")
    for r in rows:
        print("   ", ",".join(r[:5]), "| median", r[5 + 9], "| 90%",
              r[5], "-", r[5 + 18])


if __name__ == "__main__":
    main()
