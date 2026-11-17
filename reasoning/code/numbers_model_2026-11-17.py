#!/usr/bin/env python3.13
"""THE MODEL for the DRC reported-confirmed numbers forecast, round 2026-11-17.

Holds (a) the named PARAMS block, (b) the estimator `estimate()` and (c) the Monte Carlo
`simulate()`.  Imported unchanged by the generator (numbers_forecast_2026-11-17.py), by the
rolling-origin backtest (numbers_backtest_2026-11-17.py) and by the sweep / window check, so
everything that is scored is exactly the procedure that ships.

Forecasts REPORTED CONFIRMED counts only -- what the national INSP sitrep series prints on a
horizon date.  No under-reporting correction, no infection model, nothing clinical, laboratory
or operational.

Evidence references below are to reasoning/code/numbers_evidence_2026-11-17.json (PART letters)
and numbers_diag2_2026-11-17.json (Q numbers).
"""
import csv, math, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"

# =============================================================================================
# NAMED PARAMETERS.  Every judgment call in this forecast is one of these.  The note beside each
# says what it rests on.  [BT] = chosen or confirmed by the rolling-origin backtest.
# =============================================================================================
PARAMS = dict(
    # --- central level: weights on trailing-window mean daily reported case rates -------------
    #     Evidence A, cases/day over the W days ending at the anchor 2026-11-14:
    #        W =   5     7     8    10    12    14    18    21    24    28    35    42    56
    #     c/day  66.8  65.1  62.3  63.5  64.9  64.9  65.7  67.2  67.1  68.6  68.5  67.4  66.1
    #     The 7% short/medium SPLIT that dominated the 2026-11-10 round has largely CLOSED:
    #     W=7..14 now read 63-65 and W=21..28 read 67-69, a 5-6% gradient that is simply the
    #     epidemic easing from ~505/week (the two weeks ending 10-24 and 10-17) to ~455/week
    #     (the two weeks ending 11-07 and 11-14).  Blending five windows straddles that step
    #     instead of picking a side.  Equal weights over {7,10,14,21,28} were chosen by the
    #     rolling-origin backtest in the 2026-11-03 round and are re-confirmed on this round's
    #     origins (backtest PART D).
    LEVEL_WEIGHTS       = {7: 0.20, 10: 0.20, 14: 0.20, 21: 0.20, 28: 0.20},

    # --- central growth: weights on interval-censored quasi-Poisson fits (evidence E) ---------
    #     Unchanged for a fifth round.  The six fits now read, per day:
    #        W = 10   +0.00239     W = 28   -0.00839
    #        W = 14   -0.00512     W = 42   -0.00086
    #        W = 21   -0.01074     W = 56   +0.00177
    #     i.e. a shallow decline concentrated in the 14-28 day windows, with the 10-day window
    #     back to slightly POSITIVE.  One week ago the same six read +0.0024 nowhere: they were
    #     -0.0153, -0.0243, -0.0128, -0.0058, +0.0004, +0.0018.  The sharp short-window decline
    #     of the 2026-11-10 round HAS NOT PERSISTED -- the week ending 2026-11-14 printed 456
    #     cases against 453 the week before, dead flat (diag2 Q3: week-on-week log change
    #     +0.0066, z = +0.03, 23 of the record's 24 changes are more extreme).
    GROWTH_WEIGHTS      = {10: 0.10, 14: 0.15, 21: 0.20, 28: 0.25, 42: 0.15, 56: 0.15},

    #     OPT-IN ROBUSTNESS VARIANT, priced in the backtest (PART J) and the window check but
    #     NOT shipped: refit each window with its single most influential day removed.  It
    #     mattered last round (64% of the fitted decline rested on one day); this round the
    #     jackknife (evidence K) is far tamer -- the W=14 fit moves by 0.0017/day and W>=21 by
    #     <=0.0004/day when the most influential day is dropped -- so the exposure is small.
    GROWTH_DROP_MAX_INFLUENCE = False,

    # --- shrinkage of the fitted trend toward the naive persistence baseline (r = 0) ----------
    #     [BT PART B] How much of the fitted decline to carry forward.  r_fit = -0.004638/day
    #     (weekly x0.9681); 0.65 keeps 35% of it, giving r0 = -0.001623/day (weekly x0.9887).
    #     Three independent reasons to keep shrinking hard at this anchor:
    #      (i) WEEKLY MOVES MEAN-REVERT.  The lag-1 autocorrelation of week-on-week log changes
    #          in the Saturday-grid weekly counts is NEGATIVE: -0.235 (cases) and -0.147
    #          (deaths), with regression slopes -0.230 / -0.143 (diag2 Q4).  A week's move is,
    #          if anything, partly undone the following week -- which is exactly what happened
    #          to last round's -10% week (it was followed by +0.7%).
    #      (ii) THE STEP TEST IS NOT SIGNIFICANT.  The last 12 days run at 64.92 cases/day
    #          against 68.85 over the 14 before, ratio 0.943, z = -1.22 under Poisson and only
    #          -0.77 once the measured over-dispersion (phi ~ 2.5, evidence E) is allowed for.
    #      (iii) NO PUBLISHED SOURCE CALLS A DECLINE.  UKHSA week 45 (published 2026-11-12) says
    #          "a high and sustained level of transmission continues to be observed in the DRC"
    #          and quotes a national 7-day average of 65-67 cases/day -- our W=7 reads 65.1.
    #     Held at 0.65 for a third round; the backtest sweep is in PART B.
    GROWTH_PERSISTENCE_WEIGHT = 0.65,
    DAMP                = 0.85,         # per week: the drawn rate decays toward 0, symmetrically,
                                        # so a drawn rebound damps exactly as a drawn decline does

    # --- reported deaths / reported cases ----------------------------------------------------
    #     The ratio has ticked back UP.  Trailing windows at this anchor (evidence C):
    #        W =  7     10     14     21     28     35     42     56     84
    #      rho  0.537  0.532  0.512  0.515  0.524  0.514  0.513  0.505  0.499
    #     and on the Saturday weekly grid, newest first: 0.537 0.486 0.521 0.550 0.472 0.511
    #     0.447 0.511 0.475 0.503 -- week-to-week scatter of +-0.04 around a slowly rising mean.
    #     Last 28 days 0.524 against 0.484 over the 28 before (diag2 Q2), and the 14-day blocks
    #     read 0.512 / 0.536 / 0.491 / 0.476 / 0.491 (diag2 Q6).  So the LEVEL has moved up by
    #     about 8% over the last month and the weighted straddle below picks that up (0.5204
    #     against 0.4993 last round).  But it is NOT a significant trend: the slope of log(rho)
    #     per week is -0.014 (t = -0.50) over 4 weeks, +0.008 (t = +0.52) over 6, +0.012
    #     (t = +1.10) over 8, +0.008 (t = +1.23) over 10 and +0.006 (t = +1.22) over 12.  No
    #     window reaches t = 1.3.  Hence: move the LEVEL, impose NO DRIFT (RHO_BETA = 0).
    #     This also corrects the only real miss of the 2026-11-10 round, whose +1 deaths came in
    #     7.3% ABOVE its median while its cases landed at 1.004x -- i.e. the miss was entirely
    #     in rho, which that round centred at 0.4993 against a realised 245/456 = 0.537.
    RHO_WEIGHTS         = {7: 0.25, 14: 0.25, 28: 0.30, 56: 0.20},
    RHO_ADJ             = 1.00,         # [BT PART E]
    RHO_BETA            = 0.000,        # no drift imposed in either direction (see above)
    RHO_SLOPE_SD        = 0.022,        # per-path ratio slope, t(5), both signs.  HELD.  The
                                        # 10-week slope estimate is +0.0084/wk with se 0.0069,
                                        # so 0.022 is ~3x that se and brackets both a continued
                                        # rise and a reversion.  At +4 it spans rho x0.86..x1.16
                                        # = 0.45..0.60, covering the full 14-day-block range in
                                        # the record (0.476 .. 0.559).
    RHO_EPS_SD          = 0.020,        # per-window ratio noise.  Measured DETRENDED log-sd of
                                        # the weekly ratio is 0.083 (4 wk) / 0.069 (6) / 0.062
                                        # (8) / 0.060 (9).  NegBin counting noise at the new
                                        # K_DAY_DEATHS = 80 on ~245 deaths/week already supplies
                                        # sqrt(1/245 + 1/560) = 0.078 of that, so almost nothing
                                        # independent is identified; trimmed 0.025 -> 0.020.
    RHO_CLIP            = (0.25, 0.75),
    DEATH_LAG_DAYS      = 1,            # still barely identified; kept as a convention
    DEATH_CASE_NOISE_SHARE = 0.85,      # how strongly deaths track the realised noisy case count

    # --- weekday profile ---------------------------------------------------------------------
    #     The +1 window (2026-11-15 Sun .. 2026-11-22 Sun) is 8 days and again contains TWO
    #     Sundays.  Measured relatives over 56 days (evidence D): cases spread sd 0.0747 against
    #     a per-cell sampling se of 0.0816; deaths spread sd 0.0301 against se 0.0861.  NO
    #     detectable weekday signal in either metric, for the fourth round running.  Taken at
    #     face value the profile would make the 8-day bridge x8.105/7 of a week instead of the
    #     naive x8/7 (+1.3%); shrunk to a quarter it is x8.026/7, i.e. +0.33%.
    WEEKDAY_SHRINK      = 0.25,

    # --- spread ------------------------------------------------------------------------------
    LEVEL_LOGSD         = 0.070,        # LOWERED from 0.075.  The five re-centred window
                                        # estimators span -3.2%..+3.1% about L0, much as last
                                        # round, BUT the raw-window disagreement that justified
                                        # the widening has shrunk from 7% to 5-6% and the
                                        # anchor day is no longer an outlier (diag2 Q7: the
                                        # 2026-11-14 row is 0.959 of its trailing mean against
                                        # 0.645 for 2026-11-07).  Backtest PART C2.
    GROWTH_SD           = 0.0160,       # [BT PART C / sweep PART W2] per-day sd of the drawn
    GROWTH_DF           = 5,            # growth rate, t(5).  TRIMMED from 0.0180.  The six
                                        # window fits of evidence E now have sd 0.0054/day (they
                                        # had 0.0100 last round and 0.0072 the round before) and
                                        # the jackknife spread has collapsed with them, so 0.0160
                                        # is still ~3.0x the window-fit sd.  The width grid
                                        # (sweep PART W2, 62 scored points) moves cases
                                        # cov50/cov90 from 0.66/0.94 at the 2026-11-10 setting to
                                        # 0.58/0.90 here against a nominal 0.50/0.90, with relWIS
                                        # improving 0.1435 -> 0.1419.  Narrowing further
                                        # (0.0150/0.095) pushes deaths cov50 to 0.48 and cases
                                        # cov90 to 0.89, i.e. past nominal, so this is the stop.
    RW_SD               = 0.0145,       # per-day random walk on log intensity: correlated drift
                                        # a single growth rate cannot represent
    REGIME_SHIFT_SD     = 0.050,        # one persistent step per path (reporting/ascertainment)
    WIN_SHOCK_SD        = 0.105,        # [BT PART C / sweep PART W2] per-window reporting shock,
                                        # SHARED between cases and deaths (they come out of the
                                        # same sitrep).  TRIMMED from 0.125 together with
                                        # GROWTH_SD: BOTH the backtest (cases cov50 0.66 at the
                                        # old setting) and the live record of 16 rounds (pooled
                                        # cov50 0.59 cases / 0.56 deaths, cov90 0.94/0.94 against
                                        # nominal 0.50/0.90, evidence P) say the published
                                        # intervals have been slightly too wide.
    K_DAY_CASES         = 35.0,         # [evidence F] measured 69.8 / 40.5 / 34.3 / 35.3 / 29.9
                                        # over the last 14 / 21 / 28 / 35 / 56 days; the 21-56
                                        # day readings average 35.0 (was 30 last round)
    K_DAY_DEATHS        = 80.0,         # [evidence F] measured 79.7 / 93.7 / 122.5 / 97.1 / 42.2
                                        # over the same windows; 80 sits just below the mean
                                        # (87) and well above the 56-day reading (was 62)

    # --- reporting artefacts -----------------------------------------------------------------
    MISS_PROB           = 0.05,         # P(the horizon Sunday itself carries no sitrep).
                                        # [evidence H] Sundays reported 25/26 over the record and
                                        # 12/12 in the last 12; 1 of the last 30 days (Mon
                                        # 2026-11-02) is unreported for both metrics -- and it
                                        # is STILL blank two weeks later (diag2 Q1), so a gap is
                                        # not always backfilled
    MISS_TWO_DAY_SHARE  = 0.25,
    DEATH_ONLY_MISS_PROB = 0.010,       # there are ZERO deaths-only blanks in the 185-day record
                                        # (evidence H); kept at a token rate rather than removed
    DUMP_HAZARD         = 0.0031,       # per day: ONE bulk reclassification in the usable record
                                        # (2026-07-22, +369 in a day against a 63.7/day trailing
                                        # mean), 115 dump-free days since, and the suspected-case
                                        # columns have been blank since 2026-08-04
    DUMP_MEDIAN         = 250.0,
    DUMP_LOGSD          = 0.55,
    DUMP_DEATH_SHARE    = 0.60,         # the 2026-07-22 step's own within-step ratio was 0.64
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
    """gap-aware mean reported units/day over the W days ending at `anchor`.
    Returns None when the series does not reach back W days (the window is then dropped
    from the weighted mean), so the procedure degrades gracefully at early backtest origins."""
    his = [d for d in series if d <= anchor]
    los = [d for d in series if d <= anchor - dt.timedelta(days=W)]
    if not his or not los:
        return None
    hi, lo = max(his), max(los)
    span = (hi - lo).days
    return (series[hi] - series[lo]) / span if span > 0 else None


def _qp_growth(series, anchor, W):
    """Interval-censored quasi-Poisson fit of log(daily rate) = a + r*t over the last W days.
    Returns r per day (None if too few intervals)."""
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
    """Refit the window with its single most influential day removed (leave-one-out, keeping
    the window's left edge, which is the base of the first interval).  Robustness variant."""
    ds = sorted(d for d in series if anchor - dt.timedelta(days=W) <= d <= anchor)
    best, bestd = r_full, None
    for d in ds[1:]:
        sub = {k: v for k, v in series.items() if k != d}
        r = _qp_growth(sub, anchor, W)   # window end held fixed, as in diag2 Q3
        if r is None:
            continue
        if abs(r - r_full) > abs(best - r_full) or bestd is None:
            best, bestd = r, d
    return best


def _weekday_rel(series, anchor, shrink, days=56):
    """Weekday relatives over `days`, shrunk toward 1 by (1-shrink)... i.e. rel' = 1+shrink*(rel-1)."""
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
    rel = {i: v / m for i, v in rel.items()}                 # normalise to mean 1
    return {i: 1.0 + shrink * (v - 1.0) for i, v in rel.items()}


def estimate(fr, P=PARAMS):
    """Deterministic central path: L0 (cases/day at the anchor), r0 (per-day), rho."""
    anchor, cases, deaths = fr["anchor_date"], fr["cases"], fr["deaths"]

    # growth: weighted mean of the quasi-Poisson fits, then shrunk toward persistence (r=0)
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

    # level: each trailing-window mean rate re-centred from its own midpoint to the anchor at r0
    num = den = 0.0
    lvl = {}
    for W, w in P["LEVEL_WEIGHTS"].items():
        raw = _window_rate(cases, anchor, W)
        if raw is None:
            continue
        rec = raw * math.exp(r0 * W / 2.0)
        lvl[W] = {"raw": raw, "recentred": rec, "weight": w}
        num += w * rec; den += w
    L0 = num / den if den > 0 else 1.0

    # deaths/cases ratio: weighted mean of same-window ratios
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
def simulate(fr, est, n_paths=200_000, seed=20261110, P=PARAMS):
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
    # which window each day belongs to
    widx = np.zeros(nd, dtype=int)
    for i, d in enumerate(days):
        widx[i] = next(k for k, h in enumerate(hs) if d <= h)
    tday = np.arange(1, nd + 1, dtype=float)                     # days after the anchor

    N = n_paths
    # 1 level, 2 growth (t5 rescaled to unit variance), 5 regime shift
    lvl = np.exp(rng.normal(0.0, P["LEVEL_LOGSD"], N))
    t5 = rng.standard_t(P["GROWTH_DF"], N) / math.sqrt(P["GROWTH_DF"] / (P["GROWTH_DF"] - 2.0))
    r = est["r0"] + P["GROWTH_SD"] * t5
    # numerical guard only: +-0.12/day is ~+-7 sd at GROWTH_SD = 0.016, so it never binds on the
    # shipped set (0 of 200 000 paths); it keeps heavy-tailed sweep variants from overflowing.
    r = np.clip(r, est["r0"] - 0.12, est["r0"] + 0.12)
    regime = np.exp(rng.normal(0.0, P["REGIME_SHIFT_SD"], N))

    # 3 damping: integral of r*DAMP^((t-1)/7) from 0 to t  -> cumulative log drift
    lam = math.log(P["DAMP"]) / 7.0
    # cumdamp = int_0^t DAMP^(s/7) ds ; the lam -> 0 limit (DAMP == 1, no damping) is just t
    cumdamp = tday.copy() if lam == 0.0 else (np.exp(lam * tday) - 1.0) / lam
    drift = np.outer(r, cumdamp)                                 # (N, nd)

    # 4 random walk on log intensity
    rw = np.cumsum(rng.normal(0.0, P["RW_SD"], (N, nd)), axis=1)

    # weekday relatives
    wd_c = np.array([est["weekday_cases"][d.weekday()] for d in days])
    wd_d = np.array([est["weekday_deaths"][d.weekday()] for d in days])

    inten = est["L0"] * (lvl * regime)[:, None] * np.exp(drift + rw) * wd_c[None, :]

    # 6 per-window shock, shared cases<->deaths
    wshock = np.exp(rng.normal(0.0, P["WIN_SHOCK_SD"], (N, 4)))[:, widx]
    mu_c = inten * wshock

    # ratio path: per-path slope (t5) + per-window noise, clipped
    s5 = rng.standard_t(5, N) / math.sqrt(5 / 3.0)
    slope = P["RHO_BETA"] + P["RHO_SLOPE_SD"] * s5               # per week
    wk = (tday - 1.0) / 7.0
    eps = rng.normal(0.0, P["RHO_EPS_SD"], (N, 4))[:, widx]
    rho_d = np.clip(est["rho"] * np.exp(np.outer(slope, wk) + eps),
                    P["RHO_CLIP"][0], P["RHO_CLIP"][1])

    # 8 missed horizon report: the day's counts move into the next window
    for k in range(3):                                           # +4 has no following window
        miss = rng.random(N) < P["MISS_PROB"]
        two = miss & (rng.random(N) < P["MISS_TWO_DAY_SHARE"])
        hidx = (hs[k] - anchor).days - 1
        for off in (0, 1):
            sel = two if off else miss
            j = hidx - off
            if j >= 0:
                mu_c[sel, j] = 0.0                               # counted in the next window
                # re-add to the first day of the next window
                mu_c[sel, hidx + 1] += inten[sel, j] * wshock[sel, hidx + 1]

    # 9 counting noise: NegBin per window (k scales with the number of days)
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

    # deaths: rho x lagged case intensity x the SAME window shock, tracking realised case noise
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

    # deaths-only missing report on a horizon date: that day's deaths slip to the next window
    for k in range(3):
        miss = rng.random(N) < P["DEATH_ONLY_MISS_PROB"]
        shift = out_d[:, k] / max((widx == k).sum(), 1)
        out_d[miss, k] -= shift[miss]
        out_d[miss, k + 1] += shift[miss]

    # 10 bulk reclassification hazard
    for k in range(4):
        n_days = int((widx == k).sum())
        hit = rng.random(N) < (1.0 - (1.0 - P["DUMP_HAZARD"]) ** n_days)
        size = np.exp(rng.normal(math.log(P["DUMP_MEDIAN"]), P["DUMP_LOGSD"], N))
        # the step lands in window k only
        out_c[hit, k] += size[hit]
        out_d[hit, k] += size[hit] * P["DUMP_DEATH_SHARE"]

    out_c = np.maximum(np.round(out_c), 0)
    out_d = np.maximum(np.round(out_d), 0)
    cum_c = fr["anchor_cases"] + np.cumsum(out_c, axis=1)
    cum_d = fr["anchor_deaths"] + np.cumsum(out_d, axis=1)
    return {"new_cases": out_c, "new_deaths": out_d,
            "cum_cases": cum_c, "cum_deaths": cum_d}


def quantiles(sim):
    """Marginal quantiles at the 19 published levels, enforcing the specification's identities."""
    res = {}
    for metric, newk, cumk, anch in (("cases", "new_cases", "cum_cases", None),
                                     ("deaths", "new_deaths", "cum_deaths", None)):
        for typ, key in (("new", newk), ("cumulative", cumk)):
            q = np.quantile(sim[key], QLEVELS, axis=0)           # (19, 4)
            res[(metric, typ)] = np.round(q).astype(np.int64)
    return res
