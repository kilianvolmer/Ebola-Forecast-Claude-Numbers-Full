"""Evidence screen for the 2026-10-27 combined BDBV forecast round (DRC).

Reads ONLY in-repo current-outbreak data:
  data/processed/DRC_numerical_data_daily.csv
  data/processed/uganda/*.csv
Prints the diagnostics the reasoning file cites. No forecast values here.
Run: python3 -I reasoning/code/all_forecast_evidence_2026-10-27.py
"""
import csv, math, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SER = ROOT / "data/processed/DRC_numerical_data_daily.csv"
CUTOFF = dt.date(2026, 10, 27)
FORECAST_DATE = dt.date(2026, 10, 27)

rows = []
with open(SER) as f:
    for r in csv.DictReader(f):
        d = dt.date.fromisoformat(r["date"])
        if d > CUTOFF:
            continue
        def g(k):
            v = r.get(k, "")
            return int(v) if v not in ("", None) else None
        rows.append(dict(date=d,
                         cases=g("national_cumulative_confirmed_cases"),
                         deaths=g("national_cumulative_confirmed_deaths"),
                         rec=g("national_cumulative_recovered_cases"),
                         iso=g("national_suspected_cases_in_isolation")))
rows.sort(key=lambda r: r["date"])
print(f"rows <= cutoff: {len(rows)}   span {rows[0]['date']} .. {rows[-1]['date']}")

obs = [r for r in rows if r["cases"] is not None or r["deaths"] is not None]
anchor = obs[-1]
print(f"ANCHOR  date={anchor['date']} ({anchor['date'].strftime('%A')})  "
      f"cases={anchor['cases']}  deaths={anchor['deaths']}  rec={anchor['rec']}  iso={anchor['iso']}")

# ---- data quality -------------------------------------------------------
missing = [r["date"] for r in rows if r["cases"] is None]
print("rows with blank cases:", missing)
# calendar gaps in last 60 days
span = [rows[i]["date"] for i in range(len(rows))]
gaps = []
for a, b in zip(span, span[1:]):
    if (b - a).days != 1:
        gaps.append((a, b, (b-a).days))
print("calendar gaps (whole series):", gaps[-6:])
# monotonicity
viol = 0
prevc = prevd = -1
for r in rows:
    if r["cases"] is not None:
        if r["cases"] < prevc: viol += 1
        prevc = r["cases"]
    if r["deaths"] is not None:
        if r["deaths"] < prevd: viol += 1
        prevd = r["deaths"]
print("monotonicity violations:", viol)

# ---- daily increments, allocating blocks over blank days ----------------
def daily(metric):
    """Return dict date -> increment, blocks allocated evenly over gap days."""
    pts = [(r["date"], r[metric]) for r in rows if r[metric] is not None]
    out = {}
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        n = (d1 - d0).days
        inc = v1 - v0
        for j in range(1, n+1):
            out[d0 + dt.timedelta(days=j)] = inc / n
    return out, pts

dc, ptsc = daily("cases")
dd, ptsd = daily("deaths")

# ---- weekly (Mon-Sun) ---------------------------------------------------
def week_end(d):
    return d + dt.timedelta(days=(6 - d.weekday()) % 7)

print("\nweek_ending  new_cases  ratio   new_deaths ratio   D/C   mean_iso")
weeks = {}
for d, v in dc.items():
    weeks.setdefault(week_end(d), [0.0, 0.0, []])[0] += v
for d, v in dd.items():
    weeks.setdefault(week_end(d), [0.0, 0.0, []])[1] += v
isomap = {r["date"]: r["iso"] for r in rows if r["iso"] is not None}
for d, v in isomap.items():
    weeks.setdefault(week_end(d), [0.0, 0.0, []])[2].append(v)
ks = sorted(weeks)
prev = None; prevd_ = None
wk_tab = []
for k in ks:
    c, de, iso = weeks[k]
    # only complete weeks (all 7 days covered by increments)
    ndays = sum(1 for j in range(7) if (k - dt.timedelta(days=j)) in dc)
    rc = c/prev if prev else float('nan')
    rd = de/prevd_ if prevd_ else float('nan')
    mi = sum(iso)/len(iso) if iso else float('nan')
    wk_tab.append((k, c, de, ndays, mi))
    if ndays == 7:
        print(f"{k}  {c:8.1f}  {rc:6.3f}  {de:8.1f}  {rd:6.3f}  {de/c:5.3f}  {mi:7.1f}"
              + ("   [PARTIAL]" if ndays < 7 else ""))
    else:
        print(f"{k}  {c:8.1f}  {rc:6.3f}  {de:8.1f}  {rd:6.3f}  {de/c:5.3f}  {mi:7.1f}   [PARTIAL {ndays}/7]")
    prev, prevd_ = c, de

# ---- day-of-week profile (last 10 complete weeks of daily rows) ---------
print("\nDOW multipliers (last 70 days with daily increments, normalised to mean 1):")
end = anchor["date"]
start = end - dt.timedelta(days=69)
for name, dmap in (("cases", dc), ("deaths", dd)):
    tot = [0.0]*7; cnt = [0]*7
    for d, v in dmap.items():
        if start <= d <= end:
            tot[d.weekday()] += v; cnt[d.weekday()] += 1
    means = [tot[i]/cnt[i] for i in range(7)]
    gm = sum(means)/7
    mult = [m/gm for m in means]
    print(f"  {name}: " + "  ".join(f"{['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][i]}={mult[i]:.4f}" for i in range(7)))
    globals()["DOW_"+name] = mult

# ---- trailing windows at anchor ----------------------------------------
def window_sum(dmap, end, days):
    return sum(dmap.get(end - dt.timedelta(days=j), 0.0) for j in range(days))

A = anchor["date"]
print(f"\nTrailing windows ending {A}:")
for days in (7, 14, 21, 28, 35):
    sc = window_sum(dc, A, days); sd_ = window_sum(dd, A, days)
    print(f"  {days:2d}d: cases {sc:7.1f} (weekly-equiv {sc*7/days:6.1f})   "
          f"deaths {sd_:6.1f} (weekly-equiv {sd_*7/days:6.1f})   D/C {sd_/sc:.3f}")

# DOW-adjusted rolling-7 at each of the last 25 days
print("\nDOW-adjusted rolling-7 (cases / deaths), last 25 days:")
def dow_adj_r7(dmap, mult, end):
    s = 0.0; w = 0.0
    for j in range(7):
        d = end - dt.timedelta(days=j)
        if d in dmap:
            s += dmap[d] / mult[d.weekday()]
            w += 1
    return s * 7 / w / 7 * 7 if w else float('nan')
for j in range(24, -1, -1):
    d = A - dt.timedelta(days=j)
    rc = dow_adj_r7(dc, DOW_cases, d)
    rd = dow_adj_r7(dd, DOW_deaths, d)
    print(f"  {d} {d.strftime('%a')}  c={rc:7.1f}  d={rd:6.1f}  (raw inc c={dc.get(d,float('nan')):5.1f} d={dd.get(d,float('nan')):5.1f})")

# ---- quasi-Poisson log-linear fit over trailing windows -----------------
def loglin(dmap, end, days):
    xs, ys = [], []
    for j in range(days):
        d = end - dt.timedelta(days=j)
        if d in dmap and dmap[d] > 0:
            xs.append(-j); ys.append(math.log(dmap[d] / 1.0))
    n = len(xs)
    mx = sum(xs)/n; my = sum(ys)/n
    sxx = sum((x-mx)**2 for x in xs); sxy = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    b = sxy/sxx; a = my - b*mx
    lvl = math.exp(a) * 7           # weekly-equivalent level at end
    return b, math.exp(b*7), lvl
print("\nLog-linear daily fits (slope/day, weekly ratio, fitted weekly level at anchor):")
for days in (14, 21, 28, 35):
    for name, dmap in (("cases", dc), ("deaths", dd)):
        b, wr, lvl = loglin(dmap, A, days)
        print(f"  {days:2d}d {name:6s}: slope={b:+.5f}/d  weekly ratio={wr:.4f}  level={lvl:7.1f}")

# ---- confirmation yield per isolation-day ------------------------------
print("\nConfirmation yield per suspect-in-isolation day (7-day blocks ending Sunday):")
for k in ks[-9:]:
    c, de, iso = weeks[k]
    ndays = sum(1 for j in range(7) if (k - dt.timedelta(days=j)) in dc)
    if not iso: continue
    mi = sum(iso)/len(iso)
    print(f"  w/e {k}: new_cases {c:6.1f}  mean_iso {mi:7.1f}  yield {c/mi:.4f}  ({ndays}/7 days)")

# ---- recovered / active / outcomes ------------------------------------
print("\nOutcome accounting at anchor:")
print(f"  confirmed cases {anchor['cases']}, deaths {anchor['deaths']}, recovered {anchor['rec']}")
print(f"  resolved = {anchor['deaths']+anchor['rec']}, unresolved(confirmed) = {anchor['cases']-anchor['deaths']-anchor['rec']}")
print(f"  naive CFR = {anchor['deaths']/anchor['cases']:.4f}")
print(f"  resolved CFR = {anchor['deaths']/(anchor['deaths']+anchor['rec']):.4f}")
# rolling resolved CFR last 4 weeks
for wkn in (4, 8, 12):
    d0 = A - dt.timedelta(days=7*wkn)
    r0 = [r for r in rows if r["date"] <= d0 and r["deaths"] is not None][-1]
    dD = anchor["deaths"] - r0["deaths"]; dR = anchor["rec"] - r0["rec"]
    print(f"  last {wkn:2d}w: ΔD={dD} ΔR={dR}  incident resolved CFR={dD/(dD+dR):.4f}")

# ---- Uganda -----------------------------------------------------------
UG = ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv"
with open(UG) as f:
    ug = list(csv.DictReader(f))
nz = [r for r in ug if int(r["new_confirmed_cases"]) > 0]
print(f"\nUganda: last row {ug[-1]['date']} cum={ug[-1]['cumulative_confirmed_cases']}, "
      f"{len(nz)} report-days with >=1 new case, last {nz[-1]['date']}")

# ---- horizon frame -----------------------------------------------------
def sundays_after(d, n):
    out = []
    x = d + dt.timedelta(days=1)
    while len(out) < n:
        if x.weekday() == 6:
            out.append(x)
        x += dt.timedelta(days=1)
    return out
H = sundays_after(FORECAST_DATE, 4)
cwe = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday()+1) % 7)
print(f"\nFRAME: forecast_date={FORECAST_DATE} ({FORECAST_DATE.strftime('%a')})  anchor={A} ({A.strftime('%a')})")
print(f"  horizons: " + ", ".join(f"+{i+1} {h} ({(h-A).days}d)" for i, h in enumerate(H)))
print(f"  current_week_ending={cwe} ({cwe.strftime('%a')})  "
      f"cohort week = {cwe-dt.timedelta(days=6)} .. {cwe}")
print(f"  +1 block = {A+dt.timedelta(days=1)} .. {H[0]}  ({(H[0]-A).days} days)")
# DOW exposure of each block
for i, h in enumerate(H):
    lo = (A + dt.timedelta(days=1)) if i == 0 else (H[i-1] + dt.timedelta(days=1))
    days = [lo + dt.timedelta(days=j) for j in range((h-lo).days + 1)]
    expc = sum(DOW_cases[d.weekday()] for d in days)
    expd = sum(DOW_deaths[d.weekday()] for d in days)
    print(f"  block +{i+1}: {lo}..{h} n={len(days)}  DOW-exposure cases={expc:.4f} deaths={expd:.4f}")
