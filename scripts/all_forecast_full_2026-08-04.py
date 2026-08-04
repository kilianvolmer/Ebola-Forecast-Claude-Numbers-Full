#!/usr/bin/env python3
"""
COMBINED ("all") forecast pass, forecast_date 2026-08-04.
ONE shared Monte-Carlo frame -> all five deliverables, mutually coherent by construction.

  3.1 numbers               forecasts/all/numbers/2026-08-04_full.csv
  3.2 turning points        forecasts/all/turning_points/2026-08-04_full.csv
  3.3 spillover             forecasts/all/spread/2026-08-04_full.csv
  3.4 underreporting        forecasts/all/underreporting/2026-08-04_full.csv
  3.5 late reporting        forecasts/all/future_underreporting/2026-08-04_full.csv

All outbreak figures come from data/processed/ (see scripts/all_forecast_evidence_2026-08-04.py).
Method/parameter provenance is documented in reasoning/2026-08-04_all-forecast-full.md.
"""
import csv, math, datetime as dt
from pathlib import Path
import numpy as np

RNG  = np.random.default_rng(20260804)
N    = 200_000
REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")

# ----------------------------------------------------------------------------- shared frame
FORECAST_DATE = "2026-08-04"
ANCHOR_DATE   = "2026-08-02"          # latest DRC INSP sitrep row in repo (a Sunday week-ending)
CURRENT_WE    = "2026-08-02"          # most recent complete reporting week (Sun week-ending)
HORIZ  = ["+1", "+2", "+3", "+4"]
HDATE  = ["2026-08-09", "2026-08-16", "2026-08-23", "2026-08-30"]
DFA    = [7, 14, 21, 28]
SRC    = "DRC;Uganda"

# anchors (data/processed/DRC_numerical_data_daily.csv row 2026-08-02;
#          data/processed/uganda/*.csv row 2026-07-28, carried forward)
A = {("DRC", "cases"): 3802, ("DRC", "deaths"): 1707,
     ("Uganda", "cases"): 20, ("Uganda", "deaths"): 2}

# de-spiked weekly latent level at the anchor (w/e 08-02 = 540, w/e 07-26 = 545 de-spiked)
L0_CENTRE = 545.0
PHI_LAST  = 0.497          # deaths / same-week cases, mean of the two flat weeks

def q(x, p):  return np.quantile(x, p)
def band(x):  return [q(x, .5), q(x, .25), q(x, .75), q(x, .05), q(x, .95)]

# ============================================================ 1. underreporting posterior (3.4)
# comonotone across country x metric via one shared uniform, so every transform stays coherent
U = RNG.random(N)
from scipy.stats import beta as B, gamma as G

def fit_beta(mean, w90):
    """Beta with the given mean whose ~90% width is w90."""
    sd = w90 / 3.2897
    nu = mean * (1 - mean) / sd**2 - 1
    return mean * nu, (1 - mean) * nu

SPEC = {("DRC", "cases"):    (0.600, 0.410),
        ("DRC", "deaths"):   (0.675, 0.390),
        ("Uganda", "cases"): (0.855, 0.278),
        ("Uganda", "deaths"):(0.900, 0.240)}
RHO = {}
for k, (m, w) in SPEC.items():
    a, b = fit_beta(m, w)
    RHO[k] = B.ppf(U, a, b)

rho_c_drc = RHO[("DRC", "cases")]
cv_rho    = rho_c_drc.std() / rho_c_drc.mean()      # feeds the numbers ascertainment walk

# ============================================================ 2. DRC latent transmission (3.1/3.2/3.3)
# Reactive damped model (RAPIDD lesson: few-parameter models fitted to recent data win short-term).
# log weekly growth follows an AR(1) reverting to an uncertain long-run drift.
L0 = L0_CENTRE * np.exp(RNG.normal(0, 0.080, N))     # true current weekly incidence
g1_c, s1 = math.log(1.000), 0.110                    # week-1 growth, empirical sd of log wk ratio = 0.117
m_c,  sm = math.log(0.955), 0.100                    # long-run drift (response scale-up, no vaccine)
PHI_AR   = 0.65
SIG_EPS  = 0.085

m  = RNG.normal(m_c, sm, N)
x  = np.zeros((N, 5))                                # 5 steps: 4 horizons + 1 continuation check
x[:, 0] = RNG.normal(g1_c, s1, N)
for k in range(1, 5):
    x[:, k] = PHI_AR * x[:, k-1] + (1 - PHI_AR) * m + RNG.normal(0, SIG_EPS, N)

# geographic-spread / backlog-release shock: a genuine upward regime break
shock = RNG.random(N) < 0.10
swk   = RNG.integers(0, 4, N)
for k in range(5):
    hit = shock & (swk <= k)
    x[hit, k] += RNG.uniform(0.10, 0.30, hit.sum()) * (0.75 ** (k - swk[hit]))

LAT = L0[:, None] * np.exp(np.cumsum(x, axis=1))     # latent weekly incidence, weeks +1..+5
lat4 = LAT[:, :4]

# ---- reported counts: ascertainment random walk + backlog batches + NegBin noise
sig_a = 0.5 * cv_rho
A_walk = np.exp(np.cumsum(RNG.normal(0, sig_a, (N, 4)), axis=1))
exp_c  = lat4 * A_walk
# backlog-batch term calibrated on the realised rate: the 07-22 sitrep carried +294 excess
# confirmed cases in ~11 outbreak weeks => ~27/week expected => p 0.14 x Gamma(2, 95) mean 190
batch  = (RNG.random((N, 4)) < 0.14) * RNG.gamma(2.0, 95.0, (N, 4))

def negbin(mu, size):
    mu = np.maximum(mu, 1e-6)
    p  = size / (size + mu)
    return RNG.negative_binomial(size, p)

new_c_drc = negbin(exp_c + batch, 22.0)

phi = np.clip(RNG.normal(PHI_LAST - 0.005 * np.arange(1, 5), 0.050, (N, 4)), 0.25, 0.78)
lagc = np.concatenate([np.full((N, 1), L0_CENTRE), lat4[:, :3]], axis=1)
exp_d = phi * (0.60 * lat4 + 0.40 * lagc) * A_walk
d_batch = (RNG.random((N, 4)) < 0.14) * RNG.gamma(2.0, 65.0, (N, 4))   # 07-22 carried +201 deaths
new_d_drc = negbin(exp_d + d_batch, 26.0)

# ============================================================ 3. Uganda (3.1/3.2)
# 44 days with no confirmed case, 0 active contacts, all 20 cases resolved -> residual risk is
# fresh importation from DRC only. Hazard scales with the SIMULATED DRC incidence.
H0 = 0.076                                            # weekly P(>=1 new confirmed case) at anchor incidence
scale = (lat4 / L0_CENTRE) ** 0.55
h_ug  = 1 - np.exp(np.log(1 - H0) * scale)
seed  = RNG.random((N, 4)) < h_ug
# onward transmission is heavily damped by Uganda's demonstrated containment, but a fresh
# importation now lands in a district whose contact register is closed (0 active contacts),
# so the cluster-size tail is deliberately fatter than the median case.
big   = RNG.random((N, 4)) < 0.30
extra = np.where(big, RNG.poisson(2.2, (N, 4)), RNG.poisson(0.25, (N, 4)))
new_c_ug = (seed * (1 + extra)).astype(int)
p_die = np.clip(RNG.normal(0.34, 0.10, (N, 4)), 0.05, 0.75)
new_d_ug = RNG.binomial(new_c_ug, p_die)
# a death can also land the week after the case
carry = np.zeros((N, 4), dtype=int)
carry[:, 1:] = RNG.binomial(np.maximum(new_c_ug[:, :3] - new_d_ug[:, :3], 0), 0.18)
new_d_ug = new_d_ug + carry

# ============================================================ 4. write NUMBERS (3.1)
def numbers_rows():
    out = []
    for ctry, newc, newd in (("DRC", new_c_drc, new_d_drc), ("Uganda", new_c_ug, new_d_ug)):
        for metric, arr in (("cases", newc), ("deaths", newd)):
            med_new = [int(round(q(arr[:, k], .5))) for k in range(4)]
            for k in range(4):
                b = band(arr[:, k])
                b = sorted(int(round(v)) for v in b[3:4] + b[1:2] + b[0:1] + b[2:3] + b[4:5])
                lo90, lo50, med, hi50, hi90 = b
                med = med_new[k]
                lo90, lo50 = min(lo90, med), min(max(lo50, lo90), med)
                hi50, hi90 = max(hi50, med), max(hi90, max(hi50, med))
                out.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], ctry, metric, "new",
                            HORIZ[k], HDATE[k], med, lo50, hi50, lo90, hi90])
            # cumulative: band the increment, re-centre the median on anchor + sum of medians
            cum = np.cumsum(arr, axis=1)
            anch = A[(ctry, metric)]
            for k in range(4):
                b = band(cum[:, k])
                med = anch + sum(med_new[:k+1])
                lo50, hi50 = anch + b[1], anch + b[2]
                lo90, hi90 = anch + b[3], anch + b[4]
                vals = [int(round(v)) for v in (lo90, lo50, med, hi50, hi90)]
                lo90, lo50, med2, hi50, hi90 = vals
                med2 = med
                lo90 = max(anch, min(lo90, med2)); lo50 = max(lo90, min(lo50, med2))
                hi50 = max(med2, hi50);            hi90 = max(hi50, hi90)
                out.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], ctry, metric, "cumulative",
                            HORIZ[k], HDATE[k], med2, lo50, hi50, lo90, hi90])
    return out

# ============================================================ 5. TURNING POINTS (3.2)
# classify the LATENT path (separates reporting artifacts from real turns).
# current regime ghat = 1.035/wk (recent near-flat read: 1-wk 0.991, 2-wk 1.084, 14-d fit 1.021)
REACC, CONT_LO, DECL = 1.12, 0.97, 0.90

def drc_regimes(latent, base):
    P = {}
    for k in range(4):
        a = (latent[:, k] / base) ** (1.0 / (k + 1))
        e_next = np.exp(x[:, k + 1])                       # still falling beyond the endpoint?
        reacc = a >= REACC
        decl  = (a < DECL) & (e_next <= 0.97) & ~reacc
        cont  = (a >= CONT_LO) & (a < REACC)
        plat  = ~(reacc | decl | cont)
        P[k] = dict(reacceleration=reacc.mean(), peak_decline=decl.mean(),
                    continued_trend=cont.mean(), plateau=plat.mean())
    return P

P_case = drc_regimes(lat4, L0)
# deaths: lagged 0.6/0.4 smooth of the latent case path -> mutes near-term change by construction
lat_d = 0.60 * lat4 + 0.40 * np.concatenate([L0[:, None], lat4[:, :3]], axis=1)
P_death = drc_regimes(lat_d, L0)

def round_regimes(p):
    """2 dp, mutually exclusive, sums to 1 exactly, all interior."""
    keys = ["continued_trend", "plateau", "peak_decline", "reacceleration"]
    v = {k: max(0.01, min(0.97, round(p[k], 2))) for k in keys}
    diff = round(1.0 - sum(v.values()), 2)
    order = sorted(keys, key=lambda k: -v[k])
    i = 0
    while abs(diff) > 1e-9:
        step = 0.01 if diff > 0 else -0.01
        k = order[i % len(order)]
        if 0.01 <= v[k] + step <= 0.97:
            v[k] = round(v[k] + step, 2); diff = round(diff - step, 2)
        i += 1
    return v

UG_CASE = {0: dict(continued_trend=.92, plateau=.05, peak_decline=.01, reacceleration=.02),
           1: dict(continued_trend=.85, plateau=.09, peak_decline=.02, reacceleration=.04),
           2: dict(continued_trend=.79, plateau=.12, peak_decline=.03, reacceleration=.06),
           3: dict(continued_trend=.73, plateau=.15, peak_decline=.04, reacceleration=.08)}
UG_DEATH = {0: dict(continued_trend=.96, plateau=.02, peak_decline=.01, reacceleration=.01),
            1: dict(continued_trend=.92, plateau=.05, peak_decline=.01, reacceleration=.02),
            2: dict(continued_trend=.88, plateau=.07, peak_decline=.02, reacceleration=.03),
            3: dict(continued_trend=.84, plateau=.09, peak_decline=.03, reacceleration=.04)}

def turning_rows():
    out = []
    tbl = {("DRC", "cases"): {k: round_regimes(P_case[k]) for k in range(4)},
           ("DRC", "deaths"): {k: round_regimes(P_death[k]) for k in range(4)},
           ("Uganda", "cases"): UG_CASE, ("Uganda", "deaths"): UG_DEATH}
    # enforce: death any_substantial_change <= case at the same horizon
    for ctry in ("DRC", "Uganda"):
        for k in range(4):
            c = tbl[(ctry, "cases")][k]; d = tbl[(ctry, "deaths")][k]
            ac = round(1 - c["continued_trend"], 2); ad = round(1 - d["continued_trend"], 2)
            while ad > ac:
                big = max(("plateau", "peak_decline", "reacceleration"), key=lambda z: d[z])
                if d[big] <= 0.01: break
                d[big] = round(d[big] - 0.01, 2)
                d["continued_trend"] = round(d["continued_trend"] + 0.01, 2)
                ad = round(1 - d["continued_trend"], 2)
    for ctry in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            for k in range(4):
                v = tbl[(ctry, metric)][k]
                anyc = round(v["plateau"] + v["peak_decline"] + v["reacceleration"], 2)
                for ev, p in (("continued_trend", v["continued_trend"]),
                              ("any_substantial_change", anyc),
                              ("plateau", v["plateau"]),
                              ("peak_decline", v["peak_decline"]),
                              ("reacceleration", v["reacceleration"])):
                    out.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], ctry, metric, ev,
                                HORIZ[k], HDATE[k], f"{p:.2f}"])
    return out, tbl

# ============================================================ 6. SPILLOVER (3.3)
# hazard integrates the SIMULATED DRC weekly incidence, so faster DRC growth lifts every neighbour
NB = [("South Sudan", 1.00, 0.45), ("Rwanda", 0.77, 0.25), ("Tanzania", 0.50, 0.28),
      ("Kenya", 0.45, 0.22), ("Burundi", 0.34, 0.35), ("Central African Republic", 0.32, 0.45),
      ("Republic of the Congo", 0.20, 0.35), ("Zambia", 0.16, 0.28), ("Angola", 0.135, 0.30)]
# travel + incubation (~9 d) + confirmation kernel: share of a week's cases that have produced a
# *detected* importation m weeks later.  PSI shifts local transmission by one generation (~15 d).
KER   = [0.15, 0.55, 0.85, 1.00, 1.00, 1.00, 1.00]
PSI   = [0.15, 0.35, 0.62, 0.85]
C_REF = 0.0440                # per 1000 confirmed cases per unit connectivity weight (see reasoning)

# INCREMENTAL exportation pressure between the anchor and horizon k: the pre-anchor weeks still
# contribute (their kernel is only partly spent at the anchor), but the already-elapsed part is
# removed so the +1 hazard is not double counted.
PRE = {-1: 545.0, -2: 460.0}                 # de-spiked w/e 2026-07-26 and w/e 2026-07-19
W0  = 545.0                                  # anchor week w/e 2026-08-02 (latent level)
def kf(m):  return 0.0 if m < 0 else KER[min(m, len(KER) - 1)]
dE = np.zeros((N, 4))
for k in range(1, 5):
    tot = np.zeros(N)
    for j, wj in list(PRE.items()) + [(0, W0)]:
        tot += wj * (kf(k - j) - kf(-j))
    for j in range(1, k + 1):
        tot += lat4[:, j - 1] * kf(k - j)
    dE[:, k - 1] = tot / 1000.0

def spread_rows():
    imp = {}; loc = {}
    for name, w, qq in NB:
        pi = np.array([np.mean(1 - np.exp(-C_REF * w * dE[:, k])) for k in range(4)])
        pl = np.array([qq * np.mean(1 - np.exp(-C_REF * w * PSI[k] * dE[:, k])) for k in range(4)])
        pi = np.maximum.accumulate(np.round(pi, 4))
        pl = np.maximum.accumulate(np.round(np.minimum(pl, pi), 4))
        imp[name], loc[name] = pi, pl
    anyi = np.round(1 - np.prod([1 - imp[n] for n, _, _ in NB], axis=0), 4)
    anyl = np.round(1 - np.prod([1 - loc[n] for n, _, _ in NB], axis=0), 4)
    out = []
    for name, _, _ in NB:
        for ev, arr in (("imported_case", imp[name]), ("local_transmission", loc[name])):
            for k in range(4):
                out.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], SRC, name, ev,
                            HORIZ[k], HDATE[k], f"{arr[k]:.4f}"])
    for ev, arr in (("imported_case", anyi), ("local_transmission", anyl)):
        for k in range(4):
            out.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], SRC, "ANY_NEIGHBOUR", ev,
                        HORIZ[k], HDATE[k], f"{arr[k]:.4f}"])
    return out, imp, loc, anyi, anyl

# ============================================================ 7. UNDERREPORTING rows (3.4)
def under_rows():
    out = []
    for ctry in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            r = RHO[(ctry, metric)]
            rq = [q(r, p) for p in (.5, .25, .75, .05, .95)]
            uq = [1 - q(r, p) for p in (.5, .75, .25, .95, .05)]
            fq = [1 / q(r, p) for p in (.5, .75, .25, .95, .05)]
            out.append([FORECAST_DATE, ANCHOR_DATE, ctry, metric, "reporting_rate"] +
                       [f"{v:.3f}" for v in rq])
            out.append([FORECAST_DATE, ANCHOR_DATE, ctry, metric, "underreporting_rate"] +
                       [f"{v:.3f}" for v in uq])
            out.append([FORECAST_DATE, ANCHOR_DATE, ctry, metric, "underreporting_factor"] +
                       [f"{v:.2f}" for v in fq])   # brief: rates 3 dp, factor 2 dp
    return out

# ============================================================ 8. LATE REPORTING (3.5)
# right-truncation in closed form: reported share by t = rho * mean_over_onsets F_delay(t - onset)
DELAY = {("DRC", "cases"):    (9.5, 2.5, 0.72),
         ("DRC", "deaths"):   (6.5, 2.0, 0.85),
         ("Uganda", "cases"): (7.0, 2.5, 0.65),
         ("Uganda", "deaths"):(5.0, 2.0, 0.80)}
ELAPSED_ANCHOR = np.arange(0, 7)             # anchor 08-02 == week-ending; onsets 07-27..08-02

def late_rows():
    out = []
    for ctry in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            mu0, sdmu, cv = DELAY[(ctry, metric)]
            mu = np.clip(RNG.normal(mu0, sdmu, N), 1.5, None)
            shape = 1.0 / cv**2
            scale = mu / shape
            rho = RHO[(ctry, metric)]

            def R(days_after_we):
                el = ELAPSED_ANCHOR + days_after_we
                f = np.zeros(N)
                for e in el:
                    f += G.cdf(e, shape, scale=scale)
                return rho * f / len(el)

            R0 = R(0)
            Rk = [R(7 * (k + 1)) for k in range(4)]
            u  = 1 - R0
            still = [1 - r for r in Rk]
            late  = [Rk[0] - R0] + [Rk[k] - Rk[k-1] for k in range(1, 4)]

            def row(qty, hor, hwe, arr):
                b = [q(arr, p) for p in (.5, .25, .75, .05, .95)]
                b = [min(max(v, 0.0), 1.0) for v in b]
                out.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WE, ctry, metric, qty,
                            hor, hwe] + [f"{v:.3f}" for v in b])

            row("unreported_this_week", "0", CURRENT_WE, u)
            for k in range(4):
                row("late_report_fraction", HORIZ[k], HDATE[k], late[k])
            for k in range(4):
                row("still_unreported_fraction", HORIZ[k], HDATE[k], still[k])
    return out

# ------------------------------------------------------------ enforce the late-reporting identities
def fix_late(rows):
    """Re-derive published late_report medians from the (u, still) ladder so the printed
    numbers satisfy still_k = u - sum(late_<=k) and u = sum(late) + still_4 exactly at 3 dp;
    rescale each row's 50/90% limits by the same factor."""
    idx = {}
    for i, r in enumerate(rows):
        idx[(r[3], r[4], r[5], r[6])] = i
    for ctry in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            u = float(rows[idx[(ctry, metric, "unreported_this_week", "0")]][8])
            st = [float(rows[idx[(ctry, metric, "still_unreported_fraction", h)]][8]) for h in HORIZ]
            st = [min(s, u) for s in st]
            st = list(np.minimum.accumulate(st))
            prev = u
            for k, h in enumerate(HORIZ):
                i = idx[(ctry, metric, "still_unreported_fraction", h)]
                rows[i][8] = f"{st[k]:.3f}"
                new = round(prev - st[k], 3)
                j = idx[(ctry, metric, "late_report_fraction", h)]
                old = float(rows[j][8])
                f = new / old if old > 1e-9 else 1.0
                for col in range(8, 13):
                    rows[j][col] = f"{min(max(float(rows[j][col]) * f, 0.0), 1.0):.3f}"
                rows[j][8] = f"{new:.3f}"
                prev = st[k]
    return rows

# ============================================================ write
def write(sub, header, rows):
    p = REPO / "forecasts" / "all" / sub / f"{FORECAST_DATE}_full.csv"
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)
    print(f"wrote {p}  ({len(rows)} rows)")
    return p

H_NUM  = "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90".split(",")
H_TP   = "forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability".split(",")
H_SP   = "forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability".split(",")
H_UR   = "forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90".split(",")
H_LR   = "forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,median,lo50,hi50,lo90,hi90".split(",")

nrows = numbers_rows()
trows, tbl = turning_rows()
srows, imp, loc, anyi, anyl = spread_rows()
urows = under_rows()
lrows = fix_late(late_rows())

write("numbers", H_NUM, nrows)
write("turning_points", H_TP, trows)
write("spread", H_SP, srows)
write("underreporting", H_UR, urows)
write("future_underreporting", H_LR, lrows)

# ============================================================ diagnostics
print("\n--- DRC latent weekly incidence medians:", [round(float(np.median(lat4[:, k])), 1) for k in range(4)])
print("--- DRC new cases  med:", [int(round(q(new_c_drc[:, k], .5))) for k in range(4)])
print("--- DRC new deaths med:", [int(round(q(new_d_drc[:, k], .5))) for k in range(4)])
cc = A[("DRC", "cases")] + np.cumsum([int(round(q(new_c_drc[:, k], .5))) for k in range(4)])
dd = A[("DRC", "deaths")] + np.cumsum([int(round(q(new_d_drc[:, k], .5))) for k in range(4)])
print("--- DRC cum cases :", list(cc), " cum deaths:", list(dd))
print("--- implied cumulative CFR:", [round(float(d/c), 4) for c, d in zip(cc, dd)])
print("--- Uganda P(>=1 new case by +k):",
      [round(float((np.cumsum(new_c_ug, axis=1)[:, k] > 0).mean()), 3) for k in range(4)])
print("--- rho medians:", {f"{k[0]}/{k[1]}": round(float(np.median(v)), 3) for k, v in RHO.items()})
print("--- cv(rho DRC cases):", round(float(cv_rho), 4), " sigma_a:", round(float(sig_a), 4))
print("--- DRC case regimes:", [{k2: round(v2, 3) for k2, v2 in P_case[k].items()} for k in range(4)])
print("--- DRC death regimes:", [{k2: round(v2, 3) for k2, v2 in P_death[k].items()} for k in range(4)])
print("--- ANY imported:", list(anyi), " ANY local:", list(anyl))
print("--- sum imported +4:", round(float(sum(imp[n][3] for n, _, _ in NB)), 4),
      " max:", round(float(max(imp[n][3] for n, _, _ in NB)), 4))
