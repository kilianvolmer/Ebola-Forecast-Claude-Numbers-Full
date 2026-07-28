#!/usr/bin/env python3
"""
Diagnostics for the 2026-07-28 four-week-ahead COUNT forecast
(2026 Bundibugyo ebolavirus outbreak, DRC + Uganda).

Reads ONLY in-repo outbreak data:
  data/processed/DRC_numerical_data_daily.csv
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv

Outputs growth / CFR / dispersion diagnostics to stdout.
No web figures are used for outbreak counts.
"""
import json
import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DRC = ROOT / "data/processed/DRC_numerical_data_daily.csv"
UGC = ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv"
UGV = ROOT / "data/processed/uganda/numerical_data_uganda_numerical_values.csv"

pd.set_option("display.width", 200)

# ---------------------------------------------------------------- DRC load
d = pd.read_csv(DRC, parse_dates=["date"])
d = d.sort_values("date").reset_index(drop=True)
anchor_date = d["date"].max()
anchor_cases = int(d.loc[d["date"] == anchor_date, "national_cumulative_confirmed_cases"].iloc[0])
anchor_deaths = int(d.loc[d["date"] == anchor_date, "national_cumulative_confirmed_deaths"].iloc[0])
print(f"DRC anchor {anchor_date.date()}  cases={anchor_cases}  deaths={anchor_deaths}")

full = pd.DataFrame({"date": pd.date_range(d["date"].min(), anchor_date, freq="D")})
full = full.merge(d[["date", "national_cumulative_confirmed_cases",
                     "national_cumulative_confirmed_deaths",
                     "national_cumulative_recovered_cases",
                     "national_cumulative_suspected_cases",
                     "national_suspected_cases_in_isolation",
                     "national_suspected_cases_under_investigation"]], on="date", how="left")
missing = full.loc[full["national_cumulative_confirmed_cases"].isna(), "date"]
print("missing report days:", [f"{x.date()} ({x.day_name()[:3]})" for x in missing])

# linear interpolation across gaps, then enforce monotone non-decreasing cumulative
for c in ["national_cumulative_confirmed_cases", "national_cumulative_confirmed_deaths",
          "national_cumulative_recovered_cases"]:
    full[c] = full[c].interpolate(method="linear").round()
    full[c] = np.maximum.accumulate(full[c].values)

full["new_cases"] = full["national_cumulative_confirmed_cases"].diff()
full["new_deaths"] = full["national_cumulative_confirmed_deaths"].diff()

print("\n--- daily increments, last 16 days (raw) ---")
print(full.tail(16)[["date", "national_cumulative_confirmed_cases", "new_cases",
                     "national_cumulative_confirmed_deaths", "new_deaths"]].to_string(index=False))

# ------------------------------------------------- 2026-07-22 spike detection
spike = pd.Timestamp("2026-07-22")
win = full[(full["date"] >= spike - pd.Timedelta(days=4)) & (full["date"] <= spike + pd.Timedelta(days=3))
           & (full["date"] != spike)]
base_c = win["new_cases"].mean()
base_d = win["new_deaths"].mean()
sc = float(full.loc[full["date"] == spike, "new_cases"].iloc[0])
sd = float(full.loc[full["date"] == spike, "new_deaths"].iloc[0])
exc_c = sc - base_c
exc_d = sd - base_d
print(f"\nSPIKE 2026-07-22: cases {sc:.0f} vs neighbour mean {base_c:.1f} -> excess {exc_c:.0f}")
print(f"                  deaths {sd:.0f} vs neighbour mean {base_d:.1f} -> excess {exc_d:.0f}")
print(f"  incremental CFR within the step = {sd/sc:.3f}; naive cumulative CFR = {anchor_deaths/anchor_cases:.3f}")
susp_that_day = full.loc[full["date"] == spike, "national_cumulative_suspected_cases"].iloc[0]
print(f"  same-day suspected count = {susp_that_day:.0f}; new_conf/suspected = {sc/susp_that_day:.2f}")

full["new_cases_ds"] = full["new_cases"].copy()
full["new_deaths_ds"] = full["new_deaths"].copy()
full.loc[full["date"] == spike, "new_cases_ds"] = sc - exc_c
full.loc[full["date"] == spike, "new_deaths_ds"] = sd - exc_d

# -------------------------------------------------- weekly (week-ending Sunday)
def week_end_sunday(ts):
    # Sunday = weekday 6
    return ts + pd.Timedelta(days=(6 - ts.weekday()) % 7)

full["wk"] = full["date"].apply(week_end_sunday)
wk = full.groupby("wk").agg(days=("date", "size"),
                            cases=("new_cases", "sum"), deaths=("new_deaths", "sum"),
                            cases_ds=("new_cases_ds", "sum"), deaths_ds=("new_deaths_ds", "sum")).reset_index()
wk["cases7"] = wk["cases"] / wk["days"] * 7
wk["deaths7"] = wk["deaths"] / wk["days"] * 7
wk["cases_ds7"] = wk["cases_ds"] / wk["days"] * 7
wk["deaths_ds7"] = wk["deaths_ds"] / wk["days"] * 7
wk["c_ratio"] = wk["cases_ds7"] / wk["cases_ds7"].shift(1)
wk["d_ratio"] = wk["deaths_ds7"] / wk["deaths_ds7"].shift(1)
wk["cfr_same"] = wk["deaths_ds7"] / wk["cases_ds7"]
wk["cfr_lag1"] = wk["deaths_ds7"] / wk["cases_ds7"].shift(1)
print("\n--- weekly (week-ending Sunday), de-spiked, 7-day-equivalent ---")
print(wk.to_string(index=False, float_format=lambda x: f"{x:8.3f}"))

# -------------------------------------------------- growth rate estimates
def loglin_r(series_dates, values, days):
    """OLS slope of log(trailing-7-day sum) over the last `days` days."""
    s = pd.Series(values, index=series_dates).rolling(7).sum()
    s = s.dropna()
    s = s[s > 0].tail(days)
    x = (s.index - s.index[0]).days.values.astype(float)
    y = np.log(s.values)
    A = np.vstack([x, np.ones_like(x)]).T
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    resid = y - A @ beta
    dof = max(len(x) - 2, 1)
    s2 = resid @ resid / dof
    cov = s2 * np.linalg.inv(A.T @ A)
    return beta[0], np.sqrt(cov[0, 0])

dates = pd.DatetimeIndex(full["date"])
for lbl, arr in [("cases raw", full["new_cases"].fillna(0).values),
                 ("cases despiked", full["new_cases_ds"].fillna(0).values),
                 ("deaths raw", full["new_deaths"].fillna(0).values),
                 ("deaths despiked", full["new_deaths_ds"].fillna(0).values)]:
    for w in (14, 21, 28):
        r, se = loglin_r(dates, arr, w)
        # Wallinga-Lipsitch with gamma GI mean 15.3 SD 9.3 (WHO ERT, NEJM 2014)
        m, s = 15.3, 9.3
        a = (m / s) ** 2
        b = m / s ** 2
        R = (1 + r / b) ** a if (1 + r / b) > 0 else np.nan
        print(f"{lbl:16s} last {w:2d}d: r={r:+.4f}/d (se {se:.4f})  wk-ratio={np.exp(7*r):.3f}  "
              f"Td={np.log(2)/r if r>0 else np.nan:6.1f}d  R_WL={R:.2f}")

# -------------------------------------------------- generalized growth model
# C'(t) = r * C(t)^p  (Viboud/Chowell/Simonsen, Epidemics 2016)
from scipy.optimize import minimize
from scipy.integrate import solve_ivp

def ggm_fit(inc, C0, tgrid):
    """Poisson-ish least squares on sqrt scale for stability."""
    def sim(theta):
        r, p = theta
        r = abs(r); p = min(max(p, 0.01), 1.0)
        def f(t, C):
            return r * max(C[0], 1e-9) ** p
        sol = solve_ivp(f, (tgrid[0], tgrid[-1]), [C0], t_eval=tgrid, rtol=1e-7, atol=1e-7)
        C = sol.y[0]
        return np.diff(np.concatenate([[C0], C]))
    def obj(theta):
        pred = np.maximum(sim(theta), 1e-6)
        return np.sum((np.sqrt(pred) - np.sqrt(inc)) ** 2)
    best = None
    for p0 in (0.5, 0.7, 0.9, 1.0):
        for r0 in (0.05, 0.2, 0.6, 2.0):
            res = minimize(obj, [r0, p0], method="Nelder-Mead",
                           options=dict(maxiter=4000, xatol=1e-6, fatol=1e-8))
            if best is None or res.fun < best.fun:
                best = res
    return best, sim

for win_days in (28, 42):
    sub = full.tail(win_days).copy()
    inc = sub["new_cases_ds"].fillna(0).values
    C0 = float(full.loc[full.index[-win_days - 1], "national_cumulative_confirmed_cases"]) - 0.0
    tg = np.arange(1, win_days + 1, dtype=float)
    best, sim = ggm_fit(inc, C0, tg)
    r_hat, p_hat = abs(best.x[0]), min(max(best.x[1], 0.01), 1.0)
    print(f"\nGGM fit (de-spiked cases, last {win_days} d): r={r_hat:.4f}  p={p_hat:.3f}  SSE={best.fun:.1f}")
    # project forward 29 days from the anchor
    def f(t, C):
        return r_hat * max(C[0], 1e-9) ** p_hat
    Ca = float(anchor_cases) - exc_c * 0  # keep reported basis
    sol = solve_ivp(f, (0, 29), [Ca], t_eval=[8, 15, 22, 29], rtol=1e-8, atol=1e-8)
    print("   GGM projected cumulative at +8/+15/+22/+29 d:",
          [f"{v:.0f}" for v in sol.y[0]],
          " -> weekly increments:",
          [f"{v:.0f}" for v in np.diff(np.concatenate([[Ca], sol.y[0]]))])

# -------------------------------------------------- overdispersion of weekly ratios
lr = np.log(wk["c_ratio"].dropna().values)
print(f"\nweek-over-week log-ratio (de-spiked cases): n={len(lr)} mean={lr.mean():+.4f} sd={lr.std(ddof=1):.4f}")
lr4 = np.log(wk["c_ratio"].dropna().values[-4:])
print(f"  last 4 weeks: mean={lr4.mean():+.4f} (x{np.exp(lr4.mean()):.3f}/wk) sd={lr4.std(ddof=1):.4f}")
lrd = np.log(wk["d_ratio"].dropna().values)
print(f"week-over-week log-ratio (de-spiked deaths): n={len(lrd)} mean={lrd.mean():+.4f} sd={lrd.std(ddof=1):.4f}")
lrd4 = np.log(wk["d_ratio"].dropna().values[-4:])
print(f"  last 4 weeks: mean={lrd4.mean():+.4f} (x{np.exp(lrd4.mean()):.3f}/wk) sd={lrd4.std(ddof=1):.4f}")

# -------------------------------------------------- CFR diagnostics
print("\n--- CFR reads ---")
print(f"naive cumulative confirmed CFR              = {anchor_deaths}/{anchor_cases} = {anchor_deaths/anchor_cases:.4f}")
dsC = anchor_cases - exc_c; dsD = anchor_deaths - exc_d
print(f"de-spiked cumulative confirmed CFR          = {dsD:.0f}/{dsC:.0f} = {dsD/dsC:.4f}")
rec = float(full["national_cumulative_recovered_cases"].iloc[-1])
print(f"CFR among resolved (deaths/(deaths+recov))  = {anchor_deaths}/{anchor_deaths+rec:.0f} = {anchor_deaths/(anchor_deaths+rec):.4f}")
for L in (0, 1, 2):
    num = wk["deaths_ds7"].values[-6:]
    den = wk["cases_ds7"].shift(L).values[-6:]
    ok = ~np.isnan(den) & (den > 0)
    print(f"weekly incremental CFR, lag {L} wk, last 6 wks: {np.nansum(num[ok])/np.nansum(den[ok]):.4f}  "
          f"(per-week: {[f'{a/b:.3f}' for a,b in zip(num[ok], den[ok])]})")

# best lag by correlation on log scale
c = np.log(wk["cases_ds7"].values[1:])
for L in (0, 1, 2):
    dd = np.log(wk["deaths_ds7"].values[1:])
    if L > 0:
        a, b = c[:-L], dd[L:]
    else:
        a, b = c, dd
    m = np.isfinite(a) & np.isfinite(b)
    print(f"  corr(log cases_t-{L}, log deaths_t) = {np.corrcoef(a[m], b[m])[0,1]:.3f}  (n={m.sum()})")

# -------------------------------------------------- leading indicators
print("\n--- leading indicators (in-repo) ---")
ind = d.dropna(subset=["national_suspected_cases_under_investigation"]).tail(10)
print(ind[["date", "national_cumulative_suspected_cases", "national_suspected_cases_in_isolation",
           "national_suspected_cases_under_investigation"]].to_string(index=False))
iso = d.dropna(subset=["national_suspected_cases_in_isolation"]).tail(20)
x = (iso["date"] - iso["date"].iloc[0]).dt.days.values.astype(float)
y = np.log(iso["national_suspected_cases_in_isolation"].values.astype(float))
sl = np.polyfit(x, y, 1)[0]
print(f"isolation occupancy log slope (last 20 report days) = {sl:+.5f}/d  (x{np.exp(7*sl):.3f}/wk)")
sus = d.dropna(subset=["national_cumulative_suspected_cases"])
sus = sus[sus["date"] >= "2026-07-01"]
x = (sus["date"] - sus["date"].iloc[0]).dt.days.values.astype(float)
y = np.log(sus["national_cumulative_suspected_cases"].values.astype(float))
sl2 = np.polyfit(x, y, 1)[0]
print(f"daily suspected inflow log slope (July)              = {sl2:+.5f}/d  (x{np.exp(7*sl2):.3f}/wk); "
      f"July mean {sus['national_cumulative_suspected_cases'].mean():.0f}/day")
inv = d.dropna(subset=["national_suspected_cases_under_investigation"])
x = (inv["date"] - inv["date"].iloc[0]).dt.days.values.astype(float)
y = np.log(inv["national_suspected_cases_under_investigation"].values.astype(float))
sl3 = np.polyfit(x, y, 1)[0]
print(f"investigation backlog log slope                      = {sl3:+.5f}/d  (x{np.exp(7*sl3):.3f}/wk); "
      f"{inv['national_suspected_cases_under_investigation'].iloc[0]:.0f} -> {inv['national_suspected_cases_under_investigation'].iloc[-1]:.0f}")

# -------------------------------------------------- Uganda
print("\n================ UGANDA ================")
u = pd.read_csv(UGC, parse_dates=["date"]).sort_values("date")
uv = pd.read_csv(UGV, parse_dates=["date"])
u_anchor = u["date"].max()
print(f"anchor {u_anchor.date()}  cum cases={int(u['cumulative_confirmed_cases'].iloc[-1])}  "
      f"deaths={int(uv['cumulative_deaths'].iloc[0])}  recov={int(uv['recoveries'].iloc[0])}  "
      f"admissions={int(uv['current_admissions'].iloc[0])}  active_contacts={int(uv['active_contacts_under_follow_up'].iloc[0])}")
last_case = u.loc[u["new_confirmed_cases"] > 0, "date"].max()
print(f"last new confirmed case: {last_case.date()}  ({(pd.Timestamp('2026-07-28')-last_case).days} d before forecast_date; "
      f"42-d rule clears {(last_case+pd.Timedelta(days=42)).date()})")
print(f"imported={int(uv['imported_cases'].iloc[0])} local={int(uv['local_cases'].iloc[0])} "
      f"tested={int(uv['total_persons_tested'].iloc[0])} screened={int(uv['travellers_screened'].iloc[0])}")

# importation-rate calibration against DRC source cases (mirrors the spread forecast's method)
drc_at = lambda ds: float(full.loc[full["date"] == pd.Timestamp(ds), "national_cumulative_confirmed_cases"].iloc[0])
p1_src = drc_at("2026-06-21") - drc_at("2026-05-14")
p2_src = drc_at("2026-07-25") - drc_at("2026-06-21")
print(f"phase 1 (05-14..06-21): DRC +{p1_src:.0f} confirmed, Uganda +20 confirmed -> rate {20/p1_src:.5f}/source case")
print(f"phase 2 (06-21..07-25): DRC +{p2_src:.0f} confirmed, Uganda +0  -> Jeffreys Gamma(0.5,{p2_src:.0f}) "
      f"mean {0.5/p2_src:.6f}, 95% UB {2.9957/2/p2_src*2:.6f}")
from scipy.stats import gamma as gdist
print(f"   Jeffreys posterior mean={0.5/p2_src:.6f}  95th pct={gdist.ppf(0.95, 0.5, scale=1/p2_src):.6f}")
