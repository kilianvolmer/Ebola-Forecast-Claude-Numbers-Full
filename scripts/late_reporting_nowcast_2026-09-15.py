#!/usr/bin/env python3
"""Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo EVD outbreak (DRC + Uganda).  forecast_date = 2026-09-15.

Cohort: MMWR-style week Sun 2026-09-06 .. Sat 2026-09-12 (current_week_ending
2026-09-12).  Anchors: DRC 2026-09-12 (INSP sitrep N.121, the latest data used
and simultaneously the last report published INSIDE the cohort week, i.e. the
horizon-0 report), Uganda 2026-07-28 (MoH dashboard as-of, unchanged for a
SEVENTH consecutive scrape and now 49 days stale).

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
    doi:10.3390/v17121598, PMID 41472268 (Nowcast-It) -- reverse-time hazards on
    a right-truncated reporting triangle, demonstrated on "publicly available
    weekly Ebola case data from the Democratic Republic of Congo"; the delay
    window m is "choosing the most recent 'm' weeks (according to week of
    reporting) that we believe the reporting practice has been reasonably
    stable"; for the 3 March 2019 DRC-Ebola data m = 7 was selected.
  * Johnson KE, Tang ML, Tyszka E, et al.  Baseline nowcasting methods for
    handling delays in epidemiological data.  Wellcome Open Res 10:614,
    doi:10.12688/wellcomeopenres.25027.2, PMID 41868477 -- verbatim from the
    abstract (re-verified via Europe PMC this run): "reporting delays can create
    downward bias in the latest data".  The chain-ladder machinery it documents
    is applied in scripts/late_reporting_triangle_2026-09-15.py to the only
    triangle the repository contains -- a REVISION triangle over the EIGHT git
    vintages of the daily file -- whose one-step development factors are exactly
    1.0000 everywhere, so the reference-time triangle needed to ESTIMATE the
    delay PMF is still absent and the PMF remains constrained, not estimated.
  * Mellor J, Tang ML, Finch E, et al. (2025) An application of nowcasting
    methods: Cases of norovirus during the winter 2023/2024 in England.  PLoS
    Comput Biol 21(2):e1012849, doi:10.1371/journal.pcbi.1012849, PMID 39982965
    -- NEW this run.  Verbatim: "In real-time, cases n_t,d cannot exist when
    d>T-t which introduces a right truncation"; "The distribution of d shows few
    reports on d=0, a peak at 1-2 days and most reports within 7 days"; and
    "Across each week approximately 20% of the data are revisions (cases added
    the following week)".  An external, published magnitude for the SHAPE used
    here (small q_0, mass at +1) on a fast specimen-date stream in a
    high-capacity system -- and therefore a floor, not a target, for a DRC EVD
    stream that must be slower.
  * Charniga K, Park SW, Akhmetzhanov AR, et al. (2024) arXiv:2405.08841 --
    verbatim (re-verified this run): "Second, delays are often right truncated
    when being estimated in real time (not all events that have occurred have
    been observed yet)"; and "Third, during a rapidly growing or declining
    outbreak, overrepresentation or underrepresentation, respectively, of
    recently infected cases in the data can lead to bias in estimates".  Why the
    within-week growth r is carried explicitly through the PMF.
  * Beesley LJ, Osthus D, Del Valle SY (2022) PLoS Comput Biol 18:e1010115,
    doi:10.1371/journal.pcbi.1010115, PMID 35658007 -- verbatim from the
    abstract (re-verified via Europe PMC this run): "Due to delays in case
    reporting, however, forecasting models may often underestimate the current
    and future disease burden".  Why the parameter priors stay wide and are not
    extrapolated along a trend.
  * Tang J, Rumack A, Wilder B, Rosenfeld R (2025) PLoS Comput Biol
    21(11):e1013709, doi:10.1371/journal.pcbi.1013709, PMID 41264651 --
    verbatim (re-verified): "Epidemic data streams undergo frequent revisions
    due to reporting delays ('backfill') and other factors", and Delphi-RF
    "delivers accurate revision forecasts, particularly in early reporting
    stages".

The repository holds only report-date cumulative totals (no line list, no onset
dates).  The delay PMF is a two-component mixture whose SHAPE comes from the
DRC EVD reporting-delay literature and whose WEIGHTS and growth rate are
calibrated against the in-repo series by
scripts/late_reporting_calibration_2026-09-15.py.  Parameter uncertainty is
propagated by Monte Carlo.

No network access at run time; all outbreak inputs come from data/processed/.
"""
from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

import numpy as np
from scipy.stats import gamma as gamma_dist

RNG = np.random.default_rng(20260915)
NDRAW = 400_000

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
OUTDIR = ROOT / "forecasts/future_underreporting"
UNDERREP = ROOT / "forecasts/underreporting"

FORECAST_DATE = dt.date(2026, 9, 15)
CURRENT_WEEK_ENDING = dt.date(2026, 9, 12)          # MMWR-style Sun 09-06 .. Sat 09-12
ANCHOR = {"DRC": dt.date(2026, 9, 12), "Uganda": dt.date(2026, 7, 28)}

# --------------------------------------------------------------- Uganda grid
# Day 0 = Sun 2026-09-06.  The MoH dashboard's last refresh is as-of Tue
# 2026-07-28 = day -40 (forty days BEFORE the cohort week even starts).
# The stall has extended 14 -> 21 -> 28 -> 35 -> 42 -> 49 days
# ("Updated 49 days ago" in numerical_data_uganda_metadata.json), so the first
# gap is conditioned on G1 > 49 d and the quiescent gap prior is lengthened
# again (median 25 -> 29 d, 90% 15-42 -> 17-49) so the prior is not in tension
# with its own truncation.
UG_LAST_REFRESH_DAY = -40.0
UG_G1_MIN = 49.0                       # observed: no refresh in 49 days
UG_GAP_MEDIAN, UG_GAP_LO90, UG_GAP_HI90 = 29.0, 17.0, 49.0
UG_GAP_CV = 0.5
# Responsiveness s in [0,1]: how far the dashboard would close the gap between
# the stalled cadence (s = 0) and a fully current week-end report (s = 1) if a
# case actually occurred.  CUT 0.40 -> 0.38 this run: a SEVENTH frozen scrape
# with not one field moving in either Uganda file (case series still 66 rows
# ending 2026-07-28; the two snapshots identical except last month's
# total_persons_tested revision, which has now failed to repeat three times).
# The cut stays small and deliberately so: the 42-day (two-incubation-period)
# countdown from the last case completed 2026-08-02, five full weeks before this
# cohort week began, so a frozen page is at least as consistent with an
# outbreak-response dashboard being wound down as with a surveillance failure --
# and a wind-down says almost nothing about how fast the channel would restart
# for the genuinely resurgent case these rows are conditional on.
UG_S_MEAN, UG_S_SD = 0.38, 0.28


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
# staleness flag.  THIS RUN DOES NOT FALL BACK:
# forecasts/underreporting/2026-09-15_full.csv exists, so STALE_SD_INFLATE is
# not applied.  Note its DRC anchor is 2026-09-10, two days behind this run's
# 2026-09-12 -- that estimator deliberately anchors on the GitHub mirror's last
# date rather than on the two provisional INSP grid-scrape days (09-11, 09-12).
# Its Uganda anchor (2026-07-28) is identical to this run's.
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
# Changes vs the 2026-09-08 run, with the in-repo evidence for each
# (scripts/late_reporting_evidence_2026-09-15.py,
#  scripts/late_reporting_triangle_2026-09-15.py,
#  scripts/late_reporting_calibration_2026-09-15.py):
#
#  * growth r 0.980 -> 0.989, 90% band 0.86-1.12 -> 0.87-1.12.  This is the
#    STRICT MINIMAX over the current-week and 4-week-pooled CFR variants, and
#    unlike last run the minimax is publishable: its worst residual is 0.71%
#    (last run 5.68%), because the variant optima have converged -- current week
#    0.995 (residual 0.20%), 4-week pooled 0.985 (0.01%), 8-week de-dumped pool
#    0.980 (0.22%), previous week 1.045 (0.28%).  All five variants are computed
#    against the SAME-DATE rho_c = 0.597 / rho_d = 0.764 and p_bench = 0.390 /
#    p_obs = 0.5066 of reasoning/2026-09-15_underreporting-full.md.  Last run the current-week
#    optimum was an outlying 1.060 driven by one week's death:case ratio of
#    0.4689; that ratio rebounded to 0.5034 this week and the outlier is gone.
#    Corroborating reads: naive per-day report-flow ratios cases 1.059 / deaths
#    1.136; 7-week convolution fits 0.988 (cases) and 0.846 (deaths), 9-week
#    0.935-0.952 / 0.871-0.903, 12-week 0.854-0.902 / 0.784-0.837;
#    fast-component-only de-dumped 0.989/0.941 and 0.880/0.897; NNLS Tikhonov
#    deconvolution 1.03-1.05 (cases) and 1.00-1.05 (deaths), invariant in
#    lambda; log-linear regression on daily increments 1.093/1.031/0.992
#    (cases, 21/28/35 d) and 1.046/0.976/0.944 (deaths).  Section (e) of the
#    calibration shows C_0 moves by 0.003 (cases) / 0.005 (deaths) across
#    r in [0.90, 1.05] while N_true moves ~29%, so this is a soft judgement for
#    the CSV and a hard one only for the implied counts.
#  * DRC cases w2 0.155 -> 0.145, mu1 and mu2 held (7.2 / 24.0); mu1's 90% band
#    TIGHTENED 5.6-9.6 -> 5.7-9.3 and w2's sd 0.070 -> 0.065.  Mean delay
#    9.80 -> 9.64 d.  Evidence:
#      (i) the cohort week's genuine single-day case CV is 0.104 -- the
#          LOWEST in the series and a sharp fall from 0.169 (09-05), 0.164
#          (08-29) and 0.171 (08-22).  Four consecutive fully observed weeks,
#          7/7 genuine days, both boundaries observed.  Values 82, 71, 86, 99,
#          80, 91, 87: no day is even 1.2x the trailing 7-day median.
#      (ii) the dump detector fires NOWHERE in 52 days (last dump 2026-07-22);
#          the four-week visible batch excess is 0.0% of flow for both metrics
#          for a second consecutive run, and the detector has full power inside
#          the cohort week (7/7 genuine days), so this is a real negative result.
#      (iii) the pending-pool pressure gauge that IS readable has now fallen
#          twice: isolation stock / weekly confirmations 1.507 (08-29) -> 1.444
#          (09-05) -> 1.384 (09-12).  Last run this only removed an
#          anti-shortening signal; a second consecutive fall makes it a weak
#          pro-shortening one.
#      (iv) the 2026-09-08 -> 2026-09-15 vintage step is the FIRST in the
#          series with ZERO restatements AND ZERO back-fills -- 7 new
#          leading-edge rows and nothing else touched.
#      (v) BRAKES, and why the cut is small.  A smooth report-date series bounds
#          the VARIANCE of the daily reporting process, not the MEAN delay: it
#          argues against a lumpy retrospective channel (w2), which is what is
#          cut, and not against a long routine delay (mu1), which is held.
#          national_suspected_cases_under_investigation has had no value since
#          2026-08-05 (41 days), so the LARGEST pipeline gauge is unreadable and
#          the isolation stock is still 38% above weekly confirmations with its
#          series high (896) only two and a half weeks old.  And 9.64 d already
#          sits 1.4-2.3 d BELOW the three mature-response DRC EVD benchmarks
#          (Mizumoto et al. 11.0 d; Akhmetzhanov et al. 11.6 d; Tariq et al.
#          3.3 weeks in Sept 2018, down from 17.4 weeks), a gap justified only
#          by INSP's DAILY publication (N.15 = 2026-05-29 -> N.121 = 2026-09-12,
#          106 numbers in 106 days = exactly 1.000 sitreps/day) against those
#          studies' WEEKLY WHO sitreps.  That gap is the brake on any further
#          shortening.
#  * DRC deaths w2 0.395 -> 0.390 (mu1, mu2 held); w2's sd NARROWED 0.105 ->
#    0.100, reversing last run's widening.  Mean delay 11.12 -> 11.04 d.
#    The brake that forced last run's widening has been withdrawn by the data:
#    the death CV fell 0.278 -> 0.121 (values 51, 41, 43, 39, 49, 39, 38), so
#    the single lumpy week (the +57 on 2026-08-31) did not repeat and the death
#    channel is now the SMOOTHER of the two on a four-week view.  The 4-week
#    pooled death:case ratio fell again, 0.5260 -> 0.5100, and no death batch
#    has fired in 52 days.  COUNTER-SIGNALS, and why the cut is only 0.005 and
#    the mean barely moves: the weekly d:c ratio REBOUNDED 0.4689 -> 0.5034 and
#    the apparent cumulative CFR drift turned back slightly positive
#    (-0.00016 -> +0.00027 /day), i.e. retrospective attribution onto older case
#    cohorts is oscillating about zero rather than having stopped; the
#    resolved-outcome CFR could NOT be computed this week at all, because the
#    2026-09-12 grid scrape's recovered value (7) was a mis-parse the pipeline
#    correctly rejected and recoveries therefore stop at 2026-09-10 -- a
#    measurement lost, not a signal; and a death batch is 52 days overdue
#    against a historical spacing of roughly a fortnight.  Deaths keep a bigger
#    head AND a fatter tail than cases (q0 0.133 vs 0.101; q_3+ 0.244 vs 0.158)
#    and their mean delay still exceeds the case delay, now by 1.40 d (was 1.32).
#  * Uganda: stalled-renewal grid retained; G1 > 49 d (was 42), quiescent gap
#    prior median 29 d (was 25) with 90% 17-49 d (was 15-42), last refresh at
#    day -40 (was -33), s cut 0.40 -> 0.38 (see above).
SPECS = {
    ("DRC", "cases"): dict(
        mu1=(7.2, 5.7, 9.3), cv1=(0.65, 0.50, 0.85),
        mu2=(24.0, 15.0, 36.0), cv2=(0.50, 0.38, 0.68),
        w2=(0.145, 0.065),
        w_never=wn_beta("DRC", "cases"),
        cadence="drc",
        growth=(0.989, 0.87, 1.12),
    ),
    ("DRC", "deaths"): dict(
        mu1=(5.0, 3.0, 7.5), cv1=(0.70, 0.50, 0.95),
        mu2=(20.5, 13.0, 31.5), cv2=(0.55, 0.40, 0.75),
        w2=(0.390, 0.100),
        w_never=wn_beta("DRC", "deaths"),
        cadence="drc",
        growth=(0.989, 0.87, 1.12),
    ),
    ("Uganda", "cases"): dict(
        mu1=(5.0, 3.5, 8.0), cv1=(0.60, 0.45, 0.85),
        mu2=(16.0, 10.0, 26.0), cv2=(0.60, 0.45, 0.85),
        w2=(0.10, 0.05),
        w_never=wn_beta("Uganda", "cases"),
        cadence="uganda",
        growth=(0.989, 0.85, 1.15),
    ),
    ("Uganda", "deaths"): dict(
        mu1=(6.0, 4.0, 9.0), cv1=(0.60, 0.45, 0.85),
        mu2=(18.0, 11.0, 28.0), cv2=(0.60, 0.45, 0.85),
        w2=(0.32, 0.10),
        w_never=wn_beta("Uganda", "deaths"),
        cadence="uganda",
        growth=(0.989, 0.85, 1.15),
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
    observed one (2026-07-28 = day -40).  The FIRST gap is conditioned on the
    directly observed fact that no refresh had happened by 2026-09-15 (day 9),
    i.e. G1 > 49 d.  Reactive branch: a week-end report at day 6 + 7k.  A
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
        # logs pin N.15 = 2026-05-29 through N.121 = 2026-09-12, i.e. 106 report
        # numbers across 106 days = exactly 1.000 sitreps/day.  So the report at
        # the end of week +k is dated day 6 + 7k with a data cut L days earlier.
        # The horizon-0 report is N.121 dated 2026-09-12 (day 6), which is also
        # this run's DRC anchor; N.120 (2026-09-11) is the only other sitrep the
        # metadata records inside the cohort week.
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
# -- its as-of date is 40 days BEFORE the week starts -- and the median draw has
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
    # Report-date totals for the cohort week (MMWR Sun 2026-09-06 .. Sat
    # 2026-09-12) read straight off data/processed/DRC_numerical_data_daily.csv
    # -- NO repairs, NO completion, NO bracket: both boundaries and all seven
    # interior days are observed for both metrics for a SECOND consecutive week.
    #   cases  : 7200 (09-12) - 6604 (09-05) = 596
    #   deaths : 3475 (09-12) - 3175 (09-05) = 300
    # No batch dump was detected inside the cohort week (nor in the 52 days
    # before it) for either metric.
    #   N_eventually_reported(W) = R_W / M ; N_true(W) = that / (1 - w_never)
    # with M = sum_j q_j r^-j from the calibration script; at r = 0.989,
    # M_cases = 1.016 and M_deaths = 1.017.
    flows = {("DRC", "cases"): (596, 1.016, "both boundaries observed, 7/7 days"),
             ("DRC", "deaths"): (300, 1.017, "both boundaries observed, 7/7 days")}
    print()
    print("Implied counts for the current-week (2026-09-06..2026-09-12) cohort")
    for (c, m), s in summary.items():
        if (c, m) not in flows:
            print(f"  {c}/{m}: 0 reported since 2026-06-21 (86 d); the 42-day countdown from "
                  f"the last case completed 2026-08-02, five weeks before this cohort week -> "
                  f"cohort ~0.  Fractions are conditional on an event having occurred.")
            continue
        R, M, note = flows[(c, m)]
        n_true = R / M / (1 - s["w_never"][1])
        print(f"  {c}/{m}: R_W={R} ({note}) / M={M:.3f} / (1-{s['w_never'][1]:.3f}) "
              f"-> N_true(week) ~ {n_true:,.0f}")
        print(f"      on time in the 2026-09-12 sitrep (N.121) ~ {n_true*(1-s['m0']):,.0f}; "
              "late +1..+4 ~ " + ", ".join(f"{n_true*s['late'][k]:,.0f}" for k in range(1, 5))
              + f" (total ~{n_true*sum(s['late'].values()):,.0f}); "
              f"still missing at +4 ~ {n_true*s['still'][4]:,.0f} "
              f"(permanently ~{n_true*s['w_never'][1]:,.0f})")
    return out


if __name__ == "__main__":
    main()
