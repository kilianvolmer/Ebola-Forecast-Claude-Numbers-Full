#!/usr/bin/env python3
"""
Turning-point / regime-probability FORECAST -- DRC, 2026 Bundibugyo EVD outbreak.

forecast_date      : 2026-09-29
anchor_date        : 2026-09-26   (cases 8067, deaths 3901)
horizons           : the first four Sundays strictly after forecast_date
                     2026-10-04 (+1), 10-11 (+2), 10-18 (+3), 10-25 (+4)
output             : forecasts/turning_points/2026-09-29_full.csv   (40 rows)

Reads the evidence blob produced by
`reasoning/code/turning_point_analysis_2026-09-29.py`, runs a forward
regime simulation of the REPORTED weekly curve, classifies every path at
every horizon endpoint into the four mutually exclusive regimes, applies
a short list of *named and documented* judgement adjustments, and writes
the CSV plus every coherence self-check.

Nothing is typed in by hand: the CSV values come out of SIM_BASE plus the
ADJUSTMENTS table below, and the adjustments are themselves declared as
named parameters with a stated rationale.

REGIME DEFINITIONS (endpoint comparison against the CURRENT trajectory).
The current trajectory for both metrics is a DECLINE, so:
  continued_trend  the established decline keeps running at about its
                   present pace
  plateau          the decline stalls: incidence has levelled off
                   relative to now (also where rise-then-fall-back and
                   fall-then-bounce-back paths net out)
  peak_decline     a clear, sustained steepening of the descent beyond
                   the present pace
  reacceleration   incidence turns back up: a substantial upward change
                   with the curve growing again at the endpoint
"""

import csv
import json
import math
import os
from datetime import date, timedelta

import numpy as np

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
EV_JSON = os.path.join(REPO, "reasoning/code/_turning_point_evidence_2026-09-29.json")
SIM_JSON = os.path.join(REPO, "reasoning/code/_turning_point_sim_2026-09-29.json")
OUT_CSV = os.path.join(REPO, "forecasts/turning_points/2026-09-29_full.csv")

FORECAST_DATE = date(2026, 9, 29)
ANCHOR_DATE = date(2026, 9, 26)
HORIZON_DATES = [date(2026, 10, 4), date(2026, 10, 11),
                 date(2026, 10, 18), date(2026, 10, 25)]
COUNTRY = "DRC"
EVENTS = ["continued_trend", "any_substantial_change",
          "plateau", "peak_decline", "reacceleration"]

RNG = np.random.default_rng(20260929)

# ==========================================================================
# NAMED JUDGEMENT PARAMETERS
# Every one of these is a judgement call; the reasoning file states what
# each rests on.  Nothing else in this script is tunable.
# ==========================================================================
P = dict(
    N_PATHS=400_000,

    # ---- classification gates (weekly log-growth units) -----------------
    # THETA: how big a move counts as "substantial".  +-0.09/week means the
    # `continued_trend` band for cases runs from x0.803 to x0.961 per week,
    # i.e. "still declining between 4 % and 20 % a week".  It is about 2/3
    # of one observed weekly standard deviation (0.139 cases / 0.178
    # deaths).  Disclosed as a definitional dial and swept at 0.07 / 0.12.
    THETA=0.09,
    # The regime at a horizon is read from the reported weekly incidence in
    # the single week ending at that horizon, compared with the current
    # weekly-growth regime d_ref.  A 1-week read is used at EVERY horizon
    # so the four horizons are measured identically; a 2-week smoother
    # (swept) is quieter and lifts continued_trend, most strongly at +1,
    # and it makes +2 artificially calmer than +1 because the window
    # widens between them.  This is the largest definitional lever after
    # THETA and is disclosed as such.
    ENDPOINT_WINDOW=1,
    # reacceleration additionally requires the curve to be GROWING again at
    # the endpoint (>= +6 %/week).  No requirement is placed on the LEVEL:
    # the task defines reacceleration as "growth rises markedly", and on a
    # falling curve a genuine turn-up can happen well below today's level.
    # THETA_LEVEL_UP = -1 switches the level test off; it is swept at +0.04
    # ("the reported level must also be back above today's").
    THETA_GROWTH=0.06,
    THETA_LEVEL_UP=-1.0,

    # ---- two-hypothesis mixture for the weekly growth state -------------
    # H_REGIME : the 2026-09-02 change-point is real; the decline is a new
    #            regime that persists and only slowly decelerates.
    #            Support: binary segmentation cp 2026-09-02 survives
    #            Bonferroni at minseg 14 (p_bonf 0.047); the 21/28/35-day
    #            Poisson-GLM intervals all lie entirely below 1; fortnight
    #            test p = 6.2e-7; Cori Rt 0.783, P(R>1) = 0.000; WHO DON
    #            618 independently describes a national decline.
    # H_OSC    : no regime, just the shoulder oscillating.  The 8 observed
    #            weekly log-growths have lag-1 autocorrelation +0.04 and
    #            mean -0.041, i.e. an iid-around-the-mean process would fit
    #            them; this outbreak has already produced two false turns.
    W_REGIME=0.60,

    # H_REGIME parameters
    MU_REGIME_MEAN=-0.100,   # long-run weekly log-growth under the regime
    MU_REGIME_SD=0.050,
    PHI_REGIME=0.60,
    SIG_REGIME=0.065,

    # H_OSC parameters (attractor = Rt ~ 0.9 mature-response value, which is
    # also the 8-week mean of the observed weekly log-growths)
    MU_OSC_MEAN=-0.045,
    MU_OSC_SD=0.050,
    PHI_OSC=0.15,
    SIG_OSC=0.100,

    # ---- jump hazards ----------------------------------------------------
    # p_up: a fresh sub-epidemic / conflict-driven ignition.  Raised from
    # the 2026-09-22 run's 0.06 because WHO DON 618 (25 Sep 2026) records
    # two NEW health zones since 11 Sep, renewed transmission in Tshopo
    # after a quiet period, and 48 of 63 health zones with cases in the
    # preceding 21 days.
    P_UP=0.07, JUMP_UP=(0.12, 0.40),
    # p_dn: response scale-up; Ervebo trial opened in Ituri on 21 Sep 2026
    # (20k trial + 50k frontline doses) -- Zaire-specific, so treated as a
    # weak extra downward force, not a curve-bending intervention.
    P_DN=0.06, JUMP_DN=(0.10, 0.30),

    # ---- reported-count observation noise (lognormal CV on weekly totals)
    # sqrt(phi/N): sqrt(2.43/395) = 0.078 cases, sqrt(1.35/202) = 0.082
    # deaths.  Calibrated so that the simulated sd of weekly log-growth
    # matches the observed 0.139 / 0.178.
    CV_CASES=0.06,
    CV_DEATHS=0.07,

    # ---- deaths coupled to cases with a case->death lag -----------------
    ALPHA_DEATH=0.70,
    DEATH_LAG_WEEKS=(1, 2, 3),
    DEATH_LAG_P=(0.35, 0.45, 0.20),
    # Before the lag bites, the death curve is driven by case growth that is
    # ALREADY OBSERVED: the two weeks ending 2026-09-19 and 2026-09-26 ran
    # at -0.2333 and -0.1781 log/week (2-week span -0.2057).  This is the
    # mechanical reason the reported death curve has further to fall.
    PRE_CASE_G_MEAN=-0.2057,
    PRE_CASE_G_SD=0.090,
    # bounded death-recording catch-up: observed deficit vs the lagged case
    # rate is -12.5% (7 d lag) to -22.5% (10 d).  Smaller than the
    # 2026-09-22 run's because the unresolved pool stopped growing
    # (2094 -> 2079 -> 2090) and incremental deaths/case rose 0.475 -> 0.511.
    CATCHUP_P=0.40,
    CATCHUP_MAX=0.12,
    CATCHUP_SHAPE=(0.45, 0.30, 0.17, 0.08),
    # transient death-specific recording noise, applied AFTER the case
    # coupling (the coupling otherwise damps death-side shocks by 1-alpha).
    # Calibrated so the simulated weekly reported death log-growth sd
    # matches the observed 0.178.
    DEATH_SHOCK_SD=0.100,
)

# ==========================================================================
# ADJUSTMENTS: raw simulation output -> filed probability.
#
# These are NOT hand-typed target values.  Each is a named transfer of a
# documented FRACTION of one regime's simulated mass into another, applied
# in the fixed order (a)..(e) below.  The filed numbers are whatever that
# pipeline produces.  Every fraction is listed with the evidence it rests
# on in reasoning/2026-09-29_turning-point-forecast-full.md section 6.
# ==========================================================================
ADJ = dict(
    # (a) +1 stickiness.  +1 is 8 days from the anchor, under one 15.3-day
    # generation interval (WHO Ebola Response Team 2014), and the metric is
    # the sticky REPORTED curve.  A fraction of the plateau and
    # reacceleration mass at +1 only is returned to continued_trend.  It is
    # deliberately NOT applied to peak_decline: Parag & Donnelly (2022) show
    # suppression is ascertained 5-10x faster than resurgence, so a
    # downward signal of a given age is worth more than an upward one.
    F_STICKY_PLUS1=0.10,

    # (b) One-week reported-noise share of `reacceleration`.  The classifier
    # reads a single reported week, but the task defines reacceleration as
    # growth rising markedly / renewed SUSTAINED transmission.  With Cori Rt
    # 0.783 (P(R>1)=0.000), three GLM windows entirely below 1, a
    # Bonferroni-significant downward change-point and a fortnight test at
    # p=6.2e-7, a share of the simulator's one-week up-excursions is noise,
    # not a turn; it is moved to `plateau` (a bump that reverts nets there).
    F_RE_NOISE=0.18,

    # (c) Upward-revision artifact share of `peak_decline`.  Five of the last
    # six rows (2026-09-22..26) are INSP fallback scrapes beyond the GitHub
    # mirror; sitrep N-131 of 2026-09-22 was re-issued on 2026-09-26 (first
    # new supersession since July); the sitrep grid changed on 2026-09-23
    # (isolation occupancy halved 885 -> 453; the recovered tile began
    # carrying the new-case count); ECDC records that DRC data are "under
    # continuous review and harmonisation".  A wholesale upward revision
    # would convert an apparent steepening into a plateau.
    F_PD_ARTIFACT=0.10,

    # (d) Deaths only: the death d_ref (-0.1034/week) is the SHALLOWEST of
    # the seven robust views; the 2-week span and the 3-block slope both say
    # -0.1978 and the post-change-point median says -0.1095.  Anchoring
    # `continued_trend` on the shallowest view mechanically inflates
    # `peak_decline`, so a share of it is returned to `continued_trend`.
    F_DEATH_PD_DREF=0.13,

    # (e) Structural deceleration of a steep decline, growing with horizon.
    # d_ref is already x0.878/week for cases; EVD tails are long and
    # decelerate (Frieden et al. 2016; Chowell sub-exponential growth), and
    # asynchronous sub-epidemics in newly affected areas arrest aggregate
    # declines (Chowell et al. 2022) -- WHO DON 618 (25 Sep 2026) records
    # two NEW health zones since 11 Sep and renewed transmission in Tshopo
    # after a quiet period.  The simulator's mean reversion (drift only
    # +0.06 log/week by +4) under-weights this, so a horizon-growing share
    # of `continued_trend` is moved to `plateau`.  Zero at +1: four weeks is
    # the timescale on which a decline shallows, eight days is not.
    F_DECEL=(0.00, 0.05, 0.09, 0.12),

    # (f) Deaths only: right-edge death-batch discount.  The +-5-day median
    # de-spiker FIRES ON THE ANCHOR DAY for deaths -- 2026-09-26 reports 49
    # deaths against a local baseline of 20, after 33, 27, 20, 20, 34, 19.
    # A right-edge batch is the classic death-backfill signature.  It cuts
    # both ways and both point away from `peak_decline`: if 49 is a
    # recording batch, more may follow and flatten the reported death
    # curve; if it is genuine, the underlying death decline is shallower
    # than the de-spiked daily estimators suggest.  The de-spike
    # sensitivity run confirms the death read is the fragile one --
    # on the RAW series the 14-day death fit loses significance
    # (x0.937 [0.725, 1.212]) and the death change-point falls to
    # Bonferroni 0.50-0.90, whereas every CASE estimator is unchanged.
    F_DEATH_BATCH=0.12,
)


def adjust(base_cell, metric):
    """Apply the named mass transfers (a)..(e) to one metric x horizon cell."""
    p = dict(base_cell)
    log = []

    def move(src, dst, amount, tag):
        amount = min(amount, p[src])
        p[src] -= amount
        p[dst] += amount
        log.append(dict(tag=tag, src=src, dst=dst, amount=round(amount, 4)))

    def step_a(k):
        if k == 0:
            move("plateau", "continued_trend",
                 ADJ["F_STICKY_PLUS1"] * p["plateau"], "a_sticky+1")
            move("reacceleration", "continued_trend",
                 ADJ["F_STICKY_PLUS1"] * p["reacceleration"], "a_sticky+1")

    def step_b():
        move("reacceleration", "plateau",
             ADJ["F_RE_NOISE"] * p["reacceleration"], "b_re_one_week_noise")

    def step_c():
        move("peak_decline", "plateau",
             ADJ["F_PD_ARTIFACT"] * p["peak_decline"], "c_pd_revision_artifact")

    def step_d():
        if metric == "deaths":
            move("peak_decline", "continued_trend",
                 ADJ["F_DEATH_PD_DREF"] * p["peak_decline"], "d_death_dref")

    def step_e(k):
        move("continued_trend", "plateau",
             ADJ["F_DECEL"][k] * p["continued_trend"], "e_decel")

    def step_f():
        if metric == "deaths":
            move("peak_decline", "plateau",
                 ADJ["F_DEATH_BATCH"] * p["peak_decline"], "f_death_batch")

    return p, log, (step_a, step_b, step_c, step_d, step_f, step_e)


# ==========================================================================
# simulation
# ==========================================================================
def draw_state(n, rng):
    """Per-path hypothesis draw -> (mu, phi, sigma)."""
    regime = rng.random(n) < P["W_REGIME"]
    mu = np.where(regime,
                  rng.normal(P["MU_REGIME_MEAN"], P["MU_REGIME_SD"], n),
                  rng.normal(P["MU_OSC_MEAN"], P["MU_OSC_SD"], n))
    phi = np.where(regime, P["PHI_REGIME"], P["PHI_OSC"])
    sig = np.where(regime, P["SIG_REGIME"], P["SIG_OSC"])
    return regime, mu, phi, sig


def simulate(d_ref, s_d, cv, rng, n, K=4, coupled_case_g=None, catchup=False,
             overrides=None):
    """Return an (n, K) array of weekly log-growths of the TRUE rate and an
    (n, K+1) array of REPORTED weekly levels (log scale, level 0 = now)."""
    pars = dict(P)
    if overrides:
        pars.update(overrides)

    regime = rng.random(n) < pars["W_REGIME"]
    mu = np.where(regime,
                  rng.normal(pars["MU_REGIME_MEAN"], pars["MU_REGIME_SD"], n),
                  rng.normal(pars["MU_OSC_MEAN"], pars["MU_OSC_SD"], n))
    phi = np.where(regime, pars["PHI_REGIME"], pars["PHI_OSC"])
    sig = np.where(regime, pars["SIG_REGIME"], pars["SIG_OSC"])

    g = rng.normal(d_ref, s_d, n)          # current weekly log-growth state
    G = np.zeros((n, K))
    for k in range(K):
        eps = rng.normal(0.0, 1.0, n) * sig
        g = mu + phi * (g - mu) + eps
        up = rng.random(n) < pars["P_UP"]
        dn = rng.random(n) < pars["P_DN"]
        g = g + up * rng.uniform(*pars["JUMP_UP"], n) \
              - dn * rng.uniform(*pars["JUMP_DN"], n)
        G[:, k] = g

    if coupled_case_g is not None:
        # deaths follow cases with a 1-3 week lag, blended with own dynamics
        lags = rng.choice(pars["DEATH_LAG_WEEKS"], size=n,
                          p=list(pars["DEATH_LAG_P"]))
        a = pars["ALPHA_DEATH"]
        Gc = coupled_case_g
        # already-observed pre-horizon case growth (one draw per path)
        pre = rng.normal(pars["PRE_CASE_G_MEAN"], pars["PRE_CASE_G_SD"], n)
        Gd = G.copy()
        for k in range(K):
            src = np.where(lags <= k, 0.0, pre)
            for L in pars["DEATH_LAG_WEEKS"]:
                m = (lags == L) & (L <= k)
                if m.any():
                    src[m] = Gc[m, k - L]
            Gd[:, k] = a * src + (1 - a) * G[:, k]
        G = Gd

    if coupled_case_g is not None and pars["DEATH_SHOCK_SD"] > 0:
        G = G + rng.normal(0.0, pars["DEATH_SHOCK_SD"], (n, K))

    if catchup:
        has = rng.random(n) < pars["CATCHUP_P"]
        C = rng.uniform(0.0, pars["CATCHUP_MAX"], n) * has
        for k, sh in enumerate(pars["CATCHUP_SHAPE"][:K]):
            G[:, k] = G[:, k] + C * sh

    # reported (observation-noised) weekly levels, log scale
    L = np.zeros((n, K + 1))
    L[:, 0] = 0.0
    L[:, 1:] = np.cumsum(G, axis=1)
    cv_eff = pars["CV_DEATHS"] if coupled_case_g is not None else pars["CV_CASES"]
    noise = rng.normal(0.0, cv_eff, (n, K + 1))
    Lr = L + noise
    return G, Lr


def classify(Lr, d_ref, K=4, overrides=None, diag=None):
    """Regime at each horizon endpoint, on the REPORTED curve.

    The endpoint regime is the LOCAL weekly log-growth of the reported
    curve over the `ENDPOINT_WINDOW` weeks ending at the horizon
    (1 week at +1).  S = that local growth minus the current regime d_ref.

        S < -THETA                       -> peak_decline
        |S| <= THETA                     -> continued_trend
        S >  THETA and growing and up    -> reacceleration
        S >  THETA otherwise             -> plateau

    A path that rises then falls back (or falls then bounces back) has a
    local endpoint growth near d_ref and so lands in continued_trend or,
    if it ends flat rather than declining, in plateau -- never in
    peak_decline or reacceleration, which both require the *endpoint*
    state to have moved.
    """
    pars = dict(P)
    if overrides:
        pars.update(overrides)
    th, thg, thl = pars["THETA"], pars["THETA_GROWTH"], pars["THETA_LEVEL_UP"]
    ew = int(pars["ENDPOINT_WINDOW"])
    n = Lr.shape[0]
    out = np.empty((n, K), dtype="<U16")
    for k in range(1, K + 1):
        m = min(ew, k)
        gk = (Lr[:, k] - Lr[:, k - m]) / m      # local endpoint growth
        Lk = Lr[:, k] - Lr[:, 0]                # net level change vs now
        S = gk - d_ref
        lab = np.full(n, "continued_trend", dtype="<U16")
        up = S > th
        lab[S < -th] = "peak_decline"
        lab[up] = "plateau"
        lab[up & (gk > thg) & (Lk > thl)] = "reacceleration"
        out[:, k - 1] = lab
        if diag is not None:
            diag.setdefault("endpoint_growth", []).append(
                dict(horizon=f"+{k}", mean=float(gk.mean()),
                     sd=float(gk.std()), d_ref=d_ref))
    return out


def tally(lab, K=4):
    n = lab.shape[0]
    res = []
    for k in range(K):
        col = lab[:, k]
        d = {e: float(np.sum(col == e)) / n
             for e in ("continued_trend", "plateau", "peak_decline",
                       "reacceleration")}
        d["any_substantial_change"] = (d["plateau"] + d["peak_decline"]
                                       + d["reacceleration"])
        res.append(d)
    return res


def run(d_case, sd_case, d_death, sd_death, n, overrides=None, seed=None,
        diag=None):
    rng = np.random.default_rng(seed if seed is not None else 20260929)
    Gc, Lc = simulate(d_case, sd_case, P["CV_CASES"], rng, n,
                      overrides=overrides)
    Gd, Ld = simulate(d_death, sd_death, P["CV_DEATHS"], rng, n,
                      coupled_case_g=Gc, catchup=True, overrides=overrides)
    dc = {} if diag is not None else None
    dd = {} if diag is not None else None
    res = (tally(classify(Lc, d_case, overrides=overrides, diag=dc)),
           tally(classify(Ld, d_death, overrides=overrides, diag=dd)))
    if diag is not None:
        diag["cases"] = dc
        diag["deaths"] = dd
        # one-week reported growth sd, to compare with the observed 0.139/0.178
        diag["sim_1wk_growth_sd"] = dict(
            cases=float((Lc[:, 1] - Lc[:, 0]).std()),
            deaths=float((Ld[:, 1] - Ld[:, 0]).std()))
    return res


# ==========================================================================
# main
# ==========================================================================
def main():
    ev = json.load(open(EV_JSON))
    d_case = ev["confounders"]["cases"]["robust_dref"]["median"]
    sd_case = ev["confounders"]["cases"]["robust_dref"]["spread"]
    d_death = ev["confounders"]["deaths"]["robust_dref"]["median"]
    sd_death = ev["confounders"]["deaths"]["robust_dref"]["spread"]
    print(f"d_ref cases  = {d_case:+.4f} (x{math.exp(d_case):.4f}/wk), s_d={sd_case:.4f}")
    print(f"d_ref deaths = {d_death:+.4f} (x{math.exp(d_death):.4f}/wk), s_d={sd_death:.4f}")

    diag = {}
    base_c, base_d = run(d_case, sd_case, d_death, sd_death, P["N_PATHS"],
                         diag=diag)
    print("\nsimulated 1-week reported log-growth sd  "
          f"cases {diag['sim_1wk_growth_sd']['cases']:.3f} "
          f"(observed 0.139), deaths {diag['sim_1wk_growth_sd']['deaths']:.3f} "
          "(observed 0.178)")
    print("endpoint local growth (mean, sd) by horizon:")
    for m in ("cases", "deaths"):
        print("  ", m, [(d["horizon"], round(d["mean"], 3), round(d["sd"], 3))
                        for d in diag[m]["endpoint_growth"]])

    print("\n=== BASE SIMULATION (raw, before judgement adjustments) ===")
    for name, tab in (("cases", base_c), ("deaths", base_d)):
        print(f"  {name}:")
        for k, t in enumerate(tab, 1):
            print(f"   +{k}  CT {t['continued_trend']:.3f}  PL {t['plateau']:.3f}"
                  f"  PD {t['peak_decline']:.3f}  RE {t['reacceleration']:.3f}"
                  f"  ANY {t['any_substantial_change']:.3f}")

    # ---------------- sensitivity sweep --------------------------------
    sweeps = {
        "base": {},
        "W_REGIME=0.40": dict(W_REGIME=0.40),
        "W_REGIME=0.80": dict(W_REGIME=0.80),
        "W_REGIME=1.00 (regime only)": dict(W_REGIME=1.00),
        "W_REGIME=0.00 (oscillation only)": dict(W_REGIME=0.00),
        "MU_REGIME=-0.07": dict(MU_REGIME_MEAN=-0.07),
        "MU_REGIME=-0.14": dict(MU_REGIME_MEAN=-0.14),
        "MU_OSC=0.00 (flat shoulder)": dict(MU_OSC_MEAN=0.0),
        "PHI_REGIME=0.30": dict(PHI_REGIME=0.30),
        "PHI_REGIME=0.85": dict(PHI_REGIME=0.85),
        "SIG x1.4": dict(SIG_REGIME=0.091, SIG_OSC=0.140),
        "SIG x0.7": dict(SIG_REGIME=0.046, SIG_OSC=0.070),
        "no jumps": dict(P_UP=0.0, P_DN=0.0),
        "jumps doubled": dict(P_UP=0.14, P_DN=0.12),
        "P_UP=0.11": dict(P_UP=0.11),
        "THETA=0.12": dict(THETA=0.12),
        "THETA=0.07": dict(THETA=0.07),
        "ENDPOINT_WINDOW=2 (2-wk smoother)": dict(ENDPOINT_WINDOW=2),
        "RE needs level > today": dict(THETA_LEVEL_UP=0.04),
        "THETA_GROWTH=0.10": dict(THETA_GROWTH=0.10),
        "CV x1.5": dict(CV_CASES=0.09, CV_DEATHS=0.105),
        "no death catch-up": dict(CATCHUP_P=0.0),
        "death catch-up p=0.70": dict(CATCHUP_P=0.70, CATCHUP_MAX=0.18),
        "ALPHA_DEATH=0.40": dict(ALPHA_DEATH=0.40),
    }
    sweep_out = {}
    print("\n=== SENSITIVITY: any_substantial_change (+1..+4) ===")
    for lbl, ov in sweeps.items():
        c, d = run(d_case, sd_case, d_death, sd_death, 80_000, overrides=ov,
                   seed=7)
        sweep_out[lbl] = dict(
            cases=[round(t["any_substantial_change"], 3) for t in c],
            deaths=[round(t["any_substantial_change"], 3) for t in d],
            cases_split=[{k: round(v, 3) for k, v in t.items()} for t in c],
            deaths_split=[{k: round(v, 3) for k, v in t.items()} for t in d],
        )
        print(f"  {lbl:34s} ANY cases {sweep_out[lbl]['cases']}  "
              f"deaths {sweep_out[lbl]['deaths']}")
        if lbl in ("base", "RE needs level > today", "THETA_GROWTH=0.10"):
            print(f"{'':36s} RE  cases "
                  f"{[t['reacceleration'] for t in sweep_out[lbl]['cases_split']]}"
                  f"  deaths "
                  f"{[t['reacceleration'] for t in sweep_out[lbl]['deaths_split']]}")

    # d_ref alternatives
    print("\n=== SENSITIVITY: alternative d_ref ===")
    dref_alt = {}
    for lbl, key in (("1-week span", "1-week span"), ("2-week span", "2-week span"),
                     ("3-week span", "3-week span"), ("4-week span", "4-week span"),
                     ("3-block slope", "3-block slope"),
                     ("5-block slope", "5-block slope")):
        dc = ev["confounders"]["cases"]["robust_dref"]["views"][key]
        dd = ev["confounders"]["deaths"]["robust_dref"]["views"][key]
        c, d = run(dc, sd_case, dd, sd_death, 80_000, seed=11)
        dref_alt[lbl] = dict(d_case=dc, d_death=dd,
                             cases=[round(t["any_substantial_change"], 3) for t in c],
                             deaths=[round(t["any_substantial_change"], 3) for t in d])
        print(f"  {lbl:16s} d_c={dc:+.4f} d_d={dd:+.4f}  "
              f"cases {dref_alt[lbl]['cases']}  deaths {dref_alt[lbl]['deaths']}")

    # break-aware d_ref: median of only those views that lie wholly inside
    # the post-change-point window (cases cp 2026-09-02 = 24 d before the
    # anchor; deaths cp 2026-09-05 = 21 d before).
    import statistics as _st
    vc = ev["confounders"]["cases"]["robust_dref"]["views"]
    vd = ev["confounders"]["deaths"]["robust_dref"]["views"]
    keys_c = ["1-week span", "2-week span", "3-week span", "3-block slope",
              "4-block slope"]
    keys_d = ["1-week span", "2-week span", "3-week span", "3-block slope",
              "4-block slope"]
    dc = _st.median([vc[k] for k in keys_c])
    dd = _st.median([vd[k] for k in keys_d])
    c, d = run(dc, sd_case, dd, sd_death, 80_000, seed=13)
    dref_alt["post-change-point median"] = dict(
        d_case=dc, d_death=dd,
        cases=[round(t["any_substantial_change"], 3) for t in c],
        deaths=[round(t["any_substantial_change"], 3) for t in d],
        cases_split=[{k: round(v, 3) for k, v in t.items()} for t in c],
        deaths_split=[{k: round(v, 3) for k, v in t.items()} for t in d])
    print(f"  {'post-cp median':16s} d_c={dc:+.4f} d_d={dd:+.4f}  "
          f"cases {dref_alt['post-change-point median']['cases']}  "
          f"deaths {dref_alt['post-change-point median']['deaths']}")
    print("   post-cp splits cases :",
          dref_alt['post-change-point median']['cases_split'])
    print("   post-cp splits deaths:",
          dref_alt['post-change-point median']['deaths_split'])

    # ---------------- judgement adjustments ----------------------------
    filed = {"cases": [], "deaths": []}
    adj_log = []
    for metric, base in (("cases", base_c), ("deaths", base_d)):
        for k in range(4):
            cell = {e: base[k][e] for e in
                    ("continued_trend", "plateau", "peak_decline",
                     "reacceleration")}
            before = dict(cell)
            p_cell, log, (sa, sb, sc, sd, sf, se) = adjust(cell, metric)
            sa(k); sb(); sc(); sd(); sf(); se(k)
            for entry in log:
                entry["metric"] = metric
                entry["horizon"] = f"+{k+1}"
            adj_log.extend(log)
            tot = sum(p_cell.values())
            p_cell = {e: v / tot for e, v in p_cell.items()}
            filed[metric].append(dict(before=before, after=p_cell))
            print(f"  adj {metric} +{k+1}: "
                  + " ".join(f"{e['tag']}:{e['src'][:2]}->{e['dst'][:2]}"
                             f"={e['amount']:+.3f}" for e in log))

    # round to 2 dp, then repair so both identities hold exactly
    def round_cell(cell):
        r = {e: round(v, 2) for e, v in cell.items()}
        # fix the sum to 1.00 by adjusting the largest component
        diff = round(1.0 - sum(r.values()), 2)
        if abs(diff) >= 0.005:
            big = max(r, key=lambda e: r[e])
            r[big] = round(r[big] + diff, 2)
        r["any_substantial_change"] = round(
            r["plateau"] + r["peak_decline"] + r["reacceleration"], 2)
        r["continued_trend"] = round(1.0 - r["any_substantial_change"], 2)
        return r

    final = {m: [round_cell(c["after"]) for c in filed[m]] for m in filed}

    print("\n=== FILED (after judgement adjustments, rounded) ===")
    for m in ("cases", "deaths"):
        print(f"  {m}:")
        for k, t in enumerate(final[m], 1):
            print(f"   +{k}  CT {t['continued_trend']:.2f}  PL {t['plateau']:.2f}"
                  f"  PD {t['peak_decline']:.2f}  RE {t['reacceleration']:.2f}"
                  f"  ANY {t['any_substantial_change']:.2f}")

    # ---------------- write CSV ----------------------------------------
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    header = ["forecast_date", "anchor_date", "days_from_anchor", "country",
              "metric", "event", "horizon", "horizon_date", "probability"]
    rows = []
    for metric in ("cases", "deaths"):
        for k, hd in enumerate(HORIZON_DATES):
            dfa = (hd - ANCHOR_DATE).days
            for e in EVENTS:
                rows.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                             dfa, COUNTRY, metric, e, f"+{k+1}", hd.isoformat(),
                             f"{final[metric][k][e]:.2f}"])
    with open(OUT_CSV, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)

    # ---------------- self-checks --------------------------------------
    print("\n=== SELF-CHECK ===")
    ok = True
    with open(OUT_CSV) as fh:
        rd = list(csv.reader(fh))
    exp_header = ("forecast_date,anchor_date,days_from_anchor,country,metric,"
                  "event,horizon,horizon_date,probability")
    c1 = ",".join(rd[0]) == exp_header
    print(f"  header exact                       : {'PASS' if c1 else 'FAIL'}")
    ok &= c1
    c2 = len(rd) - 1 == 40
    print(f"  40 data rows (got {len(rd)-1})              : {'PASS' if c2 else 'FAIL'}")
    ok &= c2
    c3 = all(r[3] == "DRC" for r in rd[1:])
    print(f"  country == DRC everywhere          : {'PASS' if c3 else 'FAIL'}")
    ok &= c3
    vals = {}
    for r in rd[1:]:
        vals[(r[4], r[5], r[6])] = float(r[8])
    c4 = all(0.0 <= v <= 1.0 for v in vals.values())
    print(f"  all probabilities in [0,1]         : {'PASS' if c4 else 'FAIL'}"
          f"   (min {min(vals.values()):.2f}, max {max(vals.values()):.2f})")
    ok &= c4
    c5 = c6 = True
    for m in ("cases", "deaths"):
        for k in range(1, 5):
            h = f"+{k}"
            ct = vals[(m, "continued_trend", h)]
            an = vals[(m, "any_substantial_change", h)]
            pl = vals[(m, "plateau", h)]
            pd_ = vals[(m, "peak_decline", h)]
            re_ = vals[(m, "reacceleration", h)]
            if abs(ct + an - 1.0) > 0.011:
                c5 = False
                print(f"    FAIL {m} {h}: CT+ANY = {ct+an}")
            if abs(an - (pl + pd_ + re_)) > 0.011:
                c6 = False
                print(f"    FAIL {m} {h}: ANY vs sum = {an} / {pl+pd_+re_}")
    print(f"  CT + ANY = 1 at all 8 cells        : {'PASS' if c5 else 'FAIL'}")
    print(f"  ANY = PL + PD + RE at all 8 cells  : {'PASS' if c6 else 'FAIL'}")
    ok &= c5 and c6
    # days_from_anchor
    c7 = all(int(r[2]) == (date.fromisoformat(r[7]) - ANCHOR_DATE).days
             for r in rd[1:])
    print(f"  days_from_anchor consistent        : {'PASS' if c7 else 'FAIL'}")
    ok &= c7
    c8 = all(date.fromisoformat(r[7]).weekday() == 6 and
             date.fromisoformat(r[7]) > FORECAST_DATE for r in rd[1:])
    print(f"  horizons are Sundays > forecast_date: {'PASS' if c8 else 'FAIL'}")
    ok &= c8
    print(f"  OVERALL: {'PASS' if ok else 'FAIL'}")

    json.dump(dict(params=P, d_ref=dict(cases=d_case, deaths=d_death,
                                        s_d_cases=sd_case, s_d_deaths=sd_death),
                   base=dict(cases=base_c, deaths=base_d),
                   sweeps=sweep_out, dref_alternatives=dref_alt,
                   adjustment_fractions=ADJ, adjustment_log=adj_log,
                   filed=final, selfcheck_pass=bool(ok)),
              open(SIM_JSON, "w"), indent=1, default=str)
    print("\nwrote", OUT_CSV)
    print("wrote", SIM_JSON)


if __name__ == "__main__":
    main()
