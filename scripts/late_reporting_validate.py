#!/usr/bin/env python3
"""Consistency checks on the delay PMF used by late_reporting_nowcast.py.

Two independent checks, both using ONLY in-repo data:

(1) Non-negative deconvolution.  Given the weekly report-date totals R_w from
    data/processed/DRC_numerical_data_daily.csv and a candidate weekly delay
    PMF q_j (occurrence week -> report week), solve  min_N ||A N - R||^2,
    N >= 0.  A delay PMF that is roughly right reproduces R with a smooth,
    monotonically growing occurrence curve N_w; one that is far too long or
    too short forces oscillating / zero-pinned N_w.

(2) Resolved-outcome CFR cross-check for the DEATH delay.  From the same file,
    deaths 1405 and recoveries 571 as of 2026-07-25 give a resolved-outcome
    CFR of 1405/(1405+571) = 0.711.  Deaths occurring in week W arise from
    cases with onset ~9 d earlier (WHO Ebola Response Team 2014, NEJM
    371:1481-95, doi:10.1056/NEJMoa1411100: onset->hospitalisation 4.3-5.3 d,
    hospitalisation->death 4.2 d).  In exponential growth at r per week that
    implies  D_true(W) = CFR * C_true(W) / r^(9/7),  which pins the ratio of
    the case and death reporting multipliers M = sum_j q_j r^-j.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import nnls
from scipy.stats import gamma as gamma_dist

# ---- observed weekly report-date totals (MMWR Sun-Sat), from
# scripts/late_reporting_evidence.py over data/processed/DRC_numerical_data_daily.csv
WEEKS = ["2026-05-23", "2026-05-30", "2026-06-06", "2026-06-13", "2026-06-20",
         "2026-06-27", "2026-07-04", "2026-07-11", "2026-07-18", "2026-07-25"]
R_CASES = np.array([89.7, 181.0, 233.0, 267.0, 221.0, 271.0, 287.0, 365.0, 418.0, 856.0])
R_DEATHS = np.array([6.0, 32.0, 49.0, 90.0, 73.0, 106.0, 146.0, 196.0, 228.0, 475.0])

CUM_DEATHS, CUM_RECOV = 1405, 571          # 2026-07-25 INSP SitRep N.72
R_GROWTH = 1.22                            # weekly growth used in the nowcast


def gcdf(t, mean, cv):
    shape = 1.0 / cv ** 2
    return gamma_dist.cdf(np.maximum(t, 0.0), a=shape, scale=mean / shape)


def weekly_pmf(mu1, cv1, mu2, cv2, w2, lag=1.25, growth=1.22, jmax=12):
    """q_j = P(an occurrence-week event is first reported in report-week j),
    averaging over onset day within the week (weighted by within-week growth)."""
    u = np.arange(7)
    wu = growth ** (u / 7.0)
    wu = wu / wu.sum()
    cum = []
    for j in range(jmax + 1):
        avail = (6.0 + 7.0 * j - lag) - u
        f = (1 - w2) * gcdf(avail, mu1, cv1) + w2 * gcdf(avail, mu2, cv2)
        cum.append(float((wu * f).sum()))
    cum = np.array(cum)
    q = np.diff(np.concatenate([[0.0], cum]))
    return q, cum


def deconvolve(R, q, label, lam=0.35):
    """Non-negative deconvolution with second-difference Tikhonov smoothing.
    lam is scaled by ||R|| so it is dimensionless."""
    n = len(R)
    A = np.zeros((n, n))
    for w in range(n):
        for j in range(min(w + 1, len(q))):
            A[w, w - j] = q[j]
    # second-difference penalty on the occurrence curve
    D2 = np.zeros((n - 2, n))
    for i in range(n - 2):
        D2[i, i], D2[i, i + 1], D2[i, i + 2] = 1.0, -2.0, 1.0
    s = lam * np.linalg.norm(R) / max(np.linalg.norm(D2), 1e-9)
    Aa = np.vstack([A, s * D2])
    Ra = np.concatenate([R, np.zeros(n - 2)])
    N, _ = nnls(Aa, Ra)
    fit = A @ N
    resid = float(np.linalg.norm(fit - R))
    print(f"\n--- non-negative deconvolution: {label}")
    print(f"{'week_end':12} {'observed':>9} {'fitted':>8} {'N_occ(est)':>11} {'wk growth':>10}")
    for i, wk in enumerate(WEEKS):
        g = "" if i == 0 or N[i - 1] <= 0 else f"{N[i]/N[i-1]:10.2f}"
        print(f"{wk} {R[i]:9.1f} {fit[i]:8.1f} {N[i]:11.1f} {g}")
    print(f"    residual norm = {resid:.1f}  ({100*resid/np.linalg.norm(R):.1f}% of ||R||)")
    print(f"    zero-pinned occurrence weeks: {int((N <= 1e-6).sum())} of {n}")
    return N


CASE_PARS = dict(mu1=8.5, cv1=0.65, mu2=28.0, cv2=0.50, w2=0.24)


def fit_exponential(R, q, label):
    """Fit N_w = N0 * rho^w (occurrence weeks, exponential) convolved with q,
    by least squares on the observed report-date weekly series."""
    from scipy.optimize import minimize
    n = len(R)

    def pred(theta):
        logN0, logrho = theta
        N = np.exp(logN0) * np.exp(logrho) ** np.arange(n)
        out = np.zeros(n)
        for w in range(n):
            for j in range(min(w + 1, len(q))):
                out[w] += N[w - j] * q[j]
        return out, N

    def obj(theta):
        p, _ = pred(theta)
        return float(((p - R) ** 2 / np.maximum(R, 1.0)).sum())   # Poisson-ish

    res = minimize(obj, [np.log(max(R[0], 1.0)), np.log(1.2)], method="Nelder-Mead",
                   options=dict(xatol=1e-6, fatol=1e-8, maxiter=5000))
    p, N = pred(res.x)
    rho = float(np.exp(res.x[1]))
    print(f"\n--- exponential occurrence-curve fit: {label}")
    print(f"    weekly growth rho = {rho:.3f}; implied N_occ(week ending 2026-07-25) "
          f"= {N[-1]:,.0f}; total occurrences to date = {N.sum():,.0f}")
    print(f"{'week_end':12} {'observed':>9} {'fitted':>8} {'N_occ':>9}")
    for i, wk in enumerate(WEEKS):
        print(f"{wk} {R[i]:9.1f} {p[i]:8.1f} {N[i]:9.1f}")
    print(f"    relative residual = {np.linalg.norm(p-R)/np.linalg.norm(R):.3f}")
    return rho, N


def multiplier(q, cum, r=R_GROWTH, jmax=12):
    """M = sum_j q_j r^-j  (steady-state reported/true ratio per week)."""
    return float(sum(q[j] / r ** j for j in range(len(q))) + (1 - cum[-1]) / r ** (jmax + 2))


def main():
    qc, cumc = weekly_pmf(**CASE_PARS)
    print("CASE delay PMF q_j (j = weeks after the occurrence week):")
    print("   " + "  ".join(f"q{j}={qc[j]:.3f}" for j in range(6)))
    print(f"   cumulative by +0..+4: " + ", ".join(f"{cumc[j]:.3f}" for j in range(5)))
    Mc = multiplier(qc, cumc)
    print(f"   reporting multiplier M_cases = {Mc:.3f}")
    for lam in (0.02, 0.05, 0.12):
        deconvolve(R_CASES, qc, f"DRC cases (lambda={lam})", lam=lam)
    Nc = deconvolve(R_CASES, qc, "DRC cases (lambda=0.05, retained)", lam=0.05)
    fit_exponential(R_CASES, qc, "DRC cases")

    cfr = CUM_DEATHS / (CUM_DEATHS + CUM_RECOV)
    print(f"\nresolved-outcome CFR = {CUM_DEATHS}/({CUM_DEATHS}+{CUM_RECOV}) = {cfr:.3f}")
    n_true_cases_wk = R_CASES[-1] / Mc
    print(f"implied true case onsets, week ending 2026-07-25: {n_true_cases_wk:,.0f}")

    print("\nDEATH-delay calibration: which M_deaths is consistent with the CFR?")
    print(f"{'assumed CFR':>12} {'D_true(wk)':>11} {'required M_deaths':>18}")
    for c in (0.55, 0.60, 0.65, 0.711):
        d_true = c * n_true_cases_wk / R_GROWTH ** (9 / 7)
        print(f"{c:12.3f} {d_true:11,.0f} {R_DEATHS[-1]/d_true:18.3f}")

    print("\nDEATH delay candidates (fast/slow mixture):")
    print(f"{'mu_fast':>8} {'mu_slow':>8} {'w_slow':>7} {'M_deaths':>9} {'mean_d':>7} "
          f"{'unrep_wk':>9} {'still+4':>8}")
    for w2 in (0.42, 0.48, 0.55, 0.58):
        for mu2 in (20.0, 24.0):
            pars = dict(mu1=5.0, cv1=0.70, mu2=mu2, cv2=0.55, w2=w2)
            qd, cumd = weekly_pmf(**pars)
            Md = multiplier(qd, cumd)
            mean_d = (1 - w2) * 5.0 + w2 * mu2
            print(f"{5.0:8.1f} {mu2:8.1f} {w2:7.2f} {Md:9.3f} {mean_d:7.1f} "
                  f"{1-cumd[0]*(1-0.154):9.3f} {1-cumd[4]*(1-0.154):8.3f}")

    best = dict(mu1=5.0, cv1=0.70, mu2=22.0, cv2=0.55, w2=0.48)
    qd, cumd = weekly_pmf(**best)
    print(f"\nchosen death PMF {best}: M_deaths = {multiplier(qd, cumd):.3f}")
    print("   " + "  ".join(f"q{j}={qd[j]:.3f}" for j in range(6)))
    deconvolve(R_DEATHS, qd, "DRC deaths (lambda=0.05)", lam=0.05)
    fit_exponential(R_DEATHS, qd, "DRC deaths")

    print("\nCross-check on cumulative confirmed cases as of 2026-07-25:")
    pred_cum = float(sum(Nc[i] * cumc[min(len(Nc) - 1 - i, len(cumc) - 1)] for i in range(len(Nc))))
    print(f"   sum of deconvolved occurrences  = {Nc.sum():,.0f}")
    print(f"   model-predicted cumulative reported = {pred_cum:,.0f}")
    print(f"   observed cumulative confirmed (INSP 2026-07-25) = 3200")


if __name__ == "__main__":
    main()
