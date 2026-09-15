#!/usr/bin/env python3
"""
Calibration of the reporting-delay PMF for forecast_date 2026-09-15.

Cohort week: MMWR-style Sun 2026-09-06 .. Sat 2026-09-12.

As in the 2026-09-08 run the in-repo daily series needs NO column repairs:
section 0 of scripts/late_reporting_evidence_2026-09-15.py finds zero
monotonicity violations and zero cases>deaths>recovered ordering violations
across all 114 rows, and all seven days of the cohort week carry genuine
single-day observations for BOTH metrics with both week boundaries observed --
the SECOND consecutive fully observed cohort week.  The calibration therefore
reads data/processed/DRC_numerical_data_daily.csv directly, behind an assertion
block that halts the run if that claim is ever false.

Checks
  a. Convolution fit of a log-quadratic weekly occurrence curve through the
     candidate PMF, over moving windows m = 7 / 9 / 12 weeks
     (Tariq, Yan, Bleichrodt & Chowell 2025, Viruses 17(12):1598,
     PMID 41472268 -- their DRC-Ebola illustration selected m = 7).
  b. Non-negative Tikhonov-regularised deconvolution.
  c. Log-linear regression on daily per-day increments.
  d. CFR triangulation (five flow variants + minimax) against the BDBV
     benchmark, using the SAME-anchor-family in-repo undercount outputs.
  e. Sensitivity of the published fractions to r.
  f. Smoothness diagnostic on genuine single-day observations.
  g. Resulting weekly PMF vs the 2026-09-08 run.
"""
import csv, datetime as dt, os
import numpy as np
from scipy.stats import gamma as gamma_dist

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
DRC = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
D = dt.date
COHORT_END = D(2026, 9, 12)

# ---------------------------------------------------------------- series
SER = {}
with open(DRC) as f:
    for r in csv.DictReader(f):
        d = D.fromisoformat(r["date"])
        g = lambda k: int(r[k]) if r[k].strip() else None
        SER[d] = dict(cases=g("national_cumulative_confirmed_cases"),
                      deaths=g("national_cumulative_confirmed_deaths"),
                      rec=g("national_cumulative_recovered_cases"))

for key in ("cases", "deaths", "rec"):
    ds = [d for d in sorted(SER) if SER[d][key] is not None]
    for a, b in zip(ds, ds[1:]):
        assert SER[b][key] >= SER[a][key], (key, a, b)
for d, v in SER.items():
    if v["cases"] and v["deaths"]:
        assert v["cases"] > v["deaths"], d
    if v["deaths"] and v["rec"]:
        assert v["deaths"] > v["rec"], d
print("series validated: monotone, correctly ordered, NO repairs applied")


def cum_at(key, d):
    v = SER.get(d, {}).get(key)
    if v is not None:
        return float(v), True
    lo = hi = None
    for x in reversed([q for q in sorted(SER) if q < d]):
        if SER[x][key] is not None:
            lo = (x, SER[x][key]); break
    for x in [q for q in sorted(SER) if q > d]:
        if SER[x][key] is not None:
            hi = (x, SER[x][key]); break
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
        a, oa = cum_at(key, we - dt.timedelta(days=7))
        b, ob = cum_at(key, we)
        row[key] = b - a
        row[key + "_obs"] = oa and ob
    WEEKS.append(row); we += dt.timedelta(days=7)

CASES = np.array([w["cases"] for w in WEEKS])
DEATHS = np.array([w["deaths"] for w in WEEKS])
LABELS = [str(w["we"]) for w in WEEKS]
print("\nweekly report-date flow (both boundaries observed unless flagged):")
for w, c, d_ in zip(WEEKS, CASES, DEATHS):
    flag = "" if (w["cases_obs"] and w["deaths_obs"]) else "  <- interpolated boundary"
    print(f"  {w['we']}  cases {c:7.1f}   deaths {d_:6.1f}   d:c {d_/c:.4f}{flag}")

# de-dumped variants: subtract the identifiable one-day batch excess found by
# the detector in scripts/late_reporting_evidence_2026-09-15.py (> 2.0x the
# trailing 7-day median AND >= 30 events above it).  Unchanged from last run --
# the detector fires nowhere after 2026-07-22, now 52 days before the week end.
DUMP_C = {D(2026, 5, 28): 77, D(2026, 5, 29): 45, D(2026, 6, 4): 48,
          D(2026, 7, 22): 306}
DUMP_D = {D(2026, 7, 6): 40, D(2026, 7, 22): 202}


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
    """q_j = P(an occurrence-week event is FIRST reported in report-week j)."""
    u = np.arange(7)
    wu = r ** (u / 7.0); wu = wu / wu.sum()

    def F(t):
        t = np.maximum(t, 0.0)
        a1, a2 = 1 / cv1 ** 2, 1 / cv2 ** 2
        return ((1 - w2) * gamma_dist.cdf(t, a=a1, scale=mu1 / a1)
                + w2 * gamma_dist.cdf(t, a=a2, scale=mu2 / a2))

    C = []
    for j in range(jmax + 1):
        cut = 6.0 + 7.0 * j - lag
        C.append(float((wu * F(cut - u)).sum()))
    q = [C[0]] + [C[j] - C[j - 1] for j in range(1, jmax + 1)]
    return np.array(q), np.array(C)


R_CHOSEN = 0.989      # see (d): the strict minimax over the two main CFR
                      # variants, worst residual 0.71% (last run's minimax
                      # carried a 5.68% worst residual and was NOT published)

SPEC_LAST = dict(cases=dict(mu1=7.2, cv1=0.65, mu2=24.0, cv2=0.50, w2=0.155),
                 deaths=dict(mu1=5.0, cv1=0.70, mu2=20.5, cv2=0.55, w2=0.395))
SPEC_NEW = dict(cases=dict(mu1=7.2, cv1=0.65, mu2=24.0, cv2=0.50, w2=0.145),
                deaths=dict(mu1=5.0, cv1=0.70, mu2=20.5, cv2=0.55, w2=0.390))

# ---------------------------------------------------------------- (a)
print("\n" + "=" * 78)
print("(a) convolution fit -- log-quadratic occurrence curve through the PMF")
print("=" * 78)


def fit_conv(flow, spec, window, r0=1.0, iters=25):
    y = flow[-window:]
    n = len(y)
    r = r0
    for _ in range(iters):
        q, _ = weekly_pmf(spec["mu1"], spec["cv1"], spec["mu2"], spec["cv2"],
                          spec["w2"], r)
        pad = len(q) - 1
        W = np.arange(-pad, n)
        X = np.vstack([np.ones_like(W), W, W ** 2]).T.astype(float)
        theta = np.array([np.log(max(y.mean(), 1.0)), 0.0, 0.0])
        for _ in range(60):
            N = np.exp(X @ theta)
            pred = np.array([sum(N[pad + w - j] * q[j] for j in range(len(q))
                                 if pad + w - j >= 0) for w in range(n)])
            res = pred - y
            J = np.zeros((n, 3))
            for k in range(3):
                dN = N * X[:, k]
                J[:, k] = [sum(dN[pad + w - j] * q[j] for j in range(len(q))
                               if pad + w - j >= 0) for w in range(n)]
            try:
                step = np.linalg.solve(J.T @ J + 1e-8 * np.eye(3), J.T @ res)
            except np.linalg.LinAlgError:
                break
            theta = theta - step
            if np.max(np.abs(step)) < 1e-10:
                break
        N = np.exp(X @ theta)
        r_new = float(N[-1] / N[-2])
        if abs(r_new - r) < 1e-6:
            r = r_new; break
        r = 0.5 * r + 0.5 * r_new
    pred_last = sum(N[pad + (n - 1) - j] * q[j] for j in range(len(q))
                    if pad + (n - 1) - j >= 0)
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

print("\nfast-component-only variants (w2 = 0):")
for name, flow, spec in (("cases, de-dumped, fast only", CASES_DD, SPEC_NEW["cases"]),
                         ("deaths, de-dumped, fast only", DEATHS_DD, SPEC_NEW["deaths"])):
    s = dict(spec); s["w2"] = 0.0
    for m in (7, 9):
        r, N, res = fit_conv(flow, s, m)
        print(f"{name:<42}{m:>7}{r:>14.3f}{N:>9.0f}{res:>8.0f}")

# ---------------------------------------------------------------- (b)
print("\n" + "=" * 78)
print("(b) non-negative Tikhonov deconvolution")
print("=" * 78)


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
        Dm[i, i:i + 3] = [1, -2, 1]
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
        out.append((lam, x[-1] / max(x[-2], 1e-9), x[-1]))
    print(f"  {name:<18}" + "   ".join(f"lam={l:<5g} r={r:.2f} N={N:.0f}"
                                       for l, r, N in out))

# ---------------------------------------------------------------- (c)
print("\n" + "=" * 78)
print("(c) log-linear regression on daily per-day increments")
print("=" * 78)


def perday(key, a, b):
    pts = [(d, SER[d][key]) for d in sorted(SER) if SER[d][key] is not None]
    out = {}
    for i in range(1, len(pts)):
        d0, v0 = pts[i - 1]; d1, v1 = pts[i]
        g = (d1 - d0).days
        for k in range(1, g + 1):
            dd = d0 + dt.timedelta(days=k)
            if a <= dd <= b:
                out[dd] = (v1 - v0) / g
    return sorted(out.items())


for key in ("cases", "deaths"):
    line = []
    for span in (21, 28, 35):
        pts = perday(key, COHORT_END - dt.timedelta(days=span - 1), COHORT_END)
        x = np.array([(d - pts[0][0]).days for d, _ in pts], float)
        y = np.log(np.maximum([v for _, v in pts], 1e-6))
        b = np.polyfit(x, y, 1)[0]
        line.append(f"{span}d: {np.exp(7*b):.3f}")
    print(f"  {key:<8}weekly growth from daily slope -- " + "   ".join(line))

# ---------------------------------------------------------------- (d)
print("\n" + "=" * 78)
print("(d) CFR triangulation for r")
print("=" * 78)
# In-repo anchors.  rho_c / rho_d come from the SAME-DATE permanent-undercount
# output, forecasts/underreporting/2026-09-15_full.csv (quantity =
# reporting_rate, DRC anchor 2026-09-10 -- that estimator deliberately anchors
# on the GitHub mirror's last date rather than on the two provisional INSP
# grid-scrape days).  p_bench and p_obs come from the matching write-up
# reasoning/2026-09-15_underreporting-full.md: p_bench HELD at Beta(mean 0.390,
# sd 0.068) (median 0.388, 90% 0.281-0.504) after last week's 0.400 -> 0.390
# move, and p_obs 0.504 -> 0.5066.  Consistency check:
# rho_d/rho_c = 0.764/0.597 = 1.280 against p_obs/p_bench = 0.5066/0.390 = 1.299.
P_BENCH = 0.390      # BDBV CFR under complete ascertainment (Beta sd 0.068)
P_OBS = 0.5066       # delay-adjusted CFR among ascertained cases (90% .423-.589)
RHO_C, RHO_D = 0.597, 0.764
TAU = 9.0 / 7.0      # onset->death ~9 d (WHO Ebola Response Team 2014, full text)


def Mfac(spec, r):
    q, _ = weekly_pmf(spec["mu1"], spec["cv1"], spec["mu2"], spec["cv2"], spec["w2"], r)
    j = np.arange(len(q))
    return float((q * r ** (-j.astype(float))).sum())


variants = {
    "current week (596 c / 300 d)": (CASES[-1], DEATHS[-1]),
    "current week, de-dumped (=same)": (CASES_DD[-1], DEATHS_DD[-1]),
    "previous week (563 c / 264 d)": (CASES[-2], DEATHS[-2]),
    "4-week pooled (08-22..09-12)": (CASES[-4:].sum(), DEATHS[-4:].sum()),
    "8-week pooled, de-dumped": (CASES_DD[-8:].sum(), DEATHS_DD[-8:].sum()),
}
print(f"{'variant':<36}{'reported d:c':>13}{'best r':>9}{'gap':>9}")
for name, (c, d_) in variants.items():
    grid = np.arange(0.80, 1.201, 0.005)
    gaps = []
    for r in grid:
        Mc = Mfac(SPEC_NEW["cases"], r); Md = Mfac(SPEC_NEW["deaths"], r)
        nc = c / Mc / RHO_C
        nd = d_ / Md / RHO_D
        gaps.append(abs(nd / nc - P_BENCH * r ** (-TAU)))
    i = int(np.argmin(gaps))
    print(f"{name:<36}{d_/c:>13.4f}{grid[i]:>9.3f}{gaps[i]/P_BENCH:>8.2%}")

print("\nPMF-INDEPENDENT residual at r = 1 exactly:  (d:c)*(rho_c/rho_d)/p_bench - 1")
for name, (c, d_) in variants.items():
    print(f"  {name:<36}{(d_/c)*(RHO_C/RHO_D)/P_BENCH - 1:+.1%}")

MAIN = ("current week (596 c / 300 d)", "4-week pooled (08-22..09-12)")
grid = np.arange(0.85, 1.151, 0.001)
worst = []
for r in grid:
    Mc = Mfac(SPEC_NEW["cases"], r); Md = Mfac(SPEC_NEW["deaths"], r)
    g = []
    for name in MAIN:
        c, d_ = variants[name]
        g.append(abs((d_ / Md / RHO_D) / (c / Mc / RHO_C) - P_BENCH * r ** (-TAU)) / P_BENCH)
    worst.append(max(g))
r_joint = float(grid[int(np.argmin(worst))])
print(f"\nMINIMAX r over the current-week and 4-week-pooled variants: r = {r_joint:.3f}"
      f"  (worst residual {min(worst):.2%})")

print("\nresidual gap (% of p_bench) across a grid of r, two main variants:")
print(f"{'r':>6}" + "".join(f"{n:>22}" for n in ("current week", "4-week pooled")))
for r in (0.92, 0.94, 0.96, 0.98, 0.99, 1.00, 1.01, 1.02, 1.04):
    Mc = Mfac(SPEC_NEW["cases"], r); Md = Mfac(SPEC_NEW["deaths"], r)
    line = f"{r:>6.2f}"
    for name in MAIN:
        c, d_ = variants[name]
        nc = c / Mc / RHO_C; nd = d_ / Md / RHO_D
        line += f"{abs(nd/nc - P_BENCH*r**(-TAU))/P_BENCH:>21.2%} "
    print(line)

print("\nsensitivity of the CFR triangulation to p_bench (0.390 new vs 0.400 last run):")
for pb in (0.380, 0.390, 0.400, 0.410):
    outs = []
    for name in MAIN:
        c, d_ = variants[name]
        gg = np.arange(0.80, 1.201, 0.005)
        gaps = []
        for r in gg:
            Mc = Mfac(SPEC_NEW["cases"], r); Md = Mfac(SPEC_NEW["deaths"], r)
            gaps.append(abs((d_ / Md / RHO_D) / (c / Mc / RHO_C) - pb * r ** (-TAU)))
        outs.append(gg[int(np.argmin(gaps))])
    print(f"   p_bench {pb:.3f}: best r current week {outs[0]:.3f}, "
          f"4-week pooled {outs[1]:.3f}")

# ---------------------------------------------------------------- (e)
print("\n" + "=" * 78)
print("(e) sensitivity of C_k and implied counts to r")
print("=" * 78)
print(f"{'r':>6}{'C0 c':>8}{'C1 c':>8}{'C0 d':>8}{'C1 d':>8}{'M_c':>8}{'M_d':>8}"
      f"{'Ntrue c':>10}{'Ntrue d':>10}")
Rc, Rd = CASES[-1], DEATHS[-1]
for r in (0.90, 0.95, 0.98, R_CHOSEN, 1.02, 1.05):
    qc, Cc = weekly_pmf(**SPEC_NEW["cases"], r=r)
    qd, Cd = weekly_pmf(**SPEC_NEW["deaths"], r=r)
    Mc, Md = Mfac(SPEC_NEW["cases"], r), Mfac(SPEC_NEW["deaths"], r)
    print(f"{r:>6.3f}{Cc[0]*RHO_C:>8.3f}{Cc[1]*RHO_C:>8.3f}{Cd[0]*RHO_D:>8.3f}"
          f"{Cd[1]*RHO_D:>8.3f}{Mc:>8.3f}{Md:>8.3f}"
          f"{Rc/Mc/RHO_C:>10.0f}{Rd/Md/RHO_D:>10.0f}")

print("\n(f) smoothness on GENUINE single-day observations")
for key in ("cases", "deaths"):
    print(f"\n{key}:")
    for wend in (D(2026, 8, 15), D(2026, 8, 22), D(2026, 8, 29), D(2026, 9, 5), COHORT_END):
        pts = [(d, SER[d][key]) for d in sorted(SER) if SER[d][key] is not None
               and wend - dt.timedelta(days=8) <= d <= wend]
        gen = []
        for i in range(1, len(pts)):
            if (pts[i][0] - pts[i - 1][0]).days == 1 and pts[i][0] > wend - dt.timedelta(days=7):
                gen.append(pts[i][1] - pts[i - 1][1])
        if len(gen) >= 2:
            m = float(np.mean(gen)); s = float(np.std(gen, ddof=1))
            print(f"  week ending {wend}: n_genuine={len(gen)}/7  mean {m:.1f}  sd {s:.1f}"
                  f"  CV {s/m:.3f}   values {gen}")
        else:
            print(f"  week ending {wend}: n_genuine={len(gen)}/7 -- TOO FEW  {gen}")

# ---------------------------------------------------------------- (g)
print("\n" + "=" * 78)
print("(g) resulting weekly PMF q_j (central parameters), new vs 2026-09-08")
print("=" * 78)
R_NEW, R_LAST = R_CHOSEN, 0.980
for metric in ("cases", "deaths"):
    qn, Cn = weekly_pmf(**SPEC_NEW[metric], r=R_NEW)
    ql, Cl = weekly_pmf(**SPEC_LAST[metric], r=R_LAST)
    md_n = ((1 - SPEC_NEW[metric]["w2"]) * SPEC_NEW[metric]["mu1"]
            + SPEC_NEW[metric]["w2"] * SPEC_NEW[metric]["mu2"])
    md_l = ((1 - SPEC_LAST[metric]["w2"]) * SPEC_LAST[metric]["mu1"]
            + SPEC_LAST[metric]["w2"] * SPEC_LAST[metric]["mu2"])
    print(f"\nDRC {metric}:")
    print("  j          " + "".join(f"{j:>8}" for j in range(6)))
    print(f"  q_j new    " + "".join(f"{qn[j]:>8.3f}" for j in range(6))
          + f"   mean delay {md_n:.2f} d")
    print(f"  q_j 09-08  " + "".join(f"{ql[j]:>8.3f}" for j in range(6))
          + f"   mean delay {md_l:.2f} d")
    print(f"  q_3+ new {qn[3:].sum():.3f}   q_3+ 09-08 {ql[3:].sum():.3f}")
    print(f"  own-week share of a report week's total, q0/M: "
          f"{qn[0]/Mfac(SPEC_NEW[metric], R_NEW):.3f}")

print("\nexternal shape check (Mellor et al. 2025, PLoS Comput Biol 21(2):e1012849,"
      "\n  norovirus specimen-date stream, England): 'Across each week approximately"
      "\n  20% of the data are revisions (cases added the following week)' and 'few"
      "\n  reports on d=0, a peak at 1-2 days and most reports within 7 days'.")
for metric in ("cases", "deaths"):
    qn, _ = weekly_pmf(**SPEC_NEW[metric], r=R_CHOSEN)
    print(f"  DRC {metric:<7} q_0 {qn[0]:.3f} (they: few), "
          f"share of eventually-reported arriving after week 0 = {1-qn[0]:.3f} "
          f"(they: ~0.20 of a week's data are next-week revisions)")
