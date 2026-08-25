#!/usr/bin/env python3
"""
Four-week-ahead probabilistic count forecast, 2026 Bundibugyo EVD outbreak.

forecast_date 2026-08-25.  Target: REPORTED CONFIRMED cumulative cases/deaths and
the weekly increments, per country, at the next four Sunday week-endings
(2026-08-30, 09-06, 09-13, 09-20).

Structure (see reasoning/2026-08-25_numbers-forecast-full.md):
  DRC    - damped-growth daily incidence + Monte-Carlo ensemble, calibrated on the
           post-hole daily ledger (2026-08-08 .. 08-21, no gaps, no dumps) and on
           interval-censored log-linear fits that absorb the 2026-08-05..08-07
           reporting hole without interpolation; deaths via a data-estimated
           incremental CFR with a small one-week lag component.
  Uganda - frozen ledger with a Jeffreys importation-hazard upper tail.

All outbreak figures come from data/processed/.  All imported parameters are
cited in the reasoning file.  Writes forecasts/numbers/2026-08-25_full.csv.

Run:  python3 scripts/numbers_forecast_2026-08-25.py
"""

import csv
import math
import os
from datetime import date, timedelta

import numpy as np

import importlib.util
_spec = importlib.util.spec_from_file_location(
    "diag", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "numbers_forecast_diagnostics_2026-08-25.py"))
_diag = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_diag)

RNG = np.random.default_rng(20260825)
NDRAW = 200_000
CHUNK = 25_000

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UG_CASES = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_cases.csv")
OUT_CSV = os.path.join(ROOT, "forecasts", "numbers", "2026-08-25_full.csv")

FORECAST_DATE = date(2026, 8, 25)
HORIZ = [date(2026, 8, 30), date(2026, 9, 6), date(2026, 9, 13), date(2026, 9, 20)]
for h in HORIZ:
    assert h.strftime("%A") == "Sunday" and h >= FORECAST_DATE, h

# ---------------------------------------------------------------- DRC anchor
# The repaired ledger (see the diagnostics module) has cases through 2026-08-21 and
# deaths through 2026-08-22, but 08-21/08-22 are INSP-scraper rows whose labels had
# to be repaired and which the GitHub mirror has not yet confirmed.  The anchor is
# therefore the newest date on which BOTH metrics come from the authoritative
# mirror at their stored labels: 2026-08-20, 5375 cases / 2557 deaths.
# The repaired post-anchor values are used as hard lower FLOORS on every cumulative
# bound (a forecast may not fall below an already-reported figure) and as evidence
# for the incidence level, not as the anchor itself.
_rows, _ = _diag.repair_drc(verbose=False)
_C = _diag.series(_rows, "C")
_D = _diag.series(_rows, "D")
_R = _diag.series(_rows, "R")
_Cd, _Dd, _Rd = dict(_C), dict(_D), dict(_R)

ANCHOR_DATE = date(2026, 8, 20)
ANCHOR_C, ANCHOR_D = _Cd[ANCHOR_DATE], _Dd[ANCHOR_DATE]
assert (ANCHOR_C, ANCHOR_D) == (5375, 2557), (ANCHOR_C, ANCHOR_D)
# mirror provenance check: 2026-08-20 is not an INSP-scraper fallback date
assert ANCHOR_DATE not in _diag.fallback_dates()

FLOOR_C = _Cd[date(2026, 8, 21)]          # 5458, reported
FLOOR_D = _Dd[date(2026, 8, 22)]          # 2642, reported
assert (FLOOR_C, FLOOR_D) == (5458, 2642), (FLOOR_C, FLOOR_D)

UG_ANCHOR_DATE = date(2026, 7, 28)
_ug = list(csv.DictReader(open(UG_CASES)))
assert _ug[-1]["date"] == "2026-07-28"
UG_C = int(_ug[-1]["cumulative_confirmed_cases"])          # 20
UG_D = 2                                                    # snapshot csv, 2026-07-28
assert UG_C == 20

# ------------------------------------------------------------ DRC parameters
# Every number below is justified in reasoning/2026-08-25_numbers-forecast-full.md
I0_MED, I0_SD = 87.0, 0.11        # daily reported confirmed cases at the anchor
R0_MU, R0_SD = -0.005, 0.013      # per day
RINF_MU, RINF_SD = -0.011, 0.021  # per day
TAU_MED, TAU_SD = 14.0, 0.45      # days

PREV_RATE = (ANCHOR_C - _Cd[date(2026, 8, 10)]) / 10.0    # 92.60/day, the 10 days
                                                          # before the anchor -> the
                                                          # lag-1 driver for window +1
CFR_MU, CFR_SD = 0.532, 0.045
CFR_DRIFT_SD = 0.010
CFR_LO, CFR_HI = 0.32, 0.72
CFR_BATCH_MU, CFR_BATCH_SD = 0.67, 0.08
LAG_A, LAG_B = 2.0, 8.0           # Beta -> mean weight 0.20 on the previous window

K_CASES_DAILY, K_DEATHS_DAILY = 10.0, 12.0
REGIME_SD = 0.070
DUMP_P_PER_WEEK, DUMP_MED, DUMP_LOGSD = 0.11, 290.0, 0.60

STALE_P = np.array([0.833, 0.095, 0.048, 0.024])   # 0/1/2/3 days, measured over the
                                                   # last 42 covered days (mean 0.262 d)
STALE_V = np.array([0.0, 1.0, 2.0, 3.0])

# --------------------------------------------------------- Uganda parameters
UG_PHASE1_RATE = 20 / 1040.0                       # 2026-05-14 .. 06-21
UG_PHASE2_N = 4327.0                               # 06-21 .. 08-20 DRC confirmed, 0 events
UG_EROSION = [0.025, 0.045, 0.070, 0.095]          # cumulative P(control erosion)
UG_EROSION_RATE = UG_PHASE1_RATE / 14.0            # ~1/14 of the pre-hardening rate
UG_VISIBILITY = 0.74                               # P(a real event is visible in this feed)
UG_KNOWN_EXPOSURE = 5375 - (3360 + (3605 - 3360) / 3)   # DRC cases 2026-07-28 -> 08-20
UG_CLUSTER_MEAN, UG_CLUSTER_K = 0.35, 0.40         # secondary cases per importation
UG_CFR_A, UG_CFR_B = 2.0, 6.0

# ---------------------------------------------------------------------------
GRID = 0.25


def window_integral(I0, r0, rinf, tau, t0, t1):
    """exact-ish integral of the damped-growth incidence over [t0, t1] (per draw)"""
    ts = np.arange(t0, t1 + 1e-9, GRID)
    mid = (ts[:-1] + ts[1:]) / 2.0
    n = I0.shape[0]
    acc = np.zeros(n)
    for m in mid:
        expo = rinf * m + (r0 - rinf) * tau * (1.0 - np.exp(-m / tau))
        acc += np.exp(expo)
    return I0 * acc * GRID


def nb_draw(rng, mean, k):
    """negative binomial with mean `mean` and dispersion k (var = mean + mean^2/k)"""
    mean = np.maximum(mean, 1e-9)
    lam = rng.gamma(shape=k, scale=mean / k)
    return rng.poisson(lam)


def simulate_drc(rng, n):
    I0 = np.exp(np.log(I0_MED) + I0_SD * rng.standard_normal(n))
    r0 = R0_MU + R0_SD * rng.standard_normal(n)
    rinf = RINF_MU + RINF_SD * rng.standard_normal(n)
    tau = np.exp(np.log(TAU_MED) + TAU_SD * rng.standard_normal(n))
    stale = rng.choice(STALE_V, size=n, p=STALE_P)          # persistent per draw
    regime = np.exp(REGIME_SD * rng.standard_normal(n))
    cfr0 = np.clip(CFR_MU + CFR_SD * rng.standard_normal(n), CFR_LO, CFR_HI)
    wlag = rng.beta(LAG_A, LAG_B, size=n)

    edges = [0.0] + [float((h - ANCHOR_DATE).days) for h in HORIZ]
    new_c = np.zeros((4, n), dtype=np.int64)
    new_d = np.zeros((4, n), dtype=np.int64)
    prev_rate = np.full(n, PREV_RATE)
    cfr = cfr0.copy()

    for w in range(4):
        t0 = edges[w] - stale
        t1 = edges[w + 1] - stale
        t0 = np.maximum(t0, 0.0)
        ndays = edges[w + 1] - edges[w]
        # integral with a per-draw staleness shift: evaluate on a common grid but
        # offset the exponent by `stale`
        ts = np.arange(edges[w], edges[w + 1] + 1e-9, GRID)
        mid = (ts[:-1] + ts[1:]) / 2.0
        acc = np.zeros(n)
        for m in mid:
            mm = np.maximum(m - stale, 0.0)
            expo = rinf * mm + (r0 - rinf) * tau * (1.0 - np.exp(-mm / tau))
            acc += np.exp(expo)
        base = I0 * acc * GRID                         # expected reported cases

        dump_p = 1.0 - (1.0 - DUMP_P_PER_WEEK) ** (ndays / 7.0)
        hit = rng.random(n) < dump_p
        dump = np.where(hit, np.exp(np.log(DUMP_MED) + DUMP_LOGSD * rng.standard_normal(n)), 0.0)

        mu_c = (base + dump) * regime
        c = nb_draw(rng, mu_c, K_CASES_DAILY * ndays)
        new_c[w] = c

        rate = base / ndays
        drive = ((1.0 - wlag) * rate + wlag * prev_rate) * ndays
        cfr = np.clip(cfr + CFR_DRIFT_SD * rng.standard_normal(n) * (ndays / 7.0) ** 0.5,
                      CFR_LO, CFR_HI)
        cfr_b = np.clip(CFR_BATCH_MU + CFR_BATCH_SD * rng.standard_normal(n), 0.2, 0.95)
        mu_d = (cfr * drive + cfr_b * dump) * regime
        d = nb_draw(rng, mu_d, K_DEATHS_DAILY * ndays)
        new_d[w] = np.minimum(d, c)                    # deaths <= cases within a window
        prev_rate = rate

    cum_c = ANCHOR_C + np.cumsum(new_c, axis=0)
    cum_d = ANCHOR_D + np.cumsum(new_d, axis=0)
    cum_d = np.minimum(cum_d, cum_c)
    return new_c, new_d, cum_c, cum_d


def simulate_uganda(rng, n, drc_new_c):
    """importation hazard driven by simulated DRC reported new cases"""
    erosion_u = rng.random(n)
    lam_base = rng.gamma(0.5, 1.0 / UG_PHASE2_N, size=n)       # Jeffreys posterior
    lam_ero = rng.gamma(2.0, UG_EROSION_RATE / 2.0, size=n)
    new_c = np.zeros((4, n), dtype=np.int64)
    new_d = np.zeros((4, n), dtype=np.int64)
    for w in range(4):
        eroded = erosion_u < UG_EROSION[w]
        lam = np.where(eroded, lam_ero, lam_base)
        exposure = drc_new_c[w].astype(float)
        if w == 0:
            exposure = exposure + UG_KNOWN_EXPOSURE
        n_imp = rng.poisson(lam * exposure)
        # secondary cases: NB with mean UG_CLUSTER_MEAN per importation, k=UG_CLUSTER_K
        tot = n_imp.astype(np.int64)
        m = n_imp > 0
        if m.any():
            mean_sec = UG_CLUSTER_MEAN * n_imp[m]
            k_sec = UG_CLUSTER_K * n_imp[m]
            lam_sec = rng.gamma(shape=k_sec, scale=mean_sec / k_sec)
            tot[m] = tot[m] + rng.poisson(lam_sec)
        vis = rng.random(n) < UG_VISIBILITY
        tot = np.where(vis, tot, 0)
        new_c[w] = tot
        cfr = rng.beta(UG_CFR_A, UG_CFR_B, size=n)
        new_d[w] = rng.binomial(tot, cfr)
    cum_c = UG_C + np.cumsum(new_c, axis=0)
    cum_d = UG_D + np.cumsum(new_d, axis=0)
    return new_c, new_d, cum_c, cum_d


def run():
    parts = {k: [] for k in ("dnc", "dnd", "dcc", "dcd", "unc", "und", "ucc", "ucd")}
    left = NDRAW
    while left > 0:
        n = min(CHUNK, left)
        left -= n
        dnc, dnd, dcc, dcd = simulate_drc(RNG, n)
        unc, und, ucc, ucd = simulate_uganda(RNG, n, dnc)
        for k, v in zip(("dnc", "dnd", "dcc", "dcd", "unc", "und", "ucc", "ucd"),
                        (dnc, dnd, dcc, dcd, unc, und, ucc, ucd)):
            parts[k].append(v)
    return {k: np.concatenate(v, axis=1) for k, v in parts.items()}


QS = [0.05, 0.25, 0.50, 0.75, 0.95]


def quant(a):
    return [int(round(x)) for x in np.quantile(a, QS)]


def enforce(rows):
    """
    rows: list of dicts with median/lo50/hi50/lo90/hi90 in horizon order.
    (a) ascending order within a row, (b) non-decreasing interval widths with horizon,
    (c) integer, non-negative.
    """
    for r in rows:
        v = [r["lo90"], r["lo50"], r["median"], r["hi50"], r["hi90"]]
        for i in range(1, 5):
            v[i] = max(v[i], v[i - 1])
        r["lo90"], r["lo50"], r["median"], r["hi50"], r["hi90"] = [max(0, int(x)) for x in v]
    for i in range(1, len(rows)):
        for lo, hi in (("lo50", "hi50"), ("lo90", "hi90")):
            wprev = rows[i - 1][hi] - rows[i - 1][lo]
            w = rows[i][hi] - rows[i][lo]
            if w < wprev:
                rows[i][hi] = rows[i][lo] + wprev
    return rows


def main():
    S = run()
    out = []

    raw_q = {}

    def block(country, metric, typ, arr, anchor_date, floor=None, hi_floor=None):
        rows = []
        raw_q[(country, metric, typ)] = [quant(arr[i]) for i in range(4)]
        for i, h in enumerate(HORIZ):
            lo90, lo50, med, hi50, hi90 = quant(arr[i])
            rows.append(dict(horizon=f"+{i+1}", horizon_date=h,
                             days=(h - anchor_date).days,
                             median=med, lo50=lo50, hi50=hi50, lo90=lo90, hi90=hi90))
        enforce(rows)
        if floor is not None:
            for r in rows:
                for k in ("lo90", "lo50", "median", "hi50", "hi90"):
                    r[k] = max(r[k], floor)
            enforce(rows)
        if hi_floor is not None:                       # anti-collapse on the upside
            for r in rows:
                r["hi90"] = max(r["hi90"], hi_floor)
            enforce(rows)
        for r in rows:
            out.append(dict(forecast_date=FORECAST_DATE, anchor_date=anchor_date,
                            days_from_anchor=r["days"], country=country, metric=metric,
                            type=typ, horizon=r["horizon"], horizon_date=r["horizon_date"],
                            median=r["median"], lo50=r["lo50"], hi50=r["hi50"],
                            lo90=r["lo90"], hi90=r["hi90"]))
        return rows

    # ---- DRC ------------------------------------------------------------
    dnc = block("DRC", "cases", "new", S["dnc"], ANCHOR_DATE, hi_floor=1)
    dnd = block("DRC", "deaths", "new", S["dnd"], ANCHOR_DATE, hi_floor=1)
    dcc = block("DRC", "cases", "cumulative", S["dcc"], ANCHOR_DATE, floor=FLOOR_C)
    dcd = block("DRC", "deaths", "cumulative", S["dcd"], ANCHOR_DATE, floor=FLOOR_D)
    # ---- Uganda ---------------------------------------------------------
    unc = block("Uganda", "cases", "new", S["unc"], UG_ANCHOR_DATE, hi_floor=1)
    und = block("Uganda", "deaths", "new", S["und"], UG_ANCHOR_DATE, hi_floor=1)
    ucc = block("Uganda", "cases", "cumulative", S["ucc"], UG_ANCHOR_DATE,
                floor=UG_C, hi_floor=UG_C + 1)
    ucd = block("Uganda", "deaths", "cumulative", S["ucd"], UG_ANCHOR_DATE,
                floor=UG_D, hi_floor=UG_D + 1)

    # ---- schema requirement: cumulative = anchor + running sum of new medians ----
    def reconcile(newrows, cumrows, anchor, country, metric):
        run_ = anchor
        for i in range(4):
            run_ += newrows[i]["median"]
            tgt = run_
            off = tgt - cumrows[i]["median"]
            for k in ("lo90", "lo50", "median", "hi50", "hi90"):
                cumrows[i][k] += off
        enforce(cumrows)
        for i in range(4):
            for k in ("lo90", "lo50", "median", "hi50", "hi90"):
                cumrows[i][k] = max(cumrows[i][k], anchor)
        enforce(cumrows)
        for r in out:
            if r["country"] == country and r["metric"] == metric and r["type"] == "cumulative":
                i = int(r["horizon"][1:]) - 1
                for k in ("median", "lo50", "hi50", "lo90", "hi90"):
                    r[k] = cumrows[i][k]

    raw_cum = {("DRC", "cases"): [r["median"] for r in dcc],
               ("DRC", "deaths"): [r["median"] for r in dcd],
               ("Uganda", "cases"): [r["median"] for r in ucc],
               ("Uganda", "deaths"): [r["median"] for r in ucd]}
    reconcile(dnc, dcc, ANCHOR_C, "DRC", "cases")
    reconcile(dnd, dcd, ANCHOR_D, "DRC", "deaths")
    reconcile(unc, ucc, UG_C, "Uganda", "cases")
    reconcile(und, ucd, UG_D, "Uganda", "deaths")
    # re-apply the reported floors after reconciliation
    for r in out:
        if r["country"] == "DRC" and r["type"] == "cumulative":
            f = FLOOR_C if r["metric"] == "cases" else FLOOR_D
            for k in ("median", "lo50", "hi50", "lo90", "hi90"):
                r[k] = max(r[k], f)

    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    hdr = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
           "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]
    order = {("DRC", "cases", "new"): 0, ("DRC", "cases", "cumulative"): 1,
             ("DRC", "deaths", "new"): 2, ("DRC", "deaths", "cumulative"): 3,
             ("Uganda", "cases", "new"): 4, ("Uganda", "cases", "cumulative"): 5,
             ("Uganda", "deaths", "new"): 6, ("Uganda", "deaths", "cumulative"): 7}
    out.sort(key=lambda r: (order[(r["country"], r["metric"], r["type"])],
                            int(r["horizon"][1:])))
    with open(OUT_CSV, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(hdr)
        for r in out:
            w.writerow([r["forecast_date"], r["anchor_date"], r["days_from_anchor"],
                        r["country"], r["metric"], r["type"], r["horizon"],
                        r["horizon_date"], r["median"], r["lo50"], r["hi50"],
                        r["lo90"], r["hi90"]])
    print(f"wrote {OUT_CSV}  ({len(out)} rows)")

    # ------------------------------------------------------------- reporting
    print("\nDRC anchor %s: %d cases / %d deaths   (floors from reported 08-21/08-22: "
          "%d / %d)" % (ANCHOR_DATE, ANCHOR_C, ANCHOR_D, FLOOR_C, FLOOR_D))
    print("Uganda anchor %s: %d cases / %d deaths" % (UG_ANCHOR_DATE, UG_C, UG_D))
    for c, m, t in order:
        rows = [r for r in out if (r["country"], r["metric"], r["type"]) == (c, m, t)]
        print(f"\n{c} {m} {t}")
        for r in rows:
            print(f"  {r['horizon']} {r['horizon_date']} ({r['days_from_anchor']:2d}d)  "
                  f"median {r['median']:6d}  50% [{r['lo50']:6d},{r['hi50']:6d}]  "
                  f"90% [{r['lo90']:6d},{r['hi90']:6d}]")

    print("\nraw (unreconciled) cumulative medians:", raw_cum)
    print("\nraw Monte-Carlo quantiles [q05,q25,q50,q75,q95] before any enforcement:")
    for k, v in raw_q.items():
        print("  ", k, v)
    cc = [r["median"] for r in out if r["country"] == "DRC" and r["metric"] == "cases"
          and r["type"] == "cumulative"]
    cd = [r["median"] for r in out if r["country"] == "DRC" and r["metric"] == "deaths"
          and r["type"] == "cumulative"]
    nc = [r["median"] for r in out if r["country"] == "DRC" and r["metric"] == "cases"
          and r["type"] == "new"]
    nd = [r["median"] for r in out if r["country"] == "DRC" and r["metric"] == "deaths"
          and r["type"] == "new"]
    print("implied DRC cumulative CFR:", [f"{a/b:.4f}" for a, b in zip(cd, cc)])
    print("implied DRC incremental CFR:", [f"{a/b:.4f}" for a, b in zip(nd, nc)])
    lens = [(HORIZ[i] - (ANCHOR_DATE if i == 0 else HORIZ[i - 1])).days for i in range(4)]
    print("median daily case rate by window:", [f"{a/l:.1f}" for a, l in zip(nc, lens)])
    print("median daily death rate by window:", [f"{a/l:.1f}" for a, l in zip(nd, lens)])
    print("per-draw 90%% CFR at +4: %.3f - %.3f"
          % tuple(np.quantile(S["dcd"][3] / S["dcc"][3], [0.05, 0.95])))
    print("P(any new reported Uganda case) by horizon:",
          [f"{(S['ucc'][i] > UG_C).mean():.3f}" for i in range(4)])
    print("P(any new reported Uganda death) by horizon:",
          [f"{(S['ucd'][i] > UG_D).mean():.3f}" for i in range(4)])
    print("P(Uganda cum cases >= 22 / >= 25):",
          [f"{(S['ucc'][i] >= 22).mean():.3f}" for i in range(4)],
          [f"{(S['ucc'][i] >= 25).mean():.3f}" for i in range(4)])

    # scenario table for the +4 cumulative cases
    print("\nscale check on +4 (2026-09-20, 31 days from the anchor), cumulative cases")
    n31 = 31
    for label, rate in (("flat at 08-15->08-21 (85.50/d)", 85.50),
                        ("flat at the adopted I0 (87.00/d)", 87.00),
                        ("flat at 08-09->08-20 (90.36/d)", 90.36),
                        ("flat at 08-13->08-20 (92.57/d)", 92.57),
                        ("flat at trailing-7 to 08-15 (105.14/d)", 105.14)):
        lvl = ANCHOR_C + rate * n31
        print(f"  {label:42s} {lvl:7.0f}   P(forecast >= this) = "
              f"{(S['dcc'][3] >= lvl).mean():.3f}")
    for label, wk in (("x0.90/week sustained", 0.90), ("x0.95/week sustained", 0.95),
                      ("x1.00/week sustained", 1.00), ("x1.05/week sustained", 1.05)):
        r = math.log(wk) / 7.0
        lvl = ANCHOR_C + (I0_MED * n31 if abs(r) < 1e-12
                          else I0_MED * (math.exp(r * n31) - 1) / r)
        print(f"  {label:42s} {lvl:7.0f}   P(forecast >= this) = "
              f"{(S['dcc'][3] >= lvl).mean():.3f}")


if __name__ == "__main__":
    main()
