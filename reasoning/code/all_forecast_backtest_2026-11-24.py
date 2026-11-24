#!/usr/bin/env python3
"""Scores the PREVIOUS round (2026-11-17) against what the repo series has since recorded,
using the SAME EWMA day-of-week profile the generator uses, and classifies the realised +1
block into that round's OWN turning-point regimes.  Also re-prints the full 16-round +1
calibration record computed by all_forecast_evidence_2026-11-24.py.
Run: python3 -I reasoning/code/all_forecast_backtest_2026-11-24.py"""
import csv, json, math, datetime as dt
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
CUTOFF = dt.date(2026, 11, 24)

rows = []
with open(ROOT/"data/processed/DRC_numerical_data_daily.csv") as f:
    for r in csv.DictReader(f):
        d = dt.date.fromisoformat(r["date"])
        if d > CUTOFF: continue
        def g(k):
            v = r.get(k, "")
            return int(v) if v not in ("", None) else None
        rows.append(dict(date=d, cases=g("national_cumulative_confirmed_cases"),
                         deaths=g("national_cumulative_confirmed_deaths")))
rows.sort(key=lambda r: r["date"])
obs = [r for r in rows if r["cases"] is not None]
ANCHOR_DATE = obs[-1]["date"]

def daily(metric):
    pts = [(r["date"], r[metric]) for r in rows if r[metric] is not None]
    out = {}
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        n = (d1-d0).days
        for j in range(1, n+1): out[d0+dt.timedelta(days=j)] = (v1-v0)/n
    return out
DC, DD = daily("cases"), daily("deaths")
DOW_HALFLIFE, DOW_WIN = 28.0, 112
def dow_mult(dmap):
    tot = [0.0]*7; wt = [0.0]*7
    for d, v in dmap.items():
        a = (ANCHOR_DATE-d).days
        if 0 <= a < DOW_WIN:
            w = 0.5**(a/DOW_HALFLIFE); tot[d.weekday()] += w*v; wt[d.weekday()] += w
    m = [tot[i]/wt[i] for i in range(7)]; gm = sum(m)/7
    return [x/gm for x in m]
MC, MD = dow_mult(DC), dow_mult(DD)
def blk(dmap, lo, hi):
    s = 0.0; d = lo
    while d <= hi: s += dmap.get(d, 0.0); d += dt.timedelta(days=1)
    return s
def expo(mult, lo, hi):
    s = 0.0; d = lo
    while d <= hi: s += mult[d.weekday()]; d += dt.timedelta(days=1)
    return s

# ---- the 2026-11-17 round's published +1 ------------------------------------------------
PRIOR = {}
with open(ROOT/"forecasts/all/numbers/2026-11-17_full.csv") as f:
    for r in csv.DictReader(f):
        if r["country"] == "DRC" and r["type"] == "new" and r["horizon"] == "+1":
            PRIOR[r["metric"]] = r
P_ANCHOR = dt.date(2026, 11, 14); P_HI = dt.date(2026, 11, 22)
P_LO = P_ANCHOR + dt.timedelta(days=1)
# that round's own turning-point frame (from reasoning/2026-11-17_all-forecast-full.md)
P_L0 = {"cases": 460.69, "deaths": 241.11}
P_GH = {"cases": 0.98629, "deaths": 1.00053}
P_, B_, Uu = math.log(1.075), 0.090, 0.040
print("=== scoring the 2026-11-17 round's +1 block (2026-11-15..11-22) ===")
for m, dmap, mult in (("cases", DC, MC), ("deaths", DD, MD)):
    obs_end = min(ANCHOR_DATE, P_HI)
    seen = blk(dmap, P_LO, obs_end)
    e_full = expo(mult, P_LO, P_HI); e_seen = expo(mult, P_LO, obs_end)
    scaled = seen*e_full/e_seen
    med = float(PRIOR[m]["median"]); lo = float(PRIOR[m]["lo90"]); hi = float(PRIOR[m]["hi90"])
    sd = (math.log(hi)-math.log(lo))/3.28971
    W = scaled*7.0/e_full
    c = math.log(W/P_L0[m]); mk = math.log(P_GH[m])
    if c > P_: reg = "reacceleration"
    elif c <= mk-B_: reg = "peak_decline"
    elif c <= min(mk+Uu, P_): reg = "continued_trend"
    else: reg = "plateau"
    print(f"  {m}: observed {seen:.0f} over {(obs_end-P_LO).days+1} of 8 days "
          f"(DOW exposure {e_seen:.3f} of {e_full:.3f}) -> scaled block {scaled:.1f}; "
          f"published median {med:.0f}, log err {math.log(scaled/med):+.4f}, "
          f"published log-sd {sd:.3f}, z {math.log(scaled/med)/sd:+.3f}, "
          f"inside 90% [{lo:.0f},{hi:.0f}]: {lo<=scaled<=hi}")
    print(f"     weekly-equivalent {W:.2f} vs that round's L0 {P_L0[m]:.2f} -> c={c:+.5f}; "
          f"m1={mk:+.5f}; realised regime = {reg}")

# ---- the full 16-round record -----------------------------------------------------------
ev = json.load(open(ROOT/"reasoning/code/_all_forecast_evidence_2026-11-24.json"))
print("\n=== +1 calibration record over every round whose +1 block is fully observed ===")
for m, s in ev["backtest_summary"].items():
    print(f"  {m}: n={s['n']}  mean log err {s['mean_log_err']:+.4f}  RMS log err {s['rms_log_err']:.3f}  "
          f"RMS(z) {s['rms_z']:.3f}  90% coverage {s['coverage90']:.4f}  "
          f"(last7 RMS(z) {s['rms_z_last7']:.3f}, last5 {s['rms_z_last5']:.3f})")
outs = [b for b in ev["backtest"] if not b["inside90"]]
print(f"  exceedances of the published 90% band: {len(outs)} of {len(ev['backtest'])} "
      + (", ".join(f"{b['round']}/{b['metric']} z={b['z']:+.2f}" for b in outs) if outs else ""))

# ---- spillover non-event ---------------------------------------------------------------
ug = [r for r in csv.DictReader(open(ROOT/"data/processed/uganda/numerical_data_uganda_cases.csv"))]
print("\n=== spillover scoring ===")
print(f"  Uganda cumulative confirmed (in-repo): {ug[-1]['cumulative_confirmed_cases']}, "
      f"last new confirmed case {max(r['date'] for r in ug if int(r['new_confirmed_cases'])>0)}")
print("  The 2026-11-17 round gave ANY_NEIGHBOUR imported_case by 2026-11-22 = 0.128 and "
      "Uganda 0.071.  No new confirmed BDBV case in any DRC land-border neighbour is recorded "
      "in the repo, and ECDC's 2026-11-19 update still lists Uganda at 20 cases with its "
      "outbreak declared over.  A non-event at p = 0.13 is nearly uninformative, so nothing "
      "is revised on it; lambda_U nevertheless falls mechanically because 386 more DRC cases "
      "accrued with zero events.")
