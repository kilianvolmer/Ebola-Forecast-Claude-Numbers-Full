#!/usr/bin/env python3
"""
Backtest: how much of the reactive growth estimate should be carried forward?

For every origin o in [2026-08-15, anchor-7] we forecast the weekly total in
week +k as  L(o) * ghat(o)**(alpha*k)  and record ln(actual/forecast).
alpha = 0 is pure level persistence; alpha = 1 fully extrapolates the measured
rate.  Pooled RMSE over k=1..4 picks alpha; the residual bias at the chosen
alpha is the decay the series actually has and is carried into the forecast.

Stdlib only.  All counts from data/processed/DRC_numerical_data_daily.csv.
"""
import csv, json, math, os
from datetime import date as D, timedelta as TD

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = os.path.dirname(os.path.abspath(__file__))
EV = json.load(open(os.path.join(CODE, "_evidence_2026-10-13.json")))
OUT = os.path.join(CODE, "_backtest_2026-10-13.json")

ANCHOR = D.fromisoformat(EV["anchor_date"])
DOW = EV["dow"]

rows = []
with open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")) as f:
    for r in csv.DictReader(f):
        def g(k):
            v = r.get(k, "")
            return int(v) if v not in ("", None) else None
        rows.append((D.fromisoformat(r["date"]), g("national_cumulative_confirmed_cases"),
                     g("national_cumulative_confirmed_deaths")))
rows.sort()
obs = {"cases": {d: c for d, c, _ in rows if c is not None},
       "deaths": {d: x for d, _, x in rows if x is not None}}
obs = {m: {d: v for d, v in s.items() if d <= ANCHOR} for m, s in obs.items()}


def cum_at(m, d):
    s = obs[m]
    if d in s:
        return float(s[d])
    days = sorted(s)
    if d < days[0] or d > days[-1]:
        return None
    lo = max(x for x in days if x < d)
    hi = min(x for x in days if x > d)
    tot = s[hi] - s[lo]
    span = [lo + TD(days=k + 1) for k in range((hi - lo).days)]
    w = [DOW[m][x.weekday()] for x in span]
    tw = sum(w)
    acc = float(s[lo])
    for x, wi in zip(span, w):
        acc += tot * wi / tw
        if x == d:
            return acc
    return None


def block(m, d0, d1):
    a, b = cum_at(m, d0), cum_at(m, d1)
    return None if None in (a, b) else b - a


def level7(m, d):
    return block(m, d - TD(days=7), d)


def ghat(m, o):
    """reactive ensemble: 7d/7d ratio + OLS log-linear slope of rolling-7 over 10/14/21 d"""
    est = []
    a, b = level7(m, o), level7(m, o - TD(days=7))
    if a and b and b > 0:
        est.append(a / b)
    for win in (10, 14, 21):
        pts = []
        for k in range(win):
            d = o - TD(days=k)
            L = level7(m, d)
            if L and L > 0:
                pts.append((-k, math.log(L)))
        if len(pts) >= 5:
            n = len(pts)
            mx = sum(p[0] for p in pts) / n
            my = sum(p[1] for p in pts) / n
            sxy = sum((p[0] - mx) * (p[1] - my) for p in pts)
            sxx = sum((p[0] - mx) ** 2 for p in pts)
            if sxx > 0:
                est.append(math.exp(7 * sxy / sxx))
    if not est:
        return 1.0
    return math.exp(sum(math.log(e) for e in est) / len(est))


ORIGIN_START = D(2026, 8, 15)
ALPHAS = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0]
res = {}
for m in ("cases", "deaths"):
    recs = []
    o = ORIGIN_START
    while o <= ANCHOR - TD(days=7):
        L = level7(m, o)
        g = ghat(m, o)
        if L and L > 0:
            for k in (1, 2, 3, 4):
                end = o + TD(days=7 * k)
                if end > ANCHOR:
                    continue
                act = block(m, end - TD(days=7), end)
                if act and act > 0:
                    recs.append(dict(origin=o.isoformat(), k=k, L=L, g=g, actual=act))
        o += TD(days=1)
    per_alpha = {}
    for a in ALPHAS:
        errs = [math.log(r["actual"] / (r["L"] * r["g"] ** (a * r["k"]))) for r in recs]
        per_alpha[str(a)] = dict(n=len(errs),
                                 rmse=round(math.sqrt(sum(e * e for e in errs) / len(errs)), 4),
                                 bias=round(sum(errs) / len(errs), 4))
        for k in (1, 2, 3, 4):
            ek = [math.log(r["actual"] / (r["L"] * r["g"] ** (a * r["k"])))
                  for r in recs if r["k"] == k]
            mu = sum(ek) / len(ek)
            sd = math.sqrt(sum((e - mu) ** 2 for e in ek) / max(len(ek) - 1, 1))
            per_alpha[str(a)][f"k{k}"] = dict(n=len(ek), bias=round(mu, 4),
                                              sd=round(sd, 4),
                                              rmse=round(math.sqrt(sum(e * e for e in ek) / len(ek)), 4))
    best = min(ALPHAS, key=lambda a: per_alpha[str(a)]["rmse"])
    res[m] = dict(n_records=len(recs), origin_start=ORIGIN_START.isoformat(),
                  origin_end=(ANCHOR - TD(days=7)).isoformat(),
                  per_alpha=per_alpha, best_alpha=best,
                  ghat_at_anchor=round(ghat(m, ANCHOR), 4),
                  level7_at_anchor=round(level7(m, ANCHOR), 1))

json.dump(res, open(OUT, "w"), indent=1)
for m in res:
    print(f"\n=== {m} ===  n={res[m]['n_records']}  ghat(anchor)={res[m]['ghat_at_anchor']}  "
          f"L7(anchor)={res[m]['level7_at_anchor']}")
    print("alpha  pooled_rmse  bias   k1bias(sd)      k2bias(sd)      k3bias(sd)      k4bias(sd)")
    for a in ALPHAS:
        p = res[m]["per_alpha"][str(a)]
        print(f"{a:4.1f}   {p['rmse']:.4f}    {p['bias']:+.4f} " +
              "  ".join(f"{p[f'k{k}']['bias']:+.4f}({p[f'k{k}']['sd']:.3f})" for k in (1, 2, 3, 4)))
    print("best alpha:", res[m]["best_alpha"])
print("\nwrote", OUT)
