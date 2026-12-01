#!/usr/bin/env python3.13
"""Confirmation backtest of the FINAL shipped parameters, round 2026-12-01.

Re-runs the rolling-origin replay with numbers_model_2026-12-01.py exactly as it will ship
(after the width recalibration), and adds the two readings the earlier runs did not print:
  * bias and coverage BY HORIZON WITHIN THE PLATEAU REGIME, which decides whether the -0.033 /
    -0.061 long-horizon bias of the full backtest is a regime artefact or a live problem;
  * the naive baselines the medRxiv rolling-origin paper recommends comparing against
    (persistence of the trailing 7-day mean), on the same origins and the same scoring.

Writes reasoning/code/numbers_backtest_final_2026-12-01.json
"""
import copy, datetime as dt, importlib.util, json, math
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location("m", REPO / "reasoning/code/numbers_model_2026-12-01.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

FULL_C, FULL_D = M.load_series(dt.date(2026, 12, 31))
LAST = max(FULL_C)
ORIGINS = []
d = dt.date(2026, 7, 14)
while d <= LAST:
    ORIGINS.append(d); d += dt.timedelta(days=7)
PLATEAU_FROM = dt.date(2026, 9, 1)
LAG = 2

def obs_increment(series, hi_t, lo_t):
    his = [x for x in series if x <= hi_t]; los = [x for x in series if x <= lo_t]
    if not his or not los or hi_t > LAST: return None
    hi, lo = max(his), max(los)
    if (hi - lo).days <= 0: return None
    return series[hi] - series[lo], (hi - lo).days, (hi_t - lo_t).days

def wis(qs, levels, y):
    med = qs[levels.index(0.50)]; s = abs(y - med) / 2.0; k = 0
    for i, a in enumerate(levels):
        if a >= 0.5: break
        b = 1 - a; lo, hi = qs[i], qs[levels.index(b)]; alpha = 2 * a
        s += (alpha / 2.0) * ((hi - lo) + (2 / alpha) * (lo - y) * (y < lo)
                              + (2 / alpha) * (y - hi) * (y > hi))
        k += 1
    return s / (k + 0.5)

recs, naive = [], []
for i, o in enumerate(ORIGINS):
    cutoff = o - dt.timedelta(days=LAG)
    fr = M.frame(o, cutoff=cutoff)
    if (max(fr["cases"]) - min(fr["cases"])).days < 42: continue
    est = M.estimate(fr)
    sim = M.simulate(fr, est, n_paths=40_000, seed=90000 + i)
    anchor, hs = fr["anchor_date"], fr["horizons"]
    base7 = {"cases": M._window_rate(fr["cases"], anchor, 7) * 7,
             "deaths": M._window_rate(fr["deaths"], anchor, 7) * 7}
    for k, h in enumerate(hs):
        lo_t = anchor if k == 0 else h - dt.timedelta(days=7)
        for metric, key, series in (("cases", "new_cases", FULL_C), ("deaths", "new_deaths", FULL_D)):
            got = obs_increment(series, h, lo_t)
            if got is None: continue
            y, obs_days, want_days = got
            scale = obs_days / want_days if obs_days < want_days else 1.0
            draws = sim[key][:, k] * scale
            qs = [float(np.quantile(draws, q)) for q in M.QLEVELS]
            med = qs[M.QLEVELS.index(0.50)]
            if med <= 0: continue
            recs.append({"origin": o.isoformat(), "h": k + 1, "metric": metric, "obs": y,
                         "med": round(med, 1), "logerr": math.log(y / med) if y > 0 else None,
                         "wis": wis(qs, M.QLEVELS, y) / max(med, 1e-9),
                         "mae": abs(y - med) / med,
                         "in50": qs[M.QLEVELS.index(0.25)] <= y <= qs[M.QLEVELS.index(0.75)],
                         "in90": qs[0] <= y <= qs[-1], "plateau": o >= PLATEAU_FROM})
            nb = base7[metric] * scale
            naive.append({"h": k + 1, "metric": metric, "mae": abs(y - nb) / nb,
                          "logerr": math.log(y / nb) if y > 0 and nb > 0 else None,
                          "plateau": o >= PLATEAU_FROM})

def summ(rs, metric, h=None, plateau=None, key="wis"):
    sel = [r for r in rs if r["metric"] == metric and r.get("logerr") is not None
           and (h is None or r["h"] == h) and (plateau is None or r["plateau"] == plateau)]
    if not sel: return None
    out = {"n": len(sel), "bias": round(float(np.mean([r["logerr"] for r in sel])), 4),
           "relMAE": round(float(np.mean([r["mae"] for r in sel])), 4)}
    if key in sel[0]:
        out["relWIS"] = round(float(np.mean([r[key] for r in sel])), 4)
        out["cov50"] = round(float(np.mean([r["in50"] for r in sel])), 3)
        out["cov90"] = round(float(np.mean([r["in90"] for r in sel])), 3)
    return out

R = {"lag_days": LAG, "n_origins": len(ORIGINS), "params":
     {k: M.PARAMS[k] for k in ("LEVEL_LOGSD", "GROWTH_SD", "GROWTH_DF", "RW_SD",
                               "REGIME_SHIFT_SD", "WIN_SHOCK_SD", "K_DAY_CASES",
                               "K_DAY_DEATHS", "GROWTH_PERSISTENCE_WEIGHT")}}
for metric in ("cases", "deaths"):
    R[f"{metric}_all"] = summ(recs, metric)
    R[f"{metric}_by_h"] = {str(h): summ(recs, metric, h=h) for h in (1, 2, 3, 4)}
    R[f"{metric}_plateau"] = summ(recs, metric, plateau=True)
    R[f"{metric}_plateau_by_h"] = {str(h): summ(recs, metric, h=h, plateau=True) for h in (1, 2, 3, 4)}
    R[f"{metric}_decline"] = summ(recs, metric, plateau=False)
    R[f"{metric}_naive_all"] = summ(naive, metric)
    R[f"{metric}_naive_plateau"] = summ(naive, metric, plateau=True)
R["rows"] = recs
(REPO / "reasoning/code/numbers_backtest_final_2026-12-01.json").write_text(json.dumps(R, indent=1, default=str))
for metric in ("cases", "deaths"):
    print(metric, "ALL", R[f"{metric}_all"])
    print(metric, "by h", json.dumps(R[f"{metric}_by_h"]))
    print(metric, "PLATEAU", R[f"{metric}_plateau"])
    print(metric, "plateau by h", json.dumps(R[f"{metric}_plateau_by_h"]))
    print(metric, "naive all", R[f"{metric}_naive_all"], "naive plateau", R[f"{metric}_naive_plateau"])
    print()
