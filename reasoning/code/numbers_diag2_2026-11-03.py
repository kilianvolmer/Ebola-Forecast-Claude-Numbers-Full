#!/usr/bin/env python3.13
"""Round-specific checks, 2026-11-03.
I.  lag-1 autocorrelation of daily increments (reporting-pair / catch-up artefact)
J.  is the FINAL reported day systematically low?  (pseudo right-truncation test)
K.  two-Sunday effect in the +1 (8-day) bridging window
L.  deaths/cases ratio trend on the Sunday grid, detrended log-sd (for RHO_EPS_SD)
M.  provincial decomposition from UKHSA weeks 41/42/43 (web, cited) vs national series
"""
import csv, math, datetime as dt, json
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
CUTOFF, ANCHOR = dt.date(2026, 11, 3), dt.date(2026, 10, 31)
cases, deaths = {}, {}
with (REPO / "data/processed/DRC_numerical_data_daily.csv").open() as fh:
    for r in csv.DictReader(fh):
        if r["nom"] != "DRC": continue
        d = dt.date.fromisoformat(r["date"])
        if d > CUTOFF: continue
        if r["national_cumulative_confirmed_cases"].strip(): cases[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip(): deaths[d] = int(r["national_cumulative_confirmed_deaths"])
out = {}

def inc1(series, start):
    ds = sorted(d for d in series if start <= d <= ANCHOR)
    return [(b, series[b] - series[a]) for a, b in zip(ds, ds[1:]) if (b - a).days == 1]

print("I. lag-1 autocorrelation of daily increments")
for nm, s in (("cases", cases), ("deaths", deaths)):
    for W in (28, 56, 84):
        v = [x for _, x in inc1(s, ANCHOR - dt.timedelta(days=W))]
        if len(v) < 10: continue
        a = np.array(v, float); a = a - a.mean()
        ac1 = float((a[:-1] * a[1:]).sum() / (a * a).sum())
        se = 1 / math.sqrt(len(v))
        print(f"  {nm:>6} W={W:>2} n={len(v):>2} rho1={ac1:+.3f} (se~{se:.3f})"
              f"{'  <-- significant' if abs(ac1) > 2*se else ''}")
        out[f"I_ac1_{nm}_{W}"] = ac1

print("\nJ. is the final reported day of a window systematically low?")
# For every day t in the last 90 days, compare increment(t) with the mean of the 7 days BEFORE t.
rat = []
ds = sorted(d for d in cases if d >= ANCHOR - dt.timedelta(days=90))
for i in range(8, len(ds)):
    b, a = ds[i], ds[i-1]
    if (b - a).days != 1: continue
    win = [cases[y] - cases[x] for x, y in zip(ds[i-8:i-1], ds[i-7:i]) if (y - x).days == 1]
    if len(win) < 5: continue
    m = float(np.mean(win))
    if m > 0: rat.append((b, (cases[b] - cases[a]) / m))
arr = np.array([r for _, r in rat])
print(f"  n={len(arr)}  mean ratio(day / prior-7d mean) = {arr.mean():.4f}  sd={arr.std(ddof=1):.4f}")
print(f"  anchor day 2026-10-31 ratio = {[r for d,r in rat if d==ANCHOR][0]:.4f}")
last3 = [r for d, r in rat if d >= ANCHOR - dt.timedelta(days=2)]
print(f"  last 3 days ratios = {[round(x,3) for x in last3]}  mean={np.mean(last3):.4f}")
out["J_mean_ratio"] = float(arr.mean()); out["J_last3"] = [float(x) for x in last3]

print("\nK. two-Sunday effect in the 8-day +1 window (2026-11-01 Sun .. 2026-11-08 Sun)")
# weekday relatives from diag C, recomputed here over 56 days
rel = {}
for nm, s in (("cases", cases), ("deaths", deaths)):
    v = inc1(s, ANCHOR - dt.timedelta(days=56))
    g = float(np.mean([x for _, x in v]))
    rel[nm] = {}
    for wd in range(7):
        xs = [x for d, x in v if d.weekday() == wd]
        rel[nm][wd] = float(np.mean(xs)) / g if xs else 1.0
    # 8-day window = all 7 weekdays + one extra Sunday(6)
    mult8 = (7 + rel[nm][6]) / 7.0
    print(f"  {nm:>6}: Sunday relative = {rel[nm][6]:.4f};  8-day/7-day multiplier = {mult8:.4f}"
          f"  (naive 8/7 = {8/7:.4f}; excess {100*(mult8/(8/7)-1):+.2f}%)")
    out[f"K_mult8_{nm}"] = mult8
    out[f"K_sunday_rel_{nm}"] = rel[nm][6]
out["K_weekday_rel"] = {k: {str(i): v[i] for i in v} for k, v in rel.items()}

print("\nL. deaths/cases ratio, Sunday weeks: trend and detrended log-sd")
weeks = []
for k in range(10):
    hi = dt.date(2026, 11, 1) - dt.timedelta(days=7*k); lo = hi - dt.timedelta(days=7)
    if hi in cases and lo in cases and hi in deaths and lo in deaths:
        weeks.append((hi, (deaths[hi]-deaths[lo]) / (cases[hi]-cases[lo])))
weeks.reverse()
for n in (4, 6, 8, 9):
    w = weeks[-n:]
    y = np.array([math.log(r) for _, r in w]); x = np.arange(len(y), dtype=float)
    b = float(np.polyfit(x, y, 1)[0]); resid = y - np.polyval(np.polyfit(x, y, 1), x)
    sd = float(np.sqrt((resid**2).sum() / (len(y)-2)))
    print(f"  last {n} Sunday weeks: slope {b:+.4f}/week  detrended log-sd {sd:.4f}  pooled ratio ", end="")
    # pooled
    num = den = 0
    for k in range(1, n + 1):          # k=0 would be the incomplete week ending 2026-11-01
        hi = dt.date(2026, 11, 1) - dt.timedelta(days=7*k); lo = hi - dt.timedelta(days=7)
        num += deaths[hi]-deaths[lo]; den += cases[hi]-cases[lo]
    print(f"{num/den:.4f}")
    out[f"L_sunday_{n}"] = {"slope_per_week": b, "detrended_logsd": sd, "pooled": num/den}
print("  Sunday-week ratios oldest->newest:", [round(r, 4) for _, r in weeks])
out["L_sunday_ratios"] = [[d.isoformat(), r] for d, r in weeks]

# Saturday-grid (anchor-aligned) ratio, which is what the trailing windows see
sat = []
for k in range(8):
    hi = ANCHOR - dt.timedelta(days=7*k); lo = hi - dt.timedelta(days=7)
    if hi in cases and lo in cases and hi in deaths and lo in deaths:
        sat.append((hi, (deaths[hi]-deaths[lo])/(cases[hi]-cases[lo])))
print("  Saturday-week ratios newest->oldest:", [round(r, 4) for _, r in sat])
out["L_saturday_ratios"] = [[d.isoformat(), r] for d, r in sat]

print("\nM. provincial decomposition (UKHSA weeks 41/42/43 -- web source, cited in the write-up)")
prov = {  # cumulative confirmed cases / deaths as printed by UKHSA, by data-as-of date
    "2026-10-11": {"Ituri": (6695, 3099), "North Kivu": (1911, 1092), "Haut-Uele": (383, 162), "national": (9066, 4381)},
    "2026-10-18": {"Ituri": (6960, 3217), "North Kivu": (2084, 1176), "Haut-Uele": (415, 177), "national": (9552, 4602)},
    "2026-10-25": {"Ituri": (7211, 3370), "North Kivu": (2309, 1293), "Haut-Uele": (436, 190), "national": (10060, 4887)},
}
# check the national figures against the in-repo series
for d, p in prov.items():
    dd = dt.date.fromisoformat(d)
    print(f"  {d}: UKHSA national {p['national']}  | in-repo series ({cases[dd]}, {deaths[dd]})"
          f"  {'MATCH' if p['national'] == (cases[dd], deaths[dd]) else 'DISAGREE'}")
ks = sorted(prov)
M = {}
for a, b in zip(ks, ks[1:]):
    row = {}
    for k in ("Ituri", "North Kivu", "Haut-Uele", "national"):
        row[k] = (prov[b][k][0]-prov[a][k][0], prov[b][k][1]-prov[a][k][1])
    row["other5"] = (row["national"][0]-row["Ituri"][0]-row["North Kivu"][0]-row["Haut-Uele"][0],
                     row["national"][1]-row["Ituri"][1]-row["North Kivu"][1]-row["Haut-Uele"][1])
    M[f"{a}->{b}"] = row
    print(f"  week {a}->{b}: " + "  ".join(f"{k} +{v[0]}c/+{v[1]}d" for k, v in row.items()))
out["M_provincial_weekly"] = {k: {kk: list(vv) for kk, vv in v.items()} for k, v in M.items()}

(REPO / "reasoning/code/numbers_diag2_2026-11-03.json").write_text(json.dumps(out, indent=2, default=str))
print("\nwrote numbers_diag2_2026-11-03.json")
