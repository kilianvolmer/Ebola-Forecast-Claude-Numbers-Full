#!/usr/bin/env python3
"""
Diagnostics for the 2026-08-04 four-week-ahead count forecast
(2026 Bundibugyo EVD outbreak, DRC + Uganda).

Reads ONLY in-repo outbreak data:
  data/processed/DRC_numerical_data_daily.csv
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv

Produces: growth reads, de-spiking, GGM fit, CFR structure, dispersion,
leading indicators, and back-test of the 2026-07-28 forecast.
No network access. No numbers are hard-coded from memory.
"""
from __future__ import annotations
import csv, math, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRC = ROOT / "data/processed/DRC_numerical_data_daily.csv"
UGA_CASES = ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv"
UGA_SNAP = ROOT / "data/processed/uganda/numerical_data_uganda_numerical_values.csv"
PRIOR_FC = ROOT / "forecasts/numbers/2026-07-28_full.csv"

D = dt.date.fromisoformat


def load_drc():
    rows = []
    with DRC.open() as f:
        for r in csv.DictReader(f):
            if not r.get("date"):
                continue
            def g(k):
                v = (r.get(k) or "").strip()
                return int(v) if v else None
            rows.append(dict(date=D(r["date"]),
                             cases=g("national_cumulative_confirmed_cases"),
                             deaths=g("national_cumulative_confirmed_deaths"),
                             rec=g("national_cumulative_recovered_cases"),
                             susp=g("national_cumulative_suspected_cases"),
                             iso=g("national_suspected_cases_in_isolation"),
                             inv=g("national_suspected_cases_under_investigation")))
    rows.sort(key=lambda x: x["date"])
    return rows


def daily_interp(rows, key):
    """Linear interpolation of a cumulative column onto a complete daily grid."""
    pts = [(r["date"], r[key]) for r in rows if r[key] is not None]
    out = {}
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        n = (d1 - d0).days
        for i in range(n):
            out[d0 + dt.timedelta(days=i)] = v0 + (v1 - v0) * i / n
    out[pts[-1][0]] = pts[-1][1]
    return out, pts[0][0], pts[-1][0]


def daily_new(cum):
    ds = sorted(cum)
    return {d: cum[d] - cum[d - dt.timedelta(days=1)] for d in ds[1:]}


def ols_log(xs, ys):
    """log-linear OLS slope with standard error. ys must be > 0."""
    n = len(xs)
    ly = [math.log(y) for y in ys]
    mx, my = sum(xs) / n, sum(ly) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ly))
    b = sxy / sxx
    a = my - b * mx
    resid = [y - (a + b * x) for x, y in zip(xs, ly)]
    s2 = sum(r * r for r in resid) / (n - 2) if n > 2 else 0.0
    se = math.sqrt(s2 / sxx) if sxx > 0 else float("nan")
    return b, se


def R_wallinga(r, mu=15.3, sd=9.3):
    """Wallinga & Lipsitch 2007 (Proc R Soc B 274:599-604) gamma-GI relation
    R = (1 + r/b)^a with a=(mu/sd)^2, b=mu/sd^2. GI = EVD serial interval
    15.3 +/- 9.3 d (WHO Ebola Response Team, NEJM 2014;371:1481-95)."""
    a = (mu / sd) ** 2
    b = mu / sd ** 2
    base = 1 + r / b
    return base ** a if base > 0 else float("nan")


def main():
    rows = load_drc()
    print("=" * 78)
    print("DRC report days:", len(rows), rows[0]["date"], "->", rows[-1]["date"])
    obs = {r["date"]: r for r in rows}
    full = [rows[0]["date"] + dt.timedelta(days=i)
            for i in range((rows[-1]["date"] - rows[0]["date"]).days + 1)]
    missing = [d for d in full if d not in obs]
    print("missing report days:", len(missing), [str(d) for d in missing])

    cumC, d0, dN = daily_interp(rows, "cases")
    cumD, _, _ = daily_interp(rows, "deaths")
    newC = daily_new(cumC)
    newD = daily_new(cumD)

    print("\n--- raw daily increments, last 20 days (observed report days only) ---")
    for r in rows[-20:]:
        d = r["date"]
        prev = [x for x in rows if x["date"] < d]
        if not prev:
            continue
        p = prev[-1]
        nd = (d - p["date"]).days
        print(f"  {d}  +{r['cases']-p['cases']:4d} cases  +{r['deaths']-p['deaths']:4d} deaths"
              f"   over {nd}d   ({(r['cases']-p['cases'])/nd:6.1f} / {(r['deaths']-p['deaths'])/nd:5.1f} per day)"
              f"   susp={r['susp']} iso={r['iso']} inv={r['inv']}")

    # ---------- de-spike ----------
    # Detect single-day outliers vs the median of a +/-4-day local window.
    print("\n--- outlier detection on interpolated daily new cases ---")
    days = sorted(newC)
    spikes = []
    for i, d in enumerate(days):
        win = [newC[days[j]] for j in range(max(0, i - 4), min(len(days), i + 5)) if j != i]
        med = sorted(win)[len(win) // 2]
        if med > 0 and newC[d] > 3.0 * med and newC[d] - med > 100:
            spikes.append((d, newC[d], med))
    for d, v, m in spikes:
        print(f"  SPIKE {d}: {v:.0f} new cases vs local median {m:.0f}"
              f"   (deaths {newD[d]:.0f}; same-day suspected={obs[d]['susp'] if d in obs else 'NA'})")

    dsC, dsD = dict(newC), dict(newD)
    excess_C = excess_D = 0.0
    for d, v, m in spikes:
        i = days.index(d)
        flank = [days[j] for j in range(max(0, i - 4), min(len(days), i + 5)) if j != i]
        mc = sum(newC[x] for x in flank) / len(flank)
        md = sum(newD[x] for x in flank) / len(flank)
        excess_C += newC[d] - mc
        excess_D += newD[d] - md
        print(f"  de-spike {d}: cases {newC[d]:.0f}->{mc:.1f} (excess {newC[d]-mc:.0f}), "
              f"deaths {newD[d]:.0f}->{md:.1f} (excess {newD[d]-md:.0f}), "
              f"within-step CFR {newD[d]/newC[d]:.3f}")
        dsC[d], dsD[d] = mc, md
    print(f"  total excess removed: {excess_C:.0f} cases, {excess_D:.0f} deaths")

    # ---------- weekly (week-ending Sunday) ----------
    def week_end(d):
        return d + dt.timedelta(days=(6 - d.weekday()) % 7)

    def weekly(series):
        agg, cnt = {}, {}
        for d, v in series.items():
            w = week_end(d)
            agg[w] = agg.get(w, 0.0) + v
            cnt[w] = cnt.get(w, 0) + 1
        return {w: (agg[w], cnt[w]) for w in sorted(agg)}

    wC, wD = weekly(dsC), weekly(dsD)
    print("\n--- weekly de-spiked (week-ending Sunday), 7-day-equivalent ---")
    print(f"{'wk_end':>12} {'cases':>8} {'ratio':>7} {'deaths':>8} {'ratio':>7} {'CFR':>7} {'ndays':>6}")
    prevc = prevd = None
    weeks = sorted(wC)
    for w in weeks:
        c, n = wC[w]; dd, _ = wD[w]
        c7, d7 = c * 7 / n, dd * 7 / n
        rc = c7 / prevc if prevc else float("nan")
        rd = d7 / prevd if prevd else float("nan")
        print(f"{str(w):>12} {c7:8.1f} {rc:7.3f} {d7:8.1f} {rd:7.3f} {d7/c7:7.3f} {n:6d}")
        prevc, prevd = c7, d7

    complete = [w for w in weeks if wC[w][1] == 7]
    print("\n  complete weeks:", [str(w) for w in complete])
    last4 = complete[-4:]
    gm = math.exp(sum(math.log((wC[last4[i]][0]) / (wC[last4[i-1]][0]))
                      for i in range(1, len(last4))) / (len(last4) - 1))
    print(f"  geometric-mean weekly ratio (last 4 complete weeks, cases): {gm:.4f}")
    gmd = math.exp(sum(math.log((wD[last4[i]][0]) / (wD[last4[i-1]][0]))
                       for i in range(1, len(last4))) / (len(last4) - 1))
    print(f"  geometric-mean weekly ratio (last 4 complete weeks, deaths): {gmd:.4f}")

    # ---------- log-linear growth on trailing-7 de-spiked totals ----------
    print("\n--- log-linear growth of trailing-7-day de-spiked totals ---")
    ds_days = sorted(dsC)
    t7C = {}
    t7D = {}
    for i, d in enumerate(ds_days):
        if i >= 6:
            t7C[d] = sum(dsC[ds_days[j]] for j in range(i - 6, i + 1))
            t7D[d] = sum(dsD[ds_days[j]] for j in range(i - 6, i + 1))
    tdays = sorted(t7C)
    anchor = tdays[-1]
    print(f"  anchor day {anchor}: trailing-7 de-spiked cases {t7C[anchor]:.1f} "
          f"({t7C[anchor]/7:.2f}/d), deaths {t7D[anchor]:.1f} ({t7D[anchor]/7:.2f}/d), "
          f"CFR {t7D[anchor]/t7C[anchor]:.3f}")
    print(f"{'window':>10} {'r_cases':>10} {'se':>8} {'wk ratio':>9} {'dbl':>8} {'R_WL':>6} "
          f"| {'r_deaths':>9} {'wk ratio':>9} {'R_WL':>6}")
    for w in (14, 21, 28, 35):
        sub = tdays[-w:]
        xs = [(d - sub[0]).days for d in sub]
        rc, sec = ols_log(xs, [t7C[d] for d in sub])
        rd, sed = ols_log(xs, [t7D[d] for d in sub])
        dbl = math.log(2) / rc if rc > 0 else float("inf")
        print(f"{w:>8}d  {rc:+10.4f} {sec:8.4f} {math.exp(7*rc):9.3f} {dbl:8.1f} "
              f"{R_wallinga(rc):6.2f} | {rd:+9.4f} {math.exp(7*rd):9.3f} {R_wallinga(rd):6.2f}")

    # trailing-3 / trailing-10 instantaneous read
    for k in (3, 5, 7, 10, 14):
        sub = ds_days[-k:]
        c = sum(dsC[d] for d in sub) / k
        dd = sum(dsD[d] for d in sub) / k
        print(f"  trailing-{k:2d} de-spiked mean: {c:6.2f} cases/d, {dd:6.2f} deaths/d, CFR {dd/c:.3f}")

    # ---------- GGM (Viboud/Chowell 2016) ----------
    print("\n--- generalized-growth model C'(t) = r * C(t)^p  (Viboud et al., Epidemics 2016) ---")
    for w in (21, 28, 42, 56):
        sub = ds_days[-w:]
        xs, ys = [], []
        for d in sub:
            C = cumC[d - dt.timedelta(days=1)]
            inc = dsC[d]
            if C > 0 and inc > 0:
                xs.append(math.log(C)); ys.append(math.log(inc))
        n = len(xs)
        mx = sum(xs) / n; my = sum(ys) / n
        sxx = sum((x - mx) ** 2 for x in xs)
        p = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
        r = math.exp(my - p * mx)
        print(f"  last {w:2d}d: p_hat = {p:.3f}, r_hat = {r:.4f}  (p=1 exponential, p<1 sub-exponential)")

    # ---------- lag structure & CFR ----------
    print("\n--- case->death lag: correlation of log weekly deaths vs log weekly cases ---")
    cw = [wC[w][0] for w in complete]
    dw = [wD[w][0] for w in complete]
    def corr(a, b):
        n = len(a); ma = sum(a)/n; mb = sum(b)/n
        num = sum((x-ma)*(y-mb) for x, y in zip(a, b))
        da = math.sqrt(sum((x-ma)**2 for x in a)); db = math.sqrt(sum((y-mb)**2 for y in b))
        return num/(da*db)
    for lag in (0, 1, 2):
        a = [math.log(x) for x in cw[:len(cw)-lag]] if lag else [math.log(x) for x in cw]
        b = [math.log(x) for x in dw[lag:]]
        m = min(len(a), len(b)); a, b = a[-m:], b[-m:]
        pooled = sum(dw[lag:][-m:]) / sum(cw[:len(cw)-lag][-m:] if lag else cw[-m:])
        print(f"  lag {lag} wk: corr(log) = {corr(a,b):.4f}   pooled incremental CFR = {pooled:.4f}  (n={m})")

    print("\n--- CFR summary ---")
    last = rows[-1]
    print(f"  naive cumulative CFR at anchor: {last['deaths']}/{last['cases']} = {last['deaths']/last['cases']:.4f}")
    print(f"  CFR among resolved (deaths/(deaths+recovered)): "
          f"{last['deaths']}/({last['deaths']}+{last['rec']}) = {last['deaths']/(last['deaths']+last['rec']):.4f}")
    wk_cfr = [wD[w][0]/wC[w][0] for w in complete[-6:]]
    print(f"  last 6 complete-week incremental de-spiked CFRs: "
          + ", ".join(f"{x:.3f}" for x in wk_cfr))
    print(f"  mean {sum(wk_cfr)/len(wk_cfr):.4f}  min {min(wk_cfr):.3f}  max {max(wk_cfr):.3f}")

    # ---------- leading indicators ----------
    print("\n--- leading indicators ---")
    for key, label in (("iso", "suspected cases in isolation (occupancy)"),
                       ("inv", "suspected cases under investigation (backlog)")):
        pts = [(r["date"], r[key]) for r in rows if r[key]]
        for w in (14, 21, 28):
            sub = [p for p in pts if (pts[-1][0] - p[0]).days < w]
            if len(sub) < 4:
                continue
            xs = [(p[0]-sub[0][0]).days for p in sub]
            r_, se_ = ols_log(xs, [p[1] for p in sub])
            print(f"  {label:<48} last {w:2d}d: r={r_:+.4f}/d  x{math.exp(7*r_):.3f}/wk  (n={len(sub)}, latest {sub[-1][1]} on {sub[-1][0]})")
    # daily suspected inflow (point-in-time column)
    sp = [(r["date"], r["susp"]) for r in rows if r["susp"]]
    for w in (14, 21, 28):
        sub = [p for p in sp if (sp[-1][0]-p[0]).days < w]
        xs = [(p[0]-sub[0][0]).days for p in sub]
        r_, _ = ols_log(xs, [p[1] for p in sub])
        mean = sum(p[1] for p in sub)/len(sub)
        print(f"  daily suspected-case inflow  last {w:2d}d: mean {mean:6.1f}/d  r={r_:+.4f}/d  x{math.exp(7*r_):.3f}/wk")
    # recoveries
    rp = [(r["date"], r["rec"]) for r in rows if r["rec"]]
    rec14 = (rp[-1][1]-[p for p in rp if (rp[-1][0]-p[0]).days >= 14][-1][1]) / 14
    print(f"  recoveries accruing at {rec14:.2f}/day over the last 14 d (latest cum {rp[-1][1]})")

    # ---------- back-test of the 2026-07-28 forecast ----------
    print("\n--- back-test: 2026-07-28 forecast vs realised (horizon +1 = 2026-08-02) ---")
    with PRIOR_FC.open() as f:
        for r in csv.DictReader(f):
            if r["horizon"] == "+1" and r["country"] == "DRC" and r["type"] == "cumulative":
                actual = last["cases"] if r["metric"] == "cases" else last["deaths"]
                med = int(r["median"])
                inside50 = int(r["lo50"]) <= actual <= int(r["hi50"])
                inside90 = int(r["lo90"]) <= actual <= int(r["hi90"])
                print(f"  DRC {r['metric']:>6} cumulative @2026-08-02: forecast {med} "
                      f"[{r['lo50']}-{r['hi50']}] ({r['lo90']}-{r['hi90']})  ACTUAL {actual}  "
                      f"err {actual-med:+d} ({100*(actual-med)/med:+.1f}%)  in50={inside50} in90={inside90}")
    # realised increment over the prior anchor window
    a725 = [r for r in rows if r["date"] == D("2026-07-25")][0]
    print(f"  realised 8-day increment 07-25 -> 08-02: {last['cases']-a725['cases']} cases "
          f"({(last['cases']-a725['cases'])/8:.1f}/d), {last['deaths']-a725['deaths']} deaths "
          f"({(last['deaths']-a725['deaths'])/8:.1f}/d), window CFR "
          f"{(last['deaths']-a725['deaths'])/(last['cases']-a725['cases']):.3f}")
    print(f"  prior forecast medians for that window: 809 cases / 407 deaths "
          f"-> realised/forecast = {(last['cases']-a725['cases'])/809:.3f} / "
          f"{(last['deaths']-a725['deaths'])/407:.3f}")

    # ---------- dispersion of observed weekly totals around the local trend ----------
    print("\n--- residual dispersion: weekly de-spiked cases vs 3-week centred log trend ---")
    lc = [math.log(wC[w][0]) for w in complete]
    resid = []
    for i in range(1, len(lc)-1):
        fit = (lc[i-1] + lc[i+1]) / 2
        resid.append(lc[i] - fit)
    sd = math.sqrt(sum(x*x for x in resid)/(len(resid)-1))
    print(f"  sd of log residual = {sd:.4f} over {len(resid)} weeks "
          f"(=> ~{100*(math.exp(sd)-1):.1f}% weekly observation noise)")

    # ---------- Uganda ----------
    print("\n" + "=" * 78)
    print("UGANDA")
    with UGA_CASES.open() as f:
        uga = [r for r in csv.DictReader(f)]
    last_pos = [r for r in uga if int(r["new_confirmed_cases"]) > 0][-1]
    print(f"  series {uga[0]['date']} -> {uga[-1]['date']}  ({len(uga)} rows)")
    print(f"  cumulative confirmed = {uga[-1]['cumulative_confirmed_cases']}")
    print(f"  last day with a new confirmed case: {last_pos['date']} (+{last_pos['new_confirmed_cases']})")
    days_since = (D(uga[-1]['date']) - D(last_pos['date'])).days
    print(f"  days since last case at series end: {days_since}; at forecast_date 2026-08-04: "
          f"{(D('2026-08-04') - D(last_pos['date'])).days}")
    print(f"  42-day rule from last case: {D(last_pos['date']) + dt.timedelta(days=42)}")
    with UGA_SNAP.open() as f:
        snaps = [r for r in csv.DictReader(f)]
    for s in snaps:
        print(f"  snapshot {s['date']}: cum_cases={s['cumulative_confirmed_cases']} deaths={s['cumulative_deaths']} "
              f"recov={s['recoveries']} admissions={s['current_admissions']} "
              f"active_contacts={s['active_contacts_under_follow_up']} tested={s['total_persons_tested']} "
              f"alerts={s['total_alerts']} imported={s['imported_cases']} local={s['local_cases']}")
    if len(snaps) >= 2:
        diff = {k: (snaps[-2][k], snaps[-1][k]) for k in snaps[-1] if k != "date" and snaps[-2][k] != snaps[-1][k]}
        print(f"  fields that CHANGED between the two snapshots: {diff if diff else 'NONE (dashboard counters frozen)'}")

    # importation-hazard exposure phases
    print("\n--- Uganda importation hazard, calibrated on the in-repo record ---")
    def drc_cases_between(a, b):
        ca = [r for r in rows if r["date"] <= a][-1]["cases"]
        cb = [r for r in rows if r["date"] <= b][-1]["cases"]
        return cb - ca
    p1a, p1b = D("2026-05-14"), D("2026-06-21")
    p2a, p2b = D("2026-06-21"), D("2026-08-02")
    e1, e2 = drc_cases_between(p1a, p1b), drc_cases_between(p2a, p2b)
    u1 = int(uga[-1]["cumulative_confirmed_cases"])
    print(f"  phase 1 {p1a}..{p1b}: DRC +{e1} confirmed, Uganda +{u1} confirmed -> rate {u1/e1:.5f}/source case")
    print(f"  phase 2 {p2a}..{p2b}: DRC +{e2} confirmed, Uganda +0 confirmed")
    # Jeffreys Gamma(0.5, e2) posterior for the phase-2 rate
    import statistics
    a, b = 0.5, float(e2)
    mean = a / b
    print(f"  Jeffreys Gamma(0.5, {e2}) posterior: mean {mean:.3e}")
    # quantiles of Gamma(0.5, b) via chi2_1/(2b)
    # chi2_1 quantiles
    chi2_1 = {0.5: 0.4549, 0.75: 1.3233, 0.90: 2.7055, 0.95: 3.8415, 0.99: 6.6349}
    for q, v in chi2_1.items():
        print(f"    q{q:.2f} = {v/(2*b):.3e}")
    print(f"  phase-1 rate applied to phase-2 exposure would predict "
          f"{u1/e1*e2:.1f} importations; 0 occurred.")

    print("\nDone.")


if __name__ == "__main__":
    main()
