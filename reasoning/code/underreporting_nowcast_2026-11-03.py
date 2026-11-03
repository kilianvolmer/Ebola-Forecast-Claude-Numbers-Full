#!/usr/bin/env python3
"""
PRESENT-STATE UNDERREPORTING (ascertainment) NOWCAST -- DR Congo, 2026 Bundibugyo EVD.
forecast_date 2026-11-03   |   anchor_date 2026-10-31   |   country: DRC only.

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
`underreporting_evidence_2026-11-03.py`.  Nothing about this outbreak's case or death
counts is hard-coded or taken from the web.  Every EXTERNAL number below is a benchmark,
a surveillance-performance indicator, a composition SHARE, or an external MODEL-BASED
ASCERTAINMENT ESTIMATE, each cited inline and, with URL and fetch date, in
reasoning/2026-11-03_underreporting-full.md.

Every judgement call is a NAMED CONSTANT in the PARAMETERS block, with its evidence and
the direction each piece of evidence pushed it.
"""

import csv
import datetime as dt
import importlib.util
import os

import numpy as np

SEED = 20261103
N = 400_000
rng = np.random.default_rng(SEED)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
FORECAST_DATE = "2026-11-03"
COUNTRY = "DRC"
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")

# ========================================================================== PARAMETERS
# "PRIOR" = the value published by the 2026-10-27 run.

# --- p_obs: delay-adjusted CFR among ASCERTAINED cases ------------------------------
# CENTRE is computed from the repository, not set here (0.4999 this run, up from 0.4990).
# Only its logit spread is a judgement.
# PRIOR 0.190.  HELD at 0.190 -- this week's evidence pulls both ways and nets to nothing.
#   (-) narrowing: the joint deaths+recoveries Poisson MLE again agrees to FOUR decimals
#       (0.4999 vs 0.4999) at kappa_hat 0.5837 -- a third consecutive run of agreement;
#       the free-delay back-calculation BRACKETS the estimate and is now identified in
#       SEVEN of eight windows (six last run); the mirror-frontier control differs by only
#       0.0010 (0.0015 last run) and the anchor sits two scrape days past the frontier
#       rather than three; and the expanding-window drift FLATTENED, +0.0009 over this
#       week (0.4990 -> 0.4999) against +0.0035 over the week before.
#   (+) widening: the back-calculation range itself is marginally wider, 0.492-0.512
#       (span 0.020) against 0.493-0.510 (span 0.017); the delay-pmf battery spans
#       0.4943-0.5169; and X1's independently computed delay-corrected CONFIRMED-case CFR
#       at its new vintage is 47.2% (90% CrI 43.5-51.3%), whose CENTRE sits 2.8 pp BELOW
#       this estimator although its interval still covers it.
P_OBS_LOGIT_SD = 0.190

# --- p_bench: BDBV CFR under COMPLETE ascertainment ---------------------------------
# PRIOR mean 0.370, sd 0.082.  BOTH HELD for a fifth run.
# A targeted search on 2026-11-03 again found no new BDBV CFR study, no serosurvey and no
# capture-recapture analysis for this outbreak.  The mean rests on B3g (de Padua &
# Akhmetzhanov, EID 2026;32(10)), the only ascertainment-ADJUSTED BDBV CFR: 0.314 (95% CrI
# 0.218-0.428) pre-intervention, 0.251 post, with ~15% of cases under-ascertained, which
# pools the two primary BDBV investigations at (39+34)/((116+62)/0.85) = 0.349 rather than
# their uncorrected 73/178 = 0.410; held up from there by B3c's in-ETC 0.50 at Isiro and
# B3f's +3.8 pp/day diagnostic-delay coefficient, and kept near the case-weighted pool
# rather than the outbreak-level meta-analytic pools (B3d 0.328, B3e 0.34, B3f 0.248).
# The sd stays at 0.082.  It is NOT widened even though X1's structural CFR per INFECTION
# ROSE this vintage to 30% 0.50-0.55, 90% 0.41-0.64 (from 0.46-0.52 / 0.38-0.60) -- i.e.
# X1 now implies NO CFR excess at all, or a negative one -- because X1's own limitations
# page still states that most quantities rest on weakly-informed priors and "their
# posteriors largely track those priors", and that "every estimate is a model-based
# extrapolation under strong assumptions, not a measurement".  The move is recorded as
# uncertainty #1 instead: if taken literally it would put rho_c near 0.63.
P_BENCH_MEAN, P_BENCH_SD = 0.370, 0.082

# --- rho_d leg 1: confirmed / KNOWN deaths (Gibbons "underreporting") ---------------
# PRIOR 0.844 (sd 0.072).  CENTRE HELD at 0.844 (it is re-derived, not asserted); sd
# WIDENED to 0.074.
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
# measurements plus two named interpolation judgements.  NO NEW WHO DON appeared between
# 2026-10-27 and the cutoff, so no new measurement arrived; the only change is that the
# UNMEASURED tail segment grew from 154 to 416 confirmed deaths as the ledger advanced.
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
# coverage, and S1's indicators are now TEN weeks old (as of 2026-08-21).
Q_OUT_ETU_CONF = 0.77
# Blend weight on the mechanistic build against the mature-response analogue 0.878
# (B4's >=0.931 strict bound on the confirmed share of known DRC 2018-20 deaths, B13's
# 93.6% oral-swab completion for community deaths).  HELD at 0.75/0.25.
CONF_KNOWN_BLEND_W, CONF_KNOWN_ANALOGUE = 0.75, 0.878
# Published centre = the blend, shaded down by the same 0.005 the previous runs applied so
# that the published value sits on the mechanistic side of the blend.  HELD.
CONF_KNOWN_SHADE = 0.005
# PRIOR sd 0.072.  WIDENED to 0.074 -- the symmetric counterpart of last run's narrowing.
# That cut rested on the cross-walk resolving the classification ambiguity (still true)
# and on there being three readings rather than two (still true).  But the share of
# cumulative confirmed deaths sitting in UNMEASURED segments has RISEN from 28.5% to
# 32.2% (1643 of 5103: the 1227-death interpolated gap plus a tail that grew 154 -> 416),
# because no WHO DON arrived this week while the ledger added 262 deaths.  The newest
# measurement is now 11 days stale at the anchor and q is unmeasured for ten weeks.
CONF_KNOWN_SD = 0.074

# --- rho_d leg 2: KNOWN / TRUE deaths (Gibbons "under-ascertainment") ---------------
# PRIOR 0.842 (sd 0.084).  BOTH HELD for a third run.
# Deaths that never generate any alert at all.  This week's evidence is two-sided:
#   UP:  X1 publishes `death_ascertainment` at a SECOND consecutive vintage, essentially
#        unmoved (30% 0.882-0.917, 60% 0.852-0.933, 90% 0.789-0.955 at the 2026-10-25
#        cut-off, against 0.880-0.916 / 0.851-0.932 / 0.788-0.954 at 2026-10-20) -- the
#        closest thing that exists to an external estimate of THIS leg, and it again sits
#        ABOVE 0.842, so this build remains the conservative one.  It is still NOT used as
#        an input: it comes from the fit with the worst disclosed diagnostics in X1's
#        battery (deaths (DRC) fit: lowest bulk ESS 6, lowest tail ESS 14), although its
#        worst R-hat improved from 2.19 to 1.56.
#        ECDC (2026-10-30, data to 2026-10-28) reports "87.2% of identified case contacts
#        under follow-up", but that is a DIFFERENT indicator from DON622's "seen in the
#        previous 24 hours" 79.7%, so it is NOT read as an improvement.
#   DOWN: the outbreak keeps spreading into less-surveilled ground -- 67 of 178 health
#        zones across eight provinces (ECDC 2026-10-30) against 66 a week ago, with a
#        newly affected zone (Yakoma, Nord Ubangi) and Ituri's share of cumulative
#        confirmed cases down again, 72.5% -> 71.2%; X1's `death_confirmation` posterior
#        slipped (30% 0.416-0.517 -> 0.398-0.497); and ECDC's standing judgement is
#        unchanged that the DRC outbreak "is likely larger than reported".
#   Held up structurally, as before, by X3's "Deaths are considered a more reliable
#   indicator of epidemic growth, given higher relative ascertainment of fatal outcomes",
#   and by the fact that ~64-71% of CONFIRMED deaths are community deaths, which proves
#   community deaths reach and pass through the system at scale rather than vanishing.
#   There is still NO direct measurement of this quantity, so the sd stays wide.
KNOWN_TRUE_MEAN, KNOWN_TRUE_SD = 0.842, 0.084

# --- structural shock on rho_d -------------------------------------------------------
# PRIOR 0.102.  HELD at 0.102.
#   NARROWING: the scrape layer passed its retrospective test for a THIRD consecutive week
#     -- the mirror advanced 2026-10-21 -> 2026-10-29, so the 2026-10-27 run's anchor row
#     (2026-10-24) is now mirror-carried with IDENTICAL values in all four columns
#     (C 9964 / D 4841 / R 2670 / I 1008); no value anywhere in the series was revised;
#     the superseded-SitRep ledger is unchanged at five entries; the anchor is two scrape
#     days past the frontier (three last run) and those two days imply 38.5 deaths/day
#     against the mirror-carried fortnight's 36.9, a ratio of 1.04x (1.10x last run); and
#     ECDC's independently published DRC row for 2026-10-28 matches the repository in ALL
#     FOUR columns exactly (10 274 / 4 992 / 1 052 / 2 766).
#   WIDENING: the 2026-10-30 SitRep-grid scrape claimed 5372 confirmed deaths, which
#     EXCEEDS the anchor's 5103 and was correctly dropped, leaving the death cell blank --
#     the FIRST death-column scrape failure in the October window, and it lands directly
#     on this metric; the unmeasured share of `s` rose to 32.2%; no new WHO DON arrived;
#     and the M7 multi-stream test is no longer clean (recoveries -11.5% over the
#     fortnight while deaths ran +16.4%).
RHO_D_SHOCK_SD = 0.102

# --- D4: external analogue prior on the EVD CASE reporting rate ---------------------
# HELD at Beta(0.608, 0.133) for a TENTH run; weight RAISED 0.17 -> 0.18 (see below).
# D4 is by construction an EXTERNAL analogue, quasi-independent of this outbreak's own
# data, and nothing external to this outbreak changed this week.  Anchors: Gignoux
# capture-recapture 0.26 (0.34 on the union of lists); CDC/Meltzer 0.40; B6's Sierra Leone
# districts 0.27-0.68 in Oct 2014 rising to >=0.83 by Mar 2015; Scarpino 0.83; B12's
# DRC-specific 0.68-0.96; B9's 6% unrecognised symptomatic EVD; B3g's species-matched 0.85
# (95% CrI 0.68-0.97) with a serosurvey cross-check at 0.79.  B6's "maturing response"
# premise is better met than last week -- the funnel ratio has settled into a 13.04-14.47 d
# band over the last eight days against 12.80-16.90 d over eleven days last run -- but
# settling is not improving (13.64 d at the anchor against 13.86 d), so the MEAN is held.
D4_MEAN, D4_SD = 0.608, 0.133

# --- D5: this outbreak's own surveillance funnel (two Gibbons legs) -----------------
# leg B = P(ever confirmed | validated alert).  Mean HELD at 0.78, sd HELD at 0.072.
# Anchored on S1's measured 72% of validated alerts laboratory-tested, shaded up because
# the target is EVER reported, shaded down because a test performed is not a result
# entering the national confirmed column and only 83% of alerts are investigated within
# 24 h.  No source published since carries an alert indicator for DRC, so S1 is now TEN
# weeks old.  The one in-repo proxy -- the isolation census divided by the 7-day
# confirmation rate -- STABILISED: 13.86 (10-24), 13.88, 13.40, 14.47, 14.41, 13.04,
# 13.64 d (anchor), a 1.4-day band against a 4.1-day band last run, on a census that has
# come off its 1130 peak to 980.  A settled indicator at an unchanged level moves neither
# this leg's mean nor its spread.
D5_LEGB_MEAN, D5_LEGB_SD = 0.78, 0.072
# leg A = P(a true symptomatic BDBV case ever becomes a validated alert / reaches care).
# HELD at Beta(0.75, 0.115).  Bounded above as before: BDBV disease is severe enough that
# most symptomatic cases eventually seek care; the in-repo alert pipeline is large and
# loaded (isolation census 980 at the anchor, peak 1130 on 10-22; 3.37 pending
# investigations per confirmed case when that indicator was last published); and B9 found
# unrecognised symptomatic EVD equal to only 6% of an intensively followed household-
# contact cohort.  Held DOWN by X3's "only approximately 20% of BVD cases being identified
# through the follow up of listed contacts, and 40% of the BVD cases eventually linked to
# a chain of transmission", by S1's 15-20% of new cases previously known as contacts, and
# by ECDC's standing judgement (2026-10-30) that the DRC outbreak is "likely larger than
# reported, both in cases and in affected areas".
D5_LEGA_MEAN, D5_LEGA_SD = 0.75, 0.115

# --- D6: an external MODEL-BASED ascertainment estimate for THIS outbreak -----------
# X1: epiforecasts "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak",
# dev build.  RE-READ this run at a NEW vintage: data cut-off 2026-10-25 (page updated
# 2026-10-30/31), SIX days behind this anchor against four last run.
# Verified this vintage: infections to date, reported and unreported, "30% 18572-22214,
# 60% 16875-24698, 90% 14455-29685"; 10 060 laboratory-confirmed cases at the cut-off;
# "roughly 1.4-3.0x as many infections".
# ONLY THE RATIO IS USED.  No case or death count is taken from the web.  (That X1's
# 10 060 equals the repository's 2026-10-25 row exactly is recorded as corroboration, not
# input -- evidence section 11.)
# Multiplier M = infections / confirmed-by-cut-off, formed from X1's own two numbers:
#     median  = midpoint of the 30% interval = (18572+22214)/2 = 20393 ; /10060 = 2.0271
#     90% low = 14455/10060 = 1.4369 ;  90% high = 29685/10060 = 2.9508
# Lognormal fit to X1 alone: log-median 0.7066; log-sd from the two tails
# (0.7066-0.3624)/1.645 = 0.2093 and (1.0821-0.7066)/1.645 = 0.2283, i.e. ~0.219
# (last vintage ~0.240: X1's own interval NARROWED).
D6_MULT_MED = 20393.0 / 10060.0
# D6_MULT_LOGSD is RESTORED to 0.275 (PRIOR 0.270) -- the symmetric reversal of last run's
# cut, whose BOTH stated reasons have reversed:
#   (+) the vintage lag went back UP, 4 days -> 6 days, so more stationarity is assumed;
#   (+) the four-vintage stability that earned the cut is BROKEN.  The five vintages now
#       read 2.242 (09-27 cut-off) -> 2.204 (10-10) -> 2.226 (10-10 refreshed) -> 2.250
#       (10-20) -> 2.027 (10-25): the fifth is 9.9% below the fourth, against a 2.1% band
#       across the first four.  The log-scale sd of the five vintage medians is 0.044.
#   (-) X1's own 90% interval narrowed, lowering its implied log-sd 0.240 -> 0.219;
#   (-) the convergence disclosure improved: worst R-hat across all 12 fits 2.19 -> 1.56,
#       joint fit worst R-hat 1.03 -> 1.042 with lowest bulk ESS 60 -> 56 and 1 -> 2
#       divergent transitions in 2000 draws.
# Arithmetically: sqrt(0.219^2 + 0.165^2) = 0.274, where 0.165 is the extra component that
# carries the vintage instability (0.044), the six-day stationarity assumption and X1's own
# "not a measurement" caveat; last run the same decomposition read sqrt(0.240^2+0.124^2).
# At log-sd 0.275 the implied 90% multiplier range is 1.29-3.19x, which still reaches into
# X3's "three- to four-fold".  The EC statement is NOT given its own route: it would
# double-count X1.
D6_MULT_LOGSD = 0.275
# TARGET ALIGNMENT.  X1's ratio is (confirmed BY the cut-off) / (infections to date); this
# task's target is (EVER confirmed) / (true cases with ONSET by the anchor).  Two
# corrections, both raising the ratio:
#   (i)  cases already onset but not yet confirmed will still be confirmed -- the evidence
#        script puts the in-transit pool at 4.8% (7 d), 6.9% (10 d) or 9.6% (14 d) of the
#        confirmed total at the anchor confirmation rate of 71.9/day;
#   (ii) X1's "infections to date" includes people infected but not yet symptomatic, which
#        this task's onset-based denominator excludes: ~2.5-3.5% at a ~7-day incubation.
# Combined (1+0.048..0.096)/(1-0.025..0.035) = 1.07-1.14; centred at 1.10, truncated to
# [1.00, 1.20].  HELD -- the in-transit fractions are within 0.6 pp of last run's.
# NOTE this is the one place where the late-reporting task's object (the backfill pool)
# enters this one, and only to translate an external quantity.
D6_TRANSIT_ADJ_MEAN, D6_TRANSIT_ADJ_SD = 1.10, 0.05
D6_TRANSIT_ADJ_LO, D6_TRANSIT_ADJ_HI = 1.00, 1.20

# --- combination ---------------------------------------------------------------------
# PRIOR weights 0.27 D1 / 0.17 D1b / 0.17 D4 / 0.14 D5 / 0.25 D6.
# NOW 0.27 / 0.17 / 0.18 / 0.14 / 0.24 -- one symmetric 0.01 transfer, D6 -> D4.
#   D6 falls 0.25 -> 0.24 because the +0.01 it was given last run rested on exactly two
#   claims -- that the vintage lag had halved to four days, and that the multiplier had
#   held inside a 2.1% band across four vintages -- and BOTH have reversed this week (lag
#   6 days; fifth vintage 9.9% off).  Taking the 0.01 back is the symmetric treatment of
#   the same evidence.  It is not cut further: X1's own interval narrowed and its
#   convergence disclosure improved, and it remains the only model-based ascertainment
#   estimate built for THIS outbreak.
#   D4 rises 0.17 -> 0.18 as the recipient.  It is the one route that imports neither
#   p_bench nor X1, so moving weight from the external-model route to the external-analogue
#   route diversifies rather than concentrating the estimate on a single assumption.
#   D5 is NOT given the 0.01 back: the funnel indicator that cost it 0.01 last run has
#   stopped oscillating but has not improved (13.64 d at the anchor against 13.86 d).
#   D1 and D1b are held.  D1b's first window CLIPS again this run (p_obs,w = 0.2755 for
#   2026-05-17..06-13, below p_bench 0.370), reopening uncertainty #14 -- but the remedy
#   for a blunted ascertainment-drift correction is NOT to move weight to D1, which
#   applies no such correction at all, so the pair's total 0.44 is left alone and the bias
#   is carried as a stated uncertainty with its magnitude quantified in the print-out.
W_D1, W_D1B, W_D4, W_D5, W_D6 = 0.27, 0.17, 0.18, 0.14, 0.24

# --- structural shock on rho_c -------------------------------------------------------
# PRIOR 0.177.  HELD at 0.177.
#   NARROWING: p_obs is the best-corroborated it has been -- joint MLE agreement to four
#     decimals for a third run, the free-delay range brackets it with seven of eight
#     windows identified, the mirror-frontier control within 0.0010 at a two-day gap, and
#     the expanding-window drift flattening to +0.0009; the funnel ratio settled into a
#     1.4-day band; ECDC's independent row for 2026-10-28 matches the repository in four
#     columns; and the previous anchor validated cleanly for a third consecutive week.
#   WIDENING: D1b's first window clips again, so the window route is biased UP by an
#     unquantified amount on top of the ~1% it prints; the M7 multi-stream test is no
#     longer clean (recoveries fell 11.5% over the fortnight while cases rose 5.5% and
#     deaths 16.4%); X1's multiplier moved 9.9% in a single vintage after four stable
#     ones; S1's surveillance indicators are TEN weeks old and no new WHO DON arrived; and
#     the epidemic is still spreading geographically (67 health zones, a new province
#     zone), so a cumulative-to-date ascertainment estimate is read across a moving system.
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
        "ev", os.path.join(HERE, "underreporting_evidence_2026-11-03.py"))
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
          f"({E['frontier_gap_days']} d past the frontier)   "
          f"p_obs at the mirror frontier = {E['p_obs_mirror_frontier']:.4f} "
          f"(difference {abs(p_obs_c - E['p_obs_mirror_frontier']):.4f})")
    print(f"previous run's anchor row revised? "
          f"{E['prior_anchor_revised'] or 'no column changed'}   "
          f"(still scrape-supplied: {E['prior_anchor_still_scrape']})")
    print(f"DON death-location denominators are exact confirmed-death increments: "
          f"{E['don_walk_exact']}   unmeasured share of s: "
          f"{100 * E['s_unmeasured_frac']:.1f}%")
    print(f"2026-10-30 death-column scrape claim rejected (exceeds the anchor): "
          f"{E['anomaly_1030']['claimed_D_exceeds_anchor']}")
    print(f"external rows matching the repository exactly: ECDC 2026-10-28 "
          f"{E['ecdc_agree']}, X1 denominator at 2026-10-25 "
          f"{E['x1_denominator_matches']}")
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
          f"   [prior run s = 0.6405]")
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
          f"[prior 0.072]")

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
          f" #14, reopened).")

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
    for v in (0.248, 0.286, 0.314, 0.349, 0.370, 0.390, 0.410, 0.450, 0.490, 0.520):
        print(f"    {v:.3f}  {rerun(p_bench=np.full(N, v))[0]:.3f}"
              f"{'   <- applied mean' if abs(v - P_BENCH_MEAN) < 1e-9 else ''}"
              f"{'   <- X1 structural CFR/infection median' if abs(v - 0.520) < 1e-9 else ''}")
    print("  p_obs ->  rho_c")
    for v in (0.460, 0.472, 0.4875, 0.4955, 0.4990, 0.4999, 0.5112, 0.540):
        print(f"    {v:.4f}  {rerun(p_obs=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - p_obs_c) < 1e-4 else ''}")
    print("  D6 multiplier (infections / confirmed) ->  rho_c")
    for m in (1.4, 1.437, 1.8, D6_MULT_MED, 2.25, 2.951, 3.5, 4.0):
        print(f"    {m:.4f}x  "
              f"{rerun(d6=np.clip(D6_TRANSIT_ADJ_MEAN / m, 1e-6, 1.0 - 1e-9) * np.ones(N))[0]:.3f}"
              f"{'   <- applied median' if abs(m - D6_MULT_MED) < 1e-3 else ''}"
              f"{'   <- last run' if abs(m - 2.25) < 1e-9 else ''}"
              f"{'   <- IHR EC 2026-08-28 three- to four-fold' if m in (3.5, 4.0) else ''}")
    print("  D4 mean ->  rho_c")
    for v in (0.50, 0.55, 0.608, 0.70, 0.79, 0.85):
        print(f"    {v:.3f}  {rerun(d4=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - D4_MEAN) < 1e-9 else ''}")
    print("  D6 weight ->  rho_c")
    for wd6 in (0.0, 0.12, 0.24, 0.35, 0.50):
        rest = 1.0 - wd6
        base = np.array([W_D1, W_D1B, W_D4, W_D5], float)
        base = base / base.sum() * rest
        print(f"    {wd6:.2f}  {rerun(w=(base[0], base[1], base[2], base[3], wd6))[0]:.3f}"
              f"{'   <- applied' if abs(wd6 - W_D6) < 1e-9 else ''}")
    print("  s (cumulative out-of-centre share of confirmed deaths) -> conf/known -> rho_d")
    for s_ in (0.59, 0.605, 0.6206, S_OUT_ETU, 0.65, 0.669, 0.70, 0.75):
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
    for v in (0.760, 0.800, 0.842, 0.880, 0.899, 0.910):
        print(f"    {v:.3f}  {rerun(known_true=np.full(N, v))[1]:.3f}"
              f"{'   <- applied' if abs(v - KNOWN_TRUE_MEAN) < 1e-9 else ''}"
              f"{'   <- X1 death_ascertainment 30% midpoint' if abs(v - 0.899) < 1e-9 else ''}")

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
