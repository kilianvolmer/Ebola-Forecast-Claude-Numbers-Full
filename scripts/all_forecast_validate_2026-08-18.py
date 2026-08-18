#!/usr/bin/env python3
"""Self-check for the five 2026-08-18 combined-pass CSVs.  Exit non-zero on failure."""
from __future__ import annotations

import csv
import sys
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "forecasts" / "all"
FD, AD = "2026-08-18", "2026-08-15"
CWE = "2026-08-16"
HOR = ["2026-08-23", "2026-08-30", "2026-09-06", "2026-09-13"]
DFA = ["8", "15", "22", "29"]
ANCHOR = {("DRC", "cases"): 4945, ("DRC", "deaths"): 2325,
          ("Uganda", "cases"): 20, ("Uganda", "deaths"): 2}
NEIGHBOURS = ["Republic of the Congo", "Central African Republic", "South Sudan",
              "Rwanda", "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]
HEADERS = {
    "numbers": "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90",
    "turning_points": "forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability",
    "spread": "forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability",
    "underreporting": "forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90",
    "future_underreporting": "forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,median,lo50,hi50,lo90,hi90",
}

fails, notes = [], []


def ck(cond, msg):
    if not cond:
        fails.append(msg)


def load(name):
    p = OUT / name / f"{FD}_full.csv"
    with p.open() as fh:
        rd = list(csv.reader(fh))
    ck(",".join(rd[0]) == HEADERS[name], f"{name}: header mismatch -> {','.join(rd[0])}")
    hdr = rd[0]
    return [dict(zip(hdr, r)) for r in rd[1:]]


NUM = load("numbers")
TP = load("turning_points")
SP = load("spread")
UR = load("underreporting")
LR = load("future_underreporting")

# ---------------------------------------------------------------- shared frame
for name, rows in (("numbers", NUM), ("turning_points", TP), ("spread", SP),
                   ("underreporting", UR), ("future_underreporting", LR)):
    ck(all(r["forecast_date"] == FD for r in rows), f"{name}: forecast_date")
    ck(all(r["anchor_date"] == AD for r in rows), f"{name}: anchor_date")
for name, rows in (("numbers", NUM), ("turning_points", TP), ("spread", SP)):
    for r in rows:
        i = int(r["horizon"][1:]) - 1
        ck(r["days_from_anchor"] == DFA[i], f"{name}: days_from_anchor {r}")
        ck(r["horizon_date"] == HOR[i], f"{name}: horizon_date {r}")
for r in LR:
    ck(r["current_week_ending"] == CWE, "late: current_week_ending")
    if r["horizon"] == "0":
        ck(r["horizon_week_ending"] == CWE, "late: horizon_week_ending at h=0")
    else:
        ck(r["horizon_week_ending"] == HOR[int(r["horizon"][1:]) - 1], "late: horizon_week_ending")
ck(set(r["days_from_anchor"] for r in NUM) == set(DFA), "numbers: DFA set")

# --------------------------------------------------------------- interval order
def order(rows, tag, cast=float):
    for r in rows:
        v = [cast(r[c]) for c in ("lo90", "lo50", "median", "hi50", "hi90")]
        ck(all(v[i] <= v[i + 1] for i in range(4)), f"{tag}: interval order {r}")


order(NUM, "numbers")
order(UR, "underreporting")
order(LR, "late")

# -------------------------------------------------------------------- numbers
for c in ("DRC", "Uganda"):
    sub = [r for r in NUM if r["country"] == c]
    ck(len(sub) == 16, f"numbers: {c} has {len(sub)} rows, want 16")
for r in NUM:
    for col in ("median", "lo50", "hi50", "lo90", "hi90"):
        ck(r[col].isdigit(), f"numbers: non-negative integer expected, got {r[col]}")
for c, met in product(("DRC", "Uganda"), ("cases", "deaths")):
    new = {r["horizon"]: int(r["median"]) for r in NUM
           if r["country"] == c and r["metric"] == met and r["type"] == "new"}
    cum = [r for r in NUM if r["country"] == c and r["metric"] == met and r["type"] == "cumulative"]
    run = ANCHOR[(c, met)]
    for k in range(4):
        run += new[f"+{k+1}"]
        row = [x for x in cum if x["horizon"] == f"+{k+1}"][0]
        ck(int(row["median"]) == run,
           f"numbers: {c} {met} cum median {row['median']} != anchor+sum {run}")
        ck(int(row["lo90"]) >= ANCHOR[(c, met)], f"numbers: {c} {met} cum lo90 < anchor")
    w = [int(x["hi90"]) - int(x["lo90"]) for x in
         sorted(cum, key=lambda z: int(z["horizon"][1:]))]
    ck(all(w[i] <= w[i + 1] for i in range(3)), f"numbers: {c} {met} cumulative width not widening {w}")
    nw = [(int(r["hi90"]) + 1) / (int(r["lo90"]) + 1) for r in sorted(
        [r for r in NUM if r["country"] == c and r["metric"] == met and r["type"] == "new"],
        key=lambda z: int(z["horizon"][1:]))]
    ck(all(nw[i] <= nw[i + 1] + 1e-9 for i in range(3)),
       f"numbers: {c} {met} new relative width not widening {nw}")
# Uganda ~0 median must not have a collapsed upper bound on cases
ug = [r for r in NUM if r["country"] == "Uganda" and r["metric"] == "cases" and r["type"] == "new"]
ck(all(int(r["hi90"]) >= 1 for r in ug), "numbers: Uganda new-case hi90 collapsed to 0")
# CFR band
cc = {r["horizon"]: int(r["median"]) for r in NUM
      if r["country"] == "DRC" and r["metric"] == "cases" and r["type"] == "cumulative"}
dd = {r["horizon"]: int(r["median"]) for r in NUM
      if r["country"] == "DRC" and r["metric"] == "deaths" and r["type"] == "cumulative"}
cfr = [dd[f"+{k+1}"] / cc[f"+{k+1}"] for k in range(4)]
ck(all(0.30 <= x <= 0.50 for x in cfr), f"numbers: DRC cumulative CFR outside 0.30-0.50 {cfr}")
notes.append("DRC cumulative CFR path (published medians): "
             + ", ".join(f"{x:.4f}" for x in cfr) + "  [BDBV historical band 0.30-0.50, CEPI]")

# ------------------------------------------------------------- turning points
for c in ("DRC", "Uganda"):
    ck(len([r for r in TP if r["country"] == c]) == 40, f"turning_points: {c} row count")
tp = {}
for r in TP:
    tp[(r["country"], r["metric"], r["event"], r["horizon"])] = float(r["probability"])
for (c, met, k) in product(("DRC", "Uganda"), ("cases", "deaths"), range(1, 5)):
    h = f"+{k}"
    ct, an = tp[(c, met, "continued_trend", h)], tp[(c, met, "any_substantial_change", h)]
    pl, pd, re_ = (tp[(c, met, e, h)] for e in ("plateau", "peak_decline", "reacceleration"))
    ck(abs(ct + an - 1.0) < 1e-9, f"tp: {c} {met} {h} cont+any != 1 ({ct}+{an})")
    ck(abs(pl + pd + re_ - an) < 1e-9, f"tp: {c} {met} {h} sub-regimes != any")
    for e, v in (("continued_trend", ct), ("any", an), ("plateau", pl),
                 ("peak_decline", pd), ("reacceleration", re_)):
        ck(0.0 < v < 1.0, f"tp: {c} {met} {h} {e} not interior ({v})")
for c, k in product(("DRC", "Uganda"), range(1, 5)):
    h = f"+{k}"
    ck(tp[(c, "deaths", "any_substantial_change", h)] <= tp[(c, "cases", "any_substantial_change", h)] + 1e-9,
       f"tp: {c} {h} death change > case change")

# -------------------------------------------------------------------- spread
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    ck(len([r for r in SP if r["neighbour_country"] == nb]) == 8, f"spread: {nb} row count")
ck(all(r["source_countries"] == "DRC;Uganda" for r in SP), "spread: source_countries")
sp = {}
for r in SP:
    sp[(r["neighbour_country"], r["event"], r["horizon"])] = float(r["probability"])
for nb, ev in product(NEIGHBOURS + ["ANY_NEIGHBOUR"], ("imported_case", "local_transmission")):
    v = [sp[(nb, ev, f"+{k+1}")] for k in range(4)]
    ck(all(v[i] <= v[i + 1] + 1e-12 for i in range(3)), f"spread: {nb} {ev} not non-decreasing {v}")
    ck(all(0.0 < x < 1.0 for x in v), f"spread: {nb} {ev} not interior {v}")
for nb, k in product(NEIGHBOURS + ["ANY_NEIGHBOUR"], range(1, 5)):
    h = f"+{k}"
    ck(sp[(nb, "local_transmission", h)] <= sp[(nb, "imported_case", h)] + 1e-12,
       f"spread: {nb} {h} local > imported")
for ev, k in product(("imported_case", "local_transmission"), range(1, 5)):
    h = f"+{k}"
    ps = [sp[(nb, ev, h)] for nb in NEIGHBOURS]
    any_ = sp[("ANY_NEIGHBOUR", ev, h)]
    prod_ = 1.0
    for p in ps:
        prod_ *= (1 - p)
    ck(abs(any_ - (1 - prod_)) < 5e-4, f"spread: ANY {ev} {h} != 1-prod ({any_} vs {1-prod_:.5f})")
    ck(max(ps) <= any_ <= sum(ps) + 1e-9, f"spread: ANY bounds {ev} {h}")

# ------------------------------------------------------------ underreporting
for c in ("DRC", "Uganda"):
    ck(len([r for r in UR if r["country"] == c]) == 6, f"underreporting: {c} row count")
ur = {}
for r in UR:
    ur[(r["country"], r["metric"], r["quantity"])] = {k: float(r[k]) for k in
                                                      ("median", "lo50", "hi50", "lo90", "hi90")}
for c, met in product(("DRC", "Uganda"), ("cases", "deaths")):
    rr, uu, ff = (ur[(c, met, q)] for q in
                  ("reporting_rate", "underreporting_rate", "underreporting_factor"))
    for a, b in (("median", "median"), ("lo50", "hi50"), ("hi50", "lo50"),
                 ("lo90", "hi90"), ("hi90", "lo90")):
        ck(abs(uu[a] - (1 - rr[b])) < 2e-3, f"ur: {c} {met} 1-x transform {a}")
        ck(abs(ff[a] - 1 / rr[b]) < 1e-2, f"ur: {c} {met} 1/x transform {a}")
    ck(0 < rr["median"] <= 1.0 and rr["hi90"] < 1.0, f"ur: {c} {met} reporting_rate hits 1.0")
for met in ("cases", "deaths"):
    ck(ur[("Uganda", met, "underreporting_rate")]["median"]
       <= ur[("DRC", met, "underreporting_rate")]["median"],
       f"ur: Uganda underreporting > DRC for {met}")

# -------------------------------------------------------------- late reporting
for c in ("DRC", "Uganda"):
    ck(len([r for r in LR if r["country"] == c]) == 18, f"late: {c} row count")
lr = {}
for r in LR:
    lr[(r["country"], r["metric"], r["quantity"], r["horizon"])] = float(r["median"])
for r in LR:
    for col in ("median", "lo50", "hi50", "lo90", "hi90"):
        ck(0.0 <= float(r[col]) <= 1.0, f"late: fraction out of [0,1] {r}")
for c, met in product(("DRC", "Uganda"), ("cases", "deaths")):
    u = lr[(c, met, "unreported_this_week", "0")]
    lt = [lr[(c, met, "late_report_fraction", f"+{k+1}")] for k in range(4)]
    st = [lr[(c, met, "still_unreported_fraction", f"+{k+1}")] for k in range(4)]
    ck(abs(u - (sum(lt) + st[3])) < 2e-3, f"late: {c} {met} sum identity {u} vs {sum(lt)+st[3]:.4f}")
    for k in range(4):
        ck(abs(st[k] - (u - sum(lt[: k + 1]))) < 2e-3, f"late: {c} {met} ladder at +{k+1}")
    ck(all(st[i] >= st[i + 1] - 1e-12 for i in range(3)), f"late: {c} {met} still not non-increasing")
    urate = ur[(c, met, "underreporting_rate")]["median"]
    ck(st[3] >= urate - 5e-3, f"late: {c} {met} still_+4 {st[3]} < underreporting_rate {urate}")
    ck(st[3] / urate < 3.0, f"late: {c} {met} still_+4 not same order as underreporting_rate")
    notes.append(f"late<->ur {c} {met}: still_+4 {st[3]:.3f} vs underreporting_rate {urate:.3f} "
                 f"(ratio {st[3]/urate:.2f})")

# --------------------------------------------------------- numbers <-> tp <-> spread
growth = [int(r["median"]) for r in sorted(
    [r for r in NUM if r["country"] == "DRC" and r["metric"] == "cases" and r["type"] == "new"],
    key=lambda z: int(z["horizon"][1:]))]
weq = [growth[0] * 7 / 8] + growth[1:]
ck(all(weq[i] < weq[i + 1] * 1.15 for i in range(3)), "coherence: DRC median path shape")
notes.append("DRC new-case medians, 7-day-equivalent: " + ", ".join(f"{x:.0f}" for x in weq))
for k in range(1, 5):
    ct = tp[("DRC", "cases", "continued_trend", f"+{k}")]
    re_ = tp[("DRC", "cases", "reacceleration", f"+{k}")]
    pd_ = tp[("DRC", "cases", "peak_decline", f"+{k}")]
    ck(ct + re_ > pd_ * 2, f"coherence: growing median but weak growth-side mass at +{k}")
    ck(ct == max(ct, re_, pd_, tp[("DRC", "cases", "plateau", f"+{k}")]),
       f"coherence: continued_trend not modal at +{k} (median path is continued_trend)")
notes.append("DRC cases growth-side mass (cont+reacc): "
             + ", ".join(f"{tp[('DRC','cases','continued_trend',f'+{k}')] + tp[('DRC','cases','reacceleration',f'+{k}')]:.2f}"
                         for k in range(1, 5)))

print("\n".join("NOTE  " + n for n in notes))
if fails:
    print("\n".join("FAIL  " + f for f in fails))
    print(f"\n{len(fails)} FAILURES")
    sys.exit(1)
print("\nALL CHECKS PASS (0 failures)")
