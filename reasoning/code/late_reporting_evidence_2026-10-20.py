#!/usr/bin/env python3
"""
Truncation / delay-shape EVIDENCE for the late-reporting (backfill) nowcast.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-10-20.

This script MEASURES ONLY.  It sets no forecast parameter.  Everything it prints
is arithmetic on in-repo files:

    data/processed/DRC_numerical_data_daily.csv
    data/processed/DRC_numerical_data_daily_metadata.json
    data/processed/outdated_INSP_reports.csv
    forecasts/future_underreporting/2026-10-13_full.csv   (prior round, for scoring)

Sections mirror the write-up reasoning/2026-10-20_future-underreporting-full.md:
  3.1 weekly report-date totals by cumulative-boundary differencing
  3.2 day-of-week structure -- and the CADENCE BREAK that invalidated the old factors
  3.3 dispersion of genuine single-day increments (raw / detrended / weekend-merged)
  3.4 lumpy-backfill detector
  3.5 the congestion gauge, recomputed with TRUE (complete-week) denominators
  3.6 death-attribution signals
  3.7 cadence, parser, provenance, publication coverage, re-issues
  3.8 the vintage revision check against the cells documented by the 2026-10-13 run
  9   scoring the 2026-10-13 forecast

Writes reasoning/code/_late_evidence_2026-10-20.json.
Interpreter: /usr/bin/python3.13
"""
import csv
import json
import statistics
from datetime import date, timedelta
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"
META = ROOT / "data/processed/DRC_numerical_data_daily_metadata.json"
OUTDATED = ROOT / "data/processed/outdated_INSP_reports.csv"
PRIOR_CSV = ROOT / "forecasts/future_underreporting/2026-10-13_full.csv"
OUT_JSON = ROOT / "reasoning/code/_late_evidence_2026-10-20.json"

FORECAST_DATE = date(2026, 10, 20)          # pipeline runtime contract
INFO_CUTOFF = "2026-10-20T01:00Z"           # shared issue time

OUT = {"forecast_date": str(FORECAST_DATE), "info_cutoff": INFO_CUTOFF}


# --------------------------------------------------------------------------- IO
def load_series():
    rows = list(csv.DictReader(DAILY.open()))
    ser = {}
    for r in rows:
        d = date.fromisoformat(r["date"])

        def g(col):
            v = r[col]
            return int(v) if v not in ("", None) else None

        ser[d] = dict(
            cases=g("national_cumulative_confirmed_cases"),
            deaths=g("national_cumulative_confirmed_deaths"),
            recov=g("national_cumulative_recovered_cases"),
            iso=g("national_suspected_cases_in_isolation"),
            susp_inv=g("national_suspected_cases_under_investigation"),
        )
    return ser


SER = load_series()
DATES = sorted(SER)


def cum(d, key):
    """Cumulative value at date d, or None if that date carries no usable value."""
    return SER.get(d, {}).get(key)


def last_cum_on_or_before(d, key):
    for k in reversed(DATES):
        if k <= d and SER[k][key] is not None:
            return k, SER[k][key]
    return None, None


# ------------------------------------------------------------------ 2. FRAME
anchor_date = max(d for d in DATES if SER[d]["cases"] is not None or SER[d]["deaths"] is not None)
anchor_cases = SER[anchor_date]["cases"]
anchor_deaths = SER[anchor_date]["deaths"]
# latest Sunday on or before forecast_date (Mon=0..Sun=6)
cwe = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
cws = cwe - timedelta(days=6)
assert cwe.weekday() == 6 and cwe <= FORECAST_DATE

print("=" * 78)
print(f"forecast_date       {FORECAST_DATE}   info cutoff {INFO_CUTOFF}")
print(f"anchor_date         {anchor_date}  cases {anchor_cases}  deaths {anchor_deaths}")
print(f"current_week_ending {cwe}   cohort week {cws} .. {cwe}")
print(f"feed staleness      {(FORECAST_DATE - anchor_date).days} d")
print(f"series rows         {len(DATES)}   span {DATES[0]} .. {DATES[-1]}")
print("=" * 78)

OUT["frame"] = dict(anchor_date=str(anchor_date), anchor_cases=anchor_cases,
                    anchor_deaths=anchor_deaths, current_week_ending=str(cwe),
                    cohort_week_start=str(cws),
                    staleness_days=(FORECAST_DATE - anchor_date).days,
                    n_rows=len(DATES),
                    horizons={f"+{k}": str(cwe + timedelta(days=7 * k)) for k in range(1, 5)})

# data-quality: monotonicity
viol = []
for key in ("cases", "deaths", "recov"):
    prev = None
    for d in DATES:
        v = SER[d][key]
        if v is None:
            continue
        if prev is not None and v < prev:
            viol.append((key, str(d), prev, v))
        prev = v
print(f"\n[data quality] monotonicity violations on cases/deaths/recovered: {len(viol)} {viol}")
ord_viol = [str(d) for d in DATES
            if SER[d]["cases"] is not None and SER[d]["deaths"] is not None
            and SER[d]["deaths"] > SER[d]["cases"]]
print(f"[data quality] ordering violations (deaths > cases): {len(ord_viol)}")
OUT["data_quality"] = dict(monotonicity_violations=viol, ordering_violations=ord_viol)


# ------------------------------------------------- 3.1 weekly report-date totals
print("\n--- 3.1  Weekly report-date totals (differences of CUMULATIVE boundaries) ---")
weeks = []
w_end = cwe
while w_end - timedelta(days=6) >= date(2026, 8, 10):
    w_start = w_end - timedelta(days=6)
    b0, c0 = last_cum_on_or_before(w_start - timedelta(days=1), "cases")
    b1, c1 = last_cum_on_or_before(w_end, "cases")
    _, d0 = last_cum_on_or_before(w_start - timedelta(days=1), "deaths")
    _, d1 = last_cum_on_or_before(w_end, "deaths")
    n_rows_with_value = sum(1 for d in DATES if w_start <= d <= w_end and SER[d]["cases"] is not None)
    # days of FLOW recovered by differencing: from the opening boundary to the closing one
    n_flow = (b1 - b0).days if (b0 and b1) else 0
    weeks.append(dict(end=w_end, start=w_start, cases=c1 - c0, deaths=d1 - d0,
                      b_open=b0, b_close=b1, n_resolvable=n_rows_with_value, n_flow=n_flow))
    w_end -= timedelta(days=7)
weeks.reverse()

print(f"{'week ending':<12}{'cases':>8}{'deaths':>8}{'d:c':>8}{'flow d':>8}{'resolvable':>12}"
      f"  boundaries")
for w in weeks:
    print(f"{str(w['end']):<12}{w['cases']:>8}{w['deaths']:>8}{w['deaths']/w['cases']:>8.3f}"
          f"{w['n_flow']:>8}{w['n_resolvable']:>12}  {w['b_open']} -> {w['b_close']}")

ratios_c = [weeks[i]["cases"] / weeks[i - 1]["cases"] for i in range(1, len(weeks))]
ratios_d = [weeks[i]["deaths"] / weeks[i - 1]["deaths"] for i in range(1, len(weeks))]
print("\nweek-on-week ratios, cases : " + "  ".join(f"{v:.3f}" for v in ratios_c[-5:]))
print("week-on-week ratios, deaths: " + "  ".join(f"{v:.3f}" for v in ratios_d[-5:]))

# like-for-like Mon..Fri, needs no completion at all
def monfri(w_end_):
    ws = w_end_ - timedelta(days=6)
    _, c0 = last_cum_on_or_before(ws - timedelta(days=1), "cases")
    _, c1 = last_cum_on_or_before(ws + timedelta(days=4), "cases")
    _, d0 = last_cum_on_or_before(ws - timedelta(days=1), "deaths")
    _, d1 = last_cum_on_or_before(ws + timedelta(days=4), "deaths")
    return c1 - c0, d1 - d0


mf_now = monfri(cwe)
mf_prev = monfri(cwe - timedelta(days=7))
print(f"\nlike-for-like Mon..Fri   cases {mf_now[0]} vs {mf_prev[0]} = {mf_now[0]/mf_prev[0]:.3f}"
      f"   deaths {mf_now[1]} vs {mf_prev[1]} = {mf_now[1]/mf_prev[1]:.3f}")

two_wk_c = weeks[-1]["cases"] / weeks[-3]["cases"]
two_wk_d = weeks[-1]["deaths"] / weeks[-3]["deaths"]
last4_c = sum(w["cases"] for w in weeks[-4:]); prev4_c = sum(w["cases"] for w in weeks[-8:-4])
last4_d = sum(w["deaths"] for w in weeks[-4:]); prev4_d = sum(w["deaths"] for w in weeks[-8:-4])
print(f"two-week view   cases {weeks[-3]['cases']} -> {weeks[-1]['cases']} = {two_wk_c:.3f} "
      f"({two_wk_c**0.5:.3f}/wk)   deaths {two_wk_d:.3f} ({two_wk_d**0.5:.3f}/wk)")
print(f"four-on-four    cases {last4_c}/{prev4_c} = {last4_c/prev4_c:.3f} "
      f"({(last4_c/prev4_c)**0.25:.3f}/wk)   deaths {last4_d}/{prev4_d} = {last4_d/prev4_d:.3f} "
      f"({(last4_d/prev4_d)**0.25:.3f}/wk)")

OUT["weekly"] = [dict(end=str(w["end"]), cases=w["cases"], deaths=w["deaths"],
                      dc=round(w["deaths"] / w["cases"], 4), n_flow=w["n_flow"],
                      n_resolvable=w["n_resolvable"]) for w in weeks]
OUT["growth"] = dict(wow_cases=round(ratios_c[-1], 4), wow_deaths=round(ratios_d[-1], 4),
                     monfri_cases=round(mf_now[0] / mf_prev[0], 4),
                     monfri_deaths=round(mf_now[1] / mf_prev[1], 4),
                     twowk_per_week_cases=round(two_wk_c ** 0.5, 4),
                     twowk_per_week_deaths=round(two_wk_d ** 0.5, 4),
                     four_on_four_per_week_cases=round((last4_c / prev4_c) ** 0.25, 4),
                     four_on_four_per_week_deaths=round((last4_d / prev4_d) ** 0.25, 4))


# -------------------------------------------- genuine consecutive-day increments
def day_increments(w_end_, key):
    """(date, increment) for days whose increment is a GENUINE consecutive-day step."""
    ws = w_end_ - timedelta(days=6)
    out = []
    for d in [ws + timedelta(days=i) for i in range(7)]:
        p = d - timedelta(days=1)
        if SER.get(d, {}).get(key) is not None and SER.get(p, {}).get(key) is not None:
            out.append((d, SER[d][key] - SER[p][key]))
    return out


print("\n--- cohort-week single-day increments (all genuine this week) ---")
inc_c = day_increments(cwe, "cases")
inc_d = day_increments(cwe, "deaths")
print(f"{'date':<12}{'dow':<5}{'cases':>8}{'deaths':>8}{'isolation':>11}")
for (d, c), (_, dd) in zip(inc_c, inc_d):
    print(f"{str(d):<12}{d.strftime('%a'):<5}{c:>8}{dd:>8}{str(SER[d]['iso']):>11}")
print(f"{'TOTAL':<17}{sum(c for _, c in inc_c):>8}{sum(v for _, v in inc_d):>8}")
OUT["cohort_week_increments"] = dict(
    cases={str(d): v for d, v in inc_c}, deaths={str(d): v for d, v in inc_d},
    isolation={str(d): SER[d]["iso"] for d, _ in inc_c})


# ------------------------------- 3.2 day-of-week structure and the cadence break
print("\n--- 3.2  Day-of-week structure: the factors used by the last three runs are STALE ---")
DOW = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def dow_table(week_ends, key):
    buckets = {i: [] for i in range(7)}
    for we in week_ends:
        for d, v in day_increments(we, key):
            buckets[d.weekday()].append(v)
    allv = [v for b in buckets.values() for v in b]
    mean = statistics.mean(allv)
    return {DOW[i]: (statistics.mean(buckets[i]) if buckets[i] else None,
                     (statistics.mean(buckets[i]) / mean) if buckets[i] else None,
                     len(buckets[i])) for i in range(7)}, mean


old_ends = [w["end"] for w in weeks if w["end"] <= date(2026, 10, 4)]
new_ends = [date(2026, 10, 11), date(2026, 10, 18)]
for key in ("cases", "deaths"):
    told, mold = dow_table(old_ends, key)
    tnew, mnew = dow_table(new_ends, key)
    print(f"\n  {key}: factors over the 8 weeks ending <= 2026-10-04 (overall mean {mold:.2f}/day)")
    print("    " + "  ".join(f"{k} {told[k][1]:.3f}" for k in DOW))
    print(f"  {key}: the two weeks ending 2026-10-11 / 2026-10-18 (overall mean {mnew:.2f}/day)")
    print("    " + "  ".join(
        f"{k} {tnew[k][1]:.3f}" if tnew[k][1] is not None else f"{k}  n/a" for k in DOW))
    OUT.setdefault("dow", {})[key] = dict(
        old={k: (round(v[1], 4) if v[1] is not None else None) for k, v in told.items()},
        new={k: (round(v[1], 4) if v[1] is not None else None) for k, v in tnew.items()},
        old_mean=round(mold, 3), new_mean=round(mnew, 3))

print("\n  Sunday increments in order: " + "  ".join(
    f"{d}:{v}" for d, v in
    [(dd, SER[dd]['cases'] - SER[dd - timedelta(days=1)]['cases'])
     for dd in DATES if dd.weekday() == 6 and dd >= date(2026, 9, 13)
     and SER[dd]['cases'] is not None and SER.get(dd - timedelta(days=1), {}).get('cases') is not None]))
print("  Saturday increments in order: " + "  ".join(
    f"{d}:{v}" for d, v in
    [(dd, SER[dd]['cases'] - SER[dd - timedelta(days=1)]['cases'])
     for dd in DATES if dd.weekday() == 5 and dd >= date(2026, 9, 13)
     and SER[dd]['cases'] is not None and SER.get(dd - timedelta(days=1), {}).get('cases') is not None]))

# weekend-vs-week arithmetic: is the Sat/Sun pair EXTRA mass or a REDISTRIBUTION?
# NOTE the week mean must come from the TRUE week total (a cumulative-boundary
# difference), never from the sum of the available single-day increments, or a week
# with interior gaps is scored against a truncated denominator.
wk_total = {str(w["end"]): dict(cases=w["cases"], deaths=w["deaths"]) for w in weeks}
for we in (date(2026, 10, 4), date(2026, 10, 11), date(2026, 10, 18)):
    for key in ("cases", "deaths"):
        inc = dict(day_increments(we, key))
        sat = inc.get(we - timedelta(days=1)); sun = inc.get(we)
        if sat is None or sun is None:
            continue
        wk_mean = wk_total[str(we)][key] / 7
        print(f"  week {we} {key:6s}: Sat {sat} + Sun {sun} = {sat+sun} over 2 d "
              f"({(sat+sun)/2:.1f}/d) vs week mean {wk_mean:.1f}/d "
              f"-> weekend is {100*((sat+sun)/2/wk_mean - 1):+.1f}% of the week rate")
        OUT.setdefault("weekend", {})[f"{we}_{key}"] = dict(
            sat=sat, sun=sun, week_mean=round(wk_mean, 2),
            weekend_rel=round((sat + sun) / 2 / wk_mean, 4))


# ----------------------------------------------------------- 3.3 dispersion
print("\n--- 3.3  Dispersion of genuine single-day increments ---")


def cv(vals):
    if len(vals) < 2 or statistics.mean(vals) == 0:
        return None
    return statistics.stdev(vals) / statistics.mean(vals)


def detrended_cv(pairs):
    """CV of residuals about a within-week log-linear trend, rescaled by the mean."""
    import math
    if len(pairs) < 3:
        return None
    xs = [(d - pairs[0][0]).days for d, _ in pairs]
    ys = [math.log(max(v, 0.5)) for _, v in pairs]
    xm, ym = statistics.mean(xs), statistics.mean(ys)
    sxx = sum((x - xm) ** 2 for x in xs)
    if sxx == 0:
        return None
    b = sum((x - xm) * (y - ym) for x, y in zip(xs, ys)) / sxx
    fitted = [math.exp(ym + b * (x - xm)) for x in xs]
    resid = [v - f for (_, v), f in zip(pairs, fitted)]
    m = statistics.mean([v for _, v in pairs])
    return (statistics.stdev(resid) / m) if len(resid) > 1 and m else None


print(f"{'week ending':<13}{'n_c':>4}{'raw CV c':>10}{'detr c':>9}{'merged c':>10}"
      f"{'n_d':>5}{'raw CV d':>10}{'detr d':>9}{'merged d':>10}")
disp = {}
for w in weeks:
    row = {}
    for key, tag in (("cases", "c"), ("deaths", "d")):
        pr = day_increments(w["end"], key)
        vals = [v for _, v in pr]
        row[f"n_{tag}"] = len(vals)
        row[f"raw_{tag}"] = cv(vals)
        row[f"detr_{tag}"] = detrended_cv(pr)
        # weekend-merged: replace Sat and Sun by their 2-day mean, if both present
        dd = dict(pr)
        sat, sun = w["end"] - timedelta(days=1), w["end"]
        if sat in dd and sun in dd:
            m = (dd[sat] + dd[sun]) / 2
            dd[sat] = dd[sun] = m
        row[f"merged_{tag}"] = cv(list(dd.values()))
    disp[str(w["end"])] = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()}

    def f(x):
        return f"{x:.3f}" if isinstance(x, float) else "  n/a"
    print(f"{str(w['end']):<13}{row['n_c']:>4}{f(row['raw_c']):>10}{f(row['detr_c']):>9}"
          f"{f(row['merged_c']):>10}{row['n_d']:>5}{f(row['raw_d']):>10}{f(row['detr_d']):>9}"
          f"{f(row['merged_d']):>10}")

prior8 = [disp[str(w["end"])] for w in weeks if w["end"] <= date(2026, 10, 4)]
for tag, name in (("c", "cases"), ("d", "deaths")):
    med_raw = statistics.median([r[f"raw_{tag}"] for r in prior8 if r[f"raw_{tag}"]])
    med_det = statistics.median([r[f"detr_{tag}"] for r in prior8 if r[f"detr_{tag}"]])
    print(f"  median over the 8 weeks ending <= 2026-10-04, {name}: raw {med_raw:.3f}  "
          f"detrended {med_det:.3f}   <-- cohort week raw {disp[str(cwe)][f'raw_{tag}']:.3f}, "
          f"merged {disp[str(cwe)][f'merged_{tag}']:.3f}")
    OUT.setdefault("dispersion_benchmark", {})[name] = dict(median_raw=round(med_raw, 4),
                                                            median_detrended=round(med_det, 4))
OUT["dispersion"] = disp


# ----------------------------------------------------- 3.4 lumpy-backfill detector
print("\n--- 3.4  Lumpy-backfill detector (>2.0x trailing 7-day median AND >=30 above it) ---")
FLAG_RATIO, FLAG_EXCESS = 2.0, 30


def all_increments(key):
    out = []
    for i, d in enumerate(DATES):
        p = d - timedelta(days=1)
        if SER[d][key] is not None and SER.get(p, {}).get(key) is not None:
            out.append((d, SER[d][key] - SER[p][key]))
    return out


detector = {}
for key in ("cases", "deaths"):
    inc = all_increments(key)
    flags = []
    for i, (d, v) in enumerate(inc):
        trail = [x for _, x in inc[max(0, i - 7):i]]
        if len(trail) < 4:
            continue
        med = statistics.median(trail)
        if med > 0 and v >= FLAG_RATIO * med and (v - med) >= FLAG_EXCESS:
            flags.append((d, v, med, v / med))
    for nwk in (4, 8):
        start = cwe - timedelta(days=7 * nwk - 1)
        wind = [(d, v) for d, v in inc if start <= d <= cwe]
        tot = sum(v for _, v in wind)
        lump = sum(v for d, v, _, _ in flags if start <= d <= cwe)
        print(f"  {key:6s} {nwk}-week window: flagged mass {lump}/{tot} = "
              f"{100*lump/tot if tot else 0:.1f}%")
        detector[f"{key}_{nwk}wk_share"] = round(lump / tot, 4) if tot else 0.0
    last = flags[-1] if flags else None
    if last:
        print(f"  {key:6s} last flagged dump: {last[0]}  (+{last[1]} vs trailing median "
              f"{last[2]:.0f}, ratio {last[3]:.2f})  -- {(cwe - last[0]).days} days before week end")
        detector[f"{key}_last_flag"] = dict(date=str(last[0]), value=last[1],
                                            ratio=round(last[3], 3),
                                            days_before_week_end=(cwe - last[0]).days)
    # cohort-week maximum vs its own trailing median
    inc_map = {d: v for d, v in inc}
    best = max(((d, v) for d, v in inc if cws <= d <= cwe), key=lambda t: t[1])
    idx = [i for i, (d, _) in enumerate(inc) if d == best[0]][0]
    trail = [x for _, x in inc[max(0, idx - 7):idx]]
    med = statistics.median(trail)
    print(f"  {key:6s} cohort-week maximum: {best[0]} +{best[1]} vs trailing 7-day median "
          f"{med:.1f}  ratio {best[1]/med:.3f}  excess {best[1]-med:+.1f}  "
          f"({'FLAG' if best[1] >= FLAG_RATIO*med and best[1]-med >= FLAG_EXCESS else 'no flag'})")
    detector[f"{key}_cohort_max"] = dict(date=str(best[0]), value=best[1],
                                         trailing_median=med, ratio=round(best[1] / med, 4),
                                         excess=best[1] - med)
OUT["detector"] = detector


# ------------------------------------------------------- 3.5 the congestion gauge
print("\n--- 3.5  Congestion gauge: isolation stock / weekly confirmations ---")
print("        (recomputed with TRUE complete-week denominators throughout)")
gauge = []
print(f"{'week ending':<13}{'iso mean':>10}{'n':>4}{'confirmations':>15}{'stock/conf':>12}")
for w in weeks:
    iso = [SER[d]["iso"] for d in DATES if w["start"] <= d <= w["end"] and SER[d]["iso"] is not None]
    if not iso:
        continue
    m = statistics.mean(iso)
    g = m / w["cases"]
    gauge.append(dict(end=str(w["end"]), iso_mean=round(m, 1), n=len(iso),
                      confirmations=w["cases"], ratio=round(g, 4)))
    print(f"{str(w['end']):<13}{m:>10.1f}{len(iso):>4}{w['cases']:>15}{g:>12.3f}")
g_prev, g_now = gauge[-2], gauge[-1]
print(f"\n  week-on-week: pool {g_prev['iso_mean']} -> {g_now['iso_mean']} "
      f"({100*(g_now['iso_mean']/g_prev['iso_mean']-1):+.1f}%), "
      f"confirmations {g_prev['confirmations']} -> {g_now['confirmations']} "
      f"({100*(g_now['confirmations']/g_prev['confirmations']-1):+.1f}%), "
      f"ratio {g_prev['ratio']:.3f} -> {g_now['ratio']:.3f}")
print(f"  last 4 weeks: " + " -> ".join(f"{x['ratio']:.3f}" for x in gauge[-4:])
      + f"   |  Aug/early-Sep plateau: "
      + " ".join(f"{x['ratio']:.3f}" for x in gauge[:3]))
OUT["gauge"] = gauge

si_date, si_val = last_cum_on_or_before(anchor_date, "susp_inv")
print(f"\n  national_suspected_cases_under_investigation: last value {si_val} at {si_date} "
      f"-- {(anchor_date - si_date).days} days stale (testing-scale-up confounder UNREADABLE)")
OUT["susp_under_investigation"] = dict(last_date=str(si_date), last_value=si_val,
                                       stale_days=(anchor_date - si_date).days)


# ------------------------------------------------ 3.6 death-attribution signals
print("\n--- 3.6  Death-attribution signals ---")
att = {}
pts = [d for d in DATES if d >= date(2026, 9, 13) and SER[d]["cases"] and SER[d]["deaths"]]
print("  apparent cumulative CFR (deaths/cases) at week ends:")
cfr_pts = []
for d in pts:
    if d.weekday() == 6 or d == anchor_date:
        v = SER[d]["deaths"] / SER[d]["cases"]
        cfr_pts.append((d, v))
        print(f"    {d}  {v:.4f}")
for i in range(1, len(cfr_pts)):
    (d0, v0), (d1, v1) = cfr_pts[i - 1], cfr_pts[i]
    print(f"    drift {d0} -> {d1}: {(v1-v0)/(d1-d0).days:+.6f}/day")
att["cfr_points"] = [(str(d), round(v, 5)) for d, v in cfr_pts]
att["cfr_drift_last"] = round((cfr_pts[-1][1] - cfr_pts[-2][1])
                              / (cfr_pts[-1][0] - cfr_pts[-2][0]).days, 6)

print("\n  resolved-outcome CFR  deaths/(deaths+recovered)  and  unresolved share:")
res_pts = []
for d in [dd for dd in DATES if dd >= date(2026, 10, 9)
          and SER[dd]["deaths"] and SER[dd]["recov"] and SER[dd]["cases"]]:
    rc = SER[d]["deaths"] / (SER[d]["deaths"] + SER[d]["recov"])
    un = 1 - (SER[d]["deaths"] + SER[d]["recov"]) / SER[d]["cases"]
    res_pts.append((d, rc, un))
    print(f"    {d}  resolved CFR {rc:.4f}   unresolved share {un:.4f}")
att["resolved"] = [(str(d), round(a, 5), round(b, 5)) for d, a, b in res_pts]
att["resolved_cfr_week_change"] = round(res_pts[-1][1] - res_pts[2][1], 5)
att["unresolved_week_change"] = round(res_pts[-1][2] - res_pts[2][2], 5)
print(f"    change over the cohort week (10-11 -> {anchor_date}): resolved CFR "
      f"{att['resolved_cfr_week_change']:+.5f}, unresolved share {att['unresolved_week_change']:+.5f}")

dc = [w["deaths"] / w["cases"] for w in weeks[-6:]]
print(f"\n  weekly d:c last six weeks: " + "  ".join(f"{v:.3f}" for v in dc))
print(f"  4-week pooled d:c = {last4_d}/{last4_c} = {last4_d/last4_c:.4f}")
att["dc_recent"] = [round(v, 4) for v in dc]
att["dc_pooled_4wk"] = round(last4_d / last4_c, 4)
OUT["attribution"] = att


# ------------------------- 3.7 cadence, parser, provenance, coverage, re-issues
print("\n--- 3.7  Cadence, parser state, provenance, publication coverage, re-issues ---")
meta = json.load(META.open())
gh = {k.split("__")[1]: v for k, v in meta["github"]["files"].items()}
print("  GitHub mirror latest dates:")
for k, v in gh.items():
    print(f"    {k:45s} {v['latest_date']}  {v['latest_value']}")
mirror_latest = date.fromisoformat(gh["national_cumulative_confirmed_cases"]["latest_date"])
print(f"  mirror is {(anchor_date - mirror_latest).days} d behind the anchor")

fb = meta["insp_fallback"]
print(f"  insp_fallback (the anchor row): {fb['date']}  N{fb['report_number']}  {fb['post_url']}")
gapf = [f for f in meta.get("insp_gap_fallbacks", []) if f["date"] >= "2026-10-11"]
print("  INSP direct-parser rows inside / around the cohort week:")
for f in sorted(gapf, key=lambda x: x["date"]):
    ok = f["values"].get("national_cumulative_confirmed_cases", "")
    print(f"    {f['date']}  N{f['report_number']}  cases={ok}  "
          f"{'USABLE' if ok not in ('4', '') else 'DEGENERATE'}")
conf = [c for c in meta.get("github_parser_conflicts", []) if c["date"] >= "2026-09-20"]
print(f"  github/parser conflicts since 2026-09-20: {len(conf)}")
for c in conf:
    print(f"    {c['date']}  preferred={c['preferred_source']}  "
          + "; ".join(f"{x['column'].replace('national_cumulative_','')}: gh={x['github_value']} "
                      f"parser={x['parser_value']}" for x in c["differences"]))

# publication coverage over the last 28 days
cov_start = anchor_date - timedelta(days=27)
have = [d for d in DATES if cov_start <= d <= anchor_date and SER[d]["cases"] is not None]
missing = [str(cov_start + timedelta(days=i)) for i in range(28)
           if (cov_start + timedelta(days=i)) not in have]
print(f"  publication coverage {cov_start} .. {anchor_date}: {len(have)}/28 days carry a usable "
      f"confirmed value; missing {missing}")
norow = [m for m in missing if date.fromisoformat(m) not in SER]
print(f"    of which NO ROW AT ALL: {norow};  row present but confirmed rejected: "
      f"{[m for m in missing if m not in norow]}")
cohort_cov = sum(1 for d in DATES if cws <= d <= cwe and SER[d]["cases"] is not None)
print(f"  COHORT WEEK coverage: {cohort_cov}/7 days carry a usable confirmed value")

reiss = list(csv.DictReader(OUTDATED.open()))
print(f"  outdated_INSP_reports.csv: {len(reiss)} entries; most recent moved_at "
      f"{reiss[-1]['moved_at'][:10]} (report_date {reiss[-1]['report_date']}, "
      f"N{reiss[-1]['report_number']}) -- "
      f"{(FORECAST_DATE - date.fromisoformat(reiss[-1]['moved_at'][:10])).days} days ago")
OUT["provenance"] = dict(
    mirror_latest=str(mirror_latest), mirror_lag_days=(anchor_date - mirror_latest).days,
    anchor_report=f"N{fb['report_number']} {fb['date']}", anchor_post_url=fb["post_url"],
    conflicts_since_0920=[dict(date=c["date"], preferred=c["preferred_source"],
                               diffs=[(x["column"], x["github_value"], x["parser_value"])
                                      for x in c["differences"]]) for c in conf],
    coverage_28d=f"{len(have)}/28", coverage_missing=missing, no_row_at_all=norow,
    cohort_week_coverage=f"{cohort_cov}/7",
    reissue_entries=len(reiss), last_reissue=reiss[-1]["moved_at"][:10])


# ------------------------------------------------------ 3.8 vintage revision check
print("\n--- 3.8  Vintage revision check vs the cells documented by the 2026-10-13 run ---")
# cumulative confirmed cells printed in reasoning/2026-10-13_future-underreporting-full.md
DOC_CUM = {  # date: (cases, deaths) as that run recorded them
    "2026-10-04": (8603, 4148), "2026-10-05": (8665, 4178), "2026-10-06": (8728, 4205),
    "2026-10-09": (8914, 4315), "2026-10-10": (8978, 4336),
}
DOC_ISO = {"2026-10-05": 890, "2026-10-06": 1066, "2026-10-07": 980,
           "2026-10-08": 950, "2026-10-09": 946, "2026-10-10": 945}
# weekly totals that run published (differences of cumulative boundaries -> they test
# every week boundary cell from 2026-08-09 to 2026-10-04 at once)
DOC_WEEKLY = {"2026-08-16": (640, 367), "2026-08-23": (563, 302), "2026-08-30": (516, 270),
              "2026-09-06": (586, 276), "2026-09-13": (572, 284), "2026-09-20": (475, 222),
              "2026-09-27": (383, 192), "2026-10-04": (487, 224)}
DOC_BLOCK = dict(cases=186, deaths=110)      # 2026-10-07..09 three-day block

restated, checked = [], 0
for ds, (c, d_) in DOC_CUM.items():
    dd = date.fromisoformat(ds)
    checked += 2
    if SER[dd]["cases"] != c:
        restated.append(("cases", ds, c, SER[dd]["cases"]))
    if SER[dd]["deaths"] != d_:
        restated.append(("deaths", ds, d_, SER[dd]["deaths"]))
for ds, v in DOC_ISO.items():
    dd = date.fromisoformat(ds)
    checked += 1
    if SER[dd]["iso"] != v:
        restated.append(("iso", ds, v, SER[dd]["iso"]))
wk_now = {str(w["end"]): (w["cases"], w["deaths"]) for w in weeks}
for ds, v in DOC_WEEKLY.items():
    checked += 2
    if ds in wk_now and wk_now[ds] != v:
        restated.append(("weekly", ds, v, wk_now[ds]))
blk_c = SER[date(2026, 10, 9)]["cases"] - SER[date(2026, 10, 6)]["cases"]
blk_d = SER[date(2026, 10, 9)]["deaths"] - SER[date(2026, 10, 6)]["deaths"]
checked += 2
if (blk_c, blk_d) != (DOC_BLOCK["cases"], DOC_BLOCK["deaths"]):
    restated.append(("block_1007_1009", "2026-10-07..09",
                     (DOC_BLOCK["cases"], DOC_BLOCK["deaths"]), (blk_c, blk_d)))
print(f"  cells / aggregates checked: {checked}")
print(f"  restatements of any kind:   {len(restated)}  {restated}")
backfilled = [ds for ds in ("2026-10-07", "2026-10-08")
              if SER[date.fromisoformat(ds)]["cases"] is not None]
print(f"  2026-10-07 / 2026-10-08 confirmed cells back-filled now that the week is closed? "
      f"{backfilled if backfilled else 'NO -- still blank, the gap is permanent'}")
if date(2026, 10, 3) in SER and SER[date(2026, 10, 3)]["cases"] is not None:
    print(f"  *** 2026-10-03 has been BACK-FILLED: the 2026-10-13 run recorded 'no row at all' "
          f"for this date; the file now carries cases {SER[date(2026,10,3)]['cases']} / deaths "
          f"{SER[date(2026,10,3)]['deaths']} (single-day step +"
          f"{SER[date(2026,10,3)]['cases']-SER[date(2026,10,2)]['cases']} cases / +"
          f"{SER[date(2026,10,3)]['deaths']-SER[date(2026,10,2)]['deaths']} deaths). This is a "
          f"RETROSPECTIVE INGEST event: a date that was missing is now present, while the week "
          f"total it sits inside (487 / 224) is unchanged -- so it redistributes mass within the "
          f"week rather than adding any.")
else:
    print("  2026-10-03 row present now? NO -- still absent")
OUT["vintage"] = dict(checked=checked, restatements=restated,
                      backfilled_1007_1008=backfilled,
                      row_1003_present=date(2026, 10, 3) in SER)


# ------------------------------------------ 9. scoring the 2026-10-13 forecast
print("\n--- 9.  Scoring the 2026-10-13 run against what the series has since shown ---")
PRIOR = dict(
    completed_week_1011=dict(cases=427.9, deaths=219.8),   # its day-of-week completion
    gauge_1011=2.250,                                       # its congestion reading
    iso_mean_1011_n6=962.8,
    r=0.96,
    p_sunday_report_1011=0.90,
    w_slow=dict(cases=0.180, deaths=0.415), mu1=dict(cases=7.9, deaths=5.6),
    headline=dict(cases=0.957, deaths=0.926),
    still4=dict(cases=0.486, deaths=0.350),
    wnever=dict(cases=0.455, deaths=0.291),
    vintage_clean=True,
)
true_1011 = next(w for w in weeks if w["end"] == date(2026, 10, 11))
score = {}
for k in ("cases", "deaths"):
    est = PRIOR["completed_week_1011"][k]
    act = true_1011[k]
    err = (est - act) / act
    score[f"completion_err_{k}"] = round(err, 4)
    print(f"  completion of week ending 2026-10-11, {k:6s}: estimated {est} vs TRUE {act}  "
          f"-> {100*err:+.1f}%")
iso_1011 = statistics.mean([SER[d]["iso"] for d in DATES
                            if date(2026, 10, 5) <= d <= date(2026, 10, 11)
                            and SER[d]["iso"] is not None])
true_gauge_1011 = iso_1011 / true_1011["cases"]
print(f"  congestion gauge for week ending 2026-10-11: that run read {PRIOR['gauge_1011']:.3f} "
      f"(a SERIES MAXIMUM, pool {PRIOR['iso_mean_1011_n6']} on n=6 / confirmations "
      f"{PRIOR['completed_week_1011']['cases']} completed)")
print(f"      TRUE value with the complete week: {iso_1011:.1f} / {true_1011['cases']} = "
      f"{true_gauge_1011:.3f}   -> overstated by {100*(PRIOR['gauge_1011']/true_gauge_1011-1):+.1f}%")
print(f"      and this run's reading is {g_now['ratio']:.3f}: the 'series maximum' was partly a "
      f"completion artefact and the gauge has since FALLEN")
score["gauge_1011_prior"] = PRIOR["gauge_1011"]
score["gauge_1011_true"] = round(true_gauge_1011, 4)
score["gauge_1018"] = g_now["ratio"]

sun_row = SER.get(date(2026, 10, 11), {})
print(f"  its horizon-0 assumption (a sitrep dated Sun 2026-10-11 exists, p = "
      f"{PRIOR['p_sunday_report_1011']}): the feed now carries 2026-10-11 = "
      f"{sun_row.get('cases')} / {sun_row.get('deaths')} -> CONFIRMED "
      f"(note the github/parser conflict at that date: 9066 vs 9065, github retained)")
score["sunday_1011_confirmed"] = sun_row.get("cases") is not None

fwd_c = PRIOR["completed_week_1011"]["cases"] * PRIOR["r"]
fwd_d = PRIOR["completed_week_1011"]["deaths"] * PRIOR["r"]
print(f"  its implied report-date step for the week ending 2026-10-18 "
      f"(its completed flow x r = {PRIOR['r']}): {fwd_c:.0f} cases / {fwd_d:.0f} deaths; "
      f"observed {weeks[-1]['cases']} / {weeks[-1]['deaths']} "
      f"-> {100*(fwd_c/weeks[-1]['cases']-1):+.1f}% / {100*(fwd_d/weeks[-1]['deaths']-1):+.1f}%")
score["forward_step_err_cases"] = round(fwd_c / weeks[-1]["cases"] - 1, 4)
score["forward_step_err_deaths"] = round(fwd_d / weeks[-1]["deaths"] - 1, 4)

d_sun = SER[date(2026, 10, 11)]["deaths"] - SER[date(2026, 10, 10)]["deaths"]
print(f"  the death risk it priced (an unresolvable 2026-10-07..09 block at 36.7/day, a "
      f"flag-level day not excluded): the week's TRUE death total is {true_1011['deaths']} "
      f"(vs its completed {PRIOR['completed_week_1011']['deaths']}, "
      f"{100*(true_1011['deaths']/PRIOR['completed_week_1011']['deaths']-1):+.1f}%); its largest "
      f"testable day is Sun 2026-10-11 at +{d_sun}; the block cells were never back-filled")
score["deaths_week_1011_true"] = true_1011["deaths"]
score["deaths_sunday_1011"] = d_sun
OUT["scoring"] = score

prior_rows = list(csv.DictReader(PRIOR_CSV.open()))
print("\n  2026-10-13 published medians (for the week-on-week comparison in the write-up):")
for r in prior_rows:
    if r["quantity"] == "unreported_this_week":
        print(f"    {r['metric']:6s} unreported_this_week {r['median']}  "
              f"(90% {r['lo90']}-{r['hi90']})")
OUT["prior_published"] = {
    r["metric"] + "_" + r["quantity"] + "_" + r["horizon"]:
        dict(median=float(r["median"]), lo90=float(r["lo90"]), hi90=float(r["hi90"]))
    for r in prior_rows}

OUT_JSON.write_text(json.dumps(OUT, indent=1, default=str))
print(f"\nwrote {OUT_JSON.relative_to(ROOT)}")
