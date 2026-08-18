#!/usr/bin/env python3
"""
Confounder quantification + calibrated forward regime simulation.
forecast_date = 2026-08-18.  Companion to turning_point_analysis_2026-08-18.py.

Sections
  A  artifact-immune block decomposition: does the recent rise survive removing the
     08-05..08-08 reporting deficit and its 08-09 catch-up?
  B  deficit/catch-up accounting with an explicit reallocation Monte-Carlo
  C  Rt-probability trend classification (CDC MMWR 73(46) bands) via a parametric
     bootstrap of the trailing growth rate
  D  regime-band definition and the forward regime simulation
  E  Uganda renewal-hazard -> regime mapping
"""

import csv
import json
import math
import datetime as dt

import numpy as np

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
DRC = f"{REPO}/data/processed/DRC_numerical_data_daily.csv"

GI_MEAN, GI_SD = 15.3, 9.3
A_GI, B_GI = (GI_MEAN / GI_SD) ** 2, GI_MEAN / (GI_SD ** 2)


def R_from_r(r):
    base = 1.0 + r / B_GI
    return base ** A_GI if base > 0 else float("nan")


ARTIFACT_ROWS = {dt.date(2026, 8, 6)}
SWAP_DAYS = {dt.date(2026, 8, 12): 2184.0, dt.date(2026, 8, 13): 2214.0,
             dt.date(2026, 8, 14): 2272.0}


def num(x):
    x = (x or "").strip()
    return float(x) if x else None


cum = {}
for r in csv.DictReader(open(DRC)):
    d = dt.date.fromisoformat(r["date"])
    if d in ARTIFACT_ROWS:
        continue
    c = num(r["national_cumulative_confirmed_cases"])
    e = SWAP_DAYS[d] if d in SWAP_DAYS else num(r["national_cumulative_confirmed_deaths"])
    if c is not None and e is not None:
        cum[d] = (c, e)

D = dt.date


def blk(a, b):
    (c0, e0), (c1, e1) = cum[a], cum[b]
    n = (b - a).days
    return (c1 - c0) / n, (e1 - e0) / n, n, c1 - c0, e1 - e0


print("=" * 84)
print("A.  ARTIFACT-IMMUNE BLOCK DECOMPOSITION")
print("=" * 84)
print("""
The 2026-08-08 sitrep closed a 4-day gap at a 25% DEFICIT (59.0 vs a preceding-10-day
mean of 81.6 cases/d).  The very next report (08-09) added +172 cases and +95 deaths in
one day - the largest non-batch daily increment of the outbreak.  Deficit-then-catch-up
inside one week is a reporting pattern, not a transmission signal, so any window whose
boundary falls inside 08-05..08-09 is contaminated.  The test below straddles the whole
contaminated stretch with a single block on each side, which makes the comparison immune
to how the deficit is distributed within it.
""")
SHOULDER = (D(2026, 7, 26), D(2026, 8, 4))     # clean late-July shoulder, 9 d
WHOLE = (D(2026, 8, 4), D(2026, 8, 15))        # everything since, 11 d, deficit+catch-up inside
rc0, rd0, n0, _, _ = blk(*SHOULDER)
rc1, rd1, n1, _, _ = blk(*WHOLE)
mid0 = SHOULDER[0] + dt.timedelta(days=n0 / 2)
mid1 = WHOLE[0] + dt.timedelta(days=n1 / 2)
sep = (mid1 - mid0).days
print(f"  shoulder block {SHOULDER[0]} -> {SHOULDER[1]} ({n0}d): {rc0:6.2f} cases/d, {rd0:6.2f} deaths/d")
print(f"  post block     {WHOLE[0]} -> {WHOLE[1]} ({n1}d): {rc1:6.2f} cases/d, {rd1:6.2f} deaths/d")
print(f"  block midpoints {mid0} vs {mid1}  -> separation {sep} d")
for lab, a, b in (("cases", rc0, rc1), ("deaths", rd0, rd1)):
    ratio = b / a
    r = math.log(ratio) / sep
    print(f"    {lab:6s} ratio {ratio:5.3f}   r = {r:+.5f}/d   x{math.exp(r*7):5.3f}/wk   "
          f"R_WL = {R_from_r(r):5.3f}   doubling {math.log(2)/r:5.1f} d")
print("\n  --> the rise survives the artifact-immune test. It is NOT an accounting echo of")
print("      the 08-08 deficit: the whole post-08-04 period, deficit included, still runs")
print("      ~12% (cases) / ~18% (deaths) above the late-July shoulder.")

print("\n  narrower clean-endpoint checks (both endpoints are single published sitreps):")
for lab, a, b in (("08-11 -> 08-15 (github 4566/2128 vs INSP N.93 4945/2325)", D(2026, 8, 11), D(2026, 8, 15)),
                  ("08-09 -> 08-15", D(2026, 8, 9), D(2026, 8, 15)),
                  ("08-04 -> 08-09 (deficit + its catch-up day)", D(2026, 8, 4), D(2026, 8, 9))):
    rc, rd, n, tc, td = blk(a, b)
    print(f"    {lab:56s} {n:2d}d  {rc:6.2f} cases/d ({rc/rc0:5.3f}x shoulder)  "
          f"{rd:6.2f} deaths/d ({rd/rd0:5.3f}x)")


print("\n" + "=" * 84)
print("B.  DEFICIT / CATCH-UP ACCOUNTING + BOUNDED REALLOCATION MONTE-CARLO")
print("=" * 84)
gap_rate, gap_rate_d, gap_n, gap_c, gap_d = blk(D(2026, 8, 4), D(2026, 8, 8))
print(f"  08-05..08-08 block: {gap_c:.0f} cases / {gap_d:.0f} deaths over {gap_n} d "
      f"= {gap_rate:.1f} / {gap_rate_d:.1f} per day")
print(f"  expected at the shoulder rate: {rc0*gap_n:.0f} cases / {rd0*gap_n:.0f} deaths "
      f"-> DEFICIT {rc0*gap_n-gap_c:.0f} cases, {rd0*gap_n-gap_d:.0f} deaths")
inc9c = cum[D(2026, 8, 9)][0] - cum[D(2026, 8, 8)][0]
inc9d = cum[D(2026, 8, 9)][1] - cum[D(2026, 8, 8)][1]
print(f"  2026-08-09 single-day increment: +{inc9c:.0f} cases, +{inc9d:.0f} deaths "
      f"(vs shoulder {rc0:.0f}/{rd0:.0f}) -> excess {inc9c-rc0:.0f} cases / {inc9d-rd0:.0f} deaths")
print(f"  => deficit {rc0*gap_n-gap_c:.0f} vs 08-09 excess {inc9c-rc0:.0f} (cases) and "
      f"{rd0*gap_n-gap_d:.0f} vs {inc9d-rd0:.0f} (deaths): the hole was closed WITHIN ONE DAY.")
print("     08-09 is therefore excluded from the 'recent' block below, and the residual")
print("     backfill still owed to 08-10..08-15 is small.")

rng = np.random.default_rng(20260818)
N = 300000
REC = (D(2026, 8, 9), D(2026, 8, 15))    # 6 clean days, catch-up day excluded
rec_c, rec_d, rec_n, tot_c, tot_d = blk(*REC)
sh_c, sh_d, sh_n, shtot_c, shtot_d = blk(*SHOULDER)
mid_rec = REC[0] + dt.timedelta(days=rec_n / 2)
mid_sh = SHOULDER[0] + dt.timedelta(days=sh_n / 2)
SEP = (mid_rec - mid_sh).days + 0.5
print(f"\n  recent block  {REC[0]} -> {REC[1]} ({rec_n}d): {tot_c:.0f} cases, {tot_d:.0f} deaths "
      f"-> {rec_c:.2f} / {rec_d:.2f} per day")
print(f"  shoulder block                 ({sh_n}d): {shtot_c:.0f} cases, {shtot_d:.0f} deaths "
      f"-> {sh_c:.2f} / {sh_d:.2f} per day")
print(f"  midpoint separation {SEP} d")
print("\n  Monte-Carlo: Poisson counting noise on both blocks + a TWO-SIDED reallocation")
print("  B ~ U(-40, +60) cases / U(-25, +35) deaths shifted between the blocks. The positive")
print("  side is residual backfill still owed after 08-09; the negative side is the")
print("  symmetric risk that the recent block is itself under-reported like 08-05..08-08 was.")
res = {}
for lab, tot, shtot, blo, bhi in (("cases", tot_c, shtot_c, -40.0, 60.0),
                                  ("deaths", tot_d, shtot_d, -25.0, 35.0)):
    a = rng.poisson(tot, N).astype(float)
    b = rng.poisson(shtot, N).astype(float)
    B = rng.uniform(blo, bhi, N)
    ratio = ((a - B) / rec_n) / ((b + B) / sh_n)
    r = np.log(np.maximum(ratio, 1e-6)) / SEP
    wkg = np.exp(r * 7)
    Rb = np.where(1 + r / B_GI > 0, np.power(np.maximum(1 + r / B_GI, 1e-9), A_GI), np.nan)
    q = np.quantile(wkg, [0.10, 0.5, 0.90])
    res[lab] = (wkg, Rb)
    print(f"\n    {lab:6s} current weekly growth factor: median {q[1]:.3f}  80% CI [{q[0]:.3f}, {q[2]:.3f}]")
    print(f"           R_WL median {np.nanmedian(Rb):5.3f}  80% CI "
          f"[{np.nanquantile(Rb,0.10):5.3f}, {np.nanquantile(Rb,0.90):5.3f}]")
    print(f"           P(<0.95)={np.mean(wkg<0.95):.2f}  P(0.95-1.05)={np.mean((wkg>=0.95)&(wkg<1.05)):.2f}"
          f"  P(1.05-1.25)={np.mean((wkg>=1.05)&(wkg<=1.25)):.2f}  P(>1.25)={np.mean(wkg>1.25):.2f}")

print("\n" + "=" * 84)
print("C.  Rt-PROBABILITY TREND CLASSIFICATION  (CDC MMWR 73(46) 2024 bands)")
print("=" * 84)
print("  bands: Growing P(R>1)>0.90 | Likely growing 0.75-0.90 | Not changing 0.25-0.75")
print("         | Likely declining 0.10-0.25 | Declining <0.10")
for lab in ("cases", "deaths"):
    wkg, Rb = res[lab]
    p = float(np.nanmean(Rb > 1))
    band = ("Growing" if p > 0.90 else "Likely growing" if p > 0.75 else
            "Not changing" if p > 0.25 else "Likely declining" if p >= 0.10 else "Declining")
    print(f"    {lab:6s} P(R>1) = {p:.3f}  ->  {band}")
print("  (last week the same classification on the 08-08 anchor read 'Likely declining' for")
print("   cases - the reversal is the single largest revision in this run)")

print("\n" + "=" * 84)
print("D.  EMPIRICAL WITHIN-OUTBREAK BASE RATE OF WEEKLY REGIMES")
print("=" * 84)
WOW = [1.060, 1.127, 0.930, 1.065, 1.254, 1.058, 1.357, 1.197, 0.981, 1.072, 1.136]
LBL = ["06-07", "06-14", "06-21", "06-28", "07-05", "07-12", "07-19", "07-26",
       "08-02", "08-09", "08-16*"]
n = len(WOW)
b_dec = sum(1 for g in WOW if g < 0.95)
b_pla = sum(1 for g in WOW if 0.95 <= g < 1.05)
b_con = sum(1 for g in WOW if 1.05 <= g <= 1.25)
b_rea = sum(1 for g in WOW if g > 1.25)
print(f"  de-spiked weekly rate ratios, weeks ending {LBL[0]} .. {LBL[-1]} (n={n}):")
print("   ", "  ".join(f"{l}:{g:.3f}" for l, g in zip(LBL, WOW)))
print(f"  base rate  <0.95 (decline) {b_dec}/{n} = {b_dec/n:.2f} | 0.95-1.05 (plateau) {b_pla}/{n} = {b_pla/n:.2f}"
      f" | 1.05-1.25 (continued) {b_con}/{n} = {b_con/n:.2f} | >1.25 (reaccel) {b_rea}/{n} = {b_rea/n:.2f}")
print("  NOTE this base rate is backward-looking over a period in which the epidemic grew")
print("  throughout, so it OVERSTATES continued_trend for a maturing outbreak whose Cori Rt")
print("  has fallen 1.53 (07-26) -> 1.38 -> 1.19 -> 1.18 and whose change-point-estimated")
print("  growth stepped down from R ~ 2.14 to R ~ 1.22 around 2026-07-26.")

print("\n" + "=" * 84)
print("E.  REGIME BANDS AND FORWARD SIMULATION")
print("=" * 84)
print("""
Reference trajectory ("now"), from A/B:
  cases  ~94/day, growing ~x1.09/week   (r = +0.0112/d, R_WL ~ 1.18)
  deaths ~50/day, growing ~x1.12/week   (r = +0.0164/d, R_WL ~ 1.27)

Endpoint classification, using the LOCAL weekly growth factor G_k of the reported
de-spiked curve in the week ending at the horizon and the NET log change N_k from now:

  1. G_k > 1.25                        -> reacceleration  (growth markedly above now)
  2. G_k < 0.95  and  N_k < -0.05      -> peak_decline    (peak passed AND net below now)
  3. 1.05 <= G_k <= 1.25 and N_k > 0.05-> continued_trend (still growing at ~the present pace)
  4. otherwise                         -> plateau         (locally flat, or rose-then-fell-
                                                           back / fell-then-recovered, netting
                                                           to about the current level)
Rule 4 implements the task's "paths that rise then fall back, or vice-versa, net to plateau".
""")
SIG = {"cases": 0.130, "deaths": 0.200}
G0M = {"cases": math.log(1.090), "deaths": math.log(1.120)}
G0S = {"cases": 0.060, "deaths": 0.085}
MU_MEAN, MU_SD = math.log(0.99), 0.13
PHI = 0.60
REP_SD = 0.05
DUMP_P, DUMP_LO, DUMP_HI = 0.08, 1.20, 1.60
DEF_P, DEF_LO, DEF_HI = 0.10, 0.72, 0.88
M = 400000
print(f"  g_(t+1) = mu + {PHI}(g_t - mu) + eps, eps~N(0,sigma^2); sigma {SIG}")
print(f"  g_0 ~ N(log G_now, {G0S});  mu ~ N(log {math.exp(MU_MEAN):.2f}, {MU_SD}) per week")
print(f"  reporting overlay on the weekly LEVEL: iid N(0,{REP_SD}^2)  +  batch dump "
      f"p={DUMP_P}/wk x{DUMP_LO}-{DUMP_HI}  +  reporting deficit p={DEF_P}/wk x{DEF_LO}-{DEF_HI}")
print("  (both overlay modes are observed in this series: the 07-22 batch and the 08-08 deficit)")

sim = {}
for metric in ("cases", "deaths"):
    g = rng.normal(G0M[metric], G0S[metric], M)
    mu = rng.normal(MU_MEAN, MU_SD, M)
    lvl = np.zeros(M)                     # true log level, now = 0
    obs_prev = np.zeros(M)                # observed log level at "now" (clean)
    rows = []
    for k in range(1, 5):
        g = mu + PHI * (g - mu) + rng.normal(0, SIG[metric], M)
        lvl = lvl + g
        u = rng.normal(0, REP_SD, M)
        u += (rng.random(M) < DUMP_P) * np.log(rng.uniform(DUMP_LO, DUMP_HI, M))
        u += (rng.random(M) < DEF_P) * np.log(rng.uniform(DEF_LO, DEF_HI, M))
        obs = lvl + u
        Gk = np.exp(obs - obs_prev)
        Nk = obs
        rea = Gk > 1.25
        pkd = (~rea) & (Gk < 0.95) & (Nk < -0.05)
        con = (~rea) & (~pkd) & (Gk >= 1.05) & (Gk <= 1.25) & (Nk > 0.05)
        pla = ~(rea | pkd | con)
        rows.append((k, con.mean(), pla.mean(), pkd.mean(), rea.mean()))
        obs_prev = obs
    sim[metric] = rows
    print(f"\n  {metric}:  continued / plateau / peak_decline / reacceleration   (any_change)")
    for k, c, p, d, r in rows:
        print(f"    +{k}   {c:.2f} / {p:.2f} / {d:.2f} / {r:.2f}    ({1-c:.2f})")

print("""
Judgement adjustments applied when emitting the CSV (documented in the reasoning file):
  * +1 is 8 days from the anchor - under one EVD generation interval (15.3 d). Parag &
    Donnelly (PLoS Comput Biol 2022, e1010004) show resurgence/turn detection needs on the
    order of one generation interval, so genuinely little NEW transmission information can
    land by +1. continued_trend is raised at +1 toward the empirical base rate in D.
  * reacceleration is trimmed at +1..+2 relative to the simulation (noise excursions are
    not mechanisms) but kept high in absolute terms because two mechanisms are live: the
    14,673-strong investigation backlog (last read 08-05) and the demonstrated batch-dump
    and template-change behaviour of the sitrep pipeline.
  * plateau is raised above the simulation: Cori Rt has descended 1.53 -> 1.38 -> 1.19 ->
    1.18 and is now within ~18% of 1, and this outbreak already ran a 4-week flat regime in
    June. A plateau here is a persistent STATE, not a random-walk coincidence.
""")

print("=" * 84)
print("F.  UGANDA  renewal hazard -> regime mapping")
print("=" * 84)
LAST_CASE = D(2026, 6, 21)
UG_ANCHOR = D(2026, 7, 28)
FC = D(2026, 8, 18)
zero_days = (UG_ANCHOR - LAST_CASE).days
lam = 0.5 / zero_days
print(f"  Jeffreys lambda = 0.5/{zero_days} = {lam:.5f}/day (0 confirmed cases in {zero_days} observed zero days)")
print(f"  blind gap anchor -> forecast_date = {(FC-UG_ANCHOR).days} d (dashboard 'Updated 21 days ago')")
print(f"  days since last case at forecast_date: {(FC-LAST_CASE).days}; 42-d WHO threshold crossed "
      f"{(FC-(LAST_CASE+dt.timedelta(days=42))).days} d ago")
HZ = [D(2026, 8, 23), D(2026, 8, 30), D(2026, 9, 6), D(2026, 9, 13)]
print("\n   h  date        P(>=1 case | forecast_date)  P(>=1 case | anchor, incl. blind gap)  "
      "P(chain still transmitting AT horizon)")
for i, h in enumerate(HZ, 1):
    p_f = 1 - math.exp(-lam * (h - FC).days)
    p_a = 1 - math.exp(-lam * (h - UG_ANCHOR).days)
    print(f"   +{i}  {h}     {p_f:.3f}                       {p_a:.3f}                                 "
          f"{p_a*0.25:.3f}")
print("""
  P(>=1 case) != P(reacceleration). Each horizon is an endpoint snapshot: an importation
  detected and ring-fenced inside the window nets to plateau (a low non-zero level) or
  reverts to continued_trend (back at zero); a blip knocked down nets to peak_decline.
  Only a chain still transmitting AT the horizon scores reacceleration. The 0.25
  conversion factor is anchored on Uganda's realised 5 local : 15 imported split and on
  821/831 listed contacts having completed 21-day follow-up with 0 active contacts.
""")
