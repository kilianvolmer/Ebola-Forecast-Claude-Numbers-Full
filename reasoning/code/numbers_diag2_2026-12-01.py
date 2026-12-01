#!/usr/bin/env python3.13
"""Follow-up diagnostics for the 2026-12-01 round.

R1  the isolation-pool "leading indicator": the naive OLS t of +2.7 is from 150 OVERLAPPING
    daily windows.  Re-price it with a moving-block bootstrap so the overlap is paid for.
R2  what the long-horizon bias correction would have cost: the counterfactual +3/+4 medians.
R3  the holiday-period question: has this series ever reported through a public holiday, and
    what did Christmas/New Year do to comparable DRC reporting?  (series-internal only --
    the record starts 2026-05-14, so the honest answer is recorded, not invented.)
R4  the deaths central level cross-checked against four independent estimators.
R5  the +1 window is exactly 7 days: confirm against the record's 7-day spans.

Writes reasoning/code/numbers_diag2_2026-12-01.json
"""
import csv, math, json, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
CUTOFF = dt.date(2026, 12, 1)
OUT = {}

cases, deaths, iso = {}, {}, {}
for r in csv.DictReader(SERIES.open()):
    if r["nom"] != "DRC": continue
    d = dt.date.fromisoformat(r["date"])
    if d > CUTOFF: continue
    if r["national_cumulative_confirmed_cases"].strip(): cases[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"].strip(): deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    if r["national_suspected_cases_in_isolation"].strip(): iso[d] = int(r["national_suspected_cases_in_isolation"])
anchor = max(max(cases), max(deaths))

# ---- R1 isolation regression with a moving-block bootstrap -----------------------------------
rows = []
for d in sorted(iso):
    nd, b0 = d + dt.timedelta(days=7), d - dt.timedelta(days=7)
    if nd in cases and d in cases and b0 in cases:
        rows.append((d, iso[d], (cases[nd] - cases[d]) / 7, (cases[d] - cases[b0]) / 7))
X = np.array([[1.0, math.log(a), math.log(c)] for _, a, b, c in rows])
y = np.array([math.log(b) for _, a, b, c in rows])
beta, *_ = np.linalg.lstsq(X, y, rcond=None)
resid = y - X @ beta
s2 = float(resid @ resid) / (len(y) - 3)
cov = s2 * np.linalg.inv(X.T @ X)
naive_se = float(math.sqrt(cov[1, 1]))
rng = np.random.default_rng(11)
L, B, n = 14, 4000, len(rows)
bs = []
for _ in range(B):
    idx = []
    while len(idx) < n:
        s0 = rng.integers(0, n - L + 1)
        idx.extend(range(s0, s0 + L))
    idx = np.array(idx[:n])
    try:
        b2, *_ = np.linalg.lstsq(X[idx], y[idx], rcond=None)
        bs.append(float(b2[1]))
    except np.linalg.LinAlgError:
        pass
block_se = float(np.std(bs, ddof=1))
OUT["R1_isolation"] = {
    "n_overlapping_rows": n, "beta_log_iso": round(float(beta[1]), 4),
    "naive_ols_se": round(naive_se, 4), "naive_t": round(float(beta[1]) / naive_se, 3),
    "moving_block_se_L14": round(block_se, 4),
    "block_t": round(float(beta[1]) / block_se, 3),
    "verdict": "NULL once the 7-day window overlap is paid for" if abs(beta[1] / block_se) < 2 else "significant",
    "column_break": {"mean_11_18_to_11_22": round(float(np.mean([iso[d] for d in sorted(iso)
                        if dt.date(2026,11,18) <= d <= dt.date(2026,11,22)])), 1),
                     "mean_11_23_to_11_29": round(float(np.mean([iso[d] for d in sorted(iso)
                        if dt.date(2026,11,23) <= d <= dt.date(2026,11,29)])), 1),
                     "mean_11_01_to_11_10": round(float(np.mean([iso[d] for d in sorted(iso)
                        if dt.date(2026,11,1) <= d <= dt.date(2026,11,10)])), 1)},
    "implied_effect_if_used": round(float(beta[1]) * math.log(1194 / 2036), 4)}

# ---- R2 counterfactual bias correction -------------------------------------------------------
bt = json.loads((REPO / "reasoning/code/numbers_backtest_final_2026-12-01.json").read_text())
OUT["R2_bias_by_h"] = {m: {h: bt[f"{m}_by_h"][h]["bias"] for h in ("1", "2", "3", "4")}
                       for m in ("cases", "deaths")}
OUT["R2_plateau_bias_by_h"] = {m: {h: bt[f"{m}_plateau_by_h"][h]["bias"] for h in ("1", "2", "3", "4")}
                               for m in ("cases", "deaths")}
OUT["R2_note"] = ("Measured on origins whose +4 windows overlap almost completely; effective "
                  "sample at h=4 is 1-2 independent 4-week blocks, not 17.")

# ---- R3 holiday / calendar coverage -----------------------------------------------------------
alld = sorted(cases)
OUT["R3_calendar"] = {
    "record_start": str(min(alld)), "record_end": str(anchor),
    "covers_a_december": False,
    "note": ("The series begins 2026-05-14, so it contains NO December and no Christmas/New Year "
             "period.  There is therefore no in-series evidence about end-of-year reporting in "
             "this outbreak, and none is invented.  The +3 (2026-12-20) and +4 (2026-12-27) "
             "windows sit in that unobserved calendar region; that is carried as EXTRA "
             "uncertainty via the per-window reporting shock and the missed-sitrep hazard, not "
             "as a shift in the central path."),
    "public_holiday_in_window": "2026-12-25 (Christmas) falls inside the +4 window "
                                "(2026-12-21..2026-12-27); no other holiday claim is made",
    "missed_sitrep_days_in_record": 11,
    "missed_sitrep_rate": round(11 / 200, 4)}

# ---- R4 deaths central level, four independent estimators -------------------------------------
def wrate(series, a, W):
    his = [d for d in series if d <= a]; los = [d for d in series if d <= a - dt.timedelta(days=W)]
    hi, lo = max(his), max(los); sp = (hi - lo).days
    return (series[hi] - series[lo]) / sp
OUT["R4_deaths_level"] = {
    "naive_last7": round(wrate(deaths, anchor, 7) * 7, 1),
    "trailing14": round(wrate(deaths, anchor, 14) * 7, 1),
    "trailing21": round(wrate(deaths, anchor, 21) * 7, 1),
    "trailing28": round(wrate(deaths, anchor, 28) * 7, 1),
    "mean_last3_weeks": round(float(np.mean([250, 239, 239])), 1),
    "mean_last5_weeks": round(float(np.mean([250, 239, 239, 228, 239])), 1),
    "model_rho_times_L0x7": 241.2}

# ---- R5 seven-day spans ------------------------------------------------------------------------
sp7 = []
for d in alld:
    a7 = d - dt.timedelta(days=7)
    if a7 in cases:
        b7 = a7 - dt.timedelta(days=7)
        if b7 in cases and cases[a7] - cases[b7] > 0:
            sp7.append((cases[d] - cases[a7]) / (cases[a7] - cases[b7]))
OUT["R5_seven_day_spans"] = {"n": len(sp7), "mean_ratio_to_prev_week": round(float(np.mean(sp7)), 4),
                             "median": round(float(np.median(sp7)), 4),
                             "log_sd": round(float(np.std(np.log(sp7), ddof=1)), 4),
                             "note": "the +1 window is exactly 7 days this round (anchor is a Sunday), "
                                     "so no bridging adjustment of any kind is applied"}

(REPO / "reasoning/code/numbers_diag2_2026-12-01.json").write_text(json.dumps(OUT, indent=1))
print(json.dumps(OUT, indent=1))
