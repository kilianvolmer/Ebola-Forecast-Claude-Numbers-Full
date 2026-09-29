#!/usr/bin/env python3
"""
Backtest of the 2026-09-29 numbers-forecast machinery.

Replays the EXACT simulate() from numbers_forecast_2026-09-29.py at historical
anchors, using only the series truncated to each anchor, and scores the
resulting predictive distributions against what was subsequently reported.

Reports, per horizon (+1..+4) and metric:
  * n scored
  * median bias           mean log(actual / predicted_median)
  * empirical coverage of the nominal central 50% and 90% intervals
  * PIT quantile of each actual (to see whether the spread is right)

Purpose: decide whether GROWTH_LOG_SD_INIT / GROWTH_INNOV_SD_WEEKLY and the
central trend are calibrated, before shipping the CSV.

Writes reasoning/code/_backtest_2026-09-29.json
"""

import datetime as dt
import importlib.util
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
MOD_PATH = os.path.join(HERE, "numbers_forecast_2026-09-29.py")

spec = importlib.util.spec_from_file_location("nf", MOD_PATH)
nf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nf)

N_PATHS_BT = 30_000
FIRST_FCST_DATE = dt.date(2026, 6, 30)   # needs >=28d of history for the fits
LAST_FCST_DATE = dt.date(2026, 9, 22)


def exact(pairs, day):
    for d, v in pairs:
        if d == day:
            return v
    return None


def main():
    cases_all, deaths_all = nf.load_series()
    last_obs = max(cases_all[-1][0], deaths_all[-1][0])

    fdates = []
    d = FIRST_FCST_DATE
    while d <= LAST_FCST_DATE:
        if d.weekday() == 1:  # Tuesday, matching the live cadence
            fdates.append(d)
        d += dt.timedelta(days=1)

    qnames, qprobs = nf.quantile_names()
    iq50lo, iq50hi = qnames.index("lo50"), qnames.index("hi50")
    iq90lo, iq90hi = qnames.index("lo90"), qnames.index("hi90")
    imed = qnames.index("median")

    records = []
    for fd in fdates:
        cases = [(x, v) for x, v in cases_all if x <= fd]
        deaths = [(x, v) for x, v in deaths_all if x <= fd]
        if not cases or not deaths:
            continue
        anchor = max(cases[-1][0], deaths[-1][0])
        if (fd - anchor).days > 6:
            continue
        h = fd + dt.timedelta(days=1)
        while h.weekday() != 6:
            h += dt.timedelta(days=1)
        hdates = [h + dt.timedelta(days=7 * i) for i in range(4)]
        if hdates[0] > last_obs:
            continue
        try:
            nc, cc, nd, cd, info = nf.simulate(
                cases, deaths, anchor, hdates, n_paths=N_PATHS_BT,
                seed=hash((fd.toordinal(), 7)) % (2 ** 31),
            )
        except RuntimeError as e:
            print("skip", fd, e)
            continue

        a_c = nf.onbefore(cases, anchor)[1]
        a_d = nf.onbefore(deaths, anchor)[1]

        for hi, hd in enumerate(hdates):
            if hd > last_obs:
                continue
            act_c_cum = exact(cases_all, hd)
            act_d_cum = exact(deaths_all, hd)
            if act_c_cum is None or act_d_cum is None:
                continue
            prev_c = a_c if hi == 0 else exact(cases_all, hdates[hi - 1])
            prev_d = a_d if hi == 0 else exact(deaths_all, hdates[hi - 1])
            if prev_c is None or prev_d is None:
                continue
            act_c_new = act_c_cum - prev_c
            act_d_new = act_d_cum - prev_d

            for metric, arr, act in (
                ("cases", nc[:, hi], act_c_new),
                ("deaths", nd[:, hi], act_d_new),
            ):
                qv = np.percentile(arr, qprobs, method="linear")
                pit = float((arr <= act).mean())
                med = max(qv[imed], 1e-9)
                records.append(
                    dict(
                        forecast_date=str(fd),
                        anchor=str(anchor),
                        horizon=hi + 1,
                        horizon_date=str(hd),
                        metric=metric,
                        actual=int(act),
                        median=float(med),
                        log_ratio=math.log(max(act, 0.5) / med),
                        in50=bool(qv[iq50lo] <= act <= qv[iq50hi]),
                        in90=bool(qv[iq90lo] <= act <= qv[iq90hi]),
                        pit=pit,
                        days_from_anchor=(hd - anchor).days,
                    )
                )

    print("scored %d (forecast_date x horizon x metric) points over %d rounds"
          % (len(records), len(set(r["forecast_date"] for r in records))))
    print()
    print("%-7s %-3s  %-4s  %8s  %8s  %8s  %8s"
          % ("metric", "h", "n", "medbias", "MAPE", "cov50", "cov90"))
    summary = {}
    for metric in ("cases", "deaths"):
        for hh in (1, 2, 3, 4):
            sel = [r for r in records if r["metric"] == metric and r["horizon"] == hh]
            if not sel:
                continue
            lr = [r["log_ratio"] for r in sel]
            bias = sum(lr) / len(lr)
            mape = sum(abs(r["actual"] - r["median"]) / max(r["actual"], 1) for r in sel) / len(sel)
            c50 = sum(1 for r in sel if r["in50"]) / len(sel)
            c90 = sum(1 for r in sel if r["in90"]) / len(sel)
            print("%-7s +%d   %4d  %+8.3f  %7.1f%%  %7.0f%%  %7.0f%%"
                  % (metric, hh, len(sel), bias, 100 * mape, 100 * c50, 100 * c90))
            summary["%s_+%d" % (metric, hh)] = dict(
                n=len(sel), median_bias_log=bias, mape=mape, cov50=c50, cov90=c90
            )

    print()
    print("Overall (all horizons pooled):")
    for metric in ("cases", "deaths"):
        sel = [r for r in records if r["metric"] == metric]
        lr = [r["log_ratio"] for r in sel]
        bias = sum(lr) / len(lr)
        sd = math.sqrt(sum((x - bias) ** 2 for x in lr) / max(len(lr) - 1, 1))
        c50 = sum(1 for r in sel if r["in50"]) / len(sel)
        c90 = sum(1 for r in sel if r["in90"]) / len(sel)
        print("  %-7s n=%d  bias=%+.3f (x%.3f)  sd(log)=%.3f  cov50=%.0f%%  cov90=%.0f%%"
              % (metric, len(sel), bias, math.exp(bias), sd, 100 * c50, 100 * c90))
        summary["overall_" + metric] = dict(
            n=len(sel), bias_log=bias, bias_factor=math.exp(bias),
            sd_log=sd, cov50=c50, cov90=c90,
        )

    print()
    print("PIT histogram (10 bins, want ~uniform):")
    for metric in ("cases", "deaths"):
        sel = [r["pit"] for r in records if r["metric"] == metric]
        bins = [0] * 10
        for p in sel:
            bins[min(int(p * 10), 9)] += 1
        print("  %-7s %s" % (metric, bins))

    print()
    print("Most recent rounds, cases, detail:")
    for r in records:
        if r["metric"] == "cases" and r["forecast_date"] >= "2026-09-01":
            print("   fd=%s h=+%d (%s) actual=%4d median=%6.1f  logratio=%+0.3f in50=%s in90=%s"
                  % (r["forecast_date"], r["horizon"], r["horizon_date"],
                     r["actual"], r["median"], r["log_ratio"], r["in50"], r["in90"]))

    out = os.path.join(HERE, "numbers_backtest_2026-09-29.json")
    with open(out, "w") as fh:
        json.dump({"summary": summary, "records": records}, fh, indent=2)
    print("\nwrote", out)


if __name__ == "__main__":
    main()
