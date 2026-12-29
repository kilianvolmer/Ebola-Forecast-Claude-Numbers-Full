#!/usr/bin/env python3
"""
EVIDENCE / PROVENANCE AUDIT for the present-state underreporting nowcast.
2026 Bundibugyo EVD outbreak, DR Congo.
forecast_date 2026-12-29 | information cutoff 2026-12-29T01:16Z | anchor 2026-12-25.

EVERY current-outbreak case and death figure used anywhere in this run is read from
    data/processed/DRC_numerical_data_daily.csv       (+ its metadata sidecar)
by this module.  Nothing about this outbreak's counts is hard-coded or taken from the
web.  External numbers appearing below are, without exception, one of:
    * a benchmark CFR from the historical BDBV literature,
    * a surveillance-performance indicator (a RATE, with its own denominator),
    * a composition SHARE (community-death share, provincial share),
    * a contact-pool share,
    * an external MODEL's ascertainment RATIO,
and each is cited inline and in reasoning/2026-12-29_underreporting-full.md.

ANCHOR RULE (from the task, applied literally)
    anchor_date = the latest date on or before the information cutoff on which the DRC
    series reports EITHER cumulative confirmed cases OR cumulative confirmed deaths.
    Derived here from the CSV TEXT (not from the loader), so the rule is applied to the
    file as published.  The 2026-12-26 and 2026-12-27 rows carry isolation (and, on
    12-27, recovered) values but NO confirmed case or death count, so neither qualifies:
    the anchor is 2026-12-25 and sits TWO days behind the series end.

THE HEADLINE OF THIS RUN -- LAST WEEK'S TWO ADVERSE SIGNALS WERE BOTH RETRACTED BY THEIR
OWN SOURCE.
  (1) WHO AFRO Weekly External Situation Report 31 (data as of 2026-12-13) states that
      "the national database was revised after the previous report, which gave 84.5% for
      week 49": SDB completion for week 49 is restated to 1064/1128 (94.3%) and week 50
      reads 1448/1551 (93.4%).  The 84.5% collapse that drove last run's reversal of `q`
      (0.790 -> 0.775) was a database artefact.
  (2) THE CASE-DETECTION DISCRIMINATOR REVERTED.  Community deaths were 150 of the 437
      confirmed cases reported in week 50 = 34.3%, against the 41% of week 49 that WHO
      had called "a deterioration of case detection".  The ledger reproduces it (150/438
      = 34.2%).  The 41% was one week, not a level shift.
  (3) THE CASCADE IMPROVED ON ITS NAMED WEAK POINT: 1826 of 3061 investigated suspected
      cases (59.7%) were isolated and transferred within 24 h, against a restated 48.6%
      (1671/3438) in week 49.  Contact follow-up recovered: 81.5% weekly (80.6% in week
      49), ECDC's 2026-12-23 reading 78.6% (74.4% a week earlier), Nord-Kivu 77.6% from
      74.7% on a LARGER pool.
  (4) THE DEATH-SIDE COMPOSITION EASED: the community share of confirmed deaths fell to
      60.0% (150/250) from 64.2%, the lowest since week 46.
  (5) PROVENANCE IS THE BEST IT HAS BEEN.  AFRO31 matches the ledger on ALL FOUR columns
      at 2026-12-13 and its weekly counts reconcile EXACTLY once its own stated
      retrospective addition (one case and one death in Nord-Ubangi) is applied; ECDC's
      2026-12-23 update matches all four columns at 2026-12-21 and its eight-province
      split sums exactly; X1's confirmed denominator matches at 2026-12-18; and 14 of 14
      rejected scrape values for the confirmed columns equal the ledger's own daily
      increment.
  (6) AGAINST THAT: the anchor is two days behind the series end for the first time in
      seven runs, the 2026-12-26 scrape put an implausible isolation census (229) into
      the series, insecurity is unchanged with WHO warning that reported DECREASES "need
      to be considered within the context of insecurity incidents, which may decrease
      surveillance reporting", and the national surveillance pillar now names "the low
      reporting of community deaths and the low proportion of bodies swabbed" among its
      main challenges.
"""

import csv
import datetime as dt
import importlib.util
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
DRC_META = os.path.join(REPO, "data", "processed",
                        "DRC_numerical_data_daily_metadata.json")
DECONV_SRC = os.path.join(REPO, "scripts", "underreporting_cfr_deconv_2026-09-15.py")

FORECAST_DATE = dt.date(2026, 12, 29)
CUTOFF_DATE = dt.date(2026, 12, 29)        # information cutoff 2026-12-29T01:16Z
PRIOR_ANCHOR = dt.date(2026, 12, 18)       # the 2026-12-22 run's anchor

# What the 2026-12-22 run published, for the retrospective validation in section 2.
PRIOR_RUN = {
    "anchor": dt.date(2026, 12, 18),
    "row": {"C": 13566.0, "D": 6800.0, "R": 3815.0, "I": 1036.0},
    "p_obs": 0.5100,
    "rho_c": 0.542, "rho_c_90": (0.401, 0.703),
    "rho_d": 0.713, "rho_d_90": (0.535, 0.853),
    "s": 0.62827, "q": 0.775, "conf_known": 0.849, "known_true": 0.832,
    "inc_cfr7": 0.5515,
    "expanding_span": 0.0014,
    "backcalc_range": (0.512, 0.597),
    "funnel": 17.80,
    "s_measured_frac": 0.361, "s_unmeasured_frac": 0.231,
    "don_staleness_days": 12,
    "tail_deaths": 416, "tail_days": 12,
    "contact_fu_now": 0.81456,
    "legA": 0.7426, "legB": 0.782,
    "x1_mult_med": 2.1281, "x1_implied_logsd": 0.2239,
    "carry_rule_errors": (0.00228, 0.02191, 0.01438),   # the first three scorings
}

# Spot dates re-checked for silent revision (section 2).
SPOT_DATES = [dt.date(2026, 11, 7), dt.date(2026, 11, 14), dt.date(2026, 11, 20),
              dt.date(2026, 11, 29), dt.date(2026, 12, 5), dt.date(2026, 12, 8),
              dt.date(2026, 12, 12), dt.date(2026, 12, 15), dt.date(2026, 12, 18)]

# =====================================================================================
# EXTERNAL INPUTS.  Each is a SHARE, a RATE or a RATIO -- never a count that enters a
# cumulative total.  Every denominator is cross-walked against the repository below.
# =====================================================================================

# ---- S1: Kabasele D. et al., MMWR 2026;75:554-556, indicators as of 2026-08-21.
S1_OUT_ETU_SHARE = 0.590          # "59% of confirmed Ebola deaths are occurring outside an ETU"
S1_ALERTS_TESTED = 0.72           # 72% of validated alerts laboratory-tested (target >90%)
S1_SDB_COVERAGE = 0.49            # 49% SDB-team coverage  (SUPERSEDED by AFRO29/30/31)

# ---- X22: WHO AFRO Weekly External Situation Report 15, data as of 2026-08-23.
AFRO15_ASOF = dt.date(2026, 8, 23)
AFRO15_WINDOW_DAYS = 7
AFRO15_COMMUNITY = (171, 302)     # "171 (56.6%) in the community" of 302 deaths in 7 d
AFRO15_URL = ("https://www.afro.who.int/sites/default/files/2026-08/"
              "Wk_Ext_SitRep_1523082026_0.pdf")

# ---- X4 / X7 / X10 / X11: WHO DON 619, 622, 625, 630 death-location splits.
DON619_ASOF = dt.date(2026, 10, 6)
DON622_ASOF = dt.date(2026, 10, 20)
DON625_ASOF = dt.date(2026, 11, 3)
DON630_ASOF = dt.date(2026, 11, 17)
DON625_WINDOW_START_PREV = dt.date(2026, 10, 20)   # "since 21 October"
DON630_WINDOW_START_PREV = dt.date(2026, 10, 27)   # "since 28 October"
DON619_COMMUNITY = (264, 372)
DON622_COMMUNITY = (307, 482)
DON625_COMMUNITY = (335, 512)
DON630_COMMUNITY = (452, 720)

# ---- X25: WHO AFRO Weekly External Situation Report 29, data as of 2026-11-29.
AFRO29_ASOF = dt.date(2026, 11, 29)
AFRO29_W48_START_PREV = dt.date(2026, 11, 22)          # week 48 = 11-23 .. 11-29
AFRO29_W47_START_PREV = dt.date(2026, 11, 15)          # week 47 = 11-16 .. 11-22
AFRO29_W48_COMMUNITY = (157, 250)
AFRO29_W47_COMMUNITY = (158, 241)
AFRO29_URL = "https://iris.who.int/bitstreams/724b2c0a-50d7-4d1c-99cc-51f2fb5c43e2/download"

# ---- X27: WHO AFRO Weekly External Situation Report 30, data as of 2026-12-06.
AFRO30_ASOF = dt.date(2026, 12, 6)
AFRO30_W49_START_PREV = dt.date(2026, 11, 29)          # week 49 = 11-30 .. 12-06
AFRO30_W49_COMMUNITY = (194, 302)
AFRO30_SDB_W49_AS_PUBLISHED = (1017, 1204)             # 84.5%  -- RESTATED by AFRO31
AFRO30_SDB_W48_RESTATED = (1260, 1316)                 # 95.7%
AFRO30_ISOLATED_24H_W49_AS_PUBLISHED = (1475, 3005)    # 49.1%  -- RESTATED by AFRO31
AFRO30_ITURI_SWAB_FAILURES_0612 = (16, 63)             # 16 sampling failures of 63 swabbed
AFRO30_POSTMORTEM_SWABS_W49 = (209, 870)               # 24.0% positive
AFRO30_LIVE_POSITIVITY_W49 = 290 / 2099                # 13.8%
AFRO30_URL = ("https://iris.who.int/server/api/core/bitstreams/"
              "6ce445c7-f259-4196-b0d8-503bd9677e04/content")

# ---- X31: WHO AFRO Weekly External Situation Report 31 -- NEW THIS RUN.
#      Data as of 2026-12-13 (epidemiological week 50, 7-13 December), published
#      2026-12-23.  Retrieved and text-extracted 2026-12-29 from the IRIS bitstream
#      content endpoint (the /bitstreams/<uuid>/download URL returns 403 to a client).
AFRO31_ASOF = dt.date(2026, 12, 13)
AFRO31_W50_START_PREV = dt.date(2026, 12, 6)           # week 50 = 12-07 .. 12-13
AFRO31_URL = ("https://iris.who.int/server/api/core/bitstreams/"
              "6825994d-efc1-49d8-b878-077160b2ab87/content")
AFRO31_LISTING = ("https://www.afro.who.int/countries/democratic-republic-of-congo/"
                  "publication/who-afro-situation-report-ebola-virus-disease-outbreak-"
                  "drc-kenya-nigeria-06-31")
# "Community deaths fell from 194 in week 49 to 150 in week 50, while deaths in treatment
#  facilities declined from 108 to 100.  Consequently, the proportion of deaths occurring
#  in the community decreased from 64.2% to 60.0%, the lowest since week 46."
AFRO31_W50_COMMUNITY = (150, 250)
AFRO31_ROW_CLAIMS = {"C": 13278, "D": 6635, "R": 3729, "I": 1102}
AFRO31_WEEKLY_CASES = {49: 474, 50: 437}
AFRO31_WEEKLY_DEATHS = {45: 228, 46: 239, 47: 241, 48: 250, 49: 302, 50: 250}
# "The cumulative totals also include one case and one death retrospectively added in
#  Nord-Ubangi (11 cases, two deaths)."  -- this is why the LEDGER's week-50 increments
#  are 438 and 251 against the report's 437 and 250.
AFRO31_RETRO_ADDED = {"cases": 1, "deaths": 1}
AFRO31_21D_NOW = {"cases": 1391, "deaths": 802}        # weeks 48-50 (sitrep-sum basis)
AFRO31_21D_PREV = {"cases": 1354, "deaths": 708}       # weeks 45-47
AFRO31_21D_CUM_BASIS = {"cases_now": 1392, "cases_prev": 1354}
# Community deaths measured against all confirmed CASES ("identified only after death").
AFRO31_COMMUNITY_DEATH_PER_CASE = {47: 0.35, 48: 0.33, 49: 0.41,
                                   50: 150 / 437}       # 34.3%
# Surveillance cascade, week 50.
AFRO31_ALERTS_W50 = 33826            # -4.5% on week 49's 35 410; "All alerts were verified"
AFRO31_ALERTS_W49 = 35410
AFRO31_ALERTS_ALL_VERIFIED = True
AFRO31_ALERTS_VALIDATED_W50 = 3550   # 10.5% validated as suspected cases
AFRO31_INVESTIGATED_W50 = 3061
AFRO31_ISOLATED_24H_W50 = (1826, 3061)           # 59.7%
AFRO31_ISOLATED_24H_W49_RESTATED = (1671, 3438)  # 48.6%  (AFRO30 had said 1475/3005)
# Contacts.
AFRO31_CONTACTS_SEEN_WEEKLY = {49: 0.806, 50: 0.815}
AFRO31_CONTACTS_SEEN_1312 = (25399, 32169)       # 78.96% on 13 December, four provinces
AFRO31_CONTACTS_DAILY_AVG = {49: 34982, 50: 31132}
AFRO31_CONTACTS_SEEN_PROV_W50 = {"Nord-Kivu": 0.776, "Ituri": 0.917,
                                 "Haut-Uele": 0.743, "Tshopo": 0.941}
AFRO31_CONTACT_WORKLOAD_1312 = {"Nord-Kivu": 21415, "Ituri": 7891}
# Safe and dignified burials -- week 50 AND the RESTATED week 49.
AFRO31_SDB_W50 = (1448, 1551)                    # 93.4%
AFRO31_SDB_W49_RESTATED = (1064, 1128)           # 94.3% on the six days with data
AFRO31_SDB_REFUSALS = {49: 40, 50: 90}
AFRO31_SDB_BY_PROV_W50 = {"Ituri": 635 / 664, "Nord-Kivu": 735 / 788,
                          "Haut-Uele": 19 / 19, "Bas-Uele": 10 / 11, "Tshopo": 49 / 69}
AFRO31_ITURI_DEATH_ALERTS_SDB = (63, 75)         # 84% on 13 December (70% on 6 December)
AFRO31_ITURI_BODIES_SWABBED = (68, 73)           # 93% on 13 December (75% on 6 December)
AFRO31_TSHOPO_BODIES_SWABBED = (2, 14)           # family refusals
AFRO31_BASUELE_DEATH_ALERTS = (0, 16)            # none led to an SDB; two bodies swabbed
AFRO31_NK_BURIAL_BACKLOG_1312 = (70, 85, 83, 78)  # burials, new alerts, carried over, postponed
AFRO31_ITURI_COMMUNITY_ALERTS_1312 = (750, 326)  # alerts notified, of which deaths
# Laboratory (counts of samples and sites only -- no methods are used anywhere).
AFRO31_SAMPLES_W50 = (661, 4101)                 # 16.1% positive (17.4% in week 49)
AFRO31_LIVE_POSITIVITY_W50 = (293, 2233)         # 13.1% (13.8% the week before)
AFRO31_POSTMORTEM_SWABS_W50 = (160, 882)         # 18.1% positive (24.0% the week before)
AFRO31_TESTING_SITES = (35, 31)                  # 35 sites, 31 reporting results daily
# Composition and context.
AFRO31_W50_PROV_CASES = {"Nord-Kivu": 272, "Ituri": 153}
AFRO31_NK_3WK_DEATH_SHARE = 0.615                # weeks 48-50 (48.7% in weeks 45-47)
AFRO31_NK_3WK_CASE_SHARE = 0.574
AFRO31_CUM_ITURI_SHARE = 0.648
AFRO31_HEALTH_ZONES = (69, 178)
AFRO31_ACTIVE_ZONES = (41, 69)                   # 43 of 69 in AFRO30
AFRO31_CONTACTS_UNDER_FU = 32169
AFRO31_BED_OCCUPANCY = 0.615
AFRO31_ONSET_WEEKLY = {46: 373, 47: 359}         # DHIS2 line list, by week of ONSET
AFRO31_ONSET_REPORT_DELAY = (5, 14)              # median 5 d, 90th percentile 14 d
AFRO31_HZ_SILENT_42D = 19                        # >42 days without a confirmed case
AFRO31_TSHOPO_NOT_ISOLATED = 38                  # suspected cases not isolated over 3 days
AFRO31_IPC_WASH_ABOVE80 = (17, 191)              # facilities scoring >80% (5 of 95 in wk49)
AFRO31_HOUSEHOLD_DECON_W50 = (603, 801)          # 75.3% (401/539 = 74.4% in week 49)
AFRO31_ESS_SERVICES_DROP = 0.33                  # DHIS2: 33% raw drop in utilisation

# ---- X28: WHO Disease Outbreak News 2026-DON636 (still the newest BDBV DON).
#      Published 2026-12-18, data as of 2026-12-15.  Re-probed 2026-12-29:
#      DON637 = yellow fever, DON638 = MERS China, DON639-647 = HTTP 404.
DON636_ROW_ASOF = dt.date(2026, 12, 15)
DON636_ROW_CLAIMS = {"C": 13392, "D": 6710, "R": 3782, "I": 1135}
DON636_CONTACTS = (23713, 31873)             # 74.4% seen, four provinces
DON636_URL = "https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON636"

# ---- X32: ECDC event page, update of 2026-12-23 -- NEW THIS RUN.
ECDC_ASOF = dt.date(2026, 12, 21)            # "as of 22 December", data "up until 21 December"
ECDC_CLAIMS = {"C": 13759, "D": 6917, "I": 890, "R": 3885}
ECDC_PROV_CASES = {"Ituri": 8761, "Nord-Kivu": 4233, "Haut-Uele": 615, "Tshopo": 121,
                   "Bas-Uele": 13, "Nord-Ubangi": 11, "Sud-Kivu": 3, "Sud-Ubangi": 2}
ECDC_PROV_DEATHS = {"Ituri": 4193, "Nord-Kivu": 2423, "Haut-Uele": 255, "Tshopo": 38,
                    "Bas-Uele": 4, "Nord-Ubangi": 2, "Sud-Kivu": 1, "Sud-Ubangi": 1}
ECDC_PREV_ASOF = dt.date(2026, 12, 15)
ECDC_PREV_PROV_CASES = {"Ituri": 8647, "Nord-Kivu": 3982, "Haut-Uele": 613,
                        "Tshopo": 121, "Bas-Uele": 13, "Nord-Ubangi": 11,
                        "Sud-Kivu": 3, "Sud-Ubangi": 2}
ECDC_PREV_PROV_DEATHS = {"Ituri": 4137, "Nord-Kivu": 2273, "Haut-Uele": 254,
                         "Tshopo": 38, "Bas-Uele": 4, "Nord-Ubangi": 2,
                         "Sud-Kivu": 1, "Sud-Ubangi": 1}
ECDC_URL = "https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-23"

# ---- ECDC's "% of identified case contacts under follow-up in the affected provinces".
#      FIFTEEN readings now.  The 2026-11-09 reading is the verified outlier.
ECDC_CONTACT_FU = [("2026-10-30", 0.872), ("2026-11-03", 0.840), ("2026-11-05", 0.839),
                   ("2026-11-06", 0.827), ("2026-11-09", 0.698), ("2026-11-11", 0.797),
                   ("2026-11-12", 0.855), ("2026-11-13", 0.809), ("2026-11-16", 0.831),
                   ("2026-11-19", 0.816), ("2026-11-24", 0.851), ("2026-12-03", 0.812),
                   ("2026-12-10", 0.816), ("2026-12-17", 0.744), ("2026-12-23", 0.786)]
ECDC_FU_DIP_DATE = "2026-11-09"
ECDC_FU_BASELINE_DATE = "2026-10-30"         # the reading leg A's ORIGINAL mean was set on

# ---- X1 (epiforecasts) -- TWELFTH VINTAGE, cut-off 2026-12-18, built 2026-12-22.
#      Only the RATIO (infections / X1's own confirmed denominator) enters the arithmetic.
X1_CUTOFF = dt.date(2026, 12, 18)
X1_BUILT = dt.date(2026, 12, 22)
X1_CLAIMED_CONFIRMED = 13566                 # X1's own stated denominator
X1_INF_30 = (25469, 30280)
X1_INF_60 = (23193, 33454)
X1_INF_90 = (19996, 39907)
X1_P_DRC_30 = (0.525, 0.636)                 # "DRC reporting fraction"
X1_P_DRC_90 = (0.387, 0.812)
X1_DEATH_ASC_30 = (0.879, 0.915)
X1_DEATH_ASC_90 = (0.795, 0.950)
X1_DEATH_CONF_30 = (0.364, 0.460)
X1_CFR_INFECTION_30 = (0.49, 0.54)
X1_DELAY_CORR_CFR = (0.453, 0.483, 0.512)    # 90% CrI low, median, high
X1_WORST_RHAT_JOINT = 1.03
X1_URL = "https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary"
X1_URL_NATIONAL = "https://epiforecasts.io/BVDOutbreakSize/dev/estimates/national"

# ---- X12 / X7: the security term's two published counts (a RATIO only).
CONTACTS_LOST_SECURITY = 1000                # X12, DG's remarks, 2026-11-17
CONTACT_POOL_AT_THAT_TIME = 30130            # X7 (DON622), national pool under follow-up

# ---- B1 delay pmfs (WHO Ebola Response Team, NEJM 2014;371:1481-95, Table 2).
F_DEATH = (4.2, 6.4)        # hospitalisation -> death
F_REC = (11.8, 6.1)         # hospitalisation -> discharge

COLS = {"C": "national_cumulative_confirmed_cases",
        "D": "national_cumulative_confirmed_deaths",
        "R": "national_cumulative_recovered_cases",
        "I": "national_suspected_cases_in_isolation",
        "SC": "national_cumulative_suspected_cases",
        "SD": "national_cumulative_suspected_deaths",
        "UI": "national_suspected_cases_under_investigation"}


# =====================================================================================
def _raw_rows():
    """The DRC rows exactly as the CSV publishes them -- no loader, no interpolation."""
    with open(DRC_CSV, newline="") as fh:
        return [r for r in csv.DictReader(fh) if r["nom"] == "DRC"]


def derive_anchor_from_text():
    """Apply the task's anchor rule to the CSV TEXT.  Returns (anchor, series_end, rows)."""
    rows = _raw_rows()
    anchor = None
    series_end = None
    for r in rows:
        d = dt.date.fromisoformat(r["date"])
        if d > CUTOFF_DATE:
            continue
        series_end = d
        has_c = r[COLS["C"]].strip() != ""
        has_d = r[COLS["D"]].strip() != ""
        if has_c or has_d:
            anchor = (d, r[COLS["C"]].strip(), r[COLS["D"]].strip())
    return anchor, series_end, rows


def load_vetted(anchor, series_end, provisional):
    """Import the VETTED estimator unmodified; override only its three date constants."""
    spec = importlib.util.spec_from_file_location("deconv_vetted", DECONV_SRC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.ANCHOR = anchor
    mod.SERIES_END = series_end
    mod.PROVISIONAL = tuple(provisional)
    return mod


def build(verbose=True):
    def P(*a):
        if verbose:
            print(*a)

    E = {}
    P("=" * 86)
    P("EVIDENCE AUDIT  --  underreporting nowcast, forecast_date 2026-12-29")
    P("=" * 86)

    # ---------------------------------------------------------------- (1) THE ANCHOR
    (anchor_txt, c_txt, d_txt), series_end, rows = derive_anchor_from_text()
    P("\n(1) THE ANCHOR, derived from the CSV TEXT by the task's rule")
    P(f"    DRC rows: {len(rows)}   first {rows[0]['date']}   last {rows[-1]['date']}")
    P(f"    series end on/before cutoff: {series_end}")
    P(f"    latest row reporting cumulative confirmed CASES or DEATHS: {anchor_txt}")
    P(f"    -> anchor_date = {anchor_txt}   cases = {c_txt}   deaths = {d_txt}")
    for r in rows[-2:]:
        P(f"    the {r['date']} row: C='{r[COLS['C']]}' D='{r[COLS['D']]}' "
          f"R='{r[COLS['R']]}' I='{r[COLS['I']]}'  -> no confirmed case or death count, "
          f"so it does NOT qualify as the anchor")
    E["anchor"] = anchor_txt
    E["series_end"] = series_end
    E["anchor_C_text"] = c_txt
    E["anchor_D_text"] = d_txt
    E["anchor_to_series_end_days"] = (series_end - anchor_txt).days

    provisional = [dt.date.fromisoformat(r["date"]) for r in rows
                   if dt.date.fromisoformat(r["date"]) > anchor_txt
                   and dt.date.fromisoformat(r["date"]) <= CUTOFF_DATE]
    dv = load_vetted(anchor_txt, series_end, provisional)
    E["dv"] = dv
    d = dv.load_drc(verbose=False)
    dates, C, D, R, I = d["dates"], d["C"], d["D"], d["R"], d["I"]
    ix = {dd: i for i, dd in enumerate(dates)}
    ia = ix[anchor_txt]
    aC, aD = float(C[ia]), float(D[ia])
    E.update(dates=dates, C=C, D=D, R=R, I=I, ix=ix, ia=ia, aC=aC, aD=aD)
    assert abs(aC - float(c_txt)) < 1e-9 and abs(aD - float(d_txt)) < 1e-9, \
        "loader disagrees with the CSV text at the anchor"
    P(f"    loader agrees with the CSV text at the anchor: C={aC:.0f} D={aD:.0f}  OK")
    P(f"    the anchor sits {E['anchor_to_series_end_days']} DAYS BEHIND the series end "
      f"(0 d in each of the previous six runs)")

    # ------------------------------------------------------------- (2) PROVENANCE
    meta = json.load(open(DRC_META))
    P("\n(2) PROVENANCE AND DATA QUALITY")

    fb = meta.get("insp_fallback", {})
    fb_vals = fb.get("values", {}) or {}
    E["insp_fallback_date"] = fb.get("date")
    E["insp_fallback_values"] = fb_vals
    P(f"    standing insp_fallback: {fb.get('date')} (SitRep n.{fb.get('report_number')}) "
      f"-> {fb.get('post_url')}")
    P(f"      values: {fb_vals}")

    gapfbs = {g["date"]: g for g in meta.get("insp_gap_fallbacks", [])}
    E["gap_fallback_dates_recent"] = sorted(k for k in gapfbs if k >= "2026-12-01")
    fallback_cd_increment_dates = []
    for ds, g in sorted(gapfbs.items()):
        if ds < "2026-12-01":
            continue
        vc = g["values"].get(COLS["C"])
        vd = g["values"].get(COLS["D"])
        if vc is not None and vd is not None and float(vc) < aC and float(vd) < aD:
            fallback_cd_increment_dates.append(ds)
            P(f"      *** the {ds} scrape offers C='{vc}' and D='{vd}', FAR below the "
              f"{anchor_txt} cumulative levels ({aC:.0f}/{aD:.0f}): they are DAILY "
              f"INCREMENTS, not cumulative totals, and the pipeline left both columns "
              f"BLANK.  The anchor therefore does not move past {anchor_txt}. ***")
    E["fallback_cd_are_increments_dates"] = fallback_cd_increment_dates

    # The 2026-12-26 scrape DID put an isolation value into the series.  Flag it.
    iso_26 = None
    for r in rows:
        if r["date"] == "2026-12-26":
            iso_26 = float(r[COLS["I"]]) if r[COLS["I"]].strip() else None
    E["iso_2026_12_26"] = iso_26
    if iso_26 is not None:
        iso_prev = float(I[ia])
        E["iso_26_drop_frac"] = iso_26 / iso_prev - 1.0
        P(f"      *** the 2026-12-26 scrape put I={iso_26:.0f} into the series against "
          f"{iso_prev:.0f} on {anchor_txt} ({100 * E['iso_26_drop_frac']:+.1f}%) and "
          f"900 on 2026-12-27.  That is NOT a plausible one-day movement of a national "
          f"isolation census; it is treated here as a scrape artefact.  It touches "
          f"NEITHER confirmed column and so enters no quantity in this build except the "
          f"funnel diagnostic, which is read at the anchor. ***")

    # Frontier: the newest date each live indicator carries.
    frontier = {}
    for k in ("C", "D", "R", "I"):
        ds = [dt.date.fromisoformat(r["date"]) for r in rows
              if r[COLS[k]].strip() != "" and
              dt.date.fromisoformat(r["date"]) <= CUTOFF_DATE]
        frontier[k] = max(ds) if ds else None
    E["frontier"] = frontier
    E["frontier_gap_days"] = (frontier["C"] - anchor_txt).days if frontier["C"] else None
    P(f"    live-indicator frontier: C {frontier['C']}  D {frontier['D']}  "
      f"R {frontier['R']}  I {frontier['I']}")

    dark = {}
    for k in ("SC", "SD", "UI"):
        ds = [dt.date.fromisoformat(r["date"]) for r in rows if r[COLS[k]].strip() != ""]
        if ds:
            dark[k] = (max(ds), (anchor_txt - max(ds)).days)
    E["dark"] = dark
    P("    DARK indicators (the left-hand side of the funnel):")
    for k, (dd_, n) in dark.items():
        P(f"      {COLS[k]:48s} last {dd_}  ({n} d dark)")
    P("      -> 'suspected cases never tested' CANNOT be assessed from the repository")

    # Parser conflicts: the increment-reconciliation test.
    conf = meta.get("github_parser_conflicts", [])
    new_conf = [c for c in conf if dt.date.fromisoformat(c["date"]) > PRIOR_ANCHOR]
    rec_ok, rec_bad, level_conf, misread = 0, [], [], []
    for c in new_conf:
        cd = dt.date.fromisoformat(c["date"])
        for df in c["differences"]:
            col = df["column"]
            pv = float(df["parser_value"])
            j = ix.get(cd)
            jp = ix.get(cd - dt.timedelta(days=1))
            if j is None or jp is None:
                continue
            ser = {COLS["C"]: C, COLS["D"]: D, COLS["R"]: R, COLS["I"]: I}.get(col)
            if ser is None:
                continue
            inc = float(ser[j] - ser[jp])
            lvl = float(ser[j])
            if abs(pv - lvl) < 0.5:
                continue                                   # agrees with the level
            if abs(pv - lvl) <= 0.20 * max(lvl, 1.0):
                level_conf.append((c["date"], col, pv, lvl))
                continue
            other = [kk for kk, ss in (("C", C), ("D", D), ("R", R), ("I", I))
                     if abs(float(ss[j]) - pv) < 0.5 and
                     {"C": COLS["C"], "D": COLS["D"], "R": COLS["R"],
                      "I": COLS["I"]}[kk] != col]
            if other:
                misread.append((c["date"], col, pv, other))
                continue
            if col in (COLS["C"], COLS["D"]):
                if abs(pv - inc) < 0.5:
                    rec_ok += 1
                else:
                    rec_bad.append((c["date"], col, pv, inc))
    cd_values = sum(1 for c in new_conf for df in c["differences"]
                    if df["column"] in (COLS["C"], COLS["D"]))
    E["new_conflicts"] = [c["date"] for c in new_conf]
    E["increment_ok"] = rec_ok
    E["increment_total"] = cd_values
    E["increment_bad"] = rec_bad
    E["column_misreads"] = misread
    E["level_conflicts"] = level_conf
    P(f"    NEW mirror-vs-scrape conflicts since the last anchor: "
      f"{len(new_conf)} dates ({', '.join(E['new_conflicts'])})")
    P(f"      increment reconciliation on the CONFIRMED CASE/DEATH columns: "
      f"{rec_ok}/{cd_values}  (10/12 last run)")
    for dd_, col, pv, inc in rec_bad:
        P(f"        *** {dd_} {col}: parser {pv:.0f} vs ledger increment {inc:.0f} ***")
    for dd_, col, pv, other in misread:
        P(f"        *** {dd_} {col}: COLUMN MISREAD -- equals the {'/'.join(other)} column")
    P(f"      harmonisation-type LEVEL conflicts: {len(level_conf)}")

    ep = [c for c in conf if c["date"] == "2026-10-30"]
    gap = None
    if ep:
        for df in ep[0]["differences"]:
            if df["column"] == COLS["D"]:
                gap = float(df["parser_value"]) - float(df["github_value"])
    E["harmonisation_gap"] = gap
    E["harmonisation_days_since"] = (anchor_txt - dt.date(2026, 10, 30)).days
    P(f"    the 2026-10-30 harmonisation episode (scrape-minus-mirror {gap:+.0f}) has "
      f"NOT repeated for {E['harmonisation_days_since']} days")

    prior_row_now = {k: float({"C": C, "D": D, "R": R, "I": I}[k][ix[PRIOR_ANCHOR]])
                     for k in ("C", "D", "R", "I")}
    revised = {k: (PRIOR_RUN["row"][k], prior_row_now[k])
               for k in ("C", "D", "R", "I")
               if abs(PRIOR_RUN["row"][k] - prior_row_now[k]) > 1e-9}
    E["prior_anchor_row_now"] = prior_row_now
    E["prior_anchor_revised"] = revised
    P(f"    last run's anchor row ({PRIOR_ANCHOR}) published "
      f"{PRIOR_RUN['row']['C']:.0f}/{PRIOR_RUN['row']['D']:.0f}/"
      f"{PRIOR_RUN['row']['R']:.0f}/{PRIOR_RUN['row']['I']:.0f}; now reads "
      f"{prior_row_now['C']:.0f}/{prior_row_now['D']:.0f}/{prior_row_now['R']:.0f}/"
      f"{prior_row_now['I']:.0f}  -> {'REVISED: ' + str(revised) if revised else 'IDENTICAL'}")

    E["spot_dates_present"] = all(s in ix for s in SPOT_DATES)
    mono = {}
    for k, ser in (("C", C), ("D", D), ("R", R)):
        mono[k] = [dates[j] for j in range(1, ia + 1) if ser[j] < ser[j - 1] - 1e-9]
    E["monotonicity"] = mono
    P(f"    monotonicity breaks in the three cumulative columns: "
      f"{sum(len(v) for v in mono.values())}")

    # ------------------------------------------------- (3) THE DELAY-ADJUSTED CFR
    P("\n(3) p_obs -- THE DELAY-ADJUSTED CFR AMONG ASCERTAINED CASES (M1, Nishiura 2009)")
    ci, di, ri = dv.incidence(C), dv.incidence(D), dv.incidence(R)
    cia, dia, ria = ci[:ia + 1], di[:ia + 1], ri[:ia + 1]
    f_death = dv.disc_gamma(*F_DEATH)
    f_rec = dv.disc_gamma(*F_REC)
    uT = float(dv.u_factor(cia, f_death))
    p_obs = float(dv.nishiura_cfr(aC, aD, cia, f_death))
    crude = aD / aC
    E.update(p_obs=p_obs, uT=uT, crude_cfr=crude, cia=cia, dia=dia, f_death=f_death)
    P(f"    crude CFR  D/C = {aD:.0f}/{aC:.0f} = {crude:.5f}   [last run 0.50125]")
    P(f"    known-outcome fraction u_T (B1 pmf {F_DEATH[0]}/{F_DEATH[1]}) = {uT:.4f}")
    P(f"    p_obs = (D/C)/u_T = {p_obs:.4f}      [last run {PRIOR_RUN['p_obs']:.4f}]")
    P("    -> reporting DELAY is removed BEFORE any ascertainment inference, which is "
      "what keeps this task separate from the late-reporting task")

    th, ka = dv.joint_poisson_mle(cia, dia, ria, f_death, f_rec)
    E["mle_theta"], E["mle_kappa"] = th, ka
    P(f"    joint deaths+recoveries Poisson MLE: theta={th:.4f} (kappa={ka:.4f})  "
      f"-> agrees with M1 to {abs(th - p_obs):.5f}")

    exp_w = [float(dv.nishiura_cfr(C[j], D[j], ci[:j + 1], f_death))
             for j in range(ia - 6, ia + 1)]
    E["expanding"] = exp_w
    E["expanding_span"] = max(exp_w) - min(exp_w)
    E["expanding_monotone"] = all(exp_w[i] <= exp_w[i + 1] for i in range(len(exp_w) - 1))
    P(f"    expanding window, last seven readings: "
      f"{', '.join(f'{v:.4f}' for v in exp_w)}")
    P(f"      span {E['expanding_span']:.4f} (last run {PRIOR_RUN['expanding_span']:.4f}); "
      f"monotone: {E['expanding_monotone']}")

    inc_cfr, rates = {}, {}
    for k in (7, 14, 21, 28):
        j = ix[anchor_txt - dt.timedelta(days=k)]
        inc_cfr[k] = float((D[ia] - D[j]) / (C[ia] - C[j]))
        rates[k] = (float((C[ia] - C[j]) / k), float((D[ia] - D[j]) / k))
    E["inc_cfr"] = inc_cfr
    E["rates"] = rates
    E["case_rate7"], E["death_rate7"] = rates[7]
    P(f"    incremental CFR 7/14/21/28 d: "
      f"{inc_cfr[7]:.4f} / {inc_cfr[14]:.4f} / {inc_cfr[21]:.4f} / {inc_cfr[28]:.4f}"
      f"   [7-day last run {PRIOR_RUN['inc_cfr7']:.4f}]")
    P(f"    7-day rates: {rates[7][0]:.1f} cases/day, {rates[7][1]:.1f} deaths/day")

    pmf_batt = {}
    for mn, sd_ in ((2.5, 4.0), F_DEATH, (9.0, 5.0), (7.5, 6.8)):
        pmf_batt[(mn, sd_)] = float(dv.nishiura_cfr(aC, aD, cia, dv.disc_gamma(mn, sd_)))
    E["pmf_battery"] = pmf_batt
    P("    delay-pmf battery: " + "  ".join(
        f"{mn}/{sd_}->{v:.4f}" for (mn, sd_), v in pmf_batt.items()))

    pm_mix = {}
    for phi in (0.2, 0.35, 0.5):
        fm = (1 - phi) * f_death + phi * dv.disc_gamma(0.8, 1.0)
        pm_mix[phi] = float(dv.nishiura_cfr(aC, aD, cia, fm))
    E["postmortem_mix"] = pm_mix
    P("    post-mortem-confirmation mixture: " + "  ".join(
        f"phi={k}->{v:.4f}" for k, v in pm_mix.items()))

    bc = {}
    for st in (dt.date(2026, 8, 1), dt.date(2026, 9, 1), dt.date(2026, 9, 15),
               dt.date(2026, 10, 1), dt.date(2026, 10, 15), dt.date(2026, 11, 1),
               dt.date(2026, 11, 15), dt.date(2026, 12, 1)):
        t, sdl = dv.backcalc_free_delay(cia, dia, ix[st], str(st), quiet=True)
        bc[st] = (float(t), float(sdl))
    E["backcalc"] = bc
    th_vals = [v[0] for v in bc.values()]
    E["backcalc_range"] = (min(th_vals), max(th_vals))
    pegged = [str(k) for k, v in bc.items() if v[1] <= 0.51 or v[1] >= 29.0]
    E["backcalc_pegged"] = pegged
    P(f"    free-delay Poisson back-calculation, eight windows: theta in "
      f"[{min(th_vals):.4f}, {max(th_vals):.4f}]  (last run "
      f"{PRIOR_RUN['backcalc_range'][0]:.3f}-{PRIOR_RUN['backcalc_range'][1]:.3f}); "
      f"{len(pegged)} of 8 windows peg the delay sd at an optimiser bound")
    for k, (t, sdl) in bc.items():
        P(f"      from {k}: theta={t:.4f}  delay sd={sdl:5.2f} d"
          f"{'   <- PEGGED (degenerate)' if (sdl <= 0.51 or sdl >= 29.0) else ''}")

    # --------------------------------------------- (4) THE WINDOW DECOMPOSITION (M4)
    conv_a = np.convolve(cia, f_death)[:len(cia)]
    WIN = dv.windows(cia, dia, conv_a, dates, ia)
    W_wt = np.array([w[2] for w in WIN], float)
    W_pobs = np.array([w[4] for w in WIN], float)
    E["WIN"], E["W_wt"], E["W_pobs"] = WIN, W_wt, W_pobs
    P("\n(4) THE 4-WEEK WINDOW GRID (M4) -- re-cut this run")
    for a_, b_, dC_, dD_, pw in WIN:
        P(f"    {a_} .. {b_}   dC={dC_:6.0f}  dD={dD_:6.0f}  p_obs,w={pw:.4f}")
    P(f"    grid covers {W_wt.sum():.0f} of {aC:.0f} cases "
      f"({100 * W_wt.sum() / aC:.1f}%)")

    # ------------------------------------------------- (5) THE `s` SEGMENT WEIGHTS
    P("\n(5) `s` -- THE DEATH-WEIGHTED OUT-OF-TREATMENT-CENTRE SHARE OF CONFIRMED DEATHS")
    P("    WEIGHTS are the repository's own confirmed-death increments; only the SHARES "
      "are external, and every external DENOMINATOR is cross-walked below.")

    def dd_between(a_, b_):
        return float(D[ix[b_]] - D[ix[a_]])

    w = {}
    w["pre"] = float(D[ix[AFRO15_ASOF - dt.timedelta(days=AFRO15_WINDOW_DAYS)]])
    w["afro15"] = dd_between(AFRO15_ASOF - dt.timedelta(days=AFRO15_WINDOW_DAYS),
                             AFRO15_ASOF)
    w["gap"] = dd_between(AFRO15_ASOF, DON619_ASOF - dt.timedelta(days=12))
    w["don619"] = dd_between(DON619_ASOF - dt.timedelta(days=12), DON619_ASOF)
    w["don622"] = dd_between(DON619_ASOF, DON622_ASOF)
    w["don625"] = dd_between(DON622_ASOF, DON625_ASOF)
    w["don630"] = dd_between(DON625_ASOF, AFRO29_W47_START_PREV)
    w["afro29w47"] = dd_between(AFRO29_W47_START_PREV, AFRO29_W48_START_PREV)
    w["afro29w48"] = dd_between(AFRO29_W48_START_PREV, AFRO30_W49_START_PREV)
    w["afro30w49"] = dd_between(AFRO30_W49_START_PREV, AFRO30_ASOF)
    w["afro31w50"] = dd_between(AFRO31_W50_START_PREV, AFRO31_ASOF)
    w["tail"] = aD - float(D[ix[AFRO31_ASOF]])
    E["s_weights"] = w
    assert abs(sum(w.values()) - aD) < 1e-6, "segment weights do not sum to the anchor"
    P(f"    segment weights sum to {sum(w.values()):.0f} = anchor deaths {aD:.0f}  OK")

    xw = {}
    xw["AFRO15 302"] = (AFRO15_COMMUNITY[1], w["afro15"])
    xw["DON619 372"] = (DON619_COMMUNITY[1], w["don619"])
    xw["DON622 482"] = (DON622_COMMUNITY[1], w["don622"])
    xw["DON625 512"] = (DON625_COMMUNITY[1],
                        dd_between(DON625_WINDOW_START_PREV, DON625_ASOF))
    xw["DON630 720"] = (DON630_COMMUNITY[1],
                        dd_between(DON630_WINDOW_START_PREV, DON630_ASOF))
    xw["AFRO29 wk47 241"] = (AFRO29_W47_COMMUNITY[1], w["afro29w47"])
    xw["AFRO29 wk48 250"] = (AFRO29_W48_COMMUNITY[1], w["afro29w48"])
    xw["AFRO30 wk49 302"] = (AFRO30_W49_COMMUNITY[1], w["afro30w49"])
    xw["AFRO31 wk50 250"] = (AFRO31_W50_COMMUNITY[1], w["afro31w50"])
    E["denominator_crosswalks"] = xw
    P("    external death-denominator cross-walks against the ledger:")
    for k, (claimed, ledger) in xw.items():
        P(f"      {k:22s} claimed {claimed:5.0f}  ledger {ledger:6.0f}  "
          f"diff {claimed - ledger:+.0f}{'   EXACT' if abs(claimed - ledger) < 0.5 else ''}")
    P(f"      (AFRO31's week-50 denominator is one BELOW the ledger increment because "
      f"the report states its cumulative totals 'also include one case and one death "
      f"retrospectively added in Nord-Ubangi' -- the discrepancy is explained BY THE "
      f"SOURCE and the SHARE, not the count, is what this build uses)")

    # ---- The DON630 residual, DECONVOLVED TWICE, entirely on LEDGER weights.
    w630_deaths = dd_between(DON630_WINDOW_START_PREV, DON630_ASOF)
    s630_claimed = DON630_COMMUNITY[0] / DON630_COMMUNITY[1]
    w630_comm = s630_claimed * w630_deaths
    o1_deaths = dd_between(DON630_WINDOW_START_PREV, DON625_ASOF)
    s625_claimed = DON625_COMMUNITY[0] / DON625_COMMUNITY[1]
    o1_comm = s625_claimed * o1_deaths
    o2_deaths = dd_between(AFRO29_W47_START_PREV, DON630_ASOF)
    s_w47 = AFRO29_W47_COMMUNITY[0] / AFRO29_W47_COMMUNITY[1]
    o2_comm = s_w47 * o2_deaths
    resid_deaths = w630_deaths - o1_deaths - o2_deaths
    resid_comm = w630_comm - o1_comm - o2_comm
    s_630 = resid_comm / resid_deaths
    E["s_630_resid"] = s_630
    E["resid_deaths"] = resid_deaths
    P(f"    DON630 window (2026-10-28..11-17): ledger {w630_deaths:.0f} deaths, share "
      f"{s630_claimed:.5f} -> community {w630_comm:.1f}; remove 10-28..11-03 "
      f"({o1_deaths:.0f} x {s625_claimed:.5f} = {o1_comm:.1f}) and 11-16..11-17 "
      f"({o2_deaths:.0f} x {s_w47:.5f} = {o2_comm:.1f})")
    P(f"      residual 2026-11-04..11-15: {resid_deaths:.0f} deaths, community "
      f"{resid_comm:.1f} -> derived share {s_630:.5f}   [unchanged from last run]")
    assert abs(resid_deaths - w["don630"]) < 0.5, "residual window != don630 weight"

    E["s_afro15"] = AFRO15_COMMUNITY[0] / AFRO15_COMMUNITY[1]
    E["s_don619"] = DON619_COMMUNITY[0] / DON619_COMMUNITY[1]
    E["s_don622"] = DON622_COMMUNITY[0] / DON622_COMMUNITY[1]
    E["s_625"] = DON625_COMMUNITY[0] / DON625_COMMUNITY[1]
    E["s_w47"] = s_w47
    E["s_w48"] = AFRO29_W48_COMMUNITY[0] / AFRO29_W48_COMMUNITY[1]
    E["s_w49"] = AFRO30_W49_COMMUNITY[0] / AFRO30_W49_COMMUNITY[1]
    E["s_w50"] = AFRO31_W50_COMMUNITY[0] / AFRO31_W50_COMMUNITY[1]
    P(f"    NEW measured share, AFRO31 week 50: {AFRO31_W50_COMMUNITY[0]}/"
      f"{AFRO31_W50_COMMUNITY[1]} = {E['s_w50']:.5f}   (64.2% in week 49 -- the lowest "
      f"since week 46)")

    measured = (w["afro15"] + w["don619"] + w["don622"] + w["don625"]
                + w["afro29w47"] + w["afro29w48"] + w["afro30w49"] + w["afro31w50"])
    E["s_measured_frac"] = measured / aD
    E["s_derived_frac"] = w["don630"] / aD
    E["s_interp_frac"] = w["gap"] / aD
    E["s_extrapolated_frac"] = w["pre"] / aD
    E["s_carried_frac"] = w["tail"] / aD
    E["s_unmeasured_frac"] = (w["gap"] + w["tail"]) / aD
    E["tail_days"] = (anchor_txt - AFRO31_ASOF).days
    E["don_staleness_days"] = (anchor_txt - AFRO31_ASOF).days
    P(f"    coverage: MEASURED {100 * E['s_measured_frac']:.1f}% "
      f"(last run {100 * PRIOR_RUN['s_measured_frac']:.1f}%), derived "
      f"{100 * E['s_derived_frac']:.1f}%, interpolated {100 * E['s_interp_frac']:.1f}%, "
      f"extrapolated {100 * E['s_extrapolated_frac']:.1f}%, carried "
      f"{100 * E['s_carried_frac']:.1f}%")
    P(f"    'unmeasured' (gap + tail) {100 * E['s_unmeasured_frac']:.1f}% "
      f"(last run {100 * PRIOR_RUN['s_unmeasured_frac']:.1f}%); newest measured share "
      f"{E['don_staleness_days']} d stale; carried tail {w['tail']:.0f} deaths over "
      f"{E['tail_days']} d (last run {PRIOR_RUN['tail_deaths']} / "
      f"{PRIOR_RUN['tail_days']} d)")

    # The carried-forward rule, SCORED A FOURTH TIME -- and it erred HIGH this time.
    carried = E["s_w49"]                 # last run carried week 49's share over 12-07..12-18
    measured_now = E["s_w50"]            # week 50 is now measured
    E["carry_rule_4_carried"] = carried
    E["carry_rule_4_measured"] = measured_now
    E["carry_rule_4_deaths"] = w["afro31w50"]
    E["carry_rule_4_error"] = measured_now - carried
    errs = list(PRIOR_RUN["carry_rule_errors"]) + [measured_now - carried]
    E["carry_rule_errors"] = errs
    E["carry_rule_mean_error"] = float(np.mean(errs))
    E["carry_rule_sd_error"] = float(np.std(errs, ddof=1))
    P(f"    *** THE CARRIED-FORWARD RULE, SCORED A FOURTH TIME: last run carried "
      f"{carried:.5f} over 2026-12-07..12-18; the measured value over the first "
      f"{w['afro31w50']:.0f} deaths of that ground is {measured_now:.5f} -> error "
      f"{measured_now - carried:+.5f}.  FOUR scorings: "
      f"{', '.join(f'{e:+.5f}' for e in errs)}; mean {E['carry_rule_mean_error']:+.5f}, "
      f"sd {E['carry_rule_sd_error']:.5f}.  The FIRST error with the opposite sign: the "
      f"rule is NOISY, not systematically LOW as last run concluded from three. ***")

    # ------------------------------------------- (6) EXTERNAL ROW-LEVEL CORROBORATION
    P("\n(6) EXTERNAL ROW-LEVEL CORROBORATION (no external count enters any total)")

    def row_match(asof, claims, label):
        j = ix.get(asof)
        if j is None:
            return None
        got = {"C": float(C[j]), "D": float(D[j]), "R": float(R[j]), "I": float(I[j])}
        ok = {k: abs(got[k] - v) < 0.5 for k, v in claims.items()}
        P(f"    {label:28s} @ {asof}: claims "
          f"{'/'.join(str(claims[k]) for k in claims)}  ledger "
          f"{'/'.join(f'{got[k]:.0f}' for k in claims)}  -> "
          f"{'ALL MATCH' if all(ok.values()) else ok}")
        return all(ok.values())

    E["afro31_agree"] = row_match(AFRO31_ASOF, AFRO31_ROW_CLAIMS, "AFRO SitRep 31 (NEW)")
    E["don636_agree"] = row_match(DON636_ROW_ASOF, DON636_ROW_CLAIMS, "WHO DON636")
    E["ecdc_agree"] = row_match(ECDC_ASOF, ECDC_CLAIMS, "ECDC 2026-12-23 (NEW)")
    E["x1_denominator_matches"] = abs(float(C[ix[X1_CUTOFF]]) - X1_CLAIMED_CONFIRMED) < 0.5
    E["x1_vintage_lag_days"] = (anchor_txt - X1_CUTOFF).days
    E["C_at_x1_cutoff"] = float(C[ix[X1_CUTOFF]])
    P(f"    X1 denominator @ {X1_CUTOFF}: claims {X1_CLAIMED_CONFIRMED}  ledger "
      f"{E['C_at_x1_cutoff']:.0f}  -> {E['x1_denominator_matches']}   "
      f"(TWELFTH vintage, built {X1_BUILT}; lag to the anchor "
      f"{E['x1_vintage_lag_days']} d)")

    wk = {}
    for k, v in AFRO31_WEEKLY_DEATHS.items():
        end = AFRO31_ASOF - dt.timedelta(days=7 * (50 - k))
        wk[k] = (v, dd_between(end - dt.timedelta(days=7), end))
    E["afro31_weekly_deaths_check"] = wk
    P("    AFRO31 weekly confirmed DEATHS against the ledger's own increments:")
    for k, (claimed, ledger) in wk.items():
        tag = "EXACT" if abs(claimed - ledger) < 0.5 else f"diff {claimed - ledger:+.0f}"
        if k == 50 and abs(claimed + AFRO31_RETRO_ADDED["deaths"] - ledger) < 0.5:
            tag += " -- EXACT once the report's own retrospective +1 is applied"
        P(f"      week {k}: AFRO {claimed:4.0f}  ledger {ledger:6.0f}  {tag}")
    wkc = {}
    for k, v in AFRO31_WEEKLY_CASES.items():
        end = AFRO31_ASOF - dt.timedelta(days=7 * (50 - k))
        wkc[k] = (v, float(C[ix[end]] - C[ix[end - dt.timedelta(days=7)]]))
    E["afro31_weekly_cases_check"] = wkc
    P("    AFRO31 weekly confirmed CASES against the ledger's own increments:")
    for k, (claimed, ledger) in wkc.items():
        tag = "EXACT" if abs(claimed - ledger) < 0.5 else f"diff {claimed - ledger:+.0f}"
        if k == 50 and abs(claimed + AFRO31_RETRO_ADDED["cases"] - ledger) < 0.5:
            tag += " -- EXACT once the report's own retrospective +1 is applied"
        P(f"      week {k}: AFRO {claimed:4.0f}  ledger {ledger:6.0f}  {tag}")
    # 21-day totals.
    d21_now = float(C[ia - 7] - C[ix[dt.date(2026, 11, 22)]])
    E["afro31_21d_case_check"] = (AFRO31_21D_CUM_BASIS["cases_now"],
                                  float(C[ix[AFRO31_ASOF]]
                                        - C[ix[dt.date(2026, 11, 22)]]))
    E["afro31_21d_death_check"] = (AFRO31_21D_NOW["deaths"],
                                   float(D[ix[AFRO31_ASOF]]
                                         - D[ix[dt.date(2026, 11, 22)]]))
    P(f"    AFRO31 21-day totals (weeks 48-50): cases claimed "
      f"{AFRO31_21D_CUM_BASIS['cases_now']} (cumulative basis) vs ledger "
      f"{E['afro31_21d_case_check'][1]:.0f}; deaths claimed "
      f"{AFRO31_21D_NOW['deaths']} vs ledger {E['afro31_21d_death_check'][1]:.0f}")
    n_matched = sum(bool(x) for x in (E["afro31_agree"], E["don636_agree"],
                                      E["ecdc_agree"], E["x1_denominator_matches"]))
    E["n_external_rows_matched"] = n_matched
    P(f"    -> {n_matched} independent external sources match the ledger exactly, on "
      f"FOUR different rows (2026-12-13, 2026-12-15, 2026-12-18, 2026-12-21)")

    prov_c = sum(ECDC_PROV_CASES.values())
    prov_d = sum(ECDC_PROV_DEATHS.values())
    E["prov_split_consistent"] = (abs(prov_c - ECDC_CLAIMS["C"]) < 0.5
                                  and abs(prov_d - ECDC_CLAIMS["D"]) < 0.5)
    P(f"    ECDC's eight-province split sums to {prov_c}/{prov_d} against its own "
      f"{ECDC_CLAIMS['C']}/{ECDC_CLAIMS['D']}: {E['prov_split_consistent']}")

    # The DHIS2 onset line list against the report-date ledger (a WITHIN-system gap).
    onset_vs_report = {}
    for k, v in AFRO31_ONSET_WEEKLY.items():
        end = AFRO31_ASOF - dt.timedelta(days=7 * (50 - k))
        rep = float(C[ix[end]] - C[ix[end - dt.timedelta(days=7)]])
        onset_vs_report[k] = (v, rep, v / rep)
    E["onset_vs_report"] = onset_vs_report
    P("    DHIS2 line list BY ONSET vs the ledger's report-date increments:")
    for k, (o, r_, ratio) in onset_vs_report.items():
        P(f"      week {k}: onset {o:4.0f}  report-date {r_:4.0f}  ratio {ratio:.3f}")
    P("      -> the two OFFICIAL streams differ by ~16-19% in weeks that are no longer "
      "incomplete; a within-system completeness gap, not a measure of truth, but a "
      "reason NOT to narrow the case interval")

    # ------------------------------------------------------ (7) COMPOSITION SHIFT
    P("\n(7) THE COMPOSITION SHIFT (ECDC 2026-12-15 -> 2026-12-21)")
    nk_c = ECDC_PROV_CASES["Nord-Kivu"] - ECDC_PREV_PROV_CASES["Nord-Kivu"]
    it_c = ECDC_PROV_CASES["Ituri"] - ECDC_PREV_PROV_CASES["Ituri"]
    nk_d = ECDC_PROV_DEATHS["Nord-Kivu"] - ECDC_PREV_PROV_DEATHS["Nord-Kivu"]
    it_d = ECDC_PROV_DEATHS["Ituri"] - ECDC_PREV_PROV_DEATHS["Ituri"]
    tot_c = ECDC_CLAIMS["C"] - sum(ECDC_PREV_PROV_CASES.values())
    tot_d = ECDC_CLAIMS["D"] - sum(ECDC_PREV_PROV_DEATHS.values())
    E["nk_week_case_share"] = nk_c / tot_c
    E["nk_week_death_share"] = nk_d / tot_d
    E["ituri_case_share"] = ECDC_PROV_CASES["Ituri"] / ECDC_CLAIMS["C"]
    E["nk_case_share"] = ECDC_PROV_CASES["Nord-Kivu"] / ECDC_CLAIMS["C"]
    P(f"    new cases 12-15 -> 12-21: Nord-Kivu {nk_c}, Ituri {it_c}, national {tot_c} "
      f"-> Nord-Kivu {100 * E['nk_week_case_share']:.1f}%  (61.0% last run)")
    P(f"    new deaths: Nord-Kivu {nk_d}, Ituri {it_d}, national {tot_d} "
      f"-> Nord-Kivu {100 * E['nk_week_death_share']:.1f}%  (59.2% last run)")
    P(f"    cumulative shares: Ituri {100 * E['ituri_case_share']:.2f}% "
      f"(64.57% last run), Nord-Kivu {100 * E['nk_case_share']:.2f}%")
    P(f"    AFRO31: Nord-Kivu led cases for a FOURTH week "
      f"({AFRO31_W50_PROV_CASES['Nord-Kivu']} vs {AFRO31_W50_PROV_CASES['Ituri']}) and "
      f"took {100 * AFRO31_NK_3WK_DEATH_SHARE:.1f}% of three weeks' deaths (48.7% in "
      f"weeks 45-47); its contact follow-up IMPROVED to "
      f"{100 * AFRO31_CONTACTS_SEEN_PROV_W50['Nord-Kivu']:.1f}% (74.7%) and its safe "
      f"burial to {100 * AFRO31_SDB_BY_PROV_W50['Nord-Kivu']:.1f}% (78.3%), but on a "
      f"contact workload now "
      f"{AFRO31_CONTACT_WORKLOAD_1312['Nord-Kivu'] / AFRO31_CONTACT_WORKLOAD_1312['Ituri']:.1f}x "
      f"Ituri's (2.0x last run)")

    # --------------------------------------------- (8) CONTACT FOLLOW-UP (leg A input)
    P("\n(8) CONTACT FOLLOW-UP -- fifteen ECDC readings, plus AFRO31 and DON636")
    fu = [(k, v) for k, v in ECDC_CONTACT_FU]
    E["contact_fu"] = fu
    dip = dict(fu)[ECDC_FU_DIP_DATE]
    others = np.array([v for k, v in fu if k != ECDC_FU_DIP_DATE])
    E["dip_z"] = float((dip - others.mean()) / others.std(ddof=1))
    post = [v for k, v in fu if k > ECDC_FU_DIP_DATE]
    E["contact_fu_post_dip"] = post
    E["contact_fu_now"] = float(np.mean(post))
    E["contact_fu_prev"] = dict(fu)[ECDC_FU_BASELINE_DATE]
    E["contact_fu_ratio"] = E["contact_fu_now"] / E["contact_fu_prev"]
    E["contact_fu_newest"] = fu[-1][1]
    E["contact_fu_last3"] = float(np.mean(post[-3:]))
    P(f"    ECDC series: {', '.join(f'{100 * v:.1f}' for _, v in fu)}")
    P(f"    the {ECDC_FU_DIP_DATE} reading sits {E['dip_z']:+.2f} sd from the mean of "
      f"the other {len(others)} -> still the verified outlier")
    P(f"    post-dip readings ({len(post)}): "
      f"{', '.join(f'{100 * v:.1f}' for v in post)}  -> robust level "
      f"{100 * E['contact_fu_now']:.2f}%  (last run {100 * PRIOR_RUN['contact_fu_now']:.2f}%)")
    P(f"    NEWEST reading {100 * E['contact_fu_newest']:.1f}% RECOVERS from last run's "
      f"74.4%; AFRO31's WEEKLY average rose "
      f"{100 * AFRO31_CONTACTS_SEEN_WEEKLY[49]:.1f}% -> "
      f"{100 * AFRO31_CONTACTS_SEEN_WEEKLY[50]:.1f}% and its 13-December daily reading "
      f"is {AFRO31_CONTACTS_SEEN_1312[0]}/{AFRO31_CONTACTS_SEEN_1312[1]} = "
      f"{100 * AFRO31_CONTACTS_SEEN_1312[0] / AFRO31_CONTACTS_SEEN_1312[1]:.1f}%")
    E["afro31_contacts_seen_1312"] = (AFRO31_CONTACTS_SEEN_1312[0]
                                      / AFRO31_CONTACTS_SEEN_1312[1])
    P(f"    *** and the improvement is NOT a denominator cut this time: the pool under "
      f"follow-up is {AFRO31_CONTACTS_UNDER_FU} on 13 December against 31 078 on 6 "
      f"December, and Nord-Kivu's own workload ROSE from 18 728 to "
      f"{AFRO31_CONTACT_WORKLOAD_1312['Nord-Kivu']} while its performance rose "
      f"74.7% -> {100 * AFRO31_CONTACTS_SEEN_PROV_W50['Nord-Kivu']:.1f}% ***")
    P(f"    all provinces remain below the >=95% operational target; Haut-Uele FELL "
      f"79.0% -> {100 * AFRO31_CONTACTS_SEEN_PROV_W50['Haut-Uele']:.1f}%")

    # ----------------------------------------- (9) THE DEATH-SIDE PIPELINE (q input)
    P("\n(9) THE DEATH-SIDE PIPELINE -- q's evidence, RETRACTED AND RESTATED UPWARD")
    sdb49_pub = AFRO30_SDB_W49_AS_PUBLISHED[0] / AFRO30_SDB_W49_AS_PUBLISHED[1]
    sdb49_res = AFRO31_SDB_W49_RESTATED[0] / AFRO31_SDB_W49_RESTATED[1]
    sdb50 = AFRO31_SDB_W50[0] / AFRO31_SDB_W50[1]
    pooled = ((AFRO31_SDB_W49_RESTATED[0] + AFRO31_SDB_W50[0])
              / (AFRO31_SDB_W49_RESTATED[1] + AFRO31_SDB_W50[1]))
    E["sdb"] = {"w48_restated": AFRO30_SDB_W48_RESTATED[0] / AFRO30_SDB_W48_RESTATED[1],
                "w49_pub": sdb49_pub, "w49_restated": sdb49_res, "w50": sdb50,
                "pooled_49_50": pooled}
    P(f"    SDB completion: week 48 {100 * E['sdb']['w48_restated']:.1f}%; week 49 "
      f"{100 * sdb49_pub:.1f}% AS AFRO30 PUBLISHED IT, RESTATED by AFRO31 to "
      f"{100 * sdb49_res:.1f}% ({AFRO31_SDB_W49_RESTATED[0]}/"
      f"{AFRO31_SDB_W49_RESTATED[1]}); week 50 {100 * sdb50:.1f}% "
      f"({AFRO31_SDB_W50[0]}/{AFRO31_SDB_W50[1]})")
    P(f"    AFRO31, verbatim: 'the national database was revised after the previous "
      f"report, which gave 84.5% for week 49'")
    P(f"    *** LAST RUN CUT q FROM 0.790 TO 0.775 ON THAT 84.5%.  The source has "
      f"retracted it.  Two-week pooled completion is now {100 * pooled:.1f}%. ***")
    P(f"    by province, week 50: Ituri {100 * AFRO31_SDB_BY_PROV_W50['Ituri']:.1f}%, "
      f"Nord-Kivu {100 * AFRO31_SDB_BY_PROV_W50['Nord-Kivu']:.1f}% (78.3% in week 49), "
      f"Haut-Uele 19/19, Bas-Uele 10/11, Tshopo "
      f"{100 * AFRO31_SDB_BY_PROV_W50['Tshopo']:.1f}% (15 refusals); refusals NATIONALLY "
      f"rose {AFRO31_SDB_REFUSALS[49]} -> {AFRO31_SDB_REFUSALS[50]}")
    swab_ituri_now = AFRO31_ITURI_BODIES_SWABBED[0] / AFRO31_ITURI_BODIES_SWABBED[1]
    swab_ituri_prev = 1 - AFRO30_ITURI_SWAB_FAILURES_0612[0] / AFRO30_ITURI_SWAB_FAILURES_0612[1]
    alert_sdb_ituri = AFRO31_ITURI_DEATH_ALERTS_SDB[0] / AFRO31_ITURI_DEATH_ALERTS_SDB[1]
    E["swab_success_ituri"] = (swab_ituri_prev, swab_ituri_now)
    E["ituri_alert_to_sdb"] = alert_sdb_ituri
    E["ituri_endtoend"] = alert_sdb_ituri * swab_ituri_now
    P(f"    the two measurable steps INSIDE q, Ituri, 13 December: death alert -> SDB "
      f"{AFRO31_ITURI_DEATH_ALERTS_SDB[0]}/{AFRO31_ITURI_DEATH_ALERTS_SDB[1]} = "
      f"{100 * alert_sdb_ituri:.0f}% (70% on 6 December) and bodies swabbed "
      f"{AFRO31_ITURI_BODIES_SWABBED[0]}/{AFRO31_ITURI_BODIES_SWABBED[1]} = "
      f"{100 * swab_ituri_now:.0f}% ({100 * swab_ituri_prev:.0f}% on 6 December)")
    P(f"      -> an END-TO-END single-day product of {100 * E['ituri_endtoend']:.1f}% in "
      f"the province that measures both steps; against 0.70 x 0.75 = 52.5% a week "
      f"earlier.  The applied q is set between these and the SDB headline.")
    P(f"    the adverse tail is REAL but small-province: Tshopo "
      f"{AFRO31_TSHOPO_BODIES_SWABBED[0]}/{AFRO31_TSHOPO_BODIES_SWABBED[1]} bodies "
      f"swabbed (family refusals); Bas-Uele {AFRO31_BASUELE_DEATH_ALERTS[0]} of "
      f"{AFRO31_BASUELE_DEATH_ALERTS[1]} death alerts led to an SDB; Nord-Kivu performed "
      f"{AFRO31_NK_BURIAL_BACKLOG_1312[0]} burials against "
      f"{AFRO31_NK_BURIAL_BACKLOG_1312[1]} new and {AFRO31_NK_BURIAL_BACKLOG_1312[2]} "
      f"carried-over alerts with {AFRO31_NK_BURIAL_BACKLOG_1312[3]} postponed")
    P(f"    the national pillar's named challenges now include 'the low reporting of "
      f"community deaths and the low proportion of bodies swabbed' -- the FIRST explicit "
      f"statement that community DEATHS are under-notified, which is a known/true item, "
      f"not a q item")
    E["pm_swabs_per_confirmed_death"] = AFRO31_POSTMORTEM_SWABS_W50[1] / w["afro31w50"]
    E["sdb_requests_per_confirmed_death"] = AFRO31_SDB_W50[1] / w["afro31w50"]
    P(f"    volumes: {AFRO31_POSTMORTEM_SWABS_W50[1]} post-mortem swabs tested "
      f"({E['pm_swabs_per_confirmed_death']:.2f} per confirmed death, 2.88 last run) and "
      f"{AFRO31_SDB_W50[1]} burial requests "
      f"({E['sdb_requests_per_confirmed_death']:.2f} per confirmed death, 3.99 last run) "
      f"-- BOTH ratios ROSE")
    E["postmortem_positivity"] = AFRO31_POSTMORTEM_SWABS_W50[0] / AFRO31_POSTMORTEM_SWABS_W50[1]
    E["live_positivity"] = AFRO31_LIVE_POSITIVITY_W50[0] / AFRO31_LIVE_POSITIVITY_W50[1]
    P(f"    test positivity: post-mortem swabs {100 * E['postmortem_positivity']:.1f}% "
      f"(24.0% last run, FALLING on a LARGER swab count -- a wider net) against live "
      f"patients {100 * E['live_positivity']:.1f}% (13.8% last run, still FALLING)")

    # ------------------------------- (10) THE CASE-DETECTION SHARE AND THE M7 TEST
    P("\n(10) THE M7 TEST AND THE CASE-DETECTION DISCRIMINATOR")
    E["community_death_per_case"] = AFRO31_COMMUNITY_DEATH_PER_CASE
    P(f"    community deaths as a share of all confirmed CASES: week 47 "
      f"{100 * AFRO31_COMMUNITY_DEATH_PER_CASE[47]:.0f}%, week 48 "
      f"{100 * AFRO31_COMMUNITY_DEATH_PER_CASE[48]:.0f}%, week 49 "
      f"{100 * AFRO31_COMMUNITY_DEATH_PER_CASE[49]:.0f}%, week 50 "
      f"{100 * AFRO31_COMMUNITY_DEATH_PER_CASE[50]:.1f}%")
    wk50_cases = float(C[ix[AFRO31_ASOF]] - C[ix[AFRO31_W50_START_PREV]])
    E["w50_community_per_case_ledger"] = AFRO31_W50_COMMUNITY[0] / wk50_cases
    P(f"    ledger cross-check: {AFRO31_W50_COMMUNITY[0]} community deaths over "
      f"{wk50_cases:.0f} week-50 confirmed cases = "
      f"{100 * E['w50_community_per_case_ledger']:.1f}%")
    P(f"    *** LAST RUN widened the case shock and moved weight off D1 because this "
      f"share jumped to 41% and WHO called it 'a deterioration of case detection'.  It "
      f"has REVERTED to ~34%, inside the 33-35% band of weeks 47-48.  One week, not a "
      f"level shift. ***")

    m7 = {}
    j2 = ix[anchor_txt - dt.timedelta(days=14)]
    j2p = ix[anchor_txt - dt.timedelta(days=21)]
    j1 = ix[anchor_txt - dt.timedelta(days=7)]
    for lbl, ser in (("confirmed cases/day", C), ("confirmed deaths/day", D),
                     ("recoveries/day", R)):
        a_ = float((ser[j2] - ser[j2p]) / 7)
        b_ = float((ser[ia] - ser[j1]) / 7)
        m7[lbl] = (a_, b_, b_ / a_ - 1)
    m7["isolation census"] = (float(I[j2]), float(I[ia]), float(I[ia] / I[j2] - 1))
    E["m7"] = m7
    P("    M7 multi-stream test (two weeks before the anchor -> at the anchor):")
    for k, (a_, b_, ch) in m7.items():
        P(f"      {k:22s} {a_:8.1f} -> {b_:8.1f}   {100 * ch:+6.1f}%")
    E["m7_streams_aligned"] = (m7["confirmed cases/day"][2] * m7["confirmed deaths/day"][2]
                               > 0)
    P(f"    -> the two incidence streams move in the same direction: "
      f"{E['m7_streams_aligned']}")

    iso = [float(I[ix[anchor_txt - dt.timedelta(days=k)]]) for k in range(16, -1, -1)]
    E["iso_recent"] = iso
    E["funnel_anchor"] = float(I[ia] / E["case_rate7"])
    P(f"    isolation census, last 17 days to the anchor: {[int(v) for v in iso]}")
    P(f"    funnel ratio (census / 7-day confirmation rate) = "
      f"{E['funnel_anchor']:.2f} d  (last run {PRIOR_RUN['funnel']:.2f} d)")
    P(f"    NOTE: AFRO31 reports 1102 in isolation on 13 December against 970 on 6 "
      f"December -- the ledger's own 12-13 value, so the census ROSE through week 50 "
      f"and then fell back through week 51")

    E["outcome_resolved"] = float((aD + R[ia]) / aC)
    E["deaths_per_resolved"] = float(aD / (aD + R[ia]))
    P(f"    outcome-resolved share (D+R)/C = {E['outcome_resolved']:.5f}; "
      f"D/(D+R) = {E['deaths_per_resolved']:.5f}  (AFRO31 states 64%)")

    # ----------------------------------------------------- (11) SECURITY AND ACCESS
    P("\n(11) SECURITY, ACCESS AND THE ALERT CASCADE")
    E["security_contacts_lost_frac"] = CONTACTS_LOST_SECURITY / CONTACT_POOL_AT_THAT_TIME
    P(f"    the security term's measured ratio (X12 / X7): {CONTACTS_LOST_SECURITY} "
      f"contacts lost / {CONTACT_POOL_AT_THAT_TIME} under follow-up = "
      f"{E['security_contacts_lost_frac']:.5f}  [HELD -- a measured event ratio]")
    P(f"    AFRO31: activities at the Beni health zone office -- the focus of the "
      f"outbreak -- were SUSPENDED on 12 December over unpaid allowances; security "
      f"threats on the Butembo axis persist; insecurity blocked response activities "
      f"around cases in Teturi (Mambasa); providers at the Masereka treatment centre "
      f"were on strike; allowance arrears reach three months (points of control) and "
      f"more than four months (community engagement workers in Nord-Kivu); "
      f"{AFRO31_TSHOPO_NOT_ISOLATED} suspected cases were not isolated in Tshopo over "
      f"three days")
    P(f"    AFRO31, verbatim and directly on ascertainment: 'Some of these reported "
      f"decreases need to be considered within the context of insecurity incidents, "
      f"which may decrease surveillance reporting.'")
    P(f"    active-transmission health zones {AFRO31_ACTIVE_ZONES[0]} of "
      f"{AFRO31_ACTIVE_ZONES[1]} (43 of 69 last run); "
      f"{AFRO31_HZ_SILENT_42D} zones >42 days silent")
    E["alerts"] = {"w49": AFRO31_ALERTS_W49, "w50": AFRO31_ALERTS_W50,
                   "validated_w50": AFRO31_ALERTS_VALIDATED_W50,
                   "investigated_w50": AFRO31_INVESTIGATED_W50,
                   "isolated_24h_w50": AFRO31_ISOLATED_24H_W50[0] / AFRO31_ISOLATED_24H_W50[1],
                   "isolated_24h_w49": AFRO31_ISOLATED_24H_W49_RESTATED[0]
                   / AFRO31_ISOLATED_24H_W49_RESTATED[1]}
    E["isolated_24h_w50"] = E["alerts"]["isolated_24h_w50"]
    E["isolated_24h_w49"] = E["alerts"]["isolated_24h_w49"]
    P(f"    alerts: {AFRO31_ALERTS_W50} in week 50 (-4.5% on {AFRO31_ALERTS_W49}), ALL "
      f"verified; {AFRO31_ALERTS_VALIDATED_W50} (10.5%, from 9.7%) validated as "
      f"suspected cases, {AFRO31_INVESTIGATED_W50} investigated")
    P(f"    *** the cascade's NAMED WEAK POINT IMPROVED: "
      f"{AFRO31_ISOLATED_24H_W50[0]}/{AFRO31_ISOLATED_24H_W50[1]} = "
      f"{100 * E['isolated_24h_w50']:.1f}% isolated and transferred within 24 h, "
      f"against a RESTATED {100 * E['isolated_24h_w49']:.1f}% "
      f"({AFRO31_ISOLATED_24H_W49_RESTATED[0]}/{AFRO31_ISOLATED_24H_W49_RESTATED[1]}) in "
      f"week 49 -- but four in ten investigated suspects are still not isolated in 24 h ***")
    P(f"    the left-hand funnel remains DARK: S1's {100 * S1_ALERTS_TESTED:.0f}% of "
      f"validated alerts laboratory-tested is still the ONLY reading of the live-patient "
      f"testing step, now {(anchor_txt - dt.date(2026, 8, 21)).days} days old")
    P(f"    testing sites {AFRO31_TESTING_SITES[0]} ({AFRO31_TESTING_SITES[1]} reporting "
      f"daily), from 32 last run and two at the onset of the outbreak")

    # ------------------------------------------------------------ (12) D6 (X1) INPUTS
    P("\n(12) D6 -- THE EXTERNAL MODEL'S RATIO (only the RATIO is used)")
    m_med = 0.5 * (X1_INF_30[0] + X1_INF_30[1]) / X1_CLAIMED_CONFIRMED
    m_lo = X1_INF_90[0] / X1_CLAIMED_CONFIRMED
    m_hi = X1_INF_90[1] / X1_CLAIMED_CONFIRMED
    logsd = float(np.log(m_hi / m_lo) / (2 * 1.645))
    E["x1_mult_med"], E["x1_mult_lo"], E["x1_mult_hi"] = m_med, m_lo, m_hi
    E["x1_implied_logsd"] = logsd
    E["x1_cutoff"] = X1_CUTOFF
    E["x1_built"] = X1_BUILT
    P(f"    M_median = ({X1_INF_30[0]} + {X1_INF_30[1]})/2 / {X1_CLAIMED_CONFIRMED} = "
      f"{m_med:.4f}x   [eleventh vintage {PRIOR_RUN['x1_mult_med']:.4f}x]")
    P(f"    M_90 = [{m_lo:.4f}x, {m_hi:.4f}x]; X1's own tail-implied log-sd = "
      f"{logsd:.4f}  [eleventh vintage {PRIOR_RUN['x1_implied_logsd']:.4f}]")
    P(f"    X1's own CONTROLS this vintage: p_drc_national 30% "
      f"{X1_P_DRC_30}, death_ascertainment 30% {X1_DEATH_ASC_30}, death_confirmation "
      f"30% {X1_DEATH_CONF_30}, delay-corrected confirmed-case CFR "
      f"{X1_DELAY_CORR_CFR[1]:.3f} (90% {X1_DELAY_CORR_CFR[0]:.3f}-"
      f"{X1_DELAY_CORR_CFR[2]:.3f})")
    E["in_transit"] = {k: float(k * E["case_rate7"] / aC) for k in (7, 10, 14)}
    for k in (7, 10, 14):
        P(f"    in-transit {k:2d} d at the anchor confirmation rate: "
          f"{100 * E['in_transit'][k]:.2f}% of the confirmed total")
    P(f"    AFRO31's own measured onset->report delay is median "
      f"{AFRO31_ONSET_REPORT_DELAY[0]} d (90th percentile "
      f"{AFRO31_ONSET_REPORT_DELAY[1]} d), which brackets the transit adjustment")

    P("\n" + "=" * 86)
    return E


if __name__ == "__main__":
    build(verbose=True)
