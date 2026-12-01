#!/usr/bin/env python3.13
"""Round-specific diagnostics Q1-Q9 for the 2026-12-01 DRC numbers forecast.

Q1  revision/backfill audit vs the previous round's git-tracked series
Q2  is the deaths/cases ratio trending?  regression + moving-block bootstrap
Q3  how unusual is this week's move?
Q4  mean reversion of weekly log changes
Q5  the anchor day: is 2026-11-29 an outlier?
Q6  outcome balance over 14-day blocks
Q7  right-truncation / last-days-low test
Q8  isolation-pool leading-indicator regression
Q9  the plateau: trend over the last 5/8/12 anchor-grid weeks, with se

Writes reasoning/code/numbers_diag_2026-12-01.json
"""
import csv, math, json, subprocess, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
CUTOFF = dt.date(2026, 12, 1)
OUT = {}

def parse(text):
    cases, deaths, rec, iso = {}, {}, {}, {}
    for r in csv.DictReader(text.splitlines()):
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

cases, deaths, rec, iso = parse(SERIES.read_text())
anchor = max(max(cases), max(deaths))

# ---- Q1 revision audit: compare today's series with the version at the last round ------------
try:
    log = subprocess.run(["git", "log", "--format=%H %cI", "--", str(SERIES.relative_to(REPO))],
                         cwd=REPO, capture_output=True, text=True).stdout.strip().splitlines()
    OUT["Q1_series_commits"] = log[:6]
    prev_rev = None
    for line in log:
        h, iso_t = line.split()
        if dt.datetime.fromisoformat(iso_t).date() < dt.date(2026, 12, 1):
            prev_rev = h
            break
    revs = []
    if prev_rev:
        old = subprocess.run(["git", "show", f"{prev_rev}:data/processed/DRC_numerical_data_daily.csv"],
                             cwd=REPO, capture_output=True, text=True).stdout
        oc, od, _, _ = parse(old)
        for d in sorted(set(oc) & set(cases)):
            if oc[d] != cases[d] or od.get(d) != deaths.get(d):
                revs.append({"date": str(d), "old": [oc[d], od.get(d)], "new": [cases[d], deaths.get(d)]})
        OUT["Q1_prev_rev"] = prev_rev
        OUT["Q1_prev_last_date"] = str(max(oc))
        OUT["Q1_n_new_rows"] = len(set(cases) - set(oc))
    OUT["Q1_revisions"] = revs
    OUT["Q1_revision_count"] = len(revs)
except Exception as e:
    OUT["Q1_error"] = str(e)

# ---- helper: anchor-aligned weekly series ----------------------------------------------------
def weekly(series, a, n):
    out = []
    for k in range(n):
        hi, lo = a - dt.timedelta(days=7 * k), a - dt.timedelta(days=7 * (k + 1))
        his = [d for d in series if d <= hi]; los = [d for d in series if d <= lo]
        if not his or not los: break
        h, l = max(his), max(los)
        sp = (h - l).days
        if sp <= 0: break
        out.append((hi, (series[h] - series[l]) / sp * 7))
    return out  # newest first

wc = weekly(cases, anchor, 26)
wd = weekly(deaths, anchor, 26)

# ---- Q2 ratio trend --------------------------------------------------------------------------
rho_wk = [(a, d / c) for (a, c), (_, d) in zip(wc, wd) if c > 0]
OUT["Q2_rho_weekly"] = [{"week_end": str(a), "rho": round(r, 4)} for a, r in rho_wk[:16]]
OUT["Q2_slopes"] = {}
for n in (4, 6, 8, 10, 12, 14):
    sub = rho_wk[:n]
    if len(sub) < n: continue
    x = np.arange(n)[::-1].astype(float)   # week index, increasing with time
    y = np.log([r for _, r in sub])
    b, a0 = np.polyfit(x, y, 1)
    resid = y - (a0 + b * x)
    s = float(np.std(resid, ddof=2)) if n > 2 else float("nan")
    se = s / math.sqrt(float(np.sum((x - x.mean()) ** 2))) if n > 2 else float("nan")
    OUT["Q2_slopes"][n] = {"slope_per_week": round(float(b), 4), "se": round(se, 4),
                           "t": round(float(b) / se, 3) if se > 0 else None,
                           "resid_sd": round(s, 4)}
# moving-block bootstrap: is the last-4-week mean rho unusual under NO trend?
vals = np.array([r for _, r in rho_wk[:14]])
dm = vals - vals.mean()
rng = np.random.default_rng(7)
L, B = 3, 20000
obs4 = float(vals[:4].mean())
boot = np.empty(B)
for b_ in range(B):
    draw = []
    while len(draw) < 14:
        s0 = rng.integers(0, len(dm) - L + 1)
        draw.extend(dm[s0:s0 + L])
    boot[b_] = float(np.mean(np.array(draw[:4]) + vals.mean()))
OUT["Q2_bootstrap"] = {"obs_last4_mean": round(obs4, 4),
                       "pct_of_notrend_at_or_above": round(float((boot >= obs4).mean()), 4),
                       "percentile_of_obs": round(float((boot < obs4).mean()) * 100, 1)}

# ---- Q3 how unusual is this week's move? -----------------------------------------------------
lc = [math.log(wc[i][1] / wc[i + 1][1]) for i in range(len(wc) - 1)]
OUT["Q3"] = {"latest_logchange_cases": round(lc[0], 4),
             "record_sd": round(float(np.std(lc, ddof=1)), 4),
             "z": round(lc[0] / float(np.std(lc, ddof=1)), 3),
             "n_other_changes_further_from_zero": int(sum(1 for v in lc[1:] if abs(v) > abs(lc[0]))),
             "n_other": len(lc) - 1}
ld = [math.log(wd[i][1] / wd[i + 1][1]) for i in range(len(wd) - 1)]
OUT["Q3_deaths"] = {"latest_logchange": round(ld[0], 4),
                    "record_sd": round(float(np.std(ld, ddof=1)), 4),
                    "z": round(ld[0] / float(np.std(ld, ddof=1)), 3)}

# ---- Q4 mean reversion -----------------------------------------------------------------------
def ac1(x):
    x = np.asarray(x, float); x = x - x.mean()
    return float(np.sum(x[:-1] * x[1:]) / np.sum(x * x))
OUT["Q4"] = {"cases_ac1_full": round(ac1(lc), 4), "cases_ac1_last16": round(ac1(lc[:16]), 4),
             "deaths_ac1_full": round(ac1(ld), 4), "deaths_ac1_last16": round(ac1(ld[:16]), 4),
             "n": len(lc)}

# ---- Q5 anchor-day outlier test --------------------------------------------------------------
ds = sorted(cases)
rels = {}
for i in range(8, len(ds)):
    y, x = ds[i], ds[i - 1]
    if (y - x).days != 1: continue
    lo_t = x - dt.timedelta(days=7)
    los = [d for d in cases if d <= lo_t]
    if not los: continue
    lo = max(los); sp = (x - lo).days
    if sp <= 0: continue
    base = (cases[x] - cases[lo]) / sp
    if base > 0: rels[y] = (cases[y] - cases[x]) / base
allr = np.array(list(rels.values()))
sun = np.array([v for d, v in rels.items() if d.weekday() == 6])
OUT["Q5"] = {"anchor_rel": round(rels[anchor], 4),
             "all_mean": round(float(allr.mean()), 4), "all_sd": round(float(allr.std(ddof=1)), 4),
             "z_all": round((rels[anchor] - allr.mean()) / allr.std(ddof=1), 3),
             "n_sundays": len(sun), "sun_mean": round(float(sun.mean()), 4),
             "sun_sd": round(float(sun.std(ddof=1)), 4),
             "z_sunday": round((rels[anchor] - sun.mean()) / sun.std(ddof=1), 3),
             "pct_sundays_lower": round(float((sun < rels[anchor]).mean()), 4),
             "last90_mean": round(float(np.mean([v for d, v in rels.items()
                                                 if d > anchor - dt.timedelta(days=90)])), 4)}

# ---- Q6 outcome balance ----------------------------------------------------------------------
OUT["Q6_blocks"] = []
for k in range(6):
    hi, lo = anchor - dt.timedelta(days=14 * k), anchor - dt.timedelta(days=14 * (k + 1))
    his = [d for d in cases if d <= hi]; los = [d for d in cases if d <= lo]
    if not his or not los: break
    h, l = max(his), max(los)
    dc, dd2 = cases[h] - cases[l], deaths[h] - deaths[l]
    dr = rec.get(h, 0) - rec.get(l, 0)
    unres_h = cases[h] - deaths[h] - rec.get(h, 0)
    unres_l = cases[l] - deaths[l] - rec.get(l, 0)
    OUT["Q6_blocks"].append({"block": f"{l}->{h}", "cases": dc, "deaths": dd2, "recovered": dr,
                             "rho": round(dd2 / dc, 4), "rec_per_case": round(dr / dc, 4),
                             "unresolved_pool": unres_h,
                             "pool_growth": round(unres_h / unres_l - 1, 4)})

# ---- Q7 right-truncation / last-days-low test ------------------------------------------------
# relative of the last k days taken together, and what happened after comparable episodes
def pair_rel(k):
    ds2 = sorted(cases)
    out = []
    for i in range(10, len(ds2) - 7):
        hi = ds2[i]
        lo = hi - dt.timedelta(days=k)
        b0 = lo - dt.timedelta(days=7)
        if lo not in cases or b0 not in cases: continue
        base = (cases[lo] - cases[b0]) / 7
        if base <= 0: continue
        r = (cases[hi] - cases[lo]) / k / base
        nxt_d = hi + dt.timedelta(days=7)
        if nxt_d not in cases: continue
        nxt = (cases[nxt_d] - cases[hi]) / 7 / base
        out.append((hi, r, nxt))
    return out
for k in (2, 3):
    pr = pair_rel(k)
    lo_t = cases[anchor - dt.timedelta(days=k)]
    b0 = cases[anchor - dt.timedelta(days=k + 7)]
    base = (lo_t - b0) / 7
    cur = (cases[anchor] - lo_t) / k / base
    low = [p for p in pr if p[1] <= cur]
    OUT[f"Q7_last{k}d"] = {"current_rel": round(cur, 4), "n_comparable": len(pr),
                           "pct_at_or_below": round(len(low) / len(pr), 4),
                           "n_low_episodes": len(low),
                           "next7_after_low_mean": round(float(np.mean([p[2] for p in low])), 4) if low else None,
                           "next7_after_low_sd": round(float(np.std([p[2] for p in low], ddof=1)), 4) if len(low) > 1 else None,
                           "next7_all_mean": round(float(np.mean([p[2] for p in pr])), 4)}

# ---- Q8 isolation-pool leading indicator -----------------------------------------------------
idates = sorted(iso)
rows = []
for d in idates:
    nd = d + dt.timedelta(days=7)
    if nd in cases and d in cases:
        b0 = d - dt.timedelta(days=7)
        if b0 in cases:
            rows.append((iso[d], (cases[nd] - cases[d]) / 7, (cases[d] - cases[b0]) / 7))
if len(rows) > 20:
    X = np.array([[1.0, math.log(a), math.log(c)] for a, b, c in rows])
    y = np.array([math.log(b) for a, b, c in rows])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    yhat = X @ beta
    resid = y - yhat
    s2 = float(resid @ resid) / (len(y) - 3)
    cov = s2 * np.linalg.inv(X.T @ X)
    OUT["Q8_isolation_regression"] = {
        "n": len(rows), "beta_log_iso": round(float(beta[1]), 4),
        "se": round(float(math.sqrt(cov[1, 1])), 4),
        "t": round(float(beta[1] / math.sqrt(cov[1, 1])), 3),
        "beta_log_prev_rate": round(float(beta[2]), 4),
        "note": "null if |t| < 2"}
OUT["Q8_isolation_recent"] = {str(d): iso[d] for d in idates[-16:]}

# ---- Q9 plateau trend ------------------------------------------------------------------------
OUT["Q9_weekly_cases"] = [{"week_end": str(a), "per7": round(v, 1)} for a, v in wc[:14]]
OUT["Q9_weekly_deaths"] = [{"week_end": str(a), "per7": round(v, 1)} for a, v in wd[:14]]
OUT["Q9_trend"] = {}
for n in (4, 5, 6, 8, 10, 12):
    sub = wc[:n]
    if len(sub) < n: continue
    x = np.arange(n)[::-1].astype(float)
    y = np.log([v for _, v in sub])
    b, a0 = np.polyfit(x, y, 1)
    resid = y - (a0 + b * x)
    s = float(np.std(resid, ddof=2))
    se = s / math.sqrt(float(np.sum((x - x.mean()) ** 2)))
    OUT["Q9_trend"][n] = {"slope_per_week": round(float(b), 4),
                          "slope_per_day": round(float(b) / 7, 6),
                          "se": round(se, 4), "t": round(float(b) / se, 3),
                          "mean_level": round(float(np.mean([v for _, v in sub])), 1)}
OUT["Q9_recent_means"] = {"last3wk": round(float(np.mean([v for _, v in wc[:3]])), 1),
                          "last5wk": round(float(np.mean([v for _, v in wc[:5]])), 1),
                          "last8wk": round(float(np.mean([v for _, v in wc[:8]])), 1),
                          "deaths_last3wk": round(float(np.mean([v for _, v in wd[:3]])), 1),
                          "deaths_last5wk": round(float(np.mean([v for _, v in wd[:5]])), 1)}

(REPO / "reasoning/code/numbers_diag_2026-12-01.json").write_text(json.dumps(OUT, indent=1))
print(json.dumps(OUT, indent=1))
