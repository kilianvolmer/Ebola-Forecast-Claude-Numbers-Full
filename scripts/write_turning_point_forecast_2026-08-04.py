#!/usr/bin/env python3
"""Emit forecasts/turning_points/2026-08-04_full.csv and run the coherence
self-checks.  Probabilities come from the assessment documented in
reasoning/2026-08-04_turning-point-forecast-full.md, which is built on
scripts/turning_point_analysis_2026-08-04.py and
scripts/turning_point_confounders_2026-08-04.py.
"""
import csv
import datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
OUT_DIR = ROOT / "forecasts/turning_points"
FORECAST_DATE = "2026-08-04"

ANCHOR = {"DRC": "2026-08-02", "Uganda": "2026-07-28"}
HORIZONS = [("+1", "2026-08-09"), ("+2", "2026-08-16"),
            ("+3", "2026-08-23"), ("+4", "2026-08-30")]

# country -> metric -> horizon -> (plateau, peak_decline, reacceleration)
P = {
    "DRC": {
        "cases": {
            "+1": (0.35, 0.12, 0.15),
            "+2": (0.33, 0.19, 0.15),
            "+3": (0.29, 0.26, 0.15),
            "+4": (0.25, 0.32, 0.14),
        },
        "deaths": {
            "+1": (0.27, 0.09, 0.18),
            "+2": (0.29, 0.16, 0.17),
            "+3": (0.28, 0.23, 0.16),
            "+4": (0.25, 0.29, 0.15),
        },
    },
    "Uganda": {
        "cases": {
            "+1": (0.04, 0.01, 0.05),
            "+2": (0.05, 0.02, 0.06),
            "+3": (0.06, 0.02, 0.07),
            "+4": (0.06, 0.03, 0.08),
        },
        "deaths": {
            "+1": (0.02, 0.01, 0.02),
            "+2": (0.03, 0.01, 0.03),
            "+3": (0.03, 0.01, 0.04),
            "+4": (0.04, 0.01, 0.05),
        },
    },
}

EVENT_ORDER = ["continued_trend", "any_substantial_change",
               "plateau", "peak_decline", "reacceleration"]
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country",
          "metric", "event", "horizon", "horizon_date", "probability"]

D = dt.date.fromisoformat


def build():
    rows = []
    for country in ("DRC", "Uganda"):
        a = ANCHOR[country]
        for metric in ("cases", "deaths"):
            vals = {}
            for h, _ in HORIZONS:
                pl, pk, re_ = P[country][metric][h]
                anyc = round(pl + pk + re_, 10)
                vals[h] = {
                    "continued_trend": round(1.0 - anyc, 10),
                    "any_substantial_change": anyc,
                    "plateau": pl, "peak_decline": pk, "reacceleration": re_,
                }
            for ev in EVENT_ORDER:
                for h, hd in HORIZONS:
                    rows.append([FORECAST_DATE, a, (D(hd) - D(a)).days, country,
                                 metric, ev, h, hd, "%.2f" % vals[h][ev]])
    return rows


def selfcheck(rows):
    ok = True
    tab = {}
    for r in rows:
        tab[(r[3], r[4], r[6], r[5])] = float(r[8])
    for country in ("DRC", "Uganda"):
        n = sum(1 for r in rows if r[3] == country)
        print("  rows for %-7s = %d  %s" % (country, n, "PASS" if n == 40 else "FAIL"))
        ok &= n == 40
        for metric in ("cases", "deaths"):
            for h, _ in HORIZONS:
                ct = tab[(country, metric, h, "continued_trend")]
                ac = tab[(country, metric, h, "any_substantial_change")]
                pl = tab[(country, metric, h, "plateau")]
                pk = tab[(country, metric, h, "peak_decline")]
                re_ = tab[(country, metric, h, "reacceleration")]
                c1 = abs(ct + ac - 1.0) <= 0.01
                c2 = abs(ac - (pl + pk + re_)) <= 0.01
                c3 = all(0.0 <= v <= 1.0 for v in (ct, ac, pl, pk, re_))
                c4 = all(0.0 < v < 1.0 for v in (ct, ac, pl, pk, re_))
                if not (c1 and c2 and c3 and c4):
                    print("    FAIL %s %s %s: ct=%.2f any=%.2f pl=%.2f pk=%.2f re=%.2f"
                          % (country, metric, h, ct, ac, pl, pk, re_))
                    ok = False
        for h, _ in HORIZONS:
            cd = tab[(country, "deaths", h, "any_substantial_change")]
            cc = tab[(country, "cases", h, "any_substantial_change")]
            if cd > cc + 1e-9:
                print("    FAIL lag constraint %s %s: deaths %.2f > cases %.2f" % (country, h, cd, cc))
                ok = False
    print("  identity / range / interiority / lag-ordering: %s" % ("PASS" if ok else "FAIL"))
    return ok


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / ("%s_full.csv" % FORECAST_DATE)
    v = 1
    while path.exists():
        v += 1
        path = OUT_DIR / ("%s_full_v%d.csv" % (FORECAST_DATE, v))
    rows = build()
    print("self-check:")
    if not selfcheck(rows):
        raise SystemExit("self-check FAILED; nothing written")
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(HEADER)
        w.writerows(rows)
    print("wrote %s (%d data rows)" % (path, len(rows)))
    print("\nsummary (any_substantial_change):")
    for country in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            s = "  %-7s %-6s " % (country, metric)
            for h, hd in HORIZONS:
                pl, pk, re_ = P[country][metric][h]
                s += "%s(%s)=%.2f  " % (h, hd, pl + pk + re_)
            print(s)


if __name__ == "__main__":
    main()
