#!/usr/bin/env python3
"""Self-check for the 2026-08-11 combined forecast set (forecasts/all/*)."""
from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "forecasts" / "all"
FD, AD, CWE = "2026-08-11", "2026-08-08", "2026-08-09"
HZD = {"+1": "2026-08-16", "+2": "2026-08-23", "+3": "2026-08-30", "+4": "2026-09-06"}
DFA = {"+1": "8", "+2": "15", "+3": "22", "+4": "29"}
ANCHOR = {("DRC", "cases"): 4209, ("DRC", "deaths"): 1916,
          ("Uganda", "cases"): 20, ("Uganda", "deaths"): 2}
NB = ["Republic of the Congo", "Central African Republic", "South Sudan", "Rwanda",
      "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]

fails: list[str] = []
notes: list[str] = []


def chk(cond: bool, msg: str) -> None:
    if not cond:
        fails.append(msg)


def load(name: str):
    p = OUT / name / f"{FD}_full.csv"
    with p.open() as fh:
        rd = csv.DictReader(fh)
        return list(rd), rd.fieldnames


def asc(r, tag):
    v = [float(r[k]) for k in ("lo90", "lo50", "median", "hi50", "hi90")]
    chk(v[0] <= v[1] <= v[2] <= v[3] <= v[4], f"{tag}: interval not ascending {v}")


# ---------------------------------------------------------------- numbers ----
rows, hdr = load("numbers")
chk(hdr == "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90".split(","),
    f"numbers header {hdr}")
chk(len(rows) == 32, f"numbers rows {len(rows)}")
per = defaultdict(int)
newmed = defaultdict(dict)
cummed = defaultdict(dict)
for r in rows:
    tag = f"numbers {r['country']}/{r['metric']}/{r['type']}/{r['horizon']}"
    per[r["country"]] += 1
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, f"{tag}: frame")
    chk(r["horizon_date"] == HZD[r["horizon"]], f"{tag}: horizon_date")
    chk(r["days_from_anchor"] == DFA[r["horizon"]], f"{tag}: days_from_anchor")
    asc(r, tag)
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        chk(r[k].lstrip("-").isdigit() and int(r[k]) >= 0, f"{tag}: {k} not a non-negative int")
    (newmed if r["type"] == "new" else cummed)[(r["country"], r["metric"])][r["horizon"]] = \
        {k: int(r[k]) for k in ("median", "lo50", "hi50", "lo90", "hi90")}
for c in ("DRC", "Uganda"):
    chk(per[c] == 16, f"numbers: {c} has {per[c]} rows, need 16")
for key, cm in cummed.items():
    run = ANCHOR[key]
    for h in ("+1", "+2", "+3", "+4"):
        run += newmed[key][h]["median"]
        chk(cm[h]["median"] == run, f"numbers {key} {h}: cumulative median {cm[h]['median']} != anchor+sum {run}")
        chk(cm[h]["lo90"] >= ANCHOR[key], f"numbers {key} {h}: cumulative lo90 < anchor")
    for a, b in zip(("+1", "+2", "+3"), ("+2", "+3", "+4")):
        chk(cm[b]["hi90"] - cm[b]["lo90"] >= cm[a]["hi90"] - cm[a]["lo90"],
            f"numbers {key}: cumulative 90% width not widening {a}->{b}")
# new-count interval width: relative width must widen (absolute widths are not
# comparable because +1 spans 8 days and +2..+4 span 7)
for key, nm in newmed.items():
    if key[0] != "DRC":
        continue
    rel = [(nm[h]["hi90"] - nm[h]["lo90"]) / max(nm[h]["median"], 1) for h in ("+1", "+2", "+3", "+4")]
    chk(all(rel[i] < rel[i + 1] for i in range(3)), f"numbers {key}: relative new-count width not widening {rel}")
    absw = [nm[h]["hi90"] - nm[h]["lo90"] for h in ("+1", "+2", "+3", "+4")]
    if not all(absw[i] <= absw[i + 1] for i in range(3)):
        notes.append(f"numbers {key}: absolute new-count 90% width {absw} dips at +1->+2 "
                     f"(the +1 window is 8 days, +2..+4 are 7) - relative width {[round(x,3) for x in rel]} is monotone")
chk(newmed[("Uganda", "cases")]["+1"]["hi90"] >= 1, "numbers Uganda cases: hi90 collapsed to 0")
cfr = [cummed[("DRC", "deaths")][h]["median"] / cummed[("DRC", "cases")][h]["median"]
       for h in ("+1", "+2", "+3", "+4")]
chk(all(0.30 <= x <= 0.71 for x in cfr), f"numbers: implied CFR out of the evidence band {cfr}")
notes.append("numbers: implied DRC cumulative CFR path " + ", ".join(f"{x:.4f}" for x in cfr)
             + f" (anchor naive {ANCHOR[('DRC','deaths')]/ANCHOR[('DRC','cases')]:.4f})")

# --------------------------------------------------------- turning points ----
rows, hdr = load("turning_points")
chk(hdr == "forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability".split(","),
    f"turning_points header {hdr}")
chk(len(rows) == 80, f"turning_points rows {len(rows)}")
tp = defaultdict(dict)
per = defaultdict(int)
for r in rows:
    tag = f"tp {r['country']}/{r['metric']}/{r['event']}/{r['horizon']}"
    per[r["country"]] += 1
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, f"{tag}: frame")
    chk(r["horizon_date"] == HZD[r["horizon"]] and r["days_from_anchor"] == DFA[r["horizon"]], f"{tag}: frame")
    p = float(r["probability"])
    chk(len(r["probability"].split(".")[1]) == 2, f"{tag}: not 2dp")
    chk(0.0 < p < 1.0, f"{tag}: not interior ({p})")
    tp[(r["country"], r["metric"], r["horizon"])][r["event"]] = p
for c in ("DRC", "Uganda"):
    chk(per[c] == 40, f"turning_points: {c} has {per[c]} rows, need 40")
for k, v in tp.items():
    chk(abs(v["continued_trend"] + v["any_substantial_change"] - 1.0) < 1e-9, f"tp {k}: does not sum to 1")
    chk(abs(v["plateau"] + v["peak_decline"] + v["reacceleration"] - v["any_substantial_change"]) < 1e-9,
        f"tp {k}: sub-regimes != any_substantial_change")
for c in ("DRC", "Uganda"):
    for h in ("+1", "+2", "+3", "+4"):
        chk(tp[(c, "deaths", h)]["any_substantial_change"] <= tp[(c, "cases", h)]["any_substantial_change"] + 1e-9,
            f"tp {c} {h}: death regime change > case regime change")

# ---------------------------------------------------------------- spread ----
rows, hdr = load("spread")
chk(hdr == "forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability".split(","),
    f"spread header {hdr}")
chk(len(rows) == 80, f"spread rows {len(rows)}")
sp = defaultdict(dict)
per = defaultdict(int)
for r in rows:
    tag = f"spread {r['neighbour_country']}/{r['event']}/{r['horizon']}"
    per[r["neighbour_country"]] += 1
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, f"{tag}: frame")
    chk(r["horizon_date"] == HZD[r["horizon"]] and r["days_from_anchor"] == DFA[r["horizon"]], f"{tag}: frame")
    chk(r["source_countries"] == "DRC;Uganda", f"{tag}: source_countries")
    p = float(r["probability"])
    chk(0.0 < p < 1.0, f"{tag}: not interior ({p})")
    sp[(r["neighbour_country"], r["event"])][r["horizon"]] = p
for n in NB:
    chk(per[n] == 8, f"spread: {n} has {per[n]} rows, need 8")
chk(per["ANY_NEIGHBOUR"] == 8, f"spread: ANY_NEIGHBOUR has {per['ANY_NEIGHBOUR']} rows, need 8")
for key, v in sp.items():
    seq = [v[h] for h in ("+1", "+2", "+3", "+4")]
    chk(all(seq[i] <= seq[i + 1] for i in range(3)), f"spread {key}: not non-decreasing {seq}")
for n in NB + ["ANY_NEIGHBOUR"]:
    for h in ("+1", "+2", "+3", "+4"):
        chk(sp[(n, "local_transmission")][h] <= sp[(n, "imported_case")][h],
            f"spread {n} {h}: local > imported")
for ev in ("imported_case", "local_transmission"):
    for h in ("+1", "+2", "+3", "+4"):
        ps = [sp[(n, ev)][h] for n in NB]
        any_ = sp[("ANY_NEIGHBOUR", ev)][h]
        prod = 1.0
        for p in ps:
            prod *= 1 - p
        chk(abs((1 - prod) - any_) < 5e-4, f"spread {ev} {h}: ANY != 1-prod ({any_} vs {1-prod:.5f})")
        chk(max(ps) <= any_ <= sum(ps) + 1e-9, f"spread {ev} {h}: ANY outside [max, sum]")

# -------------------------------------------------------- underreporting ----
rows, hdr = load("underreporting")
chk(hdr == "forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90".split(","),
    f"underreporting header {hdr}")
chk(len(rows) == 12, f"underreporting rows {len(rows)}")
ur = defaultdict(dict)
per = defaultdict(int)
for r in rows:
    tag = f"ur {r['country']}/{r['metric']}/{r['quantity']}"
    per[r["country"]] += 1
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, f"{tag}: frame")
    chk("horizon" not in r and "days_from_anchor" not in r, f"{tag}: unexpected horizon column")
    asc(r, tag)
    dp = 2 if r["quantity"] == "underreporting_factor" else 3
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        chk(len(r[k].split(".")[1]) == dp, f"{tag}: {k} not {dp}dp")
    ur[(r["country"], r["metric"])][r["quantity"]] = {k: float(r[k]) for k in
                                                      ("median", "lo50", "hi50", "lo90", "hi90")}
for c in ("DRC", "Uganda"):
    chk(per[c] == 6, f"underreporting: {c} has {per[c]} rows, need 6")
PAIR = {"median": "median", "lo50": "hi50", "hi50": "lo50", "lo90": "hi90", "hi90": "lo90"}
for key, q in ur.items():
    for k, kk in PAIR.items():
        chk(abs(q["underreporting_rate"][k] - (1 - q["reporting_rate"][kk])) <= 2e-3,
            f"ur {key}: 1-x transform off at {k}")
        chk(abs(q["underreporting_factor"][k] - 1 / q["reporting_rate"][kk]) <= 8e-3,
            f"ur {key}: 1/x transform off at {k}")
    chk(0 < q["reporting_rate"]["median"] <= 1, f"ur {key}: reporting_rate out of (0,1]")
    chk(q["reporting_rate"]["hi90"] < 1.0, f"ur {key}: reporting_rate hi90 == 1.0")
for met in ("cases", "deaths"):
    chk(ur[("Uganda", met)]["underreporting_rate"]["median"] <= ur[("DRC", met)]["underreporting_rate"]["median"],
        f"ur {met}: Uganda underreporting > DRC")

# ------------------------------------------------------- late reporting ----
rows, hdr = load("future_underreporting")
chk(hdr == "forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,median,lo50,hi50,lo90,hi90".split(","),
    f"future_underreporting header {hdr}")
chk(len(rows) == 36, f"future_underreporting rows {len(rows)}")
lr = defaultdict(dict)
per = defaultdict(int)
for r in rows:
    tag = f"lr {r['country']}/{r['metric']}/{r['quantity']}/{r['horizon']}"
    per[r["country"]] += 1
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["current_week_ending"] == CWE, f"{tag}: frame")
    if r["quantity"] == "unreported_this_week":
        chk(r["horizon"] == "0" and r["horizon_week_ending"] == CWE, f"{tag}: horizon")
    else:
        chk(r["horizon_week_ending"] == HZD[r["horizon"]], f"{tag}: horizon_week_ending")
    asc(r, tag)
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        chk(0.0 <= float(r[k]) <= 1.0, f"{tag}: {k} outside [0,1]")
        chk(len(r[k].split(".")[1]) == 3, f"{tag}: {k} not 3dp")
    lr[(r["country"], r["metric"])][(r["quantity"], r["horizon"])] = float(r["median"])
for c in ("DRC", "Uganda"):
    chk(per[c] == 18, f"future_underreporting: {c} has {per[c]} rows, need 18")
for key, v in lr.items():
    u = v[("unreported_this_week", "0")]
    late = [v[("late_report_fraction", f"+{k}")] for k in range(1, 5)]
    still = [v[("still_unreported_fraction", f"+{k}")] for k in range(1, 5)]
    chk(abs(u - (sum(late) + still[3])) <= 1.5e-3, f"lr {key}: u != sum(late)+still4")
    for k in range(4):
        chk(abs(still[k] - (u - sum(late[: k + 1]))) <= 1.5e-3, f"lr {key}: still+{k+1} identity")
    chk(all(still[i] >= still[i + 1] - 1e-9 for i in range(3)), f"lr {key}: still not non-increasing")
    urr = ur[key]["underreporting_rate"]["median"]
    chk(still[3] >= urr - 1e-9, f"lr {key}: still+4 {still[3]} < underreporting_rate {urr}")
    chk(still[3] <= 3 * urr, f"lr {key}: still+4 not same order as underreporting_rate")
    notes.append(f"lr {key}: unreported_this_week {u:.3f}, still+4 {still[3]:.3f} vs underreporting_rate {urr:.3f} "
                 f"(ratio {still[3]/urr:.3f})")

# ------------------------------------------------------------------ report --
print("=" * 78)
for n in notes:
    print("NOTE:", n)
print("=" * 78)
if fails:
    print(f"{len(fails)} FAILURE(S):")
    for f in fails:
        print("  FAIL:", f)
    raise SystemExit(1)
print("ALL CHECKS PASS (0 failures)")
