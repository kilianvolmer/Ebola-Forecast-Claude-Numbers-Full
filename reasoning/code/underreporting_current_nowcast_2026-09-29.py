#!/usr/bin/env python3
"""
PRESENT-STATE UNDERREPORTING (ascertainment) NOWCAST -- DR Congo, 2026 Bundibugyo EVD.
forecast_date 2026-09-29   |   anchor_date 2026-09-26   |   country: DRC only.

Builds ONE Monte-Carlo distribution for the reporting rate rho = (ever reported)/(true)
per metric, then emits the three coherent monotone transforms of that SAME distribution:

    reporting_rate        = rho            in (0, 1]
    underreporting_rate   = 1 - rho        in [0, 1)
    underreporting_factor = 1 / rho        >= 1

The third is literally Gibbons' multiplication factor, "MF = 100/(percentage reported)".
Because the transforms are monotone, quantiles map directly and the bounds SWAP sides:
    underreporting_rate  loX = 1 - reporting_rate hiX
    underreporting_factor hiX = 1 / reporting_rate loX
Rounding is done ONCE, on reporting_rate, and the other two rows are derived from the
ROUNDED reporting-rate quantiles, so the three rows are the same distribution exactly at
the printed precision.

EVERY current-outbreak figure is recomputed from data/processed/ by
`underreporting_current_evidence_2026-09-29.py`.  Nothing about this outbreak's case or
death counts is hard-coded or taken from the web.  Every EXTERNAL number below is a
benchmark or a surveillance-performance indicator, each cited inline and, with its URL and
fetch date, in reasoning/2026-09-29_underreporting-full.md.

Every judgement call is a NAMED CONSTANT in the PARAMETERS block, with its evidence and
the direction each piece of evidence pushes.
"""

import csv
import datetime as dt
import importlib.util
import os

import numpy as np

SEED = 20260929
N = 400_000
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", "2026-09-29_full.csv")
FORECAST_DATE = "2026-09-29"
COUNTRY = "DRC"

rng = np.random.default_rng(SEED)


# =============================================================== PARAMETERS (judgements)
# Each entry: value, what it rests on, and which way this run's new evidence pushed it.
# "PRIOR" = the value published by the 2026-09-22 run.

# --- p_obs: the delay-adjusted CFR among ASCERTAINED cases -------------------------
# CENTRE is computed from the repository (not set here).  Only its logit spread is a
# judgement.
# PRIOR 0.210.  NARROWED to 0.205 because three identification problems the prior run
# cited have eased: (i) the free-delay back-calculation is now IDENTIFIED on 5 of 8
# windows (delay sds 0.77-5.66 d) where last week 4 of the most recent windows were
# weakly identified in a flat-incidence regime, and its theta range narrowed
# 0.459-0.525 -> 0.465-0.522; (ii) kappa_hat's reversal reversed (0.549 -> 0.551);
# (iii) the outcome-resolved share resumed rising (+0.0099 after +0.0009).
# NOT narrowed further, because the expanding-window cCFR has now declined for FIVE
# consecutive readings (0.5084 -> 0.5056 -> 0.5024 -> 0.4999 -> 0.4986): that is drift,
# not a plateau, and the newly identified delay means (~1 d) would put p_obs at the crude
# 0.4836 -- an unresolved, one-sided pull.
P_OBS_SD_LOGIT = 0.205

# --- p_bench: the CFR that would be observed under COMPLETE ascertainment ----------
# PRIOR Beta(0.390, sd 0.074).  MOVED DOWN to 0.370, sd WIDENED to 0.078.
# The move is driven by ONE new, directly-on-point source:
#   B3g de Padua B., Akhmetzhanov A.R., "Estimated Transmissibility and Case Fatality
#       Rate of Bundibugyo Virus, Uganda, 2007", Emerg Infect Dis 2026;32(10),
#       early release 2026-09-16.  It re-analyses the only other well-documented BDBV
#       outbreak and reports an ASCERTAINMENT-ADJUSTED CFR of 31.4% (95% CrI 21.8-42.8)
#       pre-intervention, falling to 25.1% (16.3-34.6) post-intervention, with
#       "approximately 15% (95% CrI 2.7%-31.7%) of cases ... under ascertained".
#       This is exactly the quantity p_bench is meant to be -- a CFR corrected for the
#       missing mild cases -- and it is BELOW the 0.336 crude value the Uganda arm has
#       contributed until now.  Correcting the two primary BDBV investigations the same
#       way: Uganda 2007 39/(116/0.85) = 0.286 and Isiro 2012 34/(62/0.85) = 0.466,
#       case-weighted pool (39+34)/(136.5+72.9) = 0.349.
# Offsetting, upward, and why the mean does not go all the way to 0.349:
#   B3c Kratz et al. 2015 (Isiro 2012 DRC BDBV): 34/62 = 0.548 crude, and "CFR of ETC
#       cases (all confirmed) was 50.0%" -- a complete-ascertainment cross-check at 0.50.
#   B3f Paasi et al. 2025: diagnostic delay raises outbreak-level CFR, beta = 0.142/day
#       (p = 0.025), about +3.8 percentage points per day at a 45% baseline.  DRC 2026 is
#       a far larger, far more delayed, insecure-zone outbreak than Uganda 2007, so its
#       true complete-ascertainment CFR is plausibly ABOVE the historical pooled value.
#   M6  Lipsitch et al. 2015 cuts the other way again: every benchmark measured on
#       DETECTED cases leans high as an estimate of the population CFR.
# sd widened 0.074 -> 0.078 because the supported range widened at BOTH ends this run:
# B3f's 0.248 and de Padua's 0.218 CrI floor below, Isiro's in-ETC 0.50 above.
P_BENCH_MEAN, P_BENCH_SD = 0.370, 0.078

# --- rho_d, leg 1: confirmed / known deaths ----------------------------------------
# PRIOR Beta(0.878, sd 0.066).  MOVED DOWN to 0.852, sd WIDENED to 0.070.
# This is the largest substantive revision of the run, and it rests on the first
# OUTBREAK-SPECIFIC measurements of the quantities every previous run had to take from
# analogues.  Kabasele D., Meyer E., Kabore I., et al., "Notes from the Field:
# Characteristics and Monitoring of the 2026 Outbreak of Ebola Disease Caused by
# Bundibugyo Virus - Democratic Republic of the Congo, August 2026", MMWR 2026;75:554-556
# (published 2026-09-10, indicators as of 2026-08-21) reports verbatim:
#     "Fewer than one half (49%) of affected health zones had at least one SDB team
#      (target = 100%)"
#     "more than one half (59%) of confirmed Ebola deaths are occurring outside an Ebola
#      treatment unit (ETU) (target = 0%)"
#     "Laboratory testing was performed for 72% of validated alerts (target = >90%)"
# ROUTE B (new, outbreak-specific).  Deaths inside an ETU are confirmed by construction.
# Let q = P(a KNOWN out-of-ETU death is ever confirmed) and a = the ETU share of KNOWN
# deaths.  The observed composition of the CONFIRMED column, (1-a)q/(a+(1-a)q) = 0.59,
# gives a = 0.41q/(0.59+0.41q) and hence confirmed/known = a + (1-a)q.  The measured
# 72% alert-testing rate is the natural anchor for q, shaded UP to Q_OUT_ETU = 0.77
# because the target here is EVER confirmed (an alert untested on the day may be tested
# later), because deaths are prioritised for post-mortem swabbing where an SDB team
# exists, and because the indicator is as of 2026-08-21 while the response has visibly
# eased since (death load -33%).  That gives confirmed/known = 0.845.
# ROUTE A (the prior runs' mature-response analogue) stays at 0.878: WHO's 2018-20 North
# Kivu tally bounds confirmed/known deaths at >0.931, the Red Cross SDB study measured
# 93.6% oral-swab completion, both shaded hard for an ~9x death load and insecurity.
# Published value = 0.75 x Route B + 0.25 x Route A = 0.853 -> 0.852, because Route B is
# measured on THIS outbreak over the period in which two thirds of the cumulative burden
# accrued, while Route A is an analogue from a response with SDB coverage everywhere.
CONF_KNOWN_MEAN, CONF_KNOWN_SD = 0.852, 0.070
Q_OUT_ETU = 0.77          # documented above; enters via the ROUTE B arithmetic printed below
ROUTE_B_WEIGHT = 0.75

# --- rho_d, leg 2: known / true deaths ---------------------------------------------
# PRIOR Beta(0.862, sd 0.075).  MOVED DOWN to 0.848, sd WIDENED to 0.078.
# Deaths that never generate ANY alert.  Downward this run:
#   WHO DON 2026-DON602 (2026-05-16): "a large number of community deaths has been
#     reported potentially associated with unsafe burial practices"; "Ongoing conflict in
#     Ituri province restricts the movement of surveillance teams, limits the deployment
#     of Rapid Response Teams"; contact tracing faces "difficult access and highly mobile
#     populations, increasing the risk of high-risk contacts being lost to follow up or
#     never identified"; Ituri hosts 273,403 displaced persons.
#   WHO DON 2026-DON617 (2026-09-10): the outbreak sits in "a complex humanitarian
#     setting characterized by insecurity, armed conflict, and widespread population
#     displacement" which "impede[s] surveillance, case investigation and contact tracing
#     activities"; "restricted access to healthcare in mining communities, informal
#     settlements and sites for internally displaced persons further undermine early case
#     detection".
#   MMWR 2026;75:554-556: only 49% of affected health zones have any SDB team -- a team
#     is the usual route by which a community death becomes KNOWN at all, not merely
#     swabbed; and only "10.6 contacts were identified per confirmed case (target = >=20)",
#     "suggesting underreporting and underascertainment of case contacts".
# Upward / limiting the move: 59% of CONFIRMED deaths occur outside an ETU, which proves
#   community deaths reach and pass through the system at scale; and the in-repo alert
#   pipeline is large (isolation census 839-938/day; 13,393 pending investigations at
#   2026-08-04, ~3.37 per confirmed case).
# There is still NO in-repo measurement of this quantity, hence the deliberately wide sd.
KNOWN_TRUE_MEAN, KNOWN_TRUE_SD = 0.848, 0.078

# --- rho_d structural shock ---------------------------------------------------------
# HELD at 0.100.  Two of the three legs are now pinned to outbreak-specific measurement
# rather than analogy (narrowing), but the 2026-09-23/24/25 isolation-census anomaly is
# new and unexplained (widening), and the MMWR indicators are single-source and as of
# 2026-08-21.  Net zero.
RHO_D_SHOCK_SD = 0.100

# --- D4: analogue prior on the EVD case reporting rate ------------------------------
# HELD at Beta(0.608, sd 0.133) for a FIFTH run.  This run there are real arguments on
# both sides and they cancel:
#   UP, and new and species-matched: de Padua & Akhmetzhanov (B3g) put BDBV Uganda-2007
#     under-ascertainment at 15% (95% CrI 2.7-31.7), i.e. a reporting rate of ~0.85
#     (0.68-0.97); the same paper's serosurvey cross-check implies "21.0% of symptomatic
#     infections were unascertained" (rate 0.79).  These are the first BDBV-SPECIFIC
#     ascertainment estimates available to this task.
#   UP: the epidemic is declining for the first time (7/14/21/28-day case rates
#     56.4 < 61.9 < 69.7 < 72.4 per day, monotone, both metrics), so Dalziel's maturation
#     premise -- declined by every previous run because the epidemic was not declining --
#     is finally at least partly met.
#   DOWN: every measured surveillance indicator for THIS outbreak misses its target by a
#     wide margin (MMWR 2026;75:554-556: 10.6 contacts/case vs >=20; "The percentage of
#     confirmed new cases previously identified as known contacts ... was 15%-20%
#     (target = >90%)"; 83% of alerts investigated within 24 h vs >90%; 72% of validated
#     alerts tested vs >90%), which is markedly weaker than the DRC 2018-19 response
#     behind Worden's 0.68-0.96 analogue.
#   DOWN: Fujiwara S., Nishiura H., New Microbes New Infect 2026;72:101811 (2026-07-07)
#     report R0 = 3.26 (95% CI 3.01-3.52) from suspected+confirmed cases against 8.90
#     (7.17-10.87) from confirmed cases only, note "the actual incidence is substantially
#     greater than reported count", that RT-PCR capacity was "as small as 40 testing per
#     day by early June 2026", and that this "is the first ebolavirus outbreak in which
#     suspected cases continued to substantially dominate all diagnosed cases for the
#     first month of the outbreak".
# The outbreak-specific adverse evidence is carried explicitly by the NEW signal D5 rather
# than by pushing D4 around, which keeps D4 what it is meant to be: an EXTERNAL analogue.
D4_MEAN, D4_SD = 0.608, 0.133

# --- D5 (NEW this run): this outbreak's own surveillance funnel, Gibbons-style -------
# The 2026-09-22 run recorded "suspected cases never tested", "contact-follow-up gaps" and
# "unsafe burials" as signals the permitted evidence did not let it assess.  For the first
# time they ARE measured for this outbreak, so they get their own route instead of being
# folded into a shock.  Gibbons' two-level pyramid (M5), for cases:
#   leg A = P(a true symptomatic BDBV case ever becomes a validated alert / reaches care)
#   leg B = P(ever confirmed | validated alert)
# leg B mean 0.78: anchored on MMWR's "Laboratory testing was performed for 72% of
#   validated alerts (target = >90%)", shaded up for the EVER-reported target (an alert
#   untested on the day may be tested later) and for post-mortem swabbing of fatal alerts,
#   shaded down because a test performed is not the same as a result entering the national
#   confirmed column.  sd 0.07.
# leg A mean 0.78: the active-surveillance arm is demonstrably weak (only 15%-20% of
#   confirmed new cases had previously been identified as contacts, against a >90% target;
#   10.6 contacts listed per case against >=20), so detection is overwhelmingly
#   presentation-driven, and WHO DON602/617 document insecurity, displacement and
#   restricted healthcare access in mining communities, informal settlements and IDP sites
#   as barriers to presenting at all.  Bounded above by BDBV being severe enough that most
#   symptomatic cases eventually seek care, by the large in-repo alert pipeline, and by
#   Gayedyu-Dennis et al. (PREVAIL) finding unrecognised symptomatic EVD equal to only 6%
#   of an intensively followed household-contact cohort.  sd 0.10 -- the wider of the two,
#   because this leg has no direct measurement anywhere.
D5_LEGA_MEAN, D5_LEGA_SD = 0.78, 0.10
D5_LEGB_MEAN, D5_LEGB_SD = 0.78, 0.07

# --- combination weights for the CASE routes ----------------------------------------
# PRIOR 0.36 D1 / 0.24 D1b / 0.40 D4.  The CFR route keeps a total of 0.50 (down from
# 0.60) split 60/40 between its cumulative and window forms; the analogue prior drops
# 0.40 -> 0.35; the new outbreak-specific funnel route D5 takes 0.15.  The CFR route is
# trimmed because its level now depends on rho_d, which moved materially this run, and
# because p_bench is the single most influential assumption in the whole analysis.
W_D1, W_D1B, W_D4, W_D5 = 0.30, 0.20, 0.35, 0.15

# --- case structural shock -----------------------------------------------------------
# PRIOR 0.182.  WIDENED to 0.186.
# CLOSED this week: the two-week "incremental CFR below the crude" pattern did not extend
#   (the 7-day incremental CFR is back to 0.5114, above the crude 0.4836); the free-delay
#   back-calculation is identified on 5 of 8 windows with a narrower theta range;
#   kappa_hat's reversal reversed; the mirror advanced five days and left every previously
#   provisional row unrevised; and four signals previously recorded as unassessable are now
#   measured.
# OPENED, and larger: the non-circular cross-check gap (D4-implied rho_d vs the D2
#   mechanistic build) widened from 0.019 to ~0.10 -- the largest in the run history --
#   because a lower BDBV benchmark and outbreak-specific indicators pull the CFR route and
#   the analogue routes apart.  That is genuine structural disagreement about the LEVEL of
#   ascertainment and it belongs in the band.  Also opened: the unexplained 2026-09-23/25
#   isolation-census halving, and whether part of the observed case decline is itself a
#   reporting artefact (section 6 of the evidence script says mostly not, but cannot
#   settle it).
RHO_C_SHOCK_SD = 0.186
RHO_C_CAP = 0.97


# ================================================================================ setup
def _evidence():
    p = os.path.join(HERE, "underreporting_current_evidence_2026-09-29.py")
    spec = importlib.util.spec_from_file_location("ur_evidence", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


EV = _evidence()
E = EV.build(verbose=False)
ANCHOR_DATE = E["anchor"].isoformat()
C_ANCHOR, D_ANCHOR = E["aC"], E["aD"]
P_OBS = E["p_obs"]
W_WT, W_POBS = E["W_wt"], E["W_pobs"]

assert ANCHOR_DATE == "2026-09-26", ANCHOR_DATE
print(f"anchor {ANCHOR_DATE}: confirmed cases {C_ANCHOR:.0f}, confirmed deaths "
      f"{D_ANCHOR:.0f}  (crude CFR {D_ANCHOR / C_ANCHOR:.4f})")
print(f"p_obs (M1 delay-adjusted CFR among ascertained cases) = {P_OBS:.4f}")
print("p_obs by 4-week window (M4): " + ", ".join(f"{v:.4f}" for v in W_POBS))


def beta_ms(mean, sd, n=N):
    v = sd ** 2
    assert v < mean * (1 - mean), f"sd {sd} too large for mean {mean}"
    k = mean * (1 - mean) / v - 1.0
    return rng.beta(mean * k, (1 - mean) * k, n)


def logit(p):
    return np.log(p / (1 - p))


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


# central 10%,20%,...,90% intervals: loX = (50-X/2)th, hiX = (50+X/2)th
QCOLS = ([f"lo{x}" for x in range(90, 0, -10)] + ["median"]
         + [f"hi{x}" for x in range(10, 100, 10)])


def qpct(name):
    if name == "median":
        return 50.0
    x = int(name[2:])
    return (50 - x / 2) if name.startswith("lo") else (50 + x / 2)


def quantiles(draws):
    return {c: float(np.percentile(draws, qpct(c))) for c in QCOLS}


def show(label, draws):
    q = quantiles(draws)
    print(f"  {label:34s} med {q['median']:.3f}   50% [{q['lo50']:.3f},{q['hi50']:.3f}]"
          f"   90% [{q['lo90']:.3f},{q['hi90']:.3f}]")
    return q


# ========================================================================= DRC: deaths
print("\nDRC deaths -- signal D2 (Gibbons two-leg pyramid: confirmed/known x known/true)")
# Route B arithmetic, printed so it can be traced by hand.
_a = 0.41 * Q_OUT_ETU / (0.59 + 0.41 * Q_OUT_ETU)
_route_b = _a + (1 - _a) * Q_OUT_ETU
print(f"  ROUTE B: with q(out-of-ETU known death ever confirmed) = {Q_OUT_ETU:.2f} and the"
      f" MMWR 59%\n           out-of-ETU share of CONFIRMED deaths, the ETU share of KNOWN"
      f" deaths is\n           a = 0.41q/(0.59+0.41q) = {_a:.4f}, so confirmed/known ="
      f" a+(1-a)q = {_route_b:.4f}")
print(f"  ROUTE A (mature-response analogue, shaded)                      = 0.8780")
print(f"  published confirmed/known = {ROUTE_B_WEIGHT:.2f}xB + "
      f"{1 - ROUTE_B_WEIGHT:.2f}xA = "
      f"{ROUTE_B_WEIGHT * _route_b + (1 - ROUTE_B_WEIGHT) * 0.878:.4f} -> "
      f"{CONF_KNOWN_MEAN:.3f}")

d_conf_known = beta_ms(CONF_KNOWN_MEAN, CONF_KNOWN_SD)
d_known_true = beta_ms(KNOWN_TRUE_MEAN, KNOWN_TRUE_SD)
show("confirmed/known", d_conf_known)
show("known/true", d_known_true)
rho_d = np.clip(expit(logit(np.clip(d_conf_known * d_known_true, 1e-6, 1 - 1e-6))
                      + rng.normal(0, RHO_D_SHOCK_SD, N)), 1e-4, 0.995)
q_rho_d = show("rho_d (DRC deaths)", rho_d)

# ========================================================================== DRC: cases
print("\nDRC cases -- four routes")
eps = rng.normal(0, P_OBS_SD_LOGIT, N)          # ONE shared delay/model shock
p_obs_draw = expit(logit(P_OBS) + eps)
p_obs_win = expit(logit(W_POBS)[None, :] + eps[:, None])   # coherent draw-by-draw
p_bench = beta_ms(P_BENCH_MEAN, P_BENCH_SD)
show("p_obs cumulative (M1)", p_obs_draw)
show("p_bench (BDBV, complete asc.)", p_bench)

# D1 -- Russell/M2 identity generalised to imperfect death ascertainment
rho_c_d1 = np.clip(rho_d * p_bench / p_obs_draw, 1e-4, 0.98)
show("D1  rho_c (cumulative CFR)", rho_c_d1)

# D1b -- the same identity per 4-week window, recombined harmonically (M4)
rc_w = np.clip(rho_d[:, None] * p_bench[:, None] / p_obs_win, 1e-4, 1.0)
rho_c_d1b = np.clip(W_WT.sum() / (W_WT[None, :] / rc_w).sum(axis=1), 1e-4, 0.98)
show("D1b rho_c (window-decomposed)", rho_c_d1b)

# D4 -- external analogue prior
rho_c_d4 = beta_ms(D4_MEAN, D4_SD)
show("D4  rho_c (analogue prior)", rho_c_d4)

# D5 -- this outbreak's own surveillance funnel
d5_a = beta_ms(D5_LEGA_MEAN, D5_LEGA_SD)
d5_b = beta_ms(D5_LEGB_MEAN, D5_LEGB_SD)
rho_c_d5 = np.clip(d5_a * d5_b, 1e-4, 0.98)
show("D5  rho_c (surveillance funnel)", rho_c_d5)

# non-circular cross-check: invert the CFR identity through the ANALOGUE prior
xchk = np.clip(rho_c_d4 * p_obs_draw / p_bench, 0, 1)
print(f"  [cross-check] D4-implied rho_d = {np.median(xchk):.3f} vs the D2 mechanistic "
      f"build {np.median(rho_d):.3f}  (gap {abs(np.median(xchk) - np.median(rho_d)):.3f})")

lc = (W_D1 * logit(np.clip(rho_c_d1, 1e-4, 0.98))
      + W_D1B * logit(np.clip(rho_c_d1b, 1e-4, 0.98))
      + W_D4 * logit(np.clip(rho_c_d4, 1e-4, 0.98))
      + W_D5 * logit(np.clip(rho_c_d5, 1e-4, 0.98)))
rho_c = np.clip(expit(lc + rng.normal(0, RHO_C_SHOCK_SD, N)), 1e-4, RHO_C_CAP)
q_rho_c = show("rho_c (DRC cases, combined)", rho_c)

# ----------------------------------------------------------------- implied totals
print("\nimplied corrected totals (CONTEXT ONLY -- the CSV reports rates and factors)")
print(f"  true cases  ~ {C_ANCHOR / np.median(rho_c):7.0f} "
      f"(90% {C_ANCHOR / np.percentile(rho_c, 95):.0f}-"
      f"{C_ANCHOR / np.percentile(rho_c, 5):.0f})   vs {C_ANCHOR:.0f} reported "
      f"-> ~{C_ANCHOR / np.median(rho_c) - C_ANCHOR:.0f} never reported")
print(f"  true deaths ~ {D_ANCHOR / np.median(rho_d):7.0f} "
      f"(90% {D_ANCHOR / np.percentile(rho_d, 95):.0f}-"
      f"{D_ANCHOR / np.percentile(rho_d, 5):.0f})   vs {D_ANCHOR:.0f} reported "
      f"-> ~{D_ANCHOR / np.median(rho_d) - D_ANCHOR:.0f} never reported")
tcfr = float(np.median((D_ANCHOR / rho_d) / (C_ANCHOR / rho_c)))
print(f"  implied TRUE crude CFR {tcfr:.3f} against a reported crude "
      f"{D_ANCHOR / C_ANCHOR:.3f}; effective benchmark implied by the published pair = "
      f"p_obs x rho_c/rho_d = {P_OBS * np.median(rho_c) / np.median(rho_d):.3f} "
      f"(p_bench prior mean {P_BENCH_MEAN})")

# ============================================================================ write CSV
rows = []
for metric, q in (("cases", q_rho_c), ("deaths", q_rho_d)):
    r = {c: round(v, 3) for c, v in q.items()}          # round ONCE, on reporting_rate
    rr, ur, uf = [], [], []
    for c in QCOLS:
        if c == "median":
            mirror = "median"
        else:
            mirror = ("hi" + c[2:]) if c.startswith("lo") else ("lo" + c[2:])
        rr.append(f"{r[c]:.3f}")
        ur.append(f"{1 - r[mirror]:.3f}")               # bounds swap sides
        uf.append(f"{1 / r[mirror]:.2f}")               # bounds swap sides
    rows.append([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "reporting_rate"] + rr)
    rows.append([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "underreporting_rate"] + ur)
    rows.append([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "underreporting_factor"] + uf)

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "country", "metric", "quantity"] + QCOLS)
    w.writerows(rows)
print(f"\nwrote {OUT_CSV}  ({len(rows)} data rows)")

# ======================================================================== sensitivity
print("\nsensitivity grid (medians)")
shock = rng.normal(0, RHO_C_SHOCK_SD, N)
l4 = logit(np.clip(rho_c_d4, 1e-4, 0.98))
l5 = logit(np.clip(rho_c_d5, 1e-4, 0.98))


def combo(d1, d1b):
    return np.clip(expit(W_D1 * logit(np.clip(d1, 1e-4, .98))
                         + W_D1B * logit(np.clip(d1b, 1e-4, .98))
                         + W_D4 * l4 + W_D5 * l5 + shock), 1e-4, RHO_C_CAP)


print("  p_bench -> combined rho_c")
for pb in (0.248, 0.286, 0.314, 0.349, 0.370, 0.390, 0.410, 0.450, 0.500):
    a1 = rho_d * pb / p_obs_draw
    rw = np.clip(rho_d[:, None] * pb / p_obs_win, 1e-4, 1.0)
    a1b = W_WT.sum() / (W_WT[None, :] / rw).sum(axis=1)
    print(f"    p_bench={pb:.3f} -> {np.median(combo(a1, a1b)):.3f}"
          f"   (D1 alone {np.median(np.clip(a1, 0, .98)):.3f})")
print("  p_obs -> combined rho_c")
for po in (0.460, 0.4836, 0.4986, 0.5170, 0.540):
    e2 = rng.normal(0, P_OBS_SD_LOGIT, N)
    pv = expit(logit(po) + e2)
    pvw = expit(logit(W_POBS)[None, :] + (logit(po) - logit(P_OBS)) + e2[:, None])
    a1 = rho_d * p_bench / pv
    rw = np.clip(rho_d[:, None] * p_bench[:, None] / pvw, 1e-4, 1.0)
    a1b = W_WT.sum() / (W_WT[None, :] / rw).sum(axis=1)
    print(f"    p_obs={po:.4f} -> {np.median(combo(a1, a1b)):.3f}")
print("  D4 mean -> combined rho_c")
for m4 in (0.50, 0.55, 0.608, 0.65, 0.70, 0.79, 0.85):
    alt = logit(np.clip(beta_ms(m4, D4_SD), 1e-4, .98))
    v = np.clip(expit(W_D1 * logit(np.clip(rho_c_d1, 1e-4, .98))
                      + W_D1B * logit(np.clip(rho_c_d1b, 1e-4, .98))
                      + W_D4 * alt + W_D5 * l5 + shock), 1e-4, RHO_C_CAP)
    print(f"    D4={m4:.3f} -> {np.median(v):.3f}")
print("  D5 leg B (P(confirmed | validated alert)) -> combined rho_c")
for mb in (0.72, 0.78, 0.85, 0.90):
    alt = logit(np.clip(d5_a * beta_ms(mb, D5_LEGB_SD), 1e-4, .98))
    v = np.clip(expit(W_D1 * logit(np.clip(rho_c_d1, 1e-4, .98))
                      + W_D1B * logit(np.clip(rho_c_d1b, 1e-4, .98))
                      + W_D4 * l4 + W_D5 * alt + shock), 1e-4, RHO_C_CAP)
    print(f"    legB={mb:.2f} -> {np.median(v):.3f}")
print("  CFR-route weight (D1+D1b total, taken from D4 pro rata) -> combined rho_c")
for tot in (0.0, 0.25, 0.50, 0.70):
    w1, w1b = 0.60 * tot, 0.40 * tot
    rest = 1.0 - tot
    w4, w5 = rest * (W_D4 / (W_D4 + W_D5)), rest * (W_D5 / (W_D4 + W_D5))
    v = np.clip(expit(w1 * logit(np.clip(rho_c_d1, 1e-4, .98))
                      + w1b * logit(np.clip(rho_c_d1b, 1e-4, .98))
                      + w4 * l4 + w5 * l5 + shock), 1e-4, RHO_C_CAP)
    print(f"    CFR total={tot:.2f} -> {np.median(v):.3f}")
print("  rho_d legs")
for ck in (0.813, 0.852, 0.878, 0.930):
    alt = np.clip(expit(logit(np.clip(beta_ms(ck, CONF_KNOWN_SD) * d_known_true,
                                      1e-6, 1 - 1e-6))
                        + rng.normal(0, RHO_D_SHOCK_SD, N)), 1e-4, 0.995)
    print(f"    confirmed/known={ck:.3f} -> rho_d {np.median(alt):.3f}")
for kt in (0.80, 0.848, 0.862, 0.91):
    alt = np.clip(expit(logit(np.clip(d_conf_known * beta_ms(kt, KNOWN_TRUE_SD),
                                      1e-6, 1 - 1e-6))
                        + rng.normal(0, RHO_D_SHOCK_SD, N)), 1e-4, 0.995)
    print(f"    known/true={kt:.3f}      -> rho_d {np.median(alt):.3f}")
# anchor choice: the task's rule (09-26) vs the previous runs' mirror-frontier rule (09-21)
e3 = rng.normal(0, P_OBS_SD_LOGIT, N)
pm = expit(logit(E["p_obs_mirror"]) + e3)
pmw = expit(logit(W_POBS)[None, :] + (logit(E["p_obs_mirror"]) - logit(P_OBS)) + e3[:, None])
a1m = rho_d * p_bench / pm
rwm = np.clip(rho_d[:, None] * p_bench[:, None] / pmw, 1e-4, 1.0)
a1bm = W_WT.sum() / (W_WT[None, :] / rwm).sum(axis=1)
print(f"  ANCHOR CHOICE: p_obs {P_OBS:.4f} at 2026-09-26 (task rule) -> rho_c "
      f"{np.median(rho_c):.3f};  p_obs {E['p_obs_mirror']:.4f} at the 2026-09-21 mirror "
      f"frontier -> rho_c {np.median(combo(a1m, a1bm)):.3f}")
