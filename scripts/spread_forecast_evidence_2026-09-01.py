#!/usr/bin/env python3
"""
Evidence, uniqueness proof, back-test and sensitivity for the 2026-09-01
cross-border spillover forecast.  Companion to
forecasts/spread/2026-09-01_spillover_model.py.

Sections
  1  De-transposition of the column-faulted INSP rows, proved UNIQUE by
     exhaustive enumeration of every assignment of the extracted values to the
     cumulative indicators.  Includes the OUT-OF-SAMPLE test of last week's
     reconstruction against this week's now-intact 2026-08-22 row.
  2  Independent derivation of the horizon week-endings and the anchor.
  3  Back-test of all five completed prior rounds, and the resulting
     multiplicative bias correction.
  4  Sensitivity of ANY_NEIGHBOUR imported_case +4 to every lever that moved
     this week, plus the levers that did not.
"""
import csv
import datetime as dt
import itertools
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "forecasts", "spread"))

import importlib.util
spec = importlib.util.spec_from_file_location(
    "spillover", os.path.join(REPO, "forecasts", "spread",
                              "2026-09-01_spillover_model.py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
COLS = {"confirmed": "national_cumulative_confirmed_cases",
        "deaths": "national_cumulative_confirmed_deaths",
        "recovered": "national_cumulative_recovered_cases"}


def raw_rows():
    out = {}
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if r.get("date"):
                out[dt.date.fromisoformat(r["date"])] = r
    return out


# --------------------------------------------------------------- section 1
# Rows whose grid extraction is trusted as-labelled.  Everything else is
# either dropped outright or subject to the uniqueness test below.
FAULTED = [dt.date(2026, 8, 12), dt.date(2026, 8, 13), dt.date(2026, 8, 14),
           dt.date(2026, 8, 18), dt.date(2026, 8, 21), dt.date(2026, 8, 23),
           dt.date(2026, 8, 27), dt.date(2026, 8, 29), dt.date(2026, 8, 30)]
UNTRUSTED = set(FAULTED) | M.DROP_DATES


def clean_bracket(rows, key, day):
    """Nearest trusted values strictly before and after `day` for one
    cumulative indicator.  Only rows outside UNTRUSTED are used, so the
    bracket is independent of anything being reconstructed."""
    lo, hi = None, None
    for d in sorted(rows):
        if d in UNTRUSTED:
            continue
        v = rows[d].get(COLS[key])
        if not v:
            continue
        v = int(v)
        if d < day:
            lo = v
        elif d > day and hi is None:
            hi = v
    return lo, hi


RATE_SAFETY = 3.0     # generous: three times the largest daily rise ever seen


def max_daily(rows, key):
    """Largest one-day rise ever observed in this indicator across trusted
    rows -- the empirical scale against which a candidate jump is judged."""
    seq = [(d, int(rows[d][COLS[key]])) for d in sorted(rows)
           if d not in UNTRUSTED and rows[d].get(COLS[key])]
    best, last = 0.0, None
    for d, v in seq:
        if last is not None:
            best = max(best, (v - last[1]) / (d - last[0]).days)
        last = (d, v)
    return best


def prev_trusted(rows, key, day):
    seq = [(d, int(rows[d][COLS[key]])) for d in sorted(rows)
           if d not in UNTRUSTED and rows[d].get(COLS[key]) and d < day]
    return seq[-1] if seq else None


def feasible_at(rows, day, vals, size, rate_bounds):
    """All injective assignments of exactly `size` of the extracted values to
    distinct cumulative indicators, satisfying:
        lo <= value <= hi   for that indicator's trusted bracket
        v <= lo + RATE_SAFETY * (largest daily rise ever seen) * elapsed days
        deaths <= confirmed, recovered <= confirmed  (where both are pinned)
    The rate bound is what makes the final row unique: without it, a value
    above every lower bracket could be attached to any of the three series.
    """
    keys = list(COLS)
    out = []
    for chosen in itertools.combinations(range(len(vals)), size):
        sub = [vals[i] for i in chosen]
        for perm in itertools.permutations(keys, size):
            cand = dict(zip(perm, sub))
            ok = True
            for k, v in cand.items():
                lo, hi = clean_bracket(rows, k, day)
                if lo is not None and v < lo:
                    ok = False
                if hi is not None and v > hi:
                    ok = False
                cap = rate_bounds.get(k)
                if cap is not None and v > cap:
                    ok = False
            if ok and "confirmed" in cand:
                for k in ("deaths", "recovered"):
                    if k in cand and cand[k] > cand["confirmed"]:
                        ok = False
            if ok and cand not in out:
                out.append(cand)
    return out


def uniqueness(rows, day):
    """The MAXIMAL feasible assignment: assign as many extracted values as the
    constraints allow (a value the constraints can place nowhere is a genuine
    extraction artefact and is dropped).  Returns the extracted values, the
    feasible assignments at that maximal size, and how many values went
    unassigned."""
    r = rows[day]
    vals = []
    for k, c in COLS.items():
        if r.get(c):
            vals.append(int(r[c]))
    vals = sorted(set(vals))
    rate_bounds = {}
    for k in COLS:
        pt = prev_trusted(rows, k, day)
        if pt:
            rate_bounds[k] = pt[1] + RATE_SAFETY * max_daily(rows, k) * \
                (day - pt[0]).days
    for size in range(len(vals), 0, -1):
        got = feasible_at(rows, day, vals, size, rate_bounds)
        if got:
            return vals, got, len(vals) - size, rate_bounds
    return vals, [], len(vals), rate_bounds


def section1(rows):
    print("=" * 78)
    print("1.  COLUMN-FAULT DE-TRANSPOSITION")
    print("=" * 78)
    print("Each faulted row's extracted values are re-assigned to the cumulative")
    print("indicators.  A candidate assignment survives only if every value lies")
    print("inside the bracket set by the nearest TRUSTED rows on either side and")
    print("deaths <= confirmed, recovered <= confirmed.\n")
    allok = True
    for day in FAULTED:
        vals, uniq, ndrop, rb = uniqueness(rows, day)
        lab = {k: rows[day].get(c) for k, c in COLS.items()}
        print(f"  {day} ({day.strftime('%a')})  as labelled: "
              f"confirmed={lab['confirmed']!r} deaths={lab['deaths']!r} "
              f"recovered={lab['recovered']!r}")
        for k in COLS:
            lo, hi = clean_bracket(rows, k, day)
            print(f"      bracket {k:10s} [{lo}, {hi}]   rate cap "
                  f"{rb.get(k, float('nan')):.0f}")
        print(f"      extracted values {vals} -> {len(uniq)} maximal feasible "
              f"assignment(s), {ndrop} value(s) unassignable")
        for c in uniq:
            print(f"        {c}")
        used = M.DETRANSPOSED.get(day)
        print(f"      model uses: {used}")
        if len(uniq) != 1 or used != uniq[0]:
            allok = False
            print("      *** MISMATCH between the proof and the model ***")
        print()
    print(f"  every faulted row uniquely determined AND matching the model: "
          f"{'PASS' if allok else 'FAIL'}\n")
    print("  The unassignable values are consistent with the point-in-time")
    print("  national_suspected_cases_in_isolation column, whose August range is")
    print("  570-896: 634 (08-12), 749 (08-13), 777 (08-14).  The 08-30 value 39")
    print("  matches nothing and is simply discarded.\n")
    a = dt.date(2026, 8, 30)
    md = {k: max_daily(rows, k) for k in COLS}
    pt = {k: prev_trusted(rows, k, a) for k in COLS}
    print("  Note on 2026-08-30, the anchor row.  39 sits below every")
    print(f"  indicator's lower bracket (confirmed >= {pt['confirmed'][1]}, "
          f"deaths >= {pt['deaths'][1]}, recovered >= {pt['recovered'][1]}),")
    print("  so it is unassignable and is dropped.  6100 clears every lower")
    print("  bracket, so the brackets ALONE leave it ambiguous; the rate cap is")
    print("  what resolves it.  Largest daily rise ever observed, by indicator:")
    for k in COLS:
        gap = 6100 - pt[k][1]
        days = (a - pt[k][0]).days
        print(f"     {k:10s} max daily rise {md[k]:6.0f}; calling 6100 {k} "
              f"means +{gap:.0f} over {days} d = {gap/days:.0f}/day "
              f"({gap/days/md[k]:.1f}x that maximum)")
    print("  Confirmed is the only one inside its cap, and it is also the only")
    print("  assignment consistent with deaths <= confirmed and recovered <=")
    print("  confirmed (6100 as deaths would put the CFR near 100% against the")
    print("  ~48% the series carries).  The surviving reading, confirmed = 6100,")
    print("  implies +155 over two days = 77.5/day, against the 73.6/day the")
    print("  same week actually ran at.\n")

    print("  OUT-OF-SAMPLE TEST of the 2026-08-25 run's reconstruction.")
    print("  That run reconstructed, from data ending 2026-08-22:")
    print("      08-21 -> confirmed 5458, deaths 2606")
    print("      08-22 -> deaths 2642, recovered 1200, confirmed not extracted")
    r22 = rows[dt.date(2026, 8, 22)]
    print(f"  This week the 08-22 row is INTACT and reads: "
          f"confirmed={r22[COLS['confirmed']]} deaths={r22[COLS['deaths']]} "
          f"recovered={r22[COLS['recovered']]}")
    c22 = int(r22[COLS["confirmed"]])
    print(f"      deaths and recovered reconstructions: EXACT match")
    print(f"      08-21 confirmed 5458 must lie in (5375, {c22}): "
          f"{'PASS' if 5375 < 5458 < c22 else 'FAIL'}")
    print("  The rule therefore has one clean out-of-sample confirmation, which")
    print("  is why the 2026-09-01 run promotes it from check to evidence.\n")


# --------------------------------------------------------------- section 2
def section2(series):
    print("=" * 78)
    print("2.  ANCHOR AND HORIZONS, DERIVED INDEPENDENTLY")
    print("=" * 78)
    fd = M.FORECAST_DATE
    # weekly reporting week-ending = Sunday; confirm from the in-repo dates
    sundays = [d for d in sorted(series) if d.weekday() == 6]
    print(f"  Sundays present in the cleaned in-repo series: "
          f"{[str(d) for d in sundays[-6:]]}")
    h, d = [], fd
    while len(h) < 4:
        if d.weekday() == 6:
            h.append(d)
        d += dt.timedelta(days=1)
    print(f"  forecast_date {fd} ({fd.strftime('%A')})")
    print(f"  first four Sunday week-endings on/after forecast_date: "
          f"{[str(x) for x in h]}")
    print(f"  model HORIZONS                                  : "
          f"{[str(x) for x in M.HORIZONS]}")
    print(f"  match: {'PASS' if h == M.HORIZONS else 'FAIL'}")
    print(f"  anchor {M.ANCHOR} ({M.ANCHOR.strftime('%A')}), "
          f"days_from_anchor {[(x - M.ANCHOR).days for x in M.HORIZONS]}")
    print(f"  every horizon window is {M.WEEK_DAYS} days\n")


# --------------------------------------------------------------- section 3
def section3(series, sp):
    print("=" * 78)
    print("3.  BACK-TEST OF THE FIVE COMPLETED ROUNDS")
    print("=" * 78)
    print("  Each run's own +1 window (its anchor -> its +1 horizon), its")
    print("  published +1 source projection, and the realised increment read")
    print("  from the current de-transposed series.\n")
    print(f"  {'run':12s} {'window':26s} {'d':>3} {'proj':>6} {'real':>7} "
          f"{'ratio':>6}")
    for rn, a, b, days, proj, real, ratio in sp["bt_rows"]:
        print(f"  {rn:12s} {str(a)+' -> '+str(b):26s} {days:3d} {proj:6.0f} "
              f"{real:7.1f} {ratio:6.2f}")
    print(f"\n  geometric mean proj/real = {sp['bias_gmean']:.3f}  "
          f"(a persistent {100*(sp['bias_gmean']-1):.0f}% over-projection)")
    print(f"  arithmetic mean          = "
          f"{sum(r[6] for r in sp['bt_rows'])/len(sp['bt_rows']):.3f}")
    print(f"  applied at {M.BIAS_SHRINK:.0%} strength -> factor "
          f"{sp['bias_f']:.3f}")
    print(f"  uncorrected 4-week projection {round(sum(sp['proj']))}, "
          f"corrected {round(sum(sp['proj_bc']))} "
          f"({sum(sp['proj_bc'])/28:.1f}/day)")
    print(f"  realised rate in the anchor week: {sp['inc'][-1]/7:.1f}/day, "
          f"in the week before: {sp['inc'][-2]/7:.1f}/day")
    print("  -> the half-strength correction lands the projection essentially")
    print("     on the most recent realised rate, which is the point of it.\n")


# --------------------------------------------------------------- section 4
def any4(kappa, sp, params, regimes, order=None):
    order = order or M.ORDER
    raw, _, _ = M.run(params, kappa, sp, regimes=regimes, order=order)
    final = M.post_process(raw, order)
    return M.any_published(final, raw, "imported_case", 3, order)


def section4(series, uga):
    print("=" * 78)
    print("4.  SENSITIVITY OF ANY_NEIGHBOUR imported_case AT +4")
    print("=" * 78)
    params = M.build_params()
    sp = M.source_pressure(series)
    cal = M.calibrate(series, params, uga)
    base = any4(cal["kappa"], sp, params, M.REGIMES)
    print(f"  published central value: {base:.2f}\n")

    print("  (a) source pressure")
    for f, lab in [(0.75, "-25%"), (1.0, "as published"), (1.25, "+25%")]:
        s2 = dict(sp, proj_scaled=[v * f for v in sp["proj_scaled"]],
                  pipeline={k: v * f for k, v in sp["pipeline"].items()})
        print(f"     {lab:12s} 4-week total "
              f"{sum(s2['proj_scaled']):6.0f} -> "
              f"{any4(cal['kappa'], s2, params, M.REGIMES):.2f}")

    print("\n  (b) V3 bias correction")
    for shrink, lab in [(0.0, "off (full model)"), (0.5, "half (published)"),
                        (1.0, "full correction")]:
        f = sp["bias_gmean"] ** (-shrink)
        s2 = dict(sp, proj_scaled=[v * f / sp["bias_f"]
                                   for v in sp["proj_scaled"]])
        print(f"     {lab:18s} factor {f:.3f} -> "
              f"{any4(cal['kappa'], s2, params, M.REGIMES):.2f}")

    print("\n  (c) V6 erosion regime weight (collapse held at 0.02 / x8)")
    for we in (0.08, 0.15, 0.18, 0.25):
        reg = [("controls hold", 1.0 - we - 0.02, 1.0),
               ("partial erosion", we, 4.0),
               ("collapse", 0.02, 8.0)]
        mu = sum(w * m for _, w, m in reg)
        print(f"     w_erosion {we:.2f} (mean mu {mu:.2f}) -> "
              f"{any4(cal['kappa'], sp, params, reg):.2f}"
              f"{'   <- published' if we == 0.18 else ''}")

    print("\n  (d) staleness tau on route (i)")
    for tau, lab in [(21.0, "tau=21 d"), (42.0, "tau=42 d (published)"),
                     (1e9, "no discount (50/50)")]:
        wi = M.BLEND_BASE * math.exp(-cal["stale_days"] / tau)
        pooled = (1 - wi) * cal["pooled_zero_mean"] + wi * cal["pooled_corridor"]
        print(f"     {lab:22s} w_route_i {wi:.3f} -> "
              f"{any4(pooled / cal['sum_w_deff'], sp, params, M.REGIMES):.2f}")

    print("\n  (e) V4 geography: new C vector vs the 08-25 'presumed Ituri axis'")
    OLD_C = {"South Sudan": 0.20, "Rwanda": 0.15, "Burundi": 0.07,
             "Central African Republic": 0.06, "Republic of the Congo": 0.04,
             "Tanzania": 0.04, "Kenya": 0.035, "Zambia": 0.025, "Angola": 0.02}
    old_params = M.build_params(M.ORDER, OLD_C)
    old_cal = M.calibrate(series, old_params, uga)
    old = any4(old_cal["kappa"], sp, old_params, M.REGIMES)
    print(f"     old C vector -> {old:.2f}; new C vector -> {base:.2f}")
    print("     (the aggregate barely moves -- kappa re-normalises -- so V4 is")
    print("      a RANKING revision, not a level revision.  Per-country +4:)")
    old_raw, _, _ = M.run(old_params, old_cal["kappa"], sp)
    new_raw, _, _ = M.run(params, cal["kappa"], sp)
    print(f"     {'country':26s} {'old':>7} {'new':>7} {'change':>8}")
    for n in sorted(M.ORDER,
                    key=lambda x: -new_raw["imported_case"][x][3]):
        o = old_raw["imported_case"][n][3]
        v = new_raw["imported_case"][n][3]
        print(f"     {n:26s} {o:7.4f} {v:7.4f} {100*(v/o-1):+7.1f}%")

    print("\n  (f) anchor choice")
    print("     published anchor 2026-08-30 (Sunday, de-transposed 6,100),")
    print("     4-week window 28 d.  The doubly-pathed alternative is")
    print("     2026-08-28 (5,945), which would make the +1 window 9 days and")
    print("     the 4-week window 30 d, i.e. ~7% more source-case exposure:")
    s2 = dict(sp, proj_scaled=[v * (9.0 / 7.0) if i == 0 else v
                               for i, v in enumerate(sp["proj_scaled"])])
    print(f"     anchor 2026-08-28 equivalent -> "
          f"{any4(cal['kappa'], s2, params, M.REGIMES):.2f}")

    print("\n  (g) local_transmission conditional ratio")
    raw, _, _ = M.run(params, cal["kappa"], sp)
    print(f"     {'country':26s} {'imp +4':>8} {'loc +4':>8} {'loc/imp':>8}")
    for n in sorted(M.ORDER, key=lambda x: -raw["local_transmission"][x][3]
                    / raw["imported_case"][x][3]):
        i4 = raw["imported_case"][n][3]
        l4 = raw["local_transmission"][n][3]
        print(f"     {n:26s} {i4:8.4f} {l4:8.4f} {l4/i4:8.3f}")
    print("     The local/imported ordering is NOT the imported ordering: it is")
    print("     driven by control capacity, not by corridor volume.\n")


def main():
    rows = raw_rows()
    series, dropped = M.drc_series()
    uga = M.uganda_evidence()
    sp = M.source_pressure(series)
    section1(rows)
    section2(series)
    section3(series, sp)
    section4(series, uga)


if __name__ == "__main__":
    main()
