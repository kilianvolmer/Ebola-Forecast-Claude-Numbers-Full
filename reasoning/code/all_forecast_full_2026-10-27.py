#!/usr/bin/env python3
"""
2026 Bundibugyo virus disease outbreak - DR Congo
COMBINED forecast set for forecast_date 2026-10-27 (information cutoff 2026-10-27T00:00Z).

Produces, on ONE shared frame, all five deliverables:
  forecasts/all/numbers/2026-10-27_full.csv               (16 rows)
  forecasts/all/turning_points/2026-10-27_full.csv        (40 rows)
  forecasts/all/spread/2026-10-27_full.csv                (80 rows)
  forecasts/all/underreporting/2026-10-27_full.csv        ( 6 rows)
  forecasts/all/future_underreporting/2026-10-27_full.csv (18 rows)

Every current-outbreak count is read from data/processed/DRC_numerical_data_daily.csv.
Every judgment call is a NAMED, documented parameter below. Pure stdlib (no numpy here).

Run: python3 -I reasoning/code/all_forecast_full_2026-10-27.py
"""
import csv, math, random, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261027
random.seed(SEED)

# =====================================================================================
# 0. SHARED FRAME  (identical in every CSV that carries the field)
# =====================================================================================
FORECAST_DATE = dt.date(2026, 10, 27)          # pipeline runtime contract
CUTOFF        = dt.date(2026, 10, 27)          # information cutoff 2026-10-27T00:00Z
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
ANCHOR_DATE   = obs[-1]["date"]                        # 2026-10-24 (Saturday)
ANCHOR_CASES  = obs[-1]["cases"]                       # 9964
ANCHOR_DEATHS = obs[-1]["deaths"]                      # 4841
ANCHOR_REC    = obs[-1]["rec"]

def daily(metric):
    pts = [(r["date"], r[metric]) for r in rows if r[metric] is not None]
    out = {}
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        n = (d1 - d0).days
        for j in range(1, n + 1):
            out[d0 + dt.timedelta(days=j)] = (v1 - v0) / n      # blocks allocated evenly
    return out
DC, DD = daily("cases"), daily("deaths")

DOW_WIN = 70                                   # days used for the day-of-week profile
def dow_mult(dmap):
    tot = [0.0]*7; cnt = [0]*7
    for d, v in dmap.items():
        if ANCHOR_DATE - dt.timedelta(days=DOW_WIN-1) <= d <= ANCHOR_DATE:
            tot[d.weekday()] += v; cnt[d.weekday()] += 1
    m = [tot[i]/cnt[i] for i in range(7)]; gm = sum(m)/7
    return [x/gm for x in m]
MC, MD = dow_mult(DC), dow_mult(DD)

def blk(dmap, lo, hi):
    s = 0.0; d = lo
    while d <= hi:
        s += dmap[d]; d += dt.timedelta(days=1)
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
HOR = sundays_after(FORECAST_DATE, 4)                     # 11-01, 11-08, 11-15, 11-22
DFA = [(h - ANCHOR_DATE).days for h in HOR]               # 8, 15, 22, 29
CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday()+1) % 7)  # 2026-10-25
BLOCK_LO = [ANCHOR_DATE + dt.timedelta(days=1)] + [h + dt.timedelta(days=1) for h in HOR[:-1]]
EXPC = [expo(MC, lo, h) for lo, h in zip(BLOCK_LO, HOR)]  # DOW exposure, cases
EXPD = [expo(MD, lo, h) for lo, h in zip(BLOCK_LO, HOR)]  # DOW exposure, deaths

# =====================================================================================
# 2. LEVEL READ AT THE ANCHOR  (named estimators + named weights)
# =====================================================================================
COHORT_LO = dt.date(2026, 10, 19)              # Monday of the current (partial) week
LASTWK_LO, LASTWK_HI = dt.date(2026,10,12), dt.date(2026,10,18)   # last COMPLETE Mon-Sun week

EST = {}
for name, dmap, mult in (("cases", DC, MC), ("deaths", DD, MD)):
    EST[name] = dict(
        cohort = wk_equiv(dmap, mult, COHORT_LO, ANCHOR_DATE),                 # Mon-Sat, DOW-scaled
        lastwk = blk(dmap, LASTWK_LO, LASTWK_HI),                              # last full Mon-Sun week
        m14    = wk_equiv(dmap, mult, ANCHOR_DATE-dt.timedelta(days=13), ANCHOR_DATE),
        m28    = wk_equiv(dmap, mult, ANCHOR_DATE-dt.timedelta(days=27), ANCHOR_DATE),
        m7     = wk_equiv(dmap, mult, ANCHOR_DATE-dt.timedelta(days=6),  ANCHOR_DATE),
    )
# ---- JUDGMENT CALL: estimator weights -----------------------------------------------
# m7 (the trailing 7 days 10-18..10-24) is EXCLUDED from the weighted level: it contains
# Sunday 2026-10-18, whose 97 cases are ~30 above its day-of-week expectation because of a
# documented Saturday->Sunday reporting shift inside the PREVIOUS week (Sat 40 / Sun 97).
# Including that Sunday without its paired Saturday double-counts the shift.
LEVEL_W = dict(cohort=0.35, lastwk=0.25, m14=0.20, m28=0.20)
L0 = {m: sum(LEVEL_W[k]*EST[m][k] for k in LEVEL_W) for m in ("cases", "deaths")}
L0_CASES = L0["cases"]
L0_DEATHS_BLEND = L0["deaths"]        # cross-check only: a blend that averages over the step
DC_NOW = EST["deaths"]["cohort"] / EST["cases"]["cohort"]   # current reported death-to-case ratio
# Deaths are modelled as cases x the reported death-to-case ratio, so "now" for deaths is the
# smoothed case level times the CURRENT measured ratio.  This is the level the turning-point
# regimes are read against, and it reproduces the directly measured cohort-week level 283.1
# to within 1%.  The 4-estimator blend L0_DEATHS_BLEND (which averages the step away) is
# reported as a cross-check, not used.
L0_DEATHS = L0_CASES * DC_NOW

# =====================================================================================
# 3. CURRENT GROWTH  g-hat  (seven estimators per metric, each from its OWN series)
# =====================================================================================
def week_levels(dmap, mult, n):
    """n most recent weekly-equivalent levels, oldest first; last entry = the partial
    current week (Mon 10-19 .. Sat 10-24) scaled to a full week by DOW exposure."""
    out = []
    end = LASTWK_HI
    for i in range(n-1, 0, -1):
        hi = end - dt.timedelta(days=7*(i-1)); lo = hi - dt.timedelta(days=6)
        out.append(blk(dmap, lo, hi))
    out.append(wk_equiv(dmap, mult, COHORT_LO, ANCHOR_DATE))
    return out
PEAK_WE = dt.date(2026, 8, 16)                  # outbreak peak week (cases 640, deaths 367)
def ghat(dmap, mult):
    w = week_levels(dmap, mult, 9)              # 9 weekly levels, last one partial-scaled
    e = {}
    e["r7_7"]  = w[-1]/w[-2]
    e["w2"]    = ((w[-1]+w[-2])/(w[-3]+w[-4]))**0.5
    e["w3"]    = ((w[-1]+w[-2]+w[-3])/(w[-4]+w[-5]+w[-6]))**(1/3)
    e["w4"]    = ((w[-1]+w[-2]+w[-3]+w[-4])/(w[-5]+w[-6]+w[-7]+w[-8]))**0.25
    peak = blk(dmap, PEAK_WE-dt.timedelta(days=6), PEAK_WE)
    nwk  = (CURRENT_WEEK_ENDING - PEAK_WE).days/7
    e["postpeak"] = (w[-1]/peak)**(1/nwk)
    for tag, k in (("reg4", 4), ("reg6", 6)):
        ys = [math.log(v) for v in w[-k:]]; xs = list(range(k))
        mx = sum(xs)/k; my = sum(ys)/k
        sxx = sum((x-mx)**2 for x in xs); sxy = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
        e[tag] = math.exp(sxy/sxx)
    return sum(e.values())/len(e), e, w
GH_C, EST_C, WK_C = ghat(DC, MC)
GH_D, EST_D, WK_D = ghat(DD, MD)

# =====================================================================================
# 4. NUMBERS  -- predictive simulation
# =====================================================================================
# ---- JUDGMENT CALLS, all named -------------------------------------------------------
N_PILOT, N_PILOT2, N_FULL = 30000, 50000, 120000
LEVEL_LOGSD   = 0.075   # ambiguity about the current national level (shared by both metrics)
# bloc structure: provincial composition of the CURRENT week, from INSP SitRep 163 (10-24)
# and UKHSA week-42 (10-18) laid on the repo's own national totals (see reasoning 1.2/3.5)
S_ITURI_M, S_ITURI_SD = 0.531, 0.045
S_OTHER_M, S_OTHER_SD = 0.064, 0.015            # Haut-Uele + Tshopo + Bas-Uele + Ubangis + S.Kivu
G_ITURI, G_ITURI_SD   = 0.970, 0.085            # measured -3.5%/wk, shrunk; "Ituri generally decreasing"
G_NKIVU, G_NKIVU_SD   = 1.055, 0.100            # measured +12.6%/wk, shrunk hard (MSF: NK 24%->40% of cases)
G_OTHER, G_OTHER_SD   = 0.970, 0.130            # Haut-Uele fell this week; tiny base, very noisy
AR_MEMORY   = 0.72                              # week-to-week persistence of a bloc's growth
W_BLOC      = 0.50                              # weight on the bloc mechanism vs flat persistence
SHOCK_UP    = dict(I=0.06, N=0.13, O=0.10)      # per-bloc probability of a persistent upward regime shock
SHOCK_DN    = dict(I=0.10, N=0.08, O=0.06)
SHOCK_UP_M, SHOCK_UP_S = 0.28, 0.14
SHOCK_DN_M, SHOCK_DN_S = 0.25, 0.12
STRUCT_STEP = 0.105                             # week-k structural RW step sd = STRUCT_STEP*sqrt(k)
P_REPORT_SHOCK = 0.13                           # two-sided reporting artifact per block
BACKLOG_LO, BACKLOG_HI = 1.12, 1.50
GAP_LO, GAP_HI         = 0.68, 0.92
BORROW = 0.45                                   # share of a block's artifact borrowed back next block
OBS_LOGSD_C, OBS_LOGSD_D = 0.098, 0.112
# the calibration `widen` term is split into a persistent (path-level) and a per-block part:
# most of the extra uncertainty is about the level/regime, which does not re-draw each week.
WIDEN_RHO = 0.60                                # share of the widen VARIANCE that is persistent
# deaths: modelled as cases x a mean-reverting reported death-to-case ratio
DC_TARGET_M, DC_TARGET_SD = 0.500, 0.030        # reversion target for D/C
DC_PHI_M,   DC_PHI_SD     = 0.50, 0.28          # weekly AR coefficient; phi->1 = the step persists
DC_FLOOR,   DC_CEIL       = 0.25, 0.85
DC_NOISE_SD               = 0.055               # extra per-block noise on the ratio
# interval-width calibration targets (predictive log-sd of weekly-equivalent `new`)
TGT_LOGSD_C = [0.200, 0.290, 0.380, 0.470]
TGT_LOGSD_D = [0.250, 0.340, 0.430, 0.520]

def norm():  return random.gauss(0.0, 1.0)
def pois(lam):
    if lam <= 0: return 0
    if lam < 60:
        L = math.exp(-lam); k = 0; p = 1.0
        while True:
            p *= random.random(); k += 1
            if p <= L: return k-1
    # normal approximation with continuity correction for large lambda
    return max(0, int(round(lam + math.sqrt(lam)*norm())))

def simulate(n, widen_c=(0,0,0,0), widen_d=(0,0,0,0), align_c=(1,1,1,1), align_d=(1,1,1,1)):
    """Three-pass design: pass 1 sets `widen` (spread), pass 2 sets `align` (centre)
    with the widening already in place, pass 3 is published.
    Returns list of paths; each path = (wk_cases[4], wk_deaths[4], new_c[4], new_d[4])
    where wk_* are DOW-corrected weekly-equivalent levels and new_* the reported counts."""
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
        for tag, p_up, p_dn in (("I",SHOCK_UP["I"],SHOCK_DN["I"]),
                                ("N",SHOCK_UP["N"],SHOCK_DN["N"]),
                                ("O",SHOCK_UP["O"],SHOCK_DN["O"])):
            u = random.random()
            if u < p_up:   sh[tag] = (random.randint(1,4),  abs(random.gauss(SHOCK_UP_M, SHOCK_UP_S)))
            elif u < p_up+p_dn: sh[tag] = (random.randint(1,4), -abs(random.gauss(SHOCK_DN_M, SHOCK_DN_S)))
            else: sh[tag] = (99, 0.0)
        # D/C ratio path parameters for this path
        dtar = max(0.30, min(0.70, DC_TARGET_M + DC_TARGET_SD*norm()))
        dphi = max(0.0, min(1.0, DC_PHI_M + DC_PHI_SD*norm()))
        zc_w = norm(); zd_w = norm()   # persistent components of the calibration widening
        lI = lN = lO = 0.0          # cumulative log bloc growth
        eI = eN = eO = 0.0          # AR(1) innovation memory
        struct = 0.0
        carry = 0.0                 # reporting-artifact borrow-back
        wkc, wkd, nc, nd = [], [], [], []
        for k in (1,2,3,4):
            eI = AR_MEMORY*eI + math.sqrt(1-AR_MEMORY**2)*G_ITURI_SD*norm()
            eN = AR_MEMORY*eN + math.sqrt(1-AR_MEMORY**2)*G_NKIVU_SD*norm()
            eO = AR_MEMORY*eO + math.sqrt(1-AR_MEMORY**2)*G_OTHER_SD*norm()
            lI += math.log(gI0) + eI + (sh["I"][1] if k >= sh["I"][0] else 0.0)*0.25
            lN += math.log(gN0) + eN + (sh["N"][1] if k >= sh["N"][0] else 0.0)*0.25
            lO += math.log(gO0) + eO + (sh["O"][1] if k >= sh["O"][0] else 0.0)*0.25
            R = sI*math.exp(lI) + sN*math.exp(lN) + sO*math.exp(lO)      # bloc mechanism
            struct += STRUCT_STEP*math.sqrt(k)*norm()
            mult_k = (R**W_BLOC) * math.exp(struct)                      # blend vs flat persistence
            wz_c = math.sqrt(WIDEN_RHO)*zc_w + math.sqrt(1-WIDEN_RHO)*norm()
            lvl_c = base_c * mult_k * align_c[k-1] * math.exp(widen_c[k-1]*wz_c)
            # reporting artifact on the block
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
            nc.append(c); nd.append(d)
            wkc.append(c*7.0/EXPC[k-1]); wkd.append(d*7.0/EXPD[k-1])
        out.append((wkc, wkd, nc, nd))
    return out

def qtl(sorted_vals, p):
    n = len(sorted_vals)
    if n == 1: return sorted_vals[0]
    x = p*(n-1); i = int(math.floor(x)); fr = x - i
    return sorted_vals[i] if i+1 >= n else sorted_vals[i]*(1-fr) + sorted_vals[i+1]*fr

# ---- central mechanism path (documented arithmetic, used by `align`) -----------------
R_CENTRAL = [S_ITURI_M*G_ITURI**k + (1-S_ITURI_M-S_OTHER_M)*G_NKIVU**k + S_OTHER_M*G_OTHER**k
             for k in (1,2,3,4)]
CENTRAL_WK_C = [L0_CASES*(R**W_BLOC) for R in R_CENTRAL]
RHO_CENTRAL  = [DC_TARGET_M + (DC_NOW-DC_TARGET_M)*(DC_PHI_M**k) for k in (1,2,3,4)]
CENTRAL_WK_D = [c*r for c, r in zip(CENTRAL_WK_C, RHO_CENTRAL)]

# ---- pass 1: pilot -> `widen` (spread only) -----------------------------------------
pilot = simulate(N_PILOT)
widen_c, widen_d = [], []
for k in range(4):
    wc = sorted(p[0][k] for p in pilot); wd = sorted(p[1][k] for p in pilot)
    sd_c = (math.log(qtl(wc,0.95)) - math.log(qtl(wc,0.05)))/3.28970725
    sd_d = (math.log(qtl(wd,0.95)) - math.log(qtl(wd,0.05)))/3.28970725
    widen_c.append(math.sqrt(max(0.0, TGT_LOGSD_C[k]**2 - sd_c**2)))
    # deaths inherit the cases widening (deaths = cases x ratio), so subtract it too
    widen_d.append(math.sqrt(max(0.0, TGT_LOGSD_D[k]**2 - sd_d**2 - widen_c[k]**2)))
# ---- pass 2: pilot WITH the widening -> `align` (centre only) ------------------------
pilot2 = simulate(N_PILOT2, tuple(widen_c), tuple(widen_d))
align_c, align_d = [], []
for k in range(4):
    wc = sorted(p[0][k] for p in pilot2); wd = sorted(p[1][k] for p in pilot2)
    align_c.append(CENTRAL_WK_C[k]/qtl(wc,0.5))
    align_d.append(CENTRAL_WK_D[k]/(qtl(wd,0.5)*align_c[k]))
# ---- pass 3: the published ensemble --------------------------------------------------
paths = simulate(N_FULL, tuple(widen_c), tuple(widen_d), tuple(align_c), tuple(align_d))

QL = [0.05,0.10,0.15,0.20,0.25,0.30,0.35,0.40,0.45,0.50,
      0.55,0.60,0.65,0.70,0.75,0.80,0.85,0.90,0.95]
HDR_Q = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
         "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]

new_c  = [sorted(p[2][k] for p in paths) for k in range(4)]
new_d  = [sorted(p[3][k] for p in paths) for k in range(4)]
cum_c, cum_d = [], []
for k in range(4):
    cum_c.append(sorted(ANCHOR_CASES  + sum(p[2][:k+1]) for p in paths))
    cum_d.append(sorted(ANCHOR_DEATHS + sum(p[3][:k+1]) for p in paths))

def mono_int(vals, floor=None):
    out = []
    prev = -10**18 if floor is None else floor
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
# enforce: +1 cumulative = anchor + (+1 new) at EVERY quantile
for metric, anchor in (("cases", ANCHOR_CASES), ("deaths", ANCHOR_DEATHS)):
    nr = next(r for r in num_rows if r[4]==metric and r[5]=="new"        and r[6]=="+1")
    cr = next(r for r in num_rows if r[4]==metric and r[5]=="cumulative" and r[6]=="+1")
    for i in range(8, 27): cr[i] = anchor + nr[i]
# enforce: cumulative non-decreasing across horizons at every quantile level
for metric in ("cases","deaths"):
    rs = [next(r for r in num_rows if r[4]==metric and r[5]=="cumulative" and r[6]==f"+{k+1}")
          for k in range(4)]
    for i in range(8, 27):
        for k in range(1,4): rs[k][i] = max(rs[k][i], rs[k-1][i])

# =====================================================================================
# 5. TURNING POINTS  -- classified path by path on the SAME ensemble
# =====================================================================================
PLATEAU_P   = math.log(1.075)   # half-width of "net near-zero change"
STEEPER_MRG = 0.090             # per-week margin for "materially different rate"
TREND_TOL   = 0.040             # fixed tolerance on the other side of the current regime
def regime(c, m_k, growing):
    """c = net endpoint log-change vs L0; m_k = k*ln(ghat); growing = (ghat > 1)."""
    if not growing:                               # flat or declining current regime
        if c > PLATEAU_P: return "reacceleration"
        if c <= m_k - STEEPER_MRG_K: return "peak_decline"
        if c <= min(m_k + TREND_TOL, PLATEAU_P): return "continued_trend"
        return "plateau"
    else:                                         # growing current regime (mirror image)
        if c < -PLATEAU_P and c <= m_k - STEEPER_MRG_K: return "peak_decline"
        if c < -PLATEAU_P: return "peak_decline"
        if c >= m_k + STEEPER_MRG_K: return "reacceleration"
        if c >= max(m_k - TREND_TOL, -PLATEAU_P): return "continued_trend"
        return "plateau"

tp_counts = {("cases",k):{} for k in range(4)}
tp_counts.update({("deaths",k):{} for k in range(4)})
EVENTS = ["continued_trend","any_substantial_change","plateau","peak_decline","reacceleration"]
THRESH = {}
for metric, gh, l0, idx in (("cases", GH_C, L0_CASES, 0), ("deaths", GH_D, L0_DEATHS, 1)):
    growing = gh > 1.0
    for k in range(4):
        m_k = (k+1)*math.log(gh)
        STEEPER_MRG_K = STEEPER_MRG*(k+1)
        globals()["STEEPER_MRG_K"] = STEEPER_MRG_K
        cnt = {e: 0 for e in ("continued_trend","plateau","peak_decline","reacceleration")}
        for p in paths:
            W = p[idx][k]
            cnt[regime(math.log(max(W, 1e-9)/l0), m_k, growing)] += 1
        tp_counts[(metric,k)] = {e: c/len(paths) for e, c in cnt.items()}
        # record the published thresholds in COUNT terms (weekly-equivalent)
        if not growing:
            THRESH[(metric,k)] = dict(peak=l0*math.exp(m_k-STEEPER_MRG_K),
                                      cont=l0*math.exp(min(m_k+TREND_TOL, PLATEAU_P)),
                                      reac=l0*math.exp(PLATEAU_P))
        else:
            THRESH[(metric,k)] = dict(peak=l0*math.exp(-PLATEAU_P),
                                      cont=l0*math.exp(max(m_k-TREND_TOL, -PLATEAU_P)),
                                      reac=l0*math.exp(m_k+STEEPER_MRG_K))

tp_rows = []
for metric in ("cases","deaths"):
    for k in range(4):
        p = dict(tp_counts[(metric,k)])
        r = {e: round(p[e], 2) for e in p}
        # absorb the rounding residual into the largest regime so the four sum to exactly 1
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
# corridor weight relative to Uganda; q = P(an importation yields >=1 DETECTED local case)
W_I = {"Uganda":1.000,"South Sudan":0.255,"Rwanda":0.155,"Central African Republic":0.120,
       "Republic of the Congo":0.060,"Burundi":0.058,"Tanzania":0.035,"Zambia":0.028,
       "Angola":0.022}
# Uganda q is CUT (0.32 -> 0.26): Uganda announced on 2026-10-25 a 21-day quarantine for
# citizens returning from the DRC, which lowers the chance an importation produces a
# locally-acquired case while RAISING the chance the importation itself is confirmed there.
Q_I = {"Uganda":0.26,"South Sudan":0.57,"Rwanda":0.28,"Central African Republic":0.55,
       "Republic of the Congo":0.47,"Burundi":0.45,"Tanzania":0.34,"Zambia":0.36,
       "Angola":0.38}
# lambda_U: confirmed-importation hazard per reported DRC case on the Uganda corridor
UG_EVENT_DAYS   = 9        # Uganda report-days with >=1 new confirmed case (in-repo)
UG_EARLY_CASES  = 1048     # DRC confirmed cases to 2026-06-21 (Uganda's last new case)
EARLY_DISCOUNT  = 0.03     # the pre-screening regime is down-weighted, not discarded
KENYA_TRANSIT_W = 0.5      # Kenya index case crossed the Uganda land border and was not confirmed there
NIGERIA_TRANSIT_W = 0.5    # Nigeria case of 2026-10-20 flew from Uganda; exposure location disputed
PRIOR_A         = 0.5
XI_LOGSD        = 0.35     # shared export-intensity factor (border volume / screening posture)
lam_a = PRIOR_A + EARLY_DISCOUNT*UG_EVENT_DAYS + KENYA_TRANSIT_W + NIGERIA_TRANSIT_W
lam_b = (ANCHOR_CASES - UG_EARLY_CASES) + EARLY_DISCOUNT*UG_EARLY_CASES
LAMBDA_U_MEAN = lam_a/lam_b

# secondary-case confirmation delay: import -> onward confirmed case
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
# A[j][k] = P(an importation drawn from block j produces a confirmed secondary case by horizon k)
A = [[0.0]*4 for _ in range(4)]
for j in range(4):
    days = []
    d = BLOCK_LO[j]
    while d <= HOR[j]:
        days.append(d); d += dt.timedelta(days=1)
    wts = [MC[x.weekday()] for x in days]; sw = sum(wts)
    for k in range(4):
        if k < j: continue
        A[j][k] = sum(w*del_cdf((HOR[k]-x).days) for x, w in zip(days, wts))/sw

random.seed(SEED + 1)
n_imp = {c: [0]*4 for c in NEIGHBOURS}
n_loc = {c: [0]*4 for c in NEIGHBOURS}
n_any_imp = [0]*4; n_any_loc = [0]*4
NSP = 60000
for s in range(NSP):
    p = paths[s % len(paths)]
    newc = p[2]
    lam_u = random.gammavariate(lam_a, 1.0/lam_b)
    xi = math.exp(XI_LOGSD*norm() - 0.5*XI_LOGSD**2)
    anyi = [False]*4; anyl = [False]*4
    for c in NEIGHBOURS:
        base = lam_u*xi*W_I[c]
        # one uniform per neighbour per event, so the realised indicator is monotone in k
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

sp_rows = []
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
    pl = [min(a, b) for a, b in zip(pl, pi)]
    pl = mono3(pl)
    P_IMP[c], P_LOC[c] = pi, pl
# ANY bound clamp on the PUBLISHED (rounded) values
for ev, P in (("imported_case", P_IMP), ("local_transmission", P_LOC)):
    for k in range(4):
        mx = max(P[c][k] for c in NEIGHBOURS)
        sm = min(1.0, sum(P[c][k] for c in NEIGHBOURS))
        P["ANY_NEIGHBOUR"][k] = round(min(max(P["ANY_NEIGHBOUR"][k], mx), sm), 3)
    P["ANY_NEIGHBOUR"] = mono3(P["ANY_NEIGHBOUR"])
for c in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    for ev, P in (("imported_case", P_IMP), ("local_transmission", P_LOC)):
        for k in range(4):
            sp_rows.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], COUNTRY, c, ev,
                            f"+{k+1}", HOR[k], f"{P[c][k]:.3f}"])

# =====================================================================================
# 7. UNDERREPORTING  (present-state nowcast keyed to the anchor)
# =====================================================================================
R_CASES_MED = 0.610      # median case reporting rate (ever reported / true)
R_LOGIT_SD  = 0.610      # logit-scale sd
DELTA_M, DELTA_SD = 0.603, 0.285   # deaths are better ascertained than cases
def expit(x): return 1.0/(1.0+math.exp(-x))
def logit(p): return math.log(p/(1-p))
random.seed(SEED + 2)
NUR = 400000
rc, rd = [], []
base_logit = logit(R_CASES_MED)
for _ in range(NUR):
    z = norm()
    a = base_logit + R_LOGIT_SD*z
    rc.append(expit(a))
    rd.append(expit(a + random.gauss(DELTA_M, DELTA_SD)))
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
# 8. LATE REPORTING  (cohort = the 7 days ending current_week_ending)
# =====================================================================================
# cases: onset -> confirmed report; deaths: date of death -> confirmed-death report
CASE_MIX = [(0.59,  7.5,  4.2),   # live case-finding
            (0.32, 12.3,  5.5),   # detection at or after death
            (0.09, 45.0, 30.0)]   # retrospective case-finding / reconciliation
DEATH_MIX = [(0.34,  2.0, 1.3),   # death of an already-confirmed case in a treatment centre
             (0.62,  5.6, 3.4),   # community death needing post-mortem confirmation
             (0.04, 35.0, 25.0)]  # retrospective reconciliation
SHARED_LOGSD, COMP_LOGSD, DIR_CONC = 0.22, 0.12, 50.0
N_SCEN = 120000

def gammainc_P(a, x):
    """regularised lower incomplete gamma P(a,x)"""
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
# cohort-day weights: the 7 days of the cohort week, weighted by the metric's own trend
def cohort_weights(trend_per_day):
    w = [math.exp(trend_per_day*(-a)) for a in range(6, -1, -1)]   # ages 6..0 at week end
    s = sum(w); return [x/s for x in w], sum(a*x/s for a, x in zip(range(6,-1,-1), w))
TR_C = math.log(GH_C)/7.0
TR_D = math.log(GH_D)/7.0
WC_, AGE_C = cohort_weights(TR_C)
WD_, AGE_D = cohort_weights(TR_D)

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
        u0 = surv(0.0)
        sk = [surv(7.0*(k+1)) for k in range(4)]
        unrep.append(u0)
        prev = u0
        for k in range(4):
            late[k].append(prev - sk[k]); still[k].append(sk[k]); prev = sk[k]
    return unrep, late, still

lr_rows = []
MAXERR = 0.0
for metric, mix, dayw in (("cases", CASE_MIX, WC_), ("deaths", DEATH_MIX, WD_)):
    unrep, late, still = late_scenarios(mix, dayw)
    for i in range(0, len(unrep), 997):   # identity audit on a sample of scenarios
        e1 = abs(unrep[i] - (sum(late[k][i] for k in range(4)) + still[3][i]))
        MAXERR = max(MAXERR, e1)
        for k in range(4):
            e2 = abs(still[k][i] - (unrep[i] - sum(late[j][i] for j in range(k+1))))
            MAXERR = max(MAXERR, e2)
    su = sorted(unrep)
    lr_rows.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, COUNTRY, metric,
                    "unreported_this_week", "0", CURRENT_WEEK_ENDING]
                   + [f"{min(1.0,max(0.0,qtl(su,p))):.3f}" for p in QL])
    for k in range(4):
        sl = sorted(late[k])
        lr_rows.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, COUNTRY, metric,
                        "late_report_fraction", f"+{k+1}",
                        CURRENT_WEEK_ENDING + dt.timedelta(days=7*(k+1))]
                       + [f"{min(1.0,max(0.0,qtl(sl,p))):.3f}" for p in QL])
    prevq = [qtl(su, p) for p in QL]
    for k in range(4):
        ss = sorted(still[k])
        q = [min(prevq[i], qtl(ss, p)) for i, p in enumerate(QL)]   # non-increasing in k
        lr_rows.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, COUNTRY, metric,
                        "still_unreported_fraction", f"+{k+1}",
                        CURRENT_WEEK_ENDING + dt.timedelta(days=7*(k+1))]
                       + [f"{min(1.0,max(0.0,v)):.3f}" for v in q])
        prevq = q

# =====================================================================================
# 9. WRITE
# =====================================================================================
def write(path, header, rws):
    p = ROOT/path; p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header)
        for r in rws: w.writerow([str(x) for x in r])
    print(f"wrote {path}  ({len(rws)} rows)")

write("forecasts/all/numbers/2026-10-27_full.csv",
      ["forecast_date","anchor_date","days_from_anchor","country","metric","type","horizon",
       "horizon_date"]+HDR_Q, num_rows)
write("forecasts/all/turning_points/2026-10-27_full.csv",
      ["forecast_date","anchor_date","days_from_anchor","country","metric","event","horizon",
       "horizon_date","probability"], tp_rows)
write("forecasts/all/spread/2026-10-27_full.csv",
      ["forecast_date","anchor_date","days_from_anchor","source_countries","neighbour_country",
       "event","horizon","horizon_date","probability"], sp_rows)
write("forecasts/all/underreporting/2026-10-27_full.csv",
      ["forecast_date","anchor_date","country","metric","quantity"]+HDR_Q, ur_rows)
write("forecasts/all/future_underreporting/2026-10-27_full.csv",
      ["forecast_date","anchor_date","current_week_ending","country","metric","quantity",
       "horizon","horizon_week_ending"]+HDR_Q, lr_rows)

# =====================================================================================
# 10. TRACE  (everything the reasoning file quotes)
# =====================================================================================
print("\n================ TRACE ================")
print(f"anchor {ANCHOR_DATE} ({ANCHOR_DATE.strftime('%A')}) cases={ANCHOR_CASES} deaths={ANCHOR_DEATHS} rec={ANCHOR_REC}")
print(f"horizons {[str(h) for h in HOR]}  days_from_anchor {DFA}  current_week_ending {CURRENT_WEEK_ENDING}")
print(f"DOW exposure cases {['%.4f'%x for x in EXPC]}  deaths {['%.4f'%x for x in EXPD]}")
for m in ("cases","deaths"):
    print(f"{m} estimators: " + "  ".join(f"{k}={EST[m][k]:.1f}" for k in ("cohort","lastwk","m14","m28","m7"))
          + f"   -> blend = {L0[m]:.1f}")
print(f"L0_CASES={L0_CASES:.1f}  L0_DEATHS(regime reference)={L0_DEATHS:.1f}  "
      f"(4-estimator deaths blend, cross-check only: {L0_DEATHS_BLEND:.1f})")
print(f"D/C now (cohort week) = {DC_NOW:.4f}")
print(f"ghat cases {GH_C:.4f}  components " + " ".join(f"{k}={v:.4f}" for k,v in EST_C.items()))
print(f"ghat deaths {GH_D:.4f} components " + " ".join(f"{k}={v:.4f}" for k,v in EST_D.items()))
print(f"weekly levels cases  {[round(x,1) for x in WK_C]}")
print(f"weekly levels deaths {[round(x,1) for x in WK_D]}")
print(f"R_central {[round(x,6) for x in R_CENTRAL]}")
print(f"central weekly-equiv cases  {[round(x,1) for x in CENTRAL_WK_C]}")
print(f"rho central {[round(x,4) for x in RHO_CENTRAL]}")
print(f"central weekly-equiv deaths {[round(x,1) for x in CENTRAL_WK_D]}")
print(f"central NEW cases  {[round(CENTRAL_WK_C[k]*EXPC[k]/7,1) for k in range(4)]}")
print(f"central NEW deaths {[round(CENTRAL_WK_D[k]*EXPD[k]/7,1) for k in range(4)]}")
print(f"widen_c {['%.4f'%x for x in widen_c]}  widen_d {['%.4f'%x for x in widen_d]}")
print(f"align_c {['%.4f'%x for x in align_c]}  align_d {['%.4f'%x for x in align_d]}")
for k in range(4):
    wc = sorted(p[0][k] for p in paths); wd = sorted(p[1][k] for p in paths)
    print(f"  +{k+1} realised log-sd  cases {(math.log(qtl(wc,.95))-math.log(qtl(wc,.05)))/3.28971:.4f}"
          f"  deaths {(math.log(qtl(wd,.95))-math.log(qtl(wd,.05)))/3.28971:.4f}")
print("turning-point thresholds (weekly-equivalent counts):")
for metric in ("cases","deaths"):
    gh = GH_C if metric=="cases" else GH_D
    print(f"  {metric}: ghat={gh:.4f} growing={gh>1} L0={L0[metric]:.1f}")
    for k in range(4):
        t = THRESH[(metric,k)]
        print(f"    +{k+1}: peak<= {t['peak']:.1f}  cont<= {t['cont']:.1f}  reac> {t['reac']:.1f}   "
              f"probs {tp_counts[(metric,k)]}")
print(f"lambda_U: a={lam_a:.3f} b={lam_b:.1f} mean={LAMBDA_U_MEAN:.6e} per reported DRC case")
print(f"exposure (median cumulative new DRC cases): "
      f"{[int(round(qtl(sorted(sum(p[2][:k+1]) for p in paths),0.5))) for k in range(4)]}")
print(f"A matrix: {[[round(A[j][k],4) for k in range(4)] for j in range(4)]}")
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
