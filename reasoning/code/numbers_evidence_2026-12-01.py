#!/usr/bin/env python3.13
"""Evidence for the DRC reported-confirmed numbers forecast, round 2026-12-01.

PARTS A-P.  Reads ONLY data/processed/DRC_numerical_data_daily.csv (the in-repo reference
series) plus the prior rounds' shipped CSVs under forecasts/numbers/ for scoring.
Writes reasoning/code/numbers_evidence_2026-12-01.json.

Reported confirmed counts only.  Nothing clinical, laboratory or operational anywhere.
"""
import csv, math, json, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
CUTOFF = dt.date(2026, 12, 1)
OUT = {}

def load():
    cases, deaths, rec, iso = {}, {}, {}, {}
    for r in csv.DictReader(SERIES.open()):
        if r["nom"] != "DRC":
            continue
        d = dt.date.fromisoformat(r["date"])
        if d > CUTOFF:
            continue
        if r["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(r["national_cumulative_confirmed_deaths"])
        if r["national_cumulative_recovered_cases"].strip():
            rec[d] = int(r["national_cumulative_recovered_cases"])
        if r["national_suspected_cases_in_isolation"].strip():
            iso[d] = int(r["national_suspected_cases_in_isolation"])
    return cases, deaths, rec, iso

cases, deaths, rec, iso = load()
anchor = max(max(cases), max(deaths))
OUT["anchor"] = {"date": str(anchor), "cases": cases[anchor], "deaths": deaths[anchor],
                 "weekday": anchor.strftime("%A"),
                 "n_case_obs": len(cases), "n_death_obs": len(deaths),
                 "first_date": str(min(cases)), "span_days": (anchor - min(cases)).days}

def wrate(series, a, W):
    his = [d for d in series if d <= a]
    los = [d for d in series if d <= a - dt.timedelta(days=W)]
    if not his or not los:
        return None
    hi, lo = max(his), max(los)
    span = (hi - lo).days
    return (series[hi] - series[lo]) / span if span > 0 else None

# ---- PART A: trailing-window mean daily rates -----------------------------------------------
WS = [5, 7, 9, 10, 12, 14, 18, 21, 24, 28, 35, 42, 56, 84]
OUT["A_trailing_rates"] = {
    "cases_per_day": {W: round(wrate(cases, anchor, W), 4) for W in WS if wrate(cases, anchor, W)},
    "deaths_per_day": {W: round(wrate(deaths, anchor, W), 4) for W in WS if wrate(deaths, anchor, W)},
}

# ---- PART B: weekly grids --------------------------------------------------------------------
def weekly_grid(series, a, n=16):
    out = []
    for k in range(n):
        hi_t, lo_t = a - dt.timedelta(days=7 * k), a - dt.timedelta(days=7 * (k + 1))
        his = [d for d in series if d <= hi_t]; los = [d for d in series if d <= lo_t]
        if not his or not los:
            break
        hi, lo = max(his), max(los)
        span = (hi - lo).days
        if span <= 0:
            break
        out.append({"week_end": str(hi_t), "obs_hi": str(hi), "obs_lo": str(lo),
                    "span": span, "raw": series[hi] - series[lo],
                    "per7": round((series[hi] - series[lo]) / span * 7, 1)})
    return out
OUT["B_weekly_anchor_grid_cases"] = weekly_grid(cases, anchor)
OUT["B_weekly_anchor_grid_deaths"] = weekly_grid(deaths, anchor)

# ---- PART C: ratio deaths/cases over trailing windows ----------------------------------------
OUT["C_rho_windows"] = {}
for W in WS:
    rc, rd = wrate(cases, anchor, W), wrate(deaths, anchor, W)
    if rc and rd is not None:
        OUT["C_rho_windows"][W] = round(rd / rc, 4)
OUT["C_rho_weekly_grid"] = []
gc, gd = OUT["B_weekly_anchor_grid_cases"], OUT["B_weekly_anchor_grid_deaths"]
for a_, b_ in zip(gc, gd):
    if a_["raw"] > 0:
        OUT["C_rho_weekly_grid"].append({"week_end": a_["week_end"], "rho": round(b_["raw"] / a_["raw"], 4)})
OUT["C_cum_cfr"] = round(deaths[anchor] / cases[anchor], 4)

# 14-day blocks
OUT["C_rho_14d_blocks"] = []
for k in range(6):
    hi_t, lo_t = anchor - dt.timedelta(days=14 * k), anchor - dt.timedelta(days=14 * (k + 1))
    his = [d for d in cases if d <= hi_t]; los = [d for d in cases if d <= lo_t]
    if not his or not los: break
    hi, lo = max(his), max(los)
    dc, dd = cases[hi] - cases[lo], deaths[hi] - deaths[lo]
    drr = rec.get(hi, 0) - rec.get(lo, 0)
    if dc > 0:
        OUT["C_rho_14d_blocks"].append({"block": f"{lo}->{hi}", "cases": dc, "deaths": dd,
                                        "recovered": drr, "rho": round(dd / dc, 4),
                                        "rec_per_case": round(drr / dc, 4)})

# ---- PART D: weekday relatives ---------------------------------------------------------------
def weekday_rel(series, a, days=56):
    ds = sorted(d for d in series if a - dt.timedelta(days=days) <= d <= a)
    buckets = {i: [] for i in range(7)}
    for x, y in zip(ds, ds[1:]):
        if (y - x).days == 1:
            buckets[y.weekday()].append(series[y] - series[x])
    allv = [v for b in buckets.values() for v in b]
    g = float(np.mean(allv))
    rel = {i: (float(np.mean(buckets[i])) / g if buckets[i] else 1.0) for i in range(7)}
    m = float(np.mean(list(rel.values())))
    rel = {i: v / m for i, v in rel.items()}
    se = float(np.std(allv, ddof=1)) / g / math.sqrt(np.mean([len(b) for b in buckets.values()]))
    return rel, float(np.std(list(rel.values()), ddof=1)), se, {i: len(b) for i, b in buckets.items()}
rc_, sd_c, se_c, n_c = weekday_rel(cases, anchor)
rd_, sd_d, se_d, n_d = weekday_rel(deaths, anchor)
OUT["D_weekday"] = {"cases_rel": {k: round(v, 4) for k, v in rc_.items()}, "cases_spread_sd": round(sd_c, 4),
                    "cases_cell_se": round(se_c, 4),
                    "deaths_rel": {k: round(v, 4) for k, v in rd_.items()}, "deaths_spread_sd": round(sd_d, 4),
                    "deaths_cell_se": round(se_d, 4), "cell_counts": n_c}

# ---- PART E: quasi-Poisson interval-censored growth fits + dispersion -------------------------
def qp(series, a, W, want_phi=False):
    ds = sorted(d for d in series if a - dt.timedelta(days=W) <= d <= a)
    iv = []
    for x, y in zip(ds, ds[1:]):
        n = (y - x).days
        iv.append(((y - a).days - (n - 1) / 2.0, n, series[y] - series[x]))
    if len(iv) < 4 or sum(y for _, _, y in iv) <= 0:
        return (None, None) if want_phi else None
    r = 0.0
    a0 = math.log(max(sum(y for _, _, y in iv) / sum(n for _, n, _ in iv), 1e-6))
    for _ in range(200):
        g = np.zeros(2); H = np.zeros((2, 2))
        for mid, n, y in iv:
            mu = n * math.exp(a0 + r * mid)
            g += np.array([y - mu, mid * (y - mu)])
            H += np.array([[mu, mid * mu], [mid * mu, mid * mid * mu]])
        try:
            step = np.linalg.solve(H, g)
        except np.linalg.LinAlgError:
            return (None, None) if want_phi else None
        a0 += step[0]; r += step[1]
        if max(abs(step)) < 1e-12:
            break
    if abs(r) >= 0.25:
        return (None, None) if want_phi else None
    if want_phi:
        chi = sum((y - n * math.exp(a0 + r * mid)) ** 2 / max(n * math.exp(a0 + r * mid), 1e-9)
                  for mid, n, y in iv)
        return r, chi / max(len(iv) - 2, 1)
    return r
GW = [10, 14, 21, 28, 42, 56]
OUT["E_growth_fits"] = {}
for W in GW:
    rC, phiC = qp(cases, anchor, W, True)
    rD, phiD = qp(deaths, anchor, W, True)
    OUT["E_growth_fits"][W] = {"cases_r": None if rC is None else round(rC, 6),
                               "cases_weekly_factor": None if rC is None else round(math.exp(7 * rC), 4),
                               "cases_phi": None if phiC is None else round(phiC, 3),
                               "deaths_r": None if rD is None else round(rD, 6),
                               "deaths_phi": None if phiD is None else round(phiD, 3)}
vals = [v["cases_r"] for v in OUT["E_growth_fits"].values() if v["cases_r"] is not None]
OUT["E_fit_spread_sd"] = round(float(np.std(vals, ddof=1)), 6)
WTS = {10: 0.10, 14: 0.15, 21: 0.20, 28: 0.25, 42: 0.15, 56: 0.15}
OUT["E_weighted_r_fit"] = round(sum(WTS[W] * OUT["E_growth_fits"][W]["cases_r"] for W in GW
                                    if OUT["E_growth_fits"][W]["cases_r"] is not None)
                                / sum(WTS[W] for W in GW if OUT["E_growth_fits"][W]["cases_r"] is not None), 6)

# ---- PART F: NegBin daily over-dispersion k --------------------------------------------------
def nb_k(series, a, days):
    ds = sorted(d for d in series if a - dt.timedelta(days=days) <= d <= a)
    inc = [series[y] - series[x] for x, y in zip(ds, ds[1:]) if (y - x).days == 1]
    if len(inc) < 6:
        return None
    m, v = float(np.mean(inc)), float(np.var(inc, ddof=1))
    return round(m * m / max(v - m, 1e-9), 2) if v > m else 999.0
OUT["F_nb_k"] = {"cases": {d: nb_k(cases, anchor, d) for d in (14, 21, 28, 35, 56)},
                 "deaths": {d: nb_k(deaths, anchor, d) for d in (14, 21, 28, 35, 56)}}

# ---- PART G: window-scale over-dispersion (weekly) -------------------------------------------
wk = [g["per7"] for g in OUT["B_weekly_anchor_grid_cases"]]
OUT["G_weekly_logsd_cases"] = round(float(np.std(np.log(wk), ddof=1)), 4)
wkd = [g["per7"] for g in OUT["B_weekly_anchor_grid_deaths"]]
OUT["G_weekly_logsd_deaths"] = round(float(np.std(np.log(wkd), ddof=1)), 4)
OUT["G_weekly_logchanges_cases"] = [round(math.log(wk[i] / wk[i + 1]), 4) for i in range(len(wk) - 1)]
OUT["G_weekly_logchanges_deaths"] = [round(math.log(wkd[i] / wkd[i + 1]), 4) for i in range(len(wkd) - 1)]

# ---- PART H: reporting gaps / Sunday coverage ------------------------------------------------
alld = sorted(set(list(cases) + list(deaths)))
full = []
d = min(alld)
while d <= anchor:
    full.append(d); d += dt.timedelta(days=1)
gaps = [str(d) for d in full if d not in cases and d not in deaths]
donly = [str(d) for d in full if d in deaths and d not in cases]
conly = [str(d) for d in full if d in cases and d not in deaths]
suns = [d for d in full if d.weekday() == 6]
OUT["H_gaps"] = {"all_gap_dates": gaps, "n_gaps": len(gaps), "deaths_only_blank": conly,
                 "cases_only_blank": donly,
                 "sundays_total": len(suns), "sundays_reported": sum(1 for d in suns if d in cases),
                 "last12_sundays_reported": sum(1 for d in suns[-12:] if d in cases),
                 "gaps_last_30d": [g for g in gaps if dt.date.fromisoformat(g) >= anchor - dt.timedelta(days=30)]}

# ---- PART I: bulk-dump scan ------------------------------------------------------------------
ds = sorted(cases)
dumps = []
for i in range(8, len(ds)):
    y, x = ds[i], ds[i - 1]
    if (y - x).days != 1: continue
    base = np.mean([cases[ds[j]] - cases[ds[j - 1]] for j in range(i - 7, i)
                    if (ds[j] - ds[j - 1]).days == 1])
    inc = cases[y] - cases[x]
    if base > 0 and inc > 3.0 * base and inc - base > 100:
        dumps.append({"date": str(y), "inc": inc, "base": round(float(base), 1),
                      "death_share": round((deaths[y] - deaths[x]) / max(inc, 1), 3)})
OUT["I_dumps"] = dumps
OUT["I_days_since_last_dump"] = (anchor - dt.date.fromisoformat(dumps[-1]["date"])).days if dumps else None

# ---- PART J: daily relatives, last 10 days ---------------------------------------------------
def rel_series(series):
    ds = sorted(series); out = []
    for i in range(8, len(ds)):
        y, x = ds[i], ds[i - 1]
        if (y - x).days != 1: continue
        hi_t = x; lo_t = x - dt.timedelta(days=7)
        los = [d for d in series if d <= lo_t]
        if not los: continue
        lo = max(los); span = (hi_t - lo).days
        if span <= 0: continue
        base = (series[hi_t] - series[lo]) / span
        if base > 0:
            out.append((y, (series[y] - series[x]) / base))
    return out
rc_s = dict(rel_series(cases)); rd_s = dict(rel_series(deaths))
OUT["J_daily_relatives_last10"] = [{"date": str(d), "dow": d.strftime("%a"),
                                    "cases_rel": round(rc_s[d], 3),
                                    "deaths_rel": round(rd_s.get(d, float('nan')), 3)}
                                   for d in sorted(rc_s)[-10:]]
rv = list(rc_s.values())
OUT["J_rel_mean_all"] = round(float(np.mean(rv)), 4)
OUT["J_rel_sd_all"] = round(float(np.std(rv, ddof=1)), 4)
sun_rels = [v for d, v in rc_s.items() if d.weekday() == 6]
OUT["J_sunday_rel"] = {"n": len(sun_rels), "mean": round(float(np.mean(sun_rels)), 4),
                       "sd": round(float(np.std(sun_rels, ddof=1)), 4),
                       "anchor_rel": round(rc_s[anchor], 4),
                       "z_for_sunday": round((rc_s[anchor] - float(np.mean(sun_rels))) / float(np.std(sun_rels, ddof=1)), 3)}

# ---- PART K: jackknife of growth fits --------------------------------------------------------
OUT["K_jackknife"] = {}
for W in GW:
    r_full = qp(cases, anchor, W)
    if r_full is None: continue
    rs = {}
    ds_w = sorted(d for d in cases if anchor - dt.timedelta(days=W) <= d <= anchor)
    for d in ds_w[1:]:
        sub = {k: v for k, v in cases.items() if k != d}
        r = qp(sub, anchor, W)
        if r is not None: rs[d] = r
    if not rs: continue
    infl = max(rs, key=lambda d: abs(rs[d] - r_full))
    OUT["K_jackknife"][W] = {"r_full": round(r_full, 6), "jk_min": round(min(rs.values()), 6),
                             "jk_max": round(max(rs.values()), 6),
                             "jk_sd": round(float(np.std(list(rs.values()), ddof=1)), 6),
                             "most_influential": str(infl), "r_without": round(rs[infl], 6)}
num = den = 0.0
for W in GW:
    if W in OUT["K_jackknife"]:
        num += WTS[W] * OUT["K_jackknife"][W]["r_without"]; den += WTS[W]
OUT["K_r_fit_drop_influential"] = round(num / den, 6)

# ---- PART L: step test -----------------------------------------------------------------------
def step(series, a, recent=12, prior=14):
    r1 = wrate(series, a, recent); r0 = wrate(series, a - dt.timedelta(days=recent), prior)
    n1 = r1 * recent
    z_pois = (math.log(r1 / r0)) / math.sqrt(1.0 / n1 + 1.0 / (r0 * prior))
    return {"recent_rate": round(r1, 3), "prior_rate": round(r0, 3),
            "ratio": round(r1 / r0, 4), "log": round(math.log(r1 / r0), 4),
            "z_poisson": round(z_pois, 3), "z_phi2.5": round(z_pois / math.sqrt(2.5), 3)}
OUT["L_step_cases"] = step(cases, anchor)
OUT["L_step_deaths"] = step(deaths, anchor)

# ---- PART M: autocorrelation -----------------------------------------------------------------
def ac1(x):
    x = np.asarray(x, float); x = x - x.mean()
    return float(np.sum(x[:-1] * x[1:]) / np.sum(x * x))
lc = OUT["G_weekly_logchanges_cases"]; ld = OUT["G_weekly_logchanges_deaths"]
# longer weekly series for autocorr
wk_long = [g["per7"] for g in weekly_grid(cases, anchor, 26)]
wkd_long = [g["per7"] for g in weekly_grid(deaths, anchor, 26)]
lcl = [math.log(wk_long[i] / wk_long[i + 1]) for i in range(len(wk_long) - 1)]
ldl = [math.log(wkd_long[i] / wkd_long[i + 1]) for i in range(len(wkd_long) - 1)]
OUT["M_autocorr"] = {"cases_weekly_logchange_full": round(ac1(lcl), 4),
                     "cases_weekly_logchange_last16": round(ac1(lcl[:16]), 4),
                     "deaths_weekly_logchange_full": round(ac1(ldl), 4),
                     "deaths_weekly_logchange_last16": round(ac1(ldl[:16]), 4),
                     "n_weeks": len(lcl)}
for d_ in (28, 56, 84):
    ds_ = sorted(d for d in cases if anchor - dt.timedelta(days=d_) <= d <= anchor)
    inc = [cases[y] - cases[x] for x, y in zip(ds_, ds_[1:]) if (y - x).days == 1]
    OUT["M_autocorr"][f"cases_daily_ac1_{d_}d"] = round(ac1(inc), 4)

# ---- PART N: isolation column leading indicator ----------------------------------------------
if len(iso) > 20:
    idates = sorted(d for d in iso if d <= anchor)
    OUT["N_isolation_recent"] = {str(d): iso[d] for d in idates[-14:]}
    i14 = [iso[d] for d in idates if d > anchor - dt.timedelta(days=14)]
    i28 = [iso[d] for d in idates if anchor - dt.timedelta(days=28) < d <= anchor - dt.timedelta(days=14)]
    OUT["N_isolation_means"] = {"last14": round(float(np.mean(i14)), 1),
                                "prev14": round(float(np.mean(i28)), 1),
                                "ratio": round(float(np.mean(i14)) / float(np.mean(i28)), 4)}

# ---- PART O: 7-day-span behaviour (the +1 window is exactly 7 days this round) ---------------
spans = []
ds_all = sorted(cases)
for d in ds_all:
    a7 = d - dt.timedelta(days=7); b7 = a7 - dt.timedelta(days=7)
    if a7 in cases and b7 in cases and d in cases:
        v1 = cases[d] - cases[a7]; v0 = cases[a7] - cases[b7]
        if v0 > 0:
            spans.append(v1 / v0)
OUT["O_week_on_week_ratio"] = {"n": len(spans), "mean": round(float(np.mean(spans)), 4),
                               "median": round(float(np.median(spans)), 4),
                               "sd": round(float(np.std(spans, ddof=1)), 4),
                               "logsd": round(float(np.std(np.log(spans), ddof=1)), 4)}

# ---- PART P: score every prior shipped round -------------------------------------------------
def cumval(series, d):
    his = [x for x in series if x <= d]
    return series[max(his)] if his else None
scores = []
for p in sorted((REPO / "forecasts/numbers").glob("*_full.csv")):
    for row in csv.DictReader(p.open()):
        if row["country"] != "DRC" or row["type"] != "new":
            continue
        ad = dt.date.fromisoformat(row["anchor_date"]); hd = dt.date.fromisoformat(row["horizon_date"])
        series = cases if row["metric"] == "cases" else deaths
        prev_h = hd - dt.timedelta(days=7)
        lo_t = ad if row["horizon"] == "+1" else prev_h
        if lo_t not in series:
            his = [x for x in series if x <= lo_t]
            if not his: continue
            lo_t2 = max(his)
        else:
            lo_t2 = lo_t
        nominal = (hd - lo_t).days
        hi_obs = max([x for x in series if x <= hd], default=None)
        if hi_obs is None or hi_obs <= lo_t2: continue
        observed_days = (hi_obs - lo_t2).days
        obs = series[hi_obs] - series[lo_t2]
        frac = observed_days / nominal
        med = float(row["median"])
        if frac < 0.5: continue
        scores.append({"file": p.name, "metric": row["metric"], "h": row["horizon"],
                       "horizon_date": str(hd), "nominal_days": nominal,
                       "observed_days": observed_days, "full": observed_days >= nominal,
                       "obs": obs, "median_prorated": round(med * frac, 1),
                       "ratio": round(obs / (med * frac), 4),
                       "in50": float(row["lo50"]) * frac <= obs <= float(row["hi50"]) * frac,
                       "in90": float(row["lo90"]) * frac <= obs <= float(row["hi90"]) * frac})
OUT["P_scores"] = scores
for metric in ("cases", "deaths"):
    full_s = [s for s in scores if s["metric"] == metric and s["full"]]
    lr = [math.log(s["ratio"]) for s in full_s]
    OUT[f"P_pooled_{metric}"] = {"n": len(full_s), "mean_log_ratio": round(float(np.mean(lr)), 4),
                                 "sd_log_ratio": round(float(np.std(lr, ddof=1)), 4),
                                 "cov50": round(float(np.mean([s["in50"] for s in full_s])), 4),
                                 "cov90": round(float(np.mean([s["in90"] for s in full_s])), 4)}
    h1 = [s for s in full_s if s["h"] == "+1"]
    OUT[f"P_h1_{metric}"] = {"n": len(h1), "ratios": [s["ratio"] for s in h1][-8:],
                             "mean_log": round(float(np.mean([math.log(s['ratio']) for s in h1])), 4)}

(REPO / "reasoning/code/numbers_evidence_2026-12-01.json").write_text(json.dumps(OUT, indent=1))
print(json.dumps(OUT, indent=1))
