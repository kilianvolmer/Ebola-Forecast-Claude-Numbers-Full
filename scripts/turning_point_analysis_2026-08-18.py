#!/usr/bin/env python3
"""
Turning-point / regime-change evidence for the 2026 Bundibugyo EVD outbreak.
forecast_date = 2026-08-18.

Outbreak figures: repository only
  - data/processed/DRC_numerical_data_daily.csv            (INSP RDC national sitreps)
  - data/processed/DRC_numerical_data_daily_metadata.json  (provenance / scrape audit)
  - data/processed/uganda/numerical_data_uganda_cases.csv  (Uganda MoH dashboard)
  - data/processed/uganda/numerical_data_uganda_numerical_values.csv

Methods / parameters taken from the literature (URLs in the reasoning file):
  - EVD serial interval ~ Gamma(mean 15.3 d, sd 9.3 d)  [WHO Ebola Response Team, NEJM 2014]
  - R from growth rate r for a gamma GI: R = (1 + r/b)^a [Wallinga & Lipsitch 2007]
  - Instantaneous Rt, renewal equation, 14-d sliding window [Cori et al. 2013]
  - Generalized growth model C'(t) = r C(t)^p, deceleration parameter p
    [Viboud, Simonsen & Chowell, Epidemics 2016; district-level EVD mean p = 0.59]
  - Binary-segmentation change point on log incidence [Eales et al.]
  - Resurgence is intrinsically slower to detect than suppression (5-10x)
    [Parag & Donnelly, PLoS Comput Biol 2022, e1010004]
  - Rt-probability trend classification bands [CDC MMWR 73(46), 2024]

DATA-QUALITY HANDLING THIS RUN (see reasoning file S1):
  * 2026-08-06 row dropped (values 5/53/3/4/2 - not cumulative; wrong table, sitrep N.84).
  * 2026-08-12/13/14 rows: the scraper wrote deaths=634/749/777 and recovered=2184/2214/2272.
    Neither is coherent (deaths cannot fall 2128 -> 634; recovered cannot jump 918 -> 2184
    and back to 1040). The 2184/2214/2272 track sits monotonically between the clean
    endpoints deaths(08-11)=2128 and deaths(08-15)=2325 -> the two columns are swapped.
    We reconstruct deaths from the 2184/2214/2272 track and treat recovered as missing on
    those three days. A sensitivity that DROPS 08-12..08-14 entirely is reported alongside.
"""

import csv
import json
import math
import datetime as dt

import numpy as np

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
DRC = f"{REPO}/data/processed/DRC_numerical_data_daily.csv"
DRC_META = f"{REPO}/data/processed/DRC_numerical_data_daily_metadata.json"
UGA_CASES = f"{REPO}/data/processed/uganda/numerical_data_uganda_cases.csv"
UGA_SNAP = f"{REPO}/data/processed/uganda/numerical_data_uganda_numerical_values.csv"
UGA_META = f"{REPO}/data/processed/uganda/numerical_data_uganda_metadata.json"

FORECAST_DATE = dt.date(2026, 8, 18)

GI_MEAN, GI_SD = 15.3, 9.3


def R_from_r(r, mean=GI_MEAN, sd=GI_SD):
    a = (mean / sd) ** 2
    b = mean / (sd ** 2)
    base = 1.0 + r / b
    return base ** a if base > 0 else float("nan")


def gi_pmf(kmax=60, mean=GI_MEAN, sd=GI_SD):
    from math import lgamma
    a = (mean / sd) ** 2
    b = mean / (sd ** 2)

    def cdf(x):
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
        tiny = 1e-300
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


# =========================================================== load + repair DRC
rows = list(csv.DictReader(open(DRC)))
meta = json.load(open(DRC_META))

ARTIFACT_ROWS = {dt.date(2026, 8, 6)}
# reconstructed deaths for the three swapped-column days (see docstring)
SWAP_DAYS = {dt.date(2026, 8, 12): 2184.0,
             dt.date(2026, 8, 13): 2214.0,
             dt.date(2026, 8, 14): 2272.0}


def num(x):
    x = (x or "").strip()
    return float(x) if x else None


cum = []   # (date, cases, deaths, recovered_or_None)
aux = []   # (date, susp_inflow, isolation, under_investigation)
raw_pairs = []
for r in rows:
    d = dt.date.fromisoformat(r["date"])
    c = num(r["national_cumulative_confirmed_cases"])
    de = num(r["national_cumulative_confirmed_deaths"])
    rec = num(r["national_cumulative_recovered_cases"])
    aux.append((d, num(r["national_cumulative_suspected_cases"]),
                num(r["national_suspected_cases_in_isolation"]),
                num(r["national_suspected_cases_under_investigation"])))
    if d in ARTIFACT_ROWS:
        continue
    if d in SWAP_DAYS:
        raw_pairs.append((d, de, rec))
        de, rec = SWAP_DAYS[d], None
    if c is None or de is None:
        continue
    cum.append((d, c, de, rec))
cum.sort()

print("=" * 84)
print("DATA REPAIR AUDIT")
print("  dropped as extraction artifact:", sorted(ARTIFACT_ROWS),
      "(metadata insp_gap_fallbacks -> sitrep N.84,",
      meta["insp_gap_fallbacks"][4]["post_url"], ")")
for d, de, rec in raw_pairs:
    print(f"  {d}: CSV deaths={de:.0f} recovered={rec:.0f}  ->  columns swapped; "
          f"deaths reconstructed = {SWAP_DAYS[d]:.0f}, recovered set missing")
print("  clean endpoints bracketing the swap: deaths 2026-08-11 = 2128 (github mirror), "
      "2026-08-15 = 2325 (INSP sitrep N.93)")
print("  N.93 provenance:", meta["insp_fallback"]["post_url"])

anchor_date, anchor_cases, anchor_deaths, _ = cum[-1]
anchor_rec = [r for d, c, e, r in cum if r is not None][-1]
anchor_rec_date = [d for d, c, e, r in cum if r is not None][-1]
print("=" * 84)
print("DRC anchor:", anchor_date, anchor_date.strftime("%A"),
      "| cum confirmed cases", int(anchor_cases),
      "| cum confirmed deaths", int(anchor_deaths),
      f"| recovered {int(anchor_rec)} (as of {anchor_rec_date})")
print("report days used:", len(cum), " first:", cum[0][0])
bad = [(cum[i][0], cum[i + 1][0]) for i in range(len(cum) - 1)
       if cum[i + 1][1] < cum[i][1] or cum[i + 1][2] < cum[i][2]]
print("non-monotone cumulative pairs:", bad if bad else "none")
print("=" * 84)

# ------------------------------------------- daily incidence, gaps spread out
start, end = cum[0][0], cum[-1][0]
ndays = (end - start).days + 1
days = [start + dt.timedelta(days=i) for i in range(ndays)]
daily_c = np.zeros(ndays)
daily_d = np.zeros(ndays)
for i in range(len(cum) - 1):
    d0, c0, e0, _ = cum[i]
    d1, c1, e1, _ = cum[i + 1]
    span = (d1 - d0).days
    for k in range(1, span + 1):
        j = (d0 + dt.timedelta(days=k) - start).days
        daily_c[j] = (c1 - c0) / span
        daily_d[j] = (e1 - e0) / span

have = {x[0] for x in cum}
print("\nmissing/imputed report days:", ", ".join(str(d) for d in days if d not in have))


def idx(d):
    return (d - start).days


# ---------------------------------------------------- de-spike 2026-07-22 batch
SPIKE = dt.date(2026, 7, 22)
si = idx(SPIKE)
base_c = float(np.mean(np.concatenate([daily_c[si - 4:si], daily_c[si + 1:si + 6]])))
base_d = float(np.mean(np.concatenate([daily_d[si - 4:si], daily_d[si + 1:si + 6]])))
exc_c, exc_d = daily_c[si] - base_c, daily_d[si] - base_d
print(f"\n2026-07-22 batch: reported {daily_c[si]:.0f} cases / {daily_d[si]:.0f} deaths; "
      f"local baseline {base_c:.1f} / {base_d:.1f} per day -> excess {exc_c:.0f} cases, {exc_d:.0f} deaths")
ds_c, ds_d = daily_c.copy(), daily_d.copy()
ds_c[si], ds_d[si] = base_c, base_d

# -------------------------------------------------------- weekly Sunday-ending
def week_end(d):
    return d + dt.timedelta(days=(6 - d.weekday()) % 7)


weeks = {}
for i, d in enumerate(days):
    w = weeks.setdefault(week_end(d), {"raw_c": 0., "raw_d": 0., "ds_c": 0., "ds_d": 0., "n": 0})
    w["raw_c"] += daily_c[i]; w["raw_d"] += daily_d[i]
    w["ds_c"] += ds_c[i]; w["ds_d"] += ds_d[i]; w["n"] += 1

print("\nweekly de-spiked incidence RATES per day (week-ending Sunday) and WoW rate ratio")
wk = sorted(weeks)
for j, we in enumerate(wk):
    w = weeks[we]
    prev = weeks[wk[j - 1]] if j else None
    rc, rd = w["ds_c"] / w["n"], w["ds_d"] / w["n"]
    if prev and prev["ds_c"] > 0:
        pc, pd_ = prev["ds_c"] / prev["n"], prev["ds_d"] / prev["n"]
        wc = rc / pc
        wd = rd / pd_ if pd_ > 0 else float("nan")
    else:
        wc = wd = float("nan")
    tag = "  <-- PARTIAL" if w["n"] < 7 else ""
    print(f"  wk end {we}  cases {rc:6.2f}/d  x{wc:5.3f}    deaths {rd:6.2f}/d  x{wd:5.3f}   n={w['n']}{tag}")

# --------------------------------------------------- trailing-window arithmetic
print("\n--- trailing-window growth, anchored at", anchor_date, "---")


def wrate(arr, d_end, n):
    i1 = idx(d_end)
    seg = arr[i1 - n + 1:i1 + 1]
    return seg.sum(), seg.sum() / n


for label, arr in (("cases", ds_c), ("deaths", ds_d)):
    print(f"\n  {label} (de-spiked)")
    for n in (4, 6, 7, 14, 21):
        tn, rn = wrate(arr, anchor_date, n)
        tp, rp = wrate(arr, anchor_date - dt.timedelta(days=n), n)
        ratio = rn / rp if rp > 0 else float("nan")
        r = math.log(ratio) / n if ratio > 0 else float("nan")
        print(f"    last {n:2d}d {tn:7.1f} ({rn:6.2f}/d)  vs prior {n:2d}d {tp:7.1f} ({rp:6.2f}/d)  "
              f"ratio {ratio:5.3f}  r={r:+.4f}/d  x{math.exp(r*7):5.3f}/wk  "
              f"{'doubling' if r>0 else 'halving'} {abs(math.log(2)/r) if r else float('inf'):5.1f}d  "
              f"R_WL={R_from_r(r):5.3f}  R_WL(GI14)={R_from_r(r, 14.0, 9.3):5.3f}")

print()
for label, arr in (("cases", ds_c), ("deaths", ds_d)):
    i1 = idx(anchor_date)
    for nn in (10, 14, 21, 28):
        y = np.log(np.maximum(arr[i1 - nn + 1:i1 + 1], 0.5))
        x = np.arange(nn)
        slope, inter = np.polyfit(x, y, 1)
        res = y - (slope * x + inter)
        se = math.sqrt((res ** 2).sum() / (nn - 2) / ((x - x.mean()) ** 2).sum())
        print(f"  log-linear {label:6s} last {nn:2d}d: r={slope:+.4f}/d (SE {se:.4f}, "
              f"95% CI {slope-1.96*se:+.4f}..{slope+1.96*se:+.4f})  x{math.exp(slope*7):5.3f}/wk  "
              f"R_WL={R_from_r(slope):5.3f}")

# ------------------------------------------------------------------- Cori Rt
w = gi_pmf()
rt_c = cori_rt(list(ds_c), days, 14, w)
rt_d = cori_rt(list(ds_d), days, 14, w)
print("\n--- Cori Rt (14-d window, de-spiked, Gamma(1,5) prior) ---")
for d in days:
    if d in rt_c and (d.weekday() == 6 or d == anchor_date):
        print(f"   {d}  Rt_cases {rt_c[d]:5.3f}   Rt_deaths {rt_d.get(d, float('nan')):5.3f}"
              + ("   <-- ANCHOR" if d == anchor_date else ""))


# ------------------------------------------------------ GGM deceleration param
def fit_ggm(daily, cumul, i_end, nlast=21):
    best = None
    for p in np.arange(0.01, 1.201, 0.005):
        nu = de_ = 0.0
        for i in range(i_end - nlast + 1, i_end + 1):
            nu += daily[i]
            de_ += cumul[i - 1] ** p
        if de_ <= 0:
            continue
        rr = nu / de_
        ll = 0.0
        for i in range(i_end - nlast + 1, i_end + 1):
            mu = rr * cumul[i - 1] ** p
            if mu > 0:
                ll += daily[i] * math.log(mu) - mu
        if best is None or ll > best[2]:
            best = (p, rr, ll)
    return best


cum_c = np.cumsum(ds_c) + cum[0][1] - ds_c[0]
cum_d = np.cumsum(ds_d) + cum[0][2] - ds_d[0]
ie = idx(anchor_date)
pc, pd_ = fit_ggm(ds_c, cum_c, ie, 21), fit_ggm(ds_d, cum_d, ie, 21)
print("\n--- GGM deceleration parameter p (last 21 de-spiked days, Poisson MLE) ---")
print(f"   cases : p = {pc[0]:.3f}  (r = {pc[1]:.4f})")
print(f"   deaths: p = {pd_[0]:.3f}  (r = {pd_[1]:.4f})")
print("   reference: West-Africa district-level EVD mean p = 0.59 (range 0.14-0.97); "
      "p=1 exponential, p~0 constant incidence")
print("   profile logL for cases at p = 0.0/0.2/0.4/0.6/0.8/1.0:")
for pp in (0.01, 0.2, 0.4, 0.6, 0.8, 1.0):
    nu = de_ = 0.0
    for i in range(ie - 20, ie + 1):
        nu += ds_c[i]; de_ += cum_c[i - 1] ** pp
    rr = nu / de_
    ll = sum(ds_c[i] * math.log(rr * cum_c[i - 1] ** pp) - rr * cum_c[i - 1] ** pp
             for i in range(ie - 20, ie + 1))
    print(f"      p={pp:.2f}  logL={ll:10.1f}")


# --------------------------------------------------------------- change point
def binseg(arr, d0, d1, min_seg=8):
    i0, i1 = idx(d0), idx(d1)
    y = np.log(np.maximum(arr[i0:i1 + 1], 0.5))
    x = np.arange(len(y))

    def rss(xx, yy):
        s, b = np.polyfit(xx, yy, 1)
        return float(((yy - (s * xx + b)) ** 2).sum()), s

    tot, _ = rss(x, y)
    best = None
    for k in range(min_seg, len(y) - min_seg):
        r1, s1 = rss(x[:k], y[:k])
        r2, s2 = rss(x[k:], y[k:])
        if best is None or r1 + r2 < best[1]:
            best = (k, r1 + r2, s1, s2)
    k, r12, s1, s2 = best
    n = len(y)
    F = ((tot - r12) / 2) / (r12 / (n - 4))
    return days[i0 + k], s1, s2, 100 * (1 - r12 / tot), F, n


def f_sf(F, d1, d2):
    """Upper tail of the F distribution via the regularised incomplete beta."""
    if not np.isfinite(F) or F <= 0:
        return 1.0
    x = d2 / (d2 + d1 * F)
    return betainc(d2 / 2.0, d1 / 2.0, x)


def betainc(a, b, x):
    from math import lgamma, exp, log
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lbeta = lgamma(a) + lgamma(b) - lgamma(a + b)
    front = exp(a * log(x) + b * log(1 - x) - lbeta)
    if x < (a + 1) / (a + b + 2):
        return front * _cf(a, b, x) / a
    return 1.0 - exp(b * log(1 - x) + a * log(x) - lbeta) * _cf(b, a, 1 - x) / b


def _cf(a, b, x, itmax=300, eps=1e-14):
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < tiny:
        d = tiny
    d = 1.0 / d
    h = d
    for m in range(1, itmax):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < eps:
            break
    return h


print("\n--- change point (binary segmentation on log de-spiked daily incidence) ---")
for w0 in ("2026-06-07", "2026-06-21", "2026-07-01", "2026-07-08"):
    d0 = dt.date.fromisoformat(w0)
    for label, arr in (("cases", ds_c), ("deaths", ds_d)):
        cp, s1, s2, red, F, n = binseg(arr, d0, anchor_date)
        p = f_sf(F, 2, n - 4)
        print(f"  window from {w0}  {label:6s}: split {cp}  r {s1:+.4f} -> {s2:+.4f}/d "
              f"(R {R_from_r(s1):.2f} -> {R_from_r(s2):.2f})  RSS red {red:4.0f}%  "
              f"F={F:6.2f} on 2,{n-4} df  p={p:.4f}")

print("\n  forced late splits (slope of the final segment)")
for label, arr in (("cases", ds_c), ("deaths", ds_d)):
    print(f"    {label}:")
    for sp in ("2026-07-22", "2026-07-26", "2026-07-30", "2026-08-02", "2026-08-05", "2026-08-08"):
        spd = dt.date.fromisoformat(sp)
        i0, i1 = idx(spd), idx(anchor_date)
        y = np.log(np.maximum(arr[i0:i1 + 1], 0.5))
        x = np.arange(len(y))
        s, b = np.polyfit(x, y, 1)
        print(f"      from {sp} -> r={s:+.4f}/d  x{math.exp(s*7):5.3f}/wk  "
              f"R_WL={R_from_r(s):5.3f}  (n={len(y)}d)")

# ----------------------------------- BLOCK ARITHMETIC (no imputation involved)
print("\n--- block arithmetic straight off the cumulative series (imputation-free) ---")
cmap = {d: (c, e) for d, c, e, _ in cum}


def block(d0, d1):
    c0, e0 = cmap[d0]
    c1, e1 = cmap[d1]
    n = (d1 - d0).days
    return c1 - c0, e1 - e0, n, (c1 - c0) / n, (e1 - e0) / n


BLOCKS = [("P0 06-25->07-12 pre-surge", dt.date(2026, 6, 25), dt.date(2026, 7, 12)),
          ("P1 07-12->07-26 July surge", dt.date(2026, 7, 12), dt.date(2026, 7, 26)),
          ("P2 07-26->08-04 late-July shoulder", dt.date(2026, 7, 26), dt.date(2026, 8, 4)),
          ("P3 08-04->08-08 gap-closing report", dt.date(2026, 8, 4), dt.date(2026, 8, 8)),
          ("P4 08-04->08-09 gap block + catch-up day", dt.date(2026, 8, 4), dt.date(2026, 8, 9)),
          ("P5 08-09->08-15 most recent 6 d", dt.date(2026, 8, 9), dt.date(2026, 8, 15)),
          ("P6 08-11->08-15 clean-endpoint 4 d", dt.date(2026, 8, 11), dt.date(2026, 8, 15)),
          ("P7 08-08->08-15 last full week", dt.date(2026, 8, 8), dt.date(2026, 8, 15))]
for name, a, b in BLOCKS:
    dc, dd, n, rc, rd = block(a, b)
    print(f"  {name:38s} {n:2d}d  cases {dc:5.0f} ({rc:6.2f}/d)   deaths {dd:5.0f} ({rd:6.2f}/d)")

print("\n  ratios against the late-July shoulder P2 (79.0 cases/d, 40.4 deaths/d):")
_, _, _, rc2, rd2 = block(dt.date(2026, 7, 26), dt.date(2026, 8, 4))
for name, a, b in BLOCKS[3:]:
    _, _, _, rc, rd = block(a, b)
    print(f"    {name:38s} cases x{rc/rc2:5.3f}   deaths x{rd/rd2:5.3f}")

# ------- sensitivity: drop the reconstructed 08-12..08-14 deaths entirely -----
print("\n--- SENSITIVITY: deaths using only clean endpoints (no reconstructed days) ---")
for a, b in ((dt.date(2026, 8, 4), dt.date(2026, 8, 11)),
             (dt.date(2026, 8, 11), dt.date(2026, 8, 15)),
             (dt.date(2026, 7, 28), dt.date(2026, 8, 4))):
    e0 = cmap[a][1] if a in cmap else None
    e1 = cmap[b][1] if b in cmap else None
    if e0 is None or e1 is None:
        continue
    n = (b - a).days
    print(f"    deaths {a} -> {b}: {e1-e0:5.0f} over {n}d = {(e1-e0)/n:6.2f}/d")
print("    (the 08-11 -> 08-15 rate is independent of the swapped-column reconstruction)")

# -------------------------------------------------- gap-closing report history
print("\n--- historical behaviour of the report that closes a reporting gap ---")
for i in range(1, len(cum)):
    d0, c0, e0, _ = cum[i - 1]
    d1, c1, e1, _ = cum[i]
    span = (d1 - d0).days
    if span > 1:
        j0 = max(0, idx(d0) - 10)
        prior = ds_c[j0:idx(d0) + 1].mean()
        rate = (c1 - c0) / span
        tag = "CATCH-UP" if rate > prior * 1.05 else ("DEFICIT" if rate < prior * 0.95 else "neutral")
        print(f"   gap closed {d1} covering {span}d: {rate:5.1f} cases/d vs preceding-10d mean "
              f"{prior:5.1f}/d -> {tag}")

# ----------------------------------------------------- confounders / covariates
print("\n--- confounders / leading indicators ---")
susp = [(d, s) for d, s, _, _ in aux if s is not None and d not in ARTIFACT_ROWS]
iso = [(d, s) for d, _, s, _ in aux if s is not None and d not in ARTIFACT_ROWS]
inv = [(d, _2) for d, _0, _1, _2 in aux if _2 is not None]


def logslope(series, d0, d1):
    pts = [(d, v) for d, v in series if d0 <= d <= d1 and v > 0]
    if len(pts) < 3:
        return None
    x = np.array([(d - d0).days for d, _ in pts], float)
    y = np.log(np.array([v for _, v in pts], float))
    s, b = np.polyfit(x, y, 1)
    return s, math.exp(s * 7), len(pts), float(np.mean([v for _, v in pts]))


for name, series in (("suspected-case inflow/day", susp),
                     ("suspects in isolation (occupancy)", iso),
                     ("suspects under investigation (backlog)", inv)):
    last = series[-1]
    print(f"\n  {name}: last = {last[1]:.0f} on {last[0]}   (n={len(series)} obs, "
          f"series ends {series[-1][0]})")
    for lab, d0, d1 in (("prior 21d ", dt.date(2026, 7, 8), dt.date(2026, 7, 28)),
                        ("recent 18d", dt.date(2026, 7, 29), anchor_date)):
        r = logslope(series, d0, d1)
        if r:
            print(f"      {lab} {d0}..{d1}: slope {r[0]:+.4f}/d  x{r[1]:5.3f}/wk  "
                  f"n={r[2]}  mean={r[3]:.0f}")
    tail = [v for d, v in series][-8:]
    print(f"      last 8 observations: {['%.0f' % v for v in tail]}")

print("\n  isolation occupancy day by day since 2026-07-25:")
for d, v in iso:
    if d >= dt.date(2026, 7, 25):
        print(f"      {d}  {v:.0f}")

# outcome ascertainment
unresolved = anchor_cases - anchor_rec - anchor_deaths
print(f"\n  outcome ascertainment @ {anchor_date}: cases {anchor_cases:.0f}, deaths {anchor_deaths:.0f}, "
      f"recovered {anchor_rec:.0f} -> unresolved {unresolved:.0f} ({100*unresolved/anchor_cases:.1f}%)")
print(f"      naive CFR {100*anchor_deaths/anchor_cases:.1f}%   "
      f"CFR among resolved {100*anchor_deaths/(anchor_deaths+anchor_rec):.1f}%")
rec_prev = [(d, r) for d, c, e, r in cum if r is not None][-2]
print(f"      recoveries {rec_prev[1]:.0f} ({rec_prev[0]}) -> {anchor_rec:.0f} ({anchor_rec_date}) = "
      f"{(anchor_rec-rec_prev[1])/((anchor_rec_date-rec_prev[0]).days):.1f}/day  vs deaths "
      f"{(anchor_deaths-cmap[rec_prev[0]][1])/((anchor_date-rec_prev[0]).days):.1f}/day")

# ------------------------------------------------------- Monte Carlo on ratios
rng = np.random.default_rng(20260818)
N = 200000
print("\n--- Monte Carlo on the current rate ratio (last 7 d vs prior 7 d, off cumulatives) ---")
c_0801, e_0801 = cmap[dt.date(2026, 8, 1)]
c_0808, e_0808 = cmap[dt.date(2026, 8, 8)]
c_0815, e_0815 = cmap[dt.date(2026, 8, 15)]
now_c, now_d = c_0815 - c_0808, e_0815 - e_0808
prev_c, prev_d = c_0808 - c_0801, e_0808 - e_0801
print(f"   cases : 08-08..08-15 = {now_c:.0f} ({now_c/7:.2f}/d) vs 08-01..08-08 = "
      f"{prev_c:.0f} ({prev_c/7:.2f}/d)  point ratio {now_c/prev_c:.3f}")
print(f"   deaths: 08-08..08-15 = {now_d:.0f} ({now_d/7:.2f}/d) vs 08-01..08-08 = "
      f"{prev_d:.0f} ({prev_d/7:.2f}/d)  point ratio {now_d/prev_d:.3f}")
print("   NOTE the denominator block contains the under-reported 08-05..08-08 stretch, so this")
print("   ratio OVERSTATES growth. The backfill-corrected variant reallocates the deficit.")

for label, now, prev in (("cases", now_c, prev_c), ("deaths", now_d, prev_d)):
    a = rng.poisson(now, N).astype(float)
    b = rng.poisson(prev, N).astype(float)
    # backfill correction: 0-40% of the recent block is late-registered older infection
    shift = rng.uniform(0.0, 0.40, N)
    moved = a * shift
    ratio = (a - moved) / (b + moved)
    q = np.quantile(ratio, [0.10, 0.5, 0.90])
    print(f"   {label} backfill-corrected: median {q[1]:.3f}  80% CI [{q[0]:.3f}, {q[2]:.3f}]  "
          f"P(<0.90)={np.mean(ratio<0.90):.2f} P(0.90-1.10)={np.mean((ratio>=0.90)&(ratio<1.10)):.2f} "
          f"P(1.10-1.25)={np.mean((ratio>=1.10)&(ratio<1.25)):.2f} P(>=1.25)={np.mean(ratio>=1.25):.2f}")

# a cleaner 2-week comparison that straddles the under-reported block symmetrically
c_0725, e_0725 = cmap[dt.date(2026, 7, 25)]
print("\n   14-day blocks straddling the bad stretch (de-spiked cases):")
for lab, arr in (("cases", ds_c), ("deaths", ds_d)):
    tn, rn = wrate(arr, anchor_date, 14)
    tp, rp = wrate(arr, anchor_date - dt.timedelta(days=14), 14)
    print(f"      {lab:6s} last14 {rn:6.2f}/d  prior14 {rp:6.2f}/d  ratio {rn/rp:5.3f}  "
          f"x{math.exp(math.log(rn/rp)/14*7):5.3f}/wk  R_WL={R_from_r(math.log(rn/rp)/14):5.3f}")

# ------------------------------------- weekly log-growth volatility (calibration)
g_c, g_d = [], []
for j in range(1, len(wk)):
    a, b = weeks[wk[j]], weeks[wk[j - 1]]
    if b["ds_c"] > 0 and a["ds_c"] > 0:
        g_c.append(math.log((a["ds_c"] / a["n"]) / (b["ds_c"] / b["n"])))
    if b["ds_d"] > 0 and a["ds_d"] > 0:
        g_d.append(math.log((a["ds_d"] / a["n"]) / (b["ds_d"] / b["n"])))
g_c, g_d = np.array(g_c[2:]), np.array(g_d[2:])
print("\n--- weekly log-growth volatility (calibration input) ---")
for lab, g in (("cases", g_c), ("deaths", g_d)):
    dg = np.diff(g)
    ac = float(np.corrcoef(g[:-1], g[1:])[0, 1]) if len(g) > 3 else float("nan")
    print(f"   {lab:6s} n={len(g)}  mean g={g.mean():+.4f}  SD(g)={g.std(ddof=1):.4f}  "
          f"SD(innovations)={dg.std(ddof=1)/math.sqrt(2):.4f}  lag-1 autocorr={ac:+.3f}")

# ============================================================ Uganda
print("\n" + "=" * 84)
print("UGANDA")
print("=" * 84)
ug = list(csv.DictReader(open(UGA_CASES)))
ug_meta = json.load(open(UGA_META))
ug_dates = [dt.date.fromisoformat(r["date"]) for r in ug]
ug_new = [int(r["new_confirmed_cases"]) for r in ug]
ug_cum = [int(r["cumulative_confirmed_cases"]) for r in ug]
ug_anchor = ug_dates[-1]
print(f"  series {ug_dates[0]} .. {ug_anchor}  ({len(ug)} rows)  cumulative confirmed = {ug_cum[-1]}")
snap = list(csv.DictReader(open(UGA_SNAP)))[-1]
print(f"  snapshot {snap['date']}: deaths {snap['cumulative_deaths']}, recoveries {snap['recoveries']}, "
      f"current_admissions {snap['current_admissions']}, active_contacts {snap['active_contacts_under_follow_up']}, "
      f"imported {snap['imported_cases']}, local {snap['local_cases']}, "
      f"contacts_completed {snap['contacts_completed_21_day_follow_up']}/{snap['contacts_listed_all_time']}, "
      f"tested {snap['total_persons_tested']}, screened {snap['travellers_screened']}")
print(f"  dashboard metadata: as_of {ug_meta['dashboard_as_of_date']}, "
      f"'{ug_meta['dashboard_updated_relative']}'")
last_case = max(d for d, n in zip(ug_dates, ug_new) if n > 0)
zero_days = (ug_anchor - last_case).days
print(f"  last day with a new confirmed case: {last_case}  ({ug_new[ug_dates.index(last_case)]} case)")
print(f"  observed zero days to anchor: {zero_days};  days last case -> forecast_date: "
      f"{(FORECAST_DATE - last_case).days}")
print(f"  21-d threshold {last_case + dt.timedelta(days=21)};  "
      f"42-d WHO end-of-outbreak threshold {last_case + dt.timedelta(days=42)} "
      f"(crossed {(FORECAST_DATE - (last_case + dt.timedelta(days=42))).days} d before forecast_date)")
print(f"  dashboard staleness: {(FORECAST_DATE - ug_anchor).days} d blind gap anchor -> forecast_date")

lam = 0.5 / zero_days          # Jeffreys posterior, 0 events in zero_days
print(f"\n  importation/renewal hazard, Jeffreys posterior (0 events in {zero_days} observed zero days): "
      f"lambda = {lam:.5f}/day")
HZ = [dt.date(2026, 8, 23), dt.date(2026, 8, 30), dt.date(2026, 9, 6), dt.date(2026, 9, 13)]
for i, h in enumerate(HZ, 1):
    dff = (h - FORECAST_DATE).days
    dfa = (h - ug_anchor).days
    print(f"    +{i} {h}: P(>=1 case) from forecast_date ({dff:2d}d) = {1-math.exp(-lam*dff):.3f}   "
          f"from anchor ({dfa:2d}d, includes blind gap) = {1-math.exp(-lam*dfa):.3f}")
print(f"  front-loaded importation: 15 imported over the {(ug_dates[-1]-ug_dates[0]).days}-day series "
      f"= {15/((ug_dates[-1]-ug_dates[0]).days):.3f}/day, but none since {last_case}")

# ------------------------------------------------------------------- horizons
print("\n" + "=" * 84)
print("HORIZONS")
print("=" * 84)
print(f"  forecast_date {FORECAST_DATE} ({FORECAST_DATE.strftime('%A')})")
print(f"  week-ending weekday in data: Sunday (latest DRC dates "
      f"{days[-3]}={days[-3].strftime('%a')}, {days[-1]}={days[-1].strftime('%a')})")
for i, h in enumerate(HZ, 1):
    print(f"   +{i}  {h} {h.strftime('%A')}   days_from_anchor DRC({anchor_date})="
          f"{(h-anchor_date).days:2d}   Uganda({ug_anchor})={(h-ug_anchor).days:2d}")
