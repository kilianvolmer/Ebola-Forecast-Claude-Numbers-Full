#!/usr/bin/env python3
"""
COMPLETE reconciled forecast set, 2026 Bundibugyo EVD outbreak, DR Congo.

forecast_date 2026-10-13 | anchor 2026-10-10 | cutoff 2026-10-13T01:00Z

One Monte Carlo over the reported-incidence process feeds
  3.1 Numbers, 3.2 Turning points and 3.3 Spillover;
two further ensembles produce
  3.4 Underreporting (present-state nowcast) and 3.5 Late reporting.

Every judgement call is a named constant in the PARAMS block below and is
documented in reasoning/2026-10-13_all-forecast-full.md.

Current-outbreak national counts: in-repo data/processed/DRC_numerical_data_daily.csv
(via reasoning/code/_evidence_2026-10-13.json).
Provincial composition and qualitative context: cited public sources (reasoning 1.2).
No operational biological / laboratory / clinical content is used anywhere.
"""
import csv, json, math, os, datetime

import numpy as np
from scipy.special import gammainc

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = os.path.dirname(os.path.abspath(__file__))
EV = json.load(open(os.path.join(CODE, "_evidence_2026-10-13.json")))
BT = json.load(open(os.path.join(CODE, "_backtest_2026-10-13.json")))
D, TD = datetime.date, datetime.timedelta

SEED = 20261013
rng = np.random.default_rng(SEED)

# =============================================================================
# SHARED FRAME
# =============================================================================
FORECAST_DATE = D(2026, 10, 13)
ANCHOR_DATE = D.fromisoformat(EV["anchor_date"])                        # 2026-10-10
ANCHOR = {"cases": EV["anchor_cases"], "deaths": EV["anchor_deaths"]}   # 8978 / 4336
HORIZ = [D(2026, 10, 18), D(2026, 10, 25), D(2026, 11, 1), D(2026, 11, 8)]
DFA = [(h - ANCHOR_DATE).days for h in HORIZ]                           # 8, 15, 22, 29
CURRENT_WEEK_ENDING = D(2026, 10, 11)
COUNTRY = "DRC"
NEIGHBOURS = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
              "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]

DOWC = np.array(EV["dow"]["cases"])          # Mon..Sun, mean 1
DOWD = np.array(EV["dow"]["deaths"])

# =============================================================================
# PARAMS  (every judgement call, named)
# =============================================================================
P = dict(
    NPATH=240_000,

    # ---- level at the anchor -------------------------------------------------
    # Three reads of the same thing, none clearly better than the others:
    #   trailing-7 (DOW-adjusted) at the anchor 447.5 / 220.9
    #   14-day quasi-Poisson log-linear fit, level at the anchor 448.1 / 228.3
    #   simple 14-day mean weekly rate                       455.5 / 217.5
    # Weighted blend; the rolling-7 has run 375 (09-25) -> 504 (10-06) -> 447 (10-10),
    # so the level itself carries real ambiguity, priced as level_logsd.
    w_level=[0.40, 0.35, 0.25],      # trailing7, glm14, mean14
    level_haircut=1.00,              # no haircut this round (the rebound already reverted)
    level_logsd=0.085,
    level_poisson_logsd_cases=0.047,     # Poisson CV on ~450
    level_poisson_logsd_deaths=0.067,    # Poisson CV on ~223

    # ---- three-bloc composition at the anchor --------------------------------
    # ECDC provincial snapshots 2026-10-02 and 2026-10-11 (data to 10-10), both of
    # which sum EXACTLY to the in-repo national totals.  Window 10-03..10-10:
    # Ituri 233.1/wk, North Kivu 195.8/wk, other five provinces 35.5/wk.
    share_Ituri=0.5019, share_Ituri_sd=0.040,
    share_Other=0.0765, share_Other_sd=0.013,

    # ---- current bloc weekly growth ------------------------------------------
    # Ituri: 261.6/wk (09-24..10-02) -> 233.1/wk (10-03..10-10) = 0.904/wk over a
    # 1.143-week midpoint separation; WHO DON619 "gradual decline from the
    # mid-August peak".  Last round measured 0.885 -> the decline is decelerating.
    gA0=0.910, gA0_logsd=0.055,
    # North Kivu: 137.0/wk -> 195.8/wk = 1.367/wk on the same window pair; the
    # 6-week view (24% of 516 at end-Aug -> 42% of ~450 now) is +7.8%/wk; UN's
    # 21-day read to 09-23 was +73%/21 d = 1.200/wk.  1.18 shrinks the short,
    # catch-up-contaminated read toward the longer ones; widest sd in the model.
    gB0=1.180, gB0_logsd=0.165,
    # Haut-Uele (+23.6/wk) + Tshopo (renewed, +9.6/wk) + Bas-Uele + South Kivu +
    # Sud Ubangi: 28.6 -> 35.5/wk = 1.207/wk on small numbers; shrunk to 1.08.
    gC0=1.080, gC0_logsd=0.130,

    # ---- attractors and mean reversion ---------------------------------------
    # DRC EVD waves stall rather than decline monotonically (Chowell 2019), so
    # neither the Ituri decline nor the North Kivu growth is extrapolated.
    gAinf=0.940, gAinf_sd=0.055, rhoA=0.70,
    gBinf=0.970, gBinf_sd=0.080, rhoB=0.55,
    gCinf=0.980, gCinf_sd=0.085, rhoC=0.60,
    # AR memory and bloc innovation sds are deliberately lower than the previous
    # round (0.85 / .075,.150,.160): with North Kivu now 42% of incidence, a
    # heavily right-skewed bloc B dragged the MEDIAN of the national sum ~12%
    # above the mechanism's own central path.  The width removed here is put back
    # on the national level as model_err_step_sd, which is symmetric in log and
    # therefore median-neutral.
    ar_memory=0.72, sigA=0.065, sigB=0.115, sigC=0.130,

    # ---- regime shocks (per bloc, persistent from a uniformly chosen week) ----
    pA_up=0.06, pA_dn=0.09, pB_up=0.12, pB_dn=0.09, pC_up=0.10, pC_dn=0.06,
    shock_up_mean=0.28, shock_up_sd=0.14, shock_dn_mean=-0.25, shock_dn_sd=0.12,

    # ---- blend toward the backtest-optimal persistence-with-decay path -------
    # all_forecast_backtest_2026-10-13.py: alpha = 0 (pure level persistence)
    # minimises pooled RMSE for both metrics; residual bias at alpha = 0 below.
    # The +3/+4 biases are estimated only from origins <= 09-19/09-12, i.e. from
    # the steep-decline phase, so the bloc mechanism carries the larger weight.
    w_bloc=0.60,
    backtest_bias=[-0.0397, -0.0821, -0.1507, -0.2089],

    # ---- structural model error ---------------------------------------------
    # Structural model error the parametric bloc model does not contain, applied
    # as a WIDENING random walk on the national log level: the week-k innovation
    # has sd model_err_step_sd * sqrt(k), so the cumulative log-sd grows linearly
    # in weeks rather than as sqrt(weeks).  Funk et al. show probabilistic
    # calibration collapsing beyond two weeks, which is a linear-in-horizon, not
    # a sqrt-in-horizon, degradation.  Symmetric in log, so median-neutral.
    model_err_step_sd=0.090,

    # ---- reported death-to-case relationship ---------------------------------
    # reported province CFRs at 2026-10-10 (ECDC): Ituri 3074/6639 = .4630,
    # North Kivu 1075/1883 = .5709, other five 187/456 = .4101.
    cfrA=0.4630, cfrB=0.5709, cfrC=0.4101, cfr_path_logsd=0.050,
    death_kernel_w0=0.90,         # 0.90*cases_t + 0.10*cases_{t-7}

    # ---- reporting artifacts and observation noise ---------------------------
    # three reporting irregularities inside the last 8 days (no row for 10-03,
    # blank cases/deaths on 10-07 and 10-08), so block-level artifacts are live.
    p_report_shock=0.13, backlog_lo=1.12, backlog_hi=1.50,
    gap_lo=0.68, gap_hi=0.92, borrow_back=0.45,
    obs_logsd_cases=0.098, obs_logsd_deaths=0.112,

    # ---- turning-point rule --------------------------------------------------
    plateau_band=0.075,           # +7.5% net endpoint change = reacceleration cut
    steeper_margin_log=0.090,     # per week below the current rate = peak_decline
    flatter_margin_log=0.040,     # per week above the current rate = plateau
    # the current regime is only -3.4%/wk (cases), so ln(ghat)+0.040 > 0: without
    # the cap the `plateau` bar would drift ABOVE the current level as the horizon
    # grows and the bucket would shrink to nothing by +4.  Capping the cumulative
    # flat margin at c = 0 makes `plateau` mean exactly what 3.2 says it means -
    # net near-zero change (0 to +7.5%) - at every horizon.
    plateau_cap_at_zero=True,
    # current regime, weighted ensemble of five estimators (see reasoning 3.6)
    g_est_weights=dict(blk4=0.25, blk3=0.15, postpeak=0.15, wk4reg=0.25, glm14=0.20),

    # ---- underreporting ------------------------------------------------------
    rC_median=0.630, rC_logit_sd=0.610, delta_mean=0.520, delta_sd=0.285,
    NDRAW_UR=400_000,

    # ---- late reporting ------------------------------------------------------
    NSCEN=120_000,
    # cases (onset -> confirmed report), mean 11.7 d
    case_mix=[(0.58, 7.3, 4.2), (0.35, 12.3, 5.5), (0.07, 45.0, 30.0)],
    # deaths (date of death -> confirmed-death report), mean 5.3 d;
    # ETU/community split 0.30/0.67 from WHO DON619 (264 of 372 = 71% community)
    death_mix=[(0.30, 2.0, 1.3), (0.67, 5.5, 3.4), (0.03, 35.0, 25.0)],
    delay_shared_logsd=0.22, delay_comp_logsd=0.12, dirichlet_conc=50.0,

    # ---- spillover -----------------------------------------------------------
    early_period_downweight=0.03,
    # Kenya's 2026-10-06 confirmed importation travelled Beni -> Kampala by road
    # -> Nairobi by air: an infected traveller crossed the Uganda land border and
    # was NOT confirmed there.  Counted as half a Uganda-corridor importation.
    kenya_transit_weight=0.5,
    xi_logsd=0.35,
    corridor_w={"Uganda": 1.000, "South Sudan": 0.250, "Rwanda": 0.150,
                "Central African Republic": 0.090, "Burundi": 0.058,
                "Republic of the Congo": 0.055, "Tanzania": 0.035,
                "Zambia": 0.028, "Angola": 0.022},
    q_local={"Uganda": 0.28, "South Sudan": 0.50, "Rwanda": 0.22,
             "Central African Republic": 0.48, "Burundi": 0.38,
             "Republic of the Congo": 0.40, "Tanzania": 0.28,
             "Zambia": 0.30, "Angola": 0.32},
    gi_mean=15.4, gi_sd=9.3, conf_mean=5.0, conf_sd=3.0,
)
N = P["NPATH"]

# ---- level, derived from the evidence file with the named weights ------------
L0_C = (P["w_level"][0] * EV["block_cmp"]["cases"]["trailing7_at_anchor"]
        + P["w_level"][1] * EV["fits"]["cases"]["14"]["level7_at_anchor"]
        + P["w_level"][2] * EV["block_cmp"]["cases"]["2w_blocks"]["recent"] / 2.0)
L0_D = (P["w_level"][0] * EV["block_cmp"]["deaths"]["trailing7_at_anchor"]
        + P["w_level"][1] * EV["fits"]["deaths"]["14"]["level7_at_anchor"]
        + P["w_level"][2] * EV["block_cmp"]["deaths"]["2w_blocks"]["recent"] / 2.0)

# ---- current regime ghat, weighted ensemble of five estimators ---------------
def ghat_current(metric):
    e = EV["block_cmp"][metric]
    wk = [w["cases" if metric == "cases" else "deaths"] for w in EV["weeks"][-3:]]
    lvl = wk + [e["trailing7_at_anchor"]]                     # last 4 weekly levels
    n = len(lvl)
    mx = (n - 1) / 2.0
    ly = [math.log(v) for v in lvl]
    my = sum(ly) / n
    sxy = sum((i - mx) * (ly[i] - my) for i in range(n))
    sxx = sum((i - mx) ** 2 for i in range(n))
    wk4reg = math.exp(sxy / sxx)
    parts = dict(blk4=e["4w_blocks"]["g_per_week"], blk3=e["3w_blocks"]["g_per_week"],
                 postpeak=e["post_peak"]["g_per_week"], wk4reg=wk4reg,
                 glm14=EV["fits"][metric]["14"]["g_per_week"])
    W = P["g_est_weights"]
    g = math.exp(sum(W[k] * math.log(parts[k]) for k in W) / sum(W.values()))
    return g, parts

G_CUR = {}
G_PARTS = {}
for _m in ("cases", "deaths"):
    G_CUR[_m], G_PARTS[_m] = ghat_current(_m)

QCOLS = [("lo90", 5), ("lo80", 10), ("lo70", 15), ("lo60", 20), ("lo50", 25),
         ("lo40", 30), ("lo30", 35), ("lo20", 40), ("lo10", 45), ("median", 50),
         ("hi10", 55), ("hi20", 60), ("hi30", 65), ("hi40", 70), ("hi50", 75),
         ("hi60", 80), ("hi70", 85), ("hi80", 90), ("hi90", 95)]
QP = np.array([q for _, q in QCOLS], dtype=float)

# =============================================================================
# 1. THE SHARED MONTE CARLO OVER REPORTED INCIDENCE
# =============================================================================
NDAY, NBACK, NW = 29, 14, 5
days = np.arange(-NBACK + 1, NDAY + 1)                    # -13 .. 29
didx = {int(u): i for i, u in enumerate(days)}
dow_idx = np.array([(ANCHOR_DATE + TD(days=int(u))).weekday() for u in days])
dowc = DOWC[dow_idx]
dowd = DOWD[dow_idx]
BLOCK_START, BLOCK_END = [1, 9, 16, 23], [8, 15, 22, 29]
BLOCK_DAYS = [DFA[0]] + [DFA[k] - DFA[k - 1] for k in range(1, 4)]      # 8,7,7,7
# The +1 block 2026-10-11..10-18 runs Sunday-to-Sunday, i.e. 8 days containing
# TWO Sundays, the lowest reporting day for cases.  Converting it to a weekly
# equivalent with the naive 7/8 understates the level by 1.5% for cases.  The
# day-of-week sum of each block gives the faithful conversion and is used for
# the turning-point classification.
BLOCK_DOWSUM = {m: [sum(DOW[(ANCHOR_DATE + TD(days=u)).weekday()]
                        for u in range(BLOCK_START[k], BLOCK_END[k] + 1))
                    for k in range(4)]
                for m, DOW in (("cases", DOWC), ("deaths", DOWD))}


def trunc_normal(mean, sd, lo, hi, size):
    return np.clip(rng.normal(mean, sd, size), lo, hi)


kap = np.exp(rng.normal(math.log(P["level_haircut"]), P["level_logsd"], N))
L0c = L0_C * kap * np.exp(rng.normal(0, P["level_poisson_logsd_cases"], N))
L0d = L0_D * kap * np.exp(rng.normal(0, P["level_poisson_logsd_deaths"], N))

sA = np.clip(rng.normal(P["share_Ituri"], P["share_Ituri_sd"], N), 0.30, 0.72)
sC = np.clip(rng.normal(P["share_Other"], P["share_Other_sd"], N), 0.02, 0.18)
sB = np.clip(1.0 - sA - sC, 0.12, 0.64)
tt = sA + sB + sC
sA, sB, sC = sA / tt, sB / tt, sC / tt


def bloc_logg(g0, g0sd, ginf, ginfsd, rho, sig, p_up, p_dn):
    lg0 = rng.normal(math.log(g0), g0sd, N)
    lginf = np.log(trunc_normal(ginf, ginfsd, 0.72, 1.20, N))
    eta = np.zeros(N)
    out = np.zeros((NW, N))
    up = rng.random(N) < p_up
    dn = (~up) & (rng.random(N) < p_dn)
    shock = np.where(up, rng.normal(P["shock_up_mean"], P["shock_up_sd"], N),
                     np.where(dn, rng.normal(P["shock_dn_mean"], P["shock_dn_sd"], N), 0.0))
    swk = rng.integers(1, NW + 1, N)
    for k in range(1, NW + 1):
        eta = P["ar_memory"] * eta + rng.normal(0, sig, N)
        out[k - 1] = lginf + (rho ** k) * (lg0 - lginf) + eta + np.where(swk <= k, shock, 0.0)
    return lg0, out


lgA0, lgA = bloc_logg(P["gA0"], P["gA0_logsd"], P["gAinf"], P["gAinf_sd"],
                      P["rhoA"], P["sigA"], P["pA_up"], P["pA_dn"])
lgB0, lgB = bloc_logg(P["gB0"], P["gB0_logsd"], P["gBinf"], P["gBinf_sd"],
                      P["rhoB"], P["sigB"], P["pB_up"], P["pB_dn"])
lgC0, lgC = bloc_logg(P["gC0"], P["gC0_logsd"], P["gCinf"], P["gCinf_sd"],
                      P["rhoC"], P["sigC"], P["pC_up"], P["pC_dn"])


def cum_log(lg0, lgw):
    """cumulative daily log-growth relative to u = 0, for u = -13 .. NDAY"""
    out = np.empty((len(days), N))
    acc = np.zeros(N)
    for u in range(1, NDAY + 1):
        acc = acc + lgw[(u - 1) // 7] / 7.0
        out[didx[u]] = acc
    acc = np.zeros(N)
    for u in range(0, -NBACK, -1):
        out[didx[u]] = acc
        acc = acc - lg0 / 7.0
    return out


LA, LB, LC = cum_log(lgA0, lgA), cum_log(lgB0, lgB), cum_log(lgC0, lgC)

me = np.zeros((len(days), N))
acc = np.zeros(N)
for u in range(1, NDAY + 1):
    if (u - 1) % 7 == 0:
        wk = (u - 1) // 7 + 1
        acc = acc + rng.normal(0, P["model_err_step_sd"] * math.sqrt(wk), N)
    me[didx[u]] = acc

mask7 = (days >= -6) & (days <= 0)


def bloc_lambda(L, share):
    raw = np.exp(L) * dowc[:, None]
    A = (share * L0c) / raw[mask7].sum(axis=0)
    return A * raw


lamA = bloc_lambda(LA, sA); del LA
lamB = bloc_lambda(LB, sB); del LB
lamC = bloc_lambda(LC, sC); del LC
eme = np.exp(me); del me
muC = (lamA + lamB + lamC) * eme


def weekly_equiv(mu, u_end):
    return mu[didx[u_end - 6]:didx[u_end] + 1].sum(axis=0)


# deterministic bloc path at the median parameter values, for comparison
det = {}
_lvl = {"A": P["share_Ituri"] * L0_C,
        "B": (1 - P["share_Ituri"] - P["share_Other"]) * L0_C,
        "C": P["share_Other"] * L0_C}
_det_path = [sum(_lvl.values())]
for _k in range(1, 5):
    for _b, _g0, _gi, _rho in (("A", P["gA0"], P["gAinf"], P["rhoA"]),
                               ("B", P["gB0"], P["gBinf"], P["rhoB"]),
                               ("C", P["gC0"], P["gCinf"], P["rhoC"])):
        _g = math.exp(math.log(_gi) + (_rho ** _k) * (math.log(_g0) - math.log(_gi)))
        _lvl[_b] *= _g
    _det_path.append(sum(_lvl.values()))
det["deterministic_bloc_weekly_equiv"] = _det_path

bloc_med = [float(np.median(weekly_equiv(muC, u))) for u in BLOCK_END]
det["sim_over_det"] = [round(bloc_med[k] / _det_path[k + 1], 4) for k in range(4)]
pers_med = [L0_C * math.exp(P["backtest_bias"][k]) for k in range(4)]
blend_f = [math.exp((1 - P["w_bloc"]) * math.log(pers_med[k] / bloc_med[k])) for k in range(4)]
blend_day = np.ones(len(days))
for u in range(1, NDAY + 1):
    pos = (u - 1) / 7.0
    k = int(min(3, math.floor(pos)))
    frac = pos - k
    lo = math.log(blend_f[k]); hi = math.log(blend_f[min(3, k + 1)])
    blend_day[didx[u]] = math.exp(lo + frac * (hi - lo))
bd = blend_day[:, None]
lamA *= bd; lamB *= bd; lamC *= bd; muC = muC * bd

# ---- deaths: composition kernel, calibrated per path -------------------------
tot_lam = lamA + lamB + lamC
psi = ((lamA * P["cfrA"] + lamB * P["cfrB"] + lamC * P["cfrC"]) / tot_lam) \
      * np.exp(rng.normal(0, P["cfr_path_logsd"], N))
comp_ratio_path = [float(np.median(((lamA * P["cfrA"] + lamB * P["cfrB"] + lamC * P["cfrC"])
                                    / tot_lam)[didx[u]])) for u in [0] + BLOCK_END]
bloc_share_path = [[float(np.median((x / tot_lam)[didx[u]])) for x in (lamA, lamB, lamC)]
                   for u in [0] + BLOCK_END]
del lamA, lamB, lamC, tot_lam

w0 = P["death_kernel_w0"]
muC_lag = np.empty_like(muC)
for u in days:
    u = int(u)
    muC_lag[didx[u]] = muC[didx[u - 7]] if (u - 7) in didx else muC[didx[u]]
muD_raw = psi * (w0 * muC + (1 - w0) * muC_lag) * (dowd / dowc)[:, None]
del muC_lag, psi
kD = L0d / muD_raw[mask7].sum(axis=0)
muD = kD * muD_raw
del muD_raw


def block_sum(mu, k):
    return mu[didx[BLOCK_START[k]]:didx[BLOCK_END[k]] + 1].sum(axis=0)


rawc = np.vstack([block_sum(muC, k) for k in range(4)])
rawd = np.vstack([block_sum(muD, k) for k in range(4)])
del muD


def apply_report_shocks(x):
    y = x.copy()
    carry = np.zeros(N)
    for k in range(4):
        hit = rng.random(N) < P["p_report_shock"]
        isbk = rng.random(N) < 0.5
        f = np.where(isbk, rng.uniform(P["backlog_lo"], P["backlog_hi"], N),
                     rng.uniform(P["gap_lo"], P["gap_hi"], N))
        f = np.where(hit, f, 1.0)
        excess = y[k] * (f - 1.0)
        y[k] = np.maximum(y[k] * f + carry, 0.0)
        carry = -P["borrow_back"] * excess
    return y


shc = apply_report_shocks(rawc)
shd = apply_report_shocks(rawd)


def observe(mu, logsd):
    m = mu * np.exp(rng.normal(-0.5 * logsd ** 2, logsd, mu.shape))
    return rng.poisson(np.maximum(m, 1e-9)).astype(float)


newc = observe(shc, P["obs_logsd_cases"])
newd = observe(shd, P["obs_logsd_deaths"])
cumc = ANCHOR["cases"] + np.cumsum(newc, axis=0)
cumd = ANCHOR["deaths"] + np.cumsum(newd, axis=0)

# =============================================================================
# 2. DELIVERABLE 3.1 — NUMBERS
# =============================================================================
numbers_rows = []
for metric, newa, cuma in (("cases", newc, cumc), ("deaths", newd, cumd)):
    for typ, A in (("new", newa), ("cumulative", cuma)):
        for k in range(4):
            q = np.maximum(np.round(np.percentile(A[k], QP)), 0).astype(np.int64)
            q = np.maximum.accumulate(q)
            numbers_rows.append(dict(
                forecast_date=str(FORECAST_DATE), anchor_date=str(ANCHOR_DATE),
                days_from_anchor=DFA[k], country=COUNTRY, metric=metric, type=typ,
                horizon=f"+{k+1}", horizon_date=str(HORIZ[k]),
                **{c: int(v) for (c, _), v in zip(QCOLS, q)}))

for metric in ("cases", "deaths"):
    nr = [r for r in numbers_rows if r["metric"] == metric and r["type"] == "new"]
    cr = [r for r in numbers_rows if r["metric"] == metric and r["type"] == "cumulative"]
    for c, _ in QCOLS:
        cr[0][c] = ANCHOR[metric] + nr[0][c]          # exact at +1, every quantile
    for k in range(4):
        for c, _ in QCOLS:
            cr[k][c] = max(cr[k][c], ANCHOR[metric])
            if k > 0:
                cr[k][c] = max(cr[k][c], cr[k - 1][c])

# =============================================================================
# 3. DELIVERABLE 3.2 — TURNING POINTS (classified path by path)
# =============================================================================
BAND = math.log(1.0 + P["plateau_band"])
tp_rows, tp_summary = [], {}
for metric, A, L0, gcur in (("cases", newc, L0_C, G_CUR["cases"]),
                            ("deaths", newd, L0_D, G_CUR["deaths"])):
    thr_steep = math.log(gcur) - P["steeper_margin_log"]
    thr_flat = math.log(gcur) + P["flatter_margin_log"]
    for k in range(4):
        tk = DFA[k] / 7.0
        W = A[k] * 7.0 / BLOCK_DOWSUM[metric][k]
        c = np.log(np.maximum(W, 0.5) / L0)
        c_peak = thr_steep * tk
        c_flat = thr_flat * tk
        if P["plateau_cap_at_zero"]:
            c_flat = min(c_flat, 0.0)
        reacc = c > BAND
        peak = (~reacc) & (c <= c_peak)
        plat = (~reacc) & (~peak) & (c >= c_flat)
        cont = (~reacc) & (~peak) & (~plat)
        raw = {"reacceleration": float(reacc.mean()), "plateau": float(plat.mean()),
               "peak_decline": float(peak.mean()), "continued_trend": float(cont.mean())}
        pr = {kk: round(v, 2) for kk, v in raw.items()}
        resid = round(1.0 - sum(pr.values()), 2)
        if abs(resid) >= 0.005:
            big = max(pr, key=lambda x: pr[x])
            pr[big] = round(pr[big] + resid, 2)
        pr["any_substantial_change"] = round(
            pr["reacceleration"] + pr["plateau"] + pr["peak_decline"], 2)
        # the same regime boundaries expressed as counts on the published `new` scale
        tp_summary[f"{metric}|+{k+1}"] = dict(
            raw_unrounded={kk: round(v, 4) for kk, v in raw.items()}, published=pr,
            W_median=float(np.median(W)), c_median=float(np.median(c)),
            new_threshold_reaccel=float(L0 * math.exp(BAND) * BLOCK_DOWSUM[metric][k] / 7.0),
            new_threshold_plateau=float(L0 * math.exp(c_flat) * BLOCK_DOWSUM[metric][k] / 7.0),
            new_threshold_peak=float(L0 * math.exp(c_peak) * BLOCK_DOWSUM[metric][k] / 7.0),
            c_thresholds=[c_peak, c_flat, BAND], dowsum=BLOCK_DOWSUM[metric][k],
            gbar_thresholds=[thr_steep, thr_flat], band=BAND, L0=L0, g_cur=gcur)
        for ev_name in ("continued_trend", "any_substantial_change", "plateau",
                        "peak_decline", "reacceleration"):
            tp_rows.append(dict(
                forecast_date=str(FORECAST_DATE), anchor_date=str(ANCHOR_DATE),
                days_from_anchor=DFA[k], country=COUNTRY, metric=metric,
                event=ev_name, horizon=f"+{k+1}", horizon_date=str(HORIZ[k]),
                probability=f"{pr[ev_name]:.2f}"))

# =============================================================================
# 4. DELIVERABLE 3.3 — SPILLOVER
# =============================================================================
ug = EV["uganda"]
a_gam = 0.5 + P["early_period_downweight"] * ug["n_report_days_with_new_cases"] \
        + P["kenya_transit_weight"]
b_gam = ug["drc_cases_since_with_zero_uganda"] \
        + P["early_period_downweight"] * ug["drc_cumulative_at_that_date"]
lamU = rng.gamma(a_gam, 1.0 / b_gam, N)
xi = np.exp(rng.normal(0, P["xi_logsd"], N) - 0.5 * P["xi_logsd"] ** 2)
expo = lamU * xi

scale = np.ones_like(muC)
for k in range(4):
    scale[didx[BLOCK_START[k]]:didx[BLOCK_END[k]] + 1] = shc[k] / np.maximum(rawc[k], 1e-9)
daily_f = (muC * scale)[didx[1]:didx[NDAY] + 1]
del scale, muC
cumdaily = np.cumsum(daily_f, axis=0)
X = np.vstack([cumdaily[d - 1] for d in BLOCK_END])
del cumdaily


def gshape(mean, sd):
    sh = (mean / sd) ** 2
    return sh, mean / sh


sh1, sc1 = gshape(P["gi_mean"], P["gi_sd"])
sh2, sc2 = gshape(P["conf_mean"], P["conf_sd"])
_s = rng.gamma(sh1, sc1, 500_000) + rng.gamma(sh2, sc2, 500_000)
Fdelay = np.array([(_s <= g).mean() for g in range(0, NDAY + 1)])
del _s

Xloc = np.zeros((4, N))
for k, dk in enumerate(BLOCK_END):
    lag = dk - np.arange(1, NDAY + 1)
    w = np.where(lag >= 0, Fdelay[np.clip(lag, 0, NDAY)], 0.0)
    Xloc[k] = (daily_f * w[:, None]).sum(axis=0)
del daily_f

p_imp, p_loc = {}, {}
Lsum = np.zeros((4, N)); Lsum_loc = np.zeros((4, N))
for nb in NEIGHBOURS:
    Li = expo * P["corridor_w"][nb]
    p_imp[nb] = np.array([float((1 - np.exp(-Li * X[k])).mean()) for k in range(4)])
    p_loc[nb] = np.array([float((1 - np.exp(-Li * P["q_local"][nb] * Xloc[k])).mean())
                          for k in range(4)])
    Lsum += Li * X
    Lsum_loc += Li * P["q_local"][nb] * Xloc
p_imp["ANY_NEIGHBOUR"] = np.array([float((1 - np.exp(-Lsum[k])).mean()) for k in range(4)])
p_loc["ANY_NEIGHBOUR"] = np.array([float((1 - np.exp(-Lsum_loc[k])).mean()) for k in range(4)])
raw_any = {"imported": list(p_imp["ANY_NEIGHBOUR"]), "local": list(p_loc["ANY_NEIGHBOUR"])}

for d in (p_imp, p_loc):
    for nb in d:
        d[nb] = np.maximum.accumulate(np.round(d[nb], 3))
for k in range(4):
    for nb in NEIGHBOURS:
        p_loc[nb][k] = min(p_loc[nb][k], p_imp[nb][k])
    for d in (p_imp, p_loc):
        mx = max(d[nb][k] for nb in NEIGHBOURS)
        sm = min(1.0, round(sum(d[nb][k] for nb in NEIGHBOURS), 3))
        d["ANY_NEIGHBOUR"][k] = min(max(d["ANY_NEIGHBOUR"][k], mx), sm)
    p_loc["ANY_NEIGHBOUR"][k] = min(p_loc["ANY_NEIGHBOUR"][k], p_imp["ANY_NEIGHBOUR"][k])
for nb in list(NEIGHBOURS) + ["ANY_NEIGHBOUR"]:
    p_imp[nb] = np.maximum.accumulate(p_imp[nb])
    p_loc[nb] = np.maximum.accumulate(np.minimum(p_loc[nb], p_imp[nb]))

spread_rows = []
for nb in list(NEIGHBOURS) + ["ANY_NEIGHBOUR"]:
    for ev_name, d in (("imported_case", p_imp), ("local_transmission", p_loc)):
        for k in range(4):
            spread_rows.append(dict(
                forecast_date=str(FORECAST_DATE), anchor_date=str(ANCHOR_DATE),
                days_from_anchor=DFA[k], source_countries=COUNTRY,
                neighbour_country=nb, event=ev_name, horizon=f"+{k+1}",
                horizon_date=str(HORIZ[k]), probability=f"{d[nb][k]:.3f}"))

# =============================================================================
# 5. DELIVERABLE 3.4 — UNDERREPORTING (present-state nowcast)
# =============================================================================
M = P["NDRAW_UR"]
z = rng.normal(0, 1, M)
expit = lambda x: 1.0 / (1.0 + np.exp(-x))
logit_c = math.log(P["rC_median"] / (1 - P["rC_median"]))
rC = expit(logit_c + P["rC_logit_sd"] * z)
rD = np.clip(expit(logit_c + P["rC_logit_sd"] * z +
                   rng.normal(P["delta_mean"], P["delta_sd"], M)), 1e-4, 0.999)

ur_rows, ur_summary = [], {}
for metric, r in (("cases", rC), ("deaths", rD)):
    rq = np.percentile(r, QP)
    for quantity in ("reporting_rate", "underreporting_rate", "underreporting_factor"):
        if quantity == "reporting_rate":
            vals, nd = rq, 3
        elif quantity == "underreporting_rate":
            vals, nd = 1.0 - rq[::-1], 3
        else:
            vals, nd = (1.0 / rq)[::-1], 2
        vals = np.sort(np.round(vals, nd))
        ur_summary[f"{metric}|{quantity}"] = [float(v) for v in vals]
        ur_rows.append(dict(
            forecast_date=str(FORECAST_DATE), anchor_date=str(ANCHOR_DATE),
            country=COUNTRY, metric=metric, quantity=quantity,
            **{c: f"%.{nd}f" % v for (c, _), v in zip(QCOLS, vals)}))
implied_true_cfr = (ANCHOR["deaths"] / ANCHOR["cases"]) * (rC / rD)

# =============================================================================
# 6. DELIVERABLE 3.5 — LATE REPORTING (cohort week ending 2026-10-11)
# =============================================================================
S = P["NSCEN"]
daily_trend = math.log(G_CUR["cases"]) / 7.0
ages = np.arange(6, -1, -1)                       # 6..0 days old at 2026-10-11
wts = np.exp(daily_trend * (-ages)); wts /= wts.sum()

lr_rows, lr_summary = [], {}
for metric, mix in (("cases", P["case_mix"]), ("deaths", P["death_mix"])):
    w0s = np.array([m[0] for m in mix]); mus = np.array([m[1] for m in mix])
    sds = np.array([m[2] for m in mix]); nc = len(mix)
    shapes = (mus / sds) ** 2
    scales0 = mus / shapes
    shared = np.exp(rng.normal(0, P["delay_shared_logsd"], S))
    comp = np.exp(rng.normal(0, P["delay_comp_logsd"], (S, nc)))
    wdraw = rng.dirichlet(w0s * P["dirichlet_conc"], S)
    fac = shared[:, None] * comp

    def mixF(t):
        out = np.zeros(S)
        for ci in range(nc):
            out += wdraw[:, ci] * gammainc(shapes[ci], t / (scales0[ci] * fac[:, ci]))
        return out

    Fnow = np.zeros(S); Fh = np.zeros((4, S))
    for j, age in enumerate(ages):
        Fnow += wts[j] * mixF(float(age))
        for h in range(4):
            Fh[h] += wts[j] * mixF(float(age + 7 * (h + 1)))
    unrep = 1.0 - Fnow
    still = 1.0 - Fh
    late = np.empty((4, S))
    late[0] = unrep - still[0]
    for h in range(1, 4):
        late[h] = still[h - 1] - still[h]
    chk = np.abs(unrep - (late.sum(axis=0) + still[3])).max()
    recs = [("unreported_this_week", 0, unrep)]
    recs += [("late_report_fraction", h + 1, late[h]) for h in range(4)]
    recs += [("still_unreported_fraction", h + 1, still[h]) for h in range(4)]
    for quantity, h, arr in recs:
        q = np.clip(np.round(np.percentile(arr, QP), 3), 0.0, 1.0)
        q = np.maximum.accumulate(q)
        lr_rows.append(dict(
            forecast_date=str(FORECAST_DATE), anchor_date=str(ANCHOR_DATE),
            current_week_ending=str(CURRENT_WEEK_ENDING), country=COUNTRY,
            metric=metric, quantity=quantity,
            horizon=("0" if h == 0 else f"+{h}"),
            horizon_week_ending=str(CURRENT_WEEK_ENDING + TD(days=7 * h)),
            **{c: "%.3f" % v for (c, _), v in zip(QCOLS, q)}))
    lr_summary[metric] = dict(
        scenario_identity_max_abs_error=float(chk),
        unreported=float(np.median(unrep)),
        late=[float(np.median(late[h])) for h in range(4)],
        still=[float(np.median(still[h])) for h in range(4)],
        mix_mean_days=float(sum(w * m for w, m, _ in mix)),
        F50_days=float(np.interp(0.5, [float(np.median(mixF(float(t)))) for t in range(0, 61)],
                                 list(range(0, 61)))),
        F90_days=float(np.interp(0.9, [float(np.median(mixF(float(t)))) for t in range(0, 61)],
                                 list(range(0, 61)))))

for metric in ("cases", "deaths"):
    urow = [r for r in lr_rows if r["metric"] == metric
            and r["quantity"] == "unreported_this_week"][0]
    srows = sorted([r for r in lr_rows if r["metric"] == metric
                    and r["quantity"] == "still_unreported_fraction"],
                   key=lambda r: int(r["horizon"].replace("+", "")))
    for c, _ in QCOLS:
        prev = float(urow[c])
        for r in srows:
            v = min(float(r[c]), prev)
            r[c] = "%.3f" % v
            prev = v

# =============================================================================
# 7. WRITE
# =============================================================================
def write(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    print("wrote", path, len(rows), "rows")


OUTD = os.path.join(ROOT, "forecasts", "all")
TAG = "2026-10-13_full.csv"
H_NUM = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
         "horizon", "horizon_date"] + [c for c, _ in QCOLS]
H_TP = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "event",
        "horizon", "horizon_date", "probability"]
H_SP = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
        "neighbour_country", "event", "horizon", "horizon_date", "probability"]
H_UR = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + [c for c, _ in QCOLS]
H_LR = ["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
        "quantity", "horizon", "horizon_week_ending"] + [c for c, _ in QCOLS]

write(os.path.join(OUTD, "numbers", TAG), H_NUM, numbers_rows)
write(os.path.join(OUTD, "turning_points", TAG), H_TP, tp_rows)
write(os.path.join(OUTD, "spread", TAG), H_SP, spread_rows)
write(os.path.join(OUTD, "underreporting", TAG), H_UR, ur_rows)
write(os.path.join(OUTD, "future_underreporting", TAG), H_LR, lr_rows)

# =============================================================================
# 8. DIAGNOSTICS
# =============================================================================
lsd = lambda a: [float((math.log(np.percentile(a[k], 95)) -
                        math.log(np.percentile(a[k], 5))) / 3.28971) for k in range(4)]
diag = {
    "seed": SEED, "npath": N,
    "frame": {"forecast_date": str(FORECAST_DATE), "anchor_date": str(ANCHOR_DATE),
              "anchor": ANCHOR, "horizons": [str(h) for h in HORIZ],
              "days_from_anchor": DFA, "block_days": BLOCK_DAYS,
              "current_week_ending": str(CURRENT_WEEK_ENDING)},
    "L0": {"cases": L0_C, "deaths": L0_D},
    "g_current": G_CUR, "g_estimator_parts": G_PARTS,
    "rt_proxy": {m: float((1 + (math.log(G_CUR[m]) / 7.0) / ((15.4 / 9.3) ** 2 / 15.4))
                          ** ((15.4 / 9.3) ** 2)) for m in G_CUR},
    "halving_days": {m: float(-math.log(2) / (math.log(G_CUR[m]) / 7.0)) for m in G_CUR},
    "bloc_median_weekly_equiv_before_blend": bloc_med,
    "deterministic_bloc_path": det,
    "persistence_target": pers_med, "blend_factor": blend_f,
    "composition_DC_ratio_path": comp_ratio_path,
    "bloc_share_path_ItNkOt": bloc_share_path,
    "median_new_cases": [int(np.median(newc[k])) for k in range(4)],
    "median_new_deaths": [int(np.median(newd[k])) for k in range(4)],
    "median_weekly_equiv_cases": [float(np.median(newc[k] * 7.0 / BLOCK_DAYS[k])) for k in range(4)],
    "median_weekly_equiv_deaths": [float(np.median(newd[k] * 7.0 / BLOCK_DAYS[k])) for k in range(4)],
    "median_cum_cases": [int(np.median(cumc[k])) for k in range(4)],
    "median_cum_deaths": [int(np.median(cumd[k])) for k in range(4)],
    "median_DC_ratio_block": [float(np.median(newd[k]) / np.median(newc[k])) for k in range(4)],
    "implied_logsd_cases_new": lsd(newc), "implied_logsd_deaths_new": lsd(newd),
    "turning_points": tp_summary,
    "spillover": {"gamma_a": a_gam, "gamma_b": b_gam,
                  "lamU_mean": float(lamU.mean()),
                  "lamU_q5_50_95": [float(np.percentile(lamU, p)) for p in (5, 50, 95)],
                  "uganda_p4_sensitivity_kenya_weight": {
                      str(kw): round(float(1 - (1 + float(np.median(X[3])) /
                                   b_gam) ** (-(0.5 + P["early_period_downweight"] *
                                                ug["n_report_days_with_new_cases"] + kw))), 4)
                      for kw in (0.0, 0.25, 0.5, 1.0)},
                  "median_cum_exposure": [float(np.median(X[k])) for k in range(4)],
                  "raw_any_before_rounding": raw_any,
                  "imported": {nb: [float(v) for v in p_imp[nb]] for nb in p_imp},
                  "local": {nb: [float(v) for v in p_loc[nb]] for nb in p_loc},
                  "sum_pi_imported": [float(round(sum(p_imp[nb][k] for nb in NEIGHBOURS), 3))
                                      for k in range(4)],
                  "max_pi_imported": [float(max(p_imp[nb][k] for nb in NEIGHBOURS))
                                      for k in range(4)],
                  "sum_pi_local": [float(round(sum(p_loc[nb][k] for nb in NEIGHBOURS), 3))
                                   for k in range(4)],
                  "max_pi_local": [float(max(p_loc[nb][k] for nb in NEIGHBOURS))
                                   for k in range(4)]},
    "underreporting": ur_summary,
    "implied_true_cfr_q5_50_95": [float(np.percentile(implied_true_cfr, p)) for p in (5, 50, 95)],
    "reported_cfr_anchor": ANCHOR["deaths"] / ANCHOR["cases"],
    "late_reporting": lr_summary,
    "params": {k: v for k, v in P.items()},
}
json.dump(diag, open(os.path.join(CODE, "_forecast_2026-10-13.json"), "w"), indent=1, default=str)
for k in ("L0", "g_current", "g_estimator_parts", "rt_proxy", "halving_days",
          "deterministic_bloc_path",
          "bloc_median_weekly_equiv_before_blend", "persistence_target", "blend_factor",
          "composition_DC_ratio_path", "median_new_cases", "median_new_deaths",
          "median_weekly_equiv_cases", "median_weekly_equiv_deaths",
          "median_cum_cases", "median_cum_deaths", "median_DC_ratio_block",
          "implied_logsd_cases_new", "implied_logsd_deaths_new",
          "implied_true_cfr_q5_50_95"):
    print(k, diag[k])
print("TP:", json.dumps({k: v["published"] for k, v in tp_summary.items()}, indent=1))
print("TP thresholds (new-count scale):",
      json.dumps({k: dict(reaccel=round(v["new_threshold_reaccel"]),
                          plateau=round(v["new_threshold_plateau"]),
                          peak=round(v["new_threshold_peak"]),
                          Wmed=round(v["W_median"], 1)) for k, v in tp_summary.items()}, indent=1))
print("imported:", json.dumps(diag["spillover"]["imported"], indent=1))
print("local:", json.dumps(diag["spillover"]["local"], indent=1))
print("exposure:", diag["spillover"]["median_cum_exposure"],
      "lamU mean", diag["spillover"]["lamU_mean"], "a,b", a_gam, b_gam)
print("UR:", json.dumps(ur_summary, indent=1))
print("LR:", json.dumps(lr_summary, indent=1))
