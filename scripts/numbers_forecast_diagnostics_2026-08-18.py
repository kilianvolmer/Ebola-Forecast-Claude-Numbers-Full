#!/usr/bin/env python3
"""
Diagnostics for the 2026-08-18 four-week count forecast, 2026 Bundibugyo EVD outbreak.

Reads ONLY data/processed/ (plus the previous forecast CSV, for back-testing) and
prints every quantity the reasoning file quotes.  No web figures are used here.

Run:  python3 scripts/numbers_forecast_diagnostics_2026-08-18.py
"""

import csv
import json
import math
import os
from datetime import date, timedelta

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRC_CSV = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
DRC_META = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily_metadata.json")
UG_CASES = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_cases.csv")
UG_VALS = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_numerical_values.csv")
UG_META = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_metadata.json")
PREV_FC = os.path.join(ROOT, "forecasts", "numbers", "2026-08-11_full.csv")

FORECAST_DATE = date(2026, 8, 18)


def d(s):
    y, m, dd = s.split("-")
    return date(int(y), int(m), int(dd))


def sep(t):
    print("\n" + "=" * 78)
    print(t)
    print("=" * 78)


# ------------------------------------------------------------------ 1. load raw
rows = []
with open(DRC_CSV) as f:
    for r in csv.DictReader(f):
        rows.append(r)
raw = []
for r in rows:
    dt = d(r["date"])
    def g(k):
        v = r[k].strip()
        return int(v) if v else None
    raw.append(dict(date=dt,
                    cases=g("national_cumulative_confirmed_cases"),
                    deaths=g("national_cumulative_confirmed_deaths"),
                    rec=g("national_cumulative_recovered_cases"),
                    susp=g("national_cumulative_suspected_cases"),
                    iso=g("national_suspected_cases_in_isolation"),
                    inv=g("national_suspected_cases_under_investigation")))
raw.sort(key=lambda x: x["date"])

sep("1. RAW LEDGER, last 20 rows as stored")
for r in raw[-20:]:
    print(f"   {r['date']}  cases={r['cases']}  deaths={r['deaths']}  rec={r['rec']}  "
          f"iso={r['iso']}  inv={r['inv']}")

# ------------------------------------------------- 2. data-quality screen
sep("2. DATA-QUALITY SCREEN")

# (a) non-monotone / deaths>cases rows
bad = []
prev_c = prev_d = -1
for r in raw:
    if r["cases"] is None or r["deaths"] is None:
        continue
    flag = []
    if r["cases"] < prev_c:
        flag.append("cases decrease")
    if r["deaths"] > r["cases"]:
        flag.append("deaths>cases")
    if flag:
        bad.append((r["date"], r["cases"], r["deaths"], ";".join(flag)))
    else:
        prev_c, prev_d = r["cases"], r["deaths"]
print("   rows failing monotonicity / deaths<=cases:")
for b in bad:
    print("     ", b)

# (b) the 08-12..08-14 deaths/recovered column swap
print("\n   deaths-column coherence around 2026-08-11 .. 2026-08-15 (as stored):")
for r in raw:
    if date(2026, 8, 10) <= r["date"] <= date(2026, 8, 15):
        print(f"     {r['date']}  cases={r['cases']}  deaths_stored={r['deaths']}  rec_stored={r['rec']}")
print("""
   2026-08-12/13/14 store deaths = 634/749/777 and recovered = 2184/2214/2272.
   Deaths are 2128 on 08-11 and 2325 on 08-15, so the 2184/2214/2272 slot is the
   monotone deaths series and the two columns are transposed on those three rows.
   Swapped-in daily increments and their within-step CFR:""")
swap = {date(2026, 8, 12): 2184, date(2026, 8, 13): 2214, date(2026, 8, 14): 2272}
prev = (date(2026, 8, 11), 4566, 2128)
for dt, cc, dd_ in ((date(2026, 8, 12), 4665, 2184), (date(2026, 8, 13), 4727, 2214),
                    (date(2026, 8, 14), 4843, 2272), (date(2026, 8, 15), 4945, 2325)):
    dc, dd2 = cc - prev[1], dd_ - prev[2]
    print(f"     {dt}  +{dc:>4d} cases  +{dd2:>3d} deaths   step CFR {dd2/dc:.3f}")
    prev = (dt, cc, dd_)
print("   (recovered on those 3 rows is left UNUSED: 634/749/777 is incoherent with"
      "\n    918 on 08-11 and 1040 on 08-15, so only the deaths half of the swap is adopted.)")

# ------------------------------------------------------ 3. clean series
DROP = {date(2026, 8, 6)}
clean = []
for r in raw:
    if r["date"] in DROP:
        continue
    c, dd_ = r["cases"], r["deaths"]
    if r["date"] in swap:
        dd_ = swap[r["date"]]
    if c is None or dd_ is None:
        continue
    clean.append((r["date"], c, dd_))
clean.sort()
ANCHOR_DATE, ANCHOR_C, ANCHOR_D = clean[-1]
sep("3. CLEAN CONFIRMED SERIES")
print(f"   n = {len(clean)} rows, {clean[0][0]} .. {clean[-1][0]}")
print(f"   ANCHOR  {ANCHOR_DATE}  cases={ANCHOR_C}  deaths={ANCHOR_D}  "
      f"naive cumulative CFR = {ANCHOR_D/ANCHOR_C:.4f}")
mono = all(clean[i][1] >= clean[i - 1][1] and clean[i][2] >= clean[i - 1][2]
           for i in range(1, len(clean)))
print(f"   monotone after cleaning: {mono}")

# daily series with gaps spread evenly
byd = {dt: (c, dd_) for dt, c, dd_ in clean}
start, end = clean[0][0], clean[-1][0]
days, inc_c, inc_d = [], [], []
prev_dt, prev_c, prev_d = clean[0]
for dt, c, dd_ in clean[1:]:
    n = (dt - prev_dt).days
    for j in range(n):
        days.append(prev_dt + timedelta(days=j + 1))
        inc_c.append((c - prev_c) / n)
        inc_d.append((dd_ - prev_d) / n)
    prev_dt, prev_c, prev_d = dt, c, dd_
days = np.array(days)
inc_c = np.array(inc_c, float)
inc_d = np.array(inc_d, float)

# ------------------------------------------------------ 4. de-spike
sep("4. OUTLIER / BULK-RECLASSIFICATION SCREEN on daily increments")
print("   rule: increment > 3x the +-4-day local median AND excess > 100")
desp_c, desp_d = inc_c.copy(), inc_d.copy()
flag_rows = []
for i in range(len(days)):
    lo, hi = max(0, i - 4), min(len(days), i + 5)
    loc = np.median(np.concatenate([inc_c[lo:i], inc_c[i + 1:hi]]))
    if inc_c[i] > 3 * loc and inc_c[i] - loc > 100:
        flag_rows.append((days[i], inc_c[i], inc_d[i], loc))
for dt, a, b, loc in flag_rows:
    print(f"   FLAG {dt}  +{a:.0f} cases / +{b:.0f} deaths   local median {loc:.1f}")
# de-spike flagged days down to the local median, record the excess
excess_c = excess_d = 0.0
for dt, a, b, loc in flag_rows:
    i = int(np.where(days == dt)[0][0])
    locd = np.median(np.concatenate([inc_d[max(0, i - 4):i], inc_d[i + 1:i + 5]]))
    excess_c += a - loc
    excess_d += b - locd
    desp_c[i], desp_d[i] = loc, locd
    print(f"        de-spiked to {loc:.1f} cases / {locd:.1f} deaths; "
          f"excess {a-loc:.0f} / {b-locd:.0f}; within-step CFR {(b-locd)/(a-loc):.3f}")
print(f"   total excess removed: {excess_c:.0f} cases / {excess_d:.0f} deaths")
print(f"   days since the last flagged dump: {(ANCHOR_DATE - flag_rows[-1][0]).days}")

# near-miss check on 2026-08-09
i9 = int(np.where(days == date(2026, 8, 9))[0][0])
loc9 = np.median(np.concatenate([inc_c[i9 - 4:i9], inc_c[i9 + 1:i9 + 5]]))
print(f"\n   near-miss check 2026-08-09: +{inc_c[i9]:.0f} cases, local median {loc9:.1f}, "
      f"ratio {inc_c[i9]/loc9:.2f} (<3), excess {inc_c[i9]-loc9:.0f} (>100) -> NOT flagged")

# ------------------------------------------------------ 5. weekly aggregation
sep("5. WEEKLY (Sunday week-ending) DE-SPIKED TOTALS")


def week_end(dt):
    # Sunday-ending week containing dt
    return dt + timedelta(days=(6 - dt.weekday()) % 7)


wk_c, wk_d, wk_n = {}, {}, {}
for i, dt in enumerate(days):
    w = week_end(dt)
    wk_c[w] = wk_c.get(w, 0.0) + desp_c[i]
    wk_d[w] = wk_d.get(w, 0.0) + desp_d[i]
    wk_n[w] = wk_n.get(w, 0) + 1
ws = sorted(wk_c)
print("   week_end      days  cases   deaths   ratio_c  ratio_d   incCFR")
prevc = prevd = None
for w in ws:
    rc = wk_c[w] / prevc if prevc else float("nan")
    rd = wk_d[w] / prevd if prevd else float("nan")
    tag = "" if wk_n[w] == 7 else f"  <- {wk_n[w]}/7 days observed"
    print(f"   {w}   {wk_n[w]}    {wk_c[w]:7.1f} {wk_d[w]:7.1f}   {rc:6.3f}  {rd:6.3f}   "
          f"{wk_d[w]/max(wk_c[w],1e-9):.3f}{tag}")
    prevc, prevd = wk_c[w], wk_d[w]

full = [w for w in ws if wk_n[w] == 7]
print("\n   last 6 FULL weeks, case ratios:",
      [round(wk_c[full[i]] / wk_c[full[i - 1]], 3) for i in range(-5, 0)])
print("   last 6 FULL weeks, death ratios:",
      [round(wk_d[full[i]] / wk_d[full[i - 1]], 3) for i in range(-5, 0)])

# 7-day-equivalent of the partial current week
w_last = ws[-1]
if wk_n[w_last] < 7:
    eq = wk_c[w_last] * 7 / wk_n[w_last]
    eqd = wk_d[w_last] * 7 / wk_n[w_last]
    print(f"\n   partial week ending {w_last}: {wk_n[w_last]} days, {wk_c[w_last]:.0f} cases / "
          f"{wk_d[w_last]:.0f} deaths -> 7-day-equivalent {eq:.1f} / {eqd:.1f}"
          f"  (ratio on previous full week {eq/wk_c[full[-1]]:.3f} / {eqd/wk_d[full[-1]]:.3f})")

# ------------------------------------------------------ 6. hard segment reads
sep("6. HARD SEGMENT READS (reported cumulative endpoints only, no interpolation)")
segs = [(date(2026, 7, 11), date(2026, 7, 18)), (date(2026, 7, 18), date(2026, 7, 25)),
        (date(2026, 7, 25), date(2026, 8, 1)), (date(2026, 8, 1), date(2026, 8, 8)),
        (date(2026, 8, 8), date(2026, 8, 15)),
        (date(2026, 8, 4), date(2026, 8, 9)), (date(2026, 8, 9), date(2026, 8, 15)),
        (date(2026, 8, 11), date(2026, 8, 15))]
for a, b in segs:
    ca, da_ = byd[a][0], swap.get(a, byd[a][1])
    cb, db = byd[b][0], swap.get(b, byd[b][1])
    n = (b - a).days
    print(f"   {a} -> {b}  {n:2d} d  +{cb-ca:4d} cases (+{db-da_:3d} deaths)  "
          f"= {(cb-ca)/n:6.2f} / {(db-da_)/n:5.2f} per day   incCFR {(db-da_)/(cb-ca):.3f}")

print("\n   non-overlapping 5/6-day blocks back from the anchor (de-spiked where flagged):")
blocks = [(date(2026, 7, 15), date(2026, 7, 20)), (date(2026, 7, 20), date(2026, 7, 25)),
          (date(2026, 7, 25), date(2026, 7, 30)), (date(2026, 7, 30), date(2026, 8, 4)),
          (date(2026, 8, 4), date(2026, 8, 9)), (date(2026, 8, 9), date(2026, 8, 15))]
for a, b in blocks:
    ia = int(np.where(days == a + timedelta(days=1))[0][0])
    ib = int(np.where(days == b)[0][0])
    tot = desp_c[ia:ib + 1].sum()
    totd = desp_d[ia:ib + 1].sum()
    n = (b - a).days
    print(f"   {a} -> {b}  {n} d   {tot:6.1f} cases = {tot/n:6.2f}/day   "
          f"{totd:6.1f} deaths = {totd/n:5.2f}/day")

# ------------------------------------------------------ 7. log-linear growth
sep("7. LOG-LINEAR GROWTH r ON DE-SPIKED DAILY INCIDENCE (windows ending at anchor)")
print("   window   r/day      se       x/week    R (gamma GI 15.3+-9.3)")
a_gi, b_gi = (15.3 / 9.3) ** 2, 15.3 / 9.3 ** 2
fits = {}
for W in (7, 10, 14, 21, 28, 42):
    y = desp_c[-W:]
    x = np.arange(W, dtype=float)
    m = y > 0
    if m.sum() < 3:
        continue
    coef, cov = np.polyfit(x[m], np.log(y[m]), 1, cov=True)
    r, se = coef[0], math.sqrt(cov[0, 0])
    lvl = math.exp(np.polyval(coef, W - 1))
    R = (1 + r / b_gi) ** a_gi if 1 + r / b_gi > 0 else float("nan")
    fits[W] = (r, se, lvl)
    print(f"   {W:3d} d   {r:+.4f}  {se:.4f}   {math.exp(7*r):.3f}   {R:.2f}    "
          f"fitted level at anchor {lvl:.2f}/day")

print("\n   trailing means of de-spiked daily incidence (cases/day):")
for W in (3, 5, 7, 10, 14, 21, 28):
    print(f"     trailing-{W:<3d} {desp_c[-W:].mean():6.2f}   deaths {desp_d[-W:].mean():5.2f}")

# ------------------------------------------------------ 8. CFR
sep("8. CFR READS")
print(f"   naive cumulative CFR at anchor            {ANCHOR_D/ANCHOR_C:.4f}")
rec_last = [r for r in raw if r["rec"] is not None and r["date"] == ANCHOR_DATE]
if rec_last:
    R_ = rec_last[0]["rec"]
    print(f"   CFR among RESOLVED (deaths/(deaths+rec))  {ANCHOR_D/(ANCHOR_D+R_):.4f}   "
          f"(recovered = {R_})")
print("   de-spiked weekly incremental CFR, full weeks:")
for w in full[-8:]:
    print(f"     {w}   {wk_d[w]/wk_c[w]:.3f}")
for W in (7, 14, 21, 28):
    print(f"   trailing-{W:<3d} incremental CFR {desp_d[-W:].sum()/desp_c[-W:].sum():.4f}")

# lag structure on complete weeks
cw = [w for w in full]
cc = np.array([wk_c[w] for w in cw])
cd = np.array([wk_d[w] for w in cw])
print("\n   corr(log weekly deaths, log weekly cases) by lag, and pooled incremental CFR:")
for L in (0, 1, 2):
    if L == 0:
        a, b = cc, cd
    else:
        a, b = cc[:-L], cd[L:]
    print(f"     lag {L} wk: corr {np.corrcoef(np.log(a), np.log(b))[0,1]:.4f}   "
          f"pooled CFR {b.sum()/a.sum():.3f}   (n={len(a)})")

# ------------------------------------------------------ 9. dispersion
sep("9. COUNT DISPERSION (negative-binomial k) on consecutive-day de-spiked increments")
for W, lab in ((28, "last 28 d"), (21, "last 21 d")):
    idx = [i for i in range(len(days) - W, len(days))
           if i > 0 and (days[i] - days[i - 1]).days == 1]
    # only use days that are genuine single-day reported increments (no gap spreading)
    genuine = []
    obs_dates = {dt for dt, _, _ in clean}
    for i in range(len(days) - W, len(days)):
        if days[i] in obs_dates and days[i] - timedelta(days=1) in obs_dates:
            genuine.append(i)
    for nm, arr in (("cases", desp_c), ("deaths", desp_d)):
        v = arr[genuine]
        mu, var = v.mean(), v.var(ddof=1)
        k = mu * mu / max(var - mu, 1e-9)
        print(f"   {lab} {nm:<7s} n={len(v):2d}  mean {mu:6.2f}  var {var:8.2f}  "
              f"var/mean {var/mu:5.2f}  k_daily {k:6.2f}")

# sd of log weekly totals about a 3-week centred trend
lw = np.log(np.array([wk_c[w] for w in full]))
resid = [lw[i] - np.mean(lw[i - 1:i + 2]) for i in range(1, len(lw) - 1)]
print(f"   sd of log weekly de-spiked totals about a 3-week centred mean: {np.std(resid, ddof=1):.4f}")

# ------------------------------------------------------ 10. staleness
sep("10. REPORTING STALENESS (age of the newest usable record, last 42 calendar days)")
obs = sorted({dt for dt, _, _ in clean})
ages = []
for j in range(42):
    day = ANCHOR_DATE - timedelta(days=j)
    a = min((day - o).days for o in obs if o <= day)
    ages.append(a)
ages = np.array(ages)
vals, cnts = np.unique(ages, return_counts=True)
print("   age(days):", dict(zip(vals.tolist(), (cnts / len(ages)).round(3).tolist())))
print(f"   mean age {ages.mean():.3f} d")
sun = [((ANCHOR_DATE - timedelta(days=j)), a) for j, a in enumerate(ages)
       if (ANCHOR_DATE - timedelta(days=j)).weekday() == 6]
print(f"   Sundays only: n={len(sun)}, mean age {np.mean([a for _, a in sun]):.3f} d, "
      f"ages {[a for _, a in sun]}")

# ------------------------------------------------------ 11. leading indicators
sep("11. LEADING / CAPACITY INDICATORS")
for key, lab in (("iso", "suspected in isolation (stock)"), ("rec", "recovered (cum)"),
                 ("inv", "suspected under investigation (backlog)"),
                 ("susp", "suspected cases (daily inflow)")):
    pts = [(r["date"], r[key]) for r in raw if r[key] is not None
           and r["date"] >= date(2026, 7, 18) and r["date"] not in DROP]
    if key == "rec":
        pts = [(dt, v) for dt, v in pts if dt not in swap]
    print(f"   {lab}: " + "  ".join(f"{dt}={v}" for dt, v in pts[-9:]))
rec_pts = [(r["date"], r["rec"]) for r in raw if r["rec"] is not None
           and r["date"] not in DROP and r["date"] not in swap]
if len(rec_pts) >= 2:
    (d1, v1), (d0, v0) = rec_pts[-1], rec_pts[-3]
    print(f"   recoveries {d0}={v0} -> {d1}={v1}: {(v1-v0)/((d1-d0).days):.2f}/day")

# ------------------------------------------------------ 12. back-test
sep("12. BACK-TEST of forecasts/numbers/2026-08-11_full.csv (+1 = 2026-08-16)")
prev_rows = list(csv.DictReader(open(PREV_FC)))
# nowcast 08-16 from the anchor at the trailing-7 de-spiked rate
rate7_c, rate7_d = desp_c[-7:].mean(), desp_d[-7:].mean()
est16_c = ANCHOR_C + rate7_c
est16_d = ANCHOR_D + rate7_d
print(f"   observed 2026-08-15: {ANCHOR_C} cases / {ANCHOR_D} deaths (hard floor for 08-16)")
print(f"   nowcast 2026-08-16 at the trailing-7 rate ({rate7_c:.1f}/{rate7_d:.1f} per day): "
      f"{est16_c:.0f} / {est16_d:.0f}")
for r in prev_rows:
    if r["country"] == "DRC" and r["horizon"] == "+1" and r["type"] == "cumulative":
        act = est16_c if r["metric"] == "cases" else est16_d
        m, l50, h50, l90, h90 = (int(r[k]) for k in ("median", "lo50", "hi50", "lo90", "hi90"))
        print(f"   {r['metric']:<7s} forecast {m} [{l50}-{h50}] ({l90}-{h90})  vs est actual "
              f"{act:.0f}   error {act-m:+.0f} ({(act-m)/m*100:+.1f}%)   "
              f"in50={l50<=act<=h50}  in90={l90<=act<=h90}")
# increment view: 08-08 -> 08-15 realised vs the +1 (8-day) new median
real_c = ANCHOR_C - byd[date(2026, 8, 8)][0]
real_d = ANCHOR_D - byd[date(2026, 8, 8)][1]
print(f"\n   realised 7-day increment 08-08 -> 08-15: +{real_c} cases / +{real_d} deaths")
for r in prev_rows:
    if r["country"] == "DRC" and r["horizon"] == "+1" and r["type"] == "new":
        m = int(r["median"])
        act = (real_c if r["metric"] == "cases" else real_d) * 8 / 7
        print(f"   {r['metric']:<7s} new-median {m} over 8 d  vs realised 8-day-equivalent "
              f"{act:.0f}   realised/forecast {act/m:.3f}")

# ------------------------------------------------------ 13. Uganda
sep("13. UGANDA")
ug = list(csv.DictReader(open(UG_CASES)))
snap = list(csv.DictReader(open(UG_VALS)))
meta = json.load(open(UG_META))
print(f"   cases csv rows {len(ug)}, {ug[0]['date']} .. {ug[-1]['date']}, "
      f"cumulative {ug[-1]['cumulative_confirmed_cases']}")
last_case = max(d(r["date"]) for r in ug if int(r["new_confirmed_cases"]) > 0)
print(f"   last new confirmed case {last_case}; "
      f"{(d(ug[-1]['date'])-last_case).days} zero days to the series end; "
      f"{(FORECAST_DATE-last_case).days} days to forecast_date")
print(f"   42-day rule expiry: {last_case + timedelta(days=42)}")
print(f"   snapshot dates: {[r['date'] for r in snap]}")
print(f"   snapshot last: cum cases {snap[-1]['cumulative_confirmed_cases']}, "
      f"deaths {snap[-1]['cumulative_deaths']}, admissions {snap[-1]['current_admissions']}, "
      f"active contacts {snap[-1]['active_contacts_under_follow_up']}, "
      f"imported {snap[-1]['imported_cases']}, local {snap[-1]['local_cases']}, "
      f"recoveries {snap[-1]['recoveries']}, tested {snap[-1]['total_persons_tested']}")
print(f"   metadata: as_of {meta['dashboard_as_of_date']}, "
      f"updated_relative '{meta['dashboard_updated_relative']}', rows {meta['case_series_rows']}")

# DRC exposure for the importation hazard
c_0621 = byd[date(2026, 6, 21)][0]
print(f"\n   phase-1 (2026-05-14 -> 2026-06-21): DRC {c_0621 - clean[0][1]} confirmed, "
      f"Uganda 20 -> rate {20/(c_0621-clean[0][1]):.5f} per source case")
phase2 = ANCHOR_C - c_0621
print(f"   phase-2 (2026-06-21 -> {ANCHOR_DATE}): DRC {phase2} confirmed, Uganda 0")
print(f"     Jeffreys Gamma(0.5, {phase2}): mean {0.5/phase2:.3e}, "
      f"median {np.quantile(np.random.default_rng(1).gamma(0.5, 1/phase2, 400000), 0.5):.3e}, "
      f"95th {np.quantile(np.random.default_rng(1).gamma(0.5, 1/phase2, 400000), 0.95):.3e}")
print(f"     rule of three 3/{phase2} = {3/phase2:.3e}")
c_0728 = byd[date(2026, 7, 27)][0] + (byd[date(2026, 7, 30)][0] - byd[date(2026, 7, 27)][0]) / 3
print(f"   DRC cumulative interpolated at 2026-07-28 = {c_0728:.0f}; "
      f"fixed exposure 07-28 -> {ANCHOR_DATE} = {ANCHOR_C - c_0728:.0f} confirmed cases")

# ------------------------------------------------------ 14. horizons
sep("14. HORIZONS")
h = FORECAST_DATE
H = []
while len(H) < 4:
    if h.weekday() == 6 and h >= FORECAST_DATE:
        H.append(h)
    h += timedelta(days=1)
for k, hd in enumerate(H):
    print(f"   +{k+1}  {hd} ({hd.strftime('%A')})  days_from_anchor DRC "
          f"{(hd-ANCHOR_DATE).days}, Uganda {(hd-date(2026,7,28)).days}")

sep("14b. DAY-OF-WEEK EFFECT on genuinely observed single-day reported increments")
obs_dates = {dt for dt, _, _ in clean}
dow = {i: [] for i in range(7)}
for i, dt in enumerate(days):
    if dt in obs_dates and dt - timedelta(days=1) in obs_dates and dt >= date(2026, 6, 20):
        dow[dt.weekday()].append(desp_c[i])
names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
allv = np.concatenate([np.array(v) for v in dow.values() if v])
print(f"   overall mean of single-day increments since 2026-06-20: {allv.mean():.2f} (n={len(allv)})")
for k in range(7):
    v = np.array(dow[k])
    if len(v):
        print(f"   {names[k]}  n={len(v):2d}  mean {v.mean():6.2f}  ratio to overall {v.mean()/allv.mean():.3f}"
              + ("   values " + str([int(x) for x in v]) if k == 6 else ""))
sun_ratio = np.array(dow[6]).mean() / allv.mean()
sun_ratio_ex = np.array([x for x in dow[6] if x < 150]).mean() / allv.mean()
last6 = byd[date(2026, 8, 15)][0] - byd[date(2026, 8, 9)][0]
print(f"\n   week ending 2026-08-16: 6 observed days = {last6} cases.")
print(f"   Sunday factor {sun_ratio:.3f} (all Sundays) / {sun_ratio_ex:.3f} (excluding the 08-09 spike)")
for lab, f_ in (("flat 7/6 scaling", 7 / 6), ("Sunday-factor all", 1 + sun_ratio / 6),
                ("Sunday-factor ex-spike", 1 + sun_ratio_ex / 6)):
    print(f"     {lab:<24s} -> week total {last6*f_:6.1f}  "
          f"ratio on the 579 week ending 08-09 {last6*f_/579:.3f}")

sep("14c. 11-DAY NON-OVERLAPPING BLOCKS (span the 08-05..08-07 reporting hole cleanly)")
b11 = [(date(2026, 7, 2), date(2026, 7, 13)), (date(2026, 7, 13), date(2026, 7, 24)),
       (date(2026, 7, 24), date(2026, 8, 4)), (date(2026, 8, 4), date(2026, 8, 15))]
rates = []
for a, b in b11:
    ia = int(np.where(days == a + timedelta(days=1))[0][0])
    ib = int(np.where(days == b)[0][0])
    tot, totd = desp_c[ia:ib + 1].sum(), desp_d[ia:ib + 1].sum()
    rates.append(tot / 11)
    print(f"   {a} -> {b}   {tot:6.1f} cases = {tot/11:6.2f}/day   "
          f"{totd:6.1f} deaths = {totd/11:5.2f}/day   incCFR {totd/tot:.3f}")
for i in range(1, len(rates)):
    print(f"   block ratio {i}: {rates[i]/rates[i-1]:.3f}  -> r = {math.log(rates[i]/rates[i-1])/11:+.5f}/day")
xr = np.arange(len(rates), dtype=float) * 11
cf = np.polyfit(xr, np.log(rates), 1)
print(f"   log-linear fit across the four 11-day blocks: r = {cf[0]:+.5f}/day "
      f"(x{math.exp(7*cf[0]):.3f}/week), level at the anchor "
      f"{math.exp(np.polyval(cf, xr[-1] + 5.5)):.2f}/day")

sep("14d. SENSITIVITY: drop 08-12..08-14 deaths entirely instead of un-swapping them")
alt = [(dt, c, dd_) for dt, c, dd_ in clean if dt not in swap]
for W in (7, 14, 21):
    a = alt[-1][0] - timedelta(days=W)
    ca = [x for x in alt if x[0] <= a][-1]
    print(f"   {ca[0]} -> {alt[-1][0]}  ({(alt[-1][0]-ca[0]).days} d)  "
          f"+{alt[-1][1]-ca[1]} cases / +{alt[-1][2]-ca[2]} deaths  "
          f"= {(alt[-1][1]-ca[1])/(alt[-1][0]-ca[0]).days:.2f} / "
          f"{(alt[-1][2]-ca[2])/(alt[-1][0]-ca[0]).days:.2f} per day  "
          f"incCFR {(alt[-1][2]-ca[2])/(alt[-1][1]-ca[1]):.3f}")
print("   -> the un-swap only redistributes deaths WITHIN 08-11..08-15; both anchor")
print("      endpoints (2128 on 08-11, 2325 on 08-15) are stored in unambiguous rows,")
print("      so no segment/weekly read used below depends on the swap.")

sep("15. SCENARIO SCALE CHECK: cumulative cases at +4 (29 days from anchor)")
for lab, rate in (("flat at trailing-3 ", desp_c[-3:].mean()),
                  ("flat at trailing-7 ", desp_c[-7:].mean()),
                  ("flat at trailing-14", desp_c[-14:].mean()),
                  ("flat at trailing-21", desp_c[-21:].mean()),
                  ("flat at the last 6-day block", (byd[date(2026,8,15)][0]-byd[date(2026,8,9)][0])/6)):
    print(f"   {lab:<32s} {rate:6.2f}/day -> {ANCHOR_C + 29*rate:7.0f}")
for lab, r in (("r=-0.03/d", -0.03), ("r=-0.02/d", -0.02), ("r=-0.01/d", -0.01),
               ("r= 0.00/d", 0.0), ("r=+0.01/d", 0.01), ("r=+0.02/d", 0.02)):
    I0 = desp_c[-7:].mean()
    tot = sum(I0 * math.exp(r * t) * 0.25 for t in np.arange(0.125, 29, 0.25))
    print(f"   I0=trailing-7 {I0:.1f}/day, {lab} -> +{tot:6.0f} = {ANCHOR_C+tot:7.0f}")
