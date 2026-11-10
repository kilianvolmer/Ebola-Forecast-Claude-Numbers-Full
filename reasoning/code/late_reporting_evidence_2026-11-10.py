#!/usr/bin/env python3
"""
Evidence arithmetic for the late-reporting (backfill) nowcast.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-11-10.

THIS SCRIPT SETS NO PARAMETER -- it only measures.  Every number printed here is a
transformation of data/processed/DRC_numerical_data_daily.csv, its metadata JSON,
outdated_INSP_reports.csv, or the previous rounds' own published outputs.

Sections mirror the write-up reasoning/2026-11-10_future-underreporting-full.md:
  3.1  weekly report-date totals (cumulative-boundary differencing)
  3.1b the Sunday-completion factor -- the "new regime" of the 2026-11-03 run collapsed
  3.1c four views of the within-week trend r
  3.2  day-of-week factors
  3.3  dispersion (weekly / like-for-like blocks)
  3.4  lumpy-backfill detector
  3.5  the congestion gauge
  3.6  death-attribution signals
  3.7  cadence, parser, provenance, re-issues -- the 2026-11-02 row is absent entirely
  3.8  the revision triangle against the 2026-11-03 vintage (two back-fills this week)
  9    scoring the 2026-11-03 forecast

Writes reasoning/code/_late_evidence_2026-11-10.json
Interpreter: /usr/bin/python3
"""
import csv
import json
import statistics as st
from datetime import date, timedelta
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"
META = ROOT / "data/processed/DRC_numerical_data_daily_metadata.json"
OUTDATED = ROOT / "data/processed/outdated_INSP_reports.csv"
OUT_JSON = ROOT / "reasoning/code/_late_evidence_2026-11-10.json"

FORECAST_DATE = date(2026, 11, 10)
CWE = date(2026, 11, 8)           # current_week_ending, re-derived and asserted below
CWS = CWE - timedelta(days=6)     # Mon 2026-11-02

C = "national_cumulative_confirmed_cases"
D = "national_cumulative_confirmed_deaths"
R = "national_cumulative_recovered_cases"
I = "national_suspected_cases_in_isolation"

OUT = {}


def load():
    return {date.fromisoformat(r["date"]): r for r in csv.DictReader(DAILY.open())}


ROWS = load()


def g(d, col):
    r = ROWS.get(d)
    if r is None:
        return None
    v = r[col]
    return int(v) if v not in (None, "") else None


def span(d0, d1, col):
    """Cumulative difference col(d1) - col(d0); None if either endpoint is missing."""
    a, b = g(d0, col), g(d1, col)
    return None if (a is None or b is None) else b - a


def blocks(d0, d1, col):
    """Resolvable increments in (d0, d1].  A run of absent values merges into one
    multi-day block, so the absent 2026-11-02 ROW costs resolution, never mass."""
    out, prev_d, prev_v = [], d0, g(d0, col)
    d = d0 + timedelta(days=1)
    while d <= d1:
        v = g(d, col)
        if v is not None and prev_v is not None:
            out.append((d, (d - prev_d).days, v - prev_v))
            prev_d, prev_v = d, v
        elif v is not None:
            prev_d, prev_v = d, v
        d += timedelta(days=1)
    return out


def cv_series(vals):
    return st.pstdev(vals) / st.mean(vals) * (len(vals) / (len(vals) - 1)) ** 0.5 \
        if len(vals) > 1 and st.mean(vals) else None


def hdr(t):
    print("\n" + "=" * 78)
    print(t)
    print("=" * 78)


# ---------------------------------------------------------------- frame ----
hdr("FRAME")
cum_dates = sorted(d for d in ROWS if g(d, C) is not None or g(d, D) is not None)
anchor_date = cum_dates[-1]
anchor_cases = [g(d, C) for d in cum_dates if g(d, C) is not None][-1]
anchor_deaths = [g(d, D) for d in cum_dates if g(d, D) is not None][-1]
cwe_derived = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert cwe_derived == CWE and CWE.weekday() == 6, (cwe_derived, CWE)
n_flow = max(0, min((anchor_date - CWS).days + 1, 7))
print(f"forecast_date       {FORECAST_DATE} ({FORECAST_DATE.strftime('%A')})")
print(f"anchor_date         {anchor_date} ({anchor_date.strftime('%A')})  "
      f"cases {anchor_cases}  deaths {anchor_deaths}")
print(f"current_week_ending {CWE} ({CWE.strftime('%A')})   cohort {CWS} .. {CWE}")
print(f"feed staleness at forecast_date: {(FORECAST_DATE - anchor_date).days} d")
print(f"days of FLOW observed in the cohort week: {n_flow}/7 "
      f"(cumulative-boundary differencing {CWS - timedelta(days=1)} -> {anchor_date})")
cb = blocks(CWS - timedelta(days=1), min(anchor_date, CWE), C)
db = blocks(CWS - timedelta(days=1), min(anchor_date, CWE), D)
print(f"cases   resolvable blocks: {[(str(a), n, v) for a, n, v in cb]}")
print(f"deaths  resolvable blocks: {[(str(a), n, v) for a, n, v in db]}")
print(f"  -> cases {sum(1 for _, n, _ in cb if n == 1)} single-day + "
      f"{sum(1 for _, n, _ in cb if n > 1)} merged block(s); "
      f"deaths {sum(1 for _, n, _ in db if n == 1)} single-day + "
      f"{sum(1 for _, n, _ in db if n > 1)} merged block(s)")
# whole-series data quality
alld = sorted(ROWS)
mono_v = ordr_v = 0
for col in (C, D, R):
    seq = [(d, g(d, col)) for d in alld if g(d, col) is not None]
    mono_v += sum(1 for (a, x), (b, y) in zip(seq, seq[1:]) if y < x)
for d in alld:
    if g(d, C) is not None and g(d, D) is not None and g(d, D) > g(d, C):
        ordr_v += 1
absent_rows = [d for d in (alld[0] + timedelta(days=i)
                           for i in range((alld[-1] - alld[0]).days + 1))
               if d not in ROWS]
print(f"data quality: {len(ROWS)} rows, {mono_v} monotonicity violations, "
      f"{ordr_v} ordering violations (deaths>cases)")
print(f"absent ROWS across the whole series: {[str(x) for x in absent_rows]}")
cov0, cov1 = date(2026, 10, 12), anchor_date
ndays = (cov1 - cov0).days + 1
print(f"publication coverage {cov0}..{cov1}: "
      f"cases {sum(1 for i in range(ndays) if g(cov0 + timedelta(days=i), C) is not None)}"
      f"/{ndays}; deaths "
      f"{sum(1 for i in range(ndays) if g(cov0 + timedelta(days=i), D) is not None)}/{ndays}")
OUT["frame"] = dict(forecast_date=str(FORECAST_DATE), anchor_date=str(anchor_date),
                    anchor_cases=anchor_cases, anchor_deaths=anchor_deaths,
                    current_week_ending=str(CWE), cohort_start=str(CWS),
                    n_flow_days=n_flow, n_rows=len(ROWS),
                    case_blocks=[(str(a), n, v) for a, n, v in cb],
                    death_blocks=[(str(a), n, v) for a, n, v in db],
                    mono_violations=mono_v, order_violations=ordr_v,
                    absent_rows=[str(x) for x in absent_rows],
                    staleness_days=(FORECAST_DATE - anchor_date).days)

# ------------------------------------------- 3.1  weekly report-date totals ----
hdr("3.1  WEEKLY REPORT-DATE TOTALS  (differences of CUMULATIVE values at the "
    "week boundaries, so interior gaps cost resolution, never mass)")
weekly = {}
w = date(2026, 8, 16)
print(f"{'week ending':12s} {'cases':>6s} {'deaths':>7s} {'d:c':>6s} {'isoN':>5s} "
      f"{'isoMean':>8s} {'gauge':>6s}")
while w <= CWE:
    prev = w - timedelta(days=7)
    cc = span(prev, min(w, anchor_date), C)
    dd = span(prev, min(w, anchor_date), D)
    isos = [g(w - timedelta(days=6) + timedelta(days=i), I) for i in range(7)]
    isos = [x for x in isos if x is not None]
    im = st.mean(isos) if isos else None
    full = w <= anchor_date
    gauge = (im / cc) if (im and cc and full) else None
    weekly[str(w)] = dict(cases=cc, deaths=dd, dc=(dd / cc if cc else None),
                          iso_n=len(isos), iso_mean=im, gauge=gauge,
                          days=(min(w, anchor_date) - prev).days, complete=full)
    print(f"{str(w):12s} {cc:6d} {dd:7d} {dd / cc:6.3f} {len(isos):5d} "
          f"{im:8.1f} {('%.3f' % gauge) if gauge else '  (part)':>6s}"
          f"{'' if full else f'   <- only {(min(w, anchor_date) - prev).days}/7 days of flow'}")
    w += timedelta(days=7)

print("\nLIKE-FOR-LIKE Mon-Sat blocks (no imputed day on either side):")
ms = {}
for we in [date(2026, 10, 4), date(2026, 10, 11), date(2026, 10, 18),
           date(2026, 10, 25), date(2026, 11, 1), CWE]:
    sun_prev, sat = we - timedelta(days=7), we - timedelta(days=1)
    cc, dd = span(sun_prev, sat, C), span(sun_prev, sat, D)
    isos = [g(sun_prev + timedelta(days=i), I) for i in range(1, 7)]
    isos_ok = [x for x in isos if x is not None]
    im = st.mean(isos_ok)
    ms[str(we)] = dict(cases=cc, deaths=dd, dc=dd / cc, iso_mean=im, iso_n=len(isos_ok),
                       gauge=im / cc)
    print(f"  {we}  cases {cc:4d}  deaths {dd:4d}  d:c {dd / cc:.3f}  "
          f"iso mean {im:7.2f} (n={len(isos_ok)})  gauge {im / cc:.3f}")

# Tue-Sat sub-block: the only window with an isolation reading on EVERY day of both
# the cohort week and the week before it (2026-11-02 has no row at all).
print("\n  Tue-Sat isolation sub-block (the only window complete on BOTH sides):")
tsa = [g(date(2026, 10, 27) + timedelta(days=i), I) for i in range(5)]
tsb = [g(date(2026, 11, 3) + timedelta(days=i), I) for i in range(5)]
print(f"    wk ending 2026-11-01: {tsa} mean {st.mean(tsa):.2f}")
print(f"    wk ending {CWE}: {tsb} mean {st.mean(tsb):.2f}  "
      f"({100 * (st.mean(tsb) / st.mean(tsa) - 1):+.1f}%)")

print("\nCohort-week increments (Mon 2026-11-02 .. Sat 2026-11-07):")
for i in range(7):
    d = CWS + timedelta(days=i)
    inrow = d in ROWS
    cinc = next((v for a, n, v in cb if a == d), None)
    dinc = next((v for a, n, v in db if a == d), None)
    nblk = next((n for a, n, v in cb if a == d), None)
    print(f"  {d} {d.strftime('%a')}  "
          f"{'NO ROW IN THE SERIES' if not inrow else ''}"
          f"{'' if cinc is None else f'cases +{cinc}' + (f' (block of {nblk} days)' if nblk and nblk > 1 else '')}"
          f"{'' if dinc is None else f'   deaths +{dinc}'}"
          f"{'' if g(d, I) is None else f'   iso {g(d, I)}'}"
          f"{'' if g(d, R) is None else f'   rec {g(d, R)}'}")
mc, md_ = ms[str(CWE)]["cases"], ms[str(CWE)]["deaths"]
pc, pd_ = ms["2026-11-01"]["cases"], ms["2026-11-01"]["deaths"]
print(f"  6-day Mon-Sat total: cases {mc} ({mc / 6:.1f}/day) vs {pc} ({pc / 6:.1f}/day) "
      f"last week -> {100 * (mc / pc - 1):+.1f}%")
print(f"                       deaths {md_} ({md_ / 6:.1f}/day) vs {pd_} ({pd_ / 6:.1f}/day) "
      f"-> {100 * (md_ / pd_ - 1):+.1f}%")
OUT["weekly"] = weekly
OUT["mon_sat"] = ms
OUT["tue_sat_iso"] = dict(prev=tsa, cohort=tsb, prev_mean=st.mean(tsa),
                          cohort_mean=st.mean(tsb))

# ------------------------------------------------ 3.1b the Sunday factor ----
hdr("3.1b  THE SUNDAY-COMPLETION FACTOR  (Sunday increment / its own week's "
    "Mon-Sat mean) -- the 2026-11-03 run's 'settled new regime' has collapsed")
sun_c, sun_d = [], []
for we in [date(2026, 9, 27), date(2026, 10, 4), date(2026, 10, 11), date(2026, 10, 18),
           date(2026, 10, 25), date(2026, 11, 1)]:
    sat = we - timedelta(days=1)
    sc, sd = span(sat, we, C), span(sat, we, D)
    mcs = span(we - timedelta(days=7), sat, C) / 6
    mds = span(we - timedelta(days=7), sat, D) / 6
    sun_c.append((str(we), sc / mcs))
    sun_d.append((str(we), sd / mds))
    print(f"  {we}  cases +{sc:3d} / {mcs:5.2f} = {sc / mcs:.3f}   "
          f"deaths +{sd:3d} / {mds:5.2f} = {sd / mds:.3f}")
fc = [v for _, v in sun_c]
fd = [v for _, v in sun_d]
print(f"\n  cases  all six: mean {st.mean(fc):.3f} sd {st.stdev(fc):.3f}  "
      f"range {min(fc):.3f}-{max(fc):.3f}")
print(f"  deaths all six: mean {st.mean(fd):.3f} sd {st.stdev(fd):.3f}  "
      f"range {min(fd):.3f}-{max(fd):.3f}")
print(f"  the 2026-11-03 run used 1.40 / 1.32 on three consecutive readings "
      f"(1.408/1.496/1.398); the NEXT reading was {fc[-1]:.3f} / {fd[-1]:.3f}.")
print("  -> the Sunday factor is NOT a stable estimable feature; it oscillates.")
OUT["sunday_factor"] = dict(cases=sun_c, deaths=sun_d,
                            cases_mean=st.mean(fc), cases_sd=st.stdev(fc),
                            deaths_mean=st.mean(fd), deaths_sd=st.stdev(fd))

# --------------------------------------------------- 3.1c views of r ----
hdr("3.1c  FOUR VIEWS OF THE WITHIN-WEEK TREND r  (weekly factor)")
SF_C, SF_D = 1.12, 1.06           # central Sunday factors chosen in the nowcast script
comp_c = mc + SF_C * mc / 6
comp_d = md_ + SF_D * md_ / 6
print(f"  cohort week completed at Sunday factors {SF_C}/{SF_D}: "
      f"cases {comp_c:.1f}, deaths {comp_d:.1f}  "
      f"(prior week, now COMPLETE and observed: "
      f"{weekly['2026-11-01']['cases']} / {weekly['2026-11-01']['deaths']})")
views = {}
views["one week, completed"] = (comp_c / weekly["2026-11-01"]["cases"],
                                comp_d / weekly["2026-11-01"]["deaths"])
views["Mon-Sat like-for-like"] = (mc / pc, md_ / pd_)
two_c = ms["2026-10-25"]["cases"]
two_d = ms["2026-10-25"]["deaths"]
views["two weeks Mon-Sat (per wk)"] = ((mc / two_c) ** 0.5, (md_ / two_d) ** 0.5)
last4c = (weekly["2026-10-18"]["cases"] + weekly["2026-10-25"]["cases"]
          + weekly["2026-11-01"]["cases"] + comp_c)
prev4c = (weekly["2026-09-20"]["cases"] + weekly["2026-09-27"]["cases"]
          + weekly["2026-10-04"]["cases"] + weekly["2026-10-11"]["cases"])
last4d = (weekly["2026-10-18"]["deaths"] + weekly["2026-10-25"]["deaths"]
          + weekly["2026-11-01"]["deaths"] + comp_d)
prev4d = (weekly["2026-09-20"]["deaths"] + weekly["2026-09-27"]["deaths"]
          + weekly["2026-10-04"]["deaths"] + weekly["2026-10-11"]["deaths"])
views["four on the previous four (per wk)"] = ((last4c / prev4c) ** 0.25,
                                               (last4d / prev4d) ** 0.25)
for k, (a, b) in views.items():
    print(f"  {k:36s} cases {a:.3f}   deaths {b:.3f}")
cvs = [a for a, _ in views.values()]
print(f"  -> case views span {min(cvs):.3f}-{max(cvs):.3f}, mean {st.mean(cvs):.3f}")
print(f"     (four-on-four totals: cases {last4c:.1f}/{prev4c}, "
      f"deaths {last4d:.1f}/{prev4d})")
OUT["r_views"] = {k: list(v) for k, v in views.items()}
OUT["completed_cohort"] = dict(cases=comp_c, deaths=comp_d, sf=[SF_C, SF_D])

# -------------------------------------------------------- 3.2 day of week ----
hdr("3.2  DAY-OF-WEEK FACTORS")


def dow_table(col, weeks):
    acc = {i: [] for i in range(7)}
    for we in weeks:
        bl = blocks(we - timedelta(days=7), we, col)
        if len(bl) != 7:
            continue
        tot = sum(v for _, _, v in bl) / 7
        for d, n, v in bl:
            acc[(d.weekday())].append(v / tot)
    return {i: (st.mean(v) if v else None) for i, v in acc.items()}


names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
early = [date(2026, 8, 16) + timedelta(days=7 * i) for i in range(8)]
recent = [date(2026, 10, 11), date(2026, 10, 18), date(2026, 10, 25), date(2026, 11, 1)]
for col, lab in ((C, "cases"), (D, "deaths")):
    for weeks, tag in ((early, "8 wks ending <= 2026-10-04"),
                       (recent, "4 wks ending 10-11 .. 11-01")):
        t = dow_table(col, weeks)
        print(f"  {lab:6s} {tag:28s} " +
              "  ".join(f"{names[i]} {t[i]:.3f}" if t[i] else f"{names[i]}  n/a"
                        for i in range(7)))
        OUT.setdefault("dow", {})[f"{lab}|{tag}"] = {names[i]: t[i] for i in range(7)}
sats = [(str(d), v) for d, n, v in blocks(date(2026, 10, 1), anchor_date, C)
        if n == 1 and d.weekday() == 5]
print(f"  Saturday case increments in order: {sats}")
satd = [(str(d), v) for d, n, v in blocks(date(2026, 10, 1), anchor_date, D)
        if n == 1 and d.weekday() == 5]
print(f"  Saturday death increments in order: {satd}")
OUT["saturdays"] = dict(cases=sats, deaths=satd)

# ----------------------------------------------------------- 3.3 dispersion ----
hdr("3.3  DISPERSION  (raw CV of resolvable SINGLE-DAY increments)")
disp = {}
w = date(2026, 8, 16)
print(f"{'week ending':12s} {'cases n':>8s} {'CV':>7s} | {'deaths n':>9s} {'CV':>7s}")
while w <= CWE:
    cvals = [v for _, n, v in blocks(w - timedelta(days=7), min(w, anchor_date), C) if n == 1]
    dvals = [v for _, n, v in blocks(w - timedelta(days=7), min(w, anchor_date), D) if n == 1]
    ccv, dcv = cv_series(cvals), cv_series(dvals)
    disp[str(w)] = dict(cases_cv=ccv, cases_n=len(cvals), deaths_cv=dcv, deaths_n=len(dvals))
    print(f"{str(w):12s} {len(cvals):8d} {('%.3f' % ccv) if ccv else '  n/a':>7s} | "
          f"{len(dvals):9d} {('%.3f' % dcv) if dcv else '  n/a':>7s}")
    w += timedelta(days=7)
med_c = st.median([v["cases_cv"] for k, v in disp.items()
                   if v["cases_cv"] and k <= "2026-10-04"])
med_d = st.median([v["deaths_cv"] for k, v in disp.items()
                   if v["deaths_cv"] and k <= "2026-10-04"])
print(f"  8-week medians (weeks ending <= 2026-10-04): cases {med_c:.3f}  deaths {med_d:.3f}")

print("\n  LIKE-FOR-LIKE: the cohort week resolves only Wed..Sat into single days "
      "(2026-11-02 has no row, so 11-02+11-03 arrive as one merged block).")
print("  So the honest comparison is the Wed-Sat sub-block on both sides:")
ws = {}
for we in [date(2026, 10, 4), date(2026, 10, 18), date(2026, 10, 25),
           date(2026, 11, 1), CWE]:
    wed = we - timedelta(days=4)
    cvals = [v for _, n, v in blocks(wed - timedelta(days=1),
                                     min(we - timedelta(days=1), anchor_date), C) if n == 1]
    dvals = [v for _, n, v in blocks(wed - timedelta(days=1),
                                     min(we - timedelta(days=1), anchor_date), D) if n == 1]
    ws[str(we)] = dict(cases=cvals, cases_cv=cv_series(cvals),
                       deaths=dvals, deaths_cv=cv_series(dvals))
    print(f"    wk ending {we}  cases {cvals} CV "
          f"{('%.3f' % cv_series(cvals)) if cv_series(cvals) else 'n/a'}"
          f"   deaths {dvals} CV "
          f"{('%.3f' % cv_series(dvals)) if cv_series(dvals) else 'n/a'}")
cohort_c = [v for _, n, v in cb if n == 1]
cohort_d = [v for _, n, v in db if n == 1]
print(f"\n  cohort-week single-day increments: cases {cohort_c} -> CV "
      f"{cv_series(cohort_c):.3f}; deaths {cohort_d} -> CV {cv_series(cohort_d):.3f}")
print(f"  merged blocks: cases +{[v for _, n, v in cb if n > 1]} over "
      f"{[n for _, n, v in cb if n > 1]} days; deaths +{[v for _, n, v in db if n > 1]}")
OUT["dispersion"] = dict(weekly=disp, wed_sat=ws, median8_cases=med_c,
                         median8_deaths=med_d,
                         cohort_case_singles=cohort_c, cohort_death_singles=cohort_d,
                         cohort_case_cv=cv_series(cohort_c),
                         cohort_death_cv=cv_series(cohort_d))

# ------------------------------------------------- 3.4 backfill detector ----
hdr("3.4  LUMPY-BACKFILL DETECTOR  (ratio >= 2.0x trailing 7-day median AND "
    "excess >= 30 events)")
RATIO, EXCESS = 2.0, 30


def detect(col, d0, d1):
    flagged, total, mx = 0, 0, None
    for d, n, v in blocks(d0 - timedelta(days=1), d1, col):
        if n != 1:
            continue
        hist = [vv for dd, nn, vv in blocks(d - timedelta(days=11),
                                            d - timedelta(days=1), col) if nn == 1]
        if len(hist) < 4:
            continue
        m = st.median(hist[-7:])
        total += v
        if v >= RATIO * m and v - m >= EXCESS:
            flagged += v - m
        if mx is None or v > mx[1]:
            mx = (d, v, m, v / m if m else None, v - m)
    return flagged, total, mx


OUT["detector"] = {}
for col, lab in ((C, "cases"), (D, "deaths")):
    for wks in (4, 8):
        d1 = anchor_date
        d0 = d1 - timedelta(days=7 * wks - 1)
        f, t, mx = detect(col, d0, d1)
        print(f"  {lab:6s} {wks}-week window {d0}..{d1}: flagged {f} / {t} = "
              f"{100 * f / t if t else 0:.1f}%")
        OUT["detector"][f"{lab}_{wks}wk"] = dict(flagged=f, total=t)
    f, t, mx = detect(col, CWS, min(anchor_date, CWE))
    print(f"  {lab:6s} cohort-week largest resolvable single day: {mx[0]} +{mx[1]} vs "
          f"trailing 7-day median {mx[2]:.1f} -> ratio {mx[3]:.3f}, excess {mx[4]:+.1f} "
          f"-> {'FLAG' if (mx[3] >= RATIO and mx[4] >= EXCESS) else 'no flag'}")
    OUT["detector"][f"{lab}_cohort_max"] = [str(mx[0]), mx[1], mx[2], mx[3], mx[4]]
# the merged block, tested as a 2-day average
for col, lab in ((C, "cases"), (D, "deaths")):
    blk = [(a, n, v) for a, n, v in (cb if col == C else db) if n > 1]
    if blk:
        a, n, v = blk[0]
        hist = [vv for dd, nn, vv in blocks(a - timedelta(days=12),
                                            a - timedelta(days=2), col) if nn == 1]
        m = st.median(hist[-7:])
        print(f"  {lab:6s} merged 2-day block ending {a}: +{v} = {v / n:.1f}/day vs "
              f"trailing median {m:.1f} -> ratio {v / n / m:.3f} (not individually testable)")
        OUT["detector"][f"{lab}_merged_block"] = [str(a), n, v, m, v / n / m]
lastflag = None
for col in (C, D):
    for d, n, v in blocks(date(2026, 6, 1), anchor_date, col):
        if n != 1:
            continue
        hist = [vv for dd, nn, vv in blocks(d - timedelta(days=11),
                                            d - timedelta(days=1), col) if nn == 1]
        if len(hist) < 4:
            continue
        m = st.median(hist[-7:])
        if v >= RATIO * m and v - m >= EXCESS:
            lastflag = d if lastflag is None or d > lastflag else lastflag
print(f"  last flagged dump on either metric: {lastflag} "
      f"({(anchor_date - lastflag).days} days before the anchor)")
OUT["detector"]["last_flag"] = str(lastflag)
OUT["detector"]["last_flag_days_before_anchor"] = (anchor_date - lastflag).days

# -------------------------------------------------- 3.5 congestion gauge ----
hdr("3.5  CONGESTION GAUGE  (mean isolation stock / confirmations, Mon-Sat)")
path = [(k, v["gauge"]) for k, v in ms.items()]
print("  Mon-Sat gauge path: " + "  ".join(f"{k[5:]} {v:.3f}" for k, v in path))
a, b = ms["2026-11-01"], ms[str(CWE)]
print(f"  week on week: pool {a['iso_mean']:.2f} (n={a['iso_n']}) -> "
      f"{b['iso_mean']:.2f} (n={b['iso_n']}) "
      f"({100 * (b['iso_mean'] / a['iso_mean'] - 1):+.1f}%); confirmations "
      f"{a['cases']} -> {b['cases']} ({100 * (b['cases'] / a['cases'] - 1):+.1f}%); "
      f"gauge {a['gauge']:.3f} -> {b['gauge']:.3f} "
      f"({100 * (b['gauge'] / a['gauge'] - 1):+.1f}%)")
print(f"  on the Tue-Sat window complete on both sides the pool moves "
      f"{st.mean(tsa):.1f} -> {st.mean(tsb):.1f} ({100 * (st.mean(tsb) / st.mean(tsa) - 1):+.1f}%)"
      f" -- i.e. the gauge rise is almost entirely the DENOMINATOR falling")
print(f"  last five Mon-Sat readings mean "
      f"{st.mean([v for k, v in path if k >= '2026-10-11']):.3f}; "
      f"this week {b['gauge']:.3f} is the series maximum on this measure")
allio = [(d, g(d, I)) for d in alld if g(d, I) is not None]
mxio = max(allio, key=lambda t: t[1])
print(f"  cohort-week isolation readings: "
      f"{[g(CWS + timedelta(days=i), I) for i in range(7) if g(CWS + timedelta(days=i), I)]}")
print(f"  previous-week readings:         "
      f"{[g(CWS - timedelta(days=7) + timedelta(days=i), I) for i in range(7) if g(CWS - timedelta(days=7) + timedelta(days=i), I)]}")
print(f"  series maximum isolation stock: {mxio[1]} on {mxio[0]}")
inv_d = date(2026, 8, 4)
print(f"  national_suspected_cases_under_investigation: last value "
      f"{g(inv_d, 'national_suspected_cases_under_investigation')} on {inv_d} "
      f"-> {(anchor_date - inv_d).days} days stale (the testing-scale-up confounder "
      f"stays entirely unobservable)")
OUT["gauge"] = dict(path=path, series_max=[str(mxio[0]), mxio[1]],
                    under_investigation_stale_days=(anchor_date - inv_d).days)

# ------------------------------------------------- 3.6 death attribution ----
hdr("3.6  DEATH-ATTRIBUTION SIGNALS")
print("  (a) report-date death:case ratio")
print("      full weeks : " + "  ".join(
    f"{k[5:]} {v['dc']:.3f}" for k, v in weekly.items() if v["complete"]))
print("      Mon-Sat    : " + "  ".join(f"{k[5:]} {v['dc']:.3f}" for k, v in ms.items()))
pool2 = ((ms["2026-11-01"]["deaths"] + ms[str(CWE)]["deaths"])
         / (ms["2026-11-01"]["cases"] + ms[str(CWE)]["cases"]))
pool3 = ((ms["2026-10-25"]["deaths"] + ms["2026-11-01"]["deaths"] + ms[str(CWE)]["deaths"])
         / (ms["2026-10-25"]["cases"] + ms["2026-11-01"]["cases"] + ms[str(CWE)]["cases"]))
pre = [weekly[str(w)]["dc"] for w in [date(2026, 9, 13), date(2026, 9, 20),
                                      date(2026, 9, 27), date(2026, 10, 4),
                                      date(2026, 10, 11), date(2026, 10, 18)]]
print(f"      two-week pooled Mon-Sat {pool2:.3f}; three-week pooled {pool3:.3f}; "
      f"pre-episode 6-week band {min(pre):.3f}-{max(pre):.3f} (mean {st.mean(pre):.3f})")

print("\n  (b) cumulative apparent CFR (deaths/cases) and its weekly drift per day")
cfr_pts, drifts = [], []
for w in [date(2026, 9, 13), date(2026, 9, 20), date(2026, 9, 27), date(2026, 10, 4),
          date(2026, 10, 11), date(2026, 10, 18), date(2026, 10, 25), date(2026, 11, 1),
          anchor_date]:
    if g(w, C) and g(w, D):
        cfr_pts.append((w, g(w, D) / g(w, C)))
for (d0, v0), (d1, v1) in zip(cfr_pts, cfr_pts[1:]):
    dr = (v1 - v0) / (d1 - d0).days
    drifts.append(((str(d0), str(d1)), dr))
    print(f"      {d0} {v0:.5f} -> {d1} {v1:.5f}   drift {dr:+.6f}/day"
          + ("   <-- OUTSIDE the +/-0.0006/day band" if abs(dr) > 0.0006 else ""))

print("\n  (c) resolved-outcome CFR  deaths/(deaths+recovered)")
ro = []
for w in [date(2026, 10, 11), date(2026, 10, 18), date(2026, 10, 25), date(2026, 11, 1),
          anchor_date]:
    if g(w, D) and g(w, R):
        ro.append((w, g(w, D) / (g(w, D) + g(w, R))))
for (d0, v0), (d1, v1) in zip(ro, ro[1:]):
    print(f"      {d0} {v0:.5f} -> {d1} {v1:.5f}   change {v1 - v0:+.5f}")

print("\n  (d) unresolved share of confirmed cases  1 - (deaths+recovered)/cases")
un = []
for w in [date(2026, 10, 11), date(2026, 10, 18), date(2026, 10, 25), date(2026, 11, 1),
          anchor_date]:
    if g(w, D) and g(w, R) and g(w, C):
        un.append((w, 1 - (g(w, D) + g(w, R)) / g(w, C)))
for (d0, v0), (d1, v1) in zip(un, un[1:]):
    print(f"      {d0} {v0:.5f} -> {d1} {v1:.5f}   change {v1 - v0:+.5f}")

print("\n  (e) recoveries per day, Mon-Sat")
recs = {}
for we in [date(2026, 10, 18), date(2026, 10, 25), date(2026, 11, 1), CWE]:
    sat, sun_prev = we - timedelta(days=1), we - timedelta(days=7)
    v = span(sun_prev, min(sat, anchor_date), R) / 6
    recs[str(we)] = v
    print(f"      wk ending {we}: {v:.1f}/day")
OUT["death_attribution"] = dict(
    dc_weekly={k: v["dc"] for k, v in weekly.items()},
    dc_mon_sat={k: v["dc"] for k, v in ms.items()},
    dc_pooled_2wk=pool2, dc_pooled_3wk=pool3,
    dc_pre_band=[min(pre), max(pre)], dc_pre_mean=st.mean(pre),
    cfr=[(str(d), v) for d, v in cfr_pts], cfr_drift=drifts,
    resolved_cfr=[(str(d), v) for d, v in ro],
    unresolved=[(str(d), v) for d, v in un], recoveries_per_day=recs)

# --------------------------------- 3.7 cadence, parser, provenance, re-issues ----
hdr("3.7  CADENCE, PARSER, PROVENANCE, RE-ISSUES")
meta = json.loads(META.read_text())
live = {k.split("__")[1]: v["latest_date"] for k, v in meta["github"]["files"].items()}
print("  GitHub mirror latest dates:")
for k, v in live.items():
    print(f"    {k:45s} {v}")
mirror_live = max(v for k, v in live.items() if k in
                  (C, D, R, I))
print(f"  -> mirror reaches {mirror_live}, "
      f"{(anchor_date - date.fromisoformat(mirror_live)).days} day(s) behind the anchor")
gapf = {e["date"]: e for e in meta["insp_gap_fallbacks"]}
fb = meta["insp_fallback"]
print(f"  direct INSP parse (insp_fallback): {fb['date']} = N{fb['report_number']} "
      f"{fb['post_url']}")
print(f"     pdf: {fb['pdf_url']}")
print("  cohort-week provenance:")
prov = {}
for i in range(7):
    d = CWS + timedelta(days=i)
    ds = str(d)
    src = []
    if date.fromisoformat(mirror_live) >= d and d in ROWS:
        src.append("mirror")
    if ds in gapf:
        src.append(f"parser N{gapf[ds].get('report_number')}")
    if ds == fb["date"]:
        src.append(f"parser N{fb['report_number']}")
    prov[ds] = src
    print(f"    {d} {d.strftime('%a')}  "
          f"{'+'.join(src) if src else '*** NO ROW IN THE SERIES ***'}")
print("\n  sitrep numbering recorded in the metadata, 2026-10-09 onwards:")
nums = sorted(set([(e["date"], int(e["report_number"])) for e in meta["insp_gap_fallbacks"]
                   if e["date"] >= "2026-10-09"] + [(fb["date"], int(fb["report_number"]))]
                  + [(c["date"], int(c["report_number"]))
                     for c in meta["github_parser_conflicts"] if c["date"] >= "2026-10-09"]))
ok = True
for ds, n in nums:
    offs = (date.fromisoformat(ds) - date(2026, 10, 9)).days
    good = (n - 148 == offs)
    ok &= good
    print(f"    {ds}  N{n}   (N148 + {n - 148} vs date offset +{offs} -> "
          f"{'daily, unbroken' if good else 'MISMATCH'})")
print(f"  -> numbering consistent with ONE REPORT PER DAY on every recorded point: {ok}")
print(f"     N148 = 2026-10-09 ... N{nums[-1][1]} = {nums[-1][0]}: "
      f"{nums[-1][1] - 148 + 1} consecutive daily reports implied")
print(f"  *** 2026-11-02 (Monday) has NO ROW in the series, yet the numbering "
      f"N170=2026-10-31 -> N176=2026-11-06 leaves no gap, so sitrep N172 dated "
      f"2026-11-02 WAS published and simply did not reach this repository "
      f"(neither the mirror nor a gap fallback carries it).")
print("\n  github/parser conflicts:")
for c in meta["github_parser_conflicts"]:
    print(f"    {c['date']}  preferred={c['preferred_source']}  "
          f"{[(d['column'].replace('national_', ''), d['github_value'], d['parser_value']) for d in c['differences']]}")
print(f"  -> {len(meta['github_parser_conflicts'])} conflicts in all; "
      f"{sum(1 for c in meta['github_parser_conflicts'] if c['date'] > '2026-10-31')} "
      f"new since 2026-10-31")
e1030 = next((c for c in meta["github_parser_conflicts"] if c["date"] == "2026-10-30"), None)
if e1030:
    print(f"\n  *** RESOLVED: 2026-10-30, which the 2026-11-03 run recorded as a BLANK "
          f"death cell (parser 5372, rejected as non-monotone), is now filled from the "
          f"mirror at {g(date(2026, 10, 30), D)}.  The conflict log records "
          f"github {e1030['differences'][0]['github_value']} retained against parser "
          f"{e1030['differences'][0]['parser_value']}.")
    print(f"      10-29 {g(date(2026, 10, 29), D)} -> 10-30 {g(date(2026, 10, 30), D)} "
          f"(+{g(date(2026, 10, 30), D) - g(date(2026, 10, 29), D)}) -> 10-31 "
          f"{g(date(2026, 10, 31), D)} "
          f"(+{g(date(2026, 10, 31), D) - g(date(2026, 10, 30), D)}): monotone, "
          f"unremarkable.  There was NO +346 death dump.")
od = list(csv.DictReader(OUTDATED.open()))
print(f"\n  outdated_INSP_reports.csv: {len(od)} entries; last "
      f"{od[-1]['report_date']} N{od[-1]['report_number']} moved_at "
      f"{od[-1]['moved_at'][:10]} -> "
      f"{(anchor_date - date.fromisoformat(od[-1]['moved_at'][:10])).days} days before "
      f"the anchor")
OUT["provenance"] = dict(
    mirror_latest=mirror_live,
    mirror_lag_days=(anchor_date - date.fromisoformat(mirror_live)).days,
    cohort_provenance=prov, sitrep_numbers=nums, numbering_unbroken=ok,
    n_conflicts=len(meta["github_parser_conflicts"]),
    new_conflicts=[c["date"] for c in meta["github_parser_conflicts"]
                   if c["date"] > "2026-10-31"],
    n_gap_fallbacks=len(meta["insp_gap_fallbacks"]),
    anchor_report=f"N{fb['report_number']}", anchor_pdf=fb["pdf_url"],
    n_outdated=len(od), last_outdated=od[-1]["report_date"],
    last_outdated_moved=od[-1]["moved_at"][:10],
    outdated_days_before_anchor=(anchor_date
                                 - date.fromisoformat(od[-1]["moved_at"][:10])).days)

# -------------------------------------------------- 3.8 revision triangle ----
hdr("3.8  REVISION TRIANGLE vs the 2026-11-03 vintage")
# Every cell / aggregate below is a value DOCUMENTED in
# reasoning/2026-11-03_future-underreporting-full.md (its sections 1.1, 3.1, 3.1b, 3.3,
# 3.7, 3.8).  Nothing is read back out of the current CSV, so this is a genuine
# vintage step rather than a tautology.
PRIOR_CUM = {   # from its section 3.1 cohort table, cumulated from the documented
                # 2026-10-25 boundary value 10060/4887, and its anchor row
    "2026-10-25": (10060, 4887), "2026-10-26": (10141, 4928),
    "2026-10-27": (10193, 4960), "2026-10-28": (10274, 4992),
    "2026-10-29": (10351, 5026), "2026-10-31": (10467, 5103),
}
PRIOR_WEEKLY = {  # its section 3.1 table (each is a cumulative-boundary difference)
    "2026-08-16": (640, 367), "2026-08-23": (563, 302), "2026-08-30": (516, 270),
    "2026-09-06": (586, 276), "2026-09-13": (572, 284), "2026-09-20": (475, 222),
    "2026-09-27": (383, 192), "2026-10-04": (487, 224), "2026-10-11": (463, 233),
    "2026-10-18": (486, 221), "2026-10-25": (508, 285),
}
PRIOR_ISO = {  # its section 3.1 cohort table + 3.5
    "2026-10-26": 999, "2026-10-27": 936, "2026-10-28": 1052, "2026-10-29": 1101,
    "2026-10-30": 1002, "2026-10-31": 980,
    "2026-10-19": 1029, "2026-10-20": 1041, "2026-10-21": 1091, "2026-10-22": 1130,
    "2026-10-23": 1018, "2026-10-24": 1008,
}
PRIOR_REC = {"2026-10-26": 2708, "2026-10-27": 2749, "2026-10-28": 2766,
             "2026-10-29": 2788, "2026-10-30": 2803, "2026-10-31": 2824}
restate = backfill = checked = 0
notes = []
for ds, (pc_, pd2) in PRIOR_CUM.items():
    d = date.fromisoformat(ds)
    for v, pv, lab in ((g(d, C), pc_, "cases"), (g(d, D), pd2, "deaths")):
        checked += 1
        if v is None:
            notes.append(f"NOW MISSING: {ds} {lab} (was {pv})")
            restate += 1
        elif v != pv:
            notes.append(f"RESTATED: {ds} {lab} {pv} -> {v}")
            restate += 1
for ds, (pc_, pd2) in PRIOR_WEEKLY.items():
    w_ = date.fromisoformat(ds)
    checked += 2
    cc, dd = span(w_ - timedelta(days=7), w_, C), span(w_ - timedelta(days=7), w_, D)
    if cc != pc_:
        notes.append(f"RESTATED weekly cases {ds}: {pc_} -> {cc}")
        restate += 1
    if dd != pd2:
        notes.append(f"RESTATED weekly deaths {ds}: {pd2} -> {dd}")
        restate += 1
for tbl, col, lab in ((PRIOR_ISO, I, "isolation"), (PRIOR_REC, R, "recovered")):
    for ds, pv in tbl.items():
        checked += 1
        v = g(date.fromisoformat(ds), col)
        if v != pv:
            notes.append(f"RESTATED {lab} {ds}: {pv} -> {v}")
            restate += 1
# Genuine BACK-FILLS: cells at or BEFORE the prior run's anchor (2026-10-31) that the
# prior vintage recorded as ABSENT and that are present now.  2026-11-01 onward is new
# data beyond that anchor, not a back-fill, and is reported separately.
PRIOR_ANCHOR = date(2026, 10, 31)
for ds, col, lab in (("2026-10-30", D, "deaths"), ("2026-10-07", C, "cases"),
                     ("2026-10-08", C, "cases")):
    v = g(date.fromisoformat(ds), col)
    if v is not None:
        notes.append(f"BACK-FILLED (date <= prior anchor {PRIOR_ANCHOR}): "
                     f"{ds} {lab} now present at {v}")
        backfill += 1
for ds, col, lab in (("2026-11-01", C, "cases"), ("2026-11-01", D, "deaths")):
    v = g(date.fromisoformat(ds), col)
    if v is not None:
        notes.append(f"NEW DATA (beyond the prior anchor, not a back-fill): "
                     f"{ds} {lab} = {v}")
for n in notes:
    print("  " + n)
print(f"  checked {checked} documented cells and aggregates: {restate} restatements, "
      f"{backfill} back-fills")
print(f"  2026-10-07 / 10-08 confirmed values: "
      f"{'still absent' if g(date(2026, 10, 7), C) is None else 'RECOVERED'} "
      f"({(anchor_date - date(2026, 10, 7)).days} / "
      f"{(anchor_date - date(2026, 10, 8)).days} days after the fact)")
print("  NEW absence this vintage: the whole 2026-11-02 ROW (see 3.7) -- a feed gap "
      "at a date whose sitrep demonstrably exists, not a restatement of anything.")
OUT["revision"] = dict(checked=checked, restatements=restate, backfills=backfill,
                       notes=notes,
                       still_missing_1007_1008=g(date(2026, 10, 7), C) is None,
                       new_absence="2026-11-02 (whole row)")

# --------------------------------------------- 9  scoring the prior run ----
hdr("9  SCORING THE 2026-11-03 FORECAST")
print("  (a) its section-7 implied report-date step for the week ending 2026-11-01:")
print("      ~502 cases / ~264 deaths (its completed cohort flow 502.0 / 263.5, r=1.00).")
print(f"      That week is now COMPLETE and OBSERVED at "
      f"{weekly['2026-11-01']['cases']} / {weekly['2026-11-01']['deaths']}.")
print(f"      -> cases {100 * (502.0 / weekly['2026-11-01']['cases'] - 1):+.1f}%, "
      f"deaths {100 * (263.5 / weekly['2026-11-01']['deaths'] - 1):+.1f}% "
      f"(its OBSERVED 6-day block 407/216 was of course exact).")
print("\n  (b) its horizon-0 bet: P(the cohort week's closing sitrep N171 dated "
      "2026-11-01 exists) = 0.96")
print(f"      -> the series now carries 2026-11-01 at {g(date(2026, 11, 1), C)} / "
      f"{g(date(2026, 11, 1), D)}; UKHSA week 44 and ECDC's 3 Nov update both report "
      f"the same pair 'as of 1 November'.  CORRECT, for the second week running.")
print("\n  (c) its Sunday-completion call: it RESOLVED the bimodality to 1.40 / 1.32 "
      "on three consecutive readings of a 'tight, stable regime' (sd 0.054).")
print(f"      -> the realised Sunday 2026-11-01 factor was {fc[-1]:.3f} (cases) / "
      f"{fd[-1]:.3f} (deaths) -- back in the OLD regime.")
print(f"      Its completed {502.0:.1f} cases OVERSTATED the realised "
      f"{weekly['2026-11-01']['cases']} by "
      f"{100 * (502.0 / weekly['2026-11-01']['cases'] - 1):.1f}%; deaths by "
      f"{100 * (263.5 / weekly['2026-11-01']['deaths'] - 1):.1f}%.")
print("      THE RESOLUTION WAS WRONG.  Six readings now span 0.827-1.496 (cases).")
print("\n  (d) its death w_slow cut 0.435 -> 0.418 (a ~40% partial give-back)")
print(f"      d:c Mon-Sat  0.580 -> 0.531 -> {ms[str(CWE)]['dc']:.3f}   "
      f"(pre-episode band {min(pre):.3f}-{max(pre):.3f}; 2-wk pooled {pool2:.3f}, "
      f"3-wk pooled {pool3:.3f})")
print(f"      cumulative-CFR drift +0.000291/day -> {drifts[-1][1]:+.6f}/day")
print(f"      resolved-outcome CFR -0.00174 -> {ro[-1][1] - ro[-2][1]:+.5f}")
print(f"      recoveries/day 23.3 -> {recs[str(CWE)]:.1f}")
print("      -> the decay continued; the partial give-back was directionally right and "
      "too small.")
print("\n  (e) its decision to HOLD mu1 on a flat congestion gauge")
print(f"      -> the gauge went {ms['2026-11-01']['gauge']:.3f} -> "
      f"{ms[str(CWE)]['gauge']:.3f} ({100 * (ms[str(CWE)]['gauge'] / ms['2026-11-01']['gauge'] - 1):+.1f}%), "
      f"but the pool is flat on the Tue-Sat window "
      f"({100 * (st.mean(tsb) / st.mean(tsa) - 1):+.1f}%) and confirmations fell "
      f"{100 * (mc / pc - 1):.1f}%: the rise is the DENOMINATOR.")
print("\n  (f) its uncertainty 5: the unexplained 2026-10-30 parse (deaths 5372), which "
      "it warned 'would be a +346 single-day death step ... a clear dump flag'")
print(f"      -> RESOLVED AGAINST 5372.  The mirror supplied "
      f"{g(date(2026, 10, 30), D)} and the pipeline retained it; the realised "
      f"10-29 -> 10-30 -> 10-31 path is "
      f"+{g(date(2026, 10, 30), D) - g(date(2026, 10, 29), D)} / "
      f"+{g(date(2026, 10, 31), D) - g(date(2026, 10, 30), D)}.  Using the blank was "
      f"the right call and no dump existed.")
print("\n  (g) its uncertainty 6: two of six cohort days parser-only, mirror 2 d behind")
print(f"      -> the mirror now reaches {mirror_live}, "
      f"{(anchor_date - date.fromisoformat(mirror_live)).days} day(s) behind; only the "
      f"anchor row 2026-11-07 (N{fb['report_number']}) is parser-only.")
OUT["scoring"] = dict(
    step_pred_1101=[502.0, 263.5],
    step_obs_1101=[weekly["2026-11-01"]["cases"], weekly["2026-11-01"]["deaths"]],
    step_err_1101=[502.0 / weekly["2026-11-01"]["cases"] - 1,
                   263.5 / weekly["2026-11-01"]["deaths"] - 1],
    horizon0_bet=0.96, horizon0_resolved=True,
    sunday_realised=[fc[-1], fd[-1]],
    dc_now=ms[str(CWE)]["dc"], dc_pooled_2wk=pool2, dc_pooled_3wk=pool3,
    cfr_drift_now=drifts[-1][1], resolved_cfr_change=ro[-1][1] - ro[-2][1],
    recoveries_per_day=recs[str(CWE)],
    gauge_prev=ms["2026-11-01"]["gauge"], gauge_now=ms[str(CWE)]["gauge"],
    event_1030_resolved_value=g(date(2026, 10, 30), D))

OUT_JSON.write_text(json.dumps(OUT, indent=1, default=str))
print(f"\nwrote {OUT_JSON.relative_to(ROOT)}")
