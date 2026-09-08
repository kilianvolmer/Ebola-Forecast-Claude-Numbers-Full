#!/usr/bin/env python3
"""
Ascertainment (underreporting) NOWCAST, 2026 Bundibugyo EVD outbreak.
forecast_date 2026-09-08.  PRESENT-STATE estimate keyed to a per-country anchor_date.

Builds ONE Monte-Carlo distribution for the reporting rate rho = reported / true per
country x metric, then emits the three coherent monotone transforms:
    reporting_rate        = rho              in (0, 1]
    underreporting_rate   = 1 - rho          in [0, 1)
    underreporting_factor = 1 / rho          >= 1

All OUTBREAK figures are read from data/processed/ (nothing hard-coded): the anchor rows
and every CFR input are recomputed here from the repository by
scripts/underreporting_cfr_deconv_2026-09-08.py.  All BENCHMARKS are external and each is
cited, with a quote verified THIS RUN, in reasoning/2026-09-08_underreporting-full.md.
"""

import csv
import datetime as dt
import importlib.util
import os

import numpy as np

SEED = 20260908
N = 400_000
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", "2026-09-08_full.csv")
UG_CSV = os.path.join(REPO, "data", "processed", "uganda",
                      "numerical_data_uganda_numerical_values.csv")

FORECAST_DATE = "2026-09-08"
ANCHOR = {"DRC": "2026-09-05", "Uganda": "2026-07-28"}

rng = np.random.default_rng(SEED)


# ------------------------------------------------- recompute everything from the repo
def _load_deconv():
    p = os.path.join(REPO, "scripts", "underreporting_cfr_deconv_2026-09-08.py")
    spec = importlib.util.spec_from_file_location("deconv", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


deconv = _load_deconv()
d = deconv.load_drc(verbose=False)
ia = d["dates"].index(dt.date.fromisoformat(ANCHOR["DRC"]))
DRC_C, DRC_D, DRC_R = float(d["C"][ia]), float(d["D"][ia]), float(d["R"][ia])
assert DRC_C in d["C_obs"].values() and DRC_D in d["D_obs"].values(), "anchor interpolated"
assert ANCHOR["DRC"] not in d["fb_dates"], "anchor row is fallback-supplied"

ci, di = deconv.incidence(d["C"]), deconv.incidence(d["D"])
cia, dia = ci[: ia + 1], di[: ia + 1]
f_death = deconv.disc_gamma(4.2, 6.4)                 # B1 WHO-ERT hosp->death 4.2 +/- 6.4
conv_a = np.convolve(cia, f_death)[: ia + 1]

# (a) cumulative delay-adjusted CFR among ascertained cases (M1 Nishiura)
P_OBS_CUM = float(deconv.nishiura_cfr(DRC_C, DRC_D, cia, f_death))

# (b) NEW: the same identity applied per 4-week window (M4), so that a reporting rate
#     which changed over 16 weeks is not forced through one constant.
W = 28
lo = ia - W * ((ia + 1) // W) + 1
edges = list(range(max(0, lo), ia + 1, W)) + [ia + 1]
WIN = []
for j in range(len(edges) - 1):
    a, b = edges[j], edges[j + 1]
    if b - a < 7:
        continue
    dC, dD, ed_ = float(cia[a:b].sum()), float(dia[a:b].sum()), float(conv_a[a:b].sum())
    if dC > 0 and ed_ > 0:
        WIN.append((d["dates"][a], d["dates"][b - 1], dC, dD / ed_))
W_WT = np.array([w[2] for w in WIN])
W_POBS = np.array([w[3] for w in WIN])

print(f"DRC anchor    {ANCHOR['DRC']}: C={DRC_C:.0f} D={DRC_D:.0f} R={DRC_R:.0f} "
      f"iso={d['I'][ia]:.0f}  (crude CFR {DRC_D / DRC_C:.4f}, "
      f"resolved share {(DRC_D + DRC_R) / DRC_C:.4f})")
print(f"  mirror-carried anchor row (no re-identification): "
      f"{ANCHOR['DRC'] not in d['fb_dates']}")
print(f"  p_obs cumulative (M1 Nishiura)  = {P_OBS_CUM:.4f}")
print("  p_obs by 4-week window (M4):")
for (a, b, wt, pw) in WIN:
    print(f"    {a} .. {b}   weight dC={wt:6.0f}   p_obs,w={pw:.4f}")


def ug_anchor():
    row = None
    with open(UG_CSV) as fh:
        for r in csv.DictReader(fh):
            if r["date"] <= ANCHOR["Uganda"]:
                row = r
    return row


ug = ug_anchor()
UG_C, UG_D = float(ug["cumulative_confirmed_cases"]), float(ug["cumulative_deaths"])
assert ug["date"] == ANCHOR["Uganda"], ug["date"]
print(f"Uganda anchor {ug['date']}: C={UG_C:.0f} D={UG_D:.0f} "
      f"recoveries={ug['recoveries']} tested={ug['total_persons_tested']} "
      f"(= {float(ug['total_persons_tested']) / UG_C:.1f}/case) "
      f"active_contacts={ug['active_contacts_under_follow_up']} "
      f"admissions={ug['current_admissions']} "
      f"imported={ug['imported_cases']} local={ug['local_cases']}")


# ------------------------------------------------------------------------- helpers
def beta_ms(mean, sd, n=N):
    v = sd ** 2
    assert v < mean * (1 - mean), "sd too large for this mean"
    k = mean * (1 - mean) / v - 1.0
    return rng.beta(mean * k, (1 - mean) * k, n)


def logit(p):
    return np.log(p / (1 - p))


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def q(x):
    return {k: float(np.quantile(x, p))
            for k, p in (("lo90", .05), ("lo50", .25), ("median", .50),
                         ("hi50", .75), ("hi90", .95))}


def show(name, x):
    s = q(x)
    print(f"  {name:32s} med {s['median']:.3f}  50% [{s['lo50']:.3f},{s['hi50']:.3f}]"
          f"  90% [{s['lo90']:.3f},{s['hi90']:.3f}]")
    return s


# ============================================================================== DRC
print("\nDRC")

# --- p_obs : delay-adjusted CFR among ASCERTAINED cases -----------------------------
# From scripts/underreporting_cfr_deconv_2026-09-08.py at anchor 2026-09-05 (C=6604,
# D=3175, R=1548):  crude 0.4808 | Nishiura (u_T=0.9531) 0.5045 | joint deaths+recoveries
# Poisson MLE at kappa_hat=0.548 -> 0.5045 | free-delay back-calculation: full 0.517 /
# mature 0.526 / 12wk 0.529 / 9wk 0.526 / 7wk 0.512 / 5wk 0.503 -- and for the FIRST TIME
# the 9-week and 7-week windows are IDENTIFIED (delay sd 4.81 d and 3.36 d) instead of
# pegging the 30-day bound | kappa fixed 0.4/0.5/0.6/0.8/1.0 -> 0.461/0.490/0.520/0.583/
# 0.643 | post-mortem mixture phi .2/.35/.5 -> 0.500/0.496/0.492 | delay sensitivity:
# fast 2.5/4.0 -> 0.494, onset-basis 7.5/6.8 -> 0.526, slow 9.0/5.0 -> 0.537 |
# deaths-only LS 0.556, joint LS no-kappa 0.634 (upper outliers, not weighted).
#   Expanding-window cCFR: .508 (07-22) .489 .493 .504 .508 .507 .508 (09-02)
#   .504 (09-05 ANCHOR) -- an EIGHT-reading plateau inside 0.489-0.508, the last four
#   readings inside 0.004 of each other.
# The logit sd is tightened 0.212 -> 0.208: the plateau is now eight readings long, the
# free-delay back-calculation range narrowed from 0.515-0.542 to 0.503-0.529 and became
# identified on two windows, and the two completeness diagnostics (kappa_hat, resolved
# share) now AGREE and both rose, resolving last run's uncertainty #11.
P_OBS_SD_LOGIT = 0.208
eps = rng.normal(0, P_OBS_SD_LOGIT, N)     # ONE shared delay/model shock, see below
p_obs_cum = expit(logit(P_OBS_CUM) + eps)
show("p_obs cumulative (M1)", p_obs_cum)
# the same shock is applied to every window, so the cumulative and window-decomposed
# routes stay coherent draw-by-draw rather than being two independent guesses
p_obs_win = expit(logit(W_POBS)[None, :] + eps[:, None])

# --- p_bench : CFR under COMPLETE ascertainment ------------------------------------
# MOVED DOWN 0.400 -> 0.390 (sd 0.065 -> 0.068) on TWO NEW, INDEPENDENT, SPECIES-SPECIFIC
# meta-analytic benchmarks found and verified this run:
#   Izudi J. & Bajunirwe F., J Infect Public Health 2024;17(1):25-34 -- meta-analysis of
#     42 outbreaks in 16 countries, 1976-2022: "Bundibugyo virus (CFR=32.8%, 95% CI
#     25.8-40.2)"  [overall pooled Ebola CFR 60.6%, 95% CI 51.6-69.4]
#   Nyakarahuka L. et al., BMC Infect Dis 2016;16:708: "Bundibugyo ebolavirus was 34%"
#     [weighted-average EVD CFR 65.0%, 95% CI 54.0-76.0]
# against the case-weighted pool of the two primary BDBV investigations, both re-verified:
#   Uganda 2007 (Wamala, EID 2010;16(7)): "Overall, 39 of the 116 persons with confirmed
#     and probable EHF died (CFR 34%)"                              -> 39/116 = 0.336
#   DRC 2012 Isiro (Kratz, PLOS One 2015): "36 confirmed, 21 probable and 5 suspect
#     cases, including 34 fatalities (CFR 54,8%)"                    -> 34/62  = 0.548
#   case-weighted pool (39+34)/(116+62) = 73/178                                = 0.410
# A per-case probability is properly estimated by CASE-weighting (0.410), not by pooling
# outbreak-level proportions (~0.33), so the case-weighted figure stays the primary
# estimator; but two published pooled estimates at 0.328/0.34 are real downward pressure
# that must be carried, and both routes are anyway CFRs among ASCERTAINED cases in ledgers
# that were themselves incomplete and whose probable class was fatal-community-dominated
# (Isiro: "The CFR for community cases was 55.9%, i.e. 93.8% for probable and 22.2% for
# confirmed cases"), which biases every one of them UP as an estimate of the CFR under
# COMPLETE ascertainment.  Hence 0.390, with sd widened to 0.068 to span the genuine
# 0.33-vs-0.41 disagreement; 90% ~ 0.281-0.502, still inside CEPI's verified "case
# fatality rates of between 30 percent and 50 percent".
p_bench = beta_ms(0.390, 0.068)
show("p_bench (BDBV, complete asc.)", p_bench)

# --- D2 : death reporting rate = (confirmed / known) x (known / true) --------------
# (a) confirmed/known.  Anchors:
#     DRC 2018-20 (WHO final tally, re-verified): "Total of 3481 cases (3323 confirmed,
#       158 probable). Of these, 2299 people died and 1162 survived." -> at most 158
#       probable among 2299 deaths -> confirmed share of known deaths >= 0.931
#     Red Cross SDB study, eastern DRC 2018-19 (Warsame, BMC Med 2023;21:484): oral-swab
#       collection "93.6%" complete for community deaths; "99%" of "14,624 dispatch
#       alerts" responded to, "89% within 24 h"; but only "61% of SDBs were successful"
#       overall (90.5% for confirmed cases), "12.5%" of alerts met community/family
#       non-acceptance, and "local insecurity and interruptions to the EVD response were
#       associated with higher odds of failure" (Feb-May 2019).
#     BDBV-specific counter-anchors, far worse: Uganda 2007 17/39 -> 0.436; Isiro 2012
#       (9/18 ETC-confirmed + 4/18 community-confirmed) 13/34 -> 0.382.
#     NUDGED 0.872 -> 0.876.  A larger nudge than last week's +0.002 because the evidence
#       that was ambiguous then has resolved in the favourable direction: the outcome-
#       resolved share rose for a FIFTH consecutive week (0.705 -> 0.7152), the recovery-
#       column completeness kappa_hat ROSE 0.531 -> 0.548 (last week it fell while the
#       resolved share rose - the two now agree), the share of resolved outcomes that are
#       deaths fell 0.683 -> 0.672, and 19 of 19 values the previous run had to
#       re-identify mechanically are now carried with their own labels and match EXACTLY.
#     Still far below the 0.93 modern anchor: the confirmed-death load is ~11x the 2018-20
#       daily average (2299/694 = 3.3/day), the zone is insecure/M23-affected, and the
#       reported column is CONFIRMED-only, which by the DRC 10th-outbreak case definition
#       ("Suspected case in a person who is dead and has an epidemiologic link to Ebola" =
#       PROBABLE; Medley, MMWR 2020;69:14-19) structurally excludes unswabbed deaths.
d_conf_known = beta_ms(0.876, 0.066)
# (b) known/true: deaths that never generate ANY alert - concealed or unsafe burials,
#     distrust-driven avoidance, deaths in insecure/M23-affected zones.  "Of the total
#     deaths (1147) currently listed in surveillance systems, approximately two thirds
#     (68%) occurred outside of ETCs" (WHO DON 2019-05-16), i.e. where an alert is
#     optional; and BDBV community deaths that escape testing are real deaths, not
#     misclassification (Isiro probable-community CFR 93.8%).  NUDGED 0.857 -> 0.860: the
#     alert/isolation net stayed broad (isolation census 851 at the anchor, close to its
#     series high of 896) WHILE the confirmation rate recovered from 69.6 to 80.4/day, so
#     the late-August funnel backlog drained rather than being abandoned.  There is still
#     NO in-repo measurement of this quantity, so sd stays deliberately wide at 0.075.
d_known_true = beta_ms(0.860, 0.075)
# structural shock 0.105 -> 0.100: the confirmation-funnel DIRECTION ambiguity that forced
# last run's widening is half-resolved (the census/confirmation-rate ratio fell from its
# 12.88 d peak on 08-28 back to 10.58 d, with confirmations recovering), and the two
# completeness diagnostics stopped disagreeing.
rho_d_drc = np.clip(
    expit(logit(np.clip(d_conf_known * d_known_true, 1e-6, 1 - 1e-6))
          + rng.normal(0, 0.100, N)), 1e-4, 0.99)
show("rho_d DRC (D2)", rho_d_drc)

# --- D1 : cases via the CFR identity  p_obs = (rho_d / rho_c) * p_true --------------
# Russell (BMC Med 2020;18:332), verified this run: "the ratio of this baseline CFR to the
# dCFR estimate to produce daily estimates of the proportion of unreported cases".  That
# is the rho_d = 1 special case; generalised here to rho_c = rho_d * p_bench / p_obs.
rho_c_d1 = np.clip(rho_d_drc * p_bench / p_obs_cum, 1e-4, 0.98)
show("D1 rho_c (cumulative CFR)", rho_c_d1)

# --- D1b : NEW -- the same identity applied per 4-week window, then recombined -------
# Applying one cumulative cCFR to a 16-week ledger assumes ascertainment was constant.
# Dalziel (PLoS NTD 2018;12(1):e0006161) measured the opposite: "Reporting rates increased
# over the course of the epidemic in all districts in the data".  Per window w,
#     rho_c,w = clip(rho_d * p_bench / p_obs,w , <= 1)
# and the cumulative reporting rate is the TRUE-case-weighted (harmonic) recombination
#     rho_c = sum_w dC_w / sum_w (dC_w / rho_c,w),
# which is what "reported / true" means for a cumulative total.  The window p_obs,w run
# 0.275 -> 0.472 -> 0.564 -> 0.526, i.e. the CFR excess built up and has now started to
# ease; the recombination comes out BELOW the cumulative form, because the badly-ascertained
# middle windows carry more true cases than the cumulative average implies.
rc_w = np.clip(rho_d_drc[:, None] * p_bench[:, None] / p_obs_win, 1e-4, 1.0)
rho_c_d1b = np.clip(W_WT.sum() / (W_WT[None, :] / rc_w).sum(axis=1), 1e-4, 0.98)
show("D1b rho_c (window-decomp.)", rho_c_d1b)

# --- D4 : analogue prior on EVD case reporting rate --------------------------------
#   Gignoux (EID 2015;21(12):2265-7) Chapman capture-recapture, Montserrado 2014: 227
#     MOHSW + 99 ETU records, 25 overlapping, "876 (95% CI 608-1,143)" -> 227/876 = 0.26
#     on the MOHSW list alone, 301/876 = 0.34 on the union (Dalziel cites 0.33);
#   Meltzer (MMWR Suppl 2014;63(3)) "A potential underreporting correction factor of 2.5
#     also was calculated" -> 0.40;
#   Dalziel districts on 2014-10-20: "0.68" W. Area Urban, "0.55, 0.27 and 0.33, for
#     Western Area Rural, Bombali, and Bo respectively", rising so that "by March 30, 2015,
#     reporting rates in all districts were estimated to be at or above Scarpino et al.'s
#     estimate of 0.83";
#   Worden (PLOS NTD 2019;13(8):e0007512), DRC-specific: "we estimated the proportion of
#     reported cases (out of all known cases) in DRC to range from a low of 68% to a high
#     of 96%";
#   Gayedyu-Dennis (J Infect Dis 2022;227(7):878-887), PREVAIL Liberia: "Among the 1909
#     contacts, 1687 (88%) were uninfected and 222 (12%) were infected; 115 (6%) had
#     paucisymptomatic or asymptomatic EBOV infection and 107 (6%) had unrecognized EVD" --
#     i.e. unrecognised SYMPTOMATIC EVD equal to 6% of a followed household-contact cohort.
#     (The previous run turned this into a "0.83 ascertainment ceiling" via a 107/623
#     ratio that the paper does not support; corrected to a direction-only signal.)
#   HELD at 0.608 (sd 0.133).  Last run raised it +0.003 on the ground that Dalziel's
#   maturation effect needs a DECLINING epidemic and one had finally arrived (69.6/d over
#   7 d < 78.7 over 14 d < 85.5 over 21 d).  That did NOT persist: the ledger is now FLAT
#   at 80.4 / 77.9 / 79.0 / 82.5 cases/day over 7/14/21/28 days, and the week-on-week rate
#   turned back UP (75.3 -> 80.4/d).  So the premise for a further nudge is absent.  What
#   does still stand is response maturity independent of the trajectory - 16 weeks in, five
#   consecutive weeks of rising outcome resolution, kappa_hat up, and a materially repaired
#   data pipeline - which is why the level is held rather than reverted.
rho_c_d4 = beta_ms(0.608, 0.133)
show("D4 rho_c (analogue prior)", rho_c_d4)

# non-circular cross-check: invert the CFR identity through the ANALOGUE prior
xchk = np.clip(rho_c_d4 * p_obs_cum / p_bench, 0, 1)
print(f"  [check] D4-implied rho_d = rho_c_D4 * p_obs/p_bench median {np.median(xchk):.3f}"
      f"   vs D2 mechanistic build {np.median(rho_d_drc):.3f}"
      f"   (gap {abs(np.median(xchk) - np.median(rho_d_drc)):.3f})")

# --- combine the case routes on the logit scale + D3 structural shock ---------------
# CFR route 0.60 total, split 0.36 cumulative (D1) / 0.24 window-decomposed (D1b);
# analogue prior 0.40 (D4).  Structural shock 0.185 -> 0.180 (D3):
#   * The funnel-DIRECTION ambiguity that forced last run's widening is half-resolved.
#     The suspect-isolation census / 7-day-confirmation-rate ratio peaked at 12.88 d on
#     2026-08-28 (the previous anchor) and has since fallen to 10.58 d, with the
#     confirmation rate recovering 69.6 -> 80.4/day while the census stayed near its high
#     (851 vs a series high of 896).  That is the signature of a THROUGHPUT backlog that
#     drained - i.e. last run's "Reading B" - rather than of a genuine epidemiological
#     decline, and it drained rather than being written off.
#   * A NEW three-way ambiguity replaces it and is why the narrowing is only -0.005: the
#     7-day incremental CFR has fallen 0.555 -> 0.510 -> 0.469 and is for the first time
#     BELOW the cumulative crude CFR (0.4808).  With incidence flat, that is a real cohort
#     signal, but it is equally consistent with (i) better case ascertainment, (ii) a
#     genuinely falling true CFR from better/earlier care, and (iii) death ascertainment
#     deteriorating.  (i) helps rho_c, (ii) is neutral for rho_c but means p_bench should
#     be lower still, (iii) hurts rho_d.  The rising kappa_hat / resolved share argue
#     against (iii); nothing in an aggregate series separates (i) from (ii).
#   * `national_suspected_cases_under_investigation` is now dark for 32 days (last value
#     13 393 on 2026-08-04, ~3.37 pending investigations per confirmed case).  It is the
#     one indicator that would settle the question above.
#   * Polonsky (EID 2021;27(12):3063-3072) unilist capture-recapture, DRC 2018-2020,
#     "913 confirmed and 10 probable EVD case-patients", "74,181 contacts to trace":
#     contact tracing "identified almost all (n = 792, 99%) of case-patients with any
#     contacts but only half (n = 207, 48%) of case-patients with infected contacts".
#     (Re-verification this run gives 913, not the 923 the previous run "corrected" it to.)
#   * The 07-21 -> 07-22 harmonisation batch (+369 cases, +236 deaths, batch CFR 0.640).
w1, w2, w3 = 0.36, 0.24, 0.40
lc = (w1 * logit(np.clip(rho_c_d1, 1e-4, 0.98))
      + w2 * logit(np.clip(rho_c_d1b, 1e-4, 0.98))
      + w3 * logit(np.clip(rho_c_d4, 1e-4, 0.98)))
rho_c_drc = np.clip(expit(lc + rng.normal(0, 0.180, N)), 1e-4, 0.97)
show("rho_c DRC (combined)", rho_c_drc)

print(f"  implied true cases  {DRC_C / np.median(rho_c_drc):7.0f} "
      f"(90% {DRC_C / np.quantile(rho_c_drc, .95):.0f}-"
      f"{DRC_C / np.quantile(rho_c_drc, .05):.0f})  vs {DRC_C:.0f} reported")
print(f"  implied true deaths {DRC_D / np.median(rho_d_drc):7.0f} "
      f"(90% {DRC_D / np.quantile(rho_d_drc, .95):.0f}-"
      f"{DRC_D / np.quantile(rho_d_drc, .05):.0f})  vs {DRC_D:.0f} reported")
tcfr = np.median((DRC_D / rho_d_drc) / (DRC_C / rho_c_drc))
print(f"  implied TRUE crude CFR {tcfr:.3f} (reported crude {DRC_D / DRC_C:.3f});  "
      f"coherence: true_CFR x p_obs/crude = "
      f"{tcfr * P_OBS_CUM / (DRC_D / DRC_C):.3f} vs p_bench 0.390")

# =========================================================================== Uganda
print("\nUganda")
# HELD at the previous run's parameterisation.  The Uganda inputs are BYTE-IDENTICAL for
# the third week running: numerical_data_uganda_cases.csv and
# numerical_data_uganda_numerical_values.csv are unchanged, and the ONLY change anywhere in
# the Uganda folder is the metadata string dashboard_updated_relative, "Updated 35 days
# ago" -> "Updated 42 days ago".  Elapsed time is NOT evidence about this quantity: the
# target is a PERMANENT, May-June-phase undercount (mild cases that never presented while
# transmission was live) of a ledger frozen at the 2026-07-28 anchor.  Seven more days of a
# stale dashboard neither adds nor removes any of those cases.
#
# The CFR route gives NO evidence of case under-ascertainment: all 20 outcomes are resolved
# (18 recoveries + 2 deaths), so p_obs = 2/20 = 0.100 with no delay adjustment needed --
# far below p_bench 0.390 and below the 40% among acute-confirmed BDBV cases in Uganda 2007
# (MacNeil, EID 2010;16(12)).  p_bench/p_obs = 3.9 exceeds 1 even at the Clopper-Pearson
# upper bound (0.390/0.317 = 1.23), so the identity would imply rho_c > rho_d, i.e. mild
# cases were CAPTURED.  It is therefore a qualitative upward signal only, never a
# multiplier.  The estimate rests on the in-repo surveillance-performance metrics:
#   594/604 alerts verified (98.3%); 821/831 contacts completed 21-day follow-up (98.8%);
#   0 active contacts; 0 current admissions; 3525 persons tested = 176 per confirmed case;
#   5465 travellers screened; 15 imported / 5 locally acquired; last new confirmed case
#   2026-06-21 -- 37 days before the anchor and 79 days before forecast_date.
# Residual: Gayedyu-Dennis (PREVAIL) found unrecognised symptomatic EVD equal to 6% of a
#   followed household-contact cohort, which is why the median is not driven towards 1.
rho_c_ug = beta_ms(0.880, 0.087)
show("rho_c Uganda", rho_c_ug)

# Deaths: outcome recording among KNOWN cases is complete (20 = 18 + 2), so missed deaths
# can only come from ENTIRELY missed cases, which are selected towards mild illness -- a
# fatal VHF in a district under declared-outbreak surveillance is very likely to generate
# one of the 604 alerts.  Modelled explicitly:
missed_cases = UG_C * (1.0 / np.clip(rho_c_ug, 1e-3, 1) - 1.0)
cfr_missed = beta_ms(0.20, 0.08)   # below the BDBV benchmark: fatal cases alert
p_found = beta_ms(0.55, 0.15)      # post-mortem detection in a declared-outbreak district
missed_deaths = missed_cases * cfr_missed * (1.0 - p_found)
rho_d_ug = np.clip(UG_D / (UG_D + missed_deaths), 1e-4, 0.995)
show("rho_d Uganda", rho_d_ug)

print(f"  implied true cases  {UG_C / np.median(rho_c_ug):5.1f} "
      f"(90% {UG_C / np.quantile(rho_c_ug, .95):.1f}-"
      f"{UG_C / np.quantile(rho_c_ug, .05):.1f})  vs {UG_C:.0f} reported")
print(f"  implied true deaths {UG_D / np.median(rho_d_ug):5.1f} "
      f"(90% {UG_D / np.quantile(rho_d_ug, .95):.1f}-"
      f"{UG_D / np.quantile(rho_d_ug, .05):.1f})  vs {UG_D:.0f} reported")

# ======================================================================== write CSV
rows = []
for country, metric, draws in (("DRC", "cases", rho_c_drc),
                               ("DRC", "deaths", rho_d_drc),
                               ("Uganda", "cases", rho_c_ug),
                               ("Uganda", "deaths", rho_d_ug)):
    s = q(draws)
    # round reporting_rate FIRST, then derive the other two from the ROUNDED values with
    # the tails flipped, so all three rows agree exactly at the printed precision.
    r = {k: round(v, 3) for k, v in s.items()}
    a = ANCHOR[country]
    rows.append([FORECAST_DATE, a, country, metric, "reporting_rate",
                 f"{r['median']:.3f}", f"{r['lo50']:.3f}", f"{r['hi50']:.3f}",
                 f"{r['lo90']:.3f}", f"{r['hi90']:.3f}"])
    rows.append([FORECAST_DATE, a, country, metric, "underreporting_rate",
                 f"{1 - r['median']:.3f}", f"{1 - r['hi50']:.3f}", f"{1 - r['lo50']:.3f}",
                 f"{1 - r['hi90']:.3f}", f"{1 - r['lo90']:.3f}"])
    rows.append([FORECAST_DATE, a, country, metric, "underreporting_factor",
                 f"{1 / r['median']:.2f}", f"{1 / r['hi50']:.2f}", f"{1 / r['lo50']:.2f}",
                 f"{1 / r['hi90']:.2f}", f"{1 / r['lo90']:.2f}"])

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "country", "metric", "quantity",
                "median", "lo50", "hi50", "lo90", "hi90"])
    w.writerows(rows)
print(f"\nwrote {OUT_CSV}  ({len(rows)} rows)")

# ------------------------------------------------------- sensitivity grid (reasoning)
print("\nsensitivity: combined DRC rho_c under alternative benchmark / model choices")
base_d4 = logit(np.clip(rho_c_d4, 1e-4, 0.98))
shock = rng.normal(0, 0.180, N)


def combo(d1, d1b):
    return np.clip(expit(w1 * logit(np.clip(d1, 1e-4, .98))
                         + w2 * logit(np.clip(d1b, 1e-4, .98))
                         + w3 * base_d4 + shock), 1e-4, 0.97)


for pb in (0.30, 0.328, 0.35, 0.390, 0.410, 0.45, 0.50):
    a1 = rho_d_drc * pb / p_obs_cum
    rw = np.clip(rho_d_drc[:, None] * pb / p_obs_win, 1e-4, 1.0)
    a1b = W_WT.sum() / (W_WT[None, :] / rw).sum(axis=1)
    print(f"  p_bench={pb:.3f} -> rho_c {np.median(combo(a1, a1b)):.3f}"
          f"   (D1 alone {np.median(np.clip(a1, 0, .98)):.3f},"
          f" D1b alone {np.median(np.clip(a1b, 0, .98)):.3f})")
for po in (0.46, 0.4808, 0.5045, 0.53, 0.56):
    e2 = rng.normal(0, P_OBS_SD_LOGIT, N)
    pv = expit(logit(po) + e2)
    pvw = expit(logit(W_POBS)[None, :] * (logit(po) / logit(P_OBS_CUM)) + e2[:, None])
    a1 = rho_d_drc * p_bench / pv
    rw = np.clip(rho_d_drc[:, None] * p_bench[:, None] / pvw, 1e-4, 1.0)
    a1b = W_WT.sum() / (W_WT[None, :] / rw).sum(axis=1)
    print(f"  p_obs={po:.4f}  -> rho_c {np.median(combo(a1, a1b)):.3f}")
for m4 in (0.50, 0.55, 0.608, 0.65, 0.70):
    alt = logit(np.clip(beta_ms(m4, 0.133), 1e-4, .98))
    v = np.clip(expit(w1 * logit(np.clip(rho_c_d1, 1e-4, .98))
                      + w2 * logit(np.clip(rho_c_d1b, 1e-4, .98))
                      + w3 * alt + shock), 1e-4, 0.97)
    print(f"  D4 mean={m4:.3f} -> rho_c {np.median(v):.3f}")
print("  weight on the window-decomposed route (D1b) vs the cumulative one (D1):")
for wb in (0.0, 0.12, 0.24, 0.36, 0.60):
    wa = 0.60 - wb
    v = np.clip(expit(wa * logit(np.clip(rho_c_d1, 1e-4, .98))
                      + wb * logit(np.clip(rho_c_d1b, 1e-4, .98))
                      + w3 * base_d4 + shock), 1e-4, 0.97)
    print(f"    D1={wa:.2f} / D1b={wb:.2f} -> rho_c {np.median(v):.3f}")
for ck in (0.82, 0.876, 0.93):
    alt = np.clip(expit(logit(np.clip(beta_ms(ck, 0.066) * d_known_true, 1e-6, 1 - 1e-6))
                        + rng.normal(0, 0.100, N)), 1e-4, 0.99)
    print(f"  confirmed/known={ck:.3f} -> rho_d {np.median(alt):.3f}")
for kt in (0.80, 0.860, 0.91):
    alt = np.clip(expit(logit(np.clip(d_conf_known * beta_ms(kt, 0.075), 1e-6, 1 - 1e-6))
                        + rng.normal(0, 0.100, N)), 1e-4, 0.99)
    print(f"  known/true={kt:.3f}      -> rho_d {np.median(alt):.3f}")
