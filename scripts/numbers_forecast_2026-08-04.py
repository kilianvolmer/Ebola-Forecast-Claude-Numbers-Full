#!/usr/bin/env python3
"""
Four-week-ahead probabilistic forecast of REPORTED CONFIRMED cases and deaths
for the 2026 Bundibugyo EVD outbreak (DRC + Uganda).

forecast_date : 2026-08-04
Output        : forecasts/numbers/2026-08-04_full.csv
Reasoning     : reasoning/2026-08-04_numbers-forecast-full.md

Outbreak inputs come ONLY from data/processed/ (INSP RDC daily SitReps; Uganda MoH
dashboard).  Method/parameter inputs are cited in the reasoning file:
  M1 WHO Ebola Response Team, NEJM 2014;371:1481-95  - serial interval 15.3 d (sd 9.3)
  M2 Wallinga & Lipsitch, Proc R Soc B 2007;274:599  - R = (1+r/b)^a
  M3 Viboud, Simonsen & Chowell, Epidemics 2016      - generalized-growth model, p<1
  M4 Viboud et al., Epidemics 2018 (RAPIDD challenge)- simple reactive models + ensembles
  M5 Funk et al., PLOS Comput Biol 2019              - calibration decays past 2-3 wk
  M6 CDC, History of Ebola Outbreaks                 - BDBV 2007 UGA 131/42; 2012 DRC 62/34
  M7 CEPI, Bundibugyo virus explainer                - CFR 30-50%, no licensed BDBV vaccine
  M8 Lau et al., PNAS 2017 (EVD superspreading)      - offspring NB dispersion k ~ 0.37
  M9 Hanley & Lippman-Hand, JAMA 1983                - rule of three for zero numerators
  M10 WHO end-of-outbreak criteria                   - 42-day (2 incubation period) rule

Seed 20260804.  No network access at run time.
"""
from __future__ import annotations
import csv, math, datetime as dt
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DRC_CSV = ROOT / "data/processed/DRC_numerical_data_daily.csv"
UGA_CSV = ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv"
UGA_SNAP = ROOT / "data/processed/uganda/numerical_data_uganda_numerical_values.csv"
OUT_CSV = ROOT / "forecasts/numbers/2026-08-04_full.csv"

FORECAST_DATE = dt.date(2026, 8, 4)
N = 200_000
rng = np.random.default_rng(20260804)
D = dt.date.fromisoformat

# ---------------------------------------------------------------- load data
def load_drc():
    rows = []
    with DRC_CSV.open() as f:
        for r in csv.DictReader(f):
            if not r.get("date"):
                continue
            def g(k):
                v = (r.get(k) or "").strip()
                return int(v) if v else None
            rows.append(dict(date=D(r["date"]),
                             cases=g("national_cumulative_confirmed_cases"),
                             deaths=g("national_cumulative_confirmed_deaths")))
    rows.sort(key=lambda x: x["date"])
    return rows


def interp_cum(rows, key):
    pts = [(r["date"], r[key]) for r in rows if r[key] is not None]
    out = {}
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        n = (d1 - d0).days
        for i in range(n):
            out[d0 + dt.timedelta(days=i)] = v0 + (v1 - v0) * i / n
    out[pts[-1][0]] = pts[-1][1]
    return out


drc = load_drc()
cumC = interp_cum(drc, "cases")
cumD = interp_cum(drc, "deaths")
days = sorted(cumC)
newC = {d: cumC[d] - cumC[d - dt.timedelta(days=1)] for d in days[1:]}
newD = {d: cumD[d] - cumD[d - dt.timedelta(days=1)] for d in days[1:]}

# --- de-spike the 2026-07-22 bulk reclassification (see diagnostics script) ---
SPIKE = D("2026-07-22")
ds_days = sorted(newC)
_si = ds_days.index(SPIKE)
flank = [ds_days[j] for j in range(max(0, _si - 4), min(len(ds_days), _si + 5)) if j != _si]
mc = float(np.mean([newC[x] for x in flank]))
md = float(np.mean([newD[x] for x in flank]))
SPIKE_EXCESS_C = newC[SPIKE] - mc
SPIKE_EXCESS_D = newD[SPIKE] - md
SPIKE_CFR = newD[SPIKE] / newC[SPIKE]
dsC, dsD = dict(newC), dict(newD)
dsC[SPIKE], dsD[SPIKE] = mc, md

ANCHOR_DRC = drc[-1]["date"]
CASES0 = drc[-1]["cases"]
DEATHS0 = drc[-1]["deaths"]
assert ANCHOR_DRC == D("2026-08-02") and ANCHOR_DRC.weekday() == 6, "anchor must be Sun 2026-08-02"

trail7_C = sum(dsC[ANCHOR_DRC - dt.timedelta(days=k)] for k in range(7))
trail7_D = sum(dsD[ANCHOR_DRC - dt.timedelta(days=k)] for k in range(7))
I0_LEVEL = trail7_C / 7.0                     # 77.14 de-spiked confirmed cases/day
CFR_TRAIL7 = trail7_D / trail7_C              # 0.500

# empirical negative-binomial dispersion of single-day observed increments
obs_dates = {r["date"] for r in drc}
sing = [(d, dsC[d], dsD[d]) for d in ds_days[-28:]
        if d in obs_dates and (d - dt.timedelta(days=1)) in obs_dates]
vc = np.array([x[1] for x in sing]); vd = np.array([x[2] for x in sing])
k_case = float(vc.mean() ** 2 / max(vc.var(ddof=1) - vc.mean(), 1e-9))
k_death = float(vd.mean() ** 2 / max(vd.var(ddof=1) - vd.mean(), 1e-9))
K_CASE = min(max(k_case, 3.0), 25.0)
K_DEATH = min(max(k_death, 3.0), 25.0)

# ---------------------------------------------------------------- horizons
def next_sundays(after: dt.date, n: int):
    d = after + dt.timedelta(days=(6 - after.weekday()) % 7)
    if d < after:
        d += dt.timedelta(days=7)
    return [d + dt.timedelta(days=7 * i) for i in range(n)]


HORIZ = next_sundays(FORECAST_DATE, 4)
assert all(h.weekday() == 6 for h in HORIZ)
assert HORIZ == [D("2026-08-09"), D("2026-08-16"), D("2026-08-23"), D("2026-08-30")]

# ---------------------------------------------------------------- DRC model
# damped-growth daily incidence (M3-motivated); ensemble over scenarios (M4)
I0 = np.exp(rng.normal(math.log(I0_LEVEL), 0.10, N))
r0 = rng.normal(+0.004, 0.016, N)
rinf = rng.normal(-0.011, 0.022, N)
tau = np.exp(rng.normal(math.log(21.0), 0.50, N))

# reporting-cutoff lag: cumulative "as reported on horizon_date" may be 0-3 days stale
lag = rng.choice([0, 1, 2, 3], size=N, p=[0.70, 0.18, 0.08, 0.04])

# CFR for transmission-derived confirmations (deaths modelled at lag 0; see reasoning)
cfr_lvl = rng.normal(0.497, 0.042, N)
cfr_drift = rng.normal(-0.002, 0.010, N)
cfr_batch = np.clip(rng.normal(0.66, 0.08, N), 0.35, 0.92)

P_BATCH = 0.15          # per-week probability of a bulk retrospective-confirmation dump
BATCH_MED, BATCH_SIG = 250.0, 0.60


def cum_int_r(t):
    """integral_0^t r(s) ds for r(s) = rinf + (r0-rinf) exp(-s/tau)"""
    return rinf * t + (r0 - rinf) * tau * (1.0 - np.exp(-t / tau))


drc_new_cases = np.zeros((4, N), dtype=np.int64)
drc_new_deaths = np.zeros((4, N), dtype=np.int64)
drc_batch_cases = np.zeros((4, N), dtype=np.int64)

for h in range(4):
    t_end = (HORIZ[h] - ANCHOR_DRC).days - lag          # effective days of data included
    t_beg = t_end - 7
    # expected de-spiked transmission confirmations in the window: Simpson over the week
    tm = (t_beg + t_end) / 2.0
    mult = (np.exp(cum_int_r(np.maximum(t_beg, 0.0))) +
            4 * np.exp(cum_int_r(np.maximum(tm, 0.0))) +
            np.exp(cum_int_r(np.maximum(t_end, 0.0)))) / 6.0
    mu = I0 * 7.0 * mult
    mu *= np.exp(rng.normal(0.0, 0.05, N))              # reporting-regime noise
    # negative binomial (gamma-Poisson) with the empirical daily dispersion, 7 days pooled
    shape = 7.0 * K_CASE
    lam = rng.gamma(shape, mu / shape)
    trans = rng.poisson(lam)

    # bulk retrospective-confirmation dump out of the investigation backlog
    hit = rng.random(N) < P_BATCH
    bsize = np.where(hit, rng.lognormal(math.log(BATCH_MED), BATCH_SIG, N), 0.0)
    batch = rng.poisson(bsize)

    drc_new_cases[h] = trans + batch
    drc_batch_cases[h] = batch

    cfr_h = np.clip(cfr_lvl + cfr_drift * (h + 1), 0.25, 0.75)
    dmu = cfr_h * trans + cfr_batch * batch
    dshape = 7.0 * K_DEATH
    dlam = rng.gamma(dshape, np.maximum(dmu, 1e-6) / dshape)
    deaths = rng.poisson(dlam)
    drc_new_deaths[h] = np.minimum(deaths, drc_new_cases[h])

drc_cum_cases = CASES0 + np.cumsum(drc_new_cases, axis=0)
drc_cum_deaths = DEATHS0 + np.cumsum(drc_new_deaths, axis=0)

# ------------------------------------------------------------ Uganda model
with UGA_CSV.open() as f:
    uga = list(csv.DictReader(f))
ANCHOR_UGA = D(uga[-1]["date"])
UCASES0 = int(uga[-1]["cumulative_confirmed_cases"])
with UGA_SNAP.open() as f:
    usnap = list(csv.DictReader(f))
UDEATHS0 = int(usnap[-1]["cumulative_deaths"])
U_IMPORTED = int(usnap[-1]["imported_cases"])
U_LOCAL = int(usnap[-1]["local_cases"])
LAST_UGA_CASE = D([r["date"] for r in uga if int(r["new_confirmed_cases"]) > 0][-1])

# exposure calibration: phase 1 (pre-hardening) vs phase 2 (hardened, zero events)
P1A, P1B = D("2026-05-14"), LAST_UGA_CASE
P2A, P2B = LAST_UGA_CASE, ANCHOR_DRC
def drc_cum_at(d):
    return [r["cases"] for r in drc if r["date"] <= d][-1]
EXP1 = drc_cum_at(P1B) - drc_cum_at(P1A)
EXP2 = drc_cum_at(P2B) - drc_cum_at(P2A)
RATE1 = UCASES0 / EXP1                       # 0.01923 per source case, pre-hardening
# Jeffreys Gamma(0.5, EXP2) posterior for the phase-2 rate (0 events over EXP2 source cases)
lam_hold = rng.gamma(0.5, 1.0 / EXP2, N)
RULE_OF_THREE = 3.0 / EXP2                   # M9 cross-check on the zero-event upper bound

# control-erosion scenario: absorbing, cumulative probability by horizon
EROSION_P = np.array([0.025, 0.050, 0.080, 0.110])
lam_erode = rng.gamma(2.0, 1.4e-3 / 2.0, N)  # ~1/14 of the pre-hardening rate
u_er = rng.random(N)

# DRC exposure already reported inside Uganda's +1 window (ANCHOR_UGA -> ANCHOR_DRC)
EXP_KNOWN_PLUS1 = drc_cum_at(ANCHOR_DRC) - drc_cum_at(ANCHOR_UGA)

SEC_MEAN, SEC_K = 0.35, 0.40                 # secondaries per importation (5 local / 15 imported)
P_VISIBLE = 0.85                             # event appears in the frozen MoH feed by horizon_date
CFR_NEW = rng.beta(2.0, 6.0, N)              # mean 0.25; straddles Uganda 2/20 and BDBV 30-50%

uga_new_cases = np.zeros((4, N), dtype=np.int64)
uga_new_deaths = np.zeros((4, N), dtype=np.int64)
carry = np.zeros(N, dtype=np.int64)          # cases occurring but not yet visible in the feed

for h in range(4):
    exposure = drc_new_cases[h].astype(float)
    if h == 0:
        exposure = exposure + EXP_KNOWN_PLUS1
    eroded = u_er < EROSION_P[h]
    lam = np.where(eroded, lam_erode, lam_hold)
    events = rng.poisson(lam * exposure)
    total = np.zeros(N, dtype=np.int64)
    idx = np.nonzero(events > 0)[0]
    if idx.size:
        n_ev = events[idx]
        p = SEC_K / (SEC_K + SEC_MEAN)
        sec = rng.negative_binomial(SEC_K * n_ev, p)
        total[idx] = n_ev + sec
    pool = total + carry
    shown = rng.binomial(pool, P_VISIBLE)
    carry = pool - shown
    uga_new_cases[h] = shown
    uga_new_deaths[h] = rng.binomial(shown, CFR_NEW)

uga_cum_cases = UCASES0 + np.cumsum(uga_new_cases, axis=0)
uga_cum_deaths = UDEATHS0 + np.cumsum(uga_new_deaths, axis=0)

# ------------------------------------------------------------ quantiles
QS = [0.05, 0.25, 0.50, 0.75, 0.95]


def q(a):
    return [int(round(x)) for x in np.quantile(a, QS)]


def order(v):
    lo90, lo50, med, hi50, hi90 = v
    lo50 = min(lo50, med); lo90 = min(lo90, lo50)
    hi50 = max(hi50, med); hi90 = max(hi90, hi50)
    return [max(0, x) for x in (lo90, lo50, med, hi50, hi90)]


records = {}
for country, newc, newd, cumc, cumd, anchor, c0, d0 in [
        ("DRC", drc_new_cases, drc_new_deaths, drc_cum_cases, drc_cum_deaths,
         ANCHOR_DRC, CASES0, DEATHS0),
        ("Uganda", uga_new_cases, uga_new_deaths, uga_cum_cases, uga_cum_deaths,
         ANCHOR_UGA, UCASES0, UDEATHS0)]:
    for metric, arr_new, arr_cum, base in [("cases", newc, cumc, c0),
                                           ("deaths", newd, cumd, d0)]:
        for h in range(4):
            records[(country, metric, "new", h)] = order(q(arr_new[h]))
            records[(country, metric, "cumulative", h)] = order(q(arr_cum[h]))

# --- post-processing ------------------------------------------------------
# (a) cumulative median == anchor + running sum of weekly-new medians (exact identity)
for country, base_c, base_d in [("DRC", CASES0, DEATHS0), ("Uganda", UCASES0, UDEATHS0)]:
    for metric, base in [("cases", base_c), ("deaths", base_d)]:
        run = base
        for h in range(4):
            run += records[(country, metric, "new", h)][2]
            v = records[(country, metric, "cumulative", h)]
            shift = run - v[2]
            records[(country, metric, "cumulative", h)] = order([x + shift for x in v])

# (b) interval widths must be non-decreasing with horizon
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            for h in range(1, 4):
                prev = records[(country, metric, typ, h - 1)]
                cur = records[(country, metric, typ, h)]
                w50p, w90p = prev[3] - prev[1], prev[4] - prev[0]
                w50c, w90c = cur[3] - cur[1], cur[4] - cur[0]
                if w50c < w50p:
                    cur[3] += (w50p - w50c)
                if (cur[4] - cur[0]) < w90p:
                    cur[4] += w90p - (cur[4] - cur[0])
                records[(country, metric, typ, h)] = order(cur)

# (c) cumulative bounds may never fall below the anchor, and must be non-decreasing
for country, base_c, base_d in [("DRC", CASES0, DEATHS0), ("Uganda", UCASES0, UDEATHS0)]:
    for metric, base in [("cases", base_c), ("deaths", base_d)]:
        prev = None
        for h in range(4):
            v = records[(country, metric, "cumulative", h)]
            v = [max(x, base) for x in v]
            if prev is not None:
                v = [max(a, b) for a, b in zip(v, prev)]
            records[(country, metric, "cumulative", h)] = order(v)
            prev = records[(country, metric, "cumulative", h)]

# (d) a near-zero median must not collapse the upper bound (explicit instruction)
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for h in range(4):
            v = records[(country, metric, "new", h)]
            if v[4] < 1:
                v[4] = 1
            records[(country, metric, "new", h)] = order(v)
            cv = records[(country, metric, "cumulative", h)]
            base = (UCASES0 if metric == "cases" else UDEATHS0) if country == "Uganda" \
                else (CASES0 if metric == "cases" else DEATHS0)
            if cv[4] <= base:
                cv[4] = base + 1
            records[(country, metric, "cumulative", h)] = order(cv)

# ------------------------------------------------------------ write CSV
HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,"
          "horizon,horizon_date,median,lo50,hi50,lo90,hi90")
OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
lines = [HEADER]
for country, anchor in [("DRC", ANCHOR_DRC), ("Uganda", ANCHOR_UGA)]:
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            for h in range(4):
                lo90, lo50, med, hi50, hi90 = records[(country, metric, typ, h)]
                lines.append(",".join(map(str, [
                    FORECAST_DATE, anchor, (HORIZ[h] - anchor).days, country, metric, typ,
                    f"+{h+1}", HORIZ[h], med, lo50, hi50, lo90, hi90])))
OUT_CSV.write_text("\n".join(lines) + "\n")

# ------------------------------------------------------------ report + self-check
print(f"anchors: DRC {ANCHOR_DRC} {CASES0}/{DEATHS0} | Uganda {ANCHOR_UGA} {UCASES0}/{UDEATHS0}")
print(f"de-spike 2026-07-22: excess {SPIKE_EXCESS_C:.0f} cases / {SPIKE_EXCESS_D:.0f} deaths, "
      f"within-step CFR {SPIKE_CFR:.3f}")
print(f"I0 = {I0_LEVEL:.2f} de-spiked confirmed cases/day (trailing-7 at anchor = {trail7_C:.0f})")
print(f"trailing-7 de-spiked CFR = {CFR_TRAIL7:.3f}; NB dispersion k_case={K_CASE:.2f} k_death={K_DEATH:.2f}")
print(f"Uganda: phase-1 rate {RATE1:.5f}/source case over {EXP1} cases; phase-2 zero events over "
      f"{EXP2} cases; Jeffreys mean {0.5/EXP2:.3e}; rule-of-three 95% upper {RULE_OF_THREE:.3e}")
print(f"Uganda +1 window contains {EXP_KNOWN_PLUS1} already-reported DRC cases "
      f"({ANCHOR_UGA} -> {ANCHOR_DRC})")
print(f"last Uganda case {LAST_UGA_CASE}; 42-day rule date {LAST_UGA_CASE + dt.timedelta(days=42)}; "
      f"days since at forecast_date {(FORECAST_DATE - LAST_UGA_CASE).days}")

print("\nposterior probabilities")
for h in range(4):
    print(f"  +{h+1} {HORIZ[h]}  P(DRC weekly new < 540 de-spiked run-rate) = "
          f"{(drc_new_cases[h] < trail7_C).mean():.3f}   P(batch dump) = "
          f"{(drc_batch_cases[h] > 0).mean():.3f}   "
          f"P(any Uganda new case by here) = {(uga_cum_cases[h] > UCASES0).mean():.3f}   "
          f"P(any Uganda new death) = {(uga_cum_deaths[h] > UDEATHS0).mean():.3f}")

print("\nUganda raw predictive detail (before any post-processing)")
for h in range(4):
    nw, cw = uga_new_cases[h], uga_cum_cases[h]
    print(f"  +{h+1}: P(new>=1 in window) = {(nw >= 1).mean():.3f}  "
          f"raw new q95 = {np.quantile(nw, 0.95):.0f}  q99 = {np.quantile(nw, 0.99):.0f}  "
          f"P(cum deaths>=3) = {(uga_cum_deaths[h] >= 3).mean():.3f}  "
          f"P(cum deaths>=4) = {(uga_cum_deaths[h] >= 4).mean():.3f}  "
          f"P(cum cases>=25) = {(cw >= 25).mean():.4f}")

print("\nimplied CFR on the median path")
for h in range(4):
    cc = records[("DRC", "cases", "cumulative", h)][2]
    dd = records[("DRC", "deaths", "cumulative", h)][2]
    nc = records[("DRC", "cases", "new", h)][2]
    nd = records[("DRC", "deaths", "new", h)][2]
    print(f"  +{h+1}: cumulative {dd}/{cc} = {dd/cc:.4f}   incremental {nd}/{nc} = {nd/nc:.4f}")
for h in (0, 3):
    per_draw = drc_cum_deaths[h] / drc_cum_cases[h]
    lo, hi = np.quantile(per_draw, [0.05, 0.95])
    inc = drc_new_deaths[h] / np.maximum(drc_new_cases[h], 1)
    ilo, ihi = np.quantile(inc, [0.05, 0.95])
    print(f"  +{h+1} per-draw cumulative CFR 90% [{lo:.3f}, {hi:.3f}]; "
          f"incremental 90% [{ilo:.3f}, {ihi:.3f}]")

print("\ncoverage of alternative extrapolations by the DRC +4 cumulative-case predictive")
for lbl, val in [("flat at 77.14/d", 3802 + 2160), ("last weekly ratio 0.985", 3802 + 2096),
                 ("14-d trailing-7 OLS +0.0192", 3802 + 2860),
                 ("21-d trailing-7 OLS +0.0337", 3802 + 3592),
                 ("28-d trailing-7 OLS +0.0269", 3802 + 3223),
                 ("geo-mean weekly ratio 1.168", 3802 + 2994),
                 ("GGM p=0.726 42-d fit", 6826),
                 ("14-d DAILY OLS +0.0022", 6028), ("21-d DAILY OLS +0.0134", 6421),
                 ("28-d DAILY OLS +0.0221", 6792), ("hard turn r=-0.030/d at once", 5263),
                 ("weekly new decays to ~300 by wk4", 5442)]:
    pr = (drc_cum_cases[3] >= val).mean()
    print(f"  {lbl:<32} 08-30 cum {val:6d}   P(forecast >= this) = {pr:.3f}")

print("\nSELF-CHECK")
ok = True
with OUT_CSV.open() as f:
    txt = f.read().strip().split("\n")
assert txt[0] == HEADER, "header mismatch"
print("  [PASS] header exact")
rows_out = list(csv.DictReader(txt))
print(f"  [{'PASS' if len(rows_out) == 32 else 'FAIL'}] 32 rows "
      f"(DRC {sum(r['country']=='DRC' for r in rows_out)}, "
      f"Uganda {sum(r['country']=='Uganda' for r in rows_out)})")
for r in rows_out:
    v = [int(r[k]) for k in ("lo90", "lo50", "median", "hi50", "hi90")]
    if not (v[0] <= v[1] <= v[2] <= v[3] <= v[4]) or min(v) < 0:
        ok = False
        print("  [FAIL] ordering/non-negativity:", r)
print(f"  [{'PASS' if ok else 'FAIL'}] lo90<=lo50<=median<=hi50<=hi90 and all >= 0")
wid = True
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            sub = [r for r in rows_out if r["country"] == country and r["metric"] == metric
                   and r["type"] == typ]
            sub.sort(key=lambda r: r["horizon"])
            w50 = [int(r["hi50"]) - int(r["lo50"]) for r in sub]
            w90 = [int(r["hi90"]) - int(r["lo90"]) for r in sub]
            if any(b < a for a, b in zip(w50, w50[1:])) or any(b < a for a, b in zip(w90, w90[1:])):
                wid = False
                print(f"  [FAIL] widths not monotone: {country} {metric} {typ} {w50} {w90}")
print(f"  [{'PASS' if wid else 'FAIL'}] 50% and 90% widths non-decreasing with horizon")
idok = True
for country, bc, bd in [("DRC", CASES0, DEATHS0), ("Uganda", UCASES0, UDEATHS0)]:
    for metric, base in [("cases", bc), ("deaths", bd)]:
        run = base
        for h in range(4):
            run += records[(country, metric, "new", h)][2]
            if records[(country, metric, "cumulative", h)][2] != run:
                idok = False
        if records[(country, metric, "cumulative", 3)][0] < base:
            idok = False
print(f"  [{'PASS' if idok else 'FAIL'}] cumulative median == anchor + sum(new medians); "
      f"all cumulative bounds >= anchor")
cfrs = [records[("DRC", "deaths", "cumulative", h)][2] / records[("DRC", "cases", "cumulative", h)][2]
        for h in range(4)]
inband = all(0.40 <= c <= 0.55 for c in cfrs)
print(f"  [{'PASS' if inband else 'FAIL'}] DRC implied cumulative CFR in [0.40,0.55]: "
      + ", ".join(f"{c:.3f}" for c in cfrs))
print(f"\nwritten: {OUT_CSV}")
