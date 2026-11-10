#!/usr/bin/env python3
"""
ATTRIBUTION for the 2026-11-10 underreporting nowcast.

Splits the move between the 2026-11-03 publication and this one into
  (A) last run's PARAMETERS on last run's DATA   -- reproduces the 2026-11-03 CSV
  (B) last run's PARAMETERS on THIS run's DATA   -- the pure DATA move
  (C) this run's PARAMETERS on this run's DATA   -- the published figure
and then swaps this run's parameter changes one at a time out of (B).

Same algebra and the same seed as the generator, so the three runs are comparable
draw-by-draw.  Writes nothing.
"""

import datetime as dt
import importlib.util
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SEED = 20261110
N = 400_000

# ---- the two parameter sets --------------------------------------------------------
PRIOR_P = dict(p_obs_sd=0.190, p_bench=(0.370, 0.082), conf_known=(0.844, 0.074),
               known_true=(0.842, 0.084), rho_d_shock=0.102, d4=(0.608, 0.133),
               d5a=(0.75, 0.115), d5b=(0.78, 0.072), d6=(20393.0 / 10060.0, 0.275),
               transit=1.10, w=(0.27, 0.17, 0.18, 0.14, 0.24), rho_c_shock=0.177)
THIS_P = dict(p_obs_sd=0.185, p_bench=(0.370, 0.082), conf_known=(0.844, 0.077),
              known_true=(0.838, 0.084), rho_d_shock=0.100, d4=(0.608, 0.133),
              d5a=(0.735, 0.120), d5b=(0.78, 0.076), d6=(22246.5 / 10741.0, 0.274),
              transit=1.09, w=(0.27, 0.17, 0.17, 0.15, 0.24), rho_c_shock=0.177)


def _load(name):
    spec = importlib.util.spec_from_file_location(name.replace(".py", ""),
                                                  os.path.join(HERE, name))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def logit(p):
    return np.log(p / (1 - p))


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def beta_ms(rng, mean, sd, n):
    k = mean * (1 - mean) / sd ** 2 - 1.0
    return rng.beta(mean * k, (1 - mean) * k, n)


def run(P, p_obs_c, W_wt, W_pobs):
    rng = np.random.default_rng(SEED)
    p_obs = expit(rng.normal(logit(p_obs_c), P["p_obs_sd"], N))
    p_bench = beta_ms(rng, *P["p_bench"], N)
    ck = beta_ms(rng, *P["conf_known"], N)
    kt = beta_ms(rng, *P["known_true"], N)
    rd = np.clip(expit(logit(np.clip(ck * kt, 1e-6, 1 - 1e-6))
                       + rng.normal(0.0, P["rho_d_shock"], N)), 1e-6, 0.97)
    d1 = np.clip(rd * p_bench / p_obs, 1e-6, 1 - 1e-9)
    sh = logit(p_obs) - logit(p_obs_c)
    iv = np.zeros(N)
    for i in range(len(W_wt)):
        pw = expit(logit(W_pobs[i]) + sh)
        iv += W_wt[i] / np.clip(p_bench / pw, 1e-6, 1.0)
    d1b = np.clip(rd * (W_wt.sum() / iv), 1e-6, 1 - 1e-9)
    d4 = beta_ms(rng, *P["d4"], N)
    d5 = beta_ms(rng, *P["d5a"], N) * beta_ms(rng, *P["d5b"], N)
    mult = np.exp(rng.normal(np.log(P["d6"][0]), P["d6"][1], N))
    adj = np.clip(rng.normal(P["transit"], 0.05, N), 1.00, 1.20)
    d6 = np.clip(adj / mult, 1e-6, 1 - 1e-9)
    w = P["w"]
    l = (w[0] * logit(d1) + w[1] * logit(d1b) + w[2] * logit(d4)
         + w[3] * logit(d5) + w[4] * logit(d6))
    rc = np.clip(expit(l + rng.normal(0.0, P["rho_c_shock"], N)), 1e-6, 0.97)
    q = lambda x: (float(np.median(x)), float(np.percentile(x, 5)),
                   float(np.percentile(x, 95)))
    return q(rc), q(rd)


def show(tag, rc, rd):
    print(f"  {tag:62s} rho_c {rc[0]:.3f} [{rc[1]:.3f}, {rc[2]:.3f}]   "
          f"rho_d {rd[0]:.3f} [{rd[1]:.3f}, {rd[2]:.3f}]")


def main():
    ev_now = _load("underreporting_evidence_2026-11-10.py")
    E = ev_now.build(verbose=False)

    # ---- last run's DATA: the same estimator stopped at the 2026-10-24 anchor -------
    dv = E["dv"]
    ix, C, D, ci = E["ix"], E["C"], E["D"], E["ci"]
    jp = ix[dt.date(2026, 10, 31)]
    p_obs_prev = float(dv.nishiura_cfr(C[jp], D[jp], ci[: jp + 1], E["f_death"]))
    conv_p = np.convolve(ci[: jp + 1], E["f_death"])[: jp + 1]
    WIN_p = dv.windows(ci[: jp + 1], E["di"][: jp + 1], conv_p, E["dates"], jp)
    W_wt_p = np.array([w[2] for w in WIN_p])
    W_pobs_p = np.array([w[4] for w in WIN_p])

    p_obs_now = E["p_obs"]
    W_wt, W_pobs = E["W_wt"], E["W_pobs"]

    print("ATTRIBUTION -- 2026-11-03 publication vs 2026-11-10 publication")
    print(f"  p_obs at the 2026-10-31 anchor = {p_obs_prev:.4f}   "
          f"at the 2026-11-07 anchor = {p_obs_now:.4f}")
    print(f"  windows: last run {len(W_wt_p)} (first p_obs,w {W_pobs_p[0]:.4f}), "
          f"this run {len(W_wt)} (first p_obs,w {W_pobs[0]:.4f})")
    rcA, rdA = run(PRIOR_P, p_obs_prev, W_wt_p, W_pobs_p)
    rcB, rdB = run(PRIOR_P, p_obs_now, W_wt, W_pobs)
    rcC, rdC = run(THIS_P, p_obs_now, W_wt, W_pobs)
    show("A  last run's parameters, last run's data (= the 2026-11-03 CSV)", rcA, rdA)
    show("B  last run's parameters, THIS run's data (pure DATA move)", rcB, rdB)
    show("C  this run's parameters, this run's data (PUBLISHED)", rcC, rdC)
    print(f"\n  DATA move      rho_c {rcB[0] - rcA[0]:+.4f}   rho_d {rdB[0] - rdA[0]:+.4f}")
    print(f"  JUDGEMENT move rho_c {rcC[0] - rcB[0]:+.4f}   rho_d {rdC[0] - rdB[0]:+.4f}")
    print(f"  TOTAL          rho_c {rcC[0] - rcA[0]:+.4f}   rho_d {rdC[0] - rdA[0]:+.4f}")

    print("\n  ONE-AT-A-TIME parameter swaps out of B (last run's params, this run's data):")
    for name, key, val in (("D5 leg A 0.750/0.115 -> 0.735/0.120", "d5a",
                            (0.735, 0.120)),
                           ("D6 multiplier 2.0271/0.275 -> 2.0712/0.274", "d6",
                            (22246.5 / 10741.0, 0.274)),
                           ("weights D4 0.18->0.17, D5 0.14->0.15", "w",
                            (0.27, 0.17, 0.17, 0.15, 0.24)),
                           ("known/true mean 0.842 -> 0.838", "known_true",
                            (0.838, 0.084)),
                           ("conf_known sd 0.074 -> 0.077", "conf_known",
                            (0.844, 0.077)),
                           ("rho_d shock 0.102 -> 0.100", "rho_d_shock", 0.100),
                           ("p_obs logit sd 0.190 -> 0.185", "p_obs_sd", 0.185),
                           ("D5 leg B sd 0.072 -> 0.076", "d5b", (0.78, 0.076)),
                           ("D6 transit adjustment 1.10 -> 1.09", "transit", 1.09)):
        P = dict(PRIOR_P)
        P[key] = val
        rc, rd = run(P, p_obs_now, W_wt, W_pobs)
        print(f"    {name:48s} rho_c {rc[0]:.3f} [{rc[1]:.3f},{rc[2]:.3f}]   "
              f"rho_d {rd[0]:.3f} [{rd[1]:.3f},{rd[2]:.3f}]")

    print("\n  COUNTERFACTUALS out of C (this run's parameters, this run's data)")
    for name, key, val in (("D6 held at last run's 2.0271x", "d6",
                            (20393.0 / 10060.0, 0.274)),
                           ("D5 leg A held at last run's 0.750", "d5a", (0.75, 0.120)),
                           ("known/true held at last run's 0.842", "known_true",
                            (0.842, 0.084))):
        P = dict(THIS_P)
        P[key] = val
        rc, rd = run(P, p_obs_now, W_wt, W_pobs)
        print(f"    {name:48s} rho_c {rc[0]:.3f} [{rc[1]:.3f},{rc[2]:.3f}]   "
              f"rho_d {rd[0]:.3f} [{rd[1]:.3f},{rd[2]:.3f}]")

    print("\n  90% WIDTHS")
    for tag, rc, rd in (("A", rcA, rdA), ("B", rcB, rdB), ("C", rcC, rdC)):
        print(f"    {tag}: rho_c width {rc[2] - rc[1]:.3f}   rho_d width {rd[2] - rd[1]:.3f}")


if __name__ == "__main__":
    main()
