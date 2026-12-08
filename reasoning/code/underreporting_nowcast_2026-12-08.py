#!/usr/bin/env python3
"""
PRESENT-STATE UNDERREPORTING (ascertainment) NOWCAST -- DR Congo, 2026 Bundibugyo EVD.
forecast_date 2026-12-08   |   anchor_date 2026-12-05   |   country: DRC only.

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
`underreporting_evidence_2026-12-08.py`.  Nothing about this outbreak's case or death
counts is hard-coded or taken from the web.  Every EXTERNAL number below is a benchmark,
a surveillance-performance indicator, a composition SHARE, a CONTACT-pool share, or an
external MODEL-BASED ASCERTAINMENT ESTIMATE, each cited inline and, with URL and fetch
date, in reasoning/2026-12-08_underreporting-full.md.

Every judgement call is a NAMED CONSTANT in the PARAMETERS block, with its evidence and
the direction each piece of evidence pushed it.

THE HEADLINE OF THIS RUN.  The oldest open question in this build -- uncertainty #5, the
unverified August WHO AFRO attribution that pointed the OTHER WAY from the value in use --
is CLOSED, from the primary PDF, and the build has ACTED on it.  At the same time the
ledger's delay-adjusted CFR broke out of a seven-week plateau.
  (1) WHO AFRO Weekly External Situation Report 15 (data as of 2026-08-23) was retrieved
      and decoded: "302 confirmed deaths reported during the last seven days, including
      171 (56.6%) in the community and 131 (43.4%) in BVD treatment facilities".  Its
      7-day denominator CROSS-WALKS EXACTLY to the ledger (D(08-23) - D(08-16) = 302), so
      it is promoted to a MEASURED segment of `s` and the late-August LEVEL is now
      measured TWICE, two days apart, by two independent sources (0.590 and 0.566).
  (2) WHO EPI-WIN's BVD update of 2026-11-12 (data to 2026-11-10) re-measures the ALERT
      PIPELINE for the first time in 106 days -- "% of alerts investigated has risen from
      ~80% in September to ~100% in recent weeks" -- and it points UP.
  (3) WHO DON632 (2026-12-04) matches ALL FOUR columns of the ledger's 2026-12-02 row,
      but publishes NO death-location split, so `s`'s unmeasured tail grows to 654 deaths
      over 18 days.
  (4) X1's tenth vintage sits ONE day behind the anchor (five last run) and its
      multiplier ROSE 2.0508 -> 2.1184.
  (5) THE LEDGER FINALLY MOVED THE ESTIMATE.  p_obs 0.5019 -> 0.5064, the largest
      one-week move in eight runs; the seven-reading expanding-window span tripled
      (0.0016 -> 0.0045) and is monotone UP.  Cases/day fell 1.1% while deaths/day rose
      14.0%: the M7 streams DIVERGED.  Both D1 and D6 therefore push rho_c DOWN.
"""

import csv
import datetime as dt
import importlib.util
import os

import numpy as np

SEED = 20261208
N = 400_000
rng = np.random.default_rng(SEED)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
FORECAST_DATE = "2026-12-08"
COUNTRY = "DRC"
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")

# ========================================================================== PARAMETERS
# "PRIOR" = the value published by the 2026-12-01 run.

# --- p_obs: delay-adjusted CFR among ASCERTAINED cases ------------------------------
# CENTRE is computed from the repository, not set here (0.5064 this run, 0.5019 last).
# Only its logit spread is a judgement.
# PRIOR 0.178.  WIDENED to 0.182 -- the first widening this parameter has taken since
# 2026-10-27, and it is taken because the estimator stopped being a plateau.
#   (+) widening, and these dominate:
#       * the expanding window is now a DRIFT, not a plateau.  Seven readings
#         2026-11-29 .. the anchor run 0.5019 -> 0.5026 -> 0.5033 -> 0.5045 -> 0.5058 ->
#         0.5059 -> 0.5064: MONOTONE up, span 0.0045 against 0.0016 last run (2.8x).
#       * the free-delay Poisson back-calculation no longer BRACKETS the estimate.  Last
#         run theta ran 0.502-0.524 around an applied 0.5019; this run it runs 0.511-0.542
#         and the applied 0.5064 sits BELOW the whole range (the short windows read the
#         recent elevation; the cumulative estimator cannot).  Span 0.022 -> 0.031.
#       * the delay-pmf battery spread widened: 0.5020 (fast) .. 0.5191 (slow), with the
#         onset-basis reading 0.5151.
#   (-) narrowing:
#       * the joint deaths+recoveries Poisson MLE agrees to FOUR decimals for an EIGHTH
#         consecutive run (0.5064 vs 0.5064) at kappa_hat 0.6063;
#       * a FOURTH consecutive zero-day frontier gap, with the standing insp_fallback
#         (2026-12-05, SitRep n.205) again supplying an EMPTY values dict;
#       * X1's independently computed delay-corrected CONFIRMED-case CFR moved
#         47.7% -> 48.3% (median) while this estimator rose 0.5019 -> 0.5064, so the gap
#         NARROWED 2.5 pp -> 2.3 pp -- the two independent estimators moved TOGETHER.
#   Net: +0.004.
P_OBS_LOGIT_SD = 0.182

# --- p_bench: BDBV CFR under COMPLETE ascertainment ---------------------------------
# PRIOR mean 0.370, sd 0.082.  BOTH HELD for a TENTH run.
# A targeted search on 2026-12-08 again found no new BDBV CFR study, no serosurvey and no
# capture-recapture analysis for this outbreak.  WHO DON632 (2026-12-04) restates the
# historical BDBV case fatality ratios -- the 2007 and 2012 outbreaks "were 30% and 50%,
# respectively" -- which BRACKETS this prior's mean and its upper support but adds no new
# measurement; it is corroboration only and moves nothing.  The mean rests on B3g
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
# share share a denominator; DON630's window OVERLAPS DON625's and is DECONVOLVED there.
# The resulting shares are 0.65558 (2026-10-21..11-03, measured) and 0.61661
# (2026-11-04..11-17, derived).
# S_EARLY_UPLIFT is HELD at 0.03.  What changed is the LEVEL it is applied to, not the
# uplift itself: the structural argument for the first 2378 deaths having a HIGHER
# out-of-centre share than late August is unchanged (S2's "critical four-week detection
# gap"; S2's "large number of community deaths ... potentially associated with unsafe
# burial practices"; S4's ~40 tests/day early capacity against the 22 testing laboratories
# AFRO15 reports by 2026-08-23; S1's own 49% SDB-team coverage; and far lower treatment
# capacity early on, against AFRO15's 1308 beds at 64.7% occupancy).  Holding the uplift
# while re-basing the level is the CONSERVATIVE reading of the new evidence: it lowers the
# pre-window share 0.62000 -> 0.60811 rather than removing the judgement wholesale.
S_EARLY_UPLIFT = 0.03
# The 2026-08-24 .. 2026-09-24 segment still has no measurement, but it is now BRACKETED
# BY MEASUREMENTS AT BOTH ENDS (AFRO15's 0.56623 at its left edge, DON619's 0.70968 at its
# right) where last run its left anchor was the build's own judgement.  Same midpoint rule,
# strictly better inputs.
S_GAP_RULE = "midpoint of AFRO15 (left) and DON619 (right)"
# The 2026-11-18 .. anchor tail (654 deaths, 10.3% of the cumulative total, EIGHTEEN days)
# has no measurement and carries the DON630 residual, the nearest.  Last run the
# equivalent tail was 404 deaths over 12 days.  DON632 (2026-12-04) is a NEW BDBV DON and
# matches all four of the ledger's 2026-12-02 columns, but it publishes NO
# community-vs-treatment-centre split at all, which is exactly why this tail grew.
S_TAIL_RULE = "carries the DON630 residual share"
# q = P(a known out-of-centre death is EVER confirmed).
# PRIOR 0.77 (S1's measured 72% of validated alerts laboratory-tested, shaded UP by 0.05
# because the target is EVER confirmed and fatal alerts attract post-mortem swabbing, and
# shaded DOWN from anything higher by S1's 49% SDB coverage and B13's 1.73x insecurity
# odds of an unsuccessful burial).  RAISED to 0.775 -- the first move this parameter has
# made, and a deliberately small one.
#   The ONLY reading of the alert pipeline since S1 (2026-08-21, now 106 days old) arrived
#   this run: WHO EPI-WIN's BVD epidemiological update of 2026-11-12 (data as of
#   2026-11-10, source: COUSP situation report) states
#       "% of alerts investigated has risen from ~80% in September to ~100% in recent
#        weeks";
#       "% of validated alerts that are detected as deaths has decreased to ~5% in epi
#        week 45";
#       "Test positivity among all new samples has decreased to 12% in epi week 45".
#   All three point the same way: more alerts are worked through, fewer arrive already
#   dead, and more specimens are being taken per true case.  The WHO DG's "at the start of
#   the outbreak, two laboratories could test for the virus.  Today there are more than
#   two dozen" is the matching capacity statement.
#   CAPPED AT +0.005 because EPI-WIN measures alert INVESTIGATION, not laboratory
#   CONFIRMATION: S1's 72%-tested is still the only reading of the step q actually
#   describes.  +0.005 on q corresponds to moving the implied alert-testing rate 0.720 ->
#   0.725 -- far less than the indicator that was re-measured actually moved.  Held down
#   further by S1's 49% SDB coverage (unmeasured since August) and B13's insecurity odds.
Q_OUT_ETU_CONF = 0.775
# Blend weight on the mechanistic build against the mature-response analogue 0.878
# (B4's >=0.931 strict bound on the confirmed share of known DRC 2018-20 deaths, B13's
# 93.6% oral-swab completion for community deaths).  HELD at 0.75/0.25.
CONF_KNOWN_BLEND_W, CONF_KNOWN_ANALOGUE = 0.75, 0.878
# Published centre = the blend, shaded down by the same 0.005 the previous runs applied so
# that the published value sits on the mechanistic side of the blend.  HELD.
CONF_KNOWN_SHADE = 0.005
# PRIOR sd 0.074.  CUT to 0.072.
#   (-0.004) UNCERTAINTY #5 IS CLOSED, FROM THE PRIMARY DOCUMENT, AND ACTED ON.  It was
#       named explicitly in last run's "not released" list for this very parameter:
#       "S_EARLY_UPLIFT is a judgement applied to 2606 deaths (43% of the weight) with an
#       unverified August AFRO attribution pointing the other way".  The attribution is
#       now verified, its denominator cross-walks EXACTLY to the ledger, the build has
#       moved in its direction, and the gap segment is now bracketed by measurements at
#       BOTH ends instead of one.  Directly measured segments rise 22.5% -> 26.3% of
#       cumulative deaths.  This is the largest single piece of this leg's residual spread
#       being retired.
#   (+0.002) THE TAIL GREW.  DON632 published no death-location split, so the carried tail
#       goes 404 deaths / 12 d -> 654 deaths / 18 d (6.6% -> 10.3% of the cumulative
#       total) and the newest MEASURED share is 18 days stale.  'Unmeasured' on last run's
#       definition (gap + tail) rises 26.8% -> 28.5%.
#   (0.000) THE VALIDATION CREDIT IS KEPT, as before: the carried-forward rule was scored
#       on 2026-11-24 at +0.00228 (0.36% relative) over 881 deaths, a permanent fact about
#       a rule being applied again here.
#   NOT released, which is why the cut stops at 0.072: WHO EPI-WIN labels the
#       current-period community-death share "~65%" for the 7 days to 2026-11-10 against
#       DON630's deconvolved 61.7% for 2026-11-04..11-17 -- a +3.3 pp tension that a chart
#       label with no numerator cannot settle; q = 0.775 is still a shaded judgement whose
#       own step (laboratory confirmation) is 106 days unmeasured; ECDC still states that
#       DRC case and death data are "under continuous review and harmonisation"; and the
#       two newest DON denominators are off the ledger's own increments by 1 and 2 deaths.
CONF_KNOWN_SD = 0.072

# --- rho_d leg 2: KNOWN / TRUE deaths (Gibbons "under-ascertainment") ---------------
# PRIOR 0.835 (sd 0.084).  MEAN RAISED to 0.836; sd HELD at 0.084.
# Deaths that never generate any alert at all.  The net of two upward signals against two
# downward ones, all small:
#   1. UP (+0.0015).  X1's `death_confirmation` REVERSED UP decisively at this vintage:
#      30% 0.349-0.442 -> 0.368-0.462 and 90% 0.237-0.643 -> 0.256-0.680, the largest
#      single-vintage move this parameter has made.  Last run took -0.0025 when it resumed
#      its decline, so a credit is owed back -- but only PART of it, because one vintage
#      is one vintage, which is precisely the rule last run applied in the other
#      direction.  (`death_ascertainment` is marginally DOWN, 0.878-0.915 -> 0.877-0.912;
#      it still sits ABOVE this build and is still NOT an input.)
#   2. UP (+0.0010).  WHO EPI-WIN (data to 2026-11-10): "% of validated alerts that are
#      detected as deaths has decreased to ~5% in epi week 45".  Fewer alerts arriving
#      already dead is the exact mechanism this leg measures -- deaths that reach the
#      system only as deaths, or not at all.  Test positivity falling to 12% points the
#      same way.
#   3. DOWN (-0.0010).  The epidemic's centre of gravity has MOVED into the province with
#      the worst surveillance.  WHO DON632 (data to 2026-12-02): in the preceding 21 days
#      Nord-Kivu reported the HIGHEST number of cases (671 against Ituri's 576) -- the
#      first time it has led -- and accounted for 57.4% of newly reported deaths; weekly
#      contact follow-up has run 79-84% for eight weeks "with the lowest performance in
#      Nord Kivu", whose DON630 provincial follow-up was 77% against Ituri's 86%.  Ituri's
#      cumulative case share falls 67.71% -> 66.46%.  Insecurity, displacement, transport
#      and connectivity "continue to constrain surveillance and response operations".
#      S9's finding -- Nord-Kivu zones have HIGHER adjusted odds of a reported death than
#      Ituri zones, OR 1.46 (95% CrI 0.99-2.14), consistent with a ~1.25-fold difference
#      in the DEATH-to-CASE ascertainment ratio -- is why this penalty is SMALLER on the
#      death side than the case side, where it is carried in RHO_C_SHOCK_SD.
#   4. DOWN (-0.0005).  ECDC's contact-follow-up level slipped: the twelfth reading is
#      81.2% (2026-12-03) against 85.1%, taking the seven-reading post-dip level
#      82.65% -> 82.44%.
#   Held up structurally, as before, by X3's "Deaths are considered a more reliable
#   indicator of epidemic growth, given higher relative ascertainment of fatal outcomes",
#   and by the fact that ~57-71% of CONFIRMED deaths are community deaths, which proves
#   community deaths reach and pass through the system at scale rather than vanishing.
#   Net +0.001.  There is still NO direct measurement of this quantity, so the sd stays
#   the widest in the build.
KNOWN_TRUE_MEAN, KNOWN_TRUE_SD = 0.836, 0.084

# --- structural shock on rho_d -------------------------------------------------------
# PRIOR 0.094.  NARROWED to 0.092 -- the best corroboration week in the series:
#     * THREE independent external sources each match a DIFFERENT ledger row EXACTLY.
#       ECDC's 2026-12-03 update states 12 484 / 6 162 / 1 244 / 3 474 "data up until
#       1 December" -- all FOUR columns of the repository's 2026-12-01 row, for a THIRD
#       consecutive week.  WHO DON632 (published 2026-12-04) states 12 550 confirmed
#       cases, 6209 confirmed deaths, 3512 recoveries and 1194 patients in isolation as of
#       2026-12-02 -- all FOUR columns of the repository's 2026-12-02 row, and the first
#       time a WHO primary document has matched the ledger on all four.  X1's stated
#       denominator, 12 668, is exactly the repository's 2026-12-04 row -- ONE day behind
#       the anchor.
#     * BOTH provincial splits sum EXACTLY to the rows they belong to (ECDC 12 484 / 6 162
#       across eight provinces; DON632 12 550 / 6 209 across the same eight).
#     * the mirror frontier is 2026-12-05 = THE ANCHOR, a ZERO-day gap for a FOURTH
#       consecutive week; the standing insp_fallback (2026-12-05, SitRep n.205) again
#       supplied an EMPTY values dict, so no scrape value enters this run's series at all;
#       the newest scrape row anywhere in the metadata is still 2026-10-23;
#     * the 2026-12-01 run's anchor row (2026-11-29) is UNCHANGED in all four columns --
#       an EIGHTH consecutive clean retrospective validation -- as are 2026-10-31,
#       2026-11-07, 2026-11-14, 2026-11-20 and 2026-11-21; all six new days are
#       mirror-carried; the cumulative columns have ZERO backward steps;
#     * NO new mirror-vs-scrape conflict since 2026-11-06 -- 29 days.
#   WIDENING: ECDC still repeats that DRC case and death data are "under continuous review
#     and harmonisation".  That is why the cut is 0.002 and not larger.
RHO_D_SHOCK_SD = 0.092

# --- D4: external analogue prior on the EVD CASE reporting rate ---------------------
# MEAN HELD at Beta(0.608, 0.133) for a FIFTEENTH run; weight HELD at 0.17.
# D4 is by construction an EXTERNAL analogue, quasi-independent of this outbreak's own
# data, and nothing external to this outbreak changed this week.  Anchors: Gignoux
# capture-recapture 0.26 (0.34 on the union of lists); CDC/Meltzer 0.40; B6's Sierra Leone
# districts 0.27-0.68 in Oct 2014 rising to >=0.83 by Mar 2015; Scarpino 0.83; B12's
# DRC-specific 0.68-0.96; B9's 6% unrecognised symptomatic EVD; B3g's species-matched 0.85
# (95% CrI 0.68-0.97) with a serosurvey cross-check at 0.79.  B6's "maturing response"
# premise, which is the main reason the mean sits as high as 0.608, is pulled BOTH ways
# again this week -- the alert pipeline's first fresh reading in 106 days points UP, while
# the epidemic's centre of gravity has moved into the worst-followed province -- and both
# of those are THIS outbreak's evidence, which belongs in D5 and in the shocks, not here.
D4_MEAN, D4_SD = 0.608, 0.133

# --- D5: this outbreak's own surveillance funnel (two Gibbons legs) -----------------
# leg A = P(a true symptomatic BDBV case ever becomes a validated alert / reaches care).
# PRIOR Beta(0.744, 0.117).  The MEAN is re-derived by the SAME established formula on a
# TWELFTH contact-follow-up reading and comes back at 0.743; the sd is HELD at 0.117.
# ECDC publishes "% of identified case contacts under follow-up in the affected
# provinces" -- the SAME indicator, same source, now TWELVE consecutive readings:
#     2026-10-30 87.2   2026-11-03 84.0   2026-11-05 83.9   2026-11-06 82.7
#     2026-11-09 69.8   2026-11-11 79.7   2026-11-12 85.5   2026-11-13 80.9
#     2026-11-16 83.1   2026-11-19 81.6   2026-11-26 85.1   2026-12-03 81.2   <-- NEW
# The 69.8% sits 5.96 sd below the mean of the other ELEVEN.  The robust level is the mean
# of the SEVEN post-dip readings, 82.44% (82.65% on six last run).  WHO's separately
# defined contact indicator reads 81% at DON632 -- though its averaging window changed
# from 14 days to 21 -- and DON632 adds that weekly rates have run 79-84% for eight weeks.
CONTACT_FU_PREV = 0.872    # ECDC 2026-10-30, the reading the ORIGINAL leg-A mean was set on
CONTACT_FU_RULE = "mean of the seven readings published after the 2026-11-09 outlier"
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
# PRIOR sd 0.117.  HELD.  Two considerations that cancel:
#   (-) the indicator has now produced SEVEN post-dip readings inside a 79.7-85.5 band,
#       and WHO's own separately defined series corroborates the level at 81%;
#   (+) the national figure is hiding a WORSENING COMPOSITION.  DON632 puts Nord-Kivu
#       ahead of Ituri on 21-day cases for the first time (671 vs 576) while naming it the
#       lowest performer on contact follow-up (77% against Ituri's 86% at DON630), and
#       WHO RRA v5's framing -- more than 80% of new infections found OUTSIDE contact
#       lists -- says detection is overwhelmingly reactive, which is exactly the part of
#       leg A that nothing measures.
D5_LEGA_SD = 0.117
# leg B = P(ever confirmed | validated alert).  MEAN RAISED 0.78 -> 0.785; sd CUT
# 0.075 -> 0.073.
#   MEAN +0.005, for the same reason and with the same cap as q above: WHO EPI-WIN's
#   2026-11-12 update is the FIRST re-measurement of the alert pipeline since S1
#   (106 days), and "% of alerts investigated has risen from ~80% in September to ~100% in
#   recent weeks", with test positivity down to 12% and validated alerts detected as
#   deaths down to ~5%.  Capped at +0.005 because that indicator is alert INVESTIGATION,
#   not laboratory CONFIRMATION, and S1's 72%-tested remains the only reading of the step
#   this leg describes.
#   SD -0.002.  The census direction assigned on 2026-11-24 and scored on 2026-12-01 has
#   now held for a SECOND week, and held in the way that discriminates: last run's caveat
#   was that most of the fall came on a single day (2124 -> 1161) and might be an
#   administrative re-count, which would leave a FLAT level afterwards.  Instead the census
#   has continued to fall SMOOTHLY -- 1194, 1197, 1244, 1194, 1117, 1074, 1019 -- to 54%
#   below its 2026-11-21 peak, with the funnel ratio at 16.21 d against 34.73 d at the
#   peak.  That is throughput, not a re-definition.  The cut stops at 0.002 because the
#   left-hand funnel is still dark (122-147 days) so the INFLOW still cannot be observed,
#   and a suspect discharged as NEGATIVE was never a missed case.
D5_LEGB_MEAN, D5_LEGB_SD = 0.785, 0.073

# --- D6: an external MODEL-BASED ascertainment estimate for THIS outbreak -----------
# X1: epiforecasts "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak",
# dev build.  RE-READ this run at a NEW (TENTH) vintage: data cut-off 2026-12-04, pages
# updated 2026-12-08 -- ONE day behind this run's anchor, against five last run.
# Verified this vintage: infections to date, reported and unreported, "30% 24 565-29 106,
# 60% 22 120-32 170, 90% 18 602-38 353"; 12 668 laboratory-confirmed cases by the cut-off;
# "roughly 1.5-3.0x as many infections" (1.4-3.0x last vintage).
# ONLY THE RATIO IS USED.  No case or death count is taken from the web.  (That X1's
# 12 668 equals the repository's 2026-12-04 row exactly is recorded as corroboration.)
# Multiplier M = infections / confirmed-by-cut-off, formed from X1's own two numbers:
#     median  = midpoint of the 30% interval = (24565+29106)/2 = 26835.5 ; /12668 = 2.1184
#     90% low = 18602/12668 = 1.4684 ;  90% high = 38353/12668 = 3.0275
D6_MULT_MED = 26835.5 / 12668.0
# X1's OWN implied log-sd, from its two 90% tails against its median:
#     (ln 2.1184 - ln 1.4684)/1.645 = 0.2228 ;  (ln 3.0275 - ln 2.1184)/1.645 = 0.2171
#     => 0.2200  (0.2241 last vintage: X1's own interval narrowed slightly)
D6_X1_IMPLIED_LOGSD = 0.2200
# PRIOR total log-sd 0.272, of which the extra (non-X1) component was 0.154.
# The extra component is CUT 0.154 -> 0.143, giving back most of last run's +0.014, for
# reasons that are the mirror images of the reasons last run gave for adding it:
#   * THE STATIONARITY ASSUMPTION IS ALMOST GONE AGAIN.  Last run the vintage lag was five
#     days and 0.014 was added for it.  The lag is ONE day now, so the ratio measured at
#     2026-12-04 is carried across a single day to a 2026-12-05 anchor.
#   * CONVERGENCE IS FLAT TO SLIGHTLY BETTER on the diagnostics that were cited: the worst
#     R-hat improved 1.022 -> 1.017 and the lowest tail ESS improved 92 -> 97, against the
#     lowest bulk ESS slipping 60 -> 58; divergent transitions are 0 of 2000 for a second
#     vintage.  The page still says the joint fit "passes the convergence checks with
#     warnings", the bulk ESS being below the 100 threshold.
#   NOT released, which is why the cut stops at 0.143 rather than returning to 0.140:
#     the MULTIPLIER ITSELF JUMPED.  Ten vintages run 2.242 -> 2.204 -> 2.226 -> 2.250 ->
#     2.027 -> 2.071 -> 1.977 -> 2.056 -> 2.051 -> 2.118: the five readings that had
#     settled around ~2.04 at a log-sd of ~0.019 are now six readings around ~2.05 at
#     ~0.026, a 3.3% one-vintage move.  The level-shift reading survives but is looser than
#     it was.  Also not released: X1's own limitations page (re-read 2026-12-08) still says
#     "every estimate is a model-based extrapolation under strong assumptions, not a
#     measurement", that most quantities "rest on weakly-informed priors, often from other
#     outbreaks" and "their posteriors largely track those priors", and that the testing
#     fraction and specimens per suspect are "each one value over the window" although
#     "ascertainment probably rose".
#   Total: sqrt(0.2200^2 + 0.143^2) = 0.2624.
D6_MULT_LOGSD = 0.262
# TARGET ALIGNMENT.  X1's ratio is (confirmed BY the cut-off) / (infections to date); this
# task's target is (EVER confirmed) / (true cases with ONSET by the anchor).  Two
# corrections, both raising the ratio:
#   (i)  cases already onset but not yet confirmed will still be confirmed -- the evidence
#        script puts the in-transit pool at 3.4% (7 d), 4.9% (10 d) or 6.9% (14 d) of the
#        confirmed total at the anchor confirmation rate of 62.9/day;
#   (ii) X1's "infections to date" includes people infected but not yet symptomatic, which
#        this task's onset-based denominator excludes: ~2.5-3.5% at a ~7-day incubation.
# Combined (1+0.034..0.069)/(1-0.025..0.035) = 1.061-1.108, midpoint 1.084; RE-DERIVED to
# 1.08 from last run's 1.09 purely because the anchor confirmation rate fell 68.6 -> 62.9
# per day, which shrinks the in-transit pool.  Truncated to [1.00, 1.20].
# NOTE this is the one place where the late-reporting task's object (the backfill pool)
# enters this one, and only to translate an external quantity.
D6_TRANSIT_ADJ_MEAN, D6_TRANSIT_ADJ_SD = 1.08, 0.05
D6_TRANSIT_ADJ_LO, D6_TRANSIT_ADJ_HI = 1.00, 1.20

# --- combination ---------------------------------------------------------------------
# Weights 0.27/0.17/0.17/0.15/0.24 -> 0.26 D1 / 0.17 D1b / 0.17 D4 / 0.15 D5 / 0.25 D6.
#   D6 is RAISED 0.24 -> 0.25, reversing last run's cut on exactly the two grounds that
#   last run named and that have now reversed back: its vintage lag is 1 day instead of 5,
#   and its convergence diagnostics are flat-to-better instead of deteriorating.  The move
#   is symmetric with last run's and is taken for the same reasons in reverse, NOT for the
#   direction the multiplier moved.  The 0.01 comes from D1, which is the route most
#   exposed this week to the single open question the ledger just opened (is the CFR rise
#   ascertainment, or a case curve turning over ahead of its death curve?).
#   D1b, D4 and D5 are held.  D1b's grid RE-CUT this run and now starts at 2026-05-24,
#   covering 12 657 of the 12 758 cumulative cases (99.2%).  The FIRST window clips again
#   (p_obs,w = 0.3024 < p_bench, 902 cases = 7.1% of the total), which assigns the UPPER
#   bound rho_c,w = rho_d to the outbreak's least-ascertained phase: the residual bias is
#   still UP, explicit and bounded.  The LAST window now reads p_obs,w = 0.5513, the
#   highest of any window since 2026-08-15, which is the ledger's new signal expressed in
#   the one route that can localise it in time.
W_D1, W_D1B, W_D4, W_D5, W_D6 = 0.26, 0.17, 0.17, 0.15, 0.25

# --- structural shock on rho_c -------------------------------------------------------
# PRIOR 0.173.  CUT to 0.170.
#   NARROWING -- three items from last run's OWN widening list have been retired:
#     * "the AFRO channel remains unretrievable" (uncertainty #15, carried for five runs):
#       the AFRO Weekly External Situation Report 15 PDF was retrieved and decoded this
#       run.  Together with the DON item-URL probe (re-run here: DON631-632 return HTTP
#       200, DON633-640 return 404), both halves of the demonstrated evidence-gathering
#       blind spot are now tested rather than assumed.
#     * "S1's alert indicators are fourteen weeks old": the alert pipeline has its FIRST
#       re-measurement in 106 days (WHO EPI-WIN, data to 2026-11-10) and it points UP.
#     * "D6's vintage lag is back to five days": it is ONE day.
#     * Provenance is the best it has been: THREE independent external sources each match
#       a DIFFERENT ledger row exactly, both provincial splits sum exactly, an eighth
#       clean retrospective validation, a fourth zero-gap week, 29 days without a conflict.
#     * The census direction assignment has held for a SECOND week and has now held in the
#       way that discriminates against the administrative-re-count reading.
#   WIDENING, and why the cut stops at 0.003:
#     * THE COMPOSITION SHIFT IS NEW AND ADVERSE.  WHO DON632 puts Nord-Kivu ahead of
#       Ituri on 21-day cases for the FIRST time (671 vs 576) and gives it 57.4% of newly
#       reported deaths, while naming it the lowest performer on contact follow-up.  A
#       cumulative national ascertainment estimate is being read across a system whose
#       epicentre has moved into its worst-surveilled province.
#     * THE LEDGER HAS OPENED A QUESTION IT CANNOT ANSWER.  p_obs broke a seven-week
#       plateau (0.5019 -> 0.5064; seven-reading span 0.0016 -> 0.0045, monotone up) and
#       the M7 streams DIVERGED (cases/day -1.1%, deaths/day +14.0%).  That is equally
#       consistent with case ascertainment deteriorating and with a case curve that has
#       turned over while its death curve still lags.  This build cannot distinguish them,
#       so the direction is taken (p_obs rises, rho_c falls) but none of the uncertainty
#       is released.
#     * The left-hand funnel is dark for 122-147 days; D1b's first window clips again;
#       S9's zone-level heterogeneity (OR 1.46, 95% CrI 0.99-2.14) is unresolved and S5
#       confirms there is no zone-level ascertainment data with which to resolve it.
RHO_C_SHOCK_SD = 0.170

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


def weighted_s(w, s_afro, s_625, s_630):
    """Death-weighted CUMULATIVE out-of-treatment-centre share of CONFIRMED deaths.

    `w` is the dict of segment weights from the evidence script -- confirmed-death
    increments read off the repository.  The SHARES are the five external measurements
    (AFRO15 NEW this run, DON619, DON622, DON625, DON630-deconvolved) plus the two named
    interpolation judgements declared in the PARAMETERS block.
    Returns (s, table) where table lists (label, weight, share, basis).
    """
    late_aug = 0.5 * (S_SHARE_S1 + s_afro)          # S_LATE_AUG_RULE
    s_pre = late_aug + S_EARLY_UPLIFT
    s_gap = 0.5 * (s_afro + S_SHARE_DON619)         # S_GAP_RULE
    segs = [
        ("start..2026-08-16 (2-source base + uplift)", w["pre"], s_pre, "extrapolated"),
        ("2026-08-17..2026-08-23 (AFRO15, NEW)", w["afro15"], s_afro, "MEASURED"),
        ("2026-08-24..2026-09-24 (interpolated)", w["gap"], s_gap, "interpolated"),
        ("2026-09-25..2026-10-06 (DON619)", w["don619"], S_SHARE_DON619, "MEASURED"),
        ("2026-10-07..2026-10-20 (DON622)", w["don622"], S_SHARE_DON622, "MEASURED"),
        ("2026-10-21..2026-11-03 (DON625)", w["don625"], s_625, "MEASURED"),
        ("2026-11-04..2026-11-17 (DON630 resid.)", w["don630"], s_630, "derived"),
        ("2026-11-18..anchor (carries DON630)", w["tail"], s_630, "carried"),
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
        "ev", os.path.join(HERE, "underreporting_evidence_2026-12-08.py"))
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
          f"   [prior run 0.5019 -- the largest one-week move in eight runs]")
    print(f"anchor row is scrape-supplied: {E['anchor_is_scrape']} "
          f"({E['frontier_gap_days']} d past the frontier; mirror frontier "
          f"{E['mirror_frontier']})   post-frontier scrape rows: "
          f"{E['provisional'] or 'NONE'}   insp_fallback {E['insp_fallback_date']} "
          f"(SitRep n.{E['insp_fallback_report']}) empty: {E['insp_fallback_empty']}")
    print(f"previous run's anchor row (2026-11-29) revised? "
          f"{E['prior_anchor_revised'] or 'no column changed'}   "
          f"all previous anchors stable: {E['prior_anchors_stable']}   "
          f"new days scrape-supplied: {E['new_days_scraped'] or 'NONE'}")
    print(f"AFRO15 7-day death denominator cross-walks EXACTLY: {E['afro15_exact']}   "
          f"DON619/622 exact: {E['don_walk_exact']}   DON625/630 within 3: "
          f"{E['don_walk_near']}")
    print(f"s coverage: MEASURED {100 * E['s_measured_frac']:.1f}% (22.5% last run), "
          f"derived {100 * E['s_derived_frac']:.1f}%, interpolated "
          f"{100 * E['s_weights']['gap'] / aD:.1f}%, extrapolated "
          f"{100 * E['s_extrapolated_frac']:.1f}%, carried "
          f"{100 * E['s_weights']['tail'] / aD:.1f}%   'unmeasured' (gap+tail) "
          f"{100 * E['s_unmeasured_frac']:.1f}% (26.8% last run)")
    print(f"newest MEASURED death-location share {E['don_staleness_days']} d stale "
          f"(12 d last run); newest BDBV DON: DON{E['newest_bdbv_don']} -- NEW, matches "
          f"the ledger on all four columns, but publishes NO death-location split; "
          f"DON{E['first_absent_don']}+ VERIFIED absent")
    print(f"carried-forward rule, scored 2026-11-24: carried "
          f"{E['prior_carried_share']:.5f} vs measured "
          f"{E['prior_tail_measured_share']:.5f} over {E['prior_tail_deaths']:.0f} "
          f"deaths  -> error {E['prior_tail_measured_share'] - E['prior_carried_share']:+.5f}"
          f"   (applied again here to a {E['tail_days']}-day, "
          f"{E['s_weights']['tail']:.0f}-death tail)")
    print(f"2026-10-30 harmonisation gap = {E['anomaly_1030']['harmonisation_gap']:.0f} "
          f"(= ECDC's stated 314: {E['anomaly_1030']['equals_ecdc_314']}); repeated: "
          f"{E['anomaly_1030']['repeated']}; monotonicity breaks: "
          f"{sum(len(v) for v in E['monotonicity'].values())}")
    print(f"external rows matching the repository exactly: ECDC 2026-12-01 "
          f"{E['ecdc_agree']}, WHO DON632 2026-12-02 {E['don632_agree']}, X1 denominator "
          f"at {E['x1_cutoff']} {E['x1_denominator_matches']} (vintage lag "
          f"{E['x1_vintage_lag_days']} d)   provincial splits sum to the ledger row: "
          f"{E['prov_split_consistent']}   -> {E['n_external_rows_matched']} independent "
          f"sources, 3 different rows")
    print(f"composition: Ituri case share {100 * E['ituri_case_share']:.2f}% "
          f"(67.71% last run), Nord-Kivu {100 * E['nk_case_share']:.2f}%; Nord-Kivu now "
          f"LEADS the 21-day case count: {E['nk_leads_21d']}, with "
          f"{100 * E['nk_21d_death_share']:.1f}% of newly reported deaths")
    print(f"ECDC contact follow-up, twelve readings "
          f"{[f'{100 * v:.1f}%' for _, v in E['contact_fu']]}")
    print(f"   dip z-score {E['dip_z']:+.2f}   robust level "
          f"{100 * E['contact_fu_now']:.2f}%   ratio {E['contact_fu_ratio']:.5f}")
    print(f"alert pipeline re-measured after {E['s1_staleness_days']} days (WHO EPI-WIN, "
          f"data to {E['epiwin']['asof']}): alerts investigated "
          f"~{100 * E['epiwin']['alerts_investigated_sep']:.0f}% (Sep) -> "
          f"~{100 * E['epiwin']['alerts_investigated_now']:.0f}%; validated alerts "
          f"detected as deaths ~{100 * E['epiwin']['validated_alerts_dead']:.0f}%; test "
          f"positivity {100 * E['epiwin']['test_positivity']:.0f}%")
    print(f"isolation census at the anchor {E['iso_recent'][-1]:.0f} (peak "
          f"{E['iso_peak']:.0f} in the window); funnel ratio {E['funnel_anchor']:.2f} d "
          f"(17.41 d last run) -- the census STAYED drained for a second week and fell "
          f"SMOOTHLY, which the administrative-re-count reading would not produce")
    print(f"M7 streams: cases/day {E['m7']['confirmed cases/day'][0]:.1f} -> "
          f"{E['m7']['confirmed cases/day'][1]:.1f} "
          f"({100 * E['m7']['confirmed cases/day'][2]:+.1f}%), deaths/day "
          f"{E['m7']['confirmed deaths/day'][0]:.1f} -> "
          f"{E['m7']['confirmed deaths/day'][1]:.1f} "
          f"({100 * E['m7']['confirmed deaths/day'][2]:+.1f}%)  -> DIVERGED")
    print("=" * 78)

    # ------------------------------------------------- rho_d leg 1 arithmetic, printed
    S_OUT_ETU, s_table = weighted_s(E["s_weights"], E["s_afro15"], E["s_625"],
                                    E["s_630_resid"])
    print("\nrho_d LEG 1 ARITHMETIC (confirmed / known deaths)")
    print(f"    the late-August LEVEL is now measured TWICE: S1 {S_SHARE_S1:.5f} "
          f"(2026-08-21) and AFRO15 {E['s_afro15']:.5f} (7 d to 2026-08-23) -> "
          f"two-source mean {0.5 * (S_SHARE_S1 + E['s_afro15']):.5f}  "
          f"[last run used S1 alone, 0.59000]")
    print("    death-weighted CUMULATIVE out-of-treatment-centre share of CONFIRMED "
          "deaths, on FIVE measured segments:")
    for lbl, w, sh, basis in s_table:
        print(f"       {lbl:44s} deaths {w:7.0f}  x share {sh:.5f}  = {w * sh:9.1f}"
              f"   [{basis}]")
    print(f"       {'TOTAL':44s} deaths "
          f"{sum(x[1] for x in s_table):7.0f}  -> s = {S_OUT_ETU:.5f}"
          f"   [prior run s = 0.63953 -> 0.63837]")
    ck_mech, a_share = conf_known_from_s_q(S_OUT_ETU, Q_OUT_ETU_CONF)
    ck_blend = (CONF_KNOWN_BLEND_W * ck_mech
                + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE)
    CONF_KNOWN_MEAN = round(ck_blend - CONF_KNOWN_SHADE, 3)
    print(f"    q (P(known out-of-centre death EVER confirmed))       = "
          f"{Q_OUT_ETU_CONF:.3f}   [prior run 0.770]")
    print(f"    => a (treatment-centre share of KNOWN deaths)         = {a_share:.5f}")
    print(f"    => confirmed/known (mechanistic)                      = {ck_mech:.5f}")
    print(f"    blended {CONF_KNOWN_BLEND_W:.2f}/{1 - CONF_KNOWN_BLEND_W:.2f} with the "
          f"mature-response analogue {CONF_KNOWN_ANALOGUE:.3f} = {ck_blend:.5f}")
    print(f"    published centre (blend - {CONF_KNOWN_SHADE:.3f})      = "
          f"{CONF_KNOWN_MEAN:.3f}   [prior run 0.844]   sd {CONF_KNOWN_SD:.3f} "
          f"[prior 0.074 -- cut as uncertainty #5 closed, less what the tail cost]")
    # decomposition of the centre's move, so the write-up can attribute it
    ck_old_s_old_q = round(CONF_KNOWN_BLEND_W * conf_known_from_s_q(0.63837, 0.77)[0]
                           + 0.25 * CONF_KNOWN_ANALOGUE - CONF_KNOWN_SHADE, 3)
    ck_new_s_old_q = round(CONF_KNOWN_BLEND_W * conf_known_from_s_q(S_OUT_ETU, 0.77)[0]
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
          f"[last run 0.94782]")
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
          f"{lega_sec_mult:.5f} = {D5_LEGA_MEAN:.3f}   [prior run 0.744]   sd "
          f"{D5_LEGA_SD:.3f} [held]")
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
          f"(p_obs,w = {W_pobs[-1]:.4f}) is the highest since 2026-08-15 -- this week's "
          f"ledger signal, localised in time.")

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
    print(f"\nD6: multiplier median {D6_MULT_MED:.4f}x [prior vintage 2.0508x], log-sd "
          f"{D6_MULT_LOGSD:.3f} [prior 0.272] = sqrt({D6_X1_IMPLIED_LOGSD:.4f}^2 + "
          f"0.143^2); implied 90% multiplier range "
          f"{D6_MULT_MED * np.exp(-1.645 * D6_MULT_LOGSD):.2f}-"
          f"{D6_MULT_MED * np.exp(1.645 * D6_MULT_LOGSD):.2f}x; transit adjustment "
          f"{D6_TRANSIT_ADJ_MEAN:.2f} [prior 1.09, re-derived down as the anchor "
          f"confirmation rate fell 68.6 -> {E['case_rate7']:.1f}/day]")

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
    print(f"    absolute 90% width: cases {qc[18] - qc[0]:.3f} [prior 0.312]  "
          f"deaths {qd[18] - qd[0]:.3f} [prior 0.316]")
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
    for v in (0.460, 0.4918, 0.4963, 0.5019, 0.5064, 0.5151, 0.5191, 0.530, 0.542):
        print(f"    {v:.4f}  {rerun(p_obs=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - p_obs_c) < 1e-4 else ''}"
              f"{'   <- last run' if abs(v - 0.5019) < 1e-9 else ''}"
              f"{'   <- crude (undelay-adjusted)' if abs(v - 0.4963) < 1e-9 else ''}"
              f"{'   <- top of the free-delay back-calculation range' if abs(v - 0.542) < 1e-9 else ''}")
    print("  D6 multiplier (infections / confirmed) ->  rho_c")
    for m in (1.4, 1.4684, 1.8, 2.0508, D6_MULT_MED, 2.25, 3.0275, 3.5, 4.0):
        print(f"    {m:.4f}x  "
              f"{rerun(d6=np.clip(D6_TRANSIT_ADJ_MEAN / m, 1e-6, 1.0 - 1e-9) * np.ones(N))[0]:.3f}"
              f"{'   <- applied median' if abs(m - D6_MULT_MED) < 1e-3 else ''}"
              f"{'   <- last run' if abs(m - 2.0508) < 1e-9 else ''}"
              f"{'   <- IHR EC 2026-08-28 three- to four-fold' if m in (3.5, 4.0) else ''}")
    print("  D4 mean ->  rho_c")
    for v in (0.50, 0.55, 0.608, 0.70, 0.79, 0.85):
        print(f"    {v:.3f}  {rerun(d4=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - D4_MEAN) < 1e-9 else ''}")
    print("  D5 leg A mean (the contact-follow-up / security lever) ->  rho_c")
    for v in sorted({0.550, 0.650, round(D5_LEGA_PRIOR_MEAN * fu_ratio, 4), 0.735,
                     0.744, D5_LEGA_MEAN, 0.750, 0.800}):
        d5v = np.full(N, v) * beta_from_mean_sd(D5_LEGB_MEAN, D5_LEGB_SD, N)
        print(f"    {v:.4f}  {rerun(d5=d5v)[0]:.3f}"
              f"{'   <- applied' if abs(v - D5_LEGA_MEAN) < 1e-9 else ''}"
              f"{'   <- indicator at face value' if abs(v - round(D5_LEGA_PRIOR_MEAN * fu_ratio, 4)) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(v - 0.744) < 1e-9 else ''}"
              f"{'   <- pre-dip anchor' if abs(v - 0.750) < 1e-9 else ''}")
    print("  D5 leg B mean (the alert-pipeline lever) ->  rho_c")
    for v in (0.72, 0.75, 0.78, D5_LEGB_MEAN, 0.80, 0.85):
        d5v = beta_from_mean_sd(D5_LEGA_MEAN, D5_LEGA_SD, N) * np.full(N, v)
        print(f"    {v:.3f}  {rerun(d5=d5v)[0]:.3f}"
              f"{'   <- applied' if abs(v - D5_LEGB_MEAN) < 1e-9 else ''}"
              f"{'   <- prior run / S1 at face value' if abs(v - 0.78) < 1e-9 else ''}")
    print("  D6 weight ->  rho_c")
    for wd6 in (0.0, 0.12, 0.24, 0.25, 0.35, 0.50):
        rest = 1.0 - wd6
        base = np.array([W_D1, W_D1B, W_D4, W_D5], float)
        base = base / base.sum() * rest
        print(f"    {wd6:.2f}  {rerun(w=(base[0], base[1], base[2], base[3], wd6))[0]:.3f}"
              f"{'   <- applied' if abs(wd6 - W_D6) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(wd6 - 0.24) < 1e-9 else ''}")
    print("  s (cumulative out-of-centre share of confirmed deaths) -> conf/known -> rho_d")
    for s_ in (0.566, 0.59, 0.605, round(S_OUT_ETU, 5), 0.63837, 0.65, 0.669, 0.70, 0.75):
        v, _ = conf_known_from_s_q(s_, Q_OUT_ETU_CONF)
        bl = round(CONF_KNOWN_BLEND_W * v + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE
                   - CONF_KNOWN_SHADE, 3)
        print(f"    s={s_:.5f} -> conf/known {bl:.3f} -> rho_d "
              f"{rerun(conf_known=np.full(N, bl))[1]:.3f}"
              f"{'   <- applied' if abs(s_ - round(S_OUT_ETU, 5)) < 1e-9 else ''}"
              f"{'   <- last run' if abs(s_ - 0.63837) < 1e-9 else ''}")
    print("  q (P(known out-of-centre death EVER confirmed)) -> conf/known -> rho_d")
    for q_ in (0.72, 0.75, 0.77, Q_OUT_ETU_CONF, 0.80, 0.85):
        v, _ = conf_known_from_s_q(S_OUT_ETU, q_)
        bl = round(CONF_KNOWN_BLEND_W * v + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE
                   - CONF_KNOWN_SHADE, 3)
        print(f"    q={q_:.3f} -> conf/known {bl:.3f} -> rho_d "
              f"{rerun(conf_known=np.full(N, bl))[1]:.3f}"
              f"{'   <- applied' if abs(q_ - Q_OUT_ETU_CONF) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(q_ - 0.77) < 1e-9 else ''}")
    print("  confirmed/known ->  rho_d")
    for v in (0.800, 0.820, 0.835, 0.844, CONF_KNOWN_MEAN, 0.878, 0.930):
        print(f"    {v:.3f}  {rerun(conf_known=np.full(N, v))[1]:.3f}"
              f"{'   <- applied' if abs(v - CONF_KNOWN_MEAN) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(v - 0.844) < 1e-9 else ''}")
    print("  known/true ->  rho_d")
    for v in (0.760, 0.800, 0.835, 0.836, 0.880, 0.895, 0.910):
        print(f"    {v:.3f}  {rerun(known_true=np.full(N, v))[1]:.3f}"
              f"{'   <- applied' if abs(v - KNOWN_TRUE_MEAN) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(v - 0.835) < 1e-9 else ''}"
              f"{'   <- X1 death_ascertainment 30% midpoint' if abs(v - 0.895) < 1e-9 else ''}")
    print("  CONF_KNOWN_SD (this run's one death-side interval move) -> rho_d 90%")
    for v in (0.070, 0.072, 0.074, 0.078):
        rd = np.clip(expit(logit(np.clip(
            beta_from_mean_sd(CONF_KNOWN_MEAN, v, N) * known_true, 1e-6, 1 - 1e-6))
            + rng.normal(0.0, RHO_D_SHOCK_SD, N)), 1e-6, RHO_MAX)
        q = qline(rd)
        print(f"    {v:.3f}  median {q[9]:.3f}  90% [{q[0]:.3f},{q[18]:.3f}]  "
              f"width {q[18] - q[0]:.3f}"
              f"{'   <- applied' if abs(v - CONF_KNOWN_SD) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(v - 0.074) < 1e-9 else ''}")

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
