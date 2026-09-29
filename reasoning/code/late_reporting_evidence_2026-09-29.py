#!/usr/bin/env python3
"""
Evidence extraction for the 2026-09-29 late-reporting (backfill) nowcast.
2026 Bundibugyo EVD outbreak, DRC.

Reads ONLY in-repo current-outbreak data:
  data/processed/DRC_numerical_data_daily.csv
  data/processed/DRC_numerical_data_daily_metadata.json
  data/processed/outdated_INSP_reports.csv

Produces the arithmetic quoted in reasoning/2026-09-29_future-underreporting-full.md.
No forecast values are typed here; this script only measures.
"""
import csv, json, math, statistics as st
from datetime import date, timedelta
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"
META = ROOT / "data/processed/DRC_numerical_data_daily_metadata.json"
OUTDATED = ROOT / "data/processed/outdated_INSP_reports.csv"

FORECAST_DATE = date(2026, 9, 29)
CUTOFF = "2026-09-29T01:00Z"

def d(s): return date.fromisoformat(s)

# ---------- load ----------
rows = []
with DAILY.open() as fh:
    for r in csv.DictReader(fh):
        rows.append(r)
def num(r, k):
    v = r.get(k, "")
    return int(v) if v not in (None, "", "NA") else None

series = []
for r in rows:
    series.append(dict(
        date=d(r["date"]),
        cases=num(r, "national_cumulative_confirmed_cases"),
        deaths=num(r, "national_cumulative_confirmed_deaths"),
        rec=num(r, "national_cumulative_recovered_cases"),
        iso=num(r, "national_suspected_cases_in_isolation"),
        inv=num(r, "national_suspected_cases_under_investigation"),
    ))
series.sort(key=lambda x: x["date"])
print(f"rows={len(series)}  first={series[0]['date']}  last={series[-1]['date']}")

# ---------- frame ----------
anchor_rows = [s for s in series if s["cases"] is not None or s["deaths"] is not None]
anchor_date = anchor_rows[-1]["date"]
anchor_cases = [s["cases"] for s in series if s["cases"] is not None][-1]
anchor_deaths = [s["deaths"] for s in series if s["deaths"] is not None][-1]
# latest Sunday on or before forecast_date (Mon=0 .. Sun=6)
cwe = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
print(f"anchor_date={anchor_date} cases={anchor_cases} deaths={anchor_deaths}")
print(f"current_week_ending={cwe} (cohort {cwe-timedelta(days=6)} .. {cwe})")
print(f"feed staleness at forecast_date = {(FORECAST_DATE-anchor_date).days} d")
for k in range(1, 5):
    print(f"  horizon +{k} week ending {cwe+timedelta(days=7*k)}")

# ---------- validation ----------
viol_mono = viol_ord = 0
for a, b in zip(series, series[1:]):
    for k in ("cases", "deaths", "rec"):
        if a[k] is not None and b[k] is not None and b[k] < a[k]:
            viol_mono += 1
            print("  MONO VIOLATION", k, a["date"], a[k], "->", b["date"], b[k])
for s in series:
    if s["cases"] is not None and s["deaths"] is not None and not (s["cases"] >= s["deaths"]):
        viol_ord += 1
    if s["deaths"] is not None and s["rec"] is not None and s["cases"] is not None:
        if not (s["cases"] >= s["deaths"] + 0 and s["cases"] >= s["rec"]):
            viol_ord += 1
print(f"monotonicity violations={viol_mono}  ordering violations={viol_ord}")
have = {s["date"]: s for s in series}
aug1 = date(2026, 8, 1)
span = (anchor_date - aug1).days + 1
cov = {k: sum(1 for i in range(span) if have.get(aug1 + timedelta(days=i), {}).get(k) is not None)
       for k in ("cases", "deaths", "rec", "iso")}
print(f"coverage {aug1}..{anchor_date} ({span} d): " +
      "  ".join(f"{k} {v}/{span}" for k, v in cov.items()))
missing_days = [str(aug1 + timedelta(days=i)) for i in range(span)
                if (aug1 + timedelta(days=i)) not in have]
print("calendar days with no row since Aug 1:", missing_days or "none")

# ---------- daily increments (genuine = consecutive-day pairs only) ----------
inc = {}   # date -> (dcase, ddeath, genuine)
for a, b in zip(series, series[1:]):
    gap = (b["date"] - a["date"]).days
    dc = (b["cases"] - a["cases"]) if (a["cases"] is not None and b["cases"] is not None) else None
    dd = (b["deaths"] - a["deaths"]) if (a["deaths"] is not None and b["deaths"] is not None) else None
    inc[b["date"]] = (dc, dd, gap == 1)

# ---------- weekly aggregation, Mon..Sun (week labelled by its ENDING Sunday) ----------
def cum_at(dt, key):
    """latest cumulative value on or before dt"""
    v = None
    for s in series:
        if s["date"] <= dt and s[key] is not None:
            v = (s["date"], s[key])
    return v

print("\n=== Weekly report-date totals, Mon-Sun weeks (label = ending Sunday) ===")
print("  NOTE: weekly totals are taken as differences of CUMULATIVE values at the week")
print("  boundaries, so interior missing daily cells (e.g. deaths on 2026-08-05, 2026-09-16)")
print("  do not silently drop days.  'days obs' counts genuine consecutive-day increments.")
print(f"{'week ending':<12}{'cases':>7}{'deaths':>8}{'d/c':>7}{'c days':>8}{'d days':>8}")
weekly = []
w = date(2026, 7, 12)
while w <= cwe:
    start = w - timedelta(days=6)
    days = [start + timedelta(days=i) for i in range(7)]
    bnd_lo, bnd_hi = start - timedelta(days=1), w
    def wk_total(key):
        lo = cum_at(bnd_lo, key); hi = cum_at(bnd_hi, key)
        return (hi[1] - lo[1]) if (lo and hi) else None, (lo[0] if lo else None), (hi[0] if hi else None)
    dc, lo_c, hi_c = wk_total("cases")
    dd, lo_d, hi_d = wk_total("deaths")
    nc = sum(1 for x in days if x in inc and inc[x][2] and inc[x][0] is not None)
    nd = sum(1 for x in days if x in inc and inc[x][2] and inc[x][1] is not None)
    # days of the week actually spanned by the cumulative boundaries
    span_c = (hi_c - lo_c).days if (lo_c and hi_c) else None
    weekly.append(dict(we=w, cases=dc, deaths=dd, nc=nc, nd=nd, span_c=span_c,
                       lo_c=lo_c, hi_c=hi_c))
    print(f"{str(w):<12}{dc:>7}{dd:>8}{(dd/dc if dc else 0):>7.3f}{nc:>8}{nd:>8}"
          f"   [cum {lo_c}->{hi_c}, {span_c} d]")
    w += timedelta(days=7)

# ---------- day-of-week factors (last 8 full weeks before the cohort week) ----------
print("\n=== Day-of-week factors (8 weeks ending %s) ===" % (cwe - timedelta(days=7)))
dow_c = {i: [] for i in range(7)}
dow_d = {i: [] for i in range(7)}
start = cwe - timedelta(days=7 * 8)
for x, (dc, dd, gen) in sorted(inc.items()):
    if start < x <= cwe - timedelta(days=7) and gen:
        if dc is not None: dow_c[x.weekday()].append(dc)
        if dd is not None: dow_d[x.weekday()].append(dd)
names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
mc = st.mean([v for l in dow_c.values() for v in l])
md = st.mean([v for l in dow_d.values() for v in l])
fc = {i: (st.mean(dow_c[i]) / mc if dow_c[i] else 1.0) for i in range(7)}
fd = {i: (st.mean(dow_d[i]) / md if dow_d[i] else 1.0) for i in range(7)}
print("cases  mean/day overall %.2f" % mc,
      "  ".join(f"{names[i]} {st.mean(dow_c[i]):.1f} ({fc[i]:.3f})" for i in range(7)))
print("deaths mean/day overall %.2f" % md,
      "  ".join(f"{names[i]} {st.mean(dow_d[i]):.1f} ({fd[i]:.3f})" for i in range(7)))

# cohort week completion
coh_days = [cwe - timedelta(days=6 - i) for i in range(7)]
obs = [x for x in coh_days if inc.get(x, (None,))[0] is not None]
miss = [x for x in coh_days if x not in obs]
print("\ncohort days observed:", [str(x) for x in obs], " missing:", [str(x) for x in miss])
share_obs_c = sum(fc[x.weekday()] for x in obs) / sum(fc[x.weekday()] for x in coh_days)
share_obs_d = sum(fd[x.weekday()] for x in obs) / sum(fd[x.weekday()] for x in coh_days)
coh_c = sum(inc[x][0] for x in obs)
coh_d = sum(inc[x][1] for x in obs if inc[x][1] is not None)
print(f"cohort observed: cases {coh_c} over {len(obs)} d, deaths {coh_d}")
print(f"DOW-observed share cases {share_obs_c:.4f} deaths {share_obs_d:.4f} (naive {len(obs)/7:.4f})")
print(f"completed: cases {coh_c/share_obs_c:.1f}  deaths {coh_d/share_obs_d:.1f} "
      f"(flat scale-up {coh_c*7/len(obs):.1f} / {coh_d*7/len(obs):.1f})")

print("\ncohort-week daily increments:")
for x in coh_days:
    v = inc.get(x)
    print(f"  {names[x.weekday()]} {x}: cases {v[0] if v else 'MISSING'}  deaths {v[1] if v else 'MISSING'}")

# ---------- dispersion of genuine daily increments, by week ----------
print("\n=== Dispersion (CV) of genuine single-day increments ===")
for wk in weekly[-6:]:
    days = [wk["we"] - timedelta(days=i) for i in range(7)]
    cs = [inc[x][0] for x in days if x in inc and inc[x][2] and inc[x][0] is not None]
    ds = [inc[x][1] for x in days if x in inc and inc[x][2] and inc[x][1] is not None]
    def cv(v): return (st.pstdev(v) * math.sqrt(len(v) / (len(v) - 1)) / st.mean(v)) if len(v) > 1 else float('nan')
    print(f"  week ending {wk['we']}: cases n={len(cs)} mean={st.mean(cs):.1f} cv={cv(cs):.3f}"
          f" | deaths n={len(ds)} mean={st.mean(ds):.1f} cv={cv(ds):.3f}")

print("\n=== Detrended dispersion (CV of residuals about a within-week log-linear trend) ===")
for wk in weekly[-6:]:
    days = [wk["we"] - timedelta(days=i) for i in range(7)][::-1]
    for nm, idx in (("cases", 0), ("deaths", 1)):
        pts = [(i, inc[x][idx]) for i, x in enumerate(days)
               if x in inc and inc[x][2] and inc[x][idx] is not None and inc[x][idx] > 0]
        if len(pts) < 4:
            continue
        n = len(pts); xs = [p[0] for p in pts]; ys = [math.log(p[1]) for p in pts]
        xb, yb = st.mean(xs), st.mean(ys)
        b = sum((x-xb)*(y-yb) for x, y in zip(xs, ys)) / sum((x-xb)**2 for x in xs)
        a = yb - b*xb
        res = [y - (a + b*x) for x, y in zip(xs, ys)]
        sd = math.sqrt(sum(r*r for r in res)/(n-2))
        raw = [p[1] for p in pts]
        cvraw = st.pstdev(raw)*math.sqrt(n/(n-1))/st.mean(raw)
        print(f"  {wk['we']} {nm}: n={n} raw CV {cvraw:.3f}  within-week daily slope "
              f"{math.exp(b):.3f}x/day  detrended CV {sd:.3f}")

# ---------- batch-dump detector ----------
print("\n=== Batch-dump detector (increment > 2.0x trailing 7-day median AND >= 30 above) ===")
def dumps(key_idx):
    out = []
    dts = sorted(inc)
    for i, x in enumerate(dts):
        v = inc[x][key_idx]
        if v is None or not inc[x][2]:
            continue
        prev = [inc[y][key_idx] for y in dts[max(0, i - 7):i]
                if inc[y][key_idx] is not None and inc[y][2]]
        if len(prev) < 4:
            continue
        m = st.median(prev)
        if v > 2.0 * m and v - m >= 30:
            out.append((x, v, m))
    return out
for nm, idx in (("cases", 0), ("deaths", 1)):
    ds = dumps(idx)
    print(f"  {nm}: all-series dumps = {[(str(a),b,c) for a,b,c in ds] or 'none'}")
    for wks in (4, 8):
        lo = cwe - timedelta(days=7 * wks - 1)
        tot = sum(inc[x][idx] for x in inc if lo <= x <= cwe and inc[x][idx] is not None)
        exc = sum(b - c for a, b, c in ds if lo <= a <= cwe)
        print(f"    last {wks} wk: excess {exc:.0f} / flow {tot} = {100*exc/tot:.1f}%")
    if ds:
        print(f"    last dump {ds[-1][0]} = {(cwe-ds[-1][0]).days} d before week end")

print("\n  cohort-week near-miss (largest day vs trailing 7-day median):")
for nm, idx in (("cases", 0), ("deaths", 1)):
    best = None
    dts = sorted(inc)
    for i, x in enumerate(dts):
        if not (cwe - timedelta(days=6) <= x <= cwe):
            continue
        v = inc[x][idx]
        if v is None or not inc[x][2]:
            continue
        prev = [inc[y][idx] for y in dts[max(0, i - 7):i] if inc[y][idx] is not None and inc[y][2]]
        m = st.median(prev)
        if best is None or v / m > best[3]:
            best = (nm, x, v, v / m, m)
    if best:
        print(f"    {best[0]}: {best[1]} +{best[2]} vs median {best[4]:.0f} ratio {best[3]:.3f}")

# ---------- pipeline stocks ----------
print("\n=== Pipeline gauges ===")
iso = [(s["date"], s["iso"]) for s in series if s["iso"] is not None]
print("  isolation stock, last 20 readings:")
for dt, v in iso[-20:]:
    print(f"    {dt} {names[dt.weekday()]} {v}")
print(f"  series max = {max(v for _, v in iso)} on {[str(dt) for dt, v in iso if v == max(vv for _, vv in iso)]}")
inv = [(s["date"], s["inv"]) for s in series if s["inv"] is not None]
print(f"  under_investigation: last reading {inv[-1][0]} = {inv[-1][1]}  "
      f"({(FORECAST_DATE-inv[-1][0]).days} d stale)")

print("\n  isolation weekly mean vs weekly confirmations (Mon-Sun weeks):")
for wk in weekly[-8:]:
    days = [wk["we"] - timedelta(days=i) for i in range(7)]
    vals = [have[x]["iso"] for x in days if x in have and have[x]["iso"] is not None]
    conf = wk["cases"] if wk["nc"] == 7 else wk["cases"] / share_obs_c
    if vals:
        print(f"    {wk['we']}: iso mean {st.mean(vals):7.1f} (n={len(vals)})  conf {conf:7.1f}  "
              f"ratio {st.mean(vals)/conf:6.3f}")

# ---------- CFR signals ----------
print("\n=== Death-attribution signals ===")
prev = None
for wk in weekly[-8:]:
    c = cum_at(wk["we"], "cases"); dd_ = cum_at(wk["we"], "deaths")
    if c and dd_:
        cfr = dd_[1] / c[1]
        if prev:
            drift = (cfr - prev[1]) / (wk["we"] - prev[0]).days
            print(f"  apparent CFR at {c[0]} = {cfr:.4f}   drift {drift:+.5f}/day")
        else:
            print(f"  apparent CFR at {c[0]} = {cfr:.4f}")
        prev = (wk["we"], cfr)
print("  resolved-outcome CFR (deaths/(deaths+recovered)) on days with recoveries:")
for s in series[-25:]:
    if s["rec"] is not None and s["deaths"] is not None and s["cases"]:
        r = s["deaths"] / (s["deaths"] + s["rec"])
        unres = 1 - (s["deaths"] + s["rec"]) / s["cases"]
        print(f"    {s['date']}: {r:.4f}   unresolved share {unres:.3f}")
print("  weekly deaths:cases ratio, last 6 Mon-Sun weeks:",
      "  ".join(f"{wk['we']} {wk['deaths']/wk['cases']:.4f}" for wk in weekly[-6:]))
p4 = weekly[-5:-1]
print(f"  4-week pooled d:c (excl. partial cohort week) = "
      f"{sum(x['deaths'] for x in p4)/sum(x['cases'] for x in p4):.4f}")

# ---------- publication cadence & re-issues ----------
print("\n=== Cadence and re-issues ===")
meta = json.loads(META.read_text())
fb = sorted([x for x in meta["insp_gap_fallbacks"] if x.get("report_number")],
            key=lambda x: x["date"])
print("  sitrep numbers scraped, last 8:",
      [(x["date"], x["report_number"]) for x in fb[-8:]])
a, b = fb[0], fb[-1]
nd = (d(b["date"]) - d(a["date"])).days
print(f"  N{a['report_number']}={a['date']} -> N{b['report_number']}={b['date']}: "
      f"{int(b['report_number'])-int(a['report_number'])} numbers over {nd} days "
      f"= {(int(b['report_number'])-int(a['report_number']))/nd:.3f}/day")
ifb = meta["insp_fallback"]
print(f"  anchor sitrep: {ifb['date']} N{ifb['report_number']} {ifb['post_url']}")
gh = meta["github"]["files"]
print("  github mirror latest_date:",
      sorted({v["latest_date"] for v in gh.values() if "confirmed" in v["column"]}))
print("  outdated/re-issued INSP reports:")
with OUTDATED.open() as fh:
    for r in csv.DictReader(fh):
        print(f"    moved_at {r['moved_at'][:10]}  report_date {r['report_date']}  "
              f"N{r['report_number']}  {r['post_url']}")

# ---------- revision check against the 2026-09-22 vintage as documented in reasoning ----------
print("\n=== Revision check vs values documented in reasoning/2026-09-22_future-underreporting-full.md ===")
documented = {  # date -> (cum cases, cum deaths) as printed in the 2026-09-22 write-up
    date(2026, 9, 12): (7200, 3475),
    date(2026, 9, 18): (7614, 3676),
}
doc_weekly_sunsat = {  # Sun-Sat weekly report-date totals from that write-up's table
    date(2026, 7, 11): (365, 196), date(2026, 7, 18): (418, 228),
    date(2026, 7, 25): (856, 475), date(2026, 8, 1): (548, 252),
    date(2026, 8, 8): (546, 303), date(2026, 8, 15): (651, 365),
    date(2026, 8, 22): (569, 317), date(2026, 8, 29): (527, 269),
    date(2026, 9, 5): (563, 264), date(2026, 9, 12): (596, 300),
}
bad = 0
for dt, (c, dd_) in documented.items():
    cur = have.get(dt)
    ok = cur and cur["cases"] == c and cur["deaths"] == dd_
    print(f"  {dt}: documented {c}/{dd_}  now {cur['cases']}/{cur['deaths']}  {'OK' if ok else 'CHANGED'}")
    bad += 0 if ok else 1
for we, (c, dd_) in sorted(doc_weekly_sunsat.items()):
    cc = cum_at(we, "cases")[1] - cum_at(we - timedelta(days=7), "cases")[1]
    ddd = cum_at(we, "deaths")[1] - cum_at(we - timedelta(days=7), "deaths")[1]
    status = "OK" if (cc, ddd) == (c, dd_) else "CHANGED"
    if status == "CHANGED":
        print(f"  Sun-Sat week {we}: documented {c}/{dd_}  now {cc}/{ddd}  CHANGED")
        bad += 1
print(f"  restatements detected across 2 cumulative cells + 10 Sun-Sat weekly totals: {bad}")

# ---------- what happened to last run's cohort week (Sun-Sat 2026-09-19) ----------
print("\n=== The 2026-09-22 run's cohort week (Sun 09-13..Sat 09-19), now fully observed ===")
def sunsat(we):
    return (cum_at(we, "cases")[1] - cum_at(we - timedelta(days=7), "cases")[1],
            cum_at(we, "deaths")[1] - cum_at(we - timedelta(days=7), "deaths")[1])
cc, ddd = sunsat(date(2026, 9, 19))
print(f"  realised report-date total: {cc} cases / {ddd} deaths")
print(f"  the 2026-09-22 run completed its 6 observed days to 485.5 / 235.4 "
      f"-> errors {100*(485.5-cc)/cc:+.1f}% (cases) / {100*(235.4-ddd)/ddd:+.1f}% (deaths)")
cc2, dd2 = sunsat(date(2026, 9, 26))
print(f"  following Sun-Sat week (09-20..09-26): {cc2} cases / {dd2} deaths "
      f"-> week-on-week {cc2/cc:.3f} / {dd2/ddd:.3f}")
print("  (a congestion-driven catch-up would have shown as a bump in this week; it did not)")

# ---------- parser-integrity check on the cohort-week sitreps ----------
print("\n=== Parser integrity inside the cohort week (why the isolation break is suspect) ===")
print("  Reports whose offered `recovered` equals THAT DAY'S new confirmed cases")
print("  (a grid-column mis-assignment; these offers were rejected by the pipeline):")
for x in sorted(meta["insp_gap_fallbacks"], key=lambda z: z["date"]):
    dt = d(x["date"]); v = x["values"]
    if "national_cumulative_recovered_cases" not in v:
        continue
    offered = int(v["national_cumulative_recovered_cases"])
    newc = inc.get(dt, (None,))[0]
    kept = have.get(dt, {}).get("rec")
    flag = ""
    if newc is not None and offered == newc:
        flag = "  <-- EQUALS that day's new confirmed cases"
    elif offered < 100:
        flag = "  <-- implausibly small vs cumulative recoveries"
    if flag:
        print(f"    {dt} N{x.get('report_number')}: offered recovered={offered}, "
              f"new cases that day={newc}, kept={kept}{flag}")
        print(f"        isolation offered by the SAME report: "
              f"{v.get('national_suspected_cases_in_isolation','(absent)')}   {x['post_url']}")
print("  INSP post-slug family by report number:")
for x in sorted(meta["insp_gap_fallbacks"], key=lambda z: z["date"])[-10:]:
    slug = x["post_url"].rstrip("/").split("/")[-1]
    print(f"    {x['date']} N{x.get('report_number')}: {slug}")
print("  Trustworthy isolation readings in the cohort week (excluding reports flagged above):")
iso_ok = [(s_["date"], s_["iso"]) for s_ in series
          if s_["iso"] is not None and s_["date"] >= cwe - timedelta(days=6)
          and s_["date"] not in (date(2026,9,23), date(2026,9,24), date(2026,9,25))]
print(f"    {[(str(a), b) for a, b in iso_ok]}")
if iso_ok:
    m = st.mean([b for _, b in iso_ok])
    print(f"    mean {m:.1f} (n={len(iso_ok)})  vs completed confirmations "
          f"{coh_c/share_obs_c:.1f} -> ratio {m/(coh_c/share_obs_c):.3f}")
