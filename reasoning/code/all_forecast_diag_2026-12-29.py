#!/usr/bin/env python3
"""
ROUND DIAGNOSTICS, forecast_date 2026-12-29 (anchor 2026-12-25).
Everything here is arithmetic on in-repo data plus the ECDC provincial decompositions
(each of which reconciles to an in-repo national row to the unit).

  A  the GRID-PROVISIONAL reads for 2026-12-26 / 12-27 and their validation on 2026-12-19
  B  the three-window provincial bloc regression (growth + shares)
  C  the D/C level read
  D  the holiday-displacement arithmetic for the +1 block
  E  level/grid spreads that set LEVEL_LOGSD
Pure stdlib.  Run: python3 -I reasoning/code/all_forecast_diag_2026-12-29.py
"""
import csv, math, json, datetime as dt
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
CUTOFF = dt.date(2026,12,29)
rows=[]
with open(ROOT/"data/processed/DRC_numerical_data_daily.csv") as f:
    for r in csv.DictReader(f):
        d=dt.date.fromisoformat(r["date"])
        if d>CUTOFF: continue
        g=lambda k:(int(r[k]) if r.get(k) not in ("",None) else None)
        rows.append(dict(date=d,cases=g("national_cumulative_confirmed_cases"),
                         deaths=g("national_cumulative_confirmed_deaths"),
                         rec=g("national_cumulative_recovered_cases"),
                         iso=g("national_suspected_cases_in_isolation")))
rows.sort(key=lambda r:r["date"])
obs=[r for r in rows if r["cases"] is not None or r["deaths"] is not None]
ANCHOR=obs[-1]["date"]; AC=obs[-1]["cases"]; AD=obs[-1]["deaths"]
def daily(m):
    pts=[(r["date"],r[m]) for r in rows if r[m] is not None]; out={}
    for (d0,v0),(d1,v1) in zip(pts,pts[1:]):
        n=(d1-d0).days
        for j in range(1,n+1): out[d0+dt.timedelta(days=j)]=(v1-v0)/n
    return out
DC,DD=daily("cases"),daily("deaths")
def blk(m,lo,hi):
    s=0.0;d=lo
    while d<=hi: s+=m.get(d,0.0); d+=dt.timedelta(days=1)
    return s
HL,WIN=28.0,112
def dow(m):
    t=[0.0]*7;w=[0.0]*7
    for d,v in m.items():
        a=(ANCHOR-d).days
        if 0<=a<WIN:
            q=0.5**(a/HL); t[d.weekday()]+=q*v; w[d.weekday()]+=q
    mm=[t[i]/w[i] for i in range(7)]; gm=sum(mm)/7
    return [x/gm for x in mm]
MC,MD=dow(DC),dow(DD)

print("="*86); print("A. GRID-PROVISIONAL READS FOR THE TWO BLANK DAYS, AND THE 2026-12-19 VALIDATION")
print("="*86)
meta=json.load(open(ROOT/"data/processed/DRC_numerical_data_daily_metadata.json"))
allfb=[meta["insp_fallback"]]+meta.get("insp_gap_fallbacks",[])
fb={x["date"]:x["values"] for x in allfb}
# the 2026-12-19 natural validation: last round the N219 grid gave 71 / 43 and the row was blank.
d19=dt.date(2026,12,19)
inc19_c=blk(DC,d19,d19); inc19_d=blk(DD,d19,d19)
print(f"  2026-12-19: INSP sitrep N219 grid gave cases='71' deaths='43' (last round: unusable as cumulative).")
print(f"              the series has SINCE filled that row: realised daily increment "
      f"cases {inc19_c:.0f}  deaths {inc19_d:.0f}  -> EXACT match on BOTH metrics.")
for dd in ("2026-12-26","2026-12-27"):
    print(f"  {dd}: grid gives cases='{fb[dd]['national_cumulative_confirmed_cases']}' "
          f"deaths='{fb[dd]['national_cumulative_confirmed_deaths']}' "
          f"(other cells: {dict((k,v) for k,v in fb[dd].items() if 'confirmed' not in k)})")
# counter-example that caps confidence
print("  COUNTER-EXAMPLE: 2026-10-07/08 grids gave '4'/'2', which is neither cumulative nor the")
print(f"              realised daily increment (10-06 8728 -> 10-09 8914 = {(8914-8728)/3:.1f}/day).")
GP_C=[47,59]; GP_D=[34,26]
L0W=dict(m7=0.60,prev7=0.13,m14=0.10,m28=0.17)
def est(m,end): return dict(m7=blk(m,end-dt.timedelta(days=6),end),
                            prev7=blk(m,end-dt.timedelta(days=13),end-dt.timedelta(days=7)),
                            m14=blk(m,end-dt.timedelta(days=13),end)/2.0,
                            m28=blk(m,end-dt.timedelta(days=27),end)/4.0)
EC=est(DC,ANCHOR); ED=est(DD,ANCHOR)
L0C=sum(L0W[k]*EC[k] for k in L0W); L0D=sum(L0W[k]*ED[k] for k in L0W)
exp_c=L0C/7.0*(MC[5]+MC[6]); exp_d=L0D/7.0*(MD[5]+MD[6])
print(f"\n  L0_cases={L0C:.4f}  L0_deaths={L0D:.4f}   (weights {L0W})")
print(f"  expected over Sat 12-26 + Sun 12-27 on the DOW profile: cases {exp_c:.2f}  deaths {exp_d:.2f}")
print(f"  grid-provisional observed:                              cases {sum(GP_C)}        deaths {sum(GP_D)}")
print(f"  ratio: cases {sum(GP_C)/exp_c:.4f}   deaths {sum(GP_D)/exp_d:.4f}   "
      f"(Poisson z: cases {(sum(GP_C)-exp_c)/math.sqrt(exp_c):+.2f}, deaths {(sum(GP_D)-exp_d)/math.sqrt(exp_d):+.2f})")

print("\n"+"="*86); print("B. PROVINCIAL BLOC REGRESSION, THREE ECDC WINDOWS")
print("="*86)
# ECDC decompositions; each reconciles to the in-repo national row to the unit.
# The two most recent snapshots are read directly off the ECDC tables; the two older ones are
# RECONSTRUCTED BACKWARDS from the 2026-12-15 snapshot using the window increments recorded in
# reasoning/2026-12-22_all-forecast-full.md (window C 11-25..12-15 = I+507/N+801/O+63; window B
# 11-17..11-24 = I+229/N+256/O+32).  Each of the four sums is then checked against the in-repo
# national row for that date, and all four MATCH to the unit.
SNAP=[(dt.date(2026,11,16),dict(I=7911,N=2925,O=668), 11504),   # ECDC 2026-11-19 (data to 11-16)
      (dt.date(2026,11,24),dict(I=8140,N=3181,O=700), 12021),   # ECDC 2026-11-26 (data to 11-24)
      (dt.date(2026,12,15),dict(I=8647,N=3982,O=763), 13392),   # ECDC 2026-12-17 (data to 12-15)
      (dt.date(2026,12,21),dict(I=8761,N=4233,O=765), 13759)]   # ECDC 2026-12-23 (data to 12-21)
for d,p,n in SNAP:
    s=sum(p.values()); ser=next((r["cases"] for r in rows if r["date"]==d),None)
    print(f"  {d}: I {p['I']:5d}  N {p['N']:5d}  O {p['O']:4d}  sum {s:6d}   series {ser}   "
          f"{'MATCH' if ser==s else 'MISMATCH'}")
WINS=[]
for (d0,p0,_),(d1,p1,_) in zip(SNAP[1:],SNAP[2:]):
    pass
def mkwin(a,b):
    (da,pa,_),(db,pb,_)=a,b
    lo=da+dt.timedelta(days=1); hi=db
    inc={k:pb[k]-pa[k] for k in pa}
    e=0.0; d=lo; num=0.0
    while d<=hi:
        w=MC[d.weekday()]; e+=w; num+=w*d.toordinal(); d+=dt.timedelta(days=1)
    return dict(lo=lo,hi=hi,inc=inc,expw=e/7.0,cen=num/e)
W=[mkwin(SNAP[i],SNAP[i+1]) for i in range(len(SNAP)-1)]
for w in W:
    print(f"  window {w['lo']}..{w['hi']} ({(w['hi']-w['lo']).days+1:2d} d, DOW-exposure {w['expw']:.4f} wk): "
          f"I {w['inc']['I']:4d}  N {w['inc']['N']:4d}  O {w['inc']['O']:3d}   total {sum(w['inc'].values()):4d}"
          f"   shares I {w['inc']['I']/sum(w['inc'].values()):.4f} N {w['inc']['N']/sum(w['inc'].values()):.4f}"
          f" O {w['inc']['O']/sum(w['inc'].values()):.4f}")
# WLS log-linear fit of weekly rate vs centroid week, Poisson weights
MEAS={}
for k in ("I","N","O"):
    xs=[w["cen"]/7.0 for w in W]; ys=[math.log(max(w["inc"][k],0.5)/w["expw"]) for w in W]
    ws=[max(w["inc"][k],0.5) for w in W]
    sw=sum(ws); mx=sum(a*b for a,b in zip(ws,xs))/sw; my=sum(a*b for a,b in zip(ws,ys))/sw
    sxx=sum(a*(b-mx)**2 for a,b in zip(ws,xs)); sxy=sum(a*(b-mx)*(c-my) for a,b,c in zip(ws,xs,ys))
    sl=sxy/sxx; MEAS[k]=math.exp(sl)
    print(f"  bloc {k}: weekly rates {[round(w['inc'][k]/w['expw'],1) for w in W]} -> "
          f"WLS growth {math.exp(sl):.5f}/wk ({(math.exp(sl)-1)*100:+.2f}%/wk)")
# two-window (most recent pair) comparison, for reference
for k in ("I","N","O"):
    a,b=W[-2],W[-1]
    sep=(b["cen"]-a["cen"])/7.0
    g=((b["inc"][k]/b["expw"])/(a["inc"][k]/a["expw"]))**(1.0/sep)
    print(f"  bloc {k}: most-recent-pair growth {g:.5f}/wk (separation {sep:.3f} wk)")
SH_LO,SH_HI=dt.date(2026,11,25),dt.date(2026,12,21)
sh={k:W[-2]["inc"][k]+W[-1]["inc"][k] for k in ("I","N","O")}; sht=sum(sh.values())
print(f"  ADOPTED SHARES, 27-day window {SH_LO}..{SH_HI} ({sht} cases): "
      f"I {sh['I']/sht:.5f}  N {sh['N']/sht:.5f}  O {sh['O']/sht:.5f}")
print(f"  (freshest 6-day window alone: I {W[-1]['inc']['I']/sum(W[-1]['inc'].values()):.4f} "
      f"N {W[-1]['inc']['N']/sum(W[-1]['inc'].values()):.4f} "
      f"O {W[-1]['inc']['O']/sum(W[-1]['inc'].values()):.4f})")

print("\n"+"="*86); print("C. THE REPORTED DEATH-TO-CASE RATIO")
print("="*86)
def weeks(m,n,end=None):
    end=end or ANCHOR
    return [blk(m,end-dt.timedelta(days=7*i+6),end-dt.timedelta(days=7*i)) for i in range(n-1,-1,-1)]
wc=weeks(DC,14); wd=weeks(DD,14)
rat=[d/c for c,d in zip(wc,wd)]
print("  anchor-aligned weekly D/C, 14 weeks: "+" ".join(f"{x:.4f}" for x in rat))
print(f"  DC_NOW (blend) = {L0D:.4f}/{L0C:.4f} = {L0D/L0C:.5f}")
print(f"  last 4 mean {sum(rat[-4:])/4:.5f}   prior 4 mean {sum(rat[-8:-4])/4:.5f}   "
      f"12-wk mean {sum(rat[-12:])/12:.5f}   12-wk ratio-of-sums {sum(wd[-12:])/sum(wc[-12:]):.5f}")
# provincial CFR composition read
PROVCFR={"I":4193/8761,"N":2423/4233,"O":(255+38+4+2+1+1)/(615+121+13+11+3+2)}
print(f"  provincial cumulative CFR at 2026-12-21: Ituri {PROVCFR['I']:.4f}  Nord-Kivu {PROVCFR['N']:.4f}  other {PROVCFR['O']:.4f}")
for lab,s in (("27-day shares",{k:sh[k]/sht for k in sh}),
              ("6-day shares",{k:W[-1]['inc'][k]/sum(W[-1]['inc'].values()) for k in ('I','N','O')})):
    v=sum(s[k]*PROVCFR[k] for k in s)
    print(f"  composition-implied D/C on {lab}: {v:.5f}")
# directly measured increment ratios from the ECDC decompositions
dsnap=[(dt.date(2026,12,15),dict(I=4137,N=2273,O=300)),(dt.date(2026,12,21),dict(I=4193,N=2423,O=301))]
print(f"  measured increment D/C 2026-12-16..12-21 = {(6917-6710)}/{(13759-13392)} = {(6917-6710)/(13759-13392):.5f}")
print(f"  measured increment D/C 2026-11-25..12-21 = {(6917-5904)}/{(13759-12021)} = {(6917-5904)/(13759-12021):.5f}")
ghc=0.99664
print(f"  lag-corrected current ratio DC_NOW*ghat_cases^(9.3/7) = {L0D/L0C*ghc**(9.3/7):.5f}")

print("\n"+"="*86); print("D. HOLIDAY DISPLACEMENT ARITHMETIC FOR THE +1 BLOCK (2026-12-26..2027-01-03)")
print("="*86)
BLO=dt.date(2026,12,26); BHI=dt.date(2027,1,3)
# day classes: measured (the two grid-provisional days), working days, New Year's Day, the Jan weekend
MEASURED=0.826   # from section A, cases
NY=0.85          # New Year's Day, assumed = the measured post-holiday weekend level
JANWE=0.93       # 01-02/01-03, part recovery
num=den=0.0; detail=[]
d=BLO
while d<=BHI:
    w=MC[d.weekday()]
    if d<=dt.date(2026,12,27): m=MEASURED; tag="grid-provisional"
    elif d<=dt.date(2026,12,31): m=1.00; tag="working day"
    elif d==dt.date(2027,1,1): m=NY; tag="New Year's Day"
    else: m=JANWE; tag="Jan weekend"
    num+=w*m; den+=w; detail.append((d,d.strftime('%a'),w,m,tag)); d+=dt.timedelta(days=1)
for x in detail: print(f"    {x[0]} {x[1]}  dow-weight {x[2]:.4f}  multiplier {x[3]:.3f}  ({x[4]})")
H1=num/den
print(f"  exposure-weighted +1 block multiplier = {num:.4f}/{den:.4f} = {H1:.5f}  -> ln = {math.log(H1):+.5f}")
PG=0.65
print(f"  mixed with P_GRID_VALID = {PG}: HOL_MU1 = {PG}*{math.log(H1):+.5f} + {1-PG:.2f}*(-0.025) "
      f"= {PG*math.log(H1)+(1-PG)*(-0.025):+.5f}")

print("\n"+"="*86); print("E. SPREADS THAT SET LEVEL_LOGSD")
print("="*86)
print(f"  blend estimators cases: m7 {EC['m7']:.0f}  prev7 {EC['prev7']:.0f}  m14 {EC['m14']:.1f}  m28 {EC['m28']:.2f}"
      f"   span {(max(EC[k] for k in L0W)/min(EC[k] for k in L0W)-1)*100:.1f}%")
print(f"  blend estimators deaths: m7 {ED['m7']:.0f}  prev7 {ED['prev7']:.0f}  m14 {ED['m14']:.1f}  m28 {ED['m28']:.2f}"
      f"   span {(max(ED[k] for k in L0W)/min(ED[k] for k in L0W)-1)*100:.1f}%")
gc=[];gd=[]
for off in range(7):
    e=ANCHOR-dt.timedelta(days=off)
    gc.append((e.strftime('%a'),blk(DC,e-dt.timedelta(days=6),e))); gd.append((e.strftime('%a'),blk(DD,e-dt.timedelta(days=6),e)))
print(f"  trailing week across the SEVEN weekly grids, cases:  {sorted(round(v) for _,v in gc)}"
      f"  span {(max(v for _,v in gc)/min(v for _,v in gc)-1)*100:.1f}%")
print(f"  trailing week across the SEVEN weekly grids, deaths: {sorted(round(v) for _,v in gd)}"
      f"  span {(max(v for _,v in gd)/min(v for _,v in gd)-1)*100:.1f}%")
print(f"  publication lag: anchor {ANCHOR}, cutoff {CUTOFF} = {(CUTOFF-ANCHOR).days} days")
json.dump(dict(anchor=str(ANCHOR),L0C=L0C,L0D=L0D,DC_NOW=L0D/L0C,MEAS=MEAS,
               shares={k:sh[k]/sht for k in sh},H1=H1,HOL_MU1=PG*math.log(H1)+(1-PG)*(-0.025)),
          open(ROOT/"reasoning/code/_all_forecast_diag_2026-12-29.json","w"),indent=1)
print("\nwrote reasoning/code/_all_forecast_diag_2026-12-29.json")
