#!/usr/bin/env python3
"""
Turning-point / regime-change evidence base for the 2026 Bundibugyo EVD outbreak
(DR Congo + cross-border Uganda).  forecast_date = 2026-08-04.

Inputs (repository only -- no web figures):
  data/processed/DRC_numerical_data_daily.csv           (through 2026-08-02)
  data/processed/uganda/numerical_data_uganda_cases.csv (through 2026-07-28)
  data/processed/uganda/numerical_data_uganda_numerical_values.csv

Methods (sources cited in reasoning/2026-08-04_turning-point-forecast-full.md):
  * exponential growth rate r by OLS on log(trailing 7-day incidence); doubling
    time ln2/r
  * R from r for a gamma generation interval, Wallinga & Lipsitch (Proc R Soc B
    2007):  R = (1 + r/b)^a
  * instantaneous Rt via the Cori et al. (AJE 2013) renewal equation, gamma
    serial interval mean 15.3 d / sd 9.3 d (WHO Ebola Response Team, NEJM 2014),
    14-day sliding window, Gamma(1,5) prior
  * generalized growth model deceleration parameter p (Viboud, Simonsen &
    Chowell, Epidemics 2016) fitted by grid search on the last 21 days
  * binary-segmentation change-point search on log(trailing 7-day incidence)
  * de-spiking of the 2026-07-22 batch reclassification, with a sensitivity
    sweep over the assumed excess

Prints a text evidence dump; no files written, no plotting.
"""
import csv
import math
import datetime as dt
from pathlib import Path

import numpy as np

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DRC = ROOT / "data/processed/DRC_numerical_data_daily.csv"
UGC = ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv"
UGN = ROOT / "data/processed/uganda/numerical_data_uganda_numerical_values.csv"

D = lambda s: dt.date.fromisoformat(s)

# ---------------------------------------------------------------- generation interval
SI_MEAN, SI_SD = 15.3, 9.3            # WHO Ebola Response Team, NEJM 2014
SI_SHAPE = (SI_MEAN / SI_SD) ** 2     # a
SI_RATE = SI_MEAN / SI_SD ** 2        # b


def gamma_cdf(x, a, b):
    """Regularised lower incomplete gamma P(a, b*x) via series/CF (no scipy dep)."""
    if x <= 0:
        return 0.0
    z = b * x
    if z < a + 1:
        # series
        term = 1.0 / a
        s = term
        n = 0
        while n < 1000:
            n += 1
            term *= z / (a + n)
            s += term
            if abs(term) < abs(s) * 1e-14:
                break
        return s * math.exp(-z + a * math.log(z) - math.lgamma(a))
    # continued fraction for Q
    tiny = 1e-300
    bb = z + 1 - a
    c = 1 / tiny
    d = 1 / bb
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        bb += 2
        d = an * d + bb
        if abs(d) < tiny:
            d = tiny
        c = bb + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1 / d
        de = d * c
        h *= de
        if abs(de - 1) < 1e-14:
            break
    q = math.exp(-z + a * math.log(z) - math.lgamma(a)) * h
    return 1 - q


def discretise_si(kmax=45):
    """Discrete SI probability mass on days 1..kmax (Cori et al. discretisation)."""
    w = np.zeros(kmax + 1)
    for k in range(1, kmax + 1):
        w[k] = gamma_cdf(k + 0.5, SI_SHAPE, SI_RATE) - gamma_cdf(k - 0.5, SI_SHAPE, SI_RATE)
    w /= w.sum()
    return w


W_SI = discretise_si()


def R_from_r(r):
    """Wallinga & Lipsitch (2007) for a gamma GI."""
    base = 1 + r / SI_RATE
    if base <= 0:
        return float("nan")
    return base ** SI_SHAPE


# ---------------------------------------------------------------- loading
def load_drc():
    rows = []
    with open(DRC) as fh:
        for rec in csv.DictReader(fh):
            rows.append(rec)
    out = {}
    for rec in rows:
        d = D(rec["date"])
        out[d] = {k: (float(v) if v not in ("", None) else None) for k, v in rec.items()
                  if k not in ("nom", "date")}
    return out


def daily_from_cumulative(cum_by_date, col):
    """Daily increments; report gaps are spread evenly over the gap span."""
    dates = sorted(d for d in cum_by_date if cum_by_date[d].get(col) is not None)
    daily = {}
    for i in range(1, len(dates)):
        d0, d1 = dates[i - 1], dates[i]
        span = (d1 - d0).days
        inc = cum_by_date[d1][col] - cum_by_date[d0][col]
        per = inc / span
        for j in range(1, span + 1):
            daily[d0 + dt.timedelta(days=j)] = per
    return daily, dates


def series(daily, start, end):
    n = (end - start).days + 1
    return np.array([daily.get(start + dt.timedelta(days=i), 0.0) for i in range(n)])


# ---------------------------------------------------------------- analytics
def trailing(x, k=7):
    return np.array([x[max(0, i - k + 1):i + 1].sum() for i in range(len(x))])


def loglin_r(vals):
    """OLS slope of log(vals) vs day index -> r per day."""
    v = np.asarray(vals, float)
    m = v > 0
    if m.sum() < 3:
        return float("nan")
    t = np.arange(len(v))[m]
    y = np.log(v[m])
    A = np.vstack([t, np.ones_like(t)]).T
    slope, _ = np.linalg.lstsq(A, y, rcond=None)[0]
    return float(slope)


def cori_rt(inc, window=14, prior_a=1.0, prior_b=5.0):
    """Posterior-mean instantaneous Rt (Cori 2013) over a sliding window."""
    n = len(inc)
    out = np.full(n, np.nan)
    for t in range(n):
        lo = t - window + 1
        if lo < 1:
            continue
        num = inc[lo:t + 1].sum()
        den = 0.0
        for s in range(lo, t + 1):
            lam = sum(W_SI[k] * inc[s - k] for k in range(1, min(len(W_SI) - 1, s) + 1))
            den += lam
        if den <= 0:
            continue
        out[t] = (prior_a + num) / (1.0 / prior_b + den)
    return out


def binseg(logy, minseg=7):
    """Single change-point by exhaustive split minimising two-segment RSS."""
    n = len(logy)
    t = np.arange(n, dtype=float)

    def rss(a, b):
        tt, yy = t[a:b], logy[a:b]
        if len(tt) < 2:
            return 0.0, 0.0
        A = np.vstack([tt, np.ones_like(tt)]).T
        coef, res, *_ = np.linalg.lstsq(A, yy, rcond=None)
        pred = A @ coef
        return float(((yy - pred) ** 2).sum()), float(coef[0])

    tot, tot_slope = rss(0, n)
    best = None
    for cp in range(minseg, n - minseg + 1):
        r1, s1 = rss(0, cp)
        r2, s2 = rss(cp, n)
        if best is None or r1 + r2 < best[0]:
            best = (r1 + r2, cp, s1, s2)
    return tot, tot_slope, best


def ggm_p(inc, cum0):
    """Generalized growth model C'(t) = r * C(t)^p ; grid search on (r, p)."""
    y = np.asarray(inc, float)
    n = len(y)
    best = None
    for p in np.arange(0.05, 1.301, 0.01):
        # analytic C(t) for GGM: C(t) = ((1-p) r t + C0^(1-p))^(1/(1-p))
        for r in np.arange(0.01, 8.0, 0.01):
            if abs(1 - p) < 1e-9:
                C = cum0 * np.exp(r * np.arange(n + 1))
            else:
                base = (1 - p) * r * np.arange(n + 1) + cum0 ** (1 - p)
                if np.any(base <= 0):
                    continue
                C = base ** (1 / (1 - p))
            pred = np.diff(C)
            if np.any(pred <= 0):
                continue
            # Poisson deviance
            with np.errstate(divide="ignore", invalid="ignore"):
                dev = 2 * np.nansum(np.where(y > 0, y * np.log(y / pred), 0.0) - (y - pred))
            if best is None or dev < best[0]:
                best = (dev, r, p)
    return best


# ---------------------------------------------------------------- DRC
def week_endings(first, last, weekday=6):  # Sunday = 6
    d = first
    while d.weekday() != weekday:
        d += dt.timedelta(days=1)
    out = []
    while d <= last:
        out.append(d)
        d += dt.timedelta(days=7)
    return out


def main():
    cum = load_drc()
    all_dates = sorted(cum)
    first, last = all_dates[0], all_dates[-1]
    print("=" * 78)
    print("DRC  file span %s -> %s   (%d report days)" % (first, last, len(all_dates)))
    missing = [first + dt.timedelta(days=i) for i in range((last - first).days + 1)
               if (first + dt.timedelta(days=i)) not in cum]
    print("missing report days:", ", ".join(str(m) for m in missing))
    print("anchor cases  =", cum[last]["national_cumulative_confirmed_cases"])
    print("anchor deaths =", cum[last]["national_cumulative_confirmed_deaths"])

    for col, label in (("national_cumulative_confirmed_cases", "CASES"),
                       ("national_cumulative_confirmed_deaths", "DEATHS")):
        daily, dts = daily_from_cumulative(cum, col)
        start = dts[0] + dt.timedelta(days=1)
        inc = series(daily, start, last)
        idx = [start + dt.timedelta(days=i) for i in range(len(inc))]

        print("\n" + "-" * 78)
        print("### DRC %s" % label)
        print("daily increments, last 21 days:")
        for i in range(len(inc) - 21, len(inc)):
            print("   %s  %+7.1f" % (idx[i], inc[i]))

        # ---- 07-22 spike diagnostics
        sp = D("2026-07-22")
        si = idx.index(sp)
        pre = inc[si - 4:si]
        post = inc[si + 1:si + 6]
        base = float(np.concatenate([pre, post]).mean())
        excess = float(inc[si] - base)
        print("\n07-22 spike: value=%.0f  local baseline(4 pre,5 post)=%.1f  excess=%.0f"
              % (inc[si], base, excess))

        # ---- weekly, raw and de-spiked
        wks = week_endings(start, last)
        print("\nweekly (week-ending Sunday) new %s: raw | de-spiked | wow(de-spiked)" % label.lower())
        prev = None
        rows = []
        for we in wks:
            w0 = we - dt.timedelta(days=6)
            tot = float(sum(daily.get(w0 + dt.timedelta(days=i), 0.0) for i in range(7)))
            des = tot - (excess if w0 <= sp <= we else 0.0)
            wow = des / prev if prev else float("nan")
            rows.append((we, tot, des, wow))
            print("   wk end %s  %7.1f | %7.1f | %s"
                  % (we, tot, des, ("x%.3f" % wow) if prev else "   -"))
            prev = des

        # ---- de-spiked daily series
        inc_ds = inc.copy()
        inc_ds[si] = base

        for name, arr in (("RAW", inc), ("DE-SPIKED", inc_ds)):
            print("\n  [%s] %s" % (name, label))
            for win in (7, 10, 14, 21, 28):
                tr = trailing(arr, 7)
                r = loglin_r(tr[-win:])
                dbl = math.log(2) / r if r and not math.isnan(r) and abs(r) > 1e-9 else float("nan")
                print("    r(log trailing-7 over last %2d d) = %+0.5f /d   T2=%7.1f d   R_WL=%.3f"
                      % (win, r, dbl, R_from_r(r)))
            rt = cori_rt(arr, window=14)
            print("    Cori Rt (14-d) last 6 days: " +
                  "  ".join("%s=%.2f" % (idx[i], rt[i]) for i in range(len(rt) - 6, len(rt))))

            # change-point on log trailing-7
            tr = trailing(arr, 7)
            m = tr > 0
            logy = np.log(tr[m])
            sub_idx = [idx[i] for i in range(len(tr)) if m[i]]
            tot, tot_slope, best = binseg(logy, minseg=7)
            print("    change-point: %s   slope %+0.4f -> %+0.4f /d   RSS %.3f -> %.3f (%.0f%% red.)"
                  % (sub_idx[best[1]], best[2], best[3], tot, best[0],
                     100 * (1 - best[0] / tot) if tot > 0 else 0))

            # 2-week vs 2-week comparison ending at anchor
            last14 = arr[-14:].sum()
            prev14 = arr[-28:-14].sum()
            print("    last 14 d = %.0f ; previous 14 d = %.0f ; ratio = %.3f (r=%+0.5f/d, R_WL=%.3f)"
                  % (last14, prev14, last14 / prev14, math.log(last14 / prev14) / 14,
                     R_from_r(math.log(last14 / prev14) / 14)))
            last7 = arr[-7:].sum()
            prev7 = arr[-14:-7].sum()
            print("    last  7 d = %.0f ; previous  7 d = %.0f ; ratio = %.3f (r=%+0.5f/d, R_WL=%.3f)"
                  % (last7, prev7, last7 / prev7, math.log(last7 / prev7) / 7,
                     R_from_r(math.log(last7 / prev7) / 7)))

        # ---- GGM deceleration parameter on the last 21 de-spiked days
        tail = inc_ds[-21:]
        c0 = float(cum[idx[-22]][col])
        dev, r_g, p_g = ggm_p(tail, c0)
        print("\n  GGM (last 21 d, de-spiked): r=%.3f  p=%.2f  (p=1 exponential, p<1 sub-exponential,"
              " p~0 linear)  Poisson deviance=%.1f" % (r_g, p_g, dev))

        # ---- de-spike sensitivity: how big must the excess be to flip the last-week read?
        print("\n  de-spike sensitivity (excess assumed for 07-22) -> last-week / prev-week ratio:")
        wprev0 = float(sum(daily.get(D("2026-07-26") - dt.timedelta(days=6) + dt.timedelta(days=i), 0.0)
                           for i in range(7)))
        wlast = float(sum(daily.get(D("2026-08-02") - dt.timedelta(days=6) + dt.timedelta(days=i), 0.0)
                          for i in range(7)))
        for ex in (0, 100, 150, 200, 250, excess, 300, 350):
            print("     excess=%6.0f -> prev wk=%7.1f  last wk=%7.1f  ratio=%.3f"
                  % (ex, wprev0 - ex, wlast, wlast / (wprev0 - ex)))

    # ---------------------------------------------------------------- confounders
    print("\n" + "=" * 78)
    print("### DRC leading indicators / confounders (last 12 report days)")
    hdr = ("date", "susp/day", "isol", "under_inv", "recov_cum", "conf_cum", "deaths_cum")
    print("  %-11s %9s %6s %10s %10s %9s %10s" % hdr)
    for d in all_dates[-12:]:
        c = cum[d]
        f = lambda k: ("%.0f" % c[k]) if c.get(k) is not None else "-"
        print("  %-11s %9s %6s %10s %10s %9s %10s"
              % (d, f("national_cumulative_suspected_cases"),
                 f("national_suspected_cases_in_isolation"),
                 f("national_suspected_cases_under_investigation"),
                 f("national_cumulative_recovered_cases"),
                 f("national_cumulative_confirmed_cases"),
                 f("national_cumulative_confirmed_deaths")))

    for col, lab in (("national_cumulative_suspected_cases", "suspected inflow/day"),
                     ("national_suspected_cases_in_isolation", "isolation occupancy"),
                     ("national_suspected_cases_under_investigation", "under investigation")):
        vals = [(d, cum[d][col]) for d in all_dates if cum[d].get(col) is not None]
        for wname, days in (("last 14 d", 14), ("last 21 d", 21), ("prev 21 d (offset 21)", 21)):
            if wname.startswith("prev"):
                sub = [v for v in vals if v[0] <= last - dt.timedelta(days=21)][-days:]
            else:
                sub = [v for v in vals if v[0] > last - dt.timedelta(days=days)]
            if len(sub) < 4:
                continue
            t = np.array([(v[0] - sub[0][0]).days for v in sub], float)
            y = np.log(np.array([max(v[1], 1e-9) for v in sub]))
            A = np.vstack([t, np.ones_like(t)]).T
            slope = np.linalg.lstsq(A, y, rcond=None)[0][0]
            mean = np.mean([v[1] for v in sub])
            print("  %-22s %-24s mean=%8.1f  log-slope=%+0.4f /d  (x%.3f / week)"
                  % (lab, wname, mean, slope, math.exp(7 * slope)))

    # recoveries vs deaths flow
    rc = [(d, cum[d]["national_cumulative_recovered_cases"]) for d in all_dates
          if cum[d].get("national_cumulative_recovered_cases") is not None]
    dd = [(d, cum[d]["national_cumulative_confirmed_deaths"]) for d in all_dates
          if cum[d].get("national_cumulative_confirmed_deaths") is not None]
    for lab, arr in (("recoveries", rc), ("deaths", dd)):
        a = [v for v in arr if v[0] > last - dt.timedelta(days=14)]
        rate = (a[-1][1] - a[0][1]) / (a[-1][0] - a[0][0]).days
        print("  %-12s last 14 d: %+.1f / day" % (lab, rate))
    resolved = rc[-1][1] + dd[-1][1]
    print("  resolved = %.0f of %.0f confirmed (%.0f%%);  CFR among resolved = %.1f%%"
          % (resolved, cum[last]["national_cumulative_confirmed_cases"],
             100 * resolved / cum[last]["national_cumulative_confirmed_cases"],
             100 * dd[-1][1] / resolved))
    print("  naive confirmed CFR = %.1f%%"
          % (100 * cum[last]["national_cumulative_confirmed_deaths"]
             / cum[last]["national_cumulative_confirmed_cases"]))

    # ---------------------------------------------------------------- Uganda
    print("\n" + "=" * 78)
    print("### UGANDA")
    ug = []
    with open(UGC) as fh:
        for rec in csv.DictReader(fh):
            ug.append((D(rec["date"]), float(rec["new_confirmed_cases"]),
                       float(rec["cumulative_confirmed_cases"])))
    ug_last = ug[-1]
    print("series %s -> %s (%d rows); cumulative confirmed = %.0f"
          % (ug[0][0], ug_last[0], len(ug), ug_last[2]))
    nz = [(d, n) for d, n, _ in ug if n > 0]
    print("days with new confirmed cases:", ", ".join("%s(+%.0f)" % (d, n) for d, n in nz))
    last_case = nz[-1][0]
    print("last new confirmed case: %s" % last_case)
    print("  +21 d (max incubation) = %s" % (last_case + dt.timedelta(days=21)))
    print("  +42 d (WHO end-of-outbreak) = %s" % (last_case + dt.timedelta(days=42)))
    print("  days of zero incidence to anchor (%s) = %d" % (ug_last[0], (ug_last[0] - last_case).days))
    print("  days of zero incidence to forecast_date 2026-08-04 = %d"
          % ((D("2026-08-04") - last_case).days))
    wks = week_endings(ug[0][0], ug_last[0])
    print("weekly new confirmed (week-ending Sunday):")
    dmap = {d: n for d, n, _ in ug}
    zero_run = 0
    for we in wks:
        tot = sum(dmap.get(we - dt.timedelta(days=i), 0.0) for i in range(7))
        zero_run = zero_run + 1 if tot == 0 else 0
        print("   wk end %s  %5.0f%s" % (we, tot, "   (zero week #%d)" % zero_run if tot == 0 else ""))

    with open(UGN) as fh:
        snaps = list(csv.DictReader(fh))
    print("Uganda snapshot rows:")
    for s in snaps:
        print("   ", {k: v for k, v in s.items()})

    # ---------------------------------------------------------------- horizons
    print("\n" + "=" * 78)
    fdate = D("2026-08-04")
    print("forecast_date %s (%s)" % (fdate, fdate.strftime("%A")))
    h = fdate
    while h.weekday() != 6:
        h += dt.timedelta(days=1)
    for k in range(4):
        hd = h + dt.timedelta(days=7 * k)
        print("  +%d  %s (%s)   days_from_anchor: DRC(%s)=%d  UGA(%s)=%d"
              % (k + 1, hd, hd.strftime("%A"), last, (hd - last).days,
                 ug_last[0], (hd - ug_last[0]).days))


if __name__ == "__main__":
    main()
