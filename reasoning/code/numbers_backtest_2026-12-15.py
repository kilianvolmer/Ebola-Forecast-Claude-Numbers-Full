#!/usr/bin/env python3
"""ROLLING-ORIGIN BACKTEST, round 2026-12-15.  -> numbers_backtest_2026-12-15.json

Every pseudo-forecast date is a TUESDAY and the series is truncated to that Tuesday minus the
live round's THREE-day reporting lag, so each replayed round has the SAME STRUCTURE as the live
one: a SATURDAY anchor and horizons at 8 / 15 / 22 / 29 days.  The model module is imported
unchanged, so what is scored is exactly what ships.

PARTS
  A  the shipped settings, by metric and by horizon
  B  the rho block: eight named variants, including last round's settings and a no-drift one
  C  the width block: core x drift grid
  C2 the deaths-only width block: RHO_LEVEL_LOGSD x RHO_SLOPE_SD x K_DAY_DEATHS
  D  the naive persistence baseline on identical origins
  E  DIP-CONDITIONAL BIAS: is the shipped procedure biased at origins whose last two days ran
     low against their own trailing base?  (This is the test that decides DIP_REBOUND_ADJ.)
  F  the plateau-regime subset (origins from 2026-10-06, the current flat stretch)
"""
import json, math, datetime as dt, importlib.util
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location(
    "m15", REPO / "reasoning/code/numbers_model_2026-12-15.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

LAG = 3                                  # live round: cutoff 2026-12-15, anchor 2026-12-12
N_PATHS = 30_000
QS = np.array(M.QLEVELS)

ORIGINS = []
d = dt.date(2026, 7, 14)
while d <= dt.date(2026, 12, 15):
    ORIGINS.append(d)
    d += dt.timedelta(days=7)

FULL_CASES, FULL_DEATHS = M.load_series(dt.date(2026, 12, 15))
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


def dip_at(series, anchor, nlast=2):
    last = M._window_rate(series, anchor, nlast)
    base = M._window_rate(series, anchor - dt.timedelta(days=nlast), 7)
    return (last / base) if (last and base and base > 0) else None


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
        dc = dip_at(fr["cases"], a)
        dd = dip_at(fr["deaths"], a)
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
                             "dip": (dc if metric == "cases" else dd),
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
O.update(summarise(rows_base, "F_plateau", subset=lambda r: r["origin"] >= "2026-10-06"))
print("A cases", json.dumps(O["A_shipped"]["cases"], default=str)[:300])
print("A deaths", json.dumps(O["A_shipped"]["deaths"], default=str)[:300])

# ---- PART E: dip-conditional bias ------------------------------------------------------------
E = {}
for metric in ("cases", "deaths"):
    sub = [r for r in rows_base if r["metric"] == metric and r["dip"] is not None]
    dips = np.array([r["dip"] for r in sub]); lr = np.array([r["logratio"] for r in sub])
    thr = float(np.quantile(dips, 0.25))
    lo = dips <= thr
    b = np.polyfit(np.log(dips), lr, 1)
    E[metric] = {"n": len(sub), "q25_dip": round(thr, 4),
                 "bias_all": round(float(lr.mean()), 4),
                 "bias_low_dip_quartile": round(float(lr[lo].mean()), 4),
                 "n_low": int(lo.sum()),
                 "ols_slope_logdip": round(float(b[0]), 4),
                 "ols_int": round(float(b[1]), 4),
                 "implied_bias_at_live_dip": None}
    live = 0.7531 if metric == "cases" else 0.6463
    E[metric]["implied_bias_at_live_dip"] = round(float(b[1] + b[0] * math.log(live)), 4)
    print("E", metric, E[metric])
O["E_dip_conditional"] = E

# ---- PART B: the rho block -------------------------------------------------------------------
VARIANTS = {
    "B0_2026-12-08_settings":      dict(RHO_WEIGHTS={7: 0.20, 14: 0.30, 28: 0.30, 56: 0.20},
                                        RHO_FIT_BLEND=0.0, RHO_LEVEL_LOGSD=0.0,
                                        RHO_SLOPE_SD=0.034, K_DAY_CASES=28.0,
                                        K_DAY_DEATHS=59.0, LEVEL_LOGSD=0.064,
                                        HOLIDAY_DEFER_MEAN=0.0, HOLIDAY_DEFER_SD=0.0),
    "B1_no_drift":                 dict(RHO_RECENTRE=False, RHO_BETA=0.0),
    "B2_drift_keep_35pct_SHIPPED": dict(),
    "B3_drift_keep_55pct":         dict(RHO_PERSISTENCE_WEIGHT=0.45),
    "B4_drift_keep_75pct":         dict(RHO_PERSISTENCE_WEIGHT=0.25),
    "B5_no_fitblend":              dict(RHO_FIT_BLEND=0.0),
    "B6_fitblend_60pct":           dict(RHO_FIT_BLEND=0.60),
    "B7_fitblend_100pct":          dict(RHO_FIT_BLEND=1.00),
    "B8_drift_no_damp":            dict(RHO_DAMP=1.0),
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
    print(name, "deaths all", B[name]["all"]["deaths"], "| plateau", B[name]["plateau"]["deaths"])
O["B_rho_variants"] = B

# ---- PART C: the width block -------------------------------------------------------------------
CORE = ("LEVEL_LOGSD", "REGIME_SHIFT_SD", "WIN_SHOCK_SD", "RW_SD")
C = {}
for core in (0.80, 0.90, 1.00, 1.15):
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

# ---- PART C2: the deaths-only width block --------------------------------------------------------
C2 = {}
for lv in (0.0, 0.030, 0.045):
    for ss in (0.024, 0.030, 0.038):
        p = dict(M.PARAMS); p["RHO_LEVEL_LOGSD"] = lv; p["RHO_SLOPE_SD"] = ss
        rr = run(p)
        s = summarise(rr, "x")["x"]
        C2[f"lvl{lv}_slopesd{ss}"] = {k: v for k, v in s["deaths"].items() if k != "by_horizon"}
        print("C2", lv, ss, C2[f"lvl{lv}_slopesd{ss}"])
O["C2_deaths_width"] = C2

# ---- PART D: naive persistence baseline -----------------------------------------------------------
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

(REPO / "reasoning/code/numbers_backtest_2026-12-15.json").write_text(json.dumps(O, indent=1))
print("\nWROTE backtest json")
print("D naive", O["D_naive"], O["D_naive_plateau"])
