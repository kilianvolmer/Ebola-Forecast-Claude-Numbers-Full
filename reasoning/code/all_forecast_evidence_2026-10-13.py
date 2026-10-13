#!/usr/bin/env python3
"""
Evidence screen for the COMPLETE reconciled forecast set, 2026 Bundibugyo EVD
outbreak, DR Congo.  forecast_date 2026-10-13 | cutoff 2026-10-13T01:00Z

Pure stdlib (no numpy) so it runs anywhere.

Everything current-outbreak and NATIONAL comes from
    data/processed/DRC_numerical_data_daily.csv
Provincial *composition* snapshots are external (ECDC, cited in the reasoning
file); they are used as structure only, never as a national count.

No operational biological / laboratory / clinical content anywhere.
"""
import csv, json, math, os, datetime
from datetime import date as D, timedelta as TD

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(CODE, "_evidence_2026-10-13.json")

FORECAST_DATE = D(2026, 10, 13)
CUTOFF = "2026-10-13T01:00Z"

# ---------------------------------------------------------------- load series
rows = []
with open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")) as f:
    for r in csv.DictReader(f):
        def g(k):
            v = r.get(k, "")
            return int(v) if v not in ("", None) else None
        rows.append(dict(date=D.fromisoformat(r["date"]),
                         cases=g("national_cumulative_confirmed_cases"),
                         deaths=g("national_cumulative_confirmed_deaths"),
                         rec=g("national_cumulative_recovered_cases"),
                         iso=g("national_suspected_cases_in_isolation")))
rows.sort(key=lambda r: r["date"])
rows = [r for r in rows if r["date"] <= FORECAST_DATE]

obs = {m: [(r["date"], r[m]) for r in rows if r[m] is not None] for m in ("cases", "deaths")}
iso = {r["date"]: r["iso"] for r in rows if r["iso"] is not None}

ANCHOR_DATE = max(obs["cases"][-1][0], obs["deaths"][-1][0])
ANCHOR = {m: [v for d, v in obs[m] if d == ANCHOR_DATE][0] for m in obs}

# ------------------------------------------------------------- data screen
screen = {}
for m in ("cases", "deaths"):
    s = obs[m]
    screen[m + "_n_rows"] = len(s)
    screen[m + "_first"] = s[0][0].isoformat()
    screen[m + "_last"] = s[-1][0].isoformat()
    screen[m + "_monotonic_violations"] = sum(1 for i in range(1, len(s)) if s[i][1] < s[i - 1][1])
# missing dates inside the mature phase
mature = [r["date"] for r in rows if r["date"] >= D(2026, 8, 6)]
allm = [D(2026, 8, 6) + TD(days=i) for i in range((ANCHOR_DATE - D(2026, 8, 6)).days + 1)]
screen["dates_absent_rows_since_0806"] = [d.isoformat() for d in allm if d not in set(mature)]
screen["dates_present_but_blank_cases_since_0806"] = [
    r["date"].isoformat() for r in rows if r["date"] >= D(2026, 8, 6) and r["cases"] is None]

# spike detection on observed consecutive-day increments
spikes = []
for m in ("cases", "deaths"):
    s = obs[m]
    inc = [(s[i][0], s[i][1] - s[i - 1][1]) for i in range(1, len(s)) if (s[i][0] - s[i - 1][0]).days == 1]
    for i in range(14, len(inc)):
        trail = sorted(x[1] for x in inc[i - 14:i])
        med = trail[7]
        if med > 0 and inc[i][1] > 3 * med:
            spikes.append(dict(metric=m, date=inc[i][0].isoformat(), inc=inc[i][1], trailing14_median=med))
screen["spikes_gt_3x_trailing14_median"] = spikes

# ------------------------------------------------- day-of-week profile (dense)
def dow_profile(metric, lo, hi):
    """ratio of daily increment to centred rolling-7, averaged by weekday."""
    s = dict(obs[metric])
    days = sorted(s)
    inc = {}
    for i in range(1, len(days)):
        if (days[i] - days[i - 1]).days == 1:
            inc[days[i]] = s[days[i]] - s[days[i - 1]]
    acc = {k: [] for k in range(7)}
    for d in sorted(inc):
        if not (lo <= d <= hi):
            continue
        win = [inc.get(d + TD(days=k)) for k in range(-3, 4)]
        if any(v is None for v in win):
            continue
        m7 = sum(win) / 7.0
        if m7 > 0:
            acc[d.weekday()].append(inc[d] / m7)
    prof = [sum(acc[k]) / len(acc[k]) if acc[k] else 1.0 for k in range(7)]
    mean = sum(prof) / 7.0
    return [p / mean for p in prof], {k: len(acc[k]) for k in range(7)}

DOW_LO, DOW_HI = D(2026, 8, 10), D(2026, 10, 2)   # dense stretch only
dow = {}
dow_n = {}
for m in ("cases", "deaths"):
    dow[m], dow_n[m] = dow_profile(m, DOW_LO, DOW_HI)

def dsum(metric, d0, d1):
    """sum of day-of-week weights over [d0, d1] inclusive"""
    return sum(dow[metric][(d0 + TD(days=i)).weekday()] for i in range((d1 - d0).days + 1))

# ------------------------------------------------------------------- blocks
def blocks(metric, start):
    """observed (d_from_exclusive, d_to_inclusive, total) with d_to > start"""
    s = obs[metric]
    out = []
    for i in range(1, len(s)):
        a, b = s[i - 1][0], s[i][0]
        if b > start:
            out.append((a, b, s[i][1] - s[i - 1][1]))
    return out

# ---------------------------------- quasi-Poisson log-linear fit over blocks
def fit_loglin(metric, window_days, anchor=None):
    """E[inc on day t] = exp(a + b*(t-anchor)) * dow(t); fit on blocks whose
    whole span lies within the last `window_days` days before the anchor."""
    anchor = anchor or ANCHOR_DATE
    start = anchor - TD(days=window_days)
    bl = [(a, b, n) for (a, b, n) in blocks(metric, start) if a >= start and b <= anchor]
    if not bl:
        return None
    def wsum(b_, a_, b__):
        return sum(math.exp(b_ * ((a_ + TD(days=i + 1)) - anchor).days) *
                   dow[metric][(a_ + TD(days=i + 1)).weekday()]
                   for i in range((b__ - a_).days))
    def dev(b_):
        W = [wsum(b_, a, bb) for (a, bb, n) in bl]
        tot_n = sum(n for (_, _, n) in bl)
        tot_w = sum(W)
        if tot_w <= 0:
            return 1e18
        ea = tot_n / tot_w
        d = 0.0
        for (w, (_, _, n)) in zip(W, bl):
            mu = ea * w
            d += 2 * ((n * math.log(n / mu) if n > 0 else 0.0) - (n - mu))
        return d
    lo, hi = -0.12, 0.12
    gr = (math.sqrt(5) - 1) / 2
    c, d_ = hi - gr * (hi - lo), lo + gr * (hi - lo)
    for _ in range(120):
        if dev(c) < dev(d_):
            hi = d_
        else:
            lo = c
        c, d_ = hi - gr * (hi - lo), lo + gr * (hi - lo)
    b_ = (lo + hi) / 2
    W = [wsum(b_, a, bb) for (a, bb, n) in bl]
    ea = sum(n for (_, _, n) in bl) / sum(W)
    # Pearson dispersion
    chi, k = 0.0, 0
    for (w, (_, _, n)) in zip(W, bl):
        mu = ea * w
        chi += (n - mu) ** 2 / mu
        k += 1
    phi = chi / max(k - 2, 1)
    return dict(window=window_days, n_blocks=len(bl), b_per_day=b_,
                g_per_week=math.exp(7 * b_), level7_at_anchor=ea * 7.0,
                dispersion=phi,
                total_in_window=sum(n for (_, _, n) in bl))

fits = {m: {w: fit_loglin(m, w) for w in (10, 14, 21, 28, 35)} for m in ("cases", "deaths")}

# ---------------------------------------------- DOW-adjusted daily series
def daily_allocated(metric):
    """allocate every observed block total across its days by DOW weight."""
    s = obs[metric]
    out = {}
    for i in range(1, len(s)):
        a, b, n = s[i - 1][0], s[i][0], s[i][1] - s[i - 1][1]
        days = [a + TD(days=k + 1) for k in range((b - a).days)]
        wts = [dow[metric][d.weekday()] for d in days]
        tw = sum(wts)
        for d, w in zip(days, wts):
            out[d] = n * w / tw
    return out

alloc = {m: daily_allocated(m) for m in ("cases", "deaths")}

def rolling7(metric, d):
    days = [d - TD(days=k) for k in range(7)]
    if any(x not in alloc[metric] for x in days):
        return None
    return sum(alloc[metric][x] for x in days)

roll = {m: {d.isoformat(): round(rolling7(m, d), 1)
            for d in [ANCHOR_DATE - TD(days=k) for k in range(45, -1, -1)]
            if rolling7(m, d) is not None} for m in ("cases", "deaths")}

# ------------------------------------------------- weekly (Sunday-ending)
def cum_at(metric, d):
    s = dict(obs[metric])
    if d in s:
        return float(s[d])
    days = sorted(s)
    if d < days[0] or d > days[-1]:
        return None
    # interpolate across the gap using DOW weights
    lo = max(x for x in days if x < d)
    hi = min(x for x in days if x > d)
    tot = s[hi] - s[lo]
    span = [lo + TD(days=k + 1) for k in range((hi - lo).days)]
    wts = [dow[metric][x.weekday()] for x in span]
    tw = sum(wts)
    acc = s[lo]
    for x, w in zip(span, wts):
        acc += tot * w / tw
        if x == d:
            return acc
    return None

weeks = []
w = D(2026, 8, 2)
while w <= ANCHOR_DATE:
    c0, c1 = cum_at("cases", w - TD(days=7)), cum_at("cases", w)
    d0, d1 = cum_at("deaths", w - TD(days=7)), cum_at("deaths", w)
    if None not in (c0, c1, d0, d1):
        weeks.append(dict(week_ending=w.isoformat(), cases=round(c1 - c0, 1),
                          deaths=round(d1 - d0, 1),
                          dc=round((d1 - d0) / (c1 - c0), 4) if c1 > c0 else None))
    w += TD(days=7)
for i in range(1, len(weeks)):
    weeks[i]["case_ratio"] = round(weeks[i]["cases"] / weeks[i - 1]["cases"], 4)
    weeks[i]["death_ratio"] = round(weeks[i]["deaths"] / weeks[i - 1]["deaths"], 4)

# ------------------------------------------------- robust block comparisons
def block_total(metric, d0, d1):
    """increment over (d0, d1] from the cumulative series (interpolating gaps)"""
    a, b = cum_at(metric, d0), cum_at(metric, d1)
    return None if None in (a, b) else b - a

block_cmp = {}
for m in ("cases", "deaths"):
    e = {}
    for nwk in (2, 3, 4):
        n = 7 * nwk
        recent = block_total(m, ANCHOR_DATE - TD(days=n), ANCHOR_DATE)
        prior = block_total(m, ANCHOR_DATE - TD(days=2 * n), ANCHOR_DATE - TD(days=n))
        if recent and prior:
            e[f"{nwk}w_blocks"] = dict(recent=round(recent, 1), prior=round(prior, 1),
                                       ratio=round(recent / prior, 4),
                                       g_per_week=round((recent / prior) ** (1.0 / nwk), 4))
    # post-peak average
    pk = D(2026, 8, 16)
    pkv = block_total(m, pk - TD(days=7), pk)
    nowv = block_total(m, ANCHOR_DATE - TD(days=7), ANCHOR_DATE)
    wks = (ANCHOR_DATE - pk).days / 7.0
    e["post_peak"] = dict(peak_week_ending=pk.isoformat(), peak=round(pkv, 1),
                          now=round(nowv, 1), weeks=round(wks, 4),
                          g_per_week=round((nowv / pkv) ** (1 / wks), 4))
    e["trailing7_at_anchor"] = round(nowv, 1)
    e["trailing7_7d_earlier"] = round(block_total(m, ANCHOR_DATE - TD(days=14), ANCHOR_DATE - TD(days=7)), 1)
    e["ratio_7on7"] = round(nowv / block_total(m, ANCHOR_DATE - TD(days=14), ANCHOR_DATE - TD(days=7)), 4)
    block_cmp[m] = e

# ------------------------------------------------- confirmation yield / iso
yields = []
for end in [ANCHOR_DATE - TD(days=7 * k) for k in range(5, -1, -1)]:
    tot = block_total("cases", end - TD(days=7), end)
    isod = [iso.get(end - TD(days=k)) for k in range(7)]
    isod = [v for v in isod if v is not None]
    if tot and isod:
        mi = sum(isod) / len(isod)
        yields.append(dict(week_ending=end.isoformat(), new_cases=round(tot, 1),
                           mean_iso=round(mi, 1), n_iso_days=len(isod),
                           conf_per_iso_day=round(tot / (7 * mi), 5)))

# ------------------------------------------------------ Rt proxy (Wallinga-Lipsitch)
GI_MEAN, GI_SD = 15.4, 9.3        # Lancet ID 2024 systematic review (cited)
def rt_proxy(g_week):
    a = (GI_MEAN / GI_SD) ** 2
    b = a / GI_MEAN
    r = math.log(g_week) / 7.0
    return (1 + r / b) ** a

# ------------------------------------------- provincial composition (external)
# ECDC "Ebola disease outbreak in the DRC and Uganda", page updated 2026-10-12 13:35,
# data as of 2026-10-11 (case data to 2026-10-10); earlier snapshot data as of
# 2026-10-02 recorded in reasoning/2026-10-06_all-forecast-full.md section 1.2.
PROV = {
    "2026-09-23": dict(ituri=6032, nk=1480, other=378, ituri_d=2882, nk_d=854, other_d=63,
                       national=7890, national_d=3799),
    "2026-10-02": dict(ituri=6370, nk=1657, other=415, ituri_d=2933, nk_d=979, other_d=168,
                       national=8442, national_d=4080),
    "2026-10-10": dict(ituri=6639, nk=1883, other=456, ituri_d=3074, nk_d=1075, other_d=187,
                       national=8978, national_d=4336),
}
# consistency: provincial parts must sum to the in-repo national totals
prov_check = {}
for k, v in PROV.items():
    prov_check[k] = dict(sum_cases=v["ituri"] + v["nk"] + v["other"], repo_cases=v["national"],
                         sum_deaths=v["ituri_d"] + v["nk_d"] + v["other_d"], repo_deaths=v["national_d"],
                         cases_ok=(v["ituri"] + v["nk"] + v["other"] == v["national"]),
                         deaths_ok=(v["ituri_d"] + v["nk_d"] + v["other_d"] == v["national_d"]))

def bloc_window(d0, d1):
    a, b = PROV[d0.isoformat()], PROV[d1.isoformat()]
    ds = dsum("cases", d0 + TD(days=1), d1)
    out = {}
    for k, kk in (("ituri", "ituri"), ("nk", "nk"), ("other", "other")):
        out[k] = (b[kk] - a[kk]) * 7.0 / ds
    out["national"] = (b["national"] - a["national"]) * 7.0 / ds
    out["dow_sum"] = ds
    out["days"] = (d1 - d0).days
    out["midpoint"] = (d0 + TD(days=(d1 - d0).days / 2 + 0.5)).isoformat() if False else None
    return out

W1 = bloc_window(D(2026, 9, 23), D(2026, 10, 2))    # 9 days
W2 = bloc_window(D(2026, 10, 2), D(2026, 10, 10))   # 8 days
mid1 = D(2026, 9, 23) + TD(days=5)      # 09-28 (midpoint of 09-24..10-02)
mid2 = D(2026, 10, 2) + TD(days=4)      # 10-06 (midpoint of 10-03..10-10, rounded)
sep_wk = (mid2 - mid1).days / 7.0
bloc_growth = {k: (W2[k] / W1[k]) ** (1.0 / sep_wk) for k in ("ituri", "nk", "other", "national")}

# shorter pair: 09-27..10-02 (6 d) vs 10-03..10-10 (8 d) uses the 09-26 repo row
# (provincial 09-26 is not published by ECDC, so only the 09-23 / 10-02 / 10-10 triple is used)

# provincial reported CFR at the anchor
cfr_prov = {k: PROV["2026-10-10"][k + "_d"] / PROV["2026-10-10"][k]
            for k in ("ituri", "nk", "other")}

# -------------------------------------------------------- prior-round scoring
PRIOR = os.path.join(ROOT, "forecasts/all/numbers/2026-10-06_full.csv")
prior_rows = list(csv.DictReader(open(PRIOR)))
prior_anchor = {"cases": 8442, "deaths": 4080}     # from the 2026-10-06 round
QN = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
      "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
QP = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
scoring = {}
for m in ("cases", "deaths"):
    # prior +1 block 2026-10-03 .. 2026-10-11; observed through 2026-10-10, so
    # 2026-10-11 is completed from the anchor-week daily mean x its DOW factor
    obs_part = ANCHOR[m] - prior_anchor[m]                         # 10-03 .. 10-10
    lvl = block_total(m, ANCHOR_DATE - TD(days=7), ANCHOR_DATE) / 7.0
    tail = lvl * dow[m][D(2026, 10, 11).weekday()]
    realised = obs_part + tail
    row = [r for r in prior_rows if r["metric"] == m and r["type"] == "new" and r["horizon"] == "+1"][0]
    qs = [float(row[q]) for q in QN]
    pit = None
    for q, p in zip(qs, QP):
        if realised <= q:
            pit = p
            break
    scoring[m] = dict(block="2026-10-03..2026-10-11", observed_part=obs_part,
                      completed_tail=round(tail, 1), realised=round(realised, 1),
                      median=float(row["median"]),
                      ratio_median_over_realised=round(float(row["median"]) / realised, 4),
                      log_error=round(math.log(realised / float(row["median"])), 4),
                      pit_bucket=("<=%d" % pit) if pit else ">95",
                      band90=[float(row["lo90"]), float(row["hi90"])])
    # prior +2 (2026-10-12..10-18) becomes this round's +1 window partially
scoring["prior_published_log_sd_plus1"] = dict(cases=0.226, deaths=0.241)

# ------------------------------------------------------------- Uganda exposure
ug = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_cases.csv"))))
ug_newdays = [r["date"] for r in ug if int(r["new_confirmed_cases"]) > 0]
ug_last_new = max(ug_newdays)
drc_at_ug_last = cum_at("cases", D.fromisoformat(ug_last_new))
uganda = dict(n_report_days_with_new_cases=len(ug_newdays),
              last_new_case_date=ug_last_new,
              cumulative_cases=int(ug[-1]["cumulative_confirmed_cases"]),
              drc_cumulative_at_that_date=drc_at_ug_last,
              drc_cases_since_with_zero_uganda=ANCHOR["cases"] - drc_at_ug_last,
              series_end=ug[-1]["date"])

# ------------------------------------------------------------------- output
ev = dict(
    forecast_date=FORECAST_DATE.isoformat(), cutoff=CUTOFF,
    anchor_date=ANCHOR_DATE.isoformat(), anchor_cases=ANCHOR["cases"], anchor_deaths=ANCHOR["deaths"],
    horizons=[d.isoformat() for d in (D(2026, 10, 18), D(2026, 10, 25), D(2026, 11, 1), D(2026, 11, 8))],
    days_from_anchor=[(d - ANCHOR_DATE).days for d in (D(2026, 10, 18), D(2026, 10, 25), D(2026, 11, 1), D(2026, 11, 8))],
    current_week_ending=D(2026, 10, 11).isoformat(),
    screen=screen, dow=dow, dow_n=dow_n, dow_window=[DOW_LO.isoformat(), DOW_HI.isoformat()],
    fits=fits, rolling7=roll, weeks=weeks, block_cmp=block_cmp, yields=yields,
    prov=PROV, prov_check=prov_check,
    bloc_windows=dict(w_2026_09_24__10_02=W1, w_2026_10_03__10_10=W2,
                      midpoints=[mid1.isoformat(), mid2.isoformat()], sep_weeks=sep_wk,
                      growth_per_week={k: round(v, 4) for k, v in bloc_growth.items()}),
    cfr_prov={k: round(v, 4) for k, v in cfr_prov.items()},
    scoring=scoring, uganda=uganda,
    rt_examples={str(g): round(rt_proxy(g), 4) for g in (0.90, 0.94, 0.96, 0.98, 1.00, 1.02, 1.05)},
)
json.dump(ev, open(OUT, "w"), indent=1)

# ------------------------------------------------------------------- report
print("anchor", ANCHOR_DATE, ANCHOR)
print("screen", json.dumps({k: v for k, v in screen.items() if "spike" not in k}, indent=1))
print("spikes", screen["spikes_gt_3x_trailing14_median"])
print("\nDOW cases", [round(x, 4) for x in dow["cases"]], dow_n["cases"])
print("DOW deaths", [round(x, 4) for x in dow["deaths"]])
print("\nweekly:")
for w_ in weeks:
    print(" ", w_)
print("\nblock comparisons:")
print(json.dumps(block_cmp, indent=1))
print("\nlog-linear fits:")
for m in fits:
    for w_, f in fits[m].items():
        if f:
            print(f"  {m:6s} win={w_:3d} n_blk={f['n_blocks']:2d} g/wk={f['g_per_week']:.4f} "
                  f"L7={f['level7_at_anchor']:.1f} phi={f['dispersion']:.2f}")
print("\nrolling7 cases (last 20):", list(roll["cases"].items())[-20:])
print("\nrolling7 deaths (last 12):", list(roll["deaths"].items())[-12:])
print("\nyields:", json.dumps(yields, indent=1))
print("\nprov_check:", json.dumps(prov_check, indent=1))
print("\nbloc windows:", json.dumps(ev["bloc_windows"], indent=1))
print("prov CFR:", ev["cfr_prov"])
print("\nscoring:", json.dumps(scoring, indent=1))
print("\nuganda:", json.dumps(uganda, indent=1))
print("\nRt:", ev["rt_examples"])
print("\nwrote", OUT)
