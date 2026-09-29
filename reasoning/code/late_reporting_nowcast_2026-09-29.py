#!/usr/bin/env python3
"""
Late-reporting (backfill) nowcast for the most recent reporting week.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-09-29.

Writes forecasts/future_underreporting/2026-09-29_full.csv (18 rows, DRC only).

MODEL
-----
For an event (case by symptom-onset date, death by date of death) occurring on day
i of the cohort week, the delay from occurrence to FIRST appearance in an INSP
sitrep is a two-component mixture over events that are EVER reported:

    delay ~ (1 - w_slow) * Gamma(mean mu1, CV c1)      "routine" detect->confirm->publish
          +      w_slow  * Gamma(mean mu2, CV c2)      "retrospective / batch" pathway

A fraction w_never of TRUE events is never captured at all (imported verbatim from
the dedicated permanent-undercount estimator; it is NOT estimated here).  The report
that closes week +k has a data cut at day  cut_k = 6 + 7k - L, L = publication lag.
Onset days inside the week are weighted by the within-week occurrence growth r.

    C_k = (1 - w_never) * SUM_i weight_i * F_delay(cut_k - i)

    unreported_this_week      = 1 - C_0
    late_report_fraction(+k)  = C_k - C_{k-1}
    still_unreported(+k)      = 1 - C_k

Every parameter is drawn, so the published intervals are delay uncertainty, not
Poisson noise.  The three coherence identities hold EXACTLY on every sample path,
so the published marginal quantiles inherit  still_k non-increasing in k  and
still_k <= unreported_this_week  at every quantile level.

Every judgement call below is a named constant with the evidence it rests on.
Evidence arithmetic: reasoning/code/late_reporting_evidence_2026-09-29.py
Write-up:            reasoning/2026-09-29_future-underreporting-full.md
"""
import csv
import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"
UNDERREP_DIR = ROOT / "forecasts/underreporting"
OUT_CSV = ROOT / "forecasts/future_underreporting/2026-09-29_full.csv"

FORECAST_DATE = date(2026, 9, 29)          # pipeline runtime contract
INFO_CUTOFF = "2026-09-29T01:00Z"          # shared issue time
N_DRAWS = 400_000
SEED = 20260929

# =====================================================================
# JUDGEMENT CALLS  (each one is argued in reasoning/2026-09-29_...md)
# =====================================================================

PARAMS = {
    "cases": dict(
        # --- mu1: routine onset -> confirmation -> publication pathway ---
        # 7.5 d at the 2026-09-22 run -> 7.8 d.  +0.3 d because
        #  (i) on the isolation readings that survive the parser-integrity check
        #      (839 on 09-21, 885 on 09-22) the pending pool stays on its September
        #      plateau while weekly confirmations fell another 20%: stock/confirmations
        #      1.472 -> 1.926 -> 2.259, a third consecutive rise;
        #  (ii) WHO DON 2026-DON618 (25 Sep 2026): expansion to 63 health zones in
        #      7 provinces incl. two new, remote ones (Sud-Ubangi, Haut-Uele), with
        #      surveillance and case finding explicitly "hampered".  Newly affected
        #      peripheral zones lengthen the routine pathway.
        # Brake: the cohort-week isolation mean rests on n = 2 and the gauge has an
        # unexplained level break, so the move is small and the band is widened.
        mu1_med=7.8, mu1_lo90=5.9, mu1_hi90=10.6, c1=0.65,
        # --- mu2: retrospective / batch pathway --- held (no new evidence on its length)
        mu2_med=24.0, mu2_lo90=15.0, mu2_hi90=36.0, c2=0.50,
        # --- w_slow: weight on the lumpy retrospective pathway ---
        # 0.160 -> 0.195.  Report-date dispersion of genuine daily increments jumped
        # to a series high: raw CV 0.151 -> 0.277, detrended 0.130 -> 0.250; the
        # within-week slope is +8.5%/day (Mon 40, Tue 47 ... Sat 78) - the dip-and-
        # recover shape of an interrupted, then catching-up, stream; the largest
        # near-miss since 2026-07-22 (09-26: +78 vs trailing median 56, ratio 1.393);
        # and the first INSP sitrep re-issue in eight weeks (N131 of 09-22, superseded
        # 09-26).  Brake: the batch detector is still 0.0% at 4 and 8 weeks, n = 6.
        w_slow_mean=0.195, w_slow_sd=0.085,
    ),
    "deaths": dict(
        # 5.3 -> 5.5 d: the same shared queue and the same geographic expansion.
        mu1_med=5.5, mu1_lo90=3.2, mu1_hi90=8.2, c1=0.70,
        mu2_med=20.5, mu2_lo90=13.0, mu2_hi90=31.5, c2=0.55,
        # 0.383 -> 0.415, reversing last run's cut and then some:
        #  (i) death raw CV 0.168 -> 0.416, detrended 0.201 -> 0.370, both series
        #      maxima by a wide margin;
        #  (ii) a NEAR-DUMP on the last observed day: 2026-09-26 +49 against a
        #      trailing 7-day median of 23 = ratio 2.130.  That clears the detector's
        #      2.0x ratio test and misses only its ">= 30 absolute excess" test
        #      (excess 26).  First batch-like day in 67 days, and it sits AT the data
        #      cut, i.e. a batch in progress when the feed stops;
        #  (iii) the same sitrep re-issue.
        # Brakes (why the mean is not pushed further): apparent-CFR drift is still
        # flat at +0.00014/day (fifth consecutive reading within +-0.0006/day) and the
        # resolved-outcome CFR is still falling (0.6595 at 09-22) with the unresolved
        # share easing 0.277 -> 0.267 - retrospective attribution onto OLD cohorts is
        # not accelerating.
        w_slow_mean=0.415, w_slow_sd=0.112,
    ),
}

# --- within-week occurrence growth r (weekly factor) -------------------------
# Report-date weekly ratios are 0.976, 0.830, 0.804 (cases) and 1.029, 0.782,
# 0.893 (deaths) - but with the delay LENGTHENING those overstate the occurrence
# decline, and WHO DON 2026-DON618 (25 Sep) reports continued geographic expansion
# (63 health zones, 7 provinces, 48 zones with a case in the preceding 21 days),
# which is not the profile of a decisively declining outbreak.  The weekly d:c
# ratio is flat (0.471 / 0.497 / 0.467 / 0.506; 4-week pooled 0.4895), so the two
# channels are not diverging.  r is set below 1 but well above the naive 0.80,
# with a band widened because the families disagree.  Sensitivity block below.
R_MED, R_LO90, R_HI90 = 0.95, 0.80, 1.12

# --- report availability -----------------------------------------------------
# Sitrep cadence is an unbroken 1.000/day: N59 = 2026-07-12 -> N135 = 2026-09-26.
# N136 dated 2026-09-27 (the cohort week's closing Sunday) is therefore expected
# to exist, but it is NOT in the repository (anchor = 09-26 = N135).  Encoded as a
# 0.90 probability that the horizon-0 data cut is day 6, else day 5.
P_HORIZON0_DAY6 = 0.90
LAG_LO, LAG_HI = 0.5, 2.0     # publication lag L ~ U(lo, hi) days, carried

# --- permanent never-captured fraction: IMPORTED, not fitted -----------------
# The dedicated undercount estimator's own 2026-09-29 output, published in-repo
# during this run, is SAME-DATE and SAME-ANCHOR (2026-09-26) as this forecast, so
# its medians are imported verbatim and its Beta sd is NOT inflated.  The source
# is pinned by filename rather than "newest match" so the run is reproducible;
# if that file is absent the newest one is used and the sd is inflated for
# staleness instead.
WNEVER_SRC = "2026-09-29_full.csv"
WNEVER_SD_INFLATION_IF_STALE = 1.15

# =====================================================================


def load_frame():
    """anchor, cohort week and horizon grid, read from the series itself."""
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
    # latest Sunday on or before forecast_date  (Mon=0 .. Sun=6)
    cwe = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
    return dict(anchor_date=anchor_date, anchor_cases=anchor_cases,
                anchor_deaths=anchor_deaths, current_week_ending=cwe,
                horizons={k: cwe + timedelta(days=7 * k) for k in range(5)})


def load_wnever(anchor_date):
    """Import the permanent never-captured fraction from the dedicated estimator.

    Uses the pinned same-date file when present.  The sd is inflated only if the
    imported file's anchor is older than this run's.
    """
    src = UNDERREP_DIR / WNEVER_SRC
    if not src.exists():
        src = sorted(UNDERREP_DIR.glob("*_full.csv"))[-1]
    out = {}
    for r in csv.DictReader(src.open()):
        if r["country"] == "DRC" and r["quantity"] == "underreporting_rate":
            stale_days = (anchor_date - date.fromisoformat(r["anchor_date"])).days
            infl = 1.0 if stale_days <= 0 else WNEVER_SD_INFLATION_IF_STALE
            sd = (float(r["hi90"]) - float(r["lo90"])) / 3.29   # normal-equivalent
            out[r["metric"]] = dict(mean=float(r["median"]), sd=sd * infl, raw_sd=sd,
                                    anchor=r["anchor_date"], stale_days=stale_days,
                                    inflation=infl)
    return src, out


def lognormal_draws(rng, med, lo90, hi90, n):
    """Lognormal matched to a median and a 90% interval (geometric-mean spread)."""
    s = (np.log(hi90) - np.log(lo90)) / (2 * 1.6448536269514722)
    return np.exp(np.log(med) + s * rng.standard_normal(n))


def beta_draws(rng, mean, sd, n):
    """Beta matched to a mean and sd (falls back to a clipped normal if infeasible)."""
    v = sd ** 2
    m = min(max(mean, 1e-6), 1 - 1e-6)
    if v >= m * (1 - m):
        return np.clip(rng.normal(mean, sd, n), 1e-6, 1 - 1e-6)
    k = m * (1 - m) / v - 1
    return rng.beta(m * k, (1 - m) * k, n)


def gamma_cdf(x, mean, cv):
    """P(Gamma(mean, cv) <= x), vectorised over x/mean/cv."""
    shape = 1.0 / cv ** 2
    scale = mean * cv ** 2
    return stats.gamma.cdf(np.maximum(x, 0.0), a=shape, scale=scale)


def run(metric, frame, wnever, rng, r_override=None, p6_override=None, verbose=True):
    p = PARAMS[metric]
    n = N_DRAWS

    mu1 = lognormal_draws(rng, p["mu1_med"], p["mu1_lo90"], p["mu1_hi90"], n)
    mu2 = lognormal_draws(rng, p["mu2_med"], p["mu2_lo90"], p["mu2_hi90"], n)
    w_slow = beta_draws(rng, p["w_slow_mean"], p["w_slow_sd"], n)
    wn = beta_draws(rng, wnever[metric]["mean"], wnever[metric]["sd"], n)
    r = lognormal_draws(rng, R_MED, R_LO90, R_HI90, n) if r_override is None \
        else np.full(n, float(r_override))
    lag = rng.uniform(LAG_LO, LAG_HI, n)
    p6 = P_HORIZON0_DAY6 if p6_override is None else p6_override
    day0_last = np.where(rng.random(n) < p6, 6.0, 5.0)   # horizon-0 data-cut day

    # within-week onset weights: day i of 0..6, weekly growth factor r
    i = np.arange(7)[:, None]                             # (7, 1)
    wts = r[None, :] ** (i / 7.0)                         # (7, n)
    wts = wts / wts.sum(axis=0, keepdims=True)

    C = np.empty((5, n))
    for k in range(5):
        cut = (day0_last if k == 0 else 6.0 + 7.0 * k) - lag   # (n,)
        avail = cut[None, :] - i                               # (7, n) days available
        F = ((1.0 - w_slow)[None, :] * gamma_cdf(avail, mu1[None, :], p["c1"])
             + w_slow[None, :] * gamma_cdf(avail, mu2[None, :], p["c2"]))
        C[k] = (1.0 - wn) * (wts * F).sum(axis=0)
    C = np.maximum.accumulate(C, axis=0)   # numerically enforce monotone cumulation

    unrep = 1.0 - C[0]
    late = {k: C[k] - C[k - 1] for k in range(1, 5)}
    still = {k: 1.0 - C[k] for k in range(1, 5)}

    if verbose:
        # central-parameter weekly PMF q_j (before the w_never factor), r = R_MED
        qs = []
        prev = 0.0
        for k in range(6):
            cut = (6.0 if k == 0 else 6.0 + 7.0 * k) - (LAG_LO + LAG_HI) / 2
            wc = np.array([R_MED ** (j / 7.0) for j in range(7)])
            wc /= wc.sum()
            F = ((1 - p["w_slow_mean"]) * gamma_cdf(cut - np.arange(7), p["mu1_med"], p["c1"])
                 + p["w_slow_mean"] * gamma_cdf(cut - np.arange(7), p["mu2_med"], p["c2"]))
            cum_ = float((wc * F).sum())
            qs.append(cum_ - prev)
            prev = cum_
        mean_delay = (1 - p["w_slow_mean"]) * p["mu1_med"] + p["w_slow_mean"] * p["mu2_med"]
        print(f"\n--- DRC {metric} ---")
        print(f"  central parameters: mu1={p['mu1_med']} c1={p['c1']}  "
              f"mu2={p['mu2_med']} c2={p['c2']}  w_slow={p['w_slow_mean']}  "
              f"implied mean delay {mean_delay:.2f} d")
        print(f"  Monte-Carlo mean delay: median "
              f"{np.median((1-w_slow)*mu1 + w_slow*mu2):.2f} d  90% "
              f"{np.percentile((1-w_slow)*mu1 + w_slow*mu2, 5):.2f}-"
              f"{np.percentile((1-w_slow)*mu1 + w_slow*mu2, 95):.2f}")
        print("  weekly PMF q_j (ever-reported events, central params): "
              + "  ".join(f"q{j}={v:.3f}" for j, v in enumerate(qs)))
        print(f"  w_never: mean {wnever[metric]['mean']:.3f} sd "
              f"{wnever[metric]['sd']:.4f} (raw {wnever[metric]['raw_sd']:.4f} "
              f"x{wnever[metric]['inflation']:.2f}) -> realised median {np.median(wn):.3f}")
        print("  C_k medians: " + "  ".join(f"C{k}={np.median(C[k]):.3f}" for k in range(5)))

    return dict(C=C, unrep=unrep, late=late, still=still, wn=wn)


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
    q = np.maximum.accumulate(q)          # ordering is already implied; make it exact
    return [f"{v:.3f}" for v in q]


def main():
    rng = np.random.default_rng(SEED)
    frame = load_frame()
    src, wnever = load_wnever(frame["anchor_date"])

    print(f"forecast_date        = {FORECAST_DATE}   (info cutoff {INFO_CUTOFF})")
    print(f"anchor_date          = {frame['anchor_date']}  "
          f"cases {frame['anchor_cases']}  deaths {frame['anchor_deaths']}")
    print(f"current_week_ending  = {frame['current_week_ending']}  "
          f"(cohort {frame['current_week_ending'] - timedelta(days=6)} .. "
          f"{frame['current_week_ending']})")
    print(f"horizons             = " +
          "  ".join(f"+{k} {frame['horizons'][k]}" for k in range(1, 5)))
    print(f"w_never imported from {src.relative_to(ROOT)} (its anchor "
          f"{wnever['cases']['anchor']}, {wnever['cases']['stale_days']} d behind this run's; "
          f"sd inflation x{wnever['cases']['inflation']:.2f})")
    print(f"draws = {N_DRAWS}  seed = {SEED}  r = {R_MED} (90% {R_LO90}-{R_HI90})  "
          f"P(horizon-0 cut = day 6) = {P_HORIZON0_DAY6}")

    rows = []
    res = {}
    for metric in ("cases", "deaths"):
        res[metric] = run(metric, frame, wnever, rng)
        base = [str(FORECAST_DATE), str(frame["anchor_date"]),
                str(frame["current_week_ending"]), "DRC", metric]
        rows.append(base + ["unreported_this_week", "0",
                            str(frame["horizons"][0])] + qrow(res[metric]["unrep"]))
        for k in range(1, 5):
            rows.append(base + ["late_report_fraction", f"+{k}",
                                str(frame["horizons"][k])] + qrow(res[metric]["late"][k]))
        for k in range(1, 5):
            rows.append(base + ["still_unreported_fraction", f"+{k}",
                                str(frame["horizons"][k])] + qrow(res[metric]["still"][k]))

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(HEADER)
        w.writerows(rows)
    print(f"\nwrote {OUT_CSV.relative_to(ROOT)}  ({len(rows)} data rows)")

    # ---------------- diagnostics ----------------
    print("\n=== Published medians ===")
    for metric in ("cases", "deaths"):
        r_ = res[metric]
        u = np.median(r_["unrep"])
        lt = [np.median(r_["late"][k]) for k in range(1, 5)]
        sl = [np.median(r_["still"][k]) for k in range(1, 5)]
        print(f"  {metric:6s} unreported_this_week {u:.3f} "
              f"(90% {np.percentile(r_['unrep'],5):.3f}-{np.percentile(r_['unrep'],95):.3f}) "
              f"| late {' '.join(f'{v:.3f}' for v in lt)} | still {' '.join(f'{v:.3f}' for v in sl)}")
        print(f"         identity check: sum(late)+still_+4 = {sum(lt)+sl[3]:.3f} vs "
              f"unreported {u:.3f}  (gap {sum(lt)+sl[3]-u:+.3f})")
        for k in range(1, 5):
            gap = u - sum(lt[:k]) - sl[k - 1]
            print(f"         still_+{k} identity gap {gap:+.4f}")
        print(f"         recoverable share sum(late +1..+4) = {sum(lt):.3f}; "
              f"of it, {100*sum(lt[:2])/sum(lt):.0f}% arrives within two weeks")

    # implied counts (context only)
    print("\n=== Implied counts (context only; the CSV carries fractions) ===")
    obs = dict(cases=(334, 0.8751), deaths=(169, 0.8525))   # from the evidence script
    n_true_by_metric = {}
    for metric in ("cases", "deaths"):
        p = PARAMS[metric]
        o, share = obs[metric]
        completed = o / share
        wn_med = float(np.median(res[metric]["wn"]))
        C0 = float(np.median(res[metric]["C"][0]))
        # Reports made DURING week W are  sum_k N(W-k) (1-wn) q_k.  Under a geometric
        # occurrence trajectory with weekly factor r this is  N(W)(1-wn) * M  with
        # M = sum_k q_k r^(-k).  So the cohort is completed / [(1-wn) M].
        qs, prev = [], 0.0
        for k in range(6):
            cut = 6.0 + 7.0 * k - (LAG_LO + LAG_HI) / 2
            wc = np.array([R_MED ** (j / 7.0) for j in range(7)]); wc /= wc.sum()
            F = ((1 - p["w_slow_mean"]) * gamma_cdf(cut - np.arange(7), p["mu1_med"], p["c1"])
                 + p["w_slow_mean"] * gamma_cdf(cut - np.arange(7), p["mu2_med"], p["c2"]))
            cum_ = float((wc * F).sum()); qs.append(cum_ - prev); prev = cum_
        M = sum(q * R_MED ** (-k) for k, q in enumerate(qs))
        n_true = completed / ((1.0 - wn_med) * M)
        n_true_by_metric[metric] = n_true
        print(f"  {metric:6s}: 6 observed days {o} -> DOW-completed {completed:.1f}; "
              f"mixing factor M(r={R_MED}) = {M:.3f}; (1-w_never) = {1-wn_med:.3f}; "
              f"implied true cohort ~{n_true:.0f}; in the week's own sitrep ~{n_true*C0:.0f}")
        lt = [np.median(res[metric]['late'][k]) for k in range(1, 5)]
        print(f"          late reports attributable to this cohort: "
              + " / ".join(f"+{k} ~{n_true*v:.0f}" for k, v in zip(range(1, 5), lt))
              + f"  = ~{n_true*sum(lt):.0f} over four weeks")
        sl4 = float(np.median(res[metric]['still'][4]))
        print(f"          still missing at +4 ~{n_true*sl4:.0f}, of which "
              f"~{n_true*wn_med:.0f} permanently (imported w_never)")

    # CFR cross-check on the implied cohorts
    p_bench = 0.390   # benchmark true-infection CFR carried from reasoning/2026-09-15_underreporting-full.md
    ratio = n_true_by_metric["deaths"] / n_true_by_metric["cases"]
    print(f"\n  CFR cross-check on the implied cohorts: deaths/cases = {ratio:.3f} "
          f"vs p_bench {p_bench:.3f} -> {100*(ratio-p_bench)/p_bench:+.1f}%")

    # sensitivity
    print("\n=== Sensitivity of the headline to the two softest judgements ===")
    for metric in ("cases", "deaths"):
        line = []
        for rv in (0.85, 0.95, 1.05, 1.12):
            rr = run(metric, frame, wnever, np.random.default_rng(SEED + 1),
                     r_override=rv, verbose=False)
            line.append(f"r={rv}: {np.median(rr['unrep']):.3f}")
        print(f"  {metric:6s} unreported_this_week  " + "   ".join(line))
        line = []
        for pv in (1.0, 0.90, 0.0):
            rr = run(metric, frame, wnever, np.random.default_rng(SEED + 2),
                     p6_override=pv, verbose=False)
            line.append(f"P(day6)={pv}: {np.median(rr['unrep']):.3f}")
        print(f"         horizon-0 cut         " + "   ".join(line))

    # bridge to the permanent-undercount estimator
    print("\n=== Bridge: still_unreported_+4 = permanent + pipeline beyond +4 ===")
    for metric in ("cases", "deaths"):
        sl4 = float(np.median(res[metric]["still"][4]))
        perm = float(np.median(res[metric]["wn"]))
        print(f"  {metric:6s} still_+4 {sl4:.3f} = permanent {perm:.3f} "
              f"+ pipeline {sl4-perm:.3f}")


if __name__ == "__main__":
    main()
