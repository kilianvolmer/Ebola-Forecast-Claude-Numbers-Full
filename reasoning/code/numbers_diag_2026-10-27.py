#!/usr/bin/env python3.13
"""Series diagnostics for the DRC reported-confirmed numbers forecast, round 2026-10-27.

Reads ONLY data/processed/DRC_numerical_data_daily.csv (the reference series) and prints
the quantities quoted in reasoning/2026-10-27_numbers-forecast-full.md.
No value here is hand-typed; everything is computed from the series.
"""
import csv, json, math, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
CUTOFF = dt.date(2026, 10, 27)          # pipeline information cutoff == forecast_date
FORECAST_DATE = dt.date(2026, 10, 27)
RECLASS_DATE = dt.date(2026, 7, 22)     # single bulk reclassification in the record

def load():
    rows = []
    with open(SERIES) as f:
        for r in csv.DictReader(f):
            if r["nom"] != "DRC":
                continue
            d = dt.date.fromisoformat(r["date"])
            if d > CUTOFF:
                continue
            c = r["national_cumulative_confirmed_cases"].strip()
            k = r["national_cumulative_confirmed_deaths"].strip()
            rows.append((d, int(c) if c else None, int(k) if k else None))
    rows.sort()
    return rows

rows = load()
obs = [(d, c, k) for (d, c, k) in rows if c is not None and k is not None]
print(f"A. FRAME ------------------------------------------------------------")
print(f"   series rows (DRC, <= cutoff): {len(rows)}; rows with both metrics: {len(obs)}")
print(f"   first: {obs[0][0]}  {obs[0][1]}/{obs[0][2]}")
print(f"   last : {obs[-1][0]}  {obs[-1][1]}/{obs[-1][2]}")
ANCHOR_DATE, ANCHOR_C, ANCHOR_D = obs[-1]
print(f"   anchor_date = {ANCHOR_DATE}  cases {ANCHOR_C}  deaths {ANCHOR_D}"
      f"  cumulative reported ratio {ANCHOR_D/ANCHOR_C:.4f}")

# horizons: first four Sundays strictly after forecast_date
hs, d = [], FORECAST_DATE + dt.timedelta(days=1)
while len(hs) < 4:
    if d.weekday() == 6:
        hs.append(d)
        d += dt.timedelta(days=7)
    else:
        d += dt.timedelta(days=1)
print("   horizons:", [(h.isoformat(), (h - ANCHOR_DATE).days) for h in hs])

# ---- interpolated daily cumulative, for window arithmetic only (never touches the anchor)
dates = [r[0] for r in obs]
day0 = dates[0]
xs = np.array([(x - day0).days for x in dates], float)
cc = np.array([r[1] for r in obs], float)
dd = np.array([r[2] for r in obs], float)
grid = np.arange(0, (ANCHOR_DATE - day0).days + 1)
ci = np.interp(grid, xs, cc)
di = np.interp(grid, xs, dd)
def cum_on(date, arr=ci):
    return float(arr[(date - day0).days])
def win(date_end, n, arr=ci):
    """total over the n days ending date_end (inclusive)."""
    return cum_on(date_end, arr) - cum_on(date_end - dt.timedelta(days=n), arr)

print(f"\nB. REPORTED DAILY INCREMENTS, last 20 reported intervals -------------")
for i in range(max(1, len(obs) - 20), len(obs)):
    d1, c1, k1 = obs[i - 1]; d2, c2, k2 = obs[i]
    nd = (d2 - d1).days
    print(f"   {d1} -> {d2} ({nd}d): cases +{c2-c1:4d} ({(c2-c1)/nd:5.1f}/d)   "
          f"deaths +{k2-k1:3d} ({(k2-k1)/nd:5.1f}/d)   ratio {(k2-k1)/(c2-c1):.3f}")

print(f"\nC. TRAILING WINDOWS ENDING AT THE ANCHOR ({ANCHOR_DATE}) -------------")
trail = {}
for n in (7, 10, 14, 21, 28, 35, 42, 56):
    wc, wd = win(ANCHOR_DATE, n), win(ANCHOR_DATE, n, di)
    trail[n] = (wc, wd)
    print(f"   {n:2d}d: cases {wc:8.1f} ({wc/n:5.2f}/d)   deaths {wd:7.1f} ({wd/n:5.2f}/d)"
          f"   deaths/cases {wd/wc:.4f}")

print(f"\nD. ROLLING 7-DAY TOTALS, every day of the last 6 weeks ---------------")
for off in range(41, -1, -1):
    e = ANCHOR_DATE - dt.timedelta(days=off)
    print(f"   7d ending {e}: cases {win(e,7):7.1f}   deaths {win(e,7,di):6.1f}"
          f"   ratio {win(e,7,di)/win(e,7):.3f}")

print(f"\nE. ANCHOR-ALIGNED WEEKLY TOTALS (Sunday-ending, back 12 weeks) -------")
weeks = []
for j in range(11, -1, -1):
    e = ANCHOR_DATE - dt.timedelta(days=7 * j)
    wc, wd = win(e, 7), win(e, 7, di)
    weeks.append((e, wc, wd))
    print(f"   week ending {e}: cases {wc:7.1f}  deaths {wd:6.1f}  ratio {wd/wc:.3f}")
wc_arr = np.array([w[1] for w in weeks]); wd_arr = np.array([w[2] for w in weeks])
print(f"   4-week blocks: cases  {wc_arr[-8:-4].mean():.2f} -> {wc_arr[-4:].mean():.2f}"
      f"   factor/week {(wc_arr[-4:].mean()/wc_arr[-8:-4].mean())**0.25:.4f}")
print(f"   4-week blocks: deaths {wd_arr[-8:-4].mean():.2f} -> {wd_arr[-4:].mean():.2f}"
      f"   factor/week {(wd_arr[-4:].mean()/wd_arr[-8:-4].mean())**0.25:.4f}")

print(f"\nF. INTERVAL-CENSORED QUASI-POISSON GROWTH FITS (evaluated at anchor) --")
def qp_fit(metric_idx, window_days):
    """log-linear fit of reported increments over intervals, gap-aware, IRLS quasi-Poisson.
    Drops the 2026-07-22 bulk-reclassification interval. Returns (r/day, t-stat, n_int)."""
    lo = ANCHOR_DATE - dt.timedelta(days=window_days)
    pts = []
    for i in range(1, len(obs)):
        d1, d2 = obs[i-1][0], obs[i][0]
        if d2 <= lo or d2 > ANCHOR_DATE:
            continue
        if d1 < lo:                       # partial interval at the window edge: skip
            continue
        if d1 < RECLASS_DATE <= d2:
            continue
        y = obs[i][metric_idx] - obs[i-1][metric_idx]
        nd = (d2 - d1).days
        mid = (d1 - ANCHOR_DATE).days + nd / 2.0   # midpoint offset from anchor (negative)
        pts.append((mid, nd, float(y)))
    if len(pts) < 4:
        return None
    t = np.array([p[0] for p in pts]); n = np.array([p[1] for p in pts]); y = np.array([p[2] for p in pts])
    X = np.column_stack([np.ones_like(t), t])
    beta = np.array([math.log(max(y.sum() / n.sum(), 1e-6)), 0.0])
    for _ in range(60):
        eta = X @ beta + np.log(n)
        mu = np.exp(np.clip(eta, -30, 30))
        W = np.diag(mu)
        z = (X @ beta) + (y - mu) / np.maximum(mu, 1e-9)
        A = X.T @ W @ X
        b = X.T @ W @ z
        new = np.linalg.solve(A + 1e-10 * np.eye(2), b)
        if np.max(np.abs(new - beta)) < 1e-11:
            beta = new; break
        beta = new
    eta = X @ beta + np.log(n); mu = np.exp(eta)
    pear = ((y - mu) ** 2 / np.maximum(mu, 1e-9)).sum()
    phi = pear / max(len(y) - 2, 1)
    cov = np.linalg.inv(X.T @ np.diag(mu) @ X) * phi
    se = math.sqrt(max(cov[1, 1], 1e-18))
    return beta[1], beta[1] / se, len(y), math.exp(beta[0])

fits = {}
for n in (10, 14, 17, 21, 24, 28, 35, 42, 56):
    fc = qp_fit(1, n); fd = qp_fit(2, n)
    fits[n] = {"cases": fc, "deaths": fd}
    if fc:
        print(f"   {n:2d}d  cases r={fc[0]:+.5f}/d  wk x{math.exp(7*fc[0]):.4f}  t={fc[1]:+.2f}  "
              f"(n={fc[2]}, level {fc[3]:.2f}/d)   |  deaths r={fd[0]:+.5f}/d  wk x{math.exp(7*fd[0]):.4f}  t={fd[1]:+.2f}")

print(f"\nG. LOG-LINEAR REGRESSION ON SUNDAY-ENDING WEEKLY TOTALS ---------------")
for nw in (3, 4, 5, 6, 7, 8, 10, 12):
    y = wc_arr[-nw:]; x = np.arange(nw, dtype=float)
    b = np.polyfit(x, np.log(y), 1)
    resid = np.log(y) - np.polyval(b, x)
    sd = resid.std(ddof=2) if nw > 2 else float('nan')
    yd = wd_arr[-nw:]
    bd = np.polyfit(x, np.log(yd), 1)
    rd = np.log(yd) - np.polyval(bd, x)
    sdd = rd.std(ddof=2) if nw > 2 else float('nan')
    print(f"   last {nw:2d} weeks: cases x{math.exp(b[0]):.4f}/wk  log-sd {sd:.3f}   "
          f"deaths x{math.exp(bd[0]):.4f}/wk  log-sd {sdd:.3f}")

print(f"\nH. DISPERSION OF 1-DAY INCREMENTS ------------------------------------")
for n in (14, 21, 28, 35):
    vals_c, vals_d = [], []
    for i in range(1, len(obs)):
        d1, d2 = obs[i-1][0], obs[i][0]
        if (d2 - d1).days != 1 or (ANCHOR_DATE - d2).days >= n or d2 > ANCHOR_DATE:
            continue
        if d1 < RECLASS_DATE <= d2:
            continue
        vals_c.append(obs[i][1] - obs[i-1][1]); vals_d.append(obs[i][2] - obs[i-1][2])
    for nm, v in (("cases", vals_c), ("deaths", vals_d)):
        a = np.array(v, float)
        if len(a) < 4: continue
        m, var = a.mean(), a.var(ddof=1)
        k = m * m / max(var - m, 1e-9)
        print(f"   last {n:2d}d {nm:6s}: n={len(a):2d} mean {m:6.2f} var {var:7.2f} -> NB k={k:7.1f}")

print(f"\nI. DEATH:CASE RATIO, trailing windows and recent weeks ----------------")
for n in (7, 10, 14, 21, 28, 35, 42, 56):
    print(f"   {n:2d}d: {trail[n][1]/trail[n][0]:.4f}")
print(f"   cumulative: {ANCHOR_D/ANCHOR_C:.4f}")
print("   last 10 Sunday weeks:", " ".join(f"{w[2]/w[1]:.3f}" for w in weeks[-10:]))

print(f"\nJ. BULK-DUMP / ARTEFACT SCAN -----------------------------------------")
for i in range(1, len(obs)):
    d1, c1, k1 = obs[i-1]; d2, c2, k2 = obs[i]
    nd = (d2 - d1).days
    per = (c2 - c1) / nd
    prev = [ (obs[j][1]-obs[j-1][1])/((obs[j][0]-obs[j-1][0]).days) for j in range(max(1,i-10), i) ]
    if not prev: continue
    med = float(np.median(prev))
    if med > 5 and per > 3 * med:
        print(f"   {d2}: +{c2-c1} cases over {nd}d ({per:.0f}/d) vs trailing median {med:.0f}/d"
              f"   deaths +{k2-k1} (share {(k2-k1)/(c2-c1):.3f})")

print(f"\nK. REPORTING GAPS -----------------------------------------------------")
gaps = []
for i in range(1, len(obs)):
    nd = (obs[i][0] - obs[i-1][0]).days
    if nd > 1:
        gaps.append((obs[i-1][0], obs[i][0], nd - 1))
print(f"   {len(gaps)} gaps in the record:", gaps)
for n in (14, 28, 60, 90):
    span = [d for d in (ANCHOR_DATE - dt.timedelta(days=j) for j in range(n)) ]
    have = set(d for d, _, _ in obs)
    miss = sum(1 for d in span if d not in have)
    print(f"   last {n:3d} days: {miss} unreported ({miss/n:.0%})")
sundays = [d for d in (day0 + dt.timedelta(days=int(g)) for g in grid) if d.weekday() == 6]
have = set(d for d, _, _ in obs)
print(f"   Sundays reported: {sum(1 for s in sundays if s in have)}/{len(sundays)} over the record; "
      f"last 90 d: {sum(1 for s in sundays if s in have and (ANCHOR_DATE-s).days<90)}/"
      f"{sum(1 for s in sundays if (ANCHOR_DATE-s).days<90)}")

out = {
    "anchor_date": ANCHOR_DATE.isoformat(), "anchor_cases": ANCHOR_C, "anchor_deaths": ANCHOR_D,
    "horizons": [h.isoformat() for h in hs],
    "days_from_anchor": [(h - ANCHOR_DATE).days for h in hs],
    "trailing": {str(n): {"cases": trail[n][0], "deaths": trail[n][1]} for n in trail},
    "qp_fits": {str(n): {"cases_r": fits[n]["cases"][0] if fits[n]["cases"] else None,
                          "cases_t": fits[n]["cases"][1] if fits[n]["cases"] else None,
                          "deaths_r": fits[n]["deaths"][0] if fits[n]["deaths"] else None}
                 for n in fits},
    "weeks": [[w[0].isoformat(), w[1], w[2]] for w in weeks],
}
(REPO / "reasoning/code/numbers_diag_2026-10-27.json").write_text(json.dumps(out, indent=1))
print("\nwrote reasoning/code/numbers_diag_2026-10-27.json")
