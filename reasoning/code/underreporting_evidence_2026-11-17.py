"""
EVIDENCE / DIAGNOSTICS for the present-state UNDERREPORTING (ascertainment) nowcast.
2026 Bundibugyo EVD outbreak, DR Congo.  forecast_date 2026-11-17.

Computes, from `data/processed/` ONLY, every current-outbreak quantity the nowcast uses.
Writes no forecast; it is imported by `underreporting_nowcast_2026-11-17.py`, which turns
these into distributions.

TARGET (restated, because it drives every choice below)
    Of all TRUE BDBV cases / deaths in DRC that occurred up to anchor_date -- by symptom
    onset for cases, by date of death for deaths -- the fraction EVER reported as a
    confirmed case / confirmed death, INCLUDING reports that arrive after the anchor.
    Reports still in transit are NOT underreporting here; they belong to the separate
    late-reporting (backfill) task.  There are no +1..+4 horizons.

ANCHOR RULE (from the task, applied literally)
    anchor_date = the latest date on or before the 2026-11-17T00:00Z cutoff on which the
    DRC series reports either cumulative confirmed cases or deaths.  Re-derived from the
    file below, not asserted.

PROVENANCE THIS RUN -- THE FIRST FULLY MIRROR-CARRIED ANCHOR SINCE 2026-09-15
    The authoritative GitHub mirror advanced 2026-11-06 -> 2026-11-14, i.e. all the way
    to the anchor date itself.  Consequences, all checked automatically below:
      (a) the anchor row is MIRROR-carried, not scrape-supplied: frontier gap = 0 days
          (one day last run, two the run before, three before that) -- section (1);
      (b) the 2026-11-10 run's anchor row (2026-11-07, C 10920 / D 5323) was SCRAPE-
          supplied then and should now be mirror-carried with identical values --
          section (2).  That would be a FIFTH consecutive clean retrospective validation;
      (c) the standing `insp_fallback` entry (2026-11-14, SitRep n.184) carries an EMPTY
          `values` dict -- the grid scrape supplied nothing at all, so no scrape value
          enters this run's series beyond the mirror frontier.
    2026-11-02 carries NO row in the CSV and is interpolated onto the daily grid by the
    vetted loader (section 1).

SECTION (12) THIS RUN -- THE ECDC CONTACT-FOLLOW-UP SERIES RETRACES
    Last run's single largest judgement move (D5 leg A 0.750 -> 0.735) rested on ECDC's
    contact-follow-up indicator falling to 69.8% on 2026-11-09, a 12.9 pp step in three
    days that the write-up itself flagged as "large, unexplained and unreplicated"
    (uncertainty #5: "If that step is a data artefact, leg A should not have moved").
    Four further readings have since been published -- 79.7%, 85.5%, 80.9%, 83.1% -- so
    the step did NOT persist.  Section (12) records the full nine-reading series, tests
    whether 69.8% is an outlier against the rest, and computes the robust level (the mean
    of the four post-dip readings) that the nowcast now applies.

METHODS (external; each cited with a URL and a fetch date in
         reasoning/2026-11-17_underreporting-full.md)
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

FORECAST_DATE = dt.date(2026, 11, 17)
CUTOFF_DATE = dt.date(2026, 11, 17)       # information cutoff 2026-11-17T00:00Z
PRIOR_ANCHOR = dt.date(2026, 11, 7)       # the 2026-11-10 run's anchor

# What the 2026-11-10 run published, so this run can be scored against the ledger as it
# now stands.  Used ONLY for validation; never as an input value.
PRIOR_RUN = {
    "anchor": "2026-11-07", "C": 10920, "D": 5323, "I": 1010, "R": 2940,
    "p_obs": 0.4987, "kappa": 0.5768, "resolved_share": 0.7567,
    "rho_c": 0.552, "rho_d": 0.714, "funnel": 15.61,
    "p_bench": 0.370, "d4": 0.608, "conf_known": 0.844, "known_true": 0.838,
    "crude_cfr": 0.4875, "d_over_resolved": 0.6442,
    "d6_mult": 2.0712, "case_rate7": 64.7, "death_rate7": 31.4,
    "s_out_etu": 0.6402, "theta_range": (0.493, 0.518),
    "s_unmeasured_frac": 0.350, "legA": 0.735,
}

# --------------------------------------------------------------------------------------
# EXTERNAL COMPOSITION SHARES (web; see section 9).  These are SHARES, never counts.
# Each is cited with a URL and a fetch date in the reasoning document.
#   X4 = WHO DON 2026-DON619, report date 2026-10-08:  "264 of the 372 reported deaths
#        occurred in communities and 108 in treatment centres".
#   X7 = WHO DON 2026-DON622, published 2026-10-23, data as of 2026-10-20:  "Of the 482
#        deaths reported since the 8 October update, 307 occurred in communities and 175
#        in treatment centres".
#   S1 = Kabasele D. et al., MMWR 2026;75:554-556, indicators as of 2026-08-21:  "59% of
#        confirmed Ebola deaths are occurring outside an ETU (target = 0%)".
# Searches on 2026-11-17 again found NO WHO DON after DON622 -- a THIRD consecutive week
# with no new death-location split -- so the unmeasured TAIL segment grows again, 636 ->
# 881 confirmed deaths, and the newest measured share is 25 days stale at this anchor.
# --------------------------------------------------------------------------------------
DON619_COMMUNITY, DON619_TOTAL = 264, 372     # share only
DON622_COMMUNITY, DON622_TOTAL = 307, 482     # share only
S1_SHARE, S1_ASOF = 0.59, dt.date(2026, 8, 21)
DON619_ASOF = dt.date(2026, 10, 6)            # claimed window END, to be TESTED
DON622_ASOF = dt.date(2026, 10, 20)           # claimed window END, to be TESTED

# X1 (epiforecasts) vintage read this run: data cut-off 2026-11-09, pages updated
# 2026-11-16.  Only the DATE is used here, to pull the repository's own confirmed total at
# that date for the vintage-lag diagnostic and the corroboration check.
X1_CUTOFF = dt.date(2026, 11, 9)
X1_CLAIMED_CONFIRMED = 11042                  # X1's own stated denominator, for cross-check
# ECDC event-page update of 2026-11-16 states DRC figures "as of 15 November 2026", with
# case and death data "up until 14 November": 11 376 confirmed cases, 5 568 related
# deaths, 1 681 hospitalised in isolation, 3 083 recovered -- i.e. ECDC independently
# publishes ALL FOUR of this run's ANCHOR-ROW values, on the anchor date, for a SECOND
# consecutive week.  Used only as external CORROBORATION (section 11); no ECDC count
# enters any arithmetic.
ECDC_ASOF = dt.date(2026, 11, 14)
ECDC_CLAIMS = {"C": 11376, "D": 5568, "I": 1681, "R": 3083}
# WHO AFRO Weekly External Situation Report 25, data as of 2026-11-07, states that "close
# to 390 confirmed cases were added" in the reporting period since report 24 (data as of
# 2026-11-01).  That is a DIFFERENCE, not a count; it is checked in section (11) against
# the repository's own 2026-11-01 -> 2026-11-07 increment.  Corroboration only.
AFRO25_FROM, AFRO25_TO = dt.date(2026, 11, 1), dt.date(2026, 11, 7)
AFRO25_CLAIMED_ADDED = 390                    # "close to 390", tolerance below
# ECDC's "% of identified case contacts under follow-up in the affected provinces" --
# the SAME indicator, same source, NINE consecutive readings.  A SURVEILLANCE INDICATOR,
# not a count.  Section (12); it drives the D5 leg-A adjustment in the nowcast.
ECDC_CONTACT_FU = [("2026-10-30", 0.872), ("2026-11-03", 0.840), ("2026-11-05", 0.839),
                   ("2026-11-06", 0.827), ("2026-11-09", 0.698), ("2026-11-11", 0.797),
                   ("2026-11-12", 0.855), ("2026-11-13", 0.809), ("2026-11-16", 0.831)]
# The four readings published AFTER the 2026-11-09 dip; their mean is the robust level
# the nowcast applies (a single reading has now demonstrably misled this build once).
ECDC_FU_POST_DIP = ["2026-11-11", "2026-11-12", "2026-11-13", "2026-11-16"]
ECDC_FU_DIP_DATE = "2026-11-09"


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
    P(f"    standing insp_fallback entry: date {fb.get('date')} "
      f"report n.{fb.get('report_number')} values {fb.get('values')}  "
      f"(EMPTY => it supplied nothing)")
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

    claimed = dv.scraped_values()
    out["claimed"] = claimed

    P("\n    RETROSPECTIVE VALIDATION of the scrape layer (the mirror advanced "
      f"2026-11-06 -> {frontier}):")
    promoted = []
    for ds in ("2026-11-07", "2026-11-08", "2026-11-09", "2026-11-10", "2026-11-11",
               "2026-11-12", "2026-11-13", "2026-11-14"):
        day = dt.date.fromisoformat(ds)
        still_scrape = ds in d["fb_dates"]
        promoted.append((ds, still_scrape, d["C_obs"].get(day), d["D_obs"].get(day)))
        P(f"      {ds}  still scrape-supplied? {still_scrape}   "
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
    P(f"    conflicts NEWER than last run's frontier (2026-11-06): "
      f"{out['new_conflicts'] or 'NONE'}")

    mono = all(bool(np.all(np.diff(x) >= -1e-9)) for x in (C, D, R))
    P(f"    all three cumulative series monotone non-decreasing: {mono}")
    out["monotone"] = mono

    led = os.path.join(REPO, "data", "processed", "outdated_INSP_reports.csv")
    rows = [l for l in open(led).read().strip().splitlines()[1:] if l]
    P(f"    superseded-SitRep ledger: {len(rows)} entries, newest move "
      f"{rows[-1].split(',')[0][:10]} ({rows[-1].split(',')[2]})")
    out["outdated_n"] = len(rows)

    # ------------------------------------------- (2) validate the PREVIOUS run's anchor
    P("\n(2) VALIDATION of the 2026-11-10 run's anchor row against the ledger as it now "
      "stands (that row was SCRAPE-supplied then; the mirror has since passed it)")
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
    P(f"    is that row still scrape-supplied? {out['prior_anchor_still_scrape']}")
    # and every other row the previous runs anchored on
    P("    all previous anchors, as the ledger now carries them:")
    prev_anchors = {"2026-10-24": None, "2026-10-27": None, "2026-10-31": (10467, 5103),
                    "2026-11-07": (10920, 5323)}
    stable = True
    for ds, exp in prev_anchors.items():
        day = dt.date.fromisoformat(ds)
        got = (d["C_obs"].get(day), d["D_obs"].get(day))
        tag = ""
        if exp is not None:
            ok = got[0] == exp[0] and got[1] == exp[1]
            stable = stable and ok
            tag = "  -> unchanged" if ok else "  -> CHANGED"
        P(f"      {ds}  C={got[0]}  D={got[1]}{tag}")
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
    for s in ("2026-09-26", "2026-10-02", "2026-10-06", "2026-10-10", "2026-10-14",
              "2026-10-18", "2026-10-21", "2026-10-24", "2026-10-27", "2026-10-29",
              "2026-10-31", "2026-11-03", "2026-11-06", "2026-11-07", "2026-11-09",
              "2026-11-11", "2026-11-12", "2026-11-13", "2026-11-14"):
        j = ix[dt.date.fromisoformat(s)]
        v = float(dv.nishiura_cfr(C[j], D[j], ci[: j + 1], f_death))
        exp_win.append((s, v))
        P(f"       {s}  {v:.4f}")
    out["expanding"] = exp_win
    recent = [v for s, v in exp_win if s >= "2026-11-06"]
    out["expanding_recent_range"] = (min(recent), max(recent))
    P(f"    range over the last seven readings (2026-11-06 ..): "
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
                   ("7 wk (09-26)", "2026-09-26"), ("5 wk (10-10)", "2026-10-10"),
                   ("4 wk (10-17)", "2026-10-17"), ("3 wk (10-24)", "2026-10-24")):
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
    for s in ("2026-10-24", "2026-10-27", "2026-10-29", "2026-10-31", "2026-11-01",
              "2026-11-03", "2026-11-05", "2026-11-06", "2026-11-07", "2026-11-08",
              "2026-11-09", "2026-11-10", "2026-11-11", "2026-11-12", "2026-11-13",
              "2026-11-14"):
        day = dt.date.fromisoformat(s)
        if day not in iso:
            continue
        j = ix[day]
        fun.append((s, float(iso[day]), rate(C, j), float(iso[day]) / rate(C, j)))
        P(f"       {s}  iso {iso[day]:5.0f}   7-d confirmations {rate(C, j):5.1f}/d   "
          f"census = {iso[day] / rate(C, j):5.2f} days of confirmations")
    out["funnel"] = fun
    iso_recent = [v for s, v, _, _ in fun if s >= "2026-11-08"]
    out["iso_recent"] = iso_recent
    P(f"    isolation census over the last week: {[f'{v:.0f}' for v in iso_recent]}  "
      f"min {min(iso_recent):.0f}  max {max(iso_recent):.0f}  "
      f"ratio {max(iso_recent) / min(iso_recent):.2f}x  -- the census has become HIGHLY "
      f"volatile and has roughly DOUBLED at the anchor")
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
    P(f"    confirmed total at the external model's cut-off {X1_CUTOFF}: "
      f"{out['C_at_x1_cutoff']:.0f}   (it states {X1_CLAIMED_CONFIRMED}; match="
      f"{out['x1_denominator_matches']})")
    P(f"    anchor total {aC:.0f}; the ledger grew "
      f"{100 * (aC / out['C_at_x1_cutoff'] - 1):.1f}% over the "
      f"{(anchor - X1_CUTOFF).days}-day vintage lag")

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

    # ============================== (9) the DON death-location cross-walk ==============
    P("\n(9) DON DEATH-LOCATION CROSS-WALK against the repository's confirmed-death column")

    def d_at(day):
        return float(D[ix[day]])

    walk = {}
    for tag, total, asof in (("DON619", DON619_TOTAL, DON619_ASOF),
                             ("DON622", DON622_TOTAL, DON622_ASOF)):
        end = d_at(asof)
        start = end - total
        hits = [str(x) for x in dates if abs(float(D[ix[x]]) - start) < 0.5
                and x in d["D_obs"]]
        walk[tag] = {"asof": asof.isoformat(), "D_end": end, "implied_start": start,
                     "matching_dates": hits}
        P(f"    {tag}: D({asof}) = {end:.0f};  {end:.0f} - {total} = {start:.0f}")
        P(f"           repository dates whose CONFIRMED-death total is exactly "
          f"{start:.0f}: {hits or 'NONE'}")
    out["don_walk"] = walk
    exact = all(walk[t]["matching_dates"] for t in walk)
    P(f"    BOTH denominators are exact confirmed-death increments: {exact}")

    d_s1 = d_at(S1_ASOF)
    d_619_start = walk["DON619"]["implied_start"]
    d_619_end = walk["DON619"]["D_end"]
    d_622_end = walk["DON622"]["D_end"]
    s_619 = DON619_COMMUNITY / DON619_TOTAL
    s_622 = DON622_COMMUNITY / DON622_TOTAL
    out["s_619"], out["s_622"], out["s_s1"] = s_619, s_622, S1_SHARE
    segs = [
        ("start .. 2026-08-21 (S1)", d_s1, S1_SHARE, "measured, MMWR"),
        ("2026-08-22 .. gap-end (gap)", d_619_start - d_s1, None,
         "UNMEASURED - interpolated"),
        (f"gap-end .. {DON619_ASOF} (DON619)", d_619_end - d_619_start, s_619,
         "measured, WHO DON619"),
        (f"{DON619_ASOF} .. {DON622_ASOF} (DON622)", d_622_end - d_619_end, s_622,
         "measured, WHO DON622"),
        (f"{DON622_ASOF} .. {anchor} (tail)", aD - d_622_end, None,
         "UNMEASURED - carries DON622"),
    ]
    P("\n    death-weighted CUMULATIVE out-of-centre share of CONFIRMED deaths:")
    for lbl, w, sh, note in segs:
        P(f"      {lbl:44s} deaths {w:7.0f}   share "
          f"{'--   ' if sh is None else f'{sh:.3f}'}   ({note})")
    out["s_segments"] = [(lbl, float(w), sh, note) for lbl, w, sh, note in segs]
    out["s_weights"] = {
        "pre_s1": float(d_s1),                       # start .. 2026-08-21
        "gap": float(d_619_start - d_s1),            # 2026-08-22 .. 2026-09-24
        "don619": float(d_619_end - d_619_start),    # 2026-09-25 .. 2026-10-06
        "don622": float(d_622_end - d_619_end),      # 2026-10-07 .. 2026-10-20
        "tail": float(aD - d_622_end),               # 2026-10-21 .. anchor
    }
    out["don_walk_exact"] = bool(exact)
    out["aD_check"] = float(sum(w for _, w, _, _ in segs))
    unmeas = out["s_weights"]["gap"] + out["s_weights"]["tail"]
    out["s_unmeasured_frac"] = float(unmeas / aD)
    P(f"      segment weights sum to {out['aD_check']:.0f} against the anchor's "
      f"{aD:.0f}  (difference {out['aD_check'] - aD:+.0f})")
    P(f"      deaths in UNMEASURED segments: {unmeas:.0f} / {aD:.0f} = "
      f"{100 * unmeas / aD:.1f}%   (prior run "
      f"{100 * PRIOR_RUN['s_unmeasured_frac']:.1f}%)")
    P(f"      staleness of the newest MEASURED share (DON622, {DON622_ASOF}): "
      f"{(anchor - DON622_ASOF).days} d at the anchor")
    out["don622_staleness_days"] = (anchor - DON622_ASOF).days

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
    P(f"    NO new death-column conflict has appeared since: conflicts after 2026-11-06 "
      f"= {out['new_conflicts'] or 'NONE'}")
    P("    monotone death path across the window now reads "
      + " -> ".join(f"{float(D[ix[dt.date(2026, 10, x)]]):.0f}" for x in (29, 30, 31)))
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
        P(f"    {ECDC_ASOF} {k}: repository {got[k]:.0f}  vs ECDC-stated {v}  -> "
          f"{'MATCH' if agree[k] else 'DIFFERS'}")
    out["ecdc_agree"] = agree
    out["ecdc_matches_anchor_row"] = bool(ECDC_ASOF == anchor and all(agree.values()))
    P(f"    ECDC's as-of date IS this run's anchor date: {ECDC_ASOF == anchor}; all four "
      f"columns match: {all(agree.values())}  -> a SECOND consecutive same-date external "
      f"corroboration, this time of a MIRROR-carried anchor row")
    added = float(C[ix[AFRO25_TO]] - C[ix[AFRO25_FROM]])
    out["afro25_added_repo"] = added
    out["afro25_agree"] = bool(abs(added - AFRO25_CLAIMED_ADDED) <= 10)
    P(f"    AFRO sitrep 25 ('close to {AFRO25_CLAIMED_ADDED} confirmed cases were added' "
      f"between sitrep 24 at {AFRO25_FROM} and sitrep 25 at {AFRO25_TO}): the repository's "
      f"own increment is {added:.0f}  -> "
      f"{'CONSISTENT' if out['afro25_agree'] else 'DIFFERS'}  (a DIFFERENCE, not a count)")
    P(f"    X1's stated confirmed denominator at {X1_CUTOFF}: {X1_CLAIMED_CONFIRMED} vs "
      f"repository {out['C_at_x1_cutoff']:.0f} -> "
      f"{'MATCH' if out['x1_denominator_matches'] else 'DIFFERS'}")
    P("    (recorded as corroboration that the external sources are reading the SAME "
      "ledger; no external count enters any arithmetic)")

    # ========= (12) the ECDC contact-follow-up indicator series: IT RETRACED ===========
    P("\n(12) ECDC CONTACT-FOLLOW-UP SERIES -- NINE READINGS; THE 2026-11-09 DIP RETRACED")
    P("    '% of identified case contacts under follow-up in the affected provinces' --")
    prev = None
    for ds, v in ECDC_CONTACT_FU:
        chg = "" if prev is None else f"   {100 * (v - prev):+5.1f} pp"
        tag = "   <-- last run's decisive reading" if ds == ECDC_FU_DIP_DATE else ""
        tag = tag or ("   <-- NEW this run" if ds > ECDC_FU_DIP_DATE else "")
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
    out["contact_fu_monotone_down"] = bool(
        all(ECDC_CONTACT_FU[i + 1][1] <= ECDC_CONTACT_FU[i][1]
            for i in range(len(ECDC_CONTACT_FU) - 1)))
    P(f"    still monotone non-increasing (last run's premise): "
      f"{out['contact_fu_monotone_down']}  -> FALSIFIED: the series turned")
    others = [v for ds, v in ECDC_CONTACT_FU if ds != ECDC_FU_DIP_DATE]
    mu, sd = float(np.mean(others)), float(np.std(others, ddof=1))
    z = (fu[ECDC_FU_DIP_DATE] - mu) / sd
    out["dip_z"] = z
    P(f"    the eight readings OTHER than {ECDC_FU_DIP_DATE}: mean {100 * mu:.1f}%, "
      f"sd {100 * sd:.1f} pp; the dip sits {z:+.2f} sd from that mean -> an OUTLIER")
    P(f"    robust current level = mean of the four readings AFTER the dip "
      f"({[f'{100 * v:.1f}%' for v in post]}) = {100 * fu_now:.1f}%")
    P(f"    ratio applied by the nowcast = {fu_now:.4f} / {fu0:.4f} = "
      f"{out['contact_fu_ratio']:.4f}   [last run applied 0.698/0.872 = 0.8005]")
    P("    COUNTER-SIGNAL from the ledger itself (M7): if CASE ascertainment were falling "
      "relative to death ascertainment, the incremental CFR should RISE.")
    for w in (7, 14, 21):
        P(f"       incremental CFR over the last {w:2d} d = {rates[w][2]:.4f}  "
          f"(crude {aD / aC:.4f})")
    P("    Last run damped the move by half on exactly this conflict.  The damping was "
      "right in direction and too SMALL in the other direction: the signal itself has "
      "now largely reversed, so this run re-raises leg A toward -- but not back to -- "
      "its pre-dip level and keeps the widened spread.")

    return out


if __name__ == "__main__":
    build(verbose=True)
