#!/usr/bin/env python3
"""Backtest for the 2026-10-20 round: how much of the measured growth rate should be
carried forward, and what residual bias remains at the winning retention.

For every origin date O from 2026-08-15 to anchor-7, build the reactive growth estimate
ghat(O) from a 4-estimator ensemble that uses only data up to O, then predict the
DOW-adjusted weekly total ending O+7k as  L(O) * ghat^(alpha*k)  and record
log(actual/predicted).  alpha is swept 0..1.

Two origin sets are reported:
  ALL     : every origin from 2026-08-15 (what the previous rounds used)
  POST    : origins from 2026-09-20 only -- the flat/rebound phase the forecast window
            actually resembles.  The previous two rounds under-predicted precisely
            because the ALL-origin bias was dominated by the steep late-August/September
            decline and was then applied forward into a flat phase.
"""
import csv, json, math, datetime as dt
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ANCHOR = dt.date(2026, 10, 18)
OUT = REPO / "reasoning/code/_backtest_2026-10-20.json"

rows = list(csv.DictReader(open(REPO / "data/processed/DRC_numerical_data_daily.csv")))
C, D, dates = {}, {}, []
for r in rows:
    d = dt.date.fromisoformat(r["date"]); dates.append(d)
    C[d] = int(r["national_cumulative_confirmed_cases"]) if r["national_cumulative_confirmed_cases"].strip() else None
    D[d] = int(r["national_cumulative_confirmed_deaths"]) if r["national_cumulative_confirmed_deaths"].strip() else None
dates.sort()

DOW_C = [0.9395, 0.9483, 1.0818, 0.9821, 1.0338, 1.0958, 0.9187]   # Mon..Sun, from evidence script
DOW_D = [0.9956, 0.9414, 0.9826, 0.9410, 1.0398, 1.0374, 1.0622]

def cum_on(series, d):
    o = [x for x in dates if series[x] is not None]
    if d in series and series[d] is not None: return float(series[d])
    before = [x for x in o if x < d]; after = [x for x in o if x > d]
    if not before: return float(series[o[0]])
    if not after: return None
    a, b = before[-1], after[0]
    return series[a] + (d - a).days / (b - a).days * (series[b] - series[a])

def wk(series, end, days=7):
    """DOW-corrected weekly-equivalent total over the `days` ending `end` (inclusive)."""
    prof = DOW_C if series is C else DOW_D
    lo = end - dt.timedelta(days=days)
    tot = cum_on(series, end) - cum_on(series, lo)
    if tot is None: return None
    s = sum(prof[(lo + dt.timedelta(days=i)).weekday()] for i in range(1, days + 1))
    return tot * 7.0 / s

def ghat(series, origin):
    """Reactive 4-estimator ensemble using only data up to `origin`."""
    e = []
    a, b = wk(series, origin), wk(series, origin - dt.timedelta(days=7))
    if a and b and b > 0: e.append(a / b)
    for w in (10, 14, 21):           # OLS on log of DOW-adjusted rolling-7 over last w days
        xs, ys = [], []
        for i in range(w):
            d = origin - dt.timedelta(days=i)
            v = wk(series, d)
            if v and v > 0: xs.append(-i); ys.append(math.log(v))
        if len(xs) >= 5:
            n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
            den = sum((x-mx)**2 for x in xs)
            if den > 0:
                sl = sum((xs[i]-mx)*(ys[i]-my) for i in range(n))/den
                e.append(math.exp(7*sl))
    if not e: return None
    return math.exp(sum(math.log(x) for x in e)/len(e))

res = {}
for name, series in (("cases", C), ("deaths", D)):
    recs = []
    o = dt.date(2026, 8, 15)
    while o <= ANCHOR - dt.timedelta(days=7):
        g = ghat(series, o); L = wk(series, o)
        if g and L and L > 0:
            for k in (1, 2, 3, 4):
                tgt = o + dt.timedelta(days=7*k)
                if tgt <= ANCHOR:
                    act = wk(series, tgt)
                    if act and act > 0:
                        recs.append({"origin": str(o), "k": k, "g": g, "L": L, "act": act})
        o += dt.timedelta(days=1)
    res[name] = recs

sweep = {}
for name, recs in res.items():
    for tag, lo in (("ALL", dt.date(2026, 8, 15)), ("POST", dt.date(2026, 9, 20))):
        sub = [r for r in recs if dt.date.fromisoformat(r["origin"]) >= lo]
        row = {}
        for a10 in range(0, 11):
            alpha = a10 / 10.0
            errs = [math.log(r["act"] / (r["L"] * r["g"] ** (alpha * r["k"]))) for r in sub]
            row[f"{alpha:.1f}"] = round(math.sqrt(sum(x*x for x in errs)/len(errs)), 4) if errs else None
        # per-horizon bias at alpha = 0 (pure level persistence)
        bias = {}
        for k in (1, 2, 3, 4):
            s = [r for r in sub if r["k"] == k]
            if s:
                errs = [math.log(r["act"]/r["L"]) for r in s]
                m = sum(errs)/len(errs)
                sd = math.sqrt(sum((x-m)**2 for x in errs)/max(len(errs)-1, 1))
                bias[k] = {"bias": round(m, 4), "sd": round(sd, 4), "n": len(s),
                           "implied_weekly": round(math.exp(m/k), 4),
                           "first_origin": min(r["origin"] for r in s),
                           "last_origin": max(r["origin"] for r in s)}
        sweep[f"{name}_{tag}"] = {"rmse_by_alpha": row, "alpha0_bias": bias, "n_records": len(sub)}

OUT.write_text(json.dumps(sweep, indent=2))

for key, v in sweep.items():
    print(f"\n=== {key}  (n={v['n_records']}) ===")
    print("  alpha:", "  ".join(f"{a}:{x}" for a, x in v["rmse_by_alpha"].items()))
    best = min(v["rmse_by_alpha"].items(), key=lambda kv: kv[1])
    print("  best alpha:", best)
    for k, b in v["alpha0_bias"].items():
        print(f"   +{k}w bias {b['bias']:+.4f} (sd {b['sd']:.3f}, n {b['n']}, "
              f"implied {b['implied_weekly']}/wk, origins {b['first_origin']}..{b['last_origin']})")
print("\nwrote", OUT)
