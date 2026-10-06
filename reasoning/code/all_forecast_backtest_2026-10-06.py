#!/usr/bin/env python3
"""
Backtest that calibrates (a) how much of a measured growth rate should be
retained when extrapolating this series and (b) the predictive log-sd by
horizon, for the 2026-10-06 complete forecast set.

Reads the in-repo national series only.  Writes _backtest_2026-10-06.json.
"""
import csv, json, math, datetime, os, statistics

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_backtest_2026-10-06.json")
D, TD = datetime.date, datetime.timedelta
ANCHOR = D(2026, 10, 2)

cases, deaths = {}, {}
for r in csv.DictReader(open(SRC)):
    d = D.fromisoformat(r["date"])
    if d > ANCHOR:
        continue
    if r["national_cumulative_confirmed_cases"].strip():
        cases[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"].strip():
        deaths[d] = int(r["national_cumulative_confirmed_deaths"])

def densify(s):
    ks = sorted(s); out = {}
    for i in range(len(ks) - 1):
        a, b = ks[i], ks[i + 1]; n = (b - a).days
        for j in range(n):
            out[a + TD(days=j)] = s[a] + (s[b] - s[a]) * j / n
    out[ks[-1]] = float(s[ks[-1]]); return out

Cd, Dd = densify(cases), densify(deaths)

def win(dn, end, days=7):
    a = end - TD(days=days)
    if a not in dn or end not in dn: return None
    return dn[end] - dn[a]

def ols(dn, end, nd):
    xs, ys = [], []
    for j in range(nd):
        d = end - TD(days=j); v = win(dn, d)
        if v is None or v <= 0: return None
        xs.append(-j); ys.append(math.log(v))
    n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
    sxx = sum((x-mx)**2 for x in xs); sxy = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    return math.exp(7.0*sxy/sxx)

def ghat(dn, end):
    vals = []
    r = win(dn, end); rp = win(dn, end - TD(days=7))
    if r and rp: vals.append(r/rp)
    for n in (10, 14, 21):
        v = ols(dn, end, n)
        if v: vals.append(v)
    if not vals: return None
    return math.exp(sum(math.log(v) for v in vals)/len(vals))

# ---------------------------------------------------------------- backtest
ALPHAS = [0.0, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0]
LEVELS = {"trail7": 7, "trail14": 14}
res = {}
for mname, dn in (("cases", Cd), ("deaths", Dd)):
    for lname, ld in LEVELS.items():
        for a in ALPHAS:
            errs = {k: [] for k in (1, 2, 3, 4)}
            o = D(2026, 7, 25)
            while o <= ANCHOR - TD(days=7):
                g = ghat(dn, o)
                L = win(dn, o, ld)
                if g and L and L > 0:
                    L = L * 7.0/ld
                    gs = math.exp(a*math.log(g))
                    for k in (1, 2, 3, 4):
                        act = win(dn, o + TD(days=7*k))
                        if act and act > 0:
                            errs[k].append(math.log(act/(L*gs**k)))
                o += TD(days=1)
            key = f"{mname}|{lname}|a={a}"
            res[key] = {str(k): {"n": len(v),
                                 "bias": round(statistics.mean(v), 4) if v else None,
                                 "sd": round(statistics.pstdev(v), 4) if len(v) > 1 else None,
                                 "rmse": round(math.sqrt(sum(x*x for x in v)/len(v)), 4) if v else None}
                        for k, v in errs.items()}

# best alpha per metric/horizon by RMSE, on the trail7 level
best = {}
for mname in ("cases", "deaths"):
    for lname in LEVELS:
        row = {}
        for k in (1, 2, 3, 4):
            cand = [(res[f"{mname}|{lname}|a={a}"][str(k)]["rmse"], a) for a in ALPHAS]
            cand = [c for c in cand if c[0] is not None]
            row[k] = min(cand)
        best[f"{mname}|{lname}"] = {str(k): {"rmse": v[0], "alpha": v[1]} for k, v in row.items()}

# pooled RMSE over horizons 1..4 per alpha (trail7)
pooled = {}
for mname in ("cases", "deaths"):
    for lname in LEVELS:
        pooled[f"{mname}|{lname}"] = {}
        for a in ALPHAS:
            tot, n = 0.0, 0
            for k in (1, 2, 3, 4):
                e = res[f"{mname}|{lname}|a={a}"][str(k)]
                if e["rmse"]:
                    tot += e["rmse"]**2 * e["n"]; n += e["n"]
            pooled[f"{mname}|{lname}"][a] = round(math.sqrt(tot/n), 4)

json.dump({"res": res, "best": best, "pooled_rmse": pooled}, open(OUT, "w"), indent=1)

for k in sorted(pooled):
    print(k, pooled[k])
print()
for mname in ("cases", "deaths"):
    for a in (0.0, 0.3, 0.4, 0.6, 1.0):
        r = res[f"{mname}|trail7|a={a}"]
        print(f"{mname:6s} trail7 a={a}: " +
              "  ".join(f"+{k}w sd={r[str(k)]['sd']} bias={r[str(k)]['bias']}" for k in (1, 2, 3, 4)))
print()
print(json.dumps(best, indent=1))
print("wrote", OUT)
