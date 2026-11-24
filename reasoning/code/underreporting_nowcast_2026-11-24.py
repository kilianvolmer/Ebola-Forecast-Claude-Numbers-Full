#!/usr/bin/env python3
"""
PRESENT-STATE UNDERREPORTING (ascertainment) NOWCAST -- DR Congo, 2026 Bundibugyo EVD.
forecast_date 2026-11-24   |   anchor_date 2026-11-20   |   country: DRC only.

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
`underreporting_evidence_2026-11-24.py`.  Nothing about this outbreak's case or death
counts is hard-coded or taken from the web.  Every EXTERNAL number below is a benchmark,
a surveillance-performance indicator, a composition SHARE, a CONTACT-pool share, or an
external MODEL-BASED ASCERTAINMENT ESTIMATE, each cited inline and, with URL and fetch
date, in reasoning/2026-11-24_underreporting-full.md.

Every judgement call is a NAMED CONSTANT in the PARAMETERS block, with its evidence and
the direction each piece of evidence pushed it.

THE HEADLINE OF THIS RUN.  Every run since 2026-10-27 recorded "no new WHO DON" and
WIDENED the confirmed/known leg for it.  That premise was FALSE: WHO DON 2026-DON625 was
published on 2026-11-06, ten days before the previous run's cutoff, and carries a
death-location split.  DON630 (2026-11-20) carries another.  The cumulative out-of-centre
share `s` is therefore rebuilt on FIVE measured segments instead of three, the unmeasured
share of `s` falls 37.9% -> 22.9%, and -- the part that matters -- the share the previous
run had to GUESS over 2026-10-21 .. 2026-11-14 (0.63693, carried from DON622) is now
measured at 0.63921, an error of +0.0023.  The construction was right; the uncertainty
attached to it was too wide.  CONF_KNOWN_SD is cut accordingly, by more than it has ever
moved before.
"""

import csv
import datetime as dt
import importlib.util
import os

import numpy as np

SEED = 20261124
N = 400_000
rng = np.random.default_rng(SEED)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
FORECAST_DATE = "2026-11-24"
COUNTRY = "DRC"
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")

# ========================================================================== PARAMETERS
# "PRIOR" = the value published by the 2026-11-17 run.

# --- p_obs: delay-adjusted CFR among ASCERTAINED cases ------------------------------
# CENTRE is computed from the repository, not set here (0.5010 this run, 0.5003 last).
# Only its logit spread is a judgement.
# PRIOR 0.180.  HELD at 0.180 -- the net of two opposing moves that cancel.
#   (-) narrowing: the mirror frontier is again AT the anchor (frontier gap ZERO for a
#       SECOND consecutive week), no scrape row exists at or beyond it and the standing
#       insp_fallback entry (2026-11-20) again supplied an EMPTY values dict.  The joint
#       deaths+recoveries Poisson MLE agrees to FOUR decimals for a SIXTH consecutive run
#       (0.5010 vs 0.5010) at kappa_hat 0.5884.  The expanding window over the last seven
#       readings spans 0.0016 again (0.4998-0.5014).  X1's independently computed
#       delay-corrected CONFIRMED-case CFR moved 47.4% -> 47.8% (90% CrI 44.7-51.1),
#       i.e. CLOSER to this estimator: the gap narrowed 2.6 pp -> 2.3 pp.
#   (+) widening: the free-delay back-calculation span WIDENED, 0.501-0.524 (0.023)
#       against 0.499-0.519 (0.020), with the 4-week window reading 0.524; and the
#       delay-pmf battery still spans 0.4964-0.5147.
#   Two narrowing considerations and one widening one of comparable size: HELD.
P_OBS_LOGIT_SD = 0.180

# --- p_bench: BDBV CFR under COMPLETE ascertainment ---------------------------------
# PRIOR mean 0.370, sd 0.082.  BOTH HELD for an eighth run.
# A targeted search on 2026-11-24 again found no new BDBV CFR study, no serosurvey and no
# capture-recapture analysis for this outbreak.  The mean rests on B3g (de Padua &
# Akhmetzhanov, EID 2026;32(10)), the only ascertainment-ADJUSTED BDBV CFR: 0.314 (95% CrI
# 0.218-0.428) pre-intervention, 0.251 post, with ~15% of cases under-ascertained, which
# pools the two primary BDBV investigations at (39+34)/((116+62)/0.85) = 0.349 rather than
# their uncorrected 73/178 = 0.410; held up from there by B3c's in-ETC 0.50 at Isiro and
# B3f's +3.8 pp/day diagnostic-delay coefficient, and kept near the case-weighted pool
# rather than the outbreak-level meta-analytic pools (B3d 0.328, B3e 0.34, B3f 0.248).
# X1's structural CFR per INFECTION reads 51.8% (90% CrI 40.3-63.5%, 30% 0.49-0.54) at
# this vintage, against 52.2% (41.1-63.4) last -- i.e. it STILL implies essentially no CFR
# excess at all.  It is still not adopted, because X1's own limitations page (re-read
# 2026-11-24) says the case-fatality ratio "rest[s] on weakly-informed priors, often from
# other outbreaks", that posteriors "largely track those priors", and that "every estimate
# is a model-based extrapolation under strong assumptions, not a measurement".
# Carried as uncertainty #1.
P_BENCH_MEAN, P_BENCH_SD = 0.370, 0.082

# --- rho_d leg 1: confirmed / KNOWN deaths (Gibbons "underreporting") ---------------
# PRIOR 0.844 (sd 0.078).  CENTRE HELD at 0.844 (it is re-derived, not asserted); sd
# CUT HARD to 0.071 -- the largest move this parameter has ever taken.
#
# Structure (unchanged): deaths inside a treatment centre are confirmed by construction,
# so with s = the share of CONFIRMED deaths occurring OUTSIDE a treatment centre, a = the
# treatment-centre share of KNOWN deaths and q = P(a known out-of-centre death is EVER
# confirmed),
#     (1-a)q / (a + (1-a)q) = s   =>   a = q(1-s) / (s + q(1-s)),
#     confirmed/known = a + (1-a)q.
#
# `s` is a CONFIRMED-DEATH-WEIGHTED CUMULATIVE average whose WEIGHTS come from the
# repository (evidence section 9) and whose SHARES are now FIVE external measurements
# (S1, DON619, DON622, DON625, DON630) plus two named interpolation judgements.
S_SHARE_S1 = 0.59           # MMWR S1 indicator, as of 2026-08-21 (measured)
S_SHARE_DON619 = 264 / 372  # = 0.70968  (measured; denominator cross-walked EXACTLY)
S_SHARE_DON622 = 307 / 482  # = 0.63693  (measured; denominator cross-walked EXACTLY)
# DON625 and DON630 are NEW this run.  Their shares are rebased by the evidence script
# onto the LEDGER's own increments (511 and 718 deaths against the reports' stated 512 and
# 720), so weight and share share a denominator; DON630's window OVERLAPS DON625's and is
# DECONVOLVED there.  The resulting shares are 0.65558 (2026-10-21..11-03, measured) and
# 0.61661 (2026-11-04..11-17, derived).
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
S_EARLY_UPLIFT = 0.03       # applied to the pre-2026-08-22 segment only
# The 2026-08-22 .. 2026-09-24 segment has NO measurement; it is interpolated as the
# midpoint of the segment before it and DON619 after it.
S_GAP_RULE = "midpoint"
# The 2026-11-18 .. anchor tail (97 deaths, 1.7% of the cumulative total, THREE days) has
# no measurement; it carries the DON630 residual, the nearest.  Last run the equivalent
# tail was 881 deaths over 25 days.
S_TAIL_RULE = "carries the DON630 residual share"
# q = 0.77: S1's measured 72% of validated alerts laboratory-tested, shaded UP by 0.05
# because the target here is EVER confirmed (an alert untested on the day may be tested
# later, and fatal alerts attract post-mortem swabbing), and shaded DOWN from anything
# higher by S1's 49% SDB-team coverage and B13's 1.73x insecurity odds of an unsuccessful
# burial.  HELD, and now THIRTEEN weeks stale.  The WHO DG's 2026-11-17 remark that "at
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
# PRIOR sd 0.078.  CUT to 0.071 -- a -0.007 move, against weekly moves of +-0.001 to
# +-0.003 in every previous run.  Three named components, each pointing the same way:
#   (-0.004) COVERAGE.  The share of cumulative confirmed deaths in UNMEASURED segments
#       fell 37.9% -> 22.9% (1324 of 5775) because TWO measured windows arrived at once.
#       The three previous runs each widened this leg by +0.001-0.002 for exactly the
#       opposite reason; the whole of that accumulated widening is now released, and then
#       some, because the coverage is better than it was when the widening began.
#   (-0.002) STALENESS.  The newest MEASURED share is 3 days stale at the anchor, against
#       25 days last run.
#   (-0.001) VALIDATION.  Evidence section 9b scores the share the previous run had to
#       GUESS: it carried DON622's 0.63693 across 881 deaths (2026-10-21..11-14); the two
#       new reports now measure that same ground at 0.63921, an error of +0.0023, i.e.
#       0.36% relative.  The carried-forward rule has been tested once and held.
#   NOT released, which is why the cut stops at 0.071 rather than going further:
#       q = 0.77 remains a shaded judgement and is now THIRTEEN weeks unmeasured (it is
#       the single largest contributor to this leg's spread); S_EARLY_UPLIFT is a
#       judgement applied to 2606 deaths, 45% of the whole weight, and this run found an
#       unverified secondary attribution pointing the other way (uncertainty #5); ECDC
#       still states that DRC case and death data are "under continuous review and
#       harmonisation"; and the two new DON denominators are off the ledger's own
#       increments by 1 and 2 deaths, so even the measured shares are not exact.
CONF_KNOWN_SD = 0.071

# --- rho_d leg 2: KNOWN / TRUE deaths (Gibbons "under-ascertainment") ---------------
# PRIOR 0.840 (sd 0.084).  MEAN CUT to 0.837; sd HELD at 0.084.
# Deaths that never generate any alert at all.  The net of a new, concrete DOWNWARD signal
# against two mild UPWARD ones:
#   1. DOWN (-0.004), and this is the week's main new qualitative evidence.  The WHO
#      Director-General's opening remarks to the THIRD IHR Emergency Committee
#      (2026-11-17) escalate the security picture in terms no previous source used:
#      "Insecurity is now one of the greatest obstacles to the response"; an attack on
#      Cantine-Aloya "killed 66 civilians, including three health workers", health
#      facilities were "looted and burned", and "more than 1000 contacts were lost to
#      follow-up"; two weeks earlier a nurse was killed in Tshopo.  "These incidents
#      restrict humanitarian access … the virus can freely move while the response is
#      restricted."  B13 quantifies the burial consequence: insecurity raises the odds of
#      an UNSUCCESSFUL burial 1.73x (1.47-2.03).  A death in a zone the response cannot
#      enter is the paradigm case of a death that never generates an alert.
#      DON630 adds the provincial contact-follow-up spread -- Sud-Ubangi 63%, Tshopo 68%,
#      Nord-Kivu 77% against Ituri 86% -- and Nord-Kivu is the province growing fastest,
#      so the diffusion is INTO the worst-followed ground.  Ituri's share of cumulative
#      confirmed cases fell again, 69.1% -> 68.8% (ECDC 2026-11-19).
#   2. UP (+0.0005).  X1's `death_confirmation` eased UP, 30% 0.356-0.443 -> 0.36-0.45,
#      ENDING three consecutive downward vintages -- one of the two signals that justified
#      the 2026-11-10 cut has now reversed as well.  `death_ascertainment` is flat
#      (0.879-0.916 -> 0.878-0.914); it still sits ABOVE this build and is still NOT an
#      input.
#   3. UP (+0.0005).  The measured out-of-centre share of confirmed deaths FELL across the
#      two newest windows (0.6556 -> 0.6166): more of the people who die are dying inside
#      the formal system, which is a detection improvement at the same margin.
#   Held up structurally, as before, by X3's "Deaths are considered a more reliable
#   indicator of epidemic growth, given higher relative ascertainment of fatal outcomes",
#   and by the fact that ~62-71% of CONFIRMED deaths are community deaths, which proves
#   community deaths reach and pass through the system at scale rather than vanishing.
#   Net -0.003.  There is still NO direct measurement of this quantity, so the sd stays
#   the widest in the build.
KNOWN_TRUE_MEAN, KNOWN_TRUE_SD = 0.837, 0.084

# --- structural shock on rho_d -------------------------------------------------------
# PRIOR 0.097.  NARROWED to 0.095 -- the provenance of the COUNTS is now corroborated by
# three independent external sources on three different ledger rows:
#     * the mirror frontier is 2026-11-20 = THE ANCHOR, a ZERO-day gap for a SECOND
#       consecutive week; no scrape row exists at or beyond the frontier; the standing
#       insp_fallback entry (2026-11-20, from the SitRep n.190 grid) again supplied an
#       EMPTY values dict, so no scrape value enters this run's series at all;
#     * the 2026-11-17 run's anchor row (2026-11-14) is UNCHANGED in all four columns
#       (11376 / 5568 / 3083 / 1681) -- a SIXTH consecutive clean retrospective
#       validation -- and so are 2026-10-31 and 2026-11-07;
#     * ECDC's 2026-11-19 update states 11 504 / 5 630 / 1 743 / 3 142 "data up until
#       16 November": all FOUR columns of the repository's 2026-11-16 row;
#     * WHO DON630 states 11 613 / 5 678 / 3 148 as of 2026-11-17: all THREE of the
#       repository's 2026-11-17 row -- a WHO primary source matching the ledger
#       row-for-row for the first time in this series;
#     * X1's stated confirmed denominator, 11 762, is EXACTLY the anchor row, and its
#       cut-off IS the anchor date;
#     * NO new mirror-vs-scrape conflict since 2026-11-06 -- a second silent fortnight.
#   WIDENING: ECDC still repeats that DRC case and death data are "under continuous review
#     and harmonisation".  That is a standing property of this ledger rather than a
#     resolved event, and it is why the cut is 0.002 rather than larger.
RHO_D_SHOCK_SD = 0.095

# --- D4: external analogue prior on the EVD CASE reporting rate ---------------------
# MEAN HELD at Beta(0.608, 0.133) for a THIRTEENTH run; weight HELD at 0.17.
# D4 is by construction an EXTERNAL analogue, quasi-independent of this outbreak's own
# data, and nothing external to this outbreak changed this week.  Anchors: Gignoux
# capture-recapture 0.26 (0.34 on the union of lists); CDC/Meltzer 0.40; B6's Sierra Leone
# districts 0.27-0.68 in Oct 2014 rising to >=0.83 by Mar 2015; Scarpino 0.83; B12's
# DRC-specific 0.68-0.96; B9's 6% unrecognised symptomatic EVD; B3g's species-matched 0.85
# (95% CrI 0.68-0.97) with a serosurvey cross-check at 0.79.  B6's "maturing response"
# premise, which is the main reason the mean sits as high as 0.608, is pulled BOTH ways
# this week -- more than two dozen laboratories against two at the outset, versus
# insecurity now "one of the greatest obstacles" -- and both of those are THIS outbreak's
# evidence, which belongs in D5, not here.  Mean and weight both held.
D4_MEAN, D4_SD = 0.608, 0.133

# --- D5: this outbreak's own surveillance funnel (two Gibbons legs) -----------------
# leg A = P(a true symptomatic BDBV case ever becomes a validated alert / reaches care).
# PRIOR Beta(0.746, 0.120).  LOWERED to Beta(0.743, 0.120) by the SAME established
# contact-follow-up formula plus ONE new, named, published-share-based security term.
# ECDC publishes "% of identified case contacts under follow-up in the affected
# provinces" -- the SAME indicator, same source, now TEN consecutive readings:
#     2026-10-30 87.2   2026-11-03 84.0   2026-11-05 83.9   2026-11-06 82.7
#     2026-11-09 69.8   2026-11-11 79.7   2026-11-12 85.5   2026-11-13 80.9
#     2026-11-16 83.1   2026-11-19 81.6
# The 69.8% still sits 5.79 sd below the mean of the other NINE (83.2%, sd 2.3 pp).  The
# robust level is the mean of the FIVE post-dip readings, 82.16% (82.30% on four last
# run).  WHO's separately defined "proportion of contacts seen daily over the previous
# 14 days" independently reads 81% at DON630, corroborating the level.
CONTACT_FU_PREV = 0.872    # ECDC 2026-10-30, the reading the ORIGINAL leg-A mean was set on
CONTACT_FU_RULE = "mean of the five readings published after the 2026-11-09 outlier"
# X3 (IHR Emergency Committee, 2026-08-28): "only approximately 20% of BVD cases being
# identified through the follow up of listed contacts".  So contact follow-up is the
# detection route for about a fifth of cases; degrading it cannot degrade the other
# four-fifths.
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
APPLY_SECURITY_TERM = True
# sd HELD at the widened 0.120.  The indicator has stabilised in an 81.6-85.5 band across
# five post-dip readings, which argues for narrowing; against that, DON630 now publishes
# the PROVINCIAL spread behind the national figure (63% to 100%), which is dispersion the
# national series hides entirely, and the security regime has visibly worsened.  Held.
D5_LEGA_SD = 0.120
# leg B = P(ever confirmed | validated alert).  MEAN HELD at 0.78; sd HELD at 0.078.
# Anchored on S1's measured 72% of validated alerts laboratory-tested, shaded up because
# the target is EVER reported, shaded down because a test performed is not a result
# entering the national confirmed column and only 83% of alerts are investigated within
# 24 h.  S1 is now THIRTEEN weeks old.
# THE CENSUS GETS A DIRECTION THIS RUN, as the 2026-11-17 uncertainty #4 required.  The
# isolation census has PERSISTED and grown -- 1681, 1681, 1743, 1743, 1722, 2079, 2036 --
# while 7-day confirmations fell 65.1 -> 63.7/day, pushing the funnel ratio from 25.80 d
# to 31.96 d.  Three independent readings bear on its direction (evidence section 14):
#   (a) the WHO DG says testing capacity has gone from two laboratories to "more than two
#       dozen", so a pure testing-THROUGHPUT bottleneck is less likely than it was;
#   (b) the measured OUT-OF-CENTRE share of confirmed deaths FELL, 0.6556 -> 0.6166, i.e.
#       the IN-CENTRE share rose 0.3444 -> 0.3834;
#   (c) recoveries accelerated sharply over the same fortnight, 16.6 -> 24.4/day (+47%).
# (a), (b) and (c) move together under M7 and all three read as MORE people entering and
# being managed inside the formal system, not as alerts failing to be confirmed.  The
# direction assigned is therefore: the census step is predominantly a DELAY signal -- the
# LATE-REPORTING task's object -- and NOT a never-confirmed signal.  Consequences: leg B's
# mean is HELD rather than cut (the pessimistic reading is rejected) and its sd is HELD
# wide rather than narrowed (the optimistic reading is not banked either, because the
# left-hand funnel is dark and the inflow cannot be observed).  No leg-A credit is taken,
# because (b) is one step in a noisy four-point series.
D5_LEGB_MEAN, D5_LEGB_SD = 0.78, 0.078

# --- D6: an external MODEL-BASED ascertainment estimate for THIS outbreak -----------
# X1: epiforecasts "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak",
# dev build.  RE-READ this run at a NEW (eighth) vintage: data cut-off 2026-11-20, pages
# updated 2026-11-23 -- the cut-off IS THIS RUN'S ANCHOR DATE, a zero-day vintage lag
# against five days last run and three the run before.
# Verified this vintage: infections to date, reported and unreported, "30% 22 153-26 208,
# 60% 20 050-29 196, 90% 17 175-35 092"; 11 762 laboratory-confirmed cases by the cut-off;
# "roughly 1.5-3.0x as many infections".
# ONLY THE RATIO IS USED.  No case or death count is taken from the web.  (That X1's
# 11 762 equals the anchor row exactly is recorded as corroboration, not input.)
# Multiplier M = infections / confirmed-by-cut-off, formed from X1's own two numbers:
#     median  = midpoint of the 30% interval = (22153+26208)/2 = 24180.5 ; /11762 = 2.0558
#     90% low = 17175/11762 = 1.4602 ;  90% high = 35092/11762 = 2.9835
D6_MULT_MED = 24180.5 / 11762.0
# X1's OWN implied log-sd, from its two 90% tails against its median:
#     (ln 2.0558 - ln 1.4602)/1.645 = 0.2080 ;  (ln 2.9835 - ln 2.0558)/1.645 = 0.2264
#     => 0.2172  (0.2162 last vintage: essentially unchanged)
D6_X1_IMPLIED_LOGSD = 0.2172
# PRIOR total log-sd 0.272, of which the extra (non-X1) component was 0.165.
# The extra component is CUT 0.165 -> 0.140, for three stated reasons:
#   * the FIVE-day stationarity assumption that half of last run's 0.165 was carrying has
#     DISAPPEARED: the vintage lag is ZERO, so no extrapolation from the model's cut-off
#     to the anchor is required at all;
#   * the DRIFT premise is broken.  Eight vintages: 2.242 -> 2.204 -> 2.226 -> 2.250 ->
#     2.027 -> 2.071 -> 1.977 -> 2.056.  Last run called three consecutive downward
#     readings "a sustained drift" and widened for it; the eighth reading is +4.0%, so
#     what the series actually shows is a LEVEL SHIFT in late October from ~2.23 to ~2.03
#     with noise around it (log-sd of the last four vintages 0.021), not a drift;
#   * the joint fit's convergence improved markedly: worst R-hat 1.05 -> 1.02, lowest bulk
#     ESS 34 -> 94, lowest tail ESS 71 -> 127, still 1 divergent transition in 2000 draws.
#   NOT released: X1's own limitations page still says "every estimate is a model-based
#   extrapolation under strong assumptions, not a measurement", that DRC ascertainment is
#   fitted as "a single value across the window" although "ascertainment probably rose",
#   and across all 12 fits the worst R-hat is 1.21 with a lowest bulk ESS of 11 (worse than
#   last run's 1.11 / 23) -- only the joint fit is held to the thresholds.  That residue is
#   what the remaining 0.140 carries.
#   Total: sqrt(0.2172^2 + 0.140^2) = 0.2584.
D6_MULT_LOGSD = 0.258
# TARGET ALIGNMENT.  X1's ratio is (confirmed BY the cut-off) / (infections to date); this
# task's target is (EVER confirmed) / (true cases with ONSET by the anchor).  Two
# corrections, both raising the ratio:
#   (i)  cases already onset but not yet confirmed will still be confirmed -- the evidence
#        script puts the in-transit pool at 3.8% (7 d), 5.4% (10 d) or 7.6% (14 d) of the
#        confirmed total at the anchor confirmation rate of 63.7/day;
#   (ii) X1's "infections to date" includes people infected but not yet symptomatic, which
#        this task's onset-based denominator excludes: ~2.5-3.5% at a ~7-day incubation.
# Combined (1+0.038..0.076)/(1-0.025..0.035) = 1.065-1.115, midpoint 1.090; HELD at 1.09
# and truncated to [1.00, 1.20].  With the vintage lag now zero, this adjustment is a
# pure definitional translation rather than a translation PLUS an extrapolation.
# NOTE this is the one place where the late-reporting task's object (the backfill pool)
# enters this one, and only to translate an external quantity.
D6_TRANSIT_ADJ_MEAN, D6_TRANSIT_ADJ_SD = 1.09, 0.05
D6_TRANSIT_ADJ_LO, D6_TRANSIT_ADJ_HI = 1.00, 1.20

# --- combination ---------------------------------------------------------------------
# Weights 0.27/0.17/0.17/0.15/0.24 -> 0.26 D1 / 0.17 D1b / 0.17 D4 / 0.15 D5 / 0.25 D6.
#   D6 is RAISED 0.24 -> 0.25.  The move is earned on grounds INDEPENDENT of the direction
#   its multiplier happened to move: its vintage lag fell from 5 days to ZERO (its cut-off
#   is the anchor and its denominator is the anchor row exactly), and its joint-fit
#   convergence improved on every diagnostic.  This is the first vintage that requires no
#   stationarity assumption at all.  The rise is held to +0.01 because D6 remains ONE
#   model that disclaims measurement status, and the sensitivity grid shows the weight is
#   nearly flat anyway.
#   The 0.01 is taken from D1, the cumulative CFR-ratio route, because D1 applies NO
#   ascertainment-drift correction (D1b exists precisely to correct it) and is the route
#   most exposed to p_bench, this build's least-measured input.
#   D1b, D4 and D5 are held.  D1b's first window NO LONGER CLIPS: the 28-day grid re-cut
#   to 2026-06-06..07-03, where p_obs,w = 0.4039 > p_bench, so the clip that biased this
#   route up in every run since 2026-09-22 is inactive.  Uncertainty #12 changes form
#   rather than closing: the re-cut DROPS the 488 cases before 2026-06-06 (4.1% of the
#   cumulative total), which are the outbreak's least-ascertained, so the omission biases
#   D1b up in the same direction the clip used to.
W_D1, W_D1B, W_D4, W_D5, W_D6 = 0.26, 0.17, 0.17, 0.15, 0.25

# --- structural shock on rho_c -------------------------------------------------------
# PRIOR 0.177.  HELD at 0.177 for a third consecutive run, and this week the case for
# holding is stronger than it has been:
#   NARROWING: provenance is the best in the series (zero frontier gap for a second week,
#     a sixth clean retrospective validation, ECDC matching four columns and WHO DON630
#     matching three on two different ledger rows, X1's cut-off equal to the anchor);
#     p_obs has plateaued again on a 0.0016 seven-reading range with a sixth four-decimal
#     MLE agreement; the contact-follow-up indicator has produced five stable post-dip
#     readings; the census has been given a direction; D6's drift premise broke and its
#     convergence improved; and D1b's clip is inactive.
#   WIDENING, and decisively: THIS RUN DISCOVERED THAT THE PREVIOUS THREE RUNS' CENTRAL
#     ABSTENTION -- "no WHO DON has appeared after DON622" -- WAS FALSE.  DON625 was
#     published 2026-11-06, inside two previous information windows, and three
#     consecutive runs widened a parameter on its supposed absence.  That is a
#     demonstrated failure of this build's evidence gathering, not of its arithmetic, and
#     the right response to a demonstrated blind spot is NOT a tighter interval.
#     Substantively: the WHO DG now calls insecurity "one of the greatest obstacles to the
#     response", DON630 reports "ongoing undetected transmission" and provincial contact
#     follow-up as low as 63-68% in growing provinces, the left-hand funnel is dark for
#     112-136 days, and S1's alert indicators are thirteen weeks old.
#   HELD.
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
        "ev", os.path.join(HERE, "underreporting_evidence_2026-11-24.py"))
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
    print(f"previous run's anchor row (2026-11-14) revised? "
          f"{E['prior_anchor_revised'] or 'no column changed'}   "
          f"all previous anchors stable: {E['prior_anchors_stable']}")
    print(f"DON619/622 denominators exact: {E['don_walk_exact']}; DON625/630 within 3 "
          f"deaths: {E['don_walk_near']}   unmeasured share of s: "
          f"{100 * E['s_unmeasured_frac']:.1f}% (was 37.9%)   derived share: "
          f"{100 * E['s_derived_frac']:.1f}%   newest measured share "
          f"{E['don_staleness_days']} d stale (was 25 d)")
    print(f"SCORING the previous run's carried tail share: carried "
          f"{E['prior_carried_share']:.5f} vs now-measured "
          f"{E['prior_tail_measured_share']:.5f} over {E['prior_tail_deaths']:.0f} "
          f"deaths  -> error {E['prior_tail_measured_share'] - E['prior_carried_share']:+.5f}")
    print(f"2026-10-30 harmonisation gap = {E['anomaly_1030']['harmonisation_gap']:.0f} "
          f"(= ECDC's stated 314: {E['anomaly_1030']['equals_ecdc_314']}); repeated: "
          f"{E['anomaly_1030']['repeated']}")
    print(f"external rows matching the repository exactly: ECDC 2026-11-16 "
          f"{E['ecdc_agree']}, WHO DON630 2026-11-17 {E['don630_agree']}, X1 denominator "
          f"at {E['x1_cutoff']} {E['x1_denominator_matches']} (vintage lag "
          f"{E['x1_vintage_lag_days']} d)")
    print(f"ECDC contact follow-up, ten readings "
          f"{[f'{100 * v:.1f}%' for _, v in E['contact_fu']]}")
    print(f"   dip z-score {E['dip_z']:+.2f}   robust level "
          f"{100 * E['contact_fu_now']:.2f}%   ratio {E['contact_fu_ratio']:.5f}")
    print(f"security: contacts lost / national contact pool = "
          f"{E['security_contacts_lost_frac']:.5f}")
    print(f"isolation census at the anchor {E['iso_recent'][-1]:.0f}; funnel ratio "
          f"{E['funnel_anchor']:.2f} d (25.80 d last run) -- PERSISTED; direction "
          f"assigned to DELAY (evidence s.14)")
    print("=" * 78)

    # ------------------------------------------------- rho_d leg 1 arithmetic, printed
    S_OUT_ETU, s_table = weighted_s(E["s_weights"], E["s_625"], E["s_630_resid"])
    print("\nrho_d LEG 1 ARITHMETIC (confirmed / known deaths)")
    print("    death-weighted CUMULATIVE out-of-treatment-centre share of CONFIRMED "
          "deaths, now on FIVE measured segments:")
    for lbl, w, sh in s_table:
        print(f"       {lbl:44s} deaths {w:7.0f}  x share {sh:.5f}  = {w * sh:9.1f}")
    print(f"       {'TOTAL':44s} deaths "
          f"{sum(x[1] for x in s_table):7.0f}  -> s = {S_OUT_ETU:.5f}"
          f"   [prior run s = 0.6400]")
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
          f"[prior 0.078 -- the largest cut this parameter has taken]")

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
          f"[last run 0.94381]")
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
          f"{lega_sec_mult:.5f} = {D5_LEGA_MEAN:.3f}   [prior run 0.746]   sd "
          f"{D5_LEGA_SD:.3f} [HELD]")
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
    print(f"    windows CLIPPED this run: {nclip}  (1 in every run since 2026-09-22)")
    print(f"    harmonic recombination (clipped)   = {W_wt.sum() / inv0:.4f}")
    print(f"    harmonic recombination (unclipped) = {W_wt.sum() / inv_nc:.4f}")
    print(f"    cumulative form (D1)               = {P_BENCH_MEAN / p_obs_c:.4f}")
    print(f"    => D1b is {100 * (1 - (W_wt.sum() / inv0) / (P_BENCH_MEAN / p_obs_c)):.1f}%"
          f" below D1.")
    print(f"    cases covered by the window grid: {W_wt.sum():.0f} of {aC:.0f} "
          f"({100 * W_wt.sum() / aC:.1f}%); the {aC - W_wt.sum():.0f} cases before the "
          f"first window are the outbreak's LEAST-ascertained, so D1b is biased UP by "
          f"their omission (uncertainty #12, which changes form rather than closing).")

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
    print(f"\nD6: multiplier median {D6_MULT_MED:.4f}x [prior vintage 1.9770x], log-sd "
          f"{D6_MULT_LOGSD:.3f} [prior 0.272] = sqrt({D6_X1_IMPLIED_LOGSD:.4f}^2 + "
          f"0.140^2); implied 90% multiplier range "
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
          f"{D6_MULT_MED * E['C_at_x1_cutoff']:,.0f}; this estimate's true-case median "
          f"at the SAME date (= the anchor): {aC / np.median(rho_c):,.0f}")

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
    for v in (0.460, 0.475, 0.4910, 0.4964, 0.5003, 0.5010, 0.5101, 0.5147, 0.540):
        print(f"    {v:.4f}  {rerun(p_obs=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - p_obs_c) < 1e-4 else ''}"
              f"{'   <- last run' if abs(v - 0.5003) < 1e-9 else ''}"
              f"{'   <- crude (undelay-adjusted)' if abs(v - 0.4910) < 1e-9 else ''}")
    print("  D6 multiplier (infections / confirmed) ->  rho_c")
    for m in (1.4, 1.4602, 1.8, 1.9770, D6_MULT_MED, 2.25, 2.9835, 3.5, 4.0):
        print(f"    {m:.4f}x  "
              f"{rerun(d6=np.clip(D6_TRANSIT_ADJ_MEAN / m, 1e-6, 1.0 - 1e-9) * np.ones(N))[0]:.3f}"
              f"{'   <- applied median' if abs(m - D6_MULT_MED) < 1e-3 else ''}"
              f"{'   <- last run' if abs(m - 1.9770) < 1e-9 else ''}"
              f"{'   <- IHR EC 2026-08-28 three- to four-fold' if m in (3.5, 4.0) else ''}")
    print("  D4 mean ->  rho_c")
    for v in (0.50, 0.55, 0.608, 0.70, 0.79, 0.85):
        print(f"    {v:.3f}  {rerun(d4=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - D4_MEAN) < 1e-9 else ''}")
    print("  D5 leg A mean (the contact-follow-up / security lever) ->  rho_c")
    for v in (0.550, round(D5_LEGA_PRIOR_MEAN * fu_ratio, 4), 0.650, 0.735, 0.743, 0.746,
              0.750, 0.800):
        d5v = np.full(N, v) * beta_from_mean_sd(D5_LEGB_MEAN, D5_LEGB_SD, N)
        print(f"    {v:.4f}  {rerun(d5=d5v)[0]:.3f}"
              f"{'   <- applied' if abs(v - D5_LEGA_MEAN) < 1e-9 else ''}"
              f"{'   <- indicator at face value' if abs(v - round(D5_LEGA_PRIOR_MEAN * fu_ratio, 4)) < 1e-9 else ''}"
              f"{'   <- prior run (no security term)' if abs(v - 0.746) < 1e-9 else ''}"
              f"{'   <- pre-dip anchor' if abs(v - 0.750) < 1e-9 else ''}")
    print("  D6 weight ->  rho_c")
    for wd6 in (0.0, 0.12, 0.24, 0.25, 0.35, 0.50):
        rest = 1.0 - wd6
        base = np.array([W_D1, W_D1B, W_D4, W_D5], float)
        base = base / base.sum() * rest
        print(f"    {wd6:.2f}  {rerun(w=(base[0], base[1], base[2], base[3], wd6))[0]:.3f}"
              f"{'   <- applied' if abs(wd6 - W_D6) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(wd6 - 0.24) < 1e-9 else ''}")
    print("  s (cumulative out-of-centre share of confirmed deaths) -> conf/known -> rho_d")
    for s_ in (0.59, 0.605, 0.6206, round(S_OUT_ETU, 5), 0.65, 0.669, 0.70, 0.75):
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
    for v in (0.760, 0.800, 0.837, 0.840, 0.880, 0.896, 0.910):
        print(f"    {v:.3f}  {rerun(known_true=np.full(N, v))[1]:.3f}"
              f"{'   <- applied' if abs(v - KNOWN_TRUE_MEAN) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(v - 0.840) < 1e-9 else ''}"
              f"{'   <- X1 death_ascertainment 30% midpoint' if abs(v - 0.896) < 1e-9 else ''}")
    print("  CONF_KNOWN_SD (this run's largest move) -> rho_d 90% interval")
    for v in (0.071, 0.078):
        rd = np.clip(expit(logit(np.clip(
            beta_from_mean_sd(CONF_KNOWN_MEAN, v, N) * known_true, 1e-6, 1 - 1e-6))
            + rng.normal(0.0, RHO_D_SHOCK_SD, N)), 1e-6, RHO_MAX)
        q = qline(rd)
        print(f"    {v:.3f}  median {q[9]:.3f}  90% [{q[0]:.3f},{q[18]:.3f}]  "
              f"width {q[18] - q[0]:.3f}"
              f"{'   <- applied' if abs(v - CONF_KNOWN_SD) < 1e-9 else ''}"
              f"{'   <- prior run' if abs(v - 0.078) < 1e-9 else ''}")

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
