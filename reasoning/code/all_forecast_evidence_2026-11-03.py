#!/usr/bin/env python3
"""Evidence screen for forecast_date 2026-11-03 (cutoff 2026-11-03T00:00Z).
Stdlib only. Run: python3 -I reasoning/code/all_forecast_evidence_2026-11-03.py
"""
import csv, math, datetime as dt
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
CUTOFF = dt.date(2026,11,3); FD = dt.date(2026,11,3)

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
print("rows<=cutoff:",len(rows),"first",rows[0]["date"],"last",rows[-1]["date"])
obs=[r for r in rows if r["cases"] is not None or r["deaths"] is not None]
A=obs[-1]
print("ANCHOR",A["date"],A["date"].strftime("%A"),"cases",A["cases"],"deaths",A["deaths"],"rec",A["rec"],"iso",A["iso"])
# blanks
print("blank rows:",[(r['date'].isoformat(),r['cases'],r['deaths']) for r in rows if r['cases'] is None or r['deaths'] is None])
# monotonicity
for m in ("cases","deaths"):
    pts=[(r["date"],r[m]) for r in rows if r[m] is not None]
    bad=[(a[0],b[0]) for a,b in zip(pts,pts[1:]) if b[1]<a[1]]
    print(f"monotonicity {m}: violations={len(bad)} {bad[:5]}")

ANCHOR=A["date"]
def daily(metric):
    pts=[(r["date"],r[metric]) for r in rows if r[metric] is not None]
    out={}
    for (d0,v0),(d1,v1) in zip(pts,pts[1:]):
        n=(d1-d0).days
        for j in range(1,n+1): out[d0+dt.timedelta(days=j)]=(v1-v0)/n
    return out
DC,DD=daily("cases"),daily("deaths")
DOW_WIN=70
def dow_mult(dm):
    tot=[0.0]*7;cnt=[0]*7
    for d,v in dm.items():
        if ANCHOR-dt.timedelta(days=DOW_WIN-1)<=d<=ANCHOR: tot[d.weekday()]+=v;cnt[d.weekday()]+=1
    m=[tot[i]/cnt[i] for i in range(7)];gm=sum(m)/7
    return [x/gm for x in m]
MC,MD=dow_mult(DC),dow_mult(DD)
names="Mon Tue Wed Thu Fri Sat Sun".split()
print("DOW cases ", " ".join(f"{names[i]} {MC[i]:.4f}" for i in range(7)))
print("DOW deaths", " ".join(f"{names[i]} {MD[i]:.4f}" for i in range(7)))
def blk(dm,lo,hi):
    s=0.0;d=lo
    while d<=hi: s+=dm[d];d+=dt.timedelta(days=1)
    return s
def expo(mult,lo,hi):
    s=0.0;d=lo
    while d<=hi: s+=mult[d.weekday()];d+=dt.timedelta(days=1)
    return s
def we(dm,mult,lo,hi): return blk(dm,lo,hi)*7.0/expo(mult,lo,hi)

# weekly Sunday series
print("\nweek-ending series (Mon..Sun):")
we_end=dt.date(2026,8,2)
prev_c=prev_d=None
while we_end<=dt.date(2026,10,25):
    lo=we_end-dt.timedelta(days=6)
    c=blk(DC,lo,we_end);d=blk(DD,lo,we_end)
    rc=f"{c/prev_c:.3f}" if prev_c else "-"; rd=f"{d/prev_d:.3f}" if prev_d else "-"
    print(f"  {we_end} cases {c:7.1f} ({rc})  deaths {d:7.1f} ({rd})  D/C {d/c:.4f}")
    prev_c,prev_d=c,d; we_end+=dt.timedelta(days=7)
# partial current week 10-26..10-31
COH_LO=dt.date(2026,10,26)
pc=blk(DC,COH_LO,ANCHOR); pd_=blk(DD,COH_LO,ANCHOR)
ec=expo(MC,COH_LO,ANCHOR); ed=expo(MD,COH_LO,ANCHOR)
print(f"  2026-11-01 PARTIAL (6d {COH_LO}..{ANCHOR}) cases raw {pc:.0f} expo {ec:.4f} -> wk-equiv {pc*7/ec:7.1f} "
      f"(ratio {pc*7/ec/blk(DC,dt.date(2026,10,19),dt.date(2026,10,25)):.3f})")
print(f"                                            deaths raw {pd_:.0f} expo {ed:.4f} -> wk-equiv {pd_*7/ed:7.1f} "
      f"(ratio {pd_*7/ed/blk(DD,dt.date(2026,10,19),dt.date(2026,10,25)):.3f})  D/C {(pd_*7/ed)/(pc*7/ec):.4f}")

# daily increments last 21 days
print("\ndaily increments (last 21 days to anchor):")
d=ANCHOR-dt.timedelta(days=20)
while d<=ANCHOR:
    print(f"  {d} {d.strftime('%a')} cases {DC[d]:6.1f}  deaths {DD[d]:6.1f}")
    d+=dt.timedelta(days=1)
# spike screen
print("\nspike screen (increment > 3x trailing-14 median), last 60 d:")
import statistics
for m,dm in (("cases",DC),("deaths",DD)):
    d=ANCHOR-dt.timedelta(days=59); n=0
    while d<=ANCHOR:
        hist=[dm[d-dt.timedelta(days=j)] for j in range(1,15) if (d-dt.timedelta(days=j)) in dm]
        if hist and dm[d]>3*statistics.median(hist): print("   ",m,d,dm[d],"med",statistics.median(hist)); n+=1
        d+=dt.timedelta(days=1)
    print(f"   {m}: {n} spikes")

# horizons
def sundays_after(d,n):
    out=[];x=d+dt.timedelta(days=1)
    while len(out)<n:
        if x.weekday()==6: out.append(x)
        x+=dt.timedelta(days=1)
    return out
HOR=sundays_after(FD,4); DFA=[(h-ANCHOR).days for h in HOR]
CWE=FD-dt.timedelta(days=(FD.weekday()+1)%7)
BLO=[ANCHOR+dt.timedelta(days=1)]+[h+dt.timedelta(days=1) for h in HOR[:-1]]
print("\nHORIZONS",[str(h) for h in HOR],"DFA",DFA,"current_week_ending",CWE)
EXPC=[expo(MC,lo,h) for lo,h in zip(BLO,HOR)]; EXPD=[expo(MD,lo,h) for lo,h in zip(BLO,HOR)]
print("block exposure cases ",["%.4f"%x for x in EXPC])
print("block exposure deaths",["%.4f"%x for x in EXPD])

# level estimators
LW_LO,LW_HI=dt.date(2026,10,19),dt.date(2026,10,25)
for name,dm,mult in (("cases",DC,MC),("deaths",DD,MD)):
    e=dict(cohort=we(dm,mult,COH_LO,ANCHOR), lastwk=blk(dm,LW_LO,LW_HI),
           m14=we(dm,mult,ANCHOR-dt.timedelta(days=13),ANCHOR),
           m28=we(dm,mult,ANCHOR-dt.timedelta(days=27),ANCHOR),
           m7=we(dm,mult,ANCHOR-dt.timedelta(days=6),ANCHOR))
    print(f"{name} estimators: "+"  ".join(f"{k}={v:.1f}" for k,v in e.items()))

# ghat
def week_levels(dm,mult,n):
    out=[];end=LW_HI
    for i in range(n-1,0,-1):
        hi=end-dt.timedelta(days=7*(i-1));lo=hi-dt.timedelta(days=6)
        out.append(blk(dm,lo,hi))
    out.append(we(dm,mult,COH_LO,ANCHOR));return out
PEAK=dt.date(2026,8,16)
def ghat(dm,mult):
    w=week_levels(dm,mult,9);e={}
    e["r7_7"]=w[-1]/w[-2]
    e["w2"]=((w[-1]+w[-2])/(w[-3]+w[-4]))**0.5
    e["w3"]=((w[-1]+w[-2]+w[-3])/(w[-4]+w[-5]+w[-6]))**(1/3)
    e["w4"]=((w[-1]+w[-2]+w[-3]+w[-4])/(w[-5]+w[-6]+w[-7]+w[-8]))**0.25
    peak=blk(dm,PEAK-dt.timedelta(days=6),PEAK); nwk=(CWE-PEAK).days/7
    e["postpeak"]=(w[-1]/peak)**(1/nwk)
    for tag,k in (("reg4",4),("reg6",6)):
        ys=[math.log(v) for v in w[-k:]];xs=list(range(k))
        mx=sum(xs)/k;my=sum(ys)/k
        sxx=sum((x-mx)**2 for x in xs);sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
        e[tag]=math.exp(sxy/sxx)
    return sum(e.values())/len(e),e,w
for name,dm,mult in (("cases",DC,MC),("deaths",DD,MD)):
    g,e,w=ghat(dm,mult)
    print(f"ghat {name} = {g:.5f}  "+" ".join(f"{k}={v:.4f}" for k,v in e.items()))
    print(f"   weekly levels {[round(x,1) for x in w]}")

# confirmation yield
print("\nconfirmation yield per isolation-day:")
isod={r['date']:r['iso'] for r in rows if r['iso'] is not None}
for end in [dt.date(2026,9,20),dt.date(2026,9,27),dt.date(2026,10,4),dt.date(2026,10,11),
            dt.date(2026,10,18),dt.date(2026,10,25)]:
    lo=end-dt.timedelta(days=6)
    iso=[isod[lo+dt.timedelta(days=i)] for i in range(7) if (lo+dt.timedelta(days=i)) in isod]
    c=blk(DC,lo,end); mi=sum(iso)/len(iso)
    print(f"  w/e {end} cases {c:6.1f} mean-iso {mi:7.1f} yield {c/(7*mi):.4f}")
lo=COH_LO
iso=[isod[lo+dt.timedelta(days=i)] for i in range(6) if (lo+dt.timedelta(days=i)) in isod]
print(f"  partial 10-26..10-31 cases(wk-eq) {pc*7/ec:6.1f} mean-iso {sum(iso)/len(iso):7.1f} "
      f"yield {(pc*7/ec)/(7*sum(iso)/len(iso)):.4f}")

# resolution accounting
print("\nresolutions (deaths + recoveries) per week:")
recd={r['date']:r['rec'] for r in rows if r['rec'] is not None}
for end in [dt.date(2026,10,4),dt.date(2026,10,11),dt.date(2026,10,18),dt.date(2026,10,25)]:
    lo=end-dt.timedelta(days=7)
    dr=recd[end]-recd[lo]; dd=blk(DD,lo+dt.timedelta(days=1),end)
    print(f"  w/e {end} deaths {dd:6.1f} recov {dr:6.1f} resolutions {dd+dr:7.1f} death-share {dd/(dd+dr):.4f}")
dr=recd[ANCHOR]-recd[dt.date(2026,10,25)]
print(f"  partial 10-26..10-31 deaths {pd_:.0f} recov {dr} resolutions {pd_+dr:.0f} death-share {pd_/(pd_+dr):.4f}")

# ---- BACKTEST of the 2026-10-27 round ----
print("\n==== BACKTEST of 2026-10-27 round (+1 = 2026-11-01, block 10-25..11-01) ====")
pub={"cases":dict(med=551,lo90=398,hi90=769,logsd=(math.log(769)-math.log(398))/3.28971),
     "deaths":dict(med=305,lo90=201,hi90=460,logsd=(math.log(460)-math.log(201))/3.28971)}
pblo=dt.date(2026,10,25); pbhi=dt.date(2026,11,1)
for m,dm,mult in (("cases",DC,MC),("deaths",DD,MD)):
    obs_=blk(dm,pblo,ANCHOR)                 # 10-25..10-31 observed part
    e_obs=expo(mult,pblo,ANCHOR); e_full=expo(mult,pblo,pbhi)
    scaled=obs_*e_full/e_obs
    err=math.log(scaled/pub[m]["med"])
    print(f"  {m}: observed 7 of 8 days = {obs_:.0f} (expo {e_obs:.4f}); full-block expo {e_full:.4f}; "
          f"DOW-scaled realised {scaled:.1f}; published median {pub[m]['med']}; log err {err:+.4f}; "
          f"published log-sd {pub[m]['logsd']:.3f}; sigma miss {err/pub[m]['logsd']:+.2f}; "
          f"90% band [{pub[m]['lo90']},{pub[m]['hi90']}] contains {'YES' if pub[m]['lo90']<=scaled<=pub[m]['hi90'] else 'NO'}")
# realised D/C on the observed part
print(f"  realised D/C over 10-25..10-31: {blk(DD,pblo,ANCHOR)/blk(DC,pblo,ANCHOR):.4f}  "
      f"(prior round's rho_1 forecast was 0.5457)")

# ---------------- ADDENDUM: Saturday-ending week diagnostics ----------------
print("\n==== ADDENDUM: Sat-ending week diagnostics (anchor-aligned) ====")
recd={r['date']:r['rec'] for r in rows if r['rec'] is not None}
isod={r['date']:r['iso'] for r in rows if r['iso'] is not None}
for i in (3,2,1,0):
    hi=ANCHOR-dt.timedelta(days=7*i); lo=hi-dt.timedelta(days=6)
    c=blk(DC,lo,hi); dd=blk(DD,lo,hi)
    iso=[isod[lo+dt.timedelta(days=j)] for j in range(7) if (lo+dt.timedelta(days=j)) in isod]
    mi=sum(iso)/len(iso)
    dr=recd[hi]-recd[lo-dt.timedelta(days=1)]
    print(f"  {lo}..{hi}  cases {c:6.1f} deaths {dd:6.1f} D/C {dd/c:.4f} | mean-iso {mi:7.1f} "
          f"yield {c/(7*mi):.4f} | recov {dr:5.0f} resolutions {dd+dr:6.1f} death-share {dd/(dd+dr):.4f}")
print("\n  provincial decomposition, 2026-10-25..10-31 (INSP SitRep n.170 minus n.163):")
prov24={'Ituri':(7179,3355),'Nord-Kivu':(2251,1262),'Haut-Uele':(436,190),'Tshopo':(77,27),
        'Bas-Uele':(13,4),'Sud-Kivu':(3,1),'Nord-Ubangi':(3,1),'Sud-Ubangi':(2,1)}
prov31={'Ituri':(7412,3483),'Nord-Kivu':(2479,1382),'Haut-Uele':(460,204),'Tshopo':(92,27),
        'Bas-Uele':(13,4),'Sud-Kivu':(3,1),'Nord-Ubangi':(6,1),'Sud-Ubangi':(2,1)}
tc=td=0
for p in prov31:
    dc_=prov31[p][0]-prov24[p][0]; dd_=prov31[p][1]-prov24[p][1]; tc+=dc_; td+=dd_
    if dc_ or dd_:
        print(f"    {p:12s} +{dc_:4d} cases  +{dd_:4d} deaths  share {dc_/503:6.2%}  incident D/C "
              f"{(dd_/dc_ if dc_ else float('nan')):.3f}")
print(f"    TOTAL        +{tc} cases  +{td} deaths   (repo 7-day increments: "
      f"{blk(DC,ANCHOR-dt.timedelta(days=6),ANCHOR):.0f} / {blk(DD,ANCHOR-dt.timedelta(days=6),ANCHOR):.0f})")
print(f"    sums: 10-24 {sum(v[0] for v in prov24.values())}/{sum(v[1] for v in prov24.values())}  "
      f"10-31 {sum(v[0] for v in prov31.values())}/{sum(v[1] for v in prov31.values())}")
pw={'Ituri':255.5,'Nord-Kivu':194.8,'other':30.3}   # 10-18..10-24 (6 d) scaled x7/6
cw={'Ituri':233,'Nord-Kivu':228,'other':42}
for p in pw: print(f"    bloc weekly ratio {p:10s} {cw[p]/pw[p]:.4f}  (prev wk-equiv {pw[p]}, now {cw[p]})")
