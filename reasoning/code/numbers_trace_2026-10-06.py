#!/usr/bin/env python3
"""Traceability dump for the 2026-10-06 numbers forecast reasoning document:
the deterministic central path arithmetic, the position of named scenarios in
the shipped predictive distribution, and the band widths by horizon."""
import importlib.util, math, os
from datetime import date, timedelta
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "nf", os.path.join(HERE, "numbers_forecast_2026-10-06.py"))
nf = importlib.util.module_from_spec(spec); spec.loader.exec_module(nf)
P = nf.P
cases, deaths = nf.load_series()
A, AC, AD = nf.derive_anchor(cases, deaths)
HS = nf.next_sundays(nf.FORECAST_DATE, 4)
L0, r0 = nf.central(cases, A, P)
rho = nf.central_rho(cases, deaths, A, P)

print("=" * 78)
print("1. CENTRAL INPUTS")
print("=" * 78)
print(f"anchor {A}  cases {AC}  deaths {AD}")
for W, w in P["GROWTH_WINDOW_WEIGHTS"]:
    mu, r = nf.qp_fit(cases, A, W)
    print(f"  QP fit W={W:>2}: mu@anchor {mu:6.2f}/d  r {r:+.5f}/d  "
          f"weekly x{math.exp(7*r):.4f}  weight {w}")
rfit = sum(w * nf.qp_fit(cases, A, W)[1] for W, w in P["GROWTH_WINDOW_WEIGHTS"])
print(f"  r_fit (weighted)        = {rfit:+.6f}/day  (weekly x{math.exp(7*rfit):.4f})")
print(f"  r0 = (1-{P['GROWTH_PERSISTENCE_WEIGHT']})*r_fit = {r0:+.6f}/day "
      f"(weekly x{math.exp(7*r0):.4f})")
for W, w in P["LEVEL_WINDOW_WEIGHTS"]:
    m = nf.trailing_rate(cases, A, W)
    print(f"  level W={W:>2}: raw {m:6.3f}/d  re-centred {m*math.exp(r0*W/2):6.3f}/d  weight {w}")
print(f"  L0 = {L0:.4f} cases/day at the anchor")
for W, w in P["RHO_WINDOW_WEIGHTS"]:
    p0 = A - timedelta(days=W)
    print(f"  rho W={W:>2}: {(deaths[A]-deaths[p0])/(cases[A]-cases[p0]):.4f}  weight {w}")
print(f"  rho = {rho/P['RHO_ADJ']:.4f} x RHO_ADJ {P['RHO_ADJ']} = {rho:.4f}")

print()
print("=" * 78)
print("2. DETERMINISTIC CENTRAL PATH (what the simulated medians should track)")
print("=" * 78)
H = (HS[-1] - A).days
mu = [0.0] * (H + 1); lm = math.log(L0)
for t in range(1, H + 1):
    lm += r0 * P["DAMP"] ** ((t - 1) / 7.0)
    mu[t] = math.exp(lm)
lag = P["DEATH_LAG_DAYS"]
prev = 0; cumc = AC; cumd = AD
det = []
for i, h in enumerate(HS):
    k = (h - A).days; n = k - prev
    S = sum(mu[t] for t in range(prev + 1, k + 1))
    Sl = sum((L0 if t - lag <= 0 else mu[t - lag]) for t in range(prev + 1, k + 1))
    cumc += S; cumd += rho * Sl
    det.append((S, rho * Sl, cumc, cumd))
    print(f"  +{i+1} {h}  days {prev+1}..{k} ({n} d)  mu {mu[prev+1]:.3f}->{mu[k]:.3f}/d"
          f"   newC {S:7.1f}  newD {rho*Sl:6.1f}  cumC {cumc:8.1f}  cumD {cumd:7.1f}")
    prev = k

print()
print("=" * 78)
print("3. SHIPPED DISTRIBUTION: medians vs the deterministic path, and widths")
print("=" * 78)
nc, nd, cc, cd, _ = nf.simulate(cases, deaths, A, HS, P)
qs = [q for _, q in nf.QLEVELS]
for i in range(4):
    qc = nf.quantiles(nc[i], qs); qd = nf.quantiles(nd[i], qs)
    print(f"  +{i+1} cases : det {det[i][0]:7.1f}  median {qc[9]:7.1f} "
          f"(ratio {qc[9]/det[i][0]:.3f})  90% band {qc[0]:.0f}-{qc[18]:.0f} "
          f"  implied log-sd {(math.log(qc[18])-math.log(qc[0]))/3.29:.3f}")
    print(f"  +{i+1} deaths: det {det[i][1]:7.1f}  median {qd[9]:7.1f} "
          f"(ratio {qd[9]/det[i][1]:.3f})  90% band {qd[0]:.0f}-{qd[18]:.0f} "
          f"  implied log-sd {(math.log(qd[18])-math.log(qd[0]))/3.29:.3f}")

print()
print("=" * 78)
print("4. WHERE NAMED SCENARIOS SIT IN THE PREDICTIVE DISTRIBUTION (cases)")
print("=" * 78)
base = nf.trailing_rate(cases, A, 7)          # 64.714/day over the week to the anchor
print(f"  all scenarios start from the trailing-7-day rate {base:.3f} cases/day,")
print( "  whose window midpoint is 3.5 days BEFORE the anchor")
SCEN = {
    "flat (persistence)": 1.0000,
    "8-week weekly regression x0.9511/wk": 0.9511,
    "6-week weekly regression x0.9391/wk": 0.9391,
    "4-week weekly regression x0.8640/wk": 0.8640,
    "28-day QP fit x0.9007/wk": 0.9007,
    "14-day QP fit x1.1613/wk (rebound continues)": 1.1613,
}
prev = 0
wins = []
for h in HS:
    k = (h - A).days; wins.append((prev + 1, k)); prev = k
for name, wf in SCEN.items():
    vals, pcts = [], []
    for i, (a, b) in enumerate(wins):
        mid = (a + b) / 2.0
        v = base * wf ** ((mid + 3.5) / 7.0) * (b - a + 1)
        s = sorted(nc[i])
        p = 100.0 * sum(1 for x in s if x < v) / len(s)
        vals.append(round(v)); pcts.append(round(p))
    print(f"  {name:<46} new cases {vals}  -> percentiles {pcts}")

print()
print("=" * 78)
print("5. CUMULATIVE: scenario totals at +4 (2026-11-01)")
print("=" * 78)
for name, wf in SCEN.items():
    tot = AC
    for (a, b) in wins:
        mid = (a + b) / 2.0
        tot += base * wf ** ((mid + 3.5) / 7.0) * (b - a + 1)
    s = sorted(cc[3])
    p = 100.0 * sum(1 for x in s if x < tot) / len(s)
    print(f"  {name:<46} cum cases {tot:8.0f}  -> percentile {p:.0f}")
