#!/usr/bin/env python3
"""Self-check for the 2026-08-25 combined (all-five) forecast set."""

import csv
import itertools

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
FD, AD, CWE = "2026-08-25", "2026-08-21", "2026-08-23"
HORIZ = ["2026-08-30", "2026-09-06", "2026-09-13", "2026-09-20"]
DFA = ["9", "16", "23", "30"]
BLOCK = [9, 7, 7, 7]
ANCHOR = {("DRC", "cases"): 5458, ("DRC", "deaths"): 2606,
          ("Uganda", "cases"): 20, ("Uganda", "deaths"): 2}
NEIGH = ["South Sudan", "Rwanda", "Tanzania", "Kenya", "Burundi",
         "Central African Republic", "Republic of the Congo", "Zambia", "Angola"]

fails, checks = [], 0


def ok(cond, msg):
    global checks
    checks += 1
    if not cond:
        fails.append(msg)


def load(sub):
    with open(f"{ROOT}/forecasts/all/{sub}/{FD}_full.csv") as fh:
        r = csv.DictReader(fh)
        return r.fieldnames, list(r)


HDR = {
    "numbers": ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
                "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"],
    "turning_points": ["forecast_date", "anchor_date", "days_from_anchor", "country",
                       "metric", "event", "horizon", "horizon_date", "probability"],
    "spread": ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
               "neighbour_country", "event", "horizon", "horizon_date", "probability"],
    "underreporting": ["forecast_date", "anchor_date", "country", "metric", "quantity",
                       "median", "lo50", "hi50", "lo90", "hi90"],
    "future_underreporting": ["forecast_date", "anchor_date", "current_week_ending",
                              "country", "metric", "quantity", "horizon",
                              "horizon_week_ending", "median", "lo50", "hi50",
                              "lo90", "hi90"],
}
DATA = {}
for sub, hdr in HDR.items():
    f, rows = load(sub)
    ok(f == hdr, f"{sub}: header mismatch {f}")
    DATA[sub] = rows

# ---------------------------------------------------------------- shared frame
for sub, rows in DATA.items():
    for r in rows:
        ok(r["forecast_date"] == FD, f"{sub}: forecast_date {r['forecast_date']}")
        ok(r["anchor_date"] == AD, f"{sub}: anchor_date {r['anchor_date']}")
        if "days_from_anchor" in r:
            i = HORIZ.index(r["horizon_date"])
            ok(r["days_from_anchor"] == DFA[i],
               f"{sub}: days_from_anchor {r['days_from_anchor']} for {r['horizon_date']}")
            ok(r["horizon"] == f"+{i+1}", f"{sub}: horizon/date mismatch {r}")
        if "current_week_ending" in r:
            ok(r["current_week_ending"] == CWE, f"{sub}: current_week_ending")

# ------------------------------------------------------------- interval order
for sub in ("numbers", "underreporting", "future_underreporting"):
    for r in DATA[sub]:
        v = [float(r[c]) for c in ("lo90", "lo50", "median", "hi50", "hi90")]
        ok(all(v[i] <= v[i + 1] + 1e-9 for i in range(4)),
           f"{sub}: interval not ascending {r}")

# -------------------------------------------------------------------- NUMBERS
nb = DATA["numbers"]
for c in ("DRC", "Uganda"):
    ok(sum(1 for r in nb if r["country"] == c) == 16, f"numbers: {c} row count")
for r in nb:
    for col in ("median", "lo50", "hi50", "lo90", "hi90"):
        ok(r[col].lstrip("-").isdigit() and int(r[col]) >= 0,
           f"numbers: non-negative integer {col} {r}")
for c, m in ANCHOR:
    new = {r["horizon"]: int(r["median"]) for r in nb
           if r["country"] == c and r["metric"] == m and r["type"] == "new"}
    cum = {r["horizon"]: r for r in nb
           if r["country"] == c and r["metric"] == m and r["type"] == "cumulative"}
    run = ANCHOR[(c, m)]
    for k in range(4):
        run += new[f"+{k+1}"]
        ok(int(cum[f"+{k+1}"]["median"]) == run,
           f"numbers: {c} {m} +{k+1} cumulative median != anchor + sum(new)")
        ok(int(cum[f"+{k+1}"]["lo90"]) >= ANCHOR[(c, m)],
           f"numbers: {c} {m} +{k+1} cumulative lo90 < anchor")
    # widths widen with horizon (7-day-equivalent for new, absolute for cumulative)
    wn = [(int(r["hi90"]) - int(r["lo90"])) * 7.0 / BLOCK[int(r["horizon"][1:]) - 1]
          for r in sorted((x for x in nb if x["country"] == c and x["metric"] == m
                           and x["type"] == "new"), key=lambda x: x["horizon"])]
    wc = [int(r["hi90"]) - int(r["lo90"])
          for r in sorted((x for x in nb if x["country"] == c and x["metric"] == m
                           and x["type"] == "cumulative"), key=lambda x: x["horizon"])]
    ok(all(wn[i] <= wn[i + 1] for i in range(3)),
       f"numbers: {c} {m} new 7d-equivalent 90% width not widening {wn}")
    ok(all(wc[i] <= wc[i + 1] for i in range(3)),
       f"numbers: {c} {m} cumulative 90% width not widening {wc}")
cc = {r["horizon"]: int(r["median"]) for r in nb if r["country"] == "DRC"
      and r["metric"] == "cases" and r["type"] == "cumulative"}
cd = {r["horizon"]: int(r["median"]) for r in nb if r["country"] == "DRC"
      and r["metric"] == "deaths" and r["type"] == "cumulative"}
for k in range(4):
    cfr = cd[f"+{k+1}"] / cc[f"+{k+1}"]
    ok(0.30 <= cfr <= 0.50, f"numbers: DRC cumulative CFR +{k+1} = {cfr:.4f} outside CEPI band")
ug = [int(r["hi90"]) for r in nb if r["country"] == "Uganda"
      and r["metric"] == "cases" and r["type"] == "new"]
ok(all(v >= 1 for v in ug), "numbers: Uganda new-case hi90 collapsed to 0")

# ------------------------------------------------------------- TURNING POINTS
tp = DATA["turning_points"]
for c in ("DRC", "Uganda"):
    ok(sum(1 for r in tp if r["country"] == c) == 40, f"turning_points: {c} row count")
P = {(r["country"], r["metric"], r["horizon"], r["event"]): float(r["probability"])
     for r in tp}
for c, m, k in itertools.product(("DRC", "Uganda"), ("cases", "deaths"), range(4)):
    h = f"+{k+1}"
    ct = P[(c, m, h, "continued_trend")]
    an = P[(c, m, h, "any_substantial_change")]
    sub = sum(P[(c, m, h, e)] for e in ("plateau", "peak_decline", "reacceleration"))
    ok(abs(ct + an - 1.0) < 1e-9, f"tp: {c} {m} {h} continued+any != 1 ({ct}+{an})")
    ok(abs(sub - an) < 1e-9, f"tp: {c} {m} {h} sub-regimes {sub} != any {an}")
    for e in ("continued_trend", "any_substantial_change", "plateau",
              "peak_decline", "reacceleration"):
        v = P[(c, m, h, e)]
        ok(0.0 < v < 1.0, f"tp: {c} {m} {h} {e} = {v} not interior")
        ok(len(next(r["probability"] for r in tp if r["country"] == c and r["metric"] == m
                    and r["horizon"] == h and r["event"] == e).split(".")[1]) == 2,
           f"tp: {c} {m} {h} {e} not 2 dp")
for c, k in itertools.product(("DRC", "Uganda"), range(4)):
    h = f"+{k+1}"
    ok(P[(c, "deaths", h, "any_substantial_change")]
       <= P[(c, "cases", h, "any_substantial_change")] + 1e-9,
       f"tp: {c} {h} deaths any_substantial_change > cases")

# ------------------------------------------------------------------ SPILLOVER
sp = DATA["spread"]
ok(len(sp) == 80, f"spread: {len(sp)} rows, expected 80")
for n in NEIGH + ["ANY_NEIGHBOUR"]:
    ok(sum(1 for r in sp if r["neighbour_country"] == n) == 8, f"spread: {n} row count")
for r in sp:
    ok(r["source_countries"] == "DRC;Uganda", "spread: source_countries")
S = {(r["neighbour_country"], r["event"], r["horizon"]): float(r["probability"])
     for r in sp}
for n, ev in itertools.product(NEIGH + ["ANY_NEIGHBOUR"],
                               ("imported_case", "local_transmission")):
    v = [S[(n, ev, f"+{k+1}")] for k in range(4)]
    ok(all(v[i] <= v[i + 1] + 1e-12 for i in range(3)), f"spread: {n} {ev} not non-decreasing {v}")
    ok(all(0.0 < x < 1.0 for x in v), f"spread: {n} {ev} not interior {v}")
for n, k in itertools.product(NEIGH + ["ANY_NEIGHBOUR"], range(4)):
    h = f"+{k+1}"
    ok(S[(n, "local_transmission", h)] <= S[(n, "imported_case", h)] + 1e-12,
       f"spread: {n} {h} local > imported")
for ev, k in itertools.product(("imported_case", "local_transmission"), range(4)):
    h = f"+{k+1}"
    ps = [S[(n, ev, h)] for n in NEIGH]
    anyv = S[("ANY_NEIGHBOUR", ev, h)]
    prod = 1.0
    for p in ps:
        prod *= (1 - p)
    ok(abs((1 - prod) - anyv) < 5e-4, f"spread: {ev} {h} ANY != 1-prod ({1-prod:.5f} vs {anyv})")
    ok(max(ps) <= anyv <= sum(ps) + 1e-12, f"spread: {ev} {h} ANY bounds violated")

# ------------------------------------------------------------- UNDERREPORTING
ur = DATA["underreporting"]
for c in ("DRC", "Uganda"):
    ok(sum(1 for r in ur if r["country"] == c) == 6, f"underreporting: {c} row count")
U = {(r["country"], r["metric"], r["quantity"]): r for r in ur}
COLS = ["median", "lo50", "hi50", "lo90", "hi90"]
REV = {"median": "median", "lo50": "hi50", "hi50": "lo50", "lo90": "hi90", "hi90": "lo90"}
for c, m in itertools.product(("DRC", "Uganda"), ("cases", "deaths")):
    rr, uu, ff = (U[(c, m, q)] for q in
                  ("reporting_rate", "underreporting_rate", "underreporting_factor"))
    for col in COLS:
        ok(abs(float(uu[col]) - (1 - float(rr[REV[col]]))) <= 2e-3,
           f"underreporting: {c} {m} 1-x transform {col}")
        ok(abs(float(ff[col]) - 1 / float(rr[REV[col]])) <= 1e-2,
           f"underreporting: {c} {m} 1/x transform {col}")
        ok(0.0 < float(rr[col]) <= 1.0, f"underreporting: {c} {m} rate out of (0,1]")
        ok(len(rr[col].split(".")[1]) == 3 and len(uu[col].split(".")[1]) == 3,
           f"underreporting: {c} {m} rates not 3 dp")
        ok(len(ff[col].split(".")[1]) == 2, f"underreporting: {c} {m} factor not 2 dp")
    ok(float(rr["hi90"]) < 1.0, f"underreporting: {c} {m} reporting_rate hi90 = 1.0")
for m in ("cases", "deaths"):
    ok(float(U[("Uganda", m, "underreporting_rate")]["median"])
       <= float(U[("DRC", m, "underreporting_rate")]["median"]),
       f"underreporting: Uganda {m} underreporting > DRC")

# -------------------------------------------------------------- LATE REPORTING
lr = DATA["future_underreporting"]
for c in ("DRC", "Uganda"):
    ok(sum(1 for r in lr if r["country"] == c) == 18, f"late: {c} row count")
L = {(r["country"], r["metric"], r["quantity"], r["horizon"]): r for r in lr}
for c, m in itertools.product(("DRC", "Uganda"), ("cases", "deaths")):
    u = float(L[(c, m, "unreported_this_week", "0")]["median"])
    ok(L[(c, m, "unreported_this_week", "0")]["horizon_week_ending"] == CWE,
       f"late: {c} {m} horizon-0 week ending")
    late = [float(L[(c, m, "late_report_fraction", f"+{k+1}")]["median"]) for k in range(4)]
    still = [float(L[(c, m, "still_unreported_fraction", f"+{k+1}")]["median"]) for k in range(4)]
    ok(abs(u - sum(late) - still[3]) <= 2e-3,
       f"late: {c} {m} u {u} != sum(late) {sum(late):.3f} + still4 {still[3]}")
    for k in range(4):
        ok(abs(still[k] - (u - sum(late[:k + 1]))) <= 2e-3,
           f"late: {c} {m} still+{k+1} identity")
    ok(all(still[i] >= still[i + 1] - 1e-12 for i in range(3)),
       f"late: {c} {m} still_unreported not non-increasing {still}")
    for r in lr:
        if r["country"] == c and r["metric"] == m:
            for col in COLS:
                ok(0.0 <= float(r[col]) <= 1.0, f"late: {c} {m} fraction out of [0,1]")
                ok(len(r[col].split(".")[1]) == 3, f"late: {c} {m} not 3 dp")
    urate = float(U[(c, m, "underreporting_rate")]["median"])
    ok(still[3] >= urate - 1e-9, f"late: {c} {m} still+4 {still[3]} < underreporting_rate {urate}")
    ok(still[3] <= urate * 1.25, f"late: {c} {m} still+4 not same order as underreporting_rate")

# ---------------------------------------------------------------------- report
print(f"{checks} checks run")
if fails:
    print(f"*** {len(fails)} FAILURES ***")
    for f in fails:
        print("  -", f)
else:
    print("ALL CHECKS PASS (0 failures)")
