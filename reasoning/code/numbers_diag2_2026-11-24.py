#!/usr/bin/env python3.13
"""Round-specific diagnostics Q1-Q8 for the 2026-11-24 numbers forecast.

Q1  revision / backfill audit against every prior round's implied anchor
Q2  deaths/cases ratio: trend or oscillation?  (moving-block bootstrap)
Q3  how unusual are this week's case and death moves?
Q4  mean reversion of weekly log changes (the shrinkage argument)
Q5  the 9-day bridging window measured against observed 9-day spans
Q6  outcome balance over 14-day blocks
Q7  THE RIGHT-TRUNCATION QUESTION: are the last 1-2 reported days low, and by how much?
Q8  the suspected-cases-in-isolation column as a leading indicator of confirmed cases
"""
import csv, json, math, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
CUTOFF = dt.date(2026, 11, 24)
OUT = REPO / "reasoning/code/numbers_diag2_2026-11-24.json"
rng = np.random.default_rng(7)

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
ANCHOR = max(cases)
R = {}

# ---------------- Q1 revision audit ----------------
q1 = []
for f in sorted((REPO / "forecasts/numbers").glob("*_full.csv")):
    rows = list(csv.DictReader(f.open()))
    anc = dt.date.fromisoformat(rows[0]["anchor_date"])
    for metric, series in (("cases", cases), ("deaths", deaths)):
        n = [x for x in rows if x["metric"] == metric and x["type"] == "new" and x["horizon"] == "+1"][0]
        c = [x for x in rows if x["metric"] == metric and x["type"] == "cumulative" and x["horizon"] == "+1"][0]
        implied = int(c["median"]) - int(n["median"])
        q1.append({"round": rows[0]["forecast_date"], "metric": metric, "anchor_date": anc.isoformat(),
                   "implied_anchor": implied, "series_now": series.get(anc),
                   "match": series.get(anc) == implied})
R["Q1_revision_audit"] = {"rows": q1, "n_match": sum(x["match"] for x in q1), "n": len(q1),
                          "mismatches": [x for x in q1 if not x["match"]]}
R["Q1_still_blank"] = [d.isoformat() for d in
                       [min(cases) + dt.timedelta(days=i) for i in range((ANCHOR - min(cases)).days + 1)]
                       if d not in cases]

# ---------------- Q2 ratio: trend or oscillation ----------------
def weekly(series, end, n=40):
    out = []
    for i in range(n):
        hi_t, lo_t = end - dt.timedelta(days=7 * i), end - dt.timedelta(days=7 * (i + 1))
        his = [d for d in series if d <= hi_t]; los = [d for d in series if d <= lo_t]
        if not his or not los:
            break
        hi, lo = max(his), max(los)
        if (hi - lo).days <= 0:
            break
        out.append(series[hi] - series[lo])
    return out
wc, wd = weekly(cases, ANCHOR), weekly(deaths, ANCHOR)
rho_w = [d / c for c, d in zip(wc, wd) if c]
R["Q2_rho_weekly"] = [round(x, 4) for x in rho_w]
# moving-block bootstrap: where does the last-4-week mean sit under a no-trend resample?
lr = np.log(np.array(rho_w))
dem = lr - lr.mean()
B, bl = 20000, 3
obs4 = float(np.mean(rho_w[:4]))
sims = []
for _ in range(B):
    s = []
    while len(s) < len(dem):
        i = rng.integers(0, len(dem) - bl + 1)
        s.extend(dem[i:i + bl])
    s = np.exp(np.array(s[:len(dem)]) + lr.mean())
    sims.append(s[:4].mean())
sims = np.array(sims)
R["Q2_bootstrap"] = {"obs_last4_mean": round(obs4, 4),
                     "pct_of_resamples_at_or_above": round(float((sims >= obs4).mean()) * 100, 1),
                     "resample_mean": round(float(sims.mean()), 4),
                     "resample_sd": round(float(sims.std()), 4)}
# detrended weekly ratio log-sd at several lengths (feeds RHO_EPS_SD)
R["Q2_detrended_logsd"] = {}
for n in (4, 6, 8, 10, 12):
    y = np.log(np.array(rho_w[:n])); x = -np.arange(n, dtype=float)
    b, a = np.polyfit(x, y, 1)
    R["Q2_detrended_logsd"][str(n)] = round(float(np.std(y - (a + b * x), ddof=1)), 4)

# ---------------- Q3 how unusual is this week's move ----------------
def wow(v):
    return [math.log(v[i] / v[i + 1]) for i in range(len(v) - 1) if v[i] > 0 and v[i + 1] > 0]
wowc, wowd = wow(wc), wow(wd)
R["Q3"] = {"cases_latest_wow": round(wowc[0], 4), "cases_sd": round(float(np.std(wowc, ddof=1)), 4),
           "cases_z": round(wowc[0] / float(np.std(wowc, ddof=1)), 2),
           "cases_n_more_extreme": int(sum(abs(x) > abs(wowc[0]) for x in wowc[1:])), "cases_n": len(wowc) - 1,
           "deaths_latest_wow": round(wowd[0], 4), "deaths_sd": round(float(np.std(wowd, ddof=1)), 4),
           "deaths_z": round(wowd[0] / float(np.std(wowd, ddof=1)), 2),
           "deaths_n_more_extreme": int(sum(abs(x) > abs(wowd[0]) for x in wowd[1:])), "deaths_n": len(wowd) - 1}

# ---------------- Q4 mean reversion ----------------
def acf_and_slope(v):
    x = np.array(v[::-1])                 # chronological
    if len(x) < 5:
        return None, None
    xc = x - x.mean()
    ac = float((xc[:-1] * xc[1:]).sum() / (xc ** 2).sum())
    b, a = np.polyfit(x[:-1], x[1:], 1)
    return round(ac, 4), round(float(b), 4)
R["Q4"] = {"cases_acf1": acf_and_slope(wowc)[0], "cases_slope": acf_and_slope(wowc)[1],
           "deaths_acf1": acf_and_slope(wowd)[0], "deaths_slope": acf_and_slope(wowd)[1]}
# the same on the last 16 weeks only (the post-peak regime)
R["Q4_recent16"] = {"cases_acf1": acf_and_slope(wowc[:16])[0], "cases_slope": acf_and_slope(wowc[:16])[1],
                    "deaths_acf1": acf_and_slope(wowd[:16])[0], "deaths_slope": acf_and_slope(wowd[:16])[1]}

# ---------------- Q5 the 9-day bridging window ----------------
nine = []
ds = sorted(cases)
for d in ds:
    lo_t = d - dt.timedelta(days=9)
    los = [x for x in cases if x <= lo_t]
    if not los:
        continue
    lo = max(los)
    if (d - lo).days != 9:
        continue
    seven_lo = [x for x in cases if x <= d - dt.timedelta(days=7)]
    if not seven_lo:
        continue
    s7 = max(seven_lo)
    if (d - s7).days != 7:
        continue
    nine.append((cases[d] - cases[lo]) / max(cases[d] - cases[s7], 1))
R["Q5_nine_over_seven"] = {"n": len(nine), "mean": round(float(np.mean(nine)), 4),
                           "sd": round(float(np.std(nine, ddof=1)), 4), "naive_9_7": round(9 / 7, 4)}

# ---------------- Q6 outcome balance ----------------
rec = {}
with SERIES.open() as fh:
    for r in csv.DictReader(fh):
        if r["nom"] == "DRC" and r["national_cumulative_recovered_cases"].strip():
            d = dt.date.fromisoformat(r["date"])
            if d <= CUTOFF:
                rec[d] = int(r["national_cumulative_recovered_cases"])
blocks = []
for i in range(5):
    hi_t, lo_t = ANCHOR - dt.timedelta(days=14 * i), ANCHOR - dt.timedelta(days=14 * (i + 1))
    try:
        hi = max(d for d in cases if d <= hi_t); lo = max(d for d in cases if d <= lo_t)
        hr = max(d for d in rec if d <= hi_t); lrr = max(d for d in rec if d <= lo_t)
    except ValueError:
        break
    nc, nd, nr = cases[hi] - cases[lo], deaths[hi] - deaths[lo], rec[hr] - rec[lrr]
    blocks.append({"block_end": hi_t.isoformat(), "cases": nc, "deaths": nd, "recovered": nr,
                   "deaths_per_case": round(nd / nc, 4), "recovered_per_case": round(nr / nc, 4),
                   "unresolved_growth": round((nc - nd - nr) / nc, 4)})
R["Q6_outcome_balance"] = blocks

# ---------------- Q7 RIGHT TRUNCATION ----------------
ds = sorted(cases)
def rel_series(series, lookback=120):
    out = []
    for d in sorted(x for x in series if x >= ANCHOR - dt.timedelta(days=lookback)):
        prevs = [x for x in series if x < d]; los = [x for x in series if x <= d - dt.timedelta(days=8)]
        if not prevs or not los:
            continue
        p, lo = max(prevs), max(los)
        inc = (series[d] - series[p]) / (d - p).days
        base = (series[p] - series[lo]) / (p - lo).days
        if base > 0:
            out.append((d, inc / base))
    return out
relc = rel_series(cases); reld = rel_series(deaths)
def dow_stats(rels, dow):
    v = [r for d, r in rels if d.weekday() == dow]
    return {"n": len(v), "mean": round(float(np.mean(v)), 3), "sd": round(float(np.std(v, ddof=1)), 3)}
R["Q7_last6_cases"] = [{"date": d.isoformat(), "dow": d.strftime("%a"), "rel": round(r, 3)} for d, r in relc[-6:]]
R["Q7_last6_deaths"] = [{"date": d.isoformat(), "dow": d.strftime("%a"), "rel": round(r, 3)} for d, r in reld[-6:]]
R["Q7_dow_cases"] = {dt.date(2026, 11, 16 + i).strftime("%a"): dow_stats(relc, (0 + i) % 7) for i in range(5)}
R["Q7_fri_cases"] = dow_stats(relc, 4); R["Q7_thu_cases"] = dow_stats(relc, 3)
R["Q7_fri_deaths"] = dow_stats(reld, 4); R["Q7_thu_deaths"] = dow_stats(reld, 3)
# how often are the LAST TWO days of the series jointly this low, and what followed?
pairs = []
for i in range(8, len(ds) - 2):
    a, b = ds[i], ds[i + 1]
    if (b - a).days != 1:
        continue
    lo = max(x for x in cases if x <= a - dt.timedelta(days=7))
    base = (cases[a] - cases[lo]) / (a - lo).days
    if base <= 0:
        continue
    two = (cases[b] - cases[ds[i - 1]]) / (b - ds[i - 1]).days
    # what did the NEXT 7 days do relative to that same base?
    nxt_t = b + dt.timedelta(days=7)
    if nxt_t > ANCHOR:
        continue
    nxt = max(x for x in cases if x <= nxt_t)
    if (nxt - b).days < 5:
        continue
    fwd = (cases[nxt] - cases[b]) / (nxt - b).days
    pairs.append({"end": b.isoformat(), "two_day_rel": two / base, "next7_rel": fwd / base})
cur_two = (cases[ds[-1]] - cases[ds[-3]]) / 2
lo = max(x for x in cases if x <= ds[-2] - dt.timedelta(days=7))
cur_base = (cases[ds[-2]] - cases[lo]) / (ds[-2] - lo).days
cur_rel = cur_two / cur_base
low = [p for p in pairs if p["two_day_rel"] <= cur_rel + 0.08]
R["Q7_two_day_dip"] = {
    "current_two_day_rel": round(cur_rel, 3), "n_pairs": len(pairs),
    "pct_at_or_below": round(float(np.mean([p["two_day_rel"] <= cur_rel for p in pairs])) * 100, 1),
    "n_comparable_low": len(low),
    "next7_rel_after_low_dip_mean": round(float(np.mean([p["next7_rel"] for p in low])), 3) if low else None,
    "next7_rel_after_low_dip_sd": round(float(np.std([p["next7_rel"] for p in low], ddof=1)), 3) if len(low) > 1 else None,
    "next7_rel_all_mean": round(float(np.mean([p["next7_rel"] for p in pairs])), 3),
    "next7_rel_all_sd": round(float(np.std([p["next7_rel"] for p in pairs], ddof=1)), 3)}

# ---------------- Q8 isolation pool as a leading indicator ----------------
iso_d = sorted(iso)
rowsq8 = []
for d in iso_d:
    if d < min(cases) + dt.timedelta(days=14):
        continue
    lo7 = [x for x in iso if x <= d - dt.timedelta(days=7)]
    if not lo7:
        continue
    iso7 = float(np.mean([iso[x] for x in iso_d if d - dt.timedelta(days=6) <= x <= d]))
    iso7p = float(np.mean([iso[x] for x in iso_d if d - dt.timedelta(days=13) <= x <= d - dt.timedelta(days=7)]))
    if iso7p <= 0:
        continue
    # trailing 7-day case rate at d, and the forward 7-day case rate
    try:
        hi = max(x for x in cases if x <= d); lo = max(x for x in cases if x <= d - dt.timedelta(days=7))
        trail = (cases[hi] - cases[lo]) / (hi - lo).days
        hf_t = d + dt.timedelta(days=7)
        if hf_t > ANCHOR:
            raise ValueError
        hf = max(x for x in cases if x <= hf_t)
        if (hf - hi).days < 5:
            raise ValueError
        fwd = (cases[hf] - cases[hi]) / (hf - hi).days
    except ValueError:
        continue
    rowsq8.append({"date": d.isoformat(), "iso_ratio": iso7 / iso7p, "fwd_over_trail": fwd / trail})
if len(rowsq8) > 10:
    x = np.log(np.array([r["iso_ratio"] for r in rowsq8]))
    y = np.log(np.array([r["fwd_over_trail"] for r in rowsq8]))
    b, a = np.polyfit(x, y, 1)
    resid = y - (a + b * x)
    s = float(np.sqrt((resid ** 2).sum() / (len(x) - 2)))
    se = s / math.sqrt(((x - x.mean()) ** 2).sum())
    R["Q8_isolation_leading"] = {
        "n": len(rowsq8), "slope": round(float(b), 4), "se": round(se, 4), "t": round(float(b) / se, 2),
        "intercept": round(float(a), 4), "resid_sd": round(s, 4),
        "corr": round(float(np.corrcoef(x, y)[0, 1]), 4),
        "note": "overlapping daily windows -> the effective sample is ~n/7; t is optimistic"}
    iso7 = float(np.mean([iso[x_] for x_ in iso_d if ANCHOR - dt.timedelta(days=6) <= x_ <= ANCHOR]))
    iso7p = float(np.mean([iso[x_] for x_ in iso_d if ANCHOR - dt.timedelta(days=13) <= x_ <= ANCHOR - dt.timedelta(days=7)]))
    R["Q8_current"] = {"iso_last7_mean": round(iso7, 1), "iso_prior7_mean": round(iso7p, 1),
                       "iso_ratio": round(iso7 / iso7p, 4),
                       "implied_fwd_over_trail": round(float(math.exp(a + b * math.log(iso7 / iso7p))), 4)}
R["Q8_iso_repeat_values"] = sum(1 for a_, b_ in zip(iso_d, iso_d[1:])
                                if (b_ - a_).days == 1 and iso[a_] == iso[b_])

OUT.write_text(json.dumps(R, indent=1, default=str))
for k, v in R.items():
    if k in ("Q1_revision_audit",):
        print("==", k, "==", {"n_match": v["n_match"], "n": v["n"], "mismatches": v["mismatches"]})
    else:
        print("==", k, "==")
        print(json.dumps(v, indent=0, default=str))
