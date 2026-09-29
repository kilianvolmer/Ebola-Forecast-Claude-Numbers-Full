#!/usr/bin/env python3
"""
EVIDENCE / DIAGNOSTICS for the present-state UNDERREPORTING (ascertainment) nowcast.
2026 Bundibugyo EVD outbreak, DR Congo.  forecast_date 2026-09-29.

This file computes, from `data/processed/` ONLY, every current-outbreak quantity the
nowcast uses.  It writes no forecast; it is imported by
`underreporting_current_nowcast_2026-09-29.py`, which turns these into distributions.

TARGET (restated, because it drives every choice below)
    Of all TRUE BDBV cases / deaths in DRC that occurred up to anchor_date -- by symptom
    onset for cases, by date of death for deaths -- the fraction EVER reported as a
    confirmed case / confirmed death, INCLUDING reports that arrive after the anchor.
    Reports still in transit are NOT underreporting here; they belong to the separate
    late-reporting (backfill) task.  There are no +1..+4 horizons.

ANCHOR RULE (from this run's task, applied literally)
    anchor_date = the latest date on or before the 2026-09-29T01:00Z cutoff on which the
    DRC series reports either cumulative confirmed cases or deaths.  That is 2026-09-26
    (C = 8067, D = 3901).  NOTE this differs from the 2026-09-22 run, which anchored at
    the last MIRROR-carried date; section (2) quantifies the cost of that difference.

METHODS (external; every one is cited with a URL and a fetch date in
         reasoning/2026-09-29_underreporting-full.md)
  M1  Nishiura H. et al. (2009) PLoS ONE 4(8):e6852, delay-adjusted CFR in the
      Epiverse-TRACE `cfr` form:  u_t = sum_i sum_j c_{i-j} f_j / sum_i c_i ;
      cCFR = (D_t / C_t) / u_t.
  M2  Russell T.W. et al. (2020) BMC Medicine 18:332 -- baseline-CFR / delay-adjusted-CFR
      ratio as an estimator of the unreported fraction.  Generalised here to imperfect
      death ascertainment:  rho_c = rho_d * p_bench / p_obs.
  M4  The M2 identity applied per 4-week window and recombined as a true-case-weighted
      (harmonic) mean, because "reported / true" for a CUMULATIVE total is harmonic.
  M5  Gibbons C.L. et al. (2014) BMC Public Health 14:147 -- the surveillance pyramid
      (under-ascertainment x underreporting) and MF = 100/(percentage reported).
  M6  Lipsitch M. et al. (2015) PLOS NTD 9(7):e0003846 -- the two CFR biases; detected-case
      CFR exceeds population CFR.
  M7  NEW THIS RUN.  Nyenswah T.G. et al., MMWR 2014;63(46):1072-6 -- the multi-stream
      test of whether an observed decline in reported cases is REAL or an artefact of
      collapsing ascertainment.  Implemented in section (5).
  B1  Delay pmfs: WHO Ebola Response Team, NEJM 2014;371:1481-95 Table 2 --
      onset->hospitalisation 5.0 +/- 4.7 d; hospitalisation->death 4.2 +/- 6.4 d;
      hospitalisation->discharge 11.8 +/- 6.1 d.

The delay-adjusted-CFR estimator code itself is NOT re-implemented here: this module
imports `scripts/underreporting_cfr_deconv_2026-09-15.py` UNMODIFIED (it is only read,
never written) and overrides its three date constants.  Same vetted estimator, this
week's dates.

No outbreak case or death figure in this file comes from anywhere but the repository.
"""

import datetime as dt
import importlib.util
import json
import os

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DRC_META = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily_metadata.json")
DECONV_SRC = os.path.join(REPO, "scripts", "underreporting_cfr_deconv_2026-09-15.py")

FORECAST_DATE = dt.date(2026, 9, 29)
CUTOFF = "2026-09-29T01:00Z"
ANCHOR = dt.date(2026, 9, 26)        # task rule: last date reporting cases or deaths
SERIES_END = dt.date(2026, 9, 26)
MIRROR_ANCHOR = dt.date(2026, 9, 21)  # last date the AUTHORITATIVE mirror carries
PRIOR_ANCHOR = dt.date(2026, 9, 16)   # the 2026-09-22 run's anchor

# What the 2026-09-22 run published, so this run can be scored against the ledger as it
# now stands.  Used ONLY for validation; never as an input value.
PRIOR_RUN = {
    "anchor": "2026-09-16", "C": 7475, "D": 3605, "R": 1798, "I": 905,
    "p_obs": 0.5020, "kappa": 0.549, "resolved_share": 0.7228,
    "rho_c": 0.598, "rho_d": 0.765, "funnel": 11.89,
    "p_bench": 0.390, "d4": 0.608, "conf_known": 0.878, "known_true": 0.862,
}


def _deconv():
    spec = importlib.util.spec_from_file_location("deconv_vetted", DECONV_SRC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.ANCHOR = ANCHOR
    mod.SERIES_END = SERIES_END
    mod.PROVISIONAL = tuple(dt.date(2026, 9, k) for k in range(22, 27))
    return mod


def build(verbose=True):
    dv = _deconv()
    d = dv.load_drc(verbose=False)
    dates = d["dates"]
    C, D, R = d["C"], d["D"], d["R"]
    iso = d["I_obs"]
    ci, di, ri = dv.incidence(C), dv.incidence(D), dv.incidence(R)
    f_death = dv.disc_gamma(4.2, 6.4)        # B1 hosp->death
    f_rec = dv.disc_gamma(11.8, 6.1)         # B1 hosp->discharge
    ix = {x: i for i, x in enumerate(dates)}
    ia = ix[ANCHOR]
    cia, dia = ci[: ia + 1], di[: ia + 1]

    out = {"dv": dv, "dates": dates, "C": C, "D": D, "R": R, "iso": iso,
           "ci": ci, "di": di, "ri": ri, "f_death": f_death, "ix": ix, "ia": ia}

    P = print if verbose else (lambda *a, **k: None)

    # ---------------------------------------------------------------- (1) provenance
    meta = json.load(open(DRC_META))
    gh = {v["column"]: (v["latest_date"], v["latest_value"])
          for v in meta["github"]["files"].values()}
    P("(1) PROVENANCE")
    for k, (dd, vv) in sorted(gh.items()):
        dark = (FORECAST_DATE - dt.date.fromisoformat(dd)).days
        P(f"    mirror {k:48s} -> {dd} = {vv}   ({dark} d dark)")
    claimed = dv.scraped_values()
    P("    SitRep-grid scrapes since the mirror frontier, CLAIMED vs what the CSV carries:")
    for ds in sorted(claimed):
        if dt.date.fromisoformat(ds) <= MIRROR_ANCHOR:
            continue
        day = dt.date.fromisoformat(ds)
        carried = {"C": d["C_obs"].get(day), "D": d["D_obs"].get(day),
                   "R": d["R_obs"].get(day), "iso": iso.get(day)}
        P(f"      {ds}  claimed {claimed[ds]}")
        P(f"                  carried C={carried['C']} D={carried['D']} "
          f"R={carried['R']} iso={carried['iso']}")
    out["mirror_latest"] = gh

    # ------------------------------------------- (2) validate the PREVIOUS run's anchor
    P("\n(2) VALIDATION of the 2026-09-22 run's anchor row against the ledger as it "
      "now stands")
    jp = ix[PRIOR_ANCHOR]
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
    P(f"    interpolated D at {PRIOR_ANCHOR} = {D[jp]:.1f} (grid value used by the "
      f"estimator when the cell is empty)")
    P("    rows that were scrape-provisional a week ago, re-checked:")
    for ds, ec, ed in (("2026-09-11", 7113, 3437), ("2026-09-12", 7200, 3475),
                       ("2026-09-14", 7345, 3545), ("2026-09-17", 7541, 3639),
                       ("2026-09-18", 7614, 3676), ("2026-09-20", 7733, 3732)):
        j = ix[dt.date.fromisoformat(ds)]
        P(f"      {ds}: C={C[j]:.0f} (was {ec})  D={D[j]:.0f} (was {ed})   "
          f"{'unrevised' if C[j] == ec and D[j] == ed else 'REVISED'}")
    mono = all(bool(np.all(np.diff(x) >= -1e-9)) for x in (C, D, R))
    P(f"    all three cumulative series monotone non-decreasing: {mono}")
    out["monotone"] = mono

    # ------------------------------------------------------------------- (3) the anchor
    aC, aD = float(C[ia]), float(D[ia])
    jR = max(k for k in d["R_obs"])          # last date recovered is reported
    aR = float(d["R_obs"][jR])
    out.update(anchor=ANCHOR, aC=aC, aD=aD, aR=aR, aR_date=jR)
    P(f"\n(3) ANCHOR {ANCHOR}   confirmed cases {aC:.0f}   confirmed deaths {aD:.0f}")
    P(f"    crude CFR = {aD:.0f}/{aC:.0f} = {aD / aC:.4f}")
    jr = ix[jR]
    P(f"    last recovered {jR}: R={aR:.0f}; outcome-resolved share "
      f"(D+R)/C = ({D[jr]:.0f}+{aR:.0f})/{C[jr]:.0f} = {(D[jr] + aR) / C[jr]:.4f}"
      f"   [prior run {PRIOR_RUN['resolved_share']:.4f}]")
    P(f"    deaths as a share of resolved outcomes D/(D+R) = "
      f"{D[jr] / (D[jr] + aR):.4f}")
    out["resolved_share"] = float((D[jr] + aR) / C[jr])
    out["d_over_resolved"] = float(D[jr] / (D[jr] + aR))

    # -------------------------------------------- (4) p_obs: delay-adjusted CFR (M1/B1)
    P("\n(4) SIGNAL D1 INPUT -- p_obs, the delay-adjusted CFR among ASCERTAINED cases")
    p_obs = float(dv.nishiura_cfr(aC, aD, cia, f_death))
    uT = float(dv.u_factor(cia, f_death))
    out["p_obs"] = p_obs
    P(f"    Nishiura (M1), u_T = {uT:.4f}                        -> {p_obs:.4f}")
    jm = ix[MIRROR_ANCHOR]
    p_mirror = float(dv.nishiura_cfr(C[jm], D[jm], ci[: jm + 1], f_death))
    p_prior = float(dv.nishiura_cfr(C[jp], D[jp], ci[: jp + 1], f_death))
    out["p_obs_mirror"] = p_mirror
    P(f"    same at the mirror frontier {MIRROR_ANCHOR}              -> {p_mirror:.4f}")
    P(f"    same at last run's anchor  {PRIOR_ANCHOR}              -> {p_prior:.4f}"
      f"   [prior run published {PRIOR_RUN['p_obs']:.4f}]")
    th, ka = dv.joint_poisson_mle(ci[: jr + 1], di[: jr + 1], ri[: jr + 1],
                                  f_death, f_rec)
    out["kappa"] = ka
    P(f"    joint deaths+recoveries Poisson MLE (kappa_hat={ka:.4f}) -> {th:.4f}"
      f"   [prior kappa_hat {PRIOR_RUN['kappa']:.3f}]")
    P("    expanding-window cCFR (is it a plateau or a drift?):")
    exp_win = []
    for s in ("2026-07-15", "2026-07-22", "2026-07-29", "2026-08-05", "2026-08-12",
              "2026-08-19", "2026-08-26", "2026-09-02", "2026-09-09", "2026-09-16",
              "2026-09-21", "2026-09-26"):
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
                   ("12 wk (07-10)", "2026-07-10"), ("9 wk (07-31)", "2026-07-31"),
                   ("7 wk (08-14)", "2026-08-14"), ("5 wk (08-28)", "2026-08-28"),
                   ("4 wk (09-04)", "2026-09-04"), ("3 wk (09-11)", "2026-09-11")):
        st = 0 if s is None else ix[dt.date.fromisoformat(s)]
        t, sd_ = dv.backcalc_free_delay(cia, dia, st, lbl, quiet=not verbose)
        bc[lbl] = (t, sd_)
    out["backcalc"] = bc
    thetas = [t for t, _ in bc.values()]
    P(f"    theta range across the eight windows: {min(thetas):.3f} - {max(thetas):.3f}"
      f"   (prior run 0.459 - 0.525)")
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

    # --------------------------------- (6) is the observed decline REAL?  (M7 Nyenswah)
    P("\n(6) SIGNAL D3/D5 INPUT -- multi-stream test of the observed decline (M7)")

    def rate(X, j, w=7):
        return float((X[j] - X[j - w]) / w)

    rates = {}
    for w in (7, 14, 21, 28):
        rates[w] = (rate(C, ia, w), rate(D, ia, w),
                    float((D[ia] - D[ia - w]) / (C[ia] - C[ia - w])))
        P(f"    last {w:2d} d: cases {rates[w][0]:5.1f}/d   deaths {rates[w][1]:5.1f}/d   "
          f"incremental CFR {rates[w][2]:.4f}")
    out["rates"] = rates
    P("    week-on-week (the object that decides 'trend' vs 'oscillation'):")
    wow = []
    for k in range(5, -1, -1):
        a, b = ia - 7 * (k + 1), ia - 7 * k
        wow.append((dates[b], (C[b] - C[a]) / 7, (D[b] - D[a]) / 7,
                    (D[b] - D[a]) / (C[b] - C[a])))
        P(f"       week to {dates[b]}  cases {(C[b] - C[a]) / 7:5.1f}/d  "
          f"deaths {(D[b] - D[a]) / 7:5.1f}/d  iCFR {(D[b] - D[a]) / (C[b] - C[a]):.3f}")
    out["wow"] = wow
    r7c = [(dates[i], rate(C, i)) for i in range(7, len(dates))]
    last_low = max([x for x, v in r7c if v <= rate(C, ia) and x < ANCHOR - dt.timedelta(days=3)],
                   default=None)
    out["case_rate_last_at_or_below"] = last_low
    P(f"    the 7-day case rate {rate(C, ia):.1f}/d was last seen at or below on "
      f"{last_low}")
    P("    INDEPENDENT STREAMS (M7: a decline seen in only one stream is an "
      "ascertainment artefact):")
    j2 = ix[dt.date(2026, 9, 12)]
    streams = {
        "confirmed cases /d": (rate(C, j2), rate(C, ia)),
        "confirmed deaths /d": (rate(D, j2), rate(D, ia)),
        "recoveries /d (lagging)": (rate(R, j2), rate(R, jr)),
    }
    for k, (a, b) in streams.items():
        P(f"       {k:26s} {a:6.1f}  ->  {b:6.1f}   {100 * (b / a - 1):+6.1f}%")
    out["streams"] = streams
    P("    suspect-isolation census (the stream that separates 'fewer cases' from "
      "'fewer tests'):")
    fun = []
    for s in ("2026-08-28", "2026-09-10", "2026-09-16", "2026-09-19", "2026-09-21",
              "2026-09-22", "2026-09-23", "2026-09-24", "2026-09-25"):
        day = dt.date.fromisoformat(s)
        if day not in iso:
            continue
        j = ix[day]
        fun.append((s, iso[day], rate(C, j), iso[day] / rate(C, j)))
        P(f"       {s}  iso {iso[day]:5.0f}   7-d confirmations {rate(C, j):5.1f}/d   "
          f"census = {iso[day] / rate(C, j):5.2f} days of confirmations")
    out["funnel"] = fun
    P("    NOTE the 09-23/24/25 census values (453/446/474) come from SitRep-grid")
    P("    scrapes whose RECOVERED value on the very same rows was 70/56/43 against a")
    P("    series standing at 1951 -- rejected by the ingest pipeline.  Two indicators")
    P("    from one scrape, one demonstrably garbage: the census halving is treated as")
    P("    UNVERIFIED and both readings are carried (sections 7/8 of the reasoning).")

    # ------------------------------------------------- (7) dark indicators / left funnel
    P("\n(7) WHAT THE LEDGER NO LONGER PUBLISHES (the whole left-hand side of the funnel)")
    for col in ("national_cumulative_suspected_cases", "national_cumulative_suspected_deaths",
                "national_suspected_cases_under_investigation"):
        ld, lv = gh[col]
        P(f"    {col:48s} last {ld} = {lv}   dark "
          f"{(FORECAST_DATE - dt.date.fromisoformat(ld)).days} d")
    ju = ix[dt.date(2026, 8, 4)]
    P(f"    pending investigations per confirmed case at 2026-08-04: "
      f"13393/{C[ju]:.0f} = {13393 / C[ju]:.2f}")
    return out


if __name__ == "__main__":
    build(verbose=True)
