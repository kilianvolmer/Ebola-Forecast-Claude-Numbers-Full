#!/usr/bin/env python3
"""Growth-rate, CFR and dispersion estimation for the 2026-09-15 count forecast.

Interval-censored Poisson/NB log-linear fit to DAILY increments of the reported
cumulative confirmed series, handling multi-day reporting gaps exactly
(a gap of n days contributes one observation of the summed increment against the
sum of the modelled daily means over those n days).
"""
import csv, math, datetime as dt, os, statistics as st

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
D = lambda s: dt.date.fromisoformat(s)
DUMP = D("2026-07-22")          # sole outlier flagged by the 3x-local-median scan
ANCHOR = D("2026-09-12")

def load(col):
    out = []
    with open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")) as f:
        for r in csv.DictReader(f):
            v = (r.get(col) or "").strip()
            if r.get("date") and v:
                out.append((D(r["date"]), int(v)))
    out.sort()
    return out

def intervals(s, start, end, drop_dump=True):
    """[(t_mid_days_from_end, n_days, count, [day offsets])] for steps inside [start,end]."""
    iv = []
    for (d0, v0), (d1, v1) in zip(s, s[1:]):
        if d0 < start or d1 > end:
            continue
        if drop_dump and d0 < DUMP <= d1:
            continue
        n = (d1 - d0).days
        offs = [(d0 + dt.timedelta(days=k + 1) - end).days for k in range(n)]
        iv.append((n, v1 - v0, offs))
    return iv

def fit(iv, ridge=0.0):
    """Poisson MLE of log mu(t) = a + r*t (t = days relative to `end`), via Newton."""
    a, r = math.log(max(1.0, sum(c for _, c, _ in iv) / max(1, sum(n for n, _, _ in iv)))), 0.0
    for _ in range(200):
        g = [0.0, 0.0]; H = [[ridge, 0.0], [0.0, ridge]]
        for n, c, offs in iv:
            e = [math.exp(a + r * t) for t in offs]
            M = sum(e)
            S1 = sum(t * x for t, x in zip(offs, e))
            S2 = sum(t * t * x for t, x in zip(offs, e))
            g[0] += c - M
            g[1] += c * (S1 / M) - S1
            H[0][0] += M
            H[0][1] += S1; H[1][0] += S1
            H[1][1] += S2 - c * (S2 / M - (S1 / M) ** 2)
        det = H[0][0] * H[1][1] - H[0][1] * H[1][0]
        if abs(det) < 1e-12:
            break
        da = (H[1][1] * g[0] - H[0][1] * g[1]) / det
        dr = (H[0][0] * g[1] - H[1][0] * g[0]) / det
        a += da; r += dr
        if abs(da) < 1e-12 and abs(dr) < 1e-12:
            break
    # observed-information SEs, then Pearson-dispersion inflation (quasi-Poisson)
    H = [[0.0, 0.0], [0.0, 0.0]]; chi2 = 0.0; dof = 0
    for n, c, offs in iv:
        e = [math.exp(a + r * t) for t in offs]
        M = sum(e); S1 = sum(t * x for t, x in zip(offs, e)); S2 = sum(t * t * x for t, x in zip(offs, e))
        H[0][0] += M; H[0][1] += S1; H[1][0] += S1; H[1][1] += S2
        chi2 += (c - M) ** 2 / M; dof += 1
    det = H[0][0] * H[1][1] - H[0][1] * H[1][0]
    phi = chi2 / max(1, dof - 2)
    se_a = math.sqrt(phi * H[1][1] / det); se_r = math.sqrt(phi * H[0][0] / det)
    return dict(a=a, r=r, mu_end=math.exp(a), se_r=se_r, se_a=se_a, phi=phi, n_obs=dof,
                doubling=(math.log(2) / r if r > 0 else None))

sC = load("national_cumulative_confirmed_cases")
sD = load("national_cumulative_confirmed_deaths")
print(f"cases head {sC[-1]}   deaths head {sD[-1]}")
print(f"anchor week (exact 7 d to {ANCHOR}): cases +{dict(sC)[ANCHOR]-dict(sC)[ANCHOR-dt.timedelta(days=7)]}"
      f"  deaths +{dict(sD)[ANCHOR]-dict(sD)[ANCHOR-dt.timedelta(days=7)]}")

print("\n=== A. Interval-censored log-linear (quasi-Poisson) fits, window ends 2026-09-12 ===")
print(f"{'window':>8} {'nobs':>5} {'mu(09-12)':>10} {'r/day':>9} {'se(r)':>8} {'phi':>7} {'wk mult':>8} {'dbl/half(d)':>12}")
res = {}
for w in (14, 17, 21, 24, 28, 35, 42, 49, 56):
    iv = intervals(sC, ANCHOR - dt.timedelta(days=w), ANCHOR)
    f = fit(iv)
    res[w] = f
    hl = math.log(2) / abs(f['r']) if abs(f['r']) > 1e-6 else float('inf')
    print(f"{w:>8} {f['n_obs']:>5} {f['mu_end']:>10.2f} {f['r']:>+9.4f} {f['se_r']:>8.4f} {f['phi']:>7.2f} "
          f"{math.exp(7*f['r']):>8.3f} {hl:>12.1f}")

print("\n=== B. Same for deaths ===")
resD = {}
for w in (14, 17, 21, 24, 28, 35, 42, 49, 56):
    iv = intervals(sD, ANCHOR - dt.timedelta(days=w), ANCHOR)
    f = fit(iv)
    resD[w] = f
    hl = math.log(2) / abs(f['r']) if abs(f['r']) > 1e-6 else float('inf')
    print(f"{w:>8} {f['n_obs']:>5} {f['mu_end']:>10.2f} {f['r']:>+9.4f} {f['se_r']:>8.4f} {f['phi']:>7.2f} "
          f"{math.exp(7*f['r']):>8.3f} {hl:>12.1f}")

print("\n=== C. Leave-one-out robustness of the case fits ===")
for w in (21, 28, 35):
    ivw = intervals(sC, ANCHOR - dt.timedelta(days=w), ANCHOR)
    base = fit(ivw)
    rs = [fit(ivw[:i] + ivw[i+1:])['r'] for i in range(len(ivw))]
    print(f"  {w}d: base r={base['r']:+.4f}  LOO min={min(rs):+.4f} max={max(rs):+.4f} "
          f"median={st.median(rs):+.4f}  base mu_end={base['mu_end']:.2f}")
print("\n  C2. inverse-variance pooling of the 28-day fit with the 14-day recency check (cases):")
f28, f14 = res[28], res[14]
w28, w14 = 1.0/f28['se_r']**2, 1.0/f14['se_r']**2
pool = (w28*f28['r'] + w14*f14['r'])/(w28+w14)
print(f"   28d {f28['r']:+.4f} +/- {f28['se_r']:.4f};  14d {f14['r']:+.4f} +/- {f14['se_r']:.4f}"
      f"  ->  pooled {pool:+.5f}/day (se {math.sqrt(1/(w28+w14)):.4f}) = {math.exp(7*pool):.4f}/week")
print("  C3. same for deaths:")
g28, g14 = resD[28], resD[14]
v28, v14 = 1.0/g28['se_r']**2, 1.0/g14['se_r']**2
poolD = (v28*g28['r'] + v14*g14['r'])/(v28+v14)
print(f"   28d {g28['r']:+.4f} +/- {g28['se_r']:.4f};  14d {g14['r']:+.4f} +/- {g14['se_r']:.4f}"
      f"  ->  pooled {poolD:+.5f}/day (se {math.sqrt(1/(v28+v14)):.4f}) = {math.exp(7*poolD):.4f}/week")

print("\n=== D. Day-of-week screen on daily case increments (1-day steps, last 42d, dump excluded) ===")
dow = {}
for (d0, v0), (d1, v1) in zip(sC, sC[1:]):
    if (d1 - d0).days != 1 or d1 <= ANCHOR - dt.timedelta(days=42) or d1 == DUMP:
        continue
    dow.setdefault(d1.strftime('%a'), []).append(v1 - v0)
allv = [x for v in dow.values() for x in v]
gm = st.mean(allv)
for k in ("Mon","Tue","Wed","Thu","Fri","Sat","Sun"):
    v = dow.get(k, [])
    if v:
        print(f"  {k}: n={len(v):2d} mean={st.mean(v):6.1f} ratio={st.mean(v)/gm:.3f}")
print(f"  grand mean={gm:.2f} on n={len(allv)} single-day steps")

print("\n=== E. Overdispersion of weekly totals about the fitted trend (cases) ===")
# exact 7-day windows back from the anchor, compare to fitted mean over the window
ratios = []
for k in range(0, 6):
    e = ANCHOR - dt.timedelta(days=7*k); s0 = e - dt.timedelta(days=7)
    dC = dict(sC)
    if e in dC and s0 in dC:
        obs = dC[e] - dC[s0]
        f = res[42]
        pred = sum(math.exp(f['a'] + f['r']*((s0 + dt.timedelta(days=j+1)) - ANCHOR).days) for j in range(7))
        ratios.append(obs/pred)
        print(f"  {s0}->{e}: obs={obs:5d} fit42={pred:7.1f} ratio={obs/pred:.3f}")
lr = [math.log(x) for x in ratios]
lsd = math.sqrt(sum((x-st.mean(lr))**2 for x in lr)/(len(lr)-1))
print(f"  log-sd of those ratios = {lsd:.4f}  -> weekly cv ~= {math.sqrt(math.exp(lsd**2)-1):.3f}")
mu = st.mean([r for r in ratios]) * 0 + (dict(sC)[ANCHOR]-dict(sC)[ANCHOR-dt.timedelta(days=7)])/7.0
wk = 7*mu
targ = (math.sqrt(math.exp(lsd**2)-1)*wk)**2
kday = 7*mu*mu/max(1e-9, (targ - 7*mu))
print(f"  matching i.i.d. daily NB at mu={mu:.2f}/day to weekly var ({math.sqrt(targ):.1f})^2 -> k_day ~= {kday:.1f}")

print("\n=== F. Deaths-vs-cases lag and CFR ===")
dC = dict(sC); dD = dict(sD)
# weekly windows (exact, anchored on the anchor date) for deaths vs lagged cases
print("  lag L : ratio of 4 most recent weekly deaths to weekly cases lagged L days, and sd")
for L in (0, 3, 5, 7, 10, 14):
    rr = []
    for k in range(0, 6):
        e = ANCHOR - dt.timedelta(days=7*k); s0 = e - dt.timedelta(days=7)
        eL = e - dt.timedelta(days=L); s0L = s0 - dt.timedelta(days=L)
        if e in dD and s0 in dD and eL in dC and s0L in dC:
            nd = dD[e]-dD[s0]; nc = dC[eL]-dC[s0L]
            if nc: rr.append(nd/nc)
    if len(rr) >= 3:
        print(f"   L={L:>2}: mean={st.mean(rr):.4f} sd={st.pstdev(rr):.4f} cv={st.pstdev(rr)/st.mean(rr):.3f} n={len(rr)} {[round(x,3) for x in rr]}")

print("\n  cumulative and resolved CFR:")
sR = load("national_cumulative_recovered_cases")
C = dC[ANCHOR]; Dd = dD[ANCHOR]
RD, R = sR[-1]                       # recovered head may lag the anchor
print(f"   naive cumulative CFR = {Dd}/{C} = {Dd/C:.4f}")
print(f"   recovered head {RD} = {R} ({(ANCHOR-RD).days} d before anchor)")
print(f"   resolved CFR at {RD} = D/(D+R) = {dD[RD]}/({dD[RD]}+{R}) = {dD[RD]/(dD[RD]+R):.4f}")
print(f"   unresolved at {RD} (C-D-R) = {dC[RD]-dD[RD]-R}")
# lag-shifted cumulative CFR
for L in (5, 7, 10, 14):
    dl = ANCHOR - dt.timedelta(days=L)
    if dl in dC:
        print(f"   lagged cumulative CFR (D_t / C_(t-{L})) = {Dd}/{dC[dl]} = {Dd/dC[dl]:.4f}")

print("\n=== G. Recent trend in the weekly D/C ratio (contemporaneous 7-day windows) ===")
for k in range(0, 8):
    e = ANCHOR - dt.timedelta(days=7*k); s0 = e - dt.timedelta(days=7)
    if e in dD and s0 in dD and e in dC and s0 in dC:
        nc = dC[e]-dC[s0]; nd = dD[e]-dD[s0]
        print(f"  {s0}->{e}: C+{nc:5d} D+{nd:4d} ratio={nd/nc:.4f}")
