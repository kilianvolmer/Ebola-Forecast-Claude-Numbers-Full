#!/usr/bin/env python3
"""
EVIDENCE AUDIT for the present-state UNDERREPORTING (ascertainment) nowcast.
forecast_date 2026-12-08  |  information cutoff 2026-12-08T01:00Z  |  country DRC.

EVERY current-outbreak case and death figure used anywhere in this run is computed HERE,
from `data/processed/DRC_numerical_data_daily.csv` and its metadata sidecar.  Nothing
about this outbreak's counts is hard-coded or taken from the web.

EXTERNAL numbers appear only as (a) composition SHARES, (b) surveillance-performance
INDICATORS, (c) CONTACT-pool shares, (d) an external MODEL-BASED ascertainment ratio, or
(e) claimed row values used ONLY to test the repository against.  Each is cited with a
URL and a fetch date in reasoning/2026-12-08_underreporting-full.md.

ANCHOR RULE (from the task, applied literally)
    anchor_date = the latest date on or before the cutoff on which the DRC series reports
                  either cumulative confirmed cases or cumulative confirmed deaths;
    anchor      = each metric's latest reported cumulative value on or before that date.
`derive_anchor()` re-derives it from the CSV TEXT, independently of the vetted loader.

WHAT IS NEW THIS RUN (2026-12-08)
  (1) *** WHO AFRO Weekly External Situation Report 15 (data as of 2026-08-23) IS NOW
      READ FROM THE PRIMARY PDF. ***  For three runs the build carried "uncertainty #5":
      a search snippet attributed to an August AFRO sitrep the statement that 171 of 302
      weekly confirmed deaths (56.6%) were in the community -- BELOW S1's 0.59 and well
      below the 0.62 the build was applying to the first 2606 deaths -- but the primary
      document could not be decoded and so it moved nothing.  This run the PDF was
      retrieved and its text extracted.  The statement is verbatim, AND its 7-day death
      denominator CROSS-WALKS EXACTLY to the ledger: D(2026-08-23) - D(2026-08-16) = 302.
      Section (9) therefore promotes it to a MEASURED segment and rebuilds `s`.
  (2) WHO DON632 (published 2026-12-04, data as of 2026-12-02) is a NEW BDBV DON.  It
      matches ALL FOUR of the repository's 2026-12-02 columns and its provincial splits
      sum exactly to that row -- but it publishes NO community-vs-treatment-centre death
      split, so the unmeasured tail of `s` grows from 404 deaths / 12 d to 654 / 18 d.
  (3) WHO EPI-WIN BVD epidemiological update of 2026-11-12 (data as of 2026-11-10) is
      read from the primary PDF: the first re-measurement of the ALERT PIPELINE since
      S1 (2026-08-21).  "% of alerts investigated has risen from ~80% in September to
      ~100% in recent weeks"; "% of validated alerts that are detected as deaths has
      decreased to ~5%"; "Test positivity among all new samples has decreased to 12%";
      "% of all deaths that are community deaths stable at ~65%".
  (4) X1 (epiforecasts) at its TENTH vintage: cut-off 2026-12-04, ONE day behind this
      anchor (five last run).  Its multiplier ROSE 2.0508 -> 2.1184.
  (5) The ledger's incremental CFR JUMPED: 7-day 0.5208 -> 0.6273, with cases/day DOWN
      and deaths/day UP.  Section (6) runs the M7 multi-stream test on it.

Run:  /usr/local/bin/python3 reasoning/code/underreporting_evidence_2026-12-08.py
"""

import csv
import datetime as dt
import importlib.util
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DRC_META = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily_metadata.json")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
DECONV_SRC = os.path.join(REPO, "scripts", "underreporting_cfr_deconv_2026-09-15.py")

FORECAST_DATE = dt.date(2026, 12, 8)
CUTOFF_DATE = dt.date(2026, 12, 8)        # information cutoff 2026-12-08T01:00Z
PRIOR_ANCHOR = dt.date(2026, 11, 29)      # the 2026-12-01 run's anchor

# What the 2026-12-01 run published, so this run can be scored against the ledger as it
# now stands.  Used ONLY for validation; never as an input value.
PRIOR_RUN = {
    "anchor": "2026-11-29", "C": 12366, "D": 6082, "I": 1194, "R": 3421,
    "p_obs": 0.5019, "kappa": 0.5909, "resolved_share": 0.7685,
    "rho_c": 0.553, "rho_d": 0.711, "funnel": 17.41,
    "p_bench": 0.370, "d4": 0.608, "conf_known": 0.844, "known_true": 0.835,
    "crude_cfr": 0.4918, "d_over_resolved": 0.6400,
    "d6_mult": 2.0508, "case_rate7": 68.6, "death_rate7": 35.7,
    "s_out_etu": 0.63837, "theta_range": (0.502, 0.524),
    "s_unmeasured_frac": 0.268, "legA": 0.744, "legA_fu_ratio": 0.94782,
    "iso_census": 1194.0, "inc_cfr7": 0.5208, "ituri_case_share": 0.6771,
    "q_out_etu": 0.77, "legB": 0.78,
    # The 2026-11-17 run's carried tail share, scored by the 2026-11-24 run against the
    # two reports that then arrived: carried 0.63693, measured 0.63921 over 881 deaths,
    # error +0.00228.  A STANDING, already-settled validation (section 9b).
    "carried_tail_share": 307 / 482,
    "carried_tail_scored": 0.63921, "carried_tail_deaths": 881.0,
}

# ======================================================================================
# EXTERNAL COMPOSITION SHARES (web; see section 9).  SHARES, never counts.
#   S1   = Kabasele D. et al., MMWR 2026;75:554-556, indicators as of 2026-08-21: "59% of
#          confirmed Ebola deaths are occurring outside an ETU (target = 0%)".
#   AF15 = WHO AFRO, "Bundibugyo virus disease outbreak -- Weekly External Situation
#          Report 15, Data as of 23 August 2026", p.  "Mortality remains high, with 302
#          confirmed deaths reported during the last seven days, including 171 (56.6%) in
#          the community and 131 (43.4%) in BVD treatment facilities.  The persistently
#          high proportion of community deaths (defined as both deaths at home and at
#          non-BVD health facilities) ..."  *** NEW: READ FROM THE PRIMARY PDF ***
#   X4   = WHO DON619 (2026-10-08): "264 of the 372 reported deaths occurred in
#          communities and 108 in treatment centres".
#   X7   = WHO DON622 (2026-10-23, data to 2026-10-20): "Of the 482 deaths reported since
#          the 8 October update, 307 occurred in communities and 175 in treatment
#          centres".
#   X10  = WHO DON625 (2026-11-06, data to 2026-11-03): "Of the 512 deaths reported since
#          21 October, 335 occurred in communities and 177 in treatment centres".
#   X11  = WHO DON630 (2026-11-20, data to 2026-11-17): "Of 720 deaths reported since
#          28 October, 452 occurred in communities and 268 in treatment centres".  Its
#          window OVERLAPS DON625's; section (9) deconvolves it.
#   X21  = WHO DON632 (2026-12-04, data to 2026-12-02): NO death-location split at all.
# ======================================================================================
S1_SHARE, S1_ASOF = 0.59, dt.date(2026, 8, 21)
# AFRO sitrep 15: a 7-day window ending on its data date.  Both the share AND the
# denominator are published, so section (9) CROSS-WALKS the denominator against the
# ledger's own 7-day confirmed-death increment before using the share.
AFRO15_COMMUNITY, AFRO15_TOTAL = 171, 302
AFRO15_ASOF = dt.date(2026, 8, 23)
AFRO15_WINDOW_DAYS = 7
AFRO15_URL = ("https://www.afro.who.int/sites/default/files/2026-08/"
              "Wk_Ext_SitRep_1523082026_0.pdf")
DON619_COMMUNITY, DON619_TOTAL = 264, 372
DON622_COMMUNITY, DON622_TOTAL = 307, 482
DON625_COMMUNITY, DON625_TOTAL = 335, 512
DON630_COMMUNITY, DON630_TOTAL = 452, 720
DON619_ASOF = dt.date(2026, 10, 6)
DON622_ASOF = dt.date(2026, 10, 20)
DON625_ASOF = dt.date(2026, 11, 3)
DON630_ASOF = dt.date(2026, 11, 17)
DON625_WINDOW_START_PREV = dt.date(2026, 10, 20)   # "since 21 October"
DON630_WINDOW_START_PREV = dt.date(2026, 10, 27)   # "since 28 October"

# ---- X1 (epiforecasts) TENTH vintage: cut-off 2026-12-04, pages updated 2026-12-08.
# Only the DATE is used here, to pull the repository's own confirmed total at that date
# for the vintage-lag diagnostic and the corroboration check.
X1_CUTOFF = dt.date(2026, 12, 4)
X1_CLAIMED_CONFIRMED = 12668                  # X1's own stated denominator
# ---- ECDC event-page update of 2026-12-03, "data up until 1 December".  CORROBORATION
# ONLY (section 11); no ECDC count enters any arithmetic.
ECDC_ASOF = dt.date(2026, 12, 1)
ECDC_CLAIMS = {"C": 12484, "D": 6162, "I": 1244, "R": 3474}
ECDC_PROV_CASES = {"Ituri": 8320, "Nord-Kivu": 3431, "Haut-Uele": 586, "Tshopo": 119,
                   "Bas-Uele": 13, "Nord-Ubangi": 10, "Sud-Kivu": 3, "Sud-Ubangi": 2}
ECDC_PROV_DEATHS = {"Ituri": 3932, "Nord-Kivu": 1941, "Haut-Uele": 245, "Tshopo": 37,
                    "Bas-Uele": 4, "Nord-Ubangi": 1, "Sud-Kivu": 1, "Sud-Ubangi": 1}
ECDC_HEALTH_ZONES = (69, 178)
# ---- WHO DON632 (2026-12-04), data as of 2026-12-02.  CORROBORATION ONLY.
DON632_ROW_ASOF = dt.date(2026, 12, 2)
DON632_ROW_CLAIMS = {"C": 12550, "D": 6209, "R": 3512, "I": 1194}
DON632_PROV_CASES = {"Ituri": 8341, "Nord-Kivu": 3473, "Haut-Uele": 589, "Tshopo": 119,
                     "Bas-Uele": 13, "Nord-Ubangi": 10, "Sud-Kivu": 3, "Sud-Ubangi": 2}
DON632_PROV_DEATHS = {"Ituri": 3946, "Nord-Kivu": 1972, "Haut-Uele": 246, "Tshopo": 38,
                      "Bas-Uele": 4, "Nord-Ubangi": 1, "Sud-Kivu": 1, "Sud-Ubangi": 1}
DON632_ITURI_SHARE_STATED = 0.664      # "accounting for 66.4% of all confirmed cases"
DON632_CRUDE_CFR_STATED = 0.495        # "The crude case fatality ratio was 49.5%"
# DON632's 21-day composition: Nord Kivu leads for the FIRST TIME.
DON632_21D_CASES = {"Nord-Kivu": 671, "Ituri": 576, "Haut-Uele": 85, "Tshopo": 21}
DON632_21D_NK_DEATH_SHARE = 0.574      # "accounted for 57.4% of newly reported deaths"
DON632_ACTIVE_ZONES = (44, 69)
DON632_CONTACTS_SEEN_21D = 0.81        # "average proportion of contacts seen daily ... 81%"
DON632_FU_WEEKLY_BAND = (0.79, 0.84)   # "ranging between 79 and 84% in the last eight weeks"
# ---- ECDC's "% of identified case contacts under follow-up in the affected provinces".
# A SURVEILLANCE INDICATOR, not a count.  TWELVE consecutive readings.
ECDC_CONTACT_FU = [("2026-10-30", 0.872), ("2026-11-03", 0.840), ("2026-11-05", 0.839),
                   ("2026-11-06", 0.827), ("2026-11-09", 0.698), ("2026-11-11", 0.797),
                   ("2026-11-12", 0.855), ("2026-11-13", 0.809), ("2026-11-16", 0.831),
                   ("2026-11-19", 0.816), ("2026-11-26", 0.851), ("2026-12-03", 0.812)]
ECDC_FU_POST_DIP = ["2026-11-11", "2026-11-12", "2026-11-13", "2026-11-16", "2026-11-19",
                    "2026-11-26", "2026-12-03"]
ECDC_FU_DIP_DATE = "2026-11-09"
# WHO's SEPARATELY DEFINED contact indicator, read from the DON series.  Context only.
# NOTE the definition changed at DON632 from a 14-day to a 21-day averaging window.
WHO_CONTACT_SEEN = [("DON619 2026-10-08", 0.804), ("DON622 2026-10-23", 0.797),
                    ("DON625 2026-11-06", 0.86), ("DON630 2026-11-20", 0.81),
                    ("DON632 2026-12-04 (21-day)", 0.81)]
WHO_FU_BY_PROVINCE = {"Bas-Uele": 1.00, "Nord-Ubangi": 0.99, "Haut-Uele": 0.86,
                      "Ituri": 0.86, "Nord-Kivu": 0.77, "Tshopo": 0.68,
                      "Sud-Ubangi": 0.63}
# ---- SECURITY (section 13).  Both are published COUNTS OF CONTACTS; only the RATIO is
# used.  WHO DG, third IHR EC, 2026-11-17: "more than 1000 contacts were lost to
# follow-up"; WHO DON622's national pool: "30 130 contacts ... under follow-up".
CONTACTS_LOST_SECURITY = 1000
CONTACTS_UNDER_FU_DON622 = 30130
WHO_VERIFIED_ATTACKS = 94              # WHO news release 2026-11-27.  Reported, never used.
# ---- WHO Rapid Risk Assessment v5 (2026-11-25, data cut-off 2026-11-08): "More than 80%
# of newly reported infections continue to be detected outside known contact lists."
RRA_V5_OUTSIDE_CONTACT_LISTS = 0.80
RRA_V5_CUTOFF = dt.date(2026, 11, 8)
F_CONTACT_ROUTE_PRIOR_SOURCE = 0.20           # X3, second IHR EC, 2026-08-28
# ---- WHO EPI-WIN BVD epidemiological update, webinar of 2026-11-12, data as of
# 2026-11-10 (slide "Trends in surveillance activities: improvement or maintained" and
# slide "Trends in community deaths").  PERCENTAGES, not counts.  *** NEW: READ FROM THE
# PRIMARY PDF. ***  Source: COUSP situation report, as the deck itself states.
EPIWIN_ASOF = dt.date(2026, 11, 10)
EPIWIN_ALERTS_INVESTIGATED_SEP = 0.80         # "~80% in September"
EPIWIN_ALERTS_INVESTIGATED_NOW = 1.00         # "~100% in recent weeks"
EPIWIN_VALIDATED_ALERTS_DEAD = 0.05           # "decreased to ~5% in epi week 45"
EPIWIN_TEST_POSITIVITY = 0.12                 # "decreased to 12% in epi week 45"
EPIWIN_COMMUNITY_DEATH_SHARE = 0.65           # "% of all deaths that are community deaths
#                                                stable at ~65%" (7 d to 2026-11-10)
EPIWIN_NEWCASE_COMMUNITY_DEATH = 0.30         # "% new confirmed cases classified as
#                                                community deaths stable ~30%"
EPIWIN_URL = ("https://cdn.who.int/media/docs/default-source/crs-crr/"
              "epi-win-bvd-epi-update-12-nov.pdf")
# ---- Section (15): DON ITEM-URL probe performed at this run's cutoff.  WHO's DON LISTING
# page returns no results, so item URLs are probed directly.  (status, is-this-outbreak).
DON_PROBE = {631: (200, False), 632: (200, True), 633: (404, False), 634: (404, False),
             635: (404, False), 636: (404, False), 637: (404, False), 638: (404, False),
             639: (404, False), 640: (404, False)}


def _deconv(anchor, series_end, provisional):
    """Import the VETTED estimator unmodified; override only its three date constants."""
    spec = importlib.util.spec_from_file_location("deconv_vetted", DECONV_SRC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.ANCHOR = anchor
    mod.SERIES_END = series_end
    mod.PROVISIONAL = tuple(provisional)
    return mod


def derive_anchor():
    """Re-derive anchor_date from the CSV TEXT, independently of the vetted loader."""
    best = None
    rows = 0
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if (r.get("nom") or "").strip() != "DRC" or not r.get("date"):
                continue
            rows += 1
            d = dt.date.fromisoformat(r["date"])
            if d > CUTOFF_DATE:
                continue
            c = (r.get("national_cumulative_confirmed_cases") or "").strip()
            dd = (r.get("national_cumulative_confirmed_deaths") or "").strip()
            if c or dd:
                if best is None or d > best:
                    best = d
    return best, rows


def missing_rows():
    """Dates inside the series span that carry NO row at all."""
    have = set()
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if r.get("date"):
                have.add(dt.date.fromisoformat(r["date"]))
    lo, hi = min(have), max(have)
    return [lo + dt.timedelta(days=i) for i in range((hi - lo).days + 1)
            if (lo + dt.timedelta(days=i)) not in have]


def build(verbose=True):
    def P(*a):
        if verbose:
            print(*a)

    out = {}
    meta = json.load(open(DRC_META))

    anchor_txt, n_rows = derive_anchor()
    out["anchor_from_text"] = anchor_txt
    out["csv_rows"] = n_rows

    # Mirror frontier: the newest date any AUTHORITATIVE GitHub-mirror column reaches.
    gh = {v["column"]: v["latest_date"] for v in meta["github"]["files"].values()}
    gh_dates = {k: dt.date.fromisoformat(v) for k, v in gh.items()}
    mirror_frontier = max(gh_dates.values())
    out["mirror_frontier"] = mirror_frontier
    out["gh_frontier_by_col"] = {k: v.isoformat() for k, v in gh_dates.items()}

    fb = meta.get("insp_fallback") or {}
    gapfb = meta.get("insp_gap_fallbacks") or []
    scrape_dates = sorted({e["date"] for e in gapfb if e.get("needed") and e.get("values")}
                          | ({fb["date"]} if fb.get("needed") and fb.get("values")
                             else set()))
    empty_fb = sorted({e["date"] for e in gapfb if e.get("needed") and not e.get("values")}
                      | ({fb["date"]} if fb.get("needed") and not fb.get("values")
                         else set()))
    out["scrape_dates"] = scrape_dates
    out["empty_fallbacks"] = empty_fb
    newest_scrape = max(scrape_dates) if scrape_dates else None
    out["newest_scrape_row"] = newest_scrape

    provisional = [dt.date.fromisoformat(x) for x in scrape_dates
                   if dt.date.fromisoformat(x) > mirror_frontier]
    out["provisional"] = [p.isoformat() for p in provisional]

    dv = _deconv(anchor_txt, anchor_txt, provisional)
    d = dv.load_drc(verbose=False)
    dates = d["dates"]
    ix = {dd: i for i, dd in enumerate(dates)}
    C, D, R, I = d["C"], d["D"], d["R"], d["I"]
    iso = d["I_obs"]
    ia = ix[anchor_txt]
    aC, aD = float(C[ia]), float(D[ia])
    out["anchor"] = anchor_txt
    out["aC"], out["aD"] = aC, aD
    out["aR"], out["aI"] = float(R[ia]), float(I[ia])

    P("=" * 86)
    P(f"EVIDENCE AUDIT  forecast_date {FORECAST_DATE}  cutoff {CUTOFF_DATE}")
    P("=" * 86)

    # ------------------------------------------------------------------ (1) provenance
    P("\n(1) PROVENANCE")
    P(f"    CSV rows for DRC: {n_rows};  anchor re-derived from the CSV TEXT: "
      f"{anchor_txt}")
    P(f"    GitHub-mirror frontier per indicator:")
    for k, v in sorted(out["gh_frontier_by_col"].items()):
        P(f"       {k:48s} {v}")
    gap_days = (anchor_txt - mirror_frontier).days
    out["frontier_gap_days"] = gap_days
    out["anchor_is_scrape"] = bool(anchor_txt.isoformat() in scrape_dates)
    P(f"    mirror frontier {mirror_frontier};  anchor is {gap_days} day(s) past it "
      f"-> anchor row is {'SCRAPE-supplied' if out['anchor_is_scrape'] else 'MIRROR-carried'}")
    P(f"    newest SitRep-grid SCRAPE row anywhere in the metadata: {newest_scrape}")
    P(f"    fallback entries that supplied NO values: {empty_fb}")
    if fb:
        P(f"    standing insp_fallback: date {fb.get('date')}  report n.{fb.get('report_number')}  "
          f"values {fb.get('values')}  missing {fb.get('missing_columns')}")
        out["insp_fallback_date"] = fb.get("date")
        out["insp_fallback_report"] = fb.get("report_number")
        out["insp_fallback_empty"] = not bool(fb.get("values"))
    miss = missing_rows()
    out["missing_rows"] = [m.isoformat() for m in miss]
    P(f"    dates inside the span carrying NO row at all ({len(miss)}): "
      f"{[m.isoformat() for m in miss]}")
    confl = meta.get("github_parser_conflicts", [])
    new_confl = [e["date"] for e in confl if e["date"] > "2026-11-06"]
    out["new_conflicts"] = new_confl
    out["conflict_dates"] = [e["date"] for e in confl]
    P(f"    mirror-vs-scrape conflicts on record: {out['conflict_dates']}")
    P(f"    conflicts AFTER 2026-11-06: {new_confl or 'NONE'}  -> "
      f"{(anchor_txt - dt.date(2026, 11, 6)).days} days without a new one")

    # --------------------------------------- (2) validate PREVIOUS runs' anchor rows
    P("\n(2) RETROSPECTIVE VALIDATION -- has any previously published row been revised?")
    prior_cols = {"C": PRIOR_RUN["C"], "D": PRIOR_RUN["D"], "R": PRIOR_RUN["R"],
                  "I": PRIOR_RUN["I"]}
    jp = ix[PRIOR_ANCHOR]
    now = {"C": float(C[jp]), "D": float(D[jp]), "R": float(R[jp]), "I": float(I[jp])}
    revised = {k: (prior_cols[k], now[k]) for k in prior_cols
               if abs(now[k] - prior_cols[k]) > 0.5}
    out["prior_anchor_revised"] = {k: v for k, v in revised.items()}
    P(f"    2026-12-01 run's anchor row ({PRIOR_ANCHOR}): published "
      f"{prior_cols}  now {{'C': {now['C']:.0f}, 'D': {now['D']:.0f}, "
      f"'R': {now['R']:.0f}, 'I': {now['I']:.0f}}}  -> "
      f"{'REVISED ' + str(revised) if revised else 'IDENTICAL in all four columns'}")
    spot = {dt.date(2026, 10, 31): (10467, 5103), dt.date(2026, 11, 7): (10920, 5323),
            dt.date(2026, 11, 14): (11376, 5568), dt.date(2026, 11, 20): (11762, 5775),
            dt.date(2026, 11, 21): (11821, 5810)}
    stable = True
    for dd, (cc, ddh) in sorted(spot.items()):
        j = ix[dd]
        ok = abs(C[j] - cc) < 0.5 and abs(D[j] - ddh) < 0.5
        stable &= ok
        P(f"    {dd}: published {cc}/{ddh}  now {C[j]:.0f}/{D[j]:.0f}  -> "
          f"{'unchanged' if ok else 'CHANGED'}")
    out["prior_anchors_stable"] = bool(stable and not revised)
    # Every day between the previous anchor and this one: mirror-carried or scraped?
    span = [(PRIOR_ANCHOR + dt.timedelta(days=i)).isoformat()
            for i in range(1, (anchor_txt - PRIOR_ANCHOR).days + 1)]
    out["new_days"] = span
    out["new_days_scraped"] = [s for s in span if s in scrape_dates]
    P(f"    new days since the previous anchor: {span}")
    P(f"       of which SCRAPE-supplied: {out['new_days_scraped'] or 'NONE'}")

    # ---------------------------------------------------------------- (3) the anchor
    P("\n(3) THE ANCHOR")
    P(f"    anchor_date = {anchor_txt}   confirmed cases {aC:.0f}   confirmed deaths "
      f"{aD:.0f}   recovered {R[ia]:.0f}   in isolation {I[ia]:.0f}")
    out["crude_cfr"] = aD / aC
    out["resolved_share"] = (aD + float(R[ia])) / aC
    out["d_over_resolved"] = aD / (aD + float(R[ia]))
    P(f"    crude CFR {aD / aC:.4f}  [prior run {PRIOR_RUN['crude_cfr']:.4f}]   "
      f"outcome-resolved (D+R)/C {out['resolved_share']:.4f}   D/(D+R) "
      f"{out['d_over_resolved']:.4f}")
    rates = {}
    for k in (7, 14, 21, 28):
        j = ix[anchor_txt - dt.timedelta(days=k)]
        dC_, dD_ = float(C[ia] - C[j]), float(D[ia] - D[j])
        rates[k] = {"dC": dC_, "dD": dD_, "inc_cfr": dD_ / dC_,
                    "case_rate": dC_ / k, "death_rate": dD_ / k}
        P(f"    last {k:2d} d: dC={dC_:6.0f} dD={dD_:6.0f}  incremental CFR "
          f"{dD_ / dC_:.4f}   rates {dC_ / k:5.1f} cases/d, {dD_ / k:5.1f} deaths/d")
    out["rates"] = rates
    out["case_rate7"] = rates[7]["case_rate"]
    out["death_rate7"] = rates[7]["death_rate"]

    # --------------------------------------- (4) p_obs: delay-adjusted CFR (M1 / B1)
    P("\n(4) SIGNAL D1 INPUT -- p_obs, the delay-adjusted CFR among ASCERTAINED cases")
    ci = dv.incidence(C)
    di = dv.incidence(D)
    ri = dv.incidence(R)
    cia, dia = ci[: ia + 1], di[: ia + 1]
    f_death = dv.disc_gamma(4.2, 6.4)     # B1: hospitalisation -> death
    f_rec = dv.disc_gamma(11.8, 6.1)      # B1: hospitalisation -> discharge
    p_obs = float(dv.nishiura_cfr(aC, aD, cia, f_death))
    uT = float(dv.u_factor(cia, f_death))
    out["p_obs"], out["u_T"] = p_obs, uT
    P(f"    Nishiura (M1), u_T = {uT:.4f}                          -> {p_obs:.4f}")
    p_prior = float(dv.nishiura_cfr(C[jp], D[jp], ci[: jp + 1], f_death))
    out["p_obs_at_prior_anchor"] = p_prior
    P(f"    same estimator at last run's anchor {PRIOR_ANCHOR}       -> {p_prior:.4f}"
      f"   [the 2026-12-01 run published {PRIOR_RUN['p_obs']:.4f}]")
    th, ka = dv.joint_poisson_mle(cia, dia, ri[: ia + 1], f_death, f_rec)
    out["kappa"], out["theta_joint"] = ka, th
    P(f"    joint deaths+recoveries Poisson MLE (kappa_hat={ka:.4f})   -> {th:.4f}"
      f"   [prior kappa_hat {PRIOR_RUN['kappa']:.4f}]")
    P("    expanding-window cCFR (plateau or drift?):")
    exp_win = []
    for s in ("2026-11-16", "2026-11-18", "2026-11-20", "2026-11-22", "2026-11-24",
              "2026-11-26", "2026-11-28", "2026-11-29", "2026-11-30", "2026-12-01",
              "2026-12-02", "2026-12-03", "2026-12-04", "2026-12-05"):
        j = ix[dt.date.fromisoformat(s)]
        v = float(dv.nishiura_cfr(C[j], D[j], ci[: j + 1], f_death))
        exp_win.append((s, v))
        P(f"       {s}  {v:.4f}")
    out["expanding"] = exp_win
    recent = [v for s, v in exp_win if s >= "2026-11-29"]
    out["expanding_recent_range"] = (min(recent), max(recent))
    P(f"    range over the last seven readings (2026-11-29 ..): "
      f"{min(recent):.4f} - {max(recent):.4f}  (span {max(recent) - min(recent):.4f})"
      f"   [prior run's seven-reading span 0.0016]")
    P("    delay-pmf sensitivity:")
    dsens = {}
    for lbl, (mn, sd) in (("fast 2.5/4.0", (2.5, 4.0)), ("central 4.2/6.4", (4.2, 6.4)),
                          ("onset-basis 7.5/6.8", (7.5, 6.8)), ("slow 9.0/5.0", (9.0, 5.0))):
        v = float(dv.nishiura_cfr(aC, aD, cia, dv.disc_gamma(mn, sd)))
        dsens[lbl] = v
        P(f"       {lbl:22s} {v:.4f}")
    for phi in (0.2, 0.35, 0.5):
        fm = (1 - phi) * f_death + phi * dv.disc_gamma(0.8, 1.0)
        v = float(dv.nishiura_cfr(aC, aD, cia, fm))
        dsens[f"post-mortem phi={phi}"] = v
        P(f"       post-mortem mixture phi={phi:<4}  {v:.4f}")
    out["delay_sens"] = dsens
    P("    free-delay Poisson back-calculation (theta; is the delay IDENTIFIED?):")
    bc = {}
    for lbl, s in (("full series", None), ("mature (06-13)", "2026-06-13"),
                   ("12 wk (08-15)", "2026-08-15"), ("9 wk (09-05)", "2026-09-05"),
                   ("7 wk (10-05)", "2026-10-05"), ("5 wk (10-19)", "2026-10-19"),
                   ("4 wk (10-26)", "2026-10-26"), ("3 wk (11-02)", "2026-11-02")):
        st = 0 if s is None else ix[dt.date.fromisoformat(s)]
        t, sd_ = dv.backcalc_free_delay(cia, dia, st, lbl, quiet=not verbose)
        bc[lbl] = (t, sd_)
    out["backcalc"] = bc
    thetas = [t for t, _ in bc.values()]
    out["theta_range"] = (min(thetas), max(thetas))
    out["backcalc_identified"] = sum(1 for _, s_ in bc.values() if s_ < 29.0)
    P(f"    theta range across the eight windows: {min(thetas):.3f} - {max(thetas):.3f}"
      f"   (prior run {PRIOR_RUN['theta_range'][0]:.3f} - "
      f"{PRIOR_RUN['theta_range'][1]:.3f});  identified in "
      f"{out['backcalc_identified']} of 8")

    # -------------------------------------------------- (5) 4-week windows (M4 -> D1b)
    conv_a = np.convolve(cia, f_death)[: ia + 1]
    WIN = dv.windows(cia, dia, conv_a, dates, ia)
    out["W_wt"] = np.array([w[2] for w in WIN])
    out["W_pobs"] = np.array([w[4] for w in WIN])
    out["WIN"] = WIN
    P("\n(5) SIGNAL D1b INPUT -- the same identity per 4-week window (M4)")
    for (a, b, dC_, dD_, pw) in WIN:
        P(f"    {a} .. {b}   dC={dC_:6.0f}  dD={dD_:6.0f}  raw {dD_ / dC_:.3f}   "
          f"p_obs,w = {pw:.4f}")
    out["win_coverage"] = float(out["W_wt"].sum() / aC)
    P(f"    grid covers {out['W_wt'].sum():.0f} of {aC:.0f} cases "
      f"({100 * out['win_coverage']:.1f}%)")

    # ------------------------------ (6) is the observed movement REAL? (M7 Nyenswah)
    P("\n(6) M7 MULTI-STREAM TEST -- is the ledger's movement real, or is ascertainment "
      "moving?")

    def rate(X, j, w=7):
        return float((X[j] - X[j - w]) / w)

    j0 = ix[anchor_txt - dt.timedelta(days=14)]
    streams = {}
    for nm, X in (("confirmed cases/day", C), ("confirmed deaths/day", D),
                  ("recoveries/day", R)):
        a0, a1 = rate(X, j0), rate(X, ia)
        streams[nm] = (a0, a1, (a1 - a0) / a0 if a0 else float("nan"))
        P(f"    {nm:24s} {a0:7.1f} -> {a1:7.1f}   "
          f"{100 * (a1 - a0) / a0:+6.1f}%")
    iso0, iso1 = float(I[j0]), float(I[ia])
    streams["isolation census"] = (iso0, iso1, (iso1 - iso0) / iso0)
    P(f"    {'isolation census':24s} {iso0:7.0f} -> {iso1:7.0f}   "
      f"{100 * (iso1 - iso0) / iso0:+6.1f}%")
    out["m7"] = streams
    out["inc_cfr7"] = rates[7]["inc_cfr"]
    P(f"    incremental CFR (7 d) {PRIOR_RUN['inc_cfr7']:.4f} -> "
      f"{rates[7]['inc_cfr']:.4f};  delay-adjusted p_obs "
      f"{PRIOR_RUN['p_obs']:.4f} -> {p_obs:.4f}  "
      f"({p_obs - PRIOR_RUN['p_obs']:+.4f})")
    P("    READING: the two incidence streams DIVERGED this week (cases down, deaths up)")
    P("    -- the classic signature of a case curve that has turned over while the death")
    P("    curve still lags it.  The M1 correction absorbs part of that, which is why")
    P("    p_obs moves far less than the raw incremental CFR.")

    # --------------------------- (7) in-transit (backfill) pool, for the D6 adjustment
    P("\n(7) IN-TRANSIT POOL (the LATE-REPORTING object, used ONLY to translate D6)")
    trans = {}
    for w in (7, 10, 14):
        trans[w] = float(rates[7]["case_rate"] * w / aC)
        P(f"    {w:2d} d of confirmations at the anchor rate "
          f"({rates[7]['case_rate']:.1f}/day) = {100 * trans[w]:.1f}% of the confirmed "
          f"total")
    out["transit"] = trans

    # ------------------------------------------ (8) dark indicators / the left funnel
    P("\n(8) THE LEFT-HAND FUNNEL -- can 'suspected cases never tested' be assessed?")
    dark = {}
    with open(DRC_CSV) as fh:
        rows = [r for r in csv.DictReader(fh) if (r.get("nom") or "").strip() == "DRC"]
    for col in ("national_cumulative_suspected_cases",
                "national_cumulative_suspected_deaths",
                "national_suspected_cases_under_investigation"):
        last = None
        for r in rows:
            v = (r.get(col) or "").strip()
            if v:
                last = (r["date"], v)
        if last:
            age = (anchor_txt - dt.date.fromisoformat(last[0])).days
            dark[col] = {"last_date": last[0], "last_value": last[1], "age_days": age}
            P(f"    {col:46s} last {last[1]:>7s} on {last[0]}  ({age} days dark)")
    out["dark"] = dark
    out["left_funnel_assessable"] = False
    P("    -> 'suspected cases never tested' CANNOT be assessed from the repository.")

    # -------------------------- (9) the death-location cross-walk and the build of `s`
    P("\n(9) SIGNAL D2 INPUT -- the out-of-treatment-centre share of CONFIRMED deaths")

    def d_at(day):
        return float(D[ix[day]])

    walk = {}
    # ---- AFRO15: a 7-day window ending 2026-08-23.  CROSS-WALK its denominator.
    af_end, af_start = AFRO15_ASOF, AFRO15_ASOF - dt.timedelta(days=AFRO15_WINDOW_DAYS)
    af_inc = d_at(af_end) - d_at(af_start)
    walk["AFRO15"] = {"claimed_total": AFRO15_TOTAL, "repo_increment": af_inc,
                      "window": (af_start + dt.timedelta(days=1), af_end),
                      "matching_dates": bool(abs(af_inc - AFRO15_TOTAL) < 0.5)}
    P(f"    AFRO sitrep 15 claims {AFRO15_TOTAL} confirmed deaths in the 7 days to "
      f"{af_end}; the ledger's own increment D({af_end}) - D({af_start}) = "
      f"{af_inc:.0f}  -> {'EXACT' if walk['AFRO15']['matching_dates'] else 'DIFFERS'}")
    # ---- the four DONs
    for tag, asof, prev, total in (("DON619", DON619_ASOF, None, DON619_TOTAL),
                                   ("DON622", DON622_ASOF, DON619_ASOF, DON622_TOTAL),
                                   ("DON625", DON625_ASOF, DON625_WINDOW_START_PREV,
                                    DON625_TOTAL),
                                   ("DON630", DON630_ASOF, DON630_WINDOW_START_PREV,
                                    DON630_TOTAL)):
        d_end = d_at(asof)
        if prev is None:
            implied = d_end - total
            walk[tag] = {"D_end": d_end, "implied_start": implied,
                         "claimed_total": total, "repo_increment": total,
                         "matching_dates": bool(
                             any(abs(d_at(dates[k]) - implied) < 0.5
                                 for k in range(ix[dt.date(2026, 9, 20)],
                                                ix[dt.date(2026, 9, 28)] + 1)))}
            P(f"    {tag}: D({asof}) = {d_end:.0f}; {d_end:.0f} - {total} = "
              f"{implied:.0f}  -> a ledger date carries exactly that: "
              f"{walk[tag]['matching_dates']}")
        else:
            inc = d_end - d_at(prev)
            walk[tag] = {"D_end": d_end, "repo_increment": inc,
                         "claimed_total": total,
                         "matching_dates": bool(abs(inc - total) < 0.5)}
            P(f"    {tag}: ledger increment over its stated window = {inc:.0f} against "
              f"the report's {total}  -> difference {inc - total:+.0f}")
    out["don_walk"] = {k: {kk: (vv if not isinstance(vv, tuple) else [str(x) for x in vv])
                           for kk, vv in v.items()} for k, v in walk.items()}
    out["afro15_exact"] = walk["AFRO15"]["matching_dates"]
    out["don_walk_exact"] = bool(walk["DON619"]["matching_dates"]
                                 and walk["DON622"]["matching_dates"])
    out["don_walk_near"] = bool(
        all(abs(walk[t]["repo_increment"] - walk[t]["claimed_total"]) <= 3
            for t in ("DON625", "DON630")))

    s_afro = AFRO15_COMMUNITY / af_inc if walk["AFRO15"]["matching_dates"] \
        else AFRO15_COMMUNITY / AFRO15_TOTAL
    s_619 = DON619_COMMUNITY / DON619_TOTAL
    s_622 = DON622_COMMUNITY / DON622_TOTAL
    inc_625 = walk["DON625"]["repo_increment"]
    s_625 = DON625_COMMUNITY / inc_625
    overlap_deaths = d_at(DON625_ASOF) - d_at(DON630_WINDOW_START_PREV)
    overlap_comm = overlap_deaths * s_625
    resid_deaths = d_at(DON630_ASOF) - d_at(DON625_ASOF)
    resid_comm = DON630_COMMUNITY - overlap_comm
    s_630_resid = resid_comm / resid_deaths
    P(f"\n    DECONVOLUTION of DON630 against the overlapping DON625 window:")
    P(f"       DON625 window: ledger {inc_625:.0f} deaths, {DON625_COMMUNITY} in "
      f"communities -> share {s_625:.5f}")
    P(f"       overlap {DON630_WINDOW_START_PREV}+1 .. {DON625_ASOF}: "
      f"{overlap_deaths:.0f} deaths; community at DON625's share = {overlap_comm:.1f}")
    P(f"       residual {DON625_ASOF}+1 .. {DON630_ASOF}: {resid_deaths:.0f} deaths, "
      f"{resid_comm:.1f} in communities -> DERIVED share {s_630_resid:.5f}")
    out["s_afro15"] = float(s_afro)
    out["s_619"], out["s_622"] = s_619, s_622
    out["s_625"], out["s_630_resid"] = float(s_625), float(s_630_resid)
    out["s_s1"] = S1_SHARE
    out["overlap_deaths"] = float(overlap_deaths)
    out["resid_deaths"] = float(resid_deaths)

    # The late-August LEVEL is now measured TWICE, two days apart, by two independent
    # sources with the same definition (confirmed deaths outside a BVD treatment
    # facility).  This replaces the single MMWR snapshot the build used for 15 weeks.
    out["s_late_aug_readings"] = [("S1 MMWR, as of 2026-08-21", S1_SHARE),
                                  (f"AFRO15, 7 d to {AFRO15_ASOF}", float(s_afro))]
    out["s_late_aug_base"] = float(0.5 * (S1_SHARE + s_afro))
    P(f"\n    the late-August LEVEL, now measured TWICE: S1 {S1_SHARE:.5f} "
      f"(as of {S1_ASOF}) and AFRO15 {s_afro:.5f} (7 d to {AFRO15_ASOF})")
    P(f"    -> two-source mean = {out['s_late_aug_base']:.5f}   "
      f"[the 2026-12-01 run used S1 alone, 0.59000]")

    d_af_start = d_at(af_start)         # D(2026-08-16)
    d_af_end = d_at(af_end)             # D(2026-08-23)
    d_619_start = walk["DON619"]["implied_start"]
    d_619_end = walk["DON619"]["D_end"]
    d_622_end = walk["DON622"]["D_end"]
    d_625_end = walk["DON625"]["D_end"]
    d_630_end = walk["DON630"]["D_end"]
    out["s_weights"] = {
        "pre": float(d_af_start),                     # start .. 2026-08-16
        "afro15": float(d_af_end - d_af_start),       # 2026-08-17 .. 2026-08-23
        "gap": float(d_619_start - d_af_end),         # 2026-08-24 .. 2026-09-24
        "don619": float(d_619_end - d_619_start),     # 2026-09-25 .. 2026-10-06
        "don622": float(d_622_end - d_619_end),       # 2026-10-07 .. 2026-10-20
        "don625": float(d_625_end - d_622_end),       # 2026-10-21 .. 2026-11-03
        "don630": float(d_630_end - d_625_end),       # 2026-11-04 .. 2026-11-17
        "tail": float(aD - d_630_end),                # 2026-11-18 .. anchor
    }
    out["s_weight_check"] = float(sum(out["s_weights"].values()))
    P(f"\n    segment weights (confirmed-death increments read off the ledger):")
    for k, v in out["s_weights"].items():
        P(f"       {k:8s} {v:7.0f}")
    P(f"       TOTAL    {out['s_weight_check']:7.0f}  against the anchor's {aD:.0f}  "
      f"(difference {out['s_weight_check'] - aD:+.0f})")
    unmeas = out["s_weights"]["gap"] + out["s_weights"]["tail"]
    out["s_unmeasured_frac"] = float(unmeas / aD)
    out["s_derived_frac"] = float(out["s_weights"]["don630"] / aD)
    out["s_measured_frac"] = float((out["s_weights"]["afro15"] + out["s_weights"]["don619"]
                                    + out["s_weights"]["don622"]
                                    + out["s_weights"]["don625"]) / aD)
    out["s_extrapolated_frac"] = float(out["s_weights"]["pre"] / aD)
    P(f"    DIRECTLY MEASURED segments: {100 * out['s_measured_frac']:.1f}% of deaths "
      f"(was 22.5% last run: the AFRO15 window is new)")
    P(f"    DERIVED (deconvolved):      {100 * out['s_derived_frac']:.1f}%")
    P(f"    INTERPOLATED (gap, now bracketed by MEASUREMENTS at BOTH ends): "
      f"{100 * out['s_weights']['gap'] / aD:.1f}%")
    P(f"    EXTRAPOLATED (pre-window, base now a TWO-source mean): "
      f"{100 * out['s_extrapolated_frac']:.1f}%")
    P(f"    CARRIED (tail):             {100 * out['s_weights']['tail'] / aD:.1f}%")
    P(f"    'unmeasured' on the prior run's definition (gap + tail) = "
      f"{100 * out['s_unmeasured_frac']:.1f}%   [prior run "
      f"{100 * PRIOR_RUN['s_unmeasured_frac']:.1f}%]")
    out["don_staleness_days"] = (anchor_txt - DON630_ASOF).days
    out["tail_days"] = out["don_staleness_days"]
    P(f"    staleness of the newest MEASURED death-location share (DON630, "
      f"{DON630_ASOF}): {out['don_staleness_days']} d  [prior run 12 d]")
    P(f"    *** DON632 (2026-12-04, data to {DON632_ROW_ASOF}) publishes NO "
      f"community-vs-treatment-centre split, which is why the tail grew. ***")

    # ---- EPI-WIN's independent current-period reading, as a CHECK on DON630's residual
    out["epiwin_community_share"] = EPIWIN_COMMUNITY_DEATH_SHARE
    out["epiwin_vs_don630_gap"] = float(EPIWIN_COMMUNITY_DEATH_SHARE - s_630_resid)
    P(f"    CHECK: WHO EPI-WIN (data to {EPIWIN_ASOF}) labels the current-period "
      f"community-death share '~{100 * EPIWIN_COMMUNITY_DEATH_SHARE:.0f}%' against "
      f"DON630's deconvolved {100 * s_630_resid:.1f}% for 2026-11-04..11-17 -- a gap of "
      f"{100 * out['epiwin_vs_don630_gap']:+.1f} pp.  A chart LABEL with no "
      f"numerator/denominator and a possibly wider death denominator; it CORROBORATES "
      f"the level and restrains the sd cut, but enters no arithmetic.")

    # ===== (9b) THE CARRIED-FORWARD RULE: a STANDING, already-settled validation =====
    P("\n(9b) THE CARRIED-FORWARD RULE FOR THE UNMEASURED TAIL")
    carried = PRIOR_RUN["carried_tail_share"]
    out["prior_carried_share"] = float(carried)
    out["prior_tail_measured_share"] = float(PRIOR_RUN["carried_tail_scored"])
    out["prior_tail_deaths"] = float(PRIOR_RUN["carried_tail_deaths"])
    P(f"    settled on 2026-11-24: the 2026-11-17 run carried DON622's {carried:.5f} "
      f"across {PRIOR_RUN['carried_tail_deaths']:.0f} deaths; the two reports that then "
      f"arrived measured that ground at {PRIOR_RUN['carried_tail_scored']:.5f} -- error "
      f"{PRIOR_RUN['carried_tail_scored'] - carried:+.5f} "
      f"({100 * abs(PRIOR_RUN['carried_tail_scored'] - carried) / carried:.2f}% "
      f"relative).  A PERMANENT fact about the rule; not re-earned.")
    P(f"    Applied again here to a tail of {out['s_weights']['tail']:.0f} deaths over "
      f"{out['tail_days']} days ({100 * out['s_weights']['tail'] / aD:.1f}% of the "
      f"cumulative total) -- 1.6x last run's 404.")

    # ================= (10) the 2026-10-30 harmonisation event -- does it recur? ======
    P("\n(10) THE 2026-10-30 HARMONISATION EVENT")
    day30 = dt.date(2026, 10, 30)
    carried_d30 = d["D_obs"].get(day30)
    claimed_d30 = None
    for e in confl:
        if e["date"] == "2026-10-30":
            for df in e["differences"]:
                if df["column"] == "national_cumulative_confirmed_deaths":
                    claimed_d30 = df["parser_value"]
    gap314 = (float(claimed_d30) - float(carried_d30)
              if (claimed_d30 is not None and carried_d30 is not None) else None)
    P(f"    repository carries D(2026-10-30) = "
      f"{'(blank)' if carried_d30 is None else f'{carried_d30:.0f}'}; metadata records "
      f"the rejected scrape claim {claimed_d30}")
    if gap314 is not None:
        P(f"    rejected minus carried = {gap314:.0f}  (= ECDC's stated 314: "
          f"{abs(gap314 - 314) < 0.5})")
    out["anomaly_1030"] = {"carried_D": carried_d30, "harmonisation_gap": gap314,
                           "equals_ecdc_314": bool(gap314 is not None
                                                   and abs(gap314 - 314) < 0.5),
                           "repeated": bool(new_confl)}

    # ======= (11) external corroboration of the repository (NO count is imported) =====
    P("\n(11) EXTERNAL CORROBORATION of the repository's own rows (no count is imported)")
    j_ecdc = ix[ECDC_ASOF]
    got = {"C": float(C[j_ecdc]), "D": float(D[j_ecdc]), "R": float(R[j_ecdc]),
           "I": float(I[j_ecdc])}
    agree = {}
    for k, v in ECDC_CLAIMS.items():
        agree[k] = bool(abs(got[k] - v) < 0.5)
        P(f"    ECDC (update 2026-12-03, data to {ECDC_ASOF}) {k}: repository "
          f"{got[k]:.0f} vs stated {v}  -> {'MATCH' if agree[k] else 'DIFFERS'}")
    out["ecdc_agree"] = agree
    out["ecdc_all_four_match"] = bool(all(agree.values()))
    out["ecdc_lag_days"] = (anchor_txt - ECDC_ASOF).days
    j_don = ix[DON632_ROW_ASOF]
    gotd = {"C": float(C[j_don]), "D": float(D[j_don]), "R": float(R[j_don]),
            "I": float(I[j_don])}
    agreed = {}
    for k, v in DON632_ROW_CLAIMS.items():
        agreed[k] = bool(abs(gotd[k] - v) < 0.5)
        P(f"    WHO DON632 (published 2026-12-04, data to {DON632_ROW_ASOF}) {k}: "
          f"repository {gotd[k]:.0f} vs stated {v}  -> "
          f"{'MATCH' if agreed[k] else 'DIFFERS'}")
    out["don632_agree"] = agreed
    out["don632_all_four_match"] = bool(all(agreed.values()))
    out["don632_lag_days"] = (anchor_txt - DON632_ROW_ASOF).days
    P(f"    DON632's stated crude CFR {DON632_CRUDE_CFR_STATED:.3f} against the "
      f"repository's own {D[j_don] / C[j_don]:.4f} at that row")
    j_x1 = ix[X1_CUTOFF]
    out["C_at_x1_cutoff"] = float(C[j_x1])
    out["x1_denominator_matches"] = bool(abs(C[j_x1] - X1_CLAIMED_CONFIRMED) < 0.5)
    out["x1_cutoff"] = X1_CUTOFF.isoformat()
    out["x1_vintage_lag_days"] = (anchor_txt - X1_CUTOFF).days
    P(f"    X1 (epiforecasts) states {X1_CLAIMED_CONFIRMED} confirmed by {X1_CUTOFF}; "
      f"repository {C[j_x1]:.0f}  -> "
      f"{'MATCH' if out['x1_denominator_matches'] else 'DIFFERS'}   (vintage lag "
      f"{out['x1_vintage_lag_days']} d  [prior run 5 d])")
    # provincial splits must sum to the ledger row
    out["ecdc_prov_sum_cases"] = sum(ECDC_PROV_CASES.values())
    out["ecdc_prov_sum_deaths"] = sum(ECDC_PROV_DEATHS.values())
    out["don632_prov_sum_cases"] = sum(DON632_PROV_CASES.values())
    out["don632_prov_sum_deaths"] = sum(DON632_PROV_DEATHS.values())
    out["prov_split_consistent"] = bool(
        out["ecdc_prov_sum_cases"] == ECDC_CLAIMS["C"]
        and out["ecdc_prov_sum_deaths"] == ECDC_CLAIMS["D"]
        and out["don632_prov_sum_cases"] == DON632_ROW_CLAIMS["C"]
        and out["don632_prov_sum_deaths"] == DON632_ROW_CLAIMS["D"])
    P(f"    provincial splits sum to the stated row: ECDC "
      f"{out['ecdc_prov_sum_cases']}/{out['ecdc_prov_sum_deaths']}, DON632 "
      f"{out['don632_prov_sum_cases']}/{out['don632_prov_sum_deaths']}  -> "
      f"{out['prov_split_consistent']}")
    out["n_external_rows_matched"] = int(out["ecdc_all_four_match"]) \
        + int(out["don632_all_four_match"]) + int(out["x1_denominator_matches"])
    P(f"    -> {out['n_external_rows_matched']} independent external sources each match a "
      f"DIFFERENT ledger row exactly; the closest sits "
      f"{out['x1_vintage_lag_days']} day behind the anchor.")

    # ================== (12) surveillance indicators and geographic composition =======
    P("\n(12) SURVEILLANCE INDICATORS AND GEOGRAPHIC COMPOSITION")
    fu = [(s, v) for s, v in ECDC_CONTACT_FU]
    out["contact_fu"] = fu
    vals = np.array([v for _, v in fu])
    dipv = dict(fu)[ECDC_FU_DIP_DATE]
    others = np.array([v for s, v in fu if s != ECDC_FU_DIP_DATE])
    out["dip_z"] = float((dipv - others.mean()) / others.std(ddof=1))
    post = [dict(fu)[s] for s in ECDC_FU_POST_DIP]
    out["contact_fu_post_dip"] = post
    out["contact_fu_now"] = float(np.mean(post))
    out["contact_fu_ratio"] = float(np.mean(post) / fu[0][1])
    P(f"    ECDC contact follow-up, {len(fu)} readings: "
      f"{[f'{100 * v:.1f}' for _, v in fu]}")
    P(f"    the {ECDC_FU_DIP_DATE} reading sits {out['dip_z']:+.2f} sd below the mean of "
      f"the other {len(others)}")
    P(f"    robust level = mean of the {len(post)} POST-DIP readings = "
      f"{100 * out['contact_fu_now']:.2f}%  [prior run 82.65%]   ratio to the "
      f"2026-10-30 baseline {out['contact_fu_ratio']:.5f}  [prior run "
      f"{PRIOR_RUN['legA_fu_ratio']:.5f}]")
    P(f"    WHO's separately defined series: {WHO_CONTACT_SEEN}")
    P(f"    DON630 provincial follow-up: {WHO_FU_BY_PROVINCE}")
    out["who_contact_seen"] = WHO_CONTACT_SEEN
    out["who_fu_by_province"] = WHO_FU_BY_PROVINCE
    tot_c = sum(DON632_PROV_CASES.values())
    out["ituri_case_share"] = DON632_PROV_CASES["Ituri"] / tot_c
    out["nk_case_share"] = DON632_PROV_CASES["Nord-Kivu"] / tot_c
    P(f"    cumulative case composition (DON632): Ituri "
      f"{100 * out['ituri_case_share']:.2f}% [prior run "
      f"{100 * PRIOR_RUN['ituri_case_share']:.2f}%], Nord-Kivu "
      f"{100 * out['nk_case_share']:.2f}%")
    out["nk_leads_21d"] = bool(DON632_21D_CASES["Nord-Kivu"] > DON632_21D_CASES["Ituri"])
    out["nk_21d_death_share"] = DON632_21D_NK_DEATH_SHARE
    P(f"    *** 21-day composition (DON632): Nord-Kivu {DON632_21D_CASES['Nord-Kivu']} "
      f"cases vs Ituri {DON632_21D_CASES['Ituri']} -- Nord-Kivu LEADS FOR THE FIRST "
      f"TIME -- and takes {100 * DON632_21D_NK_DEATH_SHARE:.1f}% of newly reported "
      f"deaths.  Nord-Kivu has the WORST contact follow-up of the four big provinces "
      f"({100 * WHO_FU_BY_PROVINCE['Nord-Kivu']:.0f}% vs Ituri's "
      f"{100 * WHO_FU_BY_PROVINCE['Ituri']:.0f}%), and DON632 names it as the lowest "
      f"performer. ***")
    out["health_zones"] = ECDC_HEALTH_ZONES
    out["active_zones"] = DON632_ACTIVE_ZONES
    P(f"    health zones affected {ECDC_HEALTH_ZONES[0]} of {ECDC_HEALTH_ZONES[1]}; "
      f"actively transmitting {DON632_ACTIVE_ZONES[0]} of {DON632_ACTIVE_ZONES[1]}")

    # ---- the alert pipeline: the FIRST re-measurement since S1 (2026-08-21)
    out["epiwin"] = {
        "asof": EPIWIN_ASOF.isoformat(),
        "alerts_investigated_sep": EPIWIN_ALERTS_INVESTIGATED_SEP,
        "alerts_investigated_now": EPIWIN_ALERTS_INVESTIGATED_NOW,
        "validated_alerts_dead": EPIWIN_VALIDATED_ALERTS_DEAD,
        "test_positivity": EPIWIN_TEST_POSITIVITY,
        "community_death_share": EPIWIN_COMMUNITY_DEATH_SHARE,
        "newcase_community_death": EPIWIN_NEWCASE_COMMUNITY_DEATH,
    }
    out["alert_pipeline_staleness_days"] = (anchor_txt - EPIWIN_ASOF).days
    out["s1_staleness_days"] = (anchor_txt - S1_ASOF).days
    P(f"\n    ALERT PIPELINE -- first re-measurement since S1 ({S1_ASOF}, now "
      f"{out['s1_staleness_days']} days old).  WHO EPI-WIN, data as of {EPIWIN_ASOF} "
      f"({out['alert_pipeline_staleness_days']} d before the anchor):")
    P(f"       % of alerts investigated: ~{100 * EPIWIN_ALERTS_INVESTIGATED_SEP:.0f}% in "
      f"September -> ~{100 * EPIWIN_ALERTS_INVESTIGATED_NOW:.0f}% in recent weeks")
    P(f"       % of validated alerts detected as DEATHS: down to "
      f"~{100 * EPIWIN_VALIDATED_ALERTS_DEAD:.0f}% in epi week 45  (fewer alerts arrive "
      f"already dead -> earlier detection)")
    P(f"       test positivity among all new samples: down to "
      f"{100 * EPIWIN_TEST_POSITIVITY:.0f}% in epi week 45  (more specimens per true "
      f"case -> wider testing)")
    P(f"       NOTE: this measures alert INVESTIGATION, not laboratory CONFIRMATION.  "
      f"S1's '72% of validated alerts laboratory-tested' is still the only reading of "
      f"the testing step and is {out['s1_staleness_days']} days old.")

    # ------------------------------------------- (13) security, access, funnel pressure
    P("\n(13) SECURITY, ACCESS AND FUNNEL PRESSURE")
    out["security_contacts_lost_frac"] = CONTACTS_LOST_SECURITY / CONTACTS_UNDER_FU_DON622
    out["who_verified_attacks"] = WHO_VERIFIED_ATTACKS
    P(f"    contacts lost to follow-up / national contact pool = "
      f"{CONTACTS_LOST_SECURITY}/{CONTACTS_UNDER_FU_DON622} = "
      f"{out['security_contacts_lost_frac']:.5f}  (a CONTACT-pool share, the only "
      f"security quantity with a denominator)")
    P(f"    WHO-verified attacks on health care in DRC: {WHO_VERIFIED_ATTACKS} "
      f"(a count of ATTACKS; no case or death denominator -> reported, never used)")
    out["f_contact_route_remeasured"] = RRA_V5_OUTSIDE_CONTACT_LISTS
    out["f_contact_route_staleness_days"] = (anchor_txt - RRA_V5_CUTOFF).days
    P(f"    contact-ROUTE detection share: WHO RRA v5 (cut-off {RRA_V5_CUTOFF}) says "
      f">{100 * RRA_V5_OUTSIDE_CONTACT_LISTS:.0f}% of newly reported infections are "
      f"detected OUTSIDE contact lists, i.e. <= "
      f"{100 * (1 - RRA_V5_OUTSIDE_CONTACT_LISTS):.0f}% through the contact route -- "
      f"the value in use ({F_CONTACT_ROUTE_PRIOR_SOURCE:.2f}), now "
      f"{out['f_contact_route_staleness_days']} d stale")
    iso_recent = [float(I[ix[anchor_txt - dt.timedelta(days=k)]])
                  for k in range(16, -1, -1)]
    out["iso_recent"] = iso_recent
    out["iso_peak"] = float(max(iso_recent))
    out["iso_drawdown"] = float((max(iso_recent) - iso_recent[-1]) / max(iso_recent))
    funnel = []
    for k in range(16, -1, -1):
        j = ix[anchor_txt - dt.timedelta(days=k)]
        r7 = float((C[j] - C[j - 7]) / 7)
        funnel.append(float(I[j]) / r7)
    out["funnel"] = funnel
    out["funnel_anchor"] = funnel[-1]
    P(f"    isolation census over the last 17 days: "
      f"{[f'{v:.0f}' for v in iso_recent]}")
    P(f"    funnel ratio (census / 7-day confirmation rate), same days: "
      f"{[f'{v:.1f}' for v in funnel]}")
    P(f"    at the anchor {funnel[-1]:.2f} d  [prior run {PRIOR_RUN['funnel']:.2f} d]; "
      f"peak in window {max(iso_recent):.0f}; drawdown "
      f"{100 * out['iso_drawdown']:.0f}%")
    P(f"    READING: the census STAYED drained for a second week and continued to fall "
      f"SMOOTHLY ({iso_recent[-7]:.0f} -> {iso_recent[-1]:.0f} over the last 6 days), "
      f"which an administrative re-definition would not do.  Last run's one-day-drop "
      f"caveat is weakened.")

    # ------------------------------------------------------------ (14) monotonicity
    P("\n(14) MONOTONICITY AUDIT of the cumulative columns")
    bad = {}
    for nm, X in (("C", C), ("D", D), ("R", R)):
        drops = [(dates[i].isoformat(), float(X[i - 1]), float(X[i]))
                 for i in range(1, ia + 1) if X[i] < X[i - 1] - 0.5]
        bad[nm] = drops
        P(f"    {nm}: {len(drops)} backward step(s) {drops if drops else ''}")
    out["monotonicity"] = bad

    # ----------------------------------------------------- (15) the DON item-URL probe
    P("\n(15) DON ITEM-URL PROBE (WHO's DON listing page returns no results)")
    present = sorted(k for k, (st, _) in DON_PROBE.items() if st == 200)
    absent = sorted(k for k, (st, _) in DON_PROBE.items() if st == 404)
    bdbv = sorted(k for k, (st, isb) in DON_PROBE.items() if st == 200 and isb)
    out["don_probe"] = {str(k): v[0] for k, v in DON_PROBE.items()}
    out["newest_bdbv_don"] = max(bdbv) if bdbv else None
    out["first_absent_don"] = min(absent) if absent else None
    P(f"    HTTP 200: {present}   HTTP 404: {absent}")
    P(f"    of the present items, this outbreak's: {bdbv}  -> newest BDBV DON = "
      f"DON{out['newest_bdbv_don']}; DON{out['first_absent_don']}+ VERIFIED absent")
    P(f"    DON632 IS new and matches the ledger, but publishes NO death-location "
      f"split -- so `s` gains a corroborated row and loses a measured share.")
    out["afro_channel_opened"] = True
    P(f"    AFRO channel: the sitrep-15 PDF was retrieved and decoded this run "
      f"({AFRO15_URL}), closing the three-run-old uncertainty #5.")

    P("\n" + "=" * 86)
    return out


if __name__ == "__main__":
    E = build(verbose=True)
    print("\nKEYS:", sorted(E))
