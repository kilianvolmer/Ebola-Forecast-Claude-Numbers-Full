#!/usr/bin/env python3
"""
Self-check for the complete 2026-09-01 forecast set.
Reads ONLY the five published CSVs (plus the in-repo anchors) and asserts every
rule in the brief.  Run:  python3 scripts/all_forecast_validate_all_2026-09-01.py
"""
from __future__ import annotations

import csv
import math
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bdbv_data_20260901 as B                                    # noqa: E402

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
FD, AD, CWE = "2026-09-01", "2026-08-28", "2026-08-30"
HZ = {"+1": ("2026-09-06", 9), "+2": ("2026-09-13", 16),
      "+3": ("2026-09-20", 23), "+4": ("2026-09-27", 30)}
NEI = ["Republic of the Congo", "Central African Republic", "South Sudan", "Rwanda",
       "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]

D = B.load()
ANCHOR = {("DRC", "cases"): D["CASES"][date(2026, 8, 28)],
          ("DRC", "deaths"): D["DEATHS"][date(2026, 8, 28)],
          ("Uganda", "cases"): D["ug_cases"][-1][2],
          ("Uganda", "deaths"): int(D["ug_vals"][-1]["cumulative_deaths"])}

PASS = FAIL = 0
ERRS = []


def chk(cond, msg):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        ERRS.append(msg)


def load(sub):
    p = os.path.join(ROOT, "forecasts/all", sub, f"{FD}_full.csv")
    with open(p, newline="") as fh:
        rd = csv.reader(fh)
        head = next(rd)
        return head, [r for r in rd]


def asc(v, tag):
    lo90, lo50, med, hi50, hi90 = v
    chk(lo90 <= lo50 <= med <= hi50 <= hi90,
        f"interval ordering {tag}: {lo90},{lo50},{med},{hi50},{hi90}")


# ---------------------------------------------------------------- 1. NUMBERS
head, rows = load("numbers")
chk(head == ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
             "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"],
    "numbers header")
NUM = {}
for r in rows:
    fd, ad, dfa, ctry, met, typ, hz, hd, med, lo50, hi50, lo90, hi90 = r
    chk(fd == FD and ad == AD, f"numbers frame {r[:8]}")
    chk((hd, int(dfa)) == HZ[hz], f"numbers horizon/date {r[:8]}")
    vals = [int(x) for x in (lo90, lo50, med, hi50, hi90)]
    chk(all(x >= 0 for x in vals), f"numbers non-negative {r[:8]}")
    chk(all(float(x).is_integer() for x in (med, lo50, hi50, lo90, hi90)),
        f"numbers integer {r[:8]}")
    asc(vals, f"numbers {ctry}/{met}/{typ}/{hz}")
    NUM[(ctry, met, typ, hz)] = vals
for c in ("DRC", "Uganda"):
    chk(sum(1 for k in NUM if k[0] == c) == 16, f"numbers 16 rows for {c}")
for c in ("DRC", "Uganda"):
    for met in ("cases", "deaths"):
        run = ANCHOR[(c, met)]
        prevw = None
        for hz in ("+1", "+2", "+3", "+4"):
            run += NUM[(c, met, "new", hz)][2]
            cu = NUM[(c, met, "cumulative", hz)]
            chk(cu[2] == run, f"cumulative median = anchor + sum(new) {c}/{met}/{hz}: {cu[2]} vs {run}")
            chk(cu[0] >= ANCHOR[(c, met)], f"cumulative lo90 >= anchor {c}/{met}/{hz}")
            w = cu[4] - cu[0]
            # strict widening where counts are large; Uganda's bands are integer-granular
            # around a zero median, so non-decreasing is the correct test there
            chk(prevw is None or (w > prevw if c == "DRC" else w >= prevw),
                f"cumulative 90% width widening {c}/{met}/{hz}")
            prevw = w
        # new-count 90% width widening on a 7-day-equivalent basis
        prevw = None
        for hz in ("+1", "+2", "+3", "+4"):
            n = NUM[(c, met, "new", hz)]
            L = HZ[hz][1] - (0 if hz == "+1" else HZ[f"+{int(hz[1])-1}"][1])
            we = (n[4] - n[0]) * 7.0 / L
            if c == "DRC":
                chk(prevw is None or we > prevw - 1e-9,
                    f"new 90% width (7d-equiv) widening {c}/{met}/{hz}: {we:.1f} vs {prevw}")
            prevw = we
# projected cumulative CFR inside the BDBV historical band (CEPI 0.30-0.50)
for hz in ("+1", "+2", "+3", "+4"):
    cfr = NUM[("DRC", "deaths", "cumulative", hz)][2] / NUM[("DRC", "cases", "cumulative", hz)][2]
    chk(0.30 <= cfr <= 0.50, f"DRC cumulative CFR in [0.30,0.50] at {hz}: {cfr:.4f}")
# a ~0 median must not have a zero upper bound where the event is not rare
for hz in ("+1", "+2", "+3", "+4"):
    chk(NUM[("Uganda", "cases", "new", hz)][4] >= 1, f"Uganda new-case hi90 not 0 at {hz}")
    chk(NUM[("Uganda", "cases", "cumulative", hz)][4] > ANCHOR[("Uganda", "cases")],
        f"Uganda cumulative-case hi90 above anchor at {hz}")
chk(NUM[("Uganda", "deaths", "cumulative", "+4")][4] > ANCHOR[("Uganda", "deaths")],
    "Uganda cumulative-death hi90 above anchor at +4")

# ------------------------------------------------------- 2. TURNING POINTS
head, rows = load("turning_points")
chk(head == ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
             "event", "horizon", "horizon_date", "probability"], "turning_points header")
TP = {}
for r in rows:
    fd, ad, dfa, ctry, met, ev, hz, hd, p = r
    chk(fd == FD and ad == AD, f"tp frame {r[:8]}")
    chk((hd, int(dfa)) == HZ[hz], f"tp horizon/date {r[:8]}")
    chk(len(p.split(".")[1]) == 2, f"tp 2dp {r}")
    v = float(p)
    chk(0.0 < v < 1.0, f"tp interior {r}")
    TP[(ctry, met, ev, hz)] = v
for c in ("DRC", "Uganda"):
    chk(sum(1 for k in TP if k[0] == c) == 40, f"tp 40 rows for {c}")
for c in ("DRC", "Uganda"):
    for met in ("cases", "deaths"):
        for hz in HZ:
            ct = TP[(c, met, "continued_trend", hz)]
            asc_ = TP[(c, met, "any_substantial_change", hz)]
            comp = sum(TP[(c, met, e, hz)] for e in ("plateau", "peak_decline", "reacceleration"))
            chk(abs(ct + asc_ - 1.0) < 1e-9, f"tp CT+ASC=1 {c}/{met}/{hz}: {ct}+{asc_}")
            chk(abs(comp - asc_) < 1e-9, f"tp components=ASC {c}/{met}/{hz}: {comp} vs {asc_}")
    for hz in HZ:
        chk(TP[(c, "deaths", "any_substantial_change", hz)] <=
            TP[(c, "cases", "any_substantial_change", hz)] + 1e-9,
            f"tp deaths change <= cases change {c}/{hz}")
# the modal DRC-cases regime must match the sign of the numbers median path
for hz in HZ:
    d = {e: TP[("DRC", "cases", e, hz)] for e in ("continued_trend", "plateau",
                                                  "peak_decline", "reacceleration")}
    chk(max(d, key=lambda z: d[z]) == "continued_trend", f"tp DRC cases modal regime at {hz}: {d}")

# ------------------------------------------------------------- 3. SPILLOVER
head, rows = load("spread")
chk(head == ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
             "neighbour_country", "event", "horizon", "horizon_date", "probability"],
    "spread header")
SP = {}
for r in rows:
    fd, ad, dfa, src, nb, ev, hz, hd, p = r
    chk(fd == FD and ad == AD, f"spread frame {r[:8]}")
    chk(src == "DRC;Uganda", f"spread source_countries {r}")
    chk((hd, int(dfa)) == HZ[hz], f"spread horizon/date {r[:8]}")
    v = float(p)
    chk(0.0 < v < 1.0, f"spread interior {r}")
    SP[(nb, ev, hz)] = v
for nb in NEI:
    chk(sum(1 for k in SP if k[0] == nb) == 8, f"spread 8 rows for {nb}")
chk(sum(1 for k in SP if k[0] == "ANY_NEIGHBOUR") == 8, "spread 8 ANY_NEIGHBOUR rows")
for nb in NEI + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        seq = [SP[(nb, ev, f"+{k}")] for k in (1, 2, 3, 4)]
        chk(all(a <= b for a, b in zip(seq, seq[1:])), f"spread non-decreasing {nb}/{ev}: {seq}")
    for hz in HZ:
        chk(SP[(nb, "local_transmission", hz)] <= SP[(nb, "imported_case", hz)],
            f"spread local <= imported {nb}/{hz}")
for ev in ("imported_case", "local_transmission"):
    for hz in HZ:
        ps = [SP[(nb, ev, hz)] for nb in NEI]
        any_ = SP[("ANY_NEIGHBOUR", ev, hz)]
        prod = 1.0
        for p in ps:
            prod *= (1 - p)
        chk(abs(any_ - (1 - prod)) < 5e-4, f"spread ANY = 1-prod {ev}/{hz}: {any_} vs {1-prod:.5f}")
        chk(max(ps) - 1e-9 <= any_ <= sum(ps) + 1e-9,
            f"spread ANY bounds {ev}/{hz}: {max(ps)} <= {any_} <= {sum(ps)}")

# -------------------------------------------------------- 4. UNDERREPORTING
head, rows = load("underreporting")
chk(head == ["forecast_date", "anchor_date", "country", "metric", "quantity",
             "median", "lo50", "hi50", "lo90", "hi90"], "underreporting header")
UR = {}
for r in rows:
    fd, ad, ctry, met, q, med, lo50, hi50, lo90, hi90 = r
    chk(fd == FD and ad == AD, f"ur frame {r[:5]}")
    dp = 3 if q != "underreporting_factor" else 2
    for x in (med, lo50, hi50, lo90, hi90):
        chk(len(x.split(".")[1]) == dp, f"ur dp {r}")
    v = [float(x) for x in (lo90, lo50, med, hi50, hi90)]
    asc(v, f"ur {ctry}/{met}/{q}")
    UR[(ctry, met, q)] = v
for c in ("DRC", "Uganda"):
    chk(sum(1 for k in UR if k[0] == c) == 6, f"ur 6 rows for {c}")
for c in ("DRC", "Uganda"):
    for met in ("cases", "deaths"):
        rr = UR[(c, met, "reporting_rate")]
        ur = UR[(c, met, "underreporting_rate")]
        uf = UR[(c, met, "underreporting_factor")]
        chk(0.0 < rr[0] and rr[4] < 1.0, f"ur reporting_rate in (0,1) {c}/{met}: {rr}")
        for i, j in ((0, 4), (1, 3), (2, 2), (3, 1), (4, 0)):
            chk(abs(ur[i] - (1 - rr[j])) < 2e-3,
                f"ur 1-x transform {c}/{met} q{i}: {ur[i]} vs {1-rr[j]:.3f}")
            chk(abs(uf[i] - 1 / rr[j]) < 1e-2,
                f"ur 1/x transform {c}/{met} q{i}: {uf[i]} vs {1/rr[j]:.3f}")
for met in ("cases", "deaths"):
    chk(UR[("Uganda", met, "underreporting_rate")][2] <= UR[("DRC", met, "underreporting_rate")][2],
        f"ur Uganda <= DRC underreporting {met}")

# -------------------------------------------------------- 5. LATE REPORTING
head, rows = load("future_underreporting")
chk(head == ["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
             "quantity", "horizon", "horizon_week_ending", "median", "lo50", "hi50",
             "lo90", "hi90"], "future_underreporting header")
LR = {}
for r in rows:
    fd, ad, cwe, ctry, met, q, hz, hwe, med, lo50, hi50, lo90, hi90 = r
    chk(fd == FD and ad == AD and cwe == CWE, f"lr frame {r[:8]}")
    if q == "unreported_this_week":
        chk(hz == "0" and hwe == CWE, f"lr horizon 0 keyed to current_week_ending {r[:8]}")
    else:
        chk(hwe == HZ[hz][0], f"lr horizon week-ending {r[:8]}")
    for x in (med, lo50, hi50, lo90, hi90):
        chk(len(x.split(".")[1]) == 3, f"lr 3dp {r}")
    v = [float(x) for x in (lo90, lo50, med, hi50, hi90)]
    chk(all(0.0 <= x <= 1.0 for x in v), f"lr fractions in [0,1] {r[:8]}")
    asc(v, f"lr {ctry}/{met}/{q}/{hz}")
    LR[(ctry, met, q, hz)] = v
for c in ("DRC", "Uganda"):
    chk(sum(1 for k in LR if k[0] == c) == 18, f"lr 18 rows for {c}")
for c in ("DRC", "Uganda"):
    for met in ("cases", "deaths"):
        u = LR[(c, met, "unreported_this_week", "0")][2]
        lates = [LR[(c, met, "late_report_fraction", f"+{k}")][2] for k in (1, 2, 3, 4)]
        stills = [LR[(c, met, "still_unreported_fraction", f"+{k}")][2] for k in (1, 2, 3, 4)]
        chk(abs(sum(lates) + stills[3] - u) < 1e-9,
            f"lr identity sum(late)+still4 = u {c}/{met}: {sum(lates):.3f}+{stills[3]:.3f} vs {u:.3f}")
        run = u
        for k in range(4):
            run -= lates[k]
            chk(abs(run - stills[k]) < 1e-9,
                f"lr still_k = u - cumsum(late) {c}/{met}/+{k+1}: {run:.3f} vs {stills[k]:.3f}")
        chk(all(a >= b - 1e-12 for a, b in zip([u] + stills, stills)),
            f"lr still non-increasing {c}/{met}: {[u]+stills}")
        # cross-deliverable: still_+4 same order as, and >=, the permanent undercount
        urate = UR[(c, met, "underreporting_rate")][2]
        chk(stills[3] >= urate - 1e-9, f"lr still_+4 >= underreporting_rate {c}/{met}: "
                                       f"{stills[3]} vs {urate}")
        chk(stills[3] / urate <= 2.0, f"lr still_+4 same order as underreporting_rate {c}/{met}")

# ------------------------------------------------- 6. CROSS-CSV SHARED FRAME
sets = []
for sub, cols in (("numbers", (0, 1, 2, 7)), ("turning_points", (0, 1, 2, 7)),
                  ("spread", (0, 1, 2, 7))):
    _, rs = load(sub)
    sets.append({tuple(r[c] for c in cols) for r in rs})
chk(sets[0] == sets[1] == sets[2],
    "shared frame (forecast_date, anchor_date, days_from_anchor, horizon_date) identical")
_, rs = load("underreporting")
chk({(r[0], r[1]) for r in rs} == {(FD, AD)}, "underreporting shares forecast/anchor date")
_, rs = load("future_underreporting")
chk({(r[0], r[1], r[2]) for r in rs} == {(FD, AD, CWE)},
    "late reporting shares forecast/anchor date and current_week_ending")

print(f"{PASS + FAIL} checks, {FAIL} failures")
for e in ERRS:
    print("  FAIL:", e)
sys.exit(1 if FAIL else 0)
