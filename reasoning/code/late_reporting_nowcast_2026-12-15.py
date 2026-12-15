#!/usr/bin/env python3
"""
Late-reporting (backfill) nowcast for the most recent reporting week.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-12-15.

Writes forecasts/future_underreporting/2026-12-15_full.csv (18 rows, DRC only).

=====================================================================
DENOMINATOR
=====================================================================
Every published fraction is a share of the EVENTUALLY-REPORTED cohort: the cases
(by symptom-onset date) and deaths (by date of death) occurring in the cohort week
that WILL eventually be reported as confirmed.  Never-reported events are the
separate underreporting task and are NOT in this denominator.  w_never is imported
only to reconcile with the pre-2026-11-24 legacy basis and for one context line on
the implied counts; it enters NO published value.

=====================================================================
FRAME THIS WEEK -- the anchor is a SATURDAY again
=====================================================================
forecast_date = 2026-12-15 (Tuesday).  current_week_ending = 2026-12-13, the latest
Sunday on or before forecast_date, so the cohort week is Mon 2026-12-07 -> Sun
2026-12-13 and the horizon grid is 12-20 / 12-27 / 2027-01-03 / 2027-01-10.
anchor_date = 2026-12-12 is a SATURDAY: the cumulative counter spans Sun 2026-12-06
-> Sat 2026-12-12, i.e. 6 of the 7 cohort days of flow are observed (370 cases /
214 deaths) and the cohort SUNDAY is not in the data.  Two consequences:
  (1) the report that closes the cohort week (dated 2026-12-13) is NOT observed, so
      the horizon-0 cut is a BET -- P_CUT below;
  (2) the implied-count block must complete the week with the Sunday factor.  That
      block is CONTEXT ONLY; it enters no published fraction.

=====================================================================
MODEL  (structure unchanged since 2026-11-24)
=====================================================================
For an event occurring on day i of the cohort week, the delay from occurrence to
FIRST appearance in an INSP sitrep, AMONG EVENTS THAT ARE EVER REPORTED, is

    delay ~ (1 - w_slow) * Gamma(mean mu1, CV c1)      routine detect->confirm->publish
          +      w_slow  * Gamma(mean mu2, CV c2)      retrospective / batch / blocked-
                                                        access pathway

The report that closes week +k has a data cut at day  cut_k = 6 + 7k - L, with
publication lag L ~ U(LAG_LO, LAG_HI).  Onset days inside the week are weighted by
the within-week occurrence growth r.

    C_k = SUM_i weight_i * F_delay(cut_k - i)

    unreported_this_week      = 1 - C_0
    late_report_fraction(+k)  = C_k - C_{k-1}
    still_unreported(+k)      = 1 - C_k

C is cumulated pathwise with np.maximum.accumulate, so the identities hold EXACTLY
on every sample path; the published columns are the marginal quantiles.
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
EVID_JSON = ROOT / "reasoning/code/_late_evidence_2026-12-15.json"
OUT_CSV = ROOT / "forecasts/future_underreporting/2026-12-15_full.csv"
OUT_JSON = ROOT / "reasoning/code/_late_params_2026-12-15.json"

FORECAST_DATE = date(2026, 12, 15)         # pipeline runtime contract
INFO_CUTOFF = "2026-12-15T00:00Z"          # shared issue time
N_DRAWS = 400_000
SEED = 20261215

# =====================================================================
# JUDGEMENT CALLS  (each argued in reasoning/2026-12-15_future-underreporting-full.md)
# =====================================================================

# Values carried from the 2026-12-08 run, for the attribution block below.
PRIOR = dict(cases=dict(w_slow=0.172, w_slow_sd=0.092, mu1=8.2,
                        mu1_lo90=6.4, mu1_hi90=12.8),
             deaths=dict(w_slow=0.475, w_slow_sd=0.152, mu1=5.9,
                         mu1_lo90=4.6, mu1_hi90=9.2))
PRIOR_R = 0.97
PRIOR_P_CUT = {6: 0.975, 5: 0.025}

# --- the PRE-EPISODE mu1 baseline that the multiplier is applied to -------------
# 8.2 d (cases) / 5.9 d (deaths) is the calibration that has stood since the
# 2026-10-06 run (restored 2026-12-01, held 2026-12-08): the state of the pipeline
# through the week ending 2026-11-15, before the suspect-pool congestion episode of
# 2026-11-16 .. 2026-11-22.  It is anchored to the published mean-delay benchmarks
# for a mature DRC EVD response (11.0 / 11.6 / 11.9 d).
MU1_BASE = dict(cases=8.2, deaths=5.9)

# --- the Little's-law reading, measured against the SAME pre-episode week --------
# Three windows (evidence script 3.5), all against the week ending 2026-11-15:
#   Mon-Fri   pool 1180.2 -> 1060.8 (-10.1%),  confirmations 326 -> 318 (-2.5%) -> 0.921
#   Tue-Fri   pool 1312.5 -> 1072.8 (-18.3%),  confirmations 274 -> 270 (-1.5%) -> 0.829
#   Mon-Sat   pool 1263.7 -> 1064.3 (-15.8%),  confirmations 386 -> 370 (-4.1%) -> 0.879
LITTLE_READINGS = (0.921, 0.829, 0.879)
LITTLE_RATIO = float(np.mean(LITTLE_READINGS))      # 0.876

# Weight HELD at 0.40 for a fourth run -- symmetric, so it can neither ratchet the
# delay up nor talk it down.
LITTLE_WEIGHT = 0.40

# FLOOR on the multiplier, HELD at 1.00 (introduced 2026-12-01).  It BINDS this week
# (unfloored 1 + 0.40 * (0.876 - 1) = 0.9505), and the 2026-12-08 run flagged that a
# second sub-1 reading should trigger reconsideration.  Evidence section 3.5b settles
# that question AGAINST relaxing it: re-measuring the SAME gauge against every
# available baseline week gives Mon-Sat multipliers of
#     12-06 0.988 | 11-29 1.055 | 11-22 0.582 | 11-15 0.879 | 11-08 1.088 |
#     11-01 1.157 | 10-25 1.126 | 10-18 1.224 | 10-11 1.120 | 10-04 1.480
# i.e. the reading is driven by the BASELINE, not by the current state.  The six
# clean (pre-congestion) baselines average 1.199 Mon-Sat / 1.159 Mon-Fri -- ABOVE 1.
# The week ending 2026-11-15 already carried an elevated pool (Mon-Sat 1263.7 against
# ~1010-1050 in late October), so measuring against it biases the multiplier DOWN,
# which is exactly what the floor exists to stop.  Applying the clean baselines
# instead would RAISE mu1; the floor is the conservative middle and is held.
MU1_MULT_FLOOR = 1.00
MU1_MULT = max(MU1_MULT_FLOOR, 1.0 + LITTLE_WEIGHT * (LITTLE_RATIO - 1.0))   # 1.000
GAUGE_CLEAN_BASELINE_MEAN = 1.199        # documented, NOT applied (see above)

# --- the access-interruption increment to w_slow -------------------------------
# NEW, and the one substantive move this week.  Al Jazeera, 11 December 2026
# (https://www.aljazeera.com/news/2026/12/11/dr-congo-ebola-cases-top-13000-as-
# insecurity-plagues-affected-areas, retrieved 2026-12-15): fighting in Ituri cut
# SEVEN health zones off from humanitarian aid for ABOUT TWO WEEKS, during which
# health workers could not monitor ~1 000 contacts or carry out safe burials; North
# Kivu now accounts for more than half of new cases and Ituri remains the epicentre.
# A dated, geographically bounded access blackout overlapping the cohort week is a
# DELAY generator, not (only) an undercount generator: events occurring in those
# zones are reported once access resumes.  The increment is built from three named,
# deliberately conservative judgements rather than asserted:
ACCESS_SHARE_NATIONAL = 0.10   # share of national weekly incidence plausibly in the
                               # seven cut-off zones.  ECDC (10 Dec) puts 28 of 36
                               # Ituri health zones among the 69 affected nationally;
                               # 7/28 of an Ituri that is no longer the majority of
                               # NEW cases (Al Jazeera: North Kivu > half) gives
                               # roughly a tenth of national incidence.
ACCESS_WEEK_OVERLAP = 0.50     # share of the 7 cohort days inside the blackout: "about
                               # two weeks" ending on or near 11 December covers ~5 of
                               # the cohort's 7 days, but the end date is not stated,
                               # so half the week is taken.
ACCESS_CREDIBILITY = 0.50      # the whole chain is a press report with no in-repo
                               # counterpart, so only half of it is taken into the
                               # CENTRE; the rest goes into the widened sd.
ACCESS_WSLOW_DELTA = round(ACCESS_SHARE_NATIONAL * ACCESS_WEEK_OVERLAP
                           * ACCESS_CREDIBILITY, 3)                       # 0.025

# For DEATHS the same increment applies (safe burials were disrupted in the same
# zones), but it is offset by an equal and opposite, directly MEASURED correction:
# the death:case signal that drove last week's +0.027 has normalised (Mon-Sat d:c
# 0.638 -> 0.578, rank 9 of 11 rather than 11 of 11; excess over the previous four
# weeks' mean d:c +40.4 -> +4.1 deaths), and the 2026-12-08 run's implied death flow
# OVER-predicted this week's realised flow by +13.3%.  The two cancel, so the death
# weight is held exactly where last week put it.
DC_NORMALISATION_OFFSET = -0.025

PARAMS = {
    "cases": dict(
        # mu1 HELD at 8.2 d: the floor binds and section 3.5b shows the sub-1 gauge
        # reading is a baseline artefact (above).  Band HELD at 6.4-12.8; it already
        # spans the pre-episode window at full weight (8.2 * 0.876 = 7.18) and the
        # clean-baseline reading at full weight (8.2 * 1.224 = 10.04) with margin on
        # both sides, so neither tail needs moving.
        mu1_med=round(MU1_BASE["cases"] * MU1_MULT, 1), mu1_lo90=6.4, mu1_hi90=12.8,
        c1=0.65,
        # mu2 / c2 HELD for a fifth run.  The access blackout bears on HOW MUCH mass
        # travels the slow pathway, not on how long that pathway is: the blackout's
        # end date is not stated, so mass released by it could arrive in +1/+2 as
        # easily as in +3/+4.  That ambiguity is carried in w_slow's sd, not in mu2.
        mu2_med=24.0, mu2_lo90=15.0, mu2_hi90=36.0, c2=0.50,
        # --- w_slow 0.172 -> 0.197 (+0.025 = ACCESS_WSLOW_DELTA), sd 0.092 -> 0.108 ---
        # FOR the rise:
        #   * the access blackout above -- the first dated, bounded delay-generating
        #     event in this series;
        #   * the cohort week's trailing edge is now TRUNCATED, reversing last week:
        #     the ANCHOR Saturday runs -21.1% (all-weeks dow factors) / -22.6% (excl.
        #     the congested week) BELOW its day-of-week expectation, against +33.4% /
        #     +31.2% ABOVE last week.  Thu+Fri are +5.0% / +0.9%, so the deficit is
        #     concentrated on the single most recent reported day -- the signature
        #     Johnson et al. (Wellcome Open Res 10:614) warn produces a "misleading
        #     impression of declining trends in recent data";
        #   * Mon-Fri case dispersion CV 0.096 -> 0.186, 8th of ten blocks, after
        #     being the lowest of nine last week.
        # AGAINST a larger rise -- the data-hygiene channels are all clean:
        #   * dump detector 0.0% at BOTH 4 and 8 weeks on BOTH metrics, and the
        #     cohort's largest day (Wed 2026-12-09, +81) fails BOTH legs (ratio 1.209,
        #     excess +14) where last week's Saturday passed the excess leg;
        #   * TENTH consecutive clean vintage step: 52 documented cells and aggregates
        #     from the 2026-12-08 write-up re-checked, 0 restatements, 0 back-fills;
        #   * the anchor sitrep is NOT a corrige for the first time in four weeks
        #     (SitRep_N212_12-12-2026_VF.pdf), so that channel has closed;
        #   * outdated_INSP_reports.csv unchanged for a TENTH week;
        #   * the seven new github/parser conflicts are fully explained: from N206 the
        #     sitrep grid carries the DAY's new count, and every parser value equals
        #     the mirror's own daily increment exactly (evidence 3.7b).  A layout
        #     change with perfect reconciliation is not a revision signal;
        #   * ECDC's 10 December update (12 956 / 6 445, data to 8 December) matches
        #     the repository EXACTLY at 2026-12-08.
        # sd 0.092 -> 0.108 carries ACCESS_CREDIBILITY and ACCESS_SHARE_NATIONAL: the
        # share could be 0.05 or 0.20, i.e. the increment could be 0.012 or 0.050.
        w_slow_mean=round(0.172 + ACCESS_WSLOW_DELTA, 3), w_slow_sd=0.108,
    ),
    "deaths": dict(
        # mu1 HELD at 5.9 d with the shared gauge and the same floor argument.
        # Band HELD at 4.6-9.2 (5.9 * 0.876 = 5.17; 5.9 * 1.224 = 7.22; both inside).
        mu1_med=round(MU1_BASE["deaths"] * MU1_MULT, 1), mu1_lo90=4.6, mu1_hi90=9.2,
        c1=0.70,
        mu2_med=20.5, mu2_lo90=13.0, mu2_hi90=31.5, c2=0.55,
        # --- w_slow HELD at 0.475, sd 0.152 -> 0.160 ---
        # 0.475 + ACCESS_WSLOW_DELTA (+0.025) + DC_NORMALISATION_OFFSET (-0.025).
        # The two legs, both measured:
        #  UP   the same seven-zone blackout disrupted SAFE BURIALS, which is the
        #       slowest attribution channel there is; the death trailing edge is the
        #       more truncated of the two (anchor Saturday -40.3% / -41.0% against its
        #       day-of-week expectation, vs -21.1% / -22.6% for cases); Mon-Fri death
        #       dispersion CV 0.153 -> 0.253, the HIGHEST of the ten blocks; cumulative
        #       CFR drift +0.000457/day, still the second largest of nine readings; and
        #       the 314-death Ituri harmonisation batch remains unabsorbed as a lump at
        #       FORTY-THREE days (largest single-day death increment since 2026-10-30
        #       is 52, dump detector 0.0%).
        #  DOWN the d:c level signal that justified last week's +0.027 has normalised:
        #       Mon-Sat d:c 0.638 -> 0.578 (rank 9 of 11, back inside the range);
        #       Mon-Sat deaths -5.4% against the previous four blocks' mean while cases
        #       are -7.4% against theirs; the excess over the previous four weeks' mean
        #       d:c falls from +40.4 to +4.1 deaths, and against the PREVIOUS week's
        #       d:c it is -22.1; recoveries Mon-Fri 28.8 -> 20.6/day, so the
        #       outcome-ascertainment catch-up that accompanied the surge has ended
        #       (resolved-outcome CFR 0.6378 -> 0.6394, unresolved share falling only
        #       -0.0030 after -0.0101); and the 2026-12-08 run's implied death flow
        #       OVER-predicted this week's realised completed flow by +13.3%.
        # Holding -- rather than unwinding -- is the honest reading: the complete week
        # ending 2026-12-06 CONFIRMED d:c 0.637 over all seven days, so last week's
        # signal was real; it has eased, not vanished (0.578 is still above the
        # 0.444-0.558 Sep-Nov range).  sd 0.152 -> 0.160 carries the fact that the two
        # legs are of similar size and opposite sign.
        w_slow_mean=round(0.475 + ACCESS_WSLOW_DELTA + DC_NORMALISATION_OFFSET, 3),
        w_slow_sd=0.160,
    ),
}

# --- within-week occurrence growth r (weekly factor) -------------------------
# Five case views (evidence 3.1c); the cohort week is 6/7, so the like-for-like
# complete-block view is Mon-Sat:
#   Mon-Sat like-for-like        370/392              = 0.944
#   Mon-Fri like-for-like        318/302              = 1.053   <-- inflated base
#   two weeks Mon-Sat            (370/432)^0.5        = 0.925
#   Mon-Sat vs the previous FOUR Mon-Sat blocks' mean = 0.926
#   four complete weeks on the previous four, /week   = 0.990
# The Mon-Fri view is the outlier and for a known reason: its base, last week's
# Mon-Fri 302, was itself depressed by the +90 Saturday that followed it.  The other
# four average 0.946; all five average 0.968.  r = 0.96 sits between them.
# The band's upper tail matters more than usual: if the access blackout suppressed
# reporting from seven zones, part of the apparent decline is a REPORTING artefact
# rather than occurrence decline, and r would be nearer 1.  1.06 carries that.
# As in every earlier run r is SHARED and CASE-LED: the death views (0.856-1.014)
# are not read as occurrence growth, because that would double-count against w_slow.
R_MED, R_LO90, R_HI90 = 0.96, 0.86, 1.06

# --- report availability -----------------------------------------------------
# Day 0 = Mon 2026-12-07.  INSP publishes daily; the report closing week +k has data
# cut 6 + 7k - L, L ~ U(0.5, 2.0) d.
# For k = 0 the closing report (dated Sun 2026-12-13) is NOT observed, the anchor
# being Sat 2026-12-12.  P(cut = day 6) is raised 0.975 -> 0.98, the highest the
# series has used:
#   * TEN consecutive Sundays before the cohort Sunday are present and ingested
#     (2026-10-04 .. 2026-12-06), and eleven consecutive Saturdays;
#   * sitrep numbering is daily and unbroken across the cohort week itself:
#     N207 = 12-07 ... N212 = 12-12, six numbers for six days, i.e. 65 consecutive
#     daily reports since N148 = 2026-10-09;
#   * daily coverage over the 42 days before the cohort Sunday is 41/42 and the one
#     gap (Monday 2026-11-02) is not a weekend day;
#   * the SIX earlier horizon-0 bets in this series (0.93, 0.96, 0.97, 0.975, 0.965,
#     0.975) have ALL resolved correctly -- last week's included: N206 dated
#     2026-12-06 exists and is in the repository.
# The residual 0.02 is for a missed or late-ingested Sunday, which would move the cut
# back to day 5 and raise the headline by ~0.034 / 0.039 (priced below).
P_CUT = {6: 0.98, 5: 0.02}
LAG_LO, LAG_HI = 0.5, 2.0   # publication lag L ~ U(lo, hi) days, HELD: the lag is
                            # INSP's internal data cut, which the feed cannot show.

# --- weekend completion factors ----------------------------------------------
# USED this week for the implied-count block ONLY (the cohort Sunday is unobserved).
# Rule UNCHANGED from 2026-11-24: 1 + 0.75 * (median of ALL observations - 1).
# The 2026-12-08 run documented this rule as "biased high" after one thin Sunday and
# deliberately did NOT rewrite it.  That call is vindicated: the very next Sunday
# (2026-12-06) came in at factors 1.255 (cases) / 1.248 (deaths), so the carried
# 0.985 / 0.910 UNDER-predicted by -21.5% / -27.1% -- and the "last-5" alternative the
# run was tempted by would have been worse still (-22.9% / -38.1%).  The medians are
# simply re-estimated on the enlarged sample.
SAT_FACTOR = dict(cases=0.930, deaths=0.965)     # n = 12 (not needed: the cohort
                                                 # Saturday IS observed, +52 / +23)
SUN_FACTOR = dict(cases=1.002, deaths=0.958)     # n = 11, was 0.985 / 0.910
SUN_FACTOR_LAST5 = dict(cases=1.002, deaths=0.776)
SAT_RANGE = dict(cases=(0.573, 1.564), deaths=(0.597, 2.042))
SUN_RANGE = dict(cases=(0.667, 1.496), deaths=(0.608, 1.436))

# --- permanent never-captured fraction: IMPORTED, used ONLY for the legacy-basis
# reconciliation and one context line on the implied counts.  Enters NO published
# value (see DENOMINATOR at the top).
WNEVER_SRC_PREFERRED = "2026-12-15_full.csv"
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
    cum = [x for x in cum if x[0] <= FORECAST_DATE]
    anchor_date = cum[-1][0]
    anchor_cases = [v for _, v, _ in cum if v is not None][-1]
    anchor_deaths = [v for _, _, v in cum if v is not None][-1]
    cwe = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
    assert cwe.weekday() == 6 and cwe <= FORECAST_DATE
    cws = cwe - timedelta(days=6)
    n_flow_obs = max(0, min((anchor_date - cws).days + 1, 7))
    return dict(anchor_date=anchor_date, anchor_cases=anchor_cases,
                anchor_deaths=anchor_deaths, current_week_ending=cwe,
                cohort_start=cws, n_flow_obs=n_flow_obs,
                horizons={k: cwe + timedelta(days=7 * k) for k in range(5)})


def read_wnever_file(src, anchor_date):
    out = {}
    for r in csv.DictReader(src.open()):
        if r["country"] == "DRC" and r["quantity"] == "underreporting_rate":
            stale_days = (anchor_date - date.fromisoformat(r["anchor_date"])).days
            weeks = max(0.0, stale_days / 7.0)
            infl = WNEVER_SD_INFLATION_PER_WEEK_STALE ** weeks
            sd = (float(r["hi90"]) - float(r["lo90"])) / 3.29   # normal-equivalent sd
            out[r["metric"]] = dict(mean=float(r["median"]), sd=sd * infl, raw_sd=sd,
                                    anchor=r["anchor_date"], stale_days=stale_days,
                                    inflation=infl)
    return out


def load_wnever(anchor_date):
    src = UNDERREP_DIR / WNEVER_SRC_PREFERRED
    if not src.exists():
        src = sorted(UNDERREP_DIR.glob("*_full.csv"))[-1]
    md5 = hashlib.md5(src.read_bytes()).hexdigest()
    return src, md5, read_wnever_file(src, anchor_date)


def lognormal_draws(rng, med, lo90, hi90, n):
    s = (np.log(hi90) - np.log(lo90)) / (2 * 1.6448536269514722)
    return np.exp(np.log(med) + s * rng.standard_normal(n))


def beta_draws(rng, mean, sd, n):
    v = sd ** 2
    m = min(max(mean, 1e-6), 1 - 1e-6)
    if v >= m * (1 - m):
        return np.clip(rng.normal(mean, sd, n), 1e-6, 1 - 1e-6)
    k = m * (1 - m) / v - 1
    return rng.beta(m * k, (1 - m) * k, n)


def gamma_cdf(x, mean, cv):
    shape = 1.0 / cv ** 2
    scale = mean * cv ** 2
    return stats.gamma.cdf(np.maximum(x, 0.0), a=shape, scale=scale)


def draw_cut0(rng, n, pcut=None):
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


def weekly_pmf(p, r, lag=(LAG_LO + LAG_HI) / 2, nweeks=8, pcut=None):
    """q_j at central parameters: P(first reported in report-week j), ever-reported."""
    cut0 = sum(day * pr for day, pr in (pcut or P_CUT).items())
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


def run(metric, rng, params=None, r_override=None, cut0_override=None,
        pcut_override=None, verbose=True):
    p = params or PARAMS[metric]
    n = N_DRAWS
    mu1 = lognormal_draws(rng, p["mu1_med"], p["mu1_lo90"], p["mu1_hi90"], n)
    mu2 = lognormal_draws(rng, p["mu2_med"], p["mu2_lo90"], p["mu2_hi90"], n)
    w_slow = beta_draws(rng, p["w_slow_mean"], p["w_slow_sd"], n)
    r = (lognormal_draws(rng, R_MED, R_LO90, R_HI90, n) if r_override is None
         else np.full(n, float(r_override)))
    lag = rng.uniform(LAG_LO, LAG_HI, n)
    cut0_day = (np.full(n, float(cut0_override)) if cut0_override is not None
                else draw_cut0(rng, n, pcut_override))

    i = np.arange(7)[:, None]                 # onset day inside the cohort week
    wts = r[None, :] ** (i / 7.0)
    wts = wts / wts.sum(axis=0, keepdims=True)

    C = np.empty((5, n))
    for k in range(5):
        cut = (cut0_day if k == 0 else np.full(n, 6.0 + 7.0 * k)) - lag
        avail = cut[None, :] - i
        F = ((1.0 - w_slow)[None, :] * gamma_cdf(avail, mu1[None, :], p["c1"])
             + w_slow[None, :] * gamma_cdf(avail, mu2[None, :], p["c2"]))
        C[k] = (wts * F).sum(axis=0)          # <-- NO (1 - w_never) factor
    C = np.maximum.accumulate(C, axis=0)      # pathwise monotone cumulation

    unrep = 1.0 - C[0]
    late = {k: C[k] - C[k - 1] for k in range(1, 5)}
    still = {k: 1.0 - C[k] for k in range(1, 5)}
    md = (1 - w_slow) * mu1 + w_slow * mu2

    if verbose:
        qs = weekly_pmf(p, R_MED)
        print(f"\n--- DRC {metric} ---")
        print(f"  central: mu1={p['mu1_med']} ({p['mu1_lo90']}-{p['mu1_hi90']}) c1={p['c1']}"
              f"  mu2={p['mu2_med']} c2={p['c2']}  w_slow={p['w_slow_mean']} "
              f"(sd {p['w_slow_sd']})  implied mean delay "
              f"{(1 - p['w_slow_mean']) * p['mu1_med'] + p['w_slow_mean'] * p['mu2_med']:.2f} d")
        print(f"  MC mean delay: median {np.median(md):.2f} d  "
              f"90% {np.percentile(md, 5):.2f}-{np.percentile(md, 95):.2f}")
        print("  weekly PMF q_j (ever-reported, central params): "
              + "  ".join(f"q{j}={v:.3f}" for j, v in enumerate(qs)))
        print("  C_k medians: " + "  ".join(f"C{k}={np.median(C[k]):.3f}" for k in range(5)))
    return dict(C=C, unrep=unrep, late=late, still=still, md=md,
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


def cohort_flow(frame, sun_factor=None):
    """Report-date flow in the cohort week; completed when days are missing."""
    sun_factor = sun_factor or SUN_FACTOR
    rows = {date.fromisoformat(r["date"]): r for r in csv.DictReader(DAILY.open())}
    cwe, cws = frame["current_week_ending"], frame["cohort_start"]
    out = {}
    for metric, col in (("cases", "national_cumulative_confirmed_cases"),
                        ("deaths", "national_cumulative_confirmed_deaths")):
        obs_end = max(k for k in rows if k <= cwe and rows[k][col])
        n_obs = (obs_end - cws).days + 1
        lb = max(k for k in rows if k < cws and rows[k][col])   # left boundary
        obs = int(rows[obs_end][col]) - int(rows[lb][col])

        def complete(sf, uf):
            if n_obs >= 7:
                return float(obs)
            sat = sf * obs / n_obs if n_obs <= 5 else 0.0
            six = obs + sat
            return six + uf * six / 6.0
        out[metric] = dict(
            observed=obs, observed_days=n_obs, obs_end=str(obs_end), left_bound=str(lb),
            completed=complete(SAT_FACTOR[metric], sun_factor[metric]),
            lo=complete(SAT_RANGE[metric][0], SUN_RANGE[metric][0]),
            hi=complete(SAT_RANGE[metric][1], SUN_RANGE[metric][1]))
    return out


def main():
    rng = np.random.default_rng(SEED)
    frame = load_frame()
    src, md5, wnever = load_wnever(frame["anchor_date"])
    evid = json.loads(EVID_JSON.read_text())

    print(f"forecast_date        = {FORECAST_DATE}   (info cutoff {INFO_CUTOFF})")
    print(f"anchor_date          = {frame['anchor_date']} "
          f"({frame['anchor_date'].strftime('%A')})  cases {frame['anchor_cases']}  "
          f"deaths {frame['anchor_deaths']}")
    print(f"current_week_ending  = {frame['current_week_ending']} "
          f"({frame['current_week_ending'].strftime('%A')})  "
          f"(cohort {frame['cohort_start']} .. {frame['current_week_ending']}: "
          f"{frame['n_flow_obs']}/7 days of FLOW observed by cumulative differencing)")
    assert frame["n_flow_obs"] == 6, "frame changed: the cohort week is no longer 6/7"
    assert frame["anchor_date"] < frame["current_week_ending"]
    print(f"horizon-0 report NOT observed (anchor {frame['anchor_date']} is a Saturday, "
          f"one day short of current_week_ending); P(cut day) = {P_CUT}")
    print("horizons             = "
          + "  ".join(f"+{k} {frame['horizons'][k]}" for k in range(1, 5)))
    print(f"Little's-law readings vs the PRE-EPISODE week to 2026-11-15 "
          f"{LITTLE_READINGS} -> ratio {LITTLE_RATIO:.3f}, weight {LITTLE_WEIGHT}, "
          f"floor {MU1_MULT_FLOOR} -> mu1 multiplier {MU1_MULT:.3f} "
          f"(unfloored {1 + LITTLE_WEIGHT * (LITTLE_RATIO - 1):.4f}; the SAME gauge "
          f"against clean pre-congestion baselines reads {GAUGE_CLEAN_BASELINE_MEAN})")
    print(f"access increment to w_slow = {ACCESS_SHARE_NATIONAL} x {ACCESS_WEEK_OVERLAP}"
          f" x {ACCESS_CREDIBILITY} = {ACCESS_WSLOW_DELTA}  (deaths offset by "
          f"{DC_NORMALISATION_OFFSET})")
    print(f"draws = {N_DRAWS}  seed = {SEED}  r = {R_MED} (90% {R_LO90}-{R_HI90})")
    print(f"w_never (NOT used in any published value; legacy reconciliation only) from "
          f"forecasts/underreporting/{src.name} md5 {md5}")
    print(f"   its anchor {wnever['cases']['anchor']}, {wnever['cases']['stale_days']} d "
          f"behind this anchor; medians cases {wnever['cases']['mean']:.3f} "
          f"deaths {wnever['deaths']['mean']:.3f}")

    rows, res = [], {}
    for metric in ("cases", "deaths"):
        res[metric] = run(metric, rng)
        base = [str(FORECAST_DATE), str(frame["anchor_date"]),
                str(frame["current_week_ending"]), "DRC", metric]
        rows.append(base + ["unreported_this_week", "0", str(frame["horizons"][0])]
                    + qrow(res[metric]["unrep"]))
        for k in range(1, 5):
            rows.append(base + ["late_report_fraction", f"+{k}", str(frame["horizons"][k])]
                        + qrow(res[metric]["late"][k]))
        for k in range(1, 5):
            rows.append(base + ["still_unreported_fraction", f"+{k}",
                                str(frame["horizons"][k])] + qrow(res[metric]["still"][k]))

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(HEADER)
        w.writerows(rows)
    print(f"\nwrote {OUT_CSV.relative_to(ROOT)}  ({len(rows)} data rows)")

    # ------------------------------- diagnostics, medians and identities ------
    summary = {}
    print("\n=== Published medians (share of the EVENTUALLY-REPORTED cohort) ===")
    for metric in ("cases", "deaths"):
        r_ = res[metric]
        u = float(np.median(r_["unrep"]))
        lt = [float(np.median(r_["late"][k])) for k in range(1, 5)]
        sl = [float(np.median(r_["still"][k])) for k in range(1, 5)]
        print(f"  {metric:6s} unreported_this_week {u:.3f} "
              f"(50% {np.percentile(r_['unrep'], 25):.3f}-{np.percentile(r_['unrep'], 75):.3f}, "
              f"90% {np.percentile(r_['unrep'], 5):.3f}-{np.percentile(r_['unrep'], 95):.3f})")
        print(f"         late  +1..+4 {' '.join(f'{v:.3f}' for v in lt)}")
        print(f"         still +1..+4 {' '.join(f'{v:.3f}' for v in sl)}")
        print(f"         median identity: sum(late)+still_+4 = {sum(lt) + sl[3]:.3f} "
              f"vs unreported {u:.3f}  (gap {sum(lt) + sl[3] - u:+.3f})")
        for k in range(1, 5):
            print(f"           still_+{k} vs unreported - sum(late<=+{k}): "
                  f"{sl[k - 1]:.3f} vs {u - sum(lt[:k]):.3f}  "
                  f"(gap {sl[k - 1] - (u - sum(lt[:k])):+.3f})")
        rec = sum(lt)
        print(f"         recoverable within 4 weeks (sum late +1..+4) = {rec:.3f}; "
              f"of it, {100 * sum(lt[:2]) / rec:.0f}% arrives within two weeks")
        print(f"         very-late share (still_+4) = {sl[3]:.3f}")
        summary[metric] = dict(unreported=u, late=lt, still=sl, recoverable=rec,
                               mean_delay_median=float(np.median(r_["md"])),
                               mean_delay_lo90=float(np.percentile(r_["md"], 5)),
                               mean_delay_hi90=float(np.percentile(r_["md"], 95)),
                               q=r_["qs"],
                               C_med=[float(np.median(r_["C"][k])) for k in range(5)],
                               unrep_lo90=float(np.percentile(r_["unrep"], 5)),
                               unrep_hi90=float(np.percentile(r_["unrep"], 95)),
                               unrep_lo50=float(np.percentile(r_["unrep"], 25)),
                               unrep_hi50=float(np.percentile(r_["unrep"], 75)))

    # ------------------- reconciliation with the pre-2026-11-24 legacy basis ----
    print("\n=== Reconciliation with the legacy (w_never-inclusive) basis ===")
    recon = {}
    for metric in ("cases", "deaths"):
        wn = wnever[metric]["mean"]
        s = summary[metric]
        leg_u = 1 - (1 - s["unreported"]) * (1 - wn)
        leg_s4 = wn + (1 - wn) * s["still"][3]
        leg_late = [(1 - wn) * v for v in s["late"]]
        recon[metric] = dict(w_never=wn, legacy_unreported=leg_u, legacy_still4=leg_s4,
                             legacy_late=leg_late)
        print(f"  {metric:6s} w_never {wn:.3f}:  this run on the LEGACY basis would be "
              f"unreported {leg_u:.3f}, still_+4 {leg_s4:.3f}, "
              f"late +1..+4 {' '.join(f'{v:.3f}' for v in leg_late)}")

    # ------------------------------------------------ sensitivity of the headline
    print("\n=== Sensitivity of unreported_this_week (common RNG stream) ===")
    sens = {}
    for label, kw in (("r = 0.86", dict(r_override=0.86)),
                      ("r = 0.96 (published)", dict(r_override=0.96)),
                      ("r = 1.06", dict(r_override=1.06)),
                      ("cut = day 6 (Sunday report exists)", dict(cut0_override=6)),
                      ("cut = day 5 (Sunday report missing)", dict(cut0_override=5)),
                      ("published 0.98/0.02 cut mixture", dict(pcut_override=P_CUT)),
                      ("last run's 0.975/0.025 cut bet", dict(pcut_override=PRIOR_P_CUT)),
                      ("a weaker 0.93/0.07 cut bet", dict(pcut_override={6: 0.93, 5: 0.07}))):
        g = np.random.default_rng(SEED + 7)
        row = {m: float(np.median(run(m, g, verbose=False, **kw)["unrep"]))
               for m in ("cases", "deaths")}
        sens[label] = row
        print(f"  {label:38s} cases {row['cases']:.4f}   deaths {row['deaths']:.4f}")

    # mu1 weight / floor sensitivity (the rule that moves mu1)
    print("\n=== Sensitivity to the Little's-law weight, the floor and the baseline ===")
    wsens = {}
    for wgt, floor, note in ((0.0, 1.00, "no move"),
                             (0.40, 1.00, "PUBLISHED (floor binds)"),
                             (0.40, 0.00, "floor OFF: pre-episode baseline at 0.40"),
                             (1.00, 0.00, "floor OFF: pre-episode baseline at full weight"),
                             (0.40, 1.0796, "clean baselines at 0.40 weight"),
                             (0.40, 1.199, "clean baselines at FULL weight")):
        mult = max(floor, 1.0 + wgt * (LITTLE_RATIO - 1.0))
        g = np.random.default_rng(SEED + 23)
        row = {}
        for metric in ("cases", "deaths"):
            pset = dict(PARAMS[metric], mu1_med=round(MU1_BASE[metric] * mult, 2))
            out = run(metric, g, params=pset, verbose=False)
            row[metric] = (float(np.median(out["unrep"])),
                           float(np.median(out["still"][4])))
        wsens[f"weight={wgt} floor={floor}"] = dict(mult=mult, note=note, **row)
        print(f"  weight {wgt:5.3f} floor {floor:6.4f} -> mult {mult:.4f}, mu1 "
              f"{MU1_BASE['cases'] * mult:5.2f} / {MU1_BASE['deaths'] * mult:4.2f} d:  "
              f"cases unrep {row['cases'][0]:.4f} still4 {row['cases'][1]:.4f}   "
              f"deaths unrep {row['deaths'][0]:.4f} still4 {row['deaths'][1]:.4f}   "
              f"[{note}]")

    # the access increment: the week's one substantive move, priced on BOTH metrics
    print("\n=== Sensitivity to the access-blackout increment to w_slow ===")
    asens = {}
    for share, label in ((0.00, "no access increment (= last week's w_slow)"),
                         (0.05, "cut-off zones = 5% of national incidence"),
                         (0.10, "PUBLISHED: 10%, half the week, half credibility"),
                         (0.20, "cut-off zones = 20% of national incidence"),
                         (0.40, "full 7/28 of an Ituri still at ~40% of incidence")):
        delta = round(share * ACCESS_WEEK_OVERLAP * ACCESS_CREDIBILITY, 4)
        g = np.random.default_rng(SEED + 31)
        row = {}
        for metric in ("cases", "deaths"):
            base_w = 0.172 if metric == "cases" else 0.475 + DC_NORMALISATION_OFFSET
            pset = dict(PARAMS[metric], w_slow_mean=round(base_w + delta, 4))
            out = run(metric, g, params=pset, verbose=False)
            row[metric] = dict(w_slow=round(base_w + delta, 4),
                               unrep=float(np.median(out["unrep"])),
                               still4=float(np.median(out["still"][4])),
                               late1=float(np.median(out["late"][1])))
        asens[f"share={share}"] = dict(label=label, delta=delta, **row)
        print(f"  share {share:.2f} -> delta {delta:+.4f}  ({label:46s})  "
              f"cases w_slow {row['cases']['w_slow']:.3f} unrep {row['cases']['unrep']:.4f} "
              f"still4 {row['cases']['still4']:.4f} | deaths w_slow "
              f"{row['deaths']['w_slow']:.3f} unrep {row['deaths']['unrep']:.4f} "
              f"still4 {row['deaths']['still4']:.4f}")

    # death w_slow: the range the two opposing legs span
    print("\n=== Sensitivity to the death w_slow (held at 0.475) ===")
    dsens = {}
    for wv, sdv, label in ((0.448, 0.142, "pre-2026-12-08 level"),
                           (0.450, 0.160, "d:c normalisation taken alone"),
                           (0.475, 0.160, "PUBLISHED (access +0.025, d:c -0.025)"),
                           (0.500, 0.160, "access increment taken alone"),
                           (0.550, 0.165, "full d:c excess of two weeks ago")):
        g = np.random.default_rng(SEED + 37)
        pset = dict(PARAMS["deaths"], w_slow_mean=wv, w_slow_sd=sdv)
        out = run("deaths", g, params=pset, verbose=False)
        dsens[f"w_slow={wv} sd={sdv}"] = dict(
            label=label, unrep=float(np.median(out["unrep"])),
            still4=float(np.median(out["still"][4])),
            late=[float(np.median(out["late"][k])) for k in range(1, 5)])
        v = dsens[f"w_slow={wv} sd={sdv}"]
        print(f"  w_slow {wv:.3f} sd {sdv:.3f}  ({label:38s})  unrep {v['unrep']:.4f}  "
              f"late+1 {v['late'][0]:.3f}  still4 {v['still4']:.4f}")

    # ------------------------------- attribution of this week's parameter revision
    print("\n=== Attribution of the 2026-12-08 -> 2026-12-15 parameter revision ===")
    attrib = {}
    variants = {
        "published (this run)": {},
        "w_slow held at 2026-12-08": {m: dict(PARAMS[m], w_slow_mean=PRIOR[m]["w_slow"],
                                              w_slow_sd=PRIOR[m]["w_slow_sd"])
                                      for m in PARAMS},
        "mu1 band held at 2026-12-08": {m: dict(PARAMS[m], mu1_lo90=PRIOR[m]["mu1_lo90"],
                                                mu1_hi90=PRIOR[m]["mu1_hi90"])
                                        for m in PARAMS},
        "2026-12-08 params entirely": {m: dict(PARAMS[m], mu1_med=PRIOR[m]["mu1"],
                                               mu1_lo90=PRIOR[m]["mu1_lo90"],
                                               mu1_hi90=PRIOR[m]["mu1_hi90"],
                                               w_slow_mean=PRIOR[m]["w_slow"],
                                               w_slow_sd=PRIOR[m]["w_slow_sd"])
                                       for m in PARAMS},
    }
    base_val = {}
    for label, pset in variants.items():
        g = np.random.default_rng(SEED + 13)
        row = {m: float(np.median(run(m, g, params=pset.get(m), verbose=False)["unrep"]))
               for m in ("cases", "deaths")}
        attrib[label] = row
        if label == "published (this run)":
            base_val = row
        print(f"  {label:34s} cases {row['cases']:.4f} "
              f"({row['cases'] - base_val['cases']:+.4f})   deaths {row['deaths']:.4f} "
              f"({row['deaths'] - base_val['deaths']:+.4f})")
    g = np.random.default_rng(SEED + 13)
    row, lastrun = {}, {}
    for m in ("cases", "deaths"):
        out = run(m, g, params=variants["2026-12-08 params entirely"][m],
                  r_override=PRIOR_R, pcut_override=PRIOR_P_CUT, verbose=False)
        row[m] = float(np.median(out["unrep"]))
        lastrun[m] = dict(unrep=row[m], still4=float(np.median(out["still"][4])),
                          late=[float(np.median(out["late"][k])) for k in range(1, 5)])
    attrib["2026-12-08 params + its r + its cut"] = row
    print(f"  {'2026-12-08 params + its r + its cut':34s} cases {row['cases']:.4f} "
          f"({row['cases'] - base_val['cases']:+.4f})   deaths {row['deaths']:.4f} "
          f"({row['deaths'] - base_val['deaths']:+.4f})")
    print("  (that last line is the 2026-12-08 forecast re-run on THIS week's code -- "
          "the exact like-for-like week-on-week move; it should reproduce its published "
          "0.922 / 0.908)")
    print("\n  Full like-for-like week-on-week table (same denominator, same code):")
    for m in ("cases", "deaths"):
        lr, cur = lastrun[m], summary[m]
        print(f"    {m:6s} unreported  {lr['unrep']:.3f} -> {cur['unreported']:.3f}  "
              f"({cur['unreported'] - lr['unrep']:+.3f})")
        print(f"           still_+4    {lr['still4']:.3f} -> {cur['still'][3]:.3f}  "
              f"({cur['still'][3] - lr['still4']:+.3f})")
        print(f"           late +1..+4 "
              + " ".join(f"{a:.3f}->{b:.3f}" for a, b in zip(lr["late"], cur["late"])))
    attrib["last_run_like_for_like"] = lastrun

    # -------------------------------------------------------- implied counts ----
    print("\n=== Implied counts (context only; the CSV carries fractions) ===")
    flow = cohort_flow(frame)
    flow5 = cohort_flow(frame, SUN_FACTOR_LAST5)
    counts = {}
    for metric in ("cases", "deaths"):
        f = flow[metric]
        qs = res[metric]["qs"]
        M = sum(qs[k] * R_MED ** (-k) for k in range(len(qs)))
        n_ever = f["completed"] / M          # EVENTUALLY-REPORTED cohort size
        lt = summary[metric]["late"]
        counts[metric] = dict(
            observed=f["observed"], observed_days=f["observed_days"],
            completed=f["completed"], completed_lo=f["lo"], completed_hi=f["hi"],
            completed_last5_sun_factor=flow5[metric]["completed"],
            n_ever_last5_sun_factor=flow5[metric]["completed"] / M,
            M=M, n_ever=n_ever,
            on_time=n_ever * summary[metric]["C_med"][0],
            late=[n_ever * v for v in lt],
            still4=n_ever * summary[metric]["still"][3],
            n_true_context=n_ever / (1 - wnever[metric]["mean"]))
        c = counts[metric]
        print(f"  {metric:6s} report-date flow {f['observed']} over {f['observed_days']} d "
              f"(left boundary {f['left_bound']}, last observed {f['obs_end']}); "
              f"completed with the Sunday factor {SUN_FACTOR[metric]} -> "
              f"{f['completed']:.1f}  [range {f['lo']:.1f}-{f['hi']:.1f}; at the "
              f"last-5 Sunday factor {SUN_FACTOR_LAST5[metric]} -> "
              f"{flow5[metric]['completed']:.1f}]")
        print(f"         M = sum q_k r^-k = {M:.3f};  implied EVENTUALLY-REPORTED cohort "
              f"N ~ {n_ever:.0f}  (at the last-5 Sunday factor, "
              f"{c['n_ever_last5_sun_factor']:.0f})")
        print(f"         on time ~{c['on_time']:.0f}; late +1..+4 ~"
              f"{' / '.join(f'{v:.0f}' for v in c['late'])} (total {sum(c['late']):.0f}); "
              f"still missing after +4 ~{c['still4']:.0f}")
        print(f"         [context, not published] dividing by (1 - w_never) gives a TRUE "
              f"cohort of ~{c['n_true_context']:.0f}")

    OUT_JSON.write_text(json.dumps(dict(
        forecast_date=str(FORECAST_DATE), info_cutoff=INFO_CUTOFF,
        denominator="eventually-reported cohort (NO w_never factor)",
        anchor_date=str(frame["anchor_date"]), anchor_cases=frame["anchor_cases"],
        anchor_deaths=frame["anchor_deaths"],
        anchor_dow=frame["anchor_date"].strftime("%A"),
        current_week_ending=str(frame["current_week_ending"]),
        cohort_flow_days_observed=frame["n_flow_obs"],
        horizons={str(k): str(v) for k, v in frame["horizons"].items()},
        params=PARAMS, mu1_base=MU1_BASE, little_readings=list(LITTLE_READINGS),
        little_ratio=LITTLE_RATIO, little_weight=LITTLE_WEIGHT,
        mu1_mult_floor=MU1_MULT_FLOOR,
        mu1_mult_unfloored=1 + LITTLE_WEIGHT * (LITTLE_RATIO - 1), mu1_mult=MU1_MULT,
        gauge_clean_baseline_mean=GAUGE_CLEAN_BASELINE_MEAN,
        access=dict(share_national=ACCESS_SHARE_NATIONAL,
                    week_overlap=ACCESS_WEEK_OVERLAP,
                    credibility=ACCESS_CREDIBILITY, delta=ACCESS_WSLOW_DELTA,
                    deaths_offset=DC_NORMALISATION_OFFSET),
        r=[R_MED, R_LO90, R_HI90], p_cut={str(k): v for k, v in P_CUT.items()},
        lag=[LAG_LO, LAG_HI], sat_factor=SAT_FACTOR, sun_factor=SUN_FACTOR,
        sun_factor_last5=SUN_FACTOR_LAST5,
        wnever_source=src.name, wnever_md5=md5, wnever=wnever,
        n_draws=N_DRAWS, seed=SEED, summary=summary, reconciliation=recon,
        sensitivity=sens, weight_sensitivity=wsens, access_sensitivity=asens,
        death_wslow_sensitivity=dsens,
        attribution=attrib, counts=counts,
        evidence_md5=evid["file_md5"],
        csv_md5=hashlib.md5(OUT_CSV.read_bytes()).hexdigest()), indent=1, default=str))
    print(f"\nwrote {OUT_JSON.relative_to(ROOT)}")
    print(f"CSV md5 {hashlib.md5(OUT_CSV.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
