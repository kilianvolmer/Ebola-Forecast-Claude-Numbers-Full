#!/usr/bin/env python3.13
"""Width calibration sweep for the 2026-12-01 round.

Three independent readings all say the published intervals have been too wide:
  (1) the live record of 18 shipped rounds (evidence P): cases cov50 0.667 / cov90 0.955
  (2) the rolling-origin backtest, all 20 origins: cases cov50 0.743 / cov90 0.946
  (3) the backtest restricted to the plateau regime: cases cov50 0.804 / cov90 1.000
This script prices how far the width has to move, separating the SHARED CORE block
(LEVEL_LOGSD, REGIME_SHIFT_SD, WIN_SHOCK_SD, RW_SD -- near-Gaussian, hits both metrics) from
the DRIFT block (GROWTH_SD, Student-t(5) -- heavy-tailed, protects cov90 at long horizons) and
from the DEATHS-ONLY block (RHO_SLOPE_SD, RHO_EPS_SD).

Writes reasoning/code/numbers_widthsweep_2026-12-01.json
"""
import copy, datetime as dt, importlib.util, json, math
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location("m", REPO / "reasoning/code/numbers_model_2026-12-01.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
bt_spec = importlib.util.spec_from_file_location("bt", REPO / "reasoning/code/numbers_backtest_2026-12-01.py")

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
    med = qs[levels.index(0.50)]
    s = abs(y - med) / 2.0; k = 0
    for i, a in enumerate(levels):
        if a >= 0.5: break
        b = 1 - a; lo, hi = qs[i], qs[levels.index(b)]
        alpha = 2 * a
        s += (alpha / 2.0) * ((hi - lo) + (2 / alpha) * (lo - y) * (y < lo)
                              + (2 / alpha) * (y - hi) * (y > hi))
        k += 1
    return s / (k + 0.5)

def run(P, n_paths=16_000):
    recs = []
    for i, o in enumerate(ORIGINS):
        fr = M.frame(o, cutoff=o - dt.timedelta(days=LAG))
        if (max(fr["cases"]) - min(fr["cases"])).days < 42: continue
        est = M.estimate(fr, P=P)
        sim = M.simulate(fr, est, n_paths=n_paths, seed=90000 + i, P=P)
        anchor, hs = fr["anchor_date"], fr["horizons"]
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
                recs.append({"origin": o, "h": k + 1, "metric": metric, "obs": y, "med": med,
                             "logerr": math.log(y / med) if y > 0 else None,
                             "wis": wis(qs, M.QLEVELS, y) / max(med, 1e-9),
                             "in50": qs[M.QLEVELS.index(0.25)] <= y <= qs[M.QLEVELS.index(0.75)],
                             "in90": qs[0] <= y <= qs[-1],
                             "plateau": o >= PLATEAU_FROM})
    return recs

def summ(recs, metric, plateau=None, h=None):
    sel = [r for r in recs if r["metric"] == metric and r["logerr"] is not None
           and (plateau is None or r["plateau"] == plateau) and (h is None or r["h"] == h)]
    if not sel: return None
    return {"n": len(sel), "bias": round(float(np.mean([r["logerr"] for r in sel])), 4),
            "relWIS": round(float(np.mean([r["wis"] for r in sel])), 4),
            "cov50": round(float(np.mean([r["in50"] for r in sel])), 3),
            "cov90": round(float(np.mean([r["in90"] for r in sel])), 3)}

base = copy.deepcopy(M.PARAMS)
R = {"note": "core = LEVEL_LOGSD, REGIME_SHIFT_SD, WIN_SHOCK_SD, RW_SD; drift = GROWTH_SD"}

# ---- W1: empirical log-error sd of the SHIPPED median, by regime and horizon ------------------
recs0 = run(base, n_paths=16_000)
R["W1_empirical_logsd"] = {}
for metric in ("cases", "deaths"):
    for lbl, sel in (("all", [r for r in recs0 if r["metric"] == metric]),
                     ("plateau", [r for r in recs0 if r["metric"] == metric and r["plateau"]]),
                     ("last8_h1", [r for r in recs0 if r["metric"] == metric and r["h"] == 1
                                   and r["origin"] >= dt.date(2026, 10, 6)])):
        v = [r["logerr"] for r in sel if r["logerr"] is not None]
        R["W1_empirical_logsd"][f"{metric}_{lbl}"] = {
            "n": len(v), "sd": round(float(np.std(v, ddof=1)), 4),
            "mean": round(float(np.mean(v)), 4),
            "p05_p95": [round(float(np.quantile(v, 0.05)), 4), round(float(np.quantile(v, 0.95)), 4)]}
print("W1", json.dumps(R["W1_empirical_logsd"], indent=1))

# ---- W2: global core scale x drift scale -----------------------------------------------------
R["W2_grid"] = {}
for core in (1.00, 0.85, 0.70, 0.60, 0.50):
    for drift in (1.00, 0.80, 0.65):
        P = copy.deepcopy(base)
        for kk in ("LEVEL_LOGSD", "REGIME_SHIFT_SD", "WIN_SHOCK_SD", "RW_SD"):
            P[kk] = base[kk] * core
        P["GROWTH_SD"] = base["GROWTH_SD"] * drift
        rr = run(P, n_paths=16_000)
        key = f"core{core}_drift{drift}"
        R["W2_grid"][key] = {"cases": summ(rr, "cases"), "deaths": summ(rr, "deaths"),
                             "cases_plateau": summ(rr, "cases", plateau=True),
                             "deaths_plateau": summ(rr, "deaths", plateau=True),
                             "cases_h1": summ(rr, "cases", h=1), "cases_h4": summ(rr, "cases", h=4),
                             "deaths_h1": summ(rr, "deaths", h=1)}
        print("W2", key, "C", R["W2_grid"][key]["cases"], "D", R["W2_grid"][key]["deaths"])

# ---- W3: deaths-only block, at the chosen core -----------------------------------------------
R["W3_rho_block"] = {}
for core in (0.70, 0.60):
    for rs, re_ in ((0.022, 0.020), (0.030, 0.030), (0.036, 0.038), (0.042, 0.046)):
        P = copy.deepcopy(base)
        for kk in ("LEVEL_LOGSD", "REGIME_SHIFT_SD", "WIN_SHOCK_SD", "RW_SD"):
            P[kk] = base[kk] * core
        P["GROWTH_SD"] = base["GROWTH_SD"] * 0.80
        P["RHO_SLOPE_SD"] = rs; P["RHO_EPS_SD"] = re_
        rr = run(P, n_paths=16_000)
        key = f"core{core}_rs{rs}_re{re_}"
        R["W3_rho_block"][key] = {"cases": summ(rr, "cases"), "deaths": summ(rr, "deaths"),
                                  "deaths_plateau": summ(rr, "deaths", plateau=True),
                                  "deaths_h1": summ(rr, "deaths", h=1),
                                  "deaths_h4": summ(rr, "deaths", h=4)}
        print("W3", key, "D", R["W3_rho_block"][key]["deaths"], "Dh1", R["W3_rho_block"][key]["deaths_h1"])

(REPO / "reasoning/code/numbers_widthsweep_2026-12-01.json").write_text(json.dumps(R, indent=1, default=str))
print("written")
