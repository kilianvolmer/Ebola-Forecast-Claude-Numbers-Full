#!/usr/bin/env python3
"""Diagnostics for the DRC confirmed case/death numbers forecast, round 2026-10-13.

Reads ONLY data/processed/DRC_numerical_data_daily.csv for current-outbreak figures.
Prints the evidence blocks quoted in reasoning/2026-10-13_numbers-forecast-full.md.
"""
import csv, datetime, json, math, os
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
CUTOFF = datetime.date(2026, 10, 13)
FORECAST_DATE = datetime.date(2026, 10, 13)

# ---------------------------------------------------------------- load
rows = []
with open(SERIES) as f:
    for r in csv.DictReader(f):
        if r["nom"] != "DRC":
            continue
        d = datetime.date.fromisoformat(r["date"])
        if d > CUTOFF:
            continue
        c = r["national_cumulative_confirmed_cases"].strip()
        k = r["national_cumulative_confirmed_deaths"].strip()
        rows.append((d, int(c) if c else None, int(k) if k else None))
rows.sort()
obs = [(d, c, k) for d, c, k in rows if c is not None and k is not None]

print("=" * 78)
print("A. FRAME")
print("=" * 78)
anchor_date, anchor_cases, anchor_deaths = obs[-1]
print(f"rows total={len(rows)} with confirmed={len(obs)}  first={obs[0][0]} last={anchor_date}")
print(f"anchor_date={anchor_date} ({anchor_date.strftime('%a')})  cases={anchor_cases}  deaths={anchor_deaths}")
print(f"cumulative reported CFR = {anchor_deaths/anchor_cases:.4f}")
# first four Sundays strictly after forecast_date
h = []
d = FORECAST_DATE + datetime.timedelta(days=1)
while len(h) < 4:
    if d.weekday() == 6:
        h.append(d)
    d += datetime.timedelta(days=1)
print("horizons:")
for i, hd in enumerate(h, 1):
    print(f"  +{i} {hd} ({hd.strftime('%a')})  days_from_anchor={(hd-anchor_date).days}")
print(f"  +1 bridging interval = {(h[0]-anchor_date).days} days")

# -------------------------------------------------- increments (gap aware)
print()
print("=" * 78)
print("B. REPORTED INTERVALS (gap-aware), last 30")
print("=" * 78)
ivs = []  # (start_excl, end_incl, ndays, dcases, ddeaths)
for i in range(1, len(obs)):
    a, b = obs[i-1], obs[i]
    n = (b[0]-a[0]).days
    ivs.append((a[0], b[0], n, b[1]-a[1], b[2]-a[2]))
print(f"{'end':>12} {'dow':>4} {'n':>2} {'dC':>5} {'dD':>5} {'C/day':>7} {'D/day':>6} {'ratio':>6}")
for s, e, n, dc, dd in ivs[-30:]:
    print(f"{str(e):>12} {e.strftime('%a'):>4} {n:>2} {dc:>5} {dd:>5} {dc/n:>7.1f} {dd/n:>6.1f} {dd/max(dc,1):>6.3f}")

gaps = [(s, e, n) for s, e, n, _, _ in ivs if n > 1]
print(f"\nreporting gaps (n>1 days): {len(gaps)} total; last 8:")
for s, e, n in gaps[-8:]:
    print(f"   {s} -> {e}  ({n} d)")

# ---------------------------------------------------------- weekly totals
print()
print("=" * 78)
print("C. SUNDAY-ENDING WEEKLY TOTALS (linear interpolation of cumulative over gaps)")
print("=" * 78)
# daily interpolated cumulative
cum = {}
for i in range(len(obs)-1):
    a, b = obs[i], obs[i+1]
    n = (b[0]-a[0]).days
    for kk in range(n):
        dt = a[0] + datetime.timedelta(days=kk)
        cum[dt] = (a[1] + (b[1]-a[1])*kk/n, a[2] + (b[2]-a[2])*kk/n)
cum[obs[-1][0]] = (float(obs[-1][1]), float(obs[-1][2]))

def win(end, days):
    s = end - datetime.timedelta(days=days)
    if s not in cum or end not in cum:
        return None
    return (cum[end][0]-cum[s][0], cum[end][1]-cum[s][1])

print(f"{'week ending':>12} {'dow':>4} {'cases':>8} {'deaths':>8} {'d/c':>6} {'wow_c':>6} {'wow_d':>6}")
sun = anchor_date
while sun.weekday() != 6:
    sun -= datetime.timedelta(days=1)
wk = []
e = sun
while e - datetime.timedelta(days=7) >= obs[0][0]:
    w = win(e, 7)
    if w:
        wk.append((e, w[0], w[1]))
    e -= datetime.timedelta(days=7)
wk.reverse()
for i, (e, c, k) in enumerate(wk[-12:]):
    j = wk.index((e, c, k))
    pc = wk[j-1][1] if j > 0 else float('nan')
    pk = wk[j-1][2] if j > 0 else float('nan')
    print(f"{str(e):>12} {e.strftime('%a'):>4} {c:>8.1f} {k:>8.1f} {k/c:>6.3f} {c/pc:>6.3f} {k/pk:>6.3f}")

# also anchor-ending (Saturday) weeks, since anchor is not a Sunday
print(f"\nanchor-ending ({anchor_date.strftime('%a')}) rolling weeks, last 10:")
print(f"{'ending':>12} {'cases':>8} {'deaths':>8} {'d/c':>6}")
for j in range(9, -1, -1):
    e = anchor_date - datetime.timedelta(days=7*j)
    w = win(e, 7)
    if w:
        print(f"{str(e):>12} {w[0]:>8.1f} {w[1]:>8.1f} {w[1]/w[0]:>6.3f}")

print("\nrolling 7-day totals, last 21 days (interpolated):")
print(f"{'ending':>12} {'cases':>7} {'deaths':>7}")
for j in range(20, -1, -1):
    e = anchor_date - datetime.timedelta(days=j)
    w = win(e, 7)
    if w:
        print(f"{str(e):>12} {w[0]:>7.1f} {w[1]:>7.1f}")

# ------------------------------------------------- trailing-window rates
print()
print("=" * 78)
print("D. TRAILING-WINDOW MEAN DAILY RATES AT THE ANCHOR")
print("=" * 78)
print(f"{'window':>7} {'cases/day':>10} {'deaths/day':>11} {'d/c':>7}")
tw = {}
for W in (7, 10, 14, 21, 28, 35, 42):
    w = win(anchor_date, W)
    if w:
        tw[W] = (w[0]/W, w[1]/W, w[1]/w[0])
        print(f"{W:>7} {w[0]/W:>10.3f} {w[1]/W:>11.3f} {w[1]/w[0]:>7.4f}")
        
# ------------------------------------- quasi-Poisson interval-censored fit
print()
print("=" * 78)
print("E. INTERVAL-CENSORED QUASI-POISSON LOG-LINEAR GROWTH FITS (IRLS)")
print("=" * 78)
print("   model: E[count over (a,b]] = integral_a^b exp(alpha + r*(t - anchor)) dt")
print("   2026-07-22 bulk reclassification interval excluded from every fit")
DUMP_END = datetime.date(2026, 7, 22)

def qp_fit(ivs_sub, metric_idx):
    """IRLS quasi-Poisson on interval counts with exposure integral."""
    if len(ivs_sub) < 3:
        return None
    t_mid = np.array([((s - anchor_date).days + (e - anchor_date).days)/2.0 for s, e, n, dc, dd in ivs_sub])
    n_d = np.array([float(n) for s, e, n, dc, dd in ivs_sub])
    y = np.array([float(dc if metric_idx == 0 else dd) for s, e, n, dc, dd in ivs_sub])
    if y.sum() <= 0:
        return None
    beta = np.array([math.log(max(y.sum()/n_d.sum(), 1e-6)), 0.0])
    for _ in range(80):
        eta = beta[0] + beta[1]*t_mid + np.log(n_d)
        mu = np.exp(np.clip(eta, -20, 20))
        X = np.column_stack([np.ones_like(t_mid), t_mid])
        W = np.diag(mu)
        z = eta - np.log(n_d) + (y - mu)/np.maximum(mu, 1e-9)
        try:
            A = X.T @ W @ X
            b = X.T @ W @ z
            new = np.linalg.solve(A, b)
        except np.linalg.LinAlgError:
            return None
        if np.max(np.abs(new - beta)) < 1e-10:
            beta = new
            break
        beta = new
    eta = beta[0] + beta[1]*t_mid + np.log(n_d)
    mu = np.exp(eta)
    resid2 = ((y - mu)**2 / np.maximum(mu, 1e-9))
    dof = max(len(y) - 2, 1)
    phi = resid2.sum()/dof
    X = np.column_stack([np.ones_like(t_mid), t_mid])
    cov = phi * np.linalg.inv(X.T @ np.diag(mu) @ X)
    se = math.sqrt(max(cov[1, 1], 0.0))
    return beta[1], se, phi, len(y), math.exp(beta[0])

print(f"{'win(d)':>7} {'r_cases':>10} {'x/wk':>7} {'t':>7} | {'r_deaths':>10} {'x/wk':>7} {'t':>7} {'nIv':>4}")
qp = {}
for W in (10, 14, 17, 21, 24, 28, 35, 42, 56):
    lo = anchor_date - datetime.timedelta(days=W)
    sub = [iv for iv in ivs if iv[1] > lo and iv[1] != DUMP_END]
    fc = qp_fit(sub, 0); fd = qp_fit(sub, 1)
    if fc and fd:
        qp[W] = (fc[0], fc[1], fd[0], fd[1])
        print(f"{W:>7} {fc[0]:>10.5f} {math.exp(fc[0]*7):>7.3f} {fc[0]/max(fc[1],1e-9):>7.2f} | "
              f"{fd[0]:>10.5f} {math.exp(fd[0]*7):>7.3f} {fd[0]/max(fd[1],1e-9):>7.2f} {fc[3]:>4}")

# ---------------------------------- weekly-total log-linear regressions
print()
print("=" * 78)
print("F. LOG-LINEAR REGRESSION ON SUNDAY-ENDING WEEKLY TOTALS (ending %s)" % wk[-1][0])
print("=" * 78)
print(f"{'nweeks':>7} {'cases x/wk':>11} {'deaths x/wk':>12} {'logsd_c':>8} {'logsd_d':>8}")
for nw in (3, 4, 5, 6, 7, 8, 10):
    sub = wk[-nw:]
    if len(sub) < nw:
        continue
    x = np.arange(len(sub), dtype=float)
    for mi, label in ((1, 'c'), (2, 'd')):
        pass
    yc = np.log(np.array([s[1] for s in sub]))
    yd = np.log(np.array([s[2] for s in sub]))
    bc = np.polyfit(x, yc, 1); bd = np.polyfit(x, yd, 1)
    rc = yc - np.polyval(bc, x); rd = yd - np.polyval(bd, x)
    sdc = rc.std(ddof=2) if len(sub) > 2 else float('nan')
    sdd = rd.std(ddof=2) if len(sub) > 2 else float('nan')
    print(f"{nw:>7} {math.exp(bc[0]):>11.3f} {math.exp(bd[0]):>12.3f} {sdc:>8.4f} {sdd:>8.4f}")

# ------------------------------------------------------------ dispersion
print()
print("=" * 78)
print("G. DISPERSION OF DAILY INCREMENTS (1-day intervals only, trailing windows)")
print("=" * 78)
one = [iv for iv in ivs if iv[2] == 1 and iv[1] != DUMP_END]
for W in (14, 21, 28):
    lo = anchor_date - datetime.timedelta(days=W)
    sub = [iv for iv in one if iv[1] > lo]
    c = np.array([iv[3] for iv in sub], float); k = np.array([iv[4] for iv in sub], float)
    for lab, v in (("cases", c), ("deaths", k)):
        m, vr = v.mean(), v.var(ddof=1)
        kk = m*m/max(vr-m, 1e-9) if vr > m else float('inf')
        print(f"  W={W:>2} {lab:>6}: n={len(v):>2} mean={m:>6.2f} var={vr:>7.2f} var/mean={vr/m:>5.2f} implied NB k={kk:>8.1f}")

# ------------------------------------------------ death:case ratio by lag
print()
print("=" * 78)
print("H. DEATHS/CASES RATIO — trailing windows and stability")
print("=" * 78)
for W in (7, 10, 14, 21, 28, 35):
    w = win(anchor_date, W)
    if w:
        print(f"  trailing {W:>2} d: {w[1]/w[0]:.4f}")
print("  last 8 Sunday weeks d/c:", [round(k/c, 3) for _, c, k in wk[-8:]])
rr = np.array([k/c for _, c, k in wk[-8:]])
print(f"  mean={rr.mean():.4f} sd={rr.std(ddof=1):.4f} cv={rr.std(ddof=1)/rr.mean():.4f}")

# ------------------------------------------------------ backlog-dump scan
print()
print("=" * 78)
print("I. BULK-RECLASSIFICATION / BACKLOG SCAN (per-day rate vs trailing median)")
print("=" * 78)
med_hist = []
for i, (s, e, n, dc, dd) in enumerate(ivs):
    rate = dc/n
    if i >= 10:
        prev = sorted(ivs[j][3]/ivs[j][2] for j in range(i-10, i))
        m = prev[5]
        if rate > 2.2*m:
            print(f"  {e} ({n} d): {dc} cases ({rate:.1f}/day) vs trailing median {m:.1f}/day  ratio {rate/m:.2f}  deaths {dd}")

# ------------------------------------------------------- prior-round check
print()
print("=" * 78)
print("J. PRIOR ROUNDS SCORED AGAINST THE SERIES")
print("=" * 78)
cumd = {d: (c, k) for d, c, k in obs}
def cum_at(d):
    return cumd.get(d)
import glob
for path in sorted(glob.glob(os.path.join(ROOT, "forecasts/numbers/*_full.csv")))[-4:]:
    print(f"\n--- {os.path.basename(path)}")
    with open(path) as f:
        for r in csv.DictReader(f):
            if r.get("country") != "DRC" or r["type"] != "new":
                continue
            hd = datetime.date.fromisoformat(r["horizon_date"])
            ad = datetime.date.fromisoformat(r["anchor_date"])
            a = cum_at(ad)
            if a is None:
                continue
            # find latest observed date <= hd
            cand = [d for d, _, _ in obs if ad < d <= hd]
            if not cand:
                continue
            e = max(cand)
            got = cum_at(e)
            idx = 0 if r["metric"] == "cases" else 1
            actual = got[idx] - a[idx]
            ndays_f = (hd - ad).days if r["horizon"] == "+1" else 7
            ndays_o = (e - ad).days if r["horizon"] == "+1" else (e - (hd - datetime.timedelta(days=7))).days
            med = float(r["median"])
            pro = med * ndays_o / ndays_f
            qs_all = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
                      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
            pct_all = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]
            pairs = [(q, pp) for q, pp in zip(qs_all, pct_all) if q in r and r[q] not in (None, "")]
            qs = [q for q, _ in pairs]
            pct = [pp for _, pp in pairs]
            vals = [float(r[q])*ndays_o/ndays_f for q in qs]
            p = None
            for v, pp in zip(vals, pct):
                if actual >= v:
                    p = pp
            flag = "COMPLETE" if e == hd else f"partial {ndays_o}/{ndays_f}d"
            print(f"  {r['metric']:>6} {r['horizon']} {hd} [{flag}] actual={actual:>5} "
                  f"median(pro)={pro:>7.1f} ratio={actual/max(pro,1e-9):>5.2f} ~pctile={p}")
