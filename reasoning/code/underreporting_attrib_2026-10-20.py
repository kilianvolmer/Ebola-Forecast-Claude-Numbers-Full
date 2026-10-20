#!/usr/bin/env python3
"""
ATTRIBUTION of the 2026-10-20 underreporting nowcast against the 2026-10-13 one.

Question it answers: of the (small) move between the two published nowcasts, how much is
NEW LEDGER DATA and how much is CHANGED JUDGEMENT?  It re-implements exactly the
combination used by `underreporting_nowcast_2026-10-20.py` (same algebra, same seed) and
runs it under three parameter sets:

    A  LAST RUN's parameters on LAST RUN's data      -> reproduces 2026-10-13's publication
    B  LAST RUN's parameters on THIS RUN's data      -> the pure DATA move
    C  THIS RUN's parameters on THIS RUN's data      -> the publication (A -> B data,
                                                        B -> C judgement)

plus one-at-a-time parameter swaps between B and C, so each judgement change can be read
on its own.  Writes nothing; prints a table.
"""

import datetime as dt
import importlib.util
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

PRIOR = dict(p_obs_sd=0.196, p_bench=(0.370, 0.082), conf_known=(0.835, 0.075),
             known_true=(0.842, 0.084), rho_d_shock=0.106, d4=(0.608, 0.133),
             d5a=(0.75, 0.115), d5b=(0.78, 0.072), d6=(2.2045, 0.260),
             w=(0.26, 0.17, 0.17, 0.14, 0.26), rho_c_shock=0.182)
NOW = dict(p_obs_sd=0.190, p_bench=(0.370, 0.082), conf_known=(0.835, 0.075),
           known_true=(0.842, 0.084), rho_d_shock=0.102, d4=(0.608, 0.133),
           d5a=(0.75, 0.115), d5b=(0.78, 0.072), d6=(2.2262, 0.275),
           w=(0.27, 0.17, 0.17, 0.15, 0.24), rho_c_shock=0.177)

N = 400_000


def logit(p):
    return np.log(p / (1 - p))


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def beta_ms(rng, mean, sd, n):
    k = mean * (1 - mean) / sd ** 2 - 1.0
    return rng.beta(mean * k, (1 - mean) * k, n)


def run(P, p_obs_c, W_wt, W_pobs, seed=20261020):
    rng = np.random.default_rng(seed)
    p_obs = expit(rng.normal(logit(p_obs_c), P["p_obs_sd"], N))
    p_bench = beta_ms(rng, *P["p_bench"], N)
    ck = beta_ms(rng, *P["conf_known"], N)
    kt = beta_ms(rng, *P["known_true"], N)
    rho_d = np.clip(expit(logit(np.clip(ck * kt, 1e-6, 1 - 1e-6))
                          + rng.normal(0.0, P["rho_d_shock"], N)), 1e-6, 0.97)
    d1 = np.clip(rho_d * p_bench / p_obs, 1e-6, 1 - 1e-9)
    sh = logit(p_obs) - logit(p_obs_c)
    inv = np.zeros(N)
    for i in range(len(W_wt)):
        pw = expit(logit(W_pobs[i]) + sh)
        inv += W_wt[i] / np.clip(p_bench / pw, 1e-6, 1.0)
    d1b = np.clip(rho_d * (W_wt.sum() / inv), 1e-6, 1 - 1e-9)
    d4 = beta_ms(rng, *P["d4"], N)
    d5 = beta_ms(rng, *P["d5a"], N) * beta_ms(rng, *P["d5b"], N)
    mult = np.exp(rng.normal(np.log(P["d6"][0]), P["d6"][1], N))
    adj = np.clip(rng.normal(1.10, 0.05, N), 1.00, 1.20)
    d6 = np.clip(adj / mult, 1e-6, 1 - 1e-9)
    w = P["w"]
    lc = (w[0] * logit(d1) + w[1] * logit(d1b) + w[2] * logit(d4)
          + w[3] * logit(d5) + w[4] * logit(d6))
    rho_c = np.clip(expit(lc + rng.normal(0.0, P["rho_c_shock"], N)), 1e-6, 0.97)
    q = lambda x: np.percentile(x, [5, 50, 95])
    return q(rho_c), q(rho_d)


def show(tag, rc, rd):
    print(f"  {tag:46s} rho_c {rc[1]:.3f} [{rc[0]:.3f},{rc[2]:.3f}]  "
          f"factor {1 / rc[1]:.2f}   |   rho_d {rd[1]:.3f} "
          f"[{rd[0]:.3f},{rd[2]:.3f}]  factor {1 / rd[1]:.2f}")


def main():
    spec = importlib.util.spec_from_file_location(
        "ev", os.path.join(HERE, "underreporting_evidence_2026-10-20.py"))
    ev = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ev)
    E = ev.build(verbose=False)

    # THIS run's data
    p_now, W_wt_now, W_p_now = E["p_obs"], E["W_wt"], E["W_pobs"]

    # LAST run's data: the same vetted estimator stopped at 2026-10-10, recomputed here
    # from the repository (NOT copied from the previous document).
    dv = ev._deconv()
    dv.ANCHOR = dt.date(2026, 10, 10)
    dv.SERIES_END = dt.date(2026, 10, 10)
    d = dv.load_drc(verbose=False)
    ix = {x: i for i, x in enumerate(d["dates"])}
    ia = ix[dt.date(2026, 10, 10)]
    ci = dv.incidence(d["C"])[: ia + 1]
    di = dv.incidence(d["D"])[: ia + 1]
    f = dv.disc_gamma(4.2, 6.4)
    p_then = float(dv.nishiura_cfr(d["C"][ia], d["D"][ia], ci, f))
    WIN = dv.windows(ci, di, np.convolve(ci, f)[: ia + 1], d["dates"], ia)
    W_wt_then = np.array([w[2] for w in WIN])
    W_p_then = np.array([w[4] for w in WIN])

    print("\nATTRIBUTION  (medians and 90% intervals; 400k draws, seed 20261020)")
    print(f"  p_obs at the 2026-10-10 anchor, recomputed now = {p_then:.4f} "
          f"(the 2026-10-13 run published 0.4966)")
    print(f"  p_obs at the 2026-10-18 anchor                 = {p_now:.4f}")
    a = run(PRIOR, p_then, W_wt_then, W_p_then)
    b = run(PRIOR, p_now, W_wt_now, W_p_now)
    c = run(NOW, p_now, W_wt_now, W_p_now)
    show("A  last run's parameters, last run's data", *a)
    show("B  last run's parameters, THIS run's data", *b)
    show("C  this run's parameters, this run's data (PUBLISHED)", *c)
    print(f"  => data move      rho_c {b[0][1] - a[0][1]:+.4f}   "
          f"rho_d {b[1][1] - a[1][1]:+.4f}")
    print(f"  => judgement move rho_c {c[0][1] - b[0][1]:+.4f}   "
          f"rho_d {c[1][1] - b[1][1]:+.4f}")

    print("\n  ONE-AT-A-TIME parameter swaps from B (last run's parameters, this data):")
    for key in ("p_obs_sd", "rho_d_shock", "d6", "w", "rho_c_shock"):
        P = dict(PRIOR)
        P[key] = NOW[key]
        rc, rd = run(P, p_now, W_wt_now, W_p_now)
        print(f"    + {key:14s} {PRIOR[key]} -> {NOW[key]}")
        print(f"      {'':14s} rho_c {rc[1]:.3f} [{rc[0]:.3f},{rc[2]:.3f}] "
              f"(width {rc[2] - rc[0]:.3f})   rho_d {rd[1]:.3f} "
              f"[{rd[0]:.3f},{rd[2]:.3f}] (width {rd[2] - rd[0]:.3f})")


if __name__ == "__main__":
    main()
