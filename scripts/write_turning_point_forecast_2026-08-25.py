#!/usr/bin/env python3
"""
Emit forecasts/turning_points/2026-08-25_full.csv and run every coherence self-check.

Probabilities are set in this file by hand from the evidence assembled by
scripts/turning_point_analysis_2026-08-25.py and documented in
reasoning/2026-08-25_turning-point-forecast-full.md.
"""

import csv, os
from datetime import date, timedelta

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
FORECAST_DATE = date(2026, 8, 25)

# Horizons: the next four weekly reporting week-endings (Sunday) on/after forecast_date.
HORIZONS = [("+1", date(2026, 8, 30)), ("+2", date(2026, 9, 6)),
            ("+3", date(2026, 9, 13)), ("+4", date(2026, 9, 20))]
for h, dt in HORIZONS:
    assert dt.strftime("%A") == "Sunday", (h, dt)
    assert dt >= FORECAST_DATE

# Anchors: latest reliable reported observation per country and metric.
#   DRC cases  2026-08-21 = 5,458 cumulative confirmed  (sitrep N99; 08-22 case tile not scraped)
#   DRC deaths 2026-08-22 = 2,642 cumulative confirmed deaths (sitrep N100)
#   Uganda     2026-07-28 = 20 cumulative confirmed / 2 deaths (MoH dashboard, static since)
ANCHOR = {
    ("DRC", "cases"): date(2026, 8, 21),
    ("DRC", "deaths"): date(2026, 8, 22),
    ("Uganda", "cases"): date(2026, 7, 28),
    ("Uganda", "deaths"): date(2026, 7, 28),
}

# (country, metric) -> horizon -> (continued_trend, plateau, peak_decline, reacceleration)
P = {
    ("DRC", "cases"): {
        "+1": (0.33, 0.29, 0.21, 0.17),
        "+2": (0.28, 0.30, 0.26, 0.16),
        "+3": (0.25, 0.30, 0.30, 0.15),
        "+4": (0.24, 0.29, 0.32, 0.15),
    },
    ("DRC", "deaths"): {
        "+1": (0.36, 0.25, 0.19, 0.20),
        "+2": (0.30, 0.27, 0.24, 0.19),
        "+3": (0.27, 0.28, 0.27, 0.18),
        "+4": (0.26, 0.27, 0.29, 0.18),
    },
    ("Uganda", "cases"): {
        "+1": (0.90, 0.04, 0.01, 0.05),
        "+2": (0.88, 0.05, 0.01, 0.06),
        "+3": (0.86, 0.05, 0.02, 0.07),
        "+4": (0.85, 0.05, 0.02, 0.08),
    },
    ("Uganda", "deaths"): {
        "+1": (0.97, 0.01, 0.01, 0.01),
        "+2": (0.96, 0.02, 0.01, 0.01),
        "+3": (0.94, 0.02, 0.01, 0.03),
        "+4": (0.93, 0.02, 0.01, 0.04),
    },
}

EVENTS = ["continued_trend", "any_substantial_change", "plateau",
          "peak_decline", "reacceleration"]

rows = []
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        anchor = ANCHOR[(country, metric)]
        for h, hdate in HORIZONS:
            cont, plat, peak, reacc = P[(country, metric)][h]
            any_ = round(plat + peak + reacc, 2)
            vals = dict(continued_trend=cont, any_substantial_change=any_,
                        plateau=plat, peak_decline=peak, reacceleration=reacc)
            for ev in EVENTS:
                rows.append(dict(
                    forecast_date=FORECAST_DATE.isoformat(),
                    anchor_date=anchor.isoformat(),
                    days_from_anchor=(hdate - anchor).days,
                    country=country, metric=metric, event=ev, horizon=h,
                    horizon_date=hdate.isoformat(),
                    probability=f"{vals[ev]:.2f}",
                ))

# --------------------------------------------------------------------------
# Self-checks
# --------------------------------------------------------------------------
print("SELF-CHECKS")
ok = True


def check(label, cond, detail=""):
    global ok
    ok = ok and cond
    print(f"  [{'PASS' if cond else 'FAIL'}] {label}{('  ' + detail) if detail else ''}")


# 1. continued_trend + any_substantial_change = 1
bad = []
for (c, m), hs in P.items():
    for h, (cont, plat, peak, reacc) in hs.items():
        s = cont + round(plat + peak + reacc, 2)
        if abs(s - 1.0) > 0.011:
            bad.append((c, m, h, s))
check("continued_trend + any_substantial_change = 1 (16/16)", not bad, str(bad))

# 2. any = plateau + peak_decline + reacceleration
bad = []
for (c, m), hs in P.items():
    for h, (cont, plat, peak, reacc) in hs.items():
        if abs(round(plat + peak + reacc, 2) - (plat + peak + reacc)) > 0.011:
            bad.append((c, m, h))
check("any_substantial_change = plateau + peak_decline + reacceleration (16/16)",
      not bad, str(bad))

# 3. probabilities in [0,1] and strictly interior
vals = [float(r["probability"]) for r in rows]
check("all probabilities in [0,1]", all(0.0 <= v <= 1.0 for v in vals))
check("no 0.00 and no 1.00 (calibrated interior)",
      all(0.0 < v < 1.0 for v in vals), f"min {min(vals):.2f}  max {max(vals):.2f}")

# 4. deaths regime-change probability <= cases regime-change probability
bad = []
for c in ("DRC", "Uganda"):
    for h, _ in HORIZONS:
        ac = round(sum(P[(c, "cases")][h][1:]), 2)
        ad = round(sum(P[(c, "deaths")][h][1:]), 2)
        if ad > ac + 1e-9:
            bad.append((c, h, ad, ac))
        print(f"       {c:<7} {h}: deaths any {ad:.2f}  <=  cases any {ac:.2f}")
check("deaths any_substantial_change <= cases any_substantial_change", not bad, str(bad))

# 5. row counts and schema
for c in ("DRC", "Uganda"):
    n = sum(1 for r in rows if r["country"] == c)
    check(f"{c}: 40 rows", n == 40, f"got {n}")
check("total 80 rows", len(rows) == 80)

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "event", "horizon", "horizon_date", "probability"]
check("header matches the required schema", list(rows[0].keys()) == HEADER)

# 6. horizons are the four consecutive Sundays on/after forecast_date
check("horizon dates are consecutive Sundays on/after forecast_date",
      [h[1] for h in HORIZONS] == [date(2026, 8, 30), date(2026, 9, 6),
                                   date(2026, 9, 13), date(2026, 9, 20)]
      and all(h[1].strftime("%A") == "Sunday" for h in HORIZONS))
for (c, m), a in ANCHOR.items():
    print(f"       days_from_anchor {c}/{m} (anchor {a}): "
          + ", ".join(str((h[1] - a).days) for h in HORIZONS))

# 7. no monotonicity is imposed (informational)
print("       non-monotone series present (endpoint comparisons, by design):")
for (c, m), hs in P.items():
    for i, name in enumerate(("continued_trend", "plateau", "peak_decline", "reacceleration")):
        seq = [hs[h][i] for h, _ in HORIZONS]
        up = all(x <= y for x, y in zip(seq, seq[1:]))
        dn = all(x >= y for x, y in zip(seq, seq[1:]))
        if not (up or dn):
            print(f"         {c}/{m}/{name}: {seq}")

# --------------------------------------------------------------------------
outdir = os.path.join(ROOT, "forecasts", "turning_points")
os.makedirs(outdir, exist_ok=True)
path = os.path.join(outdir, f"{FORECAST_DATE.isoformat()}_full.csv")
n = 1
while os.path.exists(path):
    n += 1
    path = os.path.join(outdir, f"{FORECAST_DATE.isoformat()}_full_v{n}.csv")

with open(path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=HEADER)
    w.writeheader()
    w.writerows(rows)

print(f"\nOVERALL: {'PASS' if ok else 'FAIL'}")
print(f"wrote {path}  ({len(rows)} rows)")
