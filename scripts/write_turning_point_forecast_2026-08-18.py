#!/usr/bin/env python3
"""
Emit forecasts/turning_points/2026-08-18_full.csv and run every coherence self-check.

Row structure and column names are identical to forecasts/turning_points/2026-08-11_full.csv:
    forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability
40 rows per country = 2 metrics x 5 events x 4 horizons.

Probabilities are the analyst's calibrated judgement, informed by
  scripts/turning_point_analysis_2026-08-18.py     (growth / Rt / GGM / change-point evidence)
  scripts/turning_point_confounders_2026-08-18.py  (artifact-immune decomposition + simulation)
and documented line by line in reasoning/2026-08-18_turning-point-forecast-full.md.
"""

import csv
import datetime as dt
import os

FORECAST_DATE = dt.date(2026, 8, 18)
OUT_DIR = "/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/turning_points"

HORIZONS = [("+1", dt.date(2026, 8, 23)),
            ("+2", dt.date(2026, 8, 30)),
            ("+3", dt.date(2026, 9, 6)),
            ("+4", dt.date(2026, 9, 13))]

ANCHOR = {"DRC": dt.date(2026, 8, 15), "Uganda": dt.date(2026, 7, 28)}

# ---------------------------------------------------------------- probabilities
# order per horizon: continued_trend, plateau, peak_decline, reacceleration
P = {
    ("DRC", "cases"): {
        "+1": (0.45, 0.21, 0.16, 0.18),
        "+2": (0.35, 0.25, 0.23, 0.17),
        "+3": (0.30, 0.28, 0.26, 0.16),
        "+4": (0.27, 0.27, 0.31, 0.15),
    },
    ("DRC", "deaths"): {
        "+1": (0.50, 0.16, 0.11, 0.23),
        "+2": (0.40, 0.21, 0.17, 0.22),
        "+3": (0.34, 0.24, 0.22, 0.20),
        "+4": (0.30, 0.25, 0.26, 0.19),
    },
    ("Uganda", "cases"): {
        "+1": (0.90, 0.04, 0.01, 0.05),
        "+2": (0.88, 0.05, 0.01, 0.06),
        "+3": (0.86, 0.05, 0.02, 0.07),
        "+4": (0.84, 0.06, 0.02, 0.08),
    },
    ("Uganda", "deaths"): {
        "+1": (0.97, 0.01, 0.01, 0.01),
        "+2": (0.95, 0.02, 0.01, 0.02),
        "+3": (0.94, 0.02, 0.01, 0.03),
        "+4": (0.92, 0.03, 0.01, 0.04),
    },
}

EVENT_ORDER = ["continued_trend", "any_substantial_change", "plateau",
               "peak_decline", "reacceleration"]

rows = []
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        vals = P[(country, metric)]
        for event in EVENT_ORDER:
            for h, hdate in HORIZONS:
                ct, pl, pk, re_ = vals[h]
                anyc = round(pl + pk + re_, 10)
                prob = {"continued_trend": ct,
                        "any_substantial_change": anyc,
                        "plateau": pl,
                        "peak_decline": pk,
                        "reacceleration": re_}[event]
                rows.append({
                    "forecast_date": FORECAST_DATE.isoformat(),
                    "anchor_date": ANCHOR[country].isoformat(),
                    "days_from_anchor": (hdate - ANCHOR[country]).days,
                    "country": country,
                    "metric": metric,
                    "event": event,
                    "horizon": h,
                    "horizon_date": hdate.isoformat(),
                    "probability": f"{prob:.2f}",
                })

base = os.path.join(OUT_DIR, f"{FORECAST_DATE.isoformat()}_full.csv")
path = base
v = 2
while os.path.exists(path):
    path = os.path.join(OUT_DIR, f"{FORECAST_DATE.isoformat()}_full_v{v}.csv")
    v += 1

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "event", "horizon", "horizon_date", "probability"]
os.makedirs(OUT_DIR, exist_ok=True)
with open(path, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=HEADER)
    w.writeheader()
    w.writerows(rows)

# ==================================================================== SELF-CHECK
print("=" * 78)
print("SELF-CHECK  ->", path)
print("=" * 78)
ok = True


def chk(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}{('  ' + detail) if detail else ''}")


got = list(csv.DictReader(open(path)))
chk("header matches required schema", list(got[0].keys()) == HEADER)
chk("row count = 80 (40 per country)", len(got) == 80, f"got {len(got)}")
for c in ("DRC", "Uganda"):
    chk(f"{c}: 40 rows", sum(1 for r in got if r["country"] == c) == 40)

idxd = {}
for r in got:
    idxd[(r["country"], r["metric"], r["event"], r["horizon"])] = float(r["probability"])

bad = []
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        for h, _ in HORIZONS:
            ct = idxd[(c, m, "continued_trend", h)]
            an = idxd[(c, m, "any_substantial_change", h)]
            pl = idxd[(c, m, "plateau", h)]
            pk = idxd[(c, m, "peak_decline", h)]
            re_ = idxd[(c, m, "reacceleration", h)]
            if abs(ct + an - 1.0) > 0.011:
                bad.append(("sum1", c, m, h, ct + an))
            if abs(an - (pl + pk + re_)) > 0.011:
                bad.append(("decomp", c, m, h, an, pl + pk + re_))
chk("continued_trend + any_substantial_change = 1 at every cell (16/16)",
    not [b for b in bad if b[0] == "sum1"])
chk("any_substantial_change = plateau + peak_decline + reacceleration (16/16)",
    not [b for b in bad if b[0] == "decomp"])

vals = [float(r["probability"]) for r in got]
chk("all probabilities in [0,1]", all(0.0 <= v_ <= 1.0 for v_ in vals))
chk("all probabilities strictly interior (no 0.00 / 1.00)",
    all(0.0 < v_ < 1.0 for v_ in vals), f"min {min(vals):.2f}, max {max(vals):.2f}")

lagfail = []
for c in ("DRC", "Uganda"):
    for h, _ in HORIZONS:
        dc = idxd[(c, "deaths", "any_substantial_change", h)]
        cc = idxd[(c, "cases", "any_substantial_change", h)]
        if dc > cc + 1e-9:
            lagfail.append((c, h, dc, cc))
chk("deaths any_substantial_change <= cases at every horizon", not lagfail,
    "DRC " + "/".join(f"{idxd[('DRC','deaths','any_substantial_change',h)]:.2f}" for h, _ in HORIZONS)
    + " <= " + "/".join(f"{idxd[('DRC','cases','any_substantial_change',h)]:.2f}" for h, _ in HORIZONS)
    + "; Uganda "
    + "/".join(f"{idxd[('Uganda','deaths','any_substantial_change',h)]:.2f}" for h, _ in HORIZONS)
    + " <= "
    + "/".join(f"{idxd[('Uganda','cases','any_substantial_change',h)]:.2f}" for h, _ in HORIZONS))

hdates = [d for _, d in HORIZONS]
chk("horizon dates are the 4 Sundays on/after forecast_date",
    all(d.weekday() == 6 for d in hdates) and hdates[0] >= FORECAST_DATE
    and (hdates[0] - FORECAST_DATE).days < 7,
    ", ".join(d.isoformat() for d in hdates))
chk("days_from_anchor DRC = 8/15/22/29",
    [ (d - ANCHOR['DRC']).days for d in hdates] == [8, 15, 22, 29])
chk("days_from_anchor Uganda = 26/33/40/47",
    [ (d - ANCHOR['Uganda']).days for d in hdates] == [26, 33, 40, 47])

# monotonicity is NOT required; report where it is deliberately broken
print("\n  non-monotone series across horizons (endpoint comparisons, deliberate):")
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        for e in ("plateau", "peak_decline", "reacceleration", "continued_trend",
                  "any_substantial_change"):
            s = [idxd[(c, m, e, h)] for h, _ in HORIZONS]
            up = all(s[i] <= s[i + 1] for i in range(3))
            dn = all(s[i] >= s[i + 1] for i in range(3))
            if not (up or dn):
                print(f"    {c:6s} {m:6s} {e:24s} {s}")

print("\n  emitted probability table")
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        print(f"    {c} {m}")
        for h, hd in HORIZONS:
            ct, pl, pk, re_ = P[(c, m)][h]
            print(f"      {h} {hd}  continued {ct:.2f} | plateau {pl:.2f} | peak_decline {pk:.2f} "
                  f"| reaccel {re_:.2f} || any {pl+pk+re_:.2f}")

print("\n" + "=" * 78)
print("OVERALL:", "PASS" if ok else "FAIL")
print("=" * 78)
