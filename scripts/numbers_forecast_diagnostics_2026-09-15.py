#!/usr/bin/env python3
"""Diagnostics for the 2026-09-15 four-week-ahead count forecast.

Reads ONLY in-repo processed data:
  data/processed/DRC_numerical_data_daily.csv
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
  data/processed/DRC_numerical_data_daily_metadata.json
"""
import csv, json, math, datetime as dt, os, statistics as st

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
D = lambda s: dt.date.fromisoformat(s)
ANCHOR = D("2026-09-12")

def load_drc():
    rows = []
    with open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")) as f:
        for r in csv.DictReader(f):
            if not r.get("date"):
                continue
            def g(k):
                v = (r.get(k) or "").strip()
                return int(v) if v else None
            rows.append(dict(date=D(r["date"]),
                             C=g("national_cumulative_confirmed_cases"),
                             Dth=g("national_cumulative_confirmed_deaths"),
                             R=g("national_cumulative_recovered_cases"),
                             SUS=g("national_cumulative_suspected_cases"),
                             ISO=g("national_suspected_cases_in_isolation"),
                             UI=g("national_suspected_cases_under_investigation")))
    rows.sort(key=lambda x: x["date"])
    return rows

rows = load_drc()
print("DRC rows:", len(rows), "range", rows[0]["date"], "->", rows[-1]["date"])

# ---- A. integrity: monotonicity, C>=D, C>=R ----
print("\n=== A. integrity ===")
def series(key):
    return [(r["date"], r[key]) for r in rows if r[key] is not None]

for key in ("C", "Dth", "R", "ISO", "UI"):
    s = series(key)
    if not s:
        continue
    viol = [(a[0], a[1], b[0], b[1]) for a, b in zip(s, s[1:]) if b[1] < a[1]]
    mono = "" if key in ("ISO", "UI") else f" monotonicity violations={len(viol)} {viol}"
    print(f"  {key}: n={len(s)} head={s[-1]}{mono}")

bad = [(r["date"], r["C"], r["Dth"]) for r in rows if r["C"] is not None and r["Dth"] is not None and r["Dth"] > r["C"]]
print("  rows with D>C:", bad)
bad = [(r["date"], r["C"], r["R"]) for r in rows if r["C"] is not None and r["R"] is not None and r["R"] > r["C"]]
print("  rows with R>C:", bad)

sC = series("C"); sD = series("Dth"); sR = series("R")
gaps = [(a[0], b[0], (b[0]-a[0]).days) for a, b in zip(sC, sC[1:]) if (b[0]-a[0]).days > 1]
print("  multi-day gaps in the cases ledger (whole record):", gaps)
print("  gaps in the last 45 days:", [g for g in gaps if g[1] >= ANCHOR - dt.timedelta(days=45)])
print("  every calendar day 2026-08-08..anchor present (cases):",
      all((D("2026-08-08") + dt.timedelta(days=k)) in dict(sC)
          for k in range(((ANCHOR - D("2026-08-08")).days) + 1)))
print("  every calendar day 2026-08-08..anchor present (deaths):",
      all((D("2026-08-08") + dt.timedelta(days=k)) in dict(sD)
          for k in range(((ANCHOR - D("2026-08-08")).days) + 1)))

# ---- B. daily increments (per-day rate across gaps) ----
print("\n=== B. last 30 days: cumulative, step, per-day rate ===")
def steps(s):
    out = []
    for (d0, v0), (d1, v1) in zip(s, s[1:]):
        n = (d1 - d0).days
        out.append((d1, n, v1 - v0, (v1 - v0) / n))
    return out
stC = steps(sC); stD = steps(sD)
mapC = {d: (n, inc, rate) for d, n, inc, rate in stC}
mapD = {d: (n, inc, rate) for d, n, inc, rate in stD}
dRm = dict(sR)
for d, v in sC[-30:]:
    n, inc, rate = mapC.get(d, (None, None, None))
    dv = dict(sD).get(d)
    nd, incd, rated = mapD.get(d, (None, None, None))
    print(f"  {d} {d.strftime('%a')}  C={v:6d} dC={str(inc):>5} /{n}d rate={rate if rate is None else round(rate,1):>6}   "
          f"D={str(dv):>5} dD={str(incd):>4} rate={rated if rated is None else round(rated,1):>6}   R={str(dRm.get(d)):>5}")

# ---- C. outlier scan ----
print("\n=== C. outlier scan (step rate > 3x local +/-4d median rate AND excess>100) ===")
for name, stx in (("cases", stC), ("deaths", stD)):
    rates = [r for *_, r in stx]
    flags = []
    for i, (d, n, inc, rate) in enumerate(stx):
        lo, hi = max(0, i - 4), min(len(stx), i + 5)
        loc = sorted(rates[lo:hi])
        med = st.median(loc)
        if med > 0 and rate > 3 * med and (rate - med) * n > 100:
            flags.append((d, n, inc, round(rate, 1), round(med, 1)))
    print(f"  {name}: {flags}")
DUMP = D("2026-07-22")
print(f"  dump-free days since {DUMP}: {(ANCHOR-DUMP).days}   record length: {(sC[-1][0]-sC[0][0]).days} days")

# ---- D. Sunday-ending weekly totals ----
print("\n=== D. Sunday-ending weekly increments (interpolated where a Sunday is missing) ===")
def interp(s, target):
    if target <= s[0][0] or target > s[-1][0]:
        if target == s[0][0]:
            return float(s[0][1])
        return None
    for (d0, v0), (d1, v1) in zip(s, s[1:]):
        if d0 <= target <= d1:
            if d1 == d0:
                return float(v0)
            return v0 + (v1 - v0) * ((target - d0).days / (d1 - d0).days)
    return None

sundays = []
d = D("2026-05-17")
while d <= rows[-1]["date"]:
    sundays.append(d)
    d += dt.timedelta(days=7)
print("  wk_end      C_interp  wk_new_C   D_interp  wk_new_D   CFR_wk(D/C)")
prevC = prevD = None
for s in sundays:
    c = interp(sC, s); dd = interp(sD, s)
    nc = None if (c is None or prevC is None) else c - prevC
    nd = None if (dd is None or prevD is None) else dd - prevD
    cf = None if (not nc or nd is None) else nd / nc
    print(f"  {s}  {('%8.1f'%c) if c else '      NA':>8}  {('%8.1f'%nc) if nc is not None else '      NA':>8}   "
          f"{('%8.1f'%dd) if dd else '      NA':>8}  {('%8.1f'%nd) if nd is not None else '      NA':>8}   {('%.3f'%cf) if cf else 'NA'}")
    prevC, prevD = c, dd

# ---- E. exact 7-day windows ending at the anchor ----
print("\n=== E. exact 7-day windows anchored on %s (observed cumulatives only) ===" % ANCHOR)
dC = dict(sC); dD = dict(sD)
wkC, wkD = [], []
for k in range(8, -1, -1):
    e = ANCHOR - dt.timedelta(days=7 * k)
    s0 = e - dt.timedelta(days=7)
    if e in dC and s0 in dC:
        nc = dC[e] - dC[s0]
        nd = (dD[e] - dD[s0]) if (e in dD and s0 in dD) else None
        wkC.append((e, nc)); wkD.append((e, nd))
        print(f"  {s0} -> {e}: cases +{nc:5d}   deaths +{nd if nd is not None else 'NA'}   "
              f"ratio D/C={(nd/nc):.3f}" if nd else f"  {s0} -> {e}: cases +{nc:5d}")

# log-linear regression on the weekly totals (last 6, i.e. from 2026-08-01)
def loglin(pairs):
    n = len(pairs)
    xs = list(range(n)); ys = [math.log(v) for _, v in pairs]
    mx, my = sum(xs)/n, sum(ys)/n
    sxx = sum((x-mx)**2 for x in xs)
    b = sum((x-mx)*(y-my) for x, y in zip(xs, ys))/sxx
    a = my - b*mx
    res = [y - (a + b*x) for x, y in zip(xs, ys)]
    sd = math.sqrt(sum(r*r for r in res)/max(1, n-2))
    se = sd/math.sqrt(sxx)
    return b, se, sd, n

for lab, ser in (("cases", wkC[-6:]), ("deaths", wkD[-6:])):
    b, se, sd, n = loglin(ser)
    print(f"  log-linear slope on the last {n} weekly {lab} totals: {b:+.5f}/week "
          f"(= {b/7:+.5f}/day), se {se:.5f}, t={b/se:+.2f}, resid sd {sd:.4f}")
for lab, ser in (("cases", wkC[-5:]), ("deaths", wkD[-5:])):
    b, se, sd, n = loglin(ser)
    print(f"  log-linear slope on the last {n} weekly {lab} totals: {b:+.5f}/week "
          f"(= {b/7:+.5f}/day), se {se:.5f}, t={b/se:+.2f}")

# weekly D/C ratio trend
print("\n=== F. weekly contemporaneous D/C ratio trend ===")
rat = [(e, nd/nc) for (e, nc), (_, nd) in zip(wkC, wkD) if nd is not None and nc]
for e, r in rat:
    print(f"  week ending {e}: D/C = {r:.4f}")
for k in (5, 6):
    sub = rat[-k:]
    n = len(sub); xs = list(range(n)); ys = [v for _, v in sub]
    mx, my = sum(xs)/n, sum(ys)/n
    sxx = sum((x-mx)**2 for x in xs)
    b = sum((x-mx)*(y-my) for x, y in zip(xs, ys))/sxx
    a = my - b*mx
    res = [y - (a+b*x) for x, y in zip(xs, ys)]
    sd = math.sqrt(sum(r*r for r in res)/max(1, n-2)); se = sd/math.sqrt(sxx)
    print(f"  linear slope on the last {n} ratios: {b:+.5f}/week, resid sd {sd:.4f}, se {se:.4f}, t={b/se:+.2f}")

# ---- G. deaths lag scan ----
print("\n=== G. deaths-vs-cases lag scan (weekly deaths / weekly cases lagged L days) ===")
for L in (0, 3, 5, 7, 10, 14):
    rr = []
    for k in range(0, 6):
        e = ANCHOR - dt.timedelta(days=7*k); s0 = e - dt.timedelta(days=7)
        eL = e - dt.timedelta(days=L); s0L = s0 - dt.timedelta(days=L)
        if e in dD and s0 in dD and eL in dC and s0L in dC:
            nd = dD[e]-dD[s0]; nc = dC[eL]-dC[s0L]
            if nc:
                rr.append(nd/nc)
    if len(rr) >= 3:
        print(f"   L={L:>2}: mean={st.mean(rr):.4f} sd={st.pstdev(rr):.4f} "
              f"cv={st.pstdev(rr)/st.mean(rr):.3f} n={len(rr)} {[round(x,3) for x in rr]}")

# ---- H. CFR / resolution accounting ----
print("\n=== H. CFR and resolution accounting at the anchor ===")
C = dC[ANCHOR]; Dd = dD[ANCHOR]
Rlast = [(d, v) for d, v in sR][-1]
print(f"  cases {C}  deaths {Dd}  naive cumulative CFR = {Dd/C:.4f}")
print(f"  last recovered reading: {Rlast[0]} = {Rlast[1]}  ({(ANCHOR-Rlast[0]).days} days stale)")
Rv = Rlast[1]
Cr = dC[Rlast[0]]; Dr = dD[Rlast[0]]
print(f"  at {Rlast[0]}: C={Cr} D={Dr} R={Rv}  resolved CFR D/(D+R) = {Dr/(Dr+Rv):.4f}  unresolved C-D-R = {Cr-Dr-Rv}")
print("  unresolved pool by week:")
for k in range(7, -1, -1):
    e = ANCHOR - dt.timedelta(days=7*k)
    if e in dC and e in dD and e in dict(sR):
        print(f"    {e}: C={dC[e]} D={dD[e]} R={dict(sR)[e]} unresolved={dC[e]-dD[e]-dict(sR)[e]}")
print("  weekly recovered increments:")
dRd = dict(sR)
for k in range(7, -1, -1):
    e = ANCHOR - dt.timedelta(days=7*k); s0 = e - dt.timedelta(days=7)
    if e in dRd and s0 in dRd:
        print(f"    {s0}->{e}: R +{dRd[e]-dRd[s0]}   D +{dD[e]-dD[s0]}   C +{dC[e]-dC[s0]}"
              f"   resolutions {dRd[e]-dRd[s0]+dD[e]-dD[s0]}")
for L in (5, 7, 10, 14):
    dl = ANCHOR - dt.timedelta(days=L)
    if dl in dC:
        print(f"  lagged cumulative CFR D_t / C_(t-{L}) = {Dd}/{dC[dl]} = {Dd/dC[dl]:.4f}")
print("  cumulative CFR trajectory (weekly):")
for k in range(7, -1, -1):
    e = ANCHOR - dt.timedelta(days=7*k)
    if e in dC and e in dD:
        print(f"    {e}: {dD[e]/dC[e]:.4f}")

# ---- I. suspected-case columns ----
print("\n=== I. suspected-case / isolation columns (upside evidence) ===")
sISO = series("ISO"); sUI = series("UI"); sSUS = series("SUS")
print(f"  isolation: n={len(sISO)} head={sISO[-1]} ({(ANCHOR-sISO[-1][0]).days} days stale); last 14 readings:")
print("   ", [(str(d), v) for d, v in sISO[-14:]])
print(f"  under investigation: n={len(sUI)} head={sUI[-1]} ({(ANCHOR-sUI[-1][0]).days} days stale)")
print(f"  cumulative suspected: n={len(sSUS)} head={sSUS[-1]} ({(ANCHOR-sSUS[-1][0]).days} days stale)")

# ---- J. Uganda ----
print("\n=== J. Uganda ===")
UG = os.path.join(ROOT, "data/processed/uganda")
ug = list(csv.DictReader(open(os.path.join(UG, "numerical_data_uganda_cases.csv"))))
snap = list(csv.DictReader(open(os.path.join(UG, "numerical_data_uganda_numerical_values.csv"))))
meta = json.load(open(os.path.join(UG, "numerical_data_uganda_metadata.json")))
print(f"  case series {ug[0]['date']} -> {ug[-1]['date']} ({len(ug)} rows); cumulative {ug[-1]['cumulative_confirmed_cases']}")
last_case = max(r["date"] for r in ug if int(r["new_confirmed_cases"]) > 0)
zero_run = sum(1 for r in ug if r["date"] > last_case)
print(f"  last new confirmed case: {last_case};  trailing zero rows: {zero_run}")
print(f"  days since last case at forecast_date 2026-09-15: {(D('2026-09-15')-D(last_case)).days}; at +4 (2026-10-11): {(D('2026-10-11')-D(last_case)).days}")
print(f"  42-day WHO clock from last case expires {D(last_case)+dt.timedelta(days=42)}")
print("  snapshot rows:", [(r["date"], r["cumulative_confirmed_cases"], r["cumulative_deaths"],
                            r["current_admissions"], r["active_contacts_under_follow_up"],
                            r["total_persons_tested"]) for r in snap])
print("  metadata:", {k: meta[k] for k in ("dashboard_as_of_date", "dashboard_updated_relative",
                                           "case_series_end", "latest_cumulative_confirmed_cases",
                                           "latest_total_persons_tested")})
print("  imported/local:", snap[-1]["imported_cases"], "/", snap[-1]["local_cases"])

# md5 of the Uganda case CSV (staleness check across syncs)
import hashlib
h = hashlib.md5(open(os.path.join(UG, "numerical_data_uganda_cases.csv"), "rb").read()).hexdigest()
print("  md5(numerical_data_uganda_cases.csv) =", h)

# DRC cumulative at the Uganda-relevant dates (exposure accounting)
print("\n  DRC cumulative confirmed at the Uganda phase boundaries:")
for t in (D("2026-05-14"), D(last_case), D(ug[-1]["date"]), ANCHOR):
    v = dC.get(t) or interp(sC, t)
    print(f"    {t}: {v}")
