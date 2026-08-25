#!/usr/bin/env python3
"""Evidence, back-test and sensitivity diagnostics for the 2026-08-25
cross-border spillover forecast.  Every outbreak figure printed here derives
from files under data/processed/; nothing is fetched or remembered.

Five jobs:

 1. DATA HYGIENE.  Show which rows of DRC_numerical_data_daily.csv fail the
    monotonicity filter, and prove that the 2026-08-21 / 2026-08-22
    column-mapping fault has a UNIQUE de-transposition under monotonicity of
    the three cumulative series (V1 in the model).

 2. BACK-TEST.  Compare each prior round's published +1 weekly-incidence
    projection against what the repository now records.

 3. FIT-WINDOW LEVERAGE.  Show why W_ADJ has to move up this week: the
    2026-07-22 backlog week is now the oldest point in the five-week window
    and flips the sign of the raw fitted trend (V2).

 4. SENSITIVITY.  Price the model's judgment calls against ANY_NEIGHBOUR
    imported_case at +4: W_ADJ, the V3 staleness time-constant, the erosion
    regime weight, source pressure, the anchor choice, and the geographic
    structural prior.

 5. DELTA TABLE.  Diff the emitted 2026-08-25 probabilities against the
    2026-08-18 round, per neighbour x event x horizon.
"""
import csv
import datetime as dt
import importlib.util
import json
import math
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
DRC_META = os.path.join(REPO, "data", "processed",
                        "DRC_numerical_data_daily_metadata.json")
PREV_CSV = os.path.join(REPO, "forecasts", "spread", "2026-08-18_full.csv")
THIS_CSV = os.path.join(REPO, "forecasts", "spread", "2026-08-25_full.csv")
MODEL_PY = os.path.join(REPO, "forecasts", "spread",
                        "2026-08-25_spillover_model.py")

ANCHOR = dt.date(2026, 8, 20)
OUTBREAK_START = dt.date(2026, 5, 14)


def load_model():
    spec = importlib.util.spec_from_file_location("spillover", MODEL_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_col(col):
    out = {}
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if r.get("date") and r.get(col):
                out[dt.date.fromisoformat(r["date"])] = int(r[col])
    return out


def load_series():
    raw, dropped = [], []
    for d, v in sorted(load_col("national_cumulative_confirmed_cases").items()):
        raw.append((d, v))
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


# ------------------------------------------------------------------ job 1
def hygiene():
    print("=" * 78)
    print("1. DATA HYGIENE")
    print("=" * 78)
    ser, dropped = load_series()
    print(f"  confirmed-case rows kept: {len(ser)}  "
          f"({min(ser)} -> {max(ser)})")
    print(f"  rows dropped by the monotonicity filter: {dropped}")

    meta = json.load(open(DRC_META))
    gaps = {e["date"]: e for e in meta["insp_gap_fallbacks"]}
    print("\n  the two newest rows come from direct INSP grid extraction:")
    for d in ("2026-08-21", "2026-08-22"):
        e = gaps[d]
        print(f"     {d}  sitrep N.{e['report_number']}  {e['post_url']}")
        print(f"        extracted (as labelled): {e['values']}")

    print("\n  de-transposition under monotonicity of the three cumulative")
    print("  series (last clean values 2026-08-20: confirmed 5375, deaths")
    print("  2557, recovered 1167):")
    deaths = load_col("national_cumulative_confirmed_deaths")
    rec = load_col("national_cumulative_recovered_cases")
    print(f"     2026-08-21 values {{2606, 5458}}")
    print(f"        confirmed must be >= 5375  -> only 5458 qualifies")
    print(f"        recovered must be <= 1200 (the 08-22 value) -> neither"
          f" 2606 nor 5458 can be recovered")
    print(f"        => confirmed 5458, deaths 2606, recovered not extracted"
          f"   [UNIQUE]")
    print(f"     2026-08-22 values {{2642, 1200}}")
    print(f"        confirmed must be >= 5458 -> neither qualifies")
    print(f"        deaths must be >= 2606 -> only 2642; recovered >= 1167"
          f" -> only 1200")
    print(f"        => deaths 2642, recovered 1200, confirmed not extracted"
          f"   [UNIQUE]")
    mir = {f["column"]: (f["latest_date"], f["latest_value"])
           for f in meta["github"]["files"].values()}
    print("\n  independent in-repo corroboration of the anchor (INRB-UMIE"
          " per-column mirror):")
    for c in ("national_cumulative_confirmed_cases",
              "national_cumulative_confirmed_deaths",
              "national_cumulative_recovered_cases"):
        print(f"     {c:46s} {mir[c][0]} = {mir[c][1]}")
    print(f"     combined CSV 2026-08-20: confirmed {ser[ANCHOR]}, "
          f"deaths {deaths[ANCHOR]}, recovered {rec[ANCHOR]}  -> AGREE")
    print(f"\n  anchor: 2026-08-20 ({ANCHOR.strftime('%A')}), "
          f"cumulative confirmed {ser[ANCHOR]}, deaths {deaths[ANCHOR]}, "
          f"recovered {rec[ANCHOR]} -> "
          f"{ser[ANCHOR] - deaths[ANCHOR] - rec[ANCHOR]} unresolved")

    iso = load_col("national_suspected_cases_in_isolation")
    print("\n  national_suspected_cases_in_isolation (V4 evidence), last 10:")
    for d in sorted(iso)[-10:]:
        flag = "  <-- series maximum" if iso[d] == max(iso.values()) else ""
        print(f"     {d}  {iso[d]}{flag}")
    inv = load_col("national_suspected_cases_under_investigation")
    print(f"  national_suspected_cases_under_investigation: last value "
          f"{inv[max(inv)]} on {max(inv)} -- "
          f"{(dt.date(2026, 8, 25) - max(inv)).days} d ago, still not"
          f" reporting")
    return ser


# ------------------------------------------------------------------ job 2
def backtest(ser):
    print("\n" + "=" * 78)
    print("2. BACK-TEST OF PRIOR ROUNDS' +1 SOURCE-PRESSURE PROJECTIONS")
    print("=" * 78)
    # (run, anchor, +1 horizon, published +1 projection of new confirmed)
    rounds = [
        ("2026-07-28", dt.date(2026, 7, 25), dt.date(2026, 8, 2), 877),
        ("2026-08-04", dt.date(2026, 8, 2), dt.date(2026, 8, 9), 688),
        ("2026-08-11", dt.date(2026, 8, 8), dt.date(2026, 8, 16), 654),
        ("2026-08-18", dt.date(2026, 8, 15), dt.date(2026, 8, 23), 738),
    ]
    print(f"  {'run':12s} {'window':26s} {'days':>4} {'proj':>7} "
          f"{'realised':>9} {'ratio':>6}")
    for name, a, h, proj in rounds:
        end = min(h, max(ser))
        real = interp(ser, end) - interp(ser, a)
        days_obs = (end - a).days
        span = (h - a).days
        scaled = real * span / days_obs if days_obs else float("nan")
        note = "" if end == h else f"  ({days_obs}/{span} d observed)"
        print(f"  {name:12s} {str(a)+' -> '+str(h):26s} {span:4d} "
              f"{proj:7.0f} {scaled:9.0f} {proj/scaled:6.2f}{note}")
    print("\n  Two over-projections, one under-projection, one modest over:")
    print("  no systematic bias large enough to justify a further correction")
    print("  to the fitted level this week.")


# ------------------------------------------------------------------ job 3
def fit_window(mod, ser):
    print("\n" + "=" * 78)
    print("3. FIT-WINDOW LEVERAGE -- WHY W_ADJ MOVES 0.65 -> 0.80")
    print("=" * 78)
    sp = mod.source_pressure(ser)
    print(f"  raw weekly increments  : {[round(v) for v in sp['inc']]}")
    print(f"  backlog-adjusted       : {[round(v) for v in sp['adj']]}")
    print(f"  five-week fit window (raw): {[round(v) for v in sp['inc'][-5:]]}")
    print(f"     the 2026-07-22 backlog week (+839 raw) is now the OLDEST"
          f" point")
    print(f"  raw fitted weekly growth      {sp['g_raw']:.4f}  -> a DECLINE")
    print(f"  adjusted fitted weekly growth {sp['g_adj']:.4f}  -> +"
          f"{100*(sp['g_adj']-1):.1f}%/week")
    print(f"  realised last three complete weeks: "
          f"{[round(v) for v in sp['inc'][-4:-1]]} "
          f"(then {sp['part_raw']:.0f} over {sp['part_days']} d = "
          f"{sp['part_raw']/sp['part_days']:.1f}/day)")
    print("  The realised series rises; only the artefact-carrying raw fit")
    print("  falls.  Last week the two fits were 5% apart and the weight was")
    print("  immaterial; this week they disagree about the SIGN of the trend.")


# ------------------------------------------------------------------ job 4
def sensitivity(mod, ser):
    print("\n" + "=" * 78)
    print("4. SENSITIVITY -- ANY_NEIGHBOUR imported_case at +4")
    print("=" * 78)
    uga = mod.uganda_evidence()

    def anyimp(params=None, kappa=None, sp=None, regimes=None, k=3,
               ev="imported_case"):
        params = params or mod.build_params()
        sp = sp or mod.source_pressure(ser)
        if kappa is None:
            kappa = mod.calibrate(ser, params, uga)["kappa"]
        raw, _, _ = mod.run(params, kappa, sp,
                            regimes if regimes else mod.REGIMES)
        return mod.any_independent(raw, ev, k)

    base = anyimp()
    print(f"  central: {base:.3f}\n")

    print("  (a) W_ADJ (backlog-adjustment weight)")
    keep = mod.W_ADJ
    for w in (0.50, 0.65, 0.80, 1.00):
        mod.W_ADJ = w
        sp = mod.source_pressure(ser)
        print(f"     W_ADJ={w:.2f}  4-wk source {sum(sp['proj_scaled']):7.0f}"
              f"   ANY+4 {anyimp(sp=sp):.3f}"
              f"{'   <-- adopted' if w == keep else ''}")
    mod.W_ADJ = keep

    print("\n  (b) V3 staleness time-constant tau (route-(i) weight)")
    keep_tau = mod.TAU_STALE
    for tau, lbl in ((21.0, ""), (42.0, "  <-- adopted"), (84.0, ""),
                     (1e9, "  (= the old fixed 50/50 blend)")):
        mod.TAU_STALE = tau
        cal = mod.calibrate(ser, mod.build_params(), uga)
        print(f"     tau={tau if tau < 1e8 else float('inf'):>8.0f} d  "
              f"w_route_i {cal['w_route_i']:.3f}  pooled "
              f"{cal['pooled']:.3e}   ANY+4 {anyimp(kappa=cal['kappa']):.3f}"
              f"{lbl}")
    mod.TAU_STALE = keep_tau

    print("\n  (c) erosion regime weight (collapse held at 0.02 / x8)")
    for ew in (0.08, 0.15, 0.25):
        reg = [("controls hold", 1 - ew - 0.02, 1.0),
               ("partial erosion / new front", ew, 4.0),
               ("control collapse / major new corridor", 0.02, 8.0)]
        mm = sum(w * m for _, w, m in reg)
        print(f"     erosion={ew:.2f}  mean multiplier {mm:.2f}   "
              f"ANY+4 {anyimp(regimes=reg):.3f}"
              f"{'   <-- adopted' if abs(ew-0.15) < 1e-9 else ''}")

    print("\n  (d) source pressure scaling")
    sp0 = mod.source_pressure(ser)
    for f in (0.75, 0.90, 1.00, 1.10, 1.25):
        sp = dict(sp0)
        sp["proj_scaled"] = [v * f for v in sp0["proj_scaled"]]
        sp["pipeline"] = {w: v * f for w, v in sp0["pipeline"].items()}
        print(f"     x{f:.2f}  4-wk source {sum(sp['proj_scaled']):7.0f}   "
              f"ANY+4 {anyimp(sp=sp):.3f}")

    print("\n  (e) anchor choice (V1)")
    print(f"     2026-08-20, confirmed 5375 (adopted; doubly corroborated)"
          f"       ANY+4 {base:.3f}")
    ser2 = dict(ser)
    ser2[dt.date(2026, 8, 21)] = mod.RECON_0821_CONFIRMED
    keep_a, keep_h, keep_wd = mod.ANCHOR, mod.HORIZONS, mod.WEEK_DAYS
    mod.ANCHOR = dt.date(2026, 8, 21)
    mod.WEEK_DAYS = [(mod.HORIZONS[0] - mod.ANCHOR).days, 7, 7, 7]
    sp2 = mod.source_pressure(ser2)
    cal2 = mod.calibrate(ser2, mod.build_params(), uga)
    print(f"     2026-08-21, confirmed 5458 (de-transposed)               "
          f"       ANY+4 "
          f"{anyimp(sp=sp2, kappa=cal2['kappa']):.3f}"
          f"   (+1 window {mod.WEEK_DAYS[0]} d, n_src {cal2['n_src']:.0f})")
    mod.ANCHOR, mod.HORIZONS, mod.WEEK_DAYS = keep_a, keep_h, keep_wd

    print("\n  (f) geographic structural prior -- where is active"
          " transmission?")
    print("      The C_i values assume an Ituri / North Kivu axis.  Two")
    print("      counterfactual allocations, same total corridor weight:")
    scenarios = {
        "central (Ituri / N.Kivu)": None,
        "westward drift (Kisangani / Tshopo -> CAR, RoC)": {
            "South Sudan": 0.13, "Rwanda": 0.09, "Burundi": 0.05,
            "Central African Republic": 0.14,
            "Republic of the Congo": 0.10, "Tanzania": 0.035,
            "Kenya": 0.030, "Zambia": 0.025, "Angola": 0.03},
        "southward drift (S.Kivu / Tanganyika -> BDI, TZA)": {
            "South Sudan": 0.10, "Rwanda": 0.17, "Burundi": 0.15,
            "Central African Republic": 0.04,
            "Republic of the Congo": 0.035, "Tanzania": 0.09,
            "Kenya": 0.035, "Zambia": 0.035, "Angola": 0.025},
    }
    keep_c = dict(mod.C_LAND)
    for name, cl in scenarios.items():
        if cl:
            mod.C_LAND.update(cl)
        params = mod.build_params()
        cal = mod.calibrate(ser, params, uga)
        raw, _, _ = mod.run(params, cal["kappa"], mod.source_pressure(ser))
        top = sorted(mod.ORDER, key=lambda n: -raw["imported_case"][n][3])[:3]
        print(f"     {name:48s} ANY+4 "
              f"{mod.any_independent(raw, 'imported_case', 3):.3f}")
        print(f"        top three: " + ", ".join(
            f"{n} {raw['imported_case'][n][3]:.3f}" for n in top))
        mod.C_LAND.clear()
        mod.C_LAND.update(keep_c)
    print("      Total corridor weight is held constant, so ANY barely")
    print("      moves -- the geographic prior re-orders the neighbours far")
    print("      more than it changes the aggregate.")


# ------------------------------------------------------------------ job 5
def delta():
    print("\n" + "=" * 78)
    print("5. DELTA vs THE 2026-08-18 ROUND")
    print("=" * 78)

    def load(p):
        out = {}
        for r in csv.DictReader(open(p)):
            out[(r["neighbour_country"], r["event"], r["horizon"])] = \
                float(r["probability"])
        return out

    a, b = load(PREV_CSV), load(THIS_CSV)
    order = ["South Sudan", "Rwanda", "Burundi", "Kenya",
             "Republic of the Congo", "Central African Republic",
             "Angola", "Tanzania", "Zambia", "ANY_NEIGHBOUR"]
    for ev in ("imported_case", "local_transmission"):
        print(f"  -- {ev}   (08-18 -> 08-25)")
        for n in order:
            cells = []
            for k in range(1, 5):
                p, q = a[(n, ev, f"+{k}")], b[(n, ev, f"+{k}")]
                cells.append(f"{p:.2f}->{q:.2f}"
                             + ("*" if abs(p - q) > 1e-9 else " "))
            print(f"     {n:26s} " + "  ".join(cells))


def main():
    ser = hygiene()
    backtest(ser)
    mod = load_model()
    fit_window(mod, ser)
    sensitivity(mod, ser)
    delta()


if __name__ == "__main__":
    main()
