#!/usr/bin/env python3
"""
2026 Bundibugyo virus disease outbreak - DR Congo
COMBINED forecast set for forecast_date 2026-11-24 (information cutoff 2026-11-24T01:00Z).

Produces, on ONE shared frame, all five deliverables:
  forecasts/all/numbers/2026-11-24_full.csv               (16 rows)
  forecasts/all/turning_points/2026-11-24_full.csv        (40 rows)
  forecasts/all/spread/2026-11-24_full.csv                (80 rows)
  forecasts/all/underreporting/2026-11-24_full.csv        ( 6 rows)
  forecasts/all/future_underreporting/2026-11-24_full.csv (18 rows)

EVERY current-outbreak NATIONAL count is read from data/processed/DRC_numerical_data_daily.csv
(Uganda's 2026 cases from data/processed/uganda/).  The ONE web-sourced current-outbreak
input is the PROVINCIAL split of the national increment over 2026-11-08..11-16 (ECDC event
update of 2026-11-19, cited in section 4 below); its eight provincial cumulative figures sum
EXACTLY to the in-repo national cumulative of 11,504 at 2026-11-16, and its increments sum
EXACTLY to the in-repo increment of 584.  It drives only the bloc mechanism, whose weight
W_BLOC is cut to 0.12 this round, and the spillover corridor weights.

NOTE: the anchor is a FRIDAY this round (2026-11-20), not a Saturday.  Every weekly
estimator, the g-hat series, the post-peak origin set and the peak week are therefore
re-aligned to Friday-ending (Sat..Fri) weeks, all derived in code from ANCHOR_DATE.

Every judgment call is a NAMED, documented parameter below.  Pure stdlib (no numpy).

Run: python3 -I reasoning/code/all_forecast_full_2026-11-24.py
"""
import csv, math, random, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261124
random.seed(SEED)

# =====================================================================================
# 0. SHARED FRAME  (identical in every CSV that carries the field)
# =====================================================================================
FORECAST_DATE = dt.date(2026, 11, 24)          # pipeline runtime contract (a Tuesday)
CUTOFF        = dt.date(2026, 11, 24)          # information cutoff 2026-11-24T01:00Z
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
ANCHOR_DATE   = obs[-1]["date"]                        # 2026-11-20 (FRIDAY)
ANCHOR_CASES  = obs[-1]["cases"]                       # 11762
ANCHOR_DEATHS = obs[-1]["deaths"]                      # 5775
ANCHOR_REC    = obs[-1]["rec"]                         # 3240
ANCHOR_ISO    = obs[-1]["iso"]                         # 2036

def daily(metric):
    """Daily increments; an observed cumulative pair spanning a gap is a BLOCK total,
    allocated evenly across the gap days (no trend fill).  At this cutoff 2026-10-07/08
    are blank for both metrics and the 2026-11-02 row is absent entirely, so the
    2026-11-01 -> 2026-11-03 pair is a two-day block.  Every Friday-ending weekly total used
    below is a difference of two OBSERVED cumulative values (11-20, 11-13, 11-06, 10-30,
    10-23, 10-16, 10-09, 10-02 are all present), so no weekly estimator depends on this
    allocation at all."""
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
# This round the +1 block is NINE days (2026-11-21..11-29) and contains TWO Saturdays and
# TWO Sundays, so the profile matters more than usual.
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
HOR = sundays_after(FORECAST_DATE, 4)                     # 11-29, 12-06, 12-13, 12-20
DFA = [(h - ANCHOR_DATE).days for h in HOR]               # 9, 16, 23, 30
CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday()+1) % 7)  # 2026-11-22
BLOCK_LO = [ANCHOR_DATE + dt.timedelta(days=1)] + [h + dt.timedelta(days=1) for h in HOR[:-1]]
EXPC = [expo(MC, lo, h) for lo, h in zip(BLOCK_LO, HOR)]  # DOW exposure, cases
EXPD = [expo(MD, lo, h) for lo, h in zip(BLOCK_LO, HOR)]  # DOW exposure, deaths

# =====================================================================================
# 2. LEVEL READ AT THE ANCHOR  (named estimators + named weights)
# =====================================================================================
# The anchor is a FRIDAY, so the trailing 7 / 14 / 28 days are exactly 1 / 2 / 4 complete
# Sat-Fri weeks: m7, m14, m28 still need NO day-of-week correction, they are simply aligned
# to Friday rather than Saturday.  Both cross-checks are derived, not typed.
COHORT_LO  = ANCHOR_DATE - dt.timedelta(days=ANCHOR_DATE.weekday())      # Mon of the partial week
MONSUN_HI  = ANCHOR_DATE - dt.timedelta(days=(ANCHOR_DATE.weekday()+1) % 7)  # last complete Sun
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
    EST[name]["cohort"] = wk_equiv(dmap, mult, COHORT_LO, ANCHOR_DATE)   # cross-check only
    EST[name]["monsun"] = blk(dmap, MONSUN_LO, MONSUN_HI)                # cross-check only

# ---- JUDGMENT CALL: estimator weights ------------------------------------------------
# Moved 0.50/0.15/0.13/0.22 -> 0.55/0.13/0.12/0.20.  The backtest over every daily origin
# (all_forecast_evidence_2026-11-24.py, "blend_backtest") shows, for a FOURTH consecutive
# round, that m7-heavier blends have smaller |bias| at every horizon for BOTH metrics in
# BOTH the full-history and the post-peak sample (post-peak k=1 bias: 0.50-blend -0.0382,
# 0.55-blend -0.0369, 0.70-blend -0.0335, m7-only -0.0245), with RMS differences inside
# Monte-Carlo noise.  m7-only has the smallest bias but the largest k=1 RMS, so the move is
# again made small.  It is IMMATERIAL this round: it shifts L0_cases by -0.07%
# (449.89 -> 449.58), because m7 (446) and prev7 (438) are 1.8% apart.
LEVEL_W = dict(m7=0.55, prev7=0.13, m14=0.12, m28=0.20)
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
# PEAK WEEK, DERIVED (not typed): the argmax of the anchor-aligned (Friday-ending) weekly
# case series over the last 16 weeks.  On this alignment that is w/e 2026-08-14 (cases 634,
# deaths 356), the Friday analogue of the Saturday-aligned 2026-08-15 peak used in every
# previous round.  The 16-week window deliberately excludes the Friday week ending
# 2026-07-24 (808), which is inflated by the 2026-07-22 bulk reconciliation (+369 in one
# day) and is a register event, not an epidemic peak.
_W16 = [(ANCHOR_DATE - dt.timedelta(days=7*i),
         blk(DC, ANCHOR_DATE - dt.timedelta(days=7*i+6), ANCHOR_DATE - dt.timedelta(days=7*i)))
        for i in range(16)]
PEAK_WE = max(_W16, key=lambda t: t[1])[0]      # 2026-08-14 (Friday)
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
# alpha = 0 is RETAINED for a FOURTH round, and it matters MORE this round because the
# measured ghat_cases has steepened to 0.9732 (-2.7%/week) from 0.9863.  The phase-split
# regression in all_forecast_evidence_2026-11-24.py (n = 128 daily origins) shows the slope
# of realised forward weekly growth on ln(ghat) is NEGATIVE at every horizon for cases
# (-0.329 at k=1, R2 0.019) and ~0 for deaths; the "decline" bin (ghat < 0.98) has been
# followed by +3.8%/week at k=1 and +4.6%/week at k=2.  In this series a weak growth read
# has been followed by a REBOUND.  So the measured ghat is used ONLY as the turning-point
# reference regime, never as a forward rate.
# What IS used is the measured bias of the ADOPTED level blend over POST-PEAK origins on the
# anchor weekday, shrunk by half because the sample is selected with hindsight on
# "post-peak" and because the last six Friday-weeks (501,461,538,464,438,446) are flat to
# mildly declining rather than falling steadily.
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
# LEVEL_LOGSD HELD at 0.070.  m7 = 446, prev7 = 438, m14 = 442 and the last complete Mon-Sun
# week (442) sit inside a 1.8% range; only m28 (471.5) is higher, and it still carries the
# 538 week ending 10-30.  That is a touch wider than last round's 1.1% but still tight, and
# there is an offsetting reason NOT to cut further: the suspect-isolation census nearly
# DOUBLED in two weeks (weekly mean 1,009.8 -> 1,125.3 -> 1,812.1) with several repeated
# carried-forward daily values, so the surveillance pipeline behind the level is visibly
# unstable even though the confirmed series itself is clean.
LEVEL_LOGSD   = 0.070

# ---- bloc structure --------------------------------------------------------------------
# PROVINCIAL COMPOSITION, REFRESHED THIS ROUND and reconciled against the repo TO THE UNIT.
#   ECDC "Ebola disease caused by Bundibugyo virus - multi-country" event updates:
#     2026-11-09 (data to 2026-11-07): Ituri 7,614 / Nord-Kivu 2,697 / Haut-Uele 486;
#        national 10,920 = the in-repo 2026-11-07 row  => "other" = 123.
#     2026-11-19 (data to 2026-11-16): Ituri 7,911 / Nord-Kivu 2,925 / Haut-Uele 532 /
#        Tshopo 108 / Bas-Uele 13 / Nord Ubangi 10 / Sud-Kivu 3 / Sud Ubangi 2.
#        Those EIGHT figures sum to 11,504 = the in-repo 2026-11-16 row, exactly; the eight
#        provincial death figures (3,738 / 1,623 / 229 / 33 / 4 / 1 / 1 / 1) sum to 5,630 =
#        the in-repo 2026-11-16 deaths, exactly.  68 of 178 health zones.
#   => increments over the NINE days 2026-11-08..11-16: Ituri +297, Nord-Kivu +228,
#      Haut-Uele +46, other +13  ->  584 = 11,504 - 10,920 = the in-repo increment, TO THE
#      UNIT.  The web split is reconciled against the repo, never a competing count.
#   Previous window, carried from the 2026-11-17 round (same ECDC series): the SIX days
#      2026-11-02..11-07 gave Ituri +183, Nord-Kivu +179, other +26, total 388 = the
#      in-repo increment for those days.
# Both windows are converted to weekly equivalents with the SAME day-of-week profile used
# everywhere else, and the growth ratio is annualised over the exposure-weighted separation
# of the two window centroids -- all derived here, nothing typed.
PROV_A = dict(I=183.0, N=179.0, O=26.0)        # 2026-11-02 (Mon) .. 2026-11-07 (Sat)
PROV_B = dict(I=297.0, N=228.0, O=59.0)        # 2026-11-08 (Sun) .. 2026-11-16 (Mon)
WIN_A  = (dt.date(2026,11,2),  dt.date(2026,11,7))
WIN_B  = (dt.date(2026,11,8),  dt.date(2026,11,16))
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
SEP_WK = (_win_centroid(WIN_B) - _win_centroid(WIN_A))/7.0      # ~1.07 weeks
WKQ_A = {k: PROV_A[k]/EXP_A for k in PROV_A}                    # weekly-equivalent levels
WKQ_B = {k: PROV_B[k]/EXP_B for k in PROV_B}
MEAS_G = {k: (WKQ_B[k]/WKQ_A[k])**(1.0/SEP_WK) for k in PROV_A}
# Shares of the FRESH window-B increment (the composition actually in force now):
S_ITURI_M, S_ITURI_SD = PROV_B["I"]/sum(PROV_B.values()), 0.040   # 0.5086 (was 0.4716)
S_OTHER_M, S_OTHER_SD = PROV_B["O"]/sum(PROV_B.values()), 0.018   # 0.1010 (was 0.0671)
# W_BLOC CUT AGAIN, 0.20 -> 0.12.  The provincially-implied NATIONAL weekly growth has now
# read +0.5% (round 2026-11-10), -8.7% (round 2026-11-17) and +1.9% (this round), against a
# national series that moved +0.7%, +1.8% and is flat-to-slowly-falling throughout.  A
# mechanism whose one-week national signal swings by ten percentage points between rounds,
# in both directions, is close to uninformative for the national total; what the provincial
# data ARE good for is the COMPOSITION (used for the spillover corridor weights in section 6
# and for the composition-implied death-to-case ratio), and that is where the weight goes.
# The two main blocs have also stopped moving in lockstep: Ituri is now RISING (+6.3%/wk)
# while Nord-Kivu FALLS hard (-15.1%/wk), the opposite of last round's 0.9268 vs 0.9264.  The
# per-bloc innovation sds are raised accordingly; the regime-shock mixture stays exactly
# symmetric because divergence is not direction.
SHRINK_MAIN  = 0.20
SHRINK_OTHER = 0.10
G_ITURI = 1.0 + SHRINK_MAIN *(MEAS_G["I"]-1.0)
G_NKIVU = 1.0 + SHRINK_MAIN *(MEAS_G["N"]-1.0)
G_OTHER = 1.0 + SHRINK_OTHER*(MEAS_G["O"]-1.0)
G_ITURI_SD, G_NKIVU_SD, G_OTHER_SD = 0.085, 0.105, 0.170
AR_MEMORY   = 0.72                              # week-to-week persistence of a bloc's growth
W_BLOC      = 0.12                              # 0.20 -> 0.12 (see above)
SHOCK_UP    = dict(I=0.09, N=0.09, O=0.10)
SHOCK_DN    = dict(I=0.09, N=0.09, O=0.10)
SHOCK_UP_M, SHOCK_UP_S = 0.28, 0.14
SHOCK_DN_M, SHOCK_DN_S = 0.25, 0.12
STRUCT_STEP = 0.100                             # week-k structural RW step sd = STRUCT_STEP*sqrt(k)
# P_REPORT_SHOCK RAISED 0.15 -> 0.17.  Three reasons, all two-sided: (i) the suspect-
# isolation census nearly doubled in two weeks (1,009.8 -> 1,812.1 weekly mean) while
# confirmations stayed flat, so confirmations per isolation-day fell to 0.0352, a series low
# by a wide margin and far below the previous low of 0.0534 -- a much larger pending pool
# that can either release or stall; (ii) several daily isolation values are repeated
# verbatim (1681,1681 and 1743,1743), a carry-forward artifact in the newest rows; (iii) the
# publication lag at this cutoff is FOUR days (anchor 2026-11-20 against a 2026-11-24
# cutoff) rather than the usual three, and Africa CDC reported on 2026-11-15 that DRC health
# workers have gone unpaid for months with only $1.3bn of $2.9bn pledged funding released --
# a named, documented risk to reporting continuity in both directions.
P_REPORT_SHOCK = 0.17
BACKLOG_LO, BACKLOG_HI = 1.12, 1.50             # ECDC still records DRC case/death data as
GAP_LO, GAP_HI         = 0.68, 0.92             # "under continuous review and harmonisation"
BORROW = 0.45                                   # share of a block's artifact borrowed back next block
OBS_LOGSD_C, OBS_LOGSD_D = 0.098, 0.112
WIDEN_RHO = 0.60                                # share of the widen VARIANCE that is persistent

# ---- deaths: cases x a mean-reverting reported death-to-case ratio ---------------------
# THE CENTRAL JUDGMENT OF THE ROUND, AND IT MOVES.  Last round assumed the anchor week's
# reported D/C of 0.5373 was an excursion that would revert toward 0.505; it did NOT revert
# (the Friday-aligned weeks read 0.5259, 0.5251, 0.5448) and deaths came in ABOVE the
# published median for a second consecutive round (+1 log error +0.039 this round, +0.047
# last round).  The target is therefore RAISED 0.505 -> 0.513 and the persistence phi RAISED
# 0.35 -> 0.45, so less of the current elevation is given back.
# The reads being balanced:
#   structural, pointing DOWN: AR(1) on 14 Friday-ending ln(D/C) gives a long run of 0.5024
#     with beta = -0.325 (anti-persistent: a high week has been followed by a LOW one; from
#     the current 0.5448 it would predict 0.489 next week); 12-week mean 0.5018; 12-week
#     ratio-of-sums 0.5008; and the composition-implied value, weighting the ECDC provincial
#     CUMULATIVE CFRs (Ituri 3,738/7,911 = 0.4725, Nord-Kivu 1,623/2,925 = 0.5549,
#     Haut-Uele 229/532 = 0.4305, Tshopo 33/108 = 0.3056) by the fresh incidence shares, is
#     0.4982 -- LOWER than last round's 0.5048, because the high-CFR Nord-Kivu share fell
#     from 46.1% to 39.0%.
#   empirical, pointing UP: the last four Friday-weeks average 0.5175 and the last three
#     0.5319; the ECDC window increment itself has D/C = 307/584 = 0.5257, with Nord-Kivu's
#     incremental D/C at 145/228 = 0.636.
#   structural, pointing UP and decisive for the gap: deaths LAG cases by ~9.3 days, so in a
#     declining epidemic the CONTEMPORANEOUS D/C overstates the lagged case-fatality ratio by
#     ghat^-1.3.  At ghat_cases = 0.9732 that is a +3.5% bias, i.e. a lagged ratio of
#     0.5448 x 0.9732^1.3 = 0.5260 shows up as 0.5448 contemporaneously.  As long as the
#     decline persists, so does the gap -- which is exactly why the target is NOT returned to
#     the ~0.500 cluster.
DC_TARGET_M, DC_TARGET_SD = 0.513, 0.032
DC_PHI_M,   DC_PHI_SD     = 0.45, 0.25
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
DEATH_REV_LO, DEATH_REV_HI = 50.0, 320.0        # held: four clean weeks have now accrued,
                                                # but the documented +314 Ituri harmonisation
                                                # of 2026-10-31 still sets the magnitude
# ---- interval-width calibration targets (predictive log-sd of weekly-equivalent `new`) --
# Two changes, both derived.
# (1) The targets are now a LINEAR FUNCTION OF days_from_anchor, fitted to last round's
#     published targets at dfa 8/15/22/29, and evaluated at THIS round's dfa 9/16/23/30.
#     The +1 bridging block is nine days, not eight, so it carries about one extra day of
#     forecast uncertainty and the +1 target must grow with it; the slope is last round's own
#     (+0.0109/day cases, +0.0115/day deaths, i.e. +0.076 and +0.081 per week).
# (2) A single further narrowing factor of 0.97.  The backtest in
#     all_forecast_evidence_2026-11-24.py now scores SIXTEEN rounds whose +1 block is fully
#     observed (the nine pre-2026-09-28-schema rounds included, filtered to their DRC rows):
#         cases  mean log err -0.009, RMS log err 0.193, RMS(z) 0.772, 90% coverage 15/16
#         deaths mean log err -0.010, RMS log err 0.206, RMS(z) 0.745, 90% coverage 16/16
#     31 of 32 published +1 intervals have contained the outturn where ~28.8 were expected,
#     and the sampling sd of RMS(z) at n = 16 is ~0.18, so 0.77 is ~1.3 sd from calibrated.
#     The point estimate would license x0.77; a 3% cut is taken instead, because (a) the
#     evidence is still weak, (b) under-coverage is the costlier error, and (c) the
#     suspect-isolation census has just doubled, which is a live reason for the level to be
#     less certain than the record implies.  A third consideration pushes the same way: the
#     realised +1 regime has been `continued_trend` for BOTH metrics in each of the last two
#     rounds, which each round ranked only third -- a narrower predictive distribution puts
#     more mass in the (narrow) continued_trend band, so a small narrowing also improves the
#     turning-point table.
TGT_SLOPE_C = (0.409 - 0.180)/21.0
TGT_SLOPE_D = (0.470 - 0.228)/21.0
TGT_CAL     = 0.97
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
# REFRESHED on the ECDC 2026-11-19 provincial composition (reconciled to the repo above).
# Shares of the 584 new confirmed cases over 2026-11-08..11-16:
#     Ituri 50.9%  Nord-Kivu 39.0%  Haut-Uele 7.9%  all other provinces 2.2%
# against 47.2% / 46.1% / 4.9% / 1.8% in the previous window.  Four weights move, each with
# a provincial reason:
#   South Sudan 0.260 -> 0.285: Haut-Uele's share of current incidence rose 4.9% -> 7.9% and
#     its health zones affected rose to 8 of 13 (ECDC 2026-11-19); WHO DON618 names Dungu, on
#     the South Sudan border, as the zone raising cross-border risk; and Africa CDC's list of
#     ten at-risk countries singles out South Sudan as especially vulnerable because of
#     conflict and humanitarian constraints (Daily Sabah / Africa CDC, 2026-10-30).
#   Rwanda      0.160 -> 0.155: the Nord-Kivu share FELL 46.1% -> 39.0% and that bloc is the
#     fastest-falling of the three (-16%/week); the active caseload remains Beni/Butembo/
#     Mandima, ~250-350 km north of Goma-Rubavu.  Sud-Kivu's 3 cases in 1 health zone are the
#     only countervailing datum and are too small to outweigh it.
#   CAR         0.130 -> 0.140: Bas-Uele (13 cases, 4 of 11 health zones), Nord Ubangi (10, 2
#     of 11) and Sud Ubangi (2, 1 of 16) all now have confirmed cases on CAR's border, and
#     the "other" bloc is the fastest-growing of the three.
#   Burundi     0.060 -> 0.065: Sud-Kivu has entered the table (3 cases, 1 health zone), and
#     Uvira-Gatumba is a busy crossing out of Sud-Kivu.
# No other weight has a provincial basis to move.  Each weight keeps a ~0.02 floor for
# long-range internal mobility.
W_I = {"Uganda":1.000,"South Sudan":0.285,"Rwanda":0.155,"Central African Republic":0.140,
       "Republic of the Congo":0.060,"Burundi":0.065,"Tanzania":0.035,"Zambia":0.028,
       "Angola":0.022}
# posture: a forward multiplier for border measures on record.
#   Uganda 0.85 HELD.  ECDC's 2026-11-09 update records that Uganda "maintains entry
#     screening and temporary travel bans to and from DRC"; the 2026-11-19 update does not
#     mention travel measures at all, which is absence of evidence, not evidence of removal.
#     The Africa CDC ministerial of 2026-10-30, at which 40+ ministers agreed to keep borders
#     OPEN and monitor movement rather than close, PRE-dates the ECDC statement, so it does
#     not override it.  Volume down, detection up -> a moderate net cut, not an elimination.
#   South Sudan 1.05 -> 1.08.  WHO AFRO records a Kampala meeting of DRC, Uganda and South
#     Sudan health ministers on joint surveillance at border crossings, information sharing
#     and rapid alert systems, with IOM supporting points of entry along the DRC-Uganda-South
#     Sudan corridors.  Stronger screening makes an importation MORE likely to become a
#     confirmed REPORTED case, which is precisely the event being forecast.
#   Rwanda 1.05 held; all others 1.00.
POSTURE = {c: 1.00 for c in NEIGHBOURS}
POSTURE["Uganda"] = 0.85; POSTURE["South Sudan"] = 1.08; POSTURE["Rwanda"] = 1.05
# q_i = P(at least one locally-acquired confirmed case | an importation).  UNCHANGED.  The
# external corroboration is unchanged too: Kenya's single importation (which travelled from
# DRC via Uganda) produced eight further confirmed cases before containment, and ECDC's
# 2026-11-19 update records Kenya at 9 cases / 2 deaths with all contacts cleared and
# Nigeria's 62 contacts cleared on 2026-11-11 -- both chains are closed.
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
# Cases 0.610 -> 0.615, deaths 0.740 -> 0.738, dispersion 0.625 -> 0.645.
# LAST ROUND'S DOWNWARD NUDGE IS PARTLY REVERSED, because the signal it rested on reversed:
#   * contact-tracing follow-up completeness in the affected provinces is back to 81.6%
#     (ECDC event update 2026-11-19, data to 2026-11-16) from 69.8% ten days earlier
#     (ECDC 2026-11-09) and against 84% on 2026-11-03 and 83.4% on 2026-09-23 (WHO DON618).
#     Last round cut the case rate 0.620 -> 0.610 on the 69.8%; that cut is half taken back.
#   * COUNTERWEIGHT, and it is new and quantified: Africa CDC reported on 2026-11-15 that
#     MORE THAN 80% OF NEW CASES ARISE OUTSIDE KNOWN CONTACT LISTS and that more than 65% of
#     deaths occur in the community rather than in health centres.  Following the listed
#     contacts well is not the same as listing the right contacts; a detection net that finds
#     four cases in five outside its own contact lists is a net that depends on care-seeking
#     and community alerts, which is the signature of substantial permanent loss.
#   * the confirmation yield fell again, to 0.0352 per isolation-day, while the suspect
#     census nearly doubled.  As in every previous round this is ambiguous between "wider
#     net" (ascertainment up) and "longer queue" (delay up, section 8's business), so it is
#     NOT used to move the level in either direction.
#   * ECDC repeats, on 2026-11-19, that "it is likely that the outbreak in DRC is larger than
#     currently reported"; Africa CDC adds that only $1.3bn of $2.9bn pledged has been
#     released and that health workers have gone unpaid for months.
#   * deaths move the other way by a hair (0.740 -> 0.738) because the community-death share
#     has risen above 65%: a larger share of deaths now occurs where confirmation is hardest.
# DISPERSION WIDENED 0.625 -> 0.645: the one measurable ascertainment input has read
# 84% -> 69.8% -> 81.6% in three successive ECDC updates covering about two and a half
# weeks.  Either the metric is noisy or the system is volatile; on either reading the LEVEL
# is less well known than a narrower band would claim.
R_CASES_MED  = 0.615      # median case reporting rate (ever reported / true)
R_LOGIT_SD   = 0.645
R_DEATHS_MED = 0.738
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
# 8. LATE REPORTING  (cohort = the 7 days ending current_week_ending = 2026-11-16..11-22)
# =====================================================================================
# CASES.  The fast live-case-finding component is cut again, 0.555 -> 0.530, and slowed
# 8.0 -> 8.6 d; the at-or-after-death component is raised 0.325 -> 0.335; the retrospective
# tail is raised 0.120 -> 0.135.  Three signals, two in-repo and one web:
#   (i) the suspect-isolation census rose from a weekly mean of 1,125.3 to 1,812.1 (+61%, and
#       +80% over two weeks) while confirmations were flat at 446, so mean residence time in
#       the suspect pool rose by roughly the same proportion and confirmations per
#       isolation-day hit 0.0352 against a previous series low of 0.0534.  That is the most
#       direct read available on a LENGTHENING onset->confirmation delay -- right-truncation
#       that will backfill, which belongs here and not in section 7.
#   (ii) Africa CDC, 2026-11-15: more than 80% of new cases arise OUTSIDE known contact
#       lists.  A case not found through contact tracing is found later -- through
#       care-seeking or at death -- so mass moves from the live arm into the death arm.
#   (iii) ECDC, 2026-11-19: DRC case and death data remain under continuous review and
#       harmonisation; Africa CDC adds unpaid health workers and a funding shortfall, both of
#       which lengthen the retrospective tail rather than removing records.
# The death-arm weight also has a structural check: 5,775/11,762 = 49.1% of confirmed cases
# have died and >65% of deaths are community deaths, so ~0.491 x 0.65 = 32% of confirmed
# cases are plausibly first detected at or after death; 0.335 sits just above that.
CASE_MIX = [(0.530,  8.6,  4.6),  # live case-finding: onset -> alert -> sample -> sitrep
            (0.335, 12.6,  5.5),  # detection at or after death (0.491 die x 0.65 community)
            (0.135, 45.0, 30.0)]  # retrospective case-finding / reconciliation
# DEATHS.  The community component is raised 0.630 -> 0.640 and the in-care component cut
# 0.320 -> 0.305, because the community-death share has risen from the 63.7% of WHO DON622
# (2026-10-07..10-20) to "more than 65%" (Africa CDC, 2026-11-15); the community mean is
# slowed 5.7 -> 5.8 d for the same reason.  The retrospective tail is raised 0.050 -> 0.055
# on the funding/payroll disruption and the standing harmonisation language.
DEATH_MIX = [(0.305,  2.0, 1.3),  # death in care of an already-confirmed case (~34%)
             (0.640,  5.8, 3.4),  # community death needing post-mortem confirmation (~65%)
             (0.055, 35.0, 25.0)] # retrospective reconciliation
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
TAG = "2026-11-24"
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
