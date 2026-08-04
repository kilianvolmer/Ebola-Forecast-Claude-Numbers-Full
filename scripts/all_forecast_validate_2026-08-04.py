#!/usr/bin/env python3
"""Self-check for the combined ("all") 2026-08-04 forecast set. Exits non-zero on any failure."""
import csv, sys
from pathlib import Path
from collections import defaultdict

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
FD, AD, CWE = "2026-08-04", "2026-08-02", "2026-08-02"
H, HD, DFA = ["+1", "+2", "+3", "+4"], ["2026-08-09", "2026-08-16", "2026-08-23", "2026-08-30"], ["7", "14", "21", "28"]
ANCH = {("DRC", "cases"): 3802, ("DRC", "deaths"): 1707, ("Uganda", "cases"): 20, ("Uganda", "deaths"): 2}
NEIGH = ["South Sudan", "Rwanda", "Tanzania", "Kenya", "Burundi", "Central African Republic",
         "Republic of the Congo", "Zambia", "Angola"]
fails, notes = [], []
def ck(c, m):
    if not c: fails.append(m)

def load(sub):
    p = REPO / "forecasts" / "all" / sub / f"{FD}_full.csv"
    with open(p) as f:
        r = csv.DictReader(f); rows = list(r); hdr = r.fieldnames
    return p, hdr, rows

def asc(r, tag):
    v = [float(r[k]) for k in ("lo90", "lo50", "median", "hi50", "hi90")]
    ck(v == sorted(v), f"{tag}: interval not ascending {v}")

# ---------------------------------------------------------------- 3.1 numbers
p, hdr, rows = load("numbers")
ck(hdr == "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90".split(","), "numbers header")
for r in rows:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD, "numbers shared frame")
    ck(r["horizon_date"] == HD[H.index(r["horizon"])], "numbers horizon_date")
    ck(r["days_from_anchor"] == DFA[H.index(r["horizon"])], "numbers days_from_anchor")
    asc(r, f"numbers {r['country']}/{r['metric']}/{r['type']}/{r['horizon']}")
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        ck(float(r[k]).is_integer() and float(r[k]) >= 0, f"numbers non-neg int {r}")
for c in ("DRC", "Uganda"):
    ck(sum(1 for r in rows if r["country"] == c) == 16, f"numbers 16 rows for {c}")
    for m in ("cases", "deaths"):
        new = {r["horizon"]: int(r["median"]) for r in rows if r["country"] == c and r["metric"] == m and r["type"] == "new"}
        cum = {r["horizon"]: r for r in rows if r["country"] == c and r["metric"] == m and r["type"] == "cumulative"}
        run = ANCH[(c, m)]
        for i, h in enumerate(H):
            run += new[h]
            ck(int(cum[h]["median"]) == run, f"{c}/{m} cum median != anchor+sum(new) at {h}")
            ck(int(cum[h]["lo90"]) >= ANCH[(c, m)], f"{c}/{m} cum lo90 < anchor at {h}")
        # widening: 90% width of new must be non-decreasing
        w = [int(r["hi90"]) - int(r["lo90"]) for h in H
             for r in rows if r["country"] == c and r["metric"] == m and r["type"] == "new" and r["horizon"] == h]
        ck(all(w[i] <= w[i+1] for i in range(3)), f"{c}/{m} new 90% width not widening: {w}")
        # a ~0 median must not have a collapsed cumulative upper bound at +4
        if new[H[-1]] == 0:
            ck(int(cum[H[-1]]["hi90"]) > ANCH[(c, m)], f"{c}/{m} cum hi90 collapsed at +4")
# CFR in band
cc = {r["horizon"]: int(r["median"]) for r in rows if r["country"] == "DRC" and r["metric"] == "cases" and r["type"] == "cumulative"}
dd = {r["horizon"]: int(r["median"]) for r in rows if r["country"] == "DRC" and r["metric"] == "deaths" and r["type"] == "cumulative"}
cfr = [dd[h] / cc[h] for h in H]
ck(all(0.40 <= x <= 0.55 for x in cfr), f"DRC cumulative CFR path out of band {cfr}")
notes.append(f"numbers OK ({len(rows)} rows); DRC cum CFR path {[round(x,4) for x in cfr]}")

# ---------------------------------------------------------------- 3.2 turning points
p, hdr, rows = load("turning_points")
ck(hdr == "forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability".split(","), "tp header")
T = defaultdict(dict)
for r in rows:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD, "tp shared frame")
    ck(r["horizon_date"] == HD[H.index(r["horizon"])], "tp horizon_date")
    ck(r["days_from_anchor"] == DFA[H.index(r["horizon"])], "tp days_from_anchor")
    pr = float(r["probability"])
    ck(0.0 < pr < 1.0, f"tp probability not interior: {r}")
    ck(len(r["probability"].split(".")[1]) == 2, f"tp not 2dp: {r['probability']}")
    T[(r["country"], r["metric"], r["horizon"])][r["event"]] = pr
for c in ("DRC", "Uganda"):
    ck(sum(1 for r in rows if r["country"] == c) == 40, f"tp 40 rows for {c}")
    for m in ("cases", "deaths"):
        for h in H:
            v = T[(c, m, h)]
            ck(abs(v["continued_trend"] + v["any_substantial_change"] - 1) < 1e-9, f"tp sum!=1 {c}/{m}/{h}")
            ck(abs(v["plateau"] + v["peak_decline"] + v["reacceleration"] - v["any_substantial_change"]) < 1e-9,
               f"tp components != any {c}/{m}/{h}")
    for h in H:
        ck(T[(c, "deaths", h)]["any_substantial_change"] <= T[(c, "cases", h)]["any_substantial_change"] + 1e-9,
           f"tp death change > case change {c}/{h}")
notes.append("turning points OK; DRC cases any_substantial_change " +
             str([T[("DRC", "cases", h)]["any_substantial_change"] for h in H]) +
             " deaths " + str([T[("DRC", "deaths", h)]["any_substantial_change"] for h in H]))

# ---------------------------------------------------------------- 3.3 spillover
p, hdr, rows = load("spread")
ck(hdr == "forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability".split(","), "spread header")
S = defaultdict(dict)
for r in rows:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD, "spread shared frame")
    ck(r["source_countries"] == "DRC;Uganda", "spread source_countries")
    ck(r["horizon_date"] == HD[H.index(r["horizon"])], "spread horizon_date")
    ck(r["days_from_anchor"] == DFA[H.index(r["horizon"])], "spread days_from_anchor")
    pr = float(r["probability"])
    ck(0.0 < pr < 1.0, f"spread probability not interior: {r}")
    S[(r["neighbour_country"], r["event"])][r["horizon"]] = pr
for n in NEIGH + ["ANY_NEIGHBOUR"]:
    ck(sum(1 for r in rows if r["neighbour_country"] == n) == 8, f"spread 8 rows for {n}")
    for ev in ("imported_case", "local_transmission"):
        s = [S[(n, ev)][h] for h in H]
        ck(all(s[i] <= s[i+1] + 1e-12 for i in range(3)), f"spread {n}/{ev} not non-decreasing {s}")
    for h in H:
        ck(S[(n, "local_transmission")][h] <= S[(n, "imported_case")][h] + 1e-12, f"spread local>imported {n}/{h}")
for ev in ("imported_case", "local_transmission"):
    for h in H:
        ps = [S[(n, ev)][h] for n in NEIGH]
        a = S[("ANY_NEIGHBOUR", ev)][h]
        ck(max(ps) <= a + 1e-9 <= sum(ps) + 1e-9, f"spread ANY bounds {ev}/{h}: {max(ps)} <= {a} <= {sum(ps)}")
        prod = 1.0
        for x in ps: prod *= (1 - x)
        ck(abs(a - (1 - prod)) < 5e-4, f"spread ANY != 1-prod {ev}/{h}: {a} vs {1-prod}")
notes.append(f"spillover OK; ANY imported {[S[('ANY_NEIGHBOUR','imported_case')][h] for h in H]}, "
             f"ANY local {[S[('ANY_NEIGHBOUR','local_transmission')][h] for h in H]}")

# ---------------------------------------------------------------- 3.4 underreporting
p, hdr, rows = load("underreporting")
ck(hdr == "forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90".split(","), "ur header")
U = defaultdict(dict)
for r in rows:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD, "ur shared frame")
    asc(r, f"ur {r['country']}/{r['metric']}/{r['quantity']}")
    U[(r["country"], r["metric"])][r["quantity"]] = {k: float(r[k]) for k in ("median", "lo50", "hi50", "lo90", "hi90")}
for c in ("DRC", "Uganda"):
    ck(sum(1 for r in rows if r["country"] == c) == 6, f"ur 6 rows for {c}")
    for m in ("cases", "deaths"):
        rr, ur, uf = U[(c, m)]["reporting_rate"], U[(c, m)]["underreporting_rate"], U[(c, m)]["underreporting_factor"]
        ck(all(0 < rr[k] <= 1 for k in rr), f"ur reporting_rate out of (0,1] {c}/{m}")
        ck(rr["hi90"] < 1.0, f"ur reporting_rate hi90 == 1.0 {c}/{m}")
        for a, b in (("median", "median"), ("lo50", "hi50"), ("hi50", "lo50"), ("lo90", "hi90"), ("hi90", "lo90")):
            ck(abs(ur[a] - (1 - rr[b])) < 1.5e-3, f"ur 1-rate transform {c}/{m} {a}")
            ck(abs(uf[a] - 1 / rr[b]) < 6e-3, f"ur factor transform {c}/{m} {a}: {uf[a]} vs {1/rr[b]}")
for m in ("cases", "deaths"):
    ck(U[("Uganda", m)]["underreporting_rate"]["median"] <= U[("DRC", m)]["underreporting_rate"]["median"],
       f"ur Uganda underreporting > DRC for {m}")
notes.append("underreporting OK; DRC cases rr " + str(U[("DRC", "cases")]["reporting_rate"]["median"]) +
             ", Uganda cases rr " + str(U[("Uganda", "cases")]["reporting_rate"]["median"]))

# ---------------------------------------------------------------- 3.5 late reporting
p, hdr, rows = load("future_underreporting")
ck(hdr == "forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,median,lo50,hi50,lo90,hi90".split(","), "lr header")
L = defaultdict(dict)
for r in rows:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["current_week_ending"] == CWE, "lr shared frame")
    if r["quantity"] == "unreported_this_week":
        ck(r["horizon"] == "0" and r["horizon_week_ending"] == CWE, "lr horizon 0 row")
    else:
        ck(r["horizon_week_ending"] == HD[H.index(r["horizon"])], "lr horizon_week_ending")
    asc(r, f"lr {r['country']}/{r['metric']}/{r['quantity']}/{r['horizon']}")
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        ck(0.0 <= float(r[k]) <= 1.0, f"lr fraction out of [0,1] {r}")
    L[(r["country"], r["metric"])][(r["quantity"], r["horizon"])] = float(r["median"])
for c in ("DRC", "Uganda"):
    ck(sum(1 for r in rows if r["country"] == c) == 18, f"lr 18 rows for {c}")
    for m in ("cases", "deaths"):
        d = L[(c, m)]
        u = d[("unreported_this_week", "0")]
        late = [d[("late_report_fraction", h)] for h in H]
        still = [d[("still_unreported_fraction", h)] for h in H]
        ck(abs(u - (sum(late) + still[-1])) < 1.5e-3, f"lr identity u != sum(late)+still4 {c}/{m}")
        for k in range(4):
            ck(abs(still[k] - (u - sum(late[:k+1]))) < 1.5e-3, f"lr still_{k+1} identity {c}/{m}")
        ck(all(still[i] >= still[i+1] - 1e-12 for i in range(3)), f"lr still not non-increasing {c}/{m}")
        # coherence with 3.4: still_+4 same order of magnitude as, and >=, underreporting_rate
        urate = U[(c, m)]["underreporting_rate"]["median"]
        ck(still[-1] >= urate - 1e-9, f"lr still_+4 ({still[-1]}) < underreporting_rate ({urate}) {c}/{m}")
        ck(still[-1] <= 3 * urate, f"lr still_+4 not same order as underreporting_rate {c}/{m}")
notes.append("late reporting OK; DRC cases u=" + str(L[("DRC", "cases")][("unreported_this_week", "0")]) +
             " still+4=" + str(L[("DRC", "cases")][("still_unreported_fraction", "+4")]))

print("\n".join(notes))
if fails:
    print("\nFAILURES:"); [print("  -", f) for f in fails]; sys.exit(1)
print("\nALL CHECKS PASS (0 failures)")
