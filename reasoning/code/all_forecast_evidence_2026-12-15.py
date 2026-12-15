#!/usr/bin/env python3
"""
EVIDENCE PASS for the combined (all-five) forecast set, forecast_date 2026-12-15.
Information cutoff 2026-12-15T01:00Z.  Anchor = 2026-12-12 (SATURDAY), cases 13,210 /
deaths 6,598.

Computes, from data/processed/ ONLY (plus the previously published CSVs for the calibration
record):
  1  data-quality screen
  2  weekly series on the model (anchor-aligned, Sat-ending) and Mon-Sun alignments,
     plus every other offset alignment  -> ALIGNMENT ROBUSTNESS
  3  day-of-week profile and the four horizon-block exposures (dfa 8/15/22/29)
  4  level estimators + blend backtest over every daily origin
  5  seven growth estimators per metric
  6  D/C AR(1), composition cross-checks
  7  isolation / yield / resolution accounting
  8  phase-split (alpha) regression and post-peak blend bias
  9  the full published +1 calibration record, incl. the PARTIAL score of 2026-12-08
 10  regime classification of the realised 2026-12-08 +1 block under that round's own rules

Pure stdlib.  Run: python3 -I reasoning/code/all_forecast_evidence_2026-12-15.py
"""
import csv, math, datetime as dt, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CUTOFF = dt.date(2026, 12, 15)
FORECAST_DATE = dt.date(2026, 12, 15)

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
print(f"anchor {ANCHOR_DATE} ({ANCHOR_DATE.strftime('%A')})  cases={ANCHOR_CASES} deaths={ANCHOR_DEATHS} "
      f"rec={obs[-1]['rec']} iso={obs[-1]['iso']}  n_rows={len(rows)}")

# ---------- 1. data quality ----------
viol_c = viol_d = 0
pc = pd_ = None
for r in rows:
    if r["cases"] is not None:
        if pc is not None and r["cases"] < pc: viol_c += 1
        pc = r["cases"]
    if r["deaths"] is not None:
        if pd_ is not None and r["deaths"] < pd_: viol_d += 1
        pd_ = r["deaths"]
have = {r["date"] for r in rows}
missing = [ANCHOR_DATE - dt.timedelta(days=i) for i in range(90)
           if (ANCHOR_DATE - dt.timedelta(days=i)) not in have]
blanks = [str(r["date"]) for r in rows if (ANCHOR_DATE - r["date"]).days < 90
          and (r["cases"] is None or r["deaths"] is None)]
print(f"[1] monotonicity violations cases={viol_c} deaths={viol_d}; "
      f"missing days (last 90) {[str(x) for x in missing]}; blank cells {blanks}")

def daily(metric):
    pts = [(r["date"], r[metric]) for r in rows if r[metric] is not None]
    out = {}
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        n = (d1 - d0).days
        for j in range(1, n + 1): out[d0 + dt.timedelta(days=j)] = (v1 - v0) / n
    return out
DC, DD = daily("cases"), daily("deaths")
FIRST_DAY = min(DC)
def blk(m, lo, hi):
    s = 0.0; d = lo
    while d <= hi: s += m.get(d, 0.0); d += dt.timedelta(days=1)
    return s
# spikes
spk = []
for i in range(60):
    d = ANCHOR_DATE - dt.timedelta(days=i)
    v = DC.get(d, 0.0)
    tr = sorted(DC.get(d - dt.timedelta(days=j), 0.0) for j in range(1, 15))
    med = tr[7]
    if med > 0 and v > 3 * med: spk.append((str(d), v, med))
print(f"[1] case spikes >3x trailing-14 median in last 60 d: {spk}")

# ---------- 2. weekly series, every alignment ----------
def weeks(dmap, end, n):
    return [blk(dmap, end - dt.timedelta(days=7 * i + 6), end - dt.timedelta(days=7 * i))
            for i in range(n - 1, -1, -1)]
print("\n[2] weekly case/death levels, MODEL alignment (weeks ending Sat, anchor-aligned):")
WC_MODEL = weeks(DC, ANCHOR_DATE, 13); WD_MODEL = weeks(DD, ANCHOR_DATE, 13)
for i, (c, d) in enumerate(zip(WC_MODEL, WD_MODEL)):
    e = ANCHOR_DATE - dt.timedelta(days=7 * (12 - i))
    print(f"    w/e {e}  cases {c:6.1f}  deaths {d:6.1f}  D/C {d/c:.4f}")
MS_END = ANCHOR_DATE - dt.timedelta(days=(ANCHOR_DATE.weekday() + 1) % 7)   # 2026-11-29
print(f"[2] last complete Mon-Sun week ends {MS_END}; Mon-Sun cases "
      f"{[round(x) for x in weeks(DC, MS_END, 6)]}  deaths {[round(x) for x in weeks(DD, MS_END, 6)]}")
PARTIAL_LO = MS_END + dt.timedelta(days=1)
print(f"[2] PARTIAL current Mon-Sun week {PARTIAL_LO}..{ANCHOR_DATE} ({(ANCHOR_DATE-PARTIAL_LO).days+1} d): "
      f"cases {blk(DC,PARTIAL_LO,ANCHOR_DATE):.0f}  deaths {blk(DD,PARTIAL_LO,ANCHOR_DATE):.0f}")

# ---------- 3. day-of-week profile, block exposures ----------
DOW_HALFLIFE, DOW_WIN = 28.0, 112
def dow_mult(dmap):
    tot = [0.0]*7; wt = [0.0]*7
    for d, v in dmap.items():
        a = (ANCHOR_DATE - d).days
        if 0 <= a < DOW_WIN:
            w = 0.5 ** (a / DOW_HALFLIFE)
            tot[d.weekday()] += w*v; wt[d.weekday()] += w
    m = [tot[i]/wt[i] for i in range(7)]; gm = sum(m)/7
    return [x/gm for x in m]
MC, MD = dow_mult(DC), dow_mult(DD)
nm = "Mon Tue Wed Thu Fri Sat Sun".split()
print("\n[3] DOW cases  " + " ".join(f"{nm[i]}={MC[i]:.4f}" for i in range(7)))
print("[3] DOW deaths " + " ".join(f"{nm[i]}={MD[i]:.4f}" for i in range(7)))
def sundays_after(d, n):
    out = []; x = d + dt.timedelta(days=1)
    while len(out) < n:
        if x.weekday() == 6: out.append(x)
        x += dt.timedelta(days=1)
    return out
HOR = sundays_after(FORECAST_DATE, 4)
DFA = [(h - ANCHOR_DATE).days for h in HOR]
BLOCK_LO = [ANCHOR_DATE + dt.timedelta(days=1)] + [h + dt.timedelta(days=1) for h in HOR[:-1]]
def expo(mult, lo, hi):
    s = 0.0; d = lo
    while d <= hi: s += mult[d.weekday()]; d += dt.timedelta(days=1)
    return s
EXPC = [expo(MC, lo, h) for lo, h in zip(BLOCK_LO, HOR)]
EXPD = [expo(MD, lo, h) for lo, h in zip(BLOCK_LO, HOR)]
print(f"[3] horizons {[str(h) for h in HOR]}  dfa {DFA}")
print(f"[3] blocks {[f'{a}..{b}' for a,b in zip(BLOCK_LO,HOR)]}")
print(f"[3] exposure (weeks) cases {['%.5f'%(x/7) for x in EXPC]}  deaths {['%.5f'%(x/7) for x in EXPD]}")

# ---------- 4. level estimators + blend backtest ----------
def estimators(dmap, end):
    return dict(m7=blk(dmap, end-dt.timedelta(days=6), end),
                prev7=blk(dmap, end-dt.timedelta(days=13), end-dt.timedelta(days=7)),
                m14=blk(dmap, end-dt.timedelta(days=13), end)/2.0,
                m28=blk(dmap, end-dt.timedelta(days=27), end)/4.0)
EST = {"cases": estimators(DC, ANCHOR_DATE), "deaths": estimators(DD, ANCHOR_DATE)}
def wk_equiv(dmap, mult, lo, hi): return blk(dmap, lo, hi)*7.0/expo(mult, lo, hi)
COHORT_LO = ANCHOR_DATE - dt.timedelta(days=ANCHOR_DATE.weekday())       # Mon of anchor week
EST["cases"]["cohort"]  = wk_equiv(DC, MC, COHORT_LO, ANCHOR_DATE)
EST["deaths"]["cohort"] = wk_equiv(DD, MD, COHORT_LO, ANCHOR_DATE)
EST["cases"]["monsun"]  = blk(DC, MS_END-dt.timedelta(days=6), MS_END)
EST["deaths"]["monsun"] = blk(DD, MS_END-dt.timedelta(days=6), MS_END)
print("\n[4] level estimators:")
for m in ("cases","deaths"):
    print("    "+m+"  "+"  ".join(f"{k}={EST[m][k]:.2f}" for k in ("m7","prev7","m14","m28","cohort","monsun")))

# PEAK WEEK, DERIVED.  Every previous round used "the last 16 anchor-aligned weeks", a count
# chosen so the window excludes the week containing the 2026-07-22 bulk reconciliation
# (+369 confirmed cases in one day), which is a register event, not an epidemic peak.  With a
# SATURDAY anchor a 16-week window would start 2026-08-22 and would therefore ALSO exclude the
# real mid-August peak, so the count is replaced by the rule it was standing in for:
# include every anchor-aligned week whose START is after the week containing 2026-07-22.
BULK_DAY = dt.date(2026, 7, 22)
_WK = []
i = 0
while True:
    e = ANCHOR_DATE - dt.timedelta(days=7*i); s0 = e - dt.timedelta(days=6)
    if s0 <= BULK_DAY: break
    _WK.append((e, blk(DC, s0, e))); i += 1
PEAK_WE = max(_WK, key=lambda t: t[1])[0]
print(f"[4] peak-week window: {len(_WK)} anchor-aligned weeks, earliest starts "
      f"{ANCHOR_DATE - dt.timedelta(days=7*(len(_WK)-1)+6)} (bulk day {BULK_DAY} excluded)")
print("[4] weekly cases in that window: " + " ".join(f"{e}:{v:.0f}" for e, v in reversed(_WK)))
print(f"[4] peak week (argmax of last 16 anchor-aligned weeks) = {PEAK_WE} "
      f"cases={blk(DC,PEAK_WE-dt.timedelta(days=6),PEAK_WE):.0f} deaths={blk(DD,PEAK_WE-dt.timedelta(days=6),PEAK_WE):.0f}")

CANDS = {"0.50/0.15/0.13/0.22": dict(m7=.50,prev7=.15,m14=.13,m28=.22),
         "0.55/0.13/0.12/0.20": dict(m7=.55,prev7=.13,m14=.12,m28=.20),
         "0.58/0.13/0.11/0.18": dict(m7=.58,prev7=.13,m14=.11,m28=.18),
         "0.60/0.13/0.10/0.17": dict(m7=.60,prev7=.13,m14=.10,m28=.17),
         "0.65/0.12/0.08/0.15": dict(m7=.65,prev7=.12,m14=.08,m28=.15),
         "0.70/0.10/0.05/0.15": dict(m7=.70,prev7=.10,m14=.05,m28=.15),
         "m7 only":            dict(m7=1.0,prev7=0,m14=0,m28=0),
         "m28 only":           dict(m7=0,prev7=0,m14=0,m28=1.0)}
print("[4] blend backtest over EVERY daily post-peak origin (log err of realised week k ahead):")
BLEND_BT = {}
for tag, W in CANDS.items():
    line = [tag]
    for dmap, mlab in ((DC,"cases"),(DD,"deaths")):
        for k in (1,4):
            errs = []
            o = PEAK_WE
            while o <= ANCHOR_DATE:
                if o - dt.timedelta(days=27) >= FIRST_DAY and o + dt.timedelta(days=7*k) <= ANCHOR_DATE:
                    e = estimators(dmap, o); L = sum(W[t]*e[t] for t in W)
                    hi = o + dt.timedelta(days=7*k)
                    real = blk(dmap, hi-dt.timedelta(days=6), hi)
                    if L > 0 and real > 0: errs.append(math.log(real/L))
                o += dt.timedelta(days=1)
            b = sum(errs)/len(errs); r = math.sqrt(sum(x*x for x in errs)/len(errs))
            line.append(f"{mlab}k{k} {b:+.4f}/{r:.4f}")
            BLEND_BT[(tag,mlab,k)] = (b, r, len(errs))
    print("    " + "  ".join(line))

# ---------- 5. growth estimators, all alignments ----------
def ghat(dmap, end):
    w = weeks(dmap, end, 9)
    if min(w) <= 0: return None, None, w
    e = {}
    e["r7_7"] = w[-1]/w[-2]
    e["w2"] = ((w[-1]+w[-2])/(w[-3]+w[-4]))**0.5
    e["w3"] = ((w[-1]+w[-2]+w[-3])/(w[-4]+w[-5]+w[-6]))**(1/3)
    e["w4"] = ((w[-1]+w[-2]+w[-3]+w[-4])/(w[-5]+w[-6]+w[-7]+w[-8]))**0.25
    peak = blk(dmap, PEAK_WE-dt.timedelta(days=6), PEAK_WE); nwk = (end-PEAK_WE).days/7
    if nwk <= 0 or peak <= 0: return None, None, w
    e["postpeak"] = (w[-1]/peak)**(1/nwk)
    for tag, k in (("reg4",4), ("reg6",6)):
        ys = [math.log(v) for v in w[-k:]]; xs = list(range(k))
        mx = sum(xs)/k; my = sum(ys)/k
        sxx = sum((x-mx)**2 for x in xs); sxy = sum((x-mx)*(y-my) for x,y in zip(xs,ys))
        e[tag] = math.exp(sxy/sxx)
    return sum(e.values())/len(e), e, w
GH_C, EC, WKC = ghat(DC, ANCHOR_DATE)
GH_D, ED, WKD = ghat(DD, ANCHOR_DATE)
print(f"\n[5] ghat CASES  {GH_C:.5f}  " + " ".join(f"{k}={v:.4f}" for k,v in EC.items())
      + f"   above1={sum(1 for v in EC.values() if v>1)}/7")
print(f"[5] ghat DEATHS {GH_D:.5f}  " + " ".join(f"{k}={v:.4f}" for k,v in ED.items())
      + f"   above1={sum(1 for v in ED.values() if v>1)}/7")
print(f"[5] Rt proxy (GI 15.4 d) cases {GH_C**(15.4/7):.4f} deaths {GH_D**(15.4/7):.4f}")
print("[5] ALIGNMENT ROBUSTNESS (ghat for every week-ending weekday):")
ALIGN = {}
for off in range(7):
    end = ANCHOR_DATE - dt.timedelta(days=off)
    gc, ec, wc = ghat(DC, end); gd, ed, wd = ghat(DD, end)
    ALIGN[str(end)] = (gc, gd, wc[-1], wd[-1])
    print(f"    w/e {end} ({end.strftime('%a')}): cases ghat {gc:.5f} (>1: {sum(1 for v in ec.values() if v>1)}/7) "
          f"last wk {wc[-1]:.0f} | deaths ghat {gd:.5f} (>1: {sum(1 for v in ed.values() if v>1)}/7) last wk {wd[-1]:.0f}")
BRANCH_CUT = (math.log(1.075) - 0.040)/4.0
print(f"[5] branch cut: ghat <= {math.exp(BRANCH_CUT):.5f}  -> cases margin {(math.exp(BRANCH_CUT)-GH_C)/GH_C*100:+.2f}% "
      f"deaths margin {(math.exp(BRANCH_CUT)-GH_D)/GH_D*100:+.2f}%")

# ---------- 6. D/C AR(1) ----------
wc14 = weeks(DC, ANCHOR_DATE, 14); wd14 = weeks(DD, ANCHOR_DATE, 14)
lr = [math.log(d/c) for c, d in zip(wc14, wd14)]
n = len(lr)-1
mx = sum(lr[:-1])/n; my = sum(lr[1:])/n
sxx = sum((x-mx)**2 for x in lr[:-1]); sxy = sum((x-mx)*(y-my) for x,y in zip(lr[:-1],lr[1:]))
beta = sxy/sxx; alpha = my - beta*mx
res = [y - (alpha+beta*x) for x,y in zip(lr[:-1],lr[1:])]
rsd = math.sqrt(sum(r*r for r in res)/(n-2))
print(f"\n[6] D/C AR(1) on 14 anchor-aligned ln(D/C): beta={beta:+.4f} long-run={math.exp(alpha/(1-beta)):.5f} resid-sd={rsd:.4f}")
print(f"[6] 12-week mean D/C {sum(math.exp(x) for x in lr[-12:])/12:.5f}; "
      f"12-week ratio-of-sums {sum(wd14[-12:])/sum(wc14[-12:]):.5f}; last4 mean {sum(math.exp(x) for x in lr[-4:])/4:.5f}; "
      f"last week {math.exp(lr[-1]):.5f}")
print(f"[6] Mon-Sun D/C last 6 weeks: {[round(d/c,4) for c,d in zip(weeks(DC,MS_END,6),weeks(DD,MS_END,6))]}")

# ---------- 7. isolation / yield / resolutions ----------
print("\n[7] week-by-week (anchor-aligned) isolation mean, confirmations/isolation-day, recoveries, resolutions:")
DR = daily("rec")
for i in range(5, -1, -1):
    e = ANCHOR_DATE - dt.timedelta(days=7*i); s = e - dt.timedelta(days=6)
    iso = [r["iso"] for r in rows if s <= r["date"] <= e and r["iso"] is not None]
    c = blk(DC,s,e); d = blk(DD,s,e); rc_ = blk(DR,s,e)
    mi = sum(iso)/len(iso) if iso else float('nan')
    print(f"    w/e {e}: iso_mean {mi:8.1f}  conf/iso-day {c/(7*mi) if iso else float('nan'):.4f}  "
          f"rec {rc_:5.0f}  resolutions {d+rc_:6.0f}  death-share {d/(d+rc_):.3f}")

# ---------- 8. phase regression + post-peak blend bias ----------
LEVEL_W = dict(m7=0.60, prev7=0.13, m14=0.10, m28=0.17)
print("\n[8] phase-split regression: realised forward weekly growth vs ln(ghat) at the origin")
for dmap, lab in ((DC,"cases"),(DD,"deaths")):
    for k in (1,2,3,4):
        xs=[];ys=[];bins={"dec":[],"flat":[],"grow":[]}
        o = FIRST_DAY + dt.timedelta(days=70)
        while o <= ANCHOR_DATE:
            hi = o + dt.timedelta(days=7*k)
            if hi <= ANCHOR_DATE:
                g_,_,w_ = ghat(dmap, o)
                if g_ and w_ and min(w_)>0:
                    L = w_[-1]
                    real = blk(dmap, hi-dt.timedelta(days=6), hi)
                    if L>0 and real>0:
                        x = math.log(g_); y = math.log(real/L)/k
                        xs.append(x); ys.append(y)
                        b = "dec" if g_<0.98 else ("flat" if g_<=1.02 else "grow")
                        bins[b].append(math.exp(y))
            o += dt.timedelta(days=1)
        if len(xs)>10:
            mx=sum(xs)/len(xs); my=sum(ys)/len(ys)
            sxx=sum((x-mx)**2 for x in xs); sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
            sl=sxy/sxx
            syy=sum((y-my)**2 for y in ys); r2=(sxy**2)/(sxx*syy) if syy>0 else 0
            bb={b:(sum(v)/len(v) if v else None, len(v)) for b,v in bins.items()}
            print(f"    {lab} k={k}: slope {sl:+.3f} R2 {r2:.3f} n={len(xs)}  "
                  f"dec {bb['dec'][0] and round(bb['dec'][0],4)}({bb['dec'][1]}) "
                  f"flat {bb['flat'][0] and round(bb['flat'][0],4)}({bb['flat'][1]}) "
                  f"grow {bb['grow'][0] and round(bb['grow'][0],4)}({bb['grow'][1]})")
def postpeak_bias(dmap):
    out=[]
    for k in (1,2,3,4):
        errs=[]; o=PEAK_WE
        while o <= ANCHOR_DATE:
            if o.weekday()==ANCHOR_DATE.weekday() and o-dt.timedelta(days=27)>=FIRST_DAY:
                hi=o+dt.timedelta(days=7*k)
                if hi<=ANCHOR_DATE:
                    e=estimators(dmap,o); L=sum(LEVEL_W[t]*e[t] for t in LEVEL_W)
                    real=blk(dmap,hi-dt.timedelta(days=6),hi)
                    if L>0 and real>0: errs.append(math.log(real/L))
            o+=dt.timedelta(days=1)
        out.append((sum(errs)/len(errs) if errs else 0.0, len(errs)))
    return out
PPC = postpeak_bias(DC); PPD = postpeak_bias(DD)
print(f"[8] post-peak blend bias (anchor-weekday origins) cases {[('%+.5f'%b,n) for b,n in PPC]}")
print(f"[8] post-peak blend bias                          deaths {[('%+.5f'%b,n) for b,n in PPD]}")
# DAILY-origin variant (all weekdays), for robustness
def postpeak_bias_all(dmap):
    out=[]
    for k in (1,2,3,4):
        errs=[]; o=PEAK_WE
        while o <= ANCHOR_DATE:
            if o-dt.timedelta(days=27)>=FIRST_DAY:
                hi=o+dt.timedelta(days=7*k)
                if hi<=ANCHOR_DATE:
                    e=estimators(dmap,o); L=sum(LEVEL_W[t]*e[t] for t in LEVEL_W)
                    real=blk(dmap,hi-dt.timedelta(days=6),hi)
                    if L>0 and real>0: errs.append(math.log(real/L))
            o+=dt.timedelta(days=1)
        out.append((sum(errs)/len(errs) if errs else 0.0, len(errs)))
    return out
print(f"[8] post-peak blend bias (ALL daily origins) cases {[('%+.5f'%b,n) for b,n in postpeak_bias_all(DC)]}")

# ---------- 9. week-on-week log-change sd (for OBS_LOGSD) ----------
def wow_sd(dmap, nn=10):
    w = weeks(dmap, ANCHOR_DATE, nn+1)
    d = [math.log(w[i+1]/w[i]) for i in range(len(w)-1)]
    mu = sum(d)/len(d)
    return math.sqrt(sum((x-mu)**2 for x in d)/(len(d)-1))
print(f"\n[9] week-on-week log-change sd (10 wk, model alignment): cases {wow_sd(DC):.4f} deaths {wow_sd(DD):.4f}")
def wow_sd_end(dmap, end, nn=10):
    w = weeks(dmap, end, nn+1)
    d = [math.log(w[i+1]/w[i]) for i in range(len(w)-1)]
    mu = sum(d)/len(d)
    return math.sqrt(sum((x-mu)**2 for x in d)/(len(d)-1))
print(f"[9] same on Mon-Sun alignment: cases {wow_sd_end(DC, MS_END):.4f} deaths {wow_sd_end(DD, MS_END):.4f}")

# ---------- 10. published +1 calibration record ----------
print("\n[10] published +1 record (all rounds), scored against the series:")
QH = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
recs = []
for p in sorted((ROOT/"forecasts/all/numbers").glob("*_full.csv")):
    if p.name[:10] >= "2026-12-15": continue
    with open(p) as f: rr = list(csv.DictReader(f))
    fd = rr[0]["forecast_date"]; ad = dt.date.fromisoformat(rr[0]["anchor_date"])
    for metric in ("cases","deaths"):
        row = next(r for r in rr if r["metric"]==metric and r["type"]=="new" and r["horizon"]=="+1")
        hd = dt.date.fromisoformat(row["horizon_date"])
        lo_ = ad+dt.timedelta(days=1)
        dmap = DC if metric=="cases" else DD
        mult = MC if metric=="cases" else MD
        full = hd <= ANCHOR_DATE
        hi_eff = min(hd, ANCHOR_DATE)
        if hi_eff < lo_: continue
        realised = blk(dmap, lo_, hi_eff)
        # DOW-scale a partially observed block up to the full block exposure
        ex_full = expo(mult, lo_, hd); ex_obs = expo(mult, lo_, hi_eff)
        scaled = realised*ex_full/ex_obs
        med = float(row["median"]); l90=float(row["lo90"]); h90=float(row["hi90"])
        sd = (math.log(h90)-math.log(l90))/3.28970725
        le = math.log(scaled/med); z = le/sd
        recs.append((fd, metric, full, med, realised, scaled, le, sd, z, l90<=scaled<=h90))
        print(f"    {fd} {metric:6s} {'FULL' if full else 'PART'}  med {med:7.1f}  obs {realised:7.1f}"
              f"  dow-scaled {scaled:7.1f}  logerr {le:+.4f}  sd {sd:.4f}  z {z:+.2f}  in90 {l90<=scaled<=h90}")
for metric in ("cases","deaths"):
    s = [r for r in recs if r[1]==metric and r[2]]
    if s:
        zz=[r[8] for r in s]; le=[r[6] for r in s]
        print(f"  {metric}: n_full={len(s)} mean logerr {sum(le)/len(le):+.4f} RMS logerr "
              f"{math.sqrt(sum(x*x for x in le)/len(le)):.4f} RMS(z) {math.sqrt(sum(x*x for x in zz)/len(zz)):.3f} "
              f"cover90 {sum(1 for r in s if r[9])}/{len(s)}")
        for w in (5,8):
            ss=s[-w:]; zz=[r[8] for r in ss]
            print(f"      last {w}: RMS(z) {math.sqrt(sum(x*x for x in zz)/len(zz)):.3f} "
                  f"mean logerr {sum(r[6] for r in ss)/len(ss):+.4f}")
    sp = [r for r in recs if r[1]==metric and not r[2]]
    for r in sp:
        print(f"  {metric} PARTIAL {r[0]}: logerr {r[6]:+.4f} z {r[8]:+.2f}")

# ---------- 11. regime classification of the realised 2026-12-08 +1 block ----------
# That round's own constants, read from its reasoning file: L0_cases 453.575, L0_deaths
# 266.5625, ghat_cases 0.97838 (branch A), ghat_deaths 1.03101 (branch B).  Its +1 block is
# 2026-12-06..2026-12-13 (EIGHT days); the series reaches 2026-12-12, so seven of the eight
# days are observed and the block is rescaled to its full exposure with that metric's own DOW
# profile (the profile is re-estimated at THIS anchor, which is the only available estimate).
print("\n[11] realised 2026-12-08 +1 block under THAT round's own regime rules:")
L0P = {"cases": 453.575, "deaths": 266.5625}
GHP = {"cases": 0.97838, "deaths": 1.03101}
BRP = {"cases": "A", "deaths": "B"}
TPP = ROOT/"forecasts/all/turning_points/2026-12-08_full.csv"
with open(TPP) as f: tpr = list(csv.DictReader(f))
P_ = math.log(1.075)
for metric in ("cases","deaths"):
    dmap = DC if metric=="cases" else DD; mult = MC if metric=="cases" else MD
    lo_ = dt.date(2026,12,6); hd = dt.date(2026,12,13); hi_eff = ANCHOR_DATE
    realised = blk(dmap, lo_, hi_eff)
    ex_full = expo(mult, lo_, hd); ex_obs = expo(mult, lo_, hi_eff)
    full_blk = realised*ex_full/ex_obs
    W = full_blk*7.0/ex_full
    c = math.log(W/L0P[metric]); m1 = math.log(GHP[metric])
    if BRP[metric] == "A":
        reg = ("reacceleration" if c > P_ else "peak_decline" if c <= m1-0.090
               else "continued_trend" if c <= min(m1+0.040, P_) else "plateau")
        bars = f"peak<={m1-0.090:+.5f} cont<={min(m1+0.040,P_):+.5f} reac>{P_:+.5f}"
    else:
        reg = ("peak_decline" if c < -P_ else "reacceleration" if c >= m1+0.090
               else "continued_trend" if c >= max(m1-0.040, -P_) else "plateau")
        bars = f"peak<{-P_:+.5f} cont>={max(m1-0.040,-P_):+.5f} reac>={m1+0.090:+.5f}"
    pub = {r["event"]: float(r["probability"]) for r in tpr if r["metric"]==metric and r["horizon"]=="+1"}
    rank = sorted(["continued_trend","plateau","peak_decline","reacceleration"], key=lambda e: -pub[e]).index(reg)+1
    print(f"    {metric}: obs {realised:.0f} over 7 of 8 d -> full-block {full_blk:.2f} -> weekly-equiv {W:.2f}; "
          f"c={c:+.5f}  branch {BRP[metric]}  {bars}  => {reg}  "
          f"(published {pub[reg]:.2f}, rank {rank} of 4; full table {pub})")

# ---------- 11b. cumulative tracking against the 2026-12-08 round's published path ----------
print("\n[11b] cumulative tracking of the 2026-12-08 round at 2026-12-12 (its +1 is 12-13):")
with open(ROOT/"forecasts/all/numbers/2026-12-08_full.csv") as f: nr8 = list(csv.DictReader(f))
for metric, obsv in (("cases", ANCHOR_CASES), ("deaths", ANCHOR_DEATHS)):
    row = next(r for r in nr8 if r["metric"]==metric and r["type"]=="cumulative" and r["horizon"]=="+1")
    print(f"    {metric}: series 2026-12-12 = {obsv}; that round's +1 (2026-12-13) median "
          f"{row['median']}  [lo90 {row['lo90']}, hi90 {row['hi90']}]")

json.dump({"anchor": str(ANCHOR_DATE), "ghat_c": GH_C, "ghat_d": GH_D,
           "est": EST, "align": {k:[v[0],v[1],v[2],v[3]] for k,v in ALIGN.items()},
           "pp_c": [b for b,_ in PPC], "pp_d": [b for b,_ in PPD],
           "dfa": DFA, "expc": EXPC, "expd": EXPD},
          open(ROOT/"reasoning/code/_all_forecast_evidence_2026-12-15.json","w"), indent=1)
print("\nwrote reasoning/code/_all_forecast_evidence_2026-12-15.json")

# ---------- 12. CONDITIONAL post-peak blend bias, split by the phase bin of ghat ----------
# THE KEY NEW DIAGNOSTIC THIS ROUND.  PP_DRIFT is the UNCONDITIONAL post-peak bias of the
# level blend.  The phase regression says forward growth depends strongly on the phase at the
# origin, and ghat_cases is now in the DECLINE bin.  So the directly relevant statistic is the
# post-peak blend bias RESTRICTED TO ORIGINS IN THE SAME BIN.
print("\n[12] post-peak blend bias CONDITIONAL on the ghat bin at the origin (all daily origins):")
COND = {}
for dmap, lab in ((DC, "cases"), (DD, "deaths")):
    for k in (1, 2, 3, 4):
        bins = {"dec": [], "flat": [], "grow": []}
        o = PEAK_WE
        while o <= ANCHOR_DATE:
            hi = o + dt.timedelta(days=7*k)
            if o - dt.timedelta(days=27) >= FIRST_DAY and hi <= ANCHOR_DATE:
                g_, _, w_ = ghat(dmap, o)
                if g_ and w_ and min(w_) > 0:
                    e = estimators(dmap, o); L = sum(LEVEL_W[t] * e[t] for t in LEVEL_W)
                    real = blk(dmap, hi - dt.timedelta(days=6), hi)
                    if L > 0 and real > 0:
                        b = "dec" if g_ < 0.98 else ("flat" if g_ <= 1.02 else "grow")
                        bins[b].append(math.log(real / L))
            o += dt.timedelta(days=1)
        row = []
        for b in ("dec", "flat", "grow"):
            v = bins[b]
            COND[(lab, k, b)] = (sum(v)/len(v) if v else None, len(v))
            row.append(f"{b} {('%+.5f' % (sum(v)/len(v))) if v else '  n/a  '}(n={len(v)})")
        print(f"    {lab} k={k}: " + "  ".join(row))
print(f"[12] -> ghat_cases {GH_C:.5f} sits in the {('dec' if GH_C<0.98 else ('flat' if GH_C<=1.02 else 'grow'))!r} bin; "
      f"ghat_deaths {GH_D:.5f} in the {('dec' if GH_D<0.98 else ('flat' if GH_D<=1.02 else 'grow'))!r} bin.")
