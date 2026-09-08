#!/usr/bin/env python3
"""Diagnostics for the 2026-09-08 four-week-ahead count forecast.

Reads ONLY in-repo processed data:
  data/processed/DRC_numerical_data_daily.csv
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
  data/processed/DRC_numerical_data_daily_metadata.json
"""
import csv, json, math, datetime as dt, os, statistics as st

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
D = lambda s: dt.date.fromisoformat(s)

def load_drc():
    rows = []
    with open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")) as f:
        for r in csv.DictReader(f):
            if not r.get("date"):
                continue
            def g(k):
                v = (r.get(k) or "").strip()
                return int(v) if v else None
            rows.append(dict(date=D(r["date"]),
                             C=g("national_cumulative_confirmed_cases"),
                             Dth=g("national_cumulative_confirmed_deaths"),
                             R=g("national_cumulative_recovered_cases"),
                             SUS=g("national_cumulative_suspected_cases"),
                             ISO=g("national_suspected_cases_in_isolation"),
                             UI=g("national_suspected_cases_under_investigation")))
    rows.sort(key=lambda x: x["date"])
    return rows

rows = load_drc()
print("DRC rows:", len(rows), "range", rows[0]["date"], "->", rows[-1]["date"])

# ---- integrity: monotonicity, C>=D, C>=R ----
def series(key):
    return [(r["date"], r[key]) for r in rows if r[key] is not None]

for key in ("C", "Dth", "R"):
    s = series(key)
    viol = [(a[0], a[1], b[0], b[1]) for a, b in zip(s, s[1:]) if b[1] < a[1]]
    print(f"  {key}: n={len(s)} head={s[-1]} monotonicity violations={len(viol)} {viol}")

bad = [(r["date"], r["C"], r["Dth"]) for r in rows if r["C"] is not None and r["Dth"] is not None and r["Dth"] > r["C"]]
print("  rows with D>C:", bad)
bad = [(r["date"], r["C"], r["R"]) for r in rows if r["C"] is not None and r["R"] is not None and r["R"] > r["C"]]
print("  rows with R>C:", bad)

# ---- daily increments (per-day rate across gaps) ----
print("\n--- last 45 days: cumulative, step, per-day rate ---")
sC = series("C"); sD = series("Dth"); sR = series("R")
def steps(s):
    out = []
    for (d0, v0), (d1, v1) in zip(s, s[1:]):
        n = (d1 - d0).days
        out.append((d1, n, v1 - v0, (v1 - v0) / n))
    return out
stC = steps(sC); stD = steps(sD)
mapC = {d: (n, inc, rate) for d, n, inc, rate in stC}
mapD = {d: (n, inc, rate) for d, n, inc, rate in stD}
for d, v in sC[-45:]:
    n, inc, rate = mapC.get(d, (None, None, None))
    dv = dict(sD).get(d)
    nd, incd, rated = mapD.get(d, (None, None, None))
    print(f"  {d} {d.strftime('%a')}  C={v:6d} dC={str(inc):>5} /{n}d rate={rate if rate is None else round(rate,1):>6}   "
          f"D={str(dv):>5} dD={str(incd):>4} rate={rated if rated is None else round(rated,1):>6}")

# ---- outlier scan on repaired/clean series ----
print("\n--- outlier scan (step rate > 3x local +/-4d median rate AND excess>100) ---")
for name, stx in (("cases", stC), ("deaths", stD)):
    rates = [r for *_, r in stx]
    flags = []
    for i, (d, n, inc, rate) in enumerate(stx):
        lo, hi = max(0, i - 4), min(len(stx), i + 5)
        loc = sorted(rates[lo:hi])
        med = st.median(loc)
        if med > 0 and rate > 3 * med and (rate - med) * n > 100:
            flags.append((d, n, inc, round(rate, 1), round(med, 1)))
    print(f"  {name}: {flags}")

# ---- weekly (Sunday-ending) totals from the cumulative ledger ----
print("\n--- Sunday-ending weekly increments (interpolated where a Sunday is missing) ---")
def interp(s, target):
    """linear interpolation of a cumulative series at date target; None if outside."""
    if target <= s[0][0] or target > s[-1][0]:
        if target == s[0][0]:
            return float(s[0][1])
        return None
    for (d0, v0), (d1, v1) in zip(s, s[1:]):
        if d0 <= target <= d1:
            if d1 == d0:
                return float(v0)
            return v0 + (v1 - v0) * ((target - d0).days / (d1 - d0).days)
    return None

sundays = []
d = D("2026-05-17")
while d <= rows[-1]["date"]:
    sundays.append(d)
    d += dt.timedelta(days=7)
print("  wk_end      C_interp  wk_new_C   D_interp  wk_new_D   CFR_wk(D/C)")
prevC = prevD = None
weeklyC = []; weeklyD = []
for s in sundays:
    c = interp(sC, s); dd = interp(sD, s)
    nc = None if (c is None or prevC is None) else c - prevC
    nd = None if (dd is None or prevD is None) else dd - prevD
    if nc is not None:
        weeklyC.append((s, nc)); weeklyD.append((s, nd))
    cf = None if (not nc or nd is None) else nd / nc
    print(f"  {s}  {('%8.1f'%c) if c else '      NA':>8}  {('%8.1f'%nc) if nc is not None else '      NA':>8}   "
          f"{('%8.1f'%dd) if dd else '      NA':>8}  {('%8.1f'%nd) if nd is not None else '      NA':>8}   {('%.3f'%cf) if cf else 'NA'}")
    prevC, prevD = c, dd

# ---- exact 7-day windows ending at the anchor (no interpolation) ----
print("\n--- exact 7-day windows anchored on 2026-09-05 (observed cumulatives only) ---")
dC = dict(sC); dD = dict(sD)
anchor = D("2026-09-05")
for k in range(0, 9):
    e = anchor - dt.timedelta(days=7 * k)
    s0 = e - dt.timedelta(days=7)
    if e in dC and s0 in dC:
        nc = dC[e] - dC[s0]
        nd = (dD[e] - dD[s0]) if (e in dD and s0 in dD) else None
        print(f"  {s0} -> {e}: cases +{nc:5d}   deaths +{nd if nd is not None else 'NA'}   "
              f"ratio D/C={(nd/nc):.3f}" if nd else f"  {s0} -> {e}: cases +{nc:5d}")

