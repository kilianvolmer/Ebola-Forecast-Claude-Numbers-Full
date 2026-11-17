#!/usr/bin/env python3.13
"""Round-specific diagnostics for the 2026-11-17 numbers forecast.

Q1  revision / backfill audit against every prior round's implied anchor
Q2  the deaths/cases ratio: trend or oscillation?  (regression + moving-block bootstrap)
Q3  how unusual is a FLAT case week after a -10% week, and a +11% death week?
Q4  two-week-ahead persistence: what does a flat week predict for the next one?
Q5  the 8-day bridging window, measured against the four most recent observed 8-day spans
Q6  outcome balance (cases / deaths / recoveries) over 14-day blocks
Q7  right-truncation: does the newest reported row get revised up?  (it cannot be seen
    directly, so this checks the next-round implied anchors instead)

Reported confirmed counts only; nothing clinical, laboratory or operational.
"""
import csv, json, math, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
import importlib.util as _ilu
_spec = _ilu.spec_from_file_location("ev1117", REPO / "reasoning/code/numbers_evidence_2026-11-17.py")
_ev = _ilu.module_from_spec(_spec); _spec.loader.exec_module(_ev)
load, wrate = _ev.load, _ev.wrate

OUT = REPO / "reasoning/code/numbers_diag2_2026-11-17.json"
ANCHOR = dt.date(2026, 11, 14)


def main():
    cases, deaths, recov = load()
    anchor = ANCHOR
    res = {}

    # ---- Q1: revision / backfill audit -------------------------------------------------
    audit = []
    for f in sorted((REPO / "forecasts/numbers").glob("*_full.csv")):
        rows = [r for r in csv.DictReader(f.open()) if r["country"] == "DRC"]
        if not rows:
            continue
        ad = dt.date.fromisoformat(rows[0]["anchor_date"])
        rec = {"round": rows[0]["forecast_date"], "anchor_date": ad.isoformat()}
        for metric, ser in (("cases", cases), ("deaths", deaths)):
            c1 = next(r for r in rows if r["metric"] == metric and r["type"] == "cumulative"
                      and r["horizon"] == "+1")
            n1 = next(r for r in rows if r["metric"] == metric and r["type"] == "new"
                      and r["horizon"] == "+1")
            implied = int(c1["median"]) - int(n1["median"])
            rec[metric] = {"implied_anchor": implied, "series_now": ser.get(ad),
                           "match": ser.get(ad) == implied}
        audit.append(rec)
    res["Q1_audit"] = audit
    res["Q1_n_mismatch"] = sum(1 for a in audit if not (a["cases"]["match"] and a["deaths"]["match"]))
    res["Q1_mismatches"] = [a for a in audit if not (a["cases"]["match"] and a["deaths"]["match"])]
    res["Q1_still_blank_2026_11_02"] = (dt.date(2026, 11, 2) not in cases
                                        and dt.date(2026, 11, 2) not in deaths)

    # ---- Q2: deaths/cases ratio, trend or oscillation? ----------------------------------
    # Saturday-grid weekly pairs, newest first
    wk = []
    hi = anchor
    while True:
        lo = hi - dt.timedelta(days=7)
        if hi in cases and lo in cases and hi in deaths and lo in deaths:
            wk.append({"end": hi.isoformat(), "c": cases[hi] - cases[lo],
                       "d": deaths[hi] - deaths[lo]})
        hi = lo
        if hi < min(cases) + dt.timedelta(days=7):
            break
    wk = [w for w in wk if w["c"] > 0]
    res["Q2_weeks"] = wk
    y = np.log([w["d"] / w["c"] for w in wk][::-1])       # oldest first
    x = np.arange(len(y), dtype=float)
    res["Q2_slopes"] = {}
    for k in [4, 6, 8, 10, 12, len(y)]:
        if k <= len(y):
            yy, xx = y[-k:], np.arange(k, dtype=float)
            b, a = np.polyfit(xx, yy, 1)
            resid = yy - (a + b * xx)
            sd = float(np.std(resid, ddof=2)) if k > 2 else float("nan")
            se = sd / math.sqrt(float(np.sum((xx - xx.mean()) ** 2))) if k > 2 else float("nan")
            res["Q2_slopes"][k] = {"slope_per_week": float(b), "se": se,
                                   "t": float(b / se) if se else None, "resid_sd": sd}
    # moving-block bootstrap on the weekly ratios: how often does a 4-week mean this high
    # arise from a series with NO trend?
    rat = np.array([w["d"] / w["c"] for w in wk])          # newest first
    last4 = float(np.mean(rat[:4])); allm = float(np.mean(rat))
    rng = np.random.default_rng(17)
    boots = []
    for _ in range(20000):
        idx = rng.integers(0, len(rat) - 1, size=2)
        samp = np.concatenate([rat[i:i + 2] for i in idx])[:4]
        boots.append(samp.mean())
    boots = np.array(boots)
    res["Q2_last4_mean"] = last4
    res["Q2_all_mean"] = allm
    res["Q2_boot_p_ge_last4"] = float((boots >= last4).mean())
    res["Q2_rho_last28_vs_prior28"] = {
        "last28": float((deaths[anchor] - deaths[anchor - dt.timedelta(days=28)])
                        / (cases[anchor] - cases[anchor - dt.timedelta(days=28)])),
        "prior28": float((deaths[anchor - dt.timedelta(days=28)] - deaths[anchor - dt.timedelta(days=56)])
                         / (cases[anchor - dt.timedelta(days=28)] - cases[anchor - dt.timedelta(days=56)])),
    }

    # ---- Q3: how unusual are this week's case and death changes? -------------------------
    c = np.array([w["c"] for w in wk], dtype=float)
    d = np.array([w["d"] for w in wk], dtype=float)
    lc = np.log(c[:-1] / c[1:])          # newest first
    ld = np.log(d[:-1] / d[1:])
    res["Q3_cases"] = {"latest_log": float(lc[0]), "n": len(lc), "sd": float(np.std(lc, ddof=1)),
                       "z": float(lc[0] / np.std(lc, ddof=1)),
                       "n_more_extreme": int((np.abs(lc) >= abs(lc[0])).sum())}
    res["Q3_deaths"] = {"latest_log": float(ld[0]), "n": len(ld), "sd": float(np.std(ld, ddof=1)),
                        "z": float(ld[0] / np.std(ld, ddof=1)),
                        "n_more_extreme": int((np.abs(ld) >= abs(ld[0])).sum())}

    # ---- Q4: persistence of weekly log changes (does a move carry?) ----------------------
    res["Q4_ac1_weekly_logchange_cases"] = float(np.corrcoef(lc[:-1], lc[1:])[0, 1]) if len(lc) > 3 else None
    res["Q4_ac1_weekly_logchange_deaths"] = float(np.corrcoef(ld[:-1], ld[1:])[0, 1]) if len(ld) > 3 else None
    # regression of next week's log level change on this week's
    res["Q4_beta_cases"] = float(np.polyfit(lc[1:], lc[:-1], 1)[0]) if len(lc) > 3 else None
    res["Q4_beta_deaths"] = float(np.polyfit(ld[1:], ld[:-1], 1)[0]) if len(ld) > 3 else None

    # ---- Q5: the 8-day bridging window --------------------------------------------------
    eights = []
    for i in range(6):
        hi = anchor - dt.timedelta(days=7 * i)
        lo = hi - dt.timedelta(days=8)
        if hi in cases and lo in cases and hi in deaths and lo in deaths:
            eights.append({"end": hi.isoformat(), "cases8": cases[hi] - cases[lo],
                           "deaths8": deaths[hi] - deaths[lo]})
    res["Q5_observed_8day_spans"] = eights
    res["Q5_bridge_days"] = [(anchor + dt.timedelta(days=i + 1)).isoformat() for i in range(8)]
    res["Q5_n_sundays_in_bridge"] = sum(1 for i in range(8)
                                        if (anchor + dt.timedelta(days=i + 1)).weekday() == 6)

    # ---- Q6: outcome balance ------------------------------------------------------------
    bal = []
    for i in range(5):
        hi = anchor - dt.timedelta(days=14 * i)
        lo = hi - dt.timedelta(days=14)
        if all(x in cases and x in deaths and x in recov for x in (hi, lo)):
            dc = cases[hi] - cases[lo]; dd = deaths[hi] - deaths[lo]; dr = recov[hi] - recov[lo]
            bal.append({"block_end": hi.isoformat(), "cases": dc, "deaths": dd, "recovered": dr,
                        "death_share": dd / dc, "recov_share": dr / dc,
                        "unresolved_growth_share": (dc - dd - dr) / dc})
    res["Q6_balance"] = bal

    # ---- Q7: is the newest row low?  (last-row relative by weekday of the pull) ----------
    ds = sorted(cases)
    rels = []
    for i in range(8, len(ds)):
        if (ds[i] - ds[i - 1]).days != 1:
            continue
        prev = [cases[ds[j]] - cases[ds[j - 1]] for j in range(i - 7, i)
                if (ds[j] - ds[j - 1]).days == 1]
        if len(prev) >= 4 and np.mean(prev) > 0:
            rels.append((ds[i], (cases[ds[i]] - cases[ds[i - 1]]) / float(np.mean(prev))))
    sat = [v for dd_, v in rels if dd_.weekday() == 5]
    res["Q7_saturday_rel"] = {"n": len(sat), "mean": float(np.mean(sat)),
                              "sd": float(np.std(sat, ddof=1)),
                              "latest": next(v for dd_, v in rels if dd_ == anchor)}

    OUT.write_text(json.dumps(res, indent=1, default=str))
    print("Q1 prior-round anchor audit: %d of %d rounds mismatch" % (res["Q1_n_mismatch"], len(audit)))
    for m in res["Q1_mismatches"]:
        print("   ", m)
    print("Q1 2026-11-02 still blank for both metrics:", res["Q1_still_blank_2026_11_02"])
    print("\nQ2 weekly (Saturday-grid) cases/deaths/ratio, newest first:")
    for w in wk[:10]:
        print("    %s  c=%4d  d=%4d  rho=%.4f" % (w["end"], w["c"], w["d"], w["d"] / w["c"]))
    print("Q2 log-ratio slope per week by window:")
    for k, v in res["Q2_slopes"].items():
        print("    k=%-3s slope=%+.5f  se=%.5f  t=%+.2f  resid_sd=%.4f"
              % (k, v["slope_per_week"], v["se"], v["t"], v["resid_sd"]))
    print("Q2 last-4-week mean rho %.4f vs whole-record mean %.4f; bootstrap P(>= last4) = %.3f"
          % (last4, allm, res["Q2_boot_p_ge_last4"]))
    print("Q2 rho last 28d vs prior 28d:", {k: round(v, 4) for k, v in res["Q2_rho_last28_vs_prior28"].items()})
    print("\nQ3 cases week-on-week:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in res["Q3_cases"].items()})
    print("Q3 deaths week-on-week:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in res["Q3_deaths"].items()})
    print("\nQ4 ac1 of weekly log changes: cases %.3f deaths %.3f; beta cases %.3f deaths %.3f"
          % (res["Q4_ac1_weekly_logchange_cases"], res["Q4_ac1_weekly_logchange_deaths"],
             res["Q4_beta_cases"], res["Q4_beta_deaths"]))
    print("\nQ5 observed 8-day spans ending on recent Saturdays:", eights)
    print("Q5 bridge window days:", res["Q5_bridge_days"][0], "..", res["Q5_bridge_days"][-1],
          " Sundays in it:", res["Q5_n_sundays_in_bridge"])
    print("\nQ6 outcome balance:")
    for b in bal:
        print("    %s  c=%4d d=%4d r=%4d  death_share=%.3f recov_share=%.3f unresolved=%.3f"
              % (b["block_end"], b["cases"], b["deaths"], b["recovered"],
                 b["death_share"], b["recov_share"], b["unresolved_growth_share"]))
    print("\nQ7 Saturday last-row relative: n=%d mean=%.3f sd=%.3f latest=%.3f"
          % (res["Q7_saturday_rel"]["n"], res["Q7_saturday_rel"]["mean"],
             res["Q7_saturday_rel"]["sd"], res["Q7_saturday_rel"]["latest"]))
    print("\nwrote", OUT)


if __name__ == "__main__":
    main()
