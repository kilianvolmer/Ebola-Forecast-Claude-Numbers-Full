#!/usr/bin/env python3
"""
Combined DRC BDBV-2026 forecast set, forecast_date 2026-09-29 (one shared frame, five CSVs).

One Monte-Carlo ensemble drives Numbers (3.1), Turning points (3.2) and Spillover (3.3);
one comonotone reporting-rate posterior drives Underreporting (3.4); one delay-distribution
scenario ensemble drives Late reporting (3.5).

Every judgment call is a NAMED PARAMETER in the PARAMS block below with its evidence source.
Current-outbreak counts come only from reasoning/code/_evidence_2026-09-29.json, which is
built solely from data/processed/* (see all_forecast_evidence_2026-09-29.py).

Outputs
  forecasts/all/numbers/2026-09-29_full.csv               16 rows
  forecasts/all/turning_points/2026-09-29_full.csv        40 rows
  forecasts/all/spread/2026-09-29_full.csv                80 rows
  forecasts/all/underreporting/2026-09-29_full.csv         6 rows
  forecasts/all/future_underreporting/2026-09-29_full.csv 18 rows
"""
import csv, json, math, os, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
EV   = json.load(open(os.path.join(ROOT, "reasoning/code/_evidence_2026-09-29.json")))
RNG  = np.random.default_rng(20260929)
N    = 240_000          # ensemble size for the epidemic model
NS   = 120_000          # scenario count for the reporting-rate / delay ensembles

# =====================================================================================
# PARAMS -- every judgment call, with what it rests on
# =====================================================================================
P = {
 # ---- shared frame (all from the repo series, via the evidence script) -------------
 "forecast_date":      EV["forecast_date"],            # runtime contract
 "anchor_date":        EV["anchor_date"],              # latest repo row <= cutoff
 "anchor_cases":       EV["anchor_cases"],             # 8067
 "anchor_deaths":      EV["anchor_deaths"],            # 3901
 "horizon_dates":      EV["horizon_dates"],
 "days_from_anchor":   EV["days_from_anchor"],         # 8,15,22,29
 "current_week_ending":EV["current_week_ending"],      # 2026-09-27
 "L0_cases":           EV["L0_cases_7d_to_anchor"],    # 395 reported confirmed cases, 7d to anchor
 "L0_deaths":          EV["L0_deaths_7d_to_anchor"],   # 202

 # ---- composition of current incidence (province blocs) ---------------------------
 # Bloc A = "declining bloc": Ituri + Haut-Uele + minor decliners.
 # Bloc B = "volatile bloc" : North Kivu (post-peak) + emergent zones (Tshopo, Sud-Ubangi,
 #          Bas-Uele, Dungu).
 # share_A from the Ituri share of the 2026-09-24..26 national increment:
 #   Ituri 6,032 (WHO DON, as of 23 Sep) -> 6,155 (ECDC, 8,067-total update) = 123 of 177 = 69.5%,
 #   plus Haut-Uele ~3.5pp  ->  0.73.  [WHO DON 2026-DON618; ECDC 2026-09-28]
 "share_A_mean": 0.73, "share_A_sd": 0.060,

 # the observed trailing-7 total is one noisy realisation of the underlying current
 # intensity; L0_logsd is that measurement uncertainty (Poisson CV on 395 is 0.050).
 "L0_logsd": 0.060,

 # bloc A weekly growth now: Ituri -26% over 21 days -> 0.74^(1/3)=0.9048;
 # Haut-Uele -15%/21d -> 0.9472  [UN News / WHO briefing 2026-09-23]
 "gA_now_med": 0.905, "gA_now_logsd": 0.070,

 # national weekly growth now: ensemble of the four reactive estimators on the repo series
 "gNat_now_med": EV["growth"]["cases"]["adopted_ghat"], "gNat_now_logsd": 0.070,
 # bloc B's current growth is SOLVED from  gNat = sA*gA + (1-sA)*gB  (composition identity)
 "gB_floor": 0.25, "gB_cap": 1.35,

 # long-run attractors of the weekly growth factor and the speed of reversion to them.
 # Rationale: sub-epidemic dynamics -- DRC EVD waves stall at a lower level rather than
 # decline monotonically (Chowell/Tariq/Hyman BMC Med 2019, very low decline parameter q);
 # residual chains in new, remote health zones keep a floor under the decline.
 "gA_inf_mean": 0.930, "gA_inf_sd": 0.065, "gA_inf_lo": 0.80, "gA_inf_hi": 1.06, "rhoA": 0.75,
 "gB_inf_mean": 0.920, "gB_inf_sd": 0.100, "gB_inf_lo": 0.70, "gB_inf_hi": 1.15, "rhoB": 0.55,

 # persistent weekly innovations on ln g (AR(1) with memory psi)
 "sig_gA": 0.090, "sig_gB": 0.165, "psi": 0.86,

 # regime shocks (documented EVD behaviour, not tuning)
 # up: DRC 2018-20 resurgences were NOT anticipated by any model (J R Soc Interface 2020)
 "p_reaccel_shock": 0.10, "reaccel_mu": 0.30, "reaccel_sd": 0.15,
 # down: a decisive response breakthrough
 "p_control_shock": 0.06, "control_mu": -0.25, "control_sd": 0.12,

 # reporting artifacts on a block (backlog release / reporting gap). The series contains
 # one documented backlog day (2026-07-22, +369 cases, +236 deaths in 24h).
 "p_report_shock": 0.12, "backlog_share": 0.5, "backlog_lo": 1.20, "backlog_hi": 1.60,
 "gap_lo": 0.62, "gap_hi": 0.88,

 # observation dispersion (negative binomial); weekly residual log-sd around a local
 # log-linear trend is 0.081 (cases) / 0.118 (deaths); the part not explained by growth
 # variation is assigned to observation noise.
 "obs_logsd_cases": 0.115, "obs_logsd_deaths": 0.130,

 # deaths ~ phi * (w0*cases_t + (1-w0)*cases_{t-7}).  Empirical CV is minimised at w0=1.0,
 # but pure contemporaneity is inflated by shared reporting-day noise and a short lag is
 # expected (onset-to-death 9.3 d, Lancet ID 2024), so a small lag term is retained.
 "death_kernel_w0": 0.85,
 "phi0_med": 0.500,        # 0.6*anchor-week value (0.4968) + 0.4*recent-8 mean (0.5055)
 "phi0_logsd": 0.055,
 "phi_drift_mean": 0.000, "phi_drift_sd": 0.015, "phi_rw_sd": 0.030,
 "phi_lo": 0.30, "phi_hi": 0.70,

 # day-of-week multipliers (56 days to anchor, from the repo series)
 "dow_cases":  EV["dow_cases"], "dow_deaths": EV["dow_deaths"],

 # ---- turning points ---------------------------------------------------------------
 "plateau_halfwidth_log": math.log(1.075),   # net |change| <= 7.5% at the endpoint = plateau
 "steeper_margin_log":    0.095,             # peak_decline = avg weekly decline >= 9.5 log-pts
                                             # steeper per week than the metric's current rate
 "ghat_cases_now":  EV["growth"]["cases"]["adopted_ghat"],   # 0.8144
 "ghat_deaths_now": EV["growth"]["deaths"]["adopted_ghat"],  # 0.8339

 # ---- underreporting (3.4) ---------------------------------------------------------
 # case reporting rate: only 15-20% of confirmed cases were previously known contacts and
 # 10.6 contacts/case vs >=20 target (MMWR mm7535e1, Aug 2026); ~30,000 contacts identified
 # vs >400,000 expected (Africa CDC, 2026-09-25); ~1 in 3 new infections found only after a
 # community death (WHO briefing 2026-09-23); against 25 labs / 2,500 tests-day capacity,
 # 49 ETCs, 88% follow-up of listed contacts, and the Dalziel 2018 benchmark (0.27-0.68 early
 # rising to >=0.83 late in West Africa).
 "rC_median": 0.660, "rC_logit_sd": 0.620,
 # deaths are better ascertained than cases (post-mortem confirmation is actively finding
 # ~1/3 of all infections); delta is the logit gap.
 "rD_delta_mean": 0.470, "rD_delta_sd": 0.280,
 "cfr_reported_cum": EV["cfr_cumulative_reported"],   # 0.4836, for the implied-CFR check

 # ---- late reporting (3.5) ---------------------------------------------------------
 # cases, symptom onset -> confirmed report, 3-component mixture
 "case_delay": [
   # weight, mean days, sd days, label
   (0.62,  7.0, 4.0, "live case-finding: onset->alert->sample->sitrep"),
   (0.33, 12.3, 5.5, "post-mortem detection: onset->death (9.3d) + post-mortem confirmation"),
   (0.05, 45.0,30.0, "retrospective case-finding / data reconciliation")],
 # deaths, date of death -> confirmed-death report
 "death_delay": [
   (0.41,  2.0, 1.3, "death in an ETU of an already-confirmed case (41% of deaths, MMWR)"),
   (0.56,  5.5, 3.4, "community death, post-mortem confirmation (59% of deaths, MMWR)"),
   (0.03, 35.0,25.0, "retrospective reconciliation")],
 "delay_shared_logsd": 0.22,     # common scaling uncertainty on the delay distribution
 "delay_comp_logsd":   0.12,     # per-component
 "delay_weight_conc":  55.0,     # Dirichlet concentration on the mixture weights
 # cohort onset-day weights follow the current decline (-2.9%/day)
 "cohort_daily_logslope": math.log(EV["growth"]["cases"]["adopted_ghat"]) / 7.0,

 # ---- spillover (3.3) --------------------------------------------------------------
 # per-reported-DRC-case hazard of a CONFIRMED importation into Uganda (the reference
 # corridor). Uganda saw 9 distinct importation report-days over the first 1,040 DRC cases
 # and ZERO over the following 7,019 (repo: uganda cases csv + DRC series). The early regime
 # (no screening, unknown outbreak) is down-weighted rather than discarded.
 "early_period_downweight": 0.03,
 "jeffreys_a": 0.5,
 # corridor weights relative to Uganda = 1.0 (proximity of active transmission x movement
 # corridor x detection capacity); see reasoning file for each.
 "w": {"Uganda": 1.000, "South Sudan": 0.220, "Rwanda": 0.160,
       "Central African Republic": 0.100, "Burundi": 0.070,
       "Republic of the Congo": 0.060, "Tanzania": 0.040,
       "Zambia": 0.030, "Angola": 0.025},
 # P(an importation seeds >=1 DETECTED locally-acquired case)
 "q": {"Uganda": 0.30, "South Sudan": 0.50, "Rwanda": 0.22,
       "Central African Republic": 0.48, "Burundi": 0.38,
       "Republic of the Congo": 0.40, "Tanzania": 0.28,
       "Zambia": 0.30, "Angola": 0.32},
 # shared export-intensity factor (dependence across neighbours, beyond the shared DRC path)
 "export_shared_logsd": 0.35,
 # secondary-case detection timing: serial interval + detection delay
 "si_mean": 15.4, "si_sd": 9.3, "secdet_mean": 5.0, "secdet_sd": 3.0,
}
NEIGHBOURS = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
              "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]

QCOLS = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10",
         "median","hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QLEV  = np.array([5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]) / 100.0

anchor_date = dt.date.fromisoformat(P["anchor_date"])
hdates      = [dt.date.fromisoformat(h) for h in P["horizon_dates"]]
cwe         = dt.date.fromisoformat(P["current_week_ending"])
BLOCK_END   = [(h - anchor_date).days for h in hdates]          # 8,15,22,29
BLOCK_START = [1] + [b + 1 for b in BLOCK_END[:-1]]             # 1,9,16,23
NDAY        = BLOCK_END[-1]                                     # 29

# =====================================================================================
# 1. EPIDEMIC ENSEMBLE  (Numbers + Turning points + the incidence path for Spillover)
# =====================================================================================
def trunc_normal(mean, sd, lo, hi, n):
    x = RNG.normal(mean, sd, n)
    return np.clip(x, lo, hi)

def beta_from_mean_sd(m, s, n):
    k = m * (1 - m) / s**2 - 1
    return RNG.beta(m * k, (1 - m) * k, n)

# --- draw path parameters -------------------------------------------------------------
sA      = beta_from_mean_sd(P["share_A_mean"], P["share_A_sd"], N)
gA_now  = np.exp(RNG.normal(math.log(P["gA_now_med"]), P["gA_now_logsd"], N))
gN_now  = np.exp(RNG.normal(math.log(P["gNat_now_med"]), P["gNat_now_logsd"], N))
gB_now  = np.clip((gN_now - sA * gA_now) / (1 - sA), P["gB_floor"], P["gB_cap"])
gA_inf  = trunc_normal(P["gA_inf_mean"], P["gA_inf_sd"], P["gA_inf_lo"], P["gA_inf_hi"], N)
gB_inf  = trunc_normal(P["gB_inf_mean"], P["gB_inf_sd"], P["gB_inf_lo"], P["gB_inf_hi"], N)

NW = 5                                   # weekly growth steps needed to cover 29 days
lgA = np.zeros((N, NW)); lgB = np.zeros((N, NW))
etaA = np.zeros(N); etaB = np.zeros(N)
dA0 = np.log(gA_now) - np.log(gA_inf)
dB0 = np.log(gB_now) - np.log(gB_inf)
# regime shocks: a persistent additive shift to ln g from a randomly chosen week onwards
shock_up   = (RNG.random(N) < P["p_reaccel_shock"])
shock_dn   = (RNG.random(N) < P["p_control_shock"]) & (~shock_up)
shock_week = RNG.integers(0, NW, N)
shock_mag  = np.where(shock_up,  RNG.normal(P["reaccel_mu"], P["reaccel_sd"], N),
             np.where(shock_dn,  RNG.normal(P["control_mu"], P["control_sd"], N), 0.0))
for k in range(NW):
    etaA = P["psi"] * etaA + RNG.normal(0, P["sig_gA"], N)
    etaB = P["psi"] * etaB + RNG.normal(0, P["sig_gB"], N)
    act  = (k >= shock_week).astype(float) * shock_mag
    lgA[:, k] = np.log(gA_inf) + (P["rhoA"] ** (k + 1)) * dA0 + etaA + act
    lgB[:, k] = np.log(gB_inf) + (P["rhoB"] ** (k + 1)) * dB0 + etaB + act
lgA = np.clip(lgA, math.log(0.35), math.log(1.60))
lgB = np.clip(lgB, math.log(0.25), math.log(1.80))

# --- daily intensity ------------------------------------------------------------------
# day offset u relative to the anchor. Weekly factor g_k governs u in (7(k-1), 7k].
# Back-cast (u<=0) uses the bloc's current growth, so the model reproduces the observed
# trailing-7 total exactly after calibration.
u_fwd  = np.arange(1, NDAY + 1)
wk_idx = np.minimum((u_fwd - 1) // 7, NW - 1)
u_bak  = np.arange(-6, 1)

dowc = np.array([P["dow_cases"][str(i)] if str(i) in P["dow_cases"] else P["dow_cases"][i] for i in range(7)])
dowd = np.array([P["dow_deaths"][str(i)] if str(i) in P["dow_deaths"] else P["dow_deaths"][i] for i in range(7)])
wd_fwd = np.array([(anchor_date + dt.timedelta(days=int(u))).weekday() for u in u_fwd])
wd_bak = np.array([(anchor_date + dt.timedelta(days=int(u))).weekday() for u in u_bak])

def bloc_daily(lg, g_now, L0_bloc):
    """daily reported-case intensity for one bloc, calibrated so the trailing-7 sum == L0_bloc"""
    rate_f = lg[:, wk_idx] / 7.0                            # (N, NDAY) daily log-growth
    cum_f  = np.cumsum(rate_f, axis=1)                      # relative to u=0
    rate_b = (np.log(g_now) / 7.0)[:, None]                 # back-cast rate
    cum_b  = rate_b * u_bak[None, :]                        # u<=0 (negative offsets)
    base_b = np.exp(cum_b) * dowc[wd_bak][None, :]
    scale  = L0_bloc[:, None] / base_b.sum(axis=1, keepdims=True)
    mu_f   = scale * np.exp(cum_f) * dowc[wd_fwd][None, :]
    mu_b   = scale * base_b
    return mu_f, mu_b

L0mult = np.exp(RNG.normal(-0.5 * P["L0_logsd"]**2, P["L0_logsd"], N))   # mean-preserving
LA0 = sA * P["L0_cases"] * L0mult; LB0 = (1 - sA) * P["L0_cases"] * L0mult
muA_f, muA_b = bloc_daily(lgA, gA_now, LA0)
muB_f, muB_b = bloc_daily(lgB, gB_now, LB0)
muC_f = muA_f + muB_f                 # (N, 29) forward daily case intensity
muC_b = muA_b + muB_b                 # (N, 7)  back-cast (u=-6..0)

# deaths: phi * (w0*C(u) + (1-w0)*C(u-7)), with a day-of-week reweighting to the death profile
w0 = P["death_kernel_w0"]
muC_all = np.concatenate([muC_b, muC_f], axis=1)          # u = -6 .. 29  (index u+6)
def C_at(u):                                              # u >= -6
    return muC_all[:, u + 6]
lagC_f = np.stack([C_at(int(u) - 7) if u - 7 >= -6 else C_at(-6) for u in u_fwd], axis=1)
lagC_b = np.stack([C_at(int(u) - 7) if u - 7 >= -6 else
                   C_at(-6) * np.exp((np.log(gN_now) / 7.0) * (u - 7 + 6)) for u in u_bak], axis=1)
# remove the case day-of-week profile and impose the death one
dow_adj_f = (dowd[wd_fwd] / dowc[wd_fwd])[None, :]
dow_adj_b = (dowd[wd_bak] / dowc[wd_bak])[None, :]
baseD_f = (w0 * muC_f + (1 - w0) * lagC_f) * dow_adj_f
baseD_b = (w0 * muC_b + (1 - w0) * lagC_b) * dow_adj_b

phi0 = np.exp(RNG.normal(math.log(P["phi0_med"]), P["phi0_logsd"], N))
# renormalise phi0 so the model reproduces the observed trailing-7 deaths on the median path
phi0 = phi0 * (P["L0_deaths"] / (phi0 * baseD_b.sum(axis=1))) ** 0.6   # 60% shrink to the anchor week
phi_drift = RNG.normal(P["phi_drift_mean"], P["phi_drift_sd"], N)
phi_rw = np.cumsum(RNG.normal(0, P["phi_rw_sd"], (N, NW)), axis=1)
lphi_w = np.log(phi0)[:, None] + phi_drift[:, None] * (np.arange(NW) + 1)[None, :] + phi_rw
phi_f  = np.clip(np.exp(lphi_w[:, wk_idx]), P["phi_lo"], P["phi_hi"])
muD_f  = phi_f * baseD_f

# --- block totals with reporting shocks and observation noise --------------------------
def negbin(mu, logsd):
    """NegBin draw whose extra-Poisson CV matches `logsd` at the block scale."""
    var_extra = np.maximum(logsd**2 - 1.0 / np.maximum(mu, 1e-9), 0.0)
    k = np.where(var_extra > 1e-12, 1.0 / np.maximum(var_extra, 1e-12), 1e9)
    p = k / (k + mu)
    return RNG.negative_binomial(np.maximum(k, 1e-3), np.clip(p, 1e-9, 1 - 1e-9))

shock_blk = np.zeros((N, 4))
hit = RNG.random((N, 4)) < P["p_report_shock"]
isb = RNG.random((N, 4)) < P["backlog_share"]
shock_blk = np.where(hit & isb, RNG.uniform(P["backlog_lo"], P["backlog_hi"], (N, 4)),
            np.where(hit & ~isb, RNG.uniform(P["gap_lo"], P["gap_hi"], (N, 4)), 1.0))
# a backlog release in block k is (partly) borrowed from block k+1 and vice versa
comp = np.ones((N, 4))
for k in range(3):
    comp[:, k + 1] = np.where(shock_blk[:, k] != 1.0, 1.0 - 0.45 * (shock_blk[:, k] - 1.0), 1.0)
shock_blk = shock_blk * comp

newC = np.zeros((N, 4), dtype=np.int64)
newD = np.zeros((N, 4), dtype=np.int64)
muC_blk = np.zeros((N, 4)); muD_blk = np.zeros((N, 4))
for k in range(4):
    s, e = BLOCK_START[k] - 1, BLOCK_END[k]
    muC_blk[:, k] = muC_f[:, s:e].sum(axis=1) * shock_blk[:, k]
    muD_blk[:, k] = muD_f[:, s:e].sum(axis=1) * shock_blk[:, k]
    newC[:, k] = negbin(muC_blk[:, k], P["obs_logsd_cases"])
    newD[:, k] = negbin(muD_blk[:, k], P["obs_logsd_deaths"])

cumC = P["anchor_cases"] + np.cumsum(newC, axis=1)
cumD = P["anchor_deaths"] + np.cumsum(newD, axis=1)

def qrow(x):
    return [int(round(v)) for v in np.quantile(x, QLEV)]

# ---------- write Numbers --------------------------------------------------------------
os.makedirs(os.path.join(ROOT, "forecasts/all/numbers"), exist_ok=True)
num_rows = []
for metric, new_, cum_ in (("cases", newC, cumC), ("deaths", newD, cumD)):
    for typ, arr in (("new", new_), ("cumulative", cum_)):
        for k in range(4):
            q = qrow(arr[:, k])
            if typ == "cumulative":                  # enforce >= anchor and non-decreasing
                anc = P["anchor_cases"] if metric == "cases" else P["anchor_deaths"]
                q = [max(v, anc) for v in q]
            num_rows.append(dict(forecast_date=P["forecast_date"], anchor_date=P["anchor_date"],
                                 days_from_anchor=P["days_from_anchor"][k], country="DRC",
                                 metric=metric, type=typ, horizon=f"+{k+1}",
                                 horizon_date=P["horizon_dates"][k],
                                 **dict(zip(QCOLS, q))))
# monotone across horizons at each quantile for cumulative
for metric in ("cases", "deaths"):
    rows = [r for r in num_rows if r["metric"] == metric and r["type"] == "cumulative"]
    for c in QCOLS:
        for i in range(1, 4):
            rows[i][c] = max(rows[i][c], rows[i - 1][c])
# ascending across quantile columns within every row
for r in num_rows:
    prev = -10**12
    for c in QCOLS:
        r[c] = max(r[c], prev); prev = r[c]

with open(os.path.join(ROOT, "forecasts/all/numbers/2026-09-29_full.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["forecast_date","anchor_date","days_from_anchor","country",
                                      "metric","type","horizon","horizon_date"] + QCOLS)
    w.writeheader(); w.writerows(num_rows)

# =====================================================================================
# 2. TURNING POINTS -- classify every path of the SAME ensemble
# =====================================================================================
os.makedirs(os.path.join(ROOT, "forecasts/all/turning_points"), exist_ok=True)
tp_rows = []
blk_days = np.array([BLOCK_END[0]] + [7, 7, 7], dtype=float)
t_weeks  = np.array(BLOCK_END, dtype=float) / 7.0        # elapsed weeks at each endpoint

for metric, arr, L0, ghat in (("cases",  newC, P["L0_cases"],  P["ghat_cases_now"]),
                              ("deaths", newD, P["L0_deaths"], P["ghat_deaths_now"])):
    W = arr / blk_days[None, :] * 7.0                    # weekly-equivalent new reports
    c = np.log(np.maximum(W, 0.5) / L0)                  # net log change vs now (endpoint)
    gbar = c / t_weeks[None, :]                          # average weekly log-growth
    thr_steep = math.log(ghat) - P["steeper_margin_log"]
    hw = P["plateau_halfwidth_log"]
    reac = c >  hw
    plat = np.abs(c) <= hw
    peak = (c < -hw) & (gbar <= thr_steep)
    cont = (c < -hw) & (gbar >  thr_steep)
    for k in range(4):
        pr = {"reacceleration": reac[:, k].mean(), "plateau": plat[:, k].mean(),
              "peak_decline": peak[:, k].mean(), "continued_trend": cont[:, k].mean()}
        pr = {e: round(v, 2) for e, v in pr.items()}
        # make the rounded numbers exactly consistent: continued_trend = 1 - the other three
        pr["continued_trend"] = round(1.0 - (pr["reacceleration"] + pr["plateau"] + pr["peak_decline"]), 2)
        any_ch = round(pr["reacceleration"] + pr["plateau"] + pr["peak_decline"], 2)
        for ev_, p_ in (("continued_trend", pr["continued_trend"]), ("any_substantial_change", any_ch),
                        ("plateau", pr["plateau"]), ("peak_decline", pr["peak_decline"]),
                        ("reacceleration", pr["reacceleration"])):
            tp_rows.append(dict(forecast_date=P["forecast_date"], anchor_date=P["anchor_date"],
                                days_from_anchor=P["days_from_anchor"][k], country="DRC",
                                metric=metric, event=ev_, horizon=f"+{k+1}",
                                horizon_date=P["horizon_dates"][k], probability=f"{p_:.2f}"))
with open(os.path.join(ROOT, "forecasts/all/turning_points/2026-09-29_full.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["forecast_date","anchor_date","days_from_anchor","country",
                                      "metric","event","horizon","horizon_date","probability"])
    w.writeheader(); w.writerows(tp_rows)

# =====================================================================================
# 3. SPILLOVER -- hazards driven by the SAME daily DRC incidence paths
# =====================================================================================
os.makedirs(os.path.join(ROOT, "forecasts/all/spread"), exist_ok=True)
NSP = 120_000
sel = RNG.choice(N, NSP, replace=False)
mu_sp = muC_f[sel]                                        # (NSP, 29) daily reported incidence

# per-reported-case Uganda hazard: Gamma posterior blending the early regime (down-weighted)
# with the recent zero-event exposure
a_post = P["jeffreys_a"] + P["early_period_downweight"] * EV["export_exposure"]["uganda_event_days_early"]
b_post = EV["export_exposure"]["exposure_recent_zero_event_cases"] + \
         P["early_period_downweight"] * EV["export_exposure"]["exposure_early_cases"]
lam_U = RNG.gamma(a_post, 1.0 / b_post, NSP)
xi    = np.exp(RNG.normal(-0.5 * P["export_shared_logsd"]**2, P["export_shared_logsd"], NSP))

si_a = (P["si_mean"] / P["si_sd"]) ** 2; si_s = P["si_mean"] / si_a
sd_a = (P["secdet_mean"] / P["secdet_sd"]) ** 2; sd_s = P["secdet_mean"] / sd_a

imp_first = {}     # first importation-report day per neighbour (inf if none)
loc_first = {}
for nb in NEIGHBOURS:
    lam = lam_U * xi * P["w"][nb]
    inten = lam[:, None] * mu_sp                                     # (NSP, 29)
    ev_cnt = RNG.poisson(inten)
    has = ev_cnt > 0
    day = np.where(has, np.arange(1, NDAY + 1)[None, :], NDAY + 999)
    first_imp = day.min(axis=1).astype(float)
    imp_first[nb] = first_imp
    # local transmission: each importation day may seed a detected secondary case
    seeds = has & (RNG.random((NSP, NDAY)) < P["q"][nb])
    lag = RNG.gamma(si_a, si_s, (NSP, NDAY)) + RNG.gamma(sd_a, sd_s, (NSP, NDAY))
    loc_day = np.where(seeds, np.arange(1, NDAY + 1)[None, :] + lag, NDAY + 999)
    loc_first[nb] = loc_day.min(axis=1)

imp_any = np.full(NSP, NDAY + 999.0); loc_any = np.full(NSP, NDAY + 999.0)
for nb in NEIGHBOURS:
    imp_any = np.minimum(imp_any, imp_first[nb]); loc_any = np.minimum(loc_any, loc_first[nb])
series = {nb: (imp_first[nb], loc_first[nb]) for nb in NEIGHBOURS}
series["ANY_NEIGHBOUR"] = (imp_any, loc_any)

pub = {}                                                   # published (rounded) probabilities
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    fi, fl = series[nb]
    pim = [float((fi <= BLOCK_END[k]).mean()) for k in range(4)]
    plo = [float((fl <= BLOCK_END[k]).mean()) for k in range(4)]
    for k in range(1, 4):                                  # cumulative -> non-decreasing
        pim[k] = max(pim[k], pim[k - 1]); plo[k] = max(plo[k], plo[k - 1])
    plo = [min(a, b) for a, b in zip(plo, pim)]            # local <= imported
    pub[nb] = {"imported_case": [round(x, 3) for x in pim],
               "local_transmission": [round(x, 3) for x in plo]}
# rounding each small per-neighbour probability to 3dp can push sum_i p_i below the Monte-Carlo
# ANY. Clamp the PUBLISHED ANY into [max_i p_i, min(1, sum_i p_i)] of the PUBLISHED values so the
# stated bound holds on the file as written.
for ev_ in ("imported_case", "local_transmission"):
    for k in range(4):
        ps = [pub[nb][ev_][k] for nb in NEIGHBOURS]
        pub["ANY_NEIGHBOUR"][ev_][k] = round(min(max(pub["ANY_NEIGHBOUR"][ev_][k], max(ps)),
                                                 min(1.0, sum(ps))), 3)
    for k in range(1, 4):                                  # keep it non-decreasing after clamping
        pub["ANY_NEIGHBOUR"][ev_][k] = max(pub["ANY_NEIGHBOUR"][ev_][k], pub["ANY_NEIGHBOUR"][ev_][k - 1])
for k in range(4):
    pub["ANY_NEIGHBOUR"]["local_transmission"][k] = min(pub["ANY_NEIGHBOUR"]["local_transmission"][k],
                                                        pub["ANY_NEIGHBOUR"]["imported_case"][k])
sp_rows = []
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    for ev_ in ("imported_case", "local_transmission"):
        for k in range(4):
            sp_rows.append(dict(forecast_date=P["forecast_date"], anchor_date=P["anchor_date"],
                                days_from_anchor=P["days_from_anchor"][k], source_countries="DRC",
                                neighbour_country=nb, event=ev_, horizon=f"+{k+1}",
                                horizon_date=P["horizon_dates"][k],
                                probability=f"{pub[nb][ev_][k]:.3f}"))
with open(os.path.join(ROOT, "forecasts/all/spread/2026-09-29_full.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["forecast_date","anchor_date","days_from_anchor","source_countries",
                                      "neighbour_country","event","horizon","horizon_date","probability"])
    w.writeheader(); w.writerows(sp_rows)

# =====================================================================================
# 4. UNDERREPORTING (present-state nowcast)
# =====================================================================================
os.makedirs(os.path.join(ROOT, "forecasts/all/underreporting"), exist_ok=True)
def logit(p): return math.log(p / (1 - p))
z  = RNG.normal(0, 1, NS)
rC = 1 / (1 + np.exp(-(logit(P["rC_median"]) + P["rC_logit_sd"] * z)))
dlt = RNG.normal(P["rD_delta_mean"], P["rD_delta_sd"], NS)
rD = 1 / (1 + np.exp(-(logit(P["rC_median"]) + P["rC_logit_sd"] * z + dlt)))
implied_cfr = P["cfr_reported_cum"] * (rC / rD)

ur_rows = []
for metric, r in (("cases", rC), ("deaths", rD)):
    qr = np.quantile(r, QLEV)                      # reporting_rate ascending
    qu = 1.0 - qr[::-1]                            # underreporting_rate (bounds swap)
    qf = 1.0 / qr[::-1]                            # underreporting_factor (bounds swap)
    for quantity, vals, dec in (("reporting_rate", qr, 3), ("underreporting_rate", qu, 3),
                                ("underreporting_factor", qf, 2)):
        v = [round(float(x), dec) for x in vals]
        for i in range(1, len(v)): v[i] = max(v[i], v[i - 1])
        ur_rows.append(dict(forecast_date=P["forecast_date"], anchor_date=P["anchor_date"],
                            country="DRC", metric=metric, quantity=quantity,
                            **{c: f"{x:.{dec}f}" for c, x in zip(QCOLS, v)}))
with open(os.path.join(ROOT, "forecasts/all/underreporting/2026-09-29_full.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["forecast_date","anchor_date","country","metric","quantity"] + QCOLS)
    w.writeheader(); w.writerows(ur_rows)

# =====================================================================================
# 5. LATE REPORTING (recent-week backfill)
# =====================================================================================
os.makedirs(os.path.join(ROOT, "forecasts/all/future_underreporting"), exist_ok=True)
from scipy.special import gammainc
def gamma_cdf_grid(shape, scale, xs):
    """regularised lower incomplete gamma P(a, x/theta), vectorised over draws x grid"""
    a = shape[:, None]; x = xs[None, :] / scale[:, None]
    return np.clip(np.where(x <= 0, 0.0, gammainc(a, np.maximum(x, 0.0))), 0.0, 1.0)

def late_report_block(spec, n):
    ws = np.array([s[0] for s in spec]); ms = np.array([s[1] for s in spec]); sds = np.array([s[2] for s in spec])
    W = RNG.dirichlet(ws * P["delay_weight_conc"], n)                          # (n,3)
    shared = np.exp(RNG.normal(0, P["delay_shared_logsd"], n))
    Ms = ms[None, :] * shared[:, None] * np.exp(RNG.normal(0, P["delay_comp_logsd"], (n, len(ms))))
    CV = (sds / ms)[None, :]
    SDs = Ms * CV
    shp = (Ms / SDs) ** 2; scl = Ms / shp
    ages = np.arange(0, 7)[::-1].astype(float)          # onset day 09-21..09-27 -> age 6..0
    cw = np.exp(P["cohort_daily_logslope"] * (-ages))   # cohort weights follow the decline
    cw = cw / cw.sum()
    xs_all = np.concatenate([ages + 7 * k for k in range(0, 5)])                # 35 evaluation points
    F = np.zeros((n, len(xs_all)))
    for j in range(len(ms)):
        F += W[:, j][:, None] * gamma_cdf_grid(shp[:, j], scl[:, j], xs_all)
    F = F.reshape(n, 5, 7)                                                     # [draw, k, cohort-day]
    rep_by = (F * cw[None, None, :]).sum(axis=2)                               # cumulative reported share by week k
    unrep0 = 1.0 - rep_by[:, 0]
    still  = 1.0 - rep_by[:, 1:]                                               # k=1..4
    late   = np.diff(np.concatenate([rep_by[:, :1], rep_by[:, 1:]], axis=1), axis=1)
    return unrep0, late, still

fu_rows = []
for metric, spec in (("cases", P["case_delay"]), ("deaths", P["death_delay"])):
    unrep0, late, still = late_report_block(spec, NS)
    def emit(quantity, arr, horizon, hwe):
        v = [round(float(x), 3) for x in np.quantile(arr, QLEV)]
        for i in range(1, len(v)): v[i] = max(v[i], v[i - 1])
        v = [min(max(x, 0.0), 1.0) for x in v]
        fu_rows.append(dict(forecast_date=P["forecast_date"], anchor_date=P["anchor_date"],
                            current_week_ending=P["current_week_ending"], country="DRC",
                            metric=metric, quantity=quantity, horizon=horizon, horizon_week_ending=hwe,
                            **{c: f"{x:.3f}" for c, x in zip(QCOLS, v)}))
    emit("unreported_this_week", unrep0, "0", P["current_week_ending"])
    for k in range(4):
        emit("late_report_fraction", late[:, k], f"+{k+1}", P["horizon_dates"][k])
    for k in range(4):
        emit("still_unreported_fraction", still[:, k], f"+{k+1}", P["horizon_dates"][k])
with open(os.path.join(ROOT, "forecasts/all/future_underreporting/2026-09-29_full.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["forecast_date","anchor_date","current_week_ending","country",
                                      "metric","quantity","horizon","horizon_week_ending"] + QCOLS)
    w.writeheader(); w.writerows(fu_rows)

# =====================================================================================
# diagnostics for the reasoning file
# =====================================================================================
diag = {
 "weekly_equiv_median_cases":  [float(np.median(newC[:, k]) / blk_days[k] * 7) for k in range(4)],
 "weekly_equiv_median_deaths": [float(np.median(newD[:, k]) / blk_days[k] * 7) for k in range(4)],
 "median_new_cases":  [int(np.median(newC[:, k])) for k in range(4)],
 "median_new_deaths": [int(np.median(newD[:, k])) for k in range(4)],
 "median_cum_cases":  [int(np.median(cumC[:, k])) for k in range(4)],
 "median_cum_deaths": [int(np.median(cumD[:, k])) for k in range(4)],
 "rel_width90_new_cases":  [float((np.quantile(newC[:,k],.95)-np.quantile(newC[:,k],.05))/np.median(newC[:,k])) for k in range(4)],
 "rel_width90_new_deaths": [float((np.quantile(newD[:,k],.95)-np.quantile(newD[:,k],.05))/np.median(newD[:,k])) for k in range(4)],
 # implied predictive log-sd of the block total (90% range / 3.29), to compare with the
 # in-sample backtest of a naive reactive extrapolator (all_forecast_backtest_2026-09-29.py)
 "implied_logsd_new_cases":  [float((np.log(np.quantile(newC[:,k],.95))-np.log(np.quantile(newC[:,k],.05)))/3.2897) for k in range(4)],
 "implied_logsd_new_deaths": [float((np.log(np.quantile(newD[:,k],.95))-np.log(np.quantile(newD[:,k],.05)))/3.2897) for k in range(4)],
 "implied_logsd50_new_cases": [float((np.log(np.quantile(newC[:,k],.75))-np.log(np.quantile(newC[:,k],.25)))/1.349) for k in range(4)],
 "implied_DC_ratio_median": [float(np.median(newD[:,k]/np.maximum(newC[:,k],1))) for k in range(4)],
 "gB_now_quantiles": [float(x) for x in np.quantile(gB_now, [.05,.25,.5,.75,.95])],
 "gA_now_quantiles": [float(x) for x in np.quantile(gA_now, [.05,.25,.5,.75,.95])],
 "gNat_now_quantiles": [float(x) for x in np.quantile(gN_now, [.05,.25,.5,.75,.95])],
 "implied_national_weekly_growth_median": [float(np.median(np.exp(np.log(sA[:,None]*np.exp(lgA[:,:4])+(1-sA[:,None])*np.exp(lgB[:,:4])))[:,k])) for k in range(4)],
 "phi0_quantiles": [float(x) for x in np.quantile(phi0, [.05,.5,.95])],
 "implied_cfr_true_quantiles": [float(x) for x in np.quantile(implied_cfr, [.05,.25,.5,.75,.95])],
 "reporting_rate_cases_q": [float(x) for x in np.quantile(rC, [.05,.25,.5,.75,.95])],
 "reporting_rate_deaths_q": [float(x) for x in np.quantile(rD, [.05,.25,.5,.75,.95])],
 "spill_lambda_U_q": [float(x) for x in np.quantile(lam_U, [.05,.5,.95])],
 "spill_lambda_U_mean": float(lam_U.mean()),
 "spill_posterior_a": a_post, "spill_posterior_b": b_post,
 "expected_drc_cases_by_horizon_median": [float(np.median(np.cumsum(muC_blk,axis=1)[:,k])) for k in range(4)],
}
for metric, spec in (("cases", P["case_delay"]), ("deaths", P["death_delay"])):
    u0, la, st = late_report_block(spec, 40000)
    diag[f"late_{metric}_unrep0_med"] = float(np.median(u0))
    diag[f"late_{metric}_late_med"]   = [float(np.median(la[:, k])) for k in range(4)]
    diag[f"late_{metric}_still_med"]  = [float(np.median(st[:, k])) for k in range(4)]
    diag[f"late_{metric}_mean_delay"] = float(sum(w * m for w, m, _, _ in spec))
json.dump(diag, open(os.path.join(ROOT, "reasoning/code/_forecast_2026-09-29.json"), "w"), indent=1)
json.dump({k: (v if not isinstance(v, (np.ndarray,)) else v.tolist()) for k, v in P.items()},
          open(os.path.join(ROOT, "reasoning/code/_params_2026-09-29.json"), "w"), indent=1, default=str)

print(json.dumps(diag, indent=1))
print("\nwrote 5 CSVs under forecasts/all/")
