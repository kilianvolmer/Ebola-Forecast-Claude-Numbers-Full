#!/usr/bin/env python3
"""THE GENERATOR for round 2026-12-22.

Imports numbers_model_2026-12-22.py unchanged, runs the Monte Carlo once, and writes
  forecasts/numbers/2026-12-22_full.csv        (16 rows, the shipped forecast)
  reasoning/code/numbers_params_2026-12-22.json (estimated central quantities + PARAMS)
It also prints the HOLIDAY-FREE counterfactual (same seed, holiday block disabled) so that the
reader can separate the reporting-calendar effect from the epidemiology, and the per-window
central rates with their arithmetic.

Every number in the CSV comes out of this run.  Nothing is typed in by hand.
"""
import csv, json, math, datetime as dt
from pathlib import Path
import numpy as np
import importlib.util

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
spec = importlib.util.spec_from_file_location("nm", HERE / "numbers_model_2026-12-22.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

FORECAST_DATE = dt.date(2026, 12, 22)
CUTOFF        = dt.date(2026, 12, 22)      # information cutoff 2026-12-22 00:58 UTC
N_PATHS       = 400_000
SEED          = 20261222

HDR = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
       "lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
       "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90").split(",")


def out_path():
    base = REPO / "forecasts/numbers"
    p = base / ("%s_full.csv" % FORECAST_DATE)
    if not p.exists():
        return p
    n = 2
    while (base / ("%s_full_v%d.csv" % (FORECAST_DATE, n))).exists():
        n += 1
    return base / ("%s_full_v%d.csv" % (FORECAST_DATE, n))


def central_rates(fr, est, P):
    """The deterministic central path, printed so every median can be traced by hand."""
    a, hs = fr["anchor_date"], fr["horizons"]
    lam = math.log(P["DAMP"]) / 7.0
    lam_r = math.log(P["RHO_DAMP"]) / 7.0
    rows = []
    for k, h in enumerate(hs):
        st = a + dt.timedelta(days=1) if k == 0 else hs[k - 1] + dt.timedelta(days=1)
        nd = (h - st).days + 1
        cs = ds = 0.0
        for i in range(nd):
            t = (st - a).days + i
            cumd = t if lam == 0 else (math.exp(lam * t) - 1.0) / lam
            rate = est["L0"] * math.exp(est["r0"] * cumd)
            wk = (t if lam_r == 0 else (math.exp(lam_r * t) - 1.0) / lam_r) / 7.0
            rho = min(max(est["rho"] * math.exp(est["rho_beta"] * wk), *P["RHO_CLIP"][:1]),
                      P["RHO_CLIP"][1])
            cs += rate
            ds += rate * rho
        rows.append(dict(h="+%d" % (k + 1), start=str(st), end=str(h), ndays=nd,
                         case_rate_per_day=cs / nd, cases=cs,
                         death_rate_per_day=ds / nd, deaths=ds,
                         rho_mid=ds / cs))
    return rows


if __name__ == "__main__":
    fr = M.frame(FORECAST_DATE, cutoff=CUTOFF)
    est = M.estimate(fr)
    a = fr["anchor_date"]
    print("anchor %s  cases %d  deaths %d" % (a, fr["anchor_cases"], fr["anchor_deaths"]))
    print("horizons", [(str(h), (h - a).days) for h in fr["horizons"]])
    print("L0 %.4f/day (%.2f/wk)  r0 %+.6f/day (weekly x%.4f)  rho0 %.5f"
          % (est["L0"], est["L0"] * 7, est["r0"], math.exp(7 * est["r0"]), est["rho"]))

    print("\n-- deterministic central path (no shocks, no holiday block) --")
    for r in central_rates(fr, est, M.PARAMS):
        print("  %s %s..%s (%d d): cases %.1f/day -> %.0f ; deaths %.2f/day -> %.0f ; rho %.4f"
              % (r["h"], r["start"], r["end"], r["ndays"], r["case_rate_per_day"], r["cases"],
                 r["death_rate_per_day"], r["deaths"], r["rho_mid"]))

    sim = M.simulate(fr, est, n_paths=N_PATHS, seed=SEED)
    q = M.quantiles(sim)

    P0 = dict(M.PARAMS)
    P0["HOLIDAY_DEFER_MEAN"] = 0.0; P0["HOLIDAY_DEFER_SD"] = 0.0
    P0["MISS_PROB_HOLIDAY"] = P0["MISS_PROB"]
    P0["WIN_SHOCK_SD_HOLIDAY"] = P0["WIN_SHOCK_SD"]
    q0 = M.quantiles(M.simulate(fr, est, n_paths=N_PATHS, seed=SEED, P=P0))

    print("\n-- shipped medians vs HOLIDAY-FREE counterfactual (same seed) --")
    for metric in ("cases", "deaths"):
        for k in range(4):
            s, c = q[(metric, "new")][9, k], q0[(metric, "new")][9, k]
            print("  %-6s +%d  shipped %5d   holiday-free %5d   diff %+5.1f%%"
                  % (metric, k + 1, s, c, 100.0 * (s / c - 1.0)))

    rows = []
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            arr = q[(metric, typ)]
            for k, h in enumerate(fr["horizons"]):
                vals = list(arr[:, k])
                if typ == "cumulative":
                    base = fr["anchor_cases"] if metric == "cases" else fr["anchor_deaths"]
                    vals = [max(int(v), base) for v in vals]
                vals = [int(v) for v in vals]
                for i in range(1, len(vals)):          # enforce monotone ladder
                    vals[i] = max(vals[i], vals[i - 1])
                rows.append([str(FORECAST_DATE), str(a), (h - a).days, "DRC", metric, typ,
                             "+%d" % (k + 1), str(h)] + vals)

    p = out_path()
    with p.open("w", newline="") as fh:
        w = csv.writer(fh); w.writerow(HDR); w.writerows(rows)
    print("\nwrote %s  (%d rows)" % (p, len(rows)))

    (HERE / "numbers_params_2026-12-22.json").write_text(json.dumps(dict(
        forecast_date=str(FORECAST_DATE), cutoff=str(CUTOFF),
        anchor_date=str(a), anchor_cases=fr["anchor_cases"], anchor_deaths=fr["anchor_deaths"],
        horizons=[str(h) for h in fr["horizons"]],
        days_from_anchor=[(h - a).days for h in fr["horizons"]],
        L0=est["L0"], L0_weekly=est["L0"] * 7, r_fit=est["r_fit"], r0=est["r0"],
        r0_weekly_factor=math.exp(7 * est["r0"]),
        rho0=est["rho"], rho_window_blend=est["rho_window_blend"],
        rho_fitted_blend=est["rho_fitted_blend"], rho_fitted_levels=est["rho_fitted_levels"],
        rho_beta=est["rho_beta"], rho_beta_fit=est["rho_beta_fit"],
        rho_beta_fit_raw=est["rho_beta_fit_raw"], rho_slopes=est["rho_slopes"],
        rho_weekly=est["rho_weekly"], growth_fits=est["growth_fits"],
        level_windows=est["level_windows"], rho_windows=est["rho_windows"],
        central_path=central_rates(fr, est, M.PARAMS),
        holiday_free_medians={m: [int(q0[(m, "new")][9, k]) for k in range(4)]
                              for m in ("cases", "deaths")},
        shipped_medians={m: [int(q[(m, "new")][9, k]) for k in range(4)]
                         for m in ("cases", "deaths")},
        n_paths=N_PATHS, seed=SEED, csv=str(p),
        PARAMS={k: (list(v) if isinstance(v, tuple) else v) for k, v in M.PARAMS.items()},
    ), indent=1))
    print("wrote numbers_params_2026-12-22.json")
