#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
INDEPENDENT validator for forecasts/numbers/2026-09-01_full.csv.

It deliberately does NOT import the generator or the diagnostics module.  It
re-derives both anchors and both reported floors from data/processed/ by its own
rules, then checks every structural and epidemiological constraint against the
emitted CSV alone.

Run:  python3 scripts/numbers_forecast_selfcheck_2026-09-01.py
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, "forecasts", "numbers", "2026-09-01_full.csv")
DRC_CSV = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
DRC_META = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily_metadata.json")
UG_CASES = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_cases.csv")
UG_SNAP = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_numerical_values.csv")

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]
FORECAST_DATE = dt.date(2026, 9, 1)

fails, notes = [], []


def check(cond, msg):
    if cond:
        print("  PASS  %s" % msg)
    else:
        print("  FAIL  %s" % msg)
        fails.append(msg)


def d(s):
    return dt.date.fromisoformat(s)


# ---------------------------------------------------------------------------
# independent re-derivation of the DRC anchor and floors
# ---------------------------------------------------------------------------
def derive_drc():
    with open(DRC_META, encoding="utf-8") as fh:
        meta = json.load(fh)
    scraper = set()
    fb = meta.get("insp_fallback") or {}
    if fb.get("needed"):
        scraper.add(d(fb["date"]))
    for g in meta.get("insp_gap_fallbacks", []):
        if g.get("needed"):
            scraper.add(d(g["date"]))

    rows = []
    with open(DRC_CSV, newline="", encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            def num(k):
                v = (rec.get(k) or "").strip()
                return int(float(v)) if v else None
            rows.append((d(rec["date"]),
                         num("national_cumulative_confirmed_cases"),
                         num("national_cumulative_confirmed_deaths"),
                         num("national_cumulative_recovered_cases")))
    rows.sort()

    # rule: a row is an ANCHOR CANDIDATE iff it is not a metadata-declared
    # scraper row, both cumulative confirmed columns are populated at their
    # stored labels, deaths <= cases, and both are non-decreasing against every
    # previously accepted candidate.
    best = None
    accepted = []
    for t, c, dd_, r in rows:
        if t in scraper or c is None or dd_ is None:
            continue
        if dd_ > c:
            continue
        if accepted and (c < accepted[-1][1] or dd_ < accepted[-1][2]):
            continue
        accepted.append((t, c, dd_))
        best = (t, c, dd_)

    # floors: the newest already-published figure for each metric, allowing the
    # scraper rows back in but requiring the value to be consistent with the
    # mirror ledger (>= the anchor and <= a generous forward extrapolation).
    a_date, a_cases, a_deaths = best
    span = [x for x in accepted if (a_date - x[0]).days <= 9]
    rate_c = (a_cases - span[0][1]) / max((a_date - span[0][0]).days, 1)
    rate_d = (a_deaths - span[0][2]) / max((a_date - span[0][0]).days, 1)

    floor_c, floor_c_date = a_cases, a_date
    floor_d, floor_d_date = a_deaths, a_date
    for t, c, dd_, r in rows:
        if t <= a_date:
            continue
        n = (t - a_date).days
        for v in (c, dd_, r):
            if v is None:
                continue
            if a_cases <= v <= a_cases + 3 * rate_c * n + 60 and v > floor_c:
                floor_c, floor_c_date = v, t
            if a_deaths <= v <= a_deaths + 3 * rate_d * n + 40 and v > floor_d \
                    and v < a_cases:
                floor_d, floor_d_date = v, t
    return (a_date, a_cases, a_deaths, floor_c, floor_c_date, floor_d, floor_d_date,
            rate_c, rate_d)


def derive_uganda():
    with open(UG_CASES, newline="", encoding="utf-8") as fh:
        rows = [(d(r["date"]), int(r["cumulative_confirmed_cases"])) for r in csv.DictReader(fh)]
    with open(UG_SNAP, newline="", encoding="utf-8") as fh:
        snaps = list(csv.DictReader(fh))
    last = rows[-1]
    snap = snaps[-1]
    assert d(snap["date"]) == last[0]
    return last[0], last[1], int(snap["cumulative_deaths"])


def main():
    print("Independent self-check of %s" % os.path.relpath(CSV_PATH, ROOT))
    print("=" * 88)

    (a_date, a_cases, a_deaths, floor_c, fcd, floor_d, fdd,
     rate_c, rate_d) = derive_drc()
    ug_date, ug_cases, ug_deaths = derive_uganda()
    print("re-derived DRC anchor    : %s  %d cases / %d deaths "
          "(trailing %.2f cases/d, %.2f deaths/d)" % (a_date, a_cases, a_deaths, rate_c, rate_d))
    print("re-derived DRC floors    : cases %d (%s), deaths %d (%s)"
          % (floor_c, fcd, floor_d, fdd))
    print("re-derived Uganda anchor : %s  %d cases / %d deaths" % (ug_date, ug_cases, ug_deaths))
    print()

    with open(CSV_PATH, newline="", encoding="utf-8") as fh:
        raw = list(csv.reader(fh))
    check(raw[0] == HEADER, "header matches the required schema exactly")
    rows = [dict(zip(HEADER, r)) for r in raw[1:]]

    check(len(rows) == 32, "32 data rows (2 countries x 2 metrics x 2 types x 4 horizons); got %d"
          % len(rows))
    for country in ("DRC", "Uganda"):
        n = sum(1 for r in rows if r["country"] == country)
        check(n == 16, "%s has exactly 16 rows; got %d" % (country, n))

    combos = {(r["country"], r["metric"], r["type"], r["horizon"]) for r in rows}
    want = {(c, m, t, "+%d" % k)
            for c in ("DRC", "Uganda") for m in ("cases", "deaths")
            for t in ("new", "cumulative") for k in (1, 2, 3, 4)}
    check(combos == want, "exactly one row per country x metric x type x horizon")

    check(all(r["forecast_date"] == "2026-09-01" for r in rows),
          "forecast_date is 2026-09-01 on every row")

    # horizons: the next four week-ending Sundays on/after forecast_date
    hd = sorted({d(r["horizon_date"]) for r in rows})
    exp = [dt.date(2026, 9, 6), dt.date(2026, 9, 13), dt.date(2026, 9, 20), dt.date(2026, 9, 27)]
    check(hd == exp, "horizon dates are the next four Sundays on/after 2026-09-01: %s"
          % ", ".join(str(x) for x in exp))
    check(all(x.weekday() == 6 for x in hd), "every horizon_date is a Sunday")
    check(all(x >= FORECAST_DATE for x in hd), "every horizon_date is on/after forecast_date")
    order = {r["horizon"]: d(r["horizon_date"]) for r in rows}
    check([order["+%d" % k] for k in (1, 2, 3, 4)] == exp, "horizon labels map to ascending dates")

    for r in rows:
        anch = a_date if r["country"] == "DRC" else ug_date
        ok = d(r["anchor_date"]) == anch and int(r["days_from_anchor"]) == (d(r["horizon_date"]) - anch).days
        if not ok:
            fails.append("anchor/days mismatch on %s" % r)
    check(not [f for f in fails if "anchor/days" in f],
          "anchor_date matches the independently re-derived anchor and "
          "days_from_anchor = horizon_date - anchor_date on every row")

    # ordering, integers, non-negativity
    bad = []
    for r in rows:
        vals = [r["lo90"], r["lo50"], r["median"], r["hi50"], r["hi90"]]
        try:
            iv = [int(v) for v in vals]
        except ValueError:
            bad.append(("non-integer", r))
            continue
        if any(str(int(v)) != v for v in vals):
            bad.append(("non-integer-literal", r))
        if any(v < 0 for v in iv):
            bad.append(("negative", r))
        if not (iv[0] <= iv[1] <= iv[2] <= iv[3] <= iv[4]):
            bad.append(("order", r))
    check(not bad, "lo90 <= lo50 <= median <= hi50 <= hi90, all non-negative integers, on all 32 rows")

    # widths non-decreasing with horizon
    widen = []
    for country in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            for typ in ("new", "cumulative"):
                sel = sorted([r for r in rows if r["country"] == country and r["metric"] == metric
                              and r["type"] == typ], key=lambda r: r["horizon"])
                for lo, hi, lbl in (("lo50", "hi50", "50%"), ("lo90", "hi90", "90%")):
                    w = [int(r[hi]) - int(r[lo]) for r in sel]
                    if any(w[i] < w[i - 1] for i in range(1, 4)):
                        widen.append("%s %s %s %s widths %s" % (country, metric, typ, lbl, w))
    check(not widen, "50% and 90% interval widths are non-decreasing with horizon everywhere"
          + ("" if not widen else " -- " + "; ".join(widen)))

    # cumulative = anchor + running sum of new medians; cumulative >= anchor
    for country, ac, ad in (("DRC", a_cases, a_deaths), ("Uganda", ug_cases, ug_deaths)):
        for metric, anch in (("cases", ac), ("deaths", ad)):
            new = {r["horizon"]: int(r["median"]) for r in rows
                   if r["country"] == country and r["metric"] == metric and r["type"] == "new"}
            cum = {r["horizon"]: r for r in rows
                   if r["country"] == country and r["metric"] == metric and r["type"] == "cumulative"}
            run = anch
            ok = True
            for k in (1, 2, 3, 4):
                run += new["+%d" % k]
                if int(cum["+%d" % k]["median"]) != run:
                    ok = False
            check(ok, "%s %s: cumulative median = anchor + running sum of new medians" % (country, metric))
            check(all(int(cum["+%d" % k][q]) >= anch for k in (1, 2, 3, 4)
                      for q in ("median", "lo50", "hi50", "lo90", "hi90")),
                  "%s %s: every cumulative bound >= the anchor (%d)" % (country, metric, anch))

    # already-published post-anchor figures are respected
    for metric, fl, fdate in (("cases", floor_c, fcd), ("deaths", floor_d, fdd)):
        sel = [r for r in rows if r["country"] == "DRC" and r["metric"] == metric
               and r["type"] == "cumulative"]
        check(all(int(r["lo90"]) >= fl for r in sel),
              "DRC %s: every cumulative lo90 >= the already-published %d of %s"
              % (metric, fl, fdate))

    # no collapsed upper bound
    zero_hi = [r for r in rows if r["type"] == "new" and int(r["hi90"]) < 1]
    check(not zero_hi, "every 'new' row has hi90 >= 1 (no zero median collapses the upside)")
    flat_hi = []
    for country, ac, ad in (("DRC", a_cases, a_deaths), ("Uganda", ug_cases, ug_deaths)):
        for metric, anch in (("cases", ac), ("deaths", ad)):
            for r in rows:
                if r["country"] == country and r["metric"] == metric and r["type"] == "cumulative":
                    if int(r["hi90"]) <= anch:
                        flat_hi.append(r)
    check(not flat_hi, "every cumulative hi90 is strictly above its anchor")

    # CFR consistency
    for country, ac, ad in (("DRC", a_cases, a_deaths), ("Uganda", ug_cases, ug_deaths)):
        cc = {r["horizon"]: r for r in rows if r["country"] == country
              and r["metric"] == "cases" and r["type"] == "cumulative"}
        dd_ = {r["horizon"]: r for r in rows if r["country"] == country
               and r["metric"] == "deaths" and r["type"] == "cumulative"}
        nc = {r["horizon"]: r for r in rows if r["country"] == country
              and r["metric"] == "cases" and r["type"] == "new"}
        nd = {r["horizon"]: r for r in rows if r["country"] == country
              and r["metric"] == "deaths" and r["type"] == "new"}
        check(all(int(dd_["+%d" % k]["median"]) <= int(cc["+%d" % k]["median"]) for k in (1, 2, 3, 4)),
              "%s: cumulative deaths <= cumulative cases on the median path" % country)
        if country == "DRC":
            cum_cfr = [int(dd_["+%d" % k]["median"]) / int(cc["+%d" % k]["median"]) for k in (1, 2, 3, 4)]
            inc_cfr = [int(nd["+%d" % k]["median"]) / int(nc["+%d" % k]["median"]) for k in (1, 2, 3, 4)]
            print("       DRC implied cumulative CFR: " + " ".join("%.4f" % v for v in cum_cfr))
            print("       DRC implied incremental CFR: " + " ".join("%.4f" % v for v in inc_cfr))
            check(all(0.45 <= v <= 0.53 for v in cum_cfr),
                  "DRC implied cumulative CFR stays in [0.45, 0.53] "
                  "(anchor naive CFR %.4f, rising ~0.005/wk)" % (a_deaths / a_cases))
            check(all(0.44 <= v <= 0.60 for v in inc_cfr),
                  "DRC implied incremental CFR stays in the data-supported [0.44, 0.60]")
            corner = []
            for k in (1, 2, 3, 4):
                corner.append(int(dd_["+%d" % k]["lo90"]) / int(cc["+%d" % k]["hi90"]))
                corner.append(int(dd_["+%d" % k]["hi90"]) / int(cc["+%d" % k]["lo90"]))
            print("       DRC CFR at the corners of the 90%% boxes: %.3f .. %.3f"
                  % (min(corner), max(corner)))
            check(all(0.30 <= v <= 0.75 for v in corner),
                  "DRC CFR implied by the corners of the 90% boxes stays in [0.30, 0.75]")

    # sanity: the DRC median path must not fall below the trailing-rate floor
    drc_c1 = [r for r in rows if r["country"] == "DRC" and r["metric"] == "cases"
              and r["type"] == "cumulative" and r["horizon"] == "+1"][0]
    implied = (int(drc_c1["median"]) - floor_c) / ((d(drc_c1["horizon_date"]) - fcd).days)
    print("       DRC +1 median implies %.1f new confirmed cases/day over %s -> %s "
          "(trailing observed %.1f/day)" % (implied, fcd, drc_c1["horizon_date"], rate_c))
    check(0.3 * rate_c <= implied <= 1.3 * rate_c,
          "DRC +1 median daily case rate is within 0.3-1.3x the trailing observed rate")

    print()
    if fails:
        print("SELF-CHECK FAILED: %d problem(s)" % len(fails))
        for f in fails:
            print("   - %s" % f)
        sys.exit(1)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
