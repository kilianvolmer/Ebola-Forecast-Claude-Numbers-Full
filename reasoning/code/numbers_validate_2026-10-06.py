#!/usr/bin/env python3
"""Independent self-check of forecasts/numbers/2026-10-06_full.csv.
Recomputes the anchor and the horizons from the series rather than trusting
the CSV, then checks every condition in the task specification."""
import csv, os, sys
from datetime import date, timedelta

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
CSVP = os.path.join(REPO, "forecasts/numbers/2026-10-06_full.csv")
SER = os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")
FD = date(2026, 10, 6)
CUTOFF = date(2026, 10, 6)
QN = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,"
          "horizon,horizon_date," + ",".join(QN))

ok = fail = 0
def chk(cond, msg):
    global ok, fail
    if cond: ok += 1
    else:
        fail += 1
        print("  FAIL:", msg)

def d(s):
    y, m, dd = s.split("-"); return date(int(y), int(m), int(dd))

# --- independent anchor / horizon derivation ------------------------------
cases, deaths = {}, {}
for r in csv.DictReader(open(SER)):
    if r["nom"].strip() != "DRC":
        continue
    t = d(r["date"])
    if t > CUTOFF:
        continue
    if r["national_cumulative_confirmed_cases"].strip():
        cases[t] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"].strip():
        deaths[t] = int(r["national_cumulative_confirmed_deaths"])
A = max(set(cases) | set(deaths))
AC = cases[max(t for t in cases if t <= A)]
AD = deaths[max(t for t in deaths if t <= A)]
SUN, t = [], FD + timedelta(days=1)
while len(SUN) < 4:
    if t.weekday() == 6:
        SUN.append(t); t += timedelta(days=7)
    else:
        t += timedelta(days=1)
print(f"independently derived: anchor {A}  cases {AC}  deaths {AD}")
print(f"independently derived horizons: {[str(s) for s in SUN]} "
      f"days {[(s-A).days for s in SUN]}")

# --- file ------------------------------------------------------------------
raw = open(CSVP).read().rstrip("\n").split("\n")
chk(raw[0] == HEADER, f"header mismatch:\n   got {raw[0]}\n   want {HEADER}")
rows = list(csv.DictReader(open(CSVP)))
chk(len(rows) == 16, f"expected 16 data rows, got {len(rows)}")

want = {(m, ty, f"+{i}") for m in ("cases", "deaths")
        for ty in ("new", "cumulative") for i in range(1, 5)}
got = {(r["metric"], r["type"], r["horizon"]) for r in rows}
chk(got == want, f"metric/type/horizon set mismatch: {want ^ got}")

tab = {}
for r in rows:
    chk(r["country"] == "DRC", f"country {r['country']}")
    chk(r["forecast_date"] == "2026-10-06", "forecast_date")
    chk(d(r["anchor_date"]) == A, f"anchor_date {r['anchor_date']} != {A}")
    i = int(r["horizon"][1:])
    chk(d(r["horizon_date"]) == SUN[i-1], f"horizon_date {r['horizon_date']}")
    chk(int(r["days_from_anchor"]) == (SUN[i-1]-A).days,
        f"days_from_anchor {r['days_from_anchor']}")
    v = []
    for n in QN:
        s = r[n]
        chk(s.lstrip("-").isdigit(), f"{n}={s} not an integer")
        v.append(int(s))
    chk(all(x >= 0 for x in v), f"negative value in {r['metric']}/{r['type']}/{r['horizon']}")
    chk(all(v[j] <= v[j+1] for j in range(len(v)-1)),
        f"ladder not ascending in {r['metric']}/{r['type']}/{r['horizon']}: {v}")
    tab[(r["metric"], r["type"], i)] = v

# --- window lengths --------------------------------------------------------
chk((SUN[0]-A).days == 9, "+1 bridging interval should be 9 days")
for i in (2, 3, 4):
    chk((SUN[i-1]-SUN[i-2]).days == 7, f"+{i} window should be 7 days")

# --- cumulative coherence --------------------------------------------------
for m, a in (("cases", AC), ("deaths", AD)):
    for j in range(19):
        chk(tab[(m, "cumulative", 1)][j] == a + tab[(m, "new", 1)][j],
            f"+1 identity broken for {m} at {QN[j]}: "
            f"{tab[(m,'cumulative',1)][j]} != {a}+{tab[(m,'new',1)][j]}")
    for i in range(1, 5):
        for j in range(19):
            chk(tab[(m, "cumulative", i)][j] >= a,
                f"{m} cumulative +{i} {QN[j]} below anchor")
            if i > 1:
                chk(tab[(m, "cumulative", i)][j] >= tab[(m, "cumulative", i-1)][j],
                    f"{m} cumulative not non-decreasing at {QN[j]}, +{i}")

# --- plausibility of the median path vs the series -------------------------
last7 = AC - cases[A - timedelta(days=7)]
print(f"\nobserved trailing 7-day new cases at the anchor: {last7} "
      f"({last7/7:.1f}/day)")
print(f"median new cases +1..+4: {[tab[('cases','new',i)][9] for i in range(1,5)]}")
print(f"median new deaths +1..+4: {[tab[('deaths','new',i)][9] for i in range(1,5)]}")
print(f"implied median deaths/cases per window: "
      f"{[round(tab[('deaths','new',i)][9]/tab[('cases','new',i)][9],3) for i in range(1,5)]}")

print(f"\n{ok} checks passed, {fail} failed")
sys.exit(1 if fail else 0)
