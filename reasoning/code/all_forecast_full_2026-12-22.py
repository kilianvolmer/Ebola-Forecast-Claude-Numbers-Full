#!/usr/bin/env python3
"""
2026 Bundibugyo virus disease outbreak - DR Congo
COMBINED forecast set for forecast_date 2026-12-22 (information cutoff 2026-12-22T00:58Z).

Produces, on ONE shared frame, all five deliverables:
  forecasts/all/numbers/2026-12-22_full.csv               (16 rows)
  forecasts/all/turning_points/2026-12-22_full.csv        (40 rows)
  forecasts/all/spread/2026-12-22_full.csv                (80 rows)
  forecasts/all/underreporting/2026-12-22_full.csv        ( 6 rows)
  forecasts/all/future_underreporting/2026-12-22_full.csv (18 rows)

EVERY current-outbreak NATIONAL count is read from data/processed/DRC_numerical_data_daily.csv
(Uganda's 2026 cases from data/processed/uganda/).  The ONE web-sourced current-outbreak
input is the PROVINCIAL split of the national increments, REFRESHED THIS ROUND from the ECDC
event update of 2026-12-17 (data to 2026-12-15), whose eight provincial case figures sum to
13,392 and death figures to 6,710 - the repo's 2026-12-15 row EXACTLY, for both metrics.

THE ANCHOR IS A FRIDAY (2026-12-18, cases 13,566 / deaths 6,800):
  * every weekly estimator, the g-hat series and the post-peak origin set are aligned to
    FRIDAY-ending weeks, derived from ANCHOR_DATE;
  * days_from_anchor is 9/16/23/30, so the +1 block is NINE days (2026-12-19..12-27) and
    contains two Saturdays and two Sundays; exposures 1.29186 weeks (cases) / 1.27182
    (deaths), NOT 9/7 = 1.28571, and the two metrics differ;
  * current_week_ending (2026-12-20) is TWO DAYS BEYOND the anchor, so the last two days of
    the late-reporting cohort are projected rather than observed;
  * the +1 block CONTAINS CHRISTMAS and the +2 block contains New Year - new this round.

WHAT CHANGED THIS ROUND (each is a named constant with its evidence in the comment below):
  1. NEW MECHANISM - HOLIDAY REPORTING DISPLACEMENT (HOL_MU1/HOL_SD1, HOL_MU2/HOL_SD2,
     HOL_BORROW).  The +1 block spans 2026-12-19..12-27 (Christmas) and +2 spans 12-28..01-03
     (New Year).  It is deliberately SMALL and two-sided, because the in-repo natural
     experiment is weak and contradictory: on DRC's Independence Day (2026-06-30) the daily
     confirmed count was 1.73x its +-7-day mean, on Parents' Day (2026-08-01) it was 0.905x.
     It is count-conserving (what is displaced out of a block is carried into the next at
     HOL_BORROW) and SHARED between cases and deaths, because a calendar effect on the sitrep
     pipeline hits both.
  2. PROVINCIAL COMPOSITION REFRESHED and W_BLOC 0.05 -> 0.10.  ECDC 2026-12-17 gives the
     eight-province split at 2026-12-15; against the carried 2026-11-24 split the 21-day
     increment is Ituri +507, Nord-Kivu +801, other +63.  NORD-KIVU HAS OVERTAKEN ITURI:
     58.4% of new cases against 37.0%, where a month ago the shares were 49.5% / 44.3%.  The
     input is now THREE days stale instead of twenty, which is the whole reason W_BLOC is
     doubled - though the trace shows the move is worth at most +0.17% on the +4 level.
  3. LEVEL_LOGSD 0.075 -> 0.095.  The level evidence has become much more ambiguous: the four
     blend estimators span 408-490 (20.1%, against 4.2% last round) and the seven weekly
     grids read the trailing week 388-458 (18.0%, against 8.4%).
  4. DC_PHI 0.55 -> 0.48 (DC_TARGET held at 0.535).  The D/C AR(1) slope fell +0.1807 ->
     +0.1390, the single most recent realised transition persisted only 37% (against 65% last
     round), and last round's +1 death median OVER-predicted for the first time in four
     rounds (log error -0.0751 on the DOW-rescaled partial block).  DC_NOW has also fallen
     0.59066 -> 0.56103, so the reversion has much less work to do.
  5. P_REPORT_SHOCK 0.12 -> 0.14.  The 2026-12-19 sitrep (INSP N219) is IN the series as a row
     but its confirmed case and death cells are blank - the pipeline could not extract them -
     and that day is the first day of the +1 block.  Plus the 18% trailing-week spread across
     weekly grids and the 414 -> 490 -> 408 sawtooth.
  6. UNDERREPORTING: R_CASES_MED 0.575 -> 0.560.  Contact follow-up MEASURED down from 85.1%
     (ECDC 2026-11-26) to 74.4% (ECDC 2026-12-17), and the in-repo confirmation yield fell
     0.0672 -> 0.0527 per isolation-day while the isolation census ROSE.
  7. LATE REPORTING: case live arm 7.8 -> 8.6 d (all three in-repo pipeline signals now say
     SLOWER), death in-care weight 0.315 -> 0.305, SHARED_LOGSD 0.22 -> 0.26 (two projected
     cohort days instead of one), and a NEW holiday arrival lag HOL_LAG_* on the +1/+2 weeks.
  8. SPILLOVER: corridor weights re-derived on the refreshed composition - Rwanda 0.195 ->
     0.205 and Burundi 0.062 -> 0.066 (Nord-Kivu now the largest bloc), South Sudan 0.255 ->
     0.240 and CAR 0.120 -> 0.115 (Ituri + Haut-Uele + Bas-Uele share down); Uganda posture
     0.90 -> 0.94 (a six-week-stale input decaying).

Every judgment call is a NAMED, documented parameter below.  Pure stdlib (no numpy).

Run: python3 -I reasoning/code/all_forecast_full_2026-12-22.py
"""
import csv, math, random, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261222
random.seed(SEED)

# =====================================================================================
# 0. SHARED FRAME  (identical in every CSV that carries the field)
# =====================================================================================
FORECAST_DATE = dt.date(2026, 12, 22)          # pipeline runtime contract (a Tuesday)
CUTOFF        = dt.date(2026, 12, 22)          # information cutoff 2026-12-22T00:58Z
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
ANCHOR_DATE   = obs[-1]["date"]                        # 2026-12-18 (FRIDAY)
ANCHOR_CASES  = obs[-1]["cases"]                       # 13566
ANCHOR_DEATHS = obs[-1]["deaths"]                      # 6800
ANCHOR_REC    = obs[-1]["rec"]                         # 3815
ANCHOR_ISO    = obs[-1]["iso"]                         # 1036
# NOTE ON THE 2026-12-19 ROW.  It is present in the series and carries recovered (3,849) and
# suspects in isolation (909) but BLANK confirmed case and death cells: per the in-repo
# metadata the pipeline's INSP fallback for sitrep N219 (2026-12-19) extracted "71" and "43"
# for the two confirmed-count columns, which cannot be cumulative national values and were
# therefore rejected.  The identical failure mode occurred on 2026-10-07/08 (values "4"/"2"),
# where the figures were NOT the day's increments either, so the 71/43 pair is NOT used as a
# datum anywhere in this round.  What IS used is the FACT of the failure: an unreadable
# confirmed-count cell on the first day of the +1 block, which is one of the three reasons
# P_REPORT_SHOCK is raised below.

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
# Carried unchanged since 2026-11-03.  VERY LIVE THIS ROUND: the +1 block is NINE days
# (2026-12-19..12-27) and contains two Saturdays and two Sundays.  On the EWMA profile at this
# anchor the weakest case days are Fri (0.954) and Thu (0.965) and the strongest Wed (1.061)
# and Sun (1.047); for deaths the weakest are Sat (0.928) and Fri (0.930).  The nine-day block
# therefore carries 1.29186 weeks of case exposure and 1.27182 of death exposure, NOT the
# naive 9/7 = 1.28571, and the two metrics differ by 1.6%.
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
HOR = sundays_after(FORECAST_DATE, 4)                     # 12-27, 01-03, 01-10, 01-17
DFA = [(h - ANCHOR_DATE).days for h in HOR]               # 9, 16, 23, 30
CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday()+1) % 7)  # 2026-12-20
BLOCK_LO = [ANCHOR_DATE + dt.timedelta(days=1)] + [h + dt.timedelta(days=1) for h in HOR[:-1]]
EXPC = [expo(MC, lo, h) for lo, h in zip(BLOCK_LO, HOR)]  # 9.0430, 7, 7, 7
EXPD = [expo(MD, lo, h) for lo, h in zip(BLOCK_LO, HOR)]  # 8.9027, 7, 7, 7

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
    EST[name]["cohort"] = wk_equiv(dmap, mult, COHORT_LO, ANCHOR_DATE)   # Mon 12-14..Fri 12-18
    EST[name]["monsun"] = blk(dmap, MONSUN_LO, MONSUN_HI)                # last complete Mon-Sun

# ---- JUDGMENT CALL: estimator weights -----------------------------------------------
# HELD at 0.60/0.13/0.10/0.17 for an EIGHTH consecutive round, and this is the round in which
# that choice matters most, because the four estimators have never disagreed this much:
#   cases  m7 408  prev7 490  m14 449  m28 451   (a 20.1% span, against 4.2% last round)
#   deaths m7 225  prev7 286  m14 255.5 m28 256.25 (a 27.1% span)
# The Friday-ending weekly case series reads ... 446, 492, 414, 490, 408: a SAWTOOTH, not a
# trend.  The blend backtest over every daily post-peak origin
# (all_forecast_evidence_2026-12-22.py section 4) reproduces the same ordering as every
# previous round - m7-heavier blends have the smaller |bias| at every horizon for both metrics
# (cases k=1: 0.50-blend -0.0337, 0.60 -0.0319, 0.70 -0.0305, m7-only -0.0239) while m7-only
# still has the LARGEST k=1 RMS (0.1256 against 0.1184).  Holding the weights puts
# L0_cases = 430.07, i.e. 5.4% ABOVE the trailing week's 408 and 4.6% BELOW the 28-day mean of
# 451 - which is the right place to stand when the single most recent week is the outlier.
LEVEL_W = dict(m7=0.60, prev7=0.13, m14=0.10, m28=0.17)
L0 = {m: sum(LEVEL_W[k]*EST[m][k] for k in LEVEL_W) for m in ("cases", "deaths")}
L0_CASES        = L0["cases"]          # 430.07
L0_DEATHS_BLEND = L0["deaths"]         # 241.29
DC_NOW = L0_DEATHS_BLEND / L0_CASES    # 0.56103  - down from 0.59066, see section 3b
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
GH_C, EST_C, WK_C = ghat(DC)          # 0.96167  (-3.83%/week) - 0 of 7 estimators above 1
GH_D, EST_D, WK_D = ghat(DD)          # 0.96922  (-3.08%/week) - 3 of 7 estimators above 1
# ALIGNMENT ROBUSTNESS, computed over ALL SEVEN weekly grids (TRACE block).  THE SPREAD HAS
# DOUBLED and the two metrics now move together.  Trailing-week CASES by grid: Thu 388,
# Fri 408 (adopted), Wed 408, Sun 438, Tue 436, Mon 458, Sat 452 - a span of 388-458 = 18.0%
# against 8.4% last round.  ghat_cases spans 0.95303 (Thu) to 0.99803 (Mon) and is BELOW 1 on
# EVERY grid; the adopted Friday grid at 0.96167 sits in the lower half but is not the
# extreme.  DEATHS: trailing week 222 (Thu) to 266 (Sat), ghat 0.96922 (Fri) to 1.01881 (Tue).
# BRANCHES: the branch cut is ghat <= 1.00811.  CASES take branch A on ALL SEVEN grids
# (unanimous, where three of seven would have flipped last round) - the case branch has never
# been this robust.  DEATHS take branch A on FOUR of seven (Sun, Wed, Thu, Fri) and B on three
# (Sat 1.01750, Mon 1.01239, Tue 1.01881), so the DEATHS branch flip from last round's
# unanimous B is real but is the fragile call of the two, and section 5 says what it costs.
ALIGN_SWEEP = {}
for _off in range(7):
    _end = ANCHOR_DATE - dt.timedelta(days=_off)
    _gc = ghat(DC, _end); _gd = ghat(DD, _end)
    ALIGN_SWEEP[_end] = (_gc[0], _gd[0], _gc[2][-1], _gd[2][-1])

# =====================================================================================
# 3b. POST-PEAK PHASE DRIFT  (derived, not typed)
# =====================================================================================
# alpha = 0 RETAINED for an EIGHTH round, and this is the round where it does the most work:
# the measured ghat is NEVER used as a forward rate, only as the turning-point reference
# regime.  The phase-split regression (all_forecast_evidence_2026-12-22.py section 8) is the
# strongest it has been - slope -2.182 with R2 = 0.346 at k=1 for cases (n = 119 post-peak
# daily origins), -0.505 / R2 0.261 at k=4 - and it says that in THIS series a weak growth
# read has been followed by a REBOUND and a strong one by a fall.
#
# WHAT IS DIFFERENT FROM LAST ROUND.  BOTH metrics have dropped out of the FLAT bin into the
# DECLINE bin (ghat < 0.98): ghat_cases 0.99550 -> 0.96167 and ghat_deaths 1.01727 -> 0.96922.
# The decline bin's realised forward CASE growth has been +6.25%/week at k=1 (n = 41),
# +4.5%/wk at k=2, +2.0% at k=3, +0.3% at k=4 - i.e. the phase evidence now points UP, where
# the unconditional post-peak blend bias still points DOWN (-0.03173 / -0.04925 / -0.05957 /
# -0.07605, n = 18/17/16/15 anchor-weekday origins).  The two therefore DISAGREE IN SIGN again:
#   Conditional (DECLINE bin, cases): +0.01193 / +0.04377 / +0.01466 / -0.03516 (n=41/40/39/36)
# W_COND is HELD at 0.50 for a ninth round.  It is the parameter with the strongest claim to
# being moved and the weakest claim to being moved ON ONE ROUND'S EVIDENCE: moving it to 1.0
# would hand the whole forecast to a 41-observation bin selected by today's reading.  The
# blend is then smoothed to a drift LINEAR IN k (least squares through the origin) and halved
# by POSTPEAK_SHRINK (held at 0.50 for the hindsight selection on "post-peak").  The result is
# a NEARLY FLAT drift of about -0.51%/week, against -1.20%/week last round - the single
# largest mechanical consequence of both metrics entering the decline bin.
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
# LEVEL_LOGSD RAISED 0.075 -> 0.095.  Last round's cut was bought by two spreads that have
# both since EXPLODED:
#   * the four blend estimators now read m7 408, prev7 490, m14 449, m28 451 - a span of
#     20.1%, against 4.2% last round;
#   * the trailing week across the seven weekly grids reads 388 (Thu), 408 (Wed), 408 (Fri,
#     adopted), 436 (Tue), 438 (Sun), 452 (Sat), 458 (Mon) - a span of 18.0%, against 8.4%.
# The Mon-Sun cross-checks span 406.7 (the DOW-scaled Mon-Fri part-week) to 438 (the last
# complete Mon-Sun week), and the publication lag is four days against a 2026-12-22T00:58Z
# cutoff - one day longer than last round, with a blank-celled 2026-12-19 row on top.
# RAISING THIS RATHER THAN THE WIDTH TARGET IS THE POINT.  The published width is pinned to
# TGT_LOGSD_* by the widen/shrink pass whatever this is set to; what LEVEL_LOGSD controls is
# the SHAPE - it is PERFECTLY correlated across the four horizons, where the artificial widen
# term is only 0.60-correlated and the observation noise is independent.  This round's
# uncertainty really is about WHICH LEVEL the series is at, an error that does not average out
# over horizons, so it belongs in the perfectly-correlated term.  That is also what makes the
# CUMULATIVE intervals widen correctly.
LEVEL_LOGSD   = 0.095

# ---- bloc structure --------------------------------------------------------------------
# PROVINCIAL COMPOSITION, REFRESHED THIS ROUND.  Source: ECDC "Ebola disease caused by
# Bundibugyo virus - multi-country" event update 2026-12-17 (data to 2026-12-15), accessed
# 2026-12-22, https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17 .
# Its eight provincial figures are Ituri 8,647/4,137 (28 of 36 health zones), Nord-Kivu
# 3,982/2,273 (18 of 34), Haut-Uele 613/254 (8 of 13), Tshopo 121/38 (7 of 23), Bas-Uele 13/4,
# Nord Ubangi 11/2, Sud-Kivu 3/1, Sud Ubangi 2/1.  They sum to 13,392 cases and 6,710 deaths -
# the repo's 2026-12-15 row EXACTLY, for BOTH metrics, so the split is a decomposition of an
# in-repo national total and nothing more.  Total affected health zones 69 of 178, UNCHANGED
# from the 2026-11-26 update three weeks earlier: the outbreak's geographic extent has stopped
# expanding, which is used in section 6.
#   Window A (carried, ECDC 2026-11-26): increments 2026-11-08..11-16 (9 d)
#       Ituri +297, Nord-Kivu +228, other +59 = 584
#   Window B (carried):                  increments 2026-11-17..11-24 (8 d)
#       Ituri +229, Nord-Kivu +256, other +32 = 517
#   Window C (NEW):                      increments 2026-11-25..12-15 (21 d)
#       Ituri +507, Nord-Kivu +801, other +63 = 1,371  (= 13,392 - 12,021, the repo exactly)
# NORD-KIVU HAS OVERTAKEN ITURI.  On window C the shares of new cases are Nord-Kivu 58.43%,
# Ituri 36.98%, other 4.60%, against 49.5% / 44.3% / 6.2% a month ago.  Nord-Kivu also carries
# the higher provincial CFR (2,273/3,982 = 0.5708 cumulative, against Ituri's 0.4784), so the
# composition now EXPLAINS part of the elevated reported D/C instead of contradicting it:
# share-weighting the provincial cumulative CFRs gives 0.5289, against the 0.5118 the carried
# November split implied, and the directly measured window-C increment ratio is
# 806/1,371 = 0.5879.  That is the single largest piece of new evidence this round and it is
# why DC_TARGET is HELD rather than cut back toward the 12-week mean.
# B -> C is the growth measurement: window B is 8 days centred ~2026-11-20.5, window C is
# 21 days centred ~2026-12-05, a separation computed in the script from the DOW profile.
PROV_A = dict(I=229.0, N=256.0, O=32.0)     # window B (8 d) - the BACK window now
PROV_B = dict(I=507.0, N=801.0, O=63.0)     # window C (21 d) - the FRONT window now
WIN_A  = (dt.date(2026,11,17), dt.date(2026,11,24))
WIN_B  = (dt.date(2026,11,25), dt.date(2026,12,15))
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
S_ITURI_M, S_ITURI_SD = PROV_B["I"]/sum(PROV_B.values()), 0.035   # 0.36980
S_OTHER_M, S_OTHER_SD = PROV_B["O"]/sum(PROV_B.values()), 0.015   # 0.04595
# W_BLOC DOUBLED 0.05 -> 0.10.  The two reasons it was cut have one that has gone and one
# that remains:
#   (i) STALENESS - GONE.  The input is now THREE days stale (composition at 2026-12-15, anchor
#       2026-12-18) instead of twenty, and it rests on a 21-day measurement window rather than
#       an 8-day one, so the bloc ratios are far less noisy than in any previous round.
#   (ii) SIGN DISAGREEMENT - REMAINS, but is now explicable.  The mechanism's share-weighted
#       national implied growth is +1.67%/week against a national ghat of -3.83%/week.  But
#       over the SAME two windows the national series itself grew +0.49%/week (window B
#       452.4/wk -> window C 457.0/wk): the -3.83% comes almost entirely from the single week
#       2026-12-12..12-18, which is AFTER window C ends.  The mechanism is not contradicting
#       the series, it is measuring a period the series agrees was flat.  Across seven rounds
#       it has now read +0.5%, -8.7%, +1.9%, +2.8%, +3.1%, +3.2%, +1.7% against a national
#       series of +0.7%, +1.8%, -2.7%, +0.5%, -2.2%, -0.45%, -3.8%.
#   It is not raised further than 0.10 because the TRACE block shows the whole span
#   W_BLOC = 0..0.20 moves the +4 weekly level by well under 1%: this mechanism's real job in
#   this forecast set is to supply the spillover corridor weights (section 6), which must stay
#   consistent with whatever the Numbers model assumes about geography.
SHRINK_MAIN  = 0.20
SHRINK_OTHER = 0.10
G_ITURI = 1.0 + SHRINK_MAIN *(MEAS_G["I"]-1.0)
G_NKIVU = 1.0 + SHRINK_MAIN *(MEAS_G["N"]-1.0)
G_OTHER = 1.0 + SHRINK_OTHER*(MEAS_G["O"]-1.0)
G_ITURI_SD, G_NKIVU_SD, G_OTHER_SD = 0.085, 0.105, 0.170
AR_MEMORY   = 0.72
W_BLOC      = 0.10
SHOCK_UP    = dict(I=0.09, N=0.09, O=0.10)
SHOCK_DN    = dict(I=0.09, N=0.09, O=0.10)
SHOCK_UP_M, SHOCK_UP_S = 0.28, 0.14
SHOCK_DN_M, SHOCK_DN_S = 0.25, 0.12
STRUCT_STEP = 0.100
# P_REPORT_SHOCK RAISED 0.12 -> 0.14, for three reasons, all administrative rather than
# epidemiological:
#   (i) THE 2026-12-19 ROW HAS NO CONFIRMED COUNTS.  The row exists (recovered 3,849, suspects
#       in isolation 909) but the confirmed case and death cells are blank because the INSP
#       sitrep N219 parse failed, exactly as it did on 2026-10-07/08.  That day is the FIRST
#       DAY OF THE +1 BLOCK.  An extraction failure is precisely the administrative lumpiness
#       this mixture prices.
#   (ii) THE WITHIN-WEEK PLACEMENT OF REPORTS NOW MOVES THE LEVEL BY 18% (388 on the Thursday
#       grid against 458 on the Monday grid), against 8% last round.
#   (iii) THE SAWTOOTH.  The last three Friday-ending weeks read 414, 490, 408 - a +18.4% week
#       followed by a -16.7% week, with 14- and 28-day means both flat at ~450.
# The holiday mechanism below is SEPARATE and additive; this one is the year-round rate.
P_REPORT_SHOCK = 0.14
BACKLOG_LO, BACKLOG_HI = 1.12, 1.50
GAP_LO, GAP_HI         = 0.68, 0.92
BORROW = 0.45
# OBSERVATION / REPORTING NOISE - DERIVED FROM THE SERIES (method unchanged for eight rounds).
# The week-on-week log-change sd on the Friday grid has JUMPED for cases, 0.0825 -> 0.1330,
# because of the 414/490/408 sawtooth, so OBS_LOGSD_C now lands at 0.0622, ABOVE its 0.020
# floor for the first time in several rounds; deaths (0.1143) still lands on its 0.030 floor.
# The predictive spread is therefore no longer dominated by level uncertainty alone - some of
# it is genuine week-to-week reporting noise, which is the honest reading of a sawtooth.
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

# ---- NEW THIS ROUND: HOLIDAY REPORTING DISPLACEMENT ------------------------------------
# The +1 block is 2026-12-19..12-27 and CONTAINS CHRISTMAS (Dec 24-27 is four of its nine
# days); the +2 block is 2026-12-28..2027-01-03 and contains New Year.  Reported counts are
# produced by a daily sitrep pipeline, and calendar effects on such pipelines are a recognised
# nowcasting problem: US CDC's own forecasting-and-outbreak-analytics teaching material states
# that weekend and holiday reporting-delay adjustments are possible but that unexpected
# disruptions are harder to adjust for (Practical Modeling Concepts for Public Health, video 4,
# https://cdc.gov/forecast-outbreak-analytics/media/pdfs/2026/06/Practical-Modeling-Concepts-for-Public-Health-Video-4.pdf,
# accessed 2026-12-22).  No magnitude is available from the literature for THIS pipeline.
#
# THE IN-REPO NATURAL EXPERIMENT IS WEAK AND CONTRADICTORY, AND THAT IS WHY THIS IS SMALL.
# Three DRC public holidays fall inside the series:
#   * Independence Day 2026-06-30: 73 confirmed cases that day against a +-7-day mean of 42.3
#     (ratio 1.73) and 39 deaths against 20.3 (ratio 1.92) - NO dip at all, though the series
#     was growing fast at the time, which biases a centred mean downward;
#   * Parents' Day 2026-08-01: 74 cases against 81.8 (ratio 0.905) and 36 deaths against 40.7
#     (ratio 0.884) - a mild ~10% dip;
#   * Liberation Day 2026-05-17: the series was still being interpolated across gaps; not
#     informative.
# One holiday up, one down ~10%, one unusable.  The honest encoding of that is a SMALL,
# TWO-SIDED multiplicative shift with a slightly negative mean, not a signed dip.
#
# HOW IT WORKS.  h_k = exp(N(HOL_MU_k, HOL_SD_k)) multiplies the block's Poisson intensity;
# whatever is displaced out of a block, (1 - h_k) x lambda_k, is carried into the NEXT block at
# HOL_BORROW, in COUNT space, so the mechanism conserves reports rather than destroying them
# (a calendar effect defers reports; it does not stop cases being confirmed eventually).  The
# SAME draws are used for cases and for deaths, because a sitrep-pipeline calendar effect hits
# both columns of the same table - which keeps the reported D/C ratio stable through the
# holiday instead of inventing a spurious severity signal.
# HOL_BORROW = 0.75 (against the generic reporting shock's 0.45) because a public holiday is
# the clearest case of pure deferral; the remaining 25% is what spills past +4 or is lost.
HOL_MU1, HOL_SD1 = -0.025, 0.058    # +1 block, Christmas: median -2.5%, 90% range -12% .. +7%
HOL_MU2, HOL_SD2 = -0.008, 0.038    # +2 block, New Year (one day) net of Christmas catch-up
HOL_BORROW       = 0.75
HOL_MULT_CENTRAL = [math.exp(HOL_MU1), math.exp(HOL_MU2), 1.0, 1.0]
def hol_apply(N):
    """Count-conserving holiday displacement on a 4-vector of block counts/intensities."""
    out = []; carry = 0.0
    for k in range(4):
        v = N[k]*HOL_MULT_CENTRAL[k] + carry
        carry = HOL_BORROW*N[k]*(1.0 - HOL_MULT_CENTRAL[k])
        out.append(max(0.0, v))
    return out

# ---- deaths: cases x a mean-reverting reported death-to-case ratio ---------------------
# THE D/C RATIO HAS COME MORE THAN HALF-WAY BACK TO ITS TARGET BY ITSELF.
# The anchor week's reported D/C is 225/408 = 0.55147, and the BLENDED DC_NOW is
# 241.29/430.07 = 0.56103, down from 0.59066 last round.  The gap to target has fallen from
# 0.0557 to 0.0260, so the reversion machinery now has less than half the work to do and the
# whole parameter matters much less (the TRACE sweep shows the full span of defensible
# (target, phi) pairs moves the +1 death median by about 3%, against 7.9% last round).
# FOUR MEASUREMENTS, AND THEY SPLIT:
#   (a) THE BACKWARD CLUSTER DRIFTED UP AGAIN, but by less: 12-week mean 0.52413 -> 0.53102,
#       12-week ratio-of-sums 0.52347 -> 0.52860, AR(1) long run 0.51957 -> 0.52475.  That is
#       +0.005..+0.007 per round, against +0.010 last round.
#   (b) THE COMPOSITION NOW SUPPORTS THE TARGET INSTEAD OF CONTRADICTING IT.  With the
#       refreshed ECDC split, Nord-Kivu (cumulative CFR 0.5708) supplies 58.4% of new cases
#       and Ituri (0.4784) only 37.0%; share-weighting the provincial cumulative CFRs gives
#       0.5289, against the 0.5118 the stale November split implied.  DC_TARGET_M = 0.535 is
#       now only 1.2% above that composition read, where last round it was 4.5% above.
#   (c) THE AR(1) IS STILL PERSISTENT BUT WEAKER: beta = +0.1390 (against +0.1807), long run
#       0.52475, residual sd 0.1040.  With 13 transition pairs the standard error on beta is
#       about 0.27, so again this pins the SIGN only, which is why DC_PHI_SD stays at 0.25.
#   (d) THE SINGLE REALISED TRANSITION SAYS LESS PERSISTENCE THAN LAST ROUND.  Against a
#       ~0.531 base the log excursion went ln(0.5885/0.531) = 0.1028 -> ln(0.55147/0.531) =
#       0.0378, i.e. 37% persisted one week, against 65% the round before.
#   (e) THE MODEL'S DEATH BIAS FLIPPED.  Last round's +1 death median of 286 scored a log
#       error of -0.0751 on the DOW-rescaled six-of-eight-day block (265.3 observed) - the
#       first OVER-prediction in four rounds, after +0.0399, +0.2298, +0.0933.
# ADOPTED: DC_TARGET_M HELD at 0.535 (sd held 0.045) on (a) and (b); DC_PHI CUT 0.55 -> 0.48
# on (c), (d) and (e), sd held at 0.25.  DC_NOISE_SD held at 0.060.
# STILL NOT TAKEN AS A LEVEL.  Goldwasser, Hu, Bilinski, McDonald & Tibshirani show that ratio
# estimators of severity from aggregate counts carry large, predictable bias, worst when the
# inputs are moving - and both inputs moved hard this week (cases -16.7%, deaths -21.3%).
# The lag correction (deaths lag cases ~9.3 d = 1.329 wk, ghat_cases 0.96167) gives
# 0.56103 x 0.96167^1.329 = 0.54267, which is now only 2.6% above the composition-implied
# 0.5289 - the closest these two readings have ever been.
# Central rho = 0.54749 / 0.54100 / 0.53788 / 0.53638.
DC_TARGET_M, DC_TARGET_SD = 0.535, 0.045
DC_PHI_M,   DC_PHI_SD     = 0.48, 0.25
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
# and slope), evaluated at THIS round's dfa 9/16/23/30, times a METRIC-SPECIFIC calibration
# factor.  Note the dfa are one day longer than last round's, which by itself widens every
# target by about 1.1 percentage points of log-sd.
#   THE RECORD (all_forecast_evidence_2026-12-22.py section 10), 20 fully-observed rounds plus
#   the 2026-12-15 round scored on 6 of its 8 +1 days with a DOW rescale:
#       cases  mean log err -0.0032  RMS(z) 0.695  cover 19/20 ; last 5 RMS(z) 0.195
#       deaths mean log err +0.0103  RMS(z) 0.719  cover 20/20 ; last 5 RMS(z) 0.542
#       2026-12-15 partial: cases obs 356 over 6 of 8 d -> full block 477.1 against a median
#       of 511, log error -0.0686, z -0.43; deaths obs 202 -> 265.3 against 286, log error
#       -0.0751, z -0.33.  BOTH metrics over-predicted, for the first time since 2026-11-03.
#       Realised regimes under that round's own rules: cases continued_trend (its MODAL call,
#       0.33, rank 1 of 4 for a THIRD consecutive round) and deaths peak_decline (0.47, also
#       its modal call, rank 1 of 4) - the first round in the series in which the published
#       modal regime was correct for BOTH metrics.
#   TGT_CAL_C HELD at 0.88 and TGT_CAL_D HELD at 1.00.  The record alone would license cutting
#   the case factor further (last-five RMS(z) 0.195 is the lowest of the series), and that is
#   exactly why it is NOT cut: the two spreads that width is supposed to cover have both
#   roughly doubled this round (blend estimators 4.2% -> 20.1%, weekly grids 8.4% -> 18.0%),
#   and the +1 block spans Christmas.  The structural response to that is to move the
#   uncertainty into the perfectly-correlated LEVEL_LOGSD term (0.075 -> 0.095) and the new
#   holiday mechanism, where it belongs, rather than to inflate a target the record says is
#   already generous.  The deaths factor is held because the deaths trailing week spans 222 to
#   266 across grids (19.8%) and last-five deaths RMS(z) of 0.542 remains the higher of the
#   two metrics.
TGT_SLOPE_C = (0.409 - 0.180)/21.0
TGT_SLOPE_D = (0.470 - 0.228)/21.0
TGT_CAL_C   = 0.88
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
# PRE-holiday weekly-equivalent levels (the epidemiological path) ...
PRE_WK_C = [L0_CASES*(R**W_BLOC)*math.exp(PP_DRIFT[k]) for k, R in enumerate(R_CENTRAL)]
RHO_CENTRAL  = [DC_TARGET_M + (DC_NOW-DC_TARGET_M)*(DC_PHI_M**k) for k in (1,2,3,4)]
PRE_WK_D = [c*r for c, r in zip(PRE_WK_C, RHO_CENTRAL)]
# ... converted to block counts, displaced across the holiday, and converted back.  This is
# the documented central path and it is also the `align` target, so the published medians
# carry exactly this holiday effect and no more.
PRE_N_C  = [PRE_WK_C[k]*EXPC[k]/7.0 for k in range(4)]
PRE_N_D  = [PRE_WK_D[k]*EXPD[k]/7.0 for k in range(4)]
POST_N_C = hol_apply(PRE_N_C)
POST_N_D = hol_apply(PRE_N_D)
CENTRAL_WK_C = [POST_N_C[k]*7.0/EXPC[k] for k in range(4)]
CENTRAL_WK_D = [POST_N_D[k]*7.0/EXPD[k] for k in range(4)]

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
        # HOLIDAY: one pair of draws per path, SHARED between cases and deaths.
        hol = [math.exp(HOL_MU1 + HOL_SD1*norm()), math.exp(HOL_MU2 + HOL_SD2*norm()), 1.0, 1.0]
        hcar_c = hcar_d = 0.0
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
            lam_c0 = lvl_c_rep*EXPC[k-1]/7.0*math.exp(OBS_LOGSD_C*norm() - 0.5*OBS_LOGSD_C**2)
            lam_d0 = lvl_d_rep*EXPD[k-1]/7.0*math.exp(OBS_LOGSD_D*norm() - 0.5*OBS_LOGSD_D**2)
            hk = hol[k-1]
            lam_c = max(0.0, lam_c0*hk + hcar_c); hcar_c = HOL_BORROW*lam_c0*(1.0 - hk)
            lam_d = max(0.0, lam_d0*hk + hcar_d); hcar_d = HOL_BORROW*lam_d0*(1.0 - hk)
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
# Corridor weights: FIVE of nine held, four moved, all on the SAME refreshed evidence.
# They rest on the provincial composition, which this round is THREE days stale instead of
# twenty (ECDC 2026-12-17, data to 2026-12-15, reconciled to the repo's 2026-12-15 row to the
# unit).  The composition has moved sharply: on the 2026-11-25..12-15 increment NORD-KIVU
# supplies 58.4% of new cases and ITURI 37.0%, where the November split had Ituri 44.3% and
# Nord-Kivu 49.5%, and Haut-Uele + Bas-Uele + the Ubangis together have fallen to 4.6%.
# WHAT THAT MEANS GEOGRAPHICALLY.  Nord-Kivu's international frontier is with UGANDA and
# RWANDA and it sits on the Goma-Butembo-Beni axis; Ituri's is with UGANDA and (via its north)
# SOUTH SUDAN; Haut-Uele and Bas-Uele face SOUTH SUDAN and the CENTRAL AFRICAN REPUBLIC.
# Active transmission shifting from the northern provinces toward Nord-Kivu therefore moves
# relative pressure from the South Sudan / CAR frontier toward the Rwanda (and secondarily
# Burundi) frontier, while leaving Uganda - which borders BOTH main blocs and is the reference
# corridor at 1.000 - unchanged.  MOVES: Rwanda 0.195 -> 0.205, Burundi 0.062 -> 0.066,
# South Sudan 0.255 -> 0.240, CAR 0.120 -> 0.115.  Each is 3-8%, deliberately smaller than the
# ~9-point share shift, because (i) one three-week composition window is one measurement, and
# (ii) the land-border channel is the one the within-Africa record supports (CMMID:
# transmission to non-neighbouring African countries is historically rare; immediate
# neighbours are at highest risk), so weights should track adjacency more slowly than shares.
# HELD: Uganda 1.000 (reference, borders both blocs), Republic of the Congo 0.055,
# Tanzania 0.040 (Epistorm's air-hub ranking, via ECDC 2026-06-17 - Nord-Kivu does not border
# Tanzania; Sud-Kivu, with 3 cumulative cases, does), Zambia 0.028, Angola 0.022.
# A SECOND, COUNTERVAILING MEASUREMENT.  ECDC 2026-12-17 reports 69 of 178 health zones
# affected - IDENTICAL to the 2026-11-26 update three weeks earlier.  The outbreak's
# geographic extent has stopped expanding even as its internal composition shifted.  That is a
# genuine containment signal at the frontier and it is why no weight is raised by more than
# 5%, and why ANY_NEIGHBOUR ends up essentially UNCHANGED (0.121 / 0.199 / 0.266 / 0.323
# against last round's 0.114 / 0.198 / 0.266 / 0.326) even though the +1 block is a day longer
# and the DRC case exposure over the four blocks is larger.
W_I = {"Uganda":1.000,"South Sudan":0.240,"Rwanda":0.205,"Central African Republic":0.115,
       "Republic of the Congo":0.055,"Burundi":0.066,"Tanzania":0.040,"Zambia":0.028,
       "Angola":0.022}
# posture: forward multiplier for the border measures on record.
#   Uganda 0.90 -> 0.94.  The same decay of a stale input, for a fourth round, at a slightly
#   larger step: the original 0.85 rested on ECDC's 2026-11-09 statement that Uganda
#   "maintains entry screening and temporary travel bans to and from DRC"; that statement is
#   now SIX weeks old; ECDC's 2026-12-17 update again describes only exit screening at
#   Kinshasa and Entebbe (with a follow-up mission being prepared) and says nothing about
#   Uganda's entry measures, while noting that exit screening "cannot fully prevent case
#   exportation" and that the effectiveness of entry screening is not proven; Uganda's own
#   outbreak is over (20 cases, unchanged); and the 2026-10-30 African health ministers'
#   meeting agreed to keep borders open.  Silence is still not evidence of removal, so the
#   posture does not jump to 1.00.
#   South Sudan 1.08, Rwanda 1.05, all others 1.00 - held.
# NOTE ON lambda_U AND ITS EXTERNAL CHECK.  The hazard is proportional to the SAME path's
# cumulative reported DRC cases.  CMMID (van Zandvoort, Procter, Azam, Sherratt & Davies,
# 8 June 2026) tested exactly that proportionality on the 2014-2016 West African epidemic and
# found NO significant deviation from linear scaling with the time-varying number of source
# cases (estimated scaling exponent 0.98, 95% CI 0.60-1.36) - a direct validation of this
# mechanism's functional form.  The same report finds the export risk PER source case fell
# 4.6%/week (1.7-7.4%) over that epidemic and was 73% lower after the peak than before.  No
# separate forward decay term is added here, because the Gamma posterior already produces one
# mechanically: lambda_U falls again this round purely because 356 more DRC cases accrued with
# zero neighbour events and none of the nine neighbours reported a confirmed case (ECDC
# 2026-12-17: Uganda still 20, Kenya still 9 and not a neighbour, Nigeria declared Ebola-free
# on 2026-12-07).  That mechanical decay is the same order as CMMID's historical -4.6%/week,
# so no separate forward decay term is added: adding both would double-count.
POSTURE = {c: 1.00 for c in NEIGHBOURS}
POSTURE["Uganda"] = 0.94; POSTURE["South Sudan"] = 1.08; POSTURE["Rwanda"] = 1.05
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
SP_PATH_IDX = []; SP_UG4 = []
NSP = 60000
for s in range(NSP):
    p = paths[s % len(paths)]
    newc = p[2]
    lam_u = random.gammavariate(lam_a, 1.0/lam_b)
    xi = math.exp(XI_LOGSD*norm() - 0.5*XI_LOGSD**2)
    anyi = [False]*4; anyl = [False]*4; ug4 = False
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
            if ii and k == 3 and c == "Uganda": ug4 = True
    for k in range(4):
        if anyi[k]: n_any_imp[k] += 1
        if anyl[k]: n_any_loc[k] += 1
    SP_PATH_IDX.append(s % len(paths)); SP_UG4.append(ug4)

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
# 7. UNDERREPORTING  (present-state nowcast keyed to the anchor 2026-12-12)
# =====================================================================================
# CASES 0.575 -> 0.560; DEATHS 0.742 HELD; DISPERSION R_LOGIT_SD 0.720 HELD; DELTA_SD 0.310
# HELD.  A single-signal move, and the signal is a MEASUREMENT rather than a wording change.
# WHAT MOVED IT.  ECDC's 2026-12-17 update reports that 74.4% of identified case contacts were
# under follow-up in the affected provinces.  The last numeric value on this indicator was
# 85.1% in the 2026-11-26 update; in between, the 2026-12-10 update replaced the number with
# the qualitative "gaps in epidemiological information and limited follow-up of contacts",
# which last round was read as a soft downgrade.  It was not soft: contact follow-up has
# fallen 10.7 percentage points in three weeks, a 12.6% relative fall.  Cases found through
# contact follow-up are the cases found FASTEST and most completely; a fall of this size in
# the only quantitative ascertainment indicator published for this outbreak is the strongest
# direct evidence available that the case reporting rate is lower than last round's 0.575.
# IN-REPO SIGNALS AGREE THIS ROUND (they disagreed last round):
#   * the confirmation yield FELL 0.0672 -> 0.0527 per isolation-day (-21.6%) while the
#     isolation census ROSE 1,041.9 -> 1,105.3 - fewer confirmations out of a LARGER pending
#     pool, the exact reverse of last round;
#   * confirmations themselves fell 490 -> 408;
#   * resolutions collapsed 436 -> 325 and recoveries 150 -> 100.
# HOW BIG A MOVE IS JUSTIFIED.  The quantity is CUMULATIVE to the anchor: about 45% of the
# reported cumulative count accrued before 1 September and 77% before 1 November, so a single
# three-week deterioration in contact follow-up can only move the cumulative reporting rate a
# little.  0.575 -> 0.560 is a factor of 1.74 -> 1.79, a 2.9% move, which is the right order
# for a 12.6% relative deterioration in one indicator over a period covering ~10% of the
# cumulative count.  The dispersion is NOT widened again: the four external estimates
# (Epiforecasts 3.0-10.2x at 13 Jun; Imperial 1.2-2.4x at 16 May; Epistorm 1.16x [0.4-2.7];
# Africa CDC "30-40% of cases detected" in August, i.e. 2.5-3.3x) are unchanged, and the
# published 90% interval on underreporting_factor already spans roughly 1.25-3.50, which
# overlaps three of the four.
# DEATHS HELD at 0.742.  The death share of resolutions rose again to 0.692, a series high,
# and the reported D/C fell only because cases fell: the death net is catching at least as
# much as before.  The counterweights are unchanged and unresolved (>80% of new cases arise
# outside known contact lists and >65% of deaths are community deaths, Africa CDC 2026-11-15;
# ECDC 2026-12-17 repeats that the outbreak "is likely larger than reported, in cases and
# affected areas").
# LEVEL CHECK: r_C/r_D = 0.560/0.742 = 0.75472, so the implied TRUE cumulative CFR is
# 6,800/13,566 x 0.75472 = 0.50125 x 0.75472 = 0.37830 - inside the BDBV historical band
# (0.30-0.50; CEPI, Preprints.org 202606.0743v1), inside Epiforecasts' own CFR interval of
# 0.28-0.61, and between the 2007 Uganda under-ascertainment-adjusted figure (0.25) and the
# 2012 DRC broad-definition one (0.47).  It moves only 0.0012 from last round, which is what a
# coherent small revision should do.
R_CASES_MED  = 0.560
R_LOGIT_SD   = 0.720
R_DEATHS_MED = 0.742
def expit(x): return 1.0/(1.0+math.exp(-x))
def logit(p): return math.log(p/(1-p))
DELTA_M, DELTA_SD = logit(R_DEATHS_MED)-logit(R_CASES_MED), 0.310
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
# 8. LATE REPORTING  (cohort = the 7 days ending current_week_ending = 2026-12-07..12-13)
# =====================================================================================
# NOTE ON THE FRAME: current_week_ending is 2026-12-20, TWO DAYS BEYOND the anchor (last
# round it was one).  The cohort days carry ages 6..0 measured from current_week_ending (the
# quantity is defined as "not yet reported BY current_week_ending"), but the cohort's last TWO
# days (2026-12-19 and 2026-12-20) are not observed in the series - and 2026-12-19 is a day on
# which a sitrep exists whose confirmed-count cells could not be extracted at all.  Their
# contribution is projected from the metric's own trend.  That is the main reason SHARED_LOGSD
# is raised below.
# CASES: THE LIVE ARM IS SLOWED 7.8 -> 8.6 d, reversing last round's speed-up.  All three
# in-repo pipeline signals now point the SAME way, and it is the opposite way from last round:
#   * the suspect-isolation census ROSE, weekly mean 1,041.9 -> 1,105.3, and the implied mean
#     residence time rose 7x1105.3/408 = 19.0 days, from 14.9 (and 18.3 a fortnight ago);
#   * the confirmation yield FELL 0.0672 -> 0.0527 per isolation-day (-21.6%);
#   * confirmations themselves FELL 490 -> 408.
# The arm is slowed by 10.3%, less than the 27% the residence time moved, because residence
# time conflates delay with ascertainment and because one week of a sawtoothing series should
# not move a delay distribution by a quarter.  Weights and the other two arms are held.
CASE_MIX = [(0.545,  8.6,  4.6),  # live case-finding: onset -> alert -> sample -> sitrep
            (0.330, 12.6,  5.5),  # detection at or after death (0.496 die x ~0.65 community)
            (0.125, 45.0, 30.0)]  # retrospective case-finding / reconciliation
# DEATHS: the in-care component is cut again 0.315 -> 0.305 and the community arm raised
# 0.630 -> 0.640.  Resolutions (deaths + recoveries) collapsed 436 -> 325, the lowest in six
# weeks, and recoveries 150 -> 100: far fewer people left the care pipeline at all, so fewer
# of the week's deaths can have been in-care deaths.  The counter-signal is that the death
# SHARE of resolutions rose to 0.692, a series high - but that share is deaths/(deaths +
# recoveries) and so is pushed up by the collapse in recoveries, not only by in-care deaths;
# the move is therefore kept to one percentage point.  Means and the retrospective tail held.
DEATH_MIX = [(0.305,  2.0, 1.3),  # death in care of an already-confirmed case
             (0.640,  5.8, 3.4),  # community death needing post-mortem confirmation
             (0.055, 35.0, 25.0)] # retrospective reconciliation
# SHARED_LOGSD RAISED 0.22 -> 0.26, the widest it has been.  Three reasons, all new:
#   (i) TWO of the cohort's seven days are beyond the anchor, against one last round, and one
#       of those two (2026-12-19) is a day whose confirmed counts could not be extracted from
#       the sitrep at all.
#   (ii) The standing warning behind this parameter - nowcasts of this family fail precisely
#       when reported incidence changes abruptly - is live again: weekly cases went
#       414 -> 490 -> 408 and weekly deaths 264 -> 286 -> 225, moves of +18%/-17% and
#       +8%/-21%.  Last round those moves were +2.7% and -3.6%.
#   (iii) The three case-pipeline signals have reversed direction between rounds (they said
#       FASTER last round and SLOWER this round), which is itself evidence that the delay
#       distribution is less stable than a point estimate implies.
# ---- NEW THIS ROUND: HOLIDAY ARRIVAL LAG ----------------------------------------------
# The cohort is 2026-12-14..12-20 and its reports arrive during 2026-12-21..12-27 (the +1
# week, which contains Christmas) and 12-28..01-03 (the +2 week, which contains New Year).
# A calendar slowdown in the reporting pipeline does not change WHETHER a report arrives, only
# WHEN - so it is implemented as a LAG on the evaluation time of the survival function, not as
# a change to the delay mixture: still_unreported at +k is evaluated at 7k - HOL_LAG_k days
# instead of 7k.  That construction keeps every scenario-level identity EXACT (it is still one
# monotone survival curve read at four increasing times) and keeps still_unreported
# non-increasing in k, while HOL_LAG_4 = 0 means the four-week-out figure is unaffected, which
# is right: a holiday defers reports by days, not by a month.
# Magnitude: the same weak in-repo natural experiment as in the Numbers section (Independence
# Day no dip, Parents' Day ~10%) plus US CDC's statement that holiday reporting-delay
# adjustments are possible but unexpected disruptions are harder to adjust for.  Cases get the
# larger lag because the case pipeline is the laboratory-dependent one; deaths, which are
# dominated by community deaths confirmed locally, get about two-thirds of it.
HOL_LAG_M_C, HOL_LAG_SD_C = 1.8, 1.5     # days, cases, truncated to [0, 5]
HOL_LAG_M_D, HOL_LAG_SD_D = 1.2, 1.2     # days, deaths
HOL_LAG_DECAY             = 0.35         # share of the +1 lag that persists into +2
SHARED_LOGSD, COMP_LOGSD, DIR_CONC = 0.26, 0.12, 50.0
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
WC_, AGE_C = cohort_weights(math.log(GH_C)/7.0)     # cases ghat 0.96167 -> -0.5555%/day
WD_, AGE_D = cohort_weights(math.log(GH_D)/7.0)     # deaths ghat 0.96922 -> -0.4472%/day

def late_scenarios(mix, dayw, hol_m, hol_sd):
    unrep, late, still = [], [[] for _ in range(4)], [[] for _ in range(4)]
    base_w = [m[0] for m in mix]
    for _ in range(N_SCEN):
        hl = max(0.0, min(5.0, hol_m + hol_sd*norm()))
        lags = [hl, hl*HOL_LAG_DECAY, 0.0, 0.0]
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
        u0 = surv(0.0); sk = [surv(7.0*(k+1) - lags[k]) for k in range(4)]
        unrep.append(u0); prev = u0
        for k in range(4):
            late[k].append(prev - sk[k]); still[k].append(sk[k]); prev = sk[k]
    return unrep, late, still

lr_rows = []; MAXERR = 0.0; LR_MED = {}
for metric, mix, dayw, hm, hs in (("cases", CASE_MIX, WC_, HOL_LAG_M_C, HOL_LAG_SD_C),
                                  ("deaths", DEATH_MIX, WD_, HOL_LAG_M_D, HOL_LAG_SD_D)):
    unrep, late, still = late_scenarios(mix, dayw, hm, hs)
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
TAG = "2026-12-22"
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
print(f"PRE-holiday weekly-equiv cases  {[round(x,2) for x in PRE_WK_C]}")
print(f"holiday central multipliers {[round(x,5) for x in HOL_MULT_CENTRAL]} borrow {HOL_BORROW}")
print(f"PRE-holiday block counts cases  {[round(x,1) for x in PRE_N_C]} -> POST {[round(x,1) for x in POST_N_C]}")
print(f"central weekly-equiv cases  {[round(x,2) for x in CENTRAL_WK_C]}")
print(f"rho central {[round(x,5) for x in RHO_CENTRAL]}")
print(f"PRE-holiday weekly-equiv deaths {[round(x,2) for x in PRE_WK_D]}")
print(f"PRE-holiday block counts deaths {[round(x,1) for x in PRE_N_D]} -> POST {[round(x,1) for x in POST_N_D]}")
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
_w12c = [blk(DC, ANCHOR_DATE-dt.timedelta(days=7*i+6), ANCHOR_DATE-dt.timedelta(days=7*i)) for i in range(12)]
_w12d = [blk(DD, ANCHOR_DATE-dt.timedelta(days=7*i+6), ANCHOR_DATE-dt.timedelta(days=7*i)) for i in range(12)]
DC12 = sum(_w12d)/sum(_w12c)   # 12-week ratio-of-sums, computed from the series
print(f"underreporting medians: cases r={qtl(rc,0.5):.4f} deaths r={qtl(rd,0.5):.4f} "
      f"ratio={qtl(rc,0.5)/qtl(rd,0.5):.4f} implied true CFR on cumulative "
      f"{ANCHOR_DEATHS/ANCHOR_CASES*qtl(rc,0.5)/qtl(rd,0.5):.4f} (reported {ANCHOR_DEATHS/ANCHOR_CASES:.5f})")
print(f"implied true weekly flows: cases {L0_CASES/qtl(rc,0.5):.0f}/wk deaths {L0_DEATHS/qtl(rd,0.5):.0f}/wk "
      f"flow CFR {(L0_DEATHS/qtl(rd,0.5))/(L0_CASES/qtl(rc,0.5)):.4f}; "
      f"on the 12-week ratio-of-sums D/C {DC12:.5f} instead: {DC12*qtl(rc,0.5)/qtl(rd,0.5):.4f}")
print(f"late-reporting medians: " + " ".join(f"{k}={v:.3f}" for k,v in LR_MED.items()))
for metric in ("cases","deaths"):
    r_ = qtl(rc,0.5) if metric=="cases" else qtl(rd,0.5)
    print(f"  cohort true {metric} reported by +k:  " +
          " ".join(f"+{k+1}={r_*(1-LR_MED[(metric,'still',k)]):.3f}" for k in range(4)))

# --- regime-conditional exposure: how section 5 feeds section 6 -----------------------
print("\nREGIME-CONDITIONAL EXPOSURE at +4 (cases), and Uganda's conditional importation:")
_br_c = BRANCH["cases"]; _m4 = 4*math.log(GH_C); _mrg4 = STEEPER_MRG*4
_reg = [regime(math.log(max(p[0][3],1e-9)/L0_CASES), _m4, _mrg4, _br_c) for p in paths]
_cum4 = [sum(p[2]) for p in paths]
for _r in ("continued_trend","plateau","peak_decline","reacceleration"):
    _idx = [i for i,x in enumerate(_reg) if x == _r]
    if not _idx: continue
    _ex = sorted(_cum4[i] for i in _idx)
    _ug = [SP_UG4[j] for j in range(len(SP_UG4)) if _reg[SP_PATH_IDX[j]] == _r]
    print(f"   {_r:16s} share {len(_idx)/len(paths):.3f}  median 4-week cumulative new cases "
          f"{qtl(_ex,0.5):.0f}  Uganda imported by +4 | regime = {sum(_ug)/max(len(_ug),1):.3f}")
print(f"   ALL PATHS            share 1.000  median 4-week cumulative new cases "
      f"{qtl(sorted(_cum4),0.5):.0f}  Uganda imported by +4 = {P_IMP['Uganda'][3]:.3f}")
