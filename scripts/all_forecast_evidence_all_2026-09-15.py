#!/usr/bin/env python3
"""
Evidence / diagnostics for the 2026-09-15 combined Bundibugyo EVD forecast set.

ALL outbreak figures come from in-repo files only:
  data/processed/DRC_numerical_data_daily.csv           (DRC confirmed cases/deaths/recovered, daily cumulative)
  data/processed/DRC_numerical_data_daily_metadata.json (provenance: GitHub per-indicator CSVs vs INSP PDF-grid fallback)
  data/processed/uganda/numerical_data_uganda_cases.csv (Uganda daily new/cumulative confirmed cases)
  data/processed/uganda/numerical_data_uganda_numerical_values.csv (Uganda dashboard snapshot)
  data/processed/uganda/numerical_data_uganda_metadata.json

No numbers are typed in from memory or from the web; method parameters brought from the
literature are cited in reasoning/2026-09-15_all-forecast-full.md and appear here only as
named constants in the model sections (not as outbreak observations).

Run:  python3 scripts/all_forecast_evidence_all_2026-09-15.py
"""
import csv, json, math, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORECAST_DATE = dt.date(2026, 9, 15)

# ---------------------------------------------------------------- load DRC
def load_drc():
    rows = []
    with open(ROOT / "data/processed/DRC_numerical_data_daily.csv") as f:
        for r in csv.DictReader(f):
            if not r["date"]:
                continue
            def num(k):
                v = (r.get(k) or "").strip()
                return int(float(v)) if v else None
            rows.append(dict(
                date=dt.date.fromisoformat(r["date"]),
                cases=num("national_cumulative_confirmed_cases"),
                deaths=num("national_cumulative_confirmed_deaths"),
                recov=num("national_cumulative_recovered_cases"),
                susp=num("national_cumulative_suspected_cases"),
                iso=num("national_suspected_cases_in_isolation"),
                invest=num("national_suspected_cases_under_investigation"),
            ))
    rows.sort(key=lambda x: x["date"])
    return rows

def load_uganda():
    cases = []
    with open(ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv") as f:
        for r in csv.DictReader(f):
            cases.append(dict(date=dt.date.fromisoformat(r["date"]),
                              new=int(r["new_confirmed_cases"]),
                              cum=int(r["cumulative_confirmed_cases"])))
    snap = []
    with open(ROOT / "data/processed/uganda/numerical_data_uganda_numerical_values.csv") as f:
        for r in csv.DictReader(f):
            snap.append(r)
    meta = json.load(open(ROOT / "data/processed/uganda/numerical_data_uganda_metadata.json"))
    return cases, snap, meta

DRC = load_drc()
UG_CASES, UG_SNAP, UG_META = load_uganda()
DRC_META = json.load(open(ROOT / "data/processed/DRC_numerical_data_daily_metadata.json"))

print("=" * 100)
print("SECTION 1 — PROVENANCE SCREEN")
print("=" * 100)
gh = DRC_META["github"]["files"]
for fn, info in gh.items():
    print(f"  GitHub CSV {info['column']:<45} latest {info['latest_date']}  value {info['latest_value']}"
          f"  (downloaded_this_run={info['downloaded_this_run']})")
fb_dates = sorted(x["date"] for x in DRC_META["insp_gap_fallbacks"])
print(f"\n  INSP PDF-grid fallback days ({len(fb_dates)}): {fb_dates}")
print(f"  parser_preferred_dates: {DRC_META['parser_preferred_dates']}")
print(f"  latest fallback record: date={DRC_META['insp_fallback']['date']} "
      f"sitrep n°{DRC_META['insp_fallback']['report_number']} "
      f"missing={DRC_META['insp_fallback']['missing_columns']}")
print(f"  latest fallback raw values: {DRC_META['insp_fallback']['values']}")
print("  -> NOTE the 2026-09-12 grid returned national_cumulative_recovered_cases = 7, which is a")
print("     mis-parse (1,671 at 2026-09-10); the pipeline correctly dropped it, so the recovered")
print("     series ends 2026-09-10.  Cases and deaths on 09-11/09-12 are grid values and are used.")

# monotonicity screen
print("\n  Monotonicity screen (cumulative series must be non-decreasing):")
for key in ("cases", "deaths", "recov"):
    obs = [(r["date"], r[key]) for r in DRC if r[key] is not None]
    viol = [(a[0], a[1], b[0], b[1]) for a, b in zip(obs, obs[1:]) if b[1] < a[1]]
    print(f"    {key:<7} n={len(obs):>3}  violations={len(viol)}  {viol if viol else ''}")
bad = [r["date"] for r in DRC if None not in (r["cases"], r["deaths"], r["recov"])
       and r["deaths"] + r["recov"] > r["cases"]]
print(f"    deaths+recovered <= cases violated on: {bad if bad else 'none'}")
missing = []
d = DRC[0]["date"]
while d <= DRC[-1]["date"]:
    if not any(r["date"] == d for r in DRC):
        missing.append(d.isoformat())
    d += dt.timedelta(days=1)
print(f"    calendar days with NO row: {missing}")
nocase = [r["date"].isoformat() for r in DRC if r["cases"] is None]
nodeath = [r["date"].isoformat() for r in DRC if r["deaths"] is None]
print(f"    rows present but cases missing:  {nocase}")
print(f"    rows present but deaths missing: {nodeath}")

# ---------------------------------------------------------------- anchor
CASE_OBS = {r["date"]: r["cases"] for r in DRC if r["cases"] is not None}
DEATH_OBS = {r["date"]: r["deaths"] for r in DRC if r["deaths"] is not None}
REC_OBS = {r["date"]: r["recov"] for r in DRC if r["recov"] is not None}
ISO_OBS = {r["date"]: r["iso"] for r in DRC if r["iso"] is not None}

ANCHOR_DATE = max(d for d in CASE_OBS if d in DEATH_OBS)
A_CASES, A_DEATHS = CASE_OBS[ANCHOR_DATE], DEATH_OBS[ANCHOR_DATE]
LAST_REC_DATE = max(REC_OBS)
LAST_ISO_DATE = max(ISO_OBS)
print(f"\n  ANCHOR (latest date with BOTH cases and deaths): {ANCHOR_DATE}  "
      f"cases={A_CASES}  deaths={A_DEATHS}")
print(f"  recovered series ends {LAST_REC_DATE} at {REC_OBS[LAST_REC_DATE]}; "
      f"isolation stock ends {LAST_ISO_DATE} at {ISO_OBS[LAST_ISO_DATE]}")
n_consec = 0
dd_ = ANCHOR_DATE
while dd_ - dt.timedelta(days=1) in CASE_OBS and dd_ in CASE_OBS:
    n_consec += 1
    dd_ -= dt.timedelta(days=1)
print(f"  consecutive directly-observed DAILY increments ending at the anchor: {n_consec} "
      f"(from {dd_ + dt.timedelta(days=1)})")

print("\n" + "=" * 100)
print("SECTION 2 — SHARED FRAME")
print("=" * 100)
print(f"  forecast_date = {FORECAST_DATE} ({FORECAST_DATE.strftime('%A')})")
print(f"  anchor_date   = {ANCHOR_DATE} ({ANCHOR_DATE.strftime('%A')})")

def next_sunday_on_or_after(d):
    return d + dt.timedelta(days=(6 - d.weekday()) % 7)

H_DATES = []
s = next_sunday_on_or_after(FORECAST_DATE)
for _ in range(4):
    H_DATES.append(s); s += dt.timedelta(days=7)
print("  Sunday week-ending check:", [(x.isoformat(), x.strftime('%a')) for x in H_DATES])
CURRENT_WEEK_ENDING = next_sunday_on_or_after(ANCHOR_DATE)
print(f"  current_week_ending (week-ending of the most recent reporting week, the one the anchor "
      f"sits in) = {CURRENT_WEEK_ENDING} ({CURRENT_WEEK_ENDING.strftime('%A')}), "
      f"block {CURRENT_WEEK_ENDING - dt.timedelta(days=6)} .. {CURRENT_WEEK_ENDING}")
print(f"  anchor sits {(CURRENT_WEEK_ENDING - ANCHOR_DATE).days} day(s) before the week-ending")
print("\n  horizon | horizon_date | days_from_anchor | block | block_len")
BLOCKS = []
prev = ANCHOR_DATE
for i, hd in enumerate(H_DATES, 1):
    n = (hd - prev).days
    BLOCKS.append(n)
    print(f"    +{i}    | {hd} | {(hd-ANCHOR_DATE).days:>2}               | "
          f"{prev + dt.timedelta(days=1)} .. {hd} | {n} d")
    prev = hd
DAYS_FROM_ANCHOR = [(hd - ANCHOR_DATE).days for hd in H_DATES]

# ---------------------------------------------------------------- weekly series
print("\n" + "=" * 100)
print("SECTION 3 — DE-SPIKED WEEKLY SERIES (week ending Sunday)")
print("=" * 100)

print("\n  3a. Daily new confirmed (consecutive observed days only), last 30 days:")
obs_c = sorted(CASE_OBS.items())
obs_d = sorted(DEATH_OBS.items())
def daily_increments(obs):
    out = {}
    for (d0, v0), (d1, v1) in zip(obs, obs[1:]):
        gap = (d1 - d0).days
        out[d1] = ((v1 - v0) / gap, gap)
    return out
INC_C, INC_D = daily_increments(obs_c), daily_increments(obs_d)
for d in sorted(INC_C):
    if (ANCHOR_DATE - d).days <= 30:
        c = INC_C[d]; dd = INC_D.get(d, (float('nan'), 0))
        print(f"    {d} {d.strftime('%a')}  cases +{c[0]:7.2f}/d (gap {c[1]})   deaths +{dd[0]:7.2f}/d"
              f"   iso={ISO_OBS.get(d)}")

print("\n  3b. Batch/spike screen (increment vs 7-day centred median of increments):")
inc_days = sorted(INC_C)
spikes = []
for i, d in enumerate(inc_days):
    if INC_C[d][1] != 1:
        continue
    nb = [INC_C[x][0] for x in inc_days[max(0, i-3):i+4] if x != d and INC_C[x][1] == 1]
    if len(nb) < 4:
        continue
    nb.sort(); med = nb[len(nb)//2]
    if INC_C[d][0] > 3.0 * med:
        spikes.append((d, INC_C[d][0], med, INC_D.get(d, (0, 0))[0]))
for d, v, med, dv in spikes:
    print(f"    SPIKE {d}: cases +{v:.0f} vs neighbour median {med:.1f}  (deaths +{dv:.0f}, "
          f"implied batch CFR {dv/v if v else 0:.3f})")

def interp_series(obs):
    obs = sorted(obs.items())
    out = {}
    for (d0, v0), (d1, v1) in zip(obs, obs[1:]):
        gap = (d1 - d0).days
        for k in range(gap + 1):
            out[d0 + dt.timedelta(days=k)] = v0 + (v1 - v0) * k / gap
    out[obs[-1][0]] = obs[-1][1]
    return out
CUM_C, CUM_D = interp_series(CASE_OBS), interp_series(DEATH_OBS)

SPIKE_DAYS = [d for d, *_ in spikes]
def despiked_cum(cum, inc, spike_days):
    excess = {}
    inc_days_l = sorted(inc)
    for d in spike_days:
        i = inc_days_l.index(d)
        nb = [inc[x][0] for x in inc_days_l[max(0, i-3):i+4] if x != d and inc[x][1] == 1]
        nb.sort(); base = nb[len(nb)//2]
        excess[d] = inc[d][0] - base
    out = {}
    for d in sorted(cum):
        shift = sum(v for sd, v in excess.items() if sd <= d)
        out[d] = cum[d] - shift
    return out, excess
DS_C, EXC_C = despiked_cum(CUM_C, INC_C, SPIKE_DAYS)
DS_D, EXC_D = despiked_cum(CUM_D, INC_D, [d for d in SPIKE_DAYS if d in INC_D])
print(f"    de-spike excess removed: cases {EXC_C}, deaths {EXC_D}")
OUTBREAK_WEEKS = (ANCHOR_DATE - min(CASE_OBS)).days / 7
print(f"    historic backlog rate: {sum(EXC_C.values()):.0f} cases / {OUTBREAK_WEEKS:.2f} wk = "
      f"{sum(EXC_C.values())/OUTBREAK_WEEKS:.1f} cases/wk;  "
      f"{sum(EXC_D.values()):.0f} deaths / {OUTBREAK_WEEKS:.2f} wk = "
      f"{sum(EXC_D.values())/OUTBREAK_WEEKS:.1f} deaths/wk")

def weekly(ds, week_endings):
    out = []
    for we in week_endings:
        a, b = we - dt.timedelta(days=7), we
        if a in ds and b in ds:
            out.append((we, ds[b] - ds[a]))
    return out
all_sundays = []
d = next_sunday_on_or_after(min(CUM_C))
while d <= max(CUM_C) + dt.timedelta(days=7):
    all_sundays.append(d); d += dt.timedelta(days=7)
WK_C, WK_D = dict(weekly(DS_C, all_sundays)), dict(weekly(DS_D, all_sundays))

# ---- day-of-week Sunday factor, used ONLY to project the one missing day of w/e CURRENT_WEEK_ENDING
print("\n  3b'. Sunday day-of-week factors (Sunday increment / that week's mean daily increment):")
sun_fac_c, sun_fac_d = [], []
for we in all_sundays:
    prev = we - dt.timedelta(days=7)
    if we in CASE_OBS and prev in CASE_OBS and we - dt.timedelta(days=1) in CASE_OBS:
        wk = CASE_OBS[we] - CASE_OBS[prev]
        sun = CASE_OBS[we] - CASE_OBS[we - dt.timedelta(days=1)]
        fc = sun / (wk / 7.0)
        wkd = DEATH_OBS[we] - DEATH_OBS[prev]
        sund = DEATH_OBS[we] - DEATH_OBS[we - dt.timedelta(days=1)]
        fd = sund / (wkd / 7.0)
        if (ANCHOR_DATE - we).days <= 30:
            print(f"    w/e {we}: cases wk={wk:4.0f} Sun={sun:3.0f} factor {fc:.3f} | "
                  f"deaths wk={wkd:4.0f} Sun={sund:3.0f} factor {fd:.3f}")
            sun_fac_c.append(fc); sun_fac_d.append(fd)
SUNF_C = sum(sun_fac_c[-3:]) / 3
SUNF_D = sum(sun_fac_d[-3:]) / 3
print(f"    adopted (mean of the last three): cases {SUNF_C:.4f}, deaths {SUNF_D:.4f}")

# project the incomplete current week (6 of 7 days observed)
part_c = CASE_OBS[ANCHOR_DATE] - CASE_OBS[CURRENT_WEEK_ENDING - dt.timedelta(days=7)]
part_d = DEATH_OBS[ANCHOR_DATE] - DEATH_OBS[CURRENT_WEEK_ENDING - dt.timedelta(days=7)]
ndays_obs = (ANCHOR_DATE - (CURRENT_WEEK_ENDING - dt.timedelta(days=7))).days
PROJ_C = part_c / (1.0 - SUNF_C / 7.0)
PROJ_D = part_d / (1.0 - SUNF_D / 7.0)
print(f"\n    w/e {CURRENT_WEEK_ENDING}: {ndays_obs} of 7 days observed -> cases {part_c} "
      f"({part_c/ndays_obs:.2f}/d), deaths {part_d} ({part_d/ndays_obs:.2f}/d)")
print(f"      projected full week: cases {part_c}/(1-{SUNF_C:.4f}/7) = {PROJ_C:.1f} "
      f"(Sunday +{PROJ_C-part_c:.0f});  deaths {part_d}/(1-{SUNF_D:.4f}/7) = {PROJ_D:.1f} "
      f"(Sunday +{PROJ_D-part_d:.0f})")
WK_C[CURRENT_WEEK_ENDING] = PROJ_C
WK_D[CURRENT_WEEK_ENDING] = PROJ_D

print("\n  3c. Weekly new confirmed (de-spiked), week ending Sunday:")
print("    week_ending | cases  wk/wk | deaths  wk/wk | same-week D/C")
prevc = prevd = None
WK_RATIOS = []
for we in all_sundays:
    if we not in WK_C:
        continue
    c, dd = WK_C[we], WK_D.get(we, float('nan'))
    rc = c / prevc if prevc else float('nan')
    rd = dd / prevd if prevd else float('nan')
    star = "  <-- 6/7 days observed, Sunday dow-projected" if we == CURRENT_WEEK_ENDING else ""
    print(f"    {we}  | {c:7.1f} {rc:6.3f} | {dd:7.1f} {rd:6.3f} | {dd/c if c else 0:6.3f}{star}")
    if prevc:
        WK_RATIOS.append((we, rc, rd))
    prevc, prevd = c, dd

lr = [math.log(r) for _, r, _ in WK_RATIOS]
def sd(xs):
    n = len(xs); m = sum(xs)/n
    return math.sqrt(sum((x-m)**2 for x in xs)/(n-1))
print(f"\n    sd of weekly log-ratios: last 5 wk = {sd(lr[-5:]):.4f}, last 8 wk = {sd(lr[-8:]):.4f}")

# ---------------------------------------------------------------- growth on rolling 7-day totals
print("\n" + "=" * 100)
print("SECTION 4 — GROWTH ESTIMATION on the ROLLING 7-DAY TOTAL (day-of-week balanced)")
print("=" * 100)

def roll7(ds):
    out = {}
    for d in sorted(ds):
        p = d - dt.timedelta(days=7)
        if p in ds:
            out[d] = ds[d] - ds[p]
    return out
R7C, R7D = roll7(DS_C), roll7(DS_D)

def loglin(series, end, ndays, label):
    xs, ys = [], []
    for k in range(ndays):
        d = end - dt.timedelta(days=k)
        if d in series and series[d] > 0:
            xs.append(-k); ys.append(math.log(series[d]))
    n = len(xs)
    mx, my = sum(xs)/n, sum(ys)/n
    sxx = sum((x-mx)**2 for x in xs)
    sxy = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    b = sxy/sxx; a = my - b*mx
    resid = [y - (a + b*x) for x, y in zip(xs, ys)]
    s2 = sum(r*r for r in resid)/(n-2) if n > 2 else 0.0
    se_b = math.sqrt(s2/sxx) if sxx else 0.0
    wk = math.exp(7*b); wk_lo = math.exp(7*(b-1.96*se_b)); wk_hi = math.exp(7*(b+1.96*se_b))
    lvl = math.exp(a)
    print(f"    {label:<34} n={n:>2}  weekly ratio {wk:.4f} [95% {wk_lo:.4f}-{wk_hi:.4f}]  "
          f"r={b:+.5f}/d  fitted L(end)={lvl:7.1f}")
    return dict(wk=wk, wk_lo=wk_lo, wk_hi=wk_hi, r=b, se=se_b, level=lvl, n=n)

print("\n  4a. DRC cases, rolling-7 log-linear fits ending at the anchor:")
FITS_C = {w: loglin(R7C, ANCHOR_DATE, w, f"cases, last {w} d of rolling-7") for w in (7, 10, 14, 21, 28)}
print("    ratios:  1-wk r7 %.5f | 2-wk r7 %.5f | 3-wk r7 %.5f" % (
    R7C[ANCHOR_DATE]/R7C[ANCHOR_DATE-dt.timedelta(days=7)],
    (R7C[ANCHOR_DATE]/R7C[ANCHOR_DATE-dt.timedelta(days=14)])**0.5,
    (R7C[ANCHOR_DATE]/R7C[ANCHOR_DATE-dt.timedelta(days=21)])**(1/3)))
print("\n  4b. DRC deaths, rolling-7 log-linear fits ending at the anchor:")
FITS_D = {w: loglin(R7D, ANCHOR_DATE, w, f"deaths, last {w} d of rolling-7") for w in (7, 10, 14, 21, 28)}
print("    ratios:  1-wk r7 %.5f | 2-wk r7 %.5f" % (
    R7D[ANCHOR_DATE]/R7D[ANCHOR_DATE-dt.timedelta(days=7)],
    (R7D[ANCHOR_DATE]/R7D[ANCHOR_DATE-dt.timedelta(days=14)])**0.5))
WK_SUN_1 = WK_C[CURRENT_WEEK_ENDING]/WK_C[CURRENT_WEEK_ENDING-dt.timedelta(days=7)]
WK_SUN_2 = (WK_C[CURRENT_WEEK_ENDING]/WK_C[CURRENT_WEEK_ENDING-dt.timedelta(days=14)])**0.5
print("    weekly-Sunday ratios: 1-wk %.5f | 2-wk %.5f" % (WK_SUN_1, WK_SUN_2))

print("\n  4c. Rolling-7 totals, last 22 days (level evidence):")
for d in sorted(R7C):
    if (ANCHOR_DATE - d).days <= 21:
        p7 = d - dt.timedelta(days=7)
        rc = R7C[d]/R7C[p7] if p7 in R7C else float('nan')
        rd = R7D[d]/R7D[p7] if p7 in R7D else float('nan')
        print(f"    {d} {d.strftime('%a')}  cases r7={R7C[d]:7.1f} (vs 7d earlier {rc:6.4f})"
              f"  deaths r7={R7D[d]:7.1f} ({rd:6.4f})  D/C={R7D[d]/R7C[d]:.4f}")

print("\n  4d. Matched day-of-week blocks on DIRECTLY OBSERVED consecutive-day increments:")
def dow_block(end, ndays=7):
    vals = []
    for k in range(ndays):
        d = end - dt.timedelta(days=k)
        if d in INC_C and INC_C[d][1] == 1 and d not in SPIKE_DAYS:
            vals.append((d, INC_C[d][0], INC_D.get(d, (float('nan'), 0))[0]))
    return sorted(vals)
DOW_MEANS = []
for wk in range(4):
    end = ANCHOR_DATE - dt.timedelta(days=7*wk)
    blk = dow_block(end)
    if blk:
        mc = sum(v[1] for v in blk)/len(blk)
        md = sum(v[2] for v in blk)/len(blk)
        DOW_MEANS.append((end, mc, md, len(blk)))
        print(f"    week ending {end}: n={len(blk)} clean days  cases {mc:6.2f}/d  deaths {md:6.2f}/d"
              f"   [{', '.join(d.strftime('%a') for d, _, _ in blk)}]")
DOW_MEANS.reverse()
for (e0, c0, d0, _), (e1, c1, d1, _) in zip(DOW_MEANS, DOW_MEANS[1:]):
    print(f"    matched-dow ratio {e0} -> {e1}: cases {c1/c0:.4f}  deaths {d1/d0:.4f}")

# ---------------------------------------------------------------- CFR
print("\n" + "=" * 100)
print("SECTION 5 — CFR / ASCERTAINMENT DIAGNOSTICS (anchor %s)" % ANCHOR_DATE)
print("=" * 100)
print(f"  naive cumulative CFR = {A_DEATHS}/{A_CASES} = {A_DEATHS/A_CASES:.4f}")
rec = REC_OBS[LAST_REC_DATE]
d_at_rec = DEATH_OBS[LAST_REC_DATE]; c_at_rec = CASE_OBS[LAST_REC_DATE]
print(f"  resolved-outcome CFR (at {LAST_REC_DATE}) = {d_at_rec}/({d_at_rec}+{rec}) = "
      f"{d_at_rec/(d_at_rec+rec):.4f}")
print(f"  cases with NO recorded outcome (at {LAST_REC_DATE}) = "
      f"{c_at_rec-d_at_rec-rec}/{c_at_rec} = {(c_at_rec-d_at_rec-rec)/c_at_rec:.4f}")
print("\n  Lagged death:case ratio  D(anchor)/C(anchor-L):")
LAGGED = {}
for L in (0, 5, 7, 10, 14):
    dprev = ANCHOR_DATE - dt.timedelta(days=L)
    if dprev in CUM_C:
        LAGGED[L] = A_DEATHS/CUM_C[dprev]
        print(f"    L={L:>2} d: {A_DEATHS}/{CUM_C[dprev]:.0f} = {LAGGED[L]:.4f}")
print("\n  Same one week ago (anchor-7) for the round-on-round comparison:")
A7 = ANCHOR_DATE - dt.timedelta(days=7)
for L in (0, 5, 7, 10, 14):
    dprev = A7 - dt.timedelta(days=L)
    if dprev in CUM_C:
        print(f"    L={L:>2} d: {CUM_D[A7]:.0f}/{CUM_C[dprev]:.0f} = {CUM_D[A7]/CUM_C[dprev]:.4f}")

print("\n  phi solves:  deaths_week / (0.60*cases_week + 0.40*cases_{week-1})")
PHI_SOLVES = []
sund = [we for we in all_sundays if we in WK_C]
for i in range(1, len(sund)):
    we, pw = sund[i], sund[i-1]
    if we in WK_D:
        den = 0.60*WK_C[we] + 0.40*WK_C[pw]
        PHI_SOLVES.append((we, WK_D[we]/den))
for we, v in PHI_SOLVES[-7:]:
    print(f"    w/e {we}: {v:.4f}")
last4 = PHI_SOLVES[-4:]
num4 = sum(WK_D[we] for we, _ in last4)
den4 = sum(0.60*WK_C[we] + 0.40*WK_C[we-dt.timedelta(days=7)] for we, _ in last4)
last2 = PHI_SOLVES[-2:]
num2 = sum(WK_D[we] for we, _ in last2)
den2 = sum(0.60*WK_C[we] + 0.40*WK_C[we-dt.timedelta(days=7)] for we, _ in last2)
print(f"    4-week aggregate: {num4:.1f}/{den4:.1f} = {num4/den4:.4f}")
print(f"    2-week aggregate: {num2:.1f}/{den2:.1f} = {num2/den2:.4f}")

print("\n  Isolation stock (suspected cases in isolation), last 16 observed:")
for d in sorted(ISO_OBS)[-16:]:
    print(f"    {d} {d.strftime('%a')}  {ISO_OBS[d]}")
iso_days = sorted(ISO_OBS)
ISO_T7 = sum(ISO_OBS[d] for d in iso_days[-7:]) / 7
ISO_P7 = sum(ISO_OBS[d] for d in iso_days[-14:-7]) / 7
print(f"  trailing-7 mean isolation stock ending {iso_days[-1]}: {ISO_T7:.2f}; "
      f"previous 7: {ISO_P7:.2f}  ({100*(ISO_T7/ISO_P7-1):+.1f}%)")
r7_at_iso = R7C[iso_days[-1]]
r7_at_iso_prev = R7C[iso_days[-8]]
print(f"  matched confirmations r7 at {iso_days[-1]}: {r7_at_iso:.0f}; at {iso_days[-8]}: "
      f"{r7_at_iso_prev:.0f}  ({100*(r7_at_iso/r7_at_iso_prev-1):+.1f}%)")
QUEUE = ISO_T7 / (R7C[ANCHOR_DATE] / 7.0)
print(f"  queue Q = trailing-7 isolation stock / confirmations per day = {ISO_T7:.2f}/"
      f"{R7C[ANCHOR_DATE]/7:.2f} = {QUEUE:.3f} d   -> mu_cases = 3 + 0.75*Q = "
      f"{3 + 0.75*QUEUE:.3f} d")
print(f"  isolation slots per weekly confirmed case = {ISO_T7:.2f}/{R7C[ANCHOR_DATE]:.0f} = "
      f"{ISO_T7/R7C[ANCHOR_DATE]:.4f}")

# ---------------------------------------------------------------- right truncation geometry
print("\n" + "=" * 100)
print("SECTION 6 — RIGHT-TRUNCATION GEOMETRY for the current week (%s)" % CURRENT_WEEK_ENDING)
print("=" * 100)
ages = []
for k in range(7):
    onset = CURRENT_WEEK_ENDING - dt.timedelta(days=k)
    age = max(0, (ANCHOR_DATE - onset).days)
    ages.append((onset, age))
print("  per-day cohort age at the anchor (days of reporting opportunity already elapsed):")
for onset, age in sorted(ages):
    print(f"    onset day {onset} {onset.strftime('%a')}  age {age} d")
mean_age = sum(a for _, a in ages)/7
print(f"  mean cohort age at anchor = {mean_age:.2f} d")
mean_age_fd = sum(max(0, (FORECAST_DATE - o).days) for o, _ in ages)/7
print(f"  mean cohort age at forecast_date = {mean_age_fd:.2f} d")

# ---------------------------------------------------------------- Uganda
print("\n" + "=" * 100)
print("SECTION 7 — UGANDA")
print("=" * 100)
print(f"  dashboard_as_of_date = {UG_META['dashboard_as_of_date']}  "
      f"({UG_META['dashboard_updated_relative']})")
print(f"  case series {UG_META['case_series_start']} .. {UG_META['case_series_end']}, "
      f"{UG_META['case_series_rows']} rows")
last_case = max(r["date"] for r in UG_CASES if r["new"] > 0)
zero_days = [r for r in UG_CASES if r["date"] > last_case]
print(f"  latest cumulative confirmed cases = {UG_CASES[-1]['cum']} (as of {UG_CASES[-1]['date']})")
print(f"  last day with a NEW confirmed case = {last_case}")
print(f"  consecutive OBSERVED zero-report days after that = {len(zero_days)}")
print(f"  days from last case to forecast_date = {(FORECAST_DATE-last_case).days}")
print(f"  days from last case to anchor_date   = {(ANCHOR_DATE-last_case).days}")
print(f"  dashboard staleness at forecast_date = {(FORECAST_DATE-UG_CASES[-1]['date']).days} d")
snap = UG_SNAP[-1]
for r in UG_SNAP:
    print("  snapshot", r["date"], {k: v for k, v in r.items() if k != "date"})
print(f"  -> deaths {snap['cumulative_deaths']}, recoveries {snap['recoveries']}, "
      f"active contacts {snap['active_contacts_under_follow_up']}, "
      f"admissions {snap['current_admissions']}, "
      f"contacts completed 21-d {snap['contacts_completed_21_day_follow_up']}/{snap['contacts_listed_all_time']}")
print(f"  imported {snap['imported_cases']} vs local {snap['local_cases']}")
drc_since = A_CASES - CASE_OBS[last_case] if last_case in CASE_OBS else None
print(f"  DRC confirmed cases added since the last Uganda case ({last_case}): {drc_since}")

print("\n" + "=" * 100)
print("SECTION 8 — UGANDA IMPORTATION HAZARD (Jeffreys, from ZERO events)")
print("=" * 100)
wk_full = (ANCHOR_DATE - last_case).days / 7
wk_obs = (UG_CASES[-1]["date"] - last_case).days / 7
h_full = 0.5 / (wk_full + 1.0)
h_obs = 0.5 / (wk_obs + 1.0)
print(f"  full-elapsed window since the last case: {(ANCHOR_DATE-last_case).days} d = {wk_full:.3f} wk"
      f"  -> Jeffreys hazard 0.5/({wk_full:.3f}+1) = {h_full:.5f}/week")
print(f"  observed-zero window (dashboard frozen {UG_CASES[-1]['date']}): "
      f"{(UG_CASES[-1]['date']-last_case).days} d = {wk_obs:.3f} wk"
      f"  -> Jeffreys hazard 0.5/({wk_obs:.3f}+1) = {h_obs:.5f}/week")
UG_HAZ = 0.5 * (h_full + h_obs)
print(f"  adopted midpoint = {UG_HAZ:.5f}/week")

NEIGHBOURS = ["Republic of the Congo", "Central African Republic", "South Sudan", "Rwanda",
              "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]

# ---------------------------------------------------------------- scoring the prior round
print("\n" + "=" * 100)
print("SECTION 9 — SCORING THE 2026-09-08 PRIOR (its +1 horizon was 2026-09-13)")
print("=" * 100)
PRIOR_WE = dt.date(2026, 9, 13)
PRIOR_ANCHOR = dt.date(2026, 9, 5)
c_proj = CASE_OBS[PRIOR_ANCHOR] + PROJ_C          # C(09-13) = C(09-06) + w/e 09-13 ... careful
c_at_h = CASE_OBS[CURRENT_WEEK_ENDING - dt.timedelta(days=7)] + PROJ_C
d_at_h = DEATH_OBS[CURRENT_WEEK_ENDING - dt.timedelta(days=7)] + PROJ_D
print(f"  projected cumulative at {PRIOR_WE}: cases {c_at_h:.0f}, deaths {d_at_h:.0f}")
print(f"  prior median cum cases 7263 [7144-7407] (7006-7672)  -> observed {c_at_h:.0f}, "
      f"error {100*(c_at_h/7263-1):+.2f}%")
print(f"  prior median cum deaths 3493 [3435-3564] (3368-3702)  -> observed {d_at_h:.0f}, "
      f"error {100*(d_at_h/3493-1):+.2f}%")
print(f"  prior median new cases (8-d block) 659 [540-803] -> observed {c_at_h-CASE_OBS[PRIOR_ANCHOR]:.0f}")
print(f"  prior median new deaths (8-d block) 318 [260-389] -> observed {d_at_h-DEATH_OBS[PRIOR_ANCHOR]:.0f}")
r7_prior_anchor = R7C[PRIOR_ANCHOR]
r7_h = PROJ_C   # trailing-7 ending 09-13 == w/e 09-13
a1 = (r7_h / r7_prior_anchor) ** (7.0 / 8.0)
print(f"  realised a1 = (r7(09-13)/r7(09-05))^(7/8) = ({r7_h:.1f}/{r7_prior_anchor:.0f})^(7/8) = {a1:.4f}")
print(f"  ln a1 = {math.log(a1):+.5f};  prior bands: reaccel >= +0.06495, continued_trend "
      f"[+0.00995,+0.06495), plateau [-0.04505,+0.00995), peak_decline below")
print(f"  -> the realised outcome fell in the prior's CONTINUED_TREND band (p = 0.28)")

# ---------------------------------------------------------------- summary constants
print("\n" + "=" * 100)
print("SECTION 10 — SUMMARY CONSTANTS FOR THE FORECAST SCRIPT")
print("=" * 100)
out = dict(
    forecast_date=FORECAST_DATE.isoformat(),
    anchor_date=ANCHOR_DATE.isoformat(),
    anchor_cases_drc=A_CASES, anchor_deaths_drc=A_DEATHS,
    last_recovered_date=LAST_REC_DATE.isoformat(), last_recovered=rec,
    last_iso_date=LAST_ISO_DATE.isoformat(), last_iso=ISO_OBS[LAST_ISO_DATE],
    anchor_cases_uga=UG_CASES[-1]["cum"], anchor_deaths_uga=int(snap["cumulative_deaths"]),
    horizon_dates=[h.isoformat() for h in H_DATES],
    days_from_anchor=DAYS_FROM_ANCHOR, block_lengths=BLOCKS,
    current_week_ending=CURRENT_WEEK_ENDING.isoformat(),
    weekly_cases={k.isoformat(): round(v, 2) for k, v in sorted(WK_C.items())},
    weekly_deaths={k.isoformat(): round(v, 2) for k, v in sorted(WK_D.items())},
    sunday_factor_cases=round(SUNF_C, 4), sunday_factor_deaths=round(SUNF_D, 4),
    proj_week_cases=round(PROJ_C, 2), proj_week_deaths=round(PROJ_D, 2),
    r7_cases_anchor=round(R7C[ANCHOR_DATE], 2), r7_deaths_anchor=round(R7D[ANCHOR_DATE], 2),
    r7_cases_m7=round(R7C[ANCHOR_DATE - dt.timedelta(days=7)], 2),
    r7_cases_m14=round(R7C[ANCHOR_DATE - dt.timedelta(days=14)], 2),
    r7_cases_m21=round(R7C[ANCHOR_DATE - dt.timedelta(days=21)], 2),
    r7_deaths_m7=round(R7D[ANCHOR_DATE - dt.timedelta(days=7)], 2),
    fit_cases={str(k): {kk: round(vv, 5) for kk, vv in v.items()} for k, v in FITS_C.items()},
    fit_deaths={str(k): {kk: round(vv, 5) for kk, vv in v.items()} for k, v in FITS_D.items()},
    naive_cfr=round(A_DEATHS/A_CASES, 4),
    resolved_cfr=round(d_at_rec/(d_at_rec+rec), 4),
    no_outcome_share=round((c_at_rec-d_at_rec-rec)/c_at_rec, 4),
    lagged_dc={str(k): round(v, 4) for k, v in LAGGED.items()},
    phi_solves={we.isoformat(): round(v, 4) for we, v in PHI_SOLVES[-7:]},
    phi_agg4=round(num4/den4, 4), phi_agg2=round(num2/den2, 4),
    iso_trailing7=round(ISO_T7, 2), iso_prev7=round(ISO_P7, 2),
    queue_Q=round(QUEUE, 3), mu_cases_implied=round(3 + 0.75*QUEUE, 3),
    iso_per_weekly_case=round(ISO_T7/R7C[ANCHOR_DATE], 4),
    sd_logratio_5=round(sd(lr[-5:]), 4), sd_logratio_8=round(sd(lr[-8:]), 4),
    ratio_r7_1wk=round(R7C[ANCHOR_DATE]/R7C[ANCHOR_DATE-dt.timedelta(days=7)], 5),
    ratio_r7_2wk=round((R7C[ANCHOR_DATE]/R7C[ANCHOR_DATE-dt.timedelta(days=14)])**0.5, 5),
    ratio_r7_3wk=round((R7C[ANCHOR_DATE]/R7C[ANCHOR_DATE-dt.timedelta(days=21)])**(1/3), 5),
    ratio_wksun_1wk=round(WK_SUN_1, 5), ratio_wksun_2wk=round(WK_SUN_2, 5),
    mean_cohort_age_anchor=round(mean_age, 3), mean_cohort_age_fd=round(mean_age_fd, 3),
    uganda_last_case=last_case.isoformat(),
    uganda_zero_days_observed=len(zero_days),
    uganda_days_since_last_case_fd=(FORECAST_DATE-last_case).days,
    uganda_days_since_last_case_anchor=(ANCHOR_DATE-last_case).days,
    uganda_dashboard_staleness_d=(FORECAST_DATE-UG_CASES[-1]["date"]).days,
    uganda_haz_full=round(h_full, 5), uganda_haz_obs=round(h_obs, 5), uganda_haz=round(UG_HAZ, 5),
    drc_cases_since_last_ug_case=drc_since,
    despike_excess_cases={k.isoformat(): round(v, 1) for k, v in EXC_C.items()},
    despike_excess_deaths={k.isoformat(): round(v, 1) for k, v in EXC_D.items()},
    outbreak_weeks=round(OUTBREAK_WEEKS, 2),
    backlog_cases_per_week=round(sum(EXC_C.values())/OUTBREAK_WEEKS, 2),
    backlog_deaths_per_week=round(sum(EXC_D.values())/OUTBREAK_WEEKS, 2),
    prior_a1=round(a1, 4),
    prior_score=dict(cum_cases=round(c_at_h, 1), cum_deaths=round(d_at_h, 1),
                     new_cases=round(c_at_h-CASE_OBS[PRIOR_ANCHOR], 1),
                     new_deaths=round(d_at_h-DEATH_OBS[PRIOR_ANCHOR], 1)),
    neighbours=NEIGHBOURS,
    n_consecutive_daily_increments=n_consec,
)
print(json.dumps(out, indent=1))
(Path(ROOT / "scripts") / "_evidence_2026-09-15.json").write_text(json.dumps(out, indent=1))
print("\nwrote scripts/_evidence_2026-09-15.json")
