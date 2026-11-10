#!/usr/bin/env python3.13
"""EVIDENCE + DIAGNOSTICS for the DRC reported-confirmed numbers forecast, round 2026-11-10.

Reads only data/processed/DRC_numerical_data_daily.csv (the reference series) and the prior
rounds' CSVs.  Computes every quantity the write-up quotes.  Nothing clinical, laboratory,
biological or operational is read, derived or stored anywhere.

  A  trailing-window mean daily reported rates, W = 5..28
  B  weekly increments on the anchor-aligned grid and on the true-Sunday grid
  C  death:case ratio by trailing window, and on 14-/28-day blocks
  D  weekday relatives and their sampling error
  E  interval-censored quasi-Poisson growth fits, W = 10..56
  F  NegBin dispersion k (cases unconditional, deaths conditional on cases)
  G  bulk-reclassification scan
  H  reporting-gap census
  I  lag-1 autocorrelation of daily increments
  J  "are the last days low?" test
  K  two-Sunday effect in the 8-day bridging window
  L  ratio trend and detrended log-sd of the weekly ratio
  N  outcome balance (resolution deficit)
  P  scoring of every prior round of this task against the series as it now stands
"""
import csv, json, math, datetime as dt
from pathlib import Path
import numpy as np

REPO   = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
OUT    = REPO / "reasoning/code/numbers_evidence_2026-11-10.json"

FORECAST_DATE = dt.date(2026, 11, 10)
CUTOFF        = dt.date(2026, 11, 10)

# ---------------------------------------------------------------------------- load
cases, deaths, recov = {}, {}, {}
with SERIES.open() as fh:
    for r in csv.DictReader(fh):
        if r["nom"] != "DRC":
            continue
        d = dt.date.fromisoformat(r["date"])
        if d > CUTOFF:
            continue
        if r["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(r["national_cumulative_confirmed_deaths"])
        if r["national_cumulative_recovered_cases"].strip():
            recov[d] = int(r["national_cumulative_recovered_cases"])

anchor = max(max(cases), max(deaths))
A_C, A_D = cases[anchor], deaths[anchor]
hs, d = [], FORECAST_DATE + dt.timedelta(days=1)
while len(hs) < 4:
    if d.weekday() == 6:
        hs.append(d); d += dt.timedelta(days=7)
    else:
        d += dt.timedelta(days=1)
dfa = [(h - anchor).days for h in hs]

E = {"anchor_date": anchor.isoformat(), "anchor_cases": A_C, "anchor_deaths": A_D,
     "anchor_weekday": anchor.strftime("%A"),
     "n_rows_cases": len(cases), "n_rows_deaths": len(deaths),
     "first_date": min(cases).isoformat(), "last_date": max(cases).isoformat(),
     "horizons": [h.isoformat() for h in hs], "days_from_anchor": dfa}

def wrate(series, a, W):
    his = [x for x in series if x <= a]
    los = [x for x in series if x <= a - dt.timedelta(days=W)]
    if not his or not los:
        return None
    hi, lo = max(his), max(los)
    span = (hi - lo).days
    return (series[hi] - series[lo]) / span if span > 0 else None

# ---------------------------------------------------------------------------- A
E["A_trailing_rates"] = {
    str(W): {"cases_per_day": wrate(cases, anchor, W), "deaths_per_day": wrate(deaths, anchor, W)}
    for W in (5, 6, 7, 8, 10, 12, 14, 18, 21, 24, 28, 35, 42, 56)}

# ---------------------------------------------------------------------------- B
def grid(series, end, step=7, n=14):
    out = []
    for i in range(n):
        b = end - dt.timedelta(days=step * i)
        a = b - dt.timedelta(days=step)
        hb = [x for x in series if x <= b]; ha = [x for x in series if x <= a]
        if not hb or not ha:
            break
        bb, aa = max(hb), max(ha)
        sp = (bb - aa).days
        if sp <= 0:
            break
        out.append({"week_end": b.isoformat(), "value": series[bb] - series[aa],
                    "true_span_days": sp, "per_day": (series[bb]-series[aa]) / sp})
    return out

last_sunday = anchor - dt.timedelta(days=(anchor.weekday() + 1) % 7)
E["B_weekly_anchor_grid_cases"]  = grid(cases, anchor)
E["B_weekly_anchor_grid_deaths"] = grid(deaths, anchor)
E["B_last_sunday"] = last_sunday.isoformat()
E["B_weekly_sunday_grid_cases"]  = grid(cases, last_sunday)
E["B_weekly_sunday_grid_deaths"] = grid(deaths, last_sunday)

# ---------------------------------------------------------------------------- C
E["C_rho_by_window"] = {}
for W in (7, 10, 14, 21, 28, 35, 42, 56, 84):
    rc, rd = wrate(cases, anchor, W), wrate(deaths, anchor, W)
    E["C_rho_by_window"][str(W)] = (rd / rc) if (rc and rd is not None) else None

def blocks(width, n):
    out = []
    for i in range(n):
        b = anchor - dt.timedelta(days=width * i)
        a = b - dt.timedelta(days=width)
        hb = [x for x in cases if x <= b]; ha = [x for x in cases if x <= a]
        gb = [x for x in deaths if x <= b]; ga = [x for x in deaths if x <= a]
        if not (hb and ha and gb and ga):
            break
        dc = cases[max(hb)] - cases[max(ha)]
        dd = deaths[max(gb)] - deaths[max(ga)]
        if dc <= 0:
            break
        out.append({"end": b.isoformat(), "cases": dc, "deaths": dd, "ratio": dd / dc})
    return out
E["C_blocks_14"] = blocks(14, 7)
E["C_blocks_28"] = blocks(28, 5)
E["C_cumulative_cfr"] = A_D / A_C

# ---------------------------------------------------------------------------- D
def weekday(series, days=56):
    ds = sorted(x for x in series if anchor - dt.timedelta(days=days) <= x <= anchor)
    buck = {i: [] for i in range(7)}
    for a, b in zip(ds, ds[1:]):
        if (b - a).days == 1:
            buck[b.weekday()].append(series[b] - series[a])
    allv = [x for v in buck.values() for x in v]
    g = float(np.mean(allv))
    rel = {i: (float(np.mean(buck[i])) / g if buck[i] else 1.0) for i in range(7)}
    m = float(np.mean(list(rel.values())))
    rel = {i: v / m for i, v in rel.items()}
    # per-cell sampling se of the relative, from the pooled within-day cv
    cv = float(np.std(allv, ddof=1)) / g
    se = {i: (cv / math.sqrt(len(buck[i])) if buck[i] else None) for i in range(7)}
    return {"rel": {dt.date(2026,1,4+i).strftime("%a"): rel[i] for i in range(7)},
            "spread_sd": float(np.std(list(rel.values()), ddof=1)),
            "mean_cell_se": float(np.mean([v for v in se.values() if v])),
            "n_per_cell": {dt.date(2026,1,4+i).strftime("%a"): len(buck[i]) for i in range(7)}}
E["D_weekday_cases"]  = weekday(cases)
E["D_weekday_deaths"] = weekday(deaths)

# ---------------------------------------------------------------------------- E
def qp(series, W):
    ds = sorted(x for x in series if anchor - dt.timedelta(days=W) <= x <= anchor)
    iv = []
    for a, b in zip(ds, ds[1:]):
        n = (b - a).days
        iv.append(((b - anchor).days - (n - 1) / 2.0, n, series[b] - series[a]))
    if len(iv) < 4 or sum(y for _, _, y in iv) <= 0:
        return None, None
    r, a0 = 0.0, math.log(sum(y for _,_,y in iv) / sum(n for _,n,_ in iv))
    for _ in range(200):
        g = np.zeros(2); H = np.zeros((2, 2))
        for mid, n, y in iv:
            mu = n * math.exp(a0 + r * mid)
            g += np.array([y - mu, mid * (y - mu)])
            H += np.array([[mu, mid*mu], [mid*mu, mid*mid*mu]])
        st = np.linalg.solve(H, g); a0 += st[0]; r += st[1]
        if max(abs(st)) < 1e-12:
            break
    # quasi-Poisson dispersion
    num = 0.0
    for mid, n, y in iv:
        mu = n * math.exp(a0 + r * mid)
        num += (y - mu) ** 2 / mu
    return r, num / max(len(iv) - 2, 1)

E["E_growth_fits"] = {}
for W in (10, 14, 21, 28, 35, 42, 56, 84):
    for nm, s in (("cases", cases), ("deaths", deaths)):
        r, phi = qp(s, W)
        E["E_growth_fits"].setdefault(str(W), {})[nm] = {
            "r_per_day": r, "weekly_factor": (math.exp(7*r) if r is not None else None), "phi": phi}

# ---------------------------------------------------------------------------- F
def kdisp(series, W, ref=None):
    ds = sorted(x for x in series if anchor - dt.timedelta(days=W) <= x <= anchor)
    inc, mus = [], []
    for a, b in zip(ds, ds[1:]):
        n = (b - a).days
        if n != 1:
            continue
        inc.append(series[b] - series[a])
    if len(inc) < 6:
        return None
    m = float(np.mean(inc)); v = float(np.var(inc, ddof=1))
    return (m*m / (v - m)) if v > m else None
E["F_k_cases"]  = {str(W): kdisp(cases, W) for W in (14, 21, 28, 35, 56)}

def kdeaths(W):
    """dispersion of deaths conditional on the same day's cases: residual of d - rho*c."""
    ds = sorted(x for x in cases if anchor - dt.timedelta(days=W) <= x <= anchor)
    pc, pd = [], []
    for a, b in zip(ds, ds[1:]):
        if (b - a).days != 1 or a not in deaths or b not in deaths:
            continue
        pc.append(cases[b]-cases[a]); pd.append(deaths[b]-deaths[a])
    if len(pc) < 6:
        return None
    pc, pd = np.array(pc, float), np.array(pd, float)
    rho = pd.sum() / pc.sum()
    mu = rho * pc
    v = float(np.mean((pd - mu) ** 2)); m = float(np.mean(mu))
    return (m*m / (v - m)) if v > m else None
E["F_k_deaths"] = {str(W): kdeaths(W) for W in (14, 21, 28, 35, 56)}

# ---------------------------------------------------------------------------- G
ds = sorted(cases)
dumps = []
for i, (a, b) in enumerate(zip(ds, ds[1:])):
    n = (b - a).days
    inc = (cases[b] - cases[a]) / n
    prior = [cases[y]-cases[x] for x, y in zip(ds[max(0,i-7):i], ds[max(1,i-6):i+1])
             if (y-x).days == 1]
    if len(prior) >= 4:
        m = float(np.mean(prior))
        if m > 0 and inc > 3.0 * m:
            dumps.append({"date": b.isoformat(), "per_day": inc, "trailing_mean": m,
                          "ratio": inc/m})
E["G_dumps"] = dumps
E["G_days_since_last_dump"] = ((anchor - dt.date.fromisoformat(dumps[-1]["date"])).days
                               if dumps else None)
E["G_record_days"] = (max(cases) - min(cases)).days

# ---------------------------------------------------------------------------- H
span_days = [min(cases) + dt.timedelta(days=i) for i in range((anchor - min(cases)).days + 1)]
miss_both = [d for d in span_days if d not in cases and d not in deaths]
miss_donly = [d for d in span_days if d in cases and d not in deaths]
sundays = [d for d in span_days if d.weekday() == 6]
E["H_gaps"] = {
    "n_span_days": len(span_days),
    "missing_both": [d.isoformat() for d in miss_both],
    "missing_deaths_only": [d.isoformat() for d in miss_donly],
    "missing_both_last30": [d.isoformat() for d in miss_both if d > anchor - dt.timedelta(days=30)],
    "missing_donly_last30": [d.isoformat() for d in miss_donly if d > anchor - dt.timedelta(days=30)],
    "sundays_total": len(sundays),
    "sundays_reported": sum(1 for d in sundays if d in cases),
    "last12_sundays_reported": sum(1 for d in sundays[-12:] if d in cases)}

# ---------------------------------------------------------------------------- I
def ac1(series, days):
    ds = sorted(x for x in series if anchor - dt.timedelta(days=days) <= x <= anchor)
    inc = [(b, series[b]-series[a]) for a, b in zip(ds, ds[1:]) if (b-a).days == 1]
    v = [x for _, x in inc]
    if len(v) < 10:
        return None
    v = np.array(v, float)
    return float(np.corrcoef(v[:-1], v[1:])[0, 1])
E["I_lag1_autocorr"] = {"cases": {str(D): ac1(cases, D) for D in (28, 56, 84)},
                        "deaths": {str(D): ac1(deaths, D) for D in (28, 56, 84)}}

# ---------------------------------------------------------------------------- J
def lowtest(series, days=90):
    ds = sorted(x for x in series if anchor - dt.timedelta(days=days+8) <= x <= anchor)
    rr = []
    for i in range(8, len(ds)):
        b, a = ds[i], ds[i-1]
        if (b - a).days != 1:
            continue
        prior = [series[y]-series[x] for x, y in zip(ds[i-8:i-1], ds[i-7:i]) if (y-x).days == 1]
        if len(prior) < 5:
            continue
        m = float(np.mean(prior))
        if m > 0:
            rr.append((b, (series[b]-series[a]) / m))
    v = np.array([x for _, x in rr])
    return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)),
            "last5": [{"date": d.isoformat(), "ratio": r} for d, r in rr[-5:]],
            "z_last": (rr[-1][1] - float(v.mean())) / float(v.std(ddof=1))}
E["J_last_days_low_cases"]  = lowtest(cases)
E["J_last_days_low_deaths"] = lowtest(deaths)

# ---------------------------------------------------------------------------- K
w = E["D_weekday_cases"]["rel"]; wd = E["D_weekday_deaths"]["rel"]
names = [dt.date(2026,1,4+i).strftime("%a") for i in range(7)]
bridge_days = [(anchor + dt.timedelta(days=i+1)) for i in range(dfa[0])]
E["K_bridge"] = {
    "window_days": dfa[0],
    "days": [d.isoformat() + " " + d.strftime("%a") for d in bridge_days],
    "naive_factor_vs_week": dfa[0] / 7.0,
    "weekday_factor_cases": sum(w[d.strftime("%a")] for d in bridge_days) / 7.0,
    "weekday_factor_deaths": sum(wd[d.strftime("%a")] for d in bridge_days) / 7.0}

# ---------------------------------------------------------------------------- L
sg_c = E["B_weekly_sunday_grid_cases"]; sg_d = E["B_weekly_sunday_grid_deaths"]
rat = [(dt.date.fromisoformat(a["week_end"]), b["value"]/a["value"])
       for a, b in zip(sg_c, sg_d) if a["value"] > 0]
rat = rat[::-1]
E["L_sunday_week_ratio"] = [{"week_end": d.isoformat(), "ratio": r} for d, r in rat]
for k in (4, 6, 8, 9):
    sub = rat[-k:]
    if len(sub) >= 3:
        x = np.arange(len(sub), dtype=float); y = np.log([r for _, r in sub])
        sl = float(np.polyfit(x, y, 1)[0])
        res = y - np.polyval(np.polyfit(x, y, 1), x)
        E.setdefault("L_ratio_slope_per_week", {})[str(k)] = sl
        E.setdefault("L_ratio_detrended_logsd", {})[str(k)] = float(np.std(res, ddof=1))

# ---------------------------------------------------------------------------- N
def balance(days):
    a = anchor - dt.timedelta(days=days)
    def dd(s):
        hb = [x for x in s if x <= anchor]; ha = [x for x in s if x <= a]
        return (s[max(hb)] - s[max(ha)]) if (hb and ha) else None
    c, d_, r_ = dd(cases), dd(deaths), dd(recov)
    if None in (c, d_, r_) or not c:
        return None
    return {"new_cases": c, "new_deaths": d_, "new_recovered": r_,
            "deficit": c - d_ - r_, "deficit_share": (c - d_ - r_) / c}
E["N_outcome_balance"] = {str(D): balance(D) for D in (14, 28, 56)}

# ---------------------------------------------------------------------------- P  prior rounds
prior = []
for p in sorted((REPO / "forecasts/numbers").glob("*_full.csv")):
    rows = [r for r in csv.DictReader(p.open()) if r["country"] == "DRC"]
    if not rows:
        continue
    ad = dt.date.fromisoformat(rows[0]["anchor_date"])
    rec = {"round": p.stem.replace("_full", ""), "anchor_date": ad.isoformat(), "scores": {}}
    for r in rows:
        if r["type"] != "new":
            continue
        h = dt.date.fromisoformat(r["horizon_date"])
        # window length: the bridging interval at +1, exactly 7 days at +2..+4
        nd = int(r["days_from_anchor"]) if r["horizon"] == "+1" else 7
        start = h - dt.timedelta(days=nd)
        s = cases if r["metric"] == "cases" else deaths
        hb = [x for x in s if x <= h]; ha = [x for x in s if x <= start]
        if not hb or not ha:
            continue
        obs_end, obs_start = max(hb), max(ha)
        obs_days = (obs_end - obs_start).days
        if obs_days <= 0 or obs_end <= start:
            continue
        obs = s[obs_end] - s[obs_start]
        pro = obs_days / nd                 # fraction of the window actually observed
        med = float(r["median"]) * pro
        keys = ("lo90","lo50","hi50","hi90","lo60","hi60","lo70","hi70","lo80","hi80",
                "lo30","hi30","lo40","hi40","lo20","hi20","lo10","hi10")
        qs = {k: (float(r[k]) * pro if k in r and r[k] != "" else None) for k in keys}
        full19 = all(qs[k] is not None for k in keys)
        rec["scores"][f"{r['metric']}{r['horizon']}"] = {
            "observed": obs, "obs_days": obs_days, "window_days": nd, "prorate": pro,
            "median_prorated": med, "obs_over_median": obs/med if med else None,
            "in50": qs["lo50"] <= obs <= qs["hi50"], "in90": qs["lo90"] <= obs <= qs["hi90"],
            "pit_bucket": (None if not full19 else next((lbl for lbl, lo, hi in
                [("<5", -1e18, qs["lo90"]), ("5-10", qs["lo90"], qs["lo80"]),
                 ("10-15", qs["lo80"], qs["lo70"]), ("15-20", qs["lo70"], qs["lo60"]),
                 ("20-25", qs["lo60"], qs["lo50"]), ("25-30", qs["lo50"], qs["lo40"]),
                 ("30-35", qs["lo40"], qs["lo30"]), ("35-40", qs["lo30"], qs["lo20"]),
                 ("40-45", qs["lo20"], qs["lo10"]), ("45-50", qs["lo10"], med),
                 ("50-55", med, qs["hi10"]), ("55-60", qs["hi10"], qs["hi20"]),
                 ("60-65", qs["hi20"], qs["hi30"]), ("65-70", qs["hi30"], qs["hi40"]),
                 ("70-75", qs["hi40"], qs["hi50"]), ("75-80", qs["hi50"], qs["hi60"]),
                 ("80-85", qs["hi60"], qs["hi70"]), ("85-90", qs["hi70"], qs["hi80"]),
                 ("90-95", qs["hi80"], qs["hi90"]), (">95", qs["hi90"], 1e18)]
                if lo <= obs <= hi), None))}
    prior.append(rec)
E["P_prior_rounds"] = prior

OUT.write_text(json.dumps(E, indent=2, default=str))

# ------------------------------------------------------------------ console summary
print(f"anchor {anchor} ({anchor.strftime('%A')})  cases {A_C}  deaths {A_D}")
print(f"horizons {[h.isoformat() for h in hs]}  dfa {dfa}")
print("\nA trailing rates (cases/day | deaths/day):")
for W, v in E["A_trailing_rates"].items():
    print(f"  W={W:>2}  {v['cases_per_day']:7.3f} | {v['deaths_per_day']:7.3f}"
          f"   rho {v['deaths_per_day']/v['cases_per_day']:.4f}")
print("\nB weekly increments, anchor(Sat) grid, newest first:")
print("  cases :", "  ".join(f"{x['value']}" for x in E["B_weekly_anchor_grid_cases"][:10]))
print("  ends  :", "  ".join(x['week_end'][5:] for x in E["B_weekly_anchor_grid_cases"][:10]))
print("  deaths:", "  ".join(f"{x['value']}" for x in E["B_weekly_anchor_grid_deaths"][:10]))
print("\nB weekly increments, true-Sunday grid (end %s), newest first:" % last_sunday)
print("  cases :", "  ".join(f"{x['value']}" for x in E["B_weekly_sunday_grid_cases"][:10]))
print("  ends  :", "  ".join(x['week_end'][5:] for x in E["B_weekly_sunday_grid_cases"][:10]))
print("  deaths:", "  ".join(f"{x['value']}" for x in E["B_weekly_sunday_grid_deaths"][:10]))
print("\nC rho by trailing window:", {k: (round(v,4) if v else None)
                                     for k, v in E["C_rho_by_window"].items()})
print("C 14d blocks:", [(b["end"][5:], round(b["ratio"],3)) for b in E["C_blocks_14"]])
print("C 28d blocks:", [(b["end"][5:], round(b["ratio"],3)) for b in E["C_blocks_28"]])
print(f"C cumulative CFR {E['C_cumulative_cfr']:.4f}")
print("\nE growth fits (cases r/day, weekly factor, phi):")
for W, v in E["E_growth_fits"].items():
    c = v["cases"]; d_ = v["deaths"]
    print(f"  W={W:>2}  cases r={c['r_per_day']:+.5f} x{c['weekly_factor']:.4f} phi={c['phi']:.2f}"
          f"   deaths r={d_['r_per_day']:+.5f} x{d_['weekly_factor']:.4f} phi={d_['phi']:.2f}")
print("\nF k cases:", {k: (round(v,1) if v else None) for k,v in E["F_k_cases"].items()})
print("F k deaths:", {k: (round(v,1) if v else None) for k,v in E["F_k_deaths"].items()})
print("\nG dumps:", E["G_dumps"], " days since last:", E["G_days_since_last_dump"],
      " record days:", E["G_record_days"])
print("\nH gaps:", json.dumps(E["H_gaps"], indent=2))
print("\nI lag-1 autocorr:", json.dumps({k: {a: (round(b,3) if b else None) for a,b in v.items()}
                                        for k, v in E["I_lag1_autocorr"].items()}))
print("\nJ cases last-days ratio to prior 7d mean: mean %.3f sd %.3f  last5 %s  z_last %.2f"
      % (E["J_last_days_low_cases"]["mean"], E["J_last_days_low_cases"]["sd"],
         [(x['date'][5:], round(x['ratio'],3)) for x in E["J_last_days_low_cases"]["last5"]],
         E["J_last_days_low_cases"]["z_last"]))
print("J deaths: mean %.3f sd %.3f  last5 %s  z_last %.2f"
      % (E["J_last_days_low_deaths"]["mean"], E["J_last_days_low_deaths"]["sd"],
         [(x['date'][5:], round(x['ratio'],3)) for x in E["J_last_days_low_deaths"]["last5"]],
         E["J_last_days_low_deaths"]["z_last"]))
print("\nK bridge:", json.dumps(E["K_bridge"], indent=2))
print("\nD weekday cases rel:", {k: round(v,3) for k,v in E["D_weekday_cases"]["rel"].items()},
      " spread_sd %.3f mean_cell_se %.3f" % (E["D_weekday_cases"]["spread_sd"],
                                             E["D_weekday_cases"]["mean_cell_se"]))
print("D weekday deaths rel:", {k: round(v,3) for k,v in E["D_weekday_deaths"]["rel"].items()},
      " spread_sd %.3f mean_cell_se %.3f" % (E["D_weekday_deaths"]["spread_sd"],
                                             E["D_weekday_deaths"]["mean_cell_se"]))
print("\nL sunday-week ratios:", [(x["week_end"][5:], round(x["ratio"],4))
                                  for x in E["L_sunday_week_ratio"]])
print("L slope/week:", {k: round(v,4) for k,v in E["L_ratio_slope_per_week"].items()})
print("L detrended logsd:", {k: round(v,4) for k,v in E["L_ratio_detrended_logsd"].items()})
print("\nN outcome balance:", json.dumps(E["N_outcome_balance"], indent=2))
print("\nP prior-round scores (new, observed/median prorated):")
hdr = ["cases+1","cases+2","cases+3","cases+4","deaths+1","deaths+2","deaths+3","deaths+4"]
print("  round        " + "  ".join(f"{h:>9}" for h in hdr))
for rec in prior:
    cells = []
    for h in hdr:
        s = rec["scores"].get(h)
        cells.append(f"{s['obs_over_median']:9.3f}" if s and s["prorate"] > 0.5 else "        -")
    print(f"  {rec['round']}  " + "  ".join(cells))
print("\nP last round (2026-11-03) detail:")
for k, v in (prior[-1]["scores"].items() if prior else []):
    print(f"  {k:>9}  obs {v['observed']:>6}  over {v['obs_days']}/{v['window_days']}d"
          f"  prorated median {v['median_prorated']:8.1f}  ratio {v['obs_over_median']:.3f}"
          f"  in50 {v['in50']}  in90 {v['in90']}  pit {v['pit_bucket']}")
print("\nwrote", OUT)
