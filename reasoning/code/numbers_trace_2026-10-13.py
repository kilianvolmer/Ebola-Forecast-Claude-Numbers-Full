#!/usr/bin/env python3
"""Traceability dump for reasoning/2026-10-13_numbers-forecast-full.md."""
import csv, datetime, importlib.util, json, math, os
import numpy as np

HERE = "/home/user/Ebola-Forecast-Claude-Numbers-Full/reasoning/code"
ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
spec = importlib.util.spec_from_file_location("nm", os.path.join(HERE, "numbers_model_2026-10-13.py"))
nm = importlib.util.module_from_spec(spec); spec.loader.exec_module(nm)

P = dict(nm.PARAMS)
obs = nm.load_series(datetime.date(2026, 10, 13))
ad, A_C, A_D, hz = nm.frame(obs, datetime.date(2026, 10, 13))
est = nm.estimate(obs, ad, P)
sim = nm.simulate(est, ad, hz, P)

print("=" * 90)
print("1. BAND WIDTHS AND SHAPE")
print("=" * 90)
for lab, arr in (("cases new", sim["new_c"]), ("deaths new", sim["new_d"]),
                 ("cases cum", sim["cum_c"]), ("deaths cum", sim["cum_d"])):
    out = []
    for i in range(4):
        lo, md, hi = np.percentile(arr[:, i], [5, 50, 95])
        sd = (math.log(hi) - math.log(lo)) / (2 * 1.6449)
        out.append(f"+{i+1}: [{lo:.0f},{hi:.0f}] med {md:.0f} logsd {sd:.3f} ratio x{lo/md:.2f}..x{hi/md:.2f}")
    print(f"  {lab:>11}: " + "\n               ".join(out))

print()
print("=" * 90)
print("2. DEPENDENCE BETWEEN HORIZONS (Spearman rank corr of simulated new cases)")
print("=" * 90)
R = np.argsort(np.argsort(sim["new_c"], axis=0), axis=0).astype(float)
C = np.corrcoef(R.T)
for i in range(4):
    print("   " + "  ".join(f"{C[i,j]:+.3f}" for j in range(4)))
print("  corr(new cases, new deaths) within window:",
      [round(float(np.corrcoef(sim['new_c'][:, i], sim['new_d'][:, i])[0, 1]), 3) for i in range(4)])

print()
print("=" * 90)
print("3. THIS ROUND vs THE 2026-10-06 ROUND AT OVERLAPPING HORIZON DATES")
print("=" * 90)
prev = {}
with open(os.path.join(ROOT, "forecasts/numbers/2026-10-06_full.csv")) as f:
    for r in csv.DictReader(f):
        prev[(r["metric"], r["type"], r["horizon_date"])] = r
cur = {}
with open(os.path.join(ROOT, "forecasts/numbers/2026-10-13_full.csv")) as f:
    for r in csv.DictReader(f):
        cur[(r["metric"], r["type"], r["horizon_date"])] = r
for k in sorted(set(prev) & set(cur), key=lambda x: (x[0], x[1], x[2])):
    a, b = float(prev[k]["median"]), float(cur[k]["median"])
    print(f"  {k[0]:>6} {k[1]:>10} {k[2]}:  prior {a:>8.0f}  ->  now {b:>8.0f}   ({b-a:+.0f})")

print()
print("=" * 90)
print("4. FRACTION OF PATHS THAT DECLINE / GROW ACROSS THE WINDOW")
print("=" * 90)
w4 = sim["new_c"][:, 3]
w2 = sim["new_c"][:, 1]
print(f"  P(+4 weekly new cases < +2 weekly new cases) = {float(np.mean(w4 < w2)):.3f}")
print(f"  P(+4 weekly new cases < 350)                 = {float(np.mean(w4 < 350)):.3f}")
print(f"  P(+4 weekly new cases > 600)                 = {float(np.mean(w4 > 600)):.3f}")
print(f"  P(cum cases on 2026-11-08 > 11000)           = {float(np.mean(sim['cum_c'][:,3] > 11000)):.3f}")
print(f"  P(cum cases on 2026-11-08 > 12000)           = {float(np.mean(sim['cum_c'][:,3] > 12000)):.3f}")
print(f"  P(cum deaths on 2026-11-08 > 5500)           = {float(np.mean(sim['cum_d'][:,3] > 5500)):.3f}")
print(f"  implied median cumulative CFR on 2026-11-08  = "
      f"{float(np.median(sim['cum_d'][:,3]))/float(np.median(sim['cum_c'][:,3])):.4f}")
