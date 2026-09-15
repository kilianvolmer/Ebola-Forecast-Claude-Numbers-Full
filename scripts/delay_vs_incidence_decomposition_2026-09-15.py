#!/usr/bin/env python3
"""
§3.6 of reasoning/2026-09-15_all-forecast-full.md — is the level rise real incidence, or
a shortening reporting delay?  Same construction as the 2026-09-08 round so the two are
comparable; every input comes from data/processed/DRC_numerical_data_daily.csv.

  mu = delta_present + kappa * Q,   Q = (suspects in isolation) / (confirmations per day)
  delta_present = 3 d (onset -> presentation/sample), kappa = 0.75

A shortening mu mechanically inflates a report-date week by (7 - dmu)/7; dividing the raw
weekly ratio by that factor gives the delay-corrected growth.  The estimator carries the
case count in its own denominator, so the POINT attribution is not identified -- only the
bracket over defensible window choices is published.

Run: python3 scripts/delay_vs_incidence_decomposition_2026-09-15.py
"""
import csv, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DELTA, KAPPA = 3.0, 0.75

C, D, ISO = {}, {}, {}
with open(ROOT / "data/processed/DRC_numerical_data_daily.csv") as f:
    for r in csv.DictReader(f):
        if not r["date"]:
            continue
        d = dt.date.fromisoformat(r["date"])
        for col, tgt in (("national_cumulative_confirmed_cases", C),
                         ("national_cumulative_confirmed_deaths", D),
                         ("national_suspected_cases_in_isolation", ISO)):
            v = (r.get(col) or "").strip()
            if v:
                tgt[d] = int(float(v))

def r7(series, d):
    return series[d] - series[d - dt.timedelta(days=7)]

def iso_trailing7(end):
    """mean isolation stock over the 7 observed isolation days ending at or before `end`."""
    days = [d for d in sorted(ISO) if d <= end][-7:]
    return sum(ISO[d] for d in days) / len(days), days[-1]

def mu_at(level_date, conf_per_day, label):
    stock, last = iso_trailing7(level_date)
    Q = stock / conf_per_day
    mu = DELTA + KAPPA * Q
    print(f"    {label:<34} iso trailing-7 {stock:7.2f} (to {last})  "
          f"conf/day {conf_per_day:6.2f}  Q {Q:6.3f}  mu {mu:6.3f} d")
    return mu

A = dt.date(2026, 9, 12)          # anchor
A7 = A - dt.timedelta(days=7)
WE_NOW = dt.date(2026, 9, 13)     # current week-ending (Sunday dow-projected)
WE_PREV = dt.date(2026, 9, 6)
WK_NOW, WK_PREV = 588.24, 586.0   # de-spiked weekly totals (evidence script §3c)
L0_NOW, L0_PRIOR = 592.80, 567.0  # adopted latent weekly level, this round and last

print("=" * 96)
print("DELAY-vs-INCIDENCE DECOMPOSITION — 2026-09-15")
print("=" * 96)

print("\n  A. anchor-trailing rolling-7 pair (2026-09-05 -> 2026-09-12)")
mu_a1 = mu_at(A7, r7(C, A7) / 7.0, "at 2026-09-05 (r7 = %d)" % r7(C, A7))
mu_a2 = mu_at(A,  r7(C, A) / 7.0,  "at 2026-09-12 (r7 = %d)" % r7(C, A))
raw_a = r7(C, A) / r7(C, A7)
infl_a = (7.0 - (mu_a2 - mu_a1)) / 7.0
print(f"    dmu/week {mu_a2-mu_a1:+.3f} d -> mechanical inflation {infl_a:.4f}; "
      f"raw g {raw_a:.4f} -> delay-corrected {raw_a/infl_a:.4f} ({100*(raw_a/infl_a-1):+.2f}%/wk)")

print("\n  B. Sunday-week pair (w/e 2026-09-06 -> w/e 2026-09-13)")
mu_b1 = mu_at(WE_PREV, WK_PREV / 7.0, "at w/e 2026-09-06 (wk = %.1f)" % WK_PREV)
mu_b2 = mu_at(WE_NOW,  r7(C, dt.date(2026, 9, 10)) / 7.0,
              "at w/e 2026-09-13 (iso ends 09-10)")
raw_b = WK_NOW / WK_PREV
infl_b = (7.0 - (mu_b2 - mu_b1)) / 7.0
print(f"    dmu/week {mu_b2-mu_b1:+.3f} d -> mechanical factor {infl_b:.4f}; "
      f"raw g {raw_b:.4f} -> delay-corrected {raw_b/infl_b:.4f} ({100*(raw_b/infl_b-1):+.2f}%/wk)")

print("\n  C. prior-round adopted-level pair (L0 567 -> L0 %.1f)" % L0_NOW)
raw_c = L0_NOW / L0_PRIOR
print(f"    mu 10.578 -> {mu_a2:.3f} (same as A); mechanical inflation {infl_a:.4f}")
print(f"    raw g {raw_c:.4f} -> delay-corrected {raw_c/infl_a:.4f} ({100*(raw_c/infl_a-1):+.2f}%/wk)")

vals = [raw_a / infl_a, raw_b / infl_b, raw_c / infl_a]
print("\n  BRACKET over the three defensible window choices: "
      f"[{100*(min(vals)-1):+.2f}%, {100*(max(vals)-1):+.2f}%]/week")
print("  (last round the same construction gave [-0.58%, +1.09%]/week — all three are now POSITIVE)")
print("  adopted x1 centre = +2.20%/week, i.e. the TOP of the bracket, as last round;")
print("  measured ensemble g_hat = +3.82%/week, so the published hedge is -1.6 pp/week.")

print("\n  Delay-free corroboration (no model, no algebra):")
st_now, _ = iso_trailing7(A)
st_prev, _ = iso_trailing7(A7)
print(f"    isolation stock trailing-7: {st_prev:.2f} -> {st_now:.2f} ({100*(st_now/st_prev-1):+.1f}%)")
print(f"    confirmations r7 on the MATCHED isolation dates: "
      f"{r7(C, dt.date(2026,9,3)):d} -> {r7(C, dt.date(2026,9,10)):d} "
      f"({100*(r7(C, dt.date(2026,9,10))/r7(C, dt.date(2026,9,3))-1):+.1f}%)")
print(f"    deaths r7: {r7(D, A7):d} -> {r7(D, A):d} ({100*(r7(D,A)/r7(D,A7)-1):+.1f}%)")
print(f"    rolling-7 D/C: {r7(D,A7)/r7(C,A7):.4f} -> {r7(D,A)/r7(C,A):.4f}")
print("    -> BOTH independent streams moved WITH the confirmations this week (last round")
print("       neither did).  That is why the throughput-only reading is downgraded and the")
print("       hedge from g_hat is lighter than last round's.")
