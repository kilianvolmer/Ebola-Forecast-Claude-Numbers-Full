#!/usr/bin/env python3
"""
Late-reporting (backfill) nowcast for the most recent reporting week.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-11-17.

Writes forecasts/future_underreporting/2026-11-17_full.csv (18 rows, DRC only).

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
Evidence arithmetic: reasoning/code/late_reporting_evidence_2026-11-17.py
Write-up:            reasoning/2026-11-17_future-underreporting-full.md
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
OUT_CSV = ROOT / "forecasts/future_underreporting/2026-11-17_full.csv"
OUT_JSON = ROOT / "reasoning/code/_late_params_2026-11-17.json"

FORECAST_DATE = date(2026, 11, 17)         # pipeline runtime contract
INFO_CUTOFF = "2026-11-17T00:00Z"          # shared issue time
N_DRAWS = 400_000
SEED = 20261117

# =====================================================================
# JUDGEMENT CALLS  (each argued in reasoning/2026-11-17_future-underreporting-full.md)
# =====================================================================

# Values carried from the 2026-11-10 run, for the attribution block below.
PRIOR = dict(cases=dict(w_slow=0.168, mu1=7.8, w_slow_sd=0.086),
             deaths=dict(w_slow=0.404, mu1=5.6, w_slow_sd=0.128))
PRIOR_R = 0.98
PRIOR_P_CUT = {6: 0.97, 5: 0.03}

PARAMS = {
    "cases": dict(
        # --- mu1: routine onset -> detection -> confirmation -> publication ---
        # 7.8 -> 8.2 d, band 5.8-10.6 -> 5.9-11.4.  The first move in three runs, and
        # the first week in which the congestion gauge moves in its NUMERATOR.
        #   Mon-Sat gauge (mean isolation stock / confirmations) 2.643 -> 3.274, +23.9%;
        #   the pending pool is +23.2% Mon-Sat, +35.2% on the Tue-Sat window and +46.1%
        #   on the Wed-Sat window that is complete on BOTH sides (1018.0 -> 1487.5),
        #   while confirmations are flat (-0.5% Mon-Sat, +4.0% Wed-Sat).
        #   The isolation stock set a new series maximum of 1681 (2026-11-14) against a
        #   previous maximum of 1130, i.e. +49%.
        # Last week the same gauge rose and mu1 was HELD because the whole move was the
        # denominator; that test now points the other way, so the hold lapses.
        # Why the move is only ~a quarter of what the gauge says.  A naive Little's-law
        # reading of the Wed-Sat window (pool x1.461, throughput x1.040) would multiply
        # the mean waiting time by 1.40, i.e. mu1 ~ 10.9 d.  Three brakes:
        #   * the pool counts SUSPECTS, most of whom are never confirmed.  A widening
        #     alert net raises the stock without lengthening the delay for true cases,
        #     and national_suspected_cases_under_investigation -- the only gauge of
        #     testing volume -- has had no value since 2026-08-04, now 102 days stale,
        #     so the case-finding/testing scale-up confounder is unobservable;
        #   * the daily readings are extraordinarily erratic: 651, 981, 1676, 1538,
        #     1055, 1681, a CV of 0.339 against 0.029 in the week before.  A weekly mean
        #     built on that is poorly determined;
        #   * every direct measure of the CONFIRMATION channel improved: case dispersion
        #     is the LOWEST of the five testable 6-day Mon-Sat blocks (0.175 against
        #     0.252/0.200/0.215/0.200), the dump detector is 0.0% at both 4 and 8 weeks,
        #     the vintage step is clean for a sixth week, and the case flow is flat.
        # Beesley et al. (2022) counsel against chasing short runs of movement in an
        # indirectly identified parameter; a quarter-weight move with the upper tail of
        # the band opened to 11.4 d (which carries the full Little's-law reading) is the
        # form that counsel takes here.
        mu1_med=8.2, mu1_lo90=5.9, mu1_hi90=11.4, c1=0.65,
        # --- mu2: retrospective / batch pathway --- held; this week's new evidence
        # (section 3.7) bears on the WEIGHT of that pathway, not on its length, which
        # remains unmeasurable here.
        mu2_med=24.0, mu2_lo90=15.0, mu2_hi90=36.0, c2=0.50,
        # --- w_slow: weight on the lumpy retrospective pathway ---
        # 0.168 -> 0.172 (back to the 2026-11-03 level), sd 0.086 -> 0.090.
        # The cut made last week is given back because the reading it was built on has
        # been REFUTED.  The 2026-11-10 run treated the 2026-10-30 / N169 parser
        # conflict as "the one event in the last month that could have been a dump has
        # resolved AGAINST being one" and counted it among five readings behind the cut.
        # In fact:
        #   parser(N169) 5372 - github 5058 = EXACTLY 314 deaths, and ECDC's dated
        #   update of 3 November 2026 states that, following data harmonisation, the
        #   31 October situation report ADDED 314 deaths to the cumulative totals, all
        #   from Ituri, and that the 1 and 2 November reports did not reflect them.
        # So there WAS a retrospective batch in the published sitrep; INSP withdrew it
        # and this repository's monotonicity filter removed it.  The same ECDC update
        # states that "Data reported by DRC on confirmed cases and deaths are under
        # continuous review and harmonisation" -- cases included.
        # The move is only +0.004, and not more, because the other four readings behind
        # last week's cut have all STRENGTHENED and they are case-channel readings,
        # whereas the batch was deaths:
        #   * case dispersion 0.175, the lowest of the five testable 6-day Mon-Sat
        #     blocks, and the cohort-week maximum (+83, Wed 11-11) has ratio 1.186 /
        #     excess +13 against its trailing 7-day median -- no flag;
        #   * dump detector 0.0% at 4 and 8 weeks on both metrics;
        #   * SIXTH consecutive clean vintage step: 65 documented cells and aggregates
        #     re-checked against the 2026-11-10 write-up, 0 restatements, 0 new absences;
        #   * sixth week with no INSP sitrep re-issue (log still 5 entries, last moved
        #     40 days before the anchor), ZERO new github/parser conflicts, and the
        #     mirror now reaches the anchor itself so NO cohort-week day is parser-only;
        #   * six further exact external corroborations on both metrics (ECDC dated
        #     updates for data up to 8, 9, 10, 11 and 14 November), zero disagreements.
        # sd 0.086 -> 0.090: the published feed is now known to be capable of a batch
        # that this repository's series does not show, and the dispersion statistic is
        # blind to that failure mode by construction.
        w_slow_mean=0.172, w_slow_sd=0.090,
    ),
    "deaths": dict(
        # 5.6 -> 5.9 d (band 3.3-8.4 -> 3.4-8.9): the pending-pool gauge is shared
        # between the metrics and the case note above applies unchanged.
        mu1_med=5.9, mu1_lo90=3.4, mu1_hi90=8.9, c1=0.70,
        mu2_med=20.5, mu2_lo90=13.0, mu2_hi90=31.5, c2=0.55,
        # 0.404 -> 0.448 (sd 0.128 -> 0.142).  The largest single-week move this series
        # has made on this parameter, and the first one driven by an EXTERNALLY
        # DOCUMENTED, QUANTIFIED retrospective batch rather than by a ratio.
        # Construction: a full give-back of the two cuts made on a retracement that has
        # now itself retraced (0.404 -> 0.435, the 2026-10-27 level), PLUS 0.013 -- the
        # size of the smaller of the two cuts being reversed -- for the genuinely new
        # evidence.  0.435 + 0.013 = 0.448.
        # (1) THE RETRACEMENT HAS RETRACED.  Mon-Sat death:case 0.580 -> 0.531 -> 0.508
        #     -> 0.554, back ABOVE the six-week pre-episode band 0.455-0.503 (mean
        #     0.481).  The two-week pooled Mon-Sat ratio rose 0.519 -> 0.531 and the
        #     four-week pooled is 0.544.  Mon-Sat death flow is +8.6% (197 -> 214) on
        #     flat case flow (-0.5%).
        # (2) A DOCUMENTED, UNABSORBED RETROSPECTIVE DEATH BATCH.  parser(N169,
        #     2026-10-30) 5372 - github 5058 = exactly 314; ECDC's 3 November dated
        #     update says the 31 October situation report added 314 deaths, all from
        #     Ituri, after data harmonisation, and that the 1 and 2 November reports did
        #     not reflect them.  314 is ~1.38 weeks of national death flow (weekly
        #     deaths to 2026-11-08 = 228), and the published cumulative series does NOT
        #     carry it at the anchor.  A large retrospective death-attribution backlog
        #     is therefore known to exist and to be pending.
        # (3) DEATH DISPERSION IS THE HIGHEST OF THE FIVE TESTABLE 6-day Mon-Sat blocks:
        #     0.176 against 0.167 / 0.146 / 0.141 / 0.156, and the cohort-week death
        #     maximum ratio rose 1.156 -> 1.438 (Tue 2026-11-10, +46 vs median 32).
        # (4) THE CUMULATIVE-CFR DRIFT RE-ACCELERATED: +0.000066/day (wk to 11-08) ->
        #     +0.000380/day (cohort week), and the sign is positive for a SIXTH
        #     consecutive reading after alternating for five.
        # (5) THE STRUCTURAL FLOOR IS UNCHANGED AND, ON THE NEWEST SOURCE, WORSE.  WHO
        #     DON622 (published 23 October 2026) reports national contact follow-up at
        #     79.7% against the 95% threshold, four of six provinces below it and
        #     Nord-Kivu at 73.3%, and states that most recent deaths occurred in
        #     communities (307 of 482 = 63.7%), against the 59% in CDC MMWR 75(35).
        #     Deaths reaching the count by post-mortem confirmation and retrospective
        #     attribution keep a heavier slow pathway than case confirmation in any week.
        # Counter-evidence, priced into the sd rather than the mean: the resolved-outcome
        # CFR improved (-0.00105), the unresolved share of confirmed cases fell fast
        # again (-0.00477) and recoveries recovered to 22.0/day from 17.7, so outcome
        # ascertainment did not deteriorate.
        # sd 0.128 -> 0.142: the two readings of the batch remain inseparable on the
        # permitted evidence -- a ONE-OFF whole-outbreak Ituri data-cleaning exercise
        # (little bearing on THIS week's cohort) versus a RECURRING pathway (full
        # bearing) -- and its size relative to weekly flow is large.
        w_slow_mean=0.448, w_slow_sd=0.142,
    ),
}

# --- within-week occurrence growth r (weekly factor) -------------------------
# Four views (evidence script, section 3.1c).  The cohort week is 6/7, so the
# one-week and four-on-four views use the Sunday completion below; the Mon-Sat and
# two-week views use no imputed day at all.
#   one week, completed       cases 457.4/458 = 0.999   deaths 251.4/228 = 1.103
#   Mon-Sat like-for-like     cases 386/388   = 0.995   deaths 214/197   = 1.086
#   two weeks Mon-Sat         cases (386/407)^.5 = 0.974  deaths (214/216)^.5 = 0.995
#   four on the previous four cases (1895.4/1819)^.25 = 1.010  deaths 1.036
# The CASE views span 0.974-1.010 with mean 0.994, so r moves 0.98 -> 0.99.  The death
# views are all >= 0.995 with mean 1.055; as in every earlier run r is SHARED and
# CASE-LED, because reading the death report-date moves as occurrence growth would
# double-count the same observation against w_slow (which is where the death move is
# taken this week).  The headline moves by <= 0.006 across the whole band (sensitivity
# block below), so this is a soft judgement for the CSV and a hard one only for the
# implied counts.
R_MED, R_LO90, R_HI90 = 0.99, 0.86, 1.13

# --- report availability -----------------------------------------------------
# Day 0 = Mon 2026-11-09.  INSP publishes daily; the report closing week +k has data
# cut 6 + 7k - L, L ~ U(0.5, 2.0) d, so for k >= 1 the cuts are ~11.75, 18.75, 25.75,
# 32.75.
# For k = 0: anchor_date (2026-11-14) is one day BEFORE current_week_ending
# (2026-11-15), so the report that closes the cohort week -- expected to be N185 dated
# 2026-11-15 -- is NOT in the repository.  Evidence that the cut is nonetheless day 6:
#   * sitrep numbering is daily and unbroken on every recorded point from N148 =
#     2026-10-09 to N184 = 2026-11-14: THIRTY-SEVEN consecutive daily reports, every
#     number matching its date offset exactly;
#   * FIVE consecutive Sundays are now confirmed published AND ingested: N150 (10-11),
#     N157 (10-18), N164 (10-25), N171 (11-01) and N178 (11-08);
#   * the last three runs made this exact bet at P = 0.93, 0.96 and 0.97 and ALL THREE
#     resolved correctly.  The series now carries 2026-11-08 at 10990/5354 and ECDC's
#     10 November dated update independently reports that pair for data up to
#     8 November;
#   * the ingest chain is in its best state of the series: the GitHub mirror reaches
#     the anchor date itself, so NO cohort-week day is parser-only and there were no
#     gap fallbacks and no new parser conflicts this week.
# So P(day 6) rises 0.97 -> 0.975.  The residual is not smaller because horizon 0 is
# defined on PUBLICATION and the closing report is simply unobserved, and because the
# 2026-11-02 sitrep (N172) demonstrably existed and NEVER reached this repository --
# that row is now 12 days old and has joined 2026-10-07 / 2026-10-08 as a permanent
# resolution loss.
P_CUT = {6: 0.975, 5: 0.025}              # horizon-0 data-cut day -> probability
LAG_LO, LAG_HI = 0.5, 2.0                 # publication lag L ~ U(lo, hi) days, carried

# --- completion of the cohort week's missing Sunday (implied counts only) -----
# The CSV carries fractions and does not depend on this; it enters only the
# implied-count arithmetic and the r views above.
# Full record of the Sunday factor (Sunday increment / its own week's Mon-Sat mean):
#   cases  0.880, 0.827, 1.408, 1.496, 1.398, 0.958, 1.082   mean 1.150, sd 0.279
#   deaths 0.817, 1.074, 1.436, 1.367, 1.155, 0.639, 0.944   mean 1.062, sd 0.287
# The 2026-11-10 run replaced the 2026-11-03 run's "stable new regime" (1.40 / 1.32)
# with the six-observation means shrunk 25% toward 1.0 (1.12 / 1.06).  The seventh
# reading is 1.082 / 0.944, i.e. errors of +3.5% / +12.3% against the regime rule's
# +46% / +40% miss the week before.  The rule is KEPT and simply re-estimated on seven
# observations: 1 + 0.75*(mean - 1) = 1.113 / 1.046, rounded to 1.11 / 1.05.
# The range is widened from 0.70-1.50 to 0.64-1.50 so that it covers the whole observed
# span on BOTH metrics (the death minimum is 0.639).
SUNDAY_FACTOR = dict(cases=1.11, deaths=1.05)
SUNDAY_FACTOR_RANGE = (0.64, 1.50)

# --- permanent never-captured fraction: IMPORTED, not fitted -----------------
# Prefer a same-date file from the dedicated undercount estimator if it exists;
# otherwise fall back to the newest in-repo one and inflate its sd for staleness.
# (Five other forecasting agents run concurrently in this tree, so which file is
# present is resolved AT RUN TIME and recorded in the output below and in the
# write-up, pinned by md5.)
WNEVER_SRC_PREFERRED = "2026-11-17_full.csv"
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
        pcut_override=None, wnever_override=None, verbose=True):
    p = params or PARAMS[metric]
    wn_src = wnever_override or wnever
    n = N_DRAWS

    mu1 = lognormal_draws(rng, p["mu1_med"], p["mu1_lo90"], p["mu1_hi90"], n)
    mu2 = lognormal_draws(rng, p["mu2_med"], p["mu2_lo90"], p["mu2_hi90"], n)
    w_slow = beta_draws(rng, p["w_slow_mean"], p["w_slow_sd"], n)
    wn = beta_draws(rng, wn_src[metric]["mean"], wn_src[metric]["sd"], n)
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
        print(f"  w_never: mean {wn_src[metric]['mean']:.3f} sd {wn_src[metric]['sd']:.4f} "
              f"(raw {wn_src[metric]['raw_sd']:.4f} x{wn_src[metric]['inflation']:.3f}) "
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
        lb = max(k for k in rows if k < cws and rows[k][col])   # left boundary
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
    for label, kw in (("r = 0.86", dict(r_override=0.86)),
                      ("r = 0.99 (published)", dict(r_override=0.99)),
                      ("r = 1.13", dict(r_override=1.13)),
                      ("cut = day 6 with certainty", dict(cut0_override=6)),
                      ("cut = day 5 with certainty", dict(cut0_override=5)),
                      ("published 0.975/0.025 cut mixture", dict(pcut_override=P_CUT)),
                      ("last run's 0.97/0.03 mixture", dict(pcut_override=PRIOR_P_CUT))):
        g = np.random.default_rng(SEED + 7)
        row = {}
        for metric in ("cases", "deaths"):
            row[metric] = float(np.median(run(metric, wnever, g, verbose=False, **kw)["unrep"]))
        sens[label] = row
        print(f"  {label:38s} cases {row['cases']:.4f}   deaths {row['deaths']:.4f}")

    # ------------------------------- attribution of this week's parameter revision
    print("\n=== Attribution of the 2026-11-10 -> 2026-11-17 parameter revision ===")
    attrib = {}
    variants = {
        "published (this run)": {},
        "w_slow held at 2026-11-10": {m: dict(PARAMS[m], w_slow_mean=PRIOR[m]["w_slow"],
                                              w_slow_sd=PRIOR[m]["w_slow_sd"])
                                      for m in PARAMS},
        "mu1 held at 2026-11-10": {m: dict(PARAMS[m], mu1_med=PRIOR[m]["mu1"])
                                   for m in PARAMS},
        "2026-11-10 params entirely": {m: dict(PARAMS[m], w_slow_mean=PRIOR[m]["w_slow"],
                                               w_slow_sd=PRIOR[m]["w_slow_sd"],
                                               mu1_med=PRIOR[m]["mu1"]) for m in PARAMS},
    }
    base_val = {}
    for label, pset in variants.items():
        g = np.random.default_rng(SEED + 13)
        row = {}
        for metric in ("cases", "deaths"):
            row[metric] = float(np.median(
                run(metric, wnever, g, params=pset.get(metric), verbose=False)["unrep"]))
        attrib[label] = row
        if label == "published (this run)":
            base_val = row
        print(f"  {label:34s} cases {row['cases']:.4f} ({row['cases']-base_val['cases']:+.4f})"
              f"   deaths {row['deaths']:.4f} ({row['deaths']-base_val['deaths']:+.4f})")
    g = np.random.default_rng(SEED + 13)
    row = {}
    for metric in ("cases", "deaths"):
        row[metric] = float(np.median(run(
            metric, wnever, g, params=variants["2026-11-10 params entirely"][metric],
            r_override=PRIOR_R, pcut_override=PRIOR_P_CUT, verbose=False)["unrep"]))
    attrib["2026-11-10 params + its r + its cut"] = row
    print(f"  {'2026-11-10 params + its r + its cut':34s} cases {row['cases']:.4f} "
          f"({row['cases']-base_val['cases']:+.4f})   deaths {row['deaths']:.4f} "
          f"({row['deaths']-base_val['deaths']:+.4f})")

    # ---------------------------------------- week-on-week decomposition ------
    # Separates THIS model's revision from the imported w_never's, on a common stream.
    print("\n=== Week-on-week decomposition (common stream, seed+11) ===")
    prior_src = UNDERREP_DIR / "2026-11-10_full.csv"
    wnever_prior = read_wnever_file(prior_src, frame["anchor_date"]) \
        if prior_src.exists() else wnever
    decomp = {}
    combos = (("2026-11-10 params/r/cut + its own w_never", True, True),
              ("new params/r/cut + the 2026-11-10 w_never", False, True),
              ("new params/r/cut + the imported w_never used here", False, False))
    for label, old_params, old_wn in combos:
        g = np.random.default_rng(SEED + 11)
        row = {}
        for metric in ("cases", "deaths"):
            kw = dict(wnever_override=(wnever_prior if old_wn else wnever))
            if old_params:
                kw.update(params=variants["2026-11-10 params entirely"][metric],
                          r_override=PRIOR_R, pcut_override=PRIOR_P_CUT)
            out = run(metric, wnever, g, verbose=False, **kw)
            row[metric] = dict(unrep=float(np.median(out["unrep"])),
                               still4=float(np.median(out["still"][4])),
                               recoverable=float(sum(np.median(out["late"][k])
                                                     for k in range(1, 5))))
        decomp[label] = row
        print(f"  {label:44s} cases {row['cases']['unrep']:.4f} / "
              f"{row['cases']['still4']:.4f} / {row['cases']['recoverable']:.4f}"
              f"   deaths {row['deaths']['unrep']:.4f} / {row['deaths']['still4']:.4f}"
              f" / {row['deaths']['recoverable']:.4f}")

    # -------------------------------------------------------- implied counts ----
    print("\n=== Implied counts (context only; the CSV carries fractions) ===")
    flow = cohort_flow(frame)
    counts = {}
    for metric in ("cases", "deaths"):
        f = flow[metric]
        qs = res[metric]["qs"]
        M = sum(qs[k] * R_MED ** (-k) for k in range(len(qs)))
        wn_med = summary[metric]["wnever_realised_median"]
        n_true = f["completed"] / M / (1.0 - wn_med)
        lt = summary[metric]["late"]
        counts[metric] = dict(
            observed=f["observed"], observed_days=f["observed_days"],
            completed=f["completed"], completed_lo=f["lo"], completed_hi=f["hi"],
            M=M, n_true=n_true,
            on_time=n_true * summary[metric]["C_med"][0],
            late=[n_true * v for v in lt],
            still4=n_true * summary[metric]["still"][3],
            permanent=n_true * wn_med)
        c = counts[metric]
        print(f"  {metric:6s} report-date flow {f['observed']} over {f['observed_days']} d "
              f"(left boundary {f['left_bound']}, last observed {f['obs_end']}); "
              f"completed {f['completed']:.1f} (range {f['lo']:.1f}-{f['hi']:.1f})")
        print(f"         M = sum q_k r^-k = {M:.3f};  implied TRUE cohort "
              f"N_true ~ {n_true:.0f}")
        print(f"         on time ~{c['on_time']:.0f}; late +1..+4 ~"
              f"{' / '.join(f'{v:.0f}' for v in c['late'])} "
              f"(total {sum(c['late']):.0f}); still missing at +4 ~{c['still4']:.0f}, "
              f"of which ~{c['permanent']:.0f} permanently")
    cfr_implied = counts["deaths"]["n_true"] / counts["cases"]["n_true"]
    P_BENCH = 0.390   # true-infection CFR benchmark carried from
                      # reasoning/2026-09-15_underreporting-full.md
    print(f"  implied cohort CFR {counts['deaths']['n_true']:.0f}/"
          f"{counts['cases']['n_true']:.0f} = {cfr_implied:.3f} vs benchmark "
          f"p_bench {P_BENCH} ({100*(cfr_implied/P_BENCH-1):+.1f}%)")

    OUT_JSON.write_text(json.dumps(dict(
        forecast_date=str(FORECAST_DATE), info_cutoff=INFO_CUTOFF,
        anchor_date=str(frame["anchor_date"]), anchor_cases=frame["anchor_cases"],
        anchor_deaths=frame["anchor_deaths"],
        current_week_ending=str(frame["current_week_ending"]),
        horizons={str(k): str(v) for k, v in frame["horizons"].items()},
        params=PARAMS, r=[R_MED, R_LO90, R_HI90], p_cut={str(k): v for k, v in P_CUT.items()},
        lag=[LAG_LO, LAG_HI], sunday_factor=SUNDAY_FACTOR,
        sunday_factor_range=list(SUNDAY_FACTOR_RANGE),
        wnever_source=src.name, wnever_md5=md5,
        wnever={m: {k: v for k, v in d.items()} for m, d in wnever.items()},
        n_draws=N_DRAWS, seed=SEED, summary=summary, sensitivity=sens,
        attribution=attrib, decomposition=decomp, counts=counts,
        implied_cfr=cfr_implied, p_bench=P_BENCH,
        csv_md5=hashlib.md5(OUT_CSV.read_bytes()).hexdigest()), indent=1, default=str))
    print(f"\nwrote {OUT_JSON.relative_to(ROOT)}")
    print(f"CSV md5 {hashlib.md5(OUT_CSV.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
