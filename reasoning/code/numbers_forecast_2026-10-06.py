#!/usr/bin/env python3
"""
DRC reported-confirmed CASE and DEATH count forecast -- forecast_date 2026-10-06.
2026 Bundibugyo virus disease outbreak.

TARGET
------
The two national reported series
    national_cumulative_confirmed_cases
    national_cumulative_confirmed_deaths
as they will stand on the next four Sundays (2026-10-11, -10-18, -10-25,
-11-01), plus the reported increments over the intervening windows.

SCOPE / SAFETY
--------------
Population-level REPORTED counts only. Not a forecast of true infections, of
curve shape / turning points, of geographic spread, or of under-ascertainment.
No clinical, laboratory, diagnostic, treatment or sample-handling content: the
only inputs are aggregate reported counts plus published population-level
epidemiological and forecast-methods commentary.

SOLE SOURCE OF CURRENT-OUTBREAK FIGURES
---------------------------------------
    data/processed/DRC_numerical_data_daily.csv            (in-repo)

Web inputs, used only as qualitative / methodological context (never as a count):
  * WHO Disease Outbreak News 2026-DON618, published 2026-09-25 (data to
    2026-09-23): 7890 confirmed cases / 3799 confirmed deaths -- IDENTICAL to
    the in-repo row for 2026-09-23, so no source disagreement. 63 health zones
    across 7 provinces; Ituri declining gradually from its mid-August peak but
    still elevated; North Kivu peaked mid-September then declined; Haut-Uele
    sustained below peak; Tshopo showing RENEWED transmission; new zones Bulu
    (Sud Ubangi) and Dungu (Haut-Uele); national 7-day moving average shows
    "a resurgence in early September followed by a decline"; 83.4% of contacts
    monitored; conflict/insecurity/displacement degrade surveillance.
    https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618
  * ECDC outbreak page, last updated 2026-10-05 16:30: 8442 confirmed cases /
    4080 deaths as of 2026-10-02 -- IDENTICAL to the in-repo anchor row.
    https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda
  * WHO Rapid Risk Assessment v4, published 2026-08-20: risk VERY HIGH in DRC;
    response impeded by insecurity, limited health capacity, funding gaps and
    "the absence of a licensed vaccine".
    https://www.who.int/publications/m/item/who-rapid-risk-assessment-ebola-disease-caused-by-bundibugyo-virus--democratic-republic-of-the-congo-v4
  * medRxiv 10.64898/2026.07.28.26359159v1 (preprint 2026-07-28), rolling-origin
    evaluation of short-term forecast models for THIS outbreak: the naive
    "recent seven-day mean increment" baseline had the BEST point accuracy for
    confirmed cases at 7/14/21 d (MdAPE 3.2 / 5.9 / 10.7 %); the saturating
    Gompertz curve was the worst and badly calibrated (0-34% coverage at 80%
    nominal) and was excluded; raw Bayesian 80% coverage decayed 66.7% (7 d) ->
    41.0% (14 d) -> 29.0% (21 d), i.e. intervals must be widened sharply with
    horizon; deaths were better predicted by a structural model than by the
    naive baseline; 21 days recommended as the maximum operational horizon.
    -> read as: anchor the central case path near the recent-7-day level, do
       NOT impose a saturating decline, model deaths off lagged cases, and
       widen hard beyond 14 days (our +4 is 30 days, beyond the recommended max).
  * CDC MMWR mm7522e1 (published 2026-06-11), modelled scenario projections for
    this outbreak: R0 2.51 (IQI 2.27-2.82); scenarios indexed on the share of
    symptomatic persons isolated. Used only as background on why the national
    curve is a sum of staggered provincial epidemics; its 90-day horizon ended
    2026-08-22 and it contributes no number here.
    https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm

OUTPUTS
-------
    forecasts/numbers/2026-10-06_full.csv            (16 data rows)
    reasoning/code/numbers_params_2026-10-06.json    (machine-readable run record)
"""
import csv
import json
import math
import os
import random
from datetime import date, timedelta

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
SERIES = os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")
OUT_CSV = os.path.join(REPO, "forecasts/numbers/2026-10-06_full.csv")
RUN_JSON = os.path.join(REPO, "reasoning/code/numbers_params_2026-10-06.json")

FORECAST_DATE = date(2026, 10, 6)   # pipeline forecast_date (UTC)
CUTOFF = date(2026, 10, 6)          # information cutoff 2026-10-06T01:00Z
COUNTRY = "DRC"

# The single bulk-reclassification ("backlog dump") step in the whole record
# (diag H: 2026-07-22 posted +369 cases / +236 deaths against a trailing median
# of 63/day).  It stays in the cumulative anchor -- the anchor is the REPORTED
# figure -- but is excluded from every growth and level estimate.
DUMP_DATE = date(2026, 7, 22)

# =========================================================================
# PARAMS -- every judgment call, named, with the evidence it rests on.
# Values marked [BT] were chosen by the rolling-origin backtest in
# reasoning/code/numbers_backtest_2026-10-06.py.
# =========================================================================
P = {}

# --------------------------------------------------------------- growth ---
# GROWTH_WINDOW_WEIGHTS: the central daily log-growth rate r0 of reported
# confirmed cases is a weighted mean of interval-censored quasi-Poisson
# log-linear fits over trailing windows of W days (diag D).  At the
# 2026-10-02 anchor those fits read:
#     W=14  r=+0.02136/d (x1.161/wk, t=+1.61)   <- the last-week rebound
#     W=21  r=-0.00747/d (x0.949/wk, t=-0.98)
#     W=28  r=-0.01495/d (x0.901/wk, t=-3.28)
#     W=56  r=-0.00748/d (x0.949/wk, t=-4.62)
# The windows disagree in SIGN.  That is the central fact of this round: the
# 7-day rolling case total bottomed at 375 (week ending 2026-09-25) and has
# risen on every single day since, to 453 (week ending 2026-10-02), while the
# 4-week and 8-week trends remain negative (x0.864 and x0.951 per week).
# Weighting the four windows is therefore the single most consequential
# judgment in this forecast; the weights below were selected by backtest.
P["GROWTH_WINDOW_WEIGHTS"] = [(14, 0.20), (21, 0.25), (28, 0.30), (56, 0.25)]
# GROWTH_PERSISTENCE_WEIGHT: weight placed on the NAIVE PERSISTENCE baseline
# (r = 0, i.e. the current reported rate simply continues), with the remaining
# weight on the fitted-trend blend above.  r0 = (1-w)*r_fit.  This is the
# damped-trend shrinkage, stated explicitly.  Backtest evidence (PART A/C of
# numbers_backtest_2026-10-06.py, 14 rolling origins / 46 scored case points
# spanning both the July growth phase and the September decline):
#     w = 0.00 (pure trend)       full-period bias -0.064, +3/+4 bias -0.107
#     w = 0.45 (shipped)          full-period bias  0.000, +3/+4 bias  0.000
#     w = 1.00 (pure persistence) full-period bias +0.073, +3/+4 bias +0.115
# i.e. an unshrunk trend systematically over-predicts and pure persistence
# systematically under-predicts; the shrunk blend is unbiased over the record.
# It is also what the published rolling-origin evaluation of this outbreak
# implies: the naive 7-day baseline was the best point predictor at 7/14/21 d,
# so the fitted trend must not be given full weight.
P["GROWTH_PERSISTENCE_WEIGHT"] = 0.45
# GROWTH_SD: per-path sd of the daily log-growth rate, Student-t scaled.  The
# four window estimates span 0.0363/day (-0.01495 .. +0.02136); their spread
# about the weighted mean is 0.0133/day, and the pure fit se() range is
# 0.0046-0.0133/day.  Regime/model uncertainty dominates sampling error here.
P["GROWTH_SD"] = 0.0170
P["GROWTH_T_DF"] = 5
# GROWTH_SD was raised from the 0.0120 implied by the spread of the window
# estimates to 0.0170 by the backtest (PART E/H): it is the parameter that
# controls how fast the bands widen with horizon, and 0.0120 left +3/+4
# under-covered.  At 0.0170 the 90% band on the weekly growth factor spans
# about x0.79 .. x1.27.
# DAMP: damped-trend persistence per week (Gardner-McKenzie).  A growth rate
# identified from 2-4 effective weekly observations is damped toward zero
# rather than extrapolated flat out (0.85/week, applied on top of the
# persistence shrinkage above).  Applied symmetrically, so a drawn
# REBOUND also damps.  Deliberately NOT a saturating curve: the published
# rolling-origin evaluation of this outbreak excluded the Gompertz model for
# the worst calibration of all candidates, so deceleration is applied to the
# RATE, never imposed on the LEVEL.
P["DAMP"] = 0.85
# RW_SD: daily innovation sd of a random walk on log mu -- correlated drift
# the single growth rate cannot capture (staggered provincial epidemics: Ituri
# declining, North Kivu post-peak, Tshopo re-igniting, two new zones).  Its
# variance grows with horizon, which is what makes +3/+4 wider than +2.
P["RW_SD"] = 0.0145
# REGIME_SHIFT_SD: ONE multiplicative log-normal factor per path, common to all
# four windows and to both metrics -- a persistent step change in reporting or
# ascertainment (surveillance scale-up/down, access, funding, security).  This
# is the structural error that makes real forecasts miss more often than purely
# statistical intervals imply; the published rolling-origin evaluation of this
# outbreak found nominal 80% intervals covering only 29-67% un-recalibrated.
P["REGIME_SHIFT_SD"] = 0.050

# ---------------------------------------------------------------- level ---
# LEVEL_WINDOW_WEIGHTS: the reported case rate AT the anchor is a weighted mean
# of trailing-W-day mean rates, each re-centred from its own midpoint (W/2 days
# before the anchor) to the anchor at r0.  Raw trailing means at 2026-10-02:
#   7 d 64.71/d | 10 d 62.20/d | 14 d 59.14/d | 21 d 63.29/d.
# The 7-day window is the published best point predictor for this outbreak; the
# longer windows are kept at lower weight because the 7-day window sits on the
# three highest days of the fortnight (76, 76, 66) and could be a transient.
P["LEVEL_WINDOW_WEIGHTS"] = [(7, 0.40), (10, 0.25), (14, 0.20), (21, 0.15)]
# LEVEL_LOGSD: uncertainty in that anchor level.  The four re-centred
# estimators span 57.5-63.8/day (relative spread ~5.3%); sampling error of a
# 7-day mean at ~450/week is ~4.7%; and the level and the trend are not
# separately identified over a fortnight.  0.075 shipped after the backtest.
P["LEVEL_LOGSD"] = 0.075

# ---------------------------------------------------- observation noise ---
# Weekly reported-case totals scatter about a fitted exponential with log-sd
# 0.0971 over the last 8 weeks (diag F); pure Poisson at a 539-case week would
# give only 0.0431.  Daily case increments over the last fortnight imply a
# negative-binomial dispersion k = 35.9 (mean 59.1/d, var 156.6).  Aggregating
# daily NB(k=36) over a 7-day window gives extra-Poisson CV 1/sqrt(252)=6.3%;
# the remaining sqrt(0.087^2-0.063^2)=6.0% is a WHOLE-WINDOW reporting factor
# (sitrep batching, reconciliation, field reporting effort) shared by both
# metrics.  0.055 adopted, giving a modelled weekly case CV of ~9.7%.
# WIN_SHOCK_SD was then RAISED to 0.100 by the backtest (PART B/E/H): with
# the measured 0.055 the predictive intervals covered only 46%/80% of outcomes
# at nominal 50%/90%; 0.100 brings full-record coverage to 54%/89% (cases) and
# 50%/91% (deaths).  The extra 0.045 is short-horizon STRUCTURAL error -- the
# published rolling-origin evaluation of this outbreak found the same thing
# (nominal 80% intervals covering 29-67% un-recalibrated).
P["WIN_SHOCK_SD"] = 0.100            # shared by cases and deaths in a window
P["K_DAY_CASES"] = 36.0              # measured daily NB dispersion, cases
P["K_DAY_DEATHS"] = 120.0            # near-Poisson GIVEN cases (see DEATHS)

# --------------------------------------------------------------- deaths ---
# DEATH_LAG_DAYS: matched-window scan of the weekly deaths/cases ratio (diag G)
# gives cv 0.0689 (lag 0), 0.0708 (lag 1), 0.0952 (lag 2), 0.1255 (lag 3).
# Cases and deaths are posted in the SAME daily sitrep, so the reporting lag is
# short.  Lag 1 is adopted: the shortest lag that is epidemiologically coherent
# (a reported death is posted no earlier than the case it belongs to) without
# knife-edging on the single best in-sample value.  Moves the +1 death median
# by <1.5%.
P["DEATH_LAG_DAYS"] = 1
# RHO_WINDOW_WEIGHTS: rho (reported new deaths per reported new case over a
# matched window) is ESTIMATED FROM THE SERIES at the anchor as a weighted mean
# of trailing-window ratios, so the backtest re-estimates it at every historical
# anchor rather than inheriting today's value.  At 2026-10-02 these weights
# return 0.4922, which is RHO0 below.
# RHO0: reported new deaths per reported new case over a matched window.
# Routes at the anchor: trailing 7 d 0.503 | 14 d 0.488 | 21 d 0.484 |
# 28 d 0.493; the last four Sunday weeks 0.471, 0.497, 0.467, 0.501; the
# 8-week mean 0.512; cumulative reported CFR 4080/8442 = 0.4833.
# 0.492 adopted -- the centre of the trailing-7/14/21/28-day set.
P["RHO_WINDOW_WEIGHTS"] = [(7, 0.20), (14, 0.30), (21, 0.30), (28, 0.20)]
# RHO_ADJ: a trailing-window ratio estimator LAGS a ratio that is drifting
# down, and this one has drifted down over the outbreak (Sunday-week d/c
# 0.573 -> 0.536 -> 0.523 -> 0.471 -> 0.497 -> 0.467 -> 0.501).  The backtest
# shows the uncorrected estimator over-predicts deaths by 2.6% over the full
# record and ~12% over the recent rounds.  0.98 is adopted: it zeroes the
# full-record death bias and takes rho_eff to 0.481, between the trailing
# 21-day ratio (0.484) and the mean of the last four Sunday weeks (0.484).
# The residual recent-round over-prediction is NOT fully corrected -- see the
# reasoning document.
P["RHO_ADJ"] = 0.98
P["RHO0_FALLBACK"] = 0.492   # value the estimator returns at the 2026-10-02 anchor
# RHO_BETA / RHO_BETA_T_SCALE: relative drift per week.  The 8-week sequence
# (0.525, 0.573, 0.536, 0.523, 0.471, 0.497, 0.467, 0.501) fell early then
# stabilised; the last four weeks show no trend.  A small negative central
# drift is carried with a fat-tailed slope uncertainty spanning both signs.
P["RHO_BETA"] = -0.004
P["RHO_BETA_T_SCALE"] = 0.018
# RHO_EPS_SD: residual per-window log noise on the ratio, on top of the
# counting noise already present.  Observed ratio cv 0.069 at lag 0, of which
# Poisson counting on a ~210-death week alone accounts for 0.069 -- so almost
# nothing is left over.  0.025 kept so the ratio is not mechanically rigid.
P["RHO_EPS_SD"] = 0.025
P["RHO_CLIP"] = (0.25, 0.75)
# DEATH_CASE_NOISE_SHARE: fraction of the realised case-count log-deviation
# that is passed through to the death mean.  1.0 => deaths track the realised
# noisy case count exactly (ratio noise only); 0.0 => deaths are driven by the
# smooth case intensity and their noise is independent.  The observed weekly
# ratio cv (0.069) is BELOW what two independent Poisson series would give
# (0.074), i.e. the two series move together within a reporting window, so the
# share is high.  0.85 leaves a little independent movement.
P["DEATH_CASE_NOISE_SHARE"] = 0.85

# ------------------------------- bulk reclassification ("dump") hazard ----
# One event in 142 recorded days = 0.0070/day; 72 dump-free days since, and the
# suspected-case pipeline has shrunk, so the hazard is discounted.  Kept
# because the target is REPORTED counts and a single reclassification step
# moved +369 cases / +236 deaths in one day on 2026-07-22.
P["DUMP_HAZARD_PER_DAY"] = 0.0045
P["DUMP_SIZE_MEDIAN"] = 250.0        # 2026-07-22 excess over trend was ~+300
P["DUMP_SIZE_LOGSD"] = 0.55          # one observation cannot identify a spread
P["DUMP_DEATH_RATIO_MEDIAN"] = 0.60  # within-step ratio was 236/369 = 0.640
P["DUMP_DEATH_RATIO_LOGSD"] = 0.20
P["DUMP_DEATH_RATIO_CLIP"] = (0.20, 0.90)

# ----------------------------------------------------------- simulation ---
P["NDRAWS"] = 160000
P["SEED"] = 20261006

QLEVELS = [
    ("lo90", 0.05), ("lo80", 0.10), ("lo70", 0.15), ("lo60", 0.20),
    ("lo50", 0.25), ("lo40", 0.30), ("lo30", 0.35), ("lo20", 0.40),
    ("lo10", 0.45), ("median", 0.50), ("hi10", 0.55), ("hi20", 0.60),
    ("hi30", 0.65), ("hi40", 0.70), ("hi50", 0.75), ("hi60", 0.80),
    ("hi70", 0.85), ("hi80", 0.90), ("hi90", 0.95),
]
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country",
          "metric", "type", "horizon", "horizon_date"] + [n for n, _ in QLEVELS]


# =========================================================================
# Data
# =========================================================================
def d(s):
    y, m, dd = s.split("-")
    return date(int(y), int(m), int(dd))


def load_series(cutoff=CUTOFF):
    cases, deaths = {}, {}
    with open(SERIES) as f:
        for r in csv.DictReader(f):
            if r["nom"].strip() != COUNTRY:
                continue
            t = d(r["date"])
            if t > cutoff:
                continue
            c = r["national_cumulative_confirmed_cases"].strip()
            k = r["national_cumulative_confirmed_deaths"].strip()
            if c:
                cases[t] = int(c)
            if k:
                deaths[t] = int(k)
    return cases, deaths


def derive_anchor(cases, deaths):
    """anchor_date = latest date <= cutoff reporting EITHER cumulative metric;
    anchor = each metric's latest reported cumulative value on or before it."""
    ad = max(set(cases) | set(deaths))
    ac = cases[max(t for t in cases if t <= ad)]
    av = deaths[max(t for t in deaths if t <= ad)]
    return ad, ac, av


def next_sundays(fd, n=4):
    out, t = [], fd + timedelta(days=1)
    while len(out) < n:
        if t.weekday() == 6:
            out.append(t)
            t += timedelta(days=7)
        else:
            t += timedelta(days=1)
    return out


# =========================================================================
# Central level and growth
# =========================================================================
def qp_fit(series, anchor, W):
    """Interval-censored quasi-Poisson log-linear fit of daily increments over
    the W days ending at `anchor`, time in days relative to `anchor`.
    Multi-day ledger gaps are spread over their own days; the one
    reclassification step is dropped.  Returns (mu_at_anchor, r_per_day)."""
    ts = sorted(series)
    obs, prev = [], None
    for t in ts:
        if t > anchor:
            break
        if prev is not None and t > anchor - timedelta(days=W):
            span = (t - prev).days
            if span > 0 and not (prev < DUMP_DATE <= t):
                offs = [(prev - anchor).days + j for j in range(1, span + 1)]
                obs.append((offs, series[t] - series[prev]))
        prev = t
    if len(obs) < 4:
        return None
    a = math.log(max(1e-6, sum(o[1] for o in obs) / sum(len(o[0]) for o in obs)))
    r = 0.0
    for _ in range(400):
        g = [0.0, 0.0]
        H = [[0.0, 0.0], [0.0, 0.0]]
        for offs, y in obs:
            mu = sum(math.exp(a + r * k) for k in offs)
            da = mu
            dr = sum(k * math.exp(a + r * k) for k in offs)
            drr = sum(k * k * math.exp(a + r * k) for k in offs)
            g[0] += y * da / mu - da
            g[1] += y * dr / mu - dr
            H[0][0] -= da
            H[0][1] -= dr
            H[1][0] -= dr
            H[1][1] -= drr
        det = H[0][0] * H[1][1] - H[0][1] * H[1][0]
        if abs(det) < 1e-14:
            break
        da_ = -(H[1][1] * g[0] - H[0][1] * g[1]) / det
        dr_ = -(-H[1][0] * g[0] + H[0][0] * g[1]) / det
        a += da_
        r += dr_
        if abs(da_) < 1e-12 and abs(dr_) < 1e-12:
            break
    return math.exp(a), r


def trailing_rate(series, anchor, W):
    """Mean reported increments per day over the W days ending at `anchor`.
    Ledger gaps are spread over their own days.  The single bulk
    reclassification step (DUMP_DATE) is dropped together with its day, so it
    inflates neither the numerator nor the denominator."""
    start = anchor - timedelta(days=W)
    ts = sorted(series)
    tot, days, prev = 0.0, 0, None
    for t in ts:
        if t > anchor:
            break
        if prev is not None and t > start:
            span = (t - prev).days
            if span > 0:
                if prev < DUMP_DATE <= t:
                    prev = t
                    continue          # drop the reclassification interval
                lo = max(prev, start)
                frac = (t - lo).days / span
                tot += (series[t] - series[prev]) * frac
                days += (t - lo).days
        prev = t
    if days <= 0:
        return None
    return tot / days


def central_rho(cases, deaths, anchor, P):
    """Weighted mean of trailing-window reported deaths-per-case ratios."""
    num = den = 0.0
    for W, w in P["RHO_WINDOW_WEIGHTS"]:
        p0 = anchor - timedelta(days=W)
        if p0 not in cases or p0 not in deaths:
            cand = [t for t in cases if t <= p0 and t in deaths]
            if not cand:
                continue
            p0 = max(cand)
        dc = cases[anchor] - cases[p0]
        dd = deaths[anchor] - deaths[p0]
        if dc > 0:
            num += w * dd / dc
            den += w
    return ((num / den) if den else P["RHO0_FALLBACK"]) * P["RHO_ADJ"]


def central(cases, anchor, P):
    """Return (L0, r0): reported confirmed cases per day at the anchor, and the
    central daily log-growth rate."""
    num = den = 0.0
    for W, w in P["GROWTH_WINDOW_WEIGHTS"]:
        f = qp_fit(cases, anchor, W)
        if f is None:
            continue
        num += w * f[1]
        den += w
    r_fit = num / den if den else 0.0
    r0 = (1.0 - P["GROWTH_PERSISTENCE_WEIGHT"]) * r_fit
    num = den = 0.0
    for W, w in P["LEVEL_WINDOW_WEIGHTS"]:
        m = trailing_rate(cases, anchor, W)
        if m is None or m <= 0:
            continue
        num += w * m * math.exp(r0 * W / 2.0)   # re-centre midpoint -> anchor
        den += w
    L0 = num / den if den else 1.0
    return L0, r0


# =========================================================================
# Simulation
# =========================================================================
def _poisson(rng, lam):
    if lam <= 0:
        return 0
    if lam > 30.0:
        v = rng.normalvariate(lam, math.sqrt(lam))
        return int(v + 0.5) if v > 0 else 0
    L = math.exp(-lam)
    k, p = 0, 1.0
    while True:
        p *= rng.random()
        if p <= L:
            return k
        k += 1


def _nb(rng, mean, k):
    """Negative binomial with the given mean and dispersion k (var = m + m^2/k),
    drawn as a gamma-Poisson mixture."""
    if mean <= 0:
        return 0
    return _poisson(rng, rng.gammavariate(k, mean / k))


def simulate(cases, deaths, anchor, horizons, P, ndraws=None, seed=None):
    """Joint predictive distribution over the four reported increments.
    Returns (new_cases, new_deaths, cum_cases, cum_deaths) as lists of
    per-horizon sample lists, plus the central (L0, r0)."""
    ndraws = ndraws or P["NDRAWS"]
    rng = random.Random(seed if seed is not None else P["SEED"])
    anchor_c = cases[max(t for t in cases if t <= anchor)]
    anchor_d = deaths[max(t for t in deaths if t <= anchor)]
    L0, r0 = central(cases, anchor, P)

    H = max((h - anchor).days for h in horizons)
    # window day-index ranges (1-based days after the anchor)
    wins, prev = [], 0
    for h in horizons:
        k = (h - anchor).days
        wins.append((prev + 1, k))
        prev = k
    nwin = len(wins)
    lag = P["DEATH_LAG_DAYS"]
    damp = P["DAMP"]
    tdf = P["GROWTH_T_DF"]
    # Student-t scaling: a normal divided by sqrt(chi2_df/df)
    gsd, rw, lsd, wsh = (P["GROWTH_SD"], P["RW_SD"], P["LEVEL_LOGSD"],
                         P["WIN_SHOCK_SD"])
    rsd = P["REGIME_SHIFT_SD"]
    kc = P["K_DAY_CASES"]
    kd = P["K_DAY_DEATHS"]
    share = P["DEATH_CASE_NOISE_SHARE"]
    rho0 = central_rho(cases, deaths, anchor, P)
    rbeta, rbts, reps = (P["RHO_BETA"], P["RHO_BETA_T_SCALE"], P["RHO_EPS_SD"])
    rlo, rhi = P["RHO_CLIP"]
    dhaz = P["DUMP_HAZARD_PER_DAY"]
    p_dump_win = [1.0 - (1.0 - dhaz) ** (b - a + 1) for a, b in wins]

    nc = [[] for _ in range(nwin)]
    nd = [[] for _ in range(nwin)]
    cc = [[] for _ in range(nwin)]
    cd = [[] for _ in range(nwin)]

    # pre-compute damping factor per day: r_eff(t) = r * damp^((t-1)/7)
    dampf = [damp ** ((t - 1) / 7.0) for t in range(1, H + 1)]

    for _ in range(ndraws):
        # --- persistent per-path factors --------------------------------
        lv = math.exp(rng.gauss(0.0, lsd) - 0.5 * lsd * lsd)
        reg = math.exp(rng.gauss(0.0, rsd) - 0.5 * rsd * rsd)
        # Student-t(tdf) draws: z / sqrt(chi2_tdf/tdf), chi2_tdf/tdf ~ Gamma(tdf/2, 2/tdf)
        chi = rng.gammavariate(tdf / 2.0, 2.0 / tdf)
        r = r0 + gsd * rng.gauss(0, 1) / math.sqrt(max(chi, 1e-9))
        chi2 = rng.gammavariate(tdf / 2.0, 2.0 / tdf)
        rho_slope = rbeta + rbts * rng.gauss(0, 1) / math.sqrt(max(chi2, 1e-9))

        # --- daily mean intensity path ----------------------------------
        mu = [0.0] * (H + 1)
        logm = math.log(L0 * lv)
        w = 0.0
        for t in range(1, H + 1):
            logm += r * dampf[t - 1]
            w += rng.gauss(0.0, rw)
            mu[t] = math.exp(logm + w - 0.5 * rw * rw * t)
        mu0 = L0 * lv   # day 0 intensity, used by the lagged death window

        def mu_at(t):
            return mu0 if t <= 0 else mu[t]

        # --- window by window --------------------------------------------
        cum_c, cum_d = anchor_c, anchor_d
        for i, (a, b) in enumerate(wins):
            n = b - a + 1
            S = sum(mu[t] for t in range(a, b + 1))
            Slag = sum(mu_at(t - lag) for t in range(a, b + 1))
            shock = math.exp(rng.gauss(0.0, wsh) - 0.5 * wsh * wsh)
            mc = S * shock * reg
            C = _nb(rng, mc, kc * n)
            # deaths: ratio x lagged case intensity, inheriting `share` of the
            # realised case log-deviation
            wk = (a + b) / 14.0            # window midpoint in weeks
            rho = rho0 * math.exp(rho_slope * wk + rng.gauss(0.0, reps)
                                  - 0.5 * reps * reps)
            rho = min(rhi, max(rlo, rho))
            dev = (C / mc) if mc > 0 else 1.0
            dev = max(1e-3, dev) ** share
            md = rho * Slag * shock * reg * dev
            D = _nb(rng, md, kd * n)
            # bulk reclassification step
            if rng.random() < p_dump_win[i]:
                extra = P["DUMP_SIZE_MEDIAN"] * math.exp(
                    rng.gauss(0.0, P["DUMP_SIZE_LOGSD"]))
                dr = P["DUMP_DEATH_RATIO_MEDIAN"] * math.exp(
                    rng.gauss(0.0, P["DUMP_DEATH_RATIO_LOGSD"]))
                dr = min(P["DUMP_DEATH_RATIO_CLIP"][1],
                         max(P["DUMP_DEATH_RATIO_CLIP"][0], dr))
                C += int(extra)
                D += int(extra * dr)
            cum_c += C
            cum_d += D
            nc[i].append(C)
            nd[i].append(D)
            cc[i].append(cum_c)
            cd[i].append(cum_d)

    return nc, nd, cc, cd, (L0, r0)


def quantiles(sample, qs):
    s = sorted(sample)
    n = len(s)
    out = []
    for q in qs:
        x = q * (n - 1)
        lo = int(math.floor(x))
        hi = min(n - 1, lo + 1)
        f = x - lo
        out.append(s[lo] * (1 - f) + s[hi] * f)
    return out


# =========================================================================
# Main
# =========================================================================
def main():
    cases, deaths = load_series()
    anchor, anchor_c, anchor_d = derive_anchor(cases, deaths)
    horizons = next_sundays(FORECAST_DATE, 4)
    print(f"anchor {anchor}  cases {anchor_c}  deaths {anchor_d}")
    print("horizons:", [(str(h), (h - anchor).days) for h in horizons])

    nc, nd, cc, cd, (L0, r0) = simulate(cases, deaths, anchor, horizons, P)
    rho_hat = central_rho(cases, deaths, anchor, P)
    print(f"central L0 = {L0:.3f} cases/day at anchor, "
          f"r0 = {r0:+.5f}/day (weekly x{math.exp(7*r0):.4f}), rho = {rho_hat:.4f}")

    qs = [q for _, q in QLEVELS]
    rows = []
    newq = {"cases": [], "deaths": []}
    for i, h in enumerate(horizons):
        newq["cases"].append([int(round(v)) for v in quantiles(nc[i], qs)])
        newq["deaths"].append([int(round(v)) for v in quantiles(nd[i], qs)])

    cumq = {"cases": [], "deaths": []}
    for i, h in enumerate(horizons):
        cumq["cases"].append([int(round(v)) for v in quantiles(cc[i], qs)])
        cumq["deaths"].append([int(round(v)) for v in quantiles(cd[i], qs)])

    # Enforce the exact +1 identity cumulative = anchor + new at every quantile
    # (it holds on every path; rounding/interpolation can break it by 1).
    for m, a in (("cases", anchor_c), ("deaths", anchor_d)):
        cumq[m][0] = [a + v for v in newq[m][0]]

    # Monotone repairs (ordering is guaranteed by construction; this is a
    # belt-and-braces pass against rounding ties).
    def fix_asc(v):
        out = list(v)
        for j in range(1, len(out)):
            if out[j] < out[j - 1]:
                out[j] = out[j - 1]
        return [max(0, x) for x in out]

    for m in ("cases", "deaths"):
        for i in range(4):
            newq[m][i] = fix_asc(newq[m][i])
            cumq[m][i] = fix_asc(cumq[m][i])
        a = anchor_c if m == "cases" else anchor_d
        for i in range(4):
            for j in range(len(qs)):
                cumq[m][i][j] = max(cumq[m][i][j], a)
                if i > 0:
                    cumq[m][i][j] = max(cumq[m][i][j], cumq[m][i - 1][j])

    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            src = newq if typ == "new" else cumq
            for i, h in enumerate(horizons):
                rows.append([str(FORECAST_DATE), str(anchor), (h - anchor).days,
                             COUNTRY, metric, typ, f"+{i+1}", str(h)]
                            + src[metric][i])

    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="") as f:
        wri = csv.writer(f)
        wri.writerow(HEADER)
        for r in rows:
            wri.writerow(r)
    print(f"wrote {OUT_CSV} ({len(rows)} data rows)")

    rec = {
        "forecast_date": str(FORECAST_DATE),
        "cutoff": str(CUTOFF) + "T01:00Z",
        "anchor_date": str(anchor),
        "anchor_cases": anchor_c,
        "anchor_deaths": anchor_d,
        "horizons": [{"h": f"+{i+1}", "date": str(h),
                      "days_from_anchor": (h - anchor).days}
                     for i, h in enumerate(horizons)],
        "central_level_cases_per_day": L0,
        "central_growth_per_day": r0,
        "central_growth_weekly_factor": math.exp(7 * r0),
        "central_rho": central_rho(cases, deaths, anchor, P),
        "qp_fits": {str(W): list(qp_fit(cases, anchor, W))
                    for W, _ in P["GROWTH_WINDOW_WEIGHTS"]},
        "trailing_rates": {str(W): trailing_rate(cases, anchor, W)
                           for W in (7, 10, 14, 21, 28)},
        "params": {k: (v if not isinstance(v, tuple) else list(v))
                   for k, v in P.items()},
        "medians": {
            "new_cases": [newq["cases"][i][9] for i in range(4)],
            "new_deaths": [newq["deaths"][i][9] for i in range(4)],
            "cum_cases": [cumq["cases"][i][9] for i in range(4)],
            "cum_deaths": [cumq["deaths"][i][9] for i in range(4)],
        },
    }
    with open(RUN_JSON, "w") as f:
        json.dump(rec, f, indent=2, default=str)
    print(json.dumps(rec["medians"], indent=2))


if __name__ == "__main__":
    main()
