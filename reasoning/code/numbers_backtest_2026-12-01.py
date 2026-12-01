#!/usr/bin/env python3.13
"""Rolling-origin backtest of the SHIPPED procedure, round 2026-12-01.

Replays numbers_model_2026-12-01.py at historical pseudo-forecast dates, pretending the series
stopped TWO days before each origin -- the actual reporting lag at this round's anchor
(anchor 2026-11-29, cutoff 2026-12-01).  Origins are Tuesdays, so every replayed round has the
SAME STRUCTURE as the live one: anchor = a Sunday, horizons = the next four Sundays,
days_from_anchor = 7 / 14 / 21 / 28.  That makes this the most structurally faithful backtest of
the series so far (previous rounds replayed a 3-day lag onto Friday anchors).

PART A   shipped settings: bias, relMAE, relWIS, coverage, by horizon and by regime
PART B   GROWTH_PERSISTENCE_WEIGHT sweep
PART C   interval-width grid (GROWTH_SD x WIN_SHOCK_SD)
PART D   LEVEL_WEIGHTS variants
PART E   RHO_ADJ sweep
PART J   GROWTH_DROP_MAX_INFLUENCE on/off
PART K   K_DAY_CASES / K_DAY_DEATHS sensitivity
PART L   LEVEL_LOGSD sensitivity (the one width parameter changed this round)
PART M   reporting-lag sensitivity (2 vs 3 vs 4 days)
"""
import copy, datetime as dt, importlib.util, json, math
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location("m", REPO / "reasoning/code/numbers_model_2026-12-01.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
OUT = REPO / "reasoning/code/numbers_backtest_2026-12-01.json"

FULL_C, FULL_D = M.load_series(dt.date(2026, 12, 31))
LAST = max(FULL_C)
N_PATHS = 24_000
LAG = 2                      # this round's real reporting lag: anchor 11-29, cutoff 12-01

ORIGINS = []
d = dt.date(2026, 7, 14)     # Tuesdays
while d <= LAST:
    ORIGINS.append(d)
    d += dt.timedelta(days=7)
PLATEAU_FROM = dt.date(2026, 9, 1)


def obs_increment(series, hi_t, lo_t):
    his = [x for x in series if x <= hi_t]; los = [x for x in series if x <= lo_t]
    if not his or not los or hi_t > LAST:
        return None
    hi, lo = max(his), max(los)
    if (hi - lo).days <= 0:
        return None
    return series[hi] - series[lo], (hi - lo).days, (hi_t - lo_t).days


def wis(qs, levels, y):
    """Weighted interval score from a symmetric quantile set (approximates CRPS)."""
    med = qs[levels.index(0.50)]
    s = abs(y - med) / 2.0
    k = 0
    for i, a in enumerate(levels):
        if a >= 0.5:
            break
        b = 1 - a
        lo, hi = qs[i], qs[levels.index(b)]
        alpha = 2 * a
        s += (alpha / 2.0) * ((hi - lo) + (2 / alpha) * (lo - y) * (y < lo)
                              + (2 / alpha) * (y - hi) * (y > hi))
        k += 1
    return s / (k + 0.5)


def run(P, origins=ORIGINS, n_paths=N_PATHS, lag=LAG):
    recs = []
    for i, o in enumerate(origins):
        cutoff = o - dt.timedelta(days=lag)
        try:
            fr = M.frame(o, cutoff=cutoff)
        except ValueError:
            continue
        if (max(fr["cases"]) - min(fr["cases"])).days < 42:
            continue
        est = M.estimate(fr, P=P)
        sim = M.simulate(fr, est, n_paths=n_paths, seed=90000 + i, P=P)
        anchor, hs = fr["anchor_date"], fr["horizons"]
        for k, h in enumerate(hs):
            lo_t = anchor if k == 0 else h - dt.timedelta(days=7)
            for metric, key, series in (("cases", "new_cases", FULL_C),
                                        ("deaths", "new_deaths", FULL_D)):
                got = obs_increment(series, h, lo_t)
                if got is None:
                    continue
                y, obs_days, want_days = got
                scale = obs_days / want_days if obs_days < want_days else 1.0
                draws = sim[key][:, k] * scale
                qs = [float(np.quantile(draws, q)) for q in M.QLEVELS]
                med = qs[M.QLEVELS.index(0.50)]
                if med <= 0:
                    continue
                recs.append({"origin": o.isoformat(), "h": k + 1, "metric": metric,
                             "obs": y, "med": med, "logerr": math.log(y / med) if y > 0 else None,
                             "wis": wis(qs, M.QLEVELS, y) / max(med, 1e-9),
                             "mae": abs(y - med) / med,
                             "in50": qs[M.QLEVELS.index(0.25)] <= y <= qs[M.QLEVELS.index(0.75)],
                             "in90": qs[0] <= y <= qs[-1],
                             "plateau": o >= PLATEAU_FROM})
    return recs


def summarise(recs, metric=None, h=None, plateau=None):
    sel = [r for r in recs if (metric is None or r["metric"] == metric)
           and (h is None or r["h"] == h)
           and (plateau is None or r["plateau"] == plateau)
           and r["logerr"] is not None]
    if not sel:
        return None
    return {"n": len(sel),
            "bias": round(float(np.mean([r["logerr"] for r in sel])), 4),
            "relMAE": round(float(np.mean([r["mae"] for r in sel])), 4),
            "relWIS": round(float(np.mean([r["wis"] for r in sel])), 4),
            "cov50": round(float(np.mean([r["in50"] for r in sel])), 3),
            "cov90": round(float(np.mean([r["in90"] for r in sel])), 3)}


R = {"origins": [o.isoformat() for o in ORIGINS], "n_paths": N_PATHS, "lag_days": LAG}
base = copy.deepcopy(M.PARAMS)

# ---------------- PART A ----------------
recs = run(base)
R["A_shipped"] = {"all_cases": summarise(recs, "cases"), "all_deaths": summarise(recs, "deaths"),
                  "by_h_cases": {str(h): summarise(recs, "cases", h) for h in (1, 2, 3, 4)},
                  "by_h_deaths": {str(h): summarise(recs, "deaths", h) for h in (1, 2, 3, 4)},
                  "plateau_cases": summarise(recs, "cases", plateau=True),
                  "decline_cases": summarise(recs, "cases", plateau=False),
                  "plateau_deaths": summarise(recs, "deaths", plateau=True)}
R["A_rows"] = [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}
               for r in recs if r["h"] == 1]
print("PART A", json.dumps(R["A_shipped"], indent=1))

# ---------------- PART B ----------------
R["B_persistence"] = {}
for g in (0.35, 0.50, 0.65, 0.80, 1.00):
    P = copy.deepcopy(base); P["GROWTH_PERSISTENCE_WEIGHT"] = g
    rr = run(P, n_paths=12_000)
    R["B_persistence"][str(g)] = {"cases": summarise(rr, "cases"),
                                  "cases_plateau": summarise(rr, "cases", plateau=True),
                                  "deaths": summarise(rr, "deaths")}
    print("PART B", g, R["B_persistence"][str(g)]["cases"])

# ---------------- PART C ----------------
R["C_width"] = {}
for gsd in (0.0160, 0.0182, 0.0210):
    for wsh in (0.072, 0.080, 0.088, 0.098):
        P = copy.deepcopy(base); P["GROWTH_SD"] = gsd; P["WIN_SHOCK_SD"] = wsh
        rr = run(P, n_paths=12_000)
        R["C_width"][f"{gsd}_{wsh}"] = {"cases": summarise(rr, "cases"),
                                        "deaths": summarise(rr, "deaths")}
        print("PART C", gsd, wsh, R["C_width"][f"{gsd}_{wsh}"]["cases"],
              R["C_width"][f"{gsd}_{wsh}"]["deaths"])

# ---------------- PART D ----------------
VAR = {"equal5_shipped": {7: .2, 10: .2, 14: .2, 21: .2, 28: .2},
       "long_lean": {14: .3, 21: .3, 28: .4},
       "pure28": {28: 1.0},
       "pure7": {7: 1.0},
       "equal6_plus42": {7: 1/6, 10: 1/6, 14: 1/6, 21: 1/6, 28: 1/6, 42: 1/6}}
R["D_level_weights"] = {}
for name, w in VAR.items():
    P = copy.deepcopy(base); P["LEVEL_WEIGHTS"] = w
    rr = run(P, n_paths=12_000)
    R["D_level_weights"][name] = {"cases": summarise(rr, "cases"),
                                  "cases_plateau": summarise(rr, "cases", plateau=True),
                                  "cases_decline": summarise(rr, "cases", plateau=False)}
    print("PART D", name, R["D_level_weights"][name]["cases"])

# ---------------- PART E ----------------
R["E_rho_adj"] = {}
for a in (0.985, 1.000, 1.015, 1.030):
    P = copy.deepcopy(base); P["RHO_ADJ"] = a
    rr = run(P, n_paths=12_000)
    R["E_rho_adj"][str(a)] = {"deaths": summarise(rr, "deaths"), "cases": summarise(rr, "cases")}
    print("PART E", a, R["E_rho_adj"][str(a)]["deaths"])

# ---------------- PART J ----------------
R["J_drop_influential"] = {}
for flag in (False, True):
    P = copy.deepcopy(base); P["GROWTH_DROP_MAX_INFLUENCE"] = flag
    rr = run(P, n_paths=12_000)
    R["J_drop_influential"][str(flag)] = {"cases": summarise(rr, "cases"),
                                          "cases_plateau": summarise(rr, "cases", plateau=True),
                                          "deaths": summarise(rr, "deaths")}
    print("PART J", flag, R["J_drop_influential"][str(flag)]["cases"])

# ---------------- PART K ----------------
R["K_dispersion"] = {}
for kc, kd in ((35.0, 80.0), (27.0, 70.0), (22.0, 60.0), (16.0, 45.0)):
    P = copy.deepcopy(base); P["K_DAY_CASES"] = kc; P["K_DAY_DEATHS"] = kd
    rr = run(P, n_paths=12_000)
    R["K_dispersion"][f"{kc}_{kd}"] = {"cases": summarise(rr, "cases"),
                                       "deaths": summarise(rr, "deaths")}
    print("PART K", kc, kd, R["K_dispersion"][f"{kc}_{kd}"])

# ---------------- PART L ----------------
R["L_level_logsd"] = {}
for ls in (0.060, 0.070, 0.075, 0.085):
    P = copy.deepcopy(base); P["LEVEL_LOGSD"] = ls
    rr = run(P, n_paths=12_000)
    R["L_level_logsd"][str(ls)] = {"cases": summarise(rr, "cases"),
                                   "cases_h1": summarise(rr, "cases", h=1),
                                   "deaths": summarise(rr, "deaths")}
    print("PART L", ls, R["L_level_logsd"][str(ls)]["cases"])

# ---------------- PART M ----------------
R["M_lag"] = {}
for lg in (2, 3, 4):
    rr = run(base, n_paths=12_000, lag=lg)
    R["M_lag"][str(lg)] = {"cases": summarise(rr, "cases"), "deaths": summarise(rr, "deaths")}
    print("PART M", lg, R["M_lag"][str(lg)])

OUT.write_text(json.dumps(R, indent=1, default=str))
print("written", OUT)
