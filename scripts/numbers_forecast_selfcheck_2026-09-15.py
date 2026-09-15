#!/usr/bin/env python3
"""INDEPENDENT validator for forecasts/numbers/2026-09-15_full.csv.

Re-derives both anchors from data/processed/ by its own rules and checks every
structural constraint against the emitted CSV alone (it does not import the
forecast script or the simulation).
"""
import csv, os, sys, math, datetime as dt
ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
D = lambda s: dt.date.fromisoformat(s)
FD, CSVP = "2026-09-15", os.path.join(ROOT, "forecasts/numbers/2026-09-15_full.csv")
fails, notes = [], []
def ck(cond, msg):
    (notes if cond else fails).append(("PASS " if cond else "FAIL ") + msg)

# ---- anchors, re-derived independently -------------------------------------
drc = [r for r in csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")))
       if (r.get("national_cumulative_confirmed_cases") or "").strip()]
drc.sort(key=lambda r: r["date"])
aD, aC = drc[-1]["date"], int(drc[-1]["national_cumulative_confirmed_cases"])
aDth = int(drc[-1]["national_cumulative_confirmed_deaths"])
ug = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_cases.csv"))))
aUG, aUC = ug[-1]["date"], int(ug[-1]["cumulative_confirmed_cases"])
aUD = int(list(csv.DictReader(open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_numerical_values.csv"))))[-1]["cumulative_deaths"])
print(f"re-derived anchors: DRC {aD} {aC}/{aDth}   Uganda {aUG} {aUC}/{aUD}")

# ---- monotonicity of the source ledgers (data integrity) -------------------
for col in ("national_cumulative_confirmed_cases", "national_cumulative_confirmed_deaths"):
    vals = [int(r[col]) for r in drc if (r.get(col) or "").strip()]
    ck(all(b >= a for a, b in zip(vals, vals[1:])), f"source ledger {col} non-decreasing")

# ---- CSV structure ---------------------------------------------------------
rows = list(csv.DictReader(open(CSVP)))
HDR = ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
       "horizon","horizon_date","median","lo50","hi50","lo90","hi90"]
ck(list(csv.reader(open(CSVP)))[0] == HDR, "header matches the required schema exactly")
ref = list(csv.reader(open(os.path.join(ROOT, "forecasts/numbers/2026-09-08_full.csv"))))[0]
ck(ref == HDR, "header identical to the 2026-09-08 file")
ck(len(rows) == 32, f"32 rows (got {len(rows)})")
for c in ("DRC", "Uganda"):
    ck(sum(1 for r in rows if r["country"] == c) == 16, f"{c}: 16 rows")
ck(all(r["forecast_date"] == FD for r in rows), "forecast_date = 2026-09-15 on every row")
ck(set(r["metric"] for r in rows) == {"cases", "deaths"}, "metric in {cases,deaths}")
ck(set(r["type"] for r in rows) == {"new", "cumulative"}, "type in {new,cumulative}")
ck(set(r["horizon"] for r in rows) == {"+1", "+2", "+3", "+4"}, "horizon in {+1..+4}")
seen = set((r["country"], r["metric"], r["type"], r["horizon"]) for r in rows)
ck(len(seen) == 32, "one row per country x metric x type x horizon")

# ---- horizon dates: the next four Sunday week-endings on/after forecast_date
exp = []
d = D(FD)
while d.weekday() != 6: d += dt.timedelta(days=1)
for _ in range(4): exp.append(d); d += dt.timedelta(days=7)
ck([str(x) for x in exp] == ["2026-09-20","2026-09-27","2026-10-04","2026-10-11"],
   f"horizon dates are the next four Sundays: {[str(x) for x in exp]}")
for r in rows:
    ck(D(r["horizon_date"]) == exp[int(r["horizon"][1]) - 1], f"horizon_date for {r['horizon']}")
    a = aD if r["country"] == "DRC" else aUG
    ck(r["anchor_date"] == a, f"{r['country']} anchor_date = {a}")
    ck(int(r["days_from_anchor"]) == (D(r["horizon_date"]) - D(a)).days,
       f"{r['country']} {r['horizon']} days_from_anchor")

# ---- ordering, non-negativity, integers ------------------------------------
for r in rows:
    v = [r["lo90"], r["lo50"], r["median"], r["hi50"], r["hi90"]]
    ck(all(x.lstrip("-").isdigit() for x in v), f"integers {r['country']}/{r['metric']}/{r['type']}/{r['horizon']}")
    n = [int(x) for x in v]
    ck(all(x >= 0 for x in n), f">=0 {r['country']}/{r['metric']}/{r['type']}/{r['horizon']}")
    ck(n[0] <= n[1] <= n[2] <= n[3] <= n[4],
       f"lo90<=lo50<=median<=hi50<=hi90 {r['country']}/{r['metric']}/{r['type']}/{r['horizon']}: {n}")

# ---- intervals widen with horizon (non-strict for the integer Uganda rows) --
def get(c, m, t, h): return next(r for r in rows if (r["country"],r["metric"],r["type"],r["horizon"])==(c,m,t,h))
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        for t in ("new", "cumulative"):
            w50 = [int(get(c,m,t,f"+{i}")["hi50"]) - int(get(c,m,t,f"+{i}")["lo50"]) for i in (1,2,3,4)]
            w90 = [int(get(c,m,t,f"+{i}")["hi90"]) - int(get(c,m,t,f"+{i}")["lo90"]) for i in (1,2,3,4)]
            ck(all(b >= a for a,b in zip(w50, w50[1:])), f"{c}/{m}/{t} 50% width non-decreasing {w50}")
            ck(all(b >= a for a,b in zip(w90, w90[1:])), f"{c}/{m}/{t} 90% width non-decreasing {w90}")
ck(all(int(get("DRC",m,t,f"+{i+1}")["hi90"]) - int(get("DRC",m,t,f"+{i+1}")["lo90"]) >
       int(get("DRC",m,t,f"+{i}")["hi90"]) - int(get("DRC",m,t,f"+{i}")["lo90"])
       for m in ("cases","deaths") for t in ("new","cumulative") for i in (1,2,3)),
   "DRC 90% widths strictly increase with horizon")

# ---- cumulative >= anchor and = anchor + running sum of new ----------------
for c, ac, ad in (("DRC", aC, aDth), ("Uganda", aUC, aUD)):
    for m, anc in (("cases", ac), ("deaths", ad)):
        run = anc
        for i in (1,2,3,4):
            run += int(get(c,m,"new",f"+{i}")["median"])
            cum = int(get(c,m,"cumulative",f"+{i}")["median"])
            ck(cum == run, f"{c}/{m} cumulative median +{i} = anchor + sum(new): {cum} vs {run}")
            for k in ("median","lo50","hi50","lo90","hi90"):
                ck(int(get(c,m,"cumulative",f"+{i}")[k]) >= anc, f"{c}/{m} cumulative {k} +{i} >= anchor {anc}")

# ---- implied CFR band ------------------------------------------------------
print("\nimplied cumulative CFR (median path) and marginal weekly D/C:")
for c, ac, ad in (("DRC", aC, aDth), ("Uganda", aUC, aUD)):
    print(f"  {c}: anchor {ad}/{ac} = {ad/ac:.4f}")
    for i in (1,2,3,4):
        cc = int(get(c,"cases","cumulative",f"+{i}")["median"]); dd = int(get(c,"deaths","cumulative",f"+{i}")["median"])
        nc = int(get(c,"cases","new",f"+{i}")["median"]); nd = int(get(c,"deaths","new",f"+{i}")["median"])
        cfr = dd/cc if cc else 0
        print(f"    +{i}: cum CFR {cfr:.4f}   weekly D/C {nd/nc if nc else float('nan'):.4f}"
              if nc else f"    +{i}: cum CFR {cfr:.4f}   weekly D/C n/a (0 new)")
        if c == "DRC":
            ck(0.42 <= cfr <= 0.52, f"DRC cumulative CFR +{i} in [0.42,0.52]: {cfr:.4f}")
            ck(0.35 <= nd/nc <= 0.60, f"DRC weekly D/C +{i} in [0.35,0.60]: {nd/nc:.4f}")
    # 5th/95th CFR corners must also stay sane for DRC
    if c == "DRC":
        for i in (1,2,3,4):
            lo = int(get(c,"deaths","cumulative",f"+{i}")["lo90"]) / int(get(c,"cases","cumulative",f"+{i}")["hi90"])
            hi = int(get(c,"deaths","cumulative",f"+{i}")["hi90"]) / int(get(c,"cases","cumulative",f"+{i}")["lo90"])
            ck(0.33 <= lo and hi <= 0.62, f"DRC CFR corner bracket +{i}: [{lo:.3f},{hi:.3f}] inside [0.33,0.62]")

# ---- R sanity check from the median case path ------------------------------
GT_MEAN, GT_SD = 15.3, 9.3                      # M2: WHO Ebola Response Team, NEJM 2014
a_, b_ = (GT_MEAN/GT_SD)**2, GT_SD**2/GT_MEAN
print("\nR implied by the median weekly-new case path (gamma GT 15.3+/-9.3):")
prev = aC - int(next(r for r in drc if r["date"]=="2026-09-05")["national_cumulative_confirmed_cases"])
seq = [prev] + [int(get("DRC","cases","new",f"+{i}")["median"]) * (7/8 if i==1 else 1) for i in (1,2,3,4)]
for i in range(1, len(seq)):
    rr = math.log(seq[i]/seq[i-1]) / 7.0
    Rv = (1 + rr*b_)**a_
    print(f"    +{i}: weekly {seq[i-1]:.0f} -> {seq[i]:.0f}  r={rr:+.5f}/day  R={Rv:.3f}")
    ck(0.75 <= Rv <= 1.15, f"implied R at +{i} in [0.75,1.15]: {Rv:.3f}")

print("\n" + "="*70)
for n in notes: print(n)
print("="*70)
if fails:
    print("\n".join(fails)); print(f"\n{len(fails)} CHECK(S) FAILED"); sys.exit(1)
print(f"ALL {len(notes)} CHECKS PASSED")
