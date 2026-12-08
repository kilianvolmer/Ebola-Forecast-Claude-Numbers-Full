#!/usr/bin/env python3.13
"""Why does the backtest dislike the rho drift?  -> numbers_rhocheck_2026-12-08.json

At every rolling origin, record the ESTIMATED rho drift beta, the rho level with and without the
recentring, and the rho that was actually REALISED over the following 8 / 29 days.  This is the
test of whether the drift signal was ever informative, as opposed to whether applying it happened
to help at a set of origins drawn from a period when the ratio was flat.
"""
import json, math, datetime as dt, importlib.util
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
spec = importlib.util.spec_from_file_location(
    "m8", REPO / "reasoning/code/numbers_model_2026-12-08.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

FC, FD = M.load_series(dt.date(2026, 12, 8))
LAST = max(FC)
LAG = 3
rows = []
d = dt.date(2026, 7, 14)
origins = []
while d <= dt.date(2026, 12, 8):
    origins.append(d); d += dt.timedelta(days=7)

P_drift = dict(M.PARAMS)
P_flat = dict(M.PARAMS); P_flat.update(RHO_RECENTRE=False, RHO_BETA=0.0)

for fd in origins:
    cutoff = fd - dt.timedelta(days=LAG)
    fr = M.frame(fd, cutoff=cutoff)
    if (fr["anchor_date"] - min(fr["cases"])).days < 56:
        continue
    a = fr["anchor_date"]
    e_d = M.estimate(fr, P=P_drift)
    e_f = M.estimate(fr, P=P_flat)
    row = {"origin": str(fd), "anchor": str(a),
           "beta_fit": round(e_d["rho_beta_fit"], 5), "beta": round(e_d["rho_beta"], 5),
           "rho_flat": round(e_f["rho"], 4), "rho_drift": round(e_d["rho"], 4)}
    # realised rho over the +1 window (8 days) and the whole 29 days
    for nm, nd in (("r8", 8), ("r29", 29)):
        end = a + dt.timedelta(days=nd)
        if end > LAST:
            row[nm] = None; continue
        c = FC[max(x for x in FC if x <= end)] - FC[max(x for x in FC if x <= a)]
        dd = FD[max(x for x in FD if x <= end)] - FD[max(x for x in FD if x <= a)]
        row[nm] = round(dd / c, 4) if c else None
    rows.append(row)

O = {"rows": rows}
# Did the estimated beta predict the realised change in rho?
use = [r for r in rows if r["r29"] is not None]
b = np.array([r["beta"] for r in use])
# realised drift implied by the move from the anchor's flat rho to the 29-day realised rho,
# expressed per week over a 29/2 = 14.5-day (2.07-week) centring offset
real = np.array([math.log(r["r29"] / r["rho_flat"]) / 2.07 for r in use])
O["beta_vs_realised"] = {
    "n": len(use),
    "mean_beta_est": round(float(b.mean()), 5),
    "mean_beta_realised": round(float(real.mean()), 5),
    "corr": round(float(np.corrcoef(b, real)[0, 1]), 4),
    "regression_slope": round(float(np.polyfit(b, real, 1)[0]), 4),
}
use8 = [r for r in rows if r["r8"] is not None]
b8 = np.array([r["beta"] for r in use8])
real8 = np.array([math.log(r["r8"] / r["rho_flat"]) / 0.571 for r in use8])   # 4/7 week offset
O["beta_vs_realised_8d"] = {
    "n": len(use8), "mean_beta_est": round(float(b8.mean()), 5),
    "mean_beta_realised": round(float(real8.mean()), 5),
    "corr": round(float(np.corrcoef(b8, real8)[0, 1]), 4),
    "regression_slope": round(float(np.polyfit(b8, real8, 1)[0]), 4)}
# split by regime
for nm, cond in (("all", lambda r: True),
                 ("from_2026-10-06", lambda r: r["origin"] >= "2026-10-06"),
                 ("from_2026-11-01", lambda r: r["origin"] >= "2026-11-01")):
    s = [r for r in rows if cond(r) and r["r8"] is not None]
    if len(s) < 3: continue
    bb = np.array([r["beta"] for r in s])
    rr = np.array([math.log(r["r8"] / r["rho_flat"]) / 0.571 for r in s])
    O.setdefault("by_regime", {})[nm] = {
        "n": len(s), "mean_beta_est": round(float(bb.mean()), 5),
        "mean_beta_realised_8d": round(float(rr.mean()), 5),
        "mean_log_rho_error_flat": round(float(np.mean(
            [math.log(r["r8"] / r["rho_flat"]) for r in s])), 4),
        "mean_log_rho_error_drift": round(float(np.mean(
            [math.log(r["r8"] / (r["rho_drift"] * math.exp(r["beta"] * 0.571 * 0.93)))
             for r in s])), 4)}

(REPO / "reasoning/code/numbers_rhocheck_2026-12-08.json").write_text(json.dumps(O, indent=1))
print(f"{'origin':11} {'anchor':11} {'beta_fit':>9} {'beta':>8} {'rho_flat':>9} {'rho_drift':>10} {'r8':>7} {'r29':>7}")
for r in rows:
    print(f"{r['origin']:11} {r['anchor']:11} {r['beta_fit']:9.5f} {r['beta']:8.5f} "
          f"{r['rho_flat']:9.4f} {r['rho_drift']:10.4f} "
          f"{(r['r8'] if r['r8'] is not None else float('nan')):7.4f} "
          f"{(r['r29'] if r['r29'] is not None else float('nan')):7.4f}")
print()
print(json.dumps({k: v for k, v in O.items() if k != "rows"}, indent=1))
