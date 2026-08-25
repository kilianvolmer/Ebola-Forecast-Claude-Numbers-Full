#!/usr/bin/env python3
"""Self-check for forecasts/future_underreporting/2026-08-25_full.csv.

Verifies, for every (country, metric):
  * header exactly as specified, 18 rows per country (9 per metric);
  * every fraction in [0, 1] and off the 0.000 / 1.000 extremes;
  * quantile ordering lo90 <= lo50 <= median <= hi50 <= hi90;
  * unreported_this_week ~= sum_k late_report_+k + still_unreported_+4;
  * still_unreported_+k = unreported_this_week - sum_{j<=k} late_report_+j;
  * still_unreported non-increasing in k;
  * horizons and horizon_week_endings correct for the stated current_week_ending;
  * the bridge still_unreported_+4 > the imported permanent undercount.

It also reproduces the Uganda first-refresh diagnostic that drives that
country's +1 / +2 split, so the boundary effect discussed in the reasoning file
is auditable.
"""
from __future__ import annotations

import csv
import datetime as dt
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import gamma as gamma_dist

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
CSV = ROOT / "forecasts/future_underreporting/2026-08-25_full.csv"
UNDERREP = ROOT / "forecasts/underreporting/2026-08-18_full.csv"

HEADER = ["forecast_date", "anchor_date", "current_week_ending", "country",
          "metric", "quantity", "horizon", "horizon_week_ending",
          "median", "lo50", "hi50", "lo90", "hi90"]
CWE = dt.date(2026, 8, 22)
TOL = 0.0015
fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


with CSV.open() as fh:
    rdr = csv.reader(fh)
    head = next(rdr)
    raw = [r for r in rdr]
check(head == HEADER, f"header mismatch: {head}")

rows = [dict(zip(HEADER, r)) for r in raw]
by = defaultdict(dict)
per_country = defaultdict(int)
for r in rows:
    per_country[r["country"]] += 1
    key = (r["country"], r["metric"])
    q = r["quantity"]
    vals = {k: float(r[k]) for k in ("median", "lo50", "hi50", "lo90", "hi90")}
    for k, v in vals.items():
        check(0.0 <= v <= 1.0, f"{key} {q} {r['horizon']} {k}={v} outside [0,1]")
        check(0.0 < v < 1.0, f"{key} {q} {r['horizon']} {k}={v} at a 0/1 extreme")
    check(vals["lo90"] <= vals["lo50"] <= vals["median"] <= vals["hi50"] <= vals["hi90"],
          f"{key} {q} {r['horizon']} quantiles out of order: {vals}")
    check(r["current_week_ending"] == CWE.isoformat(),
          f"{key} {q} bad current_week_ending {r['current_week_ending']}")
    h = r["horizon"]
    k = 0 if h == "0" else int(h)
    check(r["horizon_week_ending"] == (CWE + dt.timedelta(days=7 * k)).isoformat(),
          f"{key} {q} horizon {h} -> {r['horizon_week_ending']} (expected "
          f"{(CWE + dt.timedelta(days=7*k)).isoformat()})")
    check((q == "unreported_this_week") == (h == "0"),
          f"{key} {q} at horizon {h}: horizon 0 must be unreported_this_week and vice versa")
    by[key][(q, h)] = vals

for c, n in per_country.items():
    check(n == 18, f"{c}: {n} rows (expected 18)")
check(len(rows) == 36, f"{len(rows)} data rows (expected 36)")

perm = {}
with UNDERREP.open() as fh:
    for r in csv.DictReader(fh):
        if r["quantity"] == "underreporting_rate":
            perm[(r["country"], r["metric"])] = float(r["median"])

print(f"{'country/metric':16} {'unrep':>7} {'sum_late':>9} {'still+4':>8} {'sum+still':>10} "
      f"{'coherent':>9} {'monotone':>9} {'perm':>6} {'bridge':>7}")
for key, d in by.items():
    u = d[("unreported_this_week", "0")]["median"]
    late = [d[("late_report_fraction", f"+{k}")]["median"] for k in range(1, 5)]
    still = [d[("still_unreported_fraction", f"+{k}")]["median"] for k in range(1, 5)]
    tot = sum(late) + still[3]
    check(abs(tot - u) <= TOL, f"{key}: sum(late)+still_+4 = {tot:.3f} != unreported {u:.3f}")
    for k in range(1, 5):
        expect = u - sum(late[:k])
        check(abs(still[k - 1] - expect) <= TOL,
              f"{key}: still_+{k} = {still[k-1]:.3f} != unreported - cum_late = {expect:.3f}")
    mono = all(still[i] >= still[i + 1] - 1e-9 for i in range(3))
    check(mono, f"{key}: still_unreported not non-increasing: {still}")
    p = perm[key]
    check(still[3] > p - 1e-9,
          f"{key}: still_+4 {still[3]:.3f} < permanent undercount {p:.3f} (bridge violated)")
    print(f"{key[0]+'/'+key[1]:16} {u:7.3f} {sum(late):9.3f} {still[3]:8.3f} {tot:10.3f} "
          f"{'OK' if abs(tot-u) <= TOL else 'FAIL':>9} {'OK' if mono else 'FAIL':>9} "
          f"{p:6.3f} {'OK' if still[3] > p else 'FAIL':>7}")

# ---------------------------------------------- Uganda first-refresh diagnostic
print()
print("Uganda first-refresh diagnostic (why the +1 / +2 split moved)")
RNG = np.random.default_rng(1)
N = 400_000


def first_refresh(last_day, gap_median, gap_lo90, gap_hi90, g1_min, cv=0.5):
    sigma = (np.log(gap_hi90) - np.log(gap_lo90)) / (2 * 1.6448536269514722)
    mu = np.exp(np.log(gap_median) + sigma * RNG.standard_normal(N))
    shape = 1.0 / cv ** 2
    scale = mu / shape
    p_lo = gamma_dist.cdf(g1_min, a=shape, scale=scale)
    u = p_lo + (1.0 - p_lo) * RNG.uniform(0.0, 1.0, N)
    g = gamma_dist.ppf(np.clip(u, 0.0, 1 - 1e-12), a=shape, scale=scale)
    return last_day + g


for tag, args in (("2026-08-18 run (last refresh day -12, G1 > 21, gap median 16)",
                   (-12.0, 16.0, 9.0, 29.0, 21.0)),
                  ("2026-08-25 run (last refresh day -19, G1 > 28, gap median 20)",
                   (-19.0, 20.0, 12.0, 34.0, 28.0))):
    t = first_refresh(*args)
    med = float(np.median(t))
    print(f"  {tag}")
    print(f"     median first refresh = day {med:.1f}   "
          f"(week +1 ends day 13, week +2 ends day 20)")
    print(f"     P(first refresh <= day 13) = {float((t <= 13).mean()):.3f};  "
          f"<= day 20 = {float((t <= 20).mean()):.3f}")
print("  -> the median first refresh crossed the day-13 boundary between the two runs,")
print("     which is why Uganda's median late_+1 / late_+2 split moved so sharply while")
print("     the 90% intervals barely narrowed.  The quiescent branch carries weight")
print("     (1 - s); the reactive branch (s ~ Beta(mean 0.45, sd 0.28)) supplies the")
print("     upper part of every Uganda interval.")

print()
if fails:
    print(f"FAILED {len(fails)} check(s):")
    for f in fails:
        print("  -", f)
    raise SystemExit(1)
print(f"ALL CHECKS PASSED  ({len(rows)} rows, {len(by)} country-metric groups)")
