#!/usr/bin/env python3
"""
Delay-adjusted (deconvolved) CFR among *ascertained* cases, DRC 2026 Bundibugyo outbreak.

Input  : data/processed/DRC_numerical_data_daily.csv  (INSP RDC national SitRep mirror)
Output : p_obs = CFR that the ascertained-case ledger implies once the
         case->outcome reporting delay is deconvolved.  Compared later against the
         historical Bundibugyo-virus benchmark p_bench to back out case ascertainment.

Method M1  Nishiura H. et al. (2009) PLoS ONE 4(8):e6852, delay-adjusted CFR, in the
           form implemented by the Epiverse-TRACE `cfr` package:
               u_t   = sum_i sum_j c_{i-j} f_j / sum_i c_i
               cCFR  = (D_t / C_t) / u_t
           https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html
Delays B1  WHO Ebola Response Team, NEJM 2014;371:1481-95, Table 2:
               onset -> hospitalisation   5.0 +/- 4.7 d
               hospitalisation -> death   4.2 +/- 6.4 d
               hospitalisation -> discharge 11.8 +/- 6.1 d
               onset -> death             7.5 +/- 6.8 d
           https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/

No outbreak figure in this script comes from anywhere but the repository CSV.
"""

import csv
import datetime as dt
import os

import numpy as np
from scipy.optimize import minimize_scalar, minimize
from scipy.stats import gamma as gamma_dist

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
ANCHOR = dt.date(2026, 8, 2)


# ----------------------------------------------------------------------------- data
def load_drc():
    """Daily grid of cumulative confirmed cases / deaths / recoveries up to ANCHOR.

    SitRep days are missing for 8 dates in the series; cumulative columns are
    linearly interpolated across the gaps and then forced monotone non-decreasing.
    """
    rows = []
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if not r.get("date"):
                continue
            d = dt.date.fromisoformat(r["date"])
            if d > ANCHOR:
                continue
            rows.append(
                (
                    d,
                    float(r["national_cumulative_confirmed_cases"]),
                    float(r["national_cumulative_confirmed_deaths"]),
                    float(r["national_cumulative_recovered_cases"] or "nan"),
                )
            )
    rows.sort()
    d0, d1 = rows[0][0], rows[-1][0]
    grid = [d0 + dt.timedelta(days=i) for i in range((d1 - d0).days + 1)]
    xs = np.array([(r[0] - d0).days for r in rows], float)
    gx = np.array([(g - d0).days for g in grid], float)

    out = {}
    for k, idx in (("C", 1), ("D", 2), ("R", 3)):
        ys = np.array([r[idx] for r in rows], float)
        m = ~np.isnan(ys)
        v = np.interp(gx, xs[m], ys[m])
        out[k] = np.maximum.accumulate(v)          # enforce monotone cumulative
    out["dates"] = grid
    return out


def incidence(cum):
    inc = np.diff(cum, prepend=0.0)
    return np.clip(inc, 0.0, None)


# ------------------------------------------------------------------- delay machinery
def disc_gamma(mean, sd, n=90):
    """Discretised gamma pmf on 0..n-1 days (difference of the cdf)."""
    k = (mean / sd) ** 2
    theta = sd**2 / mean
    e = gamma_dist.cdf(np.arange(n + 1), a=k, scale=theta)
    p = np.diff(e)
    return p / p.sum()


def u_factor(inc, f):
    """Nishiura u_T: expected share of cases whose outcome is already resolved."""
    conv = np.convolve(inc, f)[: len(inc)]
    return conv.sum() / inc.sum()


def nishiura_cfr(C, D, inc, f):
    return (D / C) / u_factor(inc, f)


def ls_death_fit(inc, dinc, f):
    """Least-squares theta in  d_t ~ theta * (c * f)_t ."""
    exp = np.convolve(inc, f)[: len(inc)]
    num, den = float(exp @ dinc), float(exp @ exp)
    return num / den


def joint_poisson_mle(inc, dinc, rinc, fd, fr):
    """Poisson MLE of (theta, kappa):
         d_t ~ Pois( theta       * (c * f_death)_t )
         r_t ~ Pois( kappa*(1-theta) * (c * f_disch)_t )
       kappa is a nuisance = completeness of the *recovery* column, which in this
       ledger is visibly incomplete and would otherwise bias theta upward.
    """
    ed = np.convolve(inc, fd)[: len(inc)]
    er = np.convolve(inc, fr)[: len(inc)]

    def nll(p):
        th, ka = p
        if not (1e-4 < th < 0.999 and 1e-3 < ka < 1.5):
            return 1e12
        md = np.clip(th * ed, 1e-9, None)
        mr = np.clip(ka * (1 - th) * er, 1e-9, None)
        return float(np.sum(md - dinc * np.log(md)) + np.sum(mr - rinc * np.log(mr)))

    best = None
    for th0 in (0.35, 0.5, 0.65):
        for ka0 in (0.4, 0.7, 1.0):
            r = minimize(nll, [th0, ka0], method="Nelder-Mead",
                         options={"xatol": 1e-6, "fatol": 1e-6, "maxiter": 4000})
            if best is None or r.fun < best.fun:
                best = r
    return float(best.x[0]), float(best.x[1])


# --------------------------------------------------------------------------- runner
def main():
    d = load_drc()
    C, D, R = d["C"][-1], d["D"][-1], d["R"][-1]
    inc, dinc, rinc = incidence(d["C"]), incidence(d["D"]), incidence(d["R"])

    print(f"anchor {d['dates'][-1]}  C={C:.0f}  D={D:.0f}  R={R:.0f}")
    print(f"  crude CFR            D/C          = {D / C:.4f}")
    print(f"  outcome-resolved share (D+R)/C    = {(D + R) / C:.4f}")
    print(f"  naive resolved CFR   D/(D+R)      = {D / (D + R):.4f}")
    print()

    # central delay set: confirmation(~admission) -> outcome, WHO ERT 2014 (B1)
    f_death = disc_gamma(4.2, 6.4)
    f_disch = disc_gamma(11.8, 6.1)
    uT = u_factor(inc, f_death)

    res = {}
    res["nishiura_central"] = nishiura_cfr(C, D, inc, f_death)
    res["ls_deaths_only"] = ls_death_fit(inc, dinc, f_death)
    th, ka = joint_poisson_mle(inc, dinc, rinc, f_death, f_disch)
    res["joint_poisson_mle"] = th

    # joint least squares on deaths + recoveries with no completeness nuisance
    ed = np.convolve(inc, f_death)[: len(inc)]
    er = np.convolve(inc, f_disch)[: len(inc)]

    def sse(t):
        return float(np.sum((dinc - t * ed) ** 2) + np.sum((rinc - (1 - t) * er) ** 2))

    res["joint_ls_no_kappa"] = float(minimize_scalar(sse, bounds=(0.01, 0.99),
                                                     method="bounded").x)

    # delay sensitivity
    for label, (md, sdd) in {
        "faster_conf_to_outcome_2.5/4.0": (2.5, 4.0),
        "onset_basis_7.5/6.8": (7.5, 6.8),
        "slow_9.0/5.0": (9.0, 5.0),
        "hosp_death_4.2/6.4_central": (4.2, 6.4),
    }.items():
        res["nishiura_" + label] = nishiura_cfr(C, D, inc, disc_gamma(md, sdd))

    # post-mortem-confirmation mixture: a share phi of confirmations happen at or
    # after death (community deaths swabbed post mortem), so for those the
    # confirmation->death delay is ~0 and the ledger resolves them immediately.
    for phi in (0.2, 0.35, 0.5):
        f0 = np.zeros_like(f_death)
        f0[0] = 1.0
        fm = phi * f0 + (1 - phi) * f_death
        res[f"nishiura_postmortem_phi{phi}"] = nishiura_cfr(C, D, inc, fm)

    print(f"  Nishiura u_T (central delays)     = {uT:.4f}")
    print(f"  recovery-column completeness kappa_hat = {ka:.3f}")
    print()
    for k in sorted(res):
        print(f"  {k:38s} {res[k]:.4f}")

    vals = np.array(list(res.values()))
    print()
    print(f"  spread across estimators: min {vals.min():.3f}  "
          f"median {np.median(vals):.3f}  max {vals.max():.3f}")

    # incremental (recent) apparent CFR from the raw reported ledger
    print()
    for lag in (7, 14, 21):
        i = -1 - lag
        print(f"  last {lag:2d}d reported: dC={d['C'][-1] - d['C'][i]:7.0f} "
              f"dD={d['D'][-1] - d['D'][i]:7.0f} "
              f"incremental CFR={(d['D'][-1] - d['D'][i]) / (d['C'][-1] - d['C'][i]):.3f}")


if __name__ == "__main__":
    main()
