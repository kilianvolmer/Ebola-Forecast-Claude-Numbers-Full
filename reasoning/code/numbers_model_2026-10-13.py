#!/usr/bin/env python3
"""Shared estimator + simulator for the DRC confirmed case/death numbers forecast.

Round 2026-10-13.  Imported identically by
  numbers_forecast_2026-10-13.py   (the shipped forecast)
  numbers_backtest_2026-10-13.py   (rolling-origin calibration)
so that the backtest scores exactly the procedure that is shipped.

Nothing here reads anything but data/processed/DRC_numerical_data_daily.csv.
Every judgment call is a named entry in PARAMS with the evidence it rests on beside it.
"""
from __future__ import annotations
import csv, datetime, math, os
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")

# The single bulk reclassification in the record (diag I): 2026-07-22 posted +369 cases
# and +236 deaths against a trailing median of 62/day.  It stays in the cumulative anchor
# (the anchor is the *reported* figure) but is excluded from every level / growth / ratio
# estimate, in the shipped run and in every backtest origin alike.
DUMP_END = datetime.date(2026, 7, 22)

# ----------------------------------------------------------------------------------
# PARAMETERS.  Values marked [BT] were chosen by numbers_backtest_2026-10-13.py.
# ----------------------------------------------------------------------------------
PARAMS = dict(

    # --- central growth -----------------------------------------------------------
    # Interval-censored quasi-Poisson log-linear fits are run over each of these
    # trailing windows and averaged with these weights.  The spread of windows IS the
    # robustness device: a single window's sign depends on whether it happens to start
    # on the 2026-09-21..25 trough or the 2026-10-01..06 rebound.  Short windows get
    # little weight precisely because they are trough/peak-aligned; the 42/56-day
    # windows anchor the medium-run slope.
    GROWTH_WINDOW_WEIGHTS={10: 0.10, 14: 0.15, 21: 0.20, 28: 0.25, 42: 0.15, 56: 0.15},

    # Shrinkage of the fitted blend toward the naive persistence baseline (r = 0).
    # 0 = pure fitted trend, 1 = pure persistence.  [BT]
    GROWTH_PERSISTENCE_WEIGHT=0.50,

    # Weekly damping applied to the (drawn) growth rate, symmetric so a drawn rebound
    # damps too.  Deceleration is applied to the RATE, never imposed on the LEVEL --
    # the published rolling-origin evaluation of this outbreak found the saturating
    # Gompertz curve the worst-calibrated candidate at every horizon.
    DAMP=0.85,

    # --- central level ------------------------------------------------------------
    # Trailing-window mean daily rates, each re-centred from its own midpoint to the
    # anchor at r0, then averaged with these weights.  Leans on the 7-day mean because
    # the published evaluation found the naive 7-day-mean increment the best point
    # predictor for this outbreak, but does not go all the way to it.
    LEVEL_WINDOW_WEIGHTS={7: 0.40, 10: 0.25, 14: 0.20, 21: 0.15},

    # --- death:case ratio ---------------------------------------------------------
    RATIO_WINDOW_WEIGHTS={7: 0.20, 14: 0.30, 21: 0.30, 28: 0.20},
    RHO_ADJ=0.995,            # [BT] lag correction on a trailing-window ratio estimator
    RHO_BETA=-0.002,          # relative drift of rho per week (fat-tailed, spans both signs)
    RHO_SLOPE_SD=0.010,       # sd of that weekly relative drift
    RHO_EPS_SD=0.025,         # per-window ratio noise
    RHO_MIN=0.25, RHO_MAX=0.75,
    DEATH_LAG_DAYS=1,         # deaths follow the case intensity by ~1 reporting day
    DEATH_CASE_NOISE_SHARE=0.85,   # how strongly deaths track the REALISED noisy case count

    # --- stochastic structure -----------------------------------------------------
    LEVEL_LOGSD=0.075,        # [BT] anchor-level uncertainty (PART G: 0.075->0.150 adds <2pp)
    GROWTH_SD=0.0220,         # [BT] sd of the per-path growth rate, Student-t(5) tails
    GROWTH_DF=5.0,
    RW_SD=0.0145,             # [BT] random walk on log intensity, per day
    REGIME_SHIFT_SD=0.050,    # one persistent step per path, shared by all windows/metrics
    WIN_SHOCK_SD=0.140,       # [BT] per-window reporting shock, shared by cases & deaths
    K_DAY_CASES=45.0,         # daily NB dispersion for cases (diag G: k 46 at 21 d, 51 at 28 d)
    K_DAY_DEATHS=120.0,       # deaths are near-Poisson GIVEN the realised case count

    # --- reporting artefacts ------------------------------------------------------
    # Probability that a given horizon DATE carries no sitrep, so the "reported
    # cumulative on horizon_date" is the previous day's figure and the missed days are
    # picked up by the next window.  Estimated from the Sunday reporting record.
    MISS_PROB=0.07,
    MISS_2DAY_SHARE=0.25,     # share of misses that run two days rather than one

    # Bulk reclassification hazard: one event in the 149-day record, discounted because
    # 80 dump-free days have followed.  Median size and the within-step death share are
    # taken from the 2026-07-22 step itself (236/369 = 0.640).
    DUMP_HAZARD_PER_DAY=0.0045,
    DUMP_MEDIAN_CASES=250.0,
    DUMP_LOGSD=0.55,
    DUMP_DEATH_SHARE=0.60,

    # --- simulation ---------------------------------------------------------------
    N_PATHS=200_000,
    SEED=20261013,
)

QCOLS = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
         "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QPCT  = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]


# ----------------------------------------------------------------------------------
# data
# ----------------------------------------------------------------------------------
def load_series(cutoff: datetime.date):
    """Observed (date, cum_cases, cum_deaths) rows with both metrics, date <= cutoff."""
    out = []
    with open(SERIES) as f:
        for r in csv.DictReader(f):
            if r["nom"] != "DRC":
                continue
            d = datetime.date.fromisoformat(r["date"])
            if d > cutoff:
                continue
            c = r["national_cumulative_confirmed_cases"].strip()
            k = r["national_cumulative_confirmed_deaths"].strip()
            if c and k:
                out.append((d, int(c), int(k)))
    out.sort()
    return out


def frame(obs, forecast_date: datetime.date):
    anchor_date, ac, ad = obs[-1]
    h, d = [], forecast_date + datetime.timedelta(days=1)
    while len(h) < 4:
        if d.weekday() == 6:
            h.append(d)
        d += datetime.timedelta(days=1)
    return anchor_date, ac, ad, h


def daily_cum(obs):
    """Linear interpolation of the cumulative series onto every day (gap filling only)."""
    cum = {}
    for i in range(len(obs) - 1):
        a, b = obs[i], obs[i + 1]
        n = (b[0] - a[0]).days
        for j in range(n):
            cum[a[0] + datetime.timedelta(days=j)] = (a[1] + (b[1] - a[1]) * j / n,
                                                      a[2] + (b[2] - a[2]) * j / n)
    cum[obs[-1][0]] = (float(obs[-1][1]), float(obs[-1][2]))
    return cum


def intervals(obs):
    return [(obs[i-1][0], obs[i][0], (obs[i][0]-obs[i-1][0]).days,
             obs[i][1]-obs[i-1][1], obs[i][2]-obs[i-1][2]) for i in range(1, len(obs))]


# ----------------------------------------------------------------------------------
# estimators
# ----------------------------------------------------------------------------------
def qp_growth(ivs, anchor_date, metric_idx):
    """Interval-censored quasi-Poisson log-linear growth rate r (per day).

    E[count over (a,b]] = n_days * exp(alpha + r * t_mid), t_mid relative to the anchor.
    IRLS; returns (r, se) or None.
    """
    if len(ivs) < 3:
        return None
    t = np.array([((s - anchor_date).days + (e - anchor_date).days) / 2.0 for s, e, n, _, _ in ivs])
    nd = np.array([float(n) for _, _, n, _, _ in ivs])
    y = np.array([float(iv[3] if metric_idx == 0 else iv[4]) for iv in ivs])
    if y.sum() <= 0:
        return None
    beta = np.array([math.log(max(y.sum() / nd.sum(), 1e-6)), 0.0])
    X = np.column_stack([np.ones_like(t), t])
    for _ in range(100):
        mu = np.exp(np.clip(beta[0] + beta[1] * t + np.log(nd), -20, 20))
        z = (beta[0] + beta[1] * t) + (y - mu) / np.maximum(mu, 1e-9)
        W = np.diag(mu)
        try:
            new = np.linalg.solve(X.T @ W @ X, X.T @ W @ z)
        except np.linalg.LinAlgError:
            return None
        if np.max(np.abs(new - beta)) < 1e-11:
            beta = new
            break
        beta = new
    mu = np.exp(beta[0] + beta[1] * t + np.log(nd))
    phi = (((y - mu) ** 2) / np.maximum(mu, 1e-9)).sum() / max(len(y) - 2, 1)
    try:
        cov = phi * np.linalg.inv(X.T @ np.diag(mu) @ X)
        se = math.sqrt(max(cov[1, 1], 0.0))
    except np.linalg.LinAlgError:
        se = float('nan')
    return beta[1], se


def estimate(obs, anchor_date, P):
    """Return the central inputs (L0, r0, rho) plus everything needed to trace them."""
    cum = daily_cum(obs)
    ivs = intervals(obs)
    ac, ad = cum[anchor_date]

    def win(W):
        s = anchor_date - datetime.timedelta(days=W)
        if s not in cum:
            return None
        return (ac - cum[s][0], ad - cum[s][1])

    # --- growth -------------------------------------------------------------------
    fits, wsum, racc = {}, 0.0, 0.0
    for W, w in sorted(P["GROWTH_WINDOW_WEIGHTS"].items()):
        lo = anchor_date - datetime.timedelta(days=W)
        sub = [iv for iv in ivs if iv[1] > lo and iv[1] != DUMP_END]
        f = qp_growth(sub, anchor_date, 0)
        if f is None:
            continue
        fits[W] = f
        racc += w * f[0]
        wsum += w
    r_fit = racc / wsum if wsum > 0 else 0.0
    r0 = (1.0 - P["GROWTH_PERSISTENCE_WEIGHT"]) * r_fit

    # --- level (re-centred trailing means) ----------------------------------------
    lacc, lw, levels = 0.0, 0.0, {}
    for W, w in sorted(P["LEVEL_WINDOW_WEIGHTS"].items()):
        v = win(W)
        if v is None:
            continue
        raw = v[0] / W
        rec = raw * math.exp(r0 * (W / 2.0))   # midpoint -> anchor
        levels[W] = (raw, rec)
        lacc += w * rec
        lw += w
    L0 = lacc / lw if lw > 0 else 0.0

    # --- death : case ratio -------------------------------------------------------
    racc2, rw, ratios = 0.0, 0.0, {}
    for W, w in sorted(P["RATIO_WINDOW_WEIGHTS"].items()):
        v = win(W)
        if v is None or v[0] <= 0:
            continue
        ratios[W] = v[1] / v[0]
        racc2 += w * ratios[W]
        rw += w
    rho_raw = racc2 / rw if rw > 0 else 0.48
    rho = rho_raw * P["RHO_ADJ"]

    return dict(L0=L0, r0=r0, r_fit=r_fit, rho=rho, rho_raw=rho_raw,
                fits=fits, levels=levels, ratios=ratios,
                anchor_cases=int(round(ac)), anchor_deaths=int(round(ad)))


# ----------------------------------------------------------------------------------
# simulator
# ----------------------------------------------------------------------------------
def simulate(est, anchor_date, horizons, P, n_paths=None, seed=None):
    """Joint predictive distribution over the four reported increments.

    Returns dict with arrays (n_paths, 4): new_c, new_d, cum_c, cum_d.
    """
    rng = np.random.default_rng(P["SEED"] if seed is None else seed)
    N = P["N_PATHS"] if n_paths is None else n_paths
    L0, r0, rho0 = est["L0"], est["r0"], est["rho"]
    A_C, A_D = est["anchor_cases"], est["anchor_deaths"]

    T = (horizons[-1] - anchor_date).days          # total days simulated
    bounds = [(horizons[i] - anchor_date).days for i in range(4)]   # cumulative day index

    # --- per-path global draws ----------------------------------------------------
    level = np.exp(rng.normal(0.0, P["LEVEL_LOGSD"], N))
    tdraw = rng.standard_t(P["GROWTH_DF"], N) / math.sqrt(P["GROWTH_DF"] / (P["GROWTH_DF"] - 2.0))
    r = r0 + P["GROWTH_SD"] * tdraw
    regime = np.exp(rng.normal(0.0, P["REGIME_SHIFT_SD"], N))
    rho_slope = rho0 * (P["RHO_BETA"] + P["RHO_SLOPE_SD"] *
                        rng.standard_t(5, N) / math.sqrt(5 / 3.0))

    # --- daily log-intensity path -------------------------------------------------
    k = np.arange(1, T + 1)                         # day 1 .. T after the anchor
    damp = P["DAMP"] ** ((k - 1) / 7.0)             # (T,)
    drift = np.cumsum(damp)[None, :] * r[:, None]   # (N,T) integral of r_eff
    rw = np.cumsum(rng.normal(0.0, P["RW_SD"], (N, T)), axis=1)
    log_mu = np.log(L0) + np.log(level)[:, None] + drift + rw
    mu_day = np.exp(np.clip(log_mu, -20, 20))       # (N,T) expected cases/day

    # deaths follow the case intensity lagged by DEATH_LAG_DAYS
    lag = int(P["DEATH_LAG_DAYS"])
    mu_day_d = np.concatenate([np.full((N, lag), L0), mu_day[:, :T - lag]], axis=1) if lag else mu_day

    # --- missed-report mechanism --------------------------------------------------
    # With prob MISS_PROB a horizon DATE carries no sitrep; the reported cumulative on
    # that date is then the figure from 1 day (or, MISS_2DAY_SHARE of the time, 2 days)
    # earlier, and the missed days are picked up by the NEXT window.
    miss = rng.random((N, 4)) < P["MISS_PROB"]
    miss_len = np.where(rng.random((N, 4)) < P["MISS_2DAY_SHARE"], 2, 1) * miss
    eff_end = np.array(bounds)[None, :] - miss_len          # (N,4) effective window end index
    eff_end[:, 3] = np.maximum(eff_end[:, 3], bounds[2] + 1)
    for j in (1, 2):
        eff_end[:, j] = np.maximum(eff_end[:, j], eff_end[:, j - 1] + 1)
    eff_end = np.clip(eff_end, 1, T)
    eff_start = np.concatenate([np.zeros((N, 1), int), eff_end[:, :3]], axis=1)

    # --- window means by cumulative sums ------------------------------------------
    cs_c = np.concatenate([np.zeros((N, 1)), np.cumsum(mu_day, axis=1)], axis=1)
    cs_d = np.concatenate([np.zeros((N, 1)), np.cumsum(mu_day_d, axis=1)], axis=1)
    idx = np.arange(N)[:, None]
    mean_c = cs_c[idx, eff_end] - cs_c[idx, eff_start]
    mean_d_base = cs_d[idx, eff_end] - cs_d[idx, eff_start]
    ndays = (eff_end - eff_start).astype(float)

    # --- window reporting shock (shared by cases and deaths), regime ---------------
    wshock = np.exp(rng.normal(0.0, P["WIN_SHOCK_SD"], (N, 4)))
    mean_c = mean_c * wshock * regime[:, None]
    mean_d_base = mean_d_base * wshock * regime[:, None]

    # --- counting noise: NegBin with k = K_DAY * n_days ---------------------------
    kc = P["K_DAY_CASES"] * np.maximum(ndays, 1.0)
    new_c = _nbinom(rng, np.maximum(mean_c, 1e-6), kc)

    # --- deaths: track the realised case deviation --------------------------------
    dev = np.maximum(new_c, 0.5) / np.maximum(mean_c, 1e-6)
    wk = (eff_end / 7.0)
    rho_path = np.clip(rho0 + rho_slope[:, None] * wk +
                       rng.normal(0.0, P["RHO_EPS_SD"], (N, 4)),
                       P["RHO_MIN"], P["RHO_MAX"])
    mean_d = rho_path * mean_d_base * dev ** P["DEATH_CASE_NOISE_SHARE"]
    kd = P["K_DAY_DEATHS"] * np.maximum(ndays, 1.0)
    new_d = _nbinom(rng, np.maximum(mean_d, 1e-6), kd)

    # --- bulk reclassification hazard ---------------------------------------------
    pday = P["DUMP_HAZARD_PER_DAY"]
    pwin = 1.0 - (1.0 - pday) ** ndays
    hit = rng.random((N, 4)) < pwin
    size = np.exp(np.log(P["DUMP_MEDIAN_CASES"]) + rng.normal(0.0, P["DUMP_LOGSD"], (N, 4)))
    extra_c = np.where(hit, np.round(size), 0.0)
    extra_d = np.where(hit, np.round(size * P["DUMP_DEATH_SHARE"]), 0.0)
    new_c = new_c + extra_c
    new_d = new_d + extra_d

    new_c = np.maximum(new_c, 0.0)
    new_d = np.maximum(new_d, 0.0)
    cum_c = A_C + np.cumsum(new_c, axis=1)
    cum_d = A_D + np.cumsum(new_d, axis=1)
    return dict(new_c=new_c, new_d=new_d, cum_c=cum_c, cum_d=cum_d)


def _nbinom(rng, mean, k):
    """NegBin(mean, dispersion k) via gamma-Poisson mixture; var = mean + mean^2/k."""
    shape = k
    scale = mean / k
    lam = rng.gamma(shape, scale)
    return rng.poisson(lam).astype(float)
