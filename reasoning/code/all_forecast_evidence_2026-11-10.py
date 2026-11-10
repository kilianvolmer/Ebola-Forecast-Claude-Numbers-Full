#!/usr/bin/env python3
"""
Evidence pass for the 2026-11-10 COMBINED forecast set (DRC, 2026 Bundibugyo outbreak).

Reads ONLY data/processed/DRC_numerical_data_daily.csv (+ data/processed/uganda/) and
re-derives, from scratch:
  * data-quality screen (monotonicity, gaps, blanks, spikes)
  * weekly series on two alignments (anchor-aligned Sat-ending, Mon-Sun)
  * day-of-week profile (EWMA)
  * level estimators + a backtest of candidate blend weights over Saturday origins
  * seven growth estimators per metric, on each metric's own series
  * reported death-to-case ratio: 12-week mean, ratio-of-sums, AR(1) fit
  * confirmation yield / isolation census / resolution accounting
  * scoring of the 2026-11-03 published round against what has since been observed

Run: python3 -I reasoning/code/all_forecast_evidence_2026-11-10.py
"""
import csv, math, datetime as dt, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CUTOFF = dt.date(2026, 11, 10)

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
ANCHOR_DATE = obs[-1]["date"]; ANCHOR_CASES = obs[-1]["cases"]; ANCHOR_DEATHS = obs[-1]["deaths"]
OUT = {}
OUT["anchor"] = dict(date=str(ANCHOR_DATE), weekday=ANCHOR_DATE.strftime("%A"),
                     cases=ANCHOR_CASES, deaths=ANCHOR_DEATHS,
                     rec=obs[-1]["rec"], iso=obs[-1]["iso"])

# ---------------- data-quality screen -------------------------------------------------
dq = dict(nonmono=[], missing_rows=[], blank_cells=[], spikes=[])
pc = pd_ = -1
for r in rows:
    if r["cases"] is not None:
        if r["cases"] < pc: dq["nonmono"].append(("cases", str(r["date"])))
        pc = r["cases"]
    if r["deaths"] is not None:
        if r["deaths"] < pd_: dq["nonmono"].append(("deaths", str(r["date"])))
        pd_ = r["deaths"]
have = {r["date"] for r in rows}
d = ANCHOR_DATE - dt.timedelta(days=89)
while d <= ANCHOR_DATE:
    if d not in have: dq["missing_rows"].append(f"{d} ({d.strftime('%a')})")
    d += dt.timedelta(days=1)
for r in rows:
    if ANCHOR_DATE - dt.timedelta(days=89) <= r["date"] <= ANCHOR_DATE:
        if r["cases"] is None or r["deaths"] is None:
            dq["blank_cells"].append(f"{r['date']} cases={r['cases']} deaths={r['deaths']}")

def daily(metric):
    pts = [(r["date"], r[metric]) for r in rows if r[metric] is not None]
    out = {}
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        n = (d1 - d0).days
        for j in range(1, n + 1): out[d0 + dt.timedelta(days=j)] = (v1 - v0) / n
    return out
DC, DD = daily("cases"), daily("deaths")

for name, dm in (("cases", DC), ("deaths", DD)):
    ds = sorted(dm)
    for i, dd_ in enumerate(ds):
        if i < 14 or (ANCHOR_DATE - dd_).days > 60: continue
        win = sorted(dm[x] for x in ds[i-14:i])
        med = win[7]
        if med > 0 and dm[dd_] > 3*med: dq["spikes"].append(f"{name} {dd_} {dm[dd_]:.0f} vs 3x median {3*med:.0f}")
OUT["data_quality"] = dq

def blk(dm, lo, hi):
    s = 0.0; d = lo
    while d <= hi: s += dm.get(d, 0.0); d += dt.timedelta(days=1)
    return s

# ---------------- weekly series -------------------------------------------------------
def sat_weeks(dm, n, end=None):
    end = end or ANCHOR_DATE
    return [blk(dm, end - dt.timedelta(days=7*i+6), end - dt.timedelta(days=7*i)) for i in range(n-1, -1, -1)]
WK_C = sat_weeks(DC, 14); WK_D = sat_weeks(DD, 14)
WE = [str(ANCHOR_DATE - dt.timedelta(days=7*i)) for i in range(13, -1, -1)]
OUT["sat_weeks"] = [dict(week_ending=WE[i], cases=round(WK_C[i],1), deaths=round(WK_D[i],1),
                         dc=round(WK_D[i]/WK_C[i], 4)) for i in range(14)]
MS_END = dt.date(2026, 11, 1)   # last COMPLETE Mon-Sun week ends 2026-11-01
MSC = sat_weeks(DC, 9, MS_END); MSD = sat_weeks(DD, 9, MS_END)
OUT["monsun_weeks"] = [dict(week_ending=str(MS_END - dt.timedelta(days=7*(8-i))),
                            cases=round(MSC[i],1), deaths=round(MSD[i],1)) for i in range(9)]

# ---------------- day-of-week profile -------------------------------------------------
DOW_HALFLIFE, DOW_WIN = 28.0, 112
def dow_mult(dm):
    tot=[0.0]*7; wt=[0.0]*7
    for d_, v in dm.items():
        a = (ANCHOR_DATE - d_).days
        if 0 <= a < DOW_WIN:
            w = 0.5 ** (a/DOW_HALFLIFE); tot[d_.weekday()] += w*v; wt[d_.weekday()] += w
    m = [tot[i]/wt[i] for i in range(7)]; gm = sum(m)/7
    return [x/gm for x in m]
MC, MD = dow_mult(DC), dow_mult(DD)
NM = "Mon Tue Wed Thu Fri Sat Sun".split()
OUT["dow"] = dict(cases={NM[i]: round(MC[i],4) for i in range(7)},
                  deaths={NM[i]: round(MD[i],4) for i in range(7)})

# ---------------- level estimators ----------------------------------------------------
def estimators(dm, end=None):
    end = end or ANCHOR_DATE
    return dict(m7 = blk(dm, end-dt.timedelta(days=6),  end),
                prev7 = blk(dm, end-dt.timedelta(days=13), end-dt.timedelta(days=7)),
                m14 = blk(dm, end-dt.timedelta(days=13), end)/2.0,
                m28 = blk(dm, end-dt.timedelta(days=27), end)/4.0)
EST = {"cases": estimators(DC), "deaths": estimators(DD)}
OUT["estimators"] = {m: {k: round(v,2) for k,v in EST[m].items()} for m in EST}

# ---------------- BACKTEST of blend weights over Saturday origins ---------------------
# Candidate weightings over (m7, prev7, m14, m28); scored on log error of the realised
# weekly total k weeks ahead, over every Saturday origin with >=4 weeks of history and
# >=k weeks of future inside the observed series.
CANDS = {
 "prior(.40/.20/.15/.25)": (0.40,0.20,0.15,0.25),
 "m7 only":                (1.00,0.00,0.00,0.00),
 "heavy m7(.55/.15/.10/.20)": (0.55,0.15,0.10,0.20),
 "even m7/m28(.30/.20/.20/.30)": (0.30,0.20,0.20,0.30),
 "m14 only":               (0.00,0.00,1.00,0.00),
 "m28 only":               (0.00,0.00,0.00,1.00),
 "very heavy m7(.70/.10/.05/.15)": (0.70,0.10,0.05,0.15),
}
first = min(d for d in DC)
origins = []
d = first + dt.timedelta(days=27)
while d <= ANCHOR_DATE:
    if d.weekday() == 5: origins.append(d)
    d += dt.timedelta(days=1)
bt = {}
for name, w in CANDS.items():
    per_k = {}
    for k in (1,2,3,4):
        errs = []
        for o in origins:
            fut_hi = o + dt.timedelta(days=7*k)
            if fut_hi > ANCHOR_DATE: continue
            e = estimators(DC, o)
            L = w[0]*e["m7"] + w[1]*e["prev7"] + w[2]*e["m14"] + w[3]*e["m28"]
            real = blk(DC, fut_hi-dt.timedelta(days=6), fut_hi)
            if L <= 0 or real <= 0: continue
            errs.append(math.log(real/L))
        if errs:
            per_k[k] = dict(n=len(errs), bias=round(sum(errs)/len(errs),4),
                            rms=round(math.sqrt(sum(x*x for x in errs)/len(errs)),4))
    bt[name] = per_k
OUT["level_blend_backtest_cases"] = bt
# same for deaths
btd = {}
for name, w in CANDS.items():
    per_k = {}
    for k in (1,2,3,4):
        errs = []
        for o in origins:
            fut_hi = o + dt.timedelta(days=7*k)
            if fut_hi > ANCHOR_DATE: continue
            e = estimators(DD, o)
            L = w[0]*e["m7"] + w[1]*e["prev7"] + w[2]*e["m14"] + w[3]*e["m28"]
            real = blk(DD, fut_hi-dt.timedelta(days=6), fut_hi)
            if L <= 0 or real <= 0: continue
            errs.append(math.log(real/L))
        if errs:
            per_k[k] = dict(n=len(errs), bias=round(sum(errs)/len(errs),4),
                            rms=round(math.sqrt(sum(x*x for x in errs)/len(errs)),4))
    btd[name] = per_k
OUT["level_blend_backtest_deaths"] = btd

# ---------------- growth estimators ---------------------------------------------------
PEAK_WE = dt.date(2026, 8, 15)
def ghat(dm, w):
    e = {}
    e["r7_7"] = w[-1]/w[-2]
    e["w2"] = ((w[-1]+w[-2])/(w[-3]+w[-4]))**0.5
    e["w3"] = ((w[-1]+w[-2]+w[-3])/(w[-4]+w[-5]+w[-6]))**(1/3)
    e["w4"] = ((w[-1]+w[-2]+w[-3]+w[-4])/(w[-5]+w[-6]+w[-7]+w[-8]))**0.25
    peak = blk(dm, PEAK_WE-dt.timedelta(days=6), PEAK_WE)
    nwk = (ANCHOR_DATE-PEAK_WE).days/7
    e["postpeak"] = (w[-1]/peak)**(1/nwk)
    for tag, k in (("reg4",4), ("reg6",6)):
        ys=[math.log(v) for v in w[-k:]]; xs=list(range(k))
        mx=sum(xs)/k; my=sum(ys)/k
        sxx=sum((x-mx)**2 for x in xs); sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
        e[tag]=math.exp(sxy/sxx)
    return sum(e.values())/len(e), e
GH_C, EC = ghat(DC, WK_C[-9:])
GH_D, ED = ghat(DD, WK_D[-9:])
OUT["ghat"] = dict(cases=dict(adopted=round(GH_C,5), ln=round(math.log(GH_C),5),
                              **{k: round(v,4) for k,v in EC.items()}),
                   deaths=dict(adopted=round(GH_D,5), ln=round(math.log(GH_D),5),
                               **{k: round(v,4) for k,v in ED.items()}))
# robustness: same on the Mon-Sun alignment (complete weeks only, ending 2026-11-01)
GH_C2, _ = ghat(DC, MSC); GH_D2, _ = ghat(DD, MSD)
OUT["ghat_monsun_alignment"] = dict(cases=round(GH_C2,5), deaths=round(GH_D2,5))
BRANCH_CUT = (math.log(1.075)-0.040)/4.0
OUT["branch"] = dict(cut_ln=round(BRANCH_CUT,6), cut_g=round(math.exp(BRANCH_CUT),5),
                     cases="A" if math.log(GH_C)<=BRANCH_CUT else "B",
                     deaths="A" if math.log(GH_D)<=BRANCH_CUT else "B",
                     cases_monsun="A" if math.log(GH_C2)<=BRANCH_CUT else "B",
                     deaths_monsun="A" if math.log(GH_D2)<=BRANCH_CUT else "B")

# ---------------- reported death-to-case ratio ---------------------------------------
dc12 = [WK_D[i]/WK_C[i] for i in range(2,14)]
ros  = sum(WK_D[2:14])/sum(WK_C[2:14])
ys = [math.log(x) for x in [WK_D[i]/WK_C[i] for i in range(1,14)]]
mx = sum(ys[:-1])/len(ys[:-1]); my = sum(ys[1:])/len(ys[1:])
sxx = sum((x-mx)**2 for x in ys[:-1]); sxy = sum((x-mx)*(y-my) for x,y in zip(ys[:-1], ys[1:]))
beta = sxy/sxx; alpha = my - beta*mx
longrun = math.exp(alpha/(1-beta))
resid = [ (y - (alpha+beta*x)) for x,y in zip(ys[:-1], ys[1:]) ]
rsd = math.sqrt(sum(r*r for r in resid)/(len(resid)-2))
OUT["death_to_case"] = dict(last=round(WK_D[-1]/WK_C[-1],4), prev=round(WK_D[-2]/WK_C[-2],4),
                            mean12=round(sum(dc12)/12,5), ratio_of_sums12=round(ros,5),
                            ar1_beta=round(beta,4), ar1_longrun=round(longrun,5),
                            ar1_resid_logsd=round(rsd,4),
                            cumulative_cfr=round(ANCHOR_DEATHS/ANCHOR_CASES,5))

# ---------------- yield / isolation / resolutions ------------------------------------
def iso_mean(lo, hi):
    vs=[r["iso"] for r in rows if lo<=r["date"]<=hi and r["iso"] is not None]
    return sum(vs)/len(vs), len(vs)
yl=[]
for i in range(5,-1,-1):
    hi=ANCHOR_DATE-dt.timedelta(days=7*i); lo=hi-dt.timedelta(days=6)
    im,n = iso_mean(lo,hi); c=blk(DC,lo,hi); dd_=blk(DD,lo,hi)
    rec=blk(daily("rec"),lo,hi)
    yl.append(dict(week_ending=str(hi), cases=round(c,1), deaths=round(dd_,1),
                   iso_mean=round(im,1), iso_days=n,
                   conf_per_iso_day=round(c/(im*7),5), recoveries=round(rec,1),
                   resolutions=round(dd_+rec,1), death_share_res=round(dd_/(dd_+rec),4)))
OUT["yield"] = yl

# ---------------- scoring the 2026-11-03 round ---------------------------------------
PRIOR_ANCHOR = dt.date(2026,10,31)
PRIOR_P1 = dt.date(2026,11,8)
obs_lo, obs_hi = PRIOR_ANCHOR+dt.timedelta(days=1), ANCHOR_DATE   # 11-01..11-07 observed
obs_c = blk(DC, obs_lo, obs_hi); obs_d = blk(DD, obs_lo, obs_hi)
EXP_C_PRIOR, EXP_D_PRIOR = 8.0625, 8.0899     # published DOW exposures of the prior +1 block
scaled_c = obs_c * EXP_C_PRIOR/7.0
scaled_d = obs_d * EXP_D_PRIOR/7.0
PRIOR_MED = dict(cases=580, deaths=299); PRIOR_SD = dict(cases=0.190, deaths=0.252)
score = {}
for m, o in (("cases", scaled_c), ("deaths", scaled_d)):
    le = math.log(o/PRIOR_MED[m])
    score[m] = dict(published_median=PRIOR_MED[m], observed_7d=round(obs_c if m=="cases" else obs_d,1),
                    scaled_block=round(o,1), log_error=round(le,4),
                    published_log_sd=PRIOR_SD[m], z=round(le/PRIOR_SD[m],3))
OUT["score_2026_11_03_plus1"] = score
OUT["score_history_plus1_cases_logerr"] = [0.085,0.142,0.013,0.044, round(score["cases"]["log_error"],4)]
h=[0.085,0.142,0.013,0.044, score["cases"]["log_error"]]
z=[0.40,0.67,0.07,0.20, score["cases"]["z"]]
OUT["score_history_summary"] = dict(mean_logerr=round(sum(h)/len(h),4),
                                    rms_logerr=round(math.sqrt(sum(x*x for x in h)/len(h)),4),
                                    rms_z=round(math.sqrt(sum(x*x for x in z)/len(z)),3))

# bloc mechanism check: what the 2026-11-03 bloc mechanism implied vs what happened
OUT["bloc_mechanism_check"] = dict(
    prior_R1=1.020445, prior_W_BLOC=0.50, prior_blended_week_ratio=round(1.020445**0.5,5),
    prior_L0=499.09, implied_week_level=round(499.09*1.020445**0.5,1),
    realised_week_level=round(WK_C[-1],1),
    log_miss=round(math.log(WK_C[-1]/(499.09*1.020445**0.5)),4))

# Uganda
ug=[]
with open(ROOT/"data/processed/uganda/numerical_data_uganda_cases.csv") as f:
    for r in csv.DictReader(f): ug.append((r["date"], int(r["new_confirmed_cases"]), int(r["cumulative_confirmed_cases"])))
last_new = max(d_ for d_,n,_ in ug if n>0)
OUT["uganda"] = dict(last_row=ug[-1][0], cumulative=ug[-1][2], last_day_with_new_case=last_new,
                     n_report_days_with_new_cases=sum(1 for _,n,_ in ug if n>0))
drc_at_ug_last = max(r["cases"] for r in rows if r["cases"] is not None and str(r["date"])<=last_new)
OUT["uganda"]["drc_cum_cases_at_ug_last_case"] = drc_at_ug_last
OUT["uganda"]["drc_cases_since_with_zero_events"] = ANCHOR_CASES - drc_at_ug_last

p = ROOT/"reasoning/code/_evidence_2026-11-10.json"
p.write_text(json.dumps(OUT, indent=1))
print(json.dumps(OUT, indent=1))
