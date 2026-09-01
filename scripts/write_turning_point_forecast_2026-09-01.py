#!/usr/bin/env python3
"""
Emit forecasts/turning_points/2026-09-01_full.csv and run every coherence self-check.

Probabilities are set in scripts/turning_point_analysis_2026-09-01.py's evidence base and
argued in reasoning/2026-09-01_turning-point-forecast-full.md. This script only writes and
validates; it does not re-derive them.
"""

import csv
import os
from datetime import date

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
OUT_DIR = os.path.join(ROOT, "forecasts/turning_points")
FORECAST_DATE = date(2026, 9, 1)

# horizon_date = the next four weekly reporting week-endings (Sunday) on/after forecast_date
HORIZONS = [("+1", date(2026, 9, 6)), ("+2", date(2026, 9, 13)),
            ("+3", date(2026, 9, 20)), ("+4", date(2026, 9, 27))]

# metric-specific anchors: the latest reliable reported value for that series
ANCHOR = {
    ("DRC", "cases"): date(2026, 8, 30),      # 6,100 cumulative confirmed (INSP sitrep N-108)
    ("DRC", "deaths"): date(2026, 8, 29),     # 2,911 cumulative confirmed deaths (sitrep N-107)
    ("Uganda", "cases"): date(2026, 7, 28),   # 20 cumulative confirmed (MoH dashboard)
    ("Uganda", "deaths"): date(2026, 7, 28),  # 2 cumulative deaths
}

# (continued_trend, plateau, peak_decline, reacceleration) per horizon +1..+4
P = {
    ("DRC", "cases"): [
        (0.35, 0.24, 0.24, 0.17),
        (0.33, 0.22, 0.27, 0.18),
        (0.32, 0.21, 0.29, 0.18),
        (0.33, 0.21, 0.29, 0.17),
    ],
    ("DRC", "deaths"): [
        (0.38, 0.16, 0.29, 0.17),
        (0.36, 0.15, 0.31, 0.18),
        (0.35, 0.15, 0.32, 0.18),
        (0.36, 0.15, 0.32, 0.17),
    ],
    ("Uganda", "cases"): [
        (0.89, 0.05, 0.01, 0.05),
        (0.88, 0.05, 0.01, 0.06),
        (0.87, 0.05, 0.01, 0.07),
        (0.86, 0.05, 0.02, 0.07),
    ],
    ("Uganda", "deaths"): [
        (0.97, 0.01, 0.01, 0.01),
        (0.96, 0.01, 0.01, 0.02),
        (0.95, 0.01, 0.01, 0.03),
        (0.94, 0.02, 0.01, 0.03),
    ],
}

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "event", "horizon", "horizon_date", "probability"]

path = os.path.join(OUT_DIR, f"{FORECAST_DATE}_full.csv")
suffix = 2
while os.path.exists(path):
    path = os.path.join(OUT_DIR, f"{FORECAST_DATE}_full_v{suffix}.csv")
    suffix += 1

rows = []
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        adate = ANCHOR[(country, metric)]
        for i, (hz, hdate) in enumerate(HORIZONS):
            cont, plat, peak, reac = P[(country, metric)][i]
            anysub = round(plat + peak + reac, 10)
            for event, prob in (("continued_trend", cont),
                                ("any_substantial_change", anysub),
                                ("plateau", plat),
                                ("peak_decline", peak),
                                ("reacceleration", reac)):
                rows.append([str(FORECAST_DATE), str(adate), (hdate - adate).days,
                             country, metric, event, hz, str(hdate), f"{prob:.2f}"])

os.makedirs(OUT_DIR, exist_ok=True)
with open(path, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HEADER)
    w.writerows(rows)

# ---------------------------------------------------------------------------
# self-checks
# ---------------------------------------------------------------------------
print("=" * 74)
print("SELF-CHECK  " + path)
print("=" * 74)
ok = True


def check(label, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {label}{('  ' + detail) if detail else ''}")


with open(path) as fh:
    rd = list(csv.DictReader(fh))
hdr = open(path).readline().strip().split(",")

check("header matches the required schema", hdr == HEADER, ",".join(hdr))
check("40 rows per country, 80 total",
      len(rd) == 80 and all(sum(1 for r in rd if r["country"] == c) == 40
                            for c in ("DRC", "Uganda")),
      f"n={len(rd)}")

idx = {}
for r in rd:
    idx[(r["country"], r["metric"], r["horizon"], r["event"])] = float(r["probability"])

bad_id1, bad_id2, bad_rng, bad_lag = [], [], [], []
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        for hz, _ in HORIZONS:
            ct = idx[(c, m, hz, "continued_trend")]
            an = idx[(c, m, hz, "any_substantial_change")]
            pl = idx[(c, m, hz, "plateau")]
            pk = idx[(c, m, hz, "peak_decline")]
            rc = idx[(c, m, hz, "reacceleration")]
            if abs(ct + an - 1.0) > 0.011:
                bad_id1.append((c, m, hz, ct + an))
            if abs(an - (pl + pk + rc)) > 0.011:
                bad_id2.append((c, m, hz, an, pl + pk + rc))
            for v in (ct, an, pl, pk, rc):
                if not (0.0 <= v <= 1.0):
                    bad_rng.append((c, m, hz, v))
        for hz, _ in HORIZONS:
            if idx[(c, "deaths", hz, "any_substantial_change")] > \
               idx[(c, "cases", hz, "any_substantial_change")] + 1e-9:
                bad_lag.append((c, hz))

check("continued_trend + any_substantial_change = 1 (+-0.01) at every cell",
      not bad_id1, str(bad_id1))
check("any_substantial_change = plateau + peak_decline + reacceleration (+-0.01)",
      not bad_id2, str(bad_id2))
check("all probabilities in [0,1]", not bad_rng, str(bad_rng))
allp = [float(r["probability"]) for r in rd]
check("no 0.00 and no 1.00 anywhere (calibrated interior)",
      min(allp) > 0.0 and max(allp) < 1.0, f"min {min(allp):.2f}  max {max(allp):.2f}")
check("deaths any_substantial_change <= cases any_substantial_change, same country+horizon",
      not bad_lag, str(bad_lag))

hd = sorted({r["horizon_date"] for r in rd})
check("horizon dates are the four Sundays on/after forecast_date",
      hd == ["2026-09-06", "2026-09-13", "2026-09-20", "2026-09-27"]
      and all(date(*map(int, d.split("-"))).weekday() == 6 for d in hd), str(hd))
check("all horizon dates are on/after forecast_date",
      all(date(*map(int, d.split("-"))) >= FORECAST_DATE for d in hd))

lag = {}
for r in rd:
    lag.setdefault((r["country"], r["metric"]), set()).add(int(r["days_from_anchor"]))
check("days_from_anchor = horizon_date - anchor_date",
      lag[("DRC", "cases")] == {7, 14, 21, 28}
      and lag[("DRC", "deaths")] == {8, 15, 22, 29}
      and lag[("Uganda", "cases")] == {40, 47, 54, 61}
      and lag[("Uganda", "deaths")] == {40, 47, 54, 61},
      str({k: sorted(v) for k, v in lag.items()}))

check("events are exactly the five required labels",
      {r["event"] for r in rd} == {"continued_trend", "any_substantial_change", "plateau",
                                   "peak_decline", "reacceleration"})
check("metrics are exactly {cases, deaths}", {r["metric"] for r in rd} == {"cases", "deaths"})

# no monotonicity forced across horizons -- demonstrate that at least one series is non-monotone
nonmono = []
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        for ev in ("continued_trend", "plateau", "peak_decline", "reacceleration",
                   "any_substantial_change"):
            v = [idx[(c, m, hz, ev)] for hz, _ in HORIZONS]
            if not (all(a <= b for a, b in zip(v, v[1:])) or all(a >= b for a, b in zip(v, v[1:]))):
                nonmono.append(f"{c}/{m}/{ev}={v}")
check("no monotonicity imposed across +1..+4 (endpoint comparisons)",
      len(nonmono) > 0, f"{len(nonmono)} non-monotone series, e.g. {nonmono[:3]}")

print("\n" + ("OVERALL: PASS" if ok else "OVERALL: FAIL"))
print(f"\nwrote {path}  ({len(rd)} rows)")
