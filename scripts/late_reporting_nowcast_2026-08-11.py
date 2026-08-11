#!/usr/bin/env python3
"""Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo EVD outbreak (DRC + Uganda).  forecast_date = 2026-08-11.

Cohort: MMWR-style week Sun 2026-08-02 .. Sat 2026-08-08 (current_week_ending
2026-08-08).  Anchors: DRC 2026-08-08 (INSP sitrep series via the INRB-UMIE
mirror), Uganda 2026-07-28 (MoH dashboard as-of, unchanged and now stale).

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
    right-truncated reporting triangle, non-stationary delays estimated over a
    moving window of the most recent reporting periods (m = 7 weeks in their
    DRC-Ebola WHO sitrep illustration)
  * epinowcast / baselinenowcast (https://www.epinowcast.org/posts/
    2025-08-17-baselinenowcast/) -- chain-ladder delay estimation; motivates
    separating the DELAY component from the ASCERTAINMENT component

The repository holds only report-date cumulative totals (no reporting triangle,
no line list, no revision history), so the delay PMF cannot be estimated from a
triangle.  It is a two-component mixture whose SHAPE comes from the DRC EVD
reporting-delay literature and whose WEIGHTS and growth rate are calibrated
against the in-repo series by scripts/late_reporting_calibration_2026-08-11.py.
Parameter uncertainty is propagated by Monte Carlo.

No network access at run time; all outbreak inputs come from data/processed/.
"""
from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

import numpy as np
from scipy.stats import gamma as gamma_dist

RNG = np.random.default_rng(20260811)
NDRAW = 400_000

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
OUTDIR = ROOT / "forecasts/future_underreporting"

FORECAST_DATE = dt.date(2026, 8, 11)
CURRENT_WEEK_ENDING = dt.date(2026, 8, 8)           # MMWR-style Sun 08-02 .. Sat 08-08
ANCHOR = {"DRC": dt.date(2026, 8, 8), "Uganda": dt.date(2026, 7, 28)}

# --------------------------------------------------------------- Uganda grid
# Day 0 = Sun 2026-08-02.  The MoH dashboard's last refresh is as-of Tue
# 2026-07-28 = day -5.  The 2026-08-04 run inferred a weekly-Tuesday refresh
# from two Tue-to-Tue snapshots; that grid FAILED -- the Tuesday 2026-08-04
# refresh did not happen, and a scrape dated 2026-08-11 (day 9) still reads
# as-of 2026-07-28 / "Updated 10 days ago".  So the quiescent branch is now a
# STALLED renewal process whose first refresh gap is conditioned on the
# observed non-refresh: G1 > 14 d (2026-07-28 -> 2026-08-11).
UG_LAST_REFRESH_DAY = -5.0
UG_G1_MIN = 14.0                       # observed: no refresh in 14 days
UG_GAP_MEDIAN, UG_GAP_LO90, UG_GAP_HI90 = 14.0, 8.0, 25.0
UG_GAP_CV = 0.5
# Responsiveness s in [0,1]: how far the dashboard would close the gap between
# the stalled cadence (s = 0) and a fully current week-end report (s = 1) if a
# case actually occurred.  Unchanged from the 2026-08-04 run: the new evidence
# is about the QUIESCENT cadence (now modelled explicitly above), not about
# reactivity, which has never been observed -- no Ugandan case since
# 2026-06-21.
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


# ---------------------------------------------------------------------------
# Per-country / per-metric delay specification.
#
# Two-component mixture over events that are EVER reported:
#   comp 1 = routine pathway (onset -> alert -> sample -> lab -> sitrep)
#   comp 2 = retrospective / backlog pathway (batch reconciliation, insecure
#            zones, posthumous confirmation, community-death swabbing)
# plus w_never = fraction of TRUE events NEVER captured, and a publication lag.
#
# w_never is NOT estimated here.  It is imported verbatim from the dedicated
# permanent-undercount estimator's SAME-DATE in-repo output,
# forecasts/underreporting/2026-08-11_full.csv (quantity=underreporting_rate),
# whose anchors match this run exactly (DRC 2026-08-08, Uganda 2026-07-28):
#   DRC cases 0.403 [90% 0.213-0.577], DRC deaths 0.249 [0.125-0.413],
#   Uganda cases 0.107 [0.021-0.290], Uganda deaths 0.084 [0.012-0.299].
# Beta sd = (hi90 - lo90)/3.29 reproduces the imported 90% width.  (The
# 2026-08-04 run used that date's file: 0.417 / 0.262 / 0.118 / 0.093.)
#
# Changes vs the 2026-08-04 run, with the in-repo evidence for each:
#   * growth r 1.08 -> 0.93.  Routine report-date case flow turned down for the
#     first time (550 wk07-25 -> 548 wk08-01 -> 461 wk08-08, ratio 0.841); the
#     CFR triangulation of the calibration script has a sharp interior optimum
#     at r = 0.93 (gap 0.06%); 7-week-window convolution fits give 0.76-0.92.
#     Against these, Tikhonov deconvolution still reads 1.06-1.07 and the 9/12
#     week fits 0.99-1.09 -- hence a wide 90% interval 0.78-1.12.
#   * DRC cases mu1 8.0 -> 7.5 d, mu2 26 -> 25 d, w2 0.21 -> 0.19.  Identifiable
#     batch-dump share fell 348/2187 = 15.9% (4 wks to 08-01) -> 306/2283 =
#     13.4% (4 wks to 08-08); NO dump for 17 consecutive days (last one
#     2026-07-22); investigation-queue growth decelerating (+3.04%/d ->
#     +2.20%/d -> +1.20%/d); isolation stock falling 690 -> 595.  Implied mean
#     delay 10.8 d, just below Akhmetzhanov's 11.6 d and Tariq's late-epidemic
#     1.7 wk = 11.9 d, both of which come from WEEKLY WHO sitreps whereas INSP
#     publishes daily.
#   * DRC deaths mu2 21 -> 20.5 d, w2 0.45 -> 0.43.  Only a token cut: the
#     death-specific signals are flat-to-adverse.  Weekly deaths/cases ROSE
#     0.460 -> 0.562 while cases fell 16%, the apparent-CFR drift barely eased
#     (+0.00124/d -> +0.00104/d) and the resolved-outcome CFR is still drifting
#     down only slowly (0.7006 -> 0.6983).
#   * Uganda: weekly-Tuesday grid REPLACED by a stalled renewal process (above).
SPECS = {
    ("DRC", "cases"): dict(
        mu1=(7.5, 5.5, 10.8), cv1=(0.65, 0.50, 0.85),
        mu2=(25.0, 16.0, 38.0), cv2=(0.50, 0.38, 0.68),
        w2=(0.19, 0.075),
        w_never=(0.403, 0.1106),
        cadence="drc",
        growth=(0.93, 0.78, 1.12),
    ),
    ("DRC", "deaths"): dict(
        mu1=(5.0, 3.0, 7.5), cv1=(0.70, 0.50, 0.95),
        mu2=(20.5, 13.0, 31.0), cv2=(0.55, 0.40, 0.75),
        w2=(0.43, 0.10),
        w_never=(0.249, 0.0875),
        cadence="drc",
        growth=(0.93, 0.78, 1.12),
    ),
    ("Uganda", "cases"): dict(
        mu1=(5.0, 3.5, 8.0), cv1=(0.60, 0.45, 0.85),
        mu2=(16.0, 10.0, 26.0), cv2=(0.60, 0.45, 0.85),
        w2=(0.10, 0.05),
        w_never=(0.107, 0.0818),
        cadence="uganda",
        growth=(1.00, 0.85, 1.18),
    ),
    ("Uganda", "deaths"): dict(
        mu1=(6.0, 4.0, 9.0), cv1=(0.60, 0.45, 0.85),
        mu2=(18.0, 11.0, 28.0), cv2=(0.60, 0.45, 0.85),
        w2=(0.32, 0.10),
        w_never=(0.084, 0.0872),
        cadence="uganda",
        growth=(1.00, 0.85, 1.18),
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
    observed one (2026-07-28 = day -5).  The FIRST gap is conditioned on the
    directly observed fact that no refresh had happened by 2026-08-11 (day 9),
    i.e. G1 > 14 d.  Reactive branch: a week-end report at day 6 + 7k.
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
        # INSP publishes a sitrep every calendar day (N.80 = 2026-08-02 ...
        # N.85 = 2026-08-07, 5 numbers across 5 days), so the report at the end
        # of week +k is dated day 6 + 7k with a data cut L days earlier.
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
# and the median draw has none), which would put unreported_this_week at the
# 1.000 extreme.  The floor keeps it off the boundary; every downstream median
# is read off the SAME floored curve so the coherence identities stay exact.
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
    print(f"wrote {out}  ({len(rows)} data rows)")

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

    # ------------------------------------------------------- implied counts
    # Report-date totals for the cohort week (MMWR Sun 2026-08-02 .. Sat
    # 2026-08-08) from data/processed/DRC_numerical_data_daily.csv:
    #   cases  4209 - 3748 = 461      deaths 1916 - 1657 = 259
    # No backlog dump was detected inside this week (the 2026-08-08 sitrep's
    # +236 covers a 4-day capture gap = 59/day = 0.80x the trailing per-day
    # baseline; the largest single-day ratio in the week is 1.38x, threshold
    # 2.5x), so the whole 461/259 is treated as routine flow.
    #   N_eventually_reported(W) = R_W / M ; N_true(W) = that / (1 - w_never)
    # with M = sum_j q_j r^-j from scripts/late_reporting_calibration_2026-08-11.py
    # at r = 0.93: M_cases = 1.146, M_deaths = 1.157.
    flows = {("DRC", "cases"): (461, 1.146), ("DRC", "deaths"): (259, 1.157)}
    print()
    print("Implied counts for the current-week (2026-08-02..2026-08-08) cohort")
    for (c, m), s in summary.items():
        if (c, m) not in flows:
            print(f"  {c}/{m}: 0 reported since 2026-06-21; 42-day countdown from the last "
                  f"case completed 2026-08-02 (inside this cohort week) -> cohort ~0. "
                  f"Fractions are conditional on an event having occurred.")
            continue
        R, M = flows[(c, m)]
        n_true = R / M / (1 - s["w_never"][1])
        print(f"  {c}/{m}: R_W={R} / M={M:.3f} / (1-{s['w_never'][1]:.3f}) "
              f"-> N_true(week) ~ {n_true:,.0f}")
        print(f"      on time in the 2026-08-08 sitrep ~ {n_true*(1-s['m0']):,.0f}; "
              "late +1..+4 ~ " + ", ".join(f"{n_true*s['late'][k]:,.0f}" for k in range(1, 5))
              + f" (total ~{n_true*sum(s['late'].values()):,.0f}); "
              f"still missing at +4 ~ {n_true*s['still'][4]:,.0f} "
              f"(permanently ~{n_true*s['w_never'][1]:,.0f})")
    return out


if __name__ == "__main__":
    main()
