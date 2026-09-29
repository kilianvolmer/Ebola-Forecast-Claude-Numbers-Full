#!/usr/bin/env python3
"""
Diagnostics for the 2026-09-29 DRC numbers forecast (2026 Bundibugyo EVD outbreak).

Reads ONLY the in-repo national series
    data/processed/DRC_numerical_data_daily.csv
and prints the evidence tables that the reasoning document cites.

No web input, no operational biological/clinical content: this is a
population-level reported-count time-series screen only.
"""
import csv
import math
import os
from datetime import date, timedelta

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
SERIES = os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")

ANCHOR_DATE = date(2026, 9, 26)
FORECAST_DATE = date(2026, 9, 29)
CUTOFF = date(2026, 9, 29)

# The single bulk-reclassification ("dump") step identified in prior rounds and
# re-verified below; excluded from growth/ratio estimation, kept in the anchor.
DUMP_DATE = date(2026, 7, 22)


def d(s):
    y, m, dd = s.split("-")
    return date(int(y), int(m), int(dd))


def load():
    rows = []
    with open(SERIES) as f:
        for r in csv.DictReader(f):
            dt = d(r["date"])
            if dt > CUTOFF:
                continue

            def g(k):
                v = r[k].strip()
                return int(v) if v else None

            rows.append(
                dict(
                    date=dt,
                    cases=g("national_cumulative_confirmed_cases"),
                    deaths=g("national_cumulative_confirmed_deaths"),
                    rec=g("national_cumulative_recovered_cases"),
                    susp=g("national_cumulative_suspected_cases"),
                    iso=g("national_suspected_cases_in_isolation"),
                    inv=g("national_suspected_cases_under_investigation"),
                )
            )
    rows.sort(key=lambda x: x["date"])
    return rows


def series(rows, key):
    return [(r["date"], r[key]) for r in rows if r[key] is not None]


def val_on(s, dt):
    """Exact observed value on dt, else None."""
    for t, v in s:
        if t == dt:
            return v
    return None


def main():
    rows = load()
    cs = series(rows, "cases")
    ds = series(rows, "deaths")
    rs = series(rows, "rec")
    iso = series(rows, "iso")

    print("=" * 78)
    print("A. LEDGER INTEGRITY")
    print("=" * 78)
    print(f"rows (<= cutoff {CUTOFF}): {len(rows)}   first {rows[0]['date']}  last {rows[-1]['date']}")
    for nm, s in (("cases", cs), ("deaths", ds), ("recovered", rs)):
        viol = sum(1 for i in range(1, len(s)) if s[i][1] < s[i - 1][1])
        print(f"  {nm:10s} n={len(s):3d}  head {s[-1][0]} = {s[-1][1]:6d}   monotonicity violations: {viol}")
    # deaths > cases / recovered > cases
    cmap = dict(cs)
    bad_d = [t for t, v in ds if t in cmap and v > cmap[t]]
    bad_r = [t for t, v in rs if t in cmap and v > cmap[t]]
    print(f"  rows with deaths>cases: {len(bad_d)};  recovered>cases: {len(bad_r)}")

    # gaps in the last 60 days
    print("\n  Missing-day screen, last 60 days before anchor:")
    cd = {t for t, _ in cs}
    dd = {t for t, _ in ds}
    miss_c, miss_d = [], []
    t = ANCHOR_DATE - timedelta(days=59)
    while t <= ANCHOR_DATE:
        if t not in cd:
            miss_c.append(t)
        if t not in dd:
            miss_d.append(t)
        t += timedelta(days=1)
    print(f"    cases  missing: {[str(x) for x in miss_c] or 'none'}")
    print(f"    deaths missing: {[str(x) for x in miss_d] or 'none'}")

    print("\n" + "=" * 78)
    print("B. ANCHOR")
    print("=" * 78)
    print(f"  anchor_date = {ANCHOR_DATE} ({ANCHOR_DATE.strftime('%A')})")
    print(f"  cases  = {val_on(cs, ANCHOR_DATE)}")
    print(f"  deaths = {val_on(ds, ANCHOR_DATE)}")
    print(f"  naive cumulative CFR = {val_on(ds, ANCHOR_DATE)/val_on(cs, ANCHOR_DATE):.4f}")

    print("\n" + "=" * 78)
    print("C. EXACT 7-DAY WINDOWS ON THE ANCHOR (SATURDAY) GRID")
    print("=" * 78)
    print("   window                       cases  deaths   D/C")
    wk_c, wk_d, wk_end = [], [], []
    for k in range(11, 0, -1):
        t1 = ANCHOR_DATE - timedelta(days=7 * (k - 1))
        t0 = t1 - timedelta(days=7)
        c1, c0 = val_on(cs, t1), val_on(cs, t0)
        d1, d0 = val_on(ds, t1), val_on(ds, t0)
        if None in (c1, c0):
            print(f"   {t0} -> {t1}   (cases endpoint missing)")
            continue
        dc = (d1 - d0) if None not in (d1, d0) else None
        wk_c.append(c1 - c0)
        wk_end.append(t1)
        wk_d.append(dc)
        rat = f"{dc/(c1-c0):.3f}" if dc is not None else "  n/a"
        print(f"   {t0} -> {t1}   {c1-c0:5d}   {('%5d' % dc) if dc is not None else '  n/a'}   {rat}")

    print("\n" + "=" * 78)
    print("D. DAILY INCREMENTS, LAST 35 DAYS")
    print("=" * 78)
    prev = None
    for t, v in cs:
        if t < ANCHOR_DATE - timedelta(days=35):
            prev = (t, v)
            continue
        if prev is not None:
            nd = (t - prev[0]).days
            dv = val_on(ds, t)
            dp = val_on(ds, prev[0])
            dstr = f"{dv-dp:4d}" if None not in (dv, dp) else "   ."
            print(f"   {t} {t.strftime('%a')}  +{v-prev[1]:4d} cases ({nd}d)   +{dstr} deaths   cum {v}")
        prev = (t, v)

    print("\n" + "=" * 78)
    print("E. LOG-LINEAR WEEKLY-TOTAL REGRESSIONS (Saturday grid)")
    print("=" * 78)

    def logreg(y):
        n = len(y)
        xs = list(range(n))
        ly = [math.log(v) for v in y]
        mx = sum(xs) / n
        my = sum(ly) / n
        sxx = sum((x - mx) ** 2 for x in xs)
        sxy = sum((x - mx) * (l - my) for x, l in zip(xs, ly))
        b = sxy / sxx
        a = my - b * mx
        resid = [l - (a + b * x) for x, l in zip(xs, ly)]
        if n > 2:
            s2 = sum(r * r for r in resid) / (n - 2)
            se = math.sqrt(s2 / sxx)
            rsd = math.sqrt(s2)
        else:
            se = float("nan")
            rsd = float("nan")
        return b, se, (b / se if se == se and se > 0 else float("nan")), rsd, a

    for nm, arr in (("cases", wk_c), ("deaths", [x for x in wk_d if x is not None])):
        for n in (4, 5, 6, 7, 8):
            if len(arr) >= n:
                sub = arr[-n:]
                b, se, t_, rsd, a = logreg(sub)
                print(
                    f"   {nm:6s} last {n} weekly totals {sub}  slope {b:+.5f}/wk  se {se:.5f}  t {t_:+.2f}  resid-logsd {rsd:.4f}"
                )
        print()

    print("=" * 78)
    print("F. QUASI-POISSON LOG-LINEAR DAILY GROWTH FITS (interval-censored)")
    print("=" * 78)

    def fit(s, wins):
        """Interval-censored quasi-Poisson log-linear fit of daily increments.
        Time is measured in days relative to the anchor (t=0 at anchor)."""
        out = []
        for W in wins:
            obs = []  # (list_of_day_offsets, increment)
            prev = None
            for t, v in s:
                if prev is not None and t > ANCHOR_DATE - timedelta(days=W) and t <= ANCHOR_DATE:
                    span = (t - prev[0]).days
                    if span <= 0:
                        prev = (t, v)
                        continue
                    offs = [(prev[0] - ANCHOR_DATE).days + j for j in range(1, span + 1)]
                    inc = v - prev[1]
                    # exclude the single bulk-reclassification step
                    if not (prev[0] < DUMP_DATE <= t):
                        obs.append((offs, inc))
                prev = (t, v)
            if len(obs) < 4:
                continue
            a, r = math.log(max(1e-6, sum(o[1] for o in obs) / sum(len(o[0]) for o in obs))), 0.0
            for _ in range(200):
                g = [0.0, 0.0]
                H = [[0.0, 0.0], [0.0, 0.0]]
                for offs, y in obs:
                    mu = sum(math.exp(a + r * k) for k in offs)
                    dmu_a = mu
                    dmu_r = sum(k * math.exp(a + r * k) for k in offs)
                    g[0] += y * (dmu_a / mu) - dmu_a
                    g[1] += y * (dmu_r / mu) - dmu_r
                    H[0][0] += -dmu_a
                    H[0][1] += -dmu_r
                    H[1][0] += -dmu_r
                    H[1][1] += -sum(k * k * math.exp(a + r * k) for k in offs)
                det = H[0][0] * H[1][1] - H[0][1] * H[1][0]
                if abs(det) < 1e-14:
                    break
                da = -(H[1][1] * g[0] - H[0][1] * g[1]) / det
                dr = -(-H[1][0] * g[0] + H[0][0] * g[1]) / det
                a += da
                r += dr
                if abs(da) < 1e-11 and abs(dr) < 1e-11:
                    break
            # Pearson dispersion and observed-information SE
            chi2 = 0.0
            for offs, y in obs:
                mu = sum(math.exp(a + r * k) for k in offs)
                chi2 += (y - mu) ** 2 / mu
            phi = chi2 / max(1, len(obs) - 2)
            I = [[0.0, 0.0], [0.0, 0.0]]
            for offs, y in obs:
                I[0][0] += sum(math.exp(a + r * k) for k in offs)
                I[0][1] += sum(k * math.exp(a + r * k) for k in offs)
                I[1][1] += sum(k * k * math.exp(a + r * k) for k in offs)
            I[1][0] = I[0][1]
            det = I[0][0] * I[1][1] - I[0][1] * I[1][0]
            var_r = I[0][0] / det * phi
            se = math.sqrt(max(var_r, 0.0))
            out.append((W, len(obs), math.exp(a), r, se, r / se if se > 0 else float("nan"), phi))
        return out

    for nm, s in (("CASES", cs), ("DEATHS", ds)):
        print(f"\n  {nm}   window nobs  mu(anchor)     r/day     se(r)       t     phi   wk-mult")
        for W, n, mu, r, se, t_, phi in fit(s, [14, 17, 21, 24, 28, 35, 42, 49, 56]):
            print(
                f"         {W:6d} {n:4d}  {mu:9.2f}  {r:+9.5f} {se:8.5f} {t_:+7.2f} {phi:7.2f}   {math.exp(7*r):.3f}"
            )

    print("\n" + "=" * 78)
    print("G. DAY-OF-WEEK MULTIPLIERS (last 42 single-day steps, dump excluded)")
    print("=" * 78)
    steps = []
    prev = None
    for t, v in cs:
        if prev is not None and (t - prev[0]).days == 1 and t > ANCHOR_DATE - timedelta(days=42) and t <= ANCHOR_DATE:
            if t != DUMP_DATE:
                steps.append((t, v - prev[1]))
        prev = (t, v)
    gm = sum(s for _, s in steps) / len(steps)
    print(f"   n steps = {len(steps)}   grand mean = {gm:.2f}/day")
    raw = {}
    for t, s in steps:
        raw.setdefault(t.weekday(), []).append(s)
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    mult = {}
    for w in range(7):
        vals = raw.get(w, [])
        mult[w] = (sum(vals) / len(vals) / gm) if vals else 1.0
        print(f"   {names[w]}  n={len(vals)}  mean {sum(vals)/len(vals) if vals else 0:6.2f}  mult {mult[w]:.3f}")
    shr = {w: 1.0 + 0.5 * (mult[w] - 1.0) for w in range(7)}
    m = sum(shr.values()) / 7
    shr = {w: shr[w] / m for w in range(7)}
    print("   shrunk 50% toward 1 and renormalised:")
    print("   " + "  ".join(f"{names[w]} {shr[w]:.3f}" for w in range(7)))

    print("\n" + "=" * 78)
    print("H. DEATHS/CASES RATIO BY LAG (matched 7-day windows)")
    print("=" * 78)
    for L in (0, 1, 2, 3, 4, 5, 7, 14):
        rr = []
        for k in range(1, 7):
            t1 = ANCHOR_DATE - timedelta(days=7 * (k - 1))
            t0 = t1 - timedelta(days=7)
            c1, c0 = val_on(cs, t1 - timedelta(days=L)), val_on(cs, t0 - timedelta(days=L))
            d1, d0 = val_on(ds, t1), val_on(ds, t0)
            if None in (c1, c0, d1, d0) or c1 == c0:
                continue
            rr.append((d1 - d0) / (c1 - c0))
        if len(rr) >= 5:
            mu = sum(rr) / len(rr)
            sd = math.sqrt(sum((x - mu) ** 2 for x in rr) / (len(rr) - 1))
            print(f"   L={L:2d}  n={len(rr)}  mean {mu:.4f}  sd {sd:.4f}  cv {sd/mu:.3f}")

    print("\n" + "=" * 78)
    print("I. WEEKLY D/C RATIO TREND (contemporaneous, Saturday grid)")
    print("=" * 78)
    rats = [(t, dd_ / cc) for t, cc, dd_ in zip(wk_end, wk_c, wk_d) if dd_ is not None]
    for t, r in rats:
        print(f"   week ending {t}  ratio {r:.4f}")
    if len(rats) >= 3:
        y = [r for _, r in rats]
        n = len(y)
        xs = list(range(n))
        mx = sum(xs) / n
        my = sum(y) / n
        sxx = sum((x - mx) ** 2 for x in xs)
        b = sum((x - mx) * (v - my) for x, v in zip(xs, y)) / sxx
        a = my - b * mx
        res = [v - (a + b * x) for x, v in zip(xs, y)]
        s2 = sum(r * r for r in res) / (n - 2)
        se = math.sqrt(s2 / sxx)
        print(f"   linear slope {b:+.5f}/wk  se {se:.5f}  t {b/se:+.2f}  resid-sd {math.sqrt(s2):.4f}")
        print(f"   fitted at last window = {a+b*(n-1):.4f}   relative slope {b/(a+b*(n-1))*100:+.2f}%/wk")

    print("\n" + "=" * 78)
    print("J. WEEKLY OVERDISPERSION ABOUT THE 42-DAY FITTED TREND")
    print("=" * 78)
    f42 = [x for x in fit(cs, [42]) if x[0] == 42]
    if f42:
        _, _, mu0, r0, _, _, _ = f42[0]
        ratios = []
        for k in range(6, 0, -1):
            t1 = ANCHOR_DATE - timedelta(days=7 * (k - 1))
            t0 = t1 - timedelta(days=7)
            c1, c0 = val_on(cs, t1), val_on(cs, t0)
            if None in (c1, c0):
                continue
            pred = sum(mu0 * math.exp(r0 * ((t0 - ANCHOR_DATE).days + j)) for j in range(1, 8))
            ratios.append((c1 - c0) / pred)
        lr = [math.log(x) for x in ratios]
        m = sum(lr) / len(lr)
        sd = math.sqrt(sum((x - m) ** 2 for x in lr) / (len(lr) - 1))
        print(f"   ratios observed/fitted: {[f'{x:.3f}' for x in ratios]}")
        print(f"   log-sd = {sd:.4f}")
        mu_day = mu0
        # weekly cv for iid daily NB(mu, k): sqrt(1/(7mu) + 1/(7k))
        for kd in (12, 15, 18, 22, 30, 50):
            cv = math.sqrt(1.0 / (7 * mu_day) + 1.0 / (7 * kd))
            print(f"     k_day={kd:3d} -> weekly cv {cv:.4f}")
        # implied k matching sd
        tgt = sd
        inner = tgt**2 - 1.0 / (7 * mu_day)
        print(f"     k_day matching observed log-sd: {1.0/(7*inner) if inner>0 else float('inf'):.1f}")

    print("\n" + "=" * 78)
    print("K. RESOLUTION ACCOUNTING AND ISOLATION STOCK")
    print("=" * 78)
    print("   date        cases deaths  rec  unresolved  isolation")
    for r in rows[-30:]:
        if r["cases"] is None:
            continue
        unres = (
            r["cases"] - r["deaths"] - r["rec"] if None not in (r["deaths"], r["rec"]) else None
        )
        print(
            f"   {r['date']}  {r['cases']:6d} {r['deaths'] if r['deaths'] is not None else '   .':>6} "
            f"{r['rec'] if r['rec'] is not None else '   .':>5} {unres if unres is not None else '   .':>11} "
            f"{r['iso'] if r['iso'] is not None else '   .':>10}"
        )
    print("\n   suspected-column staleness:")
    su = series(rows, "susp")
    iv = series(rows, "inv")
    if su:
        print(f"     national_cumulative_suspected_cases head {su[-1][0]} = {su[-1][1]}  ({(ANCHOR_DATE-su[-1][0]).days} d stale)")
    if iv:
        print(f"     national_suspected_cases_under_investigation head {iv[-1][0]} = {iv[-1][1]}  ({(ANCHOR_DATE-iv[-1][0]).days} d stale)")
    if iso:
        print(f"     national_suspected_cases_in_isolation head {iso[-1][0]} = {iso[-1][1]}  ({(ANCHOR_DATE-iso[-1][0]).days} d stale)")

    print("\n" + "=" * 78)
    print("L. OUTLIER / BACKLOG-DUMP SCAN (whole record)")
    print("=" * 78)
    daily = []
    prev = None
    for t, v in cs:
        if prev is not None:
            span = (t - prev[0]).days
            daily.append((t, (v - prev[1]) / span, v - prev[1], span))
        prev = (t, v)
    flags = 0
    for i, (t, rate, inc, span) in enumerate(daily):
        loc = [daily[j][1] for j in range(max(0, i - 4), min(len(daily), i + 5)) if j != i]
        loc.sort()
        med = loc[len(loc) // 2]
        if rate > 3 * med and inc - med * span > 100:
            flags += 1
            print(f"   FLAG {t}: +{inc} over {span}d (rate {rate:.1f} vs local median {med:.1f})")
    print(f"   total flags: {flags};  dump-free days since {DUMP_DATE}: {(ANCHOR_DATE-DUMP_DATE).days}")

    print("\n" + "=" * 78)
    print("M. BACK-TEST OF PRIOR ROUNDS (DRC cumulative rows, increment basis)")
    print("=" * 78)
    fdir = os.path.join(REPO, "forecasts/numbers")
    cum_c = dict(cs)
    cum_d = dict(ds)
    for fn in sorted(os.listdir(fdir)):
        if not fn.endswith(".csv"):
            continue
        with open(os.path.join(fdir, fn)) as f:
            for row in csv.DictReader(f):
                if row.get("country") != "DRC" or row.get("type") != "cumulative":
                    continue
                hd = d(row["horizon_date"])
                ad = d(row["anchor_date"])
                obs = cum_c.get(hd) if row["metric"] == "cases" else cum_d.get(hd)
                anc = cum_c.get(ad) if row["metric"] == "cases" else cum_d.get(ad)
                if obs is None or anc is None:
                    continue
                med = int(row["median"])
                pi = med - anc
                oi = obs - anc
                lo90, hi90 = int(row["lo90"]), int(row["hi90"])
                lo50, hi50 = int(row["lo50"]), int(row["hi50"])
                print(
                    f"   {fn[:10]} {row['metric']:6s} {row['horizon']} {hd}  pred_inc {pi:5d}  obs_inc {oi:5d}  "
                    f"err {100*(pi-oi)/max(1,oi):+7.1f}%  in50 {lo50<=obs<=hi50}  in90 {lo90<=obs<=hi90}"
                )

    print("\n   PARTIAL score of the 2026-09-22 round (+1 = 2026-09-27, ledger head 2026-09-26):")
    a_c, a_d = 7614, 3676
    obs_c = val_on(cs, date(2026, 9, 26)) - a_c
    obs_d = val_on(ds, date(2026, 9, 26)) - a_d
    # DOW-weighted pro-rata over 8 of the 9 window days
    w = {0: 0.981, 1: 1.000, 2: 1.039, 3: 0.969, 4: 1.046, 5: 1.022, 6: 0.944}
    tot = sum(w[(date(2026, 9, 18) + timedelta(days=j)).weekday()] for j in range(1, 10))
    got = sum(w[(date(2026, 9, 18) + timedelta(days=j)).weekday()] for j in range(1, 9))
    print(f"     DOW weight realised/total = {got:.3f}/{tot:.3f} = {got/tot:.4f}")
    print(f"     cases : median 639 -> pro-rata {639*got/tot:.1f}   realised {obs_c}   {100*(obs_c-639*got/tot)/(639*got/tot):+.1f}%")
    print(f"     deaths: median 301 -> pro-rata {301*got/tot:.1f}   realised {obs_d}   {100*(obs_d-301*got/tot)/(301*got/tot):+.1f}%")


if __name__ == "__main__":
    main()
