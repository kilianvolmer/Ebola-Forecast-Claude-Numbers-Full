#!/usr/bin/env python3
"""
PRESENT-STATE UNDERREPORTING (ascertainment) NOWCAST -- DR Congo, 2026 Bundibugyo EVD.
forecast_date 2026-12-29 | anchor_date 2026-12-25 | country: DRC only.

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
`underreporting_evidence_2026-12-29.py`.  Nothing about this outbreak's case or death
counts is hard-coded or taken from the web.  Every EXTERNAL number below is a benchmark,
a surveillance-performance indicator, a composition SHARE, a CONTACT-pool share, or an
external MODEL-BASED ASCERTAINMENT RATIO, each cited inline and, with URL and fetch
date, in reasoning/2026-12-29_underreporting-full.md.

Every judgement call is a NAMED CONSTANT in the PARAMETERS block, with its evidence and
the direction each piece of evidence pushed it.

THE HEADLINE OF THIS RUN -- BOTH OF LAST WEEK'S ADVERSE SIGNALS WERE RETRACTED BY THEIR
OWN SOURCE, SO BOTH OF LAST WEEK'S MOVES ARE (PARTLY) REVERSED.
  (1) WHO AFRO Weekly External Situation Report 31 (data as of 2026-12-13): "Safe and
      dignified burial (SDB) completion remained above 90% during week 50, with 1448 of
      1551 requests (93.4%) completed, compared with 1064 of 1128 (94.3%) on the six days
      with data in week 49 (THE NATIONAL DATABASE WAS REVISED AFTER THE PREVIOUS REPORT,
      WHICH GAVE 84.5% FOR WEEK 49)".  Last run cut `q` 0.790 -> 0.775 on that 84.5%.
      It is restored to 0.787 -- most of the way back, docked for genuinely NEW adverse
      detail on the swabbing step.
  (2) THE CASE-DETECTION DISCRIMINATOR REVERTED.  Community deaths were 150 of the 437
      confirmed cases reported in week 50 (34.3%; ledger cross-check 150/438 = 34.2%),
      back inside the 33-35% band of weeks 47-48, after the 41% that WHO had called "a
      deterioration of case detection".  The case shock is narrowed 0.174 -> 0.169.
  (3) THE CASCADE IMPROVED ON ITS NAMED WEAK POINT: 1826 of 3061 investigated suspected
      cases (59.7%) isolated and transferred within 24 h, against a RESTATED 48.6% in
      week 49.  Contact follow-up recovered to 78.6% (ECDC) / 81.5% (AFRO weekly) WITHOUT
      a denominator cut -- the pool GREW from 31 078 to 32 169 and Nord-Kivu's workload
      from 18 728 to 21 415 while its performance rose 74.7% -> 77.6%.
  (4) THE COMMUNITY SHARE OF CONFIRMED DEATHS FELL to 60.0% (150/250) from 64.2%, the
      lowest since week 46, so `s` falls and conf/known rises.
  (5) X1 PUBLISHED A TWELFTH VINTAGE (cut-off 2026-12-18, built 2026-12-22) whose
      multiplier FELL 2.1281x -> 2.0547x and whose own interval NARROWED.
  (6) AGAINST ALL OF THAT: p_obs ROSE 0.5100 -> 0.5132 and the expanding window's span
      widened; the DHIS2 onset line list runs 16-21% BELOW the report-date ledger in
      settled weeks; the anchor sits two days behind the series end; WHO states that
      reported decreases "may decrease surveillance reporting" under insecurity; and the
      national pillar now names "the low reporting of community deaths and the low
      proportion of bodies swabbed" among its main challenges.
"""

import csv
import datetime as dt
import importlib.util
import os

import numpy as np

SEED = 20261229
N = 400_000
rng = np.random.default_rng(SEED)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
FORECAST_DATE = "2026-12-29"
COUNTRY = "DRC"
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")

# ========================================================================== PARAMETERS
# "PRIOR" = the value published by the 2026-12-22 run.

# --- p_obs: delay-adjusted CFR among ASCERTAINED cases ------------------------------
# CENTRE is computed from the repository, not set here (0.5132 this run, 0.5100 last).
# PRIOR sd 0.182.  HELD -- two considerations of similar size that cancel.
#   NARROWING: last run's SOLE widening ground has reversed.  It widened 0.180 -> 0.182
#     because AFRO30 put the share of confirmed cases first identified at death at 41%
#     and called it "a deterioration of case detection", which makes the
#     ascertained-case CFR a contaminated measure of severity.  AFRO31 puts that share at
#     34.3% (150/437; ledger 150/438 = 34.2%), back inside the 33-35% band.  The
#     contamination argument is therefore much weaker than it looked a week ago.  The
#     joint deaths+recoveries Poisson MLE also agrees with M1 to FIVE decimals for an
#     ELEVENTH consecutive run (theta 0.5132, kappa 0.6089), and X1's independent
#     delay-corrected confirmed-case CFR is unchanged at 48.3% (90% CrI 45.3-51.2%).
#   WIDENING: the LEVEL moved more than in any recent week.  p_obs rose 0.0032; the
#     expanding window's seven-reading span WIDENED 0.0014 -> 0.0024 and is non-monotone;
#     the 7-day incremental CFR jumped 0.5515 -> 0.6115; and the free-delay
#     back-calculation still sits ENTIRELY ABOVE the applied value (0.518-0.599) with 2
#     of 8 windows pegging the delay sd at an optimiser bound.
#   Net: hold.
P_OBS_LOGIT_SD = 0.182

# --- p_bench: BDBV CFR under COMPLETE ascertainment ---------------------------------
# HELD for a THIRTEENTH run, mean and sd.  A targeted search on 2026-12-29 again found
# no new BDBV CFR study, no serosurvey, no capture-recapture analysis for this outbreak
# and no WHO Rapid Risk Assessment v6 (v5, cut-off 2026-11-08, is still the newest).
#   The mean rests on B3g (de Padua & Akhmetzhanov, EID 2026;32(10)), the only
#   ascertainment-ADJUSTED BDBV CFR: 31.4% pre-intervention, 25.1% post, ~15% of cases
#   under-ascertained.  Applying that correction to the two primary BDBV investigations
#   gives (39+34)/((116+62)/0.85) = 0.349 rather than their uncorrected 73/178 = 0.410.
#   Held UP from 0.349 by B3c's in-ETC 0.50 and B3f's +3.8 pp/day diagnostic-delay
#   coefficient; held near the case-weighted pool rather than the outbreak-level pools
#   (B3d 0.328, B3e 0.34, B3f 0.248).
#   NOTE: AFRO31 restates THIS outbreak's crude CFR (50.0%) and resolved-outcome CFR
#   (64%).  Both are quantities this build computes from the ledger itself (0.50468 and
#   0.64172); neither is a complete-ascertainment benchmark, so neither moves p_bench.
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
S_TAIL_RULE = "carries AFRO31's week-50 measured share over 2026-12-14..12-25"
# NEW SEGMENT THIS RUN: AFRO31 week 50 (2026-12-07..12-13), 150 of 250 = 0.60000.  Its
# denominator is one BELOW the ledger's own increment (251) because AFRO31 states its
# cumulative totals "also include one case and one death retrospectively added in
# Nord-Ubangi"; the SHARE is applied to the LEDGER weight, as for every other segment.
# Directly measured coverage rises 36.1% -> 38.3%; "unmeasured" (gap + tail) falls
# 23.1% -> 22.4%; the carried tail is 431 deaths over 12 days.

# q = P(a KNOWN out-of-treatment-centre death is EVER confirmed).
# PRIOR 0.775.  RESTORED to 0.787 -- most, but deliberately not all, of last run's -0.015.
#   WHY IT GOES BACK UP.  Last run cut q because AFRO30 reported SDB completion of
#   1017/1204 (84.5%) in week 49 after a restated 95.7% in week 48.  AFRO31 states, in
#   terms, that "the national database was revised after the previous report, which gave
#   84.5% for week 49": week 49 is restated to 1064/1128 (94.3%) and week 50 reads
#   1448/1551 (93.4%), a two-week pooled 93.8%.  The collapse was a database artefact.
#   Nord-Kivu, whose 78.3% was the most adverse provincial reading, is now 735/788
#   (93.3%); Ituri is 635/664 (95.6%).
#   WHY IT DOES NOT GO ALL THE WAY BACK TO 0.790.  Three NEW adverse items that were not
#   in the pre-cut basis:
#     * the national pillar's main challenges now include "post-mortem sampling failures"
#       AND "the low proportion of bodies swabbed"; in Tshopo only 2 of 14 bodies were
#       swabbed on 13 December because of family refusals, and SDB completion there is
#       49/69 (71.0%) with 15 refusals;
#     * in Bas-Uele NONE of the 16 death alerts on 13 December led to an SDB;
#     * SDB refusals nationally ROSE from 40 to 90 in a week.
#   WHAT SETS THE LEVEL.  Ituri is the one province that measures BOTH steps inside q on
#   the same day: 63 of 75 death alerts (84%) led to an SDB and 68 of 73 bodies were
#   swabbed (93%), an end-to-end product of 0.782 -- against 0.70 x 0.75 = 0.525 a week
#   earlier.  0.787 sits essentially on that measured chain, below the SDB headline
#   (0.934) because a completed burial is not a successful swab and a successful swab is
#   not a result linked into the national confirmed-death column, and above the
#   small-province tail because Ituri and Nord-Kivu carry ~94% of deaths.
Q_PRIOR = 0.775
Q_RESTORATION = +0.015             # the retracted 84.5% reading
Q_SWAB_REFUSAL_DOCK = -0.003       # newly named: bodies-swabbed share, refusals 40 -> 90
Q_OUT_ETU_CONF = round(Q_PRIOR + Q_RESTORATION + Q_SWAB_REFUSAL_DOCK, 3)      # 0.787

# The mechanistic leg-1 value is blended with a MATURE-RESPONSE ANALOGUE and then shaded.
# B4: DRC 2018-2020 final tally gives a confirmed share of known deaths >= 0.931; the
# analogue is set well below that because this response is not mature and is operating
# under active insecurity.  All three HELD.
CONF_KNOWN_BLEND_W = 0.75
CONF_KNOWN_ANALOGUE = 0.878
CONF_KNOWN_SHADE = 0.005

# PRIOR sd 0.073.  WIDENED to 0.074.
#   NARROWING: directly measured coverage of `s` rises 36.1% -> 38.3%; AFRO31 matches the
#   ledger on all four columns at 2026-12-13 and its weekly counts reconcile EXACTLY once
#   its own stated retrospective addition is applied; and the carry rule's claimed
#   systematic bias DISSOLVED -- its fourth scoring is -0.04238 against three positive
#   errors, so the mean is now -0.00095 (sd 0.029) and the rule is noisy rather than
#   biased, which is a better-behaved estimator than last run described.
#   WIDENING, and it dominates by a hair: the death-side indicator this parameter rests
#   on has now been RESTATED IN TWO CONSECUTIVE WEEKS -- +5.8 pp on week 48, then +9.8 pp
#   on week 49 -- and q itself has moved 0.775 -> 0.790 -> 0.775 -> 0.787 in four weeks
#   on successive issues of ONE weekly report.  A parameter whose evidence is revised by
#   ten points a week is not as well identified as any single week's reading suggests.
#   The newest measured share (0.600) is itself a 4.2 pp fall that may not persist.
CONF_KNOWN_SD = 0.074

# --- rho_d leg 2: KNOWN / TRUE deaths (Gibbons "under-ascertainment") ---------------
# The fraction of TRUE BVD deaths that ever enter the system at all -- i.e. that generate
# an alert, a burial request or a post-mortem swab.  NOTHING in this build measures it
# directly, which is why its sd is the widest here.
# PRIOR mean 0.832.  RAISED to 0.833 through five NAMED, documented deltas that very
# nearly cancel -- the week's evidence on this leg is genuinely two-sided.
KNOWN_TRUE_PRIOR = 0.832
# (a) CONTACT FOLLOW-UP RECOVERED, ON A LARGER DENOMINATOR.  ECDC 74.4% -> 78.6%
#     (2026-12-23); AFRO weekly 80.6% -> 81.5%; AFRO's 13-December daily reading
#     25 399/32 169 = 79.0%.  Crucially this is NOT last week's denominator artefact in
#     reverse: the national pool GREW from 31 078 to 32 169 and Nord-Kivu's own workload
#     from 18 728 to 21 415 while its performance rose 74.7% -> 77.6%.
KT_D_CONTACT_FU = +0.0025
# (b) THE MORTALITY NET WIDENED, MEASURABLY.  Burial requests per confirmed death rose
#     3.99 -> 6.18 and post-mortem swabs per confirmed death 2.88 -> 3.51, while
#     post-mortem positivity FELL 24.0% -> 18.1% on a LARGER swab count (882 v 870) --
#     the signature of a net catching more of what it is looking for.  All 33 826 alerts
#     were verified and the validated share rose 9.7% -> 10.5%.
KT_D_ALERT_NET = +0.0010
# (c) WHO NOW NAMES COMMUNITY-DEATH UNDER-NOTIFICATION.  The national surveillance
#     pillar lists "the low reporting of community deaths and the low proportion of
#     bodies swabbed" among its main challenges -- the first explicit statement in this
#     outbreak that community DEATHS are under-notified.  That is precisely this leg's
#     quantity (a death that generates no alert), not q's.
KT_D_COMMUNITY_DEATH_REPORTING = -0.0010
# (d) INSECURITY UNCHANGED TO WORSE, AND WHO LINKS IT TO REPORTING.  AFRO31: "Some of
#     these reported decreases need to be considered within the context of insecurity
#     incidents, which may decrease surveillance reporting."  Activities at the Beni
#     health zone office -- the focus of the outbreak -- were SUSPENDED on 12 December;
#     security threats on the Butembo axis persist; insecurity blocked activities around
#     cases in Teturi; the Masereka treatment centre was on strike; allowance arrears
#     reach three months (points of control) and more than four (community engagement
#     workers in Nord-Kivu); 38 suspected cases were not isolated in Tshopo over 3 days.
KT_D_SECURITY = -0.0010
# (e) THE COMPOSITION SHIFT INTENSIFIED.  Between ECDC's 12-15 and 12-21 updates
#     Nord-Kivu took 68.4% of new cases (61.0% last run) and 72.5% of new deaths (59.2%);
#     it led cases for a FOURTH week (272 v 153) and took 61.5% of three weeks' deaths
#     (48.7% in weeks 45-47), on a contact workload now 2.7x Ituri's (2.0x last run).
#     Smaller than it would otherwise be because Nord-Kivu's own indicators IMPROVED this
#     week and because S9 finds Nord-Kivu zones have HIGHER adjusted odds of a reported
#     death (OR 1.46).
KT_D_COMPOSITION = -0.0005
KNOWN_TRUE_MEAN = round(KNOWN_TRUE_PRIOR + KT_D_CONTACT_FU + KT_D_ALERT_NET
                        + KT_D_COMMUNITY_DEATH_REPORTING + KT_D_SECURITY
                        + KT_D_COMPOSITION, 3)                        # 0.833
# PRIOR sd 0.086.  HELD.  Narrowing: the net's measured VOLUMES rose on both channels and
# post-mortem positivity fell, which bounds the net's width better than a week ago; last
# week's measured access gap (7 of 43 active zones cut off) did not recur and the count of
# actively transmitting zones fell 43 -> 41.  Widening: nothing in this build measures
# this leg directly, and WHO has now stated outright that community-death reporting is
# low.  They cancel.
KNOWN_TRUE_SD = 0.086

# --- structural shock on rho_d -------------------------------------------------------
# PRIOR 0.089.  CUT to 0.088 -- the first cut this parameter has taken in six runs.
#   NARROWING: the ledger's provenance is the best it has ever been.  FOUR independent
#   external sources match it on FOUR different rows: AFRO SitRep 31 on all four columns
#   at 2026-12-13 (13 278/6635/3729/1102), WHO DON636 at 2026-12-15, ECDC at 2026-12-21
#   (13 759/6917/3885/890, with its eight-province split summing exactly) and X1's
#   confirmed denominator at 2026-12-18 (13 566).  AFRO31's weekly case and death counts
#   reconcile EXACTLY once its own stated retrospective addition (one case and one death
#   in Nord-Ubangi) is applied -- the FIRST time a residual discrepancy has been explained
#   by the source itself rather than absorbed as noise.  13 of 14 rejected scrape values
#   equal the ledger's own daily increment (10/12 last run); the prior anchor row is
#   unrevised for an ELEVENTH run; zero monotonicity breaks; zero harmonisation-type level
#   conflicts in 56 days.
#   WIDENING, which is why the cut is only 0.001: the SDB database was revised by ~10 pp
#   (carried in CONF_KNOWN_SD instead); the anchor sits TWO days behind the series end for
#   the first time in seven runs; and the 2026-12-26 scrape put an implausible isolation
#   census (229 against 846 the day before and 900 the day after) into the series -- it
#   touches neither confirmed column, but it shows the fallback path can still deposit a
#   bad value.
RHO_D_SHOCK_SD = 0.088

# --- D4: external analogue prior on the EVD CASE reporting rate ---------------------
# HELD for an EIGHTEENTH run; nothing external to this outbreak changed.  Anchors:
# Gignoux capture-recapture 0.26 (0.34 on the union of lists); CDC/Meltzer 0.40; B6's
# Sierra Leone districts 0.27-0.68 in Oct 2014 rising to >=0.83 by Mar 2015; Scarpino
# 0.83; B12's DRC-specific 0.68-0.96; B9's 6% unrecognised symptomatic EVD; B3g's
# species-matched 0.85 (95% CrI 0.68-0.97) with a serosurvey cross-check at 0.79.
# B6's "maturing response" premise -- the main reason the mean sits as high as 0.608 --
# gained a NEW, if stale, corroboration this run: ECDC's 17 June 2026 modelling
# assessment (X30) reported this outbreak's own infection multiplier at 3.0-10.2x in
# mid-June, against X1's 1.5-2.9x now.  That is a large improvement in ascertainment over
# six months and is exactly what the premise asserts -- but the document is six months
# old and is an outbreak-SIZE assessment, not a reporting-rate study, so it does not move
# the mean.  Pulled the other way by the epicentre sitting in the province with the
# largest contact workload and the weakest follow-up.
D4_MEAN = 0.608
D4_SD = 0.133

# --- D5: this outbreak's own surveillance funnel (two Gibbons legs) -----------------
# Leg A = P(a true symptomatic case EVER becomes a validated alert).
D5_LEGA_PRIOR_MEAN = 0.750         # the level the original leg-A mean was set at
CONTACT_FU_PREV = 0.872            # ECDC 2026-10-30, the reading that mean was set against
CONTACT_FU_RULE = "mean of the ECDC readings published after the 2026-11-09 outlier"
# RULE HELD for a fifteenth reading, and VINDICATED: last run declined to re-base the rule
# on the single 74.4% reading, priced the alternative at <=0.001 of rho_c, and the reading
# has since recovered to 78.6%.  Ten post-dip readings now.
F_CONTACT_ROUTE = 0.20             # X3/RRA v5: share of cases detected via the contact route
EVER_RECOVERY = 0.50               # share of the loss recovered because the target is EVER
APPLY_SECURITY_TERM = True         # X12 / X7: 1000 contacts lost / 30 130 under follow-up
# The security term keeps its ORIGINAL measured ratio.  It is a measured EVENT ratio at a
# point in time, not a running level.
# sd CUT 0.117 -> 0.116, the first narrowing in five runs.  Narrowing: the one-week
# collapse to 74.4% proved TRANSIENT, which is direct evidence that the dip-robust rule is
# the right estimator for this series; the recovery is corroborated by AFRO's weekly
# average and its 13-December daily reading, and it is NOT a denominator artefact (the
# pool grew 31 078 -> 32 169).  Widening, and why the cut is only 0.001: Haut-Uele FELL
# 79.0% -> 74.3%, every province remains below the >=95% target, and the ten post-dip
# readings still span 74.4-85.5.
D5_LEGA_SD = 0.116

# Leg B = P(ever confirmed | validated alert).  PRIOR 0.782.  RAISED to 0.787 via four
# named deltas, reversing last run's -0.008 and a little more.
D5_LEGB_PRIOR = 0.782
# (a) THE SWAB/BURIAL COLLAPSE THAT DROVE LAST RUN'S -0.0040 WAS RETRACTED.  Week 49 SDB
#     completion is restated 84.5% -> 94.3%; week 50 is 93.4%; and Ituri's swab success
#     recovered from 47 of 63 (75%) on 6 December to 68 of 73 (93%) on 13 December.
LEGB_D_SWAB_RETRACTION = +0.0040
# (b) THE CASCADE'S NAMED WEAK POINT IMPROVED FOR THE FIRST TIME.  1826 of 3061
#     investigated suspected cases (59.7%) were isolated and transferred within 24 h,
#     against a RESTATED 48.6% (1671/3438) in week 49 and 49.2% in week 48.  The validated
#     share rose 9.7% -> 10.5%, all 33 826 alerts were verified, the testing network grew
#     from 32 to 35 sites (31 reporting daily) and the laboratory pillar's stated priority
#     shifted "from expansion to consolidation and sustained performance".
LEGB_D_CASCADE = +0.0030
# (c) THE LIVE BRANCH IS STILL SOFTENING.  Test positivity among new samples from live
#     patients fell again, 13.8% -> 13.1%, and laboratory-report completeness in Haut-Uele
#     is 23%.  S1's 72% of validated alerts laboratory-tested remains the only direct
#     reading of the live-patient testing step and is now 126 days old.
LEGB_D_LIVE_BRANCH = -0.0015
# (d) REFUSALS ROSE.  SDB refusals 40 -> 90 nationally; 38 suspected cases not isolated in
#     Tshopo over three days; 2 of 14 bodies swabbed there; refusals "of swabbing, of
#     decontamination, of the securing of bodies and of transfer" were again reported.
LEGB_D_REFUSALS = -0.0005
D5_LEGB_MEAN = round(D5_LEGB_PRIOR + LEGB_D_SWAB_RETRACTION + LEGB_D_CASCADE
                     + LEGB_D_LIVE_BRANCH + LEGB_D_REFUSALS, 3)        # 0.787
# PRIOR sd 0.074.  CUT to 0.073.  Narrowing: every measured step of this leg moved
# favourably, and the step that was invisible until last week (swab success) now has TWO
# readings rather than one.  Widening: those same indicators swing week to week and are
# restated between reports, which is why the cut is 0.001 and not more.
D5_LEGB_SD = 0.073
W_D5_NOTE = "weight held at 0.15"

# --- D6: an external MODEL-BASED ascertainment estimate for THIS outbreak -----------
# X1 = epiforecasts, "Estimating the current size of the 2026 DRC Bundibugyo virus
# outbreak", dev build.  TWELFTH VINTAGE this run: cut-off 2026-12-18, pages built
# 2026-12-22.  ONLY THE RATIO is used; p_drc_national, death_ascertainment,
# death_confirmation, the structural CFR and the delay-corrected CFR enter as CONTROLS.
# The multiplier median, its 90% bounds and the implied log-sd are all computed from X1's
# published intervals by the evidence script, against X1's OWN confirmed denominator
# (13 566), which cross-walks exactly to the ledger at X1's cut-off.
# TARGET ALIGNMENT.  X1's ratio is (confirmed BY THE CUT-OFF) / (infections TO DATE); the
# target here is (EVER confirmed) / (true CASES with onset by the anchor).  Two
# corrections, both raising the ratio: (i) cases already onset but not yet confirmed will
# still be confirmed -- at the anchor confirmation rate the in-transit pool is 3.1% (7 d),
# 4.4% (10 d) or 6.2% (14 d) of the confirmed total, and AFRO31 now MEASURES the
# onset->report delay at median 5 d, 90th percentile 14 d, which brackets exactly that
# range; (ii) X1's denominator includes people infected but not yet symptomatic, ~2.5-3.5%
# at a ~7-day incubation.  Combined (1+0.031..0.062)/(1-0.025..0.035) = 1.057-1.100,
# midpoint 1.078.  HELD at 1.08.
D6_TRANSIT_ADJ_MEAN = 1.08
D6_TRANSIT_ADJ_SD = 0.05
D6_TRANSIT_ADJ_LO = 1.00
D6_TRANSIT_ADJ_HI = 1.20
# The EXTRA (non-X1) log-sd component.  PRIOR 0.148.  WIDENED to 0.150.  X1 published a
# fresh vintage, so none of the staleness widening of two runs ago returns -- but the lag
# from X1's cut-off (2026-12-18) to THIS anchor (2026-12-25) is SEVEN days rather than
# six, and across those seven days the ledger added 435 confirmed cases and 266 deaths.
# X1's cross-fit diagnostics are also worse at this vintage: the worst R-hat across all 12
# fits is 1.18 (onsets (DRC) fit, 227 divergences, lowest bulk ESS 10), although the JOINT
# fit that produces the headline interval is unchanged at R-hat 1.03 with 2 divergences.
D6_EXTRA_LOGSD = 0.150

# --- combination ---------------------------------------------------------------------
# PRIOR weights 0.26 D1 / 0.17 D1b / 0.17 D4 / 0.15 D5 / 0.25 D6.  ALL HELD.
#   The case for moving D1 back up by 0.01: last run moved that 0.01 off D1 because the
#   41% case-detection-at-death reading re-opened the question of whether the CFR signal
#   D1 reads is severity or deteriorating case ascertainment.  That reading has reverted.
#   The case against: (i) a weight that round-trips on one weekly indicator is chasing
#   noise -- the same objection this build raised to re-basing the contact-follow-up rule,
#   and the reason the recovery is taken in RHO_C_SHOCK_SD instead; (ii) D1b's grid CLIPS
#   one window this run (the first, 2026-05-16..06-12, p_obs,w = 0.2579 < p_bench), which
#   imposes an explicit UPWARD bias on 5.2% of its weight, so the CFR family is if
#   anything slightly less clean than last week; (iii) p_obs itself moved more this week
#   than in any recent one.  The case for moving D6: X1 published a fresh vintage with a
#   narrower interval.  The case against: its lag to the anchor grew 6 d -> 7 d.  Both
#   levers are nearly flat (the grid below runs rho_c from 0.552 at D6 weight 0 to 0.542
#   at 0.50), so nothing is bought by moving them.  HOLD.
W_D1, W_D1B, W_D4, W_D5, W_D6 = 0.26, 0.17, 0.17, 0.15, 0.25

# --- structural shock on rho_c -------------------------------------------------------
# PRIOR 0.174.  NARROWED to 0.169, giving back MOST of last run's +0.006 and landing just
# below the 0.170 it held before that.
#   NARROWING -- every one of last run's four widening grounds has eased or reversed:
#     * THE DISCRIMINATOR REVERTED.  Community deaths were 34.3% of week-50 confirmed
#       cases (150/437; ledger 150/438 = 34.2%) against 41% in week 49 and 33%/35% in
#       weeks 48/47.  WHO's "deterioration of case detection" was one week.
#     * CONTACT FOLLOW-UP RECOVERED WITHOUT A DENOMINATOR CUT: ECDC 74.4% -> 78.6%, AFRO
#       weekly 80.6% -> 81.5%, Nord-Kivu 74.7% -> 77.6% on a workload that ROSE.
#     * THE CASCADE'S WEAK POINT IMPROVED: 24-h isolation and transfer 48.6% -> 59.7%.
#     * THE DETECTION MIX UNWOUND: post-mortem positivity fell 24.0% -> 18.1% on MORE
#       swabs, so the system is no longer finding a rising share of its cases at death.
#     * And the ledger's provenance is the best it has been: four external sources on four
#       rows, with the only residual discrepancy explained by the source itself.
#   WIDENING, and why the narrowing stops at 0.005:
#     * THE TWO OFFICIAL CASE STREAMS DISAGREE.  AFRO31's DHIS2 line list by week of
#       ONSET gives 373 (week 46) and 359 (week 47) against the ledger's report-date
#       increments of 442 and 454 -- ratios of 0.844 and 0.791 in weeks the report no
#       longer calls incomplete.  That is a within-system completeness gap of 16-21%.
#     * p_obs rose 0.0032 and the expanding window's span widened; the back-calculation
#       still sits entirely above it.
#     * WHO states that reported decreases "may decrease surveillance reporting" under
#       insecurity, and the Beni health zone office -- the focus of the outbreak -- was
#       suspended for a day during the week.
#     * The first D1b window clips; the anchor is two days behind the series end; the
#       left-hand funnel is dark for 142 days; S9's zone-level heterogeneity is unresolved.
RHO_C_SHOCK_SD = 0.169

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


def weighted_s(w, s_afro, s_619, s_622, s_625, s_630, s_w47, s_w48, s_w49, s_w50):
    """Death-weighted CUMULATIVE out-of-treatment-centre share of CONFIRMED deaths.

    `w` is the dict of segment weights from the evidence script -- confirmed-death
    increments read off the repository.  The SHARES are the nine external measurements
    (AFRO15, DON619, DON622, DON625, AFRO29 wk47, AFRO29 wk48, AFRO30 wk49, AFRO31 wk50,
    plus DON630 twice-deconvolved) and the two named interpolation judgements declared
    above.  TWELVE segments; AFRO31's week 50 is NEW this run.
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
        ("2026-11-30..2026-12-06 (AFRO30 wk49)", w["afro30w49"], s_w49, "MEASURED"),
        ("2026-12-07..2026-12-13 (AFRO31 wk50, NEW)", w["afro31w50"], s_w50, "MEASURED"),
        ("2026-12-14..anchor (carries wk50)", w["tail"], s_w50, "carried"),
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
        "ev", os.path.join(HERE, "underreporting_evidence_2026-12-29.py"))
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
    print(f"the anchor sits {E['anchor_to_series_end_days']} d behind the series end "
          f"({E['series_end']}): the 2026-12-26 and 2026-12-27 rows carry no confirmed "
          f"case or death value (their scrape C/D are DAILY INCREMENTS, left blank)")
    print(f"p_obs (delay-adjusted CFR among ascertained cases, M1/B1) = {p_obs_c:.4f}"
          f"   [last run 0.5100]")
    print(f"  expanding-window span {E['expanding_span']:.4f} (0.0014 last run), "
          f"monotone: {E['expanding_monotone']}; joint MLE theta {E['mle_theta']:.4f} "
          f"(agrees to {abs(E['mle_theta'] - p_obs_c):.5f}, an ELEVENTH consecutive run); "
          f"7-day incremental CFR {E['inc_cfr'][7]:.4f} (0.5515 last run)")
    print(f"  free-delay back-calculation: theta in "
          f"[{E['backcalc_range'][0]:.4f}, {E['backcalc_range'][1]:.4f}] -- still "
          f"entirely ABOVE p_obs; {len(E['backcalc_pegged'])} of 8 windows peg the delay "
          f"sd at a bound")
    print(f"increment reconciliation {E['increment_ok']}/{E['increment_total']} "
          f"(10/12 last run); column misreads {len(E['column_misreads'])}; "
          f"harmonisation-type LEVEL conflicts {len(E['level_conflicts'])}; "
          f"monotonicity breaks {sum(len(v) for v in E['monotonicity'].values())}")
    print(f"prior anchor row revised: "
          f"{E['prior_anchor_revised'] or 'NO -- identical in all four columns'}")
    print(f"external rows matching the ledger EXACTLY: AFRO SitRep 31 "
          f"{E['afro31_agree']} (2026-12-13), WHO DON636 {E['don636_agree']} "
          f"(2026-12-15), ECDC {E['ecdc_agree']} (2026-12-21), X1 denominator "
          f"{E['x1_denominator_matches']} (2026-12-18, vintage lag "
          f"{E['x1_vintage_lag_days']} d -- TWELFTH vintage)")
    print(f"*** CASE DETECTION REVERTED: community deaths were "
          f"{100 * E['community_death_per_case'][50]:.1f}% of confirmed cases in week 50 "
          f"({100 * E['community_death_per_case'][49]:.0f}% wk49, "
          f"{100 * E['community_death_per_case'][48]:.0f}% wk48, "
          f"{100 * E['community_death_per_case'][47]:.0f}% wk47).  Ledger cross-check "
          f"{100 * E['w50_community_per_case_ledger']:.1f}%. ***")
    print(f"*** DEATH-SIDE PIPELINE RETRACTED AND RESTATED UP: week-49 SDB completion "
          f"{100 * E['sdb']['w49_pub']:.1f}% as AFRO30 published it -> "
          f"{100 * E['sdb']['w49_restated']:.1f}% restated by AFRO31; week 50 "
          f"{100 * E['sdb']['w50']:.1f}%; Ituri's end-to-end death-alert -> SDB -> swab "
          f"chain {100 * E['ituri_endtoend']:.1f}% ***")
    print(f"contact follow-up: ECDC robust level {100 * E['contact_fu_now']:.2f}% "
          f"(81.46% last run), NEWEST reading {100 * E['contact_fu_newest']:.1f}% "
          f"(74.4% last run), AFRO 13-Dec daily "
          f"{100 * E['afro31_contacts_seen_1312']:.1f}% on a pool that GREW")
    print(f"cascade: 24-h isolation and transfer {100 * E['isolated_24h_w50']:.1f}% "
          f"(restated {100 * E['isolated_24h_w49']:.1f}% in week 49)")
    print(f"M7 streams: cases/day {E['m7']['confirmed cases/day'][0]:.1f} -> "
          f"{E['m7']['confirmed cases/day'][1]:.1f} "
          f"({100 * E['m7']['confirmed cases/day'][2]:+.1f}%), deaths/day "
          f"{E['m7']['confirmed deaths/day'][0]:.1f} -> "
          f"{E['m7']['confirmed deaths/day'][1]:.1f} "
          f"({100 * E['m7']['confirmed deaths/day'][2]:+.1f}%) -> aligned: "
          f"{E['m7_streams_aligned']}")
    print(f"onset line list vs report-date ledger: week 46 "
          f"{E['onset_vs_report'][46][2]:.3f}, week 47 {E['onset_vs_report'][47][2]:.3f} "
          f"-- a 16-21% WITHIN-system completeness gap")
    print("=" * 80)

    # ------------------------------------------------- rho_d leg 1 arithmetic, printed
    S_OUT_ETU, s_table = weighted_s(
        E["s_weights"], E["s_afro15"], E["s_don619"], E["s_don622"], E["s_625"],
        E["s_630_resid"], E["s_w47"], E["s_w48"], E["s_w49"], E["s_w50"])
    print("\nrho_d LEG 1 ARITHMETIC (confirmed / known deaths)")
    print(f"    rule for the pre-window base: {S_LATE_AUG_RULE} -> "
          f"{0.5 * (S_SHARE_S1 + E['s_afro15']):.5f}, + uplift {S_EARLY_UPLIFT:.2f}")
    print(f"    rule for the 08-24..09-24 gap: {S_GAP_RULE}")
    print(f"    rule for the tail: {S_TAIL_RULE}")
    print(f"    DON630 residual (unchanged, ledger weights throughout) -> "
          f"{E['s_630_resid']:.5f} over {E['resid_deaths']:.0f} deaths")
    print("    death-weighted CUMULATIVE out-of-treatment-centre share, TWELVE segments:")
    for lbl, w_, sh, basis in s_table:
        print(f"       {lbl:45s} deaths {w_:7.0f}  x share {sh:.5f} = {w_ * sh:9.1f}"
              f"   [{basis}]")
    print(f"       {'TOTAL':45s} deaths {sum(x[1] for x in s_table):7.0f}"
          f"  -> s = {S_OUT_ETU:.5f}   [last run 0.62827]")
    print(f"    coverage: MEASURED {100 * E['s_measured_frac']:.1f}% (36.1% last run), "
          f"derived {100 * E['s_derived_frac']:.1f}%, interpolated "
          f"{100 * E['s_interp_frac']:.1f}%, extrapolated "
          f"{100 * E['s_extrapolated_frac']:.1f}%, carried "
          f"{100 * E['s_carried_frac']:.1f}%;  'unmeasured' (gap+tail) "
          f"{100 * E['s_unmeasured_frac']:.1f}% (23.1% last run)")
    print(f"    CARRY RULE SCORED A FOURTH TIME: carried "
          f"{E['carry_rule_4_carried']:.5f}, measured "
          f"{E['carry_rule_4_measured']:.5f} over {E['carry_rule_4_deaths']:.0f} deaths "
          f"-> {E['carry_rule_4_error']:+.5f}.  Four scorings: "
          f"{', '.join(f'{e:+.5f}' for e in E['carry_rule_errors'])}; mean "
          f"{E['carry_rule_mean_error']:+.5f}, sd {E['carry_rule_sd_error']:.5f} -- the "
          f"claimed systematic LOW bias DISSOLVES on the fourth reading")

    ck_mech, a_share = conf_known_from_s_q(S_OUT_ETU, Q_OUT_ETU_CONF)
    ck_blend = (CONF_KNOWN_BLEND_W * ck_mech
                + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE)
    CONF_KNOWN_MEAN = round(ck_blend - CONF_KNOWN_SHADE, 3)
    print(f"    q (P(known out-of-centre death EVER confirmed)) = {Q_OUT_ETU_CONF:.3f}"
          f"   [last run {Q_PRIOR:.3f}; RESTORED by {Q_RESTORATION:+.3f} on AFRO31's "
          f"retraction of the 84.5% reading, docked {Q_SWAB_REFUSAL_DOCK:+.3f} for the "
          f"newly named bodies-swabbed weakness and the rise in refusals]")
    print(f"    => a (treatment-centre share of KNOWN deaths)  = {a_share:.5f}")
    print(f"    => confirmed/known (mechanistic)               = {ck_mech:.5f}")
    print(f"    blended {CONF_KNOWN_BLEND_W:.2f}/{1 - CONF_KNOWN_BLEND_W:.2f} with the "
          f"mature-response analogue {CONF_KNOWN_ANALOGUE:.3f} = {ck_blend:.5f}")
    print(f"    published centre (blend - {CONF_KNOWN_SHADE:.3f}) = {CONF_KNOWN_MEAN:.3f}"
          f"   [last run 0.849]   sd {CONF_KNOWN_SD:.3f} [last run 0.073]")
    ck_old = round(CONF_KNOWN_BLEND_W * conf_known_from_s_q(0.62827, 0.775)[0]
                   + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE - CONF_KNOWN_SHADE, 3)
    ck_new_s_old_q = round(CONF_KNOWN_BLEND_W * conf_known_from_s_q(S_OUT_ETU, 0.775)[0]
                           + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE
                           - CONF_KNOWN_SHADE, 3)
    print(f"    ATTRIBUTION of the centre: last run's s and q -> {ck_old:.3f}; this run's "
          f"s with last run's q -> {ck_new_s_old_q:.3f}; both new -> "
          f"{CONF_KNOWN_MEAN:.3f}   (so s contributes "
          f"{ck_new_s_old_q - ck_old:+.3f} and q {CONF_KNOWN_MEAN - ck_new_s_old_q:+.3f})")

    print("\nrho_d LEG 2 ARITHMETIC (known / true deaths) -- five NAMED deltas")
    print(f"    prior mean                                        {KNOWN_TRUE_PRIOR:+.4f}")
    print(f"    (a) contact follow-up recovered, pool GREW        {KT_D_CONTACT_FU:+.4f}")
    print(f"    (b) mortality net wider (swabs/requests per death){KT_D_ALERT_NET:+.4f}")
    print(f"    (c) WHO names low community-death REPORTING       "
          f"{KT_D_COMMUNITY_DEATH_REPORTING:+.4f}")
    print(f"    (d) insecurity unchanged; Beni office suspended   {KT_D_SECURITY:+.4f}")
    print(f"    (e) composition shift into Nord-Kivu intensified  {KT_D_COMPOSITION:+.4f}")
    print(f"    => known/true mean = {KNOWN_TRUE_MEAN:.3f}   [last run 0.832]   "
          f"sd {KNOWN_TRUE_SD:.3f} [HELD]")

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
          f"{100 * CONTACT_FU_NOW:.2f}%  [last run 81.46%]; ratio {fu_ratio:.5f} "
          f"[last run 0.93412]")
    print(f"    => follow-up multiplier 1-(1-{EVER_RECOVERY:.2f})*{F_CONTACT_ROUTE:.2f}*"
          f"(1-{fu_ratio:.5f}) = {lega_fu_mult:.5f}")
    print(f"    => security multiplier  1-(1-{EVER_RECOVERY:.2f})*{F_CONTACT_ROUTE:.2f}*"
          f"{frac_lost:.5f} = {lega_sec_mult:.5f}")
    print(f"    => leg A mean {D5_LEGA_PRIOR_MEAN:.3f} x {lega_fu_mult:.5f} x "
          f"{lega_sec_mult:.5f} = {D5_LEGA_MEAN:.4f}   [last run 0.7426]   "
          f"sd {D5_LEGA_SD:.3f} [last run 0.117 -- CUT, the dip-robust rule was vindicated]")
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
          f"post-dip readings -> {lega_last3:.4f}")
    print(f"    D5 leg B = {D5_LEGB_MEAN:.3f} [last run 0.782] from four named deltas: "
          f"swab/burial retraction {LEGB_D_SWAB_RETRACTION:+.4f}, cascade "
          f"{LEGB_D_CASCADE:+.4f}, live branch {LEGB_D_LIVE_BRANCH:+.4f}, refusals "
          f"{LEGB_D_REFUSALS:+.4f}; sd {D5_LEGB_SD:.3f} [last run 0.074]")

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
    clip_wt = sum(W_wt[i] for i in range(len(W_wt))
                  if P_BENCH_MEAN / W_pobs[i] >= 1.0)
    print(f"    windows CLIPPED this run: {nclip}  ({100 * clip_wt / W_wt.sum():.1f}% of "
          f"the grid's weight; 0 windows last run, 7.5% the run before).  Clipping "
          f"imposes an explicit UPWARD bias on that weight and is declared, not hidden.")
    print(f"    harmonic recombination (clipped)   = {W_wt.sum() / inv0:.4f}")
    print(f"    harmonic recombination (unclipped) = {W_wt.sum() / inv_nc:.4f}")
    print(f"    cumulative form (D1)               = {P_BENCH_MEAN / p_obs_c:.4f}")
    print(f"    => D1b is "
          f"{100 * ((W_wt.sum() / inv0) / (P_BENCH_MEAN / p_obs_c) - 1):+.1f}% vs D1")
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
    print(f"\nD6: TWELFTH vintage (cut-off {E['x1_cutoff']}, built {E['x1_built']}, lag "
          f"to the anchor {E['x1_vintage_lag_days']} d).  multiplier median "
          f"{D6_MULT_MED:.4f}x [eleventh vintage 2.1281x]; log-sd {D6_MULT_LOGSD:.3f} "
          f"[last run 0.268] = sqrt({D6_X1_IMPLIED_LOGSD:.4f}^2 + "
          f"{D6_EXTRA_LOGSD:.3f}^2), X1's own component NARROWING 0.2239 -> "
          f"{D6_X1_IMPLIED_LOGSD:.4f} and the extra component widening 0.148 -> "
          f"{D6_EXTRA_LOGSD:.3f} on the longer lag; implied 90% multiplier range "
          f"{D6_MULT_MED * np.exp(-1.645 * D6_MULT_LOGSD):.2f}-"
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

    print(f"\nWEIGHTS {W_D1}/{W_D1B}/{W_D4}/{W_D5}/{W_D6} [ALL HELD]; case shock "
          f"{RHO_C_SHOCK_SD:.3f} [last run 0.174]; death shock {RHO_D_SHOCK_SD:.3f} "
          f"[last run 0.089]")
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
    print(f"    X1's OWN p_drc_national (30% interval midpoint) = "
          f"{0.5 * (ev.X1_P_DRC_30[0] + ev.X1_P_DRC_30[1]):.3f} -- an INDEPENDENT "
          f"case-detection probability from the same model whose ratio feeds D6; this "
          f"build's rho_c median is {np.median(rho_c):.3f}")
    print(f"    X1's OWN death_ascertainment (30% midpoint) = "
          f"{0.5 * (ev.X1_DEATH_ASC_30[0] + ev.X1_DEATH_ASC_30[1]):.3f} against this "
          f"build's known/true {KNOWN_TRUE_MEAN:.3f} (the same construct) and its "
          f"death_confirmation {0.5 * (ev.X1_DEATH_CONF_30[0] + ev.X1_DEATH_CONF_30[1]):.3f} "
          f"against conf/known {CONF_KNOWN_MEAN:.3f} (NOT the same construct -- X1's is "
          f"per infection, not per known death)")
    print(f"    implied TRUE cases  ~ {aC / np.median(rho_c):,.0f}   "
          f"90% [{aC / qc[18]:,.0f}, {aC / qc[0]:,.0f}]   "
          f"({aC / np.median(rho_c) - aC:,.0f} never reported)")
    print(f"    implied TRUE deaths ~ {aD / np.median(rho_d):,.0f}   "
          f"90% [{aD / qd[18]:,.0f}, {aD / qd[0]:,.0f}]   "
          f"({aD / np.median(rho_d) - aD:,.0f} never reported)")
    print(f"    implied TRUE crude CFR = "
          f"{(aD / np.median(rho_d)) / (aC / np.median(rho_c)):.3f}  "
          f"(reported crude {aD / aC:.3f})")
    print(f"    absolute 90% width: cases {qc[18] - qc[0]:.3f} [last run 0.302]  "
          f"deaths {qd[18] - qd[0]:.3f} [last run 0.318]")
    print(f"    X1's infection median at its {E['x1_cutoff']} cut-off: "
          f"{D6_MULT_MED * E['C_at_x1_cutoff']:,.0f}; this estimate's true-CASE median at "
          f"that SAME date ({E['C_at_x1_cutoff']:,.0f} / rho_c): "
          f"{E['C_at_x1_cutoff'] / np.median(rho_c):,.0f} -- lower, as it must be, "
          f"because this task's denominator excludes asymptomatic and pre-symptomatic "
          f"infection (B14/B15)")
    print(f"    AFRO31's week-50 statement reconciles with the ledger: 150 community "
          f"deaths / 438 week-50 confirmed cases = "
          f"{100 * E['w50_community_per_case_ledger']:.1f}% against the report's 34.3%")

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
    for v in (0.248, 0.314, 0.349, 0.370, 0.410, 0.483, 0.490, 0.515):
        tag = ""
        if abs(v - P_BENCH_MEAN) < 1e-9:
            tag = "   <- applied mean"
        elif abs(v - 0.483) < 1e-9:
            tag = "   <- X1's delay-corrected confirmed-case CFR"
        elif abs(v - 0.515) < 1e-9:
            tag = "   <- X1's structural CFR per infection"
        print(f"    {v:.3f}  {rerun(p_bench=np.full(N, v))[0]:.3f}{tag}")
    print("  p_obs ->  rho_c")
    for v in (0.460, 0.5047, 0.5094, 0.5100, 0.5132, 0.5206, 0.5241, 0.5991):
        tag = ""
        if abs(v - p_obs_c) < 1e-4:
            tag = "   <- applied"
        elif abs(v - 0.5100) < 1e-9:
            tag = "   <- last run"
        elif abs(v - 0.5047) < 1e-9:
            tag = "   <- crude (un-delay-adjusted)"
        elif abs(v - 0.5991) < 1e-9:
            tag = "   <- top of the back-calculation range"
        print(f"    {v:.4f}  {rerun(p_obs=np.full(N, v))[0]:.3f}{tag}")
    print("  D6 multiplier (infections / confirmed) ->  rho_c")
    for m in (1.4, E["x1_mult_lo"], 1.8, 2.0547, 2.1281, 2.25, E["x1_mult_hi"], 3.5, 4.0):
        tag = ""
        if abs(m - D6_MULT_MED) < 1e-3:
            tag = "   <- applied median (twelfth vintage)"
        elif abs(m - 2.1281) < 1e-9:
            tag = "   <- eleventh vintage"
        elif m in (3.5, 4.0):
            tag = "   <- IHR EC three- to four-fold"
        print(f"    {m:.4f}x  "
              f"{rerun(d6=np.clip(D6_TRANSIT_ADJ_MEAN / m, 1e-6, 1.0 - 1e-9) * np.ones(N))[0]:.3f}"
              f"{tag}")
    print("  D4 mean ->  rho_c")
    for v in (0.50, 0.55, 0.608, 0.70, 0.79, 0.85):
        print(f"    {v:.3f}  {rerun(d4=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - D4_MEAN) < 1e-9 else ''}")
    print("  D5 leg A mean (the contact-follow-up lever) ->  rho_c")
    for v in sorted({0.550, 0.650, 0.7000, lega_newest, lega_last3, D5_LEGA_MEAN,
                     0.7426, 0.750, 0.800}):
        d5v = np.full(N, v) * beta_from_mean_sd(D5_LEGB_MEAN, D5_LEGB_SD, N)
        tag = ""
        if abs(v - D5_LEGA_MEAN) < 1e-9:
            tag = "   <- applied (held rule)"
        elif abs(v - lega_newest) < 1e-9:
            tag = "   <- newest ECDC reading alone"
        elif abs(v - lega_last3) < 1e-9:
            tag = "   <- last three post-dip readings"
        elif abs(v - 0.7426) < 1e-9:
            tag = "   <- last run"
        print(f"    {v:.4f}  {rerun(d5=d5v)[0]:.3f}{tag}")
    print("  D5 leg B mean (the alert-pipeline lever) ->  rho_c")
    for v in (0.72, 0.75, 0.782, D5_LEGB_MEAN, 0.80, 0.85):
        d5v = beta_from_mean_sd(D5_LEGA_MEAN, D5_LEGA_SD, N) * np.full(N, v)
        print(f"    {v:.3f}  {rerun(d5=d5v)[0]:.3f}"
              f"{'   <- applied' if abs(v - D5_LEGB_MEAN) < 1e-9 else ''}"
              f"{'   <- last run' if abs(v - 0.782) < 1e-9 else ''}")
    print("  D6 weight ->  rho_c")
    for wd6 in (0.0, 0.12, 0.25, 0.35, 0.50):
        rest = 1.0 - wd6
        base = np.array([W_D1, W_D1B, W_D4, W_D5], float)
        base = base / base.sum() * rest
        print(f"    {wd6:.2f}  {rerun(w=(base[0], base[1], base[2], base[3], wd6))[0]:.3f}"
              f"{'   <- applied' if abs(wd6 - W_D6) < 1e-9 else ''}")
    print("  s (cumulative out-of-centre share of confirmed deaths) -> rho_d")
    for v in (0.566, 0.590, 0.600, S_OUT_ETU, 0.62827, 0.64, 0.70, 0.75):
        ckv, _ = conf_known_from_s_q(v, Q_OUT_ETU_CONF)
        m = round(CONF_KNOWN_BLEND_W * ckv
                  + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE - CONF_KNOWN_SHADE, 3)
        tag = ""
        if abs(v - S_OUT_ETU) < 1e-9:
            tag = "   <- applied"
        elif abs(v - 0.62827) < 1e-9:
            tag = "   <- last run"
        elif abs(v - 0.600) < 1e-9:
            tag = "   <- AFRO31 week 50 alone"
        print(f"    {v:.5f}  {rerun(conf_known=beta_from_mean_sd(m, CONF_KNOWN_SD, N))[1]:.3f}{tag}")
    print("  q (P(known out-of-centre death EVER confirmed)) -> rho_d")
    for v in (0.63, 0.70, 0.72, 0.750, 0.775, 0.782, 0.787, 0.790, 0.845, 0.934):
        ckv, _ = conf_known_from_s_q(S_OUT_ETU, v)
        m = round(CONF_KNOWN_BLEND_W * ckv
                  + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE - CONF_KNOWN_SHADE, 3)
        tag = ""
        if abs(v - Q_OUT_ETU_CONF) < 1e-9:
            tag = "   <- applied"
        elif abs(v - 0.775) < 1e-9:
            tag = "   <- last run"
        elif abs(v - 0.782) < 1e-9:
            tag = "   <- Ituri's measured end-to-end chain, 13 December (0.84 x 0.93)"
        elif abs(v - 0.934) < 1e-9:
            tag = "   <- AFRO31 week-50 SDB completion at face value"
        elif abs(v - 0.845) < 1e-9:
            tag = "   <- the RETRACTED week-49 figure last run used"
        elif abs(v - 0.72) < 1e-9:
            tag = "   <- S1's 72% unshaded"
        elif abs(v - 0.63) < 1e-9:
            tag = "   <- burial x successful sampling as read a week ago (0.845 x 0.75)"
        print(f"    {v:.3f}  {rerun(conf_known=beta_from_mean_sd(m, CONF_KNOWN_SD, N))[1]:.3f}{tag}")
    print("  known/true -> rho_d")
    for v in (0.760, 0.800, 0.832, 0.833, 0.880, 0.897, 0.910):
        tag = ""
        if abs(v - KNOWN_TRUE_MEAN) < 1e-9:
            tag = "   <- applied"
        elif abs(v - 0.832) < 1e-9:
            tag = "   <- last run"
        elif abs(v - 0.897) < 1e-9:
            tag = "   <- X1's death_ascertainment 30% midpoint"
        print(f"    {v:.3f}  {rerun(known_true=np.full(N, v))[1]:.3f}{tag}")
    print("  rho_c shock -> rho_c 90% width")
    for v in (0.160, 0.169, 0.174, 0.180):
        rc = np.clip(expit(lc + rng.normal(0.0, v, N)), 1e-6, RHO_MAX)
        lo, hi = np.percentile(rc, [5, 95])
        print(f"    {v:.3f}  [{lo:.3f}, {hi:.3f}]  width {hi - lo:.3f}"
              f"{'   <- applied' if abs(v - RHO_C_SHOCK_SD) < 1e-9 else ''}"
              f"{'   <- last run' if abs(v - 0.174) < 1e-9 else ''}")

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
