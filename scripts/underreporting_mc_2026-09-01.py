#!/usr/bin/env python3
"""
Ascertainment (underreporting) NOWCAST, 2026 Bundibugyo EVD outbreak.
forecast_date 2026-09-01.  PRESENT-STATE estimate keyed to a per-country anchor_date.

Builds ONE Monte-Carlo distribution for the reporting rate rho = reported / true per
country x metric, then emits the three coherent monotone transforms:
    reporting_rate        = rho              in (0, 1]
    underreporting_rate   = 1 - rho          in [0, 1)
    underreporting_factor = 1 / rho          >= 1

All OUTBREAK figures are read from data/processed/ (nothing hard-coded); the anchor rows
are re-derived here by the same mechanical column re-identification used in
scripts/underreporting_cfr_deconv_2026-09-01.py.  All BENCHMARKS are external and each is
cited, with a verified verbatim quote, in reasoning/2026-09-01_underreporting-full.md.
"""

import csv
import datetime as dt
import importlib.util
import os

import numpy as np

SEED = 20260901
N = 400_000
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", "2026-09-01_full.csv")
UG_CSV = os.path.join(REPO, "data", "processed", "uganda",
                      "numerical_data_uganda_numerical_values.csv")

FORECAST_DATE = "2026-09-01"
ANCHOR = {"DRC": "2026-08-28", "Uganda": "2026-07-28"}

rng = np.random.default_rng(SEED)


# ------------------------------------------------------- read anchors from the repo
def _load_deconv():
    p = os.path.join(REPO, "scripts", "underreporting_cfr_deconv_2026-09-01.py")
    spec = importlib.util.spec_from_file_location("deconv", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


deconv = _load_deconv()
d = deconv.load_drc(verbose=False)
ia = d["dates"].index(dt.date.fromisoformat(ANCHOR["DRC"]))
DRC_C, DRC_D, DRC_R = float(d["C"][ia]), float(d["D"][ia]), float(d["R"][ia])
assert DRC_C in d["C_obs"].values() and DRC_D in d["D_obs"].values(), "anchor interpolated"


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

print(f"DRC anchor    {ANCHOR['DRC']}: C={DRC_C:.0f} D={DRC_D:.0f} R={DRC_R:.0f} "
      f"iso={d['I'][ia]:.0f}  (crude CFR {DRC_D / DRC_C:.4f}, "
      f"resolved share {(DRC_D + DRC_R) / DRC_C:.4f})")
print(f"Uganda anchor {ug['date']}: C={UG_C:.0f} D={UG_D:.0f} "
      f"recoveries={ug['recoveries']} tested={ug['total_persons_tested']} "
      f"(= {float(ug['total_persons_tested']) / UG_C:.1f}/case) "
      f"active_contacts={ug['active_contacts_under_follow_up']} "
      f"admissions={ug['current_admissions']}")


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
    print(f"  {name:30s} med {s['median']:.3f}  50% [{s['lo50']:.3f},{s['hi50']:.3f}]"
          f"  90% [{s['lo90']:.3f},{s['hi90']:.3f}]")
    return s


# ============================================================================== DRC
print("\nDRC")

# --- p_obs : delay-adjusted CFR among ASCERTAINED cases -----------------------------
# scripts/underreporting_cfr_deconv_2026-09-01.py at anchor 2026-08-28 (C=5945 D=2862):
#   crude 0.4814 | Nishiura (u_T=0.9506) 0.5064 | joint deaths+recoveries Poisson MLE at
#   kappa_hat=0.531 -> 0.5064 | back-calc, free delay: full 0.515 / mature 0.529 /
#   last-8wk 0.538 / last-6wk 0.534 / last-4wk 0.542 | kappa fixed 0.4/0.5/0.6/0.8/1.0 ->
#   0.468/0.497/0.528/0.591/0.651 | post-mortem mixture phi .2-.5 -> 0.501/0.497/0.494 |
#   delay sensitivity: fast 2.5/4.0 -> 0.495, onset-basis 7.5/6.8 -> 0.530,
#   slow 9.0/5.0 -> 0.540 | deaths-only LS 0.569, joint LS no-kappa 0.645 (upper outliers).
#   Expanding-window cCFR: .508 (07-22) .489 (07-29) .490 (08-05) .505 (08-12) .508 (08-19)
#   .507 (08-26) .506 (08-28 ANCHOR) .501 (08-30 post-anchor) -- a SIX-reading plateau in
#   0.489-0.508 that is now gently EASING at the tail rather than rising.
#   Raw incremental CFR 7/14/21/28 d: .526/.535/.543/.546 -- spread 0.020 (was 0.028),
#   and the weekly incremental CFR has fallen three weeks running: .555 -> .543 -> .526.
#   The nowcast target is the CUMULATIVE undercount, so the cumulative-ledger cCFR (0.506)
#   is the centre and the (still higher) recent windows are a modest upward pull.
#   Centre 0.513 -> 0.511; logit sd 0.215 -> 0.212 (sixth plateau reading; incremental
#   band tightened 0.028 -> 0.020; the last-4-week back-calculation converged to an
#   IDENTIFIED delay for the first time instead of pegging the sd bound).
#   90% ~ [0.424, 0.597].
P_OBS_MED, P_OBS_SD_LOGIT = 0.511, 0.212
p_obs = expit(logit(P_OBS_MED) + rng.normal(0, P_OBS_SD_LOGIT, N))
show("p_obs (adj CFR, ascertained)", p_obs)

# --- p_bench : CFR under COMPLETE ascertainment ------------------------------------
# Pooled primary-literature Bundibugyo-virus CFR, both sources re-verified this run:
#   Uganda 2007 (Wamala, EID 2010;16(7)): "Overall, 39 of the 116 persons with confirmed
#     and probable EHF died (CFR 34%)"                                -> 39/116 = 0.336
#   DRC 2012 Isiro (Kratz, PLOS One 2015): "36 confirmed, 21 probable and 5 suspect
#     cases, including 34 fatalities (CFR 54,8%)"                     -> 34/62  = 0.548
#   pooled (39+34)/(116+62) = 73/178 = 0.410
# Shaded to 0.400 because those historical ledgers were themselves incomplete and their
# probable class was dominated by fatal community cases (Isiro: "The CFR for community
# cases was 55.9%, i.e. 93.8% for probable and 22.2% for confirmed cases"), so the pooled
# value leans HIGH as an estimate of the complete-ascertainment CFR.
# sd 0.065 spans CEPI's "case fatality rates of between 30 percent and 50 percent".
# UNCHANGED from the previous two runs.
p_bench = beta_ms(0.400, 0.065)
show("p_bench (BDBV CFR)", p_bench)

# --- D2 : death reporting rate = (confirmed / known) x (known / true) --------------
# (a) confirmed/known.  Anchors:
#     DRC 2018-20 (WHO final tally): "Total of 3481 cases (3323 confirmed, 158 probable).
#       Of these, 2299 people died"  -> at most 158 probable among 2299 deaths -> >= 0.931
#     Red Cross safe-and-dignified-burial study, eastern DRC 2018-19 (Warsame et al.,
#       BMC Med 2023;21:484): oral-swab collection "93.6%" complete for community deaths;
#       "99% were responded to" of "14,624 dispatch alerts"; but only "61% of SDBs were
#       successful" overall (90.5% for confirmed cases), "12.5% (1754/14,035)" of alerts
#       met community and/or family non-acceptance, and performance declined markedly
#       "from February to May 2019" during high-insecurity periods.
#     BDBV-specific counter-anchors, far worse: Uganda 2007 17/39 -> 0.436; Isiro 2012
#       (9/18 ETC-confirmed + 4/18 community-confirmed) 13/34 -> 0.382.
#     NUDGED 0.870 -> 0.872 (+0.002 only).  Supporting: the confirmed-death load eased
#       25% week-on-week (49.0 -> 36.6 deaths/day), which is the single biggest driver of
#       burial-team and post-mortem-swab capacity; fourth consecutive week of rising
#       outcome resolution ((D+R)/C 0.693 -> 0.705); and the 2026-08-22 row, which last
#       run existed only as a re-identified grid scrape (D=2642, R=1200), is now carried
#       by the authoritative mirror with exactly those values, confirming SitRep fidelity.
#     Held to +0.002 rather than more because of the new counter-signal: the suspect
#       isolation census hit a series high (896) while confirmations decelerated, so the
#       confirmation funnel is under MORE pressure, and confirmed deaths need a swab too.
#     Still far below the 0.93 modern anchor: the 2026 death load is ~11x the 2018-20
#       daily average (2299 deaths / 694 days = 3.3/day), the zone is insecure/M23-
#       affected, and the reported column is CONFIRMED-only, which by the WHO case
#       definition excludes unswabbed ("probable") deaths by construction.  sd 0.066 held.
d_conf_known = beta_ms(0.872, 0.066)
# (b) known/true: deaths that never generate ANY alert - concealed or unsafe burials,
#     distrust-driven avoidance, deaths in insecure/M23-affected zones.  "Of the total
#     deaths (1147) currently listed in surveillance systems, approximately two thirds
#     (68%) occurred outside of ETCs" (WHO DON 2019-05-16), i.e. where an alert is
#     optional; and BDBV community deaths that escape testing are real deaths (Isiro
#     probable-community CFR 93.8%).  NUDGED 0.855 -> 0.857: the isolation census reaching
#     a series high (896) while confirmed incidence decelerates shows the alert/isolation
#     net is being cast wider than the confirmed ledger, and community-death alerts are
#     the main entry route for known-but-unconfirmed deaths.  There is still NO in-repo
#     measurement of this quantity, so sd stays deliberately wide at 0.075.
d_known_true = beta_ms(0.857, 0.075)
# structural shock 0.100 -> 0.105: the confirmation-funnel ambiguity is genuinely new
# uncertainty about the DIRECTION of ascertainment change (see D3), and it applies to
# deaths as well as cases because a confirmed death requires a positive swab.
rho_d_drc = np.clip(
    expit(logit(np.clip(d_conf_known * d_known_true, 1e-6, 1 - 1e-6))
          + rng.normal(0, 0.105, N)), 1e-4, 0.99)
show("rho_d DRC (D2)", rho_d_drc)

# --- D1 : cases via the CFR identity  p_obs = (rho_d / rho_c) * p_true --------------
# Russell (BMC Med 2020;18:332): "The ratio of this baseline CFR to our estimate of the
# dCFR for a given country can be used to derive a crude estimate of the proportion of
# symptomatic cases that go unreported for this country."  That is the rho_d = 1 special
# case; generalised here to rho_c = rho_d * p_bench / p_obs.
rho_c_d1 = np.clip(rho_d_drc * p_bench / p_obs, 1e-4, 0.98)
show("D1 rho_c (CFR route)", rho_c_d1)

# --- D4 : analogue prior on EVD case reporting rate --------------------------------
#   Gignoux (EID 2015) Chapman capture-recapture, Montserrado 2014 -> ~0.26 (cited as 0.33
#     by Dalziel);  Meltzer/CDC correction factor 2.5 -> 0.40;  Dalziel (PLoS NTD 2018;
#     12(1):e0006161) districts 0.68 / 0.55 / 0.33 / 0.27 on 2014-10-20, "Reporting rates
#     increased over the course of the epidemic in all districts in the data, so that by
#     March 30, 2015, reporting rates in all districts were estimated to be at or above
#     Scarpino et al.'s estimate of 0.83";  PREVAIL (JID 2022) ~0.83 ceiling even inside a
#     followed household-contact cohort;  PLOS NTD 2019 (DRC North Kivu): "we estimated the
#     proportion of reported cases (out of all known cases) in DRC to range from a low of
#     68% to a high of 96%".
#   NUDGED 0.605 -> 0.608 (+0.003 only).  The condition the previous run said was missing
#   for Dalziel's maturation effect -- a DECLINING epidemic -- has now arrived: confirmed
#   incidence is monotonically decreasing across windows (69.6/d over 7 d < 78.7 over 14 d
#   < 85.5 over 21 d), the response is ~15 weeks old, and outcome resolution has risen four
#   weeks running.  The nudge is nonetheless kept tiny because the confirmation-funnel
#   diagnostic (below) says part of that "decline" may be throughput, not epidemiology.
#   Still held well below the DRC-2018-19 0.68-0.96 range: the 2026 case load is ~14x that
#   outbreak's daily average (3481/694 = 5.0 cases/day) and the zone is insecure.
#   sd 0.132 -> 0.133 (the funnel ambiguity offsets the pipeline-visibility gain).
rho_c_d4 = beta_ms(0.608, 0.133)
show("D4 rho_c (analogue)", rho_c_d4)

# non-circular cross-check: invert the CFR identity through the ANALOGUE prior
xchk = np.clip(rho_c_d4 * p_obs / p_bench, 0, 1)
print(f"  [check] D4-implied rho_d = rho_c_D4 * p_obs/p_bench median {np.median(xchk):.3f}"
      f"   vs D2 mechanistic build {np.median(rho_d_drc):.3f}"
      f"   (gap {abs(np.median(xchk) - np.median(rho_d_drc)):.3f})")

# --- combine the two case routes on the logit scale + D3 structural shock ----------
# D3 widens rather than moves.  Components this run:
#   * NEW, and the dominant new signal: confirmation-funnel pressure.  The suspect
#     isolation census reached a SERIES HIGH of 896 at the anchor while the 7-day
#     confirmation rate fell to 69.6/day, so the census is worth 12.88 days of
#     confirmations -- up monotonically from 7.96 d on 08-20 and back to the mid-July
#     level.  Reading A: real epidemiological decline with a broad alert net (ascertainment
#     stable/improving).  Reading B: confirmation throughput is now the binding constraint,
#     so the confirmed ledger is falling behind true incidence.  The data cannot separate
#     them, and the two readings point in OPPOSITE directions, so the shock widens
#     0.175 -> 0.185.
#   * `suspected_cases_under_investigation` still dark since 2026-08-04 (13 393, ~3.4 per
#     confirmed case at that date).  Part of that pool is lost permanently (abscondment,
#     burial before sampling, loss to follow-up), not merely resolved late.
#   * The 07-21 -> 07-22 harmonisation batch (+369 cases, +236 deaths, batch CFR 0.640).
#   * Polonsky (EID 2021;27(12):3063-3072) unilist capture-recapture on DRC 2018-2020:
#     contact tracing "identified almost all (n = 792, 99%) of case-patients with any
#     contacts but only half (n = 207, 48%) of case-patients with infected contacts".
w1, w2 = 0.60, 0.40
lc = w1 * logit(np.clip(rho_c_d1, 1e-4, 0.98)) + w2 * logit(np.clip(rho_c_d4, 1e-4, 0.98))
rho_c_drc = np.clip(expit(lc + rng.normal(0, 0.185, N)), 1e-4, 0.97)
show("rho_c DRC (combined)", rho_c_drc)

print(f"  implied true cases  {DRC_C / np.median(rho_c_drc):7.0f} "
      f"(90% {DRC_C / np.quantile(rho_c_drc, .95):.0f}-"
      f"{DRC_C / np.quantile(rho_c_drc, .05):.0f})  vs {DRC_C:.0f} reported")
print(f"  implied true deaths {DRC_D / np.median(rho_d_drc):7.0f} "
      f"(90% {DRC_D / np.quantile(rho_d_drc, .95):.0f}-"
      f"{DRC_D / np.quantile(rho_d_drc, .05):.0f})  vs {DRC_D:.0f} reported")
tcfr = np.median((DRC_D / rho_d_drc) / (DRC_C / rho_c_drc))
print(f"  implied TRUE crude CFR {tcfr:.3f} (reported crude {DRC_D / DRC_C:.3f});  "
      f"coherence: {tcfr:.3f} x p_obs/crude = "
      f"{tcfr * P_OBS_MED / (DRC_D / DRC_C):.3f} vs p_bench 0.400")

# =========================================================================== Uganda
print("\nUganda")
# HELD EXACTLY at the previous run's parameterisation, deliberately.
# The Uganda inputs are BYTE-IDENTICAL to the previous run: numerical_data_uganda_cases.csv
# and numerical_data_uganda_numerical_values.csv are unchanged, and the ONLY change in the
# whole Uganda folder is the metadata field dashboard_updated_relative, "Updated 28 days
# ago" -> "Updated 35 days ago".  Elapsed time is NOT evidence about this quantity: the
# target is a PERMANENT, May-June-phase undercount (mild cases that never presented while
# transmission was live) of a ledger frozen at the 2026-07-28 anchor.  Seven more days of
# a stale dashboard neither adds nor removes any of those cases, so both the mean and the
# sd are held; nothing is ratcheted.
#
# The CFR route gives NO evidence of case under-ascertainment: all 20 outcomes are
# resolved (18 recoveries + 2 deaths), so p_obs = 2/20 = 0.100 with no delay adjustment
# needed -- FAR BELOW p_bench 0.400, and below the 40% among acute-confirmed BDBV cases in
# Uganda 2007.  p_bench/p_obs = 4.0 exceeds 1 even at the Clopper-Pearson upper bound
# (0.400/0.317 = 1.26), so the identity would imply rho_c > rho_d, i.e. mild cases were
# CAPTURED.  It is therefore used as a qualitative upward signal only, never as a
# multiplier.  The estimate rests on the in-repo surveillance-performance metrics:
#   594/604 alerts verified (98.3%); 821/831 contacts completed 21-day follow-up (98.8%);
#   0 active contacts; 0 current admissions; 3525 persons tested = 176 per confirmed case;
#   5465 travellers screened; 15 imported / 5 locally acquired; and no new confirmed case
#   since 2026-06-21 -- 37 days before the anchor, 72 days before forecast_date
#   (>1.7 x the 42-day two-incubation-period rule).
# Residual: PREVAIL's ~17% of symptomatic contacts with unrecognised EVD implies an ~0.83
#   ceiling even inside a well-followed cohort, which is why the median is not driven to 1.
rho_c_ug = beta_ms(0.880, 0.087)
show("rho_c Uganda", rho_c_ug)

# Deaths: outcome recording among KNOWN cases is complete (20 = 18 + 2), so missed deaths
# can only come from ENTIRELY missed cases, which are selected towards mild illness -- a
# fatal VHF in a district under declared-outbreak surveillance is very likely to generate
# one of the 604 alerts.  Modelled explicitly:
missed_cases = UG_C * (1.0 / np.clip(rho_c_ug, 1e-3, 1) - 1.0)
cfr_missed = beta_ms(0.20, 0.08)   # below the 0.40 BDBV benchmark: fatal cases alert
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
print("\nsensitivity: combined DRC rho_c under alternative p_bench / p_obs / D4 means")
base_lc_d4 = logit(np.clip(rho_c_d4, 1e-4, 0.98))
shock = rng.normal(0, 0.185, N)
for pb in (0.30, 0.35, 0.40, 0.45, 0.50):
    d1 = np.clip(rho_d_drc * pb / p_obs, 1e-4, 0.98)
    v = np.clip(expit(w1 * logit(d1) + w2 * base_lc_d4 + shock), 1e-4, 0.97)
    print(f"  p_bench={pb:.2f} -> rho_c {np.median(v):.3f}   (D1 alone {np.median(d1):.3f})")
for po in (0.47, 0.511, 0.55, 0.60):
    pv = expit(logit(po) + rng.normal(0, P_OBS_SD_LOGIT, N))
    d1 = np.clip(rho_d_drc * p_bench / pv, 1e-4, 0.98)
    v = np.clip(expit(w1 * logit(d1) + w2 * base_lc_d4 + shock), 1e-4, 0.97)
    print(f"  p_obs={po:.3f}  -> rho_c {np.median(v):.3f}")
for m4 in (0.50, 0.608, 0.70):
    alt = beta_ms(m4, 0.133)
    v = np.clip(expit(w1 * logit(np.clip(rho_c_d1, 1e-4, .98))
                      + w2 * logit(np.clip(alt, 1e-4, .98)) + shock), 1e-4, 0.97)
    print(f"  D4 mean={m4:.3f} -> rho_c {np.median(v):.3f}")
for ck in (0.82, 0.872, 0.93):
    alt = np.clip(expit(logit(np.clip(beta_ms(ck, 0.066) * d_known_true, 1e-6, 1 - 1e-6))
                        + rng.normal(0, 0.105, N)), 1e-4, 0.99)
    print(f"  confirmed/known={ck:.3f} -> rho_d {np.median(alt):.3f}")
for kt in (0.80, 0.857, 0.91):
    alt = np.clip(expit(logit(np.clip(d_conf_known * beta_ms(kt, 0.075), 1e-6, 1 - 1e-6))
                        + rng.normal(0, 0.105, N)), 1e-4, 0.99)
    print(f"  known/true={kt:.3f}      -> rho_d {np.median(alt):.3f}")
