#!/usr/bin/env python3.13
"""Evidence pass for the DRC reported-confirmed numbers forecast, round 2026-11-17.

Reads ONLY the in-repo series and the prior rounds' published CSVs.  Computes every quantity
the round's parameters rest on, and scores all 16 prior rounds.  Writes a JSON beside itself.

Forecasts/diagnoses REPORTED CONFIRMED counts only.  Nothing clinical, laboratory, biological
or operational is read, derived or recorded anywhere here.
"""
import csv, json, math, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
SERIES = REPO / "data/processed/DRC_numerical_data_daily.csv"
CUTOFF = dt.date(2026, 11, 17)
OUT = REPO / "reasoning/code/numbers_evidence_2026-11-17.json"


def load(cutoff=CUTOFF):
    cases, deaths, recov = {}, {}, {}
    with SERIES.open() as fh:
        for r in csv.DictReader(fh):
            if r["nom"] != "DRC":
                continue
            d = dt.date.fromisoformat(r["date"])
            if d > cutoff:
                continue
            if r["national_cumulative_confirmed_cases"].strip():
                cases[d] = int(r["national_cumulative_confirmed_cases"])
            if r["national_cumulative_confirmed_deaths"].strip():
                deaths[d] = int(r["national_cumulative_confirmed_deaths"])
            if r["national_cumulative_recovered_cases"].strip():
                recov[d] = int(r["national_cumulative_recovered_cases"])
    return cases, deaths, recov


def wrate(series, anchor, W):
    """gap-aware mean reported units/day over the W days ending at anchor"""
    his = [d for d in series if d <= anchor]
    los = [d for d in series if d <= anchor - dt.timedelta(days=W)]
    if not his or not los:
        return None
    hi, lo = max(his), max(los)
    span = (hi - lo).days
    return (series[hi] - series[lo]) / span if span > 0 else None


def qp_growth(series, anchor, W, return_phi=False):
    """interval-censored quasi-Poisson fit of log(daily rate) = a + r*t over the last W days"""
    ds = sorted(d for d in series if anchor - dt.timedelta(days=W) <= d <= anchor)
    iv = []
    for a, b in zip(ds, ds[1:]):
        n = (b - a).days
        iv.append((((b - anchor).days - (n - 1) / 2.0), n, series[b] - series[a]))
    if len(iv) < 4 or sum(y for _, _, y in iv) <= 0:
        return (None, None) if return_phi else None
    r = 0.0
    a0 = math.log(max(sum(y for _, _, y in iv) / sum(n for _, n, _ in iv), 1e-6))
    for _ in range(200):
        g = np.zeros(2); H = np.zeros((2, 2))
        for mid, n, y in iv:
            mu = n * math.exp(a0 + r * mid)
            g += np.array([y - mu, mid * (y - mu)])
            H += np.array([[mu, mid * mu], [mid * mu, mid * mid * mu]])
        try:
            step = np.linalg.solve(H, g)
        except np.linalg.LinAlgError:
            return (None, None) if return_phi else None
        a0 += step[0]; r += step[1]
        if max(abs(step)) < 1e-12:
            break
    if abs(r) >= 0.25:
        return (None, None) if return_phi else None
    if return_phi:
        chi = sum((y - n * math.exp(a0 + r * mid)) ** 2 / max(n * math.exp(a0 + r * mid), 1e-9)
                  for mid, n, y in iv)
        phi = chi / max(len(iv) - 2, 1)
        return r, phi
    return r


def main():
    cases, deaths, recov = load()
    anchor = max(max(cases), max(deaths))
    ev = {"anchor_date": anchor.isoformat(), "anchor_cases": cases[anchor],
          "anchor_deaths": deaths[anchor], "anchor_weekday": anchor.strftime("%A"),
          "n_rows_cases": len(cases), "n_rows_deaths": len(deaths),
          "first_date": min(cases).isoformat()}

    # ---- A: trailing-window mean daily rates --------------------------------------------
    Ws = [5, 7, 8, 10, 12, 14, 18, 21, 24, 28, 35, 42, 56, 84]
    ev["A_rate_cases"] = {W: wrate(cases, anchor, W) for W in Ws}
    ev["A_rate_deaths"] = {W: wrate(deaths, anchor, W) for W in Ws}

    # ---- B: weekly grids ------------------------------------------------------------------
    def grid(series, end, n=12):
        out = []
        for i in range(n):
            hi = end - dt.timedelta(days=7 * i)
            lo = hi - dt.timedelta(days=7)
            if hi in series and lo in series:
                out.append({"end": hi.isoformat(), "inc": series[hi] - series[lo]})
            else:
                # gap-aware: use nearest reported on/before each edge, record the true span
                hs = [d for d in series if d <= hi]; ls = [d for d in series if d <= lo]
                if not hs or not ls:
                    break
                h, l = max(hs), max(ls)
                out.append({"end": hi.isoformat(), "inc": series[h] - series[l],
                            "span": (h - l).days, "approx": True})
        return out
    ev["B_sat_cases"] = grid(cases, anchor)
    ev["B_sat_deaths"] = grid(deaths, anchor)
    last_sun = anchor - dt.timedelta(days=(anchor.weekday() - 6) % 7)
    if last_sun > anchor:
        last_sun -= dt.timedelta(days=7)
    ev["last_sunday"] = last_sun.isoformat()
    ev["B_sun_cases"] = grid(cases, last_sun)
    ev["B_sun_deaths"] = grid(deaths, last_sun)

    # ---- C: deaths/cases ratio ------------------------------------------------------------
    ev["C_rho_window"] = {}
    for W in [7, 10, 14, 21, 28, 35, 42, 56, 84]:
        rc, rd = wrate(cases, anchor, W), wrate(deaths, anchor, W)
        ev["C_rho_window"][W] = (rd / rc) if rc and rd is not None else None
    blocks = []
    for i in range(7):
        hi = anchor - dt.timedelta(days=14 * i)
        lo = hi - dt.timedelta(days=14)
        if hi in cases and lo in cases and hi in deaths and lo in deaths:
            dc, dd = cases[hi] - cases[lo], deaths[hi] - deaths[lo]
            dr = (recov[hi] - recov[lo]) if hi in recov and lo in recov else None
            blocks.append({"end": hi.isoformat(), "cases": dc, "deaths": dd, "recov": dr,
                           "rho": dd / dc, "rec_share": (dr / dc) if dr else None,
                           "unresolved_share": (dc - dd - dr) / dc if dr else None})
    ev["C_rho_blocks14"] = blocks
    ev["C_cum_cfr"] = deaths[anchor] / cases[anchor]
    # slope of log(weekly ratio) on the Sunday grid over k weeks
    sc = [g["inc"] for g in ev["B_sun_cases"]]
    sd = [g["inc"] for g in ev["B_sun_deaths"]]
    ev["C_rho_slope"] = {}
    for k in [4, 6, 8, 9, 10]:
        if len(sc) >= k and len(sd) >= k:
            y = np.log([sd[i] / sc[i] for i in range(k)][::-1])   # oldest first
            x = np.arange(k, dtype=float)
            ev["C_rho_slope"][k] = float(np.polyfit(x, y, 1)[0])

    # ---- D: weekday relatives + sampling se -----------------------------------------------
    def weekday(series, days=56):
        ds = sorted(d for d in series if anchor - dt.timedelta(days=days) <= d <= anchor)
        b = {i: [] for i in range(7)}
        for a, bb in zip(ds, ds[1:]):
            if (bb - a).days == 1:
                b[bb.weekday()].append(series[bb] - series[a])
        allv = [x for v in b.values() for x in v]
        g = float(np.mean(allv))
        rel = {i: (float(np.mean(b[i])) / g if b[i] else 1.0) for i in range(7)}
        m = float(np.mean(list(rel.values())))
        rel = {i: v / m for i, v in rel.items()}
        sd_within = float(np.std(allv, ddof=1)) / g
        n_per = float(np.mean([len(b[i]) for i in range(7)]))
        return {"rel": rel, "spread_sd": float(np.std(list(rel.values()), ddof=1)),
                "se_per_cell": sd_within / math.sqrt(n_per), "n_per_cell": n_per}
    ev["D_weekday_cases"] = weekday(cases)
    ev["D_weekday_deaths"] = weekday(deaths)
    # what the 8-day bridging window is worth vs the naive 8/7
    h1 = dt.date(2026, 11, 22)
    bridge_days = [anchor + dt.timedelta(days=i + 1) for i in range((h1 - anchor).days)]
    for nm, w in (("cases", ev["D_weekday_cases"]), ("deaths", ev["D_weekday_deaths"])):
        f = sum(w["rel"][d.weekday()] for d in bridge_days)
        ev[f"D_bridge_factor_{nm}"] = {"raw": f, "naive": len(bridge_days),
                                       "shrunk25": sum(1 + 0.25 * (w["rel"][d.weekday()] - 1)
                                                       for d in bridge_days)}

    # ---- E: growth fits + dispersion ------------------------------------------------------
    ev["E_growth_cases"], ev["E_phi_cases"] = {}, {}
    ev["E_growth_deaths"], ev["E_phi_deaths"] = {}, {}
    for W in [10, 14, 21, 28, 42, 56]:
        r, phi = qp_growth(cases, anchor, W, True)
        ev["E_growth_cases"][W] = r; ev["E_phi_cases"][W] = phi
        r, phi = qp_growth(deaths, anchor, W, True)
        ev["E_growth_deaths"][W] = r; ev["E_phi_deaths"][W] = phi

    # ---- F: NegBin k per day --------------------------------------------------------------
    def kday(series, days):
        ds = sorted(d for d in series if anchor - dt.timedelta(days=days) <= d <= anchor)
        x = [series[b] - series[a] for a, b in zip(ds, ds[1:]) if (b - a).days == 1]
        if len(x) < 6:
            return None
        m, v = float(np.mean(x)), float(np.var(x, ddof=1))
        return (m * m / (v - m)) if v > m else 999.0
    ev["F_k_cases"] = {d: kday(cases, d) for d in [14, 21, 28, 35, 56]}
    ev["F_k_deaths"] = {d: kday(deaths, d) for d in [14, 21, 28, 35, 56]}

    # ---- G: bulk-dump scan ----------------------------------------------------------------
    ds = sorted(cases)
    dumps = []
    for i in range(8, len(ds)):
        if (ds[i] - ds[i - 1]).days != 1:
            continue
        inc = cases[ds[i]] - cases[ds[i - 1]]
        prev = [cases[ds[j]] - cases[ds[j - 1]] for j in range(i - 7, i)
                if (ds[j] - ds[j - 1]).days == 1]
        if len(prev) >= 4 and inc > 3.0 * float(np.mean(prev)) and inc > 60:
            dumps.append({"date": ds[i].isoformat(), "inc": inc, "trailing": float(np.mean(prev))})
    ev["G_dumps"] = dumps
    ev["G_days_since_last_dump"] = (anchor - dt.date.fromisoformat(dumps[-1]["date"])).days if dumps else None

    # ---- H: reporting gaps ----------------------------------------------------------------
    span_days = (anchor - min(cases)).days + 1
    missing = [(min(cases) + dt.timedelta(days=i)).isoformat() for i in range(span_days)
               if (min(cases) + dt.timedelta(days=i)) not in cases
               and (min(cases) + dt.timedelta(days=i)) not in deaths]
    ev["H_span_days"] = span_days
    ev["H_missing_both"] = missing
    ev["H_missing_last30"] = [m for m in missing
                              if dt.date.fromisoformat(m) >= anchor - dt.timedelta(days=30)]
    sundays = [min(cases) + dt.timedelta(days=i) for i in range(span_days)
               if (min(cases) + dt.timedelta(days=i)).weekday() == 6]
    ev["H_sundays_reported"] = [sum(1 for s in sundays if s in cases), len(sundays)]
    ev["H_sundays_reported_last12"] = sum(1 for s in sundays[-12:] if s in cases)
    ev["H_death_only_blanks"] = [d.isoformat() for d in cases if d not in deaths]

    # ---- I: lag-1 autocorrelation ----------------------------------------------------------
    def ac1(series, days):
        ds = sorted(d for d in series if anchor - dt.timedelta(days=days) <= d <= anchor)
        x = [series[b] - series[a] for a, b in zip(ds, ds[1:]) if (b - a).days == 1]
        if len(x) < 10:
            return None
        x = np.array(x, dtype=float)
        return float(np.corrcoef(x[:-1], x[1:])[0, 1])
    ev["I_ac1_cases"] = {d: ac1(cases, d) for d in [28, 56, 84]}
    ev["I_ac1_deaths"] = {d: ac1(deaths, d) for d in [28, 56, 84]}

    # ---- J: "are the last days low?" -------------------------------------------------------
    def lastdays(series, n=5, hist=90):
        ds = sorted(d for d in series if anchor - dt.timedelta(days=hist) <= d <= anchor)
        rel = []
        for i in range(8, len(ds)):
            if (ds[i] - ds[i - 1]).days != 1:
                continue
            inc = series[ds[i]] - series[ds[i - 1]]
            prev = [series[ds[j]] - series[ds[j - 1]] for j in range(i - 7, i)
                    if (ds[j] - ds[j - 1]).days == 1]
            if len(prev) >= 4 and np.mean(prev) > 0:
                rel.append((ds[i].isoformat(), inc / float(np.mean(prev))))
        vals = [v for _, v in rel]
        return {"mean": float(np.mean(vals)), "sd": float(np.std(vals, ddof=1)),
                "last": rel[-n:]}
    ev["J_last_cases"] = lastdays(cases)
    ev["J_last_deaths"] = lastdays(deaths)

    # ---- K: leave-one-day-out jackknife of the growth fits ---------------------------------
    jk = {}
    for W in [10, 14, 21, 28, 42, 56]:
        r_full = qp_growth(cases, anchor, W)
        if r_full is None:
            continue
        ds_w = sorted(d for d in cases if anchor - dt.timedelta(days=W) <= d <= anchor)
        rs = []
        for d in ds_w[1:]:
            sub = {k: v for k, v in cases.items() if k != d}
            r = qp_growth(sub, anchor, W)
            if r is not None:
                rs.append((d.isoformat(), r))
        if not rs:
            continue
        worst = max(rs, key=lambda t: abs(t[1] - r_full))
        jk[W] = {"r_full": r_full, "min": min(r for _, r in rs), "max": max(r for _, r in rs),
                 "sd": float(np.std([r for _, r in rs], ddof=1)),
                 "most_influential": worst[0], "r_without": worst[1]}
    ev["K_jackknife_cases"] = jk

    # ---- L: step-vs-slope test -------------------------------------------------------------
    def step(series, n1=12, n2=14):
        a = wrate(series, anchor, n1)
        b_hi = anchor - dt.timedelta(days=n1)
        his = [d for d in series if d <= b_hi]; los = [d for d in series if d <= b_hi - dt.timedelta(days=n2)]
        hi, lo = max(his), max(los)
        b = (series[hi] - series[lo]) / (hi - lo).days
        tot = a * n1
        z_pois = math.log(a / b) / math.sqrt(1.0 / tot + 1.0 / (b * n2))
        return {"recent_rate": a, "prior_rate": b, "ratio": a / b, "log": math.log(a / b),
                "z_poisson": z_pois}
    ev["L_step_cases"] = step(cases)
    ev["L_step_deaths"] = step(deaths)

    # ---- M: distribution of week-on-week log changes ---------------------------------------
    def wow(gridlist):
        v = [g["inc"] for g in gridlist if g["inc"] > 0]
        lg = [math.log(v[i] / v[i + 1]) for i in range(len(v) - 1)]
        return lg
    # build a long Saturday grid for the full record
    def longgrid(series):
        out, hi = [], anchor
        while True:
            lo = hi - dt.timedelta(days=7)
            if lo not in series or hi not in series:
                hs = [d for d in series if d <= hi]; ls = [d for d in series if d <= lo]
                if not hs or not ls or max(ls) <= min(series):
                    break
                h, l = max(hs), max(ls)
                if (h - l).days <= 0:
                    break
                out.append((h - l).days and (series[h] - series[l]) * 7.0 / (h - l).days)
            else:
                out.append(float(series[hi] - series[lo]))
            hi = lo
            if hi <= min(series) + dt.timedelta(days=7):
                break
        return out
    lgc = longgrid(cases); lgd = longgrid(deaths)
    chg_c = [math.log(lgc[i] / lgc[i + 1]) for i in range(len(lgc) - 1) if lgc[i] > 0 and lgc[i + 1] > 0]
    chg_d = [math.log(lgd[i] / lgd[i + 1]) for i in range(len(lgd) - 1) if lgd[i] > 0 and lgd[i + 1] > 0]
    ev["M_weeks_cases"] = lgc
    ev["M_weeks_deaths"] = lgd
    ev["M_wow_cases"] = {"n": len(chg_c), "sd": float(np.std(chg_c, ddof=1)),
                         "latest": chg_c[0] if chg_c else None,
                         "n_at_least_as_neg": sum(1 for x in chg_c if x <= chg_c[0]) if chg_c else None}
    ev["M_wow_deaths"] = {"n": len(chg_d), "sd": float(np.std(chg_d, ddof=1)),
                          "latest": chg_d[0] if chg_d else None,
                          "n_at_least_as_pos": sum(1 for x in chg_d if x >= chg_d[0]) if chg_d else None}
    # detrended log-sd of weekly ratio (Sunday grid) for RHO_EPS_SD
    ev["M_ratio_logsd"] = {}
    for k in [4, 6, 8, 9]:
        if len(sc) >= k:
            y = np.log([sd[i] / sc[i] for i in range(k)][::-1])
            x = np.arange(k, dtype=float)
            b, a = np.polyfit(x, y, 1)
            ev["M_ratio_logsd"][k] = float(np.std(y - (a + b * x), ddof=1))

    # ---- N: last-row behaviour (Saturdays, and Mondays-as-pull) ----------------------------
    def lastrow_rel(series, weekday_idx):
        ds = sorted(series)
        out = []
        for i in range(8, len(ds)):
            if ds[i].weekday() != weekday_idx or (ds[i] - ds[i - 1]).days != 1:
                continue
            inc = series[ds[i]] - series[ds[i - 1]]
            prev = [series[ds[j]] - series[ds[j - 1]] for j in range(i - 7, i)
                    if (ds[j] - ds[j - 1]).days == 1]
            if len(prev) >= 4 and np.mean(prev) > 0:
                out.append((ds[i].isoformat(), inc / float(np.mean(prev))))
        return {"n": len(out), "mean": float(np.mean([v for _, v in out])),
                "sd": float(np.std([v for _, v in out], ddof=1)), "last6": out[-6:]}
    ev["N_saturday_cases"] = lastrow_rel(cases, 5)
    ev["N_saturday_deaths"] = lastrow_rel(deaths, 5)

    # ---- P: score every prior round ---------------------------------------------------------
    rounds = sorted((REPO / "forecasts/numbers").glob("*_full.csv"))
    scored = []
    for f in rounds:
        rows = list(csv.DictReader(f.open()))
        rows = [r for r in rows if r["country"] == "DRC"]
        if not rows:
            continue
        ad = dt.date.fromisoformat(rows[0]["anchor_date"])
        rec = {"round": rows[0]["forecast_date"], "anchor_date": ad.isoformat()}
        for metric, ser in (("cases", cases), ("deaths", deaths)):
            prev_end = ad
            for h in ["+1", "+2", "+3", "+4"]:
                row = next((r for r in rows if r["metric"] == metric and r["type"] == "new"
                            and r["horizon"] == h), None)
                if row is None:
                    continue
                hd = dt.date.fromisoformat(row["horizon_date"])
                # observed increment over this window, pro-rated if only partly observed
                obs_hi = max([d for d in ser if d <= hd], default=None)
                obs_lo = max([d for d in ser if d <= prev_end], default=None)
                if obs_hi and obs_lo and obs_hi > obs_lo:
                    full = (hd - prev_end).days
                    got = (obs_hi - obs_lo).days
                    obs = ser[obs_hi] - ser[obs_lo]
                    med = float(row["median"]) * got / full
                    lo50, hi50 = float(row["lo50"]) * got / full, float(row["hi50"]) * got / full
                    lo90, hi90 = float(row["lo90"]) * got / full, float(row["hi90"]) * got / full
                    rec[f"{metric}{h}"] = {"obs": obs, "obs_days": got, "window_days": full,
                                           "median_prorated": med, "ratio": obs / med if med else None,
                                           "in50": bool(lo50 <= obs <= hi50),
                                           "in90": bool(lo90 <= obs <= hi90),
                                           "complete": got == full}
                prev_end = hd
        scored.append(rec)
    ev["P_rounds"] = scored
    # pooled calibration over COMPLETE windows only
    for metric in ("cases", "deaths"):
        lg, c50, c90, n = [], 0, 0, 0
        for rec in scored:
            for h in ["+1", "+2", "+3", "+4"]:
                k = f"{metric}{h}"
                if k in rec and rec[k]["complete"] and rec[k]["ratio"]:
                    lg.append(math.log(rec[k]["ratio"])); c50 += rec[k]["in50"]; c90 += rec[k]["in90"]; n += 1
        ev[f"P_pooled_{metric}"] = {"n": n, "mean_log": float(np.mean(lg)),
                                    "sd_log": float(np.std(lg, ddof=1)),
                                    "cov50": c50 / n, "cov90": c90 / n}

    OUT.write_text(json.dumps(ev, indent=1, default=str))
    # ---- console summary -------------------------------------------------------------------
    print(f"anchor {anchor} ({anchor.strftime('%A')})  cases {cases[anchor]}  deaths {deaths[anchor]}")
    print("\nA  trailing mean cases/day:",
          "  ".join(f"W{W}={ev['A_rate_cases'][W]:.2f}" for W in Ws if ev['A_rate_cases'][W]))
    print("A  trailing mean deaths/day:",
          "  ".join(f"W{W}={ev['A_rate_deaths'][W]:.2f}" for W in Ws if ev['A_rate_deaths'][W]))
    print("\nB  Saturday-grid weekly cases:", [g["inc"] for g in ev["B_sat_cases"]])
    print("B  Saturday-grid weekly deaths:", [g["inc"] for g in ev["B_sat_deaths"]])
    print("B  Sunday-grid weekly cases:", [g["inc"] for g in ev["B_sun_cases"]])
    print("B  Sunday-grid weekly deaths:", [g["inc"] for g in ev["B_sun_deaths"]])
    print("\nC  rho by window:", {k: round(v, 4) for k, v in ev["C_rho_window"].items() if v})
    print("C  rho 14-day blocks:", [(b["end"], round(b["rho"], 4)) for b in ev["C_rho_blocks14"]])
    print("C  cum CFR:", round(ev["C_cum_cfr"], 4), " rho slope:",
          {k: round(v, 4) for k, v in ev["C_rho_slope"].items()})
    print("\nE  growth cases r/day:", {k: (round(v, 5) if v else None) for k, v in ev["E_growth_cases"].items()})
    print("E  growth deaths r/day:", {k: (round(v, 5) if v else None) for k, v in ev["E_growth_deaths"].items()})
    print("E  phi cases:", {k: (round(v, 2) if v else None) for k, v in ev["E_phi_cases"].items()})
    print("\nF  k/day cases:", {k: (round(v, 1) if v else None) for k, v in ev["F_k_cases"].items()})
    print("F  k/day deaths:", {k: (round(v, 1) if v else None) for k, v in ev["F_k_deaths"].items()})
    print("\nK  jackknife:", json.dumps({k: {kk: (round(vv, 5) if isinstance(vv, float) else vv)
                                             for kk, vv in v.items()} for k, v in jk.items()}, indent=1))
    print("\nL  step cases:", {k: round(v, 4) for k, v in ev["L_step_cases"].items()})
    print("L  step deaths:", {k: round(v, 4) for k, v in ev["L_step_deaths"].items()})
    print("\nM  wow cases:", ev["M_wow_cases"], "\nM  wow deaths:", ev["M_wow_deaths"])
    print("M  ratio detrended logsd:", {k: round(v, 4) for k, v in ev["M_ratio_logsd"].items()})
    print("\nD  weekday cases spread_sd %.4f se %.4f" % (ev["D_weekday_cases"]["spread_sd"],
                                                         ev["D_weekday_cases"]["se_per_cell"]))
    print("D  weekday deaths spread_sd %.4f se %.4f" % (ev["D_weekday_deaths"]["spread_sd"],
                                                        ev["D_weekday_deaths"]["se_per_cell"]))
    print("D  bridge factor cases:", {k: round(v, 4) for k, v in ev["D_bridge_factor_cases"].items()})
    print("\nH  missing both (last 30):", ev["H_missing_last30"], " sundays:", ev["H_sundays_reported"],
          "last12:", ev["H_sundays_reported_last12"], " death-only blanks:", ev["H_death_only_blanks"])
    print("G  dumps:", ev["G_dumps"], " days since:", ev["G_days_since_last_dump"])
    print("I  ac1 cases:", {k: round(v, 3) for k, v in ev["I_ac1_cases"].items() if v})
    print("J  last cases:", [(d, round(v, 3)) for d, v in ev["J_last_cases"]["last"]],
          "mean %.3f sd %.3f" % (ev["J_last_cases"]["mean"], ev["J_last_cases"]["sd"]))
    print("J  last deaths:", [(d, round(v, 3)) for d, v in ev["J_last_deaths"]["last"]])
    print("N  Saturdays cases:", ev["N_saturday_cases"]["mean"], ev["N_saturday_cases"]["sd"],
          [(d, round(v, 3)) for d, v in ev["N_saturday_cases"]["last6"]])
    print("\nP  scored rounds (obs/median, complete windows marked *):")
    for rec in scored:
        line = [rec["round"]]
        for metric in ("cases", "deaths"):
            for h in ["+1", "+2", "+3", "+4"]:
                k = f"{metric}{h}"
                if k in rec and rec[k]["ratio"]:
                    line.append(f"{rec[k]['ratio']:.3f}" + ("*" if rec[k]["complete"] else "p"))
                else:
                    line.append("  -   ")
        print("  " + "  ".join(line))
    print("P  pooled cases:", ev["P_pooled_cases"])
    print("P  pooled deaths:", ev["P_pooled_deaths"])
    print("\nwrote", OUT)


if __name__ == "__main__":
    main()
