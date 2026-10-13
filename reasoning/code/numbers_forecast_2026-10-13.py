#!/usr/bin/env python3
"""GENERATOR for forecasts/numbers/2026-10-13_full.csv.

Every value in the shipped CSV is a quantile of the Monte Carlo joint predictive
distribution produced here.  No forecast value is typed by hand anywhere.

Usage:  python3 numbers_forecast_2026-10-13.py [--out <path>]
"""
from __future__ import annotations
import argparse, csv, datetime, importlib.util, json, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("nm", os.path.join(HERE, "numbers_model_2026-10-13.py"))
nm = importlib.util.module_from_spec(spec); spec.loader.exec_module(nm)

ROOT = nm.ROOT
FORECAST_DATE = datetime.date(2026, 10, 13)   # pipeline runtime contract
CUTOFF        = datetime.date(2026, 10, 13)   # information cutoff (shared issue time)
COUNTRY       = "DRC"

HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
          "lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "forecasts/numbers/2026-10-13_full.csv"))
    a = ap.parse_args()

    P = dict(nm.PARAMS)
    obs = nm.load_series(CUTOFF)
    anchor_date, A_C, A_D, hz = nm.frame(obs, FORECAST_DATE)
    est = nm.estimate(obs, anchor_date, P)
    assert est["anchor_cases"] == A_C and est["anchor_deaths"] == A_D

    sim = nm.simulate(est, anchor_date, hz, P)

    # ---- quantiles -----------------------------------------------------------
    rows = []
    qarr = {("cases", "new"): sim["new_c"], ("deaths", "new"): sim["new_d"],
            ("cases", "cumulative"): sim["cum_c"], ("deaths", "cumulative"): sim["cum_d"]}
    anchor_of = {"cases": A_C, "deaths": A_D}

    quant = {}
    for (metric, typ), arr in qarr.items():
        q = np.percentile(arr, nm.QPCT, axis=0)          # (19, 4)
        q = np.rint(q).astype(np.int64)
        # enforce ascending within each horizon (ties from rounding are fine)
        q = np.maximum.accumulate(q, axis=0)
        quant[(metric, typ)] = q

    # ---- hard structural identities -------------------------------------------
    for metric in ("cases", "deaths"):
        A = anchor_of[metric]
        cum = quant[(metric, "cumulative")]
        new = quant[(metric, "new")]
        # (1) +1 cumulative = anchor + +1 new at EVERY quantile
        cum[:, 0] = A + new[:, 0]
        # (2) cumulative >= anchor, and non-decreasing across horizons, at every quantile
        cum = np.maximum(cum, A)
        cum = np.maximum.accumulate(cum, axis=1)
        # (3) ascending across quantiles again after the above
        cum = np.maximum.accumulate(cum, axis=0)
        # (2) may have been broken by (3) only upward; re-assert +1 identity then re-check
        cum[:, 0] = A + new[:, 0]
        cum = np.maximum.accumulate(cum, axis=1)
        quant[(metric, "cumulative")] = cum
        quant[(metric, "new")] = np.maximum(new, 0)

    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            q = quant[(metric, typ)]
            for i, hd in enumerate(hz):
                rows.append([FORECAST_DATE.isoformat(), anchor_date.isoformat(),
                             (hd - anchor_date).days, COUNTRY, metric, typ,
                             f"+{i+1}", hd.isoformat()] + [int(v) for v in q[:, i]])

    order = {("cases", "new"): 0, ("cases", "cumulative"): 1,
             ("deaths", "new"): 2, ("deaths", "cumulative"): 3}
    rows.sort(key=lambda r: (order[(r[4], r[5])], r[6]))

    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", newline="") as f:
        f.write(HEADER + "\n")
        w = csv.writer(f)
        for r in rows:
            w.writerow(r)
    print(f"wrote {a.out}  ({len(rows)} data rows)")

    # ---- params + trace dump ---------------------------------------------------
    T = (hz[-1] - anchor_date).days
    mu, s = [], 0.0
    for k in range(1, T + 1):
        s += P["DAMP"] ** ((k - 1) / 7.0)
        mu.append(est["L0"] * math.exp(est["r0"] * s))
    lag = int(P["DEATH_LAG_DAYS"])
    mu_d = [est["L0"]] * lag + mu[:T - lag]
    bnd = [(x - anchor_date).days for x in hz]
    det, prev = [], 0
    for b in bnd:
        det.append(dict(days=b - prev,
                        new_cases=sum(mu[prev:b]),
                        new_deaths=est["rho"] * sum(mu_d[prev:b])))
        prev = b

    meta = dict(
        forecast_date=FORECAST_DATE.isoformat(), cutoff=CUTOFF.isoformat(),
        anchor_date=anchor_date.isoformat(), anchor_cases=A_C, anchor_deaths=A_D,
        horizons=[h.isoformat() for h in hz],
        days_from_anchor=[(h - anchor_date).days for h in hz],
        L0=est["L0"], r0=est["r0"], r_fit=est["r_fit"],
        weekly_factor_fit=math.exp(est["r_fit"] * 7), weekly_factor_r0=math.exp(est["r0"] * 7),
        rho=est["rho"], rho_raw=est["rho_raw"],
        qp_fits={str(k): dict(r=v[0], se=v[1], weekly=math.exp(v[0] * 7)) for k, v in est["fits"].items()},
        levels={str(k): dict(raw=v[0], recentred=v[1]) for k, v in est["levels"].items()},
        ratios={str(k): v for k, v in est["ratios"].items()},
        deterministic_central_path=det,
        params={k: (v if not isinstance(v, dict) else {str(a_): b_ for a_, b_ in v.items()})
                for k, v in P.items()},
    )
    pj = os.path.join(HERE, "numbers_params_2026-10-13.json")
    with open(pj, "w") as f:
        json.dump(meta, f, indent=2)
    print(f"wrote {pj}")

    # ---- console trace ---------------------------------------------------------
    print()
    print(f"anchor {anchor_date}  cases {A_C}  deaths {A_D}   CFR {A_D/A_C:.4f}")
    print(f"L0={est['L0']:.4f} cases/day   r_fit={est['r_fit']:+.6f}/d (x{math.exp(est['r_fit']*7):.4f}/wk)"
          f"   r0={est['r0']:+.6f}/d (x{math.exp(est['r0']*7):.4f}/wk)   rho={est['rho']:.4f}")
    print()
    print(f"{'h':>3} {'date':>12} {'days':>5} | {'det new C':>10} {'med new C':>10} | "
          f"{'det new D':>10} {'med new D':>10} | {'med cum C':>10} {'med cum D':>10}")
    for i, hd in enumerate(hz):
        print(f" +{i+1} {str(hd):>12} {det[i]['days']:>5} | {det[i]['new_cases']:>10.1f} "
              f"{quant[('cases','new')][9, i]:>10d} | {det[i]['new_deaths']:>10.1f} "
              f"{quant[('deaths','new')][9, i]:>10d} | {quant[('cases','cumulative')][9, i]:>10d} "
              f"{quant[('deaths','cumulative')][9, i]:>10d}")
    print()
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            q = quant[(metric, typ)]
            for i in range(4):
                lo90, med, hi90 = q[0, i], q[9, i], q[18, i]
                sd = (math.log(max(hi90, 1)) - math.log(max(lo90, 1))) / (2 * 1.6449)
                print(f"  {metric:>6} {typ:>10} +{i+1}: 90% [{lo90:>6}, {hi90:>6}] med {med:>6}"
                      f"   implied log-sd {sd:.3f}")


if __name__ == "__main__":
    main()
