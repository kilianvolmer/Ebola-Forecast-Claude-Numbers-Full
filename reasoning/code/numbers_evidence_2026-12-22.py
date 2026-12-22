#!/usr/bin/env python3
"""EVIDENCE for the DRC reported-confirmed numbers forecast, round 2026-12-22.

Reads ONLY data/processed/DRC_numerical_data_daily.csv and the prior forecast CSVs in
forecasts/numbers/.  Produces every measured quantity quoted in the PARAMS block of
numbers_model_2026-12-22.py and in the reasoning file.  Writes numbers_evidence_2026-12-22.json.

PART A  trailing-window reported rates and ratios
PART B  weekly counts on the anchor (Friday) and Sunday grids, with log-slope t-statistics
PART C  interval-censored quasi-Poisson growth fits, cases and deaths
PART D  weekday relatives against their own sampling error
PART E  weekly deaths/cases ratio: the series, the slopes with t, the fitted levels
PART F  rho mean reversion on plateau origins
PART G  NegBin dispersion k per day
PART H  reporting-gap census
PART I  anchor-day outlier test
PART J  the dip, its percentile, and the dip-conditional forward rate on plateau origins
PART K  leave-one-day-out jackknife of the growth fits
PART L  step tests
PART M  mean reversion of week-on-week log changes
PART N  the isolation census as a leading indicator (differenced, properly controlled)
PART P  scoring of every prior round in forecasts/numbers/ (full and partial)
PART Q  death-lag scan
PART R  git revision audit of the series
"""
import csv, json, math, glob, os, subprocess, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parent.parent.parent
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
CUTOFF = dt.date(2026, 12, 22)
PLATEAU_FROM = dt.date(2026, 9, 1)

cases, deaths, iso, recov = {}, {}, {}, {}
for r in csv.DictReader(SERIES.open()):
    if r["nom"] != "DRC":
        continue
    d = dt.date.fromisoformat(r["date"])
    if d > CUTOFF:
        continue
    if r["national_cumulative_confirmed_cases"].strip():
        cases[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"].strip():
        deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    if r["national_suspected_cases_in_isolation"].strip():
        iso[d] = int(r["national_suspected_cases_in_isolation"])
    if r["national_cumulative_recovered_cases"].strip():
        recov[d] = int(r["national_cumulative_recovered_cases"])
A = max(max(cases), max(deaths))
E = {"anchor_date": str(A), "anchor_cases": cases[A], "anchor_deaths": deaths[A],
     "n_rows_cases": len(cases), "n_rows_deaths": len(deaths),
     "max_recovered_date": str(max(recov)), "max_iso_date": str(max(iso))}


def cum(s, d):
    ks = [k for k in s if k <= d]
    return s[max(ks)] if ks else None


def rate(s, d, W):
    hi, lo = cum(s, d), cum(s, d - dt.timedelta(days=W))
    return None if hi is None or lo is None else (hi - lo) / W


def ols_t(y, x):
    A_ = np.vstack([np.ones_like(x), x]).T
    b, *_ = np.linalg.lstsq(A_, y, rcond=None)
    res = y - A_ @ b
    s2 = res @ res / (len(y) - 2)
    se = math.sqrt(s2 * np.linalg.inv(A_.T @ A_)[1, 1])
    return float(b[1]), float(b[1] / se), float(se), float(b[0])


# ---- PART A -------------------------------------------------------------------------------
E["A_windows"] = {str(W): dict(cases_per_day=rate(cases, A, W), deaths_per_day=rate(deaths, A, W),
                               rho=rate(deaths, A, W) / rate(cases, A, W))
                  for W in (5, 7, 9, 10, 12, 14, 18, 21, 24, 28, 35, 42, 56, 84)}

# ---- PART B -------------------------------------------------------------------------------
def weekly(s, end, n):
    out = []
    for k in range(n):
        hi = end - dt.timedelta(days=7 * k); lo = hi - dt.timedelta(days=7)
        if lo < min(s):
            break
        out.append(cum(s, hi) - cum(s, lo))
    return out


SUN = A - dt.timedelta(days=(A.weekday() - 6) % 7)
E["B_weekly_cases_anchor_grid"] = weekly(cases, A, 16)
E["B_weekly_deaths_anchor_grid"] = weekly(deaths, A, 16)
E["B_weekly_cases_sunday_grid"] = weekly(cases, SUN, 14)
E["B_sunday_grid_end"] = str(SUN)
E["B_slopes"] = {}
for name, w in (("anchor", E["B_weekly_cases_anchor_grid"]),
                ("sunday", E["B_weekly_cases_sunday_grid"])):
    for n in (4, 6, 8, 10, 12, 14, 16):
        if len(w) < n:
            continue
        y = np.log(np.asarray(w[:n], float)); x = np.arange(n - 1, -1, -1, float)
        sl, t, se, _ = ols_t(y, x)
        E["B_slopes"]["%s_n%d" % (name, n)] = dict(slope_per_week=sl, t=t, se=se)

# ---- PART C -------------------------------------------------------------------------------
def qp_growth(s, anchor, W):
    ds = sorted(d for d in s if anchor - dt.timedelta(days=W) <= d <= anchor)
    iv = [(((b - anchor).days - ((b - a_).days - 1) / 2.0), (b - a_).days, s[b] - s[a_])
          for a_, b in zip(ds, ds[1:])]
    if len(iv) < 4 or sum(y for _, _, y in iv) <= 0:
        return None
    r = 0.0; a0 = math.log(max(sum(y for _, _, y in iv) / sum(n for _, n, _ in iv), 1e-6))
    for _ in range(200):
        g = np.zeros(2); H = np.zeros((2, 2))
        for mid, n, y in iv:
            mu = n * math.exp(a0 + r * mid)
            g += np.array([y - mu, mid * (y - mu)])
            H += np.array([[mu, mid * mu], [mid * mu, mid * mid * mu]])
        step = np.linalg.solve(H, g); a0 += step[0]; r += step[1]
        if max(abs(step)) < 1e-12:
            break
    return r if abs(r) < 0.25 else None


E["C_growth_cases"] = {str(W): qp_growth(cases, A, W) for W in (10, 14, 21, 28, 42, 56)}
E["C_growth_deaths"] = {str(W): qp_growth(deaths, A, W) for W in (10, 14, 21, 28, 42, 56)}
GW = {10: 0.10, 14: 0.15, 21: 0.20, 28: 0.25, 42: 0.15, 56: 0.15}
E["C_weighted_r_fit_cases"] = sum(w * E["C_growth_cases"][str(W)] for W, w in GW.items())
E["C_sd_of_six_fits"] = float(np.std(list(E["C_growth_cases"].values()), ddof=1))

# ---- PART D -------------------------------------------------------------------------------
def weekday_stats(s, days=56):
    ds = sorted(d for d in s if A - dt.timedelta(days=days) <= d <= A)
    b = {i: [] for i in range(7)}
    for x, y in zip(ds, ds[1:]):
        if (y - x).days == 1:
            b[y.weekday()].append(s[y] - s[x])
    allv = [v for L in b.values() for v in L]; g = float(np.mean(allv))
    rel = {i: float(np.mean(b[i])) / g for i in range(7)}
    spread = float(np.std(list(rel.values()), ddof=1))
    se = float(np.std(allv, ddof=1) / g / math.sqrt(np.mean([len(b[i]) for i in range(7)])))
    return dict(relatives=rel, spread_sd=spread, per_cell_sampling_se=se,
                signal_detected=bool(spread > se))


E["D_weekday_cases"] = weekday_stats(cases)
E["D_weekday_deaths"] = weekday_stats(deaths)

# ---- PART E -------------------------------------------------------------------------------
def rho_weekly(n=20):
    out = []
    for k in range(n):
        hi = A - dt.timedelta(days=7 * k); lo = hi - dt.timedelta(days=7)
        if lo < min(cases):
            break
        c = cum(cases, hi) - cum(cases, lo); d_ = cum(deaths, hi) - cum(deaths, lo)
        if c > 0 and d_ > 0:
            out.append(d_ / c)
    return out


RW = rho_weekly()
E["E_rho_weekly"] = RW
E["E_rho_slopes"] = {}
E["E_rho_fitted_levels"] = {}
for n in (4, 6, 8, 10, 12, 14, 16, 18):
    if len(RW) < n:
        continue
    y = np.log(np.asarray(RW[:n], float)); x = np.arange(n - 1, -1, -1, float)
    sl, t, se, inter = ols_t(y, x)
    E["E_rho_slopes"]["n%d" % n] = dict(slope_per_week=sl, t=t, se=se)
    E["E_rho_fitted_levels"]["n%d" % n] = float(math.exp(inter + sl * x[0]))
E["E_rho_lag1_autocorr"] = float(np.corrcoef(RW[1:], RW[:-1])[0, 1])

# ---- PART F -------------------------------------------------------------------------------
X, Y = [], []
for d in sorted(cases):
    if d < PLATEAU_FROM or d + dt.timedelta(days=9) > A:
        continue
    rc, rd = rate(cases, d, 7), rate(deaths, d, 7)
    if not rc or not rd:
        continue
    fc = (cum(cases, d + dt.timedelta(days=9)) - cum(cases, d)) / 9.0
    fd = (cum(deaths, d + dt.timedelta(days=9)) - cum(deaths, d)) / 9.0
    if fc <= 0 or fd <= 0:
        continue
    X.append(math.log(rd / rc)); Y.append(math.log((fd / fc) / (rd / rc)))
b = np.polyfit(X, Y, 1)
cur = math.log(rate(deaths, A, 7) / rate(cases, A, 7))
E["F_rho_mean_reversion"] = dict(n=len(X), slope=float(b[0]), corr=float(np.corrcoef(X, Y)[0, 1]),
                                 rho7=float(math.exp(cur)),
                                 predicted_next=float(math.exp(cur) * math.exp(b[0] * cur + b[1])))

# ---- PART G -------------------------------------------------------------------------------
def kday(s, W):
    ds = sorted(d for d in s if A - dt.timedelta(days=W) <= d <= A)
    inc = np.array([s[y] - s[x] for x, y in zip(ds, ds[1:]) if (y - x).days == 1], float)
    mu, v = inc.mean(), inc.var(ddof=1)
    return dict(mean=float(mu), var=float(v), k=float(mu * mu / (v - mu)) if v > mu else None)


E["G_k_cases"] = {str(W): kday(cases, W) for W in (14, 21, 28, 35, 56, 84)}
E["G_k_deaths"] = {str(W): kday(deaths, W) for W in (14, 21, 28, 35, 56, 84)}
E["G_rule_cases_mean_21_56"] = float(np.mean([E["G_k_cases"][str(W)]["k"] for W in (21, 28, 35, 56)]))
E["G_rule_deaths_mean_21_56"] = float(np.mean([E["G_k_deaths"][str(W)]["k"] for W in (21, 28, 35, 56)]))

# ---- PART H -------------------------------------------------------------------------------
start = min(cases)
alld = [start + dt.timedelta(days=i) for i in range((A - start).days + 1)]
blank = [d for d in alld if d not in cases]
E["H_gaps"] = dict(n_days=len(alld), n_blank=len(blank), blank=[str(d) for d in blank],
                   blank_rate=len(blank) / len(alld),
                   blank_in_last_60=[str(d) for d in blank if d >= A - dt.timedelta(days=60)],
                   rows_with_other_columns_but_no_confirmed=[
                       str(d) for d in blank if d in iso or d in recov],
                   deaths_only_blanks=[str(d) for d in cases if d not in deaths],
                   cases_only_blanks=[str(d) for d in deaths if d not in cases],
                   sundays_total=sum(1 for d in alld if d.weekday() == 6),
                   sundays_reported=sum(1 for d in alld if d.weekday() == 6 and d in cases),
                   row_2026_12_19=dict(cases=None, deaths=None,
                                       recovered=recov.get(dt.date(2026, 12, 19)),
                                       isolation=iso.get(dt.date(2026, 12, 19))))

# ---- PART I -------------------------------------------------------------------------------
ds = sorted(cases)
inc = {y: cases[y] - cases[x] for x, y in zip(ds, ds[1:]) if (y - x).days == 1}
rels = {}
for d, v in inc.items():
    base = [inc[d - dt.timedelta(days=k)] for k in range(1, 8) if d - dt.timedelta(days=k) in inc]
    if len(base) == 7:
        rels[d] = v / float(np.mean(base))
same = [v for d, v in rels.items() if d.weekday() == A.weekday()]
E["I_anchor_day"] = dict(date=str(A), weekday=A.strftime("%A"), increment=inc[A],
                         trailing_base_per_day=float(np.mean(
                             [inc[A - dt.timedelta(days=k)] for k in range(1, 8)])),
                         relative=rels[A], same_weekday_n=len(same),
                         same_weekday_mean=float(np.mean(same)),
                         same_weekday_sd=float(np.std(same, ddof=1)),
                         z=float((rels[A] - np.mean(same)) / np.std(same, ddof=1)),
                         pct_of_same_weekday_below=float(np.mean([x < rels[A] for x in same])),
                         pct_of_all_days_below=float(np.mean([x < rels[A] for x in rels.values()])))
E["I_LEVEL_LOGSD_rule"] = 0.060 * (1 + 0.0338 * abs(E["I_anchor_day"]["z"]))

# ---- PART J -------------------------------------------------------------------------------
E["J_dip"] = {}
for metric, s in (("cases", cases), ("deaths", deaths)):
    for N in (2, 3, 5, 7):
        curr = (cum(s, A) - cum(s, A - dt.timedelta(days=N))) / N
        base = (cum(s, A - dt.timedelta(days=N)) - cum(s, A - dt.timedelta(days=N + 7))) / 7
        pcts = []
        for d in sorted(s):
            if d - dt.timedelta(days=N + 7) < min(s):
                continue
            b2 = (cum(s, d - dt.timedelta(days=N)) - cum(s, d - dt.timedelta(days=N + 7))) / 7
            if b2 <= 0:
                continue
            pcts.append(((cum(s, d) - cum(s, d - dt.timedelta(days=N))) / N) / b2)
        E["J_dip"]["%s_N%d" % (metric, N)] = dict(
            current_per_day=curr, base_per_day=base, ratio=curr / base, n=len(pcts),
            percentile=float(np.mean([x < curr / base for x in pcts])))
E["J_dip_conditional_forward"] = {}
for metric, s in (("cases", cases), ("deaths", deaths)):
    X, Y = [], []
    for d in sorted(s):
        if d < PLATEAU_FROM or d + dt.timedelta(days=9) > A:
            continue
        dip, base = rate(s, d, 7), rate(s, d - dt.timedelta(days=7), 7)
        if not dip or not base:
            continue
        X.append(math.log(dip / base))
        Y.append(math.log(((cum(s, d + dt.timedelta(days=9)) - cum(s, d)) / 9.0) / base))
    b = np.polyfit(X, Y, 1)
    curx = math.log(rate(s, A, 7) / rate(s, A - dt.timedelta(days=7), 7))
    basenow = rate(s, A - dt.timedelta(days=7), 7)
    E["J_dip_conditional_forward"][metric] = dict(
        n=len(X), slope=float(b[0]), corr=float(np.corrcoef(X, Y)[0, 1]),
        effective_n=len(X) / 9.0, current_log_dip=curx,
        fitted_forward_per_day=float(basenow * math.exp(b[0] * curx + b[1])),
        naive_7day_per_day=rate(s, A, 7))

# ---- PART K -------------------------------------------------------------------------------
E["K_jackknife"] = {}
for W in (10, 14, 21, 28, 42, 56):
    full = qp_growth(cases, A, W)
    dsW = sorted(d for d in cases if A - dt.timedelta(days=W) <= d <= A)
    best, bestd = full, None
    for d in dsW[1:]:
        sub = {k: v for k, v in cases.items() if k != d}
        r = qp_growth(sub, A, W)
        if r is not None and (bestd is None or abs(r - full) > abs(best - full)):
            best, bestd = r, d
    E["K_jackknife"][str(W)] = dict(full=full, drop_most_influential=best,
                                    most_influential_day=str(bestd),
                                    sign_flip=bool(full * best < 0))

# ---- PART L -------------------------------------------------------------------------------
E["L_step_tests"] = {}
for metric, s in (("cases", cases), ("deaths", deaths)):
    for W1, W2 in ((7, 21), (10, 28), (12, 26), (14, 28)):
        r1 = (cum(s, A) - cum(s, A - dt.timedelta(days=W1))) / W1
        r2 = (cum(s, A - dt.timedelta(days=W1)) - cum(s, A - dt.timedelta(days=W2))) / (W2 - W1)
        E["L_step_tests"]["%s_last%d_vs_prior%d" % (metric, W1, W2 - W1)] = dict(
            recent_per_day=r1, prior_per_day=r2, ratio=r1 / r2)

# ---- PART M -------------------------------------------------------------------------------
E["M_mean_reversion"] = {}
for metric, s in (("cases", cases), ("deaths", deaths)):
    w = np.array(weekly(s, A, 20), float)[::-1]
    dl = np.diff(np.log(w))
    for n in (len(dl), 16, 12):
        x = dl[-n:]
        E["M_mean_reversion"]["%s_last%d" % (metric, n)] = float(np.corrcoef(x[:-1], x[1:])[0, 1])

# ---- PART N -------------------------------------------------------------------------------
E["N_isolation_leading_indicator"] = {}
for lag in (0, 3, 7):
    X, Y = [], []
    for d in sorted(cases):
        if d < PLATEAU_FROM or d + dt.timedelta(days=9) > A:
            continue
        src = [k for k in iso if k <= d - dt.timedelta(days=lag)]
        prior = [iso[k] for k in iso
                 if d - dt.timedelta(days=lag + 8) < k <= d - dt.timedelta(days=lag + 1)]
        r7 = rate(cases, d, 7)
        if not src or len(prior) < 5 or not r7:
            continue
        fwd = (cum(cases, d + dt.timedelta(days=9)) - cum(cases, d)) / 9.0
        if fwd <= 0:
            continue
        X.append(math.log(iso[max(src)] / float(np.mean(prior)))); Y.append(math.log(fwd / r7))
    b = np.polyfit(X, Y, 1)
    AI = max(iso)
    curx = math.log(iso[AI] / float(np.mean(
        [iso[k] for k in iso if AI - dt.timedelta(days=8) < k <= AI - dt.timedelta(days=1)])))
    E["N_isolation_leading_indicator"]["lag%d" % lag] = dict(
        n=len(X), slope=float(b[0]), corr=float(np.corrcoef(X, Y)[0, 1]),
        current_momentum=curx, predicted_rate_multiplier=float(math.exp(b[0] * curx + b[1])),
        informative=bool(abs(np.corrcoef(X, Y)[0, 1]) > 0.3))
E["N_isolation_last14"] = {str(d): iso[d] for d in sorted(iso)[-14:]}

# ---- PART P -------------------------------------------------------------------------------
QN = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
      "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
QL = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50,
      0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]
scores = []
for f in sorted(glob.glob(str(REPO / "forecasts/numbers/*_full.csv"))):
    rd = list(csv.DictReader(open(f)))
    if not rd or rd[0]["forecast_date"] >= "2026-12-22":
        continue
    full19 = "lo80" in rd[0]
    hz = {r["horizon"]: dt.date.fromisoformat(r["horizon_date"]) for r in rd}
    for r in rd:
        if r["type"] != "new":
            continue
        hd = dt.date.fromisoformat(r["horizon_date"]); ad = dt.date.fromisoformat(r["anchor_date"])
        k = int(r["horizon"][1:]); st = ad if k == 1 else hz["+%d" % (k - 1)]
        s = cases if r["metric"] == "cases" else deaths
        span = (hd - st).days
        if hd <= A:
            obs = cum(s, hd) - cum(s, st); frac = 1.0
        else:
            if A <= st:
                continue
            frac = (A - st).days / float(span)
            if frac < 0.6:
                continue
            obs = (cum(s, A) - cum(s, st)) / frac
        med = float(r["median"])
        if med <= 0:
            continue
        qs = np.array([float(r[q]) for q in QN]) if full19 else \
             np.array([float(r[q]) for q in ("lo90", "lo50", "median", "hi50", "hi90")])
        ql = QL if full19 else [0.05, 0.25, 0.5, 0.75, 0.95]
        scores.append(dict(round=os.path.basename(f)[:10], metric=r["metric"], h=r["horizon"],
                           days=int(r["days_from_anchor"]), obs=obs, median=med,
                           ratio=obs / med, logerr=math.log(obs / med),
                           pit=float(np.interp(obs, qs, ql)), partial_fraction=frac,
                           in50=bool(float(r["lo50"]) <= obs <= float(r["hi50"])),
                           in90=bool(float(r["lo90"]) <= obs <= float(r["hi90"]))))
E["P_scores"] = scores
E["P_calibration"] = {}
for label, sel in (("ALL_full", lambda r: r["partial_fraction"] == 1.0),
                   ("plateau_full", lambda r: r["partial_fraction"] == 1.0 and r["round"] >= "2026-10-01")):
    for metric in ("cases", "deaths"):
        for h in ("+1", "+2", "+3", "+4"):
            sub = [r for r in scores if sel(r) and r["metric"] == metric and r["h"] == h]
            if len(sub) < 2:
                continue
            lg = np.array([r["logerr"] for r in sub])
            E["P_calibration"]["%s %s %s" % (label, metric, h)] = dict(
                n=len(sub), bias=float(lg.mean()), sd=float(lg.std(ddof=1)),
                cov50=float(np.mean([r["in50"] for r in sub])),
                cov90=float(np.mean([r["in90"] for r in sub])))
E["P_last_round_partial"] = [r for r in scores if r["round"] == "2026-12-15"]

# ---- PART Q -------------------------------------------------------------------------------
E["Q_death_lag_scan"] = {}
for L in (0, 1, 2, 3, 5, 7, 14):
    vals = []
    for k in range(12):
        hi = A - dt.timedelta(days=7 * k); lo = hi - dt.timedelta(days=7)
        if lo - dt.timedelta(days=L) < min(cases):
            break
        c = cum(cases, hi - dt.timedelta(days=L)) - cum(cases, lo - dt.timedelta(days=L))
        d_ = cum(deaths, hi) - cum(deaths, lo)
        if c > 0:
            vals.append(d_ / c)
    E["Q_death_lag_scan"][str(L)] = float(np.std(vals, ddof=1) / np.mean(vals))
E["Q_best_lag"] = min(E["Q_death_lag_scan"], key=E["Q_death_lag_scan"].get)

# ---- PART R -------------------------------------------------------------------------------
try:
    log = subprocess.run(["git", "log", "-2", "--format=%H %ci", "--", str(SERIES)],
                         cwd=str(REPO), capture_output=True, text=True).stdout.split("\n")
    prev = log[1].split()[0]
    old = subprocess.run(["git", "show", "%s:data/processed/DRC_numerical_data_daily.csv" % prev],
                         cwd=str(REPO), capture_output=True, text=True).stdout
    oldm = {}
    for r in csv.DictReader(old.splitlines()):
        if r["nom"] == "DRC" and r["national_cumulative_confirmed_cases"].strip():
            oldm[r["date"]] = (int(r["national_cumulative_confirmed_cases"]),
                               int(r["national_cumulative_confirmed_deaths"]))
    revised = [d for d in oldm if d in {str(k) for k in cases}
               and oldm[d] != (cases[dt.date.fromisoformat(d)], deaths[dt.date.fromisoformat(d)])]
    newrows = sorted({str(k) for k in cases} - set(oldm))
    E["R_revision_audit"] = dict(prev_commit=prev, prev_time=" ".join(log[1].split()[1:]),
                                 n_revised=len(revised), revised=revised,
                                 n_new_rows=len(newrows), new_rows=newrows)
except Exception as exc:                                     # pragma: no cover
    E["R_revision_audit"] = {"error": str(exc)}

out = Path(__file__).resolve().parent / "numbers_evidence_2026-12-22.json"
out.write_text(json.dumps(E, indent=1, default=str))
print("wrote", out)
for k in ("anchor_date", "anchor_cases", "anchor_deaths", "C_weighted_r_fit_cases",
          "C_sd_of_six_fits", "G_rule_cases_mean_21_56", "G_rule_deaths_mean_21_56",
          "I_LEVEL_LOGSD_rule", "Q_best_lag"):
    print(" ", k, "=", E[k])
print("  I_anchor_day:", {k: (round(v, 4) if isinstance(v, float) else v)
                          for k, v in E["I_anchor_day"].items()})
print("  J dip-conditional forward:", {m: round(v["fitted_forward_per_day"], 2)
                                       for m, v in E["J_dip_conditional_forward"].items()})
print("  plateau calibration:")
for k, v in E["P_calibration"].items():
    if k.startswith("plateau"):
        print("   ", k, "n=%d bias %+0.4f sd %.4f cov50 %.2f cov90 %.2f"
              % (v["n"], v["bias"], v["sd"], v["cov50"], v["cov90"]))
print("  last round partial score:")
for r in E["P_last_round_partial"]:
    print("    %s %s obs(pro-rated) %.1f median %.0f ratio %.3f pit %.3f frac %.2f"
          % (r["metric"], r["h"], r["obs"], r["median"], r["ratio"], r["pit"], r["partial_fraction"]))
