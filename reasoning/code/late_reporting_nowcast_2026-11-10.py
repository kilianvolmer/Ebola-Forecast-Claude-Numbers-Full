#!/usr/bin/env python3
"""
Late-reporting (backfill) nowcast for the most recent reporting week.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-11-10.

Writes forecasts/future_underreporting/2026-11-10_full.csv (18 rows, DRC only).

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
Evidence arithmetic: reasoning/code/late_reporting_evidence_2026-11-10.py
Write-up:            reasoning/2026-11-10_future-underreporting-full.md
Interpreter:         /usr/bin/python3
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
OUT_CSV = ROOT / "forecasts/future_underreporting/2026-11-10_full.csv"
OUT_JSON = ROOT / "reasoning/code/_late_params_2026-11-10.json"

FORECAST_DATE = date(2026, 11, 10)         # pipeline runtime contract
INFO_CUTOFF = "2026-11-10T00:00Z"          # shared issue time
N_DRAWS = 400_000
SEED = 20261110

# =====================================================================
# JUDGEMENT CALLS  (each argued in reasoning/2026-11-10_future-underreporting-full.md)
# =====================================================================

# Values carried from the 2026-11-03 run, for the attribution block below.
PRIOR = dict(cases=dict(w_slow=0.172, mu1=7.8, w_slow_sd=0.081),
             deaths=dict(w_slow=0.418, mu1=5.6, w_slow_sd=0.128))
PRIOR_R = 1.00
PRIOR_P_CUT = {6: 0.96, 5: 0.04}

PARAMS = {
    "cases": dict(
        # --- mu1: routine onset -> detection -> confirmation -> publication ---
        # HELD at 7.8 d (band 5.8-10.6 held), for a SECOND week, and this time against
        # a gauge that moved.  Like-for-like Mon-Sat the congestion gauge went
        # 2.486 -> 2.643 (+6.3%), its highest reading on that measure.  But the move is
        # entirely the DENOMINATOR:
        #     the pending pool, measured on the Tue-Sat window that is complete on BOTH
        #     sides (2026-11-02 has no row at all), goes 1014.2 -> 1025.6, i.e. +1.1%;
        #     confirmations go 407 -> 388, i.e. -4.7%.
        # A falling confirmation count with a flat pool is exactly what a declining
        # epidemic looks like, and this run already reads that decline as r = 0.98
        # (below).  Lengthening mu1 as well would price the SAME observation twice.
        # The level (last five Mon-Sat readings average 2.52, against 1.944 for the week
        # ending 10-04) is already what 7.8 d encodes.
        # Beesley et al. (2022) counsel against chasing short runs of movement in an
        # indirectly identified parameter; this gauge has now been misread in both
        # directions in this series.
        mu1_med=7.8, mu1_lo90=5.8, mu1_hi90=10.6, c1=0.65,
        # --- mu2: retrospective / batch pathway --- held; no new evidence on its length
        mu2_med=24.0, mu2_lo90=15.0, mu2_hi90=36.0, c2=0.50,
        # --- w_slow: weight on the lumpy retrospective pathway ---
        # 0.172 -> 0.168, sd 0.081 -> 0.086.  A small further cut on convergent
        # external and structural evidence, with the sd given back to its 2026-10-27
        # level because this run's OWN measurement of the cohort week is weaker.
        # Cut (five independent readings, all pointing down):
        #   * the lumpy-backfill detector flags 0.0% at BOTH 4 and 8 weeks, and the
        #     cohort week's largest resolvable single day (+75, Fri 2026-11-06) has
        #     ratio 1.154 / excess +10 against its trailing 7-day median -- the WEAKEST
        #     cohort maximum in this series (1.209 last week, 1.443 the week before).
        #     The last flagged dump is 108 days before the anchor;
        #   * the one event in the last month that could have been a dump has resolved
        #     AGAINST being one.  The 2026-11-03 run recorded the 2026-10-30 death cell
        #     as blank after the parser returned 5372 (non-monotone) and warned that, if
        #     substantiated, it would be a +346 single-day death step and "a clear dump
        #     flag".  The GitHub mirror has since supplied 5058 and the pipeline retained
        #     it: the realised 10-29 -> 10-30 -> 10-31 path is +32 / +45.  No dump;
        #   * the vintage step is clean for a FIFTH consecutive week -- 52 documented
        #     cells and aggregates re-checked against the 2026-11-03 write-up, 0
        #     restatements -- and the only back-fill is that 10-30 recovery;
        #   * no new INSP sitrep re-issue for a FIFTH week (outdated_INSP_reports.csv
        #     still 5 entries, last moved 33 days before the anchor), and the single new
        #     github/parser conflict since 2026-10-31 is 2026-11-06, where the two
        #     sources differ by ONE case (10878 vs 10879);
        #   * FIVE further independent external exact corroborations on both metrics,
        #     zero disagreements: ECDC's dated updates at 2026-11-01 (10532/5126),
        #     11-03 (10668/5198), 11-04 (10741/5230) and 11-07 (10920/5323), and UKHSA
        #     week 44 at 11-01 (10532/5126).  UKHSA additionally states the week-44
        #     increment as "confirmed cases rose by 472 and confirmed deaths by 239",
        #     which is exactly this file's cumulative-boundary difference for the week
        #     ending 2026-11-01.  The mirror now runs only 1 day behind the anchor, so
        #     4 of the 5 ingested cohort-week days are mirror-corroborated.
        # Brakes (why only -0.004, and why the sd WIDENS back to 0.086):
        #   * the whole 2026-11-02 ROW is absent from the series -- a larger feed event
        #     than last week's single rejected cell -- so the cohort week resolves into
        #     only 4 single-day increments plus one merged 2-day block;
        #   * measured like-for-like on the Wed-Sat sub-block that both weeks resolve,
        #     case dispersion ROSE 0.188 -> 0.240 (series of five: 0.193 / 0.231 /
        #     0.246 / 0.188 / 0.240);
        #   * decisively for the sd: the specific reason the 2026-11-03 run NARROWED it
        #     (0.086 -> 0.081) was that the Sat/Sun cadence "IS a stable estimable
        #     feature after all", on three consecutive Sunday factors 1.408/1.496/1.398.
        #     The very next Sunday printed 0.958.  That narrowing was bought with a
        #     claim the data have now refuted, so it is given back in full.
        w_slow_mean=0.168, w_slow_sd=0.086,
    ),
    "deaths": dict(
        # HELD at 5.6 d: the pending-pool gauge is shared between the metrics, and the
        # case note above applies unchanged.
        mu1_med=5.6, mu1_lo90=3.3, mu1_hi90=8.4, c1=0.70,
        mu2_med=20.5, mu2_lo90=13.0, mu2_hi90=31.5, c2=0.55,
        # 0.418 -> 0.404 (sd 0.128 HELD).  A third week of decay in the retrospective
        # death-attribution episode, and a further ~54% give-back of the 0.026 that
        # still separated the parameter from its pre-episode 0.392.
        # What has now retraced:
        #   * the report-date death:case ratio, the ONE signal that had not retraced
        #     last week, now has: Mon-Sat 0.580 -> 0.531 -> 0.508, against a six-week
        #     pre-episode band of 0.455-0.503 (mean 0.481).  The completed week ending
        #     2026-11-01 came in at 0.506 on all seven days, against 0.561 for the week
        #     ending 10-25.  The two-week pooled Mon-Sat ratio is 0.519 (it was 0.556);
        #   * the cumulative apparent CFR drift is inside the +/-0.0006/day band for a
        #     second and third reading: +0.000572 (wk to 10-25) -> +0.000132 (wk to
        #     11-01) -> +0.000125/day (cohort week);
        #   * the resolved-outcome CFR deaths/(deaths+recovered) is flat: -0.00152 then
        #     +0.00023, i.e. no further deterioration.
        # Why the cut is again PARTIAL and the floor stays well above 0.392:
        #   * 0.508 is still ABOVE the top of the pre-episode band (0.503), and the
        #     three-week pooled Mon-Sat ratio is 0.540;
        #   * the cumulative-CFR drift is positive for a FOURTH consecutive week after
        #     alternating sign for five, so deaths are still being attributed back onto
        #     older case cohorts, only slowly;
        #   * recoveries per day fell 23.3 -> 17.7 Mon-Sat and the unresolved share of
        #     confirmed cases stopped falling (-0.00321 -> -0.00089).  Outcome
        #     ascertainment slowed this week, which is a reason NOT to read the flat
        #     resolved-outcome CFR as a clean all-clear;
        #   * the structural floor is unchanged.  59% of confirmed Ebola deaths occur
        #     OUTSIDE an ETU (CDC MMWR 75(35), 10 Sep 2026) and UKHSA week 44 (published
        #     5 Nov 2026) puts the contact-tracing rate at 84.0%, still far below the
        #     >95% target.  Deaths reaching the count by post-mortem confirmation and
        #     retrospective attribution keep a heavier slow pathway than case
        #     confirmation in any week.
        # sd HELD at 0.128: the evidential base for the decay is now three weeks (a
        # real strengthening), but it is offset by the cohort week again resolving only
        # 4 of 6 death days into single increments (32, 37, 35, 21 -> CV 0.228, the
        # HIGHEST of the five testable Wed-Sat blocks), and by the two readings of the
        # episode -- a genuinely heavier retrospective tail versus a death backlog being
        # CLEARED -- still being inseparable on the permitted evidence.
        w_slow_mean=0.404, w_slow_sd=0.128,
    ),
}

# --- within-week occurrence growth r (weekly factor) -------------------------
# Four views (evidence script, section 3.1c).  The cohort week is 6/7, so the
# one-week and four-on-four views use the Sunday completion below; the Mon-Sat and
# two-week views use no imputed day at all.
#   one week, completed       cases 460.4/472   = 0.975   deaths 231.8/239 = 0.970
#   Mon-Sat like-for-like     cases 388/407     = 0.953   deaths 197/216   = 0.912
#   two weeks Mon-Sat         cases (388/412)^.5= 0.970   deaths           = 0.908
#   four on the previous four cases (1926.4/1808)^.25 = 1.016  deaths      = 1.029
# The CASE views span 0.953-1.016 with mean 0.979, and three of the four sit below
# 1.00, so r moves 1.00 -> 0.98.  (The sole view above 1.00 is the four-week one,
# which is dominated by the 10-25 spike week.)  The death views straddle 1.0
# (0.908-1.029); as in every earlier run r is shared and case-led, because reading
# the death report-date moves as occurrence growth would double-count the same
# observation against w_slow.  The headline moves by <= 0.006 across the whole band
# (sensitivity block below), so this is a soft judgement for the CSV and a hard one
# only for the implied counts.
R_MED, R_LO90, R_HI90 = 0.98, 0.85, 1.12

# --- report availability -----------------------------------------------------
# Day 0 = Mon 2026-11-02.  INSP publishes daily; the report closing week +k has data
# cut 6 + 7k - L, L ~ U(0.5, 2.0) d, so for k >= 1 the cuts are ~11.75, 18.75, 25.75,
# 32.75.
# For k = 0: anchor_date (2026-11-07) is one day BEFORE current_week_ending
# (2026-11-08), so the report that closes the cohort week -- expected to be N178 dated
# 2026-11-08 -- is NOT in the repository.  Evidence that the cut is nonetheless day 6:
#   * sitrep numbering is daily and unbroken on every recorded point from N148 =
#     2026-10-09 to N177 = 2026-11-07: thirty consecutive daily reports, every number
#     matching its date offset exactly;
#   * FOUR consecutive Sundays are now confirmed published and in the feed: N150
#     (10-11), N157 (10-18), N164 (10-25) and N171 (11-01);
#   * the 2026-11-03 run made this exact bet at P = 0.96 for N171 and it RESOLVED
#     CORRECTLY -- the series now carries 2026-11-01 at 10532/5126, and BOTH UKHSA
#     week 44 and ECDC's 3 Nov update independently report that pair "as of 1 November
#     2026".  That is two correct horizon-0 bets in a row (0.93 then 0.96).
# So P(day 6) rises 0.96 -> 0.97.  The residual is not smaller because the chain from
# "INSP published it" to "this repository holds it" demonstrably broke again this week:
# sitrep N172 dated 2026-11-02 must exist (N170 = 10-31 and N176 = 11-06 leave no gap)
# yet the series has NO ROW for 2026-11-02 at all.  Horizon 0 is defined on publication
# rather than on ingest, which is why the residual shrinks rather than grows, but the
# event is a standing reminder that the two are not the same.
P_CUT = {6: 0.97, 5: 0.03}                # horizon-0 data-cut day -> probability
LAG_LO, LAG_HI = 0.5, 2.0                 # publication lag L ~ U(lo, hi) days, carried

# --- completion of the cohort week's missing Sunday (implied counts only) -----
# The CSV carries fractions and does not depend on this; it enters only the
# implied-count arithmetic and the r views above.
# The 2026-11-03 run declared this resolved -- "three consecutive observations of the
# new regime beat a regime last seen four weeks ago" -- and set 1.40 / 1.32.  The very
# next Sunday printed 0.958 / 0.639.  The full record of the Sunday factor (Sunday
# increment / its own week's Mon-Sat mean) is now:
#   cases  0.880, 0.827, 1.408, 1.496, 1.398, 0.958   mean 1.161, sd 0.304
#   deaths 0.817, 1.074, 1.436, 1.367, 1.155, 0.639   mean 1.081, sd 0.309
# There is no regime; there is an oscillation with a mean a little above 1.  The
# central factors are therefore the six-observation means shrunk 25% toward 1.0, and
# the carried range covers the whole observed span on both metrics.
SUNDAY_FACTOR = dict(cases=1.12, deaths=1.06)
SUNDAY_FACTOR_RANGE = (0.70, 1.50)

# --- permanent never-captured fraction: IMPORTED, not fitted -----------------
# Prefer a same-date file from the dedicated undercount estimator if it exists;
# otherwise fall back to the newest in-repo one and inflate its sd for staleness.
# (Five other forecasting agents run concurrently in this tree, so which file is
# present is resolved AT RUN TIME and recorded in the output below and in the
# write-up, pinned by md5.)
WNEVER_SRC_PREFERRED = "2026-11-10_full.csv"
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
    n_rows = sum(1 for k, c_, d_ in cum
                 if cws <= k <= cwe and (c_ is not None or d_ is not None))
    return dict(anchor_date=anchor_date, anchor_cases=anchor_cases,
                anchor_deaths=anchor_deaths, current_week_ending=cwe,
                n_flow_obs=n_flow_obs, n_rows=n_rows,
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
    out = {}
    for metric, col in (("cases", "national_cumulative_confirmed_cases"),
                        ("deaths", "national_cumulative_confirmed_deaths")):
        obs_end = max(k for k in rows if k <= cwe and rows[k][col])
        n_obs = (obs_end - cws).days + 1
        hi = int(rows[obs_end][col])
        # left boundary: the latest row strictly before the cohort week with a value
        lb = max(k for k in rows if k < cws and rows[k][col])
        lo = int(rows[lb][col])
        obs = hi - lo
        per_day = obs / n_obs
        sf = SUNDAY_FACTOR[metric]
        out[metric] = dict(
            observed=obs, observed_days=n_obs, obs_end=str(obs_end), left_bound=str(lb),
            completed=obs + sf * per_day if n_obs == 6 else obs,
            lo=obs + SUNDAY_FACTOR_RANGE[0] * per_day if n_obs == 6 else obs,
            hi=obs + SUNDAY_FACTOR_RANGE[1] * per_day if n_obs == 6 else obs)
    return out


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
          f"by cumulative differencing, {frame['n_rows']}/7 rows present)")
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
    for label, kw in (("r = 0.85", dict(r_override=0.85)),
                      ("r = 0.98 (published)", dict(r_override=0.98)),
                      ("r = 1.12", dict(r_override=1.12)),
                      ("cut = day 6 with certainty", dict(cut0_override=6)),
                      ("cut = day 5 with certainty", dict(cut0_override=5)),
                      ("published 0.97/0.03 cut mixture", dict(pcut_override=P_CUT)),
                      ("last run's 0.96/0.04 mixture", dict(pcut_override=PRIOR_P_CUT))):
        g = np.random.default_rng(SEED + 7)
        row = {}
        for metric in ("cases", "deaths"):
            row[metric] = float(np.median(run(metric, wnever, g, verbose=False, **kw)["unrep"]))
        sens[label] = row
        print(f"  {label:38s} cases {row['cases']:.4f}   deaths {row['deaths']:.4f}")

    # ------------------------------- attribution of this week's parameter revision
    print("\n=== Attribution of the 2026-11-03 -> 2026-11-10 parameter revision ===")
    attrib = {}
    variants = {
        "published (this run)": {},
        "w_slow held at 2026-11-03": {m: dict(PARAMS[m], w_slow_mean=PRIOR[m]["w_slow"],
                                              w_slow_sd=PRIOR[m]["w_slow_sd"])
                                      for m in PARAMS},
        "2026-11-03 params entirely": {m: dict(PARAMS[m], w_slow_mean=PRIOR[m]["w_slow"],
                                               w_slow_sd=PRIOR[m]["w_slow_sd"],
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
        print(f"  {label:34s} cases {row['cases']:.4f} ({row['cases']-base['cases']:+.4f})"
              f"   deaths {row['deaths']:.4f} ({row['deaths']-base['deaths']:+.4f})")
    g = np.random.default_rng(SEED + 7)
    full_prior = {}
    for metric in ("cases", "deaths"):
        pset = dict(PARAMS[metric], w_slow_mean=PRIOR[metric]["w_slow"],
                    w_slow_sd=PRIOR[metric]["w_slow_sd"], mu1_med=PRIOR[metric]["mu1"])
        full_prior[metric] = float(np.median(
            run(metric, wnever, g, params=pset, r_override=PRIOR_R,
                pcut_override=PRIOR_P_CUT, verbose=False)["unrep"]))
    print(f"  {'2026-11-03 params + r + its cut':34s} cases {full_prior['cases']:.4f} "
          f"({full_prior['cases']-attrib['published (this run)']['cases']:+.4f})"
          f"   deaths {full_prior['deaths']:.4f} "
          f"({full_prior['deaths']-attrib['published (this run)']['deaths']:+.4f})")
    attrib["2026-11-03 params + r + its cut"] = full_prior

    # --------------------------------------- week-on-week decomposition of the move
    print("\n=== Week-on-week decomposition (prior params/prior w_never -> published) ===")
    prior_wn_src = UNDERREP_DIR / "2026-11-03_full.csv"
    prior_wn = read_wnever_file(prior_wn_src, frame["anchor_date"])
    # The sd the 2026-11-03 run itself used: that file was same-anchor for it, so its
    # inflation was x1.000.  Isolating it measures what THIS run's staleness widening
    # (if any) is worth, separately from the delay parameters.
    prior_wn_uninflated = {m: dict(v, sd=v["raw_sd"], inflation=1.0)
                           for m, v in prior_wn.items()}
    decomp = {}
    for label, (pset, wnset, rr, pc) in {
        "prior params + prior w_never (as published 11-03)": (
            {m: dict(PARAMS[m], w_slow_mean=PRIOR[m]["w_slow"],
                     w_slow_sd=PRIOR[m]["w_slow_sd"], mu1_med=PRIOR[m]["mu1"])
             for m in PARAMS}, prior_wn_uninflated, PRIOR_R, PRIOR_P_CUT),
        "new params/r/cut + un-inflated 11-03 w_never": ({}, prior_wn_uninflated, None, None),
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
        print(f"  {label:58s} cases {row['cases']['unrep']:.4f} / "
              f"{row['cases']['still4']:.4f} / {row['cases']['recoverable']:.4f}   "
              f"deaths {row['deaths']['unrep']:.4f} / {row['deaths']['still4']:.4f} / "
              f"{row['deaths']['recoverable']:.4f}")

    # ------------------------------------------------------------ implied counts
    print("\n=== Implied counts (context only; the CSV carries fractions) ===")
    flow = cohort_flow(frame)
    for metric in ("cases", "deaths"):
        f = flow[metric]
        print(f"  {metric:6s} report-date flow {f['observed_days']}/7 days "
              f"{f['left_bound']} -> {f['obs_end']}: {f['observed']}; completed "
              f"(Sunday factor {SUNDAY_FACTOR[metric]}) to {f['completed']:.1f}  "
              f"(range {f['lo']:.0f}-{f['hi']:.0f})")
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
        sunday_factor=SUNDAY_FACTOR, sunday_range=list(SUNDAY_FACTOR_RANGE),
        wnever_source=src.name, wnever_md5=md5, wnever=wnever,
        summary=summary, sensitivity=sens, attribution=attrib, decomposition=decomp,
        implied=implied), indent=1, default=str))
    print(f"\nwrote {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
