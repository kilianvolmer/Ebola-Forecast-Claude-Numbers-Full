#!/usr/bin/env python3
"""Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo EVD outbreak (DRC + Uganda).

Method
------
Discrete-time delay-distribution nowcast in the spirit of the reporting-triangle
/ right-truncation adjustment literature:

  * Hoehle M, an der Heiden M (2014) "Bayesian nowcasting during the STEC
    O104:H4 outbreak in Germany, 2011." Biometrics 70(4):993-1002.
    doi:10.1111/biom.12194  -- right-truncation of the reporting-delay
    distribution handled in a Bayesian framework.
  * McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020) "Nowcasting by
    Bayesian Smoothing." PLoS Comput Biol 16(4):e1007735.
    doi:10.1371/journal.pcbi.1007735 -- Dirichlet delay-probability vector
    beta_d applied to an occurrence-week cohort.
  * Akhmetzhanov AR et al. (2019) Epidemics, doi:10.1016/j.epidem.2019.05.002 --
    semi-structured nowcast of North Kivu EVD; onset-to-report delay
    mean 11.6 d (95% CI 11.3-11.9), SD 8.5 -> 6.0 d.

Because the repository holds only report-date cumulative totals (no reporting
triangle, no line list, no revision history), the delay PMF cannot be estimated
from a triangle.  It is instead specified as a two-component mixture whose
*shape* comes from the DRC EVD reporting-delay literature and whose *weights*
are calibrated to the backlog-dump arithmetic measured in the in-repo series by
scripts/late_reporting_evidence.py.  Parameter uncertainty is propagated by
Monte Carlo.

No network access; all outbreak inputs come from data/processed/.
"""
from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

import numpy as np
from scipy.stats import gamma as gamma_dist

RNG = np.random.default_rng(20260728)
NDRAW = 200_000

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
OUTDIR = ROOT / "forecasts/future_underreporting"

FORECAST_DATE = dt.date(2026, 7, 28)
CURRENT_WEEK_ENDING = dt.date(2026, 7, 25)          # MMWR-style Sun 07-19 .. Sat 07-25
ANCHOR = {"DRC": dt.date(2026, 7, 25), "Uganda": dt.date(2026, 7, 21)}


# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------
def lognormal_from_median_ci(median, lo90, hi90, n):
    """Lognormal draws with the given median and (approximate) 5-95% range."""
    sigma = (np.log(hi90) - np.log(lo90)) / (2 * 1.6448536269514722)
    return np.exp(np.log(median) + sigma * RNG.standard_normal(n))


def beta_from_mean_sd(mean, sd, n):
    """Beta draws with the given mean and sd."""
    var = sd ** 2
    k = mean * (1 - mean) / var - 1
    if k <= 0:
        raise ValueError("sd too large for a Beta with this mean")
    return RNG.beta(mean * k, (1 - mean) * k, n)


def gamma_cdf(t, mean, cv):
    """CDF of a gamma with the given mean and coefficient of variation,
    evaluated elementwise; t may be negative (returns 0)."""
    shape = 1.0 / cv ** 2
    scale = mean / shape
    t = np.maximum(t, 0.0)
    return gamma_dist.cdf(t, a=shape, scale=scale)


# ----------------------------------------------------------------------------
# per-country / per-metric delay specification
# ----------------------------------------------------------------------------
# Every entry: a two-component mixture over cases that are EVER reported
#   comp 1 = routine pathway (onset -> alert -> sample -> lab -> sitrep)
#   comp 2 = retrospective / backlog pathway (batch reconciliations, insecure
#            zones, posthumous confirmation)
# plus w_never = fraction of TRUE events never captured (permanent undercount),
# and a publication lag L (days by which the report's data cut precedes the
# nominal report date).
# w_never (the permanent, never-captured tail) is NOT estimated here.  It is
# taken from the dedicated permanent-undercount estimator's in-repo output,
# forecasts/underreporting/2026-07-28_full.csv (quantity=underreporting_rate,
# same anchor dates): DRC cases 0.406 [90% 0.223-0.575], DRC deaths 0.218
# [0.117-0.365], Uganda cases 0.128 [0.028-0.321], Uganda deaths 0.101
# [0.018-0.334].  Betas below are matched to those medians and 90% widths so
# that still_unreported_+4 is a genuine bridge to that estimate.
SPECS = {
    ("DRC", "cases"): dict(
        mu1=(8.5, 6.0, 12.0), cv1=(0.65, 0.50, 0.85),
        mu2=(28.0, 18.0, 42.0), cv2=(0.50, 0.38, 0.68),
        w2=(0.24, 0.08),
        w_never=(0.406, 0.107),
        lag=("uniform", 0.5, 2.0),
        growth=(1.22, 1.02, 1.48),
    ),
    # Death mixture is calibrated so that the steady-state reporting multiplier
    # M = sum_j q_j r^-j matches the value implied by the resolved-outcome CFR
    # 1405/(1405+571) = 0.711 (INSP 2026-07-25) and a ~9 d onset-to-death
    # interval: required M_deaths = 0.691, achieved M_deaths = 0.689.
    # See scripts/late_reporting_validate.py.
    ("DRC", "deaths"): dict(
        mu1=(5.0, 3.0, 7.5), cv1=(0.70, 0.50, 0.95),
        mu2=(22.0, 14.0, 33.0), cv2=(0.55, 0.40, 0.75),
        w2=(0.48, 0.10),
        w_never=(0.218, 0.075),
        lag=("uniform", 0.5, 2.0),
        growth=(1.22, 1.02, 1.48),
    ),
    ("Uganda", "cases"): dict(
        mu1=(5.0, 3.5, 8.0), cv1=(0.60, 0.45, 0.85),
        mu2=(16.0, 10.0, 26.0), cv2=(0.60, 0.45, 0.85),
        w2=(0.12, 0.06),
        w_never=(0.128, 0.089),
        lag=("uganda_mixture",),
        growth=(1.00, 0.85, 1.20),
    ),
    ("Uganda", "deaths"): dict(
        mu1=(6.0, 4.0, 9.0), cv1=(0.60, 0.45, 0.85),
        mu2=(18.0, 11.0, 28.0), cv2=(0.60, 0.45, 0.85),
        w2=(0.35, 0.10),
        w_never=(0.101, 0.096),
        lag=("uganda_mixture",),
        growth=(1.00, 0.85, 1.20),
    ),
}


def draw_lag(spec, n):
    kind = spec["lag"][0]
    if kind == "uniform":
        _, lo, hi = spec["lag"]
        return RNG.uniform(lo, hi, n)
    # Uganda: the MoH dashboard snapshot in the repo is as of 2026-07-21, i.e.
    # 4 days before the week end, and has not refreshed for 7 days.  The
    # dashboard DID post a row for every day from 2026-05-24 to 2026-07-21
    # (including all-zero days), so the pause is plausibly endogenous -- there
    # were no events to publish.  With prob 0.65 a new confirmation would have
    # triggered a prompt refresh (lag ~1 d); otherwise the observed ~3-6 d
    # staleness applies.
    prompt = RNG.random(n) < 0.65
    return np.where(prompt, RNG.uniform(0.5, 1.5, n), RNG.uniform(3.0, 6.0, n))


def simulate(country, metric):
    spec = SPECS[(country, metric)]
    n = NDRAW
    mu1 = lognormal_from_median_ci(*spec["mu1"], n)
    cv1 = lognormal_from_median_ci(*spec["cv1"], n)
    mu2 = lognormal_from_median_ci(*spec["mu2"], n)
    cv2 = lognormal_from_median_ci(*spec["cv2"], n)
    w2 = beta_from_mean_sd(*spec["w2"], n)
    w_never = beta_from_mean_sd(*spec["w_never"], n)
    lag = draw_lag(spec, n)
    r = lognormal_from_median_ci(*spec["growth"], n)

    # onset-day weights within the current week (day 0 = Sun 2026-07-19 ...
    # day 6 = Sat 2026-07-25), growing at r per week
    u = np.arange(7)[None, :]
    g = r[:, None] ** (u / 7.0)
    wu = g / g.sum(axis=1, keepdims=True)

    def cum_reported(cutoff_day):
        """Fraction of the week's TRUE events reported by `cutoff_day`
        (day index measured from Sun 2026-07-19 = 0)."""
        avail = (cutoff_day - lag)[:, None] - u          # days available per onset day
        f = (1 - w2)[:, None] * gamma_cdf(avail, mu1[:, None], cv1[:, None]) \
            + w2[:, None] * gamma_cdf(avail, mu2[:, None], cv2[:, None])
        return (1 - w_never) * (wu * f).sum(axis=1)

    cum = {k: cum_reported(6.0 + 7.0 * k) for k in range(5)}
    unrep0 = 1.0 - cum[0]
    late = {k: cum[k] - cum[k - 1] for k in range(1, 5)}
    still = {k: 1.0 - cum[k] for k in range(1, 5)}
    return dict(unreported_this_week=unrep0, late=late, still=still, cum=cum,
                mean_delay=(1 - w2) * mu1 + w2 * mu2, w_never=w_never)


QS = [0.05, 0.25, 0.5, 0.75, 0.95]
CLIP_LO, CLIP_HI = 0.002, 0.995   # keep every reported fraction off 0.00 / 1.00


def quantiles(x):
    lo90, lo50, med, hi50, hi90 = np.quantile(x, QS)
    return dict(median=med, lo50=lo50, hi50=hi50, lo90=lo90, hi90=hi90)


def enforce_order(d):
    """Clip into (0,1) and widen the intervals if needed so that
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
    horizon_week_end = {k: CURRENT_WEEK_ENDING + dt.timedelta(days=7 * k) for k in range(5)}

    rows = []
    summary = {}
    for country in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            sim = simulate(country, metric)

            q0 = quantiles(sim["unreported_this_week"])
            lateq = {k: quantiles(sim["late"][k]) for k in range(1, 5)}
            stillq = {k: quantiles(sim["still"][k]) for k in range(1, 5)}

            # All medians are read off the SAME pointwise-median cumulative
            # reporting curve C_k = median fraction of the week's true events
            # reported by the end of week +k.  Then
            #   unreported_this_week = 1 - C_0
            #   late_+k              = C_k - C_{k-1}
            #   still_+k             = 1 - C_k
            # which satisfies both coherence identities exactly at 3 dp, keeps
            # still_unreported non-increasing, and keeps late_+k >= 0.
            C = {k: round(float(np.median(sim["cum"][k])), 3) for k in range(5)}
            m0 = round(1.0 - C[0], 3)
            late_med = {k: round(C[k] - C[k - 1], 3) for k in range(1, 5)}
            still_med = {k: round(1.0 - C[k], 3) for k in range(1, 5)}
            assert still_med[4] > 0, (country, metric, still_med)

            a = ANCHOR[country].isoformat()

            def emit(metric_, quantity, horizon, wk, d):
                d = enforce_order(d)
                rows.append([
                    FORECAST_DATE.isoformat(), a, CURRENT_WEEK_ENDING.isoformat(),
                    country, metric_, quantity, horizon, wk.isoformat(),
                    f"{d['median']:.3f}", f"{d['lo50']:.3f}", f"{d['hi50']:.3f}",
                    f"{d['lo90']:.3f}", f"{d['hi90']:.3f}",
                ])

            emit(metric, "unreported_this_week", "0", horizon_week_end[0], dict(q0, median=m0))
            for k in range(1, 5):
                emit(metric, "late_report_fraction", f"+{k}", horizon_week_end[k],
                     dict(lateq[k], median=late_med[k]))
            for k in range(1, 5):
                emit(metric, "still_unreported_fraction", f"+{k}", horizon_week_end[k],
                     dict(stillq[k], median=still_med[k]))

            summary[(country, metric)] = dict(
                m0=m0, q0=q0, late=late_med, still=still_med,
                cum=[float(np.median(sim["cum"][k])) for k in range(5)],
                mean_delay=np.quantile(sim["mean_delay"], [0.05, 0.5, 0.95]),
                w_never=np.quantile(sim["w_never"], [0.05, 0.5, 0.95]),
                growth=SPECS[(country, metric)]["growth"][0],
            )

    # ------------------------------------------------------------------ write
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

    # ---------------------------------------------------------------- summary
    print()
    for (c, m), s in summary.items():
        md = s["mean_delay"]
        print(f"--- {c} / {m}")
        print(f"    implied mean delay (d): {md[1]:.1f}  [90% {md[0]:.1f}-{md[2]:.1f}]")
        print(f"    w_never (perm. tail)  : {s['w_never'][1]:.3f} "
              f"[90% {s['w_never'][0]:.3f}-{s['w_never'][2]:.3f}]")
        print(f"    unreported_this_week  : {s['m0']:.3f} "
              f"[50% {s['q0']['lo50']:.3f}-{s['q0']['hi50']:.3f}] "
              f"[90% {s['q0']['lo90']:.3f}-{s['q0']['hi90']:.3f}]")
        print(f"    late +1..+4           : "
              + ", ".join(f"{s['late'][k]:.3f}" for k in range(1, 5)))
        print(f"    still +1..+4          : "
              + ", ".join(f"{s['still'][k]:.3f}" for k in range(1, 5)))
        chk = sum(s["late"].values()) + s["still"][4]
        print(f"    coherence  sum(late)+still_+4 = {chk:.3f}  vs unreported {s['m0']:.3f}")

    # ------------------------------------------------------- implied counts
    # Reported in the current week (report-date basis, MMWR Sun 2026-07-19 ..
    # Sat 2026-07-25) from data/processed/DRC_numerical_data_daily.csv:
    #   cases  3200 - 2344 = 856      deaths 1405 -  930 = 475
    # Of those, the 2026-07-22 one-day backlog dump contributed an excess of
    # 306 cases / 202 deaths over the trailing-median baseline
    # (scripts/late_reporting_evidence.py); that excess belongs to EARLIER
    # occurrence weeks, so the routine flow attributable to steady-state
    # reporting is 856-306 = 550 cases and 475-202 = 273 deaths.
    #   N_eventually_reported(W) = routine_flow / M ; N_true(W) = that / (1-w_never)
    # with M from scripts/late_reporting_validate.py.
    routine = {("DRC", "cases"): (550, 0.685), ("DRC", "deaths"): (273, 0.689)}
    print()
    print("Implied counts for the current-week (2026-07-19..2026-07-25) cohort")
    for (c, m), s in summary.items():
        if (c, m) not in routine:
            print(f"  {c}/{m}: 0 reported in the current week and none since "
                  f"2026-06-21 -> cohort ~0; fractions are conditional on an "
                  f"event occurring")
            continue
        flow, M = routine[(c, m)]
        n_true = flow / M / (1 - s["w_never"][1])
        print(f"  {c}/{m}: routine flow {flow} / M={M:.3f} / (1-{s['w_never'][1]:.3f}) "
              f"-> N_true(week) ~ {n_true:,.0f}")
        print(f"      on-time in the 2026-07-25 report ~ {n_true*(1-s['m0']):,.0f}; "
              f"late +1..+4 ~ "
              + ", ".join(f"{n_true*s['late'][k]:,.0f}" for k in range(1, 5))
              + f"; still missing at +4 ~ {n_true*s['still'][4]:,.0f} "
              f"(of which permanently ~{n_true*s['w_never'][1]:,.0f})")
    return out


if __name__ == "__main__":
    main()
