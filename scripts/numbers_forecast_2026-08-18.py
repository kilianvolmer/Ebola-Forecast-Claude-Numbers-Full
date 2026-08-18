#!/usr/bin/env python3
"""
Four-week-ahead probabilistic count forecast, 2026 Bundibugyo EVD outbreak.

forecast_date 2026-08-18.  Target: REPORTED CONFIRMED cumulative cases/deaths and
weekly increments, per country, at the next four Sunday week-endings.

Structure (see reasoning/2026-08-18_numbers-forecast-full.md):
  DRC    - damped-growth daily incidence + Monte-Carlo ensemble, calibrated on
           11-day non-overlapping blocks that span the 2026-08-05..08-07 reporting
           hole; deaths via a data-estimated incremental CFR with a small one-week
           lag component.
  Uganda - frozen ledger with a Jeffreys importation-hazard upper tail.

All outbreak figures come from data/processed/.  All imported parameters are
cited in the reasoning file.  Writes forecasts/numbers/2026-08-18_full.csv.

Run:  python3 scripts/numbers_forecast_2026-08-18.py
"""

import csv
import math
import os
from datetime import date, timedelta

import numpy as np

RNG = np.random.default_rng(20260818)
NDRAW = 200_000
CHUNK = 25_000

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRC_CSV = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
UG_CASES = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_cases.csv")
UG_VALS = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_numerical_values.csv")
OUT_CSV = os.path.join(ROOT, "forecasts", "numbers", "2026-08-18_full.csv")

FORECAST_DATE = date(2026, 8, 18)
HORIZ = [date(2026, 8, 23), date(2026, 8, 30), date(2026, 9, 6), date(2026, 9, 13)]
for h in HORIZ:
    assert h.strftime("%A") == "Sunday" and h >= FORECAST_DATE, h

# --------------------------------------------------------------- in-repo anchors
# Two documented scraper defects in DRC_numerical_data_daily.csv, both diagnosed in
# scripts/numbers_forecast_diagnostics_2026-08-18.py:
#   * 2026-08-06 is a grid mis-parse (5 cases / 53 deaths) -> row dropped entirely.
#   * 2026-08-12/13/14 have the confirmed-deaths and recovered columns transposed
#     (deaths stored as 634/749/777, recovered stored as 2184/2214/2272).  Deaths are
#     2128 on 08-11 and 2325 on 08-15, so 2184/2214/2272 is the monotone deaths
#     series; only that half of the swap is adopted (recovered stays unused).
DEATH_FIX = {date(2026, 8, 12): 2184, date(2026, 8, 13): 2214, date(2026, 8, 14): 2272}
DROP_ROWS = {date(2026, 8, 6)}


def load_drc():
    rows = []
    with open(DRC_CSV) as f:
        for r in csv.DictReader(f):
            y, m, dd = r["date"].split("-")
            dt = date(int(y), int(m), int(dd))
            if dt in DROP_ROWS:
                continue
            c = r["national_cumulative_confirmed_cases"].strip()
            d_ = r["national_cumulative_confirmed_deaths"].strip()
            if not c or not d_:
                continue
            rows.append((dt, int(c), DEATH_FIX.get(dt, int(d_))))
    rows.sort()
    for i in range(1, len(rows)):                     # monotone after cleaning
        assert rows[i][1] >= rows[i - 1][1] and rows[i][2] >= rows[i - 1][2], rows[i]
    return rows


DRC = load_drc()
ANCHOR_DATE, ANCHOR_C, ANCHOR_D = DRC[-1]
assert (ANCHOR_DATE, ANCHOR_C, ANCHOR_D) == (date(2026, 8, 15), 4945, 2325)

UG_ANCHOR_DATE = date(2026, 7, 28)
_ug = list(csv.DictReader(open(UG_CASES)))
assert _ug[-1]["date"] == "2026-07-28"
UG_C = int(_ug[-1]["cumulative_confirmed_cases"])
_snap = list(csv.DictReader(open(UG_VALS)))
assert _snap[-1]["date"] == "2026-07-28"
UG_D = int(_snap[-1]["cumulative_deaths"])
assert (UG_C, UG_D) == (20, 2)

TD = [(h - ANCHOR_DATE).days for h in HORIZ]          # 8, 15, 22, 29
TU = [(h - UG_ANCHOR_DATE).days for h in HORIZ]       # 26, 33, 40, 47
assert TD == [8, 15, 22, 29] and TU == [26, 33, 40, 47]

# ------------------------------------------------------------- DRC parameters
# I0: daily reported confirmed-case rate at the anchor.  Bracketed by
#   85.50 trailing-14 | 88.36 last 11-day block | 88.47 OLS-28 fitted level
#   89.57 damped fit with r_inf forced to 0 | 90.91 OLS-21 fitted level
#   90.97 free damped fit to the four 11-day blocks | 94.00 last 6-day block
#   94.75 last 4 days | 105.14 trailing-7 (inflated by the 08-09 catch-up day)
I0_MED, I0_SIG = 92.0, 0.11
R0_MU, R0_SD = 0.004, 0.014         # /day   between the two block fits (+0.0025, +0.0050)
RINF_MU, RINF_SD = -0.008, 0.022    # /day   mild decline; 36% of draws still have r_inf > 0
TAU_MED, TAU_SIG = 14.0, 0.45       # days   fitted 9.3-12.4; M1 serial interval 15.3
RATE_PREV = 88.36                   # de-spiked daily case rate over the last 11-day block

K_CASES_DAY = 9.00                  # empirical NB dispersion on de-spiked daily increments
K_DEATHS_DAY = 11.00                # (28-d reads 9.71 / 12.41; 21-d reads 9.06 / 11.07)
REGIME_SIG = 0.075                  # shared reporting-regime noise

P_DUMP_WEEK = 0.12
DUMP_LOGMED, DUMP_LOGSIG = math.log(290.0), 0.60
CFR_BATCH_MU, CFR_BATCH_SD = 0.67, 0.08

CFR_MU, CFR_SD = 0.535, 0.045
CFR_DRIFT_MU, CFR_DRIFT_SD = 0.000, 0.010
CFR_LO, CFR_HI = 0.32, 0.72
LAG_W_A, LAG_W_B = 2.0, 8.0         # Beta: weight on the previous window's case rate

# Reporting staleness at a horizon date, measured on the feed itself: for every
# calendar day in the last 42, how old is the newest usable record?
#   0d 0.857, 1d 0.071, 2d 0.048, 3d 0.024 (mean 0.238 d).  All 6 recent Sundays
# carry a same-day record, so this is conservative for Sunday horizons.
REPORT_LAG_VALS = np.array([0, 1, 2, 3])
REPORT_LAG_P = np.array([0.857, 0.071, 0.048, 0.024])

# ---------------------------------------------------------- Uganda parameters
UG_PHASE2_SOURCE = 3897             # DRC confirmed 2026-06-21 -> 2026-08-15, 0 Uganda events
UG_FIXED_EXPOSURE_W1 = 1503         # DRC confirmed 2026-07-28 -> 2026-08-15
UG_EROSION_CUM_P = np.array([0.030, 0.055, 0.085, 0.115])
UG_EROSION_MEAN = 1.4e-3            # ~1/14 of the phase-1 rate 0.01923
UG_CLUSTER_MEAN, UG_CLUSTER_K = 0.35, 0.40
UG_VISIBILITY = 0.70                # dashboard frozen 21 days at forecast_date
UG_CFR_A, UG_CFR_B = 2.0, 6.0


def nb_draw(rng, mean, k):
    """Negative binomial (gamma-Poisson) with given mean and dispersion k."""
    mean = np.maximum(mean, 1e-9)
    k = np.maximum(k, 1e-9)
    lam = rng.gamma(shape=k, scale=mean / k)
    return rng.poisson(lam)


def simulate(n, rng):
    # ---- damped growth path -------------------------------------------------
    I0 = rng.lognormal(math.log(I0_MED), I0_SIG, n)
    r0 = rng.normal(R0_MU, R0_SD, n)
    rinf = rng.normal(RINF_MU, RINF_SD, n)
    tau = rng.lognormal(math.log(TAU_MED), TAU_SIG, n)
    lag = rng.choice(REPORT_LAG_VALS, size=n, p=REPORT_LAG_P).astype(float)

    grid = np.arange(0.0, 32.0 + 1e-9, 0.25)                     # days from anchor
    G = np.exp(rinf[:, None] * grid[None, :]
               + (r0 - rinf)[:, None] * tau[:, None]
               * (1.0 - np.exp(-grid[None, :] / tau[:, None])))
    I = I0[:, None] * G                                          # daily rate, (n, G)
    A = np.concatenate([np.zeros((n, 1)),
                        np.cumsum(0.5 * (I[:, 1:] + I[:, :-1]) * 0.25, axis=1)], axis=1)

    def Aat(t):
        t = np.clip(t, 0.0, grid[-1])
        idx = t / 0.25
        lo = np.floor(idx).astype(int)
        hi = np.minimum(lo + 1, len(grid) - 1)
        frac = idx - lo
        r = np.arange(n)
        return A[r, lo] * (1 - frac) + A[r, hi] * frac

    # reported cumulative-to-date is stale by `lag` days (persistent per draw)
    bounds = [np.maximum(np.array(TD[k], float) - lag, 0.0) for k in range(4)]
    prev = np.zeros(n)
    exp_cases, mean_rate, wlen = [], [], []
    for k in range(4):
        cur = Aat(bounds[k])
        exp_cases.append(np.maximum(cur - prev, 0.0))
        lo = np.zeros(n) if k == 0 else bounds[k - 1]
        L = np.maximum(bounds[k] - lo, 1e-6)
        wlen.append(L)
        mean_rate.append(exp_cases[-1] / L)
        prev = cur

    # ---- noise, batch dumps, deaths ----------------------------------------
    regime = rng.lognormal(0.0, REGIME_SIG, n)
    cfr = np.clip(rng.normal(CFR_MU, CFR_SD, n), CFR_LO, CFR_HI)
    drift = rng.normal(CFR_DRIFT_MU, CFR_DRIFT_SD, n)
    cfr_b = np.clip(rng.normal(CFR_BATCH_MU, CFR_BATCH_SD, n), 0.2, 0.95)
    wlagm = rng.beta(LAG_W_A, LAG_W_B, n)

    new_c, new_d = [], []
    ratio_prev = np.ones(n)
    rate_prev = np.full(n, RATE_PREV)
    for k in range(4):
        mu = exp_cases[k] * regime
        trans = nb_draw(rng, mu, np.maximum(wlen[k], 1.0) * K_CASES_DAY)
        p_dump = 1.0 - (1.0 - P_DUMP_WEEK) ** (wlen[k] / 7.0)
        dump = (rng.random(n) < p_dump) * np.round(
            rng.lognormal(DUMP_LOGMED, DUMP_LOGSIG, n)).astype(int)
        c_k = trans + dump

        ratio = trans / np.maximum(mu, 1e-9)
        eff_rate = (1.0 - wlagm) * mean_rate[k] * ratio + wlagm * rate_prev * ratio_prev
        cfr_k = np.clip(cfr + drift * (k + 1), CFR_LO, CFR_HI)
        d_mu = np.maximum(cfr_k * eff_rate * wlen[k] * regime, 1e-9)
        d_trans = nb_draw(rng, d_mu, np.maximum(wlen[k], 1.0) * K_DEATHS_DAY)
        d_k = d_trans + np.round(dump * cfr_b).astype(int)

        new_c.append(c_k)
        new_d.append(np.minimum(d_k, c_k + 60))     # a window's deaths cannot far exceed its cases
        ratio_prev = ratio
        rate_prev = mean_rate[k]

    cum_c = ANCHOR_C + np.cumsum(np.vstack(new_c), axis=0)
    cum_d = ANCHOR_D + np.cumsum(np.vstack(new_d), axis=0)
    cum_d = np.minimum(cum_d, cum_c)                # cumulative deaths <= cumulative cases

    # ---- Uganda -------------------------------------------------------------
    lam_base = rng.gamma(shape=0.5, scale=1.0 / UG_PHASE2_SOURCE, size=n)
    lam_ero = rng.gamma(shape=2.0, scale=UG_EROSION_MEAN / 2.0, size=n)
    u = rng.random(n)
    ug_new_c, ug_new_d = [], []
    pending_c = np.zeros(n, dtype=int)
    pending_d = np.zeros(n, dtype=int)
    ug_cfr = rng.beta(UG_CFR_A, UG_CFR_B, n)
    for k in range(4):
        eroded = u < UG_EROSION_CUM_P[k]            # absorbing: cumulative probability
        lam = np.where(eroded, lam_ero, lam_base)
        expo = np.array(new_c[k], float) + (UG_FIXED_EXPOSURE_W1 if k == 0 else 0.0)
        events = rng.poisson(lam * expo)
        maxe = int(events.max()) if events.size else 0
        cases = events.copy()                        # index case per event
        if maxe > 0:                                 # NegBin secondaries per event
            sec = np.zeros(n, dtype=int)
            for j in range(maxe):
                act = events > j
                if not act.any():
                    break
                lam_s = rng.gamma(shape=UG_CLUSTER_K,
                                  scale=UG_CLUSTER_MEAN / UG_CLUSTER_K, size=n)
                sec += np.where(act, rng.poisson(lam_s), 0)
            cases = cases + sec
        occurred = cases + pending_c
        visible = rng.binomial(occurred, UG_VISIBILITY)
        pending_c = occurred - visible
        deaths_occ = rng.binomial(cases, ug_cfr) + pending_d
        d_vis = np.minimum(rng.binomial(deaths_occ, UG_VISIBILITY), visible)
        pending_d = deaths_occ - d_vis
        ug_new_c.append(visible)
        ug_new_d.append(d_vis)
    ug_cum_c = UG_C + np.cumsum(np.vstack(ug_new_c), axis=0)
    ug_cum_d = UG_D + np.cumsum(np.vstack(ug_new_d), axis=0)

    return (np.vstack(new_c), np.vstack(new_d), cum_c, cum_d,
            np.vstack(ug_new_c), np.vstack(ug_new_d), ug_cum_c, ug_cum_d)


# ------------------------------------------------------------------- run it
acc = None
done = 0
while done < NDRAW:
    n = min(CHUNK, NDRAW - done)
    out = simulate(n, RNG)
    acc = out if acc is None else tuple(np.concatenate([a, b], axis=1) for a, b in zip(acc, out))
    done += n
(dnc, dnd, dcc, dcd, unc, und, ucc, ucd) = acc
print(f"draws = {dnc.shape[1]}")

Q = [0.05, 0.25, 0.50, 0.75, 0.95]


def quints(a):
    q = np.quantile(a, Q)
    return [int(round(x)) for x in (q[2], q[1], q[3], q[0], q[4])]  # med, lo50, hi50, lo90, hi90


def enforce(rows_by_h):
    """rows_by_h: list of 4 [med,lo50,hi50,lo90,hi90]; make widths non-decreasing in horizon."""
    out = [list(r) for r in rows_by_h]
    for i in range(1, 4):
        for (a, b) in ((1, 2), (3, 4)):
            w_prev = out[i - 1][b] - out[i - 1][a]
            w = out[i][b] - out[i][a]
            if w < w_prev:
                out[i][b] = out[i][a] + w_prev
    for r in out:
        r[1] = min(r[1], r[0]); r[3] = min(r[3], r[1])
        r[2] = max(r[2], r[0]); r[4] = max(r[4], r[2])
        for j in range(5):
            r[j] = max(int(r[j]), 0)
    return out


series = {}
for name, arr in (("DRC:cases:new", dnc), ("DRC:deaths:new", dnd),
                  ("Uganda:cases:new", unc), ("Uganda:deaths:new", und)):
    series[name] = enforce([quints(arr[k]) for k in range(4)])

# cumulative medians must equal anchor + running sum of the weekly-new medians;
# shift the other quantiles by the same offset so the shape of the predictive is kept.
for ctry, metric, cumarr, anchor in (("DRC", "cases", dcc, ANCHOR_C),
                                     ("DRC", "deaths", dcd, ANCHOR_D),
                                     ("Uganda", "cases", ucc, UG_C),
                                     ("Uganda", "deaths", ucd, UG_D)):
    raw = enforce([quints(cumarr[k]) for k in range(4)])
    newmed = [r[0] for r in series[f"{ctry}:{metric}:new"]]
    rows, run = [], anchor
    for k in range(4):
        run += newmed[k]
        off = run - raw[k][0]
        rows.append([raw[k][j] + off for j in range(5)])
    rows = enforce(rows)
    for k in range(4):
        rows[k] = [max(v, anchor) for v in rows[k]]
        rows[k][0] = anchor + sum(newmed[: k + 1])
        rows[k][1] = min(rows[k][1], rows[k][0]); rows[k][3] = min(rows[k][3], rows[k][1])
        rows[k][2] = max(rows[k][2], rows[k][0]); rows[k][4] = max(rows[k][4], rows[k][2])
    series[f"{ctry}:{metric}:cumulative"] = rows

# a near-zero median must not collapse the upside: floor hi90 at 1 on `new` rows,
# and keep the cumulative rows coherent with that (hi90 >= anchor + 1).
for key in ("Uganda:cases:new", "Uganda:deaths:new"):
    for r in series[key]:
        r[4] = max(r[4], 1)
for key, anchor in (("Uganda:cases:cumulative", UG_C), ("Uganda:deaths:cumulative", UG_D)):
    for r in series[key]:
        r[4] = max(r[4], anchor + 1)

# ------------------------------------------------------------------- write
os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]
lines = []
for ctry, anc, td in (("DRC", ANCHOR_DATE, TD), ("Uganda", UG_ANCHOR_DATE, TU)):
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            for k in range(4):
                m, l50, h50, l90, h90 = series[f"{ctry}:{metric}:{typ}"][k]
                lines.append([str(FORECAST_DATE), str(anc), td[k], ctry, metric, typ,
                              f"+{k+1}", str(HORIZ[k]), m, l50, h50, l90, h90])
with open(OUT_CSV, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(HEADER)
    w.writerows(lines)
print(f"wrote {OUT_CSV}  ({len(lines)} rows)")

# ------------------------------------------------------------------ self-check
rows = list(csv.reader(open(OUT_CSV)))
assert rows[0] == HEADER, rows[0]
body = rows[1:]
assert len(body) == 32, len(body)
for c in ("DRC", "Uganda"):
    assert sum(1 for r in body if r[3] == c) == 16
ok = True
for r in body:
    v = [int(x) for x in r[8:13]]
    m, l50, h50, l90, h90 = v
    if not (l90 <= l50 <= m <= h50 <= h90) or min(v) < 0:
        ok = False
        print("ORDER FAIL", r)
print("ordering + non-negativity:", "PASS" if ok else "FAIL")

for ctry, anchor in (("DRC", (ANCHOR_C, ANCHOR_D)), ("Uganda", (UG_C, UG_D))):
    for i, metric in enumerate(("cases", "deaths")):
        new = [series[f"{ctry}:{metric}:new"][k] for k in range(4)]
        cum = [series[f"{ctry}:{metric}:cumulative"][k] for k in range(4)]
        run = anchor[i]
        for k in range(4):
            run += new[k][0]
            assert cum[k][0] == run, (ctry, metric, k, cum[k][0], run)
            assert min(cum[k]) >= anchor[i], (ctry, metric, k)
        for k in range(1, 4):
            for a, b in ((1, 2), (3, 4)):
                assert (new[k][b] - new[k][a]) >= (new[k - 1][b] - new[k - 1][a]), ("new", ctry, metric, k)
                assert (cum[k][b] - cum[k][a]) >= (cum[k - 1][b] - cum[k - 1][a]), ("cum", ctry, metric, k)
print("identity (cum = anchor + sum of new medians), cum >= anchor, widening: PASS")

print("\nimplied DRC CFR on the median path")
for k in range(4):
    cc = series["DRC:cases:cumulative"][k][0]
    cd = series["DRC:deaths:cumulative"][k][0]
    nc = series["DRC:cases:new"][k][0]
    nd = series["DRC:deaths:new"][k][0]
    print(f"   +{k+1} {HORIZ[k]}  cumulative CFR {cd/cc:.4f}   incremental CFR {nd/nc:.4f}")
    assert 0.44 <= cd / cc <= 0.55
    assert 0.40 <= nd / nc <= 0.65
print("   per-draw cumulative CFR 90% interval at +4: "
      f"{np.quantile(dcd[3]/dcc[3],0.05):.3f}-{np.quantile(dcd[3]/dcc[3],0.95):.3f}")
print("   per-draw incremental CFR 90% interval at +4: "
      f"{np.quantile(dnd[3]/np.maximum(dnc[3],1),0.05):.3f}-{np.quantile(dnd[3]/np.maximum(dnc[3],1),0.95):.3f}")

print("\nlog-scale spread of the DRC weekly-new case predictive (7-day-equivalent)")
for k in range(4):
    v = dnc[k] * (7.0 / (8 if k == 0 else 7))
    q = np.quantile(v, [0.05, 0.5, 0.95])
    print(f"   +{k+1}: median {q[1]:7.1f}   90% [{q[0]:7.1f}, {q[2]:7.1f}]   "
          f"ratio to median [{q[0]/q[1]:.3f}, {q[2]/q[1]:.3f}]   implied log-sd {(math.log(q[2]/q[0]))/3.29:.3f}")

print("\nUganda tail probabilities (reported)")
for k in range(4):
    print(f"   +{k+1}: P(any new case) {np.mean(unc[:k+1].sum(axis=0) > 0):.3f}   "
          f"P(any new death) {np.mean(und[:k+1].sum(axis=0) > 0):.3f}   "
          f"P(cum cases >= 25) {np.mean(ucc[k] >= 25):.3f}   "
          f"P(cum cases >= 22) {np.mean(ucc[k] >= 22):.3f}   "
          f"P(cum deaths >= 3) {np.mean(ucd[k] >= 3):.3f}")

print("\nDRC scale check: P(cumulative cases at +4 >= X)")
for lab, X in (("flat at trailing-21 83.10/day", ANCHOR_C + 29 * 83.10),
               ("flat at trailing-14 85.50/day", ANCHOR_C + 29 * 85.50),
               ("damped fit, r_inf forced to 0", 7592),
               ("this forecast median", series["DRC:cases:cumulative"][3][0]),
               ("flat at the last 6-day block 94.0/day", ANCHOR_C + 29 * 94.0),
               ("free damped fit to the 11-day blocks", 7761),
               ("flat at trailing-7 105.14/day", ANCHOR_C + 29 * 105.14),
               ("last weekly ratio x1.10 sustained", 8700)):
    print(f"   {lab:<40s} {X:>7.0f}   P = {np.mean(dcc[3] >= X):.3f}")

print("\nraw (unconstrained) Monte-Carlo cumulative medians vs the forced ones")
for metric, arr in (("cases", dcc), ("deaths", dcd)):
    raws = [int(round(np.quantile(arr[k], 0.5))) for k in range(4)]
    forced = [series[f"DRC:{metric}:cumulative"][k][0] for k in range(4)]
    print(f"   {metric:<7s} raw {raws}   forced {forced}   "
          f"delta% {[round((f-r)/r*100,2) for r, f in zip(raws, forced)]}")

print("\nDRC summary")
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        s = series[f"DRC:{metric}:{typ}"]
        print(f"   {metric:<7s}{typ:<11s}" + "  ".join(
            f"+{k+1}: {s[k][0]} [{s[k][1]}-{s[k][2]}] ({s[k][3]}-{s[k][4]})" for k in range(4)))
print("Uganda summary")
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        s = series[f"Uganda:{metric}:{typ}"]
        print(f"   {metric:<7s}{typ:<11s}" + "  ".join(
            f"+{k+1}: {s[k][0]} [{s[k][1]}-{s[k][2]}] ({s[k][3]}-{s[k][4]})" for k in range(4)))

print("\nUganda: where each upper bound comes from (raw quantiles, before any floor)")
for k in range(4):
    print(f"   +{k+1}: new cases  P(>=1)={np.mean(unc[k]>=1):.3f} P(>=2)={np.mean(unc[k]>=2):.3f} "
          f"q95={np.quantile(unc[k],0.95):.0f}   |   new deaths P(>=1)={np.mean(und[k]>=1):.3f} "
          f"q95={np.quantile(und[k],0.95):.0f}   |   cum cases q95={np.quantile(ucc[k],0.95):.0f} "
          f"q75={np.quantile(ucc[k],0.75):.0f}   |   cum deaths q95={np.quantile(ucd[k],0.95):.0f}")

print("\nDRC median daily rate per window, vs the observed reads")
print(f"   observed: trailing-7 105.14 (contains the 08-09 catch-up day), "
      f"post-gap 6-day block 94.00, last 4 days 94.75, 11-day block 88.36, trailing-14 85.50")
prev_eq, prev_clean = 736.0, 658.0
for k in range(4):
    nk = series["DRC:cases:new"][k][0]
    L = 8 if k == 0 else 7
    eq = nk * 7.0 / L
    print(f"   +{k+1}: {nk} over {L} d = {nk/L:5.2f}/day  (7-day-equivalent {eq:6.1f}; "
          f"ratio on the previous window {eq/prev_eq:.3f}; "
          f"ratio on the 08-09..08-15 clean rate {eq/prev_clean:.3f})")
    prev_eq, prev_clean = eq, eq
