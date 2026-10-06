#!/usr/bin/env python3
"""
Diagnostics for the DRC reported-confirmed CASE/DEATH numbers forecast,
forecast_date 2026-10-06 (2026 Bundibugyo ebolavirus outbreak).

Population-level reported-count diagnostics only. Sole source of
current-outbreak figures: data/processed/DRC_numerical_data_daily.csv.

Prints:
  A  anchor + horizon frame
  B  Sunday-ending weekly confirmed increments (cases, deaths, ratio)
  C  trailing daily increments
  D  interval-censored quasi-Poisson log-linear growth fits (several windows)
  E  log-linear regression on weekly totals (several windows)
  F  dispersion of weekly totals about the fitted exponential
  G  deaths/cases ratio by lag
  H  outlier / backlog-dump scan
  I  reporting-gap census
  J  evaluation of the 2026-09-29 round against what has since been reported
"""
import csv, math, os
from datetime import date, timedelta

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
SERIES = os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")
CUTOFF = date(2026, 10, 6)
FORECAST_DATE = date(2026, 10, 6)
COUNTRY = "DRC"
DUMP_DATE = date(2026, 7, 22)   # single bulk-reclassification step in the record


def d(s):
    y, m, dd = s.split("-")
    return date(int(y), int(m), int(dd))


def load():
    cases, deaths = {}, {}
    with open(SERIES) as f:
        for r in csv.DictReader(f):
            if r["nom"].strip() != COUNTRY:
                continue
            t = d(r["date"])
            if t > CUTOFF:
                continue
            c = r["national_cumulative_confirmed_cases"].strip()
            k = r["national_cumulative_confirmed_deaths"].strip()
            if c:
                cases[t] = int(c)
            if k:
                deaths[t] = int(k)
    return cases, deaths


cases, deaths = load()
anchor_date = max(set(cases) | set(deaths))
anchor_c = cases[max(t for t in cases if t <= anchor_date)]
anchor_d = deaths[max(t for t in deaths if t <= anchor_date)]


def next_sundays(fd, n=4):
    out, t = [], fd + timedelta(days=1)
    while len(out) < n:
        if t.weekday() == 6:
            out.append(t); t += timedelta(days=7)
        else:
            t += timedelta(days=1)
    return out


SUN = next_sundays(FORECAST_DATE)

print("=" * 78)
print("A. FRAME")
print("=" * 78)
print(f"series rows (DRC, <= cutoff): cases {len(cases)}, deaths {len(deaths)}")
print(f"series span: {min(cases)} .. {max(cases)}")
print(f"anchor_date = {anchor_date}   cases = {anchor_c}   deaths = {anchor_d}")
print(f"cumulative reported CFR at anchor = {anchor_d/anchor_c:.4f}")
for i, s in enumerate(SUN, 1):
    print(f"  +{i}  {s}  days_from_anchor={(s-anchor_date).days}  "
          f"new-window={'bridge ' + str((s-anchor_date).days) + 'd' if i==1 else '7d'}")

print()
print("=" * 78)
print("B. SUNDAY-ENDING WEEKLY CONFIRMED INCREMENTS")
print("=" * 78)
print(f"{'week ending':>12} {'cases':>7} {'deaths':>7} {'d/c':>7} {'c/day':>7} {'wk ratio c':>11}")
sundays = [t for t in sorted(cases) if t.weekday() == 6]
prev_wk = None
for s in sundays:
    p = s - timedelta(days=7)
    if p in cases and p in deaths and s in deaths:
        nc = cases[s] - cases[p]
        nd = deaths[s] - deaths[p]
        wr = (nc / prev_wk) if prev_wk else float("nan")
        print(f"{str(s):>12} {nc:>7} {nd:>7} {nd/nc:>7.3f} {nc/7:>7.1f} {wr:>11.3f}")
        prev_wk = nc

# partial week from last Sunday to anchor
last_sun = max(s for s in sundays if s <= anchor_date)
if last_sun < anchor_date:
    nd_days = (anchor_date - last_sun).days
    nc = anchor_c - cases[last_sun]
    ndd = anchor_d - deaths[last_sun]
    print(f"partial {nd_days}d to {anchor_date}: cases {nc} ({nc/nd_days:.1f}/d), "
          f"deaths {ndd} ({ndd/nd_days:.1f}/d), d/c {ndd/nc:.3f}")

print()
print("=" * 78)
print("C. TRAILING DAILY INCREMENTS (last 35 reported days)")
print("=" * 78)
ts = sorted(cases)
rows = []
for i in range(1, len(ts)):
    p, t = ts[i - 1], ts[i]
    span = (t - p).days
    dc = cases[t] - cases[p]
    dd = (deaths[t] - deaths[p]) if (t in deaths and p in deaths) else None
    rows.append((t, span, dc, dd))
for t, span, dc, dd in rows[-35:]:
    print(f"{t} span={span} dcases={dc:>4} ({dc/span:>6.1f}/d) "
          f"ddeaths={'' if dd is None else dd:>4} "
          f"({'' if dd is None else f'{dd/span:6.1f}'}/d)")

# trailing means
for W in (7, 10, 14, 21, 28):
    p = anchor_date - timedelta(days=W)
    if p in cases and p in deaths:
        print(f"trailing {W:>2}d: cases {anchor_c-cases[p]:>4} "
              f"({(anchor_c-cases[p])/W:>5.2f}/d)   deaths {anchor_d-deaths[p]:>4} "
              f"({(anchor_d-deaths[p])/W:>5.2f}/d)   d/c {(anchor_d-deaths[p])/(anchor_c-cases[p]):.3f}")

print()
print("=" * 78)
print("D. INTERVAL-CENSORED QUASI-POISSON LOG-LINEAR FITS (daily increments)")
print("=" * 78)


def qp_fit(series, anchor, W, drop_dump=True):
    ts = sorted(series)
    obs, prev = [], None
    for t in ts:
        if t > anchor:
            break
        if prev is not None and t > anchor - timedelta(days=W):
            span = (t - prev).days
            if span > 0 and not (drop_dump and prev < DUMP_DATE <= t):
                offs = [(prev - anchor).days + j for j in range(1, span + 1)]
                obs.append((offs, series[t] - series[prev]))
        prev = t
    if len(obs) < 4:
        return None
    a = math.log(max(1e-6, sum(o[1] for o in obs) / sum(len(o[0]) for o in obs)))
    r = 0.0
    for _ in range(400):
        g = [0.0, 0.0]; H = [[0.0, 0.0], [0.0, 0.0]]
        for offs, y in obs:
            mu = sum(math.exp(a + r * k) for k in offs)
            da = mu
            dr = sum(k * math.exp(a + r * k) for k in offs)
            drr = sum(k * k * math.exp(a + r * k) for k in offs)
            g[0] += y * da / mu - da
            g[1] += y * dr / mu - dr
            H[0][0] += -da; H[0][1] += -dr; H[1][0] += -dr; H[1][1] += -drr
        det = H[0][0] * H[1][1] - H[0][1] * H[1][0]
        if abs(det) < 1e-14:
            break
        da_ = -(H[1][1] * g[0] - H[0][1] * g[1]) / det
        dr_ = -(-H[1][0] * g[0] + H[0][0] * g[1]) / det
        a += da_; r += dr_
        if abs(da_) < 1e-12 and abs(dr_) < 1e-12:
            break
    # dispersion + se(r)
    chi2, n = 0.0, 0
    for offs, y in obs:
        mu = sum(math.exp(a + r * k) for k in offs)
        chi2 += (y - mu) ** 2 / mu
        n += 1
    phi = chi2 / max(1, n - 2)
    det = H[0][0] * H[1][1] - H[0][1] * H[1][0]
    var_r = -H[0][0] / det if abs(det) > 1e-14 else float("nan")
    se_r = math.sqrt(max(0.0, var_r) * max(1.0, phi))
    return math.exp(a), r, n, phi, se_r


print(f"{'W':>4} {'metric':>7} {'mu@anchor/d':>12} {'r/day':>9} {'weekly x':>9} "
      f"{'n':>4} {'phi':>6} {'se(r)':>8} {'t':>7}")
for W in (10, 14, 17, 21, 24, 28, 35, 42, 56):
    for nm, sr in (("cases", cases), ("deaths", deaths)):
        f = qp_fit(sr, anchor_date, W)
        if f:
            mu, r, n, phi, se = f
            print(f"{W:>4} {nm:>7} {mu:>12.2f} {r:>9.5f} {math.exp(7*r):>9.4f} "
                  f"{n:>4} {phi:>6.2f} {se:>8.5f} {r/se if se else 0:>7.2f}")

print()
print("=" * 78)
print("E. LOG-LINEAR REGRESSION ON SUNDAY-ENDING WEEKLY TOTALS")
print("=" * 78)
wk = []
for s in sundays:
    p = s - timedelta(days=7)
    if p in cases and p in deaths and s in deaths:
        wk.append((s, cases[s] - cases[p], deaths[s] - deaths[p]))
for nweeks in (3, 4, 5, 6, 7, 8):
    sub = wk[-nweeks:]
    for idx, nm in ((1, "cases"), (2, "deaths")):
        xs = [(w[0] - sub[-1][0]).days / 7.0 for w in sub]
        ys = [math.log(w[idx]) for w in sub]
        n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
        sxx = sum((x-mx)**2 for x in xs)
        sxy = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
        b = sxy/sxx; a0 = my - b*mx
        resid = [y - (a0 + b*x) for x, y in zip(xs, ys)]
        s2 = sum(r*r for r in resid)/max(1, n-2)
        se_b = math.sqrt(s2/sxx) if n > 2 else float("nan")
        print(f"{nweeks} wk {nm:>7}: weekly factor {math.exp(b):.4f}  "
              f"level@last {math.exp(a0):.1f}  resid logsd {math.sqrt(s2):.4f}  "
              f"se(b) {se_b:.4f}  t {b/se_b if se_b==se_b and se_b>0 else float('nan'):.2f}")

print()
print("=" * 78)
print("F. WEEKLY TOTAL DISPERSION ABOUT FITTED EXPONENTIAL (8 weeks)")
print("=" * 78)
sub = wk[-8:]
for idx, nm in ((1, "cases"), (2, "deaths")):
    xs = [(w[0]-sub[-1][0]).days/7.0 for w in sub]
    ys = [math.log(w[idx]) for w in sub]
    n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
    sxx = sum((x-mx)**2 for x in xs); sxy = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    b = sxy/sxx; a0 = my-b*mx
    resid = [y-(a0+b*x) for x, y in zip(xs, ys)]
    rms = math.sqrt(sum(r*r for r in resid)/n)
    meanv = sum(w[idx] for w in sub)/n
    print(f"{nm:>7}: resid log-sd {rms:.4f}  (pure Poisson at mean {meanv:.0f} "
          f"would be {1/math.sqrt(meanv):.4f})")

print()
print("=" * 78)
print("G. WEEKLY DEATHS/CASES RATIO BY LAG (cv over last 8 weeks)")
print("=" * 78)
for L in range(0, 6):
    vals = []
    for s in sundays[-8:]:
        p = s - timedelta(days=7)
        sd_, pd_ = s - timedelta(days=L), p - timedelta(days=L)
        # deaths over window shifted LATER by L days relative to cases window
        sd_, pd_ = s, p
        cs, cp = s - timedelta(days=L), p - timedelta(days=L)
        if cs in cases and cp in cases and s in deaths and p in deaths:
            nc = cases[cs]-cases[cp]; nd = deaths[s]-deaths[p]
            if nc > 0:
                vals.append(nd/nc)
    if len(vals) >= 4:
        m = sum(vals)/len(vals)
        sd = math.sqrt(sum((v-m)**2 for v in vals)/(len(vals)-1))
        print(f"lag {L}d: n={len(vals)} mean {m:.4f} sd {sd:.4f} cv {sd/m:.4f}  "
              f"vals {[round(v,3) for v in vals]}")

print()
print("=" * 78)
print("H. OUTLIER / BACKLOG-DUMP SCAN (daily increment vs trailing 7d median)")
print("=" * 78)
for i in range(8, len(rows)):
    t, span, dc, dd = rows[i]
    base = sorted(r[2]/r[1] for r in rows[max(0, i-7):i])
    med = base[len(base)//2]
    if med > 0 and dc/span > 2.0*med:
        print(f"  {t} span={span} dcases={dc} ({dc/span:.1f}/d) vs trailing median {med:.1f}/d "
              f"ratio {dc/span/med:.2f}  ddeaths={dd}")

print()
print("=" * 78)
print("I. REPORTING GAPS (span > 1 day), last 90 days of record")
print("=" * 78)
for t, span, dc, dd in rows:
    if span > 1 and t >= anchor_date - timedelta(days=90):
        print(f"  gap ending {t}: {span} days, +{dc} cases")
print(f"  consecutive daily-reporting streak ending {anchor_date}: ", end="")
streak = 0
for t, span, dc, dd in reversed(rows):
    if span == 1:
        streak += 1
    else:
        break
print(f"{streak} days")

print()
print("=" * 78)
print("J. EVALUATION OF THE 2026-09-29 ROUND")
print("=" * 78)
prior_csv = os.path.join(REPO, "forecasts/numbers/2026-09-29_full.csv")
pr = list(csv.DictReader(open(prior_csv)))
pa = d(pr[0]["anchor_date"])
print(f"prior anchor {pa}: cases {cases[pa]}, deaths {deaths[pa]}")
QN = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QP = [0.05,0.10,0.15,0.20,0.25,0.30,0.35,0.40,0.45,0.50,0.55,0.60,0.65,0.70,0.75,0.80,0.85,0.90,0.95]
for r in pr:
    hd = d(r["horizon_date"])
    metric, typ = r["metric"], r["type"]
    sr = cases if metric == "cases" else deaths
    if hd in sr:
        obs = sr[hd] if typ == "cumulative" else None
        if typ == "new":
            prev = pa if r["horizon"] == "+1" else hd - timedelta(days=7)
            obs = sr[hd] - sr[prev]
        med = float(r["median"])
        # PIT bucket
        pit = None
        for nm, q in zip(QN, QP):
            if obs <= float(r[nm]):
                pit = q; break
        print(f"  {metric:>6} {typ:>10} {r['horizon']} {hd}: obs {obs:>6}  median {med:>7.0f}  "
              f"ratio {obs/med:.3f}  approx-quantile {pit}")
    else:
        # partial: how far has the series got
        last = max(t for t in sr if t <= anchor_date)
        if typ == "new":
            prev = pa if r["horizon"] == "+1" else hd - timedelta(days=7)
            if prev in sr and last > prev:
                part = sr[last]-sr[prev]
                full_days = (hd-prev).days; got = (last-prev).days
                print(f"  {metric:>6} {typ:>10} {r['horizon']} {hd}: PARTIAL {got}/{full_days}d "
                      f"obs-so-far {part}  median {r['median']}  "
                      f"pro-rated-median {float(r['median'])*got/full_days:.1f}  "
                      f"ratio {part/(float(r['median'])*got/full_days):.3f}")

# straight comparison: observed vs prior median daily rate
print()
print("  observed 2026-09-26 -> 2026-10-02 (6 d): cases "
      f"{cases[date(2026,10,2)]-cases[date(2026,9,26)]} "
      f"({(cases[date(2026,10,2)]-cases[date(2026,9,26)])/6:.2f}/d), deaths "
      f"{deaths[date(2026,10,2)]-deaths[date(2026,9,26)]} "
      f"({(deaths[date(2026,10,2)]-deaths[date(2026,9,26)])/6:.2f}/d)")
print("  prior +1 median implied rate: cases 395/8 = 49.38/d, deaths 198/8 = 24.75/d")
