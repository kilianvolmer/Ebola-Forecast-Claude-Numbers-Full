#!/usr/bin/env python3.13
"""Round-specific checks for 2026-11-10.  The questions this anchor raises that the last one
did not.  Reads only the in-repo series and the prior rounds' CSVs.

  Q1  BACKFILL / REVISION.  Last round recorded 2026-10-30 as a blank DEATHS cell.  Is it now
      filled?  Were any previously reported values CHANGED?  (Implied anchors of every prior
      round, recomputed against the series as it now stands.)
  Q2  IS THE LAST ROW SYSTEMATICALLY LOW?  The anchor day is 42 cases / 21 deaths, the softest
      in weeks -- and last round's anchor day was also soft.  Tested over every Saturday and
      over every "last row as of a Tuesday pull" in the record.
  Q3  WINDOW-EDGE SENSITIVITY of the quasi-Poisson growth fits: leave-one-day-out jackknife.
  Q4  HOW UNUSUAL IS A -10% WEEK?  Distribution of week-on-week log changes in the record.
  Q5  LEVEL BREAK?  Short windows (<=12 d) now read 63-65 cases/day against 68-70 at 14-28 d.
      Is a step change a better description than a slope?  Chow-style comparison.
  Q6  THE +1 BRIDGE WINDOW: 2026-11-08 .. 2026-11-15, 8 days, two Sundays.
  Q7  RECOVERIES: the resolution deficit rose to 21.3% at 14 d from 17.4% last round.  Which
      component moved?
"""
import csv, json, math, datetime as dt
from pathlib import Path
import numpy as np

REPO   = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
OUT    = REPO / "reasoning/code/numbers_diag2_2026-11-10.json"
ANCHOR = dt.date(2026, 11, 7)

cases, deaths, recov = {}, {}, {}
with SERIES.open() as fh:
    for r in csv.DictReader(fh):
        if r["nom"] != "DRC":
            continue
        d = dt.date.fromisoformat(r["date"])
        if r["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(r["national_cumulative_confirmed_deaths"])
        if r["national_cumulative_recovered_cases"].strip():
            recov[d] = int(r["national_cumulative_recovered_cases"])

D = {}

# ---------------------------------------------------------------- Q1 backfill / revision
q1 = {"2026-10-30_deaths_now": deaths.get(dt.date(2026, 10, 30)),
      "2026-10-30_cases_now":  cases.get(dt.date(2026, 10, 30)),
      "note": ("reasoning/2026-11-03_numbers-forecast-full.md section 1.1 records 2026-10-30 as "
               "a BLANK deaths cell with cases 10414 reported; the cell now carries a value, so "
               "blank cells ARE backfilled even though reported values are not revised"),
      "implied_anchors": []}
for p in sorted((REPO / "forecasts/numbers").glob("*_full.csv")):
    rows = [r for r in csv.DictReader(p.open()) if r["country"] == "DRC"]
    if not rows:
        continue
    ad = dt.date.fromisoformat(rows[0]["anchor_date"])
    rec = {"round": p.stem.replace("_full", ""), "anchor_date": ad.isoformat()}
    for metric in ("cases", "deaths"):
        nw = next((r for r in rows if r["metric"] == metric and r["type"] == "new"
                   and r["horizon"] == "+1"), None)
        cm = next((r for r in rows if r["metric"] == metric and r["type"] == "cumulative"
                   and r["horizon"] == "+1"), None)
        if not nw or not cm:
            continue
        implied = int(cm["median"]) - int(nw["median"])
        s = cases if metric == "cases" else deaths
        actual = s.get(ad)
        rec[metric] = {"implied_anchor": implied, "series_now": actual,
                       "match": (implied == actual)}
    q1["implied_anchors"].append(rec)
q1["all_match"] = all(v["match"] for r in q1["implied_anchors"]
                      for k, v in r.items() if isinstance(v, dict))
D["Q1_backfill_revision"] = q1

# ---------------------------------------------------------------- Q2 is the last row low?
def day_inc(series, d):
    """increment attributed to day d, only if the previous day is also reported."""
    p = d - dt.timedelta(days=1)
    return (series[d] - series[p]) if (d in series and p in series) else None

def ratio_to_prior7(series, d):
    prior = []
    for k in range(1, 9):
        v = day_inc(series, d - dt.timedelta(days=k))
        if v is not None:
            prior.append(v)
    v = day_inc(series, d)
    if v is None or len(prior) < 5:
        return None
    m = float(np.mean(prior))
    return v / m if m > 0 else None

sats = [d for d in sorted(cases) if d.weekday() == 5]
q2 = {"saturdays": [], "last_row_of_tuesday_pull": []}
for d in sats:
    r = ratio_to_prior7(cases, d); rd = ratio_to_prior7(deaths, d)
    if r is not None:
        q2["saturdays"].append({"date": d.isoformat(), "cases_ratio": r, "deaths_ratio": rd})
v = [x["cases_ratio"] for x in q2["saturdays"]]
q2["saturday_cases_mean"] = float(np.mean(v)); q2["saturday_cases_sd"] = float(np.std(v, ddof=1))
vd = [x["deaths_ratio"] for x in q2["saturdays"] if x["deaths_ratio"] is not None]
q2["saturday_deaths_mean"] = float(np.mean(vd)); q2["saturday_deaths_sd"] = float(np.std(vd, ddof=1))
# "last row as of a Tuesday pull": the last reported day on or before each Tuesday
tues = [d for d in sorted(cases) if d.weekday() == 1]
for t in tues:
    last = max(x for x in cases if x <= t)
    r = ratio_to_prior7(cases, last)
    if r is not None:
        q2["last_row_of_tuesday_pull"].append({"tuesday": t.isoformat(), "last_row": last.isoformat(),
                                               "cases_ratio": r})
vt = [x["cases_ratio"] for x in q2["last_row_of_tuesday_pull"]]
q2["tuesday_lastrow_mean"] = float(np.mean(vt)); q2["tuesday_lastrow_sd"] = float(np.std(vt, ddof=1))
q2["tuesday_lastrow_last6"] = q2["last_row_of_tuesday_pull"][-6:]
D["Q2_last_row_low"] = q2

# ---------------------------------------------------------------- Q3 growth-fit jackknife
def qp(series, W, drop=None, end=ANCHOR):
    ds = sorted(x for x in series if end - dt.timedelta(days=W) <= x <= end)
    if drop is not None:
        ds = [x for x in ds if x != drop]
    iv = []
    for a, b in zip(ds, ds[1:]):
        n = (b - a).days
        iv.append(((b - end).days - (n - 1) / 2.0, n, series[b] - series[a]))
    if len(iv) < 4 or sum(y for _, _, y in iv) <= 0:
        return None
    r, a0 = 0.0, math.log(sum(y for _,_,y in iv) / sum(n for _,n,_ in iv))
    for _ in range(200):
        g = np.zeros(2); H = np.zeros((2, 2))
        for mid, n, y in iv:
            mu = n * math.exp(a0 + r * mid)
            g += np.array([y - mu, mid * (y - mu)])
            H += np.array([[mu, mid*mu], [mid*mu, mid*mid*mu]])
        st = np.linalg.solve(H, g); a0 += st[0]; r += st[1]
        if max(abs(st)) < 1e-12:
            break
    return r

q3 = {}
for W in (10, 14, 21, 28, 42, 56):
    base = qp(cases, W)
    ds = sorted(x for x in cases if ANCHOR - dt.timedelta(days=W) <= x <= ANCHOR)
    jk = []
    for d in ds[1:]:                      # never drop the window's left edge (it is the base)
        r = qp(cases, W, drop=d)
        if r is not None:
            jk.append({"dropped": d.isoformat(), "r": r})
    arr = [x["r"] for x in jk]
    q3[str(W)] = {"r_full": base, "jk_min": min(arr), "jk_max": max(arr),
                  "jk_sd": float(np.std(arr, ddof=1)),
                  "most_influential": max(jk, key=lambda x: abs(x["r"] - base))}
D["Q3_growth_jackknife_cases"] = q3

# ---------------------------------------------------------------- Q4 week-on-week log change
def weekly(series, end, n=25):
    out = []
    for i in range(n):
        b = end - dt.timedelta(days=7 * i); a = b - dt.timedelta(days=7)
        hb = [x for x in series if x <= b]; ha = [x for x in series if x <= a]
        if not hb or not ha:
            break
        bb, aa = max(hb), max(ha)
        if (bb - aa).days <= 0:
            break
        out.append((b, (series[bb] - series[aa]) * 7.0 / (bb - aa).days))
    return out[::-1]
wk = weekly(cases, ANCHOR)
lg = [math.log(b / a) for (_, a), (_, b) in zip(wk, wk[1:])]
D["Q4_weekly_logchange"] = {
    "weeks": [{"end": d.isoformat(), "value": v} for d, v in wk],
    "logchanges": lg, "sd": float(np.std(lg, ddof=1)), "mean": float(np.mean(lg)),
    "last": lg[-1], "last_z": (lg[-1] - float(np.mean(lg))) / float(np.std(lg, ddof=1)),
    "n_weeks_at_least_as_negative": sum(1 for x in lg if x <= lg[-1]), "n": len(lg)}
wkd = weekly(deaths, ANCHOR)
lgd = [math.log(b / a) for (_, a), (_, b) in zip(wkd, wkd[1:])]
D["Q4_weekly_logchange_deaths"] = {
    "logchanges": lgd, "sd": float(np.std(lgd, ddof=1)), "last": lgd[-1],
    "last_z": (lgd[-1] - float(np.mean(lgd))) / float(np.std(lgd, ddof=1)),
    "n_weeks_at_least_as_negative": sum(1 for x in lgd if x <= lgd[-1]), "n": len(lgd)}

# ---------------------------------------------------------------- Q5 step vs slope
def rate(series, lo, hi):
    hs = [x for x in series if x <= hi]; ls = [x for x in series if x <= lo]
    if not hs or not ls:
        return None
    a, b = max(ls), max(hs)
    return (series[b] - series[a]) / (b - a).days
q5 = {}
for cut in (8, 10, 12, 14, 16):
    recent = rate(cases, ANCHOR - dt.timedelta(days=cut), ANCHOR)
    before = rate(cases, ANCHOR - dt.timedelta(days=cut + 14), ANCHOR - dt.timedelta(days=cut))
    q5[str(cut)] = {"recent_per_day": recent, "prior14_per_day": before,
                    "ratio": recent / before, "log": math.log(recent / before)}
# Poisson-style z for the best cut
best = q5["12"]
n1, n2 = 12, 14
k1 = best["recent_per_day"] * n1; k2 = best["prior14_per_day"] * n2
se = math.sqrt(1 / k1 + 1 / k2)           # delta-method sd of log(rate ratio), Poisson
q5["z_at_cut12_poisson"] = best["log"] / se
q5["z_at_cut12_quasi_phi3"] = best["log"] / (se * math.sqrt(3.0))
D["Q5_step_vs_slope"] = q5

# ---------------------------------------------------------------- Q6 bridge window
bridge = [ANCHOR + dt.timedelta(days=i) for i in range(1, 9)]
D["Q6_bridge"] = {"days": [f"{d} {d.strftime('%a')}" for d in bridge],
                  "n_days": len(bridge),
                  "n_sundays": sum(1 for d in bridge if d.weekday() == 6),
                  "factor_vs_week": len(bridge) / 7.0}

# ---------------------------------------------------------------- Q7 recoveries
def delta(series, lo, hi):
    hs = [x for x in series if x <= hi]; ls = [x for x in series if x <= lo]
    return series[max(hs)] - series[max(ls)] if (hs and ls) else None
q7 = {}
for lbl, lo, hi in (("last14", ANCHOR - dt.timedelta(days=14), ANCHOR),
                    ("prev14", ANCHOR - dt.timedelta(days=28), ANCHOR - dt.timedelta(days=14)),
                    ("prev14b", ANCHOR - dt.timedelta(days=42), ANCHOR - dt.timedelta(days=28))):
    c, dd, rr = delta(cases, lo, hi), delta(deaths, lo, hi), delta(recov, lo, hi)
    q7[lbl] = {"cases": c, "deaths": dd, "recovered": rr,
               "deficit_share": (c - dd - rr) / c, "deaths_share": dd / c, "recov_share": rr / c}
D["Q7_recoveries"] = q7

OUT.write_text(json.dumps(D, indent=2, default=str))

# ------------------------------------------------------------------- console
print("Q1 2026-10-30: cases", q1["2026-10-30_cases_now"], " deaths", q1["2026-10-30_deaths_now"])
print("   implied-anchor match across all prior rounds:", q1["all_match"])
for r in q1["implied_anchors"]:
    print("   ", r["round"], r["anchor_date"],
          "cases", r["cases"]["implied_anchor"], "vs", r["cases"]["series_now"], r["cases"]["match"],
          "| deaths", r["deaths"]["implied_anchor"], "vs", r["deaths"]["series_now"], r["deaths"]["match"])
print("\nQ2 Saturday day-increment / prior-7d-mean: mean %.3f sd %.3f  (n=%d)"
      % (q2["saturday_cases_mean"], q2["saturday_cases_sd"], len(q2["saturdays"])))
print("   last 6 Saturdays:", [(x["date"][5:], round(x["cases_ratio"], 3)) for x in q2["saturdays"][-6:]])
print("   deaths Saturdays mean %.3f sd %.3f  last6 %s"
      % (q2["saturday_deaths_mean"], q2["saturday_deaths_sd"],
         [(x["date"][5:], round(x["deaths_ratio"],3)) for x in q2["saturdays"][-6:]]))
print("   last row as of each Tuesday pull: mean %.3f sd %.3f ; last 6 %s"
      % (q2["tuesday_lastrow_mean"], q2["tuesday_lastrow_sd"],
         [(x["last_row"][5:], round(x["cases_ratio"],3)) for x in q2["tuesday_lastrow_last6"]]))
print("\nQ3 growth-fit jackknife (cases):")
for W, v in q3.items():
    print(f"   W={W:>2}  r_full {v['r_full']:+.5f}  jk range [{v['jk_min']:+.5f},{v['jk_max']:+.5f}]"
          f"  sd {v['jk_sd']:.5f}  most influential drop {v['most_influential']['dropped'][5:]}"
          f" -> {v['most_influential']['r']:+.5f}")
print("\nQ4 weekly totals (anchor grid, oldest first):",
      [round(w["value"]) for w in D["Q4_weekly_logchange"]["weeks"]])
print("   week-on-week log changes sd %.4f ; last %.4f (z %.2f) ; %d of %d weeks were at least as negative"
      % (D["Q4_weekly_logchange"]["sd"], D["Q4_weekly_logchange"]["last"],
         D["Q4_weekly_logchange"]["last_z"], D["Q4_weekly_logchange"]["n_weeks_at_least_as_negative"],
         D["Q4_weekly_logchange"]["n"]))
print("   deaths: sd %.4f ; last %.4f (z %.2f) ; %d of %d at least as negative"
      % (D["Q4_weekly_logchange_deaths"]["sd"], D["Q4_weekly_logchange_deaths"]["last"],
         D["Q4_weekly_logchange_deaths"]["last_z"],
         D["Q4_weekly_logchange_deaths"]["n_weeks_at_least_as_negative"],
         D["Q4_weekly_logchange_deaths"]["n"]))
print("\nQ5 step test (recent k days vs the 14 days before them), cases/day:")
for k, v in q5.items():
    if k.startswith("z_"):
        continue
    print(f"   cut={k:>2}  recent {v['recent_per_day']:6.2f}  prior14 {v['prior14_per_day']:6.2f}"
          f"  ratio {v['ratio']:.4f}  log {v['log']:+.4f}")
print(f"   z at cut=12: Poisson {q5['z_at_cut12_poisson']:+.2f} ; quasi-Poisson phi=3 "
      f"{q5['z_at_cut12_quasi_phi3']:+.2f}")
print("\nQ6 bridge:", D["Q6_bridge"]["days"], " sundays:", D["Q6_bridge"]["n_sundays"])
print("\nQ7 outcome shares:")
for k, v in q7.items():
    print(f"   {k:>8}  cases {v['cases']:>4}  deaths {v['deaths']:>4} ({v['deaths_share']:.3f})"
          f"  recovered {v['recovered']:>4} ({v['recov_share']:.3f})  deficit {v['deficit_share']:.3f}")
print("\nwrote", OUT)
