#!/usr/bin/env python3
"""
2026 Bundibugyo virus disease outbreak - DR Congo
COMBINED forecast set for forecast_date 2026-12-08 (information cutoff 2026-12-08T01:00Z).

Produces, on ONE shared frame, all five deliverables:
  forecasts/all/numbers/2026-12-08_full.csv               (16 rows)
  forecasts/all/turning_points/2026-12-08_full.csv        (40 rows)
  forecasts/all/spread/2026-12-08_full.csv                (80 rows)
  forecasts/all/underreporting/2026-12-08_full.csv        ( 6 rows)
  forecasts/all/future_underreporting/2026-12-08_full.csv (18 rows)

EVERY current-outbreak NATIONAL count is read from data/processed/DRC_numerical_data_daily.csv
(Uganda's 2026 cases from data/processed/uganda/).  The ONE web-sourced current-outbreak
input is the PROVINCIAL split of the national increments, CARRIED UNCHANGED from the in-repo
reasoning/2026-12-01_all-forecast-full.md (ECDC event update 2026-11-26, data to 2026-11-25);
no new current-outbreak data was fetched this round, so that composition is now ELEVEN DAYS
STALE and W_BLOC is cut accordingly.

THE ANCHOR IS A SATURDAY this round (2026-12-05).  Consequences, all handled in code:
  * every weekly estimator, the g-hat series and the post-peak origin set are aligned to
    SATURDAY-ending weeks, derived from ANCHOR_DATE;
  * days_from_anchor is 8/15/22/29, so the +1 block is EIGHT days (2026-12-06..12-13) and
    contains TWO Sundays.  Sunday is a below-average reporting day for both metrics, so the
    +1 exposure is 1.1405 weeks for cases and 1.1237 for deaths, NOT 8/7 = 1.1429.  The DOW
    correction is therefore live this round (last round it was an identity);
  * the current Mon-Sun week (2026-11-30..12-06) is one day short of the data, so the level
    read is split across two weekly grids.  The sensitivity of every headline number to the
    choice of weekly grid is computed and reported (see the TRACE block).

Every judgment call is a NAMED, documented parameter below.  Pure stdlib (no numpy).

Run: python3 -I reasoning/code/all_forecast_full_2026-12-08.py
"""
import csv, math, random, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261208
random.seed(SEED)

# =====================================================================================
# 0. SHARED FRAME  (identical in every CSV that carries the field)
# =====================================================================================
FORECAST_DATE = dt.date(2026, 12, 8)           # pipeline runtime contract (a Tuesday)
CUTOFF        = dt.date(2026, 12, 8)           # information cutoff 2026-12-08T01:00Z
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
ANCHOR_DATE   = obs[-1]["date"]                        # 2026-12-05 (SATURDAY)
ANCHOR_CASES  = obs[-1]["cases"]                       # 12758
ANCHOR_DEATHS = obs[-1]["deaths"]                      # 6332
ANCHOR_REC    = obs[-1]["rec"]                         # 3596
ANCHOR_ISO    = obs[-1]["iso"]                         # 1019

def daily(metric):
    """Daily increments; an observed cumulative pair spanning a gap is a BLOCK total,
    allocated evenly across the gap days (no trend fill).  At this cutoff 2026-10-07/08 are
    blank for both metrics and the 2026-11-02 row is absent entirely.  Every Saturday-ending
    weekly total used below is a difference of two OBSERVED cumulative values (12-05, 11-28,
    11-21, 11-14, 11-07, 10-31, 10-24, 10-17, 10-10 are all present), so no weekly estimator
    depends on this allocation."""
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
# Carried unchanged since 2026-11-03.  LIVE AGAIN THIS ROUND: the +1 block is 8 days and
# contains two Sundays, and Sunday is the weakest reporting day for deaths (0.866) and a
# below-average one for cases (0.984).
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
HOR = sundays_after(FORECAST_DATE, 4)                     # 12-13, 12-20, 12-27, 01-03
DFA = [(h - ANCHOR_DATE).days for h in HOR]               # 8, 15, 22, 29
CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday()+1) % 7)  # 2026-12-06
BLOCK_LO = [ANCHOR_DATE + dt.timedelta(days=1)] + [h + dt.timedelta(days=1) for h in HOR[:-1]]
EXPC = [expo(MC, lo, h) for lo, h in zip(BLOCK_LO, HOR)]  # 7.9837, 7, 7, 7
EXPD = [expo(MD, lo, h) for lo, h in zip(BLOCK_LO, HOR)]  # 7.8656, 7, 7, 7

# =====================================================================================
# 2. LEVEL READ AT THE ANCHOR  (named estimators + named weights)
# =====================================================================================
COHORT_LO  = ANCHOR_DATE - dt.timedelta(days=ANCHOR_DATE.weekday())          # Mon of anchor week
MONSUN_HI  = ANCHOR_DATE - dt.timedelta(days=(ANCHOR_DATE.weekday()+1) % 7)  # 2026-11-29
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
    EST[name]["cohort"] = wk_equiv(dmap, mult, COHORT_LO, ANCHOR_DATE)   # Mon 11-30..Sat 12-05
    EST[name]["monsun"] = blk(dmap, MONSUN_LO, MONSUN_HI)                # last complete Mon-Sun

# ---- JUDGMENT CALL: estimator weights -----------------------------------------------
# HELD at 0.60/0.13/0.10/0.17.  The blend backtest over every daily post-peak origin
# (all_forecast_evidence_2026-12-08.py section 4) reproduces the SAME ordering for a SIXTH
# consecutive round - m7-heavier blends have smaller |bias| at every horizon for both metrics
# (cases k=1: 0.50-blend -0.0352, 0.55 -0.0341, 0.60 -0.0329, 0.70 -0.0311, m7-only -0.0229)
# while m7-only still has the LARGEST k=1 RMS (0.1273 against 0.1210).  The weights are NOT
# moved further toward m7 this round for a specific reason: m7 is now the LOWEST of the four
# estimators (440 against prev7 497) and a one-day shift of the weekly grid moves it from 414
# (Fri-ending) to 480 (Sun-ending).  Beesley, Osthus & Del Valle (PLoS Comput Biol 18(6)
# e1010115, 2022) make exactly this point for delayed reporting - where correction is not
# feasible, down-weight or exclude the most recent data and run sensitivity analyses - which
# is what the blend plus the seven-alignment sweep in the TRACE block does.
LEVEL_W = dict(m7=0.60, prev7=0.13, m14=0.10, m28=0.17)
L0 = {m: sum(LEVEL_W[k]*EST[m][k] for k in LEVEL_W) for m in ("cases", "deaths")}
L0_CASES        = L0["cases"]          # 453.575
L0_DEATHS_BLEND = L0["deaths"]         # 266.5625
DC_NOW = L0_DEATHS_BLEND / L0_CASES    # 0.58769  - a SERIES HIGH, see section 3b
L0_DEATHS = L0_CASES * DC_NOW          # == L0_DEATHS_BLEND, by construction

# =====================================================================================
# 3. CURRENT GROWTH  g-hat  (seven estimators per metric, each from its OWN series)
# =====================================================================================
def week_levels(dmap, n, end=None):
    end = end or ANCHOR_DATE
    return [blk(dmap, end-dt.timedelta(days=7*i+6), end-dt.timedelta(days=7*i))
            for i in range(n-1, -1, -1)]
# PEAK WEEK, DERIVED FROM A RULE, not a week count.  Every previous round used "the argmax of
# the last 16 anchor-aligned weeks"; the 16 was chosen so the window excludes the week holding
# the 2026-07-22 bulk reconciliation (+369 confirmed cases in one day), a register event and
# not an epidemic peak.  With a SATURDAY anchor a 16-week window starts 2026-08-22 and would
# also exclude the real mid-August peak, which would silently move PEAK_WE to 2026-09-12 and
# corrupt both the postpeak g-hat estimator and the post-peak bias.  The count is therefore
# replaced by the rule it stood for: every anchor-aligned week whose START is after the bulk
# day.  That gives 19 weeks and PEAK_WE = 2026-08-15 (cases 651, deaths 365) - the Saturday
# analogue of the 2026-08-16 Mon-Sun peak week used by every previous round.
BULK_DAY = dt.date(2026, 7, 22)
_WK = []
_i = 0
while True:
    _e = ANCHOR_DATE - dt.timedelta(days=7*_i); _s = _e - dt.timedelta(days=6)
    if _s <= BULK_DAY: break
    _WK.append((_e, blk(DC, _s, _e))); _i += 1
PEAK_WE = max(_WK, key=lambda t: t[1])[0]       # 2026-08-15 (Saturday)

def ghat(dmap, end=None):
    end = end or ANCHOR_DATE
    w = week_levels(dmap, 9, end)
    if min(w) <= 0: return None, None, w
    peak = blk(dmap, PEAK_WE-dt.timedelta(days=6), PEAK_WE)
    nwk  = (end - PEAK_WE).days/7
    if nwk <= 0 or peak <= 0: return None, None, w
    e = {}
    e["r7_7"]  = w[-1]/w[-2]
    e["w2"]    = ((w[-1]+w[-2])/(w[-3]+w[-4]))**0.5
    e["w3"]    = ((w[-1]+w[-2]+w[-3])/(w[-4]+w[-5]+w[-6]))**(1/3)
    e["w4"]    = ((w[-1]+w[-2]+w[-3]+w[-4])/(w[-5]+w[-6]+w[-7]+w[-8]))**0.25
    e["postpeak"] = (w[-1]/peak)**(1/nwk)
    for tag, k in (("reg4", 4), ("reg6", 6)):
        ys = [math.log(v) for v in w[-k:]]; xs = list(range(k))
        mx = sum(xs)/k; my = sum(ys)/k
        sxx = sum((x-mx)**2 for x in xs); sxy = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
        e[tag] = math.exp(sxy/sxx)
    return sum(e.values())/len(e), e, w
GH_C, EST_C, WK_C = ghat(DC)          # 0.97838  (-2.16%/week) - 2 of 7 estimators above 1
GH_D, EST_D, WK_D = ghat(DD)          # 1.03101  (+3.10%/week) - 6 of 7 estimators above 1
# ALIGNMENT ROBUSTNESS, computed over ALL SEVEN weekly grids (TRACE block).  Cases: ghat spans
# 0.96336 (Fri-ending) to 1.00488 (Sun-ending) - EVERY alignment is below the branch cut of
# 1.00811, so the CASE branch is robust.  Deaths: ghat spans 1.00557 (Sun) to 1.04120 (Thu) -
# six of seven alignments are ABOVE the cut, so the DEATH metric takes branch B, with the
# Sunday grid the single exception.  This is the first round in which the two metrics take
# DIFFERENT branches, and it is a direct consequence of their genuine divergence.
ALIGN_SWEEP = {}
for _off in range(7):
    _end = ANCHOR_DATE - dt.timedelta(days=_off)
    _gc = ghat(DC, _end); _gd = ghat(DD, _end)
    ALIGN_SWEEP[_end] = (_gc[0], _gd[0], _gc[2][-1], _gd[2][-1])

# =====================================================================================
# 3b. POST-PEAK PHASE DRIFT  (derived, not typed) - THE METHOD CHANGE OF THIS ROUND
# =====================================================================================
# alpha = 0 RETAINED for a SIXTH round: the measured ghat is NEVER used as a forward rate, only
# as the turning-point reference regime.  The phase-split regression
# (all_forecast_evidence_2026-12-08.py section 8) is now much stronger than in any previous
# round - slope -2.181 with R2 = 0.333 at k=1 for cases (n=105 post-peak daily origins), still
# -0.528/R2 0.279 at k=4 - and it says that in THIS series a weak growth read has been followed
# by a REBOUND and a strong one by a fall.  ghat_cases = 0.97838 now sits in the DECLINE bin
# (ghat < 0.98), whose realised forward growth has been 1.0543/wk at k=1, 1.0385 at k=2,
# 1.0159 at k=3 and 0.9992 at k=4.  Extrapolating ghat would therefore be wrong twice over.
#
# WHAT IS NEW.  Previous rounds applied the UNCONDITIONAL post-peak bias of the level blend.
# This round that unconditional figure and the phase evidence point in OPPOSITE directions, so
# the conditional version of the same statistic is measured: the post-peak blend bias
# RESTRICTED TO ORIGINS IN THE SAME PHASE BIN as today's read (section 12 of the evidence
# script).  For cases in the decline bin it is +0.00467 / +0.03309 / +0.00252 / -0.05122
# (n = 41/39/36/33) - essentially ZERO out to k=3 - against an unconditional
# -0.03117 / -0.04434 / -0.05875 / -0.07888 (n = 16/15/14/13 anchor-weekday origins).
# The two are blended at W_COND = 0.50, NOT 1.00, because the bin membership is itself
# marginal: ghat_cases = 0.97838 is only 0.17% below the 0.98 bin edge and the Thu-ending grid
# puts it at 0.98042, inside the FLAT bin.  The blended bias is then smoothed to a drift that
# is LINEAR IN k (least squares through the origin), because a drift should compound and
# because the raw k=2 conditional figure (+0.033) is visibly noisy; and finally halved by
# POSTPEAK_SHRINK, held at 0.50 for hindsight selection on "post-peak".
POSTPEAK_SHRINK = 0.50
W_COND          = 0.50     # weight on the phase-conditional bias vs the unconditional one
PHASE_DEC_HI    = 0.98     # decline-bin upper edge (unchanged from every previous round)
PHASE_GRW_LO    = 1.02
def postpeak_bias(dmap):
    """UNCONDITIONAL: origins on the anchor's weekday only, so the weekly grid is identical."""
    out = []
    for k in (1,2,3,4):
        errs = []; o = PEAK_WE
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
def postpeak_bias_binned(dmap, want):
    """CONDITIONAL on the ghat phase bin at the origin; all daily post-peak origins."""
    out = []; ns = []
    for k in (1,2,3,4):
        errs = []; o = PEAK_WE
        while o <= ANCHOR_DATE:
            hi = o + dt.timedelta(days=7*k)
            if o - dt.timedelta(days=27) >= FIRST_DAY and hi <= ANCHOR_DATE:
                g_, _, w_ = ghat(dmap, o)
                if g_ and w_ and min(w_) > 0:
                    b = "dec" if g_ < PHASE_DEC_HI else ("flat" if g_ <= PHASE_GRW_LO else "grow")
                    if b == want:
                        e = estimators(dmap, o); L = sum(LEVEL_W[t]*e[t] for t in LEVEL_W)
                        real = blk(dmap, hi-dt.timedelta(days=6), hi)
                        if L > 0 and real > 0: errs.append(math.log(real/L))
            o += dt.timedelta(days=1)
        out.append(sum(errs)/len(errs) if errs else 0.0); ns.append(len(errs))
    return out, ns
PP_BIAS_C   = postpeak_bias(DC)
PP_BIAS_D   = postpeak_bias(DD)
BIN_C = "dec" if GH_C < PHASE_DEC_HI else ("flat" if GH_C <= PHASE_GRW_LO else "grow")
BIN_D = "dec" if GH_D < PHASE_DEC_HI else ("flat" if GH_D <= PHASE_GRW_LO else "grow")
PP_COND_C, PP_COND_N = postpeak_bias_binned(DC, BIN_C)
PP_COND_D, PP_COND_ND = postpeak_bias_binned(DD, BIN_D)
PP_BLEND = [W_COND*c + (1.0 - W_COND)*u for c, u in zip(PP_COND_C, PP_BIAS_C)]
# smooth to a drift linear in k (least squares through the origin)
_beta = sum((k+1)*PP_BLEND[k] for k in range(4)) / sum((k+1)**2 for k in range(4))
PP_DRIFT = [POSTPEAK_SHRINK*_beta*(k+1) for k in range(4)]

# =====================================================================================
# 4. NUMBERS  -- predictive simulation
# =====================================================================================
N_PILOT, N_PILOT2, N_FULL = 30000, 50000, 120000
# LEVEL_LOGSD RAISED 0.070 -> 0.085.  The four estimators are m7 440, prev7 497, m14 468.5,
# m28 459.5 - a span of 12.2%, against 5.7% last round and the WIDEST on record.  Worse, the
# trailing-week level itself depends on the weekly grid: 414 (Fri-ending), 440 (Sat, adopted),
# 441 (Thu), 461 (Wed), 463 (Tue), 471 (Mon), 480 (Sun) - a 15.9% span, because the anchor is
# a Saturday and the current Mon-Sun week is one day short.  Both are genuine level
# uncertainty and neither existed last round.  The raise is deliberately smaller than the
# spread would license because the published width is governed by the calibration target
# below, not by the intrinsic spread.
LEVEL_LOGSD   = 0.085

# ---- bloc structure --------------------------------------------------------------------
# PROVINCIAL COMPOSITION, CARRIED UNCHANGED and NOT REFRESHED.  Source: ECDC "Ebola disease
# caused by Bundibugyo virus - multi-country" event update 2026-11-26 (data to 2026-11-25),
# as recorded in the in-repo reasoning/2026-12-01_all-forecast-full.md section 3.5, where its
# eight provincial cumulative case figures were reconciled to the repo's 2026-11-24 row
# (12,021) and its eight death figures to 5,904, BOTH TO THE UNIT.  No current-outbreak data
# was fetched this round, so the composition is now ELEVEN DAYS STALE relative to the anchor.
#   Increments 2026-11-08..11-16 (9 d): Ituri +297, Nord-Kivu +228, other +59 = 584
#   Increments 2026-11-17..11-24 (8 d): Ituri +229, Nord-Kivu +256, other +32 = 517
PROV_A = dict(I=297.0, N=228.0, O=59.0)
PROV_B = dict(I=229.0, N=256.0, O=32.0)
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
SEP_WK = (_win_centroid(WIN_B) - _win_centroid(WIN_A))/7.0
WKQ_A = {k: PROV_A[k]/EXP_A for k in PROV_A}
WKQ_B = {k: PROV_B[k]/EXP_B for k in PROV_B}
MEAS_G = {k: (WKQ_B[k]/WKQ_A[k])**(1.0/SEP_WK) for k in PROV_A}
S_ITURI_M, S_ITURI_SD = PROV_B["I"]/sum(PROV_B.values()), 0.040   # 0.4429
S_OTHER_M, S_OTHER_SD = PROV_B["O"]/sum(PROV_B.values()), 0.018   # 0.0619
# W_BLOC CUT 0.12 -> 0.08.  Two reasons, both specific to this round:
#   (i) THE INPUT IS UNCHANGED.  No provincial update was fetched, so the mechanism carries
#       literally no new information about the eleven days since 2026-11-25; its share-weighted
#       national implied growth is the same +2.8%/week it implied last round.
#   (ii) IT DISAGREES IN SIGN AGAIN.  The national series has moved to -2.2%/week.  The
#       mechanism has now read +0.5%, -8.7%, +1.9%, +2.8%, +2.8% against a national series that
#       read +0.7%, +1.8%, -2.7%, +0.5%, -2.2%: agreeing in sign in two of five rounds.  Last
#       round the weight was HELD at 0.12 explicitly because the mechanism agreed in sign; the
#       symmetric decision now that it does not, and is stale as well, is to cut it.
#   It is not cut to zero because the composition is the only provincial information that
#   exists and it still drives the spillover corridor weights, which must stay consistent.
SHRINK_MAIN  = 0.20
SHRINK_OTHER = 0.10
G_ITURI = 1.0 + SHRINK_MAIN *(MEAS_G["I"]-1.0)
G_NKIVU = 1.0 + SHRINK_MAIN *(MEAS_G["N"]-1.0)
G_OTHER = 1.0 + SHRINK_OTHER*(MEAS_G["O"]-1.0)
G_ITURI_SD, G_NKIVU_SD, G_OTHER_SD = 0.085, 0.105, 0.170
AR_MEMORY   = 0.72
W_BLOC      = 0.08
SHOCK_UP    = dict(I=0.09, N=0.09, O=0.10)
SHOCK_DN    = dict(I=0.09, N=0.09, O=0.10)
SHOCK_UP_M, SHOCK_UP_S = 0.28, 0.14
SHOCK_DN_M, SHOCK_DN_S = 0.25, 0.12
STRUCT_STEP = 0.100
# P_REPORT_SHOCK HELD at 0.14.  The suspect-isolation census has gone on draining (weekly mean
# 1,312.9 -> 1,148.4; the 2026-12-05 value of 1,019 is the lowest since early October) while
# confirmations per isolation-day are flat at 0.0541 -> 0.0547, so the pipeline is stable -
# which argues for a cut.  Against that: the anchor week recorded 466 RESOLUTIONS (deaths plus
# recoveries), the highest of the outbreak, with recoveries at a record 190, at the same time
# as confirmations FELL 11% and reported deaths ROSE 12%.  A week in which throughput jumps
# and the two metrics move in opposite directions is exactly the administrative lumpiness this
# mixture prices.  The publication lag is also three days this round against two last round.
# The two considerations cancel; held.
P_REPORT_SHOCK = 0.14
BACKLOG_LO, BACKLOG_HI = 1.12, 1.50
GAP_LO, GAP_HI         = 0.68, 0.92
BORROW = 0.45
# OBSERVATION / REPORTING NOISE - DERIVED FROM THE SERIES (method unchanged from last round).
OBS_SHARE   = 0.70
OBS_FLOOR_C = 0.020
OBS_FLOOR_D = 0.030
def _wow_sd(dmap, n=10):
    w = week_levels(dmap, n + 1)
    d = [math.log(w[i+1]/w[i]) for i in range(len(w)-1)]
    mu = sum(d)/len(d)
    return math.sqrt(sum((x-mu)**2 for x in d)/(len(d)-1))
WOW_SD_C, WOW_SD_D = _wow_sd(DC), _wow_sd(DD)
OBS_LOGSD_C = max(OBS_FLOOR_C, math.sqrt(max(0.0, OBS_SHARE*WOW_SD_C**2/2.0 - 1.0/L0_CASES)))
OBS_LOGSD_D = max(OBS_FLOOR_D, math.sqrt(max(0.0, OBS_SHARE*WOW_SD_D**2/2.0 - 1.0/L0_DEATHS)))
WIDEN_RHO = 0.60

# ---- deaths: cases x a mean-reverting reported death-to-case ratio ---------------------
# THE CENTRAL JUDGMENT OF THIS ROUND.  The anchor week's reported D/C is 276/440 = 0.62727 -
# a SERIES HIGH by a wide margin (previous high 0.5734) - and the blended DC_NOW is 0.58769
# against 0.52187 last round.  Three readings of that:
#   (a) TIMING / THROUGHPUT ARTIFACT (the adopted reading, mostly).  The same week recorded
#       466 resolutions and 190 recoveries, both outbreak records, while the isolation census
#       fell to 1,019.  A week in which the care pipeline discharges an unusual number of
#       patients records an unusual number of DEATHS without any change in severity, while
#       new confirmations fall.  Goldwasser, Hu, Bilinski, McDonald & Tibshirani (medRxiv
#       2024.12.27.24319518) show that exactly this family of RATIO estimators of severity
#       carries large and predictable statistical bias, worst when the inputs are moving -
#       which is the situation here.
#   (b) LAG ARTIFACT.  Deaths lag cases by ~9.3 d = 1.329 weeks, so with the case curve now
#       falling at ghat = 0.97838 the contemporaneous ratio OVERSTATES the cohort CFR by
#       ghat^-1.329: the lag-corrected value is 0.58769 x 0.97838^1.329 = 0.57086.  Note this
#       correction now runs the OTHER way from last round, when the case curve was rising.
#   (c) GENUINE COMPOSITION.  The carried provincial composition implies
#       0.44294x0.47211 + 0.49516x0.55926 + 0.05609x0.42781 + 0.00580x0.30216 = 0.51179, and
#       Nord-Kivu (the highest-CFR bloc, WHO DON618) was still gaining share at the last
#       measurement.  This supports a target slightly ABOVE the backward-looking cluster, but
#       nowhere near 0.588.
#   The backward-looking cluster is tight and has itself risen: AR(1) on the 14 anchor-aligned
#   ln(D/C) gives beta = -0.2261 (MORE anti-persistent than last round's -0.1466) with a long
#   run of 0.50989; the 12-week mean is 0.51464 and the 12-week ratio-of-sums 0.51403.
# ADOPTED: dc_target 0.513 -> 0.518 (a small move toward the composition-implied 0.51179 and
# the risen 12-week mean, NOT toward the anchor week); dc_target sd 0.032 -> 0.042 because the
# gap between the current ratio and every backward-looking estimate is now 0.07, not 0.01;
# phi 0.45 -> 0.38 because the AR(1) is measurably MORE anti-persistent than last round and
# because an excursion read as an artifact should decay faster than one read as a level shift;
# DC_NOISE_SD 0.055 -> 0.060 for the same excursion.
DC_TARGET_M, DC_TARGET_SD = 0.518, 0.042
DC_PHI_M,   DC_PHI_SD     = 0.38, 0.25
DC_FLOOR,   DC_CEIL       = 0.25, 0.85
DC_NOISE_SD               = 0.060
# ---- bulk administrative revision of the cumulative DEATH count ------------------------
# HELD.  No bulk revision since the documented +314 Ituri harmonisation of 2026-10-31, but
# that event still sets the magnitude band, and ECDC's standing "under continuous review and
# harmonisation" language has not been withdrawn.
P_DEATH_REVISION   = 0.05
DEATH_REV_LO, DEATH_REV_HI = 50.0, 320.0
# ---- interval-width calibration targets (predictive log-sd of weekly-equivalent `new`) --
# The targets remain a LINEAR function of days_from_anchor (the 2026-11-24 round's intercept
# and slope), evaluated at THIS round's dfa 8/15/22/29, times a calibration factor that is now
# METRIC-SPECIFIC for the first time.
#   THE RECORD (all_forecast_evidence_2026-12-08.py section 10), 18 fully-observed rounds plus
#   the 2026-12-01 round scored on 6 of its 7 +1 days with a DOW rescale:
#       cases  mean log err -0.0053  RMS(z) 0.732  cover 17/18 ; last 5 RMS(z) 0.313
#       deaths mean log err -0.0065  RMS(z) 0.703  cover 18/18 ; last 5 RMS(z) 0.341
#       2026-12-01 partial: cases z -0.12 (regime continued_trend, the round's MODAL call,
#       first time in four rounds the realised regime was ranked first); deaths z +0.85
#       (regime reacceleration, ranked third).
#   CASES: TGT_CAL_C HELD at 0.93.  The case side is still clearly over-dispersed (last five
#   RMS(z) 0.309 including the partial) and the record would license ~0.75.  It is NOT cut
#   further because the weekly-grid sensitivity described above is genuine new uncertainty
#   that the historical record does not contain: the alignment fragility is the reason the
#   factor is held rather than a reason to raise it.
#   DEATHS: TGT_CAL_D RAISED 0.93 -> 1.00, i.e. the deaths band returns to the uncalibrated
#   linear target.  Three reasons: (i) the realised 2026-12-01 deaths z of +0.85 is the
#   largest since 2026-10-20 and lifts the last-five deaths RMS(z) from 0.341 to 0.495;
#   (ii) the deaths metric has flipped to a GROWTH read and to branch B while cases stayed on
#   a declining read and branch A - the two metrics now disagree about direction, which has
#   not happened before; (iii) the reported D/C is 0.07 above every backward-looking estimate
#   of it, and whether that is artifact or level is a genuinely open two-sided question.
TGT_SLOPE_C = (0.409 - 0.180)/21.0
TGT_SLOPE_D = (0.470 - 0.228)/21.0
TGT_CAL_C   = 0.93
TGT_CAL_D   = 1.00
SHRINK_FRAC = 0.75
TGT_LOGSD_C = [TGT_CAL_C*(0.180 + TGT_SLOPE_C*(d - 8)) for d in DFA]
TGT_LOGSD_D = [TGT_CAL_D*(0.228 + TGT_SLOPE_D*(d - 8)) for d in DFA]

def norm():  return random.gauss(0.0, 1.0)
def pois(lam):
    if lam <= 0: return 0
    if lam < 60:
        L = math.exp(-lam); k = 0; p = 1.0
        while True:
            p *= random.random(); k += 1
            if p <= L: return k-1
    return max(0, int(round(lam + math.sqrt(lam)*norm())))

# ---- central mechanism path (documented arithmetic; the shrink reference and align target)
R_CENTRAL = [S_ITURI_M*G_ITURI**k + (1-S_ITURI_M-S_OTHER_M)*G_NKIVU**k + S_OTHER_M*G_OTHER**k
             for k in (1,2,3,4)]
CENTRAL_WK_C = [L0_CASES*(R**W_BLOC)*math.exp(PP_DRIFT[k]) for k, R in enumerate(R_CENTRAL)]
RHO_CENTRAL  = [DC_TARGET_M + (DC_NOW-DC_TARGET_M)*(DC_PHI_M**k) for k in (1,2,3,4)]
CENTRAL_WK_D = [c*r for c, r in zip(CENTRAL_WK_C, RHO_CENTRAL)]

def simulate(n, widen_c=(0,0,0,0), widen_d=(0,0,0,0),
             shrink_c=(1,1,1,1), shrink_d=(1,1,1,1),
             align_c=(1,1,1,1), align_d=(1,1,1,1)):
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

pilot = simulate(N_PILOT)
widen_c, shrink_c, SD0_C = [], [], []
for k in range(4):
    sd_c = logsd(sorted(p[0][k] for p in pilot)); SD0_C.append(sd_c)
    if sd_c < TGT_LOGSD_C[k]:
        widen_c.append(math.sqrt(TGT_LOGSD_C[k]**2 - sd_c**2)); shrink_c.append(1.0)
    else:
        widen_c.append(0.0); shrink_c.append(1.0 - SHRINK_FRAC*(1.0 - TGT_LOGSD_C[k]/sd_c))
pilot1b = simulate(N_PILOT, tuple(widen_c), (0,0,0,0), tuple(shrink_c))
widen_d, shrink_d, SD0_D = [], [], []
for k in range(4):
    sd_d = logsd(sorted(p[1][k] for p in pilot1b)); SD0_D.append(sd_d)
    if sd_d < TGT_LOGSD_D[k]:
        widen_d.append(math.sqrt(TGT_LOGSD_D[k]**2 - sd_d**2)); shrink_d.append(1.0)
    else:
        widen_d.append(0.0); shrink_d.append(1.0 - SHRINK_FRAC*(1.0 - TGT_LOGSD_D[k]/sd_d))
pilot2 = simulate(N_PILOT2, tuple(widen_c), tuple(widen_d), tuple(shrink_c), tuple(shrink_d))
align_c, align_d = [], []
for k in range(4):
    wc = sorted(p[0][k] for p in pilot2); wd = sorted(p[1][k] for p in pilot2)
    align_c.append(CENTRAL_WK_C[k]/qtl(wc,0.5))
    align_d.append(CENTRAL_WK_D[k]/(qtl(wd,0.5)*align_c[k]))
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
TREND_TOL   = 0.040
BRANCH_CUT  = (PLATEAU_P - TREND_TOL)/4.0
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
# Corridor weights HELD at last round's values, every one of them.  They rest on the ECDC
# 2026-11-26 provincial composition (shares Nord-Kivu 49.5% / Ituri 44.3% / Haut-Uele 5.6% /
# other 0.6%), carried from the in-repo 2026-12-01 reasoning file; no newer provincial split
# was fetched, so there is no evidence on which to move any weight.  The national trajectory
# HAS changed, and that enters every neighbour through the shared exposure (the same Numbers
# paths), not through w_i.  The staleness of these weights is the largest single unassessed
# driver in this deliverable - see the reasoning file.
W_I = {"Uganda":1.000,"South Sudan":0.255,"Rwanda":0.185,"Central African Republic":0.120,
       "Republic of the Congo":0.055,"Burundi":0.062,"Tanzania":0.034,"Zambia":0.028,
       "Angola":0.022}
# posture: forward multiplier for the border measures on record.
#   Uganda 0.88 -> 0.90.  A continued, deliberately small decay of a STALE input, on the same
#   reasoning the 0.85 -> 0.88 move used last round: the 0.85 rested on ECDC's 2026-11-09
#   statement that Uganda "maintains entry screening and temporary travel bans to and from
#   DRC"; that statement is now a month old, Uganda's own outbreak has been declared over, and
#   the 2026-10-30 African health ministers' meeting agreed to keep borders open.  Silence is
#   not evidence of removal, so the step stays +0.02/round rather than a jump to 1.00.
#   South Sudan 1.08, Rwanda 1.05, all others 1.00 - held.
POSTURE = {c: 1.00 for c in NEIGHBOURS}
POSTURE["Uganda"] = 0.90; POSTURE["South Sudan"] = 1.08; POSTURE["Rwanda"] = 1.05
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
EARLY_DISCOUNT  = 0.03
KENYA_TRANSIT_W = 0.5
NIGERIA_TRANSIT_W = 0.5
PRIOR_A         = 0.5
XI_LOGSD        = 0.35
lam_a = PRIOR_A + EARLY_DISCOUNT*UG_EVENT_DAYS + KENYA_TRANSIT_W + NIGERIA_TRANSIT_W
lam_b = (ANCHOR_CASES - UG_EARLY_CASES) + EARLY_DISCOUNT*UG_EARLY_CASES
LAMBDA_U_MEAN = lam_a/lam_b

GEN_MEAN, GEN_SD   = 15.4, 9.3
CONF_MEAN, CONF_SD = 5.0, 3.0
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
# 7. UNDERREPORTING  (present-state nowcast keyed to the anchor 2026-12-05)
# =====================================================================================
# Cases 0.622 -> 0.618, deaths 0.740 -> 0.742, dispersion 0.630 -> 0.650.
#   * NO FRESH ASCERTAINMENT MEASUREMENT EXISTS.  The one measurable input - contact-tracing
#     follow-up, 85.1% on 2026-11-25 (ECDC 2026-11-26, carried via the in-repo 2026-12-01
#     reasoning file) - is now ELEVEN DAYS OLD, and the series behind it has read
#     83.4 / 84 / 69.8 / 81.6 / 85.1 over five readings.  A series-high value that cannot be
#     refreshed is weaker evidence than it was a week ago; the small case-rate cut is partly
#     that decay.
#   * THE CASE CURVE FELL 11% IN A WEEK WHILE THE DEATH CURVE ROSE 12% and the suspect pool
#     went on draining (1,019 on the anchor day, the lowest since early October).  Fewer
#     confirmations out of a smaller pending pool is at least partly fewer cases FOUND, not
#     only fewer cases occurring - which is a reason to mark the case rate down slightly.
#     Deaths went the other way: 276 confirmed deaths and a record 466 resolutions say the
#     death net is, if anything, catching more.
#   * THE CASE-VS-DEATH ASCERTAINMENT GAP WIDENS AGAIN.  The reported weekly D/C of 0.62727
#     now sits 0.115 above the composition-implied 0.51179, against a gap of 0.009 last round.
#     Most of that is read as a timing artifact (section 4), but a reported ratio far above
#     what the geography implies is, at the margin, evidence that CASES are the
#     under-ascertained metric.  r_C/r_D therefore falls 0.8405 -> 0.8329.
#   * COUNTERWEIGHTS, UNCHANGED AND UNRESOLVED (Africa CDC 2026-11-15, carried): more than 80%
#     of new cases arise outside known contact lists; more than 65% of deaths occur in the
#     community; $1.3bn of $2.9bn pledged released; health workers unpaid.  ECDC 2026-11-26:
#     "it is likely that the outbreak in DRC is larger than currently reported".
#   * DISPERSION WIDENED 0.630 -> 0.650, reversing last round's narrowing, because the one
#     measurable input is now stale AND the two metrics have diverged.  It is not widened
#     beyond 0.650 because the level evidence itself has not changed.
# LEVEL CHECK: r_C/r_D = 0.8329, so the implied TRUE cumulative CFR is
# 6,332/12,758 x 0.8329 = 0.49632 x 0.8329 = 0.41340 - inside the BDBV historical band of
# 0.30-0.50 (CEPI; Preprints.org 202606.0743v1) and between the 2007 Uganda adjusted figure
# and the 2012 DRC broad-definition one.
R_CASES_MED  = 0.618
R_LOGIT_SD   = 0.650
R_DEATHS_MED = 0.742
def expit(x): return 1.0/(1.0+math.exp(-x))
def logit(p): return math.log(p/(1-p))
DELTA_M, DELTA_SD = logit(R_DEATHS_MED)-logit(R_CASES_MED), 0.295
random.seed(SEED + 2)
# ANTITHETIC PAIRS.  Both driving variates are drawn in (+z, -z) pairs, so the empirical
# distribution of the logit-scale draw is EXACTLY symmetric about logit(R_CASES_MED) for cases
# and about logit(R_CASES_MED) + DELTA_M for deaths.  The published medians are then exactly
# R_CASES_MED and R_DEATHS_MED with no Monte-Carlo error, which is what makes the
# "medians map to medians" requirement of the three transforms hold on the file to 3 dp.
NUR = 400000
rc, rd = [], []
base_logit = logit(R_CASES_MED)
for _ in range(NUR // 2):
    z = norm(); w = norm()
    for sgn in (1.0, -1.0):
        a = base_logit + R_LOGIT_SD*(sgn*z)
        rc.append(expit(a)); rd.append(expit(a + DELTA_M + DELTA_SD*(sgn*w)))
rc.sort(); rd.sort()
ur_rows = []
for metric, arr in (("cases", rc), ("deaths", rd)):
    # The two derived quantities are computed from the ROUNDED, PUBLISHED reporting rate, not
    # from the full-precision draw, so that the file is exactly self-consistent as written:
    # a reader can take any published reporting_rate and reproduce the mirrored
    # underreporting_rate and underreporting_factor to the last digit.  (Rounding first and
    # transforming second cannot break monotonicity, because both transforms are monotone.)
    rq = [round(qtl(arr, p), 3) for p in QL]
    ur_rows.append([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "reporting_rate"]
                   + [f"{v:.3f}" for v in rq])
    ur_rows.append([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "underreporting_rate"]
                   + [f"{1.0-v:.3f}" for v in reversed(rq)])
    ur_rows.append([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "underreporting_factor"]
                   + [f"{1.0/v:.2f}" for v in reversed(rq)])

# =====================================================================================
# 8. LATE REPORTING  (cohort = the 7 days ending current_week_ending = 2026-11-30..12-06)
# =====================================================================================
# NOTE ON THE FRAME: current_week_ending is 2026-12-06, ONE DAY BEYOND the anchor.  The cohort
# days carry ages 6..0 measured from current_week_ending, exactly as in every previous round
# (the quantity is defined as "not yet reported BY current_week_ending"), but the cohort's
# last day is not itself observed in the series.  That is an extra reason for the widened
# shared uncertainty below.
# CASES: mixture HELD, because the two available signals cancel.  The suspect-isolation census
# went on draining (weekly mean 1,312.9 -> 1,148.4; implied mean residence time 18.5 -> 18.3
# days, against 29.7 two weeks ago) and the confirmation yield was flat at 0.0541 -> 0.0547 -
# a stable, shortened pipeline, which argues for a faster mixture.  But confirmations
# themselves FELL 11%, and a smaller pool feeding fewer confirmations is equally consistent
# with case-finding having slowed, which argues for a slower one.  Neither reading can be
# separated with the data in the repo, so the weights and means are held and the AMBIGUITY is
# priced as variance instead (SHARED_LOGSD below).
CASE_MIX = [(0.545,  8.2,  4.6),  # live case-finding: onset -> alert -> sample -> sitrep
            (0.330, 12.6,  5.5),  # detection at or after death (0.496 die x ~0.65 community)
            (0.125, 45.0, 30.0)]  # retrospective case-finding / reconciliation
# DEATHS: the in-care component is raised 0.310 -> 0.320 and the community one cut
# 0.635 -> 0.625.  The anchor week recorded 466 resolutions (deaths plus recoveries), the
# highest of the outbreak, with recoveries at a record 190 - direct evidence that an unusually
# large number of the week's deaths occurred among patients already in the care pipeline,
# which is the fastest-reporting arm.  Means and the retrospective tail held.
DEATH_MIX = [(0.320,  2.0, 1.3),  # death in care of an already-confirmed case
             (0.625,  5.8, 3.4),  # community death needing post-mortem confirmation
             (0.055, 35.0, 25.0)] # retrospective reconciliation
# SHARED_LOGSD RAISED 0.22 -> 0.24.  Source 24's standing warning - nowcasts of this family
# fail precisely when reported incidence changes abruptly - has never applied more directly:
# reported weekly cases went 445 -> 497 -> 440 on the model grid while deaths went
# 242 -> 246 -> 276.  Added to that, the cohort week's last day is one day beyond the anchor
# and the case mixture's two signals point in opposite directions (above).
SHARED_LOGSD, COMP_LOGSD, DIR_CONC = 0.24, 0.12, 50.0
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
WC_, AGE_C = cohort_weights(math.log(GH_C)/7.0)     # cases DECLINING -> older cohort mean age
WD_, AGE_D = cohort_weights(math.log(GH_D)/7.0)     # deaths RISING   -> younger mean age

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
TAG = "2026-12-08"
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
print(f"DOW exposure (weeks) cases {['%.5f'%(x/7) for x in EXPC]}  deaths {['%.5f'%(x/7) for x in EXPD]}")
for m in ("cases","deaths"):
    print(f"{m} estimators: " + "  ".join(f"{k}={EST[m][k]:.2f}" for k in ("m7","prev7","m14","m28","cohort","monsun"))
          + f"   -> blend = {L0[m]:.3f}")
print(f"L0_CASES={L0_CASES:.3f}  L0_DEATHS={L0_DEATHS:.3f}  DC_NOW={DC_NOW:.5f}")
print(f"ghat cases {GH_C:.5f} (ln {math.log(GH_C):+.5f}) bin {BIN_C} branch {BRANCH['cases']}  " + " ".join(f"{k}={v:.4f}" for k,v in EST_C.items()))
print(f"ghat deaths {GH_D:.5f} (ln {math.log(GH_D):+.5f}) bin {BIN_D} branch {BRANCH['deaths']}  " + " ".join(f"{k}={v:.4f}" for k,v in EST_D.items()))
print(f"branch cut ghat <= {math.exp(BRANCH_CUT):.5f}")
print("ALIGNMENT SWEEP (all seven weekly grids):")
for e,(gc,gd,wc_,wd_) in sorted(ALIGN_SWEEP.items()):
    print(f"   w/e {e} ({e.strftime('%a')}): cases ghat {gc:.5f} last wk {wc_:.0f} branch {'A' if math.log(gc)<=BRANCH_CUT else 'B'}"
          f" | deaths ghat {gd:.5f} last wk {wd_:.0f} branch {'A' if math.log(gd)<=BRANCH_CUT else 'B'}")
print(f"Rt proxy (GI 15.4 d): cases {GH_C**(15.4/7):.4f}  deaths {GH_D**(15.4/7):.4f}")
print(f"weekly levels cases  {[round(x,1) for x in WK_C]}")
print(f"weekly levels deaths {[round(x,1) for x in WK_D]}")
print(f"peak week {PEAK_WE} (window {len(_WK)} weeks, bulk day {BULK_DAY} excluded)")
print(f"post-peak blend bias UNCOND cases {['%+.5f'%b for b in PP_BIAS_C]}  deaths {['%+.5f'%b for b in PP_BIAS_D]}")
print(f"post-peak blend bias COND[{BIN_C}] cases {['%+.5f'%b for b in PP_COND_C]} n={PP_COND_N}")
print(f"post-peak blend bias COND[{BIN_D}] deaths {['%+.5f'%b for b in PP_COND_D]} n={PP_COND_ND}")
print(f"blended (W_COND={W_COND}) {['%+.5f'%b for b in PP_BLEND]} -> linear beta {_beta:+.6f}/k")
print(f"PP_DRIFT (x{POSTPEAK_SHRINK}) {['%+.5f'%x for x in PP_DRIFT]}  exp {['%.5f'%math.exp(x) for x in PP_DRIFT]}")
print(f"measured bloc ratios I={MEAS_G['I']:.4f} N={MEAS_G['N']:.4f} O={MEAS_G['O']:.4f}  (SEP_WK {SEP_WK:.4f})")
print(f"unshrunk share-weighted national implied growth = "
      f"{S_ITURI_M*MEAS_G['I'] + (1-S_ITURI_M-S_OTHER_M)*MEAS_G['N'] + S_OTHER_M*MEAS_G['O']:.5f}")
print(f"bloc attractors Ituri {G_ITURI:.5f} N-Kivu {G_NKIVU:.5f} other {G_OTHER:.5f} (W_BLOC={W_BLOC})")
print(f"bloc shares I={S_ITURI_M:.4f} N={1-S_ITURI_M-S_OTHER_M:.4f} O={S_OTHER_M:.4f}")
print(f"R_central {[round(x,6) for x in R_CENTRAL]}  R^W {[round(x**W_BLOC,6) for x in R_CENTRAL]}")
print(f"combined multiplier {[round((R**W_BLOC)*math.exp(PP_DRIFT[k]),6) for k,R in enumerate(R_CENTRAL)]}")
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
print("spillover imported: " + " | ".join(f"{c} {['%.3f'%x for x in P_IMP[c]]}" for c in NEIGHBOURS+['ANY_NEIGHBOUR']))
print("spillover local:    " + " | ".join(f"{c} {['%.3f'%x for x in P_LOC[c]]}" for c in NEIGHBOURS+['ANY_NEIGHBOUR']))
for ev in ("imported_case","local_transmission"):
    print(f"  ANY bounds {ev}: " + " ".join(f"+{k+1}[max {a:.3f} raw {c:.3f} sum {b:.3f}]"
          for k,(a,b,c) in enumerate(ANY_BOUNDS[ev])))
print(f"late-reporting identity max abs error on sampled scenarios: {MAXERR:.2e}")
print(f"mean cohort age cases {AGE_C:.3f} d, deaths {AGE_D:.3f} d")
print(f"case delay mixture mean {sum(w*m for w,m,_ in CASE_MIX):.3f} d; "
      f"death delay mixture mean {sum(w*m for w,m,_ in DEATH_MIX):.3f} d")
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
      f"flow CFR {(L0_DEATHS/qtl(rd,0.5))/(L0_CASES/qtl(rc,0.5)):.4f}; "
      f"on the 12-week D/C 0.51403 instead: {0.51403*qtl(rc,0.5)/qtl(rd,0.5):.4f}")
print(f"late-reporting medians: " + " ".join(f"{k}={v:.3f}" for k,v in LR_MED.items()))
for metric in ("cases","deaths"):
    r_ = qtl(rc,0.5) if metric=="cases" else qtl(rd,0.5)
    print(f"  cohort true {metric} reported by +k:  " +
          " ".join(f"+{k+1}={r_*(1-LR_MED[(metric,'still',k)]):.3f}" for k in range(4)))
