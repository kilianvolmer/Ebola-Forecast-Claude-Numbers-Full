#!/usr/bin/env python3
"""Rolling-origin backtest of the SHIPPED procedure, round 2026-12-29.

Replays numbers_model_2026-12-29.py at 23 weekly pseudo-forecast dates (2026-07-21 ..
2026-12-22); the last of them has no scorable horizon yet, so 22 origins and 164 horizons score with THIS round's real
reporting lag (4 days) and THIS round's anchor weekday (Friday), so every replayed round has the
live 9/16/23/30-day horizon structure.  Scores only horizons whose outcome is fully observed in
the series as it stands at the live cutoff.

PART A  shipped settings
PART B  GROWTH_SD grid -- re-priced, not re-cut: no horizon from the round that first shipped
        0.0080 is observed yet, so the grid is the only evidence available about it
PART C  naive baseline (mean of the last 7 daily increments x window length); C2 is the
        same baseline on PLATEAU origins only, the head-to-head that section 9.2 quotes
PART D  PLATEAU subset (origins from 2026-10-01), which is the regime the live anchor is in
PART E  GROWTH_PERSISTENCE_WEIGHT sweep -- the knob three converging estimators argue about
PART F  RHO_PERSISTENCE_WEIGHT sweep + the rho-level diagnostic: is the standing deaths bias
        (medians 4-8% low at every horizon) a ratio-LEVEL error, and can any setting fix it?
Writes reasoning/code/numbers_backtest_2026-12-29.json
"""
import json, math, datetime as dt
from pathlib import Path
import numpy as np
import importlib.util

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("nm", HERE / "numbers_model_2026-12-29.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

LIVE_FD = dt.date(2026, 12, 29)
LAG_DAYS = 4                      # anchor_date = forecast_date - 4  (2026-12-25 for the live run)
N_PATHS = 40_000

FULL_C, FULL_D = M.load_series(dt.date(2027, 12, 31))
AMAX = max(FULL_C)


def cum(series, d):
    ks = [k for k in series if k <= d]
    return series[max(ks)] if ks else None


def origins():
    out, d = [], dt.date(2026, 7, 21)
    while d < LIVE_FD:
        if d.weekday() == 1:                      # Tuesday, like the live forecast_date
            out.append(d)
        d += dt.timedelta(days=7)
    return out


def replay(fd, params, seed):
    cutoff = fd - dt.timedelta(days=LAG_DAYS)
    fr = M.frame(fd, cutoff=cutoff)
    est = M.estimate(fr, P=params)
    sim = M.simulate(fr, est, n_paths=N_PATHS, seed=seed, P=params)
    q = M.quantiles(sim)
    rows = []
    for mi, metric in enumerate(("cases", "deaths")):
        series = FULL_C if metric == "cases" else FULL_D
        for k, h in enumerate(fr["horizons"]):
            if h > AMAX:
                continue
            start = fr["anchor_date"] if k == 0 else fr["horizons"][k - 1]
            obs = cum(series, h) - cum(series, start)
            col = q[(metric, "new")][:, k]
            med = float(col[9])
            if med <= 0 or obs <= 0:
                continue
            pct = float(np.interp(obs, col, M.QLEVELS))
            rows.append(dict(fd=str(fd), anchor=str(fr["anchor_date"]), metric=metric,
                             h="+%d" % (k + 1), days=(h - fr["anchor_date"]).days,
                             obs=int(obs), median=med, logerr=math.log(obs / med), pit=pct,
                             in50=bool(col[4] <= obs <= col[14]),
                             in90=bool(col[0] <= obs <= col[18])))
    return rows


def summarise(rows, label):
    out = {}
    for metric in ("cases", "deaths"):
        for h in ("+1", "+2", "+3", "+4"):
            sub = [r for r in rows if r["metric"] == metric and r["h"] == h]
            if not sub:
                continue
            lg = np.array([r["logerr"] for r in sub])
            out["%s %s" % (metric, h)] = dict(
                n=len(sub), bias=float(lg.mean()), sd=float(lg.std(ddof=1)) if len(sub) > 1 else None,
                mae=float(np.abs(lg).mean()),
                cov50=float(np.mean([r["in50"] for r in sub])),
                cov90=float(np.mean([r["in90"] for r in sub])))
    agg = np.array([r["logerr"] for r in rows])
    out["ALL"] = dict(n=len(rows), bias=float(agg.mean()), mae=float(np.abs(agg).mean()),
                      cov50=float(np.mean([r["in50"] for r in rows])),
                      cov90=float(np.mean([r["in90"] for r in rows])))
    print("\n== %s ==" % label)
    for k, v in out.items():
        print("  %-12s n=%2d bias %+0.4f mae %.4f cov50 %.2f cov90 %.2f"
              % (k, v["n"], v["bias"], v["mae"], v["cov50"], v["cov90"]))
    return out


def naive(fd):
    """Baseline: mean of the last 7 daily increments, x window length."""
    cutoff = fd - dt.timedelta(days=LAG_DAYS)
    fr = M.frame(fd, cutoff=cutoff)
    a = fr["anchor_date"]
    rows = []
    for metric, trunc, full in (("cases", fr["cases"], FULL_C), ("deaths", fr["deaths"], FULL_D)):
        hi = trunc[max(trunc)]
        lo_d = max(d for d in trunc if d <= a - dt.timedelta(days=7))
        rate = (hi - trunc[lo_d]) / (a - lo_d).days
        for k, h in enumerate(fr["horizons"]):
            if h > AMAX:
                continue
            start = a if k == 0 else fr["horizons"][k - 1]
            obs = cum(full, h) - cum(full, start)
            pred = rate * (h - start).days
            if pred > 0 and obs > 0:
                rows.append(dict(fd=str(fd), metric=metric, h="+%d" % (k + 1),
                                 logerr=math.log(obs / pred)))
    return rows


if __name__ == "__main__":
    res = {}
    ors = origins()
    print("origins:", len(ors), ors[0], "->", ors[-1])

    shipped = []
    for i, fd in enumerate(ors):
        shipped += replay(fd, M.PARAMS, seed=20261229 + 97 * i)
    res["A_shipped"] = summarise(shipped, "PART A shipped")
    res["A_rows"] = shipped

    res["B_growth_sd"] = {}
    for g in (0.0146, 0.0110, 0.0080, 0.0060):
        P = dict(M.PARAMS); P["GROWTH_SD"] = g
        rr = []
        for i, fd in enumerate(ors):
            rr += replay(fd, P, seed=20261229 + 97 * i)
        res["B_growth_sd"]["%.4f" % g] = summarise(rr, "PART B GROWTH_SD=%.4f" % g)

    nb = []
    for fd in ors:
        nb += naive(fd)
    nout = {}
    for metric in ("cases", "deaths"):
        for h in ("+1", "+2", "+3", "+4"):
            sub = [r for r in nb if r["metric"] == metric and r["h"] == h]
            if sub:
                lg = np.array([r["logerr"] for r in sub])
                nout["%s %s" % (metric, h)] = dict(n=len(sub), bias=float(lg.mean()),
                                                   mae=float(np.abs(lg).mean()))
    print("\n== PART C naive baseline (mae to compare with PART A) ==")
    for k, v in nout.items():
        print("  %-12s n=%2d bias %+0.4f mae %.4f" % (k, v["n"], v["bias"], v["mae"]))
    res["C_naive"] = nout
    # the same baseline restricted to PLATEAU origins, which is the regime the live anchor is in
    nplat = {}
    for metric in ("cases", "deaths"):
        for h in ("+1", "+2", "+3", "+4"):
            sub = [r for r in nb if r["metric"] == metric and r["h"] == h and r["fd"] >= "2026-10-01"]
            if sub:
                lg = np.array([r["logerr"] for r in sub])
                nplat["%s %s" % (metric, h)] = dict(n=len(sub), bias=float(lg.mean()),
                                                    mae=float(np.abs(lg).mean()))
    allp = np.array([r["logerr"] for r in nb if r["fd"] >= "2026-10-01"])
    nplat["ALL"] = dict(n=int(allp.size), bias=float(allp.mean()), mae=float(np.abs(allp).mean()))
    print("\n== PART C2 naive baseline, PLATEAU origins only ==")
    for k, v in nplat.items():
        print("  %-12s n=%2d bias %+0.4f mae %.4f" % (k, v["n"], v["bias"], v["mae"]))
    res["C2_naive_plateau"] = nplat

    plateau = [r for r in shipped if r["fd"] >= "2026-10-01"]
    res["D_plateau"] = summarise(plateau, "PART D shipped, PLATEAU origins only")

    res["E_growth_persistence"] = {}
    for gp in (0.50, 0.65, 0.80):
        P = dict(M.PARAMS); P["GROWTH_PERSISTENCE_WEIGHT"] = gp
        rr = []
        for i, fd in enumerate(ors):
            rr += replay(fd, P, seed=20261229 + 97 * i)
        res["E_growth_persistence"]["%.2f" % gp] = summarise(
            rr, "PART E GROWTH_PERSISTENCE_WEIGHT=%.2f" % gp)
        res["E_growth_persistence"]["%.2f_plateau" % gp] = summarise(
            [r for r in rr if r["fd"] >= "2026-10-01"],
            "PART E GROWTH_PERSISTENCE_WEIGHT=%.2f, PLATEAU only" % gp)

    res["F_rho_persistence"] = {}
    for rp in (0.40, 0.65, 0.85):
        P = dict(M.PARAMS); P["RHO_PERSISTENCE_WEIGHT"] = rp
        rr = []
        for i, fd in enumerate(ors):
            rr += replay(fd, P, seed=20261229 + 97 * i)
        res["F_rho_persistence"]["%.2f" % rp] = summarise(
            [r for r in rr if r["metric"] == "deaths"], "PART F RHO_PERSISTENCE_WEIGHT=%.2f" % rp)

    # the rho-LEVEL diagnostic: shipped rho0 at each origin against the ratio actually realised
    # over that origin's +1 window.  If the deaths bias is a level error this is where it shows.
    rho_diag = []
    for fd in ors:
        cutoff = fd - dt.timedelta(days=LAG_DAYS)
        fr = M.frame(fd, cutoff=cutoff)
        est = M.estimate(fr, P=M.PARAMS)
        a, h1 = fr["anchor_date"], fr["horizons"][0]
        if h1 > AMAX:
            continue
        dc = cum(FULL_C, h1) - cum(FULL_C, a)
        dd = cum(FULL_D, h1) - cum(FULL_D, a)
        if dc > 0:
            rho_diag.append(dict(fd=str(fd), anchor=str(a), rho0=est["rho"],
                                 realised=dd / dc, logerr=math.log((dd / dc) / est["rho"])))
    lg = np.array([r["logerr"] for r in rho_diag])
    res["F_rho_level_diag"] = dict(n=len(rho_diag), mean_logerr=float(lg.mean()),
                                   sd_logerr=float(lg.std(ddof=1)),
                                   frac_realised_above_rho0=float(np.mean(lg > 0)),
                                   rows=rho_diag)
    print("\n== PART F rho-level diagnostic (realised +1 rho vs shipped rho0) ==")
    print("  n=%d mean log err %+0.4f sd %.4f  share realised ABOVE rho0 %.2f"
          % (len(rho_diag), lg.mean(), lg.std(ddof=1), np.mean(lg > 0)))

    (HERE / "numbers_backtest_2026-12-29.json").write_text(json.dumps(res, indent=1))
    print("\nwrote numbers_backtest_2026-12-29.json")
