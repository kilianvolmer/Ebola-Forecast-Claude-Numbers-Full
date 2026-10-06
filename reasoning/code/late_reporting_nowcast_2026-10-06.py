#!/usr/bin/env python3
"""
Late-reporting (backfill) nowcast for the most recent reporting week.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-10-06.

Writes forecasts/future_underreporting/2026-10-06_full.csv (18 rows, DRC only).

MODEL
-----
For an event (case by symptom-onset date, death by date of death) occurring on day
i of the cohort week, the delay from occurrence to FIRST appearance in an INSP
sitrep is a two-component mixture over events that are EVER reported:

    delay ~ (1 - w_slow) * Gamma(mean mu1, CV c1)      "routine" detect->confirm->publish
          +      w_slow  * Gamma(mean mu2, CV c2)      "retrospective / batch" pathway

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
Evidence arithmetic: reasoning/code/late_reporting_evidence_2026-10-06.py
Write-up:            reasoning/2026-10-06_future-underreporting-full.md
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
OUT_CSV = ROOT / "forecasts/future_underreporting/2026-10-06_full.csv"
OUT_JSON = ROOT / "reasoning/code/_late_params_2026-10-06.json"

FORECAST_DATE = date(2026, 10, 6)          # pipeline runtime contract
INFO_CUTOFF = "2026-10-06T01:00Z"          # shared issue time
N_DRAWS = 400_000
SEED = 20261006

# =====================================================================
# JUDGEMENT CALLS  (each argued in reasoning/2026-10-06_future-underreporting-full.md)
# =====================================================================

PARAMS = {
    "cases": dict(
        # --- mu1: routine onset -> detection -> confirmation -> publication ---
        # 7.8 d at the 2026-09-29 run -> 7.5 d.  -0.3 d because the congestion
        # gauge REVERSED for the first time in four weeks: with the 09-23/24/25
        # isolation readings now corrected in the feed (the prior run's
        # parser-artefact call is confirmed, see evidence sec.10), the pending pool
        # /confirmations ratio runs 1.496 -> 1.900 -> 2.194 -> 1.855, on n = 5
        # uncorrupted cohort-week readings rather than last run's n = 2; the pool
        # itself is flat (840.4 -> 833.4) while weekly confirmations rose 17%, which
        # is a queue CONVERTING, not a queue growing.
        # Brakes (why only -0.3 d, i.e. back to the 2026-09-22 level and no further):
        #  - geographic expansion continues, 63 -> 64 affected health zones
        #    (ECDC, updated 2026-10-05), so the peripheral pathway is still lengthening;
        #  - ECDC states DRC confirmed case and death data are "under continuous
        #    review and harmonisation";
        #  - the cohort week is only 5/7 observed and the two missing days are the
        #    closing Sat + Sun.
        mu1_med=7.5, mu1_lo90=5.8, mu1_hi90=10.2, c1=0.65,
        # --- mu2: retrospective / batch pathway --- held; no new evidence on its length
        mu2_med=24.0, mu2_lo90=15.0, mu2_hi90=36.0, c2=0.50,
        # --- w_slow: weight on the lumpy retrospective pathway ---
        # 0.195 -> 0.175.  The dispersion spike that drove last week's rise has
        # reverted: raw CV 0.261 -> 0.169 and detrended 0.248 -> 0.130, both back to
        # (indeed just under) the eight-week medians of 0.173 / 0.147.  The batch
        # detector is 0.0% at 4 and 8 weeks, the last flagged dump is 74 days old,
        # and the largest cohort-week day is 1.382x its trailing median (last week's
        # case near-miss was 1.393 and the death near-dump 2.130, which did NOT
        # recur -- the 09-26 +49 was followed by +23).
        # Brake (why 0.175 and not back to 0.160): the retrospective channel is now
        # directly visible for the first time in this series -- a SECOND INSP sitrep
        # re-issue in two weeks (N140 of 2026-10-01 superseded by N141 on 2026-10-05,
        # inside the cohort week) and THREE genuine restatements in the feed
        # (isolation 09-23/24/25), i.e. the first non-clean vintage step this series
        # has recorded.
        w_slow_mean=0.175, w_slow_sd=0.082,
    ),
    "deaths": dict(
        # 5.5 -> 5.3 d: the same converting queue; back to the 2026-09-22 level.
        mu1_med=5.3, mu1_lo90=3.1, mu1_hi90=7.9, c1=0.70,
        mu2_med=20.5, mu2_lo90=13.0, mu2_hi90=31.5, c2=0.55,
        # 0.415 -> 0.390.  The death channel's series-maximum dispersion reverted
        # hard: raw CV 0.397 -> 0.185 and detrended 0.376 -> 0.172, i.e. back to the
        # eight-week medians (raw 0.182, detrended 0.179).  The 2026-09-26 +49 near-dump
        # (ratio 2.130) was a single day: 09-27 came in at +23 and the five cohort-week
        # days run 30/28/36/24/38 with a maximum ratio of 1.357.  The two
        # death-attribution brakes the prior run leaned on have both strengthened:
        # apparent-CFR drift is -0.000038/day, the flattest reading in the series, and
        # the resolved-outcome CFR is still falling (0.6527 -> 0.6483) with the
        # unresolved share still easing (0.2592 -> 0.2546).
        # Brakes: deaths stay structurally lumpier than cases because 59% of confirmed
        # Ebola deaths occur outside an ETU (CDC MMWR, 10 Sep 2026) and reach the count
        # through post-mortem confirmation; plus the same re-issue / restatement
        # evidence as for cases.  Net: back to the mid-September level, not below it.
        w_slow_mean=0.390, w_slow_sd=0.108,
    ),
}

# --- within-week occurrence growth r (weekly factor) -------------------------
# Report-date weekly ratios on cases are 0.976, 0.830, 0.806 and then 1.173
# (completed) -- and the like-for-like Mon..Fri comparison, which needs no
# completion at all, is 326/256 = 1.273 on cases and 156/120 = 1.300 on deaths.
# The two-week decline has halted.  How much of the turn-up is occurrence and how
# much is backlog discharge cannot be separated from a report-date series: the flat
# pending pool argues for discharge, the stable weekly d:c ratio (0.467 / 0.501 /
# 0.479; 4-week pooled 0.4831) argues the two channels moved together.  r is set at
# 1.00 -- no longer declining, not yet assumed to be growing -- with a wide band.
# The headline moves by <= 0.005 across the whole band (sensitivity block below).
R_MED, R_LO90, R_HI90 = 1.00, 0.86, 1.17

# --- report availability -----------------------------------------------------
# Day 0 = Mon 2026-09-28.  INSP sitrep cadence is an unbroken 1.000/day:
# N59 = 2026-07-12 -> N139 = 2026-09-30 is 81 numbers over 81 days, then N140 and
# N141 both dated 2026-10-01 (the re-issue) and a 2026-10-02 value from the GitHub
# mirror.  The reports dated Sat 2026-10-03 and Sun 2026-10-04 therefore almost
# certainly exist but are NOT in the repository (anchor = 2026-10-02 = day 4).
# Two unobserved closing days rather than last run's one, so the tail is a little
# fatter than the 0.90/0.10 the prior run used.
P_CUT = {6: 0.88, 5: 0.08, 4: 0.04}       # horizon-0 data-cut day -> probability
LAG_LO, LAG_HI = 0.5, 2.0                 # publication lag L ~ U(lo, hi) days, carried

# --- permanent never-captured fraction: IMPORTED, not fitted -----------------
# Prefer a same-date file from the dedicated undercount estimator if it exists;
# otherwise fall back to the newest in-repo one and inflate its sd for staleness.
# (Five other forecasting agents run concurrently in this tree, so which file is
# present is resolved AT RUN TIME and recorded in the output below and in the
# write-up.)
WNEVER_SRC_PREFERRED = "2026-10-06_full.csv"
WNEVER_SRC_FALLBACK = "2026-09-29_full.csv"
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
    # latest Sunday on or before forecast_date  (Mon=0 .. Sun=6)
    cwe = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
    assert cwe.weekday() == 6 and cwe <= FORECAST_DATE
    n_obs = sum(1 for k, _, _ in cum if cwe - timedelta(days=6) <= k <= cwe)
    return dict(anchor_date=anchor_date, anchor_cases=anchor_cases,
                anchor_deaths=anchor_deaths, current_week_ending=cwe, n_obs=n_obs,
                horizons={k: cwe + timedelta(days=7 * k) for k in range(5)})


def load_wnever(anchor_date):
    """Import the permanent never-captured fraction from the dedicated estimator."""
    src = UNDERREP_DIR / WNEVER_SRC_PREFERRED
    if not src.exists():
        src = UNDERREP_DIR / WNEVER_SRC_FALLBACK
    if not src.exists():
        src = sorted(UNDERREP_DIR.glob("*_full.csv"))[-1]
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
    return src, out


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


def draw_cut0(rng, n):
    """Horizon-0 data-cut day, drawn from P_CUT."""
    u = rng.random(n)
    days = sorted(P_CUT, reverse=True)
    out = np.full(n, float(days[-1]))
    acc = 0.0
    for dd in days:
        lo, hi = acc, acc + P_CUT[dd]
        out[(u >= lo) & (u < hi)] = float(dd)
        acc = hi
    return out


def weekly_pmf(p, r, cut0=6.0, lag=(LAG_LO + LAG_HI) / 2, nweeks=6):
    """q_j at central parameters: P(first reported in report-week j), ever-reported."""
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


def run(metric, wnever, rng, r_override=None, cut0_override=None, verbose=True):
    p = PARAMS[metric]
    n = N_DRAWS

    mu1 = lognormal_draws(rng, p["mu1_med"], p["mu1_lo90"], p["mu1_hi90"], n)
    mu2 = lognormal_draws(rng, p["mu2_med"], p["mu2_lo90"], p["mu2_hi90"], n)
    w_slow = beta_draws(rng, p["w_slow_mean"], p["w_slow_sd"], n)
    wn = beta_draws(rng, wnever[metric]["mean"], wnever[metric]["sd"], n)
    r = (lognormal_draws(rng, R_MED, R_LO90, R_HI90, n) if r_override is None
         else np.full(n, float(r_override)))
    lag = rng.uniform(LAG_LO, LAG_HI, n)
    cut0_day = draw_cut0(rng, n) if cut0_override is None else np.full(n, float(cut0_override))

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

    return dict(C=C, unrep=unrep, late=late, still=still, wn=wn, md=md, qs=weekly_pmf(p, R_MED))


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


def main():
    rng = np.random.default_rng(SEED)
    frame = load_frame()
    src, wnever = load_wnever(frame["anchor_date"])

    print(f"forecast_date        = {FORECAST_DATE}   (info cutoff {INFO_CUTOFF})")
    print(f"anchor_date          = {frame['anchor_date']}  cases {frame['anchor_cases']}  "
          f"deaths {frame['anchor_deaths']}")
    print(f"current_week_ending  = {frame['current_week_ending']}  "
          f"(cohort {frame['current_week_ending'] - timedelta(days=6)} .. "
          f"{frame['current_week_ending']}, {frame['n_obs']}/7 observed)")
    print("horizons             = "
          + "  ".join(f"+{k} {frame['horizons'][k]}" for k in range(1, 5)))
    print(f"w_never imported from forecasts/underreporting/{src.name} "
          f"(its anchor {wnever['cases']['anchor']}, {wnever['cases']['stale_days']} d behind "
          f"this run's anchor; sd inflation x{wnever['cases']['inflation']:.3f})")
    print(f"draws = {N_DRAWS}  seed = {SEED}  r = {R_MED} (90% {R_LO90}-{R_HI90})  "
          f"P(horizon-0 cut day) = {P_CUT}")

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
        print(f"         bridge: still_+4 {sl[3]:.3f} = permanent(imported median of draws) "
              f"{np.median(r_['wn']):.3f} + pipeline-beyond-+4 {sl[3]-np.median(r_['wn']):.3f}")
        summary[metric] = dict(unreported=u, late=lt, still=sl,
                               recoverable=recoverable,
                               wnever_realised_median=float(np.median(r_["wn"])),
                               mean_delay_median=float(np.median(r_["md"])),
                               q=r_["qs"],
                               C_med=[float(np.median(r_["C"][k])) for k in range(5)])

    # ------------------------------------------------ sensitivity of the headline
    print("\n=== Sensitivity of unreported_this_week ===")
    sens = {}
    for metric in ("cases", "deaths"):
        line = []
        for rv in (0.86, 1.00, 1.17):
            rr = np.random.default_rng(SEED + 1)
            line.append((f"r={rv}", float(np.median(
                run(metric, wnever, rr, r_override=rv, verbose=False)["unrep"]))))
        for cv, lab in ((6, "cut=day6 certain"), (5, "cut=day5"), (4, "cut=day4 (feed end)")):
            rr = np.random.default_rng(SEED + 2)
            line.append((lab, float(np.median(
                run(metric, wnever, rr, cut0_override=cv, verbose=False)["unrep"]))))
        sens[metric] = dict(line)
        print(f"  {metric:6s} " + "   ".join(f"{k}: {v:.3f}" for k, v in line))

    # -------- attribution: what each piece of this week's revision is worth -----
    # All four variants share one RNG stream (seed SEED+7) so only the DIFFERENCES
    # are meaningful; their absolute level sits ~0.002 above the published medians,
    # which use the main run's stream.
    print("\n=== What this week's parameter revision is worth on the headline ===")
    saved = {m: dict(PARAMS[m]) for m in PARAMS}
    variants = [
        ("published                      ", 0.175, 0.390, 7.5, 5.3),
        ("w_slow cut fully (no brake)    ", 0.155, 0.365, 7.5, 5.3),
        ("2026-09-29 params held         ", 0.195, 0.415, 7.8, 5.5),
        ("w_slow held, mu1 eased         ", 0.195, 0.415, 7.5, 5.3),
        ("w_slow eased, mu1 held         ", 0.175, 0.390, 7.8, 5.5),
    ]
    attrib, base_v = {}, None
    for lab, cw, dw, cmu, dmu in variants:
        PARAMS["cases"].update(w_slow_mean=cw, mu1_med=cmu)
        PARAMS["deaths"].update(w_slow_mean=dw, mu1_med=dmu)
        vals = []
        for m in ("cases", "deaths"):
            rr = np.random.default_rng(SEED + 7)
            vals.append(float(np.median(run(m, wnever, rr, verbose=False)["unrep"])))
        if base_v is None:
            base_v = vals
        attrib[lab.strip()] = dict(cases=vals[0], deaths=vals[1],
                                   d_cases=vals[0] - base_v[0], d_deaths=vals[1] - base_v[1])
        print(f"  {lab} w_slow {cw}/{dw}  mu1 {cmu}/{dmu}  -> cases {vals[0]:.4f} "
              f"({vals[0]-base_v[0]:+.4f})  deaths {vals[1]:.4f} ({vals[1]-base_v[1]:+.4f})")
    # ---- decomposition of the week-on-week change, on THIS run's machinery ----
    # Three points: (prior params, prior w_never file) -> (new params, prior file)
    # -> (new params, new file).  The first reproduces the 2026-09-29 published
    # medians to ~0.001, which validates that the only differences between the two
    # runs are the parameters, the imported w_never and the horizon-0 mixture.
    print("\n=== Week-on-week decomposition (shared RNG stream; deltas are the point) ===")
    _, wn_prior = load_wnever.__wrapped__(frame["anchor_date"]) if hasattr(
        load_wnever, "__wrapped__") else (None, None)
    if wn_prior is None:
        prior_src = UNDERREP_DIR / WNEVER_SRC_FALLBACK
        wn_prior = {}
        for r in csv.DictReader(prior_src.open()):
            if r["country"] == "DRC" and r["quantity"] == "underreporting_rate":
                sd = (float(r["hi90"]) - float(r["lo90"])) / 3.29
                st = (frame["anchor_date"] - date.fromisoformat(r["anchor_date"])).days
                infl = WNEVER_SD_INFLATION_PER_WEEK_STALE ** max(0.0, st / 7.0)
                wn_prior[r["metric"]] = dict(mean=float(r["median"]), sd=sd * infl,
                                             raw_sd=sd, anchor=r["anchor_date"],
                                             stale_days=st, inflation=infl)
    decomp = {}
    steps = [("prior params + prior w_never", wn_prior, 0.195, 0.415, 7.8, 5.5),
             ("new   params + prior w_never", wn_prior, 0.175, 0.390, 7.5, 5.3),
             ("new   params + new   w_never", wnever, 0.175, 0.390, 7.5, 5.3)]
    for lab, wn_, cw, dw, cmu, dmu in steps:
        PARAMS["cases"].update(w_slow_mean=cw, mu1_med=cmu)
        PARAMS["deaths"].update(w_slow_mean=dw, mu1_med=dmu)
        out = {}
        for m in ("cases", "deaths"):
            rr = np.random.default_rng(SEED + 7)
            rz = run(m, wn_, rr, verbose=False)
            out[m] = dict(unreported=float(np.median(rz["unrep"])),
                          still4=float(np.median(rz["still"][4])),
                          recoverable=float(sum(np.median(rz["late"][k]) for k in range(1, 5))))
        decomp[lab.strip()] = out
        print(f"  {lab}: " + "  |  ".join(
            f"{m} unrep {out[m]['unreported']:.4f} still+4 {out[m]['still4']:.4f} "
            f"recov {out[m]['recoverable']:.4f}" for m in ("cases", "deaths")))
    for m in PARAMS:
        PARAMS[m].update(saved[m])

    # ------------------------------------------------------- implied counts ----
    print("\n=== Implied counts for the cohort week (context only) ===")
    ev = json.loads((ROOT / "reasoning/code/_late_evidence_2026-10-06.json").read_text())
    counts = {}
    for metric in ("cases", "deaths"):
        comp = ev["completion"][metric]["dow_completed"]
        q = summary[metric]["q"]
        M = sum(q[k] * R_MED ** (-k) for k in range(len(q)))   # steady-state multiplier
        wn_med = summary[metric]["wnever_realised_median"]
        n_true = comp / (M * (1 - wn_med))
        ontime = n_true * (1 - summary[metric]["unreported"])
        lates = [n_true * v for v in summary[metric]["late"]]
        still4 = n_true * summary[metric]["still"][3]
        perm = n_true * wn_med
        counts[metric] = dict(completed_reports=comp, M=M, n_true=n_true, on_time=ontime,
                              late=lates, still4=still4, permanent=perm)
        print(f"  {metric:6s} completed report-date flow {comp:.1f}; M={M:.3f}; "
              f"(1-w_never)={1-wn_med:.3f}  ->  N_true ~ {n_true:.0f}")
        print(f"         on time ~{ontime:.0f}; late +1..+4 ~"
              f"{' / '.join(f'{v:.0f}' for v in lates)} (total ~{sum(lates):.0f}); "
              f"still missing at +4 ~{still4:.0f}, of which ~{perm:.0f} permanently")
    print(f"  implied cohort CFR = {counts['deaths']['n_true']/counts['cases']['n_true']:.3f}")

    OUT_JSON.write_text(json.dumps(dict(
        forecast_date=str(FORECAST_DATE), info_cutoff=INFO_CUTOFF, seed=SEED,
        n_draws=N_DRAWS, params=PARAMS, r=[R_MED, R_LO90, R_HI90], p_cut=P_CUT,
        lag=[LAG_LO, LAG_HI], wnever_source=src.name,
        wnever={m: {k: v for k, v in wnever[m].items()} for m in wnever},
        frame={k: str(v) for k, v in frame.items() if k != "horizons"},
        horizons={k: str(v) for k, v in frame["horizons"].items()},
        summary=summary, sensitivity=sens, revision_attribution=attrib, week_on_week_decomposition=decomp,
        implied_counts=counts), indent=1))
    print(f"\nwrote {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
