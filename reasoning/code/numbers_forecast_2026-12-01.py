#!/usr/bin/env python3.13
"""THE GENERATOR for the 2026-12-01 DRC reported-confirmed numbers forecast.

Imports numbers_model_2026-12-01.py UNCHANGED -- the same PARAMS, estimate() and simulate()
that the rolling-origin backtest and the width sweep scored -- draws 200 000 joint paths from
the anchor, and writes the marginal quantiles to forecasts/numbers/2026-12-01_full.csv.

NO VALUE IN THE CSV IS TYPED BY HAND.  Every figure is a marginal quantile of the simulated
joint distribution.  Deterministic (seed 20261201): re-running reproduces the CSV byte for byte.

Also writes reasoning/code/numbers_params_2026-12-01.json -- the full estimate, the shipped
PARAMS, the realised path dependence, and the arithmetic quoted in the reasoning file.
"""
import csv, datetime as dt, importlib.util, json, math
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location("m", REPO / "reasoning/code/numbers_model_2026-12-01.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

FORECAST_DATE = dt.date(2026, 12, 1)
CUTOFF = dt.date(2026, 12, 1)          # information cutoff 2026-12-01T01:00Z
N_PATHS = 200_000
SEED = 20261201

OUT_CSV = REPO / "forecasts/numbers/2026-12-01_full.csv"
OUT_JSON = REPO / "reasoning/code/numbers_params_2026-12-01.json"

fr = M.frame(FORECAST_DATE, cutoff=CUTOFF)
est = M.estimate(fr)
sim = M.simulate(fr, est, n_paths=N_PATHS, seed=SEED)
q = M.quantiles(sim)

anchor, hs = fr["anchor_date"], fr["horizons"]
dfa = [(h - anchor).days for h in hs]

HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
          "lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90").split(",")

rows = []
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        arr = q[(metric, typ)]                      # 19 quantiles x 4 horizons
        for k in range(4):
            vals = [int(arr[i, k]) for i in range(19)]
            # enforce the ascending ladder (Monte Carlo ties can only be equal, never crossed)
            for i in range(1, 19):
                vals[i] = max(vals[i], vals[i - 1])
            rows.append([FORECAST_DATE.isoformat(), anchor.isoformat(), dfa[k], "DRC",
                         metric, typ, f"+{k+1}", hs[k].isoformat()] + vals)

OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
with OUT_CSV.open("w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HEADER)
    w.writerows(rows)
print("wrote", OUT_CSV, len(rows), "rows")

# ------------------------------------------------------------------ provenance / trace -------
nc, nd_, cc, cd = sim["new_cases"], sim["new_deaths"], sim["cum_cases"], sim["cum_deaths"]
def sp(a, b):
    ra = np.argsort(np.argsort(a)); rb = np.argsort(np.argsort(b))
    return round(float(np.corrcoef(ra, rb)[0, 1]), 3)

P = {k: (list(v) if isinstance(v, tuple) else v) for k, v in M.PARAMS.items()}
prov = {
    "forecast_date": FORECAST_DATE.isoformat(), "cutoff": "2026-12-01T01:00Z",
    "anchor_date": anchor.isoformat(), "anchor_cases": fr["anchor_cases"],
    "anchor_deaths": fr["anchor_deaths"],
    "anchor_weekday": anchor.strftime("%A"),
    "horizons": [h.isoformat() for h in hs], "days_from_anchor": dfa,
    "window_lengths_days": [dfa[0]] + [7, 7, 7],
    "n_paths": N_PATHS, "seed": SEED,
    "PARAMS": P,
    "estimate": {
        "L0_cases_per_day": est["L0"], "L0_per_week": est["L0"] * 7,
        "r_fit_per_day": est["r_fit"], "r0_per_day": est["r0"],
        "r0_weekly_factor": math.exp(est["r0"] * 7),
        "rho": est["rho"], "rho_times_L0_per_week": est["rho"] * est["L0"] * 7,
        "growth_fits": est["growth_fits"], "level_windows": est["level_windows"],
        "rho_windows": est["rho_windows"],
        "weekday_cases": est["weekday_cases"], "weekday_deaths": est["weekday_deaths"]},
    "median_new": {"cases": [int(np.median(nc[:, k])) for k in range(4)],
                   "deaths": [int(np.median(nd_[:, k])) for k in range(4)]},
    "mean_new": {"cases": [round(float(nc[:, k].mean()), 1) for k in range(4)],
                 "deaths": [round(float(nd_[:, k].mean()), 1) for k in range(4)]},
    "implied_weekly_rate_from_medians": {
        "cases": [round(int(np.median(nc[:, k])) / 7 * 7, 1) for k in range(4)],
        "deaths": [round(int(np.median(nd_[:, k])) / 7 * 7, 1) for k in range(4)]},
    "spearman_new_cases": [[sp(nc[:, i], nc[:, j]) for j in range(4)] for i in range(4)],
    "spearman_cases_deaths_within_window": [sp(nc[:, k], nd_[:, k]) for k in range(4)],
    "sum_of_new_medians_vs_cum_median": {
        "cases": {"anchor_plus_sum_new_medians":
                      fr["anchor_cases"] + sum(int(np.median(nc[:, k])) for k in range(4)),
                  "published_cum_plus4_median": int(np.median(cc[:, 3]))},
        "deaths": {"anchor_plus_sum_new_medians":
                       fr["anchor_deaths"] + sum(int(np.median(nd_[:, k])) for k in range(4)),
                   "published_cum_plus4_median": int(np.median(cd[:, 3]))}},
    "published_widths_pct_of_median": {
        "cases_w50": [round(float((np.quantile(nc[:, k], .75) - np.quantile(nc[:, k], .25))
                                  / np.median(nc[:, k])), 4) for k in range(4)],
        "cases_w90": [round(float((np.quantile(nc[:, k], .95) - np.quantile(nc[:, k], .05))
                                  / np.median(nc[:, k])), 4) for k in range(4)],
        "deaths_w50": [round(float((np.quantile(nd_[:, k], .75) - np.quantile(nd_[:, k], .25))
                                   / np.median(nd_[:, k])), 4) for k in range(4)],
        "deaths_w90": [round(float((np.quantile(nd_[:, k], .95) - np.quantile(nd_[:, k], .05))
                                   / np.median(nd_[:, k])), 4) for k in range(4)]},
    "P_decline_vs_anchor_week": {
        "cases_plus1_below_480": round(float((nc[:, 0] < 480).mean()), 3),
        "cases_plus4_below_480": round(float((nc[:, 3] < 480).mean()), 3),
        "cases_plus4_below_400": round(float((nc[:, 3] < 400).mean()), 3),
        "cases_plus4_above_560": round(float((nc[:, 3] > 560).mean()), 3),
        "deaths_plus4_below_250": round(float((nd_[:, 3] < 250).mean()), 3)},
}
OUT_JSON.write_text(json.dumps(prov, indent=1, default=float))
print("wrote", OUT_JSON)
print()
print("anchor", anchor, fr["anchor_cases"], fr["anchor_deaths"], "(", anchor.strftime("%A"), ")")
print("days_from_anchor", dfa)
print("median new cases ", prov["median_new"]["cases"])
print("median new deaths", prov["median_new"]["deaths"])
print("L0/wk", round(est["L0"] * 7, 2), " rho", round(est["rho"], 4),
      " rho*L0/wk", round(est["rho"] * est["L0"] * 7, 2))
