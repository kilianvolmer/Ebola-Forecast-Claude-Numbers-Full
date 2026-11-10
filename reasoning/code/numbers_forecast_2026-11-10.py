#!/usr/bin/env python3.13
"""THE GENERATOR for forecasts/numbers/2026-11-10_full.csv.

Writes the shipped CSV, the parameter echo numbers_params_2026-11-10.json, and the trace tables
quoted in reasoning/2026-11-10_numbers-forecast-full.md.  No value in the CSV is typed by hand:
every figure is a marginal quantile of the joint Monte Carlo in numbers_model_2026-11-10.py.
"""
import csv, datetime as dt, importlib.util, json, math
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location("m", REPO / "reasoning/code/numbers_model_2026-11-10.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

FORECAST_DATE = dt.date(2026, 11, 10)
CUTOFF        = dt.date(2026, 11, 10)        # information cutoff 2026-11-10 00:00 UTC
N_PATHS       = 200_000
SEED          = 20261110
OUT_CSV       = REPO / "forecasts/numbers/2026-11-10_full.csv"

fr  = M.frame(FORECAST_DATE, cutoff=CUTOFF)
est = M.estimate(fr)
sim = M.simulate(fr, est, n_paths=N_PATHS, seed=SEED)

anchor, A_C, A_D = fr["anchor_date"], fr["anchor_cases"], fr["anchor_deaths"]
hs = fr["horizons"]
dfa = [(h - anchor).days for h in hs]

print(f"forecast_date {FORECAST_DATE}   anchor {anchor}  cases {A_C}  deaths {A_D}")
print(f"horizons {[h.isoformat() for h in hs]}  days_from_anchor {dfa}")
print(f"window lengths (days): {[dfa[0]] + [7,7,7]}")
print(f"\nL0 = {est['L0']:.5f} cases/day  ({7*est['L0']:.2f}/week)")
print(f"r_fit = {est['r_fit']:+.7f}/day ; r0 = {est['r0']:+.7f}/day (weekly x{math.exp(7*est['r0']):.5f})")
print(f"rho = {est['rho']:.6f} ; rho*L0 = {est['rho']*est['L0']:.3f} deaths/day ({7*est['rho']*est['L0']:.1f}/week)")

# ---- deterministic central path, for the trace table in the write-up ------------------------
lam = math.log(M.PARAMS["DAMP"]) / 7.0
def central(n_from, n_to):
    """expected reported cases over days (n_from..n_to] after the anchor, no noise, with the
    shrunk-and-damped drift and the shrunk weekday relatives."""
    tot_c = tot_d = 0.0
    for t in range(n_from + 1, n_to + 1):
        day = anchor + dt.timedelta(days=t)
        drift = est["r0"] * (math.exp(lam * t) - 1.0) / lam
        lvl = est["L0"] * math.exp(drift)
        tot_c += lvl * est["weekday_cases"][day.weekday()]
        tlag = max(t - M.PARAMS["DEATH_LAG_DAYS"], 0)
        dlag = est["r0"] * (math.exp(lam * tlag) - 1.0) / lam if tlag else 0.0
        tot_d += est["rho"] * est["L0"] * math.exp(dlag) * est["weekday_deaths"][day.weekday()]
    return tot_c, tot_d

print("\n--- deterministic central path (no noise) ---")
bounds = [0] + dfa
cen = []
for i in range(4):
    c, d = central(bounds[i], bounds[i + 1])
    cen.append((c, d))
    print(f"  +{i+1} {hs[i]}  {bounds[i+1]-bounds[i]:>2}d   cases {c:8.2f}   deaths {d:7.2f}"
          f"   ratio {d/c:.4f}")
print(f"  sum of central new: cases {sum(x[0] for x in cen):.1f} -> cum {A_C+sum(x[0] for x in cen):.0f}"
      f" ; deaths {sum(x[1] for x in cen):.1f} -> cum {A_D+sum(x[1] for x in cen):.0f}")

# ---- quantiles -------------------------------------------------------------------------------
Q = {}
for metric in ("cases", "deaths"):
    for typ, key in (("new", f"new_{metric}"), ("cumulative", f"cum_{metric}")):
        Q[(metric, typ)] = np.round(np.quantile(sim[key], M.QLEVELS, axis=0)).astype(np.int64)

# enforce the specification identities exactly after rounding
for metric, anch in (("cases", A_C), ("deaths", A_D)):
    n, c = Q[(metric, "new")], Q[(metric, "cumulative")]
    c[:, 0] = anch + n[:, 0]                      # +1 cumulative = anchor + +1 new, every quantile
    for h in range(1, 4):                         # non-decreasing across horizons, >= anchor
        c[:, h] = np.maximum(c[:, h], c[:, h - 1])
    c[:, :] = np.maximum(c, anch)
    for arr in (n, c):                            # ascending across quantile levels
        np.maximum.accumulate(arr, axis=0, out=arr)
    np.maximum(n, 0, out=n)

HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
          "lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
rows = []
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        for h in range(4):
            rows.append([FORECAST_DATE.isoformat(), anchor.isoformat(), dfa[h], "DRC",
                         metric, typ, f"+{h+1}", hs[h].isoformat()]
                        + [int(v) for v in Q[(metric, typ)][:, h]])
OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
# csv.writer defaults to CRLF; the two most recent rounds (2026-10-20, 2026-10-27) are LF,
# so write LF explicitly rather than inherit the module default.
with OUT_CSV.open("w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(HEADER.split(",")); w.writerows(rows)
print(f"\nwrote {OUT_CSV}  ({len(rows)} rows)")

print("\n--- shipped medians and 90% intervals ---")
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        q = Q[(metric, typ)]
        for h in range(4):
            print(f"  {metric:>6} {typ:<10} +{h+1} {hs[h]}  "
                  f"median {q[9,h]:>6}  50% [{q[4,h]:>6},{q[14,h]:>6}]  90% [{q[0,h]:>6},{q[18,h]:>6}]")

print("\n--- implied weekly case rate on the central path vs the series' recent weeks ---")
for h in range(4):
    nd = dfa[h] - (dfa[h-1] if h else 0)
    print(f"  +{h+1}: median new {Q[('cases','new')][9,h]:>4} over {nd}d = "
          f"{7*Q[('cases','new')][9,h]/nd:6.1f}/week   (deaths "
          f"{7*Q[('deaths','new')][9,h]/nd:5.1f}/week, ratio "
          f"{Q[('deaths','new')][9,h]/Q[('cases','new')][9,h]:.4f})")

# ---- dependence between horizons (for the write-up) -------------------------------------------

def spear(a, b):
    ra = np.argsort(np.argsort(a)); rb = np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])
sub = slice(0, 40000)
print("\n--- Spearman rank correlation of `new` cases between horizons (first 40k paths) ---")
nc = sim["new_cases"][sub]
for i in range(4):
    print("   " + "  ".join(f"{spear(nc[:, i], nc[:, j]):.3f}" for j in range(4)))
print("--- cases vs deaths within a window ---")
nd_ = sim["new_deaths"][sub]
print("   " + "  ".join(f"+{i+1}: {spear(nc[:, i], nd_[:, i]):.3f}" for i in range(4)))

params = {k: (v if not isinstance(v, tuple) else list(v)) for k, v in M.PARAMS.items()}
json.dump({"forecast_date": FORECAST_DATE.isoformat(), "cutoff": CUTOFF.isoformat(),
           "anchor_date": anchor.isoformat(), "anchor_cases": A_C, "anchor_deaths": A_D,
           "horizons": [h.isoformat() for h in hs], "days_from_anchor": dfa,
           "n_paths": N_PATHS, "seed": SEED,
           "estimates": {"L0_cases_per_day": est["L0"], "L0_per_week": 7 * est["L0"],
                         "r_fit_per_day": est["r_fit"], "r0_per_day": est["r0"],
                         "r0_weekly_factor": math.exp(7 * est["r0"]),
                         "rho": est["rho"], "rho_times_L0": est["rho"] * est["L0"],
                         "level_windows": {str(k): v for k, v in est["level_windows"].items()},
                         "rho_windows": {str(k): v for k, v in est["rho_windows"].items()},
                         "growth_fits": {str(k): (float(v) if v is not None else None)
                                         for k, v in est["growth_fits"].items()},
                         "weekday_cases": {str(k): v for k, v in est["weekday_cases"].items()},
                         "weekday_deaths": {str(k): v for k, v in est["weekday_deaths"].items()}},
           "central_path": [{"horizon": f"+{i+1}", "days": bounds[i+1]-bounds[i],
                             "cases": cen[i][0], "deaths": cen[i][1]} for i in range(4)],
           "params": params},
          (REPO / "reasoning/code/numbers_params_2026-11-10.json").open("w"), indent=2, default=str)
print("\nwrote numbers_params_2026-11-10.json")
