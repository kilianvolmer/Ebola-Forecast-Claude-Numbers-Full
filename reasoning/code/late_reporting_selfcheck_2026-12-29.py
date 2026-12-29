#!/usr/bin/env python3
"""
=====================================================================
late_reporting_selfcheck_2026-12-29.py
=====================================================================
Independent validation of forecasts/future_underreporting/2026-12-29_full.csv.

It does not import the nowcast.  It re-reads the published CSV, the measured
evidence JSON and the recorded parameters JSON, re-derives the frame from
data/processed/ and the calendar, and RE-IMPLEMENTS the delay model from the
parameters file on a FRESH seed -- including the horizon-0 cut, the
cohort-week Christmas term and the New Year catch-up term -- to confirm that
the published quantiles are what the documented model produces.

Check groups:
  A  file shape: header, row count, country, metric x quantity x horizon grid
  B  frame re-derived from the series and the calendar
  C  horizon labels and horizon_week_ending arithmetic
  D  every value a 3-decimal fraction in [0, 1]
  E  quantile columns ascending on every row
  F  still_unreported non-increasing in k and <= unreported_this_week at ALL
     19 quantile levels
  G  independent re-implementation: pathwise identities, pathwise monotone
     C_k, published quantiles reproduced, median identities within tolerance,
     and every named parameter re-derived from its own components
  H  the eventually-reported denominator is in force (w_never touches nothing)
  I  every current-outbreak figure in the parameters file re-derived from the
     repository
  J  evidence and parameter files describe the same week and the same source
     files; the measured readings recorded are the measured ones
=====================================================================
"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"
META = ROOT / "data/processed/DRC_numerical_data_daily_metadata.json"
OUTDATED = ROOT / "data/processed/outdated_INSP_reports.csv"
CSV = ROOT / "forecasts/future_underreporting/2026-12-29_full.csv"
PARAMS_JSON = ROOT / "reasoning/code/_late_params_2026-12-29.json"
EVID_JSON = ROOT / "reasoning/code/_late_evidence_2026-12-29.json"
PRIOR_CSV = ROOT / "forecasts/future_underreporting/2026-12-22_full.csv"

CASES = "national_cumulative_confirmed_cases"
DEATHS = "national_cumulative_confirmed_deaths"
RECOV = "national_cumulative_recovered_cases"
POOL = "national_suspected_cases_in_isolation"

FORECAST_DATE = date(2026, 12, 29)
N_CHECK_DRAWS = 120_000
CHECK_SEED = 777_20261229

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
          "horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,"
          "median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QCOLS = HEADER.split(",")[8:]
QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]

PASS, FAIL = [0], []


def chk(cond, label):
    if cond:
        PASS[0] += 1
    else:
        FAIL.append(label)


# --------------------------------------------------------------- loading ---
rows_raw = list(csv.DictReader(DAILY.open()))
series = {}
for r in rows_raw:
    series[date.fromisoformat(r["date"])] = {
        k: (int(v) if v not in ("", None) else None)
        for k, v in r.items() if k not in ("nom", "date")}
meta = json.loads(META.read_text())
params = json.loads(PARAMS_JSON.read_text())
evid = json.loads(EVID_JSON.read_text())
lines = CSV.read_text().rstrip("\n").split("\n")
data = list(csv.DictReader(CSV.open()))


def val(d, col):
    return series.get(d, {}).get(col)


# ============================================================ A  shape =====
chk(lines[0] == HEADER, "A: header does not match the contract byte for byte")
chk(PRIOR_CSV.read_text().split("\n")[0] == HEADER,
    "A: header differs from the 2026-12-22 deliverable")
chk(len(data) == 18, f"A: expected 18 data rows, found {len(data)}")
chk(all(r["country"] == "DRC" for r in data), "A: non-DRC row present")
chk(sorted({r["metric"] for r in data}) == ["cases", "deaths"],
    "A: metric set is not {cases, deaths}")
for m in ("cases", "deaths"):
    sub = [r for r in data if r["metric"] == m]
    chk(len(sub) == 9, f"A: {m} does not have 9 rows")
    chk(sum(r["quantity"] == "unreported_this_week" for r in sub) == 1,
        f"A: {m} unreported_this_week count != 1")
    for q in ("late_report_fraction", "still_unreported_fraction"):
        chk(sum(r["quantity"] == q for r in sub) == 4, f"A: {m} {q} count != 4")
        chk(sorted(r["horizon"] for r in sub if r["quantity"] == q)
            == ["+1", "+2", "+3", "+4"], f"A: {m} {q} horizon labels wrong")
    chk([r["horizon"] for r in sub if r["quantity"] == "unreported_this_week"]
        == ["0"], f"A: {m} unreported_this_week horizon != 0")
# row ordering identical to the previous deliverable
prior_order = [(r["metric"], r["quantity"], r["horizon"])
               for r in csv.DictReader(PRIOR_CSV.open())]
chk([(r["metric"], r["quantity"], r["horizon"]) for r in data] == prior_order,
    "A: row ordering differs from 2026-12-22_full.csv")

# ============================================================ B  frame =====
cand = [d for d in series if d <= FORECAST_DATE
        and (series[d].get(CASES) is not None or series[d].get(DEATHS) is not None)]
anchor = max(cand)
cwe = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
cws = cwe - timedelta(days=6)
chk(anchor == date(2026, 12, 25), f"B: anchor_date re-derives to {anchor}")
chk(anchor.strftime("%a") == "Fri", "B: anchor is not a Friday")
chk(val(anchor, CASES) == 14001 and val(anchor, DEATHS) == 7066,
    "B: anchor values are not 14001 / 7066")
chk(cwe == date(2026, 12, 27) and cwe.weekday() == 6,
    f"B: current_week_ending re-derives to {cwe}")
chk(cws == date(2026, 12, 21), "B: cohort_start is not 2026-12-21")
chk(anchor < cwe, "B: anchor_date is not strictly before current_week_ending")
chk((anchor - cws).days + 1 == 5, "B: the cohort week is not 5/7 in the CSV")
chk(all(r["forecast_date"] == "2026-12-29" for r in data), "B: forecast_date column")
chk(all(r["anchor_date"] == "2026-12-25" for r in data), "B: anchor_date column")
chk(all(r["current_week_ending"] == "2026-12-27" for r in data),
    "B: current_week_ending column")
# the two cohort weekend days exist as rows but carry NO confirmed values
for d in (date(2026, 12, 26), date(2026, 12, 27)):
    chk(d in series, f"B: {d} row missing")
    chk(val(d, CASES) is None and val(d, DEATHS) is None,
        f"B: {d} unexpectedly carries confirmed values")
chk(val(date(2026, 12, 26), POOL) == 229, "B: 2026-12-26 pool is not 229")
chk(val(date(2026, 12, 27), RECOV) == 3963, "B: 2026-12-27 recovered is not 3963")
chk(max(series) == date(2026, 12, 27), "B: series does not end at 2026-12-27")
# the previous cohort week has since been COMPLETED in the CSV -- the 2026-12-19
# blank that the 2026-12-22 run worked around is gone
chk(val(date(2026, 12, 19), CASES) == 13637 and val(date(2026, 12, 19), DEATHS) == 6843,
    "B: 2026-12-19 was not back-filled to 13637 / 6843")

# ============================================================ C  horizons ==
for r in data:
    if r["quantity"] == "unreported_this_week":
        chk(r["horizon_week_ending"] == "2026-12-27", "C: horizon-0 week ending")
    else:
        k = int(r["horizon"])
        chk(date.fromisoformat(r["horizon_week_ending"]) == cwe + timedelta(days=7 * k),
            f"C: horizon {r['horizon']} week ending wrong")
chk({r["horizon_week_ending"] for r in data if r["horizon"] != "0"}
    == {"2027-01-03", "2027-01-10", "2027-01-17", "2027-01-24"},
    "C: horizon week endings are not the four expected Sundays")

# ============================================================ D  values ====
for r in data:
    for c in QCOLS:
        v = r[c]
        chk(len(v.split(".")[-1]) == 3, f"D: {r['metric']}/{r['quantity']}/"
                                        f"{r['horizon']}/{c} not 3 dp")
        chk(0.0 <= float(v) <= 1.0, f"D: {c} out of [0,1]")

# ============================================================ E  ordering ==
for r in data:
    vals = [float(r[c]) for c in QCOLS]
    chk(all(vals[i] <= vals[i + 1] for i in range(len(vals) - 1)),
        f"E: quantiles not ascending on {r['metric']}/{r['quantity']}/{r['horizon']}")

# ============================================================ F  identities
for m in ("cases", "deaths"):
    unrep = {c: float(next(r for r in data if r["metric"] == m
                           and r["quantity"] == "unreported_this_week")[c])
             for c in QCOLS}
    still = {k: {c: float(next(r for r in data if r["metric"] == m
                               and r["quantity"] == "still_unreported_fraction"
                               and r["horizon"] == f"+{k}")[c]) for c in QCOLS}
             for k in range(1, 5)}
    for c in QCOLS:
        for k in range(1, 5):
            chk(still[k][c] <= unrep[c] + 1e-9,
                f"F: {m} still+{k} > unreported at {c}")
        for k in range(1, 4):
            chk(still[k + 1][c] <= still[k][c] + 1e-9,
                f"F: {m} still not non-increasing at {c} (k={k})")
    # medians satisfy the identities approximately
    late = {k: float(next(r for r in data if r["metric"] == m
                          and r["quantity"] == "late_report_fraction"
                          and r["horizon"] == f"+{k}")["median"]) for k in range(1, 5)}
    s = sum(late.values()) + still[4]["median"]
    chk(abs(s - unrep["median"]) <= 0.030,
        f"F: {m} median identity off by {s - unrep['median']:.4f}")
    for k in range(1, 5):
        imp = unrep["median"] - sum(late[j] for j in range(1, k + 1))
        chk(abs(imp - still[k]["median"]) <= 0.030,
            f"F: {m} median still+{k} identity off by {imp - still[k]['median']:.4f}")

# ===================================================== G  re-implementation
P = params["params"]
PC = params["availability"]["p_cut"]
LAG_LO = params["availability"]["lag_lo"]
LAG_HI = params["availability"]["lag_hi"]
CH_MAX = params["holiday"]["cohort_week_max"]
H_MAX = params["holiday"]["catchup_max"]
H_WEEKS = tuple(params["holiday"]["catchup_weeks"])
R_MED, R_LO, R_HI = params["r"]["med"], params["r"]["lo90"], params["r"]["hi90"]


def lognorm(rng, med, lo90, hi90, n):
    s = (np.log(hi90) - np.log(lo90)) / (2 * 1.6448536269514722)
    return np.exp(np.log(med) + s * rng.standard_normal(n))


def beta_d(rng, mean, sd, n):
    v = sd ** 2
    mm = min(max(mean, 1e-6), 1 - 1e-6)
    if v >= mm * (1 - mm):
        return np.clip(rng.normal(mean, sd, n), 1e-6, 1 - 1e-6)
    k = mm * (1 - mm) / v - 1
    return rng.beta(mm * k, (1 - mm) * k, n)


def gcdf(x, mean, cv):
    return stats.gamma.cdf(np.maximum(x, 0.0), a=1.0 / cv ** 2, scale=mean * cv ** 2)


worst_q, worst_med = 0.0, 0.0
for m in ("cases", "deaths"):
    p = P[m]
    rng = np.random.default_rng(CHECK_SEED + (0 if m == "cases" else 1))
    n = N_CHECK_DRAWS
    mu1 = lognorm(rng, p["mu1_med"], p["mu1_lo90"], p["mu1_hi90"], n)
    mu2 = lognorm(rng, p["mu2_med"], p["mu2_lo90"], p["mu2_hi90"], n)
    ws = beta_d(rng, p["w_slow_mean"], p["w_slow_sd"], n)
    r = lognorm(rng, R_MED, R_LO, R_HI, n)
    lag = rng.uniform(LAG_LO, LAG_HI, n)
    hol = rng.uniform(0.0, H_MAX, n)
    chol = rng.uniform(0.0, CH_MAX, n)
    # the horizon-0 cut mixture, re-drawn from the recorded P_CUT
    u = rng.random(n)
    cut0 = np.zeros(n)
    acc = 0.0
    for dd in sorted(PC, key=lambda x: -float(x)):
        cut0[(u >= acc) & (u < acc + PC[dd])] = float(dd)
        acc += PC[dd]
    cut0[u >= acc] = float(sorted(PC, key=lambda x: float(x))[0])

    i = np.arange(7)[:, None]
    wts = r[None, :] ** (i / 7.0)
    wts = wts / wts.sum(axis=0, keepdims=True)
    C = np.empty((5, n))
    for k in range(5):
        cut = (cut0 - chol) if k == 0 else np.full(n, 6.0 + 7.0 * k)
        cut = cut - lag
        if k in H_WEEKS:
            cut = cut - hol
        av = cut[None, :] - i
        F = ((1 - ws)[None, :] * gcdf(av, mu1[None, :], p["c1"])
             + ws[None, :] * gcdf(av, mu2[None, :], p["c2"]))
        C[k] = (wts * F).sum(axis=0)
    chk(bool(np.all(np.diff(C, axis=0) >= -1e-12)),
        f"G: {m} C_k not pathwise monotone before accumulate")
    C = np.maximum.accumulate(C, axis=0)

    unrep = 1 - C[0]
    late = {k: C[k] - C[k - 1] for k in range(1, 5)}
    still = {k: 1 - C[k] for k in range(1, 5)}

    # pathwise identities, exactly
    e1 = np.max(np.abs(unrep - (sum(late.values()) + still[4])))
    chk(e1 < 1e-9, f"G: {m} pathwise identity 1 max error {e1:.2e}")
    for k in range(1, 5):
        e2 = np.max(np.abs(still[k] - (unrep - sum(late[j] for j in range(1, k + 1)))))
        chk(e2 < 1e-9, f"G: {m} pathwise identity 2 (k={k}) max error {e2:.2e}")

    # published quantiles reproduced on a fresh seed
    def cmp(sample, quantity, horizon):
        row = next(r for r in data if r["metric"] == m
                   and r["quantity"] == quantity and r["horizon"] == horizon)
        got = np.percentile(sample, QLEVELS)
        for c, g in zip(QCOLS, got):
            d = abs(float(row[c]) - g)
            globals()["worst_q"] = max(globals()["worst_q"], d)
            chk(d <= 0.012, f"G: {m}/{quantity}/{horizon}/{c} off by {d:.4f}")
    cmp(unrep, "unreported_this_week", "0")
    for k in range(1, 5):
        cmp(late[k], "late_report_fraction", f"+{k}")
        cmp(still[k], "still_unreported_fraction", f"+{k}")

    # the recorded C_k medians and q_j agree with this re-implementation
    for k in range(5):
        d = abs(params["published"][m]["C_medians"][k] - float(np.median(C[k])))
        chk(d <= 0.012, f"G: {m} recorded C{k} median off by {d:.4f}")

# --- every named parameter re-derived from its own documented components ----
W = params["wslow_decomposition"]
chk(round(W["access"]["share"] * W["access"]["overlap"]
          * W["access"]["credibility"], 3) == W["access"]["delta"],
    "G: access increment does not equal share x overlap x credibility")
chk(round(W["cfu"]["base"] - W["cfu"]["now"], 3) == W["cfu"]["drop"],
    "G: CFU drop is not base - now")
chk(round(W["cfu"]["drop"] * W["cfu"]["passthrough"]
          * W["cfu"]["credibility"], 3) == W["cfu"]["delta"],
    "G: CFU increment does not equal drop x passthrough x credibility")
chk(round(W["dc"]["anomaly_share"] * W["dc"]["passthrough"]
          * W["dc"]["split_cases"], 3) == W["dc"]["delta_cases"],
    "G: d:c case increment does not equal anomaly x passthrough x split")
chk(round(W["dc"]["anomaly_share"] * W["dc"]["passthrough"]
          * W["dc"]["split_deaths"], 3) == W["dc"]["delta_deaths"],
    "G: d:c death increment does not equal anomaly x passthrough x split")
chk(round(W["dc"]["split_cases"] + W["dc"]["split_deaths"], 6) == 1.0,
    "G: d:c split shares do not sum to 1")
for m in ("cases", "deaths"):
    want = round(W["structural"][m] + W["access"]["delta"] + W["cfu"]["delta"]
                 + W["dc"][f"delta_{m}"], 3)
    chk(want == W["total"][m] == P[m]["w_slow_mean"],
        f"G: {m} w_slow {P[m]['w_slow_mean']} != components sum {want}")

MU = params["mu1"]
chk(abs(MU["ratio"] - float(np.mean(MU["readings"]))) < 5e-4,
    "G: Little's-law ratio is not the mean of the recorded readings")
unfl = 1 + MU["weight"] * (MU["ratio"] - 1)
chk(abs(MU["unfloored"] - unfl) < 5e-4, "G: unfloored multiplier mis-recorded")
chk(abs(MU["multiplier"] - max(MU["floor"], unfl)) < 5e-4,
    "G: multiplier is not max(floor, unfloored)")
# the floor MUST be recorded as binding exactly when it binds
chk(MU["floor_binds"] == (max(MU["floor"], unfl) > unfl + 1e-12),
    "G: floor_binds flag does not match the arithmetic")
chk(MU["floor_binds"] is True, "G: the floor should bind this week (unfloored 0.914)")
for m in ("cases", "deaths"):
    chk(abs(P[m]["mu1_med"] - round(MU["base"][m] * MU["multiplier"], 1)) < 1e-9,
        f"G: {m} mu1_med is not base x multiplier")
    # the band must span the most adverse single window at FULL weight
    chk(P[m]["mu1_lo90"] <= MU["base"][m] * MU["most_adverse_window"],
        f"G: {m} mu1 band low end does not span the most adverse window")
    chk(P[m]["mu1_hi90"] >= MU["base"][m] * MU["clean_baseline_mean"],
        f"G: {m} mu1 band high end does not span the clean-baseline reading")

chk(PC == {"6": 1.0} or PC == {6: 1.0},
    "G: P_CUT is not {6: 1.0} -- the horizon-0 report is observed this week")
chk(params["availability"]["observed"] is True, "G: availability not flagged observed")
chk(H_WEEKS == (1,), "G: the New Year term is not confined to +1")
chk(0 < CH_MAX <= 1.0 and 0 < H_MAX <= 1.0, "G: a holiday term is out of range")
chk(params["weekend_rule"]["used"] is False,
    "G: the weekend completion rule is marked used, but the week is 7/7 observed")
# the weekend factors must be built from the MEASURED day-of-week medians in
# the evidence file, not carried from an earlier run
for m in ("cases", "deaths"):
    for lbl, day in (("sun", "Sun"), ("sat", "Sat")):
        med = evid["dow_factors"][m][day]
        chk(abs(params["weekend_rule"][lbl][m]
                - round(1 + params["weekend_rule"]["shrink"] * (med - 1), 3)) < 1e-9,
            f"G: {m} {lbl} factor is not 1 + shrink x (measured median {med} - 1)")
chk(params["weekend_rule"]["shrink"] == 0.90,
    "G: the weekend shrink did not move to 0.90 after the third miss")

# ===================================================== H  the denominator ==
# still_unreported_+4 must be far below w_never on both metrics; if a
# (1 - w_never) factor had crept back into the published path it could not be.
for m in ("cases", "deaths"):
    wn = params["wnever_source"]["values"][m]["mean"]
    s4 = float(next(r for r in data if r["metric"] == m
                    and r["quantity"] == "still_unreported_fraction"
                    and r["horizon"] == "+4")["median"])
    chk(s4 < wn / 2, f"H: {m} still+4 {s4} is not well below w_never {wn}")
chk(params["denominator"].startswith("eventually-reported"),
    "H: the recorded denominator is not the eventually-reported cohort")

# ===================================================== I  repo re-derivation
# the Mon-Fri cohort flow, as an explicit cumulative difference
lb = date(2026, 12, 20)
for m, col, want in (("cases", CASES, 292), ("deaths", DEATHS, 187)):
    got = val(anchor, col) - val(lb, col)
    chk(got == want, f"I: {m} Mon-Fri flow re-derives to {got}, not {want}")
    chk(params["cohort_flow"][m]["observed_csv"] == want,
        f"I: recorded {m} observed_csv != {want}")
# the second-route weekend, read back out of the metadata
fb = {b["date"]: b for b in meta["insp_gap_fallbacks"] + [meta["insp_fallback"]]
      if b and "date" in b}
for ds, sitrep, c, d_ in (("2026-12-26", "226", 47, 34), ("2026-12-27", "227", 59, 26)):
    b = fb[ds]
    chk(b["report_number"] == sitrep, f"I: {ds} sitrep number is not N{sitrep}")
    chk(int(b["values"][CASES]) == c and int(b["values"][DEATHS]) == d_,
        f"I: {ds} second-route values are not {c} / {d_}")
chk(params["second_route"]["sat"] == {"cases": 47, "deaths": 34},
    "I: recorded second-route Saturday wrong")
chk(params["second_route"]["sun"] == {"cases": 59, "deaths": 26},
    "I: recorded second-route Sunday wrong")
# the completed week and the implied cohort size
for m, want in (("cases", 398), ("deaths", 247)):
    f = params["cohort_flow"][m]
    chk(f["observed_csv"] + f["second_route_sat"] + f["second_route_sun"] == want,
        f"I: {m} completed week != {want}")
    chk(f["completed"] == want, f"I: recorded {m} completed != {want}")
    ic = params["implied_counts"][m]
    chk(abs(ic["N"] - ic["completed_week"] / ic["M"]) < 0.15,
        f"I: {m} implied N is not completed / M")
# the d:c anomaly recorded in the parameters is the measured one
chk(abs(W["dc"]["anomaly_share"]
        - evid["death_signals"]["dc_anomaly"]["death_excess_share"]) < 5e-4,
    "I: recorded d:c anomaly share is not the measured one")
# the horizon-0 closing report really is in the repository
chk("2026-12-27" in fb and fb["2026-12-27"]["report_number"] == "227",
    "I: sitrep N227 of 2026-12-27 is not in the metadata")

# ===================================================== J  cross-file sanity
chk(evid["frame"]["anchor_date"] == "2026-12-25"
    and evid["frame"]["current_week_ending"] == "2026-12-27",
    "J: evidence file describes a different week")
chk(evid["md5"] == params["evidence_md5"],
    "J: evidence and parameter files disagree on the source-file md5s")
chk(evid["md5"]["daily"] == hashlib.md5(DAILY.read_bytes()).hexdigest(),
    "J: the daily CSV has changed since the evidence was measured")
chk(evid["md5"]["metadata"] == hashlib.md5(META.read_bytes()).hexdigest(),
    "J: the metadata has changed since the evidence was measured")
chk(tuple(MU["readings"])
    == tuple(r["multiplier"] for r in evid["little"]["readings"]),
    "J: the recorded Little's-law readings are not the measured ones")
chk(abs(MU["clean_baseline_mean"] - evid["little"]["clean_baseline_mean"]) < 5e-4,
    "J: the recorded clean-baseline mean is not the measured one")
chk(MU["most_adverse_window"] == min(r["multiplier"]
                                     for r in evid["little"]["readings"]),
    "J: most_adverse_window is not the minimum measured reading")
chk(evid["revision_triangle"]["clean"] is True,
    "J: the vintage step is not clean (restatements found)")
chk(evid["dump_detector"]["w4"]["cases"]["pct"] == 0.0
    and evid["dump_detector"]["w8"]["deaths"]["pct"] == 0.0,
    "J: the backlog-dump detector is not zero")
rec = evid["second_route"]["reconciliation"]
chk(rec["n"] == 20 and rec["n_match"] == 18,
    f"J: dual-route reconciliation is {rec['n_match']}/{rec['n']}, expected 18/20")
chk(len(list(csv.DictReader(OUTDATED.open()))) == 5,
    "J: outdated_INSP_reports.csv no longer has 5 entries")
chk(evid["data_quality"]["monotonicity_violations"] == [],
    "J: monotonicity violations present in the series")
chk(params["csv_md5"] == hashlib.md5(CSV.read_bytes()).hexdigest(),
    "J: the recorded CSV md5 does not match the file on disk")
chk(evid["prior_score"]["second_route_saturday"]["exact"] is True,
    "J: the 2026-12-22 second-route Saturday did not resolve exactly")
chk(evid["prior_score"]["horizon0_bet"]["sunday_report_exists"] is True,
    "J: the 2026-12-22 horizon-0 bet did not resolve correctly")

# ------------------------------------------------------------------ report
print(f"checks run : {PASS[0] + len(FAIL)}")
print(f"passed     : {PASS[0]}")
print(f"FAILED     : {len(FAIL)}")
for f in FAIL:
    print("   -", f)
print(f"\nworst published-quantile reproduction error: {worst_q:.4f} (tolerance 0.012)")
if FAIL:
    raise SystemExit(1)
print("\nALL CHECKS PASSED")
