#!/usr/bin/env python3
"""Diagnostics Q1-Q12 for the DRC reported-confirmed numbers forecast, round 2026-12-15.

Q1  git revision audit of the series since the 2026-12-08 commit
Q2  the dip-rebound question: after a LOW last-2-day reading, what does the next 8 days do?
Q3  the same for the anchor DAY alone
Q4  realised rho over the 8 and 29 days following an origin vs the slope estimated at it
Q5  empirical sd of log(obs/median) BY HORIZON over all scorable prior rounds
Q6  the same restricted to origins from 2026-10-01 (the plateau)
Q7  how unusual is the 7-day death burst / case lull in EACH metric separately
Q8  case trend at six window lengths on both weekly grids, with t
Q9  weekly death autocorrelation and rho autocorrelation, bootstrap CI
Q10 the 8-day +1 window's weekday composition
Q11 holiday windows: which horizons contain 25 Dec / 1 Jan
Q12 level-window sensitivity: L0 under each LEVEL_WEIGHTS candidate
"""
import csv, json, math, subprocess, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
CUTOFF = dt.date(2026, 12, 15)
OUT = REPO / "reasoning/code/numbers_diag_2026-12-15.json"


def load(cutoff=CUTOFF, text=None):
    cases, deaths = {}, {}
    rows = csv.DictReader(text.splitlines()) if text else csv.DictReader(SERIES.open())
    for r in rows:
        if r["nom"] != "DRC":
            continue
        d = dt.date.fromisoformat(r["date"])
        if d > cutoff:
            continue
        if r["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    return cases, deaths


def wrate(s, anchor, W):
    his = [d for d in s if d <= anchor]
    los = [d for d in s if d <= anchor - dt.timedelta(days=W)]
    if not his or not los:
        return None
    hi, lo = max(his), max(los)
    sp = (hi - lo).days
    return (s[hi] - s[lo]) / sp if sp > 0 else None


def fwd_rate(s, anchor, W):
    """mean units/day over the W days AFTER anchor, gap-aware."""
    his = [d for d in s if d <= anchor + dt.timedelta(days=W)]
    los = [d for d in s if d <= anchor]
    if not his or not los:
        return None
    hi, lo = max(his), max(los)
    sp = (hi - lo).days
    return (s[hi] - s[lo]) / sp if sp > 0 else None


def main():
    Q = {}
    cases, deaths = load()
    anchor = max(cases)

    # ---- Q1 revision audit --------------------------------------------------------------
    try:
        sha = subprocess.run(["git", "-C", str(REPO), "log", "--format=%H %cI", "-n", "40",
                              "--", str(SERIES.relative_to(REPO))],
                             capture_output=True, text=True, check=True).stdout.strip().split("\n")
        prev = None
        for line in sha[1:]:
            h, when = line.split()
            if when[:10] <= "2026-12-08":
                prev = (h, when)
                break
        if prev:
            old = subprocess.run(["git", "-C", str(REPO), "show",
                                  f"{prev[0]}:{SERIES.relative_to(REPO)}"],
                                 capture_output=True, text=True, check=True).stdout
            oc, od = load(dt.date(2026, 12, 31), text=old)
            newrows = sorted(set(cases) - set(oc))
            revis = [str(d) for d in sorted(set(oc) & set(cases))
                     if oc[d] != cases[d] or od.get(d) != deaths.get(d)]
            Q["Q1"] = {"prev_commit": prev[0][:8], "prev_commit_time": prev[1],
                       "new_rows": [str(d) for d in newrows], "revisions": revis,
                       "n_revisions": len(revis)}
        else:
            Q["Q1"] = {"note": "no pre-2026-12-08 commit of the series found"}
    except Exception as e:
        Q["Q1"] = {"error": str(e)}

    # ---- Q2 dip-rebound -----------------------------------------------------------------
    def rebound(s, nlast, fwd):
        rows = []
        ds = sorted(s)
        for d in ds:
            last = wrate(s, d, nlast)
            base = wrate(s, d - dt.timedelta(days=nlast), 7)
            nxt = fwd_rate(s, d, fwd)
            if last and base and base > 0 and nxt:
                rows.append((d, last / base, nxt / base))
        if not rows:
            return None
        x = np.array([r[1] for r in rows]); y = np.array([r[2] for r in rows])
        lo = x < np.quantile(x, 0.20)
        mid = (x >= np.quantile(x, 0.20)) & (x <= np.quantile(x, 0.80))
        b = np.polyfit(np.log(x), np.log(y), 1)
        return {"n": len(rows), "cur_dip": round(float(x[-1]), 4),
                "mean_fwd_all": round(float(y.mean()), 4),
                "mean_fwd_lowest_quintile": round(float(y[lo].mean()), 4),
                "median_fwd_lowest_quintile": round(float(np.median(y[lo])), 4),
                "mean_fwd_mid": round(float(y[mid].mean()), 4),
                "ols_log_slope": round(float(b[0]), 4), "ols_log_int": round(float(b[1]), 4),
                "fitted_fwd_at_cur": round(float(math.exp(b[1] + b[0] * math.log(x[-1]))), 4),
                "corr": round(float(np.corrcoef(np.log(x), np.log(y))[0, 1]), 4)}
    Q["Q2_cases_2d_fwd8"] = rebound(cases, 2, 8)
    Q["Q2_cases_3d_fwd8"] = rebound(cases, 3, 8)
    Q["Q2_deaths_2d_fwd8"] = rebound(deaths, 2, 8)
    Q["Q2_deaths_3d_fwd8"] = rebound(deaths, 3, 8)
    Q["Q2_cases_2d_fwd29"] = rebound(cases, 2, 29)
    Q["Q2_deaths_2d_fwd29"] = rebound(deaths, 2, 29)

    # ---- Q3 anchor day alone ------------------------------------------------------------
    Q["Q3_cases_1d_fwd8"] = rebound(cases, 1, 8)
    Q["Q3_deaths_1d_fwd8"] = rebound(deaths, 1, 8)

    # ---- Q4 realised rho vs slope -------------------------------------------------------
    def rho_slope_at(o, n=10):
        v = []
        for k in range(n + 2):
            hi = o - dt.timedelta(days=7 * k)
            c = wrate(cases, hi, 7); d_ = wrate(deaths, hi, 7)
            if c and d_ is not None and c > 0:
                v.append(d_ / c)
        if len(v) < n:
            return None
        y = np.log(np.asarray(v[:n]))
        x = np.arange(n - 1, -1, -1, dtype=float)
        return float(np.polyfit(x, y, 1)[0])
    rows = []
    o = dt.date(2026, 9, 5)
    while o <= anchor - dt.timedelta(days=29):
        sl = rho_slope_at(o)
        if sl is not None:
            r0 = wrate(deaths, o, 7) / wrate(cases, o, 7)
            for H in (8, 29):
                rc = fwd_rate(cases, o, H); rd = fwd_rate(deaths, o, H)
                if rc and rd is not None:
                    realised = math.log((rd / rc) / r0) / (H / 7.0)
                    rows.append({"origin": str(o), "H": H, "slope_est": round(sl, 5),
                                 "realised_per_week": round(realised, 5)})
        o += dt.timedelta(days=7)
    for H in (8, 29):
        sub = [r for r in rows if r["H"] == H]
        if len(sub) >= 4:
            x = np.array([r["slope_est"] for r in sub]); y = np.array([r["realised_per_week"] for r in sub])
            Q[f"Q4_realisation_H{H}"] = {"n": len(sub),
                                         "ols_slope": round(float(np.polyfit(x, y, 1)[0]), 4),
                                         "mean_est": round(float(x.mean()), 5),
                                         "mean_realised": round(float(y.mean()), 5),
                                         "ratio_of_means": round(float(y.mean() / x.mean()), 4)
                                         if x.mean() != 0 else None}
    Q["Q4_rows"] = rows

    # ---- Q5/Q6 empirical sd of log error by horizon --------------------------------------
    QN = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
          "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
    scored = []
    for f in sorted((REPO / "forecasts/numbers").glob("*_full.csv")):
        for row in csv.DictReader(f.open()):
            if row["country"] != "DRC" or row["type"] != "new":
                continue
            hd = dt.date.fromisoformat(row["horizon_date"])
            ad = dt.date.fromisoformat(row["anchor_date"])
            prev = ad if row["horizon"] == "+1" else hd - dt.timedelta(days=7)
            s = cases if row["metric"] == "cases" else deaths
            hi = [d for d in s if d <= hd]; lo = [d for d in s if d <= prev]
            if not hi or not lo or max(hi) <= prev:
                continue
            hi_d, lo_d = max(hi), max(lo)
            if (hi_d - lo_d).days < (hd - prev).days:
                continue          # fully observed windows only
            obs = s[hi_d] - s[lo_d]
            scored.append({"origin": row["forecast_date"], "metric": row["metric"],
                           "horizon": row["horizon"], "lr": math.log(obs / float(row["median"])),
                           "in50": float(row["lo50"]) <= obs <= float(row["hi50"])
                           if "lo50" in row else None})
    for tag, flt in (("Q5_all", lambda r: True),
                     ("Q6_from_2026-10-01", lambda r: r["origin"] >= "2026-10-01"),
                     ("Q6_from_2026-11-01", lambda r: r["origin"] >= "2026-11-01")):
        d = {}
        for m in ("cases", "deaths"):
            for h in ("+1", "+2", "+3", "+4"):
                v = [r["lr"] for r in scored if r["metric"] == m and r["horizon"] == h and flt(r)]
                if len(v) >= 3:
                    d[f"{m}{h}"] = {"n": len(v), "mean": round(float(np.mean(v)), 4),
                                    "sd": round(float(np.std(v, ddof=1)), 4)}
            v = [r["lr"] for r in scored if r["metric"] == m and flt(r)]
            d[m] = {"n": len(v), "mean": round(float(np.mean(v)), 4),
                    "sd": round(float(np.std(v, ddof=1)), 4),
                    "cov50": round(float(np.mean([r["in50"] for r in scored
                                                  if r["metric"] == m and flt(r)
                                                  and r["in50"] is not None])), 4)}
        Q[tag] = d

    # ---- Q7 how unusual are the last 7 days in each metric alone -------------------------
    def burst(s, W=7):
        ds = sorted(s); v = []
        for d in ds:
            cur = wrate(s, d, W); base = wrate(s, d - dt.timedelta(days=W), 28)
            if cur and base and base > 0:
                v.append((d, cur / base))
        arr = np.array([x for _, x in v]); cur = v[-1][1]
        return {"ratio": round(float(cur), 4), "n": len(arr),
                "pct_below": round(float((arr < cur).mean()), 4)}
    Q["Q7_cases_7d"] = burst(cases)
    Q["Q7_deaths_7d"] = burst(deaths)
    Q["Q7_cases_14d"] = burst(cases, 14)
    Q["Q7_deaths_14d"] = burst(deaths, 14)

    # ---- Q8 case trend both grids --------------------------------------------------------
    def grid(s, end, n):
        out = []
        for i in range(n):
            hi = end - dt.timedelta(days=7 * i)
            his = [d for d in s if d <= hi]; los = [d for d in s if d <= hi - dt.timedelta(days=7)]
            if not his or not los:
                break
            out.append(s[max(his)] - s[max(los)])
        return out
    sun = anchor - dt.timedelta(days=(anchor.weekday() - 6) % 7)
    if sun > anchor:
        sun -= dt.timedelta(days=7)
    def tslope(v, n):
        if len(v) < n:
            return None
        y = np.log(np.asarray(v[:n], dtype=float)); x = np.arange(n - 1, -1, -1, dtype=float)
        A = np.vstack([np.ones_like(x), x]).T
        b, *_ = np.linalg.lstsq(A, y, rcond=None)
        res = y - A @ b
        s2 = float(res @ res) / max(n - 2, 1); sx = float(((x - x.mean()) ** 2).sum())
        return [round(float(b[1]), 5), round(float(b[1] / math.sqrt(s2 / sx)), 3)]
    Q["Q8_case_trend_sat"] = {n: tslope(grid(cases, anchor, 14), n) for n in [4, 5, 6, 8, 10, 12]}
    Q["Q8_case_trend_sun"] = {n: tslope(grid(cases, sun, 14), n) for n in [4, 5, 6, 8, 10, 12]}

    # ---- Q9 autocorrelations with bootstrap CI --------------------------------------------
    def ac_ci(v):
        v = np.asarray(v, dtype=float)
        lg = np.diff(np.log(v[::-1]))
        r = float(np.corrcoef(lg[:-1], lg[1:])[0, 1])
        rng = np.random.default_rng(11); bs = []
        for _ in range(5000):
            idx = rng.integers(0, len(lg) - 1, len(lg) - 1)
            a, b = lg[:-1][idx], lg[1:][idx]
            if a.std() > 0 and b.std() > 0:
                bs.append(float(np.corrcoef(a, b)[0, 1]))
        return {"ac1": round(r, 4), "ci": [round(float(np.quantile(bs, 0.05)), 4),
                                           round(float(np.quantile(bs, 0.95)), 4)]}
    cw = grid(cases, anchor, 18); dw = grid(deaths, anchor, 18)
    Q["Q9_ac1_cases"] = ac_ci(cw)
    Q["Q9_ac1_deaths"] = ac_ci(dw)
    Q["Q9_ac1_rho"] = ac_ci([d / c for c, d in zip(cw, dw)])

    # ---- Q10 the 8-day window's weekday composition ---------------------------------------
    hs, d = [], dt.date(2026, 12, 16)
    while len(hs) < 4:
        if d.weekday() == 6:
            hs.append(d); d += dt.timedelta(days=7)
        else:
            d += dt.timedelta(days=1)
    w1 = [anchor + dt.timedelta(days=i + 1) for i in range((hs[0] - anchor).days)]
    Q["Q10_horizons"] = [str(h) for h in hs]
    Q["Q10_days_from_anchor"] = [(h - anchor).days for h in hs]
    Q["Q10_plus1_days"] = [f"{d} {d.strftime('%a')}" for d in w1]

    # ---- Q11 holiday windows ---------------------------------------------------------------
    hol = []
    for k, h in enumerate(hs):
        st = anchor + dt.timedelta(days=1) if k == 0 else hs[k - 1] + dt.timedelta(days=1)
        span = [st + dt.timedelta(days=i) for i in range((h - st).days + 1)]
        hol.append({"horizon": f"+{k+1}", "start": str(st), "end": str(h),
                    "contains_xmas": any((x.month, x.day) == (12, 25) for x in span),
                    "contains_newyear": any((x.month, x.day) == (1, 1) for x in span)})
    Q["Q11_holiday"] = hol

    # ---- Q12 level sensitivity --------------------------------------------------------------
    cand = {"equal_5win_7_10_14_21_28": {7: .2, 10: .2, 14: .2, 21: .2, 28: .2},
            "short_7_10_14": {7: 1/3, 10: 1/3, 14: 1/3},
            "long_14_21_28": {14: 1/3, 21: 1/3, 28: 1/3},
            "wide_7_14_28_56": {7: .25, 14: .25, 28: .25, 56: .25}}
    Q["Q12_level"] = {k: round(sum(w * wrate(cases, anchor, W) for W, w in v.items()), 4)
                      for k, v in cand.items()}
    Q["Q12_death_level"] = {k: round(sum(w * wrate(deaths, anchor, W) for W, w in v.items()), 4)
                            for k, v in cand.items()}

    OUT.write_text(json.dumps(Q, indent=1, default=str))
    print(json.dumps({k: v for k, v in Q.items() if k != "Q4_rows"}, indent=1, default=str))


if __name__ == "__main__":
    main()
