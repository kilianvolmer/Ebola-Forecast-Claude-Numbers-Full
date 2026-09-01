#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Supplementary growth reads for the 2026-09-01 forecast.

The main diagnostics module fits growth on windows that END AT THE ANCHOR
(2026-08-28), which discards the two post-anchor observations the feed has
already published (cases 6,100 at 2026-08-30; deaths 2,911 at 2026-08-29).
Those are legitimate *evidence* even though they are not the anchor, so this
module refits with the window running to the last accepted observation, and
adds a leave-one-out robustness check and a day-of-week screen.

Run:  python3 scripts/numbers_forecast_growth_2026-09-01.py
"""

from __future__ import annotations

import datetime as dt
import math
import os
import importlib.util

import numpy as np

_DIAG = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "numbers_forecast_diagnostics_2026-09-01.py")
_spec = importlib.util.spec_from_file_location("nf_diag_20260901", _DIAG)
diag = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(diag)

load_drc, load_meta, scraper_dates = diag.load_drc, diag.load_meta, diag.scraper_dates
repair, increments, outlier_scan = diag.repair, diag.increments, diag.outlier_scan
despike, ic_fit = diag.despike, diag.ic_fit
C, D, R = diag.C, diag.D, diag.R

ANCHOR = dt.date(2026, 8, 28)


def main():
    rows = load_drc()
    meta = load_meta()
    scr = scraper_dates(meta)
    series, _ = repair(rows, scr, verbose=False)

    inc_c = increments(series[C])
    inc_d = increments(series[D])
    fc = outlier_scan(inc_c, "cases")
    fd = outlier_scan(inc_d, "deaths")
    lm_c, lm_d = {}, {}
    for inc, lm in ((inc_c, lm_c), (inc_d, lm_d)):
        rates = [(d1, c / n) for d0, d1, n, c in inc]
        for d0, d1, n, c in inc:
            loc = [r for dd, r in rates if dd != d1 and abs((dd - d1).days) <= 4]
            lm[(d0, d1)] = float(np.median(loc)) if loc else c / n
    dsc = despike(inc_c, fc, lm_c)
    dsd = despike(inc_d, fd, lm_d)

    last_c = series[C][-1][0]
    last_d = series[D][-1][0]
    print("last accepted CASES observation  %s = %d" % (last_c, series[C][-1][1]))
    print("last accepted DEATHS observation %s = %d" % (last_d, series[D][-1][1]))

    print("\nGROWTH refit with the window running to the LAST OBSERVATION")
    print("(level is still reported at the anchor %s)" % ANCHOR)
    print("%-12s | %-40s | %-40s" % ("window", "cases: level@anchor, r (se), x/wk",
                                     "deaths: level@anchor, r (se), x/wk"))
    for w in (8, 10, 12, 14, 16, 18, 21, 24, 28, 35):
        a = ic_fit(dsc, ANCHOR, w, end=last_c)
        b = ic_fit(dsd, ANCHOR, w, end=last_d)
        if a is None or b is None:
            continue
        print("last %2dd     | %7.2f/d, r=%+.4f (%.4f), x%.3f   | %7.2f/d, r=%+.4f (%.4f), x%.3f"
              % (w, a[0], a[1], a[2], math.exp(7 * a[1]),
                 b[0], b[1], b[2], math.exp(7 * b[1])))

    print("\nJOINT read: cases and deaths pooled by inverse-variance on r")
    for w in (12, 14, 16, 18, 21):
        a = ic_fit(dsc, ANCHOR, w, end=last_c)
        b = ic_fit(dsd, ANCHOR, w, end=last_d)
        if a is None or b is None:
            continue
        wa, wb = 1 / a[2] ** 2, 1 / b[2] ** 2
        rp = (a[1] * wa + b[1] * wb) / (wa + wb)
        sp = math.sqrt(1 / (wa + wb))
        print("   last %2dd  pooled r = %+.4f (%.4f)/d   x%.3f/wk" % (w, rp, sp, math.exp(7 * rp)))

    print("\nLEAVE-ONE-OUT on the 16-day cases fit (drop each increment in turn)")
    base = ic_fit(dsc, ANCHOR, 16, end=last_c)
    use = [s for s in dsc if (ANCHOR - s[0]).days < 16 and s[1] <= last_c]
    print("   full fit: level %.2f/d  r=%+.5f" % (base[0], base[1]))
    lo, hi = base[1], base[1]
    for i in range(len(use)):
        sub = use[:i] + use[i + 1:]
        f = ic_fit(sub, ANCHOR, 999, end=last_c)
        if f is None:
            continue
        lo, hi = min(lo, f[1]), max(hi, f[1])
        print("   drop %s->%s (+%.0f): level %.2f/d  r=%+.5f"
              % (use[i][0], use[i][1], use[i][3], f[0], f[1]))
    print("   leave-one-out range of r: %+.5f .. %+.5f" % (lo, hi))

    print("\nDAY-OF-WEEK screen on single-day CASE steps since 2026-07-30")
    dow = {}
    for d0, d1, n, c in inc_c:
        if n == 1 and d0 >= dt.date(2026, 7, 30):
            dow.setdefault(d1.weekday(), []).append(c)
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    allv = [v for vs in dow.values() for v in vs]
    gm = float(np.mean(allv))
    for k in range(7):
        vs = dow.get(k, [])
        if vs:
            print("   %s n=%d mean %6.1f  ratio to overall mean %.2f"
                  % (names[k], len(vs), float(np.mean(vs)), float(np.mean(vs)) / gm))
        else:
            print("   %s n=0" % names[k])
    print("   overall mean of single-day steps: %.1f" % gm)

    print("\nWEEKLY TOTALS to week ending 2026-08-30, de-spiked, cases and deaths")
    print("(deaths at 2026-08-30 nowcast from 2026-08-29 at the trailing 6-day rate)")

    def val(sl, t, extrapolate=False):
        m = dict(sl)
        if t in m:
            return m[t], ""
        ds = sorted(m)
        bef = [d for d in ds if d < t]
        aft = [d for d in ds if d > t]
        if bef and aft:
            d0, d1 = bef[-1], aft[0]
            f = (t - d0).days / (d1 - d0).days
            return m[d0] + f * (m[d1] - m[d0]), "*"
        if bef and extrapolate:
            d1 = bef[-1]
            d0 = [d for d in ds if (d1 - d).days >= 6][-1]
            rate = (m[d1] - m[d0]) / (d1 - d0).days
            return m[d1] + rate * (t - d1).days, "^"
        return None, ""

    sundays = [dt.date(2026, 7, 5) + dt.timedelta(days=7 * k) for k in range(9)]
    prev = None
    hist = []
    for s in sundays:
        vc, mc = val(series[C], s, True)
        vd, md = val(series[D], s, True)
        if vc is None or vd is None:
            continue
        if prev:
            wc, wd = vc - prev[0], vd - prev[1]
            # de-spike the 2026-07-22 dump out of the week ending 2026-07-26
            if s == dt.date(2026, 7, 26):
                wc -= 296.0
                wd -= 199.0
            hist.append((s, wc, wd))
            print("   wk end %s  cases %6.1f%-1s  deaths %6.1f%-1s  incremental CFR %.3f"
                  % (s, wc, mc, wd, md, wd / wc))
        prev = (vc, vd)
    print("   weekly case ratios : " + "  ".join("x%.3f" % (hist[i][1] / hist[i - 1][1])
                                                 for i in range(1, len(hist))))
    print("   weekly death ratios: " + "  ".join("x%.3f" % (hist[i][2] / hist[i - 1][2])
                                                 for i in range(1, len(hist))))
    for k in (2, 3):
        rc = (hist[-1][1] / hist[-1 - k][1]) ** (1 / k)
        rd = (hist[-1][2] / hist[-1 - k][2]) ** (1 / k)
        print("   last %d weeks geometric mean: cases x%.4f/wk (r=%+.5f/d)   "
              "deaths x%.4f/wk (r=%+.5f/d)"
              % (k, rc, math.log(rc) / 7, rd, math.log(rd) / 7))

    print("\nR SANITY CHECK  (gamma generation interval, mean 15.3 d, sd 9.3 d)")
    a_sh = (15.3 / 9.3) ** 2
    b_rt = 15.3 / (9.3 ** 2)
    print("   shape a = (mu/sigma)^2 = %.4f ; rate b = mu/sigma^2 = %.5f /d" % (a_sh, b_rt))
    for r in (-0.030, -0.024, -0.020, -0.016, -0.012, -0.008, -0.004, 0.0, +0.005, +0.010):
        print("   r = %+.4f/d  ->  R = (1 + r/b)^a = %.3f" % (r, (1 + r / b_rt) ** a_sh))


if __name__ == "__main__":
    main()
