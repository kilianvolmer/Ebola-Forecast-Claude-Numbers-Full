"""Self-check for the five 2026-10-27 CSVs. Re-reads the PUBLISHED files only.
Run: python3 -I reasoning/code/all_forecast_validate_2026-10-27.py
"""
import csv, math, datetime as dt
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
FD, AD = "2026-10-27", "2026-10-24"
HOR = ["2026-11-01","2026-11-08","2026-11-15","2026-11-22"]
DFA = ["8","15","22","29"]
CWE = "2026-10-25"
ANCHOR = dict(cases=9964, deaths=4841)
QC = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
fails = []
def chk(c, msg):
    if not c: fails.append(msg)
def load(p):
    with open(ROOT/p) as f: return list(csv.DictReader(f)), open(ROOT/p).readline().strip()

# ---------------- 1 numbers ----------------
N, h = load("forecasts/all/numbers/2026-10-27_full.csv")
chk(h == "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"+",".join(QC),
    f"numbers header: {h}")
chk(len(N)==16, f"numbers rows {len(N)}")
for r in N:
    chk(r["forecast_date"]==FD and r["anchor_date"]==AD and r["country"]=="DRC", "numbers frame")
    k = int(r["horizon"][1:])-1
    chk(r["horizon_date"]==HOR[k] and r["days_from_anchor"]==DFA[k], f"numbers frame {r['horizon']}")
    v = [int(r[q]) for q in QC]
    chk(all(a<=b for a,b in zip(v,v[1:])), f"numbers ordering {r['metric']}/{r['type']}/{r['horizon']}")
    chk(all(x>=0 for x in v), "numbers non-negative")
    if r["type"]=="cumulative":
        chk(min(v) >= ANCHOR[r["metric"]], f"cumulative>=anchor {r['metric']}{r['horizon']}")
for m in ("cases","deaths"):
    n1 = next(r for r in N if r["metric"]==m and r["type"]=="new" and r["horizon"]=="+1")
    c1 = next(r for r in N if r["metric"]==m and r["type"]=="cumulative" and r["horizon"]=="+1")
    for q in QC:
        chk(int(c1[q]) == ANCHOR[m]+int(n1[q]), f"+1 identity {m} {q}")
    cs = [next(r for r in N if r["metric"]==m and r["type"]=="cumulative" and r["horizon"]==f"+{k+1}") for k in range(4)]
    for q in QC:
        vals = [int(c[q]) for c in cs]
        chk(all(a<=b for a,b in zip(vals,vals[1:])), f"cumulative non-decreasing {m} {q}")

# ---------------- 2 turning points ----------------
T, h = load("forecasts/all/turning_points/2026-10-27_full.csv")
chk(h=="forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability", f"tp header {h}")
chk(len(T)==40, f"tp rows {len(T)}")
for m in ("cases","deaths"):
    for k in range(4):
        sel = {r["event"]: float(r["probability"]) for r in T
               if r["metric"]==m and r["horizon"]==f"+{k+1}"}
        chk(len(sel)==5, f"tp events {m}+{k+1}")
        anyc = sel["plateau"]+sel["peak_decline"]+sel["reacceleration"]
        chk(abs(anyc - sel["any_substantial_change"])<1e-9, f"tp any=sum {m}+{k+1} {anyc} {sel['any_substantial_change']}")
        chk(abs(sel["continued_trend"]+sel["any_substantial_change"]-1.0)<1e-9, f"tp sum1 {m}+{k+1}")
        chk(all(0<=v<=1 for v in sel.values()), f"tp range {m}+{k+1}")
for r in T:
    k = int(r["horizon"][1:])-1
    chk(r["horizon_date"]==HOR[k] and r["days_from_anchor"]==DFA[k] and r["anchor_date"]==AD
        and r["forecast_date"]==FD and r["country"]=="DRC", "tp frame")
    chk(len(r["probability"].split(".")[1])==2, f"tp dp {r['probability']}")

# ---- turning points re-derived from the PUBLISHED numbers quantiles ----
EXPC=[7.9749,7.0,7.0,7.0]; EXPD=[8.0906,7.0,7.0,7.0]
GH=dict(cases=0.99874, deaths=1.06684); L0=dict(cases=482.5, deaths=285.4)
P=math.log(1.075); B=0.090; U=0.040
def F(rowq, x):
    """interpolate the CDF of the published quantiles at x"""
    ps=[0.05,0.10,0.15,0.20,0.25,0.30,0.35,0.40,0.45,0.50,0.55,0.60,0.65,0.70,0.75,0.80,0.85,0.90,0.95]
    v=[int(rowq[q]) for q in QC]
    if x<=v[0]: return 0.0
    if x>=v[-1]: return 1.0
    for i in range(len(v)-1):
        if v[i]<=x<=v[i+1]:
            if v[i+1]==v[i]: return ps[i]
            return ps[i]+(ps[i+1]-ps[i])*(x-v[i])/(v[i+1]-v[i])
    return 1.0
print("re-derived turning points from the published Numbers quantiles:")
worst=0.0
for m in ("cases","deaths"):
    g=GH[m]; l0=L0[m]; grow=g>1.0; EXP=EXPC if m=="cases" else EXPD
    for k in range(4):
        mk=(k+1)*math.log(g); bk=B*(k+1)
        if not grow:
            tp_=l0*math.exp(mk-bk); tc=l0*math.exp(min(mk+U,P)); tr=l0*math.exp(P)
        else:
            tp_=l0*math.exp(-P); tc=l0*math.exp(max(mk-U,-P)); tr=l0*math.exp(mk+bk)
        rowq=next(r for r in N if r["metric"]==m and r["type"]=="new" and r["horizon"]==f"+{k+1}")
        s=EXP[k]/7.0
        Fp,Fc,Fr=F(rowq,tp_*s),F(rowq,tc*s),F(rowq,tr*s)
        if not grow:
            d=dict(peak_decline=Fp, continued_trend=Fc-Fp, plateau=Fr-Fc, reacceleration=1-Fr)
        else:
            d=dict(peak_decline=Fp, plateau=Fc-Fp, continued_trend=Fr-Fc, reacceleration=1-Fr)
        pub={r["event"]:float(r["probability"]) for r in T if r["metric"]==m and r["horizon"]==f"+{k+1}"}
        line=[]
        for e,v in d.items():
            gap=abs(v-pub[e]); worst=max(worst,gap)
            line.append(f"{e}={v:.3f}(pub {pub[e]:.2f})")
            chk(gap<=0.05, f"tp re-derive {m}+{k+1} {e}: {v:.3f} vs {pub[e]:.2f}")
        print(f"  {m} +{k+1} thresholds new<= {tp_*s:.0f}/{tc*s:.0f}/{tr*s:.0f} :: " + "  ".join(line))
print(f"  worst re-derivation gap: {worst:.3f}")

# ---------------- 3 spread ----------------
S, h = load("forecasts/all/spread/2026-10-27_full.csv")
chk(h=="forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability", f"spread header {h}")
chk(len(S)==80, f"spread rows {len(S)}")
NB=["Angola","Burundi","Central African Republic","Republic of the Congo","Rwanda",
    "South Sudan","Tanzania","Uganda","Zambia"]
got=sorted(set(r["neighbour_country"] for r in S))
chk(got==sorted(NB+["ANY_NEIGHBOUR"]), f"spread neighbours {got}")
for r in S:
    k=int(r["horizon"][1:])-1
    chk(r["horizon_date"]==HOR[k] and r["days_from_anchor"]==DFA[k] and r["anchor_date"]==AD
        and r["forecast_date"]==FD and r["source_countries"]=="DRC", "spread frame")
    chk(len(r["probability"].split(".")[1])==3, f"spread dp {r['probability']}")
for c in NB+["ANY_NEIGHBOUR"]:
    for ev in ("imported_case","local_transmission"):
        v=[float(next(r for r in S if r["neighbour_country"]==c and r["event"]==ev
                      and r["horizon"]==f"+{k+1}")["probability"]) for k in range(4)]
        chk(all(a<=b for a,b in zip(v,v[1:])), f"spread monotone {c}/{ev} {v}")
        chk(all(0<=x<=1 for x in v), f"spread range {c}/{ev}")
    vi=[float(next(r for r in S if r["neighbour_country"]==c and r["event"]=="imported_case" and r["horizon"]==f"+{k+1}")["probability"]) for k in range(4)]
    vl=[float(next(r for r in S if r["neighbour_country"]==c and r["event"]=="local_transmission" and r["horizon"]==f"+{k+1}")["probability"]) for k in range(4)]
    chk(all(a<=b for a,b in zip(vl,vi)), f"local<=imported {c}")
for ev in ("imported_case","local_transmission"):
    for k in range(4):
        per=[float(next(r for r in S if r["neighbour_country"]==c and r["event"]==ev and r["horizon"]==f"+{k+1}")["probability"]) for c in NB]
        anyv=float(next(r for r in S if r["neighbour_country"]=="ANY_NEIGHBOUR" and r["event"]==ev and r["horizon"]==f"+{k+1}")["probability"])
        chk(max(per)-1e-9<=anyv<=min(1.0,sum(per))+1e-9, f"ANY bounds {ev}+{k+1}: {max(per)} <= {anyv} <= {min(1.0,sum(per))}")
        print(f"  ANY bound {ev} +{k+1}: max {max(per):.3f} <= ANY {anyv:.3f} <= sum {min(1.0,sum(per)):.3f}")

# ---------------- 4 underreporting ----------------
U_, h = load("forecasts/all/underreporting/2026-10-27_full.csv")
chk(h=="forecast_date,anchor_date,country,metric,quantity,"+",".join(QC), f"ur header {h}")
chk(len(U_)==6, f"ur rows {len(U_)}")
for m in ("cases","deaths"):
    rr=next(r for r in U_ if r["metric"]==m and r["quantity"]=="reporting_rate")
    ur=next(r for r in U_ if r["metric"]==m and r["quantity"]=="underreporting_rate")
    uf=next(r for r in U_ if r["metric"]==m and r["quantity"]=="underreporting_factor")
    rv=[float(rr[q]) for q in QC]
    chk(all(a<=b for a,b in zip(rv,rv[1:])), f"ur rate ordering {m}")
    chk(all(0<v<=1 for v in rv), f"ur rate range {m}")
    for i,q in enumerate(QC):
        rev=QC[len(QC)-1-i]
        chk(abs(float(ur[q])-(1-float(rr[rev])))<=0.0011, f"ur transform rate {m} {q}")
        chk(abs(float(uf[q])-1/float(rr[rev]))<=0.011, f"ur transform factor {m} {q}")
    uv=[float(ur[q]) for q in QC]; fv=[float(uf[q]) for q in QC]
    chk(all(a<=b for a,b in zip(uv,uv[1:])), f"ur rate2 ordering {m}")
    chk(all(a<=b for a,b in zip(fv,fv[1:])), f"ur factor ordering {m}")
    chk(all(len(rr[q].split(".")[1])==3 for q in QC) and all(len(uf[q].split(".")[1])==2 for q in QC), f"ur dp {m}")

# ---------------- 5 late reporting ----------------
L, h = load("forecasts/all/future_underreporting/2026-10-27_full.csv")
chk(h=="forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,"+",".join(QC), f"lr header {h}")
chk(len(L)==18, f"lr rows {len(L)}")
for r in L:
    chk(r["forecast_date"]==FD and r["anchor_date"]==AD and r["current_week_ending"]==CWE
        and r["country"]=="DRC", "lr frame")
    v=[float(r[q]) for q in QC]
    chk(all(a<=b for a,b in zip(v,v[1:])), f"lr ordering {r['metric']}/{r['quantity']}/{r['horizon']}")
    chk(all(0<=x<=1 for x in v), f"lr range {r['metric']}/{r['quantity']}")
    chk(all(len(r[q].split(".")[1])==3 for q in QC), "lr dp")
    if r["quantity"]=="unreported_this_week":
        chk(r["horizon"]=="0" and r["horizon_week_ending"]==CWE, "lr horizon0")
    else:
        k=int(r["horizon"][1:]); chk(r["horizon_week_ending"]==HOR[k-1], f"lr hwe {r['horizon']}")
for m in ("cases","deaths"):
    u=next(r for r in L if r["metric"]==m and r["quantity"]=="unreported_this_week")
    st=[next(r for r in L if r["metric"]==m and r["quantity"]=="still_unreported_fraction" and r["horizon"]==f"+{k+1}") for k in range(4)]
    lt=[next(r for r in L if r["metric"]==m and r["quantity"]=="late_report_fraction" and r["horizon"]==f"+{k+1}") for k in range(4)]
    for q in QC:
        seq=[float(u[q])]+[float(s[q]) for s in st]
        chk(all(a>=b-1e-12 for a,b in zip(seq,seq[1:])), f"lr still non-increasing {m} {q}: {seq}")
    med=float(u["median"]); s=sum(float(x["median"]) for x in lt)+float(st[3]["median"])
    print(f"  lr median identity {m}: unreported {med:.3f} vs sum {s:.3f} (gap {abs(med-s):.3f})")
    chk(abs(med-s)<=0.06, f"lr median identity {m}")

print("\n" + ("ALL CHECKS PASSED" if not fails else f"{len(fails)} FAILURES"))
for f_ in fails: print("  FAIL:", f_)
