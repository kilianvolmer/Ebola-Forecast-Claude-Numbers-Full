"""
EVIDENCE / DIAGNOSTICS for the present-state UNDERREPORTING (ascertainment) nowcast.
2026 Bundibugyo EVD outbreak, DR Congo.  forecast_date 2026-11-10.

Computes, from `data/processed/` ONLY, every current-outbreak quantity the nowcast uses.
Writes no forecast; it is imported by `underreporting_nowcast_2026-11-10.py`, which turns
these into distributions.

TARGET (restated, because it drives every choice below)
    Of all TRUE BDBV cases / deaths in DRC that occurred up to anchor_date -- by symptom
    onset for cases, by date of death for deaths -- the fraction EVER reported as a
    confirmed case / confirmed death, INCLUDING reports that arrive after the anchor.
    Reports still in transit are NOT underreporting here; they belong to the separate
    late-reporting (backfill) task.  There are no +1..+4 horizons.

ANCHOR RULE (from the task, applied literally)
    anchor_date = the latest date on or before the 2026-11-10T00:00Z cutoff on which the
    DRC series reports either cumulative confirmed cases or deaths.  Re-derived from the
    file below, not asserted.

PROVENANCE THIS RUN
    The authoritative mirror advanced 2026-10-29 -> 2026-11-06 (C 10878, D 5302, R 2919,
    I 1016).  Consequences, both checked automatically below:
      (a) the 2026-11-03 run's anchor row (2026-10-31, C 10467 / D 5103) was SCRAPE-
          supplied then and should now be MIRROR-carried -- section (2);
      (b) the 2026-10-30 death cell, left BLANK last run because the SitRep-grid scrape
          claimed an inadmissible 5372, has now been filled by the mirror at 5058 --
          section (10).  5372 - 5058 = 314 EXACTLY, which is the number of Ituri deaths
          ECDC says the 31 October situation report added by harmonisation and then
          withdrew.  Last run's "scrape garble" was therefore a REAL, briefly published
          harmonisation figure, correctly rejected on monotonicity.
    This run's anchor (2026-11-07, SitRep n.177) is the only scrape row beyond the
    frontier -- a ONE-day gap, the smallest in the series so far.

SECTION (10) THIS RUN -- RESOLUTION OF THE 2026-10-30 DEATH-COLUMN EVENT
    Verifies from the metadata and the CSV that the mirror now carries 5058, that the
    conflict is logged as mirror-retained, and that the rejected claim minus the carried
    value is exactly the 314 deaths ECDC attributes to the harmonisation of the 31 October
    situation report.  Quantifies that 314 against the pool of known-but-unconfirmed
    deaths the rho_d build already posits.

SECTION (12) THIS RUN -- THE ECDC CONTACT-FOLLOW-UP SERIES
    Records the five consecutive readings of ECDC's "% of identified case contacts under
    follow-up" indicator and the ratio the nowcast applies to D5 leg A.  The percentages
    are EXTERNAL surveillance indicators, not counts; no count from ECDC enters any total.

METHODS (external; each cited with a URL and a fetch date in
         reasoning/2026-11-10_underreporting-full.md)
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

FORECAST_DATE = dt.date(2026, 11, 10)
CUTOFF_DATE = dt.date(2026, 11, 10)       # information cutoff 2026-11-10T00:00Z
PRIOR_ANCHOR = dt.date(2026, 10, 31)      # the 2026-11-03 run's anchor

# What the 2026-11-03 run published, so this run can be scored against the ledger as it
# now stands.  Used ONLY for validation; never as an input value.
PRIOR_RUN = {
    "anchor": "2026-10-31", "C": 10467, "D": 5103, "I": 980, "R": 2824,
    "p_obs": 0.4999, "kappa": 0.5837, "resolved_share": 0.7573,
    "rho_c": 0.560, "rho_d": 0.718, "funnel": 13.64,
    "p_bench": 0.370, "d4": 0.608, "conf_known": 0.844, "known_true": 0.842,
    "crude_cfr": 0.4875, "d_over_resolved": 0.6437,
    "d6_mult": 2.0271, "case_rate7": 71.9, "death_rate7": 37.4,
    "s_out_etu": 0.6403, "theta_range": (0.492, 0.512),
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
# A search on 2026-11-10 again found NO WHO DON after DON622 -- a SECOND week with no new
# death-location split -- so the unmeasured TAIL segment grows again, 416 -> 636 confirmed
# deaths, and the newest measured share is 18 days stale at this anchor.
# --------------------------------------------------------------------------------------
DON619_COMMUNITY, DON619_TOTAL = 264, 372     # share only
DON622_COMMUNITY, DON622_TOTAL = 307, 482     # share only
S1_SHARE, S1_ASOF = 0.59, dt.date(2026, 8, 21)
DON619_ASOF = dt.date(2026, 10, 6)            # claimed window END, to be TESTED
DON622_ASOF = dt.date(2026, 10, 20)           # claimed window END, to be TESTED

# X1 (epiforecasts) vintage read this run: data cut-off 2026-11-04, page updated
# 2026-11-06/07.  Only the DATE is used here, to pull the repository's own confirmed total
# at that date for the vintage-lag diagnostic and the corroboration check.
X1_CUTOFF = dt.date(2026, 11, 4)
X1_CLAIMED_CONFIRMED = 10741                  # X1's own stated denominator, for cross-check
# ECDC event page update 2026-11-09 states DRC figures "as of 8 November, data up to
# 7 November": 10 920 confirmed cases, 5 323 deaths, 1 010 hospitalised in isolation,
# 2 940 recovered -- i.e. ECDC independently publishes ALL FOUR of this run's ANCHOR-ROW
# values.  Used only as external CORROBORATION of the repository's own anchor row
# (section 11); no ECDC count enters any arithmetic.
ECDC_ASOF = dt.date(2026, 11, 7)
ECDC_CLAIMS = {"C": 10920, "D": 5323, "I": 1010, "R": 2940}
# WHO AFRO Weekly External Situation Report 24, data as of 2026-11-01, states 10 532
# confirmed cases and 5 126 confirmed deaths -- checked against the repository's own
# 2026-11-01 row in section (11).  Corroboration only.
AFRO24_ASOF = dt.date(2026, 11, 1)
AFRO24_CLAIMS = {"C": 10532, "D": 5126}
# ECDC's "% of identified case contacts under follow-up in the affected provinces" --
# the SAME indicator, same source, five consecutive readings.  A SURVEILLANCE INDICATOR,
# not a count.  Section (12); it drives the D5 leg-A adjustment in the nowcast.
ECDC_CONTACT_FU = [("2026-10-30", 0.872), ("2026-11-03", 0.840), ("2026-11-05", 0.839),
                   ("2026-11-06", 0.827), ("2026-11-09", 0.698)]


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
      f"report n.{fb.get('report_number')} values {fb.get('values')}")
    P(f"    DERIVED mirror frontier {frontier}   DERIVED anchor {anchor}  "
      f"(C {anchor_C:.0f} / D {anchor_D:.0f})")
    P(f"    scrape rows at or beyond the frontier: "
      f"{[x.isoformat() for x in provisional]}")
    in_range = [s for s in scrape_all if dt.date.fromisoformat(s) < frontier
                and dt.date.fromisoformat(s) >= dt.date(2026, 10, 1)]
    P(f"    scrape rows filling holes INSIDE the mirror's range (Oct): {in_range}")
    P(f"    the anchor row is SCRAPE-supplied: {anchor.isoformat() in d['fb_dates']}  "
      f"({(anchor - frontier).days} d past the frontier)")
    out["anchor_is_scrape"] = anchor.isoformat() in d["fb_dates"]
    out["provisional"] = [x.isoformat() for x in provisional]
    out["frontier_gap_days"] = (anchor - frontier).days

    claimed = dv.scraped_values()
    out["claimed"] = claimed
    P("    raw SitRep-grid claims on this run's post-frontier scrape rows:")
    for day in provisional:
        ds = day.isoformat()
        got = {"C": d["C_obs"].get(day), "D": d["D_obs"].get(day),
               "R": d["R_obs"].get(day), "I": iso.get(day)}
        P(f"      {ds}  claimed {claimed.get(ds, {})}")
        P("                 accepted into the series: " +
          ", ".join(f"{k}={'-' if v is None else f'{v:.0f}'}" for k, v in got.items()))

    P("\n    RETROSPECTIVE VALIDATION of the scrape layer (the mirror advanced "
      f"2026-10-29 -> {frontier}):")
    promoted = []
    for ds in ("2026-10-30", "2026-10-31", "2026-11-01", "2026-11-03"):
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

    P("\n    internal consistency of the accepted post-frontier rows:")
    jf = ix[frontier]
    base_c = (C[jf] - C[jf - 14]) / 14.0
    base_d = (D[jf] - D[jf - 14]) / 14.0
    span_c = (C[ia] - C[jf]) / (ia - jf)
    span_d = (D[ia] - D[jf]) / (ia - jf)
    P(f"      mirror-carried 14-day mean to {frontier}: "
      f"cases {base_c:.1f}/d   deaths {base_d:.1f}/d")
    P(f"      scrape-supplied mean {frontier} -> {anchor}: "
      f"cases {span_c:.1f}/d   deaths {span_d:.1f}/d   "
      f"(ratios {span_c / base_c:.2f}x, {span_d / base_d:.2f}x)")
    out["post_frontier_rates"] = (float(base_c), float(base_d),
                                  float(span_c), float(span_d))
    mono = all(bool(np.all(np.diff(x) >= -1e-9)) for x in (C, D, R))
    P(f"    all three cumulative series monotone non-decreasing: {mono}")
    out["monotone"] = mono

    led = os.path.join(REPO, "data", "processed", "outdated_INSP_reports.csv")
    rows = [l for l in open(led).read().strip().splitlines()[1:] if l]
    P(f"    superseded-SitRep ledger: {len(rows)} entries, newest move "
      f"{rows[-1].split(',')[0][:10]} ({rows[-1].split(',')[2]})")
    out["outdated_n"] = len(rows)

    # ------------------------------------------- (2) validate the PREVIOUS run's anchor
    P("\n(2) VALIDATION of the 2026-11-03 run's anchor row against the ledger as it now "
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
    jm = ix[frontier]
    p_mirror = float(dv.nishiura_cfr(C[jm], D[jm], ci[: jm + 1], f_death))
    P(f"    same at the MIRROR frontier {frontier} (no post-frontier scrape row) -> "
      f"{p_mirror:.4f}")
    out["p_obs_mirror_frontier"] = p_mirror
    th, ka = dv.joint_poisson_mle(ci[: jr + 1], di[: jr + 1], ri[: jr + 1],
                                  f_death, f_rec)
    out["kappa"] = ka
    out["theta_joint"] = th
    P(f"    joint deaths+recoveries Poisson MLE (kappa_hat={ka:.4f}) -> {th:.4f}"
      f"   [prior kappa_hat {PRIOR_RUN['kappa']:.4f}]")
    P("    expanding-window cCFR (is it a plateau or a drift?):")
    exp_win = []
    for s in ("2026-08-12", "2026-08-19", "2026-08-26", "2026-09-02", "2026-09-09",
              "2026-09-16", "2026-09-21", "2026-09-26", "2026-10-02", "2026-10-06",
              "2026-10-10", "2026-10-14", "2026-10-18", "2026-10-21", "2026-10-24",
              "2026-10-27", "2026-10-29", "2026-10-31", "2026-11-03", "2026-11-06",
              "2026-11-07"):
        j = ix[dt.date.fromisoformat(s)]
        v = float(dv.nishiura_cfr(C[j], D[j], ci[: j + 1], f_death))
        exp_win.append((s, v))
        P(f"       {s}  {v:.4f}")
    out["expanding"] = exp_win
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
                   ("12 wk (08-08)", "2026-08-08"), ("9 wk (08-29)", "2026-08-29"),
                   ("7 wk (09-19)", "2026-09-19"), ("5 wk (10-03)", "2026-10-03"),
                   ("4 wk (10-10)", "2026-10-10"), ("3 wk (10-17)", "2026-10-17")):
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
    for s in ("2026-10-13", "2026-10-16", "2026-10-20", "2026-10-24", "2026-10-27",
              "2026-10-29", "2026-10-31", "2026-11-01", "2026-11-03", "2026-11-04",
              "2026-11-05", "2026-11-06", "2026-11-07"):
        day = dt.date.fromisoformat(s)
        if day not in iso:
            continue
        j = ix[day]
        fun.append((s, float(iso[day]), rate(C, j), float(iso[day]) / rate(C, j)))
        P(f"       {s}  iso {iso[day]:5.0f}   7-d confirmations {rate(C, j):5.1f}/d   "
          f"census = {iso[day] / rate(C, j):5.2f} days of confirmations")
    out["funnel"] = fun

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
      f"{100 * unmeas / aD:.1f}%   (prior run 28.5%)")

    # ===== (10) RESOLUTION of the 2026-10-30 death-column event ======================
    P("\n(10) RESOLUTION OF THE 2026-10-30 DEATH-COLUMN EVENT")
    day30 = dt.date(2026, 10, 30)
    c30 = claimed.get("2026-10-30", {})
    carried_d30 = d["D_obs"].get(day30)
    confl30 = [df for e in meta.get("github_parser_conflicts", [])
               if e["date"] == "2026-10-30" for df in e["differences"]]
    # The 2026-10-30 row is no longer a SCRAPE row (the mirror has passed it), so the
    # rejected claim now survives only in the metadata's conflict ledger.  Read it there.
    claimed_d30 = c30.get("national_cumulative_confirmed_deaths")
    if claimed_d30 is None:
        for df in confl30:
            if df["column"] == "national_cumulative_confirmed_deaths":
                claimed_d30 = df["parser_value"]
    P(f"    SitRep-grid claim on 2026-10-30 (rejected last run): "
      f"{c30 or 'no longer a scrape row; recovered from github_parser_conflicts'}")
    P(f"    rejected death claim as recorded in the metadata: {claimed_d30}")
    P(f"    the mirror has since reached {frontier}; the repository NOW carries "
      f"D(2026-10-30) = {'(blank)' if carried_d30 is None else f'{carried_d30:.0f}'}")
    for df in confl30:
        P(f"    metadata conflict entry: {df['column']}: mirror {df['github_value']} vs "
          f"scrape {df['parser_value']} -> {df['resolution']}")
    resolved = carried_d30 is not None
    gap314 = None
    if resolved and claimed_d30 is not None:
        gap314 = float(claimed_d30) - float(carried_d30)
        P(f"    rejected claim {float(claimed_d30):.0f} - mirror value "
          f"{float(carried_d30):.0f} = {gap314:.0f}")
        P("    ECDC (updates of 2026-11-03/05/06/09) states: 'Following data "
          "harmonisation, the 31 October situation report added 314 deaths to the "
          "cumulative totals. These deaths were reported to be from Ituri and were not "
          "reflected in the subsequent reports'.")
        P(f"    => the difference is EXACTLY 314: {abs(gap314 - 314) < 0.5}.  Last run's "
          f"'scrape garble' was a REAL, briefly published harmonisation figure, "
          f"correctly rejected on monotonicity and since superseded by the mirror.")
        P(f"    scale: {gap314:.0f} / {float(carried_d30):.0f} = "
          f"{100 * gap314 / float(carried_d30):.1f}% of the then-cumulative confirmed "
          f"death total")
    P("    monotone death path across the window now reads "
      + " -> ".join(f"{float(D[ix[dt.date(2026, 10, x)]]):.0f}" for x in (29, 30, 31)))
    out["anomaly_1030"] = {"claimed": c30, "carried_D": carried_d30,
                           "resolved_by_mirror": bool(resolved),
                           "harmonisation_gap": gap314,
                           "equals_ecdc_314": bool(gap314 is not None
                                                   and abs(gap314 - 314) < 0.5)}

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
      f"columns match: {all(agree.values())}  -> an independent same-date corroboration "
      f"of a SCRAPE-supplied anchor row")
    afro = {}
    for k, v in AFRO24_CLAIMS.items():
        rv = float(C[ix[AFRO24_ASOF]]) if k == "C" else float(D[ix[AFRO24_ASOF]])
        afro[k] = bool(abs(rv - v) < 0.5)
        P(f"    {AFRO24_ASOF} {k}: repository {rv:.0f}  vs AFRO sitrep 24-stated {v}  -> "
          f"{'MATCH' if afro[k] else 'DIFFERS'}")
    out["afro24_agree"] = afro
    P(f"    X1's stated confirmed denominator at {X1_CUTOFF}: {X1_CLAIMED_CONFIRMED} vs "
      f"repository {out['C_at_x1_cutoff']:.0f} -> "
      f"{'MATCH' if out['x1_denominator_matches'] else 'DIFFERS'}")
    P("    (recorded as corroboration that the external sources are reading the SAME "
      "ledger; no external count enters any arithmetic)")

    # ========= (12) the ECDC contact-follow-up indicator series =======================
    P("\n(12) ECDC CONTACT-FOLLOW-UP SERIES (an external surveillance INDICATOR, not a "
      "count)")
    P("    '% of identified case contacts under follow-up in the affected provinces' --")
    prev = None
    for ds, v in ECDC_CONTACT_FU:
        chg = "" if prev is None else f"   {100 * (v - prev):+5.1f} pp"
        P(f"       ECDC update {ds}:  {100 * v:5.1f}%{chg}")
        prev = v
    fu0, fu1 = ECDC_CONTACT_FU[0][1], ECDC_CONTACT_FU[-1][1]
    out["contact_fu"] = [(ds, float(v)) for ds, v in ECDC_CONTACT_FU]
    out["contact_fu_ratio"] = float(fu1 / fu0)
    out["contact_fu_monotone_down"] = bool(
        all(ECDC_CONTACT_FU[i + 1][1] <= ECDC_CONTACT_FU[i][1]
            for i in range(len(ECDC_CONTACT_FU) - 1)))
    P(f"    five consecutive readings, monotone non-increasing: "
      f"{out['contact_fu_monotone_down']}")
    P(f"    ratio last / first = {fu1:.3f} / {fu0:.3f} = {out['contact_fu_ratio']:.4f}")
    P(f"    ratio of the four gradual readings (excluding the final step) = "
      f"{ECDC_CONTACT_FU[-2][1] / fu0:.4f}; the final step alone is "
      f"{ECDC_CONTACT_FU[-1][1] / ECDC_CONTACT_FU[-2][1]:.4f}")
    P("    COUNTER-SIGNAL from the ledger itself: if CASE ascertainment were falling "
      "relative to death ascertainment, the incremental CFR should RISE.")
    for w in (7, 14, 21):
        P(f"       incremental CFR over the last {w:2d} d = {rates[w][2]:.4f}  "
          f"(crude {aD / aC:.4f})")
    P("    The 7-day incremental CFR has fallen BELOW the crude ratio, so the two "
      "signals conflict; the nowcast therefore damps the contact-follow-up move and "
      "does NOT narrow the case-side shock.")

    return out


if __name__ == "__main__":
    build(verbose=True)
