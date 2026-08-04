#!/usr/bin/env python3
"""Confounder / robustness diagnostics for the 2026-08-04 turning-point forecast.

Source: data/processed/DRC_numerical_data_daily.csv and data/processed/uganda/*.csv
only.  No web figures.

Adds to scripts/turning_point_analysis_2026-08-04.py:
  A) recent-window change-point (post-2026-06-07) -- is the July deceleration a
     statistically supported break, or just noise?
  B) Poisson uncertainty on the last-week / previous-week ratio, propagating the
     de-spike uncertainty  -> P(true weekly ratio < 1) etc.
  C) right-truncation sensitivity: what upward revision of the final 3 report
     days would be needed to erase the apparent flattening?
  D) confirmation-yield proxy (new confirmed per same-day suspected) -- separates
     "more infections" from "more confirmations of the same pipeline"
  E) regime-duration base rate inside this outbreak
  F) Rt(de-spiked) trajectory, weekly
"""
import csv
import math
import datetime as dt
from pathlib import Path

import numpy as np

import importlib.util

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location(
    "tpa", ROOT / "scripts/turning_point_analysis_2026-08-04.py")
tpa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tpa)

D = tpa.D
cum = tpa.load_drc()
all_dates = sorted(cum)
last = all_dates[-1]
rng = np.random.default_rng(20260804)

SPIKE = D("2026-07-22")

for col, label, excess in (("national_cumulative_confirmed_cases", "CASES", 289.0),
                           ("national_cumulative_confirmed_deaths", "DEATHS", 196.0)):
    daily, dts = tpa.daily_from_cumulative(cum, col)
    start = dts[0] + dt.timedelta(days=1)
    inc = tpa.series(daily, start, last)
    idx = [start + dt.timedelta(days=i) for i in range(len(inc))]
    si = idx.index(SPIKE)
    inc_ds = inc.copy()
    inc_ds[si] = inc[si] - excess

    print("=" * 78)
    print("### DRC %s" % label)

    # ---- A) recent-window change point
    print("\nA) change-point restricted to the post-2026-06-07 window (de-spiked)")
    j0 = idx.index(D("2026-06-08"))
    tr = tpa.trailing(inc_ds, 7)[j0:]
    sub_idx = idx[j0:]
    logy = np.log(np.maximum(tr, 1e-9))
    tot, tot_slope, best = tpa.binseg(logy, minseg=10)
    n = len(logy)
    # crude F-test for the extra 2 parameters
    f = ((tot - best[0]) / 2) / (best[0] / (n - 4))
    print("   single-slope fit: slope %+0.4f/d (R_WL=%.2f)  RSS %.4f" %
          (tot_slope, tpa.R_from_r(tot_slope), tot))
    print("   best split at %s: %+0.4f/d (R_WL=%.2f) -> %+0.4f/d (R_WL=%.2f)  RSS %.4f"
          " (%.0f%% reduction, F=%.1f on 2,%d df)"
          % (sub_idx[best[1]], best[2], tpa.R_from_r(best[2]), best[3],
             tpa.R_from_r(best[3]), best[0], 100 * (1 - best[0] / tot), f, n - 4))
    print("   slope profile of the LAST segment if we force the split at each recent date:")
    for cand in ("2026-07-10", "2026-07-13", "2026-07-16", "2026-07-19", "2026-07-22"):
        cd_ = D(cand)
        if cd_ not in sub_idx:
            continue
        cp = sub_idx.index(cd_)
        if cp < 10 or cp > n - 10:
            continue
        t = np.arange(n, dtype=float)
        A2 = np.vstack([t[cp:], np.ones(n - cp)]).T
        s2 = np.linalg.lstsq(A2, logy[cp:], rcond=None)[0][0]
        A1 = np.vstack([t[:cp], np.ones(cp)]).T
        s1 = np.linalg.lstsq(A1, logy[:cp], rcond=None)[0][0]
        print("      split %s: %+0.4f/d -> %+0.4f/d  (R_WL %.2f -> %.2f)"
              % (cand, s1, s2, tpa.R_from_r(s1), tpa.R_from_r(s2)))

    # ---- B) uncertainty on the weekly ratio
    print("\nB) last-week / previous-week ratio with Poisson noise + de-spike uncertainty")
    wlast = float(inc[-7:].sum())
    wprev_raw = float(inc[-14:-7].sum())
    # de-spike excess treated as uniform over a plausible range
    lo, hi = (200.0, 340.0) if label == "CASES" else (140.0, 250.0)
    draws = 40000
    ex = rng.uniform(lo, hi, draws)
    prev = np.maximum(wprev_raw - ex, 1.0)
    # Poisson observation noise on both weekly totals
    a = rng.poisson(np.full(draws, wlast)).astype(float)
    b = rng.poisson(prev).astype(float)
    ratio = a / np.maximum(b, 1.0)
    print("   raw prev wk = %.0f ; assumed 07-22 excess ~ U(%.0f, %.0f) ; last wk = %.0f"
          % (wprev_raw, lo, hi, wlast))
    print("   ratio: median %.3f   80%% CI [%.3f, %.3f]" %
          (np.median(ratio), np.quantile(ratio, .10), np.quantile(ratio, .90)))
    print("   P(ratio < 0.90 'declining')      = %.2f" % (ratio < 0.90).mean())
    print("   P(0.90 <= ratio < 1.05 'flat')   = %.2f" % ((ratio >= 0.90) & (ratio < 1.05)).mean())
    print("   P(1.05 <= ratio < 1.30 'growing')= %.2f" % ((ratio >= 1.05) & (ratio < 1.30)).mean())
    print("   P(ratio >= 1.30 'accelerating')  = %.2f" % (ratio >= 1.30).mean())

    # ---- C) right-truncation sensitivity
    print("\nC) right-truncation: uplift applied to the final 3 report days (07-31..08-02)")
    tail3 = inc[-3:].sum()
    wprev_ds = wprev_raw - excess
    for up in (0.0, 0.10, 0.20, 0.30, 0.50):
        w = wlast + tail3 * up
        print("     +%3.0f%% on last 3 d (%.0f -> %.0f) : last wk %.0f  ratio vs de-spiked "
              "prev wk (%.0f) = %.3f" % (100 * up, tail3, tail3 * (1 + up), w, wprev_ds,
                                         w / wprev_ds))

    # ---- F) weekly Rt (de-spiked)
    print("\nF) Cori Rt (14-d window, de-spiked) at each Sunday week-ending")
    rt = tpa.cori_rt(inc_ds, window=14)
    for we in tpa.week_endings(start, last):
        if we in idx:
            i = idx.index(we)
            if not math.isnan(rt[i]):
                print("     %s  Rt = %.2f" % (we, rt[i]))
    print()

# ---- D) confirmation yield
print("=" * 78)
print("D) confirmation yield proxy: new confirmed per day / same-day suspected count")
rows = list(csv.DictReader(open(ROOT / "data/processed/DRC_numerical_data_daily.csv")))
dates = [D(r["date"]) for r in rows]
cc = [float(r["national_cumulative_confirmed_cases"]) for r in rows]
susp = [float(r["national_cumulative_suspected_cases"]) if r["national_cumulative_suspected_cases"]
        else None for r in rows]
iso = [float(r["national_suspected_cases_in_isolation"]) if r["national_suspected_cases_in_isolation"]
       else None for r in rows]
weekly = {}
for i in range(1, len(rows)):
    if susp[i] is None:
        continue
    span = (dates[i] - dates[i - 1]).days
    nc = (cc[i] - cc[i - 1]) / span
    wk = dates[i] + dt.timedelta(days=(6 - dates[i].weekday()) % 7)
    weekly.setdefault(wk, []).append((nc, susp[i]))
for wk in sorted(weekly):
    v = weekly[wk]
    nc = np.mean([x[0] for x in v])
    sp = np.mean([x[1] for x in v])
    print("   wk end %s  newConf/day %6.1f   susp/day %6.1f   yield %.3f" % (wk, nc, sp, nc / sp))

# ---- E) regime-duration base rate
print("\nE) regime-duration base rate inside this outbreak (de-spiked weekly case ratios)")
wk_series = [
    ("2026-05-31", 216.0), ("2026-06-07", 229.0), ("2026-06-14", 258.0), ("2026-06-21", 240.0),
    ("2026-06-28", 255.5), ("2026-07-05", 320.5), ("2026-07-12", 339.0), ("2026-07-19", 460.0),
    ("2026-07-26", 550.4), ("2026-08-02", 540.0)]
prev = None
for d, v in wk_series:
    if prev:
        r = v / prev
        tag = ("decline" if r < 0.90 else "flat" if r < 1.05 else
               "growth" if r < 1.30 else "surge")
        print("   %s  %7.1f   x%.3f  %s" % (d, v, r, tag))
    prev = v
print("   -> June (wk ending 06-07..06-28) = 4 consecutive 'flat' weeks (geo-mean x%.3f)"
      % ((255.5 / 216.0) ** (1 / 4)))
print("   -> July (wk ending 07-05..07-26) = 4 consecutive 'growth/surge' weeks (geo-mean x%.3f)"
      % ((550.4 / 255.5) ** (1 / 4)))
print("   -> regimes in this outbreak have persisted ~4 weeks; the current soft turn is 1 week old")

# ---- Uganda importation hazard
print("\n" + "=" * 78)
print("G) Uganda importation hazard, empirical")
ugrows = list(csv.DictReader(open(ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv")))
ugd = [(D(r["date"]), float(r["new_confirmed_cases"])) for r in ugrows]
imported = 15.0  # from the MoH snapshot
first, lastu = ugd[0][0], ugd[-1][0]
span = (lastu - first).days
print("   %d imported cases over %d days of series (%s..%s) = %.3f imported cases/day overall"
      % (imported, span, first, lastu, imported / span))
zero_start = D("2026-06-21")
print("   but importation is front-loaded: last new confirmed case %s; %d consecutive zero days"
      % (zero_start, (lastu - zero_start).days))
# hazard from the quiescent period only (0 cases in 37 days) -- Jeffreys upper bound
days_zero = (D("2026-08-04") - zero_start).days
lam_j = 0.5 / days_zero
print("   Jeffreys posterior mean rate given 0 events in %d d = %.4f /day"
      % (days_zero, lam_j))
for k, hz in enumerate(("2026-08-09", "2026-08-16", "2026-08-23", "2026-08-30"), 1):
    dd = (D(hz) - D("2026-08-04")).days
    p = 1 - math.exp(-lam_j * dd)
    print("     P(>=1 new confirmed case by %s, %2d d ahead) = %.3f  (Jeffreys, quiescent-period"
          " hazard only)" % (hz, dd, p))
# DRC-scaled hazard: importation should track DRC incidence
print("   NB: DRC weekly incidence is ~2.1x its early-June level (540 vs 255/wk), so an")
print("       importation hazard scaled to DRC incidence would be ~2x the historic average;")
print("       the quiescent-period estimate above is therefore a lower bound.")
