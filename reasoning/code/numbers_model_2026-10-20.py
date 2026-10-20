#!/usr/bin/env python3.13
"""THE MODEL for the DRC reported-confirmed numbers forecast, round 2026-10-20.

Holds (a) the named PARAMS block, (b) the estimator `estimate()` and (c) the Monte Carlo
`simulate()`.  Imported unchanged by the generator (numbers_forecast_2026-10-20.py) and by the
rolling-origin backtest (numbers_backtest_2026-10-20.py), so the backtest scores exactly the
procedure that ships.

Forecasts REPORTED CONFIRMED counts only: what the national series prints on a horizon date.
No under-reporting correction, no infection model, nothing clinical, laboratory or operational.
"""
import csv, math, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
RECLASS_DATE = dt.date(2026, 7, 22)   # the single bulk reclassification in the record (diag J)

# ---------------------------------------------------------------------------------------------
# NAMED PARAMETERS.  Every judgment call in this forecast is one of these.  The "rests on" note
# says what each is estimated from; backtest-chosen values are marked [BT].
# ---------------------------------------------------------------------------------------------
PARAMS = dict(
    # --- central level: weights on trailing-window mean daily reported case rates -------------
    #     Leans recent because the published rolling-origin evaluation of THIS outbreak found the
    #     naive 7-day mean increment the best point predictor; does not go all the way there
    #     because 7/10/14/21-day rates now agree to within 4% (diag C: 69.4/70.0/67.8/68.4 per day).
    LEVEL_WEIGHTS       = {7: 0.40, 10: 0.25, 14: 0.20, 21: 0.15},

    # --- central growth: weights on interval-censored quasi-Poisson fits (diag F) --------------
    #     Spans short (noise-dominated), medium (trough-aligned) and long (step-down-dominated)
    #     windows deliberately, because they disagree in sign.
    GROWTH_WEIGHTS      = {10: 0.10, 14: 0.15, 21: 0.20, 28: 0.25, 42: 0.15, 56: 0.15},

    # --- shrinkage of the fitted trend toward the naive persistence baseline (r = 0) ----------
    #     [BT] sweep.py PART F + backtest PART A.  Three criteria disagree over the WHOLE
    #     record (mean-log-bias ~0.15, median-crossing ~0.35, WIS ~0.65-0.80); the deciding
    #     evidence is the period split: over the Sep-Oct PLATEAU origins -- the regime we are in
    #     -- the central-path bias is +0.031 at 0.20, +0.015 at 0.35, -0.002 at 0.50, -0.018 at
    #     0.65.  0.50 is also what the previous round shipped, so this round's change in the
    #     forecast comes from the data, not from a re-tuned knob.
    GROWTH_PERSISTENCE_WEIGHT = 0.50,
    DAMP                = 0.85,         # per week: the drawn rate decays toward 0, symmetrically

    # --- reported deaths / reported cases ----------------------------------------------------
    RHO_WEIGHTS         = {7: 0.20, 14: 0.30, 21: 0.30, 28: 0.20},
    #     [BT] backtest PART E: death central bias crosses zero at RHO_ADJ ~1.02, but +0.049
    #     of that is the CASE bias passed through (case +0.049 vs death +0.053 at this weight),
    #     so the ratio-specific correction is only +0.4% -- inside noise.  No haircut applied.
    RHO_ADJ             = 1.00,
    RHO_BETA            = -0.002,       # relative drift of the ratio per week
    RHO_SLOPE_SD        = 0.010,        # per-path slope uncertainty, both signs
    RHO_EPS_SD          = 0.025,        # per-window ratio noise
    RHO_CLIP            = (0.25, 0.75),
    DEATH_LAG_DAYS      = 1,
    DEATH_CASE_NOISE_SHARE = 0.85,      # how strongly deaths track the realised noisy case count

    # --- spread ------------------------------------------------------------------------------
    LEVEL_LOGSD         = 0.075,        # anchor-level uncertainty (window estimators + sampling)
    #     [BT] width.py: at (0.018, 0.125) full-record case cov50/cov90 = 0.52/0.91 with
    #     +1 cov90 = 0.88 -- nominal across every horizon.  Prior round's (0.022, 0.140) now
    #     gives 0.55/0.93, i.e. slightly over-wide, because the nine window fits have converged
    #     (they spanned 0.038/day last round, 0.018/day now).  0.018/day is ~3x the sd of the
    #     nine window estimates, which is the allowance for none of them being right.
    GROWTH_SD           = 0.0180,       # per-day sd of the drawn growth rate, Student-t(5)
    GROWTH_DF           = 5,
    RW_SD               = 0.0145,       # per-day random walk on log intensity
    REGIME_SHIFT_SD     = 0.050,        # one persistent step per path (reporting/ascertainment)
    WIN_SHOCK_SD        = 0.125,        # [BT] per-window reporting shock, shared cases<->deaths
                                        # 0.105 leaves +1 cov90 at 0.81; 0.125 lifts it to 0.88.
                                        # Sunday-week scatter about a flat level over the last
                                        # 5 weeks is ~0.09 log-sd; the rest is structural error.
    K_DAY_CASES         = 28.0,         # [diag H] measured 21.8 / 29.6 / 31.9 over the last
                                        # 28 / 21 / 14 days (it was ~45 last round: daily
                                        # scatter has roughly doubled)
    K_DAY_DEATHS        = 90.0,         # deaths are near-Poisson GIVEN the realised case count

    # --- reporting artefacts -----------------------------------------------------------------
    MISS_PROB           = 0.05,         # P(a horizon Sunday itself carries no sitrep).
                                        # [diag K] Sundays reported 22/23 over the record and
                                        # 13/13 in the last 90 days; 2 of the last 28 days
                                        # (2026-10-07, -10-08) carry no sitrep.
    MISS_TWO_DAY_SHARE  = 0.25,
    DUMP_HAZARD         = 0.0040,       # per day: ONE bulk reclassification (2026-07-22) in the
                                        # 158-day record, discounted because 88 dump-free days
                                        # have followed and the suspected-case pipeline is gone
    DUMP_MEDIAN         = 250.0,
    DUMP_LOGSD          = 0.55,
    DUMP_DEATH_SHARE    = 0.60,         # the 2026-07-22 step's own within-step ratio was 0.64
)

# ---------------------------------------------------------------------------------------------
def load_series(cutoff):
    """DRC rows with both confirmed metrics, on or before `cutoff`."""
    out = []
    with open(SERIES) as f:
        for r in csv.DictReader(f):
            if r["nom"] != "DRC":
                continue
            d = dt.date.fromisoformat(r["date"])
            if d > cutoff:
                continue
            c = r["national_cumulative_confirmed_cases"].strip()
            k = r["national_cumulative_confirmed_deaths"].strip()
            if c and k:
                out.append((d, int(c), int(k)))
    out.sort()
    return out


def _adjusted(obs):
    """Cumulative series with the 2026-07-22 bulk reclassification excess removed.
    Used for EVERY level / growth / ratio / dispersion estimate; never for the anchor."""
    ac = [float(o[1]) for o in obs]
    ad = [float(o[2]) for o in obs]
    for i in range(1, len(obs)):
        if obs[i - 1][0] < RECLASS_DATE <= obs[i][0]:
            nd = (obs[i][0] - obs[i - 1][0]).days
            prev_c = [(obs[j][1] - obs[j-1][1]) / (obs[j][0]-obs[j-1][0]).days for j in range(max(1, i-10), i)]
            prev_d = [(obs[j][2] - obs[j-1][2]) / (obs[j][0]-obs[j-1][0]).days for j in range(max(1, i-10), i)]
            exc_c = (obs[i][1] - obs[i-1][1]) - float(np.median(prev_c)) * nd
            exc_d = (obs[i][2] - obs[i-1][2]) - float(np.median(prev_d)) * nd
            for j in range(i, len(obs)):
                ac[j] -= max(exc_c, 0.0)
                ad[j] -= max(exc_d, 0.0)
            break
    return ac, ad


def _interp(obs, ac, ad, anchor_date):
    day0 = obs[0][0]
    xs = np.array([(o[0] - day0).days for o in obs], float)
    grid = np.arange(0, (anchor_date - day0).days + 1)
    return day0, np.interp(grid, xs, np.array(ac)), np.interp(grid, xs, np.array(ad))


def qp_fit(obs, anchor_date, window_days, metric_idx):
    """Interval-censored quasi-Poisson log-linear fit of reported increments, evaluated at the
    anchor.  Gap-aware (each interval carries its own exposure in days); the bulk-reclassification
    interval is dropped; partial intervals at the window edge are dropped."""
    lo = anchor_date - dt.timedelta(days=window_days)
    pts = []
    for i in range(1, len(obs)):
        d1, d2 = obs[i-1][0], obs[i][0]
        if d2 <= lo or d2 > anchor_date or d1 < lo:
            continue
        if d1 < RECLASS_DATE <= d2:
            continue
        y = float(obs[i][metric_idx] - obs[i-1][metric_idx])
        nd = (d2 - d1).days
        pts.append(((d1 - anchor_date).days + nd / 2.0, nd, y))
    if len(pts) < 4:
        return None
    t = np.array([p[0] for p in pts]); n = np.array([p[1] for p in pts]); y = np.array([p[2] for p in pts])
    X = np.column_stack([np.ones_like(t), t])
    beta = np.array([math.log(max(y.sum() / n.sum(), 1e-6)), 0.0])
    for _ in range(60):
        mu = np.exp(np.clip(X @ beta + np.log(n), -30, 30))
        z = (X @ beta) + (y - mu) / np.maximum(mu, 1e-9)
        W = np.diag(mu)
        new = np.linalg.solve(X.T @ W @ X + 1e-10 * np.eye(2), X.T @ W @ z)
        if np.max(np.abs(new - beta)) < 1e-11:
            beta = new; break
        beta = new
    return float(beta[1])


def estimate(obs, params=PARAMS):
    """Anchor, central daily case level L0, central growth rate r0, death ratio rho."""
    P = params
    anchor_date, anchor_c, anchor_d = obs[-1]
    ac, ad = _adjusted(obs)
    day0, ci, di = _interp(obs, ac, ad, anchor_date)

    def wtot(n, arr):
        i2 = (anchor_date - day0).days
        i1 = i2 - n
        return float(arr[i2] - arr[i1]) if i1 >= 0 else float('nan')

    # growth
    num = den = 0.0
    fits = {}
    for w, wt in P["GROWTH_WEIGHTS"].items():
        r = qp_fit(obs, anchor_date, w, 1)
        fits[w] = r
        if r is not None and np.isfinite(r):
            num += wt * r; den += wt
    r_fit = num / den if den > 0 else 0.0
    r0 = (1.0 - P["GROWTH_PERSISTENCE_WEIGHT"]) * r_fit

    # level: each trailing-window mean rate re-centred from its own midpoint to the anchor at r0
    num = den = 0.0
    lvl = {}
    for w, wt in P["LEVEL_WEIGHTS"].items():
        tot = wtot(w, ci)
        if not np.isfinite(tot) or tot <= 0:
            continue
        raw = tot / w
        rec = raw * math.exp(r0 * w / 2.0)
        lvl[w] = (raw, rec)
        num += wt * rec; den += wt
    L0 = num / den if den > 0 else float('nan')

    # death ratio
    num = den = 0.0
    rr = {}
    for w, wt in P["RHO_WEIGHTS"].items():
        tc, td = wtot(w, ci), wtot(w, di)
        if not np.isfinite(tc) or tc <= 0:
            continue
        rr[w] = td / tc
        num += wt * (td / tc); den += wt
    rho = (num / den) * P["RHO_ADJ"] if den > 0 else float('nan')

    return dict(anchor_date=anchor_date, anchor_cases=anchor_c, anchor_deaths=anchor_d,
                L0=L0, r_fit=r_fit, r0=r0, rho=rho, fits=fits, levels=lvl, ratios=rr)


def central_path(est, day_bounds, params=PARAMS):
    """Deterministic central `new` cases/deaths per window (no noise), for the trace table."""
    P = params
    T = day_bounds[-1][1]
    damp = P["DAMP"]
    E = np.zeros(T + 2)
    acc = 0.0
    for t in range(1, T + 1):
        acc += est["r0"] * damp ** ((t - 1) / 7.0)
        E[t] = acc
    E[0] = -est["r0"] * damp ** (-1.0 / 7.0)
    mu = est["L0"] * np.exp(E)
    out = []
    lag = P["DEATH_LAG_DAYS"]
    for (a, b) in day_bounds:
        c = mu[a:b + 1].sum()
        d = est["rho"] * mu[max(a - lag, 0):b - lag + 1].sum()
        out.append((c, d))
    return out


def simulate(est, day_bounds, n_paths, seed, params=PARAMS):
    """Joint Monte Carlo over the four reported increments.  Returns (new_cases, new_deaths),
    each an (n_paths, n_windows) integer array.  Cumulative is accumulated PER PATH by the
    caller, so quantiles are never added across horizons."""
    P = params
    rng = np.random.default_rng(seed)
    T = day_bounds[-1][1]
    nw = len(day_bounds)
    N = n_paths
    damp = P["DAMP"]

    # per-path persistent components
    level = rng.lognormal(0.0, P["LEVEL_LOGSD"], N)
    regime = rng.lognormal(0.0, P["REGIME_SHIFT_SD"], N)
    df = P["GROWTH_DF"]
    tdraw = rng.standard_t(df, N) / math.sqrt(df / (df - 2.0))      # unit variance
    r = est["r0"] + P["GROWTH_SD"] * tdraw

    # damped cumulative growth exponent, days 0..T
    wts = damp ** ((np.arange(1, T + 1) - 1) / 7.0)
    cum_w = np.concatenate([[0.0], np.cumsum(wts)])                 # index 0..T
    E = r[:, None] * cum_w[None, :]                                 # (N, T+1)
    Eprev = (-r * damp ** (-1.0 / 7.0))[:, None]                    # day 0 (for the death lag)

    # random walk on log intensity
    steps = rng.normal(0.0, P["RW_SD"], (N, T))
    rw = np.concatenate([np.zeros((N, 1)), np.cumsum(steps, axis=1)], axis=1)

    base = (est["L0"] * level * regime)[:, None]
    # mu[:,0] = day-0 intensity (needed only for the death lag); mu[:,t] = day t, t = 1..T
    mu = np.concatenate([base * np.exp(Eprev), base * np.exp(E[:, 1:] + rw[:, 1:])], axis=1)

    newc = np.zeros((N, nw)); newd = np.zeros((N, nw))
    lag = P["DEATH_LAG_DAYS"]

    # per-path ratio slope
    rho_slope = rng.normal(0.0, P["RHO_SLOPE_SD"], N)

    shocks = rng.lognormal(0.0, P["WIN_SHOCK_SD"], (N, nw))
    for j, (a, b) in enumerate(day_bounds):
        nd = b - a + 1
        base_c = mu[:, a:b + 1].sum(axis=1)
        base_d = mu[:, max(a - lag, 0):b - lag + 1].sum(axis=1)
        mean_c = np.maximum(base_c * shocks[:, j], 1e-6)
        kc = P["K_DAY_CASES"] * nd
        pc = kc / (kc + mean_c)
        C = rng.negative_binomial(kc, pc).astype(float)
        dev = C / mean_c
        wk = (b / 7.0)
        rho_w = est["rho"] * (1.0 + P["RHO_BETA"] * wk) * np.exp(rho_slope * wk
                 + rng.normal(0.0, P["RHO_EPS_SD"], N))
        rho_w = np.clip(rho_w, *P["RHO_CLIP"])
        mean_d = np.maximum(rho_w * base_d * shocks[:, j] * dev ** P["DEATH_CASE_NOISE_SHARE"], 1e-6)
        kd = P["K_DAY_DEATHS"] * nd
        pd_ = kd / (kd + mean_d)
        D = rng.negative_binomial(kd, pd_).astype(float)
        newc[:, j] = C; newd[:, j] = D

    # --- bulk reclassification hazard: at most one event in the window, placed uniformly -------
    hz = 1.0 - (1.0 - P["DUMP_HAZARD"]) ** T
    hit = rng.random(N) < hz
    if hit.any():
        nh = int(hit.sum())
        day = rng.integers(1, T + 1, nh)
        size = rng.lognormal(math.log(P["DUMP_MEDIAN"]), P["DUMP_LOGSD"], nh)
        widx = np.searchsorted(np.array([b for (_, b) in day_bounds]), day, side="left")
        idx = np.where(hit)[0]
        newc[idx, widx] += np.round(size)
        newd[idx, widx] += np.round(size * P["DUMP_DEATH_SHARE"])

    # --- missed horizon report: the last 1-2 days of a window slip into the next window --------
    for j in range(nw):
        miss = rng.random(N) < P["MISS_PROB"]
        if not miss.any():
            continue
        ndays = np.where(rng.random(N) < P["MISS_TWO_DAY_SHARE"], 2.0, 1.0)
        a, b = day_bounds[j]
        span = b - a + 1
        frac = np.minimum(ndays / span, 0.9)
        mc = np.where(miss, np.round(newc[:, j] * frac), 0.0)
        md = np.where(miss, np.round(newd[:, j] * frac), 0.0)
        newc[:, j] -= mc; newd[:, j] -= md
        if j + 1 < nw:
            newc[:, j + 1] += mc; newd[:, j + 1] += md

    return np.maximum(newc, 0.0).astype(np.int64), np.maximum(newd, 0.0).astype(np.int64)


def horizons_for(forecast_date):
    hs, d = [], forecast_date + dt.timedelta(days=1)
    while len(hs) < 4:
        if d.weekday() == 6:
            hs.append(d); d += dt.timedelta(days=7)
        else:
            d += dt.timedelta(days=1)
    return hs


def day_bounds_for(anchor_date, horizons):
    """Day offsets (inclusive) from the anchor that each `new` window covers."""
    out, prev = [], 0
    for h in horizons:
        b = (h - anchor_date).days
        out.append((prev + 1, b))
        prev = b
    return out
