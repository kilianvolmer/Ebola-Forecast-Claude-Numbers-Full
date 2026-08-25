#!/usr/bin/env python3
"""Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo EVD outbreak (DRC + Uganda).  forecast_date = 2026-08-25.

Cohort: MMWR-style week Sun 2026-08-16 .. Sat 2026-08-22 (current_week_ending
2026-08-22).  Anchors: DRC 2026-08-22 (INSP sitrep N.100, via the scraper's
insp_fallback), Uganda 2026-07-28 (MoH dashboard as-of, unchanged for a fourth
consecutive scrape and now 28 days stale).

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
    right-truncated reporting triangle; non-stationary delays estimated over a
    moving window m of "the most recent reporting periods"; windows tried were
    "7, 9, and 11 weeks, and 3, 6, and 8 weeks", and m = 7 was selected for
    their 2018-19 DRC-Ebola illustration
  * baselinenowcast / epinowcast (https://www.epinowcast.org/posts/
    2025-08-17-baselinenowcast/) -- chain-ladder delay estimation; motivates
    separating the DELAY component from the ASCERTAINMENT component
  * Charniga K, Park SW, Akhmetzhanov AR, Cori A, Dushoff J, Funk S, Gostic KM,
    Linton NM, Lison A, Overton CE, Pulliam JRC, Ward T, Cauchemez S, Abbott S
    (2024) arXiv:2405.08841 -- best practices for delay-distribution estimation;
    censoring, right truncation and dynamical bias ("during a rapidly growing or
    declining outbreak, [leading to] overrepresentation or underrepresentation,
    respectively, of recently infected cases").  NEW this run; the declining
    half of that clause is why r < 1 is carried explicitly.
  * Tang J, Rumack A, Wilder B, Rosenfeld R (2025) PLoS Comput Biol
    21(11):e1013709, doi:10.1371/journal.pcbi.1013709 -- Delphi Revision
    Forecast; target revision lag L = 14 d for confirmed-case streams against
    45-60 d for slower streams, i.e. most recoverable backfill on a
    confirmed-case stream lands within ~2 weeks.

The repository holds only report-date cumulative totals (no reporting triangle,
no line list, no revision history), so the delay PMF cannot be estimated from a
triangle.  It is a two-component mixture whose SHAPE comes from the DRC EVD
reporting-delay literature and whose WEIGHTS and growth rate are calibrated
against the in-repo series by scripts/late_reporting_calibration_2026-08-25.py.
Parameter uncertainty is propagated by Monte Carlo.

No network access at run time; all outbreak inputs come from data/processed/.
"""
from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

import numpy as np
from scipy.stats import gamma as gamma_dist

RNG = np.random.default_rng(20260825)
NDRAW = 400_000

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
OUTDIR = ROOT / "forecasts/future_underreporting"
UNDERREP = ROOT / "forecasts/underreporting"

FORECAST_DATE = dt.date(2026, 8, 25)
CURRENT_WEEK_ENDING = dt.date(2026, 8, 22)          # MMWR-style Sun 08-16 .. Sat 08-22
ANCHOR = {"DRC": dt.date(2026, 8, 22), "Uganda": dt.date(2026, 7, 28)}

# --------------------------------------------------------------- Uganda grid
# Day 0 = Sun 2026-08-16.  The MoH dashboard's last refresh is as-of Tue
# 2026-07-28 = day -19 (nineteen days BEFORE the cohort week even starts).
# The stalled-renewal model introduced on 2026-08-11 is retained; the observed
# stall has extended 14 -> 21 -> 28 days, so the first gap is now conditioned on
# G1 > 28 d and the quiescent gap prior is lengthened again (median 16 -> 20 d)
# so that the prior is not in tension with its own truncation.
UG_LAST_REFRESH_DAY = -19.0
UG_G1_MIN = 28.0                       # observed: no refresh in 28 days
UG_GAP_MEDIAN, UG_GAP_LO90, UG_GAP_HI90 = 20.0, 12.0, 34.0
UG_GAP_CV = 0.5
# Responsiveness s in [0,1]: how far the dashboard would close the gap between
# the stalled cadence (s = 0) and a fully current week-end report (s = 1) if a
# case actually occurred.  Left UNCHANGED for a fourth run: the new evidence
# bears on the QUIESCENT cadence (modelled explicitly above), not on reactivity
# to a live case, which has never been observed -- no Ugandan case since
# 2026-06-21 (65 days at forecast_date; the 42-day countdown completed
# 2026-08-02, 23 days ago).
UG_S_MEAN, UG_S_SD = 0.45, 0.28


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
# (quantity = underreporting_rate), preferring the SAME-DATE file so the
# section-8 bridge is exact, and falling back to the newest earlier file with an
# explicit staleness flag.  This run FALLS BACK: no 2026-08-25 undercount file
# exists yet, so the 2026-08-18 file (anchor 2026-08-15) is used.  Its MEDIANS
# are taken verbatim -- no drift is invented -- but the Beta sd is inflated by
# STALE_SD_INFLATE to reflect the one-week anchor lag.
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
# Changes vs the 2026-08-18 run, with the in-repo evidence for each
# (scripts/late_reporting_evidence_2026-08-25.py,
#  scripts/late_reporting_calibration_2026-08-25.py):
#
#  * growth r 1.00 -> 0.97.  The report-date flow turned back DOWN: per-day
#    cases 105.1 -> 85.5 (ratio 0.813), deaths 58.4 -> 45.3 (0.775; 0.906
#    against the de-dumped prior week).  The readings that go into r: 7- and
#    9-week full-series convolution fits 0.901 / 0.914 (cases) and 0.869
#    (deaths); the same fits de-dumped 1.004 / 1.001 (cases) and 0.955
#    (deaths); 12-week fits 1.041 / 1.084; Tikhonov deconvolution 1.06 for both
#    metrics, invariant across three orders of magnitude of lambda; log-linear
#    regression on daily per-day increments 1.067 (21 d) / 1.065 (28 d) / 1.003
#    (35 d) for cases and 0.951 / 1.051 / 1.002 for deaths; and -- newly
#    DECISIVE -- the CFR triangulation, which lands on r = 0.97 for ALL FOUR
#    variants (current week, current week de-dumped, 4-week pooled, 6-day-rate
#    completion) with residual gaps of 0.09-0.26%.  Last run those four
#    disagreed (0.94 / 0.96 / 1.04) and left a 6-10% residual at the published
#    r; this run they agree and the tension has closed.  r = 0.97 is that
#    optimum; the 90% interval 0.85-1.12 spans the full spread of readings.
#  * DRC cases mu1 7.3 -> 7.2, mu2 24 -> 23.5, w2 0.175 -> 0.165 (mean delay
#    10.2 -> 9.9 d).  A THIRD consecutive small shortening, and a small one on
#    purpose.  Evidence: the identifiable case-batch share fell 11.8% -> 0.0%
#    (no case batch has been detected for 31 days, last 2026-07-22); the cohort
#    week's daily case flow is the SMOOTHEST in the whole series (76, 84, 103,
#    82, 85, 83 -> CV 0.098, against 0.322 / 0.246 / 0.160 for the three
#    preceding weeks), which is what a diffuse on-time stream looks like and is
#    the opposite of lumpy backfill.  The brake on going further: 08-22's case
#    value was not captured at all (below), so the dump detector COULD NOT fire
#    on the cohort week's last day, and the 0.0% batch share is therefore partly
#    an artefact of an incomplete leading edge.
#  * DRC deaths mu2 21.0 -> 20.5, w2 0.45 -> 0.42 (mean delay 12.2 -> 11.5 d),
#    reversing last run's lengthening.  Every death-side signal turned:
#    identifiable death-batch share 18.7% -> 4.8%; no death batch for 13 days;
#    apparent-CFR drift decelerated from +0.00214/day to +0.00122/day; the
#    4-week pooled death:case ratio fell for the first time, 0.5363 -> 0.5278;
#    the weekly ratio fell 0.556 -> 0.530; resolved-outcome CFR 0.6909 ->
#    0.6877.  Deaths still carry a fatter tail than cases (q_3+ 0.248 vs
#    0.160) -- retrospective attribution has slowed, not stopped.
#  * Uganda: stalled-renewal grid retained; the first gap is truncated at
#    G1 > 28 d (was 21 d), the quiescent gap prior lengthened to median 20 d
#    (90% 12-34 d), and the last refresh sits at day -19 rather than -12.
SPECS = {
    ("DRC", "cases"): dict(
        mu1=(7.2, 5.3, 10.2), cv1=(0.65, 0.50, 0.85),
        mu2=(23.5, 15.0, 35.5), cv2=(0.50, 0.38, 0.68),
        w2=(0.165, 0.070),
        w_never=wn_beta("DRC", "cases"),
        cadence="drc",
        growth=(0.97, 0.85, 1.12),
    ),
    ("DRC", "deaths"): dict(
        mu1=(5.0, 3.0, 7.5), cv1=(0.70, 0.50, 0.95),
        mu2=(20.5, 13.0, 31.5), cv2=(0.55, 0.40, 0.75),
        w2=(0.42, 0.10),
        w_never=wn_beta("DRC", "deaths"),
        cadence="drc",
        growth=(0.97, 0.85, 1.12),
    ),
    ("Uganda", "cases"): dict(
        mu1=(5.0, 3.5, 8.0), cv1=(0.60, 0.45, 0.85),
        mu2=(16.0, 10.0, 26.0), cv2=(0.60, 0.45, 0.85),
        w2=(0.10, 0.05),
        w_never=wn_beta("Uganda", "cases"),
        cadence="uganda",
        growth=(0.97, 0.84, 1.14),
    ),
    ("Uganda", "deaths"): dict(
        mu1=(6.0, 4.0, 9.0), cv1=(0.60, 0.45, 0.85),
        mu2=(18.0, 11.0, 28.0), cv2=(0.60, 0.45, 0.85),
        w2=(0.32, 0.10),
        w_never=wn_beta("Uganda", "deaths"),
        cadence="uganda",
        growth=(0.97, 0.84, 1.14),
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
    observed one (2026-07-28 = day -19).  The FIRST gap is conditioned on the
    directly observed fact that no refresh had happened by 2026-08-25 (day 9),
    i.e. G1 > 28 d.  Reactive branch: a week-end report at day 6 + 7k.
    A continuous responsiveness s interpolates the two, which avoids the
    bimodal, unstable median a hard two-branch mixture would produce.
    """
    mu_gap = lognormal_from_median_ci(UG_GAP_MEDIAN, UG_GAP_LO90, UG_GAP_HI90, n)
    t = UG_LAST_REFRESH_DAY + truncated_gamma(mu_gap, UG_GAP_CV, UG_G1_MIN, n)
    refresh = [t.copy()]
    for _ in range(6):                       # enough to reach beyond day 34
        shape = 1.0 / UG_GAP_CV ** 2
        t = t + RNG.gamma(shape, mu_gap / shape, n)
        refresh.append(t.copy())
    refresh = np.array(refresh)              # (7, n)

    s = beta_from_mean_sd(UG_S_MEAN, UG_S_SD, n)
    lag_w = RNG.uniform(0.25, 1.5, n)
    lag_c = RNG.uniform(1.0, 3.0, n)
    out = []
    for k in range(5):
        deadline = 6.0 + 7.0 * k
        # latest refresh at or before the end of week +k (else the last known one)
        seen = np.where(refresh <= deadline, refresh, -np.inf)
        last = np.maximum(seen.max(axis=0), UG_LAST_REFRESH_DAY)
        stalled = last - lag_w
        reactive = deadline - lag_c
        out.append((1.0 - s) * stalled + s * reactive)
    return np.array(out)


def cutoff_days(cadence, n):
    if cadence == "drc":
        # INSP publishes a sitrep every calendar day: the metadata's fallback log
        # pins N.91 = 2026-08-13, N.92 = 08-14, N.94 = 08-16, N.96 = 08-18,
        # N.99 = 08-21, N.100 = 08-22 -- nine reports across nine days.  So the
        # report at the end of week +k is dated day 6 + 7k with a data cut L days
        # earlier, and the horizon-0 report is N.100 dated 2026-08-22 (which is
        # also the anchor).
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
# -- its as-of date is 19 days BEFORE the week starts -- and the median draw has
# none), which would put unreported_this_week at the 1.000 extreme.  The floor
# keeps it off the boundary; every downstream median is read off the SAME
# floored curve so the coherence identities stay exact.
C0_FLOOR = 0.006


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
                C[k] = max(C[k], C[k - 1])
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
    # Report-date totals for the cohort week (MMWR Sun 2026-08-16 .. Sat
    # 2026-08-22) from data/processed/DRC_numerical_data_daily.csv after the
    # repairs of scripts/late_reporting_evidence_2026-08-25.py:
    #   cases  : 5458 (08-21) - 4945 (08-15) = 513 over SIX days = 85.5/day,
    #            completed to seven days at that same rate -> 598.
    #            (SitRep N.100 of 08-22 carries no usable case value: both
    #            numbers scraped, 2642 and 1200, are below the 08-21 count.)
    #   deaths : 2642 (08-22) - 2325 (08-15) = 317 over the full seven days.
    # No batch dump was detected in this week for either metric, so there is no
    # de-dumped variant to report.
    #   N_eventually_reported(W) = R_W / M ; N_true(W) = that / (1 - w_never)
    # with M = sum_j q_j r^-j from the calibration script; at r = 0.97,
    # M_cases = 1.053 and M_deaths = 1.060.
    flows = {("DRC", "cases"): (598, 1.053, "513 observed over 6 d, completed to 7 d"),
             ("DRC", "deaths"): (317, 1.060, "full 7-day span")}
    print()
    print("Implied counts for the current-week (2026-08-16..2026-08-22) cohort")
    for (c, m), s in summary.items():
        if (c, m) not in flows:
            print(f"  {c}/{m}: 0 reported since 2026-06-21 (65 d); the 42-day countdown from "
                  f"the last case completed 2026-08-02, two weeks before this cohort week -> "
                  f"cohort ~0.  Fractions are conditional on an event having occurred.")
            continue
        R, M, note = flows[(c, m)]
        n_true = R / M / (1 - s["w_never"][1])
        print(f"  {c}/{m}: R_W={R} ({note}) / M={M:.3f} / (1-{s['w_never'][1]:.3f}) "
              f"-> N_true(week) ~ {n_true:,.0f}")
        print(f"      on time in the 2026-08-22 sitrep (N.100) ~ {n_true*(1-s['m0']):,.0f}; "
              "late +1..+4 ~ " + ", ".join(f"{n_true*s['late'][k]:,.0f}" for k in range(1, 5))
              + f" (total ~{n_true*sum(s['late'].values()):,.0f}); "
              f"still missing at +4 ~ {n_true*s['still'][4]:,.0f} "
              f"(permanently ~{n_true*s['w_never'][1]:,.0f})")
    return out


if __name__ == "__main__":
    main()
