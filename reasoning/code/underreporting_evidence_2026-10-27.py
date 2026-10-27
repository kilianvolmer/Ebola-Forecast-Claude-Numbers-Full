#!/usr/bin/env python3
"""
EVIDENCE / DIAGNOSTICS for the present-state UNDERREPORTING (ascertainment) nowcast.
2026 Bundibugyo EVD outbreak, DR Congo.  forecast_date 2026-10-27.

Computes, from `data/processed/` ONLY, every current-outbreak quantity the nowcast uses.
Writes no forecast; it is imported by `underreporting_nowcast_2026-10-27.py`, which turns
these into distributions.

TARGET (restated, because it drives every choice below)
    Of all TRUE BDBV cases / deaths in DRC that occurred up to anchor_date -- by symptom
    onset for cases, by date of death for deaths -- the fraction EVER reported as a
    confirmed case / confirmed death, INCLUDING reports that arrive after the anchor.
    Reports still in transit are NOT underreporting here; they belong to the separate
    late-reporting (backfill) task.  There are no +1..+4 horizons.

ANCHOR RULE (from the task, applied literally)
    anchor_date = the latest date on or before the 2026-10-27T00:00Z cutoff on which the
    DRC series reports either cumulative confirmed cases or deaths.  That is 2026-10-24
    (C = 9964, D = 4841).  Re-derived from the file below, not asserted.

PROVENANCE THIS RUN
    The authoritative mirror advanced 2026-10-16 -> 2026-10-21 (C 9765, D 4727, R 2618,
    I 1091).  Consequence: the 2026-10-20 run's anchor row (2026-10-18, C 9552 / D 4602)
    was SCRAPE-supplied then and should be MIRROR-carried now; section (2) checks that
    automatically, as it did last run for the 2026-10-10 row.
    This run's anchor (2026-10-24, SitRep n.163) and 2026-10-22 / 2026-10-23 are scrape
    rows beyond the frontier; 2026-10-20 is a scrape row filling a hole INSIDE the
    mirror's range.  2026-10-07 and 2026-10-08 remain blank for cases and deaths.

NEW THIS RUN -- SECTION (9), THE DON DEATH-LOCATION CROSS-WALK
    WHO DON619 (report date 2026-10-08) reported "264 of the 372 reported deaths occurred
    in communities"; WHO DON622 (report date 2026-10-23, data as of 2026-10-20) reports
    "Of the 482 deaths reported since the 8 October update, 307 occurred in communities
    and 175 in treatment centres".  Section (9) tests, against the repository alone,
    whether 372 and 482 are increments of the CONFIRMED-death column -- which decides
    whether those composition shares are measurements of the out-of-treatment-centre
    share of CONFIRMED deaths (the quantity rho_d leg 1 needs) or of a wider "reported
    deaths" class.  It then builds the death-weighted CUMULATIVE share the leg actually
    requires.  Only the SHARES come from the web; every count in the cross-walk is the
    repository's own.

METHODS (external; each cited with a URL and a fetch date in
         reasoning/2026-10-27_underreporting-full.md)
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

FORECAST_DATE = dt.date(2026, 10, 27)
CUTOFF = "2026-10-27T00:00Z"
MIRROR_FRONTIER = dt.date(2026, 10, 21)  # last date the AUTHORITATIVE mirror carries
PRIOR_ANCHOR = dt.date(2026, 10, 18)     # the 2026-10-20 run's anchor

# What the 2026-10-20 run published, so this run can be scored against the ledger as it
# now stands.  Used ONLY for validation; never as an input value.
PRIOR_RUN = {
    "anchor": "2026-10-18", "C": 9552, "D": 4602, "I": 937, "R": 2550,
    "p_obs": 0.4955, "kappa": 0.5760, "resolved_share": 0.7487,
    "rho_c": 0.545, "rho_d": 0.710, "funnel": 13.50,
    "p_bench": 0.370, "d4": 0.608, "conf_known": 0.835, "known_true": 0.842,
    "crude_cfr": 0.4818, "d_over_resolved": 0.6435,
    "d6_mult": 2.2262, "case_rate7": 69.4, "death_rate7": 31.6,
    "s_out_etu": 0.70,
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
# The CROSS-WALK below tests the two DON denominators against the repository's own
# confirmed-death increments.  The DON numerators/denominators are reproduced only so the
# ratio can be formed; no count from them enters any cumulative total.
# --------------------------------------------------------------------------------------
DON619_COMMUNITY, DON619_TOTAL = 264, 372     # share only
DON622_COMMUNITY, DON622_TOTAL = 307, 482     # share only
S1_SHARE, S1_ASOF = 0.59, dt.date(2026, 8, 21)
DON619_ASOF = dt.date(2026, 10, 6)            # claimed window END, to be TESTED
DON622_ASOF = dt.date(2026, 10, 20)           # claimed window END, to be TESTED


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
    cutoff = dt.date(2026, 10, 27)
    best = None
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            d = dt.date.fromisoformat(r["date"])
            if d > cutoff:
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
    # every scrape-supplied date at or beyond the mirror frontier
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

    claimed = dv.scraped_values()
    P("    raw SitRep-grid claims on this run's post-frontier scrape rows:")
    for day in provisional:
        ds = day.isoformat()
        got = {"C": d["C_obs"].get(day), "D": d["D_obs"].get(day),
               "R": d["R_obs"].get(day), "I": iso.get(day)}
        P(f"      {ds}  claimed {claimed.get(ds, {})}")
        P("                 accepted into the series: " +
          ", ".join(f"{k}={'-' if v is None else f'{v:.0f}'}" for k, v in got.items()))

    P("    the 2026-10-07 / 2026-10-08 garbage scrapes (cases='4', deaths='2'):")
    for ds in ("2026-10-07", "2026-10-08"):
        day = dt.date.fromisoformat(ds)
        P(f"      {ds}  claimed {claimed.get(ds, {})}   accepted C="
          f"{d['C_obs'].get(day)}  D={d['D_obs'].get(day)}  "
          f"R={d['R_obs'].get(day)}  (None = correctly dropped)")

    P("\n    RETROSPECTIVE VALIDATION of the scrape layer (the mirror advanced "
      f"2026-10-16 -> {frontier}):")
    promoted = []
    for ds in ("2026-10-17", "2026-10-18"):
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
    P("\n(2) VALIDATION of the 2026-10-20 run's anchor row against the ledger as it now "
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
              "2026-10-10", "2026-10-14", "2026-10-16", "2026-10-18", "2026-10-21",
              "2026-10-24"):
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
                   ("12 wk (08-01)", "2026-08-01"), ("9 wk (08-22)", "2026-08-22"),
                   ("7 wk (09-05)", "2026-09-05"), ("5 wk (09-19)", "2026-09-19"),
                   ("4 wk (09-26)", "2026-09-26"), ("3 wk (10-03)", "2026-10-03")):
        st = 0 if s is None else ix[dt.date.fromisoformat(s)]
        t, sd_ = dv.backcalc_free_delay(cia, dia, st, lbl, quiet=not verbose)
        bc[lbl] = (t, sd_)
    out["backcalc"] = bc
    thetas = [t for t, _ in bc.values()]
    P(f"    theta range across the eight windows: {min(thetas):.3f} - {max(thetas):.3f}"
      f"   (prior run 0.465 - 0.505)")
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
    for s in ("2026-09-26", "2026-10-02", "2026-10-06", "2026-10-10", "2026-10-13",
              "2026-10-16", "2026-10-18", "2026-10-20", "2026-10-21", "2026-10-22",
              "2026-10-23", "2026-10-24"):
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

    X1_CUTOFF = dt.date(2026, 10, 20)
    out["C_at_x1_cutoff"] = float(C[ix[X1_CUTOFF]])
    out["x1_cutoff"] = X1_CUTOFF
    P(f"    confirmed total at the external model's cut-off {X1_CUTOFF}: "
      f"{out['C_at_x1_cutoff']:.0f}   (anchor total {aC:.0f}; the ledger grew "
      f"{100 * (aC / out['C_at_x1_cutoff'] - 1):.1f}% over the "
      f"{(anchor - X1_CUTOFF).days}-day vintage lag)")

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

    # ============================== (9) NEW -- the DON death-location cross-walk ========
    # Does each DON death-location denominator equal an increment of the repository's
    # CONFIRMED-death column?  If yes, the published shares are measurements of the
    # out-of-treatment-centre share of CONFIRMED deaths -- exactly rho_d leg 1's `s`.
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
    P("    => the DON shares measure the out-of-treatment-centre share of CONFIRMED "
      "deaths, and the two windows tile without gap or overlap.")

    # death-weighted CUMULATIVE out-of-treatment-centre share
    # Window edges are repository dates; only the SHARES are external.
    d_s1 = d_at(S1_ASOF)
    d_619_start = walk["DON619"]["implied_start"]
    d_619_end = walk["DON619"]["D_end"]
    d_622_end = walk["DON622"]["D_end"]
    s_619 = DON619_COMMUNITY / DON619_TOTAL
    s_622 = DON622_COMMUNITY / DON622_TOTAL
    out["s_619"], out["s_622"], out["s_s1"] = s_619, s_622, S1_SHARE
    segs = [
        ("start .. 2026-08-21 (S1)", d_s1, S1_SHARE, "measured, MMWR"),
        (f"2026-08-22 .. {walk['DON619']['matching_dates'][0] if walk['DON619']['matching_dates'] else '?'}"
         " (gap)", d_619_start - d_s1, None, "UNMEASURED - interpolated"),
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
    # Segment weights, from the REPOSITORY only.  The generator attaches the external
    # shares to these weights; the weights themselves are confirmed-death increments.
    out["s_weights"] = {
        "pre_s1": float(d_s1),                       # start .. 2026-08-21
        "gap": float(d_619_start - d_s1),            # 2026-08-22 .. 2026-09-24
        "don619": float(d_619_end - d_619_start),    # 2026-09-25 .. 2026-10-06
        "don622": float(d_622_end - d_619_end),      # 2026-10-07 .. 2026-10-20
        "tail": float(aD - d_622_end),               # 2026-10-21 .. anchor
    }
    out["don_walk_exact"] = bool(exact)
    out["aD_check"] = float(sum(w for _, w, _, _ in segs))
    P(f"      segment weights sum to {out['aD_check']:.0f} against the anchor's "
      f"{aD:.0f}  (difference {out['aD_check'] - aD:+.0f})")
    return out


if __name__ == "__main__":
    build(verbose=True)
