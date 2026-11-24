#!/usr/bin/env python3
"""Re-derives every cross-deliverable number used in the coherence section of
reasoning/2026-11-24_all-forecast-full.md FROM THE PUBLISHED CSVs, and runs clean
one-parameter sensitivity sweeps on the documented central mechanism path.
Run: python3 -I reasoning/code/all_forecast_trace_2026-11-24.py"""
import csv, math, datetime as dt
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
FD, AD = "2026-11-24", "2026-11-20"
ANCHOR = {"cases": 11762, "deaths": 5775}
EXP = {"cases": [8.99275, 7.0, 7.0, 7.0], "deaths": [8.94925, 7.0, 7.0, 7.0]}   # DOW exposure, days
L0 = {"cases": 449.58, "deaths": 240.53}

def load(p):
    with open(ROOT/p) as f:
        r = csv.reader(f); next(r); return [row for row in r]

N = {}
for r in load(f"forecasts/all/numbers/{FD}_full.csv"):
    N[(r[4], r[5], r[6])] = [int(x) for x in r[8:]]
S = {}
for r in load(f"forecasts/all/spread/{FD}_full.csv"):
    S[(r[4], r[5], r[6])] = float(r[8])
U = {}
for r in load(f"forecasts/all/underreporting/{FD}_full.csv"):
    U[(r[3], r[4])] = [float(x) for x in r[5:]]
L = {}
for r in load(f"forecasts/all/future_underreporting/{FD}_full.csv"):
    L[(r[4], r[5], r[6])] = [float(x) for x in r[8:]]
T = {}
for r in load(f"forecasts/all/turning_points/{FD}_full.csv"):
    T[(r[4], r[5], r[6])] = float(r[8])

print("=== 1. Numbers: medians, weekly-equivalents, implied reported D/C ===")
wk = {}
for m in ("cases", "deaths"):
    for k in range(4):
        wk[(m, k)] = N[(m, "new", f"+{k+1}")][9]*7.0/EXP[m][k]
    print(f"  {m}: new medians {[N[(m,'new',f'+{k+1}')][9] for k in range(4)]}"
          f"  weekly-equiv {[round(wk[(m,k)],2) for k in range(4)]}"
          f"  vs L0 {L0[m]:.2f} -> {[f'{100*(wk[(m,k)]/L0[m]-1):+.2f}%' for k in range(4)]}")
print("  implied reported D/C of the published medians: "
      + " ".join(f"+{k+1}={wk[('deaths',k)]/wk[('cases',k)]:.4f}" for k in range(4))
      + f"   (anchor week m7 {243/446:.4f}, blended DC_NOW {L0['deaths']/L0['cases']:.5f})")
cum_cfr = [N[("deaths","cumulative",f"+{k+1}")][9]/N[("cases","cumulative",f"+{k+1}")][9] for k in range(4)]
print(f"  cumulative reported CFR: anchor {ANCHOR['deaths']/ANCHOR['cases']:.5f} -> "
      + " ".join(f"+{k+1}={v:.5f}" for k, v in enumerate(cum_cfr)))
for m in ("cases", "deaths"):
    ssum = ANCHOR[m] + sum(N[(m,"new",f"+{k+1}")][9] for k in range(4))
    print(f"  {m}: median-of-sum {N[(m,'cumulative','+4')][9]} vs anchor+sum-of-medians {ssum} "
          f"(+{N[(m,'cumulative','+4')][9]-ssum}, {100*(N[(m,'cumulative','+4')][9]-ssum)/(N[(m,'cumulative','+4')][9]-ANCHOR[m]):.1f}% of the increment)")
    print(f"  {m}: +1 cumulative identity at lo90/median/hi90: "
          f"{ANCHOR[m]}+{N[(m,'new','+1')][0]}={N[(m,'cumulative','+1')][0]} "
          f"{ANCHOR[m]}+{N[(m,'new','+1')][9]}={N[(m,'cumulative','+1')][9]} "
          f"{ANCHOR[m]}+{N[(m,'new','+1')][18]}={N[(m,'cumulative','+1')][18]}")
    for k in range(4):
        q = N[(m,"new",f"+{k+1}")]
        print(f"    {m} +{k+1} 90% new [{q[0]},{q[18]}] factor {q[18]/max(q[0],1):.2f}; "
              f"implied log-sd {(math.log(q[18])-math.log(max(q[0],1)))/3.28971:.4f}")

print("\n=== 2. Numbers <-> turning points: boundaries as NEW counts, read off the CSV ===")
GH = {"cases": 0.973222, "deaths": 0.996605}
P_, B_, Uu = math.log(1.075), 0.090, 0.040
QL = [0.05,0.10,0.15,0.20,0.25,0.30,0.35,0.40,0.45,0.50,0.55,0.60,0.65,0.70,0.75,0.80,0.85,0.90,0.95]
def F(q, x):
    if x <= q[0]: return 0.05
    if x >= q[-1]: return 0.95
    for i in range(18):
        if q[i] <= x <= q[i+1]:
            return QL[i] if q[i+1] == q[i] else QL[i]+(QL[i+1]-QL[i])*(x-q[i])/(q[i+1]-q[i])
    return 0.5
for m in ("cases", "deaths"):
    for k in range(4):
        f_ = EXP[m][k]/7.0; mk = (k+1)*math.log(GH[m]); mrg = B_*(k+1)
        pk = L0[m]*math.exp(mk-mrg)*f_; ct = L0[m]*math.exp(min(mk+Uu, P_))*f_; rc = L0[m]*math.exp(P_)*f_
        q = N[(m,"new",f"+{k+1}")]
        d = dict(peak_decline=F(q,pk), continued_trend=F(q,ct)-F(q,pk),
                 plateau=F(q,rc)-F(q,ct), reacceleration=1.0-F(q,rc))
        print(f"  {m} +{k+1}: bars new<= {pk:.1f} / {ct:.1f} / {rc:.1f}  derived "
              + " ".join(f"{e}={v:.3f}" for e, v in d.items())
              + "  published " + " ".join(f"{e}={T[(m,e,f'+{k+1}')]:.2f}" for e in d))

print("\n=== 3. Numbers <-> underreporting ===")
rC, rD = U[("cases","reporting_rate")][9], U[("deaths","reporting_rate")][9]
print(f"  r_C={rC:.3f} r_D={rD:.3f} ratio={rC/rD:.4f}")
print(f"  implied TRUE cumulative CFR = {ANCHOR['deaths']/ANCHOR['cases']:.5f} x {rC/rD:.4f} = "
      f"{ANCHOR['deaths']/ANCHOR['cases']*rC/rD:.4f}")
print(f"  implied TRUE flows at the anchor: cases {L0['cases']/rC:.0f}/wk  deaths {L0['deaths']/rD:.0f}/wk"
      f"  flow CFR {(L0['deaths']/rD)/(L0['cases']/rC):.4f}")
lagw = 9.3/7.0
print(f"  lag-corrected reported D/C (deaths lag cases {9.3:.1f} d, ghat_cases {GH['cases']:.5f}): "
      f"{L0['deaths']/L0['cases']:.5f} x {GH['cases']**lagw:.5f} = {L0['deaths']/L0['cases']*GH['cases']**lagw:.4f}"
      f"  -> implied TRUE lagged CFR {L0['deaths']/L0['cases']*GH['cases']**lagw*rC/rD:.4f}")
for k in range(4):
    print(f"  +{k+1}: reported D/C {wk[('deaths',k)]/wk[('cases',k)]:.4f} x {rC/rD:.4f} = "
          f"implied true D/C {wk[('deaths',k)]/wk[('cases',k)]*rC/rD:.4f}; "
          f"true cases/wk {wk[('cases',k)]/rC:.0f}")

print("\n=== 4. Late reporting <-> underreporting: cohort true share reported by +k ===")
for m in ("cases", "deaths"):
    r_ = rC if m == "cases" else rD
    st = [L[(m,"still_unreported_fraction",f"+{k+1}")][9] for k in range(4)]
    print(f"  {m}: r={r_:.3f}; still {[f'{x:.3f}' for x in st]}; "
          f"r*(1-still) " + " ".join(f"+{k+1}={r_*(1-st[k]):.3f}" for k in range(4))
          + f"  -> share of EVENTUAL reports in by +4 = {(1-st[3]):.3f}")

print("\n=== 5. Late reporting <-> numbers ===")
u = L[("cases","unreported_this_week","0")][9]
print(f"  cases unreported_this_week median {u:.3f} -> only {1-u:.3f} of the cohort week is on the books")
print(f"  +1 reported weekly-equivalent {wk[('cases',0)]:.1f} / r_C {rC:.3f} = {wk[('cases',0)]/rC:.0f} true/wk, "
      f"against {L0['cases']/rC:.0f} true/wk at the anchor "
      f"({100*(wk[('cases',0)]/rC)/(L0['cases']/rC)-100:+.1f}%)")

print("\n=== 6. Spillover <-> numbers: exposure identity ===")
med_exposure = [N[("cases","cumulative",f"+{k+1}")][9] - ANCHOR["cases"] for k in range(4)]
print(f"  Numbers median cumulative minus anchor: {med_exposure}")
print(f"  (the spillover ensemble's own median cumulative new cases, from the generator TRACE: [567, 1011, 1457, 1903])")
NB = ["Uganda","South Sudan","Rwanda","Central African Republic","Republic of the Congo",
      "Burundi","Tanzania","Zambia","Angola"]
for ev in ("imported_case","local_transmission"):
    for k in (3,):
        mx = max(S[(c,ev,f"+{k+1}")] for c in NB); sm = sum(S[(c,ev,f"+{k+1}")] for c in NB)
        print(f"  {ev} +4: max {mx:.3f} <= ANY {S[('ANY_NEIGHBOUR',ev,'+4')]:.3f} <= sum {sm:.3f}")
print("  per-neighbour imported +4: " + " ".join(f"{c}={S[(c,'imported_case','+4')]:.3f}" for c in NB))

print("\n=== 7. Sensitivity of the documented central path (mechanism arithmetic only) ===")
SI, SO = 297.0/584.0, 59.0/584.0
MEAS = dict(I=1.0635, N=0.8490, O=1.4522)
PPB = [-0.03666, -0.06345, -0.06934, -0.08609]
def central(w_bloc=0.12, shrink_main=0.20, shrink_other=0.10, pp=0.50, l0=449.58):
    gI = 1+shrink_main*(MEAS["I"]-1); gN = 1+shrink_main*(MEAS["N"]-1); gO = 1+shrink_other*(MEAS["O"]-1)
    out = []
    for k in (1,2,3,4):
        R = SI*gI**k + (1-SI-SO)*gN**k + SO*gO**k
        out.append(l0*(R**w_bloc)*math.exp(pp*PPB[k-1]))
    return out
base = central()
print(f"  adopted  (W_BLOC 0.12, PP 0.50): {[round(x,1) for x in base]}  +1 NEW {base[0]*EXP['cases'][0]/7:.1f}")
for wb in (0.0, 0.20, 0.35):
    v = central(w_bloc=wb); print(f"  W_BLOC={wb:<5}: {[round(x,1) for x in v]}  +1 NEW {v[0]*EXP['cases'][0]/7:.1f}")
for pp in (0.0, 0.25, 0.75, 1.0):
    v = central(pp=pp); print(f"  PP_SHRINK={pp:<5}: {[round(x,1) for x in v]}  +1 NEW {v[0]*EXP['cases'][0]/7:.1f}")
for l0 in (446.0, 442.0, 471.5, 461.3):
    v = central(l0=l0); print(f"  L0={l0:<6}: {[round(x,1) for x in v]}  +1 NEW {v[0]*EXP['cases'][0]/7:.1f}")
print("\n  deaths: rho sensitivity (central weekly cases held at the adopted path)")
DCN = 240.53/449.58
for tgt, phi in ((0.505,0.35),(0.510,0.40),(0.513,0.45),(0.520,0.50),(DCN,1.0)):
    rho = [tgt + (DCN-tgt)*phi**k for k in (1,2,3,4)]
    d = [c*r for c, r in zip(base, rho)]
    print(f"   target={tgt:.4f} phi={phi:.2f}: rho {[round(r,5) for r in rho]} -> weekly deaths "
          f"{[round(x,1) for x in d]}  +1 NEW {d[0]*EXP['deaths'][0]/7:.1f}")

print("\n=== 8. lambda_U sweep (spillover) ===")
A_, B_u = 1.770, 10745.44
XPOS = 1903.0
for name, a_, b_ in (("adopted", A_, B_u),
                     ("no Kenya transit", A_-0.5, B_u),
                     ("no Nigeria transit", A_-0.5, B_u),
                     ("neither transit", A_-1.0, B_u),
                     ("early_discount 0", 0.5+0.5+0.5, 10714.0),
                     ("early_discount 0.10", 0.5+0.10*9+0.5+0.5, 10714.0+0.10*1048)):
    lam = a_/b_
    for post in (0.85,):
        Lmb = lam*1.0*post*XPOS
        print(f"  {name:<22} lambda_U={lam:.6e}  Uganda +4 P(>=1)={1-math.exp(-Lmb):.3f}")
for post in (0.70, 0.85, 1.00):
    Lmb = (A_/B_u)*post*XPOS
    print(f"  posture_Uganda={post:.2f}: Uganda +4 P(>=1)={1-math.exp(-Lmb):.3f}")
