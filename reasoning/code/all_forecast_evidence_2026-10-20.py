#!/usr/bin/env python3
"""Evidence screen for the 2026-10-20 combined forecast round (DRC, BDBV 2026).

Reads ONLY in-repo data. Produces _evidence_2026-10-20.json plus a printed report:
  * data-quality screen (monotonicity, gaps, spikes)
  * Sunday-ending weekly series for confirmed cases and deaths
  * day-of-week profile, DOW-adjusted rolling-7
  * gap-aware quasi-Poisson log-linear growth fits over several windows
  * block-ratio growth estimators
  * confirmation yield per suspect-in-isolation day
  * scoring of the 2026-10-13 prior round (+1 horizon = the anchor date of this round)
"""
import csv, json, math, datetime as dt
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
OUT = REPO / "reasoning/code/_evidence_2026-10-20.json"

FORECAST_DATE = dt.date(2026, 10, 20)
CUTOFF = "2026-10-20T01:00Z"

# ---------------------------------------------------------------- load
rows = list(csv.DictReader(open(SERIES)))
dates, C, D, REC, ISO = [], {}, {}, {}, {}
for r in rows:
    d = dt.date.fromisoformat(r["date"])
    dates.append(d)
    def g(k):
        v = r[k].strip()
        return int(v) if v else None
    C[d] = g("national_cumulative_confirmed_cases")
    D[d] = g("national_cumulative_confirmed_deaths")
    REC[d] = g("national_cumulative_recovered_cases")
    ISO[d] = g("national_suspected_cases_in_isolation")
dates.sort()

obsC = [d for d in dates if C[d] is not None]
obsD = [d for d in dates if D[d] is not None]
ANCHOR = max(d for d in dates if (C[d] is not None or D[d] is not None) and d <= FORECAST_DATE)
anchor_cases, anchor_deaths = C[ANCHOR], D[ANCHOR]

report = {"forecast_date": str(FORECAST_DATE), "cutoff": CUTOFF,
          "anchor_date": str(ANCHOR), "anchor_cases": anchor_cases,
          "anchor_deaths": anchor_deaths,
          "series_first": str(dates[0]), "series_last": str(dates[-1]),
          "n_rows": len(dates), "n_obs_cases": len(obsC), "n_obs_deaths": len(obsD)}

# ------------------------------------------------- data-quality screen
viol = []
for s, name in ((C, "cases"), (D, "deaths")):
    o = [d for d in dates if s[d] is not None]
    for a, b in zip(o, o[1:]):
        if s[b] < s[a]:
            viol.append((name, str(a), str(b), s[a], s[b]))
report["monotonicity_violations"] = viol

# missing calendar days and blank rows in the last 45 days
recent = [d for d in dates if d >= ANCHOR - dt.timedelta(days=45)]
cal = [ANCHOR - dt.timedelta(days=i) for i in range(45, -1, -1)]
report["missing_rows_last45"] = [str(d) for d in cal if d not in C]
report["blank_value_rows_last45"] = [str(d) for d in recent if C[d] is None or D[d] is None]

# ------------------------------------------- block increments & spikes
def blocks(series):
    """(start_exclusive, end_inclusive, ndays, delta) for consecutive observed pairs."""
    o = [d for d in dates if series[d] is not None]
    return [(a, b, (b - a).days, series[b] - series[a]) for a, b in zip(o, o[1:])]

bC, bD = blocks(C), blocks(D)
# per-day average increments attributed over the block
def daily_from_blocks(bl):
    out = {}
    for a, b, n, delta in bl:
        for i in range(1, n + 1):
            out[a + dt.timedelta(days=i)] = delta / n
    return out
dC, dD = daily_from_blocks(bC), daily_from_blocks(bD)

spikes = []
for a, b, n, delta in bC:
    if n == 1 and b >= ANCHOR - dt.timedelta(days=60):
        hist = [dC[b - dt.timedelta(days=i)] for i in range(1, 15) if (b - dt.timedelta(days=i)) in dC]
        if hist:
            med = sorted(hist)[len(hist) // 2]
            if med > 0 and delta > 3 * med:
                spikes.append((str(b), delta, round(med, 1)))
report["spikes_last60d"] = spikes

# ----------------------------------------------- weekly Sunday series
def cum_on(series, d):
    """Cumulative on date d, interpolating linearly across observed blocks if needed."""
    o = [x for x in dates if series[x] is not None]
    if d in series and series[d] is not None:
        return float(series[d])
    before = [x for x in o if x < d]
    after = [x for x in o if x > d]
    if not before:
        return float(series[o[0]])
    if not after:
        return None
    a, b = before[-1], after[0]
    f = (d - a).days / (b - a).days
    return series[a] + f * (series[b] - series[a])

sundays = [d for d in dates if d.weekday() == 6 and d >= dt.date(2026, 7, 26) and d <= ANCHOR]
weekly = []
for prev, cur in zip(sundays, sundays[1:]):
    wc = cum_on(C, cur) - cum_on(C, prev)
    wd = cum_on(D, cur) - cum_on(D, prev)
    weekly.append({"week_ending": str(cur), "cases": round(wc, 1), "deaths": round(wd, 1),
                   "dc_ratio": round(wd / wc, 4) if wc else None})
for i in range(1, len(weekly)):
    weekly[i]["case_ratio"] = round(weekly[i]["cases"] / weekly[i - 1]["cases"], 4)
    weekly[i]["death_ratio"] = round(weekly[i]["deaths"] / weekly[i - 1]["deaths"], 4)
report["weekly"] = weekly

# ------------------------------------------------- day-of-week profile
def dow_profile(dmap, lo, hi):
    """Ratio of daily increment to centred rolling-7, averaged by weekday, normalised to mean 1."""
    ds = sorted(d for d in dmap if lo <= d <= hi)
    rat = {i: [] for i in range(7)}
    for d in ds:
        win = [d + dt.timedelta(days=k) for k in range(-3, 4)]
        if all(w in dmap for w in win):
            m = sum(dmap[w] for w in win) / 7.0
            if m > 0:
                rat[d.weekday()].append(dmap[d] / m)
    prof = [sum(rat[i]) / len(rat[i]) if rat[i] else 1.0 for i in range(7)]
    mu = sum(prof) / 7.0
    return [p / mu for p in prof]

DOW_LO, DOW_HI = dt.date(2026, 8, 10), dt.date(2026, 10, 18)
profC = dow_profile(dC, DOW_LO, DOW_HI)
profD = dow_profile(dD, DOW_LO, DOW_HI)
report["dow_cases"] = [round(x, 4) for x in profC]     # Mon..Sun
report["dow_deaths"] = [round(x, 4) for x in profD]
report["dow_window"] = [str(DOW_LO), str(DOW_HI)]

def dow_adj_rolling7(dmap, prof):
    out = {}
    for d in sorted(dmap):
        win = [d - dt.timedelta(days=k) for k in range(7)]
        if all(w in dmap for w in win):
            out[d] = sum(dmap[w] / prof[w.weekday()] for w in win)
    return out

r7C, r7D = dow_adj_rolling7(dC, profC), dow_adj_rolling7(dD, profD)
report["rolling7_cases"] = {str(d): round(v, 1) for d, v in sorted(r7C.items()) if d >= dt.date(2026, 9, 10)}
report["rolling7_deaths"] = {str(d): round(v, 1) for d, v in sorted(r7D.items()) if d >= dt.date(2026, 9, 10)}

# ------------------------------- gap-aware quasi-Poisson log-linear fit
def qpois_fit(bl, prof, window_days, end=ANCHOR):
    """Fit log mu(t) = a + r t on BLOCK totals (exposure = sum of DOW weights),
    by IRLS for a Poisson log-link with an offset; returns weekly growth + dispersion."""
    lo = end - dt.timedelta(days=window_days)
    use = [(a, b, n, delta) for (a, b, n, delta) in bl if a >= lo and b <= end]
    if len(use) < 3:
        return None
    t0 = (end - dt.timedelta(days=window_days // 2))
    X, Y, E = [], [], []
    for a, b, n, delta in use:
        mid = a + dt.timedelta(days=(n + 1) / 2.0)
        X.append((mid - t0).days + ((n + 1) / 2.0 - int((n + 1) / 2.0)))
        Y.append(delta)
        E.append(sum(prof[(a + dt.timedelta(days=i)).weekday()] for i in range(1, n + 1)))
    a0, r0 = math.log(max(sum(Y) / sum(E), 1e-9)), 0.0
    for _ in range(60):
        mu = [E[i] * math.exp(a0 + r0 * X[i]) for i in range(len(X))]
        s11 = sum(mu); s12 = sum(mu[i] * X[i] for i in range(len(X)))
        s22 = sum(mu[i] * X[i] ** 2 for i in range(len(X)))
        g1 = sum(Y[i] - mu[i] for i in range(len(X)))
        g2 = sum((Y[i] - mu[i]) * X[i] for i in range(len(X)))
        det = s11 * s22 - s12 * s12
        if abs(det) < 1e-12: break
        da, dr = (s22 * g1 - s12 * g2) / det, (-s12 * g1 + s11 * g2) / det
        a0 += da; r0 += dr
        if abs(da) < 1e-10 and abs(dr) < 1e-10: break
    mu = [E[i] * math.exp(a0 + r0 * X[i]) for i in range(len(X))]
    k = max(len(X) - 2, 1)
    disp = sum((Y[i] - mu[i]) ** 2 / mu[i] for i in range(len(X))) / k
    level7 = 7.0 * math.exp(a0 + r0 * (end - t0).days) * (sum(prof) / 7.0)
    return {"weekly_growth": round(math.exp(7 * r0), 4), "r_per_day": round(r0, 6),
            "dispersion": round(disp, 3), "n_blocks": len(X), "level_weekly_at_end": round(level7, 1)}

fits = {}
for w in (10, 14, 21, 28, 35):
    fits[f"cases_{w}d"] = qpois_fit(bC, profC, w)
    fits[f"deaths_{w}d"] = qpois_fit(bD, profD, w)
report["qpois_fits"] = fits

# --------------------------------------------------- block estimators
def block_sum(series, start_excl, end_incl):
    return cum_on(series, end_incl) - cum_on(series, start_excl)

est = {}
for name, series, lab in ((("cases"), C, "cases"), (("deaths"), D, "deaths")):
    cur4 = block_sum(series, ANCHOR - dt.timedelta(days=28), ANCHOR)
    prev4 = block_sum(series, ANCHOR - dt.timedelta(days=56), ANCHOR - dt.timedelta(days=28))
    cur3 = block_sum(series, ANCHOR - dt.timedelta(days=21), ANCHOR)
    prev3 = block_sum(series, ANCHOR - dt.timedelta(days=42), ANCHOR - dt.timedelta(days=21))
    cur2 = block_sum(series, ANCHOR - dt.timedelta(days=14), ANCHOR)
    prev2 = block_sum(series, ANCHOR - dt.timedelta(days=28), ANCHOR - dt.timedelta(days=14))
    cur1 = block_sum(series, ANCHOR - dt.timedelta(days=7), ANCHOR)
    prev1 = block_sum(series, ANCHOR - dt.timedelta(days=14), ANCHOR - dt.timedelta(days=7))
    est[name] = {
        "w1_cur": round(cur1, 1), "w1_prev": round(prev1, 1), "ratio_7_7": round(cur1 / prev1, 4),
        "block2_ratio_per_week": round((cur2 / prev2) ** 0.5, 4), "cur2": round(cur2, 1), "prev2": round(prev2, 1),
        "block3_ratio_per_week": round((cur3 / prev3) ** (1 / 3), 4), "cur3": round(cur3, 1), "prev3": round(prev3, 1),
        "block4_ratio_per_week": round((cur4 / prev4) ** 0.25, 4), "cur4": round(cur4, 1), "prev4": round(prev4, 1),
    }
# post-peak average (weekly peak 2026-08-16)
peak = dt.date(2026, 8, 16)
nwk = (ANCHOR - peak).days / 7.0
for name, series in (("cases", C), ("deaths", D)):
    peak_w = block_sum(series, peak - dt.timedelta(days=7), peak)
    anch_w = block_sum(series, ANCHOR - dt.timedelta(days=7), ANCHOR)
    est[name]["post_peak_avg_per_week"] = round((anch_w / peak_w) ** (1 / nwk), 4)
    est[name]["peak_week"] = round(peak_w, 1)
    est[name]["anchor_week"] = round(anch_w, 1)
    est[name]["weeks_since_peak"] = round(nwk, 3)

# log-linear regression over the last 4 Sunday weekly levels
def ols_log(vals):
    n = len(vals); xs = list(range(n)); ys = [math.log(v) for v in vals]
    mx, my = sum(xs) / n, sum(ys) / n
    b = sum((xs[i] - mx) * (ys[i] - my) for i in range(n)) / sum((x - mx) ** 2 for x in xs)
    return math.exp(b)
last4C = [w["cases"] for w in weekly[-4:]]
last4D = [w["deaths"] for w in weekly[-4:]]
est["cases"]["reg4_weekly"] = round(ols_log(last4C), 4)
est["deaths"]["reg4_weekly"] = round(ols_log(last4D), 4)
est["cases"]["last4_weekly"] = last4C
est["deaths"]["last4_weekly"] = last4D
last6C = [w["cases"] for w in weekly[-6:]]
last6D = [w["deaths"] for w in weekly[-6:]]
est["cases"]["reg6_weekly"] = round(ols_log(last6C), 4)
est["deaths"]["reg6_weekly"] = round(ols_log(last6D), 4)
report["estimators"] = est

# ------------------------------- confirmation yield per isolation-day
yields = []
for wk_end in sundays[-8:]:
    st = wk_end - dt.timedelta(days=7)
    newc = block_sum(C, st, wk_end)
    iso = [ISO[st + dt.timedelta(days=i)] for i in range(1, 8)
           if (st + dt.timedelta(days=i)) in ISO and ISO[st + dt.timedelta(days=i)] is not None]
    if iso:
        mi = sum(iso) / len(iso)
        yields.append({"week_ending": str(wk_end), "new_cases": round(newc, 1),
                       "mean_isolation": round(mi, 1), "conf_per_iso_day": round(newc / (7 * mi), 4)})
report["confirmation_yield"] = yields

# ---------------------------------------------- score the prior round
prior_num = REPO / "forecasts/all/numbers/2026-10-13_full.csv"
prior_anchor = dt.date(2026, 10, 10)
score = {}
if prior_num.exists():
    pr = list(csv.DictReader(open(prior_num)))
    qcols = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
             "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
    qlev  = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]
    for row in pr:
        if row["type"] != "new" or row["horizon"] != "+1":
            continue
        m = row["metric"]
        hd = dt.date.fromisoformat(row["horizon_date"])      # 2026-10-18
        series = C if m == "cases" else D
        realised = series[hd] - series[prior_anchor]
        vals = [float(row[c]) for c in qcols]
        med = float(row["median"])
        # PIT bracket by interpolation
        pit = None
        if realised <= vals[0]: pit = 0.0
        elif realised >= vals[-1]: pit = 100.0
        else:
            for i in range(len(vals) - 1):
                if vals[i] <= realised <= vals[i + 1]:
                    f = (realised - vals[i]) / (vals[i + 1] - vals[i]) if vals[i+1] > vals[i] else 0
                    pit = qlev[i] + f * (qlev[i + 1] - qlev[i]); break
        logsd = (math.log(vals[-1]) - math.log(vals[0])) / 3.28971
        score[m] = {"horizon_date": str(hd), "days": (hd - prior_anchor).days,
                    "median": med, "realised": realised,
                    "log_error_median_over_realised": round(math.log(med / realised), 4),
                    "pit_percentile": round(pit, 1), "published_log_sd": round(logsd, 4),
                    "sigma_miss": round(math.log(realised / med) / logsd, 3),
                    "lo90": vals[0], "hi90": vals[-1]}
report["prior_score_2026-10-13"] = score

# ---------------------------------------- horizons for this round
def sundays_after(d, n):
    out, x = [], d + dt.timedelta(days=1)
    while len(out) < n:
        if x.weekday() == 6: out.append(x)
        x += dt.timedelta(days=1)
    return out
H = sundays_after(FORECAST_DATE, 4)
report["horizons"] = [{"horizon": f"+{i+1}", "horizon_date": str(h),
                       "days_from_anchor": (h - ANCHOR).days} for i, h in enumerate(H)]
cwe = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
report["current_week_ending"] = str(cwe)

OUT.write_text(json.dumps(report, indent=2))

# ---------------------------------------------------------- printout
print("ANCHOR", ANCHOR, "cases", anchor_cases, "deaths", anchor_deaths)
print("horizons:", [(h['horizon'], h['horizon_date'], h['days_from_anchor']) for h in report['horizons']])
print("current_week_ending", report["current_week_ending"])
print("\nmonotonicity violations:", viol)
print("missing rows last45:", report["missing_rows_last45"])
print("blank value rows last45:", report["blank_value_rows_last45"])
print("spikes last60d:", spikes)
print("\nWEEKLY (Sunday-ending)")
for w in weekly:
    print(f"  {w['week_ending']}  cases {w['cases']:>6}  r {w.get('case_ratio','  -  ')}   "
          f"deaths {w['deaths']:>6}  r {w.get('death_ratio','  -  ')}   D/C {w['dc_ratio']}")
print("\nDOW cases  Mon..Sun:", [round(x,4) for x in profC])
print("DOW deaths Mon..Sun:", [round(x,4) for x in profD])
print("\nDOW-adjusted rolling-7 (cases) last 20:")
ks = sorted(r7C)[-20:]
print("  " + "  ".join(f"{str(k)[5:]}:{r7C[k]:.0f}" for k in ks))
print("DOW-adjusted rolling-7 (deaths) last 20:")
ks = sorted(r7D)[-20:]
print("  " + "  ".join(f"{str(k)[5:]}:{r7D[k]:.0f}" for k in ks))
print("\nQUASI-POISSON FITS")
for k, v in fits.items():
    if v: print(f"  {k:12s} g/wk {v['weekly_growth']:.4f}  disp {v['dispersion']:.2f}  "
                f"n {v['n_blocks']}  level7 {v['level_weekly_at_end']}")
print("\nBLOCK ESTIMATORS")
for m in ("cases", "deaths"):
    e = est[m]
    print(f"  {m}: 7/7 {e['ratio_7_7']}  (w1 {e['w1_cur']} vs {e['w1_prev']})")
    print(f"       2wk-block/wk {e['block2_ratio_per_week']} ({e['cur2']} vs {e['prev2']})"
          f"  3wk {e['block3_ratio_per_week']} ({e['cur3']} vs {e['prev3']})"
          f"  4wk {e['block4_ratio_per_week']} ({e['cur4']} vs {e['prev4']})")
    print(f"       post-peak avg {e['post_peak_avg_per_week']} over {e['weeks_since_peak']} wk "
          f"(peak wk {e['peak_week']} -> anchor wk {e['anchor_week']})")
    print(f"       reg on last4 {e['reg4_weekly']} {e['last4_weekly']}   reg on last6 {e['reg6_weekly']}")
print("\nCONFIRMATION YIELD")
for y in yields:
    print(f"  {y['week_ending']}  new {y['new_cases']:>6}  mean_iso {y['mean_isolation']:>7}  "
          f"yield {y['conf_per_iso_day']}")
print("\nPRIOR (2026-10-13) +1 SCORE")
for m, s in score.items():
    print(f"  {m}: median {s['median']} realised {s['realised']} "
          f"logerr(med/real) {s['log_error_median_over_realised']:+.4f} "
          f"PIT {s['pit_percentile']}  sigma {s['sigma_miss']:+.2f}  90% [{s['lo90']},{s['hi90']}]")
print("\nwrote", OUT)
