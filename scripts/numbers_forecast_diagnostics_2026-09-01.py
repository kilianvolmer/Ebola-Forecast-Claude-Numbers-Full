#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Diagnostics for the 2026-09-01 four-week-ahead count forecast of the 2026
Bundibugyo EVD outbreak (DRC + cross-border Uganda).

Everything here is derived from files under data/processed/ only.  No outbreak
figure is taken from the web.

What this module does
---------------------
1.  Loads data/processed/DRC_numerical_data_daily.csv and its metadata JSON.
2.  Repairs the INSP-website *grid scraper* rows, whose values are trustworthy
    but whose column labels are not (the scraper assigns dashboard tiles to
    indicator names positionally and the position order is not stable).  The
    metadata block `insp_gap_fallbacks` / `insp_fallback` names exactly which
    dates came through the scraper; the repair is applied to those dates only
    and never to a row served by the authoritative GitHub mirror.
3.  Screens for reporting artifacts (backlog dumps, holes, catch-up days).
4.  Estimates growth by interval-censored quasi-Poisson regression on the
    observed increments (no gap interpolation), plus matched-block and weekly
    cross-checks.
5.  Estimates the incremental CFR, the case->death lag structure, the daily
    over-dispersion and the reporting staleness.
6.  Back-tests the 2026-08-25 forecast.
7.  Uganda diagnostics.

Run:  python3 scripts/numbers_forecast_diagnostics_2026-09-01.py
"""

from __future__ import annotations

import csv
import datetime as dt
import itertools
import json
import math
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRC_CSV = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
DRC_META = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily_metadata.json")
UG_CASES = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_cases.csv")
UG_SNAP = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_numerical_values.csv")
UG_META = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_metadata.json")

FORECAST_DATE = dt.date(2026, 9, 1)

C, D, R = "cases", "deaths", "recovered"
SLOTS = (C, D, R)
COL_OF = {
    C: "national_cumulative_confirmed_cases",
    D: "national_cumulative_confirmed_deaths",
    R: "national_cumulative_recovered_cases",
}

# Relative tolerance for accepting a scraper value into a slot.  A value whose
# best relative distance to any slot's bracketed expectation exceeds this is
# dropped rather than forced into the ledger.
REPAIR_TOL = 0.25


# --------------------------------------------------------------------------
# loading
# --------------------------------------------------------------------------
def _d(s: str) -> dt.date:
    return dt.date.fromisoformat(s)


def load_drc():
    rows = []
    with open(DRC_CSV, newline="", encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            def num(key):
                v = (rec.get(key) or "").strip()
                return float(v) if v else None
            rows.append({
                "date": _d(rec["date"]),
                C: num(COL_OF[C]),
                D: num(COL_OF[D]),
                R: num(COL_OF[R]),
                "isolation": num("national_suspected_cases_in_isolation"),
                "under_investigation": num("national_suspected_cases_under_investigation"),
                "suspected": num("national_cumulative_suspected_cases"),
            })
    rows.sort(key=lambda r: r["date"])
    return rows


def load_meta():
    with open(DRC_META, encoding="utf-8") as fh:
        return json.load(fh)


def scraper_dates(meta) -> set:
    """Dates the metadata says were served by the INSP-website grid scraper."""
    out = set()
    fb = meta.get("insp_fallback") or {}
    if fb.get("needed") and fb.get("date"):
        out.add(_d(fb["date"]))
    for g in meta.get("insp_gap_fallbacks", []):
        if g.get("needed") and g.get("date"):
            out.add(_d(g["date"]))
    return out


def mirror_latest(meta):
    """The authoritative GitHub-mirror head per indicator."""
    files = meta["github"]["files"]
    out = {}
    for _, info in files.items():
        col = info["column"]
        for slot, c in COL_OF.items():
            if c == col:
                out[slot] = (_d(info["latest_date"]), info["latest_value"])
    return out


# --------------------------------------------------------------------------
# label repair
# --------------------------------------------------------------------------
def _expectation(mirror_series, target: dt.date, trail_days: int = 12):
    """Value a slot would have at `target` by interpolation between its nearest
    bracketing MIRROR observations, or extrapolation at the trailing mirror rate
    past the mirror head.  Returns None if the slot has no usable mirror data."""
    if not mirror_series:
        return None
    dates = [d for d, _ in mirror_series]
    before = [(d, v) for d, v in mirror_series if d <= target]
    after = [(d, v) for d, v in mirror_series if d >= target]
    if before and after:
        d0, v0 = before[-1]
        d1, v1 = after[0]
        if d0 == d1:
            return v0
        f = (target - d0).days / (d1 - d0).days
        return v0 + f * (v1 - v0)
    if before:                                   # extrapolate forward
        d1, v1 = before[-1]
        base = [(d, v) for d, v in before if (d1 - d).days <= trail_days]
        if len(base) >= 2:
            d0, v0 = base[0]
            rate = (v1 - v0) / (d1 - d0).days
        else:
            rate = 0.0
        return v1 + rate * (target - d1).days
    d0, v0 = after[0]                            # extrapolate backward
    base = [(d, v) for d, v in after if (d - d0).days <= trail_days]
    if len(base) >= 2:
        d1, v1 = base[-1]
        rate = (v1 - v0) / (d1 - d0).days
    else:
        rate = 0.0
    return max(0.0, v0 - rate * (d0 - target).days)


def repair(rows, scr_dates, verbose=True):
    """Return (series, repair_log).

    `series[slot]` is a sorted list of (date, value) accepted observations.
    Mirror rows are taken at their stored labels.  Scraper rows have their
    values re-assigned to slots by minimum relative distance to the bracketed
    mirror expectation, subject to C >= D, C >= R and monotonicity."""
    mirror = {s: sorted([(r["date"], r[s]) for r in rows
                         if r["date"] not in scr_dates and r[s] is not None])
              for s in SLOTS}

    accepted = {s: dict(mirror[s]) for s in SLOTS}
    log = []

    for r in sorted(rows, key=lambda x: x["date"]):
        t = r["date"]
        if t not in scr_dates:
            continue
        vals = [r[s] for s in SLOTS if r[s] is not None]
        stored = {s: r[s] for s in SLOTS if r[s] is not None}
        if not vals:
            continue
        exp = {s: _expectation(mirror[s], t) for s in SLOTS}

        best, best_cost = None, None
        # every injective partial assignment of values -> slots (values may drop)
        for k in range(len(vals), -1, -1):
            for chosen in itertools.combinations(range(len(vals)), k):
                for perm in itertools.permutations(SLOTS, k):
                    assign = {perm[i]: vals[chosen[i]] for i in range(k)}
                    ok, cost = True, 0.0
                    for s, v in assign.items():
                        e = exp[s]
                        if e is None or e <= 0:
                            ok = False
                            break
                        rel = abs(v - e) / e
                        if rel > REPAIR_TOL:
                            ok = False
                            break
                        cost += rel
                    if not ok:
                        continue
                    cc = assign.get(C, exp[C])
                    dd = assign.get(D, exp[D])
                    rr = assign.get(R, exp[R])
                    if dd is not None and cc is not None and dd > cc:
                        continue
                    if rr is not None and cc is not None and rr > cc:
                        continue
                    # monotonicity against nearest accepted neighbours
                    bad = False
                    for s, v in assign.items():
                        prev = [vv for dd2, vv in sorted(accepted[s].items()) if dd2 < t]
                        nxt = [vv for dd2, vv in sorted(accepted[s].items()) if dd2 > t]
                        if prev and v < prev[-1] - 1e-9:
                            bad = True
                        if nxt and v > nxt[0] + 1e-9:
                            bad = True
                    if bad:
                        continue
                    # prefer more values placed, then lower cost
                    key = (-k, cost)
                    if best_cost is None or key < best_cost:
                        best_cost, best = key, assign
            if best is not None:
                break

        assign = best or {}
        dropped = sorted(set(vals) - set(assign.values()))
        for s, v in assign.items():
            accepted[s][t] = v
        log.append({"date": t, "stored": stored, "repaired": dict(assign),
                    "dropped": dropped, "expected": {s: exp[s] for s in SLOTS}})

    series = {s: sorted(accepted[s].items()) for s in SLOTS}
    if verbose:
        print("=" * 92)
        print("LABEL REPAIR on the %d metadata-declared INSP-scraper rows" % len(scr_dates))
        print("=" * 92)
        print("%-12s %-34s %-30s %s" % ("date", "stored as", "repaired to", "dropped"))
        for e in log:
            st = " ".join("%s=%d" % (s[0].upper(), v) for s, v in
                          sorted(e["stored"].items(), key=lambda kv: SLOTS.index(kv[0])))
            rp = " ".join("%s=%d" % (s[0].upper(), v) for s, v in
                          sorted(e["repaired"].items(), key=lambda kv: SLOTS.index(kv[0])))
            dr = ",".join("%d" % v for v in e["dropped"]) or "-"
            changed = "  <-- relabelled" if e["stored"] != e["repaired"] else ""
            print("%-12s %-34s %-30s %s%s" % (e["date"], st, rp, dr, changed))
        n_noop = sum(1 for e in log if e["stored"] == e["repaired"])
        print("\n  rows needing NO repair (control that the rule is not over-firing): %d / %d"
              % (n_noop, len(log)))
        for s in SLOTS:
            viol = sum(1 for i in range(1, len(series[s])) if series[s][i][1] < series[s][i - 1][1])
            print("  %-10s %3d accepted observations, %d monotonicity violations"
                  % (s, len(series[s]), viol))
    return series, log


# --------------------------------------------------------------------------
# increments / artifact screen
# --------------------------------------------------------------------------
def increments(series_slot):
    """[(t0, t1, ndays, count)] between consecutive accepted observations."""
    out = []
    for (d0, v0), (d1, v1) in zip(series_slot, series_slot[1:]):
        n = (d1 - d0).days
        out.append((d0, d1, n, v1 - v0))
    return out


def outlier_scan(inc, label, half=4, ratio_thr=3.0, excess_thr=100.0):
    print("\n  outlier scan (%s): step rate > %.1fx the +/-%dd local median AND excess > %d"
          % (label, ratio_thr, half, excess_thr))
    flags = []
    rates = [(d1, c / n) for d0, d1, n, c in inc]
    for i, (d0, d1, n, c) in enumerate(inc):
        loc = [r for dd, r in rates
               if dd != d1 and abs((dd - d1).days) <= half]
        if len(loc) < 3:
            continue
        med = float(np.median(loc))
        rate = c / n
        excess = c - med * n
        if med > 0 and rate > ratio_thr * med and excess > excess_thr:
            flags.append((d0, d1, c, med, excess, rate / med))
            print("    FLAG %s -> %s  +%d over %dd (rate %.1f/d) vs local median %.1f/d "
                  "=> ratio %.2f, excess %+.0f" % (d0, d1, c, n, rate, med, rate / med, excess))
    if not flags:
        print("    (none)")
    return flags


def despike(inc, flags, local_median_rate):
    """Replace a flagged step's count by the local median rate x its length."""
    fl = {(f[0], f[1]) for f in flags}
    out = []
    for d0, d1, n, c in inc:
        if (d0, d1) in fl:
            out.append((d0, d1, n, local_median_rate[(d0, d1)] * n))
        else:
            out.append((d0, d1, n, float(c)))
    return out


# --------------------------------------------------------------------------
# interval-censored growth fit
# --------------------------------------------------------------------------
def ic_fit(inc, anchor: dt.date, window_days: int, end: dt.date | None = None):
    """Fit i(t) = exp(a + b*(t - anchor)) to interval-censored increments by
    quasi-Poisson MLE.  Each increment over (t0, t1] has mean equal to the exact
    integral of i over that interval.  `end` is the latest observation date the
    fit may use (default: the anchor).  Returns
    (level_at_anchor, r, se_r, n, dispersion)."""
    if end is None:
        end = anchor
    use = [(d0, d1, n, c) for d0, d1, n, c in inc
           if (anchor - d0).days < window_days and d1 <= end and c is not None]
    if len(use) < 3:
        return None
    x0 = np.array([(d0 - anchor).days for d0, d1, n, c in use], float)
    x1 = np.array([(d1 - anchor).days for d0, d1, n, c in use], float)
    y = np.array([c for d0, d1, n, c in use], float)

    def negll(p):
        a, b = p
        if abs(b) < 1e-9:
            mu = np.exp(a) * (x1 - x0)
        else:
            mu = np.exp(a) * (np.exp(b * x1) - np.exp(b * x0)) / b
        mu = np.clip(mu, 1e-9, None)
        return float(np.sum(mu - y * np.log(mu)))

    from scipy.optimize import minimize
    best = None
    for b0 in (-0.05, -0.02, 0.0, 0.02, 0.05):
        res = minimize(negll, x0=[math.log(max(y.sum() / max((x1 - x0).sum(), 1e-9), 1e-6)), b0],
                       method="Nelder-Mead",
                       options={"xatol": 1e-9, "fatol": 1e-11, "maxiter": 20000})
        if best is None or res.fun < best.fun:
            best = res
    a, b = best.x

    # quasi-Poisson standard error: Poisson information x Pearson dispersion
    def mu_of(a, b):
        if abs(b) < 1e-9:
            return np.exp(a) * (x1 - x0)
        return np.exp(a) * (np.exp(b * x1) - np.exp(b * x0)) / b

    mu = np.clip(mu_of(a, b), 1e-9, None)
    dof = max(len(y) - 2, 1)
    phi = float(np.sum((y - mu) ** 2 / mu) / dof)
    h = 1e-5
    Hs = np.zeros((2, 2))
    for i in range(2):
        for j in range(2):
            p = np.array([a, b], float)
            def f(pp):
                return negll(pp)
            e_i = np.zeros(2); e_i[i] = h
            e_j = np.zeros(2); e_j[j] = h
            Hs[i, j] = (f(p + e_i + e_j) - f(p + e_i - e_j)
                        - f(p - e_i + e_j) + f(p - e_i - e_j)) / (4 * h * h)
    try:
        cov = np.linalg.inv(Hs) * phi
        se_b = float(math.sqrt(max(cov[1, 1], 0.0)))
    except np.linalg.LinAlgError:
        se_b = float("nan")
    return math.exp(a), b, se_b, len(y), phi


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------
def main():
    rows = load_drc()
    meta = load_meta()
    scr = scraper_dates(meta)
    mh = mirror_latest(meta)

    print("#" * 92)
    print("# DRC evidence  --  forecast_date %s" % FORECAST_DATE)
    print("#" * 92)
    print("rows in file: %d, %s .. %s" % (len(rows), rows[0]["date"], rows[-1]["date"]))
    print("authoritative GitHub-mirror head per indicator:")
    for s in SLOTS:
        print("   %-10s %s -> %s" % (s, mh[s][0], mh[s][1]))
    print("scraper-fallback dates (%d): %s" % (len(scr), ", ".join(str(d) for d in sorted(scr))))

    series, log = repair(rows, scr)

    # ---- anchor -----------------------------------------------------------
    both = sorted(set(dict(series[C]).keys()) & set(dict(series[D]).keys()) - scr)
    anchor_date = both[-1]
    cd, dd = dict(series[C]), dict(series[D])
    anchor_cases, anchor_deaths = int(cd[anchor_date]), int(dd[anchor_date])
    print("\nANCHOR = newest date where BOTH cumulative confirmed columns come from")
    print("         the mirror at their stored labels:")
    print("   %s   cases %d   deaths %d   naive cumulative CFR %.4f"
          % (anchor_date, anchor_cases, anchor_deaths, anchor_deaths / anchor_cases))
    rec_at = dict(series[R]).get(anchor_date)
    if rec_at:
        print("   recovered %d  ->  CFR among RESOLVED cases %.4f"
              % (rec_at, anchor_deaths / (anchor_deaths + rec_at)))

    post_c = [(d, v) for d, v in series[C] if d > anchor_date]
    post_d = [(d, v) for d, v in series[D] if d > anchor_date]
    floor_c = int(post_c[-1][1]) if post_c else anchor_cases
    floor_d = int(post_d[-1][1]) if post_d else anchor_deaths
    print("   already-reported post-anchor figures used as HARD FLOORS:")
    print("      cases  %d  (%s)" % (floor_c, post_c[-1][0] if post_c else anchor_date))
    print("      deaths %d  (%s)" % (floor_d, post_d[-1][0] if post_d else anchor_date))

    # ---- recent ledger ----------------------------------------------------
    print("\nRECENT LEDGER (repaired; 'scr' = INSP grid scraper, else GitHub mirror)")
    print("%-12s %8s %8s %8s %8s %6s" % ("date", "cases", "deaths", "recov", "isol", "src"))
    for r in rows:
        if r["date"] < dt.date(2026, 8, 8):
            continue
        t = r["date"]
        cv = cd.get(t); dv = dd.get(t); rv = dict(series[R]).get(t)
        print("%-12s %8s %8s %8s %8s %6s" % (
            t,
            "%d" % cv if cv is not None else "-",
            "%d" % dv if dv is not None else "-",
            "%d" % rv if rv is not None else "-",
            "%d" % r["isolation"] if r["isolation"] is not None else "-",
            "scr" if t in scr else "mir"))

    inc_c = increments(series[C])
    inc_d = increments(series[D])
    inc_r = increments(series[R])

    print("\nDAILY-EQUIVALENT STEP RATES since 2026-08-08")
    print("%-24s %9s   %-24s %9s" % ("cases interval", "per day", "deaths interval", "per day"))
    rc = [(d0, d1, n, c) for d0, d1, n, c in inc_c if d0 >= dt.date(2026, 8, 8)]
    rd = [(d0, d1, n, c) for d0, d1, n, c in inc_d if d0 >= dt.date(2026, 8, 8)]
    for i in range(max(len(rc), len(rd))):
        a = ("%s->%s (%dd)" % (rc[i][0], rc[i][1], rc[i][2]), "%.2f" % (rc[i][3] / rc[i][2])) if i < len(rc) else ("", "")
        b = ("%s->%s (%dd)" % (rd[i][0], rd[i][1], rd[i][2]), "%.2f" % (rd[i][3] / rd[i][2])) if i < len(rd) else ("", "")
        print("%-24s %9s   %-24s %9s" % (a[0], a[1], b[0], b[1]))

    # ---- artifact screen --------------------------------------------------
    print("\nARTIFACT SCREEN")
    fc = outlier_scan(inc_c, "cases")
    fd = outlier_scan(inc_d, "deaths")

    lm_c, lm_d = {}, {}
    for inc, flags, lm in ((inc_c, fc, lm_c), (inc_d, fd, lm_d)):
        rates = [(d1, c / n) for d0, d1, n, c in inc]
        for d0, d1, n, c in inc:
            loc = [r for dd2, r in rates if dd2 != d1 and abs((dd2 - d1).days) <= 4]
            lm[(d0, d1)] = float(np.median(loc)) if loc else c / n
    dsc = despike(inc_c, fc, lm_c)
    dsd = despike(inc_d, fd, lm_d)
    if fc:
        last = max(f[1] for f in fc)
        print("    dump-free days since the last flagged step: %d" % (anchor_date - last).days)

    print("\n  reporting holes (>1 day between accepted cases observations), last 40 days:")
    holes = [(d0, d1, n) for d0, d1, n, _ in inc_c if n > 1 and (anchor_date - d1).days <= 40]
    for d0, d1, n in holes:
        print("    %s -> %s : %d days" % (d0, d1, n))
    print("    total: %d gap-steps in the last 40 days" % len(holes))

    # ---- growth -----------------------------------------------------------
    print("\nGROWTH: interval-censored quasi-Poisson fit i(t)=exp(a+b t), de-spiked,")
    print("        windows ending at the anchor %s" % anchor_date)
    print("%-10s | %-38s | %-38s" % ("window", "cases: level@anchor, r (se), x/wk",
                                     "deaths: level@anchor, r (se), x/wk"))
    growth = {}
    for w in (8, 10, 12, 14, 18, 21, 28, 35, 42):
        a = ic_fit(dsc, anchor_date, w)
        b = ic_fit(dsd, anchor_date, w)
        if a is None or b is None:
            continue
        growth[w] = (a, b)
        print("last %2dd   | %7.2f/d, r=%+.4f (%.4f), x%.3f | %7.2f/d, r=%+.4f (%.4f), x%.3f"
              % (w, a[0], a[1], a[2], math.exp(7 * a[1]),
                 b[0], b[1], b[2], math.exp(7 * b[1])))

    # ---- matched blocks ---------------------------------------------------
    print("\nCROSS-CHECK 1 - matched clean blocks bounded by reported cumulative values")

    def block_rate(slot_series, d0, d1):
        m = dict(slot_series)
        if d0 in m and d1 in m:
            return (m[d1] - m[d0]) / (d1 - d0).days
        return None

    for lbl, sl in (("cases", series[C]), ("deaths", series[D]), ("recovered", series[R])):
        m = dict(sl)
        ds = sorted(m)
        print("  %s:" % lbl)
        for span in (6, 7):
            pairs = []
            end = ds[-1]
            for k in (0, 1):
                b_end = end - dt.timedelta(days=span * k)
                b_start = b_end - dt.timedelta(days=span)
                if b_end in m and b_start in m:
                    pairs.append((b_start, b_end, (m[b_end] - m[b_start]) / span))
            if len(pairs) == 2:
                new, old = pairs[0], pairs[1]
                ratio = new[2] / old[2] if old[2] else float("nan")
                print("    %dd blocks  %s->%s %6.2f/d   %s->%s %6.2f/d   ratio %.3f  "
                      "=> r=%+.4f/d (x%.3f/wk)"
                      % (span, old[0], old[1], old[2], new[0], new[1], new[2],
                         ratio, math.log(ratio) / span, math.exp(7 * math.log(ratio) / span)))

    # ---- weekly totals ----------------------------------------------------
    print("\nCROSS-CHECK 2 - weekly totals, week ending SUNDAY (linear interpolation only")
    print("                between bracketing accepted observations; * = interpolated endpoint)")

    def value_at(slot_series, t):
        m = dict(slot_series)
        if t in m:
            return m[t], False
        ds = sorted(m)
        bef = [d for d in ds if d < t]
        aft = [d for d in ds if d > t]
        if not bef or not aft:
            return None, True
        d0, d1 = bef[-1], aft[0]
        f = (t - d0).days / (d1 - d0).days
        return m[d0] + f * (m[d1] - m[d0]), True

    sundays = []
    t = dt.date(2026, 6, 28)
    while t <= dt.date(2026, 8, 30):
        sundays.append(t)
        t += dt.timedelta(days=7)
    prev_c = prev_d = None
    weekly = []
    for s_end in sundays:
        vc, ic_ = value_at(series[C], s_end)
        vd, id_ = value_at(series[D], s_end)
        if vc is None or vd is None:
            continue
        if prev_c is not None:
            wc, wd = vc - prev_c, vd - prev_d
            weekly.append((s_end, wc, wd))
            print("    wk end %s  cases %6.1f%s   deaths %6.1f%s   incremental CFR %.3f"
                  % (s_end, wc, "*" if ic_ else " ", wd, "*" if id_ else " ",
                     wd / wc if wc else float("nan")))
        prev_c, prev_d = vc, vd
    print("    weekly case ratios: " + "  ".join(
        "%s x%.3f" % (weekly[i][0], weekly[i][1] / weekly[i - 1][1])
        for i in range(1, len(weekly))))
    print("    weekly death ratios: " + "  ".join(
        "%s x%.3f" % (weekly[i][0], weekly[i][2] / weekly[i - 1][2])
        for i in range(1, len(weekly))))

    # ---- other flows ------------------------------------------------------
    print("\nCROSS-CHECK 3 - the other reported flows")
    iso = [(r["date"], r["isolation"]) for r in rows if r["isolation"] is not None]
    print("    suspected in isolation (stock), last 12 readings:")
    print("      " + "  ".join("%s:%d" % (d, v) for d, v in iso[-12:]))
    print("      series max = %d on %s" % (max(v for _, v in iso),
                                           max(iso, key=lambda kv: kv[1])[0]))
    ui = [(r["date"], r["under_investigation"]) for r in rows if r["under_investigation"] is not None]
    print("    suspected under investigation (backlog): last reading %d on %s (%d days stale)"
          % (ui[-1][1], ui[-1][0], (anchor_date - ui[-1][0]).days))

    # ---- level ------------------------------------------------------------
    print("\nANCHOR INCIDENCE LEVEL I0 - candidate reads of the daily confirmed-case rate")
    cands = []
    mC = dict(series[C])
    dsC = sorted(mC)
    for d0 in dsC:
        for d1 in dsC:
            n = (d1 - d0).days
            if 2 <= n <= 12 and d1 >= anchor_date - dt.timedelta(days=2):
                cands.append((d0, d1, n, (mC[d1] - mC[d0]) / n))
    cands.sort(key=lambda x: x[3])
    for d0, d1, n, r in cands:
        print("    %s -> %s (%2dd)  %6.2f/day" % (d0, d1, n, r))
    print("    median of these reads: %.2f/day" % np.median([c[3] for c in cands]))
    for w in (10, 14, 21, 28):
        if w in growth:
            print("    interval-censored %2dd fit, level @ anchor: %6.2f/day" % (w, growth[w][0][0]))

    print("\n  same for deaths:")
    dcands = []
    mD = dict(series[D])
    dsD = sorted(mD)
    for d0 in dsD:
        for d1 in dsD:
            n = (d1 - d0).days
            if 2 <= n <= 12 and d1 >= anchor_date - dt.timedelta(days=1):
                dcands.append((d0, d1, n, (mD[d1] - mD[d0]) / n))
    dcands.sort(key=lambda x: x[3])
    for d0, d1, n, r in dcands:
        print("    %s -> %s (%2dd)  %6.2f/day" % (d0, d1, n, r))
    print("    median of these reads: %.2f/day" % np.median([c[3] for c in dcands]))

    # ---- CFR --------------------------------------------------------------
    print("\nCFR - de-spiked incremental reads over clean endpoint-bounded windows")
    reads = []
    for d0 in dsC:
        for d1 in dsC:
            n = (d1 - d0).days
            if not (5 <= n <= 18 and d1 >= anchor_date - dt.timedelta(days=1)):
                continue
            v0, i0 = value_at(series[D], d0)
            v1, i1 = value_at(series[D], d1)
            if v0 is None or v1 is None:
                continue
            dc = mC[d1] - mC[d0]
            if dc <= 0:
                continue
            if any(f[0] >= d0 and f[1] <= d1 for f in fc):
                continue
            reads.append((d0, d1, (v1 - v0) / dc, i0 or i1))
    for d0, d1, v, interp in sorted(reads, key=lambda x: x[2]):
        print("    %s -> %s  %.4f%s" % (d0, d1, v, "  (interpolated death endpoint)" if interp else ""))
    cfr_mean = float(np.mean([r[2] for r in reads]))
    print("    mean of %d endpoint reads: %.4f   median %.4f"
          % (len(reads), cfr_mean, float(np.median([r[2] for r in reads]))))
    print("    naive cumulative CFR @ anchor: %d/%d = %.4f"
          % (anchor_deaths, anchor_cases, anchor_deaths / anchor_cases))
    if rec_at:
        print("    CFR among RESOLVED @ anchor:  %d/(%d+%d) = %.4f"
              % (anchor_deaths, anchor_deaths, int(rec_at), anchor_deaths / (anchor_deaths + rec_at)))

    # ---- lag --------------------------------------------------------------
    print("\n  case->death lag: correlation of log weekly deaths with log weekly cases")
    wc = np.array([w[1] for w in weekly], float)
    wd = np.array([w[2] for w in weekly], float)
    for lag in (0, 1, 2):
        if lag == 0:
            x, y = wc, wd
        else:
            x, y = wc[:-lag], wd[lag:]
        if len(x) < 3:
            continue
        cc = float(np.corrcoef(np.log(x), np.log(y))[0, 1])
        print("      lag %d wk: corr %.4f   pooled incremental CFR %.4f"
              % (lag, cc, float(y.sum() / x.sum())))

    # ---- dispersion -------------------------------------------------------
    print("\nDISPERSION of genuinely observed consecutive-day steps (var/mean -> NB k_daily)")
    for lbl, inc in (("cases", dsc), ("deaths", dsd)):
        for w in (14, 21, 28):
            one = [c for d0, d1, n, c in inc if n == 1 and (anchor_date - d1).days <= w]
            if len(one) < 5:
                continue
            m, v = float(np.mean(one)), float(np.var(one, ddof=1))
            k = m / (v / m - 1.0) if v > m else float("inf")
            print("    %-7s last %2dd: n=%2d mean %.2f var %.2f  var/mean %.2f  k_daily %.2f"
                  % (lbl, w, len(one), m, v, v / m, k))

    # ---- staleness --------------------------------------------------------
    print("\nREPORTING STALENESS - age of the newest usable CASES record, per calendar day")
    obs = sorted(dict(series[C]).keys())
    ages = []
    t = anchor_date - dt.timedelta(days=41)
    while t <= dt.date(2026, 8, 30):
        prev = [d for d in obs if d <= t]
        if prev:
            ages.append((t, (t - prev[-1]).days))
        t += dt.timedelta(days=1)
    hist = {}
    for _, a in ages:
        hist[a] = hist.get(a, 0) + 1
    n = len(ages)
    print("    over the last %d calendar days: %s   mean %.3f d"
          % (n, " ".join("age %d: %.3f" % (a, c / n) for a, c in sorted(hist.items())),
             float(np.mean([a for _, a in ages]))))
    sun = [(d, a) for d, a in ages if d.weekday() == 6]
    print("    Sundays specifically: %s" % " ".join("%s:%d" % (d, a) for d, a in sun))

    # ---- back-test --------------------------------------------------------
    print("\n" + "#" * 92)
    print("# BACK-TEST of forecasts/numbers/2026-08-25_full.csv  (+1 horizon 2026-08-30)")
    print("#" * 92)
    prev_csv = os.path.join(ROOT, "forecasts", "numbers", "2026-08-25_full.csv")
    with open(prev_csv, newline="", encoding="utf-8") as fh:
        prev = list(csv.DictReader(fh))
    d30_c, _ = value_at(series[C], dt.date(2026, 8, 30))
    d30_d, interp_d = value_at(series[D], dt.date(2026, 8, 30))
    if d30_d is None:      # extrapolate deaths to 08-30 at the trailing clean rate
        m = dict(series[D])
        last = sorted(m)[-1]
        base = sorted(m)[-7]
        rate = (m[last] - m[base]) / (last - base).days
        d30_d = m[last] + rate * (dt.date(2026, 8, 30) - last).days
        print("  deaths at 2026-08-30 not reported; nowcast at the trailing %.2f/day rate"
              " from %s (%d) -> %.1f" % (rate, last, m[last], d30_d))
    for row in prev:
        if row["country"] != "DRC" or row["horizon"] != "+1" or row["type"] != "cumulative":
            continue
        act = d30_c if row["metric"] == "cases" else d30_d
        med = float(row["median"])
        inside50 = float(row["lo50"]) <= act <= float(row["hi50"])
        inside90 = float(row["lo90"]) <= act <= float(row["hi90"])
        print("  %-6s cum @ 2026-08-30  median %s [%s-%s] (%s-%s)  actual %.0f  err %+.0f (%+.1f%%)"
              "  50%%:%s 90%%:%s"
              % (row["metric"], row["median"], row["lo50"], row["hi50"], row["lo90"], row["hi90"],
                 act, act - med, 100 * (act - med) / med, "IN" if inside50 else "OUT",
                 "IN" if inside90 else "OUT"))
    for row in prev:
        if row["country"] != "DRC" or row["horizon"] != "+1" or row["type"] != "new":
            continue
        base = anchor_cases if row["metric"] == "cases" else anchor_deaths
        prev_anchor = 5375.0 if row["metric"] == "cases" else 2557.0
        act = (d30_c if row["metric"] == "cases" else d30_d) - prev_anchor
        med = float(row["median"])
        print("  %-6s new  (10d window)  forecast %s   realised %.0f   realised/forecast %.3f"
              % (row["metric"], row["median"], act, act / med))

    # ---- Uganda -----------------------------------------------------------
    print("\n" + "#" * 92)
    print("# UGANDA evidence")
    print("#" * 92)
    with open(UG_CASES, newline="", encoding="utf-8") as fh:
        ug = [(_d(r["date"]), int(r["new_confirmed_cases"]), int(r["cumulative_confirmed_cases"]))
              for r in csv.DictReader(fh)]
    with open(UG_SNAP, newline="", encoding="utf-8") as fh:
        snaps = list(csv.DictReader(fh))
    with open(UG_META, encoding="utf-8") as fh:
        ugm = json.load(fh)
    last_case = max(d for d, n, _ in ug if n > 0)
    ug_anchor = ug[-1][0]
    print("  case series %s .. %s (%d rows); cumulative %d" % (ug[0][0], ug[-1][0], len(ug), ug[-1][2]))
    print("  last date with a NEW confirmed case: %s  (%d days before forecast_date)"
          % (last_case, (FORECAST_DATE - last_case).days))
    print("  consecutive zero-case reporting days to the end of the series: %d"
          % sum(1 for d, n, _ in ug if d > last_case))
    print("  42-day rule: %s + 42d = %s (%d days ago)"
          % (last_case, last_case + dt.timedelta(days=42),
             (FORECAST_DATE - (last_case + dt.timedelta(days=42))).days))
    print("  snapshot at %s:" % snaps[-1]["date"])
    for k, v in snaps[-1].items():
        if k != "date":
            prevv = snaps[-2].get(k)
            mark = "" if prevv == v else "   (was %s at %s)" % (prevv, snaps[-2]["date"])
            print("     %-34s %s%s" % (k, v, mark))
    print("  metadata: dashboard_as_of_date=%s  updated_relative=%r"
          % (ugm["dashboard_as_of_date"], ugm["dashboard_updated_relative"]))

    print("\n  importation hazard calibration (DRC reported confirmed cases as exposure)")
    ph1_end = last_case
    c_start, _ = value_at(series[C], dt.date(2026, 5, 14))
    c_ph1, _ = value_at(series[C], ph1_end)
    c_anchor = anchor_cases
    ug_ph1 = ug[-1][2] - 0  # all 20 confirmed occurred on/before 2026-06-21
    print("    phase 1 (pre-hardening) 2026-05-14 -> %s : DRC +%.0f confirmed, Uganda +%d"
          % (ph1_end, c_ph1 - c_start, ug_ph1))
    print("      rate per source case = %.5f" % (ug_ph1 / (c_ph1 - c_start)))
    expo2 = c_anchor - c_ph1
    print("    phase 2 (hardened)      %s -> %s : DRC +%.0f confirmed, Uganda +0"
          % (ph1_end, anchor_date, expo2))
    print("      Jeffreys Gamma(0.5, %.0f): mean %.4e  median %.4e  95th %.4e"
          % (expo2, 0.5 / expo2, __import__("scipy.stats", fromlist=["gamma"]).gamma.ppf(
              0.5, 0.5, scale=1.0 / expo2),
             __import__("scipy.stats", fromlist=["gamma"]).gamma.ppf(0.95, 0.5, scale=1.0 / expo2)))
    print("      rule of three 3/%0.f = %.4e" % (expo2, 3.0 / expo2))
    print("      phase-1 rate applied to phase-2 exposure would predict %.1f importations; 0 occurred"
          % (ug_ph1 / (c_ph1 - c_start) * expo2))

    # ---- horizons ---------------------------------------------------------
    print("\n" + "#" * 92)
    print("# HORIZONS")
    print("#" * 92)
    h = FORECAST_DATE
    while h.weekday() != 6:
        h += dt.timedelta(days=1)
    for k in range(1, 5):
        hd = h + dt.timedelta(days=7 * (k - 1))
        print("  +%d  %s (%s)  days_from_anchor: DRC %d, Uganda %d"
              % (k, hd, hd.strftime("%A"), (hd - anchor_date).days, (hd - ug_anchor).days))

    return dict(series=series, anchor_date=anchor_date, anchor_cases=anchor_cases,
                anchor_deaths=anchor_deaths, floor_c=floor_c, floor_d=floor_d)


if __name__ == "__main__":
    main()
