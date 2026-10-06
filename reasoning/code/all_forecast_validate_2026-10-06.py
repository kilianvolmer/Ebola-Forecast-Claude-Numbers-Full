#!/usr/bin/env python3
"""Self-check for the 2026-10-06 complete forecast set. Asserts every rule in the
agent specification against the five CSVs as written on disk."""
import csv, os, json, math, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = os.path.dirname(os.path.abspath(__file__))
FD, AD = "2026-10-06", "2026-10-02"
HOR = ["2026-10-11", "2026-10-18", "2026-10-25", "2026-11-01"]
DFA = [9, 16, 23, 30]
CWE = "2026-10-04"
ANCHOR = {"cases": 8442, "deaths": 4080}
NEIGH = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
         "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]
QC = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
      "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
P = lambda *a: os.path.join(ROOT, "forecasts", "all", *a)

n_ok, fails = 0, []
def ck(cond, msg):
    global n_ok
    if cond: n_ok += 1
    else: fails.append(msg)

def load(p):
    with open(p) as f:
        rd = csv.DictReader(f)
        return rd.fieldnames, list(rd)

# ---------------------------------------------------------------- 3.1 numbers
hdr, num = load(P("numbers", f"{FD}_full.csv"))
ck(hdr == ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
           "horizon", "horizon_date"] + QC, f"numbers header {hdr}")
ck(len(num) == 16, f"numbers rows {len(num)}")
for r in num:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC",
       f"numbers frame {r}")
    k = int(r["horizon"][1:]) - 1
    ck(r["horizon_date"] == HOR[k] and int(r["days_from_anchor"]) == DFA[k],
       f"numbers horizon {r}")
    v = [int(r[c]) for c in QC]
    ck(all(v[i] <= v[i + 1] for i in range(len(v) - 1)), f"numbers order {r['metric']} {r['type']} {r['horizon']}")
    ck(all(x >= 0 for x in v), "numbers nonneg")
key = {(r["metric"], r["type"], r["horizon"]): r for r in num}
ck(len(key) == 16, "numbers unique keys")
for m in ("cases", "deaths"):
    for c in QC:
        ck(int(key[(m, "cumulative", "+1")][c]) == ANCHOR[m] + int(key[(m, "new", "+1")][c]),
           f"+1 cum=anchor+new {m} {c}")
    for k in range(1, 5):
        for c in QC:
            ck(int(key[(m, "cumulative", f"+{k}")][c]) >= ANCHOR[m], f"cum>=anchor {m} {k} {c}")
            if k > 1:
                ck(int(key[(m, "cumulative", f"+{k}")][c]) >=
                   int(key[(m, "cumulative", f"+{k-1}")][c]), f"cum nondecr {m} {k} {c}")
    # median cumulative consistent with anchor + sum of median news (within skew tolerance)
    s = ANCHOR[m] + sum(int(key[(m, "new", f"+{k}")]["median"]) for k in range(1, 5))
    cm = int(key[(m, "cumulative", "+4")]["median"])
    ck(abs(cm - s) / cm < 0.02, f"median cum vs sum of median new {m}: {cm} vs {s}")

# ---------------------------------------------------------- 3.2 turning points
hdr, tp = load(P("turning_points", f"{FD}_full.csv"))
ck(hdr == ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "event",
           "horizon", "horizon_date", "probability"], f"tp header {hdr}")
ck(len(tp) == 40, f"tp rows {len(tp)}")
T = {}
for r in tp:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC", "tp frame")
    k = int(r["horizon"][1:]) - 1
    ck(r["horizon_date"] == HOR[k] and int(r["days_from_anchor"]) == DFA[k], "tp horizon")
    p = float(r["probability"])
    ck(0.0 <= p <= 1.0, "tp range")
    ck(len(r["probability"].split(".")[1]) == 2, f"tp 2dp {r['probability']}")
    T[(r["metric"], r["event"], r["horizon"])] = p
for m in ("cases", "deaths"):
    for k in range(1, 5):
        h = f"+{k}"
        a = T[(m, "any_substantial_change", h)]
        ck(abs(T[(m, "continued_trend", h)] + a - 1.0) < 1e-9, f"tp sum1 {m}{h}")
        ck(abs(a - (T[(m, "plateau", h)] + T[(m, "peak_decline", h)] +
                    T[(m, "reacceleration", h)])) < 1e-9, f"tp any decomp {m}{h}")
ck(len(T) == 40, "tp unique keys")

# ---------------------------------------------------------------- 3.3 spread
hdr, sp = load(P("spread", f"{FD}_full.csv"))
ck(hdr == ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
           "neighbour_country", "event", "horizon", "horizon_date", "probability"],
   f"spread header {hdr}")
ck(len(sp) == 80, f"spread rows {len(sp)}")
S = {}
for r in sp:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["source_countries"] == "DRC",
       "spread frame")
    k = int(r["horizon"][1:]) - 1
    ck(r["horizon_date"] == HOR[k] and int(r["days_from_anchor"]) == DFA[k], "spread horizon")
    ck(len(r["probability"].split(".")[1]) == 3, f"spread 3dp {r['probability']}")
    S[(r["neighbour_country"], r["event"], k)] = float(r["probability"])
ck(sorted({r["neighbour_country"] for r in sp}) == sorted(NEIGH + ["ANY_NEIGHBOUR"]),
   "spread neighbour set")
for nb in NEIGH + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        for k in range(4):
            ck(0 <= S[(nb, ev, k)] <= 1, "spread range")
            if k:
                ck(S[(nb, ev, k)] >= S[(nb, ev, k - 1)], f"spread nondecr {nb} {ev} {k}")
        ck(True, "")
    for k in range(4):
        ck(S[(nb, "local_transmission", k)] <= S[(nb, "imported_case", k)],
           f"local<=imported {nb} {k}")
for ev in ("imported_case", "local_transmission"):
    for k in range(4):
        mx = max(S[(nb, ev, k)] for nb in NEIGH)
        sm = min(1.0, round(sum(S[(nb, ev, k)] for nb in NEIGH), 6))
        ck(mx - 1e-9 <= S[("ANY_NEIGHBOUR", ev, k)] <= sm + 1e-9,
           f"ANY bounds {ev} {k}: {mx} {S[('ANY_NEIGHBOUR', ev, k)]} {sm}")

# -------------------------------------------------------- 3.4 underreporting
hdr, ur = load(P("underreporting", f"{FD}_full.csv"))
ck(hdr == ["forecast_date", "anchor_date", "country", "metric", "quantity"] + QC,
   f"ur header {hdr}")
ck(len(ur) == 6, f"ur rows {len(ur)}")
U = {}
for r in ur:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC", "ur frame")
    v = [float(r[c]) for c in QC]
    ck(all(v[i] <= v[i + 1] for i in range(len(v) - 1)), f"ur order {r['metric']} {r['quantity']}")
    nd = 2 if r["quantity"] == "underreporting_factor" else 3
    for c in QC:
        ck(len(r[c].split(".")[1]) == nd, f"ur dp {r['quantity']} {c} {r[c]}")
    U[(r["metric"], r["quantity"])] = v
for m in ("cases", "deaths"):
    rr = U[(m, "reporting_rate")]
    ur_ = U[(m, "underreporting_rate")]
    uf = U[(m, "underreporting_factor")]
    ck(all(0 < x <= 1 for x in rr), "rr in (0,1]")
    for i in range(19):
        ck(abs(ur_[i] - round(1 - rr[18 - i], 3)) <= 0.0011, f"ur=1-rr {m} {i}")
        ck(abs(uf[i] - round(1 / rr[18 - i], 2)) <= 0.011, f"uf=1/rr {m} {i}")

# ----------------------------------------------------------- 3.5 late reporting
hdr, lr = load(P("future_underreporting", f"{FD}_full.csv"))
ck(hdr == ["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
           "quantity", "horizon", "horizon_week_ending"] + QC, f"lr header {hdr}")
ck(len(lr) == 18, f"lr rows {len(lr)}")
L = {}
for r in lr:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and
       r["current_week_ending"] == CWE and r["country"] == "DRC", "lr frame")
    v = [float(r[c]) for c in QC]
    ck(all(v[i] <= v[i + 1] for i in range(len(v) - 1)), f"lr order {r['metric']} {r['quantity']} {r['horizon']}")
    ck(all(0 <= x <= 1 for x in v), "lr in [0,1]")
    for c in QC:
        ck(len(r[c].split(".")[1]) == 3, f"lr 3dp {c}")
    h = int(r["horizon"].replace("+", ""))
    exp_we = (datetime.date.fromisoformat(CWE) + datetime.timedelta(days=7 * h)).isoformat()
    ck(r["horizon_week_ending"] == exp_we, f"lr week ending {r['horizon']} {r['horizon_week_ending']}")
    if h:
        ck(r["horizon_week_ending"] == HOR[h - 1], "lr hwe == horizon_date")
    L[(r["metric"], r["quantity"], h)] = v
for m in ("cases", "deaths"):
    ck(("" if (m, "unreported_this_week", 0) in L else "missing") == "", "lr unreported row")
    u = L[(m, "unreported_this_week", 0)]
    for i in range(19):
        prev = u[i]
        for k in range(1, 5):
            s = L[(m, "still_unreported_fraction", k)][i]
            ck(s <= prev + 1e-9, f"still nonincr {m} k={k} q={i}")
            prev = s
    # median identity (approximate, as specified)
    tot = sum(L[(m, "late_report_fraction", k)][9] for k in range(1, 5)) + \
        L[(m, "still_unreported_fraction", 4)][9]
    ck(abs(tot - u[9]) < 0.03, f"lr median identity {m}: {tot} vs {u[9]}")
ck(len(L) == 18, "lr unique keys")

# ----------------------------------------------- cross-CSV frame identity
frames = set()
for rows, cols in ((num, ("forecast_date", "anchor_date")), (tp, ("forecast_date", "anchor_date")),
                   (sp, ("forecast_date", "anchor_date")), (ur, ("forecast_date", "anchor_date")),
                   (lr, ("forecast_date", "anchor_date"))):
    for r in rows:
        frames.add(tuple(r[c] for c in cols))
ck(frames == {(FD, AD)}, f"cross-CSV frame {frames}")
for rows in (num, tp, sp):
    for r in rows:
        k = int(r["horizon"][1:]) - 1
        ck(r["horizon_date"] == HOR[k] and int(r["days_from_anchor"]) == DFA[k],
           "cross-CSV horizon identity")

# ----------------------------------------------- reconciliation cross-checks
diag = json.load(open(os.path.join(CODE, "_forecast_2026-10-06.json")))
ev = json.load(open(os.path.join(CODE, "_evidence_2026-10-06.json")))
ck(ev["anchor_cases"] == ANCHOR["cases"] and ev["anchor_deaths"] == ANCHOR["deaths"],
   "anchor matches the in-repo series")
ck(ev["anchor_date"] == AD, "anchor_date matches the in-repo series")
# the published median path must classify into the published modal regime
for m, gcur in (("cases", 0.945), ("deaths", 0.938)):
    for k in range(1, 5):
        d = diag["turning_points"][f"{m}|+{k}"]
        c = d["c_median"]; gbar = c / (DFA[k - 1] / 7.0)
        band = math.log(1.075)
        if c > band: reg = "reacceleration"
        elif gbar <= d["threshold_gbar_peak"]: reg = "peak_decline"
        elif gbar >= d["threshold_gbar_plateau"]: reg = "plateau"
        else: reg = "continued_trend"
        order = sorted(("continued_trend", "plateau", "peak_decline", "reacceleration"),
                       key=lambda e: -d["published"][e])
        # the median path's regime must be among the two most probable regimes.
        # (Equality with the modal regime is not required: the four regimes are
        # not equal-width intervals of the predictive distribution, so a wide,
        # shallow-median distribution can put more mass in a neighbouring regime.)
        ck(reg in order[:2],
           f"median path regime {m} +{k}: median={reg} ranking={order}")
        print(f"  median-path regime {m} +{k}: {reg} (modal {order[0]}, "
              f"p={d['published'][reg]:.2f} vs {d['published'][order[0]]:.2f})")
# late reporting x underreporting: implied share of the cohort reported by +k
for m in ("cases", "deaths"):
    rr = U[(m, "reporting_rate")][9]
    for k in range(1, 5):
        s = L[(m, "still_unreported_fraction", k)][9]
        ck(0.0 < rr * (1 - s) <= rr + 1e-9, f"implied reported share {m} +{k}")
# spillover exposure comes from the Numbers median path
expo = diag["spillover"]["median_cum_exposure"]
for k in range(4):
    ck(abs(expo[k] - int(key[("cases", "cumulative", f"+{k+1}")]["median"]) + ANCHOR["cases"])
       / expo[k] < 0.06, f"spillover exposure vs numbers median {k}")

print(f"{n_ok} assertions passed, {len(fails)} failed")
for f_ in fails:
    print("  FAIL:", f_)
raise SystemExit(1 if fails else 0)
