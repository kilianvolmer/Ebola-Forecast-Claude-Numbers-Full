#!/usr/bin/env python3
"""
2026 Bundibugyo virus disease outbreak - DR Congo
COMBINED forecast set for forecast_date 2026-12-01 (information cutoff 2026-12-01T01:00Z).

Produces, on ONE shared frame, all five deliverables:
  forecasts/all/numbers/2026-12-01_full.csv               (16 rows)
  forecasts/all/turning_points/2026-12-01_full.csv        (40 rows)
  forecasts/all/spread/2026-12-01_full.csv                (80 rows)
  forecasts/all/underreporting/2026-12-01_full.csv        ( 6 rows)
  forecasts/all/future_underreporting/2026-12-01_full.csv (18 rows)

EVERY current-outbreak NATIONAL count is read from data/processed/DRC_numerical_data_daily.csv
(Uganda's 2026 cases from data/processed/uganda/).  The ONE web-sourced current-outbreak
input is the PROVINCIAL split of the national increment over 2026-11-17..11-24 (ECDC event
update of 2026-11-26, cited in section 4 below); its eight provincial cumulative figures sum
EXACTLY to the in-repo national cumulative of 12,021 at 2026-11-24 and its eight provincial
death figures sum EXACTLY to the in-repo 5,904.  It drives only the bloc mechanism
(W_BLOC = 0.12) and the spillover corridor weights.

NOTE: the anchor is a SUNDAY this round (2026-11-29).  Every weekly estimator, the g-hat
series, the post-peak origin set and the peak week are therefore aligned to Mon-Sun weeks,
all derived in code from ANCHOR_DATE.  The four horizon blocks are each EXACTLY seven days
(days_from_anchor 7/14/21/28), so every day-of-week exposure is exactly 1.000 weeks and the
DOW correction is an identity this round - it is kept in the code so the arithmetic is the
same as in every other round, but it changes nothing.

Every judgment call is a NAMED, documented parameter below.  Pure stdlib (no numpy).

Run: python3 -I reasoning/code/all_forecast_full_2026-12-01.py
"""
import csv, math, random, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261201
random.seed(SEED)

# =====================================================================================
# 0. SHARED FRAME  (identical in every CSV that carries the field)
# =====================================================================================
FORECAST_DATE = dt.date(2026, 12, 1)           # pipeline runtime contract (a Tuesday)
CUTOFF        = dt.date(2026, 12, 1)           # information cutoff 2026-12-01T01:00Z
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
ANCHOR_DATE   = obs[-1]["date"]                        # 2026-11-29 (SUNDAY)
ANCHOR_CASES  = obs[-1]["cases"]                       # 12366
ANCHOR_DEATHS = obs[-1]["deaths"]                      # 6082
ANCHOR_REC    = obs[-1]["rec"]                         # 3421
ANCHOR_ISO    = obs[-1]["iso"]                         # 1194

def daily(metric):
    """Daily increments; an observed cumulative pair spanning a gap is a BLOCK total,
    allocated evenly across the gap days (no trend fill).  At this cutoff 2026-10-07/08 are
    blank for both metrics and the 2026-11-02 row is absent entirely, so the 2026-11-01 ->
    2026-11-03 pair is a two-day block.  Every Sunday-ending weekly total used below is a
    difference of two OBSERVED cumulative values (11-29, 11-22, 11-15, 11-08, 11-01, 10-25,
    10-18, 10-11, 10-04 are all present), so no weekly estimator depends on this allocation."""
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
# Carried unchanged since 2026-11-03.  THIS ROUND IT IS AN IDENTITY: the anchor is a Sunday
# and every horizon block is a whole Mon-Sun week, so expo(.) = 7.0 and wk_equiv == blk for
# all four blocks.  It is kept so the arithmetic is identical to every other round.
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
HOR = sundays_after(FORECAST_DATE, 4)                     # 12-06, 12-13, 12-20, 12-27
DFA = [(h - ANCHOR_DATE).days for h in HOR]               # 7, 14, 21, 28
CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday()+1) % 7)  # 2026-11-29
BLOCK_LO = [ANCHOR_DATE + dt.timedelta(days=1)] + [h + dt.timedelta(days=1) for h in HOR[:-1]]
EXPC = [expo(MC, lo, h) for lo, h in zip(BLOCK_LO, HOR)]  # == 7.0, 7.0, 7.0, 7.0
EXPD = [expo(MD, lo, h) for lo, h in zip(BLOCK_LO, HOR)]  # == 7.0, 7.0, 7.0, 7.0

# =====================================================================================
# 2. LEVEL READ AT THE ANCHOR  (named estimators + named weights)
# =====================================================================================
COHORT_LO  = ANCHOR_DATE - dt.timedelta(days=ANCHOR_DATE.weekday())      # Mon of the anchor week
MONSUN_HI  = ANCHOR_DATE - dt.timedelta(days=(ANCHOR_DATE.weekday()+1) % 7)  # == ANCHOR_DATE
MONSUN_LO  = MONSUN_HI - dt.timedelta(days=6)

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
    EST[name]["cohort"] = wk_equiv(dmap, mult, COHORT_LO, ANCHOR_DATE)   # == m7 this round
    EST[name]["monsun"] = blk(dmap, MONSUN_LO, MONSUN_HI)                # == m7 this round

# ---- JUDGMENT CALL: estimator weights ------------------------------------------------
# Moved 0.55/0.13/0.12/0.20 -> 0.60/0.13/0.10/0.17.  The backtest over every daily origin
# (all_forecast_backtest_2026-12-01.py, section 4) reproduces, for a FIFTH consecutive round,
# the same ordering: m7-heavier blends have smaller |bias| at every horizon for BOTH metrics
# (post-peak k=1 bias: 0.50-blend -0.0357, 0.55-blend -0.0345, 0.58-blend -0.0337,
# 0.60-blend -0.0332, 0.70-blend -0.0313, m7-only -0.0228), while m7-only still has the
# LARGEST k=1 RMS (0.1280 against 0.1230), so the move is again made small.  Effect on the
# adopted level: L0_cases 470.76 -> 471.67, i.e. +0.19%.
LEVEL_W = dict(m7=0.60, prev7=0.13, m14=0.10, m28=0.17)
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
# PEAK WEEK, DERIVED (not typed): argmax of the anchor-aligned (Sunday-ending) weekly case
# series over the last 16 weeks -> w/e 2026-08-16 (cases 640, deaths 367).  The 16-week
# window deliberately excludes the week ending 2026-07-26, inflated by the 2026-07-22 bulk
# reconciliation (+369 in one day), which is a register event, not an epidemic peak.
_W16 = [(ANCHOR_DATE - dt.timedelta(days=7*i),
         blk(DC, ANCHOR_DATE - dt.timedelta(days=7*i+6), ANCHOR_DATE - dt.timedelta(days=7*i)))
        for i in range(16)]
PEAK_WE = max(_W16, key=lambda t: t[1])[0]      # 2026-08-16 (Sunday)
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
# Alignment robustness.  The anchor is a Sunday, so the model alignment IS the Mon-Sun one
# and the usual second alignment is not available.  Three offset alignments are computed
# instead (see all_forecast_backtest_2026-12-01.py section 3): ending Sat 11-28 gives
# ghat_cases 1.01508, ending Fri 11-27 gives 1.01145, ending Wed 11-25 gives 0.95490.
# THE SPREAD IS WIDE AND IT MATTERS FOR THE BRANCH TEST - see section 5.
GH_C_ALT = ghat(DC, ANCHOR_DATE - dt.timedelta(days=1))[0]
GH_D_ALT = ghat(DD, ANCHOR_DATE - dt.timedelta(days=1))[0]

# =====================================================================================
# 3b. POST-PEAK PHASE DRIFT  (derived, not typed)
# =====================================================================================
# alpha = 0 RETAINED for a FIFTH round.  The phase-split regression in
# all_forecast_evidence_2026-12-01.py (n = 137 daily origins) still shows a NEGATIVE slope of
# realised forward weekly growth on ln(ghat) at every horizon for cases (-0.322 at k=1,
# R2 0.019).  The adopted ghat_cases = 1.0049 now sits in the FLAT bin (0.98-1.02), whose
# realised forward growth has been 0.9505/wk at k=1, 0.9520 at k=2, 0.9607 at k=3 and 0.9672
# at k=4 - i.e. in this series a FLAT read has historically been followed by a FALL.  That is
# a second, independent reason not to extrapolate ghat forward, and it points the same way as
# the post-peak blend bias below.  The measured ghat is used ONLY as the turning-point
# reference regime, never as a forward rate.
POSTPEAK_SHRINK = 0.50
def postpeak_bias(dmap):
    out = []
    for k in (1,2,3,4):
        errs = []
        o = PEAK_WE
        while o <= ANCHOR_DATE:
            if o.weekday() == ANCHOR_DATE.weekday() and o - dt.timedelta(days=27) >= FIRST_DAY:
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
# LEVEL_LOGSD HELD at 0.070.  The four estimators are m7 480, prev7 454, m14 467, m28 458.5 -
# a 5.7% span, WIDER than last round's 1.8%, because the last two weeks have risen.  A wider
# estimator spread would license a larger LEVEL_LOGSD, but the offsetting consideration from
# last round has gone away: the suspect-isolation census has FALLEN BACK from a weekly mean of
# 1,950.7 to 1,180.0 and the confirmation yield has recovered from 0.0332 to 0.0581, so the
# pipeline behind the level is visibly more stable than it was.  The two cancel; held.
LEVEL_LOGSD   = 0.070

# ---- bloc structure --------------------------------------------------------------------
# PROVINCIAL COMPOSITION, REFRESHED THIS ROUND and reconciled against the repo TO THE UNIT.
#   ECDC "Ebola disease caused by Bundibugyo virus - multi-country" event update 2026-11-26
#   (data to 2026-11-25; the cumulative totals it quotes are the DRC figures of 2026-11-24):
#     Ituri 8,140/3,843 (28 of 36 HZ) | Nord-Kivu 3,181/1,779 (18 of 34) |
#     Haut-Uele 561/240 (8 of 13) | Tshopo 111/35 (7 of 23) | Bas-Uele 13/4 (4 of 11) |
#     Nord Ubangi 10/1 (2 of 11) | Sud-Kivu 3/1 (1 of 34) | Sud Ubangi 2/1 (1 of 16).
#     Those EIGHT case figures sum to 12,021 = the in-repo 2026-11-24 row, exactly; the eight
#     death figures sum to 5,904 = the in-repo 2026-11-24 deaths, exactly.  69 of 178 HZ.
#   => increments over the EIGHT days 2026-11-17..11-24: Ituri +229, Nord-Kivu +256,
#      Haut-Uele +29, Tshopo +3, all others 0  ->  517 = 12,021 - 11,504 = the in-repo
#      increment, TO THE UNIT.  Deaths: +105 / +156 / +11 / +2 = 274 = the in-repo increment.
#   Previous window (ECDC 2026-11-19, carried from the 2026-11-24 round): the NINE days
#      2026-11-08..11-16 gave Ituri +297, Nord-Kivu +228, other +59, total 584 = in-repo.
# THE COMPOSITION HAS FLIPPED.  Nord-Kivu is now the largest contributor (49.5% of the new
# window's cases against 39.0% in the previous one) and Ituri the second (44.3% against
# 50.9%).  Nord-Kivu's weekly-equivalent incidence rose ~21%/week while Ituri's fell ~11%.
PROV_A = dict(I=297.0, N=228.0, O=59.0)        # 2026-11-08 (Sun) .. 2026-11-16 (Mon)
PROV_B = dict(I=229.0, N=256.0, O=32.0)        # 2026-11-17 (Tue) .. 2026-11-24 (Tue)
WIN_A  = (dt.date(2026,11,8),  dt.date(2026,11,16))
WIN_B  = (dt.date(2026,11,17), dt.date(2026,11,24))
def _win_exposure(win):
    s_ = 0.0; d = win[0]
    while d <= win[1]:
        s_ += MC[d.weekday()]; d += dt.timedelta(days=1)
    return s_/7.0
def _win_centroid(win):
    num = den = 0.0; d = win[0]
    while d <= win[1]:
        w = MC[d.weekday()]; num += w*(d - WIN_A[0]).days; den += w
        d += dt.timedelta(days=1)
    return num/den
EXP_A, EXP_B = _win_exposure(WIN_A), _win_exposure(WIN_B)
SEP_WK = (_win_centroid(WIN_B) - _win_centroid(WIN_A))/7.0      # ~1.2 weeks
WKQ_A = {k: PROV_A[k]/EXP_A for k in PROV_A}                    # weekly-equivalent levels
WKQ_B = {k: PROV_B[k]/EXP_B for k in PROV_B}
MEAS_G = {k: (WKQ_B[k]/WKQ_A[k])**(1.0/SEP_WK) for k in PROV_A}
S_ITURI_M, S_ITURI_SD = PROV_B["I"]/sum(PROV_B.values()), 0.040   # 0.4429 (was 0.5086)
S_OTHER_M, S_OTHER_SD = PROV_B["O"]/sum(PROV_B.values()), 0.018   # 0.0619 (was 0.1010)
# W_BLOC HELD at 0.12.  The provincially-implied NATIONAL weekly growth has read +0.5%,
# -8.7%, +1.9% and now +3.8% across four rounds, against a national series that has moved
# +0.7%, +1.8%, -2.7% and now +0.5%.  That record is why the weight is low.  It is NOT cut
# further this round for one specific reason: this is the FIRST round in four in which the
# mechanism agrees in SIGN with the national series (both now read above 1), and it agrees
# for a legible reason - Nord-Kivu, the bloc whose incremental D/C is the highest in the
# outbreak, has overtaken Ituri.  A sweep from W_BLOC = 0 to 0.35 is reported in the
# reasoning file; it moves the +1 median by under 1% and the +4 weekly level by ~5%.
SHRINK_MAIN  = 0.20
SHRINK_OTHER = 0.10
G_ITURI = 1.0 + SHRINK_MAIN *(MEAS_G["I"]-1.0)
G_NKIVU = 1.0 + SHRINK_MAIN *(MEAS_G["N"]-1.0)
G_OTHER = 1.0 + SHRINK_OTHER*(MEAS_G["O"]-1.0)
# Per-bloc innovation sds HELD at last round's raised values: the two main blocs are again
# moving in OPPOSITE directions (Ituri down ~11%/wk, Nord-Kivu up ~21%/wk), the mirror image
# of last round's divergence.  The regime-shock mixture stays EXACTLY symmetric, because
# divergence is not direction.
G_ITURI_SD, G_NKIVU_SD, G_OTHER_SD = 0.085, 0.105, 0.170
AR_MEMORY   = 0.72                              # week-to-week persistence of a bloc's growth
W_BLOC      = 0.12
SHOCK_UP    = dict(I=0.09, N=0.09, O=0.10)
SHOCK_DN    = dict(I=0.09, N=0.09, O=0.10)
SHOCK_UP_M, SHOCK_UP_S = 0.28, 0.14
SHOCK_DN_M, SHOCK_DN_S = 0.25, 0.12
STRUCT_STEP = 0.100                             # week-k structural RW step sd = STRUCT_STEP*sqrt(k)
# P_REPORT_SHOCK CUT 0.17 -> 0.14.  Each of last round's three reasons for raising it has
# weakened: (i) the suspect-isolation census has fallen back 39% in a week (weekly mean
# 1,950.7 -> 1,180.0) and the confirmation yield has recovered 0.0332 -> 0.0581, so the
# pending pool is no longer anomalous; (ii) the verbatim repeated daily census values of the
# previous rows are gone - the last seven daily values (1161, 1092, 1248, 1183, 1160, 1222,
# 1194) are all distinct; (iii) the publication lag is back to TWO days (anchor 2026-11-29
# against a 2026-12-01 cutoff), the shortest in five rounds.  It is NOT cut below 0.14,
# because the funding shortfall and unpaid health workers reported by Africa CDC on
# 2026-11-15 are unresolved and ECDC still records DRC data as under continuous review and
# harmonisation.
P_REPORT_SHOCK = 0.14
BACKLOG_LO, BACKLOG_HI = 1.12, 1.50
GAP_LO, GAP_HI         = 0.68, 0.92
BORROW = 0.45                                   # share of a block's artifact borrowed back next block
# OBSERVATION / REPORTING NOISE IS NOW DERIVED FROM THE SERIES, NOT TYPED.  Last round used
# OBS_LOGSD = 0.098 (cases) / 0.112 (deaths) as a lognormal overdispersion on top of Poisson.
# That is demonstrably too large: the week-on-week log changes of the reported weekly series
# over the last ten complete weeks have sd 0.0493 for cases and 0.1240 for deaths, so if the
# weekly count carried a 9.8% lognormal error the week-on-week differences alone would have
# sd >= 0.098*sqrt(2) = 0.139 for cases - nearly three times what is observed.  The reported
# weekly series is, in fact, SMOOTHER than independent Poisson sampling at this level would
# be (Poisson alone gives 1/sqrt(472) = 0.046 per week, i.e. 0.065 week-on-week).  Reported
# confirmations are administratively smoothed, not independent draws.
# Derivation: attribute a share OBS_SHARE of the week-on-week log-change VARIANCE to
# observation/reporting noise (the rest being genuine epidemic movement), halve it to get the
# per-week noise variance, subtract the Poisson contribution 1/L0, and floor the remainder.
# The consequence is that the predictive spread is now dominated by LEVEL and REGIME
# uncertainty rather than by an over-stated weekly measurement error - which is the honest
# description of where the uncertainty in this forecast actually lives.
OBS_SHARE   = 0.70        # share of week-on-week variance attributed to reporting noise
OBS_FLOOR_C = 0.020       # floor: never claim literally zero reporting noise
OBS_FLOOR_D = 0.030
def _wow_sd(dmap, n=10):
    w = week_levels(dmap, n + 1)
    d = [math.log(w[i+1]/w[i]) for i in range(len(w)-1)]
    mu = sum(d)/len(d)
    return math.sqrt(sum((x-mu)**2 for x in d)/(len(d)-1))
WOW_SD_C, WOW_SD_D = _wow_sd(DC), _wow_sd(DD)
OBS_LOGSD_C = max(OBS_FLOOR_C, math.sqrt(max(0.0, OBS_SHARE*WOW_SD_C**2/2.0 - 1.0/L0_CASES)))
OBS_LOGSD_D = max(OBS_FLOOR_D, math.sqrt(max(0.0, OBS_SHARE*WOW_SD_D**2/2.0 - 1.0/L0_DEATHS)))
WIDEN_RHO = 0.60                                # share of the widen VARIANCE that is persistent

# ---- deaths: cases x a mean-reverting reported death-to-case ratio ---------------------
# DC_TARGET AND PHI ARE BOTH HELD (0.513, 0.45) - and the reason is that the two arguments
# behind them have SWAPPED PLACES, to almost exactly cancelling effect.
#   GONE: the declining-epidemic lag artifact.  Last round's case for 0.513 rested on deaths
#     lagging cases by ~9.3 d (1.33 weeks), so that in an epidemic declining at 2.7%/week the
#     contemporaneous D/C overstates the lagged ratio by ghat^-1.33 = +3.5%.  With
#     ghat_cases now 1.0049 that correction is only +0.65% (0.52189 x 1.0049^-1.329 =
#     0.51850).  On its own this argues for LOWERING the target toward the ~0.500 cluster.
#   NEW AND OPPOSITE: the composition-implied ratio has RISEN.  Weighting the ECDC 2026-11-26
#     provincial CUMULATIVE CFRs (Ituri 3,843/8,140 = 0.47211, Nord-Kivu 1,779/3,181 =
#     0.55926, Haut-Uele 240/561 = 0.42781, the other five 42/139 = 0.30216) by the fresh
#     incidence shares (0.44294 / 0.49516 / 0.05609 / 0.00580) gives 0.51179, against
#     0.49738 last round - because high-CFR Nord-Kivu's share of incidence rose 39.0% ->
#     49.5%.  The incremental provincial D/C over 2026-11-17..11-24 is 274/517 = 0.52998,
#     with Nord-Kivu's own incremental D/C at 156/256 = 0.60938.
#   UNCHANGED, pointing DOWN: AR(1) on 14 Sunday-ending ln(D/C) gives a long run of 0.49966
#     with beta = -0.1466 (anti-persistent); 12-week mean 0.50302; 12-week ratio-of-sums
#     0.50282.  Pointing UP: the last four weeks average 0.52145.
#   SCORING NOTE: last round's realised +1 block D/C was 307/604 = 0.50828, BELOW the adopted
#     rho_1 of 0.5229 - so the deaths overshoot of +4.0% came from CASES, not from the ratio.
#     That is a reason to leave the ratio machinery alone rather than to re-tune it.
DC_TARGET_M, DC_TARGET_SD = 0.513, 0.032
DC_PHI_M,   DC_PHI_SD     = 0.45, 0.25
DC_FLOOR,   DC_CEIL       = 0.25, 0.85
DC_NOISE_SD               = 0.055
# ---- bulk administrative revision of the cumulative DEATH count ------------------------
# HELD.  Five clean weeks have now accrued since the documented +314 Ituri harmonisation of
# 2026-10-31, but that event still sets the magnitude band and ECDC's standing "under
# continuous review and harmonisation" language is repeated in the 2026-11-26 update.
P_DEATH_REVISION   = 0.05
DEATH_REV_LO, DEATH_REV_HI = 50.0, 320.0
# ---- interval-width calibration targets (predictive log-sd of weekly-equivalent `new`) --
# The targets stay a LINEAR FUNCTION of days_from_anchor - last round's intercept and slope,
# evaluated at THIS round's dfa 7/14/21/28 instead of 9/16/23/30 - but the calibration factor
# is cut 0.97 -> 0.93, and a NEW SHRINK STEP is added so the factor actually bites.
#   EVIDENCE.  all_forecast_backtest_2026-12-01.py now scores EIGHTEEN rounds whose +1 block
#   is fully observed:
#       cases  mean log err -0.0053, RMS log err 0.1829, RMS(z) 0.732, 90% coverage 17/18
#       deaths mean log err -0.0065, RMS log err 0.1943, RMS(z) 0.703, 90% coverage 18/18
#       cases  RMS(z) last 8 rounds 0.412, last 5 rounds 0.313
#       deaths RMS(z) last 8 rounds 0.481, last 5 rounds 0.341
#   35 of 36 published +1 intervals have contained the outturn where ~32.4 were expected.  A
#   perfectly calibrated set would give RMS(z) = 1.  The sampling sd of RMS(z) at n = 18 is
#   ~0.12, and the z's are positively autocorrelated across rounds, so the honest point
#   estimate is "the intervals are 25-30% too wide, with the recent rounds much more so".
#   A SECOND, INDEPENDENT LINE OF EVIDENCE POINTS THE SAME WAY.  The realised +1 regime has
#   now been ranked THIRD or FOURTH of four in each of the last three rounds (2026-11-10
#   continued_trend 3rd, 2026-11-17 continued_trend 3rd, 2026-11-24 cases PLATEAU 4th /
#   deaths continued_trend 3rd).  In every case the outturn landed in the NARROW band around
#   the current level, and the published distribution was too flat to put weight there.  Both
#   failures have the same cause and the same fix.
#   THE MOVE.  TGT_CAL 0.97 -> 0.93, and - new this round - when the model's INTRINSIC spread
#   EXCEEDS the target, the published spread is pulled 75% of the way down to it by a
#   median-preserving power transform (SHRINK_FRAC), instead of simply publishing the larger
#   intrinsic spread as every previous round did.  The under-reaction is deliberate and
#   two-sided: 0.93 rather than the ~0.75 the record would license, and 0.75 rather than
#   1.00 of the gap, because under-coverage is the costlier error and because the series has
#   just turned up after four falling weeks, which is genuine extra uncertainty about
#   direction that the historical record does not contain.
TGT_SLOPE_C = (0.409 - 0.180)/21.0
TGT_SLOPE_D = (0.470 - 0.228)/21.0
TGT_CAL     = 0.93
SHRINK_FRAC = 0.75
TGT_LOGSD_C = [TGT_CAL*(0.180 + TGT_SLOPE_C*(d - 8)) for d in DFA]
TGT_LOGSD_D = [TGT_CAL*(0.228 + TGT_SLOPE_D*(d - 8)) for d in DFA]

def norm():  return random.gauss(0.0, 1.0)
def pois(lam):
    if lam <= 0: return 0
    if lam < 60:
        L = math.exp(-lam); k = 0; p = 1.0
        while True:
            p *= random.random(); k += 1
            if p <= L: return k-1
    return max(0, int(round(lam + math.sqrt(lam)*norm())))

# ---- central mechanism path (documented arithmetic; the shrink reference and the align target)
R_CENTRAL = [S_ITURI_M*G_ITURI**k + (1-S_ITURI_M-S_OTHER_M)*G_NKIVU**k + S_OTHER_M*G_OTHER**k
             for k in (1,2,3,4)]
CENTRAL_WK_C = [L0_CASES*(R**W_BLOC)*math.exp(PP_DRIFT[k]) for k, R in enumerate(R_CENTRAL)]
RHO_CENTRAL  = [DC_TARGET_M + (DC_NOW-DC_TARGET_M)*(DC_PHI_M**k) for k in (1,2,3,4)]
CENTRAL_WK_D = [c*r for c, r in zip(CENTRAL_WK_C, RHO_CENTRAL)]

def simulate(n, widen_c=(0,0,0,0), widen_d=(0,0,0,0),
             shrink_c=(1,1,1,1), shrink_d=(1,1,1,1),
             align_c=(1,1,1,1), align_d=(1,1,1,1)):
    """Four-pass design: pass 1 sets the CASE spread adjustment (widen OR shrink), pass 1b the
    DEATH one with the case adjustment already in place, pass 2 sets `align` (centre) with
    both in place, pass 3 is published.  Each path = (wk_cases[4], wk_deaths[4], new_c[4],
    new_d[4]); wk_* are DOW-corrected weekly-equivalent levels (an identity this round)."""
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
            lvl_c = base_c * mult_k * math.exp(widen_c[k-1]*wz_c)
            art = 1.0
            if random.random() < P_REPORT_SHOCK:
                art = (random.uniform(BACKLOG_LO, BACKLOG_HI) if random.random() < 0.5
                       else random.uniform(GAP_LO, GAP_HI))
            eff = art*(1.0+carry) if art != 1.0 else (1.0+carry)
            carry = -BORROW*(eff-1.0)
            lvl_c_rep = lvl_c*eff
            # MEDIAN-PRESERVING SPREAD SHRINK about the documented central mechanism path
            if shrink_c[k-1] != 1.0:
                ref = CENTRAL_WK_C[k-1]
                lvl_c_rep = ref*math.exp(shrink_c[k-1]*math.log(max(lvl_c_rep,1e-9)/ref))
            lvl_c_rep *= align_c[k-1]
            rho = dtar + (DC_NOW - dtar)*(dphi**k)
            rho = max(DC_FLOOR, min(DC_CEIL, rho*math.exp(DC_NOISE_SD*norm())))
            wz_d = math.sqrt(WIDEN_RHO)*zd_w + math.sqrt(1-WIDEN_RHO)*norm()
            lvl_d_rep = lvl_c_rep*rho*math.exp(widen_d[k-1]*wz_d)
            if shrink_d[k-1] != 1.0:
                refd = CENTRAL_WK_D[k-1]
                lvl_d_rep = refd*math.exp(shrink_d[k-1]*math.log(max(lvl_d_rep,1e-9)/refd))
            lvl_d_rep *= align_d[k-1]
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
def logsd(sv):
    return (math.log(max(qtl(sv,0.95),1e-9)) - math.log(max(qtl(sv,0.05),1e-9)))/3.28970725

# pass 1: raw spread -> CASE adjustment
pilot = simulate(N_PILOT)
widen_c, shrink_c = [], []
SD0_C = []
for k in range(4):
    sd_c = logsd(sorted(p[0][k] for p in pilot)); SD0_C.append(sd_c)
    if sd_c < TGT_LOGSD_C[k]:
        widen_c.append(math.sqrt(TGT_LOGSD_C[k]**2 - sd_c**2)); shrink_c.append(1.0)
    else:
        widen_c.append(0.0); shrink_c.append(1.0 - SHRINK_FRAC*(1.0 - TGT_LOGSD_C[k]/sd_c))
# pass 1b: with the case adjustment in place -> DEATH adjustment
pilot1b = simulate(N_PILOT, tuple(widen_c), (0,0,0,0), tuple(shrink_c))
widen_d, shrink_d = [], []
SD0_D = []
for k in range(4):
    sd_d = logsd(sorted(p[1][k] for p in pilot1b)); SD0_D.append(sd_d)
    if sd_d < TGT_LOGSD_D[k]:
        widen_d.append(math.sqrt(TGT_LOGSD_D[k]**2 - sd_d**2)); shrink_d.append(1.0)
    else:
        widen_d.append(0.0); shrink_d.append(1.0 - SHRINK_FRAC*(1.0 - TGT_LOGSD_D[k]/sd_d))
# pass 2: centre
pilot2 = simulate(N_PILOT2, tuple(widen_c), tuple(widen_d), tuple(shrink_c), tuple(shrink_d))
align_c, align_d = [], []
for k in range(4):
    wc = sorted(p[0][k] for p in pilot2); wd = sorted(p[1][k] for p in pilot2)
    align_c.append(CENTRAL_WK_C[k]/qtl(wc,0.5))
    align_d.append(CENTRAL_WK_D[k]/(qtl(wd,0.5)*align_c[k]))
# pass 3: published
paths = simulate(N_FULL, tuple(widen_c), tuple(widen_d), tuple(shrink_c), tuple(shrink_d),
                 tuple(align_c), tuple(align_d))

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
# REFRESHED on the ECDC 2026-11-26 provincial composition (reconciled to the repo above).
# Shares of the 517 new confirmed cases over 2026-11-17..11-24:
#     Nord-Kivu 49.5%  Ituri 44.3%  Haut-Uele 5.6%  all other provinces 0.6%
# against Ituri 50.9% / Nord-Kivu 39.0% / Haut-Uele 7.9% / other 2.2% in the previous window.
# Four weights move, each with a provincial reason:
#   Rwanda      0.155 -> 0.185: Nord-Kivu is now the LARGEST contributor (49.5%) and is
#     growing at ~+21%/week, reversing last round's -15%/week.  Rwanda is the only neighbour
#     whose exposure is dominated by Nord-Kivu + Sud-Kivu.  The weight is raised but stays
#     well below Uganda's because the active Nord-Kivu caseload is still the Beni/Butembo/
#     Mandima axis, ~250-350 km north of Goma-Rubavu, and the health-zone distribution inside
#     Nord-Kivu is not published (see "drivers I could not assess").
#   South Sudan 0.285 -> 0.255: Haut-Uele's share of current incidence FELL 7.9% -> 5.6% and
#     its absolute weekly-equivalent incidence fell ~29%; its health zones affected are
#     unchanged at 8 of 13.  The Dungu / Aru-Aba corridor argument stands, so the cut is
#     partial.
#   CAR         0.140 -> 0.120: Bas-Uele (13), Nord Ubangi (10) and Sud Ubangi (2) recorded
#     ZERO new confirmed cases in the 2026-11-17..11-24 window - the first window in which the
#     CAR-facing provinces are completely static.
#   Burundi     0.065 -> 0.062 and RoC 0.060 -> 0.055, Tanzania 0.035 -> 0.034: small
#     mechanical cuts as the "other" bloc's share of incidence fell 2.2% -> 0.6%.
# Uganda stays the 1.000 reference; note that Ituri + Nord-Kivu together are now 93.8% of all
# active incidence (against 89.9% last round), so Uganda's ABSOLUTE exposure rises even
# though its weight is unchanged.  Each weight keeps a ~0.02 floor for long-range mobility.
W_I = {"Uganda":1.000,"South Sudan":0.255,"Rwanda":0.185,"Central African Republic":0.120,
       "Republic of the Congo":0.055,"Burundi":0.062,"Tanzania":0.034,"Zambia":0.028,
       "Angola":0.022}
# posture: a forward multiplier for border measures on record.
#   Uganda 0.85 -> 0.88.  A small, deliberate decay of a stale input.  The 0.85 rests on
#     ECDC's 2026-11-09 statement that Uganda "maintains entry screening and temporary travel
#     bans to and from DRC".  THREE successive ECDC updates (11-16, 11-19, 11-26) are now
#     silent on Uganda travel measures while recording that Uganda's own outbreak has ENDED,
#     and the 2026-10-30 ministerial agreed to keep borders open.  Silence is not evidence of
#     removal, so the move is small; but an unrefreshed restriction assumption should decay.
#   South Sudan 1.08 HELD (tripartite DRC-Uganda-South Sudan border-surveillance programme
#     with IOM support at points of entry: stronger screening makes an importation MORE likely
#     to become a confirmed REPORTED case, which is exactly the event being forecast).
#   Rwanda 1.05 held; all others 1.00.
POSTURE = {c: 1.00 for c in NEIGHBOURS}
POSTURE["Uganda"] = 0.88; POSTURE["South Sudan"] = 1.08; POSTURE["Rwanda"] = 1.05
# q_i = P(at least one locally-acquired confirmed case | an importation).  UNCHANGED.  ECDC
# 2026-11-26 records Kenya (9 cases, 2 deaths) and Nigeria (1 case, 62 contacts) as closed
# chains, and Uganda's outbreak as ended; no neighbour event has occurred to re-estimate on.
Q_I = {"Uganda":0.22,"South Sudan":0.55,"Rwanda":0.26,"Central African Republic":0.55,
       "Republic of the Congo":0.47,"Burundi":0.45,"Tanzania":0.34,"Zambia":0.36,
       "Angola":0.38}
UG_EVENT_DAYS = 0
with open(ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv") as f:
    for r in csv.DictReader(f):
        if int(r["new_confirmed_cases"]) > 0:
            UG_EVENT_DAYS += 1; UG_LAST_EVENT = r["date"]
UG_EARLY_CASES = max(r["cases"] for r in rows
                     if r["cases"] is not None and str(r["date"]) <= UG_LAST_EVENT)
EARLY_DISCOUNT  = 0.03     # pre-screening regime down-weighted, not discarded
KENYA_TRANSIT_W = 0.5      # Kenya index case crossed from DRC VIA UGANDA -> half an event
NIGERIA_TRANSIT_W = 0.5    # Nigeria case of 2026-10-20 was a traveller FROM UGANDA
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
# Cases 0.615 -> 0.622, deaths 0.738 -> 0.740, dispersion 0.645 -> 0.630.
#   * CONTACT-TRACING FOLLOW-UP IS AT A SERIES HIGH: 85.1% of identified case contacts under
#     follow-up in the affected provinces (ECDC event update 2026-11-26, data to 2026-11-25),
#     against 81.6% (2026-11-19), 69.8% (2026-11-09), 84% (2026-11-03) and 83.4%
#     (WHO DON618, 2026-09-23).  Three of the last four readings are 81.6-85.1%, which makes
#     the 69.8% look like a one-off rather than a regime.  UP for both metrics.
#   * THE CONFIRMATION PIPELINE HAS UNBLOCKED: the suspect-isolation census fell from a weekly
#     mean of 1,950.7 to 1,180.0 while confirmations ROSE 454 -> 480, so confirmations per
#     isolation-day recovered 0.0332 -> 0.0581.  Mechanically this is mostly a DELAY signal
#     (section 8), but a pool that clears rather than stalls is also mildly favourable for
#     eventual ascertainment.  Small UP.
#   * COUNTERWEIGHTS, UNCHANGED AND UNRESOLVED: Africa CDC (2026-11-15) reports that more than
#     80% of new cases arise OUTSIDE known contact lists and more than 65% of deaths occur in
#     the community; only $1.3bn of $2.9bn pledged funding has been released and DRC health
#     workers have gone unpaid for months.  No newer figure exists for either, so neither is
#     relaxed.  ECDC repeats on 2026-11-26 that "it is likely that the outbreak in DRC is
#     larger than currently reported", with 69 of 178 health zones affected.
#   * THE CASE-VS-DEATH ASCERTAINMENT GAP NARROWS SLIGHTLY.  The reported weekly D/C (0.5208)
#     now sits only 0.0090 above the composition-implied 0.51179, against a gap of 0.0474 last
#     round.  A reported CFR close to what the provincial geography implies is weaker evidence
#     that cases are under-ascertained RELATIVE to deaths, so the death rate is raised by less
#     than the case rate and the implied ratio r_C/r_D rises 0.8333 -> 0.8405.
# DISPERSION NARROWED 0.645 -> 0.630: the contact-follow-up series has stabilised at
# 81.6% / 85.1% in the two most recent readings after the 69.8% excursion, so the level is
# better identified than it was.  The narrowing is small because no direct measurement of
# ascertainment (serosurvey, capture-recapture, onset-dated line list) exists at all.
R_CASES_MED  = 0.622      # median case reporting rate (ever reported / true)
R_LOGIT_SD   = 0.630
R_DEATHS_MED = 0.740
def expit(x): return 1.0/(1.0+math.exp(-x))
def logit(p): return math.log(p/(1-p))
DELTA_M, DELTA_SD = logit(R_DEATHS_MED)-logit(R_CASES_MED), 0.295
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
# 8. LATE REPORTING  (cohort = the 7 days ending current_week_ending = 2026-11-23..11-29)
# =====================================================================================
# For the first time the cohort week IS the anchor week: current_week_ending 2026-11-29 ==
# anchor_date, so the cohort days carry ages exactly 6..0 at the cutoff of the data.
# CASES.  Last round's slowing is PARTLY REVERSED: the live arm's weight goes 0.530 -> 0.545
# and its mean 8.6 -> 8.2 d; the retrospective tail 0.135 -> 0.125.  The signal that drove the
# slowing has reversed: the suspect-isolation census fell 39% in one week (weekly mean
# 1,950.7 -> 1,180.0) while confirmations ROSE from 454 to 480, so mean residence time in the
# suspect pool fell sharply and confirmations per isolation-day recovered 0.0332 -> 0.0581.
# That is the clearest available read that the backlog built up over 2026-11-09..11-22 has
# been WORKED THROUGH rather than abandoned - i.e. right-truncation that has already
# backfilled.  The reversal is only PARTIAL (0.545 against 0.555 two rounds ago, 8.2 d against
# 8.0 d) because the yield is still well below its October range of 0.064-0.083, and because
# Africa CDC's ">80% of new cases arise outside known contact lists" is unchanged - a case not
# found through contact tracing is found later, through care-seeking or at death.
CASE_MIX = [(0.545,  8.2,  4.6),  # live case-finding: onset -> alert -> sample -> sitrep
            (0.330, 12.6,  5.5),  # detection at or after death (0.492 die x ~0.65 community)
            (0.125, 45.0, 30.0)]  # retrospective case-finding / reconciliation
# DEATHS.  Essentially held, with one small move: the in-care component 0.305 -> 0.310,
# because the death share of resolutions rose 0.580 -> 0.643 while recoveries fell 173 -> 139,
# i.e. a larger share of this week's deaths occurred among patients already in the care
# pipeline.  The community component 0.640 -> 0.635 correspondingly; its mean is held at 5.8 d
# because Africa CDC's ">65% of deaths occur in the community" is unchanged.  The
# retrospective tail is held at 0.055.
DEATH_MIX = [(0.310,  2.0, 1.3),  # death in care of an already-confirmed case
             (0.635,  5.8, 3.4),  # community death needing post-mortem confirmation
             (0.055, 35.0, 25.0)] # retrospective reconciliation
SHARED_LOGSD, COMP_LOGSD, DIR_CONC = 0.22, 0.12, 50.0
# N_SCEN reduced 120,000 -> 60,000 purely for runtime; the Monte-Carlo sd of the 5th/95th
# percentile of a fraction at n = 60,000 is under 0.002, far below the reported precision.
N_SCEN = 60000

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
    for i in range(0, len(unrep), 499):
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
TAG = "2026-12-01"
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
print(f"ghat on Sat-ending alignment: cases {GH_C_ALT:.5f} deaths {GH_D_ALT:.5f} "
      f"(branch cut ln ghat <= {BRANCH_CUT:.6f}, ghat <= {math.exp(BRANCH_CUT):.5f})")
print(f"Rt proxy (GI 15.4 d): cases {GH_C**(15.4/7):.4f}  deaths {GH_D**(15.4/7):.4f}")
print(f"weekly levels cases  {[round(x,1) for x in WK_C]}")
print(f"weekly levels deaths {[round(x,1) for x in WK_D]}")
print(f"peak week {PEAK_WE}")
print(f"post-peak blend bias cases  {['%+.5f'%b for b in PP_BIAS_C]}  deaths {['%+.5f'%b for b in PP_BIAS_D]}")
print(f"PP_DRIFT (x{POSTPEAK_SHRINK}) {['%+.5f'%x for x in PP_DRIFT]}  exp {['%.5f'%math.exp(x) for x in PP_DRIFT]}")
print(f"prov windows: A {WIN_A} exposure {EXP_A:.4f} wk-equiv {[round(WKQ_A[k],2) for k in 'INO']}")
print(f"              B {WIN_B} exposure {EXP_B:.4f} wk-equiv {[round(WKQ_B[k],2) for k in 'INO']}  SEP_WK {SEP_WK:.4f}")
print(f"measured bloc ratios I={MEAS_G['I']:.4f} N={MEAS_G['N']:.4f} O={MEAS_G['O']:.4f}")
print(f"unshrunk share-weighted national implied growth = "
      f"{S_ITURI_M*MEAS_G['I'] + (1-S_ITURI_M-S_OTHER_M)*MEAS_G['N'] + S_OTHER_M*MEAS_G['O']:.5f}")
print(f"bloc attractors  Ituri {G_ITURI:.5f}  N-Kivu {G_NKIVU:.5f}  other {G_OTHER:.5f}  (W_BLOC={W_BLOC})")
print(f"bloc shares I={S_ITURI_M:.4f} N={1-S_ITURI_M-S_OTHER_M:.4f} O={S_OTHER_M:.4f}")
print(f"R_central {[round(x,6) for x in R_CENTRAL]}  R^W {[round(x**W_BLOC,6) for x in R_CENTRAL]}")
print(f"central weekly-equiv cases  {[round(x,2) for x in CENTRAL_WK_C]}")
print(f"rho central {[round(x,5) for x in RHO_CENTRAL]}")
print(f"central weekly-equiv deaths {[round(x,2) for x in CENTRAL_WK_D]}")
print(f"central NEW cases  {[round(CENTRAL_WK_C[k]*EXPC[k]/7,1) for k in range(4)]}")
print(f"central NEW deaths {[round(CENTRAL_WK_D[k]*EXPD[k]/7,1) for k in range(4)]}")
print(f"week-on-week log-change sd: cases {WOW_SD_C:.4f} deaths {WOW_SD_D:.4f}  -> OBS_LOGSD cases {OBS_LOGSD_C:.4f} deaths {OBS_LOGSD_D:.4f}")
print(f"target log-sd cases  {['%.4f'%x for x in TGT_LOGSD_C]}  intrinsic {['%.4f'%x for x in SD0_C]}")
print(f"target log-sd deaths {['%.4f'%x for x in TGT_LOGSD_D]}  intrinsic {['%.4f'%x for x in SD0_D]}")
print(f"widen_c {['%.4f'%x for x in widen_c]}  shrink_c {['%.4f'%x for x in shrink_c]}")
print(f"widen_d {['%.4f'%x for x in widen_d]}  shrink_d {['%.4f'%x for x in shrink_d]}")
print(f"align_c {['%.4f'%x for x in align_c]}  align_d {['%.4f'%x for x in align_d]}")
for k in range(4):
    wc = sorted(p[0][k] for p in paths); wd = sorted(p[1][k] for p in paths)
    print(f"  +{k+1} published log-sd  cases {logsd(wc):.4f}  deaths {logsd(wd):.4f}")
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
