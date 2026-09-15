#!/usr/bin/env python3
"""
Turning-point / regime-change analysis for the 2026 Bundibugyo EVD outbreak.
forecast_date = 2026-09-15.

Outbreak figures come ONLY from:
  data/processed/DRC_numerical_data_daily.csv                  (INSP RDC national sitreps)
  data/processed/DRC_numerical_data_daily_metadata.json        (per-day provenance)
  data/processed/uganda/numerical_data_uganda_cases.csv        (Uganda MoH dashboard)
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
  data/processed/uganda/numerical_data_uganda_metadata.json
  data/processed/outdated_INSP_reports.csv                     (revision-risk evidence)

Methods / parameters taken from the literature are cited in the reasoning
markdown (reasoning/2026-09-15_turning-point-forecast-full.md) with URLs and
access dates.  Nothing numerical about the outbreak comes from the web.

Writes scripts/_turning_point_evidence_2026-09-15.json
"""
import csv, json, math, os, datetime as dt
from statistics import median

import numpy as np
from scipy import stats

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
FORECAST_DATE = dt.date(2026, 9, 15)
OUT_JSON = os.path.join(ROOT, "scripts", "_turning_point_evidence_2026-09-15.json")

D = lambda s: dt.date(*map(int, s.split("-")))

# ============================================================================
# 1. LOAD + AUDIT
# ============================================================================
drc = {}
with open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")) as f:
    for row in csv.DictReader(f):
        d = D(row["date"])
        def g(k):
            v = row[k].strip()
            return int(v) if v else None
        drc[d] = dict(cases=g("national_cumulative_confirmed_cases"),
                      deaths=g("national_cumulative_confirmed_deaths"),
                      recov=g("national_cumulative_recovered_cases"),
                      iso=g("national_suspected_cases_in_isolation"),
                      invest=g("national_suspected_cases_under_investigation"),
                      susp=g("national_cumulative_suspected_cases"))
dates = sorted(drc)
print(f"DRC rows {len(dates)}  {dates[0]} .. {dates[-1]}")
for key in ("cases", "deaths", "recov"):
    obs = [(d, drc[d][key]) for d in dates if drc[d][key] is not None]
    bad = [(str(a[0]), a[1], str(b[0]), b[1]) for a, b in zip(obs, obs[1:]) if b[1] < a[1]]
    print(f"  monotone {key}: {'OK' if not bad else bad}")
viol = [str(d) for d in dates
        if None not in (drc[d]["cases"], drc[d]["deaths"], drc[d]["recov"])
        and drc[d]["deaths"] + drc[d]["recov"] > drc[d]["cases"]]
print("  deaths+recov<=cases violations:", viol or "none")
missing = [str(d) for d in dates if drc[d]["cases"] is None or drc[d]["deaths"] is None]
print("  rows missing case or death value:", missing)
missing_recov = [str(d) for d in dates[-10:] if drc[d]["recov"] is None]
missing_iso = [str(d) for d in dates[-10:] if drc[d]["iso"] is None]
print("  last-10-day rows missing recovered:", missing_recov, " missing isolation:", missing_iso)
gaps = [(str(a), (b - a).days) for a, b in zip(dates, dates[1:]) if (b - a).days > 1]
print("  calendar gaps >1d:", gaps)

ANCHOR = dates[-1]
anchor_cases, anchor_deaths = drc[ANCHOR]["cases"], drc[ANCHOR]["deaths"]
print(f"DRC anchor {ANCHOR} ({ANCHOR.strftime('%A')}): cases={anchor_cases} "
      f"deaths={anchor_deaths} recov={drc[ANCHOR]['recov']} iso={drc[ANCHOR]['iso']}")
# last date on which the outcome channels (recovered / isolation) are populated
LAST_OUT = max(d for d in dates if drc[d]["recov"] is not None)
LAST_ISO = max(d for d in dates if drc[d]["iso"] is not None)
print(f"  last recovered row {LAST_OUT} ({drc[LAST_OUT]['recov']}), "
      f"last isolation row {LAST_ISO} ({drc[LAST_ISO]['iso']})")

with open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily_metadata.json")) as f:
    meta = json.load(f)
mirror = {k.split("__")[1]: (v["latest_date"], v["latest_value"])
          for k, v in meta["github"]["files"].items()}
print("GitHub-mirror endpoints:")
for k, v in mirror.items():
    print(f"   {k:45s} {v[0]}  {v[1]}")
print("insp_fallback this run:", meta["insp_fallback"]["date"],
      "values:", meta["insp_fallback"]["values"],
      "| report", meta["insp_fallback"]["report_number"], meta["insp_fallback"]["pdf_url"])
print("parser_preferred_dates:", meta["parser_preferred_dates"])
gapfb = {x["date"]: x for x in meta["insp_gap_fallbacks"]}
print("insp_gap_fallback dates:", sorted(gapfb))
for dd in ("2026-09-11", "2026-09-12"):
    if dd in gapfb:
        print(f"   {dd}: sitrep N°{gapfb[dd]['report_number']} {gapfb[dd]['post_url']} "
              f"values={gapfb[dd]['values']}")

# ============================================================================
# 2. DAILY INCIDENCE, GAP SPREADING, DE-SPIKING
# ============================================================================
def daily_incidence(key):
    obs = [(d, drc[d][key]) for d in dates if drc[d][key] is not None]
    inc = {}
    for (d0, v0), (d1, v1) in zip(obs, obs[1:]):
        n = (d1 - d0).days
        per = (v1 - v0) / n
        for j in range(1, n + 1):
            inc[d0 + dt.timedelta(days=j)] = per
    return inc

raw_inc = {k: daily_incidence(k) for k in ("cases", "deaths", "recov")}

def despike(inc, halfwin=5, thresh=2.0):
    """symmetric +/-halfwin median baseline; excess above thresh*baseline is
    redistributed over the preceding 7 days (backlog-dump repair)."""
    ds = sorted(inc)
    out, ex = dict(inc), {}
    for i, d in enumerate(ds):
        nb = [inc[ds[j]] for j in range(max(0, i - halfwin), min(len(ds), i + halfwin + 1)) if j != i]
        base = median(nb)
        if base > 0 and inc[d] > thresh * base:
            e = inc[d] - base
            ex[d] = e
            out[d] = base
            back = [ds[j] for j in range(max(0, i - 7), i)]
            for b in back:
                out[b] += e / len(back)
    return out, ex

inc, excess = {}, {}
for k in ("cases", "deaths", "recov"):
    inc[k], excess[k] = despike(raw_inc[k])
print("de-spike excess:", {k: {str(d): round(v, 1) for d, v in e.items()} for k, e in excess.items()})
print("  terminal daily case increments (last 10 d):",
      [(str(ANCHOR - dt.timedelta(days=j)), round(inc["cases"][ANCHOR - dt.timedelta(days=j)], 1))
       for j in range(9, -1, -1)])
print("  terminal daily death increments (last 10 d):",
      [(str(ANCHOR - dt.timedelta(days=j)), round(inc["deaths"][ANCHOR - dt.timedelta(days=j)], 1))
       for j in range(9, -1, -1)])

# ============================================================================
# 3. WEEKLY BLOCKS
# ============================================================================
sundays = [d for d in dates if d.weekday() == 6]
print(f"\nweek-ending day = Sunday; Sunday rows present {len(sundays)}, last {sundays[-1]}")

def block_rate(series, end, n=7):
    days = [end - dt.timedelta(days=j) for j in range(n)]
    return None if any(d not in series for d in days) else sum(series[d] for d in days) / n

TR = {}
for k in ("cases", "deaths", "recov"):
    TR[k] = []
    for b in range(7):
        e = ANCHOR - dt.timedelta(days=7 * b)
        r = block_rate(inc[k], e)
        if r is not None:
            TR[k].append((e, r))
    TR[k].reverse()
for k in ("cases", "deaths"):
    print(f"\ntrailing-7 per-day {k} (blocks anchored on {ANCHOR}):")
    prev = None
    for e, r in TR[k]:
        cum = drc[e][k] if drc.get(e) and drc[e][k] is not None else None
        print(f"   week ending {e}: {r:7.2f}/day  (7d total {r*7:6.1f}; cum {cum})"
              + (f"   x{r/prev:.3f}" if prev else ""))
        prev = r

wk = {}
for k in ("cases", "deaths"):
    wk[k] = {s: block_rate(inc[k], s) * 7 for s in sundays if block_rate(inc[k], s) is not None}
print("\nSunday-aligned de-spiked weekly totals (last 8) and week/week ratios:")
for k in ("cases", "deaths"):
    ss = sorted(wk[k])
    print(" ", k, {str(s): round(wk[k][s]) for s in ss[-8:]})
    print("   ratios:", [f"{a}->{b}: x{wk[k][b]/wk[k][a]:.3f}" for a, b in zip(ss[-6:], ss[-5:])])

def span_rate(series, d0, d1):
    days = [d0 + dt.timedelta(days=j) for j in range((d1 - d0).days + 1)]
    return None if any(d not in series for d in days) else (sum(series[d] for d in days) / len(days), len(days))

part = {}
LAST_SUNDAY = sundays[-1]
for k in ("cases", "deaths"):
    part[k] = span_rate(inc[k], LAST_SUNDAY + dt.timedelta(days=1), ANCHOR)
    full = wk[k][LAST_SUNDAY] / 7
    print(f"partial week {k} ({LAST_SUNDAY+dt.timedelta(days=1)}..{ANCHOR}): {part[k][0]:.2f}/day "
          f"over {part[k][1]}d vs prior full Sunday week {full:.2f}/day -> x{part[k][0]/full:.3f}")

# --- robustness: mirror-only series (repair-free, ends 2026-09-10) -----------
MIRROR_END = D(mirror["national_cumulative_confirmed_cases"][0])
print(f"\nrobustness: trailing-7 blocks anchored on the MIRROR endpoint {MIRROR_END} "
      f"(excludes the two INSP-fallback rows 09-11/09-12):")
MIRROR_TR = {}
for k in ("cases", "deaths"):
    MIRROR_TR[k] = []
    for b in range(4):
        e = MIRROR_END - dt.timedelta(days=7 * b)
        r = block_rate(inc[k], e)
        if r is not None:
            MIRROR_TR[k].append((str(e), r))
    MIRROR_TR[k].reverse()
    seq = [f"{e}: {r:.2f}/day" for e, r in MIRROR_TR[k]]
    rat = [f"x{b/a:.3f}" for (_, a), (_, b) in zip(MIRROR_TR[k], MIRROR_TR[k][1:])]
    print(f"   {k:6s} {seq}  ratios {rat}")

# ============================================================================
# 4. GROWTH RATES: OLS-on-logs and Poisson GLM; R; doubling/halving
# ============================================================================
GI_MEAN, GI_SD = 15.3, 9.3                 # WHO Ebola Response Team, NEJM 2014
GI_A, GI_B = (GI_MEAN / GI_SD) ** 2, GI_MEAN / GI_SD ** 2

def wl_R(r):
    b = 1.0 + r / GI_B
    return b ** GI_A if b > 0 else float("nan")

def fits(series, end, n):
    days = [end - dt.timedelta(days=n - 1 - j) for j in range(n)]
    y = np.array([series[d] for d in days], float)
    if np.any(y <= 0):
        return None
    x = np.arange(n, dtype=float)
    X = np.vstack([np.ones(n), x]).T
    b, *_ = np.linalg.lstsq(X, np.log(y), rcond=None)
    res = np.log(y) - X @ b
    s2 = float(res @ res) / (n - 2)
    cov = s2 * np.linalg.inv(X.T @ X)
    r_ols, se_ols = float(b[1]), float(math.sqrt(cov[1, 1]))
    bb = b.copy()
    for _ in range(60):
        mu = np.exp(X @ bb)
        W = np.diag(mu)
        z = X @ bb + (y - mu) / mu
        bb = np.linalg.solve(X.T @ W @ X, X.T @ W @ z)
    mu = np.exp(X @ bb)
    covp = np.linalg.inv(X.T @ np.diag(mu) @ X)
    phi = float(np.sum((y - mu) ** 2 / mu) / (n - 2))          # quasi-Poisson dispersion
    r_glm = float(bb[1]); se_glm = float(math.sqrt(covp[1, 1] * max(phi, 1.0)))
    return dict(n=n, r=r_ols, se=se_ols, wk=math.exp(7 * r_ols),
                wk_lo=math.exp(7 * (r_ols - 1.96 * se_ols)),
                wk_hi=math.exp(7 * (r_ols + 1.96 * se_ols)),
                r_glm=r_glm, se_glm=se_glm, wk_glm=math.exp(7 * r_glm),
                wk_glm_lo=math.exp(7 * (r_glm - 1.96 * se_glm)),
                wk_glm_hi=math.exp(7 * (r_glm + 1.96 * se_glm)),
                phi=phi, R_wl=wl_R(r_glm), R_proxy=math.exp(14 * r_glm),
                td=(math.log(2) / r_glm if r_glm else float("inf")))

FITS = {}
for k in ("cases", "deaths"):
    FITS[k] = {}
    print(f"\nlog-linear fits, {k}, windows ending {ANCHOR}:")
    for n in (7, 10, 14, 21, 28, 35):
        fi = fits(inc[k], ANCHOR, n)
        if fi:
            FITS[k][n] = fi
            print(f"  {n:2d}d  OLS x{fi['wk']:.3f} [{fi['wk_lo']:.3f},{fi['wk_hi']:.3f}] | "
                  f"PoisGLM x{fi['wk_glm']:.3f} [{fi['wk_glm_lo']:.3f},{fi['wk_glm_hi']:.3f}] "
                  f"phi={fi['phi']:.2f} | R_WL={fi['R_wl']:.3f} exp(14r)={fi['R_proxy']:.3f} "
                  f"{'dbl' if fi['r_glm']>0 else 'halve'} {abs(fi['td']):.0f}d")

def block_slope(k, nblocks):
    pts = TR[k][-nblocks:]
    x = np.arange(nblocks, dtype=float)
    y = np.log(np.array([p[1] for p in pts]))
    X = np.vstack([np.ones(nblocks), x]).T
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ b
    s2 = float(res @ res) / max(nblocks - 2, 1)
    se = math.sqrt(s2 * np.linalg.inv(X.T @ X)[1, 1]) if nblocks > 2 else float("nan")
    return float(b[1]), se

BLK = {}
print("\nweekly-block log-linear slopes (per week):")
for k in ("cases", "deaths"):
    BLK[k] = {}
    for nb in (3, 4, 5):
        s, se = block_slope(k, nb)
        BLK[k][nb] = dict(slope=s, se=se, wk=math.exp(s))
        print(f"  {k:6s} last {nb} blocks: {s:+.4f}/wk  (x{math.exp(s):.3f})  se={se:.4f}")

SPAN = {}
print("\nbackward per-week log growth over k-week spans (anchored on the terminal block):")
for k in ("cases", "deaths"):
    SPAN[k] = {}
    lvl = {b: TR[k][-1 - b][1] for b in range(len(TR[k]))}
    for j in (1, 2, 3, 4):
        g = math.log(lvl[0] / lvl[j]) / j
        SPAN[k][j] = g
        print(f"  {k:6s} {j}-week span: {g:+.4f}/wk (x{math.exp(g):.3f})  "
              f"[{lvl[j]:.2f} -> {lvl[0]:.2f}/day]")

# ============================================================================
# 5. CORI Rt
# ============================================================================
W = np.diff(stats.gamma.cdf(np.arange(0.5, 61.5), a=GI_A, scale=1 / GI_B))
W = W / W.sum()

def cori(series, end, win=14, a_pr=1.0, b_pr=5.0):
    ds = sorted(series)
    if end not in ds: return None
    I = np.array([series[d] for d in ds])
    lam = np.zeros(len(I))
    for t in range(len(I)):
        m = min(len(W), t)
        if m: lam[t] = float(np.dot(W[:m], I[t - 1::-1][:m]))
    t1 = ds.index(end); t0 = t1 - win + 1
    if t0 < 15: return None
    sI, sL = float(I[t0:t1 + 1].sum()), float(lam[t0:t1 + 1].sum())
    a, b = a_pr + sI, 1.0 / (1.0 / b_pr + sL)
    return dict(mean=a * b, lo=float(stats.gamma.ppf(0.025, a=a, scale=b)),
                hi=float(stats.gamma.ppf(0.975, a=a, scale=b)),
                p_gt1=float(stats.gamma.sf(1.0, a=a, scale=b)), sumI=sI, sumLam=sL)

def mmwr_class(p):
    if p > 0.90: return "Growing"
    if p >= 0.75: return "Likely growing"
    if p >= 0.25: return "Not changing"
    if p >= 0.10: return "Likely declining"
    return "Declining"

print("\nCori Rt, 14-day window, Gamma(1,5) prior (renewal on reported curve):")
RT = {}
for k in ("cases", "deaths"):
    RT[k] = {}
    for e in [ANCHOR - dt.timedelta(days=j) for j in (28, 21, 14, 7, 0)]:
        r = cori(inc[k], e)
        if r:
            r["mmwr"] = mmwr_class(r["p_gt1"])
            RT[k][str(e)] = r
            print(f"  {k:6s} {e}: Rt={r['mean']:.3f} [{r['lo']:.3f},{r['hi']:.3f}] "
                  f"P(R>1)={r['p_gt1']:.3f}  {r['mmwr']}")

# ============================================================================
# 6. CHANGE-POINT SEARCH
# ============================================================================
def cp_search(series, start, end, minseg):
    days = [start + dt.timedelta(days=j) for j in range((end - start).days + 1)]
    y = np.log(np.array([series[d] for d in days], float))
    x = np.arange(len(y), dtype=float)
    def rss(xs, ys):
        X = np.vstack([np.ones(len(xs)), xs]).T
        b, *_ = np.linalg.lstsq(X, ys, rcond=None)
        r = ys - X @ b
        return float(r @ r), float(b[1])
    r0, _ = rss(x, y)
    cands = list(range(minseg, len(y) - minseg + 1))
    rows = []
    for i in cands:
        ra, sa = rss(x[:i], y[:i])
        rb, sb = rss(x[i:], y[i:])
        rows.append((i, ra + rb, sa, sb))
    i, r1, sa, sb = min(rows, key=lambda t: t[1])
    df1, df2 = 2, len(y) - 4
    F = ((r0 - r1) / df1) / (r1 / df2)
    p = float(stats.f.sf(F, df1, df2))
    return dict(cp=str(days[i]), wk_pre=math.exp(7 * sa), wk_post=math.exp(7 * sb),
                F=F, p_raw=p, p_bonf=min(1.0, p * len(cands)), ncand=len(cands),
                minseg=minseg, window=f"{days[0]}..{days[-1]}")

CP = {}
CP_START = D("2026-08-08")
print(f"\nbinary-segmentation change-point search, clean window {CP_START}..anchor:")
for k in ("cases", "deaths"):
    CP[k] = {}
    for ms in (8, 11, 14):
        c = cp_search(inc[k], CP_START, ANCHOR, ms)
        CP[k][ms] = c
        print(f"  {k:6s} minseg={ms}: cp={c['cp']} weekly x{c['wk_pre']:.3f} -> x{c['wk_post']:.3f} "
              f"F={c['F']:.2f} p={c['p_raw']:.4f} (Bonferroni over {c['ncand']} splits: {c['p_bonf']:.3f})")

# ============================================================================
# 7. TERMINAL-WEEK TESTS + ARTIFACT DIAGNOSTICS
# ============================================================================
print("\nterminal-week test (last 7 vs previous 7, de-spiked, overdispersed):")
TERM = {}
for k in ("cases", "deaths"):
    a = block_rate(inc[k], ANCHOR) * 7
    b = block_rate(inc[k], ANCHOR - dt.timedelta(days=7)) * 7
    days = [ANCHOR - dt.timedelta(days=j) for j in range(28)]
    vals = np.array([inc[k][d] for d in days])
    loc = np.convolve(vals[::-1], np.ones(7) / 7, mode="same")[::-1]
    phi = float(np.mean((vals - loc) ** 2 / np.maximum(loc, 1e-9)))
    se = math.sqrt(phi * (a + b))
    TERM[k] = dict(last7=a, prev7=b, ratio=a / b, phi=phi, z=(a - b) / se,
                   p_two=float(2 * stats.norm.sf(abs((a - b) / se))))
    print(f"  {k:6s} {b:.0f} -> {a:.0f} (x{a/b:.3f})  phi={phi:.2f}  z={(a-b)/se:+.2f}  "
          f"p={TERM[k]['p_two']:.3f}")

# two-week test: terminal 14 d against the preceding 14 d (more power than 7v7)
print("\ntwo-week test (last 14 vs previous 14, de-spiked, overdispersed):")
TERM14 = {}
for k in ("cases", "deaths"):
    a = block_rate(inc[k], ANCHOR, 14) * 14
    b = block_rate(inc[k], ANCHOR - dt.timedelta(days=14), 14) * 14
    se = math.sqrt(TERM[k]["phi"] * (a + b))
    TERM14[k] = dict(last14=a, prev14=b, ratio=a / b, z=(a - b) / se,
                     p_two=float(2 * stats.norm.sf(abs((a - b) / se))))
    print(f"  {k:6s} {b:.0f} -> {a:.0f} (x{a/b:.3f})  z={(a-b)/se:+.2f}  p={TERM14[k]['p_two']:.3f}")

# run test: how many consecutive rising trailing-7 blocks, and its null probability
print("\nconsecutive-rise run test on the trailing-7 block series:")
RUNS = {}
for k in ("cases", "deaths"):
    lv = [r for _, r in TR[k]]
    run = 0
    for a, b in zip(lv, lv[1:]):
        run = run + 1 if b > a else 0
    p_null = 0.5 ** run
    RUNS[k] = dict(levels=lv, run=run, p_null=p_null)
    print(f"  {k:6s} blocks {[round(v,2) for v in lv]} -> {run} consecutive rising week(s); "
          f"P(run|coin-flip null) = {p_null:.3f}")

print("\nreporting-artifact diagnostics:")
iso = [float(np.mean([drc[LAST_ISO - dt.timedelta(days=j)]["iso"] for j in range(s, s + 7)]))
       for s in (14, 7, 0)]
cr_iso = [block_rate(inc["cases"], LAST_ISO - dt.timedelta(days=j)) for j in (14, 7, 0)]
print(f"  isolation-occupancy 7d means ending {LAST_ISO} (t-2w,t-1w,t): "
      f"{iso[0]:.1f} -> {iso[1]:.1f} -> {iso[2]:.1f}")
print(f"  confirmations per occupied bed:                        "
      f"{cr_iso[0]/iso[0]:.4f} -> {cr_iso[1]/iso[1]:.4f} -> {cr_iso[2]/iso[2]:.4f}")
unres = {str(LAST_OUT - dt.timedelta(days=j)):
         drc[LAST_OUT - dt.timedelta(days=j)]["cases"] - drc[LAST_OUT - dt.timedelta(days=j)]["deaths"]
         - drc[LAST_OUT - dt.timedelta(days=j)]["recov"] for j in (21, 14, 7, 0)}
print("  unresolved confirmed (cases-deaths-recov), ending", LAST_OUT, ":", unres)
out7 = block_rate(inc["deaths"], LAST_OUT) + block_rate(inc["recov"], LAST_OUT)
cr_out = block_rate(inc["cases"], LAST_OUT)
print(f"  outcome recording {out7:.1f}/day vs case rate {cr_out:.1f}/day -> ratio {out7/cr_out:.3f} "
      f"(week ending {LAST_OUT})")
print(f"  recoveries/day, last three blocks ending {LAST_OUT}: "
      + " -> ".join(f"{block_rate(inc['recov'], LAST_OUT - dt.timedelta(days=j)):.1f}"
                    for j in (14, 7, 0)))
icfr = {}
for j, lab in ((21, "t-3w"), (14, "t-2w"), (7, "t-1w"), (0, "t")):
    e = ANCHOR - dt.timedelta(days=j)
    icfr[lab] = block_rate(inc["deaths"], e) / block_rate(inc["cases"], e)
print("  incremental deaths/cases (blocks ending at anchor):", {k: round(v, 3) for k, v in icfr.items()})
print(f"  naive cumulative CFR at anchor: {anchor_deaths/anchor_cases:.4f}")
print(f"  stale channels: under_investigation {mirror['national_suspected_cases_under_investigation']}, "
      f"cum_suspected {mirror['national_cumulative_suspected_cases']}, "
      f"cum_suspected_deaths {mirror['national_cumulative_suspected_deaths']}")

# prior-run pre-registered thresholds
PREREG = {}
wk_end_0913 = None   # not yet observable; the resolved block is the one ending 09-12
pre_case_rate = TR["cases"][-1][1]
PREREG["case_block_ge_86"] = bool(pre_case_rate >= 86.0)
PREREG["case_block_le_72"] = bool(pre_case_rate <= 72.0)
PREREG["second_week_above_80_43"] = bool(pre_case_rate > TR["cases"][-2][1] > TR["cases"][-3][1])
PREREG["case_rate"] = pre_case_rate
PREREG["outcome_over_case"] = out7 / cr_out
PREREG["icfr_rebound"] = icfr["t"]
print("\npre-registered 2026-09-08 indicators, resolved:")
print(f"  terminal case block {pre_case_rate:.2f}/day  (>=86 fires reacceleration: "
      f"{PREREG['case_block_ge_86']}; <=72 fires peak_decline: {PREREG['case_block_le_72']})")
print(f"  two consecutive rising weekly blocks: {PREREG['second_week_above_80_43']}")
print(f"  outcome/case {out7/cr_out:.3f} (0.792 last run; recovery toward 0.95 = backfill)")
print(f"  incremental deaths/case {icfr['t']:.3f} (0.469 last run; rebound toward 0.55 = backfill)")

# ============================================================================
# 8. HORIZONS
# ============================================================================
h = FORECAST_DATE
while h.weekday() != 6:
    h += dt.timedelta(days=1)
HORIZONS = [h + dt.timedelta(days=7 * i) for i in range(4)]
print("\nhorizons:", [(f"+{i+1}", str(d), d.strftime("%A"), (d - ANCHOR).days)
                      for i, d in enumerate(HORIZONS)])

# ============================================================================
# 9. FORWARD REGIME SIMULATION
# ============================================================================
def ref_growth(k):
    views = [SPAN[k][j] for j in (1, 2, 3, 4)] + [BLK[k][nb]["slope"] for nb in (3, 4, 5)]
    prim = float(np.median(views))
    s = max(BLK[k][4]["se"], float(np.std(views, ddof=1)))
    return prim, s, views

d_cases, s_cases, views_c = ref_growth("cases")
d_deaths, s_deaths, views_d = ref_growth("deaths")
print("\nreference weekly log-growth (d_ref = median of 7 weekly-resolution views):")
print(f"  cases  d={d_cases:+.4f} (x{math.exp(d_cases):.3f}, R_WL={wl_R(d_cases/7):.3f})  "
      f"s_d={s_cases:.4f}  views={[round(v,4) for v in views_c]}")
print(f"  deaths d={d_deaths:+.4f} (x{math.exp(d_deaths):.3f}, R_WL={wl_R(d_deaths/7):.3f})  "
      f"s_d={s_deaths:.4f}  views={[round(v,4) for v in views_d]}")

TAU_G = 0.09
TAU_N0 = 0.12
THETA_UP, THETA_DN = 0.05, -0.07
LVL_UP, LVL_DN = 0.15, -0.12
print(f"  gates (unchanged from 2026-09-08 for comparability): tau_g={TAU_G} tau_N0={TAU_N0} "
      f"theta_up={THETA_UP} (R_WL={wl_R(THETA_UP/7):.3f}) theta_dn={THETA_DN} "
      f"(R_WL={wl_R(THETA_DN/7):.3f})")
for lab, d in (("cases", d_cases), ("deaths", d_deaths)):
    print(f"  {lab}: continuation g={d:+.4f} sits inside the continued_trend band "
          f"[{d-TAU_G:+.4f},{d+TAU_G:+.4f}] (weekly x{math.exp(d-TAU_G):.3f}..x{math.exp(d+TAU_G):.3f}) "
          f"-> the status quo is 'no substantial change'")

MU_C, MU_S = -0.045, 0.050   # mature-response attractor (Rt~0.9, GI 15.3 d)
PHI = 0.55                   # weekly persistence of the growth state
SIG = 0.09                   # weekly innovation sd in log-growth
P_UP, P_DN = 0.06, 0.07      # weekly jump hazards (insecurity/new-zone; response push)
OBS = 0.07                   # weekly reported-count noise (CV, log scale)
LAG_P = [(1, 0.35), (2, 0.45), (3, 0.20)]   # case->death regime lag, weeks
ALPHA = 0.70                 # share of death growth inherited from lagged cases

def simulate(nsim=300000, seed=20260915, d_c=None, d_d=None, s_c=None, s_d=None,
             mu_c=MU_C, mu_s=MU_S, phi=PHI, sig=SIG, p_up=P_UP, p_dn=P_DN,
             obs=OBS, tau_g=TAU_G, tau_n0=TAU_N0, alpha=ALPHA):
    rng = np.random.default_rng(seed)
    d_c = d_cases if d_c is None else d_c
    d_d = d_deaths if d_d is None else d_d
    s_c = s_cases if s_c is None else s_c
    s_d = s_deaths if s_d is None else s_d

    mu = rng.normal(mu_c, mu_s, nsim)
    gC = rng.normal(d_c, s_c, nsim)
    gD = rng.normal(d_d, s_d, nsim)
    lags = rng.choice([l for l, _ in LAG_P], size=nsim, p=[p for _, p in LAG_P])
    obs_hist = {0: math.log(TR["cases"][-1][1] / TR["cases"][-2][1]),
                -1: math.log(TR["cases"][-2][1] / TR["cases"][-3][1]),
                -2: math.log(TR["cases"][-3][1] / TR["cases"][-4][1])}
    hist = {j: np.full(nsim, v) for j, v in obs_hist.items()}
    hist[0] = gC.copy()

    NC = np.zeros(nsim); ND = np.zeros(nsim)
    etaC = rng.normal(0, obs, nsim); etaD = rng.normal(0, obs * 1.15, nsim)
    out = {m: {} for m in ("cases", "deaths")}
    for k in range(1, 5):
        jump = (np.where(rng.random(nsim) < p_up, rng.uniform(0.12, 0.40, nsim), 0.0)
                - np.where(rng.random(nsim) < p_dn, rng.uniform(0.10, 0.30, nsim), 0.0))
        gC = mu + phi * (gC - mu) + rng.normal(0, sig, nsim) + jump
        hist[k] = gC.copy()
        NC += gC
        eC = rng.normal(0, obs, nsim)
        gC_obs, NC_obs = gC + eC - etaC, NC + eC - etaC
        etaC = eC

        src = np.zeros(nsim)
        for l, _ in LAG_P:
            sel = lags == l
            src[sel] = hist[k - l][sel]
        gD = alpha * src + (1 - alpha) * (mu + phi * (gD - mu)) + rng.normal(0, sig * 0.8, nsim)
        ND += gD
        eD = rng.normal(0, obs * 1.15, nsim)
        gD_obs, ND_obs = gD + eD - etaD, ND + eD - etaD
        etaD = eD

        for m, gg, NN, dref in (("cases", gC_obs, NC_obs, d_c), ("deaths", gD_obs, ND_obs, d_d)):
            tN = tau_n0 * math.sqrt(k)
            dev_g, dev_N = gg - dref, NN - k * dref
            ct = (np.abs(dev_g) <= tau_g) & (np.abs(dev_N) <= tN)
            up = (~ct) & ((dev_N > tN) | ((dev_g > tau_g) & (dev_N >= -tN)))
            dn = (~ct) & (~up)
            reac = up & (((gg >= THETA_UP) & (NN >= 0.0)) | (NN >= LVL_UP))
            pdec = dn & (NN <= LVL_DN) & (gg <= THETA_DN)
            plat = (up & ~reac) | (dn & ~pdec)
            out[m][k] = dict(continued_trend=float(ct.mean()), plateau=float(plat.mean()),
                             peak_decline=float(pdec.mean()), reacceleration=float(reac.mean()))
    return out

SIM = simulate()
print("\nforward simulation (base case), DRC:")
for m in ("cases", "deaths"):
    for k in range(1, 5):
        c = SIM[m][k]
        print(f"  {m:6s} +{k}: CT={c['continued_trend']:.3f} "
              f"ANY={c['plateau']+c['peak_decline']+c['reacceleration']:.3f} "
              f"PL={c['plateau']:.3f} PD={c['peak_decline']:.3f} RE={c['reacceleration']:.3f}")

print("\nsensitivity sweeps (any_substantial_change by horizon):")
SENS = {}
sweeps = [
    ("d_ref = 1-week span (the uptick)", dict(d_c=SPAN["cases"][1], d_d=SPAN["deaths"][1])),
    ("d_ref = 2-week span", dict(d_c=SPAN["cases"][2], d_d=SPAN["deaths"][2])),
    ("d_ref = 4-week span (flattest)", dict(d_c=SPAN["cases"][4], d_d=SPAN["deaths"][4])),
    ("d_ref = 3-block slope", dict(d_c=BLK["cases"][3]["slope"], d_d=BLK["deaths"][3]["slope"])),
    ("d_ref = 5-block slope", dict(d_c=BLK["cases"][5]["slope"], d_d=BLK["deaths"][5]["slope"])),
    ("d_ref = 21d Poisson GLM", dict(d_c=7 * FITS["cases"][21]["r_glm"], d_d=7 * FITS["deaths"][21]["r_glm"])),
    ("d_ref = 28d Poisson GLM", dict(d_c=7 * FITS["cases"][28]["r_glm"], d_d=7 * FITS["deaths"][28]["r_glm"])),
    ("mu = -0.02 (weaker control)", dict(mu_c=-0.02)),
    ("mu = -0.08 (stronger control)", dict(mu_c=-0.08)),
    ("mu = 0.00 (no attractor)", dict(mu_c=0.00)),
    ("sigma = 0.13", dict(sig=0.13)),
    ("no jumps", dict(p_up=0.0, p_dn=0.0)),
    ("jumps doubled", dict(p_up=0.12, p_dn=0.14)),
    ("obs noise 0.10", dict(obs=0.10)),
    ("tolerance bands +50%", dict(tau_g=0.135, tau_n0=0.18)),
    ("tolerance bands -33%", dict(tau_g=0.06, tau_n0=0.08)),
    ("s_d halved", dict(s_c=s_cases / 2, s_d=s_deaths / 2)),
    ("death coupling alpha=0.4", dict(alpha=0.4)),
]
for lab, kw in sweeps:
    r = simulate(nsim=80000, seed=11, **kw)
    row = {m: [round(sum(r[m][k][e] for e in ("plateau", "peak_decline", "reacceleration")), 3)
               for k in range(1, 5)] for m in ("cases", "deaths")}
    SENS[lab] = row
    print(f"  {lab:36s} cases {row['cases']}  deaths {row['deaths']}")

# split-detail sweep on the two d_ref extremes, for the reasoning file
print("\nregime split under the two extreme d_ref choices (cases):")
for lab, kw in (("1-week span", dict(d_c=SPAN["cases"][1], d_d=SPAN["deaths"][1])),
                ("4-week span", dict(d_c=SPAN["cases"][4], d_d=SPAN["deaths"][4]))):
    r = simulate(nsim=80000, seed=13, **kw)
    for k in range(1, 5):
        c = r["cases"][k]
        print(f"  {lab:12s} +{k}: CT={c['continued_trend']:.3f} PL={c['plateau']:.3f} "
              f"PD={c['peak_decline']:.3f} RE={c['reacceleration']:.3f}")

# ============================================================================
# 10. UGANDA
# ============================================================================
uga = []
with open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_cases.csv")) as f:
    for row in csv.DictReader(f):
        uga.append((D(row["date"]), int(row["new_confirmed_cases"]), int(row["cumulative_confirmed_cases"])))
UG_ANCHOR, UG_CASES = uga[-1][0], uga[-1][2]
last_case = max(d for d, n, _ in uga if n > 0)
zero_days = (UG_ANCHOR - last_case).days
since_fd = (FORECAST_DATE - last_case).days
snap = {}
with open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_numerical_values.csv")) as f:
    for row in csv.DictReader(f):
        snap[row["date"]] = row
ug = snap[str(UG_ANCHOR)]
with open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_metadata.json")) as f:
    ug_meta = json.load(f)
print(f"\nUganda anchor {UG_ANCHOR}: cum_cases={UG_CASES} deaths={ug['cumulative_deaths']} "
      f"imported={ug['imported_cases']} local={ug['local_cases']} recoveries={ug['recoveries']} "
      f"admissions={ug['current_admissions']} active_contacts={ug['active_contacts_under_follow_up']} "
      f"contacts {ug['contacts_completed_21_day_follow_up']}/{ug['contacts_listed_all_time']} "
      f"tested={ug['total_persons_tested']} screened={ug['travellers_screened']}")
print(f"  last confirmed case {last_case}; observed zero-incidence days to anchor {zero_days}; "
      f"days since last case at forecast_date {since_fd}; dashboard {ug_meta['dashboard_updated_relative']} "
      f"(as of {ug_meta['dashboard_as_of_date']})")

exp_weeks = since_fd / 7.0
lam_wk = 0.5 / exp_weeks           # Jeffreys posterior rate, 0 events in exp_weeks
VIS = 0.75                         # visibility of a real new case in THIS series
print(f"  Jeffreys flare/introduction hazard {lam_wk:.4f}/week over {exp_weeks:.2f} exposure weeks; "
      f"visibility {VIS}")
UG_C, UG_D = {}, {}
for i, hd in enumerate(HORIZONS, 1):
    wks = (hd - FORECAST_DATE).days / 7.0
    p_intro = 1 - math.exp(-lam_wk * (wks + 1.0))    # +1 week of pre-horizon lead-in
    re_ = p_intro * VIS * 0.62
    pl_ = p_intro * VIS * 0.30
    pd_ = 0.010 + 0.003 * (i - 1)
    anyc = re_ + pl_ + pd_
    UG_C[i] = dict(reacceleration=re_, plateau=pl_, peak_decline=pd_, any=anyc,
                   continued_trend=1 - anyc, days_from_anchor=(hd - UG_ANCHOR).days,
                   p_intro=p_intro, days_since_last_case=(hd - last_case).days)
    frac = (0.25, 0.35, 0.42, 0.46)[i - 1]           # P(a death is recorded by the horizon)
    ad = anyc * frac
    UG_D[i] = dict(reacceleration=ad * 0.60, plateau=ad * 0.28, peak_decline=ad * 0.12,
                   any=ad, continued_trend=1 - ad, days_from_anchor=(hd - UG_ANCHOR).days)
    print(f"   +{i} {hd} ({(hd-UG_ANCHOR).days}d from anchor, {(hd-last_case).days}d since last case): "
          f"P(intro)={p_intro:.3f} cases ANY={anyc:.3f} (RE={re_:.3f} PL={pl_:.3f} PD={pd_:.3f}) "
          f"| deaths ANY={ad:.3f}")

# ============================================================================
# 11. DUMP
# ============================================================================
ev = dict(
    forecast_date=str(FORECAST_DATE),
    drc=dict(anchor=str(ANCHOR), weekday=ANCHOR.strftime("%A"), cases=anchor_cases,
             deaths=anchor_deaths, recov=drc[ANCHOR]["recov"], iso=drc[ANCHOR]["iso"],
             last_outcome_row=str(LAST_OUT), last_iso_row=str(LAST_ISO),
             recov_at_last=drc[LAST_OUT]["recov"], iso_at_last=drc[LAST_ISO]["iso"]),
    uganda=dict(anchor=str(UG_ANCHOR), cases=UG_CASES, deaths=int(ug["cumulative_deaths"]),
                imported=int(ug["imported_cases"]), local=int(ug["local_cases"]),
                recoveries=int(ug["recoveries"]), admissions=int(ug["current_admissions"]),
                active_contacts=int(ug["active_contacts_under_follow_up"]),
                last_case=str(last_case), zero_days_to_anchor=zero_days,
                days_since_last_case_fd=since_fd,
                dashboard_staleness=ug_meta["dashboard_updated_relative"],
                lam_week=lam_wk, visibility=VIS),
    mirror=mirror, missing_rows=missing, gaps=gaps,
    horizons=[dict(h=f"+{i+1}", date=str(d), weekday=d.strftime("%A"),
                   days_from_anchor_drc=(d - ANCHOR).days,
                   days_from_anchor_uga=(d - UG_ANCHOR).days) for i, d in enumerate(HORIZONS)],
    despike={k: {str(d): v for d, v in e.items()} for k, e in excess.items()},
    trailing7={k: [(str(d), r) for d, r in TR[k]] for k in TR},
    mirror_trailing7=MIRROR_TR,
    weekly_sunday={k: {str(s): wk[k][s] for s in sorted(wk[k])} for k in wk},
    partial_week={k: dict(rate=part[k][0], ndays=part[k][1]) for k in part},
    fits=FITS, block_slopes=BLK, spans=SPAN, rt=RT, changepoints=CP,
    terminal=TERM, terminal14=TERM14, runs=RUNS, prereg=PREREG,
    diagnostics=dict(iso7=iso, case7=cr_iso, yield_per_bed=[c / i for c, i in zip(cr_iso, iso)],
                     unresolved=unres, outcome_over_case=out7 / cr_out, incremental_cfr=icfr,
                     naive_cfr=anchor_deaths / anchor_cases),
    ref_growth=dict(cases=dict(d=d_cases, s=s_cases, views=views_c),
                    deaths=dict(d=d_deaths, s=s_deaths, views=views_d)),
    params=dict(tau_g=TAU_G, tau_n0=TAU_N0, mu=MU_C, mu_sd=MU_S, phi=PHI, sigma=SIG,
                p_up=P_UP, p_dn=P_DN, obs=OBS, alpha=ALPHA, lag=LAG_P,
                gi_mean=GI_MEAN, gi_sd=GI_SD),
    sim=SIM, sensitivity=SENS, uganda_cases=UG_C, uganda_deaths=UG_D,
)
with open(OUT_JSON, "w") as f:
    json.dump(ev, f, indent=1, default=str)
print("\nwrote", OUT_JSON)
