#!/usr/bin/env python3
"""DIAGNOSTICS for round 2026-12-29, quoted in the reasoning file.

Re-runs the shipped simulation (same model, same seed, same path count) and reports the things a
single row of the CSV cannot say: the implied log-sds behind the published 50% bands, the
realised dependence between horizons, joint statements over the four-week block, and the naive
sanity benchmarks.  Writes numbers_diag_2026-12-29.json.
"""
import csv, json, math, datetime as dt
from pathlib import Path
import numpy as np
import importlib.util

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
spec = importlib.util.spec_from_file_location("nm", HERE / "numbers_model_2026-12-29.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

FD, CUT, SEED, NP_ = dt.date(2026, 12, 29), dt.date(2026, 12, 29), 20261229, 400_000

fr = M.frame(FD, cutoff=CUT)
est = M.estimate(fr)
sim = M.simulate(fr, est, n_paths=NP_, seed=SEED)
q = M.quantiles(sim)
D = {}

# --- implied log-sd behind each published 50% band ------------------------------------------
D["implied_logsd_from_50pct_band"] = {}
for m in ("cases", "deaths"):
    arr = q[(m, "new")]
    D["implied_logsd_from_50pct_band"][m] = [
        float((math.log(arr[14, k]) - math.log(arr[4, k])) / 2.0 / 0.6744897501960817)
        for k in range(4)]

# --- dependence -----------------------------------------------------------------------------
for m, key in (("cases", "new_cases"), ("deaths", "new_deaths")):
    L = np.log(np.maximum(sim[key], 1.0))
    D["corr_log_new_%s" % m] = np.corrcoef(L.T).round(4).tolist()
D["corr_cases_deaths_same_horizon"] = [
    float(np.corrcoef(np.log(np.maximum(sim["new_cases"][:, k], 1.0)),
                      np.log(np.maximum(sim["new_deaths"][:, k], 1.0)))[0, 1]) for k in range(4)]

# --- joint statements the marginals cannot make ---------------------------------------------
tot_c = sim["new_cases"].sum(axis=1); tot_d = sim["new_deaths"].sum(axis=1)
D["four_week_total_cases"] = dict(median=float(np.median(tot_c)),
                                  lo90=float(np.quantile(tot_c, .05)),
                                  hi90=float(np.quantile(tot_c, .95)),
                                  sum_of_published_medians=int(sum(q[("cases", "new")][9, :])))
D["four_week_total_deaths"] = dict(median=float(np.median(tot_d)),
                                   lo90=float(np.quantile(tot_d, .05)),
                                   hi90=float(np.quantile(tot_d, .95)),
                                   sum_of_published_medians=int(sum(q[("deaths", "new")][9, :])))
D["P_cum_cases_ge_15500_at_+4"] = float(np.mean(sim["cum_cases"][:, 3] >= 15500))
D["P_cum_cases_ge_16000_at_+4"] = float(np.mean(sim["cum_cases"][:, 3] >= 16000))
D["P_cum_deaths_ge_8000_at_+4"] = float(np.mean(sim["cum_deaths"][:, 3] >= 8000))
# is the model actually undecided about direction?
D["P_week4_below_week1_per7d"] = float(np.mean(sim["new_cases"][:, 3]
                                               < sim["new_cases"][:, 0] * 7.0 / 9.0))

# --- sanity benchmarks ----------------------------------------------------------------------
a = fr["anchor_date"]
def rate(s, W):
    lo = max(d for d in s if d <= a - dt.timedelta(days=W))
    return (s[a] - s[lo]) / (a - lo).days
spans = [9, 7, 7, 7]
D["benchmarks"] = {}
for m, s in (("cases", fr["cases"]), ("deaths", fr["deaths"])):
    D["benchmarks"][m] = dict(
        shipped_median=[int(q[(m, "new")][9, k]) for k in range(4)],
        naive_last7=[round(rate(s, 7) * sp, 1) for sp in spans],
        persist_28day=[round(rate(s, 28) * sp, 1) for sp in spans],
        persist_4week_mean=[round(((s[a] - s[max(d for d in s if d <= a - dt.timedelta(days=28))])
                                   / 4.0) * sp / 7.0, 1) for sp in spans],
        weekly_equivalent_of_shipped=[round(q[(m, "new")][9, k] * 7.0 / spans[k], 1)
                                      for k in range(4)])

# --- the last fully/partly observed round, re-scored here for the reasoning file --------------
FC, FD_ = M.load_series(dt.date(2027, 12, 31))
prev = list(csv.DictReader((REPO / "forecasts/numbers/2026-12-22_full.csv").open()))
pa = dt.date.fromisoformat(prev[0]["anchor_date"])
obs_days = (max(FC) - pa).days
D["previous_round_2026_12_22"] = dict(
    anchor=str(pa), anchor_cases=FC[pa], anchor_deaths=FD_[pa],
    window_days=9, observed_days=obs_days,
    observed_cases=FC[max(FC)] - FC[pa], observed_deaths=FD_[max(FD_)] - FD_[pa],
    prorated_cases=(FC[max(FC)] - FC[pa]) * 9.0 / obs_days,
    prorated_deaths=(FD_[max(FD_)] - FD_[pa]) * 9.0 / obs_days,
    realised_rho=(FD_[max(FD_)] - FD_[pa]) / (FC[max(FC)] - FC[pa]))
for r in prev:
    if r["type"] == "new" and r["horizon"] == "+1":
        pr = D["previous_round_2026_12_22"]["prorated_%s" % r["metric"]]
        qs = np.array([float(r[n]) for n in M.QNAMES])
        D["previous_round_2026_12_22"]["%s_median" % r["metric"]] = float(r["median"])
        D["previous_round_2026_12_22"]["%s_ratio" % r["metric"]] = pr / float(r["median"])
        D["previous_round_2026_12_22"]["%s_pit" % r["metric"]] = float(
            np.interp(pr, qs, M.QLEVELS))

(HERE / "numbers_diag_2026-12-29.json").write_text(json.dumps(D, indent=1, default=str))
print(json.dumps(D, indent=1, default=str))
