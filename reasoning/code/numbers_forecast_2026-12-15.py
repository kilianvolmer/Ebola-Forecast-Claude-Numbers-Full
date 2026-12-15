#!/usr/bin/env python3
"""THE GENERATOR, round 2026-12-15.

Writes forecasts/numbers/2026-12-15_full.csv (16 rows) and
reasoning/code/numbers_params_2026-12-15.json.

NO VALUE IN THE CSV IS TYPED BY HAND.  Every figure is a marginal quantile of the simulated joint
distribution produced by numbers_model_2026-12-15.simulate(), which accumulates `new` and
`cumulative` path by path so that cumulative = anchor + cumsum(new) holds on every path.
Deterministic: seed 20261215, 200 000 paths; re-running reproduces the CSV byte for byte.
"""
import csv, json, math, datetime as dt, importlib.util, sys
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location(
    "m15", REPO / "reasoning/code/numbers_model_2026-12-15.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

FORECAST_DATE = dt.date(2026, 12, 15)
CUTOFF = dt.date(2026, 12, 15)
N_PATHS, SEED = 200_000, 20261215

fr = M.frame(FORECAST_DATE, cutoff=CUTOFF)
assert fr["anchor_date"] == dt.date(2026, 12, 12), fr["anchor_date"]
assert fr["anchor_cases"] == 13210 and fr["anchor_deaths"] == 6598
assert [str(h) for h in fr["horizons"]] == ["2026-12-20", "2026-12-27", "2027-01-03", "2027-01-10"]
dfa = [(h - fr["anchor_date"]).days for h in fr["horizons"]]
assert dfa == [8, 15, 22, 29], dfa

est = M.estimate(fr)
sim = M.simulate(fr, est, n_paths=N_PATHS, seed=SEED)
q = M.quantiles(sim)

out = REPO / "forecasts/numbers"
out.mkdir(parents=True, exist_ok=True)
path = out / f"{FORECAST_DATE}_full.csv"
n = 2
while path.exists() and "--overwrite" not in sys.argv:
    path = out / f"{FORECAST_DATE}_full_v{n}.csv"; n += 1

HEAD = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
        "horizon", "horizon_date"] + M.QNAMES
with path.open("w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HEAD)
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            lad = q[(metric, typ)]
            for k in range(4):
                w.writerow([str(FORECAST_DATE), str(fr["anchor_date"]), dfa[k], "DRC",
                            metric, typ, f"+{k+1}", str(fr["horizons"][k])]
                           + [int(v) for v in lad[:, k]])

# --- params / trace file --------------------------------------------------------------------
sp = {}
for a in range(4):
    for b in range(4):
        sp[f"{a+1}_{b+1}"] = round(float(np.corrcoef(
            np.argsort(np.argsort(sim["new_cases"][:, a])),
            np.argsort(np.argsort(sim["new_cases"][:, b])))[0, 1]), 4)
cd = {k + 1: round(float(np.corrcoef(
        np.argsort(np.argsort(sim["new_cases"][:, k])),
        np.argsort(np.argsort(sim["new_deaths"][:, k])))[0, 1]), 4) for k in range(4)}

lam_r = math.log(M.PARAMS["RHO_DAMP"]) / 7.0
def damped_weeks(days):
    return ((math.exp(lam_r * days) - 1.0) / lam_r) / 7.0

HOLIDAY_FLAGS = []
for k, h in enumerate(fr["horizons"]):
    st = fr["anchor_date"] + dt.timedelta(days=1) if k == 0 else \
        fr["horizons"][k - 1] + dt.timedelta(days=1)
    span = [st + dt.timedelta(days=i) for i in range((h - st).days + 1)]
    HOLIDAY_FLAGS.append(any((d.month, d.day) in ((12, 25), (1, 1)) for d in span))

mid = [(dfa[0]) / 2.0] + [(dfa[k] + dfa[k - 1]) / 2.0 for k in range(1, 4)]
rho_path = [round(est["rho"] * math.exp(est["rho_beta"] * damped_weeks(m)), 5) for m in mid]

P = {
    "forecast_date": str(FORECAST_DATE), "cutoff": str(CUTOFF),
    "anchor_date": str(fr["anchor_date"]),
    "anchor_cases": fr["anchor_cases"], "anchor_deaths": fr["anchor_deaths"],
    "horizons": [str(h) for h in fr["horizons"]], "days_from_anchor": dfa,
    "window_days": [dfa[0]] + [dfa[k] - dfa[k - 1] for k in range(1, 4)],
    "n_paths": N_PATHS, "seed": SEED, "csv": str(path),
    "estimate": {
        "L0_cases_per_day": round(est["L0"], 5),
        "L0_x7": round(est["L0"] * 7, 3),
        "L0_x8": round(est["L0"] * 8, 3),
        "r_fit": round(est["r_fit"], 6), "r0": round(est["r0"], 6),
        "weekly_growth_factor": round(math.exp(7 * est["r0"]), 5),
        "rho_beta_fit_raw": round(est["rho_beta_fit_raw"], 6),
        "rho_beta_fit_capped": round(est["rho_beta_fit"], 6),
        "rho_beta": round(est["rho_beta"], 6),
        "rho_slopes": {k: round(v, 5) for k, v in est["rho_slopes"].items()},
        "rho0": round(est["rho"], 5),
        "rho_window_blend": round(est["rho_window_blend"], 5),
        "rho_fitted_blend": (round(est["rho_fitted_blend"], 5)
                             if est["rho_fitted_blend"] is not None else None),
        "rho_fitted_levels": {k: round(v, 5) for k, v in est["rho_fitted_levels"].items()},
        "rho_window_midpoints_days": mid,
        "rho_central_path_by_horizon": rho_path,
        "rho0_x_L0_x7": round(est["rho"] * est["L0"] * 7, 3),
        "level_windows": {k: {kk: round(vv, 5) for kk, vv in v.items()}
                          for k, v in est["level_windows"].items()},
        "rho_windows": {k: {kk: round(vv, 5) for kk, vv in v.items()}
                        for k, v in est["rho_windows"].items()},
        "growth_fits": {k: (round(v, 6) if v is not None else None)
                        for k, v in est["growth_fits"].items()},
        "weekday_cases": {k: round(v, 4) for k, v in est["weekday_cases"].items()},
        "weekday_deaths": {k: round(v, 4) for k, v in est["weekday_deaths"].items()},
    },
    "medians": {
        "new_cases": [int(q[("cases", "new")][9, k]) for k in range(4)],
        "new_deaths": [int(q[("deaths", "new")][9, k]) for k in range(4)],
        "cum_cases": [int(q[("cases", "cumulative")][9, k]) for k in range(4)],
        "cum_deaths": [int(q[("deaths", "cumulative")][9, k]) for k in range(4)],
    },
    "means": {
        "new_cases": [round(float(sim["new_cases"][:, k].mean()), 1) for k in range(4)],
        "new_deaths": [round(float(sim["new_deaths"][:, k].mean()), 1) for k in range(4)],
    },
    "weekly_equivalent_medians": {
        "new_cases_per_7d": [round(int(q[("cases", "new")][9, k]) * 7 /
                                   ([dfa[0]] + [7, 7, 7])[k], 1) for k in range(4)],
        "new_deaths_per_7d": [round(int(q[("deaths", "new")][9, k]) * 7 /
                                    ([dfa[0]] + [7, 7, 7])[k], 1) for k in range(4)],
    },
    "widths_pct_of_median": {
        f"{m}_{w}": [round(100 * (q[(m, "new")][i2, k] - q[(m, "new")][i1, k]) /
                           max(int(q[(m, "new")][9, k]), 1), 1) for k in range(4)]
        for m in ("cases", "deaths") for w, i1, i2 in (("50", 4, 14), ("90", 0, 18))
    },
    "holiday_windows": {f"+{k+1}": bool(flag) for k, flag in enumerate(HOLIDAY_FLAGS)},
    "spearman_new_cases": sp,
    "spearman_cases_deaths_within_window": cd,
    "probabilities": {
        # reference points: the trailing 7-day rates at the anchor are 64.571 cases/day and
        # 38.000 deaths/day, so the naive 8-day persistence calls are 517 and 304.
        "P_plus1_8d_cases_below_naive_517": round(float((sim["new_cases"][:, 0] < 517).mean()), 4),
        "P_plus1_8d_deaths_below_naive_304": round(float((sim["new_deaths"][:, 0] < 304).mean()), 4),
        "P_plus2_xmas_week_cases_below_400": round(float((sim["new_cases"][:, 1] < 400).mean()), 4),
        "P_plus4_week_cases_below_400": round(float((sim["new_cases"][:, 3] < 400).mean()), 4),
        "P_plus4_week_cases_above_520": round(float((sim["new_cases"][:, 3] > 520).mean()), 4),
        "P_plus4_week_deaths_below_241(2026-12-01_median)": round(float((sim["new_deaths"][:, 3] < 241).mean()), 4),
        "P_plus4_week_deaths_above_300": round(float((sim["new_deaths"][:, 3] > 300).mean()), 4),
        "P_cum_cases_plus4_above_14500": round(float((sim["cum_cases"][:, 3] > 14500).mean()), 4),
        "P_cum_cases_plus4_above_15000": round(float((sim["cum_cases"][:, 3] > 15000).mean()), 4),
        "P_cum_deaths_plus4_above_7500": round(float((sim["cum_deaths"][:, 3] > 7500).mean()), 4),
        "P_cum_deaths_plus4_above_8000": round(float((sim["cum_deaths"][:, 3] > 8000).mean()), 4),
        "P_4wk_total_cases_below_1700": round(float((sim["new_cases"].sum(axis=1) < 1700).mean()), 4),
    },
    "PARAMS": {k: (list(v) if isinstance(v, tuple) else v) for k, v in M.PARAMS.items()},
}
# --- the HOLIDAY-FREE COUNTERFACTUAL ---------------------------------------------------------
# Identical in every respect except that the three holiday knobs are switched off.  Reported so a
# reader can separate the reporting-tempo assumption from the epidemiological central path.
PC = dict(M.PARAMS)
PC["HOLIDAY_DEFER_MEAN"] = 0.0
PC["HOLIDAY_DEFER_SD"] = 0.0
PC["MISS_PROB_HOLIDAY"] = PC["MISS_PROB"]
PC["WIN_SHOCK_SD_HOLIDAY"] = PC["WIN_SHOCK_SD"]
sim_nh = M.simulate(fr, est, n_paths=N_PATHS, seed=SEED, P=PC)
q_nh = M.quantiles(sim_nh)
P["holiday_free_counterfactual"] = {
    "new_cases_median": [int(q_nh[("cases", "new")][9, k]) for k in range(4)],
    "new_deaths_median": [int(q_nh[("deaths", "new")][9, k]) for k in range(4)],
    "new_cases_weekly_equiv": [round(int(q_nh[("cases", "new")][9, k]) * 7 /
                                     ([dfa[0]] + [7, 7, 7])[k], 1) for k in range(4)],
    "new_deaths_weekly_equiv": [round(int(q_nh[("deaths", "new")][9, k]) * 7 /
                                      ([dfa[0]] + [7, 7, 7])[k], 1) for k in range(4)],
    "cum_cases_median": [int(q_nh[("cases", "cumulative")][9, k]) for k in range(4)],
    "cum_deaths_median": [int(q_nh[("deaths", "cumulative")][9, k]) for k in range(4)],
    "cases_50pct_width_pct": [round(100 * (q_nh[("cases", "new")][14, k] -
                                           q_nh[("cases", "new")][4, k]) /
                                    max(int(q_nh[("cases", "new")][9, k]), 1), 1)
                              for k in range(4)],
    "deaths_50pct_width_pct": [round(100 * (q_nh[("deaths", "new")][14, k] -
                                            q_nh[("deaths", "new")][4, k]) /
                                     max(int(q_nh[("deaths", "new")][9, k]), 1), 1)
                               for k in range(4)],
}

(REPO / "reasoning/code/numbers_params_2026-12-15.json").write_text(json.dumps(P, indent=1))

print("CSV ->", path)
print("anchor", fr["anchor_date"], fr["anchor_cases"], fr["anchor_deaths"])
print("dfa", dfa, "window days", P["window_days"])
print("L0x7 %.2f  L0x8 %.2f  r0 %.6f  rho0 %.5f  beta %.6f"
      % (est["L0"] * 7, est["L0"] * 8, est["r0"], est["rho"], est["rho_beta"]))
print("rho central path", rho_path)
print("new cases  med", P["medians"]["new_cases"], " weekly-equiv", P["weekly_equivalent_medians"]["new_cases_per_7d"])
print("new deaths med", P["medians"]["new_deaths"], " weekly-equiv", P["weekly_equivalent_medians"]["new_deaths_per_7d"])
print("cum cases  med", P["medians"]["cum_cases"])
print("cum deaths med", P["medians"]["cum_deaths"])
print("widths", json.dumps(P["widths_pct_of_median"]))
print("holiday windows", P["holiday_windows"])
print("probabilities", json.dumps(P["probabilities"], indent=1))
print("HOLIDAY-FREE counterfactual", json.dumps(P["holiday_free_counterfactual"], indent=1))
