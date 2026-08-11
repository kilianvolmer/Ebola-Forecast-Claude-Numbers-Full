#!/usr/bin/env python3
"""
Turning-point / regime-change evidence for the 2026 Bundibugyo EVD outbreak.
forecast_date = 2026-08-11.

Outbreak figures: repository only
  - data/processed/DRC_numerical_data_daily.csv           (INSP RDC national sitreps)
  - data/processed/uganda/numerical_data_uganda_cases.csv (Uganda MoH dashboard)
  - data/processed/uganda/numerical_data_uganda_numerical_values.csv

Methods / parameters taken from the literature (URLs in the reasoning file):
  - EVD serial interval ~ Gamma(mean 15.3 d, sd 9.3 d)  [WHO Ebola Response Team, NEJM 2014]
  - R from growth rate r for a gamma GI: R = (1 + r/b)^a [Wallinga & Lipsitch 2007]
  - Instantaneous Rt, renewal equation, 14-d sliding window [Cori et al. 2013]
  - Generalized growth model C'(t) = r C(t)^p, deceleration parameter p
    [Viboud, Simonsen & Chowell, Epidemics 2016; district-level EVD mean p = 0.59, range 0.14-0.97]
  - Binary-segmentation change point on log trailing incidence [Eales et al.]
"""

import csv
import math
import datetime as dt
from bisect import bisect_left

import numpy as np

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
DRC = f"{REPO}/data/processed/DRC_numerical_data_daily.csv"
UGA_CASES = f"{REPO}/data/processed/uganda/numerical_data_uganda_cases.csv"
UGA_SNAP = f"{REPO}/data/processed/uganda/numerical_data_uganda_numerical_values.csv"

FORECAST_DATE = dt.date(2026, 8, 11)

# --- EVD generation interval (WHO Ebola Response Team, NEJM 2014) ---
GI_MEAN, GI_SD = 15.3, 9.3
GI_SHAPE = (GI_MEAN / GI_SD) ** 2            # a
GI_RATE = GI_MEAN / (GI_SD ** 2)             # b  (per day)

# The task also asks for an Rt proxy with a ~14-day generation time; reported alongside.
GI_MEAN_PROXY = 14.0


def R_from_r(r, mean=GI_MEAN, sd=GI_SD):
    """Wallinga-Lipsitch for a gamma generation interval: R = (1 + r/b)^a."""
    a = (mean / sd) ** 2
    b = mean / (sd ** 2)
    base = 1.0 + r / b
    if base <= 0:
        return float("nan")
    return base ** a


def gi_pmf(kmax=60, mean=GI_MEAN, sd=GI_SD):
    """Discretised gamma generation-interval pmf on days 1..kmax."""
    from math import lgamma
    a = (mean / sd) ** 2
    b = mean / (sd ** 2)

    def cdf(x):
        # regularised lower incomplete gamma via series/continued fraction
        if x <= 0:
            return 0.0
        z = b * x
        if z < a + 1:
            s, term, n = 1.0 / a, 1.0 / a, 0
            while True:
                n += 1
                term *= z / (a + n)
                s += term
                if abs(term) < abs(s) * 1e-14 or n > 10000:
                    break
            return s * math.exp(-z + a * math.log(z) - lgamma(a))
        # continued fraction for Q
        tiny = 1e-300
        f, c, d = tiny, tiny, 0.0
        b0 = z + 1.0 - a
        c, d = 1.0 / tiny, 1.0 / b0
        f = d
        for i in range(1, 10000):
            an = -i * (i - a)
            b0 += 2.0
            d = an * d + b0
            if abs(d) < tiny:
                d = tiny
            c = b0 + an / c
            if abs(c) < tiny:
                c = tiny
            d = 1.0 / d
            delta = d * c
            f *= delta
            if abs(delta - 1.0) < 1e-14:
                break
        Q = math.exp(-z + a * math.log(z) - lgamma(a)) * f
        return 1.0 - Q

    w = np.array([cdf(k) - cdf(k - 1) for k in range(1, kmax + 1)])
    return w / w.sum()


def cori_rt(incidence, dates, window=14, w=None):
    """Instantaneous Rt (Cori 2013), Gamma(1,5) prior, sliding window ending at t."""
    if w is None:
        w = gi_pmf()
    n = len(incidence)
    out = {}
    a_prior, b_prior = 1.0, 5.0
    for t in range(n):
        s0 = t - window + 1
        if s0 < 15:
            continue
        num = a_prior - 1.0 + sum(incidence[s0:t + 1])
        den = 0.0
        for s in range(s0, t + 1):
            lam = 0.0
            for k in range(1, min(len(w), s) + 1):
                lam += incidence[s - k] * w[k - 1]
            den += lam
        if den <= 0:
            continue
        out[dates[t]] = num / (1.0 / b_prior + den)
    return out


# ------------------------------------------------------------------ load DRC
rows = []
with open(DRC) as fh:
    for r in csv.DictReader(fh):
        rows.append(r)

ARTIFACT_ROWS = {dt.date(2026, 8, 6)}   # values 5/53/3/4/2 -> not cumulative; wrong table


def num(x):
    x = (x or "").strip()
    return float(x) if x else None


cum = []          # (date, cases, deaths, recovered)
aux = []          # (date, susp_new, isolation, under_investigation)
for r in rows:
    d = dt.date.fromisoformat(r["date"])
    c = num(r["national_cumulative_confirmed_cases"])
    de = num(r["national_cumulative_confirmed_deaths"])
    rec = num(r["national_cumulative_recovered_cases"])
    aux.append((d,
                num(r["national_cumulative_suspected_cases"]),
                num(r["national_suspected_cases_in_isolation"]),
                num(r["national_suspected_cases_under_investigation"])))
    if d in ARTIFACT_ROWS or c is None or de is None:
        continue
    cum.append((d, c, de, rec))

cum.sort()
anchor_date, anchor_cases, anchor_deaths, anchor_rec = cum[-1]

print("=" * 78)
print("DRC  anchor:", anchor_date, anchor_date.strftime("%A"),
      "| cum confirmed cases", int(anchor_cases),
      "| cum confirmed deaths", int(anchor_deaths),
      "| recovered", int(anchor_rec))
print("report days used:", len(cum), "  first:", cum[0][0])
print("dropped as extraction artifact:", sorted(ARTIFACT_ROWS))
print("=" * 78)

# monotonicity check
bad = [(cum[i][0], cum[i][1], cum[i + 1][1]) for i in range(len(cum) - 1)
       if cum[i + 1][1] < cum[i][1] or cum[i + 1][2] < cum[i][2]]
print("non-monotone cumulative pairs:", bad if bad else "none")

# ---------------------------------------------- daily incidence, gaps spread
start, end = cum[0][0], cum[-1][0]
ndays = (end - start).days + 1
daily_c = np.zeros(ndays)
daily_d = np.zeros(ndays)
days = [start + dt.timedelta(days=i) for i in range(ndays)]
for i in range(len(cum) - 1):
    d0, c0, e0, _ = cum[i]
    d1, c1, e1, _ = cum[i + 1]
    span = (d1 - d0).days
    for k in range(1, span + 1):
        idx = (d0 + dt.timedelta(days=k) - start).days
        daily_c[idx] = (c1 - c0) / span
        daily_d[idx] = (e1 - e0) / span

gap_days = [d for d in days if d not in {x[0] for x in cum}]
print("\nmissing/imputed report days:", ", ".join(str(g) for g in gap_days))


def idx(d):
    return (d - start).days


# ------------------------------------------------- de-spike the 07-22 batch
SPIKE = dt.date(2026, 7, 22)
si = idx(SPIKE)
base_c = np.mean(np.concatenate([daily_c[si - 4:si], daily_c[si + 1:si + 6]]))
base_d = np.mean(np.concatenate([daily_d[si - 4:si], daily_d[si + 1:si + 6]]))
exc_c = daily_c[si] - base_c
exc_d = daily_d[si] - base_d
print(f"\n2026-07-22 batch: reported {daily_c[si]:.0f} cases / {daily_d[si]:.0f} deaths; "
      f"local baseline {base_c:.1f} / {base_d:.1f}/day -> excess {exc_c:.0f} cases, {exc_d:.0f} deaths")

ds_c = daily_c.copy()
ds_d = daily_d.copy()
ds_c[si] = base_c
ds_d[si] = base_d

# ---------------------------------------------------- weekly (Sunday-ending)
def week_end(d):
    return d + dt.timedelta(days=(6 - d.weekday()) % 7)


weeks = {}
for i, d in enumerate(days):
    we = week_end(d)
    w = weeks.setdefault(we, {"raw_c": 0.0, "raw_d": 0.0, "ds_c": 0.0, "ds_d": 0.0, "n": 0})
    w["raw_c"] += daily_c[i]; w["raw_d"] += daily_d[i]
    w["ds_c"] += ds_c[i]; w["ds_d"] += ds_d[i]; w["n"] += 1

print("\nweekly new confirmed (week-ending Sunday)  raw | de-spiked | de-spiked WoW | days observed")
wk = sorted(weeks)
for j, we in enumerate(wk):
    w = weeks[we]
    prev = weeks[wk[j - 1]] if j else None
    # compare on a per-day rate basis so the partial week is fair
    if prev and prev["ds_c"] > 0:
        wow_c = (w["ds_c"] / w["n"]) / (prev["ds_c"] / prev["n"])
        wow_d = (w["ds_d"] / w["n"]) / (prev["ds_d"] / prev["n"]) if prev["ds_d"] > 0 else float("nan")
    else:
        wow_c = wow_d = float("nan")
    flag = "  <-- PARTIAL" if w["n"] < 7 else ""
    print(f"  wk end {we}  C {w['raw_c']:6.0f} | {w['ds_c']:6.0f} | x{wow_c:5.3f}   "
          f"D {w['raw_d']:5.0f} | {w['ds_d']:5.0f} | x{wow_d:5.3f}   n={w['n']}{flag}")

# ------------------------------------------------ trailing-window arithmetic
print("\n--- trailing-window growth, anchored at", anchor_date, "---")


def window_rate(arr, d_end, ndays_):
    i1 = idx(d_end)
    i0 = i1 - ndays_ + 1
    return arr[i0:i1 + 1].sum(), arr[i0:i1 + 1].sum() / ndays_


for label, arr in (("cases", ds_c), ("deaths", ds_d)):
    print(f"\n  {label} (de-spiked)")
    for n in (6, 7, 14, 21):
        tot_now, rate_now = window_rate(arr, anchor_date, n)
        tot_prev, rate_prev = window_rate(arr, anchor_date - dt.timedelta(days=n), n)
        ratio = rate_now / rate_prev if rate_prev > 0 else float("nan")
        r = math.log(ratio) / n if ratio > 0 else float("nan")
        wow = math.exp(r * 7)
        dt_ = math.log(2) / r if r != 0 else float("inf")
        print(f"    last {n:2d}d {tot_now:7.1f} ({rate_now:5.2f}/d)  vs prior {n:2d}d "
              f"{tot_prev:7.1f} ({rate_prev:5.2f}/d)  ratio {ratio:5.3f}  "
              f"r={r:+.4f}/d  x{wow:5.3f}/wk  {'doubling' if r>0 else 'halving'} "
              f"{abs(dt_):5.1f}d  R_WL={R_from_r(r):5.3f}  R_WL(GI14)={R_from_r(r, 14.0, 9.3):5.3f}")

# log-linear regression reference trend on trailing 21 days
for label, arr in (("cases", ds_c), ("deaths", ds_d)):
    i1 = idx(anchor_date)
    for nn in (14, 21, 28):
        y = arr[i1 - nn + 1:i1 + 1]
        x = np.arange(nn)
        yy = np.log(np.maximum(y, 0.5))
        slope, intercept = np.polyfit(x, yy, 1)
        resid = yy - (slope * x + intercept)
        se = math.sqrt((resid ** 2).sum() / (nn - 2) / ((x - x.mean()) ** 2).sum())
        print(f"  log-linear {label} last {nn}d: r={slope:+.4f}/d (SE {se:.4f}, "
              f"95% CI {slope-1.96*se:+.4f}..{slope+1.96*se:+.4f})  x{math.exp(slope*7):5.3f}/wk  "
              f"R_WL={R_from_r(slope):5.3f}")

# --------------------------------------------------------------- Cori Rt
w = gi_pmf()
rt_c = cori_rt(list(ds_c), days, 14, w)
rt_d = cori_rt(list(ds_d), days, 14, w)
print("\n--- Cori Rt (14-d window, de-spiked, Gamma(1,5) prior) ---")
for d in days:
    if d in rt_c and (d.weekday() == 6 or d == anchor_date):
        print(f"   {d}  Rt_cases {rt_c[d]:5.3f}   Rt_deaths {rt_d.get(d, float('nan')):5.3f}"
              + ("   <-- ANCHOR" if d == anchor_date else ""))

# -------------------------------------------------- GGM deceleration param p
def fit_ggm(daily, cumul, i_end, nlast=21):
    best = None
    for p in np.arange(0.01, 1.201, 0.01):
        for rr in np.arange(0.01, 40.0, 0.01):
            pass
        break
    # profile: for each p, r solved by Poisson MLE  r = sum(y) / sum(C^p)
    for p in np.arange(0.01, 1.201, 0.005):
        num_, den_ = 0.0, 0.0
        for i in range(i_end - nlast + 1, i_end + 1):
            num_ += daily[i]
            den_ += cumul[i - 1] ** p
        if den_ <= 0:
            continue
        rr = num_ / den_
        ll = 0.0
        for i in range(i_end - nlast + 1, i_end + 1):
            mu = rr * cumul[i - 1] ** p
            if mu <= 0:
                continue
            ll += daily[i] * math.log(mu) - mu
        if best is None or ll > best[2]:
            best = (p, rr, ll)
    return best


cum_c = np.cumsum(ds_c) + cum[0][1] - ds_c[0]
cum_d = np.cumsum(ds_d) + cum[0][2] - ds_d[0]
ie = idx(anchor_date)
p_c = fit_ggm(ds_c, cum_c, ie, 21)
p_d = fit_ggm(ds_d, cum_d, ie, 21)
print(f"\n--- GGM deceleration parameter (last 21 de-spiked days, Poisson MLE) ---")
print(f"   cases : p = {p_c[0]:.3f}  (r = {p_c[1]:.4f})")
print(f"   deaths: p = {p_d[0]:.3f}  (r = {p_d[1]:.4f})")
print("   reference: West-Africa district-level EVD mean p = 0.59 (range 0.14-0.97)")

# ------------------------------------------------------------ change point
def binseg(arr, d0, d1, min_seg=10):
    i0, i1 = idx(d0), idx(d1)
    y = np.log(np.maximum(arr[i0:i1 + 1], 0.5))
    x = np.arange(len(y))

    def rss(xx, yy):
        if len(yy) < 2:
            return 0.0
        s, b = np.polyfit(xx, yy, 1)
        return float(((yy - (s * xx + b)) ** 2).sum()), s

    tot, slope_all = rss(x, y)
    best = None
    for k in range(min_seg, len(y) - min_seg):
        r1, s1 = rss(x[:k], y[:k])
        r2, s2 = rss(x[k:], y[k:])
        if best is None or r1 + r2 < best[1]:
            best = (k, r1 + r2, s1, s2)
    k, r12, s1, s2 = best
    n = len(y)
    F = ((tot - r12) / 2) / (r12 / (n - 4))
    return days[i0 + k], s1, s2, 100 * (1 - r12 / tot), F, n, slope_all


print("\n--- change point (binary segmentation on log de-spiked daily incidence) ---")
for label, arr in (("cases", ds_c), ("deaths", ds_d)):
    cp, s1, s2, red, F, n, sall = binseg(arr, dt.date(2026, 6, 7), anchor_date)
    print(f"  {label}: best split {cp}  slope {s1:+.4f} -> {s2:+.4f} /d "
          f"(R {R_from_r(s1):.2f} -> {R_from_r(s2):.2f})  RSS reduction {red:.0f}%  F={F:.1f} on 2,{n-4} df")

print("\n  forced late splits (last-segment slope; tests whether deceleration is progressive)")
for label, arr in (("cases", ds_c), ("deaths", ds_d)):
    print(f"    {label}:")
    for sp in ("2026-07-16", "2026-07-19", "2026-07-22", "2026-07-25", "2026-07-28", "2026-07-31"):
        spd = dt.date.fromisoformat(sp)
        i0, i1 = idx(spd), idx(anchor_date)
        y = np.log(np.maximum(arr[i0:i1 + 1], 0.5))
        x = np.arange(len(y))
        s, b = np.polyfit(x, y, 1)
        print(f"      split {sp} -> r={s:+.4f}/d  x{math.exp(s*7):5.3f}/wk  R_WL={R_from_r(s):5.3f}  (n={len(y)}d)")

# ------------------------------------------------------- Monte Carlo on ratio
rng = np.random.default_rng(20260811)
N = 60000
print("\n--- Monte Carlo on the anchor-window rate ratio (last 6 observed days vs prior 7) ---")
# observed blocks straight from the cumulative series (no imputation needed)
def cval(d):
    for dd, c, e, _ in cum:
        if dd == d:
            return c, e
    return None


c_0726, d_0726 = cval(dt.date(2026, 7, 26))
c_0802, d_0802 = cval(dt.date(2026, 8, 2))
c_0808, d_0808 = cval(dt.date(2026, 8, 8))
blk_now_c, blk_now_d, n_now = c_0808 - c_0802, d_0808 - d_0802, 6
blk_prev_c, blk_prev_d, n_prev = c_0802 - c_0726, d_0802 - d_0726, 7
print(f"   cases : last {n_now}d = {blk_now_c:.0f} ({blk_now_c/n_now:.2f}/d) vs prior {n_prev}d = "
      f"{blk_prev_c:.0f} ({blk_prev_c/n_prev:.2f}/d)  point ratio {(blk_now_c/n_now)/(blk_prev_c/n_prev):.3f}")
print(f"   deaths: last {n_now}d = {blk_now_d:.0f} ({blk_now_d/n_now:.2f}/d) vs prior {n_prev}d = "
      f"{blk_prev_d:.0f} ({blk_prev_d/n_prev:.2f}/d)  point ratio {(blk_now_d/n_now)/(blk_prev_d/n_prev):.3f}")

for label, now, prev in (("cases", blk_now_c, blk_prev_c), ("deaths", blk_now_d, blk_prev_d)):
    # Poisson observation noise + right-truncation / catch-up uplift on the 4-day
    # unreported block 08-05..08-07 that the 08-08 sitrep had to absorb.
    a = rng.poisson(now, N).astype(float)
    b = rng.poisson(prev, N).astype(float)
    uplift = rng.uniform(1.00, 1.30, N)      # 0-30% of the recent block still to be backfilled
    ratio = (a * uplift / n_now) / (b / n_prev)
    q = np.quantile(ratio, [0.10, 0.5, 0.90])
    print(f"   {label}: median {q[1]:.3f}  80% CI [{q[0]:.3f}, {q[2]:.3f}]   "
          f"P(<0.88)={np.mean(ratio<0.88):.2f}  P(0.88-1.05)={np.mean((ratio>=0.88)&(ratio<1.05)):.2f}  "
          f"P(1.05-1.15)={np.mean((ratio>=1.05)&(ratio<1.15)):.2f}  P(>=1.15)={np.mean(ratio>=1.15):.2f}")

# ------------------------------------------------------- gap-report behaviour
print("\n--- historical behaviour of the report that closes a reporting gap ---")
for i in range(1, len(cum)):
    d0, c0, e0, _ = cum[i - 1]
    d1, c1, e1, _ = cum[i]
    span = (d1 - d0).days
    if span > 1:
        j0 = max(0, idx(d0) - 10)
        prior_rate = ds_c[j0:idx(d0) + 1].mean()
        print(f"   gap closed {d1} covering {span}d: {(c1-c0)/span:5.1f} cases/d "
              f"vs preceding-10d mean {prior_rate:5.1f}/d -> "
              f"{'CATCH-UP' if (c1-c0)/span > prior_rate*1.05 else ('DEFICIT' if (c1-c0)/span < prior_rate*0.95 else 'neutral')}")

# -------------------------------------------------------------- confounders
print("\n--- confounders / leading indicators ---")
susp = [(d, s) for d, s, _, _ in aux if s is not None and d not in ARTIFACT_ROWS]
iso = [(d, s) for d, _, s, _ in aux if s is not None and d not in ARTIFACT_ROWS]
inv = [(d, s) for d, _, _, s in aux if s is not None]


def logslope(series, d0, d1):
    pts = [(d, v) for d, v in series if d0 <= d <= d1 and v > 0]
    if len(pts) < 3:
        return None
    x = np.array([(d - d0).days for d, _ in pts], float)
    y = np.log(np.array([v for _, v in pts], float))
    s, b = np.polyfit(x, y, 1)
    return s, len(pts), np.mean([v for _, v in pts])


for name, series in (("suspected-case inflow/day", susp),
                     ("suspects in isolation (occupancy)", iso),
                     ("suspects under investigation (backlog)", inv)):
    last = series[-1]
    r14 = logslope(series, anchor_date - dt.timedelta(days=17), anchor_date)
    r35 = logslope(series, anchor_date - dt.timedelta(days=38), anchor_date - dt.timedelta(days=18))
    print(f"   {name}: last = {last[1]:.0f} on {last[0]}")
    if r14:
        print(f"      recent 18d: slope {r14[0]:+.4f}/d (x{math.exp(r14[0]*7):.3f}/wk), mean {r14[2]:.0f}, n={r14[1]}")
    if r35:
        print(f"      prior 21d : slope {r35[0]:+.4f}/d (x{math.exp(r35[0]*7):.3f}/wk), mean {r35[2]:.0f}, n={r35[1]}")

# outcome resolution / CFR
unresolved = anchor_cases - anchor_rec - anchor_deaths
print(f"\n   outcomes at anchor: {int(anchor_cases)} confirmed, {int(anchor_deaths)} deaths, "
      f"{int(anchor_rec)} recovered -> {int(unresolved)} unresolved ({unresolved/anchor_cases:.1%})")
print(f"   naive CFR {anchor_deaths/anchor_cases:.1%}; CFR among resolved "
      f"{anchor_deaths/(anchor_deaths+anchor_rec):.1%}")
rec_rate = (anchor_rec - 727) / 6
print(f"   recoveries last 6d: {rec_rate:.1f}/day vs deaths {blk_now_d/6:.1f}/day "
      f"-> {'still diverging' if rec_rate < blk_now_d/6 else 'converging'}")

# right-truncation sensitivity on the anchor block
print("\n   right-truncation sensitivity (uplift applied to the 08-03..08-08 block):")
for up in (0.0, 0.10, 0.20, 0.30, 0.40):
    rc = ((blk_now_c * (1 + up)) / n_now) / (blk_prev_c / n_prev)
    rd = ((blk_now_d * (1 + up)) / n_now) / (blk_prev_d / n_prev)
    print(f"      +{up:.0%}: cases ratio {rc:.3f}, deaths ratio {rd:.3f}")

# ------------------------------------------------------------------- Uganda
print("\n" + "=" * 78)
print("UGANDA")
print("=" * 78)
ug = []
with open(UGA_CASES) as fh:
    for r in csv.DictReader(fh):
        ug.append((dt.date.fromisoformat(r["date"]), int(r["new_confirmed_cases"]), int(r["cumulative_confirmed_cases"])))
ug.sort()
ug_anchor = ug[-1][0]
last_case = max(d for d, n, _ in ug if n > 0)
print(f"anchor {ug_anchor} ({ug_anchor.strftime('%A')}): cumulative confirmed {ug[-1][2]}")
print("days with new confirmed cases:", ", ".join(f"{d}({n})" for d, n, _ in ug if n > 0))
print(f"last confirmed case {last_case}")
print(f"  zero-incidence days observed in repo (to anchor): {(ug_anchor-last_case).days}")
print(f"  days from last case to forecast_date: {(FORECAST_DATE-last_case).days}")
print(f"  21-d (max incubation) mark: {last_case+dt.timedelta(days=21)}")
print(f"  42-d WHO end-of-outbreak mark: {last_case+dt.timedelta(days=42)}")
print(f"  repo information gap (anchor -> forecast_date): {(FORECAST_DATE-ug_anchor).days} days")

with open(UGA_SNAP) as fh:
    snaps = list(csv.DictReader(fh))
print("snapshot rows:", [s["date"] for s in snaps],
      "identical:" , snaps[0] == snaps[1] if len(snaps) > 1 else "n/a")
s = snaps[-1]
for k in ("cumulative_confirmed_cases", "cumulative_deaths", "recoveries", "imported_cases",
          "local_cases", "current_admissions", "active_contacts_under_follow_up",
          "contacts_completed_21_day_follow_up", "contacts_listed_all_time",
          "total_alerts", "alerts_verified", "total_persons_tested", "travellers_screened"):
    print(f"   {k}: {s[k]}")

# importation hazard, Jeffreys posterior on the observed zero-run
n_zero_obs = (ug_anchor - last_case).days
lam = 0.5 / n_zero_obs
print(f"\nJeffreys rate on {n_zero_obs} observed zero days: lambda = {lam:.5f}/day")
horizons = [dt.date(2026, 8, 16), dt.date(2026, 8, 23), dt.date(2026, 8, 30), dt.date(2026, 9, 6)]
for h in horizons:
    dd = (h - FORECAST_DATE).days
    dd_anchor = (h - ug_anchor).days
    print(f"   {h}: P(>=1 new case, from forecast_date, {dd:2d}d) = {1-math.exp(-lam*dd):.3f}   "
          f"| from anchor ({dd_anchor:2d}d incl. the blind gap) = {1-math.exp(-lam*dd_anchor):.3f}")

# ------------------------------------------------------------------ horizons
print("\n" + "=" * 78)
print("HORIZONS (week-ending Sunday, on/after forecast_date", FORECAST_DATE,
      FORECAST_DATE.strftime("(%A)"), ")")
print("=" * 78)
h = FORECAST_DATE + dt.timedelta(days=(6 - FORECAST_DATE.weekday()) % 7)
for k in range(1, 5):
    print(f"  +{k}  {h} ({h.strftime('%A')})  days_from_anchor: DRC {(h-anchor_date).days}, "
          f"Uganda {(h-ug_anchor).days}")
    h += dt.timedelta(days=7)
