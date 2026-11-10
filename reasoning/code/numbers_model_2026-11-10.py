#!/usr/bin/env python3.13
"""THE MODEL for the DRC reported-confirmed numbers forecast, round 2026-11-10.

Holds (a) the named PARAMS block, (b) the estimator `estimate()` and (c) the Monte Carlo
`simulate()`.  Imported unchanged by the generator (numbers_forecast_2026-11-10.py), by the
rolling-origin backtest (numbers_backtest_2026-11-10.py) and by the sweep, so everything that is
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
    #     THIS ROUND the windows DISAGREE for the first time in three rounds (evidence A):
    #        W =   7    10    12    14    18    21    24    28    35    42    56
    #     c/day  64.7  64.6  64.9  68.3  67.6  69.8  68.5  69.4  67.9  67.9  66.4
    #     Everything at W <= 12 reads 63-65; everything from 14 to 28 reads 68-70.  That 7% gap
    #     is almost entirely ONE DAY: the anchor day 2026-11-07 carries +42 cases against a
    #     trailing mean of 65 (diag2 Q3).  Drop it and the 7-day rate is 68.5/day, i.e. in line
    #     with the medium windows.  Blending five windows is exactly the right response to that
    #     -- the soft day enters every window but is diluted in proportion to window length --
    #     so the equal-weight five-window set is KEPT UNCHANGED from the 2026-11-03 round, where
    #     it was chosen by the rolling-origin backtest over every hand-weighted alternative.
    #     Re-confirmed on this round's 17 origins (backtest PART D / sweep PART D2).
    LEVEL_WEIGHTS       = {7: 0.20, 10: 0.20, 14: 0.20, 21: 0.20, 28: 0.20},

    # --- central growth: weights on interval-censored quasi-Poisson fits (evidence E) ---------
    #     Unchanged for a fourth round.  The six fits now read, per day:
    #        W = 10   -0.01530     W = 28   -0.00576
    #        W = 14   -0.02430     W = 42   +0.00042
    #        W = 21   -0.01279     W = 56   +0.00177
    #     i.e. short-to-medium clearly DOWN, long flat.  One week ago the same six read -0.0078,
    #     -0.0155, -0.0039, +0.0036, +0.0055, -0.0010: the whole profile has shifted down by
    #     0.006-0.009/day.  The set deliberately spans short (noise-dominated) to long windows
    #     and is NOT re-tuned at an anchor where the short end is the part under suspicion.
    GROWTH_WEIGHTS      = {10: 0.10, 14: 0.15, 21: 0.20, 28: 0.25, 42: 0.15, 56: 0.15},

    #     OPT-IN ROBUSTNESS VARIANT, priced in the backtest (PART J) and the window check but
    #     NOT shipped: refit each window with its single most influential day removed, which at
    #     this anchor is 2026-11-07 in every window.  False = use the full-window fits.
    GROWTH_DROP_MAX_INFLUENCE = False,

    # --- shrinkage of the fitted trend toward the naive persistence baseline (r = 0) ----------
    #     [BT PART B/B2] This is the knob that decides how much of the new softening to believe.
    #     The weighted fit is r_fit = -0.008844/day (weekly x0.9398).  The leave-one-day-out
    #     jackknife (diag2 Q3) shows 2026-11-07 is the single most influential day in ALL SIX
    #     windows; dropping it gives r_fit = -0.003215/day, so ~64% of the fitted decline rests
    #     on one day's count.  The step test (diag2 Q5) is the same story from the other side:
    #     the last 12 days run 0.912x the 14 days before them, z = -1.94 under Poisson but only
    #     -1.12 once the measured over-dispersion (phi ~ 3) is allowed for.  And a -10.5% week is
    #     routine: 6 of the record's 24 week-on-week changes are at least as negative (diag2 Q4).
    #     So the softening is real enough to shift the central path but nowhere near strong
    #     enough to extrapolate at face value.  0.65 keeps 35% of it.  Held at the 2026-11-03
    #     value because this round's backtest reproduces the same answer (sweep PART B2).
    GROWTH_PERSISTENCE_WEIGHT = 0.65,
    DAMP                = 0.85,         # per week: the drawn rate decays toward 0, symmetrically,
                                        # so a drawn rebound damps exactly as a drawn decline does

    # --- reported deaths / reported cases ----------------------------------------------------
    #     The 2026-11-03 round called the late-October ratio step an OSCILLATION, not a trend,
    #     and declined to chase it.  That call is now confirmed: the ratio has come back down.
    #     Trailing-window ratios at this anchor are the tightest of any round --
    #        W =  7     10     14     21     28     42     56     84
    #      rho  0.486  0.512  0.504  0.520  0.508  0.498  0.497  0.502
    #     -- a 7% total spread against 0.499-0.536 a week ago, and the 14-day blocks have rolled
    #     over: 0.504 / 0.512 / 0.477 / 0.491 / 0.487 / 0.535 / 0.558 (newest first).  The
    #     outcome balance (diag2 Q7) says the structure behind the ratio has not moved: deaths
    #     were 50.4% of new cases over the last 14 days against 51.2% over the 14 before and
    #     47.7% over the 14 before that, while the rise in the unresolved pool (21.3% vs 16.9%)
    #     is entirely a RECOVERIES reporting effect (28.2% vs 31.8% of new cases).  Weights kept
    #     straddling short and long; because the windows now agree the choice is worth <1%.
    RHO_WEIGHTS         = {7: 0.25, 14: 0.25, 28: 0.30, 56: 0.20},
    RHO_ADJ             = 1.00,         # [BT PART E]
    RHO_BETA            = 0.000,        # no drift imposed in either direction.  Sunday-grid
                                        # slope of log(ratio): +0.023/wk over 4 weeks, +0.016
                                        # over 6, +0.010 over 8 and 9 -- it decays toward zero
                                        # as the window lengthens, the signature of oscillation
    RHO_SLOPE_SD        = 0.022,        # per-path ratio slope, t(5), both signs.  NARROWED from
                                        # 0.025: the eight trailing windows now span 0.486-0.520
                                        # rather than 0.499-0.536, so there is less for the
                                        # slope term to bracket.  At +4 it still spans
                                        # rho x0.86..x1.16 = 0.43..0.58, which covers the whole
                                        # 14-day-block range seen in the record (0.477-0.558).
    RHO_EPS_SD          = 0.025,        # per-window ratio noise.  Measured detrended log-sd of
                                        # the weekly Sunday-grid ratio is 0.081 (4 wk) / 0.071
                                        # (6) / 0.063 (8) / 0.059 (9); NegBin counting noise at
                                        # K_DAY_DEATHS = 62 on ~230 deaths/week already supplies
                                        # ~0.082 of that, so only a small independent term is
                                        # identified and it is trimmed from 0.030 to 0.025.
    RHO_CLIP            = (0.25, 0.75),
    DEATH_LAG_DAYS      = 1,            # still barely identified; kept as a convention
    DEATH_CASE_NOISE_SHARE = 0.85,      # how strongly deaths track the realised noisy case count

    # --- weekday profile ---------------------------------------------------------------------
    #     The +1 window (2026-11-08 Sun .. 2026-11-15 Sun) is 8 days and again contains TWO
    #     Sundays.  Measured relatives over 56 days: cases Sun 1.048 Mon 0.878 Tue 1.067
    #     Wed 0.985 Thu 0.960 Fri 0.986 Sat 1.076, spread sd 0.070 against a per-cell sampling
    #     se of 0.081; deaths spread sd 0.047 against se 0.086.  NO detectable weekday signal in
    #     either metric.  Taken at face value the profile would make the 8-day bridge x1.1497 of
    #     a week instead of the naive x1.1429 (+0.6%); shrunk to a quarter, +0.15%.
    WEEKDAY_SHRINK      = 0.25,

    # --- spread ------------------------------------------------------------------------------
    LEVEL_LOGSD         = 0.075,        # RAISED from 0.070.  The five re-centred window
                                        # estimators span -3.2%..+2.8% about L0 (they spanned
                                        # -3.4%..+1.9%), and on top of that the RAW windows now
                                        # disagree by 7% between the short and medium ends --
                                        # genuine ambiguity about where the level is today.
    GROWTH_SD           = 0.0180,       # [BT PART C / sweep PART W2] per-day sd of the drawn
    GROWTH_DF           = 5,            # growth rate, t(5).  HELD at the 2026-11-03 value.
                                        # A widening to 0.0200 was proposed on the grounds that
                                        # the six window fits of evidence E now have sd
                                        # 0.0100/day (they had 0.0072) -- and REJECTED by the
                                        # backtest: over the grid 0.0160/0.0180/0.0200/0.0240
                                        # cases cov50 runs 0.60/0.64/0.66/0.67 and cov90
                                        # 0.90/0.93/0.93/0.93 against nominal 0.50/0.90, so the
                                        # intervals are already wide rather than narrow, and
                                        # relWIS is flat to 1-3%.  0.0180 is still ~1.8x the
                                        # window-fit sd and ~9x the 0.0020/day that the
                                        # jackknife's single-day sensitivity is worth after
                                        # shrinkage, so the fragility is amply covered.
    RW_SD               = 0.0145,       # per-day random walk on log intensity: correlated drift
                                        # a single growth rate cannot represent
    REGIME_SHIFT_SD     = 0.050,        # one persistent step per path (reporting/ascertainment)
    WIN_SHOCK_SD        = 0.125,        # [BT PART C] per-window reporting shock, SHARED between
                                        # cases and deaths (they come out of the same sitrep)
    K_DAY_CASES         = 30.0,         # [evidence F] measured 29.3 / 28.4 / 30.6 / 34.8 / 30.2
                                        # over the last 14 / 21 / 28 / 35 / 56 days
    K_DAY_DEATHS        = 62.0,         # [evidence F] measured 64.3 / 53.2 / 68.8 / 69.7 / 56.4
                                        # over the same windows, mean 62.5 (was 70 last round)

    # --- reporting artefacts -----------------------------------------------------------------
    MISS_PROB           = 0.05,         # P(the horizon Sunday itself carries no sitrep).
                                        # [evidence H] Sundays reported 24/25 over the record and
                                        # 12/12 in the last 12; 1 of the last 30 days (Mon
                                        # 2026-11-02) is unreported for both metrics
    MISS_TWO_DAY_SHARE  = 0.25,
    DEATH_ONLY_MISS_PROB = 0.010,       # CUT from 0.035.  Last round's single deaths-only blank
                                        # (2026-10-30) HAS SINCE BEEN BACKFILLED -- the series
                                        # now carries 5058 there (diag2 Q1).  There are zero
                                        # deaths-only blanks in the 178-day record as it stands,
                                        # so the mechanism exists but self-corrects; it is kept
                                        # at a token rate rather than removed.
    DUMP_HAZARD         = 0.0033,       # per day: ONE bulk reclassification in the usable record
                                        # (2026-07-22, +369 in a day against a 64/day trailing
                                        # mean), 108 dump-free days since, and the suspected-case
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
