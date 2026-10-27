#!/usr/bin/env python3
"""
PRESENT-STATE UNDERREPORTING (ascertainment) NOWCAST -- DR Congo, 2026 Bundibugyo EVD.
forecast_date 2026-10-27   |   anchor_date 2026-10-24   |   country: DRC only.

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
`underreporting_evidence_2026-10-27.py`.  Nothing about this outbreak's case or death
counts is hard-coded or taken from the web.  Every EXTERNAL number below is a benchmark,
a surveillance-performance indicator, a composition SHARE, or an external MODEL-BASED
ASCERTAINMENT ESTIMATE, each cited inline and, with URL and fetch date, in
reasoning/2026-10-27_underreporting-full.md.

Every judgement call is a NAMED CONSTANT in the PARAMETERS block, with its evidence and
the direction each piece of evidence pushed it.
"""

import csv
import datetime as dt
import importlib.util
import os

import numpy as np

SEED = 20261027
N = 400_000
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", "2026-10-27_full.csv")
FORECAST_DATE = "2026-10-27"
COUNTRY = "DRC"

rng = np.random.default_rng(SEED)

# ======================================================== PARAMETERS (every judgement)
# "PRIOR" = the value published by the 2026-10-20 run.

# --- p_obs: delay-adjusted CFR among ASCERTAINED cases ------------------------------
# CENTRE is computed from the repository, not set here (0.4990 this run, up from 0.4955).
# Only its logit spread is a judgement.
# PRIOR 0.190.  HELD at 0.190 -- this week's evidence pulls both ways and nets to nothing.
#   (+) narrowing: the free-delay back-calculation range NARROWED and now BRACKETS the
#       estimate rather than sitting below it (theta 0.493-0.510 across eight windows,
#       against 0.465-0.505 last run), with six of eight windows identified; the joint
#       deaths+recoveries Poisson MLE again agrees to four decimals (0.4990 vs 0.4990) at
#       kappa_hat 0.5802; and X1's independently computed delay-corrected CONFIRMED-case
#       CFR, 46.9% (90% CrI 43.3-50.8%), now covers this estimator's value inside its
#       upper bound.
#   (-) widening: the expanding-window cCFR REVERSED direction after a fortnight of
#       plateau/decline -- 0.4955 (10-16, 10-18) -> 0.4975 (10-21) -> 0.4990 (10-24) --
#       driven by a 7-day death rate of 40.0/day against 31.7/day a fortnight earlier
#       (incremental CFR 0.550 over the last 7 days against a crude 0.4858); and the
#       mirror-frontier control, which was IDENTICAL to the anchor reading last run, now
#       differs by 0.0015 (0.4975 vs 0.4990) because the anchor sits three scrape days
#       past the frontier instead of two.
P_OBS_LOGIT_SD = 0.190

# --- p_bench: BDBV CFR under COMPLETE ascertainment ---------------------------------
# PRIOR mean 0.370, sd 0.082.  BOTH HELD for a fourth run.
# A targeted search this week again found no new BDBV CFR study, no serosurvey and no
# capture-recapture analysis for this outbreak.  The mean rests on B3g (de Padua &
# Akhmetzhanov, EID 2026;32(10)), the only ascertainment-ADJUSTED BDBV CFR: 0.314 (95% CrI
# 0.218-0.428) pre-intervention, 0.251 post, with ~15% of cases under-ascertained, which
# pools the two primary BDBV investigations at (39+34)/((116+62)/0.85) = 0.349 rather than
# their uncorrected 73/178 = 0.410; held up from there by B3c's in-ETC 0.50 at Isiro and
# B3f's +3.8 pp/day diagnostic-delay coefficient, and kept near the case-weighted pool
# rather than the outbreak-level meta-analytic pools (B3d 0.328, B3e 0.34, B3f 0.248).
# The sd stays at 0.082 because X1's structural CFR per INFECTION for this outbreak is
# 0.46-0.52 (30%), 0.38-0.60 (90%) -- essentially the observed confirmed-case CFR, implying
# NO CFR excess at all.  X1's own limitations page still states that most quantities rest
# on weakly-informed priors and "their posteriors largely track those priors", and that
# "every estimate is a model-based extrapolation under strong assumptions, not a
# measurement", so it is not treated as a measurement; it belongs in the upper tail.
P_BENCH_MEAN, P_BENCH_SD = 0.370, 0.082

# --- rho_d leg 1: confirmed / KNOWN deaths (Gibbons "underreporting") ---------------
# PRIOR 0.835 (sd 0.075).  NOW 0.844 (sd 0.072) -- and, more importantly, `s` is now
# CONSTRUCTED as a death-weighted CUMULATIVE share instead of being read off the single
# most recent fortnight.
#
# Structure (unchanged): deaths inside a treatment centre are confirmed by construction,
# so with s = the share of CONFIRMED deaths occurring OUTSIDE a treatment centre, a = the
# treatment-centre share of KNOWN deaths and q = P(a known out-of-centre death is EVER
# confirmed),
#     (1-a)q / (a + (1-a)q) = s   =>   a = q(1-s) / (s + q(1-s)),
#     confirmed/known = a + (1-a)q.
#
# WHY `s` CHANGES THIS RUN.  Two things happened.
#  (i) A NEW MEASUREMENT.  WHO DON622 (published 2026-10-23, data as of 2026-10-20)
#      reports "Of the 482 deaths reported since the 8 October update, 307 occurred in
#      communities and 175 in treatment centres" -> 307/482 = 0.6369, against DON619's
#      264/372 = 0.7097 for the preceding window and S1's 0.59 as of 2026-08-21.
#  (ii) THE DENOMINATORS WERE CROSS-WALKED TO THE LEDGER AND MATCH EXACTLY.  The evidence
#      script's section (9) shows, from the repository alone, that
#          D(2026-10-06) - 372 = 4205 - 372 = 3833 = D(2026-09-24)   and
#          D(2026-10-20) - 482 = 4687 - 482 = 4205 = D(2026-10-06),
#      i.e. both DON denominators ARE increments of the CONFIRMED-death column, and the
#      two windows TILE without gap or overlap.  That retires last run's standing caveat
#      that the DON said "reported deaths" without a case classification and that B5's
#      unswabbed "probable" deaths might be inflating the share -- they are not in there.
#      It also explains away the "7-unit gap" recorded as uncertainty #2 last run.
#
# Because the three readings differ by period (0.59 in August, 0.710 in late
# September/early October, 0.637 in mid-October), using the latest fortnight as if it were
# the cumulative share is wrong for a CUMULATIVE-to-date quantity.  `s` is therefore built
# as a CONFIRMED-DEATH-WEIGHTED average over five segments whose weights come from the
# repository (evidence section 9) and whose shares are the three external measurements
# plus two named interpolation judgements:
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
# coverage -- DON622 carries no alert or SDB indicator for DRC -- and S1's indicators are
# now NINE weeks old (as of 2026-08-21).
Q_OUT_ETU_CONF = 0.77
# Blend weight on the mechanistic build against the mature-response analogue 0.878
# (B4's >=0.931 strict bound on the confirmed share of known DRC 2018-20 deaths, B13's
# 93.6% oral-swab completion for community deaths).  HELD at 0.75/0.25.
CONF_KNOWN_BLEND_W, CONF_KNOWN_ANALOGUE = 0.75, 0.878
# Published centre = the blend, shaded down by the same 0.005 the previous runs applied so
# that the published value sits on the mechanistic side of the blend.  HELD.
CONF_KNOWN_SHADE = 0.005
# PRIOR sd 0.075.  NARROWED to 0.072: the classification ambiguity that widened it is
# resolved by the cross-walk, the S1-vs-DON619 "conflict" turns out to be two different
# PERIODS rather than two contradictory measurements, and there are now three readings
# instead of two.  It is not narrowed further because 1381 of the 4841 cumulative deaths
# (28.5%) sit in the two UNMEASURED segments, because the backward extrapolation of S1 is
# an assumption and not a measurement, and because `q` -- which dominates this leg's
# spread -- is unmeasured since 2026-08-21.
CONF_KNOWN_SD = 0.072

# --- rho_d leg 2: KNOWN / TRUE deaths (Gibbons "under-ascertainment") ---------------
# PRIOR 0.842 (sd 0.084).  BOTH HELD.
# Deaths that never generate any alert at all.  This week's evidence is two-sided and
# nets to a hold:
#   UP:  the contact roster RECOVERED.  DON622 reports 30 130 contacts under follow-up
#        across six provinces with 24 017 seen in the previous 24 h (79.7%), against
#        DON619's 29 535 listed / 23 741 seen (80.4%) as of 2026-10-04: the roster is
#        +2.0% after a fortnight in which it had fallen 8.7%, and coverage is flat
#        (-0.7 pp).  The reversal that caused the previous run to LOWER this leg from
#        0.845 to 0.842 has itself reversed, but re-raising on one fortnight would be
#        noise-chasing, so the move is simply not repeated.
#        Independently, X1 now publishes a `death_ascertainment` posterior (30%
#        0.880-0.916, 60% 0.851-0.932, 90% 0.788-0.954) -- the closest thing that exists
#        to an external estimate of THIS leg, and it sits ABOVE 0.842, i.e. this build is
#        the conservative one.  It is not used as an input: it comes from the fit whose
#        disclosed diagnostics are the worst in X1's whole battery (deaths (DRC) fit:
#        worst R-hat 2.19, lowest bulk ESS 6).
#   DOWN: the outbreak keeps spreading into less-surveilled ground -- 66 health zones
#        across EIGHT provinces (DON622) against 64 across seven a fortnight ago, with
#        Ituri's share of cumulative confirmed cases down from 75.0% to 72.5% (ECDC,
#        data to 2026-10-20) -- and DON622 restates the follow-up requirement as 95.0%
#        (not the 85% target DON619 quoted), with four of six provinces below it.
#   Held up structurally, as before, by X3's "Deaths are considered a more reliable
#   indicator of epidemic growth, given higher relative ascertainment of fatal outcomes",
#   and by the fact that ~64-71% of CONFIRMED deaths are community deaths, which proves
#   community deaths reach and pass through the system at scale rather than vanishing.
#   There is still NO direct measurement of this quantity, so the sd stays wide.
KNOWN_TRUE_MEAN, KNOWN_TRUE_SD = 0.842, 0.084

# --- structural shock on rho_d -------------------------------------------------------
# PRIOR 0.102.  HELD at 0.102.
#   NARROWING: the scrape layer passed its retrospective test for a second consecutive
#     week -- the mirror advanced 2026-10-16 -> 2026-10-21, so the 2026-10-20 run's anchor
#     row (2026-10-18) is now mirror-carried with IDENTICAL values in all four columns
#     (C 9552 / D 4602 / R 2550 / I 937); no value anywhere in the series was revised; the
#     superseded-SitRep ledger is unchanged at five entries; and the only mirror-vs-scrape
#     conflict in the October window remains the single case in 9066 on 2026-10-11.
#     On the death side specifically, the DON cross-walk (evidence section 9) ties two
#     independent external composition indicators to the ledger's own confirmed-death
#     increments EXACTLY, which is the strongest alignment check this nowcast has ever had.
#   WIDENING: the anchor now sits THREE scrape days past the frontier (two last run), and
#     over those three days the scrape rows imply 38.0 deaths/day against the
#     mirror-carried fortnight's 34.7 -- a ratio of 1.10x, against 1.01x last run.  The
#     death stream also changed level sharply (7-day rate 31.7 -> 40.0/day over the
#     fortnight), which makes any cumulative composition read at the anchor less settled.
RHO_D_SHOCK_SD = 0.102

# --- D4: external analogue prior on the EVD CASE reporting rate ---------------------
# HELD at Beta(0.608, 0.133) for a NINTH run, weight held at 0.17.  D4 is by construction
# an EXTERNAL analogue, quasi-independent of this outbreak's own data, and nothing
# external to this outbreak changed this week.  Anchors: Gignoux capture-recapture 0.26
# (0.34 on the union of lists); CDC/Meltzer 0.40; B6's Sierra Leone districts 0.27-0.68 in
# Oct 2014 rising to >=0.83 by Mar 2015; Scarpino 0.83; B12's DRC-specific 0.68-0.96; B9's
# 6% unrecognised symptomatic EVD; B3g's species-matched 0.85 (95% CrI 0.68-0.97) with a
# serosurvey cross-check at 0.79.  B6's "maturing response" premise is NOT better met this
# week than last -- the funnel ratio went back up (13.50 d -> 16.90 d on 10-22, 13.86 d at
# the anchor) -- so the mean is held rather than raised.
D4_MEAN, D4_SD = 0.608, 0.133

# --- D5: this outbreak's own surveillance funnel (two Gibbons legs) -----------------
# leg B = P(ever confirmed | validated alert).  Mean HELD at 0.78, sd HELD at 0.072.
# Anchored on S1's measured 72% of validated alerts laboratory-tested, shaded up because
# the target is EVER reported, shaded down because a test performed is not a result
# entering the national confirmed column and only 83% of alerts are investigated within
# 24 h.  DON622 carries NO alert indicator for DRC, so S1 is now NINE weeks old.  The one
# in-repo proxy -- the isolation census divided by the 7-day confirmation rate --
# DETERIORATED, reversing last week's improvement: 13.50 d (10-18) -> 14.81 (10-20) ->
# 15.65 (10-21) -> 16.90 (10-22) -> 15.46 (10-23) -> 13.86 d (anchor), on a census that
# peaked at 1130.  Over the last eleven days it has ranged 12.80-16.90 d, which is why it
# is read as a NOISY DELAY signal and moves neither this leg's mean nor its spread.
D5_LEGB_MEAN, D5_LEGB_SD = 0.78, 0.072
# leg A = P(a true symptomatic BDBV case ever becomes a validated alert / reaches care).
# HELD at Beta(0.75, 0.115).  The contact-tracing reversal that lowered it two runs ago has
# itself reversed (roster 29 535 -> 30 130, +2.0%; coverage 80.4% -> 79.7%), so the leg is
# neither lowered again nor restored: one fortnight in each direction is noise.  Bounded
# above as before: BDBV disease is severe enough that most symptomatic cases eventually
# seek care; the in-repo alert pipeline is large and loaded (isolation census 1008 at the
# anchor, peak 1130 two days earlier; 3.37 pending investigations per confirmed case when
# that indicator was last published); and B9 found unrecognised symptomatic EVD equal to
# only 6% of an intensively followed household-contact cohort.  Held DOWN by X3's "only
# approximately 20% of BVD cases being identified through the follow up of listed
# contacts, and 40% of the BVD cases eventually linked to a chain of transmission", by
# S1's 15-20% of new cases previously known as contacts, and by ECDC's standing judgement
# (data to 2026-10-20) that "it is likely that the outbreak in DRC is larger than is
# currently being reported".
D5_LEGA_MEAN, D5_LEGA_SD = 0.75, 0.115

# --- D6: an external MODEL-BASED ascertainment estimate for THIS outbreak -----------
# X1: epiforecasts "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak",
# dev build.  RE-READ this run at a NEW vintage: data cut-off 2026-10-20 (page updated
# 2026-10-23), FOUR days behind this anchor against eight last run.
# Verified this vintage: infections to date, reported and unreported, "30% 19852-23821,
# 60% 17752-26643, 90% 14896-32793"; 9704 laboratory-confirmed cases at the cut-off;
# "roughly 1.5-3.4x as many infections".
# ONLY THE RATIO IS USED.  No case or death count is taken from the web.  (That X1's 9704
# equals the repository's 2026-10-20 row exactly is recorded as corroboration, not input.)
# Multiplier M = infections / confirmed-by-cut-off, formed from X1's own two numbers:
#     median  = midpoint of the 30% interval = (19852+23821)/2 = 21836.5 ; /9704 = 2.2503
#     90% low = 14896/9704 = 1.5350 ;  90% high = 32793/9704 = 3.3793
# Lognormal fit to X1 alone: log-median 0.8110; log-sd from the two tails
# (0.8110-0.4285)/1.645 = 0.2325 and (1.2177-0.8110)/1.645 = 0.2472, i.e. ~0.240
# (last vintage ~0.223: X1's own interval WIDENED).
D6_MULT_MED = 21836.5 / 9704.0
# D6_MULT_LOGSD is NARROWED to 0.270 (PRIOR 0.275), a small net of four moves:
#   (-) the vintage lag HALVED, 8 days -> 4 days, so less stationarity is being assumed;
#   (-) a FOURTH consecutive vintage lands in the same place: 2.242 (09-27 cut-off) ->
#       2.204 (10-10) -> 2.226 (10-10 refreshed) -> 2.250 (10-20), a 2.1% band while the
#       confirmed total at those cut-offs grew 19.6%;
#   (+) X1's own 90% interval widened, lifting its implied log-sd 0.223 -> 0.240;
#   (+) this vintage discloses that across all 12 fits the worst R-hat is 2.19 and the
#       lowest bulk ESS is 6 (both in the deaths (DRC) fit), although the JOINT fit from
#       which the infection total comes improved (worst R-hat 1.04 -> 1.03, lowest bulk
#       ESS 43 -> 60, 1 divergent transition in 2000 draws).
# At log-sd 0.270 the implied 90% multiplier range is 1.44-3.51x, which still just reaches
# the lower end of X3's "three- to four-fold".  The EC statement is NOT given its own
# route: it would double-count X1.
D6_MULT_LOGSD = 0.270
# TARGET ALIGNMENT.  X1's ratio is (confirmed BY the cut-off) / (infections to date); this
# task's target is (EVER confirmed) / (true cases with ONSET by the anchor).  Two
# corrections, both raising the ratio:
#   (i)  cases already onset but not yet confirmed will still be confirmed -- the evidence
#        script puts the in-transit pool at 5.1% (7 d), 7.3% (10 d) or 10.2% (14 d) of the
#        confirmed total at the anchor confirmation rate of 72.7/day;
#   (ii) X1's "infections to date" includes people infected but not yet symptomatic, which
#        this task's onset-based denominator excludes: ~2.5-3.5% at a ~7-day incubation.
# Combined (1+0.051..0.102)/(1-0.025..0.035) = 1.08-1.14; centred at 1.10, truncated to
# [1.00, 1.20].  HELD -- the in-transit fractions are identical to last run's.
# NOTE this is the one place where the late-reporting task's object (the backfill pool)
# enters this one, and only to translate an external quantity.
D6_TRANSIT_ADJ_MEAN, D6_TRANSIT_ADJ_SD = 1.10, 0.05
D6_TRANSIT_ADJ_LO, D6_TRANSIT_ADJ_HI = 1.00, 1.20

# --- combination ---------------------------------------------------------------------
# PRIOR weights 0.27 D1 / 0.17 D1b / 0.17 D4 / 0.15 D5 / 0.24 D6.
# NOW 0.27 / 0.17 / 0.17 / 0.14 / 0.25 -- one symmetric 0.01 transfer, D5 -> D6.
#   D5 falls 0.15 -> 0.14 because the +0.01 it was given last run rested on exactly one
#   outbreak-specific input moving favourably (the in-repo funnel ratio, 15.24 d ->
#   13.50 d); that indicator has since gone the other way (up to 16.90 d on 10-22, 13.86 d
#   at the anchor).  Taking the 0.01 back is the symmetric treatment of the same evidence.
#   D6 rises 0.24 -> 0.25 because the reason it was cut last run -- an eight-day vintage
#   lag reopening between its cut-off and the anchor -- has halved to four days, and
#   because its multiplier has now held inside a 2.1% band across four vintages.  It is
#   NOT restored to 0.26: its authors still state that provincial testing "enters the
#   prior, not the likelihood", that most posteriors "largely track those priors", and
#   that "every estimate is a model-based extrapolation under strong assumptions, not a
#   measurement", and the cross-fit convergence disclosure got worse this vintage.
#   D1, D1b and D4 are held.
W_D1, W_D1B, W_D4, W_D5, W_D6 = 0.27, 0.17, 0.17, 0.14, 0.25

# --- structural shock on rho_c -------------------------------------------------------
# PRIOR 0.177.  HELD at 0.177.
#   CLOSED this week: the provenance test passed again on the exact row last run was keyed
#     to; the free-delay back-calculation range narrowed AND now brackets p_obs; the first
#     D1b window no longer clips at rho_c,w = rho_d (p_obs,w 0.4102 > p_bench 0.370), which
#     removes the known upward bias flagged as uncertainty #14 for the last five runs; and
#     the M7 test is clean -- all four independent streams moved in the SAME direction over
#     the fortnight (cases +17.3%, deaths +26.1%, recoveries +10.2%, census +6.7%), which
#     is the signature of real epidemic movement, not of changing ascertainment.
#   OPEN: no new measurement of alert testing, SDB coverage or case-detection yield arrived
#     (S1 is nine weeks old, X3 nine); the epidemic changed LEVEL this week, so a
#     cumulative-to-date ascertainment estimate is being read across a moving system; the
#     expanding-window cCFR reversed; and the anchor row is still a scrape row, now three
#     days past the frontier.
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
        "ev", os.path.join(HERE, "underreporting_evidence_2026-10-27.py"))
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
    print(f"anchor row is scrape-supplied: {E['anchor_is_scrape']}   "
          f"p_obs at the mirror frontier = {E['p_obs_mirror_frontier']:.4f} "
          f"(difference {abs(p_obs_c - E['p_obs_mirror_frontier']):.4f})")
    print(f"previous run's anchor row revised? "
          f"{E['prior_anchor_revised'] or 'no column changed'}   "
          f"(still scrape-supplied: {E['prior_anchor_still_scrape']})")
    print(f"DON death-location denominators are exact confirmed-death increments: "
          f"{E['don_walk_exact']}")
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
          f"   [prior run used the latest fortnight alone, s = 0.700]")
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
          f"{CONF_KNOWN_MEAN:.3f}   [prior run 0.835]")
    print("    sensitivity of confirmed/known to s at q = 0.77:")
    for s_ in (0.59, 0.605, 0.6206, S_OUT_ETU, 0.65, 0.669, 0.70, 0.71, 0.75):
        v, _ = conf_known_from_s_q(s_, Q_OUT_ETU_CONF)
        bl = CONF_KNOWN_BLEND_W * v + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE
        print(f"       s={s_:.4f}  mech {v:.4f}  blended {bl:.4f}"
              f"{'   <- applied' if abs(s_ - S_OUT_ETU) < 1e-9 else ''}")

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
    for w_i in range(len(W_wt)):
        r0 = min(1.0, P_BENCH_MEAN / W_pobs[w_i])
        inv0 += W_wt[w_i] / r0
        print(f"    window {w_i + 1}: dC={W_wt[w_i]:6.0f}  p_obs,w={W_pobs[w_i]:.4f}  "
              f"rho_c,w/rho_d={r0:.4f}{'  (clipped at 1)' if r0 >= 1.0 else ''}")
    print(f"    harmonic recombination  = {W_wt.sum() / inv0:.4f}")
    print(f"    cumulative form         = {P_BENCH_MEAN / p_obs_c:.4f}")
    print(f"    => D1b is {100 * (1 - (W_wt.sum() / inv0) / (P_BENCH_MEAN / p_obs_c)):.1f}%"
          f" below D1")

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
          f"{np.median(d6) * p_obs_c / P_BENCH_MEAN:.3f} (below), D2 build "
          f"{np.median(rho_d):.3f} (between)")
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
    for v in (0.248, 0.286, 0.314, 0.349, 0.370, 0.390, 0.410, 0.450, 0.490, 0.500):
        print(f"    {v:.3f}  {rerun(p_bench=np.full(N, v))[0]:.3f}"
              f"{'   <- applied mean' if abs(v - P_BENCH_MEAN) < 1e-9 else ''}")
    print("  p_obs ->  rho_c")
    for v in (0.460, 0.469, 0.4858, 0.4955, 0.4990, 0.5162, 0.540):
        print(f"    {v:.4f}  {rerun(p_obs=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - p_obs_c) < 1e-4 else ''}")
    print("  D6 multiplier (infections / confirmed) ->  rho_c")
    for m in (1.5, 1.535, 2.0, D6_MULT_MED, 2.6, 3.379, 3.5, 4.0):
        print(f"    {m:.4f}x  "
              f"{rerun(d6=np.clip(D6_TRANSIT_ADJ_MEAN / m, 1e-6, 1.0 - 1e-9) * np.ones(N))[0]:.3f}"
              f"{'   <- applied median' if abs(m - D6_MULT_MED) < 1e-3 else ''}"
              f"{'   <- IHR EC 2026-08-28 three- to four-fold' if m in (3.5, 4.0) else ''}")
    print("  D4 mean ->  rho_c")
    for v in (0.50, 0.55, 0.608, 0.70, 0.79, 0.85):
        print(f"    {v:.3f}  {rerun(d4=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - D4_MEAN) < 1e-9 else ''}")
    print("  D6 weight ->  rho_c")
    for wd6 in (0.0, 0.12, 0.25, 0.35, 0.50):
        rest = 1.0 - wd6
        base = np.array([W_D1, W_D1B, W_D4, W_D5], float)
        base = base / base.sum() * rest
        print(f"    {wd6:.2f}  {rerun(w=(base[0], base[1], base[2], base[3], wd6))[0]:.3f}"
              f"{'   <- applied' if abs(wd6 - W_D6) < 1e-9 else ''}")
    print("  s (cumulative out-of-centre share of confirmed deaths) -> conf/known -> rho_d")
    for s_ in (0.59, 0.605, 0.6206, S_OUT_ETU, 0.669, 0.70, 0.75):
        v, _ = conf_known_from_s_q(s_, Q_OUT_ETU_CONF)
        bl = round(CONF_KNOWN_BLEND_W * v + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE
                   - CONF_KNOWN_SHADE, 3)
        print(f"    s={s_:.4f} -> conf/known {bl:.3f} -> rho_d "
              f"{rerun(conf_known=np.full(N, bl))[1]:.3f}"
              f"{'   <- applied' if abs(s_ - S_OUT_ETU) < 1e-9 else ''}")
    print("  confirmed/known ->  rho_d")
    for v in (0.800, 0.835, 0.844, 0.852, 0.878, 0.930):
        print(f"    {v:.3f}  {rerun(conf_known=np.full(N, v))[1]:.3f}"
              f"{'   <- applied' if abs(v - CONF_KNOWN_MEAN) < 1e-9 else ''}")
    print("  known/true ->  rho_d")
    for v in (0.760, 0.800, 0.842, 0.880, 0.898, 0.910):
        print(f"    {v:.3f}  {rerun(known_true=np.full(N, v))[1]:.3f}"
              f"{'   <- applied' if abs(v - KNOWN_TRUE_MEAN) < 1e-9 else ''}")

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
