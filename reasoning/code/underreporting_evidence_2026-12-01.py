"""
EVIDENCE / DIAGNOSTICS for the present-state UNDERREPORTING (ascertainment) nowcast.
2026 Bundibugyo EVD outbreak, DR Congo.  forecast_date 2026-12-01.

Computes, from `data/processed/` ONLY, every current-outbreak quantity the nowcast uses.
Writes no forecast; it is imported by `underreporting_nowcast_2026-12-01.py`, which turns
these into distributions.

TARGET (restated, because it drives every choice below)
    Of all TRUE BDBV cases / deaths in DRC that occurred up to anchor_date -- by symptom
    onset for cases, by date of death for deaths -- the fraction EVER reported as a
    confirmed case / confirmed death, INCLUDING reports that arrive after the anchor.
    Reports still in transit are NOT underreporting here; they belong to the separate
    late-reporting (backfill) task.  There are no +1..+4 horizons.

ANCHOR RULE (from the task, applied literally)
    anchor_date = the latest date on or before the 2026-12-01T01:00Z cutoff on which the
    DRC series reports either cumulative confirmed cases or deaths.  Re-derived from the
    file below, not asserted.

THE HEADLINE OF THIS RUN -- NO NEW DON, BUT THE ABSENCE IS NOW *VERIFIED*, AND THE
ISOLATION-CENSUS DIRECTION ASSIGNED LAST RUN IS SCORED AND HOLDS
    (a) The 2026-11-24 run discovered that three previous runs had asserted "no WHO DON
        after DON622" when DON625 had in fact been published.  The cause was that WHO's
        DON *listing* page returns nothing.  This run therefore probes DON ITEM URLs
        DIRECTLY (section 15): 2026-DON626..630 all return HTTP 200 and only DON630 is
        this outbreak; 2026-DON631..638 all return HTTP 404.  So DON630 (2026-11-20, data
        as of 2026-11-17) is STILL the newest BDBV death-location split -- but that is now
        a VERIFIED absence rather than an assumed one.  Consequence for `s`: the
        unmeasured tail grows from 97 deaths (3 d) to 404 deaths (12 d) and the unmeasured
        share of cumulative confirmed deaths rises 22.9% -> ~26.8%.
    (b) Section (14) SCORES last run's direction assignment.  The 2026-11-24 run read the
        isolation-census surge (1681 -> 2036, funnel ratio 31.96 d) as a DELAY signal, not
        a never-confirmed one, and therefore held D5 leg B.  The census has since
        COLLAPSED back to ~1200 and the funnel ratio with it.  That is exactly what the
        delay reading predicts and not what an accumulating never-confirmed pool would do.
    (c) Section (12) adds an ELEVENTH ECDC contact-follow-up reading (2026-11-26, 85.1%,
        the highest since the 2026-10-30 baseline) and section (13) records the WHO Rapid
        Risk Assessment v5 (2026-11-25) re-measuring the CONTACT-ROUTE detection share --
        "more than 80% of newly reported infections continue to be detected outside known
        contact lists" -- which independently re-confirms, at a 2026-11-08 cut-off, the
        F_CONTACT_ROUTE = 0.20 that had been 13 weeks stale.

METHODS (external; each cited with a URL and a fetch date in
         reasoning/2026-12-01_underreporting-full.md)
  M1  Nishiura H. et al. (2009) PLoS ONE 4(8):e6852 delay-adjusted CFR (Epiverse-TRACE
      `cfr` form):  u_t = sum_i sum_j c_{i-j} f_j / sum_i c_i ;  cCFR = (D_t / C_t) / u_t.
  M2  Russell T.W. et al. (2020) BMC Medicine 18:332 -- baseline-CFR / delay-adjusted-CFR
      ratio as an estimator of the unreported fraction, generalised to imperfect death
      ascertainment:  rho_c = rho_d * p_bench / p_obs.
  M4  The M2 identity per 4-week window, recombined as a true-case-weighted harmonic mean.
  M5  Gibbons C.L. et al. (2014) BMC Public Health 14:147 -- the surveillance pyramid and
      MF = 100/(percentage reported).
  M6  Lipsitch M. et al. (2015) PLOS NTD 9(7):e0003846 -- detected-case CFR exceeds the
      population CFR.
  M7  Nyenswah T.G. et al., MMWR 2014;63(46):1072-6 -- the multi-stream test of whether an
      observed change is REAL or an artefact of changing ascertainment.
  B1  Delay pmfs: WHO Ebola Response Team, NEJM 2014;371:1481-95 Table 2.

The delay-adjusted-CFR estimator is NOT re-implemented here: this module imports
`scripts/underreporting_cfr_deconv_2026-09-15.py` UNMODIFIED (read only) and overrides its
three date constants.  Same vetted estimator, this week's dates.

No outbreak case or death figure in this file comes from anywhere but the repository.
"""

import datetime as dt
import importlib.util
import json
import os

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DRC_META = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily_metadata.json")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
DECONV_SRC = os.path.join(REPO, "scripts", "underreporting_cfr_deconv_2026-09-15.py")

FORECAST_DATE = dt.date(2026, 12, 1)
CUTOFF_DATE = dt.date(2026, 12, 1)        # information cutoff 2026-12-01T01:00Z
PRIOR_ANCHOR = dt.date(2026, 11, 20)      # the 2026-11-24 run's anchor

# What the 2026-11-24 run published, so this run can be scored against the ledger as it
# now stands.  Used ONLY for validation; never as an input value.
PRIOR_RUN = {
    "anchor": "2026-11-20", "C": 11762, "D": 5775, "I": 2036, "R": 3240,
    "p_obs": 0.5010, "kappa": 0.5884, "resolved_share": 0.7665,
    "rho_c": 0.552, "rho_d": 0.713, "funnel": 31.96,
    "p_bench": 0.370, "d4": 0.608, "conf_known": 0.844, "known_true": 0.837,
    "crude_cfr": 0.4910, "d_over_resolved": 0.6406,
    "d6_mult": 2.0558, "case_rate7": 63.7, "death_rate7": 34.7,
    "s_out_etu": 0.63953, "theta_range": (0.501, 0.524),
    "s_unmeasured_frac": 0.229, "legA": 0.743, "legA_fu_ratio": 0.94220,
    "iso_census": 2036.0,
    # The 2026-11-17 run's carried tail share, scored by the 2026-11-24 run against the
    # two reports that then arrived: carried 0.63693, measured 0.63921 over 881 deaths,
    # error +0.00228.  Kept here as a STANDING, already-settled validation (section 9b).
    "carried_tail_share": 307 / 482,
    "carried_tail_scored": 0.63921, "carried_tail_deaths": 881.0,
}

# --------------------------------------------------------------------------------------
# EXTERNAL COMPOSITION SHARES (web; see section 9).  These are SHARES, never counts.
# Each is cited with a URL and a fetch date in the reasoning document.
#   S1  = Kabasele D. et al., MMWR 2026;75:554-556, indicators as of 2026-08-21:  "59% of
#         confirmed Ebola deaths are occurring outside an ETU (target = 0%)".
#   X4  = WHO DON 2026-DON619, report date 2026-10-08:  "264 of the 372 reported deaths
#         occurred in communities and 108 in treatment centres".
#   X7  = WHO DON 2026-DON622, published 2026-10-23, data as of 2026-10-20:  "Of the 482
#         deaths reported since the 8 October update, 307 occurred in communities and 175
#         in treatment centres".
#   X10 = WHO DON 2026-DON625, published 2026-11-06, data as of 2026-11-03 -- *** MISSED
#         BY THE 2026-11-17 AND 2026-11-10 RUNS ***:  "Of the 512 deaths reported since
#         21 October, 335 occurred in communities and 177 in treatment centres".
#   X11 = WHO DON 2026-DON630, published 2026-11-20, data as of 2026-11-17:  "Of 720
#         deaths reported since 28 October, 452 occurred in communities and 268 in
#         treatment centres".  Its window OVERLAPS DON625's; section (9) deconvolves it.
# --------------------------------------------------------------------------------------
S1_SHARE, S1_ASOF = 0.59, dt.date(2026, 8, 21)
DON619_COMMUNITY, DON619_TOTAL = 264, 372     # share only
DON622_COMMUNITY, DON622_TOTAL = 307, 482     # share only
DON625_COMMUNITY, DON625_TOTAL = 335, 512     # share only -- NEW (and previously missed)
DON630_COMMUNITY, DON630_TOTAL = 452, 720     # share only -- NEW
DON619_ASOF = dt.date(2026, 10, 6)            # claimed window END, to be TESTED
DON622_ASOF = dt.date(2026, 10, 20)           # claimed window END, to be TESTED
DON625_ASOF = dt.date(2026, 11, 3)            # claimed window END, to be TESTED
DON630_ASOF = dt.date(2026, 11, 17)           # claimed window END, to be TESTED
# The stated window STARTS, used only to locate the cross-walk boundary in the ledger.
DON625_WINDOW_START_PREV = dt.date(2026, 10, 20)   # "since 21 October"
DON630_WINDOW_START_PREV = dt.date(2026, 10, 27)   # "since 28 October"

# X1 (epiforecasts) vintage read this run: data cut-off 2026-11-24, pages updated
# 2026-11-30 (the NINTH vintage).  Only the DATE is used here, to pull the repository's own
# confirmed total at that date for the vintage-lag diagnostic and the corroboration check.
X1_CUTOFF = dt.date(2026, 11, 24)
X1_CLAIMED_CONFIRMED = 12021                  # X1's own stated denominator, for cross-check
# ECDC event-page update of 2026-11-26 states DRC figures "as of 25 November 2026", with
# case and death data "up to 24 November": 12 021 confirmed cases, 5 904 related deaths,
# 1 092 hospitalised in isolation, 3 332 recovered.  Used only as external CORROBORATION
# (section 11); no ECDC count enters any arithmetic.
ECDC_ASOF = dt.date(2026, 11, 24)
ECDC_CLAIMS = {"C": 12021, "D": 5904, "I": 1092, "R": 3332}
# The same ECDC update's PROVINCIAL case split, used only to track geographic diffusion
# (section 12).  SHARES are derived from it; no count enters any arithmetic.
ECDC_PROV_CASES = {"Ituri": 8140, "Nord-Kivu": 3181, "Haut-Uele": 561, "Tshopo": 111,
                   "Bas-Uele": 13, "Nord-Ubangi": 10, "Sud-Kivu": 3, "Sud-Ubangi": 2}
ECDC_PROV_DEATHS = {"Ituri": 3843, "Nord-Kivu": 1779, "Haut-Uele": 240, "Tshopo": 35,
                    "Bas-Uele": 4, "Nord-Ubangi": 1, "Sud-Kivu": 1, "Sud-Ubangi": 1}
ECDC_HEALTH_ZONES = (69, 178)
PRIOR_ITURI_CASE_SHARE = 0.688                 # ECDC 2026-11-19, for the trend only
# WHO DON630 (published 2026-11-20) states DRC 11 613 confirmed cases, 5 678 deaths and
# 3 148 recoveries as of 2026-11-17.  Corroboration only (section 11).
DON630_ROW_ASOF = dt.date(2026, 11, 17)
DON630_ROW_CLAIMS = {"C": 11613, "D": 5678, "R": 3148}
# ECDC's "% of identified case contacts under follow-up in the affected provinces" --
# the SAME indicator, same source, now ELEVEN consecutive readings.  A SURVEILLANCE
# INDICATOR, not a count.  Section (12); it drives the D5 leg-A adjustment.
ECDC_CONTACT_FU = [("2026-10-30", 0.872), ("2026-11-03", 0.840), ("2026-11-05", 0.839),
                   ("2026-11-06", 0.827), ("2026-11-09", 0.698), ("2026-11-11", 0.797),
                   ("2026-11-12", 0.855), ("2026-11-13", 0.809), ("2026-11-16", 0.831),
                   ("2026-11-19", 0.816), ("2026-11-26", 0.851)]
ECDC_FU_POST_DIP = ["2026-11-11", "2026-11-12", "2026-11-13", "2026-11-16", "2026-11-19",
                    "2026-11-26"]
ECDC_FU_DIP_DATE = "2026-11-09"
# WHO's SEPARATELY DEFINED indicator ("average daily proportion of contacts seen over the
# previous 14 days", threshold 95%), read from the DON series.  Reported for context and
# as an independent corroboration of the ECDC level; it drives nothing.
WHO_CONTACT_SEEN = [("DON619 2026-10-08", 0.804), ("DON622 2026-10-23", 0.797),
                    ("DON625 2026-11-06", 0.86), ("DON630 2026-11-20", 0.81)]
# DON630's PROVINCIAL contact-follow-up rates: the heterogeneity matters because the
# fastest-growing provinces are the worst-followed ones.
WHO_FU_BY_PROVINCE = {"Bas-Uele": 1.00, "Nord-Ubangi": 0.99, "Haut-Uele": 0.86,
                      "Ituri": 0.86, "Nord-Kivu": 0.77, "Tshopo": 0.68,
                      "Sud-Ubangi": 0.63}
# SECURITY (section 13).  WHO Director-General's opening remarks to the THIRD IHR
# Emergency Committee, 2026-11-17:  "more than 1000 contacts were lost to follow-up" in
# the Cantine-Aloya attack.  The denominator is WHO DON622's last published national
# contact pool, "30 130 contacts ... under follow-up across six provinces".  Both are
# published COUNTS OF CONTACTS, not case or death counts; only their RATIO is used.
CONTACTS_LOST_SECURITY = 1000
CONTACTS_UNDER_FU_DON622 = 30130
# WHO verified attacks on health care in DRC, stated in the 2026-11-27 news release that
# accompanied the third IHR Emergency Committee's temporary recommendations.  A COUNT OF
# ATTACKS, not of cases or deaths; it is reported, never used in arithmetic.
WHO_VERIFIED_ATTACKS = 94
# WHO Rapid Risk Assessment v5 (published 2026-11-25, data cut-off 2026-11-08): "More than
# 80% of newly reported infections continue to be detected outside known contact lists."
# This is an independent RE-MEASUREMENT of the contact-ROUTE detection share that the
# build calls F_CONTACT_ROUTE, whose only previous source (the second IHR EC, 2026-08-28)
# was thirteen weeks old.  A SHARE, not a count.
RRA_V5_OUTSIDE_CONTACT_LISTS = 0.80
RRA_V5_CUTOFF = dt.date(2026, 11, 8)
F_CONTACT_ROUTE_PRIOR_SOURCE = 0.20           # X3, second IHR EC, 2026-08-28
# Section (15): DON ITEM-URL probe performed at this run's cutoff.  The 2026-11-24 run
# established that WHO's DON LISTING page returns no results at all, so item URLs are
# probed directly.  (status code, is-this-outbreak) by DON number.
DON_PROBE = {626: (200, False), 627: (200, False), 628: (200, False), 629: (200, False),
             630: (200, True), 631: (404, False), 632: (404, False), 633: (404, False),
             634: (404, False), 635: (404, False), 636: (404, False), 637: (404, False),
             638: (404, False)}


def _deconv(anchor, series_end, provisional):
    spec = importlib.util.spec_from_file_location("deconv_vetted", DECONV_SRC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.ANCHOR = anchor
    mod.SERIES_END = series_end
    mod.PROVISIONAL = tuple(provisional)
    return mod


def derive_anchor():
    """anchor_date = last date <= cutoff reporting cumulative confirmed CASES or DEATHS.

    Derived from the CSV text directly, with no model and no import, so the anchor is a
    fact about the file rather than a constant asserted by this script.
    """
    import csv
    best = None
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            d = dt.date.fromisoformat(r["date"])
            if d > CUTOFF_DATE:
                continue
            c = r["national_cumulative_confirmed_cases"].strip()
            x = r["national_cumulative_confirmed_deaths"].strip()
            if c or x:
                if best is None or d > best[0]:
                    best = (d, float(c) if c else None, float(x) if x else None)
    return best


def missing_rows():
    """Dates between the first and last row that carry NO row at all in the CSV."""
    import csv
    have = []
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if r.get("date"):
                have.append(dt.date.fromisoformat(r["date"]))
    s, e = min(have), max(have)
    hs = set(have)
    return [(s + dt.timedelta(days=i)).isoformat()
            for i in range((e - s).days + 1) if (s + dt.timedelta(days=i)) not in hs]


def build(verbose=True):
    anchor, anchor_C, anchor_D = derive_anchor()
    SERIES_END = anchor

    meta = json.load(open(DRC_META))
    gh = {v["column"]: (v["latest_date"], v["latest_value"])
          for v in meta["github"]["files"].values()}
    frontier = max(dt.date.fromisoformat(gh[c][0]) for c in
                   ("national_cumulative_confirmed_cases",
                    "national_cumulative_confirmed_deaths"))
    scrape_all = sorted({e["date"] for e in meta["insp_gap_fallbacks"]
                         if e.get("needed") and e.get("values")}
                        | ({meta["insp_fallback"]["date"]}
                           if (meta.get("insp_fallback") or {}).get("values") else set()))
    provisional = [dt.date.fromisoformat(s) for s in scrape_all
                   if dt.date.fromisoformat(s) >= frontier]

    dv = _deconv(anchor, SERIES_END, provisional)
    d = dv.load_drc(verbose=False)
    dates = d["dates"]
    C, D, R = d["C"], d["D"], d["R"]
    iso = d["I_obs"]
    ci, di, ri = dv.incidence(C), dv.incidence(D), dv.incidence(R)
    f_death = dv.disc_gamma(4.2, 6.4)        # B1 hosp->death
    f_rec = dv.disc_gamma(11.8, 6.1)         # B1 hosp->discharge
    ix = {x: i for i, x in enumerate(dates)}
    ia = ix[anchor]
    cia, dia = ci[: ia + 1], di[: ia + 1]

    out = {"dv": dv, "dates": dates, "C": C, "D": D, "R": R, "iso": iso,
           "ci": ci, "di": di, "ri": ri, "f_death": f_death, "ix": ix, "ia": ia,
           "mirror_frontier": frontier}

    P = print if verbose else (lambda *a, **k: None)

    # ---------------------------------------------------------------- (1) provenance
    P("(1) PROVENANCE")
    for k, (dd, vv) in sorted(gh.items()):
        dark = (FORECAST_DATE - dt.date.fromisoformat(dd)).days
        P(f"    mirror {k:48s} -> {dd} = {vv}   ({dark} d dark)")
    P(f"    SitRep-grid scrape rows recorded in the metadata: {len(scrape_all)}, "
      f"latest {scrape_all[-1] if scrape_all else 'none'}")
    fb = meta.get("insp_fallback", {})
    P(f"    standing insp_fallback entry: date {fb.get('date')} values {fb.get('values')}"
      f"  (EMPTY => it supplied nothing)")
    P(f"    DERIVED mirror frontier {frontier}   DERIVED anchor {anchor}  "
      f"(C {anchor_C:.0f} / D {anchor_D:.0f})")
    P(f"    scrape rows at or beyond the frontier: "
      f"{[x.isoformat() for x in provisional] or 'NONE'}")
    P(f"    the anchor row is SCRAPE-supplied: {anchor.isoformat() in d['fb_dates']}  "
      f"({(anchor - frontier).days} d past the frontier)")
    out["anchor_is_scrape"] = anchor.isoformat() in d["fb_dates"]
    out["provisional"] = [x.isoformat() for x in provisional]
    out["frontier_gap_days"] = (anchor - frontier).days
    miss = missing_rows()
    out["missing_rows"] = miss
    P(f"    dates with NO row at all in the CSV (interpolated onto the daily grid by the "
      f"vetted loader): {miss}")

    out["claimed"] = dv.scraped_values()

    P("\n    RETROSPECTIVE VALIDATION of the previous anchor row and the rows added "
      "since:")
    promoted = []
    for ds in ("2026-11-20", "2026-11-21", "2026-11-22", "2026-11-23", "2026-11-24",
               "2026-11-25", "2026-11-26", "2026-11-27", "2026-11-28", "2026-11-29"):
        day = dt.date.fromisoformat(ds)
        still_scrape = ds in d["fb_dates"]
        promoted.append((ds, still_scrape, d["C_obs"].get(day), d["D_obs"].get(day)))
        P(f"      {ds}  scrape-supplied? {still_scrape}   "
          f"C={d['C_obs'].get(day)}  D={d['D_obs'].get(day)}")
    out["promoted"] = promoted
    confl = [e for e in meta.get("github_parser_conflicts", [])
             if e["date"] >= "2026-10-07"]
    P("    mirror-vs-scrape conflicts recorded on dates the scrape layer also covered:")
    for e in confl:
        for df in e["differences"]:
            P(f"      {e['date']}  {df['column']}: mirror {df['github_value']} vs "
              f"scrape {df['parser_value']}  -> {df['resolution']}")
    out["conflicts_post_1007"] = [(e["date"], df["column"], df["github_value"],
                                   df["parser_value"], df["resolution"])
                                  for e in confl for df in e["differences"]]
    out["new_conflicts"] = [c for c in out["conflicts_post_1007"] if c[0] > "2026-11-06"]
    P(f"    conflicts NEWER than 2026-11-06: {out['new_conflicts'] or 'NONE'}")

    mono = all(bool(np.all(np.diff(x) >= -1e-9)) for x in (C, D, R))
    P(f"    all three cumulative series monotone non-decreasing: {mono}")
    out["monotone"] = mono

    led = os.path.join(REPO, "data", "processed", "outdated_INSP_reports.csv")
    rows = [l for l in open(led).read().strip().splitlines()[1:] if l]
    P(f"    superseded-SitRep ledger: {len(rows)} entries")
    out["outdated_n"] = len(rows)

    # ------------------------------------------- (2) validate the PREVIOUS run's anchor
    P("\n(2) VALIDATION of the 2026-11-24 run's anchor row against the ledger as it now "
      "stands")
    prior_obs = {"C": d["C_obs"].get(PRIOR_ANCHOR), "D": d["D_obs"].get(PRIOR_ANCHOR),
                 "R": d["R_obs"].get(PRIOR_ANCHOR), "I": iso.get(PRIOR_ANCHOR)}
    revised = []
    for k in ("C", "D", "R", "I"):
        got, exp = prior_obs[k], PRIOR_RUN[k]
        ok = (got is not None) and abs(got - exp) < 0.5
        if not ok:
            revised.append(k)
        P(f"    {PRIOR_ANCHOR} {k}: repository now carries "
          f"{'(no value)' if got is None else f'{got:.0f}'}   "
          f"prior run published {exp}   -> {'unchanged' if ok else 'CHANGED/WITHDRAWN'}")
    out["prior_anchor_revised"] = revised
    out["prior_anchor_still_scrape"] = PRIOR_ANCHOR.isoformat() in d["fb_dates"]
    P("    all previous anchors, as the ledger now carries them:")
    prev_anchors = {"2026-10-31": (10467, 5103), "2026-11-07": (10920, 5323),
                    "2026-11-14": (11376, 5568), "2026-11-20": (11762, 5775)}
    stable = True
    for ds, exp in prev_anchors.items():
        day = dt.date.fromisoformat(ds)
        got = (d["C_obs"].get(day), d["D_obs"].get(day))
        ok = got[0] == exp[0] and got[1] == exp[1]
        stable = stable and ok
        P(f"      {ds}  C={got[0]}  D={got[1]}  -> "
          f"{'unchanged' if ok else 'CHANGED'}")
    out["prior_anchors_stable"] = bool(stable)

    # ------------------------------------------------------------------- (3) the anchor
    aC, aD = float(C[ia]), float(D[ia])
    jR = max(k for k in d["R_obs"])
    aR = float(d["R_obs"][jR])
    out.update(anchor=anchor, aC=aC, aD=aD, aR=aR, aR_date=jR)
    P(f"\n(3) ANCHOR {anchor}   confirmed cases {aC:.0f}   confirmed deaths {aD:.0f}")
    P(f"    crude CFR = {aD:.0f}/{aC:.0f} = {aD / aC:.4f}"
      f"   [prior anchor {PRIOR_RUN['crude_cfr']:.4f}]")
    jr = ix[jR]
    rs = (D[jr] + aR) / C[jr]
    P(f"    last recovered {jR}: R={aR:.0f}; outcome-resolved share "
      f"(D+R)/C = ({D[jr]:.0f}+{aR:.0f})/{C[jr]:.0f} = {rs:.4f}"
      f"   [prior run {PRIOR_RUN['resolved_share']:.4f}]")
    P(f"    deaths as a share of resolved outcomes D/(D+R) = "
      f"{D[jr] / (D[jr] + aR):.4f}   [prior run {PRIOR_RUN['d_over_resolved']:.4f}]")
    out["crude_cfr"] = float(aD / aC)
    out["resolved_share"] = float(rs)
    out["d_over_resolved"] = float(D[jr] / (D[jr] + aR))

    # -------------------------------------------- (4) p_obs: delay-adjusted CFR (M1/B1)
    P("\n(4) SIGNAL D1 INPUT -- p_obs, the delay-adjusted CFR among ASCERTAINED cases")
    p_obs = float(dv.nishiura_cfr(aC, aD, cia, f_death))
    uT = float(dv.u_factor(cia, f_death))
    out["p_obs"] = p_obs
    out["u_T"] = uT
    P(f"    Nishiura (M1), u_T = {uT:.4f}                        -> {p_obs:.4f}")
    jp = ix[PRIOR_ANCHOR]
    p_prior = float(dv.nishiura_cfr(C[jp], D[jp], ci[: jp + 1], f_death))
    P(f"    same at last run's anchor  {PRIOR_ANCHOR}              -> {p_prior:.4f}"
      f"   [prior run published {PRIOR_RUN['p_obs']:.4f}]")
    out["p_obs_at_prior_anchor"] = p_prior
    th, ka = dv.joint_poisson_mle(ci[: jr + 1], di[: jr + 1], ri[: jr + 1],
                                  f_death, f_rec)
    out["kappa"] = ka
    out["theta_joint"] = th
    P(f"    joint deaths+recoveries Poisson MLE (kappa_hat={ka:.4f}) -> {th:.4f}"
      f"   [prior kappa_hat {PRIOR_RUN['kappa']:.4f}]")
    P("    expanding-window cCFR (is it a plateau or a drift?):")
    exp_win = []
    for s in ("2026-10-18", "2026-10-21", "2026-10-24", "2026-10-27", "2026-10-31",
              "2026-11-03", "2026-11-06", "2026-11-09", "2026-11-11", "2026-11-13",
              "2026-11-16", "2026-11-18", "2026-11-20", "2026-11-22", "2026-11-23",
              "2026-11-24", "2026-11-25", "2026-11-26", "2026-11-27", "2026-11-28",
              "2026-11-29"):
        j = ix[dt.date.fromisoformat(s)]
        v = float(dv.nishiura_cfr(C[j], D[j], ci[: j + 1], f_death))
        exp_win.append((s, v))
        P(f"       {s}  {v:.4f}")
    out["expanding"] = exp_win
    recent = [v for s, v in exp_win if s >= "2026-11-23"]
    out["expanding_recent_range"] = (min(recent), max(recent))
    P(f"    range over the last seven readings (2026-11-23 ..): "
      f"{min(recent):.4f} - {max(recent):.4f}  (span {max(recent) - min(recent):.4f})")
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
    P("    free-delay Poisson back-calculation (theta, and whether the delay is "
      "IDENTIFIED):")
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
    P(f"    theta range across the eight windows: {min(thetas):.3f} - {max(thetas):.3f}"
      f"   (prior run {PRIOR_RUN['theta_range'][0]:.3f} - "
      f"{PRIOR_RUN['theta_range'][1]:.3f})")
    out["theta_range"] = (min(thetas), max(thetas))

    # -------------------------------------------------- (5) 4-week windows (M4 -> D1b)
    conv_a = np.convolve(cia, f_death)[: ia + 1]
    WIN = dv.windows(cia, dia, conv_a, dates, ia)
    out["W_wt"] = np.array([w[2] for w in WIN])
    out["W_pobs"] = np.array([w[4] for w in WIN])
    out["WIN"] = WIN
    P("\n(5) SIGNAL D1b INPUT -- the same identity per 4-week window (M4)")
    for (a, b, dC, dD, pw) in WIN:
        P(f"    {a} .. {b}   dC={dC:6.0f}  dD={dD:6.0f}  raw {dD / dC:.3f}   "
          f"p_obs,w = {pw:.4f}")

    # --------------------------------- (6) is the observed movement REAL? (M7 Nyenswah)
    P("\n(6) SIGNAL D3/D5 INPUT -- multi-stream test of the observed trend (M7)")

    def rate(X, j, w=7):
        return float((X[j] - X[j - w]) / w)

    rates = {}
    for w in (7, 14, 21, 28):
        rates[w] = (rate(C, ia, w), rate(D, ia, w),
                    float((D[ia] - D[ia - w]) / (C[ia] - C[ia - w])))
        P(f"    last {w:2d} d: cases {rates[w][0]:5.1f}/d   deaths {rates[w][1]:5.1f}/d   "
          f"incremental CFR {rates[w][2]:.4f}")
    out["rates"] = rates
    P("    week-on-week:")
    wow = []
    for k in range(6, -1, -1):
        a, b = ia - 7 * (k + 1), ia - 7 * k
        wow.append((str(dates[b]), (C[b] - C[a]) / 7, (D[b] - D[a]) / 7,
                    (D[b] - D[a]) / (C[b] - C[a])))
        P(f"       week to {dates[b]}  cases {(C[b] - C[a]) / 7:5.1f}/d  "
          f"deaths {(D[b] - D[a]) / 7:5.1f}/d  iCFR {(D[b] - D[a]) / (C[b] - C[a]):.3f}")
    out["wow"] = wow
    P("    INDEPENDENT STREAMS (M7).  Two weeks before the anchor -> at the anchor:")
    j2 = ia - 14
    streams = {
        "confirmed cases /d": (rate(C, j2), rate(C, ia)),
        "confirmed deaths /d": (rate(D, j2), rate(D, ia)),
        "recoveries /d (lagging)": (rate(R, j2), rate(R, ia)),
        "isolation census": (float(iso[dates[j2]]) if dates[j2] in iso else float("nan"),
                             float(iso[anchor]) if anchor in iso else float("nan")),
    }
    for k, (a, b) in streams.items():
        P(f"       {k:26s} {a:6.1f}  ->  {b:6.1f}   {100 * (b / a - 1):+6.1f}%")
    out["streams"] = {k: (float(a), float(b)) for k, (a, b) in streams.items()}
    P("    suspect-isolation census funnel ratio (census / 7-day confirmation rate):")
    fun = []
    for s in ("2026-11-07", "2026-11-10", "2026-11-13", "2026-11-14", "2026-11-16",
              "2026-11-17", "2026-11-18", "2026-11-19", "2026-11-20", "2026-11-21",
              "2026-11-22", "2026-11-23", "2026-11-24", "2026-11-25", "2026-11-26",
              "2026-11-27", "2026-11-28", "2026-11-29"):
        day = dt.date.fromisoformat(s)
        if day not in iso:
            continue
        j = ix[day]
        fun.append((s, float(iso[day]), rate(C, j), float(iso[day]) / rate(C, j)))
        P(f"       {s}  iso {iso[day]:5.0f}   7-d confirmations {rate(C, j):5.1f}/d   "
          f"census = {iso[day] / rate(C, j):5.2f} days of confirmations")
    out["funnel"] = fun
    iso_recent = [v for s, v, _, _ in fun if s >= "2026-11-23"]
    out["iso_recent"] = iso_recent
    P(f"    isolation census over the last week: {[f'{v:.0f}' for v in iso_recent]}  "
      f"min {min(iso_recent):.0f}  max {max(iso_recent):.0f}  "
      f"ratio {max(iso_recent) / min(iso_recent):.2f}x")
    iso_prev_week = [v for s, v, _, _ in fun if "2026-11-16" <= s <= "2026-11-22"]
    out["iso_prev_week"] = iso_prev_week
    P(f"    census over 2026-11-16..22: {[f'{v:.0f}' for v in iso_prev_week]}  ->  over "
      f"2026-11-23..29: {[f'{v:.0f}' for v in iso_recent]}")
    P("    -> last run the census had SURGED to ~2000 and the 2026-11-24 run assigned the "
      "surge to DELAY rather than to never-confirmed.  It has since COLLAPSED back to "
      "~1200.  Section (14) SCORES that assignment.")
    out["funnel_anchor"] = fun[-1][3] if fun else float("nan")

    # ----------------------------- (7) in-transit (backfill) pool, for the D6 adjustment
    P("\n(7) IN-TRANSIT POOL (used only to translate an external confirmed-by-cutoff "
      "ratio into an EVER-confirmed ratio)")
    transit = {}
    for lag in (7, 10, 14):
        pool = rate(C, ia) * lag
        transit[lag] = float(pool / aC)
        P(f"    at the anchor case rate {rate(C, ia):.1f}/d, a {lag:2d}-day "
          f"onset->confirmation lag implies ~{pool:5.0f} cases in transit "
          f"= {100 * pool / aC:4.1f}% of the confirmed total")
    out["transit_frac"] = transit
    out["case_rate7"] = rate(C, ia)
    out["death_rate7"] = rate(D, ia)

    out["C_at_x1_cutoff"] = float(C[ix[X1_CUTOFF]])
    out["x1_cutoff"] = X1_CUTOFF
    out["x1_denominator_matches"] = bool(abs(out["C_at_x1_cutoff"]
                                             - X1_CLAIMED_CONFIRMED) < 0.5)
    out["x1_vintage_lag_days"] = (anchor - X1_CUTOFF).days
    P(f"    confirmed total at the external model's cut-off {X1_CUTOFF}: "
      f"{out['C_at_x1_cutoff']:.0f}   (it states {X1_CLAIMED_CONFIRMED}; match="
      f"{out['x1_denominator_matches']})")
    P(f"    X1 vintage lag behind the anchor: {out['x1_vintage_lag_days']} d "
      f"(ZERO last run) -- the external model's cut-off has fallen BEHIND the anchor "
      f"again, so a stationarity assumption returns to D6")

    # ------------------------------------------------- (8) dark indicators / left funnel
    P("\n(8) WHAT THE LEDGER NO LONGER PUBLISHES (the whole left-hand side of the funnel)")
    for col in ("national_cumulative_suspected_cases", "national_cumulative_suspected_deaths",
                "national_suspected_cases_under_investigation"):
        ld, lv = gh[col]
        P(f"    {col:48s} last {ld} = {lv}   dark "
          f"{(FORECAST_DATE - dt.date.fromisoformat(ld)).days} d")
    ju = ix[dt.date(2026, 8, 4)]
    P(f"    pending investigations per confirmed case at 2026-08-04: "
      f"13393/{C[ju]:.0f} = {13393 / C[ju]:.2f}")
    out["dark"] = {c: gh[c] for c in
                   ("national_cumulative_suspected_cases",
                    "national_cumulative_suspected_deaths",
                    "national_suspected_cases_under_investigation")}

    # ============ (9) the DON death-location cross-walk -- FIVE measured segments ======
    P("\n(9) DON DEATH-LOCATION CROSS-WALK against the repository's confirmed-death column")

    def d_at(day):
        return float(D[ix[day]])

    walk = {}
    for tag, total, start_day, asof in (
            ("DON619", DON619_TOTAL, None, DON619_ASOF),
            ("DON622", DON622_TOTAL, None, DON622_ASOF),
            ("DON625", DON625_TOTAL, DON625_WINDOW_START_PREV, DON625_ASOF),
            ("DON630", DON630_TOTAL, DON630_WINDOW_START_PREV, DON630_ASOF)):
        end = d_at(asof)
        implied_start = end - total
        repo_start = d_at(start_day) if start_day is not None else None
        hits = [str(x) for x in dates if abs(float(D[ix[x]]) - implied_start) < 0.5
                and x in d["D_obs"]]
        walk[tag] = {"asof": asof.isoformat(), "D_end": end,
                     "implied_start": implied_start, "matching_dates": hits,
                     "repo_start": repo_start,
                     "repo_increment": (end - repo_start) if repo_start is not None
                     else None,
                     "claimed_total": total}
        P(f"    {tag}: D({asof}) = {end:.0f};  {end:.0f} - {total} = {implied_start:.0f}")
        P(f"           repository dates whose CONFIRMED-death total is exactly "
          f"{implied_start:.0f}: {hits or 'NONE'}")
        if repo_start is not None:
            P(f"           the report's stated window start is the day after "
              f"{start_day}, where the ledger reads {repo_start:.0f}; the ledger's own "
              f"increment is {end - repo_start:.0f} against the stated {total} "
              f"(difference {end - repo_start - total:+.0f})")
    out["don_walk"] = walk
    exact = all(walk[t]["matching_dates"] for t in ("DON619", "DON622"))
    near = all(abs(walk[t]["repo_increment"] - walk[t]["claimed_total"]) <= 3
               for t in ("DON625", "DON630"))
    P(f"    DON619/DON622 denominators are EXACT confirmed-death increments: {exact}")
    P(f"    DON625/DON630 denominators agree with the ledger's own increments to within "
      f"3 deaths: {near}")
    out["don_walk_exact"] = bool(exact)
    out["don_walk_near"] = bool(near)

    # ---- shares -------------------------------------------------------------------
    s_619 = DON619_COMMUNITY / DON619_TOTAL
    s_622 = DON622_COMMUNITY / DON622_TOTAL
    # DON625's share is re-based on the LEDGER's own increment so the weights and the
    # shares use the same denominator.
    inc_625 = walk["DON625"]["repo_increment"]        # 2026-10-21 .. 2026-11-03
    s_625 = DON625_COMMUNITY / inc_625
    # DON630's window OVERLAPS DON625's on 2026-10-28 .. 2026-11-03.  Deconvolve:
    #   overlap deaths  = D(DON625_ASOF) - D(DON630_WINDOW_START_PREV)
    #   overlap community = overlap deaths * s_625   (the only measured share covering it)
    #   residual window = 2026-11-04 .. DON630_ASOF
    overlap_deaths = d_at(DON625_ASOF) - d_at(DON630_WINDOW_START_PREV)
    overlap_comm = overlap_deaths * s_625
    resid_deaths = d_at(DON630_ASOF) - d_at(DON625_ASOF)
    resid_comm = DON630_COMMUNITY - overlap_comm
    s_630_resid = resid_comm / resid_deaths
    P(f"\n    DECONVOLUTION of DON630 against the overlapping DON625 window:")
    P(f"       DON625 window {DON625_WINDOW_START_PREV}+1 .. {DON625_ASOF}: ledger "
      f"{inc_625:.0f} deaths, {DON625_COMMUNITY} in communities -> share {s_625:.5f}")
    P(f"       overlap {DON630_WINDOW_START_PREV}+1 .. {DON625_ASOF}: "
      f"{overlap_deaths:.0f} deaths; community at DON625's share = {overlap_comm:.1f}")
    P(f"       DON630 window total {walk['DON630']['repo_increment']:.0f} ledger deaths, "
      f"{DON630_COMMUNITY} in communities")
    P(f"       residual {DON625_ASOF}+1 .. {DON630_ASOF}: {resid_deaths:.0f} deaths, "
      f"{resid_comm:.1f} in communities -> DERIVED share {s_630_resid:.5f}")
    out["s_619"], out["s_622"] = s_619, s_622
    out["s_625"], out["s_630_resid"] = float(s_625), float(s_630_resid)
    out["s_s1"] = S1_SHARE
    out["overlap_deaths"] = float(overlap_deaths)
    out["resid_deaths"] = float(resid_deaths)

    d_s1 = d_at(S1_ASOF)
    d_619_start = walk["DON619"]["implied_start"]
    d_619_end = walk["DON619"]["D_end"]
    d_622_end = walk["DON622"]["D_end"]
    d_625_end = walk["DON625"]["D_end"]
    d_630_end = walk["DON630"]["D_end"]
    segs = [
        ("start .. 2026-08-21 (S1)", d_s1, S1_SHARE, "measured, MMWR"),
        ("2026-08-22 .. 2026-09-24 (gap)", d_619_start - d_s1, None,
         "UNMEASURED - interpolated"),
        (f"2026-09-25 .. {DON619_ASOF} (DON619)", d_619_end - d_619_start, s_619,
         "measured, WHO DON619"),
        (f"2026-10-07 .. {DON622_ASOF} (DON622)", d_622_end - d_619_end, s_622,
         "measured, WHO DON622"),
        (f"2026-10-21 .. {DON625_ASOF} (DON625)", d_625_end - d_622_end, s_625,
         "measured, WHO DON625 (NEW)"),
        (f"2026-11-04 .. {DON630_ASOF} (DON630 resid.)", d_630_end - d_625_end,
         s_630_resid, "DERIVED from WHO DON630 (NEW)"),
        (f"{DON630_ASOF + dt.timedelta(days=1)} .. {anchor} (tail)", aD - d_630_end,
         None, "UNMEASURED - carries the DON630 residual"),
    ]
    P("\n    death-weighted CUMULATIVE out-of-centre share of CONFIRMED deaths:")
    for lbl, w, sh, note in segs:
        P(f"      {lbl:46s} deaths {w:7.0f}   share "
          f"{'--   ' if sh is None else f'{sh:.4f}'}   ({note})")
    out["s_segments"] = [(lbl, float(w), sh, note) for lbl, w, sh, note in segs]
    out["s_weights"] = {
        "pre_s1": float(d_s1),                        # start .. 2026-08-21
        "gap": float(d_619_start - d_s1),             # 2026-08-22 .. 2026-09-24
        "don619": float(d_619_end - d_619_start),     # 2026-09-25 .. 2026-10-06
        "don622": float(d_622_end - d_619_end),       # 2026-10-07 .. 2026-10-20
        "don625": float(d_625_end - d_622_end),       # 2026-10-21 .. 2026-11-03
        "don630": float(d_630_end - d_625_end),       # 2026-11-04 .. 2026-11-17
        "tail": float(aD - d_630_end),                # 2026-11-18 .. anchor
    }
    out["aD_check"] = float(sum(w for _, w, _, _ in segs))
    unmeas = out["s_weights"]["gap"] + out["s_weights"]["tail"]
    out["s_unmeasured_frac"] = float(unmeas / aD)
    out["s_derived_frac"] = float(out["s_weights"]["don630"] / aD)
    P(f"      segment weights sum to {out['aD_check']:.0f} against the anchor's "
      f"{aD:.0f}  (difference {out['aD_check'] - aD:+.0f})")
    P(f"      deaths in UNMEASURED segments: {unmeas:.0f} / {aD:.0f} = "
      f"{100 * unmeas / aD:.1f}%   (prior run "
      f"{100 * PRIOR_RUN['s_unmeasured_frac']:.1f}%)")
    P(f"      deaths in the DERIVED (deconvolved) segment: "
      f"{out['s_weights']['don630']:.0f} = {100 * out['s_derived_frac']:.1f}%")
    out["don_staleness_days"] = (anchor - DON630_ASOF).days
    P(f"      staleness of the newest MEASURED share (DON630, {DON630_ASOF}): "
      f"{out['don_staleness_days']} d at the anchor   (prior run 25 d)")

    # ===== (9b) THE CARRIED-FORWARD RULE: a STANDING, already-settled validation ====
    P("\n(9b) THE CARRIED-FORWARD RULE FOR THE UNMEASURED TAIL")
    carried = PRIOR_RUN["carried_tail_share"]
    out["prior_carried_share"] = float(carried)
    out["prior_tail_measured_share"] = float(PRIOR_RUN["carried_tail_scored"])
    out["prior_tail_deaths"] = float(PRIOR_RUN["carried_tail_deaths"])
    P(f"    settled a week ago: the 2026-11-17 run carried DON622's {carried:.5f} across "
      f"{PRIOR_RUN['carried_tail_deaths']:.0f} deaths (2026-10-21 .. 2026-11-14); the two "
      f"reports that then arrived measured that same ground at "
      f"{PRIOR_RUN['carried_tail_scored']:.5f} -- error "
      f"{PRIOR_RUN['carried_tail_scored'] - carried:+.5f}, i.e. "
      f"{100 * abs(PRIOR_RUN['carried_tail_scored'] - carried) / carried:.2f}% relative.")
    P("    That score is a PERMANENT fact about the rule and is NOT re-earned this run.")
    P(f"    This run the rule is applied again, to a tail of {out['s_weights']['tail']:.0f} "
      f"deaths over {(anchor - DON630_ASOF).days} days "
      f"({100 * out['s_weights']['tail'] / aD:.1f}% of the cumulative total), because "
      f"section (15) VERIFIES that no newer DON exists.  The tail is 4.2x bigger than "
      f"last run's 97 deaths, so the COVERAGE and STALENESS credits taken last run are "
      f"partly handed back (CONF_KNOWN_SD), while the VALIDATION credit above is kept.")
    out["tail_days"] = (anchor - DON630_ASOF).days

    # ===== (10) the 2026-10-30 harmonisation event -- does it recur? =================
    P("\n(10) THE 2026-10-30 HARMONISATION EVENT -- STILL RESOLVED, AND NOT REPEATED")
    day30 = dt.date(2026, 10, 30)
    carried_d30 = d["D_obs"].get(day30)
    confl30 = [df for e in meta.get("github_parser_conflicts", [])
               if e["date"] == "2026-10-30" for df in e["differences"]]
    claimed_d30 = None
    for df in confl30:
        if df["column"] == "national_cumulative_confirmed_deaths":
            claimed_d30 = df["parser_value"]
    gap314 = (float(claimed_d30) - float(carried_d30)
              if (claimed_d30 is not None and carried_d30 is not None) else None)
    P(f"    repository carries D(2026-10-30) = "
      f"{'(blank)' if carried_d30 is None else f'{carried_d30:.0f}'}; metadata records "
      f"the rejected scrape claim {claimed_d30}")
    if gap314 is not None:
        P(f"    rejected minus carried = {gap314:.0f}  (ECDC's stated 314 harmonisation "
          f"deaths: {abs(gap314 - 314) < 0.5})")
    P(f"    conflicts after 2026-11-06 = {out['new_conflicts'] or 'NONE'}  -> no new "
      f"mirror-vs-scrape conflict for 23 days")
    out["anomaly_1030"] = {"carried_D": carried_d30, "harmonisation_gap": gap314,
                           "equals_ecdc_314": bool(gap314 is not None
                                                   and abs(gap314 - 314) < 0.5),
                           "repeated": bool(out["new_conflicts"])}

    # ========= (11) external corroboration of the repository (counts NOT imported) =====
    P("\n(11) EXTERNAL CORROBORATION of the repository's own rows (no count is imported)")
    j_ecdc = ix[ECDC_ASOF]
    got = {"C": float(C[j_ecdc]), "D": float(D[j_ecdc]),
           "R": float(d["R_obs"].get(ECDC_ASOF, float("nan"))),
           "I": float(iso.get(ECDC_ASOF, float("nan")))}
    agree = {}
    for k, v in ECDC_CLAIMS.items():
        agree[k] = bool(abs(got[k] - v) < 0.5)
        P(f"    ECDC (update 2026-11-26, data to) {ECDC_ASOF} {k}: repository "
          f"{got[k]:.0f}  vs stated {v}  -> "
          f"{'MATCH' if agree[k] else 'DIFFERS'}")
    out["ecdc_agree"] = agree
    out["ecdc_matches_anchor_row"] = bool(ECDC_ASOF == anchor and all(agree.values()))
    out["ecdc_all_four_match"] = bool(all(agree.values()))
    out["ecdc_lag_days"] = (anchor - ECDC_ASOF).days
    j_don = ix[DON630_ROW_ASOF]
    gotd = {"C": float(C[j_don]), "D": float(D[j_don]),
            "R": float(d["R_obs"].get(DON630_ROW_ASOF, float("nan")))}
    agreed = {}
    for k, v in DON630_ROW_CLAIMS.items():
        agreed[k] = bool(abs(gotd[k] - v) < 0.5)
        P(f"    WHO DON630 {DON630_ROW_ASOF} {k}: repository {gotd[k]:.0f}  vs stated "
          f"{v}  -> {'MATCH' if agreed[k] else 'DIFFERS'}")
    out["don630_agree"] = agreed
    P(f"    X1's stated confirmed denominator at {X1_CUTOFF}: {X1_CLAIMED_CONFIRMED} vs "
      f"repository {out['C_at_x1_cutoff']:.0f} -> "
      f"{'MATCH' if out['x1_denominator_matches'] else 'DIFFERS'}  "
      f"(its cut-off {X1_CUTOFF} is {out['x1_vintage_lag_days']} d before the anchor)")
    P("    (recorded as corroboration that the external sources are reading the SAME "
      "ledger; no external count enters any arithmetic)")

    # ========= (12) the ECDC contact-follow-up indicator series: a TENTH reading =======
    P("\n(12) ECDC CONTACT-FOLLOW-UP SERIES -- ELEVEN READINGS")
    prev = None
    for ds, v in ECDC_CONTACT_FU:
        chg = "" if prev is None else f"   {100 * (v - prev):+5.1f} pp"
        tag = "   <-- the 2026-11-09 outlier" if ds == ECDC_FU_DIP_DATE else ""
        tag = tag or ("   <-- NEW this run" if ds == "2026-11-26" else "")
        P(f"       ECDC update {ds}:  {100 * v:5.1f}%{chg}{tag}")
        prev = v
    fu = dict(ECDC_CONTACT_FU)
    fu0 = ECDC_CONTACT_FU[0][1]
    post = [fu[k] for k in ECDC_FU_POST_DIP]
    fu_now = float(np.mean(post))
    out["contact_fu"] = [(ds, float(v)) for ds, v in ECDC_CONTACT_FU]
    out["contact_fu_prev"] = float(fu0)
    out["contact_fu_post_dip"] = [float(v) for v in post]
    out["contact_fu_now"] = fu_now
    out["contact_fu_ratio"] = float(fu_now / fu0)
    others = [v for ds, v in ECDC_CONTACT_FU if ds != ECDC_FU_DIP_DATE]
    mu, sd = float(np.mean(others)), float(np.std(others, ddof=1))
    out["dip_z"] = (fu[ECDC_FU_DIP_DATE] - mu) / sd
    P(f"    the ten readings OTHER than {ECDC_FU_DIP_DATE}: mean {100 * mu:.1f}%, "
      f"sd {100 * sd:.1f} pp; the dip sits {out['dip_z']:+.2f} sd from that mean")
    P(f"    robust current level = mean of the SIX readings after the dip "
      f"({[f'{100 * v:.1f}%' for v in post]}) = {100 * fu_now:.2f}%  "
      f"(five-reading mean last run 82.16%)")
    P(f"    ratio applied by the nowcast = {fu_now:.4f} / {fu0:.4f} = "
      f"{out['contact_fu_ratio']:.5f}   [last run {PRIOR_RUN['legA_fu_ratio']:.5f}]")
    P("    WHO's SEPARATELY DEFINED indicator (average daily proportion of contacts seen "
      "over the previous 14 days, threshold 95%), for independent corroboration only:")
    for lbl, v in WHO_CONTACT_SEEN:
        P(f"       {lbl:22s} {100 * v:5.1f}%")
    out["who_contact_seen"] = [(lbl, float(v)) for lbl, v in WHO_CONTACT_SEEN]
    P("    DON630's PROVINCIAL follow-up rates (the heterogeneity the national figure "
      "hides):")
    for k, v in sorted(WHO_FU_BY_PROVINCE.items(), key=lambda t: t[1]):
        P(f"       {k:14s} {100 * v:5.0f}%")
    out["who_fu_by_province"] = dict(WHO_FU_BY_PROVINCE)
    P("    GEOGRAPHIC DIFFUSION (ECDC 2026-11-26 provincial split; SHARES only):")
    tot_c = sum(ECDC_PROV_CASES.values())
    tot_d = sum(ECDC_PROV_DEATHS.values())
    P(f"       the provincial case split sums to {tot_c} and the death split to {tot_d}; "
      f"the repository's {ECDC_ASOF} row reads {got['C']:.0f} / {got['D']:.0f} -> "
      f"internally consistent: {tot_c == int(got['C']) and tot_d == int(got['D'])}")
    for k in sorted(ECDC_PROV_CASES, key=lambda x: -ECDC_PROV_CASES[x]):
        P(f"       {k:12s} cases {ECDC_PROV_CASES[k]:6d} ({100 * ECDC_PROV_CASES[k] / tot_c:5.2f}%)"
          f"   deaths {ECDC_PROV_DEATHS[k]:5d}   contact follow-up "
          f"{100 * WHO_FU_BY_PROVINCE.get(k, float('nan')):5.0f}%")
    out["ituri_case_share"] = ECDC_PROV_CASES["Ituri"] / tot_c
    out["nk_case_share"] = ECDC_PROV_CASES["Nord-Kivu"] / tot_c
    out["prov_split_consistent"] = bool(tot_c == int(got["C"]) and tot_d == int(got["D"]))
    out["health_zones"] = ECDC_HEALTH_ZONES
    P(f"       Ituri share of cumulative confirmed cases "
      f"{100 * PRIOR_ITURI_CASE_SHARE:.1f}% -> {100 * out['ituri_case_share']:.2f}%; "
      f"Nord-Kivu {100 * out['nk_case_share']:.2f}% and growing, with contact follow-up "
      f"{100 * WHO_FU_BY_PROVINCE['Nord-Kivu']:.0f}% against Ituri's "
      f"{100 * WHO_FU_BY_PROVINCE['Ituri']:.0f}%")
    P(f"       health zones affected: {ECDC_HEALTH_ZONES[0]} of {ECDC_HEALTH_ZONES[1]} "
      f"(68 last run)")

    # ========= (13) the security shock, as a published SHARE ==========================
    P("\n(13) SECURITY -- the Cantine-Aloya contact loss, expressed as a share")
    frac_lost = CONTACTS_LOST_SECURITY / CONTACTS_UNDER_FU_DON622
    out["security_contacts_lost_frac"] = float(frac_lost)
    P(f"    WHO DG, third IHR Emergency Committee, 2026-11-17: 'more than 1000 contacts "
      f"were lost to follow-up' in the Cantine-Aloya attack")
    P(f"    WHO DON622's last published national contact pool: "
      f"{CONTACTS_UNDER_FU_DON622} under follow-up")
    P(f"    => share of the national contact pool lost in one incident = "
      f"{CONTACTS_LOST_SECURITY}/{CONTACTS_UNDER_FU_DON622} = {frac_lost:.5f}")
    P("    Both are CONTACT counts, not case or death counts; only the ratio is used, "
      "and only to damp D5 leg A (section 4.7 of the write-up).")
    P(f"    WHO news release 2026-11-27 (third IHR EC temporary recommendations, issued "
      f"2026-11-25): PHEIC MAINTAINED; 'Insecurity remains a significant obstacle to "
      f"efforts to contain the outbreak'; WHO has verified at least "
      f"{WHO_VERIFIED_ATTACKS} attacks on health care in the DRC.  A count of ATTACKS, "
      f"reported only -- it enters no arithmetic.")
    out["who_verified_attacks"] = WHO_VERIFIED_ATTACKS
    P("\n    RE-MEASUREMENT OF THE CONTACT-ROUTE DETECTION SHARE (F_CONTACT_ROUTE):")
    P(f"       WHO Rapid Risk Assessment v5, published 2026-11-25, data cut-off "
      f"{RRA_V5_CUTOFF}: 'More than {100 * RRA_V5_OUTSIDE_CONTACT_LISTS:.0f}% of newly "
      f"reported infections continue to be detected outside known contact lists.'")
    P(f"       => at most {100 * (1 - RRA_V5_OUTSIDE_CONTACT_LISTS):.0f}% are detected "
      f"THROUGH the contact route, against the build's F_CONTACT_ROUTE = "
      f"{F_CONTACT_ROUTE_PRIOR_SOURCE:.2f} taken from the second IHR EC of 2026-08-28.")
    P(f"       The only previous measurement was thirteen weeks old at last run's anchor; "
      f"it is now re-confirmed at a cut-off {(anchor - RRA_V5_CUTOFF).days} days before "
      f"this anchor.  The parameter is HELD, but it is no longer stale.")
    out["f_contact_route_remeasured"] = float(1 - RRA_V5_OUTSIDE_CONTACT_LISTS)
    out["f_contact_route_staleness_days"] = (anchor - RRA_V5_CUTOFF).days

    # ===== (14) SCORING last run's direction assignment for the isolation census =====
    P("\n(14) THE ISOLATION CENSUS -- SCORING the direction assigned by the 2026-11-24 run")
    P(f"    the 2026-11-24 run read the census SURGE (1681 -> {PRIOR_RUN['iso_census']:.0f}, "
      f"funnel ratio 15.61 d -> {PRIOR_RUN['funnel']:.2f} d) as a DELAY signal -- the "
      f"late-reporting task's object -- rather than as alerts never confirmed, and so "
      f"HELD D5 leg B's mean and its sd.")
    P(f"    census now {iso.get(anchor, float('nan')):.0f} at the anchor; funnel ratio "
      f"{out['funnel_anchor']:.2f} d, against {PRIOR_RUN['funnel']:.2f} d last run")
    P(f"    census over the previous week {[f'{v:.0f}' for v in out['iso_prev_week']]} -> "
      f"over the anchor week {[f'{v:.0f}' for v in iso_recent]}")
    peak = max(v for _, v, _, _ in fun)
    out["iso_peak"] = float(peak)
    out["iso_anchor"] = float(iso.get(anchor, float("nan")))
    out["iso_drawdown"] = float(1 - out["iso_anchor"] / peak)
    P(f"    peak census in the window {peak:.0f} -> anchor {out['iso_anchor']:.0f}: a "
      f"drawdown of {100 * out['iso_drawdown']:.0f}% in {(anchor - dt.date(2026, 11, 21)).days} days")
    P("    VERDICT, stated with its caveat.  What last run's PESSIMISTIC reading required "
      "was a pool of alerts accumulating towards never being confirmed.  That is ruled "
      "out: the pool did not accumulate.  Over 2026-11-20 .. the anchor the census fell "
      f"{2036 - out['iso_anchor']:.0f} while confirmations ran at "
      f"{(aC - 11762) / 9:.1f}/d against the 63.7/d of the previous week, i.e. the pool "
      "drained partly INTO confirmations and partly out of the system.  CAVEAT: most of "
      "the fall happened on ONE day (2026-11-22 -> 2026-11-23, 2124 -> 1161, -45%), "
      "which is as consistent with an administrative re-count or a definitional change "
      "as with a backlog clearing, and in any case a suspect discharged as NEGATIVE is "
      "not a missed case at all.  So the census identifies ascertainment only weakly in "
      "EITHER direction; what it does do is exclude the most pessimistic reading.  "
      "Consequence: D5 leg B's MEAN is HELD (S1 is now fourteen weeks old and nothing "
      "re-measures alert testing) and its sd is narrowed only modestly, with the "
      "case-side structural shock narrowed by a correspondingly small amount.")
    P(f"    co-moving streams over the same fortnight (M7): confirmations "
      f"{rate(C, ia - 14):.1f} -> {rate(C, ia):.1f}/d, deaths {rate(D, ia - 14):.1f} -> "
      f"{rate(D, ia):.1f}/d, recoveries {rate(R, ia - 14):.1f} -> {rate(R, ia):.1f}/d")
    out["in_centre_share_trend"] = (float(1 - s_625), float(1 - s_630_resid))

    # ===== (15) VERIFYING the absence of a newer DON, by ITEM-URL probe ===============
    P("\n(15) DON ITEM-URL PROBE -- verifying, not assuming, that no newer BDBV DON exists")
    P("    The 2026-11-24 run established that WHO's DON LISTING page returns no results "
      "at all, which is how DON625 was missed by three consecutive runs.  Item URLs are "
      "therefore probed directly at https://www.who.int/emergencies/disease-outbreak-news"
      "/item/2026-DON<n>:")
    for n in sorted(DON_PROBE):
        code, mine = DON_PROBE[n]
        P(f"       2026-DON{n}: HTTP {code}"
          f"{'   <- this outbreak (the newest death-location split)' if mine else ''}"
          f"{'   (does not exist)' if code == 404 else ''}")
    newest = max(n for n, (c, m) in DON_PROBE.items() if m)
    first404 = min(n for n, (c, m) in DON_PROBE.items() if c == 404)
    out["don_probe"] = {int(k): v for k, v in DON_PROBE.items()}
    out["newest_bdbv_don"] = int(newest)
    out["first_absent_don"] = int(first404)
    P(f"    => the newest BDBV DON is DON{newest} (2026-11-20, data as of {DON630_ASOF}); "
      f"DON{first404} and above do not exist at this cutoff.")
    P("    This is now a VERIFIED absence.  It does not restore the coverage the growing "
      "tail costs, but it does mean the tail is a property of WHO's publication cadence "
      "rather than of this build's search.")

    return out


if __name__ == "__main__":
    build(verbose=True)
