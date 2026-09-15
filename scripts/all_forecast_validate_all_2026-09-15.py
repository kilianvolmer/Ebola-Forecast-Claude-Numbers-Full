#!/usr/bin/env python3
"""
Self-check for the 2026-09-15 combined forecast set.
Validates every structural, ordering, identity and cross-deliverable constraint in the brief,
and checks that all five headers and the shared-frame columns match the 2026-09-08 files.

Run: python3 scripts/all_forecast_validate_all_2026-09-15.py
"""
import csv, json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FD, PREV = "2026-09-15", "2026-09-08"
AD = "2026-09-12"
CWE = "2026-09-13"
HD = ["2026-09-20", "2026-09-27", "2026-10-04", "2026-10-11"]
DFA = ["8", "15", "22", "29"]
HOR = ["+1", "+2", "+3", "+4"]
A_C, A_D, UA_C, UA_D = 7200, 3475, 20, 2
NEIGH = ["Republic of the Congo", "Central African Republic", "South Sudan", "Rwanda",
         "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]

FAIL, WARN, OK = [], [], [0]
def chk(cond, msg):
    if cond: OK[0] += 1
    else: FAIL.append(msg)

def load(kind, date=FD):
    p = ROOT / f"forecasts/all/{kind}/{date}_full.csv"
    with open(p) as f:
        rd = csv.reader(f)
        head = next(rd)
        rows = [r for r in rd]
    return head, rows

# ---------------------------------------------------------------- headers
print("=" * 90)
print("HEADERS — byte-identical to the 2026-09-08 files")
print("=" * 90)
for kind in ("numbers", "turning_points", "spread", "underreporting", "future_underreporting"):
    h, _ = load(kind)
    hp, _ = load(kind, PREV)
    chk(h == hp, f"{kind}: header differs from {PREV}: {h} vs {hp}")
    print(f"  {kind:<22} {'OK' if h == hp else 'MISMATCH'}  {','.join(h)}")

# ---------------------------------------------------------------- 3.1 numbers
print("\n" + "=" * 90)
print("3.1 NUMBERS")
print("=" * 90)
h, rows = load("numbers")
chk(len(rows) == 32, f"numbers: expected 32 rows, got {len(rows)}")
idx = {k: i for i, k in enumerate(h)}
by = {}
for r in rows:
    chk(r[idx["forecast_date"]] == FD, "numbers: bad forecast_date")
    chk(r[idx["anchor_date"]] == AD, "numbers: bad anchor_date")
    i = HOR.index(r[idx["horizon"]])
    chk(r[idx["days_from_anchor"]] == DFA[i], f"numbers: days_from_anchor mismatch {r}")
    chk(r[idx["horizon_date"]] == HD[i], f"numbers: horizon_date mismatch {r}")
    v = [int(r[idx[k]]) for k in ("median", "lo50", "hi50", "lo90", "hi90")]
    med, lo50, hi50, lo90, hi90 = v
    chk(lo90 <= lo50 <= med <= hi50 <= hi90,
        f"numbers: interval order {r[idx['country']]}/{r[idx['metric']]}/{r[idx['type']]}/{r[idx['horizon']]}: {v}")
    chk(all(x >= 0 for x in v), f"numbers: negative value {r}")
    by[(r[idx["country"]], r[idx["metric"]], r[idx["type"]], i)] = dict(
        median=med, lo50=lo50, hi50=hi50, lo90=lo90, hi90=hi90)

for country, anchor in (("DRC", {"cases": A_C, "deaths": A_D}),
                        ("Uganda", {"cases": UA_C, "deaths": UA_D})):
    n = sum(1 for k in by if k[0] == country)
    chk(n == 16, f"numbers: {country} has {n} rows, expected 16")
    for metric in ("cases", "deaths"):
        run = anchor[metric]
        for i in range(4):
            run += by[(country, metric, "new", i)]["median"]
            cum = by[(country, metric, "cumulative", i)]
            chk(cum["median"] == run,
                f"numbers: {country}/{metric} cumulative median {cum['median']} != anchor+sum {run}")
            chk(cum["lo90"] >= anchor[metric],
                f"numbers: {country}/{metric} cumulative lo90 {cum['lo90']} < anchor {anchor[metric]}")
            if i:
                prev = by[(country, metric, "cumulative", i - 1)]["median"]
                chk(cum["median"] >= prev, f"numbers: {country}/{metric} cumulative not monotone")
# widening (7-day-equivalent for `new`, absolute for cumulative)
BLK = [8, 7, 7, 7]
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        wn = [(by[(country, metric, "new", i)]["hi90"] - by[(country, metric, "new", i)]["lo90"]) * 7 / BLK[i]
              for i in range(4)]
        wc = [by[(country, metric, "cumulative", i)]["hi90"] - by[(country, metric, "cumulative", i)]["lo90"]
              for i in range(4)]
        chk(all(wn[i] <= wn[i + 1] + 1e-9 for i in range(3)),
            f"numbers: {country}/{metric} new 90% width not widening (7d-eq): {wn}")
        chk(all(wc[i] <= wc[i + 1] for i in range(3)),
            f"numbers: {country}/{metric} cumulative 90% width not widening: {wc}")
# zero-median case rows keep a non-degenerate upper bound
for i in range(4):
    r = by[("Uganda", "cases", "new", i)]
    chk(r["median"] > 0 or r["hi90"] >= 1, f"numbers: Uganda new cases +{i+1} hi90 collapsed to 0")
# CFR band
print("  horizon  new_cases  new_deaths  cum_cases  cum_deaths  cumCFR")
for i in range(4):
    cc = by[("DRC", "cases", "cumulative", i)]["median"]
    dd = by[("DRC", "deaths", "cumulative", i)]["median"]
    cfr = dd / cc
    chk(0.30 <= cfr <= 0.50, f"numbers: cumulative CFR {cfr:.4f} outside the BDBV band at +{i+1}")
    print(f"  +{i+1}       {by[('DRC','cases','new',i)]['median']:>8}  "
          f"{by[('DRC','deaths','new',i)]['median']:>9}  {cc:>9}  {dd:>10}  {cfr:.4f}")
inc_c = by[("DRC", "cases", "cumulative", 3)]["median"] - A_C
inc_d = by[("DRC", "deaths", "cumulative", 3)]["median"] - A_D
print(f"  incremental reported D:C = {inc_d}/{inc_c} = {inc_d/inc_c:.4f}")

# ---------------------------------------------------------------- 3.2 turning points
print("\n" + "=" * 90)
print("3.2 TURNING POINTS")
print("=" * 90)
h, rows = load("turning_points")
chk(len(rows) == 80, f"turning_points: expected 80 rows, got {len(rows)}")
idx = {k: i for i, k in enumerate(h)}
TP = {}
for r in rows:
    chk(r[idx["forecast_date"]] == FD and r[idx["anchor_date"]] == AD, "tp: bad shared frame")
    i = HOR.index(r[idx["horizon"]])
    chk(r[idx["days_from_anchor"]] == DFA[i] and r[idx["horizon_date"]] == HD[i],
        f"tp: horizon map mismatch {r}")
    p = float(r[idx["probability"]])
    chk(0.0 < p < 1.0, f"tp: probability not interior: {r}")
    chk(len(r[idx["probability"]].split(".")[1]) == 2, f"tp: not 2 dp: {r}")
    TP[(r[idx["country"]], r[idx["metric"]], r[idx["event"]], i)] = p
for country in ("DRC", "Uganda"):
    n = sum(1 for k in TP if k[0] == country)
    chk(n == 40, f"tp: {country} has {n} rows, expected 40")
    for metric in ("cases", "deaths"):
        for i in range(4):
            g = [TP[(country, metric, e, i)] for e in
                 ("continued_trend", "plateau", "peak_decline", "reacceleration")]
            chk(abs(sum(g) - 1.0) < 1e-9, f"tp: {country}/{metric}/+{i+1} regimes sum {sum(g)}")
            asc = TP[(country, metric, "any_substantial_change", i)]
            chk(abs(asc - (1.0 - g[0])) < 1e-9,
                f"tp: {country}/{metric}/+{i+1} any_substantial_change != 1-continued_trend")
            chk(abs(asc - (g[1] + g[2] + g[3])) < 1e-9,
                f"tp: {country}/{metric}/+{i+1} any != plateau+peak+reaccel")
    for i in range(4):
        ac = TP[(country, "cases", "any_substantial_change", i)]
        ad = TP[(country, "deaths", "any_substantial_change", i)]
        chk(ad <= ac + 1e-9, f"tp: {country} death change {ad} > case change {ac} at +{i+1}")
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        print(f"  {country}/{metric}: " + " | ".join(
            f"+{i+1} ct {TP[(country,metric,'continued_trend',i)]:.2f} "
            f"pl {TP[(country,metric,'plateau',i)]:.2f} "
            f"pd {TP[(country,metric,'peak_decline',i)]:.2f} "
            f"re {TP[(country,metric,'reacceleration',i)]:.2f} "
            f"asc {TP[(country,metric,'any_substantial_change',i)]:.2f}" for i in range(4)))

# ---------------------------------------------------------------- 3.3 spillover
print("\n" + "=" * 90)
print("3.3 SPILLOVER")
print("=" * 90)
h, rows = load("spread")
chk(len(rows) == 80, f"spread: expected 80 rows, got {len(rows)}")
idx = {k: i for i, k in enumerate(h)}
SP = {}
for r in rows:
    chk(r[idx["forecast_date"]] == FD and r[idx["anchor_date"]] == AD, "spread: bad shared frame")
    chk(r[idx["source_countries"]] == "DRC;Uganda", f"spread: bad source_countries {r}")
    i = HOR.index(r[idx["horizon"]])
    chk(r[idx["days_from_anchor"]] == DFA[i] and r[idx["horizon_date"]] == HD[i],
        f"spread: horizon map mismatch {r}")
    p = float(r[idx["probability"]])
    chk(0.0 < p < 1.0, f"spread: probability not interior: {r}")
    SP[(r[idx["neighbour_country"]], r[idx["event"]], i)] = p
ents = sorted({k[0] for k in SP})
chk(set(ents) == set(NEIGH) | {"ANY_NEIGHBOUR"}, f"spread: entity set mismatch: {ents}")
for e in ents:
    n = sum(1 for k in SP if k[0] == e)
    chk(n == 8, f"spread: {e} has {n} rows, expected 8")
    for ev in ("imported_case", "local_transmission"):
        v = [SP[(e, ev, i)] for i in range(4)]
        chk(all(v[i] <= v[i + 1] + 1e-12 for i in range(3)), f"spread: {e}/{ev} not non-decreasing: {v}")
    for i in range(4):
        chk(SP[(e, "local_transmission", i)] <= SP[(e, "imported_case", i)] + 1e-12,
            f"spread: {e} local > imported at +{i+1}")
for ev in ("imported_case", "local_transmission"):
    for i in range(4):
        prod = 1.0
        for nb in NEIGH: prod *= (1 - SP[(nb, ev, i)])
        any_calc = 1 - prod
        any_pub = SP[("ANY_NEIGHBOUR", ev, i)]
        chk(abs(any_calc - any_pub) < 5e-4,
            f"spread: ANY {ev} +{i+1} published {any_pub} vs 1-prod {any_calc:.6f}")
        mx = max(SP[(nb, ev, i)] for nb in NEIGH)
        sm = sum(SP[(nb, ev, i)] for nb in NEIGH)
        chk(mx <= any_pub <= sm + 1e-12, f"spread: ANY bounds violated {ev} +{i+1}")
for nb in sorted(NEIGH, key=lambda n: -SP[(n, "imported_case", 3)]) + ["ANY_NEIGHBOUR"]:
    print(f"  {nb:<27} imported " + "/".join(f"{SP[(nb,'imported_case',i)]:.4f}" for i in range(4))
          + "   local " + "/".join(f"{SP[(nb,'local_transmission',i)]:.4f}" for i in range(4)))

# ---------------------------------------------------------------- 3.4 underreporting
print("\n" + "=" * 90)
print("3.4 UNDERREPORTING")
print("=" * 90)
h, rows = load("underreporting")
chk(len(rows) == 12, f"underreporting: expected 12 rows, got {len(rows)}")
chk("horizon" not in h and "days_from_anchor" not in h, "underreporting: unexpected horizon column")
idx = {k: i for i, k in enumerate(h)}
UR = {}
for r in rows:
    chk(r[idx["forecast_date"]] == FD and r[idx["anchor_date"]] == AD, "ur: bad shared frame")
    v = [float(r[idx[k]]) for k in ("median", "lo50", "hi50", "lo90", "hi90")]
    chk(v[3] <= v[1] <= v[0] <= v[2] <= v[4], f"ur: interval order {r}")
    dp = 2 if r[idx["quantity"]] == "underreporting_factor" else 3
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        chk(len(r[idx[k]].split(".")[1]) == dp, f"ur: wrong dp for {r[idx['quantity']]}: {r}")
    UR[(r[idx["country"]], r[idx["metric"]], r[idx["quantity"]])] = v
for c in ("DRC", "Uganda"):
    n = sum(1 for k in UR if k[0] == c)
    chk(n == 6, f"ur: {c} has {n} rows, expected 6")
    for m in ("cases", "deaths"):
        rr = UR[(c, m, "reporting_rate")]
        ur = UR[(c, m, "underreporting_rate")]
        uf = UR[(c, m, "underreporting_factor")]
        chk(0.0 < rr[0] <= 1.0 and rr[4] < 1.0, f"ur: {c}/{m} reporting_rate out of (0,1]")
        # coherent transforms through the SAME quantiles (reversed for the decreasing maps)
        pairs = [(0, 0), (1, 2), (2, 1), (3, 4), (4, 3)]
        for a, b in pairs:
            chk(abs(ur[a] - (1 - rr[b])) < 2e-3,
                f"ur: {c}/{m} underreporting_rate[{a}] {ur[a]} != 1-{rr[b]}")
            chk(abs(uf[a] - (1 / rr[b])) < 1.1e-2,
                f"ur: {c}/{m} underreporting_factor[{a}] {uf[a]} != 1/{rr[b]}")
for m in ("cases", "deaths"):
    chk(UR[("Uganda", m, "underreporting_rate")][0] <= UR[("DRC", m, "underreporting_rate")][0],
        f"ur: Uganda underreporting > DRC for {m}")
for (c, m, qy), v in UR.items():
    print(f"  {c:<7} {m:<7} {qy:<22} {v[0]} [{v[1]}, {v[2]}] ({v[3]}, {v[4]})  "
          f"90% width {v[4]-v[3]:.3f}")

# ---------------------------------------------------------------- 3.5 late reporting
print("\n" + "=" * 90)
print("3.5 LATE REPORTING")
print("=" * 90)
h, rows = load("future_underreporting")
chk(len(rows) == 36, f"late: expected 36 rows, got {len(rows)}")
idx = {k: i for i, k in enumerate(h)}
LR = {}
for r in rows:
    chk(r[idx["forecast_date"]] == FD and r[idx["anchor_date"]] == AD, "late: bad shared frame")
    chk(r[idx["current_week_ending"]] == CWE, f"late: bad current_week_ending {r}")
    qy, hz = r[idx["quantity"]], r[idx["horizon"]]
    if qy == "unreported_this_week":
        chk(hz == "0" and r[idx["horizon_week_ending"]] == CWE, f"late: h0 keying {r}")
        k = 0
    else:
        k = HOR.index(hz)
        chk(r[idx["horizon_week_ending"]] == HD[k], f"late: horizon week ending {r}")
        k += 1
    v = [float(r[idx[x]]) for x in ("median", "lo50", "hi50", "lo90", "hi90")]
    chk(v[3] <= v[1] <= v[0] <= v[2] <= v[4], f"late: interval order {r}")
    chk(all(0.0 <= x <= 1.0 for x in v), f"late: fraction out of [0,1] {r}")
    for x in ("median", "lo50", "hi50", "lo90", "hi90"):
        chk(len(r[idx[x]].split(".")[1]) == 3, f"late: not 3 dp {r}")
    LR[(r[idx["country"]], r[idx["metric"]], qy, k)] = v
for c in ("DRC", "Uganda"):
    n = sum(1 for k in LR if k[0] == c)
    chk(n == 18, f"late: {c} has {n} rows, expected 18")
    for m in ("cases", "deaths"):
        u = LR[(c, m, "unreported_this_week", 0)][0]
        late = [LR[(c, m, "late_report_fraction", k)][0] for k in range(1, 5)]
        still = [LR[(c, m, "still_unreported_fraction", k)][0] for k in range(1, 5)]
        chk(abs(sum(late) + still[3] - u) < 1e-9,
            f"late: {c}/{m} sum(late)+still4 = {sum(late)+still[3]:.3f} != u {u}")
        run = u
        for k in range(4):
            run -= late[k]
            chk(abs(run - still[k]) < 1e-9,
                f"late: {c}/{m} still_+{k+1} {still[k]} != u - cumsum(late) {run:.3f}")
        chk(all(still[k] >= still[k + 1] - 1e-12 for k in range(3)),
            f"late: {c}/{m} still_unreported not non-increasing: {still}")
        print(f"  {c:<7} {m:<7} u={u:.3f}  late " + "/".join(f"{x:.3f}" for x in late)
              + "  still " + "/".join(f"{x:.3f}" for x in still))

# ---------------------------------------------------------------- §4 cross-deliverable
print("\n" + "=" * 90)
print("§4 CROSS-DELIVERABLE COHERENCE")
print("=" * 90)
print("  (a) late reporting <-> underreporting: still_+4 vs underreporting_rate")
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        s4 = LR[(c, m, "still_unreported_fraction", 4)][0]
        urr = UR[(c, m, "underreporting_rate")][0]
        chk(s4 >= urr - 1e-9, f"coherence: {c}/{m} still_+4 {s4} < underreporting_rate {urr}")
        chk(s4 <= urr * 1.35, f"coherence: {c}/{m} still_+4 {s4} >> underreporting_rate {urr}")
        print(f"    {c:<7} {m:<7} still_+4 {s4:.3f}  underreporting_rate {urr:.3f}  ratio {s4/urr:.3f}")

print("  (b) numbers <-> turning points")
wk = []
for i in range(4):
    wk.append(by[("DRC", "cases", "new", i)]["median"] * 7 / BLK[i])
L0 = 592.80
growth = (wk[3] / L0) ** (7 / 29) - 1
print(f"    weekly-equivalent path {L0:.0f} -> " + " -> ".join(f"{v:.0f}" for v in wk)
      + f"  ({growth*100:+.2f}%/week)")
for i in range(4):
    pl_pd = TP[("DRC", "cases", "plateau", i)] + TP[("DRC", "cases", "peak_decline", i)]
    ct_re = TP[("DRC", "cases", "continued_trend", i)] + TP[("DRC", "cases", "reacceleration", i)]
    chk(0.35 <= pl_pd <= 0.65, f"coherence: near-flat median but plateau+peak_decline={pl_pd} at +{i+1}")
    chk(0.35 <= ct_re <= 0.65, f"coherence: near-flat median but ct+reaccel={ct_re} at +{i+1}")
    print(f"    +{i+1}: plateau+peak_decline {pl_pd:.2f} | continued_trend+reaccel {ct_re:.2f}")

print("  (c) numbers <-> underreporting: CFR path vs the ascertainment gap")
rho_c = UR[("DRC", "cases", "reporting_rate")][0]
rho_d = UR[("DRC", "deaths", "reporting_rate")][0]
true_cfr = (inc_d / inc_c) * rho_c / rho_d
chk(0.30 <= true_cfr <= 0.50, f"coherence: corrected true CFR {true_cfr:.4f} outside BDBV 0.30-0.50")
print(f"    incremental reported D:C {inc_d/inc_c:.4f} x rho_c/rho_d {rho_c:.3f}/{rho_d:.3f} "
      f"= true CFR {true_cfr:.4f}")

print("  (d) spillover <-> the rest: ANY imported is a rare but interior event")
for i in range(4):
    p = SP[("ANY_NEIGHBOUR", "imported_case", i)]
    chk(0.0 < p < 0.5, f"coherence: ANY imported +{i+1} = {p} not a rare interior event")
print("    ANY imported " + "/".join(f"{SP[('ANY_NEIGHBOUR','imported_case',i)]:.4f}" for i in range(4))
      + "   ANY local " + "/".join(f"{SP[('ANY_NEIGHBOUR','local_transmission',i)]:.4f}" for i in range(4)))

print("  (e) Uganda coherence between numbers and turning points")
fc = json.load(open(ROOT / "scripts/_forecast_2026-09-15.json"))
p4_sim = fc["ug_p4"]
p4_tp = 1.0 - TP[("Uganda", "cases", "continued_trend", 3)]
chk(abs(p4_sim - p4_tp) <= 0.02,
    f"coherence: Uganda sim P(>=1 case in 4 wk) {p4_sim:.4f} vs 1-continued_trend(+4) {p4_tp:.2f}")
print(f"    sim 4-week P(>=1 new confirmed Uganda case) {p4_sim:.4f} "
      f"vs 1 - continued_trend(+4) {p4_tp:.2f}")

print("  (f) shared frame identical across all five CSVs")
frames = {}
for kind in ("numbers", "turning_points", "spread", "underreporting", "future_underreporting"):
    hh, rr = load(kind)
    ii = {k: j for j, k in enumerate(hh)}
    for r in rr:
        frames.setdefault("forecast_date", set()).add(r[ii["forecast_date"]])
        frames.setdefault("anchor_date", set()).add(r[ii["anchor_date"]])
        if "days_from_anchor" in ii:
            frames.setdefault("map", set()).add((r[ii["horizon"]], r[ii["days_from_anchor"]],
                                                 r[ii["horizon_date"]]))
chk(frames["forecast_date"] == {FD}, f"frame: forecast_date set {frames['forecast_date']}")
chk(frames["anchor_date"] == {AD}, f"frame: anchor_date set {frames['anchor_date']}")
chk(frames["map"] == set(zip(HOR, DFA, HD)), f"frame: horizon map {sorted(frames['map'])}")
print(f"    forecast_date {frames['forecast_date']}, anchor_date {frames['anchor_date']}")
print(f"    (horizon, days_from_anchor, horizon_date) = {sorted(frames['map'])}")

# ---------------------------------------------------------------- summary
print("\n" + "=" * 90)
print(f"RESULT: {OK[0]} checks passed, {len(WARN)} warnings, {len(FAIL)} failures")
print("=" * 90)
for f in FAIL:
    print("  FAIL:", f)
for w in WARN:
    print("  WARN:", w)
raise SystemExit(1 if FAIL else 0)
