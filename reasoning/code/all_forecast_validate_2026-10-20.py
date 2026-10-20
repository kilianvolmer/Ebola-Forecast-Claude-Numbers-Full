#!/usr/bin/env python3
"""Self-check for the five 2026-10-20 CSVs. Every assertion in the task spec."""
import csv, math, datetime as dt
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FD, AD = "2026-10-20", "2026-10-18"
CWE = "2026-10-18"
HOR  = ["2026-10-25","2026-11-01","2026-11-08","2026-11-15"]
DAYS = [7,14,21,28]
AC, ADe = 9552, 4602
NB = ["Angola","Burundi","Central African Republic","Republic of the Congo","Rwanda",
      "South Sudan","Tanzania","Uganda","Zambia"]
Q = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
     "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
n_ok = n_bad = 0; fails = []
def chk(cond, msg):
    global n_ok, n_bad
    if cond: n_ok += 1
    else: n_bad += 1; fails.append(msg)

def load(p):
    rows = list(csv.DictReader(open(p)))
    hdr  = open(p).readline().strip().split(",")
    return rows, hdr

# ------------------------------------------------------------------- 3.1 NUMBERS
p = REPO/"forecasts/all/numbers/2026-10-20_full.csv"; rows, hdr = load(p)
chk(hdr == ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
            "horizon","horizon_date"]+Q, "numbers header")
chk(len(rows) == 16, f"numbers 16 rows (got {len(rows)})")
num = {}
for r in rows:
    chk(r["forecast_date"]==FD and r["anchor_date"]==AD and r["country"]=="DRC", "numbers frame")
    k = int(r["horizon"][1:])-1
    chk(r["horizon_date"]==HOR[k] and int(r["days_from_anchor"])==DAYS[k], "numbers horizon cols")
    v = [int(r[c]) for c in Q]
    chk(all(v[i] <= v[i+1] for i in range(18)), f"numbers ordering {r['metric']}/{r['type']}/{r['horizon']}")
    chk(all(x >= 0 for x in v), "numbers non-negative")
    num[(r["metric"], r["type"], k)] = v
for m, a in (("cases",AC),("deaths",ADe)):
    chk(num[(m,"cumulative",0)] == [a+x for x in num[(m,"new",0)]],
        f"+1 cumulative = anchor + +1 new at every quantile ({m})")
    for k in range(4):
        chk(all(x >= a for x in num[(m,"cumulative",k)]), f"cumulative >= anchor {m} +{k+1}")
    for k in range(1,4):
        chk(all(num[(m,"cumulative",k)][i] >= num[(m,"cumulative",k-1)][i] for i in range(19)),
            f"cumulative non-decreasing across horizons {m} +{k+1}")
    # medians of sums >= sums of medians (right-skew sanity, not an identity)
    chk(num[(m,"cumulative",3)][9] >= a + sum(num[(m,"new",k)][9] for k in range(4)) - 5,
        f"cumulative median vs sum of new medians {m}")

# ------------------------------------------------------------ 3.2 TURNING POINTS
p = REPO/"forecasts/all/turning_points/2026-10-20_full.csv"; rows, hdr = load(p)
chk(hdr == ["forecast_date","anchor_date","days_from_anchor","country","metric","event",
            "horizon","horizon_date","probability"], "tp header")
chk(len(rows) == 40, f"tp 40 rows (got {len(rows)})")
tp = {}
for r in rows:
    chk(r["forecast_date"]==FD and r["anchor_date"]==AD and r["country"]=="DRC", "tp frame")
    k = int(r["horizon"][1:])-1
    chk(r["horizon_date"]==HOR[k] and int(r["days_from_anchor"])==DAYS[k], "tp horizon cols")
    chk(len(r["probability"].split(".")[1])==2, "tp 2dp")
    v = float(r["probability"]); chk(0.0 <= v <= 1.0, "tp in [0,1]")
    tp[(r["metric"], r["event"], k)] = v
for m in ("cases","deaths"):
    for k in range(4):
        ct, an = tp[(m,"continued_trend",k)], tp[(m,"any_substantial_change",k)]
        pl, pd, ra = tp[(m,"plateau",k)], tp[(m,"peak_decline",k)], tp[(m,"reacceleration",k)]
        chk(abs(ct+an-1.0) < 1e-9, f"tp ct+any=1 {m} +{k+1} ({ct}+{an})")
        chk(abs(an-(pl+pd+ra)) < 1e-9, f"tp any=pl+pd+ra {m} +{k+1} ({an} vs {pl+pd+ra})")

# -------- turning points re-derived from the published NUMBERS quantiles ---------
L0  = {"cases":485.5, "deaths":224.0}
GH  = {"cases":1.0035,"deaths":0.9834}
def F_from_quant(v, x):
    lv = [0.05,0.10,0.15,0.20,0.25,0.30,0.35,0.40,0.45,0.50,
          0.55,0.60,0.65,0.70,0.75,0.80,0.85,0.90,0.95]
    if x <= v[0]:  return 0.05*x/max(v[0],1)
    if x >= v[-1]: return 1.0 - 0.05*v[-1]/max(x,1)
    for i in range(18):
        if v[i] <= x <= v[i+1]:
            f = (x-v[i])/(v[i+1]-v[i]) if v[i+1] > v[i] else 0.0
            return lv[i] + f*(lv[i+1]-lv[i])
    return 0.5
for m in ("cases","deaths"):
    lg = math.log(GH[m])
    for k in range(4):
        t = DAYS[k]/7.0
        lo_peak = (lg-0.090)*t; hi_cont = min(lg*t+0.040, math.log(1.075))
        hi_plat = math.log(1.075)
        v = num[(m,"new",k)]
        Fp = F_from_quant(v, L0[m]*math.exp(lo_peak))
        Fc = F_from_quant(v, L0[m]*math.exp(hi_cont))
        Fl = F_from_quant(v, L0[m]*math.exp(hi_plat))
        chk(abs(Fp - tp[(m,"peak_decline",k)]) < 0.05,
            f"tp peak_decline from quantiles {m}+{k+1}: {Fp:.3f} vs {tp[(m,'peak_decline',k)]}")
        chk(abs((Fc-Fp) - tp[(m,"continued_trend",k)]) < 0.05,
            f"tp continued from quantiles {m}+{k+1}: {Fc-Fp:.3f} vs {tp[(m,'continued_trend',k)]}")
        chk(abs((1-Fl) - tp[(m,"reacceleration",k)]) < 0.05,
            f"tp reaccel from quantiles {m}+{k+1}: {1-Fl:.3f} vs {tp[(m,'reacceleration',k)]}")

# ----------------------------------------------------------------- 3.3 SPILLOVER
p = REPO/"forecasts/all/spread/2026-10-20_full.csv"; rows, hdr = load(p)
chk(hdr == ["forecast_date","anchor_date","days_from_anchor","source_countries",
            "neighbour_country","event","horizon","horizon_date","probability"], "spread header")
chk(len(rows) == 80, f"spread 80 rows (got {len(rows)})")
sp = {}
for r in rows:
    chk(r["forecast_date"]==FD and r["anchor_date"]==AD and r["source_countries"]=="DRC", "spread frame")
    k = int(r["horizon"][1:])-1
    chk(r["horizon_date"]==HOR[k] and int(r["days_from_anchor"])==DAYS[k], "spread horizon cols")
    chk(len(r["probability"].split(".")[1])==3, "spread 3dp")
    v = float(r["probability"]); chk(0.0 <= v <= 1.0, "spread in [0,1]")
    sp[(r["neighbour_country"], r["event"], k)] = v
chk(sorted({r["neighbour_country"] for r in rows}) == sorted(NB+["ANY_NEIGHBOUR"]), "spread neighbour set")
for nb in NB+["ANY_NEIGHBOUR"]:
    for ev in ("imported_case","local_transmission"):
        for k in range(1,4):
            chk(sp[(nb,ev,k)] >= sp[(nb,ev,k-1)], f"spread non-decreasing {nb}/{ev}/+{k+1}")
    for k in range(4):
        chk(sp[(nb,"local_transmission",k)] <= sp[(nb,"imported_case",k)],
            f"spread local<=imported {nb} +{k+1}")
for ev in ("imported_case","local_transmission"):
    for k in range(4):
        per = [sp[(nb,ev,k)] for nb in NB]
        a = sp[("ANY_NEIGHBOUR",ev,k)]
        chk(max(per) <= a + 1e-9, f"ANY >= max_i {ev} +{k+1} ({a} vs {max(per)})")
        chk(a <= min(1.0, sum(per)) + 1e-9, f"ANY <= sum_i {ev} +{k+1} ({a} vs {sum(per)})")

# ------------------------------------------------------------ 3.4 UNDERREPORTING
p = REPO/"forecasts/all/underreporting/2026-10-20_full.csv"; rows, hdr = load(p)
chk(hdr == ["forecast_date","anchor_date","country","metric","quantity"]+Q, "ur header")
chk(len(rows) == 6, f"ur 6 rows (got {len(rows)})")
ur = {}
for r in rows:
    chk(r["forecast_date"]==FD and r["anchor_date"]==AD and r["country"]=="DRC", "ur frame")
    v = [float(r[c]) for c in Q]
    chk(all(v[i] <= v[i+1]+1e-12 for i in range(18)), f"ur ordering {r['metric']}/{r['quantity']}")
    ur[(r["metric"], r["quantity"])] = v
for m in ("cases","deaths"):
    rr = ur[(m,"reporting_rate")]; urr = ur[(m,"underreporting_rate")]; uf = ur[(m,"underreporting_factor")]
    chk(all(0 < x <= 1 for x in rr), f"ur reporting_rate in (0,1] {m}")
    for i in range(19):
        chk(abs((1-rr[18-i]) - urr[i]) <= 0.0015, f"ur 1-rr swap {m} idx{i}")
        chk(abs((1/rr[18-i]) - uf[i]) <= 0.015,   f"ur 1/rr swap {m} idx{i}")

# ------------------------------------------------------------- 3.5 LATE REPORTING
p = REPO/"forecasts/all/future_underreporting/2026-10-20_full.csv"; rows, hdr = load(p)
chk(hdr == ["forecast_date","anchor_date","current_week_ending","country","metric","quantity",
            "horizon","horizon_week_ending"]+Q, "lr header")
chk(len(rows) == 18, f"lr 18 rows (got {len(rows)})")
lr = {}
for r in rows:
    chk(r["forecast_date"]==FD and r["anchor_date"]==AD and r["current_week_ending"]==CWE
        and r["country"]=="DRC", "lr frame")
    v = [float(r[c]) for c in Q]
    chk(all(v[i] <= v[i+1]+1e-12 for i in range(18)), f"lr ordering {r['metric']}/{r['quantity']}/{r['horizon']}")
    chk(all(0.0 <= x <= 1.0 for x in v), "lr fractions in [0,1]")
    if r["quantity"] == "unreported_this_week":
        chk(r["horizon"]=="0" and r["horizon_week_ending"]==CWE, "lr horizon 0 week")
        lr[(r["metric"],"u")] = v
    else:
        k = int(r["horizon"][1:])-1
        chk(r["horizon_week_ending"]==HOR[k], "lr horizon_week_ending = horizon_date")
        lr[(r["metric"], r["quantity"], k)] = v
for m in ("cases","deaths"):
    u = lr[(m,"u")]
    for i in range(19):
        prev = u[i]
        for k in range(4):
            st = lr[(m,"still_unreported_fraction",k)][i]
            chk(st <= prev + 1e-9, f"lr still non-increasing / <= unreported {m} +{k+1} q{i}")
            prev = st
    s = sum(lr[(m,"late_report_fraction",k)][9] for k in range(4)) + lr[(m,"still_unreported_fraction",3)][9]
    chk(abs(s - u[9]) < 0.06, f"lr median identity approx {m}: {s:.3f} vs {u[9]:.3f}")

# ------------------------------------------------- shared frame identical across CSVs
fr = set()
for f, cols in (("numbers",("days_from_anchor","horizon_date")),
                ("turning_points",("days_from_anchor","horizon_date")),
                ("spread",("days_from_anchor","horizon_date"))):
    for r in csv.DictReader(open(REPO/f"forecasts/all/{f}/2026-10-20_full.csv")):
        fr.add((r["forecast_date"], r["anchor_date"], r["horizon"],
                r["days_from_anchor"], r["horizon_date"]))
exp = {(FD,AD,f"+{k+1}",str(DAYS[k]),HOR[k]) for k in range(4)}
chk(fr == exp, f"shared frame identical across numbers/turning_points/spread: {sorted(fr-exp)}")

print(f"{n_ok+n_bad} assertions; {n_ok} passed, {n_bad} failed")
for f in fails[:40]: print("  FAIL:", f)
