#!/usr/bin/env python3
"""Re-derives every cross-deliverable number quoted in reasoning/2026-12-01_all-forecast-full.md
from the PUBLISHED CSVs, and runs clean one-parameter sensitivity sweeps on the central
mechanism (mechanism arithmetic only, so each sweep isolates the choice).
Run: python3 -I reasoning/code/all_forecast_trace_2026-12-01.py"""
import csv, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
FD = "2026-12-01"
ANCHOR = {"cases": 12366, "deaths": 6082}

def load(p):
    with open(ROOT/p) as f:
        return list(csv.DictReader(f))

N = {(r["metric"], r["type"], r["horizon"]): r for r in load(f"forecasts/all/numbers/{FD}_full.csv")}
T = {(r["metric"], r["event"], r["horizon"]): float(r["probability"])
     for r in load(f"forecasts/all/turning_points/{FD}_full.csv")}
S = {(r["neighbour_country"], r["event"], r["horizon"]): float(r["probability"])
     for r in load(f"forecasts/all/spread/{FD}_full.csv")}
U = {(r["metric"], r["quantity"]): r for r in load(f"forecasts/all/underreporting/{FD}_full.csv")}
L = {(r["metric"], r["quantity"], r["horizon"]): r
     for r in load(f"forecasts/all/future_underreporting/{FD}_full.csv")}
H = ["+1", "+2", "+3", "+4"]

# ---- adopted mechanism constants (as printed by the generator TRACE) ------------------
L0_C, L0_D   = 471.66, 246.15
DC_NOW       = 0.52187
PP_BIAS      = [-0.02908, -0.04680, -0.06099, -0.08545]
S_I, S_N, S_O = 0.4429, 0.4952, 0.0619
MEAS         = dict(I=0.8837, N=1.2036, O=0.6618)
GH_C, GH_D   = 1.004912, 1.005488

def central(w_bloc=0.12, shrink=0.50, smain=0.20, soth=0.10,
            dct=0.513, phi=0.45, l0=L0_C):
    gI = 1 + smain*(MEAS["I"]-1); gN = 1 + smain*(MEAS["N"]-1); gO = 1 + soth*(MEAS["O"]-1)
    out_c, out_d = [], []
    for k in (1,2,3,4):
        R = S_I*gI**k + S_N*gN**k + S_O*gO**k
        c = l0*(R**w_bloc)*math.exp(shrink*PP_BIAS[k-1])
        rho = dct + (DC_NOW-dct)*phi**k
        out_c.append(c); out_d.append(c*rho)
    return out_c, out_d

print("="*86)
print("A. CENTRAL MECHANISM PATH AND ITS SENSITIVITIES (weekly-equivalent = NEW, blocks are whole weeks)")
base_c, base_d = central()
print(f"  adopted                         cases {[round(x,2) for x in base_c]}  deaths {[round(x,2) for x in base_d]}")
for wb in (0.0, 0.08, 0.12, 0.20, 0.35):
    c,_ = central(w_bloc=wb)
    print(f"  W_BLOC={wb:<5}                     cases {[round(x,2) for x in c]}   (+1 {100*(c[0]/base_c[0]-1):+.2f}%, +4 {100*(c[3]/base_c[3]-1):+.2f}%)")
for sh in (0.0, 0.25, 0.50, 0.75, 1.0):
    c,_ = central(shrink=sh)
    print(f"  POSTPEAK_SHRINK={sh:<5}            cases {[round(x,2) for x in c]}   (+1 {100*(c[0]/base_c[0]-1):+.2f}%, +4 {100*(c[3]/base_c[3]-1):+.2f}%)")
for nm, l0 in (("m7 480.0", 480.0), ("prev7 454.0", 454.0), ("m14 467.0", 467.0),
               ("m28 458.5", 458.5), ("adopted blend 471.66", L0_C)):
    c,_ = central(l0=l0)
    print(f"  L0={nm:<22} cases {[round(x,2) for x in c]}")
print("  deaths side (central case path held fixed):")
for dct, phi in ((0.500,0.45),(0.505,0.45),(0.513,0.45),(0.520,0.45),(0.52187,1.0)):
    _,d = central(dct=dct, phi=phi)
    rho = [dct + (DC_NOW-dct)*phi**k for k in (1,2,3,4)]
    print(f"    dc_target={dct:.5f} phi={phi:.2f}  rho {[round(x,5) for x in rho]}  deaths {[round(x,1) for x in d]}"
          f"  (+1 {100*(d[0]/base_d[0]-1):+.2f}%)")

print("\n" + "="*86)
print("B. NUMBERS <-> the data (sanity checks with no model at all)")
for m, l0, last in (("cases", L0_C, 480), ("deaths", L0_D, 250)):
    med1 = int(N[(m,"new","+1")]["median"])
    print(f"  {m}: 'repeat the trailing week' = {last}; published +1 median = {med1} ({100*(med1/last-1):+.2f}%)")
    print(f"        adopted blend L0 = {l0}; published +1 median vs L0 = {100*(med1/l0-1):+.2f}%")
    med = [int(N[(m,"new",h)]["median"]) for h in H]
    print(f"        medians vs L0: " + "  ".join(f"{h} {100*(v/l0-1):+.2f}%" for h,v in zip(H,med)))
for m in ("cases","deaths"):
    a = ANCHOR[m]
    cum4 = int(N[(m,"cumulative","+4")]["median"])
    sum_med = a + sum(int(N[(m,"new",h)]["median"]) for h in H)
    print(f"  {m}: median cumulative +4 = {cum4}; anchor + sum of new medians = {sum_med}; "
          f"median-of-sum exceeds sum-of-medians by {cum4-sum_med} ({100*(cum4-sum_med)/(cum4-a):.1f}% of the increment)")
    print(f"        +1 identity: {a} + {N[(m,'new','+1')]['lo90']} = {int(N[(m,'new','+1')]['lo90'])+a} "
          f"vs published lo90 {N[(m,'cumulative','+1')]['lo90']}; "
          f"{a} + {N[(m,'new','+1')]['hi90']} = {int(N[(m,'new','+1')]['hi90'])+a} vs {N[(m,'cumulative','+1')]['hi90']}")
print("  flat-level robustness: a flat 471.66/week with NO drift and NO bloc term gives")
print(f"        cumulative +4 = {ANCHOR['cases']} + 4*471.66 = {ANCHOR['cases']+4*471.66:.0f} "
      f"against the published {N[('cases','cumulative','+4')]['median']} "
      f"({100*(int(N[('cases','cumulative','+4')]['median'])/(ANCHOR['cases']+4*471.66)-1):+.2f}%)")
print("  implied log-sd of weekly-equivalent NEW (90% range / 3.28971):")
for m in ("cases","deaths"):
    sd = [(math.log(int(N[(m,'new',h)]['hi90']))-math.log(int(N[(m,'new',h)]['lo90'])))/3.28971 for h in H]
    print(f"    {m}: " + "  ".join(f"{h} {v:.4f}" for h,v in zip(H,sd)))
print("  reported death-to-case ratio of the published medians:")
print("    " + "  ".join(f"{h} {int(N[('deaths','new',h)]['median'])/int(N[('cases','new',h)]['median']):.4f}" for h in H)
      + f"   (anchor week 0.52083, blended DC_NOW {DC_NOW}, 12-wk mean 0.50302, composition-implied 0.51179)")
print(f"  cumulative reported CFR: anchor {ANCHOR['deaths']/ANCHOR['cases']:.5f} -> +4 "
      f"{int(N[('deaths','cumulative','+4')]['median'])/int(N[('cases','cumulative','+4')]['median']):.5f}")

print("\n" + "="*86)
print("C. NUMBERS -> TURNING POINTS (bars as NEW counts; blocks are whole weeks so bar == weekly level)")
P_, B_, U_ = math.log(1.075), 0.090, 0.040
for m, gh, l0 in (("cases", GH_C, L0_C), ("deaths", GH_D, L0_D)):
    print(f"  {m}: ghat={gh:.6f}  L0={l0}  branch A (ln ghat {math.log(gh):+.6f} <= {(P_-U_)/4:.6f})")
    for i,h in enumerate(H):
        k=i+1; mk=k*math.log(gh)
        pk=l0*math.exp(mk-B_*k); ct=l0*math.exp(min(mk+U_,P_)); rc=l0*math.exp(P_)
        print(f"    {h}: peak_decline if new < {pk:.1f} | continued/plateau {ct:.1f} | plateau/reaccel {rc:.1f}"
              f"   published: cont {T[(m,'continued_trend',h)]:.2f} plat {T[(m,'plateau',h)]:.2f} "
              f"peak {T[(m,'peak_decline',h)]:.2f} reac {T[(m,'reacceleration',h)]:.2f} "
              f"any {T[(m,'any_substantial_change',h)]:.2f}")

print("\n" + "="*86)
print("D. NUMBERS -> SPILLOVER exposure")
med_cum_new = [int(N[("cases","cumulative",h)]["median"]) - ANCHOR["cases"] for h in H]
print(f"  median cumulative NEW DRC confirmed cases over the four blocks: {med_cum_new}")
print(f"  (generator's own ensemble medians were [465, 933, 1403, 1868])")
print("  spillover, imported_case:")
for c in ["Uganda","South Sudan","Rwanda","Central African Republic","Republic of the Congo",
          "Burundi","Tanzania","Zambia","Angola","ANY_NEIGHBOUR"]:
    print(f"    {c:28s} " + " ".join(f"{h} {S[(c,'imported_case',h)]:.3f}" for h in H))
print("  spillover, local_transmission (+4 only): " +
      " ".join(f"{c}={S[(c,'local_transmission','+4')]:.3f}" for c in
               ["Uganda","South Sudan","Rwanda","ANY_NEIGHBOUR"]))
for ev in ("imported_case","local_transmission"):
    for h in H:
        nb=[c for c in S if c[1]==ev and c[2]==h and c[0]!="ANY_NEIGHBOUR"]
        mx=max(S[c] for c in nb); sm=min(1.0,sum(S[c] for c in nb))
        print(f"    ANY bound {ev} {h}: {mx:.3f} <= {S[('ANY_NEIGHBOUR',ev,h)]:.3f} <= {sm:.3f}")

print("\n" + "="*86)
print("E. UNDERREPORTING <-> NUMBERS <-> LATE REPORTING")
rc = float(U[("cases","reporting_rate")]["median"]); rd = float(U[("deaths","reporting_rate")]["median"])
print(f"  medians r_C={rc:.3f} r_D={rd:.3f}  ratio r_C/r_D={rc/rd:.4f}")
print(f"  reported cumulative CFR {ANCHOR['deaths']/ANCHOR['cases']:.5f} x {rc/rd:.4f} = implied TRUE cumulative CFR "
      f"{ANCHOR['deaths']/ANCHOR['cases']*rc/rd:.4f}  (BDBV historical band ~0.30-0.50)")
print(f"  implied TRUE weekly flows at the anchor: cases {L0_C/rc:.0f}/wk  deaths {L0_D/rd:.0f}/wk  "
      f"flow CFR {(L0_D/rd)/(L0_C/rc):.4f}")
for h in H:
    dcm = int(N[("deaths","new",h)]["median"])/int(N[("cases","new",h)]["median"])
    print(f"    {h}: reported D/C {dcm:.4f} x {rc/rd:.4f} = implied TRUE D/C of the flow {dcm*rc/rd:.4f}")
c4 = int(N[("cases","cumulative","+4")]["median"]); d4 = int(N[("deaths","cumulative","+4")]["median"])
print(f"  implied TRUE cumulative at +4: cases {c4/rc:.0f}  deaths {d4/rd:.0f}  CFR {(d4/rd)/(c4/rc):.4f}")
print("  late reporting x underreporting -- share of the COHORT's TRUE events reported by +k:")
for m, r_ in (("cases", rc), ("deaths", rd)):
    vals = [r_*(1.0-float(L[(m,"still_unreported_fraction",h)]["median"])) for h in H]
    print(f"    {m}: " + "  ".join(f"{h} {v:.3f}" for h,v in zip(H,vals))
          + f"   (ceiling = r_{m[0].upper()} = {r_:.3f}; never-reported share {1-r_:.3f})")
print("  late-reporting median identity (approximate, as specified):")
for m in ("cases","deaths"):
    u = float(L[(m,"unreported_this_week","0")]["median"])
    s = sum(float(L[(m,"late_report_fraction",h)]["median"]) for h in H) \
        + float(L[(m,"still_unreported_fraction","+4")]["median"])
    print(f"    {m}: unreported_this_week {u:.3f} vs sum(late)+still_+4 {s:.3f}  gap {abs(u-s):.3f}")
print(f"  metric difference at +1: deaths backfill "
      f"{float(L[('cases','still_unreported_fraction','+1')]['median'])/float(L[('deaths','still_unreported_fraction','+1')]['median']):.2f}x "
      f"faster than cases (still_+1 cases {L[('cases','still_unreported_fraction','+1')]['median']} vs "
      f"deaths {L[('deaths','still_unreported_fraction','+1')]['median']})")

print("\n" + "="*86)
print("F. SPILLOVER one-parameter sweeps on Uganda's +4 imported probability")
LAM_A_PARTS = dict(prior=0.5, early=0.03*9, kenya=0.5, nigeria=0.5)
LAM_B = 12366 - 1048 + 0.03*1048
EXPOSE4 = med_cum_new[3]
def ug4(a=None, b=LAM_B, posture=0.88, w=1.000):
    a = a if a is not None else sum(LAM_A_PARTS.values())
    return 1.0 - math.exp(-(a/b)*w*posture*EXPOSE4)
base = ug4()
print(f"  adopted (a={sum(LAM_A_PARTS.values()):.2f}, b={LAM_B:.2f}, posture 0.88, exposure {EXPOSE4}):"
      f" {base:.3f} at the MEAN rate; published {S[('Uganda','imported_case','+4')]:.3f}"
      f" (lower because 1-exp(-L) is concave and xi is mean-preserving)")
for nm, a in (("drop Kenya transit", sum(LAM_A_PARTS.values())-0.5),
              ("drop Nigeria transit", sum(LAM_A_PARTS.values())-0.5),
              ("drop both transits", sum(LAM_A_PARTS.values())-1.0),
              ("early_discount 0", 0.5+0.5+0.5),
              ("early_discount 0.10", 0.5+0.9+0.5+0.5)):
    print(f"  {nm:24s} -> {ug4(a=a):.3f}")
for po in (0.70, 0.85, 0.88, 1.00):
    print(f"  posture_Uganda {po:<5}        -> {ug4(posture=po):.3f}")
print("="*86)
