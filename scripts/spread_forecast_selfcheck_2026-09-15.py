#!/usr/bin/env python3
"""
Independent self-check of forecasts/spread/2026-09-15_full.csv.

Re-derives every expectation from the TASK SPECIFICATION and from
data/processed/ WITHOUT importing the model, so that a bug shared with the
model cannot pass unnoticed.  Reads the published CSV as a plain file.

Usage:  python3 scripts/spread_forecast_selfcheck_2026-09-15.py
"""
import csv
import datetime as dt
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(REPO, "forecasts", "spread", "2026-09-15_full.csv")
PREV = os.path.join(REPO, "forecasts", "spread", "2026-09-08_full.csv")
DRC = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")

FORECAST_DATE = dt.date(2026, 9, 15)
SOURCES = "DRC;Uganda"
NEIGHBOURS = ["Republic of the Congo", "Central African Republic",
              "South Sudan", "Rwanda", "Burundi", "Tanzania", "Zambia",
              "Angola", "Kenya"]
EVENTS = ["imported_case", "local_transmission"]
HORIZONS = ["+1", "+2", "+3", "+4"]
HDR = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
       "neighbour_country", "event", "horizon", "horizon_date", "probability"]
MUST_BE_ABSENT = ["DRC", "Democratic Republic of the Congo", "Uganda",
                  "France", "Germany", "United States", "Sudan", "Malawi",
                  "Mozambique"]

PASS = FAIL = 0


def chk(cond, msg):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f"  FAIL {msg}")
    return cond


def main():
    with open(CSV) as fh:
        rdr = csv.reader(fh)
        hdr = next(rdr)
        rows = [r for r in rdr]
    chk(hdr == HDR, f"header {hdr} != specified {HDR}")

    # ---- anchor and horizons re-derived independently ------------------
    dates = []
    with open(DRC) as fh:
        for r in csv.DictReader(fh):
            if r.get("date") and r.get("national_cumulative_confirmed_cases"):
                dates.append(dt.date.fromisoformat(r["date"]))
    anchor = max(dates)
    chk(anchor == dt.date(2026, 9, 12),
        f"anchor should be the newest dated confirmed-case row, {anchor}")
    chk(anchor < FORECAST_DATE, "anchor precedes forecast_date")
    chk(anchor.weekday() == 5, f"anchor {anchor} should be a Saturday")

    # horizon dates = the next four Sunday week-endings on/after forecast_date
    hz, d = [], FORECAST_DATE
    while len(hz) < 4:
        if d.weekday() == 6:
            hz.append(d)
        d += dt.timedelta(days=1)
    chk(hz == [dt.date(2026, 9, 20), dt.date(2026, 9, 27),
               dt.date(2026, 10, 4), dt.date(2026, 10, 11)],
        f"horizon dates {hz}")
    hz_map = dict(zip(HORIZONS, hz))
    chk([(h - anchor).days for h in hz] == [8, 15, 22, 29],
        "days_from_anchor should be 8/15/22/29")

    # the Sunday week-ending convention is verifiable in the data itself
    sundays_present = [x for x in dates if x.weekday() == 6]
    chk(dt.date(2026, 9, 6) in sundays_present and
        dt.date(2026, 8, 30) in sundays_present,
        "Sunday week-endings 2026-08-30 / 2026-09-06 present in the series")

    # ---- shape ---------------------------------------------------------
    chk(len(rows) == 80, f"row count {len(rows)} != 80")
    per = {}
    for r in rows:
        per[r[4]] = per.get(r[4], 0) + 1
    expected_countries = set(NEIGHBOURS) | {"ANY_NEIGHBOUR"}
    chk(set(per) == expected_countries,
        f"country set mismatch: extra {set(per)-expected_countries}, "
        f"missing {expected_countries-set(per)}")
    for c, n in sorted(per.items()):
        chk(n == 8, f"{c} has {n} rows, expected 8")
    for bad in MUST_BE_ABSENT:
        chk(bad not in per, f"{bad} must not appear as neighbour_country")

    # ---- per-row field checks ------------------------------------------
    P = {}
    for r in rows:
        (fd, ad, dfa, src, ctry, ev, hzn, hd, prob) = r
        chk(fd == FORECAST_DATE.isoformat(), f"forecast_date {fd}")
        chk(ad == anchor.isoformat(), f"anchor_date {ad}")
        chk(src == SOURCES, f"source_countries {src}")
        chk(ev in EVENTS, f"event {ev}")
        chk(hzn in HORIZONS, f"horizon {hzn}")
        chk(hd == hz_map[hzn].isoformat(),
            f"horizon_date for {hzn} is {hd}, expected {hz_map[hzn]}")
        chk(int(dfa) == (hz_map[hzn] - anchor).days,
            f"days_from_anchor {dfa} for {hzn}")
        chk(len(prob.split(".")[1]) == 2, f"probability {prob} not 2 dp")
        v = float(prob)
        chk(0.0 <= v <= 1.0, f"probability {v} outside [0,1]")
        chk(0.0 < v < 1.0, f"probability {v} not strictly interior "
                           f"(rare events over four weeks)")
        P[(ctry, ev, hzn)] = v

    # ---- coherence -----------------------------------------------------
    for c in sorted(expected_countries):
        for ev in EVENTS:
            s = [P[(c, ev, h)] for h in HORIZONS]
            chk(all(s[i] >= s[i - 1] for i in range(1, 4)),
                f"{c} {ev} not non-decreasing across +1..+4: {s}")
        for h in HORIZONS:
            chk(P[(c, "local_transmission", h)] <= P[(c, "imported_case", h)],
                f"{c} local_transmission > imported_case at {h}")

    # ---- ANY_NEIGHBOUR bounds ------------------------------------------
    for ev in EVENTS:
        for h in HORIZONS:
            col = [P[(c, ev, h)] for c in NEIGHBOURS]
            a = P[("ANY_NEIGHBOUR", ev, h)]
            chk(max(col) - 1e-9 <= a <= sum(col) + 1e-9,
                f"ANY {ev} {h} = {a} outside [max {max(col):.2f}, "
                f"sum {sum(col):.2f}]")
            # floor-free independence lower bound: only countries clearing the
            # 0.01 reporting floor carry information about the aggregate
            above = [p for p in col if p > 0.01]
            lo = 1.0
            for p in above:
                lo *= (1 - p)
            lo = 1 - lo
            chk(a >= lo - 1e-9,
                f"ANY {ev} {h} = {a} below the floor-free independence bound "
                f"{lo:.3f}")
            naive = 1.0
            for p in col:
                naive *= (1 - p)
            print(f"  info ANY {ev:19s} {h}: published {a:.2f}  "
                  f"[max {max(col):.2f}, sum {sum(col):.2f}]  "
                  f"floor-free indep {lo:.3f}  naive-over-published "
                  f"{1-naive:.3f}")

    # ---- structural comparison with the published prior -----------------
    with open(PREV) as fh:
        rdr = csv.reader(fh)
        phdr = next(rdr)
        prows = [r for r in rdr]
    chk(phdr == hdr, "header matches the 2026-09-08 prior exactly")
    chk([r[4] for r in prows] == [r[4] for r in rows],
        "neighbour_country ordering matches the prior row-for-row")
    chk([r[5] for r in prows] == [r[5] for r in rows],
        "event ordering matches the prior row-for-row")
    chk([r[6] for r in prows] == [r[6] for r in rows],
        "horizon ordering matches the prior row-for-row")
    chk([r[2] for r in prows] == [r[2] for r in rows],
        "days_from_anchor column matches the prior row-for-row")
    prev = {(r[4], r[5], r[6]): float(r[8]) for r in prows}
    moved = [(k, prev[k], P[k]) for k in P if abs(prev[k] - P[k]) > 1e-9]
    print(f"\n  info {len(moved)} of {len(P)} published values moved vs "
          f"2026-09-08:")
    for k, a, b in sorted(moved):
        print(f"       {k[0]:26s} {k[1]:19s} {k[2]}  {a:.2f} -> {b:.2f}")

    print(f"\n{PASS} checks passed, {FAIL} failed")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
