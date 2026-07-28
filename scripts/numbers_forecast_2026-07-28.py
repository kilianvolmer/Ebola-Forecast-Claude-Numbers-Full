#!/usr/bin/env python3
"""
Four-week-ahead probabilistic COUNT forecast — 2026 Bundibugyo ebolavirus outbreak.

forecast_date : 2026-07-28
Countries     : DRC (anchor 2026-07-25), Uganda (anchor 2026-07-21)
Target        : REPORTED CONFIRMED cumulative cases / deaths and the weekly increments,
                at the next four Sunday reporting week-endings (2026-08-02 .. 2026-08-23).

Outbreak figures come exclusively from the repository:
  data/processed/DRC_numerical_data_daily.csv                     (INSP RDC daily SitReps,
      mirrored via INRB-UMIE/BDBV2026-Data; anchor = SitRep n72, 2026-07-25)
  data/processed/uganda/numerical_data_uganda_cases.csv           (Uganda MoH dashboard)
  data/processed/uganda/numerical_data_uganda_numerical_values.csv

Method parameters taken from the literature are cited in
  reasoning/2026-07-28_numbers-forecast-full.md

Writes: forecasts/numbers/2026-07-28_full.csv
"""
import numpy as np
import pandas as pd
from pathlib import Path

RNG = np.random.default_rng(20260728)
NSIM = 200_000

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
OUT = ROOT / "forecasts/numbers/2026-07-28_full.csv"
FORECAST_DATE = pd.Timestamp("2026-07-28")
HORIZON_DATES = [pd.Timestamp(x) for x in
                 ("2026-08-02", "2026-08-09", "2026-08-16", "2026-08-23")]
assert all(h.day_name() == "Sunday" for h in HORIZON_DATES)

# ======================================================================= DATA
d = pd.read_csv(ROOT / "data/processed/DRC_numerical_data_daily.csv", parse_dates=["date"]).sort_values("date")
drc_anchor = d["date"].max()                                   # 2026-07-25 (Saturday)
C0 = int(d["national_cumulative_confirmed_cases"].iloc[-1])    # 3200
D0 = int(d["national_cumulative_confirmed_deaths"].iloc[-1])   # 1405

full = pd.DataFrame({"date": pd.date_range(d["date"].min(), drc_anchor, freq="D")}).merge(
    d[["date", "national_cumulative_confirmed_cases", "national_cumulative_confirmed_deaths"]],
    on="date", how="left")
for c in ("national_cumulative_confirmed_cases", "national_cumulative_confirmed_deaths"):
    full[c] = np.maximum.accumulate(full[c].interpolate("linear").round().values)
full["nc"] = full["national_cumulative_confirmed_cases"].diff()
full["nd"] = full["national_cumulative_confirmed_deaths"].diff()

# --- 2026-07-22 bulk retrospective reclassification (see reasoning §3.1) -----
SPIKE = pd.Timestamp("2026-07-22")
nb = full[(full["date"].between(SPIKE - pd.Timedelta(days=4), SPIKE + pd.Timedelta(days=3)))
          & (full["date"] != SPIKE)]
EXC_C = float(full.loc[full["date"] == SPIKE, "nc"].iloc[0] - nb["nc"].mean())   # ~288
EXC_D = float(full.loc[full["date"] == SPIKE, "nd"].iloc[0] - nb["nd"].mean())   # ~197
full["nc_ds"] = full["nc"].where(full["date"] != SPIKE, full["nc"] - EXC_C)
full["nd_ds"] = full["nd"].where(full["date"] != SPIKE, full["nd"] - EXC_D)

t7c = float(full["nc_ds"].tail(7).sum())     # de-spiked trailing-7 cases at anchor = 568
t7d = float(full["nd_ds"].tail(7).sum())     # de-spiked trailing-7 deaths at anchor = 278
last3c = float(full["nc_ds"].tail(3).mean()) # 98.3 /day
last3d = float(full["nd_ds"].tail(3).mean()) # 45.3 /day

# ============================================================ DRC MONTE CARLO
# Daily de-spiked incidence at the anchor.  The trailing-7 mean (81.1/d) understates the
# instantaneous level in a growing epidemic; the trailing-3 mean is 98.3/d.  Centre on 93/d.
I0 = np.exp(RNG.normal(np.log(93.0), 0.12, NSIM))

# Damped-growth daily rate  r(t) = r_inf + (r0 - r_inf) * exp(-t/tau)
#   r0    : current de-spiked growth (21-28 d log-linear read r = +0.0257..+0.0247 /d, x1.19-1.20/wk)
#   r_inf : asymptotic growth (plateau-centred; carries the peak/decline and the re-acceleration tails)
#   tau   : damping timescale (sub-exponential / response-maturation, GGM p_hat = 0.887 on 42 d)
r0    = RNG.normal(0.0257, 0.0100, NSIM)
r_inf = RNG.normal(-0.0060, 0.0160, NSIM)
tau   = np.exp(RNG.normal(np.log(20.0), 0.45, NSIM))

def cum_growth(t):
    """integral_0^t r(s) ds  for the damped-growth rate (t broadcast over simulations)."""
    ri, r_, ta = r_inf[:, None], r0[:, None], tau[:, None]
    return ri * t + (r_ - ri) * ta * (1.0 - np.exp(-t / ta))

# daily de-spiked ("transmission + steady confirmation throughput") incidence, days 1..29
days = np.arange(1, 30)
inc_daily = I0[:, None] * np.exp(cum_growth(days[None, :]))

DRC_DAYS = np.array([8, 15, 22, 29])              # days from anchor 2026-07-25 to each Sunday

# Reporting-cutoff slippage: the INSP feed has already dropped 6 of 73 report days, and the
# "cumulative as reported on horizon_date" is whatever the most recent SitRep says.  A persistent
# lag L (days) shifts every cutoff back.  P(L) = 0.65 / 0.20 / 0.10 / 0.05 for L = 0..3.
Lag = RNG.choice([0, 1, 2, 3], size=NSIM, p=[0.65, 0.20, 0.10, 0.05])
cut = np.clip(DRC_DAYS[None, :] - Lag[:, None], 1, 29)              # effective day index per horizon
csum = np.concatenate([np.zeros((NSIM, 1)), np.cumsum(inc_daily, axis=1)], axis=1)   # csum[:,k] = days 1..k
cum_trans = np.take_along_axis(csum, cut, axis=1)
new_trans = np.diff(np.concatenate([np.zeros((NSIM, 1)), cum_trans], axis=1), axis=1)

# --- discrete backlog dumps -------------------------------------------------
# 12,010 suspected cases were "under investigation" at the anchor (8,382 on 07-13, +3.0%/day),
# and one dump of ~288 confirmed / ~197 deaths landed on 07-22.  Model further dumps as a
# Bernoulli-lognormal per horizon window.
q_dump = 0.25
dump_hit = RNG.random((NSIM, 4)) < q_dump
dump_sz = np.exp(RNG.normal(np.log(200.0), 0.55, (NSIM, 4)))
new_batch = np.where(dump_hit, dump_sz, 0.0)

# --- reported weekly-new cases: transmission + batch + reporting noise ------
mean_cases = new_trans + new_batch
adm_noise = np.exp(RNG.normal(0.0, 0.07, (NSIM, 4)))          # administrative / reporting-day noise
new_cases = RNG.poisson(np.clip(mean_cases * adm_noise, 1e-6, None)).astype(float)

# --- deaths via a data-estimated incremental CFR ----------------------------
# de-spiked same-week incremental CFR, last 4 weeks: 0.441 0.584 0.539 0.494 (mean 0.515);
# de-spiked trailing-7 at the anchor = 278/568 = 0.489; last-3-day = 45.3/98.3 = 0.461.
# Batch dumps carry a much higher CFR (197/288 = 0.68 on 07-22).
cfr_level = np.clip(RNG.normal(0.500, 0.050, NSIM), 0.28, 0.72)          # per-simulation level
cfr_drift = RNG.normal(-0.010, 0.012, NSIM)                              # per-week drift
cfr_trans = np.clip(cfr_level[:, None] + cfr_drift[:, None] * np.arange(4)[None, :], 0.20, 0.80)
cfr_batch = np.clip(RNG.normal(0.65, 0.08, (NSIM, 4)), 0.25, 0.95)
mean_deaths = cfr_trans * new_trans + cfr_batch * new_batch
new_deaths = RNG.poisson(np.clip(mean_deaths * adm_noise, 1e-6, None)).astype(float)
new_deaths = np.minimum(new_deaths, np.maximum(new_cases, 0))            # deaths <= cases in-window

cum_cases = C0 + np.cumsum(new_cases, axis=1)
cum_deaths = D0 + np.cumsum(new_deaths, axis=1)

# ========================================================= UGANDA MONTE CARLO
u = pd.read_csv(ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv", parse_dates=["date"])
uv = pd.read_csv(ROOT / "data/processed/uganda/numerical_data_uganda_numerical_values.csv", parse_dates=["date"])
ug_anchor = u["date"].max()                                    # 2026-07-21
UC0 = int(u["cumulative_confirmed_cases"].iloc[-1])            # 20
UD0 = int(uv["cumulative_deaths"].iloc[0])                     # 2
UG_DAYS = np.array([(h - ug_anchor).days for h in HORIZON_DATES])   # 12, 19, 26, 33

# Exposure = DRC new *reported* confirmed cases in each Uganda horizon window.
# Window +1 runs 2026-07-22..2026-08-02: it contains 4 already-observed DRC days
# (07-22..07-25 = 664 reported confirmed) plus the simulated 07-26..08-02.
obs_2225 = float(full.loc[full["date"] > pd.Timestamp("2026-07-21"), "nc"].sum())   # 664
exposure = new_cases.copy()
exposure[:, 0] = exposure[:, 0] + obs_2225

# Importation-and-detection rate per DRC source confirmed case.
#   phase 1 (05-14..06-21, pre-hardening): 20 Uganda cases / 1040 DRC cases = 0.0192
#   phase 2 (06-21..07-25, hardened):       0 Uganda cases / 2152 DRC cases
#                                           Jeffreys Gamma(0.5, 2152): mean 2.3e-4, 95th 8.9e-4
# Two branches: "controls hold" (Jeffreys phase-2 posterior) and "controls erode" (~1/13 of the
# phase-1 rate).  The erosion weight rises with horizon: control erosion is a cumulative hazard,
# DRC's caseload roughly doubles over the window, and vigilance typically relaxes after the
# 42-day end-of-outbreak declaration (earliest 2026-08-02).
lam_hold = RNG.gamma(0.5, 1.0 / 2152.0, NSIM)[:, None]
lam_erode = RNG.gamma(2.0, 0.0015 / 2.0, NSIM)[:, None]
w_erode = np.array([0.03, 0.07, 0.11, 0.15])[None, :]
erode = RNG.random((NSIM, 4)) < w_erode
erode = np.maximum.accumulate(erode, axis=1)          # once eroded, stays eroded
lam = np.where(erode, lam_erode, lam_hold)
events = RNG.poisson(np.clip(lam * exposure, 0, None))
# cluster size = index case + local secondaries (Uganda record: 15 imported -> 5 local, 0.33/import)
sec = RNG.negative_binomial(0.5, 0.5 / (0.5 + 0.45), size=(NSIM, 4))
ug_new_cases = (events + np.where(events > 0, sec, 0)).astype(float)
# CFR for new Uganda cases: between Uganda's realized 2/20 = 0.10 and pooled historical BDBV 0.394
ug_cfr = RNG.beta(2.0, 6.0, NSIM)                                   # mean 0.25, 90% ~ [0.06, 0.52]
ug_new_deaths = RNG.binomial(ug_new_cases.astype(int), ug_cfr[:, None]).astype(float)

ug_cum_cases = UC0 + np.cumsum(ug_new_cases, axis=1)
ug_cum_deaths = UD0 + np.cumsum(ug_new_deaths, axis=1)

# =================================================================== ASSEMBLE
QS = [0.05, 0.25, 0.50, 0.75, 0.95]

def quant(a):
    return np.quantile(a, QS, axis=0)

def enforce(v):
    v = np.maximum(np.round(v), 0)
    return np.maximum.accumulate(v)          # lo90<=lo50<=median<=hi50<=hi90

def widen(Q, floor=None, lo_nondecreasing=False):
    """Q is 5x4 (quantile x horizon), rows = [lo90, lo50, median, hi50, hi90].
    Enforce (a) integer, non-negative, ordered quantiles; (b) 50% and 90% interval widths
    non-decreasing in the horizon.  For cumulative series the lower bounds are additionally
    forced non-decreasing across horizons (a cumulative count cannot fall)."""
    Q = np.maximum(np.round(Q), 0.0)
    if floor is not None:
        Q = np.maximum(Q, floor)
    Q = np.maximum.accumulate(Q, axis=0)                       # ordering within a horizon
    if lo_nondecreasing:                                       # a cumulative count cannot fall
        Q[0] = np.maximum.accumulate(Q[0])
        Q[1] = np.maximum.accumulate(Q[1])
    Q[1] = np.maximum(Q[1], Q[0]); Q[2] = np.maximum(Q[2], Q[1])
    for k in range(1, 4):                                      # widths must not shrink
        Q[3, k] = max(Q[3, k], Q[1, k] + (Q[3, k - 1] - Q[1, k - 1]))
        Q[4, k] = max(Q[4, k], Q[0, k] + (Q[4, k - 1] - Q[0, k - 1]))
    Q[3] = np.maximum(Q[3], Q[2]); Q[4] = np.maximum(Q[4], Q[3])
    return Q

rows = []
def emit(country, anchor_date, day_offsets, metric, new_sim, cum_sim, base):
    qn = quant(new_sim); qc = quant(cum_sim)
    # cumulative medians are forced to anchor + running sum of the weekly-new medians;
    # the MC cumulative quantiles are shifted by that (small) offset so the identity holds.
    med_new = np.round(qn[2])
    run = base + np.cumsum(med_new)
    qc = qc + (run - qc[2])[None, :]
    N = widen(qn, floor=0.0, lo_nondecreasing=False)
    C = widen(qc, floor=float(base), lo_nondecreasing=True)
    N[2] = med_new; N = widen(N, floor=0.0)                    # keep the median exactly
    C[2] = run;     C = widen(C, floor=float(base), lo_nondecreasing=True)
    for k in range(4):
        for typ, vals in (("new", N[:, k]), ("cumulative", C[:, k])):
            rows.append(dict(
                forecast_date=FORECAST_DATE.date(), anchor_date=anchor_date.date(),
                days_from_anchor=int(day_offsets[k]), country=country, metric=metric,
                type=typ, horizon=f"+{k+1}", horizon_date=HORIZON_DATES[k].date(),
                median=int(vals[2]), lo50=int(vals[1]), hi50=int(vals[3]),
                lo90=int(vals[0]), hi90=int(vals[4])))

emit("DRC", drc_anchor, DRC_DAYS, "cases", new_cases, cum_cases, C0)
emit("DRC", drc_anchor, DRC_DAYS, "deaths", new_deaths, cum_deaths, D0)
emit("Uganda", ug_anchor, UG_DAYS, "cases", ug_new_cases, ug_cum_cases, UC0)
emit("Uganda", ug_anchor, UG_DAYS, "deaths", ug_new_deaths, ug_cum_deaths, UD0)

df = pd.DataFrame(rows, columns=["forecast_date", "anchor_date", "days_from_anchor", "country",
                                 "metric", "type", "horizon", "horizon_date",
                                 "median", "lo50", "hi50", "lo90", "hi90"])
df = df.sort_values(["country", "metric", "type", "horizon"],
                    key=lambda s: s.map({"cases": 0, "deaths": 1, "new": 0, "cumulative": 1}).fillna(s)
                    if s.name in ("metric", "type") else s).reset_index(drop=True)
OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT, index=False)

# ================================================================ SELF-CHECKS
ok = True
def chk(cond, msg):
    global ok
    print(("PASS  " if cond else "FAIL  ") + msg)
    ok &= bool(cond)

chk(len(df) == 32, f"32 rows total ({len(df)})")
for c in ("DRC", "Uganda"):
    chk((df.country == c).sum() == 16, f"{c}: 16 rows")
chk(((df.lo90 <= df.lo50) & (df.lo50 <= df["median"]) &
     (df["median"] <= df.hi50) & (df.hi50 <= df.hi90)).all(), "quantile ordering")
chk((df[["median", "lo50", "hi50", "lo90", "hi90"]] >= 0).all().all(), "all values >= 0")
for c, m, base in (("DRC", "cases", C0), ("DRC", "deaths", D0),
                   ("Uganda", "cases", UC0), ("Uganda", "deaths", UD0)):
    s = df[(df.country == c) & (df.metric == m)]
    nn = s[s.type == "new"].sort_values("horizon")["median"].values
    cc = s[s.type == "cumulative"].sort_values("horizon")["median"].values
    chk(np.all(cc == base + np.cumsum(nn)), f"{c} {m}: cumulative median = anchor + sum(new medians)")
    chk(np.all(cc >= base), f"{c} {m}: cumulative >= anchor")
    for typ in ("cumulative", "new"):
        w = s[s.type == typ].sort_values("horizon")
        chk(np.all(np.diff((w.hi90 - w.lo90).values) >= 0), f"{c} {m}: {typ} 90% width widens")
        chk(np.all(np.diff((w.hi50 - w.lo50).values) >= 0), f"{c} {m}: {typ} 50% width widens")
    wc = s[s.type == "cumulative"].sort_values("horizon")
    chk(np.all(np.diff(wc["median"].values) >= 0), f"{c} {m}: cumulative median non-decreasing")
# implied CFR band
for c, base_c, base_d in (("DRC", C0, D0), ("Uganda", UC0, UD0)):
    s = df[(df.country == c) & (df.type == "cumulative")]
    for h in ("+1", "+2", "+3", "+4"):
        cc = s[(s.metric == "cases") & (s.horizon == h)]["median"].iloc[0]
        dd = s[(s.metric == "deaths") & (s.horizon == h)]["median"].iloc[0]
        inc_c = cc - base_c; inc_d = dd - base_d
        print(f"   {c} {h}: cumulative CFR {dd/cc:.3f}"
              + (f"  incremental CFR {inc_d/inc_c:.3f}" if inc_c > 0 else "  incremental CFR n/a"))

print("\nALL CHECKS PASS" if ok else "\nCHECKS FAILED")
print(f"\nwrote {OUT}\n")
print(df.to_string(index=False))

# ---- extra diagnostics for the write-up ----
print("\n[diag] DRC de-spiked trailing-7 cases/deaths at anchor:", t7c, t7d,
      " last-3-day mean:", round(last3c, 1), round(last3d, 1))
print("[diag] spike excess cases/deaths:", round(EXC_C), round(EXC_D))
print("[diag] P(>=1 new Uganda case) by horizon:",
      [round(float((ug_cum_cases[:, k] > UC0).mean()), 3) for k in range(4)])
print("[diag] P(>=1 new Uganda death) by horizon:",
      [round(float((ug_cum_deaths[:, k] > UD0).mean()), 3) for k in range(4)])
print("[diag] DRC mean weekly-new cases:", np.round(new_cases.mean(axis=0)).astype(int))
print("[diag] DRC P(weekly-new cases below previous week's de-spiked level 568*8/7):",
      round(float((new_cases[:, 0] < 649).mean()), 3))
print("[diag] DRC implied cum CFR quantiles at +4:",
      np.round(np.quantile(cum_deaths[:, 3] / cum_cases[:, 3], [0.05, 0.5, 0.95]), 3))
