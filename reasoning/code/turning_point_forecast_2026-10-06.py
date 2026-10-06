#!/usr/bin/env python3
"""
Turning-point / regime-probability FORECAST -- DRC, 2026 Bundibugyo EVD outbreak.

forecast_date : 2026-10-06
anchor_date   : 2026-10-02   (cases 8442, deaths 4080)
horizons      : the first four Sundays strictly after forecast_date
                2026-10-11 (+1), 10-18 (+2), 10-25 (+3), 11-01 (+4)
output        : forecasts/turning_points/2026-10-06_full.csv   (40 rows)

Reads the evidence blob written by
`reasoning/code/turning_point_analysis_2026-10-06.py`, fits a local-linear-trend
state-space model to the reported weekly totals, simulates the REPORTED weekly
curve forward, classifies every path at every horizon endpoint into the four
mutually exclusive regimes, applies a short list of NAMED and DOCUMENTED
judgement adjustments, and writes the CSV plus every coherence self-check.

Nothing is typed in by hand.  Every CSV value is
    state-space simulation  ->  named fractional transfers  ->  round  ->  repair.

WHY A STATE-SPACE MODEL THIS WEEK.  The week-to-week log-growth of the reported
weekly totals has lag-1 autocorrelation -0.37 (cases) / -0.33 (deaths).  Negative
lag-1 autocorrelation of that size is the algebraic signature of a SMOOTH latent
level observed with multiplicative noise: if y_t = l_t + e_t with e iid and l
smooth, then g_t = y_t - y_{t-1} has Cov_1 = -sigma_e^2 and Var = sigma_g^2 +
2 sigma_e^2, so ac1 -> -0.5 as sigma_g -> 0.  Solving that pair of equations for
the observed (Var, ac1) splits the observed weekly-growth noise into a latent
growth innovation and a reporting/observation component.  This matters: the
2026-09-29 run read a single steep week as a regime and was wrong within seven
days; a model that attributes part of each week's move to observation noise does
not repeat that mistake in either direction.

REGIME DEFINITIONS (endpoint comparison against the CURRENT trajectory).
The current trajectory for both metrics is a SHALLOW, NOISY DECLINE, so:
  continued_trend  the shallow decline keeps running at about its present pace
  plateau          the decline stalls: incidence has levelled off relative to now
                   (also where bounded excursions that do not establish a new
                   regime land)
  peak_decline     a clear, SUSTAINED steepening of the descent beyond the
                   present pace
  reacceleration   incidence turns back up: a substantial upward change with the
                   reported curve growing again and the move SUSTAINED

No operational biological or clinical detail is used anywhere in this script.
"""

import csv
import json
import math
import os
from datetime import date, timedelta

import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
EV = os.path.join(ROOT, "reasoning/code/_turning_point_evidence_2026-10-06.json")
SIMOUT = os.path.join(ROOT, "reasoning/code/_turning_point_sim_2026-10-06.json")
CSVOUT = os.path.join(ROOT, "forecasts/turning_points/2026-10-06_full.csv")

FORECAST_DATE = date(2026, 10, 6)
COUNTRY = "DRC"

# ===================================================================== parameters
# Every judgement call in this run is one of these named parameters.  Each is
# swept in `sensitivity()` and the sweep is printed and stored.
P = {
    # ---- simulation size
    "N_PATHS": 400_000,
    "SEED": 20261006,

    # ---- regime classifier (definitional dials, unchanged from prior runs so the
    #      series of forecasts stays comparable)
    "THETA": 0.09,          # |S| band, in weekly log-growth, for `continued_trend`
    "THETA_GROWTH": 0.06,   # reacceleration also needs reported growth > this
    # ---- the "sustained" requirement in the task's own wording for the two
    #      extreme regimes ("sustained decline", "renewed SUSTAINED transmission").
    #      A path qualifies only if the 2-week mean deviation ending at the horizon
    #      has the same sign and reaches SUSTAIN_FRAC * THETA.  At +1 the first
    #      element of that window is the OBSERVED anchor-week deviation S0, so a
    #      single reverting week after an elevated anchor week cannot by itself
    #      count as a new regime.
    "SUSTAIN_ON": True,
    # Asymmetric thresholds: Parag & Donnelly (2022) show suppression is ascertained
    # 5-10x faster than resurgence, so a downward move needs less corroboration to
    # count as a regime than an upward one does.
    "SUSTAIN_FRAC_PD": 0.35,
    "SUSTAIN_FRAC_RE": 0.60,
    # The first element of the +1 sustain window is the anchor week's deviation.
    # The OBSERVED value is +0.25 (cases) / +0.30 (deaths), but the variance
    # decomposition says most of that week's move is reporting noise: the Kalman
    # LATENT deviation is only +0.03 / +0.04.  The filed run blends the two 50/50.
    "SUSTAIN_S0_WEIGHT": 0.5,
    "UNSUST_PD_TO": "continued_trend",
    "UNSUST_RE_TO": "plateau",

    # ---- latent-state model
    "PHI_LATENT": 0.55,     # AR(1) persistence of the LATENT weekly log-growth
    "KF_MU_SOURCE": "mean8",  # nuisance mean used inside the Kalman filter
    "NW_KF": 10,            # number of trailing-7 weekly observations fed to the KF
    # The anchor week ends Fri 2026-10-02 but the horizons are Sundays, so the
    # week ending 2026-10-04 is simulated as a BRIDGE week (2 days of latent drift
    # past the anchor).  It overlaps the anchor week by 5 of 7 days, so its
    # observation noise is correlated with the anchor week's realised deviation at
    # RHO_BRIDGE.  Every horizon's growth is then measured over an identical
    # 7-day span (10-04 -> 10-11 -> 10-18 -> 10-25 -> 11-01), so no horizon is
    # artificially calmer than another.
    "RHO_BRIDGE": 5.0 / 7.0,

    # ---- forward mixture over the 4-week mean growth mu (see section 6 of the
    #      reasoning file for the evidence behind each weight)
    "H_WEIGHTS": {"cont": 0.45, "flatten": 0.27, "steepen": 0.13, "reaccel": 0.15},
    "H_MU_OFFSET": {"cont": 0.0, "flatten": None, "steepen": -0.15, "reaccel": 0.09},
    #   "cont"    -> mu ~ N(d_ref, sd)              the shallow decline persists
    #   "flatten" -> mu ~ N(0.0,  sd)               the decline stalls (shoulder)
    #   "steepen" -> mu ~ N(-0.15, sd)              response scale-up bites
    #   "reaccel" -> mu ~ N(+0.09, sd)              renewed growth
    "H_MU_SD": {"cont": 0.035, "flatten": 0.045, "steepen": 0.050, "reaccel": 0.050},

    # ---- jump hazards (sub-epidemic ignition / sudden control), per week
    "P_UP": 0.08, "UP_LO": 0.12, "UP_HI": 0.40,
    "P_DN": 0.06, "DN_LO": 0.10, "DN_HI": 0.30,

    # ---- deaths
    "ALPHA_DEATH": 0.65,            # weight of lagged LATENT case growth
    "LAG_P": (0.35, 0.45, 0.20),    # P(lag = 1, 2, 3 weeks)
    "DEATH_SHOCK_SD": 0.075,        # death-specific latent recording shock (calibrated
                                    # so the simulated reported weekly-growth sd
                                    # matches the observed 0.216)
    "DEATH_GIVEBACK_P": 0.35,       # prob. that last week's death surplus is given back
    "DEATH_GIVEBACK_MAX": 0.10,
    "DEATH_GIVEBACK_PROFILE": (0.50, 0.30, 0.20, 0.00),

    # ---- named post-simulation transfers (fractions of simulated mass)
    "F_REVISION": 0.16,                       # peak_decline -> plateau (both metrics)
    "F_DECEL": (0.00, 0.03, 0.05, 0.07),      # continued_trend -> plateau
    "F_DEATH_RECORDING": 0.10,                # death reacceleration -> plateau
    # d_ref is only -0.06/week this run, so the +-THETA `continued_trend` band
    # ([-0.15, +0.03] for cases) reaches into genuinely FLAT territory that a
    # reader comparing the horizon week with "a shallow decline" would more
    # naturally call `plateau`.  The ambiguous mass is MEASURED from the
    # simulation (paths classified CT whose reported growth is within FLAT_BAND
    # of zero) and a declared share of it is moved.
    "FLAT_BAND": 0.03,
    "F_FLATBAND_SHARE": 0.50,
}

HORIZON_GAP_DAYS = None   # filled from the evidence blob (9, then 7, 7, 7)


# ===================================================================== helpers
def variance_split(sd, ac1, floor_ac1=-0.49, cap_ac1=-0.05):
    """Split the observed weekly-growth variance into a latent growth innovation
    sd and an observation-noise sd, using
        Var   = sigma_g^2 + 2 sigma_e^2
        Cov_1 = -sigma_e^2            (latent growth assumed near-white at lag 1)
    i.e. sigma_e^2 = -ac1 * Var.  ac1 is clipped into (floor, cap) so the split is
    well posed even if the small-sample estimate is extreme."""
    a = min(cap_ac1, max(floor_ac1, ac1))
    var = sd ** 2
    se2 = -a * var
    sg2 = max(var - 2 * se2, 1e-6)
    return math.sqrt(sg2), math.sqrt(se2), a


def kalman_llt(ylog, mu, phi, sg, se, g0_sd=0.15):
    """Local-linear-trend filter with AR(1) growth.
       state x = [level, growth];  level_t = level_{t-1} + growth_t
       growth_t = mu + phi (growth_{t-1} - mu) + eta,  eta ~ N(0, sg^2)
       obs      y_t = level_t + e_t,                   e   ~ N(0, se^2)
    Returns the filtered posterior mean and covariance of the final state."""
    F = np.array([[1.0, phi], [0.0, phi]])
    c = np.array([mu * (1 - phi), mu * (1 - phi)])
    Q = np.array([[sg ** 2, sg ** 2], [sg ** 2, sg ** 2]])
    H = np.array([[1.0, 0.0]])
    R = np.array([[se ** 2]])
    x = np.array([ylog[0], mu])
    Pm = np.array([[se ** 2, 0.0], [0.0, g0_sd ** 2]])
    for y in ylog[1:]:
        x = F @ x + c
        Pm = F @ Pm @ F.T + Q
        S = H @ Pm @ H.T + R
        K = Pm @ H.T @ np.linalg.inv(S)
        x = x + (K @ (np.array([y]) - H @ x)).ravel()
        Pm = (np.eye(2) - K @ H) @ Pm
    return x, Pm


def draw_mu(rng, n, d_ref, p):
    """Draw the forward 4-week mean weekly log-growth from the named mixture."""
    names = list(p["H_WEIGHTS"].keys())
    w = np.array([p["H_WEIGHTS"][k] for k in names], float)
    w = w / w.sum()
    comp = rng.choice(len(names), size=n, p=w)
    mu = np.empty(n)
    for i, k in enumerate(names):
        off = p["H_MU_OFFSET"][k]
        centre = d_ref if k == "cont" else (0.0 if off is None else off)
        m = comp == i
        mu[m] = rng.normal(centre, p["H_MU_SD"][k], m.sum())
    return mu, comp, names


def simulate(rng, p, st, n_paths):
    """Simulate reported weekly totals (in logs) at the four horizon week-ends.

    st carries, per metric: d_ref, the log of the reported anchor week, the
    observed anchor-week deviation S0, the Kalman posterior for (level, growth),
    and the (sigma_g, sigma_e) split.
    Returns reported weekly log-growths g[k] and the deviations S[k]."""
    steps = st["step_weeks"]          # [2/7 bridge, 1, 1, 1, 1]
    K = len(steps)
    phi = p["PHI_LATENT"]
    rho = p["RHO_BRIDGE"]

    # ---------------- cases: latent state
    c = st["cases"]
    mu_c, comp, names = draw_mu(rng, n_paths, c["d_ref"], p)
    L = rng.multivariate_normal(c["kf_mean"], c["kf_cov"], size=n_paths)
    lev_c, g_c = L[:, 0], L[:, 1]
    g_c_hist = [g_c.copy()]           # latent case growth, index 0 = anchor week
    ylog_c = np.empty((n_paths, K))
    sg_c, se_c = c["sigma_g"], c["sigma_e"]
    dev_c = c["anchor_week_log"] - lev_c      # realised anchor-week reporting deviation
    for k, h in enumerate(steps):
        ph = phi ** h
        q = sg_c * math.sqrt(max((1 - phi ** (2 * h)) / (1 - phi ** 2), 1e-9))
        g_c = mu_c + ph * (g_c - mu_c) + rng.normal(0.0, q, n_paths)
        up = rng.random(n_paths) < p["P_UP"] * h
        dn = rng.random(n_paths) < p["P_DN"] * h
        g_c = g_c + up * rng.uniform(p["UP_LO"], p["UP_HI"], n_paths) \
                  - dn * rng.uniform(p["DN_LO"], p["DN_HI"], n_paths)
        lev_c = lev_c + h * g_c
        if k == 0:   # bridge week: 5/7 of its reporting noise is shared with the anchor
            e = rho * dev_c + math.sqrt(max(1 - rho ** 2, 0)) * rng.normal(0.0, se_c, n_paths)
        else:
            e = rng.normal(0.0, se_c, n_paths)
        ylog_c[:, k] = lev_c + e
        g_c_hist.append(g_c.copy())

    # ---------------- deaths: own latent state, coupled to LAGGED LATENT case growth
    d = st["deaths"]
    mu_d, _, _ = draw_mu(rng, n_paths, d["d_ref"], p)
    Ld = rng.multivariate_normal(d["kf_mean"], d["kf_cov"], size=n_paths)
    lev_d, g_d = Ld[:, 0], Ld[:, 1]
    sg_d, se_d = d["sigma_g"], d["sigma_e"]
    lag = rng.choice([1, 2, 3], size=n_paths, p=list(p["LAG_P"]))
    gb_on = rng.random(n_paths) < p["DEATH_GIVEBACK_P"]
    gb_mag = gb_on * rng.uniform(0.0, p["DEATH_GIVEBACK_MAX"], n_paths)
    a = p["ALPHA_DEATH"]
    ylog_d = np.empty((n_paths, K))
    dev_d = d["anchor_week_log"] - lev_d
    gbp = list(p["DEATH_GIVEBACK_PROFILE"])
    for k, h in enumerate(steps):
        ph = phi ** h
        q = sg_d * math.sqrt(max((1 - phi ** (2 * h)) / (1 - phi ** 2), 1e-9))
        own = mu_d + ph * (g_d - mu_d) + rng.normal(0.0, q, n_paths)
        own = own + rng.normal(0.0, p["DEATH_SHOCK_SD"], n_paths)
        # lagged latent case growth: index (k+1-lag) into g_c_hist, floored at 0
        idx = np.clip(k + 1 - lag, 0, len(g_c_hist) - 1)
        src = np.choose(idx, g_c_hist)
        g_d = a * src + (1 - a) * own
        g_d = g_d - gb_mag * (gbp[k - 1] if 0 < k <= len(gbp) else 0.0)
        lev_d = lev_d + h * g_d
        if k == 0:
            e = rho * dev_d + math.sqrt(max(1 - rho ** 2, 0)) * rng.normal(0.0, se_d, n_paths)
        else:
            e = rng.normal(0.0, se_d, n_paths)
        ylog_d[:, k] = lev_d + e

    return {"cases": ylog_c, "deaths": ylog_d, "mu_comp": comp, "comp_names": names}


def classify(ylog, st_m, p, steps):
    """Classify each path at each horizon endpoint.  Returns (4, n) counts matrix
    rows ordered (continued_trend, plateau, peak_decline, reacceleration)."""
    n, Kc = ylog.shape
    K = Kc - 1                       # column 0 is the bridge week (ending 2026-10-04)
    d_ref = st_m["d_ref"]
    S0 = st_m["S0"]                  # OBSERVED deviation of the anchor week
    g = np.empty((n, K))
    for k in range(K):
        g[:, k] = (ylog[:, k + 1] - ylog[:, k]) / steps[k + 1]
    S = g - d_ref
    w = p["SUSTAIN_S0_WEIGHT"]
    S0_eff = w * S0 + (1.0 - w) * st_m["S0_latent"]
    prev = np.column_stack([np.full(n, S0_eff), S[:, :-1]])
    sust = 0.5 * (prev + S)
    thr_pd = p["SUSTAIN_FRAC_PD"] * p["THETA"]
    thr_re = p["SUSTAIN_FRAC_RE"] * p["THETA"]

    out = np.zeros((K, 4))
    flat = np.zeros(K)          # share of the WHOLE sample that is CT and ~flat
    for k in range(K):
        Sk, gk, sk = S[:, k], g[:, k], sust[:, k]
        pd_ = Sk < -p["THETA"]
        re_ = (Sk > p["THETA"]) & (gk > p["THETA_GROWTH"])
        pl_ = (Sk > p["THETA"]) & ~re_
        ct_ = ~(pd_ | re_ | pl_)
        if p["SUSTAIN_ON"]:
            bad_pd = pd_ & ~(sk < -thr_pd)
            bad_re = re_ & ~(sk > thr_re)
            pd_ = pd_ & ~bad_pd
            re_ = re_ & ~bad_re
            if p["UNSUST_PD_TO"] == "continued_trend":
                ct_ = ct_ | bad_pd
            else:
                pl_ = pl_ | bad_pd
            if p["UNSUST_RE_TO"] == "plateau":
                pl_ = pl_ | bad_re
            else:
                ct_ = ct_ | bad_re
        out[k] = [ct_.mean(), pl_.mean(), pd_.mean(), re_.mean()]
        flat[k] = (ct_ & (np.abs(gk) <= p["FLAT_BAND"])).mean()
    return out, g, flat


def adjust(base, metric, p, flat=None, log=None):
    """Apply the named fractional transfers in the fixed order (0) -> (1) -> (2) -> (3)."""
    res = base.copy()
    for k in range(res.shape[0]):
        ct, pl, pd_, re_ = res[k]
        # (0) flat-band boundary ambiguity: measured CT mass with |growth| <= FLAT_BAND
        if flat is not None:
            t = p["F_FLATBAND_SHARE"] * min(flat[k], ct)
            ct -= t
            pl += t
            if log is not None:
                log.append([metric, k + 1, "F_FLATBAND", "continued_trend->plateau", round(t, 4)])
        # (1) revision / artifact risk: an upward revision of recent days shallows
        #     an apparent steepening -> plateau, not continued_trend.
        t = p["F_REVISION"] * pd_
        pd_ -= t
        pl += t
        if log is not None:
            log.append([metric, k + 1, "F_REVISION", "peak_decline->plateau", round(t, 4)])
        # (2) structural deceleration of an already-declining EVD tail + new
        #     health zones arresting the aggregate decline.
        t = p["F_DECEL"][k] * ct
        ct -= t
        pl += t
        if log is not None:
            log.append([metric, k + 1, "F_DECEL", "continued_trend->plateau", round(t, 4)])
        # (3) deaths only: part of an up-classified death week is recording
        #     catch-up, not transmission.
        if metric == "deaths":
            t = p["F_DEATH_RECORDING"] * re_
            re_ -= t
            pl += t
            if log is not None:
                log.append([metric, k + 1, "F_DEATH_RECORDING", "reacceleration->plateau", round(t, 4)])
        res[k] = [ct, pl, pd_, re_]
    return res


def historical_base_rate(ev, p):
    """Apply the FILED classifier (THETA / THETA_GROWTH / sustain gate / flat band)
    to the observed weekly transitions already in the series.  This is the
    empirical base rate of `any_substantial_change` per week under exactly the
    definitions used for the forecast, and it is the calibration check on the
    filed level.  Expected values are reported for the flat-band share."""
    out = {}
    for metric, bkey, dkey in (("cases", "blocks_cases", "d_ref_cases"),
                               ("deaths", "blocks_deaths", "d_ref_deaths")):
        blks = [b for b in ev[bkey] if b]
        tot = [b["total"] for b in blks]                 # newest first
        d_ref = ev[dkey]
        g = [math.log(tot[i] / tot[i + 1]) for i in range(len(tot) - 1)]   # newest first
        S = [x - d_ref for x in g]
        lab, chg = [], 0.0
        for i in range(len(S) - 1):          # need a preceding week for the gate
            Sk, gk, Sp = S[i], g[i], S[i + 1]
            sk = 0.5 * (Sp + Sk)
            if Sk < -p["THETA"]:
                c = "peak_decline" if sk < -p["SUSTAIN_FRAC_PD"] * p["THETA"] else p["UNSUST_PD_TO"]
            elif Sk > p["THETA"] and gk > p["THETA_GROWTH"]:
                c = "reacceleration" if sk > p["SUSTAIN_FRAC_RE"] * p["THETA"] else p["UNSUST_RE_TO"]
            elif Sk > p["THETA"]:
                c = "plateau"
            else:
                c = "continued_trend"
            w = 1.0
            if c == "continued_trend" and abs(gk) <= p["FLAT_BAND"]:
                w = 1.0 - p["F_FLATBAND_SHARE"]          # half of a flat week reads as plateau
                chg += p["F_FLATBAND_SHARE"]
            if c != "continued_trend":
                chg += 1.0
            lab.append((blks[i]["end"], round(gk, 3), c, round(w, 2)))
        out[metric] = {"labels": lab, "n": len(lab),
                       "empirical_any_substantial_change": round(chg / len(lab), 3)}
    return out


def round_coherent(v):
    """Round to 2 dp and repair so the four regimes sum to exactly 1.00."""
    r = [round(x, 2) for x in v]
    diff = round(1.0 - sum(r), 2)
    if abs(diff) >= 0.005:
        i = int(np.argmax(v))
        r[i] = round(r[i] + diff, 2)
    return r


# ===================================================================== state build
def build_state(ev, p):
    anchor = date.fromisoformat(ev["anchor_date"])
    hz = [(h[0], date.fromisoformat(h[1]), h[2]) for h in ev["horizons"]]
    # bridge: anchor week-end (Fri 2026-10-02) -> week ending Sun 2026-10-04,
    # then four uniform 7-day steps to the four horizon week-ends.
    bridge_days = (hz[0][1] - timedelta(days=7) - anchor).days
    gaps = [bridge_days] + [7, 7, 7, 7]
    steps = [g / 7.0 for g in gaps]

    st = {"anchor": anchor, "horizons": hz, "step_weeks": steps, "gap_days": gaps}

    for metric, bkey, dkey, sdk, ack in (
        ("cases", "blocks_cases", "d_ref_cases", "sd_weekly_log_growth_cases", "lag1_autocorr_cases"),
        ("deaths", "blocks_deaths", "d_ref_deaths", "sd_weekly_log_growth_deaths", "lag1_autocorr_deaths"),
    ):
        blks = [b for b in ev[bkey] if b]
        tot = [b["total"] for b in blks]        # newest first
        d_ref = ev[dkey]
        sg, se, ac_used = variance_split(ev[sdk], ev[ack])
        ylog = [math.log(t) for t in tot[:p["NW_KF"]]][::-1]   # oldest first
        mu_kf = ev["mean_weekly_log_growth_8w_cases"] if metric == "cases" \
            else ev["mean_weekly_log_growth_8w_deaths"]
        xm, xc = kalman_llt(np.array(ylog), mu_kf, p["PHI_LATENT"], sg, se)
        st[metric] = {
            "d_ref": d_ref,
            "anchor_week_total": tot[0],
            "anchor_week_log": math.log(tot[0]),
            "prev_week_total": tot[1],
            "S0": math.log(tot[0] / tot[1]) - d_ref,
            "S0_latent": float(xm[1]) - d_ref,
            "sigma_g": sg, "sigma_e": se, "ac1_used": ac_used,
            "sd_obs_weekly_growth": ev[sdk],
            "kf_mean": xm.tolist(), "kf_cov": xc.tolist(),
            "kf_mu_nuisance": mu_kf,
            "latent_level_est": math.exp(xm[0]),
            "latent_growth_est": xm[1],
        }
    return st


# ===================================================================== sensitivity
def sensitivity(ev, base_p, st, n=80_000):
    variants = {}

    def run(tag, pp, stt=None):
        rng = np.random.default_rng(base_p["SEED"] + abs(hash(tag)) % 10_000)
        s = stt or st
        sim = simulate(rng, pp, s, n)
        row = {}
        for m in ("cases", "deaths"):
            c, _, fl = classify(sim[m], s[m], pp, s["step_weeks"])
            a = adjust(c, m, pp, fl)
            row[m] = [round(float(1 - x[0]), 3) for x in a]
        variants[tag] = row

    run("base", base_p)
    for w in (0.30, 0.60):
        pp = json.loads(json.dumps(base_p))
        pp["H_WEIGHTS"] = {"cont": w, "flatten": (1 - w) * 0.45,
                           "steepen": (1 - w) * 0.22, "reaccel": (1 - w) * 0.33}
        pp["H_MU_OFFSET"] = base_p["H_MU_OFFSET"]
        pp["H_MU_SD"] = base_p["H_MU_SD"]
        pp["F_DECEL"] = tuple(base_p["F_DECEL"])
        pp["DEATH_GIVEBACK_PROFILE"] = tuple(base_p["DEATH_GIVEBACK_PROFILE"])
        pp["LAG_P"] = tuple(base_p["LAG_P"])
        run(f"W_cont={w}", pp)
    for key, vals in (("THETA", (0.07, 0.12)),
                      ("THETA_GROWTH", (0.03, 0.10)),
                      ("PHI_LATENT", (0.25, 0.85)),
                      ("P_UP", (0.03, 0.14)),
                      ("ALPHA_DEATH", (0.40, 0.85)),
                      ("F_REVISION", (0.00, 0.30)),
                      ("SUSTAIN_S0_WEIGHT", (0.0, 1.0)),
                      ("SUSTAIN_FRAC_PD", (0.15, 0.7)),
                      ("SUSTAIN_FRAC_RE", (0.30, 1.0)),
                      ("UNSUST_PD_TO", ("plateau",))):
        for v in vals:
            pp = json.loads(json.dumps(base_p))
            pp[key] = v
            pp["F_DECEL"] = tuple(base_p["F_DECEL"])
            pp["DEATH_GIVEBACK_PROFILE"] = tuple(base_p["DEATH_GIVEBACK_PROFILE"])
            pp["LAG_P"] = tuple(base_p["LAG_P"])
            run(f"{key}={v}", pp)
    # sustain test off
    pp = json.loads(json.dumps(base_p)); pp["SUSTAIN_ON"] = False
    pp["F_DECEL"] = tuple(base_p["F_DECEL"]); pp["DEATH_GIVEBACK_PROFILE"] = tuple(base_p["DEATH_GIVEBACK_PROFILE"]); pp["LAG_P"] = tuple(base_p["LAG_P"])
    run("SUSTAIN_ON=False", pp)
    # no adjustments
    pp = json.loads(json.dumps(base_p))
    pp["F_REVISION"] = 0.0; pp["F_DECEL"] = (0, 0, 0, 0); pp["F_DEATH_RECORDING"] = 0.0
    pp["DEATH_GIVEBACK_PROFILE"] = tuple(base_p["DEATH_GIVEBACK_PROFILE"]); pp["LAG_P"] = tuple(base_p["LAG_P"])
    run("no_adjustments", pp)
    # observation noise off (all weekly movement treated as real) -- the 2026-09-29 posture
    pp = json.loads(json.dumps(base_p))
    pp["F_DECEL"] = tuple(base_p["F_DECEL"]); pp["DEATH_GIVEBACK_PROFILE"] = tuple(base_p["DEATH_GIVEBACK_PROFILE"]); pp["LAG_P"] = tuple(base_p["LAG_P"])
    st2 = json.loads(json.dumps(st, default=str))
    st2["step_weeks"] = st["step_weeks"]
    for m in ("cases", "deaths"):
        st2[m] = dict(st[m])
        sd = st[m]["sd_obs_weekly_growth"]
        st2[m]["sigma_e"] = 1e-6
        st2[m]["sigma_g"] = sd / math.sqrt(2)
    run("no_obs_noise", pp, st2)
    # alternative d_ref views
    for view in ("span_1w", "span_2w", "span_3w", "span_4w", "slope_4blk", "slope_5blk"):
        st3 = {"step_weeks": st["step_weeks"]}
        ok = True
        for m, vk in (("cases", "d_ref_views_cases"), ("deaths", "d_ref_views_deaths")):
            if view not in ev[vk]:
                ok = False
                break
            st3[m] = dict(st[m])
            st3[m]["d_ref"] = ev[vk][view]
            st3[m]["S0"] = math.log(st[m]["anchor_week_total"] / st[m]["prev_week_total"]) - ev[vk][view]
            st3[m]["S0_latent"] = st[m]["latent_growth_est"] - ev[vk][view]
        if ok:
            pp = json.loads(json.dumps(base_p))
            pp["F_DECEL"] = tuple(base_p["F_DECEL"]); pp["DEATH_GIVEBACK_PROFILE"] = tuple(base_p["DEATH_GIVEBACK_PROFILE"]); pp["LAG_P"] = tuple(base_p["LAG_P"])
            run(f"d_ref={view}", pp, st3)
    return variants


# ===================================================================== main
def main():
    ev = json.load(open(EV))
    st = build_state(ev, P)
    rng = np.random.default_rng(P["SEED"])

    print("anchor", ev["anchor_date"], ev["anchor"])
    print("horizons", ev["horizons"], "step_weeks", [round(x, 4) for x in st["step_weeks"]])
    for m in ("cases", "deaths"):
        s = st[m]
        print(f"\n[{m}] d_ref={s['d_ref']:+.4f} (x{math.exp(s['d_ref']):.4f}/wk)  "
              f"anchor week={s['anchor_week_total']}  prev={s['prev_week_total']}  S0={s['S0']:+.4f}")
        print(f"      obs sd(weekly log growth)={s['sd_obs_weekly_growth']:.3f}  ac1 used={s['ac1_used']:+.3f}"
              f"  -> sigma_g={s['sigma_g']:.4f}  sigma_e={s['sigma_e']:.4f}")
        print(f"      Kalman latent weekly level at anchor = {s['latent_level_est']:.1f} "
              f"(reported {s['anchor_week_total']}), latent growth = {s['latent_growth_est']:+.4f}/wk")

    sim = simulate(rng, P, st, P["N_PATHS"])

    results, bases, flats, glog = {}, {}, {}, []
    for m in ("cases", "deaths"):
        c, g, fl = classify(sim[m], st[m], P, st["step_weeks"])
        bases[m] = c
        flats[m] = fl
        results[m] = adjust(c, m, P, fl, glog)
        # calibration print: simulated sd of the one-week reported log growth
        print(f"\n[{m}] simulated sd of reported weekly log-growth by horizon = "
              + ", ".join(f"{g[:,k].std():.3f}" for k in range(4))
              + f"   (observed {st[m]['sd_obs_weekly_growth']:.3f})")
        print(f"[{m}] mean simulated reported growth by horizon: "
              + ", ".join(f"{g[:,k].mean():+.4f}" for k in range(4))
              + f"   (d_ref {st[m]['d_ref']:+.4f})")
        print(f"[{m}] measured flat-band mass inside continued_trend: "
              + ", ".join(f"{x:.3f}" for x in fl))
        print(f"[{m}] BASE   (CT, PL, PD, RE):")
        for k in range(4):
            print("   +%d  %.3f %.3f %.3f %.3f" % (k + 1, *c[k]))
        print(f"[{m}] ADJUSTED:")
        for k in range(4):
            print("   +%d  %.3f %.3f %.3f %.3f" % (k + 1, *results[m][k]))

    # -------------------------------------------------- CSV
    rows = []
    filed = {}
    for m in ("cases", "deaths"):
        filed[m] = []
        for k in range(4):
            ct, pl, pd_, re_ = round_coherent(results[m][k])
            anysub = round(pl + pd_ + re_, 2)
            if abs(ct + anysub - 1.0) >= 0.005:
                ct = round(1.0 - anysub, 2)
            filed[m].append({"continued_trend": ct, "any_substantial_change": anysub,
                             "plateau": pl, "peak_decline": pd_, "reacceleration": re_})
    order = ["continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"]
    anchor = ev["anchor_date"]
    for m in ("cases", "deaths"):
        for k, (tag, hd, dfa) in enumerate(ev["horizons"]):
            for e in order:
                rows.append([FORECAST_DATE.isoformat(), anchor, dfa, COUNTRY, m, e,
                             tag, hd, f"{filed[m][k][e]:.2f}"])
    os.makedirs(os.path.dirname(CSVOUT), exist_ok=True)
    with open(CSVOUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "country",
                    "metric", "event", "horizon", "horizon_date", "probability"])
        w.writerows(rows)
    print(f"\nwrote {CSVOUT}  ({len(rows)} data rows)")

    # -------------------------------------------------- self-checks
    print("\n--- SELF-CHECK ---")
    ok = True
    with open(CSVOUT) as f:
        rd = list(csv.reader(f))
    hdr = rd[0]
    exp_hdr = ["forecast_date", "anchor_date", "days_from_anchor", "country",
               "metric", "event", "horizon", "horizon_date", "probability"]
    c1 = hdr == exp_hdr
    c2 = len(rd) - 1 == 40
    print(f"header exact ................ {'PASS' if c1 else 'FAIL'}")
    print(f"40 data rows ................ {'PASS' if c2 else 'FAIL'} ({len(rd)-1})")
    ok &= c1 and c2
    vals = {}
    for r in rd[1:]:
        vals[(r[4], r[5], r[6])] = float(r[8])
        if r[3] != COUNTRY:
            ok = False
    bad = []
    for m in ("cases", "deaths"):
        for k in range(4):
            t = f"+{k+1}"
            ct, a = vals[(m, "continued_trend", t)], vals[(m, "any_substantial_change", t)]
            pl, pd_, re_ = vals[(m, "plateau", t)], vals[(m, "peak_decline", t)], vals[(m, "reacceleration", t)]
            if abs(ct + a - 1.0) > 0.011:
                bad.append(("sum1", m, t, ct + a))
            if abs(a - (pl + pd_ + re_)) > 0.011:
                bad.append(("decomp", m, t, a, pl + pd_ + re_))
            for x in (ct, a, pl, pd_, re_):
                if not (0.0 <= x <= 1.0):
                    bad.append(("range", m, t, x))
    print(f"coherence (sum=1, decomp, range) ... {'PASS' if not bad else 'FAIL ' + str(bad)}")
    ok &= not bad
    dfa_ok = all(int(r[2]) == (date.fromisoformat(r[7]) - date.fromisoformat(r[1])).days for r in rd[1:])
    sun_ok = all(date.fromisoformat(r[7]).weekday() == 6 and date.fromisoformat(r[7]) > FORECAST_DATE for r in rd[1:])
    print(f"days_from_anchor consistent . {'PASS' if dfa_ok else 'FAIL'}")
    print(f"horizons are Sundays > fd ... {'PASS' if sun_ok else 'FAIL'}")
    ok &= dfa_ok and sun_ok
    probs = [float(r[8]) for r in rd[1:]]
    print(f"min={min(probs):.2f} max={max(probs):.2f}")
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")

    # -------------------------------------------------- historical calibration
    hbr = historical_base_rate(ev, P)
    print("\n--- HISTORICAL BASE RATE under the filed classifier ---")
    for m, v in hbr.items():
        print(f"  {m}: empirical any_substantial_change per week = "
              f"{v['empirical_any_substantial_change']} over {v['n']} observed weeks")
        for row in v["labels"]:
            print("     ", row)

    # -------------------------------------------------- sensitivity
    print("\n--- SENSITIVITY: any_substantial_change (+1..+4) ---")
    sens = sensitivity(ev, P, st)
    for tag, row in sens.items():
        print(f"  {tag:24s} cases {row['cases']}   deaths {row['deaths']}")

    json.dump({
        "params": {k: (list(v) if isinstance(v, tuple) else v) for k, v in P.items()},
        "state": json.loads(json.dumps(st, default=str)),
        "base": {m: bases[m].tolist() for m in bases},
        "flat_band_mass": {m: flats[m].tolist() for m in flats},
        "adjusted": {m: results[m].tolist() for m in results},
        "filed": filed,
        "adjustment_log": glog,
        "sensitivity": sens,
        "historical_base_rate": hbr,
    }, open(SIMOUT, "w"), indent=1, default=str)
    print(f"\nwrote {SIMOUT}")


if __name__ == "__main__":
    main()
