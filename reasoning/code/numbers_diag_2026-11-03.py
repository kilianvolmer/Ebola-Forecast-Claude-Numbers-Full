#!/usr/bin/env python3.13
"""Window-length and reporting-artefact diagnostics, round 2026-11-03.

A. trailing-window mean daily reported rates (cases, deaths) for W = 5..28
B. deaths/cases ratio by trailing window length
C. weekday profile of reported daily increments (last 56 days)
D. true-Sunday weekly totals (the grid horizons +2..+4 live on)
E. interval-censored quasi-Poisson growth fits over several windows
F. dispersion of daily increments by window
G. bulk-dump scan over the whole record
H. reporting-gap census
"""
import csv, math, datetime as dt, json
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
CUTOFF = dt.date(2026, 11, 3)
ANCHOR = dt.date(2026, 10, 31)

cases, deaths = {}, {}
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

out = {}

def rate(series, W):
    """mean reported units/day over the W days ending at ANCHOR, using the
    last reported value on/before each endpoint (gap-aware)."""
    hi = max(d for d in series if d <= ANCHOR)
    lo_t = ANCHOR - dt.timedelta(days=W)
    lo = max(d for d in series if d <= lo_t)
    span = (hi - lo).days
    return (series[hi] - series[lo]) / span, span, lo.isoformat(), hi.isoformat()

print("A. trailing-window mean daily rates at anchor", ANCHOR)
print(f"{'W':>3} {'cases/day':>10} {'span':>5} {'deaths/day':>11} {'span':>5} {'ratio':>7}")
A = {}
for W in range(5, 29):
    rc, sc, _, _ = rate(cases, W)
    rd, sd_, _, _ = rate(deaths, W)
    A[W] = {"cases_per_day": rc, "cases_span": sc, "deaths_per_day": rd,
            "deaths_span": sd_, "ratio": rd / rc}
    print(f"{W:>3} {rc:>10.4f} {sc:>5} {rd:>11.4f} {sd_:>5} {rd/rc:>7.4f}")
out["A_window_rates"] = A

print("\nB. deaths/cases ratio by trailing window (same-window, no lag)")
out["B_ratio_by_window"] = {W: A[W]["ratio"] for W in A}

print("\nC. weekday profile of daily increments (last 56 days, single-day gaps only)")
wd_c = {i: [] for i in range(7)}
wd_d = {i: [] for i in range(7)}
ds = sorted(d for d in cases if ANCHOR - dt.timedelta(days=56) <= d <= ANCHOR)
for a, b in zip(ds, ds[1:]):
    if (b - a).days == 1:
        wd_c[b.weekday()].append(cases[b] - cases[a])
dsd = sorted(d for d in deaths if ANCHOR - dt.timedelta(days=56) <= d <= ANCHOR)
for a, b in zip(dsd, dsd[1:]):
    if (b - a).days == 1:
        wd_d[b.weekday()].append(deaths[b] - deaths[a])
names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
C = {}
allc = [x for v in wd_c.values() for x in v]
alld = [x for v in wd_d.values() for x in v]
gmc, gmd = np.mean(allc), np.mean(alld)
for i in range(7):
    c = wd_c[i]; d_ = wd_d[i]
    C[names[i]] = {"n_cases": len(c), "mean_cases": float(np.mean(c)) if c else None,
                   "rel_cases": float(np.mean(c) / gmc) if c else None,
                   "n_deaths": len(d_), "mean_deaths": float(np.mean(d_)) if d_ else None,
                   "rel_deaths": float(np.mean(d_) / gmd) if d_ else None}
    print(f"  {names[i]}  cases n={len(c):>2} mean={np.mean(c) if c else 0:>6.2f} "
          f"rel={np.mean(c)/gmc if c else 0:>5.3f} | deaths n={len(d_):>2} "
          f"mean={np.mean(d_) if d_ else 0:>6.2f} rel={np.mean(d_)/gmd if d_ else 0:>5.3f}")
out["C_weekday"] = C
out["C_grand_mean_cases"] = float(gmc); out["C_grand_mean_deaths"] = float(gmd)

print("\nD. true-Sunday weekly totals (grid for +2..+4)")
D = []
for k in range(10):
    hi = dt.date(2026, 11, 1) - dt.timedelta(days=7 * k)
    lo = hi - dt.timedelta(days=7)
    if hi in cases and lo in cases and hi in deaths and lo in deaths:
        D.append({"week_end": hi.isoformat(), "cases": cases[hi] - cases[lo],
                  "deaths": deaths[hi] - deaths[lo],
                  "ratio": (deaths[hi] - deaths[lo]) / (cases[hi] - cases[lo])})
for row in D:
    print("  ", row)
out["D_sunday_weeks"] = D

print("\nE. interval-censored quasi-Poisson growth fits (log-link on daily rate)")
def qp_fit(series, W):
    """Fit log(mu_t) = a + r*t to the observed interval increments over the last W days,
    treating each reported interval as its own exposure (interval-censored Poisson)."""
    ds_ = sorted(d for d in series if ANCHOR - dt.timedelta(days=W) <= d <= ANCHOR)
    iv = []
    for a, b in zip(ds_, ds_[1:]):
        n = (b - a).days
        mid = (b - ANCHOR).days - (n - 1) / 2.0     # midpoint in days before anchor (<=0)
        iv.append((mid, n, series[b] - series[a]))
    if len(iv) < 4:
        return None
    r = 0.0; a0 = math.log(max(sum(y for _, _, y in iv) / sum(n for _, n, _ in iv), 1e-6))
    for _ in range(300):                       # Newton/IRLS on (a, r)
        g = np.zeros(2); H = np.zeros((2, 2))
        for mid, n, y in iv:
            mu = n * math.exp(a0 + r * mid)
            g += np.array([y - mu, mid * (y - mu)])
            H += np.array([[mu, mid * mu], [mid * mu, mid * mid * mu]])
        try:
            step = np.linalg.solve(H, g)
        except np.linalg.LinAlgError:
            break
        a0 += step[0]; r += step[1]
        if max(abs(step)) < 1e-12:
            break
    # quasi-Poisson dispersion and se(r)
    chi2 = 0.0
    for mid, n, y in iv:
        mu = n * math.exp(a0 + r * mid)
        chi2 += (y - mu) ** 2 / mu
    phi = chi2 / max(len(iv) - 2, 1)
    cov = np.linalg.inv(H) * phi
    return {"n_intervals": len(iv), "r_per_day": r, "se_r": float(math.sqrt(max(cov[1, 1], 0))),
            "phi": phi, "weekly_factor": math.exp(7 * r), "rate_at_anchor": math.exp(a0)}

E = {}
for W in (10, 14, 21, 28, 42, 56):
    E[f"cases_{W}d"] = qp_fit(cases, W)
    E[f"deaths_{W}d"] = qp_fit(deaths, W)
    fc, fd = E[f"cases_{W}d"], E[f"deaths_{W}d"]
    print(f"  W={W:>2}  cases r={fc['r_per_day']:+.6f} (se {fc['se_r']:.6f}, wk x{fc['weekly_factor']:.4f}, phi {fc['phi']:.2f})"
          f"  |  deaths r={fd['r_per_day']:+.6f} (se {fd['se_r']:.6f}, wk x{fd['weekly_factor']:.4f}, phi {fd['phi']:.2f})")
out["E_growth_fits"] = E

print("\nF. dispersion of daily increments (NegBin k per day)")
F = {}
for W in (14, 21, 28, 35):
    for nm, s in (("cases", cases), ("deaths", deaths)):
        ds_ = sorted(d for d in s if ANCHOR - dt.timedelta(days=W) <= d <= ANCHOR)
        v = [s[b] - s[a] for a, b in zip(ds_, ds_[1:]) if (b - a).days == 1]
        if len(v) < 5:
            continue
        mu = float(np.mean(v)); var = float(np.var(v, ddof=1))
        k = mu * mu / (var - mu) if var > mu else None
        F[f"{nm}_{W}d"] = {"n": len(v), "mean": mu, "var": var, "k": k}
        print(f"  {nm:>6} W={W:>2} n={len(v):>2} mean={mu:>6.2f} var={var:>7.2f} k={k if k else float('inf'):>8.2f}")
out["F_dispersion"] = F

print("\nG. bulk-dump scan (daily increment > 3x trailing-14d mean, whole record)")
G = []
ds_ = sorted(cases)
for i, (a, b) in enumerate(zip(ds_, ds_[1:])):
    n = (b - a).days
    inc = (cases[b] - cases[a]) / n
    win = [ (cases[y]-cases[x])/ (y-x).days for x, y in zip(ds_[max(0,i-14):i], ds_[max(1,i-13):i+1]) ]
    if len(win) >= 7:
        m = float(np.mean(win))
        if m > 0 and inc > 3 * m:
            G.append({"date": b.isoformat(), "per_day": inc, "trailing_mean": m, "ratio": inc / m})
for row in G:
    print("  ", row)
out["G_dumps"] = G

print("\nH. reporting-gap census")
H = {"missing_case_days": [], "missing_death_days": []}
d0 = min(cases); 
for off in range((ANCHOR - d0).days + 1):
    d = d0 + dt.timedelta(days=off)
    if d not in cases: H["missing_case_days"].append(d.isoformat())
    if d not in deaths: H["missing_death_days"].append(d.isoformat())
for nm in H:
    last30 = [x for x in H[nm] if x >= (ANCHOR - dt.timedelta(days=30)).isoformat()]
    last90 = [x for x in H[nm] if x >= (ANCHOR - dt.timedelta(days=90)).isoformat()]
    print(f"  {nm}: total {len(H[nm])}, last90 {len(last90)}, last30 {len(last30)} -> {last30}")
    out[f"H_{nm}_last90"] = last90
# Sunday reporting rate
sundays = [d for d in (d0 + dt.timedelta(days=i) for i in range((ANCHOR-d0).days+1)) if d.weekday() == 6]
rep = sum(1 for d in sundays if d in cases)
print(f"  Sundays with a case report: {rep}/{len(sundays)}; last 12 Sundays: "
      f"{sum(1 for d in sundays[-12:] if d in cases)}/12")
out["H_sunday_report_rate"] = [rep, len(sundays)]

(REPO / "reasoning/code/numbers_diag_2026-11-03.json").write_text(json.dumps(out, indent=2, default=str))
print("\nwrote numbers_diag_2026-11-03.json")
