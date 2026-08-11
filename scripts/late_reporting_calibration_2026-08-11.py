#!/usr/bin/env python3
"""Calibration / validation for the 2026-08-11 reporting-delay (backfill) nowcast.

Cohort week: MMWR Sun 2026-08-02 .. Sat 2026-08-08.

Three independent checks on the candidate delay PMFs, all driven by the in-repo
report-date series only:

  (a) CONVOLUTION FIT.  A smooth log-quadratic weekly occurrence curve
      N_w = exp(a + b w + c w^2) convolved with the candidate delay PMF is
      least-squares fitted to the observed MMWR weekly report-date totals over a
      moving window.  Recovers the recent occurrence growth rate r.
  (b) REGULARISED DECONVOLUTION.  Non-negative least squares with a
      second-difference Tikhonov penalty -- shape-free check on (a).
  (c) CFR CONSISTENCY.  In steady state with weekly growth r the reported
      death:case ratio is CFR_asc * r^(-tau) * M_d/M_c, with M = sum_j q_j r^-j
      and tau = (onset->death)/7 weeks.  Pins the death PMF against the case PMF.

Method references (web, re-verified 2026-08-11):
  * Hoehle M, an der Heiden M (2014) Biometrics 70(4):993-1002,
    doi:10.1111/biom.12194 -- Bayesian nowcasting under right truncation.
  * McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020) PLoS Comput Biol
    16(4):e1007735, doi:10.1371/journal.pcbi.1007735 -- delay-probability vector
    beta_d over a reporting triangle (the structure adopted here).
  * Guenther F et al. (2021) Biometrical Journal 63(3):490-502,
    doi:10.1002/bimj.202000112.
  * Tariq A, Yan P, Bleichrodt A, Chowell G (2025) Viruses 17(12):1598,
    doi:10.3390/v17121598 (Nowcast-It), verified 2026-08-11 at
    https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/ : reverse-time-hazard
    estimation on a right-truncated reporting triangle, "we choose the most
    recent reporting periods (assuming relatively stable reporting delay
    patterns in the most recent reporting time periods)"; their DRC-Ebola WHO
    sitrep illustration selects a window of m = 7 weeks.  Hence the 7/9/12-week
    fit windows below.
  * epinowcast / baselinenowcast, https://www.epinowcast.org/posts/
    2025-08-17-baselinenowcast/ (accessed 2026-08-11) -- chain-ladder estimation
    of the delay PMF from a reporting triangle; motivates keeping the DELAY
    component separate from the ASCERTAINMENT component.

Delay-magnitude literature (DRC EVD), verified 2026-08-11:
  * Akhmetzhanov AR et al. (2019) Epidemics, doi:10.1016/j.epidem.2019.05.002,
    PMID 31080016: onset-to-report mean 11.6 d (95% CI 11.3-11.9), SD 8.5 -> 6.0 d.
  * Tariq A, Roosa K, Mizumoto K, Chowell G (2019) Epidemics 26:128-133,
    doi:10.1016/j.epidem.2019.01.003, PMID 30880169: mean delay 17.4 wk
    (95% CI 13-24.1) May 2018 -> 3.3 wk (95% CI 2.7-4.2) Sep 2018, an 81.1%
    decline; average delay over the LAST 4 epidemic weeks 1.7 wk
    (95% CI 1.6-1.9) = 11.9 d.

No network access at run time; all outbreak inputs from data/processed/.
"""
from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares, nnls
from scipy.stats import gamma as gamma_dist

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DRC = ROOT / "data/processed/DRC_numerical_data_daily.csv"

CURRENT_WEEK_ENDING = dt.date(2026, 8, 8)
BAD_DATES = {dt.date(2026, 8, 6)}      # mis-parsed sitrep N.84 grid (see evidence script)

rows = []
with DRC.open() as fh:
    for r in csv.DictReader(fh):
        d = dt.date.fromisoformat(r["date"])
        if d in BAD_DATES or not r["national_cumulative_confirmed_cases"].strip():
            continue
        rows.append({"date": d,
                     "cases": float(r["national_cumulative_confirmed_cases"]),
                     "deaths": float(r["national_cumulative_confirmed_deaths"]),
                     "rec": float(r["national_cumulative_recovered_cases"] or "nan")})
rows.sort(key=lambda r: r["date"])
by_date = {r["date"]: r for r in rows}

WEEK_ENDS = [dt.date(2026, 5, 23) + dt.timedelta(days=7 * i) for i in range(12)]
assert WEEK_ENDS[-1] == CURRENT_WEEK_ENDING


def interp_cum(d, key):
    if d in by_date:
        return by_date[d][key]
    before = [r for r in rows if r["date"] < d][-1]
    after = [r for r in rows if r["date"] > d][0]
    f = (d - before["date"]).days / (after["date"] - before["date"]).days
    return before[key] + f * (after[key] - before[key])


obs_c, obs_d = [], []
for w in WEEK_ENDS:
    p = w - dt.timedelta(days=7)
    obs_c.append(interp_cum(w, "cases") - interp_cum(p, "cases"))
    obs_d.append(interp_cum(w, "deaths") - interp_cum(p, "deaths"))
obs_c, obs_d = np.array(obs_c), np.array(obs_d)

DUMP_C = {dt.date(2026, 7, 4): 36.0, dt.date(2026, 7, 11): 42.0, dt.date(2026, 7, 25): 306.0}
DUMP_D = {dt.date(2026, 7, 4): 25.0, dt.date(2026, 7, 11): 40.0, dt.date(2026, 7, 25): 202.0}
dedump_c = np.array([obs_c[i] - DUMP_C.get(w, 0.0) for i, w in enumerate(WEEK_ENDS)])
dedump_d = np.array([obs_d[i] - DUMP_D.get(w, 0.0) for i, w in enumerate(WEEK_ENDS)])

print("=" * 100)
print("Weekly report-date totals (MMWR Sun-Sat)")
print("=" * 100)
print(f"{'week_ending':12} {'cases':>7} {'dedump':>7} {'deaths':>7} {'dedump':>7} {'d/c':>6}")
for i, w in enumerate(WEEK_ENDS):
    print(f"{w} {obs_c[i]:7.0f} {dedump_c[i]:7.0f} {obs_d[i]:7.0f} {dedump_d[i]:7.0f} "
          f"{obs_d[i]/obs_c[i]:6.3f}")


def gamma_cdf(t, mean, cv):
    shape = 1.0 / cv ** 2
    return gamma_dist.cdf(np.maximum(t, 0.0), a=shape, scale=mean / shape)


def weekly_pmf(mu1, cv1, mu2, cv2, w2, lag, r, jmax=12, fast_only=False):
    u = np.arange(7)
    g = r ** (u / 7.0)
    wu = g / g.sum()
    C = []
    for j in range(jmax + 1):
        avail = (6.0 + 7.0 * j - lag) - u
        f = (gamma_cdf(avail, mu1, cv1) if fast_only else
             (1 - w2) * gamma_cdf(avail, mu1, cv1) + w2 * gamma_cdf(avail, mu2, cv2))
        C.append(float((wu * f).sum()))
    C = np.array(C)
    return np.diff(np.concatenate([[0.0], C])), C


def M_multiplier(q, r):
    j = np.arange(len(q))
    return float((q * r ** (-j.astype(float))).sum())


# candidate central specifications for 2026-08-11 (see reasoning file section 4)
SPEC_C = dict(mu1=7.5, cv1=0.65, mu2=25.0, cv2=0.50, w2=0.19, lag=1.25)
SPEC_D = dict(mu1=5.0, cv1=0.70, mu2=20.5, cv2=0.55, w2=0.43, lag=1.25)

# ------------------------------------------------------- (a) convolution fits
def conv_fit(obs_all, spec, fast_only, label, nwin, npre=8, verbose=True):
    obs = obs_all[-nwin:]
    wks = WEEK_ENDS[-nwin:]
    nW = len(obs)
    r_pmf = 1.05
    for _ in range(30):
        def model(p, r_in):
            a, b, c = p
            w = np.arange(-npre, nW)
            N = np.exp(a + b * w + c * w ** 2)
            q, _ = weekly_pmf(spec["mu1"], spec["cv1"], spec["mu2"], spec["cv2"],
                              spec["w2"], spec["lag"], r_in, fast_only=fast_only)
            R = np.zeros(nW)
            for t in range(nW):
                for j in range(len(q)):
                    idx = t - j + npre
                    if 0 <= idx < len(N):
                        R[t] += q[j] * N[idx]
            return R, N
        sol = least_squares(
            lambda p: (model(p, r_pmf)[0] - obs) / np.sqrt(np.maximum(obs, 1.0)),
            x0=[np.log(max(obs[0], 1.0)), 0.15, -0.005],
            bounds=([-5, -1.0, -0.5], [12, 1.5, 0.5]))
        a, b, c = sol.x
        w = np.arange(-npre, nW)
        N = np.exp(a + b * w + c * w ** 2)
        r_new = float(N[-1] / N[-2])
        if abs(r_new - r_pmf) < 1e-4:
            r_pmf = r_new
            break
        r_pmf = 0.5 * r_pmf + 0.5 * min(max(r_new, 0.6), 1.8)
    R, N = model(sol.x, r_pmf)
    growth = N[1:] / N[:-1]
    if verbose:
        print()
        print("-" * 100)
        print(f"(a) convolution fit -- {label}  (window = last {nwin} weeks)")
        print("-" * 100)
        print(f"  b={b:+.4f}/wk  c={c:+.5f}/wk^2   self-consistent r in PMF = {r_pmf:.3f}")
        print("  implied weekly occurrence growth, last 5: "
              + ", ".join(f"{g:.3f}" for g in growth[-5:]))
        print(f"  {'week':12} {'observed':>9} {'fitted':>9} {'resid':>8} {'N_occ_fit':>10}")
        for i, wk in enumerate(wks):
            print(f"  {wk} {obs[i]:9.0f} {R[i]:9.1f} {obs[i]-R[i]:+8.1f} {N[npre+i]:10.1f}")
    return dict(r_recent=float(growth[-1]), N_last=float(N[-1]),
                resid_last=float(obs[-1] - R[-1]))


fits = {}
for nwin in (7, 9, 12):
    fits[("full", nwin)] = conv_fit(obs_c, SPEC_C, False, "DRC cases, FULL series + full PMF", nwin)
    fits[("dedump", nwin)] = conv_fit(dedump_c, SPEC_C, True,
                                      "DRC cases, DE-DUMPED series + fast component only", nwin)
fits[("deaths", 9)] = conv_fit(obs_d, SPEC_D, False, "DRC deaths, FULL series + full PMF", 9)

print()
print("Growth summary (terminal weekly occurrence growth r):")
for k, v in fits.items():
    print(f"  {k[0]:8} window={k[1]:2d}  r_last={v['r_recent']:.3f}  "
          f"N_last_fit={v['N_last']:.0f}  resid_last={v['resid_last']:+.0f}")
print(f"  naive report-date routine-flow ratio wk08-08/wk08-01 = "
      f"{dedump_c[-1]/dedump_c[-2]:.3f} (cases), "
      f"{dedump_d[-1]/dedump_d[-2]:.3f} (deaths)")

# --------------------------------------------- (b) regularised deconvolution
print()
print("-" * 100)
print("(b) regularised (Tikhonov, 2nd-difference) non-negative deconvolution")
print("-" * 100)
for lbl, obs, spec in (("cases", obs_c, SPEC_C), ("deaths", obs_d, SPEC_D)):
    q_x, _ = weekly_pmf(**spec, r=1.00)
    npre = 6
    nN = len(obs) + npre
    A = np.zeros((len(obs), nN))
    for t in range(len(obs)):
        for j in range(len(q_x)):
            idx = t - j + npre
            if 0 <= idx < nN:
                A[t, idx] = q_x[j]
    D2 = np.zeros((nN - 2, nN))
    for i in range(nN - 2):
        D2[i, i:i + 3] = [1, -2, 1]
    for lam in (0.001, 0.005, 0.02, 0.05, 0.15):
        Aa = np.vstack([A / np.sqrt(np.maximum(obs, 1.0))[:, None], lam * D2 * np.mean(obs)])
        bb = np.concatenate([obs / np.sqrt(np.maximum(obs, 1.0)), np.zeros(nN - 2)])
        x, _ = nnls(Aa, bb)
        g = [x[i + 1] / x[i] if x[i] > 1e-6 else np.nan for i in range(npre, nN - 1)]
        print(f"  {lbl:6} lambda={lam:.2f}  occurrence weekly growth (last 5): "
              + ", ".join(f"{v:.2f}" for v in g[-5:]) + f"   N_last={x[-1]:.0f}")

# ------------------------------------------------------- (c) CFR consistency
print()
print("-" * 100)
print("(c) CFR consistency: pins the death PMF against the case PMF")
print("-" * 100)
cur = by_date[dt.date(2026, 8, 8)]
cfr_res = cur["deaths"] / (cur["deaths"] + cur["rec"])
print(f"  resolved-outcome CFR at 2026-08-08 = {cur['deaths']:.0f}/"
      f"({cur['deaths']:.0f}+{cur['rec']:.0f}) = {cfr_res:.4f}  "
      f"(08-01: {1657/(1657+708):.4f}; 07-25: {1405/(1405+571):.4f})")
ratio4 = obs_d[-4:].sum() / obs_c[-4:].sum()
TAU = 9.0 / 7.0                 # onset -> death ~9 d, WHO Ebola Response Team 2014 NEJM 371:1481-95
P_OBS, P_OBS_LO, P_OBS_HI = 0.508, 0.418, 0.598     # undercount run 2026-08-11 (SAME DATE), signal D1
CFR_TRUE_BENCH = 0.400                              # pooled historical BDBV CFR 76/193
RHO_C, RHO_D = 0.597, 0.751                         # forecasts/underreporting/2026-08-11_full.csv
print(f"  4-week pooled reported death:case ratio = {ratio4:.4f}")
print(f"  CFR_asc anchors: p_obs {P_OBS:.3f} [{P_OBS_LO:.3f}-{P_OBS_HI:.3f}]; "
      f"bench*rho_d/rho_c = {CFR_TRUE_BENCH*RHO_D/RHO_C:.3f}; resolved upper bound {cfr_res:.3f}")
req = [ratio4 / (c * r ** (-TAU)) for c in (P_OBS_LO, cfr_res) for r in (0.80, 1.05)]
print(f"  admissible M_d/M_c band over CFR_asc in [{P_OBS_LO:.3f},{cfr_res:.3f}] and "
      f"r in [0.80,1.05]: [{min(req):.2f}, {max(req):.2f}]")
print()
print("  achieved by the candidate specs:")
for r in (0.80, 0.85, 0.90, 0.95, 1.00, 1.08):
    qc, _ = weekly_pmf(**SPEC_C, r=r)
    qd, _ = weekly_pmf(**SPEC_D, r=r)
    Mc, Md = M_multiplier(qc, r), M_multiplier(qd, r)
    print(f"    r={r:.2f}: M_c={Mc:.3f} M_d={Md:.3f} ratio={Md/Mc:.3f}"
          f"  -> implied CFR_asc = {ratio4/((Md/Mc)*r**(-TAU)):.3f}"
          f"  [{'IN' if min(req) <= Md/Mc <= max(req) else 'OUT'}]")
print()
print("  implied TRUE current-week cohort N_true = R_W / M / rho, and its CFR check:")
for r in (0.80, 0.85, 0.90, 0.95, 1.00):
    qc, _ = weekly_pmf(**SPEC_C, r=r)
    qd, _ = weekly_pmf(**SPEC_D, r=r)
    Mc, Md = M_multiplier(qc, r), M_multiplier(qd, r)
    nc, nd = obs_c[-1] / Mc / RHO_C, obs_d[-1] / Md / RHO_D
    bench = CFR_TRUE_BENCH * r ** (-TAU)
    print(f"    r={r:.2f}: cases {nc:7.0f}  deaths {nd:7.0f}  ratio {nd/nc:.3f} "
          f"vs bench {bench:.3f}  gap {100*abs(nd/nc/bench-1):5.1f}%")
print()
print("  fine r grid: |N_d/N_c / (bench*r^-tau) - 1| (the CFR triangulation of section 5c):")
best = None
for r in np.arange(0.78, 1.13, 0.01):
    qc, _ = weekly_pmf(**SPEC_C, r=float(r))
    qd, _ = weekly_pmf(**SPEC_D, r=float(r))
    Mc, Md = M_multiplier(qc, float(r)), M_multiplier(qd, float(r))
    nc, nd = obs_c[-1] / Mc / RHO_C, obs_d[-1] / Md / RHO_D
    gap = abs(nd / nc / (CFR_TRUE_BENCH * r ** (-TAU)) - 1)
    if best is None or gap < best[1]:
        best = (float(r), gap)
    if abs(r * 100 - round(r * 100)) < 1e-6 and int(round(r * 100)) % 3 == 0:
        print(f"    r={r:.2f}  gap {100*gap:5.2f}%")
print(f"  => CFR-triangulation optimum at r = {best[0]:.2f} (gap {100*best[1]:.2f}%)")

print()
print("  own-week share of THIS week's report (q_0/M):")
for r in (0.85, 0.90, 0.95, 1.00):
    qc, _ = weekly_pmf(**SPEC_C, r=r)
    qd, _ = weekly_pmf(**SPEC_D, r=r)
    Mc, Md = M_multiplier(qc, r), M_multiplier(qd, r)
    print(f"    r={r:.2f}: cases {qc[0]/Mc:.3f} -> {obs_c[-1]*qc[0]/Mc:.0f} of {obs_c[-1]:.0f} "
          f"current-cohort; deaths {qd[0]/Md:.3f} -> {obs_d[-1]*qd[0]/Md:.0f} of {obs_d[-1]:.0f}")

print()
print("-" * 100)
print("Resulting weekly delay PMFs at central parameters (r = 0.90)")
print("-" * 100)
for lbl, spec in (("cases", SPEC_C), ("deaths", SPEC_D)):
    q, C = weekly_pmf(**spec, r=0.90)
    print(f"  {lbl:7} q_j: " + " ".join(f"{v:.3f}" for v in q[:7])
          + f"   mean delay = {(1-spec['w2'])*spec['mu1'] + spec['w2']*spec['mu2']:.1f} d")
    print(f"  {'':7} C_j: " + " ".join(f"{v:.3f}" for v in C[:7]))
