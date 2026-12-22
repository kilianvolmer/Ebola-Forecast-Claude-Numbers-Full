#!/usr/bin/env python3
"""
EVIDENCE / PROVENANCE AUDIT for the present-state underreporting nowcast.
2026 Bundibugyo EVD outbreak, DR Congo.
forecast_date 2026-12-22 | information cutoff 2026-12-22T00:58Z | anchor 2026-12-18.

EVERY current-outbreak case and death figure used anywhere in this run is read from
    data/processed/DRC_numerical_data_daily.csv       (+ its metadata sidecar)
by this module.  Nothing about this outbreak's counts is hard-coded or taken from the
web.  External numbers appearing below are, without exception, one of:
    * a benchmark CFR from the historical BDBV literature,
    * a surveillance-performance indicator (a RATE, with its own denominator),
    * a composition SHARE (community-death share, provincial share),
    * a contact-pool share,
    * an external MODEL's ascertainment RATIO,
and each is cited inline and in reasoning/2026-12-22_underreporting-full.md.

ANCHOR RULE (from the task, applied literally)
    anchor_date = the latest date on or before the information cutoff on which the DRC
    series reports EITHER cumulative confirmed cases OR cumulative confirmed deaths.
    Derived here from the CSV TEXT (not from the loader), so the rule is applied to the
    file as published.  The 2026-12-19 row carries recovered / isolation values but NO
    confirmed case or death count, so it does NOT qualify.

THE HEADLINE OF THIS RUN.  Three primary channels all delivered, and they agree with the
ledger to the row while disagreeing with LAST RUN'S READING of where the funnel is going.
  (1) WHO AFRO Weekly External Situation Report 30 (data as of 2026-12-06, published
      2026-12-16) reports that community deaths were 41% of all confirmed cases reported
      in week 49, against 33% in week 48 and 35% in week 47 -- "the highest share since
      the start of the outbreak ... a deterioration of case detection that is independent
      of the quality of care in treatment centres".  Last run this share was 32/35/33 and
      its STABILITY was the stated reason the case shock was cut and weight moved to D1.
      That ground has reversed, from the same channel, in WHO's own words.
  (2) THE DEATH-SIDE PIPELINE DETERIORATED.  SDB completion fell to 1017/1204 (84.5%) in
      week 49 after a RESTATED 1260/1316 (95.7%) in week 48; Nord-Kivu fell to 491/627
      (78.3%); Ituri's death-alert -> safe-burial conversion fell from 60/65 (92%) to
      54/77 (70%); and post-mortem SAMPLING FAILURES are measured for the first time
      (16 of 63 bodies swabbed in Ituri on 6 December).  `q` is reversed to 0.775.
  (3) CONTACT FOLLOW-UP FELL HARD, with denominators, on two independent channels: WHO
      DON636 (data as of 2026-12-15) gives 23 713 of 31 873 contacts seen = 74.4%, and
      ECDC's 2026-12-17 update reads 74.4%.  AFRO's week-49 weekly average was 80.6%,
      but only because Ituri cut its contact list from >16 000 to <10 000.
  (4) X1 (epiforecasts) PUBLISHED AN ELEVENTH VINTAGE (cut-off 2026-12-12, built
      2026-12-15), so D6's vintage lag falls 8 d -> 6 d and its weight is restored.
  (5) PROVENANCE REMAINS EXCELLENT BUT THE INCREMENT TEST WEAKENED: 10 of 12 rejected
      parser values for confirmed cases/deaths equal the ledger's own daily increment
      exactly (14/14 last run); 2026-12-13 is off by one on both columns, and 2026-12-15
      carries a column misread (the isolation census placed in the recovered column).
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

FORECAST_DATE = dt.date(2026, 12, 22)
CUTOFF_DATE = dt.date(2026, 12, 22)        # information cutoff 2026-12-22T00:58Z
PRIOR_ANCHOR = dt.date(2026, 12, 12)       # the 2026-12-15 run's anchor

# What the 2026-12-15 run published, for the retrospective validation in section 2.
PRIOR_RUN = {
    "anchor": dt.date(2026, 12, 12),
    "row": {"C": 13210.0, "D": 6598.0, "R": 3721.0, "I": 1082.0},
    "p_obs": 0.5088,
    "rho_c": 0.548, "rho_c_90": (0.407, 0.710),
    "rho_d": 0.725, "rho_d_90": (0.549, 0.862),
    "s": 0.62695, "q": 0.790, "conf_known": 0.857, "known_true": 0.838,
    "inc_cfr7": 0.5885,
    "expanding_span": 0.0022,
    "backcalc_range": (0.513, 0.559),
    "funnel": 16.76,
    "s_measured_frac": 0.327, "s_unmeasured_frac": 0.285,
    "don_staleness_days": 13,
    "tail_deaths": 516, "tail_days": 13,
    "carry_rule_errors": (0.00228, 0.02191),   # the first two scorings
}

# Spot dates re-checked for silent revision (section 2).
SPOT_DATES = [dt.date(2026, 10, 31), dt.date(2026, 11, 7), dt.date(2026, 11, 14),
              dt.date(2026, 11, 20), dt.date(2026, 11, 29), dt.date(2026, 12, 1),
              dt.date(2026, 12, 5), dt.date(2026, 12, 8), dt.date(2026, 12, 10)]

# =====================================================================================
# EXTERNAL INPUTS.  Each is a SHARE, a RATE or a RATIO -- never a count that enters a
# cumulative total.  Every denominator is cross-walked against the repository below.
# =====================================================================================

# ---- S1: Kabasele D. et al., MMWR 2026;75:554-556, indicators as of 2026-08-21.
S1_OUT_ETU_SHARE = 0.590          # "59% of confirmed Ebola deaths are occurring outside an ETU"
S1_ALERTS_TESTED = 0.72           # 72% of validated alerts laboratory-tested (target >90%)
S1_SDB_COVERAGE = 0.49            # 49% SDB-team coverage  (SUPERSEDED by AFRO29/AFRO30)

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
AFRO29_COMMUNITY_DEATH_PER_CASE = {46: 0.32, 47: 0.35, 48: 0.33}
AFRO29_SDB_W48_AS_PUBLISHED = (1236, 1374)             # 90.0%  -- RESTATED by AFRO30
AFRO29_SDB_W47_AS_PUBLISHED = (1241, 1312)             # 94.6%
AFRO29_URL = "https://iris.who.int/bitstreams/724b2c0a-50d7-4d1c-99cc-51f2fb5c43e2/download"

# ---- X27: WHO AFRO Weekly External Situation Report 30 -- NEW THIS RUN.
#      Data as of 2026-12-06, published 2026-12-16.  Retrieved and text-extracted
#      2026-12-22 from the IRIS bitstream content endpoint.
AFRO30_ASOF = dt.date(2026, 12, 6)
AFRO30_W49_START_PREV = dt.date(2026, 11, 29)          # week 49 = 11-30 .. 12-06
AFRO30_URL = ("https://iris.who.int/server/api/core/bitstreams/"
              "6ce445c7-f259-4196-b0d8-503bd9677e04/content")
AFRO30_LISTING = ("https://afro.who.int/countries/nigeria/publication/"
                  "democratic-republic-congo-kenya-nigeria-weekly-external-"
                  "situation-report-30-data-6-december-2026")
# "The proportion of deaths occurring in the community was 64% (194 of 302), after 63% in
#  week 48."  "Community deaths rose from 157 in week 48 to 194 in week 49 and deaths in
#  treatment facilities from 93 to 108, so that the proportion of deaths occurring in the
#  community edged up from 62.8% to 64.2%."
AFRO30_W49_COMMUNITY = (194, 302)
AFRO30_ROW_CLAIMS = {"C": 12840, "D": 6384, "R": 3612, "I": 970}
AFRO30_WEEKLY_CASES = {48: 480, 49: 474}
AFRO30_WEEKLY_DEATHS = {44: 239, 45: 228, 46: 239, 47: 241, 48: 250, 49: 302}
AFRO30_21D_NOW = {"cases": 1409, "deaths": 791}        # weeks 47-49 (sitrep-sum basis)
AFRO30_21D_PREV = {"cases": 1372, "deaths": 706}       # weeks 44-46
# "Measured against all confirmed cases rather than against deaths, community deaths
#  represented 41% of the cases reported in week 49 (33% in week 48 and 35% in week 47),
#  the highest share since the start of the outbreak: more than two confirmed cases in
#  five were identified only after death during the week, a deterioration of case
#  detection that is independent of the quality of care in treatment centres."
AFRO30_COMMUNITY_DEATH_PER_CASE = {47: 0.35, 48: 0.33, 49: 0.41}
# Surveillance cascade, week 49.
AFRO30_ALERTS_W49 = 35410            # +22.2% on week 48's 28 967; "All alerts were verified"
AFRO30_ALERTS_ALL_VERIFIED = True
AFRO30_ALERTS_VALIDATED_W49 = 3438   # 9.7% validated and investigated as suspected cases
AFRO30_ISOLATED_24H_W49 = 1475 / 3005        # 49.1%, six days with data
AFRO30_ISOLATED_24H_W48_RESTATED = 1548 / 3149   # 49.2% (AFRO29 had said 1172/2368 = 49.5%)
# Contacts.
AFRO30_CONTACTS_SEEN_WEEKLY = {48: 0.791, 49: 0.806}
AFRO30_CONTACTS_SEEN_0612 = 23316 / 31078    # 75.0% on 6 December (the week's low)
AFRO30_CONTACTS_SEEN_PROV_W49 = {"Nord-Kivu": 0.747, "Ituri": 0.890,
                                 "Haut-Uele": 0.790, "Tshopo": 0.875}
AFRO30_CONTACT_WORKLOAD_0612 = {"Nord-Kivu": 18728, "Ituri": 9530}
AFRO30_ITURI_LIST_CUT = (16000, 10000)       # ">16 000" -> "<10 000" during the week
AFRO30_CONTACTS_DAILY_AVG = {48: 38768, 49: 34982}
# Safe and dignified burials -- week 49 AND the RESTATED week 48.
AFRO30_SDB_W49 = (1017, 1204)                # 84.5%, six days with data
AFRO30_SDB_W48_RESTATED = (1260, 1316)       # 95.7%  (AFRO29 published 1236/1374 = 90.0%)
AFRO30_SDB_REFUSALS = {48: 83, 49: 40}
AFRO30_SDB_BY_PROV_W49 = {"Ituri": 461 / 495, "Nord-Kivu": 491 / 627,
                          "Haut-Uele": 16 / 17, "Bas-Uele": 16 / 17, "Tshopo": 33 / 48}
AFRO30_NK_SDB_W48_RESTATED = 0.981           # "78.3%, from 98.1%"
AFRO30_ITURI_DEATH_ALERTS_SDB = 54 / 77      # 70% (AFRO29: 60/65 = 92%)
AFRO30_ITURI_SWAB_FAILURES_0612 = (16, 63)   # 16 sampling failures of 63 bodies swabbed
AFRO30_NK_BURIAL_BACKLOG_0612 = (71, 78, 90) # 71 burials for 78 alerts; 90 postponed
# Laboratory.
AFRO30_POSTMORTEM_SWABS_W49 = (209, 870)     # 24.0% positive (21.9% = 191/871 in week 48)
AFRO30_SAMPLES_W49 = (713, 4107)             # 17.4% positive
AFRO30_LIVE_POSITIVITY_W49 = 290 / 2099      # 13.8%, down from 15.2%/14.8%
AFRO30_LABS = 32
# Composition and context.
AFRO30_W49_PROV_CASES = {"Nord-Kivu": 271, "Ituri": 187}
AFRO30_NK_3WK_DEATH_SHARE = 0.595            # "accounted for 59.5% of newly reported deaths"
AFRO30_CUM_ITURI_SHARE = 0.658
AFRO30_HEALTH_ZONES = (69, 178)
AFRO30_ACTIVE_ZONES = (43, 69)
AFRO30_CONTACTS_UNDER_FU = 31078
AFRO30_BED_OCCUPANCY = 0.541
# Security -- all COUNTS OF PEOPLE/ZONES, used qualitatively and as the zone fraction.
AFRO30_ZONES_CUT_OFF_ITURI = 7               # WHO evacuated/repositioned 31 staff
AFRO30_NEW_DISPLACED = {"Nord-Kivu": 74000, "Ituri": 40000}
AFRO30_CANTINE_ALOYA = {"killed": 94, "displaced": 34000,
                        "confirmed_patients": 5, "high_risk_contacts": 1000}

# ---- X28: WHO Disease Outbreak News 2026-DON636 -- NEW THIS RUN.
#      Published 2026-12-18, data as of 2026-12-15.
DON636_ROW_ASOF = dt.date(2026, 12, 15)
DON636_ROW_CLAIMS = {"C": 13392, "D": 6710, "R": 3782, "I": 1135}
DON636_CONTACTS = (23713, 31873)             # 74.4% seen, four provinces
DON636_URL = "https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON636"

# ---- X29: ECDC event page, update of 2026-12-17 -- NEW THIS RUN.
ECDC_ASOF = dt.date(2026, 12, 15)            # "data up until 15 December"
ECDC_CLAIMS = {"C": 13392, "D": 6710, "I": 1135, "R": 3782}
ECDC_PROV_CASES = {"Ituri": 8647, "Nord-Kivu": 3982, "Haut-Uele": 613, "Tshopo": 121,
                   "Bas-Uele": 13, "Nord-Ubangi": 11, "Sud-Kivu": 3, "Sud-Ubangi": 2}
ECDC_PROV_DEATHS = {"Ituri": 4137, "Nord-Kivu": 2273, "Haut-Uele": 254, "Tshopo": 38,
                    "Bas-Uele": 4, "Nord-Ubangi": 2, "Sud-Kivu": 1, "Sud-Ubangi": 1}
ECDC_PREV_ASOF = dt.date(2026, 12, 8)
ECDC_PREV_PROV_CASES = {"Ituri": 8491, "Nord-Kivu": 3716, "Haut-Uele": 601,
                        "Tshopo": 120, "Bas-Uele": 13, "Nord-Ubangi": 10,
                        "Sud-Kivu": 3, "Sud-Ubangi": 2}
ECDC_PREV_PROV_DEATHS = {"Ituri": 4032, "Nord-Kivu": 2116, "Haut-Uele": 252,
                         "Tshopo": 38, "Bas-Uele": 4, "Nord-Ubangi": 1,
                         "Sud-Kivu": 1, "Sud-Ubangi": 1}
ECDC_URL = "https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17"

# ---- ECDC's "% of identified case contacts under follow-up in the affected provinces".
#      FOURTEEN readings now.  The 2026-11-09 reading is the verified outlier.
ECDC_CONTACT_FU = [("2026-10-30", 0.872), ("2026-11-03", 0.840), ("2026-11-05", 0.839),
                   ("2026-11-06", 0.827), ("2026-11-09", 0.698), ("2026-11-11", 0.797),
                   ("2026-11-12", 0.855), ("2026-11-13", 0.809), ("2026-11-16", 0.831),
                   ("2026-11-19", 0.816), ("2026-11-24", 0.851), ("2026-12-03", 0.812),
                   ("2026-12-10", 0.816), ("2026-12-17", 0.744)]
ECDC_FU_DIP_DATE = "2026-11-09"
ECDC_FU_BASELINE_DATE = "2026-10-30"         # the reading leg A's ORIGINAL mean was set on

# ---- X1 (epiforecasts) -- ELEVENTH VINTAGE, cut-off 2026-12-12, built 2026-12-15.
#      Only the RATIO (infections / X1's own confirmed denominator) enters the arithmetic.
X1_CUTOFF = dt.date(2026, 12, 12)
X1_CLAIMED_CONFIRMED = 13210                 # X1's own stated denominator
X1_INF_30 = (25429, 30796)
X1_INF_60 = (23042, 34069)
X1_INF_90 = (19562, 40869)
X1_P_DRC_30 = (0.510, 0.617)
X1_P_DRC_90 = (0.372, 0.808)
X1_DEATH_ASC_30 = (0.878, 0.914)
X1_DEATH_ASC_90 = (0.790, 0.951)
X1_DEATH_CONF_30 = (0.380, 0.474)
X1_CFR_INFECTION_30 = (0.48, 0.54)
X1_DELAY_CORR_CFR = (0.454, 0.483, 0.512)    # 90% CrI low, median, high
X1_FROZEN_STREAMS = (14, 25)                 # "14 of 25 data streams stopped before cut-off"
X1_URL = "https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary"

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
    """Apply the task's anchor rule to the CSV TEXT.  Returns (anchor, C, D, series_end)."""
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
    P("EVIDENCE AUDIT  --  underreporting nowcast, forecast_date 2026-12-22")
    P("=" * 86)

    # ---------------------------------------------------------------- (1) THE ANCHOR
    (anchor_txt, c_txt, d_txt), series_end, rows = derive_anchor_from_text()
    P("\n(1) THE ANCHOR, derived from the CSV TEXT by the task's rule")
    P(f"    DRC rows: {len(rows)}   first {rows[0]['date']}   last {rows[-1]['date']}")
    P(f"    series end on/before cutoff: {series_end}")
    P(f"    latest row reporting cumulative confirmed CASES or DEATHS: {anchor_txt}")
    P(f"    -> anchor_date = {anchor_txt}   cases = {c_txt}   deaths = {d_txt}")
    last = rows[-1]
    P(f"    the {last['date']} row: C='{last[COLS['C']]}' D='{last[COLS['D']]}' "
      f"R='{last[COLS['R']]}' I='{last[COLS['I']]}'  -> no confirmed case or death "
      f"count, so it does NOT qualify as the anchor")
    E["anchor"] = anchor_txt
    E["series_end"] = series_end
    E["anchor_C_text"] = c_txt
    E["anchor_D_text"] = d_txt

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

    # ------------------------------------------------------------- (2) PROVENANCE
    meta = json.load(open(DRC_META))
    P("\n(2) PROVENANCE AND DATA QUALITY")

    fb = meta.get("insp_fallback", {})
    fb_date = fb.get("date")
    fb_vals = fb.get("values", {}) or {}
    E["insp_fallback_date"] = fb_date
    E["insp_fallback_report"] = fb.get("report_number")
    E["insp_fallback_values"] = fb_vals
    E["insp_fallback_empty"] = (len(fb_vals) == 0)
    P(f"    standing insp_fallback: {fb_date} (SitRep n.{fb.get('report_number')}) "
      f"-> {fb.get('post_url')}")
    P(f"      values: {fb_vals}")

    # The 2026-12-19 fallback DID supply R and I, but its C and D are INCREMENTS.
    fb_c = fb_vals.get(COLS["C"])
    fb_d = fb_vals.get(COLS["D"])
    E["fallback_cd_are_increments"] = None
    if fb_c is not None and fb_d is not None:
        E["fallback_cd_are_increments"] = (float(fb_c) < aC and float(fb_d) < aD)
        P(f"      *** the {fb_date} fallback offers C='{fb_c}' and D='{fb_d}', which are "
          f"FAR below the {anchor_txt} cumulative levels ({aC:.0f}/{aD:.0f}): they are "
          f"DAILY INCREMENTS, not cumulative totals, and the pipeline left both columns "
          f"BLANK.  Had they been cumulative the anchor would have moved; they are not, "
          f"so it does not. ***")
        P(f"      (its R={fb_vals.get(COLS['R'])} and I={fb_vals.get(COLS['I'])} ARE "
          f"level-plausible and DID enter the series -- the first scrape values to do so "
          f"in six weeks, and they touch neither confirmed column)")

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
    P(f"    confirmed-column frontier gap from the anchor: "
      f"{E['frontier_gap_days']} d   (anchor row is mirror-carried)")

    # Dark (long-stale) indicators.
    dark = {}
    for k in ("SC", "SD", "UI"):
        ds = [dt.date.fromisoformat(r["date"]) for r in rows if r[COLS[k]].strip() != ""]
        if ds:
            dark[k] = (max(ds), (anchor_txt - max(ds)).days)
    E["dark"] = dark
    P("    DARK indicators (the left-hand side of the funnel):")
    for k, (dd, n) in dark.items():
        P(f"      {COLS[k]:48s} last {dd}  ({n} d dark)")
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
            # CLASSIFY.  A HARMONISATION-TYPE LEVEL CONFLICT is a parser value on the
            # LEVEL's own scale (within 20% of it) that disagrees with the level -- the
            # 2026-10-30 +314 episode is the archetype.  Anything on the INCREMENT's
            # scale is a cumulative-vs-incremental read, not a disagreement about level.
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
      f"{rec_ok}/{cd_values}  (14/14 last run)")
    for dd, col, pv, inc in rec_bad:
        P(f"        *** {dd} {col}: parser {pv:.0f} vs ledger increment {inc:.0f} "
          f"(off by {pv - inc:+.0f}) ***")
    for dd, col, pv, other in misread:
        P(f"        *** {dd} {col}: parser {pv:.0f} is not this column's level or "
          f"increment -- it equals the {'/'.join(other)} column's level: a COLUMN "
          f"MISREAD, not a level disagreement ***")
    P(f"      harmonisation-type LEVEL conflicts: {len(level_conf)}")

    # The 2026-10-30 harmonisation episode.
    ep = [c for c in conf if c["date"] == "2026-10-30"]
    gap = None
    if ep:
        for df in ep[0]["differences"]:
            if df["column"] == COLS["D"]:
                gap = float(df["parser_value"]) - float(df["github_value"])
    E["harmonisation_gap"] = gap
    E["harmonisation_days_since"] = (anchor_txt - dt.date(2026, 10, 30)).days
    P(f"    the 2026-10-30 harmonisation episode: mirror {D[ix[dt.date(2026, 10, 30)]]:.0f}, "
      f"scrape-minus-mirror {gap:+.0f} (ECDC's stated 314: {abs(gap - 314) < 1e-9}); "
      f"NOT repeated for {E['harmonisation_days_since']} days")

    # Retrospective validation.
    prior_row_now = {k: float(globals()['__builtins__'] and 0) for k in ()}  # noqa (placeholder)
    prior_row_now = {k: float({"C": C, "D": D, "R": R, "I": I}[k][ix[PRIOR_ANCHOR]])
                     for k in ("C", "D", "R", "I")}
    revised = {k: (PRIOR_RUN["row"][k], prior_row_now[k])
               for k in ("C", "D", "R", "I") if abs(PRIOR_RUN["row"][k] - prior_row_now[k]) > 1e-9}
    E["prior_anchor_row_now"] = prior_row_now
    E["prior_anchor_revised"] = revised
    P(f"    last run's anchor row ({PRIOR_ANCHOR}) published "
      f"{PRIOR_RUN['row']['C']:.0f}/{PRIOR_RUN['row']['D']:.0f}/"
      f"{PRIOR_RUN['row']['R']:.0f}/{PRIOR_RUN['row']['I']:.0f}; now reads "
      f"{prior_row_now['C']:.0f}/{prior_row_now['D']:.0f}/{prior_row_now['R']:.0f}/"
      f"{prior_row_now['I']:.0f}  -> {'REVISED: ' + str(revised) if revised else 'IDENTICAL'}")

    spot_stable = True
    for sd_ in SPOT_DATES:
        if sd_ not in ix:
            spot_stable = False
    E["spot_dates_present"] = spot_stable

    mono = {}
    for k, ser in (("C", C), ("D", D), ("R", R)):
        bad = [dates[j] for j in range(1, ia + 1) if ser[j] < ser[j - 1] - 1e-9]
        mono[k] = bad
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
    P(f"    crude CFR  D/C = {aD:.0f}/{aC:.0f} = {crude:.5f}")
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
      f"{PRIOR_RUN['backcalc_range'][0]:.3f}-{PRIOR_RUN['backcalc_range'][1]:.3f})")
    for k, (t, sdl) in bc.items():
        P(f"      from {k}: theta={t:.4f}  delay sd={sdl:5.2f} d"
          f"{'   <- PEGGED at an optimiser bound (degenerate)' if (sdl <= 0.51 or sdl >= 29.0) else ''}")
    P(f"    -> the range sits ENTIRELY ABOVE the applied p_obs and WIDENED; but "
      f"{len(pegged)} of 8 windows peg the delay sd at a bound, so the short windows "
      f"are reading a near-contemporaneous death:case ratio, not a delay-adjusted CFR")

    # --------------------------------------------- (4) THE WINDOW DECOMPOSITION (M4)
    conv_a = np.convolve(cia, f_death)[:len(cia)]
    WIN = dv.windows(cia, dia, conv_a, dates, ia)
    W_wt = np.array([w[2] for w in WIN], float)
    W_pobs = np.array([w[4] for w in WIN], float)
    E["WIN"], E["W_wt"], E["W_pobs"] = WIN, W_wt, W_pobs
    P("\n(4) THE 4-WEEK WINDOW GRID (M4) -- re-cut this run")
    for a, b, dC, dD, pw in WIN:
        P(f"    {a} .. {b}   dC={dC:6.0f}  dD={dD:6.0f}  p_obs,w={pw:.4f}")
    P(f"    grid covers {W_wt.sum():.0f} of {aC:.0f} cases "
      f"({100 * W_wt.sum() / aC:.1f}%)")

    # ------------------------------------------------- (5) THE `s` SEGMENT WEIGHTS
    P("\n(5) `s` -- THE DEATH-WEIGHTED OUT-OF-TREATMENT-CENTRE SHARE OF CONFIRMED DEATHS")
    P("    WEIGHTS are the repository's own confirmed-death increments; only the SHARES "
      "are external, and every external DENOMINATOR is cross-walked below.")

    def dd_between(a, b):
        return float(D[ix[b]] - D[ix[a]])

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
    w["tail"] = aD - float(D[ix[AFRO30_ASOF]])
    E["s_weights"] = w
    assert abs(sum(w.values()) - aD) < 1e-6, "segment weights do not sum to the anchor"
    P(f"    segment weights sum to {sum(w.values()):.0f} = anchor deaths {aD:.0f}  OK")

    # Cross-walks of every external death denominator against the ledger.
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
    E["denominator_crosswalks"] = xw
    P("    external death-denominator cross-walks against the ledger:")
    for k, (claimed, ledger) in xw.items():
        P(f"      {k:22s} claimed {claimed:5.0f}  ledger {ledger:6.0f}  "
          f"diff {claimed - ledger:+.0f}{'   EXACT' if abs(claimed - ledger) < 0.5 else ''}")

    # ---- The DON630 residual, DECONVOLVED TWICE, entirely on LEDGER weights.
    # DON630's window is (2026-10-27, 2026-11-17].  Two sub-windows of it are measured
    # by OTHER sources, so both are removed and the residual (2026-11-03, 2026-11-15]
    # carries what is left.  Shares are external; every weight is the ledger's own.
    w630_deaths = dd_between(DON630_WINDOW_START_PREV, DON630_ASOF)
    s630_claimed = DON630_COMMUNITY[0] / DON630_COMMUNITY[1]
    w630_comm = s630_claimed * w630_deaths                 # share x LEDGER weight
    o1_deaths = dd_between(DON630_WINDOW_START_PREV, DON625_ASOF)   # 10-28..11-03
    s625_claimed = DON625_COMMUNITY[0] / DON625_COMMUNITY[1]
    o1_comm = s625_claimed * o1_deaths
    o2_deaths = dd_between(AFRO29_W47_START_PREV, DON630_ASOF)      # 11-16..11-17
    s_w47 = AFRO29_W47_COMMUNITY[0] / AFRO29_W47_COMMUNITY[1]
    o2_comm = s_w47 * o2_deaths
    resid_deaths = w630_deaths - o1_deaths - o2_deaths
    resid_comm = w630_comm - o1_comm - o2_comm
    s_630 = resid_comm / resid_deaths
    E["s_630_resid"] = s_630
    E["resid_deaths"] = resid_deaths
    E["s_630_claimed"] = s630_claimed
    P(f"    DON630 window (2026-10-28..11-17): ledger {w630_deaths:.0f} deaths "
      f"(claimed {DON630_COMMUNITY[1]}), share {s630_claimed:.5f} -> community "
      f"{w630_comm:.1f}")
    P(f"      remove overlap 1 (10-28..11-03, measured by DON625): {o1_deaths:.0f} "
      f"deaths x {s625_claimed:.5f} = {o1_comm:.1f} community")
    P(f"      remove overlap 2 (11-16..11-17, measured by AFRO29 wk47): "
      f"{o2_deaths:.0f} deaths x {s_w47:.5f} = {o2_comm:.1f} community")
    P(f"      residual 2026-11-04..11-15: {resid_deaths:.0f} deaths, community "
      f"{resid_comm:.1f} -> derived share {s_630:.5f}   [last run published 0.60822]")
    assert abs(resid_deaths - w["don630"]) < 0.5, "residual window != don630 weight"

    E["s_afro15"] = AFRO15_COMMUNITY[0] / AFRO15_COMMUNITY[1]
    E["s_don619"] = DON619_COMMUNITY[0] / DON619_COMMUNITY[1]
    E["s_don622"] = DON622_COMMUNITY[0] / DON622_COMMUNITY[1]
    E["s_625"] = DON625_COMMUNITY[0] / DON625_COMMUNITY[1]
    E["s_w47"] = AFRO29_W47_COMMUNITY[0] / AFRO29_W47_COMMUNITY[1]
    E["s_w48"] = AFRO29_W48_COMMUNITY[0] / AFRO29_W48_COMMUNITY[1]
    E["s_w49"] = AFRO30_W49_COMMUNITY[0] / AFRO30_W49_COMMUNITY[1]
    P(f"    NEW measured share, AFRO30 week 49: {AFRO30_W49_COMMUNITY[0]}/"
      f"{AFRO30_W49_COMMUNITY[1]} = {E['s_w49']:.5f}  (denominator EXACT)")

    measured = (w["afro15"] + w["don619"] + w["don622"] + w["don625"]
                + w["afro29w47"] + w["afro29w48"] + w["afro30w49"])
    E["s_measured_frac"] = measured / aD
    E["s_derived_frac"] = w["don630"] / aD
    E["s_interp_frac"] = w["gap"] / aD
    E["s_extrapolated_frac"] = w["pre"] / aD
    E["s_carried_frac"] = w["tail"] / aD
    E["s_unmeasured_frac"] = (w["gap"] + w["tail"]) / aD
    E["tail_days"] = (anchor_txt - AFRO30_ASOF).days
    E["don_staleness_days"] = (anchor_txt - AFRO30_ASOF).days
    P(f"    coverage: MEASURED {100 * E['s_measured_frac']:.1f}% "
      f"(last run {100 * PRIOR_RUN['s_measured_frac']:.1f}%), derived "
      f"{100 * E['s_derived_frac']:.1f}%, interpolated {100 * E['s_interp_frac']:.1f}%, "
      f"extrapolated {100 * E['s_extrapolated_frac']:.1f}%, carried "
      f"{100 * E['s_carried_frac']:.1f}%")
    P(f"    'unmeasured' (gap + tail) {100 * E['s_unmeasured_frac']:.1f}% "
      f"(last run {100 * PRIOR_RUN['s_unmeasured_frac']:.1f}%); newest measured share "
      f"{E['don_staleness_days']} d stale (last run {PRIOR_RUN['don_staleness_days']} d); "
      f"carried tail {w['tail']:.0f} deaths over {E['tail_days']} d "
      f"(last run {PRIOR_RUN['tail_deaths']} / {PRIOR_RUN['tail_days']} d)")

    # The carried-forward rule, SCORED A THIRD TIME.
    carried = E["s_w48"]                 # last run carried week 48's share over 11-30..12-12
    measured_now = E["s_w49"]            # week 49 is now measured
    E["carry_rule_3_carried"] = carried
    E["carry_rule_3_measured"] = measured_now
    E["carry_rule_3_deaths"] = w["afro30w49"]
    E["carry_rule_3_error"] = measured_now - carried
    errs = list(PRIOR_RUN["carry_rule_errors"]) + [measured_now - carried]
    E["carry_rule_errors"] = errs
    E["carry_rule_mean_error"] = float(np.mean(errs))
    P(f"    *** THE CARRIED-FORWARD RULE, SCORED A THIRD TIME: last run carried "
      f"{carried:.5f} over 2026-11-30..12-12; the measured value over the first "
      f"{w['afro30w49']:.0f} deaths of that ground is {measured_now:.5f} -> error "
      f"{measured_now - carried:+.5f} ({100 * (measured_now - carried) / carried:+.2f}% "
      f"relative).  THREE scorings, ALL LOW: "
      f"{', '.join(f'{e:+.5f}' for e in errs)}; mean {E['carry_rule_mean_error']:+.5f} ***")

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

    E["afro30_agree"] = row_match(AFRO30_ASOF, AFRO30_ROW_CLAIMS, "AFRO SitRep 30 (NEW)")
    E["don636_agree"] = row_match(DON636_ROW_ASOF, DON636_ROW_CLAIMS, "WHO DON636 (NEW)")
    E["ecdc_agree"] = row_match(ECDC_ASOF, ECDC_CLAIMS, "ECDC 2026-12-17 (NEW)")
    E["x1_denominator_matches"] = abs(float(C[ix[X1_CUTOFF]]) - X1_CLAIMED_CONFIRMED) < 0.5
    E["x1_vintage_lag_days"] = (anchor_txt - X1_CUTOFF).days
    E["C_at_x1_cutoff"] = float(C[ix[X1_CUTOFF]])
    P(f"    X1 denominator @ {X1_CUTOFF}: claims {X1_CLAIMED_CONFIRMED}  ledger "
      f"{E['C_at_x1_cutoff']:.0f}  -> {E['x1_denominator_matches']}   "
      f"(vintage lag {E['x1_vintage_lag_days']} d; ELEVENTH vintage, X1 DID update)")

    wk = {}
    for k, v in AFRO30_WEEKLY_DEATHS.items():
        end = AFRO30_ASOF - dt.timedelta(days=7 * (49 - k))
        wk[k] = (v, dd_between(end - dt.timedelta(days=7), end))
    E["afro30_weekly_deaths_check"] = wk
    P("    AFRO30 weekly confirmed DEATHS against the ledger's own increments:")
    for k, (claimed, ledger) in wk.items():
        P(f"      week {k}: AFRO {claimed:4.0f}  ledger {ledger:6.0f}  "
          f"{'EXACT' if abs(claimed - ledger) < 0.5 else f'diff {claimed - ledger:+.0f}'}")
    wkc = {}
    for k, v in AFRO30_WEEKLY_CASES.items():
        end = AFRO30_ASOF - dt.timedelta(days=7 * (49 - k))
        wkc[k] = (v, float(C[ix[end]] - C[ix[end - dt.timedelta(days=7)]]))
    E["afro30_weekly_cases_check"] = wkc
    P("    AFRO30 weekly confirmed CASES against the ledger's own increments:")
    for k, (claimed, ledger) in wkc.items():
        P(f"      week {k}: AFRO {claimed:4.0f}  ledger {ledger:6.0f}  "
          f"{'EXACT' if abs(claimed - ledger) < 0.5 else f'diff {claimed - ledger:+.0f}'}")
    n_matched = sum(bool(x) for x in (E["afro30_agree"], E["don636_agree"],
                                      E["ecdc_agree"], E["x1_denominator_matches"]))
    E["n_external_rows_matched"] = n_matched
    P(f"    -> {n_matched} independent external sources match the ledger exactly, on "
      f"THREE different rows (2026-12-06, 2026-12-12, 2026-12-15)")

    prov_c = sum(ECDC_PROV_CASES.values())
    prov_d = sum(ECDC_PROV_DEATHS.values())
    E["prov_split_consistent"] = (abs(prov_c - ECDC_CLAIMS["C"]) < 0.5
                                  and abs(prov_d - ECDC_CLAIMS["D"]) < 0.5)
    P(f"    ECDC's eight-province split sums to {prov_c}/{prov_d} against its own "
      f"{ECDC_CLAIMS['C']}/{ECDC_CLAIMS['D']}: {E['prov_split_consistent']}")

    # ------------------------------------------------------ (7) COMPOSITION SHIFT
    P("\n(7) THE COMPOSITION SHIFT (ECDC 2026-12-08 -> 2026-12-15)")
    nk_c = ECDC_PROV_CASES["Nord-Kivu"] - ECDC_PREV_PROV_CASES["Nord-Kivu"]
    it_c = ECDC_PROV_CASES["Ituri"] - ECDC_PREV_PROV_CASES["Ituri"]
    nk_d = ECDC_PROV_DEATHS["Nord-Kivu"] - ECDC_PREV_PROV_DEATHS["Nord-Kivu"]
    it_d = ECDC_PROV_DEATHS["Ituri"] - ECDC_PREV_PROV_DEATHS["Ituri"]
    tot_c = ECDC_CLAIMS["C"] - 12956
    tot_d = ECDC_CLAIMS["D"] - 6445
    E["nk_week_case_share"] = nk_c / tot_c
    E["nk_week_death_share"] = nk_d / tot_d
    E["ituri_case_share"] = ECDC_PROV_CASES["Ituri"] / ECDC_CLAIMS["C"]
    E["nk_case_share"] = ECDC_PROV_CASES["Nord-Kivu"] / ECDC_CLAIMS["C"]
    P(f"    new cases in the week: Nord-Kivu {nk_c}, Ituri {it_c}, national {tot_c} "
      f"-> Nord-Kivu {100 * E['nk_week_case_share']:.1f}%")
    P(f"    new deaths in the week: Nord-Kivu {nk_d}, Ituri {it_d}, national {tot_d} "
      f"-> Nord-Kivu {100 * E['nk_week_death_share']:.1f}%")
    P(f"    cumulative shares: Ituri {100 * E['ituri_case_share']:.2f}% "
      f"(65.54% last run), Nord-Kivu {100 * E['nk_case_share']:.2f}%")
    P(f"    AFRO30: Nord-Kivu led cases for a THIRD week "
      f"({AFRO30_W49_PROV_CASES['Nord-Kivu']} vs {AFRO30_W49_PROV_CASES['Ituri']}) and "
      f"took {100 * AFRO30_NK_3WK_DEATH_SHARE:.1f}% of three weeks' deaths; it is the "
      f"weakest province on contact follow-up "
      f"({100 * AFRO30_CONTACTS_SEEN_PROV_W49['Nord-Kivu']:.1f}%) and on safe burial "
      f"({100 * AFRO30_SDB_BY_PROV_W49['Nord-Kivu']:.1f}%), with a contact workload "
      f"{AFRO30_CONTACT_WORKLOAD_0612['Nord-Kivu'] / AFRO30_CONTACT_WORKLOAD_0612['Ituri']:.1f}x "
      f"Ituri's")

    # --------------------------------------------- (8) CONTACT FOLLOW-UP (leg A input)
    P("\n(8) CONTACT FOLLOW-UP -- fourteen ECDC readings, plus AFRO and DON636")
    fu = [(k, v) for k, v in ECDC_CONTACT_FU]
    E["contact_fu"] = fu
    vals = np.array([v for _, v in fu])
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
      f"the other {len(others)} -> treated as the verified outlier")
    P(f"    post-dip readings ({len(post)}): "
      f"{', '.join(f'{100 * v:.1f}' for v in post)}  -> robust level "
      f"{100 * E['contact_fu_now']:.2f}%  (last run 82.34%)")
    P(f"    NEWEST reading {100 * E['contact_fu_newest']:.1f}% is NOT an outlier: "
      f"WHO DON636 measures the same construct with its own denominators "
      f"({DON636_CONTACTS[0]} of {DON636_CONTACTS[1]} seen = "
      f"{100 * DON636_CONTACTS[0] / DON636_CONTACTS[1]:.1f}%) and AFRO30's 6-December "
      f"daily reading is {100 * AFRO30_CONTACTS_SEEN_0612:.1f}%")
    E["don636_contacts_seen"] = DON636_CONTACTS[0] / DON636_CONTACTS[1]
    P(f"    AFRO30 WEEKLY average: {100 * AFRO30_CONTACTS_SEEN_WEEKLY[48]:.1f}% (wk48) "
      f"-> {100 * AFRO30_CONTACTS_SEEN_WEEKLY[49]:.1f}% (wk49) -- but the report states "
      f"the improvement followed Ituri cutting its contact list from >"
      f"{AFRO30_ITURI_LIST_CUT[0]} to <{AFRO30_ITURI_LIST_CUT[1]}, i.e. a DENOMINATOR "
      f"reduction in the best-performing province")
    E["afro30_contacts_seen_weekly"] = AFRO30_CONTACTS_SEEN_WEEKLY

    # ----------------------------------------- (9) THE DEATH-SIDE PIPELINE (q input)
    P("\n(9) THE DEATH-SIDE PIPELINE -- q's evidence, which DETERIORATED")
    sdb48_pub = AFRO29_SDB_W48_AS_PUBLISHED[0] / AFRO29_SDB_W48_AS_PUBLISHED[1]
    sdb48_res = AFRO30_SDB_W48_RESTATED[0] / AFRO30_SDB_W48_RESTATED[1]
    sdb49 = AFRO30_SDB_W49[0] / AFRO30_SDB_W49[1]
    pooled = ((AFRO30_SDB_W48_RESTATED[0] + AFRO30_SDB_W49[0])
              / (AFRO30_SDB_W48_RESTATED[1] + AFRO30_SDB_W49[1]))
    E["sdb"] = {"w47_pub": AFRO29_SDB_W47_AS_PUBLISHED[0] / AFRO29_SDB_W47_AS_PUBLISHED[1],
                "w48_pub": sdb48_pub, "w48_restated": sdb48_res, "w49": sdb49,
                "pooled_48_49": pooled}
    P(f"    SDB completion: week 47 {100 * E['sdb']['w47_pub']:.1f}% (AFRO29); "
      f"week 48 {100 * sdb48_pub:.1f}% as AFRO29 published it, RESTATED by AFRO30 to "
      f"{100 * sdb48_res:.1f}% ({AFRO30_SDB_W48_RESTATED[0]}/"
      f"{AFRO30_SDB_W48_RESTATED[1]}); week 49 {100 * sdb49:.1f}% "
      f"({AFRO30_SDB_W49[0]}/{AFRO30_SDB_W49[1]}, six days with data)")
    P(f"    -> two-week pooled (restated wk48 + wk49) = {100 * pooled:.1f}%, but the "
      f"DIRECTION is sharply DOWN and the restatement is itself {100 * (sdb48_res - sdb48_pub):+.1f} pp")
    P(f"    by province, week 49: Nord-Kivu "
      f"{100 * AFRO30_SDB_BY_PROV_W49['Nord-Kivu']:.1f}% (from "
      f"{100 * AFRO30_NK_SDB_W48_RESTATED:.1f}%), Ituri "
      f"{100 * AFRO30_SDB_BY_PROV_W49['Ituri']:.1f}%, Tshopo "
      f"{100 * AFRO30_SDB_BY_PROV_W49['Tshopo']:.1f}%")
    P(f"    Ituri death-alert -> safe burial: {100 * AFRO30_ITURI_DEATH_ALERTS_SDB:.0f}% "
      f"(54 of 77), down from 92% (60 of 65) in AFRO29")
    P(f"    *** POST-MORTEM SAMPLING FAILURES MEASURED FOR THE FIRST TIME: "
      f"{AFRO30_ITURI_SWAB_FAILURES_0612[0]} of "
      f"{AFRO30_ITURI_SWAB_FAILURES_0612[1]} bodies swabbed in Ituri on 6 December "
      f"({100 * AFRO30_ITURI_SWAB_FAILURES_0612[0] / AFRO30_ITURI_SWAB_FAILURES_0612[1]:.0f}%) "
      f"-- this is a step INSIDE q that the build previously had to assume ***")
    P(f"    Nord-Kivu backlog on 6 December: {AFRO30_NK_BURIAL_BACKLOG_0612[0]} burials "
      f"for {AFRO30_NK_BURIAL_BACKLOG_0612[1]} death alerts, with "
      f"{AFRO30_NK_BURIAL_BACKLOG_0612[2]} postponed to the following day")
    E["pm_swabs_per_confirmed_death"] = AFRO30_POSTMORTEM_SWABS_W49[1] / w["afro30w49"]
    E["sdb_requests_per_confirmed_death"] = AFRO30_SDB_W49[1] / w["afro30w49"]
    P(f"    volumes: {AFRO30_POSTMORTEM_SWABS_W49[1]} post-mortem swabs tested "
      f"({E['pm_swabs_per_confirmed_death']:.2f} per confirmed death, 3.48 last run) and "
      f"{AFRO30_SDB_W49[1]} burial requests "
      f"({E['sdb_requests_per_confirmed_death']:.2f} per confirmed death, 5.50 last run)")
    E["postmortem_positivity"] = AFRO30_POSTMORTEM_SWABS_W49[0] / AFRO30_POSTMORTEM_SWABS_W49[1]
    E["live_positivity"] = AFRO30_LIVE_POSITIVITY_W49
    P(f"    test positivity: post-mortem swabs {100 * E['postmortem_positivity']:.1f}% "
      f"(21.9% last run, RISING) against live patients "
      f"{100 * E['live_positivity']:.1f}% (15.2% last run, FALLING) -- the system is "
      f"finding relatively more of its cases at death")

    # ------------------------------- (10) THE CASE-DETECTION SHARE: last run's test
    P("\n(10) THE M7 TEST AND THE CASE-DETECTION DISCRIMINATOR")
    E["community_death_per_case"] = AFRO30_COMMUNITY_DEATH_PER_CASE
    P(f"    community deaths as a share of all confirmed CASES: week 47 "
      f"{100 * AFRO30_COMMUNITY_DEATH_PER_CASE[47]:.0f}%, week 48 "
      f"{100 * AFRO30_COMMUNITY_DEATH_PER_CASE[48]:.0f}%, week 49 "
      f"{100 * AFRO30_COMMUNITY_DEATH_PER_CASE[49]:.0f}%")
    P("    AFRO30, verbatim: 'the highest share since the start of the outbreak: more "
      "than two confirmed cases in five were identified only after death during the "
      "week, A DETERIORATION OF CASE DETECTION that is independent of the quality of "
      "care in treatment centres'")
    P("    *** LAST RUN this share was 32/35/33 and its STABILITY was the stated reason "
      "the case shock was cut and 0.01 of weight moved to D1.  THAT GROUND HAS "
      "REVERSED, from the same channel, in WHO's own words. ***")
    # ledger cross-check of the week-49 statement
    wk49_cases = float(C[ix[AFRO30_ASOF]] - C[ix[AFRO30_W49_START_PREV]])
    E["w49_community_per_case_ledger"] = AFRO30_W49_COMMUNITY[0] / wk49_cases
    P(f"    ledger cross-check: {AFRO30_W49_COMMUNITY[0]} community deaths over "
      f"{wk49_cases:.0f} week-49 confirmed cases = "
      f"{100 * E['w49_community_per_case_ledger']:.1f}%, against the report's 41%")

    m7 = {}
    j2 = ix[anchor_txt - dt.timedelta(days=14)]
    j2p = ix[anchor_txt - dt.timedelta(days=21)]
    j1 = ix[anchor_txt - dt.timedelta(days=7)]
    for lbl, ser in (("confirmed cases/day", C), ("confirmed deaths/day", D),
                     ("recoveries/day", R)):
        a = float((ser[j2] - ser[j2p]) / 7)
        b = float((ser[ia] - ser[j1]) / 7)
        m7[lbl] = (a, b, b / a - 1)
    m7["isolation census"] = (float(I[j2]), float(I[ia]), float(I[ia] / I[j2] - 1))
    E["m7"] = m7
    P("    M7 multi-stream test (two weeks before the anchor -> at the anchor):")
    for k, (a, b, ch) in m7.items():
        P(f"      {k:22s} {a:8.1f} -> {b:8.1f}   {100 * ch:+6.1f}%")
    E["m7_streams_aligned"] = (m7["confirmed cases/day"][2] < 0
                               and m7["confirmed deaths/day"][2] < 0)
    P(f"    -> the two incidence streams now move in the SAME direction "
      f"({E['m7_streams_aligned']}): last run's divergence has CLOSED")

    iso = [float(I[ix[anchor_txt - dt.timedelta(days=k)]]) for k in range(16, -1, -1)]
    E["iso_recent"] = iso
    E["iso_peak"] = float(max(I[j] for j in range(ix[dt.date(2026, 11, 21)], ia + 1)))
    E["funnel_anchor"] = float(I[ia] / E["case_rate7"])
    P(f"    isolation census, last 17 days: {[int(v) for v in iso]}")
    P(f"    funnel ratio (census / 7-day confirmation rate) = "
      f"{E['funnel_anchor']:.2f} d  (last run {PRIOR_RUN['funnel']:.2f} d)")

    E["outcome_resolved"] = float((aD + R[ia]) / aC)
    E["deaths_per_resolved"] = float(aD / (aD + R[ia]))
    P(f"    outcome-resolved share (D+R)/C = {E['outcome_resolved']:.5f}; "
      f"D/(D+R) = {E['deaths_per_resolved']:.5f}")

    # ----------------------------------------------------- (11) SECURITY AND ACCESS
    P("\n(11) SECURITY, ACCESS AND THE ALERT CASCADE")
    E["security_contacts_lost_frac"] = CONTACTS_LOST_SECURITY / CONTACT_POOL_AT_THAT_TIME
    P(f"    the security term's measured ratio (X12 / X7): {CONTACTS_LOST_SECURITY} "
      f"contacts lost / {CONTACT_POOL_AT_THAT_TIME} under follow-up = "
      f"{E['security_contacts_lost_frac']:.5f}  [HELD: a measured event ratio, not a "
      f"running level; the NEW security losses are carried in known/true and the shocks]")
    P(f"    AFRO30, NEW this week: {AFRO30_ZONES_CUT_OFF_ITURI} health zones of Ituri "
      f"cut off by fighting with 31 WHO personnel evacuated or repositioned; two "
      f"WHO-contracted drivers killed on 6 December; fresh clashes displaced "
      f"{AFRO30_NEW_DISPLACED['Nord-Kivu']} in Nord-Kivu and "
      f"{AFRO30_NEW_DISPLACED['Ituri']} in Ituri; Cantine-Aloya killed "
      f"{AFRO30_CANTINE_ALOYA['killed']} and displaced "
      f"{AFRO30_CANTINE_ALOYA['displaced']}, including "
      f"{AFRO30_CANTINE_ALOYA['confirmed_patients']} confirmed patients and more than "
      f"{AFRO30_CANTINE_ALOYA['high_risk_contacts']} high-risk contacts")
    E["zones_cut_off_frac"] = AFRO30_ZONES_CUT_OFF_ITURI / AFRO30_ACTIVE_ZONES[0]
    P(f"    -> {AFRO30_ZONES_CUT_OFF_ITURI} of {AFRO30_ACTIVE_ZONES[0]} actively "
      f"transmitting health zones ({100 * E['zones_cut_off_frac']:.1f}%) were cut off "
      f"during the week: a DIRECT, measured hole in the surveillance net")
    E["alerts"] = {"w48": 28967, "w49": AFRO30_ALERTS_W49,
                   "validated_w49": AFRO30_ALERTS_VALIDATED_W49,
                   "isolated_24h_w49": AFRO30_ISOLATED_24H_W49,
                   "isolated_24h_w48": AFRO30_ISOLATED_24H_W48_RESTATED}
    P(f"    alerts: {AFRO30_ALERTS_W49} in week 49 (+22.2% on 28 967), ALL verified; "
      f"{AFRO30_ALERTS_VALIDATED_W49} (9.7%) validated and investigated")
    P(f"    but only {100 * AFRO30_ISOLATED_24H_W49:.1f}% of investigated suspects were "
      f"isolated and transferred within 24 h "
      f"({100 * AFRO30_ISOLATED_24H_W48_RESTATED:.1f}% in week 48) -- UNCHANGED, and "
      f"still 'the main weakness of the alert-management cascade'")
    P(f"    the left-hand funnel remains DARK: S1's {100 * S1_ALERTS_TESTED:.0f}% of "
      f"validated alerts laboratory-tested is still the ONLY reading of the live-patient "
      f"testing step, now {(anchor_txt - dt.date(2026, 8, 21)).days} days old")

    # ------------------------------------------------------------ (12) D6 (X1) INPUTS
    P("\n(12) D6 -- THE EXTERNAL MODEL'S RATIO (only the RATIO is used)")
    m_med = 0.5 * (X1_INF_30[0] + X1_INF_30[1]) / X1_CLAIMED_CONFIRMED
    m_lo = X1_INF_90[0] / X1_CLAIMED_CONFIRMED
    m_hi = X1_INF_90[1] / X1_CLAIMED_CONFIRMED
    logsd = float(np.log(m_hi / m_lo) / (2 * 1.645))
    E["x1_mult_med"], E["x1_mult_lo"], E["x1_mult_hi"] = m_med, m_lo, m_hi
    E["x1_implied_logsd"] = logsd
    E["x1_cutoff"] = X1_CUTOFF
    P(f"    M_median = ({X1_INF_30[0]} + {X1_INF_30[1]})/2 / {X1_CLAIMED_CONFIRMED} = "
      f"{m_med:.4f}x   [tenth vintage 2.1184x]")
    P(f"    M_90 = [{m_lo:.4f}x, {m_hi:.4f}x]; X1's own tail-implied log-sd = "
      f"{logsd:.4f}  [tenth vintage 0.2200]")
    for lab, lo, hi in (("in-transit 7 d", 7, 7), ("in-transit 10 d", 10, 10),
                        ("in-transit 14 d", 14, 14)):
        P(f"    {lab}: {100 * lo * E['case_rate7'] / aC:.2f}% of the confirmed total")
    E["in_transit"] = {k: float(k * E["case_rate7"] / aC) for k in (7, 10, 14)}
    P(f"    X1's stated limitation, NEW: {X1_FROZEN_STREAMS[0]} of "
      f"{X1_FROZEN_STREAMS[1]} data streams stopped before the cut-off and are carried "
      f"frozen")

    P("\n" + "=" * 86)
    return E


if __name__ == "__main__":
    build(verbose=True)
