#!/usr/bin/env python3
"""
2026 Bundibugyo EVD outbreak (DR Congo + cross-border Uganda)
COMBINED forecast pass — all five deliverables from ONE shared Monte-Carlo frame.

forecast_date = 2026-08-25   anchor_date = 2026-08-21

Writes:
  forecasts/all/numbers/2026-08-25_full.csv
  forecasts/all/turning_points/2026-08-25_full.csv
  forecasts/all/spread/2026-08-25_full.csv
  forecasts/all/underreporting/2026-08-25_full.csv
  forecasts/all/future_underreporting/2026-08-25_full.csv

Every outbreak input is produced by scripts/all_forecast_evidence_all_2026-08-25.py
from data/processed/ only.  Method / parameter sources are cited in
reasoning/2026-08-25_all-forecast-full.md §1.2.
"""

import csv
import os
import datetime as dt
import numpy as np
from scipy import stats, optimize

RNG = np.random.default_rng(20260825)
N = 200_000
ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"

# ============================================================================
# SHARED FRAME  (identical in every CSV that carries the field)
# ============================================================================
FORECAST_DATE = "2026-08-25"
ANCHOR_DATE = "2026-08-21"
CURRENT_WEEK_ENDING = "2026-08-23"
HORIZ = ["2026-08-30", "2026-09-06", "2026-09-13", "2026-09-20"]
DFA = [9, 16, 23, 30]                       # days from anchor
BLOCK = [9, 7, 7, 7]                        # block length in days (tiles the window)
W = [b / 7.0 for b in BLOCK]                # block length in weeks

ANCHOR = {("DRC", "cases"): 5458, ("DRC", "deaths"): 2606,
          ("Uganda", "cases"): 20, ("Uganda", "deaths"): 2}

# --- measured current state (all from the evidence script) -------------------
L0_HAT = 624.2          # latent weekly reported confirmed cases at the anchor
PREV_WEEK = 640.0       # w/e 2026-08-16, exact obs-to-obs
G_HAT_C = 1.0278        # case current-regime weekly growth (ensemble)
G_HAT_D = 0.9897        # death current-regime weekly growth (same ensemble weights)
PHI0 = 0.525            # deaths_wk = phi*(0.60*cases_wk + 0.40*cases_{wk-1})
UG_HAZ = 0.0641         # Uganda weekly importation hazard (Jeffreys midpoint)

# ============================================================================
# 1.  UNDERREPORTING POSTERIOR  (deliverable 3.4) — drawn FIRST because the
#     numbers simulation and the late-reporting nowcast both consume it.
# ============================================================================
def fit_beta(med, p05, p95):
    """Beta(a,b) matching a target median and 5/95 percentiles (least squares)."""
    def loss(z):
        a, b = np.exp(z)
        d = stats.beta(a, b)
        return ((d.ppf(0.50) - med) ** 2 * 4 + (d.ppf(0.05) - p05) ** 2
                + (d.ppf(0.95) - p95) ** 2)
    m = med * (1 - med)
    v = ((p95 - p05) / 3.29) ** 2
    k0 = max(m / v - 1, 1.5)
    z0 = np.log([med * k0, (1 - med) * k0])
    r = optimize.minimize(loss, z0, method="Nelder-Mead",
                          options=dict(maxiter=20000, xatol=1e-10, fatol=1e-14))
    return tuple(np.exp(r.x))


RHO_TARGETS = {
    # country, metric : (median, p05, p95) reporting rate = reported / true
    ("DRC", "cases"):    (0.615, 0.385, 0.815),
    ("DRC", "deaths"):   (0.700, 0.480, 0.870),
    ("Uganda", "cases"): (0.836, 0.645, 0.950),
    ("Uganda", "deaths"): (0.895, 0.725, 0.980),
}
BETA = {k: fit_beta(*v) for k, v in RHO_TARGETS.items()}

# ONE shared uniform => the four rates are comonotone, so every transform stays
# coherent draw-by-draw and the same draws feed §3.1 and §3.5.
U_RHO = RNG.random(N)
RHO = {k: stats.beta(*BETA[k]).ppf(U_RHO) for k in BETA}

CV_RHO_DRC_CASES = RHO[("DRC", "cases")].std() / RHO[("DRC", "cases")].mean()
SIGMA_ASC = 0.5 * CV_RHO_DRC_CASES          # ascertainment random-walk step

print(f"underreporting: CV(rho_DRC,cases) = {CV_RHO_DRC_CASES:.4f} "
      f"-> sigma_ascertainment_step = {SIGMA_ASC:.4f}")
for k, (a, b) in BETA.items():
    q = np.quantile(RHO[k], [0.05, 0.25, 0.50, 0.75, 0.95])
    print(f"   {k[0]:6s} {k[1]:6s} Beta({a:.2f},{b:.2f})  "
          f"median {q[2]:.3f} [50% {q[1]:.3f}-{q[3]:.3f}] (90% {q[0]:.3f}-{q[4]:.3f})")

# ============================================================================
# 2.  LATENT TRANSMISSION PATH  (drives numbers, turning points, spillover)
# ============================================================================
# Reactive, few-parameter AR(1) on log weekly growth, simulated at DAILY
# resolution so the ragged 9-day +1 block needs no fudge.
# (RAPIDD: "top performing models for short-term weekly incidence were reactive
#  models with few parameters, fitted to a short and recent part of the outbreak")

L0 = np.exp(np.log(L0_HAT) + 0.100 * RNG.standard_normal(N))      # LN(log 624, 0.100)
x = np.empty((4, N))
x[0] = np.log(1.012) + 0.092 * RNG.standard_normal(N)             # first step
m = np.log(1.000) + 0.095 * RNG.standard_normal(N)                # long-run drift
for k in range(1, 4):
    x[k] = 0.62 * x[k - 1] + 0.38 * m + 0.088 * RNG.standard_normal(N)
# one extra step beyond +4, used only to test "still falling at the endpoint"
x5 = 0.62 * x[3] + 0.38 * m + 0.088 * RNG.standard_normal(N)

# TWO-SIDED regime break — uncertainty, not a central assumption.  Mildly
# asymmetric to the downside (0.13 vs 0.10) because the newest week is the one
# leaning that way, but both branches are live.
u = RNG.random(N)
brk_week = RNG.integers(0, 4, N)
up_sz = 0.08 + 0.20 * RNG.random(N)
dn_sz = -(0.08 + 0.22 * RNG.random(N))
is_up = u < 0.10
is_dn = (u >= 0.10) & (u < 0.23)
for k in range(4):
    active = brk_week <= k
    decay_u = 0.72 ** (k - brk_week)
    decay_d = 0.80 ** (k - brk_week)
    x[k] = x[k] + np.where(is_up & active, up_sz * decay_u, 0.0) \
                + np.where(is_dn & active, dn_sz * decay_d, 0.0)
active5 = brk_week <= 4
x5 = x5 + np.where(is_up & active5, up_sz * 0.72 ** (4 - brk_week), 0.0) \
        + np.where(is_dn & active5, dn_sz * 0.80 ** (4 - brk_week), 0.0)

# daily latent path: within block k the weekly log growth x[k] is spread evenly
DAYS = sum(BLOCK)                                   # 30
blk_of_day = np.concatenate([[k] * BLOCK[k] for k in range(4)])
lam = np.empty((DAYS, N))
cum = np.zeros(N)
for t in range(DAYS):
    cum = cum + x[blk_of_day[t]] / 7.0
    lam[t] = (L0 / 7.0) * np.exp(cum)               # latent DAILY reported rate

# latent weekly-equivalent level at each horizon and at the anchor
LAM_W = np.empty((5, N))
LAM_W[0] = L0
edges = np.cumsum(BLOCK)
for k in range(4):
    LAM_W[k + 1] = lam[edges[k] - 1] * 7.0

# ============================================================================
# 3.  OBSERVATION MODEL  -> reported new cases / deaths per block
# ============================================================================
A = np.ones(N)
cases_new = np.empty((4, N))
deaths_new = np.empty((4, N))
phi_path = PHI0 + 0.040 * RNG.standard_normal(N)

# latent daily rate 7 days before each day (for the 0.60/0.40 death blend);
# for t < 7 fall back on the observed previous week, per-day
prev_daily = PREV_WEEK / 7.0


def lam_lag7(t):
    if t >= 7:
        return lam[t - 7]
    # linear bridge between the observed previous week and the anchor rate
    f = (t + 7) / 14.0
    return prev_daily * (1 - f) + (L0 / 7.0) * f


for k in range(4):
    A = A * np.exp(SIGMA_ASC * RNG.standard_normal(N) - 0.5 * SIGMA_ASC ** 2)
    sl = slice(0 if k == 0 else edges[k - 1], edges[k])
    mu_c = lam[sl].sum(axis=0) * A
    # retrospective-reclassification backlog (calibrated on the 2026-07-22 batch)
    hit = RNG.random(N) < 0.15 * W[k]
    mu_c = mu_c + np.where(hit, RNG.gamma(2.0, 100.0, N), 0.0)
    cases_new[k] = RNG.negative_binomial(
        20.0, 20.0 / (20.0 + np.maximum(mu_c, 1e-9)))

    blend = np.zeros(N)
    for t in range(sl.start, sl.stop):
        blend = blend + 0.60 * lam[t] + 0.40 * lam_lag7(t)
    phi_k = np.clip(phi_path - 0.002 * k + 0.018 * RNG.standard_normal(N), 0.28, 0.80)
    mu_d = phi_k * blend * A
    hitd = RNG.random(N) < 0.15 * W[k]
    mu_d = mu_d + np.where(hitd, RNG.gamma(2.0, 65.0, N), 0.0)
    deaths_new[k] = RNG.negative_binomial(
        24.0, 24.0 / (24.0 + np.maximum(mu_d, 1e-9)))

cases_cum = ANCHOR[("DRC", "cases")] + np.cumsum(cases_new, axis=0)
deaths_cum = ANCHOR[("DRC", "deaths")] + np.cumsum(deaths_new, axis=0)

# ---------------- Uganda ----------------------------------------------------
ug_new_c = np.zeros((4, N))
ug_new_d = np.zeros((4, N))
ug_cfr = RNG.beta(2.5, 7.5, N)
for k in range(4):
    scale = (LAM_W[k + 1] / L0_HAT) ** 0.55
    p_seed = 1.0 - (1.0 - UG_HAZ) ** (W[k] * scale)
    seeded = RNG.random(N) < p_seed
    fat_tail = RNG.random(N) < 0.30
    extra = np.where(fat_tail, RNG.poisson(2.2, N), RNG.poisson(0.25, N))
    n = np.where(seeded, 1 + extra, 0)
    ug_new_c[k] = n
    ug_new_d[k] = RNG.binomial(n.astype(int), ug_cfr)
ug_cum_c = ANCHOR[("Uganda", "cases")] + np.cumsum(ug_new_c, axis=0)
ug_cum_d = ANCHOR[("Uganda", "deaths")] + np.cumsum(ug_new_d, axis=0)

print(f"\nUganda: 4-week P(>=1 new confirmed case) = {(ug_new_c.sum(axis=0) > 0).mean():.4f}")
print(f"Uganda: 4-week P(>=1 new confirmed death) = {(ug_new_d.sum(axis=0) > 0).mean():.4f}")

# ============================================================================
# 4.  DELIVERABLE 3.1 — NUMBERS
# ============================================================================
QS = [0.05, 0.25, 0.50, 0.75, 0.95]


def band_new(arr):
    q = np.quantile(arr, QS)
    return [int(round(v)) for v in (q[2], q[1], q[3], q[0], q[4])]


def band_cum(inc, anchor):
    """band the cumulative INCREMENT so cumulative >= anchor everywhere"""
    q = np.quantile(inc, QS)
    return [int(round(anchor + max(v, 0))) for v in (q[2], q[1], q[3], q[0], q[4])]


rows_numbers = []
med_new = {}
for country, metric, new, anchor in (
        ("DRC", "cases", cases_new, ANCHOR[("DRC", "cases")]),
        ("DRC", "deaths", deaths_new, ANCHOR[("DRC", "deaths")]),
        ("Uganda", "cases", ug_new_c, ANCHOR[("Uganda", "cases")]),
        ("Uganda", "deaths", ug_new_d, ANCHOR[("Uganda", "deaths")])):
    inc = np.cumsum(new, axis=0)
    meds = []
    for k in range(4):
        b = band_new(new[k])
        meds.append(b[0])
        rows_numbers.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], country, metric,
                             "new", f"+{k+1}", HORIZ[k]] + b)
    med_new[(country, metric)] = meds
    run = anchor
    for k in range(4):
        b = band_cum(inc[k], anchor)
        run += meds[k]
        # median cumulative is set EXACTLY to anchor + sum of median weekly-new
        b[0] = run
        b[1] = min(b[1], b[0]); b[3] = min(b[3], b[1])
        b[2] = max(b[2], b[0]); b[4] = max(b[4], b[2])
        rows_numbers.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], country, metric,
                             "cumulative", f"+{k+1}", HORIZ[k]] + b)

# ============================================================================
# 5.  DELIVERABLE 3.2 — TURNING POINTS
# ============================================================================
# Regimes are classified on the LATENT transmission path, not on the noisy
# simulated report counts: a single noisy week or a backlog batch must not be
# able to masquerade as a turn.
#
#   a_k   = (Lambda_k / Lambda_0) ** (7 / days_from_anchor)   net weekly growth
#   e_k+1 = exp(x_{k+1})                                      next step's growth
#
# Because the measured current regime is itself close to flat (g_hat = 1.0278
# for cases, 0.9897 for deaths), `continued_trend` and `plateau` abut.  The
# overlap is resolved the same way as in every prior round: `continued_trend`
# owns a +/- H band around that metric's OWN measured g_hat, and `plateau` is
# reserved for a decisive step off that path that then stabilises.
H = 0.045

# latent death path: D = 0.60*Lambda(t) + 0.40*Lambda(t-7)
D_W = np.empty((5, N))
D_W[0] = 0.60 * L0 + 0.40 * PREV_WEEK
for k in range(4):
    t = edges[k] - 1
    D_W[k + 1] = 7.0 * (0.60 * lam[t] + 0.40 * lam_lag7(t))

EPS_NEXT = [np.exp(x[1]), np.exp(x[2]), np.exp(x[3]), np.exp(x5)]


def regimes(level, g_hat):
    lo, hi = g_hat * np.exp(-H), g_hat * np.exp(H)
    out = {}
    for k in range(4):
        a = (level[k + 1] / level[0]) ** (7.0 / DFA[k])
        below = a < lo
        still_falling = EPS_NEXT[k] <= 0.98
        reacc = a >= hi
        cont = (~below) & (~reacc)
        peak = below & still_falling
        plat = below & (~still_falling)
        out[k] = dict(
            continued_trend=cont.mean(), reacceleration=reacc.mean(),
            peak_decline=peak.mean(), plateau=plat.mean(),
            median_a=float(np.median(a)))
    return out, (lo, hi)


# The modelled death path is a lagged 0.60/0.40 blend of the SAME latent case
# path (the phi level cancels out of the growth ratio a_k), so the death regime
# is classified against the SAME thresholds.  The death series' own measured
# growth (G_HAT_D = 0.9897/wk against 1.0278 for cases) is what sets the LEVEL
# of phi0, not the regime bands.  Sharing the band also makes
# "death regime change <= case regime change" hold by construction, because the
# blend is a strict smooth of the case path.
REG_C, BAND_C = regimes(LAM_W, G_HAT_C)
REG_D, BAND_D = regimes(D_W, G_HAT_C)
print(f"\nturning-point bands (shared): continued_trend = "
      f"[{BAND_C[0]:.4f}, {BAND_C[1]:.4f});  measured g_hat cases {G_HAT_C:.4f}, "
      f"deaths {G_HAT_D:.4f}")

# ---------------- Uganda regimes -------------------------------------------
# baseline regime = zero transmission (last confirmed case 2026-06-21)
UG_REG = {"cases": {}, "deaths": {}}
for metric, new in (("cases", ug_new_c), ("deaths", ug_new_d)):
    cum = np.cumsum(new, axis=0)
    for k in range(4):
        any_case = cum[k] > 0
        endpoint = new[k]
        peakmax = new[:k + 1].max(axis=0)
        reacc = endpoint >= 2
        peak = any_case & (~reacc) & (peakmax >= 3) & (endpoint <= peakmax / 2.0)
        plat = any_case & (~reacc) & (~peak)
        cont = ~any_case
        UG_REG[metric][k] = dict(
            continued_trend=cont.mean(), reacceleration=reacc.mean(),
            peak_decline=peak.mean(), plateau=plat.mean())

# ---------------- assemble, enforce coherence, round ------------------------
EVENTS = ["continued_trend", "any_substantial_change", "plateau",
          "peak_decline", "reacceleration"]
rows_tp = []
TP = {}
for country, cmap, dmap in (("DRC", REG_C, REG_D),
                            ("Uganda", UG_REG["cases"], UG_REG["deaths"])):
    for metric, mp in (("cases", cmap), ("deaths", dmap)):
        for k in range(4):
            p = dict(mp[k])
            p.pop("median_a", None)
            # round the three sub-regimes, give continued_trend the residual
            r = {e: round(p[e], 2) for e in ("reacceleration", "plateau", "peak_decline")}
            for e in r:
                r[e] = min(max(r[e], 0.01), 0.97)
            anysub = round(sum(r.values()), 2)
            if anysub >= 0.99:
                anysub = 0.99
            cont = round(1.0 - anysub, 2)
            if cont < 0.01:
                cont = 0.01
            # re-derive so the identities hold exactly at 2 dp
            anysub = round(1.0 - cont, 2)
            diff = round(anysub - sum(r.values()), 2)
            if abs(diff) >= 0.005:
                big = max(r, key=lambda e: r[e])
                r[big] = round(r[big] + diff, 2)
            TP[(country, metric, k)] = dict(continued_trend=cont,
                                            any_substantial_change=anysub, **r)

# constraint: a death regime change <= the case one at the same horizon
for country in ("DRC", "Uganda"):
    for k in range(4):
        c = TP[(country, "cases", k)]["any_substantial_change"]
        d = TP[(country, "deaths", k)]
        if d["any_substantial_change"] > c:
            print(f"  ! {country} deaths any_substantial_change {d['any_substantial_change']} "
                  f"> cases {c} at +{k+1} — scaling deaths down")
            f = c / d["any_substantial_change"]
            for e in ("plateau", "peak_decline", "reacceleration"):
                d[e] = max(round(d[e] * f, 2), 0.01)
            d["any_substantial_change"] = round(sum(
                d[e] for e in ("plateau", "peak_decline", "reacceleration")), 2)
            if d["any_substantial_change"] > c:
                big = max(("plateau", "peak_decline", "reacceleration"), key=lambda e: d[e])
                d[big] = round(d[big] - (d["any_substantial_change"] - c), 2)
                d["any_substantial_change"] = c
            d["continued_trend"] = round(1.0 - d["any_substantial_change"], 2)

for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for e in EVENTS:
            for k in range(4):
                rows_tp.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], country, metric,
                                e, f"+{k+1}", HORIZ[k], f"{TP[(country, metric, k)][e]:.2f}"])

# ============================================================================
# 6.  DELIVERABLE 3.3 — SPILLOVER
# ============================================================================
NEIGHBOURS = [
    # name,                      w (South Sudan = 1.00),  q = P(onward gen | import)
    ("South Sudan",              1.00, 0.45),
    ("Rwanda",                   0.77, 0.25),
    ("Tanzania",                 0.50, 0.28),
    ("Kenya",                    0.45, 0.22),
    ("Burundi",                  0.34, 0.35),
    ("Central African Republic", 0.32, 0.45),
    ("Republic of the Congo",    0.20, 0.35),
    ("Zambia",                   0.16, 0.28),
    ("Angola",                   0.135, 0.30),
]
SUMW = sum(w for _, w, _ in NEIGHBOURS)
KER = [0.15, 0.55, 0.85, 1.00, 1.00, 1.00, 1.00, 1.00]
PSI = [0.15, 0.35, 0.62, 0.85]

# Elapsed exportation pressure at the anchor (thousands of confirmed cases).
# A week that ended m weeks before the anchor has already delivered KER[m] of
# its importation hazard, so the NOT-yet-elapsed share (1 - KER[m]) of the three
# most recent weeks is subtracted from the cumulative count.
PRE = [617.2, 640.0, 579.0]                 # w/e 08-23 (partial est), 08-16, 08-09
ELAPSED = ANCHOR[("DRC", "cases")] / 1000.0 - sum(
    wk * (1.0 - KER[j]) for j, wk in enumerate(PRE)) / 1000.0
E_POIS = SUMW * ELAPSED
ALPHA = 0.5                                  # Jeffreys shape, zero events observed
C_REF = ALPHA / E_POIS
print(f"\nspillover: elapsed = {ELAPSED:.3f} k cases, E = {E_POIS:.3f}, "
      f"c_ref = {C_REF:.5f} per 1000 cases per unit w")

# incremental exportation pressure between the anchor and horizon k
dE = np.zeros((4, N))
for k in range(1, 5):
    tot = np.zeros(N)
    for j, wk in enumerate(PRE):          # j = 0 -> anchor week, 1 -> one week before
        tot = tot + wk / 1000.0 * (KER[min(k + j, 7)] - KER[min(j, 7)])
    for j in range(1, k + 1):
        tot = tot + LAM_W[j] / 1000.0 * KER[k - j]
    dE[k - 1] = tot
print("  dE_k at the median path (thousand cases): "
      + ", ".join(f"{np.median(dE[k]):.3f}" for k in range(4)))

rows_sp = []
imp_tab, loc_tab = {}, {}
for name, w, q in NEIGHBOURS:
    for k in range(4):
        p_imp = np.mean(1.0 - (1.0 + w * dE[k] / E_POIS) ** (-ALPHA))
        p_loc = q * np.mean(1.0 - (1.0 + w * PSI[k] * dE[k] / E_POIS) ** (-ALPHA))
        imp_tab[(name, k)] = p_imp
        loc_tab[(name, k)] = p_loc

# enforce non-decreasing in k and local <= imported, then round to 4 dp
for name, w, q in NEIGHBOURS:
    for k in range(1, 4):
        imp_tab[(name, k)] = max(imp_tab[(name, k)], imp_tab[(name, k - 1)])
        loc_tab[(name, k)] = max(loc_tab[(name, k)], loc_tab[(name, k - 1)])
    for k in range(4):
        loc_tab[(name, k)] = min(loc_tab[(name, k)], imp_tab[(name, k)])
        imp_tab[(name, k)] = min(max(round(imp_tab[(name, k)], 4), 0.0002), 0.98)
        loc_tab[(name, k)] = min(max(round(loc_tab[(name, k)], 4), 0.0002), 0.98)
        loc_tab[(name, k)] = min(loc_tab[(name, k)], imp_tab[(name, k)])

# ANY_NEIGHBOUR from the PUBLISHED, ROUNDED values so 1 - prod(1-p) is exact
for k in range(4):
    for tab, ev in ((imp_tab, "imported_case"), (loc_tab, "local_transmission")):
        p_any = 1.0 - np.prod([1.0 - tab[(n, k)] for n, _, _ in NEIGHBOURS])
        tab[("ANY_NEIGHBOUR", k)] = round(p_any, 4)

for name in [n for n, _, _ in NEIGHBOURS] + ["ANY_NEIGHBOUR"]:
    for ev, tab in (("imported_case", imp_tab), ("local_transmission", loc_tab)):
        for k in range(4):
            rows_sp.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], "DRC;Uganda", name,
                            ev, f"+{k+1}", HORIZ[k], f"{tab[(name, k)]:.4f}"])

# ============================================================================
# 7.  DELIVERABLE 3.4 — UNDERREPORTING (present-state nowcast, no horizons)
# ============================================================================
rows_ur = []
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        r = RHO[(country, metric)]
        q = np.quantile(r, QS)              # ascending in rho
        rr = [q[2], q[1], q[3], q[0], q[4]]                     # med lo50 hi50 lo90 hi90
        ur = [1 - q[2], 1 - q[3], 1 - q[1], 1 - q[4], 1 - q[0]]  # reversed
        uf = [1 / q[2], 1 / q[3], 1 / q[1], 1 / q[4], 1 / q[0]]
        rows_ur.append([FORECAST_DATE, ANCHOR_DATE, country, metric, "reporting_rate"]
                       + [f"{v:.3f}" for v in rr])
        rows_ur.append([FORECAST_DATE, ANCHOR_DATE, country, metric, "underreporting_rate"]
                       + [f"{v:.3f}" for v in ur])
        rows_ur.append([FORECAST_DATE, ANCHOR_DATE, country, metric, "underreporting_factor"]
                       + [f"{v:.2f}" for v in uf])

# ============================================================================
# 8.  DELIVERABLE 3.5 — LATE REPORTING (w/e 2026-08-23 cohort)
# ============================================================================
# Closed-form reverse-time-hazard right-truncation construction (Nowcast-It).
#   R(t) = rho * (1/7) * sum_{onset o in the week} F_Gamma(t - o; mu, CV)
#   unreported_this_week = 1 - R(anchor)      [as of 2026-08-21]
#   late_report_+k       = R(h_k) - R(h_k-1)
#   still_unreported_+k  = 1 - R(h_k)
DELAY = {                                   # (mean days, CV)
    ("DRC", "cases"):     (10.2, 0.72),
    ("DRC", "deaths"):    (7.2, 0.85),
    ("Uganda", "cases"):  (7.0, 0.65),
    ("Uganda", "deaths"): (5.0, 0.80),
}
d0 = dt.date.fromisoformat(CURRENT_WEEK_ENDING)
ONSETS = [(d0 - dt.timedelta(days=6 - j)) for j in range(7)]
A_DATE = dt.date.fromisoformat(ANCHOR_DATE)
AGES_ANCHOR = np.array([max((A_DATE - o).days, 0) for o in ONSETS], float)
AGES_H = [np.array([max((dt.date.fromisoformat(h) - o).days, 0) for o in ONSETS], float)
          for h in HORIZ]
print(f"\nlate reporting: cohort {ONSETS[0]}..{ONSETS[-1]}; ages at the anchor "
      f"{AGES_ANCHOR.tolist()}; mean cohort age {AGES_ANCHOR.mean():.2f} d")

rows_lr = []
LR = {}
for (country, metric), (mu, cv) in DELAY.items():
    rho = RHO[(country, metric)]
    mu_d = mu * np.exp(0.16 * RNG.standard_normal(N) - 0.5 * 0.16 ** 2)   # delay uncertainty
    shape = 1.0 / cv ** 2
    scale = mu_d / shape

    def R(ages):
        acc = np.zeros(N)
        for a in ages:
            acc += stats.gamma.cdf(a, shape, scale=scale) if a > 0 else 0.0
        return rho * acc / 7.0

    R0 = R(AGES_ANCHOR)
    Rk = [R(a) for a in AGES_H]
    unrep = 1.0 - R0
    still = [1.0 - r for r in Rk]
    late = [Rk[0] - R0] + [Rk[i] - Rk[i - 1] for i in range(1, 4)]

    qu = np.quantile(unrep, QS)
    qs = [np.quantile(s, QS) for s in still]
    ql = [np.quantile(l, QS) for l in late]

    def pack(q):
        return [q[2], q[1], q[3], q[0], q[4]]

    u_med = [round(v, 3) for v in pack(qu)]
    s_med = [[round(v, 3) for v in pack(q)] for q in qs]
    # still_unreported must be non-increasing on the PUBLISHED medians
    for i in range(1, 4):
        s_med[i][0] = min(s_med[i][0], s_med[i - 1][0])
    # re-derive the late medians from the ROUNDED (u, still) ladder so every
    # identity holds EXACTLY at the published 3 dp
    # (median of a sum != sum of medians, hence the ladder rather than quantiles)
    ladder = [u_med[0]] + [s[0] for s in s_med]
    l_med = [round(ladder[i] - ladder[i + 1], 3) for i in range(4)]
    l_out = []
    for i in range(4):
        raw = pack(ql[i])
        f = l_med[i] / raw[0] if raw[0] > 1e-9 else 1.0
        l_out.append([max(min(round(v * f, 3), 1.0), 0.0) for v in raw])
        l_out[i][0] = l_med[i]
        # keep the rescaled limits ordered around the re-derived median
        l_out[i][1] = min(l_out[i][1], l_out[i][0])
        l_out[i][3] = min(l_out[i][3], l_out[i][1])
        l_out[i][2] = max(l_out[i][2], l_out[i][0])
        l_out[i][4] = max(l_out[i][4], l_out[i][2])

    LR[(country, metric)] = dict(u=u_med, s=s_med, l=l_out)
    rows_lr.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, country, metric,
                    "unreported_this_week", "0", CURRENT_WEEK_ENDING]
                   + [f"{v:.3f}" for v in u_med])
    for k in range(4):
        rows_lr.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, country, metric,
                        "late_report_fraction", f"+{k+1}", HORIZ[k]]
                       + [f"{v:.3f}" for v in l_out[k]])
    for k in range(4):
        rows_lr.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, country, metric,
                        "still_unreported_fraction", f"+{k+1}", HORIZ[k]]
                       + [f"{v:.3f}" for v in s_med[k]])

# ============================================================================
# 9.  WRITE
# ============================================================================
OUT = {
    "numbers": (["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
                 "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"],
                rows_numbers),
    "turning_points": (["forecast_date", "anchor_date", "days_from_anchor", "country",
                        "metric", "event", "horizon", "horizon_date", "probability"],
                       rows_tp),
    "spread": (["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
                "neighbour_country", "event", "horizon", "horizon_date", "probability"],
               rows_sp),
    "underreporting": (["forecast_date", "anchor_date", "country", "metric", "quantity",
                        "median", "lo50", "hi50", "lo90", "hi90"], rows_ur),
    "future_underreporting": (["forecast_date", "anchor_date", "current_week_ending",
                               "country", "metric", "quantity", "horizon",
                               "horizon_week_ending", "median", "lo50", "hi50",
                               "lo90", "hi90"], rows_lr),
}
for sub, (hdr, rows) in OUT.items():
    p = f"{ROOT}/forecasts/all/{sub}/{FORECAST_DATE}_full.csv"
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", newline="") as fh:
        wtr = csv.writer(fh)
        wtr.writerow(hdr)
        wtr.writerows(rows)
    print(f"wrote {p}  ({len(rows)} rows)")

# ============================================================================
# 10.  CONSOLE SUMMARY (feeds the reasoning markdown)
# ============================================================================
print("\n--- DRC central path (medians) ---")
print("  hz  win   new cases  7d-eq   new deaths  7d-eq   cum cases  cum deaths  cumCFR")
cc, dd = ANCHOR[("DRC", "cases")], ANCHOR[("DRC", "deaths")]
for k in range(4):
    nc = med_new[("DRC", "cases")][k]
    nd = med_new[("DRC", "deaths")][k]
    cc += nc
    dd += nd
    print(f"  +{k+1}  {BLOCK[k]}d   {nc:7d}  {nc*7/BLOCK[k]:7.0f}   {nd:8d}  "
          f"{nd*7/BLOCK[k]:6.0f}   {cc:8d}   {dd:8d}   {dd/cc:.4f}")
inc_c = cc - ANCHOR[("DRC", "cases")]
inc_d = dd - ANCHOR[("DRC", "deaths")]
print(f"  incremental reported death:case ratio = {inc_d}/{inc_c} = {inc_d/inc_c:.4f}")
r_c = np.median(RHO[("DRC", "cases")]); r_d = np.median(RHO[("DRC", "deaths")])
print(f"  ascertainment-corrected true CFR = {inc_d/inc_c:.4f} x {r_c:.3f}/{r_d:.3f} "
      f"= {inc_d/inc_c*r_c/r_d:.4f}")

print("\n--- latent median weekly path & regime metric ---")
for k in range(4):
    a = np.median((LAM_W[k + 1] / LAM_W[0]) ** (7.0 / DFA[k]))
    print(f"  +{k+1}: Lambda = {np.median(LAM_W[k+1]):6.1f}/wk   median a_k = {a:.4f}")

print("\n--- turning points ---")
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        s = "  ".join(
            f"+{k+1}: C{TP[(country,metric,k)]['continued_trend']:.2f} "
            f"A{TP[(country,metric,k)]['any_substantial_change']:.2f} "
            f"P{TP[(country,metric,k)]['plateau']:.2f} "
            f"D{TP[(country,metric,k)]['peak_decline']:.2f} "
            f"R{TP[(country,metric,k)]['reacceleration']:.2f}" for k in range(4))
        print(f"  {country:6s} {metric:6s}  {s}")

print("\n--- spillover ---")
for name, w, q in NEIGHBOURS:
    print(f"  {name:26s} w={w:5.3f} q={q:.2f}  imp +1 {imp_tab[(name,0)]:.4f}  "
          f"imp +4 {imp_tab[(name,3)]:.4f}  loc +4 {loc_tab[(name,3)]:.4f}")
print(f"  {'ANY_NEIGHBOUR':26s}              imp +1 {imp_tab[('ANY_NEIGHBOUR',0)]:.4f}  "
      f"imp +4 {imp_tab[('ANY_NEIGHBOUR',3)]:.4f}  loc +4 {loc_tab[('ANY_NEIGHBOUR',3)]:.4f}")

print("\n--- extra diagnostics for the write-up ---")
print("  median per-step weekly growth exp(x_k): "
      + ", ".join(f"{np.exp(np.median(x[k])):.4f}" for k in range(4)))
print("  growth-side mass (continued_trend + reacceleration), DRC cases: "
      + ", ".join(f"{TP[('DRC','cases',k)]['continued_trend']+TP[('DRC','cases',k)]['reacceleration']:.2f}"
                  for k in range(4)))
print("  non-growth mass (plateau + peak_decline),          DRC cases: "
      + ", ".join(f"{TP[('DRC','cases',k)]['plateau']+TP[('DRC','cases',k)]['peak_decline']:.2f}"
                  for k in range(4)))
for k in range(4):
    print(f"  Uganda block +{k+1} ({BLOCK[k]} d): P(>=1 new case) = "
          f"{(ug_new_c[k] > 0).mean():.4f}   P(>=1 new death) = {(ug_new_d[k] > 0).mean():.4f}")
print(f"  Uganda cumulative P(>=1 case by +k): "
      + ", ".join(f"{(np.cumsum(ug_new_c, axis=0)[k] > 0).mean():.4f}" for k in range(4)))
# one-day out-of-sample check: deaths at 2026-08-22 are observed (2642) but the
# anchor is 2026-08-21 (2606); the +1 block starts 2026-08-22
imp = ANCHOR[("DRC", "deaths")] + med_new[("DRC", "deaths")][0] / BLOCK[0]
print(f"  OUT-OF-SAMPLE: model-implied DRC deaths at 2026-08-22 = 2606 + "
      f"{med_new[('DRC','deaths')][0]}/9 = {imp:.1f}; OBSERVED (sitrep n100) = 2642")
print("  new-count 90% interval width, 7-day-equivalent:")
for country, metric, new in (("DRC", "cases", cases_new), ("DRC", "deaths", deaths_new)):
    ws, rs = [], []
    for k in range(4):
        q = np.quantile(new[k], [0.05, 0.95])
        ws.append((q[1] - q[0]) * 7 / BLOCK[k])
        rs.append(q[1] / max(q[0], 1))
    print(f"      {country} {metric:6s}: " + ", ".join(f"{w:.0f}" for w in ws)
          + "   relative: " + ", ".join(f"{r:.2f}" for r in rs))

print("\n--- late reporting (medians) ---")
for k, v in LR.items():
    print(f"  {k[0]:6s} {k[1]:6s} unrep {v['u'][0]:.3f} | late "
          + " ".join(f"{v['l'][i][0]:.3f}" for i in range(4))
          + f" | still+4 {v['s'][3][0]:.3f}  (underreporting_rate "
          f"{1-np.median(RHO[k]):.3f})")
