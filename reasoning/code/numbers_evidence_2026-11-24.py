#!/usr/bin/env python3.13
"""Evidence pack for the DRC reported-confirmed numbers forecast, round 2026-11-24.

Reads ONLY data/processed/DRC_numerical_data_daily.csv (national confirmed cases/deaths) plus
the prior forecast CSVs under forecasts/numbers/ for scoring.  Nothing operational, biological,
clinical or laboratory-related is read, computed or stored.

PARTS
  A  trailing-window mean daily reported rates (gap aware)
  B  weekly grids (anchor-aligned and true-Sunday), week-on-week log changes
  C  deaths/cases ratio by trailing window, by weekly grid, by 14-day block
  D  weekday relatives + their per-cell sampling error; the +1 bridging-window factor
  E  interval-censored quasi-Poisson growth fits + dispersion phi
  F  NegBin daily dispersion k for both metrics
  G  bulk-dump scan
  H  reporting-gap census
  J  "are the last days low?" (right-truncation test)
  K  leave-one-day-out jackknife of the growth fits
  L  step test (last 12 d vs prior 14 d), over-dispersion adjusted
  M  lag-1 autocorrelation: daily increments and weekly log changes (mean reversion)
  N  suspected-cases-in-isolation column (leading-indicator context only)
  P  score every prior numbers round against what has since been reported
"""
import csv, json, math, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
CUTOFF = dt.date(2026, 11, 24)          # information cutoff 2026-11-24T01:00Z
OUT = REPO / "reasoning/code/numbers_evidence_2026-11-24.json"

def load():
    cases, deaths, iso = {}, {}, {}
    with SERIES.open() as fh:
        for r in csv.DictReader(fh):
            if r["nom"] != "DRC":
                continue
            d = dt.date.fromisoformat(r["date"])
            if d > CUTOFF:
                continue
            if r["national_cumulative_confirmed_cases"].strip():
                cases[d] = int(r["national_cumulative_confirmed_cases"])
            if r["national_cumulative_confirmed_deaths"].strip():
                deaths[d] = int(r["national_cumulative_confirmed_deaths"])
            if r.get("national_suspected_cases_in_isolation", "").strip():
                iso[d] = int(r["national_suspected_cases_in_isolation"])
    return cases, deaths, iso

cases, deaths, iso = load()
ANCHOR = max(max(cases), max(deaths))
R = {"anchor_date": ANCHOR.isoformat(), "anchor_cases": cases[ANCHOR], "anchor_deaths": deaths[ANCHOR],
     "n_days_span": (ANCHOR - min(cases)).days + 1, "n_rows_cases": len(cases), "n_rows_deaths": len(deaths),
     "first_date": min(cases).isoformat()}

def wrate(series, anchor, W):
    his = [d for d in series if d <= anchor]
    los = [d for d in series if d <= anchor - dt.timedelta(days=W)]
    if not his or not los:
        return None
    hi, lo = max(his), max(los)
    span = (hi - lo).days
    return (series[hi] - series[lo]) / span if span > 0 else None

# ---------- A ----------
WS = [5, 7, 8, 9, 10, 12, 14, 18, 21, 24, 28, 35, 42, 56]
R["A_rates"] = {str(W): {"cases_per_day": round(wrate(cases, ANCHOR, W), 4),
                         "deaths_per_day": round(wrate(deaths, ANCHOR, W), 4)} for W in WS}

# ---------- B ----------
def weekly_grid(series, end, n=14, step=7):
    out = []
    for i in range(n):
        hi_t, lo_t = end - dt.timedelta(days=7 * i), end - dt.timedelta(days=7 * (i + 1))
        his = [d for d in series if d <= hi_t]; los = [d for d in series if d <= lo_t]
        if not his or not los:
            break
        hi, lo = max(his), max(los)
        span = (hi - lo).days
        if span <= 0:
            break
        out.append({"end": hi_t.isoformat(), "count": series[hi] - series[lo],
                    "span": span, "per7": round((series[hi] - series[lo]) / span * 7, 2)})
    return out

R["B_weekly_anchor_grid_cases"] = weekly_grid(cases, ANCHOR)
R["B_weekly_anchor_grid_deaths"] = weekly_grid(deaths, ANCHOR)
# the true-Sunday grid the horizons live on; newest cell may be scaled
last_sun = ANCHOR - dt.timedelta(days=(ANCHOR.weekday() - 6) % 7)
if last_sun > ANCHOR:
    last_sun -= dt.timedelta(days=7)
nxt_sun = last_sun + dt.timedelta(days=7)
R["B_sunday_grid_cases"] = weekly_grid(cases, nxt_sun)
R["B_sunday_grid_deaths"] = weekly_grid(deaths, nxt_sun)

def wow(grid):
    v = [g["per7"] for g in grid if g["per7"] > 0]
    return [round(math.log(v[i] / v[i + 1]), 4) for i in range(len(v) - 1)]
R["B_wow_logchange_cases"] = wow(R["B_weekly_anchor_grid_cases"])
R["B_wow_logchange_deaths"] = wow(R["B_weekly_anchor_grid_deaths"])
# full record of week-on-week changes on the anchor grid
full_c = weekly_grid(cases, ANCHOR, n=40)
R["B_wow_full_cases"] = wow(full_c)
R["B_wow_full_sd"] = round(float(np.std(R["B_wow_full_cases"], ddof=1)), 4)

# ---------- C ----------
R["C_rho_by_window"] = {str(W): round(wrate(deaths, ANCHOR, W) / wrate(cases, ANCHOR, W), 6)
                        for W in [7, 10, 14, 21, 28, 35, 42, 56, 84]}
R["C_rho_weekly_grid"] = [round(d["count"] / c["count"], 4) if c["count"] else None
                          for c, d in zip(R["B_weekly_anchor_grid_cases"], R["B_weekly_anchor_grid_deaths"])]
blocks = []
for i in range(6):
    hi_t, lo_t = ANCHOR - dt.timedelta(days=14 * i), ANCHOR - dt.timedelta(days=14 * (i + 1))
    his = [d for d in cases if d <= hi_t]; los = [d for d in cases if d <= lo_t]
    if not his or not los:
        break
    hi, lo = max(his), max(los)
    nc, nd = cases[hi] - cases[lo], deaths[hi] - deaths[lo]
    blocks.append({"end": hi_t.isoformat(), "cases": nc, "deaths": nd,
                   "rho": round(nd / nc, 4) if nc else None})
R["C_14d_blocks"] = blocks
R["C_cum_cfr"] = round(cases and deaths[ANCHOR] / cases[ANCHOR], 6)

# ratio trend test: regress log(weekly rho) on week index over several window lengths
rho_weekly = [x for x in R["C_rho_weekly_grid"] if x]
trend = {}
for n in (4, 6, 8, 10, 12, len(rho_weekly)):
    if n > len(rho_weekly):
        continue
    y = np.log(np.array(rho_weekly[:n]))
    x = -np.arange(n, dtype=float)          # increasing in time
    b, a = np.polyfit(x, y, 1)
    resid = y - (a + b * x)
    s = float(np.sqrt((resid ** 2).sum() / max(n - 2, 1)))
    se = s / math.sqrt(((x - x.mean()) ** 2).sum()) if n > 2 else float("nan")
    trend[str(n)] = {"slope_per_week": round(float(b), 5), "se": round(se, 5),
                     "t": round(float(b) / se, 2) if se else None, "resid_sd": round(s, 4)}
R["C_rho_trend"] = trend
# 28 vs prior 28
def span_count(series, hi_t, lo_t):
    hi = max(d for d in series if d <= hi_t); lo = max(d for d in series if d <= lo_t)
    return series[hi] - series[lo]
R["C_rho_28_vs_prior28"] = {
    "last28": round(span_count(deaths, ANCHOR, ANCHOR - dt.timedelta(days=28)) /
                    span_count(cases, ANCHOR, ANCHOR - dt.timedelta(days=28)), 4),
    "prior28": round(span_count(deaths, ANCHOR - dt.timedelta(days=28), ANCHOR - dt.timedelta(days=56)) /
                     span_count(cases, ANCHOR - dt.timedelta(days=28), ANCHOR - dt.timedelta(days=56)), 4)}

# ---------- D ----------
def weekday_rel(series, days=56):
    ds = sorted(d for d in series if ANCHOR - dt.timedelta(days=days) <= d <= ANCHOR)
    b = {i: [] for i in range(7)}
    for a_, b_ in zip(ds, ds[1:]):
        if (b_ - a_).days == 1:
            b[b_.weekday()].append(series[b_] - series[a_])
    allv = [x for v in b.values() for x in v]
    g = float(np.mean(allv)); sd = float(np.std(allv, ddof=1))
    rel = {i: (float(np.mean(b[i])) / g if b[i] else 1.0) for i in range(7)}
    m = float(np.mean(list(rel.values())))
    rel = {i: v / m for i, v in rel.items()}
    ncell = float(np.mean([len(v) for v in b.values()]))
    return (rel, round(float(np.std(list(rel.values()), ddof=1)), 4),
            round(sd / g / math.sqrt(ncell), 4), round(ncell, 2))
relc, spc, sec, nc_ = weekday_rel(cases)
reld, spd, sed, nd_ = weekday_rel(deaths)
R["D_weekday_cases"] = {"rel": {str(k): round(v, 4) for k, v in relc.items()},
                        "spread_sd": spc, "sampling_se": sec, "n_per_cell": nc_}
R["D_weekday_deaths"] = {"rel": {str(k): round(v, 4) for k, v in reld.items()},
                         "spread_sd": spd, "sampling_se": sed, "n_per_cell": nd_}
H1 = dt.date(2026, 11, 29)
bridge_days = [ANCHOR + dt.timedelta(days=i + 1) for i in range((H1 - ANCHOR).days)]
R["D_bridge"] = {"n_days": len(bridge_days),
                 "weekdays": [d.strftime("%a") for d in bridge_days],
                 "naive_factor_vs_week": round(len(bridge_days) / 7, 4),
                 "weekday_factor_full": round(sum(relc[d.weekday()] for d in bridge_days) / 7, 4),
                 "weekday_factor_shrunk25": round(sum(1 + 0.25 * (relc[d.weekday()] - 1)
                                                      for d in bridge_days) / 7, 4)}

# ---------- E ----------
def qp(series, W, drop=None):
    ds = sorted(d for d in series if ANCHOR - dt.timedelta(days=W) <= d <= ANCHOR)
    if drop:
        ds = [d for d in ds if d != drop]
    iv = []
    for a_, b_ in zip(ds, ds[1:]):
        n = (b_ - a_).days
        iv.append(((b_ - ANCHOR).days - (n - 1) / 2.0, n, series[b_] - series[a_]))
    if len(iv) < 4 or sum(y for _, _, y in iv) <= 0:
        return None, None
    r = 0.0
    a0 = math.log(max(sum(y for _, _, y in iv) / sum(n for _, n, _ in iv), 1e-6))
    for _ in range(200):
        g = np.zeros(2); Hm = np.zeros((2, 2))
        for mid, n, y in iv:
            mu = n * math.exp(a0 + r * mid)
            g += np.array([y - mu, mid * (y - mu)])
            Hm += np.array([[mu, mid * mu], [mid * mu, mid * mid * mu]])
        try:
            st = np.linalg.solve(Hm, g)
        except np.linalg.LinAlgError:
            return None, None
        a0 += st[0]; r += st[1]
        if max(abs(st)) < 1e-12:
            break
    chi = sum((y - n * math.exp(a0 + r * mid)) ** 2 / max(n * math.exp(a0 + r * mid), 1e-9)
              for mid, n, y in iv)
    return (r, chi / max(len(iv) - 2, 1)) if abs(r) < 0.25 else (None, None)

GW = [10, 14, 21, 28, 42, 56]
R["E_growth_cases"] = {}; R["E_growth_deaths"] = {}
for W in GW:
    r, phi = qp(cases, W); R["E_growth_cases"][str(W)] = {
        "r_per_day": round(r, 6) if r is not None else None,
        "weekly_factor": round(math.exp(7 * r), 4) if r is not None else None,
        "phi": round(phi, 3) if phi else None}
    r, phi = qp(deaths, W); R["E_growth_deaths"][str(W)] = {
        "r_per_day": round(r, 6) if r is not None else None,
        "weekly_factor": round(math.exp(7 * r), 4) if r is not None else None,
        "phi": round(phi, 3) if phi else None}
rs = [R["E_growth_cases"][str(W)]["r_per_day"] for W in GW]
R["E_growth_cases_sd_across_windows"] = round(float(np.std(rs, ddof=1)), 5)

# ---------- F ----------
def negbin_k(series, days):
    ds = sorted(d for d in series if ANCHOR - dt.timedelta(days=days) <= d <= ANCHOR)
    inc = [(series[b_] - series[a_]) / (b_ - a_).days for a_, b_ in zip(ds, ds[1:]) if (b_ - a_).days == 1]
    if len(inc) < 6:
        return None
    m, v = float(np.mean(inc)), float(np.var(inc, ddof=1))
    return round(m * m / (v - m), 2) if v > m else None
R["F_k_cases"] = {str(d): negbin_k(cases, d) for d in (14, 21, 28, 35, 56)}
R["F_k_deaths"] = {str(d): negbin_k(deaths, d) for d in (14, 21, 28, 35, 56)}

# ---------- G ----------
ds = sorted(cases)
dumps = []
for i, d in enumerate(ds):
    if i < 8:
        continue
    prev = ds[i - 1]
    if (d - prev).days != 1:
        continue
    inc = cases[d] - cases[prev]
    base_hi, base_lo = ds[i - 1], ds[max(i - 8, 0)]
    span = (base_hi - base_lo).days
    tm = (cases[base_hi] - cases[base_lo]) / span if span else 0
    if tm > 0 and inc > max(3.0 * tm, tm + 60):
        dumps.append({"date": d.isoformat(), "inc": inc, "trailing_mean": round(tm, 2),
                      "ratio": round(inc / tm, 2),
                      "death_share": round((deaths[d] - deaths[prev]) / inc, 3) if inc else None})
R["G_dumps"] = dumps
R["G_days_since_last_dump"] = (ANCHOR - dt.date.fromisoformat(dumps[-1]["date"])).days if dumps else None

# ---------- H ----------
span_days = [min(cases) + dt.timedelta(days=i) for i in range((ANCHOR - min(cases)).days + 1)]
missing = [d for d in span_days if d not in cases and d not in deaths]
deaths_only_missing = [d for d in span_days if d in cases and d not in deaths]
sundays = [d for d in span_days if d.weekday() == 6]
R["H_gaps"] = {"span": len(span_days), "both_missing": len(missing),
               "both_missing_dates": [d.isoformat() for d in missing],
               "both_missing_last30": sum(1 for d in missing if d > ANCHOR - dt.timedelta(days=30)),
               "deaths_only_missing": len(deaths_only_missing),
               "sundays_total": len(sundays),
               "sundays_reported": sum(1 for d in sundays if d in cases),
               "last12_sundays_reported": sum(1 for d in sundays[-12:] if d in cases)}

# ---------- J ----------
def last_days_rel(series, n=6, lookback=90):
    out = []
    ds_ = sorted(d for d in series if ANCHOR - dt.timedelta(days=lookback) <= d <= ANCHOR)
    for d in ds_[-n:]:
        prev = max(x for x in series if x < d)
        inc = (series[d] - series[prev]) / (d - prev).days
        lo = max(x for x in series if x <= d - dt.timedelta(days=8))
        base = (series[prev] - series[lo]) / (prev - lo).days
        out.append({"date": d.isoformat(), "dow": d.strftime("%a"), "rel": round(inc / base, 3)})
    return out
R["J_last_days_cases"] = last_days_rel(cases)
R["J_last_days_deaths"] = last_days_rel(deaths)
# distribution of day/prior-7d-mean over 90 days
rels = []
ds_ = sorted(d for d in cases if ANCHOR - dt.timedelta(days=90) <= d <= ANCHOR)
for d in ds_:
    prevs = [x for x in cases if x < d]
    los = [x for x in cases if x <= d - dt.timedelta(days=8)]
    if not prevs or not los:
        continue
    prev, lo = max(prevs), max(los)
    inc = (cases[d] - cases[prev]) / (d - prev).days
    base = (cases[prev] - cases[lo]) / (prev - lo).days
    if base > 0:
        rels.append(inc / base)
R["J_rel_mean90"] = round(float(np.mean(rels)), 4)
R["J_rel_sd90"] = round(float(np.std(rels, ddof=1)), 4)
# the anchor day's own weekday distribution
aw = ANCHOR.weekday()
same = [r for r, d in zip(rels, ds_[-len(rels):]) if d.weekday() == aw]
R["J_anchor_weekday"] = {"dow": ANCHOR.strftime("%a"), "n": len(same),
                         "mean_rel": round(float(np.mean(same)), 3) if same else None,
                         "sd": round(float(np.std(same, ddof=1)), 3) if len(same) > 1 else None}

# ---------- K ----------
jk = {}
for W in GW:
    r_full, _ = qp(cases, W)
    if r_full is None:
        continue
    ds2 = sorted(d for d in cases if ANCHOR - dt.timedelta(days=W) <= d <= ANCHOR)[1:]
    vals = []
    for d in ds2:
        r, _ = qp(cases, W, drop=d)
        if r is not None:
            vals.append((abs(r - r_full), r, d))
    vals.sort()
    jk[str(W)] = {"r_full": round(r_full, 6),
                  "jk_min": round(min(v[1] for v in vals), 6),
                  "jk_max": round(max(v[1] for v in vals), 6),
                  "jk_sd": round(float(np.std([v[1] for v in vals], ddof=1)), 6),
                  "most_influential": vals[-1][2].isoformat(),
                  "r_without": round(vals[-1][1], 6)}
R["K_jackknife"] = jk

# ---------- L ----------
c12 = span_count(cases, ANCHOR, ANCHOR - dt.timedelta(days=12)) / 12
c14 = span_count(cases, ANCHOR - dt.timedelta(days=12), ANCHOR - dt.timedelta(days=26)) / 14
ratio = c12 / c14
z_pois = (math.log(ratio)) / math.sqrt(1 / (c12 * 12) + 1 / (c14 * 14))
R["L_step_test"] = {"last12_per_day": round(c12, 3), "prior14_per_day": round(c14, 3),
                    "ratio": round(ratio, 4), "log": round(math.log(ratio), 4),
                    "z_poisson": round(z_pois, 2), "z_phi2.5": round(z_pois / math.sqrt(2.5), 2)}

# ---------- M ----------
def acf1(x):
    x = np.asarray(x, float)
    if len(x) < 4:
        return None
    x = x - x.mean()
    return round(float((x[:-1] * x[1:]).sum() / (x ** 2).sum()), 4)
def daily_inc(series, days):
    ds_ = sorted(d for d in series if ANCHOR - dt.timedelta(days=days) <= d <= ANCHOR)
    return [(series[b_] - series[a_]) for a_, b_ in zip(ds_, ds_[1:]) if (b_ - a_).days == 1]
R["M_acf_daily_cases"] = {str(d): acf1(daily_inc(cases, d)) for d in (28, 56, 84)}
R["M_acf_daily_deaths"] = {str(d): acf1(daily_inc(deaths, d)) for d in (28, 56, 84)}
R["M_acf_weekly_logchange_cases"] = acf1(R["B_wow_full_cases"][::-1])
full_d = weekly_grid(deaths, ANCHOR, n=40)
R["M_acf_weekly_logchange_deaths"] = acf1(wow(full_d)[::-1])
# regression slope of this week's change on last week's
wc = R["B_wow_full_cases"][::-1]
if len(wc) > 3:
    b, a = np.polyfit(np.array(wc[:-1]), np.array(wc[1:]), 1)
    R["M_reg_slope_cases"] = round(float(b), 4)
wd = wow(full_d)[::-1]
if len(wd) > 3:
    b, a = np.polyfit(np.array(wd[:-1]), np.array(wd[1:]), 1)
    R["M_reg_slope_deaths"] = round(float(b), 4)

# ---------- N ----------
iso_sorted = sorted(iso)
R["N_isolation"] = {"last_20": [{"date": d.isoformat(), "v": iso[d]} for d in iso_sorted[-20:]],
                    "mean_last7": round(float(np.mean([iso[d] for d in iso_sorted[-7:]])), 1),
                    "mean_prior7": round(float(np.mean([iso[d] for d in iso_sorted[-14:-7]])), 1),
                    "mean_days_15_28": round(float(np.mean([iso[d] for d in iso_sorted[-28:-14]])), 1)}

# ---------- P ----------
def window_obs(series, hi_t, lo_t):
    """observed increment over (lo_t, hi_t]; returns (value, fully_observed, obs_days, want_days)."""
    want = (hi_t - lo_t).days
    hi_avail = max(d for d in series if d <= hi_t) if any(d <= hi_t for d in series) else None
    lo_avail = max(d for d in series if d <= lo_t) if any(d <= lo_t for d in series) else None
    if hi_avail is None or lo_avail is None:
        return None
    last = max(series)
    full = hi_t <= last
    obs_days = (hi_avail - lo_avail).days
    return {"value": series[hi_avail] - series[lo_avail], "full": full,
            "obs_days": obs_days, "want_days": want}

scores = []
for f in sorted((REPO / "forecasts/numbers").glob("*_full.csv")):
    rows = list(csv.DictReader(f.open()))
    rnd = rows[0]["forecast_date"]
    anc = dt.date.fromisoformat(rows[0]["anchor_date"])
    rec = {"round": rnd, "anchor_date": anc.isoformat()}
    for metric, series in (("cases", cases), ("deaths", deaths)):
        for h in ("+1", "+2", "+3", "+4"):
            rr = [x for x in rows if x["metric"] == metric and x["type"] == "new" and x["horizon"] == h]
            if not rr:
                continue
            rr = rr[0]
            hd = dt.date.fromisoformat(rr["horizon_date"])
            lo_t = anc if h == "+1" else hd - dt.timedelta(days=7)
            w = window_obs(series, hd, lo_t)
            if w is None or w["obs_days"] <= 0:
                continue
            med = float(rr["median"])
            scale = w["obs_days"] / w["want_days"]
            pred = med * scale
            rec[f"{metric}{h}"] = {"obs": w["value"], "pred_scaled": round(pred, 1),
                                   "ratio": round(w["value"] / pred, 3) if pred else None,
                                   "full": w["full"],
                                   "in50": float(rr["lo50"]) * scale <= w["value"] <= float(rr["hi50"]) * scale,
                                   "in90": float(rr["lo90"]) * scale <= w["value"] <= float(rr["hi90"]) * scale}
    scores.append(rec)
R["P_scores"] = scores
# pooled over fully observed windows
for metric in ("cases", "deaths"):
    lr, c50, c90 = [], [], []
    for rec in scores:
        for h in ("+1", "+2", "+3", "+4"):
            k = f"{metric}{h}"
            if k in rec and rec[k]["full"] and rec[k]["ratio"]:
                lr.append(math.log(rec[k]["ratio"])); c50.append(rec[k]["in50"]); c90.append(rec[k]["in90"])
    R[f"P_pooled_{metric}"] = {"n": len(lr), "mean_log": round(float(np.mean(lr)), 4),
                               "sd_log": round(float(np.std(lr, ddof=1)), 4),
                               "cov50": round(float(np.mean(c50)), 3), "cov90": round(float(np.mean(c90)), 3)}

OUT.write_text(json.dumps(R, indent=1, default=str))
print(json.dumps({k: v for k, v in R.items() if not k.startswith("P_scores")}, indent=1, default=str))
