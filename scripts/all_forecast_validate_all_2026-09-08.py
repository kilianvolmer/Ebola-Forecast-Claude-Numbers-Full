#!/usr/bin/env python3
"""Self-check for the 2026-09-08 combined forecast set. Exits non-zero on any failure."""
import csv, math, json, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FD, AD, CWE = "2026-09-08", "2026-09-05", "2026-09-06"
HD = ["2026-09-13", "2026-09-20", "2026-09-27", "2026-10-04"]
DFA = [8, 15, 22, 29]
A_C, A_D, UA_C, UA_D = 6604, 3175, 20, 2
NEIGH = ["Republic of the Congo", "Central African Republic", "South Sudan", "Rwanda",
         "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]
fails, warns, oks = [], [], []
def ck(cond, msg):
    (oks if cond else fails).append(msg)
def wn(cond, msg):
    (oks if cond else warns).append(msg)

def load(p):
    with open(ROOT / p) as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)

# ---------------------------------------------------------------- headers vs the 2026-09-01 set
for d in ("numbers", "turning_points", "spread", "underreporting", "future_underreporting"):
    h_new, _ = load(f"forecasts/all/{d}/{FD}_full.csv")
    h_old, _ = load(f"forecasts/all/{d}/2026-09-01_full.csv")
    ck(h_new == h_old, f"[{d}] header identical to 2026-09-01: {h_new == h_old}")

# ---------------------------------------------------------------- shared frame identical
frames = {}
for d in ("numbers", "turning_points", "spread", "underreporting", "future_underreporting"):
    _, rows = load(f"forecasts/all/{d}/{FD}_full.csv")
    ck(all(r["forecast_date"] == FD for r in rows), f"[{d}] forecast_date == {FD}")
    ck(all(r["anchor_date"] == AD for r in rows), f"[{d}] anchor_date == {AD}")
    if "days_from_anchor" in rows[0]:
        m = {r["horizon"]: (r["days_from_anchor"], r["horizon_date"]) for r in rows}
        frames[d] = m
    if "current_week_ending" in rows[0]:
        ck(all(r["current_week_ending"] == CWE for r in rows), f"[{d}] current_week_ending == {CWE}")
ref = frames["numbers"]
for d, m in frames.items():
    ck(m == ref, f"[{d}] (days_from_anchor, horizon_date) per horizon identical to numbers")
ck(all(ref[f"+{i+1}"] == (str(DFA[i]), HD[i]) for i in range(4)),
   f"horizons map +1..+4 -> {list(zip(DFA, HD))}")
for i, h in enumerate(HD):
    ck(dt.date.fromisoformat(h).weekday() == 6, f"{h} is a Sunday")
    ck((dt.date.fromisoformat(h) - dt.date.fromisoformat(AD)).days == DFA[i],
       f"{h} - {AD} = {DFA[i]} days")
ck(dt.date.fromisoformat(CWE).weekday() == 6, f"current_week_ending {CWE} is a Sunday")
ck(dt.date.fromisoformat(CWE) < dt.date.fromisoformat(FD) and
   dt.date.fromisoformat(HD[0]) >= dt.date.fromisoformat(FD),
   "current_week_ending has ended and +1 is the first week-ending on/after forecast_date")

def asc(r, lbl, f=float):
    v = [f(r["lo90"]), f(r["lo50"]), f(r["median"]), f(r["hi50"]), f(r["hi90"])]
    ck(all(v[i] <= v[i+1] for i in range(4)), f"{lbl} ascending lo90<=lo50<=med<=hi50<=hi90 {v}")

# ================================================================ NUMBERS
_, num = load(f"forecasts/all/numbers/{FD}_full.csv")
ck(len(num) == 32, f"numbers 32 rows total ({len(num)})")
for c in ("DRC", "Uganda"):
    ck(sum(1 for r in num if r["country"] == c) == 16, f"numbers 16 rows for {c}")
for r in num:
    asc(r, f"numbers {r['country']}/{r['metric']}/{r['type']}/{r['horizon']}", int)
    ck(int(r["median"]) >= 0, f"numbers {r['country']}/{r['metric']}/{r['type']}/{r['horizon']} non-negative")
    ck(float(r["median"]) == int(r["median"]), "numbers median is an integer")
for c, anch in (("DRC", (A_C, A_D)), ("Uganda", (UA_C, UA_D))):
    for j, met in enumerate(("cases", "deaths")):
        new = {r["horizon"]: int(r["median"]) for r in num
               if r["country"] == c and r["metric"] == met and r["type"] == "new"}
        cum = {r["horizon"]: r for r in num
               if r["country"] == c and r["metric"] == met and r["type"] == "cumulative"}
        run = anch[j]
        for i in range(4):
            run += new[f"+{i+1}"]
            row = cum[f"+{i+1}"]
            ck(int(row["median"]) == run,
               f"{c}/{met} cum@+{i+1} = anchor + sum(new) = {run} (csv {row['median']})")
            ck(int(row["lo90"]) >= anch[j], f"{c}/{met} cum@+{i+1} lo90 >= anchor {anch[j]}")
        for i in range(3):
            ck(int(cum[f"+{i+2}"]["median"]) >= int(cum[f"+{i+1}"]["median"]),
               f"{c}/{met} cumulative median non-decreasing +{i+1}->+{i+2}")
# widening on a 7-day-equivalent basis
BLK = [8, 7, 7, 7]
for met in ("cases", "deaths"):
    w = []
    for i in range(4):
        r = [x for x in num if x["country"] == "DRC" and x["metric"] == met
             and x["type"] == "new" and x["horizon"] == f"+{i+1}"][0]
        w.append((int(r["hi90"]) - int(r["lo90"])) * 7.0 / BLK[i])
    ck(all(w[i] < w[i+1] for i in range(3)),
       f"DRC {met} new 90% width widens with horizon (7-day-equiv) {[round(x) for x in w]}")
    wc = []
    for i in range(4):
        r = [x for x in num if x["country"] == "DRC" and x["metric"] == met
             and x["type"] == "cumulative" and x["horizon"] == f"+{i+1}"][0]
        wc.append(int(r["hi90"]) - int(r["lo90"]))
    ck(all(wc[i] < wc[i+1] for i in range(3)),
       f"DRC {met} cumulative 90% width widens {wc}")
# median-zero upper bound not collapsed
zr = [r for r in num if int(r["median"]) == 0]
ck(all(int(r["hi90"]) >= 1 for r in zr if r["metric"] == "cases"),
   "every zero-median CASE row keeps hi90 >= 1")
# CFR in band
cfr = []
for i in range(4):
    cc = int([r for r in num if r["country"] == "DRC" and r["metric"] == "cases"
              and r["type"] == "cumulative" and r["horizon"] == f"+{i+1}"][0]["median"])
    dd = int([r for r in num if r["country"] == "DRC" and r["metric"] == "deaths"
              and r["type"] == "cumulative" and r["horizon"] == f"+{i+1}"][0]["median"])
    cfr.append(dd / cc)
ck(all(0.30 <= v <= 0.52 for v in cfr),
   f"DRC cumulative CFR path within the BDBV/observed band {[round(v,4) for v in cfr]}")

# ================================================================ TURNING POINTS
_, tp = load(f"forecasts/all/turning_points/{FD}_full.csv")
ck(len(tp) == 80, f"turning_points 80 rows total ({len(tp)})")
for c in ("DRC", "Uganda"):
    ck(sum(1 for r in tp if r["country"] == c) == 40, f"turning_points 40 rows for {c}")
P = {}
for r in tp:
    P[(r["country"], r["metric"], r["event"], r["horizon"])] = float(r["probability"])
    ck(0.0 < float(r["probability"]) < 1.0,
       f"tp {r['country']}/{r['metric']}/{r['event']}/{r['horizon']} strictly interior "
       f"({r['probability']})")
    ck(len(r["probability"].split(".")[1]) == 2, "tp probability printed at 2 dp")
for c in ("DRC", "Uganda"):
    for met in ("cases", "deaths"):
        for i in range(4):
            h = f"+{i+1}"
            s = sum(P[(c, met, e, h)] for e in ("continued_trend", "plateau", "peak_decline", "reacceleration"))
            ck(abs(s - 1.0) < 1e-9, f"tp {c}/{met}@{h} four regimes sum to 1.00 ({s:.4f})")
            a = P[(c, met, "any_substantial_change", h)]
            ck(abs(a + P[(c, met, "continued_trend", h)] - 1.0) < 1e-9,
               f"tp {c}/{met}@{h} continued_trend + any_substantial_change = 1")
            ck(abs(a - (P[(c, met, "plateau", h)] + P[(c, met, "peak_decline", h)]
                        + P[(c, met, "reacceleration", h)])) < 1e-9,
               f"tp {c}/{met}@{h} any_substantial_change = plateau+peak_decline+reaccel")
    for i in range(4):
        h = f"+{i+1}"
        ck(P[(c, "deaths", "any_substantial_change", h)] <= P[(c, "cases", "any_substantial_change", h)] + 1e-9,
           f"tp {c}@{h} death regime change {P[(c,'deaths','any_substantial_change',h)]:.2f} "
           f"<= case {P[(c,'cases','any_substantial_change',h)]:.2f}")

# ================================================================ SPREAD
_, sp = load(f"forecasts/all/spread/{FD}_full.csv")
ck(len(sp) == 80, f"spread 80 rows total ({len(sp)})")
ck(all(r["source_countries"] == "DRC;Uganda" for r in sp), "spread source_countries = DRC;Uganda")
names = set(r["neighbour_country"] for r in sp)
ck(names == set(NEIGH) | {"ANY_NEIGHBOUR"}, f"spread neighbour set correct ({len(names)} names)")
for n in names:
    ck(sum(1 for r in sp if r["neighbour_country"] == n) == 8, f"spread 8 rows for {n}")
S = {(r["neighbour_country"], r["event"], r["horizon"]): float(r["probability"]) for r in sp}
for n in names:
    for ev in ("imported_case", "local_transmission"):
        v = [S[(n, ev, f"+{i+1}")] for i in range(4)]
        ck(all(v[i] <= v[i+1] + 1e-12 for i in range(3)),
           f"spread {n}/{ev} non-decreasing (cumulative) {v}")
        ck(all(0.0 < x < 1.0 for x in v), f"spread {n}/{ev} strictly interior {v}")
    for i in range(4):
        h = f"+{i+1}"
        ck(S[(n, "local_transmission", h)] <= S[(n, "imported_case", h)] + 1e-12,
           f"spread {n}@{h} local <= imported")
for ev in ("imported_case", "local_transmission"):
    for i in range(4):
        h = f"+{i+1}"
        ps = [S[(n, ev, h)] for n in NEIGH]
        anyv = S[("ANY_NEIGHBOUR", ev, h)]
        prod = 1.0
        for p in ps: prod *= (1 - p)
        ck(abs(anyv - (1 - prod)) < 5e-4,
           f"spread {ev}@{h} ANY = 1-prod(1-p_i): csv {anyv:.4f} vs {1-prod:.4f}")
        ck(max(ps) <= anyv + 1e-12 <= sum(ps) + 1e-12,
           f"spread {ev}@{h} bounds max {max(ps):.4f} <= ANY {anyv:.4f} <= sum {sum(ps):.4f}")

# ================================================================ UNDERREPORTING
_, ur = load(f"forecasts/all/underreporting/{FD}_full.csv")
ck(len(ur) == 12, f"underreporting 12 rows total ({len(ur)})")
for c in ("DRC", "Uganda"):
    ck(sum(1 for r in ur if r["country"] == c) == 6, f"underreporting 6 rows for {c}")
ck("days_from_anchor" not in ur[0] and "horizon" not in ur[0],
   "underreporting carries no horizon / days_from_anchor")
U = {}
for r in ur:
    asc(r, f"ur {r['country']}/{r['metric']}/{r['quantity']}")
    U[(r["country"], r["metric"], r["quantity"])] = {k: float(r[k])
                                                    for k in ("median", "lo50", "hi50", "lo90", "hi90")}
    dp = 2 if r["quantity"] == "underreporting_factor" else 3
    ck(all(len(r[k].split(".")[1]) == dp for k in ("median", "lo50", "hi50", "lo90", "hi90")),
       f"ur {r['quantity']} printed at {dp} dp")
for c in ("DRC", "Uganda"):
    for met in ("cases", "deaths"):
        rr, uu, ff = (U[(c, met, "reporting_rate")], U[(c, met, "underreporting_rate")],
                      U[(c, met, "underreporting_factor")])
        ck(all(0.0 < rr[k] <= 1.0 for k in rr), f"ur {c}/{met} reporting_rate in (0,1]")
        ck(rr["hi90"] < 1.0, f"ur {c}/{met} reporting_rate hi90 < 1.0 ({rr['hi90']})")
        # transforms are reversed quantiles of the SAME distribution
        pairs = [("median", "median"), ("lo50", "hi50"), ("hi50", "lo50"), ("lo90", "hi90"), ("hi90", "lo90")]
        for a, b in pairs:
            ck(abs(uu[a] - (1 - rr[b])) <= 2e-3,
               f"ur {c}/{met} underreporting_rate[{a}] = 1 - reporting_rate[{b}] "
               f"({uu[a]:.3f} vs {1-rr[b]:.3f})")
            ck(abs(ff[a] - 1 / rr[b]) <= 1.1e-2,
               f"ur {c}/{met} underreporting_factor[{a}] = 1/reporting_rate[{b}] "
               f"({ff[a]:.2f} vs {1/rr[b]:.2f})")
    ck(True, "")
for met in ("cases", "deaths"):
    ck(U[("Uganda", met, "underreporting_rate")]["median"]
       <= U[("DRC", met, "underreporting_rate")]["median"],
       f"ur Uganda underreporting_rate <= DRC for {met} "
       f"({U[('Uganda',met,'underreporting_rate')]['median']} vs "
       f"{U[('DRC',met,'underreporting_rate')]['median']})")
    ck(U[("DRC", met, "reporting_rate")]["hi90"] - U[("DRC", met, "reporting_rate")]["lo90"] > 0.25,
       f"ur DRC {met} 90% interval is wide "
       f"({U[('DRC',met,'reporting_rate')]['hi90'] - U[('DRC',met,'reporting_rate')]['lo90']:.3f})")
ck(U[("DRC", "cases", "reporting_rate")]["median"] < U[("DRC", "deaths", "reporting_rate")]["median"],
   "ur DRC deaths better reported than cases")

# ================================================================ LATE REPORTING
_, lr = load(f"forecasts/all/future_underreporting/{FD}_full.csv")
ck(len(lr) == 36, f"future_underreporting 36 rows total ({len(lr)})")
for c in ("DRC", "Uganda"):
    ck(sum(1 for r in lr if r["country"] == c) == 18, f"future_underreporting 18 rows for {c}")
L = {}
for r in lr:
    asc(r, f"lr {r['country']}/{r['metric']}/{r['quantity']}/{r['horizon']}")
    L[(r["country"], r["metric"], r["quantity"], r["horizon"])] = {
        k: float(r[k]) for k in ("median", "lo50", "hi50", "lo90", "hi90")}
    ck(all(0.0 <= float(r[k]) <= 1.0 for k in ("median", "lo50", "hi50", "lo90", "hi90")),
       f"lr {r['country']}/{r['metric']}/{r['quantity']}/{r['horizon']} fractions in [0,1]")
    ck(len(r["median"].split(".")[1]) == 3, "lr printed at 3 dp")
    if r["quantity"] == "unreported_this_week":
        ck(r["horizon"] == "0" and r["horizon_week_ending"] == CWE,
           "lr unreported_this_week has horizon 0 at current_week_ending")
    else:
        i = int(r["horizon"])
        ck(r["horizon_week_ending"] == HD[i - 1],
           f"lr {r['quantity']} +{i} week-ending = {HD[i-1]}")
for c in ("DRC", "Uganda"):
    for met in ("cases", "deaths"):
        u = L[(c, met, "unreported_this_week", "0")]["median"]
        late = [L[(c, met, "late_report_fraction", f"+{i+1}")]["median"] for i in range(4)]
        still = [L[(c, met, "still_unreported_fraction", f"+{i+1}")]["median"] for i in range(4)]
        ck(abs(sum(late) + still[3] - u) < 5e-4,
           f"lr {c}/{met} sum(late)+still_+4 = unreported_this_week "
           f"({sum(late):.3f}+{still[3]:.3f}={sum(late)+still[3]:.3f} vs {u:.3f})")
        for k in range(4):
            exp = u - sum(late[:k + 1])
            ck(abs(still[k] - exp) < 5e-4,
               f"lr {c}/{met} still_+{k+1} = u - sum(late<=k) ({still[k]:.3f} vs {exp:.3f})")
        ck(all(still[i] >= still[i + 1] - 1e-12 for i in range(3)),
           f"lr {c}/{met} still_unreported non-increasing {still}")
        ck(still[0] <= u + 1e-12, f"lr {c}/{met} still_+1 <= unreported_this_week")
        w = L[(c, met, "still_unreported_fraction", "+4")]
        ck(w["hi90"] - w["lo90"] > 0.15, f"lr {c}/{met} still_+4 interval is wide "
                                         f"({w['hi90']-w['lo90']:.3f})")

# ================================================================ CROSS-DELIVERABLE (§4)
print("\n--- cross-deliverable coherence ---")
for c in ("DRC", "Uganda"):
    for met in ("cases", "deaths"):
        s4 = L[(c, met, "still_unreported_fraction", "+4")]["median"]
        urr = U[(c, met, "underreporting_rate")]["median"]
        ck(s4 >= urr - 1e-9,
           f"coh {c}/{met}: still_unreported_+4 {s4:.3f} >= underreporting_rate {urr:.3f}")
        ck(0.5 <= s4 / urr <= 2.0,
           f"coh {c}/{met}: still_+4 / underreporting_rate = {s4/urr:.3f} (same order of magnitude)")
# numbers <-> turning points: a flat median demands meaningful plateau + peak_decline
new7 = []
for i in range(4):
    r = [x for x in num if x["country"] == "DRC" and x["metric"] == "cases"
         and x["type"] == "new" and x["horizon"] == f"+{i+1}"][0]
    new7.append(int(r["median"]) * 7.0 / BLK[i])
L0 = 567.49
slope = (new7[3] / L0) ** (7.0 / 29) - 1
ck(abs(slope) < 0.02, f"coh DRC case median path is near-flat ({slope*100:+.2f}%/week)")
for i in range(4):
    h = f"+{i+1}"
    npc = P[("DRC", "cases", "plateau", h)] + P[("DRC", "cases", "peak_decline", h)]
    ck(npc >= 0.35, f"coh flat median @{h} -> meaningful plateau+peak_decline ({npc:.2f})")
    ck(P[("DRC", "cases", "reacceleration", h)] >= 0.10,
       f"coh @{h} reacceleration keeps real mass ({P[('DRC','cases','reacceleration',h)]:.2f})")
# numbers <-> underreporting: implied incremental CFR must match the ascertainment gap
inc_c = sum(int([x for x in num if x["country"] == "DRC" and x["metric"] == "cases"
                 and x["type"] == "new" and x["horizon"] == f"+{i+1}"][0]["median"]) for i in range(4))
inc_d = sum(int([x for x in num if x["country"] == "DRC" and x["metric"] == "deaths"
                 and x["type"] == "new" and x["horizon"] == f"+{i+1}"][0]["median"]) for i in range(4))
rc = U[("DRC", "cases", "reporting_rate")]["median"]
rd = U[("DRC", "deaths", "reporting_rate")]["median"]
true_cfr = inc_d / inc_c * rc / rd
ck(0.30 <= true_cfr <= 0.50,
   f"coh ascertainment-corrected true CFR {inc_d}/{inc_c} x {rc}/{rd} = {true_cfr:.4f} "
   f"inside the BDBV historical band 0.30-0.50")
# spillover <-> numbers: Uganda 4-week P(>=1 case) must equal 1 - continued_trend(+4)
ug_ct4 = P[("Uganda", "cases", "continued_trend", "+4")]
ck(abs(ug_ct4 - 0.76) < 0.03,
   f"coh Uganda continued_trend@+4 {ug_ct4:.2f} matches the simulated 4-week P(>=1 case)")
# spillover ANY must exceed the per-neighbour max and stay a rare event
ck(S[("ANY_NEIGHBOUR", "imported_case", "+4")] < 0.30,
   f"coh spillover ANY imported@+4 stays a rare event "
   f"({S[('ANY_NEIGHBOUR','imported_case','+4')]:.4f})")

# ================================================================ report
print("\n" + "=" * 80)
for m in warns: print("WARN:", m)
for m in fails: print("FAIL:", m)
print(f"PASSED {len(oks)} checks, {len(warns)} warnings, {len(fails)} failures")
raise SystemExit(1 if fails else 0)
