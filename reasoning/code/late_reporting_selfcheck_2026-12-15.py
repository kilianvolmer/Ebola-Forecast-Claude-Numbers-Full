#!/usr/bin/env python3
"""
Self-check for forecasts/future_underreporting/2026-12-15_full.csv.
Re-derives the frame independently from data/processed/DRC_numerical_data_daily.csv
and the calendar, asserts every contract property in the task spec, and
re-implements the delay model from the recorded parameters on a fresh seed.
Prints the number of checks run and every failure.
"""
import csv
import hashlib
import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
CSV = ROOT / "forecasts/future_underreporting/2026-12-15_full.csv"
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"
PARAMS_JSON = ROOT / "reasoning/code/_late_params_2026-12-15.json"
EVID_JSON = ROOT / "reasoning/code/_late_evidence_2026-12-15.json"
UNDERREP = ROOT / "forecasts/underreporting"

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
          "horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,"
          "median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
         "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

n, fails = 0, []


def chk(cond, msg):
    global n
    n += 1
    if not cond:
        fails.append(msg)


# ---------------------------------------------------------------- A. shape ---
raw = CSV.read_text().splitlines()
chk(raw[0] == HEADER, f"A header mismatch:\n  got {raw[0]}\n  want {HEADER}")
rows = list(csv.DictReader(CSV.open()))
chk(len(rows) == 18, f"A expected 18 data rows, got {len(rows)}")
chk(all(r["country"] == "DRC" for r in rows), "A non-DRC country value present")
for m in ("cases", "deaths"):
    sub = [r for r in rows if r["metric"] == m]
    chk(len(sub) == 9, f"A metric {m}: expected 9 rows, got {len(sub)}")
    chk(sum(1 for r in sub if r["quantity"] == "unreported_this_week") == 1,
        f"A metric {m}: expected exactly 1 unreported_this_week row")
    for q in ("late_report_fraction", "still_unreported_fraction"):
        chk(sum(1 for r in sub if r["quantity"] == q) == 4,
            f"A metric {m}: expected 4 {q} rows")
chk({r["metric"] for r in rows} == {"cases", "deaths"}, "A unexpected metric values")
chk({r["quantity"] for r in rows} == {"unreported_this_week", "late_report_fraction",
                                      "still_unreported_fraction"},
    "A unexpected quantity values")
PREV = ROOT / "forecasts/future_underreporting/2026-12-08_full.csv"
prev_rows = list(csv.DictReader(PREV.open()))
chk([(r["metric"], r["quantity"], r["horizon"]) for r in rows]
    == [(r["metric"], r["quantity"], r["horizon"]) for r in prev_rows],
    "A row ordering differs from forecasts/future_underreporting/2026-12-08_full.csv")
chk(PREV.read_text().splitlines()[0] == raw[0],
    "A header differs from the 2026-12-08 deliverable")

# ------------------------------------------- B. frame re-derived from source ---
FD = date(2026, 12, 15)
src = {}
for r in csv.DictReader(DAILY.open()):
    if r["nom"] != "DRC":
        continue
    d = date.fromisoformat(r["date"])
    if d > FD:
        continue
    src[d] = (r["national_cumulative_confirmed_cases"],
              r["national_cumulative_confirmed_deaths"])
anchor = max(d for d, v in src.items() if v[0] or v[1])
cwe = FD - timedelta(days=(FD.weekday() + 1) % 7)
cws = cwe - timedelta(days=6)
chk(cwe == date(2026, 12, 13) and cwe.weekday() == 6,
    f"B current_week_ending re-derivation: got {cwe}")
chk(cwe <= FD, "B current_week_ending must be on or before forecast_date")
chk(cws == date(2026, 12, 7), f"B cohort start: got {cws}")
chk(anchor == date(2026, 12, 12), f"B anchor_date re-derivation: got {anchor}")
chk(anchor.weekday() == 5, "B this round's anchor is expected to be a Saturday")
chk(anchor < cwe, "B anchor_date should be BEFORE current_week_ending this round")
chk(src[anchor] == ("13210", "6598"), f"B anchor values: got {src[anchor]}")
obs_days = sum(1 for d in src if cws <= d <= cwe and src[d][0])
chk(obs_days == 6, f"B cohort week should be 6/7 observed, got {obs_days}")
chk(cwe not in src or not src[cwe][0], "B the cohort Sunday should not be in the series")
for r in rows:
    chk(r["forecast_date"] == "2026-12-15", "B forecast_date wrong in a row")
    chk(r["anchor_date"] == str(anchor), "B anchor_date wrong in a row")
    chk(r["current_week_ending"] == str(cwe), "B current_week_ending wrong in a row")

# ------------------------------------------------------- C. horizon labels ----
for r in rows:
    if r["quantity"] == "unreported_this_week":
        chk(r["horizon"] == "0", "C unreported_this_week must have horizon 0")
        chk(r["horizon_week_ending"] == str(cwe), "C horizon-0 week ending wrong")
    else:
        chk(r["horizon"] in ("+1", "+2", "+3", "+4"),
            f"C bad horizon label {r['horizon']}")
        k = int(r["horizon"])
        chk(r["horizon_week_ending"] == str(cwe + timedelta(days=7 * k)),
            f"C horizon {r['horizon']} week-ending wrong: {r['horizon_week_ending']}")
EXPECT_HZ = {"+1": "2026-12-20", "+2": "2026-12-27", "+3": "2027-01-03",
             "+4": "2027-01-10"}
for r in rows:
    if r["horizon"] in EXPECT_HZ:
        chk(r["horizon_week_ending"] == EXPECT_HZ[r["horizon"]],
            "C horizon week ending does not match current_week_ending + 7k")

# ------------------------------------------------- D. values in [0,1], 3 dp ---
for r in rows:
    for c in QCOLS:
        v = r[c]
        chk(len(v.split(".")[-1]) == 3 and v.count(".") == 1,
            f"D {r['metric']}/{r['quantity']}/{r['horizon']} {c}='{v}' not 3 dp")
        chk(0.0 <= float(v) <= 1.0,
            f"D {r['metric']}/{r['quantity']}/{r['horizon']} {c}={v} outside [0,1]")

# --------------------------------------------------- E. quantiles ascending ---
for r in rows:
    vals = [float(r[c]) for c in QCOLS]
    for i in range(1, len(vals)):
        chk(vals[i - 1] <= vals[i],
            f"E {r['metric']}/{r['quantity']}/{r['horizon']}: {QCOLS[i-1]}={vals[i-1]} "
            f"> {QCOLS[i]}={vals[i]}")

# -------------------- F. still_unreported monotone and <= unreported_this_week -
by = {(r["metric"], r["quantity"], r["horizon"]): r for r in rows}
for m in ("cases", "deaths"):
    u = by[(m, "unreported_this_week", "0")]
    for c in QCOLS:
        prev = float(u[c])
        for k in range(1, 5):
            v = float(by[(m, "still_unreported_fraction", f"+{k}")][c])
            chk(v <= prev + 1e-12,
                f"F {m} {c}: still_+{k}={v} > previous {prev}")
            prev = v
        chk(float(by[(m, "still_unreported_fraction", "+4")][c]) <= float(u[c]) + 1e-12,
            f"F {m} {c}: still_+4 > unreported_this_week")

# ------------------ G. identities: exactly on sample paths, ~ at the medians ---
P = json.loads(PARAMS_JSON.read_text())
chk(P["anchor_date"] == str(anchor) and P["current_week_ending"] == str(cwe),
    "G params json frame does not match the CSV frame")
chk(P["csv_md5"] == hashlib.md5(CSV.read_bytes()).hexdigest(),
    "G csv md5 recorded in the params json does not match the CSV on disk")
chk(P["cohort_flow_days_observed"] == 6,
    "G the cohort week should be 6/7 observed this run")
chk(P["p_cut"] == {"6": 0.98, "5": 0.02},
    f"G horizon-0 cut should be the 0.98/0.02 mixture, got {P['p_cut']}")
chk(abs(sum(P["p_cut"].values()) - 1.0) < 1e-12, "G P_CUT does not sum to 1")
chk(P["mu1_mult"] == max(P["mu1_mult_floor"],
                         1 + P["little_weight"] * (P["little_ratio"] - 1)),
    "G mu1 multiplier is not the floored Little's-law rule applied to the readings")
chk(abs(P["little_ratio"] - sum(P["little_readings"]) / 3) < 1e-9,
    "G little_ratio is not the mean of the three recorded windows")
for m in ("cases", "deaths"):
    chk(abs(P["params"][m]["mu1_med"]
            - round(P["mu1_base"][m] * P["mu1_mult"], 1)) < 1e-9,
        f"G {m}: mu1_med is not MU1_BASE x the multiplier")
# the access increment is the product of its three named components
acc = P["access"]
chk(abs(acc["delta"] - round(acc["share_national"] * acc["week_overlap"]
                             * acc["credibility"], 3)) < 1e-9,
    "G the access increment is not the product of its three recorded components")
chk(abs(P["params"]["cases"]["w_slow_mean"] - round(0.172 + acc["delta"], 3)) < 1e-9,
    "G cases w_slow is not last week's 0.172 plus the access increment")
chk(abs(P["params"]["deaths"]["w_slow_mean"]
        - round(0.475 + acc["delta"] + acc["deaths_offset"], 3)) < 1e-9,
    "G deaths w_slow is not 0.475 + access increment + the d:c normalisation offset")

N = 120_000     # independent replication of the model, fresh seed
for m in ("cases", "deaths"):
    p = P["params"][m]
    rng = np.random.default_rng(1215 + (0 if m == "cases" else 1))

    def ln(med, lo, hi):
        s = (np.log(hi) - np.log(lo)) / (2 * 1.6448536269514722)
        return np.exp(np.log(med) + s * rng.standard_normal(N))

    mu1 = ln(p["mu1_med"], p["mu1_lo90"], p["mu1_hi90"])
    mu2 = ln(p["mu2_med"], p["mu2_lo90"], p["mu2_hi90"])
    mm, sd = p["w_slow_mean"], p["w_slow_sd"]
    kk = mm * (1 - mm) / sd ** 2 - 1
    ws = rng.beta(mm * kk, (1 - mm) * kk, N)
    r = ln(P["r"][0], P["r"][1], P["r"][2])
    lag = rng.uniform(*P["lag"], N)
    u01 = rng.random(N)
    cut0 = np.where(u01 < P["p_cut"]["6"], 6.0, 5.0)
    i = np.arange(7)[:, None]
    wts = r[None, :] ** (i / 7.0)
    wts /= wts.sum(axis=0, keepdims=True)
    C = np.empty((5, N))
    for k in range(5):
        cut = (cut0 if k == 0 else np.full(N, 6.0 + 7.0 * k)) - lag
        av = np.maximum(cut[None, :] - i, 0.0)
        F = ((1 - ws)[None, :] * stats.gamma.cdf(av, a=1 / p["c1"] ** 2,
                                                 scale=mu1[None, :] * p["c1"] ** 2)
             + ws[None, :] * stats.gamma.cdf(av, a=1 / p["c2"] ** 2,
                                             scale=mu2[None, :] * p["c2"] ** 2))
        C[k] = (wts * F).sum(axis=0)
    C = np.maximum.accumulate(C, axis=0)
    unrep = 1 - C[0]
    late = {k: C[k] - C[k - 1] for k in range(1, 5)}
    still = {k: 1 - C[k] for k in range(1, 5)}
    e1 = np.abs(sum(late[k] for k in range(1, 5)) + still[4] - unrep).max()
    chk(e1 < 1e-9, f"G {m}: pathwise identity sum(late)+still_4 = unrep fails ({e1:g})")
    for k in range(1, 5):
        e2 = np.abs(still[k] - (unrep - sum(late[j] for j in range(1, k + 1)))).max()
        chk(e2 < 1e-9, f"G {m}: pathwise identity for still_+{k} fails ({e2:g})")
    chk((np.diff(C, axis=0) >= -1e-12).all(), f"G {m}: C_k not monotone pathwise")
    chk(((unrep >= 0) & (unrep <= 1)).all(), f"G {m}: unreported outside [0,1] on a path")
    pub_u = float(by[(m, "unreported_this_week", "0")]["median"])
    chk(abs(np.median(unrep) - pub_u) < 0.012,
        f"G {m}: independent replication of unreported_this_week "
        f"{np.median(unrep):.4f} vs published {pub_u:.4f}")
    for k in range(1, 5):
        for q, s in (("late_report_fraction", late[k]),
                     ("still_unreported_fraction", still[k])):
            pub = float(by[(m, q, f"+{k}")]["median"])
            chk(abs(np.median(s) - pub) < 0.015,
                f"G {m}/{q}/+{k}: replication {np.median(s):.4f} vs published {pub:.4f}")
    uu = float(by[(m, "unreported_this_week", "0")]["median"])
    lt = [float(by[(m, "late_report_fraction", f"+{k}")]["median"]) for k in range(1, 5)]
    sl = [float(by[(m, "still_unreported_fraction", f"+{k}")]["median"]) for k in range(1, 5)]
    chk(abs(sum(lt) + sl[3] - uu) <= 0.025,
        f"G {m}: median identity gap {sum(lt) + sl[3] - uu:+.4f} exceeds 0.025")
    for k in range(1, 5):
        chk(abs(sl[k - 1] - (uu - sum(lt[:k]))) <= 0.025,
            f"G {m}: median identity gap at +{k} "
            f"{sl[k-1] - (uu - sum(lt[:k])):+.4f} exceeds 0.025")

# ----------- H. denominator is the EVENTUALLY-REPORTED cohort, not all events --
wn_src = UNDERREP / "2026-12-15_full.csv"
if not wn_src.exists():
    wn_src = sorted(UNDERREP.glob("*_full.csv"))[-1]
wn = {r["metric"]: float(r["median"]) for r in csv.DictReader(wn_src.open())
      if r["country"] == "DRC" and r["quantity"] == "underreporting_rate"}
for m in ("cases", "deaths"):
    s4 = float(by[(m, "still_unreported_fraction", "+4")]["median"])
    chk(s4 < 0.6 * wn[m],
        f"H {m}: still_+4 {s4:.3f} is not far below the imported permanent undercount "
        f"{wn[m]:.3f} -- the (1 - w_never) factor may still be present")

# ------------- I. every current-outbreak figure used traces to the repo file ---
chk(P["anchor_cases"] == int(src[anchor][0]) and P["anchor_deaths"] == int(src[anchor][1]),
    "I params json anchor values do not match the repository series")
chk(P["counts"]["cases"]["observed"] == 370 and P["counts"]["deaths"]["observed"] == 214,
    "I cohort-week report-date flow does not match the repository series")
chk(P["counts"]["cases"]["observed_days"] == 6
    and P["counts"]["deaths"]["observed_days"] == 6,
    "I cohort-week should be 6/6 days of observed flow")
for m, col in (("cases", 0), ("deaths", 1)):
    lb = int(src[cws - timedelta(days=1)][col])
    hb = int(src[anchor][col])
    chk(P["counts"][m]["observed"] == hb - lb,
        f"I {m}: recorded flow {P['counts'][m]['observed']} != {hb} - {lb}")
for m in ("cases", "deaths"):
    obs = P["counts"][m]["observed"]
    exp = obs + P["sun_factor"][m] * obs / 6.0
    chk(abs(P["counts"][m]["completed"] - exp) < 1e-6,
        f"I {m}: completion {P['counts'][m]['completed']} != {exp}")
    chk(P["counts"][m]["completed"] >= obs,
        f"I {m}: completion below the observed flow")

# ------------- J. the evidence file and the params file describe the same week -
EV = json.loads(EVID_JSON.read_text())
chk(EV["frame"]["anchor_date"] == str(anchor)
    and EV["frame"]["current_week_ending"] == str(cwe),
    "J the evidence json describes a different week from the params json")
chk(EV["cohort_observed"]["cases"] == 370 and EV["cohort_observed"]["deaths"] == 214,
    "J evidence cohort flow does not match the CSV's frame")
chk(P["evidence_md5"] == EV["file_md5"],
    "J the params json records a different source-file md5 from the evidence json")
chk(EV["revision_triangle"]["n_restatements"] == 0,
    "J the vintage check found restatements -- the write-up claims a clean step")
chk(EV["new_parser_conflicts"]["all_explained_as_layout_change"] is True,
    "J the new parser conflicts are NOT all explained as a layout change")
# the three recorded Little's-law readings really are the measured ones
meas = [EV["little"][k]["multiplier"] for k in (
    "Mon-Fri vs wk to 2026-11-15 (pre-episode)",
    "Tue-Fri vs wk to 2026-11-15 (pre-episode)",
    "Mon-Sat vs wk to 2026-11-15 (pre-episode)")]
chk(sorted(meas) == sorted(P["little_readings"]),
    f"J recorded Little's-law readings {P['little_readings']} != measured {meas}")
chk(abs(EV["gauge_baseline_sweep"]["clean_mon_sat_mean"]
        - P["gauge_clean_baseline_mean"]) < 1e-9,
    "J the clean-baseline gauge mean recorded in the params json is not the measured one")

print(f"{n} checks, {len(fails)} failures")
for f in fails:
    print("  FAIL:", f)
raise SystemExit(1 if fails else 0)
