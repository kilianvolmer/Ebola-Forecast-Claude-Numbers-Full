#!/usr/bin/env python3
"""
ATTRIBUTION for the 2026-12-01 present-state UNDERREPORTING nowcast.

Separates "the ledger moved" from "I changed my mind", using the IDENTICAL combination
algebra and the IDENTICAL seed throughout, so the three runs are draw-comparable:

    A  the 2026-11-24 run's parameters on the 2026-11-24 run's data (anchor 2026-11-20)
       -- must reproduce the published 0.552 / 0.713
    B  the 2026-11-24 run's parameters on THIS run's data (anchor 2026-11-29)
    C  THIS run's parameters on THIS run's data  (the published figures)

Then one-at-a-time swaps out of B, and counterfactuals out of C.

The evidence for BOTH anchors is recomputed from data/processed/ via the SAME vetted
estimator `scripts/underreporting_cfr_deconv_2026-09-15.py`, imported unmodified.
No current-outbreak figure is hard-coded.
"""

import datetime as dt
import importlib.util
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DECONV_SRC = os.path.join(REPO, "scripts", "underreporting_cfr_deconv_2026-09-15.py")

SEED = 20261201
N = 400_000

PRIOR_ANCHOR = dt.date(2026, 11, 20)
THIS_ANCHOR = dt.date(2026, 11, 29)

# ---- parameter sets ------------------------------------------------------------------
# Everything that is a JUDGEMENT.  conf_known's CENTRE is 0.844 in both runs (it is
# re-derived from the segment weights each week and landed on 0.844 both times), so it is
# written as a constant here rather than rebuilt.
P_PREV = dict(p_obs_sd=0.180, p_bench=(0.370, 0.082),
              conf_known=(0.844, 0.071), known_true=(0.837, 0.084), rho_d_shock=0.095,
              d4=(0.608, 0.133), legA=(0.743, 0.120), legB=(0.78, 0.078),
              d6=(2.0558, 0.258), transit=(1.09, 0.05),
              w=(0.26, 0.17, 0.17, 0.15, 0.25), rho_c_shock=0.177)
P_THIS = dict(p_obs_sd=0.178, p_bench=(0.370, 0.082),
              conf_known=(0.844, 0.074), known_true=(0.835, 0.084), rho_d_shock=0.094,
              d4=(0.608, 0.133), legA=(0.744, 0.117), legB=(0.78, 0.075),
              d6=(24652.5 / 12021.0, 0.272), transit=(1.09, 0.05),
              w=(0.27, 0.17, 0.17, 0.15, 0.24), rho_c_shock=0.173)

RHO_MAX = 0.97


def logit(p):
    return np.log(p / (1 - p))


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def beta_ms(rng, mean, sd, n):
    k = mean * (1 - mean) / sd ** 2 - 1.0
    return rng.beta(mean * k, (1 - mean) * k, n)


def evidence_at(anchor):
    """p_obs and the 4-week window grid at `anchor`, from the repository only."""
    spec = importlib.util.spec_from_file_location("deconv_vetted", DECONV_SRC)
    dv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dv)
    dv.ANCHOR = anchor
    dv.SERIES_END = anchor
    dv.PROVISIONAL = ()
    d = dv.load_drc(verbose=False)
    dates, C, D = d["dates"], d["C"], d["D"]
    ci, di = dv.incidence(C), dv.incidence(D)
    f_death = dv.disc_gamma(4.2, 6.4)
    ia = {x: i for i, x in enumerate(dates)}[anchor]
    cia, dia = ci[: ia + 1], di[: ia + 1]
    p_obs = float(dv.nishiura_cfr(float(C[ia]), float(D[ia]), cia, f_death))
    conv = np.convolve(cia, f_death)[: ia + 1]
    WIN = dv.windows(cia, dia, conv, dates, ia)
    return (float(C[ia]), float(D[ia]), p_obs,
            np.array([w[2] for w in WIN]), np.array([w[4] for w in WIN]))


def run(P, ev, seed=SEED):
    """The combination algebra, identical to the generator's."""
    rng = np.random.default_rng(seed)
    aC, aD, p_obs_c, W_wt, W_pobs = ev
    p_obs = expit(rng.normal(logit(p_obs_c), P["p_obs_sd"], N))
    p_bench = beta_ms(rng, *P["p_bench"], N)
    ck = beta_ms(rng, *P["conf_known"], N)
    kt = beta_ms(rng, *P["known_true"], N)
    rho_d = np.clip(expit(logit(np.clip(ck * kt, 1e-6, 1 - 1e-6))
                          + rng.normal(0.0, P["rho_d_shock"], N)), 1e-6, RHO_MAX)
    d1 = np.clip(rho_d * p_bench / p_obs, 1e-6, 1 - 1e-9)
    sh = logit(p_obs) - logit(p_obs_c)
    inv = np.zeros(N)
    for i in range(len(W_wt)):
        pw = expit(logit(W_pobs[i]) + sh)
        inv += W_wt[i] / np.clip(p_bench / pw, 1e-6, 1.0)
    d1b = np.clip(rho_d * (W_wt.sum() / inv), 1e-6, 1 - 1e-9)
    d4 = beta_ms(rng, *P["d4"], N)
    d5 = beta_ms(rng, *P["legA"], N) * beta_ms(rng, *P["legB"], N)
    mult = np.exp(rng.normal(np.log(P["d6"][0]), P["d6"][1], N))
    adj = np.clip(rng.normal(P["transit"][0], P["transit"][1], N), 1.00, 1.20)
    d6 = np.clip(adj / mult, 1e-6, 1 - 1e-9)
    w = P["w"]
    lc = (w[0] * logit(d1) + w[1] * logit(d1b) + w[2] * logit(d4)
          + w[3] * logit(d5) + w[4] * logit(d6))
    rho_c = np.clip(expit(lc + rng.normal(0.0, P["rho_c_shock"], N)), 1e-6, RHO_MAX)
    q = lambda x: np.percentile(x, [5, 50, 95])
    return q(rho_c), q(rho_d)


def show(tag, qc, qd):
    print(f"  {tag:62s} rho_c {qc[1]:.3f} [{qc[0]:.3f}, {qc[2]:.3f}]   "
          f"rho_d {qd[1]:.3f} [{qd[0]:.3f}, {qd[2]:.3f}]")


def main():
    ev_prev = evidence_at(PRIOR_ANCHOR)
    ev_this = evidence_at(THIS_ANCHOR)
    print("EVIDENCE")
    print(f"  prior anchor {PRIOR_ANCHOR}: C={ev_prev[0]:.0f} D={ev_prev[1]:.0f} "
          f"p_obs={ev_prev[2]:.4f}  windows={len(ev_prev[3])}")
    print(f"  this  anchor {THIS_ANCHOR}: C={ev_this[0]:.0f} D={ev_this[1]:.0f} "
          f"p_obs={ev_this[2]:.4f}  windows={len(ev_this[3])}")

    print("\nATTRIBUTION (same seed, same algebra -- A/B/C are draw-comparable)")
    A = run(P_PREV, ev_prev)
    B = run(P_PREV, ev_this)
    C = run(P_THIS, ev_this)
    A_prevseed = run(P_PREV, ev_prev, seed=20261124)
    show("A* last run's parameters + last run's SEED (exact 2026-11-24 reproduction)",
         *A_prevseed)
    show("A  last run's parameters, last run's data, THIS run's seed", *A)
    show("B  last run's parameters, THIS run's data", *B)
    show("C  THIS run's parameters, THIS run's data  (PUBLISHED)", *C)
    print(f"\n  DATA move      A -> B : rho_c {B[0][1] - A[0][1]:+.4f}   "
          f"rho_d {B[1][1] - A[1][1]:+.4f}")
    print(f"  JUDGEMENT move B -> C : rho_c {C[0][1] - B[0][1]:+.4f}   "
          f"rho_d {C[1][1] - B[1][1]:+.4f}")

    print("\nONE-AT-A-TIME SWAPS OUT OF B (last run's parameters, this run's data)")
    for name, key, val in (
            ("D6 2.0558x/0.258 -> 2.0508x/0.272 (9th vintage, lag back to 5 d)", "d6",
             (24652.5 / 12021.0, 0.272)),
            ("D5 leg A 0.743/0.120 -> 0.744/0.117 (11th follow-up reading, RRA v5)",
             "legA", (0.744, 0.117)),
            ("known/true 0.837 -> 0.835 (death_confirmation, 94 attacks, diffusion)",
             "known_true", (0.835, 0.084)),
            ("conf/known sd 0.071 -> 0.074 (tail 97 -> 404 deaths, no new DON)",
             "conf_known", (0.844, 0.074)),
            ("D5 leg B sd 0.078 -> 0.075 (census surge drained)", "legB", (0.78, 0.075)),
            ("rho_c shock 0.177 -> 0.173 (blind spot closed, census settled)",
             "rho_c_shock", 0.173),
            ("rho_d shock 0.095 -> 0.094", "rho_d_shock", 0.094),
            ("p_obs logit sd 0.180 -> 0.178", "p_obs_sd", 0.178),
            ("weights 0.26/../0.25 -> 0.27/../0.24 (D6 -0.01 back to D1)", "w",
             (0.27, 0.17, 0.17, 0.15, 0.24))):
        P = dict(P_PREV)
        P[key] = val
        show(name, *run(P, ev_this))

    print("\nCOUNTERFACTUALS OUT OF C (this run's parameters, this run's data)")
    for name, key, val in (
            ("hold D6 at last week's 2.0558x / 0.258", "d6", (2.0558, 0.258)),
            ("hold D6's log-sd at 0.258 (new multiplier)", "d6",
             (24652.5 / 12021.0, 0.258)),
            ("hold conf/known sd at 0.071 (i.e. ignore the growing unmeasured tail)",
             "conf_known", (0.844, 0.071)),
            ("hold known/true at 0.837 (ignore death_confirmation and the 94 attacks)",
             "known_true", (0.837, 0.084)),
            ("hold the rho_c shock at 0.177 (no credit for the closed blind spot)",
             "rho_c_shock", 0.177),
            ("hold leg A at 0.743/0.120 (ignore the 11th reading and RRA v5)", "legA",
             (0.743, 0.120)),
            ("hold the weights at last run's 0.26/0.17/0.17/0.15/0.25", "w",
             (0.26, 0.17, 0.17, 0.15, 0.25))):
        P = dict(P_THIS)
        P[key] = val
        show(name, *run(P, ev_this))

    print("\n  NOTE: A* re-runs last run's parameters under last run's SEED and must "
          "reproduce\n        the 2026-11-24 publication (0.552 / 0.713) EXACTLY; A uses "
          "THIS run's seed,\n        so A vs A* is pure Monte-Carlo noise at N=400 000 "
          "(<= 0.001) and A/B/C remain\n        draw-comparable with one another.  C must "
          "reproduce this run's CSV exactly.")

    print("\n90% WIDTHS")
    for tag, X in (("A (2026-11-24)", A), ("C (2026-12-01, published)", C)):
        print(f"  {tag:28s} rho_c {X[0][2] - X[0][0]:.3f}   rho_d {X[1][2] - X[1][0]:.3f}")


if __name__ == "__main__":
    main()
