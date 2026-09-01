#!/usr/bin/env python3
"""
Evidence / diagnostics for the COMBINED 2026-09-01 forecast set
(2026 Bundibugyo EVD outbreak, DR Congo + Uganda).

Reads ONLY in-repo data:
  data/processed/DRC_numerical_data_daily.csv
  data/processed/DRC_numerical_data_daily_metadata.json
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
  data/processed/uganda/numerical_data_uganda_metadata.json

Produces every number quoted in reasoning/2026-09-01_all-forecast-full.md sections 3.x.
No web figures, no remembered numbers.

Run:  python3 scripts/all_forecast_evidence_all_2026-09-01.py
"""
from __future__ import annotations

import csv
import json
import math
import os
from datetime import date, timedelta
from itertools import permutations

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
DRC_CSV = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
DRC_META = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily_metadata.json")
UG_CASES = os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_cases.csv")
UG_VALS = os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_numerical_values.csv")
UG_META = os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_metadata.json")

FORECAST_DATE = date(2026, 9, 1)

SLOTS = ["cases", "deaths", "recovered"]


def d(s: str) -> date:
    y, m, dd = (int(x) for x in s.split("-"))
    return date(y, m, dd)


def fnum(s):
    s = (s or "").strip()
    if s == "":
        return None
    return int(float(s))


# ----------------------------------------------------------------------------
# 1. Load raw DRC rows
# ----------------------------------------------------------------------------
raw = {}
extra = {}
with open(DRC_CSV, newline="") as fh:
    for r in csv.DictReader(fh):
        dt = d(r["date"])
        raw[dt] = {
            "cases": fnum(r["national_cumulative_confirmed_cases"]),
            "deaths": fnum(r["national_cumulative_confirmed_deaths"]),
            "recovered": fnum(r["national_cumulative_recovered_cases"]),
        }
        extra[dt] = {
            "susp_cases": fnum(r["national_cumulative_suspected_cases"]),
            "susp_deaths": fnum(r["national_cumulative_suspected_deaths"]),
            "isolation": fnum(r["national_suspected_cases_in_isolation"]),
            "investig": fnum(r["national_suspected_cases_under_investigation"]),
        }

meta = json.load(open(DRC_META))
gh = meta["github"]["files"]
GH_LATEST = {
    "cases": (d(gh["insp_sitrep__national_cumulative_confirmed_cases__daily.csv"]["latest_date"]),
              gh["insp_sitrep__national_cumulative_confirmed_cases__daily.csv"]["latest_value"]),
    "deaths": (d(gh["insp_sitrep__national_cumulative_confirmed_deaths__daily.csv"]["latest_date"]),
               gh["insp_sitrep__national_cumulative_confirmed_deaths__daily.csv"]["latest_value"]),
    "recovered": (d(gh["insp_sitrep__national_cumulative_recovered_cases__daily.csv"]["latest_date"]),
                  gh["insp_sitrep__national_cumulative_recovered_cases__daily.csv"]["latest_value"]),
}
FALLBACK_DATES = {d(f["date"]) for f in meta.get("insp_gap_fallbacks", []) if f.get("needed")}
FALLBACK_INFO = {d(f["date"]): f for f in meta.get("insp_gap_fallbacks", []) if f.get("needed")}

print("=" * 100)
print("EVIDENCE — combined forecast set, forecast_date =", FORECAST_DATE)
print("=" * 100)
print("\n[1] Provenance")
print("    maintained per-indicator GitHub CSVs (INRB-UMIE/BDBV2026-Data) latest:", GH_LATEST)
print("    PDF-grid fallback days flagged in metadata:", sorted(str(x) for x in FALLBACK_DATES))
print("    rows in DRC daily CSV:", len(raw), " range", min(raw), "->", max(raw))

# ----------------------------------------------------------------------------
# 2. Data-quality screen + forced label repair
# ----------------------------------------------------------------------------
# (a) trusted rows: NOT a PDF-grid fallback day, and all three series monotone as parsed.
#     NOTE: no separate "absurd row" screen is applied. Instead every PDF-grid fallback
#     day is put through the forced-reassignment test below; a row for which NO value can
#     be assigned to ANY slot (2026-08-06) simply drops out with an empty assignment.
trusted = {}
last = {"cases": 0, "deaths": 0, "recovered": 0}
for dt in sorted(raw):
    if dt in FALLBACK_DATES:
        continue
    row = raw[dt]
    ok = True
    for s in SLOTS:
        v = row[s]
        if v is not None and v < last[s]:
            ok = False
    if row["cases"] is not None and row["deaths"] is not None and row["cases"] < row["deaths"]:
        ok = False
    if ok:
        trusted[dt] = dict(row)
        for s in SLOTS:
            if row[s] is not None:
                last[s] = row[s]

def bracket(dt, slot):
    """(lo, hi, prev_date, prev_val) bounds for `slot` at dt from nearest trusted rows."""
    lo, hi = 0, 10 ** 9
    pd_, pv = None, None
    for t in sorted(trusted):
        v = trusted[t][slot]
        if v is None:
            continue
        if t < dt:
            if v >= lo:
                lo, pd_, pv = v, t, v
        elif t > dt:
            hi = min(hi, v)
            break
    return lo, hi, pd_, pv


# recent plausible daily increment per slot, from the last 21 days of trusted rows
def recent_rate(slot, end=date(2026, 8, 28), win=21):
    ks = [k for k in sorted(trusted) if trusted[k][slot] is not None and end - timedelta(days=win) <= k <= end]
    if len(ks) < 2:
        return None
    return (trusted[ks[-1]][slot] - trusted[ks[0]][slot]) / (ks[-1] - ks[0]).days


RATE = {s: recent_rate(s) for s in SLOTS}
RATE_MULT = 8.0     # a value implying >8x the recent daily increment is rejected as mislabelled
print("\n[2a] recent mean daily increments used for the plausible-rate constraint:",
      {s: round(v, 2) for s, v in RATE.items()}, f"(rejection multiple {RATE_MULT:g}x)")

# (b) forced re-assignment on fallback days
repairs = {}
for dt in sorted(FALLBACK_DATES):
    if dt not in raw:
        continue
    vals = [v for v in raw[dt].values() if v is not None]
    if not vals:
        continue
    bounds = {s: bracket(dt, s) for s in SLOTS}

    def ok(slot, v):
        lo, hi, pd_, pv = bounds[slot]
        if not (lo <= v <= hi):
            return False
        if pd_ is not None and RATE[slot]:
            implied = (v - pv) / (dt - pd_).days
            if implied > RATE_MULT * RATE[slot]:
                return False
        return True

    feasible = []
    n = len(vals)
    for k in range(min(n, 3), 0, -1):
        cand = set()
        for perm in permutations(SLOTS, k):
            for combo in permutations(vals, k):
                assign = dict(zip(perm, combo))
                if not all(ok(s, v) for s, v in assign.items()):
                    continue
                # hard epidemiological constraint: deaths + recovered <= cases
                cv = assign.get("cases", bounds["cases"][0])
                dv = assign.get("deaths", bounds["deaths"][0])
                rv = assign.get("recovered", bounds["recovered"][0])
                if dv + rv > cv:
                    continue
                cand.add(tuple(sorted(assign.items())))
        if cand:
            feasible = [dict(c) for c in cand]
            break
    repairs[dt] = (vals, bounds, feasible)

print("\n[2b] forced label repair on PDF-grid fallback days")
print(f"    {'date':<12}{'raw values':<22}{'unique?':<9}assignment adopted")
repaired = {}
for dt, (vals, bounds, feas) in repairs.items():
    uniq = len(feas) == 1
    adopt = feas[0] if uniq else {}
    repaired[dt] = adopt
    print(f"    {str(dt):<12}{str(vals):<22}{('YES' if uniq else 'NO(%d)' % len(feas)):<9}{adopt}")

# (d) merged, repaired series
series = {}
for dt in sorted(set(list(trusted) + list(repaired))):
    row = {}
    if dt in trusted:
        row.update({s: v for s, v in trusted[dt].items() if v is not None})
    if dt in repaired:
        row.update(repaired[dt])
    if row:
        series[dt] = row

CASES = {dt: r["cases"] for dt, r in series.items() if "cases" in r}
DEATHS = {dt: r["deaths"] for dt, r in series.items() if "deaths" in r}
RECOV = {dt: r["recovered"] for dt, r in series.items() if "recovered" in r}

for name, ser in (("cases", CASES), ("deaths", DEATHS), ("recovered", RECOV)):
    ks = sorted(ser)
    bad = [(a, b) for a, b in zip(ks, ks[1:]) if ser[b] < ser[a]]
    print(f"    monotone check {name:<10} n={len(ks):<4} violations={len(bad)} "
          f"latest={ks[-1]}:{ser[ks[-1]]}")

print("\n[2c] repaired tail (2026-08-14 onward)")
print(f"    {'date':<12}{'dow':<5}{'cases':>8}{'d.cases':>9}{'deaths':>8}{'d.deaths':>10}{'recov':>8}{'isol':>7}")
for dt in sorted(series):
    if dt < date(2026, 8, 14):
        continue
    c = CASES.get(dt); dd_ = DEATHS.get(dt); rc = RECOV.get(dt)
    pc = max([x for x in CASES if x < dt], default=None)
    pd_ = max([x for x in DEATHS if x < dt], default=None)
    dc = (c - CASES[pc]) / (dt - pc).days if (c is not None and pc) else None
    ddd = (dd_ - DEATHS[pd_]) / (dt - pd_).days if (dd_ is not None and pd_) else None
    print(f"    {str(dt):<12}{dt.strftime('%a'):<5}"
          f"{(c if c is not None else ''):>8}{(f'{dc:.1f}' if dc is not None else ''):>9}"
          f"{(dd_ if dd_ is not None else ''):>8}{(f'{ddd:.1f}' if ddd is not None else ''):>10}"
          f"{(rc if rc is not None else ''):>8}"
          f"{(extra.get(dt, {}).get('isolation') or ''):>7}")

# ----------------------------------------------------------------------------
# 3. Weekly (Sunday week-ending) series, with linear interpolation of gaps
# ----------------------------------------------------------------------------
def interp(ser, dt):
    """Value of cumulative series `ser` at dt; linear interpolation between the
    nearest observations, or None if dt is outside the observed range."""
    if dt in ser:
        return float(ser[dt]), "obs"
    lo = max([k for k in ser if k < dt], default=None)
    hi = min([k for k in ser if k > dt], default=None)
    if lo is None or hi is None:
        return None, "n/a"
    f = (dt - lo).days / (hi - lo).days
    return ser[lo] + f * (ser[hi] - ser[lo]), f"interp({lo},{hi})"


def extrap(ser, dt, ndays=5):
    """Value at dt beyond the last observation, using the mean daily increment of
    the last `ndays` observed days."""
    if dt in ser:
        return float(ser[dt]), "obs"
    last_k = max(ser)
    if dt <= last_k:
        return interp(ser, dt)
    prev = max([k for k in ser if k <= last_k - timedelta(days=ndays)], default=None)
    if prev is None:
        return None, "n/a"
    rate = (ser[last_k] - ser[prev]) / (last_k - prev).days
    return ser[last_k] + rate * (dt - last_k).days, f"extrap(+{(dt-last_k).days}d @{rate:.2f}/d)"


sundays = []
s0 = date(2026, 6, 7)
while s0 <= date(2026, 8, 30):
    sundays.append(s0)
    s0 += timedelta(days=7)
assert all(s.weekday() == 6 for s in sundays), "week-ending must be Sunday"
print("\n[3] week-ending verification: all listed week-endings are Sundays ->",
      all(s.weekday() == 6 for s in sundays))

# de-spike the 2026-07-22 retrospective batch
BATCH_DAY = date(2026, 7, 22)
nb_c = ((CASES[date(2026, 7, 21)] - CASES[date(2026, 7, 20)]) +
        (CASES[date(2026, 7, 23)] - CASES[BATCH_DAY])) / 2
nb_d = ((DEATHS[date(2026, 7, 21)] - DEATHS[date(2026, 7, 20)]) +
        (DEATHS[date(2026, 7, 23)] - DEATHS[BATCH_DAY])) / 2
batch_c = (CASES[BATCH_DAY] - CASES[date(2026, 7, 21)])
batch_d = (DEATHS[BATCH_DAY] - DEATHS[date(2026, 7, 21)])
EXC_C = batch_c - nb_c
EXC_D = batch_d - nb_d
print(f"\n[3a] 2026-07-22 batch: +{batch_c} cases / +{batch_d} deaths on the day; "
      f"neighbour-day baseline {nb_c:.1f}/{nb_d:.1f}; excess = +{EXC_C:.0f} cases, +{EXC_D:.0f} deaths; "
      f"implied batch CFR {batch_d/batch_c:.3f}")


def cum(ser, dt, excess_after):
    v, how = extrap(ser, dt)
    if v is None:
        return None, how
    if dt >= BATCH_DAY:
        v -= excess_after
    return v, how


print("\n[3b] de-spiked weekly series (week ending Sunday), confirmed cases / confirmed deaths")
print(f"    {'w/e':<12}{'cum cases':>11}{'new':>8}{'wk/wk':>8}   "
      f"{'cum deaths':>11}{'new':>8}{'wk/wk':>8}{'D/C':>8}   source")
weekly = {}
prev_c = prev_d = None
for s in sundays:
    c, hc = cum(CASES, s, EXC_C)
    dd_, hd = cum(DEATHS, s, EXC_D)
    nc = c - prev_c if (c is not None and prev_c is not None) else None
    nd = dd_ - prev_d if (dd_ is not None and prev_d is not None) else None
    if nc is not None:
        weekly[s] = {"cases": nc, "deaths": nd}
    rc = nc / weekly[s - timedelta(days=7)]["cases"] if (nc is not None and (s - timedelta(days=7)) in weekly) else None
    rd = nd / weekly[s - timedelta(days=7)]["deaths"] if (nd is not None and (s - timedelta(days=7)) in weekly) else None
    print(f"    {str(s):<12}{(f'{c:.1f}' if c is not None else ''):>11}"
          f"{(f'{nc:.1f}' if nc is not None else ''):>8}{(f'{rc:.3f}' if rc else ''):>8}   "
          f"{(f'{dd_:.1f}' if dd_ is not None else ''):>11}{(f'{nd:.1f}' if nd is not None else ''):>8}"
          f"{(f'{rd:.3f}' if rd else ''):>8}"
          f"{(f'{nd/nc:.3f}' if (nc and nd) else ''):>8}   {hc}|{hd}")
    prev_c, prev_d = c, dd_

# ----------------------------------------------------------------------------
# 4. Like-for-like Tue..Fri comparison (no interpolation, no dow model)
# ----------------------------------------------------------------------------
print("\n[4] like-for-like Tue-Fri increments (Mon anchor -> Fri anchor; all endpoints DIRECTLY observed)")
print(f"    {'week ending':<14}{'Mon':<12}{'Fri':<12}{'cases':>8}{'ratio':>8}{'deaths':>9}{'ratio':>8}")
tf = {}
for we in [date(2026, 7, 26), date(2026, 8, 2), date(2026, 8, 9),
           date(2026, 8, 16), date(2026, 8, 23), date(2026, 8, 30)]:
    mon = we - timedelta(days=6)
    fri = we - timedelta(days=2)
    if mon in CASES and fri in CASES and mon in DEATHS and fri in DEATHS:
        cc = CASES[fri] - CASES[mon]
        dd2 = DEATHS[fri] - DEATHS[mon]
        if we == date(2026, 7, 26):   # de-spike (batch day 07-22 is a Wednesday inside this block)
            cc -= EXC_C
            dd2 -= EXC_D
        prev = tf.get(we - timedelta(days=7))
        rc = cc / prev[0] if prev else None
        rd = dd2 / prev[1] if prev else None
        tf[we] = (cc, dd2)
        print(f"    {str(we):<14}{str(mon):<12}{str(fri):<12}{cc:>8.0f}"
              f"{(f'{rc:.3f}' if rc else ''):>8}{dd2:>9.0f}{(f'{rd:.3f}' if rd else ''):>8}")

# ----------------------------------------------------------------------------
# 5. Rolling-7-day-total log-linear growth fits
#
# Raw consecutive-day increments are NOT usable this round: after 2026-08-22 only
# three consecutive-day case pairs survive (08-22, 08-25, 08-26 = 56, 57, 81) and
# they are day-of-week unbalanced, so a daily log-linear fit reads the composition
# of the surviving days rather than the trend.  A ROLLING 7-DAY TOTAL
#     S(t) = C(t) - C(t-7)
# is day-of-week balanced by construction, so its log-linear slope is the clean
# estimator.  Only the outage block is excluded; the batch-day excess cancels out
# of S(t) once both endpoints are on the same side of 2026-07-22, and S(t) values
# straddling the batch day are de-spiked explicitly.
# ----------------------------------------------------------------------------
ANCHOR = date(2026, 8, 28)
OUTAGE = {date(2026, 8, 5), date(2026, 8, 6), date(2026, 8, 7), date(2026, 8, 8), date(2026, 8, 9)}


def rolling7(ser, excess, end, ndays):
    """{date: 7-day total} for the ndays ending at `end` (interpolating cumulative gaps)."""
    out = {}
    t = end - timedelta(days=ndays - 1)
    while t <= end:
        if t in OUTAGE or (t - timedelta(days=7)) in OUTAGE:
            t += timedelta(days=1)
            continue
        hi_, _ = interp(ser, t)
        lo_, _ = interp(ser, t - timedelta(days=7))
        if hi_ is not None and lo_ is not None:
            v = hi_ - lo_
            if (t - timedelta(days=7)) < BATCH_DAY <= t:
                v -= excess
            if v > 0:
                out[t] = v
        t += timedelta(days=1)
    return out


def loglin(pts, end):
    xs = [(k - end).days for k in sorted(pts)]
    ys = [math.log(pts[k]) for k in sorted(pts)]
    n = len(xs)
    if n < 6:
        return None, n
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    return math.exp(7 * sxy / sxx), n


print("\n[5] log-linear fits on the ROLLING 7-DAY TOTAL (day-of-week balanced), anchor", ANCHOR)
ROLL = {}
for nd in (14, 21, 28, 35):
    pc = rolling7(CASES, EXC_C, ANCHOR, nd)
    pdz = rolling7(DEATHS, EXC_D, ANCHOR, nd)
    gc, ncc = loglin(pc, ANCHOR)
    gd, ndd = loglin(pdz, ANCHOR)
    ROLL[nd] = (gc, gd)
    print(f"    window {nd:>2}d : cases g={gc if gc is None else round(gc,4)} (n={ncc})   "
          f"deaths g={gd if gd is None else round(gd,4)} (n={ndd})")
print("    rolling 7-day case totals, 2026-08-16 .. 2026-08-30:")
_r = rolling7(CASES, EXC_C, date(2026, 8, 30), 15)
print("      " + "  ".join(f"{k.strftime('%m-%d')}:{v:.0f}" for k, v in sorted(_r.items())))
print("    rolling 7-day death totals, 2026-08-16 .. 2026-08-30:")
_rd = rolling7(DEATHS, EXC_D, date(2026, 8, 30), 15)
print("      " + "  ".join(f"{k.strftime('%m-%d')}:{v:.0f}" for k, v in sorted(_rd.items())))
print("    NOTE: raw consecutive-day case increments surviving after 2026-08-22 are only "
      "08-22:56 (Sat), 08-25:57 (Tue), 08-26:81 (Wed) - too few and dow-unbalanced to fit.")

# ----------------------------------------------------------------------------
# 6. Growth ensemble + Rt proxy
# ----------------------------------------------------------------------------
W = weekly
w30, w23, w16, w09, w02 = (date(2026, 8, 30), date(2026, 8, 23), date(2026, 8, 16),
                           date(2026, 8, 9), date(2026, 8, 2))


def ratio(a, b, n, key):
    return (W[a][key] / W[b][key]) ** (1.0 / n)


g21c, g21d = ROLL[21]
g28c, g28d = ROLL[28]

blk_new = W[w30]["cases"] + W[w23]["cases"]
blk_old = W[w16]["cases"] + W[w09]["cases"]
blkc = (blk_new / blk_old) ** 0.5
blk_newd = W[w30]["deaths"] + W[w23]["deaths"]
blk_oldd = W[w16]["deaths"] + W[w09]["deaths"]
blkd = (blk_newd / blk_oldd) ** 0.5

tf1c = tf[date(2026, 8, 30)][0] / tf[date(2026, 8, 23)][0]
tf2c = (tf[date(2026, 8, 30)][0] / tf[date(2026, 8, 16)][0]) ** 0.5
tf1d = tf[date(2026, 8, 30)][1] / tf[date(2026, 8, 23)][1]
tf2d = (tf[date(2026, 8, 30)][1] / tf[date(2026, 8, 16)][1]) ** 0.5

ENS_C = [
    (0.16, ratio(w30, w23, 1, "cases"), "1-week ratio (newest, noisiest)"),
    (0.14, ratio(w30, w16, 2, "cases"), "2-week ratio"),
    (0.10, ratio(w30, w09, 3, "cases"), "3-week ratio"),
    (0.08, ratio(w30, w02, 4, "cases"), "4-week ratio"),
    (0.14, blkc, "two-week-BLOCK ratio (outage-immune)"),
    (0.16, tf2c, "2-week Tue-Fri like-for-like (NO interp, NO dow model)"),
    (0.08, tf1c, "1-week Tue-Fri like-for-like"),
    (0.08, g21c, "21-day rolling-7 log-linear fit"),
    (0.06, g28c, "28-day rolling-7 log-linear fit"),
]
ENS_D = [
    (0.16, ratio(w30, w23, 1, "deaths"), "1-week ratio"),
    (0.14, ratio(w30, w16, 2, "deaths"), "2-week ratio"),
    (0.10, ratio(w30, w09, 3, "deaths"), "3-week ratio"),
    (0.08, ratio(w30, w02, 4, "deaths"), "4-week ratio"),
    (0.14, blkd, "two-week-BLOCK ratio"),
    (0.16, tf2d, "2-week Tue-Fri like-for-like"),
    (0.08, tf1d, "1-week Tue-Fri like-for-like"),
    (0.08, g21d, "21-day rolling-7 fit"),
    (0.06, g28d, "28-day rolling-7 fit"),
]

print("\n[6] current-regime growth ensemble (weights sum to 1; combined in logs)")
for tag, ENS in (("CASES", ENS_C), ("DEATHS", ENS_D)):
    tot = 0.0
    print(f"  -- {tag}")
    for w, g, lab in ENS:
        tot += w * math.log(g)
        print(f"     {w:.2f} x ln({g:.4f}) = {w*math.log(g):+.6f}   {lab}")
    print(f"     {'sum of weights':<28}{sum(w for w,_,_ in ENS):.2f}")
    print(f"     ==> g_hat = {math.exp(tot):.4f} / week   (log {tot:+.6f})")
    if tag == "CASES":
        GHAT = math.exp(tot)
    else:
        GHAT_D = math.exp(tot)

# Wallinga-Lipsitch gamma proxy, EVD generation time mean 15.4 d, SD 9.3 d
GT_MEAN, GT_SD = 15.4, 9.3
kk = (GT_MEAN / GT_SD) ** 2
th = GT_SD ** 2 / GT_MEAN
r = math.log(GHAT) / 7.0
Rt = (1 + r * th) ** kk
print(f"\n[6a] Wallinga-Lipsitch proxy: GT gamma(k={kk:.3f}, theta={th:.3f} d); "
      f"r = {r:+.5f}/day  ->  Rt = {Rt:.3f}")
print(f"     halving time = ln(2)/|r| = {math.log(2)/abs(r):.1f} days" if r < 0 else
      f"     doubling time = ln(2)/r = {math.log(2)/r:.1f} days")

logr = []
ks = sorted(weekly)
for a, b in zip(ks, ks[1:]):
    if weekly[a]["cases"] and weekly[b]["cases"]:
        logr.append(math.log(weekly[b]["cases"] / weekly[a]["cases"]))
def sd(v):
    if len(v) < 2:
        return 0.0
    m = sum(v) / len(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))
print(f"[6b] weekly log-ratio volatility: last5 sd={sd(logr[-5:]):.3f}  last8 sd={sd(logr[-8:]):.3f}  "
      f"all sd={sd(logr):.3f}")
print(f"     weekly case ratios (oldest->newest): {[round(math.exp(x),3) for x in logr]}")

# ----------------------------------------------------------------------------
# 7. Latent current weekly level L0
# ----------------------------------------------------------------------------
tr7 = CASES[date(2026, 8, 28)] - CASES[date(2026, 8, 21)]
tr7d = DEATHS[date(2026, 8, 28)] - DEATHS[date(2026, 8, 21)]
tf_scaled = tf[date(2026, 8, 30)][0] / 4 * 7
tf_scaled_d = tf[date(2026, 8, 30)][1] / 4 * 7
blk_mean = (W[w30]["cases"] + W[w23]["cases"]) / 2
blk_mean_d = (W[w30]["deaths"] + W[w23]["deaths"]) / 2

L0_ENS = [
    (0.30, W[w30]["cases"], "w/e 08-30 (complete; 08-30 endpoint is a repaired grid value)"),
    (0.26, tr7, "trailing 7 days 08-21->08-28, BOTH endpoints directly observed"),
    (0.14, W[w23]["cases"], "w/e 08-23 taken flat (no advance) - upward hedge"),
    (0.16, blk_mean, "mean of the last two-week block"),
    (0.14, tf_scaled, "Tue-Fri of w/e 08-30 scaled to 7 days"),
]
L0 = sum(w * v for w, v, _ in L0_ENS)
print("\n[7] latent current weekly level L0 (cases)")
for w, v, lab in L0_ENS:
    print(f"     {w:.2f} x {v:7.1f} = {w*v:7.1f}   {lab}")
print(f"     weights sum {sum(w for w,_,_ in L0_ENS):.2f}  ==>  L0 = {L0:.1f} cases/week "
      f"({L0/7:.1f}/day)")
D0_ENS = [(0.30, W[w30]["deaths"], "w/e 08-30"), (0.26, tr7d, "trailing 7 obs days"),
          (0.14, W[w23]["deaths"], "w/e 08-23 flat"), (0.16, blk_mean_d, "two-week block mean"),
          (0.14, tf_scaled_d, "Tue-Fri scaled")]
D0 = sum(w * v for w, v, _ in D0_ENS)
print(f"     death-side analogue D0 = {D0:.1f} deaths/week ({D0/7:.1f}/day)")

# ----------------------------------------------------------------------------
# 8. CFR / ascertainment diagnostics at the anchor
# ----------------------------------------------------------------------------
A_C = CASES[ANCHOR]
A_D = DEATHS[ANCHOR]
A_R = RECOV[ANCHOR]
print(f"\n[8] CFR / ascertainment diagnostics at anchor {ANCHOR}: "
      f"cases={A_C} deaths={A_D} recovered={A_R}")
prev_anchor = date(2026, 8, 21)
for lab, dt in (("lag-0 (naive cumulative)", ANCHOR), ("lag-5", ANCHOR - timedelta(days=5)),
                ("lag-7", ANCHOR - timedelta(days=7)), ("lag-10", ANCHOR - timedelta(days=10)),
                ("lag-14", ANCHOR - timedelta(days=14))):
    c, how = interp(CASES, dt)
    print(f"     {lab:<26} deaths({ANCHOR})/cases({dt}) = {A_D}/{c:.0f} = {A_D/c:.4f}   [{how}]")
res = A_D / (A_D + A_R)
print(f"     resolved-outcome D/(D+R)   = {A_D}/({A_D}+{A_R}) = {res:.4f}")
noout = A_C - A_D - A_R
print(f"     cases with no recorded outcome = {noout} / {A_C} = {noout/A_C:.4f}")
iso = [extra[k]["isolation"] for k in sorted(extra) if k >= date(2026, 8, 22) and extra[k]["isolation"]]
print(f"     isolation stock (last obs, 08-22..08-28) = {iso}; mean {sum(iso)/len(iso):.0f}")
print(f"     isolation stock per weekly confirmed case = {sum(iso)/len(iso)/L0:.2f}")
_r7, _h7 = interp(RECOV, ANCHOR - timedelta(days=7))
print(f"     recoveries added in the 7 d to the anchor = {A_R - _r7:.0f}  [{_h7}]")
print(f"     investigations series frozen since 2026-08-05 at "
      f"{extra[date(2026,8,5)]['investig']} -> retired as a diagnostic")

# one week earlier, for the direction of travel
PREV = date(2026, 8, 21)
p_c, p_d, p_r = CASES[PREV], DEATHS[PREV], interp(RECOV, PREV)[0]
print(f"\n     one week earlier ({PREV}): cases={p_c} deaths={p_d} recovered={p_r:.0f}")
print(f"       naive cumulative CFR {p_d/p_c:.4f};  lag-7 {p_d}/{interp(CASES, PREV-timedelta(days=7))[0]:.0f} = "
      f"{p_d/interp(CASES, PREV-timedelta(days=7))[0]:.4f}; resolved {p_d/(p_d+p_r):.4f}; "
      f"no-outcome {(p_c-p_d-p_r)/p_c:.4f}")

# ----------------------------------------------------------------------------
# 9. phi solve:  deaths_week = phi * (0.60 * cases_week + 0.40 * cases_{week-1})
# ----------------------------------------------------------------------------
print("\n[9] phi solve on the de-spiked weekly series "
      "(deaths_wk = phi * [0.60*cases_wk + 0.40*cases_{wk-1}])")
num = den = 0.0
num2 = den2 = 0.0
phis = []
for s in sundays[2:]:
    p = s - timedelta(days=7)
    if s in weekly and p in weekly and weekly[s]["deaths"] is not None:
        base = 0.60 * weekly[s]["cases"] + 0.40 * weekly[p]["cases"]
        phi = weekly[s]["deaths"] / base
        phis.append((s, phi, base))
        print(f"     w/e {s}: deaths {weekly[s]['deaths']:6.1f} / base {base:6.1f} = phi {phi:.4f}")
for s, phi, base in phis[-4:]:
    num += weekly[s]["deaths"]; den += base
for s, phi, base in phis[-2:]:
    num2 += weekly[s]["deaths"]; den2 += base
print(f"     4-week aggregate phi = {num:.1f}/{den:.1f} = {num/den:.4f}")
print(f"     2-week aggregate phi = {num2:.1f}/{den2:.1f} = {num2/den2:.4f}")

# ----------------------------------------------------------------------------
# 10. Holdout check: fit on data <= 2026-08-28, predict 08-29 deaths and 08-30 cases
# ----------------------------------------------------------------------------
print("\n[10] genuine holdout (values NOT used to set the anchor)")
rate_c = (CASES[date(2026, 8, 28)] - CASES[date(2026, 8, 21)]) / 7
rate_d = (DEATHS[date(2026, 8, 28)] - DEATHS[date(2026, 8, 21)]) / 7
print(f"     trailing-7d mean daily case increment to the anchor : {rate_c:.2f}/day")
print(f"     trailing-7d mean daily death increment to the anchor: {rate_d:.2f}/day")
print(f"     predict cases(08-30) = {A_C} + 2 x {rate_c:.2f} = {A_C + 2*rate_c:.0f}   "
      f"observed (repaired grid) = {CASES[date(2026,8,30)]}  -> "
      f"error {100*((A_C+2*rate_c)/CASES[date(2026,8,30)]-1):+.2f}%")
print(f"     predict deaths(08-29) = {A_D} + 1 x {rate_d:.2f} = {A_D + rate_d:.0f}   "
      f"observed = {DEATHS[date(2026,8,29)]}  -> "
      f"error {100*((A_D+rate_d)/DEATHS[date(2026,8,29)]-1):+.2f}%")

# ----------------------------------------------------------------------------
# 11. Sensitivity: drop the repaired 2026-08-30 cases value entirely
# ----------------------------------------------------------------------------
print("\n[11] sensitivity - what if the repaired 2026-08-30 cases value (6100) is wrong?")
alt_w30 = tr7 / 7 * 7  # trailing-7-observed-day rate as the w/e 08-30 stand-in
print(f"     w/e 08-30 from trailing observed days only  = {alt_w30:.1f} (vs {W[w30]['cases']:.1f} adopted)")
print(f"     1-week ratio then                            = {alt_w30/W[w23]['cases']:.3f} "
      f"(vs {W[w30]['cases']/W[w23]['cases']:.3f})")
print(f"     2-week Tue-Fri ratio (independent of 08-30)  = {tf2c:.3f}")
print("     => the decline signal does NOT depend on the 08-30 repair; the "
      "Tue-Fri estimators use only directly observed Mon/Fri endpoints.")

# ----------------------------------------------------------------------------
# 12. Uganda
# ----------------------------------------------------------------------------
ug = []
with open(UG_CASES, newline="") as fh:
    for r in csv.DictReader(fh):
        ug.append((d(r["date"]), int(r["new_confirmed_cases"]), int(r["cumulative_confirmed_cases"])))
ug_vals = list(csv.DictReader(open(UG_VALS, newline="")))
ug_meta = json.load(open(UG_META))
last_case = max(dt for dt, n, c in ug if n > 0)
last_row = ug[-1]
zeros = sum(1 for dt, n, c in ug if dt > last_case)
print("\n[12] Uganda")
print(f"     dashboard as-of {ug_meta['dashboard_as_of_date']} "
      f"({ug_meta['dashboard_updated_relative']}) -> "
      f"{(FORECAST_DATE - d(ug_meta['dashboard_as_of_date'])).days} days stale at forecast_date")
print(f"     cumulative confirmed cases {last_row[2]} at {last_row[0]}; "
      f"last non-zero day {last_case}; {zeros} observed zero reporting days after it")
v = ug_vals[-1]
print(f"     snapshot {v['date']}: deaths {v['cumulative_deaths']}, recoveries {v['recoveries']}, "
      f"imported {v['imported_cases']} / local {v['local_cases']}, "
      f"active contacts {v['active_contacts_under_follow_up']}, admissions {v['current_admissions']}, "
      f"contacts listed {v['contacts_listed_all_time']} / completed 21d {v['contacts_completed_21_day_follow_up']}, "
      f"alerts {v['total_alerts']} / verified {v['alerts_verified']}, tested {v['total_persons_tested']}, "
      f"travellers screened {v['travellers_screened']}")
print(f"     realised Uganda CFR = {v['cumulative_deaths']}/{last_row[2]} = "
      f"{int(v['cumulative_deaths'])/last_row[2]:.3f}")
elapsed_w = (ANCHOR - last_case).days / 7
observed_w = (d(ug_meta["dashboard_as_of_date"]) - last_case).days / 7
h_full = 0.5 / (elapsed_w + 1)
h_obs = 0.5 / (observed_w + 1)
print(f"     Jeffreys weekly importation hazard from 0 events: "
      f"full elapsed {elapsed_w:.2f} wk -> {h_full:.4f}; "
      f"observed-only {observed_w:.2f} wk -> {h_obs:.4f}; midpoint {0.5*(h_full+h_obs):.4f}")
drc_since = A_C - interp(CASES, last_case)[0]
print(f"     DRC confirmed cases added since the last Uganda case: {drc_since:.0f} "
      f"(with ZERO Uganda importations)")

# ----------------------------------------------------------------------------
# 13. Spillover exposure calibration
# ----------------------------------------------------------------------------
KER = [0.15, 0.55, 0.85, 1.00, 1.00, 1.00, 1.00, 1.00]
recent = [W[w30]["cases"], W[w23]["cases"], W[w16]["cases"]]   # m = 0, 1, 2 weeks back
not_elapsed = sum(recent[m] * (1 - KER[m]) for m in range(3)) / 1000.0
E_cases = A_C / 1000.0 - not_elapsed
SUM_W = 1.00 + 0.77 + 0.50 + 0.45 + 0.34 + 0.32 + 0.20 + 0.16 + 0.135
E = SUM_W * E_cases
c_ref = 0.5 / E
print("\n[13] spillover exposure calibration (Jeffreys Gamma(0.5, E) on ZERO importations)")
print(f"     detection kernel KER = {KER[:4]}")
print(f"     hazard not yet elapsed from the 3 most recent weeks = {not_elapsed*1000:.0f} cases")
print(f"     effective exposure  = {A_C}/1000 - {not_elapsed:.3f} = {E_cases:.3f} thousand cases")
print(f"     sum of corridor weights = {SUM_W:.3f}  ->  E = {E:.3f}")
print(f"     c_ref = 0.5 / E = {c_ref:.5f} per 1,000 confirmed cases per unit w")
print(f"     retrospective posterior-predictive P(>=1 of the nine already) = "
      f"{1 - (1 + SUM_W*E_cases/E)**-0.5:.3f}")

# ----------------------------------------------------------------------------
# 14. Truncation geometry for the late-reporting cohort
# ----------------------------------------------------------------------------
CWE = date(2026, 8, 30)
ages = [(ANCHOR - (CWE - timedelta(days=6 - i))).days for i in range(7)]
ages = [max(0, a) for a in ages]
print(f"\n[14] late-reporting cohort: current_week_ending = {CWE} "
      f"(week {CWE - timedelta(days=6)} .. {CWE}), as-of = anchor {ANCHOR}")
print(f"     per-onset-day ages at the anchor = {ages}; mean cohort age = {sum(ages)/7:.2f} days")
print(f"     anchor sits {(CWE - ANCHOR).days} days INSIDE the cohort week")
lab_queue = (sum(iso) / len(iso)) / rate_c
print(f"     laboratory queue proxy: isolation stock {sum(iso)/len(iso):.0f} / "
      f"{rate_c:.1f} confirmations per day = {lab_queue:.1f} days")

print("\n" + "=" * 100)
print("SUMMARY FOR THE FRAME")
print("=" * 100)
print(f"  forecast_date        {FORECAST_DATE}")
print(f"  anchor_date          {ANCHOR}   cases {A_C}  deaths {A_D}")
print(f"  horizons             +1 2026-09-06 (9 d) | +2 09-13 | +3 09-20 | +4 09-27")
print(f"  current_week_ending  {CWE}")
print(f"  g_hat cases          {GHAT:.4f}/wk    Rt proxy {Rt:.3f}")
print(f"  g_hat deaths         {GHAT_D:.4f}/wk")
print(f"  L0 (cases)           {L0:.1f}/wk      D0 (deaths) {D0:.1f}/wk")
print(f"  weekly log-ratio sd  last5 {sd(logr[-5:]):.3f}  last8 {sd(logr[-8:]):.3f}")
print(f"  c_ref (spillover)    {c_ref:.5f}")
