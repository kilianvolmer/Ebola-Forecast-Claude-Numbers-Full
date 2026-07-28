#!/usr/bin/env python3
"""
Cross-border spillover (importation / local-transmission) risk model
2026 Bundibugyo virus (BDBV) outbreak, sources = DRC + Uganda.

forecast_date : 2026-07-28
anchor        : 2026-07-25 (latest DRC INSP sitrep figure in data/processed/)

STRUCTURE (Poisson-hazard importation model; see reasoning md for citations)
---------------------------------------------------------------------------
1. Source pressure  N_w  = projected weekly *confirmed* incident cases in DRC,
   projected from data/processed/DRC_numerical_data_daily.csv with damped
   geometric growth.
2. Importation-event hazard for neighbour i in week w
        m_i(w) = N_w * k_ref * C_i * S_i
   k_ref  = importation EVENTS per source confirmed case into the reference
            (maximally connected, currently hardened) corridor.  Calibrated on
            the in-repo Uganda importation record (see calibrate() below).
   C_i    = connectivity of neighbour i to the active-transmission zone,
            relative to the Uganda corridor (=1.0)   [structural prior]
   S_i    = residual porosity / (1 - control effectiveness) relative to the
            Uganda corridor's current hardened state  [structural prior]
3. Per importation event:
     - prompt detection & laboratory confirmation with prob d_i
     - sparks >= 1 onward generation with prob q_i, from a negative-binomial
       branching process  q = 1 - (1 + R/k)^(-k), k = 0.18 (Althaus 2015),
       R = R_eff_i (time-to-isolation dependent; Toth et al. EID 2015)
     - a sparked chain is recognised/confirmed within D weeks with prob g_i(D)
4. Cumulative probabilities (Poisson thinning, independent events):
     P_imported(k)   = 1 - exp(-sum_w m_i(w) * [1-(1-d_i a(k-w))(1-q_i g_i(k-w))])
     P_local(k)      = 1 - exp(-sum_w m_i(w) * q_i * g_i(k-w))
   => P_local <= P_imported by construction, both non-decreasing in k.
5. ANY_NEIGHBOUR = 1 - prod_i (1 - p_i)  (approximate independence).
"""
import csv
import datetime as dt
import math
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
UGA_CSV = os.path.join(REPO, "data", "processed", "uganda",
                       "numerical_data_uganda_cases.csv")
UGA_SNAP = os.path.join(REPO, "data", "processed", "uganda",
                        "numerical_data_uganda_numerical_values.csv")

FORECAST_DATE = dt.date(2026, 7, 28)
ANCHOR = dt.date(2026, 7, 25)
HORIZONS = [dt.date(2026, 8, 2), dt.date(2026, 8, 9),
            dt.date(2026, 8, 16), dt.date(2026, 8, 23)]
SOURCES = "DRC;Uganda"


# ----------------------------------------------------------------- evidence
def drc_series():
    out = {}
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if r.get("date"):
                out[dt.date.fromisoformat(r["date"])] = int(
                    r["national_cumulative_confirmed_cases"])
    return out


def cum_on(series, day):
    for back in range(0, 7):
        d = day - dt.timedelta(days=back)
        if d in series:
            return series[d]
    raise KeyError(day)


def weekly_increments(series, anchor, nweeks=6):
    inc = []
    for i in range(nweeks, 0, -1):
        a = cum_on(series, anchor - dt.timedelta(days=7 * i))
        b = cum_on(series, anchor - dt.timedelta(days=7 * (i - 1)))
        inc.append(b - a)
    return inc


def project_weekly(series, anchor, nahead=4, damp=0.93, cap=1.45):
    """Log-linear fit to the last 5 weekly increments -> damped projection."""
    inc = weekly_increments(series, anchor, nweeks=5)
    xs = list(range(len(inc)))
    ys = [math.log(max(v, 1)) for v in inc]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / \
        sum((x - mx) ** 2 for x in xs)
    a = my - b * mx
    g = min(math.exp(b), cap)                       # weekly growth factor
    base = math.exp(a + b * (n - 1))                # smoothed current week
    proj, cur, gg = [], base, g
    for _ in range(nahead):
        gg = 1 + (gg - 1) * damp                    # damping of growth
        cur = cur * gg
        proj.append(cur)
    return inc, g, base, proj


# -------------------------------------------------------------- calibration
def calibrate(series):
    """Uganda importation record (in-repo) -> importation-event rate k_ref.

    Phase 1 (2026-05-14 .. 2026-06-21, pre/early border hardening):
        15 imported cases (uganda numerical_values snapshot 2026-07-21)
        DRC confirmed incident cases in window -> detected import rate.
    Phase 2 (2026-06-21 .. 2026-07-21, hardened borders / PoE screening):
        0 imported cases -> Gamma(0.5, N) Jeffreys posterior on the rate.
    """
    n1 = cum_on(series, dt.date(2026, 6, 21)) - cum_on(series, dt.date(2026, 5, 14))
    n2 = cum_on(series, dt.date(2026, 7, 21)) - cum_on(series, dt.date(2026, 6, 21))
    imp1, imp2 = 15, 0                       # in-repo Uganda snapshot
    r1 = imp1 / n1
    r2_mean = 0.5 / n2                       # Jeffreys posterior mean, 0 events
    r2_ub95 = 3.0 / n2                       # ~95% upper bound, 0 events
    return dict(n1=n1, n2=n2, r1=r1, r2_mean=r2_mean, r2_ub95=r2_ub95)


D_UG = 0.75          # Uganda prompt detection prob per importation (reference)


# ------------------------------------------------- per-neighbour parameters
# C : connectivity to the active-transmission zone, Uganda corridor = 1.0
# S : residual porosity / weakness of border+PoE control, Uganda now = 1.0
# d : P(importation promptly detected AND laboratory-confirmed)
# R : effective reproduction number acting on an introduced case
# sv: surveillance scaling on the chain-recognition curve
NEIGHBOURS = {
    # C anchored on: DTM Uganda-side flow ratio South Sudan/DRC borders
    # (29,118 / 190,032 = 0.15); Goma-Gisenyi volume (20k-50k crossings/day)
    # discounted for road distance from the presumed Ituri/N-Kivu active zone;
    # 2018-20 Kivu precedent (only Uganda ever recorded importations).
    "South Sudan":              dict(C=0.20, S=2.0, d=0.30, R=1.6, sv=0.75),
    "Rwanda":                   dict(C=0.15, S=0.50, d=0.70, R=0.4, sv=1.15),
    "Burundi":                  dict(C=0.07, S=1.3, d=0.40, R=0.8, sv=0.90),
    "Central African Republic": dict(C=0.06, S=2.0, d=0.25, R=1.6, sv=0.70),
    "Kenya":                    dict(C=0.05, S=0.8, d=0.65, R=0.4, sv=1.15),
    "Tanzania":                 dict(C=0.04, S=1.2, d=0.45, R=0.7, sv=1.00),
    "Republic of the Congo":    dict(C=0.04, S=1.3, d=0.35, R=0.8, sv=0.85),
    "Zambia":                   dict(C=0.025, S=1.2, d=0.45, R=0.7, sv=1.00),
    "Angola":                   dict(C=0.02, S=1.3, d=0.35, R=0.8, sv=0.85),
}
ORDER = ["Republic of the Congo", "Central African Republic", "South Sudan",
         "Rwanda", "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]

K_DISP = 0.18        # NB dispersion, Althaus, Lancet Infect Dis 2015
G_BASE = {0: 0.03, 1: 0.22, 2: 0.55, 3: 0.75}   # chain recognised within D wks
A_DET = {0: 0.55, 1: 1.0, 2: 1.0, 3: 1.0}       # importation confirmed by D wks
FLOOR = 0.0025       # weekly structural-uncertainty hazard floor (all routes
                     # not captured by the corridor model: air travel, spread
                     # of the DRC epidemic to new provinces, medevac chains)


def q_onward(R, k=K_DISP):
    """P(>=1 secondary case) for one introduction, NB(R, k) offspring."""
    return 1.0 - (1.0 + R / k) ** (-k)


def run(k_ref_detected):
    series = drc_series()
    inc, g, base, proj = project_weekly(series, ANCHOR)
    k_ref_event = k_ref_detected / D_UG
    rows = []
    per_event = {"imported_case": {}, "local_transmission": {}}
    for name in ORDER:
        p = NEIGHBOURS[name]
        q = q_onward(p["R"])
        m = [proj[w] * k_ref_event * p["C"] * p["S"] + FLOOR for w in range(4)]
        pi, pl = [], []
        for k in range(4):
            haz_imp = haz_loc = 0.0
            for w in range(k + 1):
                D = k - w
                gD = min(G_BASE[D] * p["sv"], 0.92)
                aD = A_DET[D]
                haz_imp += m[w] * (1 - (1 - p["d"] * aD) * (1 - q * gD))
                haz_loc += m[w] * q * gD
            pi.append(1 - math.exp(-haz_imp))
            pl.append(1 - math.exp(-haz_loc))
        per_event["imported_case"][name] = pi
        per_event["local_transmission"][name] = pl
        rows.append((name, q, m, pi, pl))
    return dict(inc=inc, growth=g, base=base, proj=proj,
                k_ref_event=k_ref_event, rows=rows, per_event=per_event)


def aggregate(per_event_k):
    prod = 1.0
    for v in per_event_k:
        prod *= (1 - v)
    return 1 - prod


MIN_P = 0.01     # rare-event floor: keep values interior, never 0.00


def post_process(per_event):
    """Round to 2dp, apply floor, enforce monotone-in-horizon and
    local_transmission <= imported_case."""
    out = {"imported_case": {}, "local_transmission": {}}
    for name in ORDER:
        imp = [max(MIN_P, round(v + 1e-9, 2)) for v in per_event["imported_case"][name]]
        loc = [max(MIN_P, round(v + 1e-9, 2)) for v in per_event["local_transmission"][name]]
        for k in range(1, 4):                       # non-decreasing
            imp[k] = max(imp[k], imp[k - 1])
            loc[k] = max(loc[k], loc[k - 1])
        for k in range(4):                          # local <= imported
            loc[k] = min(loc[k], imp[k])
        out["imported_case"][name] = imp
        out["local_transmission"][name] = loc
    return out


def any_neighbour(final, raw, ev, k):
    """1 - prod(1-p_i) computed on the *unrounded* model probabilities
    (approximate independence), then clamped into [max_i p_i, sum_i p_i] of
    the published, floored, 2-dp values so the emitted aggregate is coherent
    with the emitted per-neighbour rows."""
    a = aggregate([raw[ev][n][k] for n in ORDER])
    col = [final[ev][n][k] for n in ORDER]
    return round(min(max(a, max(col)), sum(col)) + 1e-9, 2)


def write_csv(final, raw, path):
    hdr = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
           "neighbour_country", "event", "horizon", "horizon_date", "probability"]
    rows = []
    for name in ORDER + ["ANY_NEIGHBOUR"]:
        for ev in ("imported_case", "local_transmission"):
            for k, hd in enumerate(HORIZONS):
                if name == "ANY_NEIGHBOUR":
                    p = any_neighbour(final, raw, ev, k)
                else:
                    p = final[ev][name][k]
                rows.append([FORECAST_DATE.isoformat(), ANCHOR.isoformat(),
                             (hd - ANCHOR).days, SOURCES, name, ev,
                             f"+{k+1}", hd.isoformat(), f"{p:.2f}"])
    # ANY must be non-decreasing too (guaranteed by monotone inputs)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(hdr)
        w.writerows(rows)
    return len(rows)


def main():
    series = drc_series()
    cal = calibrate(series)
    print("== calibration (in-repo Uganda importation record) ==")
    print(f"  phase1 DRC confirmed cases {cal['n1']}, Uganda imports 15 "
          f"-> detected rate {cal['r1']:.4f} / source case")
    print(f"  phase2 DRC confirmed cases {cal['n2']}, Uganda imports 0  "
          f"-> posterior mean {cal['r2_mean']:.5f}, 95% UB {cal['r2_ub95']:.5f}")
    # forward central rate: 2x the phase-2 posterior mean (control erosion under
    # a ~3x larger case load), still ~4% of the phase-1 rate.
    k_ref_detected = 2.0 * cal["r2_mean"]
    print(f"  forward central k_ref (detected) = {k_ref_detected:.5f} / case")

    res = run(k_ref_detected)
    print("\n== source pressure ==")
    print("  observed weekly confirmed increments (last 5):", res["inc"])
    print(f"  fitted weekly growth {res['growth']:.3f}, smoothed current week "
          f"{res['base']:.0f}")
    print("  projected weekly confirmed cases +1..+4:",
          [round(x) for x in res["proj"]],
          " total", round(sum(res["proj"])))
    print(f"  k_ref importation EVENT rate = {res['k_ref_event']:.5f} / case")

    print("\n== per-neighbour ==")
    for name, q, m, pi, pl in res["rows"]:
        print(f"  {name:26s} q_onward={q:.2f} expected import events "
              f"{[round(x,3) for x in m]}")
        print(f"      imported_case      {[round(x,3) for x in pi]}")
        print(f"      local_transmission {[round(x,3) for x in pl]}")

    final = post_process(res["per_event"])
    print("\n== final (rounded, floored, coherence-enforced) ==")
    for ev in ("imported_case", "local_transmission"):
        print(f"  -- {ev}")
        for n in ORDER:
            print(f"     {n:26s} {final[ev][n]}")
        for k in range(4):
            col = [final[ev][n][k] for n in ORDER]
            print(f"     ANY +{k+1}: max={max(col):.2f} sum={sum(col):.2f} "
                  f"ANY={any_neighbour(final, res['per_event'], ev, k):.2f}")

    out = os.path.join(REPO, "forecasts", "spread",
                       f"{FORECAST_DATE.isoformat()}_full.csv")
    n = write_csv(final, res['per_event'], out)
    print(f"\nwrote {n} rows -> {out}")
    return res


if __name__ == "__main__":
    main()
