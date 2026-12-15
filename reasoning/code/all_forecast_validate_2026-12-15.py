#!/usr/bin/env python3
"""
VALIDATOR for the 2026-12-15 combined forecast set.  Re-reads the five PUBLISHED CSVs and
re-checks every structural requirement from the task, independently of the generator -
including re-deriving all 32 turning-point boundary probabilities from the published Numbers
quantiles alone, by linear interpolation of the empirical CDF.

Run: python3 -I reasoning/code/all_forecast_validate_2026-12-15.py
"""
import csv, math, datetime as dt
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
TAG  = "2026-12-15"
FAIL = []
def chk(cond, msg):
    print(("  OK   " if cond else "  FAIL ") + msg)
    if not cond: FAIL.append(msg)

QH = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QP = [0.05,0.10,0.15,0.20,0.25,0.30,0.35,0.40,0.45,0.50,
      0.55,0.60,0.65,0.70,0.75,0.80,0.85,0.90,0.95]
FD, AD = "2026-12-15", "2026-12-12"
HOR = ["2026-12-20","2026-12-27","2027-01-03","2027-01-10"]
DFA = ["8","15","22","29"]
CWE = "2026-12-13"
ANCHOR = {"cases": 13210, "deaths": 6598}

def load(p):
    with open(ROOT/p) as f:
        rd = csv.reader(f); hdr = next(rd); return hdr, [r for r in rd]

print("=== 1. NUMBERS ===")
hdr, rows = load(f"forecasts/all/numbers/{TAG}_full.csv")
chk(hdr == ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
            "horizon","horizon_date"]+QH, "header exact")
chk(len(rows) == 16, f"16 rows (got {len(rows)})")
NUM = {}
for r in rows:
    chk(r[0]==FD and r[1]==AD and r[3]=="DRC", "frame fields")
    k = int(r[6][1:])-1
    chk(r[2]==DFA[k] and r[7]==HOR[k], f"dfa/horizon_date at {r[4]}/{r[5]}/{r[6]}")
    q = [int(x) for x in r[8:]]
    chk(all(q[i] <= q[i+1] for i in range(18)), f"ascending {r[4]}/{r[5]}/{r[6]}")
    chk(all(x >= 0 for x in q), f"non-negative {r[4]}/{r[5]}/{r[6]}")
    NUM[(r[4], r[5], r[6])] = q
for m in ("cases","deaths"):
    for i in range(19):
        chk(NUM[(m,"cumulative","+1")][i] == ANCHOR[m] + NUM[(m,"new","+1")][i],
            f"{m} +1 cumulative = anchor + new at q{i}") if i in (0,9,18) else None
    ok = all(NUM[(m,"cumulative","+1")][i] == ANCHOR[m] + NUM[(m,"new","+1")][i] for i in range(19))
    chk(ok, f"{m}: +1 cumulative = anchor + +1 new at ALL 19 quantiles")
    ok = all(NUM[(m,"cumulative",f"+{k}")][i] >= ANCHOR[m] for k in (1,2,3,4) for i in range(19))
    chk(ok, f"{m}: cumulative >= anchor everywhere")
    ok = all(NUM[(m,"cumulative",f"+{k+1}")][i] >= NUM[(m,"cumulative",f"+{k}")][i]
             for k in (1,2,3) for i in range(19))
    chk(ok, f"{m}: cumulative non-decreasing across horizons at every quantile")

print("\n=== 2. TURNING POINTS ===")
hdr, rows = load(f"forecasts/all/turning_points/{TAG}_full.csv")
chk(hdr == ["forecast_date","anchor_date","days_from_anchor","country","metric","event",
            "horizon","horizon_date","probability"], "header exact")
chk(len(rows) == 40, f"40 rows (got {len(rows)})")
TP = {}
for r in rows:
    k = int(r[6][1:])-1
    chk(r[0]==FD and r[1]==AD and r[2]==DFA[k] and r[3]=="DRC" and r[7]==HOR[k], "frame fields")
    chk(len(r[8].split(".")[1]) == 2, "2 dp")
    v = float(r[8]); chk(0.0 <= v <= 1.0, "probability in [0,1]")
    TP[(r[4], r[5], r[6])] = v
for m in ("cases","deaths"):
    for k in (1,2,3,4):
        h = f"+{k}"
        a = TP[(m,"any_substantial_change",h)]
        chk(abs(TP[(m,"continued_trend",h)] + a - 1.0) < 1e-9, f"{m}{h}: continued + any = 1")
        s = TP[(m,"plateau",h)] + TP[(m,"peak_decline",h)] + TP[(m,"reacceleration",h)]
        chk(abs(a - s) < 1e-9, f"{m}{h}: any = plateau + peak + reaccel")

# --- re-derive the 32 boundary probabilities from the published NUMBERS quantiles alone ---
# Constants are recomputed from data/processed/ exactly as the generator does.
rows_d = []
with open(ROOT/"data/processed/DRC_numerical_data_daily.csv") as f:
    for r in csv.DictReader(f):
        d = dt.date.fromisoformat(r["date"])
        def g(k):
            v = r.get(k, "")
            return int(v) if v not in ("", None) else None
        rows_d.append((d, g("national_cumulative_confirmed_cases"), g("national_cumulative_confirmed_deaths")))
rows_d.sort()
def daily(idx):
    pts = [(d, v[idx]) for d, *v in [(a,b,c) for a,b,c in rows_d] if v[idx] is not None]
    out = {}
    for (d0,v0),(d1,v1) in zip(pts, pts[1:]):
        n = (d1-d0).days
        for j in range(1,n+1): out[d0+dt.timedelta(days=j)] = (v1-v0)/n
    return out
DC, DD = daily(0), daily(1)
A_DATE = dt.date(2026,12,12)
def blk(m,lo,hi):
    s=0.0; d=lo
    while d<=hi: s+=m.get(d,0.0); d+=dt.timedelta(days=1)
    return s
def dmult(dm):
    tot=[0.0]*7; wt=[0.0]*7
    for d,v in dm.items():
        a=(A_DATE-d).days
        if 0<=a<112:
            w=0.5**(a/28.0); tot[d.weekday()]+=w*v; wt[d.weekday()]+=w
    m=[tot[i]/wt[i] for i in range(7)]; gm=sum(m)/7
    return [x/gm for x in m]
MC, MD = dmult(DC), dmult(DD)
def est(dm,end):
    return dict(m7=blk(dm,end-dt.timedelta(days=6),end),
                prev7=blk(dm,end-dt.timedelta(days=13),end-dt.timedelta(days=7)),
                m14=blk(dm,end-dt.timedelta(days=13),end)/2.0,
                m28=blk(dm,end-dt.timedelta(days=27),end)/4.0)
LW = dict(m7=0.60,prev7=0.13,m14=0.10,m28=0.17)
L0C = sum(LW[k]*est(DC,A_DATE)[k] for k in LW)
L0D = sum(LW[k]*est(DD,A_DATE)[k] for k in LW)
BULK = dt.date(2026,7,22); _WK=[]; i=0
while True:
    e=A_DATE-dt.timedelta(days=7*i); s=e-dt.timedelta(days=6)
    if s<=BULK: break
    _WK.append((e,blk(DC,s,e))); i+=1
PEAK=max(_WK,key=lambda t:t[1])[0]
def wl(dm,n,end): return [blk(dm,end-dt.timedelta(days=7*i+6),end-dt.timedelta(days=7*i)) for i in range(n-1,-1,-1)]
def ghat(dm,end):
    w=wl(dm,9,end); peak=blk(dm,PEAK-dt.timedelta(days=6),PEAK); nwk=(end-PEAK).days/7
    e={"r7_7":w[-1]/w[-2],
       "w2":((w[-1]+w[-2])/(w[-3]+w[-4]))**0.5,
       "w3":((w[-1]+w[-2]+w[-3])/(w[-4]+w[-5]+w[-6]))**(1/3),
       "w4":((w[-1]+w[-2]+w[-3]+w[-4])/(w[-5]+w[-6]+w[-7]+w[-8]))**0.25,
       "postpeak":(w[-1]/peak)**(1/nwk)}
    for tag,k in (("reg4",4),("reg6",6)):
        ys=[math.log(v) for v in w[-k:]]; xs=list(range(k))
        mx=sum(xs)/k; my=sum(ys)/k
        sxx=sum((x-mx)**2 for x in xs); sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
        e[tag]=math.exp(sxy/sxx)
    return sum(e.values())/len(e)
GHC, GHD = ghat(DC,A_DATE), ghat(DD,A_DATE)
HORD=[dt.date.fromisoformat(h) for h in HOR]
BLO=[A_DATE+dt.timedelta(days=1)]+[h+dt.timedelta(days=1) for h in HORD[:-1]]
def expo(mu,lo,hi):
    s=0.0; d=lo
    while d<=hi: s+=mu[d.weekday()]; d+=dt.timedelta(days=1)
    return s
EXC=[expo(MC,l,h)/7.0 for l,h in zip(BLO,HORD)]
EXD=[expo(MD,l,h)/7.0 for l,h in zip(BLO,HORD)]
P=math.log(1.075); B=0.090; U=0.040; CUT=(P-U)/4.0
print(f"  (recomputed L0_cases={L0C:.3f} L0_deaths={L0D:.3f} ghat_c={GHC:.5f} ghat_d={GHD:.5f} "
      f"peak_week={PEAK} exposures c={[round(x,5) for x in EXC]} d={[round(x,5) for x in EXD]})")
def cdf_at(q, x):
    if x <= q[0]: return 0.05*x/max(q[0],1e-9)
    if x >= q[-1]: return 0.95
    for i in range(18):
        if q[i] <= x <= q[i+1]:
            if q[i+1] == q[i]: return QP[i]
            return QP[i] + (QP[i+1]-QP[i])*(x-q[i])/(q[i+1]-q[i])
    return 0.5
worst = 0.0
for metric, gh, l0, EX in (("cases",GHC,L0C,EXC), ("deaths",GHD,L0D,EXD)):
    br = "A" if math.log(gh) <= CUT else "B"
    for k in range(4):
        mk = (k+1)*math.log(gh); mg = B*(k+1)
        if br == "A":
            tp_, tc_, tr_ = l0*math.exp(mk-mg), l0*math.exp(min(mk+U,P)), l0*math.exp(P)
        else:
            tp_, tc_, tr_ = l0*math.exp(-P), l0*math.exp(max(mk-U,-P)), l0*math.exp(mk+mg)
        q = NUM[(metric,"new",f"+{k+1}")]
        f_ = EX[k]
        Fp, Fc, Fr = cdf_at(q,tp_*f_), cdf_at(q,tc_*f_), cdf_at(q,tr_*f_)
        if br == "A":
            d = {"peak_decline":Fp, "continued_trend":Fc-Fp, "plateau":Fr-Fc, "reacceleration":1-Fr}
        else:
            d = {"peak_decline":Fp, "plateau":Fc-Fp, "continued_trend":Fr-Fc, "reacceleration":1-Fr}
        for e_, v in d.items():
            gap = abs(v - TP[(metric,e_,f"+{k+1}")]); worst = max(worst, gap)
            chk(gap <= 0.05, f"{metric} +{k+1} {e_}: re-derived {v:.3f} vs published "
                             f"{TP[(metric,e_,f'+{k+1}')]:.2f} (gap {gap:.3f}, branch {br})")
print(f"  -> largest boundary gap over all 32: {worst:.4f}")

print("\n=== 3. SPILLOVER ===")
hdr, rows = load(f"forecasts/all/spread/{TAG}_full.csv")
chk(hdr == ["forecast_date","anchor_date","days_from_anchor","source_countries",
            "neighbour_country","event","horizon","horizon_date","probability"], "header exact")
chk(len(rows) == 80, f"80 rows (got {len(rows)})")
NB = ["Angola","Burundi","Central African Republic","Republic of the Congo","Rwanda",
      "South Sudan","Tanzania","Uganda","Zambia"]
SP = {}
for r in rows:
    k = int(r[6][1:])-1
    chk(r[0]==FD and r[1]==AD and r[2]==DFA[k] and r[3]=="DRC" and r[7]==HOR[k], "frame fields")
    chk(len(r[8].split(".")[1]) == 3, "3 dp")
    SP[(r[4], r[5], k)] = float(r[8])
chk(sorted({r[4] for r in rows}) == sorted(NB+["ANY_NEIGHBOUR"]), "neighbour set exact")
for c in NB+["ANY_NEIGHBOUR"]:
    for ev in ("imported_case","local_transmission"):
        v = [SP[(c,ev,k)] for k in range(4)]
        chk(all(v[k] <= v[k+1] for k in range(3)), f"{c}/{ev} non-decreasing")
    chk(all(SP[(c,"local_transmission",k)] <= SP[(c,"imported_case",k)] for k in range(4)),
        f"{c}: local <= imported")
for ev in ("imported_case","local_transmission"):
    for k in range(4):
        mx = max(SP[(c,ev,k)] for c in NB); sm = min(1.0, sum(SP[(c,ev,k)] for c in NB))
        a = SP[("ANY_NEIGHBOUR",ev,k)]
        chk(mx - 1e-9 <= a <= sm + 1e-9, f"ANY bounds {ev} +{k+1}: {mx:.3f} <= {a:.3f} <= {sm:.3f}")

print("\n=== 4. UNDERREPORTING ===")
hdr, rows = load(f"forecasts/all/underreporting/{TAG}_full.csv")
chk(hdr == ["forecast_date","anchor_date","country","metric","quantity"]+QH, "header exact")
chk(len(rows) == 6, f"6 rows (got {len(rows)})")
UR = {}
for r in rows:
    chk(r[0]==FD and r[1]==AD and r[2]=="DRC", "frame fields")
    v = [float(x) for x in r[5:]]
    chk(all(v[i] <= v[i+1] for i in range(18)), f"ascending {r[3]}/{r[4]}")
    nd = 2 if r[4]=="underreporting_factor" else 3
    chk(all(len(x.split(".")[1])==nd for x in r[5:]), f"{r[4]} decimals")
    UR[(r[3], r[4])] = v
npass = 0
for m in ("cases","deaths"):
    rr = UR[(m,"reporting_rate")]; ur = UR[(m,"underreporting_rate")]; uf = UR[(m,"underreporting_factor")]
    chk(all(0 < x <= 1 for x in rr), f"{m} reporting_rate in (0,1]")
    for i in range(19):
        j = 18 - i
        ok1 = abs(ur[j] - round(1.0-rr[i], 3)) < 1e-9
        ok2 = abs(uf[j] - round(1.0/rr[i], 2)) < 1e-9
        if ok1: npass += 1
        if ok2: npass += 1
        chk(ok1 and ok2, f"{m} transform at q{i}") if not (ok1 and ok2) else None
chk(npass == 76, f"all 76 transform pairs agree with the published rates (got {npass})")

print("\n=== 5. LATE REPORTING ===")
hdr, rows = load(f"forecasts/all/future_underreporting/{TAG}_full.csv")
chk(hdr == ["forecast_date","anchor_date","current_week_ending","country","metric","quantity",
            "horizon","horizon_week_ending"]+QH, "header exact")
chk(len(rows) == 18, f"18 rows (got {len(rows)})")
LR = {}
for r in rows:
    chk(r[0]==FD and r[1]==AD and r[2]==CWE and r[3]=="DRC", "frame fields")
    if r[6] == "0":
        chk(r[5]=="unreported_this_week" and r[7]==CWE, "horizon 0 week ending")
    else:
        k = int(r[6][1:])-1
        chk(r[7] == HOR[k], f"horizon_week_ending == horizon_date at +{k+1}")
    v = [float(x) for x in r[8:]]
    chk(all(v[i] <= v[i+1] for i in range(18)), f"ascending {r[4]}/{r[5]}/{r[6]}")
    chk(all(0.0 <= x <= 1.0 for x in v), "fractions in [0,1]")
    chk(all(len(x.split(".")[1])==3 for x in r[8:]), "3 dp")
    LR[(r[4], r[5], r[6])] = v
for m in ("cases","deaths"):
    u = LR[(m,"unreported_this_week","0")]
    prev = u
    for k in (1,2,3,4):
        s = LR[(m,"still_unreported_fraction",f"+{k}")]
        chk(all(s[i] <= prev[i] + 1e-12 for i in range(19)),
            f"{m}: still_unreported non-increasing at +{k} (all 19 levels)")
        prev = s
    med = lambda q,h: LR[(m,q,h)][9]
    lhs = med("unreported_this_week","0")
    rhs = sum(med("late_report_fraction",f"+{k}") for k in (1,2,3,4)) + med("still_unreported_fraction","+4")
    print(f"  median identity {m}: unreported {lhs:.3f} vs sum {rhs:.3f} (gap {abs(lhs-rhs):.3f}; "
          f"medians-of-sums vs sums-of-medians, expected to be small but non-zero)")

print("\n=== 6. SHARED FRAME ACROSS FILES ===")
sets = []
for p in (f"forecasts/all/numbers/{TAG}_full.csv", f"forecasts/all/turning_points/{TAG}_full.csv",
          f"forecasts/all/spread/{TAG}_full.csv"):
    h, rs = load(p)
    i_f, i_a, i_d, i_h = h.index("forecast_date"), h.index("anchor_date"), \
                         h.index("days_from_anchor"), h.index("horizon_date")
    sets.append({(r[i_f], r[i_a], r[i_d], r[i_h]) for r in rs})
chk(sets[0] == sets[1] == sets[2], "(forecast_date, anchor_date, days_from_anchor, horizon_date) identical in all three")
for p in (f"forecasts/all/underreporting/{TAG}_full.csv",
          f"forecasts/all/future_underreporting/{TAG}_full.csv"):
    h, rs = load(p)
    chk(all(r[0]==FD and r[1]==AD for r in rs), f"forecast_date/anchor_date in {Path(p).parent.name}")

print("\n==================================================")
print("ALL CHECKS PASS" if not FAIL else f"{len(FAIL)} FAILURES:\n  " + "\n  ".join(FAIL))
