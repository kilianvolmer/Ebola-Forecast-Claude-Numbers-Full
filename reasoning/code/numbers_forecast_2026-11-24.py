#!/usr/bin/env python3.13
"""THE GENERATOR for forecasts/numbers/2026-11-24_full.csv.

Writes the shipped CSV, the parameter echo numbers_params_2026-11-24.json, and the trace tables
quoted in reasoning/2026-11-24_numbers-forecast-full.md.  No value in the CSV is typed by hand:
every figure is a marginal quantile of the joint Monte Carlo in numbers_model_2026-11-24.py.
"""
import csv, datetime as dt, importlib.util, json, math
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location("m", REPO / "reasoning/code/numbers_model_2026-11-24.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

FORECAST_DATE = dt.date(2026, 11, 24)
CUTOFF        = dt.date(2026, 11, 24)        # information cutoff 2026-11-24T01:00Z
N_PATHS       = 200_000
SEED          = 20261124
OUT_CSV       = REPO / "forecasts/numbers/2026-11-24_full.csv"

fr  = M.frame(FORECAST_DATE, cutoff=CUTOFF)
est = M.estimate(fr)
sim = M.simulate(fr, est, n_paths=N_PATHS, seed=SEED)
q   = M.quantiles(sim)

anchor, A_C, A_D = fr["anchor_date"], fr["anchor_cases"], fr["anchor_deaths"]
hs = fr["horizons"]
dfa = [(h - anchor).days for h in hs]

print(f"forecast_date {FORECAST_DATE}   anchor {anchor}  cases {A_C}  deaths {A_D}")
print("horizons", [h.isoformat() for h in hs], "days_from_anchor", dfa)
print(f"L0 = {est['L0']:.5f} cases/day  ({est['L0']*7:.2f}/week)   r_fit = {est['r_fit']:.7f}"
      f"  r0 = {est['r0']:.7f}  (weekly x{math.exp(7*est['r0']):.5f})   rho = {est['rho']:.6f}")
print("growth fits:", {k: round(v, 6) for k, v in est["growth_fits"].items()})
print("level windows:", {k: {kk: round(vv, 4) for kk, vv in v.items()} for k, v in est["level_windows"].items()})
print("rho windows:", {k: round(v, 6) for k, v in est["rho_windows"].items()})
print("weekday cases (shrunk):", {k: round(v, 4) for k, v in est["weekday_cases"].items()})

# ---- enforce the specification's identities, then write ------------------------------------
HDR = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
       + ",".join(M.QNAMES)).split(",")

rows = []
for metric in ("cases", "deaths"):
    anch = A_C if metric == "cases" else A_D
    qn = q[(metric, "new")].astype(np.int64).copy()      # (19, 4)
    qc = q[(metric, "cumulative")].astype(np.int64).copy()
    # monotone in the quantile index (Monte Carlo rounding can tie, never invert)
    qn = np.maximum.accumulate(qn, axis=0)
    qc = np.maximum.accumulate(qc, axis=0)
    qn = np.maximum(qn, 0)
    # +1 cumulative = anchor + +1 new, quantile by quantile (exact identity)
    qc[:, 0] = anch + qn[:, 0]
    # cumulative >= anchor and non-decreasing across horizons, at every quantile
    qc = np.maximum(qc, anch)
    qc = np.maximum.accumulate(qc, axis=1)
    for typ, arr in (("new", qn), ("cumulative", qc)):
        for k in range(4):
            rows.append([FORECAST_DATE.isoformat(), anchor.isoformat(), dfa[k], "DRC",
                         metric, typ, f"+{k+1}", hs[k].isoformat()] + [int(x) for x in arr[:, k]])

order = {("cases", "new"): 0, ("cases", "cumulative"): 1,
         ("deaths", "new"): 2, ("deaths", "cumulative"): 3}
rows.sort(key=lambda r: (order[(r[4], r[5])], r[6]))

OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
with OUT_CSV.open("w", newline="") as fh:
    w = csv.writer(fh); w.writerow(HDR); w.writerows(rows)
print("\nwrote", OUT_CSV, len(rows), "data rows")
for r in rows:
    print(",".join(str(x) for x in r))

# ---- parameter echo + trace ----------------------------------------------------------------
params = {k: (list(v.items()) if isinstance(v, dict) else v) for k, v in M.PARAMS.items()}
echo = {"forecast_date": FORECAST_DATE.isoformat(), "cutoff": CUTOFF.isoformat(),
        "anchor_date": anchor.isoformat(), "anchor_cases": A_C, "anchor_deaths": A_D,
        "horizons": [h.isoformat() for h in hs], "days_from_anchor": dfa,
        "n_paths": N_PATHS, "seed": SEED, "PARAMS": params,
        "estimate": {"L0": est["L0"], "L0_per_week": est["L0"] * 7, "r_fit": est["r_fit"],
                     "r0": est["r0"], "r0_weekly_factor": math.exp(7 * est["r0"]),
                     "rho": est["rho"], "rho_times_L0_per_week": est["rho"] * est["L0"] * 7,
                     "growth_fits": {str(k): v for k, v in est["growth_fits"].items()},
                     "level_windows": {str(k): v for k, v in est["level_windows"].items()},
                     "rho_windows": {str(k): v for k, v in est["rho_windows"].items()},
                     "weekday_cases": {str(k): v for k, v in est["weekday_cases"].items()},
                     "weekday_deaths": {str(k): v for k, v in est["weekday_deaths"].items()}}}

# dependence structure actually realised in the shipped simulation
def spearman(a, b):
    ra = np.argsort(np.argsort(a)); rb = np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])
nc = sim["new_cases"]; nd_ = sim["new_deaths"]
echo["spearman_new_cases"] = [[round(spearman(nc[:, i], nc[:, j]), 3) for j in range(4)] for i in range(4)]
echo["spearman_cases_deaths_within_window"] = [round(spearman(nc[:, k], nd_[:, k]), 3) for k in range(4)]
echo["sum_of_new_medians_vs_cum_median"] = {
    "cases": {"anchor_plus_sum_new_medians": int(A_C + sum(int(q[("cases", "new")][9, k]) for k in range(4))),
              "published_cum_plus4_median": int(q[("cases", "cumulative")][9, 3])},
    "deaths": {"anchor_plus_sum_new_medians": int(A_D + sum(int(q[("deaths", "new")][9, k]) for k in range(4))),
               "published_cum_plus4_median": int(q[("deaths", "cumulative")][9, 3])}}
# mean new counts per window (for the arithmetic trace in the reasoning file)
echo["mean_new"] = {"cases": [round(float(nc[:, k].mean()), 1) for k in range(4)],
                    "deaths": [round(float(nd_[:, k].mean()), 1) for k in range(4)]}
echo["median_new"] = {"cases": [int(q[("cases", "new")][9, k]) for k in range(4)],
                      "deaths": [int(q[("deaths", "new")][9, k]) for k in range(4)]}
echo["implied_weekly_rate_from_medians"] = {
    "cases": [round(echo["median_new"]["cases"][0] * 7 / dfa[0], 1)] +
             [echo["median_new"]["cases"][k] for k in (1, 2, 3)],
    "deaths": [round(echo["median_new"]["deaths"][0] * 7 / dfa[0], 1)] +
              [echo["median_new"]["deaths"][k] for k in (1, 2, 3)]}
(REPO / "reasoning/code/numbers_params_2026-11-24.json").write_text(json.dumps(echo, indent=1, default=str))
print("\nspearman new_cases across horizons:", echo["spearman_new_cases"])
print("spearman cases<->deaths within window:", echo["spearman_cases_deaths_within_window"])
print("mean new:", echo["mean_new"])
print("median new:", echo["median_new"])
print("implied weekly rate from medians:", echo["implied_weekly_rate_from_medians"])
print("sum-of-medians vs cumulative median:", echo["sum_of_new_medians_vs_cum_median"])
