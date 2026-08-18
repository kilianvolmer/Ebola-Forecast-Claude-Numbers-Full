#!/usr/bin/env python3
"""ONE shared Monte-Carlo frame -> all five deliverables, 2026-08-18.

Bundibugyo EVD outbreak, DR Congo (+ Uganda).  Every outbreak input traces to
data/processed/ (reproduced by scripts/all_forecast_evidence_2026-08-18.py).
Method / parameter sources are cited in reasoning/2026-08-18_all-forecast-full.md.

Writes:
  forecasts/all/numbers/2026-08-18_full.csv
  forecasts/all/turning_points/2026-08-18_full.csv
  forecasts/all/spread/2026-08-18_full.csv
  forecasts/all/underreporting/2026-08-18_full.csv
  forecasts/all/future_underreporting/2026-08-18_full.csv
"""
from __future__ import annotations

import csv
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from scipy import optimize, stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "forecasts" / "all"
SEED = 20260818
N = 200_000
rng = np.random.default_rng(SEED)

# ---------------------------------------------------------------------------
# 1. SHARED FRAME  (identical in every CSV that carries the field)
# ---------------------------------------------------------------------------
FORECAST_DATE = date(2026, 8, 18)          # today, run context (Tuesday)
ANCHOR_DATE = date(2026, 8, 15)            # latest reliable DRC sitrep row (n93)
HORIZONS = [date(2026, 8, 23), date(2026, 8, 30), date(2026, 9, 6), date(2026, 9, 13)]
DAYS = [(h - ANCHOR_DATE).days for h in HORIZONS]          # 8, 15, 22, 29
CURRENT_WEEK_ENDING = date(2026, 8, 16)    # most recent reporting week (Sunday)

ANCHOR = {("DRC", "cases"): 4945, ("DRC", "deaths"): 2325,
          ("Uganda", "cases"): 20, ("Uganda", "deaths"): 2}

COUNTRIES = ["DRC", "Uganda"]
NEIGHBOURS = ["Republic of the Congo", "Central African Republic", "South Sudan",
              "Rwanda", "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]
SOURCE_COUNTRIES = "DRC;Uganda"

# Observed de-spiked weekly series (evidence script), week ending Sunday
W_0802 = 540.0                            # complete week 07-27..08-02
W_0809 = 579.0                            # complete week 08-03..08-09
W_0816_SCALED = 658.0                     # 564 cases over 6 observed days -> x7/6
LAM_LAST7 = 94.3                          # daily mean at the anchor (= L0/7)
LAM_PREV7 = 82.7                          # w/e 08-09 daily mean, 579/7

# ---------------------------------------------------------------------------
# 2. UNDERREPORTING POSTERIOR (3.4) -- drawn FIRST, shared everywhere
# ---------------------------------------------------------------------------
def fit_beta(med: float, lo90: float, hi90: float):
    """Beta(a,b) matching the median and the 5/95 percentiles (least squares)."""
    def obj(p):
        a, b = np.exp(p)
        d = stats.beta(a, b)
        return [d.ppf(0.5) - med, d.ppf(0.05) - lo90, d.ppf(0.95) - hi90]

    sol = optimize.least_squares(obj, np.log([8.0, 5.0]))
    return tuple(np.exp(sol.x))


# Targets: see reasoning section 6 (CFR-gap triangulation + surveillance signals).
# DRC cases revised DOWN from 0.625 (2026-08-11) because the lag-7 reported
# death:case ratio rose 0.5112 -> 0.5524 and investigations per confirmed case
# fell 3.40 -> 2.97 while weekly incidence rose ~22%.
UR_TARGETS = {
    ("DRC", "cases"):    (0.590, 0.365, 0.800),
    ("DRC", "deaths"):   (0.690, 0.470, 0.868),
    ("Uganda", "cases"): (0.850, 0.660, 0.958),
    ("Uganda", "deaths"): (0.905, 0.735, 0.982),
}
UR_BETA = {k: fit_beta(*v) for k, v in UR_TARGETS.items()}

# One shared uniform => comonotone across country x metric, transforms coherent
u_shared = rng.random(N)
RHO = {k: stats.beta(*ab).ppf(u_shared) for k, ab in UR_BETA.items()}

cv_drc_cases = RHO[("DRC", "cases")].std() / RHO[("DRC", "cases")].mean()
SIG_ASC = 0.5 * cv_drc_cases            # ascertainment RW step, links 3.1 <-> 3.4

# ---------------------------------------------------------------------------
# 3. NUMBERS (3.1) -- reactive AR(1) on log weekly growth, daily resolution
# ---------------------------------------------------------------------------
# adopted current-regime estimate (ensemble of trailing windows, see reasoning 3.3)
G_HAT = 1.1024
L0_MED = 660.0                            # latent reported weekly incidence at anchor

x1 = rng.normal(np.log(1.090), 0.100, N)          # first step: hedged DOWN vs g_hat
m = rng.normal(np.log(1.035), 0.095, N)           # long-run drift: response scale-up
X = np.empty((N, 4))
X[:, 0] = x1
for k in range(1, 4):
    X[:, k] = 0.62 * X[:, k - 1] + 0.38 * m + rng.normal(0.0, 0.090, N)

# TWO-SIDED regime-break branch (uncertainty, not a central assumption):
#   up   = backlog release / spread into a new health zone
#   down = a control-driven bend (ring containment / safe-burial scale-up)
shock_u = rng.random(N) < 0.10
shock_d = (~shock_u) & (rng.random(N) < 0.10)
start_u, start_d = rng.integers(0, 4, N), rng.integers(0, 4, N)
amp_u = rng.uniform(0.08, 0.28, N)
amp_d = rng.uniform(-0.26, -0.07, N)
for k in range(4):
    au = shock_u & (start_u <= k)
    X[au, k] += amp_u[au] * (0.72 ** (k - start_u[au]))
    ad = shock_d & (start_d <= k)
    X[ad, k] += amp_d[ad] * (0.80 ** (k - start_d[ad]))

L0 = np.exp(rng.normal(np.log(L0_MED), 0.095, N))

# daily latent path over 29 days; block k covers days 1-8, 9-15, 16-22, 23-29
BLOCK_DAYS = [list(range(1, 9)), list(range(9, 16)), list(range(16, 23)), list(range(23, 30))]
rho_day = X / 7.0                                    # per-day log growth in each block
lam = np.zeros((N, 30))                              # lam[:, t] = latent cases on day t
cum_log = np.zeros(N)
base = L0 / 7.0
for k, days in enumerate(BLOCK_DAYS):
    for t in days:
        cum_log = cum_log + rho_day[:, k]
        lam[:, t] = base * np.exp(cum_log)

# pre-anchor latent history for the death lag (observed daily means)
lam_hist = np.where(np.arange(-13, 1) >= -6, LAM_LAST7, LAM_PREV7)   # t = -13..0


def lam_lag7(t: int) -> np.ndarray:
    s = t - 7
    if s >= 1:
        return lam[:, s]
    return np.full(N, lam_hist[s + 13])


# ascertainment random walk (links to 3.4) + retrospective backlog batches
A = np.exp(np.cumsum(rng.normal(0.0, SIG_ASC, (N, 4)), axis=1) - 0.5 * SIG_ASC ** 2 * np.arange(1, 5))
lat_cases = np.stack([lam[:, d].sum(axis=1) for d in BLOCK_DAYS], axis=1)

wk_scale = np.array([len(d) / 7.0 for d in BLOCK_DAYS])
batch_c = (rng.random((N, 4)) < 0.15 * wk_scale) * rng.gamma(2.0, 105.0, (N, 4))
batch_d = (rng.random((N, 4)) < 0.15 * wk_scale) * rng.gamma(2.0, 68.0, (N, 4))

mu_c = lat_cases * A + batch_c
SIZE_C = 20.0
p_c = SIZE_C / (SIZE_C + mu_c)
new_cases = rng.negative_binomial(SIZE_C, p_c)

# deaths: phi * (0.6 * lambda(t) + 0.4 * lambda(t-7)), phi estimated from the data.
# The 0.60/0.40 blend (mean lag 2.8 d) is what the reviewed delays imply: EVD
# symptom-onset-to-death is 9.3 d (Lancet ID 2024 review) while onset-to-report
# for confirmed cases runs ~9-10 d here, so the two delays nearly cancel and the
# REPORT-to-REPORT lag between a case and its death is only a few days.
PHI0, PHI_DRIFT = 0.560, -0.002
phi = np.clip(rng.normal(PHI0, 0.048, N)[:, None] + PHI_DRIFT * np.arange(1, 5)[None, :],
              0.28, 0.80)
lat_deaths = np.zeros((N, 4))
for k, days in enumerate(BLOCK_DAYS):
    acc = np.zeros(N)
    for t in days:
        acc += 0.60 * lam[:, t] + 0.40 * lam_lag7(t)
    lat_deaths[:, k] = phi[:, k] * acc
mu_d = lat_deaths * A + batch_d
SIZE_D = 24.0
p_d = SIZE_D / (SIZE_D + mu_d)
new_deaths = rng.negative_binomial(SIZE_D, p_d)

# ---- Uganda ---------------------------------------------------------------
# Baseline weekly importation hazard.  Jeffreys (0 events, 0.5/(w+1)) gives
# 0.0538/wk over the 8.29 weeks elapsed since the last case (2026-06-21) and
# 0.0795/wk over the 5.29 weeks for which zero reporting is actually OBSERVED
# (the dashboard is frozen at 2026-07-28, now 21 days stale).  Midpoint 0.0667
# adopted: unobserved time is not credited as full evidence, but the containment
# indicators are.
UG_HAZ = 0.067
scale_ug = (lat_cases / (L0_MED * wk_scale)[None, :]) ** 0.55       # move with DRC
p_seed = 1.0 - (1.0 - UG_HAZ) ** (scale_ug * wk_scale[None, :])
seeded = rng.random((N, 4)) < p_seed
fat = rng.random((N, 4)) < 0.30                                     # closed contact register
extra = np.where(fat, rng.poisson(2.2, (N, 4)), rng.poisson(0.25, (N, 4)))
ug_cases = seeded * (1 + extra)
# Uganda CFR: Jeffreys posterior from the realised 2 deaths / 20 confirmed is
# Beta(2.5, 18.5) (mean 0.12); the BDBV historical band is 0.30-0.50 (CEPI).
cfr_ug = rng.beta(2.5, 7.5, (N, 1))
ug_deaths = rng.binomial(ug_cases, np.broadcast_to(cfr_ug, ug_cases.shape))

CUM = {
    ("DRC", "cases"): ANCHOR[("DRC", "cases")] + np.cumsum(new_cases, axis=1),
    ("DRC", "deaths"): ANCHOR[("DRC", "deaths")] + np.cumsum(new_deaths, axis=1),
    ("Uganda", "cases"): ANCHOR[("Uganda", "cases")] + np.cumsum(ug_cases, axis=1),
    ("Uganda", "deaths"): ANCHOR[("Uganda", "deaths")] + np.cumsum(ug_deaths, axis=1),
}
NEW = {("DRC", "cases"): new_cases, ("DRC", "deaths"): new_deaths,
       ("Uganda", "cases"): ug_cases, ("Uganda", "deaths"): ug_deaths}

QS = [0.05, 0.25, 0.50, 0.75, 0.95]


def q_int(a: np.ndarray) -> list[int]:
    v = np.quantile(a, QS)
    v = np.maximum(np.round(v), 0).astype(int)
    for i in range(1, 5):                       # enforce ascending after rounding
        v[i] = max(v[i], v[i - 1])
    return v.tolist()


rows_numbers = []
for c in COUNTRIES:
    for met in ("cases", "deaths"):
        med_new = []
        for k in range(4):
            lo90, lo50, med, hi50, hi90 = q_int(NEW[(c, met)][:, k])
            med_new.append(med)
            rows_numbers.append([FORECAST_DATE, ANCHOR_DATE, DAYS[k], c, met, "new",
                                 f"+{k+1}", HORIZONS[k], med, lo50, hi50, lo90, hi90])
        a0 = ANCHOR[(c, met)]
        run = a0
        for k in range(4):
            lo90, lo50, _, hi50, hi90 = q_int(CUM[(c, met)][:, k])
            run += med_new[k]                    # exact identity: anchor + sum(median new)
            lo90 = max(min(lo90, run), a0)
            lo50 = max(min(lo50, run), lo90)
            hi50 = max(hi50, run)
            hi90 = max(hi90, hi50)
            rows_numbers.append([FORECAST_DATE, ANCHOR_DATE, DAYS[k], c, met, "cumulative",
                                 f"+{k+1}", HORIZONS[k], run, lo50, hi50, lo90, hi90])

# ---------------------------------------------------------------------------
# 4. TURNING POINTS (3.2) -- regimes on the LATENT path, same draws
# ---------------------------------------------------------------------------
# a_k = geometric WEEKLY growth of latent incidence, anchor -> horizon k
cumX = np.cumsum(X, axis=1)
a = np.exp(np.stack([cumX[:, k] / (k + 1) for k in range(4)], axis=1))
e_next = np.exp(np.concatenate([X[:, 1:], (0.62 * X[:, 3:4] + 0.38 * m[:, None])], axis=1))

# Current regime is GROWTH at g_hat = 1.1024/week.  continued_trend is anchored on
# that measured regime (band ~ +/-6.4% in log, symmetric about ln g_hat); the other
# three regimes are departures from it.  Endpoint classification, exhaustive:
HI_RE, LO_CT = 1.17, 1.03        # reacceleration >= 1.17 ; continued [1.03, 1.17)
PD_A, PD_E = 1.00, 0.98          # peak_decline: net decline AND still falling

reacc = a >= HI_RE
cont = (a >= LO_CT) & (a < HI_RE)
peak = (a < PD_A) & (e_next <= PD_E)
plat = ~(reacc | cont | peak)

TP = {"DRC": {}}
TP["DRC"]["cases"] = {"continued_trend": cont.mean(axis=0), "reacceleration": reacc.mean(axis=0),
                      "plateau": plat.mean(axis=0), "peak_decline": peak.mean(axis=0)}

# deaths: same latent driver, lagged 0.6/0.4 blend -> muted, regime read off the
# blended weekly death path
dpath = np.stack([lat_deaths[:, k] / len(BLOCK_DAYS[k]) * 7.0 for k in range(4)], axis=1)
d0 = phi[:, 0] * (0.60 * LAM_LAST7 + 0.40 * LAM_PREV7) * 7.0
ad = np.exp(np.log(dpath / d0[:, None]) / np.arange(1, 5)[None, :])
ed = np.concatenate([dpath[:, 1:] / dpath[:, :-1], (dpath[:, 3:4] / dpath[:, 2:3])], axis=1)
reacc_d = ad >= HI_RE
cont_d = (ad >= LO_CT) & (ad < HI_RE)
peak_d = (ad < PD_A) & (ed <= PD_E)
plat_d = ~(reacc_d | cont_d | peak_d)
TP["DRC"]["deaths"] = {"continued_trend": cont_d.mean(axis=0), "reacceleration": reacc_d.mean(axis=0),
                       "plateau": plat_d.mean(axis=0), "peak_decline": peak_d.mean(axis=0)}

# Uganda: baseline regime = zero transmission (58 d since last case at forecast_date)
TP["Uganda"] = {}
for met, arr in (("cases", ug_cases), ("deaths", ug_deaths)):
    cum_m = np.cumsum(arr, axis=1)
    ct = cum_m == 0
    re_ = arr >= 2
    pk = np.zeros((N, 4), bool)
    for k in range(4):
        mx = arr[:, : k + 1].max(axis=1)
        pk[:, k] = (mx >= 3) & (arr[:, k] <= mx / 2) & (~ct[:, k])
    pl = (~ct) & (~re_) & (~pk)
    TP["Uganda"][met] = {"continued_trend": ct.mean(axis=0), "reacceleration": re_.mean(axis=0),
                         "plateau": pl.mean(axis=0), "peak_decline": pk.mean(axis=0)}


def tidy_regimes(p: dict, k: int, floor: float = 0.01, cap: float = 0.97):
    """Round to 2dp, keep interior, force the two sum identities exactly."""
    v = {e: float(np.clip(p[e][k], floor, cap)) for e in
         ("continued_trend", "reacceleration", "plateau", "peak_decline")}
    s = sum(v.values())
    v = {e: x / s for e, x in v.items()}
    r = {e: round(x, 2) for e, x in v.items()}
    r = {e: min(max(x, floor), cap) for e, x in r.items()}
    diff = round(1.0 - sum(r.values()), 2)
    if abs(diff) >= 0.005:
        tgt = max(("reacceleration", "plateau", "peak_decline"), key=lambda e: r[e])
        if r[tgt] + diff < floor:
            tgt = "continued_trend"
        r[tgt] = round(r[tgt] + diff, 2)
    r["any_substantial_change"] = round(r["reacceleration"] + r["plateau"] + r["peak_decline"], 2)
    r["continued_trend"] = round(1.0 - r["any_substantial_change"], 2)
    return r


tp_final = {c: {m: [tidy_regimes(TP[c][m], k) for k in range(4)] for m in ("cases", "deaths")}
            for c in COUNTRIES}

# constraint: death regime change <= case regime change at the same horizon
for c in COUNTRIES:
    for k in range(4):
        rc, rd = tp_final[c]["cases"][k], tp_final[c]["deaths"][k]
        if rd["any_substantial_change"] > rc["any_substantial_change"]:
            excess = round(rd["any_substantial_change"] - rc["any_substantial_change"], 2)
            for _ in range(50):
                if excess < 0.005:
                    break
                tgt = max(("plateau", "peak_decline", "reacceleration"),
                          key=lambda e: rd[e] if rd[e] > 0.01 else -1)
                take = min(excess, round(rd[tgt] - 0.01, 2))
                if take <= 0:
                    break
                rd[tgt] = round(rd[tgt] - take, 2)
                excess = round(excess - take, 2)
            rd["any_substantial_change"] = round(rd["reacceleration"] + rd["plateau"] + rd["peak_decline"], 2)
            rd["continued_trend"] = round(1.0 - rd["any_substantial_change"], 2)

EVENTS = ["continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"]
rows_tp = []
for c in COUNTRIES:
    for met in ("cases", "deaths"):
        for ev in EVENTS:
            for k in range(4):
                rows_tp.append([FORECAST_DATE, ANCHOR_DATE, DAYS[k], c, met, ev,
                                f"+{k+1}", HORIZONS[k], f"{tp_final[c][met][k][ev]:.2f}"])

# ---------------------------------------------------------------------------
# 5. SPILLOVER (3.3) -- exportation-pressure hazard, same simulated DRC path
# ---------------------------------------------------------------------------
W = {"South Sudan": 1.00, "Rwanda": 0.77, "Tanzania": 0.50, "Kenya": 0.45,
     "Burundi": 0.34, "Central African Republic": 0.32, "Republic of the Congo": 0.20,
     "Zambia": 0.16, "Angola": 0.135}
Q = {"South Sudan": 0.45, "Central African Republic": 0.45, "Burundi": 0.35,
     "Republic of the Congo": 0.35, "Angola": 0.30, "Tanzania": 0.28, "Zambia": 0.28,
     "Rwanda": 0.25, "Kenya": 0.22}
KER = np.array([0.15, 0.55, 0.85, 1.00, 1.00, 1.00, 1.00, 1.00])
PSI = np.array([0.15, 0.35, 0.62, 0.85])

pre = [W_0816_SCALED, W_0809, W_0802]          # j = 0, -1, -2
elapsed_pre = sum(v * (1.0 - KER[i]) for i, v in enumerate(pre))
ELAPSED = ANCHOR[("DRC", "cases")] / 1000.0 - elapsed_pre / 1000.0
SUM_W = sum(W.values())
EXPO = SUM_W * ELAPSED                          # Poisson exposure, thousand-cases x weight
ALPHA = 0.5                                     # Jeffreys prior, 0 importations observed

dE = np.zeros((N, 4))
for k in range(1, 5):
    acc = np.zeros(N)
    for i, v in enumerate(pre):                 # j = 0, -1, -2  -> lag index i
        acc += v * (KER[min(k + i, len(KER) - 1)] - KER[i])
    for j in range(1, k + 1):
        acc = acc + lat_cases[:, j - 1] * KER[k - j]
    dE[:, k - 1] = acc / 1000.0

p_imp, p_loc = {}, {}
for nb in NEIGHBOURS:
    p_imp[nb] = np.array([(1.0 - (1.0 + W[nb] * dE[:, k] / EXPO) ** (-ALPHA)).mean() for k in range(4)])
    p_loc[nb] = np.array([Q[nb] * (1.0 - (1.0 + W[nb] * PSI[k] * dE[:, k] / EXPO) ** (-ALPHA)).mean()
                          for k in range(4)])


def r4(x: float) -> float:
    return float(f"{max(min(x, 0.9999), 0.0001):.4f}")


rows_spread = []
pub = {}
for nb in NEIGHBOURS:
    pub[nb] = {"imported_case": [], "local_transmission": []}
    for ev, src in (("imported_case", p_imp), ("local_transmission", p_loc)):
        prev = 0.0
        for k in range(4):
            v = max(r4(src[nb][k]), prev)       # cumulative -> non-decreasing
            pub[nb][ev].append(v)
            prev = v
    for k in range(4):                          # local <= imported
        if pub[nb]["local_transmission"][k] > pub[nb]["imported_case"][k]:
            pub[nb]["local_transmission"][k] = pub[nb]["imported_case"][k]

ANY = {"imported_case": [], "local_transmission": []}
for ev in ("imported_case", "local_transmission"):
    for k in range(4):
        pr = np.prod([1.0 - pub[nb][ev][k] for nb in NEIGHBOURS])
        ANY[ev].append(r4(1.0 - pr))

for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        for k in range(4):
            v = ANY[ev][k] if nb == "ANY_NEIGHBOUR" else pub[nb][ev][k]
            rows_spread.append([FORECAST_DATE, ANCHOR_DATE, DAYS[k], SOURCE_COUNTRIES, nb, ev,
                                f"+{k+1}", HORIZONS[k], f"{v:.4f}"])

# ---------------------------------------------------------------------------
# 6. UNDERREPORTING CSV (3.4)
# ---------------------------------------------------------------------------
rows_ur = []
for c in COUNTRIES:
    for met in ("cases", "deaths"):
        r = np.quantile(RHO[(c, met)], QS)            # lo90 lo50 med hi50 hi90
        rows_ur.append([FORECAST_DATE, ANCHOR_DATE, c, met, "reporting_rate",
                        *[f"{v:.3f}" for v in [r[2], r[1], r[3], r[0], r[4]]]])
        u = 1.0 - r[::-1]                             # reversed quantiles
        rows_ur.append([FORECAST_DATE, ANCHOR_DATE, c, met, "underreporting_rate",
                        *[f"{v:.3f}" for v in [u[2], u[1], u[3], u[0], u[4]]]])
        f = 1.0 / r[::-1]
        rows_ur.append([FORECAST_DATE, ANCHOR_DATE, c, met, "underreporting_factor",
                        *[f"{v:.2f}" for v in [f[2], f[1], f[3], f[0], f[4]]]])

# ---------------------------------------------------------------------------
# 7. LATE REPORTING (3.5) -- right-truncation of the w/e 2026-08-16 cohort
# ---------------------------------------------------------------------------
DELAY = {("DRC", "cases"): (9.6, 2.6, 0.72), ("DRC", "deaths"): (6.9, 2.1, 0.85),
         ("Uganda", "cases"): (7.0, 2.5, 0.65), ("Uganda", "deaths"): (5.0, 2.0, 0.80)}
# cohort onset days, relative to ANCHOR_DATE (2026-08-15): the week is 08-10..08-16
COHORT_START = CURRENT_WEEK_ENDING - timedelta(days=6)
ONSETS = np.array([(COHORT_START + timedelta(days=i) - ANCHOR_DATE).days for i in range(7)])
AS_OF = 0.0                                   # anchor
HZ = np.array([float(d) for d in DAYS])       # 8, 15, 22, 29

rows_lr = []
lr_summary = {}
for c in COUNTRIES:
    for met in ("cases", "deaths"):
        mu0, sd0, cv = DELAY[(c, met)]
        mu = np.clip(rng.normal(mu0, sd0, N), 2.0, 30.0)
        shape = 1.0 / cv ** 2
        scale = mu / shape
        rho = RHO[(c, met)]                    # SAME posterior as 3.4

        def R(t: float) -> np.ndarray:
            acc = np.zeros(N)
            for o in ONSETS:
                x = t - o
                if x <= 0:
                    continue
                acc += stats.gamma.cdf(x, shape, scale=scale)
            return rho * acc / 7.0

        R0 = R(AS_OF)
        Rk = [R(t) for t in HZ]
        unrep = 1.0 - R0
        still = [1.0 - r for r in Rk]
        late = [Rk[0] - R0] + [Rk[k] - Rk[k - 1] for k in range(1, 4)]

        def q3(arr):
            v = np.quantile(arr, QS)
            return [v[2], v[1], v[3], v[0], v[4]]

        u_q = q3(unrep)
        st_q = [q3(s) for s in still]
        lt_q = [q3(l) for l in late]
        # re-derive medians so the identities hold exactly on the published values
        ladder = [u_q[0]] + [s[0] for s in st_q]
        for k in range(4):
            new_med = max(ladder[k] - ladder[k + 1], 0.0)
            f = new_med / lt_q[k][0] if lt_q[k][0] > 1e-9 else 1.0
            lt_q[k] = [new_med] + [max(min(v * f, 1.0), 0.0) for v in lt_q[k][1:]]
            lt_q[k][1] = min(lt_q[k][1], lt_q[k][0])
            lt_q[k][3] = min(lt_q[k][3], lt_q[k][1])
            lt_q[k][2] = max(lt_q[k][2], lt_q[k][0])
            lt_q[k][4] = max(lt_q[k][4], lt_q[k][2])

        rows_lr.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, c, met,
                        "unreported_this_week", "0", CURRENT_WEEK_ENDING,
                        *[f"{v:.3f}" for v in u_q]])
        for k in range(4):
            rows_lr.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, c, met,
                            "late_report_fraction", f"+{k+1}", HORIZONS[k],
                            *[f"{v:.3f}" for v in lt_q[k]]])
        for k in range(4):
            rows_lr.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, c, met,
                            "still_unreported_fraction", f"+{k+1}", HORIZONS[k],
                            *[f"{v:.3f}" for v in st_q[k]]])
        lr_summary[(c, met)] = (u_q[0], [l[0] for l in lt_q], [s[0] for s in st_q])

# ---------------------------------------------------------------------------
# 8. WRITE
# ---------------------------------------------------------------------------
HEADERS = {
    "numbers": "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90",
    "turning_points": "forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability",
    "spread": "forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability",
    "underreporting": "forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90",
    "future_underreporting": "forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,median,lo50,hi50,lo90,hi90",
}
DATA = {"numbers": rows_numbers, "turning_points": rows_tp, "spread": rows_spread,
        "underreporting": rows_ur, "future_underreporting": rows_lr}

for name, rows in DATA.items():
    p = OUT / name / f"{FORECAST_DATE}_full.csv"
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(HEADERS[name].split(","))
        for r in rows:
            w.writerow([str(x) for x in r])
    print(f"wrote {p}  ({len(rows)} rows)")

# ---------------------------------------------------------------------------
# 9. DIAGNOSTICS FOR THE WRITE-UP
# ---------------------------------------------------------------------------
print()
print("underreporting Beta params: " + ", ".join(f"{k}={tuple(round(x,2) for x in v)}" for k, v in UR_BETA.items()))
print(f"CV(rho DRC cases) = {cv_drc_cases:.4f} -> sigma_asc = {SIG_ASC:.4f}")
print(f"g_hat = {G_HAT:.4f}; L0 median = {L0_MED}; a_k medians = "
      + ", ".join(f"{np.median(a[:, k]):.4f}" for k in range(4)))
print("latent weekly-equiv new cases (median): "
      + ", ".join(f"{np.median(lat_cases[:, k]) * 7 / len(BLOCK_DAYS[k]):.0f}" for k in range(4)))
print("published new-case medians (7-day-equivalent): "
      + ", ".join(f"{r[8]*7/len(BLOCK_DAYS[i]):.0f}" for i, r in enumerate(
          [r for r in rows_numbers if r[3] == "DRC" and r[4] == "cases" and r[5] == "new"])))
print(f"spillover: elapsed pressure = {ELAPSED:.4f} k cases, sum_w = {SUM_W:.3f}, "
      f"exposure = {EXPO:.4f}, Jeffreys c_ref = {ALPHA/EXPO:.5f} per 1k cases per unit w")
print(f"  retrospective P(>=1 importation among 9 by now) = {1 - (1 + SUM_W*ELAPSED/EXPO)**(-ALPHA):.4f}")
print("  dE medians (k cases): " + ", ".join(f"{np.median(dE[:, k]):.3f}" for k in range(4)))
print(f"  ANY imported = {ANY['imported_case']}, ANY local = {ANY['local_transmission']}")
print(f"  max_i imported +4 = {max(pub[nb]['imported_case'][3] for nb in NEIGHBOURS):.4f}, "
      f"sum_i = {sum(pub[nb]['imported_case'][3] for nb in NEIGHBOURS):.4f}")
print(f"  max_i local +4 = {max(pub[nb]['local_transmission'][3] for nb in NEIGHBOURS):.4f}, "
      f"sum_i = {sum(pub[nb]['local_transmission'][3] for nb in NEIGHBOURS):.4f}")
print(f"Uganda 4-week P(>=1 new confirmed case) = {(np.cumsum(ug_cases, axis=1)[:, 3] > 0).mean():.4f}")
cc = [r[8] for r in rows_numbers if r[3] == "DRC" and r[4] == "cases" and r[5] == "cumulative"]
dd = [r[8] for r in rows_numbers if r[3] == "DRC" and r[4] == "deaths" and r[5] == "cumulative"]
print("implied DRC cumulative CFR on the published medians: "
      + ", ".join(f"{d/c:.4f}" for c, d in zip(cc, dd)))
print("late-reporting medians:")
for k, v in lr_summary.items():
    print(f"  {k}: unrep={v[0]:.3f}  late={[round(x,3) for x in v[1]]}  still={[round(x,3) for x in v[2]]}")
print("turning points:")
for c in COUNTRIES:
    for met in ("cases", "deaths"):
        print(f"  {c} {met}: cont " + ", ".join(f"{tp_final[c][met][k]['continued_trend']:.2f}" for k in range(4))
              + " | any " + ", ".join(f"{tp_final[c][met][k]['any_substantial_change']:.2f}" for k in range(4))
              + " | reac " + ", ".join(f"{tp_final[c][met][k]['reacceleration']:.2f}" for k in range(4))
              + " | plat " + ", ".join(f"{tp_final[c][met][k]['plateau']:.2f}" for k in range(4))
              + " | peak " + ", ".join(f"{tp_final[c][met][k]['peak_decline']:.2f}" for k in range(4)))
