#!/usr/bin/env python3.13
"""CONFIRMATION REPLAY at the FINAL shipped parameters, round 2026-12-08.
-> numbers_backtest_final_2026-12-08.json

Same 22 Tuesday origins at the live 3-day reporting lag (Saturday anchors, 8/15/22/29-day
horizons).  Adds bias and coverage BY HORIZON, the plateau-regime subset, and the naive
persistence baseline scored on identical origins.
NOTE: the two holiday knobs (MISS_PROB_HOLIDAY, WIN_SHOCK_SD_HOLIDAY) never fire at any backtest
origin, because no scorable window in the record contains 25 December or 1 January.  They are
therefore UNPRICED by this backtest and are declared as judgment calls in the reasoning file.
"""
import json, math, datetime as dt, importlib.util
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location(
    "m8", REPO / "reasoning/code/numbers_model_2026-12-08.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

LAG, N_PATHS = 3, 60_000
QS = np.array(M.QLEVELS)
FC, FD = M.load_series(dt.date(2026, 12, 8))
LAST = max(FC)
ORIGINS = []
d = dt.date(2026, 7, 14)
while d <= dt.date(2026, 12, 8):
    ORIGINS.append(d); d += dt.timedelta(days=7)


def obs_inc(s, a, b):
    lo = [x for x in s if x <= a]
    if not lo: return None
    eff = min(b, LAST)
    if eff <= a: return None
    return (s[max(x for x in s if x <= eff)] - s[max(lo)], (eff - a).days, (b - a).days)


def wis(lad, y):
    tot = abs(y - lad[9]) / 2.0; w = 0.5
    for i in range(9):
        al = 2 * QS[i]; lo, hi = lad[i], lad[18 - i]
        tot += (al / 2) * ((hi - lo) + (2 / al) * max(lo - y, 0) + (2 / al) * max(y - hi, 0))
        w += al / 2
    return tot / w


rows, naive = [], []
hol_fired = 0
for oi, fd in enumerate(ORIGINS):
    fr = M.frame(fd, cutoff=fd - dt.timedelta(days=LAG))
    if (fr["anchor_date"] - min(fr["cases"])).days < 56: continue
    est = M.estimate(fr)
    sim = M.simulate(fr, est, n_paths=N_PATHS, seed=20261208 + oi)
    q = M.quantiles(sim); a = fr["anchor_date"]
    for k, h in enumerate(fr["horizons"]):
        st = a if k == 0 else h - dt.timedelta(days=7)
        span = [st + dt.timedelta(days=i) for i in range(1, (h - st).days + 1)]
        if any((d.month, d.day) in ((12, 25), (1, 1)) for d in span): hol_fired += 1
        for metric, src in (("cases", FC), ("deaths", FD)):
            got = obs_inc(src, st, h)
            if got is None: continue
            y, dobs, dwant = got
            if dobs < dwant: continue
            lad = q[(metric, "new")][:, k].astype(float)
            rows.append({"origin": str(fd), "h": k + 1, "metric": metric, "obs": int(y),
                         "median": float(lad[9]),
                         "logratio": math.log(max(y, 1) / max(lad[9], 1)),
                         "in50": bool(lad[4] <= y <= lad[14]),
                         "in90": bool(lad[0] <= y <= lad[18]),
                         "relwis": wis(lad, y) / max(y, 1),
                         "abserr": abs(y - lad[9]) / max(y, 1)})
            s = fr["cases"] if metric == "cases" else fr["deaths"]
            pred = M._window_rate(s, a, 7) * dwant
            naive.append({"origin": str(fd), "h": k + 1, "metric": metric,
                          "abserr": abs(y - pred) / max(y, 1),
                          "logratio": math.log(max(y, 1) / max(pred, 1))})


def summ(rs, metric, cond=lambda r: True):
    s = [r for r in rs if r["metric"] == metric and cond(r)]
    if not s: return None
    return {"n": len(s), "bias": round(float(np.mean([r["logratio"] for r in s])), 4),
            "relMAE": round(float(np.mean([r["abserr"] for r in s])), 4),
            "relWIS": round(float(np.mean([r["relwis"] for r in s])), 4),
            "cov50": round(float(np.mean([r["in50"] for r in s])), 4),
            "cov90": round(float(np.mean([r["in90"] for r in s])), 4)}


PLAT = lambda r: r["origin"] >= "2026-10-06"
O = {"n_origins": len({r['origin'] for r in rows}), "n_rows": len(rows),
     "holiday_windows_in_backtest": hol_fired}
for m in ("cases", "deaths"):
    O[f"{m}_all"] = summ(rows, m)
    O[f"{m}_plateau"] = summ(rows, m, PLAT)
    O[f"{m}_by_horizon"] = {h: summ(rows, m, (lambda hh: (lambda r: r["h"] == hh))(h))
                            for h in (1, 2, 3, 4)}
    O[f"{m}_plateau_by_horizon"] = {
        h: summ(rows, m, (lambda hh: (lambda r: r["h"] == hh and PLAT(r)))(h))
        for h in (1, 2, 3, 4)}
    O[f"naive_{m}_all"] = {"n": len([r for r in naive if r["metric"] == m]),
        "relMAE": round(float(np.mean([r["abserr"] for r in naive if r["metric"] == m])), 4),
        "bias": round(float(np.mean([r["logratio"] for r in naive if r["metric"] == m])), 4)}
    O[f"naive_{m}_plateau"] = {"n": len([r for r in naive if r["metric"] == m and PLAT(r)]),
        "relMAE": round(float(np.mean([r["abserr"] for r in naive
                                       if r["metric"] == m and PLAT(r)])), 4)}
O["rows"] = rows
(REPO / "reasoning/code/numbers_backtest_final_2026-12-08.json").write_text(json.dumps(O, indent=1))
print(json.dumps({k: v for k, v in O.items() if k != "rows"}, indent=1))
