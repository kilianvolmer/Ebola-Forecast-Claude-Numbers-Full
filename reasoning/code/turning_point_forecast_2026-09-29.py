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
    # THETA: how big a move counts as "substantial".  +-0.10/week is
    # roughly +-10.5% per week, i.e. about 3/4 of one observed weekly
    # standard deviation (0.139 cases / 0.178 deaths).  Disclosed as a
    # definitional dial and swept.
    THETA=0.10,
    # weight on the endpoint growth vs the average deviation along the path
    W_END=0.50,
    # reacceleration additionally requires the curve to be GROWING at the
    # endpoint and the level to be above today's
    THETA_GROWTH=0.06,
    THETA_LEVEL_UP=0.03,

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
    SIG_REGIME=0.09,

    # H_OSC parameters (attractor = Rt ~ 0.9 mature-response value, which is
    # also the 8-week mean of the observed weekly log-growths)
    MU_OSC_MEAN=-0.045,
    MU_OSC_SD=0.050,
    PHI_OSC=0.15,
    SIG_OSC=0.13,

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
    CV_CASES=0.07,
    CV_DEATHS=0.08,

    # ---- deaths coupled to cases with a case->death lag -----------------
    ALPHA_DEATH=0.70,
    DEATH_LAG_WEEKS=(1, 2, 3),
    DEATH_LAG_P=(0.35, 0.45, 0.20),
    # bounded death-recording catch-up: observed deficit vs the lagged case
    # rate is -12.5% (7 d lag) to -22.5% (10 d).  Smaller than the
    # 2026-09-22 run's because the unresolved pool stopped growing
    # (2094 -> 2079 -> 2090) and incremental deaths/case rose 0.475 -> 0.511.
    CATCHUP_P=0.40,
    CATCHUP_MAX=0.12,
    CATCHUP_SHAPE=(0.45, 0.30, 0.17, 0.08),
)

# ==========================================================================
# ADJUSTMENTS: raw simulation output -> filed probability.
# Each entry is (metric, horizon_index, event, delta, rationale-key).
# They are applied additively and then renormalised within the metric x
# horizon cell, so the coherence identities hold by construction.
# ==========================================================================
ADJ_RATIONALE = {
    "A1": "+1 is 8 days from the anchor and under one 15.3-day generation "
          "interval; the REPORTED curve is sticky and one week cannot "
          "establish the word 'sustained'. continued_trend is lifted at +1 "
          "for both metrics.",
    "A2": "Gate geometry at k=1: the level gate and the growth gate "
          "coincide, so the simulator squeezes `plateau` toward zero at +1. "
          "'The slide stops and the level holds near 56/day' is an ordinary "
          "one-week outcome and must carry real mass.",
    "A3": "reacceleration is shaded down at every horizon. Cori Rt 0.783 "
          "with P(R>1)=0.000, three GLM windows entirely below 1, a "
          "Bonferroni-significant downward change-point, a fortnight test "
          "at p=6.2e-7, and independent WHO confirmation of a national "
          "decline. It is NOT collapsed: WHO DON 618 records two new health "
          "zones and renewed Tshopo transmission, Roosa et al. (2020) show "
          "no model anticipated the Feb-2019 DRC resurgence, there is no "
          "BDBV vaccine, and Parag et al. (2023) show a national R "
          "understates resurgence hazard under zone heterogeneity.",
    "A4": "peak_decline is shaded down and plateau up at the long horizons. "
          "d_ref is ALREADY a steep decline (x0.878/wk cases), so there is "
          "much less room below it than above it; EVD tails are long and "
          "decelerate (Frieden 2016; Chowell sub-exponential decline), and "
          "asynchronous sub-epidemics in newly affected zones arrest "
          "aggregate declines (Chowell et al. 2022).",
    "A5": "Reporting-artifact discount on the DOWNWARD side. Five of the "
          "last six rows (2026-09-22..26) are INSP fallback scrapes beyond "
          "the GitHub mirror; the 2026-09-22 sitrep N-131 was re-issued on "
          "2026-09-26 (first new supersession since July); the sitrep grid "
          "layout evidently changed on 2026-09-23 (isolation occupancy "
          "halved 885 -> 453 and the recovered tile began carrying the "
          "new-case count); ECDC notes DRC data are 'under continuous "
          "review and harmonisation'. A wholesale upward revision would "
          "convert peak_decline into plateau.",
    "A6": "Deaths at +1/+2 get MORE peak_decline than cases. The case "
          "decline (-16%/wk over two weeks, -18.6%/wk on the mirror-only "
          "series) is steeper than the death decline (-10%/wk) and has not "
          "yet propagated through the 7-14 day case->death lag, so the "
          "reported death curve has further to fall mechanically.",
    "A7": "Deaths plateau carries the bounded recording-catch-up mass. The "
          "death series runs 12.5%-22.5% below what the lagged case rate "
          "implies; a bounded catch-up delivered as a transient growth "
          "boost that decays nets to `plateau` at a 3-4 week endpoint, not "
          "to `reacceleration`, and is a recording artifact rather than a "
          "transmission signal.",
}

ADJUSTMENTS = [
    # metric, k (0-based), event, delta, key
    ("cases", 0, "continued_trend", +0.06, "A1"),
    ("cases", 0, "plateau",          +0.13, "A2"),
    ("cases", 0, "reacceleration",   -0.04, "A3"),

    ("cases", 1, "reacceleration",   -0.04, "A3"),
    ("cases", 1, "peak_decline",     -0.03, "A5"),
    ("cases", 1, "plateau",          +0.03, "A5"),

    ("cases", 2, "reacceleration",   -0.04, "A3"),
    ("cases", 2, "peak_decline",     -0.04, "A4"),
    ("cases", 2, "plateau",          +0.04, "A4"),

    ("cases", 3, "reacceleration",   -0.04, "A3"),
    ("cases", 3, "peak_decline",     -0.05, "A4"),
    ("cases", 3, "plateau",          +0.05, "A4"),

    ("deaths", 0, "continued_trend", +0.07, "A1"),
    ("deaths", 0, "plateau",         +0.10, "A2"),
    ("deaths", 0, "peak_decline",    +0.02, "A6"),
    ("deaths", 0, "reacceleration",  -0.05, "A3"),

    ("deaths", 1, "peak_decline",    +0.03, "A6"),
    ("deaths", 1, "reacceleration",  -0.05, "A3"),
    ("deaths", 1, "plateau",         +0.02, "A7"),

    ("deaths", 2, "reacceleration",  -0.05, "A3"),
    ("deaths", 2, "plateau",         +0.03, "A7"),
    ("deaths", 2, "peak_decline",    -0.01, "A4"),

    ("deaths", 3, "reacceleration",  -0.05, "A3"),
    ("deaths", 3, "plateau",         +0.04, "A7"),
    ("deaths", 3, "peak_decline",    -0.02, "A4"),
]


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
        Gd = G.copy()
        for k in range(K):
            src = np.zeros(n)
            for L in pars["DEATH_LAG_WEEKS"]:
                m = lags == L
                if k - L >= 0:
                    src[m] = Gc[m, k - L]
                else:
                    # before the lag bites, the death curve keeps its own
                    # observed pre-horizon growth state
                    src[m] = d_ref
            Gd[:, k] = a * src + (1 - a) * G[:, k]
        G = Gd

    if catchup:
        has = rng.random(n) < pars["CATCHUP_P"]
        C = rng.uniform(0.0, pars["CATCHUP_MAX"], n) * has
        for k, sh in enumerate(pars["CATCHUP_SHAPE"][:K]):
            G[:, k] = G[:, k] + C * sh

    # reported (observation-noised) weekly levels, log scale
    L = np.zeros((n, K + 1))
    L[:, 0] = 0.0
    L[:, 1:] = np.cumsum(G, axis=1)
    noise = rng.normal(0.0, cv, (n, K + 1))
    Lr = L + noise
    return G, Lr


def classify(Lr, d_ref, K=4, overrides=None):
    """Regime at each horizon endpoint, on the REPORTED curve."""
    pars = dict(P)
    if overrides:
        pars.update(overrides)
    th, thg, thl, w = (pars["THETA"], pars["THETA_GROWTH"],
                       pars["THETA_LEVEL_UP"], pars["W_END"])
    n = Lr.shape[0]
    out = np.empty((n, K), dtype="<U16")
    for k in range(1, K + 1):
        gk = Lr[:, k] - Lr[:, k - 1]            # observed terminal growth
        Lk = Lr[:, k] - Lr[:, 0]                # observed net level change
        Dk = (Lk - k * d_ref) / k               # mean per-week deviation
        S = w * (gk - d_ref) + (1 - w) * Dk
        lab = np.full(n, "continued_trend", dtype="<U16")
        up = S > th
        dn = S < -th
        lab[dn] = "peak_decline"
        re = up & (gk > thg) & (Lk > thl)
        lab[up] = "plateau"
        lab[re] = "reacceleration"
        out[:, k - 1] = lab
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


def run(d_case, sd_case, d_death, sd_death, n, overrides=None, seed=None):
    rng = np.random.default_rng(seed if seed is not None else 20260929)
    Gc, Lc = simulate(d_case, sd_case, P["CV_CASES"], rng, n,
                      overrides=overrides)
    Gd, Ld = simulate(d_death, sd_death, P["CV_DEATHS"], rng, n,
                      coupled_case_g=Gc, catchup=True, overrides=overrides)
    return (tally(classify(Lc, d_case, overrides=overrides)),
            tally(classify(Ld, d_death, overrides=overrides)))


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

    base_c, base_d = run(d_case, sd_case, d_death, sd_death, P["N_PATHS"])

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
        "SIG x1.4": dict(SIG_REGIME=0.126, SIG_OSC=0.182),
        "SIG x0.7": dict(SIG_REGIME=0.063, SIG_OSC=0.091),
        "no jumps": dict(P_UP=0.0, P_DN=0.0),
        "jumps doubled": dict(P_UP=0.14, P_DN=0.12),
        "P_UP=0.11": dict(P_UP=0.11),
        "THETA=0.15": dict(THETA=0.15),
        "THETA=0.07": dict(THETA=0.07),
        "CV x1.5": dict(CV_CASES=0.105, CV_DEATHS=0.12),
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
        print(f"  {lbl:34s} cases {sweep_out[lbl]['cases']}  "
              f"deaths {sweep_out[lbl]['deaths']}")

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

    # ---------------- judgement adjustments ----------------------------
    filed = {"cases": [], "deaths": []}
    adj_log = []
    for metric, base in (("cases", base_c), ("deaths", base_d)):
        for k in range(4):
            cell = {e: base[k][e] for e in
                    ("continued_trend", "plateau", "peak_decline", "reacceleration")}
            before = dict(cell)
            for (m, kk, ev_name, delta, key) in ADJUSTMENTS:
                if m == metric and kk == k:
                    cell[ev_name] = cell[ev_name] + delta
                    adj_log.append(dict(metric=m, horizon=f"+{k+1}", event=ev_name,
                                        delta=delta, rationale=key))
            # clip and renormalise so the identities hold exactly
            for e in cell:
                cell[e] = max(cell[e], 0.01)
            tot = sum(cell.values())
            cell = {e: v / tot for e, v in cell.items()}
            filed[metric].append(dict(before=before, after=cell))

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
                   adjustments=ADJUSTMENTS, adjustment_rationale=ADJ_RATIONALE,
                   adjustment_log=adj_log,
                   filed=final, selfcheck_pass=bool(ok)),
              open(SIM_JSON, "w"), indent=1, default=str)
    print("\nwrote", OUT_CSV)
    print("wrote", SIM_JSON)


if __name__ == "__main__":
    main()
