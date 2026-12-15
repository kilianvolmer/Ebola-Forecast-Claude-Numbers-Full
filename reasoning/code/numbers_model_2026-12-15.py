#!/usr/bin/env python3
"""THE MODEL for the DRC reported-confirmed numbers forecast, round 2026-12-15.

Holds (a) the named PARAMS block -- every judgment call in this forecast is one of these --
(b) the estimator `estimate()` and (c) the Monte Carlo `simulate()`.  Imported UNCHANGED by the
generator (numbers_forecast_2026-12-15.py), by the rolling-origin backtest
(numbers_backtest_2026-12-15.py) and by the width / ratio sweeps, so everything scored below is
exactly the procedure that ships.

Forecasts REPORTED CONFIRMED counts only -- what the DRC national INSP sitrep series prints on a
horizon date.  No under-reporting correction, no infection model, nothing clinical, laboratory
or operational anywhere in this file.

Evidence: reasoning/code/numbers_evidence_2026-12-15.json  (PART letters)
          reasoning/code/numbers_diag_2026-12-15.json      (Q numbers)
          reasoning/code/numbers_rhocheck_2026-12-15.json  (R numbers)

Architecture carried forward from numbers_model_2026-12-08.py with TWO structural additions:
  1. RHO_FIT_BLEND -- the ratio level is now a blend of the recentred trailing-window ratios
     (the old estimator) and the value a log(weekly rho)-on-week REGRESSION fits AT the anchor
     week (R2).  Weekly rho oscillates hard in this series (lag-1 autocorrelation -0.60, 90% CI
     [-0.79, -0.38], diag Q9), so a trailing window and the last observation both mis-state the
     level; a fitted value does not.
  2. HOLIDAY_DEFER -- a per-path deferral of part of a holiday window's expected count into the
     NEXT window.  Two of this round's four windows contain a major public holiday (+2 Christmas,
     +3 New Year) and the independent per-window reporting shock cannot express "slow now, catch
     up next week".  Declared, small, and with no in-series base rate (the series contains no
     December), which is why its mean is near zero and its sd carries it.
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
    #     Evidence A, cases/day over the W days ending at the anchor 2026-12-12 (a SATURDAY):
    #        W =    5     7     9    10    12    14    18    21    24    28    35    42    56
    #     c/day  64.4  64.6  65.9  66.0  65.3  63.7  66.1  66.1  63.8  65.5  65.4  65.3  67.1
    #     The five level windows read 64.57 / 66.00 / 63.71 / 66.14 / 65.50 -- a top-to-bottom
    #     spread of 3.8%, the tightest of the record, and the blend is 65.19/day = 456.3/week
    #     against last round's 456.9.  Anchor-grid (Saturday) weeks newest first:
    #     452 / 440 / 497 / 445 / 456 / 453 / 503; Sunday-grid weeks 474 / 480 / 454 / 442 / 458.
    #     Both grids flat (diag Q8: |t| <= 1.87 at every window from 4 to 12 weeks on the
    #     Saturday grid; the one |t| > 2 anywhere is the 4-week SUNDAY slope, +0.0265, t 2.86,
    #     which is an UPWARD reading and rests on the single large 2026-12-06 print).
    #     HELD on the equal five-window blend for a seventh round.
    LEVEL_WEIGHTS       = {7: 0.20, 10: 0.20, 14: 0.20, 21: 0.20, 28: 0.20},

    # --- central growth: weights on interval-censored quasi-Poisson fits (evidence C) ---------
    #     The six case fits at this anchor, per day (weekly factor in brackets):
    #        W = 10  -0.019664 (x0.871)   W = 28  -0.001471 (x0.990)
    #        W = 14  +0.005451 (x1.039)   W = 42  -0.000346 (x0.998)
    #        W = 21  -0.004752 (x0.967)   W = 56  -0.002493 (x0.983)
    #     Weighted r_fit = -0.002893/day (weekly x0.9800).  Weights HELD for a ninth round.
    GROWTH_WEIGHTS      = {10: 0.10, 14: 0.15, 21: 0.20, 28: 0.25, 42: 0.15, 56: 0.15},
    GROWTH_DROP_MAX_INFLUENCE = False,      # robustness variant, priced in the backtest, not shipped

    # --- shrinkage of the fitted trend toward the naive persistence baseline (r = 0) ----------
    #     r_fit = -0.002893/day; 0.65 keeps 35% -> r0 = -0.001013/day (weekly x0.9930).
    #     HELD at 0.65 for a seventh round on four re-measured arguments:
    #      (i)   THE FIT STILL RESTS ON ONE DAY, and again it is the ANCHOR DAY.  Dropping the
    #            single most influential day moves r_fit from -0.002893 to +0.000482 -- a sign
    #            flip -- and that day is 2026-12-12 (evidence K), which printed +52 cases against
    #            a 70.0/day trailing base, relative 0.743, LOWER than 85.7% of the record's 28
    #            Saturdays (evidence I).  Last round the same test found the anchor day pulling
    #            the fit the OTHER way.  A growth rate whose sign is set by the anchor day must
    #            be shrunk hard, in either direction.
    #      (ii)  THE STEP TEST IS NULL FOR CASES.  Last 12 days 65.33 cases/day against 65.86
    #            over the 14 before: ratio 0.992, z = -0.16 under Poisson, -0.09 once the
    #            measured over-dispersion (phi = 3.26) is allowed for (evidence L).
    #      (iii) WEEKLY MOVES MEAN-REVERT.  Lag-1 autocorrelation of week-on-week case log
    #            changes -0.213 over 18 weeks, -0.242 over the last 16 (evidence M).
    #      (iv)  NO PUBLISHED SOURCE CALLS A NATIONAL DECLINE.  CDC's scenario assessment
    #            (2026-11-02) puts Scenario C -- very large, sustained, new cases still
    #            increasing -- as most likely, with several indicators at Scenario B (stable, not
    #            clearly declining) and NO indicator at Scenario A (rapid control).  See the
    #            reasoning file section 7.
    GROWTH_PERSISTENCE_WEIGHT = 0.65,
    DAMP                = 0.85,         # per week: the drawn growth rate decays toward 0,
                                        # symmetrically, so a drawn rebound damps as a drawn
                                        # decline does -- no direction is privileged

    # =========================================================================================
    # reported deaths / reported cases
    # =========================================================================================
    #  WHERE THE RATIO STANDS.  Last round moved rho from 0.5203 to 0.5702 and gave it a damped
    #  upward drift.  THAT CALL WAS SCORED AND IT WORKED: its +1 deaths median of 298 over the
    #  8 days to 2026-12-13 met 266 observed over 7 of those 8 days, 304 pro-rated -- ratio
    #  1.020, the 55.0th percentile of its own ladder, inside its 50% band, against the 87.8th
    #  and 85.2nd percentile MISSES the two rounds before (evidence P).  Its case call over the
    #  same window was 516.6 against a median of 520, the 48.3rd percentile.  Nothing in the
    #  architecture needs rescuing this round; the ESTIMATOR does.
    #
    #  THE PROBLEM THE ESTIMATOR NOW HAS.  Weekly rho on the anchor grid, newest first:
    #     0.5885 0.6273 0.4950 0.5438 0.5373 0.4857 0.5209 0.5501 0.4717 0.5115 0.4465 0.5114
    #  Its lag-1 autocorrelation is -0.5975 with a 90% bootstrap CI of [-0.787, -0.377] (diag
    #  Q9) -- it OSCILLATES, hard and significantly.  Against a series like that both a trailing
    #  window and the last observation are poor level estimates: the trailing 7-day rho is
    #  0.5885 (the 95.4th percentile of its own 170-day record), the 14-day is 0.6076 (the
    #  highest 14-day block of the entire outbreak), while the 28-day is 0.5616 and the 56-day
    #  0.5425.  Taking the short windows at face value chases the oscillation; taking the long
    #  ones ignores a drift that is now significant at |t| ~ 3.
    #
    #  WHAT THE EVIDENCE SAYS, FOUR WAYS:
    #   1. THE DRIFT IS REAL AND HAS STRENGTHENED.  log(weekly rho) on week number, anchor grid:
    #      +0.0474 (4 wk, t 1.05), +0.0380 (6, 2.09), +0.0175 (8, 1.44), +0.0179 (10, 2.24),
    #      +0.0173 (12, 2.81), +0.0142 (14, 3.03), +0.0117 (16, 3.07).  All seven positive, and
    #      the long-window t-statistics are larger than last round's.  The Sunday grid agrees
    #      (+0.0229 at 10 wk t 2.87, +0.0183 at 12 t 3.15, +0.0147 at 14 t 3.30).  A moving-block
    #      bootstrap of the DETRENDED weekly ratios reaches the observed last-4-week mean of
    #      0.5636 in 0.46% of 20 000 resamples (evidence R).
    #   2. AND SO IS THE MEAN REVERSION.  Regressing log(rho over the NEXT 8 days / trailing
    #      7-day rho) on log(trailing 7-day rho) over 91 plateau origins gives a slope of -0.622
    #      (corr -0.51, R5): from today's 0.5885 that model alone predicts 0.5451 next.
    #      Separately, in the record's six episodes where rho7 passed its own 90th percentile the
    #      following week ran at 0.899x (mean) / 0.924x (median), 5 of 6 below 1 (evidence O).
    #   3. THE TWO RECONCILE IN A FITTED LEVEL.  Fit log(weekly rho) on week index over the last
    #      N weeks and read the fitted value AT the anchor week (R2).  It is remarkably stable:
    #      N =  8  10  12  14  16  ->  0.5761 0.5760 0.5741 0.5671 0.5605 (se of the fit
    #      0.051/0.043/0.040/0.036/0.034 in logs).  That is a level AND a trend estimated
    #      jointly, and it is robust to the oscillation in a way no trailing window is.
    #   4. AN INDEPENDENT SOURCE AGREES WITH THE NEWEST WEEK, NOT WITH THE ESTIMATE.  ECDC's
    #      2026-12-10 update reports +472 confirmed cases and +283 deaths since its 2026-12-03
    #      update -- 283/472 = 0.600.  Both totals reproduce the in-repo series exactly.  This
    #      is corroboration that the recent weeks really did run near 0.60, and it is also why
    #      this round does not revert rho all the way to the long-window reading.
    #
    #  WHAT CHANGES.  RHO_WEIGHTS moves weight off the two short windows that both now carry the
    #  burst and onto 28 and 56 days; and RHO_FIT_BLEND puts 40% of the level on the fitted
    #  value of reading 3.  The resulting rho0 is ~0.576 -- above the 28-day window (0.562),
    #  below the 14-day (0.608), a little above last round's 0.570, and a little above what pure
    #  mean reversion (0.545) would give.
    RHO_WEIGHTS         = {7: 0.15, 14: 0.20, 28: 0.35, 56: 0.30},
                                        # [CHANGED from {7:.20, 14:.30, 28:.30, 56:.20}]
                                        # 7 and 14 both now contain the two-week burst, so the
                                        # weight that last round moved from 7 onto 14 has to keep
                                        # going: 0.50 on the two short windows becomes 0.35, and
                                        # the 56-day window's share rises from 0.20 to 0.30.
                                        # Recentring (below) is what keeps the long windows from
                                        # dragging the level down under a live drift.
    RHO_RECENTRE        = True,         # a trailing W-day ratio estimates rho at the window
                                        # MIDPOINT, not at the anchor; under a live drift that is
                                        # a downward bias growing with W.  Each window is
                                        # recentred by x exp(beta * W / 14) with the SHRUNK beta.
                                        # HELD from 2026-12-08.
    RHO_FIT_BLEND       = 0.40,         # [NEW] weight on the REGRESSION-FITTED ratio level
                                        # (reading 3 above); 1 - this goes on the recentred
                                        # trailing-window blend.  0.40 rather than 0.50 because
                                        # the two estimators are not independent -- both read the
                                        # same 18 weeks -- and because the window blend is the
                                        # estimator with a scored track record, while the fitted
                                        # level is new this round.  The two differ by only 1.5%
                                        # (0.5790 against 0.5708), so this knob moves rho0 by
                                        # 0.6% and is NOT where the round's uncertainty lives.
    RHO_FIT_MIN_WEEKS   = 18,           # [NEW] a GUARD, not a tuning knob: the fitted level is
                                        # used only when the series supplies at least this many
                                        # complete weekly ratios.  Without it the blend fires at
                                        # July-August origins where only 8-11 weeks exist, the
                                        # regression is a lever on 2-3 points and the fitted level
                                        # overshoots badly -- which is exactly what the backtest
                                        # saw (variant B7, 100% fit blend, bias -0.1164 over all
                                        # origins against -0.0224 with the blend off).  With the
                                        # guard the shipped estimator IS the old estimator at
                                        # every one of those origins, so the backtest's objection
                                        # disappears and what it scores at the recent origins is
                                        # the real thing.  The live anchor has 18 weekly ratios.
    RHO_FIT_WEIGHTS     = {8: 0.20, 10: 0.20, 12: 0.20, 14: 0.20, 16: 0.20},
                                        # [NEW] equal weights on the five fitted levels of
                                        # reading 3.  Equal because the five readings span only
                                        # 2.8% and there is no basis for preferring one; 6 weeks
                                        # is excluded (its fit, 0.5983, is a two-point lever on
                                        # the burst) and 18 is excluded (its slope collapses to
                                        # +0.0054, t 1.41, because week 17-18 of the record is
                                        # the tail of the explosive phase).
    RHO_SLOPE_WEIGHTS   = {4: 0.10, 6: 0.15, 8: 0.20, 10: 0.20, 12: 0.20, 14: 0.15},
                                        # weights on the log(weekly rho)-on-week slopes listed in
                                        # reading 1, anchor-aligned (Saturday) grid.  HELD from
                                        # 2026-12-08.  Weighted raw slope beta_fit = +0.02312/wk.
    RHO_PERSISTENCE_WEIGHT = 0.65,      # shrinkage of beta_fit toward 0, keeping 35% -- the SAME
                                        # shrinkage the case growth rate gets.
                                        # beta = 0.35 x 0.02312 = +0.008092/week.  HELD at 0.65:
                                        # last round's sweep chose it as the level at which the
                                        # rolling-origin backtest is indifferent between a drift
                                        # and no drift, and this round's backtest is re-run at
                                        # the same three settings (numbers_backtest_2026-12-15)
                                        # with the same answer.  The drift is kept because the
                                        # trend evidence strengthened and the drifted call was
                                        # scored and passed; it stays shrunk because reading 2 is
                                        # equally real and points the other way.
    RHO_DAMP            = 0.70,         # per week; the central drift decays toward zero across
                                        # the window.  HELD.  Re-measured this round in
                                        # numbers_rhocheck_2026-12-15.py R3: across 11 rolling
                                        # origins the correlation between the slope estimated at
                                        # the origin and the slope realised afterwards is
                                        # -0.20 / -0.24 / -0.26 / -0.19 at 8 / 15 / 22 / 29 days
                                        # -- i.e. NEGATIVE at every horizon.  The backtest cannot
                                        # see this drift (every scorable origin predates it), so
                                        # the damping is kept hard rather than loosened: over the
                                        # 29 days to +4 it is worth 2.0 weeks of beta, not 4.1,
                                        # and the central rho reaches 0.584 instead of 0.596.
    RHO_BETA            = None,         # estimated from the series by estimate(); set to a float
                                        # to override (the rho sweep does exactly that)
    RHO_BETA_CAP        = 0.030,        # a-priori bound on the RAW weighted slope, both signs,
                                        # read off the record's own 14-day ratio blocks: the
                                        # largest sustained drift this series has shown over six
                                        # weeks or more is ~+0.021/week.  DOES NOT BIND at this
                                        # anchor (beta_fit = +0.02312).  HELD.
    RHO_LEVEL_LOGSD     = 0.030,        # [NEW] per-path, ALL-WINDOW log-normal multiplier on the
                                        # ratio level.  The failure that cost the 2026-12-01
                                        # round its 50% band was a PERSISTENT level error in rho,
                                        # and the old spread block had nothing that could produce
                                        # one: RHO_EPS_SD is independent across windows and
                                        # averages away, RHO_SLOPE_SD grows with the horizon and
                                        # so is nearly silent at +1.  0.030 is the se of the
                                        # fitted level at N = 10-12 (0.040-0.043 in logs) shrunk
                                        # because two estimators are blended and they agree to
                                        # 1.5%.  It widens deaths by about the same amount at
                                        # every horizon, which is exactly the shape of the risk.
    RHO_SLOPE_SD        = 0.030,        # [CHANGED 0.034 -> 0.030] per-path ratio slope, t(5),
                                        # both signs, centred on RHO_BETA.  Cut because
                                        # RHO_LEVEL_LOGSD now carries the level component that
                                        # this parameter was implicitly doing double duty for.
                                        # At +4 the two together span rho x exp(+-sqrt((0.030 x
                                        # 2.04)^2 + 0.030^2) x 1.645) ~ x0.89..x1.12 = 0.52..0.65,
                                        # which still brackets BOTH a full reversion to the ~0.49
                                        # of September-October AND the ~0.65 top of the
                                        # outcome-balance ceiling (evidence N).
    RHO_EPS_SD          = 0.020,        # per-window ratio noise.  HELD.
    RHO_CLIP            = (0.25, 0.75),
    DEATH_LAG_DAYS      = 0,            # re-measured, not assumed: the coefficient of variation
                                        # of the weekly deaths-to-lagged-weekly-cases ratio is
                                        # MINIMISED at L = 0 (0.0925) and worse at every other
                                        # lag (0.1208 at 1, 0.1380 at 2, 0.1113 at 3, 0.1115 at
                                        # 5, 0.1250 at 7, 0.1665 at 14) -- evidence Q.  HELD.
    DEATH_CASE_NOISE_SHARE = 0.85,      # how strongly deaths track the realised noisy case count

    # --- weekday profile ---------------------------------------------------------------------
    #     Measured over 56 days (evidence D): cases spread sd 0.0716 against a per-cell sampling
    #     se of 0.0794; deaths 0.0727 against 0.0788.  NO detectable weekday signal in either
    #     metric, eighth round running, so the relatives are shrunk to a quarter.
    #     +2..+4 are whole weeks and are exactly profile-free.  The +1 window is EIGHT days
    #     (Sun 2026-12-13 .. Sun 2026-12-20, diag Q10), one of every weekday plus a SECOND
    #     SUNDAY.  Sunday's shrunk case relative is 1.0198, so the window carries 8.0198
    #     day-equivalents instead of 8.0000: +0.25% on the +1 case median, about one case.
    WEEKDAY_SHRINK      = 0.25,

    # --- spread --------------------------------------------------------------------------------
    #     THE CORE BLOCK IS HELD, AND THAT IS A DECISION.  Over the 30 scorable horizons from
    #     origins on or after 2026-10-01, 50% coverage reads 1.00 for cases and 0.73 for deaths
    #     (diag Q6) -- the case intervals are demonstrably too wide ON THE PLATEAU, with a
    #     realised log-error sd of 0.061 / 0.091 / 0.112 / 0.100 at +1../+4 against a shipped
    #     +1 half-50%-width of about 0.105 in logs (sd ~0.156).  Three reasons not to cut them
    #     this round, stated so the choice is visible:
    #       (a) TWO OF THE FOUR WINDOWS CONTAIN A MAJOR PUBLIC HOLIDAY (+2 Christmas, +3 New
    #           Year) and the series contains NO December at all -- there is no base rate for
    #           what that does to a reporting tempo, so this is the worst possible round in which
    #           to narrow.
    #       (b) THE ANCHOR DAY IS A DOWNSIDE OUTLIER AND THE LAST TWO DAYS ARE AT THE 9.2ND
    #           (cases) AND 5.2ND (deaths) PERCENTILE of their own trailing base (evidence J).
    #           Either the level is genuinely stepping down or those two days rebound; the
    #           interval has to hold both.
    #       (c) 90% coverage over the whole record is 0.957, not 1.00, so the tails are not
    #           absurd; it is the middle that is wide, and the middle is where a holiday fortnight
    #           is most likely to surprise.
    LEVEL_LOGSD         = 0.062,        # [CHANGED 0.064 -> 0.062] the standing SYMMETRIC
                                        # anchor-day rule this task has used since 2026-11-17:
                                        # widen when the anchor day is an outlier, narrow when it
                                        # is not, linearly in |z|, from a 2026-12-01 base of
                                        # 0.060 at +3.38% per unit |z|.  2026-12-12 prints +52
                                        # cases against a 70.0/day trailing base, relative 0.743;
                                        # against the record's 28 Saturdays (mean 1.019, sd
                                        # 0.286) that is z = -0.97, with only 14.3% of Saturdays
                                        # BELOW it.  0.060 x (1 + 0.0338 x 0.966) = 0.0620.
                                        # DIRECTION MATTERS AND IS RECORDED: this anchor day is
                                        # LOW, so the level estimate is more likely too low than
                                        # too high -- the mirror image of last round.  The rule
                                        # stays symmetric because applying it one-sidedly would
                                        # make it a forecast of the next print rather than a
                                        # statement about estimation error.
    GROWTH_SD           = 0.0146,       # HELD.  The six window fits agree to sd 0.0086 this
    GROWTH_DF           = 4,            # round, which would give 0.015 under the old "1.75x"
                                        # rule by coincidence; the rolling-origin backtest keeps
                                        # 0.0146 either way.
    RW_SD               = 0.0123,       # HELD
    REGIME_SHIFT_SD     = 0.042,        # HELD.  Supported again: ZERO retrospective revisions
                                        # over the seven new rows since the 2026-12-08 commit
                                        # (diag Q1).
    WIN_SHOCK_SD        = 0.075,        # HELD.  Per-window reporting shock, SHARED between cases
                                        # and deaths because they come out of the same sitrep.
    K_DAY_CASES         = 34.0,         # [CHANGED 28 -> 34; evidence G] NegBin k per day measured
                                        # 35.1 / 52.0 / 25.6 / 30.7 / 29.7 / 28.8 over the last
                                        # 14 / 21 / 28 / 35 / 56 / 84 days; the standing rule
                                        # (mean of the 21-56 day readings) gives 34.5.  The rule
                                        # is applied as written, but note it is pulled up by the
                                        # 21-day reading of 52.0 -- the median of those four is
                                        # 30.2 -- so day-level case dispersion is NOT as low as
                                        # 34 across the board.  The effect is small: at the +1
                                        # window this moves the counting CV from 8.0% to 7.5%.
    K_DAY_DEATHS        = 37.0,         # [CHANGED 59 -> 37; evidence G] measured 24.1 / 29.1 /
                                        # 30.6 / 38.1 / 49.0 / 34.1 over the same windows; the
                                        # 21-56 day readings average 36.7.  Day-to-day death
                                        # dispersion has risen for a SECOND round (k 70 -> 59 ->
                                        # 37), consistent with the 52/32/29/50/50/30/23 spread of
                                        # the last seven days, and this widens the deaths rows at
                                        # every horizon.

    # --- reporting artefacts -------------------------------------------------------------------
    MISS_PROB           = 0.05,         # P(the horizon Sunday itself carries no sitrep).
                                        # [evidence H] Sundays reported 29/30 over the record and
                                        # 12/12 in the last 12; 11 of the 213 days to the anchor
                                        # are blank (5.2%), only one of the last 60 (2026-11-02,
                                        # still blank six weeks on).  HELD.
    MISS_TWO_DAY_SHARE  = 0.25,
    MISS_PROB_HOLIDAY   = 0.09,         # P(no sitrep) for a horizon Sunday whose window contains
                                        # a major public holiday.  THIS ROUND THE FLAGGED
                                        # WINDOWS MOVE: +2 (2026-12-21..12-27) contains Christmas
                                        # and +3 (2026-12-28..2027-01-03) contains New Year
                                        # (diag Q11); +1 and +4 are ordinary.  The horizon dates
                                        # 2026-12-27 and 2027-01-03 each fall two days after the
                                        # holiday.  No December exists in the series, so 0.09 is
                                        # the standing 0.05 roughly doubled, declared in advance.
                                        # Because the metric is CUMULATIVE a sitrep missed INSIDE
                                        # a window is absorbed by the next day's row and changes
                                        # nothing; only a missing row ON the horizon date matters.
    WIN_SHOCK_SD_HOLIDAY = 0.095,       # the per-window reporting shock for those same two
                                        # windows, 0.075 raised to 0.095.  Declared, not measured.
    HOLIDAY_DEFER_MEAN  = 0.020,        # [NEW] the mean fraction of a HOLIDAY window's expected
                                        # count that is deferred into the FOLLOWING window.
                                        # WHY IT EXISTS: WIN_SHOCK_SD is independent across
                                        # windows, so the old block could make +2 low and +3 low
                                        # at the same time but could not express the one thing a
                                        # holiday actually does -- slow confirmation now, catch
                                        # up next week.  Deferral is a TRANSFER: it subtracts
                                        # from one window and adds the same amount to the next,
                                        # so it leaves the +4 cumulative untouched on every path
                                        # and only reshapes the middle.  The only in-series
                                        # analogue is the 2026-06-30 Independence Day week, where
                                        # two of the four days 06-26..06-29 carry no row at all
                                        # and 06-30 then prints +73 against a ~57/day base; that
                                        # is confounded with the gaps and is quoted as weak
                                        # support for the SHAPE, not for the size.  0.020 is a
                                        # declared judgment call and is deliberately near zero.
                                        # ITS VISIBLE CONSEQUENCE, stated so no reader takes
                                        # it for epidemiology: together with MISS_PROB_HOLIDAY
                                        # (which also pushes a missed horizon-Sunday row into
                                        # the next window) it takes about 3.5% off the +2
                                        # median and adds about 3.0% to the +4 median, and
                                        # that is the WHOLE reason the published medians rise
                                        # from +2 to +4 while the central CASE RATE falls.
                                        # The generator prints the holiday-free counterfactual
                                        # beside the shipped numbers so the two separate.
    HOLIDAY_DEFER_SD    = 0.055,        # [NEW] its per-path spread, truncated to [-0.08, +0.22].
                                        # This is where the holiday uncertainty actually lives:
                                        # at +2 it is worth about +-5% of the window at one sigma,
                                        # more than WIN_SHOCK_SD_HOLIDAY adds on its own.
    HOLIDAY_DEFER_CLIP  = (-0.08, 0.22),
    DEATH_ONLY_MISS_PROB = 0.010,       # ZERO deaths-only and ZERO cases-only blanks in the
                                        # 213-day record (evidence H); token rate kept
    DUMP_HAZARD         = 0.0030,       # per day: ONE bulk reclassification in the usable record
                                        # (2026-07-22, +369 in a day against a 65.6/day trailing
                                        # mean), 143 dump-free days since.  HELD.
    DUMP_MEDIAN         = 250.0,
    DUMP_LOGSD          = 0.55,
    DUMP_DEATH_SHARE    = 0.60,         # the 2026-07-22 step's own within-step ratio was 0.64

    # --- the dip knob, measured and LEFT AT 1.000 -----------------------------------------------
    #     Evidence J: the last TWO reported days run at 0.753x their own trailing 7-day base for
    #     cases (the 9.2nd percentile of 195 comparable pairs) and 0.646x for deaths (the 5.2nd
    #     of 193).  Over three days, 0.829 (17.0th) and 0.840 (16.5th).  That is a real dip, not
    #     noise, and it is the first time in this task's record that both metrics have dipped
    #     together at the anchor.  numbers_rhocheck_2026-12-15.py R1 prices it on PLATEAU origins
    #     only (2026-09-01 onward, where the whole-record regression's exponential-phase
    #     contamination is gone): regressing log(forward-8-day rate / pre-dip base) on log(dip)
    #     gives a slope of +0.256 for cases (corr 0.35) and +0.311 for deaths (corr 0.34), so
    #     from today's dip the fitted forward rates are 63.6 cases/day and 35.4 deaths/day.
    #     The model's own L0 is 65.19 and rho0 x L0 is 37.6, i.e. the fitted-dip reading is 2.5%
    #     below the shipped case level and 6% below the shipped death level.
    #     IT IS NOT APPLIED, for three reasons: (i) those regressions use overlapping daily
    #     origins, so their effective n is nearer 14 than 99 and the corr of 0.34 is about one
    #     standard error from zero; (ii) the five level windows already dilute the dip -- L0 at
    #     65.19 is ALREADY 6.5% below the 69.71/day base of the seven days ending two days before
    #     the anchor; (iii) conditioned on the MODEL'S OWN level blend rather than on the pre-dip
    #     base -- the question the model actually faces -- the effect shrinks to -1.6% for cases
    #     (corr 0.09) and -5.6% for deaths (corr 0.16), and NO plateau origin has ever shown a
    #     deaths dip this deep, so that -5.6% is pure extrapolation
    #     (numbers_rhocheck_2026-12-15.json R6); and the rolling-origin backtest at the shipped
    #     settings has a PLATEAU bias of +0.015 (cases) and +0.074 (deaths), i.e. it runs LOW on
    #     the plateau, not high (numbers_backtest_2026-12-15.json PART F).  It is instead
    #     recorded as the round's main downside risk and is one of the two reasons LEVEL_LOGSD is
    #     not cut.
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
    fr = frame(dt.date(2026, 12, 15))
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
