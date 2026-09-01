#!/usr/bin/env python3
"""
Turning-point / regime-change evidence for the 2026 Bundibugyo EVD outbreak.
forecast_date = 2026-09-01.

Inputs (repository only -- no current-outbreak figures from the web):
  data/processed/DRC_numerical_data_daily.csv
  data/processed/DRC_numerical_data_daily_metadata.json
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
  data/processed/outdated_INSP_reports.csv

Methods (each cited in reasoning/2026-09-01_turning-point-forecast-full.md):
  * forced monotone-bracket + plausibility re-assignment of fallback-scraped tiles
  * de-spiking of the 2026-07-22 batch dump on a symmetric local baseline
  * weekly per-day rates, week-ending Sunday
  * log-linear growth rate r, Wallinga-Lipsitch R with gamma GI (mean 15.3 d, SD 9.3 d)
  * Cori et al. instantaneous Rt (renewal equation, 14-d sliding window)
  * generalized-growth model deceleration parameter p (Viboud/Chowell)
  * binary-segmentation change-point search with F-test (Eales et al.)
  * index-of-dispersion diagnostic for confirmation-throughput ceilings
  * two-sided reallocation Monte-Carlo (Hoehle & an der Heiden nowcasting logic)
  * forward AR(1)-in-log-growth regime simulation with reporting overlay
  * Uganda: Jeffreys-posterior renewal hazard on observed zero days
"""

import csv
import json
import math
import os
from datetime import date, timedelta

import numpy as np
from scipy import stats

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
DRC_CSV = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
DRC_META = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily_metadata.json")
UG_CASES = os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_cases.csv")
UG_SNAP = os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_numerical_values.csv")

FORECAST_DATE = date(2026, 9, 1)

# EVD generation interval, gamma: WHO Ebola Response Team, NEJM 2014 (mean 15.3 d, SD 9.3 d)
GI_MEAN, GI_SD = 15.3, 9.3
GI_SHAPE = (GI_MEAN / GI_SD) ** 2          # a = 2.707
GI_RATE = GI_MEAN / (GI_SD ** 2)           # b = 0.1769 /d


def R_wl(r):
    """Wallinga & Lipsitch (2007) R from growth rate r with gamma GI."""
    base = 1.0 + r / GI_RATE
    if base <= 0:
        return float("nan")
    return base ** GI_SHAPE


def parse_date(s):
    y, m, d = (int(x) for x in s.split("-"))
    return date(y, m, d)


def banner(t):
    print("\n" + "=" * 78)
    print(t)
    print("=" * 78)


# ---------------------------------------------------------------------------
# 1. Load raw DRC rows
# ---------------------------------------------------------------------------
raw = {}
with open(DRC_CSV) as fh:
    for row in csv.DictReader(fh):
        d = parse_date(row["date"])
        raw[d] = {
            k: (int(row[k]) if row[k].strip() else None)
            for k in (
                "national_cumulative_confirmed_cases",
                "national_cumulative_confirmed_deaths",
                "national_cumulative_recovered_cases",
                "national_cumulative_suspected_cases",
                "national_cumulative_suspected_deaths",
                "national_suspected_cases_in_isolation",
                "national_suspected_cases_under_investigation",
            )
        }

meta = json.load(open(DRC_META))
mirror_latest = {k: (v["latest_date"], v["latest_value"]) for k, v in meta["github"]["files"].items()}

# fallback-scraped days: the insp.cd tile scraper, whose `grid_indicators_found`
# labels the metadata itself shows to be uninformative (identical on every day).
fallback_days = set()
for entry in [meta["insp_fallback"]] + meta["insp_gap_fallbacks"]:
    fallback_days.add(parse_date(entry["date"]))

banner("0. RAW INPUT AUDIT")
print(f"DRC rows: {len(raw)}   span {min(raw)} .. {max(raw)}")
print("GitHub-mirror (fully parsed) latest per column:")
for k, (dt, val) in mirror_latest.items():
    print(f"   {k.split('__')[1]:<45s} {dt}  {val}")
print(f"fallback-scraped (2-3 unlabelled tiles) days: {sorted(str(d) for d in fallback_days)}")

# ---------------------------------------------------------------------------
# 2. Repair: forced monotone-bracket + plausibility assignment
# ---------------------------------------------------------------------------
CASES, DEATHS, RECOV = (
    "national_cumulative_confirmed_cases",
    "national_cumulative_confirmed_deaths",
    "national_cumulative_recovered_cases",
)
SERIES = [CASES, DEATHS, RECOV]

# 2026-08-06 is a documented extraction artifact (cases 5 / deaths 53 / recovered 3
# on a series standing at 3973 / 1801 two days earlier). Dropped, as in every
# previous run in this repository.
ARTIFACT_DAYS = {date(2026, 8, 6)}

# Reliable rows = every non-fallback row (the GitHub-mirror channel), minus artifacts.
reliable = {}
for d, r in sorted(raw.items()):
    if d in ARTIFACT_DAYS or d in fallback_days:
        continue
    reliable[d] = {k: r[k] for k in SERIES}

# Max plausible one-day increment per series, from the reliable history (x3 headroom).
def max_daily(series):
    pts = [(d, v[series]) for d, v in sorted(reliable.items()) if v[series] is not None]
    incs = []
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        incs.append((v1 - v0) / (d1 - d0).days)
    return max(incs)

CAP = {s: 3.0 * max_daily(s) for s in SERIES}
print("\nmax observed daily increment (reliable rows) x3 = plausibility cap:")
for s in SERIES:
    print(f"   {s:<45s} {CAP[s]:8.1f}/d")


def bracket(series, d):
    """(lower, upper, days_before, days_after) bounds on cumulative `series` at day d
    from the nearest reliable observations on either side."""
    lo_d = lo_v = hi_d = hi_v = None
    for dd, vv in sorted(reliable.items()):
        if vv[series] is None:
            continue
        if dd < d:
            lo_d, lo_v = dd, vv[series]
        elif dd > d and hi_d is None:
            hi_d, hi_v = dd, vv[series]
    return lo_d, lo_v, hi_d, hi_v


repaired = {d: dict(v) for d, v in reliable.items()}
strays = {}
assign_log = []

for d in sorted(fallback_days):
    if d in ARTIFACT_DAYS:
        continue
    tiles = sorted({v for v in (raw[d][k] for k in SERIES) if v is not None})
    feasible = {}          # tile -> list of series it can belong to
    for t in tiles:
        ok = []
        for s in SERIES:
            lo_d, lo_v, hi_d, hi_v = bracket(s, d)
            if lo_v is None:
                continue
            if t < lo_v:
                continue
            if hi_v is not None and t > hi_v:
                continue
            # plausibility: implied daily increment must not exceed the cap
            if (t - lo_v) / (d - lo_d).days > CAP[s]:
                continue
            # a cumulative sub-series can never exceed cumulative cases
            if s in (DEATHS, RECOV):
                _, c_lo, _, c_hi = bracket(CASES, d)
                if c_hi is not None and t > c_hi:
                    continue
            ok.append(s)
        feasible[t] = ok
    # iterative forcing: assign every tile with a unique feasible series first
    assigned, used = {}, set()
    changed = True
    while changed:
        changed = False
        for t, ok in feasible.items():
            if t in assigned:
                continue
            rem = [s for s in ok if s not in used]
            if len(rem) == 1:
                assigned[t] = rem[0]
                used.add(rem[0])
                changed = True
    for t in tiles:
        if t in assigned:
            repaired.setdefault(d, {s: None for s in SERIES})[assigned[t]] = t
        else:
            strays.setdefault(d, []).append((t, feasible[t]))
    assign_log.append((d, tiles, {t: assigned.get(t, "STRAY") for t in tiles}))
    for s in SERIES:
        repaired.setdefault(d, {})
        repaired[d].setdefault(s, None)

banner("1. FORCED TILE RE-ASSIGNMENT (fallback-scraped days)")
for d, tiles, amap in assign_log:
    print(f"  {d}  tiles {tiles}")
    for t in tiles:
        lbl = amap[t]
        print(f"        {t:>6d} -> {lbl}")
print("\nunassignable strays (fit no cumulative series under bracketing + plausibility):")
for d, lst in sorted(strays.items()):
    print(f"  {d}: {[t for t, _ in lst]}")

# monotonicity check
banner("2. MONOTONICITY CHECK AFTER REPAIR")
series_pts = {}
for s in SERIES:
    pts = [(d, v[s]) for d, v in sorted(repaired.items()) if v.get(s) is not None]
    series_pts[s] = pts
    bad = [(a[0], b[0]) for a, b in zip(pts, pts[1:]) if b[1] < a[1]]
    print(f"  {s:<45s} n={len(pts):3d}  last={pts[-1]}  monotone: {'OK' if not bad else bad}")

# ---------------------------------------------------------------------------
# 3. Daily incidence with gaps spread evenly; de-spike the 2026-07-22 batch
# ---------------------------------------------------------------------------
def daily_from_cumulative(pts):
    """Return {date: increment/day} spreading each gap evenly across its span."""
    out = {}
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        n = (d1 - d0).days
        per = (v1 - v0) / n
        for i in range(n):
            out[d0 + timedelta(days=i + 1)] = per
    return out


daily = {s: daily_from_cumulative(series_pts[s]) for s in SERIES}

SPIKE = date(2026, 7, 22)


def despike(dd, half=5):
    """Symmetric +-`half`-day local baseline around the 2026-07-22 batch dump."""
    dd = dict(dd)
    if SPIKE not in dd:
        return dd, 0.0
    nbrs = [dd[SPIKE + timedelta(days=k)] for k in range(-half, half + 1)
            if k != 0 and (SPIKE + timedelta(days=k)) in dd]
    base = float(np.median(nbrs))
    excess = dd[SPIKE] - base
    if excess > 0:
        dd[SPIKE] = base
    return dd, excess


despiked, excess = {}, {}
for s in SERIES:
    despiked[s], excess[s] = despike(daily[s])

banner("3. DE-SPIKING (2026-07-22 batch dump, symmetric +-5 d baseline)")
for s in SERIES:
    print(f"  {s:<45s} raw {daily[s].get(SPIKE, float('nan')):7.1f}/d "
          f"-> baseline {despiked[s].get(SPIKE, float('nan')):7.1f}/d  excess {excess[s]:7.1f}")

# ---------------------------------------------------------------------------
# 4. Weekly per-day rates, week ending Sunday
# ---------------------------------------------------------------------------
assert date(2026, 8, 30).weekday() == 6, "2026-08-30 must be a Sunday"


def week_end(d):
    return d + timedelta(days=(6 - d.weekday()) % 7)


def weekly_rates(dd):
    buckets = {}
    for d, v in dd.items():
        buckets.setdefault(week_end(d), []).append(v)
    return {w: (float(np.sum(vs)) / len(vs), len(vs)) for w, vs in sorted(buckets.items())}


banner("4. DE-SPIKED WEEKLY RATES (per day, week ending Sunday)")
weekly = {}
for s in (CASES, DEATHS):
    weekly[s] = weekly_rates(despiked[s])
    ws = sorted(weekly[s])
    print(f"\n  {s}")
    prev = None
    for w in ws[-12:]:
        rate, n = weekly[s][w]
        ratio = f"x{rate/prev:.3f}" if prev else "   -   "
        print(f"    wk end {w}  {rate:7.2f}/d  {ratio}   ({n}/7 days observed)")
        prev = rate

# ---------------------------------------------------------------------------
# 5. Block comparisons (reconstruction-free and artifact-immune)
# ---------------------------------------------------------------------------
def cum(s, d):
    m = dict(series_pts[s])
    return m.get(d)


def block_rate(s, d0, d1):
    v0, v1 = cum(s, d0), cum(s, d1)
    if v0 is None or v1 is None:
        return None
    n = (d1 - d0).days
    return (v1 - v0) / n, n, (v0, v1)


def compare(s, a0, a1, b0, b1, label):
    A = block_rate(s, a0, a1)
    B = block_rate(s, b0, b1)
    if A is None or B is None:
        print(f"  {label:<34s} {s.split('_')[-2]:<9s}  UNAVAILABLE")
        return None
    rA, nA, _ = A
    rB, nB, _ = B
    ratio = rB / rA
    midA = a0 + timedelta(days=nA / 2)
    midB = b0 + timedelta(days=nB / 2)
    sep = (midB - midA).days + ((midB - midA).seconds / 86400)
    r = math.log(ratio) / sep
    wk = math.exp(7 * r)
    R = R_wl(r)
    dbl = math.log(2) / r if r != 0 else float("inf")
    print(f"  {label:<34s} {'cases' if s == CASES else 'deaths':<7s} "
          f"A {a0}->{a1} ({nA}d) {rA:6.2f}/d   B {b0}->{b1} ({nB}d) {rB:6.2f}/d   "
          f"ratio {ratio:.3f}  sep {sep:.1f}d  r {r:+.5f}/d  x{wk:.3f}/wk  R_WL {R:.3f}  "
          f"{'doubling' if r>0 else 'halving'} {abs(dbl):.0f}d")
    return dict(ratio=ratio, sep=sep, r=r, wk=wk, R=R, rA=rA, rB=rB, nA=nA, nB=nB)


banner("5. BLOCK COMPARISONS")
D = date
print("\n(a) RECONSTRUCTION-FREE  (GitHub-mirror endpoints only; no repaired value used)")
mirror_free = {}
mirror_free[CASES] = compare(CASES, D(2026, 8, 15), D(2026, 8, 22), D(2026, 8, 22), D(2026, 8, 28),
                             "mirror-only 08-15/22 vs 22/28")
mirror_free[DEATHS] = compare(DEATHS, D(2026, 8, 15), D(2026, 8, 22), D(2026, 8, 22), D(2026, 8, 28),
                              "mirror-only 08-15/22 vs 22/28")

print("\n(b) ARTIFACT-IMMUNE MULTI-WEEK (one block each side of the contaminated 08-05..08-09 stretch)")
multiweek = {}
multiweek[CASES] = compare(CASES, D(2026, 7, 26), D(2026, 8, 4), D(2026, 8, 22), D(2026, 8, 30),
                           "shoulder 07-26/08-04 vs 08-22/30")
multiweek[DEATHS] = compare(DEATHS, D(2026, 7, 26), D(2026, 8, 4), D(2026, 8, 22), D(2026, 8, 29),
                            "shoulder 07-26/08-04 vs 08-22/29")

print("\n(c) EVERY CLEAN SPLIT OF THE ANCHOR FORTNIGHT")
splits_cases = [
    (D(2026, 8, 15), D(2026, 8, 22), D(2026, 8, 22), D(2026, 8, 30), "7d vs 8d"),
    (D(2026, 8, 16), D(2026, 8, 22), D(2026, 8, 22), D(2026, 8, 28), "6d vs 6d (mirror)"),
    (D(2026, 8, 17), D(2026, 8, 24), D(2026, 8, 24), D(2026, 8, 30), "7d vs 6d"),
    (D(2026, 8, 19), D(2026, 8, 24), D(2026, 8, 24), D(2026, 8, 30), "5d vs 6d"),
    (D(2026, 8, 20), D(2026, 8, 25), D(2026, 8, 25), D(2026, 8, 30), "5d vs 5d"),
    (D(2026, 8, 22), D(2026, 8, 26), D(2026, 8, 26), D(2026, 8, 30), "4d vs 4d"),
]
for a0, a1, b0, b1, lab in splits_cases:
    compare(CASES, a0, a1, b0, b1, lab)
print()
splits_deaths = [
    (D(2026, 8, 15), D(2026, 8, 22), D(2026, 8, 22), D(2026, 8, 29), "7d vs 7d"),
    (D(2026, 8, 16), D(2026, 8, 22), D(2026, 8, 22), D(2026, 8, 28), "6d vs 6d (mirror)"),
    (D(2026, 8, 17), D(2026, 8, 23), D(2026, 8, 23), D(2026, 8, 29), "6d vs 6d"),
    (D(2026, 8, 19), D(2026, 8, 24), D(2026, 8, 24), D(2026, 8, 29), "5d vs 5d"),
    (D(2026, 8, 21), D(2026, 8, 25), D(2026, 8, 25), D(2026, 8, 29), "4d vs 4d"),
]
for a0, a1, b0, b1, lab in splits_deaths:
    compare(DEATHS, a0, a1, b0, b1, lab)

# ---------------------------------------------------------------------------
# 6. Log-linear fits (contaminated stretch removed: Juodakis & Marsland 2022)
# ---------------------------------------------------------------------------
CONTAM = {D(2026, 8, 5) + timedelta(days=k) for k in range(5)}   # 08-05 .. 08-09


def loglinear(s, anchor, ndays):
    xs, ys = [], []
    for k in range(ndays):
        d = anchor - timedelta(days=k)
        if d in CONTAM or d not in despiked[s]:
            continue
        v = despiked[s][d]
        if v <= 0:
            continue
        xs.append((d - anchor).days)
        ys.append(math.log(v))
    if len(xs) < 4:
        return None
    res = stats.linregress(xs, ys)
    n = len(xs)
    tcrit = stats.t.ppf(0.975, n - 2)
    return dict(n=n, r=res.slope, lo=res.slope - tcrit * res.stderr,
                hi=res.slope + tcrit * res.stderr)


banner("6. LOG-LINEAR FITS ON DE-SPIKED DAILY INCIDENCE (08-05..08-09 excluded)")
ANCHOR = {CASES: D(2026, 8, 30), DEATHS: D(2026, 8, 29)}
for s in (CASES, DEATHS):
    print(f"\n  {s}  (anchor {ANCHOR[s]})")
    for w in (10, 14, 21, 28, 35):
        f = loglinear(s, ANCHOR[s], w)
        if not f:
            continue
        print(f"    last {w:2d} d  n={f['n']:2d}  r {f['r']:+.5f}/d  "
              f"95%CI [{f['lo']:+.4f}, {f['hi']:+.4f}]  x{math.exp(7*f['r']):.3f}/wk  "
              f"R_WL {R_wl(f['r']):.3f}  R(14d proxy) {math.exp(14*f['r']):.3f}")

# ---------------------------------------------------------------------------
# 7. Cori et al. instantaneous Rt (renewal equation, 14-day sliding window)
# ---------------------------------------------------------------------------
def gi_pmf(kmax=45):
    w = np.zeros(kmax + 1)
    for k in range(1, kmax + 1):
        w[k] = (stats.gamma.cdf(k, GI_SHAPE, scale=1 / GI_RATE)
                - stats.gamma.cdf(k - 1, GI_SHAPE, scale=1 / GI_RATE))
    return w / w.sum()


WPMF = gi_pmf()


def cori_rt(s, tau=14):
    ds = sorted(despiked[s])
    inc = np.array([max(despiked[s][d], 0.0) for d in ds])
    out = []
    for t in range(len(ds)):
        if t < tau:
            continue
        lam = np.zeros(tau)
        for j, ti in enumerate(range(t - tau + 1, t + 1)):
            tot = 0.0
            for k in range(1, min(len(WPMF), ti + 1)):
                tot += WPMF[k] * inc[ti - k]
            lam[j] = tot
        I = inc[t - tau + 1:t + 1].sum()
        L = lam.sum()
        if L <= 0:
            continue
        a, b = 1.0 + I, 1.0 / (1.0 / 5.0 + L)     # Gamma(1,5) prior
        out.append((ds[t], a * b))
    return out


banner("7. CORI Rt (14-day sliding window, Gamma(1,5) prior, de-spiked)")
for s in (CASES, DEATHS):
    rt = cori_rt(s)
    print(f"\n  {s}")
    for d, v in rt[-22::3] + [rt[-1]]:
        print(f"    {d}  Rt = {v:.3f}")

# ---------------------------------------------------------------------------
# 8. GGM deceleration parameter p, on the last 21 de-spiked days
# ---------------------------------------------------------------------------
def ggm_p(s, anchor, ndays=21):
    ds = [anchor - timedelta(days=k) for k in range(ndays)][::-1]
    ds = [d for d in ds if d in despiked[s] and d not in CONTAM]
    C = dict(series_pts[s])
    cum_vals, inc_vals = [], []
    for d in ds:
        prev = None
        for dd in sorted(C):
            if dd < d:
                prev = C[dd]
        if prev is None or prev <= 0:
            continue
        cum_vals.append(prev)
        inc_vals.append(max(despiked[s][d], 1e-9))
    cum_vals = np.array(cum_vals)
    inc_vals = np.array(inc_vals)
    best = None
    for p in np.linspace(0.0, 1.2, 301):
        Cp = cum_vals ** p
        r = inc_vals.sum() / Cp.sum()          # Poisson MLE of r given p
        mu = r * Cp
        ll = np.sum(inc_vals * np.log(mu) - mu)
        if best is None or ll > best[0]:
            best = (ll, p, r)
    return best


banner("8. GGM DECELERATION PARAMETER p (Poisson MLE, last 21 de-spiked days)")
print("  NOTE: the GGM is an ASCENDING-phase model (Viboud/Chowell). A profile MLE that runs")
print("  to the p -> 0 boundary means the likelihood prefers CONSTANT incidence to any growth")
print("  law -- i.e. the model has no ascending phase left to describe.")
for s in (CASES, DEATHS):
    ll, p, r = ggm_p(s, ANCHOR[s])
    note = "  <- AT LOWER BOUNDARY: best description is constant incidence" if p <= 0.02 else ""
    print(f"  {s:<45s} p = {p:.3f}   r = {r:.4f}   implied flat level ~{r:.0f}/d{note}")

# ---------------------------------------------------------------------------
# 9. Change-point search (binary segmentation on log de-spiked incidence)
# ---------------------------------------------------------------------------
def changepoint(s, start, anchor, minseg=8):
    ds = [d for d in sorted(despiked[s]) if start <= d <= anchor and d not in CONTAM
          and despiked[s][d] > 0]
    x = np.array([(d - start).days for d in ds], float)
    y = np.array([math.log(despiked[s][d]) for d in ds])
    if len(x) < 2 * minseg + 2:
        return None
    def rss(xa, ya):
        if len(xa) < 3:
            return 0.0, 0.0
        res = stats.linregress(xa, ya)
        pred = res.intercept + res.slope * xa
        return float(np.sum((ya - pred) ** 2)), res.slope
    rss0, slope0 = rss(x, y)
    best = None
    for i in range(minseg, len(x) - minseg):
        r1, s1 = rss(x[:i], y[:i])
        r2, s2 = rss(x[i:], y[i:])
        tot = r1 + r2
        if best is None or tot < best[0]:
            best = (tot, i, s1, s2)
    tot, i, s1, s2 = best
    n = len(x)
    F = ((rss0 - tot) / 2) / (tot / (n - 4)) if tot > 0 else float("inf")
    pval = 1 - stats.f.cdf(F, 2, n - 4)
    return dict(split=ds[i], r_before=s1, r_after=s2, red=1 - tot / rss0, F=F, p=pval,
                R_before=R_wl(s1), R_after=R_wl(s2), n=n)


banner("9. CHANGE POINTS (binary segmentation, min segment 8 d, contaminated days removed)")
for s in (CASES, DEATHS):
    print(f"\n  {s}  (anchor {ANCHOR[s]})")
    for minseg in (8, 11):
        print(f"   min segment {minseg} d:")
        for start in (D(2026, 7, 1), D(2026, 7, 8), D(2026, 7, 15), D(2026, 7, 22), D(2026, 8, 1)):
            cp = changepoint(s, start, ANCHOR[s], minseg=minseg)
            if not cp:
                continue
            print(f"    from {start}  split {cp['split']}  r {cp['r_before']:+.4f} -> {cp['r_after']:+.4f}  "
                  f"R {cp['R_before']:.2f} -> {cp['R_after']:.2f}  RSS red {cp['red']*100:.0f}%  "
                  f"F {cp['F']:.2f}  p {cp['p']:.4f}")

# ---------------------------------------------------------------------------
# 10. Dispersion diagnostic + isolation occupancy + outcome ascertainment
# ---------------------------------------------------------------------------
banner("10. REPORTING-ARTIFACT DIAGNOSTICS")

print("\n(a) Index of dispersion of observed daily case increments (consecutive-day pairs only)")
cpts = series_pts[CASES]
for lab, lo, hi in (("08-01..08-04", D(2026, 8, 1), D(2026, 8, 4)),
                    ("08-10..08-15", D(2026, 8, 10), D(2026, 8, 15)),
                    ("08-16..08-22", D(2026, 8, 16), D(2026, 8, 22)),
                    ("08-23..08-30", D(2026, 8, 23), D(2026, 8, 30))):
    incs = []
    for (d0, v0), (d1, v1) in zip(cpts, cpts[1:]):
        if (d1 - d0).days == 1 and lo <= d1 <= hi:
            incs.append(v1 - v0)
    if len(incs) >= 3:
        m, v = float(np.mean(incs)), float(np.var(incs, ddof=1))
        print(f"    {lab}  n={len(incs)}  increments {incs}  mean {m:.1f}  var/mean {v/m:.2f}")
    else:
        print(f"    {lab}  n={len(incs)}  (too few consecutive-day pairs: {incs})")

print("\n(b) Suspects in isolation (occupancy) -- ascertainment-independent of the lab pipeline")
iso = [(d, r["national_suspected_cases_in_isolation"]) for d, r in sorted(raw.items())
       if r["national_suspected_cases_in_isolation"] is not None and d >= D(2026, 7, 25)]
print("    " + "  ".join(f"{d.strftime('%m-%d')}:{v}" for d, v in iso))
for lab, lo, hi in (("08-01..08-04", D(2026, 8, 1), D(2026, 8, 4)),
                    ("08-08..08-11", D(2026, 8, 8), D(2026, 8, 11)),
                    ("08-15..08-20", D(2026, 8, 15), D(2026, 8, 20)),
                    ("08-22..08-28", D(2026, 8, 22), D(2026, 8, 28))):
    vals = [v for d, v in iso if lo <= d <= hi]
    if vals:
        print(f"    block mean {lab}: {np.mean(vals):.1f}   (n={len(vals)}, max {max(vals)})")

print("\n(c) Outcome ascertainment: resolved outcomes vs confirmations, unresolved pool")
for lab, d0, d1 in (("08-05..08-11", D(2026, 8, 4), D(2026, 8, 11)),
                    ("08-11..08-15", D(2026, 8, 11), D(2026, 8, 15)),
                    ("08-16..08-22", D(2026, 8, 15), D(2026, 8, 22)),
                    ("08-23..08-28", D(2026, 8, 22), D(2026, 8, 28))):
    br = {s: block_rate(s, d0, d1) for s in SERIES}
    if any(v is None for v in br.values()):
        print(f"    {lab}: incomplete")
        continue
    dpd, rpd, cpd = br[DEATHS][0], br[RECOV][0], br[CASES][0]
    print(f"    {lab}  cases {cpd:6.2f}/d   deaths {dpd:6.2f}/d   recoveries {rpd:6.2f}/d   "
          f"resolved {dpd+rpd:6.2f}/d   unresolved pool {cpd-dpd-rpd:+6.2f}/d")
for d in (D(2026, 8, 20), D(2026, 8, 22), D(2026, 8, 26), D(2026, 8, 28)):
    c, dd, rr = cum(CASES, d), cum(DEATHS, d), cum(RECOV, d)
    if None in (c, dd, rr):
        continue
    print(f"    {d}: cases {c}  deaths {dd}  recovered {rr}  unresolved {c-dd-rr} "
          f"({100*(c-dd-rr)/c:.1f}%)  CFR among resolved {100*dd/(dd+rr):.1f}%  naive CFR {100*dd/c:.1f}%")

print("\n(d) Reporting completeness of the anchor fortnight")
missing = [d for d in (D(2026, 8, 17) + timedelta(days=k) for k in range(14)) if d not in raw]
print(f"    calendar days 08-17..08-30 with no report at all: {missing or 'none'}")
cmiss = [d for d in (D(2026, 8, 17) + timedelta(days=k) for k in range(14)) if cum(CASES, d) is None]
dmiss = [d for d in (D(2026, 8, 17) + timedelta(days=k) for k in range(14)) if cum(DEATHS, d) is None]
print(f"    days with no usable CASE value : {[str(d) for d in cmiss]}")
print(f"    days with no usable DEATH value: {[str(d) for d in dmiss]}")

print("\n(e) Staleness of the corroborating series (2026-08-06 artifact row excluded)")
for col in ("national_cumulative_suspected_cases", "national_suspected_cases_under_investigation"):
    pts = [(d, r[col]) for d, r in sorted(raw.items())
           if r[col] is not None and d not in ARTIFACT_DAYS]
    print(f"    {col:<48s} last {pts[-1][0]} = {pts[-1][1]}  "
          f"({(FORECAST_DATE - pts[-1][0]).days} days stale)")

print("\n(f) Confirmations per isolation bed occupied -- a crude positivity/throughput proxy")
for lab, lo, hi in (("08-01..08-04", D(2026, 8, 1), D(2026, 8, 4)),
                    ("08-08..08-11", D(2026, 8, 8), D(2026, 8, 11)),
                    ("08-15..08-20", D(2026, 8, 15), D(2026, 8, 20)),
                    ("08-22..08-28", D(2026, 8, 22), D(2026, 8, 28))):
    occ = [v for d, v in iso if lo <= d <= hi]
    inc = [despiked[CASES][d] for d in despiked[CASES] if lo <= d <= hi]
    if occ and inc:
        print(f"    {lab}: mean occupancy {np.mean(occ):6.1f}   mean confirmations "
              f"{np.mean(inc):5.1f}/d   ratio {np.mean(inc)/np.mean(occ):.3f} confirmations per bed")

print("\n(g) WITHIN-TERMINAL-WEEK SHAPE: is the decline still descending, or flattening?")
for s, a0, mid, a1 in ((CASES, D(2026, 8, 22), D(2026, 8, 26), D(2026, 8, 30)),
                       (DEATHS, D(2026, 8, 22), D(2026, 8, 25), D(2026, 8, 29))):
    A, B = block_rate(s, a0, mid), block_rate(s, mid, a1)
    if A and B:
        print(f"    {'cases' if s == CASES else 'deaths':<7s} first part {a0}->{mid} "
              f"{A[0]:6.2f}/d   second part {mid}->{a1} {B[0]:6.2f}/d   ratio {B[0]/A[0]:.3f}")

print("\n(h) SENSITIVITY: drop the 2026-08-30 forced tile (6100) and re-read on mirror data only")
for lab, a0, a1, b0, b1 in (("cases, mirror-truncated 08-28", D(2026, 8, 15), D(2026, 8, 22),
                             D(2026, 8, 22), D(2026, 8, 28)),):
    A, B = block_rate(CASES, a0, a1), block_rate(CASES, b0, b1)
    print(f"    {lab}: {A[0]:.2f}/d -> {B[0]:.2f}/d   ratio {B[0]/A[0]:.3f}")
c28, c30 = cum(CASES, D(2026, 8, 28)), cum(CASES, D(2026, 8, 30))
print(f"    08-28 -> 08-30 implied rate {(c30-c28)/2:.1f}/d "
      f"(vs 71.8/d over 08-22..08-28): the forced tile reads HIGHER than the mirror block,")
print("     so accepting it makes the decline SHALLOWER, not steeper -- it cannot be manufacturing the turn.")
print("    stray '39' on 08-30: if it is instead a 24-h new-confirmed count, the implied 08-29 value")
print(f"     is {c30-39} and the 08-28->08-29 increment {c30-39-c28}; the weekly rate is unchanged.")

# ---------------------------------------------------------------------------
# 11. Monte-Carlo on the current weekly growth factor
# ---------------------------------------------------------------------------
banner("11. MONTE-CARLO ON THE CURRENT WEEKLY GROWTH FACTOR")
RNG = np.random.default_rng(20260901)
NDRAW = 300_000


def mc(s, a0, a1, b0, b1, label, realloc=0.10):
    A, B = block_rate(s, a0, a1), block_rate(s, b0, b1)
    rA, nA, _ = A
    rB, nB, _ = B
    NA, NB = rA * nA, rB * nB
    # Poisson counting noise
    ca = RNG.poisson(NA, NDRAW).astype(float)
    cb = RNG.poisson(NB, NDRAW).astype(float)
    # two-sided bounded reallocation between the blocks:
    #   positive arm = backfill still owed to the terminal block
    #   negative arm = the terminal block itself inflated by catch-up
    f = RNG.uniform(-realloc, realloc, NDRAW)
    ca2 = np.maximum(ca - f * NA, 1.0)
    cb2 = np.maximum(cb + f * NA, 1.0)
    ratio = (cb2 / nB) / (ca2 / nA)
    midA = a0 + timedelta(days=nA / 2)
    midB = b0 + timedelta(days=nB / 2)
    sep = (midB - midA).days + (midB - midA).seconds / 86400
    G = ratio ** (7.0 / sep)                # weekly growth factor
    r = np.log(G) / 7.0
    Rv = np.where(1 + r / GI_RATE > 0, (1 + r / GI_RATE) ** GI_SHAPE, np.nan)
    q = np.percentile(G, [10, 50, 90])
    Rq = np.nanpercentile(Rv, [10, 50, 90])
    pr = float(np.nanmean(Rv > 1))
    band = ("Growing" if pr > 0.90 else "Likely growing" if pr > 0.75 else
            "Not changing" if pr > 0.25 else "Likely declining" if pr > 0.10 else "Declining")
    print(f"  {label:<30s} {'cases' if s == CASES else 'deaths':<7s} "
          f"G {q[1]:.3f} [{q[0]:.3f},{q[2]:.3f}]  R {Rq[1]:.3f} [{Rq[0]:.3f},{Rq[2]:.3f}]  "
          f"P(G<0.85) {np.mean(G<0.85):.2f}  P(0.85-0.96) {np.mean((G>=0.85)&(G<0.96)):.2f}  "
          f"P(0.96-1.05) {np.mean((G>=0.96)&(G<=1.05)):.2f}  P(G>1.05) {np.mean(G>1.05):.2f}  "
          f"P(R>1) {pr:.3f}  [{band}]")
    return dict(G=G, R=Rv, pr=pr, med=q[1])


term = {}
term[CASES] = mc(CASES, D(2026, 8, 16), D(2026, 8, 22), D(2026, 8, 22), D(2026, 8, 30),
                 "terminal vs prior week")
term[DEATHS] = mc(DEATHS, D(2026, 8, 15), D(2026, 8, 22), D(2026, 8, 22), D(2026, 8, 29),
                  "terminal vs prior week")
mirror_mc = mc(CASES, D(2026, 8, 15), D(2026, 8, 22), D(2026, 8, 22), D(2026, 8, 28),
               "terminal, MIRROR-ONLY")
mw = {}
mw[CASES] = mc(CASES, D(2026, 7, 26), D(2026, 8, 4), D(2026, 8, 22), D(2026, 8, 30),
               "multi-week artifact-immune")
mw[DEATHS] = mc(DEATHS, D(2026, 7, 26), D(2026, 8, 4), D(2026, 8, 22), D(2026, 8, 29),
                "multi-week artifact-immune")
two_wk = {}
two_wk[CASES] = mc(CASES, D(2026, 8, 9), D(2026, 8, 16), D(2026, 8, 22), D(2026, 8, 30),
                   "peak week vs terminal week")
two_wk[DEATHS] = mc(DEATHS, D(2026, 8, 9), D(2026, 8, 15), D(2026, 8, 22), D(2026, 8, 29),
                    "peak week vs terminal week")

# weekly volatility for calibration
banner("12. WEEKLY VOLATILITY (calibration input for the forward simulation)")
sigma = {}
for s in (CASES, DEATHS):
    ws = sorted(weekly[s])
    rates = [weekly[s][w][0] for w in ws if weekly[s][w][1] >= 6]
    lg = np.diff(np.log(rates))
    sig_all = float(np.std(lg, ddof=1))
    lg10 = lg[-10:]                       # mature-phase window (from early July)
    sigma[s] = float(np.std(lg10, ddof=1))
    ac = float(np.corrcoef(lg10[:-1], lg10[1:])[0, 1])
    print(f"  {s:<45s} n_weeks {len(rates)}")
    print(f"      sd(log weekly growth), whole series      {sig_all:.3f}  "
          f"(inflated by the small-number early weeks)")
    print(f"      sd(log weekly growth), last 10 ratios    {sigma[s]:.3f}   lag-1 ac {ac:+.2f}")
    print(f"      terminal week log-growth = {lg[-1]:+.3f}  =  {abs(lg[-1])/sigma[s]:.2f} sigma")
    print(f"      previous week log-growth = {lg[-2]:+.3f}  =  {abs(lg[-2])/sigma[s]:.2f} sigma")
    print(f"      two-week cumulative       = {lg[-1]+lg[-2]:+.3f}  =  "
          f"{abs(lg[-1]+lg[-2])/(sigma[s]*math.sqrt(2)):.2f} sigma (independent-weeks scaling)")
    below = [i for i in range(1, len(lg)) if lg[i] < math.log(0.96) and lg[i-1] < math.log(0.96)]
    print(f"      consecutive weekly ratios both < 0.96 anywhere before now? "
          f"{'yes at ' + str(below[:-1]) if len(below) > 1 else 'NO -- the current run is the first'}")

# ---------------------------------------------------------------------------
# 13. Forward regime simulation
# ---------------------------------------------------------------------------
banner("13. FORWARD REGIME SIMULATION (endpoint classification vs the anchor trajectory)")
print("""  G_k = local weekly growth factor of the reported curve in the week ending at horizon k
  N_k = net log level change from the anchor week to horizon k

  Bands, calibrated so that the CURRENT state (G_now = 0.89 cases / 0.85 deaths) sits inside
  `continued_trend` -- i.e. "no substantial change" means the present shallow decline grinds on:

    reacceleration : G_k > 1.06  AND  N_k > 0        growing again and back at/above today's level
    plateau        : (not reaccel) AND N_k >= -0.06*sqrt(k)
                                                     the decline stalls; net ~flat vs now.
                                                     Random-walk (sqrt-k) tolerance, so rise-then-
                                                     fall-back and fall-then-recover paths land here.
    peak_decline   : (not above) AND G_k < 0.82 AND N_k < -0.12*sqrt(k)
                                                     the descent DEEPENS into a decisive sustained
                                                     fall (R_WL < 0.63, halving < 26 d)
    continued_trend: everything else -- principally G_k in [0.82, 0.94) with the level drifting
                                                     down at roughly the present ~10-15 %/week""")

NSIM = 400_000


def simulate(g0_mu, g0_sd, mu_mu, mu_sd, sig, phi=0.5,
             p_dump=0.08, p_deficit=0.10, obs_sd=0.05):
    g = RNG.normal(g0_mu, g0_sd, NSIM)
    mu = RNG.normal(mu_mu, mu_sd, NSIM)
    N = np.zeros(NSIM)
    out = []
    for k in range(1, 5):
        g = mu + phi * (g - mu) + RNG.normal(0, sig, NSIM)
        # reporting overlay on the observed local factor and level
        obs = RNG.normal(0, obs_sd, NSIM)
        dump = np.where(RNG.random(NSIM) < p_dump, np.log(RNG.uniform(1.20, 1.60, NSIM)), 0.0)
        defic = np.where(RNG.random(NSIM) < p_deficit, np.log(RNG.uniform(0.72, 0.88, NSIM)), 0.0)
        gobs = g + obs + dump + defic
        N = N + gobs
        G = np.exp(gobs)
        rk = math.sqrt(k)
        reac = (G > 1.06) & (N > 0)
        plat = (~reac) & (N >= -0.06 * rk)
        peak = (~reac) & (~plat) & (G < 0.82) & (N < -0.12 * rk)
        cont = ~(reac | plat | peak)
        out.append((cont.mean(), plat.mean(), peak.mean(), reac.mean()))
    return out


CFG = {
    CASES: dict(g0_mu=math.log(0.90), g0_sd=0.09, mu_mu=math.log(0.94), mu_sd=0.11, sig=0.13),
    DEATHS: dict(g0_mu=math.log(0.85), g0_sd=0.105, mu_mu=math.log(0.93), mu_sd=0.12, sig=0.16),
}
sims = {}
for s in (CASES, DEATHS):
    c = CFG[s]
    print(f"\n  {'cases' if s == CASES else 'deaths'}  (g0 ~ N(log {math.exp(c['g0_mu']):.3f}, "
          f"{c['g0_sd']}); mu ~ N(log {math.exp(c['mu_mu']):.3f}, {c['mu_sd']}); sigma {c['sig']}; phi 0.5)")
    sims[s] = simulate(**c)
    for k, (co, p, pk, ra) in enumerate(sims[s], 1):
        print(f"    +{k}  continued {co:.3f}  plateau {p:.3f}  peak_decline {pk:.3f}  "
              f"reaccel {ra:.3f}   any_change {p+pk+ra:.3f}")

print("\n  SENSITIVITY of the simulation to mu (the weekly factor the process reverts to):")
for lab, mmu in (("mu = log 0.88 (decline consolidates)", math.log(0.88)),
                 ("mu = log 0.94 (baseline, shoulder)", math.log(0.94)),
                 ("mu = log 1.00 (decline stalls flat)", math.log(1.00))):
    o = simulate(math.log(0.90), 0.09, mmu, 0.11, 0.13)
    print(f"    cases, {lab:<38s} +1 {o[0][0]:.2f}/{o[0][1]:.2f}/{o[0][2]:.2f}/{o[0][3]:.2f}   "
          f"+4 {o[3][0]:.2f}/{o[3][1]:.2f}/{o[3][2]:.2f}/{o[3][3]:.2f}  (cont/plat/peak/reac)")

# ---------------------------------------------------------------------------
# 14. Empirical within-outbreak base rate of weekly regimes
# ---------------------------------------------------------------------------
banner("14. EMPIRICAL WEEKLY-RATIO HISTORY (context only -- dominated by the ascent)")
print("  NOTE: 12 of the last 14 weekly ratios come from the growth phase, so this table is NOT a")
print("  base rate for a cresting/declining epidemic. It is reported to show the size of the weekly")
print("  swings this series produces, and to date the first sustained decline.")
for s in (CASES, DEATHS):
    ws = sorted(weekly[s])
    rates = [(w, weekly[s][w][0]) for w in ws if weekly[s][w][1] >= 6]
    ratios = [(rates[i][0], rates[i][1] / rates[i - 1][1]) for i in range(1, len(rates))][-14:]
    print(f"\n  {s}")
    print("    " + "  ".join(f"{w.strftime('%m-%d')}:{g:.3f}" for w, g in ratios))
    below = [str(w) for w, g in ratios if g < 0.96]
    print(f"    weeks with ratio < 0.96: {below}")

# ---------------------------------------------------------------------------
# 15. Uganda
# ---------------------------------------------------------------------------
banner("15. UGANDA")
ug = []
with open(UG_CASES) as fh:
    for row in csv.DictReader(fh):
        ug.append((parse_date(row["date"]), int(row["new_confirmed_cases"]),
                   int(row["cumulative_confirmed_cases"])))
snap = list(csv.DictReader(open(UG_SNAP)))
last_case = max(d for d, n, _ in ug if n > 0)
anchor_ug = max(d for d, _, _ in ug)
zero_days = sum(1 for d, n, _ in ug if d > last_case)
print(f"  series {ug[0][0]} .. {anchor_ug}  ({len(ug)} rows)")
print(f"  cumulative confirmed {ug[-1][2]}   deaths {snap[-1]['cumulative_deaths']}   "
      f"recoveries {snap[-1]['recoveries']}")
print(f"  imported {snap[-1]['imported_cases']} / local {snap[-1]['local_cases']}   "
      f"current admissions {snap[-1]['current_admissions']}   "
      f"active contacts {snap[-1]['active_contacts_under_follow_up']}   "
      f"completed 21-d follow-up {snap[-1]['contacts_completed_21_day_follow_up']}"
      f"/{snap[-1]['contacts_listed_all_time']}")
print(f"  persons tested {snap[0]['total_persons_tested']} (07-21) -> {snap[-1]['total_persons_tested']} (07-28)")
print(f"  last new confirmed case {last_case};  observed zero days to anchor {zero_days}")
print(f"  days from last case to forecast_date: {(FORECAST_DATE - last_case).days}")
print(f"  42-day WHO threshold crossed {last_case + timedelta(days=42)} "
      f"({(FORECAST_DATE - (last_case + timedelta(days=42))).days} d before forecast_date)")
print(f"  63-day preliminary-cessation threshold (Djaafara-style framework) "
      f"{last_case + timedelta(days=63)}")
print(f"  42+90 = 132-day >95% end-of-outbreak confidence date {last_case + timedelta(days=132)}")
print(f"  dashboard staleness: {(FORECAST_DATE - anchor_ug).days} days "
      f"(as_of {json.load(open(os.path.join(ROOT,'data/processed/uganda/numerical_data_uganda_metadata.json')))['dashboard_as_of_date']})")

lam = 0.5 / zero_days     # Jeffreys posterior, 0 events in `zero_days` observed zero days
print(f"\n  quiescent-period importation/renewal hazard, Jeffreys posterior: "
      f"lambda = 0.5/{zero_days} = {lam:.5f}/day")
horizons = [D(2026, 9, 6), D(2026, 9, 13), D(2026, 9, 20), D(2026, 9, 27)]
print(f"  {'horizon':<12s} {'d from fc':>9s} {'P(>=1|fc)':>10s} {'d from anchor':>14s} "
      f"{'P(>=1|anchor)':>14s} {'P(chain live)':>14s}")
for h in horizons:
    dfc = (h - FORECAST_DATE).days
    dan = (h - anchor_ug).days
    p_fc = 1 - math.exp(-lam * dfc)
    p_an = 1 - math.exp(-lam * dan)
    print(f"  {str(h):<12s} {dfc:9d} {p_fc:10.3f} {dan:14d} {p_an:14.3f} {0.25*p_an:14.3f}")

# ---------------------------------------------------------------------------
# 16. Horizon table
# ---------------------------------------------------------------------------
banner("16. HORIZONS")
print(f"  forecast_date {FORECAST_DATE} ({FORECAST_DATE.strftime('%A')})")
print(f"  2026-08-30 weekday = {D(2026,8,30).strftime('%A')} (week-ending day for this outbreak)")
anchors = {("DRC", "cases"): (D(2026, 8, 30), cum(CASES, D(2026, 8, 30))),
           ("DRC", "deaths"): (D(2026, 8, 29), cum(DEATHS, D(2026, 8, 29))),
           ("Uganda", "cases"): (anchor_ug, ug[-1][2]),
           ("Uganda", "deaths"): (anchor_ug, int(snap[-1]["cumulative_deaths"]))}
for (c, m), (ad, av) in anchors.items():
    lags = [(h - ad).days for h in horizons]
    print(f"  {c:<7s} {m:<7s} anchor {ad} = {av:<6} days_from_anchor {lags}")
