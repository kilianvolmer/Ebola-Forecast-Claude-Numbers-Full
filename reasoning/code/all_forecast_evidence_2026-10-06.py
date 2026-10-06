#!/usr/bin/env python3
"""
Evidence / data-screen script for the COMPLETE reconciled forecast set
2026 Bundibugyo EVD outbreak, DR Congo.

forecast_date = 2026-10-06   information cutoff = 2026-10-06T01:00Z

Produces reasoning/code/_evidence_2026-10-06.json, consumed by
  all_forecast_backtest_2026-10-06.py  and  all_forecast_2026-10-06.py

ALL current-outbreak national counts come from the in-repo series
  data/processed/DRC_numerical_data_daily.csv
Provincial composition (structure only, never a national count target) is
supplied as literals from cited public sources; see the reasoning file.
No operational biological / clinical / laboratory content is used anywhere.
"""
import csv, json, math, datetime, os, statistics

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
UGA = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_cases.csv")
UGV = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_numerical_values.csv")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_evidence_2026-10-06.json")

D = datetime.date
TD = datetime.timedelta

FORECAST_DATE = D(2026, 10, 6)
CUTOFF = "2026-10-06T01:00Z"

# ----------------------------------------------------------------------------
# 1. Load the national series
# ----------------------------------------------------------------------------
cases, deaths, recov, iso = {}, {}, {}, {}
rows = list(csv.DictReader(open(SRC)))
for r in rows:
    d = D.fromisoformat(r["date"])
    if d > FORECAST_DATE:            # cutoff discipline
        continue
    def g(k):
        v = r[k].strip()
        return int(v) if v else None
    if g("national_cumulative_confirmed_cases") is not None:
        cases[d] = g("national_cumulative_confirmed_cases")
    if g("national_cumulative_confirmed_deaths") is not None:
        deaths[d] = g("national_cumulative_confirmed_deaths")
    if g("national_cumulative_recovered_cases") is not None:
        recov[d] = g("national_cumulative_recovered_cases")
    if g("national_suspected_cases_in_isolation") is not None:
        iso[d] = g("national_suspected_cases_in_isolation")

anchor_date = max(set(cases) | set(deaths))
anchor_cases = cases[anchor_date]
anchor_deaths = deaths[anchor_date]

# ----------------------------------------------------------------------------
# 2. Data-quality screen
# ----------------------------------------------------------------------------
def monotonicity_violations(series):
    ks = sorted(series)
    return [(str(ks[i]), series[ks[i - 1]], series[ks[i]])
            for i in range(1, len(ks)) if series[ks[i]] < series[ks[i - 1]]]

screen = {
    "n_case_rows": len(cases), "n_death_rows": len(deaths),
    "first_date": str(min(cases)), "anchor_date": str(anchor_date),
    "case_monotonicity_violations": monotonicity_violations(cases),
    "death_monotonicity_violations": monotonicity_violations(deaths),
    "isolation_last_date": str(max(iso)), "recovered_last_date": str(max(recov)),
}

# daily increments on consecutive-day pairs only
def daily_increments(series):
    out = {}
    ks = sorted(series)
    for i in range(1, len(ks)):
        if (ks[i] - ks[i - 1]).days == 1:
            out[ks[i]] = series[ks[i]] - series[ks[i - 1]]
    return out

dc = daily_increments(cases)
dd = daily_increments(deaths)

# spike screen: increment vs trailing-14 median
def spikes(inc, k=3.0):
    ks = sorted(inc); out = []
    for i, d in enumerate(ks):
        prev = [inc[x] for x in ks[max(0, i - 14):i]]
        if len(prev) >= 7:
            m = statistics.median(prev)
            if m > 0 and inc[d] > k * m:
                out.append({"date": str(d), "value": inc[d], "trailing14_median": m})
    return out

screen["case_spikes_x3"] = spikes(dc)
screen["death_spikes_x3"] = spikes(dd)

# ----------------------------------------------------------------------------
# 3. Interpolate the cumulative series onto every day (for exact 7-day windows)
# ----------------------------------------------------------------------------
def densify(series):
    ks = sorted(series)
    out = {}
    for i in range(len(ks) - 1):
        a, b = ks[i], ks[i + 1]
        n = (b - a).days
        for j in range(n):
            out[a + TD(days=j)] = series[a] + (series[b] - series[a]) * j / n
    out[ks[-1]] = float(series[ks[-1]])
    return out

Cd, Dd = densify(cases), densify(deaths)

def win(dense, end, days=7):
    a = end - TD(days=days)
    if a not in dense or end not in dense:
        return None
    return dense[end] - dense[a]

# weekly (Sunday-ending) totals
weekly = []
s = D(2026, 6, 7)
while s <= anchor_date:
    c, k = win(Cd, s), win(Dd, s)
    if c is not None:
        weekly.append({"week_ending": str(s), "cases": round(c, 1), "deaths": round(k, 1)})
    s += TD(days=7)

# rolling-7 series
roll = []
d = min(Cd) + TD(days=7)
while d <= anchor_date:
    roll.append({"date": str(d), "c7": round(win(Cd, d), 1), "d7": round(win(Dd, d), 1)})
    d += TD(days=1)

L0_cases = win(Cd, anchor_date)      # trailing-7 confirmed cases to the anchor
L0_deaths = win(Dd, anchor_date)

# ----------------------------------------------------------------------------
# 4. Growth estimators on the rolling-7 level
# ----------------------------------------------------------------------------
def ols_loglin(dense, end, ndays):
    """weekly growth factor from an OLS fit of ln(rolling-7) over the last ndays"""
    xs, ys = [], []
    for j in range(ndays):
        d = end - TD(days=j)
        v = win(dense, d)
        if v is None or v <= 0:
            return None
        xs.append(-j); ys.append(math.log(v))
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return math.exp(7.0 * sxy / sxx)

def growth_set(dense, end):
    r77 = win(dense, end) / win(dense, end - TD(days=7))
    out = {"ratio_7on7": r77}
    for n in (10, 14, 21, 28):
        out[f"ols_{n}d"] = ols_loglin(dense, end, n)
    return out

gc_set = growth_set(Cd, anchor_date)
gd_set = growth_set(Dd, anchor_date)

def logmean(vals):
    vals = [v for v in vals if v]
    return math.exp(sum(math.log(v) for v in vals) / len(vals))

# ----------------------------------------------------------------------------
# 5. Day-of-week profile (multiplicative, 56 days to the anchor)
# ----------------------------------------------------------------------------
def dow_profile(inc, end, ndays=56):
    buckets = {i: [] for i in range(7)}
    for j in range(ndays):
        d = end - TD(days=j)
        if d in inc:
            # de-trend by the centred rolling-7 mean
            base = win(Cd if inc is dc else Dd, d + TD(days=3))
            if base is None:
                base = win(Cd if inc is dc else Dd, end)
            buckets[d.weekday()].append(inc[d] / (base / 7.0))
    prof = {}
    for i in range(7):
        prof[i] = statistics.mean(buckets[i]) if buckets[i] else 1.0
    m = statistics.mean(prof.values())
    return {i: prof[i] / m for i in range(7)}   # 0=Mon .. 6=Sun

dowC = dow_profile(dc, anchor_date)
dowD = dow_profile(dd, anchor_date)

# ----------------------------------------------------------------------------
# 6. Reported death-to-case relationship
# ----------------------------------------------------------------------------
dc_ratio = []
s = D(2026, 8, 2)
while s <= anchor_date:
    c, k = win(Cd, s), win(Dd, s)
    if c:
        dc_ratio.append({"week_ending": str(s), "ratio": round(k / c, 4)})
    s += TD(days=7)

# phi against a 0.85/0.15 contemporaneous/lagged case kernel
def phi_series(end, nweeks=8, w0=0.85):
    out = []
    for j in range(nweeks):
        e = end - TD(days=7 * j)
        c0, c1, k = win(Cd, e), win(Cd, e - TD(days=7)), win(Dd, e)
        if None in (c0, c1, k):
            continue
        base = w0 * c0 + (1 - w0) * c1
        out.append({"end": str(e), "phi": round(k / base, 4)})
    return out

phis = phi_series(anchor_date)
phi_now = statistics.median([p["phi"] for p in phis[:4]])

# ----------------------------------------------------------------------------
# 7. Confirmation yield per suspect-in-isolation day (surveillance-effort proxy)
# ----------------------------------------------------------------------------
yields = []
for j in range(6):
    e = anchor_date - TD(days=7 * j)
    cs = win(Cd, e)
    isod = [iso[e - TD(days=t)] for t in range(7) if (e - TD(days=t)) in iso]
    if cs and len(isod) >= 5:
        yields.append({"week_ending": str(e), "cases": round(cs, 1),
                       "iso_mean": round(statistics.mean(isod), 1),
                       "yield_per_iso_day": round(cs / (7 * statistics.mean(isod)), 4)})

# ----------------------------------------------------------------------------
# 8. Rt proxy (Wallinga-Lipsitch, gamma GI mean 15.4 d sd 9.3 d)
#    Lancet Infect Dis 2024 systematic review (cited in the reasoning file)
# ----------------------------------------------------------------------------
GI_MEAN, GI_SD = 15.4, 9.3
def rt_proxy(gweek):
    a = (GI_MEAN / GI_SD) ** 2
    b = a / GI_MEAN
    r = math.log(gweek) / 7.0
    return (1 + r / b) ** a

# ----------------------------------------------------------------------------
# 9. Provincial composition  (web-sourced STRUCTURE; see reasoning file §1.2)
#    WHO DON618 (pub 2026-09-25, as of 2026-09-23) and
#    ECDC CDTR page (updated 2026-10-05, as of 2026-10-02 / 2026-09-26).
#    National totals in these sources match the in-repo series exactly.
# ----------------------------------------------------------------------------
PROV = {
    "2026-09-23": {"national": 7890, "Ituri": 6032, "NordKivu": 1480},
    "2026-09-26": {"national": 8067, "Ituri": 6155, "NordKivu": 1523},
    "2026-10-02": {"national": 8442, "Ituri": 6370, "NordKivu": 1657},
}
for k, v in PROV.items():
    v["Other"] = v["national"] - v["Ituri"] - v["NordKivu"]

def bloc_rate(a, b):
    na, nb = PROV[a], PROV[b]
    nd = (D.fromisoformat(b) - D.fromisoformat(a)).days
    return {k: round((nb[k] - na[k]) * 7.0 / nd, 1) for k in ("national", "Ituri", "NordKivu", "Other")}

bloc = {
    "wk_equiv_0923_0926": bloc_rate("2026-09-23", "2026-09-26"),
    "wk_equiv_0926_1002": bloc_rate("2026-09-26", "2026-10-02"),
    "wk_equiv_0923_1002": bloc_rate("2026-09-23", "2026-10-02"),
}
# bloc shares in the most recent 6-day window, rescaled onto the trailing-7 level
w = bloc["wk_equiv_0926_1002"]
shares = {k: w[k] / w["national"] for k in ("Ituri", "NordKivu", "Other")}
bloc["shares_recent"] = {k: round(v, 4) for k, v in shares.items()}
bloc["levels_on_L0"] = {k: round(v * L0_cases, 1) for k, v in shares.items()}
# measured bloc weekly factors across the two windows (5-day midpoint separation)
for k in ("Ituri", "NordKivu", "Other"):
    a = bloc["wk_equiv_0923_0926"][k]; b = bloc["wk_equiv_0926_1002"][k]
    sep_weeks = ((D(2026, 9, 29) - D(2026, 9, 24)).days) / 7.0   # midpoint separation
    bloc.setdefault("measured_weekly_factor", {})[k] = round((b / a) ** (1 / sep_weeks), 4) if a else None

# ----------------------------------------------------------------------------
# 10. Uganda exposure base-rate for the spillover hazard (in-repo)
# ----------------------------------------------------------------------------
ug = list(csv.DictReader(open(UGA)))
ug_days_with_new = sum(1 for r in ug if int(r["new_confirmed_cases"]) > 0)
ug_last_new = max(D.fromisoformat(r["date"]) for r in ug if int(r["new_confirmed_cases"]) > 0)
ug_total = max(int(r["cumulative_confirmed_cases"]) for r in ug)
ugv = list(csv.DictReader(open(UGV)))[-1]
drc_cases_at_ug_last = None
for d in sorted(cases):
    if d <= ug_last_new:
        drc_cases_at_ug_last = cases[d]
uganda = {
    "report_days_with_new_cases": ug_days_with_new,
    "last_new_case_report_date": str(ug_last_new),
    "cumulative_cases": ug_total,
    "imported": int(ugv["imported_cases"]), "local": int(ugv["local_cases"]),
    "deaths": int(ugv["cumulative_deaths"]),
    "travellers_screened": int(ugv["travellers_screened"]),
    "dashboard_as_of": ugv["date"],
    "drc_confirmed_cases_at_uganda_last_importation": drc_cases_at_ug_last,
    "drc_confirmed_cases_since": anchor_cases - drc_cases_at_ug_last,
}

# ----------------------------------------------------------------------------
# 11. Score the 2026-09-29 prior
# ----------------------------------------------------------------------------
prior_path = os.path.join(ROOT, "forecasts", "all", "numbers", "2026-09-29_full.csv")
prior = {}
if os.path.exists(prior_path):
    for r in csv.DictReader(open(prior_path)):
        prior[(r["metric"], r["type"], r["horizon"])] = r
p_anchor = D(2026, 9, 26)
# +1 block 2026-09-27 .. 2026-10-04 (8 days); 09-27..10-02 observed, 10-03/10-04 completed
# from the anchor-week daily mean times the empirical day-of-week factor.
obs_c = cases[anchor_date] - cases[p_anchor]
obs_d = deaths[anchor_date] - deaths[p_anchor]
comp_c = (L0_cases / 7.0) * (dowC[5] + dowC[6])
comp_d = (L0_deaths / 7.0) * (dowD[5] + dowD[6])
scoring = {
    "prior_forecast_date": "2026-09-29", "prior_anchor": str(p_anchor),
    "prior_anchor_cases": cases[p_anchor], "prior_anchor_deaths": deaths[p_anchor],
    "observed_0927_1002_cases": obs_c, "observed_0927_1002_deaths": obs_d,
    "completion_1003_1004_cases": round(comp_c, 1),
    "completion_1003_1004_deaths": round(comp_d, 1),
    "realised_plus1_cases": round(obs_c + comp_c, 1),
    "realised_plus1_deaths": round(obs_d + comp_d, 1),
}
for m, real in (("cases", obs_c + comp_c), ("deaths", obs_d + comp_d)):
    row = prior[(m, "new", "+1")]
    med = float(row["median"])
    qs = [("lo90", 5), ("lo80", 10), ("lo70", 15), ("lo60", 20), ("lo50", 25),
          ("lo40", 30), ("lo30", 35), ("lo20", 40), ("lo10", 45), ("median", 50),
          ("hi10", 55), ("hi20", 60), ("hi30", 65), ("hi40", 70), ("hi50", 75),
          ("hi60", 80), ("hi70", 85), ("hi80", 90), ("hi90", 95)]
    pit = None
    for i, (c, p) in enumerate(qs):
        if real <= float(row[c]):
            pit = p; break
    if pit is None:
        pit = ">95"
    scoring[f"prior_plus1_{m}_median"] = med
    scoring[f"prior_plus1_{m}_median_over_realised"] = round(med / real, 4)
    scoring[f"prior_plus1_{m}_realised_pit_percentile"] = pit
    scoring[f"prior_plus1_{m}_log_error"] = round(math.log(real / med), 4)

# ----------------------------------------------------------------------------
# 12. Assemble
# ----------------------------------------------------------------------------
gc_adopted_reactive = logmean([gc_set["ratio_7on7"], gc_set["ols_10d"], gc_set["ols_14d"], gc_set["ols_21d"]])
gd_adopted_reactive = logmean([gd_set["ratio_7on7"], gd_set["ols_10d"], gd_set["ols_14d"], gd_set["ols_21d"]])

ev = {
    "forecast_date": str(FORECAST_DATE), "cutoff": CUTOFF,
    "anchor_date": str(anchor_date), "anchor_cases": anchor_cases, "anchor_deaths": anchor_deaths,
    "L0_cases": round(L0_cases, 2), "L0_deaths": round(L0_deaths, 2),
    "screen": screen,
    "weekly": weekly,
    "rolling7_last40": roll[-40:],
    "growth_cases": {k: (round(v, 4) if v else None) for k, v in gc_set.items()},
    "growth_deaths": {k: (round(v, 4) if v else None) for k, v in gd_set.items()},
    "g_reactive_cases": round(gc_adopted_reactive, 4),
    "g_reactive_deaths": round(gd_adopted_reactive, 4),
    "rt_proxy_cases_reactive": round(rt_proxy(gc_adopted_reactive), 4),
    "rt_proxy_deaths_reactive": round(rt_proxy(gd_adopted_reactive), 4),
    "dow_cases": {str(k): round(v, 4) for k, v in dowC.items()},
    "dow_deaths": {str(k): round(v, 4) for k, v in dowD.items()},
    "weekly_death_case_ratio": dc_ratio,
    "phi_recent": phis, "phi_now": round(phi_now, 4),
    "confirmation_yield": yields,
    "bloc": bloc,
    "uganda": uganda,
    "prior_scoring": scoring,
}
json.dump(ev, open(OUT, "w"), indent=1)

# ----------------------------------------------------------------------------
print(f"anchor {anchor_date}  cases {anchor_cases}  deaths {anchor_deaths}")
print(f"L0 trailing-7: cases {L0_cases:.1f}  deaths {L0_deaths:.1f}")
print("weekly (last 10):")
for r in weekly[-10:]:
    print("  ", r)
print("growth cases:", ev["growth_cases"], "-> reactive", ev["g_reactive_cases"],
      "Rt", ev["rt_proxy_cases_reactive"])
print("growth deaths:", ev["growth_deaths"], "-> reactive", ev["g_reactive_deaths"],
      "Rt", ev["rt_proxy_deaths_reactive"])
print("dow cases", ev["dow_cases"])
print("dow deaths", ev["dow_deaths"])
print("D/C weekly:", dc_ratio[-6:])
print("phi:", phis[:5], "phi_now", ev["phi_now"])
print("yield:", yields)
print("bloc:", json.dumps(bloc, indent=1))
print("uganda:", uganda)
print("prior scoring:", json.dumps(scoring, indent=1))
print("screen:", json.dumps(screen, indent=1))
print("wrote", OUT)
