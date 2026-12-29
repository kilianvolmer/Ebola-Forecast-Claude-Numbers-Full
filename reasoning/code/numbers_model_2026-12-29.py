#!/usr/bin/env python3
"""THE MODEL for the DRC reported-confirmed numbers forecast, round 2026-12-29.

Holds (a) the named PARAMS block -- every judgment call in this forecast is one of these --
(b) the estimator `estimate()` and (c) the Monte Carlo `simulate()`.  Imported UNCHANGED by the
generator (numbers_forecast_2026-12-29.py) and by the rolling-origin backtest
(numbers_backtest_2026-12-29.py), so everything scored below is exactly the procedure that ships.

Forecasts REPORTED CONFIRMED counts only -- what the DRC national INSP sitrep series prints on a
horizon date.  No under-reporting correction, no infection model, nothing clinical, laboratory
or operational anywhere in this file.

Evidence: reasoning/code/numbers_evidence_2026-12-29.json  (PART letters)

ENGINE CARRIED FORWARD VERBATIM from numbers_model_2026-12-22.py: load_series, frame,
_window_rate, _qp_growth, _qp_growth_drop_influential, _weekday_rel, _rho_weekly, _rho_slope,
_rho_fitted_level, estimate, simulate, quantiles are byte-identical.  ONLY the PARAMS block
moves this round, and every move is listed in the reasoning file section 5 and section 7.

WHAT MOVED, in one list:
  K_DAY_CASES        38    -> 44      measured, evidence G
  K_DAY_DEATHS       38    -> 34      measured, evidence G
  MISS_PROB_HOLIDAY  0.11  -> 0.08    the backfill audit (PART S) refuted the belief behind 0.11
  HOLIDAY_DEFER_MEAN 0.025 -> 0.015   Christmas is now observed and did not depress the week
  HOLIDAY_DEFER_SD   0.060 -> 0.050   same reason
Everything else is held, including GROWTH_SD, which was cut last round and whose cut cannot yet
be scored because no horizon from the 2026-12-22 round is fully observed.
"""
import csv, math, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"

# =============================================================================================
# NAMED PARAMETERS -- every judgment call in this forecast is one of these
# =============================================================================================
PARAMS = dict(
    # --- central level: weights on trailing-window mean daily reported case rates -------------
    #     Evidence A, cases/day over the W days ending at the anchor 2026-12-25 (a FRIDAY):
    #        W =    5     7     9    10    12    14    18    21    24    28    35    42    56
    #     c/day  58.4  62.1  61.8  60.9  60.3  60.2  61.8  63.5  63.2  62.4  64.0  63.9  64.1
    #     The five level windows read 62.14 / 60.90 / 60.21 / 63.48 / 62.39 -- a top-to-bottom
    #     spread of 5.4%, HALF last round's 10.5%.  Last round the short windows had fallen away
    #     from the long ones; this round they have come back up to meet them, which is the
    #     single most important fact about this anchor.  Raw blend 61.82/day; after recentring
    #     at r0 it is 61.40/day = 429.8/week, against last round's 60.56/day = 423.9/week.
    #     Anchor-grid (Friday) weeks newest first:
    #        435 / 408 / 490 / 414 / 492 / 446 / 438 / 464 / 538 / 461 / 501 / 472 / 453 / 375
    #     Sunday-grid weeks (to 2026-12-20): 431 / 438 / 474 / 480 / 454 / 442 / 458 / 472 / 508.
    #     Weekly log-slopes: anchor grid -0.0035 (4 wk, t -0.08), -0.0148 (6, -0.73), -0.0083
    #     (8, -0.74), -0.0137 (10, -1.58), -0.0120 (12, -1.99), -0.0011 (14, -0.18), -0.0084
    #     (16, -1.46); Sunday grid -0.0402 (4, -4.39), -0.0070 (6, -0.63), -0.0071 (8, -1.18),
    #     -0.0117 (10, -2.66), -0.0086 (12, -2.59), -0.0012 (14, -0.26).  For the FIRST time
    #     several weekly slopes clear |t| = 2 -- all of them small and all of them NEGATIVE, in
    #     the -0.8%/week to -1.2%/week band.  That is a gentle, broad decline, not a turn.
    #     HELD on the equal five-window blend for a ninth round.
    LEVEL_WEIGHTS       = {7: 0.20, 10: 0.20, 14: 0.20, 21: 0.20, 28: 0.20},

    # --- central growth: weights on interval-censored quasi-Poisson fits (evidence C) ---------
    #     The six case fits at this anchor, per day (weekly factor in brackets):
    #        W = 10  +0.002090 (x1.015)   W = 28  -0.001864 (x0.987)
    #        W = 14  +0.003614 (x1.026)   W = 42  -0.002405 (x0.983)
    #        W = 21  -0.010976 (x0.926)   W = 56  -0.001128 (x0.992)
    #     Weighted r_fit = -0.0024401/day (weekly x0.9830), against last round's -0.008695.
    #     The six fits now DISAGREE in sign (two positive, four negative) where last round all
    #     six were negative; their sd across windows is 0.00509/day.  Weights HELD, 11th round.
    GROWTH_WEIGHTS      = {10: 0.10, 14: 0.15, 21: 0.20, 28: 0.25, 42: 0.15, 56: 0.15},
    GROWTH_DROP_MAX_INFLUENCE = False,      # robustness variant, priced in the backtest, not shipped

    # --- shrinkage of the fitted trend toward the naive persistence baseline (r = 0) ----------
    #     r_fit = -0.0024401/day; 0.65 keeps 35% -> r0 = -0.00085404/day (weekly x0.99403).
    #     HELD at 0.65 for a ninth round.  THE ARGUMENTS HAVE MOVED AGAIN, AND THIS TIME THEY
    #     POINT BOTH WAYS, WHICH IS PRECISELY WHY THE KNOB DOES NOT MOVE:
    #      (i)   FOR BELIEVING THE DECLINE MORE: three independent estimators have CONVERGED.
    #            Last round the quasi-Poisson fit said -6%/week while every weekly regression
    #            said nothing; this round the QP weighted fit says -1.71%/week, the anchor-grid
    #            12-week slope says -1.20%/week (t -1.99) and the Sunday-grid 10- and 12-week
    #            slopes say -1.17% (t -2.66) and -0.86% (t -2.59).  And the 14-day step test,
    #            which was NULL last round at 0.991, now reads 0.933 for cases (60.21/day
    #            against 64.57 over the previous 14) and 0.893 for deaths.  On a 14-day footing
    #            the series HAS stepped down about 7%.
    #      (ii)  AGAINST: THE ANCHOR DAY IS A DOWNSIDE OUTLIER AND IT IS HOLDING THE FIT DOWN.
    #            2026-12-25 (Christmas Day) printed +55 cases against a 64.71/day trailing base,
    #            relative 0.850 -- the 28th percentile of all days and the 24th of the record's
    #            21 Fridays (evidence I).  Leave-one-day-out (evidence K) names 2026-12-25 the
    #            most influential day in ALL SIX windows, and dropping it moves every fit UP:
    #            W10 +0.0021 -> +0.0108, W14 +0.0036 -> +0.0078, W21 -0.0110 -> -0.0105,
    #            W28 -0.0019 -> -0.0011, W42 -0.0024 -> -0.0021, W56 -0.0011 -> -0.0009.
    #            That is the exact mirror of last round, where the anchor day held the fit UP.
    #      (iii) AGAINST: LAST ROUND OVER-BELIEVED A DECLINE AND PAID FOR IT.  The 2026-12-22
    #            round shipped a +1 case median of 518 over nine days; seven of those nine days
    #            are now observed at 435 cases = 62.14/day, which pro-rates to 559.3 -- the
    #            median was 8.0% LOW (deaths 300 against a pro-rated 342.0, 14.0% low).  The
    #            dip that round leaned on reverted: the 7-day rate went 58.29 -> 62.14/day and
    #            the 7-day dip ratio went 0.833 -> 1.066 (evidence J).  Shrinking LESS now would
    #            repeat that mistake one week later.
    #      (iv)  AGAINST: WEEKLY MOVES STILL MEAN-REVERT HARD.  Lag-1 autocorrelation of
    #            week-on-week case log changes is -0.725 over the last 12 changes, -0.419 over
    #            16 and -0.407 over 19 (evidence M).  The -0.0402/week Sunday-grid 4-week slope
    #            with its startling t of -4.39 rests on four points that happen to fall in a
    #            line; the Friday-grid 4-week slope over the same period is -0.0035, t -0.08.
    #      (v)   AGAINST: NO PUBLISHED SOURCE CALLS A NATIONAL DECLINE (see the reasoning file
    #            section 1.2 for what was retrievable at the cutoff).
    #     The backtest sweeps this knob at 0.50 / 0.65 / 0.80 (PART E) and the shipped value is
    #     kept unless the sweep shows a clear and large improvement; it does not.
    GROWTH_PERSISTENCE_WEIGHT = 0.65,
    DAMP                = 0.85,         # per week: the drawn growth rate decays toward 0,
                                        # symmetrically, so a drawn rebound damps as a drawn
                                        # decline does -- no direction is privileged.  HELD.

    # =========================================================================================
    # reported deaths / reported cases
    # =========================================================================================
    #  WHERE THE RATIO STANDS.  Weekly rho on the anchor (Friday) grid, newest first:
    #     0.6115 0.5515 0.5837 0.6377 0.5081 0.5448 0.5251 0.5259 0.4740 0.5792 0.4411 0.4979
    #     0.5033 0.4693 0.4770 0.5127 0.4714 0.5257 0.5431 0.5615   (20 complete weekly ratios)
    #   1. THE DRIFT IS STILL THERE AND HAS STRENGTHENED.  log(weekly rho) on week number:
    #      -0.0183 (4 wk, t -0.58), +0.0210 (6, +1.07), +0.0206 (8, +2.00), +0.0157 (10, +1.77),
    #      +0.0201 (12, +2.95), +0.0181 (14, +3.58), +0.0148 (16, +3.61), +0.0120 (18, +3.43).
    #      Six of eight positive and four at |t| > 2.  Weighted beta_fit = +0.015306/week.
    #   2. MEAN REVERSION POINTS DOWN, as it always does after a high week: regressing
    #      log(rho over the NEXT 9 days / trailing 7-day rho) on log(trailing 7-day rho) over
    #      104 plateau origins gives slope -0.499 (corr -0.528); from rho7 = 0.6115 it predicts
    #      0.5673.  The shipped rho0 of 0.5930 sits 4.5% ABOVE that.
    #   3. THE TRAILING WINDOWS: 7 d 0.6115, 14 d 0.5824, 28 d 0.5959, 56 d 0.5598.
    #   4. THE FITTED LEVELS AT THE ANCHOR WEEK: N = 8 / 10 / 12 / 14 / 16 ->
    #      0.60138 / 0.59246 / 0.60000 / 0.59560 / 0.58676; blend 0.59524.
    #   5. THE ESTIMATOR WAS SCORED AGAIN AND THIS TIME IT CAME IN LOW.  Last round shipped
    #      rho0 = 0.57227; over the 7 of 9 days of its +1 window that are observed the realised
    #      ratio is 266/435 = 0.6115, i.e. the shipped value was 6.4% LOW.  That is the SAME
    #      sign as the standing plateau-era deaths bias (medians low by 4-8% in logs at every
    #      horizon, evidence P).  The estimator is nevertheless HELD unchanged, because its
    #      inputs have moved up on their own: rho0 goes 0.57227 -> 0.59298 (+3.6%) without any
    #      knob being touched, which is most of the correction the bias calls for.
    #  RESULT: recentred window blend 0.59147, fitted blend 0.59524, rho0 = 0.6 x 0.59147 +
    #  0.4 x 0.59524 = 0.59298.
    RHO_WEIGHTS         = {7: 0.15, 14: 0.20, 28: 0.35, 56: 0.30},   # HELD
    RHO_RECENTRE        = True,         # a trailing W-day ratio estimates rho at the window
                                        # MIDPOINT, not at the anchor; under a live drift that is
                                        # a downward bias growing with W.  Each window is
                                        # recentred by x exp(beta * W / 14) with the SHRUNK beta.
                                        # HELD.
    RHO_FIT_BLEND       = 0.40,         # HELD.  Its two components differ by 0.6% this round
                                        # (0.5915 against 0.5952), so the knob is almost inert;
                                        # the honest caveat recorded last round -- that the
                                        # oscillation argument which motivated it does not hold
                                        # on the Friday grid (lag-1 autocorrelation of weekly rho
                                        # is +0.215 this round) -- still stands, and is repeated
                                        # in the reasoning file rather than quietly dropped.
    RHO_FIT_MIN_WEEKS   = 18,           # GUARD, not a knob: the fitted level is used only when
                                        # the series supplies at least this many complete weekly
                                        # ratios.  The live anchor has 20.  HELD.
    RHO_FIT_WEIGHTS     = {8: 0.20, 10: 0.20, 12: 0.20, 14: 0.20, 16: 0.20},   # HELD
    RHO_SLOPE_WEIGHTS   = {4: 0.10, 6: 0.15, 8: 0.20, 10: 0.20, 12: 0.20, 14: 0.15},   # HELD
                                        # Weighted raw slope beta_fit = +0.015306/week.
    RHO_PERSISTENCE_WEIGHT = 0.65,      # the SAME shrinkage the case growth rate gets.
                                        # beta = 0.35 x 0.015306 = +0.0053571/week.  HELD; the
                                        # backtest sweeps it (PART F) and it moves the deaths
                                        # bias by under 0.004 in logs at any setting, so it is
                                        # not the instrument for the deaths bias.
    RHO_DAMP            = 0.70,         # per week; the central drift decays toward zero across
                                        # the window.  HELD.  Over the 30 days to +4 it is worth
                                        # about 2.0 weeks of beta, so the central rho reaches
                                        # 0.5995 rather than 0.6163.
    RHO_BETA            = None,         # estimated from the series by estimate()
    RHO_BETA_CAP        = 0.030,        # a-priori bound on the RAW weighted slope, both signs.
                                        # DOES NOT BIND (beta_fit = +0.01531).  HELD.
    RHO_LEVEL_LOGSD     = 0.030,        # per-path, ALL-WINDOW log-normal multiplier on the ratio
                                        # level: the one term that can produce a PERSISTENT rho
                                        # error.  HELD.  Plateau-era deaths 50% coverage reads
                                        # 0.73 / 0.80 / 0.78 / 0.88 at +1..+4 against a nominal
                                        # 0.50 -- still wide, but the deaths MEDIANS are biased
                                        # low, so narrowing the deaths side would convert a width
                                        # problem into a miss problem.  Not touched.
    RHO_SLOPE_SD        = 0.030,        # per-path ratio slope, t(5), both signs, centred on
                                        # RHO_BETA.  HELD.  At +4 the level and slope terms
                                        # together span rho x ~0.89..1.12 = 0.53..0.67, which
                                        # brackets BOTH a full reversion to the ~0.50 of
                                        # September-October AND the ~0.64 top of the record.
    RHO_EPS_SD          = 0.020,        # per-window ratio noise.  HELD.
    RHO_CLIP            = (0.25, 0.75),
    DEATH_LAG_DAYS      = 0,            # HELD AT 0, and for the second round running that is a
                                        # judgment rather than a measurement.  Evidence Q, the
                                        # coefficient of variation of the weekly deaths-to-LAGGED-
                                        # weekly-cases ratio over the last 12 weeks:
                                        #   L = 0  1      2      3      5      7      14
                                        #   CV 0.1053 0.1415 0.1092 0.1017 0.0824 0.1342 0.0968
                                        # The minimum is at L = 5 for a second round.  NOT
                                        # adopted: with 12 weekly points the sampling se of a CV
                                        # is about CV/sqrt(2(n-1)) ~ 0.022 and the 0.1053 ->
                                        # 0.0824 gap is ~1.0 se; the two lags flanking it (L = 1,
                                        # L = 7) are again the two WORST readings, which is the
                                        # signature of noise and not of a lag; the two rounds are
                                        # not independent evidence because they share 11 of 12
                                        # weeks; and with +2..+4 whole weeks in a near-flat series
                                        # a five-day shift moves the deaths medians by well under
                                        # 1%.  Recorded so the reading is not buried.
    DEATH_CASE_NOISE_SHARE = 0.85,      # how strongly deaths track the realised noisy case count

    # --- weekday profile ---------------------------------------------------------------------
    #     Measured over 56 days (evidence D): no weekday signal survives its own sampling error
    #     in either metric, TENTH round running (case relative spread 0.058 against a per-cell
    #     sampling se of 0.075; deaths 0.077 against 0.084), so the relatives are shrunk to a
    #     quarter.  +2..+4 are whole weeks and are exactly profile-free.  The +1 window is NINE
    #     days (Sat 2026-12-26 .. Sun 2027-01-03), one of every weekday plus a SECOND Saturday
    #     and a SECOND Sunday, whose shrunk case relatives are 0.9900 and 1.0071; the window
    #     therefore carries 8.9971 day-equivalents instead of 9.0000 -- a 0.03% effect.
    WEEKDAY_SHRINK      = 0.25,

    # --- spread --------------------------------------------------------------------------------
    #     THE CALIBRATION RECORD, evidence P, over the fully-observed horizons from origins on or
    #     after 2026-10-01 (n = 11 / 10 / 9 / 8 at +1..+4):
    #           cases  bias +0.022 / +0.006 / +0.003 / -0.009   sd 0.058 / 0.087 / 0.102 / 0.085
    #           deaths bias +0.041 / +0.054 / +0.084 / +0.077   sd 0.113 / 0.135 / 0.151 / 0.132
    #           cases  50% coverage 1.00 / 1.00 / 1.00 / 1.00    90% coverage 1.00 everywhere
    #           deaths 50% coverage 0.73 / 0.80 / 0.78 / 0.88    90% coverage 1.00 everywhere
    #     IMPORTANT AND EASILY MISREAD: every one of those horizons was produced with the OLD,
    #     wide GROWTH_SD.  The 2026-12-22 round was the first to ship 0.0080 and NONE of its
    #     horizons is fully observed yet, so this round has NO new information about the cut and
    #     makes no further cut on the strength of a record that cannot yet see it.  GROWTH_SD is
    #     HELD at 0.0080 and re-priced in the backtest grid instead.
    LEVEL_LOGSD         = 0.061,        # HELD at 0.061.  The standing SYMMETRIC anchor-day rule
                                        # used since 2026-11-17: from a 2026-12-01 base of 0.060,
                                        # widen linearly in |z| at +3.38% per unit.  2026-12-25
                                        # printed +55 cases against a 64.71/day trailing base,
                                        # relative 0.850; against the record's 21 Fridays
                                        # (mean 1.0785, sd 0.4652) that is z = -0.4914, so
                                        # 0.060 x (1 + 0.0338 x 0.4914) = 0.06100.
                                        # DIRECTION IS RECORDED AND IS NOT ACTED ON: this anchor
                                        # day is LOW, so the level estimate is more likely too low
                                        # than too high -- the mirror of last round.  The rule
                                        # stays symmetric because the directional reading has now
                                        # FAILED TWICE in a row: 2026-12-12 was a low anchor day
                                        # read as "the level may be under-estimated" and the level
                                        # turned out over-estimated; 2026-12-18 was a high anchor
                                        # day read as "more likely too high" and the level turned
                                        # out UNDER-estimated by 8%.  A rule that is wrong both
                                        # ways is a statement about estimation error, not a
                                        # forecast of the next print, and it is used as one.
    GROWTH_SD           = 0.0080,       # HELD (cut 0.0146 -> 0.0080 last round).  The term enters
    GROWTH_DF           = 4,            # the log level as GROWTH_SD x cumdamp(t), cumdamp reaches
                                        # 21.6 days by +4, so it contributes 0.173 in logs at +4.
                                        # The weekly log-slope regressions have standard errors of
                                        # 0.0060 / 0.0086 / 0.0112 per week at N = 12 / 10 / 8,
                                        # i.e. 0.00086 / 0.00123 / 0.00160 per day, so 0.0080/day
                                        # is still 5-9x the sampling error of the quantity it
                                        # represents -- a deliberate allowance for MODEL
                                        # uncertainty, which this round is larger than last
                                        # round's because several weekly slopes have now crossed
                                        # |t| = 2 and a genuine slow decline is live.
                                        # GROWTH_DF = 4 HELD: heavy tails on the drawn growth rate.
    RW_SD               = 0.0123,       # HELD
    REGIME_SHIFT_SD     = 0.042,        # HELD.  Flat in the horizon, so it is not what makes the
                                        # far horizons wide, and it is the one term that prices a
                                        # step in the reporting system itself.  Supported again:
                                        # ZERO retrospective revisions across the seven new rows
                                        # since the 2026-12-22 commit (70338dd -> bc54036), and
                                        # zero in every weekly audit before it.
    WIN_SHOCK_SD        = 0.075,        # HELD.  Per-window reporting shock, SHARED between cases
                                        # and deaths because they come out of the same sitrep.
    K_DAY_CASES         = 44.0,         # [CHANGED 38 -> 44; evidence G] NegBin k per day measured
                                        # 64.8 / 37.8 / 49.1 / 55.2 / 35.9 / 31.3 over the last
                                        # 14 / 21 / 28 / 35 / 56 / 84 days; the standing rule (mean
                                        # of the 21-56 day readings) gives 44.5.  Day-to-day case
                                        # dispersion has FALLEN (k up) for a second round.
    K_DAY_DEATHS        = 34.0,         # [CHANGED 38 -> 34; evidence G] measured 35.6 / 28.7 /
                                        # 32.6 / 37.4 / 38.5 / 47.4 over the same windows; the
                                        # 21-56 day readings average 34.3.  Deaths day-to-day
                                        # dispersion has RISEN slightly.  The two metrics moving
                                        # in opposite directions is why the rule is applied
                                        # mechanically to each rather than to a shared value.

    # --- reporting artefacts -------------------------------------------------------------------
    MISS_PROB           = 0.05,         # P(the horizon Sunday itself carries no sitrep).
                                        # [evidence H] 11 of the 226 days from 2026-05-14 to the
                                        # anchor carry no confirmed-count row (4.87%); Sundays
                                        # reported 31 of 32.  HELD.
    MISS_TWO_DAY_SHARE  = 0.25,
    MISS_PROB_HOLIDAY   = 0.08,         # [CHANGED 0.11 -> 0.08]  P(no sitrep) for a horizon Sunday
                                        # whose window contains a major public holiday.  ONLY +1
                                        # is flagged this round: its window 2026-12-26..2027-01-03
                                        # contains New Year's Day.  Christmas Day is the ANCHOR
                                        # DATE itself and so falls in no window at all; +2, +3 and
                                        # +4 are ordinary.
                                        # WHY IT COMES DOWN.  Last round raised it to 0.11 on the
                                        # 2026-12-19 row, which carried recovered and isolation but
                                        # no confirmed counts, and on the belief -- stated in that
                                        # round's model file -- that such rows "are never
                                        # backfilled".  BOTH HALVES OF THAT WERE WRONG.  2026-12-19
                                        # now carries 13637 / 6843: it was filled at the very next
                                        # sync.  The new PART S backfill audit walks all 20 git
                                        # revisions of the series and separates two things the
                                        # earlier rounds conflated:
                                        #   - a TAIL blank (a dated row beyond the version's last
                                        #     confirmed date) is just the 3-4 day confirmation lag
                                        #     and is filled at the next sync;
                                        #   - an INTERIOR blank (a date at or before the version's
                                        #     last confirmed date) is a real gap: 14 of those have
                                        #     ever been seen, 3 were later backfilled and 11 never
                                        #     were, a 21% backfill rate.
                                        # 2026-12-19 was a TAIL blank, and 2026-12-26 / 2026-12-27
                                        # are tail blanks now.  The rate that actually bears on a
                                        # horizon date is the INTERIOR-blank rate, which is the
                                        # 4.87% already in MISS_PROB.  0.08 keeps a genuine
                                        # holiday premium -- the confirmation lag HAS visibly
                                        # lengthened (two trailing partial rows this sync against
                                        # one last sync and zero in every sync before that) -- but
                                        # it no longer prices a backfill belief that the data
                                        # refuted.
                                        # Because the metric is CUMULATIVE a sitrep missed INSIDE a
                                        # window is absorbed by the next row and changes nothing;
                                        # only a missing row ON the horizon date matters.
    WIN_SHOCK_SD_HOLIDAY = 0.095,       # HELD.  The +1 window still contains New Year's Day AND
                                        # the two already-elapsed but still unprinted days
                                        # 2026-12-26 and 2026-12-27, whose counts are determined
                                        # but unknown; that is reporting uncertainty specific to
                                        # this window and it is left priced at the wider value.
    HOLIDAY_DEFER_MEAN  = 0.015,        # [CHANGED 0.025 -> 0.015] the mean fraction of a HOLIDAY
                                        # window's expected count deferred into the FOLLOWING
                                        # window.  Deferral is a TRANSFER: it subtracts from one
                                        # window and adds the same amount to the next, so it leaves
                                        # the +4 CUMULATIVE untouched on every path and only
                                        # reshapes the middle.
                                        # WHY IT COMES DOWN.  Last round this was declared outright
                                        # because "the series contains no December".  It now
                                        # contains Christmas, and the measurement (evidence T) is
                                        # that the holiday did NOT depress the weekly reported
                                        # count: the 7 days ending Christmas Day printed 435 cases
                                        # and 266 deaths against 408 and 225 in the 7 days before,
                                        # i.e. +6.6% and +18.2%, and the 7-day case rate ROSE from
                                        # 58.29 to 62.14/day.  What did happen is confined to
                                        # Christmas Day itself (+55 cases against a 64.7/day base,
                                        # -15%) and to the publication lag.  One slow day out of
                                        # nine, with the slack taken up inside the same window, is
                                        # worth roughly 1.5%, not 2.5%.  New Year's Day sits on day
                                        # 7 of the 9-day +1 window, so two further days remain
                                        # inside the window to absorb it.
                                        # The generator prints the holiday-free counterfactual
                                        # beside the shipped numbers so the two can be separated.
    HOLIDAY_DEFER_SD    = 0.050,        # [CHANGED 0.060 -> 0.050] its per-path spread, truncated
                                        # to [-0.08, +0.25].  Narrowed with the mean and for the
                                        # same reason: the Christmas observation replaced a
                                        # declared quantity with a measured one.  It is NOT
                                        # narrowed further, because one holiday is one observation
                                        # and New Year in DRC need not behave like Christmas.
    HOLIDAY_DEFER_CLIP  = (-0.08, 0.25),
    DEATH_ONLY_MISS_PROB = 0.010,       # ZERO deaths-only and ZERO cases-only blanks in the
                                        # 226-day record (evidence H): when the confirmed columns
                                        # are blank, BOTH are blank.  Token rate kept.
    DUMP_HAZARD         = 0.0030,       # per day: ONE bulk reclassification in the usable record
                                        # (2026-07-22, +369 in a day against a 65.6/day trailing
                                        # mean), 156 dump-free days since.  HELD.
    DUMP_MEDIAN         = 250.0,
    DUMP_LOGSD          = 0.55,
    DUMP_DEATH_SHARE    = 0.60,         # the 2026-07-22 step's own within-step ratio was 0.64

    # --- the dip knob, measured and LEFT AT 1.000 -----------------------------------------------
    #     Evidence J.  THERE IS NO DIP THIS ROUND -- it reverted.  The last 7 days run at 1.066x
    #     their own prior-7-day base for cases (the 60.6th percentile of 203 comparable pairs,
    #     against the 12.8th last round) and 1.182x for deaths (the 71.4th, against the 9.2nd).
    #     Over 3 days 0.926 (30.9th) and 1.057 (52.7th); over 2 days 1.026 and 1.382.
    #     The dip-conditional regression (slope +0.750 for cases, corr +0.686, 104 plateau
    #     origins) now predicts 59.22 cases/day over the next 9 days and 35.91 deaths/day; the
    #     shipped model's own central +1 rates are about 61.2 and 36.4/day, so the model sits
    #     3.3% and 1.4% ABOVE it.  That gap is NOT closed with a knob: the regression's intercept
    #     embeds the average plateau-era decay over ALL 104 origins, which is a different and
    #     slower-moving quantity than the live trend, its effective n is about 12, and last round
    #     the equivalent gap pointed the other way and the model was still 8% low.  It is carried
    #     instead as a named downside risk in the reasoning file.
    DIP_REBOUND_ADJ     = 1.000,
)

QLEVELS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50,
           0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]
QNAMES  = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
           "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]


# ---------------------------------------------------------------------------------------------
def load_series(cutoff):
    """{date: value} for confirmed cases and confirmed deaths, DRC rows on or before `cutoff`."""
    cases, deaths = {}, {}
    with SERIES.open() as fh:
        for r in csv.DictReader(fh):
            if r["nom"] != "DRC":
                continue
            d = dt.date.fromisoformat(r["date"])
            if d > cutoff:
                continue
            if r["national_cumulative_confirmed_cases"].strip():
                cases[d] = int(r["national_cumulative_confirmed_cases"])
            if r["national_cumulative_confirmed_deaths"].strip():
                deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    return cases, deaths


def frame(forecast_date, cutoff=None):
    """anchor_date, anchor values, and the first four Sundays strictly after forecast_date."""
    cutoff = cutoff or forecast_date
    cases, deaths = load_series(cutoff)
    anchor = max(max(cases), max(deaths))
    ac = cases[max(d for d in cases if d <= anchor)]
    ad = deaths[max(d for d in deaths if d <= anchor)]
    hs, d = [], forecast_date + dt.timedelta(days=1)
    while len(hs) < 4:
        if d.weekday() == 6:
            hs.append(d)
            d += dt.timedelta(days=7)
        else:
            d += dt.timedelta(days=1)
    return {"anchor_date": anchor, "anchor_cases": ac, "anchor_deaths": ad,
            "horizons": hs, "cases": cases, "deaths": deaths}


# ---------------------------------------------------------------------------------------------
def _window_rate(series, anchor, W):
    """gap-aware mean reported units/day over the W days ending at `anchor`."""
    his = [d for d in series if d <= anchor]
    los = [d for d in series if d <= anchor - dt.timedelta(days=W)]
    if not his or not los:
        return None
    hi, lo = max(his), max(los)
    span = (hi - lo).days
    return (series[hi] - series[lo]) / span if span > 0 else None


def _qp_growth(series, anchor, W):
    """Interval-censored quasi-Poisson fit of log(daily rate) = a + r*t over the last W days."""
    ds = sorted(d for d in series if anchor - dt.timedelta(days=W) <= d <= anchor)
    iv = []
    for a, b in zip(ds, ds[1:]):
        n = (b - a).days
        iv.append(((b - anchor).days - (n - 1) / 2.0, n, series[b] - series[a]))
    if len(iv) < 4 or sum(y for _, _, y in iv) <= 0:
        return None
    r = 0.0
    a0 = math.log(max(sum(y for _, _, y in iv) / sum(n for _, n, _ in iv), 1e-6))
    for _ in range(200):
        g = np.zeros(2); H = np.zeros((2, 2))
        for mid, n, y in iv:
            mu = n * math.exp(a0 + r * mid)
            g += np.array([y - mu, mid * (y - mu)])
            H += np.array([[mu, mid * mu], [mid * mu, mid * mid * mu]])
        try:
            step = np.linalg.solve(H, g)
        except np.linalg.LinAlgError:
            return None
        a0 += step[0]; r += step[1]
        if max(abs(step)) < 1e-12:
            break
    return r if abs(r) < 0.25 else None


def _qp_growth_drop_influential(series, anchor, W, r_full):
    ds = sorted(d for d in series if anchor - dt.timedelta(days=W) <= d <= anchor)
    best, bestd = r_full, None
    for d in ds[1:]:
        sub = {k: v for k, v in series.items() if k != d}
        r = _qp_growth(sub, anchor, W)
        if r is None:
            continue
        if abs(r - r_full) > abs(best - r_full) or bestd is None:
            best, bestd = r, d
    return best


def _weekday_rel(series, anchor, shrink, days=56):
    ds = sorted(d for d in series if anchor - dt.timedelta(days=days) <= d <= anchor)
    buckets = {i: [] for i in range(7)}
    for a, b in zip(ds, ds[1:]):
        if (b - a).days == 1:
            buckets[b.weekday()].append(series[b] - series[a])
    allv = [x for v in buckets.values() for x in v]
    if len(allv) < 14:
        return {i: 1.0 for i in range(7)}
    g = float(np.mean(allv))
    rel = {i: (float(np.mean(buckets[i])) / g if buckets[i] and g > 0 else 1.0) for i in range(7)}
    m = float(np.mean(list(rel.values())))
    rel = {i: v / m for i, v in rel.items()}
    return {i: 1.0 + shrink * (v - 1.0) for i, v in rel.items()}


def _rho_weekly(cases, deaths, anchor, nweeks=18):
    """Weekly deaths/cases on the ANCHOR-ALIGNED grid, newest first."""
    out = []
    for k in range(nweeks):
        hi = anchor - dt.timedelta(days=7 * k)
        lo = hi - dt.timedelta(days=7)
        if lo < min(cases):
            break
        c = (cases[max(d for d in cases if d <= hi)]
             - cases[max(d for d in cases if d <= lo)])
        dd = (deaths[max(d for d in deaths if d <= hi)]
              - deaths[max(d for d in deaths if d <= lo)])
        if c > 0 and dd > 0:
            out.append(dd / c)
    return out


def _rho_slope(rhos, n):
    """OLS slope of log(rho) on week index over the newest n weekly ratios (per week)."""
    if len(rhos) < n:
        return None
    v = np.asarray(rhos[:n], dtype=float)
    x = np.arange(n - 1, -1, -1, dtype=float)          # increasing in time; x[0] = anchor week
    A = np.vstack([np.ones_like(x), x]).T
    beta, *_ = np.linalg.lstsq(A, np.log(v), rcond=None)
    return float(beta[1])


def _rho_fitted_level(rhos, n):
    """The value the log(rho)-on-week regression fits AT the anchor week, over n weeks."""
    if len(rhos) < n:
        return None
    v = np.asarray(rhos[:n], dtype=float)
    x = np.arange(n - 1, -1, -1, dtype=float)
    A = np.vstack([np.ones_like(x), x]).T
    b, *_ = np.linalg.lstsq(A, np.log(v), rcond=None)
    return float(math.exp(b[0] + b[1] * x[0]))


def estimate(fr, P=PARAMS):
    """Deterministic central path: L0 (cases/day at the anchor), r0 (per-day), rho0, rho_beta."""
    anchor, cases, deaths = fr["anchor_date"], fr["cases"], fr["deaths"]

    # --- case growth ---------------------------------------------------------------------
    num = den = 0.0
    fits, fits_robust = {}, {}
    for W, w in P["GROWTH_WEIGHTS"].items():
        r = _qp_growth(cases, anchor, W)
        fits[W] = r
        use = r
        if P.get("GROWTH_DROP_MAX_INFLUENCE") and r is not None:
            use = _qp_growth_drop_influential(cases, anchor, W, r)
            fits_robust[W] = use
        if use is not None:
            num += w * use; den += w
    r_fit = num / den if den > 0 else 0.0
    r0 = (1.0 - P["GROWTH_PERSISTENCE_WEIGHT"]) * r_fit

    # --- case level ----------------------------------------------------------------------
    num = den = 0.0
    lvl = {}
    for W, w in P["LEVEL_WEIGHTS"].items():
        raw = _window_rate(cases, anchor, W)
        if raw is None:
            continue
        rec = raw * math.exp(r0 * W / 2.0)
        lvl[W] = {"raw": raw, "recentred": rec, "weight": w}
        num += w * rec; den += w
    L0 = (num / den if den > 0 else 1.0) * P.get("DIP_REBOUND_ADJ", 1.0)

    # --- ratio drift ---------------------------------------------------------------------
    rhos_wk = _rho_weekly(cases, deaths, anchor)
    slopes = {}
    num = den = 0.0
    for n, w in P["RHO_SLOPE_WEIGHTS"].items():
        s = _rho_slope(rhos_wk, n)
        slopes[n] = s
        if s is not None:
            num += w * s; den += w
    beta_fit_raw = num / den if den > 0 else 0.0
    cap = P.get("RHO_BETA_CAP")
    beta_fit = (max(-cap, min(cap, beta_fit_raw)) if cap is not None else beta_fit_raw)
    beta = ((1.0 - P["RHO_PERSISTENCE_WEIGHT"]) * beta_fit
            if P.get("RHO_BETA") is None else float(P["RHO_BETA"]))

    # --- ratio level A: recentred trailing windows ---------------------------------------
    num = den = 0.0
    rhos = {}
    for W, w in P["RHO_WEIGHTS"].items():
        rc = _window_rate(cases, anchor, W)
        rd = _window_rate(deaths, anchor, W)
        if not rc or rd is None:
            continue
        raw = rd / rc
        # a trailing W-day ratio estimates rho at the window MIDPOINT, W/2 days = W/14 weeks back
        rec = raw * (math.exp(beta * W / 14.0) if P.get("RHO_RECENTRE") else 1.0)
        rhos[W] = {"raw": raw, "recentred": rec, "weight": w}
        num += w * rec; den += w
    rho_win = num / den if den > 0 else 0.5

    # --- ratio level B: the regression-fitted value AT the anchor week --------------------
    num = den = 0.0
    fitlv = {}
    if len(rhos_wk) >= P.get("RHO_FIT_MIN_WEEKS", 0):
        for n, w in P.get("RHO_FIT_WEIGHTS", {}).items():
            v = _rho_fitted_level(rhos_wk, n)
            fitlv[n] = v
            if v is not None:
                num += w * v; den += w
    rho_fit = num / den if den > 0 else None

    fb = P.get("RHO_FIT_BLEND", 0.0)
    rho = rho_win if (rho_fit is None or fb <= 0) else (1.0 - fb) * rho_win + fb * rho_fit
    rho = min(max(rho, P["RHO_CLIP"][0]), P["RHO_CLIP"][1])

    return {"L0": L0, "r0": r0, "r_fit": r_fit, "rho": rho,
            "rho_window_blend": rho_win, "rho_fitted_blend": rho_fit,
            "rho_fitted_levels": fitlv,
            "rho_beta": beta, "rho_beta_fit": beta_fit,
            "rho_beta_fit_raw": beta_fit_raw, "rho_slopes": slopes,
            "rho_weekly": rhos_wk,
            "growth_fits": fits, "growth_fits_robust": fits_robust,
            "level_windows": lvl, "rho_windows": rhos,
            "weekday_cases": _weekday_rel(cases, anchor, P["WEEKDAY_SHRINK"]),
            "weekday_deaths": _weekday_rel(deaths, anchor, P["WEEKDAY_SHRINK"])}


# ---------------------------------------------------------------------------------------------
def simulate(fr, est, n_paths=200_000, seed=20261229, P=PARAMS):
    """Joint predictive distribution over the four reported increments.

    One draw per path of: level multiplier, growth rate, regime shift, ratio level, ratio slope,
    holiday deferral; one continuous random walk; one shock per window shared by cases and
    deaths.  `new` and `cumulative` are accumulated ON EACH PATH, so the four horizons are
    dependent and cumulative = anchor + cumsum(new) holds path-by-path.
    """
    rng = np.random.default_rng(seed)
    anchor, hs = fr["anchor_date"], fr["horizons"]
    days = [anchor + dt.timedelta(days=i + 1) for i in range((hs[-1] - anchor).days)]
    nd = len(days)
    widx = np.zeros(nd, dtype=int)
    for i, d in enumerate(days):
        widx[i] = next(k for k, h in enumerate(hs) if d <= h)
    tday = np.arange(1, nd + 1, dtype=float)

    N = n_paths
    lvl = np.exp(rng.normal(0.0, P["LEVEL_LOGSD"], N))
    t5 = rng.standard_t(P["GROWTH_DF"], N) / math.sqrt(P["GROWTH_DF"] / (P["GROWTH_DF"] - 2.0))
    r = est["r0"] + P["GROWTH_SD"] * t5
    r = np.clip(r, est["r0"] - 0.12, est["r0"] + 0.12)   # numerical guard only
    regime = np.exp(rng.normal(0.0, P["REGIME_SHIFT_SD"], N))

    lam = math.log(P["DAMP"]) / 7.0
    cumdamp = tday.copy() if lam == 0.0 else (np.exp(lam * tday) - 1.0) / lam
    drift = np.outer(r, cumdamp)

    rw = np.cumsum(rng.normal(0.0, P["RW_SD"], (N, nd)), axis=1)

    wd_c = np.array([est["weekday_cases"][d.weekday()] for d in days])
    wd_d = np.array([est["weekday_deaths"][d.weekday()] for d in days])

    inten = est["L0"] * (lvl * regime)[:, None] * np.exp(drift + rw) * wd_c[None, :]

    # A window is a HOLIDAY window if it contains 25 December or 1 January.
    hol = np.zeros(4, dtype=bool)
    for k, h in enumerate(hs):
        st = anchor + dt.timedelta(days=1) if k == 0 else hs[k - 1] + dt.timedelta(days=1)
        span = [st + dt.timedelta(days=i) for i in range((h - st).days + 1)]
        hol[k] = any((d.month, d.day) in ((12, 25), (1, 1)) for d in span)
    ws_sd = np.where(hol, P.get("WIN_SHOCK_SD_HOLIDAY", P["WIN_SHOCK_SD"]), P["WIN_SHOCK_SD"])
    wshock = np.exp(rng.normal(0.0, 1.0, (N, 4)) * ws_sd[None, :])[:, widx]
    mu_c = inten * wshock

    # ---- the ratio path: a DAMPED central drift plus a per-path level, slope and window noise
    s5 = rng.standard_t(5, N) / math.sqrt(5 / 3.0)
    slope = est["rho_beta"] + P["RHO_SLOPE_SD"] * s5          # per week, both signs
    rho_lvl = np.exp(rng.normal(0.0, P.get("RHO_LEVEL_LOGSD", 0.0), N))
    lam_r = math.log(P["RHO_DAMP"]) / 7.0
    wk_damped = (tday.copy() if lam_r == 0.0 else (np.exp(lam_r * tday) - 1.0) / lam_r) / 7.0
    eps = rng.normal(0.0, P["RHO_EPS_SD"], (N, 4))[:, widx]
    rho_d = np.clip(est["rho"] * rho_lvl[:, None] * np.exp(np.outer(slope, wk_damped) + eps),
                    P["RHO_CLIP"][0], P["RHO_CLIP"][1])

    mp = np.where(hol, P.get("MISS_PROB_HOLIDAY", P["MISS_PROB"]), P["MISS_PROB"])
    for k in range(3):
        miss = rng.random(N) < mp[k]
        two = miss & (rng.random(N) < P["MISS_TWO_DAY_SHARE"])
        hidx = (hs[k] - anchor).days - 1
        for off in (0, 1):
            sel = two if off else miss
            j = hidx - off
            if j >= 0:
                mu_c[sel, j] = 0.0
                mu_c[sel, hidx + 1] += inten[sel, j] * wshock[sel, hidx + 1]
    # The FINAL horizon has no following window to push a missed sitrep into: if the horizon date
    # itself carries no row, the reported cumulative on that date is the last row at or before it,
    # so the increment is simply short by the missed day(s) and is never made up inside the
    # forecast.  Horizons +1..+3 above push the missed day forward; this branch does not, which is
    # the correct asymmetry and slightly fattens the LOWER tail at +4 only.
    miss = rng.random(N) < mp[3]
    two = miss & (rng.random(N) < P["MISS_TWO_DAY_SHARE"])
    hidx = (hs[3] - anchor).days - 1
    for off in (0, 1):
        sel = two if off else miss
        j = hidx - off
        if j >= 0:
            mu_c[sel, j] = 0.0

    out_c = np.zeros((N, 4)); out_d = np.zeros((N, 4))
    dev = np.ones((N, 4))
    mu_win_c = np.zeros((N, 4))
    for k in range(4):
        mu_win_c[:, k] = mu_c[:, widx == k].sum(axis=1)

    # ---- HOLIDAY DEFERRAL: a transfer from a holiday window into the next -------------------
    defer_f = np.zeros((N, 4))
    if P.get("HOLIDAY_DEFER_SD", 0.0) > 0 or P.get("HOLIDAY_DEFER_MEAN", 0.0) != 0:
        lo_c, hi_c = P.get("HOLIDAY_DEFER_CLIP", (-0.10, 0.25))
        for k in range(4):
            if hol[k] and k < 3:                 # nothing to defer out of the LAST window
                defer_f[:, k] = np.clip(
                    rng.normal(P["HOLIDAY_DEFER_MEAN"], P["HOLIDAY_DEFER_SD"], N), lo_c, hi_c)
    moved = mu_win_c * defer_f
    mu_win_c = mu_win_c - moved
    mu_win_c[:, 1:] += moved[:, :-1]
    mu_win_c = np.maximum(mu_win_c, 1e-9)

    for k in range(4):
        n_days = int((widx == k).sum())
        m = mu_win_c[:, k]
        kk = P["K_DAY_CASES"] * n_days
        p = kk / (kk + np.maximum(m, 1e-9))
        c = rng.negative_binomial(kk, p)
        out_c[:, k] = c
        dev[:, k] = np.where(m > 0, c / np.maximum(m, 1e-9), 1.0)

    lag = P["DEATH_LAG_DAYS"]
    if lag > 0:
        inten_lag = np.empty_like(inten)
        inten_lag[:, lag:] = inten[:, :-lag]
        inten_lag[:, :lag] = est["L0"] * (lvl * regime)[:, None] * np.ones((1, lag))
    else:
        inten_lag = inten
    wd_adj = (wd_d / np.maximum(wd_c, 1e-9))[None, :]
    mu_d_day = rho_d * inten_lag * wshock * wd_adj
    mu_win_d = np.zeros((N, 4))
    for k in range(4):
        mu_win_d[:, k] = mu_d_day[:, widx == k].sum(axis=1)
    moved_d = mu_win_d * defer_f                 # deaths are deferred with the same fraction:
    mu_win_d = mu_win_d - moved_d                # they come out of the same sitrep
    mu_win_d[:, 1:] += moved_d[:, :-1]
    mu_win_d = np.maximum(mu_win_d, 1e-9)
    for k in range(4):
        n_days = int((widx == k).sum())
        m = mu_win_d[:, k] * dev[:, k] ** P["DEATH_CASE_NOISE_SHARE"]
        kk = P["K_DAY_DEATHS"] * n_days
        p = kk / (kk + np.maximum(m, 1e-9))
        out_d[:, k] = rng.negative_binomial(kk, p)

    for k in range(3):
        miss = rng.random(N) < P["DEATH_ONLY_MISS_PROB"]
        shift = out_d[:, k] / max((widx == k).sum(), 1)
        out_d[miss, k] -= shift[miss]
        out_d[miss, k + 1] += shift[miss]

    for k in range(4):
        n_days = int((widx == k).sum())
        hit = rng.random(N) < (1.0 - (1.0 - P["DUMP_HAZARD"]) ** n_days)
        size = np.exp(rng.normal(math.log(P["DUMP_MEDIAN"]), P["DUMP_LOGSD"], N))
        out_c[hit, k] += size[hit]
        out_d[hit, k] += size[hit] * P["DUMP_DEATH_SHARE"]

    out_c = np.maximum(np.round(out_c), 0)
    out_d = np.maximum(np.round(out_d), 0)
    cum_c = fr["anchor_cases"] + np.cumsum(out_c, axis=1)
    cum_d = fr["anchor_deaths"] + np.cumsum(out_d, axis=1)
    return {"new_cases": out_c, "new_deaths": out_d,
            "cum_cases": cum_c, "cum_deaths": cum_d}


def quantiles(sim):
    res = {}
    for metric, newk, cumk in (("cases", "new_cases", "cum_cases"),
                               ("deaths", "new_deaths", "cum_deaths")):
        for typ, key in (("new", newk), ("cumulative", cumk)):
            q = np.quantile(sim[key], QLEVELS, axis=0)
            res[(metric, typ)] = np.round(q).astype(np.int64)
    return res


if __name__ == "__main__":
    fr = frame(dt.date(2026, 12, 29))
    est = estimate(fr)
    print("anchor", fr["anchor_date"], fr["anchor_cases"], fr["anchor_deaths"])
    print("horizons", [str(h) for h in fr["horizons"]],
          [(h - fr["anchor_date"]).days for h in fr["horizons"]])
    print("L0 %.4f  (x7 = %.2f)" % (est["L0"], est["L0"] * 7))
    print("r_fit %.6f  r0 %.6f" % (est["r_fit"], est["r0"]))
    print("rho_slopes", {k: (round(v, 5) if v is not None else None)
                         for k, v in est["rho_slopes"].items()})
    print("rho_beta_fit_raw %.5f  rho_beta_fit %.5f  rho_beta %.5f"
          % (est["rho_beta_fit_raw"], est["rho_beta_fit"], est["rho_beta"]))
    print("rho windows", {k: {kk: round(vv, 5) for kk, vv in v.items()}
                          for k, v in est["rho_windows"].items()})
    print("rho fitted levels", {k: round(v, 5) for k, v in est["rho_fitted_levels"].items()})
    print("rho_window_blend %.5f  rho_fitted_blend %.5f  rho0 %.5f"
          % (est["rho_window_blend"], est["rho_fitted_blend"], est["rho"]))
    print("rho0 x L0 x 7 = %.2f" % (est["rho"] * est["L0"] * 7))
