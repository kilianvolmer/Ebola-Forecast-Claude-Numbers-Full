#!/usr/bin/env python3
"""
Delay-adjusted (deconvolved) CFR among *ascertained* cases + ascertainment diagnostics,
DRC 2026 Bundibugyo outbreak.  forecast_date 2026-08-18, anchor 2026-08-15.

Input  : data/processed/DRC_numerical_data_daily.csv  (INSP RDC national SitRep mirror,
         via INRB-UMIE/BDBV2026-Data; see DRC_numerical_data_daily_metadata.json)
Output : p_obs = CFR that the ascertained-case ledger implies once the case->outcome
         reporting delay is deconvolved, compared later against the historical
         Bundibugyo-virus benchmark p_bench to back out case ascertainment.

Method M1  Nishiura H. et al. (2009) PLoS ONE 4(8):e6852 delay-adjusted CFR, in the form
           implemented by the Epiverse-TRACE `cfr` package:
               u_t  = sum_i sum_j c_{i-j} f_j / sum_i c_i ;  cCFR = (D_t/C_t) / u_t
           https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html
Method M2  Russell T.W. et al. (2020) BMC Medicine, "Reconstructing the early global
           dynamics of under-ascertained COVID-19 cases and infections":
           ascertainment ~ baseline CFR / delay-adjusted CFR.
           https://pmc.ncbi.nlm.nih.gov/articles/PMC7577796/
Delays B1  WHO Ebola Response Team, NEJM 2014;371:1481-95, Table 2 (onset->hosp 5.0+/-4.7 d;
           hosp->death 4.2+/-6.4 d; hosp->discharge 11.8+/-6.1 d)
           https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/

DATA NOTES (both repairs are made HERE, from the repository's own metadata):

 (a) 2026-08-06 row (5 / 53 / 3 / 4 / 2) is a SitRep-grid parse artefact (n=84 fallback,
     see metadata `insp_gap_fallbacks`): new-in-24h style numbers, not cumulatives; it
     breaks monotonicity by ~3900.  Rows whose cumulative confirmed cases fall below the
     running maximum by more than 5% are dropped and the gap linearly interpolated.

 (b) NEW THIS RUN -- 2026-08-12 / 08-13 / 08-14 have the DEATHS and RECOVERED columns
     TRANSPOSED.  The combined CSV reads
         08-12: C=4665  D=634   R=2184
         08-13: C=4727  D=749   R=2214
         08-14: C=4843  D=777   R=2272
     against the GitHub-mirror row 08-11 (C=4566 D=2128 R=918) and the SitRep n93 row
     08-15 (C=4945 D=2325 R=1040).  The labelled "recovered" series 2184/2214/2272 is the
     unique monotone interpolant of the deaths series 2128 -> 2325, while the labelled
     "deaths" series 634/749/777 is impossible as cumulative deaths (it would require a
     drop of 1494 from 08-11).  The 634/749/777 values instead sit squarely in the range
     of `national_suspected_cases_in_isolation` (595 on 08-08, 704, 716, 570 on 08-11),
     i.e. the n90/n91/n92 grid scrape mapped a prevalence indicator into the deaths slot.
     These three rows therefore have D and R swapped; R is treated as MISSING (the true
     recovered values for those dates are not recoverable) and interpolated between the
     08-11 and 08-15 anchors.

No outbreak figure in this script comes from anywhere but the repository CSV/metadata.
"""

import csv
import datetime as dt
import os

import numpy as np
from scipy.optimize import minimize, minimize_scalar
from scipy.stats import gamma as gamma_dist

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
ANCHOR = dt.date(2026, 8, 15)

# Rows where the SitRep grid scrape transposed the deaths and recovered columns.
SWAPPED_DR = {dt.date(2026, 8, 12), dt.date(2026, 8, 13), dt.date(2026, 8, 14)}


# ----------------------------------------------------------------------------- data
def load_drc(verbose=True):
    raw = []
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if not r.get("date"):
                continue
            d = dt.date.fromisoformat(r["date"])
            if d > ANCHOR:
                continue
            c = r["national_cumulative_confirmed_cases"]
            if not c:
                continue
            D = float(r["national_cumulative_confirmed_deaths"] or "nan")
            R = float(r["national_cumulative_recovered_cases"] or "nan")
            if d in SWAPPED_DR:
                # repair (b): the "recovered" slot holds the true cumulative deaths;
                # the "deaths" slot holds a prevalence indicator -> recovered is lost.
                D, R = R, float("nan")
                if verbose:
                    print(f"  [data] repaired transposed D/R columns for {d}: D={D:.0f}, R -> NaN")
            raw.append((d, float(c), D, R))
    raw.sort()

    rows, run_max, dropped = [], 0.0, []
    for rec in raw:
        if rec[1] < 0.95 * run_max:              # parse artefact, not a real revision
            dropped.append(rec)
            continue
        run_max = max(run_max, rec[1])
        rows.append(rec)
    if verbose and dropped:
        for rec in dropped:
            print(f"  [data] dropped non-monotone parse artefact row {rec[0]} "
                  f"C={rec[1]:.0f} D={rec[2]:.0f}")

    d0, d1 = rows[0][0], rows[-1][0]
    grid = [d0 + dt.timedelta(days=i) for i in range((d1 - d0).days + 1)]
    xs = np.array([(r[0] - d0).days for r in rows], float)
    gx = np.array([(g - d0).days for g in grid], float)

    out = {"dates": grid, "n_reports": len(rows)}
    for k, idx in (("C", 1), ("D", 2), ("R", 3)):
        ys = np.array([r[idx] for r in rows], float)
        m = ~np.isnan(ys)
        out[k] = np.maximum.accumulate(np.interp(gx, xs[m], ys[m]))
    return out


def incidence(cum):
    return np.clip(np.diff(cum, prepend=0.0), 0.0, None)


# ------------------------------------------------------------------- delay machinery
def disc_gamma(mean, sd, n=120):
    k = (mean / sd) ** 2
    theta = sd**2 / mean
    p = np.diff(gamma_dist.cdf(np.arange(n + 1), a=k, scale=theta))
    return p / p.sum()


def u_factor(inc, f):
    return np.convolve(inc, f)[: len(inc)].sum() / inc.sum()


def nishiura_cfr(C, D, inc, f):
    return (D / C) / u_factor(inc, f)


def ls_death_fit(inc, dinc, f):
    exp = np.convolve(inc, f)[: len(inc)]
    return float(exp @ dinc) / float(exp @ exp)


def joint_poisson_mle(inc, dinc, rinc, fd, fr):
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


def backcalc_free_delay(ci, di, start, label):
    """Poisson back-calculation with the case->death reporting delay estimated freely."""
    n = len(ci)
    y = di[start:]

    def nll(p):
        th, lm, ls_ = p
        if not (0.05 < th < 0.98 and 0.3 < lm < 30 and 0.5 < ls_ < 30):
            return 1e12
        mu = np.clip(np.convolve(ci, disc_gamma(lm, ls_))[:n][start:] * th, 1e-9, None)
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
    return float(th)


# --------------------------------------------------------------------------- runner
def main():
    d = load_drc()
    C, D, R = d["C"][-1], d["D"][-1], d["R"][-1]
    ci, di, ri = incidence(d["C"]), incidence(d["D"]), incidence(d["R"])
    n = len(ci)

    print(f"\nanchor {d['dates'][-1]}  C={C:.0f}  D={D:.0f}  R={R:.0f}  "
          f"({d['n_reports']} SitRep rows used)")
    print(f"  crude CFR              D/C        = {D / C:.4f}")
    print(f"  outcome-resolved share (D+R)/C    = {(D + R) / C:.4f}")
    print(f"  naive resolved CFR     D/(D+R)    = {D / (D + R):.4f}")

    f_death = disc_gamma(4.2, 6.4)
    f_disch = disc_gamma(11.8, 6.1)
    uT = u_factor(ci, f_death)

    res = {}
    res["nishiura_central"] = nishiura_cfr(C, D, ci, f_death)
    res["ls_deaths_only"] = ls_death_fit(ci, di, f_death)
    th, ka = joint_poisson_mle(ci, di, ri, f_death, f_disch)
    res["joint_poisson_mle"] = th

    ed = np.convolve(ci, f_death)[:n]
    er = np.convolve(ci, f_disch)[:n]
    res["joint_ls_no_kappa"] = float(
        minimize_scalar(lambda t: float(np.sum((di - t * ed) ** 2)
                                        + np.sum((ri - (1 - t) * er) ** 2)),
                        bounds=(0.01, 0.99), method="bounded").x)

    for label, (md, sdd) in {
        "faster_conf_to_outcome_2.5/4.0": (2.5, 4.0),
        "onset_basis_7.5/6.8": (7.5, 6.8),
        "slow_9.0/5.0": (9.0, 5.0),
    }.items():
        res["nishiura_" + label] = nishiura_cfr(C, D, ci, disc_gamma(md, sdd))

    for phi in (0.2, 0.35, 0.5):
        f0 = np.zeros_like(f_death)
        f0[0] = 1.0
        res[f"nishiura_postmortem_phi{phi}"] = nishiura_cfr(C, D, ci,
                                                            phi * f0 + (1 - phi) * f_death)

    print(f"\n  Nishiura u_T (central delays)          = {uT:.4f}")
    print(f"  recovery-column completeness kappa_hat = {ka:.3f}\n")
    for k in sorted(res):
        print(f"  {k:38s} {res[k]:.4f}")
    vals = np.array(list(res.values()))
    print(f"\n  spread across estimators: min {vals.min():.3f}  "
          f"median {np.median(vals):.3f}  max {vals.max():.3f}")

    # ---------------------------------------------------------- expanding-window drift
    print("\n(1) expanding-window Nishiura delay-adjusted CFR (WHO-ERT 4.2/6.4)")
    conv = np.convolve(ci, f_death)[:n]
    for t in list(range(20, n, 7)) + [n - 1]:
        u = conv[: t + 1].sum() / ci[: t + 1].sum()
        tag = "  <-- anchor" if t == n - 1 else ""
        print(f"    {d['dates'][t]}  C={d['C'][t]:6.0f} D={d['D'][t]:6.0f} "
              f"crude={d['D'][t] / d['C'][t]:.3f}  u={u:.3f}  "
              f"cCFR={d['D'][t] / d['C'][t] / u:.3f}{tag}")

    print("\n(2) Poisson back-calculation, delay estimated from the data")
    backcalc_free_delay(ci, di, 0, "full series (2026-05-14 ->)")
    backcalc_free_delay(ci, di, 30, "mature series (2026-06-13 ->)")
    backcalc_free_delay(ci, di, 49, "last 5 weeks (2026-07-02 ->)")
    backcalc_free_delay(ci, di, 63, "last 3 weeks (2026-07-16 ->)")

    print("\n(3) joint deaths+recoveries Poisson MLE, theta vs fixed recovery completeness")
    for kap in (0.4, 0.5, 0.6, 0.8, 1.0):
        r = minimize(lambda p: (1e12 if not (0.02 < p[0] < 0.98) else
                                float(np.sum(np.clip(p[0] * ed, 1e-9, None)
                                             - di * np.log(np.clip(p[0] * ed, 1e-9, None)))
                                      + np.sum(np.clip(kap * (1 - p[0]) * er, 1e-9, None)
                                               - ri * np.log(np.clip(kap * (1 - p[0]) * er,
                                                                     1e-9, None))))),
                     [0.5], method="Nelder-Mead", options={"xatol": 1e-7, "fatol": 1e-7})
        print(f"    kappa={kap:.1f} -> theta={r.x[0]:.3f}")

    print("\n(4) reported-ledger incremental CFR (raw, no deconvolution)")
    for lag in (7, 14, 21, 28):
        i = -1 - lag
        dC, dD = d["C"][-1] - d["C"][i], d["D"][-1] - d["D"][i]
        print(f"    last {lag:2d}d: dC={dC:7.0f}  dD={dD:7.0f}  "
              f"incremental CFR={dD / dC:.3f}  ({dC / lag:.1f} cases/day)")

    print("\n(5) reported daily incidence, last 21 days (deceleration check)")
    for t in range(n - 21, n):
        print(f"    {d['dates'][t]}  C={d['C'][t]:6.0f} (+{ci[t]:5.1f})   "
              f"D={d['D'][t]:6.0f} (+{di[t]:5.1f})")


if __name__ == "__main__":
    main()
