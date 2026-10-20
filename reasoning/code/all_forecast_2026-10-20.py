#!/usr/bin/env python3
"""COMPLETE reconciled forecast set, DRC, 2026 Bundibugyo EVD outbreak.

forecast_date 2026-10-20 | anchor_date 2026-10-18 | cutoff 2026-10-20T01:00Z

ONE Monte Carlo ensemble drives Numbers (3.1), Turning points (3.2) and Spillover (3.3);
a separate coupled posterior drives Underreporting (3.4) and a separate delay ensemble
drives Late reporting (3.5).  Every judgment call is a named constant in PARAMS below.

Writes:
  forecasts/all/numbers/2026-10-20_full.csv              (16 rows)
  forecasts/all/turning_points/2026-10-20_full.csv       (40 rows)
  forecasts/all/spread/2026-10-20_full.csv               (80 rows)
  forecasts/all/underreporting/2026-10-20_full.csv        (6 rows)
  forecasts/all/future_underreporting/2026-10-20_full.csv (18 rows)
  reasoning/code/_forecast_2026-10-20.json               (diagnostics)
"""
import csv, json, math, random, datetime as dt
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SEED = 20261020

# ====================================================================== FRAME
FORECAST_DATE = dt.date(2026, 10, 20)
ANCHOR        = dt.date(2026, 10, 18)          # latest DRC row with both metrics
CUTOFF        = "2026-10-20T01:00Z"
ANCHOR_CASES  = 9552                            # in-repo, DRC_numerical_data_daily.csv
ANCHOR_DEATHS = 4602
HORIZ   = [dt.date(2026,10,25), dt.date(2026,11,1), dt.date(2026,11,8), dt.date(2026,11,15)]
DAYS    = [(h - ANCHOR).days for h in HORIZ]    # 7, 14, 21, 28  -- all clean Mon..Sun blocks
CUR_WEEK_END = dt.date(2026, 10, 18)            # latest Sunday on or before forecast_date
NEIGHBOURS = ["Angola","Burundi","Central African Republic","Republic of the Congo",
              "Rwanda","South Sudan","Tanzania","Uganda","Zambia"]

QCOLS = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
         "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QLEV  = [0.05,0.10,0.15,0.20,0.25,0.30,0.35,0.40,0.45,0.50,
         0.55,0.60,0.65,0.70,0.75,0.80,0.85,0.90,0.95]

# ================================================================= PARAMETERS
P = {
 # ---- level at the anchor (weekly-equivalent new reported confirmed counts) ----
 # blend of four in-repo reads, weights stated in the reasoning file
 "L0_cases": 485.5,          # 0.40*486(trailing-7)+0.15*494(DOW-adj roll-7)+0.20*491.1(21d fit)+0.25*474.5(14d mean)
 "L0_deaths": 224.0,         # 0.40*221 +0.15*221 +0.20*226.8 +0.25*227
 "level_logsd": 0.080,       # ambiguity about where the level truly is
 # ---- current regime (weighted geometric mean of 7 estimators; see reasoning §3.6) ----
 "ghat_cases": 1.0035,
 "ghat_deaths": 0.9834,
 # ---- three-bloc mechanism (Ituri / North Kivu / other), shares from ECDC+UKHSA ----
 "share_A": 0.555, "share_A_sd": 0.040,     # Ituri
 "share_C": 0.090, "share_C_sd": 0.013,     # other six provinces
 "gA0": 0.98, "gA0_logsd": 0.095, "gAinf": 0.95, "gAinf_sd": 0.055, "rhoA": 0.70,
 "gB0": 1.05, "gB0_logsd": 0.175, "gBinf": 0.97, "gBinf_sd": 0.080, "rhoB": 0.60,
 "gC0": 1.12, "gC0_logsd": 0.140, "gCinf": 1.00, "gCinf_sd": 0.085, "rhoC": 0.60,
 "ar_memory": 0.72, "ar_sd_A": 0.075, "ar_sd_B": 0.130, "ar_sd_C": 0.140,
 "shock_up_p":  {"A":0.06,"B":0.12,"C":0.10}, "shock_up_mean":0.28, "shock_up_sd":0.14,
 "shock_dn_p":  {"A":0.09,"B":0.09,"C":0.06}, "shock_dn_mean":-0.25,"shock_dn_sd":0.12,
 "g_floor": 0.72, "g_ceil": 1.20,
 # ---- backtest persistence component ----
 "backtest_drift_per_week": 1.0074,   # combined ALL/POST origin bias, see §3.7
 "w_bloc": 0.50,                      # weight on the bloc mechanism vs the backtest path
 # ---- structural model error: widening RW, cumulative log-sd LINEAR in weeks ----
 "model_err_step": 0.110,             # step sd at week k = 0.110*sqrt(k)
 # ---- deaths ----
 "cfr_A": 0.4410, "cfr_B": 0.5290, "cfr_C": 0.4670,   # INCIDENT provincial CFRs over 2026-10-11..10-17
                                                     # (ECDC 10-10 vs 10-17: 123/279, 81/153, 21/45)
 "death_lag_w": 0.15,                 # weight on the previous week's cases
 "psi_logsd": 0.050,                  # per-path composition/lethality factor
 "w_death_drift": 0.20,               # how much of the deaths' own weaker trend is kept
                                     # (small: the reported D/C ratio is flat over 11 weeks)
 # ---- reporting artifacts & observation noise ----
 "p_report_shock": 0.13, "backlog_lo":1.12,"backlog_hi":1.50,
 "gap_lo":0.68,"gap_hi":0.92,"borrow_back":0.45,
 "obs_logsd_cases": 0.098, "obs_logsd_deaths": 0.112,
 # ---- turning points ----
 "tp_steeper": 0.090,       # per week: materially faster decline than now
 "tp_flatter": 0.040,       # fixed tolerance ABOVE the current-regime projection
 "tp_reaccel": 0.075,       # net +7.5% at the endpoint = reacceleration
 # ---- spillover ----
 "uganda_event_days": 9, "uganda_early_cases": 1048, "early_downweight": 0.03,
 "kenya_transit_weight": 0.5, "lambda_prior_a": 0.5,
 "xi_logsd": 0.35,
 "w_corr": {"Uganda":1.000,"South Sudan":0.265,"Rwanda":0.140,
            "Central African Republic":0.115,"Republic of the Congo":0.060,
            "Burundi":0.056,"Tanzania":0.035,"Zambia":0.028,"Angola":0.022},
 "q_loc":  {"Uganda":0.32,"South Sudan":0.57,"Rwanda":0.28,
            "Central African Republic":0.55,"Republic of the Congo":0.47,
            "Burundi":0.45,"Tanzania":0.34,"Zambia":0.36,"Angola":0.38},
 "gen_mean": 15.4, "gen_sd": 9.3,     # serial interval, Lancet ID 2024 systematic review
 "conf_mean": 5.0, "conf_sd": 3.0,    # secondary case onset -> confirmed report abroad
 # ---- underreporting (3.4) ----
 "rr_cases_median": 0.620, "rr_logit_sd": 0.610,
 "delta_mean": 0.520, "delta_sd": 0.285,      # deaths better ascertained than cases
 # ---- late reporting (3.5) ----
 "case_mix": [(0.57, 7.4, 4.2), (0.35, 12.3, 5.5), (0.08, 45.0, 30.0)],
 "death_mix":[(0.30, 2.0, 1.3), (0.66,  5.6,  3.4), (0.04, 35.0, 25.0)],
 "delay_shared_logsd": 0.22, "delay_comp_logsd": 0.12, "dirichlet_conc": 50.0,
 # ---- predictive-width calibration targets (log-sd of `new`), see reasoning 4.3 ----
 "target_logsd_cases":  [0.215, 0.300, 0.390, 0.485],
 "target_logsd_deaths": [0.225, 0.310, 0.400, 0.495],
 # ---- sizes ----
 "N_paths": 200000, "N_pilot": 40000, "N_ur": 400000, "N_delay": 120000,
}
DOW_C = [0.9395,0.9483,1.0818,0.9821,1.0338,1.0958,0.9187]   # Mon..Sun (evidence script)
DOW_D = [0.9956,0.9414,0.9826,0.9410,1.0398,1.0374,1.0622]

rng = random.Random(SEED)

# ============================================================ helper functions
def quantiles(sorted_vals, levels):
    n = len(sorted_vals); out = []
    for q in levels:
        p = q * (n - 1); i = int(p); f = p - i
        out.append(sorted_vals[i] if i + 1 >= n else sorted_vals[i] + f*(sorted_vals[i+1]-sorted_vals[i]))
    return out

def pois(lam):
    if lam <= 0: return 0
    if lam > 30:
        return max(0, int(round(rng.gauss(lam, math.sqrt(lam)))))
    L, k, p = math.exp(-lam), 0, 1.0
    while True:
        k += 1; p *= rng.random()
        if p <= L: return k - 1

def gamma_pdf_cdf(mean, sd):
    """Return a CDF function for a gamma with the given mean/sd."""
    a = (mean/sd)**2; b = a/mean
    def cdf(x):
        if x <= 0: return 0.0
        return _lower_gamma_reg(a, b*x)
    return cdf

def _lower_gamma_reg(a, x):
    """Regularised lower incomplete gamma P(a,x)."""
    if x <= 0: return 0.0
    if x < a + 1:                      # series
        term = 1.0/a; s = term; n = 0
        while n < 500:
            n += 1; term *= x/(a+n); s += term
            if abs(term) < abs(s)*1e-12: break
        return s*math.exp(-x + a*math.log(x) - math.lgamma(a))
    # continued fraction for Q(a,x)
    tiny = 1e-300
    b0 = x + 1 - a; c = 1/tiny; d = 1/b0; h = d
    for i in range(1, 500):
        an = -i*(i-a); b0 += 2
        d = an*d + b0;  d = tiny if abs(d) < tiny else d
        c = b0 + an/c;  c = tiny if abs(c) < tiny else c
        d = 1/d; de = d*c; h *= de
        if abs(de-1) < 1e-12: break
    q = math.exp(-x + a*math.log(x) - math.lgamma(a))*h
    return 1.0 - q

def gamma_sample(a, scale=1.0):
    """Marsaglia-Tsang."""
    if a < 1:
        return gamma_sample(a+1, scale) * rng.random()**(1.0/a)
    d = a - 1.0/3.0; c = 1.0/math.sqrt(9*d)
    while True:
        x = rng.gauss(0,1); v = (1+c*x)**3
        if v <= 0: continue
        u = rng.random()
        if u < 1 - 0.0331*x**4 or math.log(u) < 0.5*x*x + d*(1-v+math.log(v)):
            return d*v*scale

def expit(x): return 1.0/(1.0+math.exp(-x))
def logit(p): return math.log(p/(1-p))

# ============================ deterministic reference paths (for documentation)
def bloc_g(g0, ginf, rho, k):
    return math.exp(math.log(ginf) + rho**k * (math.log(g0) - math.log(ginf)))

det = {"A":[P["L0_cases"]*P["share_A"]], "B":[P["L0_cases"]*(1-P["share_A"]-P["share_C"])],
       "C":[P["L0_cases"]*P["share_C"]]}
for k in (1,2,3,4):
    det["A"].append(det["A"][-1]*bloc_g(P["gA0"],P["gAinf"],P["rhoA"],k))
    det["B"].append(det["B"][-1]*bloc_g(P["gB0"],P["gBinf"],P["rhoB"],k))
    det["C"].append(det["C"][-1]*bloc_g(P["gC0"],P["gCinf"],P["rhoC"],k))
det_nat  = [det["A"][k]+det["B"][k]+det["C"][k] for k in range(5)]
pers_nat = [P["L0_cases"]*P["backtest_drift_per_week"]**k for k in range(5)]
blend_nat= [math.exp(P["w_bloc"]*math.log(det_nat[k]) + (1-P["w_bloc"])*math.log(pers_nat[k]))
            for k in range(5)]
# composition-implied death/case ratio along the deterministic path
det_dc = []
for k in range(5):
    tot = det_nat[k]
    det_dc.append((det["A"][k]*P["cfr_A"]+det["B"][k]*P["cfr_B"]+det["C"][k]*P["cfr_C"])/tot)

# ====================================================== MAIN ENSEMBLE (3.1-3.3)
# block-level day-of-week exposure sums: every block is a full Mon..Sun week -> 7.0
DOWSUM_C = [sum(DOW_C) for _ in range(4)]
DOWSUM_D = [sum(DOW_D) for _ in range(4)]

# constants for the spillover local-transmission convolution:
#   A[j][k] = sum over days u in block j of (dow(u)/7) * F_delay(day(k) - u)
genF  = gamma_pdf_cdf(P["gen_mean"], P["gen_sd"])
confF = gamma_pdf_cdf(P["conf_mean"], P["conf_sd"])
# convolution of the two gammas, evaluated on a daily grid 0..28
CONV = [0.0]*29
for d in range(29):
    s = 0.0
    for u in range(0, d+1):
        pg = genF(u+0.5) - genF(u-0.5)
        s += pg * confF(d-u)
    CONV[d] = s
A_conv = [[0.0]*4 for _ in range(4)]
for j in range(4):
    for i in range(1, 8):                   # day index within block j
        day = 7*j + i                       # days after the anchor
        w   = DOW_C[(ANCHOR + dt.timedelta(days=day)).weekday()]/7.0
        for k in range(4):
            dk = 7*(k+1)
            if dk >= day:
                A_conv[j][k] += w * CONV[min(dk-day, 28)]

lam_a = P["lambda_prior_a"] + P["early_downweight"]*P["uganda_event_days"] + P["kenya_transit_weight"]
lam_b = (ANCHOR_CASES - P["uganda_early_cases"]) + P["early_downweight"]*P["uganda_early_cases"]
lam_mean = lam_a/lam_b

# ------------------------------------------------------------------ ensemble fn
cv_c = 1.0/math.sqrt(P["L0_cases"]); cv_d = 1.0/math.sqrt(P["L0_deaths"])
ln_death_drift = P["w_death_drift"]*math.log(P["ghat_deaths"]/P["ghat_cases"])
nb_w = P["w_corr"]; nb_q = P["q_loc"]

def run_ensemble(N, seed, align=None, widen=None, widen_d=None, do_spillover=True):
    """One pass of the path ensemble.

    align[k]  : multiplicative factor on the week-k national level so that the published
                median equals the documented central mechanism path (blend_nat).  It is a
                pure median shift in log; it does not change the spread.
    widen[k]  : extra median-neutral lognormal log-sd at week k on the NATIONAL case level,
                so the published predictive log-sd equals the documented calibration target.
    widen_d[k]: the same, applied only to deaths, which inherit `widen` through the
                composition kernel but need a little more to reach their own target.
    Returns dict of per-path arrays.
    """
    r = random.Random(seed)
    newC = [[0]*N for _ in range(4)]; newD = [[0]*N for _ in range(4)]
    cumC = [[0]*N for _ in range(4)]; cumD = [[0]*N for _ in range(4)]
    rawC = [[0.0]*N for _ in range(4)]          # pre-observation weekly level (for calibration)
    rawD = [[0.0]*N for _ in range(4)]
    imp_cnt = {n: [0,0,0,0] for n in NEIGHBOURS}
    loc_cnt = {n: [0,0,0,0] for n in NEIGHBOURS}
    any_imp = [0,0,0,0]; any_loc = [0,0,0,0]
    g = r.gauss; u01 = r.random

    for p in range(N):
        # ---- level: a SHARED ambiguity factor, metric-specific Poisson CV ----
        lev = math.exp(g(0.0, P["level_logsd"]))
        L0c = P["L0_cases"] * lev * math.exp(g(0.0, cv_c))
        L0d = P["L0_deaths"]* lev * math.exp(g(0.0, cv_d))
        # ---- bloc shares ----
        sA = min(max(g(P["share_A"], P["share_A_sd"]), 0.25), 0.80)
        sC = min(max(g(P["share_C"], P["share_C_sd"]), 0.01), 0.25)
        sB = max(1.0 - sA - sC, 0.02)
        tt = sA + sB + sC; sA, sB, sC = sA/tt, sB/tt, sC/tt
        # ---- bloc growth parameters ----
        gA0 = P["gA0"]*math.exp(g(0,P["gA0_logsd"]))
        gB0 = P["gB0"]*math.exp(g(0,P["gB0_logsd"]))
        gC0 = P["gC0"]*math.exp(g(0,P["gC0_logsd"]))
        gAi = min(max(g(P["gAinf"],P["gAinf_sd"]),P["g_floor"]),P["g_ceil"])
        gBi = min(max(g(P["gBinf"],P["gBinf_sd"]),P["g_floor"]),P["g_ceil"])
        gCi = min(max(g(P["gCinf"],P["gCinf_sd"]),P["g_floor"]),P["g_ceil"])
        shocks = {}
        for b in ("A","B","C"):
            sv = 0.0; wk0 = r.randint(1,4); uu = u01()
            if uu < P["shock_up_p"][b]:   sv = g(P["shock_up_mean"],P["shock_up_sd"])
            elif uu < P["shock_up_p"][b]+P["shock_dn_p"][b]: sv = g(P["shock_dn_mean"],P["shock_dn_sd"])
            shocks[b] = (wk0, sv)
        etaA = etaB = etaC = 0.0
        lA, lB, lC = L0c*sA, L0c*sB, L0c*sC
        natk = [0.0]*4; shrB = [0.0]*4
        for k in (1,2,3,4):
            etaA = P["ar_memory"]*etaA + g(0,P["ar_sd_A"])
            etaB = P["ar_memory"]*etaB + g(0,P["ar_sd_B"])
            etaC = P["ar_memory"]*etaC + g(0,P["ar_sd_C"])
            sa = shocks["A"][1] if k >= shocks["A"][0] else 0.0
            sb = shocks["B"][1] if k >= shocks["B"][0] else 0.0
            sc = shocks["C"][1] if k >= shocks["C"][0] else 0.0
            ga = math.exp(math.log(gAi) + P["rhoA"]**k*(math.log(gA0)-math.log(gAi)) + etaA + sa)
            gb = math.exp(math.log(gBi) + P["rhoB"]**k*(math.log(gB0)-math.log(gBi)) + etaB + sb)
            gc = math.exp(math.log(gCi) + P["rhoC"]**k*(math.log(gC0)-math.log(gCi)) + etaC + sc)
            lA *= min(max(ga,P["g_floor"]),1.68)
            lB *= min(max(gb,P["g_floor"]),1.68)
            lC *= min(max(gc,P["g_floor"]),1.68)
            natk[k-1] = lA + lB + lC
            # this path's own composition death/case ratio at week k
            shrB[k-1] = (lA*P["cfr_A"] + lB*P["cfr_B"] + lC*P["cfr_C"])/natk[k-1]
        dc0 = (L0c*sA*P["cfr_A"] + L0c*sB*P["cfr_B"] + L0c*sC*P["cfr_C"])/L0c
        # ---- blend toward the backtest persistence path, then widening model error ----
        me = 0.0; W = [0.0]*4
        for k in (1,2,3,4):
            pers = L0c * P["backtest_drift_per_week"]**k
            lv = math.exp(P["w_bloc"]*math.log(natk[k-1]) + (1-P["w_bloc"])*math.log(pers))
            me += g(0.0, P["model_err_step"]*math.sqrt(k))
            lv *= math.exp(me)
            if widen is not None and widen[k-1] > 0:
                lv *= math.exp(g(-0.5*widen[k-1]**2, widen[k-1]))
            if align is not None:
                lv *= align[k-1]
            W[k-1] = lv
        # ---- reporting artifacts (backlog release / reporting gap, partly borrowed back) ----
        carry = 0.0
        for k in range(4):
            f = 1.0
            if u01() < P["p_report_shock"]:
                f = r.uniform(P["backlog_lo"],P["backlog_hi"]) if u01() < 0.5 \
                    else r.uniform(P["gap_lo"],P["gap_hi"])
            base = W[k]; shown = base*f + carry
            carry = -(base*f - base)*P["borrow_back"]
            W[k] = max(shown, 1.0)
        # ---- deaths: per-path composition kernel, calibrated to this path's own level ----
        psi = math.exp(g(0.0, P["psi_logsd"]))
        kD  = L0d / L0c
        prevW = L0c; WD = [0.0]*4
        for k in range(4):
            base_c = P["death_lag_w"]*prevW + (1-P["death_lag_w"])*W[k]
            WD[k] = kD * base_c * psi * (shrB[k]/dc0) * math.exp(ln_death_drift*(k+1))
            if widen_d is not None and widen_d[k] > 0:
                WD[k] *= math.exp(g(-0.5*widen_d[k]**2, widen_d[k]))
            prevW = W[k]
        # ---- observation noise + Poisson -> published integers ----
        cc = ANCHOR_CASES; dd = ANCHOR_DEATHS
        for k in range(4):
            rawC[k][p] = W[k]; rawD[k][p] = WD[k]
            nc = pois(W[k] *math.exp(g(0,P["obs_logsd_cases"])))
            nd = pois(WD[k]*math.exp(g(0,P["obs_logsd_deaths"])))
            newC[k][p] = nc; newD[k][p] = nd
            cc += nc; dd += nd
            cumC[k][p] = cc; cumD[k][p] = dd
        # ---- spillover, on this same reported-incidence path ----
        if do_spillover:
            lam = gamma_sample(lam_a, 1.0/lam_b)
            xi  = math.exp(g(-0.5*P["xi_logsd"]**2, P["xi_logsd"]))
            X = [0.0]*4; run = 0.0
            for k in range(4):
                run += newC[k][p]; X[k] = run
            Lloc_base = [sum(newC[j][p]*A_conv[j][k] for j in range(4)) for k in range(4)]
            hi = [False]*4; hl = [False]*4
            for nb in NEIGHBOURS:
                w = nb_w[nb]; q = nb_q[nb]; lw = lam*xi*w
                for k in range(4):
                    if u01() < -math.expm1(-lw*X[k]):
                        imp_cnt[nb][k] += 1; hi[k] = True
                    if u01() < -math.expm1(-lw*q*Lloc_base[k]):
                        loc_cnt[nb][k] += 1; hl[k] = True
            for k in range(4):
                if hi[k]: any_imp[k] += 1
                if hl[k]: any_loc[k] += 1
    return {"newC":newC,"newD":newD,"cumC":cumC,"cumD":cumD,"rawC":rawC,"rawD":rawD,
            "imp":imp_cnt,"loc":loc_cnt,"any_imp":any_imp,"any_loc":any_loc,"N":N}

def med(a):
    s = sorted(a); n = len(s)
    return s[n//2] if n % 2 else 0.5*(s[n//2-1]+s[n//2])

def logsd_from(arr):
    s = sorted(arr); q = quantiles(s, [0.05,0.95])
    return (math.log(q[1]) - math.log(max(q[0],1e-9)))/3.28971

# ---- PASS 1 (pilot): measure the uncorrected median path and predictive width ----
pilot = run_ensemble(P["N_pilot"], SEED+90, do_spillover=False)
pil_med_C  = [med(pilot["rawC"][k]) for k in range(4)]
pil_sd_C   = [logsd_from(pilot["newC"][k]) for k in range(4)]
pil_sd_D   = [logsd_from(pilot["newD"][k]) for k in range(4)]
# widening needed to reach the documented calibration targets (cases drive the level;
# deaths inherit it through the composition kernel, so one widen vector is applied)
widen = []
for k in range(4):
    tgt = P["target_logsd_cases"][k]
    widen.append(math.sqrt(max(tgt**2 - pil_sd_C[k]**2, 0.0)))
# second pilot WITH the case widening: measure the residual median shift and how much
# extra width deaths still need to reach their own target
pilot2 = run_ensemble(P["N_pilot"], SEED+91, widen=widen, do_spillover=False)
pil2_med_C = [med(pilot2["rawC"][k]) for k in range(4)]
pil2_sd_D  = [logsd_from(pilot2["newD"][k]) for k in range(4)]
widen_d = [math.sqrt(max(P["target_logsd_deaths"][k]**2 - pil2_sd_D[k]**2, 0.0)) for k in range(4)]
align = [blend_nat[k+1]/pil2_med_C[k] for k in range(4)]

print("pilot log-sd cases :", [round(x,4) for x in pil_sd_C])
print("pilot log-sd deaths:", [round(x,4) for x in pil_sd_D])
print("widen applied      :", [round(x,4) for x in widen])
print("pilot median raw C :", [round(x,1) for x in pil_med_C], "->", [round(x,1) for x in pil2_med_C])
print("pilot2 log-sd deaths:", [round(x,4) for x in pil2_sd_D])
print("widen_d applied    :", [round(x,4) for x in widen_d])
print("align factors      :", [round(x,4) for x in align])

# ---- PASS 2 (full): aligned and widened ----
E = run_ensemble(P["N_paths"], SEED, align=align, widen=widen, widen_d=widen_d,
                 do_spillover=True)
newC, newD, cumC, cumD = E["newC"], E["newD"], E["cumC"], E["cumD"]
imp_cnt, loc_cnt, any_imp, any_loc = E["imp"], E["loc"], E["any_imp"], E["any_loc"]
N = P["N_paths"]

# cumulative EVENT counts must be non-decreasing in k
for nb in NEIGHBOURS:
    for k in range(1,4):
        imp_cnt[nb][k] = max(imp_cnt[nb][k], imp_cnt[nb][k-1])
        loc_cnt[nb][k] = max(loc_cnt[nb][k], loc_cnt[nb][k-1])
for k in range(1,4):
    any_imp[k] = max(any_imp[k], any_imp[k-1]); any_loc[k] = max(any_loc[k], any_loc[k-1])
print("ensemble done")

# ======================================================= 3.1 NUMBERS quantiles
num_rows = []
diag = {"det_nat": [round(x,1) for x in det_nat],
        "pers_nat":[round(x,1) for x in pers_nat],
        "blend_nat":[round(x,1) for x in blend_nat],
        "det_dc":  [round(x,4) for x in det_dc],
        "lambda_U_mean": lam_mean, "lambda_a": lam_a, "lambda_b": lam_b,
        "A_conv": [[round(x,4) for x in r] for r in A_conv]}

series = {("cases","new"):newC, ("cases","cumulative"):cumC,
          ("deaths","new"):newD, ("deaths","cumulative"):cumD}
qstore = {}
for (metric,typ), arr in series.items():
    for k in range(4):
        s = sorted(arr[k]); qs = quantiles(s, QLEV)
        qstore[(metric,typ,k)] = [int(round(x)) for x in qs]

# enforce the structural identities exactly
for metric, anchor in (("cases",ANCHOR_CASES),("deaths",ANCHOR_DEATHS)):
    for k in range(4):
        q = qstore[(metric,"cumulative",k)]
        for i in range(1,len(q)):
            if q[i] < q[i-1]: q[i] = q[i-1]
        for i in range(len(q)):
            if q[i] < anchor: q[i] = anchor
        qstore[(metric,"cumulative",k)] = q
    # +1 cumulative must equal anchor + (+1) new at EVERY quantile
    qstore[(metric,"cumulative",0)] = [anchor + v for v in qstore[(metric,"new",0)]]
    # cumulative non-decreasing across horizons at every quantile
    for k in range(1,4):
        a = qstore[(metric,"cumulative",k-1)]; b = qstore[(metric,"cumulative",k)]
        qstore[(metric,"cumulative",k)] = [max(b[i],a[i]) for i in range(len(b))]
    for k in range(4):                      # new counts: ordering + non-negative ints
        q = qstore[(metric,"new",k)]
        for i in range(1,len(q)):
            if q[i] < q[i-1]: q[i] = q[i-1]
        qstore[(metric,"new",k)] = [max(0,v) for v in q]

for metric in ("cases","deaths"):
    for typ in ("new","cumulative"):
        for k in range(4):
            num_rows.append([str(FORECAST_DATE),str(ANCHOR),DAYS[k],"DRC",metric,typ,
                             f"+{k+1}",str(HORIZ[k])] + qstore[(metric,typ,k)])

# ================================================= 3.2 TURNING POINTS from paths
tp_rows = []; tp_diag = {}
for metric, L0, ghat, arr in (("cases",P["L0_cases"],P["ghat_cases"],newC),
                              ("deaths",P["L0_deaths"],P["ghat_deaths"],newD)):
    lg = math.log(ghat)
    for k in range(4):
        t = DAYS[k]/7.0
        lo_peak = (lg - P["tp_steeper"])*t                     # <= this -> peak_decline
        hi_cont = lg*t + P["tp_flatter"]                        # <= this -> continued_trend
        hi_plat = math.log(1.0+P["tp_reaccel"])                 # <= this -> plateau
        if hi_cont > hi_plat: hi_cont = hi_plat                 # degenerate guard
        c_cont = c_plat = c_peak = c_reac = 0
        for p in range(N):
            W = arr[k][p]*7.0/DOWSUM_C[k]        # all blocks are full weeks -> factor 1
            c = math.log(max(W,1e-9)/L0)
            if   c >  hi_plat: c_reac += 1
            elif c <= lo_peak: c_peak += 1
            elif c <= hi_cont: c_cont += 1
            else:              c_plat += 1
        raw = {"continued_trend":c_cont/N,"plateau":c_plat/N,
               "peak_decline":c_peak/N,"reacceleration":c_reac/N}
        # round to 2dp, largest bucket absorbs the residual so the four sum to 1
        r = {e: round(v,2) for e,v in raw.items()}
        big = max(raw, key=raw.get)
        r[big] = round(r[big] + (1.0 - sum(r.values())), 2)
        anysub = round(r["plateau"]+r["peak_decline"]+r["reacceleration"], 2)
        r["continued_trend"] = round(1.0 - anysub, 2)
        tp_diag[f"{metric}_+{k+1}"] = {"raw":{e:round(v,4) for e,v in raw.items()},
            "thresholds_log":{"peak<=":round(lo_peak,4),"cont<=":round(hi_cont,4),
                              "plat<=":round(hi_plat,4)},
            "thresholds_count":{"peak<=":round(L0*math.exp(lo_peak),1),
                                "cont<=":round(L0*math.exp(hi_cont),1),
                                "plat<=":round(L0*math.exp(hi_plat),1)}}
        for ev in ("continued_trend","any_substantial_change","plateau","peak_decline","reacceleration"):
            v = anysub if ev=="any_substantial_change" else r[ev]
            tp_rows.append([str(FORECAST_DATE),str(ANCHOR),DAYS[k],"DRC",metric,ev,
                            f"+{k+1}",str(HORIZ[k]), f"{v:.2f}"])

# ============================================================ 3.3 SPILLOVER CSV
sp_rows = []
pub = {}
for nb in NEIGHBOURS:
    for k in range(4):
        pub[(nb,"imported_case",k)] = imp_cnt[nb][k]/N
        pub[(nb,"local_transmission",k)] = loc_cnt[nb][k]/N
for nb in NEIGHBOURS:       # local <= imported at every horizon
    for k in range(4):
        pub[(nb,"local_transmission",k)] = min(pub[(nb,"local_transmission",k)],
                                               pub[(nb,"imported_case",k)])
anyp = {"imported_case":[any_imp[k]/N for k in range(4)],
        "local_transmission":[any_loc[k]/N for k in range(4)]}
for ev in ("imported_case","local_transmission"):
    for k in range(4):
        lo = max(pub[(nb,ev,k)] for nb in NEIGHBOURS)
        hi = min(1.0, sum(pub[(nb,ev,k)] for nb in NEIGHBOURS))
        anyp[ev][k] = min(max(anyp[ev][k], lo), hi)
    for k in range(1,4):
        anyp[ev][k] = max(anyp[ev][k], anyp[ev][k-1])
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case","local_transmission"):
        vals = anyp[ev] if nb=="ANY_NEIGHBOUR" else [pub[(nb,ev,k)] for k in range(4)]
        v3 = [round(v,3) for v in vals]
        for k in range(1,4):
            if v3[k] < v3[k-1]: v3[k] = v3[k-1]
        for k in range(4):
            sp_rows.append([str(FORECAST_DATE),str(ANCHOR),DAYS[k],"DRC",nb,ev,
                            f"+{k+1}",str(HORIZ[k]), f"{v3[k]:.3f}"])
# final ANY bound + local<=imported repair on the ROUNDED published values
def getrow(nb,ev,k):
    for r in sp_rows:
        if r[4]==nb and r[5]==ev and r[6]==f"+{k+1}": return r
for ev in ("imported_case","local_transmission"):
    for k in range(4):
        per = [float(getrow(nb,ev,k)[8]) for nb in NEIGHBOURS]
        lo, hi = max(per), min(1.0, sum(per))
        r = getrow("ANY_NEIGHBOUR",ev,k); v = float(r[8])
        r[8] = f"{min(max(v,lo),hi):.3f}"
    for k in range(1,4):
        a = float(getrow("ANY_NEIGHBOUR",ev,k-1)[8]); b = getrow("ANY_NEIGHBOUR",ev,k)
        if float(b[8]) < a: b[8] = f"{a:.3f}"
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    for k in range(4):
        i = getrow(nb,"imported_case",k); l = getrow(nb,"local_transmission",k)
        if float(l[8]) > float(i[8]): l[8] = i[8]

# ========================================================= 3.4 UNDERREPORTING
ur = random.Random(SEED+1)
rc_s, rd_s = [], []
mu = logit(P["rr_cases_median"])
for _ in range(P["N_ur"]):
    z = ur.gauss(0,1)
    rc = expit(mu + P["rr_logit_sd"]*z)
    rd = expit(mu + P["rr_logit_sd"]*z + ur.gauss(P["delta_mean"],P["delta_sd"]))
    rc_s.append(rc); rd_s.append(rd)
rc_s.sort(); rd_s.sort()
ur_rows = []
ur_diag = {}
for metric, s in (("cases",rc_s),("deaths",rd_s)):
    qs = quantiles(s, QLEV)
    ur_diag[metric] = {"reporting_rate_q":[round(x,4) for x in qs]}
    ur_rows.append([str(FORECAST_DATE),str(ANCHOR),"DRC",metric,"reporting_rate"] +
                   [f"{x:.3f}" for x in qs])
    ur_rows.append([str(FORECAST_DATE),str(ANCHOR),"DRC",metric,"underreporting_rate"] +
                   [f"{1-x:.3f}" for x in reversed(qs)])
    ur_rows.append([str(FORECAST_DATE),str(ANCHOR),"DRC",metric,"underreporting_factor"] +
                   [f"{1.0/x:.2f}" for x in reversed(qs)])

# ========================================================= 3.5 LATE REPORTING
# The gamma SHAPE a = (mean/sd)^2 is invariant to the scenario scale factor f (both mean
# and sd scale by f), so one regularised-lower-gamma table per component serves every
# scenario:  F(x) = P(a, a*x/(mean*f)).
GRID_HI, GRID_N = 80.0, 8000
GRID_DX = GRID_HI/GRID_N
def make_table(a):
    return [_lower_gamma_reg(a, i*GRID_DX) for i in range(GRID_N+1)]
def tab_lookup(tab, y):
    if y <= 0: return 0.0
    if y >= GRID_HI: return 1.0
    pos = y/GRID_DX; i = int(pos); f = pos - i
    return tab[i] + f*(tab[i+1]-tab[i])

lr = random.Random(SEED+2)
trend_daily = {"cases": P["ghat_cases"]**(1/7.0), "deaths": P["ghat_deaths"]**(1/7.0)}
lr_rows = []; lr_diag = {}
for metric, mix in (("cases",P["case_mix"]),("deaths",P["death_mix"])):
    shapes = [(m/sd)**2 for (_,m,sd) in mix]
    tabs   = [make_table(a) for a in shapes]
    ages = list(range(6,-1,-1))          # day -6 .. day 0 relative to current_week_ending
    wts  = [trend_daily[metric]**(-a) for a in ages]
    sw = sum(wts); wts = [w/sw for w in wts]
    mean_age = sum(a*w for a,w in zip(ages,wts))
    scen_u = []; scen_l = [[],[],[],[]]; scen_s = [[],[],[],[]]
    ident_err = 0.0
    for _ in range(P["N_delay"]):
        shared = math.exp(lr.gauss(0,P["delay_shared_logsd"]))
        gs = [gamma_sample(P["dirichlet_conc"]*w) for (w,_,_) in mix]
        gt = sum(gs); ws = [x/gt for x in gs]
        # per-component effective mean (shared factor x component factor)
        emeans = [m*shared*math.exp(lr.gauss(0,P["delay_comp_logsd"])) for (_,m,_) in mix]
        rates  = [shapes[j]/emeans[j] for j in range(len(mix))]
        def S(extra):
            tot = 0.0
            for a, wa in zip(ages, wts):
                age = a + extra
                if age <= 0: tot += wa; continue
                acc = 0.0
                for j in range(len(mix)):
                    acc += ws[j]*(1.0 - tab_lookup(tabs[j], rates[j]*age))
                tot += wa*acc
            return tot
        u0 = S(0); st = [S(7*(k+1)) for k in range(4)]
        lt = [u0-st[0], st[0]-st[1], st[1]-st[2], st[2]-st[3]]
        ident_err = max(ident_err, abs(u0 - (sum(lt)+st[3])))
        scen_u.append(u0)
        for k in range(4):
            scen_l[k].append(max(lt[k],0.0)); scen_s[k].append(st[k])
    qu = quantiles(sorted(scen_u), QLEV)
    lr_rows.append([str(FORECAST_DATE),str(ANCHOR),str(CUR_WEEK_END),"DRC",metric,
                    "unreported_this_week","0",str(CUR_WEEK_END)] + [f"{x:.3f}" for x in qu])
    lateq  = [quantiles(sorted(scen_l[k]), QLEV) for k in range(4)]
    stillq = [quantiles(sorted(scen_s[k]), QLEV) for k in range(4)]
    for i in range(19):                 # non-increasing in k and <= unreported_this_week
        prev = qu[i]
        for k in range(4):
            stillq[k][i] = min(stillq[k][i], prev); prev = stillq[k][i]
    for k in range(4):
        lr_rows.append([str(FORECAST_DATE),str(ANCHOR),str(CUR_WEEK_END),"DRC",metric,
                        "late_report_fraction",f"+{k+1}",str(HORIZ[k])] +
                       [f"{x:.3f}" for x in lateq[k]])
    for k in range(4):
        lr_rows.append([str(FORECAST_DATE),str(ANCHOR),str(CUR_WEEK_END),"DRC",metric,
                        "still_unreported_fraction",f"+{k+1}",str(HORIZ[k])] +
                       [f"{x:.3f}" for x in stillq[k]])
    lr_diag[metric] = {"mean_cohort_age": round(mean_age,3),
                       "max_identity_error_on_scenarios": ident_err,
                       "median_unreported": round(qu[9],4),
                       "median_late":  [round(lateq[k][9],4)  for k in range(4)],
                       "median_still": [round(stillq[k][9],4) for k in range(4)],
                       "mix_mean_delay": round(sum(w*m for (w,m,_) in mix),2),
                       "delay_p50_day": None, "delay_p90_day": None}
    # benchmark: days to reach 50% / 90% reported, at the central (unperturbed) mixture
    ctabs = [(w, shapes[j]/m) for j,(w,m,_) in enumerate(mix)]
    def F_central(x):
        return sum(w*tab_lookup(tabs[j], rate*x) for j,(w,rate) in enumerate(ctabs))
    for tgt, key in ((0.5,"delay_p50_day"),(0.9,"delay_p90_day")):
        lo, hi = 0.0, 200.0
        for _ in range(60):
            mid = 0.5*(lo+hi)
            if F_central(mid) < tgt: lo = mid
            else: hi = mid
        lr_diag[metric][key] = round(0.5*(lo+hi), 2)

# ================================================================== WRITE CSVs
def write(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path,"w",newline="") as f:
        w = csv.writer(f); w.writerow(header)
        for r in rows: w.writerow(r)
    print("wrote", path, len(rows), "rows")

base = ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
        "horizon","horizon_date"] + QCOLS
write(REPO/"forecasts/all/numbers/2026-10-20_full.csv", base, num_rows)
write(REPO/"forecasts/all/turning_points/2026-10-20_full.csv",
      ["forecast_date","anchor_date","days_from_anchor","country","metric","event",
       "horizon","horizon_date","probability"], tp_rows)
write(REPO/"forecasts/all/spread/2026-10-20_full.csv",
      ["forecast_date","anchor_date","days_from_anchor","source_countries","neighbour_country",
       "event","horizon","horizon_date","probability"], sp_rows)
write(REPO/"forecasts/all/underreporting/2026-10-20_full.csv",
      ["forecast_date","anchor_date","country","metric","quantity"]+QCOLS, ur_rows)
write(REPO/"forecasts/all/future_underreporting/2026-10-20_full.csv",
      ["forecast_date","anchor_date","current_week_ending","country","metric","quantity",
       "horizon","horizon_week_ending"]+QCOLS, lr_rows)

diag["turning_points"] = tp_diag
diag["underreporting"] = ur_diag
diag["late_reporting"] = lr_diag
diag["numbers_median"] = {f"{m}_{t}_+{k+1}": qstore[(m,t,k)][9]
                          for m in ("cases","deaths") for t in ("new","cumulative") for k in range(4)}
diag["numbers_logsd"] = {f"{m}_new_+{k+1}":
    round((math.log(qstore[(m,'new',k)][18])-math.log(max(qstore[(m,'new',k)][0],1)))/3.28971,4)
    for m in ("cases","deaths") for k in range(4)}
diag["calibration"] = {"widen": [round(x,4) for x in widen],
                       "widen_d": [round(x,4) for x in widen_d],
                       "align": [round(x,4) for x in align],
                       "pilot_logsd_cases": [round(x,4) for x in pil_sd_C],
                       "pilot2_logsd_deaths": [round(x,4) for x in pil2_sd_D],
                       "pilot_median_rawC": [round(x,1) for x in pil_med_C],
                       "pilot2_median_rawC": [round(x,1) for x in pil2_med_C]}
diag["params"] = {k:v for k,v in P.items() if not isinstance(v,(list,dict)) or k in
                  ("w_corr","q_loc","case_mix","death_mix","shock_up_p","shock_dn_p")}
(REPO/"reasoning/code/_forecast_2026-10-20.json").write_text(json.dumps(diag, indent=2, default=str))
print("\nDETERMINISTIC bloc path :", [round(x,1) for x in det_nat])
print("PERSISTENCE path        :", [round(x,1) for x in pers_nat])
print("BLENDED central path    :", [round(x,1) for x in blend_nat])
print("SIM median new cases    :", [qstore[("cases","new",k)][9] for k in range(4)])
print("SIM median new deaths   :", [qstore[("deaths","new",k)][9] for k in range(4)])
print("log-sd new cases        :", [diag["numbers_logsd"][f"cases_new_+{k+1}"] for k in range(4)])
print("log-sd new deaths       :", [diag["numbers_logsd"][f"deaths_new_+{k+1}"] for k in range(4)])
print("lambda_U mean           :", f"{lam_mean:.6g}", "a",lam_a,"b",lam_b)
