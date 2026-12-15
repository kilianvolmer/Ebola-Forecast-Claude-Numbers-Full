#!/usr/bin/env python3
"""
ATTRIBUTION for the 2026-12-15 underreporting nowcast.

One combination routine, run four ways, so that "what moved the estimate" is answered by
arithmetic rather than assertion:

  A*  last run's PARAMETERS on last run's DATA with last run's SEED   -> must reproduce
      the 2026-12-08 publication exactly (rho_c 0.547, rho_d 0.716).
  A   last run's PARAMETERS on last run's DATA with THIS run's SEED   -> isolates Monte-
      Carlo noise.
  B   last run's PARAMETERS on THIS run's DATA                        -> the DATA move.
  C   this run's PARAMETERS on THIS run's DATA (the published run)    -> the JUDGEMENT
      move.  Must reproduce forecasts/underreporting/2026-12-15_full.csv.

Then: one-at-a-time swaps out of B (what each judgement change is worth on its own) and
counterfactuals out of C (what the published run would be if each change were reverted).

`underreporting_evidence_2026-12-08.py` supplies last run's data (its CUTOFF_DATE is
pinned back to 2026-12-05, its own anchor); `underreporting_evidence_2026-12-15.py`
supplies this run's.  Neither is modified.

NOTE on the `s` segmentation.  It changed again this run: WHO AFRO SitRep 29 adds two
MEASURED weekly segments (2026-11-16..11-22 and 11-23..11-29) and forces a SECOND
deconvolution of DON630, whose ground shrinks to 2026-11-04..11-15.  `build_s` therefore
carries three rules -- "prev08" (the 2026-12-08 segmentation, re-applied to whatever data
it is given) and "now" (this run's) -- so that the segmentation change can be priced on
its own, exactly as the AFRO15 promotion was priced last run.
"""

import datetime as dt
import importlib.util
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
N = 400_000


def load(mod_file, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, mod_file))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def death_series(anchor):
    """Cumulative confirmed deaths on the daily grid, from the VETTED loader."""
    spec = importlib.util.spec_from_file_location(
        "deconv_attrib",
        os.path.join(REPO, "scripts", "underreporting_cfr_deconv_2026-09-15.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.ANCHOR = anchor
    mod.SERIES_END = anchor
    mod.PROVISIONAL = ()
    d = mod.load_drc(verbose=False)
    ix = {dd: i for i, dd in enumerate(d["dates"])}
    return lambda day: float(d["D"][ix[dt.date.fromisoformat(day)]])


def seg_weights(D_at, anchor, rule):
    """Segment weights (confirmed-death increments) for either segmentation rule."""
    aD = D_at(anchor)
    if rule == "prev08":        # the 2026-12-08 segmentation
        return {"pre": D_at("2026-08-16"),
                "afro15": D_at("2026-08-23") - D_at("2026-08-16"),
                "gap": D_at("2026-09-24") - D_at("2026-08-23"),
                "don619": D_at("2026-10-06") - D_at("2026-09-24"),
                "don622": D_at("2026-10-20") - D_at("2026-10-06"),
                "don625": D_at("2026-11-03") - D_at("2026-10-20"),
                "don630": D_at("2026-11-17") - D_at("2026-11-03"),
                "tail": aD - D_at("2026-11-17")}
    return {"pre": D_at("2026-08-16"),             # the 2026-12-15 segmentation
            "afro15": D_at("2026-08-23") - D_at("2026-08-16"),
            "gap": D_at("2026-09-24") - D_at("2026-08-23"),
            "don619": D_at("2026-10-06") - D_at("2026-09-24"),
            "don622": D_at("2026-10-20") - D_at("2026-10-06"),
            "don625": D_at("2026-11-03") - D_at("2026-10-20"),
            "don630": D_at("2026-11-15") - D_at("2026-11-03"),
            "w47": D_at("2026-11-22") - D_at("2026-11-15"),
            "w48": D_at("2026-11-29") - D_at("2026-11-22"),
            "tail": aD - D_at("2026-11-29")}


def logit(p):
    return np.log(p / (1 - p))


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def beta_ms(rng, mean, sd, n):
    k = mean * (1 - mean) / sd ** 2 - 1.0
    return rng.beta(mean * k, (1 - mean) * k, n)


def conf_known(s, q):
    a = q * (1.0 - s) / (s + q * (1.0 - s))
    return a + (1.0 - a) * q


# ------------------------------------------------------------------ parameter sets
# Every field is a published judgement of the run named.  `s_rule` selects how the
# out-of-centre share is assembled, because the SEGMENTATION itself changed this run.
PAR_PREV = dict(                                   # the 2026-12-08 publication
    p_obs_sd=0.182, p_bench=(0.370, 0.082),
    s_rule="prev08", s_early_uplift=0.03, q=0.775,
    ck_blend=0.75, ck_analogue=0.878, ck_shade=0.005, ck_sd=0.072,
    kt=(0.836, 0.084), rho_d_shock=0.092,
    d4=(0.608, 0.133), legA_sd=0.117, legB=(0.785, 0.073),
    d6_mult=26835.5 / 12668.0, d6_logsd=0.262, transit=(1.08, 0.05),
    w=(0.26, 0.17, 0.17, 0.15, 0.25), rho_c_shock=0.170,
)
PAR_NOW = dict(                                    # this run
    p_obs_sd=0.180, p_bench=(0.370, 0.082),
    s_rule="now", s_early_uplift=0.03, q=0.790,
    ck_blend=0.75, ck_analogue=0.878, ck_shade=0.005, ck_sd=0.071,
    kt=(0.838, 0.084), rho_d_shock=0.089,
    d4=(0.608, 0.133), legA_sd=0.117, legB=(0.790, 0.071),
    d6_mult=26835.5 / 12668.0, d6_logsd=0.269, transit=(1.08, 0.05),
    w=(0.27, 0.17, 0.17, 0.15, 0.24), rho_c_shock=0.168,
)

S1 = 0.59
S619 = 264 / 372
S622 = 307 / 482


def build_s(E, par, w):
    """Assemble the death-weighted cumulative out-of-centre share under a given rule."""
    s_af = E["s_afro15"]
    s_pre = 0.5 * (S1 + s_af) + par["s_early_uplift"]
    s_gap = 0.5 * (s_af + S619)
    if par["s_rule"] == "prev08":
        # the 2026-12-08 segmentation: DON630 deconvolved ONCE, its residual share
        # carried across everything after 2026-11-17.
        s630 = E.get("s_630_resid_prior_rule", E["s_630_resid"])
        segs = [(w["pre"], s_pre), (w["afro15"], s_af), (w["gap"], s_gap),
                (w["don619"], S619), (w["don622"], S622), (w["don625"], E["s_625"]),
                (w["don630"], s630), (w["tail"], s630)]
    else:
        # the 2026-12-15 segmentation: AFRO29 weeks 47 and 48 become MEASURED segments,
        # DON630 is deconvolved a SECOND time against week 47, and the tail carries
        # week 48's measured share.
        segs = [(w["pre"], s_pre), (w["afro15"], s_af), (w["gap"], s_gap),
                (w["don619"], S619), (w["don622"], S622), (w["don625"], E["s_625"]),
                (w["don630"], E["s_630_resid"]), (w["w47"], E["s_w47"]),
                (w["w48"], E["s_w48"]), (w["tail"], E["s_w48"])]
    tot = sum(a for a, _ in segs)
    return sum(a * b for a, b in segs) / tot


def run(E, par, seed, legA_mean=None):
    rng = np.random.default_rng(seed)
    p_obs_c = E["p_obs"]
    W_wt, W_pobs = E["W_wt"], E["W_pobs"]

    D_at = death_series(E["anchor"])
    s = build_s(E, par, seg_weights(D_at, E["anchor"].isoformat(), par["s_rule"]))
    ck_mech = conf_known(s, par["q"])
    ck_mean = round(par["ck_blend"] * ck_mech
                    + (1 - par["ck_blend"]) * par["ck_analogue"] - par["ck_shade"], 3)

    if legA_mean is None:
        fu_ratio = E["contact_fu_now"] / 0.872
        fu_mult = 1.0 - 0.5 * 0.20 * (1.0 - fu_ratio)
        sec_mult = 1.0 - 0.5 * 0.20 * E["security_contacts_lost_frac"]
        legA_mean = round(0.75 * fu_mult * sec_mult, 3)

    p_obs = expit(rng.normal(logit(p_obs_c), par["p_obs_sd"], N))
    p_bench = beta_ms(rng, *par["p_bench"], N)
    ck = beta_ms(rng, ck_mean, par["ck_sd"], N)
    kt = beta_ms(rng, *par["kt"], N)
    rho_d = np.clip(expit(logit(np.clip(ck * kt, 1e-6, 1 - 1e-6))
                          + rng.normal(0.0, par["rho_d_shock"], N)), 1e-6, 0.97)

    d1 = np.clip(rho_d * p_bench / p_obs, 1e-6, 1 - 1e-9)
    shift = logit(p_obs) - logit(p_obs_c)
    inv = np.zeros(N)
    for i in range(len(W_wt)):
        pw = expit(logit(W_pobs[i]) + shift)
        inv += W_wt[i] / np.clip(p_bench / pw, 1e-6, 1.0)
    d1b = np.clip(rho_d * (W_wt.sum() / inv), 1e-6, 1 - 1e-9)
    d4 = beta_ms(rng, *par["d4"], N)
    d5 = beta_ms(rng, legA_mean, par["legA_sd"], N) * beta_ms(rng, *par["legB"], N)
    mult = np.exp(rng.normal(np.log(par["d6_mult"]), par["d6_logsd"], N))
    adj = np.clip(rng.normal(par["transit"][0], par["transit"][1], N), 1.00, 1.20)
    d6 = np.clip(adj / mult, 1e-6, 1 - 1e-9)

    w = par["w"]
    l = (w[0] * logit(d1) + w[1] * logit(d1b) + w[2] * logit(d4)
         + w[3] * logit(d5) + w[4] * logit(d6))
    rho_c = np.clip(expit(l + rng.normal(0.0, par["rho_c_shock"], N)), 1e-6, 0.97)

    q = lambda x: (float(np.median(x)), float(np.percentile(x, 5)),
                   float(np.percentile(x, 95)))
    return q(rho_c), q(rho_d), dict(s=s, ck_mean=ck_mean, legA=legA_mean)


def fmt(tag, rc, rd, extra=""):
    print(f"  {tag:62s} rho_c {rc[0]:.3f} [{rc[1]:.3f}, {rc[2]:.3f}]   "
          f"rho_d {rd[0]:.3f} [{rd[1]:.3f}, {rd[2]:.3f}] {extra}")


def main():
    mod_prev = load("underreporting_evidence_2026-12-08.py", "ev_prev")
    # The CSV has grown since 2026-12-08, so the prior module's cutoff is pinned back to
    # its own anchor date; otherwise "last run's data" would silently include this week's.
    mod_prev.CUTOFF_DATE = dt.date(2026, 12, 5)
    E_prev = mod_prev.build(verbose=False)
    E_now = load("underreporting_evidence_2026-12-15.py", "ev_now").build(verbose=False)

    print("=" * 100)
    print("ATTRIBUTION -- 2026-12-15 underreporting nowcast")
    print(f"  last run's data: anchor {E_prev['anchor']}  C {E_prev['aC']:.0f}  "
          f"D {E_prev['aD']:.0f}  p_obs {E_prev['p_obs']:.4f}")
    print(f"  this run's data: anchor {E_now['anchor']}  C {E_now['aC']:.0f}  "
          f"D {E_now['aD']:.0f}  p_obs {E_now['p_obs']:.4f}")
    print("=" * 100)

    print("\nTHE FOUR RUNS")
    a_star = run(E_prev, PAR_PREV, 20261208)
    fmt("A* last run's params, last run's data, last run's seed", a_star[0], a_star[1],
        "  (must reproduce 0.547 / 0.716)")
    a = run(E_prev, PAR_PREV, 20261215)
    fmt("A  last run's params, last run's data, THIS seed", a[0], a[1])
    b = run(E_now, PAR_PREV, 20261215)
    fmt("B  last run's params, THIS run's data", b[0], b[1])
    c = run(E_now, PAR_NOW, 20261215)
    fmt("C  THIS run's params, THIS run's data  (PUBLISHED)", c[0], c[1])

    print(f"\n  MC noise  (A - A*)      rho_c {a[0][0] - a_star[0][0]:+.4f}   "
          f"rho_d {a[1][0] - a_star[1][0]:+.4f}")
    print(f"  DATA move (B - A)       rho_c {b[0][0] - a[0][0]:+.4f}   "
          f"rho_d {b[1][0] - a[1][0]:+.4f}")
    print(f"  JUDGEMENT move (C - B)  rho_c {c[0][0] - b[0][0]:+.4f}   "
          f"rho_d {c[1][0] - b[1][0]:+.4f}")
    print(f"  TOTAL (C - A*)          rho_c {c[0][0] - a_star[0][0]:+.4f}   "
          f"rho_d {c[1][0] - a_star[1][0]:+.4f}")
    print(f"\n  s under last run's rule on THIS data  = {b[2]['s']:.5f}  "
          f"(conf/known {b[2]['ck_mean']:.3f})")
    print(f"  s under THIS run's rule on THIS data  = {c[2]['s']:.5f}  "
          f"(conf/known {c[2]['ck_mean']:.3f})")
    print(f"  leg A mean: last run's data {a[2]['legA']:.3f}, this run's data "
          f"{c[2]['legA']:.3f}")

    print("\nONE-AT-A-TIME SWAPS OUT OF B (each judgement change on its own)")
    swaps = [
        ("s segmentation: AFRO29 weeks 47/48 measured + DON630 re-deconvolved",
         dict(s_rule="now")),
        ("q 0.775 -> 0.790 (SitRep 29's measured SDB completion)", dict(q=0.790)),
        ("conf/known sd 0.072 -> 0.071", dict(ck_sd=0.071)),
        ("known/true 0.836 -> 0.838 (mortality-surveillance volumes)",
         dict(kt=(0.838, 0.084))),
        ("rho_d shock 0.092 -> 0.089 (14/14 increment reconciliation)",
         dict(rho_d_shock=0.089)),
        ("D6 log-sd 0.262 -> 0.269 (vintage lag 1 d -> 8 d)", dict(d6_logsd=0.269)),
        ("D5 leg B 0.785/0.073 -> 0.790/0.071", dict(legB=(0.790, 0.071))),
        ("p_obs logit sd 0.182 -> 0.180", dict(p_obs_sd=0.180)),
        ("weights -> 0.27/0.17/0.17/0.15/0.24 (D6 0.25 -> 0.24)",
         dict(w=(0.27, 0.17, 0.17, 0.15, 0.24))),
        ("rho_c shock 0.170 -> 0.168", dict(rho_c_shock=0.168)),
    ]
    for lbl, kw in swaps:
        pp = dict(PAR_PREV)
        pp.update(kw)
        r = run(E_now, pp, 20261215)
        fmt(lbl, r[0], r[1])

    print("\nCOUNTERFACTUALS OUT OF C (revert one change from the published run)")
    cfs = [
        ("hold the s segmentation at last run's rule (carry 0.61661)",
         dict(s_rule="prev08")),
        ("hold q at 0.775 (ignore the SDB measurement)", dict(q=0.775)),
        ("take SitRep 29's two-week SDB completion at FACE VALUE (q = 0.922)",
         dict(q=0.922)),
        ("hold conf/known sd at 0.072", dict(ck_sd=0.072)),
        ("hold known/true at 0.836", dict(kt=(0.836, 0.084))),
        ("hold the rho_d shock at 0.092", dict(rho_d_shock=0.092)),
        ("hold D6's log-sd at 0.262 (pretend the vintage is fresh)",
         dict(d6_logsd=0.262)),
        ("hold leg B at 0.785/0.073", dict(legB=(0.785, 0.073))),
        ("hold p_obs logit sd at 0.182", dict(p_obs_sd=0.182)),
        ("hold the rho_c shock at 0.170", dict(rho_c_shock=0.170)),
        ("hold last run's weights (D6 at 0.25)", dict(w=(0.26, 0.17, 0.17, 0.15, 0.25))),
    ]
    for lbl, kw in cfs:
        pp = dict(PAR_NOW)
        pp.update(kw)
        r = run(E_now, pp, 20261215)
        fmt(lbl, r[0], r[1])

    print("\n90% WIDTHS")
    for tag, r in (("A* (2026-12-08 publication)", a_star), ("B (data only)", b),
                   ("C (published)", c)):
        print(f"  {tag:34s} rho_c {r[0][2] - r[0][1]:.3f}   rho_d "
              f"{r[1][2] - r[1][1]:.3f}")

    print("\n" + "=" * 100)


if __name__ == "__main__":
    main()
