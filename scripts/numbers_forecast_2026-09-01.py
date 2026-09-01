#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Four-week-ahead probabilistic forecast of REPORTED CONFIRMED cases and deaths
for the 2026 Bundibugyo EVD outbreak, forecast_date 2026-09-01.

Countries: DRC (active transmission) and Uganda (contained-but-not-closed chain).
Output:    forecasts/numbers/2026-09-01_full.csv

All outbreak figures come from data/processed/ via the diagnostics module's
metadata-anchored label repair.  Imported parameters (serial interval, CFR
benchmarks, offspring dispersion, calibration horizon) are cited in
reasoning/2026-09-01_numbers-forecast-full.md.

Run:  python3 scripts/numbers_forecast_2026-09-01.py
"""

from __future__ import annotations

import csv
import datetime as dt
import importlib.util
import math
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DIAG = os.path.join(ROOT, "scripts", "numbers_forecast_diagnostics_2026-09-01.py")
_spec = importlib.util.spec_from_file_location("nf_diag_20260901", _DIAG)
diag = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(diag)

FORECAST_DATE = dt.date(2026, 9, 1)
OUT = os.path.join(ROOT, "forecasts", "numbers", "2026-09-01_full.csv")
SEED = 20260901
NDRAW = 200_000

# ---------------------------------------------------------------------------
# DRC parameters -- every value is justified in the reasoning document
# ---------------------------------------------------------------------------
I0_MED, I0_LSD = 74.0, 0.11        # daily reported confirmed cases at the anchor
R0_MU, R0_SD = -0.014, 0.016       # growth rate now, per day
RINF_MU, RINF_SD = -0.018, 0.027   # asymptotic growth rate, per day
TAU_MED, TAU_LSD = 14.0, 0.45      # damping timescale, days (~ the serial interval)

K_CASES_DAILY = 10.0               # NB dispersion per day (wider than every point estimate)
K_DEATHS_DAILY = 12.0
REGIME_LSD = 0.072                 # shared reporting-regime noise, cases & deaths together

STALE_P = np.array([0.818, 0.114, 0.045, 0.023])   # measured age of newest cases record
DUMP_P_WEEK = 0.11                 # P(a backlog dump lands) per 7 days
DUMP_LMED, DUMP_LSD = math.log(290.0), 0.60
DUMP_CFR_MU, DUMP_CFR_SD = 0.67, 0.08

CFR_MU, CFR_SD = 0.514, 0.043      # incremental CFR level
CFR_DRIFT_SD = 0.010               # per-window drift, zero-centred
CFR_LO, CFR_HI = 0.32, 0.72
LAG_A, LAG_B = 2.0, 8.0            # Beta(2,8): one-week-lag weight, mean 0.20
PREV_CASE_RATE = 72.78             # observed 2026-08-19 -> 08-28, cases/day (lag input for +1)

# ---------------------------------------------------------------------------
# Uganda parameters
# ---------------------------------------------------------------------------
UG_VISIBILITY = 0.70               # P(a real event becomes a reported figure)
UG_ERODE = [0.022, 0.040, 0.062, 0.085]   # cumulative P(control erosion) by horizon
UG_ERODE_LAMBDA_SHAPE, UG_ERODE_LAMBDA_MEAN = 2.0, 1.4e-3
UG_CLUSTER_MEAN, UG_CLUSTER_K = 0.35, 0.40   # secondaries per importation (M8)
UG_CFR_A, UG_CFR_B = 2.0, 6.0                # Beta(2,6), mean 0.25


def nb_draw(rng, mean, k):
    """Negative-binomial with the given mean and dispersion k (var = m + m^2/k)."""
    mean = np.clip(mean, 1e-9, None)
    k = np.clip(k, 1e-6, None)
    p = k / (k + mean)
    return rng.negative_binomial(k, p)


def incidence_integral(I0, r0, rinf, tau, a, b, grid=0.25):
    """Exact-ish integral of I(t) = I0*exp(rinf*t + (r0-rinf)*tau*(1-exp(-t/tau)))
    over t in [a, b], vectorised over draws.  a, b are arrays or scalars."""
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    n = int(math.ceil(float(np.max(b - a)) / grid))
    n = max(n, 1)
    # Simpson on a common normalised grid per draw
    if n % 2 == 1:
        n += 1
    u = np.linspace(0.0, 1.0, n + 1)                       # (n+1,)
    t = a[:, None] + (b - a)[:, None] * u[None, :]         # (D, n+1)
    expo = (rinf[:, None] * t
            + (r0 - rinf)[:, None] * tau[:, None]
            * (1.0 - np.exp(-t / tau[:, None])))
    y = I0[:, None] * np.exp(np.clip(expo, -50, 50))
    w = np.ones(n + 1)
    w[1:-1:2] = 4.0
    w[2:-1:2] = 2.0
    h = (b - a) / n
    return h / 3.0 * (y * w[None, :]).sum(axis=1)


def main():
    rng = np.random.default_rng(SEED)

    # ---------------- evidence ------------------------------------------
    rows = diag.load_drc()
    meta = diag.load_meta()
    scr = diag.scraper_dates(meta)
    series, _ = diag.repair(rows, scr, verbose=False)
    cmap, dmap = dict(series[diag.C]), dict(series[diag.D])

    anchor_date = dt.date(2026, 8, 28)
    anchor_cases, anchor_deaths = int(cmap[anchor_date]), int(dmap[anchor_date])
    assert anchor_date not in scr, "anchor must be a GitHub-mirror row"

    # already-reported post-anchor increments (conditioned on, not forecast)
    last_c_date = max(d for d in cmap if d > anchor_date)
    last_d_date = max(d for d in dmap if d > anchor_date)
    head_c_days = (last_c_date - anchor_date).days
    head_d_days = (last_d_date - anchor_date).days
    head_c = int(cmap[last_c_date]) - anchor_cases
    head_d = int(dmap[last_d_date]) - anchor_deaths
    floor_c, floor_d = int(cmap[last_c_date]), int(dmap[last_d_date])

    # ---------------- horizons -------------------------------------------
    h1 = FORECAST_DATE
    while h1.weekday() != 6:                                  # week ending Sunday
        h1 += dt.timedelta(days=1)
    hdates = [h1 + dt.timedelta(days=7 * k) for k in range(4)]
    tb = [0.0] + [float((h - anchor_date).days) for h in hdates]   # 0, 9, 16, 23, 30

    ug_anchor = dt.date(2026, 7, 28)
    ug_cases, ug_deaths = 20, 2

    print("anchor DRC    %s  %d cases / %d deaths" % (anchor_date, anchor_cases, anchor_deaths))
    print("  conditioned head: +%d cases to %s, +%d deaths to %s"
          % (head_c, last_c_date, head_d, last_d_date))
    print("  hard floors: %d cases / %d deaths" % (floor_c, floor_d))
    print("anchor Uganda %s  %d cases / %d deaths" % (ug_anchor, ug_cases, ug_deaths))
    print("horizons: " + ", ".join("+%d %s (DRC %dd, UG %dd)"
                                   % (k + 1, hdates[k], (hdates[k] - anchor_date).days,
                                      (hdates[k] - ug_anchor).days) for k in range(4)))

    D = NDRAW
    # ---------------- DRC draws ------------------------------------------
    I0 = np.exp(rng.normal(math.log(I0_MED), I0_LSD, D))
    r0 = rng.normal(R0_MU, R0_SD, D)
    rinf = rng.normal(RINF_MU, RINF_SD, D)
    tau = np.exp(rng.normal(math.log(TAU_MED), TAU_LSD, D))
    regime = np.exp(rng.normal(0.0, REGIME_LSD, D))
    stale = rng.choice(np.arange(len(STALE_P)), size=D, p=STALE_P).astype(float)
    cfr_lvl = rng.normal(CFR_MU, CFR_SD, D)
    cfr_drift = rng.normal(0.0, CFR_DRIFT_SD, D)
    lag_w = rng.beta(LAG_A, LAG_B, D)

    new_c = np.zeros((D, 4))
    new_d = np.zeros((D, 4))
    mu_rate_prev = np.full(D, PREV_CASE_RATE)

    for k in range(4):
        a_raw, b_raw = tb[k], tb[k + 1]
        # reported cumulative at a horizon reflects incidence up to (horizon - stale)
        a_eff = np.maximum(a_raw - stale, 0.0)
        b_eff = np.maximum(b_raw - stale, 0.0)

        # the head of window +1 is already reported and is not re-simulated
        head_case_here = head_c if k == 0 else 0
        head_death_here = head_d if k == 0 else 0
        if k == 0:
            a_eff_c = np.full(D, float(head_c_days))
            a_eff_d = np.full(D, float(head_d_days))
            b_eff = np.maximum(b_eff, np.maximum(a_eff_c, a_eff_d))
        else:
            a_eff_c = a_eff
            a_eff_d = a_eff

        mu_c = incidence_integral(I0, r0, rinf, tau, a_eff_c, b_eff) * regime
        mu_c_d = incidence_integral(I0, r0, rinf, tau, a_eff_d, b_eff) * regime
        ndays_c = np.maximum(b_eff - a_eff_c, 1e-6)
        ndays_d = np.maximum(b_eff - a_eff_d, 1e-6)

        # ---- cases -------------------------------------------------------
        k_c = K_CASES_DAILY * np.maximum(ndays_c, 0.5)
        sim_c = nb_draw(rng, mu_c, k_c)

        win_days = b_raw - a_raw
        dump = (rng.random(D) < DUMP_P_WEEK * win_days / 7.0)
        dump_size = np.where(dump, np.exp(rng.normal(DUMP_LMED, DUMP_LSD, D)), 0.0)
        dump_size = np.round(dump_size)
        new_c[:, k] = head_case_here + sim_c + dump_size

        # ---- deaths ------------------------------------------------------
        cfr = np.clip(cfr_lvl + cfr_drift * k, CFR_LO, CFR_HI)
        rate_now = mu_c_d / ndays_d
        eff_rate = (1.0 - lag_w) * rate_now + lag_w * mu_rate_prev
        mu_d = cfr * eff_rate * ndays_d
        k_d = K_DEATHS_DAILY * np.maximum(ndays_d, 0.5)
        sim_d = nb_draw(rng, mu_d, k_d)
        dump_cfr = np.clip(rng.normal(DUMP_CFR_MU, DUMP_CFR_SD, D), 0.0, 1.0)
        new_d[:, k] = head_death_here + sim_d + np.round(dump_size * dump_cfr)
        mu_rate_prev = rate_now

    cum_c = anchor_cases + np.cumsum(new_c, axis=1)
    cum_d = anchor_deaths + np.cumsum(new_d, axis=1)
    cum_d = np.minimum(cum_d, cum_c)                 # deaths cannot exceed cases

    # ---------------- Uganda draws ---------------------------------------
    # exposure: DRC confirmed cases already reported 2026-07-28 -> anchor, plus
    # the simulated DRC new cases in each window (correlated draw by draw)
    def val_at(m, t):
        if t in m:
            return float(m[t])
        ds = sorted(m)
        bef = [d for d in ds if d < t]
        aft = [d for d in ds if d > t]
        d0, d1 = bef[-1], aft[0]
        f = (t - d0).days / (d1 - d0).days
        return m[d0] + f * (m[d1] - m[d0])

    drc_at_ug_anchor = val_at(cmap, ug_anchor)
    realised_expo = anchor_cases - drc_at_ug_anchor
    print("Uganda +1 window carries %.0f DRC confirmed cases of already-realised exposure"
          " (2026-07-28 -> %s)" % (realised_expo, anchor_date))

    ph2_expo = anchor_cases - val_at(cmap, dt.date(2026, 6, 21))
    lam_hold = rng.gamma(0.5, 1.0 / ph2_expo, D)                    # Jeffreys posterior
    lam_erode = rng.gamma(UG_ERODE_LAMBDA_SHAPE,
                          UG_ERODE_LAMBDA_MEAN / UG_ERODE_LAMBDA_SHAPE, D)
    u_erode = rng.random(D)

    ug_new_c = np.zeros((D, 4), dtype=int)
    ug_new_d = np.zeros((D, 4), dtype=int)
    for k in range(4):
        eroded = u_erode < UG_ERODE[k]                              # absorbing
        lam = np.where(eroded, lam_erode, lam_hold)
        expo = new_c[:, k].astype(float) + (realised_expo if k == 0 else 0.0)
        n_ev = rng.poisson(np.clip(lam * expo, 0, None))
        tot_c = np.zeros(D, dtype=int)
        tot_d = np.zeros(D, dtype=int)
        maxev = int(n_ev.max()) if n_ev.size else 0
        for j in range(1, maxev + 1):
            sel = n_ev >= j
            m = int(sel.sum())
            if m == 0:
                continue
            sec = nb_draw(rng, np.full(m, UG_CLUSTER_MEAN), np.full(m, UG_CLUSTER_K))
            size = 1 + sec
            seen = rng.random(m) < UG_VISIBILITY
            rep = np.where(seen, size, 0)
            cfr_u = rng.beta(UG_CFR_A, UG_CFR_B, m)
            deaths = rng.binomial(np.maximum(rep, 0), cfr_u)
            tot_c[sel] += rep
            tot_d[sel] += deaths
        ug_new_c[:, k] = tot_c
        ug_new_d[:, k] = tot_d
    ug_cum_c = ug_cases + np.cumsum(ug_new_c, axis=1)
    ug_cum_d = ug_deaths + np.cumsum(ug_new_d, axis=1)

    print("\nUganda posterior probabilities")
    for k in range(4):
        print("  +%d  P(any new reported case) %.3f  P(any new death) %.3f | "
              "cum cases P(>=21) %.3f P(>=22) %.3f P(>=23) %.3f P(>=24) %.3f | "
              "cum deaths P(>=3) %.3f P(>=4) %.3f | new cases P(>=1) %.3f P(>=2) %.3f P(>=3) %.3f"
              % (k + 1, (ug_cum_c[:, k] > 20).mean(), (ug_cum_d[:, k] > 2).mean(),
                 (ug_cum_c[:, k] >= 21).mean(), (ug_cum_c[:, k] >= 22).mean(),
                 (ug_cum_c[:, k] >= 23).mean(), (ug_cum_c[:, k] >= 24).mean(),
                 (ug_cum_d[:, k] >= 3).mean(), (ug_cum_d[:, k] >= 4).mean(),
                 (ug_new_c[:, k] >= 1).mean(), (ug_new_c[:, k] >= 2).mean(),
                 (ug_new_c[:, k] >= 3).mean()))

    # ---------------- quantiles ------------------------------------------
    QS = [5, 25, 50, 75, 95]

    def q(arr):
        return {p: np.percentile(arr, p, axis=0) for p in QS}

    raw = {
        ("DRC", "cases", "new"): q(new_c), ("DRC", "cases", "cumulative"): q(cum_c),
        ("DRC", "deaths", "new"): q(new_d), ("DRC", "deaths", "cumulative"): q(cum_d),
        ("Uganda", "cases", "new"): q(ug_new_c),
        ("Uganda", "cases", "cumulative"): q(ug_cum_c),
        ("Uganda", "deaths", "new"): q(ug_new_d),
        ("Uganda", "deaths", "cumulative"): q(ug_cum_d),
    }

    print("\nRAW (unconstrained) Monte-Carlo medians")
    for key in raw:
        print("   %-8s %-7s %-11s " % key + "  ".join("%8.1f" % raw[key][50][k] for k in range(4)))

    out = {}
    for country, anchor_c_, anchor_d_ in (("DRC", anchor_cases, anchor_deaths),
                                          ("Uganda", ug_cases, ug_deaths)):
        for metric, anch in (("cases", anchor_c_), ("deaths", anchor_d_)):
            newq = raw[(country, metric, "new")]
            cumq = raw[(country, metric, "cumulative")]
            med_new = [int(round(newq[50][k])) for k in range(4)]
            # the schema requires cumulative(+k) = anchor + sum of the new medians;
            # the other quantiles are shifted by the same offset
            forced = [anch + sum(med_new[:k + 1]) for k in range(4)]
            rows_ = []
            for k in range(4):
                off = forced[k] - cumq[50][k]
                rows_.append({
                    "new": {p: newq[p][k] for p in QS},
                    "cum": {p: cumq[p][k] + off for p in QS},
                })
                rows_[-1]["new"][50] = med_new[k]
                rows_[-1]["cum"][50] = forced[k]
            out[(country, metric)] = rows_

    # ---- post-processing -------------------------------------------------
    def finalise(cells, floor=None, anchor=None, is_new=False):
        """Round, enforce ordering, floors, non-collapsing upper bound and
        non-decreasing interval width with horizon."""
        vals = []
        for k, c in enumerate(cells):
            v = {p: float(c[p]) for p in QS}
            vals.append(v)
        # floors first (a forecast may not fall below an already-published figure)
        if floor is not None:
            for v in vals:
                for p in QS:
                    v[p] = max(v[p], float(floor))
        if anchor is not None:
            for v in vals:
                for p in QS:
                    v[p] = max(v[p], float(anchor))
        for v in vals:
            for p in QS:
                v[p] = max(v[p], 0.0)
        # round, then re-sort so ordering survives rounding
        for v in vals:
            for p in QS:
                v[p] = int(round(v[p]))
            s = sorted(v[p] for p in QS)
            for i, p in enumerate(QS):
                v[p] = s[i]
        # interval widths must not shrink with horizon
        for i in range(1, len(vals)):
            for lo, hi in ((25, 75), (5, 95)):
                w_prev = vals[i - 1][hi] - vals[i - 1][lo]
                w = vals[i][hi] - vals[i][lo]
                if w < w_prev:
                    vals[i][hi] = vals[i][lo] + w_prev
        # the upper bound must never collapse onto a near-zero median
        for i, v in enumerate(vals):
            floor_hi = 1 if is_new else (int(anchor) + 1 if anchor is not None else 1)
            if v[95] < floor_hi:
                v[95] = floor_hi
            if v[95] < v[75]:
                v[95] = v[75]
        for v in vals:
            s = sorted(v[p] for p in QS)
            for i, p in enumerate(QS):
                v[p] = s[i]
        return vals

    final = {}
    for country in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            cells = out[(country, metric)]
            fl = None
            if country == "DRC":
                fl = floor_c if metric == "cases" else floor_d
            anch = {"DRC": {"cases": anchor_cases, "deaths": anchor_deaths},
                    "Uganda": {"cases": ug_cases, "deaths": ug_deaths}}[country][metric]
            final[(country, metric, "new")] = finalise([c["new"] for c in cells], is_new=True)
            final[(country, metric, "cumulative")] = finalise(
                [c["cum"] for c in cells], floor=fl, anchor=anch)

    # re-impose the exact identity cumulative(+k) = anchor + sum(new medians)
    for country, anch_c, anch_d in (("DRC", anchor_cases, anchor_deaths),
                                    ("Uganda", ug_cases, ug_deaths)):
        for metric, anch in (("cases", anch_c), ("deaths", anch_d)):
            nn = final[(country, metric, "new")]
            cc = final[(country, metric, "cumulative")]
            run = anch
            for k in range(4):
                run += nn[k][50]
                if cc[k][50] != run:
                    shift = run - cc[k][50]
                    for p in QS:
                        cc[k][p] += shift
                    for p in QS:
                        cc[k][p] = max(cc[k][p], 0)
            # ordering / width monotonicity may need one more pass
            for k in range(4):
                s = sorted(cc[k][p] for p in QS)
                for i, p in enumerate(QS):
                    cc[k][p] = s[i]
            for k in range(1, 4):
                for lo, hi in ((25, 75), (5, 95)):
                    w_prev = cc[k - 1][hi] - cc[k - 1][lo]
                    if cc[k][hi] - cc[k][lo] < w_prev:
                        cc[k][hi] = cc[k][lo] + w_prev
            fl = None
            if country == "DRC":
                fl = floor_c if metric == "cases" else floor_d
            for k in range(4):
                for p in QS:
                    cc[k][p] = max(cc[k][p], anch, fl or 0)
                if cc[k][95] <= anch:
                    cc[k][95] = anch + 1
                s = sorted(cc[k][p] for p in QS)
                for i, p in enumerate(QS):
                    cc[k][p] = s[i]

    print("\nPOST-PROCESSING: raw (median-shifted) quantiles -> emitted quantiles")
    for country in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            for typ, key in (("new", "new"), ("cumulative", "cum")):
                cells = out[(country, metric)]
                fin = final[(country, metric, typ)]
                for k in range(4):
                    rawv = [int(round(cells[k][key][p])) for p in QS]
                    finv = [fin[k][p] for p in QS]
                    if rawv != finv:
                        print("   %-6s %-6s %-11s +%d  raw %s  ->  emitted %s"
                              % (country, metric, typ, k + 1, rawv, finv))

    # ---------------- write ----------------------------------------------
    hdr = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
           "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(hdr)
        for country, a_date in (("DRC", anchor_date), ("Uganda", ug_anchor)):
            for metric in ("cases", "deaths"):
                for typ in ("new", "cumulative"):
                    cells = final[(country, metric, typ)]
                    for k in range(4):
                        v = cells[k]
                        w.writerow([FORECAST_DATE, a_date, (hdates[k] - a_date).days,
                                    country, metric, typ, "+%d" % (k + 1), hdates[k],
                                    v[50], v[25], v[75], v[5], v[95]])
    print("\nwrote %s" % OUT)

    # ---------------- summary --------------------------------------------
    print("\nFINAL")
    for country in ("DRC", "Uganda"):
        print(" %s" % country)
        for metric in ("cases", "deaths"):
            for typ in ("new", "cumulative"):
                cells = final[(country, metric, typ)]
                print("   %-6s %-11s " % (metric, typ) + " | ".join(
                    "%d [%d-%d] (%d-%d)" % (c[50], c[25], c[75], c[5], c[95]) for c in cells))
    med_c = [final[("DRC", "cases", "cumulative")][k][50] for k in range(4)]
    med_d = [final[("DRC", "deaths", "cumulative")][k][50] for k in range(4)]
    nc = [final[("DRC", "cases", "new")][k][50] for k in range(4)]
    nd = [final[("DRC", "deaths", "new")][k][50] for k in range(4)]
    print("\n implied DRC cumulative CFR : " + "  ".join("%.4f" % (med_d[k] / med_c[k])
                                                         for k in range(4)))
    print(" implied DRC incremental CFR: " + "  ".join("%.4f" % (nd[k] / nc[k])
                                                       for k in range(4)))
    ndays = [tb[k + 1] - tb[k] for k in range(4)]
    print(" median daily case rate     : " + "  ".join("%.1f/d" % (nc[k] / ndays[k])
                                                       for k in range(4)))
    print(" 7-day-equivalent new cases : " + "  ".join("%.0f" % (nc[k] / ndays[k] * 7)
                                                       for k in range(4)))
    eq = [nc[k] / ndays[k] for k in range(4)]
    print(" implied weekly multiplier  : " + "  ".join(
        "x%.3f" % ((eq[k] / eq[k - 1]) ** (7 / ((tb[k + 1] + tb[k]) / 2 - (tb[k] + tb[k - 1]) / 2)))
        for k in range(1, 4)))

    print("\n scale check on the +4 cumulative-case predictive")
    n_days_total = tb[4]
    for lbl, wk in (("x0.85/week sustained", 0.85), ("x0.90/week sustained", 0.90),
                    ("x0.95/week sustained", 0.95), ("flat at I0=74.0/day", 1.00),
                    ("flat at 08-28->08-30 77.5/day", None), ("x1.05/week sustained", 1.05)):
        if wk is None:
            tot = anchor_cases + 77.5 * n_days_total
        elif abs(wk - 1.0) < 1e-9:
            tot = anchor_cases + 74.0 * n_days_total
        else:
            rr = math.log(wk) / 7
            tot = anchor_cases + 74.0 * (math.exp(rr * n_days_total) - 1) / rr
        print("   %-32s cum 2026-09-27 = %6.0f   P(forecast >= this) = %.3f"
              % (lbl, tot, (cum_c[:, 3] >= tot).mean()))


if __name__ == "__main__":
    main()
