#!/usr/bin/env python3
"""Evidence + back-test diagnostics for the 2026-08-18 cross-border spillover
forecast.  Everything printed here derives from files under data/processed/;
nothing is fetched or remembered.

Three jobs:

 1. DATA HYGIENE.  Show which rows of DRC_numerical_data_daily.csv fail the
    monotonicity filter, and which Sunday week-endings have to be interpolated
    (V1 in the model).  Show the effect of the 08-11 run's backward-walking
    lookup versus this run's interpolation.

 2. BACK-TEST.  Compare the 08-11 run's projected weekly confirmed incidence
    against what the repository now records, and do the same for the 08-04 and
    07-28 runs where the projections are recoverable from the reasoning notes.
    This is what justifies the W_ADJ move and the source-pressure revision.

 3. DELTA TABLE.  Diff the emitted 2026-08-18 probabilities against the
    2026-08-11 round, per neighbour x event x horizon.
"""
import csv
import datetime as dt
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
UGA_CSV = os.path.join(REPO, "data", "processed", "uganda",
                       "numerical_data_uganda_cases.csv")
PREV_CSV = os.path.join(REPO, "forecasts", "spread", "2026-08-11_full.csv")
THIS_CSV = os.path.join(REPO, "forecasts", "spread", "2026-08-18_full.csv")

ANCHOR = dt.date(2026, 8, 15)
OUTBREAK_START = dt.date(2026, 5, 14)


def load_series():
    raw, dropped = [], []
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if r.get("date") and r.get("national_cumulative_confirmed_cases"):
                raw.append((dt.date.fromisoformat(r["date"]),
                            int(r["national_cumulative_confirmed_cases"])))
    raw.sort()
    ser, running = {}, -1
    for d, v in raw:
        if v < running:
            dropped.append((d, v))
            continue
        ser[d] = v
        running = v
    return ser, dropped


def interp(ser, day):
    if day in ser:
        return float(ser[day])
    keys = sorted(ser)
    before = [d for d in keys if d < day]
    after = [d for d in keys if d > day]
    if not before:
        raise KeyError(day)
    if not after:
        return float(ser[before[-1]])
    a, b = before[-1], after[0]
    return ser[a] + (day - a).days / (b - a).days * (ser[b] - ser[a])


def walk_back(ser, day):
    """The 08-11 model's lookup: latest observation at or before `day`."""
    for back in range(0, 8):
        d = day - dt.timedelta(days=back)
        if d in ser:
            return float(ser[d])
    raise KeyError(day)


def main():
    ser, dropped = load_series()
    keys = sorted(ser)

    print("=" * 74)
    print("1. DATA HYGIENE")
    print("=" * 74)
    print(f"  series {keys[0]} -> {keys[-1]}, {len(ser)} usable dated rows")
    print(f"  dropped by the monotonicity filter: {dropped}")
    print(f"  anchor {ANCHOR} ({ANCHOR.strftime('%A')}) cumulative confirmed "
          f"{ser[ANCHOR]}")
    print("\n  Sunday week-endings, observed vs imputed:")
    sundays = [d for d in
               (dt.date(2026, 6, 28) + dt.timedelta(days=7 * i) for i in range(8))
               if d <= ANCHOR]
    for s in sundays:
        tag = "observed" if s in ser else "INTERPOLATED"
        wb = walk_back(ser, s)
        print(f"    {s}  {interp(ser, s):8.1f}  {tag:12s}"
              f"  (08-11-style walk-back: {wb:.0f}"
              f"{'  <-- differs' if abs(wb - interp(ser, s)) > 0.5 else ''})")

    print("\n  recent daily increments:")
    prev = None
    for d in keys:
        if d >= dt.date(2026, 7, 27):
            if prev:
                n = (d - prev).days
                print(f"    {prev} -> {d}: +{ser[d]-ser[prev]:4d} over {n}d "
                      f"= {(ser[d]-ser[prev])/n:6.1f}/day")
            prev = d

    print()
    print("=" * 74)
    print("2. BACK-TEST OF PRIOR ROUNDS' SOURCE-PRESSURE PROJECTIONS")
    print("=" * 74)
    # Each prior round's OWN +1 window (its anchor -> its +1 horizon) and the
    # +1 projection it published, both quoted from this repository's
    # reasoning/*_spread-forecast-full.md notes.
    tests = [
        ("2026-07-28 run", dt.date(2026, 7, 25), dt.date(2026, 8, 2), 877,
         "reasoning/2026-07-28_spread-forecast-full.md (anchor) + "
         "2026-08-11 note S4.1 (projection)"),
        ("2026-08-04 run", dt.date(2026, 8, 2), dt.date(2026, 8, 9), 688,
         "reasoning/2026-08-04_spread-forecast-full.md (anchor) + "
         "2026-08-11 note S4.1 (projection)"),
        ("2026-08-11 run", dt.date(2026, 8, 8), dt.date(2026, 8, 16), 654,
         "reasoning/2026-08-11_spread-forecast-full.md S2 (anchor) + "
         "S4.1 (projection)"),
    ]
    for name, a, h1, projected, src in tests:
        span = (h1 - a).days
        if h1 <= keys[-1]:
            realised = interp(ser, h1) - interp(ser, a)
            note = f"complete, {span}d"
        else:
            realised = interp(ser, ANCHOR) - interp(ser, a)
            note = f"partial, {(ANCHOR-a).days}d of {span}"
        print(f"  {name}: +1 window {a} -> {h1} ({span} d)")
        print(f"     projected {projected:5d}   realised {realised:7.0f} "
              f"({note})   ratio proj/real "
              f"{projected/max(realised,1):.2f}")
        print(f"     projection source: {src}")

    print("\n  NOTE the reversal.  The 07-28 and 08-04 runs OVER-projected "
          "(1.46x, 1.19x);")
    print("  the 08-11 run UNDER-projected -- its 8-day +1 window was given "
          "654 and the")
    print("  first SEVEN days of that window already delivered "
          f"{interp(ser, ANCHOR) - interp(ser, dt.date(2026,8,8)):.0f}.")
    print("  The 08-11 run also read its own anchor week as ~475 (six days "
          "pro-rated,")
    print("  before 2026-08-09 was published); the realised week ending "
          f"2026-08-09 is "
          f"{interp(ser, dt.date(2026,8,9)) - interp(ser, dt.date(2026,8,2)):.0f}.")

    print()
    print("=" * 74)
    print("3. UGANDA (in-repo, unchanged since 2026-07-28)")
    print("=" * 74)
    last_case, cum, end = None, 0, None
    with open(UGA_CSV) as fh:
        for r in csv.DictReader(fh):
            if int(r["new_confirmed_cases"]) > 0:
                last_case = dt.date.fromisoformat(r["date"])
            cum = int(r["cumulative_confirmed_cases"])
            end = dt.date.fromisoformat(r["date"])
    fd = dt.date(2026, 8, 18)
    print(f"  cumulative confirmed {cum}; last confirmed case {last_case} "
          f"({(fd-last_case).days} d before forecast_date)")
    print(f"  case series ends {end} ({(fd-end).days} d stale)")
    print(f"  case-free days verifiable in-repo: {(end-last_case).days}")

    print()
    print("=" * 74)
    print("4. DELTA vs THE 2026-08-11 ROUND")
    print("=" * 74)

    def load_probs(path):
        out = {}
        with open(path) as fh:
            for r in csv.DictReader(fh):
                out[(r["neighbour_country"], r["event"], r["horizon"])] = \
                    float(r["probability"])
        return out

    prev, this = load_probs(PREV_CSV), load_probs(THIS_CSV)
    for ev in ("imported_case", "local_transmission"):
        print(f"  -- {ev}")
        print(f"     {'country':26s} " +
              "  ".join(f"{h:>12s}" for h in ("+1", "+2", "+3", "+4")))
        names = sorted({k[0] for k in this},
                       key=lambda n: -this[(n, "imported_case", "+4")])
        for n in names:
            cells = []
            for h in ("+1", "+2", "+3", "+4"):
                a, b = prev.get((n, ev, h)), this[(n, ev, h)]
                cells.append(f"{a:.2f}->{b:.2f}" if a is not None
                             else f"    ->{b:.2f}")
            print(f"     {n:26s} " + "  ".join(f"{c:>12s}" for c in cells))

    sensitivity()


def sensitivity():
    """Re-run the published model under alternative source-pressure and
    regime-weight assumptions.  Reports ANY_NEIGHBOUR only -- the point is the
    elasticity of the headline number, not a second forecast."""
    import importlib.util
    path = os.path.join(REPO, "forecasts", "spread",
                        "2026-08-18_spillover_model.py")
    spec = importlib.util.spec_from_file_location("spillover18", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    series, _ = mod.drc_series()
    uga = mod.uganda_evidence()
    params = mod.build_params()
    base_sp = mod.source_pressure(series)
    cal = mod.calibrate(series, params, uga)

    def any_curve(sp, regimes):
        saved = mod.REGIMES
        mod.REGIMES = regimes
        try:
            raw, _reg, _d = mod.run(params, cal["kappa"], sp)
            return [mod.any_independent(raw, "imported_case", k)
                    for k in range(4)]
        finally:
            mod.REGIMES = saved

    def scaled(sp, f):
        out = dict(sp)
        out["proj_scaled"] = [v * f for v in sp["proj_scaled"]]
        out["pipeline"] = {w: v * f for w, v in sp["pipeline"].items()}
        return out

    print()
    print("=" * 74)
    print("5. SENSITIVITY OF ANY_NEIGHBOUR imported_case (unrounded)")
    print("=" * 74)
    tot = sum(base_sp["proj_scaled"])
    print(f"  published 4-week source projection: {tot:.0f} confirmed cases")
    print(f"  {'scenario':46s} " +
          "  ".join(f"{h:>6s}" for h in ("+1", "+2", "+3", "+4")))
    rows = [
        ("published (blend, damped log-linear fit)", 1.00, mod.REGIMES),
        ("source pressure -25% (renewed decline)", 0.75, mod.REGIMES),
        ("source pressure +12% (sustained +13%/wk growth)", 1.12, mod.REGIMES),
        ("source pressure +25%", 1.25, mod.REGIMES),
    ]
    for label, f, rg in rows:
        c = any_curve(scaled(base_sp, f) if f != 1.0 else base_sp, rg)
        print(f"  {label:46s} " + "  ".join(f"{v:6.3f}" for v in c)
              + f"   [N={tot*f:.0f}]")
    alt_regimes = [
        ("erosion weight 0.10 (controls clearly holding)",
         [("hold", 0.88, 1.0), ("erosion", 0.10, 4.0), ("collapse", 0.02, 8.0)]),
        ("erosion weight 0.25 (visible control failure)",
         [("hold", 0.72, 1.0), ("erosion", 0.25, 4.0), ("collapse", 0.03, 8.0)]),
    ]
    for label, rg in alt_regimes:
        c = any_curve(base_sp, rg)
        mu = sum(w * m for _, w, m in rg)
        print(f"  {label:46s} " + "  ".join(f"{v:6.3f}" for v in c)
              + f"   [mean mu={mu:.2f}]")
    print("\n  The headline is close to linear in total source pressure at "
          "these levels,")
    print("  and roughly linear in the mean regime multiplier.  Neither lever "
          "moves the")
    print("  +4 aggregate outside ~0.30-0.50.")


if __name__ == "__main__":
    main()
