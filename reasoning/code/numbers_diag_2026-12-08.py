#!/usr/bin/env python3.13
"""ROUND-SPECIFIC DIAGNOSTICS, round 2026-12-08.  -> numbers_diag_2026-12-08.json

The dominant question this round is the DEATHS SURGE: reported deaths ran at 41.7/day over the
six days 2026-11-30..12-05 against 35.7/day the week before and 34.1/day the week before that,
while the case rate stayed flat.  Q2-Q7 interrogate it from six independent angles before any
parameter is moved.  Q1 audits the series for revisions; Q8-Q11 are the standing checks.

Reads ONLY the in-repo series.  Reported confirmed counts only; nothing clinical, laboratory or
operational anywhere.
"""
import csv, json, math, datetime as dt, subprocess
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
ANCHOR = dt.date(2026, 12, 5)
CUT = dt.date(2026, 12, 8)
rng = np.random.default_rng(20261208)

def load(text=None):
    cases, deaths, rec = {}, {}, {}
    rows = (text.splitlines() if text is not None else SERIES.read_text().splitlines())
    for r in csv.DictReader(rows):
        if r["nom"] != "DRC":
            continue
        d = dt.date.fromisoformat(r["date"])
        if d > CUT:
            continue
        if r["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(r["national_cumulative_confirmed_deaths"])
        if r["national_cumulative_recovered_cases"].strip():
            rec[d] = int(r["national_cumulative_recovered_cases"])
    return cases, deaths, rec

cases, deaths, rec = load()
O = {}

def wrate(s, a, W):
    his = [d for d in s if d <= a]; los = [d for d in s if d <= a - dt.timedelta(days=W)]
    if not his or not los: return None
    hi, lo = max(his), max(los); sp = (hi - lo).days
    return (s[hi] - s[lo]) / sp if sp else None

# ---- Q1 revision audit ---------------------------------------------------------------------
prev = subprocess.run(["git", "show", "ee0cb1d:data/processed/DRC_numerical_data_daily.csv"],
                      cwd=REPO, capture_output=True, text=True).stdout
pc, pd_, _ = load(prev)
rev = [{"date": str(d), "old_cases": pc.get(d), "new_cases": cases.get(d),
        "old_deaths": pd_.get(d), "new_deaths": deaths.get(d)}
       for d in sorted(set(pc) | set(pd_))
       if pc.get(d) != cases.get(d) or pd_.get(d) != deaths.get(d)]
O["Q1_revisions"] = {"prev_commit": "ee0cb1d (2026-12-01 00:55Z)",
                     "new_rows": [str(d) for d in sorted(set(cases) - set(pc))],
                     "retrospective_revisions": rev,
                     "n_revisions": len(rev)}

# ---- Q2 DEATH LAG: which lag makes the deaths/cases ratio stationary and tight? -------------
#   rho_L(week) = deaths in the week ending t / cases in the week ending t-L.
sat_weeks = []
for k in range(16):
    hi = ANCHOR - dt.timedelta(days=7 * k); lo = hi - dt.timedelta(days=7)
    if lo < min(cases): break
    sat_weeks.append(hi)
q2 = {}
for L in range(0, 15):
    vals = []
    for hi in sat_weeks:
        clo = hi - dt.timedelta(days=L + 7); chi = hi - dt.timedelta(days=L)
        if clo < min(cases): continue
        c = cases[max(d for d in cases if d <= chi)] - cases[max(d for d in cases if d <= clo)]
        dd = deaths[max(d for d in deaths if d <= hi)] - deaths[max(d for d in deaths if d <= hi - dt.timedelta(days=7))]
        if c > 0: vals.append(dd / c)
    if len(vals) < 10: continue
    v = np.array(vals)                      # newest first
    x = np.arange(len(v) - 1, -1, -1, dtype=float)   # increasing in time
    y = np.log(v)
    A = np.vstack([np.ones_like(x), x]).T
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    resid = y - A @ beta
    s2 = float(resid @ resid) / max(len(x) - 2, 1)
    se = math.sqrt(s2 * float(np.linalg.inv(A.T @ A)[1, 1]))
    q2[L] = {"n": len(v), "newest": round(float(v[0]), 4), "mean": round(float(v.mean()), 4),
             "cv": round(float(v.std(ddof=1) / v.mean()), 4),
             "slope_per_week": round(float(beta[1]), 5), "se": round(se, 5),
             "t": round(float(beta[1]) / se, 3)}
O["Q2_death_lag"] = q2

# ---- Q3 anchor-day outlier test -------------------------------------------------------------
def rel_series(s):
    ds = sorted(s); out = []
    for d in ds:
        pr = [x for x in ds if x < d]
        if not pr: continue
        p = max(pr)
        lo = [x for x in ds if x <= p - dt.timedelta(days=7)]
        if not lo: continue
        l = max(lo); base = (s[p] - s[l]) / (p - l).days
        if base <= 0: continue
        out.append((d, (s[d] - s[p]) / (d - p).days / base))
    return out
rc = rel_series(cases); rd = rel_series(deaths)
cur_c = [v for d, v in rc if d == ANCHOR][0]
cur_d = [v for d, v in rd if d == ANCHOR][0]
allc = np.array([v for _, v in rc]); alld = np.array([v for _, v in rd])
satc = np.array([v for d, v in rc if d.weekday() == 5])
satd = np.array([v for d, v in rd if d.weekday() == 5])
O["Q3_anchor_day"] = {
    "date": str(ANCHOR), "dow": "Saturday",
    "cases_inc": cases[ANCHOR] - cases[ANCHOR - dt.timedelta(days=1)],
    "deaths_inc": deaths[ANCHOR] - deaths[ANCHOR - dt.timedelta(days=1)],
    "cases_rel": round(cur_c, 4), "deaths_rel": round(cur_d, 4),
    "cases_z_all": round((cur_c - allc.mean()) / allc.std(ddof=1), 3),
    "cases_z_sat": round((cur_c - satc.mean()) / satc.std(ddof=1), 3),
    "cases_sat_frac_below": round(float((satc < cur_c).mean()), 4), "n_sat": int(satc.size),
    "deaths_z_all": round((cur_d - alld.mean()) / alld.std(ddof=1), 3),
    "deaths_z_sat": round((cur_d - satd.mean()) / satd.std(ddof=1), 3),
}

# ---- Q4 right-truncation / last-days test ---------------------------------------------------
def tail_test(s, n):
    base_hi = ANCHOR - dt.timedelta(days=n)
    lo = base_hi - dt.timedelta(days=7)
    b = (s[max(d for d in s if d <= base_hi)] - s[max(d for d in s if d <= lo)]) / 7
    tail = (s[ANCHOR] - s[max(d for d in s if d <= base_hi)]) / n
    return b, tail, tail / b
out = {}
for n in (2, 3):
    for nm, s in (("cases", cases), ("deaths", deaths)):
        b, t, r = tail_test(s, n)
        # record of comparable n-day tails
        ds = sorted(s); hist = []
        for d in ds:
            bh = d - dt.timedelta(days=n); lo = bh - dt.timedelta(days=7)
            if lo < min(s): continue
            bb = (s[max(x for x in s if x <= bh)] - s[max(x for x in s if x <= lo)]) / 7
            if bb <= 0: continue
            tt = (s[d] - s[max(x for x in s if x <= bh)]) / n
            hist.append(tt / bb)
        out[f"{nm}_{n}d"] = {"base7": round(b, 3), "tail_per_day": round(t, 3),
                             "rel": round(r, 4), "n_hist": len(hist),
                             "pct_below": round(float(np.mean([h < r for h in hist])), 4)}
O["Q4_tail"] = out

# ---- Q5 how unusual is the 6-day death burst? -----------------------------------------------
#   Observed: 250 deaths in 6 days against a prior-7-day base of 250/7 = 35.714/day.
ds = sorted(deaths); hist6 = []
for d in ds:
    bh = d - dt.timedelta(days=6); lo = bh - dt.timedelta(days=7)
    if lo < min(deaths): continue
    b = (deaths[max(x for x in deaths if x <= bh)] - deaths[max(x for x in deaths if x <= lo)]) / 7
    if b <= 0: continue
    t = (deaths[d] - deaths[max(x for x in deaths if x <= bh)]) / 6
    hist6.append((t / b, d))
cur6 = (deaths[ANCHOR] - deaths[dt.date(2026, 11, 29)]) / 6 / \
       ((deaths[dt.date(2026, 11, 29)] - deaths[dt.date(2026, 11, 22)]) / 7)
vals6 = np.array([v for v, _ in hist6])
O["Q5_death_burst"] = {
    "deaths_6d": deaths[ANCHOR] - deaths[dt.date(2026, 11, 29)],
    "per_day": round((deaths[ANCHOR] - deaths[dt.date(2026, 11, 29)]) / 6, 3),
    "prior_week_per_day": round((deaths[dt.date(2026,11,29)] - deaths[dt.date(2026,11,22)]) / 7, 3),
    "rel": round(float(cur6), 4), "n_hist": int(vals6.size),
    "pct_below": round(float((vals6 < cur6).mean()), 4),
    "hist_mean": round(float(vals6.mean()), 4), "hist_sd": round(float(vals6.std(ddof=1)), 4),
    "z": round(float((cur6 - vals6.mean()) / vals6.std(ddof=1)), 3),
}
# the same statistic for cases, to show the burst is deaths-specific
cs = (cases[ANCHOR] - cases[dt.date(2026, 11, 29)]) / 6 / \
     ((cases[dt.date(2026, 11, 29)] - cases[dt.date(2026, 11, 22)]) / 7)
histc = []
for d in sorted(cases):
    bh = d - dt.timedelta(days=6); lo = bh - dt.timedelta(days=7)
    if lo < min(cases): continue
    b = (cases[max(x for x in cases if x <= bh)] - cases[max(x for x in cases if x <= lo)]) / 7
    if b <= 0: continue
    histc.append((cases[d] - cases[max(x for x in cases if x <= bh)]) / 6 / b)
hc = np.array(histc)
O["Q5_case_burst"] = {"rel": round(float(cs), 4), "pct_below": round(float((hc < cs).mean()), 4),
                      "z": round(float((cs - hc.mean()) / hc.std(ddof=1)), 3)}

# ---- Q6 what follows a high rolling-7d rho?  (mean reversion of the ratio) -------------------
roll = []
for d in sorted(cases):
    if d - dt.timedelta(days=7) < min(cases): continue
    c = wrate(cases, d, 7); dd = wrate(deaths, d, 7)
    if c: roll.append((d, dd / c))
cur_rho7 = [v for d, v in roll if d == ANCHOR][0]
thr = np.quantile([v for _, v in roll], 0.90)
ep = []
for i, (d, v) in enumerate(roll):
    if v < thr: continue
    nxt = d + dt.timedelta(days=7)
    if nxt > max(cases): continue
    c2 = wrate(cases, nxt, 7); d2 = wrate(deaths, nxt, 7)
    if c2: ep.append({"date": str(d), "rho": round(v, 4), "next_rho": round(d2 / c2, 4),
                      "ratio": round((d2 / c2) / v, 4)})
O["Q6_rho_reversion"] = {"threshold_p90": round(float(thr), 4), "current_rho7": round(cur_rho7, 4),
                         "n_episodes": len(ep),
                         "mean_next_over_now": round(float(np.mean([e["ratio"] for e in ep])), 4)
                         if ep else None,
                         "median_next_over_now": round(float(np.median([e["ratio"] for e in ep])), 4)
                         if ep else None, "episodes": ep}

# ---- Q7 moving-block bootstrap: could a NO-TREND rho produce the observed last-4-week mean? --
rr = []
for k in range(16):
    hi = ANCHOR - dt.timedelta(days=7 * k); lo = hi - dt.timedelta(days=7)
    if lo < min(cases): break
    c = cases[max(d for d in cases if d <= hi)] - cases[max(d for d in cases if d <= lo)]
    dd = deaths[max(d for d in deaths if d <= hi)] - deaths[max(d for d in deaths if d <= lo)]
    rr.append(dd / c)
rr = np.array(rr)                                   # newest first, Saturday grid
obs4 = float(rr[:4].mean())
# detrend, then resample in blocks of 3 to preserve short-range dependence
x = np.arange(len(rr) - 1, -1, -1, dtype=float)
A = np.vstack([np.ones_like(x), x]).T
beta, *_ = np.linalg.lstsq(A, np.log(rr), rcond=None)
flat = np.exp(np.log(rr) - beta[1] * x + beta[1] * x.mean())
B, L = 20000, 3
hits = 0
boot = np.empty(B)
for b_i in range(B):
    smp = []
    while len(smp) < len(rr):
        j = rng.integers(0, len(flat) - L + 1)
        smp.extend(flat[j:j + L])
    m4 = float(np.mean(smp[:4]))
    boot[b_i] = m4
    if m4 >= obs4: hits += 1
O["Q7_rho_bootstrap"] = {"obs_last4_mean_sat": round(obs4, 4),
                         "no_trend_mean": round(float(flat.mean()), 4),
                         "detrended_series": [round(float(x), 4) for x in flat],
                         "boot_mean": round(float(boot.mean()), 4),
                         "boot_sd": round(float(boot.std(ddof=1)), 4),
                         "boot_max": round(float(boot.max()), 4),
                         "z_of_obs": round(float((obs4 - boot.mean()) / boot.std(ddof=1)), 3),
                         "n_resamples": B, "block_length": L,
                         "p_no_trend_reaches_obs": round(hits / B, 4),
                         "fitted_slope_per_week": round(float(beta[1]), 5)}

# ---- Q8 case plateau trend at six window lengths (Sunday grid, the horizon grid) ------------
sun = dt.date(2026, 11, 29)
wk = []
for k in range(14):
    hi = sun - dt.timedelta(days=7 * k); lo = hi - dt.timedelta(days=7)
    if lo < min(cases): break
    wk.append(cases[max(d for d in cases if d <= hi)] - cases[max(d for d in cases if d <= lo)])
wk = np.array(wk, dtype=float)
q8 = {}
for n in (4, 5, 6, 8, 10, 12):
    if len(wk) < n: continue
    y = np.log(wk[:n]); x = np.arange(n - 1, -1, -1, dtype=float)
    A = np.vstack([np.ones_like(x), x]).T
    b, *_ = np.linalg.lstsq(A, y, rcond=None)
    r = y - A @ b; s2 = float(r @ r) / max(n - 2, 1)
    se = math.sqrt(s2 * float(np.linalg.inv(A.T @ A)[1, 1]))
    q8[n] = {"slope_per_week": round(float(b[1]), 5), "se": round(se, 5),
             "t": round(float(b[1]) / se, 3), "mean_level": round(float(wk[:n].mean()), 1)}
O["Q8_case_trend_sun"] = q8
# the same on the Saturday (anchor) grid, which DOES contain the newest six days
wk2 = []
for k in range(14):
    hi = ANCHOR - dt.timedelta(days=7 * k); lo = hi - dt.timedelta(days=7)
    if lo < min(cases): break
    wk2.append(cases[max(d for d in cases if d <= hi)] - cases[max(d for d in cases if d <= lo)])
wk2 = np.array(wk2, dtype=float)
q8b = {}
for n in (4, 5, 6, 8, 10, 12):
    if len(wk2) < n: continue
    y = np.log(wk2[:n]); x = np.arange(n - 1, -1, -1, dtype=float)
    A = np.vstack([np.ones_like(x), x]).T
    b, *_ = np.linalg.lstsq(A, y, rcond=None)
    r = y - A @ b; s2 = float(r @ r) / max(n - 2, 1)
    se = math.sqrt(s2 * float(np.linalg.inv(A.T @ A)[1, 1]))
    q8b[n] = {"slope_per_week": round(float(b[1]), 5), "se": round(se, 5),
              "t": round(float(b[1]) / se, 3), "mean_level": round(float(wk2[:n].mean()), 1)}
O["Q8_case_trend_sat"] = q8b

# ---- Q9 outcome balance: are deaths rising at the expense of recoveries? --------------------
q9 = []
for k in range(6):
    hi = ANCHOR - dt.timedelta(days=14 * k); lo = hi - dt.timedelta(days=14)
    if lo < min(rec): break
    f = lambda s, x: s[max(d for d in s if d <= x)]
    nc = f(cases, hi) - f(cases, lo); nd = f(deaths, hi) - f(deaths, lo)
    nr = f(rec, hi) - f(rec, lo)
    q9.append({"end": str(hi), "cases": nc, "deaths": nd, "rec": nr,
               "resolved": nd + nr, "death_share_of_resolved": round(nd / (nd + nr), 4),
               "resolved_per_case": round((nd + nr) / nc, 4),
               "pool_end": f(cases, hi) - f(deaths, hi) - f(rec, hi)})
O["Q9_outcome_balance"] = q9
# the newest 6 days on their own, against the week before
f = lambda s, x: s[max(d for d in s if d <= x)]
a, b, c = dt.date(2026, 11, 22), dt.date(2026, 11, 29), ANCHOR
O["Q9_recent"] = {
    "6d_1130_1205": {"cases": f(cases, c) - f(cases, b), "deaths": f(deaths, c) - f(deaths, b),
                     "rec": f(rec, c) - f(rec, b),
                     "death_share_resolved": round((f(deaths, c) - f(deaths, b)) /
                        ((f(deaths, c) - f(deaths, b)) + (f(rec, c) - f(rec, b))), 4)},
    "7d_1123_1129": {"cases": f(cases, b) - f(cases, a), "deaths": f(deaths, b) - f(deaths, a),
                     "rec": f(rec, b) - f(rec, a),
                     "death_share_resolved": round((f(deaths, b) - f(deaths, a)) /
                        ((f(deaths, b) - f(deaths, a)) + (f(rec, b) - f(rec, a))), 4)},
}

# ---- Q10 lag-1 autocorrelation of weekly death log-changes (Saturday grid) ------------------
wd = []
for k in range(16):
    hi = ANCHOR - dt.timedelta(days=7 * k); lo = hi - dt.timedelta(days=7)
    if lo < min(deaths): break
    wd.append(deaths[max(d for d in deaths if d <= hi)] - deaths[max(d for d in deaths if d <= lo)])
lg = np.diff(np.log(wd[::-1]))
O["Q10_weekly_death_ac1"] = round(float(np.corrcoef(lg[:-1], lg[1:])[0, 1]), 4)

# ---- Q11 the 8-day +1 window: what does an 8-day window do to the weekday profile? ----------
#   2026-12-06..2026-12-13 contains 8 days = one of each weekday plus a SECOND Sunday.
O["Q11_eight_day_window"] = {
    "days": [str(ANCHOR + dt.timedelta(days=i)) for i in range(1, 9)],
    "dows": [(ANCHOR + dt.timedelta(days=i)).strftime("%a") for i in range(1, 9)],
    "note": "one of every weekday plus a second Sunday",
}

(REPO / "reasoning/code/numbers_diag_2026-12-08.json").write_text(json.dumps(O, indent=1))
print(json.dumps({k: O[k] for k in ("Q1_revisions", "Q3_anchor_day", "Q5_death_burst",
                                    "Q5_case_burst", "Q6_rho_reversion", "Q7_rho_bootstrap",
                                    "Q9_recent", "Q10_weekly_death_ac1")}, indent=1))
