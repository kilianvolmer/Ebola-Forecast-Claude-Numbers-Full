#!/usr/bin/env python3
"""
2026 Bundibugyo virus disease outbreak - DR Congo
COMBINED forecast set for forecast_date 2026-11-17 (information cutoff 2026-11-17T00:00Z).

Produces, on ONE shared frame, all five deliverables:
  forecasts/all/numbers/2026-11-17_full.csv               (16 rows)
  forecasts/all/turning_points/2026-11-17_full.csv        (40 rows)
  forecasts/all/spread/2026-11-17_full.csv                (80 rows)
  forecasts/all/underreporting/2026-11-17_full.csv        ( 6 rows)
  forecasts/all/future_underreporting/2026-11-17_full.csv (18 rows)

EVERY current-outbreak NATIONAL count is read from data/processed/DRC_numerical_data_daily.csv
(Uganda's 2026 cases from data/processed/uganda/).  The ONE web-sourced current-outbreak
input is the PROVINCIAL split of the 2026-11-02..11-07 national increment (ECDC, cited in
section 5 below); its provincial increments sum EXACTLY to the in-repo national increment of
388, and it drives only the bloc mechanism, whose weight W_BLOC is 0.20.

Every judgment call is a NAMED, documented parameter below.  Pure stdlib (no numpy).

Run: python3 -I reasoning/code/all_forecast_full_2026-11-17.py
"""
import csv, math, random, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261117
random.seed(SEED)

# =====================================================================================
# 0. SHARED FRAME  (identical in every CSV that carries the field)
# =====================================================================================
FORECAST_DATE = dt.date(2026, 11, 17)          # pipeline runtime contract (a Tuesday)
CUTOFF        = dt.date(2026, 11, 17)          # information cutoff 2026-11-17T00:00Z
COUNTRY       = "DRC"

# =====================================================================================
# 1. DATA  (in-repo only for every national current-outbreak count)
# =====================================================================================
rows = []
with open(ROOT / "data/processed/DRC_numerical_data_daily.csv") as f:
    for r in csv.DictReader(f):
        d = dt.date.fromisoformat(r["date"])
        if d > CUTOFF: continue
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
ANCHOR_DATE   = obs[-1]["date"]                        # 2026-11-14 (Saturday)
ANCHOR_CASES  = obs[-1]["cases"]                       # 11376
ANCHOR_DEATHS = obs[-1]["deaths"]                      # 5568
ANCHOR_REC    = obs[-1]["rec"]                         # 3083
ANCHOR_ISO    = obs[-1]["iso"]                         # 1681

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
# JUDGMENT CALL (carried unchanged since 2026-11-03; it has never been the source of a
# scoring miss).  Matters because the +1 block is 8 days long and contains TWO Sundays
# (2026-11-15 and 2026-11-22).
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
HOR = sundays_after(FORECAST_DATE, 4)                     # 11-22, 11-29, 12-06, 12-13
DFA = [(h - ANCHOR_DATE).days for h in HOR]               # 8, 15, 22, 29
CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday()+1) % 7)  # 2026-11-15
BLOCK_LO = [ANCHOR_DATE + dt.timedelta(days=1)] + [h + dt.timedelta(days=1) for h in HOR[:-1]]
EXPC = [expo(MC, lo, h) for lo, h in zip(BLOCK_LO, HOR)]  # DOW exposure, cases
EXPD = [expo(MD, lo, h) for lo, h in zip(BLOCK_LO, HOR)]  # DOW exposure, deaths

# =====================================================================================
# 2. LEVEL READ AT THE ANCHOR  (named estimators + named weights)
# =====================================================================================
# The anchor is a SATURDAY, so the trailing 7 / 14 / 28 days are exactly 1 / 2 / 4
# complete Sun-Sat weeks: m7, m14, m28 need NO day-of-week correction at all.
COHORT_LO = dt.date(2026, 11, 9)               # Monday of the current (partial) week
MONSUN_LO, MONSUN_HI = dt.date(2026,11,2), dt.date(2026,11,8)    # last COMPLETE Mon-Sun week

def estimators(dmap, end):
    return dict(
        m7    = blk(dmap, end-dt.timedelta(days=6),  end),
        prev7 = blk(dmap, end-dt.timedelta(days=13), end-dt.timedelta(days=7)),
        m14   = blk(dmap, end-dt.timedelta(days=13), end)/2.0,
        m28   = blk(dmap, end-dt.timedelta(days=27), end)/4.0,
    )
EST = {}
for name, dmap, mult in (("cases", DC, MC), ("deaths", DD, MD)):
    EST[name] = estimators(dmap, ANCHOR_DATE)
    EST[name]["cohort"] = wk_equiv(dmap, mult, COHORT_LO, ANCHOR_DATE)   # cross-check only
    EST[name]["monsun"] = blk(dmap, MONSUN_LO, MONSUN_HI)                # cross-check only

# ---- JUDGMENT CALL: estimator weights ------------------------------------------------
# Moved 0.46/0.16/0.14/0.24 -> 0.50/0.15/0.13/0.22.  The backtest over every Saturday
# origin (all_forecast_evidence_2026-11-17.py, "blend_backtest") again shows m7-heavier
# blends with smaller |bias| at every horizon for BOTH metrics in BOTH the full-history
# and post-peak samples, with RMS differences inside Monte-Carlo noise -- the third
# consecutive round with the same ordering.  The move is deliberately tiny and this round
# it is IMMATERIAL: it shifts L0_cases by -0.10% (461.13 -> 460.69), because m7 (456) and
# prev7 (453) are 0.7% apart.  That immateriality is itself worth recording.
LEVEL_W = dict(m7=0.50, prev7=0.15, m14=0.13, m28=0.22)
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
# robustness of the regime read on the other alignment (complete Mon-Sun weeks to 11-08)
GH_C_MS, _, _ = ghat(DC, MONSUN_HI)
GH_D_MS, _, _ = ghat(DD, MONSUN_HI)

# =====================================================================================
# 3b. POST-PEAK PHASE DRIFT  (derived, not typed)
# =====================================================================================
# alpha = 0 is RETAINED for a third round: the measured ghat is never extrapolated.  The
# phase-split regression in all_forecast_evidence_2026-11-17.py shows the slope of realised
# forward weekly growth on ln(ghat) is NEGATIVE at every horizon (-0.39 at k=1, R2 0.03) --
# a weak growth read has historically been followed by a rebound, not by more decline.
# This round supplies a fresh instance: the fresh PROVINCIAL read for 2026-11-02..11-07
# implies a ~7%/week national decline, and the national week that followed came in +0.7%.
# What IS used is the measured bias of the ADOPTED level blend over POST-PEAK Saturday
# origins, shrunk by half because the sample is selected with hindsight on "post-peak" and
# because the last seven weeks have been flat (477,434,477,509,503,453,456), not declining.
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
                    e = estimators(dmap, o)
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
# LEVEL_LOGSD CUT 0.080 -> 0.070.  Last round it was raised because consecutive weekly
# totals of 503 and 453 left the current level genuinely ambiguous.  This round m7 = 456,
# prev7 = 453, m14 = 454.5 and both cross-checks (DOW-scaled partial week 455.5, last
# complete Mon-Sun week 458.0) sit inside a 1.1% range; only m28 (480.25) is higher, and it
# still carries the 509/503 weeks.  The level is the best identified it has been.
LEVEL_LOGSD   = 0.070

# ---- bloc structure --------------------------------------------------------------------
# PROVINCIAL COMPOSITION, REFRESHED THIS ROUND and reconciled against the repo.
#   ECDC "Ebola disease caused by Bundibugyo virus - multi-country" event updates
#     2026-11-03 (data to 2026-11-01): Ituri 7,431 / Nord-Kivu 2,518 / Haut-Uele 467 /
#        other five 116  (sum 10,532 = the in-repo 2026-11-01 national cumulative, exactly)
#     2026-11-09 (data to 2026-11-07): Ituri 7,614 / Nord-Kivu 2,697 / Haut-Uele 486 /
#        other five 116  (the in-repo 2026-11-07 national cumulative is 10,920)
#   => increments over 2026-11-02..11-07: Ituri +183, Nord-Kivu +179, Haut-Uele +19,
#      residual +7  ->  183+179+19+7 = 388 = the in-repo 2026-11-01 -> 11-07 increment,
#      TO THE UNIT.  The web split is therefore reconciled against the repo, not a
#      competing count; the repo remains the only source of every national figure.
# Those six days are Mon..Sat, DOW exposure 5.932/7, so the weekly-equivalent split is
# x 7/5.932 = x 1.18004: Ituri 215.9, Nord-Kivu 211.2, other 30.7 (sum 457.8 ~ the
# observed 453 for the Sun-Sat week).
S_ITURI_M, S_ITURI_SD = 0.4716, 0.040          # 215.9/457.8  (was 0.463, carried 10-31)
S_OTHER_M, S_OTHER_SD = 0.0671, 0.016          #  30.7/457.8  (was 0.084)
# Measured weekly bloc ratios, 2026-11-02..11-07 weekly-equivalent vs the carried
# 2026-10-25..10-31 provincial increments (Ituri 233, Nord-Kivu 228, other 42):
MEAS_G = dict(I=215.9/233.0, N=211.2/228.0, O=30.7/42.0)   # 0.9266 / 0.9263 / 0.7310
# SHRINK and W_BLOC CUT AGAIN.  The composition is now one week stale instead of two, but
# the mechanism has just failed in the OPPOSITE direction from last round: these ratios
# imply a ~7%/week national fall for the week ending 2026-11-14, and that week came in
# +0.7%.  Having now missed up and then down, the provincial extrapolation is treated as
# close to uninformative at the national one-week horizon.
SHRINK_MAIN  = 0.20
SHRINK_OTHER = 0.12
G_ITURI = 1.0 + SHRINK_MAIN *(MEAS_G["I"]-1.0)
G_NKIVU = 1.0 + SHRINK_MAIN *(MEAS_G["N"]-1.0)
G_OTHER = 1.0 + SHRINK_OTHER*(MEAS_G["O"]-1.0)
G_ITURI_SD, G_NKIVU_SD, G_OTHER_SD = 0.080, 0.095, 0.150
AR_MEMORY   = 0.72                              # week-to-week persistence of a bloc's growth
W_BLOC      = 0.20                              # 0.35 -> 0.20 (see above)
# Regime shocks made EXACTLY symmetric and equal across the two main blocs: the refreshed
# composition shows Ituri (0.9266) and Nord-Kivu (0.9263) moving in lockstep, so there is
# no basis for a per-bloc tilt in either direction.
SHOCK_UP    = dict(I=0.09, N=0.09, O=0.10)
SHOCK_DN    = dict(I=0.09, N=0.09, O=0.10)
SHOCK_UP_M, SHOCK_UP_S = 0.28, 0.14
SHOCK_DN_M, SHOCK_DN_S = 0.25, 0.12
STRUCT_STEP = 0.100                             # week-k structural RW step sd = STRUCT_STEP*sqrt(k)
P_REPORT_SHOCK = 0.15                           # held: the 11-02 publication gap is two weeks
BACKLOG_LO, BACKLOG_HI = 1.12, 1.50             # behind, but ECDC records DRC case/death data
GAP_LO, GAP_HI         = 0.68, 0.92             # as "under continuous review and harmonisation"
BORROW = 0.45                                   # share of a block's artifact borrowed back next block
OBS_LOGSD_C, OBS_LOGSD_D = 0.098, 0.112
WIDEN_RHO = 0.60                                # share of the widen VARIANCE that is persistent

# ---- deaths: cases x a mean-reverting reported death-to-case ratio ---------------------
# The anchor week's reported D/C jumped 0.4857 -> 0.5373, the second highest in 14 weeks.
# Three long-run reads: AR(1) on 14 Sat-ending ln(D/C) gives 0.5028 (beta = -0.0115, i.e.
# white-to-mildly-anti-persistent), the 12-week mean 0.4994, the 12-week ratio-of-sums
# 0.4992.  The last FOUR weeks average 0.5235.  DC_TARGET_M is set at 0.505 -- the long-run
# cluster nudged up by a quarter of the way to the recent four-week mean -- and its sd is
# widened 0.028 -> 0.030.  phi is HELD at 0.35 rather than cut toward the AR(1)'s ~0, which
# is the conservative choice after a round in which deaths came in ABOVE the forecast.
DC_TARGET_M, DC_TARGET_SD = 0.505, 0.030
DC_PHI_M,   DC_PHI_SD     = 0.35, 0.25
DC_FLOOR,   DC_CEIL       = 0.25, 0.85
DC_NOISE_SD               = 0.055
# ---- bulk administrative revision of the cumulative DEATH count ------------------------
# HELD at 0.05 and the magnitude CEILING RAISED 260 -> 320.  ECDC's 2026-11-03 update
# records that the DRC situation report of 2026-10-31 "added 314 deaths to the cumulative
# totals" after data harmonisation, all from Ituri -- the same event the repo shows as the
# -269 national register revision, i.e. a reallocation.  Three clean weeks have since
# accrued (which is why the probability is not raised), but the observed magnitude of a
# harmonisation event is larger than last round's band allowed.
P_DEATH_REVISION   = 0.05
DEATH_REV_LO, DEATH_REV_HI = 50.0, 320.0
# ---- interval-width calibration targets (predictive log-sd of weekly-equivalent `new`) --
# NARROWED by a single factor of 0.95 on last round's targets -- and the JUSTIFICATION IS
# CORRECTED, because this round's backtest overturns the one the last three rounds used.
# all_forecast_backtest_2026-11-17.py scores EVERY published round's +1 `new` forecast
# against the repo series.  Over the 15 rounds whose +1 block is now fully observed:
#     cases  mean log error -0.006, RMS log error 0.199, RMS(z) = 0.795
#     deaths mean log error -0.011, RMS log error 0.213, RMS(z) = 0.769
# with a sampling sd of RMS(z) at n=15 of ~0.18.  0.795 is ~1.1 sd from a calibrated 1.00 --
# NOT significant.  The "RMS(z) = 0.44" that the 2026-11-03 and 2026-11-10 rounds narrowed
# and then widened on was computed over a five-round window (2026-10-06..2026-11-03) that
# EXCLUDES the 2026-09-29 round, whose realised +1 cases block (536 against a published 369,
# z = +1.97) fell OUTSIDE its own 90% interval.  Including it, the last seven rounds give
# RMS(z) = 0.85.  One exceedance in six or seven rounds is exactly what a calibrated 90%
# band produces.  So the evidence for narrowing is weak, the point estimate (0.80) says
# narrow by 20%, and the honest compromise is a 5% cut: x0.95 on every target.  The model is
# also essentially UNBIASED at +1 over the full record, which is the result worth keeping.
TGT_LOGSD_C = [0.180, 0.257, 0.333, 0.409]
TGT_LOGSD_D = [0.228, 0.309, 0.390, 0.470]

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
# +1 cumulative = anchor + +1 new at EVERY quantile (exact identity)
for metric, anchor in (("cases", ANCHOR_CASES), ("deaths", ANCHOR_DEATHS)):
    nr = next(r for r in num_rows if r[4]==metric and r[5]=="new"        and r[6]=="+1")
    cr = next(r for r in num_rows if r[4]==metric and r[5]=="cumulative" and r[6]=="+1")
    for i in range(8, 27): cr[i] = anchor + nr[i]
# cumulative non-decreasing across horizons at every quantile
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
# TWO weights move this round, on the refreshed provincial composition (ECDC 2026-11-03 and
# 2026-11-09, reconciled to the repo above): the Ituri share of current incidence rose
# 46.3% -> 47.2% while Nord-Kivu fell 45.3% -> 46.1%... in fact BOTH main blocs are now
# within 1 point of each other and the "other" bloc HALVED (8.4% -> 6.7%), with Haut-Uele
# (which contains Dungu on the South Sudan border) holding 19 of the 388 new cases.
#   South Sudan 0.250 -> 0.260: Haut-Uele kept a non-trivial 4.9% of the week's incidence
#     and WHO (DON618, 2026-09-25) names Dungu as the zone raising cross-border risk.
#   Rwanda      0.170 -> 0.160: the Nord-Kivu share did not grow, and the active Nord-Kivu
#     caseload remains Beni/Butembo/Mandima, ~250-350 km north of Goma-Rubavu.
# No other weight has a basis to move.
W_I = {"Uganda":1.000,"South Sudan":0.260,"Rwanda":0.160,"Central African Republic":0.130,
       "Republic of the Congo":0.060,"Burundi":0.060,"Tanzania":0.035,"Zambia":0.028,
       "Angola":0.022}
# posture: a forward multiplier for border measures on record.  UNCHANGED.  ECDC's
# 2026-11-09 update confirms Uganda "maintains entry screening and temporary travel bans to
# and from DRC" and that its own outbreak is declared over; DRC-side exit measures (Bunia
# commercial flights suspended since 2026-06-06; 21-day international travel restriction for
# anyone who has been in an affected province) are long-standing and already embedded in the
# observed zero-event record that sets lambda_U.
POSTURE = {c: 1.00 for c in NEIGHBOURS}
POSTURE["Uganda"] = 0.85; POSTURE["South Sudan"] = 1.05; POSTURE["Rwanda"] = 1.05
# q_i = P(at least one locally-acquired confirmed case | an importation).  UNCHANGED, with
# one external corroboration: Kenya's single importation (via Uganda) produced 8 further
# confirmed cases before being contained (ECDC 2026-11-09 / 2026-11-13), i.e. 1-for-1 on a
# country with no DRC land border and no Uganda-style restriction -- consistent with the
# mid-to-high q values used for neighbours without such restrictions.
Q_I = {"Uganda":0.22,"South Sudan":0.55,"Rwanda":0.26,"Central African Republic":0.55,
       "Republic of the Congo":0.47,"Burundi":0.45,"Tanzania":0.34,"Zambia":0.36,
       "Angola":0.38}
# lambda_U is re-estimated mechanically from the repo: Uganda's report-days with a new
# confirmed case over the first DRC cases, then ZERO over every DRC case since.
UG_EVENT_DAYS = 0
with open(ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv") as f:
    for r in csv.DictReader(f):
        if int(r["new_confirmed_cases"]) > 0:
            UG_EVENT_DAYS += 1; UG_LAST_EVENT = r["date"]
UG_EARLY_CASES = max(r["cases"] for r in rows
                     if r["cases"] is not None and str(r["date"]) <= UG_LAST_EVENT)
EARLY_DISCOUNT  = 0.03     # pre-screening regime down-weighted, not discarded
KENYA_TRANSIT_W = 0.5      # Kenya index case crossed from DRC VIA UGANDA (ECDC 2026-11-09),
                           # unconfirmed in Uganda -> half an event on the Uganda corridor
NIGERIA_TRANSIT_W = 0.5    # Nigeria case of 2026-10-20 was a traveller FROM UGANDA (ECDC)
PRIOR_A         = 0.5
XI_LOGSD        = 0.35     # shared export-intensity factor
lam_a = PRIOR_A + EARLY_DISCOUNT*UG_EVENT_DAYS + KENYA_TRANSIT_W + NIGERIA_TRANSIT_W
lam_b = (ANCHOR_CASES - UG_EARLY_CASES) + EARLY_DISCOUNT*UG_EARLY_CASES
LAMBDA_U_MEAN = lam_a/lam_b

GEN_MEAN, GEN_SD   = 15.4, 9.3     # generation interval, Ebola disease (carried parameter)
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
# Cases 0.620 -> 0.610 and deaths 0.745 -> 0.740.  LAST ROUND'S UPWARD NUDGE IS REVERSED,
# on the first quantified ascertainment signal in several rounds:
#   * contact follow-up completeness in the affected provinces has FALLEN to 69.8%
#     (ECDC event update 2026-11-09, data to 2026-11-08) from 84% three weeks earlier
#     (ECDC 2026-11-03) and 83.4% on 2026-09-23 (WHO DON618).  A case found through contact
#     tracing is a case found early; a 14-point fall in that denominator is the most direct
#     evidence available that the detection net is thinning.
#   * confirmations per isolation-day fell to 0.0534, a series low by a wide margin, while
#     the suspect-isolation census ROSE 20% (weekly mean 1,014.8 -> 1,221.1).  More suspects
#     entering, fewer confirmations coming out.
#   * offsetting, and why the cut is only 1.0 / 0.5 points: a 20% larger suspect census IS
#     more detection effort; the death register has now been clean for three weeks; and the
#     reported D/C reverted UP to 0.5373, which is what a death net that is not losing
#     ground looks like.  Deaths move less than cases because death detection depends far
#     less on contact tracing (a majority of confirmed deaths are community deaths found at
#     or after death).
R_CASES_MED  = 0.610      # median case reporting rate (ever reported / true)
R_LOGIT_SD   = 0.625      # 0.610 -> 0.625: the contact-tracing deterioration is a genuine
R_DEATHS_MED = 0.740      # widening of the question, not just a shift of its centre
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
# 8. LATE REPORTING  (cohort = the 7 days ending current_week_ending = 2026-11-09..11-15)
# =====================================================================================
# CASES: the fast live-case-finding component is cut 0.57 -> 0.555 and slowed 7.7 -> 8.0 d,
# and the retrospective tail raised 0.11 -> 0.12.  Two in-repo signals and one web signal
# all point the same way: the suspect census rose 20% while confirmations stayed flat
# (mean residence time in the suspect pool is up ~20%, a direct if crude read on a
# lengthening onset->confirmation delay); the confirmation yield hit a series low 0.0534;
# and contact follow-up fell to 69.8% (ECDC 2026-11-09) -- a case not found through contact
# tracing is found later, through care-seeking or at death.
CASE_MIX = [(0.555,  8.0,  4.3),  # live case-finding: onset -> alert -> sample -> sitrep
            (0.325, 12.4,  5.5),  # detection at or after death (0.489 die x 0.637 community)
            (0.120, 45.0, 30.0)]  # retrospective case-finding / reconciliation
# DEATHS: the retrospective component is RESTORED 0.045 -> 0.050 and the community component
# held at 5.7 d.  Last round cut the tail on two clean weeks; ECDC's 2026-11-03 update then
# documented that the 2026-10-31 situation report added 314 Ituri deaths after harmonisation
# and that DRC's death data "remain under continuous review" -- lumpier, not lighter.
DEATH_MIX = [(0.320,  2.0, 1.3),  # death in care of an already-confirmed case (DON622: 36.3%)
             (0.630,  5.7, 3.4),  # community death needing post-mortem confirmation (63.7%)
             (0.050, 35.0, 25.0)] # retrospective reconciliation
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
TAG = "2026-11-17"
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
print(f"DOW exposure cases {['%.5f'%x for x in EXPC]}  deaths {['%.5f'%x for x in EXPD]}")
for m in ("cases","deaths"):
    print(f"{m} estimators: " + "  ".join(f"{k}={EST[m][k]:.2f}" for k in ("m7","prev7","m14","m28","cohort","monsun"))
          + f"   -> blend = {L0[m]:.2f}")
print(f"L0_CASES={L0_CASES:.2f}  L0_DEATHS(regime reference)={L0_DEATHS:.2f}  DC_NOW={DC_NOW:.5f}")
print(f"ghat cases {GH_C:.5f} (ln {math.log(GH_C):+.5f}) branch {BRANCH['cases']}  " + " ".join(f"{k}={v:.4f}" for k,v in EST_C.items()))
print(f"ghat deaths {GH_D:.5f} (ln {math.log(GH_D):+.5f}) branch {BRANCH['deaths']}  " + " ".join(f"{k}={v:.4f}" for k,v in EST_D.items()))
print(f"ghat on Mon-Sun alignment: cases {GH_C_MS:.5f} deaths {GH_D_MS:.5f} (branch cut ln ghat <= {BRANCH_CUT:.6f}, ghat <= {math.exp(BRANCH_CUT):.5f})")
print(f"Rt proxy (GI 15.4 d): cases {GH_C**(15.4/7):.4f}  deaths {GH_D**(15.4/7):.4f}")
print(f"weekly levels cases  {[round(x,1) for x in WK_C]}")
print(f"weekly levels deaths {[round(x,1) for x in WK_D]}")
print(f"post-peak blend bias cases  {['%+.5f'%b for b in PP_BIAS_C]}  deaths {['%+.5f'%b for b in PP_BIAS_D]}")
print(f"PP_DRIFT (x{POSTPEAK_SHRINK}) {['%+.5f'%x for x in PP_DRIFT]}  exp {['%.5f'%math.exp(x) for x in PP_DRIFT]}")
print(f"measured bloc ratios I={MEAS_G['I']:.4f} N={MEAS_G['N']:.4f} O={MEAS_G['O']:.4f}")
print(f"bloc attractors  Ituri {G_ITURI:.5f}  N-Kivu {G_NKIVU:.5f}  other {G_OTHER:.5f}  (W_BLOC={W_BLOC})")
print(f"bloc shares I={S_ITURI_M:.4f} N={1-S_ITURI_M-S_OTHER_M:.4f} O={S_OTHER_M:.4f}")
print(f"R_central {[round(x,6) for x in R_CENTRAL]}  R^W {[round(x**W_BLOC,6) for x in R_CENTRAL]}")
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
        print(f"    +{k+1}: peak {t['peak']:.2f} ({t['peak']*f_:.1f})  cont {t['cont']:.2f} ({t['cont']*f_:.1f})"
              f"  reac {t['reac']:.2f} ({t['reac']*f_:.1f})   probs "
              + " ".join(f"{e}={v:.3f}" for e,v in tp_counts[(metric,k)].items()))
print(f"lambda_U: event_days={UG_EVENT_DAYS} last_event={UG_LAST_EVENT} early_cases={UG_EARLY_CASES} "
      f"a={lam_a:.3f} b={lam_b:.2f} mean={LAMBDA_U_MEAN:.6e} per reported DRC case")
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
      f"{ANCHOR_DEATHS/ANCHOR_CASES*qtl(rc,0.5)/qtl(rd,0.5):.4f} (reported {ANCHOR_DEATHS/ANCHOR_CASES:.5f})")
print(f"implied true weekly flows: cases {L0_CASES/qtl(rc,0.5):.0f}/wk deaths {L0_DEATHS/qtl(rd,0.5):.0f}/wk "
      f"flow CFR {(L0_DEATHS/qtl(rd,0.5))/(L0_CASES/qtl(rc,0.5)):.4f}")
print(f"late-reporting medians: " + " ".join(f"{k}={v:.3f}" for k,v in LR_MED.items()))
for metric in ("cases","deaths"):
    r_ = qtl(rc,0.5) if metric=="cases" else qtl(rd,0.5)
    print(f"  cohort true {metric} reported by +k:  " +
          " ".join(f"+{k+1}={r_*(1-LR_MED[(metric,'still',k)]):.3f}" for k in range(4)))
