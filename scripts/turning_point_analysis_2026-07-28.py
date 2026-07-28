#!/usr/bin/env python3
"""
Turning-point / regime-change evidence base for the 2026 Bundibugyo EVD outbreak
(DR Congo + cross-border Uganda).  forecast_date = 2026-07-28.

Inputs (repository only -- no web figures):
  data/processed/DRC_numerical_data_daily.csv
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv

Methods (sources cited in reasoning/2026-07-28_turning-point-forecast-full.md):
  * exponential growth rate r by log-linear (Poisson-ish OLS on log) fit to the
    trailing 7-day incidence series
  * doubling time ln2/r
  * Rt via the Cori et al. (AJE 2013) renewal-equation estimator (EpiEstim
    formulation), gamma serial interval mean 15.3 d, sd 9.3 d
    (WHO Ebola Response Team, NEJM 2014), 14-day sliding window
  * Rt cross-check via Wallinga & Lipsitch (Proc R Soc B 2007) R=(1+r/b)^a
    for a gamma generation interval with shape a, rate b
  * binary-segmentation change-point search on log(trailing 7-day incidence)
    (single split minimising residual SS of two linear segments)
No plotting; prints a text evidence dump.
"""
import csv, math, datetime as dt
from pathlib import Path
import numpy as np

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DRC = ROOT / "data/processed/DRC_numerical_data_daily.csv"
UGC = ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv"
UGN = ROOT / "data/processed/uganda/numerical_data_uganda_numerical_values.csv"

D = lambda s: dt.date.fromisoformat(s)

# ---------------------------------------------------------------- serial interval
SI_MEAN, SI_SD = 15.3, 9.3           # WHO Ebola Response Team, NEJM 2014
SI_SHAPE = (SI_MEAN / SI_SD) ** 2    # a
SI_RATE = SI_MEAN / SI_SD ** 2       # b


def gamma_pmf(kmax=60, mean=SI_MEAN, sd=SI_SD):
    """Discretised gamma SI (Cori et al. 2013 discretisation, w0=0)."""
    a, b = (mean / sd) ** 2, mean / sd ** 2
    # regularised lower incomplete gamma via series/continued fraction
    def gser(a, x):
        if x <= 0: return 0.0
        ap, s, d = a, 1.0 / a, 1.0 / a
        for _ in range(500):
            ap += 1; d *= x / ap; s += d
            if abs(d) < abs(s) * 1e-14: break
        return s * math.exp(-x + a * math.log(x) - math.lgamma(a))
    def gcf(a, x):
        tiny = 1e-300
        b0, c, d = x + 1 - a, 1 / tiny, 1 / (x + 1 - a); h = d
        for i in range(1, 500):
            an = -i * (i - a); b0 += 2
            d = an * d + b0; d = tiny if abs(d) < tiny else d
            c = b0 + an / c; c = tiny if abs(c) < tiny else c
            d = 1 / d; delt = d * c; h *= delt
            if abs(delt - 1) < 1e-14: break
        return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h
    def P(a, x):
        if x < 0: return 0.0
        return gser(a, x) if x < a + 1 else 1 - gcf(a, x)
    cdf = [P(a, b * k) for k in range(kmax + 2)]
    w = [0.0] + [cdf[k] - cdf[k - 1] for k in range(1, kmax + 1)]
    tot = sum(w)
    return [x / tot for x in w]


W = gamma_pmf()

# ---------------------------------------------------------------- helpers
def read_drc():
    rows = []
    with open(DRC) as f:
        for r in csv.DictReader(f):
            rows.append((D(r["date"]),
                         int(r["national_cumulative_confirmed_cases"]),
                         int(r["national_cumulative_confirmed_deaths"]),
                         r["national_cumulative_suspected_cases"] or None,
                         r["national_suspected_cases_in_isolation"] or None,
                         r["national_suspected_cases_under_investigation"] or None))
    return rows


def daily_from_cum(dates, cum):
    """Reconstruct a gap-free daily incident series; spread multi-day report
    increments evenly over the days they cover (fractional counts kept)."""
    d0, d1 = dates[0], dates[-1]
    n = (d1 - d0).days + 1
    inc = [0.0] * n
    for i in range(1, len(dates)):
        span = (dates[i] - dates[i - 1]).days
        delta = cum[i] - cum[i - 1]
        per = delta / span
        for k in range(span):
            idx = (dates[i - 1] - d0).days + 1 + k
            inc[idx] = per
    grid = [d0 + dt.timedelta(days=i) for i in range(n)]
    return grid, inc


def trailing7(inc):
    return [sum(inc[max(0, i - 6):i + 1]) if i >= 6 else float("nan")
            for i in range(len(inc))]


def loglin_r(y, days):
    """OLS slope of log(y) vs t on the last `days` points -> r per day."""
    ys = [v for v in y[-days:] if v is not None and v > 0 and not math.isnan(v)]
    if len(ys) < 4: return float("nan"), float("nan")
    t = np.arange(len(ys), dtype=float)
    ly = np.log(np.array(ys))
    A = np.vstack([t, np.ones_like(t)]).T
    coef, res, *_ = np.linalg.lstsq(A, ly, rcond=None)
    r = float(coef[0])
    pred = A @ coef
    ss = float(np.sum((ly - pred) ** 2))
    se = math.sqrt(ss / max(1, len(ys) - 2) / max(1e-12, float(np.sum((t - t.mean()) ** 2))))
    return r, se


def R_from_r(r):
    """Wallinga & Lipsitch 2007, gamma GI: R = (1 + r/b)^a."""
    v = 1 + r / SI_RATE
    return v ** SI_SHAPE if v > 0 else float("nan")


def cori_rt(inc, window=14):
    """Cori et al. AJE 2013 instantaneous Rt, Gamma(1, 5) prior -> posterior mean
    (a + sum I_t) / (1/5 + sum Lambda_t) over the trailing `window` days."""
    n = len(inc)
    lam = [0.0] * n
    for t in range(n):
        lam[t] = sum(inc[t - s] * W[s] for s in range(1, min(t, len(W) - 1) + 1))
    out = [float("nan")] * n
    a_pr, b_pr = 1.0, 5.0
    for t in range(n):
        lo = t - window + 1
        if lo < 20:  # need burn-in for lambda
            continue
        si, sl = sum(inc[lo:t + 1]), sum(lam[lo:t + 1])
        if sl <= 0: continue
        out[t] = (a_pr + si) / (1.0 / b_pr + sl)
    return out


def changepoint(y, minseg=7):
    """Single change-point in slope of log(y) by exhaustive binary segmentation."""
    idx = [i for i, v in enumerate(y) if v and not math.isnan(v) and v > 0]
    ly = np.log(np.array([y[i] for i in idx])); t = np.array(idx, float)
    def rss(tt, yy):
        if len(tt) < 3: return 1e18, 0.0
        A = np.vstack([tt, np.ones_like(tt)]).T
        c, *_ = np.linalg.lstsq(A, yy, rcond=None)
        return float(np.sum((yy - A @ c) ** 2)), float(c[0])
    full, slope_full = rss(t, ly)
    best = (full, None, slope_full, slope_full)
    for k in range(minseg, len(t) - minseg):
        r1, s1 = rss(t[:k], ly[:k]); r2, s2 = rss(t[k:], ly[k:])
        if r1 + r2 < best[0]:
            best = (r1 + r2, k, s1, s2)
    return best, full, slope_full, idx


def wow(y, grid, label):
    """week-over-week ratios of non-overlapping 7-day totals, anchored at end."""
    out = []
    i = len(y) - 1
    while i - 7 >= 6:
        out.append((grid[i], y[i], y[i - 7], y[i] / y[i - 7] if y[i - 7] else float("nan")))
        i -= 7
    return list(reversed(out))


# ================================================================= DRC
print("=" * 78)
print("DRC — INSP national sitrep daily cumulative (data/processed/DRC_numerical_data_daily.csv)")
print("=" * 78)
rows = read_drc()
dates = [r[0] for r in rows]
cc = [r[1] for r in rows]
cd = [r[2] for r in rows]
print(f"series {dates[0]} -> {dates[-1]}  ({len(rows)} report days, "
      f"{(dates[-1]-dates[0]).days+1} calendar days)")
print(f"ANCHOR cases  = {cc[-1]} cumulative confirmed on {dates[-1]}")
print(f"ANCHOR deaths = {cd[-1]} cumulative confirmed deaths on {dates[-1]}")
print(f"missing report days: "
      f"{[str(dates[i-1]+dt.timedelta(days=k+1)) for i in range(1,len(dates)) for k in range((dates[i]-dates[i-1]).days-1)]}")

print("\n-- raw day-on-day increments, last 21 report days --")
print(f"{'date':<12}{'dCases':>8}{'dDeaths':>9}{'span_d':>8}{'c/day':>8}{'d/day':>8}{'incrCFR':>9}")
for i in range(len(rows) - 21, len(rows)):
    span = (dates[i] - dates[i - 1]).days
    dc, dd = cc[i] - cc[i - 1], cd[i] - cd[i - 1]
    print(f"{dates[i]!s:<12}{dc:>8}{dd:>9}{span:>8}{dc/span:>8.1f}{dd/span:>8.1f}"
          f"{(dd/dc if dc else float('nan')):>9.2f}")

for name, cum in (("CASES", cc), ("DEATHS", cd)):
    print("\n" + "-" * 78)
    print(f"DRC {name}")
    print("-" * 78)
    grid, inc = daily_from_cum(dates, cum)
    t7 = trailing7(inc)

    print(" weekly (non-overlapping, week-ending Sunday) new counts:")
    # calendar Sunday week-ends
    sundays = [d for d in grid if d.weekday() == 6]
    cmap = {}
    running = cum[0]
    ci = 0
    for d in grid:
        while ci + 1 < len(dates) and dates[ci + 1] <= d:
            ci += 1
        cmap[d] = cum[ci] if dates[ci] <= d else cum[ci]
    # exact cumulative at each reported date; interpolate for Sundays w/o report
    interp = {}
    for i, d in enumerate(grid):
        interp[d] = cum[0] + sum(inc[1:i + 1])
    prev = None
    for s in sundays:
        v = interp[s]
        if prev is not None:
            print(f"   wk ending {s}: cum {v:8.0f}   new {v-prev:7.1f}"
                  f"   ratio vs prev wk {((v-prev)/pw if pw else float('nan')):6.2f}")
        if prev is not None:
            pw = v - prev
        else:
            pw = None
        prev = v
    tail_days = (grid[-1] - sundays[-1]).days
    if tail_days:
        print(f"   partial {sundays[-1]+dt.timedelta(days=1)}..{grid[-1]} "
              f"({tail_days} d): new {interp[grid[-1]]-interp[sundays[-1]]:7.1f}"
              f"  -> {(interp[grid[-1]]-interp[sundays[-1]])/tail_days:.1f}/day"
              f"  (7-day equiv {(interp[grid[-1]]-interp[sundays[-1]])/tail_days*7:.0f})")

    print("\n trailing 7-day incidence, last 28 days:")
    for i in range(len(grid) - 28, len(grid)):
        prev7 = t7[i - 7] if i >= 13 else float("nan")
        print(f"   {grid[i]}  inc/day {inc[i]:7.1f}   T7 {t7[i]:8.1f}"
              f"   T7/T7(-7) {t7[i]/prev7 if prev7 and not math.isnan(prev7) else float('nan'):6.3f}")

    for wdays in (10, 14, 21, 28):
        r, se = loglin_r(t7, wdays)
        dbl = math.log(2) / r if r > 0 else float("nan")
        print(f"  r({wdays:2d}d on T7) = {r:+.4f}/d (se {se:.4f})  "
              f"weekly x{math.exp(7*r):.2f}  Td {dbl:6.1f} d  R_WL {R_from_r(r):.2f}")

    rt = cori_rt(inc, window=14)
    print("  Cori Rt (14-d window), last 6 weekly points:")
    for i in range(len(grid) - 1, max(20, len(grid) - 43), -7):
        if not math.isnan(rt[i]):
            print(f"     {grid[i]}  Rt = {rt[i]:.2f}")

    best, full, sf, idx = changepoint(t7[13:])
    if best[1] is not None:
        cpi = idx[best[1]] + 13
        print(f"  change-point in log-T7 slope: {grid[cpi]}  "
              f"slope before {best[2]:+.4f}/d -> after {best[3]:+.4f}/d  "
              f"(RSS {best[0]:.3f} vs no-split {full:.3f}, "
              f"{100*(1-best[0]/full):.0f}% variance reduction)")

# ---- artifact sensitivity: remove the 2026-07-22 bulk reclassification
print("\n" + "=" * 78)
print("DRC ARTIFACT SENSITIVITY — 2026-07-22 bulk increment")
print("=" * 78)
i22 = dates.index(D("2026-07-22"))
dc22, dd22 = cc[i22] - cc[i22 - 1], cd[i22] - cd[i22 - 1]
neigh_c = [(cc[i] - cc[i - 1]) / (dates[i] - dates[i - 1]).days
           for i in range(i22 - 6, i22)] + \
          [(cc[i] - cc[i - 1]) / (dates[i] - dates[i - 1]).days
           for i in range(i22 + 1, i22 + 4)]
neigh_d = [(cd[i] - cd[i - 1]) / (dates[i] - dates[i - 1]).days
           for i in range(i22 - 6, i22)] + \
          [(cd[i] - cd[i - 1]) / (dates[i] - dates[i - 1]).days
           for i in range(i22 + 1, i22 + 4)]
print(f"  2026-07-22 increment: +{dc22} cases, +{dd22} deaths  -> incremental CFR "
      f"{dd22/dc22:.0%}")
print(f"  neighbouring daily mean: cases {np.mean(neigh_c):.1f}, deaths {np.mean(neigh_d):.1f}"
      f"  -> excess {dc22-np.mean(neigh_c):.0f} cases, {dd22-np.mean(neigh_d):.0f} deaths")
print(f"  overall cumulative CFR among confirmed at anchor: {cd[-1]/cc[-1]:.1%}")
print(f"  CFR excluding the 07-22 step: {(cd[-1]-dd22+np.mean(neigh_d))/(cc[-1]-dc22+np.mean(neigh_c)):.1%}")

for name, cum, ex in (("CASES", cc, dc22 - float(np.mean(neigh_c))),
                      ("DEATHS", cd, dd22 - float(np.mean(neigh_d)))):
    adj = [v - (ex if dates[i] >= D("2026-07-22") else 0) for i, v in enumerate(cum)]
    grid, inc = daily_from_cum(dates, adj)
    t7 = trailing7(inc)
    r, se = loglin_r(t7, 14)
    print(f"  de-spiked {name}: T7 at anchor {t7[-1]:.0f} (raw "
          f"{trailing7(daily_from_cum(dates,cum)[1])[-1]:.0f}); "
          f"r(14d) {r:+.4f}/d  weekly x{math.exp(7*r):.2f}  R_WL {R_from_r(r):.2f}  "
          f"Rt_Cori {cori_rt(inc,14)[-1]:.2f}")

# ---- supporting operational indicators
print("\n  operational context (same file):")
for lbl, k in (("suspected in isolation", 6), ("suspected under investigation", 7),
               ("cumulative recovered", 4)):
    vals = [(rows[i][0], rows[i][k - 2]) for i in range(len(rows) - 15, len(rows))
            if rows[i][k - 2] is not None]
    if vals:
        print(f"   {lbl}: {vals[0][0]}={vals[0][1]} ... {vals[-1][0]}={vals[-1][1]}")

# ================================================================= UGANDA
print("\n" + "=" * 78)
print("UGANDA — MoH dashboard (data/processed/uganda/)")
print("=" * 78)
ug = []
with open(UGC) as f:
    for r in csv.DictReader(f):
        ug.append((D(r["date"]), int(r["new_confirmed_cases"]), int(r["cumulative_confirmed_cases"])))
snap = list(csv.DictReader(open(UGN)))[0]
print(f"case series {ug[0][0]} -> {ug[-1][0]} ({len(ug)} rows)")
print(f"ANCHOR cases  = {ug[-1][2]} cumulative confirmed on {ug[-1][0]}")
print(f"ANCHOR deaths = {snap['cumulative_deaths']} cumulative deaths on {snap['date']}")
nz = [(d, n) for d, n, _ in ug if n > 0]
print(f"days with >0 new confirmed: {[(str(d), n) for d, n in nz]}")
last_case = nz[-1][0]
print(f"last new confirmed case: {last_case}  -> {(ug[-1][0]-last_case).days} days of zero "
      f"reported incidence up to the anchor; {(D('2026-07-28')-last_case).days} days to forecast_date")
for k in ("imported_cases", "local_cases", "cumulative_deaths", "recoveries",
          "current_admissions", "active_contacts_under_follow_up",
          "contacts_listed_all_time", "contacts_completed_21_day_follow_up",
          "total_alerts", "alerts_verified", "total_persons_tested",
          "travellers_screened"):
    print(f"   {k:<38}= {snap[k]}")
# incubation-period arithmetic
for mult, lbl in ((21, "1 max incubation period"), (42, "2 incubation periods (WHO end-of-outbreak)")):
    print(f"   {lbl}: {last_case} + {mult} d = {last_case+dt.timedelta(days=mult)}")

# weekly Uganda counts
print("\n  weekly new confirmed (week-ending Sunday):")
by = {}
for d, n, _ in ug:
    s = d + dt.timedelta(days=(6 - d.weekday()) % 7)
    by[s] = by.get(s, 0) + n
for s in sorted(by):
    print(f"   {s}: {by[s]}")

# ================================================================= HORIZONS
print("\n" + "=" * 78)
print("HORIZONS")
print("=" * 78)
fd = D("2026-07-28")
print(f"forecast_date {fd} ({fd.strftime('%A')})")
h = []
d = fd
while len(h) < 4:
    if d.weekday() == 6:
        h.append(d)
    d += dt.timedelta(days=1)
for i, hd in enumerate(h, 1):
    print(f"  +{i}  {hd} ({hd.strftime('%A')})   days_from_anchor: "
          f"DRC(2026-07-25)={(hd-D('2026-07-25')).days}  UGA(2026-07-21)={(hd-D('2026-07-21')).days}")
