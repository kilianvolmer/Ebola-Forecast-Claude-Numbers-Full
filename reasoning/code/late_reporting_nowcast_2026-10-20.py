#!/usr/bin/env python3
"""
Late-reporting (backfill) nowcast for the most recent reporting week.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-10-20.

Writes forecasts/future_underreporting/2026-10-20_full.csv (18 rows, DRC only).

MODEL
-----
For an event (case by symptom-onset date, death by date of death) occurring on day
i of the cohort week, the delay from occurrence to FIRST appearance in an INSP
sitrep is a two-component mixture over events that are EVER reported:

    delay ~ (1 - w_slow) * Gamma(mean mu1, CV c1)      routine detect->confirm->publish
          +      w_slow  * Gamma(mean mu2, CV c2)      retrospective / batch pathway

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
Evidence arithmetic: reasoning/code/late_reporting_evidence_2026-10-20.py
Write-up:            reasoning/2026-10-20_future-underreporting-full.md
Interpreter:         /usr/bin/python3.13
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
OUT_CSV = ROOT / "forecasts/future_underreporting/2026-10-20_full.csv"
OUT_JSON = ROOT / "reasoning/code/_late_params_2026-10-20.json"

FORECAST_DATE = date(2026, 10, 20)         # pipeline runtime contract
INFO_CUTOFF = "2026-10-20T01:00Z"          # shared issue time
N_DRAWS = 400_000
SEED = 20261020

# =====================================================================
# JUDGEMENT CALLS  (each argued in reasoning/2026-10-20_future-underreporting-full.md)
# =====================================================================

# Values carried from the 2026-10-13 run, for the attribution block below.
PRIOR = dict(cases=dict(w_slow=0.180, mu1=7.9), deaths=dict(w_slow=0.415, mu1=5.6))
PRIOR_R = 0.96
PRIOR_P_CUT = {6: 0.90, 5: 0.10}

PARAMS = {
    "cases": dict(
        # --- mu1: routine onset -> detection -> confirmation -> publication ---
        # 7.9 d at the 2026-10-13 run -> 7.6 d.  A PARTIAL give-back of last week's
        # +0.4 d, because the reading that justified it is now known to have been an
        # artefact AND the gauge has since moved the other way:
        #   * the 2026-10-13 run read the week ending 2026-10-11 at stock/confirmations
        #     = 2.250, "a series maximum".  With the week now fully bounded the TRUE
        #     value is 953.1 / 463 = 2.059 -- it OVERSTATED the ratio by +9.3%, because
        #     its day-of-week completion under-completed the denominator by 7.6% and
        #     its n=6 isolation mean missed the low Sunday reading (895).
        #   * this week, measured on two complete weeks with no completion bias at
        #     either end, the gauge FALLS to 917.1 / 486 = 1.887: pool -3.8% while
        #     confirmations +5.0%.  Both halves move the converting way.
        #   * the four-week path 2.194 -> 1.727 -> 2.059 -> 1.887 has no trend; it
        #     oscillates about ~1.97.
        # Brakes (why 7.6 and not a full revert to 7.5):
        #   * the LEVEL is still far above the Aug/early-Sep plateau (1.100 / 1.405 /
        #     1.531 / 1.388), so the pipeline is structurally more congested than it
        #     was, even though it is not getting worse;
        #   * geographic expansion continued and crossed into an EIGHTH province:
        #     65 of 167 health zones / 7 provinces (ECDC page, 12 Oct) -> 66 of 178 /
        #     8 provinces incl. North Ubangi (ECDC page, updated 19 Oct 14:35).  Newly
        #     affected peripheral zones have longer pathways;
        #   * Beesley et al. (2022) counsel against chasing one week of movement in an
        #     indirectly identified parameter -- which cuts against a full revert just
        #     as it cut against last week's rise.
        # Band narrowed slightly (6.0-10.8 -> 5.8-10.2): the gauge is now measured on
        # complete weeks at BOTH ends, so one source of noise in it is gone.
        mu1_med=7.6, mu1_lo90=5.8, mu1_hi90=10.2, c1=0.65,
        # --- mu2: retrospective / batch pathway --- held; no new evidence on its length
        mu2_med=24.0, mu2_lo90=15.0, mu2_hi90=36.0, c2=0.50,
        # --- w_slow: weight on the lumpy retrospective pathway ---
        # 0.180 -> 0.172, and the sd narrows 0.088 -> 0.078.
        # The dispersion statistic has FULL POWER for the first time in three weeks
        # (n = 7 genuine consecutive-day increments; it was n = 3 last run, n = 5 the
        # run before), and it decomposes cleanly:
        #   raw case CV 0.245 -- the 2nd highest in the series -- but the entire
        #   elevation is the Sat +40 / Sun +97 split, and that PAIR sums to 137 over
        #   two days = 68.5/day against a week mean of 69.4/day, i.e. -1.3%: the
        #   weekend carries exactly its share and the spike is a REDISTRIBUTION of
        #   publication timing inside the weekend, not extra mass.  Merge the two days
        #   and the CV is 0.060 -- the LOWEST in this series (previous low 0.113).
        #   A 1-day-scale cadence effect is below the resolution of a weekly PMF, so
        #   it is recorded but not parameterised; what it leaves behind is the
        #   smoothest Mon-Fri ascertainment signal the series has produced.
        # Supporting cuts: the vintage step is clean for a SECOND consecutive week
        # (34 documented cells / aggregates, 0 restatements), and there has been no
        # new INSP sitrep re-issue for two weeks (outdated_INSP_reports.csv still 5
        # entries, last moved 2026-10-05, 15 days ago).
        # Floor (why only -0.008, and why not to the series low):
        #   * a retrospective ingest channel is demonstrably LIVE -- 2026-10-03, which
        #     the 2026-10-13 run recorded as "no row at all", has since been
        #     back-filled (8544 / 4114).  It changed no week total (487 / 224 both
        #     vintages), so it added no mass, but it proves the feed revises;
        #   * the 2026-10-07 / 10-08 confirmed cells were NEVER back-filled even now
        #     that the week is closed -- that resolution loss is permanent;
        #   * ECDC, verbatim and still current: "Data reported by DRC on confirmed
        #     cases and deaths are under continuous review and harmonisation."
        w_slow_mean=0.172, w_slow_sd=0.078,
    ),
    "deaths": dict(
        # 5.6 -> 5.4 d: the same gauge correction, the same brakes, the same
        # proportional move as the case channel.
        mu1_med=5.4, mu1_lo90=3.2, mu1_hi90=8.0, c1=0.70,
        mu2_med=20.5, mu2_lo90=13.0, mu2_hi90=31.5, c2=0.55,
        # 0.415 -> 0.392 (sd 0.115 -> 0.108): most of last week's +0.025 given back.
        # (i) The specific risk the 2026-10-13 run priced DID NOT MATERIALISE.  It
        #     raised death w_slow because the unresolvable 2026-10-07..09 block ran at
        #     36.7 deaths/day against flanking single days of +27 and +21, and a
        #     flag-level day inside it could not be excluded.  The week is now fully
        #     bounded at 233 deaths (vs the 219.8 that run completed it to, +6.0%),
        #     and the extra mass is NOT lumped: the largest testable day in that week
        #     is Sun 2026-10-11 at +45, ratio ~1.5 to its trailing median, below the
        #     detector threshold; this cohort week's maximum is +41, ratio 1.323.  The
        #     detector still flags 0.0% of mass at 4 and 8 weeks and the last flagged
        #     dump is 88 days old.
        # (ii) Both death-attribution brakes RESUMED improving after the flat week
        #     that justified last week's rise.  Across the cohort week the
        #     resolved-outcome CFR deaths/(deaths+recovered) fell 0.6471 -> 0.6435
        #     (-0.0037) and the unresolved share of confirmed cases fell
        #     0.2533 -> 0.2513.  Outcomes are being recorded faster again.
        # (iii) Weekend-merged death CV is 0.110 against an 8-week median of 0.160.
        # Floor (why 0.392 and not back to 0.390 or below):
        #   * the 10-07 / 10-08 cells were never back-filled, so that three-day block
        #     is PERMANENTLY untestable -- the risk is retired as unrealised in
        #     aggregate, not resolved;
        #   * the weekly d:c ratio dipped to 0.455, the lowest of the last six weeks
        #     (0.497 / 0.467 / 0.501 / 0.460 / 0.503 / 0.455; 4-week pooled 0.4783),
        #     which is consistent with deaths lagging cases this week;
        #   * the structural floor: 59% of confirmed Ebola deaths occur OUTSIDE an ETU
        #     (CDC MMWR 75(35), 10 Sep 2026), so death ascertainment keeps a heavier
        #     retrospective pathway than case confirmation in any week.
        w_slow_mean=0.392, w_slow_sd=0.108,
    ),
}

# --- within-week occurrence growth r (weekly factor) -------------------------
# Every reading below is now measured on COMPLETE weeks at both ends -- the
# completion bias that depressed the last two runs' recent weeks is gone.
#   week-on-week   cases 486/463 = 1.050     deaths 221/233 = 0.948
#   Mon-Fri l-f-l  cases 349/311 = 1.122     deaths 155/167 = 0.928
#   two-week       cases 486/487 = 0.998 -> 0.999/wk   deaths 0.993/wk
#   four-on-four   cases 1819/2149 = 0.846 -> 0.959/wk  deaths 0.954/wk
# The one-week case view says rising, the medium and long views say mildly
# declining.  r = 0.99 splits them; it is UP from 0.96 only because the artefact
# that made the last two weeks look weak has been removed.  The headline moves by
# <= 0.006 across the whole band (sensitivity block below), so this is a soft
# judgement for the CSV and a hard one only for the implied-count arithmetic.
R_MED, R_LO90, R_HI90 = 0.99, 0.86, 1.13

# --- report availability -----------------------------------------------------
# Day 0 = Mon 2026-10-12.  THIS WEEK THE COHORT WEEK IS FULLY OBSERVED: the feed
# carries all seven days 10-12 .. 10-18, and the report that closes the week --
# INSP sitrep N157 dated 2026-10-18, https://insp.cd/sitrep-n157-mve-bdbv-18-10-2026/
# -- is IN the repository (cases 9552, deaths 4602).  anchor_date EQUALS
# current_week_ending for the first time in this series.  So the horizon-0 data cut
# is day 6 - L with CERTAINTY and the 0.90/0.10 (last run) and 0.88/0.08/0.04 (the
# run before) mixtures over an unobserved closing day are both retired.  This is the
# single largest structural change in the run: it removes the dominant
# interval-widening term, which the 2026-10-13 run measured at up to 0.020 (cases) /
# 0.030 (deaths) between its extremes.
P_CUT = {6: 1.00}                         # horizon-0 data-cut day -> probability
LAG_LO, LAG_HI = 0.5, 2.0                 # publication lag L ~ U(lo, hi) days, carried

# --- permanent never-captured fraction: IMPORTED, not fitted -----------------
# Prefer a same-date file from the dedicated undercount estimator if it exists;
# otherwise fall back to the newest in-repo one and inflate its sd for staleness.
# (Five other forecasting agents run concurrently in this tree, so which file is
# present is resolved AT RUN TIME and recorded in the output below and in the
# write-up, pinned by md5.)
WNEVER_SRC_PREFERRED = "2026-10-20_full.csv"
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
    cwe = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
    assert cwe.weekday() == 6 and cwe <= FORECAST_DATE
    cws = cwe - timedelta(days=6)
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
                                    inflation=infl, lo90=float(r["lo90"]),
                                    hi90=float(r["hi90"]))
    return out


def load_wnever(anchor_date):
    """Import the permanent never-captured fraction from the dedicated estimator."""
    src = UNDERREP_DIR / WNEVER_SRC_PREFERRED
    if not src.exists():
        src = sorted(UNDERREP_DIR.glob("*_full.csv"))[-1]
    md5 = hashlib.md5(src.read_bytes()).hexdigest()
    return src, md5, read_wnever_file(src, anchor_date)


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


def draw_cut0(rng, n, pcut=None):
    """Horizon-0 data-cut day, drawn from the supplied cut-day distribution."""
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


def run(metric, wnever, rng, params=None, r_override=None, cut0_override=None,
        pcut_override=None, verbose=True):
    p = params or PARAMS[metric]
    n = N_DRAWS

    mu1 = lognormal_draws(rng, p["mu1_med"], p["mu1_lo90"], p["mu1_hi90"], n)
    mu2 = lognormal_draws(rng, p["mu2_med"], p["mu2_lo90"], p["mu2_hi90"], n)
    w_slow = beta_draws(rng, p["w_slow_mean"], p["w_slow_sd"], n)
    wn = beta_draws(rng, wnever[metric]["mean"], wnever[metric]["sd"], n)
    r = (lognormal_draws(rng, R_MED, R_LO90, R_HI90, n) if r_override is None
         else np.full(n, float(r_override)))
    lag = rng.uniform(LAG_LO, LAG_HI, n)
    if cut0_override is not None:
        cut0_day = np.full(n, float(cut0_override))
    else:
        cut0_day = draw_cut0(rng, n, pcut_override)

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

    return dict(C=C, unrep=unrep, late=late, still=still, wn=wn, md=md,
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


def main():
    rng = np.random.default_rng(SEED)
    frame = load_frame()
    src, md5, wnever = load_wnever(frame["anchor_date"])

    print(f"forecast_date        = {FORECAST_DATE}   (info cutoff {INFO_CUTOFF})")
    print(f"anchor_date          = {frame['anchor_date']}  cases {frame['anchor_cases']}  "
          f"deaths {frame['anchor_deaths']}")
    print(f"current_week_ending  = {frame['current_week_ending']}  "
          f"(cohort {frame['current_week_ending'] - timedelta(days=6)} .. "
          f"{frame['current_week_ending']}: {frame['n_flow_obs']}/7 days of FLOW observed "
          f"by cumulative differencing, {frame['n_resolved']}/7 resolvable into "
          f"single-day increments)")
    print(f"anchor_date == current_week_ending ? "
          f"{frame['anchor_date'] == frame['current_week_ending']}  "
          f"-> horizon-0 report is DIRECTLY OBSERVED; P(cut day) = {P_CUT}")
    print("horizons             = "
          + "  ".join(f"+{k} {frame['horizons'][k]}" for k in range(1, 5)))
    print(f"w_never imported from forecasts/underreporting/{src.name} (md5 {md5})")
    print(f"   its anchor {wnever['cases']['anchor']}, {wnever['cases']['stale_days']} d behind "
          f"this run's anchor; sd inflation x{wnever['cases']['inflation']:.3f}; "
          f"medians cases {wnever['cases']['mean']:.3f} deaths {wnever['deaths']['mean']:.3f}")
    print(f"draws = {N_DRAWS}  seed = {SEED}  r = {R_MED} (90% {R_LO90}-{R_HI90})")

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
        print(f"         bridge: still_+4 {sl[3]:.3f} = permanent (imported, realised median) "
              f"{np.median(r_['wn']):.3f} + pipeline-beyond-+4 {sl[3]-np.median(r_['wn']):.3f}")
        summary[metric] = dict(unreported=u, late=lt, still=sl, recoverable=recoverable,
                               wnever_realised_median=float(np.median(r_["wn"])),
                               mean_delay_median=float(np.median(r_["md"])),
                               mean_delay_lo90=float(np.percentile(r_["md"], 5)),
                               mean_delay_hi90=float(np.percentile(r_["md"], 95)),
                               q=r_["qs"],
                               C_med=[float(np.median(r_["C"][k])) for k in range(5)],
                               unrep_lo90=float(np.percentile(r_["unrep"], 5)),
                               unrep_hi90=float(np.percentile(r_["unrep"], 95)),
                               unrep_lo50=float(np.percentile(r_["unrep"], 25)),
                               unrep_hi50=float(np.percentile(r_["unrep"], 75)))

    # ------------------------------------------------ sensitivity of the headline
    print("\n=== Sensitivity of unreported_this_week (common RNG stream) ===")
    sens = {}
    for label, kw in (("r = 0.86", dict(r_override=0.86)),
                      ("r = 0.99 (published)", dict(r_override=0.99)),
                      ("r = 1.13", dict(r_override=1.13)),
                      ("cut = day 6 (published, certain)", dict(cut0_override=6)),
                      ("cut = day 5 (counterfactual)", dict(cut0_override=5)),
                      ("last run's 0.90/0.10 cut mixture", dict(pcut_override=PRIOR_P_CUT))):
        g = np.random.default_rng(SEED + 7)
        row = {}
        for metric in ("cases", "deaths"):
            row[metric] = float(np.median(run(metric, wnever, g, verbose=False, **kw)["unrep"]))
        sens[label] = row
        print(f"  {label:38s} cases {row['cases']:.4f}   deaths {row['deaths']:.4f}")

    # ------------------------------- attribution of this week's parameter revision
    print("\n=== Attribution of the 2026-10-13 -> 2026-10-20 parameter revision ===")
    attrib = {}
    variants = {
        "published (this run)": {},
        "w_slow held at 2026-10-13": {m: dict(PARAMS[m], w_slow_mean=PRIOR[m]["w_slow"])
                                      for m in PARAMS},
        "mu1 held at 2026-10-13": {m: dict(PARAMS[m], mu1_med=PRIOR[m]["mu1"])
                                   for m in PARAMS},
        "2026-10-13 params entirely": {m: dict(PARAMS[m], w_slow_mean=PRIOR[m]["w_slow"],
                                               mu1_med=PRIOR[m]["mu1"]) for m in PARAMS},
    }
    for label, pset in variants.items():
        g = np.random.default_rng(SEED + 7)
        row = {}
        for metric in ("cases", "deaths"):
            row[metric] = float(np.median(
                run(metric, wnever, g, params=pset.get(metric), verbose=False)["unrep"]))
        attrib[label] = row
        base = attrib["published (this run)"]
        print(f"  {label:32s} cases {row['cases']:.4f} ({row['cases']-base['cases']:+.4f})"
              f"   deaths {row['deaths']:.4f} ({row['deaths']-base['deaths']:+.4f})")
    # and the structural change: the horizon-0 cut is now certain
    g = np.random.default_rng(SEED + 7)
    full_prior = {}
    for metric in ("cases", "deaths"):
        pset = dict(PARAMS[metric], w_slow_mean=PRIOR[metric]["w_slow"],
                    mu1_med=PRIOR[metric]["mu1"])
        full_prior[metric] = float(np.median(
            run(metric, wnever, g, params=pset, r_override=PRIOR_R,
                pcut_override=PRIOR_P_CUT, verbose=False)["unrep"]))
    print(f"  {'2026-10-13 params + r + cut mixture':32s} cases {full_prior['cases']:.4f} "
          f"({full_prior['cases']-attrib['published (this run)']['cases']:+.4f})"
          f"   deaths {full_prior['deaths']:.4f} "
          f"({full_prior['deaths']-attrib['published (this run)']['deaths']:+.4f})")
    attrib["2026-10-13 params + r + cut mixture"] = full_prior

    # --------------------------------------- week-on-week decomposition of the move
    print("\n=== Week-on-week decomposition (prior params/prior w_never -> published) ===")
    prior_wn_src = UNDERREP_DIR / "2026-10-13_full.csv"
    prior_wn = read_wnever_file(prior_wn_src, frame["anchor_date"])
    decomp = {}
    for label, (pset, wnset, rr, pc) in {
        "prior params + prior w_never": (
            {m: dict(PARAMS[m], w_slow_mean=PRIOR[m]["w_slow"], mu1_med=PRIOR[m]["mu1"])
             for m in PARAMS}, prior_wn, PRIOR_R, PRIOR_P_CUT),
        "new params/r/cut + prior w_never": ({}, prior_wn, None, None),
        "new params/r/cut + new w_never": ({}, wnever, None, None),
    }.items():
        g = np.random.default_rng(SEED + 11)
        row = {}
        for metric in ("cases", "deaths"):
            out = run(metric, wnset, g, params=pset.get(metric), r_override=rr,
                      pcut_override=pc, verbose=False)
            row[metric] = dict(unrep=float(np.median(out["unrep"])),
                               still4=float(np.median(out["still"][4])),
                               recoverable=float(sum(np.median(out["late"][k])
                                                     for k in range(1, 5))))
        decomp[label] = row
        print(f"  {label:34s} cases {row['cases']['unrep']:.4f} / "
              f"{row['cases']['still4']:.4f} / {row['cases']['recoverable']:.4f}   "
              f"deaths {row['deaths']['unrep']:.4f} / {row['deaths']['still4']:.4f} / "
              f"{row['deaths']['recoverable']:.4f}")

    # ------------------------------------------------------------ implied counts
    print("\n=== Implied counts (context only; the CSV carries fractions) ===")
    # cohort-week report-date flow, from the series: no completion needed this week
    rows_daily = {date.fromisoformat(r["date"]): r for r in csv.DictReader(DAILY.open())}
    cws = frame["current_week_ending"] - timedelta(days=6)
    flow = {}
    for metric, col in (("cases", "national_cumulative_confirmed_cases"),
                        ("deaths", "national_cumulative_confirmed_deaths")):
        hi = int(rows_daily[frame["current_week_ending"]][col])
        lo = int(rows_daily[cws - timedelta(days=1)][col])
        flow[metric] = hi - lo
    print(f"  cohort-week report-date flow (7/7 observed, NO completion applied): "
          f"{flow['cases']} cases / {flow['deaths']} deaths")
    implied = {}
    for metric in ("cases", "deaths"):
        q = summary[metric]["q"]
        M = sum(q[k] * R_MED ** (-k) for k in range(len(q)))
        onem = 1 - summary[metric]["wnever_realised_median"]
        n_true = flow[metric] / (M * onem)
        lt = summary[metric]["late"]
        print(f"  {metric:6s} M = sum_k q_k r^-k = {M:.3f}; (1-w_never) median = {onem:.3f}"
              f"  ->  N_true(cohort week) ~ {n_true:.0f}")
        print(f"         on time ~{n_true*(1-summary[metric]['unreported']):.0f}; late +1..+4 ~"
              + " / ".join(f"{n_true*v:.0f}" for v in lt)
              + f"  (total late ~{n_true*sum(lt):.0f});"
              f" still missing at +4 ~{n_true*summary[metric]['still'][3]:.0f}, of which "
              f"~{n_true*summary[metric]['wnever_realised_median']:.0f} permanently")
        implied[metric] = dict(M=M, n_true=n_true, flow=flow[metric],
                               late_counts=[n_true * v for v in lt],
                               ontime=n_true * (1 - summary[metric]["unreported"]))
    print(f"  implied CFR on the true cohorts: "
          f"{implied['deaths']['n_true']/implied['cases']['n_true']:.3f} "
          f"(benchmark true-infection CFR p_bench = 0.390 carried from "
          f"reasoning/2026-09-15_underreporting-full.md)")

    OUT_JSON.write_text(json.dumps(dict(
        forecast_date=str(FORECAST_DATE), info_cutoff=INFO_CUTOFF, seed=SEED,
        draws=N_DRAWS, params=PARAMS, r=[R_MED, R_LO90, R_HI90], p_cut=P_CUT,
        lag=[LAG_LO, LAG_HI], frame={k: str(v) for k, v in frame.items()},
        wnever_source=src.name, wnever_md5=md5, wnever=wnever,
        summary=summary, sensitivity=sens, attribution=attrib, decomposition=decomp,
        implied=implied), indent=1, default=str))
    print(f"\nwrote {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
