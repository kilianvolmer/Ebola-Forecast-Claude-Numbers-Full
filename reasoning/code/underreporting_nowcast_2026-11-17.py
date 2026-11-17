#!/usr/bin/env python3
"""
PRESENT-STATE UNDERREPORTING (ascertainment) NOWCAST -- DR Congo, 2026 Bundibugyo EVD.
forecast_date 2026-11-17   |   anchor_date 2026-11-14   |   country: DRC only.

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
`underreporting_evidence_2026-11-17.py`.  Nothing about this outbreak's case or death
counts is hard-coded or taken from the web.  Every EXTERNAL number below is a benchmark,
a surveillance-performance indicator, a composition SHARE, or an external MODEL-BASED
ASCERTAINMENT ESTIMATE, each cited inline and, with URL and fetch date, in
reasoning/2026-11-17_underreporting-full.md.

Every judgement call is a NAMED CONSTANT in the PARAMETERS block, with its evidence and
the direction each piece of evidence pushed it.

THE HEADLINE OF THIS RUN.  Last week's single largest judgement move -- cutting D5 leg A
from 0.750 to 0.735 on ECDC's contact-follow-up indicator falling to 69.8% -- rested on
one reading that the write-up itself called "large, unexplained and unreplicated", and
uncertainty #5 said in terms: "If that step is a data artefact, leg A should not have
moved."  Four further readings have since been published (79.7, 85.5, 80.9, 83.1) and the
dip sits 5.7 sd below the mean of the other eight.  It was an outlier.  Leg A is therefore
re-raised -- by the SAME named formula, now driven by the mean of the four post-dip
readings rather than by one reading -- and the widened spread is KEPT, because what the
episode really established is that this indicator is noisy.
"""

import csv
import datetime as dt
import importlib.util
import os

import numpy as np

SEED = 20261117
N = 400_000
rng = np.random.default_rng(SEED)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
FORECAST_DATE = "2026-11-17"
COUNTRY = "DRC"
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")

# ========================================================================== PARAMETERS
# "PRIOR" = the value published by the 2026-11-10 run.

# --- p_obs: delay-adjusted CFR among ASCERTAINED cases ------------------------------
# CENTRE is computed from the repository, not set here (0.5003 this run, 0.4987 last).
# Only its logit spread is a judgement.
# PRIOR 0.185.  NARROWED to 0.180 -- a second consecutive cut, on the single strongest
# provenance position this series has had.
#   (-) narrowing: the mirror frontier has advanced ALL THE WAY TO THE ANCHOR, so the
#       frontier gap is ZERO days (one last run, two before, three before that) and the
#       "mirror-frontier control" that previous runs reported as a separate number is now
#       the applied estimate itself -- there is no post-frontier scrape row anywhere in
#       the series, and the standing insp_fallback entry (SitRep n.184) supplied an EMPTY
#       values dict.  The joint deaths+recoveries Poisson MLE agrees to FOUR decimals for
#       a FIFTH consecutive run (0.5003 vs 0.5003) at kappa_hat 0.5797.  The free-delay
#       back-calculation span NARROWED, 0.499-0.519 (0.020) against 0.493-0.518 (0.025).
#       The expanding window over the last seven readings spans 0.0016 (0.4987-0.5003).
#       ECDC independently publishes all four anchor-row values on the anchor date for a
#       second consecutive week (evidence s.11).
#   (+) widening: the centre drifted UP 0.0016 across the week rather than standing still;
#       the delay-pmf battery spans 0.4954-0.5142; and X1's independently computed
#       delay-corrected CONFIRMED-case CFR is 47.4% (90% CrI 44.1-50.9%), whose centre
#       sits 2.6 pp BELOW this estimator, slightly further below than last week's 2.4 pp.
#   The narrowing wins: a zero-day frontier gap removes the one provenance caveat this
#   parameter has carried since mid-September, and the back-calculation span narrowed.
P_OBS_LOGIT_SD = 0.180

# --- p_bench: BDBV CFR under COMPLETE ascertainment ---------------------------------
# PRIOR mean 0.370, sd 0.082.  BOTH HELD for a seventh run.
# A targeted search on 2026-11-17 again found no new BDBV CFR study, no serosurvey and no
# capture-recapture analysis for this outbreak.  The mean rests on B3g (de Padua &
# Akhmetzhanov, EID 2026;32(10)), the only ascertainment-ADJUSTED BDBV CFR: 0.314 (95% CrI
# 0.218-0.428) pre-intervention, 0.251 post, with ~15% of cases under-ascertained, which
# pools the two primary BDBV investigations at (39+34)/((116+62)/0.85) = 0.349 rather than
# their uncorrected 73/178 = 0.410; held up from there by B3c's in-ETC 0.50 at Isiro and
# B3f's +3.8 pp/day diagnostic-delay coefficient, and kept near the case-weighted pool
# rather than the outbreak-level meta-analytic pools (B3d 0.328, B3e 0.34, B3f 0.248).
# X1's structural CFR per INFECTION reads 52.2% (90% CrI 41.1-63.4%, 30% 0.50-0.55) at
# this vintage, against 51.6% (40.0-62.7) last -- i.e. it STILL implies essentially no CFR
# excess at all.  It is still not adopted, because X1's own limitations page (re-read
# 2026-11-17) says nearly all quantities including "the case-fatality ratio ... rest on
# weakly-informed priors, often from other outbreaks, and their posteriors largely track
# those priors", and that "every estimate is a model-based extrapolation under strong
# assumptions, not a measurement".  Carried as uncertainty #1.
P_BENCH_MEAN, P_BENCH_SD = 0.370, 0.082

# --- rho_d leg 1: confirmed / KNOWN deaths (Gibbons "underreporting") ---------------
# PRIOR 0.844 (sd 0.077).  CENTRE HELD at 0.844 (it is re-derived, not asserted); sd
# WIDENED to 0.078.
#
# Structure (unchanged): deaths inside a treatment centre are confirmed by construction,
# so with s = the share of CONFIRMED deaths occurring OUTSIDE a treatment centre, a = the
# treatment-centre share of KNOWN deaths and q = P(a known out-of-centre death is EVER
# confirmed),
#     (1-a)q / (a + (1-a)q) = s   =>   a = q(1-s) / (s + q(1-s)),
#     confirmed/known = a + (1-a)q.
#
# `s` is a CONFIRMED-DEATH-WEIGHTED CUMULATIVE average over five segments whose weights
# come from the repository (evidence section 9) and whose shares are three external
# measurements plus two named interpolation judgements.  NO NEW WHO DON appeared for a
# THIRD consecutive week, so no new measurement arrived; the only change is that the
# unmeasured tail grew from 636 to 881 confirmed deaths as the ledger advanced.
S_SHARE_S1 = 0.59          # MMWR S1 indicator, as of 2026-08-21 (measured)
S_SHARE_DON619 = 264 / 372  # = 0.70968  (measured; denominator cross-walked to the ledger)
S_SHARE_DON622 = 307 / 482  # = 0.63693  (measured; denominator cross-walked to the ledger)
# S1's wording ("59% of confirmed Ebola deaths ARE OCCURRING outside an ETU") reads as a
# CURRENT-PERIOD indicator, not a cumulative one, so extrapolating it back across the
# first 2606 confirmed deaths probably UNDERSTATES the early share: that phase carried
# S2's "critical four-week detection gap", S2's "large number of community deaths …
# potentially associated with unsafe burial practices", S4's ~40 tests/day capacity and
# S1's own 49% SDB-team coverage.  A named uplift corrects the direction without
# pretending to a measurement.
S_EARLY_UPLIFT = 0.03      # applied to the pre-2026-08-22 segment only
# The 2026-08-22 .. 2026-09-24 segment has NO measurement; it is interpolated as the
# midpoint of the segment before it and DON619 after it.
S_GAP_RULE = "midpoint"
# The 2026-10-21 .. anchor tail has no measurement; it carries DON622, the nearest.
S_TAIL_SHARE = S_SHARE_DON622
# q = 0.77: S1's measured 72% of validated alerts laboratory-tested, shaded UP by 0.05
# because the target here is EVER confirmed (an alert untested on the day may be tested
# later, and fatal alerts attract post-mortem swabbing), and shaded DOWN from anything
# higher by S1's 49% SDB-team coverage and B13's 1.73x insecurity odds of an unsuccessful
# burial.  HELD: nothing published since re-measures alert testing or burial-team
# coverage, and S1's indicators are now TWELVE weeks old (as of 2026-08-21).
Q_OUT_ETU_CONF = 0.77
# Blend weight on the mechanistic build against the mature-response analogue 0.878
# (B4's >=0.931 strict bound on the confirmed share of known DRC 2018-20 deaths, B13's
# 93.6% oral-swab completion for community deaths).  HELD at 0.75/0.25.
CONF_KNOWN_BLEND_W, CONF_KNOWN_ANALOGUE = 0.75, 0.878
# Published centre = the blend, shaded down by the same 0.005 the previous runs applied so
# that the published value sits on the mechanistic side of the blend.  HELD.
CONF_KNOWN_SHADE = 0.005
# PRIOR sd 0.077.  WIDENED to 0.078 -- a SMALL net widening of two opposing moves:
#   (+) the share of cumulative confirmed deaths sitting in UNMEASURED segments rose
#       again, 35.0% -> 37.9% (2108 of 5568: the 1227-death interpolated gap plus a tail
#       that grew 636 -> 881), because a THIRD week passed with no WHO DON while the
#       ledger added 245 deaths.  DON622 is now 25 days stale at the anchor and q is
#       unmeasured for twelve weeks.  This is the signal that mechanically widens every
#       week the DON series stays silent.
#   (-) the disclosed 314-death harmonisation episode that widened this leg last week has
#       NOT recurred: the metadata records no new death-column conflict at all since
#       2026-11-06, the mirror has since carried eight consecutive clean days through the
#       anchor, and the death path 5026 -> 5058 -> 5103 reads monotone.  The administrative
#       -volatility component of last week's widening is therefore partly released.
#   Net +0.001.  The centre is NOT moved: it is re-derived from this anchor's own weights
#   and lands on 0.844 again.
CONF_KNOWN_SD = 0.078

# --- rho_d leg 2: KNOWN / TRUE deaths (Gibbons "under-ascertainment") ---------------
# PRIOR 0.838 (sd 0.084).  MEAN RAISED to 0.840; sd HELD at 0.084.
# Deaths that never generate any alert at all.  Last week was the first ONE-SIDED week in
# four and the mean was cut 0.842 -> 0.838 on four signals.  Two of those four have since
# reversed, so HALF the move is given back:
#   1. REVERSED.  ECDC's contact-follow-up indicator, which fell to 69.8% on 2026-11-09,
#      has retraced to 79.7 / 85.5 / 80.9 / 83.1% over four further readings (mean 82.3%).
#      The dip sits 5.68 sd below the mean of the other eight readings.
#   2. REVERSED (slightly).  X1's `death_ascertainment` eased UP again, 30% 0.874-0.914 ->
#      0.879-0.916 (midpoint 0.894 -> 0.8975).  It still sits ABOVE 0.840, so this build
#      remains the conservative one, and it is still NOT used as an input.
#   3. CONTINUES DOWN.  X1's `death_confirmation` slipped for a THIRD consecutive vintage,
#      30% 0.377-0.475 -> 0.356-0.443.
#   4. CONTINUES, MORE SLOWLY.  Diffusion into less-surveilled ground: ECDC 2026-11-16 puts
#      Ituri at 7 858 of 11 376 cumulative cases = 69.1%, down from 69.7%, and Nord-Kivu at
#      2 860 (+6.0% on the week against a national +4.2%); 68 of 178 health zones, eight
#      provinces.  Last week Nord-Kivu grew +12.8% against a +6.3% national rate, so the
#      divergence has roughly halved.
#   Held up structurally, as before, by X3's "Deaths are considered a more reliable
#   indicator of epidemic growth, given higher relative ascertainment of fatal outcomes",
#   and by the fact that ~64-71% of CONFIRMED deaths are community deaths, which proves
#   community deaths reach and pass through the system at scale rather than vanishing.
#   The move is +0.002, i.e. half of last week's -0.004: two of four signals reversed.  It
#   is NOT restored to 0.842, because the two that point down (death_confirmation, and
#   continuing geographic diffusion) are the two that bear most directly on whether a death
#   is ever recognised at all.  There is still NO direct measurement of this quantity, so
#   the sd stays the widest in the build.
KNOWN_TRUE_MEAN, KNOWN_TRUE_SD = 0.840, 0.084

# --- structural shock on rho_d -------------------------------------------------------
# PRIOR 0.100.  NARROWED to 0.097 -- the largest single cut this parameter has taken, on
# the strongest provenance week in the series by every available test:
#     * the mirror advanced 2026-11-06 -> 2026-11-14, i.e. TO THE ANCHOR ITSELF.  The
#       frontier gap is ZERO days and the anchor row is MIRROR-CARRIED for the first time
#       since 2026-09-15.  There is no scrape row anywhere at or beyond the frontier, and
#       the standing insp_fallback entry (2026-11-14, SitRep n.184) supplied an EMPTY
#       values dict, so no scrape value enters this run's series at all;
#     * the 2026-11-10 run's anchor row (2026-11-07) is now mirror-carried with IDENTICAL
#       values in all four columns (C 10920 / D 5323 / R 2940 / I 1010) -- a FIFTH
#       consecutive clean retrospective validation -- and every other previous anchor
#       (2026-10-31: 10467 / 5103) is unchanged too;
#     * ECDC's update of 2026-11-16 independently states 11 376 / 5 568 / 1 681 / 3 083
#       "data up until 14 November" -- all FOUR anchor-row values, on the anchor date, for
#       a SECOND consecutive week and this time against a MIRROR-carried row;
#     * WHO AFRO sitrep 25 says "close to 390 confirmed cases were added" between its
#       2026-11-01 and 2026-11-07 data dates; the repository's own increment is 388;
#     * X1's stated confirmed denominator at its 2026-11-09 cut-off, 11 042, is exactly
#       the repository's 2026-11-09 row;
#     * NO new mirror-vs-scrape conflict of any kind has been recorded since 2026-11-06,
#       so the 314-death harmonisation episode has not repeated.
#   WIDENING: ECDC still repeats that DRC case and death data are "under continuous review
#     and harmonisation", and that is a standing property of this ledger rather than a
#     resolved event; no new WHO DON for a third week; 37.9% of `s` unmeasured.  Both of
#     those land on the confirmed/known BOUNDARY and are carried there (CONF_KNOWN_SD).
#   What is left for this shock is pure provenance, and provenance is now as good as this
#   pipeline can make it, so the cut is larger than the last two (0.002 each).
RHO_D_SHOCK_SD = 0.097

# --- D4: external analogue prior on the EVD CASE reporting rate ---------------------
# MEAN HELD at Beta(0.608, 0.133) for a TWELFTH run; weight HELD at 0.17.
# D4 is by construction an EXTERNAL analogue, quasi-independent of this outbreak's own
# data, and nothing external to this outbreak changed this week.  Anchors: Gignoux
# capture-recapture 0.26 (0.34 on the union of lists); CDC/Meltzer 0.40; B6's Sierra Leone
# districts 0.27-0.68 in Oct 2014 rising to >=0.83 by Mar 2015; Scarpino 0.83; B12's
# DRC-specific 0.68-0.96; B9's 6% unrecognised symptomatic EVD; B3g's species-matched 0.85
# (95% CrI 0.68-0.97) with a serosurvey cross-check at 0.79.  B6's "maturing response"
# premise, which is the main reason the mean sits as high as 0.608, is no WORSE met than
# last week now that the contact-follow-up scare has retraced -- but the isolation census
# has roughly doubled at the anchor, which is this outbreak's own evidence and belongs in
# D5, not here.  Mean and weight both held.
D4_MEAN, D4_SD = 0.608, 0.133

# --- D5: this outbreak's own surveillance funnel (two Gibbons legs) -----------------
# leg A = P(a true symptomatic BDBV case ever becomes a validated alert / reaches care).
# PRIOR Beta(0.735, 0.120).  RAISED to Beta(0.746, 0.120) -- an explicit, named correction
# of last week's move, computed by the SAME formula on a ROBUST level instead of one
# reading.
# ECDC publishes "% of identified case contacts under follow-up in the affected
# provinces" -- the SAME indicator, same source, now NINE consecutive readings:
#     2026-10-30 87.2   2026-11-03 84.0   2026-11-05 83.9   2026-11-06 82.7
#     2026-11-09 69.8   2026-11-11 79.7   2026-11-12 85.5   2026-11-13 80.9
#     2026-11-16 83.1
# The series is NO LONGER monotone non-increasing (last run's stated premise), and the
# 69.8% reading sits 5.68 sd below the mean of the other eight (83.4%, sd 2.4 pp).  It was
# an outlier.  Last run applied the ratio 0.698/0.872 = 0.8005; this run applies the mean
# of the FOUR readings published after the dip against the same baseline.
CONTACT_FU_PREV = 0.872    # ECDC 2026-10-30, the reading the ORIGINAL leg-A mean was set on
# The robust current level is computed by the evidence script as the mean of the four
# post-dip readings (0.797, 0.855, 0.809, 0.831) = 0.8230.  A MEAN of four readings is
# used, not the latest reading, precisely because the single-reading rule misfired last
# week; it is the methodological change this run makes.
CONTACT_FU_RULE = "mean of the four readings published after the 2026-11-09 outlier"
# X3 (IHR Emergency Committee, 2026-08-28): "only approximately 20% of BVD cases being
# identified through the follow up of listed contacts".  So contact follow-up is the
# detection route for about a fifth of cases; degrading it cannot degrade the other
# four-fifths.
F_CONTACT_ROUTE = 0.20
# Half of the loss is assumed to be recovered, because the target is EVER becoming a
# validated alert: a case missed while a contact can still present later through the
# ordinary alert route.  HELD at 0.50.  Its justification is now stronger, not weaker: the
# damping is what kept last week's error to -0.002 on rho_c instead of -0.017.
EVER_RECOVERY = 0.50
# multiplier = 1 - (1 - EVER_RECOVERY) * F_CONTACT_ROUTE * (1 - CONTACT_FU_NOW/CONTACT_FU_PREV)
D5_LEGA_PRIOR_MEAN = 0.75   # the pre-dip anchor value this formula scales
# sd HELD at the widened 0.120.  The episode did not establish that the funnel is
# degrading; it established that this indicator is NOISY -- eight readings in an 82.3-87.2
# band plus one at 69.8 -- so the spread earned by last week's widening is kept even though
# the mean is given back.
D5_LEGA_SD = 0.120
# leg B = P(ever confirmed | validated alert).  MEAN HELD at 0.78; sd WIDENED 0.076 ->
# 0.078.  Anchored on S1's measured 72% of validated alerts laboratory-tested, shaded up
# because the target is EVER reported, shaded down because a test performed is not a
# result entering the national confirmed column and only 83% of alerts are investigated
# within 24 h.  No source published since carries an alert indicator for DRC, so S1 is now
# TWELVE weeks old.  The one in-repo proxy -- the isolation census divided by the 7-day
# confirmation rate -- took a LARGE step: 15.61 d at last week's anchor, then 14.76, 10.31,
# 15.40, 25.73, 23.87, 16.86, 25.80 d at the anchor, on a census that ran 966, 651, 981,
# 1676, 1538, 1055, 1681 while confirmations stayed flat (64.7 -> 65.1/day).  Three
# readings of the last four are above 1500 against a fortnight-long level near 1000, so
# this is more replicated than last week's contact-follow-up dip was -- but its DIRECTION
# is genuinely ambiguous and NOT identifiable from the repository:
#     a bigger alert pool at constant throughput can mean MORE true cases are entering the
#     funnel (leg A better) or that alerts are piling up unresolved (leg B worse, and
#     mostly as DELAY, which is the separate late-reporting task's object).
# Because the two readings push opposite ways and neither is measurable here, BOTH means
# are held and only leg B's sd is widened, by the same +0.002 the census volatility would
# justify on either leg alone.  Recorded as uncertainty #9.
D5_LEGB_MEAN, D5_LEGB_SD = 0.78, 0.078

# --- D6: an external MODEL-BASED ascertainment estimate for THIS outbreak -----------
# X1: epiforecasts "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak",
# dev build.  RE-READ this run at a NEW (seventh) vintage: data cut-off 2026-11-09, pages
# updated 2026-11-16, FIVE days behind this anchor (three last run).
# Verified this vintage: infections to date, reported and unreported, "30% 19915-23745,
# 60% 18079-26500, 90% 15800-32172"; 11 042 laboratory-confirmed cases by the cut-off;
# "roughly 1.4-2.9x as many infections".
# ONLY THE RATIO IS USED.  No case or death count is taken from the web.  (That X1's
# 11 042 equals the repository's 2026-11-09 row exactly is recorded as corroboration, not
# input -- evidence section 11.)
# Multiplier M = infections / confirmed-by-cut-off, formed from X1's own two numbers:
#     median  = midpoint of the 30% interval = (19915+23745)/2 = 21830 ; /11042 = 1.9770
#     90% low = 15800/11042 = 1.4309 ;  90% high = 32172/11042 = 2.9136
# Lognormal fit to X1 alone: log-median 0.6816; log-sd from the two tails
# (0.6816-0.3583)/1.645 = 0.1965 and (1.0694-0.6816)/1.645 = 0.2358, i.e. ~0.2162
# (last vintage ~0.2256 -- X1's own interval NARROWED).
D6_MULT_MED = 21830.0 / 11042.0
# D6_MULT_LOGSD 0.274 -> 0.272, i.e. effectively HELD, as the net of two opposing moves.
# The seven vintages now read 2.242 (09-27 cut-off) -> 2.204 (10-10) -> 2.226 (10-10
# refreshed) -> 2.250 (10-20) -> 2.027 (10-25) -> 2.071 (11-04) -> 1.977 (11-09).  The
# seventh is -4.5% on the sixth, so what looked like a one-off 9.9% break followed by a
# partial retrace is now a THIRD downward reading and reads as a sustained DRIFT: the model
# has moved 12% below its own four-vintage plateau.  A drifting central estimate is worse
# than a noisy one for a quantity being read as stationary.
#     X1's own implied log-sd fell 0.2256 -> 0.2162, which would narrow this;
#     the extra (non-X1) component is RAISED 0.155 -> 0.165 to carry the now-established
#     vintage drift, the FIVE-day stationarity assumption (three last run) and X1's own
#     "not a measurement" caveat:  sqrt(0.2162^2 + 0.165^2) = 0.2720.
# At log-sd 0.272 the implied 90% multiplier range is 1.27-3.09x, which still reaches
# X3's "three- to four-fold" at its upper edge.  The EC statement is NOT given its own
# route: it would double-count X1.
D6_MULT_LOGSD = 0.272
# TARGET ALIGNMENT.  X1's ratio is (confirmed BY the cut-off) / (infections to date); this
# task's target is (EVER confirmed) / (true cases with ONSET by the anchor).  Two
# corrections, both raising the ratio:
#   (i)  cases already onset but not yet confirmed will still be confirmed -- the evidence
#        script puts the in-transit pool at 4.0% (7 d), 5.7% (10 d) or 8.0% (14 d) of the
#        confirmed total at the anchor confirmation rate of 65.1/day (4.1 / 5.9 / 8.3%
#        last run: essentially unchanged);
#   (ii) X1's "infections to date" includes people infected but not yet symptomatic, which
#        this task's onset-based denominator excludes: ~2.5-3.5% at a ~7-day incubation.
# Combined (1+0.040..0.080)/(1-0.025..0.035) = 1.067-1.119, midpoint 1.093; HELD at 1.09
# and truncated to [1.00, 1.20].
# NOTE this is the one place where the late-reporting task's object (the backfill pool)
# enters this one, and only to translate an external quantity.
D6_TRANSIT_ADJ_MEAN, D6_TRANSIT_ADJ_SD = 1.09, 0.05
D6_TRANSIT_ADJ_LO, D6_TRANSIT_ADJ_HI = 1.00, 1.20

# --- combination ---------------------------------------------------------------------
# Weights HELD at 0.27 D1 / 0.17 D1b / 0.17 D4 / 0.15 D5 / 0.24 D6.
#   D5 is HELD at 0.15 rather than cut back.  The 0.01 it gained last week was given for
#   "a route that has just been re-measured", and the re-measurement turned out to be an
#   outlier -- but the route now carries NINE readings of that indicator plus a robust
#   level, which is strictly more information than the four readings it had last week.
#   What the episode argues against is reading a single reading, not holding the weight.
#   D6 is HELD at 0.24.  Its vintage lag worsened (3 d -> 5 d) and its multiplier has now
#   drifted down three vintages running, but its interval narrowed and its denominator
#   again matches the ledger exactly.  Neither a rise nor a cut is earned; the drift is
#   carried in its log-sd instead.
#   D4, D1 and D1b are held.  D1b's first window CLIPS again this run (p_obs,w = 0.3387
#   for 2026-05-31..06-27, below p_bench 0.370), so uncertainty #14 stays open -- though
#   the clip is MILDER again (1.092 unclipped, against 1.223 last run and 1.343 before).
#   The remedy for a blunted ascertainment-drift correction is NOT to move weight to D1,
#   which applies no such correction at all, so the pair's total 0.44 is left alone and the
#   bias is carried as a stated uncertainty with its magnitude quantified in the print-out.
W_D1, W_D1B, W_D4, W_D5, W_D6 = 0.27, 0.17, 0.17, 0.15, 0.24

# --- structural shock on rho_c -------------------------------------------------------
# PRIOR 0.177.  HELD at 0.177, deliberately, in a week when the narrowing case is strong.
#   NARROWING: the provenance position is the best in the series (zero frontier gap, a
#     mirror-carried anchor, a fifth clean retrospective validation, a same-date four-column
#     ECDC match, AFRO sitrep 25 and X1's denominator both consistent); p_obs has plateaued
#     on a 0.0016 seven-reading range with a fifth four-decimal MLE agreement and a
#     NARROWER back-calculation span; and last week's contact-follow-up scare has resolved
#     benignly.
#   WIDENING: the isolation census roughly DOUBLED at the anchor (980 -> 1681, with a 2.58x
#     range inside one week) with confirmations flat, and neither its direction nor its
#     cause is identifiable from the repository; the 7-day incremental CFR jumped to 0.5373
#     from 0.4857, the opposite of last week's counter-signal; D6's multiplier has drifted
#     down for a third consecutive vintage; D1b's first window still clips; the epidemic
#     keeps diffusing; and S1's surveillance indicators are now TWELVE weeks old.
#   The honest reading is that the provenance of the COUNTS improved while the
#   interpretability of the SIGNALS got worse, and those offset.  There is also a
#   methodological reason not to narrow: this build has just been shown to over-read a
#   single dramatic reading, and the correct response to that is not a tighter interval.
RHO_C_SHOCK_SD = 0.177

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


def weighted_s(w):
    """Death-weighted CUMULATIVE out-of-treatment-centre share of CONFIRMED deaths.

    `w` is the dict of segment weights from the evidence script -- confirmed-death
    increments read off the repository.  The SHARES are the external measurements and the
    two named interpolation judgements declared in the PARAMETERS block.
    Returns (s, table) where table lists (label, weight, share) for the write-up.
    """
    s_pre = S_SHARE_S1 + S_EARLY_UPLIFT
    s_gap = 0.5 * (s_pre + S_SHARE_DON619)          # S_GAP_RULE == "midpoint"
    segs = [("start..2026-08-21 (S1 + early uplift)", w["pre_s1"], s_pre),
            ("2026-08-22..2026-09-24 (interpolated)", w["gap"], s_gap),
            ("2026-09-25..2026-10-06 (DON619)", w["don619"], S_SHARE_DON619),
            ("2026-10-07..2026-10-20 (DON622)", w["don622"], S_SHARE_DON622),
            ("2026-10-21..anchor (carries DON622)", w["tail"], S_TAIL_SHARE)]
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
        "ev", os.path.join(HERE, "underreporting_evidence_2026-11-17.py"))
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
    print(f"p_obs (delay-adjusted CFR among ascertained cases, M1/B1) = {p_obs_c:.4f}")
    print(f"anchor row is scrape-supplied: {E['anchor_is_scrape']} "
          f"({E['frontier_gap_days']} d past the frontier; mirror frontier "
          f"{E['mirror_frontier']})   post-frontier scrape rows: "
          f"{E['provisional'] or 'NONE'}")
    print(f"previous run's anchor row (2026-11-07) revised? "
          f"{E['prior_anchor_revised'] or 'no column changed'}   "
          f"(still scrape-supplied: {E['prior_anchor_still_scrape']})   "
          f"all previous anchors stable: {E['prior_anchors_stable']}")
    print(f"DON death-location denominators are exact confirmed-death increments: "
          f"{E['don_walk_exact']}   unmeasured share of s: "
          f"{100 * E['s_unmeasured_frac']:.1f}%   newest measured share is "
          f"{E['don622_staleness_days']} d stale")
    print(f"2026-10-30 harmonisation gap = {E['anomaly_1030']['harmonisation_gap']:.0f} "
          f"(= ECDC's stated 314: {E['anomaly_1030']['equals_ecdc_314']}); repeated this "
          f"week: {E['anomaly_1030']['repeated']}")
    print(f"external rows matching the repository exactly: ECDC {anchor_date} "
          f"{E['ecdc_agree']} (IS the anchor row: {E['ecdc_matches_anchor_row']}), "
          f"AFRO sitrep 25 increment {E['afro25_added_repo']:.0f} vs 'close to 390' "
          f"{E['afro25_agree']}, X1 denominator at {E['x1_cutoff']} "
          f"{E['x1_denominator_matches']}")
    print(f"ECDC contact follow-up, nine readings "
          f"{[f'{100 * v:.1f}%' for _, v in E['contact_fu']]}")
    print(f"   still monotone down: {E['contact_fu_monotone_down']} (FALSIFIED)   "
          f"dip z-score {E['dip_z']:+.2f}   robust level "
          f"{100 * E['contact_fu_now']:.1f}%   ratio {E['contact_fu_ratio']:.4f}")
    print("=" * 78)

    # ------------------------------------------------- rho_d leg 1 arithmetic, printed
    S_OUT_ETU, s_table = weighted_s(E["s_weights"])
    print("\nrho_d LEG 1 ARITHMETIC (confirmed / known deaths)")
    print("    death-weighted CUMULATIVE out-of-treatment-centre share of CONFIRMED "
          "deaths:")
    for lbl, w, sh in s_table:
        print(f"       {lbl:40s} deaths {w:7.0f}  x share {sh:.4f}  = {w * sh:9.1f}")
    print(f"       {'TOTAL':40s} deaths "
          f"{sum(x[1] for x in s_table):7.0f}  -> s = {S_OUT_ETU:.4f}"
          f"   [prior run s = 0.6402]")
    ck_mech, a_share = conf_known_from_s_q(S_OUT_ETU, Q_OUT_ETU_CONF)
    ck_blend = (CONF_KNOWN_BLEND_W * ck_mech
                + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE)
    CONF_KNOWN_MEAN = round(ck_blend - CONF_KNOWN_SHADE, 3)
    print(f"    q (P(known out-of-centre death EVER confirmed))       = "
          f"{Q_OUT_ETU_CONF:.3f}")
    print(f"    => a (treatment-centre share of KNOWN deaths)         = {a_share:.4f}")
    print(f"    => confirmed/known (mechanistic)                      = {ck_mech:.4f}")
    print(f"    blended {CONF_KNOWN_BLEND_W:.2f}/{1 - CONF_KNOWN_BLEND_W:.2f} with the "
          f"mature-response analogue {CONF_KNOWN_ANALOGUE:.3f} = {ck_blend:.4f}")
    print(f"    published centre (blend - {CONF_KNOWN_SHADE:.3f})      = "
          f"{CONF_KNOWN_MEAN:.3f}   [prior run 0.844]   sd {CONF_KNOWN_SD:.3f} "
          f"[prior 0.077]")

    # ------------------------------------------- D5 leg A arithmetic, printed in full
    CONTACT_FU_NOW = E["contact_fu_now"]          # robust level, from the evidence script
    fu_ratio = CONTACT_FU_NOW / CONTACT_FU_PREV
    lega_mult = 1.0 - (1.0 - EVER_RECOVERY) * F_CONTACT_ROUTE * (1.0 - fu_ratio)
    D5_LEGA_MEAN = round(D5_LEGA_PRIOR_MEAN * lega_mult, 3)
    print("\nD5 LEG A ARITHMETIC (P(a true symptomatic case EVER becomes a validated "
          "alert))")
    print(f"    rule: {CONTACT_FU_RULE}")
    print(f"    ECDC contact follow-up: {100 * CONTACT_FU_PREV:.1f}% (2026-10-30) -> "
          f"post-dip readings {[f'{100 * v:.1f}%' for v in E['contact_fu_post_dip']]} "
          f"-> level {100 * CONTACT_FU_NOW:.2f}%; ratio = {fu_ratio:.4f}  "
          f"[last run 0.698/0.872 = 0.8005]")
    print(f"    share of cases detected via the contact route (X3)      = "
          f"{F_CONTACT_ROUTE:.2f}")
    print(f"    share of the loss recovered because the target is EVER  = "
          f"{EVER_RECOVERY:.2f}")
    print(f"    => multiplier 1 - (1-{EVER_RECOVERY:.2f})*{F_CONTACT_ROUTE:.2f}*"
          f"(1-{fu_ratio:.4f}) = {lega_mult:.4f}")
    print(f"    => leg A mean {D5_LEGA_PRIOR_MEAN:.3f} x {lega_mult:.4f} = "
          f"{D5_LEGA_MEAN:.3f}   [prior run 0.735]   sd "
          f"{D5_LEGA_SD:.3f} [prior 0.120, HELD]")
    print(f"    undamped (EVER_RECOVERY = 0) this would be "
          f"{D5_LEGA_PRIOR_MEAN * (1 - F_CONTACT_ROUTE * (1 - fu_ratio)):.3f}; "
          f"taking the indicator at face value "
          f"(whole funnel scaled by the ratio) {D5_LEGA_PRIOR_MEAN * fu_ratio:.3f}; "
          f"on LAST WEEK's single reading it was 0.735")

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
    for w_i in range(len(W_wt)):
        r0 = min(1.0, P_BENCH_MEAN / W_pobs[w_i])
        inv0 += W_wt[w_i] / r0
        inv_nc += W_wt[w_i] / (P_BENCH_MEAN / W_pobs[w_i])
        print(f"    window {w_i + 1}: dC={W_wt[w_i]:6.0f}  p_obs,w={W_pobs[w_i]:.4f}  "
              f"rho_c,w/rho_d={r0:.4f}"
              f"{'  (CLIPPED at 1 from ' + f'{P_BENCH_MEAN / W_pobs[w_i]:.4f})' if r0 >= 1.0 else ''}")
    print(f"    harmonic recombination (clipped)   = {W_wt.sum() / inv0:.4f}")
    print(f"    harmonic recombination (unclipped) = {W_wt.sum() / inv_nc:.4f}  "
          f"(the clip LOWERS the route by "
          f"{100 * (1 - (W_wt.sum() / inv0) / (W_wt.sum() / inv_nc)):.1f}%)")
    print(f"    cumulative form (D1)               = {P_BENCH_MEAN / p_obs_c:.4f}")
    print(f"    => D1b is {100 * (1 - (W_wt.sum() / inv0) / (P_BENCH_MEAN / p_obs_c)):.1f}%"
          f" below D1.  The clipped window is the earliest one, where ascertainment was"
          f" almost certainly WORSE than rho_d, so D1b remains biased UP (uncertainty"
          f" #14).")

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
          f"{D4_MEAN * p_obs_c / P_BENCH_MEAN:.3f} (above), via D6 "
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
    print(f"    absolute 90% width: cases {qc[18] - qc[0]:.3f}   "
          f"deaths {qd[18] - qd[0]:.3f}")
    print(f"    external model's infection median at its {E['x1_cutoff']} cut-off: "
          f"{D6_MULT_MED * E['C_at_x1_cutoff']:,.0f}; this estimate's true-case median "
          f"rescaled to the same date: "
          f"{E['C_at_x1_cutoff'] / np.median(rho_c):,.0f}")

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
    for v in (0.248, 0.286, 0.314, 0.349, 0.370, 0.390, 0.410, 0.450, 0.490, 0.522):
        print(f"    {v:.3f}  {rerun(p_bench=np.full(N, v))[0]:.3f}"
              f"{'   <- applied mean' if abs(v - P_BENCH_MEAN) < 1e-9 else ''}"
              f"{'   <- X1 structural CFR/infection median' if abs(v - 0.522) < 1e-9 else ''}")
    print("  p_obs ->  rho_c")
    for v in (0.460, 0.475, 0.4895, 0.4954, 0.4987, 0.5003, 0.5098, 0.5142, 0.540):
        print(f"    {v:.4f}  {rerun(p_obs=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - p_obs_c) < 1e-4 else ''}"
              f"{'   <- last run' if abs(v - 0.4987) < 1e-9 else ''}")
    print("  D6 multiplier (infections / confirmed) ->  rho_c")
    for m in (1.4, 1.4309, 1.8, D6_MULT_MED, 2.0712, 2.25, 2.9136, 3.5, 4.0):
        print(f"    {m:.4f}x  "
              f"{rerun(d6=np.clip(D6_TRANSIT_ADJ_MEAN / m, 1e-6, 1.0 - 1e-9) * np.ones(N))[0]:.3f}"
              f"{'   <- applied median' if abs(m - D6_MULT_MED) < 1e-3 else ''}"
              f"{'   <- last run' if abs(m - 2.0712) < 1e-9 else ''}"
              f"{'   <- IHR EC 2026-08-28 three- to four-fold' if m in (3.5, 4.0) else ''}")
    print("  D4 mean ->  rho_c")
    for v in (0.50, 0.55, 0.608, 0.70, 0.79, 0.85):
        print(f"    {v:.3f}  {rerun(d4=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - D4_MEAN) < 1e-9 else ''}")
    print("  D5 leg A mean (the contact-follow-up lever) ->  rho_c")
    for v in (0.550, D5_LEGA_PRIOR_MEAN * fu_ratio, 0.650, 0.735, D5_LEGA_MEAN, 0.750,
              0.800):
        d5v = np.full(N, v) * beta_from_mean_sd(D5_LEGB_MEAN, D5_LEGB_SD, N)
        print(f"    {v:.3f}  {rerun(d5=d5v)[0]:.3f}"
              f"{'   <- applied' if abs(v - D5_LEGA_MEAN) < 1e-9 else ''}"
              f"{'   <- indicator at face value' if abs(v - D5_LEGA_PRIOR_MEAN * fu_ratio) < 1e-9 else ''}"
              f"{'   <- prior run (on the outlier reading)' if abs(v - 0.735) < 1e-9 else ''}"
              f"{'   <- pre-dip anchor' if abs(v - 0.750) < 1e-9 else ''}")
    print("  D6 weight ->  rho_c")
    for wd6 in (0.0, 0.12, 0.24, 0.35, 0.50):  # applied 0.24
        rest = 1.0 - wd6
        base = np.array([W_D1, W_D1B, W_D4, W_D5], float)
        base = base / base.sum() * rest
        print(f"    {wd6:.2f}  {rerun(w=(base[0], base[1], base[2], base[3], wd6))[0]:.3f}"
              f"{'   <- applied' if abs(wd6 - W_D6) < 1e-9 else ''}")
    print("  s (cumulative out-of-centre share of confirmed deaths) -> conf/known -> rho_d")
    for s_ in (0.59, 0.605, 0.6206, S_OUT_ETU, 0.65, 0.669, 0.70, 0.75):  # applied = S_OUT_ETU
        v, _ = conf_known_from_s_q(s_, Q_OUT_ETU_CONF)
        bl = round(CONF_KNOWN_BLEND_W * v + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE
                   - CONF_KNOWN_SHADE, 3)
        print(f"    s={s_:.4f} -> conf/known {bl:.3f} -> rho_d "
              f"{rerun(conf_known=np.full(N, bl))[1]:.3f}"
              f"{'   <- applied' if abs(s_ - S_OUT_ETU) < 1e-9 else ''}")
    print("  confirmed/known ->  rho_d")
    for v in (0.800, 0.820, 0.835, 0.844, 0.878, 0.930):
        print(f"    {v:.3f}  {rerun(conf_known=np.full(N, v))[1]:.3f}"
              f"{'   <- applied' if abs(v - CONF_KNOWN_MEAN) < 1e-9 else ''}")
    print("  known/true ->  rho_d")
    for v in (0.760, 0.800, 0.838, 0.840, 0.842, 0.880, 0.8975, 0.910):
        print(f"    {v:.3f}  {rerun(known_true=np.full(N, v))[1]:.3f}"
              f"{'   <- applied' if abs(v - KNOWN_TRUE_MEAN) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(v - 0.838) < 1e-9 else ''}"
              f"{'   <- X1 death_ascertainment 30% midpoint' if abs(v - 0.8975) < 1e-9 else ''}")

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
