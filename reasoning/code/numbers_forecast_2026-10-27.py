#!/usr/bin/env python3.13
"""THE GENERATOR for forecasts/numbers/2026-10-27_full.csv.

Every value in the CSV is a quantile of the joint Monte Carlo in numbers_model_2026-10-27.py.
Nothing is typed by hand.  Also writes reasoning/code/numbers_params_2026-10-27.json (the full
parameter set and central path) and prints the trace tables quoted in the reasoning file.

Run:  python3.13 reasoning/code/numbers_forecast_2026-10-27.py
"""
import csv, json, math, datetime as dt, importlib.util
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
spec = importlib.util.spec_from_file_location("nm", HERE / "numbers_model_2026-10-27.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

FORECAST_DATE = dt.date(2026, 10, 27)   # pipeline runtime contract: current UTC date
CUTOFF        = dt.date(2026, 10, 27)   # pipeline shared issue time
N_PATHS       = 200_000
SEED          = 20261027
OUT_CSV       = REPO / "forecasts/numbers/2026-10-27_full.csv"

HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
          "lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
PCT = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]

obs = M.load_series(CUTOFF)
est = M.estimate(obs)
HS  = M.horizons_for(FORECAST_DATE)
DB  = M.day_bounds_for(est["anchor_date"], HS)
DFA = [(h - est["anchor_date"]).days for h in HS]

print("=" * 90)
print(f"forecast_date {FORECAST_DATE}   cutoff {CUTOFF}")
print(f"anchor {est['anchor_date']}  cases {est['anchor_cases']}  deaths {est['anchor_deaths']}"
      f"  cumulative ratio {est['anchor_deaths']/est['anchor_cases']:.4f}")
print(f"horizons {[h.isoformat() for h in HS]}   days_from_anchor {DFA}")
print(f"window day-bounds from anchor {DB}  -> lengths {[b-a+1 for a,b in DB]}")
print("-" * 90)
print("ESTIMATOR")
print(f"  quasi-Poisson fits   : " + "  ".join(f"{w}d {r:+.5f}" for w, r in est["fits"].items()))
num = sum(M.PARAMS['GROWTH_WEIGHTS'][w] * est['fits'][w] for w in est['fits'] if est['fits'][w] is not None)
print(f"  r_fit (weighted)     : {est['r_fit']:+.7f}/day   weekly x{math.exp(7*est['r_fit']):.5f}"
      f"   [check {num:+.7f}]")
print(f"  r0 = (1-{M.PARAMS['GROWTH_PERSISTENCE_WEIGHT']}) * r_fit = {est['r0']:+.7f}/day"
      f"   weekly x{math.exp(7*est['r0']):.5f}")
print("  level windows (raw -> re-centred to anchor at r0):")
for w, (raw, rec) in est["levels"].items():
    print(f"     {w:2d}d  {raw:7.4f}/day -> {rec:7.4f}/day   weight {M.PARAMS['LEVEL_WEIGHTS'][w]:.2f}"
          f"   contribution {M.PARAMS['LEVEL_WEIGHTS'][w]*rec:8.5f}")
print(f"  L0 = {est['L0']:.5f} cases/day   ( = {est['L0']*7:.2f} per week )")
print("  ratio windows:", "  ".join(f"{w}d {r:.5f}" for w, r in est["ratios"].items()))
print(f"  rho = {est['rho']:.6f}  (RHO_ADJ {M.PARAMS['RHO_ADJ']})")

cp = M.central_path(est, DB)
print("-" * 90)
print("DETERMINISTIC CENTRAL PATH  mu(t) = L0 * exp(r0 * sum_k<=t DAMP^((k-1)/7))")
for j, (c, d) in enumerate(cp):
    print(f"  +{j+1} ({DB[j][0]}..{DB[j][1]} d, {DB[j][1]-DB[j][0]+1} days): "
          f"new cases {c:8.2f}   new deaths {d:7.2f}   implied ratio {d/c:.4f}")

newc, newd = M.simulate(est, DB, N_PATHS, SEED)
cumc = est["anchor_cases"] + np.cumsum(newc, axis=1)
cumd = est["anchor_deaths"] + np.cumsum(newd, axis=1)

def q(a):
    return np.round(np.percentile(a, PCT)).astype(np.int64)

rows = []
for metric, newa, cuma, anchor in (("cases", newc, cumc, est["anchor_cases"]),
                                   ("deaths", newd, cumd, est["anchor_deaths"])):
    for typ, arr in (("new", newa), ("cumulative", cuma)):
        for j in range(4):
            vals = q(arr[:, j])
            if typ == "cumulative" and j == 0:
                # identity: at +1, cumulative = anchor + new at EVERY quantile (re-asserted)
                vals = anchor + q(newa[:, 0])
            vals = np.maximum.accumulate(np.maximum(vals, 0))     # enforce ascending, >= 0
            rows.append([FORECAST_DATE.isoformat(), est["anchor_date"].isoformat(), str(DFA[j]),
                         "DRC", metric, typ, f"+{j+1}", HS[j].isoformat()] +
                        [str(int(v)) for v in vals])

# cumulative must also be non-decreasing ACROSS horizons at every quantile (true path-wise,
# re-asserted after rounding)
for metric in ("cases", "deaths"):
    idx = [i for i, r in enumerate(rows) if r[4] == metric and r[5] == "cumulative"]
    for a, b in zip(idx, idx[1:]):
        for k in range(8, 27):
            rows[b][k] = str(max(int(rows[b][k]), int(rows[a][k])))

OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
with open(OUT_CSV, "w", newline="") as f:
    f.write(HEADER + "\n")
    w = csv.writer(f, lineterminator="\n")
    for r in rows:
        w.writerow(r)
print("-" * 90)
print(f"wrote {OUT_CSV}  ({len(rows)} data rows)")

# ------------------------------------------------------------------ trace
print("\nSHIPPED MEDIANS")
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        sel = [r for r in rows if r[4] == metric and r[5] == typ]
        print(f"  {metric:6s} {typ:10s}: " + "  ".join(f"+{j+1} {sel[j][17]:>6s}" for j in range(4)))

print("\nBAND WIDTHS (90% interval of `new`, and implied log-sd)")
for metric, arr in (("cases", newc), ("deaths", newd)):
    for j in range(4):
        lo, hi = np.percentile(arr[:, j], [5, 95]); med = np.median(arr[:, j])
        print(f"  {metric:6s} +{j+1}: {lo:7.0f} - {hi:7.0f}  median {med:6.0f}"
              f"   x{lo/med:.2f} .. x{hi/med:.2f}   log-sd {(math.log(hi/lo))/(2*1.6449):.3f}")
print("\nBAND WIDTHS (90% interval of `cumulative`)")
for metric, arr in (("cases", cumc), ("deaths", cumd)):
    for j in range(4):
        lo, hi = np.percentile(arr[:, j], [5, 95]); med = np.median(arr[:, j])
        print(f"  {metric:6s} +{j+1}: {lo:7.0f} - {hi:7.0f}  median {med:6.0f}"
              f"   log-sd {(math.log(hi/lo))/(2*1.6449):.3f}")

print("\nHORIZON DEPENDENCE - Spearman rank correlation of `new` cases between horizons")
def spearman(a, b):
    ra = np.argsort(np.argsort(a)); rb = np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])
sub = slice(0, 40000)
for i in range(4):
    print("   " + "  ".join(f"{spearman(newc[sub, i], newc[sub, j]):.3f}" for j in range(4)))
print("   cases<->deaths within window: " +
      "  ".join(f"+{j+1} {spearman(newc[sub, j], newd[sub, j]):.3f}" for j in range(4)))

print("\nNAMED SCENARIOS - carry a stated daily rate forward at a stated weekly factor")
# This round the anchor is a SATURDAY, so the +1 window is 8 days, not 7; every scenario path is
# therefore built day-by-day from the window day-bounds, not as 'weekly total x factor^k'.
# The base rate is the 10-day trailing mean, NOT the 7-day: the 7-day window is the one outlier
# among all window lengths because the 2026-10-17/-10-18 reporting pair splits inside it.
r7 = est["levels"][10][0]
print(f"   (trailing 10-day rate at the anchor = {r7:.4f} cases/day;"
      f" 7-day {est['levels'][7][0]:.4f}, 14-day {est['levels'][14][0]:.4f};"
      f" window lengths: {[b-a+1 for a,b in DB]} days)")
print(f"   {'scenario':38s} {'+1':>6} {'+2':>6} {'+3':>6} {'+4':>6}  {'percentiles of new cases':>26}"
      f"  {'+4 cum':>8} {'pct':>4}")
scen = [("28-day QP fit continues", math.exp(7*est['fits'][28])),
        ("14-day QP fit continues", math.exp(7*est['fits'][14])),
        ("21-day QP fit continues", math.exp(7*est['fits'][21])),
        ("SHIPPED central path", None),
        ("flat persistence (x1.000/wk)", 1.0),
        ("10-day QP fit continues", math.exp(7*est['fits'][10])),
        ("42-day QP fit continues", math.exp(7*est['fits'][42])),
        ("56-day QP fit continues", math.exp(7*est['fits'][56])),
        ("8-week weekly regression", None), ]
# 8-week weekly regression factor, recomputed here from the series
ac, ad = M._adjusted(obs)
day0, ci, di = M._interp(obs, ac, ad, est["anchor_date"])
weeks = []
i2 = (est["anchor_date"] - day0).days
for jj in range(7, -1, -1):
    weeks.append(float(ci[i2 - 7*jj] - ci[i2 - 7*jj - 7]))
breg = np.polyfit(np.arange(8.0), np.log(np.array(weeks)), 1)
scen = [(n, (math.exp(breg[0]) if n == "8-week weekly regression" else f)) for n, f in scen]
for name, fac in scen:
    if name == "SHIPPED central path":
        path = [c for c, _ in cp]
    else:
        # day-by-day: day t (1-based from the anchor) has intensity r7 * fac**(t/7)
        path = [sum(r7 * fac ** (t / 7.0) for t in range(a, b + 1)) for (a, b) in DB]
    pcts = [float((newc[:, j] < path[j]).mean() * 100) for j in range(4)]
    cum4 = est["anchor_cases"] + sum(path)
    p4 = float((cumc[:, 3] < cum4).mean() * 100)
    lab = f"{name}" + (f" (x{fac:.3f}/wk)" if fac else "")
    print(f"   {lab:38s} {path[0]:6.0f} {path[1]:6.0f} {path[2]:6.0f} {path[3]:6.0f}  "
          f"{pcts[0]:5.0f} /{pcts[1]:5.0f} /{pcts[2]:5.0f} /{pcts[3]:5.0f}   {cum4:8.0f} {p4:4.0f}")

print("\nTAIL PROBABILITIES from the shipped distribution")
print(f"   P(+4 week lower than +2 week)            = {np.mean(newc[:,3] < newc[:,1]):.2f}")
print(f"   P(+4 weekly new cases < 420)             = {np.mean(newc[:,3] < 420):.2f}")
print(f"   P(+4 weekly new cases > 620)             = {np.mean(newc[:,3] > 620):.2f}")
print(f"   P(cumulative cases 2026-11-22 > 11500)   = {np.mean(cumc[:,3] > 11500):.2f}")
print(f"   P(cumulative cases 2026-11-22 > 12500)   = {np.mean(cumc[:,3] > 12500):.2f}")
print(f"   P(cumulative deaths 2026-11-22 > 5900)   = {np.mean(cumd[:,3] > 5900):.2f}")
print(f"   median implied deaths/cases per window   = "
      + " ".join(f"{np.median(newd[:,j])/np.median(newc[:,j]):.3f}" for j in range(4)))
print(f"   median cumulative reported ratio at +4   = {np.median(cumd[:,3])/np.median(cumc[:,3]):.4f}"
      f"  (anchor {est['anchor_deaths']/est['anchor_cases']:.4f})")

params_out = dict(
    forecast_date=FORECAST_DATE.isoformat(), cutoff=CUTOFF.isoformat(),
    anchor_date=est["anchor_date"].isoformat(), anchor_cases=est["anchor_cases"],
    anchor_deaths=est["anchor_deaths"],
    horizons=[h.isoformat() for h in HS], days_from_anchor=DFA, day_bounds=DB,
    n_paths=N_PATHS, seed=SEED,
    params={k: (list(v) if isinstance(v, tuple) else v) for k, v in M.PARAMS.items()},
    estimator=dict(L0=est["L0"], r_fit=est["r_fit"], r0=est["r0"], rho=est["rho"],
                   weekly_factor_fit=math.exp(7*est["r_fit"]),
                   weekly_factor_r0=math.exp(7*est["r0"]),
                   qp_fits={str(k): v for k, v in est["fits"].items()},
                   levels={str(k): list(v) for k, v in est["levels"].items()},
                   ratios={str(k): v for k, v in est["ratios"].items()}),
    central_path=[[c, d] for c, d in cp],
    medians=dict(new_cases=[int(np.median(newc[:, j])) for j in range(4)],
                 new_deaths=[int(np.median(newd[:, j])) for j in range(4)],
                 cum_cases=[int(np.median(cumc[:, j])) for j in range(4)],
                 cum_deaths=[int(np.median(cumd[:, j])) for j in range(4)]),
)
(HERE / "numbers_params_2026-10-27.json").write_text(json.dumps(params_out, indent=1))
print(f"\nwrote {HERE/'numbers_params_2026-10-27.json'}")
