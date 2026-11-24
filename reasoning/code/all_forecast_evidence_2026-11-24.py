#!/usr/bin/env python3
"""
Evidence pass for the combined (all-five) DRC BDBV forecast of 2026-11-24.

Reads ONLY in-repo current-outbreak data:
  data/processed/DRC_numerical_data_daily.csv   (national confirmed cases/deaths)
  data/processed/uganda/*.csv                   (Uganda May-Jul 2026 cases)

Writes reasoning/code/_all_forecast_evidence_2026-11-24.json and prints a human-readable report.
Pure stdlib.  Run:  python3 -I reasoning/code/all_forecast_evidence_2026-11-24.py
"""
import csv, json, math, os, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
OUT = os.path.join(ROOT, "reasoning/code/_all_forecast_evidence_2026-11-24.json")

FORECAST_DATE = dt.date(2026, 11, 24)
CUTOFF = dt.date(2026, 11, 24)          # 2026-11-24T01:00Z

D = lambda s: dt.date(*map(int, s.split("-")))

# ---------------------------------------------------------------- load
rows = []
with open(SERIES) as fh:
    for r in csv.DictReader(fh):
        d = D(r["date"])
        if d > CUTOFF:
            continue
        def num(k):
            v = r.get(k, "")
            return int(v) if v not in (None, "",) else None
        rows.append(dict(date=d,
                         cases=num("national_cumulative_confirmed_cases"),
                         deaths=num("national_cumulative_confirmed_deaths"),
                         rec=num("national_cumulative_recovered_cases"),
                         iso=num("national_suspected_cases_in_isolation")))
rows.sort(key=lambda x: x["date"])

cum = {"cases": {}, "deaths": {}, "rec": {}, "iso": {}}
for r in rows:
    for k in cum:
        if r[k] is not None:
            cum[k][r["date"]] = r[k]

anchor_date = max(d for d in set(cum["cases"]) | set(cum["deaths"]))
anchor = {"cases": cum["cases"][anchor_date], "deaths": cum["deaths"][anchor_date]}

# ---------------------------------------------------------------- shared frame
def sundays_after(d, n):
    out, x = [], d + dt.timedelta(days=1)
    while len(out) < n:
        if x.weekday() == 6:
            out.append(x)
        x += dt.timedelta(days=1)
    return out
horizons = sundays_after(FORECAST_DATE, 4)
days_from_anchor = [(h - anchor_date).days for h in horizons]
cwe = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)   # latest Sunday <= fd

# ---------------------------------------------------------------- interpolation helper
def interp_cum(metric, d):
    """cumulative value at date d; linear interpolation across publication gaps."""
    s = cum[metric]
    if d in s:
        return float(s[d])
    before = [x for x in s if x < d]
    after = [x for x in s if x > d]
    if not before or not after:
        return None
    a, b = max(before), min(after)
    f = (d - a).days / (b - a).days
    return s[a] + f * (s[b] - s[a])

def weekly(metric, end):
    """7-day increment ending on `end` (inclusive)."""
    hi = interp_cum(metric, end)
    lo = interp_cum(metric, end - dt.timedelta(days=7))
    if hi is None or lo is None:
        return None
    return hi - lo

# ---------------------------------------------------------------- data quality
viol = {"cases": [], "deaths": []}
for m in ("cases", "deaths"):
    ds = sorted(cum[m])
    for a, b in zip(ds, ds[1:]):
        if cum[m][b] < cum[m][a]:
            viol[m].append([str(a), str(b), cum[m][a], cum[m][b]])

all_days = [rows[0]["date"] + dt.timedelta(days=i)
            for i in range((anchor_date - rows[0]["date"]).days + 1)]
have = {r["date"] for r in rows}
gaps90 = [str(d) for d in all_days if d > anchor_date - dt.timedelta(days=90) and d not in have]
blanks90 = [str(r["date"]) for r in rows
            if r["date"] > anchor_date - dt.timedelta(days=90)
            and (r["cases"] is None or r["deaths"] is None)]
pub_lag = (CUTOFF - anchor_date).days

# daily increments (only between consecutive observed rows one day apart)
daily = {"cases": {}, "deaths": {}}
for m in ("cases", "deaths"):
    ds = sorted(cum[m])
    for a, b in zip(ds, ds[1:]):
        if (b - a).days == 1:
            daily[m][b] = cum[m][b] - cum[m][a]

spikes = {}
for m in ("cases", "deaths"):
    sp = []
    ds = sorted(daily[m])
    for d in ds:
        if d <= anchor_date - dt.timedelta(days=60):
            continue
        prior = [daily[m][x] for x in ds if anchor_date >= x and d - dt.timedelta(days=15) < x < d]
        if len(prior) >= 7:
            prior = sorted(prior)
            med = prior[len(prior)//2]
            if med > 0 and daily[m][d] > 3*med:
                sp.append([str(d), daily[m][d], med])
    spikes[m] = sp

# ---------------------------------------------------------------- day-of-week profile
# mean share of the week's increment falling on each weekday, last 8 complete weeks
dow_sum = {m: [0.0]*7 for m in ("cases", "deaths")}
dow_n = {m: [0]*7 for m in ("cases", "deaths")}
for m in ("cases", "deaths"):
    for d, v in daily[m].items():
        if anchor_date - dt.timedelta(days=56) < d <= anchor_date:
            dow_sum[m][d.weekday()] += v
            dow_n[m][d.weekday()] += 1
dow_prof = {}
for m in ("cases", "deaths"):
    means = [dow_sum[m][i]/dow_n[m][i] if dow_n[m][i] else 0.0 for i in range(7)]
    tot = sum(means)
    dow_prof[m] = [7*x/tot for x in means]      # normalised: mean 1.0 per day

def dow_exposure(start, end, metric):
    """weeks-equivalent exposure of the inclusive date block, using the DOW profile."""
    s = 0.0
    d = start
    while d <= end:
        s += dow_prof[metric][d.weekday()]
        d += dt.timedelta(days=1)
    return s / 7.0

# ---------------------------------------------------------------- weekly series (anchor-aligned)
def series(metric, n=16, end=None):
    end = end or anchor_date
    out = []
    for i in range(n):
        e = end - dt.timedelta(days=7*i)
        v = weekly(metric, e)
        if v is None:
            break
        out.append((str(e), v))
    return list(reversed(out))

wk_cases = series("cases", 16)
wk_deaths = series("deaths", 16)

# Sunday-ending (Mon-Sun) alignment, newest complete week ending on or before anchor
last_sun = anchor_date - dt.timedelta(days=(anchor_date.weekday() + 1) % 7)
ms_cases = series("cases", 14, last_sun)
ms_deaths = series("deaths", 14, last_sun)

# auxiliary weekly aggregates on the anchor alignment
def aux_week(end):
    iso_vals = []
    for i in range(7):
        d = end - dt.timedelta(days=i)
        if d in cum["iso"]:
            iso_vals.append(cum["iso"][d])
    rec = weekly("rec", end)
    c = weekly("cases", end); dd = weekly("deaths", end)
    return dict(week_ending=str(end), cases=c, deaths=dd,
                dc=(dd/c if c else None),
                iso_mean=(sum(iso_vals)/len(iso_vals) if iso_vals else None),
                iso_n=len(iso_vals),
                yield_per_iso_day=(c/(sum(iso_vals)/len(iso_vals)*7) if iso_vals and c else None),
                recoveries=rec,
                resolutions=((dd or 0)+(rec or 0)),
                death_share_res=((dd/((dd or 0)+(rec or 0))) if (rec is not None and dd is not None and (dd+rec) > 0) else None))
aux = [aux_week(anchor_date - dt.timedelta(days=7*i)) for i in range(9)][::-1]

# ---------------------------------------------------------------- level estimators
def lvl(metric):
    m7 = weekly(metric, anchor_date)
    prev7 = weekly(metric, anchor_date - dt.timedelta(days=7))
    m14 = (interp_cum(metric, anchor_date) - interp_cum(metric, anchor_date - dt.timedelta(days=14)))/2
    m28 = (interp_cum(metric, anchor_date) - interp_cum(metric, anchor_date - dt.timedelta(days=28)))/4
    return dict(m7=m7, prev7=prev7, m14=m14, m28=m28)
L = {m: lvl(m) for m in ("cases", "deaths")}

# ---------------------------------------------------------------- growth estimators
def growth(vals):
    """vals: list of weekly levels, oldest->newest"""
    g = {}
    n = len(vals)
    g["r7_7"] = vals[-1]/vals[-2] if vals[-2] else None
    g["r14_14"] = math.sqrt((vals[-1]+vals[-2])/(vals[-3]+vals[-4])) if sum(vals[-4:-2]) else None
    g["r21_21"] = (sum(vals[-3:])/sum(vals[-6:-3]))**(1/3) if sum(vals[-6:-3]) else None
    g["r28_28"] = (sum(vals[-4:])/sum(vals[-8:-4]))**(1/4) if sum(vals[-8:-4]) else None
    # post-peak average
    peak_i = max(range(n), key=lambda i: vals[i])
    if n - 1 - peak_i >= 2:
        g["postpeak"] = (vals[-1]/vals[peak_i])**(1/(n-1-peak_i))
    # log-linear regressions
    for w in (4, 6):
        ys = [math.log(v) for v in vals[-w:]]
        xs = list(range(w))
        mx, my = sum(xs)/w, sum(ys)/w
        num = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
        den = sum((x-mx)**2 for x in xs)
        g[f"reg{w}"] = math.exp(num/den)
    vs = [v for v in g.values() if v]
    g["mean"] = sum(vs)/len(vs)
    g["n_above_1"] = sum(1 for v in vs if v > 1)
    return g

gc = growth([v for _, v in wk_cases])
gd = growth([v for _, v in wk_deaths])
gc_ms = growth([v for _, v in ms_cases])
gd_ms = growth([v for _, v in ms_deaths])

# ---------------------------------------------------------------- D/C AR(1)
dcs = [d/c for (_, c), (_, d) in zip(wk_cases, wk_deaths)][-14:]
ld = [math.log(x) for x in dcs]
xs, ys = ld[:-1], ld[1:]
n = len(xs)
mx, my = sum(xs)/n, sum(ys)/n
b = sum((x-mx)*(y-my) for x, y in zip(xs, ys)) / sum((x-mx)**2 for x in xs)
a = my - b*mx
long_run = math.exp(a/(1-b)) if abs(1-b) > 1e-9 else None
resid = [y - (a+b*x) for x, y in zip(xs, ys)]
res_sd = math.sqrt(sum(r*r for r in resid)/(n-2)) if n > 2 else None
dc_recent4 = sum(dcs[-4:])/4
dc_mean12 = sum(dcs[-12:])/len(dcs[-12:])
sumc12 = sum(v for _, v in wk_cases[-12:]); sumd12 = sum(v for _, v in wk_deaths[-12:])

# ---------------------------------------------------------------- scoring the 2026-11-17 round
prior = {}
pf = os.path.join(ROOT, "forecasts/all/numbers/2026-11-17_full.csv")
with open(pf) as fh:
    for r in csv.DictReader(fh):
        if r["type"] == "new":
            prior[(r["metric"], r["horizon"])] = {k: float(r[k]) for k in
                ("lo90","lo50","median","hi50","hi90")}
p_anchor = dt.date(2026, 11, 14)
p_block = (p_anchor + dt.timedelta(days=1), dt.date(2026, 11, 22))
score = {}
for m in ("cases", "deaths"):
    obs_end = min(anchor_date, p_block[1])
    obs = interp_cum(m, obs_end) - interp_cum(m, p_anchor)
    exp_full = dow_exposure(p_block[0], p_block[1], m)
    exp_obs = dow_exposure(p_block[0], obs_end, m)
    scaled = obs * exp_full / exp_obs
    med = prior[(m, "+1")]["median"]
    logsd = (math.log(prior[(m,"+1")]["hi90"]) - math.log(prior[(m,"+1")]["lo90"]))/3.28971
    score[m] = dict(observed_days=(obs_end - p_block[0]).days + 1,
                    observed=obs, exp_full=exp_full, exp_obs=exp_obs,
                    scaled_block=scaled, published_median=med,
                    log_err=math.log(scaled/med), published_logsd=logsd,
                    z=math.log(scaled/med)/logsd,
                    inside90=prior[(m,"+1")]["lo90"] <= scaled <= prior[(m,"+1")]["hi90"])

# ---------------------------------------------------------------- full backtest over all published rounds
bt = []
ndir = os.path.join(ROOT, "forecasts/all/numbers")
for fn in sorted(os.listdir(ndir)):
    if not fn.endswith("_full.csv"):
        continue
    fd = D(fn.split("_")[0])
    recs = {}
    with open(os.path.join(ndir, fn)) as fh:
        for r in csv.DictReader(fh):
            # early rounds (schema before 2026-09-28) also carried Uganda rows
            if r.get("country", "DRC") == "DRC" and r["type"] == "new" and r["horizon"] == "+1":
                recs[r["metric"]] = r
    if not recs:
        continue
    a_date = D(list(recs.values())[0]["anchor_date"])
    h_date = D(list(recs.values())[0]["horizon_date"])
    if h_date > anchor_date:
        continue                                   # +1 block not fully observed yet
    for m, r in recs.items():
        obs = interp_cum(m, h_date) - interp_cum(m, a_date)
        med = float(r["median"]); lo = float(r["lo90"]); hi = float(r["hi90"])
        if med <= 0 or lo <= 0 or hi <= 0 or obs <= 0:
            continue
        sd = (math.log(hi)-math.log(lo))/3.28971
        bt.append(dict(round=str(fd), metric=m, anchor=str(a_date), horizon=str(h_date),
                       observed=obs, median=med, log_err=math.log(obs/med),
                       logsd=sd, z=math.log(obs/med)/sd, inside90=(lo <= obs <= hi)))
bt_summary = {}
for m in ("cases", "deaths"):
    sub = [x for x in bt if x["metric"] == m]
    if sub:
        bt_summary[m] = dict(n=len(sub),
            mean_log_err=sum(x["log_err"] for x in sub)/len(sub),
            rms_log_err=math.sqrt(sum(x["log_err"]**2 for x in sub)/len(sub)),
            rms_z=math.sqrt(sum(x["z"]**2 for x in sub)/len(sub)),
            coverage90=sum(1 for x in sub if x["inside90"])/len(sub))
        sub7 = sub[-7:]
        bt_summary[m]["rms_z_last7"] = math.sqrt(sum(x["z"]**2 for x in sub7)/len(sub7))
        sub5 = sub[-5:]
        bt_summary[m]["rms_z_last5"] = math.sqrt(sum(x["z"]**2 for x in sub5)/len(sub5))

# ---------------------------------------------------------------- post-peak bias of the level blend
WTS = dict(m7=0.50, prev7=0.15, m14=0.13, m28=0.22)
def blend_at(metric, origin):
    try:
        m7 = weekly(metric, origin)
        p7 = weekly(metric, origin - dt.timedelta(days=7))
        m14 = (interp_cum(metric, origin) - interp_cum(metric, origin - dt.timedelta(days=14)))/2
        m28 = (interp_cum(metric, origin) - interp_cum(metric, origin - dt.timedelta(days=28)))/4
    except TypeError:
        return None
    if None in (m7, p7, m14, m28):
        return None
    return WTS["m7"]*m7 + WTS["prev7"]*p7 + WTS["m14"]*m14 + WTS["m28"]*m28

PEAK = dt.date(2026, 8, 15)
pp_bias = {}
for m in ("cases", "deaths"):
    for k in (1, 2, 3, 4):
        errs, errs_full = [], []
        o = rows[0]["date"] + dt.timedelta(days=40)
        while o + dt.timedelta(days=7*k) <= anchor_date:
            b0 = blend_at(m, o)
            fut = weekly(m, o + dt.timedelta(days=7*k))
            if b0 and fut and b0 > 0 and fut > 0:
                e = math.log(fut/b0)
                errs_full.append(e)
                if o >= PEAK:
                    errs.append(e)
            o += dt.timedelta(days=1)
        pp_bias[f"{m}_{k}"] = dict(postpeak_mean=(sum(errs)/len(errs) if errs else None),
                                   postpeak_n=len(errs),
                                   full_mean=(sum(errs_full)/len(errs_full) if errs_full else None),
                                   full_n=len(errs_full))

# ---------------------------------------------------------------- blend-weight backtest
def blend_bias(metric, wts, k, postpeak_only):
    errs = []
    o = rows[0]["date"] + dt.timedelta(days=40)
    while o + dt.timedelta(days=7*k) <= anchor_date:
        if (not postpeak_only) or o >= PEAK:
            m7 = weekly(metric, o); p7 = weekly(metric, o - dt.timedelta(days=7))
            c0 = interp_cum(metric, o); c14 = interp_cum(metric, o - dt.timedelta(days=14))
            c28 = interp_cum(metric, o - dt.timedelta(days=28))
            fut = weekly(metric, o + dt.timedelta(days=7*k))
            if None not in (m7, p7, c0, c14, c28, fut) and fut > 0:
                b0 = wts[0]*m7 + wts[1]*p7 + wts[2]*(c0-c14)/2 + wts[3]*(c0-c28)/4
                if b0 > 0:
                    errs.append(math.log(fut/b0))
        o += dt.timedelta(days=1)
    if not errs:
        return None
    mu = sum(errs)/len(errs)
    return dict(bias=mu, rms=math.sqrt(sum(e*e for e in errs)/len(errs)), n=len(errs))

CANDS = {"prior_0.50/0.15/0.13/0.22": (0.50,0.15,0.13,0.22),
         "0.55/0.13/0.12/0.20": (0.55,0.13,0.12,0.20),
         "0.60/0.13/0.10/0.17": (0.60,0.13,0.10,0.17),
         "0.70/0.10/0.05/0.15": (0.70,0.10,0.05,0.15),
         "m7_only": (1.0,0,0,0),
         "m28_only": (0,0,0,1.0)}
blend_bt = {}
for name, w in CANDS.items():
    blend_bt[name] = {}
    for m in ("cases", "deaths"):
        for k in (1, 4):
            for pp in (False, True):
                r = blend_bias(m, w, k, pp)
                blend_bt[name][f"{m}_k{k}_{'pp' if pp else 'full'}"] = r

# ---------------------------------------------------------------- phase-split (alpha) regression
def phase_reg(metric, k):
    pts = []
    o = rows[0]["date"] + dt.timedelta(days=40)
    while o + dt.timedelta(days=7*k) <= anchor_date:
        hist = [weekly(metric, o - dt.timedelta(days=7*i)) for i in range(8)]
        fut = weekly(metric, o + dt.timedelta(days=7*k))
        if None not in hist and fut and all(h > 0 for h in hist) and fut > 0:
            g = growth(list(reversed(hist)))["mean"]
            pts.append((math.log(g), math.log(fut/hist[0])/k))
        o += dt.timedelta(days=1)
    if len(pts) < 20:
        return None
    n = len(pts)
    mx = sum(p[0] for p in pts)/n; my = sum(p[1] for p in pts)/n
    sxx = sum((p[0]-mx)**2 for p in pts)
    sxy = sum((p[0]-mx)*(p[1]-my) for p in pts)
    slope = sxy/sxx; icpt = my - slope*mx
    syy = sum((p[1]-my)**2 for p in pts)
    r2 = (sxy**2/(sxx*syy)) if syy > 0 else None
    dec = [p[1] for p in pts if math.exp(p[0]) < 0.98]
    flat = [p[1] for p in pts if 0.98 <= math.exp(p[0]) <= 1.02]
    gro = [p[1] for p in pts if math.exp(p[0]) > 1.02]
    f = lambda L: (math.exp(sum(L)/len(L)) if L else None)
    return dict(n=n, slope=slope, intercept=icpt, r2=r2,
                decline_bin=f(dec), flat_bin=f(flat), growth_bin=f(gro),
                n_dec=len(dec), n_flat=len(flat), n_gro=len(gro))
alpha_reg = {f"cases_k{k}": phase_reg("cases", k) for k in (1,2,3,4)}
alpha_reg.update({f"deaths_k{k}": phase_reg("deaths", k) for k in (1,2,3,4)})

# ---------------------------------------------------------------- Uganda
ug = []
with open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_cases.csv")) as fh:
    for r in csv.DictReader(fh):
        ug.append((D(r["date"]), int(r["new_confirmed_cases"]), int(r["cumulative_confirmed_cases"])))
ug_event_days = sum(1 for _, n, _ in ug if n > 0)
ug_last_new = max(d for d, n, _ in ug if n > 0)
drc_at_ug_last = interp_cum("cases", ug_last_new)

# ---------------------------------------------------------------- output
ev = dict(
    forecast_date=str(FORECAST_DATE), cutoff=str(CUTOFF),
    anchor_date=str(anchor_date), anchor=anchor,
    anchor_weekday=anchor_date.strftime("%A"),
    horizons=[str(h) for h in horizons], days_from_anchor=days_from_anchor,
    current_week_ending=str(cwe),
    cohort_week=[str(cwe - dt.timedelta(days=6)), str(cwe)],
    publication_lag_days=pub_lag,
    monotonicity_violations=viol, gaps_last90=gaps90, blanks_last90=blanks90,
    spikes=spikes,
    dow_profile=dow_prof,
    block_exposure={m: [dow_exposure(anchor_date + dt.timedelta(days=1), horizons[0], m)] +
                       [dow_exposure(horizons[i-1] + dt.timedelta(days=1), horizons[i], m) for i in (1,2,3)]
                    for m in ("cases", "deaths")},
    weekly_cases=wk_cases, weekly_deaths=wk_deaths,
    monsun_cases=ms_cases, monsun_deaths=ms_deaths,
    aux_weeks=aux,
    levels=L,
    growth_cases=gc, growth_deaths=gd,
    growth_cases_monsun=gc_ms, growth_deaths_monsun=gd_ms,
    dc=dict(series=dcs, ar1_beta=b, ar1_longrun=long_run, resid_sd=res_sd,
            recent4=dc_recent4, mean12=dc_mean12, ratio_of_sums12=sumd12/sumc12),
    score_prior_round=score, backtest=bt, backtest_summary=bt_summary,
    postpeak_bias=pp_bias, blend_backtest=blend_bt, alpha_reg=alpha_reg,
    uganda=dict(event_days=ug_event_days, last_new=str(ug_last_new),
                drc_cases_at_last_new=drc_at_ug_last,
                drc_cases_since=anchor["cases"] - drc_at_ug_last,
                cumulative=ug[-1][2]),
)
with open(OUT, "w") as fh:
    json.dump(ev, fh, indent=1, default=str)

# ---------------------------------------------------------------- print
p = print
p(f"anchor {anchor_date} ({anchor_date.strftime('%A')})  cases {anchor['cases']}  deaths {anchor['deaths']}")
p(f"publication lag {pub_lag} d;  horizons {[str(h) for h in horizons]}  dfa {days_from_anchor}")
p(f"current_week_ending {cwe}; cohort {cwe - dt.timedelta(days=6)}..{cwe}")
p(f"monotonicity violations: {viol}")
p(f"gaps last 90d: {gaps90}   blanks: {blanks90}")
p(f"spikes: {spikes}")
p("DOW profile cases  " + " ".join(f"{x:.3f}" for x in dow_prof['cases']) + "  (Mon..Sun)")
p("DOW profile deaths " + " ".join(f"{x:.3f}" for x in dow_prof['deaths']))
p("block exposure (weeks): cases " + " ".join(f"{x:.5f}" for x in ev['block_exposure']['cases']))
p("                        deaths " + " ".join(f"{x:.5f}" for x in ev['block_exposure']['deaths']))
p("\nanchor-aligned weekly (Sat..Fri, ending Fri):")
for (e, c), (_, d) in zip(wk_cases, wk_deaths):
    p(f"  w/e {e}  cases {c:7.1f}  deaths {d:7.1f}  D/C {d/c:.4f}")
p("\nMon-Sun weekly (newest complete):")
for (e, c), (_, d) in zip(ms_cases[-8:], ms_deaths[-8:]):
    p(f"  w/e {e}  cases {c:7.1f}  deaths {d:7.1f}")
p("\naux (anchor alignment):")
for a in aux:
    p(f"  w/e {a['week_ending']} iso_mean {a['iso_mean']} yield {a['yield_per_iso_day']} rec {a['recoveries']} res {a['resolutions']} dshare {a['death_share_res']}")
p("\nlevels:", json.dumps(L, indent=1))
p("growth cases:", json.dumps(gc, indent=1))
p("growth deaths:", json.dumps(gd, indent=1))
p("growth cases Mon-Sun:", json.dumps(gc_ms, indent=1))
p("growth deaths Mon-Sun:", json.dumps(gd_ms, indent=1))
p("\nD/C:", json.dumps(ev["dc"], indent=1))
p("\nscore of 2026-11-17 round:", json.dumps(score, indent=1))
p("\nbacktest summary:", json.dumps(bt_summary, indent=1))
p("\npostpeak bias:", json.dumps(pp_bias, indent=1))
p("\nblend backtest:", json.dumps(blend_bt, indent=1))
p("\nalpha reg:", json.dumps(alpha_reg, indent=1))
p("\nuganda:", json.dumps(ev["uganda"], indent=1, default=str))
p(f"\nwrote {OUT}")
