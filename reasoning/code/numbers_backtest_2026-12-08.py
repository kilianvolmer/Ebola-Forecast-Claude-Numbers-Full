#!/usr/bin/env python3.13
"""ROLLING-ORIGIN BACKTEST, round 2026-12-08.  -> numbers_backtest_2026-12-08.json

Every pseudo-forecast date is a TUESDAY and the series is truncated to that Tuesday minus the
live round's THREE-day reporting lag, so each replayed round has the SAME STRUCTURE as the live
one: a SATURDAY anchor and horizons at 8 / 15 / 22 / 29 days.  The model module is imported
unchanged, so what is scored is exactly what ships.

PARTS
  A  the shipped settings, by metric and by horizon
  B  the rho block: seven named variants, including last round's no-drift setting
  C  the width block: core x drift grid
  D  the naive persistence baseline on identical origins
  E  the plateau-regime subset (origins from 2026-10-06, the current flat stretch)
"""
import json, math, datetime as dt, importlib.util
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location(
    "m8", REPO / "reasoning/code/numbers_model_2026-12-08.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

LAG = 3                                  # live round: cutoff 2026-12-08, anchor 2026-12-05
N_PATHS = 30_000
QS = np.array(M.QLEVELS)

ORIGINS = []
d = dt.date(2026, 7, 14)
while d <= dt.date(2026, 12, 8):
    ORIGINS.append(d)
    d += dt.timedelta(days=7)

FULL_CASES, FULL_DEATHS = M.load_series(dt.date(2026, 12, 8))
LAST = max(FULL_CASES)


def obs_inc(series, start_excl, end_incl):
    a = [x for x in series if x <= start_excl]
    if not a:
        return None
    eff = min(end_incl, LAST)
    if eff <= start_excl:
        return None
    b = [x for x in series if x <= eff]
    v = series[max(b)] - series[max(a)]
    return v, (eff - start_excl).days, (end_incl - start_excl).days


def wis(ladder, y):
    """Weighted interval score (the standard 11-interval WIS, scaled)."""
    med = ladder[9]
    tot = abs(y - med) / 2.0
    wsum = 0.5
    for i in range(9):
        a = QS[i]
        lo, hi = ladder[i], ladder[18 - i]
        alpha = 2 * a
        pen = (hi - lo) + (2 / alpha) * ((lo - y) if y < lo else 0) + \
              (2 / alpha) * ((y - hi) if y > hi else 0)
        tot += (alpha / 2.0) * pen
        wsum += alpha / 2.0
    return tot / wsum


def run(params, origins=ORIGINS, seed0=1):
    rows = []
    for oi, fd in enumerate(origins):
        cutoff = fd - dt.timedelta(days=LAG)
        try:
            fr = M.frame(fd, cutoff=cutoff)
        except Exception:
            continue
        if (fr["anchor_date"] - min(fr["cases"])).days < 56:
            continue
        est = M.estimate(fr, P=params)
        sim = M.simulate(fr, est, n_paths=N_PATHS, seed=seed0 * 100000 + oi, P=params)
        q = M.quantiles(sim)
        a = fr["anchor_date"]
        for k, h in enumerate(fr["horizons"]):
            start = a if k == 0 else h - dt.timedelta(days=7)
            for metric, key in (("cases", "new_cases"), ("deaths", "new_deaths")):
                got = obs_inc(FULL_CASES if metric == "cases" else FULL_DEATHS, start, h)
                if got is None:
                    continue
                y, dobs, dwant = got
                if dobs < dwant:
                    continue                       # score only fully observed windows
                lad = q[(metric, "new")][:, k]
                rows.append({"origin": str(fd), "anchor": str(a), "h": k + 1,
                             "metric": metric, "obs": int(y), "median": float(lad[9]),
                             "logratio": math.log(max(y, 1) / max(lad[9], 1)),
                             "in50": bool(lad[4] <= y <= lad[14]),
                             "in90": bool(lad[0] <= y <= lad[18]),
                             "wis": wis(lad.astype(float), y),
                             "relwis": wis(lad.astype(float), y) / max(y, 1),
                             "abserr": abs(y - float(lad[9])) / max(y, 1)})
    return rows


def summarise(rows, label, subset=None):
    out = {}
    for metric in ("cases", "deaths"):
        sub = [r for r in rows if r["metric"] == metric and (subset is None or subset(r))]
        if not sub:
            continue
        out[metric] = {
            "n": len(sub),
            "bias": round(float(np.mean([r["logratio"] for r in sub])), 4),
            "relMAE": round(float(np.mean([r["abserr"] for r in sub])), 4),
            "relWIS": round(float(np.mean([r["relwis"] for r in sub])), 4),
            "cov50": round(float(np.mean([r["in50"] for r in sub])), 4),
            "cov90": round(float(np.mean([r["in90"] for r in sub])), 4)}
        byh = {}
        for h in (1, 2, 3, 4):
            s2 = [r for r in sub if r["h"] == h]
            if s2:
                byh[h] = {"n": len(s2),
                          "bias": round(float(np.mean([r["logratio"] for r in s2])), 4),
                          "relWIS": round(float(np.mean([r["relwis"] for r in s2])), 4),
                          "cov50": round(float(np.mean([r["in50"] for r in s2])), 4),
                          "cov90": round(float(np.mean([r["in90"] for r in s2])), 4)}
        out[metric]["by_horizon"] = byh
    return {label: out}


O = {}
base = dict(M.PARAMS)
rows_base = run(base)
O.update(summarise(rows_base, "A_shipped"))
O.update(summarise(rows_base, "E_plateau",
                   subset=lambda r: r["origin"] >= "2026-10-06"))
print("A", json.dumps(O["A_shipped"]["deaths"], indent=1)[:400])

# ---- PART B: the rho block -----------------------------------------------------------------
VARIANTS = {
    "B0_no_drift_2026-12-01_settings": dict(RHO_RECENTRE=False, RHO_BETA=0.0,
                                            RHO_WEIGHTS={7: 0.25, 14: 0.25, 28: 0.30, 56: 0.20},
                                            RHO_SLOPE_SD=0.022, DEATH_LAG_DAYS=1),
    "B1_no_drift_new_weights":          dict(RHO_RECENTRE=False, RHO_BETA=0.0),
    "B2_drift_keep_35pct":              dict(RHO_PERSISTENCE_WEIGHT=0.65),
    "B3_drift_keep_55pct_SHIPPED":      dict(),
    "B4_drift_keep_75pct":              dict(RHO_PERSISTENCE_WEIGHT=0.25),
    "B5_drift_keep_100pct":             dict(RHO_PERSISTENCE_WEIGHT=0.0),
    "B6_drift_no_recentre":             dict(RHO_RECENTRE=False),
    "B7_drift_no_damp":                 dict(RHO_DAMP=1.0),
}
B = {}
for name, over in VARIANTS.items():
    p = dict(M.PARAMS); p.update(over)
    rr = run(p)
    s = summarise(rr, name)[name]
    s_pl = summarise(rr, "pl", subset=lambda r: r["origin"] >= "2026-10-06")["pl"]
    B[name] = {"all": {k: {kk: vv for kk, vv in v.items() if kk != "by_horizon"}
                       for k, v in s.items()},
               "plateau": {k: {kk: vv for kk, vv in v.items() if kk != "by_horizon"}
                           for k, v in s_pl.items()}}
    print(name, "deaths all", B[name]["all"]["deaths"])
O["B_rho_variants"] = B

# ---- PART C: the width block ---------------------------------------------------------------
CORE = ("LEVEL_LOGSD", "REGIME_SHIFT_SD", "WIN_SHOCK_SD", "RW_SD")
C = {}
for core in (0.85, 1.00, 1.15):
    for drift in (0.80, 1.00, 1.25):
        p = dict(M.PARAMS)
        for k in CORE:
            p[k] = M.PARAMS[k] * core
        p["GROWTH_SD"] = M.PARAMS["GROWTH_SD"] * drift
        rr = run(p)
        s = summarise(rr, "x")["x"]
        C[f"core{core:.2f}_drift{drift:.2f}"] = {
            m: {k: v for k, v in s[m].items() if k != "by_horizon"} for m in s}
        print("C", core, drift, {m: (C[f"core{core:.2f}_drift{drift:.2f}"][m]["relWIS"],
                                     C[f"core{core:.2f}_drift{drift:.2f}"][m]["cov50"],
                                     C[f"core{core:.2f}_drift{drift:.2f}"][m]["cov90"])
                                 for m in ("cases", "deaths")})
O["C_width_grid"] = C

# ---- PART C2: the deaths-only width block ---------------------------------------------------
C2 = {}
for ss in (0.022, 0.028, 0.034, 0.042):
    for kd in (59.0, 70.0):
        p = dict(M.PARAMS); p["RHO_SLOPE_SD"] = ss; p["K_DAY_DEATHS"] = kd
        rr = run(p)
        s = summarise(rr, "x")["x"]
        C2[f"slopesd{ss}_kd{kd:.0f}"] = {k: v for k, v in s["deaths"].items()
                                         if k != "by_horizon"}
        print("C2", ss, kd, C2[f"slopesd{ss}_kd{kd:.0f}"])
O["C2_deaths_width"] = C2

# ---- PART D: naive persistence baseline -----------------------------------------------------
D = []
for fd in ORIGINS:
    cutoff = fd - dt.timedelta(days=LAG)
    try:
        fr = M.frame(fd, cutoff=cutoff)
    except Exception:
        continue
    if (fr["anchor_date"] - min(fr["cases"])).days < 56:
        continue
    a = fr["anchor_date"]
    for metric, s_full in (("cases", FULL_CASES), ("deaths", FULL_DEATHS)):
        s = fr["cases"] if metric == "cases" else fr["deaths"]
        rate = M._window_rate(s, a, 7)
        for k, h in enumerate(fr["horizons"]):
            start = a if k == 0 else h - dt.timedelta(days=7)
            got = obs_inc(s_full, start, h)
            if got is None:
                continue
            y, dobs, dwant = got
            if dobs < dwant:
                continue
            pred = rate * dwant
            D.append({"origin": str(fd), "h": k + 1, "metric": metric,
                      "abserr": abs(y - pred) / max(y, 1),
                      "logratio": math.log(max(y, 1) / max(pred, 1))})
O["D_naive"] = {m: {"n": len([r for r in D if r["metric"] == m]),
                    "relMAE": round(float(np.mean([r["abserr"] for r in D
                                                   if r["metric"] == m])), 4),
                    "bias": round(float(np.mean([r["logratio"] for r in D
                                                 if r["metric"] == m])), 4)}
                for m in ("cases", "deaths")}
O["D_naive_plateau"] = {m: {"n": len([r for r in D if r["metric"] == m
                                      and r["origin"] >= "2026-10-06"]),
                            "relMAE": round(float(np.mean([r["abserr"] for r in D
                                             if r["metric"] == m
                                             and r["origin"] >= "2026-10-06"])), 4)}
                        for m in ("cases", "deaths")}
O["origins"] = [str(o) for o in ORIGINS]
O["n_scored_rows"] = len(rows_base)

(REPO / "reasoning/code/numbers_backtest_2026-12-08.json").write_text(json.dumps(O, indent=1))
print("\nWROTE backtest json")
print("D naive", O["D_naive"], O["D_naive_plateau"])
