#!/usr/bin/env python3.13
"""THE MODEL for the DRC reported-confirmed numbers forecast, round 2026-12-08.

Holds (a) the named PARAMS block -- every judgment call in this forecast is one of these --
(b) the estimator `estimate()` and (c) the Monte Carlo `simulate()`.  Imported UNCHANGED by the
generator (numbers_forecast_2026-12-08.py), by the rolling-origin backtest
(numbers_backtest_2026-12-08.py) and by the width/rho sweeps, so everything scored is exactly
the procedure that ships.

Forecasts REPORTED CONFIRMED counts only -- what the DRC national INSP sitrep series prints on a
horizon date.  No under-reporting correction, no infection model, nothing clinical, laboratory
or operational.

Evidence: reasoning/code/numbers_evidence_2026-12-08.json (PART letters)
          reasoning/code/numbers_diag_2026-12-08.json   (Q numbers)

Architecture carried forward from numbers_model_2026-12-01.py with ONE structural addition --
the deaths/cases ratio now carries a RECENTRED LEVEL and a DAMPED CENTRAL DRIFT (RHO_BETA,
RHO_DAMP, RHO_PERSISTENCE_WEIGHT), replacing the no-drift ratio of every previous round.  The
2026-12-01 round named that exact decision as "the judgment call most likely to be wrong ...
wrong in a known direction"; it was, and this is the correction.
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
    #     Evidence A, cases/day over the W days ending at the anchor 2026-12-05 (a SATURDAY):
    #        W =    5     7     9    10    12    14    18    21    24    28    35    42    56
    #     c/day  66.4  62.9  64.7  66.9  66.9  66.9  63.6  65.8  65.0  65.6  65.5  66.5  67.5
    #     The five level windows read 62.86 / 66.90 / 66.93 / 65.81 / 65.64 -- a top-to-bottom
    #     spread of 6.5%, and W = 7 is now the LOWEST (the Saturday week ending 2026-12-05 printed
    #     440 against 497 the week before).  Anchor-grid (Saturday) weeks newest first:
    #     440 / 497 / 445 / 456 / 453 / 503 / 509; Sunday-grid weeks 480 / 454 / 442 / 458 / 472.
    #     Both grids are flat (diag Q8: every trend slope from 4 to 12 weeks has |t| <= 1.51 on
    #     either grid).  HELD on the equal five-window blend for a sixth round.
    LEVEL_WEIGHTS       = {7: 0.20, 10: 0.20, 14: 0.20, 21: 0.20, 28: 0.20},

    # --- central growth: weights on interval-censored quasi-Poisson fits (evidence E) ---------
    #     The six case fits at this anchor, per day (weekly factor in brackets):
    #        W = 10  -0.008607 (x0.942)   W = 28  +0.000158 (x1.001)
    #        W = 14  -0.003054 (x0.979)   W = 42  -0.002132 (x0.985)
    #        W = 21  -0.000099 (x0.999)   W = 56  -0.002195 (x0.985)
    #     Weighted r_fit = -0.001948/day (weekly x0.9865).  Unlike the last two rounds there is
    #     no outlying window: the six fits span only 0.0086/day and their sd is 0.00318, the
    #     tightest of the record.  Weights HELD for an eighth round.
    GROWTH_WEIGHTS      = {10: 0.10, 14: 0.15, 21: 0.20, 28: 0.25, 42: 0.15, 56: 0.15},
    GROWTH_DROP_MAX_INFLUENCE = False,      # robustness variant, priced in the backtest, not shipped

    # --- shrinkage of the fitted trend toward the naive persistence baseline (r = 0) ----------
    #     r_fit = -0.001948/day; 0.65 keeps 35% of it -> r0 = -0.000682/day (weekly x0.9952).
    #     HELD at 0.65 for a sixth round on four re-measured arguments:
    #      (i)   THE FIT STILL RESTS ON ONE DAY.  Dropping the single most influential day in
    #            each window moves r_fit from -0.001948 to -0.009826 (evidence K) -- a swing of
    #            4x its own value -- and that day is the ANCHOR DAY 2026-12-05 (+90, relative
    #            1.522, higher than 93.1% of the record's 29 Saturdays, diag Q3).  Last round the
    #            same test moved the fit the other way.  The sign of the fitted growth rate at
    #            this anchor is a one-day artefact and must be shrunk hard.
    #      (ii)  THE STEP TEST IS NULL FOR CASES.  Last 12 days 66.92 cases/day against 65.21
    #            over the 14 before: ratio 1.0261, z = +0.53 under Poisson, z = +0.29 once the
    #            measured over-dispersion (phi = 3.39) is allowed for (evidence L).
    #      (iii) WEEKLY MOVES MEAN-REVERT.  Lag-1 autocorrelation of week-on-week case log changes
    #            -0.139 over the whole record and -0.142 over the last 16 weeks (evidence M).
    #      (iv)  NO PUBLISHED SOURCE CALLS A NATIONAL DECLINE (see the reasoning file, section 6).
    GROWTH_PERSISTENCE_WEIGHT = 0.65,
    DAMP                = 0.85,         # per week: the drawn growth rate decays toward 0,
                                        # symmetrically, so a drawn rebound damps as a drawn
                                        # decline does -- no direction is privileged

    # =========================================================================================
    # reported deaths / reported cases -- THE BLOCK THAT CHANGED THIS ROUND
    # =========================================================================================
    #  WHAT HAPPENED.  Over 2026-11-30..12-05 reported deaths ran at 41.67/day against 35.71/day
    #  the week before and 34.14/day the week before that, while the case rate stayed flat
    #  (65.33/day against 68.57 and 64.86).  The trailing deaths/cases ratio is now MONOTONE in
    #  the window length -- 0.627 (7 d) / 0.557 (14) / 0.553 (21) / 0.549 (28) / 0.528 (56) /
    #  0.514 (84) -- where last round every window from 7 to 42 days read 0.513-0.529.
    #
    #  SIX CHECKS BEFORE MOVING ANYTHING:
    #   1. NOT A REVISION.  The series gained exactly six new rows and ZERO retrospective
    #      revisions since the 2026-12-01 commit (diag Q1).
    #   2. NOT A SHARED SITREP SHOCK.  Cases did not move with deaths, so the per-window
    #      reporting shock (which is shared between the two metrics) cannot explain it.
    #   3. NOT A SINGLE DUMP.  The six daily death counts are 40/40/47/49/31/43 -- no spike; the
    #      elevation is spread across all six days.
    #   4. EACH METRIC ALONE IS ORDINARY.  The 6-day death burst sits at the 68th percentile of
    #      its own 184-observation history and the 6-day case lull at the 33rd (diag Q5).  It is
    #      their DIFFERENCE that is extreme, which is exactly what a ratio move looks like.
    #   5. A REAL TREND IS THERE, AND IT PREDATES THE BURST.  14-day blocks of the ratio, oldest
    #      first: 0.487 / 0.491 / 0.478 / 0.512 / 0.504 / 0.541 / 0.557.  log(weekly rho) on week
    #      number, Saturday grid: +0.0371 (4 wk, t 0.79), +0.0285 (6, 1.44), +0.0202 (8, 1.62),
    #      +0.0206 (10, 2.47), +0.0155 (12, 2.54), +0.0127 (14, 2.76), +0.0065 (16, 1.50).
    #      ALL SEVEN POSITIVE.  A moving-block bootstrap (length 3, 20 000 resamples of the
    #      DETRENDED weekly ratios) never once reaches the observed last-4-week mean of 0.5508:
    #      p = 0.0000 against the no-trend null (diag Q7).  Last round the same test on the
    #      Sunday grid gave p = 0.114 and the drift was declined.
    #   6. AND THERE IS A MECHANISM IN THE SERIES ITSELF.  Over 14-day blocks the DEATH SHARE OF
    #      RESOLVED OUTCOMES is flat -- 0.543 / 0.603 / 0.617 / 0.641 / 0.600 / 0.612 -- while
    #      RESOLVED OUTCOMES PER NEW CASE has risen: 0.904 / 0.791 / 0.831 / 0.787 / 0.901 /
    #      0.910 (diag Q9).  rho = death-share x resolved-per-case, so the ratio is rising
    #      because the unresolved pool has stopped growing (+190/+167/+204/+89/+84 per block),
    #      not because a death share is climbing.  That also supplies a CEILING: with the death
    #      share at ~0.61 and resolution running at most a little above one per new case, rho
    #      cannot drift far past ~0.61-0.65, which is why the drift below is DAMPED.
    #
    #  AND THE COUNTER-EVIDENCE, which is why the drift is shrunk and the level is not set at
    #  the 7-day reading:  the current rolling 7-day rho of 0.6273 is at the 98.7th percentile of
    #  its own 150-day record (evidence Q5), and in the record's 15 episodes where rho7 exceeded
    #  its 90th percentile the FOLLOWING week ran at 0.897x (mean) / 0.923x (median) of the
    #  episode value -- 14 of the 15 below 1 (diag Q6).  Weekly death log-changes also
    #  mean-revert (lag-1 -0.118, diag Q10).
    #
    #  SCORED CONSEQUENCE OF LAST ROUND'S NO-DRIFT DECISION.  Its +1 deaths median was 241 for the
    #  week ending 2026-12-06; six of those seven days are now observed at 250 deaths, which
    #  pro-rates to 291.7 -- the 87.8th percentile of its own ladder, outside its 50% band.  Its
    #  cases call over the same window was 457.3 against a median of 461, the 47.7th percentile.
    #  The case machinery is right; the ratio was the error, and section 9.4 of that round named
    #  it in advance.
    RHO_WEIGHTS         = {7: 0.20, 14: 0.30, 28: 0.30, 56: 0.20},
                                        # [CHANGED from {7:.25, 14:.25, 28:.30, 56:.20}] weight
                                        # moved off the single 7-day window, which is the one
                                        # carrying the 98.7th-percentile burst, onto the 14-day
                                        # window.  The four windows are no longer interchangeable
                                        # as they were last round, so which one carries weight now
                                        # matters and the most volatile one carries less.
    RHO_RECENTRE        = True,         # [NEW] a trailing W-day ratio estimates rho at the
                                        # window MIDPOINT, not at the anchor.  Under a live drift
                                        # that is a downward bias that grows with W, and it is
                                        # exactly what produces the monotone 0.627/0.557/0.549/
                                        # 0.528 pattern.  Each window is recentred by
                                        # x exp(beta * W / 14) using the SHRUNK beta below, the
                                        # same correction the level block has always applied to
                                        # the case rate.
    RHO_SLOPE_WEIGHTS   = {4: 0.10, 6: 0.15, 8: 0.20, 10: 0.20, 12: 0.20, 14: 0.15},
                                        # [NEW] weights on the log(weekly rho)-on-week slopes
                                        # listed in check 5 above, on the ANCHOR-ALIGNED
                                        # (Saturday) grid -- the only grid that contains the last
                                        # six days.  Same shape as GROWTH_WEIGHTS: least weight on
                                        # the shortest and longest windows.  Weighted raw slope
                                        # beta_fit = +0.02115/week.
    RHO_PERSISTENCE_WEIGHT = 0.65,      # [NEW] shrinkage of beta_fit toward 0, keeping 35% --
                                        # the SAME shrinkage the case growth rate gets:
                                        # beta = 0.35 x 0.021158 = +0.007405/week.
                                        # THE SWEEP CHOSE THIS, NOT THE NARRATIVE.  A first pass
                                        # set it at 0.45 (keep 55%) on the strength of the six
                                        # checks above.  numbers_rhosweep_2026-12-08.py then
                                        # priced nine settings on the rolling-origin backtest and
                                        # the answer was unambiguous: keeping 55% costs bias over
                                        # every subset (ALL -0.0494 against -0.0292 for a flat
                                        # ratio; plateau +0.0404 against +0.0367), while keeping
                                        # 35% costs almost nothing (ALL -0.0405, plateau +0.0390)
                                        # and is actually the BEST of the nine over origins from
                                        # 2026-09-01 (-0.0369 against -0.0386 flat).  The honest
                                        # reading is that the backtest cannot settle this
                                        # question -- the surge that motivates the drift happened
                                        # in the last six days, after the newest scorable window
                                        # closed -- so the drift is kept, because the trend
                                        # evidence is real and last round's zero-drift call was
                                        # scored and failed in the predicted direction, but it is
                                        # shrunk to the level at which the backtest is
                                        # indifferent.  The widened RHO_SLOPE_SD below, not the
                                        # central path, is where the uncertainty is carried.
    RHO_DAMP            = 0.70,         # [NEW] per week; the central ratio drift decays toward
                                        # zero across the window, faster than the case growth
                                        # rate's DAMP = 0.85.  Measured, in
                                        # numbers_rhocheck_2026-12-08.py: across 20 rolling
                                        # origins the estimated slope is 76% realised over the
                                        # following 8 days but only 12% over the following 29, so
                                        # whatever this signal is, it is short-lived momentum and
                                        # not a standing trend.  0.70 was the best damping in the
                                        # sweep at every subset (V6 beats V1 on ALL, on post-Sep
                                        # and on the plateau).  It is also where the
                                        # outcome-balance CEILING of check 6 is expressed: over
                                        # the 29 days to +4 the damped drift is worth 2.02 weeks
                                        # of beta instead of 4.14, so the central rho reaches
                                        # 0.579 at +4 rather than 0.601.
    RHO_BETA            = None,         # estimated from the series by estimate(); set to a float
                                        # to override (the rho sweep does exactly that)
    RHO_BETA_CAP        = 0.030,        # [NEW] hard bound on the RAW weighted slope beta_fit
                                        # before shrinkage, in either direction.  This is not a
                                        # tuning knob but an a-priori plausibility bound read off
                                        # the record's own 14-day ratio blocks (0.4866 / 0.4913 /
                                        # 0.4775 / 0.5122 / 0.5042 / 0.5405 / 0.5571, oldest
                                        # first): the LARGEST SUSTAINED DRIFT THIS SERIES HAS EVER
                                        # SHOWN over a span of six weeks or more is +0.0207/week
                                        # (0.4775 -> 0.5405, six weeks).  A fitted slope above
                                        # 0.030/week is therefore not a ratio drift but a
                                        # short-window fitting artefact -- and that is exactly what
                                        # the July-August origins produce when the series is only
                                        # 8-11 weeks long and still in its explosive phase
                                        # (beta_fit there reads 0.212, 0.137, 0.130, i.e. rho
                                        # doubling in 3-5 weeks, which a ratio sitting at 0.5
                                        # cannot do).  Uncapped, those three origins alone drive
                                        # the backtest's verdict on the whole drift mechanism.
                                        # The cap DOES NOT BIND at the live anchor, where
                                        # beta_fit = +0.02116.
    RHO_SLOPE_SD        = 0.034,        # [CHANGED 0.022 -> 0.034] per-path ratio slope, t(5),
                                        # both signs, now centred on RHO_BETA rather than on 0.
                                        # Sized at ~3.3x the sd of the seven measured window
                                        # slopes (0.0102) -- the same multiple the last round used
                                        # on the se of its 10-week slope.  At +4 it spans
                                        # rho x exp(+-0.068 x 2.02) = x0.87..x1.15 = 0.50..0.66,
                                        # which brackets BOTH a full reversion to the ~0.48 of
                                        # September-October AND a run to the ~0.65 top of the
                                        # outcome-balance ceiling.  Widening this is the main way
                                        # the round pays for having imposed a drift at all.
    RHO_EPS_SD          = 0.020,        # per-window ratio noise.  HELD.
    RHO_CLIP            = (0.25, 0.75),
    DEATH_LAG_DAYS      = 0,            # [CHANGED 1 -> 0] measured, not assumed: regressing the
                                        # weekly death count on the weekly case count lagged L
                                        # days, the coefficient of variation of the resulting
                                        # ratio is MINIMISED at L = 0 (0.0852) and is worse at
                                        # every other lag tested (0.1177 at L = 1, 0.1016 at L = 5,
                                        # 0.1099 at L = 7, 0.1691 at L = 14) -- diag Q2.  Reported
                                        # deaths track reported cases CONTEMPORANEOUSLY in this
                                        # series, which also means the surge cannot be explained
                                        # away as a lagged echo of the 497-case week ending
                                        # 2026-11-28.
    DEATH_CASE_NOISE_SHARE = 0.85,      # how strongly deaths track the realised noisy case count

    # --- weekday profile ---------------------------------------------------------------------
    #     Measured over 56 days (evidence D): cases spread sd 0.0695 against a per-cell sampling
    #     se of 0.0792; deaths 0.0699 against 0.0739.  NO detectable weekday signal in either
    #     metric, seventh round running, so the relatives are shrunk to a quarter.
    #     THIS ROUND IT IS ALMOST, BUT NOT QUITE, IRRELEVANT.  +2..+4 are whole weeks and are
    #     therefore exactly profile-free; the +1 window is EIGHT days (Sun 12-06 .. Sun 12-13),
    #     one of every weekday plus a SECOND SUNDAY.  Sunday's shrunk case relative is 1.0205, so
    #     the 8-day window carries 8.0205 day-equivalents instead of 8.0000 -- +0.26% on the +1
    #     case median, about +1 case.  Recorded for traceability, not material.
    WEEKDAY_SHRINK      = 0.25,

    # --- spread --------------------------------------------------------------------------------
    #     The 2026-12-01 round cut the core spread block by 15% and the drift block by 20% on
    #     three agreeing readings.  Exactly ONE horizon has been observed at those settings
    #     (partly: 6 of 7 days), and it landed at the 47.7th percentile for cases and the 87.8th
    #     for deaths.  One observation is not a recalibration, and the deaths miss was a LEVEL
    #     error in rho rather than a WIDTH error -- it is fixed above, not here.  The core block
    #     is therefore HELD and only the two parameters with a measured reason to move do so.
    LEVEL_LOGSD         = 0.064,        # [CHANGED 0.060 -> 0.064] the symmetric anchor-day rule
                                        # this task has used since 2026-11-17: widen when the
                                        # anchor day is an outlier, narrow when it is not.
                                        # 2026-12-05 prints +90 against a 62.86/day base, relative
                                        # 1.522; against the record's 29 Saturdays (mean 1.038,
                                        # sd 0.284) that is z = +1.70 with 93.1% of Saturdays
                                        # below it (diag Q3).  The 2026-11-24 round widened by
                                        # +7.1% at |z| = 2.1; the same rule scaled linearly in
                                        # |z| gives +5.8% here: 0.060 x 1.058 = 0.0635 -> 0.064.
                                        # Direction matters: this anchor day is high, so the
                                        # level estimate is more likely too HIGH than too low.
    GROWTH_SD           = 0.0146,       # HELD.  The "1.75x the sd of the six window fits" rule
    GROWTH_DF           = 4,            # would give 1.75 x 0.003179 = 0.0056 at this anchor --
                                        # far too narrow, and a good illustration of why that
                                        # rule was abandoned last round: the six fits agree
                                        # closely with each other this week, which says nothing
                                        # about how far the realised path will drift over 29 days.
                                        # The rolling-origin backtest is the only direct
                                        # measurement of that and it keeps 0.0146 (sweep W2).
    RW_SD               = 0.0123,       # HELD
    REGIME_SHIFT_SD     = 0.042,        # HELD.  Independently supported again: ZERO retrospective
                                        # revisions over the six new rows (diag Q1).
    WIN_SHOCK_SD        = 0.075,        # HELD.  Per-window reporting shock, SHARED between cases
                                        # and deaths because they come out of the same sitrep --
                                        # which is precisely why it cannot absorb this round's
                                        # deaths-only move, and why the move had to go into rho.
    K_DAY_CASES         = 28.0,         # [CHANGED 27 -> 28; evidence F] measured 61.5 / 22.8 /
                                        # 29.0 / 31.0 / 29.8 / 30.3 over the last 14 / 21 / 28 /
                                        # 35 / 56 / 84 days; the 21-56 day readings average 28.1.
    K_DAY_DEATHS        = 59.0,         # [CHANGED 70 -> 59; evidence F] measured 52.8 / 47.5 /
                                        # 65.2 / 51.0 / 71.0 / 46.4 over the same windows; the
                                        # 21-56 day readings average 58.6.  Day-to-day death
                                        # dispersion has RISEN since last round (k down from 70),
                                        # consistent with the 31..49 spread of the last six days,
                                        # and this widens the deaths rows at every horizon.

    # --- reporting artefacts -------------------------------------------------------------------
    MISS_PROB           = 0.05,         # P(the horizon Sunday itself carries no sitrep).
                                        # [evidence H] Sundays reported 28/29 over the record and
                                        # 12/12 in the last 12; 11 of the 206 days to the anchor
                                        # are blank (5.3%), and only one of the last 30
                                        # (2026-11-02), which is still blank five weeks on.  HELD.
    MISS_TWO_DAY_SHARE  = 0.25,
    MISS_PROB_HOLIDAY   = 0.09,         # [NEW] P(no sitrep) for a horizon Sunday whose window
                                        # contains a major public holiday.  BOTH the +3 window
                                        # (2026-12-21..12-27, containing Christmas) and the +4
                                        # window (2026-12-28..2027-01-03, containing New Year)
                                        # do, and the horizon dates themselves fall two days after
                                        # each.  The series begins 2026-05-14 and therefore
                                        # contains NO December and NO end-of-year period at all,
                                        # so there is no in-series base rate to measure and none
                                        # is invented: 0.09 is simply the standing 0.05 roughly
                                        # doubled, declared in advance as a judgment call.  Note
                                        # the metric is CUMULATIVE, so a sitrep missed INSIDE a
                                        # window is absorbed by the next day's row and changes
                                        # nothing; only a missing row ON the horizon date
                                        # truncates a window.  That is why this is a small knob
                                        # and why it fattens only the lower tail at +3 and +4.
    WIN_SHOCK_SD_HOLIDAY = 0.095,       # [NEW] the per-window reporting shock for those same two
                                        # windows, 0.075 raised to 0.095.  Confirmation tempo over
                                        # a holiday fortnight can slow and then catch up, which is
                                        # exactly a larger window-level reporting shock; with no
                                        # December in the record the size is a declared judgment
                                        # call, not a measurement.  It widens +3 and +4 by about
                                        # two percentage points of the median at the 90% level and
                                        # leaves +1 and +2 untouched.
    DEATH_ONLY_MISS_PROB = 0.010,       # ZERO deaths-only and ZERO cases-only blanks in the
                                        # 206-day record (evidence H); token rate kept
    DUMP_HAZARD         = 0.0030,       # per day: ONE bulk reclassification in the usable record
                                        # (2026-07-22, +369 in a day against a 65.6/day trailing
                                        # mean), 136 dump-free days since.  HELD.
    DUMP_MEDIAN         = 250.0,
    DUMP_LOGSD          = 0.55,
    DUMP_DEATH_SHARE    = 0.60,         # the 2026-07-22 step's own within-step ratio was 0.64

    # --- the right-truncation knob, measured and LEFT OFF ---------------------------------------
    #     diag Q4: the last TWO reported days run at 1.119x their own trailing 7-day base for
    #     cases (70.2nd percentile of 188 comparable pairs) and 0.925x for deaths (34.6th).  Over
    #     three days, 1.053 (57.2nd) and 1.079 (53.5th).  Ordinary in both metrics and in both
    #     directions; there is nothing to correct and no rebound to apply.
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


def _rho_weekly(cases, deaths, anchor, nweeks=16):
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
    x = np.arange(n - 1, -1, -1, dtype=float)          # increasing in time
    A = np.vstack([np.ones_like(x), x]).T
    beta, *_ = np.linalg.lstsq(A, np.log(v), rcond=None)
    return float(beta[1])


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

    # --- ratio level, recentred by the drift ---------------------------------------------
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
    rho = num / den if den > 0 else 0.5
    rho = min(max(rho, P["RHO_CLIP"][0]), P["RHO_CLIP"][1])

    return {"L0": L0, "r0": r0, "r_fit": r_fit, "rho": rho,
            "rho_beta": beta, "rho_beta_fit": beta_fit,
            "rho_beta_fit_raw": beta_fit_raw, "rho_slopes": slopes,
            "rho_weekly": rhos_wk,
            "growth_fits": fits, "growth_fits_robust": fits_robust,
            "level_windows": lvl, "rho_windows": rhos,
            "weekday_cases": _weekday_rel(cases, anchor, P["WEEKDAY_SHRINK"]),
            "weekday_deaths": _weekday_rel(deaths, anchor, P["WEEKDAY_SHRINK"])}


# ---------------------------------------------------------------------------------------------
def simulate(fr, est, n_paths=200_000, seed=20261208, P=PARAMS):
    """Joint predictive distribution over the four reported increments.

    One draw per path of: level multiplier, growth rate, regime shift, ratio slope; one
    continuous random walk; one shock per window shared by cases and deaths.  `new` and
    `cumulative` are accumulated ON EACH PATH, so the four horizons are dependent and
    cumulative = anchor + cumsum(new) holds path-by-path.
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

    # ---- the ratio path: a DAMPED central drift plus a per-path slope and per-window noise ---
    s5 = rng.standard_t(5, N) / math.sqrt(5 / 3.0)
    slope = est["rho_beta"] + P["RHO_SLOPE_SD"] * s5          # per week, both signs
    lam_r = math.log(P["RHO_DAMP"]) / 7.0
    wk_damped = (tday.copy() if lam_r == 0.0 else (np.exp(lam_r * tday) - 1.0) / lam_r) / 7.0
    eps = rng.normal(0.0, P["RHO_EPS_SD"], (N, 4))[:, widx]
    rho_d = np.clip(est["rho"] * np.exp(np.outer(slope, wk_damped) + eps),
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
    for k in range(4):
        sel = widx == k
        n_days = int(sel.sum())
        m = mu_c[:, sel].sum(axis=1)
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
    for k in range(4):
        sel = widx == k
        n_days = int(sel.sum())
        m = mu_d_day[:, sel].sum(axis=1) * dev[:, k] ** P["DEATH_CASE_NOISE_SHARE"]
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
    fr = frame(dt.date(2026, 12, 8))
    est = estimate(fr)
    print("anchor", fr["anchor_date"], fr["anchor_cases"], fr["anchor_deaths"])
    print("horizons", [str(h) for h in fr["horizons"]],
          [(h - fr["anchor_date"]).days for h in fr["horizons"]])
    print("L0 %.4f  (x7 = %.2f)" % (est["L0"], est["L0"] * 7))
    print("r_fit %.6f  r0 %.6f" % (est["r_fit"], est["r0"]))
    print("rho_slopes", {k: (round(v, 5) if v is not None else None)
                         for k, v in est["rho_slopes"].items()})
    print("rho_beta_fit %.5f  rho_beta %.5f" % (est["rho_beta_fit"], est["rho_beta"]))
    print("rho windows", {k: {kk: round(vv, 5) for kk, vv in v.items()}
                          for k, v in est["rho_windows"].items()})
    print("rho0 %.5f   rho0 x L0 x 7 = %.2f" % (est["rho"], est["rho"] * est["L0"] * 7))
