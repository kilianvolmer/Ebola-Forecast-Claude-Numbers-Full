#!/usr/bin/env python3
"""
PRESENT-STATE UNDERREPORTING (ascertainment) NOWCAST -- DR Congo, 2026 Bundibugyo EVD.
forecast_date 2026-10-13   |   anchor_date 2026-10-10   |   country: DRC only.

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
`underreporting_evidence_2026-10-13.py`.  Nothing about this outbreak's case or death
counts is hard-coded or taken from the web.  Every EXTERNAL number below is a benchmark,
a surveillance-performance indicator or an external MODEL-BASED ASCERTAINMENT ESTIMATE,
each cited inline and, with URL and fetch date, in
reasoning/2026-10-13_underreporting-full.md.

Every judgement call is a NAMED CONSTANT in the PARAMETERS block, with its evidence and
the direction each piece of evidence pushed it.
"""

import csv
import datetime as dt
import importlib.util
import os

import numpy as np

SEED = 20261013
N = 400_000
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", "2026-10-13_full.csv")
FORECAST_DATE = "2026-10-13"
COUNTRY = "DRC"

rng = np.random.default_rng(SEED)

# ======================================================== PARAMETERS (every judgement)
# "PRIOR" = the value published by the 2026-10-06 run.

# --- p_obs: delay-adjusted CFR among ASCERTAINED cases ------------------------------
# CENTRE is computed from the repository, not set here.  Only its logit spread is a
# judgement.
# PRIOR 0.200.  NARROWED to 0.196:
#   (+) the SIX-reading decline in the expanding-window cCFR has STOPPED.  The series now
#       runs 0.4986 (09-26) -> 0.4978 (10-02) -> 0.4962 (10-06) -> 0.4966 (10-10): the
#       first up-tick since mid-August.  The drift that justified extra spread for six
#       runs has flattened into a plateau;
#   (+) the joint deaths+recoveries Poisson MLE agrees with the Nishiura estimator to four
#       decimals again (0.4966 vs 0.4966) at kappa_hat 0.5679;
#   (+) the free-delay back-calculation is identified on 5 of 8 windows and theta has
#       narrowed to 0.466-0.513 (from 0.464-0.519);
#   (+) THE SCRAPE-PROVENANCE CAVEAT DOES NOT BITE HERE.  Re-running the same estimator
#       stopped at the authoritative mirror frontier 2026-10-06 (i.e. using NO scrape row)
#       gives 0.4962 against the anchor's 0.4966 -- a difference of 0.0004.  Whatever the
#       four scrape rows are worth, p_obs does not depend on them;
#   (-) against: the outcome-resolved share stalled at 0.7454 after its largest-ever weekly
#       gain, so no further censoring improvement was banked this week.
P_OBS_LOGIT_SD = 0.196

# --- p_bench: BDBV CFR under COMPLETE ascertainment ---------------------------------
# PRIOR mean 0.370, sd 0.082.  BOTH HELD.
# No new BDBV CFR evidence arrived.  The mean rests on B3g (de Padua & Akhmetzhanov,
# EID 2026;32(10)), the only ascertainment-ADJUSTED BDBV CFR: 0.314 (95% CrI 0.218-0.428)
# pre-intervention, 0.251 post, with ~15% of cases under-ascertained, which pools the two
# primary BDBV investigations at (39+34)/((116+62)/0.85) = 0.349 rather than their
# uncorrected 73/178 = 0.410; held up from there by B3c's in-ETC 0.50 at Isiro and B3f's
# +3.8 pp/day diagnostic-delay coefficient, and kept near the case-weighted pool rather
# than the outbreak-level meta-analytic pools (B3d 0.328, B3e 0.34, B3f 0.248).
# The sd stays at the widened 0.082 because X1's CFR posterior for THIS outbreak nudged UP
# again this vintage (30% 0.46-0.51 -> 0.47-0.52; 90% 0.37-0.59 -> 0.39-0.60), i.e. it
# still sits at ~0.495, essentially the observed confirmed-case CFR, implying NO CFR excess
# at all.  Its own limitations page states the CFR posterior rests on a weakly-informed
# prior whose posterior "largely track[s]" it, so it is not treated as a measurement and
# does not move the mean; it belongs in the upper tail.
P_BENCH_MEAN, P_BENCH_SD = 0.370, 0.082

# --- rho_d leg 1: confirmed / KNOWN deaths (Gibbons "underreporting") ---------------
# PRIOR 0.852 (sd 0.070 -> 0.072).  LOWERED to 0.836 and WIDENED to 0.075.
# THIS IS THE LARGEST SINGLE MOVE OF THE RUN, and it is driven by one new measurement.
# The structure is unchanged: deaths inside a treatment centre are confirmed by
# construction, so with s = the share of CONFIRMED deaths occurring OUTSIDE a treatment
# centre, a = the treatment-centre share of KNOWN deaths and q = P(a known out-of-centre
# death is EVER confirmed),
#     (1-a)q / (a + (1-a)q) = s   =>   a = q(1-s) / (s + q(1-s)),
#     confirmed/known = a + (1-a)q.
# WHAT CHANGED: s.  The 2026-10-06 run used S1 (MMWR 2026;75:554-556, indicators as of
# 2026-08-21): "59% of confirmed Ebola deaths are occurring outside an ETU".  WHO DON619
# (X4, report date 2026-10-08) now states, for the fortnight since DON618: "264 of the 372
# reported deaths occurred in communities and 108 in treatment centres" -- 264/372 = 0.710,
# an explicit numerator and denominator measured AT the anchor period.  A HIGHER
# out-of-centre share LOWERS confirmed/known at fixed q, because a smaller slice of known
# deaths is confirmed "for free" inside a centre.
# s is set to 0.70, not X4's 0.710 verbatim, for two documented reasons: (i) X4 says
# "reported deaths" without a case classification, while its own Description reports 379
# CONFIRMED deaths over the same interval -- an unexplained 7-unit gap -- and by B5 the DRC
# "probable" class consists of unswabbed epidemiologically-linked DEATHS, which are
# community deaths by construction and would inflate s if any are inside the 372;
# (ii) S1's 59%, although six weeks older, is explicitly about confirmed deaths.
# The two readings are a genuine source conflict (WHO AFRO statements of "around two
# thirds" in July and "60 to 70 per cent" in August sit between them), which is why the sd
# widens rather than the centre moving the full distance.
S_OUT_ETU = 0.70
# q = 0.77: S1's measured 72% of validated alerts laboratory-tested, shaded UP by 0.05
# because the target here is EVER confirmed (an alert untested on the day may be tested
# later, and fatal alerts attract post-mortem swabbing), and shaded DOWN from anything
# higher by S1's 49% SDB-team coverage and B13's 1.73x insecurity odds of an unsuccessful
# burial.  HELD: nothing published since re-measures alert testing or burial-team coverage.
Q_OUT_ETU_CONF = 0.77
# Blend weight on the mechanistic build against the mature-response analogue 0.878
# (B4's >=0.931 strict bound on the confirmed share of known DRC 2018-20 deaths, B13's
# 93.6% oral-swab completion for community deaths).  HELD at 0.75/0.25.
CONF_KNOWN_BLEND_W, CONF_KNOWN_ANALOGUE = 0.75, 0.878
# Published centre = the blend, shaded down by the same 0.005 the previous runs applied so
# that the published value sits on the mechanistic side of the blend.
CONF_KNOWN_SHADE = 0.005
CONF_KNOWN_SD = 0.075

# --- rho_d leg 2: KNOWN / TRUE deaths (Gibbons "under-ascertainment") ---------------
# PRIOR 0.845 (sd 0.082).  NUDGED DOWN to 0.842 and WIDENED to 0.084.
# Deaths that never generate any alert at all.
# DOWN, a little: X4 (DON619, 2026-10-08) reports contact follow-up at 80.4% (23 741 of
#   29 535 contacts reached as of 2026-10-04), BELOW the 85% target and down from DON618's
#   83.4%, having swung 87.6% (09-16) -> 74.7% (09-25) -> 82.0% (09-27) -> 80.4% (10-04);
#   and the number of contacts requiring follow-up FELL 32 342 -> 29 535 (-8.7%) in a
#   fortnight in which confirmed incidence ROSE (56.4 -> 65.1 cases/day), so contacts
#   listed per case fell sharply -- the widening net the 2026-10-06 run credited has
#   reversed.  X4 adds "a persistent gap in the ability to monitor exposed people
#   consistently throughout the 21-day follow-up period", that "high mortality and many
#   deaths outside treatment centres continues to point to delays in identifying illness
#   and reaching appropriate care", and a further geographic spread to 64 health zones
#   across seven provinces (from 63).
# HELD UP, and the move kept small, by: X3's explicit "Deaths are considered a more
#   reliable indicator of epidemic growth, given higher relative ascertainment of fatal
#   outcomes"; the fact that ~70% of CONFIRMED deaths are community deaths, which proves
#   community deaths reach and pass through the system at scale rather than vanishing; and
#   the in-repo suspect-isolation census, which hit a series high 1066 on 2026-10-06 and
#   stands at 945 at the anchor (+22% over the fortnight) -- the alert pipeline is loading,
#   not emptying.
# NOTE the deliberate separation: the community-death SHARE is consumed by leg 1; leg 2
# moves only on evidence about deaths that never become known at all, which is why this
# move is 0.003 and leg 1's is 0.016.
# There is still NO measurement of this quantity anywhere, so the sd stays wide.
KNOWN_TRUE_MEAN, KNOWN_TRUE_SD = 0.842, 0.084

# --- structural shock on rho_d -------------------------------------------------------
# PRIOR 0.105.  WIDENED to 0.106 -- essentially held.
# WIDENING: the anchor row is SCRAPE-supplied again (the authoritative GitHub mirror stops
#   at 2026-10-06; 10-07..10-10 are SitRep-grid scrapes, and on 10-07/10-08 that scrape
#   returned cases="4"/deaths="2", which the ingest pipeline rejected).  And X1's
#   `death_confirmation` posterior drifted DOWN this vintage (30% 0.432-0.544 -> 0.413-0.51;
#   90% 0.305-0.730 -> 0.293-0.707), firming the pessimistic external tail for deaths.
# NARROWING, and almost offsetting: the previous run's anchor row is confirmed unrevised in
#   ALL FOUR columns (C/D/R/I at 2026-10-02); the accepted post-frontier rows pass an
#   internal-consistency check (62.5 cases/day and 32.8 deaths/day over 10-06 -> 10-10
#   against a mirror-carried 14-day mean of 64.9 and 30.4, i.e. 0.96x and 1.08x); and X1,
#   an independent consumer of the same national ledger with a data cut-off of exactly
#   2026-10-10, reports "8978 laboratory-confirmed cases by the cut-off" -- identical to
#   the repository's scrape-derived anchor.  That is recorded as corroboration of
#   provenance, NOT as an input: the anchor value is read from data/processed/.
RHO_D_SHOCK_SD = 0.106

# --- D4: external analogue prior on the EVD CASE reporting rate ---------------------
# HELD at Beta(0.608, 0.133) for a SEVENTH run.  D4 is by construction an EXTERNAL
# analogue, quasi-independent of this outbreak's own data, and nothing external to this
# outbreak changed this week.  Anchors: Gignoux capture-recapture 0.26 (0.34 on the union
# of lists); CDC/Meltzer 0.40; B6's Sierra Leone districts 0.27-0.68 in Oct 2014 rising to
# >=0.83 by Mar 2015; Scarpino 0.83; B12's DRC-specific 0.68-0.96; B9's 6% unrecognised
# symptomatic EVD; B3g's species-matched 0.85 (95% CrI 0.68-0.97) with a serosurvey
# cross-check at 0.79.  B6's maturation premise remains only partly met: the case rate has
# gone 56.4 -> 65.1 -> 65.1/day, i.e. the late-September dip did not persist.
D4_MEAN, D4_SD = 0.608, 0.133

# --- D5: this outbreak's own surveillance funnel (two Gibbons legs) -----------------
# leg B = P(ever confirmed | validated alert).  Mean HELD at 0.78, sd WIDENED 0.070->0.072.
# Anchored on S1's measured 72% of validated alerts laboratory-tested, shaded up because
# the target is EVER reported, shaded down because a test performed is not a result
# entering the national confirmed column and only 83% of alerts are investigated within
# 24 h.  No new measurement, and S1 is now SEVEN weeks old.  Widened a little because the
# in-repo funnel ratio (suspect-isolation census / 7-day confirmation rate) rose 13.07 d
# (10-02) -> 14.81 d (10-06) -> 14.52 d (10-10) on a census at or near a series high: more
# alerts are sitting in the pipeline per day of confirmations.  That is mostly a DELAY
# signal (the late-reporting task's object), so it widens this leg rather than lowering it.
D5_LEGB_MEAN, D5_LEGB_SD = 0.78, 0.072
# leg A = P(a true symptomatic BDBV case ever becomes a validated alert / reaches care).
# PRIOR Beta(0.76, 0.11).  LOWERED to 0.75 and WIDENED to 0.115.
#   DOWN: X4's contact-tracing reversal (above) -- coverage 80.4% and below target, and the
#   follow-up roster SHRINKING 8.7% while confirmed incidence rose 15%.  The 2026-10-06 run
#   lowered leg A on X3's "only ~20% of BVD cases identified through follow-up of listed
#   contacts, and 40% eventually linked to a chain of transmission" but gave back part of
#   the move for a measurably widening net; that offset is now withdrawn.
#   DOWN, qualitatively and with n = 1: X5, the Kenyan imported case confirmed 2026-10-06 --
#   a man who became symptomatic in DRC, travelled by road via Beni and on to Kampala and
#   Nairobi, and was detected only after death abroad.  A symptomatic BDBV case that moved
#   across the country without entering DRC's confirmed column is exactly the leakage this
#   leg measures.  One case is an anecdote, so it widens and shades; it does not drive.
#   Bounded above as before: BDBV disease is severe enough that most symptomatic cases
#   eventually seek care; the in-repo alert pipeline is large and LOADING (isolation census
#   at a series high 1066 on 10-06, 945 at the anchor, +22% over the fortnight, and 3.37
#   pending investigations per confirmed case when that indicator was last published); and
#   B9 found unrecognised symptomatic EVD equal to only 6% of an intensively followed
#   household-contact cohort.
D5_LEGA_MEAN, D5_LEGA_SD = 0.75, 0.115

# --- D6: an external MODEL-BASED ascertainment estimate for THIS outbreak -----------
# X1: epiforecasts "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak",
# dev build, DATA CUT-OFF 2026-10-10 -- EXACTLY this run's anchor_date, against a five-day
# lag last run.  A joint Bayesian renewal model fitted to the same INRB-UMIE/INSP ledger
# this repository mirrors.  Verified this run: "30% 18051-21533, 60% 16340-24183,
# 90% 14026-29234 infections to date, reported and unreported"; "8978 laboratory-confirmed
# cases by the cut-off"; "roughly 1.6-3.3x as many infections".
# ONLY THE RATIO IS USED.  No case or death count is taken from the web.
# Multiplier M = infections / confirmed-by-cut-off, formed from X1's own two numbers:
#     median  = midpoint of the 30% interval = (18051+21533)/2 = 19792 ; 19792/8978 = 2.2045
#     90% low = 14026/8978 = 1.5623 ;  90% high = 29234/8978 = 3.2562
# Lognormal fit to X1 alone: log-median 0.7904; log-sd from the two tails
# (0.7904-0.4461)/1.645 = 0.2093 and (1.1807-0.7904)/1.645 = 0.2373, i.e. ~0.223
# (last vintage 0.230 -- X1's own posterior has tightened slightly).
# WIDENED to 0.260 (PRIOR 0.270) so that D6 still spans most of the VINTAGE DISAGREEMENT
# within this modelling family: X3 (WHO IHR Emergency Committee, 2nd meeting report,
# 2026-08-28) summarised "available modelling" as "the true number of infections potentially
# three- to four-fold higher".  At log-sd 0.260 the implied 90% multiplier range is
# 1.43-3.38x, which still reaches most of the way to the EC's lower bound.  The widening is
# REDUCED from 0.270 because the EC statement is now six weeks old and has been superseded
# TWICE by the same family (2.242x on the 09-27 cut-off, 2.204x on the 10-10 cut-off), and
# because those two vintages agree closely with each other -- vintage-to-vintage stability
# is itself evidence.  The EC statement is NOT given its own route: it would double-count X1.
D6_MULT_MED, D6_MULT_LOGSD = 2.2045, 0.260
# TARGET ALIGNMENT.  X1's ratio is (confirmed BY the cut-off) / (infections to date); this
# task's target is (EVER confirmed) / (true cases with onset by the anchor).  Two
# corrections, both raising the ratio:
#   (i)  cases already onset but not yet confirmed will still be confirmed -- the evidence
#        script puts the in-transit pool at 5.1% (7 d), 7.2% (10 d) or 10.1% (14 d) of the
#        confirmed total at the anchor confirmation rate of 65.1/day;
#   (ii) X1's "infections to date" includes people infected but not yet symptomatic, which
#        this task's onset-based denominator excludes: ~2.5-3.5% at a ~7-day incubation.
# Combined (1+0.051..0.101)/(1-0.025..0.035) = 1.08-1.14; centred at 1.10, truncated to
# [1.00, 1.20].  NOTE this is the one place where the late-reporting task's object (the
# backfill pool) enters this one, and only to translate an external quantity.
D6_TRANSIT_ADJ_MEAN, D6_TRANSIT_ADJ_SD = 1.10, 0.05
D6_TRANSIT_ADJ_LO, D6_TRANSIT_ADJ_HI = 1.00, 1.20

# --- combination ---------------------------------------------------------------------
# PRIOR weights 0.26 D1 / 0.17 D1b / 0.18 D4 / 0.15 D5 / 0.24 D6.
# NOW 0.26 / 0.17 / 0.17 / 0.14 / 0.26.
#   The CFR family holds at 0.43.
#   D6 rises 0.24 -> 0.26: its data cut-off is now EXACTLY the anchor date (zero vintage
#   lag, against five days last run) and its ratio has proved stable across two independent
#   vintages (2.242x -> 2.204x, a 1.7% move while the confirmed total grew 10.6%).  Not
#   higher, because its authors still state that provincial testing "enters the prior, not
#   the likelihood", that the nuisance posteriors "largely track those priors", and that
#   "every estimate is a model-based extrapolation under strong assumptions, not a
#   measurement".
#   D4 and D5 each give up 0.01 to fund it: D4 because it is a historical analogue in a
#   week when outbreak-specific evidence improved, D5 because its leg B rests on S1, now
#   seven weeks old.
W_D1, W_D1B, W_D4, W_D5, W_D6 = 0.26, 0.17, 0.17, 0.14, 0.26

# --- structural shock on rho_c -------------------------------------------------------
# PRIOR 0.180.  WIDENED to 0.182 -- essentially held.
# OPENED: the anchor row is scrape-supplied again, so the provenance caveat the previous
#   run was able to retire is back (though heavily mitigated -- see RHO_D_SHOCK_SD, and
#   note that p_obs computed at the mirror frontier differs from the anchor value by
#   0.0004, so the CFR routes are essentially provenance-free); and every measured
#   surveillance indicator that moved this week moved the WRONG way.
# CLOSED / HOLDING: the five case routes disagree no more than last week (0.499-0.614
#   against 0.490-0.614); the non-circular cross-check on rho_d remains TWO-SIDED --
#   inverting the CFR identity through D4 gives 0.608*0.4966/0.370 = 0.816 ABOVE the
#   mechanistic D2 build, through D6 it gives ~0.499*1.342 = 0.670 BELOW it, and D2 sits
#   between them; and the expanding-window cCFR drift that had run for six readings has
#   stopped.
RHO_C_SHOCK_SD = 0.182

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


def conf_known_from_s_q(s, q):
    """Gibbons leg 1 from the out-of-treatment-centre share of CONFIRMED deaths.

    s = share of CONFIRMED deaths occurring outside a treatment centre (X4 / S1)
    q = P(a KNOWN out-of-centre death is EVER confirmed)
    Deaths inside a centre are confirmed by construction, so with a = the centre share of
    KNOWN deaths,  (1-a)q / (a + (1-a)q) = s  =>  a = q(1-s)/(s + q(1-s)),
    and confirmed/known = a + (1-a)q.
    """
    a = q * (1.0 - s) / (s + q * (1.0 - s))
    return a + (1.0 - a) * q, a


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
        "ev", os.path.join(HERE, "underreporting_evidence_2026-10-13.py"))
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
    print(f"anchor row is scrape-supplied: {E['anchor_is_scrape']}   "
          f"p_obs at the mirror frontier = {E['p_obs_mirror_frontier']:.4f} "
          f"(difference {abs(p_obs_c - E['p_obs_mirror_frontier']):.4f})")
    print("=" * 78)

    # ------------------------------------------------- rho_d leg 1 arithmetic, printed
    ck_mech, a_share = conf_known_from_s_q(S_OUT_ETU, Q_OUT_ETU_CONF)
    ck_blend = (CONF_KNOWN_BLEND_W * ck_mech
                + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE)
    CONF_KNOWN_MEAN = round(ck_blend - CONF_KNOWN_SHADE, 3)
    print("\nrho_d LEG 1 ARITHMETIC (confirmed / known deaths)")
    print(f"    s (out-of-treatment-centre share of CONFIRMED deaths) = {S_OUT_ETU:.3f}"
          f"   [X4 264/372 = 0.710; S1 0.59]")
    print(f"    q (P(known out-of-centre death EVER confirmed))       = "
          f"{Q_OUT_ETU_CONF:.3f}")
    print(f"    => a (treatment-centre share of KNOWN deaths)         = {a_share:.4f}")
    print(f"    => confirmed/known (mechanistic)                      = {ck_mech:.4f}")
    print(f"    blended {CONF_KNOWN_BLEND_W:.2f}/{1 - CONF_KNOWN_BLEND_W:.2f} with the "
          f"mature-response analogue {CONF_KNOWN_ANALOGUE:.3f} = {ck_blend:.4f}")
    print(f"    published centre (blend - {CONF_KNOWN_SHADE:.3f})      = "
          f"{CONF_KNOWN_MEAN:.3f}   [prior run 0.852]")
    print("    sensitivity of confirmed/known to s at q = 0.77:")
    for s_ in (0.59, 0.65, 0.68, 0.70, 0.71, 0.75):
        v, _ = conf_known_from_s_q(s_, Q_OUT_ETU_CONF)
        bl = CONF_KNOWN_BLEND_W * v + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE
        print(f"       s={s_:.2f}  mech {v:.4f}  blended {bl:.4f}"
              f"{'   <- applied' if abs(s_ - S_OUT_ETU) < 1e-9 else ''}")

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
    print(f"    relative 90% width: cases {qc[18] / qc[0]:.2f}x   "
          f"deaths {qd[18] / qd[0]:.2f}x")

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
    for v in (0.248, 0.286, 0.314, 0.349, 0.370, 0.390, 0.410, 0.450, 0.495, 0.500):
        print(f"    {v:.3f}  {rerun(p_bench=np.full(N, v))[0]:.3f}"
              f"{'   <- applied mean' if abs(v - P_BENCH_MEAN) < 1e-9 else ''}")
    print("  p_obs ->  rho_c")
    for v in (0.460, 0.4830, 0.4966, 0.5148, 0.540):
        print(f"    {v:.4f}  {rerun(p_obs=np.full(N, v))[0]:.3f}"
              f"{'   <- applied (crude 0.4830)' if abs(v - p_obs_c) < 1e-4 else ''}")
    print("  D6 multiplier (infections / confirmed) ->  rho_c")
    for m in (1.5, 1.6, 2.0, 2.2045, 2.6, 3.3, 3.5, 4.0):
        print(f"    {m:.4f}x  "
              f"{rerun(d6=np.clip(D6_TRANSIT_ADJ_MEAN / m, 1e-6, 1.0 - 1e-9) * np.ones(N))[0]:.3f}"
              f"{'   <- applied median' if abs(m - D6_MULT_MED) < 1e-3 else ''}"
              f"{'   <- IHR EC 2026-08-28 three- to four-fold' if m in (3.5, 4.0) else ''}")
    print("  D4 mean ->  rho_c")
    for v in (0.50, 0.55, 0.608, 0.70, 0.79, 0.85):
        print(f"    {v:.3f}  {rerun(d4=np.full(N, v))[0]:.3f}"
              f"{'   <- applied' if abs(v - D4_MEAN) < 1e-9 else ''}")
    print("  D6 weight ->  rho_c")
    for wd6 in (0.0, 0.13, 0.26, 0.35, 0.50):
        rest = 1.0 - wd6
        base = np.array([W_D1, W_D1B, W_D4, W_D5], float)
        base = base / base.sum() * rest
        print(f"    {wd6:.2f}  {rerun(w=(base[0], base[1], base[2], base[3], wd6))[0]:.3f}"
              f"{'   <- applied' if abs(wd6 - W_D6) < 1e-9 else ''}")
    print("  s (out-of-centre share of confirmed deaths) -> confirmed/known -> rho_d")
    for s_ in (0.59, 0.65, 0.70, 0.71, 0.75):
        v, _ = conf_known_from_s_q(s_, Q_OUT_ETU_CONF)
        bl = round(CONF_KNOWN_BLEND_W * v + (1 - CONF_KNOWN_BLEND_W) * CONF_KNOWN_ANALOGUE
                   - CONF_KNOWN_SHADE, 3)
        print(f"    s={s_:.2f} -> conf/known {bl:.3f} -> rho_d "
              f"{rerun(conf_known=np.full(N, bl))[1]:.3f}"
              f"{'   <- applied' if abs(s_ - S_OUT_ETU) < 1e-9 else ''}")
    print("  confirmed/known ->  rho_d")
    for v in (0.800, 0.836, 0.852, 0.878, 0.930):
        print(f"    {v:.3f}  {rerun(conf_known=np.full(N, v))[1]:.3f}"
              f"{'   <- applied' if abs(v - CONF_KNOWN_MEAN) < 1e-9 else ''}")
    print("  known/true ->  rho_d")
    for v in (0.760, 0.800, 0.842, 0.880, 0.910):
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
