#!/usr/bin/env python3
"""Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo EVD outbreak (DRC + Uganda).  forecast_date = 2026-08-04.

Cohort: MMWR-style week Sun 2026-07-26 .. Sat 2026-08-01 (current_week_ending
2026-08-01).  Anchors: DRC 2026-08-02 (INSP SitRep N.80), Uganda 2026-07-28
(MoH dashboard as-of).

Method
------
Discrete-time delay-distribution nowcast over an occurrence-week cohort, in the
spirit of the reporting-triangle / right-truncation literature:

  * Hoehle M, an der Heiden M (2014) Biometrics 70(4):993-1002,
    doi:10.1111/biom.12194
  * McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020) PLoS Comput Biol
    16(4):e1007735, doi:10.1371/journal.pcbi.1007735 -- delay-probability
    vector beta_d applied to an occurrence-week cohort (structure adopted here)
  * Guenther F, Bender A, Katz K, Kuechenhoff H, Hoehle M (2021) Biometrical
    Journal 63(3):490-502, doi:10.1002/bimj.202000112
  * Tariq A, Yan P, Bleichrodt A, Chowell G (2025) Viruses 17(12):1598,
    doi:10.3390/v17121598 -- Nowcast-It; moving window of the most recent
    3-11 stable reporting weeks
  * epinowcast -- https://github.com/epinowcast/epinowcast -- motivates the
    explicit separation of a DELAY component from an ASCERTAINMENT component

The repository holds only report-date cumulative totals (no reporting triangle,
no line list, no revision history), so the delay PMF cannot be estimated from a
triangle.  It is specified as a two-component mixture whose SHAPE comes from the
DRC EVD reporting-delay literature and whose WEIGHTS and growth rate are
calibrated against the in-repo series by
scripts/late_reporting_calibration_2026-08-04.py.  Parameter uncertainty is
propagated by Monte Carlo.

No network access at run time; all outbreak inputs come from data/processed/.
"""
from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

import numpy as np
from scipy.stats import gamma as gamma_dist

RNG = np.random.default_rng(20260804)
NDRAW = 400_000

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
OUTDIR = ROOT / "forecasts/future_underreporting"

FORECAST_DATE = dt.date(2026, 8, 4)
CURRENT_WEEK_ENDING = dt.date(2026, 8, 1)           # MMWR-style Sun 07-26 .. Sat 08-01
ANCHOR = {"DRC": dt.date(2026, 8, 2), "Uganda": dt.date(2026, 7, 28)}

# Uganda publication grid.  Day 0 = Sun 2026-07-26.  The MoH dashboard carries an
# explicit as-of date and an "Updated N days ago" stamp; the two in-repo
# snapshots are as-of Tue 2026-07-21 and Tue 2026-07-28, BOTH stamped
# "Updated 7 days ago" at scrape time -> a weekly Tuesday refresh cycle.
# Tuesdays: 07-28 = day 2, 08-04 = day 9, 08-11 = 16, 08-18 = 23, 08-25 = 30.
UG_TUESDAY_DAYS = np.array([2.0, 9.0, 16.0, 23.0, 30.0])
# Responsiveness s in [0,1]: the fraction of the gap between the strict Tuesday
# grid and a fully current week-end report that the dashboard would close if a
# case actually occurred.  s = 0 -> strict weekly grid (what the two quiescent
# snapshots show); s = 1 -> the dashboard tracks events continuously and only
# the repo's scrape is weekly.  We have NEVER observed the dashboard's behaviour
# with a live case (none since 2026-06-21), so s is drawn broadly rather than
# committing to either reading.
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
#   comp 2 = retrospective / backlog pathway (batch reconciliations, insecure
#            zones, posthumous confirmation, community-death swabbing)
# plus w_never = fraction of TRUE events NEVER captured, and a publication lag.
#
# w_never is NOT estimated here.  It is imported verbatim from the dedicated
# permanent-undercount estimator's SAME-DATE in-repo output,
# forecasts/underreporting/2026-08-04_full.csv (quantity=underreporting_rate),
# whose anchor dates match this run exactly (DRC 2026-08-02, Uganda 2026-07-28):
#   DRC cases 0.417 [90% 0.228-0.590], DRC deaths 0.262 [0.134-0.429],
#   Uganda cases 0.118 [0.025-0.304], Uganda deaths 0.093 [0.015-0.316].
# Beta sd = (hi90 - lo90)/3.29 so the imported 90% width is reproduced.
# Importing it verbatim keeps still_unreported_+4 an exact bridge to that
# estimate.  (The 2026-07-28 run had to use the previous week's file: 0.406 /
# 0.218 / 0.128 / 0.101.  DRC deaths moved most, 0.218 -> 0.262.)
#
# Changes vs the 2026-07-28 run, with the in-repo evidence for each:
#   * growth r 1.22 -> 1.08.  Report-date routine flow is flat
#     (wk 07-25 856-306dump = 550 -> wk 08-01 548, ratio 0.996); Tikhonov
#     deconvolution gives terminal occurrence growth 1.07-1.09; the parametric
#     convolution fits give 1.17-1.24; r=1.08 also makes the implied true case
#     and death cohorts agree with the undercount estimator's benchmark CFR to
#     within 3%.
#   * DRC cases mu1 8.5 -> 8.0 d, mu2 28 -> 26 d, w_slow 0.24 -> 0.21.  The
#     identifiable batch-dump share fell from 384/1926 = 19.9% (4 wks to
#     07-25) to 348/2187 = 15.9% (4 wks to 08-01); no dump at all in the
#     current week; a maturing response shortens delays (Tariq 2019,
#     Mizumoto 2019 both document monotone decline).
#   * DRC deaths mu2 22 -> 21 d, w_slow 0.48 -> 0.45.  Apparent cumulative CFR
#     rise slowed 4-fold (+0.0053/d over 07-09..07-25 -> +0.0013/d over
#     07-25..08-02) and resolved-outcome CFR turned DOWN 0.711 -> 0.701, both
#     signs that retrospective death attribution is arriving more slowly; but
#     the 4-week pooled death:case ratio only eased 0.543 -> 0.526 and
#     2026-08-02 alone added +50 deaths on +54 cases, so the cut is modest.
#   * Uganda: the 0.65 "prompt refresh" mixture is REPLACED by an explicit
#     weekly-Tuesday publication grid (see UG_TUESDAY_DAYS).  This is the
#     largest single revision in this run and it RAISES Uganda's horizon-0.
SPECS = {
    ("DRC", "cases"): dict(
        mu1=(8.0, 5.8, 11.5), cv1=(0.65, 0.50, 0.85),
        mu2=(26.0, 17.0, 40.0), cv2=(0.50, 0.38, 0.68),
        w2=(0.21, 0.08),
        w_never=(0.417, 0.110),
        cadence="drc",
        growth=(1.08, 0.92, 1.30),
    ),
    ("DRC", "deaths"): dict(
        mu1=(5.0, 3.0, 7.5), cv1=(0.70, 0.50, 0.95),
        mu2=(21.0, 13.5, 32.0), cv2=(0.55, 0.40, 0.75),
        w2=(0.45, 0.10),
        w_never=(0.262, 0.090),
        cadence="drc",
        growth=(1.08, 0.92, 1.30),
    ),
    ("Uganda", "cases"): dict(
        mu1=(5.0, 3.5, 8.0), cv1=(0.60, 0.45, 0.85),
        mu2=(16.0, 10.0, 26.0), cv2=(0.60, 0.45, 0.85),
        w2=(0.10, 0.05),
        w_never=(0.118, 0.085),
        cadence="uganda",
        growth=(1.00, 0.85, 1.18),
    ),
    ("Uganda", "deaths"): dict(
        mu1=(6.0, 4.0, 9.0), cv1=(0.60, 0.45, 0.85),
        mu2=(18.0, 11.0, 28.0), cv2=(0.60, 0.45, 0.85),
        w2=(0.32, 0.10),
        w_never=(0.093, 0.091),
        cadence="uganda",
        growth=(1.00, 0.85, 1.18),
    ),
}


def cutoff_days(cadence, n):
    """Data-cut day (day 0 = Sun of the occurrence week) of the last report
    available by the end of week +k, for k = 0..4.  Returns (5, n) array."""
    if cadence == "drc":
        # INSP publishes a near-daily sitrep; the report at the end of week +k
        # is dated day 6+7k and its data cut precedes that by L.
        lag = RNG.uniform(0.5, 2.0, n)
        return np.array([6.0 + 7.0 * k - lag for k in range(5)])
    # Uganda: interpolate between the strict weekly-Tuesday grid and a fully
    # current week-end report, by the responsiveness s (see UG_S_MEAN above).
    # A continuous s avoids the bimodal median a hard 2-branch mixture would
    # produce, while still spanning both readings of the evidence.
    s = beta_from_mean_sd(UG_S_MEAN, UG_S_SD, n)
    lag_w = RNG.uniform(0.25, 1.5, n)
    lag_c = RNG.uniform(1.0, 3.0, n)
    out = []
    for k in range(5):
        out.append((1.0 - s) * (UG_TUESDAY_DAYS[k] - lag_w)
                   + s * (6.0 + 7.0 * k - lag_c))
    return np.array(out)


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

    # onset-day weights within the current week (day 0 = Sun 2026-07-26 ...
    # day 6 = Sat 2026-08-01), growing at r per week
    u = np.arange(7)[None, :]
    g = r[:, None] ** (u / 7.0)
    wu = g / g.sum(axis=1, keepdims=True)

    def cum_reported(cut):
        avail = cut[:, None] - u                      # days available per onset day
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


def quantiles(x):
    lo90, lo50, med, hi50, hi90 = np.quantile(x, QS)
    return dict(median=med, lo50=lo50, hi50=hi50, lo90=lo90, hi90=hi90)


def enforce_order(d):
    """Clip into (0,1) and widen intervals so that
    lo90 <= lo50 <= median <= hi50 <= hi90, WITHOUT moving the median
    (the median carries the coherence identities)."""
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

            # All medians are read off the SAME pointwise-median cumulative
            # reporting curve C_k, so both coherence identities hold exactly at
            # 3 dp and still_unreported is non-increasing by construction.
            C = {k: round(float(np.median(sim["cum"][k])), 3) for k in range(5)}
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
                emit("still_unreported_fraction", f"+{k}", hwe[k], dict(stillq[k], median=still_med[k]))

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
        print(f"    C_k (cum. reported)   : " + ", ".join(f"{s['C'][k]:.3f}" for k in range(5)))
        print(f"    unreported_this_week  : {s['m0']:.3f} "
              f"[50% {s['q0']['lo50']:.3f}-{s['q0']['hi50']:.3f}] "
              f"[90% {s['q0']['lo90']:.3f}-{s['q0']['hi90']:.3f}]")
        print(f"    late +1..+4           : " + ", ".join(f"{s['late'][k]:.3f}" for k in range(1, 5))
              + f"   (recoverable total {rec:.3f}"
              + (f", {100*(s['late'][1]+s['late'][2])/rec:.0f}% of it by +2)" if rec else ")"))
        print(f"    still +1..+4          : " + ", ".join(f"{s['still'][k]:.3f}" for k in range(1, 5)))
        print(f"    coherence sum(late)+still_+4 = {rec + s['still'][4]:.3f} vs "
              f"unreported {s['m0']:.3f}")

    # ------------------------------------------------------- implied counts
    # Report-date totals for the current week (MMWR Sun 2026-07-26 .. Sat
    # 2026-08-01) from data/processed/DRC_numerical_data_daily.csv:
    #   cases  3748 - 3200 = 548     deaths 1657 - 1405 = 252
    # No backlog dump was detected inside this week (largest daily ratio 1.44x
    # the trailing median; the 2026-07-30 sitrep's +245 covers a 3-day gap and
    # is 0.83x the trailing per-day baseline), so the whole 548/252 is treated
    # as routine flow -- unlike the week ending 2026-07-25, of which 306 cases
    # and 202 deaths were a single-day dump belonging to earlier cohorts.
    #   N_eventually_reported(W) = R_W / M ; N_true(W) = that / (1 - w_never)
    # with M = sum_j q_j r^-j from scripts/late_reporting_calibration_2026-08-04.py
    # (r = 1.08: M_cases = 0.867, M_deaths = 0.864).
    flows = {("DRC", "cases"): (548, 0.867), ("DRC", "deaths"): (252, 0.864)}
    print()
    print("Implied counts for the current-week (2026-07-26..2026-08-01) cohort")
    for (c, m), s in summary.items():
        if (c, m) not in flows:
            print(f"  {c}/{m}: 0 reported in the current week and none since 2026-06-21; "
                  f"42-day countdown from the last case completed 2026-08-02 -> cohort ~0. "
                  f"Fractions are conditional on an event having occurred.")
            continue
        R, M = flows[(c, m)]
        n_true = R / M / (1 - s["w_never"][1])
        print(f"  {c}/{m}: R_W={R} / M={M:.3f} / (1-{s['w_never'][1]:.3f}) "
              f"-> N_true(week) ~ {n_true:,.0f}")
        print(f"      on time in the 2026-08-01 sitrep ~ {n_true*(1-s['m0']):,.0f}; "
              f"late +1..+4 ~ " + ", ".join(f"{n_true*s['late'][k]:,.0f}" for k in range(1, 5))
              + f" (total ~{n_true*sum(s['late'].values()):,.0f}); "
              f"still missing at +4 ~ {n_true*s['still'][4]:,.0f} "
              f"(permanently ~{n_true*s['w_never'][1]:,.0f})")
    return out


if __name__ == "__main__":
    main()
