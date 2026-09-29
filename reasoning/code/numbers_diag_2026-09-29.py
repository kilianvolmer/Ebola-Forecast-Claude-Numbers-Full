#!/usr/bin/env python3
"""
Diagnostics for the DRC Bundibugyo-ebolavirus numbers forecast, round 2026-09-29.

Pure standard library (pandas is not installed in this environment).

Reads the ONLY in-repo source of current-outbreak counts:
    data/processed/DRC_numerical_data_daily.csv
and prints the quantities the forecast reasoning rests on:

  * anchor date / anchor values for each metric
  * per-day reported increments between consecutive reported points
  * Sunday-ending weekly increments
  * log-linear growth-rate fits over trailing windows
  * dispersion of daily increments around a local trend (for noise calibration)
  * lagged death:case ratio diagnostics (reported-CFR proxy)
  * reporting-artifact flags (gaps, one-day jumps, partial last week)

Nothing here writes a forecast; it only characterises the series.
"""

import csv
import datetime as dt
import math
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")

CUTOFF = dt.date(2026, 9, 29)  # information cutoff 2026-09-29T01:00Z


def load():
    out = []
    with open(SERIES, newline="") as fh:
        for r in csv.DictReader(fh):
            if r["nom"].strip() != "DRC":
                continue
            d = dt.date.fromisoformat(r["date"].strip())

            def gi(key):
                v = r[key].strip()
                return int(v) if v else None

            out.append(
                (
                    d,
                    gi("national_cumulative_confirmed_cases"),
                    gi("national_cumulative_confirmed_deaths"),
                )
            )
    out.sort()
    return out


def reported(series, idx):
    """[(date, value)] for the metric at tuple position idx, reported values only."""
    return [(d, row[idx]) for d, *rest in [(s[0], s[1], s[2]) for s in series]
            for row in [(None, rest[0], rest[1])] if row[idx] is not None]


def reported_simple(series, k):
    return [(s[0], s[k]) for s in series if s[k] is not None]


def onbefore(pairs, day):
    """Latest reported (date, value) on or before `day`."""
    best = None
    for d, v in pairs:
        if d <= day:
            best = (d, v)
    return best


def loglin_growth(pairs, start, end):
    """
    OLS slope of log(per-day increment) vs day, over increments whose END date
    lies in [start, end].  Returns (slope_per_day, n, mean_per_day).
    """
    xs, ys = [], []
    tot, days = 0.0, 0
    for i in range(1, len(pairs)):
        d0, v0 = pairs[i - 1]
        d1, v1 = pairs[i]
        if not (start <= d1 <= end):
            continue
        gap = (d1 - d0).days
        inc = v1 - v0
        if gap <= 0:
            continue
        per = inc / gap
        tot += inc
        days += gap
        if per > 0:
            # attribute the average increment to the midpoint of the gap
            mid = (d0 - start).days + gap / 2.0
            xs.append(mid)
            ys.append(math.log(per))
    if len(xs) < 3:
        return None, len(xs), (tot / days if days else 0.0)
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    slope = sxy / sxx if sxx > 0 else 0.0
    return slope, len(xs), (tot / days if days else 0.0)


def main():
    series = load()
    cases = reported_simple(series, 1)
    deaths = reported_simple(series, 2)

    print("=" * 74)
    print("SERIES COVERAGE")
    print("=" * 74)
    print("rows (DRC)            :", len(series))
    print("date range            :", series[0][0], "->", series[-1][0])
    print("last reported cases   :", cases[-1][0], cases[-1][1])
    print("last reported deaths  :", deaths[-1][0], deaths[-1][1])

    anchor_date = max(cases[-1][0], deaths[-1][0])
    assert anchor_date <= CUTOFF
    ac = onbefore(cases, anchor_date)
    ad = onbefore(deaths, anchor_date)
    print("ANCHOR DATE           :", anchor_date)
    print("  anchor cases        :", ac[1], "(reported", ac[0], ")")
    print("  anchor deaths       :", ad[1], "(reported", ad[0], ")")

    print()
    print("=" * 74)
    print("REPORTING GAPS / ARTEFACTS (cases)")
    print("=" * 74)
    for i in range(1, len(cases)):
        d0, v0 = cases[i - 1]
        d1, v1 = cases[i]
        gap = (d1 - d0).days
        inc = v1 - v0
        if gap > 1 or inc < 0:
            print("  gap %d d  %s -> %s   +%d  (%.1f/day)" % (gap, d0, d1, inc, inc / gap))
    # one-day jumps far above local level
    print("  -- one-day increments > 2x trailing-14d mean --")
    for i in range(1, len(cases)):
        d0, v0 = cases[i - 1]
        d1, v1 = cases[i]
        if (d1 - d0).days != 1:
            continue
        lo = onbefore(cases, d1 - dt.timedelta(days=15))
        hi = onbefore(cases, d1 - dt.timedelta(days=1))
        if not lo or not hi:
            continue
        base = (hi[1] - lo[1]) / max((hi[0] - lo[0]).days, 1)
        if base > 0 and (v1 - v0) > 2.0 * base:
            print("     %s  +%d   (trailing mean %.1f/day)" % (d1, v1 - v0, base))

    print()
    print("=" * 74)
    print("SUNDAY-ENDING WEEKLY INCREMENTS (last 14 weeks)")
    print("=" * 74)
    print("  week_ending    cases   deaths   ratio(d/c)")
    sundays = []
    d = anchor_date
    while d.weekday() != 6:  # 6 = Sunday
        d -= dt.timedelta(days=1)
    last_sunday = d
    for k in range(13, -1, -1):
        wend = last_sunday - dt.timedelta(days=7 * k)
        wstart = wend - dt.timedelta(days=7)
        c1, c0 = onbefore(cases, wend), onbefore(cases, wstart)
        k1, k0 = onbefore(deaths, wend), onbefore(deaths, wstart)
        dc = c1[1] - c0[1] if c1 and c0 else None
        dd = k1[1] - k0[1] if k1 and k0 else None
        sundays.append((wend, dc, dd))
        rat = ("%.3f" % (dd / dc)) if (dc and dd) else "  -  "
        print("  %s   %5s    %5s     %s" % (wend, dc, dd, rat))

    # partial week beyond last Sunday
    if anchor_date > last_sunday:
        c1, c0 = onbefore(cases, anchor_date), onbefore(cases, last_sunday)
        k1, k0 = onbefore(deaths, anchor_date), onbefore(deaths, last_sunday)
        nd = (anchor_date - last_sunday).days
        print()
        print("  PARTIAL week after %s (%d days to anchor %s):" % (last_sunday, nd, anchor_date))
        print("     cases  +%d  (%.1f/day)" % (c1[1] - c0[1], (c1[1] - c0[1]) / nd))
        print("     deaths +%d  (%.1f/day)" % (k1[1] - k0[1], (k1[1] - k0[1]) / nd))

    print()
    print("=" * 74)
    print("LOG-LINEAR GROWTH OF DAILY INCREMENTS (trailing windows ending at anchor)")
    print("=" * 74)
    print("  window   metric   slope/day   weekly_factor   mean/day   n")
    for win in (14, 21, 28, 35, 42):
        start = anchor_date - dt.timedelta(days=win)
        for name, pairs in (("cases", cases), ("deaths", deaths)):
            slope, n, mean = loglin_growth(pairs, start, anchor_date)
            if slope is None:
                print("  %3dd   %-7s   (too few)               %6.1f   %d" % (win, name, mean, n))
            else:
                print(
                    "  %3dd   %-7s   %+8.4f      %6.3f        %6.1f   %d"
                    % (win, name, slope, math.exp(7 * slope), mean, n)
                )

    print()
    print("=" * 74)
    print("DISPERSION OF DAILY INCREMENTS AROUND LOCAL LEVEL (last 42 d, gap==1 only)")
    print("=" * 74)
    for name, pairs in (("cases", cases), ("deaths", deaths)):
        obs = []
        for i in range(1, len(pairs)):
            d0, v0 = pairs[i - 1]
            d1, v1 = pairs[i]
            if (d1 - d0).days != 1:
                continue
            if d1 <= anchor_date - dt.timedelta(days=42) or d1 > anchor_date:
                continue
            lo = onbefore(pairs, d1 - dt.timedelta(days=8))
            hi = onbefore(pairs, d1 - dt.timedelta(days=1))
            if not lo or not hi:
                continue
            base = (hi[1] - lo[1]) / max((hi[0] - lo[0]).days, 1)
            if base > 0:
                obs.append((v1 - v0) / base)
        if len(obs) > 4:
            m = sum(obs) / len(obs)
            var = sum((o - m) ** 2 for o in obs) / (len(obs) - 1)
            mean_level = sum(
                (pairs[i][1] - pairs[i - 1][1])
                for i in range(1, len(pairs))
                if (pairs[i][0] - pairs[i - 1][0]).days == 1
                and anchor_date - dt.timedelta(days=42) < pairs[i][0] <= anchor_date
            ) / max(len(obs), 1)
            cv = math.sqrt(var) / m if m else 0.0
            # Negative-binomial k implied by cv of DAILY counts at this level
            print(
                "  %-7s n=%d  mean_ratio=%.3f  sd_ratio=%.3f  CV=%.3f  mean_daily=%.1f"
                % (name, len(obs), m, math.sqrt(var), cv, mean_level)
            )
            excess = cv * cv - 1.0 / mean_level if mean_level > 0 else 0.0
            if excess > 0:
                print("           implied NB k (daily) ~ %.1f" % (1.0 / excess))

    print()
    print("=" * 74)
    print("REPORTED DEATH:CASE RATIO (lagged), trailing sums")
    print("=" * 74)
    print("  lag_d   window   sum_deaths/sum_cases_lagged")
    for lag in (0, 3, 5, 7, 10):
        for win in (14, 28, 42):
            de = onbefore(deaths, anchor_date)[1] - onbefore(deaths, anchor_date - dt.timedelta(days=win))[1]
            c_hi = onbefore(cases, anchor_date - dt.timedelta(days=lag))[1]
            c_lo = onbefore(cases, anchor_date - dt.timedelta(days=win + lag))[1]
            ca = c_hi - c_lo
            print("   %2d      %3dd      %.4f   (deaths %d / cases %d)" % (lag, win, de / ca, de, ca))
    print()
    print("  cumulative reported CFR at anchor: %.4f (%d/%d)"
          % (ad[1] / ac[1], ad[1], ac[1]))

    print()
    print("=" * 74)
    print("HORIZONS")
    print("=" * 74)
    fdate = dt.date(2026, 9, 29)
    h = fdate + dt.timedelta(days=1)
    while h.weekday() != 6:
        h += dt.timedelta(days=1)
    for i in range(4):
        hd = h + dt.timedelta(days=7 * i)
        print("  +%d  %s   days_from_anchor=%d" % (i + 1, hd, (hd - anchor_date).days))


if __name__ == "__main__":
    main()
