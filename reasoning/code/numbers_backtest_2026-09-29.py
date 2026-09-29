#!/usr/bin/env python3
"""
Pseudo-out-of-sample backtest for the 2026-09-29 DRC numbers forecast.

Purpose: calibrate, from the in-repo national series alone, two things the
forecast model needs and that cannot be read off a single in-sample fit:

  (1) SHRINKAGE s -- how much of a recently estimated exponential growth rate
      r should actually be projected forward. Predicted weekly total at
      horizon h is  sum_k mu*exp(s*r*k)  over the days of that week.
  (2) DISPERSION  -- the realised log-error sd by horizon, which sets how wide
      the predictive intervals have to be.

Only source: data/processed/DRC_numerical_data_daily.csv (in-repo).
Population-level reported-count time series only; no clinical/biological
content of any kind.
"""
import csv
import math
from datetime import date, timedelta

SER = "/home/user/Ebola-Forecast-Claude-Numbers-Full/data/processed/DRC_numerical_data_daily.csv"
DUMP = date(2026, 7, 22)   # single bulk-reclassification step in the record


def d(s):
    y, m, dd = s.split("-")
    return date(int(y), int(m), int(dd))


def load():
    cases, deaths = {}, {}
    for r in csv.DictReader(open(SER)):
        t = d(r["date"])
        if r["national_cumulative_confirmed_cases"].strip():
            cases[t] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip():
            deaths[t] = int(r["national_cumulative_confirmed_deaths"])
    return cases, deaths


def qp_fit(series, anchor, W, dump=DUMP):
    """Interval-censored quasi-Poisson log-linear fit of daily increments over
    the W days ending at `anchor`. Returns (mu at the anchor day, r per day,
    n observations). Gaps in the ledger are handled by spreading a multi-day
    increment over its own days; the dump step is dropped."""
    ts = sorted(series)
    obs = []
    prev = None
    for t in ts:
        if t > anchor:
            break
        if prev is not None and t > anchor - timedelta(days=W):
            span = (t - prev).days
            if span > 0 and not (prev < dump <= t):
                offs = [(prev - anchor).days + j for j in range(1, span + 1)]
                obs.append((offs, series[t] - series[prev]))
        prev = t
    if len(obs) < 4:
        return None
    a = math.log(max(1e-6, sum(o[1] for o in obs) / sum(len(o[0]) for o in obs)))
    r = 0.0
    for _ in range(200):
        g = [0.0, 0.0]
        H = [[0.0, 0.0], [0.0, 0.0]]
        for offs, y in obs:
            mu = sum(math.exp(a + r * k) for k in offs)
            da = mu
            dr = sum(k * math.exp(a + r * k) for k in offs)
            g[0] += y * da / mu - da
            g[1] += y * dr / mu - dr
            H[0][0] += -da
            H[0][1] += -dr
            H[1][0] += -dr
            H[1][1] += -sum(k * k * math.exp(a + r * k) for k in offs)
        det = H[0][0] * H[1][1] - H[0][1] * H[1][0]
        if abs(det) < 1e-14:
            break
        da_ = -(H[1][1] * g[0] - H[0][1] * g[1]) / det
        dr_ = -(-H[1][0] * g[0] + H[0][0] * g[1]) / det
        a += da_
        r += dr_
        if abs(da_) < 1e-11 and abs(dr_) < 1e-11:
            break
    return math.exp(a), r, len(obs)


def wk(series, t1):
    t0 = t1 - timedelta(days=7)
    if t1 in series and t0 in series:
        return series[t1] - series[t0]
    return None


def stats(e):
    m = sum(e) / len(e)
    sd = math.sqrt(sum((x - m) ** 2 for x in e) / (len(e) - 1)) if len(e) > 1 else float("nan")
    rmse = math.sqrt(sum(x * x for x in e) / len(e))
    return m, sd, rmse


def main():
    cases, deaths = load()
    # Saturday anchor grid: every Saturday with >=2 weeks of history before it
    # and at least one scored horizon after it.
    sats = []
    t = date(2026, 6, 20)
    while t <= date(2026, 9, 26):
        sats.append(t)
        t += timedelta(days=7)

    for label, series in (("CASES", cases), ("DEATHS", deaths)):
        print("=" * 84)
        print(f"{label}: log error  ln(pred/obs)  of shrunk exponential-trend extrapolation")
        print("=" * 84)
        best = None
        for W in (14, 21, 28, 42):
            for s in (0.0, 0.25, 0.5, 0.75, 1.0):
                errs = {1: [], 2: [], 3: [], 4: []}
                for A in sats:
                    f = qp_fit(series, A, W)
                    if not f:
                        continue
                    mu, r, _ = f
                    for h in (1, 2, 3, 4):
                        o = wk(series, A + timedelta(days=7 * h))
                        if o is None or o <= 0:
                            continue
                        pred = sum(mu * math.exp(s * r * k)
                                   for k in range(7 * (h - 1) + 1, 7 * h + 1))
                        errs[h].append(math.log(pred / o))
                out = []
                pooled = []
                for h in (1, 2, 3, 4):
                    e = errs[h]
                    pooled += e
                    if len(e) >= 3:
                        m, sd, rm = stats(e)
                        out.append(f"h{h} n{len(e):2d} b{m:+.3f} sd{sd:.3f} rm{rm:.3f}")
                if pooled:
                    pm, psd, prm = stats(pooled)
                    if best is None or prm < best[0]:
                        best = (prm, W, s)
                print(f" W={W:2d} s={s:.2f}  " + " | ".join(out) + f"   || pooled rmse {prm:.3f}")
            print()
        print(f"  -> lowest pooled rmse: W={best[1]} s={best[2]:.2f} (rmse {best[0]:.3f})\n")

    # ---- horizon-1 only, restricted to the declining phase (Aug 15 onward) --
    print("=" * 84)
    print("DECLINE-PHASE ONLY (anchors 2026-08-15 .. 2026-09-19): h=1 log errors")
    print("=" * 84)
    sub = [A for A in sats if date(2026, 8, 15) <= A <= date(2026, 9, 19)]
    for label, series in (("CASES", cases), ("DEATHS", deaths)):
        for W in (14, 21, 28, 42):
            for s in (0.0, 0.5, 1.0):
                e = []
                for A in sub:
                    f = qp_fit(series, A, W)
                    if not f:
                        continue
                    mu, r, _ = f
                    o = wk(series, A + timedelta(days=7))
                    if o is None or o <= 0:
                        continue
                    pred = sum(mu * math.exp(s * r * k) for k in range(1, 8))
                    e.append(math.log(pred / o))
                if len(e) >= 3:
                    m, sd, rm = stats(e)
                    print(f" {label:6s} W={W:2d} s={s:.2f}  n{len(e)} bias{m:+.3f} sd{sd:.3f} rmse{rm:.3f}")
            print()

    # ---- what the current fits say -----------------------------------------
    A = date(2026, 9, 26)
    print("=" * 84)
    print("CURRENT FITS AT THE ANCHOR 2026-09-26")
    print("=" * 84)
    for label, series in (("cases", cases), ("deaths", deaths)):
        for W in (14, 17, 21, 24, 28, 35, 42, 49):
            f = qp_fit(series, A, W)
            if f:
                mu, r, n = f
                print(f"  {label:6s} W={W:2d}  mu(anchor)={mu:6.2f}/day  r={r:+.5f}/day "
                      f"({100*(math.exp(7*r)-1):+6.1f}%/wk)  7*mu={7*mu:6.1f}")
        print()


if __name__ == "__main__":
    main()
