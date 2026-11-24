#!/usr/bin/env python3
"""
Self-check for forecasts/future_underreporting/2026-11-24_full.csv.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-11-24.

Verifies, independently of the generating script where it can:
  A  header matches the contract EXACTLY, 18 data rows, DRC only
  B  frame fields (forecast_date / anchor_date / current_week_ending) are the ones
     the series and the calendar imply, re-derived here from the raw CSV
  C  horizon grid: horizon 0 for unreported_this_week, +1..+4 for the other two,
     horizon_week_ending = current_week_ending + 7k
  D  every value is a 3-decimal fraction in [0, 1]
  E  quantile ordering lo90 <= lo80 <= ... <= median <= ... <= hi90 on every row
  F  still_unreported non-increasing in k AND <= unreported_this_week at EVERY
     quantile level (all 19 columns)
  G  the three identities hold EXACTLY on the underlying sample paths (the model is
     re-run here with the same seed) and approximately at the medians
  H  the denominator is the EVENTUALLY-REPORTED cohort: still_+4 must be small
     relative to the permanent undercount imported by the separate task, i.e. the
     published numbers must NOT be the w_never-inclusive ones

Interpreter: /usr/bin/python3.13
"""
import csv
import importlib.util
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np

# The generating script's filename contains hyphens, so load it by path.
_spec = importlib.util.spec_from_file_location(
    "late_reporting_nowcast", Path(__file__).with_name("late_reporting_nowcast_2026-11-24.py"))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
CSV_PATH = ROOT / "forecasts/future_underreporting/2026-11-24_full.csv"
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
          "horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,"
          "median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QCOLS = HEADER.split(",")[8:]
fails, checks = [], 0


def ck(cond, msg):
    global checks
    checks += 1
    if not cond:
        fails.append(msg)


raw = CSV_PATH.read_text().rstrip("\n").split("\n")
ck(raw[0] == HEADER, f"A: header mismatch\n got {raw[0]}\n want {HEADER}")
rows = list(csv.DictReader(CSV_PATH.open()))
ck(len(rows) == 18, f"A: expected 18 data rows, got {len(rows)}")
ck(all(r["country"] == "DRC" for r in rows), "A: non-DRC row present")
ck(sorted({r["metric"] for r in rows}) == ["cases", "deaths"], "A: metric set wrong")
for m in ("cases", "deaths"):
    sub = [r for r in rows if r["metric"] == m]
    ck(len(sub) == 9, f"A: {m} has {len(sub)} rows, want 9")
    ck(sum(1 for r in sub if r["quantity"] == "unreported_this_week") == 1,
       f"A: {m} unreported_this_week row count")
    ck(sorted(r["horizon"] for r in sub if r["quantity"] == "late_report_fraction")
       == ["+1", "+2", "+3", "+4"], f"A: {m} late_report_fraction horizons")
    ck(sorted(r["horizon"] for r in sub if r["quantity"] == "still_unreported_fraction")
       == ["+1", "+2", "+3", "+4"], f"A: {m} still_unreported_fraction horizons")

# --- B: frame re-derived from the raw series -------------------------------
drows = list(csv.DictReader(DAILY.open()))
cum = [(date.fromisoformat(r["date"]), r["national_cumulative_confirmed_cases"],
        r["national_cumulative_confirmed_deaths"]) for r in drows]
anchor = max(d for d, c, dd in cum if c or dd)
fd = date(2026, 11, 24)
cwe = fd - timedelta(days=(fd.weekday() + 1) % 7)
ck(cwe == date(2026, 11, 22) and cwe.weekday() == 6, "B: current_week_ending")
ck(anchor == date(2026, 11, 20), f"B: anchor_date re-derived as {anchor}")
for r in rows:
    ck(r["forecast_date"] == "2026-11-24", "B: forecast_date")
    ck(r["anchor_date"] == str(anchor), "B: anchor_date column")
    ck(r["current_week_ending"] == str(cwe), "B: current_week_ending column")

# --- C: horizon grid --------------------------------------------------------
for r in rows:
    k = 0 if r["quantity"] == "unreported_this_week" else int(r["horizon"])
    ck(r["horizon"] == ("0" if k == 0 else f"+{k}"), f"C: horizon label {r['horizon']}")
    ck(r["horizon_week_ending"] == str(cwe + timedelta(days=7 * k)),
       f"C: horizon_week_ending for {r['metric']}/{r['quantity']}/{r['horizon']}")

# --- D, E -------------------------------------------------------------------
for r in rows:
    vals = []
    for c in QCOLS:
        t = r[c]
        ck(len(t.split(".")[-1]) == 3 and "." in t, f"D: {c}={t} not 3 decimals")
        v = float(t)
        ck(0.0 <= v <= 1.0, f"D: {c}={v} outside [0,1]")
        vals.append(v)
    ck(all(a <= b for a, b in zip(vals, vals[1:])),
       f"E: quantiles not ascending for {r['metric']}/{r['quantity']}/{r['horizon']}")

# --- F: monotone still_unreported at every quantile level -------------------
for m in ("cases", "deaths"):
    unrep = {c: float([r for r in rows if r["metric"] == m
                       and r["quantity"] == "unreported_this_week"][0][c]) for c in QCOLS}
    still = {k: {c: float([r for r in rows if r["metric"] == m
                           and r["quantity"] == "still_unreported_fraction"
                           and r["horizon"] == f"+{k}"][0][c]) for c in QCOLS}
             for k in range(1, 5)}
    for c in QCOLS:
        for k in range(1, 5):
            ck(still[k][c] <= unrep[c] + 1e-12,
               f"F: {m} still_+{k}[{c}]={still[k][c]} > unreported[{c}]={unrep[c]}")
        for k in range(1, 4):
            ck(still[k + 1][c] <= still[k][c] + 1e-12,
               f"F: {m} still not non-increasing at {c}: "
               f"+{k}={still[k][c]} -> +{k + 1}={still[k + 1][c]}")

# --- G: identities ----------------------------------------------------------
TOL_MED = 0.025
rng = np.random.default_rng(M.SEED)
pathmax = {}
for m in ("cases", "deaths"):
    out = M.run(m, rng, verbose=False)
    C = out["C"]
    lhs = sum(out["late"][k] for k in range(1, 5)) + out["still"][4]
    e1 = float(np.max(np.abs(lhs - out["unrep"])))
    e2 = 0.0
    for k in range(1, 5):
        rhs = out["unrep"] - sum(out["late"][j] for j in range(1, k + 1))
        e2 = max(e2, float(np.max(np.abs(out["still"][k] - rhs))))
    pathmax[m] = (e1, e2)
    ck(e1 < 1e-9, f"G: {m} pathwise sum identity max error {e1:.2e}")
    ck(e2 < 1e-9, f"G: {m} pathwise cumulative identity max error {e2:.2e}")
    ck(bool(np.all(np.diff(C, axis=0) >= -1e-12)), f"G: {m} C_k not pathwise monotone")

for m in ("cases", "deaths"):
    u = float([r for r in rows if r["metric"] == m
               and r["quantity"] == "unreported_this_week"][0]["median"])
    lt = [float([r for r in rows if r["metric"] == m
                 and r["quantity"] == "late_report_fraction"
                 and r["horizon"] == f"+{k}"][0]["median"]) for k in range(1, 5)]
    sl = [float([r for r in rows if r["metric"] == m
                 and r["quantity"] == "still_unreported_fraction"
                 and r["horizon"] == f"+{k}"][0]["median"]) for k in range(1, 5)]
    g1 = abs(sum(lt) + sl[3] - u)
    ck(g1 <= TOL_MED, f"G: {m} median sum identity gap {g1:.4f} > {TOL_MED}")
    for k in range(1, 5):
        g2 = abs(sl[k - 1] - (u - sum(lt[:k])))
        ck(g2 <= TOL_MED, f"G: {m} median cumulative gap at +{k} = {g2:.4f}")
    print(f"  median identity gaps {m}: sum {g1:+.4f}; "
          + " ".join(f"+{k} {sl[k - 1] - (u - sum(lt[:k])):+.4f}" for k in range(1, 5)))

# --- H: denominator is the eventually-reported cohort -----------------------
# If the published numbers still carried the (1 - w_never) factor, still_+4 would be
# AT LEAST w_never (0.440 cases / 0.284 deaths at the imported estimator's 2026-11-17
# vintage).  Assert they are comfortably below that.
src, md5, wn = M.load_wnever(anchor)
for m, floor in (("cases", wn["cases"]["mean"]), ("deaths", wn["deaths"]["mean"])):
    s4 = float([r for r in rows if r["metric"] == m
                and r["quantity"] == "still_unreported_fraction"
                and r["horizon"] == "+4"][0]["median"])
    ck(s4 < floor * 0.6,
       f"H: {m} still_+4 median {s4:.3f} is not clearly below the permanent "
       f"undercount {floor:.3f} -- the w_never factor may still be present")
    print(f"  H {m}: still_+4 {s4:.3f} vs imported permanent undercount {floor:.3f} "
          f"(separate task) -> denominator is the eventually-reported cohort")

print(f"\npathwise identity max errors: " +
      "  ".join(f"{m} {a:.1e}/{b:.1e}" for m, (a, b) in pathmax.items()))
print(f"{checks} checks run, {len(fails)} failures")
for f in fails:
    print("  FAIL " + f)
sys.exit(1 if fails else 0)
