#!/usr/bin/env python3.13
"""N. Outcome balance: is the recent deaths/cases step-up a timing effect that should persist?
   Uses only the in-repo national series (confirmed cases, confirmed deaths, recovered)."""
import csv, datetime as dt, json
from pathlib import Path
import numpy as np
REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
CUTOFF, ANCHOR = dt.date(2026, 11, 3), dt.date(2026, 10, 31)
C, D, R = {}, {}, {}
with (REPO/"data/processed/DRC_numerical_data_daily.csv").open() as fh:
    for r in csv.DictReader(fh):
        if r["nom"] != "DRC": continue
        d = dt.date.fromisoformat(r["date"])
        if d > CUTOFF: continue
        for col, tgt in (("national_cumulative_confirmed_cases", C),
                         ("national_cumulative_confirmed_deaths", D),
                         ("national_cumulative_recovered_cases", R)):
            if r[col].strip(): tgt[d] = int(r[col])
out = {}
print("N1. 14-day blocks ending at the anchor: new cases, new deaths, new recovered, ratios")
rows = []
for k in range(6):
    hi = ANCHOR - dt.timedelta(days=14*k); lo = hi - dt.timedelta(days=14)
    if not all(x in C and x in D and x in R for x in (hi, lo)): continue
    nc, nd, nr = C[hi]-C[lo], D[hi]-D[lo], R[hi]-R[lo]
    rows.append({"block_end": hi.isoformat(), "new_cases": nc, "new_deaths": nd, "new_recov": nr,
                 "d_over_c": nd/nc, "resolved_cfr": nd/(nd+nr),
                 "active_change": nc-nd-nr,
                 "active_pool": C[hi]-D[hi]-R[hi]})
    print(f"  {hi}  cases {nc:>5}  deaths {nd:>4}  recov {nr:>4}  d/c {nd/nc:.4f}"
          f"  resolvedCFR {nd/(nd+nr):.4f}  dActive {nc-nd-nr:+5d}  activePool {C[hi]-D[hi]-R[hi]:>5}")
out["N1_blocks14"] = rows

print("\nN2. same on 28-day blocks")
rows28 = []
for k in range(4):
    hi = ANCHOR - dt.timedelta(days=28*k); lo = hi - dt.timedelta(days=28)
    if not all(x in C and x in D and x in R for x in (hi, lo)): continue
    nc, nd, nr = C[hi]-C[lo], D[hi]-D[lo], R[hi]-R[lo]
    rows28.append({"block_end": hi.isoformat(), "new_cases": nc, "new_deaths": nd, "new_recov": nr,
                   "d_over_c": nd/nc, "resolved_cfr": nd/(nd+nr), "active_pool": C[hi]-D[hi]-R[hi]})
    print(f"  {hi}  cases {nc:>5}  deaths {nd:>4}  recov {nr:>4}  d/c {nd/nc:.4f}"
          f"  resolvedCFR {nd/(nd+nr):.4f}  activePool {C[hi]-D[hi]-R[hi]:>5}")
out["N2_blocks28"] = rows28

print("\nN3. steady-state check: if the active pool were stable and the resolved CFR held,")
print("    weekly deaths would equal resolvedCFR x weekly cases.")
for k in (14, 28, 56):
    hi, lo = ANCHOR, ANCHOR - dt.timedelta(days=k)
    nc, nd, nr = C[hi]-C[lo], D[hi]-D[lo], R[hi]-R[lo]
    rcfr = nd/(nd+nr)
    print(f"  last {k:>2}d: d/c = {nd/nc:.4f};  resolvedCFR = {rcfr:.4f};"
          f"  resolution deficit = {nc-nd-nr:+5d} ({100*(nc-nd-nr)/nc:+.1f}% of new cases)")
    out[f"N3_{k}"] = {"d_over_c": nd/nc, "resolved_cfr": rcfr, "deficit": nc-nd-nr}

print("\nN4. deaths/cases with the case series lagged L days (pooled over the last 28 and 56 days)")
for W in (28, 56):
    for L in (0, 3, 5, 7, 10, 14):
        hi, lo = ANCHOR, ANCHOR - dt.timedelta(days=W)
        chi, clo = hi - dt.timedelta(days=L), lo - dt.timedelta(days=L)
        if chi in C and clo in C:
            v = (D[hi]-D[lo]) / (C[chi]-C[clo])
            print(f"  W={W:>2} lag={L:>2}: {v:.4f}", end="   ")
    print()

print("\nN5. recovered-series sanity: any flat stretches or implausible jumps in the last 40 days?")
ds = sorted(d for d in R if d >= ANCHOR - dt.timedelta(days=40))
incs = [(b, R[b]-R[a], (b-a).days) for a, b in zip(ds, ds[1:])]
print("   recovered daily increments:", [f"{b.isoformat()[5:]}:{v}/{n}d" for b, v, n in incs])
out["N5_recov_incs"] = [[b.isoformat(), v, n] for b, v, n in incs]
(REPO/"reasoning/code/numbers_diag3_2026-11-03.json").write_text(json.dumps(out, indent=2, default=str))
print("\nwrote numbers_diag3_2026-11-03.json")
