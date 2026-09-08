#!/usr/bin/env python3
"""
Combined five-deliverable forecast set, 2026 Bundibugyo EVD outbreak (DRC + Uganda).
forecast_date 2026-09-08, anchor 2026-09-05.

ONE shared frame, ONE Monte-Carlo (N draws) feeding numbers / turning points /
spillover / Uganda, plus one comonotone reporting-rate posterior feeding
underreporting and late reporting.  Every outbreak observation entering this file
is derived in scripts/all_forecast_evidence_all_2026-09-08.py from
data/processed/*.  Method parameters are cited in
reasoning/2026-09-08_all-forecast-full.md.

Run: python3 scripts/all_forecast_full_all_2026-09-08.py
"""
import csv, json, math, random, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EV = json.load(open(ROOT / "scripts/_evidence_2026-09-08.json"))
random.seed(20260908)
N = 200_000

# ------------------------------------------------------------------ shared frame
FD = EV["forecast_date"]                      # 2026-09-08
AD = EV["anchor_date"]                        # 2026-09-05
HD = EV["horizon_dates"]                      # 09-13, 09-20, 09-27, 10-04
DFA = EV["days_from_anchor"]                  # 8, 15, 22, 29
BLK = EV["block_lengths"]                     # 8, 7, 7, 7
CWE = EV["current_week_ending"]               # 2026-09-06
HOR = ["+1", "+2", "+3", "+4"]
A_C, A_D = EV["anchor_cases_drc"], EV["anchor_deaths_drc"]      # 6604, 3175
UA_C, UA_D = EV["anchor_cases_uga"], EV["anchor_deaths_uga"]    # 20, 2
NEIGH = EV["neighbours"]
SRC = "DRC;Uganda"

# ------------------------------------------------------------------ §3 adopted regime
# ensemble over trailing-window growth estimators (weights & values: reasoning §3.5)
G_ENS = [
    (0.14, 1.06831, "1-week rolling-7 ratio 563/527"),
    (0.13, 1.10853, "weekly-Sunday 1-week ratio 572.2/516"),
    (0.13, 0.99472, "2-week rolling-7 ratio (563/569)^(1/2)"),
    (0.10, 0.98942, "matched-dow 2-week 80.43/81.29"),
    (0.10, 1.04629, "14-day rolling-7 log-linear fit"),
    (0.09, 1.13987, "10-day rolling-7 log-linear fit"),
    (0.10, 0.93828, "21-day rolling-7 log-linear fit"),
    (0.08, 0.95470, "28-day rolling-7 log-linear fit"),
    (0.07, 0.95279, "3-week ratio (563/651)^(1/3)"),
    (0.06, 1.00797, "weekly-Sunday 2-week (572.2/563)^(1/2)"),
]
assert abs(sum(w for w, *_ in G_ENS) - 1.0) < 1e-9
LN_G = sum(w * math.log(v) for w, v, _ in G_ENS)
G_HAT = math.exp(LN_G)
R_DAY = LN_G / 7.0
# Wallinga-Lipsitch gamma proxy, EVD generation time mean 15.4 d SD 9.3 d (Lancet ID 2024)
GT_MEAN, GT_SD = 15.4, 9.3
GT_K = (GT_MEAN / GT_SD) ** 2
GT_TH = GT_SD ** 2 / GT_MEAN
RT = (1 + R_DAY * GT_TH) ** GT_K

L0_ENS = [(0.28, 563.0), (0.24, 572.2), (0.16, 576.6), (0.14, 545.0), (0.10, 544.1), (0.08, 619.5)]
D0_ENS = [(0.28, 264.0), (0.24, 261.1), (0.16, 273.9), (0.14, 266.5), (0.10, 265.6), (0.08, 238.0)]
L0 = sum(w * v for w, v in L0_ENS)
D0 = sum(w * v for w, v in D0_ENS)

# forward path: hedge the measured regime ~40% of the way toward plateau (reasoning §4)
X1_MU, X1_SD = math.log(1.010), 0.112
M_MU, M_SD = math.log(0.985), 0.098
AR, STEP_SD = 0.62, 0.092
P_UP, P_DN = 0.14, 0.13
PHI0, PHI_SD, PHI_DRIFT, PHI_JIT = 0.482, 0.042, -0.001, 0.018
L0_LNSD = 0.100
NB_SIZE_C, NB_SIZE_D = 20.0, 24.0
BKLG_P, BKLG_SC_C, BKLG_SC_D = 0.13, 85.0, 57.0

# ------------------------------------------------------------------ §6 reporting-rate posteriors
def _lgamma(x): return math.lgamma(x)
def _betainc(a, b, x):
    """regularised incomplete beta, continued fraction (Numerical Recipes betacf)."""
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    lbeta = _lgamma(a + b) - _lgamma(a) - _lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lbeta) * _betacf(a, b, x) / a
    return 1.0 - math.exp(_lgamma(a + b) - _lgamma(a) - _lgamma(b)
                          + b * math.log(1 - x) + a * math.log(x)) * _betacf(b, a, 1 - x) / b
def _betacf(a, b, x):
    MAXIT, EPS, FPMIN = 300, 3e-16, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < FPMIN: d = FPMIN
    d = 1.0 / d; h = d
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN: d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN: c = FPMIN
        d = 1.0 / d; h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN: d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN: c = FPMIN
        d = 1.0 / d; de = d * c; h *= de
        if abs(de - 1.0) < EPS: break
    return h
def beta_ppf(u, a, b):
    lo, hi = 0.0, 1.0
    for _ in range(90):
        mid = 0.5 * (lo + hi)
        if _betainc(a, b, mid) < u: lo = mid
        else: hi = mid
    return 0.5 * (lo + hi)
def _b_for_median(a, med):
    """given a, solve b so that the Beta(a,b) MEDIAN equals med exactly (bisection)."""
    lo, hi = 1e-3, 400.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if beta_ppf(0.50, a, mid) > med: lo = mid     # bigger b -> smaller median
        else: hi = mid
    return 0.5 * (lo + hi)

def fit_beta(med, p05, p95):
    """Fit Beta(a,b) to a target median and 5/95 percentiles.
    b is solved so the MEDIAN is exact for every candidate a; a is then chosen to
    match the 90% interval.  Median error is therefore ~0 by construction."""
    best, ba, bb = 1e9, 1.0, 1.0
    a = 1.0
    while a < 60.0:
        b = _b_for_median(a, med)
        e = ((beta_ppf(0.05, a, b) - p05) ** 2 + (beta_ppf(0.95, a, b) - p95) ** 2)
        if e < best: best, ba, bb = e, a, b
        a *= 1.01
    # local refinement around the winner
    step = ba * 0.01
    for _ in range(30):
        improved = False
        for cand in (ba - step, ba + step):
            if cand <= 0.2: continue
            b = _b_for_median(cand, med)
            e = ((beta_ppf(0.05, cand, b) - p05) ** 2 + (beta_ppf(0.95, cand, b) - p95) ** 2)
            if e < best: best, ba, bb, improved = e, cand, b, True
        if not improved: step *= 0.5
    return ba, bb

RHO_TARGET = {
    ("DRC", "cases"):     (0.658, 0.424, 0.849),
    ("DRC", "deaths"):    (0.728, 0.512, 0.888),
    ("Uganda", "cases"):  (0.822, 0.627, 0.942),
    ("Uganda", "deaths"): (0.883, 0.708, 0.973),
}
RHO_BETA = {k: fit_beta(*v) for k, v in RHO_TARGET.items()}

# reporting-rate quantile grid (comonotone: ONE uniform drives all four)
QS = [0.05, 0.25, 0.50, 0.75, 0.95]
RHO_Q = {k: {q: beta_ppf(q, *RHO_BETA[k]) for q in QS} for k in RHO_BETA}
RHO_MED = {k: RHO_Q[k][0.50] for k in RHO_Q}
# CV of the DRC-cases posterior -> ascertainment random-walk step in the numbers model
def beta_mean_sd(a, b):
    m = a / (a + b)
    v = a * b / ((a + b) ** 2 * (a + b + 1))
    return m, math.sqrt(v)
_m, _s = beta_mean_sd(*RHO_BETA[("DRC", "cases")])
CV_RHO_C = _s / _m
ASC_STEP = 0.5 * CV_RHO_C

# ------------------------------------------------------------------ helpers
def rnorm(mu=0.0, sd=1.0): return random.gauss(mu, sd)
def rgamma(k, theta):
    if k < 1:
        return rgamma(k + 1, theta) * random.random() ** (1.0 / k)
    d = k - 1.0 / 3.0; c = 1.0 / math.sqrt(9.0 * d)
    while True:
        x = rnorm(); v = 1.0 + c * x
        if v <= 0: continue
        v = v ** 3; u = random.random()
        if u < 1.0 - 0.0331 * x ** 4: return d * v * theta
        if math.log(u) < 0.5 * x * x + d * (1.0 - v + math.log(v)): return d * v * theta
def rnegbin(mean, size):
    if mean <= 0: return 0
    lam = rgamma(size, mean / size)
    return rpois(lam)
def rpois(lam):
    if lam <= 0: return 0
    if lam < 30:
        L, k, p = math.exp(-lam), 0, 1.0
        while True:
            p *= random.random()
            if p <= L: return k
            k += 1
            if k > 2000: return k
    # normal approximation with continuity correction for large lambda
    return max(0, int(round(rnorm(lam, math.sqrt(lam)))))
def rbeta(a, b):
    x = rgamma(a, 1.0); y = rgamma(b, 1.0)
    return x / (x + y)
def q(sorted_vals, p):
    n = len(sorted_vals)
    if n == 0: return 0.0
    i = p * (n - 1); lo = int(math.floor(i)); hi = min(lo + 1, n - 1); f = i - lo
    return sorted_vals[lo] * (1 - f) + sorted_vals[hi] * f

# gamma CDF (for the reporting-delay kernels)
def gammainc_lower(s, x):
    if x <= 0: return 0.0
    if x < s + 1:
        term, tot, n = 1.0 / s, 1.0 / s, 0
        while True:
            n += 1; term *= x / (s + n); tot += term
            if abs(term) < abs(tot) * 1e-14 or n > 2000: break
        return tot * math.exp(-x + s * math.log(x) - _lgamma(s))
    # Lentz continued fraction for the upper incomplete gamma
    tiny = 1e-300
    b = x + 1 - s; c = 1 / tiny; d = 1 / b; h = d
    for i in range(1, 2000):
        an = -i * (i - s); b += 2
        d = an * d + b
        if abs(d) < tiny: d = tiny
        c = b + an / c
        if abs(c) < tiny: c = tiny
        d = 1 / d; de = d * c; h *= de
        if abs(de - 1) < 1e-14: break
    return 1.0 - math.exp(-x + s * math.log(x) - _lgamma(s)) * h
def gamma_cdf(x, mu, cv):
    k = 1.0 / cv ** 2; th = mu / k
    return gammainc_lower(k, x / th) if x > 0 else 0.0

# ==================================================================
#  MONTE CARLO — one path set feeds numbers, turning points, spillover, Uganda
# ==================================================================
KER = [0.15, 0.55, 0.85, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00]   # detected-importation kernel
REC_WK = [0.5722, 0.5160, 0.5630]     # w/e 09-06, 08-30, 08-23 weekly cases (thousands)
UG_HAZ = 0.06086                      # Jeffreys midpoint weekly importation hazard (§3.9)
UG_SCALE_EXP = 0.55

acc = {
    "new_c": [[] for _ in range(4)], "new_d": [[] for _ in range(4)],
    "cum_c": [[] for _ in range(4)], "cum_d": [[] for _ in range(4)],
    "ug_new_c": [[] for _ in range(4)], "ug_new_d": [[] for _ in range(4)],
    "ug_cum_c": [[] for _ in range(4)], "ug_cum_d": [[] for _ in range(4)],
    "a": [[] for _ in range(4)], "enext": [[] for _ in range(4)],
    "dE": [[] for _ in range(4)], "L7": [[] for _ in range(4)],
}
ug_case_blocks = []      # per-draw list of 4 block case counts (for turning points)
ug_death_blocks = []
# regime tallies, filled from the SAME draws as the numbers (one simulation, one story)
tp_counts = {i: dict(continued_trend=0, reacceleration=0, plateau=0, peak_decline=0) for i in range(4)}
tp_counts_d = {i: dict(continued_trend=0, reacceleration=0, plateau=0, peak_decline=0) for i in range(4)}
# regime bands, re-cut because the CURRENT regime is itself near-flat (reasoning §5)
CT_LO, CT_HI = 0.008, 0.055      # continued_trend  : the current mild-growth regime persists
PL_LO = -0.035                   # plateau          : net near-zero change
                                 # reacceleration   : ln a >= CT_HI
                                 # peak_decline     : ln a < PL_LO and still falling at the endpoint
assert CT_LO < LN_G < CT_HI, (CT_LO, LN_G, CT_HI)

for _ in range(N):
    # --- latent weekly log-growth path (AR(1) + two-sided regime shock)
    x = [0.0] * 6
    x[1] = rnorm(X1_MU, X1_SD)
    m = rnorm(M_MU, M_SD)
    for k in range(2, 6):
        x[k] = AR * x[k - 1] + 0.38 * m + rnorm(0, STEP_SD)
    u = random.random()
    if u < P_UP:
        mag = random.uniform(0.08, 0.30); wk0 = random.randint(1, 4); dec = 0.72
        for k in range(wk0, 6): x[k] += mag * dec ** (k - wk0)
    elif u < P_UP + P_DN:
        mag = -random.uniform(0.08, 0.30); wk0 = random.randint(1, 4); dec = 0.80
        for k in range(wk0, 6): x[k] += mag * dec ** (k - wk0)

    # --- daily latent incidence
    l0 = math.exp(rnorm(math.log(L0), L0_LNSD))
    lam = {}
    for t in range(-21, 1):                       # realised recent rate for the death lag
        lam[t] = (l0 / 7.0) * math.exp(t * LN_G / 7.0)
    cum = 0.0
    for t in range(1, 30):
        wk = min(4, (t - 1) // 7 + 1)
        cum += x[wk] / 7.0
        lam[t] = (l0 / 7.0) * math.exp(cum)

    # --- trailing-7-day latent level at each horizon endpoint (the weekly surveillance read)
    #     classified into the four regimes on the SAME draw that produces the counts
    L7_0 = sum(lam[t] for t in range(-6, 1))
    def _dlev(d):     # lagged 0.60/0.40 death level, the same latent path (phi cancels)
        return sum(0.60 * lam[t] + 0.40 * lam[t - 7] for t in range(d - 6, d + 1))
    D7_0 = _dlev(0)
    a_k, L7_k = [], []
    for i, d in enumerate(DFA):
        s = sum(lam[t] for t in range(d - 6, d + 1))
        L7_k.append(s)
        a_k.append((s / L7_0) ** (7.0 / d))
        acc["L7"][i].append(s)
        acc["a"][i].append(a_k[-1])
        en = math.exp(x[min(5, i + 2)])
        acc["enext"][i].append(en)
        la = math.log(s / L7_0) * 7.0 / d
        if la >= CT_HI:      tp_counts[i]["reacceleration"] += 1
        elif la >= CT_LO:    tp_counts[i]["continued_trend"] += 1
        elif la >= PL_LO:    tp_counts[i]["plateau"] += 1
        elif en <= 1.02:     tp_counts[i]["peak_decline"] += 1
        else:                tp_counts[i]["plateau"] += 1   # dropped then bottomed out
        lad = math.log(_dlev(d) / D7_0) * 7.0 / d
        if lad >= CT_HI:     tp_counts_d[i]["reacceleration"] += 1
        elif lad >= CT_LO:   tp_counts_d[i]["continued_trend"] += 1
        elif lad >= PL_LO:   tp_counts_d[i]["plateau"] += 1
        elif en <= 1.02:     tp_counts_d[i]["peak_decline"] += 1
        else:                tp_counts_d[i]["plateau"] += 1

    # --- observation layer: DRC
    asc = 1.0
    cc = A_C; dd = A_D
    for i in range(4):
        asc *= math.exp(rnorm(0, ASC_STEP * math.sqrt(BLK[i] / 7.0)))
        t0 = DFA[i] - BLK[i] + 1
        lam_blk = sum(lam[t] for t in range(t0, DFA[i] + 1))
        lam_lag = sum(0.60 * lam[t] + 0.40 * lam[t - 7] for t in range(t0, DFA[i] + 1))
        w = BLK[i] / 7.0
        bk_c = rgamma(2.0, BKLG_SC_C) if random.random() < BKLG_P * w else 0.0
        bk_d = rgamma(2.0, BKLG_SC_D) if random.random() < BKLG_P * w else 0.0
        nc = rnegbin(lam_blk * asc + bk_c, NB_SIZE_C)
        phi = min(0.80, max(0.28, rnorm(PHI0, PHI_SD) + PHI_DRIFT * (i + 1) + rnorm(0, PHI_JIT)))
        nd = rnegbin(phi * lam_lag * asc + bk_d, NB_SIZE_D)
        cc += nc; dd += nd
        acc["new_c"][i].append(nc); acc["new_d"][i].append(nd)
        acc["cum_c"][i].append(cc); acc["cum_d"][i].append(dd)

    # --- Uganda: fresh-importation hazard scaled by the SIMULATED DRC level
    cfr_ug = rbeta(3.0, 7.0)
    uc = UA_C; ud = UA_D
    cb, db = [], []
    for i in range(4):
        scale = (L7_k[i] / L7_0) ** UG_SCALE_EXP
        p = 1.0 - (1.0 - UG_HAZ) ** ((BLK[i] / 7.0) * scale)
        n_new = 0
        if random.random() < p:
            n_new = 1 + (rpois(2.2) if random.random() < 0.30 else rpois(0.25))
        n_dth = sum(1 for _ in range(n_new) if random.random() < cfr_ug)
        uc += n_new; ud += n_dth
        cb.append(n_new); db.append(n_dth)
        acc["ug_new_c"][i].append(n_new); acc["ug_new_d"][i].append(n_dth)
        acc["ug_cum_c"][i].append(uc); acc["ug_cum_d"][i].append(ud)
    ug_case_blocks.append(cb); ug_death_blocks.append(db)

    # --- spillover: incremental exportation pressure (thousands of confirmed cases)
    fwd = [sum(lam[t] for t in range(DFA[i] - BLK[i] + 1, DFA[i] + 1)) / 1000.0 for i in range(4)]
    for k in range(1, 5):
        dE = 0.0
        for j in range(3):
            dE += REC_WK[j] * (KER[min(k + j, len(KER) - 1)] - KER[j])
        for j in range(1, k + 1):
            dE += fwd[j - 1] * KER[k - j]
        acc["dE"][k - 1].append(dE)

for key in acc:
    for i in range(4):
        acc[key][i].sort()

# ==================================================================
#  3.1 NUMBERS
# ==================================================================
def band(v):  return (q(v, 0.05), q(v, 0.25), q(v, 0.50), q(v, 0.75), q(v, 0.95))

rows_num = []
med_new_c = [int(round(q(acc["new_c"][i], 0.50))) for i in range(4)]
med_new_d = [int(round(q(acc["new_d"][i], 0.50))) for i in range(4)]

def emit_numbers(country, metric, new_key, cum_key, anchor, med_new):
    """bands on the cumulative INCREMENT so cumulative >= anchor by construction;
    medians re-set to anchor + running sum of the published weekly-new medians."""
    out = []
    for i in range(4):
        v = acc[new_key][i]
        lo90, lo50, med, hi50, hi90 = band(v)
        med = med_new[i]
        vals = sorted([max(0, int(round(z))) for z in (lo90, lo50, med, hi50, hi90)])
        out.append(dict(country=country, metric=metric, type="new", h=i,
                        median=med, lo50=max(vals[1], 0), hi50=vals[3],
                        lo90=vals[0], hi90=max(vals[4], med, 1 if med == 0 and metric == "cases" and country == "Uganda" else vals[4])))
    run = 0
    for i in range(4):
        inc = [acc[cum_key][i][j] - anchor for j in range(len(acc[cum_key][i]))]
        inc.sort()
        lo90, lo50, _, hi50, hi90 = band(inc)
        run += med_new[i]
        out.append(dict(country=country, metric=metric, type="cumulative", h=i,
                        median=anchor + run,
                        lo50=anchor + max(0, int(round(lo50))), hi50=anchor + int(round(hi50)),
                        lo90=anchor + max(0, int(round(lo90))), hi90=anchor + int(round(hi90))))
    return out

rows_num += emit_numbers("DRC", "cases", "new_c", "cum_c", A_C, med_new_c)
rows_num += emit_numbers("DRC", "deaths", "new_d", "cum_d", A_D, med_new_d)
ug_med_c = [int(round(q(acc["ug_new_c"][i], 0.50))) for i in range(4)]
ug_med_d = [int(round(q(acc["ug_new_d"][i], 0.50))) for i in range(4)]
rows_num += emit_numbers("Uganda", "cases", "ug_new_c", "ug_cum_c", UA_C, ug_med_c)
rows_num += emit_numbers("Uganda", "deaths", "ug_new_d", "ug_cum_d", UA_D, ug_med_d)

# enforce ordering & the cumulative identity exactly
for r in rows_num:
    lo90, lo50, med, hi50, hi90 = r["lo90"], r["lo50"], r["median"], r["hi50"], r["hi90"]
    lo50 = min(lo50, med); lo90 = min(lo90, lo50)
    hi50 = max(hi50, med); hi90 = max(hi90, hi50)
    r.update(lo90=lo90, lo50=lo50, hi50=hi50, hi90=hi90)

# ==================================================================
#  3.2 TURNING POINTS
# ==================================================================
# regime bands, re-cut because the CURRENT regime is itself near-flat (reasoning §5)
CT_LO, CT_HI = 0.008, 0.055      # continued_trend  : the current mild-growth regime persists
PL_LO = -0.035                   # plateau          : net near-zero change
                                 # reacceleration   : ln a >= CT_HI
                                 # peak_decline     : ln a < PL_LO and still falling at the endpoint
assert CT_LO < LN_G < CT_HI, (CT_LO, LN_G, CT_HI)

tp = {}
for i in range(4):
    ct = re_ = pl = pd_ = 0
    A = acc["a"][i]; E = acc["enext"][i]
    # a and enext were sorted independently above, so recompute pairwise from raw draws
    tp[i] = None
tp_counts = {i: dict(continued_trend=0, reacceleration=0, plateau=0, peak_decline=0) for i in range(4)}

# re-run the (cheap) latent-path part paired, so a_k and e_{k+1} stay draw-aligned
random.seed(20260908)
lat_paths = []
for _ in range(N):
    x = [0.0] * 6
    x[1] = rnorm(X1_MU, X1_SD)
    m = rnorm(M_MU, M_SD)
    for k in range(2, 6):
        x[k] = AR * x[k - 1] + 0.38 * m + rnorm(0, STEP_SD)
    u = random.random()
    if u < P_UP:
        mag = random.uniform(0.08, 0.30); wk0 = random.randint(1, 4); dec = 0.72
        for k in range(wk0, 6): x[k] += mag * dec ** (k - wk0)
    elif u < P_UP + P_DN:
        mag = -random.uniform(0.08, 0.30); wk0 = random.randint(1, 4); dec = 0.80
        for k in range(wk0, 6): x[k] += mag * dec ** (k - wk0)
    l0 = math.exp(rnorm(math.log(L0), L0_LNSD))
    lam = {}
    for t in range(-14, 1):
        lam[t] = (l0 / 7.0) * math.exp(t * LN_G / 7.0)
    cum = 0.0
    for t in range(1, 30):
        wk = min(4, (t - 1) // 7 + 1); cum += x[wk] / 7.0
        lam[t] = (l0 / 7.0) * math.exp(cum)
    L7_0 = sum(lam[t] for t in range(-6, 1))
    aa, ee = [], []
    for i, d in enumerate(DFA):
        s = sum(lam[t] for t in range(d - 6, d + 1))
        aa.append(math.log(s / L7_0) * 7.0 / d)
        ee.append(math.exp(x[min(5, i + 2)]))
    lat_paths.append((aa, ee))
    for i in range(4):
        la, en = aa[i], ee[i]
        if la >= CT_HI:                      tp_counts[i]["reacceleration"] += 1
        elif la >= CT_LO:                    tp_counts[i]["continued_trend"] += 1
        elif la >= PL_LO:                    tp_counts[i]["plateau"] += 1
        elif en <= 1.02:                     tp_counts[i]["peak_decline"] += 1
        else:                                tp_counts[i]["plateau"] += 1   # dropped then bottomed

# deaths: the SAME latent regime, smoothed by the 0.60/0.40 lag blend (phi cancels)
tp_counts_d = {i: dict(continued_trend=0, reacceleration=0, plateau=0, peak_decline=0) for i in range(4)}
random.seed(20260908)
for _ in range(N):
    x = [0.0] * 6
    x[1] = rnorm(X1_MU, X1_SD)
    m = rnorm(M_MU, M_SD)
    for k in range(2, 6):
        x[k] = AR * x[k - 1] + 0.38 * m + rnorm(0, STEP_SD)
    u = random.random()
    if u < P_UP:
        mag = random.uniform(0.08, 0.30); wk0 = random.randint(1, 4); dec = 0.72
        for k in range(wk0, 6): x[k] += mag * dec ** (k - wk0)
    elif u < P_UP + P_DN:
        mag = -random.uniform(0.08, 0.30); wk0 = random.randint(1, 4); dec = 0.80
        for k in range(wk0, 6): x[k] += mag * dec ** (k - wk0)
    l0 = math.exp(rnorm(math.log(L0), L0_LNSD))
    lam = {}
    for t in range(-21, 1):
        lam[t] = (l0 / 7.0) * math.exp(t * LN_G / 7.0)
    cum = 0.0
    for t in range(1, 30):
        wk = min(4, (t - 1) // 7 + 1); cum += x[wk] / 7.0
        lam[t] = (l0 / 7.0) * math.exp(cum)
    def dlev(d):
        return sum(0.60 * lam[t] + 0.40 * lam[t - 7] for t in range(d - 6, d + 1))
    D7_0 = dlev(0)
    for i, d in enumerate(DFA):
        la = math.log(dlev(d) / D7_0) * 7.0 / d
        en = math.exp(x[min(5, i + 2)])
        if la >= CT_HI:                      tp_counts_d[i]["reacceleration"] += 1
        elif la >= CT_LO:                    tp_counts_d[i]["continued_trend"] += 1
        elif la >= PL_LO:                    tp_counts_d[i]["plateau"] += 1
        elif en <= 1.02:                     tp_counts_d[i]["peak_decline"] += 1
        else:                                tp_counts_d[i]["plateau"] += 1

def norm_regimes(cnt, floor=0.01):
    p = {k: v / N for k, v in cnt.items()}
    for k in p: p[k] = min(0.97, max(floor, p[k]))
    s = sum(p.values())
    p = {k: v / s for k, v in p.items()}
    r = {k: round(v, 2) for k, v in p.items()}
    # make the four rounded regimes sum to exactly 1.00
    order = sorted(r, key=lambda k: -p[k])
    diff = round(1.0 - sum(r.values()), 2)
    j = 0
    while abs(diff) > 1e-9 and j < 40:
        k = order[j % len(order)]
        step = 0.01 if diff > 0 else -0.01
        if 0.01 <= r[k] + step <= 0.97:
            r[k] = round(r[k] + step, 2); diff = round(diff - step, 2)
        j += 1
    return r

TP = {("DRC", "cases"): [norm_regimes(tp_counts[i]) for i in range(4)],
      ("DRC", "deaths"): [norm_regimes(tp_counts_d[i]) for i in range(4)]}

# Uganda: baseline regime = zero transmission (79 days at forecast_date)
def uganda_regimes(blocks):
    cnt = {i: dict(continued_trend=0, reacceleration=0, plateau=0, peak_decline=0) for i in range(4)}
    for b in blocks:
        for i in range(4):
            pre = b[:i + 1]
            if sum(pre) == 0:            cnt[i]["continued_trend"] += 1
            elif b[i] >= 2:              cnt[i]["reacceleration"] += 1
            elif max(pre) >= 3 and b[i] <= max(pre) / 2.0:
                                         cnt[i]["peak_decline"] += 1
            else:                        cnt[i]["plateau"] += 1
    return [norm_regimes(cnt[i]) for i in range(4)]
TP[("Uganda", "cases")] = uganda_regimes(ug_case_blocks)
TP[("Uganda", "deaths")] = uganda_regimes(ug_death_blocks)

# enforce: death any_substantial_change <= case any_substantial_change at every horizon
for country in ("DRC", "Uganda"):
    for i in range(4):
        pc, pdd = TP[(country, "cases")][i], TP[(country, "deaths")][i]
        asc_c = round(1.0 - pc["continued_trend"], 2)
        asc_d = round(1.0 - pdd["continued_trend"], 2)
        if asc_d > asc_c:
            shift = round(asc_d - asc_c, 2)
            pdd["continued_trend"] = round(pdd["continued_trend"] + shift, 2)
            for k in sorted(("reacceleration", "plateau", "peak_decline"), key=lambda z: -pdd[z]):
                take = min(shift, round(pdd[k] - 0.01, 2))
                if take > 0:
                    pdd[k] = round(pdd[k] - take, 2); shift = round(shift - take, 2)
                if shift <= 0: break

# ==================================================================
#  3.3 SPILLOVER
# ==================================================================
W = {"South Sudan": 1.00, "Rwanda": 0.77, "Tanzania": 0.50, "Kenya": 0.45,
     "Burundi": 0.34, "Central African Republic": 0.32, "Republic of the Congo": 0.20,
     "Zambia": 0.16, "Angola": 0.135}
Q = {"South Sudan": 0.45, "Rwanda": 0.25, "Tanzania": 0.28, "Kenya": 0.22,
     "Burundi": 0.35, "Central African Republic": 0.45, "Republic of the Congo": 0.35,
     "Zambia": 0.28, "Angola": 0.30}
PSI = [0.15, 0.35, 0.62, 0.85]
ALPHA = 0.5
SUMW = sum(W.values())
# realised-base-rate calibration: elapsed exportation exposure to the anchor
NOT_ELAPSED = sum(REC_WK[j] * (1 - KER[j]) for j in range(3))
E_EFF = (A_C / 1000.0) - NOT_ELAPSED
E_POIS = SUMW * E_EFF
C_REF = 0.5 / E_POIS
PPC = 1 - (1 + SUMW * E_EFF / E_POIS) ** (-ALPHA)

dE_med = [q(acc["dE"][i], 0.50) for i in range(4)]
spread = {}
for nb in NEIGH:
    wi, qi = W[nb], Q[nb]
    imp, loc = [], []
    for k in range(4):
        s_i = s_l = 0.0
        for dE in acc["dE"][k]:
            s_i += 1 - (1 + wi * dE / E_POIS) ** (-ALPHA)
            s_l += qi * (1 - (1 + wi * PSI[k] * dE / E_POIS) ** (-ALPHA))
        imp.append(s_i / N); loc.append(s_l / N)
    for arr in (imp, loc):
        for k in range(1, 4): arr[k] = max(arr[k], arr[k - 1])
    for k in range(4): loc[k] = min(loc[k], imp[k])
    spread[nb] = dict(imported_case=[round(v, 4) for v in imp],
                      local_transmission=[round(v, 4) for v in loc])
# ANY from the PUBLISHED rounded per-neighbour values so the identity is exact as printed
any_row = {}
for ev in ("imported_case", "local_transmission"):
    vals = []
    for k in range(4):
        p = 1.0
        for nb in NEIGH: p *= (1 - spread[nb][ev][k])
        vals.append(round(1 - p, 4))
    for k in range(1, 4): vals[k] = max(vals[k], vals[k - 1])
    any_row[ev] = vals
for k in range(4):
    any_row["local_transmission"][k] = min(any_row["local_transmission"][k], any_row["imported_case"][k])

# ==================================================================
#  3.4 UNDERREPORTING
# ==================================================================
rows_ur = []
for (country, metric), qq in RHO_Q.items():
    rr = {p: qq[p] for p in QS}
    rows_ur.append((country, metric, "reporting_rate",
                    round(rr[0.50], 3), round(rr[0.25], 3), round(rr[0.75], 3),
                    round(rr[0.05], 3), round(rr[0.95], 3)))
    rows_ur.append((country, metric, "underreporting_rate",
                    round(1 - rr[0.50], 3), round(1 - rr[0.75], 3), round(1 - rr[0.25], 3),
                    round(1 - rr[0.95], 3), round(1 - rr[0.05], 3)))
    rows_ur.append((country, metric, "underreporting_factor",
                    round(1 / rr[0.50], 2), round(1 / rr[0.75], 2), round(1 / rr[0.25], 2),
                    round(1 / rr[0.95], 2), round(1 / rr[0.05], 2)))

# ==================================================================
#  3.5 LATE REPORTING (w/e 2026-09-06 cohort)
# ==================================================================
DELAY = {("DRC", "cases"): (10.6, 0.72), ("DRC", "deaths"): (7.9, 0.88),
         ("Uganda", "cases"): (7.0, 0.65), ("Uganda", "deaths"): (5.0, 0.80)}
cwe = dt.date.fromisoformat(CWE)
ONSETS = [cwe - dt.timedelta(days=j) for j in range(7)]
anchor_d = dt.date.fromisoformat(AD)
HW = [dt.date.fromisoformat(h) for h in HD]

def R_of(t_date, rho, mu, cv):
    return rho * sum(gamma_cdf((t_date - o).days, mu, cv) for o in ONSETS) / 7.0

lr_draws = {}
for key, (mu0, cv) in DELAY.items():
    a, b = RHO_BETA[key]
    U, S = [], [[] for _ in range(4)]
    ST = [[] for _ in range(4)]
    for _ in range(30000):
        rho = beta_ppf(random.random(), a, b)
        mu = mu0 * math.exp(rnorm(0, 0.16))          # +-16% lognormal on the delay mean
        R0 = R_of(anchor_d, rho, mu, cv)
        Rk = [R_of(h, rho, mu, cv) for h in HW]
        U.append(1 - R0)
        prev = R0
        for k in range(4):
            S[k].append(Rk[k] - prev); prev = Rk[k]
            ST[k].append(1 - Rk[k])
    U.sort()
    for k in range(4): S[k].sort(); ST[k].sort()
    lr_draws[key] = (U, S, ST)

rows_lr = []
for key in (("DRC", "cases"), ("DRC", "deaths"), ("Uganda", "cases"), ("Uganda", "deaths")):
    U, S, ST = lr_draws[key]
    u_med = round(q(U, 0.50), 3)
    st_med = [round(q(ST[k], 0.50), 3) for k in range(4)]
    for k in range(1, 4): st_med[k] = min(st_med[k], st_med[k - 1])
    st_med[0] = min(st_med[0], u_med)
    # published late_report medians re-derived from the ROUNDED ladder so identities are exact
    lad = [u_med] + st_med
    late_med = [round(lad[k] - lad[k + 1], 3) for k in range(4)]
    rows_lr.append((key[0], key[1], "unreported_this_week", 0, CWE,
                    u_med, round(q(U, 0.25), 3), round(q(U, 0.75), 3),
                    round(q(U, 0.05), 3), round(q(U, 0.95), 3)))
    for k in range(4):
        raw = q(S[k], 0.50)
        sc = (late_med[k] / raw) if raw > 1e-9 else 1.0
        lo50, hi50 = q(S[k], 0.25) * sc, q(S[k], 0.75) * sc
        lo90, hi90 = q(S[k], 0.05) * sc, q(S[k], 0.95) * sc
        vals = sorted([lo90, lo50, late_med[k], hi50, hi90])
        rows_lr.append((key[0], key[1], "late_report_fraction", k + 1, HD[k],
                        late_med[k], round(min(vals[1], late_med[k]), 3), round(max(vals[3], late_med[k]), 3),
                        round(min(vals[0], late_med[k]), 3), round(max(vals[4], late_med[k]), 3)))
    for k in range(4):
        rows_lr.append((key[0], key[1], "still_unreported_fraction", k + 1, HD[k],
                        st_med[k], round(q(ST[k], 0.25), 3), round(q(ST[k], 0.75), 3),
                        round(q(ST[k], 0.05), 3), round(q(ST[k], 0.95), 3)))

# ==================================================================
#  WRITE
# ==================================================================
def wr(path, header, rows):
    p = ROOT / path; p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)
    print("wrote", path, f"({len(rows)} data rows)")

wr(f"forecasts/all/numbers/{FD}_full.csv",
   ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
    "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"],
   [[FD, AD, DFA[r["h"]], r["country"], r["metric"], r["type"], HOR[r["h"]], HD[r["h"]],
     r["median"], r["lo50"], r["hi50"], r["lo90"], r["hi90"]] for r in rows_num])

tp_rows = []
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        P = TP[(country, metric)]
        for ev in ("continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"):
            for i in range(4):
                v = round(1.0 - P[i]["continued_trend"], 2) if ev == "any_substantial_change" else P[i][ev]
                tp_rows.append([FD, AD, DFA[i], country, metric, ev, HOR[i], HD[i], f"{v:.2f}"])
wr(f"forecasts/all/turning_points/{FD}_full.csv",
   ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "event",
    "horizon", "horizon_date", "probability"], tp_rows)

sp_rows = []
order = sorted(NEIGH, key=lambda n: -spread[n]["imported_case"][3])
for nb in order:
    for ev in ("imported_case", "local_transmission"):
        for i in range(4):
            sp_rows.append([FD, AD, DFA[i], SRC, nb, ev, HOR[i], HD[i], f"{spread[nb][ev][i]:.4f}"])
for ev in ("imported_case", "local_transmission"):
    for i in range(4):
        sp_rows.append([FD, AD, DFA[i], SRC, "ANY_NEIGHBOUR", ev, HOR[i], HD[i], f"{any_row[ev][i]:.4f}"])
wr(f"forecasts/all/spread/{FD}_full.csv",
   ["forecast_date", "anchor_date", "days_from_anchor", "source_countries", "neighbour_country",
    "event", "horizon", "horizon_date", "probability"], sp_rows)

wr(f"forecasts/all/underreporting/{FD}_full.csv",
   ["forecast_date", "anchor_date", "country", "metric", "quantity",
    "median", "lo50", "hi50", "lo90", "hi90"],
   [[FD, AD, c, m, qy,
     f"{md:.3f}" if qy != "underreporting_factor" else f"{md:.2f}",
     f"{l5:.3f}" if qy != "underreporting_factor" else f"{l5:.2f}",
     f"{h5:.3f}" if qy != "underreporting_factor" else f"{h5:.2f}",
     f"{l9:.3f}" if qy != "underreporting_factor" else f"{l9:.2f}",
     f"{h9:.3f}" if qy != "underreporting_factor" else f"{h9:.2f}"]
    for (c, m, qy, md, l5, h5, l9, h9) in rows_ur])

wr(f"forecasts/all/future_underreporting/{FD}_full.csv",
   ["forecast_date", "anchor_date", "current_week_ending", "country", "metric", "quantity",
    "horizon", "horizon_week_ending", "median", "lo50", "hi50", "lo90", "hi90"],
   [[FD, AD, CWE, c, m, qy, (f"+{h}" if h else "0"), hw,
     f"{md:.3f}", f"{l5:.3f}", f"{h5:.3f}", f"{l9:.3f}", f"{h9:.3f}"]
    for (c, m, qy, h, hw, md, l5, h5, l9, h9) in rows_lr])

# ==================================================================
#  DIAGNOSTIC PRINTOUT
# ==================================================================
print("\n" + "=" * 92)
print("ADOPTED REGIME")
print("=" * 92)
for w, v, lbl in G_ENS:
    print(f"  {w:.2f} x ln({v:.5f}) = {w*math.log(v):+.6f}   # {lbl}")
print(f"  -> ln g_hat = {LN_G:+.6f}   g_hat = {G_HAT:.5f}/week   r = {R_DAY:+.6f}/day")
print(f"  Wallinga-Lipsitch Rt proxy (GT mean {GT_MEAN} SD {GT_SD}, k={GT_K:.4f}, th={GT_TH:.4f}) = {RT:.4f}")
print(f"  L0 = {L0:.2f}/week ({L0/7:.2f}/day)   D0 = {D0:.2f}/week ({D0/7:.2f}/day)")
print(f"  phi0 = {PHI0}; anchor check phi0*(0.60*L0 + 0.40*L0/g_hat) = "
      f"{PHI0*(0.60*L0+0.40*L0/G_HAT):.1f} vs measured D0 {D0:.1f} "
      f"({100*(PHI0*(0.60*L0+0.40*L0/G_HAT)/D0-1):+.1f}%)")
print(f"  rho posteriors: " + ", ".join(f"{k[0]}/{k[1]} Beta({a:.3f},{b:.3f}) med {RHO_MED[k]:.3f}"
                                        for k, (a, b) in RHO_BETA.items()))
print(f"  CV(rho_DRC,cases) = {CV_RHO_C:.4f} -> ascertainment RW step {ASC_STEP:.4f}")
print(f"  regime bands: reaccel >= {CT_HI}; continued_trend [{CT_LO},{CT_HI}); "
      f"plateau [{PL_LO},{CT_LO}); peak_decline < {PL_LO} and e_next<=1.02")

print("\nNUMBERS median path (DRC)")
print("  hor  win  new_cases  7d-eq  new_deaths  7d-eq  cum_cases  cum_deaths  cumCFR")
cc, dd = A_C, A_D
for i in range(4):
    cc += med_new_c[i]; dd += med_new_d[i]
    print(f"  {HOR[i]}   {BLK[i]}d  {med_new_c[i]:>8}  {med_new_c[i]*7/BLK[i]:>6.0f}  "
          f"{med_new_d[i]:>9}  {med_new_d[i]*7/BLK[i]:>6.0f}  {cc:>9}  {dd:>10}  {dd/cc:.4f}")
inc_c = cc - A_C; inc_d = dd - A_D
print(f"  incremental reported death:case over the window = {inc_d}/{inc_c} = {inc_d/inc_c:.4f}")
print(f"  ascertainment-corrected true CFR = {inc_d/inc_c:.4f} x "
      f"{RHO_MED[('DRC','cases')]:.3f}/{RHO_MED[('DRC','deaths')]:.3f} = "
      f"{inc_d/inc_c*RHO_MED[('DRC','cases')]/RHO_MED[('DRC','deaths')]:.4f}")
wk_eq = [med_new_c[i]*7/BLK[i] for i in range(4)]
print(f"  weekly-equivalent case path {L0:.0f} -> " + " -> ".join(f"{v:.0f}" for v in wk_eq)
      + f"   mean {((wk_eq[3]/L0)**(7/DFA[3])-1)*100:+.2f}%/week")

print("\nTURNING POINTS")
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        P = TP[(country, metric)]
        print(f"  {country}/{metric}: " + " | ".join(
            f"{HOR[i]} ct {P[i]['continued_trend']:.2f} pl {P[i]['plateau']:.2f} "
            f"pd {P[i]['peak_decline']:.2f} re {P[i]['reacceleration']:.2f} "
            f"asc {1-P[i]['continued_trend']:.2f}" for i in range(4)))
print("  median a_k (DRC cases, weekly-equivalent):",
      [round(math.exp(q(sorted(p[0][i] for p in lat_paths), 0.50)), 4) for i in range(4)])
print("  P(level materially below now) = plateau? no -> peak_decline only:",
      [round(TP[("DRC","cases")][i]["peak_decline"], 2) for i in range(4)])

print("\nSPILLOVER")
print(f"  not-yet-elapsed share of the 3 most recent weeks = {NOT_ELAPSED:.4f} k cases")
print(f"  elapsed exportation exposure E_eff = {A_C/1000:.3f} - {NOT_ELAPSED:.4f} = {E_EFF:.4f} k cases")
print(f"  sum w = {SUMW:.3f}; Poisson exposure E = {E_POIS:.4f}; Jeffreys c_ref = {C_REF:.5f}")
print(f"  retrospective posterior-predictive P(>=1 importation already) = {PPC:.4f}")
print(f"  median dE_k (k cases) = " + ", ".join(f"{v:.4f}" for v in dE_med))
for nb in order:
    print(f"    {nb:<27} w={W[nb]:.3f} q={Q[nb]:.2f}  imported "
          + "/".join(f"{v:.4f}" for v in spread[nb]["imported_case"])
          + "  local " + "/".join(f"{v:.4f}" for v in spread[nb]["local_transmission"]))
print("    ANY_NEIGHBOUR                            imported "
      + "/".join(f"{v:.4f}" for v in any_row["imported_case"])
      + "  local " + "/".join(f"{v:.4f}" for v in any_row["local_transmission"]))
for k in range(4):
    mx = max(spread[nb]["imported_case"][k] for nb in NEIGH)
    sm = sum(spread[nb]["imported_case"][k] for nb in NEIGH)
    print(f"    +{k+1} bounds imported: max {mx:.4f} <= ANY {any_row['imported_case'][k]:.4f} <= sum {sm:.4f}")

print("\nUNDERREPORTING")
for (c, m, qy, md, l5, h5, l9, h9) in rows_ur:
    print(f"  {c:<7} {m:<7} {qy:<22} {md} [{l5}, {h5}] ({l9}, {h9})")

print("\nLATE REPORTING")
for (c, m, qy, h, hw, md, l5, h5, l9, h9) in rows_lr:
    print(f"  {c:<7} {m:<7} {qy:<27} h{h} {hw}  {md:.3f} [{l5:.3f},{h5:.3f}] ({l9:.3f},{h9:.3f})")

print("\nUGANDA per-block P(>=1 new confirmed case) from the sim:")
for i in range(4):
    p = sum(1 for v in acc["ug_new_c"][i] if v > 0) / N
    pd4 = sum(1 for v in acc["ug_new_d"][i] if v > 0) / N
    print(f"  {HOR[i]}: P(>=1 case) {p:.4f}   P(>=1 fatal) {pd4:.4f}")
p_any4 = sum(1 for j in range(N) if sum(ug_case_blocks[j]) > 0) / N
print(f"  4-week P(>=1 new confirmed Uganda case) = {p_any4:.4f}")

json.dump(dict(g_hat=G_HAT, rt=RT, L0=L0, D0=D0, c_ref=C_REF, E_pois=E_POIS,
               dE_med=dE_med, cum_c=cc, cum_d=dd, rho_med={f"{k[0]}|{k[1]}": v for k, v in RHO_MED.items()},
               ug_p4=p_any4, not_elapsed=NOT_ELAPSED, e_eff=E_EFF, cv_rho=CV_RHO_C,
               med_new_c=med_new_c, med_new_d=med_new_d, wk_eq=wk_eq),
          open(ROOT / "scripts/_forecast_2026-09-08.json", "w"), indent=1)
print("\nwrote scripts/_forecast_2026-09-08.json")
