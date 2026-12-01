#!/usr/bin/env python3.13
"""Final width choice for the 2026-12-01 round.

The W2 grid showed the published width is dominated by the DRIFT term (GROWTH_SD x Student-t)
at +2..+4 and by the CORE block at +1, and that narrowing improves the proper score (relWIS)
while cov90 falls.  This script prices a short list of named candidates on relWIS and on
coverage by metric and horizon, so the shipped setting is a measured choice rather than the
grid optimum.  It also reports the MEDIAN PUBLISHED WIDTH each candidate would print at the
live anchor, which is what a reader actually sees.

Writes reasoning/code/numbers_widthpick_2026-12-01.json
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

def run(P, n_paths=20_000):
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
                recs.append({"h": k + 1, "metric": metric, "obs": y, "med": med,
                             "logerr": math.log(y / med) if y > 0 else None,
                             "wis": wis(qs, M.QLEVELS, y) / max(med, 1e-9),
                             "in50": qs[M.QLEVELS.index(0.25)] <= y <= qs[M.QLEVELS.index(0.75)],
                             "in90": qs[0] <= y <= qs[-1], "plateau": o >= PLATEAU_FROM})
    return recs

def summ(recs, metric, h=None, plateau=None):
    sel = [r for r in recs if r["metric"] == metric and r["logerr"] is not None
           and (h is None or r["h"] == h) and (plateau is None or r["plateau"] == plateau)]
    if not sel: return None
    return {"n": len(sel), "bias": round(float(np.mean([r["logerr"] for r in sel])), 4),
            "relWIS": round(float(np.mean([r["wis"] for r in sel])), 4),
            "cov50": round(float(np.mean([r["in50"] for r in sel])), 3),
            "cov90": round(float(np.mean([r["in90"] for r in sel])), 3)}

base = copy.deepcopy(M.PARAMS)

def mk(core, drift, df, rs=None, re_=None):
    P = copy.deepcopy(base)
    for kk in ("LEVEL_LOGSD", "REGIME_SHIFT_SD", "WIN_SHOCK_SD", "RW_SD"):
        P[kk] = round(base[kk] * core, 5)
    P["GROWTH_SD"] = round(base["GROWTH_SD"] * drift, 5)
    P["GROWTH_DF"] = df
    if rs is not None: P["RHO_SLOPE_SD"] = rs
    if re_ is not None: P["RHO_EPS_SD"] = re_
    return P

CANDS = {
    "A_shipped_1124style": mk(1.00, 1.00, 5),
    "B_core85_drift85_df5": mk(0.85, 0.85, 5),
    "C_core85_drift80_df4": mk(0.85, 0.80, 4),
    "D_core80_drift75_df4": mk(0.80, 0.75, 4),
    "E_core85_drift90_df4": mk(0.85, 0.90, 4),
    "F_core90_drift85_df4": mk(0.90, 0.85, 4),
    "G_core85_drift85_df4": mk(0.85, 0.85, 4),
}

# live frame, to report the width a candidate would actually publish
fr_live = M.frame(dt.date(2026, 12, 1))
R = {"candidates": {}}
for name, P in CANDS.items():
    rr = run(P)
    est = M.estimate(fr_live, P=P)
    sim = M.simulate(fr_live, est, n_paths=120_000, seed=20261201, P=P)
    widths = {}
    for metric, key in (("cases", "new_cases"), ("deaths", "new_deaths")):
        q = np.quantile(sim[key], [0.05, 0.25, 0.50, 0.75, 0.95], axis=0)
        widths[metric] = {"median": [int(round(x)) for x in q[2]],
                          "w50_pct": [round(float((q[3][k] - q[1][k]) / q[2][k]), 4) for k in range(4)],
                          "w90_pct": [round(float((q[4][k] - q[0][k]) / q[2][k]), 4) for k in range(4)]}
    R["candidates"][name] = {
        "params": {k: P[k] for k in ("LEVEL_LOGSD", "REGIME_SHIFT_SD", "WIN_SHOCK_SD", "RW_SD",
                                     "GROWTH_SD", "GROWTH_DF", "RHO_SLOPE_SD", "RHO_EPS_SD")},
        "cases": summ(rr, "cases"), "deaths": summ(rr, "deaths"),
        "cases_plateau": summ(rr, "cases", plateau=True),
        "deaths_plateau": summ(rr, "deaths", plateau=True),
        "cases_by_h": {str(h): summ(rr, "cases", h=h) for h in (1, 2, 3, 4)},
        "deaths_by_h": {str(h): summ(rr, "deaths", h=h) for h in (1, 2, 3, 4)},
        "live_widths": widths}
    c, dd = R["candidates"][name]["cases"], R["candidates"][name]["deaths"]
    print(f"{name:24s} C wis {c['relWIS']} cov {c['cov50']}/{c['cov90']} | "
          f"D wis {dd['relWIS']} cov {dd['cov50']}/{dd['cov90']} | "
          f"live C w50 {widths['cases']['w50_pct']} w90 {widths['cases']['w90_pct']}")

(REPO / "reasoning/code/numbers_widthpick_2026-12-01.json").write_text(json.dumps(R, indent=1, default=str))
print("written")
