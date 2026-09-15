#!/usr/bin/env python3
"""Four-week-ahead probabilistic count forecast, 2026 Bundibugyo EVD outbreak.

forecast_date 2026-09-15.  Monte-Carlo, 200,000 draws, seed 20260915.

OUTBREAK FIGURES: data/processed/ only (no web, no remembered numbers).
METHOD / PARAMETER provenance: reasoning/2026-09-15_numbers-forecast-full.md,
sources M1-M11 (URLs + access dates there).

DRC cases  : damped log-linear daily incidence.  Growth r drawn from a 4-regime
             mixture (plateau / decline-onset / rapid-control / resurgence) with
             Student-t(5) tails -- a coarse explicit version of the "ensemble
             over plausible trajectory shapes" that scores best on PI coverage
             in the n-sub-epidemic and multi-model retrospectives (M1, M4, M11).
             Plus a log random walk (process drift), day-of-week multipliers,
             daily negative-binomial observation noise (M3), and a Poisson bulk-
             reclassification ("dump") term calibrated on the single such event
             in the record.
DRC deaths : reported weekly deaths = rho_w * reported weekly cases lagged 3 d,
             rho declining on the half-shrunk empirical slope.  Coherent with
             the case path by construction.
Uganda     : frozen ledger (median 0 new at every horizon) + Jeffreys
             importation hazard per DRC source case with partial credit for the
             unobserved 2026-07-28 -> 09-12 window, an absorbing control-erosion
             mixture, a branching-process cluster size (k = 0.18, M8) and a
             feed-visibility factor.
"""
import csv, math, os, random, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
SCRATCH = ("/tmp/claude-0/-home-user-Ebola-Forecast-Claude-Numbers-Full/"
           "536c837f-0427-5a88-bcc7-3d642fab9a13/scratchpad")
D = lambda s: dt.date.fromisoformat(s)
SEED, NDRAW = 20260915, 200_000

FORECAST_DATE = D("2026-09-15")
HORIZ = [D("2026-09-20"), D("2026-09-27"), D("2026-10-04"), D("2026-10-11")]
assert FORECAST_DATE.weekday() == 1                      # Tuesday
assert all(h.weekday() == 6 for h in HORIZ)              # Sunday week-endings
assert HORIZ[0] >= FORECAST_DATE
# horizons are the FIRST four Sunday week-endings on/after forecast_date
_d = FORECAST_DATE
while _d.weekday() != 6:
    _d += dt.timedelta(days=1)
assert HORIZ == [_d + dt.timedelta(days=7 * i) for i in range(4)]

# ============================================================== evidence =====
def load(col):
    out = []
    with open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")) as f:
        for r in csv.DictReader(f):
            v = (r.get(col) or "").strip()
            if r.get("date") and v:
                out.append((D(r["date"]), int(v)))
    return sorted(out)

sC, sD = load("national_cumulative_confirmed_cases"), load("national_cumulative_confirmed_deaths")
dC, dDth = dict(sC), dict(sD)
A_DRC = sC[-1][0]
C0, D0 = dC[A_DRC], dDth[A_DRC]
assert (A_DRC, C0, D0) == (D("2026-09-12"), 7200, 3475)
assert sD[-1][0] == A_DRC

# Uganda
UG_CASES = os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_cases.csv")
UG_SNAP = os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_numerical_values.csv")
ug_rows = list(csv.DictReader(open(UG_CASES)))
A_UG = D(ug_rows[-1]["date"])
UC0 = int(ug_rows[-1]["cumulative_confirmed_cases"])
snap = list(csv.DictReader(open(UG_SNAP)))[-1]
UD0 = int(snap["cumulative_deaths"])
UG_IMPORTED, UG_LOCAL = int(snap["imported_cases"]), int(snap["local_cases"])
UG_LAST_CASE = max(D(r["date"]) for r in ug_rows if int(r["new_confirmed_cases"]) > 0)
assert (A_UG, UC0, UD0) == (D("2026-07-28"), 20, 2)
assert UG_LAST_CASE == D("2026-06-21")

# ======================================================= DRC calibration =====
MU0_C = (C0 - dC[A_DRC - dt.timedelta(days=7)]) / 7.0        # 596/7  = 85.1429
MU0_D = (D0 - dDth[A_DRC - dt.timedelta(days=7)]) / 7.0      # 300/7  = 42.8571
LEVEL_LOGSD = 0.085                      # raised from 0.075: 50% coverage shortfall, S3
REGIMES = [(0.40, +0.0010, 0.0055),      # plateau         (w, mean r/day, sd)  +0.7%/wk
           (0.22, -0.0145, 0.0075),      # decline onset   (-9.7%/wk)
           (0.06, -0.0330, 0.0090),      # rapid control   (-20.6%/wk)
           (0.32, +0.0180, 0.0105)]      # resurgence      (+13.5%/wk)
T_DF, DAMP_WEEK, RW_DAILY_SD, NB_K_DAY = 5, 0.95, 0.018, 20.0
DUMP_HAZ, DUMP_MED, DUMP_LOGSD = 0.0085, 280.0, 0.55
DUMP_DR_MED, DUMP_DR_LOGSD = 0.60, 0.20
RHO0, RHO_SLOPE, RHO_SLOPE_SD, RHO_NOISE, DEATH_LAG = 0.478, -0.008, 0.026, 0.050, 3

# day-of-week, from 40 single-day steps in the last 42 d (dump excluded), shrunk 50%
_DOW_RAW = {0: 0.914, 1: 1.061, 2: 1.097, 3: 0.944, 4: 1.103, 5: 1.025, 6: 0.863}
_sh = {k: 1 + 0.5 * (v - 1) for k, v in _DOW_RAW.items()}
_m = sum(_sh.values()) / 7.0
DOW = {k: v / _m for k, v in _sh.items()}

# ==================================================== Uganda calibration =====
def interp(s, t):
    for (d0, v0), (d1, v1) in zip(s, s[1:]):
        if d0 <= t <= d1:
            return v0 if d1 == d0 else v0 + (v1 - v0) * ((t - d0).days / (d1 - d0).days)
    return None

DRC_AT_UG_LAST = dC[UG_LAST_CASE]                 # 1048 at 2026-06-21
DRC_AT_UG_ANCH = interp(sC, A_UG)                 # ~3441.7 at 2026-07-28
PH1_SRC = dC[UG_LAST_CASE] - sC[0][1]             # 1040 DRC source cases
PH1_UG = UC0                                      # 20 Uganda confirmed
PH2_OBS = DRC_AT_UG_ANCH - DRC_AT_UG_LAST         # zero-event, OBSERVED
PH2_HIDDEN = C0 - DRC_AT_UG_ANCH                  # zero-event only if "no news = no case"
V_OBS = 0.60                                      # partial credit for the hidden window
ZERO_EVT_EXPOSURE = PH2_OBS + V_OBS * PH2_HIDDEN
LAM_JEFF_SHAPE = 0.5                              # Jeffreys Gamma(0.5, exposure)
RULE_OF_3 = 3.0 / (PH2_OBS + PH2_HIDDEN)
EROSION_LADDER = [0.022, 0.040, 0.062, 0.085]     # cumulative P(controls erode) by +h
EROSION_MEAN = (PH1_UG / PH1_SRC) / 14.0          # ~1/14 of the phase-1 rate
VISIBILITY = 0.62                                 # P(a real event is visible in THIS feed)
SEC_MEAN, SEC_K = UG_LOCAL / UG_IMPORTED, 0.18    # 0.333 secondaries/import; k from M8
CFR_A, CFR_B = 2.0, 6.0                           # Beta(2,6): mean 0.25

# ================================================================ engine =====
rng = random.Random(SEED)

def t_scaled(df):
    z = rng.gauss(0, 1)
    g = sum(rng.gauss(0, 1) ** 2 for _ in range(df))
    return z / math.sqrt(g / df)

def pois(lam):
    if lam <= 0: return 0
    if lam < 30:
        L, p, n = math.exp(-lam), 1.0, -1
        while p > L:
            p *= rng.random(); n += 1
        return n
    return max(0, int(round(rng.gauss(lam, math.sqrt(lam)))))

def nb_draw(mu, k):
    if mu <= 0: return 0
    return pois(rng.gammavariate(k, mu / k))

NDAYS = (HORIZ[-1] - A_DRC).days
WIN, prev = [], 0
for h in HORIZ:
    n = (h - A_DRC).days
    WIN.append(list(range(prev + 1, n + 1))); prev = n
DOWK = [DOW[(A_DRC + dt.timedelta(days=k)).weekday()] for k in range(1, NDAYS + 1)]
OBS_DAILY = {}                                   # observed pre-anchor daily case steps
for (d0, v0), (d1, v1) in zip(sC, sC[1:]):
    if (d1 - d0).days == 1:
        OBS_DAILY[d1] = v1 - v0

def draw_drc():
    u, acc = rng.random(), 0.0
    for w, m, s in REGIMES:
        acc += w
        if u <= acc:
            r = m + s * t_scaled(T_DF); break
    lvl = MU0_C * math.exp(rng.gauss(0.0, LEVEL_LOGSD))
    mu, W, cum = [], 0.0, 0.0
    for k in range(1, NDAYS + 1):
        cum += r * (DAMP_WEEK ** ((k - 1) / 7.0))
        W += rng.gauss(0.0, RW_DAILY_SD)
        mu.append(lvl * math.exp(cum + W) * DOWK[k - 1])
    cs = [nb_draw(m, NB_K_DAY) for m in mu]
    dx = [0] * NDAYS
    for k in range(NDAYS):
        if rng.random() < DUMP_HAZ:
            size = int(round(math.exp(math.log(DUMP_MED) + DUMP_LOGSD * rng.gauss(0, 1))))
            cs[k] += size
            rr = min(0.90, max(0.20, math.exp(math.log(DUMP_DR_MED) + DUMP_DR_LOGSD * rng.gauss(0, 1))))
            dx[k] += int(round(size * rr))
    beta = RHO_SLOPE + RHO_SLOPE_SD * t_scaled(T_DF)
    dth = [0] * NDAYS
    for wi, days in enumerate(WIN):
        rho = min(0.80, max(0.15, RHO0 * math.exp(beta * wi + rng.gauss(0.0, RHO_NOISE))))
        tot = 0.0
        for k in days:
            kl = k - DEATH_LAG
            tot += mu[kl - 1] if kl >= 1 else OBS_DAILY.get(A_DRC + dt.timedelta(days=kl), MU0_C)
        per = rho * tot / len(days)
        for k in days:
            dth[k - 1] = nb_draw(per, NB_K_DAY * 0.9) + dx[k - 1]
    return cs, dth

def branch_cluster():
    """index case + branching-process descendants, NB(SEC_MEAN, SEC_K) offspring."""
    tot, gen, depth = 1, 1, 0
    while gen > 0 and depth < 12 and tot < 60:
        nxt = sum(nb_draw(SEC_MEAN, SEC_K) for _ in range(gen))
        tot += nxt; gen = nxt; depth += 1
    return tot

# ============================================================== simulate =====
newC = [[] for _ in HORIZ]; cumC = [[] for _ in HORIZ]
newD = [[] for _ in HORIZ]; cumD = [[] for _ in HORIZ]
unewC = [[] for _ in HORIZ]; ucumC = [[] for _ in HORIZ]
unewD = [[] for _ in HORIZ]; ucumD = [[] for _ in HORIZ]
cfr = [[] for _ in HORIZ]; wkratio = [[] for _ in HORIZ]

for _ in range(NDRAW):
    cs, ds = draw_drc()
    # --- DRC
    ac, ad = C0, D0
    wk_cases = []
    for wi, days in enumerate(WIN):
        nc, nd = sum(cs[k - 1] for k in days), sum(ds[k - 1] for k in days)
        ac += nc; ad += nd
        newC[wi].append(nc); cumC[wi].append(ac)
        newD[wi].append(nd); cumD[wi].append(ad)
        cfr[wi].append(ad / ac)
        wkratio[wi].append(nd / nc if nc else float('nan'))
        wk_cases.append(nc)
    # --- Uganda: exposure = hidden pre-forecast DRC cases + this draw's DRC cases
    lam_hold = rng.gammavariate(LAM_JEFF_SHAPE, 1.0 / ZERO_EVT_EXPOSURE)
    ero_u = rng.random()
    lam_ero = rng.gammavariate(2.0, EROSION_MEAN / 2.0)
    uc, ud = UC0, UD0
    for wi in range(4):
        expo = wk_cases[wi] + ((1.0 - V_OBS) * PH2_HIDDEN if wi == 0 else 0.0)
        lam = lam_ero if ero_u < EROSION_LADDER[wi] else lam_hold
        nev = pois(lam * expo)
        nc_u = nd_u = 0
        for _e in range(nev):
            if rng.random() < VISIBILITY:              # visible in this feed by the horizon
                sz = branch_cluster()
                nc_u += sz
                p = rng.betavariate(CFR_A, CFR_B)
                nd_u += sum(1 for _ in range(sz) if rng.random() < p)
        uc += nc_u; ud += nd_u
        unewC[wi].append(nc_u); ucumC[wi].append(uc)
        unewD[wi].append(nd_u); ucumD[wi].append(ud)

def q(v, p):
    v = sorted(v); i = p * (len(v) - 1)
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    return v[lo] + (v[hi] - v[lo]) * (i - lo)

def pge(v, x):
    return sum(1 for y in v if y >= x) / len(v)

# ============================================================== reporting ====
mixmean = sum(w * m for w, m, s in REGIMES)
mixvar = sum(w * (m * m + (s * s) * (T_DF / (T_DF - 2.0))) for w, m, s in REGIMES) - mixmean ** 2
print("growth mixture: mean %+.5f/day (%+.2f%%/wk), sd %.5f/day"
      % (mixmean, 100 * (math.exp(7 * mixmean) - 1), math.sqrt(mixvar)))
print("level mu0 = %.4f cases/day, %.4f deaths/day;  DOW weight of the +1 window = %.3f av. days"
      % (MU0_C, MU0_D, sum(DOWK[:len(WIN[0])])))
print("P(>=1 dump in %d days) = %.3f" % (NDAYS, 1 - math.exp(-DUMP_HAZ * NDAYS)))

print("\n=== DRC (anchor %s: %d cases / %d deaths) ===" % (A_DRC, C0, D0))
for wi, h in enumerate(HORIZ):
    for nm, v in (("cases new", newC[wi]), ("cases cum", cumC[wi]),
                  ("deaths new", newD[wi]), ("deaths cum", cumD[wi])):
        print(f"  +{wi+1} {nm:<11} q05={q(v,.05):8.0f} q25={q(v,.25):8.0f} q50={q(v,.5):8.0f} "
              f"q75={q(v,.75):8.0f} q95={q(v,.95):8.0f}")
print("  implied cumulative CFR: " + "  ".join(
    f"+{i+1}: {q(cfr[i],.05):.3f}/{q(cfr[i],.5):.3f}/{q(cfr[i],.95):.3f}" for i in range(4)))
_wr = [[x for x in wkratio[i] if x == x] for i in range(4)]   # drop the (rare) 0-case draws
print("  simulated weekly D/C ratio (q05/q50/q95): " + "  ".join(
    f"+{i+1}: {q(_wr[i],.05):.3f}/{q(_wr[i],.5):.3f}/{q(_wr[i],.95):.3f}" for i in range(4)))
flat = C0 + MU0_C * NDAYS
print(f"  P(weekly-new at +4 < half the anchor week) = {sum(1 for x in newC[3] if x < 596/2)/NDRAW:.3f}")
print(f"  P(weekly-new at +4 > 1.5x the anchor week) = {sum(1 for x in newC[3] if x > 1.5*596)/NDRAW:.3f}")
print(f"  P(cumulative cases at +4 <= a permanently flat {MU0_C:.2f}/day path, {flat:.0f}) = "
      f"{sum(1 for x in cumC[3] if x <= flat)/NDRAW:.3f}")

print("\n=== Uganda (anchor %s: %d cases / %d deaths) ===" % (A_UG, UC0, UD0))
print(f"  phase-1 rate {PH1_UG}/{PH1_SRC:.0f} = {PH1_UG/PH1_SRC:.5f} per DRC source case")
print(f"  phase-2 zero-event exposure: observed {PH2_OBS:.0f} + {V_OBS:.2f} x hidden {PH2_HIDDEN:.0f}"
      f" = {ZERO_EVT_EXPOSURE:.0f}")
print(f"  Jeffreys Gamma(0.5,{ZERO_EVT_EXPOSURE:.0f}): mean {0.5/ZERO_EVT_EXPOSURE:.3e}, "
      f"95th {1.92073/ZERO_EVT_EXPOSURE:.3e};  rule-of-three {RULE_OF_3:.3e}")
print(f"  phase-1 rate x phase-2 exposure would have predicted "
      f"{(PH1_UG/PH1_SRC)*(PH2_OBS+PH2_HIDDEN):.1f} importations; 0 seen")
print(f"  hidden exposure carried into +1: {(1-V_OBS)*PH2_HIDDEN:.0f} source cases; visibility {VISIBILITY}")
for wi in range(4):
    print(f"  +{wi+1}: P(any new reported case)={pge(unewC[wi],1):.4f}  "
          f"P(cum>=21)={pge(ucumC[wi],21):.4f} P(>=22)={pge(ucumC[wi],22):.4f} "
          f"P(>=23)={pge(ucumC[wi],23):.4f} P(>=24)={pge(ucumC[wi],24):.4f}  "
          f"P(cumD>=3)={pge(ucumD[wi],3):.4f} P(cumD>=4)={pge(ucumD[wi],4):.4f}")
    print(f"       cum cases  q50={q(ucumC[wi],.5):.0f} q75={q(ucumC[wi],.75):.0f} q95={q(ucumC[wi],.95):.0f}"
          f"   cum deaths q75={q(ucumD[wi],.75):.0f} q95={q(ucumD[wi],.95):.0f}"
          f"   new cases q95={q(unewC[wi],.95):.0f} new deaths q95={q(unewD[wi],.95):.0f}")

# stash for the emitter
import pickle
os.makedirs(SCRATCH, exist_ok=True)
with open(os.path.join(SCRATCH, "sim.pkl"), "wb") as f:
    pickle.dump(dict(newC=newC, cumC=cumC, newD=newD, cumD=cumD,
                     unewC=unewC, ucumC=ucumC, unewD=unewD, ucumD=ucumD,
                     cfr=cfr, C0=C0, D0=D0, UC0=UC0, UD0=UD0,
                     A_DRC=str(A_DRC), A_UG=str(A_UG)), f)
print("\nsim written to scratchpad/sim.pkl")
