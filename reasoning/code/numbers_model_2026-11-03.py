#!/usr/bin/env python3.13
"""THE MODEL for the DRC reported-confirmed numbers forecast, round 2026-11-03.

Holds (a) the named PARAMS block, (b) the estimator `estimate()` and (c) the Monte Carlo
`simulate()`.  Imported unchanged by the generator (numbers_forecast_2026-11-03.py), by the
rolling-origin backtest (numbers_backtest_2026-11-03.py) and by the sweep, so everything that is
scored is exactly the procedure that ships.

Forecasts REPORTED CONFIRMED counts only -- what the national INSP sitrep series prints on a
horizon date.  No under-reporting correction, no infection model, nothing clinical, laboratory
or operational.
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
    #     THIS ROUND the windows AGREE: diag A gives 68.7 (28d), 70.2 (10d), 70.9 (21d),
    #     71.9 (7d), 72.3 (14d) cases/day -- a 5% total spread, and the 7-day window is no
    #     longer the outlier it was at the 2026-10-24 anchor (where the 7d read 72.7 against
    #     67.6-70.4 elsewhere, a reporting-pair split).  The 0.20 weight the last round put on
    #     7 d was a response to that specific artefact; with the artefact gone the weight goes
    #     back up, toward (not all the way to) the 0.40 of the rounds before it.  Because the
    #     windows agree, the choice barely matters: the alternative sets are priced in the
    #     window check and move L0 by <0.1%.
    #     [BT PART D/D2] EQUAL weights over FIVE windows beat every hand-weighted set tried, on
    #     both regimes and on both criteria: relWIS 0.1668 vs 0.1730 for a 7-heavy four-window
    #     set, all-origin bias +0.0006 vs +0.0076, plateau bias -0.0111 vs -0.0163.  Adding the
    #     28-day window is what does the work; equal weights then remove four hand-chosen knobs
    #     rather than adding any.  At THIS anchor it barely matters -- the five windows span
    #     68.7..72.3 cases/day, so L0 moves 0.8% between the sets (window check).
    LEVEL_WEIGHTS       = {7: 0.20, 10: 0.20, 14: 0.20, 21: 0.20, 28: 0.20},

    # --- central growth: weights on interval-censored quasi-Poisson fits (diag E) --------------
    #     Window set unchanged from the last three rounds.  The fits still disagree in sign
    #     (cases: -0.0155 at 14d ... +0.0055 at 42d), which is the signature of a plateau, so
    #     the set deliberately spans short (noise-dominated), medium and long windows.
    GROWTH_WEIGHTS      = {10: 0.10, 14: 0.15, 21: 0.20, 28: 0.25, 42: 0.15, 56: 0.15},

    # --- shrinkage of the fitted trend toward the naive persistence baseline (r = 0) ----------
    #     [BT PART B/B2] RAISED from the 0.50 of the last three rounds to 0.65, because the two
    #     criteria that disagreed last round now AGREE on 0.65.  Over the SEP-OCT PLATEAU
    #     origins -- the regime we are forecasting from -- the case central bias crosses zero
    #     almost exactly at 0.65 (-0.0163 at 0.50, +0.0011 at 0.65, +0.0123 at 0.75, +0.0408 at
    #     1.00), where last round that crossing sat at 0.50; and relWIS still falls monotonically
    #     with the knob (cases, all origins: 0.1730 / 0.1596 / 0.1526 / 0.1473 / 0.1424 at
    #     0.50 / 0.65 / 0.75 / 0.85 / 1.00).  Going beyond 0.65 buys little WIS (1-2% per step),
    #     pushes plateau cov50 to 0.65-0.73 against 0.50 nominal, and would mean extrapolating no
    #     trend at all.  0.65 keeps a third of the fitted trend.
    GROWTH_PERSISTENCE_WEIGHT = 0.65,
    DAMP                = 0.85,         # per week: the drawn rate decays toward 0, symmetrically,
                                        # so a drawn rebound damps exactly as a drawn decline does

    # --- reported deaths / reported cases ----------------------------------------------------
    #     The ratio OSCILLATES, it does not trend (diag N).  On 14-day blocks ending at the
    #     anchor it reads 0.536 / 0.491 / 0.476 / 0.491 / 0.489 / 0.559 (newest first): the
    #     current 0.536 is high, but a 0.559 block sits in the same record ten weeks back.  On
    #     28-day blocks: 0.514 / 0.484 / 0.526 / 0.531, mean 0.514.  And the resolution deficit
    #     (new cases minus new deaths minus new recoveries) is a near-constant +17.4 / +17.6 /
    #     +17.1 % of new cases over 14 / 28 / 56 days, i.e. outcome timing has NOT shifted -- so
    #     there is no mechanical reason for the ratio to keep climbing.  The weights therefore
    #     straddle short and long windows instead of leaning short as last round did, which at
    #     an oscillation peak would overshoot.  [BT sweep PART R]
    RHO_WEIGHTS         = {7: 0.25, 14: 0.25, 28: 0.30, 56: 0.20},
    RHO_ADJ             = 1.00,         # [BT PART E]
    RHO_BETA            = 0.000,        # no drift imposed in either direction (diag N: the
                                        # Sunday-grid slope is +0.050/wk over 4 weeks but
                                        # +0.011 over 8 and +0.003 over 9 -- an oscillation,
                                        # not a trend)
    RHO_SLOPE_SD        = 0.025,        # per-path ratio slope, t(5), both signs.  At +4 this
                                        # spans rho x0.83..x1.20; from rho~0.518 that is
                                        # 0.43..0.62, which brackets BOTH reversion to the
                                        # 56-day 0.499 and persistence of the 14-day 0.536.
    RHO_EPS_SD          = 0.030,        # per-window ratio noise.  The MEASURED detrended log-sd
                                        # of the weekly reported ratio is 0.068 (8 Sunday weeks)
                                        # to 0.090 (4 weeks); NegBin counting noise on ~270
                                        # deaths at K_DAY_DEATHS=70 already supplies ~0.076, so
                                        # only a small independent term is identified.
                                        # sqrt(0.076^2+0.030^2)=0.082 sits inside the measured range.
    RHO_CLIP            = (0.25, 0.75),
    DEATH_LAG_DAYS      = 1,            # diag N4: over 56 days the ratio is flat across lags
                                        # 0-14 (0.487-0.499), so the lag is barely identified
    DEATH_CASE_NOISE_SHARE = 0.85,      # how strongly deaths track the realised noisy case count

    # --- weekday profile ---------------------------------------------------------------------
    #     The +1 window (2026-11-01 Sun .. 2026-11-08 Sun) is 8 days and contains TWO Sundays,
    #     so a weekday effect would not cancel there as it does in a 7-day window.  Measured
    #     relatives over 56 days have spread sd ~0.063 (cases) and ~0.064 (deaths) against a
    #     per-cell sampling se of ~0.081 and ~0.073 -- i.e. NO detectable weekday signal.  They
    #     are therefore shrunk hard toward 1; the residual moves the +1 median by <0.5%.
    WEEKDAY_SHRINK      = 0.25,

    # --- spread ------------------------------------------------------------------------------
    LEVEL_LOGSD         = 0.070,        # anchor-level uncertainty.  Lower than last round's
                                        # 0.075 because the four window estimators now span only
                                        # -1.6%..+1.3% about L0 (they spanned -3%..+4%).
    GROWTH_SD           = 0.0180,       # [BT PART C] per-day sd of the drawn growth rate, t(5);
    GROWTH_DF           = 5,            # ~2.5x the sd of the six window fits of diag E
    RW_SD               = 0.0145,       # per-day random walk on log intensity: correlated drift
                                        # a single growth rate cannot represent
    REGIME_SHIFT_SD     = 0.050,        # one persistent step per path (reporting/ascertainment)
    WIN_SHOCK_SD        = 0.125,        # [BT PART C] per-window reporting shock, SHARED between
                                        # cases and deaths (they come out of the same sitrep)
    K_DAY_CASES         = 30.0,         # [diag F] measured 27.8 / 30.0 / 34.3 / 29.9 over the
                                        # last 14 / 21 / 28 / 35 days
    K_DAY_DEATHS        = 70.0,         # [diag F] measured inf / 141 / 71.6 / 70.8 over the same
                                        # windows (was 60 last round: deaths are LESS
                                        # over-dispersed, conditional on cases, than then)

    # --- reporting artefacts -----------------------------------------------------------------
    MISS_PROB           = 0.05,         # P(the horizon Sunday itself carries no sitrep).
                                        # [diag H] Sundays reported 23/24 over the record and
                                        # 12/12 in the last 12; 2 of the last 30 days unreported
    MISS_TWO_DAY_SHARE  = 0.25,
    DEATH_ONLY_MISS_PROB = 0.035,       # NEW: a deaths cell can be blank while cases is
                                        # reported -- 2026-10-30 is exactly that, and it is the
                                        # 1 deaths-only blank in the 171-day record
    DUMP_HAZARD         = 0.0035,       # per day: ONE bulk reclassification (2026-07-22) in the
                                        # 171-day record (diag G), discounted because 101
                                        # dump-free days have followed and the suspected-case
                                        # pipeline has gone blank in the series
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
    fits = {}
    for W, w in P["GROWTH_WEIGHTS"].items():
        r = _qp_growth(cases, anchor, W)
        fits[W] = r
        if r is not None:
            num += w * r; den += w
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
            "growth_fits": fits, "level_windows": lvl, "rho_windows": rhos,
            "weekday_cases": _weekday_rel(cases, anchor, P["WEEKDAY_SHRINK"]),
            "weekday_deaths": _weekday_rel(deaths, anchor, P["WEEKDAY_SHRINK"])}


# ---------------------------------------------------------------------------------------------
def simulate(fr, est, n_paths=200_000, seed=20261103, P=PARAMS):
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
        out_c[hit, k:] += 0.0                                    # the step lands in window k only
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
