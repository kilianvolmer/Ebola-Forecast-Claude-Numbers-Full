#!/usr/bin/env python3
"""
Diagnostics for the 2026-08-25 four-week-ahead count forecast
(2026 Bundibugyo EVD outbreak, DRC + Uganda).

Everything here reads ONLY data/processed/ .  No outbreak figure comes from the web.

What it does
------------
 1. Rebuilds the DRC cumulative confirmed cases / deaths / recovered series from
    data/processed/DRC_numerical_data_daily.csv using a *general, value-based*
    repair rule (the INSP-scraper fallback path mislabels grid tiles, so the
    VALUES are trustworthy but the COLUMN LABELS are not).
 2. De-spikes the one documented bulk reclassification (2026-07-22).
 3. Reads growth with an interval-censored Poisson/NB regression, which handles
    the 2026-08-05..08-07 reporting hole and the unequal reporting intervals
    without any interpolation.
 4. Reads CFR (incremental, weekly, resolved-case) and the deaths-vs-cases lag.
 5. Estimates count dispersion from genuinely observed consecutive-day steps.
 6. Back-tests the 2026-08-18 forecast against what has since been reported.

Run:  python3 scripts/numbers_forecast_diagnostics_2026-08-25.py
"""

import csv
import itertools
import json
import math
import os
from datetime import date, timedelta

import numpy as np
from scipy.optimize import minimize

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRC_CSV = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
DRC_META = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily_metadata.json")
UG_CASES = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_cases.csv")
UG_VALS = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_numerical_values.csv")
UG_META = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_metadata.json")
PRIOR_CSV = os.path.join(ROOT, "forecasts", "numbers", "2026-08-18_full.csv")

FORECAST_DATE = date(2026, 8, 25)
DUMP_DAY = date(2026, 7, 22)          # documented bulk reclassification


def d(s):
    y, m, dd = s.split("-")
    return date(int(y), int(m), int(dd))


# ---------------------------------------------------------------------------
# 1.  Repair of the DRC ledger
# ---------------------------------------------------------------------------
# Two reporting paths feed data/processed/DRC_numerical_data_daily.csv:
#   (a) the INRB-UMIE/BDBV2026-Data GitHub mirror of the INSP SitRep tables --
#       authoritative, column labels correct;
#   (b) an INSP-website "grid" scraper fallback, used only for dates the mirror is
#       missing.  The metadata block records EXACTLY which dates went through (b)
#       (`insp_gap_fallbacks` + `insp_fallback`), and on several of those the
#       scraper assigned the dashboard tiles to the wrong indicator names.
#
# Repair rule (applied ONLY to path-(b) dates, never to mirror rows):
#   the three cumulative confirmed series C(ases) / D(eaths) / R(ecovered) are
#   non-decreasing and satisfy C >= D, C >= R.  Take the row's reported VALUES as
#   an unordered multiset and assign them to slots so as to minimise the distance
#   to the value each slot would have by linear interpolation between its nearest
#   bracketing *trusted* observations (or, past the end of the trusted series,
#   extrapolation at the trailing rate), subject to those hard constraints.
#   Values that fit no slot are dropped; slots with no value stay missing.

SLOTS = ("C", "D", "R")
COL = {
    "C": "national_cumulative_confirmed_cases",
    "D": "national_cumulative_confirmed_deaths",
    "R": "national_cumulative_recovered_cases",
}
SCALE = {"C": 90.0, "D": 46.0, "R": 26.0}      # trailing daily rates, used to scale the penalty


def fallback_dates():
    meta = json.load(open(DRC_META))
    ds = {d(e["date"]) for e in meta.get("insp_gap_fallbacks", [])}
    if meta.get("insp_fallback", {}).get("date"):
        ds.add(d(meta["insp_fallback"]["date"]))
    return ds


def repair_drc(verbose=True):
    fb = fallback_dates()
    raw = []
    with open(DRC_CSV) as f:
        for r in csv.DictReader(f):
            dt = d(r["date"])
            vals = {}
            for s in SLOTS:
                v = r[COL[s]].strip()
                if v:
                    vals[s] = int(v)
            iso = r["national_suspected_cases_in_isolation"].strip()
            inv = r["national_suspected_cases_under_investigation"].strip()
            raw.append((dt, vals, int(iso) if iso else None, int(inv) if inv else None))
    raw.sort(key=lambda x: x[0])

    # pass 1: trusted (mirror) rows only
    trusted = {s: [] for s in SLOTS}
    for dt, vals, _, _ in raw:
        if dt in fb:
            continue
        for s, v in vals.items():
            trusted[s].append((dt, v))

    def expected(s, dt, built):
        """value slot s 'should' have at dt, from the trusted series (+ what has
        already been repaired earlier in the pass)."""
        pts = sorted(set(trusted[s] + built[s]))
        before = [p for p in pts if p[0] < dt]
        after = [p for p in pts if p[0] > dt]
        if before and after:
            (t0, v0), (t1, v1) = before[-1], after[0]
            f = (dt - t0).days / (t1 - t0).days
            return v0 + f * (v1 - v0), v0, v1
        if before:
            t0, v0 = before[-1]
            return v0 + SCALE[s] * (dt - t0).days, v0, None
        if after:
            t1, v1 = after[0]
            return max(v1 - SCALE[s] * (t1 - dt).days, 0.0), None, v1
        return None, None, None

    built = {s: [] for s in SLOTS}
    out, notes = [], []
    for dt, vals, iso, inv in raw:
        if dt not in fb:
            assign = dict(vals)
            relab, dropped = [], []
        else:
            values = list(vals.values())
            labels_in = {}
            for s, v in vals.items():
                labels_in.setdefault(v, s)
            best = None
            for k in range(len(values), -1, -1):
                for chosen in itertools.combinations(range(len(values)), k):
                    for perm in itertools.permutations(SLOTS, k):
                        assign = {perm[i]: values[chosen[i]] for i in range(k)}
                        pen, ok = 0.0, True
                        cur = {}
                        for s in SLOTS:
                            e, lo, hi = expected(s, dt, built)
                            if s in assign:
                                v = assign[s]
                                if lo is not None and v < lo:
                                    ok = False
                                    break
                                if hi is not None and v > hi:
                                    ok = False
                                    break
                                pen += abs(v - e) / SCALE[s] if e is not None else 0.0
                                cur[s] = v
                            else:
                                cur[s] = e
                        if not ok:
                            continue
                        if cur.get("C") is not None:
                            for s in ("D", "R"):
                                if cur.get(s) is not None and cur[s] > cur["C"] + 1e-9:
                                    ok = False
                        if not ok:
                            continue
                        cand = (-k, pen, assign)
                        if best is None or cand[:2] < best[:2]:
                            best = cand
                if best is not None:
                    break
            assign = best[2] if best else {}
            dropped = [v for v in values if v not in assign.values()]
            relab = [(labels_in[v], s, v) for s, v in assign.items() if labels_in.get(v) != s]
            if relab or dropped:
                notes.append((dt, relab, dropped))
        for s, v in assign.items():
            built[s].append((dt, v))
        out.append(dict(date=dt, C=assign.get("C"), D=assign.get("D"), R=assign.get("R"),
                        iso=iso, inv=inv, fallback=dt in fb))

    if verbose:
        print("=" * 78)
        print("1.  DRC ledger repair")
        print("=" * 78)
        print(f"  INSP-scraper fallback dates (from metadata): "
              f"{', '.join(str(x) for x in sorted(fb))}")
        print(f"  all other {len(raw)-len(fb)} rows come from the GitHub mirror and are "
              f"taken at their stored labels.")
        print("  repairs applied on fallback rows:")
        for dt, rel, dr in notes:
            bits = [f"{v} relabelled {a}->{b}" for a, b, v in rel]
            bits += [f"{v} DROPPED (fits no slot)" for v in dr]
            print(f"    {dt}  " + "; ".join(bits))
        clean = [str(x) for x in sorted(fb) if not any(n[0] == x for n in notes)]
        print(f"  fallback rows needing NO repair: {', '.join(clean)}")
        empty = [str(r['date']) for r in out
                 if r["C"] is None and r["D"] is None and r["R"] is None]
        print(f"  rows left with no usable cumulative value: {empty}")
        # monotonicity / consistency audit of the repaired series
        for s in SLOTS:
            ser = [(r["date"], r[s]) for r in out if r[s] is not None]
            bad = [(a, b) for (t0, a), (t1, b) in zip(ser, ser[1:]) if b < a]
            print(f"  repaired {s}: {len(ser)} obs, monotone violations {len(bad)}")
    return out, notes


def series(rows, key):
    return [(r["date"], r[key]) for r in rows if r[key] is not None]


# ---------------------------------------------------------------------------
# 2.  De-spiking
# ---------------------------------------------------------------------------
def steps(ser):
    """consecutive (t0, t1, ndays, increment) from a cumulative series"""
    return [(ser[i - 1][0], ser[i][0], (ser[i][0] - ser[i - 1][0]).days,
             ser[i][1] - ser[i - 1][1]) for i in range(1, len(ser))]


def outlier_scan(ser, name, verbose=True):
    """step > 3x the +-4-day local median of the per-day rate AND excess > 100"""
    st = steps(ser)
    rates = [inc / n for _, _, n, inc in st]
    flags = []
    for i, (t0, t1, n, inc) in enumerate(st):
        lo, hi = max(0, i - 4), min(len(st), i + 5)
        loc = sorted(rates[j] for j in range(lo, hi) if j != i)
        med = loc[len(loc) // 2]
        excess = inc - med * n
        if rates[i] > 3 * med and excess > 100:
            flags.append((t1, inc, n, med, excess))
    if verbose:
        print(f"\n  outlier scan [{name}]: " +
              (", ".join(f"{t1} inc={inc} over {n}d (local med {med:.1f}/d, excess {ex:+.0f})"
                         for t1, inc, n, med, ex in flags) or "none"))
    return flags


# ---------------------------------------------------------------------------
# 3.  Interval-censored growth regression
# ---------------------------------------------------------------------------
def fit_loglinear(ser, t_ref, since, despike=None, nb_k=None):
    """
    i(t) = exp(a + b*(t - t_ref));  each reported increment over [t0,t1] is
    NB/Poisson with mean = integral of i over the interval.  Returns
    (level at t_ref per day, b per day, se_b, dispersion, n_obs).
    despike: dict date -> amount to subtract from the increment ending that date.
    """
    obs = []
    for t0, t1, n, inc in steps(ser):
        if t1 < since:
            continue
        if despike and t1 in despike:
            inc = inc - despike[t1]
        x0 = (t0 - t_ref).days
        x1 = (t1 - t_ref).days
        obs.append((x0, x1, inc))
    if len(obs) < 3:
        return None

    def negll(p):
        a, b = p
        ll = 0.0
        for x0, x1, y in obs:
            if abs(b) < 1e-9:
                mu = math.exp(a) * (x1 - x0)
            else:
                mu = math.exp(a) * (math.exp(b * x1) - math.exp(b * x0)) / b
            mu = max(mu, 1e-9)
            ll += y * math.log(mu) - mu
        return -ll

    res = minimize(negll, [math.log(80.0), 0.0], method="Nelder-Mead",
                   options=dict(xatol=1e-8, fatol=1e-8, maxiter=20000))
    a, b = res.x
    # Pearson dispersion + numerical Hessian se, quasi-Poisson inflated
    chi, mus = 0.0, []
    for x0, x1, y in obs:
        mu = math.exp(a) * (math.exp(b * x1) - math.exp(b * x0)) / b if abs(b) > 1e-9 \
            else math.exp(a) * (x1 - x0)
        mus.append(mu)
        chi += (y - mu) ** 2 / mu
    disp = chi / max(len(obs) - 2, 1)
    h = 1e-4
    H = np.zeros((2, 2))
    for i in range(2):
        for j in range(2):
            pp = np.array([a, b], float)
            pp[i] += h; pp[j] += h; f1 = negll(pp)
            pp = np.array([a, b], float); pp[i] += h; pp[j] -= h; f2 = negll(pp)
            pp = np.array([a, b], float); pp[i] -= h; pp[j] += h; f3 = negll(pp)
            pp = np.array([a, b], float); pp[i] -= h; pp[j] -= h; f4 = negll(pp)
            H[i, j] = (f1 - f2 - f3 + f4) / (4 * h * h)
    cov = np.linalg.inv(H) * disp
    return math.exp(a), b, math.sqrt(max(cov[1, 1], 0.0)), disp, len(obs)


# ---------------------------------------------------------------------------
def main():
    rows, notes = repair_drc()
    C = series(rows, "C")
    D = series(rows, "D")
    R = series(rows, "R")

    anchor_date, anchor_C = C[-1]
    print(f"\n  last reported cases     {C[-1][0]}  {C[-1][1]}")
    print(f"  last reported deaths    {D[-1][0]}  {D[-1][1]}")
    print(f"  last reported recovered {R[-1][0]}  {R[-1][1]}")
    # the newest date on which BOTH cases and deaths are present
    dd = dict(D)
    both = [(t, c, dd[t]) for t, c in C if t in dd]
    print(f"  newest date with BOTH cases and deaths: {both[-1][0]}  "
          f"{both[-1][1]} cases / {both[-1][2]} deaths")
    meta = json.load(open(DRC_META))
    gh = meta["github"]["files"]
    print("  GitHub-mirror latest per column: " + ", ".join(
        f"{v['column'].replace('national_cumulative_','').replace('national_','')}="
        f"{v['latest_value']}@{v['latest_date']}" for v in gh.values()))

    print("\n" + "=" * 78)
    print("2.  Recent daily ledger")
    print("=" * 78)
    dR = dict(R)
    print("   date         cases  deaths   recov     iso  src")
    for r in rows:
        if r["date"] < date(2026, 8, 1):
            continue
        def f(x):
            return "    -" if x is None else f"{x:5d}"
        print(f"  {r['date']}  {f(r['C'])}   {f(r['D'])}   {f(r['R'])}   "
              f"{f(r['iso'])}  {'scraper' if r['fallback'] else 'mirror'}")

    fC = outlier_scan(C, "cases")
    fD = outlier_scan(D, "deaths")
    # de-spike amounts come from the scan itself, not from a hard-coded constant
    dumpC = {t1: int(round(ex)) for t1, _, _, _, ex in fC}
    dumpD = {t1: int(round(ex)) for t1, _, _, _, ex in fD}
    print(f"  de-spike amounts applied: cases {dumpC}, deaths {dumpD}")

    print("\n" + "=" * 78)
    print("3.  Post-hole daily increments (2026-08-08 onward: no gaps, no dumps)")
    print("=" * 78)
    ph = [(t1, inc) for t0, t1, n, inc in steps(C) if t1 >= date(2026, 8, 10) and n == 1]
    print("  cases : " + ", ".join(f"{t}:{i}" for t, i in ph))
    phd = [(t1, inc / n) for t0, t1, n, inc in steps(D) if t1 >= date(2026, 8, 10)]
    print("  deaths: " + ", ".join(f"{t}:{i:.0f}" for t, i in phd))

    print("\n  trailing mean daily rates from the ledger endpoints")
    Cd, Dd, Rd = dict(C), dict(D), dict(R)

    def rate_between(dic, t0, t1):
        if t0 in dic and t1 in dic:
            return (dic[t1] - dic[t0]) / (t1 - t0).days
        return None

    windows = [(date(2026, 8, 9), date(2026, 8, 15)), (date(2026, 8, 15), date(2026, 8, 21)),
               (date(2026, 8, 9), date(2026, 8, 20)), (date(2026, 8, 13), date(2026, 8, 20)),
               (date(2026, 8, 14), date(2026, 8, 21)), (date(2026, 8, 15), date(2026, 8, 20)),
               (date(2026, 8, 8), date(2026, 8, 15)), (date(2026, 8, 8), date(2026, 8, 20)),
               (date(2026, 8, 17), date(2026, 8, 21)), (date(2026, 7, 24), date(2026, 8, 4))]
    for t0, t1 in windows:
        rc, rdd, rr = rate_between(Cd, t0, t1), rate_between(Dd, t0, t1), rate_between(Rd, t0, t1)
        print(f"    {t0} -> {t1} ({(t1-t0).days:2d}d)  cases "
              f"{'  n/a' if rc is None else f'{rc:6.2f}'}/d   deaths "
              f"{'  n/a' if rdd is None else f'{rdd:6.2f}'}/d   recov "
              f"{'  n/a' if rr is None else f'{rr:6.2f}'}/d")

    print("\n" + "=" * 78)
    print("4.  Weekly de-spiked totals, week ending Sunday")
    print("=" * 78)
    # daily attribution: spread each reported increment evenly over its interval
    def daily(ser, despike):
        out = {}
        for t0, t1, n, inc in steps(ser):
            inc = inc - despike.get(t1, 0)
            for k in range(n):
                out[t0 + timedelta(days=k + 1)] = inc / n
        return out

    dC = daily(C, dumpC)
    dD = daily(D, dumpD)
    wk = {}
    for t, v in dC.items():
        we = t + timedelta(days=(6 - t.weekday()) % 7)   # Monday=0 -> Sunday
        wk.setdefault(we, [0.0, 0.0, 0])
        wk[we][0] += v
        wk[we][2] += 1
    for t, v in dD.items():
        we = t + timedelta(days=(6 - t.weekday()) % 7)
        if we in wk:
            wk[we][1] += v
    prevc = None
    for we in sorted(wk):
        c, dth, nd = wk[we]
        ratio = f"x{c/prevc:5.3f}" if prevc else "      "
        cfr = dth / c if c else float("nan")
        tag = "" if nd == 7 else f"  ({nd}/7 days)"
        print(f"  wk end {we}  cases {c:7.1f}  {ratio}   deaths {dth:6.1f}   "
              f"incr CFR {cfr:5.3f}{tag}")
        if nd == 7:
            prevc = c

    print("\n" + "=" * 78)
    print("5.  Interval-censored log-linear growth fits (handle the 08-05..08-07 hole)")
    print("=" * 78)
    for label, ser, dsp in (("cases", C, dumpC), ("deaths", D, dumpD)):
        print(f"  -- {label} --")
        for w in (10, 14, 18, 21, 28, 35, 42):
            since = anchor_date - timedelta(days=w)
            r = fit_loglinear(ser, anchor_date, since, dsp)
            if r is None:
                continue
            lev, b, se, disp, n = r
            print(f"    last {w:2d}d: level@anchor {lev:6.2f}/d   r = {b:+.4f}/d "
                  f"(se {se:.4f})  x{math.exp(7*b):.3f}/wk   disp {disp:5.2f}  n={n}")

    print("\n" + "=" * 78)
    print("6.  CFR reads")
    print("=" * 78)
    for t0, t1 in [(date(2026, 8, 9), date(2026, 8, 15)), (date(2026, 8, 15), date(2026, 8, 20)),
                   (date(2026, 8, 8), date(2026, 8, 20)), (date(2026, 8, 4), date(2026, 8, 20)),
                   (date(2026, 7, 24), date(2026, 8, 4)), (date(2026, 7, 30), date(2026, 8, 20))]:
        if t0 in Cd and t1 in Cd and t0 in Dd and t1 in Dd:
            print(f"    {t0} -> {t1}: incremental CFR "
                  f"{(Dd[t1]-Dd[t0])/(Cd[t1]-Cd[t0]):.4f}")
    ad = both[-1][0]
    print(f"    naive cumulative CFR @ {ad}: {both[-1][2]}/{both[-1][1]} = "
          f"{both[-1][2]/both[-1][1]:.4f}")
    if ad in Rd:
        print(f"    resolved-case CFR   @ {ad}: {both[-1][2]}/({both[-1][2]}+{Rd[ad]}) = "
              f"{both[-1][2]/(both[-1][2]+Rd[ad]):.4f}")

    # deaths-vs-cases lag on complete weeks
    print("\n  lag structure on complete weeks (corr of logs, and pooled CFR):")
    full = [we for we in sorted(wk) if wk[we][2] == 7]
    cs = np.array([wk[we][0] for we in full])
    ds = np.array([wk[we][1] for we in full])
    for lag in (0, 1, 2):
        if lag == 0:
            x, y = cs, ds
        else:
            x, y = cs[:-lag], ds[lag:]
        m = (x > 0) & (y > 0)
        cc = np.corrcoef(np.log(x[m]), np.log(y[m]))[0, 1]
        print(f"    lag {lag} wk: corr {cc:.4f}   pooled CFR {y[m].sum()/x[m].sum():.4f}   n={m.sum()}")

    print("\n" + "=" * 78)
    print("7.  Dispersion of genuinely observed 1-day steps (last 28 days)")
    print("=" * 78)
    for label, ser, dsp in (("cases", C, dumpC), ("deaths", D, dumpD)):
        for w in (21, 28):
            v = [inc - dsp.get(t1, 0) for t0, t1, n, inc in steps(ser)
                 if n == 1 and t1 >= anchor_date - timedelta(days=w)]
            if len(v) < 5:
                continue
            m, s2 = float(np.mean(v)), float(np.var(v, ddof=1))
            k = m * m / max(s2 - m, 1e-9)
            print(f"    {label:6s} last {w}d: n={len(v):2d} mean {m:6.2f} var {s2:8.2f} "
                  f"var/mean {s2/m:5.2f}  -> NB k_daily {k:6.2f}")

    print("\n" + "=" * 78)
    print("8.  Back-test of the 2026-08-18 forecast")
    print("=" * 78)
    prior = [r for r in csv.DictReader(open(PRIOR_CSV))]
    # what is now observed / nowcastable at 2026-08-23 (prior +1)
    r6 = (Cd[date(2026, 8, 21)] - Cd[date(2026, 8, 15)]) / 6
    r6d = (Dd[date(2026, 8, 22)] - Dd[date(2026, 8, 15)]) / 7
    nowC = Cd[date(2026, 8, 21)] + 2 * r6
    nowD = Dd[date(2026, 8, 22)] + 1 * r6d
    print(f"  observed 2026-08-21 cases {Cd[date(2026,8,21)]}, "
          f"2026-08-22 deaths {Dd[date(2026,8,22)]}")
    print(f"  nowcast to 2026-08-23 at the clean trailing rate "
          f"({r6:.2f} cases/d, {r6d:.2f} deaths/d): {nowC:.0f} cases / {nowD:.0f} deaths")
    for m, act in (("cases", nowC), ("deaths", nowD)):
        row = [r for r in prior if r["country"] == "DRC" and r["metric"] == m
               and r["type"] == "cumulative" and r["horizon"] == "+1"][0]
        med, lo50, hi50, lo90, hi90 = (int(row[k]) for k in
                                       ("median", "lo50", "hi50", "lo90", "hi90"))
        inside50 = lo50 <= act <= hi50
        inside90 = lo90 <= act <= hi90
        print(f"    {m:6s} @+1 (2026-08-23): median {med}  50% [{lo50},{hi50}]  "
              f"90% [{lo90},{hi90}]  est.actual {act:.0f}  err {act-med:+.0f} "
              f"({(act-med)/med:+.1%})  in50={inside50} in90={inside90}")
    # increment back-test: prior anchor 2026-08-15
    for m, ser in (("cases", Cd), ("deaths", Dd)):
        row = [r for r in prior if r["country"] == "DRC" and r["metric"] == m
               and r["type"] == "new" and r["horizon"] == "+1"][0]
        fc = int(row["median"]) / 8.0        # prior +1 window was 8 days
        obs = r6 if m == "cases" else r6d
        print(f"    {m:6s} weekly-new daily rate: forecast {fc:.2f}/d vs realised "
              f"{obs:.2f}/d  ratio {obs/fc:.3f}")

    print("\n" + "=" * 78)
    print("9.  Uganda")
    print("=" * 78)
    ug = list(csv.DictReader(open(UG_CASES)))
    print(f"  cases csv: {len(ug)} rows, {ug[0]['date']} .. {ug[-1]['date']}, "
          f"cumulative {ug[-1]['cumulative_confirmed_cases']}")
    last_case = [r["date"] for r in ug if int(r["new_confirmed_cases"]) > 0][-1]
    print(f"  last day with a new confirmed case: {last_case}  "
          f"({(FORECAST_DATE - d(last_case)).days} days before forecast_date)")
    print(f"  42-day rule expiry: {d(last_case) + timedelta(days=42)}")
    for r in csv.DictReader(open(UG_VALS)):
        print("  snapshot", r)
    print("  metadata:", json.load(open(UG_META)))

    # importation-hazard exposure
    ug_end = d(ug[-1]["date"])
    lastc = d(last_case)
    c_at = lambda t: Cd[t] if t in Cd else None
    print(f"\n  DRC confirmed cases 2026-05-14 -> {lastc}: "
          f"{Cd[lastc] - Cd[date(2026,5,14)] if lastc in Cd else 'interp'}")
    # interpolate DRC cumulative at the Uganda last-case date and at the anchor
    def interp(t):
        ks = sorted(Cd)
        if t in Cd:
            return float(Cd[t])
        lo = max(k for k in ks if k < t)
        hi = min(k for k in ks if k > t)
        f = (t - lo).days / (hi - lo).days
        return Cd[lo] + f * (Cd[hi] - Cd[lo])
    c0, c1 = interp(date(2026, 5, 14)), interp(lastc)
    c2 = float(Cd[date(2026, 8, 20)])
    print(f"  phase 1 (2026-05-14 .. {lastc}): DRC +{c1-c0:.0f} confirmed, Uganda +20 "
          f"-> {(20)/(c1-c0):.5f} per source case")
    print(f"  phase 2 ({lastc} .. 2026-08-20): DRC +{c2-c1:.0f} confirmed, Uganda +0")
    n2 = c2 - c1
    print(f"    Jeffreys Gamma(0.5, {n2:.0f}): mean {0.5/n2:.3e}  "
          f"median {0.5/n2*0.4549*2:.3e}  (rule of three 3/n = {3/n2:.3e})")
    from scipy.stats import gamma as _g
    print(f"    Jeffreys quantiles: median {_g.ppf(0.5, 0.5, scale=1/n2):.3e}  "
          f"95th {_g.ppf(0.95, 0.5, scale=1/n2):.3e}")

    print("\n" + "=" * 78)
    print("10.  Horizons")
    print("=" * 78)
    h = FORECAST_DATE
    hs = []
    while len(hs) < 4:
        if h.strftime("%A") == "Sunday":
            hs.append(h)
        h += timedelta(days=1)
    for i, hd in enumerate(hs, 1):
        print(f"  +{i}  {hd}  {hd.strftime('%A')}   "
              f"days_from_anchor DRC(2026-08-20) = {(hd-date(2026,8,20)).days:2d}   "
              f"Uganda(2026-07-28) = {(hd-date(2026,7,28)).days:2d}")


if __name__ == "__main__":
    main()
