#!/usr/bin/env python3.13
"""THE MODEL for the DRC reported-confirmed numbers forecast, round 2026-12-01.

Holds (a) the named PARAMS block -- every judgment call in this forecast is one of these --
(b) the estimator `estimate()` and (c) the Monte Carlo `simulate()`.  Imported UNCHANGED by the
generator (numbers_forecast_2026-12-01.py), by the rolling-origin backtest
(numbers_backtest_2026-12-01.py) and by the one-parameter sweep (numbers_windowcheck_2026-12-01.py),
so everything that is scored below is exactly the procedure that ships.

Forecasts REPORTED CONFIRMED counts only -- what the DRC national INSP sitrep series prints on a
horizon date.  No under-reporting correction, no infection model, nothing clinical, laboratory
or operational.

Evidence references: reasoning/code/numbers_evidence_2026-12-01.json (PART letters) and
reasoning/code/numbers_diag_2026-12-01.json (Q numbers).

Architecture carried forward unchanged from numbers_model_2026-11-24.py; every parameter below
was RE-ESTIMATED at the new anchor 2026-11-29 and the ones that moved are flagged [CHANGED].
"""
import csv, math, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"

# =============================================================================================
# NAMED PARAMETERS
# =============================================================================================
PARAMS = dict(
    # --- central level: weights on trailing-window mean daily reported case rates -------------
    #     Evidence A, cases/day over the W days ending at the anchor 2026-11-29 (a SUNDAY):
    #        W =   5     7     9    10    12    14    18    21    24    28    35    42    56
    #     c/day 69.0  68.6  67.1  64.3  62.8  66.7  64.9  65.5  65.1  65.5  65.9  67.0  67.2
    #     The five level windows read 68.57 / 64.30 / 66.71 / 65.52 / 65.50 -- a top-to-bottom
    #     spread of 6.6%, and the short/medium split that dominated October has CLOSED: W=7 is
    #     now the HIGHEST, not the lowest.  The W=10 and W=12 dips are the 19-20 Nov low pair
    #     sitting inside those windows.  Anchor-grid weeks are 480 / 454 / 442 / 458 / 472 --
    #     a flat plateau (diag Q9: every trend slope from 4 to 12 weeks has |t| <= 1.15).
    #     HELD on the equal five-window blend for a fifth round.
    LEVEL_WEIGHTS       = {7: 0.20, 10: 0.20, 14: 0.20, 21: 0.20, 28: 0.20},

    # --- central growth: weights on interval-censored quasi-Poisson fits (evidence E) ---------
    #     The six fits at this anchor, per day (weekly factor in brackets):
    #        W = 10  +0.022357 (x1.169)   W = 28  -0.000084 (x0.999)
    #        W = 14  -0.007578 (x0.948)   W = 42  -0.002439 (x0.983)
    #        W = 21  +0.000535 (x1.004)   W = 56  -0.001094 (x0.992)
    #     Weighted r_fit = +0.000655/day (weekly x1.0046) -- the flattest reading of any round.
    #     The W = 10 fit is again the outlier, this time POSITIVE, because the 19-20 Nov low pair
    #     now sits at the START of that window instead of its end.  Its weight is 0.10 and after
    #     the 0.65 shrinkage it contributes +0.0008/day.  Weights HELD for a seventh round.
    GROWTH_WEIGHTS      = {10: 0.10, 14: 0.15, 21: 0.20, 28: 0.25, 42: 0.15, 56: 0.15},

    #     OPT-IN ROBUSTNESS VARIANT, priced in backtest PART J and in the window check but NOT
    #     shipped: refit each window with its single most influential day removed.  2026-11-29
    #     (+48 against a 68.6/day base, rel 0.676) is the most influential day in ALL SIX
    #     windows, and dropping it moves r_fit from +0.000655 to +0.006429 -- i.e. the anchor day
    #     is holding the fit down by ~0.0058/day (weekly x0.96).  Last round the same day-drop
    #     test moved the fit the other way.  Declined again by the backtest (PART J).
    GROWTH_DROP_MAX_INFLUENCE = False,

    # --- shrinkage of the fitted trend toward the naive persistence baseline (r = 0) ----------
    #     [BT PART B] r_fit = +0.000655/day; 0.65 keeps 35% of it, giving r0 = +0.000229/day
    #     (weekly x1.0016).  The shrinkage barely matters this round because the fit is already
    #     ~0, but it is HELD at 0.65 for a fifth round on the same four arguments, all re-measured:
    #      (i)   THE FIT RESTS ON ONE DAY.  Dropping the most influential day in each window takes
    #            r_fit from +0.000655 to +0.006429 (evidence K) -- a swing of ~9x its own value.
    #      (ii)  THE STEP TEST IS NOT SIGNIFICANT.  Last 12 days 62.75 cases/day against 67.50
    #            over the 14 before: ratio 0.9296, z = -1.49 under Poisson, z = -0.95 once the
    #            measured over-dispersion is allowed for (evidence L).  The weekly grid reads the
    #            opposite sign (+0.0557 log change), so the two cuts disagree -- noise, not trend.
    #      (iii) WEEKLY MOVES MEAN-REVERT.  Lag-1 autocorrelation of week-on-week log changes is
    #            -0.125 over 25 weeks and -0.190 over the last 16 for cases (-0.178 / -0.215 for
    #            deaths) (diag Q4).  Extrapolating a fitted weekly trend is uninformative here.
    #      (iv)  NO PUBLISHED SOURCE CALLS A DECLINE.  ECDC's 2026-11-26 update reports 69 of 178
    #            health zones (68 a week earlier), contact follow-up 85.1% (up from 81.6%), and
    #            the outbreak "likely larger than currently reported"; Africa CDC said on
    #            2026-11-15 that it is "still not under control".
    GROWTH_PERSISTENCE_WEIGHT = 0.65,
    DAMP                = 0.85,         # per week: the drawn rate decays toward 0, symmetrically,
                                        # so a drawn rebound damps exactly as a drawn decline does

    # --- reported deaths / reported cases ----------------------------------------------------
    #     Trailing windows at this anchor (evidence C):
    #        W =  7     10     14     21     28     35     42     56     84
    #      rho  0.521  0.513  0.524  0.529  0.521  0.518  0.526  0.514  0.503
    #     -- the tightest spread of the whole record (0.513-0.529 over W = 7..42).  Weekly grid
    #     newest first: 0.521 0.526 0.541 0.498 0.506 0.561 0.455 0.503 0.460 0.501.  14-day
    #     blocks: 0.524 / 0.519 / 0.535 / 0.478 / 0.478 / 0.483 (diag Q6) -- a LEVEL STEP from
    #     ~0.48 to ~0.52 that happened in mid-October and has now held for three blocks.
    #     The weighted straddle reads 0.5203 against 0.5265 last round.
    #     NO DRIFT.  log(rho)-on-week slopes (diag Q2): +0.0109 (4 wk, t 0.63), -0.0049 (6, -0.43),
    #     +0.0101 (8, 1.04), +0.0110 (10, 1.68), +0.0096 (12, 2.06), +0.0064 (14, 1.66).  The
    #     4- and 6-week slopes -- the ones that would have to carry a live trend -- are ~0 and of
    #     opposite signs; the 10-14 week slopes are picking up the mid-October LEVEL step, which
    #     the level estimate already contains.  A moving-block bootstrap puts the observed
    #     last-4-week mean of 0.5215 at the 88.6th percentile of a NO-TREND resample (11.4% of
    #     resamples reach it).  Not enough to impose a drift on top of a level that already moved.
    RHO_WEIGHTS         = {7: 0.25, 14: 0.25, 28: 0.30, 56: 0.20},
    RHO_ADJ             = 1.000,        # [BT PART E]
    RHO_BETA            = 0.000,        # no drift imposed in either direction (see above)
    RHO_SLOPE_SD        = 0.022,        # per-path ratio slope, t(5), both signs.  HELD: the
                                        # 10-week slope estimate is +0.0110/wk with se 0.0066,
                                        # so 0.022 is ~3.3x that se and brackets both a continued
                                        # rise and a reversion to the ~0.48 of September.  At +4
                                        # it spans rho x0.87..x1.15 = 0.45..0.60, covering the
                                        # full 14-day block range in the record (0.478..0.535).
    RHO_EPS_SD          = 0.020,        # per-window ratio noise.  NegBin counting noise at the
                                        # new K values already supplies ~0.074 of the weekly
                                        # ratio scatter, so little independent noise is
                                        # identified.  HELD.
    RHO_CLIP            = (0.25, 0.75),
    DEATH_LAG_DAYS      = 1,            # still barely identified; kept as a convention
    DEATH_CASE_NOISE_SHARE = 0.85,      # how strongly deaths track the realised noisy case count

    # --- weekday profile ---------------------------------------------------------------------
    #     IRRELEVANT TO THE AGGREGATES THIS ROUND.  The anchor is a SUNDAY, so all four windows
    #     are exactly 7 days and each contains exactly one of every weekday; because the measured
    #     relatives are renormalised to mean 1, any 7-day window sums to the same total whatever
    #     the profile is.  Kept in the code for the daily intensity path only.  Measured over 56
    #     days (evidence D): cases spread sd 0.0804 against a per-cell sampling se of 0.0807;
    #     deaths 0.0624 against 0.0785.  NO detectable weekday signal in either metric, sixth
    #     round running.
    WEEKDAY_SHRINK      = 0.25,

    # --- spread ------------------------------------------------------------------------------
    #     WIDTH RECALIBRATION.  Three independent readings agreed that the published intervals
    #     have been too wide, and this round acts on them instead of nudging one knob again:
    #       (1) the live record of 18 shipped rounds (evidence P): cases cov50 0.667 / cov90 0.955,
    #           deaths 0.636 / 0.955, against a nominal 0.50 / 0.90;
    #       (2) the rolling-origin backtest at the carried-forward settings, 20 origins x 4
    #           horizons: cases cov50 0.743 / cov90 0.932, deaths 0.595 / 0.919;
    #       (3) the same backtest restricted to the plateau regime: cases 0.804 / 0.978.
    #     numbers_widthsweep_2026-12-01.py separated the near-Gaussian CORE block (LEVEL_LOGSD,
    #     REGIME_SHIFT_SD, WIN_SHOCK_SD, RW_SD -- dominates +1) from the heavy-tailed DRIFT block
    #     (GROWTH_SD x Student-t -- dominates +4) and showed that a pure global rescale cannot fix
    #     both levels at once: the empirical error distribution is PEAKED WITH FAT TAILS (cases
    #     log-error sd 0.232 over all origins, 0.144 over the plateau, 0.057 over the last eight
    #     +1 calls).  numbers_widthpick_2026-12-01.py then priced seven named candidates on relWIS
    #     and on coverage by metric and horizon.  The shipped setting is candidate C: core x0.85,
    #     drift x0.80, and GROWTH_DF 5 -> 4 so the far tail is NOT narrowed with the core.
    #       candidate          C relWIS  C cov50/90   D relWIS  D cov50/90
    #       A (carried fwd)     0.1405   0.743/0.932   0.1650   0.595/0.919
    #       C (SHIPPED)         0.1369   0.662/0.892   0.1635   0.527/0.878
    #       D (narrower)        0.1364   0.608/0.865   0.1633   0.527/0.865
    #     C is taken rather than the grid optimum D because D buys 0.0005 of relWIS by pushing
    #     cov90 to 0.865 -- below nominal -- and because 17 of these 20 origins sit in one calm
    #     stretch; December adds a holiday-period reporting risk this series has never been
    #     through.  C still leaves cases mildly conservative (cov50 0.662) and puts deaths on
    #     nominal (0.527).  Published +1 50% width falls from 23.4% of the median to 20.8%, and
    #     the +4 90% width from 133% to 89%.
    LEVEL_LOGSD         = 0.060,        # [CHANGED 0.075 -> 0.060] Two reasons compound.  (a) By
                                        # the symmetric rule the 2026-11-17 round stated and the
                                        # 2026-11-24 round reversed -- widen when the anchor day
                                        # is an outlier, narrow when it is not -- 0.075 reverts to
                                        # 0.070: last round 2026-11-20 sat at z = -2.1 for a
                                        # Friday, whereas 2026-11-29 prints +48 on a 68.57/day
                                        # base, relative 0.676, which is z = -0.50 against all 181
                                        # daily relatives and z = -0.96 against the record's 27
                                        # Sundays (mean 0.979, sd 0.315), with 7.4% of Sundays
                                        # lower (diag Q5) -- low, but ordinary.  (b) The width
                                        # recalibration above then takes 0.070 x 0.85 = 0.060.
    GROWTH_SD           = 0.0146,       # [CHANGED 0.0190 -> 0.0146; width sweep W2 / pick C]
    GROWTH_DF           = 4,            # [CHANGED 5 -> 4] per-day sd of the drawn growth rate,
                                        # Student-t.  The "1.75x the window-fit sd" rule used in
                                        # the last two rounds would give 1.75 x 0.010411 = 0.0182
                                        # at this anchor, but that rule describes the SAMPLING
                                        # error of the six fits, not how far the realised path
                                        # actually drifts, and the rolling-origin backtest -- the
                                        # only direct measurement of the latter -- prices it too
                                        # wide at every horizon.  0.0146 is still 1.40x the
                                        # window-fit sd and 4.5x the sd of the five fits with the
                                        # outlying W = 10 removed (0.003246).  Dropping the
                                        # degrees of freedom to 4 fattens the far tail (the 99.9th
                                        # percentile of the standardised draw rises from 4.57 to
                                        # 5.07), so the narrowing is taken out of the core and not
                                        # out of the protection against a regime break.
    RW_SD               = 0.0123,       # [CHANGED 0.0145 -> 0.0123; = 0.0145 x 0.85] per-day
                                        # random walk on log intensity: correlated drift a single
                                        # growth rate cannot represent
    REGIME_SHIFT_SD     = 0.042,        # [CHANGED 0.050 -> 0.042; = 0.050 x 0.85] one persistent
                                        # step per path (reporting/ascertainment).  Independently
                                        # supported this round: the series carried ZERO
                                        # retrospective revisions over the nine new rows (diag Q1)
                                        # and ECDC's seven most recent data cut-offs reproduce the
                                        # in-repo rows exactly, so there is no live evidence of a
                                        # reporting regime moving under the series.
    WIN_SHOCK_SD        = 0.075,        # [CHANGED 0.085 -> 0.075; = 0.088 x 0.85] per-window
                                        # reporting shock, SHARED between cases and deaths (they
                                        # come out of the same sitrep).  The intermediate 0.088 is
                                        # 0.085 lifted in quadrature to pay back the width the
                                        # higher K values below remove (counting noise at K = 27
                                        # contributes a weekly relative sd of 0.0864 against
                                        # 0.0931 at K = 22); the x0.85 recalibration then applies.
    K_DAY_CASES         = 27.0,         # [CHANGED 22 -> 27; evidence F] measured 17.8 / 24.1 /
                                        # 26.9 / 31.1 / 30.6 over the last 14 / 21 / 28 / 35 / 56
                                        # days; the 21-56 day readings average 28.2.  Day-to-day
                                        # over-dispersion has FALLEN back since last round (when
                                        # the same readings averaged 22.2) -- the +109 of
                                        # 2026-11-17 and the +39 of 2026-11-20 have aged out of
                                        # the short windows and the last nine days are a smooth
                                        # 59-87 band.
    K_DAY_DEATHS        = 70.0,         # [CHANGED 60 -> 70; evidence F] measured 52.7 / 66.9 /
                                        # 71.5 / 79.2 / 63.2 over the same windows; the 21-56 day
                                        # readings average 70.2.

    # --- reporting artefacts -----------------------------------------------------------------
    MISS_PROB           = 0.05,         # P(the horizon Sunday itself carries no sitrep).
                                        # [evidence H] Sundays reported 28/29 over the record and
                                        # 12/12 in the last 12; 11 of the 200 days to the anchor
                                        # are blank (5.5%), and exactly one of the last 30
                                        # (Mon 2026-11-02) -- which is STILL blank four weeks on
                                        # (diag Q1), so a gap is not always backfilled.  HELD.
    MISS_TWO_DAY_SHARE  = 0.25,
    DEATH_ONLY_MISS_PROB = 0.010,       # there are ZERO deaths-only and ZERO cases-only blanks in
                                        # the 200-day record (evidence H); token rate kept
    DUMP_HAZARD         = 0.0030,       # per day: ONE bulk reclassification in the usable record
                                        # (2026-07-22, +369 in a day against a 63.7/day trailing
                                        # mean), 130 dump-free days since, and the suspected-case
                                        # columns have been blank since 2026-08-04.  ECDC still
                                        # describes DRC's figures as "under continuous review and
                                        # harmonisation" (2026-11-26), so not cut to zero.  HELD.
    DUMP_MEDIAN         = 250.0,
    DUMP_LOGSD          = 0.55,
    DUMP_DEATH_SHARE    = 0.60,         # the 2026-07-22 step's own within-step ratio was 0.64

    # --- the right-truncation knob, measured and LEFT OFF ------------------------------------
    #     diag Q7: the last TWO reported days (2026-11-28 +64, 2026-11-29 +48) run at 0.797 of
    #     their own trailing 7-day base.  17.0% of the record's 147 comparable day-pairs are that
    #     low or lower -- ordinary, where last round the same statistic read 1.3%.  And in those
    #     25 low episodes the FOLLOWING 7 days ran at 1.029x the pre-dip base against 1.125x for
    #     all 147 pairs, i.e. the rebound is NEGATIVE, not positive.  Over three days the current
    #     relative is 0.979, at the 45th percentile.  Nothing to correct.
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
    """Refit the window with its single most influential day removed.  Robustness variant."""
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


def estimate(fr, P=PARAMS):
    """Deterministic central path: L0 (cases/day at the anchor), r0 (per-day), rho."""
    anchor, cases, deaths = fr["anchor_date"], fr["cases"], fr["deaths"]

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

    num = den = 0.0
    rhos = {}
    for W, w in P["RHO_WEIGHTS"].items():
        rc = _window_rate(cases, anchor, W)
        rd = _window_rate(deaths, anchor, W)
        if not rc or rd is None:
            continue
        rhos[W] = rd / rc
        num += w * (rd / rc); den += w
    rho = (num / den if den > 0 else 0.5) * P["RHO_ADJ"]
    rho = min(max(rho, P["RHO_CLIP"][0]), P["RHO_CLIP"][1])

    return {"L0": L0, "r0": r0, "r_fit": r_fit, "rho": rho,
            "growth_fits": fits, "growth_fits_robust": fits_robust,
            "level_windows": lvl, "rho_windows": rhos,
            "weekday_cases": _weekday_rel(cases, anchor, P["WEEKDAY_SHRINK"]),
            "weekday_deaths": _weekday_rel(deaths, anchor, P["WEEKDAY_SHRINK"])}


# ---------------------------------------------------------------------------------------------
def simulate(fr, est, n_paths=200_000, seed=20261201, P=PARAMS):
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

    wshock = np.exp(rng.normal(0.0, P["WIN_SHOCK_SD"], (N, 4)))[:, widx]
    mu_c = inten * wshock

    s5 = rng.standard_t(5, N) / math.sqrt(5 / 3.0)
    slope = P["RHO_BETA"] + P["RHO_SLOPE_SD"] * s5
    wk = (tday - 1.0) / 7.0
    eps = rng.normal(0.0, P["RHO_EPS_SD"], (N, 4))[:, widx]
    rho_d = np.clip(est["rho"] * np.exp(np.outer(slope, wk) + eps),
                    P["RHO_CLIP"][0], P["RHO_CLIP"][1])

    for k in range(3):
        miss = rng.random(N) < P["MISS_PROB"]
        two = miss & (rng.random(N) < P["MISS_TWO_DAY_SHARE"])
        hidx = (hs[k] - anchor).days - 1
        for off in (0, 1):
            sel = two if off else miss
            j = hidx - off
            if j >= 0:
                mu_c[sel, j] = 0.0
                mu_c[sel, hidx + 1] += inten[sel, j] * wshock[sel, hidx + 1]
    # The FINAL horizon has no following window to push a missed sitrep into: if 2026-12-27
    # itself carries no row, the reported cumulative on that date is the last row at or before
    # it, so the increment is simply short by the missed day(s) and is never made up inside the
    # forecast.  Horizons +1..+3 above push the missed day forward; this branch does not, which
    # is the correct asymmetry and slightly fattens the LOWER tail at +4 only.
    miss = rng.random(N) < P["MISS_PROB"]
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
    inten_lag = np.empty_like(inten)
    if lag > 0:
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
