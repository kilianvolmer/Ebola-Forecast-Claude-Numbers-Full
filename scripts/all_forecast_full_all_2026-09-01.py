#!/usr/bin/env python3
"""
ONE shared Monte-Carlo frame for the complete 2026-09-01 forecast set
(2026 Bundibugyo EVD outbreak, DR Congo + cross-border Uganda).

All five deliverables are produced from the SAME draws so they are mutually
coherent by construction:

  forecasts/all/numbers/2026-09-01_full.csv
  forecasts/all/turning_points/2026-09-01_full.csv
  forecasts/all/spread/2026-09-01_full.csv
  forecasts/all/underreporting/2026-09-01_full.csv
  forecasts/all/future_underreporting/2026-09-01_full.csv

Outbreak inputs: in-repo only (scripts/bdbv_data_20260901.py).
Method / parameter inputs: cited in reasoning/2026-09-01_all-forecast-full.md.

Run:  python3 scripts/all_forecast_full_all_2026-09-01.py
"""
from __future__ import annotations

import csv
import math
import os
import sys
from datetime import date, timedelta

import numpy as np
from scipy import optimize, special, stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bdbv_data_20260901 as B                                    # noqa: E402

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
RNG = np.random.default_rng(20260901)
N = 200_000

# ============================================================================
# SHARED FRAME  (identical in every CSV that carries the field)
# ============================================================================
FORECAST_DATE = date(2026, 9, 1)
ANCHOR_DATE = date(2026, 8, 28)
CURRENT_WEEK_ENDING = date(2026, 8, 30)
HORIZ = [(1, date(2026, 9, 6)), (2, date(2026, 9, 13)),
         (3, date(2026, 9, 20)), (4, date(2026, 9, 27))]
DFA = {k: (h - ANCHOR_DATE).days for k, h in HORIZ}          # 9, 16, 23, 30
assert list(DFA.values()) == [9, 16, 23, 30]
assert all(h.weekday() == 6 for _, h in HORIZ)               # Sunday week-endings
assert CURRENT_WEEK_ENDING.weekday() == 6
BLOCKS = {1: (1, 9), 2: (10, 16), 3: (17, 23), 4: (24, 30)}
WK = {k: (b - a + 1) / 7.0 for k, (a, b) in BLOCKS.items()}  # block length in weeks

COUNTRIES = ["DRC", "Uganda"]
SOURCE_COUNTRIES = "DRC;Uganda"
NEIGHBOURS = ["Republic of the Congo", "Central African Republic", "South Sudan",
              "Rwanda", "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]

D = B.load()
CASES, DEATHS, RECOV = D["CASES"], D["DEATHS"], D["RECOV"]
A_CASES = CASES[ANCHOR_DATE]          # 5945
A_DEATHS = DEATHS[ANCHOR_DATE]        # 2862
UG_CASES = D["ug_cases"][-1][2]       # 20
UG_DEATHS = int(D["ug_vals"][-1]["cumulative_deaths"])   # 2
ANCHOR = {("DRC", "cases"): A_CASES, ("DRC", "deaths"): A_DEATHS,
          ("Uganda", "cases"): UG_CASES, ("Uganda", "deaths"): UG_DEATHS}

# ============================================================================
# CALIBRATION CONSTANTS  (every one derived in
# scripts/all_forecast_evidence_all_2026-09-01.py and documented in the reasoning)
# ============================================================================
G_HAT = 0.9127          # adopted current weekly growth of confirmed cases  [evidence 6]
G_HAT_D = 0.8966        # ditto, deaths
L0_MED = 517.0          # latent reported weekly case incidence at the anchor [evidence 7]
R_HIST = math.log(0.9131) / 7.0     # realised daily log-growth just before the anchor
PHI0 = 0.512            # deaths_wk = phi * (0.60 cases_wk + 0.40 cases_{wk-1})  [evidence 9]
SIG_X1 = 0.100          # first-step growth sd (weekly log-ratio sd: last5 0.099, last8 0.137)
SIG_STEP = 0.088
X1_MED = math.log(0.925)   # hedged UP from G_HAT toward flat (right-truncation)
M_MED = math.log(0.950)    # long-run drift: decline persists but shallower
SIG_M = 0.095
AR = 0.62
P_UP, P_DOWN = 0.11, 0.13
UG_HAZ = 0.0631         # Uganda weekly importation hazard, Jeffreys midpoint [evidence 12]
C_REF_E = 19.985        # Jeffreys exposure for the neighbour hazard          [evidence 13]

# reporting-rate posteriors: (median, p5, p95)
RHO_TARGETS = {
    ("DRC", "cases"): (0.640, 0.412, 0.836),
    ("DRC", "deaths"): (0.716, 0.500, 0.881),
    ("Uganda", "cases"): (0.828, 0.636, 0.946),
    ("Uganda", "deaths"): (0.888, 0.716, 0.975),
}
# reporting-delay priors for the late-reporting cohort: (mean days, CV)
DELAY = {("DRC", "cases"): (11.2, 0.72), ("DRC", "deaths"): (7.6, 0.85),
         ("Uganda", "cases"): (7.0, 0.65), ("Uganda", "deaths"): (5.0, 0.80)}

# spillover corridor weights w_i and onward-transmission probabilities q_i
W_I = {"South Sudan": 1.00, "Rwanda": 0.77, "Tanzania": 0.50, "Kenya": 0.45,
       "Burundi": 0.34, "Central African Republic": 0.32,
       "Republic of the Congo": 0.20, "Zambia": 0.16, "Angola": 0.135}
Q_I = {"South Sudan": 0.45, "Rwanda": 0.25, "Tanzania": 0.28, "Kenya": 0.22,
       "Burundi": 0.35, "Central African Republic": 0.45,
       "Republic of the Congo": 0.35, "Zambia": 0.28, "Angola": 0.30}
KER = [0.15, 0.55, 0.85, 1.00, 1.00, 1.00, 1.00, 1.00]
PSI = [0.15, 0.35, 0.62, 0.85]
RECENT_WK = [0.515, 0.564, 0.640]   # w/e 08-30, 08-23, 08-16 (thousands of cases)

# turning-point regime bands (log weekly growth of LATENT incidence, endpoint)
LN_G = math.log(G_HAT)
HALF = 0.045
CT_LO, CT_HI = LN_G - HALF, LN_G + HALF      # continued_trend
REACC = +0.045                                # reacceleration floor
SUSTAIN = 1.02                                # peak_decline: not sharply rebounding


# ============================================================================
# 1. Reporting-rate posteriors  (Beta fitted to median + 5/95; ONE shared uniform
#    so the four country x metric rates are comonotone draw-by-draw)
# ============================================================================
def fit_beta(med, p05, p95):
    def loss(par):
        a, b = np.exp(par)
        return ((stats.beta.ppf(0.50, a, b) - med) ** 2 * 4
                + (stats.beta.ppf(0.05, a, b) - p05) ** 2
                + (stats.beta.ppf(0.95, a, b) - p95) ** 2)
    r = optimize.minimize(loss, np.log([8.0, 5.0]), method="Nelder-Mead",
                          options=dict(xatol=1e-10, fatol=1e-14, maxiter=20000))
    return tuple(np.exp(r.x))


BETA = {k: fit_beta(*v) for k, v in RHO_TARGETS.items()}
U = RNG.random(N)
RHO = {k: stats.beta.ppf(U, *BETA[k]) for k in BETA}
CV_RHO_DRC_CASES = RHO[("DRC", "cases")].std() / RHO[("DRC", "cases")].mean()

print("=" * 96)
print("SHARED MONTE-CARLO FRAME —", N, "draws, seed 20260901")
print("=" * 96)
print(f"forecast_date {FORECAST_DATE}  anchor_date {ANCHOR_DATE}  "
      f"DRC {A_CASES}/{A_DEATHS}  Uganda {UG_CASES}/{UG_DEATHS}")
print(f"horizons {[(f'+{k}', str(h), DFA[k]) for k, h in HORIZ]}")
print(f"current_week_ending {CURRENT_WEEK_ENDING}")
print("\n[rho] Beta posteriors")
for k, (a, b) in BETA.items():
    q = np.quantile(RHO[k], [0.05, 0.25, 0.50, 0.75, 0.95])
    print(f"   {k[0]:<7}{k[1]:<7} Beta({a:6.3f},{b:6.3f})  "
          f"median {q[2]:.3f}  50% [{q[1]:.3f},{q[3]:.3f}]  90% [{q[0]:.3f},{q[4]:.3f}]")
print(f"   CV(rho_DRC,cases) = {CV_RHO_DRC_CASES:.4f}  ->  ascertainment-walk "
      f"sigma_step = {0.5*CV_RHO_DRC_CASES:.4f}")

# ============================================================================
# 2. Latent DRC transmission path  (AR(1) on log weekly growth, daily resolution)
# ============================================================================
NWK = 6
x = np.empty((N, NWK))
x[:, 0] = RNG.normal(X1_MED, SIG_X1, N)
m = RNG.normal(M_MED, SIG_M, N)
for k in range(1, NWK):
    x[:, k] = AR * x[:, k - 1] + (1 - AR) * m + RNG.normal(0, SIG_STEP, N)

# two-sided regime break
u = RNG.random(N)
up = u < P_UP
dn = (u >= P_UP) & (u < P_UP + P_DOWN)
wk_start = RNG.integers(0, NWK, N)
amp = np.where(up, RNG.uniform(0.08, 0.30, N), np.where(dn, -RNG.uniform(0.08, 0.30, N), 0.0))
decay = np.where(up, 0.72, 0.80)
for k in range(NWK):
    active = (wk_start <= k) & (amp != 0)
    x[:, k] += np.where(active, amp * decay ** (k - wk_start), 0.0)

L0 = np.exp(RNG.normal(math.log(L0_MED), 0.100, N))

# daily latent incidence, day index t = -7 .. 30 (t=0 is the anchor)
rate_day = x / 7.0
DAYS = np.arange(-7, 31)
cumlog = np.zeros((N, len(DAYS)))
for i, t in enumerate(DAYS):
    if t <= 0:
        cumlog[:, i] = R_HIST * t
    else:
        wk_full, rem = divmod(t - 1, 7)
        cumlog[:, i] = rate_day[:, :wk_full].sum(axis=1) * 7 + rate_day[:, wk_full] * (rem + 1)
lam = (L0[:, None] / 7.0) * np.exp(cumlog)          # cases/day
IDX = {t: i for i, t in enumerate(DAYS)}

# ============================================================================
# 3. Numbers — DRC
# ============================================================================
sig_A = 0.5 * CV_RHO_DRC_CASES
A = np.ones(N)
new_c = np.zeros((N, 4), dtype=np.int64)
new_d = np.zeros((N, 4), dtype=np.int64)
lat_block = np.zeros((N, 4))          # latent block totals (cases), for spillover
lat_end = np.zeros((N, 4))            # latent weekly-equivalent at the block endpoint


def negbin(mean, size):
    mean = np.maximum(mean, 1e-9)
    p = size / (size + mean)
    return RNG.negative_binomial(size, p)


for j, (k, h) in enumerate(HORIZ):
    a, b = BLOCKS[k]
    A = A * np.exp(RNG.normal(0, sig_A, N))
    days = np.arange(a, b + 1)
    lb = lam[:, [IDX[t] for t in days]].sum(axis=1)
    lat_block[:, j] = lb
    lat_end[:, j] = 7.0 * lam[:, IDX[DFA[k]]]
    bk = (RNG.random(N) < 0.15 * WK[k]) * RNG.gamma(2.0, 100.0, N)
    new_c[:, j] = negbin(lb * A + bk, 20.0)

    lag = lam[:, [IDX[t] for t in days]] * 0.60 + lam[:, [IDX[t - 7] for t in days]] * 0.40
    phi = np.clip(RNG.normal(PHI0, 0.040, N) - 0.002 * k + RNG.normal(0, 0.018, N), 0.28, 0.80)
    bkd = (RNG.random(N) < 0.15 * WK[k]) * RNG.gamma(2.0, 65.0, N)
    new_d[:, j] = negbin(phi * lag.sum(axis=1) * A + bkd, 24.0)

cum_c = A_CASES + np.cumsum(new_c, axis=1)
cum_d = A_DEATHS + np.cumsum(new_d, axis=1)

# ============================================================================
# 4. Numbers — Uganda  (importation hazard scaled by the SIMULATED DRC path)
# ============================================================================
ug_new_c = np.zeros((N, 4), dtype=np.int64)
ug_new_d = np.zeros((N, 4), dtype=np.int64)
for j, (k, h) in enumerate(HORIZ):
    scale = (lat_end[:, j] / L0) ** 0.55
    p_blk = 1.0 - (1.0 - UG_HAZ) ** (WK[k] * scale)
    seed = RNG.random(N) < p_blk
    fat = RNG.random(N) < 0.30                    # fresh importation into a closed register
    extra = np.where(fat, RNG.poisson(2.2, N), RNG.poisson(0.25, N))
    ug_new_c[:, j] = seed * (1 + extra)
    # CFR for a fresh Uganda importation: Beta(3,7) -> median 0.288, 90% ~[0.11,0.52].
    # Deliberately spans Uganda's realised 2/20 = 0.10 (n=20, so a wide binomial CI),
    # the BDBV historical 0.30-0.50 (CEPI) and this outbreak's own ascertainment-
    # corrected CFR of 0.47 (section 4).
    cfr_ug = RNG.beta(3.0, 7.0, N)
    ug_new_d[:, j] = RNG.binomial(ug_new_c[:, j], cfr_ug)

ug_cum_c = UG_CASES + np.cumsum(ug_new_c, axis=1)
ug_cum_d = UG_DEATHS + np.cumsum(ug_new_d, axis=1)

# ============================================================================
# 5. Turning points
# ============================================================================
def regimes(a_k, e_next):
    la = np.log(a_k)
    reacc = la >= REACC
    cont = (la >= CT_LO) & (la < CT_HI)
    steep = la < CT_LO
    peak = steep & (e_next <= SUSTAIN)
    plat = (~reacc) & (~cont) & (~peak)
    return cont, reacc, plat, peak


tp = {}
for j, (k, h) in enumerate(HORIZ):
    p = 7.0 / DFA[k]
    a_case = (lat_end[:, j] / L0) ** p
    # latent death path: phi cancels, so the death growth ratio is a lagged blend of lam
    d_end = 0.60 * lam[:, IDX[DFA[k]]] + 0.40 * lam[:, IDX[DFA[k] - 7]]
    d_0 = 0.60 * lam[:, IDX[0]] + 0.40 * lam[:, IDX[-7]]
    a_death = (d_end / d_0) ** p
    e_next = np.exp(x[:, min(k, NWK - 1)])
    tp[("DRC", "cases", k)] = regimes(a_case, e_next)
    tp[("DRC", "deaths", k)] = regimes(a_death, e_next)
    if k == 1:
        MED_A1 = np.median(a_case)
    tp[("_med_a", "cases", k)] = np.median(a_case)
    tp[("_med_a", "deaths", k)] = np.median(a_death)

# Uganda: baseline regime is zero transmission
ug_cum_arr = ug_cum_c - UG_CASES
for j, (k, h) in enumerate(HORIZ):
    tot = ug_cum_arr[:, j]
    endblk = ug_new_c[:, j]
    mx = ug_new_c[:, :j + 1].max(axis=1)
    cont = tot == 0
    reacc = endblk >= 2
    peak = (~cont) & (~reacc) & (mx >= 3) & (endblk * 2 < mx)
    plat = (~cont) & (~reacc) & (~peak)
    tp[("Uganda", "cases", k)] = (cont, reacc, plat, peak)
    tot_d = np.cumsum(ug_new_d, axis=1)[:, j]
    endblk_d = ug_new_d[:, j]
    mx_d = ug_new_d[:, :j + 1].max(axis=1)
    cont_d = tot_d == 0
    reacc_d = endblk_d >= 2
    peak_d = (~cont_d) & (~reacc_d) & (mx_d >= 3) & (endblk_d * 2 < mx_d)
    plat_d = (~cont_d) & (~reacc_d) & (~peak_d)
    tp[("Uganda", "deaths", k)] = (cont_d, reacc_d, plat_d, peak_d)

# ============================================================================
# 6. Spillover
# ============================================================================
lat_k = lat_block / 1000.0            # thousands of confirmed cases per block
dE = np.zeros((N, 4))
for j, (k, _) in enumerate(HORIZ):
    v = np.zeros(N)
    for jj in range(3):               # the anchor week and the two before it
        v += RECENT_WK[jj] * (KER[min(k + jj, len(KER) - 1)] - KER[jj])
    for i in range(1, k + 1):
        v += lat_k[:, i - 1] * KER[k - i]
    dE[:, j] = v

spill = {}
for nb in NEIGHBOURS:
    w, q = W_I[nb], Q_I[nb]
    for j, (k, h) in enumerate(HORIZ):
        p_imp = float(np.mean(1.0 - (1.0 + w * dE[:, j] / C_REF_E) ** -0.5))
        p_loc = float(q * np.mean(1.0 - (1.0 + w * PSI[j] * dE[:, j] / C_REF_E) ** -0.5))
        spill[(nb, "imported_case", k)] = p_imp
        spill[(nb, "local_transmission", k)] = p_loc

# ============================================================================
# 7. Late reporting  (closed-form reverse-time-hazard right-truncation)
# ============================================================================
def gamma_cdf(t, mu, cv):
    shape = 1.0 / cv ** 2
    scale = mu / shape
    t = np.maximum(np.asarray(t, dtype=float), 0.0)
    return special.gammainc(shape, t / scale)


ONSETS = [CURRENT_WEEK_ENDING - timedelta(days=6 - i) for i in range(7)]
LATE_H = [(0, ANCHOR_DATE)] + [(k, h) for k, h in HORIZ]

late = {}
for (ctry, met), (mu0, cv) in DELAY.items():
    rho = RHO[(ctry, met)]
    mu = mu0 * np.exp(RNG.normal(0, 0.16, N))       # +/-16% lognormal on the mean delay
    R = {}
    for k, hd in LATE_H:
        f = np.zeros(N)
        for o in ONSETS:
            f += gamma_cdf(np.maximum((hd - o).days, 0) * np.ones(N) if False else
                           np.full(N, max((hd - o).days, 0), dtype=float), mu, cv)
        R[k] = rho * f / 7.0
    u_now = 1.0 - R[0]
    still = {k: 1.0 - R[k] for k, _ in HORIZ}
    lateinc = {}
    prev = R[0]
    for k, _ in HORIZ:
        lateinc[k] = R[k] - prev
        prev = R[k]
    late[(ctry, met)] = (u_now, lateinc, still)

# ============================================================================
# 8. Write the five CSVs
# ============================================================================
Q = [0.05, 0.25, 0.50, 0.75, 0.95]


def qs(arr):
    return np.quantile(arr, Q)


def order(v):
    v = list(v)
    for i in range(1, len(v)):
        v[i] = max(v[i], v[i - 1])
    return v


def outpath(sub):
    p = os.path.join(ROOT, "forecasts/all", sub)
    os.makedirs(p, exist_ok=True)
    return os.path.join(p, f"{FORECAST_DATE}_full.csv")


# ---- 8.1 numbers -----------------------------------------------------------
rows = []
med_new = {}
for ctry, nc, nd_, in (("DRC", new_c, new_d), ("Uganda", ug_new_c, ug_new_d)):
    for met, arr in (("cases", nc), ("deaths", nd_)):
        inc = np.cumsum(arr, axis=1)
        for j, (k, h) in enumerate(HORIZ):
            v = order([int(round(z)) for z in qs(arr[:, j])])
            med_new[(ctry, met, k)] = v[2]
            rows.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], ctry, met, "new",
                         f"+{k}", h] + [max(0, z) for z in v])
        base = ANCHOR[(ctry, met)]
        run = 0
        for j, (k, h) in enumerate(HORIZ):
            iv = order([int(round(z)) for z in qs(inc[:, j])])
            run += med_new[(ctry, met, k)]
            iv[2] = run                                       # median = anchor + sum of median new
            iv = order(iv)
            rows.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], ctry, met, "cumulative",
                         f"+{k}", h] + [base + max(0, z) for z in iv])
rows.sort(key=lambda r: (["DRC", "Uganda"].index(r[3]), ["cases", "deaths"].index(r[4]),
                         ["new", "cumulative"].index(r[5]), r[6]))
with open(outpath("numbers"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
                "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"])
    for r in rows:
        w.writerow(r[:8] + [r[10], r[9], r[11], r[8], r[12]])   # median,lo50,hi50,lo90,hi90

# ---- 8.2 turning points ----------------------------------------------------
def r2(v):
    return round(float(v), 2)


tp_rows = []
tp_val = {}
for ctry in COUNTRIES:
    for met in ("cases", "deaths"):
        for k, h in HORIZ:
            cont, reacc, plat, peak = tp[(ctry, met, k)]
            p = {"continued_trend": cont.mean(), "reacceleration": reacc.mean(),
                 "plateau": plat.mean(), "peak_decline": peak.mean()}
            # round to 2 dp, keep interior, force the three components to sum to
            # any_substantial_change = 1 - continued_trend exactly
            p = {kk: min(max(vv, 0.01), 0.96) for kk, vv in p.items()}
            s = sum(p.values())
            p = {kk: vv / s for kk, vv in p.items()}
            ct = r2(p["continued_trend"])
            ct = min(max(ct, 0.01), 0.96)
            rest = {kk: p[kk] for kk in ("plateau", "peak_decline", "reacceleration")}
            tot = sum(rest.values())
            scaled = {kk: max(0.01, round(vv / tot * (1 - ct), 2)) for kk, vv in rest.items()}
            diff = round(1 - ct - sum(scaled.values()), 2)
            if abs(diff) >= 0.005:
                big = max(scaled, key=lambda z: scaled[z])
                scaled[big] = round(scaled[big] + diff, 2)
            asc = round(1 - ct, 2)
            tp_val[(ctry, met, k)] = dict(continued_trend=ct, any_substantial_change=asc, **scaled)
        # enforce: death regime change <= case regime change at the same horizon
        if met == "deaths":
            for k, h in HORIZ:
                dv, cv = tp_val[(ctry, "deaths", k)], tp_val[(ctry, "cases", k)]
                if dv["any_substantial_change"] > cv["any_substantial_change"]:
                    tgt = cv["any_substantial_change"]
                    sc = tgt / dv["any_substantial_change"]
                    for kk in ("plateau", "peak_decline", "reacceleration"):
                        dv[kk] = max(0.01, round(dv[kk] * sc, 2))
                    dv["any_substantial_change"] = round(sum(dv[kk] for kk in
                                                            ("plateau", "peak_decline", "reacceleration")), 2)
                    dv["continued_trend"] = round(1 - dv["any_substantial_change"], 2)
for ctry in COUNTRIES:
    for met in ("cases", "deaths"):
        for ev in ("continued_trend", "any_substantial_change", "plateau",
                   "peak_decline", "reacceleration"):
            for k, h in HORIZ:
                tp_rows.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], ctry, met, ev,
                                f"+{k}", h, f"{tp_val[(ctry, met, k)][ev]:.2f}"])
with open(outpath("turning_points"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
                "event", "horizon", "horizon_date", "probability"])
    w.writerows(tp_rows)

# ---- 8.3 spillover ---------------------------------------------------------
sp_rows = []
pub = {}
for nb in sorted(NEIGHBOURS, key=lambda z: -W_I[z]):
    for ev in ("imported_case", "local_transmission"):
        prev = 0.0
        for k, h in HORIZ:
            v = max(spill[(nb, ev, k)], prev + 1e-6)
            v = min(max(v, 0.0001), 0.9)
            pub[(nb, ev, k)] = round(v, 4)
            prev = v
# local <= imported, and non-decreasing after rounding
for nb in NEIGHBOURS:
    prev_i = prev_l = 0.0
    for k, _ in HORIZ:
        pub[(nb, "imported_case", k)] = max(pub[(nb, "imported_case", k)], prev_i)
        pub[(nb, "local_transmission", k)] = min(max(pub[(nb, "local_transmission", k)], prev_l),
                                                 pub[(nb, "imported_case", k)])
        prev_i, prev_l = pub[(nb, "imported_case", k)], pub[(nb, "local_transmission", k)]
for ev in ("imported_case", "local_transmission"):
    for k, _ in HORIZ:
        prod = 1.0
        for nb in NEIGHBOURS:
            prod *= (1.0 - pub[(nb, ev, k)])
        pub[("ANY_NEIGHBOUR", ev, k)] = round(1.0 - prod, 4)
for nb in sorted(NEIGHBOURS, key=lambda z: -W_I[z]) + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        for k, h in HORIZ:
            sp_rows.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], SOURCE_COUNTRIES, nb, ev,
                            f"+{k}", h, f"{pub[(nb, ev, k)]:.4f}"])
with open(outpath("spread"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
                "neighbour_country", "event", "horizon", "horizon_date", "probability"])
    w.writerows(sp_rows)

# ---- 8.4 underreporting ----------------------------------------------------
ur_rows = []
for ctry in COUNTRIES:
    for met in ("cases", "deaths"):
        r = np.quantile(RHO[(ctry, met)], Q)              # p05,p25,p50,p75,p95
        rr = [r[2], r[1], r[3], r[0], r[4]]               # median,lo50,hi50,lo90,hi90
        ur = [1 - r[2], 1 - r[3], 1 - r[1], 1 - r[4], 1 - r[0]]
        uf = [1 / r[2], 1 / r[3], 1 / r[1], 1 / r[4], 1 / r[0]]
        ur_rows.append([FORECAST_DATE, ANCHOR_DATE, ctry, met, "reporting_rate"] +
                       [f"{v:.3f}" for v in rr])
        ur_rows.append([FORECAST_DATE, ANCHOR_DATE, ctry, met, "underreporting_rate"] +
                       [f"{v:.3f}" for v in ur])
        ur_rows.append([FORECAST_DATE, ANCHOR_DATE, ctry, met, "underreporting_factor"] +
                       [f"{v:.2f}" for v in uf])
with open(outpath("underreporting"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "country", "metric", "quantity",
                "median", "lo50", "hi50", "lo90", "hi90"])
    w.writerows(ur_rows)

# ---- 8.5 late reporting ----------------------------------------------------
lr_rows = []
LR = {}
for ctry in COUNTRIES:
    for met in ("cases", "deaths"):
        u_now, lateinc, still = late[(ctry, met)]
        qu = np.quantile(u_now, Q)
        u_pub = [round(float(v), 3) for v in [qu[2], qu[1], qu[3], qu[0], qu[4]]]
        st_pub = {}
        for k, h in HORIZ:
            qq = np.quantile(still[k], Q)
            st_pub[k] = [round(float(v), 3) for v in [qq[2], qq[1], qq[3], qq[0], qq[4]]]
        # re-derive late_report_fraction from the ROUNDED ladder so the printed
        # identities hold exactly at 3 dp; rescale each row's limits by the same factor
        lt_pub = {}
        prev = u_pub[0]
        for k, h in HORIZ:
            med = round(prev - st_pub[k][0], 3)
            qq = np.quantile(lateinc[k], Q)
            raw = [float(v) for v in [qq[2], qq[1], qq[3], qq[0], qq[4]]]
            f = med / raw[0] if raw[0] > 1e-9 else 1.0
            lt_pub[k] = [round(max(0.0, min(1.0, v * f)), 3) for v in raw]
            lt_pub[k][0] = med
            prev = st_pub[k][0]
        LR[(ctry, met)] = (u_pub, lt_pub, st_pub)
        lr_rows.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, ctry, met,
                        "unreported_this_week", "0", CURRENT_WEEK_ENDING] +
                       [f"{v:.3f}" for v in u_pub])
        for k, h in HORIZ:
            lr_rows.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, ctry, met,
                            "late_report_fraction", f"+{k}", h] +
                           [f"{v:.3f}" for v in lt_pub[k]])
        for k, h in HORIZ:
            lr_rows.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, ctry, met,
                            "still_unreported_fraction", f"+{k}", h] +
                           [f"{v:.3f}" for v in st_pub[k]])
with open(outpath("future_underreporting"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
                "quantity", "horizon", "horizon_week_ending", "median", "lo50", "hi50",
                "lo90", "hi90"])
    w.writerows(lr_rows)

# ============================================================================
# 9. Console summary (numbers quoted in the reasoning)
# ============================================================================
print("\n[numbers] DRC medians")
print(f"   {'hz':<4}{'win':<5}{'new cases':>10}{'7d-eq':>8}{'new deaths':>11}{'7d-eq':>8}"
      f"{'cum cases':>11}{'cum deaths':>12}{'cumCFR':>8}")
cc = A_CASES; dd = A_DEATHS
print(f"   {'anc':<4}{'':<5}{'':>10}{L0_MED:>8.0f}{'':>11}{'':>8}{cc:>11}{dd:>12}{dd/cc:>8.4f}")
for k, h in HORIZ:
    nc = med_new[("DRC", "cases", k)]; nd_ = med_new[("DRC", "deaths", k)]
    cc += nc; dd += nd_
    ln_ = BLOCKS[k][1] - BLOCKS[k][0] + 1
    print(f"   +{k:<3}{ln_:<5}{nc:>10}{nc*7/ln_:>8.0f}{nd_:>11}{nd_*7/ln_:>8.0f}"
          f"{cc:>11}{dd:>12}{dd/cc:>8.4f}")
inc_c_tot = cc - A_CASES; inc_d_tot = dd - A_DEATHS
print(f"   incremental reported death:case = {inc_d_tot}/{inc_c_tot} = {inc_d_tot/inc_c_tot:.4f}")
rc = np.median(RHO[("DRC", "cases")]); rd = np.median(RHO[("DRC", "deaths")])
print(f"   -> ascertainment-corrected TRUE CFR = {inc_d_tot/inc_c_tot:.4f} x {rc:.3f}/{rd:.3f} "
      f"= {inc_d_tot/inc_c_tot*rc/rd:.3f}")
print(f"   weekly-equivalent path: {L0_MED:.0f} -> " +
      " -> ".join(f"{med_new[('DRC','cases',k)]*7/(BLOCKS[k][1]-BLOCKS[k][0]+1):.0f}" for k, _ in HORIZ))
w4 = med_new[("DRC", "cases", 4)]
print(f"   average weekly growth of the median path = "
      f"({w4/L0_MED:.4f})^(7/30) = {(w4/L0_MED)**(7/30):.4f}")
print(f"   near-in-sample checks: cases(08-30) model "
      f"{A_CASES + 2*med_new[('DRC','cases',1)]/9:.0f} vs repo {CASES[date(2026,8,30)]}; "
      f"deaths(08-29) model {A_DEATHS + med_new[('DRC','deaths',1)]/9:.0f} vs repo "
      f"{DEATHS[date(2026,8,29)]}")

print("\n[numbers] Uganda per-block P(>=1 new confirmed case) and P(>=1 fatal):")
for j, (k, h) in enumerate(HORIZ):
    print(f"   +{k}: cases {np.mean(ug_new_c[:, j] > 0):.4f}   deaths {np.mean(ug_new_d[:, j] > 0):.4f}")
print(f"   4-week P(>=1 new Uganda confirmed case) = {np.mean(ug_cum_c[:, 3] > UG_CASES):.4f}")

print("\n[turning points] median latent weekly growth a_k and regime split")
for ctry in COUNTRIES:
    for met in ("cases", "deaths"):
        s = "  ".join(f"+{k}:CT {tp_val[(ctry,met,k)]['continued_trend']:.2f}/"
                      f"ASC {tp_val[(ctry,met,k)]['any_substantial_change']:.2f}/"
                      f"PL {tp_val[(ctry,met,k)]['plateau']:.2f}/"
                      f"PD {tp_val[(ctry,met,k)]['peak_decline']:.2f}/"
                      f"RE {tp_val[(ctry,met,k)]['reacceleration']:.2f}" for k, _ in HORIZ)
        print(f"   {ctry:<7}{met:<7}{s}")
print("   median a_k (DRC cases):",
      [round(tp[("_med_a", "cases", k)], 4) for k, _ in HORIZ],
      f" band continued_trend = [{math.exp(CT_LO):.4f}, {math.exp(CT_HI):.4f})")
print("   median a_k (DRC deaths):", [round(tp[("_med_a", "deaths", k)], 4) for k, _ in HORIZ])

print("\n[spillover] dE_k medians (thousand confirmed cases):",
      [round(float(np.median(dE[:, j])), 3) for j in range(4)])
for nb in sorted(NEIGHBOURS, key=lambda z: -W_I[z]):
    print(f"   {nb:<26} imported +1 {pub[(nb,'imported_case',1)]:.4f}  "
          f"+4 {pub[(nb,'imported_case',4)]:.4f}   local +4 {pub[(nb,'local_transmission',4)]:.4f}")
for ev in ("imported_case", "local_transmission"):
    mx = max(pub[(nb, ev, 4)] for nb in NEIGHBOURS)
    sm = sum(pub[(nb, ev, 4)] for nb in NEIGHBOURS)
    print(f"   ANY {ev:<20} +1 {pub[('ANY_NEIGHBOUR',ev,1)]:.4f}  "
          f"+4 {pub[('ANY_NEIGHBOUR',ev,4)]:.4f}   bounds max {mx:.4f} <= ANY <= sum {sm:.4f}")

print("\n[late reporting] medians")
for ctry in COUNTRIES:
    for met in ("cases", "deaths"):
        u_pub, lt_pub, st_pub = LR[(ctry, met)]
        s = sum(lt_pub[k][0] for k, _ in HORIZ)
        print(f"   {ctry:<7}{met:<7} u={u_pub[0]:.3f}  late " +
              "/".join(f"{lt_pub[k][0]:.3f}" for k, _ in HORIZ) +
              f"  still+4={st_pub[4][0]:.3f}   identity {s:.3f} + {st_pub[4][0]:.3f} = "
              f"{s + st_pub[4][0]:.3f} vs u {u_pub[0]:.3f}")
        urate = 1 - float(np.median(RHO[(ctry, met)]))
        print(f"          still_+4 / underreporting_rate = {st_pub[4][0]:.3f} / {urate:.3f} "
              f"= {st_pub[4][0]/urate:.3f}")

print("\nwrote:")
for sub in ("numbers", "turning_points", "spread", "underreporting", "future_underreporting"):
    print("  ", outpath(sub))
