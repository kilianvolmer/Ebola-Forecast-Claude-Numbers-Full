#!/usr/bin/env python3
"""
ATTRIBUTION of the 2026-12-15 -> 2026-12-22 move in rho_c and rho_d.

Separates the DATA move (new ledger days: a new anchor, a new p_obs, a re-cut window
grid) from the JUDGEMENT move (every parameter this run changed), by running the SAME
combination algebra three ways:

  A*  last run's parameters, last run's data, LAST RUN'S SEED  -- must reproduce the
      2026-12-15 publication (rho_c 0.548 [0.407, 0.710]; rho_d 0.725 [0.549, 0.862])
  A   last run's parameters, last run's data, THIS run's seed   -- isolates Monte-Carlo noise
  B   last run's parameters, THIS run's data                    -- the DATA move
  C   this run's parameters, THIS run's data                    -- the published result

then ten one-at-a-time parameter swaps out of B, and counterfactuals out of C.

The combination algebra here is a self-contained reimplementation, identical in form to
the generator's, so that A* reproducing the 2026-12-15 publication is a real test of it.
Both window grids are recomputed from the repository with the VETTED estimator, imported
unmodified, with only its three date constants overridden.
"""

import datetime as dt
import importlib.util
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DECONV_SRC = os.path.join(REPO, "scripts", "underreporting_cfr_deconv_2026-09-15.py")

N = 400_000
SEED_THIS = 20261222
SEED_LAST = 20261215
RHO_MAX = 0.97


def load_vetted(anchor, series_end, provisional):
    spec = importlib.util.spec_from_file_location("dv", DECONV_SRC)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.ANCHOR, m.SERIES_END, m.PROVISIONAL = anchor, series_end, tuple(provisional)
    return m


def grid_at(anchor, series_end, provisional):
    """(p_obs at the anchor, window weights, window p_obs) -- straight from the repo."""
    dv = load_vetted(anchor, series_end, provisional)
    d = dv.load_drc(verbose=False)
    dates, C, D = d["dates"], d["C"], d["D"]
    ia = {dd: i for i, dd in enumerate(dates)}[anchor]
    ci, di = dv.incidence(C), dv.incidence(D)
    cia, dia = ci[:ia + 1], di[:ia + 1]
    f = dv.disc_gamma(4.2, 6.4)
    p_obs = float(dv.nishiura_cfr(C[ia], D[ia], cia, f))
    conv = np.convolve(cia, f)[:len(cia)]
    W = dv.windows(cia, dia, conv, dates, ia)
    return p_obs, np.array([w[2] for w in W], float), np.array([w[4] for w in W], float)


def logit(p):
    return np.log(p / (1 - p))


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def beta_ms(rng, mean, sd, n):
    k = mean * (1 - mean) / sd ** 2 - 1.0
    return rng.beta(mean * k, (1 - mean) * k, n)


def run(P, seed):
    """One full draw of the combination, from a parameter bundle P."""
    rng = np.random.default_rng(seed)
    p_obs_c, W_wt, W_pobs = P["p_obs"], P["W_wt"], P["W_pobs"]

    p_obs = expit(rng.normal(logit(p_obs_c), P["p_obs_logit_sd"], N))
    p_bench = beta_ms(rng, P["p_bench_mean"], P["p_bench_sd"], N)

    ck = beta_ms(rng, P["conf_known"], P["conf_known_sd"], N)
    kt = beta_ms(rng, P["known_true"], P["known_true_sd"], N)
    rho_d = np.clip(expit(logit(np.clip(ck * kt, 1e-6, 1 - 1e-6))
                          + rng.normal(0.0, P["rho_d_shock"], N)), 1e-6, RHO_MAX)

    d1 = np.clip(rho_d * p_bench / p_obs, 1e-6, 1 - 1e-9)
    sh = logit(p_obs) - logit(p_obs_c)
    inv = np.zeros(N)
    for i in range(len(W_wt)):
        pw = expit(logit(W_pobs[i]) + sh)
        inv += W_wt[i] / np.clip(p_bench / pw, 1e-6, 1.0)
    d1b = np.clip(rho_d * (W_wt.sum() / inv), 1e-6, 1 - 1e-9)

    d4 = beta_ms(rng, P["d4_mean"], P["d4_sd"], N)
    d5 = (beta_ms(rng, P["lega"], P["lega_sd"], N)
          * beta_ms(rng, P["legb"], P["legb_sd"], N))
    mult = np.exp(rng.normal(np.log(P["d6_mult"]), P["d6_logsd"], N))
    adj = np.clip(rng.normal(1.08, 0.05, N), 1.00, 1.20)
    d6 = np.clip(adj / mult, 1e-6, 1 - 1e-9)

    w = P["weights"]
    lc = (w[0] * logit(d1) + w[1] * logit(d1b) + w[2] * logit(d4)
          + w[3] * logit(d5) + w[4] * logit(d6))
    rho_c = np.clip(expit(lc + rng.normal(0.0, P["rho_c_shock"], N)), 1e-6, RHO_MAX)
    return rho_c, rho_d


def summ(rc, rd):
    qc = np.percentile(rc, [5, 50, 95])
    qd = np.percentile(rd, [5, 50, 95])
    return (f"rho_c {qc[1]:.3f} [{qc[0]:.3f}, {qc[2]:.3f}]   "
            f"rho_d {qd[1]:.3f} [{qd[0]:.3f}, {qd[2]:.3f}]")


def main():
    print("Recomputing BOTH window grids from the repository with the vetted estimator")
    p_obs_last, wt_last, pw_last = grid_at(
        dt.date(2026, 12, 12), dt.date(2026, 12, 12), ())
    p_obs_this, wt_this, pw_this = grid_at(
        dt.date(2026, 12, 18), dt.date(2026, 12, 19), (dt.date(2026, 12, 19),))
    print(f"  last run's data: p_obs {p_obs_last:.4f}, {len(wt_last)} windows, "
          f"{wt_last.sum():.0f} cases covered")
    print(f"  this run's data: p_obs {p_obs_this:.4f}, {len(wt_this)} windows, "
          f"{wt_this.sum():.0f} cases covered")

    LAST = dict(
        p_obs=p_obs_last, W_wt=wt_last, W_pobs=pw_last,
        p_obs_logit_sd=0.180, p_bench_mean=0.370, p_bench_sd=0.082,
        conf_known=0.857, conf_known_sd=0.071,
        known_true=0.838, known_true_sd=0.084, rho_d_shock=0.089,
        d4_mean=0.608, d4_sd=0.133,
        lega=0.743, lega_sd=0.117, legb=0.790, legb_sd=0.071,
        d6_mult=2.1184, d6_logsd=0.269,
        weights=(0.27, 0.17, 0.17, 0.15, 0.24), rho_c_shock=0.168,
    )
    THIS = dict(
        p_obs=p_obs_this, W_wt=wt_this, W_pobs=pw_this,
        p_obs_logit_sd=0.182, p_bench_mean=0.370, p_bench_sd=0.082,
        conf_known=0.849, conf_known_sd=0.073,
        known_true=0.832, known_true_sd=0.086, rho_d_shock=0.089,
        d4_mean=0.608, d4_sd=0.133,
        lega=0.7426, lega_sd=0.117, legb=0.782, legb_sd=0.074,
        d6_mult=2.1281, d6_logsd=float(np.sqrt(0.2239 ** 2 + 0.148 ** 2)),
        weights=(0.26, 0.17, 0.17, 0.15, 0.25), rho_c_shock=0.174,
    )

    B = dict(LAST)
    B.update(p_obs=p_obs_this, W_wt=wt_this, W_pobs=pw_this)

    print("\nTHE THREE RUNS")
    rc, rd = run(LAST, SEED_LAST)
    print(f"  A*  last params, last data, LAST seed  : {summ(rc, rd)}")
    print("        (the 2026-12-15 publication was rho_c 0.548 [0.407, 0.710]; "
          "rho_d 0.725 [0.549, 0.862])")
    a_rc, a_rd = run(LAST, SEED_THIS)
    print(f"  A   last params, last data, this seed  : {summ(a_rc, a_rd)}")
    b_rc, b_rd = run(B, SEED_THIS)
    print(f"  B   last params, THIS data             : {summ(b_rc, b_rd)}")
    c_rc, c_rd = run(THIS, SEED_THIS)
    print(f"  C   this params, THIS data (PUBLISHED) : {summ(c_rc, c_rd)}")

    dm_c = np.median(b_rc) - np.median(a_rc)
    dm_d = np.median(b_rd) - np.median(a_rd)
    jm_c = np.median(c_rc) - np.median(b_rc)
    jm_d = np.median(c_rd) - np.median(b_rd)
    print(f"\n  DATA move      : rho_c {dm_c:+.4f}   rho_d {dm_d:+.4f}")
    print(f"  JUDGEMENT move : rho_c {jm_c:+.4f}   rho_d {jm_d:+.4f}")
    print(f"  TOTAL          : rho_c {np.median(c_rc) - np.median(a_rc):+.4f}   "
          f"rho_d {np.median(c_rd) - np.median(a_rd):+.4f}")

    print("\nONE-AT-A-TIME SWAPS OUT OF B (last run's parameters on this run's data)")
    swaps = [
        ("p_obs logit sd 0.180 -> 0.182", dict(p_obs_logit_sd=0.182)),
        ("conf/known 0.857 -> 0.849  (q 0.790 -> 0.775)", dict(conf_known=0.849)),
        ("conf/known sd 0.071 -> 0.073", dict(conf_known_sd=0.073)),
        ("known/true 0.838 -> 0.832", dict(known_true=0.832)),
        ("known/true sd 0.084 -> 0.086", dict(known_true_sd=0.086)),
        ("D5 leg A 0.743 -> 0.7426", dict(lega=0.7426)),
        ("D5 leg B 0.790 -> 0.782", dict(legb=0.782)),
        ("D5 leg B sd 0.071 -> 0.074", dict(legb_sd=0.074)),
        ("D6 2.1184/0.269 -> 2.1281/0.268 (11th vintage)",
         dict(d6_mult=2.1281, d6_logsd=float(np.sqrt(0.2239 ** 2 + 0.148 ** 2)))),
        ("weights -> 0.26/0.17/0.17/0.15/0.25", dict(weights=(0.26, 0.17, 0.17, 0.15, 0.25))),
        ("rho_c shock 0.168 -> 0.174", dict(rho_c_shock=0.174)),
    ]
    for lbl, kw in swaps:
        P = dict(B)
        P.update(kw)
        rc_, rd_ = run(P, SEED_THIS)
        qc = np.percentile(rc_, [5, 50, 95])
        qd = np.percentile(rd_, [5, 50, 95])
        print(f"  {lbl:48s} rho_c {qc[1]:.3f} [{qc[0]:.3f},{qc[2]:.3f}]   "
              f"rho_d {qd[1]:.3f} [{qd[0]:.3f},{qd[2]:.3f}]")

    print("\nCOUNTERFACTUALS OUT OF C (this run's published build)")
    cfs = [
        ("hold q at 0.790 (conf/known 0.857)", dict(conf_known=0.857)),
        ("q at AFRO30 week-49 SDB face value 0.845 (conf/known 0.896)",
         dict(conf_known=0.896)),
        ("q at the burial x sampling product 0.63 (conf/known 0.754)",
         dict(conf_known=0.754)),
        ("hold known/true at 0.838", dict(known_true=0.838)),
        ("hold the case shock at 0.168", dict(rho_c_shock=0.168)),
        ("hold last run's weights", dict(weights=(0.27, 0.17, 0.17, 0.15, 0.24))),
        ("hold D5 leg B at 0.790", dict(legb=0.790)),
        ("leg A on the newest ECDC reading alone (0.7365)", dict(lega=0.7365)),
        ("hold p_obs logit sd at 0.180", dict(p_obs_logit_sd=0.180)),
        ("hold D6 at the tenth vintage (2.1184, 0.269)",
         dict(d6_mult=2.1184, d6_logsd=0.269)),
    ]
    for lbl, kw in cfs:
        P = dict(THIS)
        P.update(kw)
        rc_, rd_ = run(P, SEED_THIS)
        qc = np.percentile(rc_, [5, 50, 95])
        qd = np.percentile(rd_, [5, 50, 95])
        print(f"  {lbl:58s} rho_c {qc[1]:.3f} [{qc[0]:.3f},{qc[2]:.3f}]   "
              f"rho_d {qd[1]:.3f} [{qd[0]:.3f},{qd[2]:.3f}]")


if __name__ == "__main__":
    main()
