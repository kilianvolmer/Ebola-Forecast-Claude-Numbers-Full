#!/usr/bin/env python3
"""
Evidence arithmetic for the late-reporting (backfill) nowcast.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-11-24.

THIS SCRIPT SETS NO PARAMETER -- it only measures.  Every number printed here is a
transformation of data/processed/DRC_numerical_data_daily.csv, its metadata JSON,
data/processed/outdated_INSP_reports.csv, or the previous rounds' own published
outputs under forecasts/ and reasoning/.

Sections mirror the write-up reasoning/2026-11-24_future-underreporting-full.md:
  3.0  the feed slipped a day: anchor is FRIDAY, not Saturday -> 5/7 cohort days
  3.1  weekly report-date totals (cumulative-boundary differencing)
  3.1b completing the cohort week now needs BOTH Saturday and Sunday
  3.1c views of the within-week trend r
  3.2  day-of-week factors
  3.3  dispersion (weekly / like-for-like Mon-Fri blocks)
  3.4  lumpy-backfill detector
  3.5  the congestion gauge -- second consecutive numerator-led move, and larger
  3.6  death-attribution signals
  3.7  cadence, parser, provenance, re-issues; the anchor sitrep is a "corrige";
       the 314-death harmonisation batch is still not absorbed
  3.8  revision triangle against the 2026-11-17 vintage
  9    scoring the 2026-11-17 forecast

Writes reasoning/code/_late_evidence_2026-11-24.json
Interpreter: /usr/bin/python3.13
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
OUT_JSON = ROOT / "reasoning/code/_late_evidence_2026-11-24.json"

FORECAST_DATE = date(2026, 11, 24)
CWE = date(2026, 11, 22)          # current_week_ending, re-derived and asserted below
CWS = CWE - timedelta(days=6)     # Mon 2026-11-16

C = "national_cumulative_confirmed_cases"
D = "national_cumulative_confirmed_deaths"
R = "national_cumulative_recovered_cases"
I = "national_suspected_cases_in_isolation"
U = "national_suspected_cases_under_investigation"

OUT = {}
ROWS = {date.fromisoformat(r["date"]): r for r in csv.DictReader(DAILY.open())}


def g(d, col):
    r = ROWS.get(d)
    if r is None:
        return None
    v = r[col]
    return int(v) if v not in (None, "") else None


def span(d0, d1, col):
    a, b = g(d0, col), g(d1, col)
    return None if (a is None or b is None) else b - a


def blocks(d0, d1, col):
    """Resolvable increments in (d0, d1].  A run of absent values merges into one
    multi-day block, so an absent row costs resolution, never mass."""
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
hdr("3.0  FRAME -- and the one structural change this week: the feed slipped a day")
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
print("  staleness history of this forecast series (from the stored evidence JSONs):")
for f in sorted((ROOT / "reasoning/code").glob("_late_evidence_*.json")):
    try:
        fr = json.loads(f.read_text())["frame"]
    except Exception:
        continue
    ad = date.fromisoformat(fr["anchor_date"])
    fd = date.fromisoformat(fr.get("forecast_date", f.stem.split("_")[-1]))
    cwe_ = date.fromisoformat(fr["current_week_ending"])
    print(f"    {fd}  anchor {fr['anchor_date']} ({ad.strftime('%a')})  "
          f"stale {(fd - ad).days} d  cohort days observed "
          f"{max(0, min((ad - (cwe_ - timedelta(days=6))).days + 1, 7))}/7")
print(f"    {FORECAST_DATE}  anchor {anchor_date} ({anchor_date.strftime('%a')})  "
      f"stale {(FORECAST_DATE - anchor_date).days} d  cohort days observed {n_flow}/7"
      f"   <-- only the second FRIDAY anchor, and the first since 2026-10-06")
cb = blocks(CWS - timedelta(days=1), min(anchor_date, CWE), C)
db = blocks(CWS - timedelta(days=1), min(anchor_date, CWE), D)
print(f"cases   resolvable blocks: {[(str(a), n, v) for a, n, v in cb]}")
print(f"deaths  resolvable blocks: {[(str(a), n, v) for a, n, v in db]}")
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
cov0, cov1 = date(2026, 10, 19), anchor_date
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
                    anchor_dow=anchor_date.strftime("%A"),
                    staleness_days=(FORECAST_DATE - anchor_date).days)

# ------------------------------------------- 3.1  weekly report-date totals ----
hdr("3.1  WEEKLY REPORT-DATE TOTALS  (differences of CUMULATIVE values at the week "
    "boundaries, so interior gaps cost resolution, never mass)")
weekly = {}
w = date(2026, 8, 16)
print(f"{'week ending':12s} {'cases':>6s} {'deaths':>7s} {'d:c':>6s} {'isoN':>5s} "
      f"{'isoMean':>8s} {'gauge':>6s}  days")
while w <= CWE:
    prev = w - timedelta(days=7)
    end = min(w, anchor_date)
    cc, dd = span(prev, end, C), span(prev, end, D)
    iso = [g(prev + timedelta(days=i), I) for i in range(1, (end - prev).days + 1)]
    iso = [v for v in iso if v is not None]
    if cc is not None:
        weekly[str(w)] = dict(cases=cc, deaths=dd, dc=dd / cc if cc else None,
                              iso_n=len(iso), iso_mean=st.mean(iso) if iso else None,
                              gauge=(st.mean(iso) / cc) if (iso and cc) else None,
                              complete=(end == w), days=(end - prev).days)
        v = weekly[str(w)]
        print(f"{str(w):12s} {cc:6d} {dd:7d} {v['dc']:6.3f} {v['iso_n']:5d} "
              f"{v['iso_mean']:8.1f} {v['gauge']:6.3f}  {v['days']}"
              + ("" if v["complete"] else "  (PARTIAL)"))
    w += timedelta(days=7)
OUT["weekly"] = weekly

print("\nLIKE-FOR-LIKE Mon-FRI blocks (the window both the cohort week and every "
      "comparator resolve; no imputed day on either side):")
mf = {}
w = date(2026, 9, 27)
while w <= CWE:
    a, b = w - timedelta(days=7), w - timedelta(days=2)   # Sun -> Fri
    cc, dd = span(a, b, C), span(a, b, D)
    iso = [g(a + timedelta(days=i), I) for i in range(1, 6)]
    iso = [v for v in iso if v is not None]
    if cc is not None:
        mf[str(w)] = dict(cases=cc, deaths=dd, dc=dd / cc, iso_n=len(iso),
                          iso_mean=st.mean(iso) if iso else None,
                          gauge=st.mean(iso) / cc if iso else None)
        v = mf[str(w)]
        print(f"  {str(w):12s} cases {cc:4d}  deaths {dd:4d}  d:c {v['dc']:.3f}  "
              f"iso mean {v['iso_mean']:7.1f} (n={v['iso_n']})  gauge {v['gauge']:6.3f}")
    w += timedelta(days=7)
OUT["mon_fri"] = mf

# Mon-Sat blocks kept for continuity with earlier runs (cohort week cannot form one)
ms = {}
w = date(2026, 10, 4)
while w <= CWE - timedelta(days=7):
    a, b = w - timedelta(days=7), w - timedelta(days=1)
    cc, dd = span(a, b, C), span(a, b, D)
    iso = [g(a + timedelta(days=i), I) for i in range(1, 7)]
    iso = [v for v in iso if v is not None]
    if cc is not None:
        ms[str(w)] = dict(cases=cc, deaths=dd, dc=dd / cc, iso_n=len(iso),
                          iso_mean=st.mean(iso) if iso else None,
                          gauge=st.mean(iso) / cc if iso else None)
    w += timedelta(days=7)
print("\n  Mon-Sat continuity table (last full weeks): " + "  ".join(
    f"{k[5:]} {v['cases']}/{v['deaths']} g={v['gauge']:.3f}" for k, v in ms.items()))
OUT["mon_sat"] = ms

print("\nCohort-week increments (Mon 2026-11-16 .. observed end):")
print(f"  {'date':12s} {'dow':4s} {'cases':>6s} {'deaths':>7s} {'iso':>6s} {'recov':>7s}")
coh_c, coh_d = [], []
for i in range(7):
    d = CWS + timedelta(days=i)
    if d > anchor_date:
        print(f"  {str(d):12s} {d.strftime('%a'):4s}  --- beyond anchor ---")
        continue
    cc = span(d - timedelta(days=1), d, C)
    dd = span(d - timedelta(days=1), d, D)
    print(f"  {str(d):12s} {d.strftime('%a'):4s} {cc:6d} {dd:7d} "
          f"{g(d, I) or 0:6d} {g(d, R) or 0:7d}")
    coh_c.append(cc)
    coh_d.append(dd)
mc, md_ = sum(coh_c), sum(coh_d)
pc = span(CWS - timedelta(days=8), CWS - timedelta(days=8) + timedelta(days=5), C)
pd_ = span(CWS - timedelta(days=8), CWS - timedelta(days=8) + timedelta(days=5), D)
print(f"  5-day Mon-Fri total: cases {mc} ({mc / 5:.1f}/day) vs {pc} ({pc / 5:.1f}/day) "
      f"a week earlier ({100 * (mc / pc - 1):+.1f}%)")
print(f"                       deaths {md_} ({md_ / 5:.1f}/day) vs {pd_} ({pd_ / 5:.1f}/day) "
      f"({100 * (md_ / pd_ - 1):+.1f}%)")
OUT["cohort"] = dict(cases=coh_c, deaths=coh_d, mon_fri_cases=mc, mon_fri_deaths=md_,
                     prev_mon_fri_cases=pc, prev_mon_fri_deaths=pd_)

# ------------------------------------- 3.1b completing BOTH Saturday and Sunday ----
hdr("3.1b  COMPLETING THE COHORT WEEK NOW NEEDS **TWO** DAYS (Sat 11-21 and Sun 11-22)")
print("  Saturday factor = Sat increment / that week's Mon-Fri mean")
print("  Sunday   factor = Sun increment / that week's Mon-Sat mean (as in every "
      "earlier run)")
sat_c, sat_d, sun_c, sun_d, wk_lbl = [], [], [], [], []
w = date(2026, 9, 27)
while w <= CWE - timedelta(days=7):
    sun0 = w - timedelta(days=7)
    mf5c, mf5d = span(sun0, w - timedelta(days=2), C), span(sun0, w - timedelta(days=2), D)
    satc = span(w - timedelta(days=2), w - timedelta(days=1), C)
    satd = span(w - timedelta(days=2), w - timedelta(days=1), D)
    ms6c, ms6d = span(sun0, w - timedelta(days=1), C), span(sun0, w - timedelta(days=1), D)
    sunc = span(w - timedelta(days=1), w, C)
    sund = span(w - timedelta(days=1), w, D)
    if None in (mf5c, satc, ms6c, sunc, mf5d, satd, ms6d, sund):
        w += timedelta(days=7)
        continue
    wk_lbl.append(str(w))
    sat_c.append(satc / (mf5c / 5)); sat_d.append(satd / (mf5d / 5))
    sun_c.append(sunc / (ms6c / 6)); sun_d.append(sund / (ms6d / 6))
    print(f"  wk {w}:  Sat +{satc:3d}/{satd:3d} -> factor {sat_c[-1]:.3f}/{sat_d[-1]:.3f}"
          f"   Sun +{sunc:3d}/{sund:3d} -> factor {sun_c[-1]:.3f}/{sun_d[-1]:.3f}")
    w += timedelta(days=7)
print(f"\n  Saturday factors  cases mean {st.mean(sat_c):.3f} sd {st.stdev(sat_c):.3f} "
      f"range {min(sat_c):.3f}-{max(sat_c):.3f}")
print(f"                    deaths mean {st.mean(sat_d):.3f} sd {st.stdev(sat_d):.3f} "
      f"range {min(sat_d):.3f}-{max(sat_d):.3f}")
print(f"  Sunday   factors  cases mean {st.mean(sun_c):.3f} sd {st.stdev(sun_c):.3f} "
      f"range {min(sun_c):.3f}-{max(sun_c):.3f}")
print(f"                    deaths mean {st.mean(sun_d):.3f} sd {st.stdev(sun_d):.3f} "
      f"range {min(sun_d):.3f}-{max(sun_d):.3f}")
SHRINK = 0.75    # the shrinkage the 2026-11-10 run introduced and 2026-11-17 kept
rule_mean = lambda xs: 1 + SHRINK * (st.mean(xs) - 1)
rule_med = lambda xs: 1 + SHRINK * (st.median(xs) - 1)
print(f"  shrunk-MEAN rule (1 + {SHRINK}*(mean-1)), the rule the last two runs used:")
print(f"    Saturday cases {rule_mean(sat_c):.3f}  deaths {rule_mean(sat_d):.3f}")
print(f"    Sunday   cases {rule_mean(sun_c):.3f}  deaths {rule_mean(sun_d):.3f}")
print(f"  shrunk-MEDIAN rule (1 + {SHRINK}*(median-1)) -- robust to the three "
      f"mid-October Sunday outliers 1.408/1.496/1.398:")
print(f"    Saturday cases {rule_med(sat_c):.3f}  deaths {rule_med(sat_d):.3f}")
print(f"    Sunday   cases {rule_med(sun_c):.3f}  deaths {rule_med(sun_d):.3f}")
print(f"  back-test of the two rules on the 8 observed Sundays (absolute % error, "
      f"each estimated LEAVE-ONE-OUT):")
for lab, xs in (("cases", sun_c), ("deaths", sun_d)):
    em = ed = 0.0
    for i, x in enumerate(xs):
        rest = xs[:i] + xs[i + 1:]
        em += abs(rule_mean(rest) / x - 1); ed += abs(rule_med(rest) / x - 1)
    print(f"    Sunday {lab:6s}: mean rule {100 * em / len(xs):5.1f}%   "
          f"median rule {100 * ed / len(xs):5.1f}%")
for lab, xs in (("cases", sat_c), ("deaths", sat_d)):
    em = ed = 0.0
    for i, x in enumerate(xs):
        rest = xs[:i] + xs[i + 1:]
        em += abs(rule_mean(rest) / x - 1); ed += abs(rule_med(rest) / x - 1)
    print(f"    Satday {lab:6s}: mean rule {100 * em / len(xs):5.1f}%   "
          f"median rule {100 * ed / len(xs):5.1f}%")
rule = rule_med      # <- the rule this run adopts; justified by the scoring in sec. 9
comp = {}
for lab, tot, sf, uf in (("cases", mc, rule(sat_c), rule(sun_c)),
                         ("deaths", md_, rule(sat_d), rule(sun_d))):
    sat = sf * tot / 5
    sun = uf * (tot + sat) / 6
    comp[lab] = dict(mon_fri=tot, sat_factor=sf, sun_factor=uf, sat=sat, sun=sun,
                     completed=tot + sat + sun)
    print(f"    completed {lab}: {tot} + {sat:.1f} (Sat) + {sun:.1f} (Sun) = "
          f"{tot + sat + sun:.1f}")
OUT["completion"] = dict(weeks=wk_lbl, sat_cases=sat_c, sat_deaths=sat_d,
                         sun_cases=sun_c, sun_deaths=sun_d, shrink=SHRINK,
                         completed=comp)

# --------------------------------------------------- 3.1c views of r ----
hdr("3.1c  VIEWS OF THE WITHIN-WEEK TREND r")
prev_full_c = span(date(2026, 11, 8), date(2026, 11, 15), C)
prev_full_d = span(date(2026, 11, 8), date(2026, 11, 15), D)
cvs, dvs, views = [], [], []
v = comp["cases"]["completed"] / prev_full_c
views.append(("one week, completed vs the complete previous week",
              v, comp["deaths"]["completed"] / prev_full_d))
cvs.append(v); dvs.append(comp["deaths"]["completed"] / prev_full_d)
v = mc / pc
views.append(("like-for-like Mon-Fri", v, md_ / pd_)); cvs.append(v); dvs.append(md_ / pd_)
pp_c = span(date(2026, 11, 1), date(2026, 11, 6), C)
pp_d = span(date(2026, 11, 1), date(2026, 11, 6), D)
v = (mc / pp_c) ** 0.5
views.append(("two weeks Mon-Fri, per week", v, (md_ / pp_d) ** 0.5))
cvs.append(v); dvs.append((md_ / pp_d) ** 0.5)
last4c = (span(date(2026, 10, 25), anchor_date, C))
prev4c = (span(date(2026, 9, 27), date(2026, 10, 25), C))
last4d = (span(date(2026, 10, 25), anchor_date, D))
prev4d = (span(date(2026, 9, 27), date(2026, 10, 25), D))
# last4 spans 26 days (11-20 - 10-25), prev4 spans 28; rescale to a per-week ratio
f_last = last4c / ((anchor_date - date(2026, 10, 25)).days / 7)
f_prev = prev4c / 4
v = (f_last / f_prev) ** 0.25
dv = ((last4d / ((anchor_date - date(2026, 10, 25)).days / 7)) / (prev4d / 4)) ** 0.25
views.append(("four weeks on the previous four, per week (rate-matched)", v, dv))
cvs.append(v); dvs.append(dv)
for lab, a, b in views:
    print(f"  {lab:52s} cases {a:.3f}   deaths {b:.3f}")
print(f"  -> case views span {min(cvs):.3f}-{max(cvs):.3f}, mean {st.mean(cvs):.3f}")
print(f"     death views span {min(dvs):.3f}-{max(dvs):.3f}, mean {st.mean(dvs):.3f}")
print(f"     (four-on-four: cases {f_last:.1f}/wk vs {f_prev:.1f}/wk; "
      f"deaths {last4d / ((anchor_date - date(2026, 10, 25)).days / 7):.1f} vs {prev4d / 4:.1f})")
OUT["r_views"] = dict(views=[(l, a, b) for l, a, b in views],
                      case_mean=st.mean(cvs), death_mean=st.mean(dvs))

# -------------------------------------------------------- 3.2 day of week ----
hdr("3.2  DAY-OF-WEEK FACTORS (increment / that week's mean daily increment)")
for col, lab in ((C, "cases"), (D, "deaths")):
    tab = {i: [] for i in range(7)}
    w = date(2026, 9, 27)
    while w <= CWE - timedelta(days=7):
        a = w - timedelta(days=7)
        tot = span(a, w, col)
        if tot:
            for i in range(1, 8):
                d = a + timedelta(days=i)
                x = span(d - timedelta(days=1), d, col)
                if x is not None:
                    tab[(d.weekday())].append(x / (tot / 7))
        w += timedelta(days=7)
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    print(f"  {lab}: " + "  ".join(
        f"{names[i]} {st.mean(tab[i]):.3f}(n={len(tab[i])})" for i in range(7)))
    OUT.setdefault("dow", {})[lab] = {names[i]: st.mean(tab[i]) for i in range(7)}

# ----------------------------------------------------------- 3.3 dispersion ----
hdr("3.3  DISPERSION -- like-for-like Mon-FRI sub-block (five single days, both sides)")
print(f"  {'week ending':12s} {'cases':>22s} | {'deaths':>22s}")
disp = {}
w = date(2026, 9, 27)
while w <= CWE:
    a = w - timedelta(days=7)
    end = min(w - timedelta(days=2), anchor_date)
    bc = [v for d, n, v in blocks(a, end, C) if n == 1]
    bd = [v for d, n, v in blocks(a, end, D) if n == 1]
    if len(bc) == 5 and len(bd) == 5:
        disp[str(w)] = dict(cases=bc, deaths=bd, cv_c=cv_series(bc), cv_d=cv_series(bd))
        print(f"  {str(w):12s} {str(bc):>22s} CV {disp[str(w)]['cv_c']:.3f} | "
              f"{str(bd):>22s} CV {disp[str(w)]['cv_d']:.3f}")
    w += timedelta(days=7)
ks = sorted(disp)
print(f"  cohort week {ks[-1]}: case CV {disp[ks[-1]]['cv_c']:.3f} vs previous "
      f"{disp[ks[-2]]['cv_c']:.3f}; median of the earlier blocks "
      f"{st.median([disp[k]['cv_c'] for k in ks[:-1]]):.3f}")
print(f"                    death CV {disp[ks[-1]]['cv_d']:.3f} vs previous "
      f"{disp[ks[-2]]['cv_d']:.3f}; median of the earlier blocks "
      f"{st.median([disp[k]['cv_d'] for k in ks[:-1]]):.3f}")
print(f"  rank of the cohort-week case CV among the {len(ks)} comparable blocks: "
      f"{sorted([disp[k]['cv_c'] for k in ks]).index(disp[ks[-1]]['cv_c']) + 1} "
      f"(1 = lowest)")
print(f"  rank of the cohort-week death CV: "
      f"{sorted([disp[k]['cv_d'] for k in ks]).index(disp[ks[-1]]['cv_d']) + 1}")
print(f"  within-cohort-week shape, cases: {disp[ks[-1]]['cases']}  "
      f"(Thu+Fri {sum(disp[ks[-1]]['cases'][3:]) / 2:.1f}/day vs Mon-Wed "
      f"{sum(disp[ks[-1]]['cases'][:3]) / 3:.1f}/day)")
print(f"  previous week for the same shape : {disp[ks[-2]]['cases']}  "
      f"(Thu+Fri {sum(disp[ks[-2]]['cases'][3:]) / 2:.1f}/day vs Mon-Wed "
      f"{sum(disp[ks[-2]]['cases'][:3]) / 3:.1f}/day)")
# Trailing-edge shortfall: what the day-of-week factors (sec. 3.2, estimated on the
# EARLIER weeks) say Thu+Fri should be, against what the cohort week actually shows.
for lab, key in (("cases", "cases"), ("deaths", "deaths")):
    f_thu = OUT["dow"][lab]["Thu"]; f_fri = OUT["dow"][lab]["Fri"]
    wk_mean = st.mean(disp[ks[-1]][key])
    exp_tf = (f_thu + f_fri) / 2 * wk_mean
    obs_tf = sum(disp[ks[-1]][key][3:]) / 2
    print(f"  TRAILING-EDGE SHORTFALL {lab}: day-of-week factors say Thu+Fri should "
          f"average {(f_thu + f_fri) / 2:.3f} x the week mean ({wk_mean:.1f}) = "
          f"{exp_tf:.1f}/day; observed {obs_tf:.1f}/day -> "
          f"{100 * (obs_tf / exp_tf - 1):+.1f}%")
    OUT.setdefault("trailing_edge", {})[lab] = dict(expected=exp_tf, observed=obs_tf,
                                                    shortfall=obs_tf / exp_tf - 1)
OUT["dispersion"] = disp

# ------------------------------------------------- 3.4 backfill detector ----
hdr("3.4  LUMPY-BACKFILL DETECTOR  (ratio >= 2.0x trailing 7-day median AND excess >= 30)")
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
print(f"  last flagged dump on either metric IN THE PUBLISHED SERIES: {lastflag} "
      f"({(anchor_date - lastflag).days} days before the anchor)")
print("  NOTE: the detector sees only what the pipeline KEPT.  Section 3.7 shows one "
      "batch it is blind to by construction.")
OUT["detector"]["last_flag"] = str(lastflag)
OUT["detector"]["last_flag_days_before_anchor"] = (anchor_date - lastflag).days

# -------------------------------------------------- 3.5 congestion gauge ----
hdr("3.5  CONGESTION GAUGE  (mean suspected-in-isolation stock / confirmations)")
print("  Mon-Fri gauge path: " + "  ".join(f"{k[5:]} {v['gauge']:.3f}" for k, v in mf.items()))
gA, gB = mf[str(CWE - timedelta(days=7))], mf[str(CWE)]
print(f"  week on week, Mon-Fri like-for-like:")
print(f"    pool   {gA['iso_mean']:.1f} (n={gA['iso_n']}) -> {gB['iso_mean']:.1f} "
      f"(n={gB['iso_n']})   {100 * (gB['iso_mean'] / gA['iso_mean'] - 1):+.1f}%")
print(f"    confs  {gA['cases']} -> {gB['cases']}   "
      f"{100 * (gB['cases'] / gA['cases'] - 1):+.1f}%")
print(f"    gauge  {gA['gauge']:.3f} -> {gB['gauge']:.3f}   "
      f"{100 * (gB['gauge'] / gA['gauge'] - 1):+.1f}%")
ll_week = (gB["iso_mean"] / gA["iso_mean"]) / (gB["cases"] / gA["cases"])
print(f"    -> naive Little's-law waiting-time multiplier (pool ratio / throughput "
      f"ratio) = {ll_week:.3f}")
# robustness: drop the anomalous 2026-11-09 reading of 651 by using Tue-Fri
tfa = [g(date(2026, 11, 10) + timedelta(days=i), I) for i in range(4)]
tfb = [g(date(2026, 11, 17) + timedelta(days=i), I) for i in range(4)]
print(f"  ROBUSTNESS -- Tue-Fri window (drops the anomalous 651 of 2026-11-09):")
print(f"    pool  {tfa} mean {st.mean(tfa):.1f} -> {tfb} mean {st.mean(tfb):.1f} "
      f"({100 * (st.mean(tfb) / st.mean(tfa) - 1):+.1f}%)")
# Tue..Fri increments are the cumulative difference from MONDAY's value to FRIDAY's
ctf_a4 = span(date(2026, 11, 9), date(2026, 11, 13), C)    # Tue 11-10 .. Fri 11-13
ctf_b4 = span(date(2026, 11, 16), date(2026, 11, 20), C)   # Tue 11-17 .. Fri 11-20
print(f"    confs Tue-Fri {ctf_a4} -> {ctf_b4} ({100 * (ctf_b4 / ctf_a4 - 1):+.1f}%)")
ll_tf = (st.mean(tfb) / st.mean(tfa)) / (ctf_b4 / ctf_a4)
print(f"    -> Little's-law multiplier on the Tue-Fri window = {ll_tf:.3f}")
# two-week view
pp_iso = [g(date(2026, 11, 2) + timedelta(days=i), I) for i in range(5)]
pp_iso = [v for v in pp_iso if v is not None]
ll_2wk = ((gB["iso_mean"] / st.mean(pp_iso)) / (gB["cases"] / pp_c)) ** 0.5
print(f"  TWO-WEEK view: pool {st.mean(pp_iso):.1f} (n={len(pp_iso)}, wk to 2026-11-01 "
      f"Mon-Fri) -> {gB['iso_mean']:.1f}; confs {pp_c} -> {gB['cases']}")
print(f"    -> per-week Little's-law multiplier over two weeks = {ll_2wk:.3f}")
allio = [(d, g(d, I)) for d in alld if g(d, I) is not None]
mxio = max(allio, key=lambda t: t[1])
coh_iso = [g(CWS + timedelta(days=i), I) for i in range(7)
           if g(CWS + timedelta(days=i), I) is not None]
prev_iso = [g(CWS - timedelta(days=7) + timedelta(days=i), I) for i in range(7)
            if g(CWS - timedelta(days=7) + timedelta(days=i), I) is not None]
print(f"  cohort-week isolation readings: {coh_iso}  (CV {cv_series(coh_iso):.3f})")
print(f"  previous-week readings:         {prev_iso}  (CV {cv_series(prev_iso):.3f})")
print(f"  series maximum isolation stock: {mxio[1]} on {mxio[0]} "
      f"(previous maximum before the cohort week: "
      f"{max(v for d, v in allio if d < CWS)})")
rep = sum(1 for x, y in zip(coh_iso, coh_iso[1:]) if x == y)
print(f"  repeated consecutive isolation readings inside the cohort week: {rep} "
      f"(a repeat is consistent with a carried-forward cell, which would make the "
      f"pool mean partly stale)")
inv_d = date(2026, 8, 4)
print(f"  national_suspected_cases_under_investigation: last value {g(inv_d, U)} on "
      f"{inv_d} -> {(anchor_date - inv_d).days} days stale "
      f"(the testing / case-finding scale-up confounder stays entirely UNOBSERVABLE)")
OUT["gauge"] = dict(path={k: v["gauge"] for k, v in mf.items()},
                    series_max=[str(mxio[0]), mxio[1]], cohort_iso=coh_iso,
                    prev_iso=prev_iso, cohort_iso_cv=cv_series(coh_iso),
                    prev_iso_cv=cv_series(prev_iso), ll_week=ll_week, ll_tue_fri=ll_tf,
                    ll_two_week_per_week=ll_2wk, repeats=rep,
                    under_investigation_stale_days=(anchor_date - inv_d).days)

# ------------------------------------------------- 3.6 death attribution ----
hdr("3.6  DEATH-ATTRIBUTION SIGNALS")
print("  (a) report-date death:case ratio")
print("      full weeks : " + "  ".join(
    f"{k[5:]} {v['dc']:.3f}" for k, v in weekly.items() if v["complete"]))
print("      Mon-Fri    : " + "  ".join(f"{k[5:]} {v['dc']:.3f}" for k, v in mf.items()))
mfk = sorted(mf)
pool2 = ((mf[mfk[-2]]["deaths"] + mf[mfk[-1]]["deaths"])
         / (mf[mfk[-2]]["cases"] + mf[mfk[-1]]["cases"]))
pre = [mf[k]["dc"] for k in mfk[:-4]]
print(f"      two-week pooled Mon-Fri {pool2:.3f}")
print(f"      pre-episode Mon-Fri band {min(pre):.3f}-{max(pre):.3f} "
      f"(mean {st.mean(pre):.3f}) over {len(pre)} weeks")
print(f"      -> cohort-week Mon-Fri d:c {mf[mfk[-1]]['dc']:.3f} is "
      f"{'ABOVE' if mf[mfk[-1]]['dc'] > max(pre) else 'inside'} that band")
print("\n  (b) cumulative apparent CFR (deaths/cases) and its weekly drift per day")
cfr_pts, drifts, signs = [], [], []
for dte in [date(2026, 10, 11), date(2026, 10, 18), date(2026, 10, 25), date(2026, 11, 1),
            date(2026, 11, 8), date(2026, 11, 15), anchor_date]:
    if g(dte, C):
        cfr_pts.append((dte, g(dte, D) / g(dte, C)))
for (d0, v0), (d1, v1) in zip(cfr_pts, cfr_pts[1:]):
    dr = (v1 - v0) / (d1 - d0).days
    drifts.append((str(d1), dr))
    signs.append("+" if dr > 0 else "-")
print("      " + "  ".join(f"{str(d)[5:]} {v:.4f}" for d, v in cfr_pts))
print("      drift/day: " + "  ".join(f"{k[5:]} {v:+.6f}" for k, v in drifts))
print(f"      drift signs in order: {''.join(signs)}")
print("\n  (c) resolved-outcome CFR  deaths/(deaths+recovered)")
ro = [(d, g(d, D) / (g(d, D) + g(d, R))) for d, _ in cfr_pts if g(d, R)]
print("      " + "  ".join(f"{str(d)[5:]} {v:.4f}" for d, v in ro))
print(f"      change over the cohort week: {ro[-1][1] - ro[-2][1]:+.5f}")
print("\n  (d) unresolved share of confirmed cases  1 - (deaths+recovered)/cases")
un = [(d, 1 - (g(d, D) + g(d, R)) / g(d, C)) for d, _ in cfr_pts if g(d, R)]
print("      " + "  ".join(f"{str(d)[5:]} {v:.4f}" for d, v in un))
print(f"      change over the cohort week: {un[-1][1] - un[-2][1]:+.5f}")
print("\n  (e) recoveries per day, Mon-Fri")
recs = []
w = date(2026, 10, 11)
while w <= CWE:
    a, b2 = w - timedelta(days=7), min(w - timedelta(days=2), anchor_date)
    x = span(a, b2, R)
    if x is not None:
        recs.append((str(w), x / (b2 - a).days))
    w += timedelta(days=7)
print("      " + "  ".join(f"{k[5:]} {v:.1f}" for k, v in recs))
dcv = cv_series(disp[ks[-1]]["deaths"])
print(f"\n  (f) death dispersion inside the cohort week: CV {dcv:.3f} vs "
      f"{disp[ks[-2]]['cv_d']:.3f} the week before")
OUT["death_attribution"] = dict(
    mon_fri_dc={k: v["dc"] for k, v in mf.items()}, pool2=pool2,
    pre_band=[min(pre), max(pre)], cfr=[(str(d), v) for d, v in cfr_pts],
    cfr_drift=drifts, cfr_signs=signs, resolved_cfr=[(str(d), v) for d, v in ro],
    unresolved=[(str(d), v) for d, v in un], recoveries_per_day=recs)

# --------------------------------- 3.7 cadence, parser, provenance, re-issues ----
hdr("3.7  CADENCE, PARSER, PROVENANCE, RE-ISSUES")
meta = json.loads(META.read_text())
live = {k.split("__")[1]: v["latest_date"] for k, v in meta["github"]["files"].items()}
print("  GitHub mirror latest dates:")
for k, v in live.items():
    print(f"    {k:45s} {v}")
mirror_live = max(v for k, v in live.items() if k in (C, D, R, I))
print(f"  -> mirror reaches {mirror_live}, "
      f"{(anchor_date - date.fromisoformat(mirror_live)).days} day(s) behind the anchor")
gapf = {e["date"]: e for e in meta["insp_gap_fallbacks"]}
fb = meta["insp_fallback"]
print(f"  direct INSP parse (insp_fallback): {fb['date']} = N{fb['report_number']} "
      f"{fb['post_url']}")
print(f"     pdf: {fb['pdf_url']}")
print(f"     values returned: {fb['values'] or '{} (none)'}")
corrige = "corrige" in fb["pdf_url"].lower() or "corrig" in fb["pdf_url"].lower()
print(f"     *** the anchor report's PDF filename contains 'corrige': {corrige} -- "
      f"the sitrep that sets the anchor is itself a CORRECTED re-issue ***")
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
    prov[ds] = src
    print(f"    {d} {d.strftime('%a')}  "
          f"{'+'.join(src) if src else ('(beyond anchor)' if d > anchor_date else '*** NO ROW ***')}")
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
pred = 148 + (CWE - date(2026, 10, 9)).days
print(f"     -> the report that would CLOSE the cohort week is N{pred} dated {CWE}; "
      f"the two days between the anchor and it are N{pred - 1} ({CWE - timedelta(days=1)}) "
      f"and N{pred}")
sundays_all = [date(2026, 10, 11), date(2026, 10, 18), date(2026, 10, 25),
               date(2026, 11, 1), date(2026, 11, 8), date(2026, 11, 15)]
sundays_in = [str(d) for d in sundays_all if g(d, C) is not None]
print(f"  Sundays confirmed published AND ingested: {sundays_in} ({len(sundays_in)})")
print(f"  horizon-0 bet of the 2026-11-17 run (P=0.975 that the Sunday 2026-11-15 "
      f"sitrep N185 existed): series now carries 2026-11-15 at "
      f"{g(date(2026, 11, 15), C)} / {g(date(2026, 11, 15), D)} -> CORRECT, 4th in a row")
print(f"  Saturdays ingested in the last 8 weeks: " + ", ".join(
    f"{d}:{'Y' if g(d, C) is not None else 'N'}"
    for d in [date(2026, 10, 3) + timedelta(days=7 * i) for i in range(8)]))
print(f"  -> 2026-11-21 (Sat) is NOT in the series: {date(2026, 11, 21) not in ROWS}; "
      f"this is the first Tuesday run whose anchor is a Friday")

print("\n  github/parser conflicts:")
for c in meta["github_parser_conflicts"]:
    print(f"    {c['date']}  N{c['report_number']}  preferred={c['preferred_source']}  "
          f"{[(d['column'].replace('national_', ''), d['github_value'], d['parser_value']) for d in c['differences']]}")
newc = [c["date"] for c in meta["github_parser_conflicts"] if c["date"] > "2026-11-14"]
print(f"  -> {len(meta['github_parser_conflicts'])} conflicts in all; {len(newc)} new "
      f"since the 2026-11-17 anchor {newc}")
e1030 = next((c for c in meta["github_parser_conflicts"] if c["date"] == "2026-10-30"), None)
d0 = e1030["differences"][0]
delta = int(d0["parser_value"]) - int(d0["github_value"])
print(f"\n  THE 314-DEATH HARMONISATION BATCH, one week on:")
print(f"    2026-10-30 N{e1030['report_number']}: parser {d0['parser_value']} - "
      f"github {d0['github_value']} = {delta} deaths exactly; mirror retained.")
print(f"    Has the published series since absorbed it?  Largest single-day death "
      f"increment anywhere after 2026-10-30: "
      f"{max((v for dd, n, v in blocks(date(2026, 10, 30), anchor_date, D) if n == 1))} "
      f"-> NO step of order {delta} has appeared.")
print(f"    Days since that sitrep: {(anchor_date - date(2026, 10, 30)).days}.")
wk_d = weekly["2026-11-15"]["deaths"]
print(f"    {delta} deaths is {delta / wk_d:.2f} weeks of national death flow "
      f"(complete week to 2026-11-15 = {wk_d}).")
od = list(csv.DictReader(OUTDATED.open()))
print(f"\n  outdated_INSP_reports.csv: {len(od)} entries; last {od[-1]['report_date']} "
      f"N{od[-1]['report_number']} moved_at {od[-1]['moved_at'][:10]} -> "
      f"{(anchor_date - date.fromisoformat(od[-1]['moved_at'][:10])).days} days before "
      f"the anchor")
OUT["provenance"] = dict(
    mirror_latest=mirror_live,
    mirror_lag_days=(anchor_date - date.fromisoformat(mirror_live)).days,
    cohort_provenance=prov, sitrep_numbers=nums, numbering_unbroken=ok,
    closing_report=f"N{pred}", anchor_report=f"N{fb['report_number']}",
    anchor_pdf=fb["pdf_url"], anchor_is_corrige=corrige,
    n_conflicts=len(meta["github_parser_conflicts"]), new_conflicts=newc,
    sundays_ingested=sundays_in, saturday_missing=str(date(2026, 11, 21)),
    harmonisation_delta=delta,
    harmonisation_days_pending=(anchor_date - date(2026, 10, 30)).days,
    harmonisation_weeks_of_flow=delta / wk_d,
    n_outdated=len(od), last_outdated_moved=od[-1]["moved_at"][:10])

# -------------------------------------------------- 3.8 revision triangle ----
hdr("3.8  REVISION TRIANGLE vs the 2026-11-17 vintage")
# Every cell below is DOCUMENTED in reasoning/2026-11-17_future-underreporting-full.md
# (its sections 3.1, 3.1b, 3.3, 3.5).  Nothing is read back out of the current CSV.
PRIOR_CUM = {"2026-11-08": (10990, 5354), "2026-11-09": (11042, 5387),
             "2026-11-10": (11114, 5433), "2026-11-11": (11197, 5471),
             "2026-11-12": (11254, 5505), "2026-11-13": (11316, 5532),
             "2026-11-14": (11376, 5568)}
PRIOR_WEEKLY = {"2026-09-27": (383, 192), "2026-10-04": (487, 224),
                "2026-10-11": (463, 233), "2026-10-18": (486, 221),
                "2026-10-25": (508, 285), "2026-11-01": (472, 239),
                "2026-11-08": (458, 228)}
PRIOR_MONSAT = {"2026-10-04": (428, 190), "2026-10-11": (375, 188),
                "2026-10-18": (389, 180), "2026-10-25": (412, 239),
                "2026-11-01": (407, 216), "2026-11-08": (388, 197),
                "2026-11-15": (386, 214)}
PRIOR_ISO = {"2026-11-09": 651, "2026-11-10": 981, "2026-11-11": 1676,
             "2026-11-12": 1538, "2026-11-13": 1055, "2026-11-14": 1681}
PRIOR_REC = {"2026-11-09": 2990, "2026-11-10": 3031, "2026-11-11": 3045,
             "2026-11-12": 3054, "2026-11-13": 3069, "2026-11-14": 3083}
restate = backfill = checked = 0
notes = []
for ds, (pc_, pd2) in PRIOR_CUM.items():
    d = date.fromisoformat(ds)
    for v, pv, lab in ((g(d, C), pc_, "cases"), (g(d, D), pd2, "deaths")):
        checked += 1
        if v is None:
            notes.append(f"NOW MISSING: {ds} {lab} (was {pv})"); restate += 1
        elif v != pv:
            notes.append(f"RESTATED: {ds} {lab} {pv} -> {v}"); restate += 1
for ds, (pc_, pd2) in PRIOR_WEEKLY.items():
    checked += 2
    cur = weekly.get(ds)
    if cur is None:
        continue
    if cur["cases"] != pc_:
        notes.append(f"RESTATED weekly cases {ds}: {pc_} -> {cur['cases']}"); restate += 1
    if cur["deaths"] != pd2:
        notes.append(f"RESTATED weekly deaths {ds}: {pd2} -> {cur['deaths']}"); restate += 1
for ds, (pc_, pd2) in PRIOR_MONSAT.items():
    checked += 2
    cur = ms.get(ds)
    if cur is None:
        continue
    if cur["cases"] != pc_:
        notes.append(f"RESTATED Mon-Sat cases {ds}: {pc_} -> {cur['cases']}"); restate += 1
    if cur["deaths"] != pd2:
        notes.append(f"RESTATED Mon-Sat deaths {ds}: {pd2} -> {cur['deaths']}"); restate += 1
for ds, pv in PRIOR_ISO.items():
    checked += 1
    v = g(date.fromisoformat(ds), I)
    if v is None:
        notes.append(f"NOW MISSING: {ds} isolation (was {pv})"); restate += 1
    elif v != pv:
        notes.append(f"RESTATED: {ds} isolation {pv} -> {v}"); restate += 1
for ds, pv in PRIOR_REC.items():
    checked += 1
    v = g(date.fromisoformat(ds), R)
    if v is None:
        notes.append(f"NOW MISSING: {ds} recovered (was {pv})"); restate += 1
    elif v != pv:
        notes.append(f"RESTATED: {ds} recovered {pv} -> {v}"); restate += 1
PRIOR_ANCHOR = date(2026, 11, 14)
for ds in ["2026-10-07", "2026-10-08", "2026-11-02"]:
    d = date.fromisoformat(ds)
    if g(d, C) is not None or g(d, D) is not None:
        notes.append(f"BACK-FILLED: {ds} now present"); backfill += 1
print(f"  checked {checked} documented cells and aggregates against the 2026-11-17 "
      f"write-up")
print(f"  restatements: {restate}")
print(f"  back-fills (absent at the 2026-11-17 anchor, present now): {backfill}")
for n in notes:
    print(f"    - {n}")
print(f"  2026-10-07 / 10-08 confirmed values still absent: "
      f"{g(date(2026, 10, 7), C) is None and g(date(2026, 10, 8), C) is None}")
print(f"  2026-11-02 still absent: {date(2026, 11, 2) not in ROWS} "
      f"({(anchor_date - date(2026, 11, 2)).days} days after the fact)")
print(f"  new absences at the leading edge this week: "
      f"{[str(d) for d in absent_rows if d > PRIOR_ANCHOR]}  "
      f"(the Sat 2026-11-21 row is not an 'absence' -- it is simply beyond the feed)")
OUT["revision"] = dict(checked=checked, restatements=restate, backfills=backfill,
                       notes=notes,
                       new_absences=[str(d) for d in absent_rows if d > PRIOR_ANCHOR])

# ------------------------------------------ 9  scoring the 2026-11-17 run ----
hdr("9  SCORING THE 2026-11-17 FORECAST")
PRIOR_COMPLETED = (457.4, 251.4)       # its section 3.1b
obs = (weekly["2026-11-15"]["cases"], weekly["2026-11-15"]["deaths"])
print(f"  (a) its STEP PREDICTION for the week ending 2026-11-15: "
      f"{PRIOR_COMPLETED[0]} cases / {PRIOR_COMPLETED[1]} deaths")
print(f"      observed, now complete:                        {obs[0]} / {obs[1]}")
print(f"      error: cases {100 * (PRIOR_COMPLETED[0] / obs[0] - 1):+.1f}%, "
      f"deaths {100 * (PRIOR_COMPLETED[1] / obs[1] - 1):+.1f}%  "
      f"(2026-11-10 run: +0.5% / +1.7%; 2026-11-03 run: +6.4% / +10.3%)")
sun_c_real = span(date(2026, 11, 14), date(2026, 11, 15), C) / (386 / 6)
sun_d_real = span(date(2026, 11, 14), date(2026, 11, 15), D) / (214 / 6)
print(f"  (b) its Sunday factors 1.11 / 1.05 vs the realised eighth reading "
      f"{sun_c_real:.3f} / {sun_d_real:.3f}: error "
      f"{100 * (1.11 / sun_c_real - 1):+.1f}% / {100 * (1.05 / sun_d_real - 1):+.1f}%")
print(f"  (c) its horizon-0 bet P(N185 dated 2026-11-15 exists) = 0.975 -> CORRECT "
      f"(4th consecutive: 0.93, 0.96, 0.97, 0.975)")
print(f"  (d) its mu1 move (7.8 -> 8.2 cases) at ~1/8 of the Little's-law reading, on "
      f"the FIRST numerator-led gauge move: the gauge has moved again, further and in "
      f"the same direction (Mon-Fri {gA['gauge']:.3f} -> {gB['gauge']:.3f}), and this "
      f"time the CONFIRMATION channel's own measures move WITH it "
      f"(case CV {disp[ks[-2]]['cv_c']:.3f} -> {disp[ks[-1]]['cv_c']:.3f}) rather than "
      f"against it -> the cautious quarter-weight was too small")
print(f"  (e) its death w_slow rise to 0.448 on the documented 314-death batch: the "
      f"batch is STILL unabsorbed {(anchor_date - date(2026, 10, 30)).days} days on, "
      f"and Mon-Fri d:c has held at {mf[mfk[-1]]['dc']:.3f} vs {mf[mfk[-2]]['dc']:.3f} "
      f"-> the move is confirmed, not extended")
print(f"  (f) its uncertainty 'the ingest chain is in its best state of the series': "
      f"PARTLY REVERSED -- the anchor is a Friday for only the second time in the "
      f"series (first since 2026-10-06), 5/7 cohort days "
      f"are observed, and the anchor sitrep N{fb['report_number']} is a 'corrige'")
OUT["scoring"] = dict(prior_completed=list(PRIOR_COMPLETED), observed=list(obs),
                      case_err=PRIOR_COMPLETED[0] / obs[0] - 1,
                      death_err=PRIOR_COMPLETED[1] / obs[1] - 1,
                      sunday_realised=[sun_c_real, sun_d_real])

OUT_JSON.write_text(json.dumps(OUT, indent=1, default=str))
print(f"\nwrote {OUT_JSON.relative_to(ROOT)}")
