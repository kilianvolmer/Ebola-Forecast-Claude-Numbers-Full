#!/usr/bin/env python3
"""Evidence / diagnostics for the 2026-08-18 combined Bundibugyo EVD forecast set.

Reads ONLY data/processed/ (plus the DRC metadata JSON for provenance of the
PDF-grid fallback rows).  Produces every outbreak figure quoted in
reasoning/2026-08-18_all-forecast-full.md.

Run:  python3 scripts/all_forecast_evidence_2026-08-18.py
"""
from __future__ import annotations

import csv
import json
import math
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRC_CSV = ROOT / "data" / "processed" / "DRC_numerical_data_daily.csv"
DRC_META = ROOT / "data" / "processed" / "DRC_numerical_data_daily_metadata.json"
UG_CASES = ROOT / "data" / "processed" / "uganda" / "numerical_data_uganda_cases.csv"
UG_VALS = ROOT / "data" / "processed" / "uganda" / "numerical_data_uganda_numerical_values.csv"
UG_META = ROOT / "data" / "processed" / "uganda" / "numerical_data_uganda_metadata.json"

FORECAST_DATE = date(2026, 8, 18)


def f(x):
    x = (x or "").strip()
    return None if x == "" else float(x)


# ---------------------------------------------------------------------------
# 1. LOAD + CLEAN THE DRC DAILY SERIES
# ---------------------------------------------------------------------------
raw = []
with DRC_CSV.open() as fh:
    for r in csv.DictReader(fh):
        raw.append({
            "date": date.fromisoformat(r["date"]),
            "cases": f(r["national_cumulative_confirmed_cases"]),
            "deaths": f(r["national_cumulative_confirmed_deaths"]),
            "rec": f(r["national_cumulative_recovered_cases"]),
            "susp": f(r["national_cumulative_suspected_cases"]),
            "iso": f(r["national_suspected_cases_in_isolation"]),
            "inv": f(r["national_suspected_cases_under_investigation"]),
        })
raw.sort(key=lambda d: d["date"])

print("=" * 78)
print("1. DRC RAW SERIES -- DATA-QUALITY SCREEN")
print("=" * 78)

# (a) hard parse artifact: 2026-08-06 (cases 5 / deaths 53 against 3973 / 1801)
DROP = {date(2026, 8, 6)}
# (b) label-swap repair on the three PDF-grid fallback days 08-12..08-14.
#     metadata insp_gap_fallbacks stores deaths=634/749/777 and recovered=
#     2184/2214/2272.  Cumulative deaths were 2128 on 08-11 and 2325 on 08-15
#     (both correctly parsed rows); cumulative recovered were 918 and 1040.
#     634 < 918 and 2184 > 1040, so the two labels are transposed: the value
#     filed as "recovered" is in fact cumulative confirmed deaths, and the value
#     filed as "deaths" is a third indicator (isolation stock was 570 on 08-11).
SWAP = {date(2026, 8, 12), date(2026, 8, 13), date(2026, 8, 14)}

meta = json.loads(DRC_META.read_text())
gap = {g["date"]: g for g in meta["insp_gap_fallbacks"]}
for d in sorted(SWAP | DROP):
    g = gap.get(d.isoformat())
    if g:
        print(f"  {d}  PDF-grid fallback, sitrep n{g['report_number']}  {g['post_url']}")
        print(f"        stored -> {g['values']}")

rows = []
for r in raw:
    if r["date"] in DROP:
        continue
    if r["date"] in SWAP:
        r = dict(r)
        r["deaths"], r["rec"] = r["rec"], None
    rows.append(r)

# monotonicity screen on the two forecast metrics
last_c = last_d = -1.0
kept = []
for r in rows:
    ok = True
    if r["cases"] is not None and r["cases"] < last_c:
        ok = False
    if r["deaths"] is not None and r["deaths"] < last_d:
        ok = False
    if not ok:
        print(f"  monotonicity screen DROPS {r['date']}: cases={r['cases']} deaths={r['deaths']}")
        continue
    if r["cases"] is not None:
        last_c = r["cases"]
    if r["deaths"] is not None:
        last_d = r["deaths"]
    kept.append(r)
rows = kept

C = {r["date"]: r["cases"] for r in rows if r["cases"] is not None}
D = {r["date"]: r["deaths"] for r in rows if r["deaths"] is not None}
REC = {r["date"]: r["rec"] for r in rows if r["rec"] is not None}
ISO = {r["date"]: r["iso"] for r in rows if r["iso"] is not None}
INV = {r["date"]: r["inv"] for r in rows if r["inv"] is not None}

anchor_date = max(C)
print(f"\n  latest reliable DRC row: {anchor_date}  cases={C[anchor_date]:.0f} "
      f"deaths={D[anchor_date]:.0f} recovered={REC[anchor_date]:.0f}")
print(f"  weekday of anchor: {anchor_date.strftime('%A')}")

print("\n  daily increments, 2026-08-01 onward (obs-to-obs, /day in brackets):")
prev = None
for d in sorted(C):
    if d < date(2026, 8, 1):
        prev = d
        continue
    if prev is not None:
        n = (d - prev).days
        print(f"    {prev} -> {d} ({n}d): cases +{C[d]-C[prev]:6.0f} ({(C[d]-C[prev])/n:6.1f}/d)"
              f"   deaths +{D[d]-D[prev]:5.0f} ({(D[d]-D[prev])/n:5.1f}/d)")
    prev = d

# ---------------------------------------------------------------------------
# 2. WEEKLY (WEEK ENDING SUNDAY) SERIES
# ---------------------------------------------------------------------------
print()
print("=" * 78)
print("2. DRC WEEKLY SERIES, WEEK ENDING SUNDAY")
print("=" * 78)
for d in [date(2026, 7, 19), date(2026, 8, 2), date(2026, 8, 9), date(2026, 8, 16),
          date(2026, 8, 23)]:
    assert d.strftime("%A") == "Sunday", d
print("  verified: 07-19, 08-02, 08-09, 08-16, 08-23 are Sundays (week ending = Sunday)")

SUNDAYS = []
d = date(2026, 6, 21)
while d <= date(2026, 8, 16):
    SUNDAYS.append(d)
    d += timedelta(days=7)


def interp(series, d):
    """cumulative value at date d; linear interpolation between observed days."""
    if d in series:
        return series[d], "obs"
    ks = sorted(series)
    before = [k for k in ks if k < d]
    after = [k for k in ks if k > d]
    if not before:
        return None, "na"
    if not after:
        return None, "na"
    a, b = before[-1], after[0]
    w = (d - a).days / (b - a).days
    return series[a] + w * (series[b] - series[a]), f"interp {a}..{b}"


# 2026-07-22 retrospective batch (kept from prior rounds, recomputed here)
nb = [date(2026, 7, 20), date(2026, 7, 21), date(2026, 7, 23)]
base_c = (C[date(2026, 7, 21)] - C[date(2026, 7, 19)]) / 2.0
base_c = ((C[date(2026, 7, 21)] - C[date(2026, 7, 19)]) + (C[date(2026, 7, 23)] - C[date(2026, 7, 22)])) / 3.0
base_d = ((D[date(2026, 7, 21)] - D[date(2026, 7, 19)]) + (D[date(2026, 7, 23)] - D[date(2026, 7, 22)])) / 3.0
spike_c = C[date(2026, 7, 22)] - C[date(2026, 7, 21)]
spike_d = D[date(2026, 7, 22)] - D[date(2026, 7, 21)]
EXC_C = spike_c - base_c
EXC_D = spike_d - base_d
print(f"\n  2026-07-22 batch: +{spike_c:.0f} cases / +{spike_d:.0f} deaths in one day "
      f"(neighbour-day baseline {base_c:.1f} / {base_d:.1f}) -> excess {EXC_C:.0f} cases, "
      f"{EXC_D:.0f} deaths; batch CFR {spike_d/spike_c:.3f}")

print("\n  week ending |   new cases  wk/wk |  new deaths  wk/wk |  D/C same week | note")
weekly = []
for i in range(1, len(SUNDAYS)):
    s0, s1 = SUNDAYS[i - 1], SUNDAYS[i]
    c0, n0 = interp(C, s0)
    c1, n1 = interp(C, s1)
    d0, _ = interp(D, s0)
    d1, _ = interp(D, s1)
    note = ""
    if c1 is None:  # partial final week
        last = max(k for k in C if k <= s1)
        obs = (last - s0).days
        nc = (C[last] - c0) * 7.0 / obs
        nd = (D[last] - d0) * 7.0 / obs
        note = f"partial {obs}/7 obs to {last}, scaled x7/{obs} (raw {C[last]-c0:.0f}/{D[last]-d0:.0f})"
    else:
        nc, nd = c1 - c0, d1 - d0
    rawc, rawd = nc, nd
    if s1 == date(2026, 7, 26):
        nc -= EXC_C
        nd -= EXC_D
        note = f"de-spiked (raw {rawc:.0f}/{rawd:.0f})"
    if n0.startswith("interp") or (c1 is not None and n1.startswith("interp")):
        note = (note + " " if note else "") + "interp endpoint"
    weekly.append((s1, nc, nd, note))
for i, (s1, nc, nd, note) in enumerate(weekly):
    rc = nc / weekly[i - 1][1] if i else float("nan")
    rd = nd / weekly[i - 1][2] if i else float("nan")
    print(f"  {s1}  | {nc:8.1f}  {rc:6.3f} | {nd:8.1f}  {rd:6.3f} |     {nd/nc:6.3f}     | {note}")

W = {s: (nc, nd) for s, nc, nd, _ in weekly}

# ---------------------------------------------------------------------------
# 3. GROWTH DIAGNOSTICS
# ---------------------------------------------------------------------------
print()
print("=" * 78)
print("3. GROWTH DIAGNOSTICS (de-spiked)")
print("=" * 78)
S = [s for s, _, _, _ in weekly]
last = S[-1]
# Wallinga-Lipsitch gamma proxy with the reviewed EVD generation time
GT_MEAN, GT_SD = 15.4, 9.3
k_gt = (GT_MEAN / GT_SD) ** 2
th_gt = GT_SD ** 2 / GT_MEAN
print(f"  Wallinga-Lipsitch: Rt = (1 + r*theta)^k with GT mean {GT_MEAN} d, SD {GT_SD} d "
      f"-> k={k_gt:.3f}, theta={th_gt:.3f} d")
print("\n  window | geo weekly growth (cases) | Rt proxy | geo weekly growth (deaths)")
for w in (1, 2, 3, 4, 6):
    if len(S) <= w:
        continue
    gc = (W[S[-1]][0] / W[S[-1 - w]][0]) ** (1 / w)
    gd = (W[S[-1]][1] / W[S[-1 - w]][1]) ** (1 / w)
    r = math.log(gc) / 7.0
    rt = (1 + r * th_gt) ** k_gt
    print(f"   {w:2d} wk  |          {gc:.4f}          |  {rt:.3f}   |        {gd:.4f}")

# log-linear fits on de-spiked daily incidence
inc = []
ks = sorted(C)
for i in range(1, len(ks)):
    a, b = ks[i - 1], ks[i]
    n = (b - a).days
    per_c = (C[b] - C[a]) / n
    per_d = (D[b] - D[a]) / n if b in D and a in D else None
    for j in range(n):
        day = a + timedelta(days=j + 1)
        cc, dd = per_c, per_d
        if day == date(2026, 7, 22):
            cc -= EXC_C
            dd = (dd - EXC_D) if dd is not None else None
        inc.append((day, cc, dd))


def loglin(days_back):
    sub = [(d, c) for d, c, _ in inc if (anchor_date - d).days < days_back and c > 0]
    n = len(sub)
    xs = [(d - anchor_date).days for d, _ in sub]
    ys = [math.log(c) for _, c in sub]
    mx, my = sum(xs) / n, sum(ys) / n
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    a = my - b * mx
    return b, math.exp(a), n


print("\n  log-linear fits to de-spiked daily new confirmed cases ending", anchor_date)
for wdays in (14, 21, 28):
    b, lvl, n = loglin(wdays)
    print(f"    last {wdays:2d} d (n={n:2d}): r = {b:+.4f}/day  (weekly x{math.exp(7*b):.3f}), "
          f"level at anchor {lvl:.1f}/day")

for wdays in (7, 14):
    sub = [c for d, c, _ in inc if 0 <= (anchor_date - d).days < wdays]
    subd = [x for d, _, x in inc if 0 <= (anchor_date - d).days < wdays and x is not None]
    print(f"    trailing {wdays:2d}-day mean: {sum(sub)/len(sub):.1f} cases/day, "
          f"{sum(subd)/len(subd):.1f} deaths/day")

# ---------------------------------------------------------------------------
# 4. SURVEILLANCE / ARTIFACT DIAGNOSTICS
# ---------------------------------------------------------------------------
print()
print("=" * 78)
print("4. SURVEILLANCE INDICATORS")
print("=" * 78)
print("  suspects in isolation (stock):")
for d in sorted(ISO):
    if d >= date(2026, 7, 20):
        print(f"    {d}: {ISO[d]:.0f}")
print("  suspects under investigation (stock):")
for d in sorted(INV):
    if d >= date(2026, 7, 20):
        print(f"    {d}: {INV[d]:.0f}")
print("  recovered (cumulative):")
prevd = None
for d in sorted(REC):
    if d >= date(2026, 7, 20):
        rate = "" if prevd is None else f"  ({(REC[d]-REC[prevd])/ (d-prevd).days:5.1f}/day)"
        print(f"    {d}: {REC[d]:.0f}{rate}")
        prevd = d

print()
print("=" * 78)
print("5. CFR DIAGNOSTICS AT THE ANCHOR")
print("=" * 78)
ca, da = C[anchor_date], D[anchor_date]
ra = REC[anchor_date]
print(f"  naive cumulative                 {da:.0f}/{ca:.0f} = {da/ca:.4f}")
for lag in (5, 7, 10, 14):
    v, note = interp(C, anchor_date - timedelta(days=lag))
    if v:
        print(f"  lag-{lag:2d} d  deaths(t)/cases(t-{lag})  {da:.0f}/{v:.0f} = {da/v:.4f}   [{note}]")
print(f"  resolved outcome D/(D+R)         {da:.0f}/{da+ra:.0f} = {da/(da+ra):.4f}")
print(f"  cases with no recorded outcome   {ca-da-ra:.0f}/{ca:.0f} = {(ca-da-ra)/ca:.4f}")
print(f"  investigations per confirmed case {max(INV.values()):.0f} (last, {max(INV)}) / {ca:.0f} "
      f"= {max(INV.values())/ca:.2f}")
print("  weekly deaths / same-week cases (last 5 weeks): "
      + ", ".join(f"{W[s][1]/W[s][0]:.3f}" for s in S[-5:]))

# phi solve: deaths_week = phi * (0.6*lambda_week + 0.4*lambda_{week-1})
print("\n  phi solved from deaths_w = phi*(0.60*cases_w + 0.40*cases_{w-1}):")
for i in range(len(S) - 4, len(S)):
    ph = W[S[i]][1] / (0.60 * W[S[i]][0] + 0.40 * W[S[i - 1]][0])
    print(f"    w/e {S[i]}: phi = {ph:.4f}")

# ---------------------------------------------------------------------------
# 6. UGANDA
# ---------------------------------------------------------------------------
print()
print("=" * 78)
print("6. UGANDA")
print("=" * 78)
ug = []
with UG_CASES.open() as fh:
    for r in csv.DictReader(fh):
        ug.append((date.fromisoformat(r["date"]), int(r["new_confirmed_cases"]),
                   int(r["cumulative_confirmed_cases"])))
ug.sort()
last_nonzero = max(d for d, n, _ in ug if n > 0)
ug_last = ug[-1]
print(f"  case series {ug[0][0]} .. {ug_last[0]}  ({len(ug)} rows)")
print(f"  cumulative confirmed = {ug_last[2]}, last non-zero day = {last_nonzero}")
zero_days = sum(1 for d, n, _ in ug if d > last_nonzero)
print(f"  consecutive OBSERVED zero reporting days after the last case: {zero_days}")
print(f"  days since last case, to forecast_date {FORECAST_DATE}: "
      f"{(FORECAST_DATE - last_nonzero).days}   "
      f"(= {(FORECAST_DATE - last_nonzero).days/7:.2f} weeks)")
print(f"  days for which zero reporting is OBSERVED: {(ug_last[0]-last_nonzero).days} "
      f"(= {(ug_last[0]-last_nonzero).days/7:.2f} weeks)")
print(f"  dashboard staleness at forecast_date: {(FORECAST_DATE - ug_last[0]).days} days")

with UG_VALS.open() as fh:
    ugv = list(csv.DictReader(fh))
snap = ugv[-1]
print("  latest snapshot:", {k: v for k, v in snap.items()})
identical = ugv[0] == ugv[-1] if len(ugv) > 1 else False
print(f"  snapshot identical to the previous one (dashboard frozen): {identical}")
ugm = json.loads(UG_META.read_text())
print(f"  dashboard as-of: {ugm['dashboard_as_of_text']} ; {ugm['dashboard_updated_relative']}")

# Jeffreys weekly importation hazards from 0 events
for label, wk in (("full elapsed window", (FORECAST_DATE - last_nonzero).days / 7),
                  ("observed-zero window", (ug_last[0] - last_nonzero).days / 7)):
    print(f"  Jeffreys weekly importation hazard, {label} ({wk:.2f} wk): "
          f"0.5/({wk:.2f}+1) = {0.5/(wk+1):.4f}/week")

# ---------------------------------------------------------------------------
# 7. TRUNCATION OF THE CURRENT WEEK
# ---------------------------------------------------------------------------
print()
print("=" * 78)
print("7. CURRENT REPORTING WEEK / TRUNCATION")
print("=" * 78)
cwe = date(2026, 8, 16)
print(f"  current_week_ending = {cwe} ({cwe.strftime('%A')}); cohort {cwe - timedelta(days=6)} .. {cwe}")
print(f"  anchor_date = {anchor_date}; days of that cohort observed at the anchor: "
      f"{(anchor_date - (cwe - timedelta(days=6))).days + 1}/7")
print(f"  mean age of the cohort at the anchor = "
      f"{sum((anchor_date - (cwe - timedelta(days=6) + timedelta(days=i))).days for i in range(7))/7:.2f} days")

# how much did the PREVIOUS round's partial week under-read?
print("\n  RETROSPECTIVE CHECK on last round's partial-week scaling:")
c0809 = C[date(2026, 8, 9)]
c0802 = C[date(2026, 8, 2)]
print(f"    w/e 08-09 as seen on 2026-08-11 (6 of 7 days, to 08-08): "
      f"{C[date(2026,8,8)]-c0802:.0f} raw -> {(C[date(2026,8,8)]-c0802)*7/6:.0f} scaled")
print(f"    w/e 08-09 complete (to 08-09):                            {c0809-c0802:.0f}")
print(f"    -> the x7/6 scaling UNDER-read the completed week by "
      f"{(c0809-c0802)/((C[date(2026,8,8)]-c0802)*7/6)-1:+.1%}")
d0809 = D[date(2026, 8, 9)]
d0802 = D[date(2026, 8, 2)]
print(f"    deaths: scaled {(D[date(2026,8,8)]-d0802)*7/6:.0f} vs complete {d0809-d0802:.0f} "
      f"({(d0809-d0802)/((D[date(2026,8,8)]-d0802)*7/6)-1:+.1%})")

print("\n  day-of-week mean of de-spiked daily new confirmed cases (last 28 d):")
dow = {}
for d, c, _ in inc:
    if 0 <= (anchor_date - d).days < 28:
        dow.setdefault(d.strftime("%a"), []).append(c)
for k in ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"):
    if k in dow:
        print(f"    {k}: n={len(dow[k])}  mean {sum(dow[k])/len(dow[k]):6.1f}")

# ---------------------------------------------------------------------------
# 8. ROBUSTNESS: DROP THE 08-12..08-14 ROWS ENTIRELY
# ---------------------------------------------------------------------------
print()
print("=" * 78)
print("8. ROBUSTNESS -- weekly totals if 08-12..08-14 are DROPPED instead of repaired")
print("=" * 78)
print("  w/e 08-09 is an obs-to-obs difference 08-02 -> 08-09 and is unaffected.")
print("  w/e 08-16 partial uses 08-09 -> 08-15 endpoints, both correctly parsed rows,")
print("  so it too is unaffected.  The repair only changes the intra-week daily shape.")
print(f"    cases  08-09 -> 08-15: {C[date(2026,8,15)]-C[date(2026,8,9)]:.0f} over 6 d")
print(f"    deaths 08-09 -> 08-15: {D[date(2026,8,15)]-D[date(2026,8,9)]:.0f} over 6 d")
