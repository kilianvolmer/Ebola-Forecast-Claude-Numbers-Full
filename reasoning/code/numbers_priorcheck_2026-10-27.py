#!/usr/bin/env python3.13
"""Score every prior round of this task against what the DRC series has since reported.

Reads forecasts/numbers/*_full.csv and data/processed/DRC_numerical_data_daily.csv only.
A window is scored only if BOTH its start boundary and its horizon_date are reported in the
series (no interpolation is used for scoring), so every score is an exact observed increment.
"""
import csv, math, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
QCOLS = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
         "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QLEV  = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]

ser = {}
with open(REPO / "data/processed/DRC_numerical_data_daily.csv") as f:
    for r in csv.DictReader(f):
        if r["nom"] != "DRC": continue
        c = r["national_cumulative_confirmed_cases"].strip()
        k = r["national_cumulative_confirmed_deaths"].strip()
        if c and k:
            ser[dt.date.fromisoformat(r["date"])] = (int(c), int(k))
LAST = max(ser)

def pctile_of(row, obs):
    """Approximate percentile of obs within the published quantile band.
    Early rounds (2026-07-28 .. 2026-09-22) published only median/lo50/hi50/lo90/hi90."""
    cols = [c for c in QCOLS if c in row and row[c] not in (None, "")]
    lev  = [QLEV[QCOLS.index(c)] for c in cols]
    q    = [float(row[c]) for c in cols]
    order = sorted(range(len(q)), key=lambda i: lev[i])
    q = [q[i] for i in order]; QL = [lev[i] for i in order]
    if obs <= q[0]:  return 0.0
    if obs >= q[-1]: return 100.0
    for i in range(len(q)-1):
        if q[i] <= obs <= q[i+1]:
            if q[i+1] == q[i]: return QL[i]
            return QL[i] + (obs-q[i])/(q[i+1]-q[i])*(QL[i+1]-QL[i])
    return float('nan')

rows_out, by_round = [], {}
for path in sorted((REPO/"forecasts/numbers").glob("*_full.csv")):
    if path.name.startswith("2026-10-27"):
        continue   # the round being produced now; none of its windows has closed
    with open(path) as f:
        rs = list(csv.DictReader(f))
    if not rs: continue
    rnd = rs[0]["forecast_date"]
    anchor_date = dt.date.fromisoformat(rs[0]["anchor_date"])
    for r in rs:
        if r["type"] != "new": continue
        hd = dt.date.fromisoformat(r["horizon_date"])
        dfa = int(r["days_from_anchor"])
        start = anchor_date if r["horizon"] == "+1" else hd - dt.timedelta(days=7)
        if hd not in ser or start not in ser:
            continue
        idx = 0 if r["metric"] == "cases" else 1
        obs = ser[hd][idx] - ser[start][idx]
        med = float(r["median"])
        if med <= 0 or obs <= 0:
            continue
        p = pctile_of(r, obs)
        rows_out.append((rnd, r["metric"], r["horizon"], hd, obs, med, obs/med, p))
        by_round.setdefault(rnd, []).append(math.log(obs/med))

print("ALL COMPLETED WINDOWS, by round ------------------------------------------------")
print(f"{'round':12s} {'metric':7s} {'h':3s} {'horizon_date':12s} {'obs':>6s} {'median':>7s} {'ratio':>6s} {'pctile':>7s}")
for t in rows_out:
    print(f"{t[0]:12s} {t[1]:7s} {t[2]:3s} {str(t[3]):12s} {t[4]:6.0f} {t[5]:7.0f} {t[6]:6.2f} {t[7]:7.1f}")

print("\nPER-ROUND MEAN log(obs/median) -------------------------------------------------")
for rnd in sorted(by_round):
    v = np.array(by_round[rnd])
    print(f"   {rnd}: n={len(v):2d}  mean log {v.mean():+.3f}  median ratio {math.exp(np.median(v)):.2f}")

print("\nPOOLED ------------------------------------------------------------------------")
for m in ("cases","deaths"):
    v = np.array([math.log(t[6]) for t in rows_out if t[1]==m])
    p = np.array([t[7] for t in rows_out if t[1]==m])
    print(f"   {m}: n={len(v)}  mean log(obs/med) {v.mean():+.3f}  median ratio {math.exp(np.median(v)):.2f}"
          f"  MAE(log) {np.abs(v).mean():.3f}  mean pctile {p.mean():.1f}"
          f"  frac in 50% band {np.mean((p>=25)&(p<=75)):.2f}  frac in 90% band {np.mean((p>=5)&(p<=95)):.2f}")

print("\nLAST FIVE ROUNDS ONLY (the regime the current method was tuned in) -------------")
recent = sorted(by_round)[-5:]
for m in ("cases","deaths"):
    sel = [t for t in rows_out if t[1]==m and t[0] in recent]
    v = np.array([math.log(t[6]) for t in sel]); p = np.array([t[7] for t in sel])
    print(f"   {m}: n={len(v)}  mean log {v.mean():+.3f}  mean pctile {p.mean():.1f}")

print("\nTHE MOST RECENT ROUND, 2026-10-20, scored in full ------------------------------")
for t in rows_out:
    if t[0] == "2026-10-20":
        print(f"   {t[1]} {t[2]} ({t[3]}): observed {t[4]:.0f} vs median {t[5]:.0f}"
              f"  ratio {t[6]:.3f}  percentile {t[7]:.0f}")
anc = ser[dt.date(2026,10,18)]; now = ser[dt.date(2026,10,24)]
print(f"   PARTIAL: the 2026-10-20 round's +1 window (2026-10-19 .. 2026-10-25) is 6/7 reported:")
print(f"   anchor 2026-10-18 {anc[0]}/{anc[1]} -> 2026-10-24 {now[0]}/{now[1]}"
      f"  = +{now[0]-anc[0]} cases / +{now[1]-anc[1]} deaths over 6 days"
      f"  = {(now[0]-anc[0])/6:.2f} / {(now[1]-anc[1])/6:.2f} per day"
      f"  -> 7-day pro-rata {(now[0]-anc[0])/6*7:.0f} cases / {(now[1]-anc[1])/6*7:.0f} deaths"
      f"  vs that round's medians 489 / 230"
      f"  (its L0 was 69.707 cases/day, rho 0.47177)")
