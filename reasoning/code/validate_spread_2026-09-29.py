#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
validate_spread_2026-09-29.py
=============================

INDEPENDENT validator for forecasts/spread/2026-09-29_full.csv.

It deliberately shares NO code with the generator
(reasoning/code/spread_forecast_2026-09-29.py).  Everything it checks is
re-derived from first principles out of the repository and the pipeline runtime
contract, so a bug in the generator cannot hide itself here:

  * the anchor date and anchor values are re-read from
    data/processed/DRC_numerical_data_daily.csv;
  * the four horizon dates are re-derived as the first four Sundays strictly
    after forecast_date, using an independent weekday calculation;
  * days_from_anchor is recomputed;
  * the neighbour set is hard-coded from the task frame and compared as a set;
  * the coherence rules (range, monotonicity, local <= imported, Frechet-style
    bounds on ANY_NEIGHBOUR) are checked row by row.

Usage:
    python3 reasoning/code/validate_spread_2026-09-29.py \
        --repo /home/user/Ebola-Forecast-Claude-Numbers-Full

Exit status 0 = every check passed; 1 = at least one check failed.

Safety boundary: this file handles population-level probabilities and calendar
arithmetic only.  It contains no laboratory, diagnostic, clinical, dosing or
other operational protocol content of any kind.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import os
import sys

# ---------------------------------------------------------------------------
# The contract, restated independently of the generator.
# ---------------------------------------------------------------------------

FORECAST_DATE = dt.date(2026, 9, 29)      # pipeline runtime contract
CUTOFF_DATE = dt.date(2026, 9, 29)        # information cutoff 2026-09-29T01:00Z
SOURCE_COUNTRIES = "DRC"
N_HORIZONS = 4

EXPECTED_HEADER = (
    "forecast_date,anchor_date,days_from_anchor,source_countries,"
    "neighbour_country,event,horizon,horizon_date,probability"
)

# DRC's nine land-border neighbours (the forecast targets).
EXPECTED_NEIGHBOURS = {
    "Angola",
    "Burundi",
    "Central African Republic",
    "Republic of the Congo",
    "Rwanda",
    "South Sudan",
    "Tanzania",
    "Uganda",
    "Zambia",
}
AGGREGATE = "ANY_NEIGHBOUR"

# Names that must NEVER appear as a neighbour_country: DRC itself (it is the
# source), the medevac/import-only countries with no DRC land border, and
# countries that border Uganda or Tanzania but not DRC.
FORBIDDEN = {
    "DRC",
    "Democratic Republic of the Congo",
    "Congo (DRC)",
    "France",
    "Germany",
    "United States",
    "Kenya",
    "Sudan",
    "Malawi",
    "Mozambique",
    "Ethiopia",
}

EVENTS = ["imported_case", "local_transmission"]
HORIZON_LABELS = ["+1", "+2", "+3", "+4"]

TOL = 1e-9          # tolerance for the Frechet-style bound comparisons


class Report:
    def __init__(self) -> None:
        self.passed = 0
        self.failures: list[str] = []

    def check(self, ok: bool, label: str) -> bool:
        if ok:
            self.passed += 1
        else:
            self.failures.append(label)
        return ok


# ---------------------------------------------------------------------------
# Re-derivation of the anchor, independently of the generator.
# ---------------------------------------------------------------------------


def derive_anchor(repo: str):
    """Latest date <= cutoff reporting cumulative confirmed cases OR deaths.

    Returns (anchor_date, confirmed_at_anchor, deaths_at_anchor, n_case_rows).
    Also verifies that both cumulative channels are monotone non-decreasing.
    """
    path = os.path.join(repo, "data", "processed", "DRC_numerical_data_daily.csv")
    cases: dict[dt.date, int] = {}
    deaths: dict[dt.date, int] = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            d = dt.date.fromisoformat(row["date"].strip())
            c = row["national_cumulative_confirmed_cases"].strip()
            if c:
                cases[d] = int(float(c))
            k = row["national_cumulative_confirmed_deaths"].strip()
            if k:
                deaths[d] = int(float(k))

    for name, series in (("confirmed", cases), ("deaths", deaths)):
        prev = None
        for d in sorted(series):
            if prev is not None and series[d] < prev:
                raise SystemExit(
                    "in-repo %s series is not monotone at %s" % (name, d))
            prev = series[d]

    reported = [d for d in set(cases) | set(deaths) if d <= CUTOFF_DATE]
    if not reported:
        raise SystemExit("no DRC rows at or before the information cutoff")
    anchor = max(reported)
    return anchor, cases.get(anchor), deaths.get(anchor), len(cases)


def derive_horizons():
    """First four Sundays strictly after FORECAST_DATE.

    Weekday is computed from a fixed reference Sunday rather than with
    date.weekday(), so this does not merely repeat the generator's call.
    """
    reference_sunday = dt.date(2026, 9, 20)   # a Sunday in the in-repo series
    out = []
    d = FORECAST_DATE + dt.timedelta(days=1)
    while len(out) < N_HORIZONS:
        if (d - reference_sunday).days % 7 == 0:
            out.append(d)
        d += dt.timedelta(days=1)
    return out


# ---------------------------------------------------------------------------


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__)))))
    ap.add_argument("--csv", default=None)
    args = ap.parse_args()

    csv_path = args.csv or os.path.join(
        args.repo, "forecasts", "spread", "2026-09-29_full.csv")

    rep = Report()
    out = sys.stdout.write

    anchor, anchor_cases, anchor_deaths, n_rows = derive_anchor(args.repo)
    horizons = derive_horizons()
    expected_days = [(h - anchor).days for h in horizons]

    out("independent re-derivation from the repository\n")
    out("  anchor_date      : %s  (confirmed=%s, deaths=%s; %d dated case rows)\n"
        % (anchor, anchor_cases, anchor_deaths, n_rows))
    out("  horizons         : %s\n" % ", ".join(
        "%s(%s, %dd)" % (h, HORIZON_LABELS[i], expected_days[i])
        for i, h in enumerate(horizons)))
    out("  csv under test   : %s\n\n" % csv_path)

    if not os.path.exists(csv_path):
        out("FAIL: the forecast CSV does not exist.\n")
        return 1

    with open(csv_path, newline="", encoding="utf-8") as fh:
        text = fh.read()
    lines = [ln for ln in text.splitlines() if ln.strip()]
    rep.check(lines[0].strip() == EXPECTED_HEADER,
              "header mismatch: %r" % lines[0].strip())

    reader = csv.DictReader(text.splitlines())
    rows = list(reader)

    # ---- shape ----------------------------------------------------------
    rep.check(len(rows) == 80, "row count %d != 80" % len(rows))

    seen_countries = {r["neighbour_country"] for r in rows}
    rep.check(seen_countries == EXPECTED_NEIGHBOURS | {AGGREGATE},
              "neighbour set mismatch: unexpected=%s missing=%s"
              % (sorted(seen_countries - (EXPECTED_NEIGHBOURS | {AGGREGATE})),
                 sorted((EXPECTED_NEIGHBOURS | {AGGREGATE}) - seen_countries)))
    for bad in sorted(FORBIDDEN & seen_countries):
        rep.check(False, "forbidden neighbour_country present: %s" % bad)

    # ---- per-row field checks ------------------------------------------
    grid: dict[tuple[str, str, str], float] = {}
    for i, r in enumerate(rows, start=2):
        tag = "row %d (%s/%s/%s)" % (
            i, r["neighbour_country"], r["event"], r["horizon"])
        rep.check(r["forecast_date"] == FORECAST_DATE.isoformat(),
                  "%s: forecast_date %s" % (tag, r["forecast_date"]))
        rep.check(r["anchor_date"] == anchor.isoformat(),
                  "%s: anchor_date %s != %s" % (tag, r["anchor_date"], anchor))
        rep.check(r["source_countries"] == SOURCE_COUNTRIES,
                  "%s: source_countries %s" % (tag, r["source_countries"]))
        rep.check(r["event"] in EVENTS, "%s: bad event" % tag)
        rep.check(r["horizon"] in HORIZON_LABELS, "%s: bad horizon" % tag)

        if r["horizon"] in HORIZON_LABELS:
            k = HORIZON_LABELS.index(r["horizon"])
            rep.check(r["horizon_date"] == horizons[k].isoformat(),
                      "%s: horizon_date %s != %s"
                      % (tag, r["horizon_date"], horizons[k]))
            rep.check(int(r["days_from_anchor"]) == expected_days[k],
                      "%s: days_from_anchor %s != %d"
                      % (tag, r["days_from_anchor"], expected_days[k]))

        raw = r["probability"]
        rep.check(len(raw.split(".")[-1]) == 3 and "." in raw,
                  "%s: probability %r is not 3 decimal places" % (tag, raw))
        p = float(raw)
        rep.check(0.0 <= p <= 1.0, "%s: probability %s out of [0,1]" % (tag, p))
        key = (r["neighbour_country"], r["event"], r["horizon"])
        rep.check(key not in grid, "%s: duplicate row" % tag)
        grid[key] = p

    # ---- completeness of the grid ---------------------------------------
    for c in sorted(EXPECTED_NEIGHBOURS | {AGGREGATE}):
        for e in EVENTS:
            for h in HORIZON_LABELS:
                rep.check((c, e, h) in grid, "missing cell %s/%s/%s" % (c, e, h))

    if rep.failures:
        out("aborting the coherence checks: the grid is incomplete.\n")
        for f in rep.failures:
            out("  FAIL  %s\n" % f)
        return 1

    # ---- coherence -------------------------------------------------------
    for c in sorted(EXPECTED_NEIGHBOURS | {AGGREGATE}):
        for e in EVENTS:
            vals = [grid[(c, e, h)] for h in HORIZON_LABELS]
            for k in range(1, N_HORIZONS):
                rep.check(vals[k] >= vals[k - 1] - TOL,
                          "%s/%s not non-decreasing at %s: %s"
                          % (c, e, HORIZON_LABELS[k], vals))
        for h in HORIZON_LABELS:
            rep.check(grid[(c, "local_transmission", h)]
                      <= grid[(c, "imported_case", h)] + TOL,
                      "%s at %s: local %.3f > imported %.3f"
                      % (c, h, grid[(c, "local_transmission", h)],
                         grid[(c, "imported_case", h)]))

    # ---- ANY_NEIGHBOUR bounds -------------------------------------------
    for e in EVENTS:
        for h in HORIZON_LABELS:
            per = [grid[(c, e, h)] for c in sorted(EXPECTED_NEIGHBOURS)]
            any_p = grid[(AGGREGATE, e, h)]
            lo, hi = max(per), min(1.0, sum(per))
            rep.check(lo - TOL <= any_p <= hi + TOL,
                      "ANY %s %s: %.3f outside [%.3f, %.3f]"
                      % (e, h, any_p, lo, hi))
            out("  ANY %-18s %s : %.3f   in [max=%.3f, sum=%.3f]\n"
                % (e, h, any_p, lo, hi))

    # ---- summary ---------------------------------------------------------
    out("\ntop imported_case probabilities at +4:\n")
    for c, p in sorted(((c, grid[(c, "imported_case", "+4")])
                        for c in EXPECTED_NEIGHBOURS),
                       key=lambda t: -t[1]):
        out("  %-27s %.3f\n" % (c, p))

    out("\nchecks passed : %d\n" % rep.passed)
    out("checks failed : %d\n" % len(rep.failures))
    for f in rep.failures:
        out("  FAIL  %s\n" % f)
    out("RESULT: %s\n" % ("PASS" if not rep.failures else "FAIL"))
    return 1 if rep.failures else 0


if __name__ == "__main__":
    sys.exit(main())
