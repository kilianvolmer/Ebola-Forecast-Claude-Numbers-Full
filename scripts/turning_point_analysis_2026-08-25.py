#!/usr/bin/env python3
"""
Turning-point / regime-change evidence build for the 2026 Bundibugyo EVD outbreak.

forecast_date = 2026-08-25
Inputs (repository only, no web figures):
  data/processed/DRC_numerical_data_daily.csv
  data/processed/DRC_numerical_data_daily_metadata.json
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
  data/processed/uganda/numerical_data_uganda_metadata.json
  data/processed/outdated_INSP_reports.csv

Methods (all imported parameters cited in reasoning/2026-08-25_turning-point-forecast-full.md):
  - gamma generation interval mean 15.3 d, SD 9.3 d  (WHO Ebola Response Team, NEJM 2014)
  - R from r:  R = (1 + r/b)^a                        (Wallinga & Lipsitch, Proc R Soc B 2007)
  - instantaneous Rt renewal equation, 14-d window    (Cori et al., AJE 2013 / EpiEstim)
  - generalized growth model C'(t) = r C(t)^p         (Viboud, Simonsen & Chowell, Epidemics 2016)
  - binary-segmentation change point + F test         (Eales et al.)
  - P(R>1) trend bands                                (CDC MMWR 2024;73(46))
"""

import csv, json, math, os, sys
from datetime import date, timedelta
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
FORECAST_DATE = date(2026, 8, 25)

# ----------------------------------------------------------------------------
# Generation-interval / R conversion constants
# ----------------------------------------------------------------------------
GI_MEAN, GI_SD = 15.3, 9.3                     # WHO Ebola Response Team, NEJM 2014
GI_A = (GI_MEAN / GI_SD) ** 2                  # gamma shape
GI_B = GI_MEAN / (GI_SD ** 2)                  # gamma rate (per day)


def R_wl(r):
    """Wallinga-Lipsitch R for a gamma generation interval."""
    x = 1.0 + r / GI_B
    if x <= 0:
        return float("nan")
    return x ** GI_A


def R_gi14(r):
    """Task's simple ~14-day-generation-time Rt proxy: R = exp(r * 14)."""
    return math.exp(r * 14.0)


def d(s):
    y, m, dd = s.split("-")
    return date(int(y), int(m), int(dd))


def rule(t):
    print("\n" + "=" * 78)
    print(t)
    print("=" * 78)


# ============================================================================
# 1. LOAD + REPAIR THE DRC SERIES
# ============================================================================
rule("1. DRC DATA REPAIR AUDIT  (data/processed/DRC_numerical_data_daily.csv)")

raw_rows = []
with open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")) as f:
    for row in csv.DictReader(f):
        raw_rows.append(row)


def num(v):
    v = (v or "").strip()
    if v == "":
        return None
    return float(v)


# raw as reported, by the CSV's own column labels
raw = {}
for row in raw_rows:
    dt = d(row["date"])
    raw[dt] = dict(
        cases=num(row["national_cumulative_confirmed_cases"]),
        deaths=num(row["national_cumulative_confirmed_deaths"]),
        recov=num(row["national_cumulative_recovered_cases"]),
        susp=num(row["national_cumulative_suspected_cases"]),
        suspd=num(row["national_cumulative_suspected_deaths"]),
        iso=num(row["national_suspected_cases_in_isolation"]),
        inv=num(row["national_suspected_cases_under_investigation"]),
    )

dates = sorted(raw)
print(f"rows: {len(dates)}   span {dates[0]} -> {dates[-1]}")

# --- repair 1: 2026-08-06 is a documented extraction artifact ----------------
DROP = {date(2026, 8, 6)}
print("\n[R1] drop 2026-08-06 entirely:", raw[date(2026, 8, 6)])
print("     (cases 5 / deaths 53 while the cumulative series stood at 3973/1801 on 08-04;")
print("      metadata insp_gap_fallbacks records sitrep N84 with a changed PDF filename")
print("      convention -> the scraper read the wrong table.)")

# --- repair 2: constrained re-assignment by monotone bracketing --------------
# The insp.cd fallback scraper reports only the grid tiles it recognises and its
# label->value mapping is unstable (metadata `grid_indicators_found` is always
# ["...confirmed_cases", "...recovered_cases"] regardless of what the tiles hold).
# Each stray value is assigned to the unique cumulative series into which it fits
# strictly between the nearest reliable observations on either side.

reliable_cases = {}   # dt -> value
reliable_deaths = {}
reliable_recov = {}

# start from values that are already coherent, then fix the flagged days
FLAGGED = [date(2026, 8, 12), date(2026, 8, 13), date(2026, 8, 14),
           date(2026, 8, 16), date(2026, 8, 18), date(2026, 8, 21), date(2026, 8, 22)]

for dt in dates:
    if dt in DROP:
        continue
    v = raw[dt]
    if dt not in FLAGGED:
        if v["cases"] is not None:
            reliable_cases[dt] = v["cases"]
        if v["deaths"] is not None:
            reliable_deaths[dt] = v["deaths"]
        if v["recov"] is not None:
            reliable_recov[dt] = v["recov"]


def bracket(store, dt):
    """(lower reliable value before dt, upper reliable value after dt)."""
    lo = max([v for k, v in store.items() if k < dt], default=None)
    ups = [v for k, v in store.items() if k > dt]
    hi = min(ups) if ups else None
    return lo, hi


print("\n[R2] constrained re-assignment of fallback-scraped tiles "
      "(unique monotone bracket, resolved iteratively):")
print("     The insp.cd fallback scraper always records grid_indicators_found as")
print("     [confirmed_cases, recovered_cases] regardless of which tiles it actually")
print("     read (metadata insp_gap_fallbacks), so the labels carry no information.")

STORES = (("cases", reliable_cases), ("deaths", reliable_deaths), ("recov", reliable_recov))
pending = {dt: [x for x in (raw[dt]["cases"], raw[dt]["deaths"], raw[dt]["recov"])
                if x is not None] for dt in FLAGGED}
resolved = {dt: {} for dt in FLAGGED}
for _round in range(6):
    progress = False
    for dt in FLAGGED:
        for val in list(pending[dt]):
            fits = []
            for name, store in STORES:
                if name in resolved[dt].values():
                    continue
                lo, hi = bracket(store, dt)
                if (lo is None or val > lo) and (hi is None or val < hi):
                    fits.append(name)
            if len(fits) == 1:
                resolved[dt][val] = fits[0]
                dict(STORES)[fits[0]][dt] = val
                pending[dt].remove(val)
                progress = True
            elif len(fits) == 0:
                resolved[dt][val] = None
                pending[dt].remove(val)
                progress = True
    if not progress:
        break

for dt in FLAGGED:
    vals = [x for x in (raw[dt]["cases"], raw[dt]["deaths"], raw[dt]["recov"])
            if x is not None]
    print(f"   {dt}: tiles {[f'{v:.0f}' for v in vals]}")
    for val in vals:
        tgt = resolved[dt].get(val, "UNRESOLVED")
        print(f"        {val:>8.0f} -> {tgt if tgt else 'fits NO cumulative series'}")
    if pending[dt]:
        print(f"        !! still ambiguous: {pending[dt]}")

# apply the forced assignments explicitly (each is unique above)
FORCED = {
    date(2026, 8, 12): dict(cases=4665.0, deaths=2184.0),   # 634 fits nothing
    date(2026, 8, 13): dict(cases=4727.0, deaths=2214.0),   # 749 fits nothing
    date(2026, 8, 14): dict(cases=4843.0, deaths=2272.0),   # 777 fits nothing
    date(2026, 8, 16): dict(cases=5021.0, recov=1061.0),
    date(2026, 8, 18): dict(cases=5208.0, deaths=2476.0),
    date(2026, 8, 21): dict(cases=5458.0, deaths=2606.0),
    date(2026, 8, 22): dict(deaths=2642.0, recov=1200.0),
}
for dt, kv in FORCED.items():
    if "cases" in kv:
        reliable_cases[dt] = kv["cases"]
    if "deaths" in kv:
        reliable_deaths[dt] = kv["deaths"]
    if "recov" in kv:
        reliable_recov[dt] = kv["recov"]

print("\n     unexplained residual values 634 / 749 / 777 on 08-12..08-14:")
print("     they fit NO cumulative series; they are consistent in level and shape")
print("     with `suspected cases in isolation` (570 on 08-11 -> 730 on 08-15),")
print("     which is NOT monotone, so the match is a hypothesis, not forced.")

# monotonicity check
for name, store in (("cases", reliable_cases), ("deaths", reliable_deaths),
                    ("recovered", reliable_recov)):
    ks = sorted(store)
    bad = [(ks[i], store[ks[i]], ks[i + 1], store[ks[i + 1]])
           for i in range(len(ks) - 1) if store[ks[i + 1]] < store[ks[i]]]
    print(f"     monotone check {name:<10}: "
          f"{'OK' if not bad else 'NON-MONOTONE ' + str(bad)}   "
          f"(n={len(ks)}, last {ks[-1]} = {store[ks[-1]]:.0f})")

ANCHOR_CASES_DT = max(reliable_cases)
ANCHOR_DEATHS_DT = max(reliable_deaths)
print(f"\n     DRC cases  anchor : {ANCHOR_CASES_DT}  = {reliable_cases[ANCHOR_CASES_DT]:.0f}")
print(f"     DRC deaths anchor : {ANCHOR_DEATHS_DT}  = {reliable_deaths[ANCHOR_DEATHS_DT]:.0f}")


# ============================================================================
# 2. DAILY INCIDENCE (gap increments spread evenly), DE-SPIKING
# ============================================================================
rule("2. DAILY INCIDENCE RECONSTRUCTION AND DE-SPIKING")


def daily_from_cum(store):
    ks = sorted(store)
    inc = {}
    for i in range(1, len(ks)):
        span = (ks[i] - ks[i - 1]).days
        per = (store[ks[i]] - store[ks[i - 1]]) / span
        for j in range(span):
            inc[ks[i - 1] + timedelta(days=j + 1)] = per
    return inc


inc_cases = daily_from_cum(reliable_cases)
inc_deaths = daily_from_cum(reliable_deaths)
inc_recov = daily_from_cum(reliable_recov)

print(f"case incidence days   : {min(inc_cases)} -> {max(inc_cases)}  (n={len(inc_cases)})")
print(f"death incidence days  : {min(inc_deaths)} -> {max(inc_deaths)}  (n={len(inc_deaths)})")

missing_report_days = [dt for dt in
                       [dates[0] + timedelta(days=i) for i in range((dates[-1] - dates[0]).days + 1)]
                       if dt not in reliable_cases and dt not in reliable_deaths]
print("days with no usable case OR death report:",
      ", ".join(str(x) for x in missing_report_days))


def despike(inc, spike_dt, win=5):
    """Replace a single batch-dump day by the SYMMETRIC local baseline (mean of the
    `win` days before and the `win` days after). A purely backward baseline biases
    the excess upward in a growing epidemic."""
    before = [inc[spike_dt - timedelta(days=i)] for i in range(1, win + 1)
              if (spike_dt - timedelta(days=i)) in inc]
    after = [inc[spike_dt + timedelta(days=i)] for i in range(1, win + 1)
             if (spike_dt + timedelta(days=i)) in inc]
    base = 0.5 * (np.mean(before) + np.mean(after))
    excess = inc[spike_dt] - base
    out = dict(inc)
    out[spike_dt] = base
    return out, excess, base


SPIKE = date(2026, 7, 22)
ds_cases, exc_c, base_c = despike(inc_cases, SPIKE)
ds_deaths, exc_d, base_d = despike(inc_deaths, SPIKE)
print(f"\n2026-07-22 batch dump: cases  {inc_cases[SPIKE]:.0f} vs 10-day baseline "
      f"{base_c:.1f} -> excess {exc_c:.0f}")
print(f"                       deaths {inc_deaths[SPIKE]:.0f} vs 10-day baseline "
      f"{base_d:.1f} -> excess {exc_d:.0f}")

print("\nlast 20 de-spiked daily values")
print(f"{'date':<12}{'cases/d':>10}{'deaths/d':>10}")
for dt in sorted(ds_cases)[-20:]:
    dv = ds_deaths.get(dt)
    print(f"{str(dt):<12}{ds_cases[dt]:>10.1f}{(dv if dv is not None else float('nan')):>10.1f}")


# ============================================================================
# 3. WEEKLY (Sunday week-ending) RATES
# ============================================================================
rule("3. WEEKLY RATES, WEEK-ENDING SUNDAY  (verified against the data cadence)")

# verify Sunday convention: the newest data date and the prior forecast horizons
print(f"forecast_date {FORECAST_DATE} is a {FORECAST_DATE.strftime('%A')}")
print("prior forecast set used Sunday week-endings (2026-08-23 / 08-30 / 09-06 / 09-13);"
      " 2026-08-23 is a", date(2026, 8, 23).strftime("%A"))


def week_end(dt):
    """Sunday on/after dt."""
    return dt + timedelta(days=(6 - dt.weekday()) % 7)


def weekly_rates(inc, upto):
    """(week-ending Sunday, mean per-day rate, n observed days) for each week."""
    out = []
    ks = sorted(inc)
    first_we = week_end(ks[0])
    we = first_we
    while we <= week_end(upto):
        days = [we - timedelta(days=i) for i in range(7)]
        vals = [inc[x] for x in days if x in inc]
        if vals:
            out.append((we, float(np.mean(vals)), len(vals)))
        we += timedelta(days=7)
    return out


wk_c = weekly_rates(ds_cases, max(ds_cases))
wk_d = weekly_rates(ds_deaths, max(ds_deaths))

def print_weekly(label, wk):
    print(f"\nDE-SPIKED WEEKLY RATE, {label} (per day)")
    print(f"{'wk end':<12}{'obs d':>6}{'rate/d':>10}{'WoW':>9}{'r/d':>10}{'R_WL':>8}{'R_gi14':>8}")
    for i, (we, r_, n) in enumerate(wk):
        if i == 0 or wk[i - 1][1] <= 0 or r_ <= 0:
            print(f"{str(we):<12}{n:>6}{r_:>10.2f}")
            continue
        wow = r_ / wk[i - 1][1]
        rr = math.log(wow) / 7
        print(f"{str(we):<12}{n:>6}{r_:>10.2f}{wow:>9.3f}{rr:>10.4f}"
              f"{R_wl(rr):>8.2f}{R_gi14(rr):>8.2f}")


print_weekly("CASES", wk_c)
print_weekly("DEATHS", wk_d)


# ============================================================================
# 4. BLOCK ARITHMETIC ON CUMULATIVE ENDPOINTS ONLY (imputation-free)
# ============================================================================
rule("4. IMPUTATION-FREE BLOCK ARITHMETIC (cumulative endpoints only)")


def block(store, a, b):
    """mean per-day rate over increments in (a, b]; both endpoints must be reliable."""
    n = (b - a).days
    return (store[b] - store[a]) / n, n, (a + timedelta(days=n / 2 if n % 2 == 0 else (n - 1) / 2))


def compare(store, a1, b1, a2, b2, label):
    r1, n1, _ = block(store, a1, b1)
    r2, n2, _ = block(store, a2, b2)
    m1 = a1 + timedelta(days=(n1 + 1) / 2)
    m2 = a2 + timedelta(days=(n2 + 1) / 2)
    sep = (m2 - m1).days
    ratio = r2 / r1
    r_ = math.log(ratio) / sep
    print(f"{label}")
    print(f"   block A {a1}->{b1} ({n1:>2}d): {r1:7.2f}/d   "
          f"block B {a2}->{b2} ({n2:>2}d): {r2:7.2f}/d")
    print(f"   ratio {ratio:6.3f}  midpoint separation {sep}d  r = {r_:+.5f}/d  "
          f"x{math.exp(r_*7):.3f}/wk  R_WL {R_wl(r_):.3f}  R_gi14 {R_gi14(r_):.3f}"
          + (f"  doubling {math.log(2)/r_:.0f}d" if r_ > 0 else
             (f"  halving {math.log(2)/-r_:.0f}d" if r_ < 0 else "")))
    return dict(rate_A=r1, rate_B=r2, ratio=ratio, r=r_, wk=math.exp(r_ * 7),
                R=R_wl(r_), sep=sep)


D = date
print("\n--- (a) ARTIFACT-IMMUNE: straddle the whole 08-05..08-09 deficit/catch-up stretch")
imm_c = compare(reliable_cases, D(2026, 7, 26), D(2026, 8, 4), D(2026, 8, 9), ANCHOR_CASES_DT,
                "CASES  late-July shoulder vs the entire post-artifact stretch")
imm_d = compare(reliable_deaths, D(2026, 7, 26), D(2026, 8, 4), D(2026, 8, 9), ANCHOR_DEATHS_DT,
                "DEATHS late-July shoulder vs the entire post-artifact stretch")

print("\n--- (b) TERMINAL WEEK vs PRIOR WEEK, both entirely after the artifact stretch")
term_c = compare(reliable_cases, D(2026, 8, 9), D(2026, 8, 15), D(2026, 8, 15), D(2026, 8, 21),
                 "CASES  08-10..08-15 vs 08-16..08-21 (6d vs 6d, no imputed day)")
term_d = compare(reliable_deaths, D(2026, 8, 9), D(2026, 8, 15), D(2026, 8, 15), D(2026, 8, 22),
                 "DEATHS 08-10..08-15 vs 08-16..08-22 (6d vs 7d, no imputed day)")

print("\n--- (c) ROBUSTNESS: alternative clean splits of the same fortnight")
alt1 = compare(reliable_cases, D(2026, 8, 11), D(2026, 8, 16), D(2026, 8, 16), D(2026, 8, 21),
               "CASES  08-12..08-16 vs 08-17..08-21 (5d vs 5d)")
alt2 = compare(reliable_cases, D(2026, 8, 15), D(2026, 8, 18), D(2026, 8, 18), D(2026, 8, 21),
               "CASES  08-16..08-18 vs 08-19..08-21 (3d vs 3d)")
alt3 = compare(reliable_deaths, D(2026, 8, 11), D(2026, 8, 17), D(2026, 8, 17), D(2026, 8, 22),
               "DEATHS 08-12..08-17 vs 08-18..08-22 (6d vs 5d)")
alt4 = compare(reliable_deaths, D(2026, 8, 15), D(2026, 8, 19), D(2026, 8, 19), D(2026, 8, 22),
               "DEATHS 08-16..08-19 vs 08-20..08-22 (4d vs 3d)")

print("\n--- (c2) RECONSTRUCTION-FREE: endpoints that the GitHub mirror itself carries")
print("    (metadata github.files[*].latest_date = 2026-08-20 with latest_value")
print("     5375 cases / 2557 deaths / 1167 recovered, matching the CSV row exactly;")
print("     rows 08-15/08-17/08-19/08-20 each carry 4 coherent indicators incl. isolation,")
print("     the mirror signature, and need NO re-assignment at all.)")
mir_c = compare(reliable_cases, D(2026, 8, 9), D(2026, 8, 15), D(2026, 8, 15), D(2026, 8, 20),
                "CASES  08-10..08-15 vs 08-16..08-20 (mirror endpoints only)")
mir_d = compare(reliable_deaths, D(2026, 8, 9), D(2026, 8, 15), D(2026, 8, 15), D(2026, 8, 20),
                "DEATHS 08-10..08-15 vs 08-16..08-20 (mirror endpoints only)")

print("\n--- (d) LONGER CONTEXT: successive non-overlapping 7-day blocks (cumulative endpoints)")
seq = [D(2026, 7, 21), D(2026, 7, 28) if D(2026, 7, 28) in reliable_cases else None]
anchors_c = [D(2026, 7, 12), D(2026, 7, 19), D(2026, 7, 26), D(2026, 8, 2),
             D(2026, 8, 9), D(2026, 8, 15), D(2026, 8, 21)]
print("CASES  (raw, includes the 07-22 batch dump inside the 07-19->07-26 block)")
prev = None
for i in range(1, len(anchors_c)):
    a, b = anchors_c[i - 1], anchors_c[i]
    if a in reliable_cases and b in reliable_cases:
        r_, n, _ = block(reliable_cases, a, b)
        rat = f"x{r_/prev:.3f}" if prev else ""
        print(f"   {a} -> {b} ({n}d): {r_:7.2f}/d   {rat}")
        prev = r_
anchors_d = [D(2026, 7, 12), D(2026, 7, 19), D(2026, 7, 26), D(2026, 8, 2),
             D(2026, 8, 9), D(2026, 8, 15), D(2026, 8, 22)]
print("DEATHS (raw)")
prev = None
for i in range(1, len(anchors_d)):
    a, b = anchors_d[i - 1], anchors_d[i]
    if a in reliable_deaths and b in reliable_deaths:
        r_, n, _ = block(reliable_deaths, a, b)
        rat = f"x{r_/prev:.3f}" if prev else ""
        print(f"   {a} -> {b} ({n}d): {r_:7.2f}/d   {rat}")
        prev = r_


# ============================================================================
# 5. LOG-LINEAR FITS AND CHANGE POINTS ON DE-SPIKED DAILY INCIDENCE
# ============================================================================
rule("5. LOG-LINEAR GROWTH FITS AND CHANGE-POINT SEARCH")

CONTAM = {D(2026, 8, 5), D(2026, 8, 6), D(2026, 8, 7), D(2026, 8, 8), D(2026, 8, 9)}


def loglin(inc, days):
    xs, ys = [], []
    for i, dt in enumerate(days):
        v = inc.get(dt)
        if v is None or v <= 0:
            continue
        xs.append((dt - days[0]).days)
        ys.append(math.log(v))
    if len(xs) < 4:
        return None
    x = np.array(xs, float); y = np.array(ys, float)
    n = len(x)
    sxx = ((x - x.mean()) ** 2).sum()
    r_ = ((x - x.mean()) * (y - y.mean())).sum() / sxx
    a0 = y.mean() - r_ * x.mean()
    resid = y - (a0 + r_ * x)
    s2 = (resid ** 2).sum() / (n - 2)
    se = math.sqrt(s2 / sxx)
    return dict(r=r_, se=se, n=n, lo=r_ - 1.96 * se, hi=r_ + 1.96 * se)


def window(inc, end, k, drop_contam=False):
    days = [end - timedelta(days=i) for i in range(k - 1, -1, -1)]
    if drop_contam:
        days = [x for x in days if x not in CONTAM]
    return days


for name, inc, anch in (("CASES", ds_cases, ANCHOR_CASES_DT),
                        ("DEATHS", ds_deaths, ANCHOR_DEATHS_DT)):
    print(f"\n{name}: log-linear r on de-spiked daily incidence, ending {anch}")
    print(f"{'window':<28}{'n':>4}{'r/d':>11}{'95% CI':>24}{'x/wk':>9}{'R_WL':>8}{'R_gi14':>8}")
    for k, dc in ((10, False), (14, False), (14, True), (21, False), (21, True),
                  (28, False), (28, True), (35, True)):
        days = window(inc, anch, k, dc)
        fit = loglin(inc, days)
        if not fit:
            continue
        lab = "last %dd%s" % (k, " (excl 08-05..09)" if dc else "")
        ci = "[%+.4f, %+.4f]" % (fit["lo"], fit["hi"])
        print("%-28s%4d%+11.5f%24s%9.3f%8.2f%8.2f"
              % (lab, fit["n"], fit["r"], ci, math.exp(fit["r"] * 7),
                 R_wl(fit["r"]), R_gi14(fit["r"])))


def Fp(F, df1, df2):
    """Upper tail of the F distribution via the regularised incomplete beta."""
    from scipy.stats import f as fdist
    return float(fdist.sf(F, df1, df2))


def changepoint(inc, start, end, minseg=8, drop_contam=True):
    days = [start + timedelta(days=i) for i in range((end - start).days + 1)]
    if drop_contam:
        days = [x for x in days if x not in CONTAM]
    days = [x for x in days if inc.get(x, 0) > 0]
    if len(days) < 2 * minseg + 2:
        return None
    x = np.array([(t - days[0]).days for t in days], float)
    y = np.array([math.log(inc[t]) for t in days], float)

    def rss(xi, yi):
        if len(xi) < 3:
            return np.inf, np.nan
        sxx = ((xi - xi.mean()) ** 2).sum()
        b = ((xi - xi.mean()) * (yi - yi.mean())).sum() / sxx
        a = yi.mean() - b * xi.mean()
        return float(((yi - (a + b * xi)) ** 2).sum()), float(b)

    r0, b0 = rss(x, y)
    best = None
    for i in range(minseg, len(days) - minseg):
        rA, bA = rss(x[:i], y[:i])
        rB, bB = rss(x[i:], y[i:])
        tot = rA + rB
        if best is None or tot < best[0]:
            best = (tot, days[i], bA, bB)
    tot, cp, bA, bB = best
    df1, df2 = 2, len(days) - 4
    F = ((r0 - tot) / df1) / (tot / df2)
    return dict(cp=cp, rA=bA, rB=bB, red=1 - tot / r0, F=F, df=(df1, df2),
                p=Fp(F, df1, df2), n=len(days))


print("\nCHANGE POINTS (binary segmentation on log de-spiked daily incidence, "
      "min segment 8d, contaminated days 08-05..08-09 removed)")
for name, inc, anch in (("CASES", ds_cases, ANCHOR_CASES_DT),
                        ("DEATHS", ds_deaths, ANCHOR_DEATHS_DT)):
    print(f"\n{name}")
    print(f"{'from':<12}{'change point':<14}{'r before':>11}{'r after':>11}"
          f"{'R bef':>7}{'R aft':>7}{'RSSred':>9}{'F':>8}{'p':>9}")
    for s in (D(2026, 6, 21), D(2026, 7, 1), D(2026, 7, 8), D(2026, 7, 15), D(2026, 7, 20)):
        cp = changepoint(inc, s, anch)
        if not cp:
            continue
        print(f"{str(s):<12}{str(cp['cp']):<14}{cp['rA']:>+11.4f}{cp['rB']:>+11.4f}"
              f"{R_wl(cp['rA']):>7.2f}{R_wl(cp['rB']):>7.2f}"
              f"{cp['red']*100:>8.0f}%{cp['F']:>8.2f}{cp['p']:>9.4f}")


# ============================================================================
# 6. CORI Rt (renewal equation), GGM DECELERATION p
# ============================================================================
rule("6. CORI Rt AND GENERALIZED-GROWTH DECELERATION PARAMETER p")

# discretised gamma generation-interval pmf
maxg = 45
gpmf = []
from scipy.stats import gamma as gam
for s in range(1, maxg + 1):
    gpmf.append(gam.cdf(s, GI_A, scale=1 / GI_B) - gam.cdf(s - 1, GI_A, scale=1 / GI_B))
gpmf = np.array(gpmf); gpmf /= gpmf.sum()


def cori(inc, tau=14, a_prior=1.0, b_prior=5.0):
    ks = sorted(inc)
    idx = {k: i for i, k in enumerate(ks)}
    I = np.array([inc[k] for k in ks])
    out = {}
    for t in range(len(ks)):
        lam = 0.0
        for s in range(1, min(maxg, t) + 1):
            lam += I[t - s] * gpmf[s - 1]
        if t < tau:
            continue
        num_ = I[t - tau + 1: t + 1].sum()
        den = 0.0
        for u in range(t - tau + 1, t + 1):
            l = 0.0
            for s in range(1, min(maxg, u) + 1):
                l += I[u - s] * gpmf[s - 1]
            den += l
        if den <= 0:
            continue
        shape = a_prior + num_
        scale = 1.0 / (1.0 / b_prior + den)
        out[ks[t]] = shape * scale
    return out


rt_c = cori(ds_cases)
rt_d = cori(ds_deaths)
print("Cori Rt (14-day sliding window, gamma GI 15.3/9.3, Gamma(1,5) prior)")
print(f"{'date':<12}{'Rt cases':>10}{'Rt deaths':>11}")
show = [D(2026, 7, 12), D(2026, 7, 19), D(2026, 7, 26), D(2026, 8, 2), D(2026, 8, 9),
        D(2026, 8, 15), D(2026, 8, 18), D(2026, 8, 21), D(2026, 8, 22)]
for dt in show:
    a = rt_c.get(dt); b = rt_d.get(dt)
    print(f"{str(dt):<12}{(f'{a:.3f}' if a else '-'):>10}{(f'{b:.3f}' if b else '-'):>11}")


def ggm_p(inc, cum, end, k=21):
    """Poisson-MLE profile over p in C'(t) = r C(t)^p."""
    days = [end - timedelta(days=i) for i in range(k - 1, -1, -1)]
    days = [x for x in days if x in inc and x in cum]
    if len(days) < 8:
        return None
    Cs = np.array([cum[x] for x in days], float)
    Is = np.array([inc[x] for x in days], float)
    best, prof = None, []
    for p in np.linspace(0.01, 1.0, 100):
        base = Cs ** p
        r_ = Is.sum() / base.sum()             # Poisson MLE of r given p
        mu = r_ * base
        ll = float((Is * np.log(mu) - mu).sum())
        prof.append((p, ll))
        if best is None or ll > best[2]:
            best = (p, r_, ll)
    return best, prof


cum_c_daily = {}
ks = sorted(reliable_cases)
for i in range(1, len(ks)):
    span = (ks[i] - ks[i - 1]).days
    per = (reliable_cases[ks[i]] - reliable_cases[ks[i - 1]]) / span
    for j in range(span):
        cum_c_daily[ks[i - 1] + timedelta(days=j + 1)] = reliable_cases[ks[i - 1]] + per * (j + 1)
cum_d_daily = {}
ks = sorted(reliable_deaths)
for i in range(1, len(ks)):
    span = (ks[i] - ks[i - 1]).days
    per = (reliable_deaths[ks[i]] - reliable_deaths[ks[i - 1]]) / span
    for j in range(span):
        cum_d_daily[ks[i - 1] + timedelta(days=j + 1)] = reliable_deaths[ks[i - 1]] + per * (j + 1)

for name, inc, cum, anch in (("CASES", ds_cases, cum_c_daily, ANCHOR_CASES_DT),
                             ("DEATHS", ds_deaths, cum_d_daily, ANCHOR_DEATHS_DT)):
    res = ggm_p(inc, cum, anch, 21)
    if res:
        (p, r_, ll), prof = res
        rel = [(pp, l - ll) for pp, l in prof]
        marks = [rel[i] for i in (0, 19, 39, 59, 79, 99)]
        print(f"\nGGM {name}: p_hat = {p:.3f}  r = {r_:.4f}  (last 21 de-spiked days)")
        print("   profile relative logL: " +
              "  ".join(f"p={pp:.2f}:{dl:+.1f}" for pp, dl in marks))


# ============================================================================
# 7. DISPERSION, ASCERTAINMENT AND CONFOUNDER DIAGNOSTICS
# ============================================================================
rule("7. CONFOUNDER DIAGNOSTICS")

print("Daily case increments and Poisson dispersion")
for lab, a, b in (("08-10..08-15", D(2026, 8, 9), D(2026, 8, 15)),
                  ("08-16..08-21", D(2026, 8, 15), D(2026, 8, 21)),
                  ("08-01..08-04", D(2026, 7, 31), D(2026, 8, 4))):
    vals = [inc_cases[a + timedelta(days=i + 1)] for i in range((b - a).days)
            if (a + timedelta(days=i + 1)) in inc_cases]
    m, sd = np.mean(vals), np.std(vals, ddof=1)
    print(f"   {lab}: values {[f'{v:.0f}' for v in vals]}")
    print(f"      mean {m:6.1f}  SD {sd:6.1f}  CV {sd/m:5.3f}  "
          f"Poisson CV {1/math.sqrt(m):5.3f}  index of dispersion {sd**2/m:5.2f}")

print("\nOutcome ascertainment (deaths + recoveries registered vs cases confirmed)")
for lab, a, b in (("08-04 -> 08-11", D(2026, 8, 4), D(2026, 8, 11)),
                  ("08-09 -> 08-15", D(2026, 8, 9), D(2026, 8, 15)),
                  ("08-15 -> 08-22", D(2026, 8, 15), D(2026, 8, 22))):
    n = (b - a).days
    dd_ = reliable_deaths[b] - reliable_deaths[a]
    rr_ = reliable_recov[b] - reliable_recov[a]
    # cases: use the nearest reliable case endpoint <= b
    bc = max(k for k in reliable_cases if k <= b)
    ac = max(k for k in reliable_cases if k <= a)
    nc = (bc - ac).days
    cc = (reliable_cases[bc] - reliable_cases[ac]) / nc
    print(f"   {lab} ({n}d): deaths {dd_/n:5.1f}/d + recov {rr_/n:5.1f}/d "
          f"= {(dd_+rr_)/n:5.1f}/d resolved   vs cases {cc:5.1f}/d "
          f"-> unresolved growing {cc-(dd_+rr_)/n:+5.1f}/d")

for dt in (D(2026, 8, 4), D(2026, 8, 11), D(2026, 8, 15), D(2026, 8, 20)):
    c_, d_, r_ = reliable_cases[dt], reliable_deaths[dt], reliable_recov[dt]
    unres = c_ - d_ - r_
    print(f"   {dt}: cases {c_:.0f}  deaths {d_:.0f}  recov {r_:.0f}  "
          f"unresolved {unres:.0f} ({unres/c_*100:.1f}%)  "
          f"CFR|resolved {d_/(d_+r_)*100:.1f}%  naive CFR {d_/c_*100:.1f}%")
c_, d_, r_ = 5458.0, 2606.0, (reliable_recov[D(2026,8,20)] + reliable_recov[D(2026,8,22)]) / 2
print(f"   2026-08-21: cases {c_:.0f}  deaths {d_:.0f}  recov ~{r_:.0f} (interp)  "
      f"unresolved {c_-d_-r_:.0f} ({(c_-d_-r_)/c_*100:.1f}%)  "
      f"CFR|resolved {d_/(d_+r_)*100:.1f}%  naive CFR {d_/c_*100:.1f}%")

print("\nSuspected cases in isolation (occupancy) -- ascertainment-independent pressure")
iso = {dt: raw[dt]["iso"] for dt in dates if dt not in DROP and raw[dt]["iso"] is not None}
for dt in sorted(iso)[-18:]:
    print(f"   {dt}: {iso[dt]:.0f}")
for lab, a, b in (("08-01..08-04", D(2026, 8, 1), D(2026, 8, 4)),
                  ("08-08..08-11", D(2026, 8, 8), D(2026, 8, 11)),
                  ("08-15..08-20", D(2026, 8, 15), D(2026, 8, 20))):
    vals = [v for k, v in iso.items() if a <= k <= b]
    print(f"   block mean {lab}: {np.mean(vals):.1f}  (n={len(vals)})")
print(f"   outbreak maximum occupancy: {max(iso.values()):.0f} on "
      f"{max(iso, key=iso.get)}")

print("\nStale ascertainment-independent series")
susp = {dt: raw[dt]["susp"] for dt in dates if dt not in DROP and raw[dt]["susp"] is not None}
inv = {dt: raw[dt]["inv"] for dt in dates if dt not in DROP and raw[dt]["inv"] is not None}
print(f"   suspected cases (inflow) last obs {max(susp)} = {susp[max(susp)]:.0f} "
      f"-> {(FORECAST_DATE - max(susp)).days} days stale")
print(f"   suspects under investigation (backlog) last obs {max(inv)} = {inv[max(inv)]:.0f} "
      f"-> {(FORECAST_DATE - max(inv)).days} days stale")

with open(os.path.join(ROOT, "data/processed/outdated_INSP_reports.csv")) as f:
    n_out = sum(1 for _ in csv.DictReader(f))
print(f"   documented INSP supersessions: {n_out}")

print("\nWeekly log-growth innovation volatility (calibration input)")
for name, wk in (("cases", wk_c), ("deaths", wk_d)):
    g = [math.log(wk[i][1] / wk[i - 1][1]) for i in range(1, len(wk)) if wk[i - 1][1] > 0]
    g = g[-11:]
    sd = float(np.std(g, ddof=1))
    ac = float(np.corrcoef(g[:-1], g[1:])[0, 1])
    print(f"   {name:<7} n={len(g)}  SD(log WoW) = {sd:.3f}  lag-1 autocorr = {ac:+.2f}")


# ============================================================================
# 8. MONTE-CARLO ON THE CURRENT GROWTH FACTOR
# ============================================================================
rule("8. MONTE-CARLO: UNCERTAINTY IN THE CURRENT WEEKLY GROWTH FACTOR")

rng = np.random.default_rng(20260825)
N = 300_000


def mc(store, a1, b1, a2, b2, lo_realloc, hi_realloc, label):
    n1 = (b1 - a1).days
    n2 = (b2 - a2).days
    C1 = store[b1] - store[a1]
    C2 = store[b2] - store[a2]
    m1 = a1 + timedelta(days=(n1 + 1) / 2)
    m2 = a2 + timedelta(days=(n2 + 1) / 2)
    sep = (m2 - m1).days
    B = rng.uniform(lo_realloc, hi_realloc, N)          # counts moved block1 -> block2
    c1 = rng.poisson(max(C1, 1), N).astype(float) - B
    c2 = rng.poisson(max(C2, 1), N).astype(float) + B
    c1 = np.clip(c1, 1, None); c2 = np.clip(c2, 1, None)
    ratio = (c2 / n2) / (c1 / n1)
    r_ = np.log(ratio) / sep
    G = np.exp(r_ * 7)
    R = np.where(1 + r_ / GI_B > 0, (1 + r_ / GI_B) ** GI_A, np.nan)
    q = np.percentile(G, [10, 50, 90])
    qR = np.nanpercentile(R, [10, 50, 90])
    bands = dict(dec=float((G < 0.93).mean()), flat=float(((G >= 0.93) & (G < 1.00)).mean()),
                 grow=float(((G >= 1.00) & (G <= 1.20)).mean()), acc=float((G > 1.20).mean()))
    pR1 = float((R > 1).mean())
    print(f"\n{label}   blocks {a1}->{b1} ({n1}d, {C1:.0f}) vs {a2}->{b2} ({n2}d, {C2:.0f}), "
          f"reallocation U({lo_realloc:+.0f},{hi_realloc:+.0f})")
    print(f"   weekly growth factor G: median {q[1]:.3f}  [80% CI {q[0]:.3f}, {q[2]:.3f}]")
    print(f"   R_WL                  : median {qR[1]:.3f}  [80% CI {qR[0]:.3f}, {qR[2]:.3f}]")
    print(f"   P(G<0.93) {bands['dec']:.3f}  P(0.93-1.00) {bands['flat']:.3f}  "
          f"P(1.00-1.20) {bands['grow']:.3f}  P(G>1.20) {bands['acc']:.3f}")
    band = ("Growing" if pR1 > 0.90 else "Likely growing" if pR1 > 0.75 else
            "Not changing" if pR1 > 0.25 else "Likely declining" if pR1 > 0.10 else "Declining")
    print(f"   P(R>1) = {pR1:.3f}   -> CDC MMWR 73(46) band: {band}")
    return dict(G_med=float(q[1]), G_lo=float(q[0]), G_hi=float(q[2]), pR1=pR1, band=band,
                **bands)


mc_c = mc(reliable_cases, D(2026, 8, 9), D(2026, 8, 15), D(2026, 8, 15), ANCHOR_CASES_DT,
          -40, 60, "CASES  terminal week vs prior week")
mc_d = mc(reliable_deaths, D(2026, 8, 9), D(2026, 8, 15), D(2026, 8, 15), ANCHOR_DEATHS_DT,
          -25, 55, "DEATHS terminal week vs prior week")
print("\n   (reallocation ranges: the positive arm is residual backfill still owed to the")
print("    terminal block -- justified for deaths by the widening unresolved pool in S7;")
print("    the negative arm is the symmetric risk that the terminal block was itself")
print("    inflated by catch-up. Both modes are directly observed in this series.)")

mc_c_long = mc(reliable_cases, D(2026, 7, 26), D(2026, 8, 4), D(2026, 8, 9), ANCHOR_CASES_DT,
               -60, 60, "CASES  multi-week artifact-immune (shoulder vs post stretch)")
mc_d_long = mc(reliable_deaths, D(2026, 7, 26), D(2026, 8, 4), D(2026, 8, 9), ANCHOR_DEATHS_DT,
               -40, 40, "DEATHS multi-week artifact-immune (shoulder vs post stretch)")


# ============================================================================
# 9. UGANDA
# ============================================================================
rule("9. UGANDA")

ug = []
with open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_cases.csv")) as f:
    for row in csv.DictReader(f):
        ug.append((d(row["date"]), int(row["new_confirmed_cases"]), int(row["cumulative_confirmed_cases"])))
ug_meta = json.load(open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_metadata.json")))
snap = []
with open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_numerical_values.csv")) as f:
    for row in csv.DictReader(f):
        snap.append(row)

anchor_ug = ug[-1][0]
last_case = max(dt for dt, n, c in ug if n > 0)
print(f"series {ug[0][0]} -> {anchor_ug}  ({len(ug)} rows)")
print(f"cumulative confirmed {ug[-1][2]}   last new confirmed case {last_case}")
print(f"dashboard_as_of_date {ug_meta['dashboard_as_of_date']}  "
      f"({ug_meta['dashboard_updated_relative']})")
print("latest snapshot:", {k: v for k, v in snap[-1].items()
                           if k in ("date", "cumulative_confirmed_cases", "cumulative_deaths",
                                    "imported_cases", "local_cases", "recoveries",
                                    "active_contacts_under_follow_up", "current_admissions",
                                    "contacts_completed_21_day_follow_up",
                                    "contacts_listed_all_time", "total_persons_tested",
                                    "total_alerts", "alerts_verified", "travellers_screened")})

zero_days = sum(1 for dt, n, c in ug if dt > last_case)
days_since = (FORECAST_DATE - last_case).days
print(f"\nobserved zero-incidence days to the anchor: {zero_days}")
print(f"days from last confirmed case to forecast_date: {days_since}")
print(f"42-day WHO end-of-outbreak threshold reached: {last_case + timedelta(days=42)}"
      f"  ({(FORECAST_DATE - (last_case + timedelta(days=42))).days} days ago)")
print(f"dashboard staleness at forecast_date: {(FORECAST_DATE - anchor_ug).days} days")

lam = 0.5 / zero_days     # Jeffreys posterior mean, 0 events in `zero_days` days
print(f"\nquiescent-period importation/renewal hazard (Jeffreys, 0 events in "
      f"{zero_days} d): lambda = {lam:.5f}/day")
HORIZONS = [D(2026, 8, 30), D(2026, 9, 6), D(2026, 9, 13), D(2026, 9, 20)]
print(f"{'horizon':<12}{'d from fc':>10}{'P(>=1 case) from fc':>22}"
      f"{'d from anchor':>15}{'P(>=1) from anchor':>20}{'P(chain live)':>15}")
for h in HORIZONS:
    kf = (h - FORECAST_DATE).days
    ka = (h - anchor_ug).days
    pf = 1 - math.exp(-lam * kf)
    pa = 1 - math.exp(-lam * ka)
    print(f"{str(h):<12}{kf:>10}{pf:>22.3f}{ka:>15}{pa:>20.3f}{0.25*pa:>15.3f}")
print("   (0.25 conversion from 'at least one case' to 'a chain still transmitting at the")
print("    horizon' is anchored on Uganda's realised 5-local:15-imported split and on")
print("    821/831 contacts having completed 21-day follow-up with 0 active contacts.)")


# ============================================================================
# 10. FORWARD REGIME SIMULATION
# ============================================================================
rule("10. FORWARD REGIME SIMULATION (endpoint classification)")

print("""Regime bands, calibrated so the ANCHOR state sits inside `continued_trend`.
 G_k = local weekly growth factor of the reported curve in the week ending at horizon k
 N_k = net log level change from now to horizon k
   G_k > 1.20                          -> reacceleration
   G_k < 0.93 and N_k < -0.06          -> peak_decline
   0.97 <= G_k <= 1.20 and N_k > 0.02  -> continued_trend
   otherwise                           -> plateau   (incl. up-then-back / down-then-back)
""")

NSIM = 400_000


def simulate(g0_log, g0_sd, sigma, mu_log, mu_sd, phi=0.6,
             p_dump=0.08, dump=(1.20, 1.60), p_def=0.10, deficit=(0.72, 0.88),
             obs_sd=0.05):
    g = rng.normal(g0_log, g0_sd, NSIM)
    mu = rng.normal(mu_log, mu_sd, NSIM)
    lvl = np.zeros(NSIM)
    res = []
    for k in range(4):
        g = mu + phi * (g - mu) + rng.normal(0, sigma, NSIM)
        lvl = lvl + g
        obs = lvl + rng.normal(0, obs_sd, NSIM)
        dumpmask = rng.random(NSIM) < p_dump
        defmask = (~dumpmask) & (rng.random(NSIM) < p_def)
        obs = obs + dumpmask * np.log(rng.uniform(*dump, NSIM)) \
                  + defmask * np.log(rng.uniform(*deficit, NSIM))
        G = np.exp(g + dumpmask * np.log(rng.uniform(*dump, NSIM)) * 0
                   )  # local factor uses the latent growth plus observation noise below
        Gobs = np.exp(g) * np.exp(rng.normal(0, obs_sd * 1.2, NSIM))
        Gobs = Gobs * np.where(dumpmask, rng.uniform(*dump, NSIM), 1.0)
        Gobs = Gobs * np.where(defmask, rng.uniform(*deficit, NSIM), 1.0)
        reacc = Gobs > 1.20
        peak = (Gobs < 0.93) & (obs < -0.06) & ~reacc
        cont = (Gobs >= 0.97) & (Gobs <= 1.20) & (obs > 0.02) & ~reacc & ~peak
        plat = ~(reacc | peak | cont)
        res.append(dict(continued=float(cont.mean()), plateau=float(plat.mean()),
                        peak_decline=float(peak.mean()), reacceleration=float(reacc.mean())))
    return res


print("CASES   g0 = log(G_now), G_now from the blend of the terminal-week and")
print("        multi-week artifact-immune estimates; mu centred just below flat")
sim_c = simulate(g0_log=math.log(0.98), g0_sd=0.070, sigma=0.125,
                 mu_log=math.log(0.97), mu_sd=0.13)
sim_d = simulate(g0_log=math.log(0.95), g0_sd=0.095, sigma=0.190,
                 mu_log=math.log(0.97), mu_sd=0.14)
for name, sim in (("cases", sim_c), ("deaths", sim_d)):
    print(f"\n{name}")
    print(f"{'h':<4}{'continued':>11}{'plateau':>10}{'peak_decl':>11}{'reaccel':>10}{'any':>8}")
    for k, s in enumerate(sim, 1):
        print(f"+{k:<3}{s['continued']:>11.2f}{s['plateau']:>10.2f}"
              f"{s['peak_decline']:>11.2f}{s['reacceleration']:>10.2f}"
              f"{1-s['continued']:>8.2f}")


# ============================================================================
# 11. EMPIRICAL WITHIN-OUTBREAK BASE RATE
# ============================================================================
rule("11. EMPIRICAL WITHIN-OUTBREAK WEEKLY REGIME BASE RATE")
for name, wk in (("cases", wk_c), ("deaths", wk_d)):
    ratios = [wk[i][1] / wk[i - 1][1] for i in range(1, len(wk)) if wk[i - 1][1] > 0][-11:]
    b = dict(peak=0, plat=0, cont=0, reacc=0)
    for g in ratios:
        if g > 1.20:
            b["reacc"] += 1
        elif g < 0.93:
            b["peak"] += 1
        elif 0.97 <= g <= 1.20:
            b["cont"] += 1
        else:
            b["plat"] += 1
    n = len(ratios)
    print(f"{name}: ratios " + ", ".join(f"{g:.3f}" for g in ratios))
    print(f"   peak_decline {b['peak']}/{n}={b['peak']/n:.2f}   plateau {b['plat']}/{n}={b['plat']/n:.2f}"
          f"   continued {b['cont']}/{n}={b['cont']/n:.2f}   reaccel {b['reacc']}/{n}={b['reacc']/n:.2f}")

rule("DONE")
