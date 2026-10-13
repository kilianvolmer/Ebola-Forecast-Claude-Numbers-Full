#!/usr/bin/env python3
"""
Late-reporting (backfill) nowcast for the most recent reporting week.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-10-13.

Writes forecasts/future_underreporting/2026-10-13_full.csv (18 rows, DRC only).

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
Evidence arithmetic: reasoning/code/late_reporting_evidence_2026-10-13.py
Write-up:            reasoning/2026-10-13_future-underreporting-full.md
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
OUT_CSV = ROOT / "forecasts/future_underreporting/2026-10-13_full.csv"
OUT_JSON = ROOT / "reasoning/code/_late_params_2026-10-13.json"
EVIDENCE_JSON = ROOT / "reasoning/code/_late_evidence_2026-10-13.json"

FORECAST_DATE = date(2026, 10, 13)         # pipeline runtime contract
INFO_CUTOFF = "2026-10-13T01:00Z"          # shared issue time
N_DRAWS = 400_000
SEED = 20261013

# =====================================================================
# JUDGEMENT CALLS  (each argued in reasoning/2026-10-13_future-underreporting-full.md)
# =====================================================================

# Values carried from the 2026-10-06 run, for the attribution block below.
PRIOR = dict(cases=dict(w_slow=0.175, mu1=7.5), deaths=dict(w_slow=0.390, mu1=5.3))

PARAMS = {
    "cases": dict(
        # --- mu1: routine onset -> detection -> confirmation -> publication ---
        # 7.5 d at the 2026-10-06 run -> 7.9 d.  The congestion gauge has reversed
        # BACK UP and is now at its series maximum: pending pool (suspected cases in
        # isolation) weekly mean 843.8 -> 962.8 (+14.1%) while weekly confirmations
        # fell 487 -> 427.9 (-12.1%), so stock/confirmations runs
        # 1.900 -> 2.194 -> 1.733 -> 2.250.  A pool growing while output falls is the
        # clean "queue lengthening" signature -- cleaner than last week's turn-up,
        # which was ambiguous between discharge and re-acceleration.  Every one of
        # the cohort week's six isolation readings (890/1066/980/950/946/945) is above
        # the whole preceding plateau (~760-890).  Geographic expansion also continues:
        # 64 -> 65 of 167 affected health zones (ECDC, page updated 2026-10-12).
        # Brakes (why +0.4 d and not more):
        #  - one week of movement in an indirectly identified parameter (Beesley 2022);
        #    the same gauge said the opposite one week ago;
        #  - the pool's four leading readings come from the direct INSP parser that was
        #    returning degenerate values on N141-N147, so the series is single-sourced;
        #  - 3 of the 27 calendar days to the anchor carry no usable confirmed value
        #    (2026-10-03, 10-07, 10-08), so both numerator and denominator are noisier.
        mu1_med=7.9, mu1_lo90=6.0, mu1_hi90=10.8, c1=0.65,
        # --- mu2: retrospective / batch pathway --- held; no new evidence on its length
        mu2_med=24.0, mu2_lo90=15.0, mu2_hi90=36.0, c2=0.50,
        # --- w_slow: weight on the lumpy retrospective pathway ---
        # 0.175 -> 0.180, a small rise, and the sd is widened 0.082 -> 0.088.
        # The dispersion statistic that drove the last two runs has lost almost all
        # power: only n = 3 genuine single-day case increments exist in the cohort week
        # (62 / 63 / 64 on 10-05, 10-06, 10-10), so the raw CV of 0.016 is an artefact
        # of three near-identical numbers, not evidence of a smooth pipeline.  Against
        # that, the pipeline is visibly PULSING at weekly scale: flow 383 -> 487 -> 428
        # while the queue ran 2.194 -> 1.733 -> 2.250, i.e. one discharge week followed
        # by one rebuild week.  Weekly-scale batchiness is exactly what w_slow carries.
        # Brake (why only +0.005): the vintage step is CLEAN again -- 0 restatements
        # across 31 cells documented by the 2026-10-06 run, including every isolation
        # cell that run saw restated -- and no new INSP sitrep re-issue
        # (outdated_INSP_reports.csv still has 5 entries, the last moved 2026-10-05).
        # The directly visible retrospective channel that justified last week's brake
        # did not fire again.
        w_slow_mean=0.180, w_slow_sd=0.088,
    ),
    "deaths": dict(
        # 5.3 -> 5.6 d: the same queue reversal, same brakes, same proportional move.
        mu1_med=5.6, mu1_lo90=3.3, mu1_hi90=8.3, c1=0.70,
        mu2_med=20.5, mu2_lo90=13.0, mu2_hi90=31.5, c2=0.55,
        # 0.390 -> 0.415 (sd 0.108 -> 0.115), giving back last week's cut in full.
        # (i) The cohort week's deaths cannot be resolved into days across 10-07..10-09:
        #     that three-day block carries +110 deaths = 36.7/day against flanking
        #     single days of +27 (10-06) and +21 (10-10), a 36% elevation.  A
        #     flag-level death day inside the block cannot be excluded, and with n = 3
        #     genuine single-day increments the batch detector is at its lowest power
        #     in the series.  The case block is by contrast flat (62.0/day against 63
        #     and 64), which is why only the death channel is moved for this reason.
        # (ii) Both death-attribution brakes stopped improving.  The resolved-outcome
        #     CFR is flat across the cohort week (0.6499 / 0.6491 / 0.6495 / 0.6486 /
        #     0.6479) after four weeks of steady decline, and the unresolved share is
        #     flat (0.2580 -> 0.2546) rather than falling.
        # (iii) The apparent-CFR drift flipped sign twice in two weeks
        #     (-0.000190/day to 2026-10-04, then +0.000133/day to 2026-10-10) instead
        #     of continuing to flatten.
        # Brakes: the detector still flags 0.0% of mass at both 4 and 8 weeks and the
        # last flagged dump is 81 days old; the vintage step is clean; the weekly d:c
        # ratio is stable (0.501 / 0.460 / 0.501; 4-week pooled 0.4810).
        w_slow_mean=0.415, w_slow_sd=0.115,
    ),
}

# --- within-week occurrence growth r (weekly factor) -------------------------
# Report-date weekly ratios on cases are 0.830, 0.806, 1.272, then 0.770 (the last
# completed from 6/7 days).  Like-for-like Mon..Fri, which needs no completion at
# all, is 311/326 = 0.954 on cases and 167/156 = 1.071 on deaths.  The 2026-10-04
# week now looks like a DISCHARGE week (the queue fell to 1.733 and has rebuilt to
# 2.250), so the raw 0.770 overstates any decline in occurrence.  Over two weeks
# 383 -> 487 -> 427.9 is flat-to-down; over four weeks against the four before,
# 443.2 / 559.25 = 0.793, i.e. about 0.944 per week.  r = 0.96 splits those readings
# -- mildly declining, not the 0.77 the latest raw ratio implies.  The headline moves
# by <= 0.005 across the whole band (sensitivity block below).
R_MED, R_LO90, R_HI90 = 0.96, 0.83, 1.11

# --- report availability -----------------------------------------------------
# Day 0 = Mon 2026-10-05.  The feed reaches Sat 2026-10-10 (INSP N149), so only the
# closing Sunday 2026-10-11 is unobserved -- one missing day, against two last run.
# Sitrep numbering runs N143 = 10-04 ... N149 = 10-10, one number per day, so
# N150 = 2026-10-11 is expected; and all three Sundays in the 2026-09-14..2026-10-10
# window (09-20, 09-27, 10-04) carry usable confirmed values.  Against that,
# 2026-10-03 has no row at all (a genuine publication/ingest gap, the first in this
# series) and the 10-07 / 10-08 sitreps existed but failed to parse on the headline
# columns.  Hence 0.90 on a Sunday cut, 0.10 on the week closing at Saturday 10-10.
P_CUT = {6: 0.90, 5: 0.10}                # horizon-0 data-cut day -> probability
LAG_LO, LAG_HI = 0.5, 2.0                 # publication lag L ~ U(lo, hi) days, carried

# --- permanent never-captured fraction: IMPORTED, not fitted -----------------
# Prefer a same-date file from the dedicated undercount estimator if it exists;
# otherwise fall back to the newest in-repo one and inflate its sd for staleness.
# (Five other forecasting agents run concurrently in this tree, so which file is
# present is resolved AT RUN TIME and recorded in the output below and in the
# write-up.)
WNEVER_SRC_PREFERRED = "2026-10-13_full.csv"
WNEVER_SRC_FALLBACK = "2026-10-06_full.csv"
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
    cws = cwe - timedelta(days=6)
    # Two different observabilities, and the distinction matters this week:
    #  n_flow_obs    = days of the week's FLOW recovered by differencing the cumulative
    #                  counter (the counter spans cws-1 .. anchor_date)
    #  n_resolved    = days that carry a usable cumulative confirmed value, i.e. days
    #                  that can be resolved into a single-day increment
    n_flow_obs = max(0, min((anchor_date - cws).days + 1, 7))
    n_resolved = sum(1 for k, c_, d_ in cum
                     if cws <= k <= cwe and (c_ is not None or d_ is not None))
    return dict(anchor_date=anchor_date, anchor_cases=anchor_cases,
                anchor_deaths=anchor_deaths, current_week_ending=cwe,
                n_flow_obs=n_flow_obs, n_resolved=n_resolved,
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
                                    inflation=infl)
    return out


def load_wnever(anchor_date):
    """Import the permanent never-captured fraction from the dedicated estimator."""
    src = UNDERREP_DIR / WNEVER_SRC_PREFERRED
    if not src.exists():
        src = UNDERREP_DIR / WNEVER_SRC_FALLBACK
    if not src.exists():
        src = sorted(UNDERREP_DIR.glob("*_full.csv"))[-1]
    return src, read_wnever_file(src, anchor_date)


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
          f"{frame['current_week_ending']}: {frame['n_flow_obs']}/7 days of FLOW observed "
          f"by cumulative differencing, {frame['n_resolved']}/7 resolvable into "
          f"single-day increments)")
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
                               mean_delay_lo90=float(np.percentile(r_["md"], 5)),
                               mean_delay_hi90=float(np.percentile(r_["md"], 95)),
                               q=r_["qs"],
                               C_med=[float(np.median(r_["C"][k])) for k in range(5)])

    # ------------------------------------------------ sensitivity of the headline
    print("\n=== Sensitivity of unreported_this_week ===")
    sens = {}
    for metric in ("cases", "deaths"):
        line = []
        for rv in (R_LO90, R_MED, R_HI90):
            rr = np.random.default_rng(SEED + 1)
            line.append((f"r={rv}", float(np.median(
                run(metric, wnever, rr, r_override=rv, verbose=False)["unrep"]))))
        for cv, lab in ((6, "cut=day6 certain (Sun 10-11 report)"),
                        (5, "cut=day5 (Sat 10-10, the feed's last day)")):
            rr = np.random.default_rng(SEED + 2)
            line.append((lab, float(np.median(
                run(metric, wnever, rr, cut0_override=cv, verbose=False)["unrep"]))))
        sens[metric] = dict(line)
        print(f"  {metric:6s} " + "   ".join(f"{k}: {v:.3f}" for k, v in line))

    # -------- attribution: what each piece of this week's revision is worth -----
    # All variants share one RNG stream (seed SEED+7) so only the DIFFERENCES are
    # meaningful; their absolute level sits a little off the published medians, which
    # use the main run's stream.
    print("\n=== What this week's parameter revision is worth on the headline ===")
    saved = {m: dict(PARAMS[m]) for m in PARAMS}
    variants = [
        ("published                          ", 0.180, 0.415, 7.9, 5.6),
        ("w_slow held at 2026-10-06 (no rise) ", 0.175, 0.390, 7.9, 5.6),
        ("mu1 held at 2026-10-06 (no rise)    ", 0.180, 0.415, 7.5, 5.3),
        ("2026-10-06 params held entirely     ", 0.175, 0.390, 7.5, 5.3),
        ("full reversion to 2026-09-29 params ", 0.195, 0.415, 7.8, 5.5),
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
    # -> (new params, whichever file this run actually imported).  The first should
    # reproduce the 2026-10-06 published medians closely, which validates that the
    # only differences between the two runs are the parameters, the imported w_never
    # and the horizon-0 mixture.
    print("\n=== Week-on-week decomposition (shared RNG stream; deltas are the point) ===")
    prior_src = UNDERREP_DIR / "2026-10-06_full.csv"
    wn_prior = read_wnever_file(prior_src, frame["anchor_date"])
    decomp = {}
    steps = [("prior params + 10-06 w_never", wn_prior, 0.175, 0.390, 7.5, 5.3),
             ("new   params + 10-06 w_never", wn_prior, 0.180, 0.415, 7.9, 5.6),
             (f"new   params + {src.name[:10]} w_never", wnever, 0.180, 0.415, 7.9, 5.6)]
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
    ev = json.loads(EVIDENCE_JSON.read_text())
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
        n_draws=N_DRAWS, params=PARAMS, prior_params=PRIOR,
        r=[R_MED, R_LO90, R_HI90], p_cut=P_CUT,
        lag=[LAG_LO, LAG_HI], wnever_source=src.name,
        wnever={m: {k: v for k, v in wnever[m].items()} for m in wnever},
        frame={k: str(v) for k, v in frame.items() if k != "horizons"},
        horizons={k: str(v) for k, v in frame["horizons"].items()},
        summary=summary, sensitivity=sens, revision_attribution=attrib,
        week_on_week_decomposition=decomp, implied_counts=counts), indent=1))
    print(f"\nwrote {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
