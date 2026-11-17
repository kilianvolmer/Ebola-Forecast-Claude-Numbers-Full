#!/usr/bin/env python3
"""
2026 BDBV outbreak - DR Congo.  EVIDENCE PASS for forecast_date 2026-11-17
(information cutoff 2026-11-17T00:00Z, anchor 2026-11-14).

Data-quality screen, weekly series on both alignments, DOW profile, level estimators +
blend-weight backtest, seven growth estimators per metric, D/C AR(1), confirmation-yield
and isolation-census accounting, lagged isolation->confirmation regression, and scoring of
the published 2026-11-10 round.  Writes reasoning/code/_evidence_2026-11-17.json.

Pure stdlib.  Run: python3 -I reasoning/code/all_forecast_evidence_2026-11-17.py
"""
import csv, math, json, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CUTOFF = dt.date(2026, 11, 17)
OUT = {}

rows = []
with open(ROOT / "data/processed/DRC_numerical_data_daily.csv") as f:
    for r in csv.DictReader(f):
        d = dt.date.fromisoformat(r["date"])
        if d > CUTOFF: continue
        def g(k):
            v = r.get(k, "")
            return int(v) if v not in ("", None) else None
        rows.append(dict(date=d, cases=g("national_cumulative_confirmed_cases"),
                         deaths=g("national_cumulative_confirmed_deaths"),
                         rec=g("national_cumulative_recovered_cases"),
                         iso=g("national_suspected_cases_in_isolation")))
rows.sort(key=lambda r: r["date"])
obs = [r for r in rows if r["cases"] is not None or r["deaths"] is not None]
ANCHOR = obs[-1]["date"]; AC = obs[-1]["cases"]; AD = obs[-1]["deaths"]
OUT["anchor"] = dict(date=str(ANCHOR), weekday=ANCHOR.strftime("%A"), cases=AC, deaths=AD,
                     recovered=obs[-1]["rec"], iso=obs[-1]["iso"], n_rows=len(rows))

# ---------- 1. data-quality screen ----------
viol = []
for key in ("cases", "deaths"):
    pts = [(r["date"], r[key]) for r in rows if r[key] is not None]
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        if v1 < v0: viol.append([key, str(d0), v0, str(d1), v1])
have = set(r["date"] for r in rows)
miss_days, blank_cells = [], []
d = ANCHOR - dt.timedelta(days=89)
while d <= ANCHOR:
    if d not in have: miss_days.append(str(d))
    d += dt.timedelta(days=1)
for r in rows:
    if r["date"] >= ANCHOR - dt.timedelta(days=89):
        if r["cases"] is None or r["deaths"] is None:
            blank_cells.append([str(r["date"]), r["cases"], r["deaths"]])
OUT["quality"] = dict(monotonicity_violations=viol, missing_days_90d=miss_days,
                      blank_cells_90d=blank_cells)

def daily(metric):
    pts = [(r["date"], r[metric]) for r in rows if r[metric] is not None]
    out = {}
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        n = (d1-d0).days
        for j in range(1, n+1): out[d0+dt.timedelta(days=j)] = (v1-v0)/n
    return out
DC, DD = daily("cases"), daily("deaths")
FIRST = min(DC)
def blk(m, lo, hi):
    s = 0.0; d = lo
    while d <= hi: s += m.get(d, 0.0); d += dt.timedelta(days=1)
    return s

# spike screen
spikes = []
for tag, m in (("cases", DC), ("deaths", DD)):
    ds = sorted(d for d in m if d >= ANCHOR - dt.timedelta(days=59))
    for d in ds:
        hist = sorted(m.get(d-dt.timedelta(days=j), 0.0) for j in range(1, 15))
        med = hist[6:8]; med = sum(med)/2
        if med > 0 and m[d] > 3*med: spikes.append([tag, str(d), m[d], med])
OUT["quality"]["spikes_60d"] = spikes

# ---------- 2. weekly series, both alignments ----------
def weekly(m, end, n):
    return [round(blk(m, end-dt.timedelta(days=7*i+6), end-dt.timedelta(days=7*i)), 4)
            for i in range(n-1, -1, -1)]
WK_C = weekly(DC, ANCHOR, 14); WK_D = weekly(DD, ANCHOR, 14)
WE = [str(ANCHOR-dt.timedelta(days=7*i)) for i in range(13, -1, -1)]
MONSUN_HI = dt.date(2026, 11, 15)
# last COMPLETE Mon-Sun week ending on or before the cutoff-1: 2026-11-08
MS_HI = dt.date(2026, 11, 8)
MS_C = weekly(DC, MS_HI, 12); MS_D = weekly(DD, MS_HI, 12)
OUT["weekly_sat"] = dict(week_ending=WE, cases=WK_C, deaths=WK_D,
                         dc=[round(d/c, 4) if c else None for c, d in zip(WK_C, WK_D)])
OUT["weekly_monsun"] = dict(last_end=str(MS_HI), cases=MS_C, deaths=MS_D)

# isolation / recovery accounting per Sat-week
iso_map = {r["date"]: r["iso"] for r in rows if r["iso"] is not None}
rec_pts = [(r["date"], r["rec"]) for r in rows if r["rec"] is not None]
rec_daily = {}
for (d0,v0),(d1,v1) in zip(rec_pts, rec_pts[1:]):
    n=(d1-d0).days
    for j in range(1,n+1): rec_daily[d0+dt.timedelta(days=j)]=(v1-v0)/n
acc = []
for i in range(7, -1, -1):
    hi = ANCHOR-dt.timedelta(days=7*i); lo = hi-dt.timedelta(days=6)
    iv = [iso_map[x] for x in iso_map if lo <= x <= hi]
    c = blk(DC, lo, hi); dd = blk(DD, lo, hi); rc = blk(rec_daily, lo, hi)
    isom = sum(iv)/len(iv) if iv else None
    acc.append(dict(we=str(hi), cases=round(c,1), deaths=round(dd,1), recov=round(rc,1),
                    iso_mean=round(isom,1) if isom else None, iso_n=len(iv),
                    yield_per_iso_day=round(c/(7*isom),5) if isom else None,
                    resolutions=round(dd+rc,1),
                    death_share_res=round(dd/(dd+rc),4) if (dd+rc)>0 else None))
OUT["accounting"] = acc
OUT["iso_daily_last21"] = {str(d): iso_map[d] for d in sorted(iso_map) if d >= ANCHOR-dt.timedelta(days=20)}

# lagged isolation -> confirmations (weekly, Sat-aligned)
lagres = {}
for lag in (0, 1, 2):
    xs, ys = [], []
    for i in range(12):
        hi = ANCHOR-dt.timedelta(days=7*i); lo = hi-dt.timedelta(days=6)
        hi2 = hi-dt.timedelta(days=7*lag); lo2 = hi2-dt.timedelta(days=6)
        iv = [iso_map[x] for x in iso_map if lo2 <= x <= hi2]
        if len(iv) < 5 or lo-dt.timedelta(days=7*lag) < FIRST: continue
        xs.append(math.log(sum(iv)/len(iv))); ys.append(math.log(blk(DC, lo, hi)))
    if len(xs) >= 6:
        n=len(xs); mx=sum(xs)/n; my=sum(ys)/n
        sxx=sum((x-mx)**2 for x in xs); sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
        syy=sum((y-my)**2 for y in ys)
        b=sxy/sxx; r2=(sxy**2)/(sxx*syy) if syy>0 else 0
        lagres[lag]=dict(n=n, slope=round(b,4), r2=round(r2,4))
OUT["iso_lag_regression"] = lagres

# ---------- 3. DOW profile ----------
DOW_HALFLIFE, DOW_WIN = 28.0, 112
def dow_mult(dmap):
    tot=[0.0]*7; wt=[0.0]*7
    for d,v in dmap.items():
        a=(ANCHOR-d).days
        if 0<=a<DOW_WIN:
            w=0.5**(a/DOW_HALFLIFE); tot[d.weekday()]+=w*v; wt[d.weekday()]+=w
    m=[tot[i]/wt[i] for i in range(7)]; gm=sum(m)/7
    return [x/gm for x in m]
MC, MD = dow_mult(DC), dow_mult(DD)
OUT["dow"] = dict(cases=[round(x,4) for x in MC], deaths=[round(x,4) for x in MD],
                  order="Mon..Sun")
def sundays_after(d,n):
    out=[]; x=d+dt.timedelta(days=1)
    while len(out)<n:
        if x.weekday()==6: out.append(x)
        x+=dt.timedelta(days=1)
    return out
HOR = sundays_after(dt.date(2026,11,17), 4)
BLOCK_LO = [ANCHOR+dt.timedelta(days=1)]+[h+dt.timedelta(days=1) for h in HOR[:-1]]
def expo(mult, lo, hi):
    s=0.0; d=lo
    while d<=hi: s+=mult[d.weekday()]; d+=dt.timedelta(days=1)
    return s
EXPC=[expo(MC,lo,h) for lo,h in zip(BLOCK_LO,HOR)]
EXPD=[expo(MD,lo,h) for lo,h in zip(BLOCK_LO,HOR)]
OUT["horizons"]=dict(dates=[str(h) for h in HOR], dfa=[(h-ANCHOR).days for h in HOR],
                     expo_cases=[round(x,5) for x in EXPC], expo_deaths=[round(x,5) for x in EXPD])

# ---------- 4. level estimators + blend backtest ----------
def estimators(m, end):
    return dict(m7=blk(m,end-dt.timedelta(days=6),end),
                prev7=blk(m,end-dt.timedelta(days=13),end-dt.timedelta(days=7)),
                m14=blk(m,end-dt.timedelta(days=13),end)/2.0,
                m28=blk(m,end-dt.timedelta(days=27),end)/4.0)
EST={m:estimators(d,ANCHOR) for m,d in (("cases",DC),("deaths",DD))}
# cross-checks
COHORT_LO = dt.date(2026,11,9)   # Monday of the current partial week
def wk_equiv(m, mult, lo, hi): return blk(m,lo,hi)*7.0/expo(mult,lo,hi)
EST["cases"]["cohort"]=wk_equiv(DC,MC,COHORT_LO,ANCHOR)
EST["deaths"]["cohort"]=wk_equiv(DD,MD,COHORT_LO,ANCHOR)
EST["cases"]["monsun"]=blk(DC,dt.date(2026,11,2),dt.date(2026,11,8))
EST["deaths"]["monsun"]=blk(DD,dt.date(2026,11,2),dt.date(2026,11,8))
OUT["estimators"]={m:{k:round(v,3) for k,v in EST[m].items()} for m in EST}

CAND = {"prior_0.46/0.16/0.14/0.24": dict(m7=0.46,prev7=0.16,m14=0.14,m28=0.24),
        "m7_only": dict(m7=1.0,prev7=0.0,m14=0.0,m28=0.0),
        "0.55/0.13/0.12/0.20": dict(m7=0.55,prev7=0.13,m14=0.12,m28=0.20),
        "0.70/0.10/0.05/0.15": dict(m7=0.70,prev7=0.10,m14=0.05,m28=0.15),
        "0.40/0.20/0.15/0.25": dict(m7=0.40,prev7=0.20,m14=0.15,m28=0.25),
        "m28_only": dict(m7=0.0,prev7=0.0,m14=0.0,m28=1.0)}
PEAK_WE = dt.date(2026,8,15)
def blend_bt(m, W, postpeak=False):
    res={}
    for k in (1,2,3,4):
        errs=[]
        o = PEAK_WE if postpeak else FIRST+dt.timedelta(days=27)
        while o <= ANCHOR:
            if o.weekday()==5 and o-dt.timedelta(days=27)>=FIRST:
                hi=o+dt.timedelta(days=7*k)
                if hi<=ANCHOR:
                    e=estimators(m,o); L=sum(W[t]*e[t] for t in W)
                    real=blk(m,hi-dt.timedelta(days=6),hi)
                    if L>0 and real>0: errs.append(math.log(real/L))
            o+=dt.timedelta(days=1)
        if errs:
            b=sum(errs)/len(errs); rms=math.sqrt(sum(x*x for x in errs)/len(errs))
            res[k]=dict(n=len(errs), bias=round(b,4), rms=round(rms,4))
    return res
OUT["blend_backtest"]={}
for name,W in CAND.items():
    OUT["blend_backtest"][name]=dict(
        cases_full=blend_bt(DC,W), cases_postpeak=blend_bt(DC,W,True),
        deaths_full=blend_bt(DD,W), deaths_postpeak=blend_bt(DD,W,True))

# ---------- 5. growth estimators ----------
def ghat(m, end=None):
    end=end or ANCHOR
    w=[blk(m,end-dt.timedelta(days=7*i+6),end-dt.timedelta(days=7*i)) for i in range(8,-1,-1)]
    e={}
    e["r7_7"]=w[-1]/w[-2]
    e["w2"]=((w[-1]+w[-2])/(w[-3]+w[-4]))**0.5
    e["w3"]=((w[-1]+w[-2]+w[-3])/(w[-4]+w[-5]+w[-6]))**(1/3)
    e["w4"]=((w[-1]+w[-2]+w[-3]+w[-4])/(w[-5]+w[-6]+w[-7]+w[-8]))**0.25
    peak=blk(m,PEAK_WE-dt.timedelta(days=6),PEAK_WE); nwk=(end-PEAK_WE).days/7
    if nwk > 0 and peak > 0:
        e["postpeak"]=(w[-1]/peak)**(1/nwk)
    for tag,k in (("reg4",4),("reg6",6)):
        ys=[math.log(v) for v in w[-k:]]; xs=list(range(k))
        mx=sum(xs)/k; my=sum(ys)/k
        sxx=sum((x-mx)**2 for x in xs); sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
        e[tag]=math.exp(sxy/sxx)
    return sum(e.values())/len(e), {k:round(v,5) for k,v in e.items()}
GC,EC=ghat(DC); GD,ED=ghat(DD)
GCms,_=ghat(DC,MS_HI); GDms,_=ghat(DD,MS_HI)
OUT["growth"]=dict(cases=dict(ghat=round(GC,5), est=EC, drop2low=None),
                   deaths=dict(ghat=round(GD,5), est=ED),
                   monsun=dict(cases=round(GCms,5), deaths=round(GDms,5)))
for tag,e in (("cases",EC),("deaths",ED)):
    v=sorted(e.values())[2:]
    OUT["growth"][tag]["drop2low"]=round(sum(v)/len(v),5)
GEN=15.4
OUT["growth"]["rt_proxy"]=dict(cases=round(GC**(GEN/7),4), deaths=round(GD**(GEN/7),4))
OUT["growth"]["halving_weeks"]=dict(
    cases=round(math.log(0.5)/math.log(GC),1) if GC<1 else None,
    deaths=round(math.log(0.5)/math.log(GD),1) if GD<1 else None)

# ---------- 6. D/C ratio AR(1) ----------
dcs=[d/c for c,d in zip(WK_C,WK_D) if c>0]
ln=[math.log(x) for x in dcs]
n=len(ln)-1
xs=ln[:-1]; ys=ln[1:]
mx=sum(xs)/n; my=sum(ys)/n
sxx=sum((x-mx)**2 for x in xs); sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
b=sxy/sxx; a=my-b*mx
resid=[y-(a+b*x) for x,y in zip(xs,ys)]
rsd=math.sqrt(sum(r*r for r in resid)/max(1,n-2))
OUT["dc_ar1"]=dict(beta=round(b,4), longrun=round(math.exp(a/(1-b)),4),
                   resid_logsd=round(rsd,4), n=n,
                   mean12=round(sum(dcs[-12:])/12,5),
                   ratio_of_sums12=round(sum(WK_D[-12:])/sum(WK_C[-12:]),5),
                   latest=round(dcs[-1],5))

# ---------- 7. phase-split regression (alpha test) ----------
def bt3(m):
    out={}
    for k in (1,2,3,4):
        xs=[]; ys=[]
        o=FIRST+dt.timedelta(days=62)
        while o<=ANCHOR:
            hi=o+dt.timedelta(days=7*k)
            if hi<=ANCHOR and o-dt.timedelta(days=62)>=FIRST:
                g,_=ghat(m,o)
                L=blk(m,o-dt.timedelta(days=6),o)
                real=blk(m,hi-dt.timedelta(days=6),hi)
                if g and L>0 and real>0:
                    xs.append(math.log(g)); ys.append(math.log(real/L)/k)
            o+=dt.timedelta(days=1)
        if len(xs)>20:
            nn=len(xs); mx=sum(xs)/nn; my=sum(ys)/nn
            sxx=sum((x-mx)**2 for x in xs); sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
            syy=sum((y-my)**2 for y in ys)
            sl=sxy/sxx; icpt=my-sl*mx; r2=(sxy**2)/(sxx*syy) if syy>0 else 0
            bins={"decline":[],"flat":[],"growth":[]}
            for x,y in zip(xs,ys):
                g=math.exp(x)
                bins["decline" if g<0.98 else ("growth" if g>1.02 else "flat")].append(math.exp(y))
            out[k]=dict(n=nn, slope=round(sl,4), intercept=round(icpt,4), r2=round(r2,4),
                        bins={t:(round(sum(v)/len(v),4) if v else None) for t,v in bins.items()})
    return out
OUT["phase_regression_cases"]=bt3(DC)

# ---------- 8. post-peak blend bias (for PP_DRIFT) ----------
def pp_bias(m, W):
    out=[]
    for k in (1,2,3,4):
        errs=[]; o=PEAK_WE
        while o<=ANCHOR:
            if o.weekday()==5 and o-dt.timedelta(days=27)>=FIRST:
                hi=o+dt.timedelta(days=7*k)
                if hi<=ANCHOR:
                    e=estimators(m,o); L=sum(W[t]*e[t] for t in W)
                    real=blk(m,hi-dt.timedelta(days=6),hi)
                    if L>0 and real>0: errs.append(math.log(real/L))
            o+=dt.timedelta(days=1)
        out.append(round(sum(errs)/len(errs),5) if errs else 0.0)
    return out
OUT["pp_bias"]={name:dict(cases=pp_bias(DC,W), deaths=pp_bias(DD,W))
                for name,W in CAND.items() if name in ("prior_0.46/0.16/0.14/0.24","0.55/0.13/0.12/0.20")}

# ---------- 9. score the published 2026-11-10 round ----------
prev=[]
with open(ROOT/"forecasts/all/numbers/2026-11-10_full.csv") as f:
    for r in csv.DictReader(f): prev.append(r)
score={}
for metric in ("cases","deaths"):
    row=next(r for r in prev if r["metric"]==metric and r["type"]=="new" and r["horizon"]=="+1")
    med=float(row["median"]); lo=float(row["lo90"]); hi=float(row["hi90"])
    # prior +1 block was 2026-11-08..2026-11-15 (8 days); observed through 2026-11-14 (7 days)
    m = DC if metric=="cases" else DD
    obs7 = blk(m, dt.date(2026,11,8), dt.date(2026,11,14))
    mult = MC if metric=="cases" else MD
    e_full = expo(mult, dt.date(2026,11,8), dt.date(2026,11,15))
    e_obs  = expo(mult, dt.date(2026,11,8), dt.date(2026,11,14))
    scaled = obs7*e_full/e_obs
    logsd=(math.log(hi)-math.log(lo))/3.28970725
    score[metric]=dict(published_median=med, observed_7d=round(obs7,1),
                       scaled_block=round(scaled,1), log_error=round(math.log(scaled/med),4),
                       published_logsd=round(logsd,4), z=round(math.log(scaled/med)/logsd,3),
                       lo90=lo, hi90=hi, inside90=bool(lo<=scaled<=hi))
OUT["score_prior_round"]=score
# turning-point realisation under last round's rules
L0_prev_c, L0_prev_d = 472.30, 236.08
gh_prev_c, gh_prev_d = 0.98380, 0.98160
for metric,L0p,ghp in (("cases",L0_prev_c,gh_prev_c),("deaths",L0_prev_d,gh_prev_d)):
    m = DC if metric=="cases" else DD
    obs7 = blk(m, dt.date(2026,11,8), dt.date(2026,11,14))
    c = math.log(obs7/L0p)
    mk = math.log(ghp); P=math.log(1.075); b=0.090; u=0.040
    if c > P: reg="reacceleration"
    elif c <= mk-b: reg="peak_decline"
    elif c <= min(mk+u,P): reg="continued_trend"
    else: reg="plateau"
    score[metric]["tp_realised_c"]=round(c,4); score[metric]["tp_realised_regime"]=reg

# cohort backfill cross-check: prior cohort week 2026-11-02..11-08
OUT["cohort_check"]=dict(
    prior_cohort_week="2026-11-02..2026-11-08",
    prior_estimate_at_issue=None,
    eventual_total=round(blk(DC, dt.date(2026,11,2), dt.date(2026,11,8)),1),
    eventual_deaths=round(blk(DD, dt.date(2026,11,2), dt.date(2026,11,8)),1))

# weekend vs weekday split, last two Sat-weeks
for i,tag in ((0,"anchor_week"),(1,"prev_week")):
    hi=ANCHOR-dt.timedelta(days=7*i); lo=hi-dt.timedelta(days=6)
    wd=sum(DC.get(lo+dt.timedelta(days=j),0.0) for j in range(7) if (lo+dt.timedelta(days=j)).weekday()<5)
    we=sum(DC.get(lo+dt.timedelta(days=j),0.0) for j in range(7) if (lo+dt.timedelta(days=j)).weekday()>=5)
    OUT.setdefault("weekend_split",{})[tag]=dict(week_ending=str(hi), weekday=round(wd,1), weekend=round(we,1))

with open(ROOT/"reasoning/code/_evidence_2026-11-17.json","w") as f:
    json.dump(OUT, f, indent=1, default=str)
print(json.dumps(OUT, indent=1, default=str))
