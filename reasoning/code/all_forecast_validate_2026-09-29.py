#!/usr/bin/env python3
"""Validation of the five combined-pass CSVs for forecast_date 2026-09-29."""
import csv, os, json, datetime as dt, math

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
FD, AD, CWE = "2026-09-29", "2026-09-26", "2026-09-27"
HD  = ["2026-10-04", "2026-10-11", "2026-10-18", "2026-10-25"]
DFA = [8, 15, 22, 29]
ANCHOR = {"cases": 8067, "deaths": 3901}
Q = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10",
     "median","hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
NEIGH = ["Angola","Burundi","Central African Republic","Republic of the Congo",
         "Rwanda","South Sudan","Tanzania","Uganda","Zambia"]

fails, checks = [], 0
def ck(cond, msg):
    global checks
    checks += 1
    if not cond: fails.append(msg)

def load(p):
    with open(os.path.join(ROOT, p)) as f:
        rd = csv.DictReader(f); return rd.fieldnames, list(rd)

# ---------------------------------------------------------------- 3.1 Numbers
hdr, R = load("forecasts/all/numbers/2026-09-29_full.csv")
ck(hdr == ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
           "horizon","horizon_date"] + Q, f"numbers header {hdr}")
ck(len(R) == 16, f"numbers rows {len(R)}")
for r in R:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC", "numbers frame")
    k = int(r["horizon"][1:]) - 1
    ck(r["horizon_date"] == HD[k] and int(r["days_from_anchor"]) == DFA[k], "numbers horizon map")
    v = [int(r[c]) for c in Q]
    ck(all(a <= b for a, b in zip(v, v[1:])), f"numbers ascending {r['metric']}/{r['type']}/{r['horizon']}")
    ck(all(x >= 0 for x in v), "numbers non-negative")
combos = {(r["metric"], r["type"], r["horizon"]) for r in R}
ck(len(combos) == 16, "numbers 16 distinct metric/type/horizon")
idx = {(r["metric"], r["type"], r["horizon"]): r for r in R}
for m in ("cases", "deaths"):
    for c in Q:                                            # cumulative >= anchor, non-decreasing
        prev = ANCHOR[m]
        for k in range(1, 5):
            cur = int(idx[(m, "cumulative", f"+{k}")][c])
            ck(cur >= ANCHOR[m], f"cum>=anchor {m} +{k} {c}")
            ck(cur >= prev, f"cum non-decreasing {m} +{k} {c}")
            prev = cur
    for c in Q:                                            # +1 cumulative == anchor + +1 new
        ck(int(idx[(m,"cumulative","+1")][c]) == ANCHOR[m] + int(idx[(m,"new","+1")][c]),
           f"+1 identity {m} {c}: {idx[(m,'cumulative','+1')][c]} vs {ANCHOR[m]}+{idx[(m,'new','+1')][c]}")
num_med = {(r["metric"], r["type"], r["horizon"]): int(r["median"]) for r in R}

# ---------------------------------------------------------------- 3.2 Turning points
hdr, T = load("forecasts/all/turning_points/2026-09-29_full.csv")
ck(hdr == ["forecast_date","anchor_date","days_from_anchor","country","metric","event",
           "horizon","horizon_date","probability"], f"tp header {hdr}")
ck(len(T) == 40, f"tp rows {len(T)}")
tp = {}
for r in T:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC", "tp frame")
    k = int(r["horizon"][1:]) - 1
    ck(r["horizon_date"] == HD[k] and int(r["days_from_anchor"]) == DFA[k], "tp horizon map")
    p = float(r["probability"])
    ck(0.0 <= p <= 1.0, "tp prob range")
    ck(len(r["probability"].split(".")[1]) == 2, f"tp 2dp {r['probability']}")
    tp[(r["metric"], r["event"], r["horizon"])] = p
for m in ("cases", "deaths"):
    for k in range(1, 5):
        h = f"+{k}"
        ct  = tp[(m, "continued_trend", h)]; an = tp[(m, "any_substantial_change", h)]
        pl  = tp[(m, "plateau", h)]; pd_ = tp[(m, "peak_decline", h)]; ra = tp[(m, "reacceleration", h)]
        ck(abs(ct + an - 1.0) < 1e-9, f"tp ct+any=1 {m}{h}: {ct}+{an}")
        ck(abs(an - (pl + pd_ + ra)) < 1e-9, f"tp any=pl+pd+ra {m}{h}: {an} vs {pl+pd_+ra}")
ck(len({(r["metric"], r["event"], r["horizon"]) for r in T}) == 40, "tp 40 distinct")

# ---------------------------------------------------------------- 3.3 Spillover
hdr, S = load("forecasts/all/spread/2026-09-29_full.csv")
ck(hdr == ["forecast_date","anchor_date","days_from_anchor","source_countries","neighbour_country",
           "event","horizon","horizon_date","probability"], f"spread header {hdr}")
ck(len(S) == 80, f"spread rows {len(S)}")
sp = {}
for r in S:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["source_countries"] == "DRC", "spread frame")
    k = int(r["horizon"][1:]) - 1
    ck(r["horizon_date"] == HD[k] and int(r["days_from_anchor"]) == DFA[k], "spread horizon map")
    ck(len(r["probability"].split(".")[1]) == 3, f"spread 3dp {r['probability']}")
    p = float(r["probability"]); ck(0.0 <= p <= 1.0, "spread prob range")
    sp[(r["neighbour_country"], r["event"], k)] = p
ck(set(x[0] for x in sp) == set(NEIGH + ["ANY_NEIGHBOUR"]), "spread neighbour set")
for nb in NEIGH + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        for k in range(1, 4):
            ck(sp[(nb, ev, k)] >= sp[(nb, ev, k - 1)], f"spread non-decreasing {nb}/{ev}/+{k+1}")
    for k in range(4):
        ck(sp[(nb, "local_transmission", k)] <= sp[(nb, "imported_case", k)], f"spread local<=imported {nb} +{k+1}")
for ev in ("imported_case", "local_transmission"):
    for k in range(4):
        ps = [sp[(nb, ev, k)] for nb in NEIGH]; a = sp[("ANY_NEIGHBOUR", ev, k)]
        ck(max(ps) - 1e-9 <= a <= min(1.0, sum(ps)) + 1e-9,
           f"ANY bounds {ev} +{k+1}: {max(ps)} <= {a} <= {min(1.0,sum(ps))}")

# ---------------------------------------------------------------- 3.4 Underreporting
hdr, U = load("forecasts/all/underreporting/2026-09-29_full.csv")
ck(hdr == ["forecast_date","anchor_date","country","metric","quantity"] + Q, f"ur header {hdr}")
ck(len(U) == 6, f"ur rows {len(U)}")
ur = {}
for r in U:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC", "ur frame")
    v = [float(r[c]) for c in Q]
    ck(all(a <= b + 1e-12 for a, b in zip(v, v[1:])), f"ur ascending {r['metric']}/{r['quantity']}")
    dec = 2 if r["quantity"] == "underreporting_factor" else 3
    ck(all(len(r[c].split(".")[1]) == dec for c in Q), f"ur decimals {r['quantity']}")
    ur[(r["metric"], r["quantity"])] = v
for m in ("cases", "deaths"):
    rr, uu, ff = ur[(m, "reporting_rate")], ur[(m, "underreporting_rate")], ur[(m, "underreporting_factor")]
    ck(all(0 < x <= 1 for x in rr), f"ur rate in (0,1] {m}")
    for i in range(19):                            # bounds swap sides
        ck(abs(uu[i] - round(1 - rr[18 - i], 3)) <= 0.0015, f"ur 1-r {m} {Q[i]}: {uu[i]} vs {1-rr[18-i]:.3f}")
        ck(abs(ff[i] - round(1 / rr[18 - i], 2)) <= 0.015, f"ur 1/r {m} {Q[i]}: {ff[i]} vs {1/rr[18-i]:.2f}")
ck(ur[("deaths","reporting_rate")][9] > ur[("cases","reporting_rate")][9], "ur deaths better ascertained than cases")

# ---------------------------------------------------------------- 3.5 Late reporting
hdr, L = load("forecasts/all/future_underreporting/2026-09-29_full.csv")
ck(hdr == ["forecast_date","anchor_date","current_week_ending","country","metric","quantity",
           "horizon","horizon_week_ending"] + Q, f"fu header {hdr}")
ck(len(L) == 18, f"fu rows {len(L)}")
fu = {}
for r in L:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC", "fu frame")
    ck(r["current_week_ending"] == CWE, "fu current_week_ending")
    if r["horizon"] == "0":
        ck(r["quantity"] == "unreported_this_week" and r["horizon_week_ending"] == CWE, "fu horizon-0 row")
    else:
        k = int(r["horizon"][1:]) - 1
        ck(r["horizon_week_ending"] == HD[k], f"fu horizon_week_ending {r['horizon']}")
    v = [float(r[c]) for c in Q]
    ck(all(a <= b + 1e-12 for a, b in zip(v, v[1:])), f"fu ascending {r['metric']}/{r['quantity']}/{r['horizon']}")
    ck(all(0.0 <= x <= 1.0 for x in v), "fu fraction range")
    ck(all(len(r[c].split(".")[1]) == 3 for c in Q), "fu 3dp")
    fu[(r["metric"], r["quantity"], r["horizon"])] = v
for m in ("cases", "deaths"):
    ck(len([1 for r in L if r["metric"] == m]) == 9, f"fu 9 rows per metric {m}")
    u0 = fu[(m, "unreported_this_week", "0")]
    for i in range(19):
        prev = u0[i]
        for k in range(1, 5):
            cur = fu[(m, "still_unreported_fraction", f"+{k}")][i]
            ck(cur <= prev + 1e-12, f"fu still non-increasing {m} +{k} {Q[i]}")
            prev = cur
        ck(fu[(m, "still_unreported_fraction", "+1")][i] <= u0[i] + 1e-12, f"fu still<=unrep0 {m} {Q[i]}")
    # identity on the MEDIAN, approximate (quantiles of scenario sums do not add)
    s = sum(fu[(m, "late_report_fraction", f"+{k}")][9] for k in range(1, 5)) + \
        fu[(m, "still_unreported_fraction", "+4")][9]
    ck(abs(s - u0[9]) < 0.05, f"fu median identity {m}: sum {s:.3f} vs unrep0 {u0[9]:.3f}")

# ---------------------------------------------------------------- cross-deliverable coherence
# shared-frame columns identical
ck({r["anchor_date"] for r in R + T + S + U + L} == {AD}, "anchor_date identical across CSVs")
ck({r["forecast_date"] for r in R + T + S + U + L} == {FD}, "forecast_date identical across CSVs")
ck({(r["horizon"], r["horizon_date"]) for r in R + T + S} ==
   {(f"+{k+1}", HD[k]) for k in range(4)}, "horizon/horizon_date identical across CSVs")
ck({(r["horizon"], r["days_from_anchor"]) for r in R + T + S} ==
   {(f"+{k+1}", str(DFA[k])) for k in range(4)}, "days_from_anchor identical across CSVs")

# late reporting x underreporting: implied share of the cohort reported by +k
for m in ("cases", "deaths"):
    rr = ur[(m, "reporting_rate")][9]
    imp = [rr * (1 - fu[(m, "still_unreported_fraction", f"+{k}")][9]) for k in range(1, 5)]
    ck(all(a <= b + 1e-12 for a, b in zip(imp, imp[1:])), f"coherence implied-reported non-decreasing {m}")
    ck(imp[3] <= rr + 1e-12, f"coherence implied-reported <= reporting_rate {m}")
    print(f"  coherence {m}: reporting_rate {rr:.3f}; share of cohort's TRUE {m} reported by "
          f"+1..+4 = {[round(x,3) for x in imp]}")

# numbers x turning points: the median path must sit in the modal regime
ev = json.load(open(os.path.join(ROOT, "reasoning/code/_evidence_2026-09-29.json")))
L0 = {"cases": ev["L0_cases_7d_to_anchor"], "deaths": ev["L0_deaths_7d_to_anchor"]}
blk = [8, 7, 7, 7]
for m in ("cases", "deaths"):
    for k in range(4):
        w = num_med[(m, "new", f"+{k+1}")] / blk[k] * 7
        c = math.log(w / L0[m])
        reg = ("reacceleration" if c > math.log(1.075) else
               "plateau" if abs(c) <= math.log(1.075) else
               "peak_decline" if c / (DFA[k] / 7) <= math.log(ev["growth"][m]["adopted_ghat"]) - 0.095
               else "continued_trend")
        modal = max(("continued_trend","plateau","peak_decline","reacceleration"),
                    key=lambda e: tp[(m, e, f"+{k+1}")])
        print(f"  median-path regime {m} +{k+1}: weekly-equiv {w:.0f} vs L0 {L0[m]} -> {reg}; modal regime {modal}")
        ck(reg == modal, f"median path in modal regime {m} +{k+1} ({reg} vs {modal})")

# numbers x underreporting: implied true burden at the anchor and reported D/C over the window
rrC, rrD = ur[("cases","reporting_rate")][9], ur[("deaths","reporting_rate")][9]
cfr_rep = ANCHOR["deaths"] / ANCHOR["cases"]
print(f"  implied true CFR at anchor = reported {cfr_rep:.4f} x (rC/rD {rrC/rrD:.4f}) = {cfr_rep*rrC/rrD:.4f}")
ck(0.25 <= cfr_rep * rrC / rrD <= 0.60, "implied true CFR inside a plausible BDBV band")
for k in range(4):
    dc = num_med[("deaths","new",f"+{k+1}")] / num_med[("cases","new",f"+{k+1}")]
    ck(0.40 <= dc <= 0.60, f"forecast reported D/C at +{k+1} = {dc:.3f} near the observed 0.47-0.51")

print(f"\n{checks} assertions, {len(fails)} failures")
for f_ in fails: print("  FAIL:", f_)
raise SystemExit(1 if fails else 0)
