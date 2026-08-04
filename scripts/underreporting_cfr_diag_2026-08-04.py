#!/usr/bin/env python3
"""
Diagnostics for the DRC delay-adjusted CFR: why the Nishiura cumulative estimator
(0.49) and the daily convolution least-squares fit (0.59) disagree.

  (1) expanding-window Nishiura cCFR through time  -> is p_obs drifting?
  (2) joint fit of (theta, delay mean, delay sd) from the daily deaths series
      -> back-calculation that does not force the WHO-ERT 2014 delay
  (3) same, restricted to the mature part of the series (ledger warm-up excluded)
  (4) sensitivity of theta to the recovery-completeness nuisance kappa

Data: data/processed/DRC_numerical_data_daily.csv only.
"""

import datetime as dt
import os
import sys

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from importlib import import_module

m = import_module("underreporting_cfr_deconv_2026-08-04".replace("-", "_")) \
    if False else None

# re-implement the small loaders here to avoid the hyphenated module name
import csv
from scipy.stats import gamma as gamma_dist

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
ANCHOR = dt.date(2026, 8, 2)


def load_drc():
    rows = []
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if not r.get("date"):
                continue
            d = dt.date.fromisoformat(r["date"])
            if d > ANCHOR:
                continue
            rows.append((d, float(r["national_cumulative_confirmed_cases"]),
                         float(r["national_cumulative_confirmed_deaths"]),
                         float(r["national_cumulative_recovered_cases"] or "nan")))
    rows.sort()
    d0, d1 = rows[0][0], rows[-1][0]
    grid = [d0 + dt.timedelta(days=i) for i in range((d1 - d0).days + 1)]
    xs = np.array([(r[0] - d0).days for r in rows], float)
    gx = np.array([(g - d0).days for g in grid], float)
    out = {"dates": grid}
    for k, idx in (("C", 1), ("D", 2), ("R", 3)):
        ys = np.array([r[idx] for r in rows], float)
        msk = ~np.isnan(ys)
        out[k] = np.maximum.accumulate(np.interp(gx, xs[msk], ys[msk]))
    return out


def disc_gamma(mean, sd, n=90):
    k = (mean / sd) ** 2
    th = sd**2 / mean
    p = np.diff(gamma_dist.cdf(np.arange(n + 1), a=k, scale=th))
    return p / p.sum()


def inc(c):
    return np.clip(np.diff(c, prepend=0.0), 0, None)


def main():
    d = load_drc()
    ci, di, ri = inc(d["C"]), inc(d["D"]), inc(d["R"])
    n = len(ci)

    # ---------------------------------------------------------------- (1) drift
    print("(1) expanding-window Nishiura delay-adjusted CFR (WHO-ERT 4.2/6.4 delay)")
    f = disc_gamma(4.2, 6.4)
    conv = np.convolve(ci, f)[:n]
    for t in range(20, n, 7):
        u = conv[: t + 1].sum() / ci[: t + 1].sum()
        print(f"    {d['dates'][t]}  C={d['C'][t]:6.0f} D={d['D'][t]:6.0f} "
              f"crude={d['D'][t] / d['C'][t]:.3f}  u={u:.3f}  cCFR={d['D'][t] / d['C'][t] / u:.3f}")
    t = n - 1
    u = conv.sum() / ci.sum()
    print(f"    {d['dates'][t]}  C={d['C'][t]:6.0f} D={d['D'][t]:6.0f} "
          f"crude={d['D'][t] / d['C'][t]:.3f}  u={u:.3f}  cCFR={d['D'][t] / d['C'][t] / u:.3f}  <-- anchor")

    # -------------------------------------- (2)(3) back-calculation of theta+delay
    def fit(start, label):
        y = di[start:]
        def nll(p):
            th, lm, ls_ = p
            if not (0.05 < th < 0.98 and 0.3 < lm < 30 and 0.5 < ls_ < 30):
                return 1e12
            mu = np.convolve(ci, disc_gamma(lm, ls_))[:n][start:] * th
            mu = np.clip(mu, 1e-9, None)
            return float(np.sum(mu - y * np.log(mu)))
        best = None
        for th0 in (0.4, 0.55, 0.7):
            for lm0 in (3.0, 7.0, 14.0):
                r = minimize(nll, [th0, lm0, 6.0], method="Nelder-Mead",
                             options={"xatol": 1e-6, "fatol": 1e-6, "maxiter": 8000})
                if best is None or r.fun < best.fun:
                    best = r
        th, lm, ls_ = best.x
        print(f"    {label:34s} theta={th:.3f}  delay mean={lm:.2f}d  sd={ls_:.2f}d")
        return th

    print()
    print("(2)/(3) Poisson back-calculation, delay estimated from the data")
    t_all = fit(0, "full series (2026-05-14 ->)")
    t_mat = fit(30, "mature series (2026-06-13 ->)")
    t_late = fit(49, "last 4 weeks (2026-07-02 ->)")

    # -------------------------------------------------- (4) kappa sensitivity
    print()
    print("(4) joint deaths+recoveries Poisson MLE, theta vs fixed recovery completeness kappa")
    fd, fr = disc_gamma(4.2, 6.4), disc_gamma(11.8, 6.1)
    ed, er = np.convolve(ci, fd)[:n], np.convolve(ci, fr)[:n]
    for kap in (0.4, 0.5, 0.6, 0.8, 1.0):
        def nll1(th):
            th = float(th)
            if not (0.02 < th < 0.98):
                return 1e12
            md = np.clip(th * ed, 1e-9, None)
            mr = np.clip(kap * (1 - th) * er, 1e-9, None)
            return float(np.sum(md - di * np.log(md)) + np.sum(mr - ri * np.log(mr)))
        r = minimize(lambda p: nll1(p[0]), [0.5], method="Nelder-Mead",
                     options={"xatol": 1e-7, "fatol": 1e-7})
        print(f"    kappa={kap:.1f} -> theta={r.x[0]:.3f}")

    print()
    print(f"  summary p_obs candidates: nishiura {d['D'][-1] / d['C'][-1] / u:.3f} | "
          f"backcalc-full {t_all:.3f} | backcalc-mature {t_mat:.3f} | backcalc-late {t_late:.3f}")


if __name__ == "__main__":
    main()
