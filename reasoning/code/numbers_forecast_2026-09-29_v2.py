#!/usr/bin/env python3
"""
DRC 2026 Bundibugyo-ebolavirus outbreak -- REPORTED CONFIRMED case & death forecast.

Round: forecast_date 2026-09-29, information cutoff 2026-09-29T01:00Z.

Writes: forecasts/numbers/2026-09-29_full.csv   (16 rows, DRC only)

--------------------------------------------------------------------------
WHAT THIS MODELS
--------------------------------------------------------------------------
Reported *confirmed* counts only, as they appear in the national series
    data/processed/DRC_numerical_data_daily.csv
        national_cumulative_confirmed_cases
        national_cumulative_confirmed_deaths
This is a forecast of the REPORTING PROCESS output, not of true infections.
No under-ascertainment correction is applied anywhere.

Method: Monte-Carlo over daily reported increments.

  cases:   new_c(t) ~ NegBin( mu_c(t), k_c )
           log mu_c(t) evolves as a damped random walk in the weekly log
           growth rate g:  each week  g <- g + phi*(g_inf - g) + eps_w
           anchored at a level L0 fitted from the recent series.

  deaths:  new_d(t) ~ NegBin( rho_p(t) * mu_c(t - lag), k_d )
           i.e. deaths are driven by the *smooth* lagged case intensity times
           a per-path reported death:case ratio rho.  Driving deaths off the
           smooth intensity (not the realised noisy case draw) avoids
           double-counting observation noise while still making the two
           metrics share the epidemic trend g -- which is what induces the
           dependence between horizons and between metrics.

  reporting artefacts: a low-probability backlog-dump component, calibrated
           on the single clear dump in the observed series (2026-07-22).

Every number in the CSV is a quantile of the simulated joint distribution.
Cumulative is accumulated ON EACH PATH, then quantiled, so cumulative
quantiles are internally coherent and non-decreasing.

--------------------------------------------------------------------------
JUDGMENT CALLS -- each is a named parameter below, documented at its
definition, and discussed in reasoning/2026-09-29_numbers-forecast-full.md
--------------------------------------------------------------------------
"""

import csv
import datetime as dt
import json
import math
import os

import numpy as np

# ----------------------------------------------------------------------
# Paths / frame
# ----------------------------------------------------------------------
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
OUT_CSV = os.path.join(REPO, "forecasts", "numbers", "2026-09-29_full.csv")
PARAM_JSON = os.path.join(REPO, "reasoning", "code", "numbers_params_2026-09-29.json")
FCST_JSON = os.path.join(REPO, "reasoning", "code", "numbers_simrows_2026-09-29.json")

FORECAST_DATE = dt.date(2026, 9, 29)
CUTOFF_DATE = dt.date(2026, 9, 29)  # 2026-09-29T01:00Z
COUNTRY = "DRC"

N_PATHS = 200_000
SEED = 20260929

# ----------------------------------------------------------------------
# NAMED JUDGMENT PARAMETERS
# ----------------------------------------------------------------------

# -- Level at the anchor -------------------------------------------------
# L0 (reported cases/day at anchor_date) is FITTED, not typed: a log-linear
# regression of per-day reported increments is run on each window below and
# evaluated at the anchor; the windows are averaged.  Two windows are used
# because a single short window is noisy and a single long window is
# contaminated by the faster-growing early-September period.
LEVEL_FIT_WINDOWS_DAYS = (14, 21, 28)
LEVEL_FIT_WEIGHTS = (0.40, 0.40, 0.20)
# Sampling/temporal uncertainty in that anchor level (log scale).  The 14d
# and 21d fits agreed to ~1% and the raw trailing-7d rate sits ~3% above
# them, so the level itself is well pinned down; 6% is a modest allowance.
LEVEL_LOG_SD = 0.06

# -- Trend ---------------------------------------------------------------
# Central weekly growth factor for reported cases, also FITTED from the same
# log-linear regressions (weighted blend of the window slopes).  The shorter
# windows show a steeper decline than the longer ones; the weights below
# lean on the recent signal while not discarding the 28d view.
GROWTH_FIT_WINDOWS_DAYS = (14, 21, 28)
GROWTH_FIT_WEIGHTS = (0.35, 0.35, 0.30)
# Per-path uncertainty in the initial weekly log growth rate.  0.110 puts a
# 90% interval on the weekly factor of roughly x0.83..x1.20 around the
# fitted central value.  RAISED FROM 0.085 after the backtest sweep: the
# central 50% band was badly under-covering (full-period cov50 33%), and
# growth-rate uncertainty is where that missing bulk variance belongs.
GROWTH_LOG_SD_INIT = 0.110
# Damped-random-walk parameters on the weekly log growth rate.
#   g_inf: the long-run weekly factor the decay reverts toward.  Set >
#   central (i.e. a FLATTER decline) because late-phase EVD outbreaks
#   characteristically develop a slow tail of residual chains rather than
#   decaying geometrically to zero; this is the main structural judgment.
GROWTH_LONGRUN_WEEKLY = 0.95
GROWTH_REVERSION_PER_WEEK = 0.25
# Weekly innovation on g (trajectory genuinely changes week to week).
GROWTH_INNOV_SD_WEEKLY = 0.055
# Fat tails: with this probability a given week's innovation is drawn with
# the sd multiplied, representing flare-ups / newly seeded chains or an
# abrupt control gain.  Keeps the 90% band honest at +3/+4.  Trimmed 3.0 ->
# 2.5 in the sweep: variance was moved out of the extreme tail and into the
# bulk, where the backtest said it was missing.
GROWTH_INNOV_FAT_PROB = 0.10
GROWTH_INNOV_FAT_MULT = 2.5

# -- Observation noise ---------------------------------------------------
# Negative-binomial dispersion of DAILY reported increments about the local
# level.  Taken from the dispersion diagnostic over the trailing 42 days
# (numbers_diag_2026-09-29.py): implied daily k ~38.6 cases, ~21.6 deaths.
# Rounded down slightly (more noise) for safety.
NB_K_CASES_DAILY = 35.0
NB_K_DEATHS_DAILY = 20.0

# -- Deaths --------------------------------------------------------------
# Reported death:case ratio.  Central value is COMPUTED from the trailing
# window below (lag-matched), not typed.  21d rather than 28d: the weekly
# reported death:case ratio has drifted down (0.573, 0.536, 0.523, 0.471,
# 0.497, 0.467 over the last six weeks), so a 28d window is partly stale and
# the backtest showed death medians running ~7-8% high in the recent regime.
RATIO_TRAILING_WINDOW_DAYS = 21
DEATH_LAG_DAYS = 2  # near-contemporaneous: both flow through the same sitrep
# Per-path uncertainty in rho, plus a slow weekly drift.  The weekly
# lag-0 ratio has run 0.467..0.497 over the last three weeks and 0.52..0.57
# earlier in the outbreak, so a 0.04 sd spans the recent range and a small
# random walk lets it continue drifting either way.  No deterministic drift
# is imposed: the direction is genuinely ambiguous (better/earlier case
# finding lowers it, contracting mild-case ascertainment raises it).
RATIO_LOG_SD = 0.085
RATIO_DRIFT_SD_WEEKLY = 0.035
RATIO_DETERMINISTIC_DRIFT_WEEKLY = 0.0
# Hard plausibility clamp on rho.
RATIO_MIN, RATIO_MAX = 0.25, 0.75

# -- Week-to-week reporting-completeness noise ---------------------------
# CALIBRATED ON THE BACKTEST (numbers_backtest_2026-09-29.py).
# Independent daily NB noise alone made the predictive intervals far too
# narrow: replaying this machinery over 12 historical rounds gave 26%/71%
# empirical coverage of the nominal 50%/90% bands, with a U-shaped PIT.
# The missing variance is NOT daily and NOT trend: it is a whole-interval
# multiplier -- reporting effort, sitrep batching, verification backlogs and
# data reconciliation move every day of a reporting week together.  Modelled
# as a log-normal factor drawn independently for each horizon interval
# (independent, because reporting wobble mostly RE-ALLOCATES counts between
# weeks rather than creating them, so it should partly average out in the
# cumulative -- which is the conservative choice there).
# The factor is COMMON to cases and deaths within an interval (same sitrep),
# which preserves their observed co-movement, plus a smaller independent
# death-specific component.
# 0.17 chosen by the sweep in numbers_backtest_2026-09-29.py (it lifted
# full-period cov50 from 33% to ~45% while leaving cov90 at ~83%).
REPORT_INTERVAL_LOG_SD_COMMON = 0.17
REPORT_INTERVAL_LOG_SD_DEATHS_EXTRA = 0.06

# -- Reporting artefacts -------------------------------------------------
# One unambiguous backlog dump in ~19 weeks of series (2026-07-22, +369 on a
# trailing base of 55.5/day = 6.6 days' worth) => ~0.05/week.
BACKLOG_PROB_PER_WEEK = 0.055
BACKLOG_SIZE_DAYS_MIN = 1.5
BACKLOG_SIZE_DAYS_MAX = 6.5
# A dump carries its deaths along with it (same sitrep reconciliation).
BACKLOG_DEATHS_FOLLOW = True

# -- Quantiles -----------------------------------------------------------
CENTRAL_LEVELS = [10, 20, 30, 40, 50, 60, 70, 80, 90]
HEADER = (
    "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
    "horizon_date,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
    "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90"
)


# ----------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------
def load_series():
    cases, deaths = [], []
    with open(SERIES_CSV, newline="") as fh:
        for r in csv.DictReader(fh):
            if r["nom"].strip() != COUNTRY:
                continue
            d = dt.date.fromisoformat(r["date"].strip())
            if d > CUTOFF_DATE:
                continue
            c = r["national_cumulative_confirmed_cases"].strip()
            k = r["national_cumulative_confirmed_deaths"].strip()
            if c:
                cases.append((d, int(c)))
            if k:
                deaths.append((d, int(k)))
    cases.sort()
    deaths.sort()
    return cases, deaths


def onbefore(pairs, day):
    best = None
    for d, v in pairs:
        if d <= day:
            best = (d, v)
    return best


def fit_level_and_slope(pairs, anchor, window_days):
    """
    Weighted OLS of log(per-day increment) on time, over increments ending in
    (anchor - window, anchor].  Each increment is attributed to the midpoint
    of its gap and weighted by the gap length, so multi-day gaps do not get
    the same weight as single days.

    Returns (level_at_anchor_per_day, slope_per_day).
    """
    start = anchor - dt.timedelta(days=window_days)
    xs, ys, ws = [], [], []
    for i in range(1, len(pairs)):
        d0, v0 = pairs[i - 1]
        d1, v1 = pairs[i]
        if not (start < d1 <= anchor):
            continue
        gap = (d1 - d0).days
        inc = v1 - v0
        if gap <= 0 or inc <= 0:
            continue
        per = inc / gap
        mid_days_before_anchor = (anchor - d0).days - gap / 2.0
        xs.append(-mid_days_before_anchor)  # x = 0 at anchor, negative in past
        ys.append(math.log(per))
        ws.append(float(gap))
    if len(xs) < 3:
        raise RuntimeError("not enough increments in window %d" % window_days)
    x = np.array(xs)
    y = np.array(ys)
    w = np.array(ws)
    W = w.sum()
    mx = (w * x).sum() / W
    my = (w * y).sum() / W
    sxx = (w * (x - mx) ** 2).sum()
    sxy = (w * (x - mx) * (y - my)).sum()
    slope = sxy / sxx
    intercept_at_anchor = my + slope * (0.0 - mx)
    return math.exp(intercept_at_anchor), slope


# ----------------------------------------------------------------------
# Simulation
# ----------------------------------------------------------------------
def nbinom(rng, mu, k):
    """Negative binomial with mean mu and dispersion k (var = mu + mu^2/k)."""
    mu = np.maximum(mu, 1e-9)
    lam = rng.gamma(shape=k, scale=mu / k)
    return rng.poisson(lam)


def simulate(cases, deaths, anchor_date, horizon_dates, n_paths=N_PATHS, seed=SEED):
    """
    Run the Monte-Carlo and return (new_cases, cum_cases, new_deaths, cum_deaths,
    info-dict).  Arrays are (n_paths, len(horizon_dates)) integer counts.

    `cases`/`deaths` must already be truncated to <= anchor_date.  Kept as a
    free function so numbers_backtest_2026-09-29.py can replay the IDENTICAL
    machinery at historical anchors.
    """
    anchor_cases = onbefore(cases, anchor_date)[1]
    anchor_deaths = onbefore(deaths, anchor_date)[1]
    days_from_anchor = [(hd - anchor_date).days for hd in horizon_dates]
    n_days = days_from_anchor[-1]
    bounds = days_from_anchor

    # ---- fitted level & trend -------------------------------------------
    lvl_parts, slope_parts = [], []
    fit_report = {}
    for win in LEVEL_FIT_WINDOWS_DAYS:
        lv, sl = fit_level_and_slope(cases, anchor_date, win)
        lvl_parts.append(lv)
        fit_report["cases_%dd" % win] = {
            "level_at_anchor_per_day": lv,
            "slope_per_day": sl,
            "weekly_factor": math.exp(7 * sl),
        }
    for win in GROWTH_FIT_WINDOWS_DAYS:
        _, sl = fit_level_and_slope(cases, anchor_date, win)
        slope_parts.append(sl)

    L0_cases = float(np.average(lvl_parts, weights=LEVEL_FIT_WEIGHTS))
    slope0 = float(np.average(slope_parts, weights=GROWTH_FIT_WEIGHTS))
    g0_weekly = 7.0 * slope0
    r0_weekly = math.exp(g0_weekly)

    # ---- fitted death:case ratio ----------------------------------------
    w = RATIO_TRAILING_WINDOW_DAYS
    d_hi = onbefore(deaths, anchor_date)[1]
    d_lo = onbefore(deaths, anchor_date - dt.timedelta(days=w))[1]
    c_hi = onbefore(cases, anchor_date - dt.timedelta(days=DEATH_LAG_DAYS))[1]
    c_lo = onbefore(cases, anchor_date - dt.timedelta(days=w + DEATH_LAG_DAYS))[1]
    rho0 = (d_hi - d_lo) / (c_hi - c_lo)

    info = {
        "anchor_date": str(anchor_date),
        "anchor_cases": anchor_cases,
        "anchor_deaths": anchor_deaths,
        "horizon_dates": [str(d) for d in horizon_dates],
        "days_from_anchor": days_from_anchor,
        "fitted": {
            "L0_cases_per_day": L0_cases,
            "slope_per_day": slope0,
            "weekly_factor_central": r0_weekly,
            "rho_deaths_per_case": rho0,
            "window_fits": fit_report,
        },
        "judgment_params": {
            "LEVEL_FIT_WINDOWS_DAYS": LEVEL_FIT_WINDOWS_DAYS,
            "LEVEL_FIT_WEIGHTS": LEVEL_FIT_WEIGHTS,
            "LEVEL_LOG_SD": LEVEL_LOG_SD,
            "GROWTH_FIT_WINDOWS_DAYS": GROWTH_FIT_WINDOWS_DAYS,
            "GROWTH_FIT_WEIGHTS": GROWTH_FIT_WEIGHTS,
            "GROWTH_LOG_SD_INIT": GROWTH_LOG_SD_INIT,
            "GROWTH_LONGRUN_WEEKLY": GROWTH_LONGRUN_WEEKLY,
            "GROWTH_REVERSION_PER_WEEK": GROWTH_REVERSION_PER_WEEK,
            "GROWTH_INNOV_SD_WEEKLY": GROWTH_INNOV_SD_WEEKLY,
            "GROWTH_INNOV_FAT_PROB": GROWTH_INNOV_FAT_PROB,
            "GROWTH_INNOV_FAT_MULT": GROWTH_INNOV_FAT_MULT,
            "NB_K_CASES_DAILY": NB_K_CASES_DAILY,
            "NB_K_DEATHS_DAILY": NB_K_DEATHS_DAILY,
            "RATIO_TRAILING_WINDOW_DAYS": RATIO_TRAILING_WINDOW_DAYS,
            "DEATH_LAG_DAYS": DEATH_LAG_DAYS,
            "RATIO_LOG_SD": RATIO_LOG_SD,
            "RATIO_DRIFT_SD_WEEKLY": RATIO_DRIFT_SD_WEEKLY,
            "REPORT_INTERVAL_LOG_SD_COMMON": REPORT_INTERVAL_LOG_SD_COMMON,
            "REPORT_INTERVAL_LOG_SD_DEATHS_EXTRA": REPORT_INTERVAL_LOG_SD_DEATHS_EXTRA,
            "BACKLOG_PROB_PER_WEEK": BACKLOG_PROB_PER_WEEK,
            "BACKLOG_SIZE_DAYS_MIN": BACKLOG_SIZE_DAYS_MIN,
            "BACKLOG_SIZE_DAYS_MAX": BACKLOG_SIZE_DAYS_MAX,
            "N_PATHS": n_paths,
            "SEED": seed,
        },
    }

    rng = np.random.default_rng(seed)
    N = n_paths

    # ---- per-path draws ---------------------------------------------------
    L0 = L0_cases * np.exp(rng.normal(0.0, LEVEL_LOG_SD, N))
    g = g0_weekly + rng.normal(0.0, GROWTH_LOG_SD_INIT, N)   # weekly log growth
    g_inf = math.log(GROWTH_LONGRUN_WEEKLY)
    log_rho = np.log(rho0) + rng.normal(0.0, RATIO_LOG_SD, N)

    # smooth case intensity, day by day; also keep a short pre-anchor history
    # for the death lag (extrapolated backwards at the week-1 rate)
    mu_c_hist = {}
    for back in range(0, DEATH_LAG_DAYS + 1):
        mu_c_hist[-back] = L0 * np.exp((g / 7.0) * (-back))

    nH = len(bounds)
    new_cases = np.zeros((N, nH), dtype=np.int64)
    new_deaths = np.zeros((N, nH), dtype=np.int64)

    # Which horizon interval does each day t belong to?  (t = 1..n_days)
    interval_of_day = {}
    for t in range(1, n_days + 1):
        for hi, ub in enumerate(bounds):
            lb = 0 if hi == 0 else bounds[hi - 1]
            if lb < t <= ub:
                interval_of_day[t] = hi
                break

    # Per-interval reporting-completeness multipliers (see parameter notes).
    # Mean-zero in log, so the median path is unchanged; drawn once per
    # interval per path and applied to every day inside that interval.
    rep_common = np.exp(rng.normal(0.0, REPORT_INTERVAL_LOG_SD_COMMON, (N, nH)))
    rep_d_extra = np.exp(rng.normal(0.0, REPORT_INTERVAL_LOG_SD_DEATHS_EXTRA, (N, nH)))
    rep_cases = rep_common
    rep_deaths = rep_common * rep_d_extra

    week_of_day = lambda t: (t - 1) // 7  # 0-based week index

    cur_week = -1
    for t in range(1, n_days + 1):
        wk = week_of_day(t)
        if wk != cur_week:
            cur_week = wk
            if wk > 0:
                # damped random walk update on the weekly log growth rate
                fat = rng.random(N) < GROWTH_INNOV_FAT_PROB
                sd = np.where(fat, GROWTH_INNOV_SD_WEEKLY * GROWTH_INNOV_FAT_MULT,
                              GROWTH_INNOV_SD_WEEKLY)
                g = g + GROWTH_REVERSION_PER_WEEK * (g_inf - g) + rng.normal(0.0, 1.0, N) * sd
                # rho drifts slowly too
                log_rho = (log_rho
                           + RATIO_DETERMINISTIC_DRIFT_WEEKLY
                           + rng.normal(0.0, RATIO_DRIFT_SD_WEEKLY, N))

        mu_c = mu_c_hist[t - 1] * np.exp(g / 7.0)
        mu_c_hist[t] = mu_c

        rho = np.clip(np.exp(log_rho), RATIO_MIN, RATIO_MAX)
        mu_d = rho * mu_c_hist[t - DEATH_LAG_DAYS]

        # apply this interval's reporting-completeness multiplier
        hidx = interval_of_day[t]
        mu_c_obs = mu_c * rep_cases[:, hidx]
        mu_d_obs = mu_d * rep_deaths[:, hidx]

        c_t = nbinom(rng, mu_c_obs, NB_K_CASES_DAILY)
        d_t = nbinom(rng, mu_d_obs, NB_K_DEATHS_DAILY)

        # backlog dump (daily probability derived from the weekly rate)
        p_day = BACKLOG_PROB_PER_WEEK / 7.0
        dump = rng.random(N) < p_day
        if dump.any():
            size_days = rng.uniform(BACKLOG_SIZE_DAYS_MIN, BACKLOG_SIZE_DAYS_MAX, N)
            extra_c = np.where(dump, rng.poisson(np.maximum(size_days * mu_c_obs, 1e-9)), 0)
            c_t = c_t + extra_c
            if BACKLOG_DEATHS_FOLLOW:
                extra_d = np.where(dump, rng.poisson(np.maximum(size_days * mu_d_obs, 1e-9)), 0)
                d_t = d_t + extra_d

        new_cases[:, hidx] += c_t
        new_deaths[:, hidx] += d_t

        # keep history small
        old = t - DEATH_LAG_DAYS - 1
        if old in mu_c_hist:
            del mu_c_hist[old]

    cum_cases = anchor_cases + np.cumsum(new_cases, axis=1)
    cum_deaths = anchor_deaths + np.cumsum(new_deaths, axis=1)

    return new_cases, cum_cases, new_deaths, cum_deaths, info


def quantile_names():
    qs = []
    for lv in sorted(CENTRAL_LEVELS, reverse=True):
        qs.append(("lo%d" % lv, 50 - lv / 2.0))
    qs.append(("median", 50.0))
    for lv in CENTRAL_LEVELS:
        qs.append(("hi%d" % lv, 50 + lv / 2.0))
    return [n for n, _ in qs], [p for _, p in qs]


def main():
    cases, deaths = load_series()
    anchor_date = max(cases[-1][0], deaths[-1][0])
    anchor_cases = onbefore(cases, anchor_date)[1]
    anchor_deaths = onbefore(deaths, anchor_date)[1]

    # ---- horizons: first four Sundays strictly after forecast_date -------
    h = FORECAST_DATE + dt.timedelta(days=1)
    while h.weekday() != 6:
        h += dt.timedelta(days=1)
    horizon_dates = [h + dt.timedelta(days=7 * i) for i in range(4)]
    days_from_anchor = [(hd - anchor_date).days for hd in horizon_dates]

    new_cases, cum_cases, new_deaths, cum_deaths, info = simulate(
        cases, deaths, anchor_date, horizon_dates
    )
    params = dict(info)
    params["forecast_date"] = str(FORECAST_DATE)
    params["cutoff"] = "2026-09-29T01:00Z"
    fit_report = info["fitted"]["window_fits"]
    L0_cases = info["fitted"]["L0_cases_per_day"]
    slope0 = info["fitted"]["slope_per_day"]
    r0_weekly = info["fitted"]["weekly_factor_central"]
    rho0 = info["fitted"]["rho_deaths_per_case"]
    w = RATIO_TRAILING_WINDOW_DAYS

    qnames, qprobs = quantile_names()

    def row(metric, typ, arr):
        out = []
        for hi in range(4):
            v = np.percentile(arr[:, hi], qprobs, method="linear")
            v = np.rint(v).astype(np.int64)
            v = np.maximum(v, 0)
            v = np.maximum.accumulate(v)  # enforce ascending across quantiles
            out.append(
                dict(
                    forecast_date=str(FORECAST_DATE),
                    anchor_date=str(anchor_date),
                    days_from_anchor=days_from_anchor[hi],
                    country=COUNTRY,
                    metric=metric,
                    type=typ,
                    horizon="+%d" % (hi + 1),
                    horizon_date=str(horizon_dates[hi]),
                    **{n: int(x) for n, x in zip(qnames, v)},
                )
            )
        return out

    rows = []
    rows += row("cases", "new", new_cases)
    rows += row("cases", "cumulative", cum_cases)
    rows += row("deaths", "new", new_deaths)
    rows += row("deaths", "cumulative", cum_deaths)

    # ---- coherence repairs that must hold by construction -----------------
    # (a) +1 cumulative == anchor + +1 new at EVERY quantile.
    #     True on paths, and true after rounding only if we rebuild it.
    by = {(r["metric"], r["type"], r["horizon"]): r for r in rows}
    for metric, anchor_v in (("cases", anchor_cases), ("deaths", anchor_deaths)):
        newr = by[(metric, "new", "+1")]
        cumr = by[(metric, "cumulative", "+1")]
        for n in qnames:
            cumr[n] = anchor_v + newr[n]
    # (b) cumulative non-decreasing across horizons at each quantile, and >= anchor
    for metric, anchor_v in (("cases", anchor_cases), ("deaths", anchor_deaths)):
        prev = None
        for hix in range(1, 5):
            r = by[(metric, "cumulative", "+%d" % hix)]
            for n in qnames:
                r[n] = max(r[n], anchor_v)
                if prev is not None:
                    r[n] = max(r[n], prev[n])
            prev = r

    fieldnames = HEADER.split(",")
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="") as fh:
        wtr = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        wtr.writeheader()
        for r in rows:
            wtr.writerow({k: r[k] for k in fieldnames})

    with open(PARAM_JSON, "w") as fh:
        json.dump(params, fh, indent=2, default=str)
    with open(FCST_JSON, "w") as fh:
        json.dump(rows, fh, indent=2)

    # ---- console summary --------------------------------------------------
    print("anchor_date       :", anchor_date)
    print("anchor cases      :", anchor_cases)
    print("anchor deaths     :", anchor_deaths)
    print("horizons          :", [str(d) for d in horizon_dates])
    print("days_from_anchor  :", days_from_anchor)
    print()
    print("FITTED FROM SERIES")
    for kk, vv in fit_report.items():
        print("  %-12s level@anchor %6.2f/day   weekly factor %.3f"
              % (kk, vv["level_at_anchor_per_day"], vv["weekly_factor"]))
    print("  blended L0            : %.2f cases/day" % L0_cases)
    print("  blended weekly factor : %.4f  (slope %.5f /day)" % (r0_weekly, slope0))
    print("  rho (deaths/case, %dd, lag %d): %.4f" % (w, DEATH_LAG_DAYS, rho0))
    print()
    print("IMPLIED MEDIAN PATH")
    for r in rows:
        if r["type"] == "new":
            print("  %-6s new  %s %s  median %5d   [lo90 %5d, hi90 %5d]"
                  % (r["metric"], r["horizon"], r["horizon_date"],
                     r["median"], r["lo90"], r["hi90"]))
    for r in rows:
        if r["type"] == "cumulative":
            print("  %-6s cum  %s %s  median %5d   [lo90 %5d, hi90 %5d]"
                  % (r["metric"], r["horizon"], r["horizon_date"],
                     r["median"], r["lo90"], r["hi90"]))
    print()
    print("wrote", OUT_CSV)
    print("wrote", PARAM_JSON)


if __name__ == "__main__":
    main()
