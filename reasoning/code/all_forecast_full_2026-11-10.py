#!/usr/bin/env python3
"""
2026 Bundibugyo virus disease outbreak - DR Congo
COMBINED forecast set for forecast_date 2026-11-10 (information cutoff 2026-11-10T00:00Z).

Produces, on ONE shared frame, all five deliverables:
  forecasts/all/numbers/2026-11-10_full.csv               (16 rows)
  forecasts/all/turning_points/2026-11-10_full.csv        (40 rows)
  forecasts/all/spread/2026-11-10_full.csv                (80 rows)
  forecasts/all/underreporting/2026-11-10_full.csv        ( 6 rows)
  forecasts/all/future_underreporting/2026-11-10_full.csv (18 rows)

Every current-outbreak count is read from data/processed/DRC_numerical_data_daily.csv
(Uganda's 2026 cases from data/processed/uganda/).  Every judgment call is a NAMED,
documented parameter below.  Pure stdlib (no numpy).

Run: python3 -I reasoning/code/all_forecast_full_2026-11-10.py
"""
import csv, math, random, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261110
random.seed(SEED)

# =====================================================================================
# 0. SHARED FRAME  (identical in every CSV that carries the field)
# =====================================================================================
FORECAST_DATE = dt.date(2026, 11, 10)          # pipeline runtime contract (a Tuesday)
CUTOFF        = dt.date(2026, 11, 10)          # information cutoff 2026-11-10T00:00Z
COUNTRY       = "DRC"

# =====================================================================================
# 1. DATA  (in-repo only for current-outbreak counts)
# =====================================================================================
rows = []
with open(ROOT / "data/processed/DRC_numerical_data_daily.csv") as f:
    for r in csv.DictReader(f):
        d = dt.date.fromisoformat(r["date"])
        if d > CUTOFF:
            continue
        def g(k):
            v = r.get(k, "")
            return int(v) if v not in ("", None) else None
        rows.append(dict(date=d,
                         cases=g("national_cumulative_confirmed_cases"),
                         deaths=g("national_cumulative_confirmed_deaths"),
                         rec=g("national_cumulative_recovered_cases"),
                         iso=g("national_suspected_cases_in_isolation")))
rows.sort(key=lambda r: r["date"])
obs = [r for r in rows if r["cases"] is not None or r["deaths"] is not None]
ANCHOR_DATE   = obs[-1]["date"]                        # 2026-11-07 (Saturday)
ANCHOR_CASES  = obs[-1]["cases"]                       # 10920
ANCHOR_DEATHS = obs[-1]["deaths"]                      # 5323
ANCHOR_REC    = obs[-1]["rec"]                         # 2940
ANCHOR_ISO    = obs[-1]["iso"]                         # 1010

def daily(metric):
    """Daily increments; an observed cumulative pair spanning a gap is a BLOCK total,
    allocated evenly across the gap days (no trend fill).  At this cutoff 2026-10-07/08
    are blank for both metrics and the 2026-11-02 row is absent entirely, so the
    2026-11-01 -> 2026-11-03 pair is a two-day block.  WEEKLY totals are exact and
    unaffected by this allocation, which is why every level estimator is a whole week."""
    pts = [(r["date"], r[metric]) for r in rows if r[metric] is not None]
    out = {}
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        n = (d1 - d0).days
        for j in range(1, n + 1):
            out[d0 + dt.timedelta(days=j)] = (v1 - v0) / n
    return out
DC, DD = daily("cases"), daily("deaths")
FIRST_DAY = min(DC)

# ---- day-of-week profile: EWMA, half-life 28 days -----------------------------------
# JUDGMENT CALL (carried from 2026-11-03).  A flat long window understates the recently
# high Sunday multiplier; a 28-day window alone is too noisy.  Matters because the +1
# block is 8 days long and contains TWO Sundays (2026-11-08 and 2026-11-15).
DOW_HALFLIFE, DOW_WIN = 28.0, 112
def dow_mult(dmap):
    tot = [0.0]*7; wt = [0.0]*7
    for d, v in dmap.items():
        a = (ANCHOR_DATE - d).days
        if 0 <= a < DOW_WIN:
            w = 0.5 ** (a / DOW_HALFLIFE)
            tot[d.weekday()] += w*v; wt[d.weekday()] += w
    m = [tot[i]/wt[i] for i in range(7)]; gm = sum(m)/7
    return [x/gm for x in m]
MC, MD = dow_mult(DC), dow_mult(DD)

def blk(dmap, lo, hi):
    s = 0.0; d = lo
    while d <= hi:
        s += dmap.get(d, 0.0); d += dt.timedelta(days=1)
    return s
def expo(mult, lo, hi):
    s = 0.0; d = lo
    while d <= hi:
        s += mult[d.weekday()]; d += dt.timedelta(days=1)
    return s
def wk_equiv(dmap, mult, lo, hi):
    return blk(dmap, lo, hi) * 7.0 / expo(mult, lo, hi)

# ---- horizons -----------------------------------------------------------------------
def sundays_after(d, n):
    out = []; x = d + dt.timedelta(days=1)
    while len(out) < n:
        if x.weekday() == 6: out.append(x)
        x += dt.timedelta(days=1)
    return out
HOR = sundays_after(FORECAST_DATE, 4)                     # 11-15, 11-22, 11-29, 12-06
DFA = [(h - ANCHOR_DATE).days for h in HOR]               # 8, 15, 22, 29
CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday()+1) % 7)  # 2026-11-08
BLOCK_LO = [ANCHOR_DATE + dt.timedelta(days=1)] + [h + dt.timedelta(days=1) for h in HOR[:-1]]
EXPC = [expo(MC, lo, h) for lo, h in zip(BLOCK_LO, HOR)]  # DOW exposure, cases
EXPD = [expo(MD, lo, h) for lo, h in zip(BLOCK_LO, HOR)]  # DOW exposure, deaths

# =====================================================================================
# 2. LEVEL READ AT THE ANCHOR  (named estimators + named weights)
# =====================================================================================
# The anchor is a SATURDAY, so the trailing 7 / 14 / 28 days are exactly 1 / 2 / 4
# complete Sun-Sat weeks: m7, m14, m28 need NO day-of-week correction at all.
COHORT_LO = dt.date(2026, 11, 2)               # Monday of the current (partial) week
MONSUN_LO, MONSUN_HI = dt.date(2026,10,26), dt.date(2026,11,1)   # last COMPLETE Mon-Sun week

def estimators(dmap, mult, end):
    return dict(
        m7    = blk(dmap, end-dt.timedelta(days=6),  end),
        prev7 = blk(dmap, end-dt.timedelta(days=13), end-dt.timedelta(days=7)),
        m14   = blk(dmap, end-dt.timedelta(days=13), end)/2.0,
        m28   = blk(dmap, end-dt.timedelta(days=27), end)/4.0,
    )
EST = {}
for name, dmap, mult in (("cases", DC, MC), ("deaths", DD, MD)):
    EST[name] = estimators(dmap, mult, ANCHOR_DATE)
    EST[name]["cohort"] = wk_equiv(dmap, mult, COHORT_LO, ANCHOR_DATE)   # cross-check only
    EST[name]["monsun"] = blk(dmap, MONSUN_LO, MONSUN_HI)                # cross-check only

# ---- JUDGMENT CALL: estimator weights ------------------------------------------------
# Changed this round 0.40/0.20/0.15/0.25 -> 0.46/0.16/0.14/0.24.  The backtest over every
# Saturday origin (see POST-PEAK block below and reasoning/code/all_forecast_evidence_
# 2026-11-10.py) shows m7-heavier blends have smaller |bias| at every horizon for BOTH
# metrics, in both the full-history and post-peak samples, with RMS differences inside
# Monte-Carlo noise.  The move is deliberately small: it shifts L0_cases by -0.5%.
LEVEL_W = dict(m7=0.46, prev7=0.16, m14=0.14, m28=0.24)
L0 = {m: sum(LEVEL_W[k]*EST[m][k] for k in LEVEL_W) for m in ("cases", "deaths")}
L0_CASES        = L0["cases"]
L0_DEATHS_BLEND = L0["deaths"]
DC_NOW = L0_DEATHS_BLEND / L0_CASES            # current reported death-to-case ratio
L0_DEATHS = L0_CASES * DC_NOW                  # == L0_DEATHS_BLEND, by construction

# =====================================================================================
# 3. CURRENT GROWTH  g-hat  (seven estimators per metric, each from its OWN series)
# =====================================================================================
def week_levels(dmap, n, end=None):
    end = end or ANCHOR_DATE
    return [blk(dmap, end-dt.timedelta(days=7*i+6), end-dt.timedelta(days=7*i))
            for i in range(n-1, -1, -1)]
PEAK_WE = dt.date(2026, 8, 15)                  # Sat-ending peak week (cases 651, deaths 365)
def ghat(dmap, end=None):
    end = end or ANCHOR_DATE
    w = week_levels(dmap, 9, end)
    if min(w) <= 0: return None, None, w
    e = {}
    e["r7_7"]  = w[-1]/w[-2]
    e["w2"]    = ((w[-1]+w[-2])/(w[-3]+w[-4]))**0.5
    e["w3"]    = ((w[-1]+w[-2]+w[-3])/(w[-4]+w[-5]+w[-6]))**(1/3)
    e["w4"]    = ((w[-1]+w[-2]+w[-3]+w[-4])/(w[-5]+w[-6]+w[-7]+w[-8]))**0.25
    peak = blk(dmap, PEAK_WE-dt.timedelta(days=6), PEAK_WE)
    nwk  = (end - PEAK_WE).days/7
    e["postpeak"] = (w[-1]/peak)**(1/nwk)
    for tag, k in (("reg4", 4), ("reg6", 6)):
        ys = [math.log(v) for v in w[-k:]]; xs = list(range(k))
        mx = sum(xs)/k; my = sum(ys)/k
        sxx = sum((x-mx)**2 for x in xs); sxy = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
        e[tag] = math.exp(sxy/sxx)
    return sum(e.values())/len(e), e, w
GH_C, EST_C, WK_C = ghat(DC)
GH_D, EST_D, WK_D = ghat(DD)
# robustness of the regime read on the other alignment (complete Mon-Sun weeks to 11-01)
GH_C_MS, _, _ = ghat(DC, MONSUN_HI)
GH_D_MS, _, _ = ghat(DD, MONSUN_HI)

# =====================================================================================
# 3b. POST-PEAK PHASE DRIFT  (derived, not typed)
# =====================================================================================
# alpha = 0 is RETAINED: the measured ghat is never extrapolated.  The phase-split
# regression in all_forecast_evidence_2026-11-10.py / bt3 shows the slope of realised
# forward weekly growth on ln(ghat) is NEGATIVE (-0.47 at k=1, R2 0.04) -- a weak read is
# historically followed by a rebound, not by more decline.  What IS used is the measured
# bias of the ADOPTED level blend over POST-PEAK Saturday origins: how much that blend has
# over-read the realised week k ahead since the 2026-08-15 peak.  It is shrunk by half
# because the sample is selected with hindsight on "post-peak" and because the last six
# weeks have been flat (477,434,477,509,503,453), not declining.
POSTPEAK_SHRINK = 0.50
def postpeak_bias(dmap):
    out = []
    for k in (1,2,3,4):
        errs = []
        o = PEAK_WE
        while o <= ANCHOR_DATE:
            if o.weekday() == 5 and o - dt.timedelta(days=27) >= FIRST_DAY:
                hi = o + dt.timedelta(days=7*k)
                if hi <= ANCHOR_DATE:
                    e = estimators(dmap, None, o)
                    L = sum(LEVEL_W[t]*e[t] for t in LEVEL_W)
                    real = blk(dmap, hi-dt.timedelta(days=6), hi)
                    if L > 0 and real > 0: errs.append(math.log(real/L))
            o += dt.timedelta(days=1)
        out.append(sum(errs)/len(errs) if errs else 0.0)
    return out
PP_BIAS_C = postpeak_bias(DC)
PP_BIAS_D = postpeak_bias(DD)
PP_DRIFT  = [POSTPEAK_SHRINK*b for b in PP_BIAS_C]    # cases drive the shared national path

# =====================================================================================
# 4. NUMBERS  -- predictive simulation
# =====================================================================================
N_PILOT, N_PILOT2, N_FULL = 30000, 50000, 120000
# Level ambiguity RAISED 0.072 -> 0.080: consecutive weekly totals of 503 and 453 leave a
# genuinely wider question about where the current level is than at the last anchor.
LEVEL_LOGSD   = 0.080
# ---- bloc structure --------------------------------------------------------------------
# The provincial composition is CARRIED FORWARD from the in-repo 2026-11-03 reasoning file
# (INSP SitRep n.170 of 2026-10-31 differenced against the 2026-10-24 provincial table:
# Ituri +233, Nord-Kivu +228, Haut-Uele +24, Tshopo +15, Nord-Ubangi +3 = 503).  No
# provincial update exists in the repo at this cutoff, so the composition is ONE WEEK
# STALE and its measured ratios are shrunk much harder toward 1 than last round.
S_ITURI_M, S_ITURI_SD = 0.463, 0.045           # Ituri 233/503
S_OTHER_M, S_OTHER_SD = 0.084, 0.018           # Haut-Uele 24 + Tshopo 15 + N-Ubangi 3 = 42/503
MEAS_G = dict(I=0.912, N=1.170, O=1.386)       # measured weekly bloc ratios, 10-25..10-31
SHRINK_MAIN  = 0.25   # was ~0.50 last round: the composition is stale AND the mechanism's
SHRINK_OTHER = 0.15   # own one-week-ahead national prediction missed by -0.107 in log
G_ITURI = 1.0 + SHRINK_MAIN *(MEAS_G["I"]-1.0)
G_NKIVU = 1.0 + SHRINK_MAIN *(MEAS_G["N"]-1.0)
G_OTHER = 1.0 + SHRINK_OTHER*(MEAS_G["O"]-1.0)
G_ITURI_SD, G_NKIVU_SD, G_OTHER_SD = 0.080, 0.095, 0.150
AR_MEMORY   = 0.72                              # week-to-week persistence of a bloc's growth
W_BLOC      = 0.35                              # 0.50 -> 0.35: stale composition, missed week
SHOCK_UP    = dict(I=0.08, N=0.11, O=0.10)      # per-bloc prob. of a persistent regime shock
SHOCK_DN    = dict(I=0.10, N=0.09, O=0.07)      # more symmetric than last round: the
SHOCK_UP_M, SHOCK_UP_S = 0.28, 0.14             # national week turned down and there is no
SHOCK_DN_M, SHOCK_DN_S = 0.25, 0.12             # provincial update to say which bloc did
STRUCT_STEP = 0.100                             # week-k structural RW step sd = STRUCT_STEP*sqrt(k)
P_REPORT_SHOCK = 0.15                           # 0.13 -> 0.15: the 2026-11-02 publication gap
BACKLOG_LO, BACKLOG_HI = 1.12, 1.50             # and the confirmation-yield dip are both
GAP_LO, GAP_HI         = 0.68, 0.92             # live reporting-artifact mechanisms
BORROW = 0.45                                   # share of a block's artifact borrowed back next block
OBS_LOGSD_C, OBS_LOGSD_D = 0.098, 0.112
WIDEN_RHO = 0.60                                # share of the widen VARIANCE that is persistent
# ---- deaths: cases x a mean-reverting reported death-to-case ratio ---------------------
# Three independent reads of the long run agree to within 0.002: AR(1) on 13 Sat-ending
# ln(D/C) gives 0.4998, the 12-week mean 0.50101, the 12-week ratio-of-sums 0.50176.
DC_TARGET_M, DC_TARGET_SD = 0.502, 0.028
DC_PHI_M,   DC_PHI_SD     = 0.35, 0.25          # barely binding: DC_NOW is already ~= target
DC_FLOOR,   DC_CEIL       = 0.25, 0.85
DC_NOISE_SD               = 0.055
# ---- bulk administrative revision of the cumulative DEATH count ------------------------
# The -269 revision of SitRep n.170 has not recurred and the previously blank 2026-10-30
# deaths cell is now filled monotonically (5,026 -> 5,058 -> 5,103), so the probability is
# cut 0.07 -> 0.05 and the magnitude band narrowed.  It is kept two-sided and additive.
P_DEATH_REVISION   = 0.05
DEATH_REV_LO, DEATH_REV_HI = 50.0, 260.0
# ---- interval-width calibration targets (predictive log-sd of weekly-equivalent `new`) --
# Realised +1 cases log errors over the last FIVE rounds: +0.085, +0.142, +0.013, +0.044,
# -0.106 -> RMS 0.090, RMS(z) 0.44.  RMS(z) < 1 still argues for narrow bands, but the
# newest miss is on the OTHER side and a regime turn is in progress, so the bands are
# WIDENED by a uniform +0.010 rather than narrowed again.
TGT_LOGSD_C = [0.190, 0.270, 0.350, 0.430]
TGT_LOGSD_D = [0.240, 0.325, 0.410, 0.495]

def norm():  return random.gauss(0.0, 1.0)
def pois(lam):
    if lam <= 0: return 0
    if lam < 60:
        L = math.exp(-lam); k = 0; p = 1.0
        while True:
            p *= random.random(); k += 1
            if p <= L: return k-1
    return max(0, int(round(lam + math.sqrt(lam)*norm())))

def simulate(n, widen_c=(0,0,0,0), widen_d=(0,0,0,0), align_c=(1,1,1,1), align_d=(1,1,1,1)):
    """Three-pass design: pass 1 sets `widen` (spread), pass 2 sets `align` (centre) with
    the widening in place, pass 3 is published.  Each path = (wk_cases[4], wk_deaths[4],
    new_c[4], new_d[4]); wk_* are DOW-corrected weekly-equivalent levels."""
    out = []
    for _ in range(n):
        lf = math.exp(LEVEL_LOGSD*norm())
        base_c = L0_CASES*lf
        sI = max(0.05, min(0.90, S_ITURI_M + S_ITURI_SD*norm()))
        sO = max(0.00, min(0.35, S_OTHER_M + S_OTHER_SD*norm()))
        sN = max(0.02, 1.0 - sI - sO)
        tot = sI + sO + sN; sI, sO, sN = sI/tot, sO/tot, sN/tot
        gI0 = G_ITURI*math.exp(G_ITURI_SD*norm())
        gN0 = G_NKIVU*math.exp(G_NKIVU_SD*norm())
        gO0 = G_OTHER*math.exp(G_OTHER_SD*norm())
        sh = {}
        for tag in ("I","N","O"):
            u = random.random()
            if u < SHOCK_UP[tag]:
                sh[tag] = (random.randint(1,4),  abs(random.gauss(SHOCK_UP_M, SHOCK_UP_S)))
            elif u < SHOCK_UP[tag]+SHOCK_DN[tag]:
                sh[tag] = (random.randint(1,4), -abs(random.gauss(SHOCK_DN_M, SHOCK_DN_S)))
            else:
                sh[tag] = (99, 0.0)
        dtar = max(0.30, min(0.70, DC_TARGET_M + DC_TARGET_SD*norm()))
        dphi = max(0.0, min(1.0, DC_PHI_M + DC_PHI_SD*norm()))
        zc_w = norm(); zd_w = norm()
        lI = lN = lO = 0.0
        eI = eN = eO = 0.0
        struct = 0.0
        carry = 0.0
        wkc, wkd, nc, nd = [], [], [], []
        for k in (1,2,3,4):
            eI = AR_MEMORY*eI + math.sqrt(1-AR_MEMORY**2)*G_ITURI_SD*norm()
            eN = AR_MEMORY*eN + math.sqrt(1-AR_MEMORY**2)*G_NKIVU_SD*norm()
            eO = AR_MEMORY*eO + math.sqrt(1-AR_MEMORY**2)*G_OTHER_SD*norm()
            lI += math.log(gI0) + eI + (sh["I"][1] if k >= sh["I"][0] else 0.0)*0.25
            lN += math.log(gN0) + eN + (sh["N"][1] if k >= sh["N"][0] else 0.0)*0.25
            lO += math.log(gO0) + eO + (sh["O"][1] if k >= sh["O"][0] else 0.0)*0.25
            R = sI*math.exp(lI) + sN*math.exp(lN) + sO*math.exp(lO)
            struct += STRUCT_STEP*math.sqrt(k)*norm()
            mult_k = (R**W_BLOC) * math.exp(PP_DRIFT[k-1]) * math.exp(struct)
            wz_c = math.sqrt(WIDEN_RHO)*zc_w + math.sqrt(1-WIDEN_RHO)*norm()
            lvl_c = base_c * mult_k * align_c[k-1] * math.exp(widen_c[k-1]*wz_c)
            art = 1.0
            if random.random() < P_REPORT_SHOCK:
                art = (random.uniform(BACKLOG_LO, BACKLOG_HI) if random.random() < 0.5
                       else random.uniform(GAP_LO, GAP_HI))
            eff = art*(1.0+carry) if art != 1.0 else (1.0+carry)
            carry = -BORROW*(eff-1.0)
            lvl_c_rep = lvl_c*eff
            rho = dtar + (DC_NOW - dtar)*(dphi**k)
            rho = max(DC_FLOOR, min(DC_CEIL, rho*math.exp(DC_NOISE_SD*norm())))
            wz_d = math.sqrt(WIDEN_RHO)*zd_w + math.sqrt(1-WIDEN_RHO)*norm()
            lvl_d_rep = lvl_c_rep*rho*align_d[k-1]*math.exp(widen_d[k-1]*wz_d)
            lam_c = lvl_c_rep*EXPC[k-1]/7.0*math.exp(OBS_LOGSD_C*norm() - 0.5*OBS_LOGSD_C**2)
            lam_d = lvl_d_rep*EXPD[k-1]/7.0*math.exp(OBS_LOGSD_D*norm() - 0.5*OBS_LOGSD_D**2)
            c = pois(lam_c); d = pois(lam_d)
            if random.random() < P_DEATH_REVISION:
                mag = random.uniform(DEATH_REV_LO, DEATH_REV_HI)
                d = d + mag if random.random() < 0.5 else d - mag
            d = max(0, int(round(d)))
            nc.append(c); nd.append(d)
            wkc.append(c*7.0/EXPC[k-1]); wkd.append(d*7.0/EXPD[k-1])
        out.append((wkc, wkd, nc, nd))
    return out

def qtl(sv, p):
    n = len(sv)
    if n == 1: return sv[0]
    x = p*(n-1); i = int(math.floor(x)); fr = x - i
    return sv[i] if i+1 >= n else sv[i]*(1-fr) + sv[i+1]*fr

# ---- central mechanism path (documented arithmetic, used by `align`) -----------------
R_CENTRAL = [S_ITURI_M*G_ITURI**k + (1-S_ITURI_M-S_OTHER_M)*G_NKIVU**k + S_OTHER_M*G_OTHER**k
             for k in (1,2,3,4)]
CENTRAL_WK_C = [L0_CASES*(R**W_BLOC)*math.exp(PP_DRIFT[k]) for k, R in enumerate(R_CENTRAL)]
RHO_CENTRAL  = [DC_TARGET_M + (DC_NOW-DC_TARGET_M)*(DC_PHI_M**k) for k in (1,2,3,4)]
CENTRAL_WK_D = [c*r for c, r in zip(CENTRAL_WK_C, RHO_CENTRAL)]

pilot = simulate(N_PILOT)
widen_c, widen_d = [], []
for k in range(4):
    wc = sorted(p[0][k] for p in pilot); wd = sorted(p[1][k] for p in pilot)
    sd_c = (math.log(qtl(wc,0.95)) - math.log(qtl(wc,0.05)))/3.28970725
    sd_d = (math.log(max(qtl(wd,0.95),1e-9)) - math.log(max(qtl(wd,0.05),1e-9)))/3.28970725
    widen_c.append(math.sqrt(max(0.0, TGT_LOGSD_C[k]**2 - sd_c**2)))
    widen_d.append(math.sqrt(max(0.0, TGT_LOGSD_D[k]**2 - sd_d**2 - widen_c[k]**2)))
pilot2 = simulate(N_PILOT2, tuple(widen_c), tuple(widen_d))
align_c, align_d = [], []
for k in range(4):
    wc = sorted(p[0][k] for p in pilot2); wd = sorted(p[1][k] for p in pilot2)
    align_c.append(CENTRAL_WK_C[k]/qtl(wc,0.5))
    align_d.append(CENTRAL_WK_D[k]/(qtl(wd,0.5)*align_c[k]))
paths = simulate(N_FULL, tuple(widen_c), tuple(widen_d), tuple(align_c), tuple(align_d))

QL = [0.05,0.10,0.15,0.20,0.25,0.30,0.35,0.40,0.45,0.50,
      0.55,0.60,0.65,0.70,0.75,0.80,0.85,0.90,0.95]
HDR_Q = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
         "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]

new_c = [sorted(p[2][k] for p in paths) for k in range(4)]
new_d = [sorted(p[3][k] for p in paths) for k in range(4)]
cum_c, cum_d = [], []
for k in range(4):
    cum_c.append(sorted(ANCHOR_CASES  + sum(p[2][:k+1]) for p in paths))
    cum_d.append(sorted(ANCHOR_DEATHS + sum(p[3][:k+1]) for p in paths))

def mono_int(vals, floor=None):
    out = []; prev = -10**18 if floor is None else floor
    for v in vals:
        iv = int(round(v)); iv = max(iv, prev); out.append(iv); prev = iv
    return out

num_rows = []
for metric, nn, cc in (("cases", new_c, cum_c), ("deaths", new_d, cum_d)):
    anchor = ANCHOR_CASES if metric == "cases" else ANCHOR_DEATHS
    for typ, series in (("new", nn), ("cumulative", cc)):
        for k in range(4):
            q = mono_int([qtl(series[k], p) for p in QL], floor=(0 if typ == "new" else anchor))
            num_rows.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], COUNTRY, metric, typ,
                             f"+{k+1}", HOR[k]] + q)
for metric, anchor in (("cases", ANCHOR_CASES), ("deaths", ANCHOR_DEATHS)):
    nr = next(r for r in num_rows if r[4]==metric and r[5]=="new"        and r[6]=="+1")
    cr = next(r for r in num_rows if r[4]==metric and r[5]=="cumulative" and r[6]=="+1")
    for i in range(8, 27): cr[i] = anchor + nr[i]
for metric in ("cases","deaths"):
    rs = [next(r for r in num_rows if r[4]==metric and r[5]=="cumulative" and r[6]==f"+{k+1}")
          for k in range(4)]
    for i in range(8, 27):
        for k in range(1,4): rs[k][i] = max(rs[k][i], rs[k-1][i])

# =====================================================================================
# 5. TURNING POINTS  -- classified path by path on the SAME ensemble
# =====================================================================================
PLATEAU_P   = math.log(1.075)   # 0.072321 : half-width of "net near-zero change"
STEEPER_MRG = 0.090             # per-week margin for "materially different rate"
TREND_TOL   = 0.040             # fixed tolerance on the other side of the current regime
BRANCH_CUT  = (PLATEAU_P - TREND_TOL)/4.0     # branch A non-degenerate iff ln ghat <= this
def regime(c, m_k, mrg_k, branch):
    if branch == "A":
        if c > PLATEAU_P:          return "reacceleration"
        if c <= m_k - mrg_k:       return "peak_decline"
        if c <= min(m_k + TREND_TOL, PLATEAU_P): return "continued_trend"
        return "plateau"
    else:
        if c < -PLATEAU_P:         return "peak_decline"
        if c >= m_k + mrg_k:       return "reacceleration"
        if c >= max(m_k - TREND_TOL, -PLATEAU_P): return "continued_trend"
        return "plateau"

EVENTS = ["continued_trend","any_substantial_change","plateau","peak_decline","reacceleration"]
tp_counts, THRESH, BRANCH = {}, {}, {}
for metric, gh, l0, idx in (("cases", GH_C, L0_CASES, 0), ("deaths", GH_D, L0_DEATHS, 1)):
    br = "A" if math.log(gh) <= BRANCH_CUT else "B"
    BRANCH[metric] = br
    for k in range(4):
        m_k = (k+1)*math.log(gh); mrg_k = STEEPER_MRG*(k+1)
        cnt = {e: 0 for e in ("continued_trend","plateau","peak_decline","reacceleration")}
        for p in paths:
            W = p[idx][k]
            cnt[regime(math.log(max(W, 1e-9)/l0), m_k, mrg_k, br)] += 1
        tp_counts[(metric,k)] = {e: c/len(paths) for e, c in cnt.items()}
        if br == "A":
            THRESH[(metric,k)] = dict(peak=l0*math.exp(m_k-mrg_k),
                                      cont=l0*math.exp(min(m_k+TREND_TOL, PLATEAU_P)),
                                      reac=l0*math.exp(PLATEAU_P))
        else:
            THRESH[(metric,k)] = dict(peak=l0*math.exp(-PLATEAU_P),
                                      cont=l0*math.exp(max(m_k-TREND_TOL, -PLATEAU_P)),
                                      reac=l0*math.exp(m_k+mrg_k))

tp_rows = []
for metric in ("cases","deaths"):
    for k in range(4):
        p = dict(tp_counts[(metric,k)])
        r = {e: round(p[e], 2) for e in p}
        resid = round(1.0 - sum(r.values()), 2)
        if abs(resid) >= 0.005:
            big = max(r, key=lambda e: r[e]); r[big] = round(r[big] + resid, 2)
        anyc = round(r["plateau"] + r["peak_decline"] + r["reacceleration"], 2)
        r["continued_trend"] = round(1.0 - anyc, 2)
        vals = dict(continued_trend=r["continued_trend"], any_substantial_change=anyc,
                    plateau=r["plateau"], peak_decline=r["peak_decline"],
                    reacceleration=r["reacceleration"])
        for e in EVENTS:
            tp_rows.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], COUNTRY, metric, e,
                            f"+{k+1}", HOR[k], f"{vals[e]:.2f}"])

# =====================================================================================
# 6. SPILLOVER  -- same ensemble drives the exposure
# =====================================================================================
NEIGHBOURS = ["Angola","Burundi","Central African Republic","Republic of the Congo",
              "Rwanda","South Sudan","Tanzania","Uganda","Zambia"]
# Corridor weight relative to Uganda (adjacent ACTIVE incidence x movement x detectability).
# UNCHANGED from 2026-11-03: the provincial composition that sets them (Ituri 46.3%,
# North Kivu 45.3%, Haut-Uele 4.8%, Tshopo 3.0%, Nord-Ubangi 0.6%) has no in-repo update
# at this cutoff, so there is no basis on which to move any weight.
W_I = {"Uganda":1.000,"South Sudan":0.250,"Rwanda":0.170,"Central African Republic":0.130,
       "Republic of the Congo":0.060,"Burundi":0.060,"Tanzania":0.035,"Zambia":0.028,
       "Angola":0.022}
POSTURE = {c: 1.00 for c in NEIGHBOURS}
POSTURE["Uganda"] = 0.85; POSTURE["South Sudan"] = 1.05; POSTURE["Rwanda"] = 1.05
Q_I = {"Uganda":0.22,"South Sudan":0.55,"Rwanda":0.26,"Central African Republic":0.55,
       "Republic of the Congo":0.47,"Burundi":0.45,"Tanzania":0.34,"Zambia":0.36,
       "Angola":0.38}
# lambda_U is re-estimated mechanically from the repo: Uganda's 9 report-days with a new
# confirmed case over the first 1,048 DRC confirmed cases, then ZERO over every DRC case
# since (now 10,920 - 1,048 = 9,872).
UG_EVENT_DAYS, UG_EARLY_CASES = 0, 0
_ugcum = {}
with open(ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv") as f:
    for r in csv.DictReader(f):
        if int(r["new_confirmed_cases"]) > 0:
            UG_EVENT_DAYS += 1; UG_LAST_EVENT = r["date"]
UG_EARLY_CASES = max(r["cases"] for r in rows
                     if r["cases"] is not None and str(r["date"]) <= UG_LAST_EVENT)
EARLY_DISCOUNT  = 0.03     # pre-screening regime down-weighted, not discarded
KENYA_TRANSIT_W = 0.5      # Kenya index case crossed the Uganda land border, unconfirmed there
NIGERIA_TRANSIT_W = 0.5    # Nigeria case of 2026-10-20 flew from Uganda; exposure disputed
PRIOR_A         = 0.5
XI_LOGSD        = 0.35     # shared export-intensity factor
lam_a = PRIOR_A + EARLY_DISCOUNT*UG_EVENT_DAYS + KENYA_TRANSIT_W + NIGERIA_TRANSIT_W
lam_b = (ANCHOR_CASES - UG_EARLY_CASES) + EARLY_DISCOUNT*UG_EARLY_CASES
LAMBDA_U_MEAN = lam_a/lam_b

GEN_MEAN, GEN_SD   = 15.4, 9.3     # generation interval, Ebola disease
CONF_MEAN, CONF_SD = 5.0, 3.0      # secondary case -> confirmed report
def gamma_draw(mean, sd):
    k = (mean/sd)**2; th = sd**2/mean
    return random.gammavariate(k, th)
_DEL = sorted(gamma_draw(GEN_MEAN,GEN_SD)+gamma_draw(CONF_MEAN,CONF_SD) for _ in range(200000))
def del_cdf(x):
    if x <= 0: return 0.0
    lo, hi = 0, len(_DEL)
    while lo < hi:
        mid = (lo+hi)//2
        if _DEL[mid] < x: lo = mid+1
        else: hi = mid
    return lo/len(_DEL)
A = [[0.0]*4 for _ in range(4)]
for j in range(4):
    days = []; d = BLOCK_LO[j]
    while d <= HOR[j]:
        days.append(d); d += dt.timedelta(days=1)
    wts = [MC[x.weekday()] for x in days]; sw = sum(wts)
    for k in range(4):
        if k < j: continue
        A[j][k] = sum(w*del_cdf((HOR[k]-x).days) for x, w in zip(days, wts))/sw

random.seed(SEED + 1)
n_imp = {c: [0]*4 for c in NEIGHBOURS}; n_loc = {c: [0]*4 for c in NEIGHBOURS}
n_any_imp = [0]*4; n_any_loc = [0]*4
NSP = 60000
for s in range(NSP):
    p = paths[s % len(paths)]
    newc = p[2]
    lam_u = random.gammavariate(lam_a, 1.0/lam_b)
    xi = math.exp(XI_LOGSD*norm() - 0.5*XI_LOGSD**2)
    anyi = [False]*4; anyl = [False]*4
    for c in NEIGHBOURS:
        base = lam_u*xi*W_I[c]*POSTURE[c]
        u1 = random.random(); u2 = random.random()
        for k in range(4):
            cumk = sum(newc[:k+1])
            Limp = base*cumk
            Lloc = base*Q_I[c]*sum(newc[j]*A[j][k] for j in range(k+1))
            ii = u1 < 1.0 - math.exp(-Limp)
            ll = (u2 < 1.0 - math.exp(-Lloc)) and ii
            if ii: n_imp[c][k] += 1; anyi[k] = True
            if ll: n_loc[c][k] += 1; anyl[k] = True
    for k in range(4):
        if anyi[k]: n_any_imp[k] += 1
        if anyl[k]: n_any_loc[k] += 1

P_IMP = {c: [n_imp[c][k]/NSP for k in range(4)] for c in NEIGHBOURS}
P_LOC = {c: [n_loc[c][k]/NSP for k in range(4)] for c in NEIGHBOURS}
P_IMP["ANY_NEIGHBOUR"] = [n_any_imp[k]/NSP for k in range(4)]
P_LOC["ANY_NEIGHBOUR"] = [n_any_loc[k]/NSP for k in range(4)]
def mono3(v):
    out = []; prev = 0.0
    for x in v:
        y = max(round(x, 3), prev); out.append(y); prev = y
    return out
for c in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    pi = mono3(P_IMP[c]); pl = mono3(P_LOC[c])
    pl = mono3([min(a, b) for a, b in zip(pl, pi)])
    P_IMP[c], P_LOC[c] = pi, pl
ANY_BOUNDS = {}
for ev, P in (("imported_case", P_IMP), ("local_transmission", P_LOC)):
    ANY_BOUNDS[ev] = []
    for k in range(4):
        mx = max(P[c][k] for c in NEIGHBOURS)
        sm = min(1.0, sum(P[c][k] for c in NEIGHBOURS))
        ANY_BOUNDS[ev].append((mx, sm, P["ANY_NEIGHBOUR"][k]))
        P["ANY_NEIGHBOUR"][k] = round(min(max(P["ANY_NEIGHBOUR"][k], mx), sm), 3)
    P["ANY_NEIGHBOUR"] = mono3(P["ANY_NEIGHBOUR"])
sp_rows = []
for c in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    for ev, P in (("imported_case", P_IMP), ("local_transmission", P_LOC)):
        for k in range(4):
            sp_rows.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], COUNTRY, c, ev,
                            f"+{k+1}", HOR[k], f"{P[c][k]:.3f}"])

# =====================================================================================
# 7. UNDERREPORTING  (present-state nowcast keyed to the anchor)
# =====================================================================================
# Cases 0.615 -> 0.620: the one NEW in-repo ascertainment signal is that the suspect-
# isolation census stayed flat (weekly mean 1,011.7 -> 1,014.8) while confirmations fell
# 503 -> 453, i.e. detection EFFORT per true case rose.  Deaths 0.740 -> 0.745: the
# reported D/C has fully reverted to its long run (0.4999 against an AR(1) long run of
# 0.4998) and the death register has now been stable for two weeks, so the late-October
# ambiguity about a transiently widened death net is resolved rather than carried.
R_CASES_MED  = 0.620      # median case reporting rate (ever reported / true)
R_LOGIT_SD   = 0.610
R_DEATHS_MED = 0.745
def expit(x): return 1.0/(1.0+math.exp(-x))
def logit(p): return math.log(p/(1-p))
DELTA_M, DELTA_SD = logit(R_DEATHS_MED)-logit(R_CASES_MED), 0.285
random.seed(SEED + 2)
NUR = 400000
rc, rd = [], []
base_logit = logit(R_CASES_MED)
for _ in range(NUR):
    z = norm()
    a = base_logit + R_LOGIT_SD*z
    rc.append(expit(a)); rd.append(expit(a + random.gauss(DELTA_M, DELTA_SD)))
rc.sort(); rd.sort()
ur_rows = []
for metric, arr in (("cases", rc), ("deaths", rd)):
    rq = [qtl(arr, p) for p in QL]
    ur_rows.append([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "reporting_rate"]
                   + [f"{v:.3f}" for v in rq])
    ur_rows.append([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "underreporting_rate"]
                   + [f"{1.0-v:.3f}" for v in reversed(rq)])
    ur_rows.append([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "underreporting_factor"]
                   + [f"{1.0/v:.2f}" for v in reversed(rq)])

# =====================================================================================
# 8. LATE REPORTING  (cohort = the 7 days ending current_week_ending = 2026-11-02..11-08)
# =====================================================================================
# Cases: the fast live-case-finding component is cut 0.58 -> 0.57 and slowed 7.5 -> 7.7 d,
# and the retrospective tail raised 0.10 -> 0.11, on two in-repo timeliness signals: the
# confirmation yield fell 0.0710 -> 0.0638 against a FLAT isolation census, and the sitrep
# series has no 2026-11-02 row at all (the first missing calendar day in 90 days).
CASE_MIX = [(0.57,  7.7,  4.3),   # live case-finding: onset -> alert -> sample -> sitrep
            (0.32, 12.4,  5.5),   # detection at or after death (0.487 die x 0.637 community)
            (0.11, 45.0, 30.0)]   # retrospective case-finding / reconciliation
# Deaths: retrospective component cut 0.05 -> 0.045 (the -269 register revision has not
# recurred and the previously blank 2026-10-30 cell is now filled monotonically); the
# community component slowed 5.6 -> 5.7 d for the same publication-gap reason.
DEATH_MIX = [(0.320,  2.0, 1.3),  # death in care of an already-confirmed case (DON622: 36.3%)
             (0.635,  5.7, 3.4),  # community death needing post-mortem confirmation (63.7%)
             (0.045, 35.0, 25.0)] # retrospective reconciliation
SHARED_LOGSD, COMP_LOGSD, DIR_CONC = 0.22, 0.12, 50.0
N_SCEN = 120000

def gammainc_P(a, x):
    if x <= 0: return 0.0
    if x < a + 1.0:
        ap = a; s = 1.0/a; dl = s
        for _ in range(500):
            ap += 1.0; dl *= x/ap; s += dl
            if abs(dl) < abs(s)*1e-12: break
        return s*math.exp(-x + a*math.log(x) - math.lgamma(a))
    b = x + 1.0 - a; c = 1e300; d = 1.0/b; h = d
    for i in range(1, 500):
        an = -i*(i-a); b += 2.0
        d = an*d + b
        if abs(d) < 1e-300: d = 1e-300
        c = b + an/c
        if abs(c) < 1e-300: c = 1e-300
        d = 1.0/d; de = d*c; h *= de
        if abs(de-1.0) < 1e-12: break
    return 1.0 - math.exp(-x + a*math.log(x) - math.lgamma(a))*h
def gcdf(x, mean, sd):
    k = (mean/sd)**2; th = sd**2/mean
    return gammainc_P(k, x/th)

random.seed(SEED + 3)
def cohort_weights(trend_per_day):
    w = [math.exp(trend_per_day*(-a)) for a in range(6, -1, -1)]
    s = sum(w); return [x/s for x in w], sum(a*x/s for a, x in zip(range(6,-1,-1), w))
WC_, AGE_C = cohort_weights(math.log(GH_C)/7.0)
WD_, AGE_D = cohort_weights(math.log(GH_D)/7.0)

def late_scenarios(mix, dayw):
    unrep, late, still = [], [[] for _ in range(4)], [[] for _ in range(4)]
    base_w = [m[0] for m in mix]
    for _ in range(N_SCEN):
        sf = math.exp(SHARED_LOGSD*norm())
        comps = [(m[1]*sf*math.exp(COMP_LOGSD*norm()), m[2]*sf) for m in mix]
        gs = [random.gammavariate(DIR_CONC*w, 1.0) for w in base_w]; sg = sum(gs)
        ws = [g/sg for g in gs]
        def surv(extra):
            t = 0.0
            for a_i, wt in enumerate(dayw):
                age = (6 - a_i) + extra
                S = sum(w*(1.0 - gcdf(age, mu, sd)) for w, (mu, sd) in zip(ws, comps))
                t += wt*S
            return t
        u0 = surv(0.0); sk = [surv(7.0*(k+1)) for k in range(4)]
        unrep.append(u0); prev = u0
        for k in range(4):
            late[k].append(prev - sk[k]); still[k].append(sk[k]); prev = sk[k]
    return unrep, late, still

lr_rows = []; MAXERR = 0.0; LR_MED = {}
for metric, mix, dayw in (("cases", CASE_MIX, WC_), ("deaths", DEATH_MIX, WD_)):
    unrep, late, still = late_scenarios(mix, dayw)
    for i in range(0, len(unrep), 997):
        MAXERR = max(MAXERR, abs(unrep[i] - (sum(late[k][i] for k in range(4)) + still[3][i])))
        for k in range(4):
            MAXERR = max(MAXERR, abs(still[k][i] - (unrep[i] - sum(late[j][i] for j in range(k+1)))))
    su = sorted(unrep)
    lr_rows.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, COUNTRY, metric,
                    "unreported_this_week", "0", CURRENT_WEEK_ENDING]
                   + [f"{min(1.0,max(0.0,qtl(su,p))):.3f}" for p in QL])
    LR_MED[(metric,"unrep")] = qtl(su, 0.5)
    for k in range(4):
        sl = sorted(late[k])
        lr_rows.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, COUNTRY, metric,
                        "late_report_fraction", f"+{k+1}",
                        CURRENT_WEEK_ENDING + dt.timedelta(days=7*(k+1))]
                       + [f"{min(1.0,max(0.0,qtl(sl,p))):.3f}" for p in QL])
        LR_MED[(metric,"late",k)] = qtl(sl, 0.5)
    prevq = [qtl(su, p) for p in QL]
    for k in range(4):
        ss = sorted(still[k])
        q = [min(prevq[i], qtl(ss, p)) for i, p in enumerate(QL)]
        lr_rows.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, COUNTRY, metric,
                        "still_unreported_fraction", f"+{k+1}",
                        CURRENT_WEEK_ENDING + dt.timedelta(days=7*(k+1))]
                       + [f"{min(1.0,max(0.0,v)):.3f}" for v in q])
        LR_MED[(metric,"still",k)] = q[9]
        prevq = q

# =====================================================================================
# 9. WRITE
# =====================================================================================
TAG = "2026-11-10"
def write(path, header, rws):
    p = ROOT/path; p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header)
        for r in rws: w.writerow([str(x) for x in r])
    print(f"wrote {path}  ({len(rws)} rows)")

write(f"forecasts/all/numbers/{TAG}_full.csv",
      ["forecast_date","anchor_date","days_from_anchor","country","metric","type","horizon",
       "horizon_date"]+HDR_Q, num_rows)
write(f"forecasts/all/turning_points/{TAG}_full.csv",
      ["forecast_date","anchor_date","days_from_anchor","country","metric","event","horizon",
       "horizon_date","probability"], tp_rows)
write(f"forecasts/all/spread/{TAG}_full.csv",
      ["forecast_date","anchor_date","days_from_anchor","source_countries","neighbour_country",
       "event","horizon","horizon_date","probability"], sp_rows)
write(f"forecasts/all/underreporting/{TAG}_full.csv",
      ["forecast_date","anchor_date","country","metric","quantity"]+HDR_Q, ur_rows)
write(f"forecasts/all/future_underreporting/{TAG}_full.csv",
      ["forecast_date","anchor_date","current_week_ending","country","metric","quantity",
       "horizon","horizon_week_ending"]+HDR_Q, lr_rows)

# =====================================================================================
# 10. TRACE
# =====================================================================================
print("\n================ TRACE ================")
print(f"anchor {ANCHOR_DATE} ({ANCHOR_DATE.strftime('%A')}) cases={ANCHOR_CASES} deaths={ANCHOR_DEATHS} "
      f"rec={ANCHOR_REC} iso={ANCHOR_ISO}")
print(f"horizons {[str(h) for h in HOR]}  days_from_anchor {DFA}  current_week_ending {CURRENT_WEEK_ENDING}")
nm="Mon Tue Wed Thu Fri Sat Sun".split()
print("DOW cases  "+" ".join(f"{nm[i]}{MC[i]:.4f}" for i in range(7)))
print("DOW deaths "+" ".join(f"{nm[i]}{MD[i]:.4f}" for i in range(7)))
print(f"DOW exposure cases {['%.4f'%x for x in EXPC]}  deaths {['%.4f'%x for x in EXPD]}")
for m in ("cases","deaths"):
    print(f"{m} estimators: " + "  ".join(f"{k}={EST[m][k]:.1f}" for k in ("m7","prev7","m14","m28","cohort","monsun"))
          + f"   -> blend = {L0[m]:.2f}")
print(f"L0_CASES={L0_CASES:.2f}  L0_DEATHS(regime reference)={L0_DEATHS:.2f}  DC_NOW={DC_NOW:.5f}")
print(f"ghat cases {GH_C:.5f} (ln {math.log(GH_C):+.5f}) branch {BRANCH['cases']}  " + " ".join(f"{k}={v:.4f}" for k,v in EST_C.items()))
print(f"ghat deaths {GH_D:.5f} (ln {math.log(GH_D):+.5f}) branch {BRANCH['deaths']}  " + " ".join(f"{k}={v:.4f}" for k,v in EST_D.items()))
print(f"ghat on Mon-Sun alignment: cases {GH_C_MS:.5f} deaths {GH_D_MS:.5f} (branch cut ln ghat <= {BRANCH_CUT:.6f}, ghat <= {math.exp(BRANCH_CUT):.5f})")
print(f"weekly levels cases  {[round(x,1) for x in WK_C]}")
print(f"weekly levels deaths {[round(x,1) for x in WK_D]}")
print(f"post-peak blend bias cases  {['%+.4f'%b for b in PP_BIAS_C]}  deaths {['%+.4f'%b for b in PP_BIAS_D]}")
print(f"PP_DRIFT (x{POSTPEAK_SHRINK}) {['%+.5f'%x for x in PP_DRIFT]}")
print(f"bloc attractors  Ituri {G_ITURI:.4f}  N-Kivu {G_NKIVU:.4f}  other {G_OTHER:.4f}  (W_BLOC={W_BLOC})")
print(f"R_central {[round(x,6) for x in R_CENTRAL]}")
print(f"central weekly-equiv cases  {[round(x,2) for x in CENTRAL_WK_C]}")
print(f"rho central {[round(x,5) for x in RHO_CENTRAL]}")
print(f"central weekly-equiv deaths {[round(x,2) for x in CENTRAL_WK_D]}")
print(f"central NEW cases  {[round(CENTRAL_WK_C[k]*EXPC[k]/7,1) for k in range(4)]}")
print(f"central NEW deaths {[round(CENTRAL_WK_D[k]*EXPD[k]/7,1) for k in range(4)]}")
print(f"widen_c {['%.4f'%x for x in widen_c]}  widen_d {['%.4f'%x for x in widen_d]}")
print(f"align_c {['%.4f'%x for x in align_c]}  align_d {['%.4f'%x for x in align_d]}")
for k in range(4):
    wc = sorted(p[0][k] for p in paths); wd = sorted(p[1][k] for p in paths)
    print(f"  +{k+1} realised log-sd  cases {(math.log(qtl(wc,.95))-math.log(qtl(wc,.05)))/3.28971:.4f}"
          f"  deaths {(math.log(qtl(wd,.95))-math.log(qtl(wd,.05)))/3.28971:.4f}")
print("turning-point thresholds (weekly-equivalent, then as NEW counts):")
for metric in ("cases","deaths"):
    gh = GH_C if metric=="cases" else GH_D; l0 = L0_CASES if metric=="cases" else L0_DEATHS
    EX = EXPC if metric=="cases" else EXPD
    print(f"  {metric}: ghat={gh:.5f} branch={BRANCH[metric]} L0={l0:.2f}")
    for k in range(4):
        t = THRESH[(metric,k)]; f_ = EX[k]/7.0
        print(f"    +{k+1}: peak {t['peak']:.1f} ({t['peak']*f_:.1f})  cont {t['cont']:.1f} ({t['cont']*f_:.1f})"
              f"  reac {t['reac']:.1f} ({t['reac']*f_:.1f})   probs "
              + " ".join(f"{e}={v:.3f}" for e,v in tp_counts[(metric,k)].items()))
print(f"lambda_U: event_days={UG_EVENT_DAYS} last_event={UG_LAST_EVENT} early_cases={UG_EARLY_CASES} "
      f"a={lam_a:.3f} b={lam_b:.1f} mean={LAMBDA_U_MEAN:.6e} per reported DRC case")
MEDCUM = [int(round(qtl(sorted(sum(p[2][:k+1]) for p in paths),0.5))) for k in range(4)]
print(f"exposure (median cumulative new DRC cases): {MEDCUM}")
print(f"A matrix: {[[round(A[j][k],4) for k in range(4)] for j in range(4)]}")
print(f"spillover imported +4: " + " ".join(f"{c}={P_IMP[c][3]:.3f}" for c in NEIGHBOURS+['ANY_NEIGHBOUR']))
print(f"spillover local    +4: " + " ".join(f"{c}={P_LOC[c][3]:.3f}" for c in NEIGHBOURS+['ANY_NEIGHBOUR']))
for ev in ("imported_case","local_transmission"):
    print(f"  ANY bounds {ev}: " + " ".join(f"+{k+1}[max {a:.3f} raw {c:.3f} sum {b:.3f}]"
          for k,(a,b,c) in enumerate(ANY_BOUNDS[ev])))
print(f"late-reporting identity max abs error on sampled scenarios: {MAXERR:.2e}")
print(f"mean cohort age cases {AGE_C:.2f} d, deaths {AGE_D:.2f} d")
print(f"case delay mixture mean {sum(w*m for w,m,_ in CASE_MIX):.2f} d; "
      f"death delay mixture mean {sum(w*m for w,m,_ in DEATH_MIX):.2f} d")
for tag, mix in (("cases", CASE_MIX), ("deaths", DEATH_MIX)):
    for q in (0.5, 0.9):
        lo, hi = 0.0, 200.0
        for _ in range(60):
            mid = (lo+hi)/2
            v = sum(w*gcdf(mid, mu, sd) for w, mu, sd in mix)
            if v < q: lo = mid
            else: hi = mid
        print(f"  {tag} delay mixture reaches {int(q*100)}% at day {(lo+hi)/2:.1f}")
print(f"underreporting medians: cases r={qtl(rc,0.5):.4f} deaths r={qtl(rd,0.5):.4f} "
      f"ratio={qtl(rc,0.5)/qtl(rd,0.5):.4f} implied true CFR on cumulative "
      f"{ANCHOR_DEATHS/ANCHOR_CASES*qtl(rc,0.5)/qtl(rd,0.5):.4f}")
print(f"implied true weekly flows: cases {L0_CASES/qtl(rc,0.5):.0f}/wk deaths {L0_DEATHS/qtl(rd,0.5):.0f}/wk "
      f"flow CFR {(L0_DEATHS/qtl(rd,0.5))/(L0_CASES/qtl(rc,0.5)):.4f}")
print(f"late-reporting medians: " + " ".join(f"{k}={v:.3f}" for k,v in LR_MED.items()))
for metric in ("cases","deaths"):
    r_ = qtl(rc,0.5) if metric=="cases" else qtl(rd,0.5)
    print(f"  cohort true {metric} reported by +k:  " +
          " ".join(f"+{k+1}={r_*(1-LR_MED[(metric,'still',k)]):.3f}" for k in range(4)))
