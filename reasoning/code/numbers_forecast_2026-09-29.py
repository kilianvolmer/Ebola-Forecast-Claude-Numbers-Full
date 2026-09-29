#!/usr/bin/env python3
"""
DRC reported-confirmed CASE and DEATH count forecast, forecast_date 2026-09-29.
2026 Bundibugyo virus disease (BVD) outbreak.

Target
------
The two national reported series
    national_cumulative_confirmed_cases
    national_cumulative_confirmed_deaths
as they will stand in the DRC national reporting feed on each of the next four
Sundays (2026-10-04, -10-11, -10-18, -10-25), plus the reported increments over
the intervening windows.

Scope / safety
--------------
This forecasts REPORTED population-level counts only. It is not a forecast of
curve-shape change, of cross-border spillover, or of true burden net of
under-ascertainment. It contains no clinical, laboratory or other operational
biological content of any kind: the only inputs are aggregate reported counts
and published population-level epidemiological commentary.

Sole source of current-outbreak figures
---------------------------------------
    data/processed/DRC_numerical_data_daily.csv          (in-repo)
Everything that enters the model as a LEVEL, RATIO or DAY-OF-WEEK pattern is
derived from that file in code below. Everything that is a JUDGMENT is a named
entry in the PARAMS block, with the evidence it rests on written next to it.

Web inputs used only as qualitative/structural context (cited in the reasoning
document, never as a count):
  * WHO Disease Outbreak News 2026-DON618, published 2026-09-25 (data to
    2026-09-23): 7890 confirmed cases / 3799 deaths -- identical to the in-repo
    row for 2026-09-23, so no source disagreement. 63 health zones / 7
    provinces; Ituri and North Kivu both past peak; Haut-Uele below its
    late-August peak; renewed Tshopo transmission; new zones Bulu (Sud Ubangi)
    and Dungu (Haut-Uele); 7-day moving average shows "resurgence in early
    September followed by a decline over the most recent reporting days";
    83.4% of contacts monitored; conflict/insecurity still degrade surveillance.
    https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618
  * medRxiv 10.64898/2026.07.28.26359159v1 (rolling-origin evaluation of
    short-term forecast models for THIS outbreak, preprint 2026-07-28): the
    naive "recent seven-increment" baseline had the best point accuracy; the
    saturating Gompertz model was excluded for poor calibration (80% coverage
    25.9-34.1% for cases, 0-23.5% for deaths); un-recalibrated Bayesian 80%
    coverage was 66.7% (7 d) and 41.0% (14 d) before empirical widening; the
    authors recommend 21- rather than 28-day operational horizons.
    -> read as: do NOT impose a saturating decline, and widen intervals.

Outputs
-------
    forecasts/numbers/2026-09-29_full.csv        (16 data rows, decile header)
    reasoning/code/_numbers_run_2026-09-29.json  (machine-readable run record)
and a diagnostics dump on stdout that the reasoning document quotes.
"""
import csv
import json
import math
import os
import random
from datetime import date, timedelta

# --------------------------------------------------------------------------
# Paths / framing (pipeline runtime contract)
# --------------------------------------------------------------------------
REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
SERIES = os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")
OUT_CSV = os.path.join(REPO, "forecasts/numbers/2026-09-29_full.csv")
RUN_JSON = os.path.join(REPO, "reasoning/code/_numbers_run_2026-09-29.json")

FORECAST_DATE = date(2026, 9, 29)   # pipeline forecast_date (UTC)
CUTOFF = date(2026, 9, 29)          # information cutoff 2026-09-29T01:00Z
COUNTRY = "DRC"

# The single bulk-reclassification ("backlog dump") step in the whole 128-day
# record, confirmed by the outlier scan in numbers_diag_2026-09-29.py section L:
# 2026-07-22 posted +369 cases / +236 deaths against a local median of ~77/day.
# It stays in the anchor (the anchor is the reported figure) but is excluded
# from every growth, level and ratio estimate.
DUMP_DATE = date(2026, 7, 22)

# ==========================================================================
# PARAMS -- every judgment call, named, with the evidence it rests on.
# ==========================================================================
P = {}

# ---------------------------------------------------------------- level ---
# LEVEL_ESTIMATORS: the current daily reported-case rate at the anchor is the
# unweighted mean of four estimators, all computed in code from the series:
#   (a) the exact anchor week 2026-09-19 -> 2026-09-26 mean (395/7 = 56.43/d);
#   (b,c,d) interval-censored quasi-Poisson log-linear fits over the trailing
#       14 / 21 / 28 days, evaluated at the anchor day (55.72 / 53.88 / 58.48).
# Mean = 56.13/day. These four are the RESPONSIVE estimators; the slower 6- and
# 7-week log-linear regressions fit ~441-443/week at the anchor (12% higher)
# because a single exponential through the August plateau lags a turning point.
# The central estimate follows the responsive set; LEVEL_LOGSD below places the
# slow estimators at about +1 sigma rather than discarding them.
P["LEVEL_QP_WINDOWS"] = [14, 21, 28]
P["LEVEL_WEEK_DAYS"] = 7
# LEVEL_LOGSD: spread of the six level estimators listed above is ~6.1%
# relative; the pure sampling error of a trend level fitted on ~4 effective
# weekly observations with weekly residual log-sd 0.105 is ~0.052. 0.075 covers
# both and lets the slow-estimator level (+12%) sit near +1.6 sigma.
P["LEVEL_LOGSD"] = 0.075

# --------------------------------------------------------------- growth ---
# Five regimes over the daily log-growth rate r of reported cases. Each is tied
# to a specific table in numbers_diag_2026-09-29.py (diag F = quasi-Poisson
# daily fits, diag E = log-linear weekly-total regressions) or to a specific
# published population-level statement. Draws are Normal(m, s) scaled by a
# Student-t(REGIME_T_DF) for fat tails.
#
#  short_window_decline  the 17/21/24-day quasi-Poisson fits read -0.0269 /
#                        -0.0246 / -0.0229 per day (t = -2.71/-3.63/-4.46) and
#                        the 4-week weekly-total regression reads -0.1296/wk
#                        (t = -2.92). This is the most recent information and
#                        also the noisiest.
#  medium_window_decline the 28-day fit -0.0152/day (t = -3.39), i.e. -10.1%/wk.
#  shallow_tail          the 35/42/49/56-day fits (-0.0084 ... -0.0053/day) and
#                        the 6/7/8-week weekly regressions (-0.060/-0.062/
#                        -0.044 per week). Structurally supported: the epicentre
#                        (Ituri) is now only ~56% of recent incidence
#                        (868 of 1548 new confirmed cases in the 21 days to
#                        2026-09-23, DON618 vs the in-repo series), and new
#                        zones keep appearing (Bulu, Dungu, renewed Tshopo), so
#                        the national decline should slow as the epicentre's
#                        share falls.
#  rapid_control         all three major foci are simultaneously past peak and
#                        83.4% of contacts are being monitored (DON618); this is
#                        the shape a multi-focus EVD epidemic takes when chains
#                        break together. Corroborated in-repo by the suspected-
#                        cases-in-isolation stock falling 885 (09-22) ->
#                        453/446/474 (09-23..25).
#  rebound               low weeks have reverted before in this very series
#                        (527 -> 563 -> 596 on the Saturday grid), DON618 itself
#                        records a "resurgence in early September", and the
#                        2026-08-11 round of this task lost 40-46% by imposing a
#                        decline that did not arrive.
P["REGIMES"] = [
    # name,                weight,  mean r/day,  sd r/day
    ("short_window_decline", 0.32, -0.0245, 0.0065),
    ("medium_window_decline", 0.30, -0.0150, 0.0060),
    ("shallow_tail", 0.16, -0.0040, 0.0055),
    ("rapid_control", 0.12, -0.0400, 0.0090),
    ("rebound", 0.10, +0.0120, 0.0100),
]
P["REGIME_T_DF"] = 5
# DAMP: damped-trend persistence per week (Gardner & McKenzie). A growth rate
# identified from 2-4 weekly observations is damped toward zero rather than
# projected flat-out. 0.90/week. This damps the rebound regime too, so it is
# symmetric. It is deliberately NOT a saturating curve: the rolling-origin
# evaluation for this outbreak excluded the saturating Gompertz model for poor
# calibration, so deceleration is applied to the RATE, not imposed on the level.
P["DAMP"] = 0.90
# RW_SD: daily innovation sd of a random walk on log mu -- correlated process
# and reporting drift the five-regime mixture does not capture. Its variance
# grows with horizon (0.016*sqrt(k)), which is what makes +3/+4 wider than +2.
P["RW_SD"] = 0.016
# REGIME_SHIFT_SD: one multiplicative log-normal factor per path, common to all
# four windows and to both metrics: a persistent step change in reporting or
# ascertainment regime (surveillance scale-up/down, access or funding change).
# This is the structural error that makes real forecasts miss more often than
# their purely statistical intervals imply -- the rolling-origin evaluation of
# this outbreak found nominal 80% intervals covering only 41-67%.
P["REGIME_SHIFT_SD"] = 0.060

# ---------------------------------------------------- observation noise ---
# Decomposition, from the series (diag C/H/J):
#   weekly reported-case totals scatter about a fitted exponential with log-sd
#     0.1063 (diag J);  pure Poisson at 395/week would give only 1/sqrt(395) =
#     0.050;
#   BUT the weekly deaths/cases ratio has cv 0.063 (L=0) / 0.085 (L=1), and
#     independent Poisson noise on both alone would already give
#     sqrt(1/395 + 1/202) = 0.0865.
#   => the extra-Poisson weekly dispersion is almost entirely SHARED between
#      cases and deaths -- a common weekly reporting-intensity factor, not
#      independent counting noise.
# So: near-Poisson counting noise on each series, plus one shared weekly
# reporting shock. sqrt(0.1063^2 - 0.050^2) = 0.094 -> 0.090 adopted.
P["WIN_SHOCK_SD"] = 0.090          # shared by cases and deaths within a window
P["K_DAY"] = 250.0                 # daily NB dispersion, cases (near-Poisson)
P["K_DAY_DEATHS"] = 250.0          # daily NB dispersion, deaths (near-Poisson)
P["DOW_FIT_DAYS"] = 42             # day-of-week estimated on 6 obs per weekday
P["DOW_SHRINK"] = 0.50             # ... so shrunk 50% toward 1, then renormalised

# ----------------------------------- bulk reclassification ("dump") risk ---
# One event in 128 recorded days = 0.0078/day; 66 dump-free days since, and the
# suspected-case pipeline is shrinking (isolation stock roughly halved in the
# last reported days), so the hazard is discounted to 0.005/day. Kept because
# the target is REPORTED counts and the last (52-day-stale) reading of
# suspected cases under investigation was ~14,700.
P["DUMP_HAZARD_PER_DAY"] = 0.005
P["DUMP_SIZE_MEDIAN"] = 250.0      # observed 2026-07-22 excess was ~+296 cases
P["DUMP_SIZE_LOGSD"] = 0.55        # one observation cannot identify a spread
P["DUMP_DEATH_RATIO_MEDIAN"] = 0.60   # observed within-step ratio 236/369 = 0.640
P["DUMP_DEATH_RATIO_LOGSD"] = 0.20
P["DUMP_DEATH_RATIO_CLIP"] = (0.20, 0.90)

# --------------------------------------------------------------- deaths ---
# DEATH_LAG_DAYS: matched-window scan (diag H) gives weekly deaths/cases ratio
# cv = 0.063 (L=0), 0.085 (L=1), 0.084 (L=2), 0.078 (L=3), degrading after.
# L=1 is adopted: the shortest lag that is epidemiologically coherent (a death
# is posted no earlier than the case it belongs to) without knife-edging on the
# single best in-sample number from six windows. The choice moves the +1 death
# median by under 2%.
P["DEATH_LAG_DAYS"] = 1
# RHO0: weekly reported new deaths per reported new case at the anchor.
# Routes: 11-window linear regression fits 0.4918 at the anchor week; the last
# six contemporaneous windows mean 0.5043; the anchor week itself is 0.5114
# (202/395). 0.500 adopted, between them.
P["RHO0"] = 0.500
# RHO_BETA: relative drift of that ratio per week. The fitted absolute slope is
# -0.00530/wk on a base of 0.4918, i.e. -1.08% relative/wk, but t = -1.54 (not
# significant) and the newest week bounced UP (0.4746 -> 0.5114). Roughly half
# the fitted relative slope is carried, with a fat-tailed slope uncertainty that
# spans both signs (later-stage case-finding can skew either way).
P["RHO_BETA"] = -0.006
P["RHO_BETA_T_SCALE"] = 0.020
# RHO_EPS_SD: residual per-window log noise on the ratio ON TOP of the
# near-Poisson counting noise already present in both series. Poisson-only
# would give a D/C cv of 0.0865 against an observed 0.085 (L=1), so only a
# small residual term is warranted.
P["RHO_EPS_SD"] = 0.030
P["RHO_CLIP"] = (0.25, 0.80)
# DEATH_SHOCK_SHARE: fraction of the shared weekly reporting shock that also
# moves reported deaths. 1.0 (fully shared) is what the tight observed D/C cv
# implies; 0.85 is used so the ratio is not mechanically rigid.
P["DEATH_SHOCK_SHARE"] = 0.85

# ----------------------------------------------------------- simulation ---
P["NDRAWS"] = 120000
P["SEED"] = 20260929

QLEVELS = [
    ("lo90", 0.05), ("lo80", 0.10), ("lo70", 0.15), ("lo60", 0.20),
    ("lo50", 0.25), ("lo40", 0.30), ("lo30", 0.35), ("lo20", 0.40),
    ("lo10", 0.45), ("median", 0.50), ("hi10", 0.55), ("hi20", 0.60),
    ("hi30", 0.65), ("hi40", 0.70), ("hi50", 0.75), ("hi60", 0.80),
    ("hi70", 0.85), ("hi80", 0.90), ("hi90", 0.95),
]
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country",
          "metric", "type", "horizon", "horizon_date"] + [n for n, _ in QLEVELS]


# --------------------------------------------------------------------------
# Data
# --------------------------------------------------------------------------
def d(s):
    y, m, dd = s.split("-")
    return date(int(y), int(m), int(dd))


def load_series():
    cases, deaths = {}, {}
    with open(SERIES) as f:
        for r in csv.DictReader(f):
            if r["nom"].strip() != COUNTRY:
                continue
            dt = d(r["date"])
            if dt > CUTOFF:
                continue
            c = r["national_cumulative_confirmed_cases"].strip()
            k = r["national_cumulative_confirmed_deaths"].strip()
            if c:
                cases[dt] = int(c)
            if k:
                deaths[dt] = int(k)
    return cases, deaths


def derive_anchor(cases, deaths):
    """anchor_date = latest date <= cutoff reporting EITHER cumulative series;
    anchor = each metric's latest reported cumulative value on or before it."""
    ad = max(set(cases) | set(deaths))
    ac = cases[max(t for t in cases if t <= ad)]
    dv = deaths[max(t for t in deaths if t <= ad)]
    return ad, ac, dv


def next_sundays(fd, n=4):
    """The first n Sundays strictly after fd."""
    out, t = [], fd + timedelta(days=1)
    while len(out) < n:
        if t.weekday() == 6:
            out.append(t)
            t += timedelta(days=7)
        else:
            t += timedelta(days=1)
    return out


def qp_fit(series, anchor, W):
    """Interval-censored quasi-Poisson log-linear fit of daily increments over
    the W days ending at `anchor`; time measured in days relative to `anchor`.
    Multi-day ledger gaps are spread over their own days; the dump step is
    dropped. Returns (mu at the anchor day, r per day, n obs, dispersion phi,
    se(r))."""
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
    for _ in range(300):
        g = [0.0, 0.0]
        H = [[0.0, 0.0], [0.0, 0.0]]
        for offs, y in obs:
            mu = sum(math.exp(a + r * k) for k in offs)
            da = mu
            dr = sum(k * math.exp(a + r * k) for k in offs)
            g[0] += y * da / mu - da
            g[1] += y * dr / mu - dr
            H[0][0] += -da
            H[0][1] += -dr
            H[1][0] += -dr
            H[1][1] += -sum(k * k * math.exp(a + r * k) for k in offs)
        det = H[0][0] * H[1][1] - H[0][1] * H[1][0]
        if abs(det) < 1e-14:
            break
        da_ = -(H[1][1] * g[0] - H[0][1] * g[1]) / det
        dr_ = -(-H[1][0] * g[0] + H[0][0] * g[1]) / det
        a += da_
        r += dr_
        if abs(da_) < 1e-12 and abs(dr_) < 1e-12:
            break
    chi2 = 0.0
    for offs, y in obs:
        mu = sum(math.exp(a + r * k) for k in offs)
        chi2 += (y - mu) ** 2 / mu
    phi = chi2 / max(1, len(obs) - 2)
    I = [[0.0, 0.0], [0.0, 0.0]]
    for offs, _y in obs:
        I[0][0] += sum(math.exp(a + r * k) for k in offs)
        I[0][1] += sum(k * math.exp(a + r * k) for k in offs)
        I[1][1] += sum(k * k * math.exp(a + r * k) for k in offs)
    I[1][0] = I[0][1]
    det = I[0][0] * I[1][1] - I[0][1] * I[1][0]
    se = math.sqrt(max(I[0][0] / det * phi, 0.0)) if det else float("nan")
    return math.exp(a), r, len(obs), phi, se


def derive_level(cases, anchor):
    """Central daily reported-case rate at the anchor: unweighted mean of the
    exact anchor-week mean and the QP fits over LEVEL_QP_WINDOWS."""
    parts = {}
    w = P["LEVEL_WEEK_DAYS"]
    parts["anchor_week"] = (cases[anchor] - cases[anchor - timedelta(days=w)]) / w
    for W in P["LEVEL_QP_WINDOWS"]:
        f = qp_fit(cases, anchor, W)
        parts["qp%d" % W] = f[0]
    lvl = sum(parts.values()) / len(parts)
    return lvl, parts


def derive_dow(cases, anchor):
    """Shrunk, renormalised weekday multipliers from the last DOW_FIT_DAYS
    single-day steps (dump step excluded)."""
    ts = sorted(cases)
    steps = []
    for i in range(1, len(ts)):
        t, p = ts[i], ts[i - 1]
        if (t - p).days != 1 or t == DUMP_DATE:
            continue
        if not (anchor - timedelta(days=P["DOW_FIT_DAYS"]) < t <= anchor):
            continue
        steps.append((t, cases[t] - cases[p]))
    gm = sum(s for _, s in steps) / len(steps)
    by = {}
    for t, s in steps:
        by.setdefault(t.weekday(), []).append(s)
    raw = {w: (sum(by[w]) / len(by[w]) / gm if by.get(w) else 1.0) for w in range(7)}
    sh = {w: 1.0 + (1.0 - P["DOW_SHRINK"]) * (raw[w] - 1.0) for w in range(7)}
    m = sum(sh.values()) / 7.0
    return {w: sh[w] / m for w in range(7)}, raw, len(steps)


def derive_rho_diag(cases, deaths, anchor):
    """Observed contemporaneous weekly deaths/cases ratios on the anchor grid."""
    out = []
    for k in range(11, 0, -1):
        t1 = anchor - timedelta(days=7 * (k - 1))
        t0 = t1 - timedelta(days=7)
        if t1 in cases and t0 in cases and t1 in deaths and t0 in deaths:
            c = cases[t1] - cases[t0]
            dd_ = deaths[t1] - deaths[t0]
            if c > 0:
                out.append((t1, c, dd_, dd_ / c))
    return out


# --------------------------------------------------------------------------
# RNG helpers (pure Python, reproducible, no third-party dependency)
# --------------------------------------------------------------------------
class RNG:
    def __init__(self, seed):
        self.r = random.Random(seed)

    def norm(self):
        return self.r.gauss(0.0, 1.0)

    def t(self, df):
        return self.r.gauss(0.0, 1.0) / math.sqrt(self.r.gammavariate(df / 2.0, 2.0) / df)

    def poisson(self, lam):
        if lam <= 0:
            return 0
        if lam < 25.0:
            L, k, p = math.exp(-lam), 0, 1.0
            while True:
                p *= self.r.random()
                if p <= L:
                    return k
                k += 1
        return max(0, int(round(self.r.gauss(lam, math.sqrt(lam)))))

    def negbin(self, mu, k):
        """NB with mean mu, variance mu + mu^2/k, as a Gamma-Poisson mixture."""
        if mu <= 0:
            return 0
        return self.poisson(self.r.gammavariate(k, mu / k))


def quantile(sorted_vals, q):
    n = len(sorted_vals)
    if n == 1:
        return float(sorted_vals[0])
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, n - 1)
    f = pos - lo
    return sorted_vals[lo] * (1 - f) + sorted_vals[hi] * f


# --------------------------------------------------------------------------
# Simulation
# --------------------------------------------------------------------------
def simulate(anchor, horizons, dow, lvl0):
    """Joint predictive distribution over the four reported-increment windows
    for cases and deaths. One path = one coherent trajectory; `new` and
    `cumulative` are read off the SAME paths, so cumulative = anchor + the sum
    of that path's increments by construction."""
    rng = RNG(P["SEED"])
    H = len(horizons)
    ndays = (horizons[-1] - anchor).days          # 29
    bounds, prev = [], 0
    for hd in horizons:
        k = (hd - anchor).days
        bounds.append((prev + 1, k))
        prev = k

    # damped cumulative-time weights: drift at day k is r * S(k),
    # S(k) = sum_{j=1..k} DAMP^((j-1)/7)
    q = P["DAMP"] ** (1.0 / 7.0)
    S = [0.0] * (ndays + 1)
    acc = 0.0
    for k in range(1, ndays + 1):
        acc += q ** (k - 1)
        S[k] = acc

    dow_k = [dow[(anchor + timedelta(days=k)).weekday()] for k in range(0, ndays + 1)]

    wts = [w for _, w, _, _ in P["REGIMES"]]
    assert abs(sum(wts) - 1.0) < 1e-9, "regime weights must sum to 1"
    cum_w, s = [], 0.0
    for w in wts:
        s += w
        cum_w.append(s)
    cum_w[-1] = 1.0

    L = P["DEATH_LAG_DAYS"]
    kday, kdayD = P["K_DAY"], P["K_DAY_DEATHS"]
    rlo, rhi = P["RHO_CLIP"]
    dlo, dhi = P["DUMP_DEATH_RATIO_CLIP"]
    shock_share = P["DEATH_SHOCK_SHARE"]
    n = P["NDRAWS"]

    new_c = [[0] * H for _ in range(n)]
    new_d = [[0] * H for _ in range(n)]

    for i in range(n):
        # ---- persistent multiplicative factors -------------------------
        lvl = lvl0 * math.exp(P["LEVEL_LOGSD"] * rng.norm()
                              + P["REGIME_SHIFT_SD"] * rng.norm())
        # ---- growth regime --------------------------------------------
        u = rng.r.random()
        gi = 0
        while u > cum_w[gi]:
            gi += 1
        _, _, m, sd = P["REGIMES"][gi]
        r = m + sd * rng.t(P["REGIME_T_DF"])
        # ---- latent daily mean path (index 0 = the anchor day itself) --
        mu = [0.0] * (ndays + 1)
        mu[0] = lvl * dow_k[0]
        rw = 0.0
        for k in range(1, ndays + 1):
            rw += P["RW_SD"] * rng.norm()
            mu[k] = lvl * math.exp(r * S[k] + rw) * dow_k[k]
        # ---- bulk reclassification events ------------------------------
        dump_c = [0] * (H)
        dump_d = [0] * (H)
        nev = rng.poisson(P["DUMP_HAZARD_PER_DAY"] * ndays)
        for _ in range(nev):
            day = rng.r.randint(1, ndays)
            wi = 0
            for j, (a, b) in enumerate(bounds):
                if a <= day <= b:
                    wi = j
                    break
            sz = int(round(P["DUMP_SIZE_MEDIAN"]
                           * math.exp(P["DUMP_SIZE_LOGSD"] * rng.norm())))
            rt = P["DUMP_DEATH_RATIO_MEDIAN"] * math.exp(
                P["DUMP_DEATH_RATIO_LOGSD"] * rng.norm())
            rt = min(max(rt, dlo), dhi)
            dump_c[wi] += sz
            dump_d[wi] += int(round(sz * rt))
        # ---- windows ----------------------------------------------------
        beta = P["RHO_BETA"] + P["RHO_BETA_T_SCALE"] * rng.t(P["REGIME_T_DF"])
        for w, (a, b) in enumerate(bounds):
            shock = math.exp(P["WIN_SHOCK_SD"] * rng.norm())
            # cases: window NB whose dispersion is the exact aggregate of
            # independent daily NB(mu_k, kday) draws
            s1 = sum(mu[a:b + 1])
            s2 = sum(x * x for x in mu[a:b + 1])
            M = s1 * shock
            K = M * M * kday / (s2 * shock * shock) if s2 > 0 else 1e9
            new_c[i][w] = rng.negbin(M, K) + dump_c[w]
            # deaths: same structure off the LAGGED latent case means
            lo_k, hi_k = max(0, a - L), max(0, b - L)
            rho = P["RHO0"] * math.exp(beta * (w + 1) + P["RHO_EPS_SD"] * rng.norm())
            rho = min(max(rho, rlo), rhi)
            shockD = shock ** shock_share
            t1 = sum(mu[lo_k:hi_k + 1])
            t2 = sum(x * x for x in mu[lo_k:hi_k + 1])
            Md = rho * t1 * shockD
            Kd = (Md * Md * kdayD / (rho * rho * t2 * shockD * shockD)) if t2 > 0 else 1e9
            new_d[i][w] = rng.negbin(Md, Kd) + dump_d[w]

    return new_c, new_d


def marginals(new_c, new_d, anchor_cases, anchor_deaths):
    """Marginal quantile columns, read off the SAME joint sample."""
    H = len(new_c[0])
    out = {}
    for metric, arr, anc in (("cases", new_c, anchor_cases),
                             ("deaths", new_d, anchor_deaths)):
        for h in range(H):
            out[(metric, "new", h)] = sorted(p[h] for p in arr)
        run = [0] * len(arr)
        for h in range(H):
            for i, p in enumerate(arr):
                run[i] += p[h]
            out[(metric, "cumulative", h)] = sorted(anc + v for v in run)
    return out


# --------------------------------------------------------------------------
def main():
    cases, deaths = load_series()
    anchor, anchor_cases, anchor_deaths = derive_anchor(cases, deaths)
    horizons = next_sundays(FORECAST_DATE, 4)
    dow, raw_dow, nsteps = derive_dow(cases, anchor)
    lvl0, lvl_parts = derive_level(cases, anchor)

    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    print("=" * 78)
    print("FRAMING")
    print("=" * 78)
    print(f"  forecast_date {FORECAST_DATE} ({FORECAST_DATE.strftime('%A')})   "
          f"cutoff {CUTOFF}T01:00Z")
    print(f"  anchor_date   {anchor} ({anchor.strftime('%A')})   "
          f"cases {anchor_cases}  deaths {anchor_deaths}  "
          f"naive cumulative CFR {anchor_deaths/anchor_cases:.4f}")
    for i, hd in enumerate(horizons):
        print(f"  +{i+1}  {hd} ({hd.strftime('%A')})  days_from_anchor "
              f"{(hd-anchor).days}")

    print("\n" + "=" * 78)
    print("DERIVED INPUTS (from the in-repo series, in code)")
    print("=" * 78)
    print("  level estimators (daily reported cases at the anchor):")
    for k, v in lvl_parts.items():
        print(f"     {k:14s} {v:7.3f}/day  ({7*v:6.1f}/week)")
    print(f"     MEAN           {lvl0:7.3f}/day  ({7*lvl0:6.1f}/week)"
          f"   LEVEL_LOGSD {P['LEVEL_LOGSD']}")
    print(f"  day-of-week from {nsteps} single-day steps:")
    print("     raw    " + "  ".join(f"{names[w]} {raw_dow[w]:.3f}" for w in range(7)))
    print("     shrunk " + "  ".join(f"{names[w]} {dow[w]:.3f}" for w in range(7)))
    w1days = (horizons[0] - anchor).days
    w1 = sum(dow[(anchor + timedelta(days=k)).weekday()] for k in range(1, w1days + 1))
    print(f"     +1 bridging window = {w1days} calendar days, "
          f"day-of-week weight {w1:.4f} average-days")
    print("  quasi-Poisson growth fits at the anchor:")
    for lab, srs in (("cases", cases), ("deaths", deaths)):
        for W in (14, 17, 21, 24, 28, 35, 42, 49):
            f = qp_fit(srs, anchor, W)
            if f:
                mu, r, nn, phi, se = f
                print(f"     {lab:6s} W={W:2d}  mu={mu:6.2f}/d  r={r:+.5f}/d"
                      f"  ({100*(math.exp(7*r)-1):+6.1f}%/wk)  se {se:.5f}"
                      f"  t {r/se:+6.2f}  phi {phi:.2f}")
    print("  weekly deaths/cases ratio, anchor (Saturday) grid:")
    for t1, c, dd_, rr in derive_rho_diag(cases, deaths, anchor):
        print(f"     week ending {t1}  {dd_:4d}/{c:4d} = {rr:.4f}")

    mm = sum(w * m for _, w, m, _ in P["REGIMES"])
    vb = sum(w * (m - mm) ** 2 for _, w, m, _ in P["REGIMES"])
    vw = sum(w * (s ** 2) * (P["REGIME_T_DF"] / (P["REGIME_T_DF"] - 2.0))
             for _, w, _, s in P["REGIMES"])
    print("\n  growth-regime mixture:")
    for nm, w, m, s in P["REGIMES"]:
        print(f"     {nm:22s} w={w:.2f}  r={m:+.4f}/d  ({100*(math.exp(7*m)-1):+6.1f}%/wk)"
              f"  sd {s:.4f}")
    print(f"     mixture mean r = {mm:+.5f}/day = {100*(math.exp(7*mm)-1):+.2f}%/week")
    print(f"     mixture sd   r = {math.sqrt(vb+vw):.5f}/day "
          f"(between {math.sqrt(vb):.5f}, within {math.sqrt(vw):.5f})")
    print(f"     DAMP {P['DAMP']}/week  RW_SD {P['RW_SD']}/day  "
          f"REGIME_SHIFT_SD {P['REGIME_SHIFT_SD']}")

    # ---- run -----------------------------------------------------------
    new_c, new_d = simulate(anchor, horizons, dow, lvl0)
    Q = marginals(new_c, new_d, anchor_cases, anchor_deaths)

    # ---- assemble rows --------------------------------------------------
    rows, new1 = [], {}
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            for h, hd in enumerate(horizons):
                col = Q[(metric, typ, h)]
                vals = [int(round(quantile(col, p))) for _, p in QLEVELS]
                for j in range(1, len(vals)):          # ties only, after rounding
                    if vals[j] < vals[j - 1]:
                        vals[j] = vals[j - 1]
                if typ == "new" and h == 0:
                    new1[metric] = list(vals)
                if typ == "cumulative" and h == 0:
                    anc = anchor_cases if metric == "cases" else anchor_deaths
                    vals = [anc + v for v in new1[metric]]   # exact identity
                rows.append(dict(
                    forecast_date=str(FORECAST_DATE), anchor_date=str(anchor),
                    days_from_anchor=(hd - anchor).days, country=COUNTRY,
                    metric=metric, type=typ, horizon="+%d" % (h + 1),
                    horizon_date=str(hd),
                    **{nm: v for (nm, _), v in zip(QLEVELS, vals)}))

    # cumulative must be non-decreasing across horizons at each quantile
    for metric in ("cases", "deaths"):
        cr = [r for r in rows if r["metric"] == metric and r["type"] == "cumulative"]
        cr.sort(key=lambda r: r["horizon"])
        for j in range(1, len(cr)):
            for nm, _ in QLEVELS:
                if cr[j][nm] < cr[j - 1][nm]:
                    cr[j][nm] = cr[j - 1][nm]

    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEADER)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    print("\nwrote", OUT_CSV, "with", len(rows), "data rows")

    # ---- readable summary ----------------------------------------------
    print("\n" + "=" * 78)
    print("FORECAST")
    print("=" * 78)
    hdr = "  %-8s %-11s %-7s" % ("metric", "type", "level")
    for i, hd in enumerate(horizons):
        hdr += " %10s" % ("+%d %s" % (i + 1, str(hd)[5:]))
    print(hdr)
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            for lbl in ("lo90", "lo50", "median", "hi50", "hi90"):
                line = "  %-8s %-11s %-7s" % (metric, typ, lbl)
                for r in rows:
                    if r["metric"] == metric and r["type"] == typ:
                        line += " %10d" % r[lbl]
                print(line)
            print()

    # ---- implied quantities the reasoning document quotes ---------------
    med = {(r["metric"], r["type"], r["horizon"]): r["median"] for r in rows}
    wkobs = anchor_cases - cases[anchor - timedelta(days=7)]
    wkobsd = anchor_deaths - deaths[anchor - timedelta(days=7)]
    n1 = (horizons[0] - anchor).days
    wkc = [med[("cases", "new", "+1")] * 7.0 / n1] + \
          [med[("cases", "new", "+%d" % i)] for i in (2, 3, 4)]
    wkd = [med[("deaths", "new", "+1")] * 7.0 / n1] + \
          [med[("deaths", "new", "+%d" % i)] for i in (2, 3, 4)]
    print("  anchor week (%s -> %s): %d cases, %d deaths"
          % (anchor - timedelta(days=7), anchor, wkobs, wkobsd))
    print("  median weekly-equivalent new cases :",
          ["%.0f" % x for x in wkc], "  (+1 normalised %dd -> 7d)" % n1)
    print("  median weekly-equivalent new deaths:", ["%.0f" % x for x in wkd])
    prevc = wkobs
    ratios = []
    for x in wkc:
        ratios.append(x / prevc)
        prevc = x
    print("  implied week-on-week case multipliers:", ["%.3f" % x for x in ratios])
    print("  implied marginal weekly D/C on the median path:",
          ["%.3f" % (a / b) for a, b in zip(wkd, wkc)])
    print("  implied cumulative CFR on the median path:",
          ["%.4f" % (med[("deaths", "cumulative", "+%d" % i)]
                     / med[("cases", "cumulative", "+%d" % i)]) for i in (1, 2, 3, 4)])
    print("  predictive log-sd of `new` (from the sample):")
    for metric in ("cases", "deaths"):
        out = []
        for h in range(4):
            col = Q[(metric, "new", h)]
            lo, hi = quantile(col, 0.05), quantile(col, 0.95)
            out.append("%.3f" % (math.log(max(hi, 1) / max(lo, 1)) / (2 * 1.645)))
        print(f"     {metric:6s} " + "  ".join(out))

    nn = P["NDRAWS"]
    print("  P(+4 weekly new cases < half the anchor week %d) = %.3f"
          % (wkobs, sum(1 for p in new_c if p[3] < wkobs / 2.0) / nn))
    print("  P(+4 weekly new cases > the anchor week)         = %.3f"
          % (sum(1 for p in new_c if p[3] > wkobs) / nn))
    flat = wkobs / 7.0 * (horizons[-1] - anchor).days
    print("  P(total new cases over 29 d <= flat-anchor-rate path %.0f) = %.3f"
          % (flat, sum(1 for p in new_c if sum(p) <= flat) / nn))
    jc = sorted((anchor_deaths + sum(pd_)) / (anchor_cases + sum(pc))
                for pc, pd_ in zip(new_c, new_d))
    print("  joint cumulative CFR at +4: q05 %.4f  q50 %.4f  q95 %.4f"
          % (quantile(jc, .05), quantile(jc, .50), quantile(jc, .95)))

    with open(RUN_JSON, "w") as f:
        json.dump({
            "forecast_date": str(FORECAST_DATE), "cutoff": str(CUTOFF),
            "anchor_date": str(anchor), "anchor_cases": anchor_cases,
            "anchor_deaths": anchor_deaths,
            "horizons": [str(h) for h in horizons],
            "days_from_anchor": [(h - anchor).days for h in horizons],
            "level_estimators": {k: round(v, 4) for k, v in lvl_parts.items()},
            "level_central_per_day": round(lvl0, 4),
            "dow_shrunk": {names[w]: round(dow[w], 4) for w in range(7)},
            "mixture_mean_r_per_day": round(mm, 6),
            "mixture_weekly_multiplier": round(math.exp(7 * mm), 4),
            "mixture_sd_r_per_day": round(math.sqrt(vb + vw), 6),
            "anchor_week_cases": wkobs, "anchor_week_deaths": wkobsd,
            "median_weekly_equiv_cases": [round(x, 1) for x in wkc],
            "median_weekly_equiv_deaths": [round(x, 1) for x in wkd],
            "params": {k: (list(v) if isinstance(v, tuple) else v)
                       for k, v in P.items()},
            "rows": rows,
        }, f, indent=1)
    print("wrote", RUN_JSON)


if __name__ == "__main__":
    main()
