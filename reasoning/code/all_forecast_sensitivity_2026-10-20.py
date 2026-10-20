#!/usr/bin/env python3
"""Sensitivity of Uganda's +4 importation probability to the single judgment call in
lambda_U: how much of the 2026-10-06 Kenya case (which crossed the Uganda land border by
road from Beni, undetected in Uganda) counts as a Uganda-corridor importation event.

Everything else is held at the published values; the DRC exposure path is the published
Numbers median cumulative, plus its own lognormal spread, so this is a clean one-parameter
sweep rather than a re-run of the whole ensemble."""
import math, random, csv
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
rng = random.Random(20261020 + 7)

ANCHOR_CASES = 9552; EARLY = 1048; DAYS_EV = 9; DW = 0.03; PRIOR_A = 0.5
XI_SD = 0.35; N = 400000

num = {}
for r in csv.DictReader(open(REPO/"forecasts/all/numbers/2026-10-20_full.csv")):
    if r["metric"]=="cases" and r["type"]=="cumulative":
        num[r["horizon"]] = (int(r["lo90"]), int(r["median"]), int(r["hi90"]))
X4_lo, X4_med, X4_hi = [v-ANCHOR_CASES for v in num["+4"]]
# lognormal exposure matching the published +4 cumulative-new spread
mu = math.log(X4_med); sd = (math.log(X4_hi)-math.log(X4_lo))/3.28971

def gamma_sample(a, scale=1.0):
    if a < 1: return gamma_sample(a+1, scale)*rng.random()**(1.0/a)
    d = a-1.0/3.0; c = 1.0/math.sqrt(9*d)
    while True:
        x = rng.gauss(0,1); v = (1+c*x)**3
        if v <= 0: continue
        u = rng.random()
        if u < 1-0.0331*x**4 or math.log(u) < 0.5*x*x + d*(1-v+math.log(v)):
            return d*v*scale

print(f"exposure at +4: median {X4_med}, 90% [{X4_lo}, {X4_hi}], implied log-sd {sd:.3f}")
print("kenya_transit_weight -> Uganda P(imported_case by +4)")
for w in (0.0, 0.25, 0.5, 0.75, 1.0):
    a = PRIOR_A + DW*DAYS_EV + w
    b = (ANCHOR_CASES - EARLY) + DW*EARLY
    hit = 0
    for _ in range(N):
        lam = gamma_sample(a, 1.0/b)
        xi  = math.exp(rng.gauss(-0.5*XI_SD**2, XI_SD))
        X   = math.exp(rng.gauss(mu, sd))
        hit += 1.0 - math.exp(-lam*xi*X)
    print(f"  {w:4.2f}   a={a:.2f}  lambda_U mean={a/b:.6g}   P = {hit/N:.3f}")
