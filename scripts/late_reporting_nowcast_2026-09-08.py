#!/usr/bin/env python3
"""Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo EVD outbreak (DRC + Uganda).  forecast_date = 2026-09-08.

Cohort: MMWR-style week Sun 2026-08-30 .. Sat 2026-09-05 (current_week_ending
2026-09-05).  Anchors: DRC 2026-09-05 (INSP sitrep N.114, the latest data used
and simultaneously the last report published INSIDE the cohort week, i.e. the
horizon-0 report), Uganda 2026-07-28 (MoH dashboard as-of, unchanged for a
sixth consecutive scrape and now 42 days stale).

Method
------
Discrete-time delay-distribution nowcast over an occurrence-week cohort, in the
reporting-triangle / right-truncation tradition:

  * Hoehle M, an der Heiden M (2014) Biometrics 70(4):993-1002,
    doi:10.1111/biom.12194
  * McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020) PLoS Comput Biol
    16(4):e1007735, doi:10.1371/journal.pcbi.1007735 -- delay-probability vector
    beta_d applied to an occurrence-week cohort (structure adopted here)
  * Guenther F, Bender A, Katz K, Kuechenhoff H, Hoehle M (2021) Biometrical
    Journal 63(3):490-502, doi:10.1002/bimj.202000112
  * Tariq A, Yan P, Bleichrodt A, Chowell G (2025) Viruses 17(12):1598,
    doi:10.3390/v17121598 (Nowcast-It) -- reverse-time hazards on a
    right-truncated reporting triangle; the delay window m is "choosing the
    most recent 'm' weeks (according to week of reporting) that we believe the
    reporting practice has been reasonably stable"; for the 3 March 2019
    DRC-Ebola data m = 7 was selected (MAE 1.66, MSE 15.13, 95% PI 95.34%),
    ahead of m = 9 (1.87 / 30.49) and m = 11 (2.26 / 46.56).
  * Johnson KE, Tang ML, Tyszka E, et al. (2026) Baseline nowcasting methods
    for handling delays in epidemiological data.  Wellcome Open Res 10:614,
    doi:10.12688/wellcomeopenres.25027.2 -- NEW this run (the peer-reviewed
    version of the baselinenowcast write-up cited in earlier runs).  The
    reporting triangle is the format "where each reference time is a row and
    each reporting delay is a column, this data is known as the 'reporting
    triangle' because the observations form a triangle with the bottom right
    elements not yet observed"; if the unobserved part is ignored "then our
    case counts will be systematically downward biased".  The chain-ladder
    step: "First compute the ratio between the first delay and the second delay
    for all reference times when both delays are fully observed... Divide the
    partially observed row of the first delay column by the ratio to impute the
    missing component."  This is applied in
    scripts/late_reporting_triangle_2026-09-08.py to the ONLY triangle the
    repository contains -- a REVISION triangle over the seven git vintages of
    the daily file -- and its development factors come out at exactly 1.000, so
    the reference-time triangle needed to ESTIMATE the delay PMF is still
    absent and the PMF remains constrained rather than estimated.
  * Charniga K, Park SW, Akhmetzhanov AR, et al. (2024) arXiv:2405.08841 --
    "delays are often right truncated when being estimated in real time"; and
    dynamical bias, "during a rapidly growing or declining outbreak,
    overrepresentation or underrepresentation, respectively, of recently
    infected cases in the data can lead to bias in estimates".
  * Beesley LJ, Osthus D, Del Valle SY (2022) PLoS Comput Biol 18:e1010115,
    doi:10.1371/journal.pcbi.1010115 -- verbatim from the abstract (re-verified
    via Europe PMC this run): "Due to delays in case reporting, however,
    forecasting models may often underestimate the current and future disease
    burden", and among the recommended fallbacks "Provided alternatives include
    excluding recently-reported data and performing sensitivity analysis".
    Why the parameter priors stay wide and are not extrapolated along a trend.
  * Tang J, Rumack A, Wilder B, Rosenfeld R (2025) PLoS Comput Biol
    21(11):e1013709, doi:10.1371/journal.pcbi.1013709 -- verbatim: revision
    forecasts are accurate "particularly in early reporting stages", i.e. most
    recoverable backfill on a confirmed-case stream lands early.

The repository holds only report-date cumulative totals (no line list, no onset
dates).  The delay PMF is a two-component mixture whose SHAPE comes from the
DRC EVD reporting-delay literature and whose WEIGHTS and growth rate are
calibrated against the in-repo series by
scripts/late_reporting_calibration_2026-09-08.py.  Parameter uncertainty is
propagated by Monte Carlo.

No network access at run time; all outbreak inputs come from data/processed/.
"""
from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

import numpy as np
from scipy.stats import gamma as gamma_dist

RNG = np.random.default_rng(20260908)
NDRAW = 400_000

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
OUTDIR = ROOT / "forecasts/future_underreporting"
UNDERREP = ROOT / "forecasts/underreporting"

FORECAST_DATE = dt.date(2026, 9, 8)
CURRENT_WEEK_ENDING = dt.date(2026, 9, 5)           # MMWR-style Sun 08-30 .. Sat 09-05
ANCHOR = {"DRC": dt.date(2026, 9, 5), "Uganda": dt.date(2026, 7, 28)}

# --------------------------------------------------------------- Uganda grid
# Day 0 = Sun 2026-08-30.  The MoH dashboard's last refresh is as-of Tue
# 2026-07-28 = day -33 (thirty-three days BEFORE the cohort week even starts).
# The stall has extended 14 -> 21 -> 28 -> 35 -> 42 days
# ("Updated 42 days ago" in numerical_data_uganda_metadata.json), so the first
# gap is conditioned on G1 > 42 d and the quiescent gap prior is lengthened
# again (median 22 -> 25 d) so the prior is not in tension with its own
# truncation.
UG_LAST_REFRESH_DAY = -33.0
UG_G1_MIN = 42.0                       # observed: no refresh in 42 days
UG_GAP_MEDIAN, UG_GAP_LO90, UG_GAP_HI90 = 25.0, 15.0, 42.0
UG_GAP_CV = 0.5
# Responsiveness s in [0,1]: how far the dashboard would close the gap between
# the stalled cadence (s = 0) and a fully current week-end report (s = 1) if a
# case actually occurred.  CUT 0.42 -> 0.40 this run: a sixth frozen scrape with
# NOT ONE field moving anywhere in either Uganda file (case series still 66 rows
# ending 2026-07-28; the two snapshots still identical except last month's
# total_persons_tested revision, which has not repeated).  The cut is again
# small, and deliberately so, because the countervailing argument has if
# anything strengthened: the 42-day (two-incubation-period) countdown from the
# last case completed 2026-08-02, so a frozen page is now at least as consistent
# with an outbreak-response dashboard being wound down as with a surveillance
# failure -- and a wind-down says nothing about how fast the channel would
# restart for a genuinely resurgent case, which is the event these rows are
# conditional on.
UG_S_MEAN, UG_S_SD = 0.40, 0.28


def lognormal_from_median_ci(median, lo90, hi90, n):
    sigma = (np.log(hi90) - np.log(lo90)) / (2 * 1.6448536269514722)
    return np.exp(np.log(median) + sigma * RNG.standard_normal(n))


def beta_from_mean_sd(mean, sd, n):
    k = mean * (1 - mean) / sd ** 2 - 1
    if k <= 0:
        raise ValueError("sd too large for a Beta with this mean")
    return RNG.beta(mean * k, (1 - mean) * k, n)


def gamma_cdf(t, mean, cv):
    shape = 1.0 / cv ** 2
    return gamma_dist.cdf(np.maximum(t, 0.0), a=shape, scale=mean / shape)


# ---------------------------------------------------------------- w_never
# w_never (the PERMANENT never-captured fraction) is NOT estimated here.  It is
# imported from the dedicated permanent-undercount estimator's in-repo output
# (quantity = underreporting_rate), preferring a SAME-DATE file so the section-8
# bridge is exact and falling back to the newest earlier file with an explicit
# staleness flag.  This run does NOT fall back: forecasts/underreporting/
# 2026-09-08_full.csv exists and its DRC anchor (2026-09-05) is EXACTLY this
# run's DRC anchor, with Uganda on the same frozen 2026-07-28 dashboard stamp.
# So the section-8 bridge is exact and STALE_SD_INFLATE is not applied.
# Medians are taken verbatim either way.
STALE_SD_INFLATE = 1.10


def load_w_never():
    for d in sorted(UNDERREP.glob("*_full*.csv"), reverse=True):
        stem = d.name.split("_")[0]
        if stem > FORECAST_DATE.isoformat():
            continue
        out, anchors = {}, {}
        with d.open() as fh:
            for r in csv.DictReader(fh):
                if r["quantity"] == "underreporting_rate":
                    out[(r["country"], r["metric"])] = (
                        float(r["median"]), float(r["lo90"]), float(r["hi90"]))
                    anchors[r["country"]] = r["anchor_date"]
        if len(out) == 4:
            return d, stem, anchors, out
    raise SystemExit("no permanent-undercount file found")


WN_PATH, WN_DATE, WN_ANCHORS, WN = load_w_never()
WN_STALE = WN_DATE != FORECAST_DATE.isoformat()


def wn_beta(country, metric):
    """(mean, sd) of a Beta matched to the imported median and 90% width."""
    med, lo, hi = WN[(country, metric)]
    sd = (hi - lo) / 3.29
    if WN_STALE:
        sd *= STALE_SD_INFLATE
    return med, sd


# ---------------------------------------------------------------------------
# Per-country / per-metric delay specification.
#
# Two-component mixture over events that are EVER reported:
#   comp 1 = routine pathway (onset -> alert -> sample -> lab -> sitrep)
#   comp 2 = retrospective / backlog pathway (batch reconciliation, insecure
#            zones, posthumous confirmation, community-death swabbing)
# plus w_never (above) and a publication-lag / report-availability grid.
#
# Changes vs the 2026-09-01 run, with the in-repo evidence for each
# (scripts/late_reporting_evidence_2026-09-08.py,
#  scripts/late_reporting_triangle_2026-09-08.py,
#  scripts/late_reporting_calibration_2026-09-08.py):
#
#  * growth r 0.955 -> 0.980, 90% band widened 0.84-1.10 -> 0.86-1.12.  The
#    readings SPLIT harder than last week because the two metrics moved in
#    opposite directions: the case report-flow rose 527 -> 563 (ratio 1.068)
#    while the death flow fell 269 -> 264 (0.981).  Naive per-day ratios
#    1.068 / 0.981; de-dumped 7/9/12-week convolution fits 0.933 / 0.874 /
#    0.887 (cases) and 0.771 / 0.781 / 0.809 (deaths); fast-component-only
#    de-dumped 0.939 / 0.886 and 0.823 / 0.829; log-linear regression on daily
#    per-day increments 1.010 (21 d) / 0.966 (28 d) / 0.995 (35 d) for cases and
#    0.906 / 0.892 / 0.939 for deaths; NNLS Tikhonov deconvolution 1.03-1.05 for
#    both metrics, invariant across lambda in [0.001, 0.15]; CFR-triangulation
#    optima (against the SAME-DATE rho_c = 0.597 / rho_d = 0.761) 1.060 for the
#    current week, 1.000 for the previous week, 0.980 for the 4-week pool and
#    0.985 for the 8-week de-dumped pool.  The strict minimax over the
#    current-week and 4-week-pooled variants is r = 1.016 (worst residual
#    5.68%); 0.980 is published instead because it is the EXACT optimum of the
#    4-week pooled variant (residual 0.22%), sits inside the stable cluster
#    formed with the 8-week pool (0.985) and the previous week (1.000), and the
#    single-week optimum of 1.060 rests on one week's death:case ratio (0.4689)
#    that is 11% below the 4-week pool and is largely a case-side numerator
#    effect.  Section (e) of the calibration shows C_0 moves by 0.003 across
#    r in [0.90, 1.05], so this is a soft judgement for the CSV and a hard one
#    only for the implied counts.
#  * DRC cases w2 0.170 -> 0.155, mu1 and mu2 held (7.2 / 24.0); mu1's 90% band
#    TIGHTENED 5.3-10.2 -> 5.6-9.6 and w2's sd 0.075 -> 0.070.  Mean delay
#    10.06 -> 9.80 d.  Evidence:
#      (i) the cohort week is the FIRST fully observed one for cases since the
#          week ending 08-15: 7/7 genuine single-day observations and BOTH week
#          boundaries observed, so no completion, no bracket and no smearing.
#          Its CV is 0.169, against 0.164 (08-29) and 0.171 (08-22) -- three
#          consecutive fully observed weeks at CV 0.164-0.171.  Last run this
#          statistic could not be computed at all (2/7 genuine observations).
#      (ii) the two August case "dumps" have been WITHDRAWN by the data.  The
#          2026-09-01 run detected +113 on 08-09 and used it as its whole
#          measured lumpy-backfill share (5.0% over four weeks).  The feed has
#          since restated the 08-08 cell from 4209 to 4294 (git vintage
#          2026-09-01 -> 2026-09-08), and with the corrected boundary neither
#          08-09 nor 08-11 fires the detector.  The four-week visible batch
#          excess is now 0.0% of flow for BOTH metrics and the last surviving
#          dump is 2026-07-22, forty-five days before the week end.  Less
#          measured lumpiness = less weight on the retrospective component.
#      (iii) BRAKE, and the reason the cut is small: the stock of suspected
#          cases in isolation is still elevated and still rising in level
#          (cohort-week mean 812.7 against 794.4 and 777.6 in the two previous
#          weeks; series high 896 on 08-28; 851 on 09-05), and
#          national_suspected_cases_under_investigation has been dead since
#          2026-08-05 (34 days), so the largest pipeline gauge is unreadable.
#          A smooth report-date series bounds the VARIANCE of the daily
#          reporting process, not the MEAN delay -- it argues against a lumpy
#          retrospective channel (w2), which is what is cut, and not against a
#          long routine delay (mu1), which is held.
#      (iv) 9.80 d still sits 1.2-2.1 d BELOW the mature-response DRC EVD
#          benchmarks (Akhmetzhanov et al. 11.6 d; Mizumoto et al. 11.0 d;
#          Tariq et al. 3.3 weeks in Sept 2018 falling from 17.4 weeks), which
#          is justified only because all of those come from WEEKLY WHO sitreps
#          whereas INSP publishes DAILY (1.000 sitreps/day, N.15 = 05-29 ->
#          N.114 = 09-05, 99 numbers in 99 days).  That gap is the brake on any
#          further shortening.
#  * DRC deaths w2 0.41 -> 0.395 (mu1, mu2 held); w2's sd WIDENED 0.10 -> 0.105.
#    Mean delay 11.36 -> 11.12 d.  The apparent cumulative CFR drift has now
#    run to zero and turned slightly negative: +0.00196 (08-15) -> +0.00128
#    (08-22) -> +0.00039 (08-29) -> -0.00016 /day (09-05), the first negative
#    reading in the series; the weekly death:case ratio fell 0.5104 -> 0.4689
#    and the 4-week pooled 0.5469 -> 0.5260; the resolved-outcome CFR fell for a
#    sixth week (0.6806 -> 0.6722); no death batch anywhere in 45 days.
#    Retrospective attribution onto older cohorts has decelerated to a halt.
#    The BRAKES, and why the cut is smaller than the signals alone would
#    support and the prior is widened rather than narrowed: (a) the cohort
#    week's death series got LUMPIER, CV 0.160 -> 0.278 (values 39, 57, 32, 33,
#    23, 39, 41) -- +57 on 08-31 is 1.5x the trailing median, below the dump
#    threshold but visible; (b) part of the d:c fall is a case-side numerator
#    effect (cases +6.8%, deaths -1.9%), not new information about death delay;
#    (c) Beesley et al. 2022 -- a multi-week monotone drift in an indirectly
#    identified parameter is a reason to widen.  Deaths keep a bigger head AND a
#    fatter tail than cases (q0 0.132 vs 0.100; q_3+ 0.247 vs 0.164) and their
#    mean delay still exceeds the case delay, by 1.3 d.
#  * Uganda: stalled-renewal grid retained; G1 > 42 d (was 35), quiescent gap
#    prior median 25 d (was 22), last refresh at day -33 (was -26), s cut
#    0.42 -> 0.40 (see above).
SPECS = {
    ("DRC", "cases"): dict(
        mu1=(7.2, 5.6, 9.6), cv1=(0.65, 0.50, 0.85),
        mu2=(24.0, 15.0, 36.0), cv2=(0.50, 0.38, 0.68),
        w2=(0.155, 0.070),
        w_never=wn_beta("DRC", "cases"),
        cadence="drc",
        growth=(0.980, 0.86, 1.12),
    ),
    ("DRC", "deaths"): dict(
        mu1=(5.0, 3.0, 7.5), cv1=(0.70, 0.50, 0.95),
        mu2=(20.5, 13.0, 31.5), cv2=(0.55, 0.40, 0.75),
        w2=(0.395, 0.105),
        w_never=wn_beta("DRC", "deaths"),
        cadence="drc",
        growth=(0.980, 0.86, 1.12),
    ),
    ("Uganda", "cases"): dict(
        mu1=(5.0, 3.5, 8.0), cv1=(0.60, 0.45, 0.85),
        mu2=(16.0, 10.0, 26.0), cv2=(0.60, 0.45, 0.85),
        w2=(0.10, 0.05),
        w_never=wn_beta("Uganda", "cases"),
        cadence="uganda",
        growth=(0.980, 0.85, 1.15),
    ),
    ("Uganda", "deaths"): dict(
        mu1=(6.0, 4.0, 9.0), cv1=(0.60, 0.45, 0.85),
        mu2=(18.0, 11.0, 28.0), cv2=(0.60, 0.45, 0.85),
        w2=(0.32, 0.10),
        w_never=wn_beta("Uganda", "deaths"),
        cadence="uganda",
        growth=(0.980, 0.85, 1.15),
    ),
}


def truncated_gamma(mean, cv, lo, n):
    """Gamma(mean, cv) conditioned on X > lo, by inverse-CDF sampling."""
    shape = 1.0 / cv ** 2
    scale = mean / shape
    p_lo = gamma_dist.cdf(lo, a=shape, scale=scale)
    u = p_lo + (1.0 - p_lo) * RNG.uniform(0.0, 1.0, n)
    return gamma_dist.ppf(np.clip(u, 0.0, 1 - 1e-12), a=shape, scale=scale)


def uganda_cutoffs(n):
    """Data-cut day of the last Uganda dashboard refresh available by the end of
    week +k, k = 0..4, as a (5, n) array.

    Quiescent branch: a renewal process of refreshes starting from the last
    observed one (2026-07-28 = day -33).  The FIRST gap is conditioned on the
    directly observed fact that no refresh had happened by 2026-09-08 (day 9),
    i.e. G1 > 42 d.  Reactive branch: a week-end report at day 6 + 7k.  A
    continuous responsiveness s interpolates the two, which avoids the bimodal,
    unstable median a hard two-branch mixture would produce.
    """
    mu_gap = lognormal_from_median_ci(UG_GAP_MEDIAN, UG_GAP_LO90, UG_GAP_HI90, n)
    t = UG_LAST_REFRESH_DAY + truncated_gamma(mu_gap, UG_GAP_CV, UG_G1_MIN, n)
    refresh = [t.copy()]
    for _ in range(6):                       # enough to reach beyond day 34
        shape = 1.0 / UG_GAP_CV ** 2
        t = t + RNG.gamma(shape, mu_gap / shape, n)
        refresh.append(t.copy())
    refresh = np.array(refresh)              # (7, n)
    print(f"    [Uganda] median first refresh at day "
          f"{np.median(refresh[0]):.1f} (week +1 ends day 13, +2 day 20, "
          f"+3 day 27, +4 day 34)")

    s = beta_from_mean_sd(UG_S_MEAN, UG_S_SD, n)
    lag_w = RNG.uniform(0.25, 1.5, n)
    lag_c = RNG.uniform(1.0, 3.0, n)
    out = []
    for k in range(5):
        deadline = 6.0 + 7.0 * k
        seen = np.where(refresh <= deadline, refresh, -np.inf)
        last = np.maximum(seen.max(axis=0), UG_LAST_REFRESH_DAY)
        stalled = last - lag_w
        reactive = deadline - lag_c
        out.append((1.0 - s) * stalled + s * reactive)
    return np.array(out)


def cutoff_days(cadence, n):
    if cadence == "drc":
        # INSP publishes a sitrep every calendar day: the metadata's fallback
        # logs pin N.15 = 2026-05-29 through N.114 = 2026-09-05, i.e. 99 report
        # numbers across 99 days = exactly 1.000 sitreps/day.  So the report at
        # the end of week +k is dated day 6 + 7k with a data cut L days earlier.
        # The horizon-0 report is N.114 dated 2026-09-05 (day 6), which is also
        # this run's DRC anchor: unlike the 2026-09-01 run, horizon 0 and the
        # anchor coincide.
        lag = RNG.uniform(0.5, 2.0, n)
        return np.array([6.0 + 7.0 * k - lag for k in range(5)])
    return uganda_cutoffs(n)


def simulate(country, metric):
    spec = SPECS[(country, metric)]
    n = NDRAW
    mu1 = lognormal_from_median_ci(*spec["mu1"], n)
    cv1 = lognormal_from_median_ci(*spec["cv1"], n)
    mu2 = lognormal_from_median_ci(*spec["mu2"], n)
    cv2 = lognormal_from_median_ci(*spec["cv2"], n)
    w2 = beta_from_mean_sd(*spec["w2"], n)
    w_never = beta_from_mean_sd(*spec["w_never"], n)
    r = lognormal_from_median_ci(*spec["growth"], n)
    cuts = cutoff_days(spec["cadence"], n)

    u = np.arange(7)[None, :]                       # onset day within the week
    g = r[:, None] ** (u / 7.0)
    wu = g / g.sum(axis=1, keepdims=True)

    def cum_reported(cut):
        avail = cut[:, None] - u
        f = (1 - w2)[:, None] * gamma_cdf(avail, mu1[:, None], cv1[:, None]) \
            + w2[:, None] * gamma_cdf(avail, mu2[:, None], cv2[:, None])
        return (1 - w_never) * (wu * f).sum(axis=1)

    cum = {k: cum_reported(cuts[k]) for k in range(5)}
    return dict(
        unreported_this_week=1.0 - cum[0],
        late={k: cum[k] - cum[k - 1] for k in range(1, 5)},
        still={k: 1.0 - cum[k] for k in range(1, 5)},
        cum=cum,
        mean_delay=(1 - w2) * mu1 + w2 * mu2,
        w_never=w_never,
    )


QS = [0.05, 0.25, 0.5, 0.75, 0.95]
CLIP_LO, CLIP_HI = 0.002, 0.995
# Floor on the median same-week reported fraction C_0.  Uganda's Monte-Carlo
# median C_0 is exactly 0 (no dashboard refresh occurred inside the cohort week
# -- its as-of date is 33 days BEFORE the week starts -- and the median draw has
# none), which would put unreported_this_week at the 1.000 extreme.  The floor
# keeps it off the boundary; every downstream median is read off the SAME
# floored curve so the coherence identities stay exact.
C0_FLOOR = 0.006
# Minimum weekly increment of the median cumulative curve, to keep every
# late_report_fraction strictly positive when the median cumulative curve is
# locally flat (a step-like curve on the Uganda side).  Both coherence
# identities stay exact because all three quantities are read off the same C_k.
# For DRC every step is an order of magnitude larger, so this is inert there.
MIN_STEP = 0.002


def quantiles(x):
    lo90, lo50, med, hi50, hi90 = np.quantile(x, QS)
    return dict(median=med, lo50=lo50, hi50=hi50, lo90=lo90, hi90=hi90)


def enforce_order(d):
    c = {k: float(np.clip(v, CLIP_LO, CLIP_HI)) for k, v in d.items()}
    m = c["median"]
    lo50 = min(c["lo50"], m)
    hi50 = max(c["hi50"], m)
    return dict(median=m, lo50=lo50, hi50=hi50,
                lo90=min(c["lo90"], lo50), hi90=max(c["hi90"], hi50))


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)
    hwe = {k: CURRENT_WEEK_ENDING + dt.timedelta(days=7 * k) for k in range(5)}

    print(f"w_never imported from {WN_PATH.relative_to(ROOT)} "
          f"(forecast_date {WN_DATE}, anchors {WN_ANCHORS})"
          + (f"   [STALE by one run: no {FORECAST_DATE} file exists; medians taken "
             f"verbatim, Beta sd inflated x{STALE_SD_INFLATE}]" if WN_STALE else "   [same date]"))
    for k, v in WN.items():
        print(f"    {k[0]:7} {k[1]:6}: {v[0]:.3f}  [90% {v[1]:.3f}-{v[2]:.3f}]")

    rows, summary = [], {}
    for country in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            sim = simulate(country, metric)
            q0 = quantiles(sim["unreported_this_week"])
            lateq = {k: quantiles(sim["late"][k]) for k in range(1, 5)}
            stillq = {k: quantiles(sim["still"][k]) for k in range(1, 5)}

            # All medians read off the SAME pointwise-median cumulative curve
            # C_k, so both coherence identities hold exactly at 3 dp and
            # still_unreported is non-increasing by construction.
            C = {k: round(float(np.median(sim["cum"][k])), 3) for k in range(5)}
            C[0] = max(C[0], C0_FLOOR)
            for k in range(1, 5):
                C[k] = round(max(C[k], C[k - 1] + MIN_STEP), 3)
            m0 = round(1.0 - C[0], 3)
            late_med = {k: round(C[k] - C[k - 1], 3) for k in range(1, 5)}
            still_med = {k: round(1.0 - C[k], 3) for k in range(1, 5)}
            assert still_med[4] > 0 and min(late_med.values()) >= 0

            a = ANCHOR[country].isoformat()

            def emit(quantity, horizon, wk, d):
                d = enforce_order(d)
                rows.append([
                    FORECAST_DATE.isoformat(), a, CURRENT_WEEK_ENDING.isoformat(),
                    country, metric, quantity, horizon, wk.isoformat(),
                    f"{d['median']:.3f}", f"{d['lo50']:.3f}", f"{d['hi50']:.3f}",
                    f"{d['lo90']:.3f}", f"{d['hi90']:.3f}"])

            emit("unreported_this_week", "0", hwe[0], dict(q0, median=m0))
            for k in range(1, 5):
                emit("late_report_fraction", f"+{k}", hwe[k], dict(lateq[k], median=late_med[k]))
            for k in range(1, 5):
                emit("still_unreported_fraction", f"+{k}", hwe[k],
                     dict(stillq[k], median=still_med[k]))

            summary[(country, metric)] = dict(
                m0=m0, q0=q0, late=late_med, still=still_med, C=C,
                mean_delay=np.quantile(sim["mean_delay"], [0.05, 0.5, 0.95]),
                w_never=np.quantile(sim["w_never"], [0.05, 0.5, 0.95]))

    out = OUTDIR / f"{FORECAST_DATE.isoformat()}_full.csv"
    v = 1
    while out.exists():
        v += 1
        out = OUTDIR / f"{FORECAST_DATE.isoformat()}_full_v{v}.csv"
    header = ["forecast_date", "anchor_date", "current_week_ending", "country",
              "metric", "quantity", "horizon", "horizon_week_ending",
              "median", "lo50", "hi50", "lo90", "hi90"]
    with out.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    print(f"\nwrote {out}  ({len(rows)} data rows)")

    print()
    for (c, m), s in summary.items():
        md = s["mean_delay"]
        rec = sum(s["late"].values())
        print(f"--- {c} / {m}")
        print(f"    implied mean delay (d): {md[1]:.1f}  [90% {md[0]:.1f}-{md[2]:.1f}]")
        print(f"    w_never (perm. tail)  : {s['w_never'][1]:.3f} "
              f"[90% {s['w_never'][0]:.3f}-{s['w_never'][2]:.3f}]")
        print("    C_k (cum. reported)   : " + ", ".join(f"{s['C'][k]:.3f}" for k in range(5)))
        print(f"    unreported_this_week  : {s['m0']:.3f} "
              f"[50% {s['q0']['lo50']:.3f}-{s['q0']['hi50']:.3f}] "
              f"[90% {s['q0']['lo90']:.3f}-{s['q0']['hi90']:.3f}]")
        print("    late +1..+4           : " + ", ".join(f"{s['late'][k]:.3f}" for k in range(1, 5))
              + f"   (recoverable total {rec:.3f}"
              + (f", {100*(s['late'][1]+s['late'][2])/rec:.0f}% of it by +2)" if rec else ")"))
        print("    still +1..+4          : " + ", ".join(f"{s['still'][k]:.3f}" for k in range(1, 5)))
        print(f"    coherence sum(late)+still_+4 = {rec + s['still'][4]:.3f} vs "
              f"unreported {s['m0']:.3f}")
        print(f"    bridge: still_+4 {s['still'][4]:.3f} = permanent {s['w_never'][1]:.3f} "
              f"+ pipeline-beyond-+4 {s['still'][4]-s['w_never'][1]:.3f}")

    # ------------------------------------------------------- implied counts
    # Report-date totals for the cohort week (MMWR Sun 2026-08-30 .. Sat
    # 2026-09-05) read straight off data/processed/DRC_numerical_data_daily.csv
    # -- NO repairs, NO completion, NO bracket: both boundaries and all seven
    # interior days are observed for both metrics for the first time since the
    # week ending 2026-08-15.
    #   cases  : 6604 (09-05) - 6041 (08-29) = 563
    #   deaths : 3175 (09-05) - 2911 (08-29) = 264
    # No batch dump was detected inside the cohort week (nor in the 45 days
    # before it) for either metric.
    #   N_eventually_reported(W) = R_W / M ; N_true(W) = that / (1 - w_never)
    # with M = sum_j q_j r^-j from the calibration script; at r = 0.980,
    # M_cases = 1.032 and M_deaths = 1.035.
    flows = {("DRC", "cases"): (563, 1.032, "both boundaries observed, 7/7 days"),
             ("DRC", "deaths"): (264, 1.035, "both boundaries observed, 7/7 days")}
    print()
    print("Implied counts for the current-week (2026-08-30..2026-09-05) cohort")
    for (c, m), s in summary.items():
        if (c, m) not in flows:
            print(f"  {c}/{m}: 0 reported since 2026-06-21 (79 d); the 42-day countdown from "
                  f"the last case completed 2026-08-02, four weeks before this cohort week -> "
                  f"cohort ~0.  Fractions are conditional on an event having occurred.")
            continue
        R, M, note = flows[(c, m)]
        n_true = R / M / (1 - s["w_never"][1])
        print(f"  {c}/{m}: R_W={R} ({note}) / M={M:.3f} / (1-{s['w_never'][1]:.3f}) "
              f"-> N_true(week) ~ {n_true:,.0f}")
        print(f"      on time in the 2026-09-05 sitrep (N.114) ~ {n_true*(1-s['m0']):,.0f}; "
              "late +1..+4 ~ " + ", ".join(f"{n_true*s['late'][k]:,.0f}" for k in range(1, 5))
              + f" (total ~{n_true*sum(s['late'].values()):,.0f}); "
              f"still missing at +4 ~ {n_true*s['still'][4]:,.0f} "
              f"(permanently ~{n_true*s['w_never'][1]:,.0f})")
    return out


if __name__ == "__main__":
    main()
