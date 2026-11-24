#!/usr/bin/env python3.13
"""Prints, term by term, every arithmetic line quoted in the 2026-11-24 reasoning file, plus
the pro-rated score of the 2026-11-17 round against what has since been reported."""
import csv, datetime as dt, importlib.util, math
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location("m", REPO / "reasoning/code/numbers_model_2026-11-24.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
P = M.PARAMS
fr = M.frame(dt.date(2026, 11, 24), cutoff=dt.date(2026, 11, 24))
est = M.estimate(fr)

print("=== r_fit: weighted mean of the six quasi-Poisson fits ===")
tot = 0.0
for W, w in P["GROWTH_WEIGHTS"].items():
    r = est["growth_fits"][W]; tot += w * r
    print(f"  {w:.2f} x ({r:+.6f}) = {w*r:+.9f}")
print(f"  r_fit = {tot:+.9f} /day   (weekly x{math.exp(7*tot):.5f})")
r0 = (1 - P["GROWTH_PERSISTENCE_WEIGHT"]) * tot
print(f"  r0 = (1 - {P['GROWTH_PERSISTENCE_WEIGHT']}) x r_fit = {1-P['GROWTH_PERSISTENCE_WEIGHT']:.2f} x "
      f"({tot:+.9f}) = {r0:+.9f} /day   (weekly x{math.exp(7*r0):.5f})")

print("\n=== r_fit under the rejected robustness variant (drop most influential day) ===")
tot2 = 0.0
for W, w in P["GROWTH_WEIGHTS"].items():
    r = M._qp_growth_drop_influential(fr["cases"], fr["anchor_date"], W, est["growth_fits"][W])
    tot2 += w * r
    print(f"  W={W:>2}  {est['growth_fits'][W]:+.6f} -> {r:+.6f}")
print(f"  r_fit(robust) = {tot2:+.9f} /day  (vs {tot:+.9f} shipped)")

print("\n=== L0: trailing-window rates re-centred to the anchor at r0 ===")
s = 0.0
for W, d in sorted(est["level_windows"].items()):
    f = math.exp(r0 * W / 2.0)
    s += d["weight"] * d["recentred"]
    print(f"  {W:>2} d: raw {d['raw']:8.4f} x exp(r0*{W}/2)={f:.6f} -> {d['recentred']:8.4f}"
          f"  x {d['weight']:.2f} = {d['weight']*d['recentred']:8.5f}")
print(f"  L0 = {s:.5f} cases/day  = {s*7:.2f} per week")
wk = [446, 438, 464]
print(f"  check: last three anchor-grid weeks {wk}, mean {np.mean(wk):.1f};  L0*7 / mean = {s*7/np.mean(wk):.4f}")
print(f"         L0*7 / last week (446) = {s*7/446:.4f}")

print("\n=== rho: weighted straddle of the same-window ratios ===")
rs = 0.0
for W, w in P["RHO_WEIGHTS"].items():
    v = est["rho_windows"][W]; rs += w * v
    print(f"  {w:.2f} x {v:.6f} = {w*v:.6f}")
print(f"  rho = {rs:.6f}  (x RHO_ADJ = {P['RHO_ADJ']:.3f} -> {est['rho']:.6f})")
print(f"  rho x L0 = {est['rho']*est['L0']:.3f} deaths/day = {est['rho']*est['L0']*7:.1f} per week")
print(f"  cumulative confirmed CFR for context: {fr['anchor_deaths']}/{fr['anchor_cases']} = "
      f"{fr['anchor_deaths']/fr['anchor_cases']:.4f}")

print("\n=== the +1 bridging window: 9 days, deterministic skeleton ===")
lam = math.log(P["DAMP"]) / 7.0
tot9 = 0.0
days = [fr["anchor_date"] + dt.timedelta(days=i+1) for i in range(9)]
for i, d in enumerate(days, start=1):
    cum = (math.exp(lam*i) - 1)/lam
    f = math.exp(r0*cum) * est["weekday_cases"][d.weekday()]
    tot9 += f
    print(f"  day {i} {d} {d.strftime('%a')}  exp(r0*cumdamp)={math.exp(r0*cum):.6f}"
          f"  x weekday {est['weekday_cases'][d.weekday()]:.4f} = {f:.6f}")
print(f"  sum of 9 daily factors = {tot9:.4f}  ->  L0 x {tot9:.4f} = {est['L0']*tot9:.1f} expected cases")
print(f"  naive 9/7 of a week would be {est['L0']*7*9/7:.1f}")

print("\n=== the 2026-11-17 round scored against what has since been reported ===")
prev = list(csv.DictReader((REPO / "forecasts/numbers/2026-11-17_full.csv").open()))
anc = dt.date(2026, 11, 14)
for metric, series in (("cases", fr["cases"]), ("deaths", fr["deaths"])):
    r = [x for x in prev if x["metric"] == metric and x["type"] == "new" and x["horizon"] == "+1"][0]
    hd = dt.date.fromisoformat(r["horizon_date"])
    last = max(series)
    obs = series[last] - series[anc]
    obs_days, want_days = (last - anc).days, (hd - anc).days
    sc = obs_days / want_days
    med = float(r["median"]) * sc
    lo50, hi50 = float(r["lo50"]) * sc, float(r["hi50"]) * sc
    lo90, hi90 = float(r["lo90"]) * sc, float(r["hi90"]) * sc
    # percentile band of the observation within the published (scaled) quantile set
    qs = [float(r[q]) * sc for q in M.QNAMES]
    band = next((M.QNAMES[i] for i, v in enumerate(qs) if obs <= v), ">hi90")
    print(f"  {metric}: window {anc}..{hd} = {want_days} d, observed {obs_days} d -> scale {sc:.3f}")
    print(f"     observed {obs}  vs scaled median {med:.1f}  ratio {obs/med:.3f}"
          f"  in50 {lo50<=obs<=hi50}  in90 {lo90<=obs<=hi90}  first quantile at/above obs: {band}")

print("\n=== the shipped medians, and the weekly rate they imply ===")
sim = M.simulate(fr, est, n_paths=200_000, seed=20261124)
dfa = [(h - fr["anchor_date"]).days for h in fr["horizons"]]
for metric, key in (("cases", "new_cases"), ("deaths", "new_deaths")):
    meds = [int(np.median(sim[key][:, k])) for k in range(4)]
    per7 = [round(meds[0]*7/dfa[0], 1)] + meds[1:]
    print(f"  {metric}: medians {meds}   implied per-7-day rate {per7}")
