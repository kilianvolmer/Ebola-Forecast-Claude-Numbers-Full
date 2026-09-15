#!/usr/bin/env python3
"""
Emit forecasts/turning_points/2026-09-15_full.csv and run every coherence check.

Probabilities start from the forward regime simulation in
scripts/turning_point_analysis_2026-09-15.py (evidence blob
scripts/_turning_point_evidence_2026-09-15.json) and the evidence-weighted
variants in scripts/turning_point_confounders_2026-09-15.py, then apply the
documented judgement adjustments recorded in
reasoning/2026-09-15_turning-point-forecast-full.md sections 3.8 / 4.3.

Schema, column names and row order match forecasts/turning_points/2026-09-08_full.csv.
"""
import csv, json, os, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
FD = "2026-09-15"
OUT = os.path.join(ROOT, "forecasts", "turning_points", f"{FD}_full.csv")
EV = json.load(open(os.path.join(ROOT, "scripts", "_turning_point_evidence_2026-09-15.json")))

HORIZONS = [(f"+{i+1}", h["date"]) for i, h in enumerate(EV["horizons"])]
DRC_ANCHOR = EV["drc"]["anchor"]          # 2026-09-12 (cases and deaths both present)
UGA_ANCHOR = EV["uganda"]["anchor"]       # 2026-07-28
DFA_DRC = [h["days_from_anchor_drc"] for h in EV["horizons"]]      # 8,15,22,29
DFA_UGA = [h["days_from_anchor_uga"] for h in EV["horizons"]]      # 54,61,68,75

EVENTS = ["continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"]

# ---------------------------------------------------------------- final numbers
# order per horizon: plateau, peak_decline, reacceleration  (any = their sum)
P = {
    ("DRC", "cases"): {
        "+1": dict(plateau=0.11, peak_decline=0.17, reacceleration=0.26),
        "+2": dict(plateau=0.17, peak_decline=0.21, reacceleration=0.29),
        "+3": dict(plateau=0.21, peak_decline=0.24, reacceleration=0.30),
        "+4": dict(plateau=0.26, peak_decline=0.25, reacceleration=0.29),
    },
    ("DRC", "deaths"): {
        "+1": dict(plateau=0.11, peak_decline=0.18, reacceleration=0.21),
        "+2": dict(plateau=0.16, peak_decline=0.21, reacceleration=0.26),
        "+3": dict(plateau=0.19, peak_decline=0.23, reacceleration=0.28),
        "+4": dict(plateau=0.22, peak_decline=0.25, reacceleration=0.28),
    },
    ("Uganda", "cases"): {
        "+1": dict(plateau=0.02, peak_decline=0.01, reacceleration=0.04),
        "+2": dict(plateau=0.03, peak_decline=0.01, reacceleration=0.06),
        "+3": dict(plateau=0.03, peak_decline=0.02, reacceleration=0.08),
        "+4": dict(plateau=0.04, peak_decline=0.02, reacceleration=0.10),
    },
    ("Uganda", "deaths"): {
        "+1": dict(plateau=0.01, peak_decline=0.01, reacceleration=0.01),
        "+2": dict(plateau=0.01, peak_decline=0.01, reacceleration=0.02),
        "+3": dict(plateau=0.01, peak_decline=0.01, reacceleration=0.03),
        "+4": dict(plateau=0.02, peak_decline=0.01, reacceleration=0.04),
    },
}

rows = []
for country, anchor, dfa in (("DRC", DRC_ANCHOR, DFA_DRC), ("Uganda", UGA_ANCHOR, DFA_UGA)):
    for metric in ("cases", "deaths"):
        for i, (hz, hd) in enumerate(HORIZONS):
            c = P[(country, metric)][hz]
            anyc = round(c["plateau"] + c["peak_decline"] + c["reacceleration"], 10)
            vals = dict(continued_trend=round(1.0 - anyc, 10),
                        any_substantial_change=anyc, **c)
            for ev in EVENTS:
                rows.append([FD, anchor, dfa[i], country, metric, ev, hz, hd,
                             f"{vals[ev]:.2f}"])

os.makedirs(os.path.dirname(OUT), exist_ok=True)
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "event", "horizon", "horizon_date", "probability"]
with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(HEADER)
    w.writerows(rows)
print("wrote", OUT, f"({len(rows)} data rows)")

# ---------------------------------------------------------------- self-checks
ok = True
def chk(cond, msg):
    global ok
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    ok = ok and cond

print("\nself-checks")
with open(OUT) as f:
    rd = list(csv.reader(f))
chk(rd[0] == HEADER, f"header matches 2026-09-08 schema exactly: {','.join(rd[0])}")
prior = os.path.join(ROOT, "forecasts", "turning_points", "2026-09-08_full.csv")
with open(prior) as f:
    prows = list(csv.reader(f))
chk(prows[0] == HEADER, "header identical to the 2026-09-08 file's header")

data = rd[1:]
chk(len(data) == 80, f"row count 80 (2 countries x 2 metrics x 5 events x 4 horizons): {len(data)}")
for country in ("DRC", "Uganda"):
    n = sum(1 for r in data if r[3] == country)
    chk(n == 40, f"{country}: 40 rows ({n})")

# row ORDER identical to the prior file on (country, metric, event, horizon)
key = lambda r: (r[3], r[4], r[5], r[6])
chk([key(r) for r in data] == [key(r) for r in prows[1:]],
    "(country, metric, event, horizon) row order identical to the 2026-09-08 file")

idx = {}
for r in data:
    idx[(r[3], r[4], r[5], r[6])] = float(r[8])

for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for hz, _ in HORIZONS:
            ct = idx[(country, metric, "continued_trend", hz)]
            an = idx[(country, metric, "any_substantial_change", hz)]
            pl = idx[(country, metric, "plateau", hz)]
            pd_ = idx[(country, metric, "peak_decline", hz)]
            re_ = idx[(country, metric, "reacceleration", hz)]
            chk(abs(ct + an - 1.0) <= 0.01,
                f"{country}/{metric}/{hz}: continued_trend+any = {ct+an:.2f}")
            chk(abs(an - (pl + pd_ + re_)) <= 0.01,
                f"{country}/{metric}/{hz}: any = plateau+peak_decline+reacceleration "
                f"({an:.2f} vs {pl+pd_+re_:.2f})")
            chk(all(0.0 <= v <= 1.0 for v in (ct, an, pl, pd_, re_)),
                f"{country}/{metric}/{hz}: all probabilities in [0,1]")
            chk(all(0.0 < v < 1.0 for v in (ct, an, pl, pd_, re_)),
                f"{country}/{metric}/{hz}: no 0.00 or 1.00 assigned")

for country in ("DRC", "Uganda"):
    for hz, _ in HORIZONS:
        dc = idx[(country, "deaths", "any_substantial_change", hz)]
        cc = idx[(country, "cases", "any_substantial_change", hz)]
        chk(dc <= cc + 1e-9, f"{country}/{hz}: deaths any ({dc:.2f}) <= cases any ({cc:.2f}) "
                             "(case-to-death lag)")

print("\nmonotonicity audit (endpoint comparisons; monotonicity NOT imposed)")
nonmono = 0
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for ev in EVENTS:
            seq = [idx[(country, metric, ev, hz)] for hz, _ in HORIZONS]
            up = all(b >= a for a, b in zip(seq, seq[1:]))
            dn = all(b <= a for a, b in zip(seq, seq[1:]))
            tag = "monotone" if (up or dn) else "NON-MONOTONE"
            if not (up or dn):
                nonmono += 1
            print(f"  {country:6s} {metric:6s} {ev:24s} {seq}  {tag}")
print(f"  -> {nonmono} of 20 event series are non-monotone across +1..+4")

print("\nanchors and horizons")
print(f"  DRC    anchor {DRC_ANCHOR}: cases={EV['drc']['cases']}, deaths={EV['drc']['deaths']}; "
      f"days_from_anchor {DFA_DRC}")
print(f"  Uganda anchor {UGA_ANCHOR}: cases={EV['uganda']['cases']}, deaths={EV['uganda']['deaths']}; "
      f"days_from_anchor {DFA_UGA}")
for h in EV["horizons"]:
    print(f"  {h['h']} {h['date']} ({h['weekday']})")
chk(all(h["weekday"] == "Sunday" for h in EV["horizons"]), "all horizon dates are Sundays")
chk(all(dt.date.fromisoformat(h["date"]) >= dt.date.fromisoformat(FD) for h in EV["horizons"]),
    "all horizon dates on/after forecast_date")
chk(dt.date.fromisoformat(EV["horizons"][0]["date"])
    - dt.date.fromisoformat(FD) < dt.timedelta(days=7),
    "+1 is the FIRST Sunday on/after forecast_date")

print("\nchange versus the 2026-09-08 filing (any_substantial_change)")
pidx = {}
for r in prows[1:]:
    pidx[(r[3], r[4], r[5], r[6])] = float(r[8])
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        cur = [idx[(country, metric, "any_substantial_change", hz)] for hz, _ in HORIZONS]
        pre = [pidx[(country, metric, "any_substantial_change", hz)] for hz, _ in HORIZONS]
        print(f"  {country:6s} {metric:6s} prior {pre} -> now {cur}")

print("\nOVERALL:", "PASS" if ok else "FAIL")
