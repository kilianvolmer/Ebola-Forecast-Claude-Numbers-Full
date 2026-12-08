#!/usr/bin/env python3.13
"""EVIDENCE pass for the DRC reported-confirmed numbers forecast, round 2026-12-08.

Reads ONLY data/processed/DRC_numerical_data_daily.csv (the reference series) and the prior
rounds' shipped CSVs under forecasts/numbers/.  Produces numbers_evidence_2026-12-08.json.

Forecasts REPORTED CONFIRMED counts only.  Nothing clinical, laboratory or operational is
read, derived or stored anywhere in this file.

PARTS
  A  trailing-window mean daily rates (cases, deaths)
  B  weekly grids: Sunday-aligned (the horizon grid) and anchor-aligned (Saturday)
  C  deaths/cases ratio by trailing window, by weekly grid, by 14-day block
  D  weekday relatives and their sampling error
  E  interval-censored quasi-Poisson growth fits + dispersion phi
  F  NegBin day-scale dispersion k for cases and deaths
  G  bulk-dump scan
  H  reporting-gap census (blank days, Sundays, deaths-only / cases-only blanks)
  J  daily relatives (increment / own trailing 7-day mean), last 10 days
  K  leave-one-day-out jackknife on the weighted growth fit
  L  step test: last 12 days vs the 14 before, Poisson and over-dispersed z
  M  lag-1 autocorrelation of weekly log changes and of daily increments
  N  isolation column
  P  scoring of every prior shipped round
  Q  DEATHS-SPECIFIC: is the recent death surge a level shift, a catch-up, or noise?
"""
import csv, json, math, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
CUTOFF = dt.date(2026, 12, 8)
ANCHOR = dt.date(2026, 12, 5)

def load():
    cases, deaths, rec, iso = {}, {}, {}, {}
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
            if r["national_cumulative_recovered_cases"].strip():
                rec[d] = int(r["national_cumulative_recovered_cases"])
            if r["national_suspected_cases_in_isolation"].strip():
                iso[d] = int(r["national_suspected_cases_in_isolation"])
    return cases, deaths, rec, iso

cases, deaths, rec, iso = load()
OUT = {}
OUT["meta"] = dict(
    cutoff=str(CUTOFF), anchor=str(ANCHOR), anchor_dow=ANCHOR.strftime("%A"),
    n_rows_cases=len(cases), n_rows_deaths=len(deaths),
    first=str(min(cases)), last_cases=str(max(cases)), last_deaths=str(max(deaths)),
    anchor_cases=cases[ANCHOR], anchor_deaths=deaths[ANCHOR],
)

def wrate(series, anchor, W):
    his = [d for d in series if d <= anchor]
    los = [d for d in series if d <= anchor - dt.timedelta(days=W)]
    if not his or not los:
        return None
    hi, lo = max(his), max(los)
    span = (hi - lo).days
    return (series[hi] - series[lo]) / span if span > 0 else None

# ---- PART A -------------------------------------------------------------------------------
Ws = [5, 6, 7, 8, 9, 10, 12, 14, 18, 21, 24, 28, 35, 42, 56, 84]
OUT["A_rates"] = {
    "cases": {W: round(wrate(cases, ANCHOR, W), 4) for W in Ws},
    "deaths": {W: round(wrate(deaths, ANCHOR, W), 4) for W in Ws},
}

# ---- PART B -------------------------------------------------------------------------------
def weekly_grid(series, end, n=16):
    """Weekly increments on the grid ending at `end`, newest first."""
    out = []
    for k in range(n):
        hi = end - dt.timedelta(days=7 * k)
        lo = hi - dt.timedelta(days=7)
        if lo < min(series):
            break
        h = max(d for d in series if d <= hi)
        l = max(d for d in series if d <= lo)
        if (h - l).days == 0:
            break
        out.append({"end": str(hi), "span": (h - l).days, "inc": series[h] - series[l],
                    "per_day": round((series[h] - series[l]) / (h - l).days, 3)})
    return out

SUN = dt.date(2026, 11, 29)      # last Sunday in the series
OUT["B_weekly_sunday"] = {"cases": weekly_grid(cases, SUN), "deaths": weekly_grid(deaths, SUN)}
OUT["B_weekly_anchor_sat"] = {"cases": weekly_grid(cases, ANCHOR), "deaths": weekly_grid(deaths, ANCHOR)}
# the partial Sunday week now in progress: 11-29 -> 12-05 is 6 of 7 days
OUT["B_partial_week"] = {
    "from": "2026-11-29", "to": "2026-12-05", "days": 6,
    "cases": cases[ANCHOR] - cases[SUN], "deaths": deaths[ANCHOR] - deaths[SUN],
    "cases_per_day": round((cases[ANCHOR] - cases[SUN]) / 6, 4),
    "deaths_per_day": round((deaths[ANCHOR] - deaths[SUN]) / 6, 4),
}

# ---- PART C -------------------------------------------------------------------------------
OUT["C_rho_window"] = {W: round(wrate(deaths, ANCHOR, W) / wrate(cases, ANCHOR, W), 4)
                       for W in Ws if wrate(cases, ANCHOR, W)}
wc = OUT["B_weekly_anchor_sat"]["cases"]; wd = OUT["B_weekly_anchor_sat"]["deaths"]
OUT["C_rho_weekly_sat"] = [{"end": a["end"], "rho": round(b["inc"] / a["inc"], 4)}
                           for a, b in zip(wc, wd) if a["inc"] > 0]
wc2 = OUT["B_weekly_sunday"]["cases"]; wd2 = OUT["B_weekly_sunday"]["deaths"]
OUT["C_rho_weekly_sun"] = [{"end": a["end"], "rho": round(b["inc"] / a["inc"], 4)}
                           for a, b in zip(wc2, wd2) if a["inc"] > 0]
blocks = []
for k in range(7):
    hi = ANCHOR - dt.timedelta(days=14 * k)
    lo = hi - dt.timedelta(days=14)
    if lo < min(cases):
        break
    h = max(d for d in cases if d <= hi); l = max(d for d in cases if d <= lo)
    hd = max(d for d in deaths if d <= hi); ld = max(d for d in deaths if d <= lo)
    nc = cases[h] - cases[l]; nd = deaths[hd] - deaths[ld]
    nr = (rec.get(h, 0) - rec.get(l, 0)) if (h in rec and l in rec) else None
    blocks.append({"end": str(hi), "cases": nc, "deaths": nd, "recovered": nr,
                   "rho": round(nd / nc, 4) if nc else None,
                   "rec_share": round(nr / nc, 4) if (nr is not None and nc) else None})
OUT["C_blocks14"] = blocks
OUT["C_cumulative_cfr"] = round(deaths[ANCHOR] / cases[ANCHOR], 4)

# ---- PART D -------------------------------------------------------------------------------
def weekday_rel(series, anchor, days=56):
    ds = sorted(d for d in series if anchor - dt.timedelta(days=days) <= d <= anchor)
    buckets = {i: [] for i in range(7)}
    for a, b in zip(ds, ds[1:]):
        if (b - a).days == 1:
            buckets[b.weekday()].append(series[b] - series[a])
    allv = [x for v in buckets.values() for x in v]
    g = float(np.mean(allv)); sd = float(np.std(allv, ddof=1))
    rel = {i: (float(np.mean(buckets[i])) / g if buckets[i] else 1.0) for i in range(7)}
    m = float(np.mean(list(rel.values())))
    rel = {i: v / m for i, v in rel.items()}
    n_per = float(np.mean([len(buckets[i]) for i in range(7)]))
    se = sd / g / math.sqrt(n_per)
    return ({dt.date(2026, 1, 5 + i).strftime("%a"): round(rel[i], 4) for i in range(7)},
            round(float(np.std(list(rel.values()), ddof=1)), 4), round(se, 4), n_per)
for nm, s in (("cases", cases), ("deaths", deaths)):
    r, sd, se, n = weekday_rel(s, ANCHOR)
    OUT.setdefault("D_weekday", {})[nm] = {"rel": r, "spread_sd": sd, "sampling_se": se, "n_per_cell": n}

# ---- PART E -------------------------------------------------------------------------------
def qp_growth(series, anchor, W, want_phi=False):
    ds = sorted(d for d in series if anchor - dt.timedelta(days=W) <= d <= anchor)
    iv = []
    for a, b in zip(ds, ds[1:]):
        n = (b - a).days
        iv.append(((b - anchor).days - (n - 1) / 2.0, n, series[b] - series[a]))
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
OUT["E_growth"] = {}
for nm, s in (("cases", cases), ("deaths", deaths)):
    d = {}
    for W in GW:
        r, phi = qp_growth(s, ANCHOR, W, want_phi=True)
        d[W] = {"r_per_day": round(r, 6) if r is not None else None,
                "weekly_factor": round(math.exp(7 * r), 4) if r is not None else None,
                "phi": round(phi, 3) if phi is not None else None}
    OUT["E_growth"][nm] = d
GWTS = {10: 0.10, 14: 0.15, 21: 0.20, 28: 0.25, 42: 0.15, 56: 0.15}
for nm in ("cases", "deaths"):
    num = den = 0.0
    for W, w in GWTS.items():
        r = OUT["E_growth"][nm][W]["r_per_day"]
        if r is not None:
            num += w * r; den += w
    OUT["E_growth"][nm]["weighted_r_fit"] = round(num / den, 6)
    OUT["E_growth"][nm]["fit_sd"] = round(float(np.std(
        [OUT["E_growth"][nm][W]["r_per_day"] for W in GW], ddof=1)), 6)

# ---- PART F -------------------------------------------------------------------------------
def negbin_k(series, anchor, days):
    ds = sorted(d for d in series if anchor - dt.timedelta(days=days) <= d <= anchor)
    inc = [(series[b] - series[a]) / (b - a).days for a, b in zip(ds, ds[1:]) if (b - a).days == 1]
    if len(inc) < 6:
        return None
    m = float(np.mean(inc)); v = float(np.var(inc, ddof=1))
    return round(m * m / max(v - m, 1e-6), 2) if v > m else None
OUT["F_negbin_k"] = {nm: {d: negbin_k(s, ANCHOR, d) for d in (14, 21, 28, 35, 56, 84)}
                     for nm, s in (("cases", cases), ("deaths", deaths))}

# ---- PART G -------------------------------------------------------------------------------
dumps = []
ds = sorted(cases)
for i, d in enumerate(ds):
    if i < 8:
        continue
    prev = ds[i - 1]
    if (d - prev).days != 1:
        continue
    inc = cases[d] - cases[prev]
    base = (cases[prev] - cases[ds[i - 8]]) / max((prev - ds[i - 8]).days, 1)
    if base > 0 and inc > 3.0 * base:
        dumps.append({"date": str(d), "inc": inc, "base_per_day": round(base, 2),
                      "ratio": round(inc / base, 2)})
OUT["G_dumps"] = dumps
OUT["G_days_since_last_dump"] = (ANCHOR - dt.date.fromisoformat(dumps[-1]["date"])).days if dumps else None

# ---- PART H -------------------------------------------------------------------------------
start = min(cases)
alld = [start + dt.timedelta(days=i) for i in range((ANCHOR - start).days + 1)]
blank = [d for d in alld if d not in cases and d not in deaths]
OUT["H_gaps"] = {
    "span_days": len(alld), "blank_days": len(blank), "blank_frac": round(len(blank) / len(alld), 4),
    "blank_list_last60": [str(d) for d in blank if d >= ANCHOR - dt.timedelta(days=60)],
    "deaths_only_blank": len([d for d in alld if d in cases and d not in deaths]),
    "cases_only_blank": len([d for d in alld if d in deaths and d not in cases]),
    "sundays_total": len([d for d in alld if d.weekday() == 6]),
    "sundays_reported": len([d for d in alld if d.weekday() == 6 and d in cases]),
    "sundays_last12_reported": len([d for d in alld if d.weekday() == 6 and d in cases
                                    and d >= ANCHOR - dt.timedelta(days=84)]),
}

# ---- PART J -------------------------------------------------------------------------------
def rels(series, anchor, n=12):
    out = []
    ds = sorted(series)
    for d in ds[-n:]:
        prev = max(x for x in ds if x < d)
        inc = (series[d] - series[prev]) / (d - prev).days
        lo = max(x for x in ds if x <= prev - dt.timedelta(days=7))
        base = (series[prev] - series[lo]) / (prev - lo).days
        out.append({"date": str(d), "dow": d.strftime("%a"), "inc": series[d] - series[prev],
                    "base7": round(base, 3), "rel": round(inc / base, 4)})
    return out
OUT["J_daily_rel"] = {"cases": rels(cases, ANCHOR), "deaths": rels(deaths, ANCHOR)}
def all_rels(series):
    ds = sorted(series); out = []
    for d in ds:
        pr = [x for x in ds if x < d]
        if not pr:
            continue
        prev = max(pr)
        lo_c = [x for x in ds if x <= prev - dt.timedelta(days=7)]
        if not lo_c:
            continue
        lo = max(lo_c)
        base = (series[prev] - series[lo]) / (prev - lo).days
        if base <= 0:
            continue
        out.append(((series[d] - series[prev]) / (d - prev).days / base, d))
    return out
ar = all_rels(cases)
vals = [v for v, _ in ar]
OUT["J_all_rel_cases"] = {"n": len(vals), "mean": round(float(np.mean(vals)), 4),
                          "sd": round(float(np.std(vals, ddof=1)), 4)}
sat = [v for v, d in ar if d.weekday() == 5]
OUT["J_saturdays"] = {"n": len(sat), "mean": round(float(np.mean(sat)), 4),
                      "sd": round(float(np.std(sat, ddof=1)), 4),
                      "anchor_rel": OUT["J_daily_rel"]["cases"][-1]["rel"],
                      "frac_below_anchor": round(float(np.mean(
                          [v < OUT["J_daily_rel"]["cases"][-1]["rel"] for v in sat])), 4)}
ard = all_rels(deaths)
dvals = [v for v, _ in ard]
OUT["J_all_rel_deaths"] = {"n": len(dvals), "mean": round(float(np.mean(dvals)), 4),
                           "sd": round(float(np.std(dvals, ddof=1)), 4)}

# ---- PART K -------------------------------------------------------------------------------
def weighted_fit(series, anchor, drop=None):
    s = {k: v for k, v in series.items() if k != drop} if drop else series
    num = den = 0.0
    for W, w in GWTS.items():
        r = qp_growth(s, anchor, W)
        if r is not None:
            num += w * r; den += w
    return num / den if den else None
base_fit = weighted_fit(cases, ANCHOR)
jack = []
for d in sorted(cases)[-30:]:
    if d == min(cases):
        continue
    f = weighted_fit(cases, ANCHOR, drop=d)
    if f is not None:
        jack.append({"drop": str(d), "r_fit": round(f, 6), "delta": round(f - base_fit, 6)})
jack.sort(key=lambda x: -abs(x["delta"]))
OUT["K_jackknife"] = {"base_r_fit": round(base_fit, 6), "top5": jack[:5]}
base_fit_d = weighted_fit(deaths, ANCHOR)
jd = []
for d in sorted(deaths)[-30:]:
    f = weighted_fit(deaths, ANCHOR, drop=d)
    if f is not None:
        jd.append({"drop": str(d), "r_fit": round(f, 6), "delta": round(f - base_fit_d, 6)})
jd.sort(key=lambda x: -abs(x["delta"]))
OUT["K_jackknife_deaths"] = {"base_r_fit": round(base_fit_d, 6), "top5": jd[:5]}

# ---- PART L -------------------------------------------------------------------------------
def step_test(series, anchor, n1=12, n2=14):
    hi = anchor; mid = anchor - dt.timedelta(days=n1); lo = mid - dt.timedelta(days=n2)
    h = max(d for d in series if d <= hi); m = max(d for d in series if d <= mid)
    l = max(d for d in series if d <= lo)
    a = (series[h] - series[m]) / (h - m).days
    b = (series[m] - series[l]) / (m - l).days
    y1 = series[h] - series[m]
    z = (a - b) / math.sqrt(max(a, 1e-9) / (h - m).days + max(b, 1e-9) / (m - l).days)
    return {"recent_per_day": round(a, 3), "prior_per_day": round(b, 3),
            "ratio": round(a / b, 4), "z_poisson": round(z, 3), "n_recent": y1}
OUT["L_step"] = {"cases": step_test(cases, ANCHOR), "deaths": step_test(deaths, ANCHOR)}
for nm in ("cases", "deaths"):
    phi = OUT["E_growth"][nm][28]["phi"] or 1.0
    OUT["L_step"][nm]["z_overdispersed"] = round(OUT["L_step"][nm]["z_poisson"] / math.sqrt(phi), 3)

# ---- PART M -------------------------------------------------------------------------------
def lag1_weekly(grid):
    v = [g["inc"] for g in grid][::-1]
    lg = np.diff(np.log(v))
    if len(lg) < 4:
        return None
    return round(float(np.corrcoef(lg[:-1], lg[1:])[0, 1]), 4)
OUT["M_autocorr"] = {
    "weekly_sun_cases_all": lag1_weekly(weekly_grid(cases, SUN, 30)),
    "weekly_sun_deaths_all": lag1_weekly(weekly_grid(deaths, SUN, 30)),
    "weekly_sun_cases_16": lag1_weekly(weekly_grid(cases, SUN, 16)),
    "weekly_sun_deaths_16": lag1_weekly(weekly_grid(deaths, SUN, 16)),
}
def lag1_daily(series, anchor, days):
    ds = sorted(d for d in series if anchor - dt.timedelta(days=days) <= d <= anchor)
    inc = [series[b] - series[a] for a, b in zip(ds, ds[1:]) if (b - a).days == 1]
    return round(float(np.corrcoef(inc[:-1], inc[1:])[0, 1]), 4) if len(inc) > 6 else None
OUT["M_daily_autocorr"] = {nm: {d: lag1_daily(s, ANCHOR, d) for d in (28, 56, 84)}
                           for nm, s in (("cases", cases), ("deaths", deaths))}

# ---- PART N -------------------------------------------------------------------------------
OUT["N_isolation_last21"] = [{"date": str(d), "iso": iso[d]}
                             for d in sorted(iso) if d >= ANCHOR - dt.timedelta(days=21)]

# ---- PART P: score every prior shipped round ----------------------------------------------
def cum_at(series, d):
    ds = [x for x in series if x <= d]
    return series[max(ds)] if ds else None
def observed_inc(series, start_excl, end_incl):
    """Increment over (start_excl, end_incl]; returns (value, days_observed, days_wanted)."""
    a = cum_at(series, start_excl); 
    last = max(series)
    eff = min(end_incl, last)
    b = cum_at(series, eff)
    if a is None or b is None:
        return None
    return (b - a, (eff - start_excl).days, (end_incl - start_excl).days)

rows_by_round = {}
for p in sorted((REPO / "forecasts/numbers").glob("*_full.csv")):
    with p.open() as fh:
        for r in csv.DictReader(fh):
            rows_by_round.setdefault(r["forecast_date"], []).append(r)
scored = []
for fd, rows in sorted(rows_by_round.items()):
    anchor_d = dt.date.fromisoformat(rows[0]["anchor_date"])
    prev_h = anchor_d
    hdates = {}
    for r in rows:
        if r["type"] != "new" or r["metric"] != "cases":
            continue
        hdates[r["horizon"]] = dt.date.fromisoformat(r["horizon_date"])
    for r in rows:
        if r["type"] != "new":
            continue
        h = r["horizon"]; hd = dt.date.fromisoformat(r["horizon_date"])
        start = anchor_d if h == "+1" else hd - dt.timedelta(days=7)
        s = cases if r["metric"] == "cases" else deaths
        got = observed_inc(s, start, hd)
        if got is None:
            continue
        obs, dobs, dwant = got
        if dobs <= 0:
            continue
        med = float(r["median"])
        pro = obs * dwant / dobs
        names19 = ("lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20",
                   "lo10","median","hi10","hi20","hi30","hi40","hi50",
                   "hi60","hi70","hi80","hi90")
        if all(k in r for k in names19):
            ladder = [float(r[k]) for k in names19]
            qs = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]
        else:                                   # the 5-column schema of the Jul-Sep rounds
            ladder = [float(r[k]) for k in ("lo90","lo50","median","hi50","hi90")]
            qs = [5,25,50,75,95]
        pct = float(np.interp(pro, ladder, qs))
        scored.append({"forecast_date": fd, "metric": r["metric"], "horizon": h,
                       "complete": dobs == dwant,
                       "obs": obs, "obs_days": dobs, "want_days": dwant,
                       "prorated": round(pro, 1), "median": med,
                       "ratio": round(pro / med, 4) if med else None,
                       "pct": round(pct, 1),
                       "in50": ladder[qs.index(25)] <= pro <= ladder[qs.index(75)],
                       "in90": ladder[0] <= pro <= ladder[-1]})
OUT["P_scored"] = scored
for nm in ("cases", "deaths"):
    sub = [s for s in scored if s["metric"] == nm and s["complete"] and s["ratio"]]
    lg = [math.log(s["ratio"]) for s in sub]
    OUT.setdefault("P_summary", {})[nm] = {
        "n": len(sub), "mean_log": round(float(np.mean(lg)), 4),
        "sd_log": round(float(np.std(lg, ddof=1)), 4),
        "cov50": round(float(np.mean([s["in50"] for s in sub])), 4),
        "cov90": round(float(np.mean([s["in90"] for s in sub])), 4)}
    s1 = [s for s in scored if s["metric"] == nm and s["horizon"] == "+1" and s["complete"] and s["ratio"]]
    OUT["P_summary"][nm + "_h1_ratios"] = [(s["forecast_date"], s["ratio"]) for s in s1]

# ---- PART Q: the deaths question -----------------------------------------------------------
# Q1 daily death increments, last 28 days, with the matching case increments
ds = sorted(deaths)
q1 = []
for a, b in zip(ds, ds[1:]):
    if b < ANCHOR - dt.timedelta(days=35):
        continue
    nd = deaths[b] - deaths[a]; nc = cases[b] - cases[a]
    q1.append({"date": str(b), "dow": b.strftime("%a"), "span": (b - a).days,
               "d": nd, "c": nc, "rho_day": round(nd / nc, 3) if nc else None})
OUT["Q1_daily"] = q1
# Q2 rolling 7-day rho, last 35 days
q2 = []
for k in range(0, 36):
    e = ANCHOR - dt.timedelta(days=k)
    rc = wrate(cases, e, 7); rd = wrate(deaths, e, 7)
    if rc:
        q2.append({"end": str(e), "rho7": round(rd / rc, 4)})
OUT["Q2_rolling_rho7"] = q2[::-1]
# Q3 log(weekly rho) on week index, several window lengths, Sunday grid
rr = [(i, r["rho"]) for i, r in enumerate(OUT["C_rho_weekly_sun"])]   # i=0 newest
q3 = {}
for n in (4, 6, 8, 10, 12, 14):
    sub = rr[:n]
    if len(sub) < n:
        continue
    x = np.array([-i for i, _ in sub], dtype=float)   # increasing in time
    y = np.log([v for _, v in sub])
    A = np.vstack([np.ones_like(x), x]).T
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    resid = y - A @ beta
    s2 = float(resid @ resid) / max(len(x) - 2, 1)
    se = math.sqrt(s2 * float(np.linalg.inv(A.T @ A)[1, 1]))
    q3[n] = {"slope_per_week": round(float(beta[1]), 5), "se": round(se, 5),
             "t": round(float(beta[1]) / se, 3) if se > 0 else None}
OUT["Q3_rho_trend_sun"] = q3
# Q4 the same on the Saturday (anchor) grid
rr2 = [(i, r["rho"]) for i, r in enumerate(OUT["C_rho_weekly_sat"])]
q4 = {}
for n in (4, 6, 8, 10, 12, 14):
    sub = rr2[:n]
    if len(sub) < n:
        continue
    x = np.array([-i for i, _ in sub], dtype=float)
    y = np.log([v for _, v in sub])
    A = np.vstack([np.ones_like(x), x]).T
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    resid = y - A @ beta
    s2 = float(resid @ resid) / max(len(x) - 2, 1)
    se = math.sqrt(s2 * float(np.linalg.inv(A.T @ A)[1, 1]))
    q4[n] = {"slope_per_week": round(float(beta[1]), 5), "se": round(se, 5),
             "t": round(float(beta[1]) / se, 3) if se > 0 else None}
OUT["Q4_rho_trend_sat"] = q4
# Q5 how unusual is the last 7-day rho against the record of 7-day rhos?
hist = []
for k in range(0, 150):
    e = ANCHOR - dt.timedelta(days=k)
    if e - dt.timedelta(days=7) < min(cases):
        break
    rc = wrate(cases, e, 7); rd = wrate(deaths, e, 7)
    if rc:
        hist.append(rd / rc)
cur = OUT["C_rho_window"][7]
OUT["Q5_rho7_record"] = {"n": len(hist), "mean": round(float(np.mean(hist)), 4),
                         "sd": round(float(np.std(hist, ddof=1)), 4),
                         "current": cur,
                         "pct_below_current": round(float(np.mean([h < cur for h in hist])), 4),
                         "max": round(max(hist), 4), "min": round(min(hist), 4)}
# Q6 unresolved pool (cases - deaths - recovered)
pool = []
for d in sorted(set(cases) & set(deaths) & set(rec)):
    if d < ANCHOR - dt.timedelta(days=42):
        continue
    pool.append({"date": str(d), "pool": cases[d] - deaths[d] - rec[d]})
OUT["Q6_pool"] = pool

p = REPO / "reasoning/code/numbers_evidence_2026-12-08.json"
p.write_text(json.dumps(OUT, indent=1))
print("wrote", p)
