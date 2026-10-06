#!/usr/bin/env python3
"""
PRESENT-STATE UNDERREPORTING (ascertainment) NOWCAST -- DR Congo, 2026 Bundibugyo EVD.
forecast_date 2026-10-06   |   anchor_date 2026-10-02   |   country: DRC only.

Builds ONE Monte-Carlo distribution for the reporting rate rho = (ever reported)/(true)
per metric, then emits the three coherent monotone transforms of that SAME distribution:

    reporting_rate        = rho            in (0, 1]
    underreporting_rate   = 1 - rho        in [0, 1)
    underreporting_factor = 1 / rho        >= 1

The third is literally Gibbons' multiplication factor, "MF = 100/(percentage reported)".
Because the transforms are monotone, quantiles map directly and the bounds SWAP sides:
    underreporting_rate   loX = 1 - reporting_rate hiX
    underreporting_factor hiX = 1 / reporting_rate loX
Rounding is done ONCE, on reporting_rate, and the other two rows are derived from the
ROUNDED reporting-rate quantiles, so the three rows are the same distribution exactly at
the printed precision.

EVERY current-outbreak figure is recomputed from data/processed/ by
`underreporting_evidence_2026-10-06.py`.  Nothing about this outbreak's case or death
counts is hard-coded or taken from the web.  Every EXTERNAL number below is a benchmark,
a surveillance-performance indicator or an external MODEL-BASED ASCERTAINMENT ESTIMATE,
each cited inline and, with URL and fetch date, in
reasoning/2026-10-06_underreporting-full.md.

Every judgement call is a NAMED CONSTANT in the PARAMETERS block, with its evidence and
the direction each piece of evidence pushed it.
"""

import csv
import datetime as dt
import importlib.util
import os

import numpy as np

SEED = 20261006
N = 400_000
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", "2026-10-06_full.csv")
FORECAST_DATE = "2026-10-06"
COUNTRY = "DRC"

rng = np.random.default_rng(SEED)

# ======================================================== PARAMETERS (every judgement)
# "PRIOR" = the value published by the 2026-09-29 run.

# --- p_obs: delay-adjusted CFR among ASCERTAINED cases ------------------------------
# CENTRE is computed from the repository, not set here.  Only its logit spread is a
# judgement.
# PRIOR 0.205.  NARROWED to 0.200:
#   (+) the joint deaths+recoveries Poisson MLE now agrees with the Nishiura estimator to
#       four decimals (0.4978 vs 0.4978), the closest agreement of the run history;
#   (+) the outcome-resolved share posted its largest weekly gain of the outbreak,
#       0.7327 -> 0.7454 (+0.0127), and D/(D+R) fell 0.6595 -> 0.6483, so the crude CFR's
#       censoring bias is the smallest it has been;
#   (+) kappa_hat rose again, 0.5513 -> 0.5696, and the free-delay back-calculation is
#       identified on 5 of 8 windows with theta narrowed to 0.464-0.519;
#   (+) the ENTIRE anchor region is now carried by the authoritative GitHub mirror, so the
#       scrape-provenance caveat that widened this term for four runs is gone;
#   (-) against: the expanding-window cCFR has now declined for a SIXTH reading
#       (0.5084 -> 0.4978).  The drift is real but decelerating (-0.0008 this week against
#       -0.0013 last), so the spread is narrowed only slightly, not re-centred.
P_OBS_LOGIT_SD = 0.200

# --- p_bench: BDBV CFR under COMPLETE ascertainment ---------------------------------
# PRIOR mean 0.370, sd 0.078.  MEAN HELD; sd WIDENED to 0.082.
# Held because no new BDBV CFR evidence arrived.  The mean rests on B3g (de Padua &
# Akhmetzhanov, EID 2026;32(10)), the only ascertainment-ADJUSTED BDBV CFR: 0.314
# (95% CrI 0.218-0.428) pre-intervention, 0.251 post, with ~15% of cases under-ascertained,
# which pools the two primary BDBV investigations at 0.349 rather than their uncorrected
# 0.410; offset upward by B3c's in-ETC 0.50 at Isiro and B3f's +3.8 pp/day diagnostic-delay
# coefficient, and kept near the case-weighted pool rather than the outbreak-level
# meta-analytic pools (B3d 0.328, B3e 0.34, B3f 0.248).
# WIDENED because a new source sits above the whole supported range: the epiforecasts
# BVDOutbreakSize model (X1) posts a CFR per infection of 0.46-0.51 (30% CrI), 0.37-0.59
# (90%) for THIS outbreak -- i.e. essentially the observed confirmed-case CFR, implying NO
# CFR excess at all.  Its own limitations page says the CFR posterior "largely track[s]"
# its prior, so it is not treated as a measurement and does not move the mean; but it is a
# serious, current, outbreak-specific source at 0.485 and it belongs in the upper tail.
P_BENCH_MEAN, P_BENCH_SD = 0.370, 0.082

# --- rho_d leg 1: confirmed / KNOWN deaths (Gibbons "underreporting") ---------------
# PRIOR 0.852 (sd 0.070).  MEAN HELD; sd WIDENED to 0.072 for staleness.
# The derivation is unchanged (S1, MMWR 2026;75:554-556, indicators as of 2026-08-21):
# deaths inside an ETU are confirmed by construction, so with a = ETU share of KNOWN
# deaths and q = P(a known out-of-ETU death is ever confirmed),
#     (1-a)q / (a + (1-a)q) = 0.59  =>  a = 0.41q/(0.59+0.41q),
#     confirmed/known = a + (1-a)q.
# q = 0.77 (S1's measured 72% of validated alerts laboratory-tested, shaded up because the
# target is EVER confirmed and fatal alerts attract post-mortem swabbing, shaded down by
# S1's 49% SDB-team coverage and B13's 1.73x insecurity odds of burial failure) gives
# confirmed/known = 0.850; blended 0.75/0.25 with the mature-response analogue 0.878
# (B4's >=0.931 bound, B13's 93.6% swab completion) -> 0.857, published at 0.852.
# WIDENED only: S1's indicators are now 6 weeks old (as of 2026-08-21, anchor 2026-10-02)
# and nothing published since re-measures SDB coverage or alert testing.  WHO DON618
# (X2, 2026-09-25) re-states "the continuous high rate of deaths occurring in communities"
# but puts no number on confirmation, so it confirms the level rather than moving it.
CONF_KNOWN_MEAN, CONF_KNOWN_SD = 0.852, 0.072

# --- rho_d leg 2: KNOWN / TRUE deaths (Gibbons "under-ascertainment") ---------------
# PRIOR 0.848 (sd 0.078).  NUDGED DOWN to 0.845 and WIDENED to 0.082.
# Down a little and wider on the low side because of two new sources:
#   X2 (WHO DON618, 2026-09-25): "the continuously high CFR, and especially the continuous
#      high rate of deaths occurring in communities, highlights the seriousness of the
#      disease and the persistent challenges in timely case detection"; "conflict,
#      insecurity, displacement, and limited access to basic services continue to affect
#      outbreak control ... hamper surveillance, case finding, contact tracing".
#   X3 (WHO IHR Emergency Committee, 2nd meeting report, 2026-08-28): "some affected areas
#      remain outside government control or are subject to insecurity limiting surveillance
#      and response operations".
# Held UP, and the move kept small, by X3's explicit finding that "Deaths are considered a
# more reliable indicator of epidemic growth, given higher relative ascertainment of fatal
# outcomes" -- the first external, outbreak-specific statement of the case/death asymmetry
# this task asserts -- and by the fact that 59% of CONFIRMED deaths occur outside an ETU,
# which proves community deaths reach and pass through the system at scale.
# There is still no measurement of this quantity anywhere, so the sd stays wide.
KNOWN_TRUE_MEAN, KNOWN_TRUE_SD = 0.845, 0.082

# --- structural shock on rho_d -------------------------------------------------------
# PRIOR 0.100.  WIDENED to 0.105.
# Narrowing: the 2026-09-23/24/25 isolation-census halving that the previous run carried as
# UNVERIFIED is resolved -- the mirror now carries 893/848/828, so the scrape was the
# artefact and the census never halved; and the previous run's anchor row is confirmed
# unrevised, with its missing recovered cells filled in.
# Widening, and by more: the external model-based estimate X1 implies, at face value, a
# death reporting rate near 0.45 (its CFR per infection of ~0.485 against ~18 200 estimated
# infections).  That implication is DERIVATIVE -- it follows from assuming the true CFR
# equals the observed one, i.e. zero CFR excess, which contradicts M6 and every BDBV
# benchmark -- so it does not move the centre, but it is a live pessimistic tail.
RHO_D_SHOCK_SD = 0.105

# --- D4: external analogue prior on the EVD CASE reporting rate ---------------------
# HELD at Beta(0.608, 0.133) for a SIXTH run.  D4 is by construction an EXTERNAL analogue,
# quasi-independent of this outbreak's own data, and nothing external to this outbreak
# changed this week.  Anchors: Gignoux capture-recapture 0.26 (0.34 on the union of lists);
# CDC/Meltzer 0.40; B6's Sierra Leone districts 0.27-0.68 in Oct 2014 rising to >=0.83 by
# Mar 2015; Scarpino 0.83; B12's DRC-specific 0.68-0.96; B9's 6% unrecognised symptomatic
# EVD; B3g's species-matched 0.85 (95% CrI 0.68-0.97) with a serosurvey cross-check at 0.79.
# One thing that was pushing it UP last week has weakened: the case decline stalled
# (7-day rate 84.4 -> 71.6 -> 53.6 -> 64.7/day), so B6's maturation premise is again only
# partly met.  Its WEIGHT falls instead (see WEIGHTS), because this outbreak now has its
# own model-based ascertainment estimate and no longer needs the analogue to carry 0.35.
D4_MEAN, D4_SD = 0.608, 0.133

# --- D5: this outbreak's own surveillance funnel (two Gibbons legs) -----------------
# leg B = P(ever confirmed | validated alert).  HELD at Beta(0.78, 0.07): anchored on S1's
# measured 72% of validated alerts laboratory-tested, shaded up because the target is EVER
# reported, shaded down because a test performed is not a result entering the national
# confirmed column and only 83% of alerts are investigated within 24 h.  No new measurement.
D5_LEGB_MEAN, D5_LEGB_SD = 0.78, 0.07
# leg A = P(a true symptomatic BDBV case ever becomes a validated alert / reaches care).
# PRIOR Beta(0.78, 0.10).  LOWERED to 0.76 and WIDENED to 0.11.
#   DOWN: X3 (IHR EC, 2026-08-28) -- "only approximately 20% of BVD cases being identified
#   through the follow up of listed contacts, and 40% of the BVD cases eventually linked to
#   a chain of transmission".  Sixty per cent of confirmed cases cannot be linked to any
#   chain at all, which is direct evidence of missing intermediate cases, and it is a
#   harder number than S1's 15-20%-previously-known-as-contacts.
#   UP, partially offsetting: the contact net is measurably growing.  X3 reports "the
#   average of 13 listed contacts per BVD case" against S1's 10.6 as of 2026-08-21, and
#   WHO DON618 (X2, 2026-09-25) reports 32 342 contacts requiring follow-up against DON617's
#   24 719 on 2026-09-10 (+31%) over a fortnight in which confirmed incidence FELL -- so
#   contacts listed per case rose substantially.  Monitoring coverage is roughly held
#   (85.3% -> 83.4% seen in the previous 24 h).
#   Bounded above as before: BDBV disease is severe enough that most symptomatic cases
#   eventually seek care, the in-repo alert pipeline is large, and B9 found unrecognised
#   symptomatic EVD equal to only 6% of an intensively followed contact cohort.
D5_LEGA_MEAN, D5_LEGA_SD = 0.76, 0.11

# --- D6 (NEW): an external MODEL-BASED ascertainment estimate for THIS outbreak -----
# X1: epiforecasts "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak",
# dev build, DATA CUT-OFF 2026-09-27 -- a joint Bayesian renewal model fitted to the same
# INRB-UMIE/INSP ledger this repository mirrors.  Verified statement: "Against the 8116
# laboratory-confirmed cases by the cut-off that is roughly 1.5-3.2x as many infections, so
# confirmed cases are estimated to capture only a small share of the outbreak", with the
# infection posterior "30% 16574-19815, 60% 14885-21957, 90% 12371-26103".
# ONLY THE RATIO IS USED.  No case or death count is taken from the web; that their 8116
# equals this repository's 2026-09-27 value is recorded as corroboration, not as an input.
# Multiplier M = infections / confirmed-by-cut-off: median 18194.5/8116 = 2.242,
# 90% interval [1.5, 3.2].  Lognormal fit to X1 alone: log-median 0.8074, log-sd from the
# two tails 0.2443 (low) and 0.2163 (high) -> 0.230.
# WIDENED to 0.270 so that D6 spans the VINTAGE DISAGREEMENT within this same modelling
# family rather than only X1's own posterior: X3 (WHO IHR Emergency Committee, 2nd meeting
# report, 2026-08-28) summarised "available modelling" as "substantial under-ascertainment
# may be occurring, with the true number of infections potentially three- to four-fold
# higher".  That is the same family of models six weeks earlier and it is markedly more
# pessimistic than X1's current 1.5-3.2x.  Newer supersedes older, so the MEDIAN is not
# moved; but a 90% interval that excluded a WHO Emergency Committee's own stated scenario
# would be overconfident.  At log-sd 0.270 the implied 90% multiplier range is 1.44-3.50x,
# which reaches the bottom of the EC's range.  The EC statement is NOT given its own route
# because it is a summary of the same modelling family and would double-count X1.
D6_MULT_MED, D6_MULT_LOGSD = 2.2419, 0.270
# TARGET ALIGNMENT.  X1's ratio is (confirmed BY the cut-off) / (infections to date); this
# task's target is (EVER confirmed) / (true cases with onset by the anchor).  Two
# corrections, both raising the ratio:
#   (i)  cases already onset but not yet confirmed will still be confirmed -- the evidence
#        script puts the in-transit pool at 5.4% (7 d), 7.7% (10 d) or 10.7% (14 d) of the
#        confirmed total at the anchor confirmation rate;
#   (ii) X1's "infections to date" includes people infected but not yet symptomatic, which
#        this task's onset-based denominator excludes: ~2.5-3.5% at a ~7-day incubation.
# Combined (1+0.054..0.107)/(1-0.025..0.035) = 1.08-1.15; centred at 1.10, truncated to
# [1.00, 1.20].  NOTE this is the one place where the late-reporting task's object (the
# backfill pool) enters this one, and only to translate an external quantity.
D6_TRANSIT_ADJ_MEAN, D6_TRANSIT_ADJ_SD = 1.10, 0.05
D6_TRANSIT_ADJ_LO, D6_TRANSIT_ADJ_HI = 1.00, 1.20

# --- combination ---------------------------------------------------------------------
# PRIOR weights 0.30 D1 / 0.20 D1b / 0.35 D4 / 0.15 D5.
# NOW 0.26 / 0.17 / 0.18 / 0.15 / 0.24, with D6 new.
#   The CFR family falls 0.50 -> 0.43 because it is the leg most exposed to p_bench, the
#   single most influential assumption, and because it is tied to rho_d.
#   D4 falls 0.35 -> 0.18: an external historical analogue was carrying most of the weight
#   only because nothing estimated ascertainment for THIS outbreak.  Something now does.
#   D5 holds at 0.15.
#   D6 enters at 0.24 -- high, because it is outbreak-specific, current (cut-off 5 days
#   before the anchor), fitted to this very ledger and estimates exactly the target
#   quantity; but not higher, because its authors state that ascertainment is weakly
#   identified ("Provincial testing enters the prior, not the likelihood"), that the
#   nuisance posteriors "largely track their priors", and that "every estimate is a
#   model-based extrapolation under strong assumptions, not a measurement".
W_D1, W_D1B, W_D4, W_D5, W_D6 = 0.26, 0.17, 0.18, 0.15, 0.24

# --- structural shock on rho_c -------------------------------------------------------
# PRIOR 0.186.  NARROWED to 0.180.
# CLOSED this week: (a) the isolation-census anomaly resolved as a scrape artefact;
# (b) anchor_date = the authoritative mirror frontier = the series end, so no anchor
# provenance caveat; (c) the previous anchor row unrevised and its missing cells filled;
# (d) the non-circular cross-check on rho_d is no longer ONE-SIDED.  Inverting the CFR
# identity through D4 gives rho_d = 0.608*0.4978/0.370 = 0.818 ABOVE the mechanistic D2;
# through D6 it gives 0.491*1.3454 = 0.661 BELOW it; D2's 0.722 sits almost exactly between
# them.  Last week the only cross-check was 0.092 above, which is why the shock was widened
# then.
# OPENED: the routes now disagree more among themselves (D4 0.614 against D6 0.491), but
# that dispersion is now represented EXPLICITLY by a weighted route rather than implicitly
# by a shock -- which is the reason the shock comes down rather than up.  Also opened: the
# case decline stalled (53.6 -> 64.7/day), so the M7 multi-stream reading is less clean.
RHO_C_SHOCK_SD = 0.180

RHO_MAX = 0.97      # no EVD surveillance system in an insecure setting is near-complete


# ============================================================================ helpers
def beta_from_mean_sd(mean, sd, n):
    v = sd ** 2
    k = mean * (1 - mean) / v - 1.0
    if k <= 0:
        raise ValueError(f"Beta infeasible for mean={mean}, sd={sd}")
    return rng.beta(mean * k, (1 - mean) * k, n)


def logit(p):
    return np.log(p / (1 - p))


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
QNAMES = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
          "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HEADER = (["forecast_date", "anchor_date", "country", "metric", "quantity"] + QNAMES)


def qline(x):
    return np.percentile(x, QLEVELS)


def summarise(name, x):
    q = qline(x)
    print(f"    {name:34s} median {q[9]:.3f}   50% [{q[4]:.3f},{q[14]:.3f}]   "
          f"90% [{q[0]:.3f},{q[18]:.3f}]")
    return q


# ============================================================================== build
def main():
    spec = importlib.util.spec_from_file_location(
        "ev", os.path.join(HERE, "underreporting_evidence_2026-10-06.py"))
    ev = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ev)
    E = ev.build(verbose=False)

    anchor_date = E["anchor"].isoformat()
    aC, aD, p_obs_c = E["aC"], E["aD"], E["p_obs"]
    W_wt, W_pobs = E["W_wt"], E["W_pobs"]

    print("=" * 78)
    print(f"UNDERREPORTING NOWCAST  forecast_date {FORECAST_DATE}  anchor {anchor_date}")
    print(f"anchor values: confirmed cases {aC:.0f}, confirmed deaths {aD:.0f}  "
          f"(crude CFR {aD / aC:.4f})")
    print(f"p_obs (delay-adjusted CFR among ascertained cases, M1/B1) = {p_obs_c:.4f}")
    print("=" * 78)

    # ----------------------------------------------------------------- shared draws
    p_obs = expit(rng.normal(logit(p_obs_c), P_OBS_LOGIT_SD, N))
    p_bench = beta_from_mean_sd(P_BENCH_MEAN, P_BENCH_SD, N)

    # rho_d -- Gibbons two-leg product (D2)
    conf_known = beta_from_mean_sd(CONF_KNOWN_MEAN, CONF_KNOWN_SD, N)
    known_true = beta_from_mean_sd(KNOWN_TRUE_MEAN, KNOWN_TRUE_SD, N)
    rho_d = expit(logit(np.clip(conf_known * known_true, 1e-6, 1 - 1e-6))
                  + rng.normal(0.0, RHO_D_SHOCK_SD, N))
    rho_d = np.clip(rho_d, 1e-6, RHO_MAX)

    print("\nSIGNALS")
    summarise("p_obs (delay-adj. CFR, asc.)", p_obs)
    summarise("p_bench (BDBV, complete asc.)", p_bench)
    summarise("confirmed/known (deaths)", conf_known)
    summarise("known/true (deaths)", known_true)

    # --- D1: cumulative CFR-ratio identity (M2 generalised) ------------------------
    d1 = np.clip(rho_d * p_bench / p_obs, 1e-6, 1.0 - 1e-9)

    # --- D1b: the same identity per 4-week window, harmonic recombination (M4) -----
    # The per-window p_obs,w are shifted by the SAME logit shock as the cumulative p_obs,
    # so D1 and D1b are coherent draw-by-draw rather than two independent guesses.
    shift = logit(p_obs) - logit(p_obs_c)
    inv = np.zeros(N)
    for w_i in range(len(W_wt)):
        pw = expit(logit(W_pobs[w_i]) + shift)
        r_w = np.clip(p_bench / pw, 1e-6, 1.0)          # rho_c,w / rho_d
        inv += W_wt[w_i] / r_w
    harm = W_wt.sum() / inv                              # the recombined rho_c/rho_d
    d1b = np.clip(rho_d * harm, 1e-6, 1.0 - 1e-9)
    print("\nD1b WINDOW DECOMPOSITION (at the p_bench prior mean, no shock)")
    inv0 = 0.0
    for w_i in range(len(W_wt)):
        r0 = min(1.0, P_BENCH_MEAN / W_pobs[w_i])
        inv0 += W_wt[w_i] / r0
        print(f"    window {w_i + 1}: dC={W_wt[w_i]:6.0f}  p_obs,w={W_pobs[w_i]:.4f}  "
              f"rho_c,w/rho_d={r0:.4f}{'  (clipped at 1)' if r0 >= 1.0 else ''}")
    print(f"    harmonic recombination  = {W_wt.sum() / inv0:.4f}")
    print(f"    cumulative form         = {P_BENCH_MEAN / p_obs_c:.4f}")
    print(f"    => D1b is {100 * (1 - (W_wt.sum() / inv0) / (P_BENCH_MEAN / p_obs_c)):.1f}%"
          f" below D1")

    # --- D4: external analogue prior ----------------------------------------------
    d4 = beta_from_mean_sd(D4_MEAN, D4_SD, N)

    # --- D5: this outbreak's measured surveillance funnel --------------------------
    d5 = (beta_from_mean_sd(D5_LEGA_MEAN, D5_LEGA_SD, N)
          * beta_from_mean_sd(D5_LEGB_MEAN, D5_LEGB_SD, N))

    # --- D6: external model-based ascertainment estimate for THIS outbreak ---------
    mult = np.exp(rng.normal(np.log(D6_MULT_MED), D6_MULT_LOGSD, N))
    adj = np.clip(rng.normal(D6_TRANSIT_ADJ_MEAN, D6_TRANSIT_ADJ_SD, N),
                  D6_TRANSIT_ADJ_LO, D6_TRANSIT_ADJ_HI)
    d6 = np.clip(adj / mult, 1e-6, 1.0 - 1e-9)

    for nm, x in (("D1  CFR-ratio rho_c", d1), ("D1b window-decomposed rho_c", d1b),
                  ("D4  analogue rho_c", d4), ("D5  surveillance-funnel rho_c", d5),
                  ("D6  external model rho_c", d6)):
        summarise(nm, x)

    # --- combine on the logit scale ------------------------------------------------
    lc = (W_D1 * logit(d1) + W_D1B * logit(d1b) + W_D4 * logit(d4)
          + W_D5 * logit(d5) + W_D6 * logit(d6))
    rho_c = np.clip(expit(lc + rng.normal(0.0, RHO_C_SHOCK_SD, N)), 1e-6, RHO_MAX)

    print("\nCOMBINED")
    qc = summarise("rho_c  (CASES)", rho_c)
    qd = summarise("rho_d  (DEATHS)", rho_d)

    # ----------------------------------------------------------- coherence diagnostics
    print("\nCOHERENCE / CROSS-CHECKS")
    print(f"    realised rho_d/rho_c (median of ratio)   = "
          f"{np.median(rho_d / rho_c):.3f}")
    print(f"    identity requires p_obs/p_bench          = "
          f"{p_obs_c / P_BENCH_MEAN:.3f}")
    eff = p_obs_c * np.median(rho_c) / np.median(rho_d)
    print(f"    => effective complete-ascertainment CFR  = {eff:.3f}   "
          f"(p_bench prior mean {P_BENCH_MEAN:.3f})")
    print(f"    non-circular cross-checks on rho_d: via D4 "
          f"{D4_MEAN * p_obs_c / P_BENCH_MEAN:.3f} (above), via D6 "
          f"{np.median(d6) * p_obs_c / P_BENCH_MEAN:.3f} (below), D2 build "
          f"{np.median(rho_d):.3f} (between)")
    print(f"    implied TRUE cases  ~ {aC / np.median(rho_c):,.0f}   "
          f"90% [{aC / qc[18]:,.0f}, {aC / qc[0]:,.0f}]   "
          f"({aC / np.median(rho_c) - aC:,.0f} never reported)")
    print(f"    implied TRUE deaths ~ {aD / np.median(rho_d):,.0f}   "
          f"90% [{aD / qd[18]:,.0f}, {aD / qd[0]:,.0f}]   "
          f"({aD / np.median(rho_d) - aD:,.0f} never reported)")
    print(f"    implied TRUE crude CFR = "
          f"{(aD / np.median(rho_d)) / (aC / np.median(rho_c)):.3f}  "
          f"(reported crude {aD / aC:.3f})")

    # ------------------------------------------------------------------- sensitivity
    def rerun(**kw):
        pb = kw.get("p_bench", p_bench)
        po = kw.get("p_obs", p_obs)
        ck = kw.get("conf_known", conf_known)
        kt = kw.get("known_true", known_true)
        d4_ = kw.get("d4", d4)
        d6_ = kw.get("d6", d6)
        d5_ = kw.get("d5", d5)
        w = kw.get("w", (W_D1, W_D1B, W_D4, W_D5, W_D6))
        rd = np.clip(expit(logit(np.clip(ck * kt, 1e-6, 1 - 1e-6))
                           + rng.normal(0.0, RHO_D_SHOCK_SD, N)), 1e-6, RHO_MAX)
        a1 = np.clip(rd * pb / po, 1e-6, 1.0 - 1e-9)
        sh = logit(po) - logit(p_obs_c)
        iv = np.zeros(N)
        for wi in range(len(W_wt)):
            pw = expit(logit(W_pobs[wi]) + sh)
            iv += W_wt[wi] / np.clip(pb / pw, 1e-6, 1.0)
        a1b = np.clip(rd * (W_wt.sum() / iv), 1e-6, 1.0 - 1e-9)
        l = (w[0] * logit(a1) + w[1] * logit(a1b) + w[2] * logit(d4_)
             + w[3] * logit(d5_) + w[4] * logit(d6_))
        rc = np.clip(expit(l + rng.normal(0.0, RHO_C_SHOCK_SD, N)), 1e-6, RHO_MAX)
        return float(np.median(rc)), float(np.median(rd))

    print("\nSENSITIVITY (medians)")
    print("  p_bench ->  rho_c")
    for v in (0.248, 0.286, 0.314, 0.349, 0.370, 0.390, 0.410, 0.450, 0.485, 0.500):
        print(f"    {v:.3f}  {rerun(p_bench=np.full(N, v))[0]:.3f}"
              f"{'   <- applied mean' if abs(v - P_BENCH_MEAN) < 1e-9 else ''}")
    print("  p_obs ->  rho_c")
    for v in (0.460, 0.4833, 0.4978, 0.5157, 0.540):
        print(f"    {v:.4f}  {rerun(p_obs=np.full(N, v))[0]:.3f}"
              f"{'   <- applied (crude 0.4833)' if abs(v - p_obs_c) < 1e-4 else ''}")
    print("  D6 multiplier (infections / confirmed) ->  rho_c")
    for m in (1.5, 2.0, 2.242, 2.6, 3.2, 3.5, 4.0):
        print(f"    {m:.3f}x  {rerun(d6=np.clip(D6_TRANSIT_ADJ_MEAN / m, 1e-6, 1.0 - 1e-9) * np.ones(N))[0]:.3f}"
              f"{'   <- applied median' if abs(m - D6_MULT_MED) < 1e-3 else ''}"
              f"{'   <- IHR EC 2026-08-28 three- to four-fold' if m in (3.5, 4.0) else ''}")
    print("  D4 mean ->  rho_c")
    for v in (0.50, 0.55, 0.608, 0.70, 0.79, 0.85):
        print(f"    {v:.3f}  {rerun(d4=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - D4_MEAN) < 1e-9 else ''}")
    print("  D6 weight ->  rho_c")
    for wd6 in (0.0, 0.12, 0.24, 0.35, 0.50):
        rest = 1.0 - wd6
        base = np.array([W_D1, W_D1B, W_D4, W_D5], float)
        base = base / base.sum() * rest
        print(f"    {wd6:.2f}  {rerun(w=(base[0], base[1], base[2], base[3], wd6))[0]:.3f}"
              f"{'   <- applied' if abs(wd6 - W_D6) < 1e-9 else ''}")
    print("  confirmed/known ->  rho_d")
    for v in (0.813, 0.852, 0.878, 0.930):
        print(f"    {v:.3f}  {rerun(conf_known=np.full(N, v))[1]:.3f}"
              f"{'   <- applied' if abs(v - CONF_KNOWN_MEAN) < 1e-9 else ''}")
    print("  known/true ->  rho_d")
    for v in (0.760, 0.800, 0.845, 0.880, 0.910):
        print(f"    {v:.3f}  {rerun(known_true=np.full(N, v))[1]:.3f}"
              f"{'   <- applied' if abs(v - KNOWN_TRUE_MEAN) < 1e-9 else ''}")

    # --------------------------------------------------------------------- write CSV
    rows = []
    for metric, q in (("cases", qc), ("deaths", qd)):
        rr = [round(float(v), 3) for v in q]                 # rounded ONCE
        ur = [round(1.0 - rr[len(rr) - 1 - i], 3) for i in range(len(rr))]
        uf = [round(1.0 / rr[len(rr) - 1 - i], 2) for i in range(len(rr))]
        for quantity, vals, fmt in (("reporting_rate", rr, "%.3f"),
                                    ("underreporting_rate", ur, "%.3f"),
                                    ("underreporting_factor", uf, "%.2f")):
            rows.append([FORECAST_DATE, anchor_date, COUNTRY, metric, quantity]
                        + [fmt % v for v in vals])

    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(HEADER)
        w.writerows(rows)
    print(f"\nWROTE {OUT_CSV}  ({len(rows)} rows)")
    for r in rows:
        print("   ", ",".join(r[:5]), "| median", r[5 + 9], "| 90%",
              r[5], "-", r[5 + 18])


if __name__ == "__main__":
    main()
