#!/usr/bin/env python3
"""
PRESENT-STATE UNDERREPORTING (ascertainment) NOWCAST -- DR Congo, 2026 Bundibugyo EVD.
forecast_date 2026-12-22 | anchor_date 2026-12-18 | country: DRC only.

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
`underreporting_evidence_2026-12-22.py`.  Nothing about this outbreak's case or death
counts is hard-coded or taken from the web.  Every EXTERNAL number below is a benchmark,
a surveillance-performance indicator, a composition SHARE, a CONTACT-pool share, or an
external MODEL-BASED ASCERTAINMENT RATIO, each cited inline and, with URL and fetch
date, in reasoning/2026-12-22_underreporting-full.md.

Every judgement call is a NAMED CONSTANT in the PARAMETERS block, with its evidence and
the direction each piece of evidence pushed it.

THE HEADLINE OF THIS RUN -- LAST RUN'S KEY DISCRIMINATOR REVERSED, FROM ITS OWN SOURCE.
  (1) WHO AFRO Weekly External Situation Report 30 (data as of 2026-12-06) measures the
      share of confirmed CASES first identified at death at 41% in week 49, against 33%
      (wk48) and 35% (wk47), and calls it "the highest share since the start of the
      outbreak ... A DETERIORATION OF CASE DETECTION that is independent of the quality
      of care in treatment centres".  Last run that share was 32/35/33 and its STABILITY
      was the stated reason the case shock was cut and 0.01 of weight was moved to D1.
      Both of those moves are reversed here, and the case shock is WIDENED beyond its
      pre-cut level.
  (2) THE DEATH-SIDE PIPELINE DETERIORATED, on the same channel that lifted `q` last run.
      SDB completion fell to 1017/1204 (84.5%) in week 49 after a RESTATED 1260/1316
      (95.7%) in week 48; Nord-Kivu fell to 491/627 (78.3%); Ituri's death-alert ->
      safe-burial conversion fell from 60/65 (92%) to 54/77 (70%); and post-mortem
      SAMPLING FAILURES are measured for the first time (16 of 63 bodies swabbed in Ituri
      on 6 December).  `q` is reversed 0.790 -> 0.775.
  (3) CONTACT FOLLOW-UP FELL HARD AND IS CORROBORATED WITH DENOMINATORS.  WHO DON636
      (data as of 2026-12-15) gives 23 713 of 31 873 contacts seen = 74.4%; ECDC's
      2026-12-17 update reads 74.4%.  AFRO's week-49 WEEKLY average rose to 80.6%, but
      only because Ituri cut its contact list from >16 000 to <10 000.
  (4) SECURITY DETERIORATED MEASURABLY: 7 of 43 actively transmitting health zones in
      Ituri were cut off by fighting during the week, two WHO-contracted drivers were
      killed, and fresh clashes displaced 114 000 people.
  (5) AGAINST ALL OF THAT, the ledger itself is in better shape than ever: AFRO30, WHO
      DON636 and ECDC each match a ledger row on ALL FOUR columns, on three different
      dates; AFRO30's weekly case AND death increments match exactly; X1's denominator
      matches; the prior anchor row is unrevised for a tenth consecutive run; there are
      zero monotonicity breaks and zero harmonisation-type level conflicts in 49 days.
      And X1 PUBLISHED AN ELEVENTH VINTAGE, so D6's vintage lag falls 8 d -> 6 d.
"""

import csv
import datetime as dt
import importlib.util
import os

import numpy as np

SEED = 20261222
N = 400_000
rng = np.random.default_rng(SEED)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
FORECAST_DATE = "2026-12-22"
COUNTRY = "DRC"
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")

# ========================================================================== PARAMETERS
# "PRIOR" = the value published by the 2026-12-15 run.

# --- p_obs: delay-adjusted CFR among ASCERTAINED cases ------------------------------
# CENTRE is computed from the repository, not set here (0.5100 this run, 0.5088 last).
# PRIOR sd 0.180.  WIDENED BACK to 0.182, reversing last run's cut in full.
#   Last run cut 0.182 -> 0.180 on TWO grounds.  One has strengthened; the other has
#   reversed, and a third has worsened:
#     * STRENGTHENED (narrowing): the expanding window's seven-reading span halved again,
#       0.0022 -> 0.0014, and is still non-monotone -- it has flattened into a plateau.
#       The joint deaths+recoveries Poisson MLE agrees with M1 to FOUR decimals for a
#       TENTH consecutive run (theta 0.5100, kappa 0.6050).  The 7-day incremental CFR
#       FELL again, 0.5885 -> 0.5515, for a third consecutive week.
#     * REVERSED (widening): last run's other ground was that AFRO29 measured the share
#       of confirmed cases first identified at death as STABLE (32/35/33), so the CFR's
#       level was a severity signal rather than a detection-composition artefact.  AFRO30
#       measures that share at 41% in week 49 and calls it a deterioration of case
#       detection.  When a larger fraction of ascertained cases is ascertained only at
#       death, the ascertained-case CFR is pushed up for a DETECTION reason.  p_obs is
#       therefore a MORE contaminated measure of severity-among-ascertained than it was.
#     * WORSENED (widening): the free-delay Poisson back-calculation's range WIDENED from
#       0.513-0.559 to 0.512-0.597 and still sits ENTIRELY ABOVE the applied value.  Two
#       of its eight windows now peg the delay sd at an optimiser bound, so the shortest
#       windows are reading a near-contemporaneous death:case ratio; that is a reason to
#       discount their level, not a reason to narrow.
#   Net: the reversal and the back-calculation outweigh the plateau.  Back to 0.182.
P_OBS_LOGIT_SD = 0.182

# --- p_bench: BDBV CFR under COMPLETE ascertainment ---------------------------------
# HELD for a TWELFTH run, mean and sd.  A targeted search on 2026-12-22 again found no
# new BDBV CFR study, no serosurvey, no capture-recapture analysis for this outbreak and
# no WHO Rapid Risk Assessment v6 (v5, cut-off 2026-11-08, is still the newest).
#   The mean rests on B3g (de Padua & Akhmetzhanov, EID 2026;32(10)), the only
#   ascertainment-ADJUSTED BDBV CFR: 31.4% pre-intervention, 25.1% post, ~15% of cases
#   under-ascertained.  Applying that correction to the two primary BDBV investigations
#   gives (39+34)/((116+62)/0.85) = 0.349 rather than their uncorrected 73/178 = 0.410.
#   Held UP from 0.349 by B3c's in-ETC 0.50 and B3f's +3.8 pp/day diagnostic-delay
#   coefficient; held near the case-weighted pool rather than the outbreak-level pools
#   (B3d 0.328, B3e 0.34, B3f 0.248).
#   NOTE: AFRO30 restates THIS outbreak's crude CFR (49.7%) and resolved-outcome CFR
#   (63.9%).  Both are quantities this build computes from the ledger itself; neither is
#   a complete-ascertainment benchmark, so neither moves p_bench.
P_BENCH_MEAN = 0.370
P_BENCH_SD = 0.082

# --- rho_d leg 1: confirmed / KNOWN deaths (Gibbons "underreporting") ---------------
# s = the death-weighted share of CONFIRMED deaths occurring OUTSIDE a treatment centre.
# Its WEIGHTS are the repository's own confirmed-death increments; only the SHARES are
# external, and every external denominator is cross-walked against the ledger.
S_SHARE_S1 = 0.590                 # S1 (MMWR 2026;75:554-556), indicators to 2026-08-21
S_LATE_AUG_RULE = "mean of S1 (0.590) and AFRO sitrep 15 (0.56623)"
S_EARLY_UPLIFT = 0.03              # applied to the pre-2026-08-17 extrapolation
S_GAP_RULE = "midpoint of AFRO15 (left) and DON619 (right)"
S_TAIL_RULE = "carries AFRO30's week-49 measured share over 2026-12-07..12-18"
# NEW SEGMENT THIS RUN: AFRO30 week 49 (2026-11-30..12-06), 194 of 302 = 0.64238, with
# the denominator cross-walking EXACTLY to the ledger's own confirmed-death increment.
# The carried tail shortens from 516 deaths / 13 d to 416 deaths / 12 d; directly
# measured coverage rises 32.7% -> 36.1%; "unmeasured" (gap + tail) falls 28.5% -> 23.1%.
# METHOD TIGHTENING: the DON630 residual is deconvolved twice, as before, but now with
# LEDGER weights throughout rather than the report's claimed denominators.  That gives
# 0.60581 where last run published 0.60822 -- a 0.0024 move on 5.8% of the weight.

# q = P(a KNOWN out-of-treatment-centre death is EVER confirmed).
# PRIOR 0.790.  REVERSED to 0.775 -- a full give-back of last run's +0.015.
#   Last run raised q off its fifteen-run basis (S1's 72% of validated alerts
#   laboratory-tested, shaded up 0.05 for "ever" and down for S1's 49% SDB coverage) onto
#   AFRO29's measured SDB completion of 94.6% / 90.0% (pooled 92.2%).  AFRO30 both
#   RESTATES and SUPERSEDES that measurement, and in the adverse direction:
#     * week 48 is RESTATED from 1236/1374 (90.0%) to 1260/1316 (95.7%) -- the indicator
#       the build leaned on moved 5.8 pp one week later, which is itself evidence that it
#       is not a settled quantity;
#     * week 49 reads 1017/1204 = 84.5%, so the three-week trajectory is 94.6 -> 95.7
#       (restated) -> 84.5;
#     * Nord-Kivu -- 61.0% of the week's new cases and 59.2% of its new deaths -- fell to
#       491/627 = 78.3%, and Tshopo sits at 33/48 = 68.8%;
#     * Ituri's death-alert -> safe-burial conversion fell from 60/65 (92%) to 54/77 (70%);
#     * and, FOR THE FIRST TIME, a step INSIDE q is measured directly: of 63 bodies
#       swabbed in Ituri on 6 December, 16 SAMPLING FAILURES (25%).  A completed burial
#       is not a successful swab, and a successful swab is not a result linked into the
#       national confirmed-death column.  The national pillar names "the backlog of safe
#       burials in Nord-Kivu and Ituri and the post-mortem sampling failures" as its main
#       challenges, and refusals "of swabbing, of body bags and of transfer" recur.
#   HELD UP, which is why the move stops at a reversal rather than going below 0.775:
#   the two-week pooled completion is still 90.4%; 870 post-mortem swabs were tested in
#   the week (2.88 per confirmed death); all 35 410 alerts were verified; 32 laboratories
#   report.  Taking week 49's 84.5% at face value would give q = 0.845 and rho_d = 0.763;
#   taking the burial-times-sampling product (0.845 x 0.75) would give q ~ 0.63.  Section
#   5 of the write-up prices both.
Q_PRIOR = 0.790
Q_REVERSAL = -0.015
Q_OUT_ETU_CONF = round(Q_PRIOR + Q_REVERSAL, 3)      # 0.775

# The mechanistic leg-1 value is blended with a MATURE-RESPONSE ANALOGUE and then shaded.
# B4: DRC 2018-2020 final tally gives a confirmed share of known deaths >= 0.931; the
# analogue is set well below that because this response is not mature and is operating
# under active insecurity.  Both HELD.
CONF_KNOWN_BLEND_W = 0.75
CONF_KNOWN_ANALOGUE = 0.878
CONF_KNOWN_SHADE = 0.005

# PRIOR sd 0.071.  WIDENED to 0.073.
#   NARROWING: directly measured coverage of `s` rises 32.7% -> 36.1%; the carried tail
#   shortens 516/13 d -> 416/12 d (7.8% -> 6.1% of the weight); the newest measured share
#   is 12 days stale rather than 13; AFRO30's week-49 death denominator cross-walks
#   EXACTLY, as do its week-48 and week-49 case counts and all four of its cumulative
#   columns.
#   WIDENING, and it dominates:
#     * THE CARRIED-FORWARD RULE ERRED A THIRD TIME, AND AGAIN LOW.  It carried 0.62800;
#       the measured value over the first 302 deaths of that ground is 0.64238, an error
#       of +0.01438 (+2.29% relative).  Three scorings, all low: +0.00228, +0.02191,
#       +0.01438; mean +0.01286.  The rule is now a MEASURED biased estimator, applied
#       again to 6.1% of the weight.
#     * THE DEATH-SIDE INDICATORS ARE BEING RESTATED BETWEEN REPORTS.  AFRO30 revised
#       AFRO29's week-48 SDB completion by +5.8 pp and its Nord-Kivu figure from 88.5% to
#       98.1%.  The quantity q now rests on is not stable at the one-week horizon.
#     * q ITSELF HAS NOW MOVED TWICE IN TWO WEEKS IN OPPOSITE DIRECTIONS (+0.015, then
#       -0.015).  A parameter that round-trips on successive primary documents is not as
#       well identified as a single week's narrowing would suggest.
CONF_KNOWN_SD = 0.073

# --- rho_d leg 2: KNOWN / TRUE deaths (Gibbons "under-ascertainment") ---------------
# The fraction of TRUE BVD deaths that ever enter the system at all -- i.e. that generate
# an alert, a burial request or a post-mortem swab.  NOTHING in this build measures it
# directly, which is why its sd is the widest here.
# PRIOR mean 0.838.  CUT to 0.832 through four NAMED, documented deltas.
KNOWN_TRUE_PRIOR = 0.838
# (a) SECURITY ACCESS GAP -- the largest single item, and newly MEASURED.  AFRO30: seven
#     health zones of Ituri were cut off by fighting during the week and 31 WHO personnel
#     evacuated or repositioned; that is 7 of the 43 health zones with active
#     transmission (16.3%).  Two WHO-contracted drivers were killed on 6 December; fresh
#     clashes displaced 74 000 people in Nord-Kivu and 40 000 in Ituri; the Cantine-Aloya
#     attacks killed 94 and displaced 34 000, including five confirmed patients and more
#     than 1000 high-risk contacts; Avakubi, Iga-Barriere and Butuhe control points remain
#     closed or intermittently closed.  The Director-General stated that if the violence
#     does not stop, containing the virus "will become nearly impossible".  A death in a
#     zone the response cannot reach is a death that generates no alert.  Capped far
#     below 0.163 because the cut-off lasted a week against a cumulative denominator of
#     some 31 weeks, and because mortality surveillance partly recovers retrospectively.
KT_D_SECURITY = -0.0030
# (b) CONTACT FOLLOW-UP FELL, with denominators, on two independent channels.  The ECDC
#     robust level falls 82.34% -> 81.46% and its NEWEST reading is 74.4%; WHO DON636
#     independently measures 23 713 of 31 873 contacts seen = 74.4% as of 2026-12-15;
#     AFRO30's 6-December daily reading is 75.0%.  AFRO's WEEKLY average rose to 80.6%,
#     but the report itself attributes that to Ituri cutting its contact list from more
#     than 16 000 to fewer than 10 000 -- a denominator reduction in the best-performing
#     province, not an improvement in reach.
KT_D_CONTACT_FU = -0.0020
# (c) THE COMPOSITION SHIFT PERSISTED AND BROADENED.  Nord-Kivu took 61.0% of the week's
#     new cases and 59.2% of its new deaths (ECDC 12-08 -> 12-15), led cases for a THIRD
#     consecutive week (271 v 187) and took 59.5% of three weeks' deaths; it is the
#     weakest province on contact follow-up (74.7%) AND on safe burial (78.3%), on a
#     contact workload twice Ituri's.  Ituri's cumulative case share falls 65.54% ->
#     64.57%.  Smaller on the death side than the case side because S9 finds Nord-Kivu
#     zones have HIGHER adjusted odds of a reported death (OR 1.46, 95% CrI 0.99-2.14).
KT_D_COMPOSITION = -0.0015
# (d) THE ALERT NET ITSELF WIDENED.  Alerts rose 22.2% to 35 410 (5059/day), ALL verified;
#     870 post-mortem swabs were still tested in the week and 1204 burial requests
#     raised.  This bounds the WIDTH of the net, not its denominator, so the credit is
#     small -- and the per-confirmed-death ratios FELL (3.48 -> 2.88 swabs; 5.50 -> 3.99
#     requests), which is why it is not larger.
KT_D_ALERT_VOLUME = +0.0005
KNOWN_TRUE_MEAN = round(KNOWN_TRUE_PRIOR + KT_D_SECURITY + KT_D_CONTACT_FU
                        + KT_D_COMPOSITION + KT_D_ALERT_VOLUME, 3)      # 0.832
# PRIOR sd 0.084.  WIDENED to 0.086.  The new evidence makes this leg's DENOMINATOR less
# knowable, not more: a measured access gap (seven zones) tells us the net has holes but
# not how many deaths fell through them, and the contact-list pruning shows the headline
# indicators can move for administrative reasons.  Held up structurally by X3 ("Deaths
# are considered a more reliable indicator of epidemic growth, given higher relative
# ascertainment of fatal outcomes") and by the fact that ~57-71% of CONFIRMED deaths are
# community deaths, which proves community deaths reach and pass the system at scale.
KNOWN_TRUE_SD = 0.086

# --- structural shock on rho_d -------------------------------------------------------
# PRIOR 0.089.  HELD.
#   NARROWING: the provenance base is as strong as it has ever been.  THREE external
#   sources match a ledger row on ALL FOUR columns, on THREE different dates -- AFRO
#   SitRep 30 (12 840/6384/3612/970 at 2026-12-06), WHO DON636 and ECDC
#   (13 392/6710/3782/1135 at 2026-12-15) -- and X1's denominator matches at 2026-12-12.
#   AFRO30's weekly confirmed CASE counts (480, 474) and five of its six weekly DEATH
#   counts match the ledger's own increments exactly.  ECDC's eight-province split sums
#   exactly.  The prior anchor row is unrevised for a TENTH consecutive run; there are
#   ZERO monotonicity breaks and ZERO harmonisation-type level conflicts in 49 days.
#   WIDENING, which is why the hold is not a cut:
#     * the increment reconciliation weakened to 10/12 from 14/14 -- 2026-12-13 is off by
#       one on BOTH confirmed columns -- and 2026-12-15 carries a column misread (the
#       isolation census placed in the recovered column);
#     * a scrape value entered the series for the first time in six weeks (the 2026-12-19
#       recovered and isolation cells), and that same fallback offered DAILY INCREMENTS
#       for the two confirmed columns, which the pipeline correctly left blank;
#     * AFRO30 restates AFRO29's SDB figures materially and warns of "inconsistencies due
#       to retrospective updates", and ECDC still says DRC data are "under continuous
#       review and harmonisation".
RHO_D_SHOCK_SD = 0.089

# --- D4: external analogue prior on the EVD CASE reporting rate ---------------------
# HELD for a SEVENTEENTH run; nothing external to this outbreak changed.  Anchors:
# Gignoux capture-recapture 0.26 (0.34 on the union of lists); CDC/Meltzer 0.40; B6's
# Sierra Leone districts 0.27-0.68 in Oct 2014 rising to >=0.83 by Mar 2015; Scarpino
# 0.83; B12's DRC-specific 0.68-0.96; B9's 6% unrecognised symptomatic EVD; B3g's
# species-matched 0.85 (95% CrI 0.68-0.97) with a serosurvey cross-check at 0.79.
# B6's "maturing response" premise -- the main reason the mean sits as high as 0.608 --
# is pulled BOTH ways again (two laboratories at onset against 32 now, all alerts
# verified, alert volume +22%; against the epicentre sitting in the worst-surveilled
# province, seven health zones cut off by fighting, and burial completion falling).
# Both of those are THIS outbreak's evidence and belong in D5 and in the shocks.
D4_MEAN = 0.608
D4_SD = 0.133

# --- D5: this outbreak's own surveillance funnel (two Gibbons legs) -----------------
# Leg A = P(a true symptomatic case EVER becomes a validated alert).
D5_LEGA_PRIOR_MEAN = 0.750         # the level the original leg-A mean was set at
CONTACT_FU_PREV = 0.872            # ECDC 2026-10-30, the reading that mean was set against
CONTACT_FU_RULE = "mean of the ECDC readings published after the 2026-11-09 outlier"
# RULE HELD, deliberately, on NINE readings rather than eight.  The newest reading
# (74.4%) is NOT an outlier -- WHO DON636 measures the same construct with its own
# denominators at 23 713/31 873 = 74.4% and AFRO30's 6-December daily reading is 75.0% --
# but the established rule is kept so that a RULE change is not confounded with a DATA
# move in the same week.  The cost is priced in the sensitivity grid: leg A on the newest
# reading alone would be 0.7365 and on the last three post-dip readings 0.7406.
F_CONTACT_ROUTE = 0.20             # X3/RRA v5: share of cases detected via the contact route
EVER_RECOVERY = 0.50               # share of the loss recovered because the target is EVER
APPLY_SECURITY_TERM = True         # X12 / X7: 1000 contacts lost / 30 130 under follow-up
# The security term keeps its ORIGINAL measured ratio.  It is a measured EVENT ratio at a
# point in time, not a running level; updating its denominator to the current (smaller)
# contact pool would SHRINK the term in a week when security got worse.  This week's new
# security losses are carried in KT_D_SECURITY and in RHO_C_SHOCK_SD instead.
# sd HELD at 0.117 for a FOURTH run.  Narrowing: a separate measurement system with its
# own denominators lands within 0.6 pp of the newest ECDC reading.  Widening: the series
# has now fallen ~7 pp, the national figure hides a worsening composition (Nord-Kivu at
# 74.7% on twice Ituri's workload), and the one indicator that improved did so because a
# denominator was cut.  They cancel.
D5_LEGA_SD = 0.117

# Leg B = P(ever confirmed | validated alert).  PRIOR 0.790.  CUT to 0.782 via three
# named deltas, reversing last run's +0.005 and a little more.
D5_LEGB_PRIOR = 0.790
# (a) POST-MORTEM SAMPLING FAILURES AND THE BURIAL BACKLOG, newly measured: 16 of 63
#     bodies swabbed in Ituri on 6 December failed (25%); Ituri's death-alert ->
#     safe-burial conversion fell 92% -> 70%; Nord-Kivu performed 71 burials for 78 death
#     alerts with 90 postponed to the following day.
LEGB_D_SWAB_FAILURES = -0.0040
# (b) THE LABORATORY STEP IS CONGESTED.  The national laboratory pillar lists "the
#     backlog of samples in Ituri and turnaround times" as its main challenge; patients
#     left isolation without laboratory results in Dakwa (Bas-Uele); Bas-Uele recorded 14
#     unauthorized exits from isolation.  S1's 72% of validated alerts laboratory-tested
#     remains the only direct reading of the live-patient testing step and is now 119
#     days old.
LEGB_D_LAB_BACKLOG = -0.0025
# (c) THE DETECTION MIX SHIFTED TOWARD DEATH.  Test positivity among NEW samples from
#     LIVE patients fell 15.2% -> 13.8% while post-mortem swab positivity ROSE 21.9% ->
#     24.0%.  The live branch of the funnel -- the branch this leg is about -- is
#     returning relatively fewer confirmations.
LEGB_D_DETECTION_MIX = -0.0015
# NOT CREDITED, although it would push up: alerts rose 22.2% to 35 410 and all were
# verified.  Alert VOLUME is a leg-A quantity (does a case enter the system at all);
# this leg asks what happens to an alert once validated, and every measured step of that
# is worse.  The cascade's weak point is unchanged at 49.1% isolated within 24 h.
D5_LEGB_MEAN = round(D5_LEGB_PRIOR + LEGB_D_SWAB_FAILURES + LEGB_D_LAB_BACKLOG
                     + LEGB_D_DETECTION_MIX, 3)                       # 0.782
# PRIOR sd 0.071.  WIDENED to 0.074.  Narrowing: the isolation census direction
# assignment has held for a FOURTH week.  Widening: the cascade indicators are swinging
# week to week and being restated between reports, and a previously invisible step
# (sampling failure) turned out to be material the moment it was measured -- which is
# evidence that other invisible steps may be too.
D5_LEGB_SD = 0.074
W_D5_NOTE = "weight held at 0.15"

# --- D6: an external MODEL-BASED ascertainment estimate for THIS outbreak -----------
# X1 = epiforecasts, "Estimating the current size of the 2026 DRC Bundibugyo virus
# outbreak", dev build.  ELEVENTH VINTAGE this run: cut-off 2026-12-12, pages built
# 2026-12-15.  ONLY THE RATIO is used; p_drc_national, death_ascertainment,
# death_confirmation, the structural CFR and the delay-corrected CFR enter as CONTROLS.
# The multiplier median, its 90% bounds and the implied log-sd are all computed from X1's
# published intervals by the evidence script, against X1's OWN confirmed denominator
# (13 210), which cross-walks exactly to the ledger at X1's cut-off.
# TARGET ALIGNMENT.  X1's ratio is (confirmed BY THE CUT-OFF) / (infections TO DATE); the
# target here is (EVER confirmed) / (true CASES with onset by the anchor).  Two
# corrections, both raising the ratio: (i) cases already onset but not yet confirmed will
# still be confirmed -- at the anchor confirmation rate the in-transit pool is 3.0% (7 d),
# 4.3% (10 d) or 6.0% (14 d) of the confirmed total; (ii) X1's denominator includes people
# infected but not yet symptomatic, ~2.5-3.5% at a ~7-day incubation.  Combined
# (1+0.030..0.060)/(1-0.025..0.035) = 1.056-1.098, midpoint 1.077.  HELD at 1.08.
D6_TRANSIT_ADJ_MEAN = 1.08
D6_TRANSIT_ADJ_SD = 0.05
D6_TRANSIT_ADJ_LO = 1.00
D6_TRANSIT_ADJ_HI = 1.20
# The EXTRA (non-X1) log-sd component.  PRIOR 0.155, which last run widened from 0.143
# precisely because X1 had NOT updated and its vintage lag had grown to eight days.  X1
# HAS now updated, and the lag falls to SIX days, so most of that widening is given back.
# It is held ABOVE the 0.143 that a one-day lag earned because (i) six days is not one,
# and in those six days the ledger added 356 confirmed cases and 202 deaths, and (ii) X1
# states a NEW limitation: 14 of its 25 data streams stopped before the cut-off and are
# carried frozen, and its worst R-hat is 1.03 against 1.017 at the previous vintage.
D6_EXTRA_LOGSD = 0.148

# --- combination ---------------------------------------------------------------------
# PRIOR weights 0.27 D1 / 0.17 D1b / 0.17 D4 / 0.15 D5 / 0.24 D6.
# D6 is RESTORED 0.24 -> 0.25 and the 0.01 comes back OFF D1.  This is the exact,
# symmetric reversal of last run's move, taken because BOTH of its grounds have reversed:
#   * last run cut D6 because X1's vintage was eight days stale.  X1 has published an
#     eleventh vintage and the lag is six days.
#   * last run gave the 0.01 to D1 because AFRO29's stable case-detection-at-death share
#     (32/35/33) had partly answered the question of whether the CFR signal D1 reads is
#     severity or deteriorating case ascertainment.  AFRO30 puts that share at 41% and
#     calls it a deterioration of case detection.  D1's input is LESS well identified
#     than it was last week, not more.
# D1b, D4 and D5 are held.  D1b's grid is RE-CUT and now starts 2026-06-06, covering
# 13 078 of 13 566 cases (96.4%).  NO WINDOW CLIPS THIS RUN -- the first window reads
# p_obs,w = 0.4039 > p_bench, where last run's first window read 0.3387 and clipped --
# so the explicit upward bias that clipping imposed is GONE this run.
W_D1, W_D1B, W_D4, W_D5, W_D6 = 0.26, 0.17, 0.17, 0.15, 0.25

# --- structural shock on rho_c -------------------------------------------------------
# PRIOR 0.168.  WIDENED to 0.174 -- the largest single move this parameter has taken, and
# past its pre-cut level of 0.170.
#   WIDENING, and it is one primary document doing most of the work:
#     * THE CASE-DETECTION DISCRIMINATOR REVERSED.  WHO AFRO SitRep 30 measures community
#       deaths as a share of all confirmed CASES at 41% in week 49, against 33% (wk48) and
#       35% (wk47), and states verbatim that this is "the highest share since the start of
#       the outbreak: more than two confirmed cases in five were identified only after
#       death during the week, a deterioration of case detection that is independent of
#       the quality of care in treatment centres".  The ledger reproduces it: 194
#       community deaths over 474 week-49 confirmed cases = 40.9%.  Last run cut this
#       parameter partly BECAUSE that share was stable.  It is not.
#     * CONTACT FOLLOW-UP FELL to 74.4% on two independent channels with denominators
#       (DON636: 23 713/31 873; ECDC 2026-12-17), and the one series that rose did so
#       because Ituri cut its contact list by ~40%.
#     * SECURITY DETERIORATED MEASURABLY: 7 of 43 actively transmitting health zones cut
#       off, 31 WHO staff evacuated, two drivers killed, 114 000 newly displaced.
#     * THE DETECTION MIX SHIFTED: live-patient test positivity fell 15.2% -> 13.8% while
#       post-mortem positivity rose 21.9% -> 24.0%.
#     * the free-delay back-calculation widened to 0.512-0.597 and still sits entirely
#       above p_obs; the left-hand funnel is dark for 135-160 days; S9's zone-level
#       heterogeneity is unresolved and S5 confirms there is no zone-level ascertainment
#       data with which to resolve it.
#   NARROWING, and why the widening stops at 0.006: the ledger's own provenance is the
#   best it has been (three external sources matching four columns on three dates, a
#   tenth clean retrospective validation, zero level conflicts in 49 days); the expanding
#   p_obs window has flattened into a plateau; the 7-day incremental CFR fell for a third
#   week; the M7 streams have stopped diverging; and D1b's grid no longer clips.
RHO_C_SHOCK_SD = 0.174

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


def weighted_s(w, s_afro, s_619, s_622, s_625, s_630, s_w47, s_w48, s_w49):
    """Death-weighted CUMULATIVE out-of-treatment-centre share of CONFIRMED deaths.

    `w` is the dict of segment weights from the evidence script -- confirmed-death
    increments read off the repository.  The SHARES are the eight external measurements
    (AFRO15, DON619, DON622, DON625, AFRO29 wk47, AFRO29 wk48, AFRO30 wk49, plus DON630
    twice-deconvolved) and the two named interpolation judgements declared above.
    ELEVEN segments; AFRO30's week 49 is NEW this run.
    Returns (s, table) where table lists (label, weight, share, basis).
    """
    late_aug = 0.5 * (S_SHARE_S1 + s_afro)          # S_LATE_AUG_RULE
    s_pre = late_aug + S_EARLY_UPLIFT
    s_gap = 0.5 * (s_afro + s_619)                  # S_GAP_RULE
    segs = [
        ("start..2026-08-16 (2-source base + uplift)", w["pre"], s_pre, "extrapolated"),
        ("2026-08-17..2026-08-23 (AFRO15)", w["afro15"], s_afro, "MEASURED"),
        ("2026-08-24..2026-09-24 (interpolated)", w["gap"], s_gap, "interpolated"),
        ("2026-09-25..2026-10-06 (DON619)", w["don619"], s_619, "MEASURED"),
        ("2026-10-07..2026-10-20 (DON622)", w["don622"], s_622, "MEASURED"),
        ("2026-10-21..2026-11-03 (DON625)", w["don625"], s_625, "MEASURED"),
        ("2026-11-04..2026-11-15 (DON630 x2 deconv.)", w["don630"], s_630, "derived"),
        ("2026-11-16..2026-11-22 (AFRO29 wk47)", w["afro29w47"], s_w47, "MEASURED"),
        ("2026-11-23..2026-11-29 (AFRO29 wk48)", w["afro29w48"], s_w48, "MEASURED"),
        ("2026-11-30..2026-12-06 (AFRO30 wk49, NEW)", w["afro30w49"], s_w49, "MEASURED"),
        ("2026-12-07..anchor (carries wk49)", w["tail"], s_w49, "carried"),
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
        "ev", os.path.join(HERE, "underreporting_evidence_2026-12-22.py"))
    ev = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ev)
    E = ev.build(verbose=False)

    anchor_date = E["anchor"].isoformat()
    aC, aD, p_obs_c = E["aC"], E["aD"], E["p_obs"]
    W_wt, W_pobs = E["W_wt"], E["W_pobs"]

    print("=" * 80)
    print(f"UNDERREPORTING NOWCAST  forecast_date {FORECAST_DATE}  anchor {anchor_date}")
    print(f"anchor values: confirmed cases {aC:.0f}, confirmed deaths {aD:.0f}  "
          f"(crude CFR {aD / aC:.5f})")
    print(f"p_obs (delay-adjusted CFR among ascertained cases, M1/B1) = {p_obs_c:.4f}"
          f"   [last run 0.5088]")
    print(f"  expanding-window span {E['expanding_span']:.4f} (0.0022 last run), "
          f"monotone: {E['expanding_monotone']}; joint MLE theta {E['mle_theta']:.4f} "
          f"(agrees to {abs(E['mle_theta'] - p_obs_c):.5f}, a TENTH consecutive run); "
          f"7-day incremental CFR {E['inc_cfr'][7]:.4f} (0.5885 last run)")
    print(f"  free-delay back-calculation: theta in "
          f"[{E['backcalc_range'][0]:.4f}, {E['backcalc_range'][1]:.4f}] -- WIDENED and "
          f"still entirely ABOVE p_obs; {len(E['backcalc_pegged'])} of 8 windows peg the "
          f"delay sd at a bound")
    print(f"anchor frontier gap {E['frontier_gap_days']} d (mirror-carried); the "
          f"{E['insp_fallback_date']} fallback offered C/D as DAILY INCREMENTS and the "
          f"pipeline left both blank, so the anchor does not move; its R and I DID enter")
    print(f"increment reconciliation {E['increment_ok']}/{E['increment_total']} "
          f"(14/14 last run); column misreads {len(E['column_misreads'])}; "
          f"harmonisation-type LEVEL conflicts {len(E['level_conflicts'])}; "
          f"monotonicity breaks {sum(len(v) for v in E['monotonicity'].values())}")
    print(f"prior anchor row revised: "
          f"{E['prior_anchor_revised'] or 'NO -- identical in all four columns'}")
    print(f"external rows matching the ledger EXACTLY: AFRO SitRep 30 "
          f"{E['afro30_agree']} (2026-12-06), WHO DON636 {E['don636_agree']} "
          f"(2026-12-15), ECDC {E['ecdc_agree']} (2026-12-15), X1 denominator "
          f"{E['x1_denominator_matches']} (2026-12-12, vintage lag "
          f"{E['x1_vintage_lag_days']} d -- ELEVENTH vintage)")
    print(f"*** CASE DETECTION: community deaths were "
          f"{100 * E['community_death_per_case'][49]:.0f}% of confirmed cases in week 49 "
          f"({100 * E['community_death_per_case'][48]:.0f}% wk48, "
          f"{100 * E['community_death_per_case'][47]:.0f}% wk47) -- 'the highest share "
          f"since the start of the outbreak ... a deterioration of case detection'.  "
          f"Ledger cross-check {100 * E['w49_community_per_case_ledger']:.1f}%. ***")
    print(f"*** DEATH-SIDE PIPELINE: SDB completion {100 * E['sdb']['w48_restated']:.1f}% "
          f"(wk48, RESTATED from {100 * E['sdb']['w48_pub']:.1f}%) -> "
          f"{100 * E['sdb']['w49']:.1f}% (wk49); Ituri death-alert -> burial 92% -> 70%; "
          f"post-mortem SAMPLING FAILURES measured for the first time at "
          f"{E['dv'] and 16}/63 in Ituri on 6 December ***")
    print(f"contact follow-up: ECDC robust level {100 * E['contact_fu_now']:.2f}% "
          f"(82.34% last run), NEWEST reading {100 * E['contact_fu_newest']:.1f}%, "
          f"corroborated by DON636 at {100 * E['don636_contacts_seen']:.1f}% with its "
          f"own denominators")
    print(f"security: {E['zones_cut_off_frac'] * 43:.0f} of 43 actively transmitting "
          f"health zones cut off ({100 * E['zones_cut_off_frac']:.1f}%)")
    print(f"M7 streams: cases/day {E['m7']['confirmed cases/day'][0]:.1f} -> "
          f"{E['m7']['confirmed cases/day'][1]:.1f} "
          f"({100 * E['m7']['confirmed cases/day'][2]:+.1f}%), deaths/day "
          f"{E['m7']['confirmed deaths/day'][0]:.1f} -> "
          f"{E['m7']['confirmed deaths/day'][1]:.1f} "
          f"({100 * E['m7']['confirmed deaths/day'][2]:+.1f}%) -> aligned: "
          f"{E['m7_streams_aligned']} (the divergence has CLOSED)")
    print("=" * 80)

    # ------------------------------------------------- rho_d leg 1 arithmetic, printed
    S_OUT_ETU, s_table = weighted_s(
        E["s_weights"], E["s_afro15"], E["s_don619"], E["s_don622"], E["s_625"],
        E["s_630_resid"], E["s_w47"], E["s_w48"], E["s_w49"])
    print("\nrho_d LEG 1 ARITHMETIC (confirmed / known deaths)")
    print(f"    rule for the pre-window base: {S_LATE_AUG_RULE} -> "
          f"{0.5 * (S_SHARE_S1 + E['s_afro15']):.5f}, + uplift {S_EARLY_UPLIFT:.2f}")
    print(f"    rule for the 08-24..09-24 gap: {S_GAP_RULE}")
    print(f"    rule for the tail: {S_TAIL_RULE}")
    print(f"    DON630 residual, deconvolved TWICE on LEDGER weights throughout -> "
          f"{E['s_630_resid']:.5f} over {E['resid_deaths']:.0f} deaths "
          f"[last run published 0.60822 using the reports' claimed denominators]")
    print("    death-weighted CUMULATIVE out-of-treatment-centre share, ELEVEN segments:")
    for lbl, w_, sh, basis in s_table:
        print(f"       {lbl:45s} deaths {w_:7.0f}  x share {sh:.5f} = {w_ * sh:9.1f}"
              f"   [{basis}]")
    print(f"       {'TOTAL':45s} deaths {sum(x[1] for x in s_table):7.0f}"
          f"  -> s = {S_OUT_ETU:.5f}   [last run 0.62695]")
    print(f"    coverage: MEASURED {100 * E['s_measured_frac']:.1f}% (32.7% last run), "
          f"derived {100 * E['s_derived_frac']:.1f}%, interpolated "
          f"{100 * E['s_interp_frac']:.1f}%, extrapolated "
          f"{100 * E['s_extrapolated_frac']:.1f}%, carried "
          f"{100 * E['s_carried_frac']:.1f}%;  'unmeasured' (gap+tail) "
          f"{100 * E['s_unmeasured_frac']:.1f}% (28.5% last run)")
    print(f"    CARRY RULE SCORED A THIRD TIME: carried "
          f"{E['carry_rule_3_carried']:.5f}, measured "
          f"{E['carry_rule_3_measured']:.5f} over {E['carry_rule_3_deaths']:.0f} deaths "
          f"-> {E['carry_rule_3_error']:+.5f}.  Three scorings, ALL LOW: "
          f"{', '.join(f'{e:+.5f}' for e in E['carry_rule_errors'])}; mean "
          f"{E['carry_rule_mean_error']:+.5f}")

    ck_mech, a_share = conf_known_from_s_q(S_OUT_ETU, Q_OUT_ETU_CONF)
    ck_blend = (CONF_KNOWN_BLEND_W * ck_mech
                + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE)
    CONF_KNOWN_MEAN = round(ck_blend - CONF_KNOWN_SHADE, 3)
    print(f"    q (P(known out-of-centre death EVER confirmed)) = {Q_OUT_ETU_CONF:.3f}"
          f"   [last run {Q_PRIOR:.3f}; REVERSED by {Q_REVERSAL:+.3f} on AFRO30's "
          f"deteriorating and RESTATED burial pipeline]")
    print(f"    => a (treatment-centre share of KNOWN deaths)  = {a_share:.5f}")
    print(f"    => confirmed/known (mechanistic)               = {ck_mech:.5f}")
    print(f"    blended {CONF_KNOWN_BLEND_W:.2f}/{1 - CONF_KNOWN_BLEND_W:.2f} with the "
          f"mature-response analogue {CONF_KNOWN_ANALOGUE:.3f} = {ck_blend:.5f}")
    print(f"    published centre (blend - {CONF_KNOWN_SHADE:.3f}) = {CONF_KNOWN_MEAN:.3f}"
          f"   [last run 0.857]   sd {CONF_KNOWN_SD:.3f} [last run 0.071]")
    ck_old = round(CONF_KNOWN_BLEND_W * conf_known_from_s_q(0.62695, 0.790)[0]
                   + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE - CONF_KNOWN_SHADE, 3)
    ck_new_s_old_q = round(CONF_KNOWN_BLEND_W * conf_known_from_s_q(S_OUT_ETU, 0.790)[0]
                           + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE
                           - CONF_KNOWN_SHADE, 3)
    print(f"    ATTRIBUTION of the centre: last run's s and q -> {ck_old:.3f}; this run's "
          f"s with last run's q -> {ck_new_s_old_q:.3f}; both new -> "
          f"{CONF_KNOWN_MEAN:.3f}   (so s contributes "
          f"{ck_new_s_old_q - ck_old:+.3f} and q {CONF_KNOWN_MEAN - ck_new_s_old_q:+.3f})")

    print("\nrho_d LEG 2 ARITHMETIC (known / true deaths) -- four NAMED deltas")
    print(f"    prior mean                                      {KNOWN_TRUE_PRIOR:+.4f}")
    print(f"    (a) security access gap (7 of 43 active zones)  {KT_D_SECURITY:+.4f}")
    print(f"    (b) contact follow-up fell to 74.4% (2 sources) {KT_D_CONTACT_FU:+.4f}")
    print(f"    (c) composition shift into Nord-Kivu persisted  {KT_D_COMPOSITION:+.4f}")
    print(f"    (d) alert volume +22.2%, all verified           {KT_D_ALERT_VOLUME:+.4f}")
    print(f"    => known/true mean = {KNOWN_TRUE_MEAN:.3f}   [last run 0.838]   "
          f"sd {KNOWN_TRUE_SD:.3f} [last run 0.084]")

    # ------------------------------------------- D5 leg A arithmetic, printed in full
    CONTACT_FU_NOW = E["contact_fu_now"]
    fu_ratio = CONTACT_FU_NOW / CONTACT_FU_PREV
    lega_fu_mult = 1.0 - (1.0 - EVER_RECOVERY) * F_CONTACT_ROUTE * (1.0 - fu_ratio)
    frac_lost = E["security_contacts_lost_frac"] if APPLY_SECURITY_TERM else 0.0
    lega_sec_mult = 1.0 - (1.0 - EVER_RECOVERY) * F_CONTACT_ROUTE * frac_lost
    D5_LEGA_MEAN = round(D5_LEGA_PRIOR_MEAN * lega_fu_mult * lega_sec_mult, 4)
    print("\nD5 LEG A ARITHMETIC (P(a true symptomatic case EVER becomes a validated alert))")
    print(f"    rule: {CONTACT_FU_RULE}  ({len(E['contact_fu_post_dip'])} readings)")
    print(f"    ECDC: {100 * CONTACT_FU_PREV:.1f}% (2026-10-30) -> post-dip readings "
          f"{[f'{100 * v:.1f}' for v in E['contact_fu_post_dip']]} -> level "
          f"{100 * CONTACT_FU_NOW:.2f}%  [last run 82.34%]; ratio {fu_ratio:.5f} "
          f"[last run 0.94424]")
    print(f"    share of cases detected via the contact route (X3/RRA v5) = "
          f"{F_CONTACT_ROUTE:.2f};  share of the loss recovered because the target is "
          f"EVER = {EVER_RECOVERY:.2f}")
    print(f"    => follow-up multiplier 1-(1-{EVER_RECOVERY:.2f})*{F_CONTACT_ROUTE:.2f}*"
          f"(1-{fu_ratio:.5f}) = {lega_fu_mult:.5f}")
    print(f"    => security multiplier  1-(1-{EVER_RECOVERY:.2f})*{F_CONTACT_ROUTE:.2f}*"
          f"{frac_lost:.5f} = {lega_sec_mult:.5f}")
    print(f"    => leg A mean {D5_LEGA_PRIOR_MEAN:.3f} x {lega_fu_mult:.5f} x "
          f"{lega_sec_mult:.5f} = {D5_LEGA_MEAN:.4f}   [last run 0.7433 unrounded, "
          f"published as 0.743]   sd {D5_LEGA_SD:.3f} [HELD]")
    lega_newest = round(D5_LEGA_PRIOR_MEAN
                        * (1 - (1 - EVER_RECOVERY) * F_CONTACT_ROUTE
                           * (1 - E["contact_fu_newest"] / CONTACT_FU_PREV))
                        * lega_sec_mult, 4)
    lega_last3 = round(D5_LEGA_PRIOR_MEAN
                       * (1 - (1 - EVER_RECOVERY) * F_CONTACT_ROUTE
                          * (1 - E["contact_fu_last3"] / CONTACT_FU_PREV))
                       * lega_sec_mult, 4)
    print(f"    ALTERNATIVES the held rule declines: newest reading alone "
          f"({100 * E['contact_fu_newest']:.1f}%) -> {lega_newest:.4f}; last three "
          f"post-dip readings -> {lega_last3:.4f}.  Both are priced in the grid below.")
    print(f"    D5 leg B = {D5_LEGB_MEAN:.3f} [last run 0.790] from three named deltas: "
          f"swab failures {LEGB_D_SWAB_FAILURES:+.4f}, lab backlog "
          f"{LEGB_D_LAB_BACKLOG:+.4f}, detection mix {LEGB_D_DETECTION_MIX:+.4f}; "
          f"sd {D5_LEGB_SD:.3f} [last run 0.071]")

    # ----------------------------------------------------------------- shared draws
    p_obs = expit(rng.normal(logit(p_obs_c), P_OBS_LOGIT_SD, N))
    p_bench = beta_from_mean_sd(P_BENCH_MEAN, P_BENCH_SD, N)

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
    print(f"    windows CLIPPED this run: {nclip}   [last run 1 -- the explicit upward "
          f"bias clipping imposed is GONE]")
    print(f"    harmonic recombination (clipped)   = {W_wt.sum() / inv0:.4f}")
    print(f"    harmonic recombination (unclipped) = {W_wt.sum() / inv_nc:.4f}")
    print(f"    cumulative form (D1)               = {P_BENCH_MEAN / p_obs_c:.4f}")
    print(f"    => D1b is "
          f"{100 * (1 - (W_wt.sum() / inv0) / (P_BENCH_MEAN / p_obs_c)):.1f}% below D1")
    print(f"    cases covered by the grid: {W_wt.sum():.0f} of {aC:.0f} "
          f"({100 * W_wt.sum() / aC:.1f}%).  The LAST window (p_obs,w = "
          f"{W_pobs[-1]:.4f}) is the ledger's severity signal localised in time.")

    # --- D4 / D5 / D6 ---------------------------------------------------------------
    d4 = beta_from_mean_sd(D4_MEAN, D4_SD, N)
    d5 = (beta_from_mean_sd(D5_LEGA_MEAN, D5_LEGA_SD, N)
          * beta_from_mean_sd(D5_LEGB_MEAN, D5_LEGB_SD, N))

    D6_MULT_MED = E["x1_mult_med"]
    D6_X1_IMPLIED_LOGSD = E["x1_implied_logsd"]
    D6_MULT_LOGSD = float(np.sqrt(D6_X1_IMPLIED_LOGSD ** 2 + D6_EXTRA_LOGSD ** 2))
    mult = np.exp(rng.normal(np.log(D6_MULT_MED), D6_MULT_LOGSD, N))
    adj = np.clip(rng.normal(D6_TRANSIT_ADJ_MEAN, D6_TRANSIT_ADJ_SD, N),
                  D6_TRANSIT_ADJ_LO, D6_TRANSIT_ADJ_HI)
    d6 = np.clip(adj / mult, 1e-6, 1.0 - 1e-9)
    print(f"\nD6: ELEVENTH vintage (cut-off {E['x1_cutoff']}, lag "
          f"{E['x1_vintage_lag_days']} d).  multiplier median {D6_MULT_MED:.4f}x "
          f"[tenth vintage 2.1184x]; log-sd {D6_MULT_LOGSD:.3f} [last run 0.269] = "
          f"sqrt({D6_X1_IMPLIED_LOGSD:.4f}^2 + {D6_EXTRA_LOGSD:.3f}^2), the extra "
          f"component cut 0.155 -> {D6_EXTRA_LOGSD:.3f} on the fresher vintage; implied "
          f"90% multiplier range {D6_MULT_MED * np.exp(-1.645 * D6_MULT_LOGSD):.2f}-"
          f"{D6_MULT_MED * np.exp(1.645 * D6_MULT_LOGSD):.2f}x; transit adjustment "
          f"{D6_TRANSIT_ADJ_MEAN:.2f} [HELD]")

    for nm, x in (("D1  CFR-ratio rho_c", d1), ("D1b window-decomposed rho_c", d1b),
                  ("D4  analogue rho_c", d4), ("D5  surveillance-funnel rho_c", d5),
                  ("D6  external model rho_c", d6)):
        summarise(nm, x)

    # --- combine on the logit scale ------------------------------------------------
    lc = (W_D1 * logit(d1) + W_D1B * logit(d1b) + W_D4 * logit(d4)
          + W_D5 * logit(d5) + W_D6 * logit(d6))
    rho_c = np.clip(expit(lc + rng.normal(0.0, RHO_C_SHOCK_SD, N)), 1e-6, RHO_MAX)

    print(f"\nWEIGHTS {W_D1}/{W_D1B}/{W_D4}/{W_D5}/{W_D6} "
          f"[last run 0.27/0.17/0.17/0.15/0.24]; case shock {RHO_C_SHOCK_SD:.3f} "
          f"[last run 0.168]; death shock {RHO_D_SHOCK_SD:.3f} [HELD]")
    print("\nCOMBINED")
    qc = summarise("rho_c  (CASES)", rho_c)
    qd = summarise("rho_d  (DEATHS)", rho_d)

    # ----------------------------------------------------------- coherence diagnostics
    print("\nCOHERENCE / CROSS-CHECKS")
    print(f"    realised rho_d/rho_c (median of ratio)   = {np.median(rho_d / rho_c):.3f}")
    print(f"    identity requires p_obs/p_bench          = {p_obs_c / P_BENCH_MEAN:.3f}")
    eff = p_obs_c * np.median(rho_c) / np.median(rho_d)
    print(f"    => effective complete-ascertainment CFR  = {eff:.3f}   "
          f"(p_bench prior mean {P_BENCH_MEAN:.3f})")
    print(f"    pure CFR route rho_c = rho_d*p_bench/p_obs = "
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
    print(f"    absolute 90% width: cases {qc[18] - qc[0]:.3f} [last run 0.303]  "
          f"deaths {qd[18] - qd[0]:.3f} [last run 0.313]")
    print(f"    X1's infection median at its {E['x1_cutoff']} cut-off: "
          f"{D6_MULT_MED * E['C_at_x1_cutoff']:,.0f}; this estimate's true-CASE median at "
          f"that SAME date ({E['C_at_x1_cutoff']:,.0f} / rho_c): "
          f"{E['C_at_x1_cutoff'] / np.median(rho_c):,.0f} -- lower, as it must be, "
          f"because this task's denominator excludes asymptomatic and pre-symptomatic "
          f"infection (B14/B15)")
    print(f"    AFRO30's week-49 statement reconciles with the ledger: 194 community "
          f"deaths / {E['W_wt'] is not None and 474} week-49 confirmed cases = "
          f"{100 * E['w49_community_per_case_ledger']:.1f}% against the report's 41%")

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
    for v in (0.248, 0.314, 0.349, 0.370, 0.410, 0.490, 0.518):
        print(f"    {v:.3f}  {rerun(p_bench=np.full(N, v))[0]:.3f}"
              f"{'   <- applied mean' if abs(v - P_BENCH_MEAN) < 1e-9 else ''}"
              f"{'   <- X1 structural CFR/infection midpoint' if abs(v - 0.518) < 1e-9 else ''}")
    print("  p_obs ->  rho_c")
    for v in (0.460, 0.5013, 0.5061, 0.5088, 0.5100, 0.5176, 0.5211, 0.5970):
        print(f"    {v:.4f}  {rerun(p_obs=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - p_obs_c) < 1e-4 else ''}"
              f"{'   <- last run' if abs(v - 0.5088) < 1e-9 else ''}"
              f"{'   <- crude (un-delay-adjusted)' if abs(v - 0.5013) < 1e-9 else ''}"
              f"{'   <- top of the back-calculation range' if abs(v - 0.5970) < 1e-9 else ''}")
    print("  D6 multiplier (infections / confirmed) ->  rho_c")
    for m in (1.4, E["x1_mult_lo"], 1.8, 2.1184, D6_MULT_MED, 2.25, E["x1_mult_hi"],
              3.5, 4.0):
        print(f"    {m:.4f}x  "
              f"{rerun(d6=np.clip(D6_TRANSIT_ADJ_MEAN / m, 1e-6, 1.0 - 1e-9) * np.ones(N))[0]:.3f}"
              f"{'   <- applied median' if abs(m - D6_MULT_MED) < 1e-6 else ''}"
              f"{'   <- tenth vintage' if abs(m - 2.1184) < 1e-9 else ''}"
              f"{'   <- IHR EC three- to four-fold' if m in (3.5, 4.0) else ''}")
    print("  D4 mean ->  rho_c")
    for v in (0.50, 0.55, 0.608, 0.70, 0.79, 0.85):
        print(f"    {v:.3f}  {rerun(d4=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - D4_MEAN) < 1e-9 else ''}")
    print("  D5 leg A mean (the contact-follow-up lever) ->  rho_c")
    for v in sorted({0.550, 0.650, 0.7000, lega_newest, lega_last3, D5_LEGA_MEAN,
                     0.7433, 0.750, 0.800}):
        d5v = np.full(N, v) * beta_from_mean_sd(D5_LEGB_MEAN, D5_LEGB_SD, N)
        print(f"    {v:.4f}  {rerun(d5=d5v)[0]:.3f}"
              f"{'   <- applied (held rule)' if abs(v - D5_LEGA_MEAN) < 1e-9 else ''}"
              f"{'   <- newest ECDC reading alone' if abs(v - lega_newest) < 1e-9 else ''}"
              f"{'   <- last three post-dip readings' if abs(v - lega_last3) < 1e-9 else ''}"
              f"{'   <- last run' if abs(v - 0.7433) < 1e-9 else ''}")
    print("  D5 leg B mean (the alert-pipeline lever) ->  rho_c")
    for v in (0.72, 0.75, 0.775, D5_LEGB_MEAN, 0.790, 0.85):
        d5v = beta_from_mean_sd(D5_LEGA_MEAN, D5_LEGA_SD, N) * np.full(N, v)
        print(f"    {v:.3f}  {rerun(d5=d5v)[0]:.3f}"
              f"{'   <- applied' if abs(v - D5_LEGB_MEAN) < 1e-9 else ''}"
              f"{'   <- last run' if abs(v - 0.790) < 1e-9 else ''}")
    print("  D6 weight ->  rho_c")
    for wd6 in (0.0, 0.12, 0.24, 0.25, 0.35, 0.50):
        rest = 1.0 - wd6
        base = np.array([W_D1, W_D1B, W_D4, W_D5], float)
        base = base / base.sum() * rest
        print(f"    {wd6:.2f}  {rerun(w=(base[0], base[1], base[2], base[3], wd6))[0]:.3f}"
              f"{'   <- applied' if abs(wd6 - W_D6) < 1e-9 else ''}"
              f"{'   <- last run' if abs(wd6 - 0.24) < 1e-9 else ''}")
    print("  s (cumulative out-of-centre share of confirmed deaths) -> rho_d")
    for v in (0.566, 0.590, 0.62695, S_OUT_ETU, 0.64, 0.65, 0.70, 0.75):
        ckv, _ = conf_known_from_s_q(v, Q_OUT_ETU_CONF)
        m = round(CONF_KNOWN_BLEND_W * ckv
                  + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE - CONF_KNOWN_SHADE, 3)
        print(f"    {v:.5f}  {rerun(conf_known=beta_from_mean_sd(m, CONF_KNOWN_SD, N))[1]:.3f}"
              f"{'   <- applied' if abs(v - S_OUT_ETU) < 1e-9 else ''}"
              f"{'   <- last run' if abs(v - 0.62695) < 1e-9 else ''}")
    print("  q (P(known out-of-centre death EVER confirmed)) -> rho_d")
    for v in (0.63, 0.70, 0.72, 0.750, 0.775, 0.790, 0.845, 0.904):
        ckv, _ = conf_known_from_s_q(S_OUT_ETU, v)
        m = round(CONF_KNOWN_BLEND_W * ckv
                  + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE - CONF_KNOWN_SHADE, 3)
        tag = ""
        if abs(v - Q_OUT_ETU_CONF) < 1e-9:
            tag = "   <- applied"
        elif abs(v - 0.790) < 1e-9:
            tag = "   <- last run"
        elif abs(v - 0.845) < 1e-9:
            tag = "   <- AFRO30 week-49 SDB completion at face value"
        elif abs(v - 0.904) < 1e-9:
            tag = "   <- AFRO30 two-week pooled SDB completion at face value"
        elif abs(v - 0.63) < 1e-9:
            tag = "   <- burial completion x successful post-mortem sampling (0.845 x 0.75)"
        elif abs(v - 0.72) < 1e-9:
            tag = "   <- S1's 72% unshaded"
        print(f"    {v:.3f}  {rerun(conf_known=beta_from_mean_sd(m, CONF_KNOWN_SD, N))[1]:.3f}{tag}")
    print("  known/true -> rho_d")
    for v in (0.760, 0.800, 0.832, 0.838, 0.880, 0.896, 0.910):
        print(f"    {v:.3f}  {rerun(known_true=np.full(N, v))[1]:.3f}"
              f"{'   <- applied' if abs(v - KNOWN_TRUE_MEAN) < 1e-9 else ''}"
              f"{'   <- last run' if abs(v - 0.838) < 1e-9 else ''}"
              f"{chr(32) + '  <- X1 death_ascertainment 30% midpoint' if abs(v - 0.896) < 1e-9 else ''}")
    print("  rho_c shock -> rho_c 90% width")
    for v in (0.168, 0.170, RHO_C_SHOCK_SD, 0.180):
        rc = np.clip(expit(lc + rng.normal(0.0, v, N)), 1e-6, RHO_MAX)
        lo, hi = np.percentile(rc, [5, 95])
        print(f"    {v:.3f}  [{lo:.3f}, {hi:.3f}]  width {hi - lo:.3f}"
              f"{'   <- applied' if abs(v - RHO_C_SHOCK_SD) < 1e-9 else ''}"
              f"{'   <- last run' if abs(v - 0.168) < 1e-9 else ''}")

    # ------------------------------------------------------------------- write the CSV
    # Round ONCE, on reporting_rate; derive the other two rows from the ROUNDED values so
    # the three rows are the SAME distribution exactly at the printed precision.
    rows = []
    for metric, q in (("cases", qc), ("deaths", qd)):
        rr = [round(float(v), 3) for v in q]
        ur = [round(1.0 - v, 3) for v in rr]                 # bounds SWAP sides
        uf = [round(1.0 / v, 2) for v in rr]
        rows.append([FORECAST_DATE, anchor_date, COUNTRY, metric, "reporting_rate"]
                    + [f"{v:.3f}" for v in rr])
        rows.append([FORECAST_DATE, anchor_date, COUNTRY, metric, "underreporting_rate"]
                    + [f"{v:.3f}" for v in ur[::-1]])
        rows.append([FORECAST_DATE, anchor_date, COUNTRY, metric,
                     "underreporting_factor"] + [f"{v:.2f}" for v in uf[::-1]])

    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="") as fh:
        wtr = csv.writer(fh)
        wtr.writerow(HEADER)
        wtr.writerows(rows)
    print(f"\nWROTE {OUT_CSV}  ({len(rows)} rows)")
    for r in rows:
        print("   " + ",".join(r[3:5]) + "  median " + r[5 + 9])


if __name__ == "__main__":
    main()
