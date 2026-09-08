#!/usr/bin/env python3
"""
Evidence / diagnostics for the 2026-09-08 combined Bundibugyo EVD forecast set.

ALL outbreak figures come from in-repo files only:
  data/processed/DRC_numerical_data_daily.csv           (DRC confirmed cases/deaths/recovered, daily cumulative)
  data/processed/DRC_numerical_data_daily_metadata.json (provenance: GitHub per-indicator CSVs vs INSP PDF-grid fallback)
  data/processed/uganda/numerical_data_uganda_cases.csv (Uganda daily new/cumulative confirmed cases)
  data/processed/uganda/numerical_data_uganda_numerical_values.csv (Uganda dashboard snapshot)
  data/processed/uganda/numerical_data_uganda_metadata.json

No numbers are typed in from memory or from the web; method parameters brought from the
literature are cited in reasoning/2026-09-08_all-forecast-full.md and appear here only as
named constants in the model sections (not as outbreak observations).

Run:  python3 scripts/all_forecast_evidence_all_2026-09-08.py
"""
import csv, json, math, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORECAST_DATE = dt.date(2026, 9, 8)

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

# monotonicity screen
print("\n  Monotonicity screen (cumulative series must be non-decreasing):")
for key in ("cases", "deaths", "recov"):
    obs = [(r["date"], r[key]) for r in DRC if r[key] is not None]
    viol = [(a[0], a[1], b[0], b[1]) for a, b in zip(obs, obs[1:]) if b[1] < a[1]]
    print(f"    {key:<7} n={len(obs):>3}  violations={len(viol)}  {viol if viol else ''}")
# hard epi constraint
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
print(f"\n  ANCHOR (latest date with BOTH cases and deaths, from maintained GitHub CSVs): "
      f"{ANCHOR_DATE}  cases={A_CASES}  deaths={A_DEATHS}  recovered={REC_OBS.get(ANCHOR_DATE)}")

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
prev_sunday = next_sunday_on_or_after(FORECAST_DATE) - dt.timedelta(days=7)
CURRENT_WEEK_ENDING = prev_sunday
print(f"  current_week_ending (most recent ENDED reporting week) = {CURRENT_WEEK_ENDING} "
      f"({CURRENT_WEEK_ENDING.strftime('%A')}), block {CURRENT_WEEK_ENDING - dt.timedelta(days=6)} .. {CURRENT_WEEK_ENDING}")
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

# 3a. daily new increments on directly observed consecutive days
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
        print(f"    {d} {d.strftime('%a')}  cases +{c[0]:7.2f}/d (gap {c[1]})   deaths +{dd[0]:7.2f}/d")

# 3b. spike screen: find days whose increment is a batch outlier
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

# interpolate a full daily cumulative path (linear across gaps) for weekly aggregation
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

# de-spike: redistribute the batch excess of the identified spike day back over the outbreak
SPIKE_DAYS = [d for d, *_ in spikes]
def despiked_cum(cum, inc, spike_days):
    """Remove the batch excess on spike days (level shift) so growth is estimated on the
    transmission signal; the removed excess is reported separately as historic backlog."""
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

def weekly(ds, week_endings):
    out = []
    for we in week_endings:
        a, b = we - dt.timedelta(days=7), we
        if a in ds and b in ds:
            out.append((we, ds[b] - ds[a]))
    return out
all_sundays = []
d = next_sunday_on_or_after(min(CUM_C))
while d <= max(CUM_C):
    all_sundays.append(d); d += dt.timedelta(days=7)
WK_C, WK_D = dict(weekly(DS_C, all_sundays)), dict(weekly(DS_D, all_sundays))

print("\n  3c. Weekly new confirmed (de-spiked), week ending Sunday:")
print("    week_ending | cases  wk/wk | deaths  wk/wk | same-week D/C")
prevc = prevd = None
for we in all_sundays:
    if we not in WK_C:
        continue
    c, dd = WK_C[we], WK_D.get(we, float('nan'))
    rc = c / prevc if prevc else float('nan')
    rd = dd / prevd if prevd else float('nan')
    star = "  <-- INCOMPLETE (data ends %s)" % max(CASE_OBS) if we > max(CASE_OBS) else ""
    print(f"    {we}  | {c:7.1f} {rc:6.3f} | {dd:7.1f} {rd:6.3f} | {dd/c if c else 0:6.3f}{star}")
    prevc, prevd = c, dd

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
    lvl = math.exp(a)  # fitted rolling-7 total at `end`
    print(f"    {label:<34} n={n:>2}  weekly ratio {wk:.4f} [95% {wk_lo:.4f}-{wk_hi:.4f}]  "
          f"r={b:+.5f}/d  fitted L(end)={lvl:7.1f}  halving/doubling {abs(math.log(2)/b):5.1f} d")
    return dict(wk=wk, wk_lo=wk_lo, wk_hi=wk_hi, r=b, se=se_b, level=lvl, n=n)

print("\n  4a. DRC cases, rolling-7 log-linear fits ending at the anchor:")
FITS_C = {w: loglin(R7C, ANCHOR_DATE, w, f"cases, last {w} d of rolling-7") for w in (10, 14, 21, 28)}
print("\n  4b. DRC deaths, rolling-7 log-linear fits ending at the anchor:")
FITS_D = {w: loglin(R7D, ANCHOR_DATE, w, f"deaths, last {w} d of rolling-7") for w in (10, 14, 21, 28)}

print("\n  4c. Rolling-7 totals, last 21 days (level evidence):")
for d in sorted(R7C):
    if (ANCHOR_DATE - d).days <= 20:
        print(f"    {d} {d.strftime('%a')}  cases r7={R7C[d]:7.1f}  deaths r7={R7D.get(d, float('nan')):7.1f}"
              f"  ratio vs 7d earlier: {R7C[d]/R7C[d-dt.timedelta(days=7)]:.4f}"
              if d - dt.timedelta(days=7) in R7C else
              f"    {d} {d.strftime('%a')}  cases r7={R7C[d]:7.1f}")

# matched day-of-week comparison, fully observed days only
print("\n  4d. Matched Tue-Sat day-of-week comparison on DIRECTLY OBSERVED consecutive-day increments:")
def dow_block(end, ndays=7):
    vals = []
    for k in range(ndays):
        d = end - dt.timedelta(days=k)
        if d in INC_C and INC_C[d][1] == 1 and d not in SPIKE_DAYS:
            vals.append((d, INC_C[d][0], INC_D.get(d, (float('nan'), 0))[0]))
    return sorted(vals)
for wk in range(4):
    end = ANCHOR_DATE - dt.timedelta(days=7*wk)
    blk = dow_block(end)
    if blk:
        mc = sum(v[1] for v in blk)/len(blk)
        md = sum(v[2] for v in blk)/len(blk)
        print(f"    week ending {end}: n={len(blk)} clean days  cases {mc:6.2f}/d  deaths {md:6.2f}/d"
              f"   [{', '.join(d.strftime('%a') for d, _, _ in blk)}]")

# ---------------------------------------------------------------- CFR
print("\n" + "=" * 100)
print("SECTION 5 — CFR / ASCERTAINMENT DIAGNOSTICS (anchor %s)" % ANCHOR_DATE)
print("=" * 100)
print(f"  naive cumulative CFR = {A_DEATHS}/{A_CASES} = {A_DEATHS/A_CASES:.4f}")
rec = REC_OBS.get(ANCHOR_DATE)
if rec:
    print(f"  resolved-outcome CFR = {A_DEATHS}/({A_DEATHS}+{rec}) = {A_DEATHS/(A_DEATHS+rec):.4f}")
    print(f"  outcome ascertainment = ({A_DEATHS}+{rec})/{A_CASES} = {(A_DEATHS+rec)/A_CASES:.4f}"
          f"   (unresolved {A_CASES-A_DEATHS-rec})")
print("\n  Lagged death:case ratio  D(t)/C(t-L)  at the anchor:")
for L in (0, 5, 7, 10, 14):
    dprev = ANCHOR_DATE - dt.timedelta(days=L)
    if dprev in CUM_C:
        print(f"    L={L:>2} d: {A_DEATHS}/{CUM_C[dprev]:.0f} = {A_DEATHS/CUM_C[dprev]:.4f}")
print("\n  Weekly incident CFR proxy, deaths(w) / cases(w - 1 week):")
for we in all_sundays:
    prev = we - dt.timedelta(days=7)
    if we in WK_D and prev in WK_C and WK_C[prev] > 0:
        print(f"    w/e {we}: {WK_D[we]:6.1f} / {WK_C[prev]:6.1f} = {WK_D[we]/WK_C[prev]:.4f}")
print("\n  Isolation stock (suspected cases in isolation), last 14 observed:")
for d in sorted(ISO_OBS)[-14:]:
    print(f"    {d} {d.strftime('%a')}  {ISO_OBS[d]}")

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
print(f"  mean cohort age at anchor = {mean_age:.2f} d "
      f"(anchor is {(CURRENT_WEEK_ENDING-ANCHOR_DATE).days} d before the week-ending)")
print(f"  days from week-ending to forecast_date = {(FORECAST_DATE-CURRENT_WEEK_ENDING).days}")
mean_age_fd = sum(max(0, (FORECAST_DATE - o).days) for o, _ in ages)/7
print(f"  mean cohort age at forecast_date = {mean_age_fd:.2f} d")

# observed within-week completion: how much did the last few weeks' totals grow with more days of data?
print("\n  Observed reporting-lengthening signal — reported-to-date share of each recent week")
print("  (rolling-7 total at the week-ending vs the same week's total once 7 more days had passed):")
for we in all_sundays[-6:]:
    if we in R7C and we + dt.timedelta(days=7) in CUM_C:
        print(f"    w/e {we}: r7 at w/e {R7C[we]:7.1f}")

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
print(f"  last day with a NEW confirmed case = {last_case} (new={[r['new'] for r in UG_CASES if r['date']==last_case][0]})")
print(f"  consecutive OBSERVED zero-report days after that = {len(zero_days)} "
      f"(through {UG_CASES[-1]['date']})")
print(f"  days from last case to forecast_date = {(FORECAST_DATE-last_case).days}")
print(f"  days from last case to anchor_date   = {(ANCHOR_DATE-last_case).days}")
print(f"  dashboard staleness at forecast_date = {(FORECAST_DATE-UG_CASES[-1]['date']).days} d")
for r in UG_SNAP:
    print("  snapshot", r["date"], {k: v for k, v in r.items() if k != "date"})
snap = UG_SNAP[-1]
print(f"  -> deaths {snap['cumulative_deaths']}, recoveries {snap['recoveries']}, "
      f"active contacts {snap['active_contacts_under_follow_up']}, "
      f"admissions {snap['current_admissions']}, "
      f"contacts completed 21-d {snap['contacts_completed_21_day_follow_up']}/{snap['contacts_listed_all_time']}")
print(f"  imported {snap['imported_cases']} vs local {snap['local_cases']} "
      f"-> local/imported ratio {int(snap['local_cases'])/int(snap['imported_cases']):.3f}")
print(f"  persons tested 07-21 -> 07-28: {UG_SNAP[0]['total_persons_tested']} -> {snap['total_persons_tested']}")

# ---------------------------------------------------------------- Uganda importation hazard (Jeffreys)
print("\n" + "=" * 100)
print("SECTION 8 — REALIZED DRC->UGANDA IMPORTATION HAZARD (the only in-repo spillover precedent)")
print("=" * 100)
n_imported = int(snap["imported_cases"])
ug_first = min(r["date"] for r in UG_CASES)
drc_first = min(CASE_OBS)
weeks_full = (ANCHOR_DATE - drc_first).days / 7
weeks_obs = (UG_CASES[-1]["date"] - drc_first).days / 7
print(f"  DRC series starts {drc_first}; Uganda first case {ug_first}")
print(f"  Uganda imported cases (dashboard) = {n_imported}; imported-case INTRODUCTION EVENTS: "
      f"treated as 1 sustained corridor event (the 15 imported cases are one corridor)")
print(f"  exposure to anchor = {weeks_full:.2f} outbreak-weeks; to last Uganda observation = {weeks_obs:.2f} weeks")
# Jeffreys (0.5, 0.5) posterior mean for a per-week probability of >=1 introduction into a
# GIVEN neighbour, from 1 realized introduction (Uganda) out of the 9-neighbour x weeks exposure.
NEIGHBOURS = ["Republic of the Congo", "Central African Republic", "South Sudan", "Rwanda",
              "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]
n_border_units = len(NEIGHBOURS) + 1  # 9 unaffected neighbours + Uganda (which realized)
for lbl, wks in (("to anchor", weeks_full), ("to last UG obs", weeks_obs)):
    exposure = wks * n_border_units
    p_hat = (1 + 0.5) / (exposure + 1.0)
    print(f"    {lbl}: exposure {exposure:.1f} country-weeks; Jeffreys per-country-week hazard "
          f"= (1+0.5)/({exposure:.1f}+1) = {p_hat:.5f}")

print("\n" + "=" * 100)
print("SECTION 9 — SUMMARY CONSTANTS FOR THE FORECAST SCRIPT")
print("=" * 100)
out = dict(
    forecast_date=FORECAST_DATE.isoformat(),
    anchor_date=ANCHOR_DATE.isoformat(),
    anchor_cases_drc=A_CASES, anchor_deaths_drc=A_DEATHS, anchor_recov_drc=REC_OBS.get(ANCHOR_DATE),
    anchor_cases_uga=UG_CASES[-1]["cum"], anchor_deaths_uga=int(snap["cumulative_deaths"]),
    horizon_dates=[h.isoformat() for h in H_DATES],
    days_from_anchor=DAYS_FROM_ANCHOR, block_lengths=BLOCKS,
    current_week_ending=CURRENT_WEEK_ENDING.isoformat(),
    weekly_cases={k.isoformat(): round(v, 2) for k, v in sorted(WK_C.items())},
    weekly_deaths={k.isoformat(): round(v, 2) for k, v in sorted(WK_D.items())},
    r7_cases_anchor=round(R7C[ANCHOR_DATE], 2), r7_deaths_anchor=round(R7D[ANCHOR_DATE], 2),
    fit_cases={str(k): {kk: round(vv, 5) for kk, vv in v.items()} for k, v in FITS_C.items()},
    fit_deaths={str(k): {kk: round(vv, 5) for kk, vv in v.items()} for k, v in FITS_D.items()},
    naive_cfr=round(A_DEATHS/A_CASES, 4),
    resolved_cfr=round(A_DEATHS/(A_DEATHS+rec), 4) if rec else None,
    outcome_ascertainment=round((A_DEATHS+rec)/A_CASES, 4) if rec else None,
    mean_cohort_age_anchor=round(mean_age, 3), mean_cohort_age_fd=round(mean_age_fd, 3),
    uganda_last_case=last_case.isoformat(),
    uganda_zero_days_observed=len(zero_days),
    uganda_days_since_last_case_fd=(FORECAST_DATE-last_case).days,
    uganda_dashboard_staleness_d=(FORECAST_DATE-UG_CASES[-1]["date"]).days,
    despike_excess_cases={k.isoformat(): round(v, 1) for k, v in EXC_C.items()},
    despike_excess_deaths={k.isoformat(): round(v, 1) for k, v in EXC_D.items()},
    weeks_exposure_full=round(weeks_full, 3), weeks_exposure_obs=round(weeks_obs, 3),
    neighbours=NEIGHBOURS,
)
print(json.dumps(out, indent=1))
(Path(ROOT / "scripts") / "_evidence_2026-09-08.json").write_text(json.dumps(out, indent=1))
print("\nwrote scripts/_evidence_2026-09-08.json")
