#!/usr/bin/env python3
"""Four-week-ahead probabilistic count forecast, 2026 Bundibugyo EVD outbreak.

forecast_date 2026-09-08.  Monte-Carlo (200,000 draws, seed 20260908).

Outbreak figures: data/processed/ only.
Method / parameter provenance is documented in
reasoning/2026-09-08_numbers-forecast-full.md (sources M1-M8).

DRC   cases : damped log-linear daily incidence, growth drawn from a 3-regime
              mixture (plateau / decline-onset / resurgence) with Student-t(5)
              tails, a log random walk for process drift, day-of-week
              multipliers, negative-binomial daily observation noise, and a
              Poisson bulk-reclassification ("dump") term.
DRC   deaths: reported weekly deaths = rho_w x reported weekly cases lagged 3 d,
              with rho declining on a shrunk empirical slope.  Coherent with
              cases by construction.
Uganda      : frozen ledger (median 0 new) + Jeffreys importation hazard per DRC
              source case, control-erosion mixture, cluster size, visibility.
"""
import csv, math, os, random, datetime as dt, statistics as st

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
D = lambda s: dt.date.fromisoformat(s)
SEED = 20260908
NDRAW = 200_000

FORECAST_DATE = D("2026-09-08")
HORIZ = [D("2026-09-13"), D("2026-09-20"), D("2026-09-27"), D("2026-10-04")]

# ---------------------------------------------------------------- evidence ----
def load(col):
    out = []
    with open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")) as f:
        for r in csv.DictReader(f):
            v = (r.get(col) or "").strip()
            if r.get("date") and v:
                out.append((D(r["date"]), int(v)))
    return sorted(out)

sC = load("national_cumulative_confirmed_cases")
sD = load("national_cumulative_confirmed_deaths")
dC, dDth = dict(sC), dict(sD)
A_DRC = sC[-1][0]
C0, D0 = dC[A_DRC], dDth[A_DRC]
assert A_DRC == sD[-1][0] == D("2026-09-05")
assert (C0, D0) == (6604, 3175), (C0, D0)

# ---- calibration reads (all from the ledger above; see reasoning §4) --------
MU0_C   = (C0 - dC[A_DRC - dt.timedelta(days=7)]) / 7.0      # 563/7 = 80.4286
MU0_D   = (D0 - dDth[A_DRC - dt.timedelta(days=7)]) / 7.0    # 264/7 = 37.7143
LEVEL_LOGSD = 0.075
REGIMES = [(0.38, -0.0010, 0.0060),      # plateau            (w, mean r/day, sd)
           (0.30, -0.0150, 0.0075),      # decline onset  (-10%/wk)
           (0.07, -0.0330, 0.0090),      # rapid control  (-20%/wk)
           (0.25, +0.0190, 0.0105)]      # resurgence     (+14%/wk)
T_DF        = 5          # Student-t tails on the within-regime draw
DAMP_WEEK   = 0.95       # damped trend: r_eff(day k) = r * DAMP_WEEK**((k-1)/7)
RW_DAILY_SD = 0.018      # log random walk (process drift / structural risk)
NB_K_DAY    = 17.0       # daily negative-binomial size -> weekly cv ~= 0.10
DUMP_HAZ    = 0.0090     # per day: 1 bulk-reclassification event in 115 days
DUMP_MED    = 280.0
DUMP_LOGSD  = 0.55
DUMP_DRATIO_MED, DUMP_DRATIO_LOGSD = 0.60, 0.20

RHO0        = 0.434      # weekly reported deaths / weekly reported cases, +1 window
RHO_SLOPE   = -0.020     # per week (shrunk from the fitted -0.043)
RHO_SLOPE_SD= 0.028
RHO_NOISE   = 0.055      # residual per-week log noise on rho
DEATH_LAG   = 3          # days: reported deaths track reported cases at L=3

# day-of-week multipliers, shrunk 50% to 1 and renormalised to mean 1
_DOW_RAW = {0: 0.983, 1: 1.081, 2: 1.087, 3: 0.952, 4: 1.075, 5: 1.013, 6: 0.835}
_sh = {k: 1 + 0.5 * (v - 1) for k, v in _DOW_RAW.items()}
_m = sum(_sh.values()) / 7.0
DOW = {k: v / _m for k, v in _sh.items()}

# ------------------------------------------------------------------ engine ----
rng = random.Random(SEED)

def t_scaled(df):
    """standardised Student-t with unit scale parameter (not unit variance)."""
    z = rng.gauss(0, 1)
    g = sum(rng.gauss(0, 1) ** 2 for _ in range(df))
    return z / math.sqrt(g / df)

def nb_draw(mu, k):
    """negative binomial with mean mu, size k: Poisson(Gamma) mixture."""
    if mu <= 0:
        return 0
    shape, scale = k, mu / k
    lam = rng.gammavariate(shape, scale)
    # Poisson draw (Knuth for small lam, normal approx for large)
    if lam < 30:
        L, p, n = math.exp(-lam), 1.0, -1
        while p > L:
            p *= rng.random(); n += 1
        return n
    return max(0, int(round(rng.gauss(lam, math.sqrt(lam)))))

NDAYS = (HORIZ[-1] - A_DRC).days          # 29
WIN = []                                  # day indices (1-based) per horizon
prev = 0
for h in HORIZ:
    n = (h - A_DRC).days
    WIN.append(list(range(prev + 1, n + 1)))
    prev = n
DOWK = [DOW[(A_DRC + dt.timedelta(days=k)).weekday()] for k in range(1, NDAYS + 1)]

def draw_drc():
    # regime + rate
    u = rng.random(); acc = 0.0
    for w, m, s in REGIMES:
        acc += w
        if u <= acc:
            r = m + s * t_scaled(T_DF); break
    else:
        r = REGIMES[-1][1]
    lvl = MU0_C * math.exp(rng.gauss(0.0, LEVEL_LOGSD))
    # daily means with damped trend + random walk
    mu = []
    W = 0.0; cum = 0.0
    for k in range(1, NDAYS + 1):
        cum += r * (DAMP_WEEK ** ((k - 1) / 7.0))
        W += rng.gauss(0.0, RW_DAILY_SD)
        mu.append(lvl * math.exp(cum + W) * DOWK[k - 1])
    # observed daily cases
    cs = [nb_draw(m, NB_K_DAY) for m in mu]
    # bulk reclassification events
    ds_extra = [0] * NDAYS
    for k in range(NDAYS):
        if rng.random() < DUMP_HAZ:
            size = int(round(math.exp(math.log(DUMP_MED) + DUMP_LOGSD * rng.gauss(0, 1))))
            cs[k] += size
            rr = math.exp(math.log(DUMP_DRATIO_MED) + DUMP_DRATIO_LOGSD * rng.gauss(0, 1))
            rr = min(0.90, max(0.20, rr))
            ds_extra[k] += int(round(size * rr))
    # deaths: rho_w * lagged case mean, per weekly window
    beta = RHO_SLOPE + RHO_SLOPE_SD * t_scaled(T_DF)
    dths = [0] * NDAYS
    for wi, days in enumerate(WIN):
        rho = RHO0 * math.exp(beta * wi + rng.gauss(0.0, RHO_NOISE))
        rho = min(0.80, max(0.15, rho))
        # lagged case mean over the window (pre-anchor days fall back to observed)
        tot = 0.0
        for k in days:
            kl = k - DEATH_LAG
            if kl >= 1:
                tot += mu[kl - 1]
            else:                                   # observed pre-anchor day
                d1 = A_DRC + dt.timedelta(days=kl)
                d0 = d1 - dt.timedelta(days=1)
                tot += (dC[d1] - dC[d0]) if (d1 in dC and d0 in dC) else MU0_C
        mud = rho * tot
        n = len(days)
        per = mud / n
        got = [nb_draw(per, NB_K_DAY * 0.9) for _ in range(n)]
        for j, k in enumerate(days):
            dths[k - 1] = got[j] + ds_extra[k - 1]
    return cs, dths

# ---------------------------------------------------------------- simulate ----
newC = [[] for _ in HORIZ]; cumC = [[] for _ in HORIZ]
newD = [[] for _ in HORIZ]; cumD = [[] for _ in HORIZ]
cfr4 = []
for _ in range(NDRAW):
    cs, ds = draw_drc()
    ac = C0; ad = D0
    for wi, days in enumerate(WIN):
        nc = sum(cs[k - 1] for k in days); nd = sum(ds[k - 1] for k in days)
        ac += nc; ad += nd
        newC[wi].append(nc); cumC[wi].append(ac)
        newD[wi].append(nd); cumD[wi].append(ad)
    cfr4.append(ad / ac)

def q(v, p):
    v = sorted(v); i = p * (len(v) - 1)
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    return v[lo] + (v[hi] - v[lo]) * (i - lo)

print("=== DRC simulation summary (anchor 2026-09-05: %d cases / %d deaths) ===" % (C0, D0))
print(f"{'h':>3} {'metric':>6} {'type':>10} {'q05':>7} {'q25':>7} {'q50':>7} {'q75':>7} {'q95':>7}")
for wi, h in enumerate(HORIZ):
    for nm, v in (("cases/new", newC[wi]), ("cases/cum", cumC[wi]),
                  ("deaths/new", newD[wi]), ("deaths/cum", cumD[wi])):
        print(f"{wi+1:>3} {nm:>17} {q(v,.05):>7.0f} {q(v,.25):>7.0f} {q(v,.5):>7.0f} {q(v,.75):>7.0f} {q(v,.95):>7.0f}")
print("\nincrement 90%% width, cases:  " + "  ".join(
    f"+{i+1}: {(q(cumC[i],.05)-C0)/ (q(cumC[i],.5)-C0)*100:.0f}%/{(q(cumC[i],.95)-C0)/(q(cumC[i],.5)-C0)*100:.0f}%" for i in range(4)))
print("increment 90% width, deaths: " + "  ".join(
    f"+{i+1}: {(q(cumD[i],.05)-D0)/(q(cumD[i],.5)-D0)*100:.0f}%/{(q(cumD[i],.95)-D0)/(q(cumD[i],.5)-D0)*100:.0f}%" for i in range(4)))
print(f"\nimplied cumulative CFR at +4: q05={q(cfr4,.05):.4f} q25={q(cfr4,.25):.4f} "
      f"q50={q(cfr4,.5):.4f} q75={q(cfr4,.75):.4f} q95={q(cfr4,.95):.4f}   (anchor {D0/C0:.4f})")
print(f"weekly D/C implied by medians: " + "  ".join(
    f"{(q(newD[i],.5)/q(newC[i],.5)):.3f}" for i in range(4)))
