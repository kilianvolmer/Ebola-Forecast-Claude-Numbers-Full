#!/usr/bin/env python3
"""
Confounder diagnostics + calibrated forward regime simulation for the
2026 Bundibugyo EVD turning-point forecast (forecast_date 2026-08-11).

All outbreak figures come from data/processed/ (see turning_point_analysis_2026-08-11.py).
Simulation structure is calibrated to the in-repo weekly series; the qualitative
priors that motivate the drift term are cited in the reasoning file.
"""
import csv
import math
import datetime as dt
import numpy as np
from scipy import stats

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
DRC = f"{REPO}/data/processed/DRC_numerical_data_daily.csv"
ARTIFACT = {dt.date(2026, 8, 6)}
FORECAST_DATE = dt.date(2026, 8, 11)

GI_MEAN, GI_SD = 15.3, 9.3
A = (GI_MEAN / GI_SD) ** 2
B = GI_MEAN / (GI_SD ** 2)


def R_from_r(r):
    base = 1 + r / B
    return base ** A if base > 0 else float("nan")


def num(x):
    x = (x or "").strip()
    return float(x) if x else None


cum = []
with open(DRC) as fh:
    for r in csv.DictReader(fh):
        d = dt.date.fromisoformat(r["date"])
        c = num(r["national_cumulative_confirmed_cases"])
        e = num(r["national_cumulative_confirmed_deaths"])
        if d in ARTIFACT or c is None or e is None:
            continue
        cum.append((d, c, e))
cum.sort()
anchor = cum[-1][0]
start = cum[0][0]
n = (anchor - start).days + 1
days = [start + dt.timedelta(days=i) for i in range(n)]
dc = np.zeros(n); dd = np.zeros(n)
for i in range(len(cum) - 1):
    d0, c0, e0 = cum[i]; d1, c1, e1 = cum[i + 1]
    sp = (d1 - d0).days
    for k in range(1, sp + 1):
        j = (d0 + dt.timedelta(days=k) - start).days
        dc[j] = (c1 - c0) / sp; dd[j] = (e1 - e0) / sp

si = (dt.date(2026, 7, 22) - start).days
bc = np.mean(np.concatenate([dc[si - 4:si], dc[si + 1:si + 6]]))
bd = np.mean(np.concatenate([dd[si - 4:si], dd[si + 1:si + 6]]))
dsc = dc.copy(); dsd = dd.copy(); dsc[si] = bc; dsd[si] = bd


def week_end(d):
    return d + dt.timedelta(days=(6 - d.weekday()) % 7)


W = {}
for i, d in enumerate(days):
    we = week_end(d)
    w = W.setdefault(we, [0.0, 0.0, 0])
    w[0] += dsc[i]; w[1] += dsd[i]; w[2] += 1
wk = sorted(W)

print("=" * 78)
print("A.  Weekly de-spiked RATES (per day) and week-over-week log growth")
print("=" * 78)
rates_c, rates_d, labels = [], [], []
for we in wk:
    c, e, k = W[we]
    if we < dt.date(2026, 6, 7):
        continue
    rates_c.append(c / k); rates_d.append(e / k); labels.append((we, k))
gc = np.diff(np.log(rates_c))
gd = np.diff(np.log(np.maximum(rates_d, 1e-9)))
for i, (we, k) in enumerate(labels):
    s = f"  wk end {we} (n={k})  cases {rates_c[i]:6.2f}/d"
    if i:
        s += f"  g={gc[i-1]:+.3f} (x{math.exp(gc[i-1]):.3f})"
    s += f"   deaths {rates_d[i]:6.2f}/d"
    if i:
        s += f"  g={gd[i-1]:+.3f} (x{math.exp(gd[i-1]):.3f})"
    print(s)

print(f"\n  weekly log-growth g, cases : mean {gc.mean():+.3f}  sd {gc.std(ddof=1):.3f}  last {gc[-1]:+.3f}")
print(f"  weekly log-growth g, deaths: mean {gd.mean():+.3f}  sd {gd.std(ddof=1):.3f}  last {gd[-1]:+.3f}")
sig_c = float(np.std(np.diff(gc), ddof=1))
sig_d = float(np.std(np.diff(gd), ddof=1))
print(f"  innovation sd of g (week-to-week change): cases {sig_c:.3f}, deaths {sig_d:.3f}")
# AR(1) persistence of g
phi_c = float(np.corrcoef(gc[:-1], gc[1:])[0, 1])
phi_d = float(np.corrcoef(gd[:-1], gd[1:])[0, 1])
print(f"  lag-1 autocorrelation of g: cases {phi_c:+.3f}, deaths {phi_d:+.3f}")

# ------------------------------------------------------------------ GGM
print("\n" + "=" * 78)
print("B.  Generalized growth model, profile likelihood over p (last 21 de-spiked days)")
print("=" * 78)
cum_c = np.cumsum(dsc) + cum[0][1] - dsc[0]
cum_d = np.cumsum(dsd) + cum[0][2] - dsd[0]
ie = (anchor - start).days
for label, y, C in (("cases", dsc, cum_c), ("deaths", dsd, cum_d)):
    print(f"  {label}:")
    prof = []
    for p in np.arange(0.0, 1.001, 0.05):
        idxs = range(ie - 20, ie + 1)
        den = sum(C[i - 1] ** p for i in idxs)
        r = sum(y[i] for i in idxs) / den
        ll = sum(y[i] * math.log(r * C[i - 1] ** p) - r * C[i - 1] ** p for i in idxs)
        prof.append((p, r, ll))
    best = max(prof, key=lambda t: t[2])
    print(f"    MLE p = {best[0]:.2f} (boundary at 0 => constant/linear incidence), r = {best[1]:.3f}")
    for p, r, ll in prof[::4]:
        print(f"      p={p:.2f}  logL={ll-best[2]:+9.2f}")
    print("    reference: West-Africa district-level EVD mean p = 0.59 (range 0.14-0.97)")

# ---------------------------------------------------------- change points
print("\n" + "=" * 78)
print("C.  Change-point search with F-test p-values (log de-spiked daily incidence)")
print("=" * 78)


def seg(y):
    x = np.arange(len(y))
    s, b = np.polyfit(x, y, 1)
    return float(((y - (s * x + b)) ** 2).sum()), float(s)


for label, arr in (("cases", dsc), ("deaths", dsd)):
    for w0 in (dt.date(2026, 6, 7), dt.date(2026, 6, 21), dt.date(2026, 7, 1)):
        i0 = (w0 - start).days
        y = np.log(np.maximum(arr[i0:ie + 1], 0.5))
        tot, sall = seg(y)
        best = None
        for k in range(8, len(y) - 8):
            r1, s1 = seg(y[:k]); r2, s2 = seg(y[k:])
            if best is None or r1 + r2 < best[1]:
                best = (k, r1 + r2, s1, s2)
        k, r12, s1, s2 = best
        N = len(y)
        F = ((tot - r12) / 2) / (r12 / (N - 4))
        pv = 1 - stats.f.cdf(F, 2, N - 4)
        print(f"  {label:6s} window from {w0} (n={N}d): split {days[i0+k]}  "
              f"r {s1:+.4f} -> {s2:+.4f}/d  (R {R_from_r(s1):.2f} -> {R_from_r(s2):.2f})  "
              f"RSS-red {100*(1-r12/tot):4.0f}%  F={F:5.2f}  p={pv:.4f}")

# ------------------------------------------- current-state uncertainty (MC)
print("\n" + "=" * 78)
print("D.  Current weekly rate ratio: Poisson noise x revision/right-truncation")
print("=" * 78)


def cval(d):
    for dd_, c, e in cum:
        if dd_ == d:
            return c, e
    raise KeyError(d)


c26, d26 = cval(dt.date(2026, 7, 26))
c02, d02 = cval(dt.date(2026, 8, 2))
c08, d08 = cval(dt.date(2026, 8, 8))
now_c, now_d, n_now = c08 - c02, d08 - d02, 6
prv_c, prv_d, n_prv = c02 - c26, d02 - d26, 7
rng = np.random.default_rng(20260811)
N = 200_000
res = {}
for label, now, prv in (("cases", now_c, now_d and prv_c or prv_c), ("deaths", now_d, prv_d)):
    pass
for label, now, prv in (("cases", now_c, prv_c), ("deaths", now_d, prv_d)):
    for scen, lo, hi in (("as-reported", 1.0, 1.0), ("revision U(1.00,1.25)", 1.0, 1.25)):
        a = rng.poisson(now, N).astype(float)
        b = rng.poisson(prv, N).astype(float)
        up = rng.uniform(lo, hi, N) if hi > lo else np.ones(N)
        ratio = (a * up / n_now) / (b / n_prv)
        q = np.quantile(ratio, [.1, .5, .9])
        print(f"  {label:6s} {scen:22s}: median {q[1]:.3f}  80% CI [{q[0]:.3f},{q[2]:.3f}]  "
              f"P(<0.85)={np.mean(ratio<0.85):.2f} P(0.85-0.95)={np.mean((ratio>=.85)&(ratio<.95)):.2f} "
              f"P(0.95-1.05)={np.mean((ratio>=.95)&(ratio<1.05)):.2f} P(>=1.05)={np.mean(ratio>=1.05):.2f}")
        if scen.startswith("revision"):
            res[label] = ratio

# ------------------------------------------------ forward regime simulation
print("\n" + "=" * 78)
print("E.  Forward regime simulation (endpoint classification at +1..+4)")
print("=" * 78)
print("""  Structure (all parameters calibrated in-repo except the drift prior):
    g_t   = weekly log growth of incidence; g_{t+1} = mu + phi*(g_t - mu) + eps, eps~N(0,sigma^2)
    sigma = empirical week-to-week innovation sd of g in this outbreak
    phi   = 0.5 (regimes in this outbreak have persisted ~4 weeks)
    mu    ~ N(log(0.92), 0.10) per week  -- uncertainty over the regime the epidemic settles into
    g_0   ~ current weekly log ratio incl. Poisson + revision uncertainty (panel D)
    reporting overlay: iid weekly log noise N(0,0.08) + batch dump w.p. 0.08/week (+20..60%)
  Endpoint classification at horizon k, L_k = log(I_k / I_now), g_k = local weekly log growth:
    peak_decline   : L_k < log(0.80)  and g_k < log(0.95)      (clear peak, decline sustained)
    reacceleration : L_k > log(1.15)  and g_k > log(1.05)      (markedly higher and still rising)
    plateau        : |L_k| <= log(1.10) and |g_k| <= log(1.05) (net flat, locally flat)
    continued_trend: everything else (the gently-eroding high shoulder persists)""")

MC = 200_000
HOR = 4
for label, sigma, g0_draw in (("cases", sig_c, res["cases"]), ("deaths", sig_d, res["deaths"])):
    sigma = min(sigma, 0.25)
    g0 = np.log(rng.choice(g0_draw, MC))
    mu = rng.normal(math.log(0.92), 0.10, MC)
    phi = 0.5
    g = g0.copy()
    L = np.zeros(MC)
    counts = np.zeros((HOR, 4))
    for k in range(HOR):
        g = mu + phi * (g - mu) + rng.normal(0, sigma, MC)
        rep = rng.normal(0, 0.08, MC)
        dump = (rng.random(MC) < 0.08) * np.log(rng.uniform(1.20, 1.60, MC))
        L = L + g
        Lk = L + rep + dump
        gk = g + dump
        pd_ = (Lk < math.log(0.80)) & (gk < math.log(0.95))
        ra_ = (Lk > math.log(1.15)) & (gk > math.log(1.05))
        pl_ = (~pd_) & (~ra_) & (np.abs(Lk) <= math.log(1.10)) & (np.abs(gk) <= math.log(1.05))
        ct_ = ~(pd_ | ra_ | pl_)
        counts[k] = [ct_.mean(), pl_.mean(), pd_.mean(), ra_.mean()]
    print(f"\n  {label}:  sigma={sigma:.3f}  g0 median x{math.exp(np.median(g0)):.3f}/wk")
    print("   hor  continued  plateau  peak_decl  reaccel  any_change")
    for k in range(HOR):
        ct, pl, pd_, ra = counts[k]
        print(f"   +{k+1}     {ct:.3f}    {pl:.3f}    {pd_:.3f}     {ra:.3f}     {1-ct:.3f}")

print("\n  NOTE: this simulation is an input to judgement, not the forecast. It has no")
print("  mechanism for geographic re-ignition, response scale-up, or surveillance collapse.")
