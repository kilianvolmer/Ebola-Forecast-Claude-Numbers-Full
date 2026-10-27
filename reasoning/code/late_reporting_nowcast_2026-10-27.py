#!/usr/bin/env python3
"""
Late-reporting (backfill) nowcast for the most recent reporting week.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-10-27.

Writes forecasts/future_underreporting/2026-10-27_full.csv (18 rows, DRC only).

MODEL
-----
For an event (case by symptom-onset date, death by date of death) occurring on day
i of the cohort week, the delay from occurrence to FIRST appearance in an INSP
sitrep is a two-component mixture over events that are EVER reported:

    delay ~ (1 - w_slow) * Gamma(mean mu1, CV c1)      routine detect->confirm->publish
          +      w_slow  * Gamma(mean mu2, CV c2)      retrospective / batch pathway

A fraction w_never of TRUE events is never captured at all.  w_never is IMPORTED
verbatim from the dedicated permanent-undercount estimator (forecasts/underreporting/)
and is NOT estimated here: this task owns only the recoverable-delay part.

The report that closes week +k has a data cut at day  cut_k = 6 + 7k - L, with
publication lag L ~ U(LAG_LO, LAG_HI).  Onset days inside the week are weighted by
the within-week occurrence growth r.

    C_k = (1 - w_never) * SUM_i weight_i * F_delay(cut_k - i)

    unreported_this_week      = 1 - C_0
    late_report_fraction(+k)  = C_k - C_{k-1}
    still_unreported(+k)      = 1 - C_k

Every parameter is DRAWN, so the published intervals are genuine delay uncertainty,
not Poisson noise.  The three coherence identities hold EXACTLY on every sample
path, so the published marginal quantiles inherit  still_k non-increasing in k  and
still_k <= unreported_this_week  at every quantile level.

Every judgement call below is a named constant carrying the evidence it rests on.
Evidence arithmetic: reasoning/code/late_reporting_evidence_2026-10-27.py
Write-up:            reasoning/2026-10-27_future-underreporting-full.md
Interpreter:         /usr/bin/python3.13
"""
import csv
import hashlib
import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"
UNDERREP_DIR = ROOT / "forecasts/underreporting"
OUT_CSV = ROOT / "forecasts/future_underreporting/2026-10-27_full.csv"
OUT_JSON = ROOT / "reasoning/code/_late_params_2026-10-27.json"

FORECAST_DATE = date(2026, 10, 27)         # pipeline runtime contract
INFO_CUTOFF = "2026-10-27T00:00Z"          # shared issue time
N_DRAWS = 400_000
SEED = 20261027

# =====================================================================
# JUDGEMENT CALLS  (each argued in reasoning/2026-10-27_future-underreporting-full.md)
# =====================================================================

# Values carried from the 2026-10-20 run, for the attribution block below.
PRIOR = dict(cases=dict(w_slow=0.172, mu1=7.6), deaths=dict(w_slow=0.392, mu1=5.4))
PRIOR_R = 0.99
PRIOR_P_CUT = {6: 1.00}          # last run observed its own closing report

PARAMS = {
    "cases": dict(
        # --- mu1: routine onset -> detection -> confirmation -> publication ---
        # 7.6 d at the 2026-10-20 run -> 7.8 d.  The congestion gauge turned back up,
        # and this time it is measured with NO imputed day on either side:
        #   * like-for-like Mon-Sat gauge (mean isolation stock / Mon-Sat confirmations)
        #     1.944 (wk 10-04) -> 2.568 (10-11) -> 2.349 (10-18) -> 2.555 (10-25).
        #     Week on week the pending pool is up 15.2% (913.8 -> 1052.8) while
        #     confirmations are up only 5.9% (389 -> 412).  Both halves move the
        #     CONGESTING way -- the mirror image of last week.
        #   * the isolation stock set a series maximum inside the cohort week
        #     (1130 on 2026-10-22; the previous high was 1066 on 2026-10-06), and
        #     every one of the six observed days is above the whole of the previous
        #     week's range (1029/1041/1091/1130/1018/1008 vs 899..937).
        # Brakes (why +0.2 d and not a full +0.4 d revert):
        #   * I have now been wrong about this gauge in BOTH directions (the
        #     2026-10-13 run read a rise that was an artefact; the 2026-10-20 run read
        #     a fall that has not persisted).  The Mon-Sat path 1.944 / 2.568 / 2.349 /
        #     2.555 oscillates about ~2.35 with no trend, so one step is weak evidence.
        #   * Beesley et al. (2022) counsel against chasing short runs of movement in
        #     an indirectly identified parameter.
        #   * the case report-date flow is FLAT (68.7/day over the six observed days
        #     against 69.4/day last week, -1.1%), which is not what a pipeline seizing
        #     up usually looks like on the confirmation side.
        # Band WIDENED (5.8-10.2 -> 5.8-10.6): the cohort week is 6/7 rather than 7/7,
        # so there is one day less information, and the gauge's demonstrated
        # oscillation is itself a source of parameter uncertainty.
        mu1_med=7.8, mu1_lo90=5.8, mu1_hi90=10.6, c1=0.65,
        # --- mu2: retrospective / batch pathway --- held; no new evidence on its length
        mu2_med=24.0, mu2_lo90=15.0, mu2_hi90=36.0, c2=0.50,
        # --- w_slow: weight on the lumpy retrospective pathway ---
        # 0.172 -> 0.178, sd 0.078 -> 0.086.
        # Up slightly, and the sd gives back last week's narrowing:
        #   * like-for-like Mon-Sat case CV 0.200 (wk 10-18) -> 0.215 (cohort week),
        #     against 0.252 for the week ending 10-04.  Slightly rougher, mid-range.
        #   * the weekend-merge decomposition that justified last week's unusually low
        #     reading (merged CV 0.060) CANNOT be computed this week -- the cohort week
        #     has no Sunday -- so the single strongest argument for a narrow sd is
        #     simply unavailable, and the Sat/Sun cadence has now inverted twice
        #     (Sat/Mon-Fri 1.564 on 10-03, 0.573 on 10-17, 1.358 on 10-24).
        #   * the pending pool is at a series high, which raises the probability of a
        #     later batch release out of it.
        # Brakes (why only +0.006):
        #   * the dump detector still flags 0.0% of mass at 4 and 8 weeks; the last
        #     flagged dump is 94 days old; the cohort week's largest day (Sat 10-24,
        #     +88) has ratio 1.443 and excess 27, failing BOTH thresholds;
        #   * the vintage step is clean for a THIRD consecutive week -- 51 documented
        #     cells and aggregates re-checked against the 2026-10-20 write-up,
        #     0 restatements, 0 newly missing;
        #   * no new INSP sitrep re-issue for three weeks (outdated_INSP_reports.csv
        #     still 5 entries, last moved 2026-10-05, 22 days ago) and no new
        #     github/parser conflict since 2026-10-11.
        w_slow_mean=0.178, w_slow_sd=0.086,
    ),
    "deaths": dict(
        # 5.4 -> 5.6 d: the same gauge move as the case channel, same brakes, same
        # proportional size.  The pending-pool measure is shared between the metrics.
        mu1_med=5.6, mu1_lo90=3.3, mu1_hi90=8.4, c1=0.70,
        mu2_med=20.5, mu2_lo90=13.0, mu2_hi90=31.5, c2=0.55,
        # 0.392 -> 0.435 (sd 0.108 -> 0.124).  THE LARGEST SINGLE MOVE IN THIS RUN.
        # A sustained retrospective death-attribution episode is running inside the
        # cohort week, and it is diffuse rather than lumpy -- which is exactly the
        # pathway w_slow parameterises:
        #  (i) the report-date death:case ratio JUMPED to 239/412 = 0.580 over the six
        #      observed days, against 0.455 last week and a six-week range of
        #      0.455-0.503.  It is not an artefact of the one externally disputed day:
        #      dropping 2026-10-24 entirely leaves 201/324 = 0.620 over five days.
        #  (ii) the cumulative apparent CFR drifted +0.000678/day across the cohort
        #      week (0.4818 -> 0.4858).  Every reading in this series until now has sat
        #      inside the +/-0.0006/day band the 2026-10-20 run documented; this is the
        #      FIRST reading outside it, and it is positive -- deaths are being added
        #      faster than the case denominator they attach to, which is the signature
        #      of deaths being attributed back onto OLDER case cohorts.
        #  (iii) the resolved-outcome CFR deaths/(deaths+recovered) REVERSED,
        #      0.6435 -> 0.6445 (+0.0011), after -0.0037 last week and -0.0027 the week
        #      before.  Both of the brakes whose improvement justified last week's cut
        #      have stopped improving.
        #  (iv) recoveries per day fell 23.0 -> 20.0, so the reversal in (iii) is not
        #      merely a recovery-recording artefact in the denominator.
        # Brakes (why 0.435 and not higher):
        #   * the elevation is SMOOTH, not a dump: Mon-Sat death CV 0.141, below both
        #     last week's 0.146 and the 8-week median of 0.161; the detector flags 0.0%
        #     at 4 and 8 weeks and the cohort week's largest death day (Mon 10-19, +44)
        #     has ratio 1.419 / excess 13.  A single large batch would have argued for
        #     a much bigger move;
        #   * the unresolved share of confirmed cases fell FASTER than last week
        #     (-0.0051 vs -0.0020), so outcome recording overall has sped up, not
        #     slowed;
        #   * an alternative reading of the same facts is that a death backlog is being
        #     CLEARED, which would imply a faster pipeline ahead rather than a heavier
        #     tail.  That reading is given weight through the widened sd rather than
        #     through the mean (see the uncertainties section of the write-up).
        # Structural floor, unchanged: 59% of confirmed Ebola deaths occur OUTSIDE an
        # ETU (CDC MMWR 75(35), 10 Sep 2026), so death ascertainment keeps a heavier
        # retrospective pathway than case confirmation in any week.
        w_slow_mean=0.435, w_slow_sd=0.124,
    ),
}

# --- within-week occurrence growth r (weekly factor) -------------------------
# Four views (evidence script, section 3.1c).  The cohort week is 6/7, so the
# one-week and four-on-four views use the FLAT Sunday completion (see COMPLETION
# below); the Mon-Sat and two-week views use no imputed day at all.
#   one week, completed   cases 480.7/486 = 0.989     deaths 278.8/221 = 1.262
#   Mon-Sat like-for-like cases 412/389   = 1.059     deaths 239/180   = 1.328
#   two-week Mon-Sat      cases           = 1.048/wk  deaths           = 1.128/wk
#   four-on-four          cases 1916.7/2016 -> 0.987/wk  deaths 956.8/974 -> 0.996/wk
# The CASE views bracket 1.00 tightly (0.987-1.059), so r = 1.00, up from 0.99.
# The DEATH views all point above 1.0, but that is read as REPORT-DATE backfill
# (see the death w_slow note above), not as occurrence growth; treating it as growth
# would double-count the same observation against w_slow.  r is shared, as in every
# earlier run.  The headline moves by <= 0.006 across the whole band, so this is a
# soft judgement for the CSV and a hard one only for the implied-count arithmetic.
R_MED, R_LO90, R_HI90 = 1.00, 0.87, 1.14

# --- report availability -----------------------------------------------------
# Day 0 = Mon 2026-10-19.  INSP publishes daily; the report closing week +k has data
# cut 6 + 7k - L, L ~ U(0.5, 2.0) d, so for k >= 1 the cuts are ~11.75, 18.75, 25.75,
# 32.75.
# For k = 0 the mixture RETURNS: anchor_date (2026-10-24) is one day BEFORE
# current_week_ending (2026-10-25), so the report that closes the cohort week -- the
# one expected to be N164 dated 2026-10-25 -- is NOT in the repository.
# Evidence that it nonetheless exists, i.e. that the horizon-0 cut is day 6:
#   * sitrep numbering is unbroken and exactly daily from N148 (2026-10-09) to N163
#     (2026-10-24) -- sixteen consecutive reports, no missing number or date;
#   * both of the last two Sundays WERE published and are in the feed: N150
#     (2026-10-11, independently corroborated by UKHSA at 9066) and N157 (2026-10-18);
#   * ECDC's page updated Mon 2026-10-26 16:30 carries "data up until 24 October",
#     but on the previous Monday (19 Oct) it likewise carried data only up until
#     17 October although the 2026-10-18 sitrep demonstrably existed.  ECDC's two-day
#     Monday lag is therefore UNINFORMATIVE about whether a 2026-10-25 sitrep exists,
#     and no weight is placed on it either way.
# P(day 6) is set slightly above the 0.90 the 2026-10-13 run used, because the daily
# run is now sixteen reports long and two consecutive Sundays have been confirmed.
P_CUT = {6: 0.93, 5: 0.07}                # horizon-0 data-cut day -> probability
LAG_LO, LAG_HI = 0.5, 2.0                 # publication lag L ~ U(lo, hi) days, carried

# --- completion of the cohort week's missing Sunday (implied counts only) -----
# The CSV carries fractions and does not depend on this; it enters only the
# implied-count arithmetic and the r views above.
# The 2026-10-20 run's lesson was to refit day-of-week factors on a SHORT window.
# Doing so this week produces a BIMODAL estimate of the Sunday factor: the two
# Sundays before 2026-10-11 ran at 0.880 and 0.827 of their week's Mon-Sat mean, the
# two after at 1.408 and 1.496.  This cohort week's Saturday (+88 = 1.358x its own
# Mon-Fri mean) resembles the OLD regime (Sat 2026-10-03: 1.564x) and not the
# inverted one (Sat 2026-10-17: 0.573x).  With the two regimes pulling opposite ways,
# the central completion uses a FLAT Sunday (factor 1.00), which sits between them,
# and the long-window (0.852) and recent-two (1.452) estimates are carried as a
# RANGE.  Cases 470.5 / 480.7 / 511.7; deaths 278.9 / 278.8 / 294.8.
SUNDAY_FACTOR_CENTRAL = 1.00
SUNDAY_FACTOR_RANGE = (0.852, 1.452)

# --- permanent never-captured fraction: IMPORTED, not fitted -----------------
# Prefer a same-date file from the dedicated undercount estimator if it exists;
# otherwise fall back to the newest in-repo one and inflate its sd for staleness.
# (Five other forecasting agents run concurrently in this tree, so which file is
# present is resolved AT RUN TIME and recorded in the output below and in the
# write-up, pinned by md5.)
WNEVER_SRC_PREFERRED = "2026-10-27_full.csv"
WNEVER_SD_INFLATION_PER_WEEK_STALE = 1.15

# =====================================================================


def load_frame():
    """anchor, cohort week and horizon grid, re-derived from the series itself."""
    rows = list(csv.DictReader(DAILY.open()))
    cum = []
    for r in rows:
        c = r["national_cumulative_confirmed_cases"]
        d_ = r["national_cumulative_confirmed_deaths"]
        if c or d_:
            cum.append((date.fromisoformat(r["date"]),
                        int(c) if c else None, int(d_) if d_ else None))
    cum.sort()
    anchor_date = cum[-1][0]
    anchor_cases = [v for _, v, _ in cum if v is not None][-1]
    anchor_deaths = [v for _, _, v in cum if v is not None][-1]
    cwe = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
    assert cwe.weekday() == 6 and cwe <= FORECAST_DATE
    cws = cwe - timedelta(days=6)
    n_flow_obs = max(0, min((anchor_date - cws).days + 1, 7))
    n_resolved = sum(1 for k, c_, d_ in cum
                     if cws <= k <= cwe and (c_ is not None or d_ is not None))
    return dict(anchor_date=anchor_date, anchor_cases=anchor_cases,
                anchor_deaths=anchor_deaths, current_week_ending=cwe,
                n_flow_obs=n_flow_obs, n_resolved=n_resolved,
                horizons={k: cwe + timedelta(days=7 * k) for k in range(5)})


def read_wnever_file(src, anchor_date):
    """Parse one underreporting CSV into the w_never prior, with staleness widening."""
    out = {}
    for r in csv.DictReader(src.open()):
        if r["country"] == "DRC" and r["quantity"] == "underreporting_rate":
            stale_days = (anchor_date - date.fromisoformat(r["anchor_date"])).days
            weeks = max(0.0, stale_days / 7.0)
            infl = WNEVER_SD_INFLATION_PER_WEEK_STALE ** weeks
            sd = (float(r["hi90"]) - float(r["lo90"])) / 3.29   # normal-equivalent sd
            out[r["metric"]] = dict(mean=float(r["median"]), sd=sd * infl, raw_sd=sd,
                                    anchor=r["anchor_date"], stale_days=stale_days,
                                    inflation=infl, lo90=float(r["lo90"]),
                                    hi90=float(r["hi90"]))
    return out


def load_wnever(anchor_date):
    """Import the permanent never-captured fraction from the dedicated estimator."""
    src = UNDERREP_DIR / WNEVER_SRC_PREFERRED
    if not src.exists():
        src = sorted(UNDERREP_DIR.glob("*_full.csv"))[-1]
    md5 = hashlib.md5(src.read_bytes()).hexdigest()
    return src, md5, read_wnever_file(src, anchor_date)


def lognormal_draws(rng, med, lo90, hi90, n):
    """Lognormal matched to a median and a 90% interval."""
    s = (np.log(hi90) - np.log(lo90)) / (2 * 1.6448536269514722)
    return np.exp(np.log(med) + s * rng.standard_normal(n))


def beta_draws(rng, mean, sd, n):
    """Beta matched to a mean and sd (clipped normal if the moments are infeasible)."""
    v = sd ** 2
    m = min(max(mean, 1e-6), 1 - 1e-6)
    if v >= m * (1 - m):
        return np.clip(rng.normal(mean, sd, n), 1e-6, 1 - 1e-6)
    k = m * (1 - m) / v - 1
    return rng.beta(m * k, (1 - m) * k, n)


def gamma_cdf(x, mean, cv):
    """P(Gamma(mean, cv) <= x), vectorised over x / mean / cv."""
    shape = 1.0 / cv ** 2
    scale = mean * cv ** 2
    return stats.gamma.cdf(np.maximum(x, 0.0), a=shape, scale=scale)


def draw_cut0(rng, n, pcut=None):
    """Horizon-0 data-cut day, drawn from the supplied cut-day distribution."""
    pcut = P_CUT if pcut is None else pcut
    u = rng.random(n)
    days = sorted(pcut, reverse=True)
    out = np.full(n, float(days[-1]))
    acc = 0.0
    for dd in days:
        lo, hi = acc, acc + pcut[dd]
        out[(u >= lo) & (u < hi)] = float(dd)
        acc = hi
    return out


def weekly_pmf(p, r, cut0=None, lag=(LAG_LO + LAG_HI) / 2, nweeks=6):
    """q_j at central parameters: P(first reported in report-week j), ever-reported."""
    if cut0 is None:
        cut0 = sum(day * pr for day, pr in P_CUT.items())   # expected horizon-0 cut
    w = np.array([r ** (j / 7.0) for j in range(7)])
    w /= w.sum()
    qs, prev = [], 0.0
    for k in range(nweeks):
        cut = (cut0 if k == 0 else 6.0 + 7.0 * k) - lag
        F = ((1 - p["w_slow_mean"]) * gamma_cdf(cut - np.arange(7), p["mu1_med"], p["c1"])
             + p["w_slow_mean"] * gamma_cdf(cut - np.arange(7), p["mu2_med"], p["c2"]))
        c = float((w * F).sum())
        qs.append(c - prev)
        prev = c
    return qs


def run(metric, wnever, rng, params=None, r_override=None, cut0_override=None,
        pcut_override=None, verbose=True):
    p = params or PARAMS[metric]
    n = N_DRAWS

    mu1 = lognormal_draws(rng, p["mu1_med"], p["mu1_lo90"], p["mu1_hi90"], n)
    mu2 = lognormal_draws(rng, p["mu2_med"], p["mu2_lo90"], p["mu2_hi90"], n)
    w_slow = beta_draws(rng, p["w_slow_mean"], p["w_slow_sd"], n)
    wn = beta_draws(rng, wnever[metric]["mean"], wnever[metric]["sd"], n)
    r = (lognormal_draws(rng, R_MED, R_LO90, R_HI90, n) if r_override is None
         else np.full(n, float(r_override)))
    lag = rng.uniform(LAG_LO, LAG_HI, n)
    if cut0_override is not None:
        cut0_day = np.full(n, float(cut0_override))
    else:
        cut0_day = draw_cut0(rng, n, pcut_override)

    i = np.arange(7)[:, None]                 # onset day inside the cohort week
    wts = r[None, :] ** (i / 7.0)
    wts = wts / wts.sum(axis=0, keepdims=True)

    C = np.empty((5, n))
    for k in range(5):
        cut = (cut0_day if k == 0 else np.full(n, 6.0 + 7.0 * k)) - lag
        avail = cut[None, :] - i
        F = ((1.0 - w_slow)[None, :] * gamma_cdf(avail, mu1[None, :], p["c1"])
             + w_slow[None, :] * gamma_cdf(avail, mu2[None, :], p["c2"]))
        C[k] = (1.0 - wn) * (wts * F).sum(axis=0)
    C = np.maximum.accumulate(C, axis=0)      # pathwise monotone cumulation

    unrep = 1.0 - C[0]
    late = {k: C[k] - C[k - 1] for k in range(1, 5)}
    still = {k: 1.0 - C[k] for k in range(1, 5)}
    md = (1 - w_slow) * mu1 + w_slow * mu2

    if verbose:
        qs = weekly_pmf(p, R_MED)
        print(f"\n--- DRC {metric} ---")
        print(f"  central: mu1={p['mu1_med']} c1={p['c1']}  mu2={p['mu2_med']} c2={p['c2']}  "
              f"w_slow={p['w_slow_mean']} (sd {p['w_slow_sd']})  implied mean delay "
              f"{(1-p['w_slow_mean'])*p['mu1_med'] + p['w_slow_mean']*p['mu2_med']:.2f} d")
        print(f"  MC mean delay: median {np.median(md):.2f} d  "
              f"90% {np.percentile(md,5):.2f}-{np.percentile(md,95):.2f}")
        print("  weekly PMF q_j (ever-reported, central params): "
              + "  ".join(f"q{j}={v:.3f}" for j, v in enumerate(qs)))
        print(f"  w_never: mean {wnever[metric]['mean']:.3f} sd {wnever[metric]['sd']:.4f} "
              f"(raw {wnever[metric]['raw_sd']:.4f} x{wnever[metric]['inflation']:.3f}) "
              f"-> realised median {np.median(wn):.3f}")
        print("  C_k medians: " + "  ".join(f"C{k}={np.median(C[k]):.3f}" for k in range(5)))

    return dict(C=C, unrep=unrep, late=late, still=still, wn=wn, md=md,
                qs=weekly_pmf(p, R_MED))


QLEVELS = [("lo90", 5), ("lo80", 10), ("lo70", 15), ("lo60", 20), ("lo50", 25),
           ("lo40", 30), ("lo30", 35), ("lo20", 40), ("lo10", 45), ("median", 50),
           ("hi10", 55), ("hi20", 60), ("hi30", 65), ("hi40", 70), ("hi50", 75),
           ("hi60", 80), ("hi70", 85), ("hi80", 90), ("hi90", 95)]

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
          "horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,"
          "median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90").split(",")


def qrow(sample):
    q = np.percentile(sample, [lv for _, lv in QLEVELS])
    q = np.clip(q, 0.0, 1.0)
    q = np.maximum.accumulate(q)      # exact ascending order after rounding
    return [f"{v:.3f}" for v in q]


def cohort_flow(frame):
    """Report-date flow in the cohort week, completed for the missing Sunday."""
    rows = {date.fromisoformat(r["date"]): r for r in csv.DictReader(DAILY.open())}
    cwe = frame["current_week_ending"]
    cws = cwe - timedelta(days=6)
    obs_end = max(k for k in rows if k <= cwe
                  and rows[k]["national_cumulative_confirmed_cases"])
    n_obs = (obs_end - cws).days + 1
    out = {}
    for metric, col in (("cases", "national_cumulative_confirmed_cases"),
                        ("deaths", "national_cumulative_confirmed_deaths")):
        hi = int(rows[obs_end][col])
        lo = int(rows[cws - timedelta(days=1)][col])
        obs = hi - lo
        per_day = obs / n_obs
        out[metric] = dict(observed=obs, observed_days=n_obs,
                           completed=obs + SUNDAY_FACTOR_CENTRAL * per_day if n_obs == 6 else obs,
                           lo=obs + SUNDAY_FACTOR_RANGE[0] * per_day if n_obs == 6 else obs,
                           hi=obs + SUNDAY_FACTOR_RANGE[1] * per_day if n_obs == 6 else obs)
    return out, obs_end, n_obs


def main():
    rng = np.random.default_rng(SEED)
    frame = load_frame()
    src, md5, wnever = load_wnever(frame["anchor_date"])

    print(f"forecast_date        = {FORECAST_DATE}   (info cutoff {INFO_CUTOFF})")
    print(f"anchor_date          = {frame['anchor_date']}  cases {frame['anchor_cases']}  "
          f"deaths {frame['anchor_deaths']}")
    print(f"current_week_ending  = {frame['current_week_ending']}  "
          f"(cohort {frame['current_week_ending'] - timedelta(days=6)} .. "
          f"{frame['current_week_ending']}: {frame['n_flow_obs']}/7 days of FLOW observed "
          f"by cumulative differencing, {frame['n_resolved']}/7 resolvable into "
          f"single-day increments)")
    print(f"anchor_date == current_week_ending ? "
          f"{frame['anchor_date'] == frame['current_week_ending']}  "
          f"-> horizon-0 report NOT observed; P(cut day) = {P_CUT}")
    print("horizons             = "
          + "  ".join(f"+{k} {frame['horizons'][k]}" for k in range(1, 5)))
    print(f"w_never imported from forecasts/underreporting/{src.name} (md5 {md5})")
    print(f"   its anchor {wnever['cases']['anchor']}, {wnever['cases']['stale_days']} d behind "
          f"this run's anchor; sd inflation x{wnever['cases']['inflation']:.3f}; "
          f"medians cases {wnever['cases']['mean']:.3f} deaths {wnever['deaths']['mean']:.3f}")
    print(f"draws = {N_DRAWS}  seed = {SEED}  r = {R_MED} (90% {R_LO90}-{R_HI90})")

    rows, res = [], {}
    for metric in ("cases", "deaths"):
        res[metric] = run(metric, wnever, rng)
        base = [str(FORECAST_DATE), str(frame["anchor_date"]),
                str(frame["current_week_ending"]), "DRC", metric]
        rows.append(base + ["unreported_this_week", "0", str(frame["horizons"][0])]
                    + qrow(res[metric]["unrep"]))
        for k in range(1, 5):
            rows.append(base + ["late_report_fraction", f"+{k}", str(frame["horizons"][k])]
                        + qrow(res[metric]["late"][k]))
        for k in range(1, 5):
            rows.append(base + ["still_unreported_fraction", f"+{k}", str(frame["horizons"][k])]
                        + qrow(res[metric]["still"][k]))

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(HEADER)
        w.writerows(rows)
    print(f"\nwrote {OUT_CSV.relative_to(ROOT)}  ({len(rows)} data rows)")

    # ------------------------------- diagnostics, medians and identities ------
    summary = {}
    print("\n=== Published medians ===")
    for metric in ("cases", "deaths"):
        r_ = res[metric]
        u = float(np.median(r_["unrep"]))
        lt = [float(np.median(r_["late"][k])) for k in range(1, 5)]
        sl = [float(np.median(r_["still"][k])) for k in range(1, 5)]
        print(f"  {metric:6s} unreported_this_week {u:.3f} "
              f"(50% {np.percentile(r_['unrep'],25):.3f}-{np.percentile(r_['unrep'],75):.3f}, "
              f"90% {np.percentile(r_['unrep'],5):.3f}-{np.percentile(r_['unrep'],95):.3f})")
        print(f"         late  +1..+4 {' '.join(f'{v:.3f}' for v in lt)}")
        print(f"         still +1..+4 {' '.join(f'{v:.3f}' for v in sl)}")
        print(f"         median identity: sum(late)+still_+4 = {sum(lt)+sl[3]:.3f} "
              f"vs unreported {u:.3f}  (gap {sum(lt)+sl[3]-u:+.3f})")
        for k in range(1, 5):
            print(f"           still_+{k} vs unreported - sum(late<=+{k}): "
                  f"{sl[k-1]:.3f} vs {u - sum(lt[:k]):.3f}  (gap {sl[k-1]-(u-sum(lt[:k])):+.3f})")
        recoverable = sum(lt)
        print(f"         recoverable share (sum late +1..+4) = {recoverable:.3f}; "
              f"of it, {100*sum(lt[:2])/recoverable:.0f}% arrives within two weeks")
        print(f"         bridge: still_+4 {sl[3]:.3f} = permanent (imported, realised median) "
              f"{np.median(r_['wn']):.3f} + pipeline-beyond-+4 {sl[3]-np.median(r_['wn']):.3f}")
        summary[metric] = dict(unreported=u, late=lt, still=sl, recoverable=recoverable,
                               wnever_realised_median=float(np.median(r_["wn"])),
                               mean_delay_median=float(np.median(r_["md"])),
                               mean_delay_lo90=float(np.percentile(r_["md"], 5)),
                               mean_delay_hi90=float(np.percentile(r_["md"], 95)),
                               q=r_["qs"],
                               C_med=[float(np.median(r_["C"][k])) for k in range(5)],
                               unrep_lo90=float(np.percentile(r_["unrep"], 5)),
                               unrep_hi90=float(np.percentile(r_["unrep"], 95)),
                               unrep_lo50=float(np.percentile(r_["unrep"], 25)),
                               unrep_hi50=float(np.percentile(r_["unrep"], 75)))

    # ------------------------------------------------ sensitivity of the headline
    print("\n=== Sensitivity of unreported_this_week (common RNG stream) ===")
    sens = {}
    for label, kw in (("r = 0.87", dict(r_override=0.87)),
                      ("r = 1.00 (published)", dict(r_override=1.00)),
                      ("r = 1.14", dict(r_override=1.14)),
                      ("cut = day 6 with certainty", dict(cut0_override=6)),
                      ("cut = day 5 with certainty", dict(cut0_override=5)),
                      ("published 0.93/0.07 cut mixture", dict(pcut_override=P_CUT)),
                      ("a 0.80/0.20 cut mixture", dict(pcut_override={6: 0.80, 5: 0.20}))):
        g = np.random.default_rng(SEED + 7)
        row = {}
        for metric in ("cases", "deaths"):
            row[metric] = float(np.median(run(metric, wnever, g, verbose=False, **kw)["unrep"]))
        sens[label] = row
        print(f"  {label:38s} cases {row['cases']:.4f}   deaths {row['deaths']:.4f}")

    # ------------------------------- attribution of this week's parameter revision
    print("\n=== Attribution of the 2026-10-20 -> 2026-10-27 parameter revision ===")
    attrib = {}
    variants = {
        "published (this run)": {},
        "w_slow held at 2026-10-20": {m: dict(PARAMS[m], w_slow_mean=PRIOR[m]["w_slow"])
                                      for m in PARAMS},
        "mu1 held at 2026-10-20": {m: dict(PARAMS[m], mu1_med=PRIOR[m]["mu1"])
                                   for m in PARAMS},
        "2026-10-20 params entirely": {m: dict(PARAMS[m], w_slow_mean=PRIOR[m]["w_slow"],
                                               mu1_med=PRIOR[m]["mu1"]) for m in PARAMS},
    }
    for label, pset in variants.items():
        g = np.random.default_rng(SEED + 7)
        row = {}
        for metric in ("cases", "deaths"):
            row[metric] = float(np.median(
                run(metric, wnever, g, params=pset.get(metric), verbose=False)["unrep"]))
        attrib[label] = row
        base = attrib["published (this run)"]
        print(f"  {label:32s} cases {row['cases']:.4f} ({row['cases']-base['cases']:+.4f})"
              f"   deaths {row['deaths']:.4f} ({row['deaths']-base['deaths']:+.4f})")
    # and the structural change: the horizon-0 cut is a mixture again
    g = np.random.default_rng(SEED + 7)
    full_prior = {}
    for metric in ("cases", "deaths"):
        pset = dict(PARAMS[metric], w_slow_mean=PRIOR[metric]["w_slow"],
                    mu1_med=PRIOR[metric]["mu1"])
        full_prior[metric] = float(np.median(
            run(metric, wnever, g, params=pset, r_override=PRIOR_R,
                pcut_override=PRIOR_P_CUT, verbose=False)["unrep"]))
    print(f"  {'2026-10-20 params + r + certain cut':32s} cases {full_prior['cases']:.4f} "
          f"({full_prior['cases']-attrib['published (this run)']['cases']:+.4f})"
          f"   deaths {full_prior['deaths']:.4f} "
          f"({full_prior['deaths']-attrib['published (this run)']['deaths']:+.4f})")
    attrib["2026-10-20 params + r + certain cut"] = full_prior

    # --------------------------------------- week-on-week decomposition of the move
    print("\n=== Week-on-week decomposition (prior params/prior w_never -> published) ===")
    prior_wn_src = UNDERREP_DIR / "2026-10-20_full.csv"
    prior_wn = read_wnever_file(prior_wn_src, frame["anchor_date"])
    # the sd the 2026-10-20 run itself used: that file was same-anchor for it, so its
    # inflation was x1.000.  Isolating it measures what THIS run's staleness widening
    # is worth, separately from the delay parameters.
    prior_wn_uninflated = {m: dict(v, sd=v["raw_sd"], inflation=1.0)
                           for m, v in prior_wn.items()}
    decomp = {}
    for label, (pset, wnset, rr, pc) in {
        "prior params + prior w_never (as published 10-20)": (
            {m: dict(PARAMS[m], w_slow_mean=PRIOR[m]["w_slow"], mu1_med=PRIOR[m]["mu1"])
             for m in PARAMS}, prior_wn_uninflated, PRIOR_R, PRIOR_P_CUT),
        "new params/r/cut + un-inflated w_never": ({}, prior_wn_uninflated, None, None),
        "new params/r/cut + this run's imported w_never (published)":
            ({}, wnever, None, None),
    }.items():
        g = np.random.default_rng(SEED + 11)
        row = {}
        for metric in ("cases", "deaths"):
            out = run(metric, wnset, g, params=pset.get(metric), r_override=rr,
                      pcut_override=pc, verbose=False)
            row[metric] = dict(unrep=float(np.median(out["unrep"])),
                               still4=float(np.median(out["still"][4])),
                               recoverable=float(sum(np.median(out["late"][k])
                                                     for k in range(1, 5))))
        decomp[label] = row
        print(f"  {label:50s} cases {row['cases']['unrep']:.4f} / "
              f"{row['cases']['still4']:.4f} / {row['cases']['recoverable']:.4f}   "
              f"deaths {row['deaths']['unrep']:.4f} / {row['deaths']['still4']:.4f} / "
              f"{row['deaths']['recoverable']:.4f}")

    # ------------------------------------------------------------ implied counts
    print("\n=== Implied counts (context only; the CSV carries fractions) ===")
    flow, obs_end, n_obs = cohort_flow(frame)
    print(f"  cohort-week report-date flow, {n_obs}/7 days observed to {obs_end}: "
          f"{flow['cases']['observed']} cases / {flow['deaths']['observed']} deaths; "
          f"completed (Sunday factor {SUNDAY_FACTOR_CENTRAL}) to "
          f"{flow['cases']['completed']:.1f} / {flow['deaths']['completed']:.1f} "
          f"(range {flow['cases']['lo']:.0f}-{flow['cases']['hi']:.0f} / "
          f"{flow['deaths']['lo']:.0f}-{flow['deaths']['hi']:.0f})")
    implied = {}
    for metric in ("cases", "deaths"):
        q = summary[metric]["q"]
        M = sum(q[k] * R_MED ** (-k) for k in range(len(q)))
        onem = 1 - summary[metric]["wnever_realised_median"]
        n_true = flow[metric]["completed"] / (M * onem)
        lt = summary[metric]["late"]
        print(f"  {metric:6s} M = sum_k q_k r^-k = {M:.3f}; (1-w_never) median = {onem:.3f}"
              f"  ->  N_true(cohort week) ~ {n_true:.0f}")
        print(f"         on time ~{n_true*(1-summary[metric]['unreported']):.0f}; late +1..+4 ~"
              + " / ".join(f"{n_true*v:.0f}" for v in lt)
              + f"  (total late ~{n_true*sum(lt):.0f});"
              f" still missing at +4 ~{n_true*summary[metric]['still'][3]:.0f}, of which "
              f"~{n_true*summary[metric]['wnever_realised_median']:.0f} permanently")
        implied[metric] = dict(M=M, n_true=n_true, flow=flow[metric],
                               late_counts=[n_true * v for v in lt],
                               ontime=n_true * (1 - summary[metric]["unreported"]))
    print(f"  implied CFR on the true cohorts: "
          f"{implied['deaths']['n_true']/implied['cases']['n_true']:.3f} "
          f"(benchmark true-infection CFR p_bench = 0.390 carried from "
          f"reasoning/2026-09-15_underreporting-full.md)")

    OUT_JSON.write_text(json.dumps(dict(
        forecast_date=str(FORECAST_DATE), info_cutoff=INFO_CUTOFF, seed=SEED,
        draws=N_DRAWS, params=PARAMS, r=[R_MED, R_LO90, R_HI90], p_cut=P_CUT,
        lag=[LAG_LO, LAG_HI], frame={k: str(v) for k, v in frame.items()},
        sunday_factor=[SUNDAY_FACTOR_CENTRAL, *SUNDAY_FACTOR_RANGE],
        wnever_source=src.name, wnever_md5=md5, wnever=wnever,
        summary=summary, sensitivity=sens, attribution=attrib, decomposition=decomp,
        implied=implied), indent=1, default=str))
    print(f"\nwrote {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
