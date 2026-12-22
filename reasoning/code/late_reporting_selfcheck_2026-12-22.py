#!/usr/bin/env python3
"""
Self-check for forecasts/future_underreporting/2026-12-22_full.csv.

Independent of the nowcast script except for the parameter file it re-reads:
the model is RE-IMPLEMENTED here, on a fresh seed, and every structural property
the task requires is asserted.  Any failure prints and sets a non-zero exit code.
"""
import csv
import hashlib
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
CSV = ROOT / "forecasts/future_underreporting/2026-12-22_full.csv"
PREV_CSV = ROOT / "forecasts/future_underreporting/2026-12-15_full.csv"
PARAMS = ROOT / "reasoning/code/_late_params_2026-12-22.json"
EVID = ROOT / "reasoning/code/_late_evidence_2026-12-22.json"
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"
META = ROOT / "data/processed/DRC_numerical_data_daily_metadata.json"

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
          "horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,"
          "median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QCOLS = HEADER.split(",")[8:]
LEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]

N, FAILS = 0, []


def ck(cond, msg):
    global N
    N += 1
    if not cond:
        FAILS.append(msg)


P = json.loads(PARAMS.read_text())
E = json.loads(EVID.read_text())
raw = CSV.read_text().splitlines()
rows = list(csv.DictReader(CSV.open()))

# ---------------------------------------------------------------- A  structure
ck(raw[0] == HEADER, "A: header does not match the contract byte for byte")
ck(raw[0] == PREV_CSV.read_text().splitlines()[0], "A: header differs from 2026-12-15")
ck(len(rows) == 18, f"A: {len(rows)} data rows, expected 18")
ck(all(r["country"] == "DRC" for r in rows), "A: non-DRC row")
for m in ("cases", "deaths"):
    sub = [r for r in rows if r["metric"] == m]
    ck(len(sub) == 9, f"A: {m} has {len(sub)} rows, expected 9")
    ck(sum(1 for r in sub if r["quantity"] == "unreported_this_week") == 1,
       f"A: {m} unreported_this_week count")
    for q in ("late_report_fraction", "still_unreported_fraction"):
        ck(sum(1 for r in sub if r["quantity"] == q) == 4, f"A: {m} {q} count")
prev_rows = list(csv.DictReader(PREV_CSV.open()))
ck([(r["metric"], r["quantity"], r["horizon"]) for r in rows]
   == [(r["metric"], r["quantity"], r["horizon"]) for r in prev_rows],
   "A: row ordering differs from the 2026-12-15 deliverable")

# ------------------------------------------------------- B  frame re-derivation
D = {}
for r in csv.DictReader(DAILY.open()):
    D[date.fromisoformat(r["date"])] = r
fd = date(2026, 12, 22)
cwe = fd - timedelta(days=(fd.weekday() + 1) % 7)
ck(cwe == date(2026, 12, 20) and cwe.weekday() == 6, "B: current_week_ending")
cum = [d for d in sorted(D) if d <= fd and (D[d]["national_cumulative_confirmed_cases"]
                                            or D[d]["national_cumulative_confirmed_deaths"])]
anchor = max(cum)
ck(anchor == date(2026, 12, 18), f"B: anchor_date {anchor}")
ck(anchor.strftime("%a") == "Fri", "B: the anchor is not a Friday")
ck(anchor < cwe, "B: anchor is not before current_week_ending")
ck(int(D[anchor]["national_cumulative_confirmed_cases"]) == 13566, "B: anchor cases")
ck(int(D[anchor]["national_cumulative_confirmed_deaths"]) == 6800, "B: anchor deaths")
ck(date(2026, 12, 19) in D, "B: the 2026-12-19 row is absent")
ck(D[date(2026, 12, 19)]["national_cumulative_confirmed_cases"] == "",
   "B: 2026-12-19 confirmed cases is not blank")
ck(D[date(2026, 12, 19)]["national_cumulative_confirmed_deaths"] == "",
   "B: 2026-12-19 confirmed deaths is not blank")
ck(D[date(2026, 12, 19)]["national_suspected_cases_in_isolation"] == "909",
   "B: 2026-12-19 pool")
ck(date(2026, 12, 20) not in D, "B: a 2026-12-20 row exists -- the frame changed")
ck((anchor - (cwe - timedelta(days=6))).days + 1 == 5, "B: cohort week is not 5/7 in the CSV")
for r in rows:
    ck(r["forecast_date"] == "2026-12-22", "B: forecast_date in row")
    ck(r["anchor_date"] == "2026-12-18", "B: anchor_date in row")
    ck(r["current_week_ending"] == "2026-12-20", "B: current_week_ending in row")

# ------------------------------------------------------------- C  horizon grid
for r in rows:
    h = r["horizon"]
    ck((h == "0") == (r["quantity"] == "unreported_this_week"), "C: horizon 0 pairing")
    k = 0 if h == "0" else int(h)
    ck(h in ("0", "+1", "+2", "+3", "+4"), f"C: bad horizon label {h}")
    ck(r["horizon_week_ending"] == str(cwe + timedelta(days=7 * k)),
       f"C: horizon_week_ending for {h}")
ck(sorted({r["horizon_week_ending"] for r in rows})
   == ["2026-12-20", "2026-12-27", "2027-01-03", "2027-01-10", "2027-01-17"],
   "C: horizon_week_ending set")

# ------------------------------------------------------ D/E  values and ordering
for r in rows:
    vals = []
    for c in QCOLS:
        s = r[c]
        ck(len(s.split(".")[1]) == 3 if "." in s else False, f"D: {c} not 3 decimals: {s}")
        v = float(s)
        ck(0.0 <= v <= 1.0, f"D: {c} out of [0,1]: {v}")
        vals.append(v)
    ck(all(vals[i] <= vals[i + 1] for i in range(len(vals) - 1)),
       f"E: quantiles not ascending in {r['metric']}/{r['quantity']}/{r['horizon']}")

# --------------------------------------- F  still_unreported monotone and bounded
for m in ("cases", "deaths"):
    unrep = [r for r in rows if r["metric"] == m
             and r["quantity"] == "unreported_this_week"][0]
    still = {int(r["horizon"]): r for r in rows if r["metric"] == m
             and r["quantity"] == "still_unreported_fraction"}
    for c in QCOLS:
        u = float(unrep[c])
        prev = u
        for k in range(1, 5):
            v = float(still[k][c])
            ck(v <= prev + 1e-12, f"F: {m} still_+{k} > previous at {c}")
            ck(v <= u + 1e-12, f"F: {m} still_+{k} > unreported at {c}")
            prev = v

# --------------------------------- G  independent re-implementation of the model
NS, SEED2 = 120_000, 77_220_000
# the medians of increments do not add to the median of their sum; the task
# requires the identities only APPROXIMATELY for the medians.  Tolerance 0.030,
# against measured worst gaps of 0.017 (cases) and 0.025 (deaths).
MED_TOL = 0.030
HOL_MAX = P["holiday"]["shift_max"]
HOL_WEEKS = set(P["holiday"]["weeks"])


def lognorm(rng, med, lo, hi, n):
    s = (np.log(hi) - np.log(lo)) / (2 * 1.6448536269514722)
    return np.exp(np.log(med) + s * rng.standard_normal(n))


def beta(rng, mean, sd, n):
    v, m = sd ** 2, mean
    k = m * (1 - m) / v - 1
    return rng.beta(m * k, (1 - m) * k, n)


rng = np.random.default_rng(SEED2)
indep = {}
for m in ("cases", "deaths"):
    p = P["params"][m]
    mu1 = lognorm(rng, p["mu1_med"], p["mu1_lo90"], p["mu1_hi90"], NS)
    mu2 = lognorm(rng, p["mu2_med"], p["mu2_lo90"], p["mu2_hi90"], NS)
    ws = beta(rng, p["w_slow_mean"], p["w_slow_sd"], NS)
    r = lognorm(rng, P["r"][0], P["r"][1], P["r"][2], NS)
    lag = rng.uniform(P["lag"][0], P["lag"][1], NS)
    hol = rng.uniform(0.0, HOL_MAX, NS)
    u = rng.random(NS)
    cut0 = np.where(u < P["p_cut"]["6"], 6.0, 5.0)
    i = np.arange(7)[:, None]
    w = r[None, :] ** (i / 7.0)
    w = w / w.sum(axis=0, keepdims=True)
    C = np.empty((5, NS))
    for k in range(5):
        cut = (cut0 if k == 0 else np.full(NS, 6.0 + 7.0 * k)) - lag
        if k in HOL_WEEKS:
            cut = cut - hol
        a = cut[None, :] - i
        F = ((1 - ws)[None, :] * stats.gamma.cdf(np.maximum(a, 0), a=1 / p["c1"] ** 2,
                                                 scale=mu1[None, :] * p["c1"] ** 2)
             + ws[None, :] * stats.gamma.cdf(np.maximum(a, 0), a=1 / p["c2"] ** 2,
                                             scale=mu2[None, :] * p["c2"] ** 2))
        C[k] = (w * F).sum(axis=0)
    C = np.maximum.accumulate(C, axis=0)
    ck(bool(np.all(np.diff(C, axis=0) >= -1e-12)), f"G: C_k not monotone pathwise ({m})")
    unrep = 1 - C[0]
    late = {k: C[k] - C[k - 1] for k in range(1, 5)}
    still = {k: 1 - C[k] for k in range(1, 5)}
    e1 = np.max(np.abs(unrep - (sum(late.values()) + still[4])))
    ck(e1 < 1e-9, f"G: pathwise identity 1 max error {e1:.2e} ({m})")
    for k in range(1, 5):
        e2 = np.max(np.abs(still[k] - (unrep - sum(late[j] for j in range(1, k + 1)))))
        ck(e2 < 1e-9, f"G: pathwise identity 2 (+{k}) max error {e2:.2e} ({m})")
    pub = {(r_["quantity"], r_["horizon"]): r_ for r_ in rows if r_["metric"] == m}
    got = {("unreported_this_week", "0"): unrep}
    for k in range(1, 5):
        got[("late_report_fraction", f"+{k}")] = late[k]
        got[("still_unreported_fraction", f"+{k}")] = still[k]
    for key, sample in got.items():
        for c, lv in zip(QCOLS, LEVELS):
            a, b = float(pub[key][c]), float(np.percentile(sample, lv))
            ck(abs(a - b) <= 0.012, f"G: {m} {key} {c} published {a} vs independent {b:.4f}")
    u = float(np.median(unrep))
    lt = [float(np.median(late[k])) for k in range(1, 5)]
    sl = [float(np.median(still[k])) for k in range(1, 5)]
    g1 = abs(sum(lt) + sl[3] - u)
    ck(g1 <= MED_TOL, f"G: median identity 1 gap {g1:.4f} ({m})")
    gaps = [g1]
    for k in range(1, 5):
        g2 = abs(sl[k - 1] - (u - sum(lt[:k])))
        gaps.append(g2)
        ck(g2 <= MED_TOL, f"G: median identity 2 +{k} gap {g2:.4f} ({m})")
    indep[m] = dict(unrep=u, late=lt, still=sl, median_gaps=gaps)

# re-derive the rule-driven parameters from their named components
mult = max(P["mu1_mult_floor"],
           1 + P["little_weight"] * (float(np.mean(P["little_readings"])) - 1))
ck(abs(mult - P["mu1_mult"]) < 1e-9, "G: MU1_MULT does not follow from the floor rule")
ck(abs(P["mu1_mult_unfloored"] - mult) < 1e-9,
   "G: the floor is recorded as binding, but it does not this week")
for m, base in (("cases", 8.2), ("deaths", 5.9)):
    ck(abs(P["params"][m]["mu1_med"] - round(base * mult, 1)) < 1e-9,
       f"G: mu1_med for {m}")
ck(abs(P["access"]["delta"] - round(P["access"]["share_national"]
                                    * P["access"]["week_overlap"]
                                    * P["access"]["credibility"], 3)) < 1e-9,
   "G: access delta does not follow from its three factors")
ck(abs(P["cfu"]["delta"] - round(P["cfu"]["drop"] * P["cfu"]["passthrough"]
                                 * P["cfu"]["credibility"], 3)) < 1e-9,
   "G: CFU delta does not follow from its three factors")
ck(abs(P["cfu"]["drop"] - round(P["cfu"]["ecdc_series"]["2026-12-10"]
                                - P["cfu"]["ecdc_series"]["2026-12-17"], 3)) < 1e-9,
   "G: CFU drop is not the ECDC 10 Dec -> 17 Dec difference")
ck(abs(P["params"]["cases"]["w_slow_mean"] - round(0.197 + P["cfu"]["delta"], 3)) < 1e-9,
   "G: case w_slow does not equal 0.197 + CFU")
ck(abs(P["params"]["deaths"]["w_slow_mean"]
       - round(0.475 + P["cfu"]["delta"] + P["dc_final_unwind"], 3)) < 1e-9,
   "G: death w_slow does not equal 0.475 + CFU + residual unwind")

# ------------------------------------- H  the eventually-reported denominator
for m in ("cases", "deaths"):
    s4 = float([r for r in rows if r["metric"] == m
                and r["quantity"] == "still_unreported_fraction"
                and r["horizon"] == "+4"][0]["median"])
    ck(s4 < P["wnever"][m]["mean"] / 2,
       f"H: still_+4 ({s4}) is not far below w_never ({P['wnever'][m]['mean']}) for {m}")

# ----------------------------- I  current-outbreak figures re-derived from repo
def cumv(d, col):
    return int(D[d][col])


mf_c = cumv(date(2026, 12, 18), "national_cumulative_confirmed_cases") \
    - cumv(date(2026, 12, 13), "national_cumulative_confirmed_cases")
mf_d = cumv(date(2026, 12, 18), "national_cumulative_confirmed_deaths") \
    - cumv(date(2026, 12, 13), "national_cumulative_confirmed_deaths")
ck(mf_c == 288, f"I: cohort Mon-Fri cases {mf_c}")
ck(mf_d == 165, f"I: cohort Mon-Fri deaths {mf_d}")
ck(E["cohort"]["monfri_cases"] == 288 and E["cohort"]["monfri_deaths"] == 165,
   "I: the evidence file disagrees on the cohort Mon-Fri flow")
meta = json.loads(META.read_text())
fb = meta["insp_fallback"]
ck(fb["date"] == "2026-12-19" and fb["report_number"] == "219",
   "I: the metadata fallback is not sitrep N219 of 2026-12-19")
ck(int(fb["values"]["national_cumulative_confirmed_cases"]) == P["second_route_sat"]["cases"],
   "I: second-route Saturday cases")
ck(int(fb["values"]["national_cumulative_confirmed_deaths"]) == P["second_route_sat"]["deaths"],
   "I: second-route Saturday deaths")
ck(P["counts"]["cases"]["observed"] == 288 and P["counts"]["deaths"]["observed"] == 165,
   "I: params counts block disagrees with the series")
for m in ("cases", "deaths"):
    c = P["counts"][m]
    six = c["observed"] + c["second_route_sat"]
    expect = six + P["sun_factor"][m] * six / 6.0
    ck(abs(c["completed"] - expect) < 1e-6, f"I: completion arithmetic for {m}")
    ck(abs(c["n_ever"] - c["completed"] / c["M"]) < 1e-6, f"I: N = completed / M for {m}")

# ------------------------------------------- J  evidence / params consistency
ck(E["frame"]["anchor_date"] == P["anchor_date"] == "2026-12-18", "J: anchor mismatch")
ck(E["frame"]["current_week_ending"] == P["current_week_ending"] == "2026-12-20",
   "J: week mismatch")
ck(E["hygiene"]["daily_md5"] == P["evidence_daily_md5"]
   == hashlib.md5(DAILY.read_bytes()).hexdigest(), "J: daily csv md5 mismatch")
ck(E["hygiene"]["meta_md5"] == P["evidence_meta_md5"]
   == hashlib.md5(META.read_bytes()).hexdigest(), "J: metadata md5 mismatch")
g = E["gauge_pre_episode"]
ck(sorted(P["little_readings"]) == sorted([g["monfri"], g["tuefri"],
                                           g["monsat_secondroute"]]),
   "J: the three Little's-law readings are not the measured ones")
ck(abs(P["gauge_clean_baseline_mean"] - E["gauge_clean_baseline_mean"]["monfri"]) < 1e-9,
   "J: clean-baseline gauge mean (Mon-Fri)")
ck(abs(P["gauge_clean_baseline_mean_monsat"]
       - E["gauge_clean_baseline_mean"]["monsat_secondroute"]) < 1e-9,
   "J: clean-baseline gauge mean (Mon-Sat)")
ck(E["revision_triangle"]["restatements"] == 0,
   "J: the vintage step is not clean -- the write-up must say so")
ck(E["dump_detector"]["w4"]["cases"]["share"] == 0.0
   and E["dump_detector"]["w8"]["deaths"]["share"] == 0.0, "J: dump detector non-zero")
ck(E["dual_route"]["n_exact"] == 12 and E["dual_route"]["n_days"] == 13,
   "J: dual-route reconciliation count changed")
ck(E["dual_route"]["residual_cases"] == 1 and E["dual_route"]["residual_deaths"] == 1,
   "J: dual-route residual changed")
ck(E["cadence"]["n_outdated_reports"] == 5, "J: outdated_INSP_reports.csv changed")
ck(E["hygiene"]["monotonicity_violations"]["national_cumulative_confirmed_cases"] == 0,
   "J: monotonicity violation on cases")
ck(P["csv_md5"] == hashlib.md5(CSV.read_bytes()).hexdigest(),
   "J: the params file records a different CSV md5")

print(f"{N} checks, {len(FAILS)} failures")
for f in FAILS:
    print("  FAIL:", f)
print("\nindependent medians (fresh seed, 120k draws):")
for m, v in indep.items():
    print(f"  {m:6s} unreported {v['unrep']:.3f}  late {['%.3f' % x for x in v['late']]}"
          f"  still {['%.3f' % x for x in v['still']]}"
          f"  max median-identity gap {max(v['median_gaps']):.4f}")
sys.exit(1 if FAILS else 0)
