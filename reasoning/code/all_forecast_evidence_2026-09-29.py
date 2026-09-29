#!/usr/bin/env python3
"""
Evidence / diagnostics pass for the combined DRC BDBV-2026 forecast set, forecast_date 2026-09-29.

Reads ONLY in-repo current-outbreak data:
  data/processed/DRC_numerical_data_daily.csv
  data/processed/DRC_numerical_data_daily_metadata.json
  data/processed/uganda/*.csv|json
  forecasts/all/*/2026-09-22_full.csv   (prior, for scoring only)

Writes: reasoning/code/_evidence_2026-09-29.json   (consumed by all_forecast_full_2026-09-29.py)

No web figure is used here. Provincial splits and qualitative context used by the forecast
script are declared there as named, cited parameters.
"""
import csv, json, datetime as dt, math, os, statistics
from collections import defaultdict

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
OUT  = os.path.join(ROOT, "reasoning", "code", "_evidence_2026-09-29.json")

FORECAST_DATE = dt.date(2026, 9, 29)          # runtime contract
CUTOFF        = "2026-09-29T01:00Z"           # runtime contract

# ---------------------------------------------------------------- load series
def load_drc():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))))
    C, D, ISO, REC = {}, {}, {}, {}
    for r in rows:
        d = dt.date.fromisoformat(r["date"])
        def gi(k):
            v = r[k].strip()
            return int(v) if v else None
        c, de = gi("national_cumulative_confirmed_cases"), gi("national_cumulative_confirmed_deaths")
        iso, rec = gi("national_suspected_cases_in_isolation"), gi("national_cumulative_recovered_cases")
        if c   is not None: C[d]   = c
        if de  is not None: D[d]   = de
        if iso is not None: ISO[d] = iso
        if rec is not None: REC[d] = rec
    return C, D, ISO, REC

def interp(M):
    """Linear interpolation of a cumulative series onto every calendar day it spans."""
    ds = sorted(M); out = {}
    for i in range(len(ds) - 1):
        a, b = ds[i], ds[i + 1]; gap = (b - a).days
        for k in range(gap):
            out[a + dt.timedelta(days=k)] = M[a] + (M[b] - M[a]) * k / gap
    out[ds[-1]] = M[ds[-1]]
    return out

C, D, ISO, REC = load_drc()
Ci, Di = interp(C), interp(D)

# ---------------------------------------------------------------- shared frame
anchor_date = max(d for d in set(C) | set(D) if d <= FORECAST_DATE)
assert anchor_date == dt.date(2026, 9, 26), anchor_date
anchor_cases, anchor_deaths = C[anchor_date], D[anchor_date]

def sundays_after(d, n):
    out, x = [], d + dt.timedelta(days=1)
    while len(out) < n:
        if x.weekday() == 6: out.append(x)
        x += dt.timedelta(days=1)
    return out
horizon_dates = sundays_after(FORECAST_DATE, 4)
days_from_anchor = [(h - anchor_date).days for h in horizon_dates]
current_week_ending = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert current_week_ending.weekday() == 6

# ---------------------------------------------------------------- monotonicity / data screen
viol = [(str(a), str(b)) for a, b in zip(sorted(C), sorted(C)[1:]) if C[b] < C[a]]
viol_d = [(str(a), str(b)) for a, b in zip(sorted(D), sorted(D)[1:]) if D[b] < D[a]]

# large single-day jumps (backlog releases)
jumps = []
ds = sorted(C)
for i in range(1, len(ds)):
    gap = (ds[i] - ds[i - 1]).days
    inc = (C[ds[i]] - C[ds[i - 1]]) / gap
    if inc > 150: jumps.append({"date": str(ds[i]), "per_day": round(inc, 1), "gap_days": gap})

# ---------------------------------------------------------------- weekly (Sunday) aggregation
def weekly(series_i, end, n_back):
    out = []
    we = end
    for _ in range(n_back):
        a = we - dt.timedelta(days=7)
        if a in series_i and we in series_i:
            out.append((str(we), series_i[we] - series_i[a]))
        we -= dt.timedelta(days=7)
    return list(reversed(out))

wk_cases  = weekly(Ci, dt.date(2026, 9, 20), 14)
wk_deaths = weekly(Di, dt.date(2026, 9, 20), 14)

# trailing 7-day totals ending at the anchor  ==  the "current level" L0
L0_cases  = Ci[anchor_date] - Ci[anchor_date - dt.timedelta(days=7)]
L0_deaths = Di[anchor_date] - Di[anchor_date - dt.timedelta(days=7)]
P0_cases  = Ci[anchor_date - dt.timedelta(days=7)] - Ci[anchor_date - dt.timedelta(days=14)]
P0_deaths = Di[anchor_date - dt.timedelta(days=7)] - Di[anchor_date - dt.timedelta(days=14)]

# ---------------------------------------------------------------- growth estimation
def loglin_weekly_growth(series_i, end, window_days):
    """OLS slope of log(rolling-7 total) over `window_days`, expressed as a weekly factor."""
    xs, ys = [], []
    for k in range(window_days + 1):
        d = end - dt.timedelta(days=k)
        r7 = series_i[d] - series_i[d - dt.timedelta(days=7)]
        if r7 > 0:
            xs.append(-k); ys.append(math.log(r7))
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return math.exp(b * 7), b          # weekly factor, daily log-growth

g_c14, r_c14 = loglin_weekly_growth(Ci, anchor_date, 14)
g_c21, r_c21 = loglin_weekly_growth(Ci, anchor_date, 21)
g_c10, r_c10 = loglin_weekly_growth(Ci, anchor_date, 10)
g_d14, r_d14 = loglin_weekly_growth(Di, anchor_date, 14)
g_d21, r_d21 = loglin_weekly_growth(Di, anchor_date, 21)
g_d10, r_d10 = loglin_weekly_growth(Di, anchor_date, 10)
ratio_c7 = L0_cases / P0_cases
ratio_d7 = L0_deaths / P0_deaths

# adopted current-regime estimates: equal-weight ensemble of the 10d/14d/21d log-linear fits
# and the plain 7-day-on-7-day ratio (the four reactive estimators; RAPIDD lesson: short,
# recent, few-parameter reactive estimators, ensembled).
ghat_cases  = math.exp(statistics.mean([math.log(x) for x in (g_c10, g_c14, g_c21, ratio_c7)]))
ghat_deaths = math.exp(statistics.mean([math.log(x) for x in (g_d10, g_d14, g_d21, ratio_d7)]))

# Wallinga-Lipsitch Rt proxy, gamma generation interval mean 15.4 d sd 9.3 d (Lancet ID 2024)
GI_MEAN, GI_SD = 15.4, 9.3
gi_a = (GI_MEAN / GI_SD) ** 2
gi_b = gi_a / GI_MEAN
def rt_proxy(weekly_factor):
    r = math.log(weekly_factor) / 7.0
    base = 1.0 + r / gi_b
    return base ** gi_a if base > 0 else 0.0
rt_cases, rt_deaths = rt_proxy(ghat_cases), rt_proxy(ghat_deaths)
halving_cases  = math.log(2) / (-math.log(ghat_cases) / 7)
halving_deaths = math.log(2) / (-math.log(ghat_deaths) / 7)

# ---------------------------------------------------------------- day-of-week profile
dc = {}; dd = {}
ds = sorted(Ci)
for i in range(1, len(ds)):
    dc[ds[i]] = Ci[ds[i]] - Ci[ds[i - 1]]
ds = sorted(Di)
for i in range(1, len(ds)):
    dd[ds[i]] = Di[ds[i]] - Di[ds[i - 1]]
def dow_profile(dmap, n_days=56):
    b = defaultdict(list)
    for d, v in dmap.items():
        if anchor_date - dt.timedelta(days=n_days) < d <= anchor_date:
            b[d.weekday()].append(v)
    mean_all = statistics.mean([v for vs in b.values() for v in vs])
    return {k: statistics.mean(b[k]) / mean_all for k in range(7)}   # 0=Mon .. 6=Sun
dow_cases, dow_deaths = dow_profile(dc), dow_profile(dd)

# ---------------------------------------------------------------- death / case coupling
# reported confirmed deaths in week t vs a two-week case kernel  phi * (w0*C_t + w1*C_{t-1})
def phi_fit(w0):
    num, res = [], []
    for i in range(1, len(wk_cases)):
        c_t, c_p = wk_cases[i][1], wk_cases[i - 1][1]
        d_t = wk_deaths[i][1]
        base = w0 * c_t + (1 - w0) * c_p
        res.append(d_t / base)
    return statistics.mean(res), statistics.stdev(res), res
best = min(((abs(phi_fit(w)[1] / phi_fit(w)[0]), w) for w in [0.4, 0.5, 0.55, 0.6, 0.65, 0.7, 0.8, 1.0]))
W0_KERNEL = best[1]
phi_mean, phi_sd, phi_series = phi_fit(W0_KERNEL)
phi_cv = phi_sd / phi_mean

# reported CFR diagnostics
cfr_cum = anchor_deaths / anchor_cases
last_rec_date = max(REC)
cfr_resolved = D[last_rec_date] / (D[last_rec_date] + REC[last_rec_date]) if last_rec_date in D else None
if cfr_resolved is None:
    nearest = max(d for d in D if d <= last_rec_date)
    cfr_resolved = D[nearest] / (D[nearest] + REC[last_rec_date])
outcome_unresolved = anchor_cases - anchor_deaths - REC[last_rec_date]

# ---------------------------------------------------------------- overdispersion of weekly counts
# residual CV of weekly totals around a local log-linear trend (last 8 weeks)
def resid_cv(wk):
    ys = [math.log(v) for _, v in wk[-8:]]
    xs = list(range(len(ys)))
    mx, my = statistics.mean(xs), statistics.mean(ys)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    a = my - b * mx
    r = [y - (a + b * x) for x, y in zip(xs, ys)]
    return statistics.stdev(r)
cv_wk_cases, cv_wk_deaths = resid_cv(wk_cases), resid_cv(wk_deaths)

# ---------------------------------------------------------------- isolation-series integrity screen
meta = json.load(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily_metadata.json")))
gh_latest = {k: (v.get("latest_date"), v.get("latest_value")) for k, v in meta["github"]["files"].items()}
grid_dates = sorted({g["date"] for g in meta["insp_gap_fallbacks"]} | {meta["insp_fallback"]["date"]})
grid_recent = [g for g in meta["insp_gap_fallbacks"] if g["date"] >= "2026-09-22"]
# the 09-23..09-25 grid rows report 'recovered' = 70/56/43, which equal EXACTLY that day's
# new confirmed cases -> the sitrep grid column mapping shifted; anything else pulled from the
# same rows (isolation 453/446/474) is therefore not comparable with earlier values.
grid_shift_evidence = []
for g in grid_recent:
    d = dt.date.fromisoformat(g["date"])
    rec = g["values"].get("national_cumulative_recovered_cases")
    if rec is not None and d in C and (d - dt.timedelta(days=1)) in C:
        grid_shift_evidence.append({
            "date": g["date"], "grid_recovered_value": rec,
            "same_day_new_confirmed_cases": C[d] - C[d - dt.timedelta(days=1)],
            "isolation_from_same_row": g["values"].get("national_suspected_cases_in_isolation")})

iso_recent = {str(d): v for d, v in sorted(ISO.items()) if d >= dt.date(2026, 9, 1)}

# ---------------------------------------------------------------- Uganda
ug_rows = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_cases.csv"))))
ug_last_case = max(dt.date.fromisoformat(r["date"]) for r in ug_rows if int(r["new_confirmed_cases"]) > 0)
ug_cum = int(ug_rows[-1]["cumulative_confirmed_cases"])
ug_series_end = dt.date.fromisoformat(ug_rows[-1]["date"])
ug_snap = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_numerical_values.csv"))))[-1]
ug_event_days = sorted(r["date"] for r in ug_rows if int(r["new_confirmed_cases"]) > 0)

# exportation-hazard exposure: DRC confirmed cases before / after Uganda's last importation
drc_at_ug_last = Ci[ug_last_case]
exposure_early = drc_at_ug_last - C[min(C)]
exposure_recent = anchor_cases - drc_at_ug_last

# ---------------------------------------------------------------- score the 2026-09-22 prior
prior_num = os.path.join(ROOT, "forecasts/all/numbers/2026-09-22_full.csv")
prior_score = None
if os.path.exists(prior_num):
    pr = [r for r in csv.DictReader(open(prior_num)) if r["country"] == "DRC" and r["type"] == "new"]
    p_anchor = dt.date.fromisoformat(pr[0]["anchor_date"])
    rows_out = []
    for r in pr:
        hd = dt.date.fromisoformat(r["horizon_date"])
        if hd > anchor_date:
            # partially observed: complete with the day-of-week-weighted recent daily mean
            obs_end = anchor_date
            dowp = dow_cases if r["metric"] == "cases" else dow_deaths
            S = Ci if r["metric"] == "cases" else Di
            base = (S[anchor_date] - S[anchor_date - dt.timedelta(days=7)]) / 7.0
            blk_start = p_anchor + dt.timedelta(days=1) if r["horizon"] == "+1" else hd - dt.timedelta(days=6)
            realised = (S[min(hd, obs_end)] - S[blk_start - dt.timedelta(days=1)]) if blk_start - dt.timedelta(days=1) in S else None
            extra = 0.0
            d = obs_end + dt.timedelta(days=1)
            while d <= hd:
                extra += base * dowp[d.weekday()]; d += dt.timedelta(days=1)
            if realised is not None:
                rows_out.append({"metric": r["metric"], "horizon": r["horizon"], "horizon_date": r["horizon_date"],
                                 "median": float(r["median"]), "lo50": float(r["lo50"]), "hi50": float(r["hi50"]),
                                 "lo90": float(r["lo90"]), "hi90": float(r["hi90"]),
                                 "observed_days": (min(hd, obs_end) - blk_start).days + 1,
                                 "projected_days": max(0, (hd - obs_end).days),
                                 "realised_est": round(realised + extra, 1),
                                 "ratio_median_over_realised": round(float(r["median"]) / (realised + extra), 4)})
    prior_score = rows_out

# ---------------------------------------------------------------- emit
ev = {
    "forecast_date": str(FORECAST_DATE),
    "information_cutoff": CUTOFF,
    "anchor_date": str(anchor_date),
    "anchor_cases": anchor_cases,
    "anchor_deaths": anchor_deaths,
    "horizon_dates": [str(h) for h in horizon_dates],
    "days_from_anchor": days_from_anchor,
    "current_week_ending": str(current_week_ending),
    "series_rows": len(C),
    "series_span": [str(min(C)), str(max(C))],
    "monotonicity_violations_cases": viol,
    "monotonicity_violations_deaths": viol_d,
    "large_daily_jumps_gt150": jumps,
    "weekly_cases_sunday": wk_cases,
    "weekly_deaths_sunday": wk_deaths,
    "L0_cases_7d_to_anchor": L0_cases,
    "L0_deaths_7d_to_anchor": L0_deaths,
    "prev7_cases": P0_cases, "prev7_deaths": P0_deaths,
    "growth": {
        "cases": {"ratio7": ratio_c7, "loglin10": g_c10, "loglin14": g_c14, "loglin21": g_c21,
                  "adopted_ghat": ghat_cases, "rt_proxy": rt_cases, "halving_days": halving_cases},
        "deaths": {"ratio7": ratio_d7, "loglin10": g_d10, "loglin14": g_d14, "loglin21": g_d21,
                   "adopted_ghat": ghat_deaths, "rt_proxy": rt_deaths, "halving_days": halving_deaths},
        "gi_mean": GI_MEAN, "gi_sd": GI_SD},
    "dow_cases": dow_cases, "dow_deaths": dow_deaths,
    "death_kernel_w0": W0_KERNEL, "phi_mean": phi_mean, "phi_sd": phi_sd, "phi_cv": phi_cv,
    "phi_weekly_series": phi_series,
    "cfr_cumulative_reported": cfr_cum,
    "cfr_resolved_outcome": cfr_resolved,
    "recovered_latest": {"date": str(last_rec_date), "value": REC[last_rec_date]},
    "outcome_unresolved_cases": outcome_unresolved,
    "weekly_resid_logsd_cases": cv_wk_cases, "weekly_resid_logsd_deaths": cv_wk_deaths,
    "github_latest_per_indicator": gh_latest,
    "insp_grid_dates": grid_dates,
    "grid_column_shift_evidence": grid_shift_evidence,
    "isolation_recent": iso_recent,
    "uganda": {"last_new_case": str(ug_last_case), "cumulative_cases": ug_cum,
               "series_end": str(ug_series_end), "event_days": ug_event_days,
               "deaths": ug_snap["cumulative_deaths"], "imported": ug_snap["imported_cases"],
               "local": ug_snap["local_cases"], "contacts_completed": ug_snap["contacts_completed_21_day_follow_up"],
               "active_contacts": ug_snap["active_contacts_under_follow_up"],
               "days_since_last_case": (FORECAST_DATE - ug_last_case).days},
    "export_exposure": {"drc_cases_at_uganda_last_case": drc_at_ug_last,
                        "exposure_early_cases": exposure_early,
                        "exposure_recent_zero_event_cases": exposure_recent,
                        "uganda_event_days_early": len(ug_event_days)},
    "prior_2026_09_22_score": prior_score,
}
json.dump(ev, open(OUT, "w"), indent=1, default=str)

# ---------------------------------------------------------------- console report
print(f"anchor {anchor_date}  cases {anchor_cases}  deaths {anchor_deaths}")
print(f"horizons {[str(h) for h in horizon_dates]}  days_from_anchor {days_from_anchor}")
print(f"current_week_ending {current_week_ending}")
print(f"L0 cases {L0_cases} (prev {P0_cases}, ratio {ratio_c7:.4f})   L0 deaths {L0_deaths} (prev {P0_deaths}, ratio {ratio_d7:.4f})")
print(f"cases  ghat={ghat_cases:.4f}  [r7 {ratio_c7:.4f} | 10d {g_c10:.4f} | 14d {g_c14:.4f} | 21d {g_c21:.4f}]  Rt~{rt_cases:.3f}  halving {halving_cases:.1f}d")
print(f"deaths ghat={ghat_deaths:.4f} [r7 {ratio_d7:.4f} | 10d {g_d10:.4f} | 14d {g_d14:.4f} | 21d {g_d21:.4f}]  Rt~{rt_deaths:.3f}  halving {halving_deaths:.1f}d")
print(f"death kernel w0={W0_KERNEL}  phi={phi_mean:.4f} (cv {phi_cv:.4f})  series {[round(x,4) for x in phi_series]}")
print(f"weekly resid log-sd: cases {cv_wk_cases:.4f}  deaths {cv_wk_deaths:.4f}")
print(f"CFR cum reported {cfr_cum:.4f}  resolved-outcome {cfr_resolved:.4f}  unresolved outcomes {outcome_unresolved}")
print("dow cases ", {k: round(v, 3) for k, v in dow_cases.items()})
print("dow deaths", {k: round(v, 3) for k, v in dow_deaths.items()})
print("monotonicity violations:", viol, viol_d)
print("large jumps:", jumps)
print("grid column-shift evidence:", json.dumps(grid_shift_evidence))
print("isolation recent:", iso_recent)
print("weekly cases :", wk_cases)
print("weekly deaths:", wk_deaths)
print("Uganda:", ev["uganda"])
print("export exposure:", ev["export_exposure"])
print("PRIOR 2026-09-22 SCORE:")
for r in (prior_score or []):
    print("  ", r)
print("wrote", OUT)
