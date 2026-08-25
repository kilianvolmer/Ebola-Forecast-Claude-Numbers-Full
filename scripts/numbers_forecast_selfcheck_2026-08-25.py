#!/usr/bin/env python3
"""
INDEPENDENT validator for forecasts/numbers/2026-08-25_full.csv.

Deliberately does NOT import the generator or the diagnostics module.  It reads
only the emitted CSV and data/processed/, and re-derives both anchors from the raw
files by its own rules:

  * a DRC row is usable only if BOTH cumulative confirmed columns are populated at
    their stored labels, confirmed deaths <= confirmed cases, and both columns are
    non-decreasing against the newest previously accepted row  (this alone rejects
    2026-08-06 and the mislabelled 2026-08-12/13/14 death cells);
  * the anchor is the newest such row whose date is NOT one the metadata records as
    served by the error-prone INSP-website scraper fallback.

It then re-checks every structural, ordering, arithmetic and epidemiological
constraint against the CSV alone.

Run:  python3 scripts/numbers_forecast_selfcheck_2026-08-25.py
"""

import csv
import json
import os
import sys
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, "forecasts", "numbers", "2026-08-25_full.csv")
DRC_CSV = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
DRC_META = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily_metadata.json")
UG_CASES = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_cases.csv")
UG_VALS = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_numerical_values.csv")

FORECAST_DATE = date(2026, 8, 25)
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]

FAILS = []


def check(cond, msg):
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond:
        FAILS.append(msg)


def dt(s):
    y, m, d = s.split("-")
    return date(int(y), int(m), int(d))


# --------------------------------------------------------------- own anchors
def drc_anchor():
    meta = json.load(open(DRC_META))
    fb = {dt(e["date"]) for e in meta.get("insp_gap_fallbacks", [])}
    if meta.get("insp_fallback", {}).get("date"):
        fb.add(dt(meta["insp_fallback"]["date"]))
    rows = []
    with open(DRC_CSV) as f:
        for r in csv.DictReader(f):
            c = r["national_cumulative_confirmed_cases"].strip()
            d = r["national_cumulative_confirmed_deaths"].strip()
            if not c or not d:
                continue
            c, d = int(c), int(d)
            if d > c:
                continue
            rows.append((dt(r["date"]), c, d))
    rows.sort()
    kept = []
    for t, c, d in rows:
        if kept and (c < kept[-1][1] or d < kept[-1][2]):
            continue
        kept.append((t, c, d))
    mirror = [k for k in kept if k[0] not in fb]
    return mirror[-1], fb


def drc_floors(anchor):
    """largest already-reported value after the anchor date that can only be the
    cases series (>= anchor cases) / only the deaths series (in [anchor deaths,
    anchor cases))."""
    at, ac, ad = anchor
    cells = []
    with open(DRC_CSV) as f:
        for r in csv.DictReader(f):
            if dt(r["date"]) <= at:
                continue
            for col in ("national_cumulative_confirmed_cases",
                        "national_cumulative_confirmed_deaths",
                        "national_cumulative_recovered_cases"):
                v = r[col].strip()
                if v:
                    cells.append(int(v))
    fc = max([v for v in cells if v >= ac], default=ac)
    fd = max([v for v in cells if ad <= v < ac], default=ad)
    return fc, fd


def main():
    print("=" * 78)
    print("Independent self-check of", os.path.relpath(CSV_PATH, ROOT))
    print("=" * 78)

    with open(CSV_PATH) as f:
        raw = list(csv.reader(f))
    hdr, body = raw[0], raw[1:]
    check(hdr == HEADER, f"header exactly {','.join(HEADER)}")
    rows = [dict(zip(HEADER, r)) for r in body]
    for r in rows:
        for k in ("median", "lo50", "hi50", "lo90", "hi90", "days_from_anchor"):
            r[k] = int(r[k])

    # ---- structure
    check(len(rows) == 32, f"32 rows total (got {len(rows)})")
    for c in ("DRC", "Uganda"):
        n = sum(1 for r in rows if r["country"] == c)
        check(n == 16, f"{c}: 16 rows (got {n})")
    combos = {(r["country"], r["metric"], r["type"], r["horizon"]) for r in rows}
    check(len(combos) == 32, "exactly one row per country x metric x type x horizon")
    check({r["metric"] for r in rows} == {"cases", "deaths"}, "metric in {cases,deaths}")
    check({r["type"] for r in rows} == {"new", "cumulative"}, "type in {new,cumulative}")
    check({r["horizon"] for r in rows} == {"+1", "+2", "+3", "+4"}, "horizon in {+1..+4}")
    check(all(r["forecast_date"] == "2026-08-25" for r in rows), "forecast_date = 2026-08-25")

    # ---- horizons: the next four Sundays on/after forecast_date
    want, h = [], FORECAST_DATE
    while len(want) < 4:
        if h.strftime("%A") == "Sunday":
            want.append(h)
        h += timedelta(days=1)
    got = {}
    for r in rows:
        got.setdefault(r["horizon"], set()).add(r["horizon_date"])
    ok = all(got[f"+{i+1}"] == {want[i].isoformat()} for i in range(4))
    check(ok, f"horizon_dates are the next four Sundays on/after forecast_date: "
              f"{[w.isoformat() for w in want]}")

    # ---- anchors, re-derived here from data/processed/
    (at, ac, ad), fb = drc_anchor()
    fc, fd = drc_floors((at, ac, ad))
    print(f"\n  re-derived DRC anchor      : {at}  {ac} cases / {ad} deaths "
          f"(mirror row; {len(fb)} scraper-fallback dates excluded)")
    print(f"  re-derived reported floors : cases >= {fc} (2026-08-21), "
          f"deaths >= {fd} (2026-08-22)\n")
    ug = list(csv.DictReader(open(UG_CASES)))
    ug_at, ug_ac = dt(ug[-1]["date"]), int(ug[-1]["cumulative_confirmed_cases"])
    ug_ad = int(list(csv.DictReader(open(UG_VALS)))[-1]["cumulative_deaths"])
    print(f"  re-derived Uganda anchor   : {ug_at}  {ug_ac} cases / {ug_ad} deaths\n")

    anchors = {"DRC": (at, ac, ad), "Uganda": (ug_at, ug_ac, ug_ad)}
    for c, (a, _, _) in anchors.items():
        ok = all(r["anchor_date"] == a.isoformat() for r in rows if r["country"] == c)
        check(ok, f"{c}: anchor_date = {a} on every row")
    ok = True
    for r in rows:
        a = anchors[r["country"]][0]
        if r["days_from_anchor"] != (dt(r["horizon_date"]) - a).days:
            ok = False
    check(ok, "days_from_anchor = horizon_date - anchor_date on every row")

    # ---- ordering & non-negativity
    ok = all(r["lo90"] <= r["lo50"] <= r["median"] <= r["hi50"] <= r["hi90"] for r in rows)
    check(ok, "lo90 <= lo50 <= median <= hi50 <= hi90 on every row")
    ok = all(all(r[k] >= 0 for k in ("median", "lo50", "hi50", "lo90", "hi90")) for r in rows)
    check(ok, "all quantiles are non-negative integers")

    # ---- interval widths non-decreasing with horizon
    ok = True
    for c in ("DRC", "Uganda"):
        for m in ("cases", "deaths"):
            for t in ("new", "cumulative"):
                s = sorted((r for r in rows if (r["country"], r["metric"], r["type"])
                            == (c, m, t)), key=lambda r: r["horizon"])
                for w in ("50", "90"):
                    ws = [r[f"hi{w}"] - r[f"lo{w}"] for r in s]
                    if any(b < a for a, b in zip(ws, ws[1:])):
                        ok = False
                        print(f"        widening violated: {c} {m} {t} {w}% {ws}")
    check(ok, "50% and 90% widths non-decreasing with horizon for every series")

    # ---- cumulative arithmetic
    ok_sum, ok_floor = True, True
    for c in ("DRC", "Uganda"):
        for m in ("cases", "deaths"):
            anc = anchors[c][1] if m == "cases" else anchors[c][2]
            new = sorted((r for r in rows if (r["country"], r["metric"], r["type"])
                          == (c, m, "new")), key=lambda r: r["horizon"])
            cum = sorted((r for r in rows if (r["country"], r["metric"], r["type"])
                          == (c, m, "cumulative")), key=lambda r: r["horizon"])
            run = anc
            for i in range(4):
                run += new[i]["median"]
                if cum[i]["median"] != run:
                    ok_sum = False
                    print(f"        {c} {m} +{i+1}: cum median {cum[i]['median']} != "
                          f"anchor+sum {run}")
            for r in cum:
                if min(r["lo90"], r["lo50"], r["median"], r["hi50"], r["hi90"]) < anc:
                    ok_floor = False
    check(ok_sum, "cumulative median = anchor + running sum of new medians (all series)")
    check(ok_floor, "every cumulative bound >= the anchor")

    # ---- already-reported floors (DRC only; nothing reported after the UG anchor)
    ok = True
    for m, f in (("cases", fc), ("deaths", fd)):
        for r in rows:
            if (r["country"], r["metric"], r["type"]) == ("DRC", m, "cumulative"):
                if r["lo90"] < f:
                    ok = False
    check(ok, f"DRC cumulative lower bounds respect the already-reported "
              f"2026-08-21/22 figures ({fc} cases, {fd} deaths)")

    # ---- deaths <= cases, implied CFR
    ok = True
    for c in ("DRC", "Uganda"):
        for hzn in ("+1", "+2", "+3", "+4"):
            cc = [r for r in rows if (r["country"], r["metric"], r["type"], r["horizon"])
                  == (c, "cases", "cumulative", hzn)][0]
            cd = [r for r in rows if (r["country"], r["metric"], r["type"], r["horizon"])
                  == (c, "deaths", "cumulative", hzn)][0]
            if cd["median"] > cc["median"]:
                ok = False
    check(ok, "cumulative deaths <= cumulative cases on the median path")

    print()
    for c, (blo, bhi) in (("DRC", (0.45, 0.53)), ("Uganda", (0.05, 0.20))):
        vals = []
        for hzn in ("+1", "+2", "+3", "+4"):
            cc = [r for r in rows if (r["country"], r["metric"], r["type"], r["horizon"])
                  == (c, "cases", "cumulative", hzn)][0]["median"]
            cd = [r for r in rows if (r["country"], r["metric"], r["type"], r["horizon"])
                  == (c, "deaths", "cumulative", hzn)][0]["median"]
            vals.append(cd / cc)
        check(all(blo <= v <= bhi for v in vals),
              f"{c} implied cumulative CFR in [{blo},{bhi}]: "
              f"{[f'{v:.4f}' for v in vals]}")

    inc = []
    for hzn in ("+1", "+2", "+3", "+4"):
        nc = [r for r in rows if (r["country"], r["metric"], r["type"], r["horizon"])
              == ("DRC", "cases", "new", hzn)][0]["median"]
        nd = [r for r in rows if (r["country"], r["metric"], r["type"], r["horizon"])
              == ("DRC", "deaths", "new", hzn)][0]["median"]
        inc.append(nd / nc)
    check(all(0.44 <= v <= 0.60 for v in inc),
          f"DRC implied incremental CFR in [0.44,0.60]: {[f'{v:.4f}' for v in inc]}")

    # CFR implied by the corners of the 90% boxes must stay physically sane
    corners = []
    for hzn in ("+1", "+2", "+3", "+4"):
        cc = [r for r in rows if (r["country"], r["metric"], r["type"], r["horizon"])
              == ("DRC", "cases", "cumulative", hzn)][0]
        cd = [r for r in rows if (r["country"], r["metric"], r["type"], r["horizon"])
              == ("DRC", "deaths", "cumulative", hzn)][0]
        corners += [cd["lo90"] / cc["hi90"], cd["hi90"] / cc["lo90"]]
    check(all(0.30 <= v <= 0.75 for v in corners),
          f"CFR at the corners of the 90% boxes in [0.30,0.75]: "
          f"{min(corners):.3f} - {max(corners):.3f}")

    # ---- no collapsed upside
    ok = all(r["hi90"] >= 1 for r in rows if r["type"] == "new")
    check(ok, "every `new` row has hi90 >= 1 (no collapsed upside)")
    ok = all(r["hi90"] > anchors[r["country"]][1 if r["metric"] == "cases" else 2]
             for r in rows if r["type"] == "cumulative")
    check(ok, "every cumulative row has hi90 strictly above the anchor")

    print("\n" + "=" * 78)
    if FAILS:
        print(f"{len(FAILS)} CHECK(S) FAILED")
        for m in FAILS:
            print("   -", m)
        sys.exit(1)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
