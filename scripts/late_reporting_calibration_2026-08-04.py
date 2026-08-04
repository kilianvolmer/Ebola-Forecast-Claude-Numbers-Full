#!/usr/bin/env python3
"""Calibration / validation for the 2026-08-04 reporting-delay (backfill) nowcast.

Three independent checks on the candidate delay PMFs, all driven by the in-repo
report-date series only:

  (a) CONVOLUTION FIT.  A smooth log-quadratic weekly occurrence curve
      N_w = exp(a + b w + c w^2) convolved with the candidate case delay PMF is
      least-squares fitted to the 11 observed MMWR weekly report-date totals.
      Recovers the recent occurrence growth rate r and the terminal residual.
      Run twice: (i) full series with the full (fast+slow) PMF, (ii) the
      "de-dumped" series with the fast component only.

  (b) REGULARISED DECONVOLUTION.  Non-negative least squares with a
      second-difference Tikhonov penalty, as a shape check on (a).

  (c) CFR CONSISTENCY.  In steady state with weekly growth r, the reported
      death:case ratio is  CFR_asc * r^(-tau) * M_d / M_c  where
      M = sum_j q_j r^(-j) and tau = (onset->death)/7 weeks.  This pins the
      death PMF relative to the case PMF without fitting to it.

Method references (web, accessed 2026-08-04):
  * Hoehle M, an der Heiden M (2014) Biometrics 70(4):993-1002,
    doi:10.1111/biom.12194 -- Bayesian nowcasting under right truncation.
  * McGough SF et al. (2020) PLoS Comput Biol 16(4):e1007735,
    doi:10.1371/journal.pcbi.1007735 -- Dirichlet delay-probability vector
    beta_d over a reporting triangle.
  * Guenther F, Bender A, Katz K, Kuechenhoff H, Hoehle M (2021)
    Biometrical Journal 63(3):490-502, doi:10.1002/bimj.202000112.
  * Tariq A, Yan P, Bleichrodt A, Chowell G (2025) Viruses 17(12):1598,
    doi:10.3390/v17121598 -- Nowcast-It: reverse-time hazard estimation of the
    delay distribution from a right-truncated reporting triangle, with a
    MOVING WINDOW of the most recent 3-11 "reasonably stable" reporting weeks.
    That window rule is why the fits below are run at both 8 and 11 weeks
    rather than over the whole epidemic.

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

CURRENT_WEEK_ENDING = dt.date(2026, 8, 1)

# ---------------------------------------------------------------- weekly data
def mmwr_week_end(d):
    return d + dt.timedelta(days=(5 - d.weekday()) % 7)


rows = []
with DRC.open() as fh:
    for r in csv.DictReader(fh):
        rows.append({"date": dt.date.fromisoformat(r["date"]),
                     "cases": float(r["national_cumulative_confirmed_cases"]),
                     "deaths": float(r["national_cumulative_confirmed_deaths"])})
rows.sort(key=lambda r: r["date"])
by_date = {r["date"]: r for r in rows}

WEEK_ENDS = [dt.date(2026, 5, 23) + dt.timedelta(days=7 * i) for i in range(11)]
assert WEEK_ENDS[-1] == CURRENT_WEEK_ENDING


def interp_cum(d, key):
    """Cumulative value at date d, linearly interpolated across sitrep gaps."""
    if d in by_date:
        return by_date[d][key]
    before = [r for r in rows if r["date"] < d][-1]
    after = [r for r in rows if r["date"] > d][0]
    f = (d - before["date"]).days / (after["date"] - before["date"]).days
    return before[key] + f * (after[key] - before[key])


obs_c, obs_d = [], []
for w in WEEK_ENDS:
    prev = w - dt.timedelta(days=7)
    obs_c.append(interp_cum(w, "cases") - interp_cum(prev, "cases"))
    obs_d.append(interp_cum(w, "deaths") - interp_cum(prev, "deaths"))
obs_c = np.array(obs_c)
obs_d = np.array(obs_d)

# Backlog-dump excess, by the REPORT week in which the dump landed
# (from scripts/late_reporting_evidence_2026-08-04.py):
#   2026-06-30 -> week ending 2026-07-04 : +36 cases, +25 deaths
#   2026-07-06 -> week ending 2026-07-11 : +42 cases, +40 deaths
#   2026-07-22 -> week ending 2026-07-25 : +306 cases, +202 deaths
DUMP_C = {dt.date(2026, 7, 4): 36.0, dt.date(2026, 7, 11): 42.0, dt.date(2026, 7, 25): 306.0}
DUMP_D = {dt.date(2026, 7, 4): 25.0, dt.date(2026, 7, 11): 40.0, dt.date(2026, 7, 25): 202.0}
dedump_c = np.array([obs_c[i] - DUMP_C.get(w, 0.0) for i, w in enumerate(WEEK_ENDS)])
dedump_d = np.array([obs_d[i] - DUMP_D.get(w, 0.0) for i, w in enumerate(WEEK_ENDS)])

print("=" * 96)
print("Weekly report-date totals used for the fits (MMWR Sun-Sat)")
print("=" * 96)
print(f"{'week_ending':12} {'cases':>7} {'dedumped':>9} {'deaths':>7} {'dedumped':>9} {'d/c':>6}")
for i, w in enumerate(WEEK_ENDS):
    print(f"{w} {obs_c[i]:7.0f} {dedump_c[i]:9.0f} {obs_d[i]:7.0f} {dedump_d[i]:9.0f} "
          f"{obs_d[i]/obs_c[i]:6.3f}")
print(f"\nidentifiable dump excess, last 4 wks: cases {sum(DUMP_C[w] for w in DUMP_C if w>=WEEK_ENDS[-4]):.0f}"
      f"/{obs_c[-4:].sum():.0f} = {sum(DUMP_C[w] for w in DUMP_C if w>=WEEK_ENDS[-4])/obs_c[-4:].sum():.1%}"
      f"   deaths {sum(DUMP_D[w] for w in DUMP_D if w>=WEEK_ENDS[-4]):.0f}/{obs_d[-4:].sum():.0f}"
      f" = {sum(DUMP_D[w] for w in DUMP_D if w>=WEEK_ENDS[-4])/obs_d[-4:].sum():.1%}")
print(f"4-week pooled death:case ratio  = {obs_d[-4:].sum()/obs_c[-4:].sum():.3f}"
      f"   (previous 4-wk window ending 2026-07-25: "
      f"{obs_d[-5:-1].sum()/obs_c[-5:-1].sum():.3f})")
print(f"current-week raw ratio 548 -> deaths/cases = {obs_d[-1]/obs_c[-1]:.3f}")

# ------------------------------------------------------------------- PMF math
def gamma_cdf(t, mean, cv):
    shape = 1.0 / cv ** 2
    return gamma_dist.cdf(np.maximum(t, 0.0), a=shape, scale=mean / shape)


def weekly_pmf(mu1, cv1, mu2, cv2, w2, lag, r, jmax=12, fast_only=False):
    """q_j = P(an occurrence-week event is FIRST reported in report-week j),
    over events that are ever reported.  Day 0 = Sunday of the occurrence week;
    the week-j report has a data cut at day 6 + 7j - lag."""
    u = np.arange(7)
    g = r ** (u / 7.0)
    wu = g / g.sum()
    C = []
    for j in range(jmax + 1):
        avail = (6.0 + 7.0 * j - lag) - u
        if fast_only:
            f = gamma_cdf(avail, mu1, cv1)
        else:
            f = (1 - w2) * gamma_cdf(avail, mu1, cv1) + w2 * gamma_cdf(avail, mu2, cv2)
        C.append(float((wu * f).sum()))
    C = np.array(C)
    q = np.diff(np.concatenate([[0.0], C]))
    return q, C


def M_multiplier(q, r):
    """Steady-state reported-this-week / occurring-this-week multiplier."""
    j = np.arange(len(q))
    return float((q * r ** (-j.astype(float))).sum())


# candidate central specifications for 2026-08-04
SPEC_C = dict(mu1=8.0, cv1=0.65, mu2=26.0, cv2=0.50, w2=0.21, lag=1.25)
SPEC_D = dict(mu1=5.0, cv1=0.70, mu2=21.0, cv2=0.55, w2=0.45, lag=1.25)

# ------------------------------------------------------- (a) convolution fits
def conv_fit(obs_all, spec, fast_only, label, nwin, npre=8):
    """Fit a log-quadratic occurrence curve convolved with the delay PMF, over a
    MOVING WINDOW of the last `nwin` weeks (Tariq/Yan/Bleichrodt/Chowell 2025
    recommend restricting to the most recent 3-11 'reasonably stable' reporting
    weeks rather than assuming stationarity across the whole epidemic).
    The growth `r` fed into the PMF's within-week weighting is not a free
    parameter -- it is iterated to the fitted terminal growth."""
    obs = obs_all[-nwin:]
    wks = WEEK_ENDS[-nwin:]
    nW = len(obs)
    r_pmf = 1.10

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

    for _ in range(25):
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
        r_pmf = 0.5 * r_pmf + 0.5 * min(max(r_new, 0.7), 1.8)
    R, N = model(sol.x, r_pmf)
    growth = N[1:] / N[:-1]
    print()
    print("-" * 96)
    print(f"(a) convolution fit -- {label}  (window = last {nwin} weeks)")
    print("-" * 96)
    print(f"  log-quadratic occurrence curve: b={b:+.4f}/wk  c={c:+.5f}/wk^2   "
          f"self-consistent r in PMF = {r_pmf:.3f}")
    print(f"  implied weekly occurrence growth, last 5 weeks: "
          + ", ".join(f"{g:.3f}" for g in growth[-5:]))
    print(f"  {'week':12} {'observed':>9} {'fitted':>9} {'resid':>8}   {'N_occ_fit':>10}")
    for i, wk in enumerate(wks):
        print(f"  {wk} {obs[i]:9.0f} {R[i]:9.1f} {obs[i]-R[i]:+8.1f}   {N[npre+i]:10.1f}")
    return dict(r_recent=float(growth[-1]), r_2wk=float(np.sqrt(growth[-1] * growth[-2])),
                N=N, R=R, resid_last=float(obs[-1] - R[-1]), N_last=float(N[-1]))


fits = {}
for nwin in (8, 11):
    fits[("full", nwin)] = conv_fit(obs_c, SPEC_C, False,
                                    "DRC cases, FULL series + full PMF", nwin)
    fits[("dedump", nwin)] = conv_fit(dedump_c, SPEC_C, True,
                                      "DRC cases, DE-DUMPED series + fast component only", nwin)
fits[("deaths", 8)] = conv_fit(obs_d, SPEC_D, False,
                               "DRC deaths, FULL series + full PMF", 8)

print()
print("Growth summary (occurrence-week basis, terminal weekly growth r):")
for k, v in fits.items():
    print(f"  {k[0]:8} window={k[1]:2d}  r_last={v['r_recent']:.3f}  "
          f"r_2wk_geo={v['r_2wk']:.3f}  N_last_fit={v['N_last']:.0f}")
print(f"  naive report-date routine-flow ratio wk08-01/wk07-25 = "
      f"{dedump_c[-1]/dedump_c[-2]:.3f}   (raw {obs_c[-1]/obs_c[-2]:.3f})")

# --------------------------------------------- (b) regularised deconvolution
print()
print("-" * 96)
print("(b) regularised (Tikhonov, 2nd-difference) non-negative deconvolution, DRC cases")
print("-" * 96)
q_c, _ = weekly_pmf(**SPEC_C, r=1.05)
npre = 6
nN = len(obs_c) + npre
A = np.zeros((len(obs_c), nN))
for t in range(len(obs_c)):
    for j in range(len(q_c)):
        idx = t - j + npre
        if 0 <= idx < nN:
            A[t, idx] = q_c[j]
D2 = np.zeros((nN - 2, nN))
for i in range(nN - 2):
    D2[i, i:i + 3] = [1, -2, 1]
for lam in (0.02, 0.05, 0.15):
    Aa = np.vstack([A / np.sqrt(np.maximum(obs_c, 1.0))[:, None], lam * D2 * np.mean(obs_c)])
    bb = np.concatenate([obs_c / np.sqrt(np.maximum(obs_c, 1.0)), np.zeros(nN - 2)])
    x, _ = nnls(Aa, bb)
    g = [x[i + 1] / x[i] if x[i] > 1e-6 else np.nan for i in range(npre, nN - 1)]
    print(f"  lambda={lam:.2f}  occurrence weekly growth (last 5): "
          + ", ".join(f"{v:.2f}" for v in g[-5:])
          + f"   N_last={x[-1]:.0f}")

# ------------------------------------------------------- (c) CFR consistency
print()
print("-" * 96)
print("(c) CFR consistency: pins the death PMF against the case PMF")
print("-" * 96)
cum = by_date[dt.date(2026, 8, 1)]
rec_08_01 = 708.0
cfr_resolved = cum["deaths"] / (cum["deaths"] + rec_08_01)
print(f"  resolved-outcome CFR at 2026-08-01 = {cum['deaths']:.0f}/"
      f"({cum['deaths']:.0f}+{rec_08_01:.0f}) = {cfr_resolved:.4f}   "
      f"(2026-07-25 value was 1405/(1405+571) = {1405/(1405+571):.4f})")
ratio4 = obs_d[-4:].sum() / obs_c[-4:].sum()
TAU = 9.0 / 7.0  # onset -> death ~9 d (WHO Ebola Response Team 2014, NEJM 371:1481-95)
# CFR_asc = CFR among ASCERTAINED cases.  Anchors, all in-repo:
#   * P_OBS = the delay-adjusted ascertained CFR estimated directly by the
#     dedicated permanent-undercount estimator for this same forecast date and
#     these same anchors (reasoning/2026-08-04_underreporting-full.md, signal
#     D1): 0.510, 90% 0.435-0.615.  This is the primary anchor.
#   * the resolved-outcome CFR is an UPPER bound: recoveries backfill more
#     slowly than deaths (two negative PCRs + discharge), depleting the
#     resolved denominator.
#   * CFR_true * rho_d/rho_c is a consistency read on the same quantity.
P_OBS, P_OBS_LO, P_OBS_HI = 0.510, 0.435, 0.615
CFR_TRUE_BENCH = 0.400          # pooled historical BDBV CFR 76/193, CDC (B3)
RHO_C, RHO_D = 0.583, 0.738     # forecasts/underreporting/2026-08-04_full.csv
print(f"  4-week pooled reported death:case ratio = {ratio4:.4f}")
print(f"  CFR_asc anchors: p_obs {P_OBS:.3f} [90% {P_OBS_LO:.3f}-{P_OBS_HI:.3f}] (D1, same-date "
      f"undercount run); CFR_true*rho_d/rho_c = {CFR_TRUE_BENCH*RHO_D/RHO_C:.3f}; "
      f"resolved-outcome upper bound {cfr_resolved:.3f}")
print(f"  required M_d/M_c = ratio / (CFR_asc * r^-tau), tau={TAU:.3f} wk:")
print(f"    {'r':>6} {'CFR=.435':>10} {'CFR=.510':>10} {'CFR=.615':>10} {'CFR=.701':>10}")
for r in (1.00, 1.08, 1.15):
    vals = [ratio4 / (c * r ** (-TAU)) for c in (P_OBS_LO, P_OBS, P_OBS_HI, cfr_resolved)]
    print(f"    {r:6.2f} " + " ".join(f"{v:10.3f}" for v in vals))
req = [ratio4 / (c * r ** (-TAU)) for c in (P_OBS_LO, cfr_resolved) for r in (1.00, 1.15)]
print(f"  => admissible M_d/M_c band ~ [{min(req):.2f}, {max(req):.2f}]")

print()
print("  achieved by the candidate specs:")
for r in (1.00, 1.05, 1.08, 1.15):
    qc, _ = weekly_pmf(**SPEC_C, r=r)
    qd, _ = weekly_pmf(**SPEC_D, r=r)
    Mc, Md = M_multiplier(qc, r), M_multiplier(qd, r)
    print(f"    r={r:.2f}: M_cases={Mc:.3f}  M_deaths={Md:.3f}  ratio={Md/Mc:.3f}"
          f"   -> implied CFR_asc = {ratio4/((Md/Mc)*r**(-TAU)):.3f}"
          f"   [{'IN' if min(req) <= Md/Mc <= max(req) else 'OUT of'} band]")

print()
print("  share of THIS week's report that is late (steady state, q_0/M):")
for r in (1.00, 1.05, 1.08, 1.15):
    qc, _ = weekly_pmf(**SPEC_C, r=r)
    qd, _ = weekly_pmf(**SPEC_D, r=r)
    Mc, Md = M_multiplier(qc, r), M_multiplier(qd, r)
    print(f"    r={r:.2f}: cases  own-week share {qc[0]/Mc:.3f} -> "
          f"{obs_c[-1]*qc[0]/Mc:.0f} of {obs_c[-1]:.0f} are current-cohort, "
          f"{obs_c[-1]*(1-qc[0]/Mc):.0f} are late reports of earlier weeks")
    print(f"          deaths own-week share {qd[0]/Md:.3f} -> "
          f"{obs_d[-1]*qd[0]/Md:.0f} of {obs_d[-1]:.0f} current-cohort")

print()
print("  implied TRUE current-week cohort  N_true = R_W / M / (1 - w_never):")
for r in (1.00, 1.05, 1.08, 1.15):
    qc, _ = weekly_pmf(**SPEC_C, r=r)
    qd, _ = weekly_pmf(**SPEC_D, r=r)
    Mc, Md = M_multiplier(qc, r), M_multiplier(qd, r)
    nc, nd = obs_c[-1]/Mc/RHO_C, obs_d[-1]/Md/RHO_D
    print(f"    r={r:.2f}: cases {nc:7.0f}    deaths {nd:7.0f}"
          f"    (ratio {nd/nc:.3f} vs CFR_true bench {CFR_TRUE_BENCH*r**(-TAU):.3f}"
          f", gap {100*abs(nd/nc/(CFR_TRUE_BENCH*r**(-TAU))-1):4.1f}%)")

# ------------------------------------------------------------- resulting PMFs
print()
print("-" * 96)
print("Resulting weekly delay PMFs at central parameters (r = 1.05)")
print("-" * 96)
for lbl, spec in (("cases", SPEC_C), ("deaths", SPEC_D)):
    q, C = weekly_pmf(**spec, r=1.05)
    print(f"  {lbl:7} q_j: " + " ".join(f"{v:.3f}" for v in q[:7])
          + f"   mean delay = {(1-spec['w2'])*spec['mu1'] + spec['w2']*spec['mu2']:.1f} d")
    print(f"  {'':7} C_j: " + " ".join(f"{v:.3f}" for v in C[:7]))
