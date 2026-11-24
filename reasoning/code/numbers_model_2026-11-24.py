#!/usr/bin/env python3.13
"""THE MODEL for the DRC reported-confirmed numbers forecast, round 2026-11-24.

Holds (a) the named PARAMS block, (b) the estimator `estimate()` and (c) the Monte Carlo
`simulate()`.  Imported unchanged by the generator (numbers_forecast_2026-11-24.py), by the
rolling-origin backtest (numbers_backtest_2026-11-24.py) and by the sweep / window check, so
everything that is scored is exactly the procedure that ships.

Forecasts REPORTED CONFIRMED counts only -- what the national INSP sitrep series prints on a
horizon date.  No under-reporting correction, no infection model, nothing clinical, laboratory
or operational.

Evidence references: reasoning/code/numbers_evidence_2026-11-24.json (PART letters) and
reasoning/code/numbers_diag2_2026-11-24.json (Q numbers).

Architecture carried forward unchanged from numbers_model_2026-11-17.py; every parameter below
was re-estimated at the new anchor 2026-11-20 and the ones that moved are flagged [CHANGED].
"""
import csv, math, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"

# =============================================================================================
# NAMED PARAMETERS.  Every judgment call in this forecast is one of these.  [BT] = chosen or
# confirmed by the rolling-origin backtest numbers_backtest_2026-11-24.py.
# =============================================================================================
PARAMS = dict(
    # --- central level: weights on trailing-window mean daily reported case rates -------------
    #     Evidence A, cases/day over the W days ending at the anchor 2026-11-20 (a Friday):
    #        W =   7    10    14    21    28    35    42    56
    #     c/day 63.71 64.80 63.14 64.19 67.36 67.06 67.81 67.38
    #     The short/medium SPLIT has all but closed: W = 7..21 read 63.1-64.8 and only W = 28
    #     stands out at 67.4, a 6.7% top-to-bottom spread against 7% last round.  The three most
    #     recent anchor-grid weeks are 446 / 438 / 464 -- a flat plateau, not a decline.
    #     HELD on the equal five-window blend for a fourth round (see the 2026-11-17 reasoning
    #     file section 5.3 for the regime-stability argument, re-confirmed in backtest PART D).
    LEVEL_WEIGHTS       = {7: 0.20, 10: 0.20, 14: 0.20, 21: 0.20, 28: 0.20},

    # --- central growth: weights on interval-censored quasi-Poisson fits (evidence E) ---------
    #     The six fits at this anchor, per day (weekly factor in brackets):
    #        W = 10  -0.028659 (x0.818)   W = 28  -0.009228 (x0.937)
    #        W = 14  -0.000070 (x1.000)   W = 42  -0.003907 (x0.973)
    #        W = 21  -0.001822 (x0.987)   W = 56  -0.001148 (x0.992)
    #     The W = 10 fit is an OUTLIER driven by the last reported day: quasi-Poisson dispersion
    #     phi = 6.82 in that window (3.5-5.8 elsewhere), and the jackknife (evidence K) moves it
    #     from -0.0287 to -0.0059 when 2026-11-20 alone is dropped -- 79% of it rests on one
    #     observation.  Its weight is only 0.10 and after the 0.65 shrinkage it contributes
    #     -0.0010/day, so the weights are HELD rather than re-tuned on one round's noise
    #     (unchanged for a sixth round).
    GROWTH_WEIGHTS      = {10: 0.10, 14: 0.15, 21: 0.20, 28: 0.25, 42: 0.15, 56: 0.15},

    #     OPT-IN ROBUSTNESS VARIANT, priced in backtest PART J and in the window check but NOT
    #     shipped: refit each window with its single most influential day removed.  It matters a
    #     great deal arithmetically this round -- r_fit moves from -0.006306 to +0.000251, i.e.
    #     the ENTIRE fitted decline rests on dropping one day per window (2026-11-20 in all six)
    #     -- which is why it is re-priced rather than waved through.  The backtest declines it
    #     again (PART J).
    GROWTH_DROP_MAX_INFLUENCE = False,

    # --- shrinkage of the fitted trend toward the naive persistence baseline (r = 0) ----------
    #     [BT PART B] How much of the fitted decline to carry forward.  r_fit = -0.006306/day
    #     (weekly x0.9568); 0.65 keeps 35% of it, giving r0 = -0.002207/day (weekly x0.9847).
    #     Four reasons to keep shrinking hard at this anchor:
    #      (i)   THE FIT RESTS ON ONE DAY.  Dropping the most influential day in each window
    #            takes r_fit from -0.006306 to +0.000251 (evidence K) -- 104% of it.
    #      (ii)  THE STEP TEST IS NOT SIGNIFICANT.  Last 12 days 64.33 cases/day against 66.43
    #            over the 14 before: ratio 0.9685, z = -0.66 under Poisson and -0.42 once the
    #            measured over-dispersion is allowed for (evidence L).
    #      (iii) WEEKLY MOVES MEAN-REVERT.  Lag-1 autocorrelation of week-on-week log changes is
    #            -0.075 over the whole record and -0.275 over the last 16 weeks for cases
    #            (diag2 Q4).  Extrapolating a fitted weekly trend is, in this series, at best
    #            uninformative.
    #      (iv)  NO PUBLISHED SOURCE CALLS A DECLINE.  ECDC's 2026-11-19 update reports contact
    #            follow-up DOWN to 81.6% (83.1% a week earlier, 84.0% in week 44, 87.1% in
    #            October) and the outbreak "likely larger than reported"; Africa CDC said on
    #            2026-11-15 that it is "still not under control".
    #     Held at 0.65 for a fourth round; backtest sweep in PART B.
    GROWTH_PERSISTENCE_WEIGHT = 0.65,
    DAMP                = 0.85,         # per week: the drawn rate decays toward 0, symmetrically,
                                        # so a drawn rebound damps exactly as a drawn decline does

    # --- reported deaths / reported cases ----------------------------------------------------
    #     Trailing windows at this anchor (evidence C):
    #        W =  7     10     14     21     28     35     42     56     84
    #      rho  0.545  0.528  0.535  0.532  0.515  0.528  0.513  0.510  0.501
    #     Weekly grid newest first: 0.545 0.525 0.526 0.474 0.579 0.441 0.498 0.503 0.469 0.477
    #     -- scatter of +-0.05 with no visible slope.  14-day blocks: 0.535 / 0.498 / 0.507 /
    #     0.501 / 0.474 (diag2 Q6).  Last 28 days 0.5154 against 0.5040 over the 28 before, a
    #     move of only +2.3% (it was +8.4% last round), so the LEVEL has essentially stopped
    #     moving; the weighted straddle reads 0.5265 against 0.5204 last round.
    #     NO DRIFT.  The log(rho)-on-week slope is +0.0416 (t = 2.83) over 4 weeks but only
    #     +0.0141 (t = 1.76) over 10, +0.0099 (t = 1.70) over 12 and +0.0027 (t = 0.54) over 14,
    #     and a moving-block bootstrap puts the observed last-4-week mean of 0.5174 at the
    #     71.6th percentile of a NO-TREND resample -- 28.4% of resamples reach it or more
    #     (diag2 Q2).  That is weaker evidence of a trend than last round (17.7%).
    RHO_WEIGHTS         = {7: 0.25, 14: 0.25, 28: 0.30, 56: 0.20},
    RHO_ADJ             = 1.000,        # [BT PART E]
    RHO_BETA            = 0.000,        # no drift imposed in either direction (see above)
    RHO_SLOPE_SD        = 0.022,        # per-path ratio slope, t(5), both signs.  HELD: the
                                        # 10-week slope estimate is +0.0141/wk with se 0.0080,
                                        # so 0.022 is ~2.7x that se and brackets both a
                                        # continued rise and a reversion.  At +4 it spans rho
                                        # x0.86..x1.16 = 0.45..0.61, covering the full 14-day
                                        # block range in the record (0.474 .. 0.535).
    RHO_EPS_SD          = 0.020,        # per-window ratio noise.  Measured DETRENDED weekly
                                        # log-sd 0.027 (4 wk) / 0.087 (6) / 0.077 (8) / 0.068
                                        # (10) / 0.067 (12) (diag2 Q2).  NegBin counting noise
                                        # at the new K values already supplies ~0.082 of it, so
                                        # almost nothing independent is identified.  HELD.
    RHO_CLIP            = (0.25, 0.75),
    DEATH_LAG_DAYS      = 1,            # still barely identified; kept as a convention
    DEATH_CASE_NOISE_SHARE = 0.85,      # how strongly deaths track the realised noisy case count

    # --- weekday profile ---------------------------------------------------------------------
    #     The +1 window (2026-11-21 Sat .. 2026-11-29 Sun) is NINE days and contains two
    #     Saturdays and two Sundays.  Measured relatives over 56 days (evidence D): cases spread
    #     sd 0.0649 against a per-cell sampling se of 0.0850; deaths 0.0448 against 0.0805.  NO
    #     detectable weekday signal in either metric, for the fifth round running.  Taken at face
    #     value the profile makes the 9-day bridge x1.2924 of a week against the naive x1.2857
    #     (+0.5%); shrunk to a quarter it is x1.2874 (+0.13%).  Independently, the 153 observed
    #     9-day spans in the record average 1.2813x their own trailing 7-day span, sd 0.089
    #     (diag2 Q5) -- i.e. the naive 9/7 is right to within 0.3%.
    WEEKDAY_SHRINK      = 0.25,

    # --- spread ------------------------------------------------------------------------------
    LEVEL_LOGSD         = 0.075,        # [CHANGED 0.070 -> 0.075] REVERTED, by the 2026-11-17
                                        # round's own stated rule.  That round cut 0.075 -> 0.070
                                        # because "the anchor day is no longer an outlier".  This
                                        # round it IS: 2026-11-20 printed +39 against a trailing
                                        # 7-day mean of 67.0, a relative of 0.582 when the
                                        # record's 18 Fridays average 0.976 (sd 0.186), i.e.
                                        # z = -2.1 (diag2 Q7).  The anchor LEVEL is therefore
                                        # less well pinned than a week ago.
    GROWTH_SD           = 0.0190,       # [CHANGED 0.0160 -> 0.0190; BT PART C / sweep PART W2]
    GROWTH_DF           = 5,            # per-day sd of the drawn growth rate, Student-t(5).
                                        # WIDENED because the six window fits of evidence E now
                                        # disagree twice as much: their sd is 0.01088/day against
                                        # 0.0054 last round, and the jackknife spread has widened
                                        # with it (W = 10 jk sd 0.0074, W = 14 0.0039).  0.0190
                                        # is 1.75x the full window-fit sd and 5.2x the sd with
                                        # the outlying W = 10 fit removed (0.00363), i.e. it
                                        # straddles the two readings rather than taking a side.
    RW_SD               = 0.0145,       # per-day random walk on log intensity: correlated drift
                                        # a single growth rate cannot represent
    REGIME_SHIFT_SD     = 0.050,        # one persistent step per path (reporting/ascertainment)
    WIN_SHOCK_SD        = 0.085,        # [CHANGED 0.105 -> 0.085; BT PART C / sweep PART W2]
                                        # per-window reporting shock, SHARED between cases and
                                        # deaths (they come out of the same sitrep).  TRIMMED to
                                        # pay for the much larger NegBin counting noise implied
                                        # by the re-measured K values below, and because the live
                                        # record of 17 rounds still reads pooled cov50 0.62
                                        # (cases) / 0.59 (deaths) and cov90 0.95 / 0.95 against
                                        # a nominal 0.50 / 0.90 (evidence P) -- the published
                                        # intervals have been persistently a little too wide.
    K_DAY_CASES         = 22.0,         # [CHANGED 35 -> 22; evidence F] measured 14.6 / 20.6 /
                                        # 21.6 / 20.3 / 26.4 over the last 14 / 21 / 28 / 35 / 56
                                        # days; the 21-56 day readings average 22.2.  Day-to-day
                                        # over-dispersion has roughly doubled over the past month
                                        # (the +109 of 2026-11-17 against the +39 of 2026-11-20),
                                        # and this is where that shows up.
    K_DAY_DEATHS        = 60.0,         # [CHANGED 80 -> 60; evidence F] measured 39.4 / 44.9 /
                                        # 71.5 / 69.5 / 55.8 over the same windows; the 21-56 day
                                        # readings average 60.4.

    # --- reporting artefacts -----------------------------------------------------------------
    MISS_PROB           = 0.05,         # P(the horizon Sunday itself carries no sitrep).
                                        # [evidence H] Sundays reported 26/27 over the record and
                                        # 12/12 in the last 12; 1 of the last 30 days
                                        # (Mon 2026-11-02) is unreported for both metrics -- and
                                        # it is STILL blank three weeks later (diag2 Q1), so a
                                        # gap is not always backfilled
    MISS_TWO_DAY_SHARE  = 0.25,
    DEATH_ONLY_MISS_PROB = 0.010,       # there are ZERO deaths-only blanks in the 191-day record
                                        # (evidence H); kept at a token rate rather than removed
    DUMP_HAZARD         = 0.0030,       # per day: ONE bulk reclassification in the usable record
                                        # (2026-07-22, +369 in a day against a 65.6/day trailing
                                        # mean), 121 dump-free days since, and the suspected-case
                                        # columns have been blank since 2026-08-04.  ECDC still
                                        # describes DRC's figures as "under continuous review and
                                        # harmonisation" (2026-11-19), so not cut to zero.
    DUMP_MEDIAN         = 250.0,
    DUMP_LOGSD          = 0.55,
    DUMP_DEATH_SHARE    = 0.60,         # the 2026-07-22 step's own within-step ratio was 0.64

    # --- the right-truncation knob, measured and DELIBERATELY LEFT OFF -----------------------
    #     diag2 Q7: the last two reported days (2026-11-19 +43, 2026-11-20 +39) run at 0.612 of
    #     their own trailing 7-day base.  Only 1.3% of the record's 157 comparable day-pairs are
    #     that low or lower.  In the 5 comparable episodes the FOLLOWING 7 days ran at 1.278x the
    #     pre-dip base against 1.124x for all 157 pairs -- i.e. a ~14% rebound -- which would
    #     justify multiplying the central level up.  It is NOT applied: n = 5, the per-episode sd
    #     is 0.772, so 1.278 sits 0.45 standard errors from the all-pairs mean.  Left at 1.000
    #     and priced in the window check instead.  The heavy growth shrinkage (0.65) and the
    #     widened LEVEL_LOGSD already carry the uncertainty this creates.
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
def simulate(fr, est, n_paths=200_000, seed=20261124, P=PARAMS):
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
