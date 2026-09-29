#!/usr/bin/env python3
"""
Backtest of the reactive extrapolator on the in-repo DRC series: it supplies the empirical
predictive log-error spread that calibrates the interval widths in all_forecast_2026-09-29.py.

Predictor: 7-day total at origin T, extrapolated geometrically at ghat(T)**alpha, where ghat is
the equal-weight log-mean of four reactive estimators (7d/7d ratio and log-linear fits of the
rolling-7 total over 10/14/21 days) -- the same ensemble the forecast uses for the current regime.
Windows overlap, so n over-states the independent sample size; the sd is the quantity used.
"""
import csv, datetime as dt, math, statistics, json, os

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
rows = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))))
C, D = {}, {}
for r in rows:
    d = dt.date.fromisoformat(r["date"])
    for k, M in (("national_cumulative_confirmed_cases", C), ("national_cumulative_confirmed_deaths", D)):
        v = r[k].strip()
        if v: M[d] = int(v)
def interp(M):
    ds = sorted(M); out = {}
    for i in range(len(ds) - 1):
        a, b = ds[i], ds[i + 1]; gap = (b - a).days
        for k in range(gap): out[a + dt.timedelta(days=k)] = M[a] + (M[b] - M[a]) * k / gap
    out[ds[-1]] = M[ds[-1]]; return out
Ci, Di = interp(C), interp(D)

def r7(S, d): return S[d] - S[d - dt.timedelta(days=7)]
def ghat(S, end):
    e = []
    for w in (10, 14, 21):
        xs, ys = [], []
        for k in range(w + 1):
            d = end - dt.timedelta(days=k); v = r7(S, d)
            if v > 0: xs.append(-k); ys.append(math.log(v))
        n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
        e.append(7 * sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs))
    e.append(math.log(r7(S, end) / r7(S, end - dt.timedelta(days=7))))
    return math.exp(sum(e) / len(e))

last = max(Ci)
res = {}
for label, start in (("whole outbreak", min(Ci) + dt.timedelta(days=36)),
                     ("mature phase (origins >= 2026-08-05)", dt.date(2026, 8, 5)),
                     ("post-peak (origins >= 2026-08-23)", dt.date(2026, 8, 23))):
    for alpha in (1.0, 0.85, 0.7):
        for metric, S in (("cases", Ci), ("deaths", Di)):
            for k in (1, 2, 3, 4):
                errs, T = [], start
                while T + dt.timedelta(days=7 * k) <= last:
                    pred = r7(S, T) * ghat(S, T) ** (alpha * k)
                    act = r7(S, T + dt.timedelta(days=7 * k))
                    if pred > 0 and act > 0: errs.append(math.log(act / pred))
                    T += dt.timedelta(days=1)
                if len(errs) > 3:
                    res[f"{label}|alpha={alpha}|{metric}|+{k}w"] = {
                        "n": len(errs), "bias_mean_log_err": round(statistics.mean(errs), 4),
                        "sd_log_err": round(statistics.stdev(errs), 4)}
json.dump(res, open(os.path.join(ROOT, "reasoning/code/_backtest_2026-09-29.json"), "w"), indent=1)
for k, v in res.items():
    if "mature" in k or "post-peak" in k:
        print(f"{k:58s} n={v['n']:3d} bias={v['bias_mean_log_err']:+.3f} sd={v['sd_log_err']:.3f}")
