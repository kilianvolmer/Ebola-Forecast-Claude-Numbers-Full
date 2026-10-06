#!/usr/bin/env python3
"""
SELF-CHECK for forecasts/underreporting/2026-10-06_full.csv.

Validates, mechanically and independently of the generator:
  schema / header / row count / country / metric x quantity coverage;
  ranges  reporting_rate in (0,1], underreporting_rate in [0,1), factor >= 1;
  COHERENCE -- per metric the three quantities are the SAME distribution under the
               monotone transforms, median and every bound, with the bounds SWAPPED;
  ORDERING  lo90 <= lo80 <= ... <= lo10 <= median <= hi10 <= ... <= hi90;
  PRECISION rates to 3 dp, factor to 2 dp;
  ANCHOR    anchor_date and the anchor values re-derived from data/processed/ by this
            script's own reader, not by the generator's;
  ASYMMETRY the case/death direction asserted in the reasoning file.
Exit code 0 iff every check passes.
"""

import csv
import datetime as dt
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CSV = os.path.join(REPO, "forecasts", "underreporting", "2026-10-06_full.csv")
SRC = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")

FORECAST_DATE = "2026-10-06"
CUTOFF_DATE = dt.date(2026, 10, 6)      # information cutoff 2026-10-06T01:00Z
QNAMES = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
          "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HEADER = ("forecast_date,anchor_date,country,metric,quantity,"
          + ",".join(QNAMES))

ok = [0]
bad = []


def chk(cond, msg):
    ok[0] += 1
    if not cond:
        bad.append(msg)


def main():
    raw = open(CSV).read().splitlines()
    chk(raw[0] == HEADER, f"header mismatch:\n  got {raw[0]}\n  want {HEADER}")
    chk(len(raw) == 7, f"expected 1 header + 6 data rows, got {len(raw)}")
    rows = list(csv.DictReader(open(CSV)))
    chk(len(rows) == 6, f"expected 6 data rows, got {len(rows)}")
    chk(len(raw[0].split(",")) == 24, "expected 24 columns")
    chk("horizon" not in raw[0] and "days_from_anchor" not in raw[0],
        "no horizon / days_from_anchor column may be present")

    # --- anchor re-derived independently from the repository ----------------------
    src = list(csv.DictReader(open(SRC)))
    cand = []
    for r in src:
        d = dt.date.fromisoformat(r["date"])
        if d > CUTOFF_DATE:
            continue
        if r["national_cumulative_confirmed_cases"].strip() or \
           r["national_cumulative_confirmed_deaths"].strip():
            cand.append(d)
    anchor = max(cand)
    arow = [r for r in src if r["date"] == anchor.isoformat()][0]
    aC = int(arow["national_cumulative_confirmed_cases"])
    aD = int(arow["national_cumulative_confirmed_deaths"])
    chk(anchor == dt.date(2026, 10, 2), f"anchor re-derives to {anchor}, expected 2026-10-02")
    chk((aC, aD) == (8442, 4080), f"anchor values re-read as {aC}/{aD}, expected 8442/4080")
    print(f"anchor re-derived from {os.path.relpath(SRC, REPO)}: "
          f"{anchor}  C={aC}  D={aD}")

    seen = set()
    by = {}
    for r in rows:
        chk(r["forecast_date"] == FORECAST_DATE, f"forecast_date {r['forecast_date']}")
        chk(r["anchor_date"] == anchor.isoformat(), f"anchor_date {r['anchor_date']}")
        chk(r["country"] == "DRC", f"country {r['country']}")
        chk(r["metric"] in ("cases", "deaths"), f"metric {r['metric']}")
        chk(r["quantity"] in ("reporting_rate", "underreporting_rate",
                             "underreporting_factor"), f"quantity {r['quantity']}")
        key = (r["metric"], r["quantity"])
        chk(key not in seen, f"duplicate row {key}")
        seen.add(key)
        by[key] = r

    for m in ("cases", "deaths"):
        for q in ("reporting_rate", "underreporting_rate", "underreporting_factor"):
            chk((m, q) in by, f"missing row {m}/{q}")

    # --- ranges, ordering, precision ----------------------------------------------
    for (m, q), r in by.items():
        vals = [float(r[k]) for k in QNAMES]
        for k in QNAMES:
            txt = r[k]
            dp = len(txt.split(".")[1]) if "." in txt else 0
            want = 2 if q == "underreporting_factor" else 3
            chk(dp == want, f"{m}/{q}/{k} printed '{txt}', want {want} dp")
        for a, b in zip(vals, vals[1:]):
            chk(a <= b + 1e-12, f"{m}/{q} not ascending at {a} -> {b}")
        for k, v in zip(QNAMES, vals):
            if q == "reporting_rate":
                chk(0.0 < v <= 1.0, f"{m}/{q}/{k} = {v} outside (0,1]")
            elif q == "underreporting_rate":
                chk(0.0 <= v < 1.0, f"{m}/{q}/{k} = {v} outside [0,1)")
            else:
                chk(v >= 1.0, f"{m}/{q}/{k} = {v} < 1")

    # --- coherence: the three quantities are ONE distribution ----------------------
    for m in ("cases", "deaths"):
        rr = [float(by[(m, "reporting_rate")][k]) for k in QNAMES]
        ur = [float(by[(m, "underreporting_rate")][k]) for k in QNAMES]
        uf = [float(by[(m, "underreporting_factor")][k]) for k in QNAMES]
        n = len(QNAMES)
        for i in range(n):
            j = n - 1 - i          # the mirrored quantile: loX <-> hiX
            chk(abs(ur[i] - (1.0 - rr[j])) < 5e-4,
                f"{m}: underreporting_rate[{QNAMES[i]}]={ur[i]} != 1-"
                f"reporting_rate[{QNAMES[j]}]={1 - rr[j]:.4f}")
            chk(abs(uf[i] - (1.0 / rr[j])) < 5e-3,
                f"{m}: underreporting_factor[{QNAMES[i]}]={uf[i]} != 1/"
                f"reporting_rate[{QNAMES[j]}]={1 / rr[j]:.4f}")
        chk(abs(ur[9] - (1.0 - rr[9])) < 5e-4, f"{m}: median of underreporting_rate")
        chk(abs(uf[9] - (1.0 / rr[9])) < 5e-3, f"{m}: median of underreporting_factor")

    # --- case/death asymmetry, as asserted in the reasoning file --------------------
    rc = [float(by[("cases", "reporting_rate")][k]) for k in QNAMES]
    rd = [float(by[("deaths", "reporting_rate")][k]) for k in QNAMES]
    chk(rc[9] < rd[9], "cases should be LESS well reported than deaths at the median")
    chk(float(by[("cases", "underreporting_factor")]["median"])
        > float(by[("deaths", "underreporting_factor")]["median"]),
        "case underreporting factor should exceed the death one")
    # The meaningful width comparison for an under-ascertainment estimate is RELATIVE
    # (the factor scale), not the absolute reporting-rate scale: a distribution centred
    # higher maps the SAME relative spread onto a WIDER absolute band.  Both are printed.
    fc_lo = float(by[("cases", "underreporting_factor")]["lo90"])
    fc_hi = float(by[("cases", "underreporting_factor")]["hi90"])
    fd_lo = float(by[("deaths", "underreporting_factor")]["lo90"])
    fd_hi = float(by[("deaths", "underreporting_factor")]["hi90"])
    chk((fc_hi / fc_lo) > (fd_hi / fd_lo),
        "the case 90% interval should be RELATIVELY wider than the death one "
        f"(cases {fc_hi / fc_lo:.3f}x vs deaths {fd_hi / fd_lo:.3f}x)")
    chk((fc_hi - fc_lo) > (fd_hi - fd_lo),
        "the case 90% factor interval should be wider in absolute factor terms")
    print(f"width check: 90% factor span cases {fc_lo:.2f}-{fc_hi:.2f} "
          f"(ratio {fc_hi / fc_lo:.2f}x, span {fc_hi - fc_lo:.2f}); "
          f"deaths {fd_lo:.2f}-{fd_hi:.2f} (ratio {fd_hi / fd_lo:.2f}x, "
          f"span {fd_hi - fd_lo:.2f})")
    print(f"             90% reporting-rate span cases {rc[18] - rc[0]:.3f}, "
          f"deaths {rd[18] - rd[0]:.3f}  (nearly equal: the death estimate is centred "
          f"higher, so the same relative spread maps to a similar absolute band)")

    print(f"\n{ok[0]} checks run, {len(bad)} failed")
    for b in bad:
        print("  FAIL:", b)
    if bad:
        sys.exit(1)
    print("ALL CHECKS PASS")
    print(f"  cases : reporting_rate {rc[9]:.3f}  90% [{rc[0]:.3f}, {rc[18]:.3f}]  "
          f"factor {float(by[('cases', 'underreporting_factor')]['median']):.2f} "
          f"90% [{float(by[('cases', 'underreporting_factor')]['lo90']):.2f}, "
          f"{float(by[('cases', 'underreporting_factor')]['hi90']):.2f}]")
    print(f"  deaths: reporting_rate {rd[9]:.3f}  90% [{rd[0]:.3f}, {rd[18]:.3f}]  "
          f"factor {float(by[('deaths', 'underreporting_factor')]['median']):.2f} "
          f"90% [{float(by[('deaths', 'underreporting_factor')]['lo90']):.2f}, "
          f"{float(by[('deaths', 'underreporting_factor')]['hi90']):.2f}]")


if __name__ == "__main__":
    main()
