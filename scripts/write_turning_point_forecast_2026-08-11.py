#!/usr/bin/env python3
"""
Emit forecasts/turning_points/2026-08-11_full.csv and run every coherence self-check.

Probabilities are the forecaster's judgement, informed by:
  scripts/turning_point_analysis_2026-08-11.py     (growth rates, Rt, GGM, change points)
  scripts/turning_point_confounders_2026-08-11.py  (confounders + forward regime simulation)
Rationale: reasoning/2026-08-11_turning-point-forecast-full.md
"""
import csv
import os
import datetime as dt

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
OUT = f"{REPO}/forecasts/turning_points/2026-08-11_full.csv"

FORECAST_DATE = dt.date(2026, 8, 11)
ANCHOR = {"DRC": dt.date(2026, 8, 8), "Uganda": dt.date(2026, 7, 28)}
HORIZON_DATES = [dt.date(2026, 8, 16), dt.date(2026, 8, 23),
                 dt.date(2026, 8, 30), dt.date(2026, 9, 6)]

# probability[(country, metric)] = list over +1..+4 of
#     (continued_trend, plateau, peak_decline, reacceleration)
P = {
    # DRC: the curve turned over around 2026-07-24 (change point p=0.0009) and is in
    # the first week of decline. continued_trend = that gently-eroding high shoulder
    # persists; peak_decline = a clear peak with SUSTAINED decline, endpoint >=20% below now.
    ("DRC", "cases"): [
        (0.44, 0.18, 0.24, 0.14),
        (0.39, 0.14, 0.34, 0.13),
        (0.36, 0.12, 0.40, 0.12),
        (0.34, 0.11, 0.44, 0.11),
    ],
    # DRC deaths: same turn, one week shallower; 1,465 unresolved confirmations at a
    # 69.8% resolved-CFR plus documented death-backfill keep reacceleration higher.
    ("DRC", "deaths"): [
        (0.49, 0.16, 0.18, 0.17),
        (0.42, 0.14, 0.28, 0.16),
        (0.38, 0.13, 0.34, 0.15),
        (0.35, 0.12, 0.39, 0.14),
    ],
    # Uganda: quiescent chain, 51 d since the last case at forecast_date, past the
    # 42-d WHO mark. The salient change is reacceleration, not plateau/peak.
    ("Uganda", "cases"): [
        (0.89, 0.04, 0.01, 0.06),
        (0.87, 0.05, 0.02, 0.06),
        (0.86, 0.05, 0.02, 0.07),
        (0.84, 0.06, 0.02, 0.08),
    ],
    ("Uganda", "deaths"): [
        (0.96, 0.02, 0.01, 0.01),
        (0.94, 0.02, 0.01, 0.03),
        (0.93, 0.03, 0.01, 0.03),
        (0.91, 0.03, 0.01, 0.05),
    ],
}

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "event", "horizon", "horizon_date", "probability"]

rows = []
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        block = P[(country, metric)]
        for event in ("continued_trend", "any_substantial_change",
                      "plateau", "peak_decline", "reacceleration"):
            for k, (hd, (ct, pl, pd_, ra)) in enumerate(zip(HORIZON_DATES, block), start=1):
                val = {"continued_trend": ct,
                       "any_substantial_change": pl + pd_ + ra,
                       "plateau": pl,
                       "peak_decline": pd_,
                       "reacceleration": ra}[event]
                rows.append({
                    "forecast_date": FORECAST_DATE.isoformat(),
                    "anchor_date": ANCHOR[country].isoformat(),
                    "days_from_anchor": (hd - ANCHOR[country]).days,
                    "country": country,
                    "metric": metric,
                    "event": event,
                    "horizon": f"+{k}",
                    "horizon_date": hd.isoformat(),
                    "probability": f"{round(val + 1e-12, 2):.2f}",
                })

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=HEADER)
    w.writeheader()
    w.writerows(rows)

# ------------------------------------------------------------- self-checks
print("SELF-CHECK", OUT)
ok = True


def check(cond, msg):
    global ok
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    ok = ok and cond


lut = {(r["country"], r["metric"], r["event"], r["horizon"]): float(r["probability"]) for r in rows}

for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for k in range(1, 5):
            h = f"+{k}"
            ct = lut[(country, metric, "continued_trend", h)]
            an = lut[(country, metric, "any_substantial_change", h)]
            pl = lut[(country, metric, "plateau", h)]
            pdn = lut[(country, metric, "peak_decline", h)]
            ra = lut[(country, metric, "reacceleration", h)]
            check(abs(ct + an - 1.0) <= 0.01, f"{country}/{metric}/{h}: continued+any = {ct+an:.2f}")
            check(abs(an - (pl + pdn + ra)) <= 0.01,
                  f"{country}/{metric}/{h}: any = plateau+peak+reaccel ({an:.2f} vs {pl+pdn+ra:.2f})")

check(all(0.0 <= float(r["probability"]) <= 1.0 for r in rows), "all probabilities in [0,1]")
check(all(0.0 < float(r["probability"]) < 1.0 for r in rows),
      "all probabilities strictly interior (no 0.00 / 1.00)")

for country in ("DRC", "Uganda"):
    for k in range(1, 5):
        h = f"+{k}"
        c = lut[(country, "cases", "any_substantial_change", h)]
        d = lut[(country, "deaths", "any_substantial_change", h)]
        check(d <= c + 1e-9, f"{country}/{h}: deaths any ({d:.2f}) <= cases any ({c:.2f})")

for country in ("DRC", "Uganda"):
    check(sum(1 for r in rows if r["country"] == country) == 40, f"{country}: 40 rows")
check(len(rows) == 80, "80 rows total")

with open(OUT) as fh:
    hdr = fh.readline().strip()
check(hdr == ",".join(HEADER), f"header = {hdr}")

# days_from_anchor sanity
for country in ("DRC", "Uganda"):
    got = sorted({int(r["days_from_anchor"]) for r in rows if r["country"] == country})
    exp = sorted({(hd - ANCHOR[country]).days for hd in HORIZON_DATES})
    check(got == exp, f"{country}: days_from_anchor {got}")

# horizon dates are consecutive Sundays on/after forecast_date
check(all(hd.weekday() == 6 for hd in HORIZON_DATES), "all horizon dates are Sundays")
check(HORIZON_DATES[0] >= FORECAST_DATE, "+1 horizon on/after forecast_date")

print("\nOVERALL:", "PASS" if ok else "FAIL")
