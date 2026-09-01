#!/usr/bin/env python3
"""
Calibration of the reporting-delay PMF for forecast_date 2026-09-01.

Pins (a) the within-week occurrence growth r and (b) the mixture weights of the
two-component delay PMF against the in-repo DRC report-date series.

Checks
  a. Convolution fit of a log-quadratic weekly occurrence curve through the
     candidate PMF, over moving windows m = 7 / 9 / 12 weeks
     (Tariq, Yan, Bleichrodt & Chowell 2025, Viruses 17(12):1598 -- their
     DRC-Ebola illustration selected m = 7).
  b. Non-negative Tikhonov-regularised deconvolution.
  c. Log-linear regression on daily per-day increments.
  d. CFR triangulation (four flow variants) against the BDBV benchmark.
  e. Sensitivity of the published fractions to r and to the cohort-week case
     completion.
  f. Genuine-vs-smeared smoothness diagnostic (NEW this run).
  g. PMF printout vs the 2026-08-25 run.
"""
import csv, datetime as dt, itertools, os
import numpy as np
from scipy.stats import gamma as gamma_dist

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
DRC = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
D = dt.date
COHORT_END = D(2026, 8, 29)

# ---------------------------------------------------------------- repaired series
# (identical logic to scripts/late_reporting_evidence_2026-09-01.py section 0)
def load_repaired():
    RAW = {}
    with open(DRC) as f:
        for r in csv.DictReader(f):
            d = D.fromisoformat(r["date"])
            g = lambda k: int(r[k]) if r[k].strip() else None
            RAW[d] = dict(cases=g("national_cumulative_confirmed_cases"),
                          deaths=g("national_cumulative_confirmed_deaths"),
                          rec=g("national_cumulative_recovered_cases"))
    DROP = {D(2026, 8, 6)}
    mirror = {d: v for d, v in RAW.items()
              if d not in DROP and v["cases"] and v["deaths"] and v["rec"]
              and v["cases"] > v["deaths"] > v["rec"]}
    dates = sorted(RAW)

    def bracket(d, key):
        lo = hi = None
        for x in reversed([q for q in dates if q < d]):
            if mirror.get(x, {}).get(key) is not None:
                lo = mirror[x][key]; break
        for x in [q for q in dates if q > d]:
            if mirror.get(x, {}).get(key) is not None:
                hi = mirror[x][key]; break
        return lo, hi

    def trailing_rate(d, key):
        pts = [(x, mirror[x][key]) for x in sorted(mirror) if x < d][-6:]
        if len(pts) < 2:
            return None
        rr = [(pts[i][1] - pts[i-1][1]) / (pts[i][0]-pts[i-1][0]).days for i in range(1, len(pts))]
        rr.sort(); return rr[len(rr)//2]

    REP = {d: dict(v) for d, v in mirror.items()}
    for d in dates:
        if d < D(2026, 7, 1) and d not in DROP and d not in REP:
            REP[d] = dict(RAW[d])
    for d in dates:
        if d in DROP or d in REP or d < D(2026, 7, 1):
            continue
        v = RAW[d]
        pub = [(k, v[k]) for k in ("cases", "deaths", "rec") if v[k] is not None]
        adm = {}
        for col, val in pub:
            ok = []
            for key in ("cases", "deaths", "rec"):
                lo, hi = bracket(d, key)
                if (lo is None or val >= lo) and (hi is None or val <= hi):
                    ok.append(key)
            if "rec" in ok:
                lc, _ = bracket(d, "cases"); ld, _ = bracket(d, "deaths")
                if lc is not None and ld is not None and val > lc - ld:
                    ok.remove("rec")
            adm[(col, val)] = ok
        live = [k for k in adm if adm[k]]
        best, bc = None, None
        for perm in itertools.permutations(("cases", "deaths", "rec"), len(live)):
            if any(perm[i] not in adm[live[i]] for i in range(len(live))):
                continue
            cost = 0.0
            for i, (c, val) in enumerate(live):
                key = perm[i]
                lo, _ = bracket(d, key)
                lod = [x for x in sorted(mirror) if x < d]
                gap = (d - lod[-1]).days if lod else 1
                tr = trailing_rate(d, key)
                if lo is not None and tr:
                    cost += abs(((val - lo)/gap) - tr)/tr
            if bc is None or cost < bc:
                best, bc = perm, cost
        a = {}
        if best:
            for i, (c, val) in enumerate(live):
                a[best[i]] = val
        REP[d] = dict(cases=a.get("cases"), deaths=a.get("deaths"), rec=a.get("rec"))
    return REP

REP = load_repaired()

def cum_at(key, d):
    v = REP.get(d, {}).get(key)
    if v is not None:
        return float(v), True
    lo = hi = None
    for x in reversed([q for q in sorted(REP) if q < d]):
        if REP[x][key] is not None:
            lo = (x, REP[x][key]); break
    for x in [q for q in sorted(REP) if q > d]:
        if REP[x][key] is not None:
            hi = (x, REP[x][key]); break
    if lo and hi:
        f = (d - lo[0]).days / (hi[0] - lo[0]).days
        return lo[1] + f * (hi[1] - lo[1]), False
    return None, False

def week_end(d):
    return d + dt.timedelta(days=(5 - d.weekday()) % 7)

WEEKS = []
we = week_end(D(2026, 6, 7))
while we <= COHORT_END:
    row = {"we": we}
    for key in ("cases", "deaths"):
        a, _ = cum_at(key, we - dt.timedelta(days=7))
        b, _ = cum_at(key, we)
        row[key] = b - a
    WEEKS.append(row); we += dt.timedelta(days=7)

CASES = np.array([w["cases"] for w in WEEKS])
DEATHS = np.array([w["deaths"] for w in WEEKS])
LABELS = [str(w["we"]) for w in WEEKS]
print("weekly report-date flow (repaired):")
for L, c, d_ in zip(LABELS, CASES, DEATHS):
    print(f"  {L}  cases {c:7.1f}   deaths {d_:6.1f}   d:c {d_/c:.3f}")

# de-dumped variants: remove the identifiable one-day batch excess
# (cases: 2026-07-22 +298, 2026-08-09 +113, 2026-06-30 +38;
#  deaths: 2026-07-22 +204, 2026-08-09 +66, 2026-08-11 +38, 2026-07-06 +40)
DUMP_C = {D(2026, 6, 30): 38, D(2026, 7, 22): 298, D(2026, 8, 9): 113}
DUMP_D = {D(2026, 7, 6): 40, D(2026, 7, 22): 204, D(2026, 8, 9): 66, D(2026, 8, 11): 38}
def dedump(arr, dumps):
    out = arr.astype(float).copy()
    for d, ex in dumps.items():
        we_ = week_end(d)
        if str(we_) in LABELS:
            out[LABELS.index(str(we_))] -= ex
    return out
CASES_DD = dedump(CASES, DUMP_C)
DEATHS_DD = dedump(DEATHS, DUMP_D)

# ---------------------------------------------------------------- PMF machinery
def weekly_pmf(mu1, cv1, mu2, cv2, w2, r, jmax=8, lag=1.25):
    """q_j = P(an occurrence-week event is FIRST reported in report-week j).

    Onset days u = 0..6 within the week weighted by r^(u/7); the report closing
    week +j has data cut 6 + 7j - lag.
    """
    u = np.arange(7)
    wu = r ** (u / 7.0); wu = wu / wu.sum()
    def F(t):
        t = np.maximum(t, 0.0)
        a1, a2 = 1/cv1**2, 1/cv2**2
        return ((1-w2)*gamma_dist.cdf(t, a=a1, scale=mu1/a1)
                + w2*gamma_dist.cdf(t, a=a2, scale=mu2/a2))
    C = []
    for j in range(jmax + 1):
        cut = 6.0 + 7.0*j - lag
        C.append(float((wu * F(cut - u)).sum()))
    q = [C[0]] + [C[j] - C[j-1] for j in range(1, jmax+1)]
    return np.array(q), np.array(C)

R_CHOSEN = 0.955   # see section (d): minimax over the two CFR variants

SPEC_LAST = dict(cases=dict(mu1=7.2, cv1=0.65, mu2=23.5, cv2=0.50, w2=0.165),
                 deaths=dict(mu1=5.0, cv1=0.70, mu2=20.5, cv2=0.55, w2=0.42))
SPEC_NEW = dict(cases=dict(mu1=7.2, cv1=0.65, mu2=24.0, cv2=0.50, w2=0.170),
                deaths=dict(mu1=5.0, cv1=0.70, mu2=20.5, cv2=0.55, w2=0.41))

# ---------------------------------------------------------------- (a) convolution
print("\n" + "="*78)
print("(a) convolution fit — log-quadratic occurrence curve through the PMF")
print("="*78)

def fit_conv(flow, spec, window, r0=1.0, iters=25):
    """Fit N_w = exp(a + b w + c w^2) so that sum_j N_{w-j} q_j ~ flow_w over the
    last `window` weeks; iterate the PMF's internal r to self-consistency."""
    y = flow[-window:]
    n = len(y)
    r = r0
    for _ in range(iters):
        q, _ = weekly_pmf(spec["mu1"], spec["cv1"], spec["mu2"], spec["cv2"],
                          spec["w2"], r)
        # design: log N over an extended range so the convolution has history
        pad = len(q) - 1
        W = np.arange(-pad, n)
        X = np.vstack([np.ones_like(W), W, W**2]).T.astype(float)
        # non-linear LS on the 3 params by Gauss-Newton on log-space start
        theta = np.array([np.log(max(y.mean(), 1.0)), 0.0, 0.0])
        for _ in range(60):
            N = np.exp(X @ theta)
            pred = np.array([sum(N[pad + w - j] * q[j] for j in range(len(q)) if pad + w - j >= 0)
                             for w in range(n)])
            res = pred - y
            J = np.zeros((n, 3))
            for k in range(3):
                dN = N * X[:, k]
                J[:, k] = [sum(dN[pad + w - j] * q[j] for j in range(len(q)) if pad + w - j >= 0)
                           for w in range(n)]
            try:
                step = np.linalg.solve(J.T @ J + 1e-8*np.eye(3), J.T @ res)
            except np.linalg.LinAlgError:
                break
            theta = theta - step
            if np.max(np.abs(step)) < 1e-10:
                break
        N = np.exp(X @ theta)
        r_new = float(N[-1] / N[-2])
        if abs(r_new - r) < 1e-6:
            r = r_new; break
        r = 0.5*r + 0.5*r_new
    pred_last = sum(N[pad + (n-1) - j] * q[j] for j in range(len(q)) if pad + (n-1) - j >= 0)
    return r, float(N[-1]), float(y[-1] - pred_last)

print(f"{'fit':<42}{'window':>7}{'term. growth':>14}{'N_cur':>9}{'resid':>8}")
for name, flow, spec in (("cases, full series, full PMF", CASES, SPEC_NEW["cases"]),
                         ("cases, de-dumped, full PMF", CASES_DD, SPEC_NEW["cases"]),
                         ("deaths, full series, full PMF", DEATHS, SPEC_NEW["deaths"]),
                         ("deaths, de-dumped, full PMF", DEATHS_DD, SPEC_NEW["deaths"])):
    for m in (7, 9, 12):
        if m > len(flow):
            continue
        r, N, res = fit_conv(flow, spec, m)
        print(f"{name:<42}{m:>7}{r:>14.3f}{N:>9.0f}{res:>8.0f}")

# fast-component-only variants (delay = comp 1 alone)
print("\nfast-component-only variants (w2 = 0):")
for name, flow, spec in (("cases, de-dumped, fast only", CASES_DD, SPEC_NEW["cases"]),
                         ("deaths, de-dumped, fast only", DEATHS_DD, SPEC_NEW["deaths"])):
    s = dict(spec); s["w2"] = 0.0
    for m in (7, 9):
        r, N, res = fit_conv(flow, s, m)
        print(f"{name:<42}{m:>7}{r:>14.3f}{N:>9.0f}{res:>8.0f}")

# ---------------------------------------------------------------- (b) deconvolution
print("\n" + "="*78)
print("(b) non-negative Tikhonov deconvolution")
print("="*78)
def deconv(flow, spec, lam, r=1.0):
    q, _ = weekly_pmf(spec["mu1"], spec["cv1"], spec["mu2"], spec["cv2"], spec["w2"], r)
    n = len(flow); pad = len(q) - 1
    m = n + pad
    A = np.zeros((n, m))
    for w in range(n):
        for j in range(len(q)):
            i = pad + w - j
            if 0 <= i < m:
                A[w, i] = q[j]
    Dm = np.zeros((m - 2, m))
    for i in range(m - 2):
        Dm[i, i:i+3] = [1, -2, 1]
    # non-negative least squares on the Tikhonov-augmented system
    scale = float(np.mean(flow)) or 1.0
    Aa = np.vstack([A, np.sqrt(lam) * scale * Dm])
    ba = np.concatenate([flow, np.zeros(Dm.shape[0])])
    from scipy.optimize import nnls
    x, _ = nnls(Aa, ba, maxiter=20000)
    return x

for name, flow, spec in (("cases", CASES, SPEC_NEW["cases"]),
                         ("cases de-dumped", CASES_DD, SPEC_NEW["cases"]),
                         ("deaths", DEATHS, SPEC_NEW["deaths"]),
                         ("deaths de-dumped", DEATHS_DD, SPEC_NEW["deaths"])):
    out = []
    for lam in (0.001, 0.01, 0.05, 0.15):
        x = deconv(flow, spec, lam)
        out.append((lam, x[-1]/max(x[-2], 1e-9), x[-1]))
    print(f"  {name:<18}" + "   ".join(f"lam={l:<5g} r={r:.2f} N={N:.0f}" for l, r, N in out))

# ---------------------------------------------------------------- (c) regression
print("\n" + "="*78)
print("(c) log-linear regression on daily per-day increments")
print("="*78)
def perday(key, a, b):
    pts = [(d, REP[d][key]) for d in sorted(REP) if REP[d][key] is not None]
    out = {}
    for i in range(1, len(pts)):
        d0, v0 = pts[i-1]; d1, v1 = pts[i]
        g = (d1 - d0).days
        for k in range(1, g+1):
            dd = d0 + dt.timedelta(days=k)
            if a <= dd <= b:
                out[dd] = (v1 - v0)/g
    return sorted(out.items())

for key in ("cases", "deaths"):
    line = []
    for span in (21, 28, 35):
        pts = perday(key, COHORT_END - dt.timedelta(days=span-1), COHORT_END)
        x = np.array([(d - pts[0][0]).days for d, _ in pts], float)
        y = np.log(np.maximum([v for _, v in pts], 1e-6))
        b = np.polyfit(x, y, 1)[0]
        line.append(f"{span}d: {np.exp(7*b):.3f}")
    print(f"  {key:<8}weekly growth from daily slope — " + "   ".join(line))

# ---------------------------------------------------------------- (d) CFR triangulation
print("\n" + "="*78)
print("(d) CFR triangulation for r")
print("="*78)
# in-repo anchors.  rho_c / rho_d come from the SAME-DATE permanent-undercount
# output forecasts/underreporting/2026-09-01_full.csv (quantity=reporting_rate,
# DRC anchor 2026-08-28).  p_bench and p_obs are carried from
# reasoning/2026-08-25_underreporting-full.md (no 2026-09-01 write-up exists).
P_BENCH = 0.400      # pooled CFR of the two prior Bundibugyo-virus outbreaks
P_OBS = 0.513        # delay-adjusted CFR among ascertained cases (90% .425-.600)
RHO_C, RHO_D = 0.600, 0.754
TAU = 9.0/7.0        # onset->death ~9 d (WHO Ebola Response Team 2014)

def Mfac(spec, r):
    q, _ = weekly_pmf(spec["mu1"], spec["cv1"], spec["mu2"], spec["cv2"], spec["w2"], r)
    j = np.arange(len(q))
    return float((q * r**(-j.astype(float))).sum())

variants = {
    "current week (508.5 c / 269 d)": (WEEKS[-1]["cases"], WEEKS[-1]["deaths"]),
    "current week, de-dumped": (CASES_DD[-1], DEATHS_DD[-1]),
    "4-week pooled (08-08..08-29)": (CASES[-4:].sum(), DEATHS[-4:].sum()),
    "lower case bracket (431)": (431.0, 269.0),
    "upper case bracket (586)": (586.0, 269.0),
}
print(f"{'variant':<34}{'reported d:c':>13}{'best r':>9}{'gap':>9}")
best_rs = {}
for name, (c, d_) in variants.items():
    grid = np.arange(0.80, 1.201, 0.005)
    gaps = []
    for r in grid:
        Mc = Mfac(SPEC_NEW["cases"], r); Md = Mfac(SPEC_NEW["deaths"], r)
        nc = c / Mc / RHO_C
        nd = d_ / Md / RHO_D
        gaps.append(abs(nd/nc - P_BENCH * r**(-TAU)))
    i = int(np.argmin(gaps))
    best_rs[name] = grid[i]
    print(f"{name:<34}{d_/c:>13.4f}{grid[i]:>9.3f}{gaps[i]/(P_BENCH):>8.2%}")

print("\nPMF-INDEPENDENT residual at r = 1 exactly:  (d:c)·(rho_c/rho_d)/p_bench − 1")
for name, (c, d_) in variants.items():
    print(f"  {name:<34}{(d_/c)*(RHO_C/RHO_D)/P_BENCH - 1:+.1%}")

grid = np.arange(0.85, 1.101, 0.001)
worst = []
for r in grid:
    Mc = Mfac(SPEC_NEW["cases"], r); Md = Mfac(SPEC_NEW["deaths"], r)
    g = []
    for name in ("current week (508.5 c / 269 d)", "4-week pooled (08-08..08-29)"):
        c, d_ = variants[name]
        g.append(abs((d_/Md/RHO_D)/(c/Mc/RHO_C) - P_BENCH*r**(-TAU))/P_BENCH)
    worst.append(max(g))
r_joint = float(grid[int(np.argmin(worst))])
print(f"\nMINIMAX r over the current-week and 4-week-pooled variants: r = {r_joint:.3f}"
      f"  (worst residual {min(worst):.2%})")

print("\nresidual gap (as a % of p_bench) across a grid of r, for the two main variants:")
print(f"{'r':>6}" + "".join(f"{n:>22}" for n in ("current week", "4-week pooled")))
for r in (0.88, 0.90, 0.92, 0.94, 0.96, 0.97, 0.98, 1.00, 1.02):
    Mc = Mfac(SPEC_NEW["cases"], r); Md = Mfac(SPEC_NEW["deaths"], r)
    line = f"{r:>6.2f}"
    for name in ("current week (508.5 c / 269 d)", "4-week pooled (08-08..08-29)"):
        c, d_ = variants[name]
        nc = c / Mc / RHO_C; nd = d_ / Md / RHO_D
        line += f"{abs(nd/nc - P_BENCH*r**(-TAU))/P_BENCH:>21.2%} "
    print(line)

# ---------------------------------------------------------------- (e) sensitivity
print("\n" + "="*78)
print("(e) sensitivity of C_k and implied counts to r")
print("="*78)
print(f"{'r':>6}{'C0 c':>8}{'C1 c':>8}{'C0 d':>8}{'C1 d':>8}{'M_c':>8}{'M_d':>8}"
      f"{'Ntrue c':>10}{'Ntrue d':>10}")
Rc, Rd = WEEKS[-1]["cases"], WEEKS[-1]["deaths"]
for r in (0.85, 0.90, 0.95, R_CHOSEN, 1.00, 1.05):
    qc, Cc = weekly_pmf(**SPEC_NEW["cases"], r=r)
    qd, Cd = weekly_pmf(**SPEC_NEW["deaths"], r=r)
    Mc, Md = Mfac(SPEC_NEW["cases"], r), Mfac(SPEC_NEW["deaths"], r)
    print(f"{r:>6.2f}{Cc[0]*RHO_C:>8.3f}{Cc[1]*RHO_C:>8.3f}{Cd[0]*RHO_D:>8.3f}"
          f"{Cd[1]*RHO_D:>8.3f}{Mc:>8.3f}{Md:>8.3f}"
          f"{Rc/Mc/RHO_C:>10.0f}{Rd/Md/RHO_D:>10.0f}")
print("\nsensitivity to the cohort-week CASE total (closing boundary interpolated):")
for R in (431, 470, 508.5, 545, 586):
    r = R_CHOSEN
    Mc = Mfac(SPEC_NEW["cases"], r)
    print(f"  R_W = {R:>6.1f}  ->  N_true(cases) ~ {R/Mc/RHO_C:>6.0f}"
          f"   (C_k unchanged: the completion rescales the cohort, not its delay profile)")

# ---------------------------------------------------------------- (f) smoothness
print("\n" + "="*78)
print("(f) smoothness: GENUINE single-day observations vs smeared multi-day gaps")
print("="*78)
for key in ("cases", "deaths"):
    print(f"\n{key}:")
    for wend in (D(2026, 8, 8), D(2026, 8, 15), D(2026, 8, 22), COHORT_END):
        pts = [(d, REP[d][key]) for d in sorted(REP) if REP[d][key] is not None
               and wend - dt.timedelta(days=8) <= d <= wend]
        gen = []
        for i in range(1, len(pts)):
            if (pts[i][0] - pts[i-1][0]).days == 1 and pts[i][0] > wend - dt.timedelta(days=7):
                gen.append(pts[i][1] - pts[i-1][1])
        if len(gen) >= 2:
            m = float(np.mean(gen)); s = float(np.std(gen, ddof=1))
            print(f"  week ending {wend}: n_genuine={len(gen)}/7  mean {m:.1f}  sd {s:.1f}"
                  f"  CV {s/m:.3f}   values {gen}")
        else:
            print(f"  week ending {wend}: n_genuine={len(gen)}/7 — TOO FEW for a CV"
                  f"   values {gen}")

# ---------------------------------------------------------------- (g) PMF printout
print("\n" + "="*78)
print("(g) resulting weekly PMF q_j (central parameters), new vs 2026-08-25")
print("="*78)
R_NEW, R_LAST = R_CHOSEN, 0.97
for metric in ("cases", "deaths"):
    qn, Cn = weekly_pmf(**SPEC_NEW[metric], r=R_NEW)
    ql, Cl = weekly_pmf(**SPEC_LAST[metric], r=R_LAST)
    md_n = (1-SPEC_NEW[metric]["w2"])*SPEC_NEW[metric]["mu1"] + SPEC_NEW[metric]["w2"]*SPEC_NEW[metric]["mu2"]
    md_l = (1-SPEC_LAST[metric]["w2"])*SPEC_LAST[metric]["mu1"] + SPEC_LAST[metric]["w2"]*SPEC_LAST[metric]["mu2"]
    print(f"\nDRC {metric}:")
    print("  j          " + "".join(f"{j:>8}" for j in range(6)))
    print(f"  q_j new    " + "".join(f"{qn[j]:>8.3f}" for j in range(6))
          + f"   mean delay {md_n:.1f} d")
    print(f"  q_j 08-25  " + "".join(f"{ql[j]:>8.3f}" for j in range(6))
          + f"   mean delay {md_l:.1f} d")
    print(f"  q_3+ new {qn[3:].sum():.3f}   q_3+ 08-25 {ql[3:].sum():.3f}")
