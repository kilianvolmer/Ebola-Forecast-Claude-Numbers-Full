#!/usr/bin/env python3
"""Evidence/diagnostics for the 2026-11-03 DRC BDBV numbers forecast.

Reads the in-repo national series and characterises:
  - weekly increments (cases, deaths) on several week-anchorings
  - log-linear growth rates over trailing windows
  - overdispersion of daily increments
  - backtest of the 2026-10-27 round against what the series now shows
All current-outbreak figures come from data/processed/DRC_numerical_data_daily.csv.
"""
import csv, json, math, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = ROOT / "data/processed/DRC_numerical_data_daily.csv"
OUT = ROOT / "reasoning/code/numbers_evidence_2026-11-03.json"

CUTOFF = dt.date(2026, 11, 3)

def load():
    cases, deaths = {}, {}
    with SERIES.open() as fh:
        for r in csv.DictReader(fh):
            d = dt.date.fromisoformat(r["date"])
            if d > CUTOFF:
                continue
            if r["national_cumulative_confirmed_cases"].strip():
                cases[d] = int(r["national_cumulative_confirmed_cases"])
            if r["national_cumulative_confirmed_deaths"].strip():
                deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    return cases, deaths

cases, deaths = load()
anchor_date = max(max(cases), max(deaths))
res = {
    "anchor_date": anchor_date.isoformat(),
    "anchor_cases": cases[max(cases)],
    "anchor_deaths": deaths[max(deaths)],
    "last_case_date": max(cases).isoformat(),
    "last_death_date": max(deaths).isoformat(),
    "missing_death_dates_last30": [d.isoformat() for d in sorted(cases)
                                   if d >= anchor_date - dt.timedelta(days=30) and d not in deaths],
    "missing_case_dates_last30": [d.isoformat() for d in sorted(deaths)
                                  if d >= anchor_date - dt.timedelta(days=30) and d not in cases],
}

def weekly(series, end, n=12):
    """n successive 7-day increments ending at `end` (most recent first)."""
    out = []
    for k in range(n):
        hi = end - dt.timedelta(days=7 * k)
        lo = hi - dt.timedelta(days=7)
        if hi in series and lo in series:
            out.append({"week_end": hi.isoformat(), "inc": series[hi] - series[lo]})
    return out

res["weekly_cases_end_Sat"] = weekly(cases, anchor_date)          # 2026-10-31 is a Saturday
res["weekly_deaths_end_Sat"] = weekly(deaths, anchor_date)
res["weekly_cases_end_Sun"] = weekly(cases, dt.date(2026, 10, 25))
res["weekly_deaths_end_Sun"] = weekly(deaths, dt.date(2026, 10, 25))

def loglin(series, end, days):
    """OLS slope of log(cumulative increments) -> per-day growth of the increment process.
    Fits log(7-day trailing increment) vs day index over `days` days ending `end`."""
    xs, ys = [], []
    for k in range(days):
        hi = end - dt.timedelta(days=k)
        lo = hi - dt.timedelta(days=7)
        if hi in series and lo in series:
            inc = series[hi] - series[lo]
            if inc > 0:
                xs.append(-k); ys.append(math.log(inc))
    if len(xs) < 5:
        return None
    n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
    sxx = sum((x-mx)**2 for x in xs); sxy = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    slope = sxy/sxx
    resid = [y - (my + slope*(x-mx)) for x, y in zip(xs, ys)]
    sd = math.sqrt(sum(r*r for r in resid)/(n-2)) if n > 2 else 0.0
    se = sd/math.sqrt(sxx) if sxx > 0 else 0.0
    return {"n": n, "slope_per_day": slope, "se_slope": se,
            "weekly_growth_factor": math.exp(7*slope),
            "resid_sd_log": sd}

for w in (14, 21, 28, 42):
    res[f"loglin_cases_{w}d"] = loglin(cases, anchor_date, w)
    res[f"loglin_deaths_{w}d"] = loglin(deaths, anchor_date, w)

# daily increments + overdispersion on the trailing 28d (bridging gaps across missing days)
def daily_incs(series, end, days):
    ds = sorted(d for d in series if end - dt.timedelta(days=days) <= d <= end)
    out = []
    for a, b in zip(ds, ds[1:]):
        gap = (b - a).days
        out.append({"date": b.isoformat(), "gap_days": gap,
                    "inc": series[b] - series[a],
                    "per_day": (series[b] - series[a]) / gap})
    return out

res["daily_cases_28d"] = daily_incs(cases, anchor_date, 28)
res["daily_deaths_28d"] = daily_incs(deaths, anchor_date, 28)

def overdisp(incs):
    """Negative-binomial-style dispersion on per-day increments: var = mu + mu^2/k."""
    v = [x["per_day"] for x in incs if x["gap_days"] == 1]
    if len(v) < 5:
        return None
    n = len(v); mu = sum(v)/n
    var = sum((x-mu)**2 for x in v)/(n-1)
    k = (mu*mu)/(var-mu) if var > mu else None
    return {"n": n, "mean": mu, "var": var, "var_mean_ratio": var/mu if mu else None, "nb_k_daily": k}

res["overdisp_cases_28d"] = overdisp(res["daily_cases_28d"])
res["overdisp_deaths_28d"] = overdisp(res["daily_deaths_28d"])

# week-over-week ratios of the Saturday-anchored weekly increments
def wow(weeks):
    w = [x["inc"] for x in weeks]
    return [round(w[i]/w[i+1], 4) for i in range(len(w)-1) if w[i+1]]
res["wow_cases"] = wow(res["weekly_cases_end_Sat"])
res["wow_deaths"] = wow(res["weekly_deaths_end_Sat"])

# dispersion of weekly totals around a local level (process noise for the sim)
def weekly_logsd(weeks, n=8):
    import statistics
    v = [math.log(x["inc"]) for x in weeks[:n] if x["inc"] > 0]
    if len(v) < 4:
        return None
    # detrend linearly, report residual sd
    m = len(v); xs = list(range(m)); mx = sum(xs)/m; my = sum(v)/m
    sxx = sum((x-mx)**2 for x in xs); sxy = sum((x-mx)*(y-my) for x, y in zip(xs, v))
    b = sxy/sxx
    resid = [y-(my+b*(x-mx)) for x, y in zip(xs, v)]
    return {"n": m, "resid_sd_logweek": math.sqrt(sum(r*r for r in resid)/(m-2))}
res["weekly_logsd_cases"] = weekly_logsd(res["weekly_cases_end_Sat"])
res["weekly_logsd_deaths"] = weekly_logsd(res["weekly_deaths_end_Sat"])

# lagged CFR-style ratio: weekly deaths / weekly cases lagged L days
def lag_ratio(L):
    num, den = [], []
    for k in range(8):
        hi = anchor_date - dt.timedelta(days=7*k)
        lo = hi - dt.timedelta(days=7)
        chi = hi - dt.timedelta(days=L); clo = lo - dt.timedelta(days=L)
        if hi in deaths and lo in deaths and chi in cases and clo in cases:
            dd = deaths[hi]-deaths[lo]; dc = cases[chi]-cases[clo]
            if dc > 0:
                num.append(dd); den.append(dc)
    if not num:
        return None
    return {"lag": L, "n": len(num), "pooled_ratio": sum(num)/sum(den),
            "weekly_ratios": [round(a/b, 4) for a, b in zip(num, den)]}
res["lag_ratios"] = [lag_ratio(L) for L in (0, 7, 10, 14, 21)]

# ---- backtest of the 2026-10-27 round -------------------------------------
prev = ROOT / "forecasts/numbers/2026-10-27_full.csv"
bt = {"file": str(prev), "rows": []}
with prev.open() as fh:
    for r in csv.DictReader(fh):
        hd = dt.date.fromisoformat(r["horizon_date"])
        ad = dt.date.fromisoformat(r["anchor_date"])
        series = cases if r["metric"] == "cases" else deaths
        # score only horizons whose data we (partly) have
        if hd > anchor_date:
            # pro-rate the +1 bridging interval to the days we do observe
            if r["horizon"] == "+1" and ad in series:
                obs_days = (anchor_date - ad).days
                tot_days = int(r["days_from_anchor"])
                if obs_days <= 0:
                    continue
                obs = series[anchor_date] - series[ad] if r["type"] == "new" else series[anchor_date]
                scale = obs_days / tot_days
                qs = {k: float(r[k]) for k in r if k.startswith(("lo", "hi")) or k == "median"}
                if r["type"] == "new":
                    pred = {k: v*scale for k, v in qs.items()}
                else:
                    pred = {k: series[ad] + (v - series[ad])*scale for k, v in qs.items()}
                bt["rows"].append({
                    "metric": r["metric"], "type": r["type"], "horizon": r["horizon"],
                    "horizon_date": r["horizon_date"], "partial_obs_date": anchor_date.isoformat(),
                    "obs_days": obs_days, "total_days": tot_days,
                    "observed": obs, "pred_median_prorated": round(pred["median"], 1),
                    "pred_lo90_prorated": round(pred["lo90"], 1),
                    "pred_hi90_prorated": round(pred["hi90"], 1),
                    "ratio_obs_over_median": round(obs/pred["median"], 4) if pred["median"] else None,
                    "inside_90": pred["lo90"] <= obs <= pred["hi90"],
                    "inside_50": pred["lo50"] <= obs <= pred["hi50"],
                })
res["backtest_2026_10_27"] = bt

OUT.write_text(json.dumps(res, indent=2, default=str))
print(json.dumps({k: v for k, v in res.items()
                  if not k.startswith("daily_")}, indent=2, default=str))
