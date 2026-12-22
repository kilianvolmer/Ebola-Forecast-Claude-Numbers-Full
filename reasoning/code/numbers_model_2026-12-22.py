#!/usr/bin/env python3
"""THE MODEL for the DRC reported-confirmed numbers forecast, round 2026-12-22.

Holds (a) the named PARAMS block -- every judgment call in this forecast is one of these --
(b) the estimator `estimate()` and (c) the Monte Carlo `simulate()`.  Imported UNCHANGED by the
generator (numbers_forecast_2026-12-22.py) and by the rolling-origin backtest
(numbers_backtest_2026-12-22.py), so everything scored below is exactly the procedure that ships.

Forecasts REPORTED CONFIRMED counts only -- what the DRC national INSP sitrep series prints on a
horizon date.  No under-reporting correction, no infection model, nothing clinical, laboratory
or operational anywhere in this file.

Evidence: reasoning/code/numbers_evidence_2026-12-22.json  (PART letters)

ENGINE CARRIED FORWARD VERBATIM from numbers_model_2026-12-15.py: load_series, frame,
_window_rate, _qp_growth, _qp_growth_drop_influential, _weekday_rel, _rho_weekly, _rho_slope,
_rho_fitted_level, estimate, simulate, quantiles are byte-identical.  ONLY the PARAMS block
moves this round, and every move is listed in the reasoning file section 5.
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
    #     Evidence A, cases/day over the W days ending at the anchor 2026-12-18 (a FRIDAY):
    #        W =    5     7     9    10    12    14    18    21    24    28    35    42    56
    #     c/day  57.6  58.3  58.8  61.0  60.5  64.1  63.3  62.5  64.4  64.4  64.3  64.0  65.9
    #     The five level windows read 58.29 / 61.00 / 64.14 / 62.48 / 64.43 -- a top-to-bottom
    #     spread of 10.5%, the WIDEST since early October and nearly three times last round's
    #     3.8%.  That spread is itself the story of the round: the short windows are low and the
    #     long windows are where they have been all autumn.  Raw blend 62.07/day; after
    #     recentring at r0 it is 60.56/day = 424.0/week, against last round's 65.19/day =
    #     456.3/week -- a 7.1% step down in the level estimate.
    #     Anchor-grid (Friday) weeks newest first:
    #        408 / 490 / 414 / 492 / 446 / 438 / 464 / 538 / 461 / 501 / 472 / 453
    #     Sunday-grid weeks (to 2026-12-13): 438 / 474 / 480 / 454 / 442 / 458 / 472 / 508.
    #     NO weekly slope on either grid reaches |t| = 2: Friday grid -0.0393 (4 wk, t -0.80),
    #     -0.0070 (6, -0.33), -0.0207 (8, -1.56), -0.0154 (10, -1.78), -0.0086 (12, -1.33),
    #     -0.0025 (14, -0.38), -0.0115 (16, -1.90); Sunday grid -0.0120 (4, -0.56), +0.0012
    #     (6, +0.12), -0.0101 (8, -1.46), -0.0067 (10, -1.44), +0.0024 (12, +0.39).
    #     HELD on the equal five-window blend for an eighth round.  Deliberately NOT re-weighted
    #     toward the long windows to "defend" the level, and not toward the short ones to chase
    #     the dip: the equal blend is what has been scored, and it already sits 6.5% below the
    #     14-day rate and 3.9% above last week's 408.
    LEVEL_WEIGHTS       = {7: 0.20, 10: 0.20, 14: 0.20, 21: 0.20, 28: 0.20},

    # --- central growth: weights on interval-censored quasi-Poisson fits (evidence C) ---------
    #     The six case fits at this anchor, per day (weekly factor in brackets):
    #        W = 10  -0.022872 (x0.852)   W = 28  -0.005176 (x0.964)
    #        W = 14  -0.026444 (x0.831)   W = 42  -0.000907 (x0.994)
    #        W = 21  -0.002806 (x0.981)   W = 56  -0.003000 (x0.979)
    #     Weighted r_fit = -0.008695/day (weekly x0.9409).  ALL SIX ARE NEGATIVE, which has not
    #     happened in this task's record; last round the weighted fit was -0.002893.
    #     Weights HELD for a tenth round.
    GROWTH_WEIGHTS      = {10: 0.10, 14: 0.15, 21: 0.20, 28: 0.25, 42: 0.15, 56: 0.15},
    GROWTH_DROP_MAX_INFLUENCE = False,      # robustness variant, priced in the backtest, not shipped

    # --- shrinkage of the fitted trend toward the naive persistence baseline (r = 0) ----------
    #     r_fit = -0.008695/day; 0.65 keeps 35% -> r0 = -0.0030433/day (weekly x0.9789).
    #     HELD at 0.65 for an eighth round, on five re-measured arguments -- and note that THIS
    #     ROUND ONE OF THEM HAS FLIPPED relative to last round, in the direction of believing
    #     the decline more, not less:
    #      (i)   THE FIT NO LONGER RESTS ON ONE DAY, AND THE ANCHOR DAY IS HOLDING IT UP.
    #            Dropping the single most influential day makes every window fit MORE negative,
    #            not less: W14 -0.0264 -> -0.0389, W21 -0.0028 -> -0.0060, W28 -0.0052 ->
    #            -0.0069, W42 -0.0009 -> -0.0015, W56 -0.0030 -> -0.0034 (evidence K).  The most
    #            influential day in the 28-day window is the ANCHOR DAY 2026-12-18, which printed
    #            +73 cases against a ~55/day trailing base -- an UPSIDE outlier (relative 1.317,
    #            86th percentile of all days, 85th of the record's 20 Fridays, evidence I).  Last
    #            round the same test found a single day creating the trend; this round no single
    #            day can remove it.  That is an argument for keeping SOME of the fit, and it is
    #            why the shrinkage is not raised.
    #      (ii)  BUT THE WEEKLY GRIDS ARE STILL FLAT.  No weekly slope on either grid, at any
    #            window from 4 to 16 weeks, reaches |t| = 2 (listed above).  And the 14-day
    #            step test is NULL: the last 14 days run at 64.14 cases/day against 64.71 over
    #            the 14 before, ratio 0.991 (deaths 0.994).  The whole signal lives in the LAST
    #            SEVEN DAYS: 58.29/day against 64.57 over the prior 14, ratio 0.903.
    #      (iii) WEEKLY MOVES MEAN-REVERT, HARD.  Lag-1 autocorrelation of week-on-week case log
    #            changes is -0.374 over 19 changes, -0.344 over 16 and -0.596 over the last 12
    #            (evidence M).  The 7 days before the dip were the HIGHEST week in a month
    #            (490), so part of the "drop" is that high week coming back.
    #      (iv)  NO PUBLISHED SOURCE CALLS A NATIONAL DECLINE.  ECDC's 2026-12-17 update makes no
    #            trend statement at all; CDC's scenario assessment (2026-11-02) still has
    #            Scenario C most likely and NO indicator at Scenario A.  ECDC's contact
    #            follow-up fell 81.6% -> 74.4% in a week, which can depress REPORTED counts
    #            without any change in transmission -- an ascertainment effect that is real for
    #            this forecast's target but is also the kind of thing that rebounds in January.
    #      (v)   AN INDEPENDENT DIP-CONDITIONAL ESTIMATOR AGREES WITH THE SHIPPED CENTRAL PATH
    #            TO 1.1%.  Regressing log(forward-9-day rate / pre-dip 7-day base) on log(dip)
    #            over 97 plateau origins gives slope +0.766, corr +0.689 (deaths +0.772, +0.664)
    #            -- dips in this series mostly PERSIST rather than rebound.  From today's dip
    #            that fitted model predicts 59.06 cases/day over the next 9 days; the shipped
    #            model's own central +1 rate is 59.72/day (evidence J).  Two independent routes,
    #            1.1% apart.  Deaths: 33.51/day fitted against 34.32 shipped, 2.4% apart, with
    #            the shipped value the higher -- which is the right side to err on given that
    #            the deaths medians have run LOW on the plateau (bias +0.05..+0.09 in logs).
    GROWTH_PERSISTENCE_WEIGHT = 0.65,
    DAMP                = 0.85,         # per week: the drawn growth rate decays toward 0,
                                        # symmetrically, so a drawn rebound damps as a drawn
                                        # decline does -- no direction is privileged.  HELD.

    # =========================================================================================
    # reported deaths / reported cases
    # =========================================================================================
    #  WHERE THE RATIO STANDS.  Last round's estimator -- recentred trailing windows blended
    #  40/60 with a regression-fitted level read AT the anchor week -- shipped rho0 = 0.57571.
    #  IT WAS SCORED AND IT HELD: over the 6 of 8 days of its +1 window that are now observed,
    #  cases rose 356 and deaths 202, a realised rho of 0.5674 against the shipped 0.5758
    #  (1.5% high).  The pure mean-reversion reading it was tested against predicted 0.5451
    #  (4% low), so the blend beat mean reversion.  The whole estimator is therefore HELD this
    #  round, with no structural change; only the inputs move.
    #
    #  WHAT THE INPUTS SAY NOW.  Weekly rho on the anchor (Friday) grid, newest first:
    #     0.5515 0.5837 0.6377 0.5081 0.5448 0.5251 0.5259 0.4740 0.5792 0.4411 0.4979 0.5033
    #     0.4693 0.4770 0.5127 0.4714 0.5257 0.5431 0.5615 0.5514   (20 complete weekly ratios)
    #   1. THE DRIFT IS STILL THERE.  log(weekly rho) on week number, anchor grid:
    #      +0.0157 (4 wk, t +0.31), +0.0194 (6, +1.00), +0.0249 (8, +2.28), +0.0211 (10, +2.14),
    #      +0.0167 (12, +2.42), +0.0163 (14, +3.24), +0.0134 (16, +3.31), +0.0082 (18, +2.20).
    #      All eight positive; the long windows again at |t| > 2.
    #   2. MEAN REVERSION POINTS DOWN.  Regressing log(rho over the NEXT 9 days / trailing 7-day
    #      rho) on log(trailing 7-day rho) over 97 plateau origins gives slope -0.530
    #      (corr -0.519); from today's rho7 = 0.5515 it predicts 0.5366.
    #   3. THE TRAILING WINDOWS: 7 d 0.5515, 14 d 0.5690, 28 d 0.5682, 56 d 0.5412.  Unlike last
    #      round NONE of them is at an extreme of its own record -- the two-week burst that
    #      distorted the short windows has washed out.
    #   4. THE FITTED LEVELS AT THE ANCHOR WEEK: N = 8 / 10 / 12 / 14 / 16 ->
    #      0.59133 / 0.58764 / 0.57950 / 0.57851 / 0.57115; blend 0.58163.
    #   5. AN INDEPENDENT SOURCE.  ECDC's 2026-12-17 update reports +435 confirmed cases and
    #      +264 deaths since its 2026-12-10 update, a ratio of 0.607, and its cumulative totals
    #      13 392 / 6 710 "as of 16 December (data to 15 December)" reproduce the in-repo
    #      2026-12-15 row EXACTLY.  (Its two increments are each one unit below the in-repo
    #      differences 436 and 265 -- the only numerical disagreement found anywhere, and it is
    #      one unit.)
    #  RESULT: recentred window blend 0.56603, fitted blend 0.58163, rho0 = 0.6 x 0.56603 +
    #  0.4 x 0.58163 = 0.57227 -- which is also, to three decimals, the mean of the last four
    #  weekly ratios (0.5703).  It sits ABOVE the 7-day (0.5515) and 28-day (0.5682) windows and
    #  BELOW the fitted level, and 6.6% above what pure mean reversion alone would give; that
    #  gap is recorded in the reasoning file as the round's main deaths-side downside risk.
    RHO_WEIGHTS         = {7: 0.15, 14: 0.20, 28: 0.35, 56: 0.30},   # HELD
    RHO_RECENTRE        = True,         # a trailing W-day ratio estimates rho at the window
                                        # MIDPOINT, not at the anchor; under a live drift that is
                                        # a downward bias growing with W.  Each window is
                                        # recentred by x exp(beta * W / 14) with the SHRUNK beta.
                                        # HELD.
    RHO_FIT_BLEND       = 0.40,         # HELD -- see the scoring note above.
    RHO_FIT_MIN_WEEKS   = 18,           # GUARD, not a knob: the fitted level is used only when
                                        # the series supplies at least this many complete weekly
                                        # ratios.  The live anchor has 20.  HELD.
    RHO_FIT_WEIGHTS     = {8: 0.20, 10: 0.20, 12: 0.20, 14: 0.20, 16: 0.20},   # HELD
    RHO_SLOPE_WEIGHTS   = {4: 0.10, 6: 0.15, 8: 0.20, 10: 0.20, 12: 0.20, 14: 0.15},   # HELD
                                        # Weighted raw slope beta_fit = +0.019474/week.
    RHO_PERSISTENCE_WEIGHT = 0.65,      # the SAME shrinkage the case growth rate gets.
                                        # beta = 0.35 x 0.019474 = +0.0068159/week.  HELD.
    RHO_DAMP            = 0.70,         # per week; the central drift decays toward zero across
                                        # the window.  HELD.  Over the 30 days to +4 it is worth
                                        # 2.0 weeks of beta, not 4.3, so the central rho reaches
                                        # 0.580 rather than 0.589.
    RHO_BETA            = None,         # estimated from the series by estimate()
    RHO_BETA_CAP        = 0.030,        # a-priori bound on the RAW weighted slope, both signs.
                                        # DOES NOT BIND (beta_fit = +0.01947).  HELD.
    RHO_LEVEL_LOGSD     = 0.030,        # per-path, ALL-WINDOW log-normal multiplier on the ratio
                                        # level: the one term that can produce a PERSISTENT rho
                                        # error, which is the failure mode that cost the
                                        # 2026-12-01 round its 50% band.  HELD -- the deaths
                                        # coverage it was introduced to fix now reads 0.70-0.86
                                        # at 50% over the plateau era, i.e. still a little wide
                                        # but no longer failing, so it is neither raised nor cut.
    RHO_SLOPE_SD        = 0.030,        # per-path ratio slope, t(5), both signs, centred on
                                        # RHO_BETA.  HELD.  At +4 the level and slope terms
                                        # together span rho x ~0.89..1.12 = 0.51..0.65, which
                                        # brackets BOTH a full reversion to the ~0.49 of
                                        # September-October AND the ~0.64 top of the record.
    RHO_EPS_SD          = 0.020,        # per-window ratio noise.  HELD.
    RHO_CLIP            = (0.25, 0.75),
    DEATH_LAG_DAYS      = 0,            # HELD AT 0 -- AND THIS ROUND THAT IS A JUDGMENT, NOT A
                                        # MEASUREMENT.  Re-measured (evidence Q), the coefficient
                                        # of variation of the weekly deaths-to-LAGGED-weekly-cases
                                        # ratio over the last 12 weeks reads
                                        #   L = 0  1      2      3      5      7      14
                                        #   CV 0.0998 0.1408 0.1007 0.0943 0.0763 0.1253 0.1086
                                        # i.e. the MINIMUM has moved from L = 0 (where it has sat
                                        # every round so far) to L = 5.  It is NOT adopted: the
                                        # scan has only 12 weekly points, so the sampling se of a
                                        # CV is about CV/sqrt(2(n-1)) ~ 0.021 and the 0.0998 ->
                                        # 0.0763 gap is ~1.1 se -- not a detection; L = 1 and
                                        # L = 7, the two lags either side of the pattern, are the
                                        # two WORST readings, which is the signature of noise
                                        # rather than of a real lag; and because +2..+4 are whole
                                        # weeks, a 5-day shift inside a near-flat series would
                                        # move the published deaths medians by well under 1%
                                        # anyway.  Recorded here so the reading is not buried.
    DEATH_CASE_NOISE_SHARE = 0.85,      # how strongly deaths track the realised noisy case count

    # --- weekday profile ---------------------------------------------------------------------
    #     Measured over 56 days (evidence D): no weekday signal survives its own sampling error
    #     in either metric, ninth round running, so the relatives are shrunk to a quarter.
    #     +2..+4 are whole weeks and are exactly profile-free.  The +1 window is NINE days
    #     (Sat 2026-12-19 .. Sun 2026-12-27), one of every weekday plus a SECOND Saturday and a
    #     SECOND Sunday.  Their shrunk case relatives are 0.9912 and 1.0112, so the window
    #     carries 9.0024 day-equivalents instead of 9.0000 -- a 0.03% effect, immaterial.
    WEEKDAY_SHRINK      = 0.25,

    # --- spread --------------------------------------------------------------------------------
    #     THE CORE BLOCK IS NO LONGER HELD.  Over the 34 fully-observed horizons from origins on
    #     or after 2026-10-01, the 50% interval covered the outcome 34 times out of 34 for CASES
    #     -- 1.00 at every one of +1..+4 -- and 0.70/0.78/0.75/0.86 for DEATHS.  Nominal is 0.50.
    #     The realised log-error sd by horizon is
    #           cases  0.058 / 0.090 / 0.104 / 0.091   at +1 / +2 / +3 / +4
    #           deaths 0.115 / 0.135 / 0.158 / 0.142
    #     against shipped sds of roughly 0.16 / 0.22 / 0.26 / 0.29 (cases) and 0.17 / 0.22 /
    #     0.26 / 0.30 (deaths).  Last round declined to narrow and said so; the evidence has now
    #     accumulated for a further week and the case intervals are demonstrably ~3x too wide at
    #     the far horizons.  ONE parameter is cut, the one that dominates +3/+4, and nothing
    #     else: see GROWTH_SD.  Everything that carries THIS round's specific risks -- the
    #     holiday block, the level sd, the regime-shift term, the per-window shock -- is held or
    #     raised, so the narrowing is targeted rather than global.
    LEVEL_LOGSD         = 0.061,        # [CHANGED 0.062 -> 0.061] the standing SYMMETRIC
                                        # anchor-day rule this task has used since 2026-11-17:
                                        # widen when the anchor day is an outlier, narrow when it
                                        # is not, linearly in |z|, from a 2026-12-01 base of
                                        # 0.060 at +3.38% per unit |z|.  2026-12-18 prints +73
                                        # cases against a 55.4/day trailing base, relative 1.317;
                                        # against the record's 20 Fridays (mean 1.090, sd 0.474)
                                        # that is z = +0.479, with 85.0% of Fridays BELOW it.
                                        # 0.060 x (1 + 0.0338 x 0.479) = 0.0610.
                                        # DIRECTION MATTERS AND IS RECORDED: this anchor day is
                                        # HIGH, so the level estimate is more likely too high
                                        # than too low -- the mirror image of last round, whose
                                        # anchor day was low and whose +1 medians duly came in
                                        # ~8% ABOVE the (pro-rated) outcome.  The rule stays
                                        # symmetric because applying it one-sidedly would make it
                                        # a forecast of the next print rather than a statement
                                        # about estimation error.
    GROWTH_SD           = 0.0080,       # [CHANGED 0.0146 -> 0.0080]  THE ONE WIDTH CUT.
    GROWTH_DF           = 4,            # WHY: this term enters the log level as GROWTH_SD x
                                        # cumdamp(t), and cumdamp reaches 21.6 days by +4, so at
                                        # 0.0146 it alone contributed ~0.29 in logs at +4 -- more
                                        # than every other term combined, and 3.2x the REALISED
                                        # +4 error sd of 0.091.  Two independent readings say it
                                        # is far too big: (a) the plateau-era calibration above;
                                        # (b) the standard error of the weekly log-slope
                                        # regressions themselves, 0.0064 / 0.0086 / 0.0132 per
                                        # week at N = 12 / 10 / 8 weeks, against 0.0146/day =
                                        # 0.102/week, i.e. the shipped term was 8-16x the
                                        # sampling error of the thing it is meant to represent.
                                        # 0.0080/day = 0.056/week is still 4-9x that sampling
                                        # error -- a deliberately generous allowance for MODEL
                                        # uncertainty, i.e. for the possibility that the dip is
                                        # the start of a real turn and the weekly regressions are
                                        # the wrong model -- and it leaves the +4 growth
                                        # contribution at 0.158 in logs, 1.7x the realised sd.
                                        # The cut is NOT taken all the way to the realised sd:
                                        # the plateau sample is 7-10 highly autocorrelated
                                        # origins, none of which contained a holiday or a
                                        # candidate turning point.  GROWTH_DF = 4 is HELD, so
                                        # the tails of the drawn growth rate stay heavy.
    RW_SD               = 0.0123,       # HELD
    REGIME_SHIFT_SD     = 0.042,        # HELD, and deliberately not cut with GROWTH_SD: it is
                                        # flat in the horizon, so it is not what makes +3/+4 too
                                        # wide, and it is the term that prices a step in the
                                        # reporting system itself.  Supported again: ZERO
                                        # retrospective revisions over the seven new rows since
                                        # the 2026-12-15 commit (7c51c46 -> 70338dd).
    WIN_SHOCK_SD        = 0.075,        # HELD.  Per-window reporting shock, SHARED between cases
                                        # and deaths because they come out of the same sitrep.
    K_DAY_CASES         = 38.0,         # [CHANGED 34 -> 38; evidence G] NegBin k per day measured
                                        # 29.4 / 42.2 / 51.0 / 28.1 / 30.7 / 31.4 over the last
                                        # 14 / 21 / 28 / 35 / 56 / 84 days; the standing rule
                                        # (mean of the 21-56 day readings) gives 38.0.
    K_DAY_DEATHS        = 38.0,         # [CHANGED 37 -> 38; evidence G] measured 25.1 / 30.8 /
                                        # 37.3 / 38.1 / 47.9 / 45.8 over the same windows; the
                                        # 21-56 day readings average 38.5.  Day-to-day death
                                        # dispersion has stopped rising after two rounds of
                                        # falling k (70 -> 59 -> 37 -> 38).

    # --- reporting artefacts -------------------------------------------------------------------
    MISS_PROB           = 0.05,         # P(the horizon Sunday itself carries no sitrep).
                                        # [evidence H] 11 of the 219 days from 2026-05-14 to the
                                        # anchor carry no confirmed-count row (5.0%); Sundays
                                        # reported 30/31 over the record.  HELD for the two
                                        # NON-holiday windows.
    MISS_TWO_DAY_SHARE  = 0.25,
    MISS_PROB_HOLIDAY   = 0.11,         # [CHANGED 0.09 -> 0.11] P(no sitrep) for a horizon Sunday
                                        # whose window contains a major public holiday.  THE
                                        # FLAGGED WINDOWS MOVE AGAIN: +1 (2026-12-19..12-27)
                                        # contains Christmas and +2 (2026-12-28..2027-01-03)
                                        # contains New Year; +3 and +4 are ordinary.  Raised
                                        # because the tempo has VISIBLY already slackened: the
                                        # 2026-12-19 row prints recovered (3849) and isolation
                                        # (909) but NO confirmed case or death count -- the first
                                        # blank confirmed row since 2026-11-02, and the third
                                        # instance in the record of a row that carries the other
                                        # columns but not these two (2026-10-07, 2026-10-08 are
                                        # the others; none of the three was ever backfilled).
                                        # Still declared rather than measured: the series
                                        # contains no December.
                                        # Because the metric is CUMULATIVE a sitrep missed INSIDE
                                        # a window is absorbed by the next day's row and changes
                                        # nothing; only a missing row ON the horizon date matters.
    WIN_SHOCK_SD_HOLIDAY = 0.095,       # the per-window reporting shock for those same two
                                        # windows, 0.075 raised to 0.095.  HELD, declared.
    HOLIDAY_DEFER_MEAN  = 0.025,        # [CHANGED 0.020 -> 0.025] the mean fraction of a HOLIDAY
                                        # window's expected count that is deferred into the
                                        # FOLLOWING window.  Deferral is a TRANSFER: it subtracts
                                        # from one window and adds the same amount to the next,
                                        # so it leaves the +4 CUMULATIVE untouched on every path
                                        # and only reshapes the middle.  Raised a notch on the
                                        # 2026-12-19 evidence above and because Christmas now
                                        # sits inside the BRIDGING +1 window rather than +2.
                                        # ITS VISIBLE CONSEQUENCE, stated so no reader mistakes
                                        # it for epidemiology: together with MISS_PROB_HOLIDAY it
                                        # takes about 3% off the +1 median, leaves +2 roughly
                                        # level (it loses 2.5% of its own and gains 2.5% of +1's,
                                        # which is larger), and adds about 2.5% to +3.  The
                                        # generator prints the holiday-free counterfactual beside
                                        # the shipped numbers so the two separate.
    HOLIDAY_DEFER_SD    = 0.060,        # [CHANGED 0.055 -> 0.060] its per-path spread, truncated
                                        # to [-0.08, +0.25].  This is where the holiday
                                        # uncertainty actually lives: at +1 it is worth about
                                        # +-6% of the window at one sigma, comparable to
                                        # WIN_SHOCK_SD_HOLIDAY on its own.  It is the main reason
                                        # the +1 interval is NOT narrowed this round even though
                                        # the plateau-era +1 case errors have sd 0.058.
    HOLIDAY_DEFER_CLIP  = (-0.08, 0.25),
    DEATH_ONLY_MISS_PROB = 0.010,       # ZERO deaths-only and ZERO cases-only blanks in the
                                        # 219-day record (evidence H): when the confirmed columns
                                        # are blank, BOTH are blank.  Token rate kept.
    DUMP_HAZARD         = 0.0030,       # per day: ONE bulk reclassification in the usable record
                                        # (2026-07-22, +369 in a day against a 65.6/day trailing
                                        # mean), 149 dump-free days since.  HELD.
    DUMP_MEDIAN         = 250.0,
    DUMP_LOGSD          = 0.55,
    DUMP_DEATH_SHARE    = 0.60,         # the 2026-07-22 step's own within-step ratio was 0.64

    # --- the dip knob, measured and LEFT AT 1.000 -----------------------------------------------
    #     Evidence J.  The dip is REAL and deeper than last round's: the last 7 days run at
    #     0.833x their own prior-7-day base for cases (the 12.8th percentile of 196 comparable
    #     pairs) and 0.787x for deaths (the 9.2nd of 196).  Over 5 days 0.921 (27.3rd) and 0.920
    #     (26.3rd); over 3 days 0.931 (32.5th) and 0.793 (12.5th).
    #     IT IS NOT APPLIED AS AN ADJUSTMENT, because the model has ALREADY absorbed it.  The
    #     dip-conditional regression on 97 plateau origins (slope +0.766 for cases, corr +0.689)
    #     predicts 59.06 cases/day over the next 9 days; the shipped model's own central +1 rate
    #     is 59.72/day -- 1.1% apart.  For deaths the fitted value is 33.51/day against a shipped
    #     34.32/day, 2.4% apart, with the shipped value the HIGHER, which is the correct side to
    #     err on given a plateau-era deaths bias of +0.05..+0.09 in logs (medians running low).
    #     A knob that moves the answer by 1-2% in the direction the evidence already points, when
    #     the regression's effective n is ~11 (97 overlapping daily origins / 9), is not worth
    #     applying.  Recorded instead as a named residual risk in the reasoning file section 8.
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
def simulate(fr, est, n_paths=200_000, seed=20261215, P=PARAMS):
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
    fr = frame(dt.date(2026, 12, 22))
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
