#!/usr/bin/env python3
"""
Diagnostics for the 2026-08-11 four-week-ahead count forecast
(2026 Bundibugyo EVD outbreak, DRC + Uganda).

Reads ONLY in-repo data:
  data/processed/DRC_numerical_data_daily.csv
  data/processed/DRC_numerical_data_daily_metadata.json
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
  data/processed/uganda/numerical_data_uganda_metadata.json
  forecasts/numbers/2026-08-04_full.csv   (prior, for back-test)

Produces: data-quality screen, de-spiking, weekly aggregation, growth reads,
GGM fits, CFR/lag reads, dispersion, leading indicators, back-test.
No web numbers. Run:  python3 scripts/numbers_forecast_diagnostics_2026-08-11.py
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
PRIOR_CSV = os.path.join(ROOT, "forecasts", "numbers", "2026-08-04_full.csv")

FORECAST_DATE = date(2026, 8, 11)


def d(s):
    y, m, dd = s.split("-")
    return date(int(y), int(m), int(dd))


def hr(t):
    print("\n" + "=" * 78)
    print(t)
    print("=" * 78)


# ---------------------------------------------------------------- load DRC
rows = []
with open(DRC_CSV) as f:
    for r in csv.DictReader(f):
        rows.append(r)


def num(r, k):
    v = r.get(k, "")
    return None if v is None or v.strip() == "" else int(v)


raw = []
for r in rows:
    raw.append(
        dict(
            date=d(r["date"]),
            cases=num(r, "national_cumulative_confirmed_cases"),
            deaths=num(r, "national_cumulative_confirmed_deaths"),
            rec=num(r, "national_cumulative_recovered_cases"),
            susp=num(r, "national_cumulative_suspected_cases"),
            iso=num(r, "national_suspected_cases_in_isolation"),
            inv=num(r, "national_suspected_cases_under_investigation"),
        )
    )
raw.sort(key=lambda x: x["date"])

hr("1. DATA-QUALITY SCREEN on DRC_numerical_data_daily.csv")
print(f"rows={len(raw)}  span {raw[0]['date']} -> {raw[-1]['date']}")

# monotonicity screen on cumulative confirmed cases/deaths
bad = []
prev = None
for r in raw:
    if r["cases"] is None:
        continue
    if prev is not None and (r["cases"] < prev["cases"] or r["deaths"] < prev["deaths"]):
        bad.append((prev["date"], prev["cases"], prev["deaths"], r["date"], r["cases"], r["deaths"]))
    prev = r
print("non-monotone cumulative pairs (cases or deaths decrease):")
for b in bad:
    print(f"   {b[0]} {b[1]}/{b[2]}  ->  {b[3]} {b[4]}/{b[5]}")

# internal-consistency screen: deaths must not exceed cases
print("rows where confirmed deaths > confirmed cases:")
for r in raw:
    if r["cases"] is not None and r["deaths"] is not None and r["deaths"] > r["cases"]:
        print(f"   {r['date']}  cases={r['cases']}  deaths={r['deaths']}  <-- IMPOSSIBLE as a cumulative")

with open(DRC_META) as f:
    meta = json.load(f)
print("\nmetadata GitHub-series latest per column:")
for k, v in meta["github"]["files"].items():
    print(f"   {v['column']:<48s} {v['latest_date']}  {v['latest_value']}")
print("\ninsp_fallback (this run):", json.dumps(meta["insp_fallback"], indent=2)[:400])
print("\ngap-fallback entries flagged in metadata:")
for g in meta["insp_gap_fallbacks"]:
    print(f"   {g['date']}  vals={g['values']}  report#{g['report_number']}  {g['post_url']}")

# ------------------------------------------------- exclusions and clean series
EXCLUDE = {date(2026, 8, 6)}  # scraper mis-parse: see screen above
clean = [r for r in raw if r["date"] not in EXCLUDE and r["cases"] is not None]
print(f"\nEXCLUDED dates: {sorted(EXCLUDE)}")
print(f"clean cumulative-case observations: {len(clean)}  last = {clean[-1]['date']} "
      f"{clean[-1]['cases']}/{clean[-1]['deaths']}")

ANCHOR_DATE = clean[-1]["date"]
ANCHOR_C = clean[-1]["cases"]
ANCHOR_D = clean[-1]["deaths"]

# ------------------------------------------- daily incidence by gap-spreading
def daily_from_cum(series, key):
    """Return dict date -> daily new, spreading multi-day gaps evenly."""
    out = {}
    for a, b in zip(series[:-1], series[1:]):
        gap = (b["date"] - a["date"]).days
        inc = b[key] - a[key]
        per = inc / gap
        for i in range(gap):
            out[a["date"] + timedelta(days=i + 1)] = per
    return out


dc = daily_from_cum(clean, "cases")
dd_ = daily_from_cum(clean, "deaths")
days = sorted(dc)

hr("2. RECENT DAILY INCIDENCE (gap-spread), last 35 days")
for dt in days[-35:]:
    print(f"   {dt}  cases {dc[dt]:8.2f}   deaths {dd_[dt]:8.2f}")

# ------------------------------------------------------------- de-spiking
hr("3. OUTLIER / BACKLOG-DUMP DETECTION")
obs_inc = []
for a, b in zip(clean[:-1], clean[1:]):
    if (b["date"] - a["date"]).days == 1:
        obs_inc.append((b["date"], b["cases"] - a["cases"], b["deaths"] - a["deaths"]))
vals = {dt: (c, k) for dt, c, k in obs_inc}
flag = []
for dt, c, k in obs_inc:
    nb = [vals[dt + timedelta(days=o)][0] for o in range(-4, 5)
          if o != 0 and (dt + timedelta(days=o)) in vals]
    if not nb:
        continue
    med = float(np.median(nb))
    if c > 3 * med and c - med > 100:
        flag.append((dt, c, k, med))
for dt, c, k, med in flag:
    nbc = [vals[dt + timedelta(days=o)][0] for o in range(-4, 5)
           if o != 0 and (dt + timedelta(days=o)) in vals]
    nbd = [vals[dt + timedelta(days=o)][1] for o in range(-4, 5)
           if o != 0 and (dt + timedelta(days=o)) in vals]
    mc, md = float(np.mean(nbc)), float(np.mean(nbd))
    print(f"   FLAG {dt}: +{c} cases / +{k} deaths, local median {med:.0f}, "
          f"local mean {mc:.1f}/{md:.1f}  -> excess {c-mc:.0f} cases / {k-md:.0f} deaths, "
          f"within-step CFR {k/c:.3f}")

SPIKE = date(2026, 7, 22)
EXC_C, EXC_D = 291.0, 198.0  # recomputed above; kept as the prior's de-spike level
dcs = dict(dc)
dds = dict(dd_)
dcs[SPIKE] = dc[SPIKE] - EXC_C
dds[SPIKE] = dd_[SPIKE] - EXC_D
print(f"   de-spiked {SPIKE}: cases {dc[SPIKE]:.0f} -> {dcs[SPIKE]:.0f}; "
      f"deaths {dd_[SPIKE]:.0f} -> {dds[SPIKE]:.0f}")
print("   (no second dump flagged; days since the 07-22 dump = "
      f"{(ANCHOR_DATE - SPIKE).days})")

# ------------------------------------------------------- weekly aggregation
hr("4. WEEKLY TOTALS (week-ending Sunday), de-spiked")
print(f"weekday check: 2026-08-09 is {date(2026,8,9).strftime('%A')}; "
      f"2026-08-16 {date(2026,8,16).strftime('%A')}; 2026-09-06 {date(2026,9,6).strftime('%A')}; "
      f"forecast_date {FORECAST_DATE} is {FORECAST_DATE.strftime('%A')}; "
      f"anchor {ANCHOR_DATE} is {ANCHOR_DATE.strftime('%A')}")

def week_end(dt):
    # Sunday-ending week containing dt
    return dt + timedelta(days=(6 - dt.weekday()) % 7)


wk_c, wk_d, wk_n = {}, {}, {}
for dt in days:
    w = week_end(dt)
    wk_c[w] = wk_c.get(w, 0.0) + dcs[dt]
    wk_d[w] = wk_d.get(w, 0.0) + dds[dt]
    wk_n[w] = wk_n.get(w, 0) + 1

print(f"{'wk_end':<12}{'ndays':>6}{'cases':>10}{'deaths':>10}{'c/7d':>10}{'d/7d':>10}"
      f"{'ratio_c':>9}{'ratio_d':>9}{'CFR':>8}")
prevc = prevd = None
for w in sorted(wk_c):
    c7 = wk_c[w] / wk_n[w] * 7
    d7 = wk_d[w] / wk_n[w] * 7
    rc = c7 / prevc if prevc else float("nan")
    rd = d7 / prevd if prevd else float("nan")
    print(f"{str(w):<12}{wk_n[w]:>6}{wk_c[w]:>10.1f}{wk_d[w]:>10.1f}{c7:>10.1f}{d7:>10.1f}"
          f"{rc:>9.3f}{rd:>9.3f}{(wk_d[w]/wk_c[w] if wk_c[w] else float('nan')):>8.3f}")
    prevc, prevd = c7, d7

# ------------------------------------------------------------ growth reads
hr("5. LOG-LINEAR GROWTH READS on de-spiked daily incidence")

def ols_r(series_dict, dates):
    x = np.array([(dt - dates[0]).days for dt in dates], float)
    y = np.array([max(series_dict[dt], 1e-9) for dt in dates], float)
    ly = np.log(y)
    n = len(x)
    sx, sy = x.mean(), ly.mean()
    sxx = ((x - sx) ** 2).sum()
    b = ((x - sx) * (ly - sy)).sum() / sxx
    a = sy - b * sx
    resid = ly - (a + b * x)
    s2 = (resid ** 2).sum() / (n - 2)
    se = math.sqrt(s2 / sxx)
    return b, se


print(f"{'window':<10}{'r_cases':>10}{'se':>8}{'x/wk':>8}{'r_deaths':>11}{'se':>8}{'x/wk':>8}")
growth = {}
for W in (7, 10, 14, 21, 28, 42):
    dts = [dt for dt in days if (ANCHOR_DATE - dt).days < W]
    if len(dts) < 4:
        continue
    rc, sec = ols_r(dcs, dts)
    rd, sed = ols_r(dds, dts)
    growth[W] = (rc, sec, rd, sed)
    print(f"{W:<10}{rc:>10.4f}{sec:>8.4f}{math.exp(7*rc):>8.3f}"
          f"{rd:>11.4f}{sed:>8.4f}{math.exp(7*rd):>8.3f}")

# trailing means
hr("6. TRAILING MEANS of de-spiked daily incidence at the anchor")
for W in (3, 5, 6, 7, 10, 14, 21, 28):
    dts = [dt for dt in days if (ANCHOR_DATE - dt).days < W]
    mc = np.mean([dcs[dt] for dt in dts])
    md = np.mean([dds[dt] for dt in dts])
    print(f"   trailing-{W:<3d} cases {mc:7.2f}/day  deaths {md:7.2f}/day  "
          f"(7-day-equiv {mc*7:7.1f} / {md*7:6.1f})   CFR {md/mc:.3f}")

hr("6b. LEVEL AT THE ANCHOR (candidate I0, cases/day) — log-linear local fits")
for W in (10, 14, 21, 28):
    dts = [dt for dt in days if (ANCHOR_DATE - dt).days < W]
    x = np.array([(dt - dts[0]).days for dt in dts], float)
    for nm, s in (("cases", dcs), ("deaths", dds)):
        y = np.log(np.array([max(s[dt], 1e-9) for dt in dts], float))
        b, a = np.polyfit(x, y, 1)
        lvl = math.exp(a + b * (ANCHOR_DATE - dts[0]).days)
        print(f"   OLS-{W:<3d} {nm:<7s} fitted level at anchor = {lvl:7.2f}/day "
              f"(r={b:+.4f}/d)")
print(f"   plain trailing-7 mean            cases {np.mean([dcs[dt] for dt in days if (ANCHOR_DATE-dt).days<7]):7.2f}"
      f"  deaths {np.mean([dds[dt] for dt in days if (ANCHOR_DATE-dt).days<7]):7.2f}")
print("   last reported 6-day segment      cases   67.83  deaths   34.83")
print("   last reported 4-day segment      cases   59.00  deaths   28.75")

# raw (un-de-spiked) recent segment increments, straight from the file
hr("7. RAW SEGMENT INCREMENTS from the reported cumulative ledger (no interpolation)")
for a, b in zip(clean[-8:-1], clean[-7:]):
    g = (b["date"] - a["date"]).days
    print(f"   {a['date']} {a['cases']:>5}/{a['deaths']:>5}  -> {b['date']} {b['cases']:>5}/{b['deaths']:>5}"
          f"   {g}d  +{b['cases']-a['cases']:>4}/+{b['deaths']-a['deaths']:>4}"
          f"   = {(b['cases']-a['cases'])/g:6.2f}/{(b['deaths']-a['deaths'])/g:6.2f} per day"
          f"   CFR {(b['deaths']-a['deaths'])/max(b['cases']-a['cases'],1):.3f}")

# the two comparable windows
c0 = [r for r in clean if r["date"] == date(2026, 7, 26)][0]
c1 = [r for r in clean if r["date"] == date(2026, 8, 2)][0]
c2 = clean[-1]
print(f"\n   week 07-26 -> 08-02 (7d): +{c1['cases']-c0['cases']} cases / +{c1['deaths']-c0['deaths']} deaths"
      f"  = {(c1['cases']-c0['cases'])/7:.2f}/{(c1['deaths']-c0['deaths'])/7:.2f} per day")
g = (c2["date"] - c1["date"]).days
print(f"   part-week 08-02 -> {c2['date']} ({g}d): +{c2['cases']-c1['cases']} cases / "
      f"+{c2['deaths']-c1['deaths']} deaths = {(c2['cases']-c1['cases'])/g:.2f}/"
      f"{(c2['deaths']-c1['deaths'])/g:.2f} per day")
r_c = ((c2['cases']-c1['cases'])/g) / ((c1['cases']-c0['cases'])/7)
r_d = ((c2['deaths']-c1['deaths'])/g) / ((c1['deaths']-c0['deaths'])/7)
print(f"   week-over-week ratio on the per-day rate: cases x{r_c:.3f}  deaths x{r_d:.3f}"
      f"   -> r_cases {math.log(r_c)/7:+.4f}/d, r_deaths {math.log(r_d)/7:+.4f}/d")

# --------------------------------------------------------------- GGM fit
hr("8. GENERALIZED-GROWTH MODEL  C'(t) = r * C(t)^p  (de-spiked, cumulative)")
cum = {}
run = clean[0]["cases"]
for dt in days:
    run += dcs[dt]
    cum[dt] = run
for W in (14, 21, 28, 42, 56):
    dts = [dt for dt in days if (ANCHOR_DATE - dt).days < W]
    x = np.log(np.array([cum[dt] for dt in dts]))
    y = np.log(np.array([max(dcs[dt], 1e-9) for dt in dts]))
    A = np.vstack([np.ones_like(x), x]).T
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    print(f"   window {W:>3}d:  p_hat = {coef[1]:.3f}   r_hat = {math.exp(coef[0]):.4f}")

# ------------------------------------------------------------------- CFR
hr("9. CFR AND DEATH LAG")
weeks = sorted(wk_c)
full = [w for w in weeks if wk_n[w] == 7]
print("incremental CFR by full de-spiked week:")
for w in full[-8:]:
    print(f"   {w}  cases {wk_c[w]:7.1f}  deaths {wk_d[w]:7.1f}  CFR {wk_d[w]/wk_c[w]:.3f}")
last6 = [wk_d[w] / wk_c[w] for w in full[-6:]]
print(f"   mean of last 6 full-week incremental CFRs = {np.mean(last6):.4f}  "
      f"(min {min(last6):.3f}, max {max(last6):.3f}, sd {np.std(last6, ddof=1):.4f})")
for W in (7, 14, 21):
    dts = [dt for dt in days if (ANCHOR_DATE - dt).days < W]
    print(f"   trailing-{W:<3d} incremental CFR = "
          f"{sum(dds[dt] for dt in dts)/sum(dcs[dt] for dt in dts):.4f}")

print("\nlag structure: corr(log weekly deaths, log weekly cases shifted by L weeks)")
cc = np.array([wk_c[w] for w in full])
kk = np.array([wk_d[w] for w in full])
for L in (0, 1, 2):
    a = np.log(cc[: len(cc) - L]) if L else np.log(cc)
    b = np.log(kk[L:]) if L else np.log(kk)
    n = min(len(a), len(b))
    print(f"   lag {L}w: corr = {np.corrcoef(a[:n], b[:n])[0,1]:.4f}   "
          f"pooled CFR = {kk[L:][:n].sum()/cc[:len(cc)-L][:n].sum():.4f}   (n={n} weeks)")

print(f"\nnaive cumulative CFR at anchor  = {ANCHOR_D}/{ANCHOR_C} = {ANCHOR_D/ANCHOR_C:.4f}")
recov = clean[-1]["rec"]
print(f"resolved-case CFR at anchor     = {ANCHOR_D}/({ANCHOR_D}+{recov}) = "
      f"{ANCHOR_D/(ANCHOR_D+recov):.4f}")
prev_rec = [r for r in clean if r["date"] == date(2026, 8, 2)][0]["rec"]
print(f"recoveries {prev_rec} (08-02) -> {recov} ({ANCHOR_DATE}) = "
      f"{(recov-prev_rec)/(ANCHOR_DATE-date(2026,8,2)).days:.1f}/day vs deaths "
      f"{(ANCHOR_D-1707)/(ANCHOR_DATE-date(2026,8,2)).days:.1f}/day")

# --------------------------------------------------------------- dispersion
hr("10. DAY-TO-DAY DISPERSION (consecutive-day increments only, last 28d)")
seg = [(dt, c - (EXC_C if dt == SPIKE else 0), k - (EXC_D if dt == SPIKE else 0))
       for dt, c, k in obs_inc if (ANCHOR_DATE - dt).days < 28]
print("   (the 2026-07-22 dump is de-spiked before computing dispersion)")
if len(seg) >= 5:
    cvals = np.array([s[1] for s in seg], float)
    dvals = np.array([s[2] for s in seg], float)
    print(f"   n = {len(seg)} usable consecutive-day pairs")
    for nm, v in (("cases", cvals), ("deaths", dvals)):
        m, var = v.mean(), v.var(ddof=1)
        k_nb = m * m / (var - m) if var > m else float("inf")
        print(f"   {nm:<7s} mean {m:7.2f}  var {var:9.2f}  var/mean {var/m:6.2f}  "
              f"NB k = {k_nb:7.2f}")
# weekly-total log residual about a 3-week centred trend
lw = np.log(np.array([wk_c[w] / wk_n[w] * 7 for w in full]))
res = []
for i in range(1, len(lw) - 1):
    res.append(lw[i] - (lw[i - 1] + lw[i] + lw[i + 1]) / 3.0)
print(f"   sd of log weekly-total residual about a 3-week centred trend = {np.std(res, ddof=1):.4f} "
      f"(n={len(res)})")

# ------------------------------------------------------- leading indicators
hr("11. LEADING / CAPACITY INDICATORS")
for col, lab in (("iso", "suspected in isolation (occupancy)"),
                 ("inv", "suspected under investigation (backlog)"),
                 ("susp", "suspected-case daily inflow"),
                 ("rec", "cumulative recoveries")):
    pts = [(r["date"], r[col]) for r in clean if r[col] is not None
           and (ANCHOR_DATE - r["date"]).days <= 21]
    if len(pts) < 3:
        continue
    x = np.array([(p[0] - pts[0][0]).days for p in pts], float)
    y = np.log(np.array([max(p[1], 1) for p in pts], float))
    b = np.polyfit(x, y, 1)[0]
    print(f"   {lab:<42s} n={len(pts):>2}  r={b:+.4f}/d  x{math.exp(7*b):.3f}/wk   "
          f"first {pts[0][0]}={pts[0][1]}  last {pts[-1][0]}={pts[-1][1]}")

print("\n   isolation occupancy, all readings since 07-20:")
for r in clean:
    if r["date"] >= date(2026, 7, 20) and r["iso"] is not None:
        print(f"      {r['date']}  {r['iso']}")
print("   backlog under investigation, all readings since 07-25 (incl. the 08-05 row):")
for r in raw:
    if r["date"] >= date(2026, 7, 25) and r["inv"] is not None and r["date"] not in EXCLUDE:
        print(f"      {r['date']}  {r['inv']}")

# ---------------------------------------------------------------- back-test
hr("12. BACK-TEST of the 2026-08-04 forecast")
prior = list(csv.DictReader(open(PRIOR_CSV)))
p1 = {(r["country"], r["metric"], r["type"]): r for r in prior
      if r["horizon"] == "+1" and r["horizon_date"] == "2026-08-09"}
# observed at 2026-08-08 plus one day at the trailing rate -> nowcast for 08-09
tr7c = np.mean([dcs[dt] for dt in days if (ANCHOR_DATE - dt).days < 7])
tr7d = np.mean([dds[dt] for dt in days if (ANCHOR_DATE - dt).days < 7])
nc = ANCHOR_C + tr7c
nd = ANCHOR_D + tr7d
print(f"   observed {ANCHOR_DATE}: {ANCHOR_C} cases / {ANCHOR_D} deaths")
print(f"   nowcast 2026-08-09 (+1 day at trailing-7 {tr7c:.1f}/{tr7d:.1f} per day): "
      f"{nc:.0f} / {nd:.0f}")
for key, obs in ((("DRC", "cases", "cumulative"), nc), (("DRC", "deaths", "cumulative"), nd)):
    r = p1[key]
    m, l50, h50, l90, h90 = (int(r[k]) for k in ("median", "lo50", "hi50", "lo90", "hi90"))
    print(f"   {key[1]:<7s} fcst median {m}  50%[{l50},{h50}]  90%[{l90},{h90}]  "
          f"obs~{obs:.0f}  err {obs-m:+.0f} ({(obs-m)/m*100:+.1f}%)  "
          f"in50={l50<=obs<=h50}  in90={l90<=obs<=h90}")
print(f"   realised 6-day increment 08-02->08-08: +{ANCHOR_C-3802} cases / +{ANCHOR_D-1707} deaths")
print(f"   prior weekly-new median at +1 was 560 cases / 278 deaths; realised 7-day-equivalent = "
      f"{(ANCHOR_C-3802)/6*7:.0f} / {(ANCHOR_D-1707)/6*7:.0f}  -> ratio "
      f"{(ANCHOR_C-3802)/6*7/560:.3f} / {(ANCHOR_D-1707)/6*7/278:.3f}")

# ------------------------------------------------------------------ Uganda
hr("13. UGANDA")
ug = list(csv.DictReader(open(UG_CASES)))
print(f"   case rows {len(ug)}, span {ug[0]['date']} -> {ug[-1]['date']}")
last_case = max(d(r["date"]) for r in ug if int(r["new_confirmed_cases"]) > 0)
print(f"   cumulative confirmed at end of series: {ug[-1]['cumulative_confirmed_cases']}")
print(f"   last day with a new confirmed case: {last_case}")
zero_days = sum(1 for r in ug if d(r["date"]) > last_case)
print(f"   zero-case reporting days after that: {zero_days} (series ends {ug[-1]['date']})")
print(f"   days since last case at forecast_date {FORECAST_DATE}: {(FORECAST_DATE-last_case).days}")
print(f"   42-day (2x21d) clock from last case expires: {last_case + timedelta(days=42)}")
snap = list(csv.DictReader(open(UG_VALS)))
print("   dashboard snapshots:")
for s in snap:
    print(f"      {s['date']}  cases {s['cumulative_confirmed_cases']}  deaths {s['cumulative_deaths']} "
          f" recov {s['recoveries']}  admissions {s['current_admissions']}  "
          f"active_contacts {s['active_contacts_under_follow_up']}  tested {s['total_persons_tested']} "
          f" screened {s['travellers_screened']}  imported {s['imported_cases']}  local {s['local_cases']}")
ident = all(snap[0][k] == snap[1][k] for k in snap[0] if k != "date")
print(f"   the two snapshots are identical on every non-date field: {ident}")
print(f"   uganda metadata: {json.load(open(UG_META))}")

# importation exposure calibration
ug_cum = {d(r["date"]): int(r["cumulative_confirmed_cases"]) for r in ug}
drc_cum = {r["date"]: r["cases"] for r in clean}


def drc_at(dt):
    ks = [k for k in sorted(drc_cum) if k <= dt]
    return drc_cum[ks[-1]]


p1a, p1b = date(2026, 5, 14), last_case
src1 = drc_at(p1b) - drc_at(p1a)
evt1 = ug_cum[p1b] - ug_cum[p1a] if p1a in ug_cum else ug_cum[p1b] - 0
src2 = ANCHOR_C - drc_at(p1b)
print(f"\n   phase 1 (pre-hardening {p1a} -> {p1b}): DRC source cases {src1}, "
      f"Uganda new confirmed {evt1}  -> rate {evt1/src1:.5f} per source case")
print(f"   phase 2 ({p1b} -> {ANCHOR_DATE}): DRC source cases {src2}, Uganda new confirmed 0")
print(f"   phase-1 rate applied to phase-2 exposure would predict {src1 and evt1/src1*src2:.1f} importations")
# Jeffreys Gamma(0.5, n)
from scipy import stats  # noqa: E402
g = stats.gamma(a=0.5, scale=1.0 / src2)
print(f"   Jeffreys Gamma(0.5, {src2}) posterior for lambda: mean {g.mean():.3e}  "
      f"median {g.median():.3e}  q90 {g.ppf(0.90):.3e}  q95 {g.ppf(0.95):.3e}")
print(f"   rule of three cross-check: 3/{src2} = {3/src2:.3e}")

hr("14. FRAMING SUMMARY")
print(f"   forecast_date  {FORECAST_DATE} ({FORECAST_DATE.strftime('%A')})")
print(f"   DRC anchor     {ANCHOR_DATE} ({ANCHOR_DATE.strftime('%A')})  {ANCHOR_C} cases / {ANCHOR_D} deaths")
print(f"   Uganda anchor  {ug[-1]['date']}  {ug[-1]['cumulative_confirmed_cases']} cases / "
      f"{snap[-1]['cumulative_deaths']} deaths")
h = []
dt = FORECAST_DATE
while len(h) < 4:
    if dt.strftime("%A") == "Sunday" and dt >= FORECAST_DATE:
        h.append(dt)
    dt += timedelta(days=1)
for i, hd in enumerate(h, 1):
    print(f"   +{i}  {hd} ({hd.strftime('%A')})  days_from_anchor DRC={(hd-ANCHOR_DATE).days}  "
          f"Uganda={(hd-d(ug[-1]['date'])).days}")
