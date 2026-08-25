#!/usr/bin/env python3
"""Calibration / validation for the 2026-08-25 reporting-delay (backfill) nowcast.

Cohort week: MMWR Sun 2026-08-16 .. Sat 2026-08-22.

Checks on the candidate delay PMFs, all driven by the in-repo report-date series
only:

  (a) CONVOLUTION FIT.  A smooth log-quadratic weekly occurrence curve
      N_w = exp(a + b w + c w^2) convolved with the candidate delay PMF is
      least-squares fitted to the observed MMWR weekly report-date totals over a
      moving window.  Recovers the recent occurrence growth rate r.
  (b) REGULARISED DECONVOLUTION.  Non-negative least squares with a
      second-difference Tikhonov penalty -- shape-free check on (a).
  (c) CFR CONSISTENCY.  In steady state with weekly growth r the reported
      death:case ratio is CFR_asc * r^(-tau) * M_d/M_c, with M = sum_j q_j r^-j
      and tau = (onset->death)/7 weeks.  Pins the death PMF against the case PMF.
  (d) SENSITIVITY of the published fractions to r, and to the 08-22 case-value
      completion (see below).

DATA NOTE SPECIFIC TO THIS RUN.  The anchor report (INSP SitRep N.100 dated
2026-08-22) was scraped without a usable CUMULATIVE CONFIRMED CASE value: both
numbers the scraper recovered (2642, 1200) are below the 08-21 case count of
5458 and are in fact the death and recovery counts (see
scripts/late_reporting_evidence_2026-08-25.py section 0).  The cohort week's
case total is therefore observed over SIX days (08-16..08-21 = 513, 85.5/day)
and completed to seven days at the week's OWN observed mean daily rate
(598).  Deaths are complete (2642 - 2325 = 317 over the full 7 days).  Every
case-side result below is reported for BOTH the completed 598 and the raw
6-day 513 so the effect of the completion is visible.

Method references (web, verified 2026-08-25):
  * Tariq A, Yan P, Bleichrodt A, Chowell G (2025) Viruses 17(12):1598,
    doi:10.3390/v17121598 (Nowcast-It), re-verified 2026-08-25 at
    https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/ : reverse-time-hazard
    estimation on a right-truncated reporting triangle, empirical conditional
    probability g_x-hat = n_+x / N_+x and adjustment
    i_t-hat = N(t;C) / prod_{u=C-t+1}^{C} [1 - g_u-hat]; a "variable reporting
    delay window, defined as 'm'" over "the most recent reporting periods
    (assuming relatively stable reporting delay patterns in the most recent
    reporting time periods)".  Windows tried in that paper: "7, 9, and 11 weeks,
    and 3, 6, and 8 weeks"; for the 3 March 2019 DRC-Ebola data m = 7 was
    selected (MAE 1.66, MSE 15.13).  Hence the 7/9/12-week fit windows below.
  * baselinenowcast / epinowcast, https://www.epinowcast.org/posts/
    2025-08-17-baselinenowcast/ (re-verified 2026-08-25): chain-ladder delay
    estimation from a triangle whose "rows are 'reference times', e.g. symptom
    onset date or date of hospital admissions and columns are reporting delays",
    where "the cases from the most recent time will be incomplete because cases
    reported with longer delays have yet to be observed".
  * Charniga K, Park SW, Akhmetzhanov AR, Cori A, Dushoff J, Funk S, Gostic KM,
    Linton NM, Lison A, Overton CE, Pulliam JRC, Ward T, Cauchemez S, Abbott S
    (2024) "Best practices for estimating and reporting epidemiological delay
    distributions of infectious diseases using public health surveillance and
    healthcare data", arXiv:2405.08841 -- NEW this run, verified 2026-08-25 at
    https://arxiv.org/abs/2405.08841 .  Names the three biases that apply
    directly here: censoring, right truncation ("delays are often right
    truncated when being estimated in real time (not all events that have
    occurred have been observed yet)") and dynamical/temporal bias ("during a
    rapidly growing or declining outbreak, [leading to] overrepresentation or
    underrepresentation, respectively, of recently infected cases in the data").
    The DECLINING-outbreak half of that last clause is the relevant one this
    week and is why r < 1 is carried explicitly through the PMF.
  * Tang J, Rumack A, Wilder B, Rosenfeld R (2025) PLoS Comput Biol
    21(11):e1013709, doi:10.1371/journal.pcbi.1013709 -- Delphi Revision
    Forecast; target revision lag L = 14 d for CONFIRMED CASE streams vs
    45-60 d for slower claims streams.  Support for a fast 1-2 week catch-up
    plus a thinner long tail.
  * Hoehle M, an der Heiden M (2014) Biometrics 70(4):993-1002,
    doi:10.1111/biom.12194 -- Bayesian nowcasting under right truncation.
  * McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020) PLoS Comput Biol
    16(4):e1007735, doi:10.1371/journal.pcbi.1007735 -- delay-probability vector
    beta_d over a reporting triangle (the structure adopted here).
  * Guenther F et al. (2021) Biometrical Journal 63(3):490-502,
    doi:10.1002/bimj.202000112.

Delay-magnitude literature (DRC EVD), verified 2026-08-25 via Europe PMC:
  * Akhmetzhanov AR, Lee H, Jung SM, Kayano T, Yuan B, Nishiura H (2019)
    Epidemics 27:123-131, doi:10.1016/j.epidem.2019.05.002 (PMID 31080016):
    "The mean reporting delay was estimated at 11.6 days (95% CI: 11.3, 11.9)
    and the standard deviation was estimated to have changed from 26 November
    2019 from 8.5-6.0 days."
  * Tariq A, Roosa K, Mizumoto K, Chowell G (2019) Epidemics 26:128-133,
    doi:10.1016/j.epidem.2019.01.003 (PMID 30880169): "The average reporting
    delay exhibited 81.1% decline from a mean of 17.4 weeks (95% CI 13-24.1) in
    May, 2018 to 3.3 weeks (95% CI 2.7-4.2) in September, 2018"; the run's
    carried figure of 1.7 wk (= 11.9 d) for the last 4 epidemic weeks.
  * Mizumoto K, Tariq A, Roosa K, Kong J, Yan P, Chowell G (2019) Euro Surveill
    24(42):1900588, doi:10.2807/1560-7917.ES.2019.24.42.1900588: decline "from
    an average of 25.7 (CI: 17.4-36.04) days in February 2019 to 11.02
    (CI: 10.28-11.8) days in September 2019".
  * WHO Ebola Response Team (2014) NEJM 371:1481-95, doi:10.1056/NEJMoa1411100:
    onset -> death approximately 9 d (tau below).

Three mature-response DRC EVD benchmarks agree at 11.0 / 11.6 / 11.9 d -- all
from WEEKLY WHO sitreps, whereas INSP publishes DAILY, so the applicable mean
is somewhat shorter.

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
UNDERREP = ROOT / "forecasts/underreporting"

CURRENT_WEEK_ENDING = dt.date(2026, 8, 22)
BAD_DATES = {dt.date(2026, 8, 6)}
REPAIR = {                       # see the evidence script, section 0
    dt.date(2026, 8, 12): "dr", dt.date(2026, 8, 13): "dr",
    dt.date(2026, 8, 14): "dr", dt.date(2026, 8, 18): "dr",
    dt.date(2026, 8, 21): "cdr", dt.date(2026, 8, 22): "dc",
}

rows = []
with DRC.open() as fh:
    for r in csv.DictReader(fh):
        d = dt.date.fromisoformat(r["date"])
        if d in BAD_DATES:
            continue
        c = float(r["national_cumulative_confirmed_cases"] or "nan")
        k = float(r["national_cumulative_confirmed_deaths"] or "nan")
        v = float(r["national_cumulative_recovered_cases"] or "nan")
        rep = REPAIR.get(d)
        if rep == "dr":
            k, v = v, float("nan")
        elif rep == "cdr":
            c, k, v = v, c, float("nan")
        elif rep == "dc":
            k, c = c, float("nan")
        rows.append({"date": d, "cases": c, "deaths": k, "rec": v})
rows.sort(key=lambda r: r["date"])
by_date = {r["date"]: r for r in rows}

WEEK_ENDS = [dt.date(2026, 5, 23) + dt.timedelta(days=7 * i) for i in range(14)]
assert WEEK_ENDS[-1] == CURRENT_WEEK_ENDING


def last_obs(d, key):
    """(value, date) of the latest non-missing observation at or before d."""
    cand = [r for r in rows if r["date"] <= d and not np.isnan(r[key])]
    return cand[-1][key], cand[-1]["date"]


def weekly_totals(key, complete_last=True):
    """Per-week report-date totals.  A week whose closing value is missing is
    completed to 7 days at that week's own observed mean daily rate."""
    out, notes = [], []
    for w in WEEK_ENDS:
        p = w - dt.timedelta(days=7)
        v2, d2 = last_obs(w, key)
        v1, d1 = last_obs(p, key)
        span = (d2 - d1).days
        tot = v2 - v1
        if span != 7 and complete_last:
            tot = tot * 7.0 / span
            notes.append((w, span, v2 - v1, tot))
        out.append(tot)
    return np.array(out), notes


obs_c, note_c = weekly_totals("cases")
obs_d, note_d = weekly_totals("deaths")
obs_c_raw, _ = weekly_totals("cases", complete_last=False)

print("=" * 104)
print("Weekly report-date totals (MMWR Sun-Sat); the current week's CASE total is completed")
print("from 6 observed days because SitRep N.100 (08-22) carries no usable case value")
print("=" * 104)
for w, span, raw, comp in note_c:
    print(f"  case completion: week ending {w}: {raw:.0f} over {span} days "
          f"({raw/span:.1f}/day) -> 7-day total {comp:.1f}")
for w, span, raw, comp in note_d:
    print(f"  death completion: week ending {w}: {raw:.0f} over {span} days -> {comp:.1f}")
if not note_d:
    print("  death completion: none needed (full 7-day span)")

# Batch dumps from scripts/late_reporting_evidence_2026-08-25.py (per-day
# increment >= 2.5x the trailing 7-observation median), July onward:
#   cases : 2026-07-22 +306                            -> week ending 07-25
#   deaths: 2026-06-30 +25, 07-06 +40, 07-22 +202,
#           08-09 +59                                  -> weeks 07-04, 07-11, 07-25, 08-15
# NOTHING was detected in the current week for either metric.
DUMP_C = {dt.date(2026, 7, 25): 306.0}
DUMP_D = {dt.date(2026, 7, 4): 25.0, dt.date(2026, 7, 11): 40.0,
          dt.date(2026, 7, 25): 202.0, dt.date(2026, 8, 15): 59.0}
dedump_c = np.array([obs_c[i] - DUMP_C.get(w, 0.0) for i, w in enumerate(WEEK_ENDS)])
dedump_d = np.array([obs_d[i] - DUMP_D.get(w, 0.0) for i, w in enumerate(WEEK_ENDS)])

print()
print(f"{'week_ending':12} {'cases':>8} {'dedump':>7} {'deaths':>7} {'dedump':>7} {'d/c':>6}")
for i, w in enumerate(WEEK_ENDS):
    print(f"{w} {obs_c[i]:8.0f} {dedump_c[i]:7.0f} {obs_d[i]:7.0f} {dedump_d[i]:7.0f} "
          f"{obs_d[i]/obs_c[i]:6.3f}")
print(f"  4-week pooled d:c on COMPLETED case totals = "
      f"{obs_d[-4:].sum():.0f}/{obs_c[-4:].sum():.0f} = {obs_d[-4:].sum()/obs_c[-4:].sum():.4f}"
      f"   (previous 4 weeks: {obs_d[-5:-1].sum()/obs_c[-5:-1].sum():.4f})")
print(f"  identifiable batch share, 4 weeks to {CURRENT_WEEK_ENDING}: "
      f"cases {sum(DUMP_C.get(w,0.) for w in WEEK_ENDS[-4:]):.0f}/{obs_c[-4:].sum():.0f} = "
      f"{100*sum(DUMP_C.get(w,0.) for w in WEEK_ENDS[-4:])/obs_c[-4:].sum():.1f}%; "
      f"deaths {sum(DUMP_D.get(w,0.) for w in WEEK_ENDS[-4:]):.0f}/{obs_d[-4:].sum():.0f} = "
      f"{100*sum(DUMP_D.get(w,0.) for w in WEEK_ENDS[-4:])/obs_d[-4:].sum():.1f}%")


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


# Candidate central specifications for 2026-08-25 (see the reasoning file, sec.4)
SPEC_C = dict(mu1=7.2, cv1=0.65, mu2=23.5, cv2=0.50, w2=0.165, lag=1.25)
SPEC_D = dict(mu1=5.0, cv1=0.70, mu2=20.5, cv2=0.55, w2=0.42, lag=1.25)
# The 2026-08-18 specs, for a like-for-like comparison
PREV_C = dict(mu1=7.3, cv1=0.65, mu2=24.0, cv2=0.50, w2=0.175, lag=1.25)
PREV_D = dict(mu1=5.0, cv1=0.70, mu2=21.0, cv2=0.55, w2=0.45, lag=1.25)


# ------------------------------------------------------- (a) convolution fits
def conv_fit(obs_all, spec, fast_only, label, nwin, npre=8, verbose=True):
    obs = obs_all[-nwin:]
    wks = WEEK_ENDS[-nwin:]
    nW = len(obs)
    r_pmf = 1.02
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
        print("-" * 104)
        print(f"(a) convolution fit -- {label}  (window = last {nwin} weeks)")
        print("-" * 104)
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
    fits[("cases_full", nwin)] = conv_fit(obs_c, SPEC_C, False,
                                          "DRC cases, FULL series + full PMF", nwin)
    fits[("cases_dedump", nwin)] = conv_fit(dedump_c, SPEC_C, True,
                                            "DRC cases, DE-DUMPED + fast component only", nwin)
fits[("deaths", 9)] = conv_fit(obs_d, SPEC_D, False, "DRC deaths, FULL series + full PMF", 9)
fits[("deaths_dd", 9)] = conv_fit(dedump_d, SPEC_D, False,
                                  "DRC deaths, DE-DUMPED + full PMF", 9)
fits[("cases_raw6d", 9)] = conv_fit(obs_c_raw, SPEC_C, False,
                                    "DRC cases, RAW 6-day last week (no completion)", 9,
                                    verbose=False)

print()
print("Growth summary (terminal weekly occurrence growth r):")
for k, v in fits.items():
    print(f"  {k[0]:14} window={k[1]:2d}  r_last={v['r_recent']:.3f}  "
          f"N_last_fit={v['N_last']:.0f}  resid_last={v['resid_last']:+.0f}")
print(f"  naive per-day report-flow ratio wk08-22/wk08-15: "
      f"cases {obs_c[-1]/obs_c[-2]:.3f} (de-dumped {dedump_c[-1]/dedump_c[-2]:.3f}), "
      f"deaths {obs_d[-1]/obs_d[-2]:.3f} (de-dumped {dedump_d[-1]/dedump_d[-2]:.3f})")
print(f"  2-week block ratio (08-09..08-22 vs 07-26..08-08): "
      f"cases {(obs_c[-1]+obs_c[-2])/(obs_c[-3]+obs_c[-4]):.3f} "
      f"-> {((obs_c[-1]+obs_c[-2])/(obs_c[-3]+obs_c[-4]))**0.5:.3f}/wk, "
      f"deaths {(obs_d[-1]+obs_d[-2])/(obs_d[-3]+obs_d[-4]):.3f} "
      f"-> {((obs_d[-1]+obs_d[-2])/(obs_d[-3]+obs_d[-4]))**0.5:.3f}/wk")
print(f"  de-dumped 2-week block ratio: "
      f"cases {((dedump_c[-1]+dedump_c[-2])/(dedump_c[-3]+dedump_c[-4]))**0.5:.3f}/wk, "
      f"deaths {((dedump_d[-1]+dedump_d[-2])/(dedump_d[-3]+dedump_d[-4]))**0.5:.3f}/wk")

# log-linear regression on per-day rates over the last 21 / 28 observed days
print("  log-linear regression on DAILY per-day increments (robust to weekly lumpiness):")
for key, lbl in (("cases", "cases"), ("deaths", "deaths")):
    ds = [r["date"] for r in rows if not np.isnan(r[key])]
    vals = []
    for i in range(1, len(ds)):
        g = (ds[i] - ds[i - 1]).days
        vals.append((ds[i], (by_date[ds[i]][key] - by_date[ds[i - 1]][key]) / g))
    for ndays in (21, 28, 35):
        sub = [(d, v) for d, v in vals if (CURRENT_WEEK_ENDING - d).days < ndays and v > 0]
        x = np.array([(d - CURRENT_WEEK_ENDING).days for d, v in sub], float)
        y = np.log([v for d, v in sub])
        b1 = np.polyfit(x, y, 1)[0]
        print(f"    {lbl:6} last {ndays:2d} d (n={len(sub):2d}): "
              f"{np.exp(7*b1):.3f} per week")

# --------------------------------------------- (b) regularised deconvolution
print()
print("-" * 104)
print("(b) regularised (Tikhonov, 2nd-difference) non-negative deconvolution")
print("-" * 104)
for lbl, obs, spec in (("cases", obs_c, SPEC_C), ("deaths", obs_d, SPEC_D),
                       ("cases_dd", dedump_c, SPEC_C), ("deaths_dd", dedump_d, SPEC_D)):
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
        print(f"  {lbl:9} lambda={lam:.3f}  occurrence weekly growth (last 5): "
              + ", ".join(f"{v:.2f}" for v in g[-5:]) + f"   N_last={x[-1]:.0f}")

# ------------------------------------------------------- (c) CFR consistency
print()
print("-" * 104)
print("(c) CFR consistency: pins the death PMF against the case PMF")
print("-" * 104)


def load_underrep():
    for p in sorted(UNDERREP.glob("*_full*.csv"), reverse=True):
        stem = p.name.split("_")[0]
        if stem > "2026-08-25":
            continue
        out = {}
        with p.open() as fh:
            for r in csv.DictReader(fh):
                out[(r["country"], r["metric"], r["quantity"])] = r
        return p, stem, out
    raise SystemExit("no undercount file")


UP, UDATE, U = load_underrep()
RHO_C = float(U[("DRC", "cases", "reporting_rate")]["median"])
RHO_D = float(U[("DRC", "deaths", "reporting_rate")]["median"])
print(f"  permanent-undercount inputs from {UP.relative_to(ROOT)} "
      f"(forecast_date {UDATE}, anchor {U[('DRC','cases','reporting_rate')]['anchor_date']})"
      + ("   [STALE by one run -- no 2026-08-25 file exists yet]" if UDATE != "2026-08-25" else ""))
print(f"    rho_c = {RHO_C:.3f}, rho_d = {RHO_D:.3f}")

k22, _ = last_obs(dt.date(2026, 8, 22), "deaths")
v22, _ = last_obs(dt.date(2026, 8, 22), "rec")
cfr_res = k22 / (k22 + v22)
print(f"  resolved-outcome CFR at 2026-08-22 = {k22:.0f}/({k22:.0f}+{v22:.0f}) = {cfr_res:.4f}"
      f"   (08-15: {2325/(2325+1040):.4f}; 08-08: {1916/(1916+828):.4f})")
ratio4 = obs_d[-4:].sum() / obs_c[-4:].sum()
TAU = 9.0 / 7.0                 # onset -> death ~9 d, WHO Ebola Response Team 2014
P_OBS, P_OBS_LO, P_OBS_HI = 0.515, 0.425, 0.605     # delay-adj. CFR among ASCERTAINED cases
CFR_TRUE_BENCH = 0.400                              # pooled historical BDBV CFR
print(f"  4-week pooled reported death:case ratio = {ratio4:.4f}")
print(f"  CFR_asc anchors: p_obs {P_OBS:.3f} [{P_OBS_LO:.3f}-{P_OBS_HI:.3f}]; "
      f"bench*rho_d/rho_c = {CFR_TRUE_BENCH*RHO_D/RHO_C:.3f}; resolved upper bound {cfr_res:.3f}")
req = [ratio4 / (c * r ** (-TAU)) for c in (P_OBS_LO, cfr_res) for r in (0.80, 1.15)]
print(f"  admissible M_d/M_c band over CFR_asc in [{P_OBS_LO:.3f},{cfr_res:.3f}] and "
      f"r in [0.80,1.15]: [{min(req):.2f}, {max(req):.2f}]")
print()
print("  achieved by the candidate specs:")
for r in (0.85, 0.90, 0.95, 1.00, 1.05, 1.10):
    qc, _ = weekly_pmf(**SPEC_C, r=r)
    qd, _ = weekly_pmf(**SPEC_D, r=r)
    Mc, Md = M_multiplier(qc, r), M_multiplier(qd, r)
    print(f"    r={r:.2f}: M_c={Mc:.3f} M_d={Md:.3f} ratio={Md/Mc:.3f}"
          f"  -> implied CFR_asc = {ratio4/((Md/Mc)*r**(-TAU)):.3f}"
          f"  [{'IN' if min(req) <= Md/Mc <= max(req) else 'OUT'}]")


def triangulate(flow_c, flow_d, label):
    best = None
    for r in np.arange(0.80, 1.26, 0.01):
        qc, _ = weekly_pmf(**SPEC_C, r=float(r))
        qd, _ = weekly_pmf(**SPEC_D, r=float(r))
        Mc, Md = M_multiplier(qc, float(r)), M_multiplier(qd, float(r))
        nc, nd = flow_c / Mc / RHO_C, flow_d / Md / RHO_D
        gap = abs(nd / nc / (CFR_TRUE_BENCH * r ** (-TAU)) - 1)
        if best is None or gap < best[1]:
            best = (float(r), gap)
    print(f"  => CFR-triangulation optimum, {label}: r = {best[0]:.2f} (gap {100*best[1]:.2f}%)")
    return best


print()
triangulate(obs_c[-1], obs_d[-1], "current week, completed case total")
triangulate(obs_c_raw[-1] * 7 / 6, obs_d[-1], "current week, 6-day rate x7 (identical check)")
triangulate(obs_c[-4:].sum(), obs_d[-4:].sum(), "4-week pooled")
triangulate(dedump_c[-1], dedump_d[-1], "current week, de-dumped")
print("  NOTE: at r = 1 exactly, M_c = M_d = 1 and the check collapses to the PMF-INDEPENDENT")
print(f"        identity (reported d/c)*(rho_c/rho_d)/p_bench - 1 = "
      f"{100*((obs_d[-1]/obs_c[-1])*(RHO_C/RHO_D)/CFR_TRUE_BENCH - 1):.1f}% (current week) / "
      f"{100*(ratio4*(RHO_C/RHO_D)/CFR_TRUE_BENCH - 1):.1f}% (4-week pooled).")

print()
print("  own-week share of THIS week's report (q_0/M):")
for r in (0.90, 0.95, 1.00, 1.05):
    qc, _ = weekly_pmf(**SPEC_C, r=r)
    qd, _ = weekly_pmf(**SPEC_D, r=r)
    Mc, Md = M_multiplier(qc, r), M_multiplier(qd, r)
    print(f"    r={r:.2f}: cases {qc[0]/Mc:.3f} -> {obs_c[-1]*qc[0]/Mc:.0f} of {obs_c[-1]:.0f} "
          f"are current-cohort; deaths {qd[0]/Md:.3f} -> {obs_d[-1]*qd[0]/Md:.0f} of {obs_d[-1]:.0f}")

# ------------------------------------------------------------- (d) sensitivity
print()
print("-" * 104)
print("(d) Sensitivity of the PUBLISHED FRACTIONS to r (central parameters, no w_never factor)")
print("-" * 104)
print(f"  {'r':>5} {'C0_cases':>9} {'C1_cases':>9} {'C0_deaths':>10} {'C1_deaths':>10} "
      f"{'M_c':>6} {'M_d':>6} {'N_true_c':>9} {'N_true_d':>9}")
for r in (0.85, 0.90, 0.95, 1.00, 1.05):
    qc, Cc = weekly_pmf(**SPEC_C, r=r)
    qd, Cd = weekly_pmf(**SPEC_D, r=r)
    Mc, Md = M_multiplier(qc, r), M_multiplier(qd, r)
    print(f"  {r:5.2f} {Cc[0]:9.3f} {Cc[1]:9.3f} {Cd[0]:10.3f} {Cd[1]:10.3f} "
          f"{Mc:6.3f} {Md:6.3f} {obs_c[-1]/Mc/RHO_C:9.0f} {obs_d[-1]/Md/RHO_D:9.0f}")

print()
print("  effect of the 08-22 case completion on the case-side C_k (r = 0.95):")
qc, Cc = weekly_pmf(**SPEC_C, r=0.95)
Mc = M_multiplier(qc, 0.95)
print(f"    C_0..C_4 (identical either way -- the completion changes only the COUNT scale): "
      + ", ".join(f"{v:.3f}" for v in Cc[:5]))
print(f"    N_true from completed 598: {obs_c[-1]/Mc/RHO_C:.0f};  "
      f"from raw 6-day 513: {obs_c_raw[-1]/Mc/RHO_C:.0f}  "
      f"(a {100*(obs_c[-1]/obs_c_raw[-1]-1):.0f}% level difference, no shape effect)")

print()
print("-" * 104)
print("Resulting weekly delay PMFs at central parameters, this run vs the 2026-08-18 run")
print("-" * 104)
for lbl, spec, prev in (("cases", SPEC_C, PREV_C), ("deaths", SPEC_D, PREV_D)):
    for tag, s in (("2026-08-25", spec), ("2026-08-18", prev)):
        q, C = weekly_pmf(**s, r=0.95 if tag == "2026-08-25" else 1.00)
        md = (1 - s["w2"]) * s["mu1"] + s["w2"] * s["mu2"]
        print(f"  {lbl:7} {tag}  q_j: " + " ".join(f"{v:.3f}" for v in q[:7])
              + f"   mean delay = {md:.1f} d")
        print(f"  {'':7} {'':10}  C_j: " + " ".join(f"{v:.3f}" for v in C[:7]))
