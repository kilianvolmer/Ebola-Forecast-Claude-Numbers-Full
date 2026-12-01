#!/usr/bin/env python3
"""
PRESENT-STATE UNDERREPORTING (ascertainment) NOWCAST -- DR Congo, 2026 Bundibugyo EVD.
forecast_date 2026-12-01   |   anchor_date 2026-11-29   |   country: DRC only.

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
`underreporting_evidence_2026-12-01.py`.  Nothing about this outbreak's case or death
counts is hard-coded or taken from the web.  Every EXTERNAL number below is a benchmark,
a surveillance-performance indicator, a composition SHARE, a CONTACT-pool share, or an
external MODEL-BASED ASCERTAINMENT ESTIMATE, each cited inline and, with URL and fetch
date, in reasoning/2026-12-01_underreporting-full.md.

Every judgement call is a NAMED CONSTANT in the PARAMETERS block, with its evidence and
the direction each piece of evidence pushed it.

THE HEADLINE OF THIS RUN.  Two of last run's three open questions are SETTLED by the
ledger and by a working search method, and one parameter that had been stale for thirteen
weeks is RE-MEASURED -- while the one external model this build leans on has fallen five
days behind the anchor again.
  (1) Last run assigned the isolation-census surge to DELAY rather than to alerts never
      confirmed.  The census has since COLLAPSED from 2208 to 1194.  A never-confirmed
      pool does not drain; the pessimistic reading is excluded (evidence s.14).
  (2) Last run discovered that three previous runs had asserted "no newer WHO DON" when
      DON625 existed.  This run PROBES DON ITEM URLS DIRECTLY: DON631..638 return HTTP
      404, DON630 returns 200.  The absence is now VERIFIED rather than assumed
      (evidence s.15) -- but the price of that verified absence is that the unmeasured
      tail of `s` grows from 97 deaths (3 d) to 404 (12 d), so part of last run's
      CONF_KNOWN_SD cut is handed back.
  (3) WHO's Rapid Risk Assessment v5 (2026-11-25, cut-off 2026-11-08) re-measures the
      contact-ROUTE detection share -- "more than 80% of newly reported infections
      continue to be detected outside known contact lists" -- re-confirming
      F_CONTACT_ROUTE = 0.20 after thirteen weeks.
  (4) X1's ninth vintage has a cut-off of 2026-11-24, FIVE days behind this anchor
      (zero last run), and its bulk/tail ESS fell below the 100 threshold, so D6's extra
      log-sd is widened and the +0.01 of weight last run gave it is taken back.
"""

import csv
import datetime as dt
import importlib.util
import os

import numpy as np

SEED = 20261201
N = 400_000
rng = np.random.default_rng(SEED)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
FORECAST_DATE = "2026-12-01"
COUNTRY = "DRC"
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")

# ========================================================================== PARAMETERS
# "PRIOR" = the value published by the 2026-11-24 run.

# --- p_obs: delay-adjusted CFR among ASCERTAINED cases ------------------------------
# CENTRE is computed from the repository, not set here (0.5019 this run, 0.5010 last).
# Only its logit spread is a judgement.
# PRIOR 0.180.  CUT to 0.178 -- a small net narrowing.
#   (-) narrowing: the mirror frontier is AT the anchor for a THIRD consecutive week and
#       the standing insp_fallback entry (2026-11-29, SitRep n.199) again supplied an
#       EMPTY values dict, so no scrape value enters the series.  The joint
#       deaths+recoveries Poisson MLE agrees to FOUR decimals for a SEVENTH consecutive
#       run (0.5019 vs 0.5019) at kappa_hat 0.5909.  The free-delay back-calculation span
#       NARROWED, 0.502-0.524 (0.022) against 0.501-0.524 (0.023), and is identified in
#       7 of 8 windows.  ECDC's 2026-11-26 update matches ALL FOUR columns of the
#       repository's 2026-11-24 row, and its provincial case and death splits sum exactly
#       to that row.
#   (+) widening: X1's independently computed delay-corrected CONFIRMED-case CFR moved
#       47.8% -> 47.7% while this estimator moved 0.5010 -> 0.5019, so the gap WIDENED
#       2.3 pp -> 2.5 pp; and the expanding-window series has drifted gently up
#       (0.5009 -> 0.5025 -> 0.5019 over the last week), still inside a 0.0016 range.
#   Net: a 0.002 cut, not more.
P_OBS_LOGIT_SD = 0.178

# --- p_bench: BDBV CFR under COMPLETE ascertainment ---------------------------------
# PRIOR mean 0.370, sd 0.082.  BOTH HELD for a NINTH run.
# A targeted search on 2026-12-01 again found no new BDBV CFR study, no serosurvey and no
# capture-recapture analysis for this outbreak.  The one new ascertainment-relevant paper
# located (S9, medRxiv 2026.07.28.26359162v2) estimates only a RELATIVE between-province
# difference in the death:case ascertainment RATIO (~1.25-fold; adjusted OR for a reported
# death in Nord-Kivu vs Ituri zones 1.46, 95% CrI 0.99-2.14, unstable across cut-offs), so
# it supplies no level and moves no mean; it enters only as uncertainty #14's evidence.  The mean rests on B3g (de Padua &
# Akhmetzhanov, EID 2026;32(10)), the only ascertainment-ADJUSTED BDBV CFR: 0.314 (95% CrI
# 0.218-0.428) pre-intervention, 0.251 post, with ~15% of cases under-ascertained, which
# pools the two primary BDBV investigations at (39+34)/((116+62)/0.85) = 0.349 rather than
# their uncorrected 73/178 = 0.410; held up from there by B3c's in-ETC 0.50 at Isiro and
# B3f's +3.8 pp/day diagnostic-delay coefficient, and kept near the case-weighted pool
# rather than the outbreak-level meta-analytic pools (B3d 0.328, B3e 0.34, B3f 0.248).
# X1's structural CFR per INFECTION reads 51.6% (90% CrI 40.2-62.9%, 30% 0.49-0.55) at
# this vintage, against 51.8% (40.3-63.5) last -- i.e. it STILL implies essentially no CFR
# excess at all.  It is still not adopted, because X1's own limitations page (re-read
# 2026-11-24) says the case-fatality ratio "rest[s] on weakly-informed priors, often from
# other outbreaks", that posteriors "largely track those priors", and that "every estimate
# is a model-based extrapolation under strong assumptions, not a measurement" (re-read
# 2026-12-01).  Carried as uncertainty #1.
P_BENCH_MEAN, P_BENCH_SD = 0.370, 0.082

# --- rho_d leg 1: confirmed / KNOWN deaths (Gibbons "underreporting") ---------------
# PRIOR 0.844 (sd 0.071).  CENTRE is RE-DERIVED each run and lands on 0.844 again; the sd
# is WIDENED BACK to 0.074, handing back part of last run's -0.007 cut.
#
# Structure (unchanged): deaths inside a treatment centre are confirmed by construction,
# so with s = the share of CONFIRMED deaths occurring OUTSIDE a treatment centre, a = the
# treatment-centre share of KNOWN deaths and q = P(a known out-of-centre death is EVER
# confirmed),
#     (1-a)q / (a + (1-a)q) = s   =>   a = q(1-s) / (s + q(1-s)),
#     confirmed/known = a + (1-a)q.
#
# `s` is a CONFIRMED-DEATH-WEIGHTED CUMULATIVE average whose WEIGHTS come from the
# repository (evidence section 9) and whose SHARES are FIVE external measurements
# (S1, DON619, DON622, DON625, DON630) plus two named interpolation judgements.  NO new
# measurement arrived this run: evidence section 15 probes WHO DON item URLs directly and
# finds DON631..638 absent (HTTP 404) while DON630 is present, so DON630 (data as of
# 2026-11-17) is STILL the newest death-location split.  That absence is now VERIFIED
# rather than assumed -- but the tail it leaves unmeasured has grown from 97 deaths to
# 404, which is what the sd move below pays for.
S_SHARE_S1 = 0.59           # MMWR S1 indicator, as of 2026-08-21 (measured)
S_SHARE_DON619 = 264 / 372  # = 0.70968  (measured; denominator cross-walked EXACTLY)
S_SHARE_DON622 = 307 / 482  # = 0.63693  (measured; denominator cross-walked EXACTLY)
# DON625 and DON630's shares are rebased by the evidence script
# onto the LEDGER's own increments (511 and 718 deaths against the reports' stated 512 and
# 720), so weight and share share a denominator; DON630's window OVERLAPS DON625's and is
# DECONVOLVED there.  The resulting shares are 0.65558 (2026-10-21..11-03, measured) and
# 0.61661 (2026-11-04..11-17, derived).
# Africa CDC's Director-General (quoted 2026-11-21) independently puts the CURRENT level
# at "over 65% of deaths occur in the community", and the WHO DG at "two-thirds": both sit
# just ABOVE the cumulative s = 0.638 this build computes, which is what a cumulative
# average of a rising-then-falling series should do.  Corroboration only; neither enters.
# S1's wording ("59% of confirmed Ebola deaths ARE OCCURRING outside an ETU") reads as a
# CURRENT-PERIOD indicator, not a cumulative one, so extrapolating it back across the
# first 2606 confirmed deaths probably UNDERSTATES the early share: that phase carried
# S2's "critical four-week detection gap", S2's "large number of community deaths …
# potentially associated with unsafe burial practices", S4's ~40 tests/day capacity and
# S1's own 49% SDB-team coverage.  HELD at 0.03.  A secondary-source attribution found on
# 2026-11-24 (a WHO AFRO August sitrep said 171 of 302 weekly confirmed deaths, 56.6%,
# were in the community) would argue this uplift is too HIGH, but the primary document
# could not be read (the PDF would not decode), so -- applying this build's own rule about
# single unreplicated readings -- it is recorded as uncertainty #5 and moves nothing.
S_EARLY_UPLIFT = 0.03       # applied to the pre-2026-08-22 segment only -- HELD
# The 2026-08-22 .. 2026-09-24 segment has NO measurement; it is interpolated as the
# midpoint of the segment before it and DON619 after it.
S_GAP_RULE = "midpoint"
# The 2026-11-18 .. anchor tail (404 deaths, 6.6% of the cumulative total, TWELVE days)
# has no measurement; it carries the DON630 residual, the nearest.  Last run the
# equivalent tail was 97 deaths over 3 days; the run before, 881 over 25.
S_TAIL_RULE = "carries the DON630 residual share"
# q = 0.77: S1's measured 72% of validated alerts laboratory-tested, shaded UP by 0.05
# because the target here is EVER confirmed (an alert untested on the day may be tested
# later, and fatal alerts attract post-mortem swabbing), and shaded DOWN from anything
# higher by S1's 49% SDB-team coverage and B13's 1.73x insecurity odds of an unsuccessful
# burial.  HELD, and now FOURTEEN weeks stale.  The WHO DG's 2026-11-17 remark that "at
# the start of the outbreak, two laboratories could test for the virus.  Today there are
# more than two dozen" is a capacity statement, not an alert-completion rate, and is the
# reason q is not shaded DOWN despite the deteriorating security picture.
Q_OUT_ETU_CONF = 0.77
# Blend weight on the mechanistic build against the mature-response analogue 0.878
# (B4's >=0.931 strict bound on the confirmed share of known DRC 2018-20 deaths, B13's
# 93.6% oral-swab completion for community deaths).  HELD at 0.75/0.25.
CONF_KNOWN_BLEND_W, CONF_KNOWN_ANALOGUE = 0.75, 0.878
# Published centre = the blend, shaded down by the same 0.005 the previous runs applied so
# that the published value sits on the mechanistic side of the blend.  HELD.
CONF_KNOWN_SHADE = 0.005
# PRIOR sd 0.071.  WIDENED to 0.074 -- a +0.003 move that hands back part, but only part,
# of last run's -0.007 cut.  Last run's cut had three named components; two of them are
# properties of the CURRENT evidence and decay as the tail grows, while the third is a
# permanent fact:
#   (+0.002) COVERAGE REVERSES.  The share of cumulative confirmed deaths sitting in
#       UNMEASURED segments rises 22.9% -> 26.8% (1631 of 6082: the 1227-death
#       interpolated gap plus a 404-death, twelve-day tail), because no new DON arrived.
#       It is still far better than the 37.9% that preceded last run's cut, so only half
#       of the -0.004 is returned.
#   (+0.001) STALENESS REVERSES.  The newest MEASURED share is 12 days stale at the
#       anchor, against 3 days last run (and 25 the run before).
#   (0.000) VALIDATION IS KEPT.  Last run scored the carried-forward rule: the 2026-11-17
#       run carried DON622's 0.63693 across 881 deaths and the two reports that then
#       arrived measured that ground at 0.63921, an error of +0.0023.  That is a permanent
#       fact ABOUT THE RULE being applied again here, so its -0.001 is not handed back.
#   Also not handed back: the absence of a newer DON is now VERIFIED by direct item-URL
#       probing (evidence s.15) rather than assumed, so none of the "we may simply have
#       missed it" widening that the 2026-10-27 .. 2026-11-17 runs applied is reinstated.
#   The standing residue the 0.074 still carries is unchanged: q = 0.77 is a shaded
#       judgement, now FOURTEEN weeks unmeasured and the single largest contributor to
#       this leg's spread; S_EARLY_UPLIFT is a judgement applied to 2606 deaths (43% of
#       the weight) with an unverified August AFRO attribution pointing the other way
#       (uncertainty #5); ECDC still states that DRC case and death data are "under
#       continuous review and harmonisation"; and the two newest DON denominators are off
#       the ledger's own increments by 1 and 2 deaths.
CONF_KNOWN_SD = 0.074

# --- rho_d leg 2: KNOWN / TRUE deaths (Gibbons "under-ascertainment") ---------------
# PRIOR 0.837 (sd 0.084).  MEAN CUT to 0.835; sd HELD at 0.084.
# Deaths that never generate any alert at all.  The net of two downward signals against
# two upward ones, all small:
#   1. DOWN (-0.0025).  X1's `death_confirmation` RESUMED its decline: 30% 0.36-0.45 ->
#      0.349-0.442 and 90% 0.249-0.636 -> 0.237-0.643.  Last run recorded this parameter
#      as having reversed after three downward vintages and took +0.0005 for it; that
#      credit is withdrawn and a further step down taken, because four of the last five
#      vintages now point the same way.  `death_ascertainment` is flat (0.878-0.914 ->
#      0.878-0.915), still ABOVE this build, and still NOT an input.
#   2. DOWN (-0.0025).  The security picture is now QUANTIFIED at the national level for
#      the first time: WHO's 2026-11-27 news release accompanying the third IHR Emergency
#      Committee's temporary recommendations (issued 2026-11-25, PHEIC MAINTAINED) states
#      that WHO has verified "at least 94 attacks on health care in the DRC" and that
#      "insecurity remains a significant obstacle to efforts to contain the outbreak".
#      B13 quantifies the burial consequence (insecurity raises the odds of an
#      UNSUCCESSFUL burial 1.73x, 1.47-2.03).  Geographic diffusion continues into the
#      worst-followed ground: Ituri's share of cumulative confirmed cases 68.8% ->
#      67.71%, Nord-Kivu 26.46% and growing with contact follow-up 77% against Ituri's
#      86%, and 69 of 178 health zones affected against 68 last run (ECDC 2026-11-26).
#   3. UP (+0.0015).  Contact follow-up printed its best post-dip reading, 85.1%
#      (ECDC 2026-11-26) -- the highest since the 2026-10-30 baseline -- lifting the
#      six-reading post-dip level to 82.65%.
#   4. UP (+0.0015).  S9 (medRxiv 2026.07.28.26359162v2) finds that Nord-Kivu health
#      zones have HIGHER adjusted odds of a reported death than Ituri zones (OR 1.46,
#      95% CrI 0.99-2.14) and that a ~1.25-fold difference in the DEATH-to-CASE
#      ascertainment ratio would suffice to produce it.  If that is the mechanism, the
#      diffusion into Nord-Kivu in signal 2 damages the CASE side more than the DEATH
#      side, so part of the diffusion penalty does not belong here.  The estimate is
#      unstable across cut-offs (its credible interval crosses 1), so it offsets rather
#      than reverses.
#   Held up structurally, as before, by X3's "Deaths are considered a more reliable
#   indicator of epidemic growth, given higher relative ascertainment of fatal outcomes",
#   and by the fact that ~62-71% of CONFIRMED deaths are community deaths, which proves
#   community deaths reach and pass through the system at scale rather than vanishing.
#   Net -0.002.  There is still NO direct measurement of this quantity, so the sd stays
#   the widest in the build.
KNOWN_TRUE_MEAN, KNOWN_TRUE_SD = 0.835, 0.084

# --- structural shock on rho_d -------------------------------------------------------
# PRIOR 0.095.  NARROWED to 0.094 -- the provenance of the COUNTS is the best it has been:
#     * the mirror frontier is 2026-11-29 = THE ANCHOR, a ZERO-day gap for a THIRD
#       consecutive week; no scrape row exists at or beyond the frontier (the newest is
#       2026-10-23); the standing insp_fallback entry (2026-11-29, SitRep n.199) again
#       supplied an EMPTY values dict, so no scrape value enters this run's series at all;
#     * the 2026-11-24 run's anchor row (2026-11-20) is UNCHANGED in all four columns
#       (11762 / 5775 / 3240 / 2036) -- a SEVENTH consecutive clean retrospective
#       validation -- and so are 2026-10-31, 2026-11-07 and 2026-11-14;
#     * ECDC's 2026-11-26 update states 12 021 / 5 904 / 1 092 / 3 332 "data up to
#       24 November": all FOUR columns of the repository's 2026-11-24 row, for a second
#       consecutive week, and its PROVINCIAL case and death splits sum to exactly that
#       row (12 021 and 5 904 across eight provinces);
#     * X1's stated confirmed denominator, 12 021, is exactly the repository's 2026-11-24
#       row;
#     * NO new mirror-vs-scrape conflict since 2026-11-06 -- 23 days.
#   WIDENING: ECDC still repeats that DRC case and death data are "under continuous review
#     and harmonisation"; and unlike last week the external corroboration now sits 5 days
#     BEHIND the anchor rather than on it, so the anchor row itself is uncorroborated.
#     That is why the cut is 0.001 rather than larger.
RHO_D_SHOCK_SD = 0.094

# --- D4: external analogue prior on the EVD CASE reporting rate ---------------------
# MEAN HELD at Beta(0.608, 0.133) for a FOURTEENTH run; weight HELD at 0.17.
# D4 is by construction an EXTERNAL analogue, quasi-independent of this outbreak's own
# data, and nothing external to this outbreak changed this week.  Anchors: Gignoux
# capture-recapture 0.26 (0.34 on the union of lists); CDC/Meltzer 0.40; B6's Sierra Leone
# districts 0.27-0.68 in Oct 2014 rising to >=0.83 by Mar 2015; Scarpino 0.83; B12's
# DRC-specific 0.68-0.96; B9's 6% unrecognised symptomatic EVD; B3g's species-matched 0.85
# (95% CrI 0.68-0.97) with a serosurvey cross-check at 0.79.  B6's "maturing response"
# premise, which is the main reason the mean sits as high as 0.608, is pulled BOTH ways
# again this week -- the best contact-follow-up reading since 2026-10-30 against 94 WHO-
# verified attacks on health care -- and both of those are THIS outbreak's evidence,
# which belongs in D5 and in the death legs, not here.  Mean and weight both held.
D4_MEAN, D4_SD = 0.608, 0.133

# --- D5: this outbreak's own surveillance funnel (two Gibbons legs) -----------------
# leg A = P(a true symptomatic BDBV case ever becomes a validated alert / reaches care).
# PRIOR Beta(0.743, 0.120).  RAISED to Beta(0.744, 0.117) by the SAME established
# contact-follow-up formula on an ELEVENTH reading, with the security term unchanged.
# ECDC publishes "% of identified case contacts under follow-up in the affected
# provinces" -- the SAME indicator, same source, now TEN consecutive readings:
#     2026-10-30 87.2   2026-11-03 84.0   2026-11-05 83.9   2026-11-06 82.7
#     2026-11-09 69.8   2026-11-11 79.7   2026-11-12 85.5   2026-11-13 80.9
#     2026-11-16 83.1   2026-11-19 81.6   2026-11-26 85.1   <-- NEW, the best since 10-30
# The 69.8% now sits 6.00 sd below the mean of the other TEN (83.4%, sd 2.3 pp).  The
# robust level is the mean of the SIX post-dip readings, 82.65% (82.16% on five last
# run).  WHO's separately defined "proportion of contacts seen daily over the previous
# 14 days" independently reads 81% at DON630, corroborating the level.
CONTACT_FU_PREV = 0.872    # ECDC 2026-10-30, the reading the ORIGINAL leg-A mean was set on
CONTACT_FU_RULE = "mean of the six readings published after the 2026-11-09 outlier"
# X3 (IHR Emergency Committee, 2026-08-28): "only approximately 20% of BVD cases being
# identified through the follow up of listed contacts".  So contact follow-up is the
# detection route for about a fifth of cases; degrading it cannot degrade the other
# four-fifths.
# RE-MEASURED THIS RUN, after thirteen weeks as the build's stalest surveillance input:
# WHO's Rapid Risk Assessment v5 (published 2026-11-25, data cut-off 2026-11-08) states
# that "more than 80% of newly reported infections continue to be detected outside known
# contact lists", i.e. AT MOST 20% through the contact route.  The value is HELD at 0.20;
# what changes is that it is now 21 days stale instead of 92, which is one of the two
# reasons leg A's sd is cut below.
F_CONTACT_ROUTE = 0.20
# Half of the loss is assumed to be recovered, because the target is EVER becoming a
# validated alert: a case missed while a contact can still present later through the
# ordinary alert route.  HELD at 0.50; the damping is what kept the 2026-11-10 error to
# -0.002 on rho_c instead of -0.017.
EVER_RECOVERY = 0.50
D5_LEGA_PRIOR_MEAN = 0.75   # the pre-dip anchor value both multipliers scale
# NEW THIS RUN -- a SECOND, separately named multiplier for the security shock.  The WHO
# DG (2026-11-17) says "more than 1000 contacts were lost to follow-up" in the
# Cantine-Aloya attack; WHO DON622's last published national contact pool is 30 130 under
# follow-up.  Both are CONTACT counts, not case or death counts; only their RATIO enters
# (0.03319, computed by the evidence script), and it is damped by the SAME two factors as
# the follow-up term, because a lost contact can still present through the ordinary alert
# route and contacts are only a fifth of the detection:
#     security multiplier = 1 - (1 - EVER_RECOVERY) * F_CONTACT_ROUTE * frac_lost
# This is deliberately SMALL (-0.0025 on leg A).  The qualitative escalation is severe,
# but the only thing published that can be quantified is the contact loss, and this build
# does not move means on unquantified narrative.  The rest of the security evidence is
# carried on the DEATH side (KNOWN_TRUE_MEAN) and in RHO_C_SHOCK_SD.
# The security term is UNCHANGED: the Cantine-Aloya contact loss is the same event, and
# the 94 verified attacks published on 2026-11-27 are a CUMULATIVE count of attacks with
# no denominator in contacts, cases or deaths, so they cannot be turned into a share.
# They are carried on the DEATH side (KNOWN_TRUE_MEAN) and in RHO_C_SHOCK_SD instead.
APPLY_SECURITY_TERM = True
# PRIOR sd 0.120.  CUT to 0.117, a deliberately small move with two named reasons:
#   (-0.002) F_CONTACT_ROUTE, the lever this leg's whole adjustment runs through, has been
#       independently RE-MEASURED by WHO RRA v5 at a 2026-11-08 cut-off and agrees with
#       the value in use.  It was the stalest input in the build (thirteen weeks); it is
#       now three.
#   (-0.001) the indicator itself has produced SIX post-dip readings in a 79.7-85.5 band,
#       the newest of them the highest since the pre-dip baseline.
#   NOT released, which is why the cut stops at 0.117: DON630's PROVINCIAL spread (63% to
#       100%) is dispersion the national figure hides entirely and the outbreak is
#       diffusing INTO the worst-followed provinces; and WHO RRA v5's own framing -- more
#       than 80% of new infections found OUTSIDE contact lists -- says the detection
#       system is overwhelmingly reactive, which is exactly the part of leg A that
#       nothing measures.
D5_LEGA_SD = 0.117
# leg B = P(ever confirmed | validated alert).  MEAN HELD at 0.78; sd CUT 0.078 -> 0.075.
# Anchored on S1's measured 72% of validated alerts laboratory-tested, shaded up because
# the target is EVER reported, shaded down because a test performed is not a result
# entering the national confirmed column and only 83% of alerts are investigated within
# 24 h.  S1 is now FOURTEEN weeks old, which is why the MEAN does not move.
# THE CENSUS DIRECTION ASSIGNED LAST RUN IS SCORED THIS RUN, AND IT HOLDS.  The 2026-11-24
# run read the isolation-census surge (1681 -> 2036, funnel ratio 15.61 d -> 31.96 d) as a
# DELAY signal rather than as alerts never confirmed, and held this leg on that reading.
# The census has since COLLAPSED: 2208 (2026-11-21) -> 1194 at the anchor, a 46% drawdown,
# with the funnel ratio back to 17.41 d, while confirmations ran at 67.1/d against the
# previous week's 63.7/d.  A pool heading for never-confirmed accumulates; it does not
# drain back to its pre-surge level.  The pessimistic reading is therefore EXCLUDED.
# CAVEAT, and the reason the sd is cut by only 0.003: most of the fall happened in ONE day
# (2026-11-22 -> 23, 2124 -> 1161), which is as consistent with an administrative re-count
# or a definitional change as with a backlog clearing; and a suspect discharged as
# NEGATIVE was never a missed case in the first place, so the census identifies
# ascertainment only weakly in either direction.  The left-hand funnel remains dark
# (suspected columns 119-143 days stale), so the INFLOW still cannot be observed.
D5_LEGB_MEAN, D5_LEGB_SD = 0.78, 0.075

# --- D6: an external MODEL-BASED ascertainment estimate for THIS outbreak -----------
# X1: epiforecasts "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak",
# dev build.  RE-READ this run at a NEW (ninth) vintage: data cut-off 2026-11-24, pages
# updated 2026-11-30 -- the cut-off is FIVE DAYS BEHIND this run's anchor, against a zero
# lag last run.
# Verified this vintage: infections to date, reported and unreported, "30% 22 492-26 813,
# 60% 20 297-29 698, 90% 17 228-36 013"; 12 021 laboratory-confirmed cases by the cut-off;
# "roughly 1.4-3.0x as many infections" (1.5-3.0x last vintage).
# ONLY THE RATIO IS USED.  No case or death count is taken from the web.  (That X1's
# 12 021 equals the repository's 2026-11-24 row exactly is recorded as corroboration.)
# Multiplier M = infections / confirmed-by-cut-off, formed from X1's own two numbers:
#     median  = midpoint of the 30% interval = (22492+26813)/2 = 24652.5 ; /12021 = 2.0508
#     90% low = 17228/12021 = 1.4332 ;  90% high = 36013/12021 = 2.9958
D6_MULT_MED = 24652.5 / 12021.0
# X1's OWN implied log-sd, from its two 90% tails against its median:
#     (ln 2.0508 - ln 1.4332)/1.645 = 0.2178 ;  (ln 2.9958 - ln 2.0508)/1.645 = 0.2304
#     => 0.2241  (0.2172 last vintage: X1's own interval WIDENED slightly)
D6_X1_IMPLIED_LOGSD = 0.2241
# PRIOR total log-sd 0.258, of which the extra (non-X1) component was 0.140.
# The extra component is WIDENED 0.140 -> 0.154, reversing most of last run's cut, for
# reasons that are the exact mirror images of the reasons last run gave for cutting it:
#   * the STATIONARITY ASSUMPTION IS BACK.  Last run the vintage lag was ZERO and half of
#     the previous 0.165 was released for it.  The lag is FIVE days again, so the ratio
#     measured at 2026-11-24 has to be carried to a 2026-11-29 anchor;
#   * CONVERGENCE DETERIORATED on the two diagnostics that were cited for the cut: the
#     joint fit's lowest bulk ESS fell 94 -> 60 and its lowest tail ESS 127 -> 92, both
#     now BELOW the 100 threshold, and the page itself now says the joint fit "passes the
#     convergence checks with warnings".  Against that, divergent transitions fell 1 -> 0
#     and the worst R-hat is essentially unchanged (1.02 -> 1.022);
#   * the LEVEL-SHIFT reading is further CONFIRMED, which is the one reason not to widen
#     further.  Nine vintages: 2.242 -> 2.204 -> 2.226 -> 2.250 -> 2.027 -> 2.071 ->
#     1.977 -> 2.056 -> 2.051.  The last five sit around ~2.04 with a log-sd of ~0.019,
#     so the late-October shift from ~2.23 looks like a level, not a drift.
#   NOT released either: X1's own limitations page (re-read 2026-12-01) still says "every
#   estimate is a model-based extrapolation under strong assumptions, not a measurement",
#   that most quantities "rest on weakly-informed priors, often from other outbreaks" and
#   "their posteriors largely track those priors", and that the testing fraction and
#   specimens per suspect are "each one value over the window" although "ascertainment
#   probably rose".
#   Total: sqrt(0.2241^2 + 0.154^2) = 0.2719.
D6_MULT_LOGSD = 0.272
# TARGET ALIGNMENT.  X1's ratio is (confirmed BY the cut-off) / (infections to date); this
# task's target is (EVER confirmed) / (true cases with ONSET by the anchor).  Two
# corrections, both raising the ratio:
#   (i)  cases already onset but not yet confirmed will still be confirmed -- the evidence
#        script puts the in-transit pool at 3.9% (7 d), 5.5% (10 d) or 7.8% (14 d) of the
#        confirmed total at the anchor confirmation rate of 68.6/day;
#   (ii) X1's "infections to date" includes people infected but not yet symptomatic, which
#        this task's onset-based denominator excludes: ~2.5-3.5% at a ~7-day incubation.
# Combined (1+0.039..0.078)/(1-0.025..0.035) = 1.066-1.117, midpoint 1.092; HELD at 1.09
# and truncated to [1.00, 1.20].  Because the vintage lag is FIVE days again, this is once
# more a definitional translation PLUS a stationarity assumption; the latter is priced in
# D6_MULT_LOGSD above, not here.
# NOTE this is the one place where the late-reporting task's object (the backfill pool)
# enters this one, and only to translate an external quantity.
D6_TRANSIT_ADJ_MEAN, D6_TRANSIT_ADJ_SD = 1.09, 0.05
D6_TRANSIT_ADJ_LO, D6_TRANSIT_ADJ_HI = 1.00, 1.20

# --- combination ---------------------------------------------------------------------
# Weights 0.26/0.17/0.17/0.15/0.25 -> 0.27 D1 / 0.17 D1b / 0.17 D4 / 0.15 D5 / 0.24 D6.
#   D6 is LOWERED 0.25 -> 0.24, giving back exactly the +0.01 last run granted it.  Last
#   run's two stated grounds were that its vintage lag had fallen to ZERO and that its
#   joint-fit convergence had improved on every diagnostic.  BOTH have reversed: the lag
#   is 5 days again and the bulk/tail ESS have fallen below the 100 threshold.  The move
#   is symmetric with last run's and is taken for the same reasons in reverse, not for the
#   direction the multiplier moved (which is, in fact, almost nil: 2.0558 -> 2.0508).
#   The 0.01 goes back to D1, the cumulative CFR-ratio route.
#   D1b, D4 and D5 are held.  D1b's window grid RE-CUT this run and now starts at
#   2026-05-18, covering 12 353 of the 12 366 cumulative cases (99.9%) against 95.9% last
#   run: the OMISSION bias that uncertainty #12 carried last run is essentially GONE.  In
#   its place the FIRST window clips again (p_obs,w = 0.2793 < p_bench, 795 cases = 6.4%
#   of the total), which assigns the UPPER bound rho_c,w = rho_d to the outbreak's
#   least-ascertained phase.  The residual bias is therefore still UP, but it is now
#   explicit and bounded rather than an omission; uncertainty #12 is restated accordingly.
W_D1, W_D1B, W_D4, W_D5, W_D6 = 0.27, 0.17, 0.17, 0.15, 0.24

# --- structural shock on rho_c -------------------------------------------------------
# PRIOR 0.177, held for three consecutive runs.  CUT to 0.173 -- the first move this
# parameter has made since 2026-11-03, and it is small on purpose.
#   NARROWING, and this is why the hold ends:
#     * THE DEMONSTRATED BLIND SPOT IS CLOSED AND TESTED.  Last run held 0.177 expressly
#       because this build had been shown to miss a published WHO DON for three
#       consecutive runs, and "the right response to a demonstrated blind spot is not a
#       tighter interval".  The remedy -- probing DON ITEM URLs directly instead of
#       trusting the listing page -- has now been RUN (evidence s.15): DON626..630 return
#       HTTP 200 and DON631..638 return 404.  The absence of a newer DON is a VERIFIED
#       fact this week rather than an assumption.
#     * THE CENSUS QUESTION IS SETTLED IN THE DIRECTION THAT REDUCES RISK.  Last run's
#       uncertainty #4 was that the isolation-census surge might be an unresolved backlog
#       ending in alerts never confirmed, in which case leg B was too high and rho_c
#       overstated.  The census drained 46% instead of accumulating.
#     * F_CONTACT_ROUTE, thirteen weeks stale, is independently re-measured (WHO RRA v5).
#     * Provenance: a third zero-gap week, a seventh clean retrospective validation, a
#       second consecutive four-column ECDC match, provincial splits that sum exactly to
#       the ledger row, and 23 days without a mirror-vs-scrape conflict.
#   WIDENING, and why the cut stops at 0.004:
#     * S9 (medRxiv 2026.07.28.26359162v2) puts a number on ZONE-LEVEL ascertainment
#       heterogeneity for the first time -- Nord-Kivu zones have higher adjusted odds of a
#       reported death than Ituri zones, OR 1.46 (95% CrI 0.99-2.14), consistent with a
#       ~1.25-fold difference in the death-to-case ascertainment ratio -- and concludes
#       that "zone-level ratios are not yet interpretable as fatality".  A cumulative
#       national ascertainment estimate is being read across a system whose composition is
#       changing (Ituri 68.8% -> 67.71% of cumulative cases).
#     * WHO RRA v5: "more than 80% of newly reported infections continue to be detected
#       outside known contact lists" -- detection is overwhelmingly reactive.
#     * 94 WHO-verified attacks on health care; the PHEIC maintained on 2026-11-25.
#     * The left-hand funnel is dark for 119-143 days and S1's alert indicators are
#       fourteen weeks old; D6's vintage lag is back to five days; D1b's first window
#       clips again.
RHO_C_SHOCK_SD = 0.173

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


def weighted_s(w, s_625, s_630):
    """Death-weighted CUMULATIVE out-of-treatment-centre share of CONFIRMED deaths.

    `w` is the dict of segment weights from the evidence script -- confirmed-death
    increments read off the repository.  The SHARES are the five external measurements
    (two of them new this run, one of those deconvolved) and the two named interpolation
    judgements declared in the PARAMETERS block.
    Returns (s, table) where table lists (label, weight, share) for the write-up.
    """
    s_pre = S_SHARE_S1 + S_EARLY_UPLIFT
    s_gap = 0.5 * (s_pre + S_SHARE_DON619)          # S_GAP_RULE == "midpoint"
    segs = [("start..2026-08-21 (S1 + early uplift)", w["pre_s1"], s_pre),
            ("2026-08-22..2026-09-24 (interpolated)", w["gap"], s_gap),
            ("2026-09-25..2026-10-06 (DON619)", w["don619"], S_SHARE_DON619),
            ("2026-10-07..2026-10-20 (DON622)", w["don622"], S_SHARE_DON622),
            ("2026-10-21..2026-11-03 (DON625, NEW)", w["don625"], s_625),
            ("2026-11-04..2026-11-17 (DON630 resid., NEW)", w["don630"], s_630),
            ("2026-11-18..anchor (carries DON630)", w["tail"], s_630)]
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
        "ev", os.path.join(HERE, "underreporting_evidence_2026-12-01.py"))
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
    print(f"previous run's anchor row (2026-11-20) revised? "
          f"{E['prior_anchor_revised'] or 'no column changed'}   "
          f"all previous anchors stable: {E['prior_anchors_stable']}")
    print(f"DON619/622 denominators exact: {E['don_walk_exact']}; DON625/630 within 3 "
          f"deaths: {E['don_walk_near']}   unmeasured share of s: "
          f"{100 * E['s_unmeasured_frac']:.1f}% (was 22.9%)   derived share: "
          f"{100 * E['s_derived_frac']:.1f}%   newest measured share "
          f"{E['don_staleness_days']} d stale (was 3 d)   newest BDBV DON: "
          f"DON{E['newest_bdbv_don']}; DON{E['first_absent_don']}+ VERIFIED absent")
    print(f"carried-forward rule, scored a week ago: carried "
          f"{E['prior_carried_share']:.5f} vs measured "
          f"{E['prior_tail_measured_share']:.5f} over {E['prior_tail_deaths']:.0f} "
          f"deaths  -> error {E['prior_tail_measured_share'] - E['prior_carried_share']:+.5f}"
          f"   (applied again here to a {E['tail_days']}-day tail)")
    print(f"2026-10-30 harmonisation gap = {E['anomaly_1030']['harmonisation_gap']:.0f} "
          f"(= ECDC's stated 314: {E['anomaly_1030']['equals_ecdc_314']}); repeated: "
          f"{E['anomaly_1030']['repeated']}")
    print(f"external rows matching the repository exactly: ECDC 2026-11-24 "
          f"{E['ecdc_agree']}, WHO DON630 2026-11-17 {E['don630_agree']}, X1 denominator "
          f"at {E['x1_cutoff']} {E['x1_denominator_matches']} (vintage lag "
          f"{E['x1_vintage_lag_days']} d)   provincial splits sum to the ledger row: "
          f"{E['prov_split_consistent']}   Ituri case share "
          f"{100 * E['ituri_case_share']:.2f}% (68.8% last run)")
    print(f"ECDC contact follow-up, eleven readings "
          f"{[f'{100 * v:.1f}%' for _, v in E['contact_fu']]}")
    print(f"   dip z-score {E['dip_z']:+.2f}   robust level "
          f"{100 * E['contact_fu_now']:.2f}%   ratio {E['contact_fu_ratio']:.5f}")
    print(f"security: contacts lost / national contact pool = "
          f"{E['security_contacts_lost_frac']:.5f}")
    print(f"isolation census at the anchor {E['iso_recent'][-1]:.0f} (peak "
          f"{E['iso_peak']:.0f}); funnel ratio {E['funnel_anchor']:.2f} d (31.96 d last "
          f"run) -- the surge DRAINED {100 * E['iso_drawdown']:.0f}%, so last run's "
          f"assignment to DELAY is SCORED and the pessimistic reading is excluded "
          f"(evidence s.14)")
    print(f"F_CONTACT_ROUTE re-measured by WHO RRA v5: <= "
          f"{E['f_contact_route_remeasured']:.2f}, {E['f_contact_route_staleness_days']} d "
          f"stale (was 92 d);  WHO-verified attacks on health care: "
          f"{E['who_verified_attacks']}")
    print("=" * 78)

    # ------------------------------------------------- rho_d leg 1 arithmetic, printed
    S_OUT_ETU, s_table = weighted_s(E["s_weights"], E["s_625"], E["s_630_resid"])
    print("\nrho_d LEG 1 ARITHMETIC (confirmed / known deaths)")
    print("    death-weighted CUMULATIVE out-of-treatment-centre share of CONFIRMED "
          "deaths, on FIVE measured segments (no new DON this run):")
    for lbl, w, sh in s_table:
        print(f"       {lbl:44s} deaths {w:7.0f}  x share {sh:.5f}  = {w * sh:9.1f}")
    print(f"       {'TOTAL':44s} deaths "
          f"{sum(x[1] for x in s_table):7.0f}  -> s = {S_OUT_ETU:.5f}"
          f"   [prior run s = 0.63953]")
    ck_mech, a_share = conf_known_from_s_q(S_OUT_ETU, Q_OUT_ETU_CONF)
    ck_blend = (CONF_KNOWN_BLEND_W * ck_mech
                + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE)
    CONF_KNOWN_MEAN = round(ck_blend - CONF_KNOWN_SHADE, 3)
    print(f"    q (P(known out-of-centre death EVER confirmed))       = "
          f"{Q_OUT_ETU_CONF:.3f}")
    print(f"    => a (treatment-centre share of KNOWN deaths)         = {a_share:.5f}")
    print(f"    => confirmed/known (mechanistic)                      = {ck_mech:.5f}")
    print(f"    blended {CONF_KNOWN_BLEND_W:.2f}/{1 - CONF_KNOWN_BLEND_W:.2f} with the "
          f"mature-response analogue {CONF_KNOWN_ANALOGUE:.3f} = {ck_blend:.5f}")
    print(f"    published centre (blend - {CONF_KNOWN_SHADE:.3f})      = "
          f"{CONF_KNOWN_MEAN:.3f}   [prior run 0.844]   sd {CONF_KNOWN_SD:.3f} "
          f"[prior 0.071 -- part of last run's cut handed back as the tail grew]")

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
          f"[last run 0.94220]")
    print(f"    share of cases detected via the contact route (X3)      = "
          f"{F_CONTACT_ROUTE:.2f}")
    print(f"    share of the loss recovered because the target is EVER  = "
          f"{EVER_RECOVERY:.2f}")
    print(f"    => follow-up multiplier 1 - (1-{EVER_RECOVERY:.2f})*"
          f"{F_CONTACT_ROUTE:.2f}*(1-{fu_ratio:.5f}) = {lega_fu_mult:.5f}")
    print(f"    NEW security term: contacts lost at Cantine-Aloya / national contact "
          f"pool = {frac_lost:.5f}")
    print(f"    => security multiplier  1 - (1-{EVER_RECOVERY:.2f})*"
          f"{F_CONTACT_ROUTE:.2f}*{frac_lost:.5f} = {lega_sec_mult:.5f}")
    print(f"    => leg A mean {D5_LEGA_PRIOR_MEAN:.3f} x {lega_fu_mult:.5f} x "
          f"{lega_sec_mult:.5f} = {D5_LEGA_MEAN:.3f}   [prior run 0.743]   sd "
          f"{D5_LEGA_SD:.3f} [prior 0.120]")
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
    print(f"    windows CLIPPED this run: {nclip}  (0 last run; 1 in every run from "
          f"2026-09-22 to 2026-11-17)")
    print(f"    harmonic recombination (clipped)   = {W_wt.sum() / inv0:.4f}")
    print(f"    harmonic recombination (unclipped) = {W_wt.sum() / inv_nc:.4f}")
    print(f"    cumulative form (D1)               = {P_BENCH_MEAN / p_obs_c:.4f}")
    print(f"    => D1b is {100 * (1 - (W_wt.sum() / inv0) / (P_BENCH_MEAN / p_obs_c)):.1f}%"
          f" below D1.")
    print(f"    cases covered by the window grid: {W_wt.sum():.0f} of {aC:.0f} "
          f"({100 * W_wt.sum() / aC:.1f}%), against 95.9% last run -- only "
          f"{aC - W_wt.sum():.0f} cases are now dropped, so the OMISSION bias that "
          f"uncertainty #12 carried last run is essentially gone.  In its place the FIRST "
          f"window ({W_wt[0]:.0f} cases = {100 * W_wt[0] / aC:.1f}% of the total, "
          f"p_obs,w = {W_pobs[0]:.4f} < p_bench) CLIPS, which assigns the UPPER bound "
          f"rho_c,w = rho_d to the outbreak's least-ascertained phase: the residual bias "
          f"is still UP, but it is now explicit and bounded (uncertainty #12 restated).")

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
    print(f"\nD6: multiplier median {D6_MULT_MED:.4f}x [prior vintage 2.0558x], log-sd "
          f"{D6_MULT_LOGSD:.3f} [prior 0.258] = sqrt({D6_X1_IMPLIED_LOGSD:.4f}^2 + "
          f"0.154^2); implied 90% multiplier range "
          f"{D6_MULT_MED * np.exp(-1.645 * D6_MULT_LOGSD):.2f}-"
          f"{D6_MULT_MED * np.exp(1.645 * D6_MULT_LOGSD):.2f}x")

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
    print(f"    absolute 90% width: cases {qc[18] - qc[0]:.3f}   "
          f"deaths {qd[18] - qd[0]:.3f}")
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
              f"{'   <- X1 structural CFR/infection median' if abs(v - 0.518) < 1e-9 else ''}")
    print("  p_obs ->  rho_c")
    for v in (0.460, 0.475, 0.4918, 0.4974, 0.5010, 0.5019, 0.5108, 0.5152, 0.540):
        print(f"    {v:.4f}  {rerun(p_obs=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - p_obs_c) < 1e-4 else ''}"
              f"{'   <- last run' if abs(v - 0.5010) < 1e-9 else ''}"
              f"{'   <- crude (undelay-adjusted)' if abs(v - 0.4918) < 1e-9 else ''}")
    print("  D6 multiplier (infections / confirmed) ->  rho_c")
    for m in (1.4, 1.4332, 1.8, 2.0558, D6_MULT_MED, 2.25, 2.9958, 3.5, 4.0):
        print(f"    {m:.4f}x  "
              f"{rerun(d6=np.clip(D6_TRANSIT_ADJ_MEAN / m, 1e-6, 1.0 - 1e-9) * np.ones(N))[0]:.3f}"
              f"{'   <- applied median' if abs(m - D6_MULT_MED) < 1e-3 else ''}"
              f"{'   <- last run' if abs(m - 2.0558) < 1e-9 else ''}"
              f"{'   <- IHR EC 2026-08-28 three- to four-fold' if m in (3.5, 4.0) else ''}")
    print("  D4 mean ->  rho_c")
    for v in (0.50, 0.55, 0.608, 0.70, 0.79, 0.85):
        print(f"    {v:.3f}  {rerun(d4=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - D4_MEAN) < 1e-9 else ''}")
    print("  D5 leg A mean (the contact-follow-up / security lever) ->  rho_c")
    for v in sorted({0.550, 0.650, round(D5_LEGA_PRIOR_MEAN * fu_ratio, 4), 0.735,
                     0.743, D5_LEGA_MEAN, 0.750, 0.800}):
        d5v = np.full(N, v) * beta_from_mean_sd(D5_LEGB_MEAN, D5_LEGB_SD, N)
        print(f"    {v:.4f}  {rerun(d5=d5v)[0]:.3f}"
              f"{'   <- applied' if abs(v - D5_LEGA_MEAN) < 1e-9 else ''}"
              f"{'   <- indicator at face value' if abs(v - round(D5_LEGA_PRIOR_MEAN * fu_ratio, 4)) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(v - 0.743) < 1e-9 else ''}"
              f"{'   <- pre-dip anchor' if abs(v - 0.750) < 1e-9 else ''}")
    print("  D6 weight ->  rho_c")
    for wd6 in (0.0, 0.12, 0.24, 0.25, 0.35, 0.50):
        rest = 1.0 - wd6
        base = np.array([W_D1, W_D1B, W_D4, W_D5], float)
        base = base / base.sum() * rest
        print(f"    {wd6:.2f}  {rerun(w=(base[0], base[1], base[2], base[3], wd6))[0]:.3f}"
              f"{'   <- applied' if abs(wd6 - W_D6) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(wd6 - 0.25) < 1e-9 else ''}")
    print("  s (cumulative out-of-centre share of confirmed deaths) -> conf/known -> rho_d")
    for s_ in (0.59, 0.605, 0.6206, round(S_OUT_ETU, 5), 0.63953, 0.65, 0.669, 0.70,
               0.75):
        v, _ = conf_known_from_s_q(s_, Q_OUT_ETU_CONF)
        bl = round(CONF_KNOWN_BLEND_W * v + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE
                   - CONF_KNOWN_SHADE, 3)
        print(f"    s={s_:.5f} -> conf/known {bl:.3f} -> rho_d "
              f"{rerun(conf_known=np.full(N, bl))[1]:.3f}"
              f"{'   <- applied' if abs(s_ - round(S_OUT_ETU, 5)) < 1e-9 else ''}")
    print("  confirmed/known ->  rho_d")
    for v in (0.800, 0.820, 0.835, 0.844, 0.878, 0.930):
        print(f"    {v:.3f}  {rerun(conf_known=np.full(N, v))[1]:.3f}"
              f"{'   <- applied' if abs(v - CONF_KNOWN_MEAN) < 1e-9 else ''}")
    print("  known/true ->  rho_d")
    for v in (0.760, 0.800, 0.835, 0.837, 0.880, 0.896, 0.910):
        print(f"    {v:.3f}  {rerun(known_true=np.full(N, v))[1]:.3f}"
              f"{'   <- applied' if abs(v - KNOWN_TRUE_MEAN) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(v - 0.837) < 1e-9 else ''}"
              f"{'   <- X1 death_ascertainment 30% midpoint' if abs(v - 0.896) < 1e-9 else ''}")
    print("  CONF_KNOWN_SD (this run's one interval move on the death side) -> rho_d 90%")
    for v in (0.071, 0.074, 0.078):
        rd = np.clip(expit(logit(np.clip(
            beta_from_mean_sd(CONF_KNOWN_MEAN, v, N) * known_true, 1e-6, 1 - 1e-6))
            + rng.normal(0.0, RHO_D_SHOCK_SD, N)), 1e-6, RHO_MAX)
        q = qline(rd)
        print(f"    {v:.3f}  median {q[9]:.3f}  90% [{q[0]:.3f},{q[18]:.3f}]  "
              f"width {q[18] - q[0]:.3f}"
              f"{'   <- applied' if abs(v - CONF_KNOWN_SD) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(v - 0.071) < 1e-9 else ''}")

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
