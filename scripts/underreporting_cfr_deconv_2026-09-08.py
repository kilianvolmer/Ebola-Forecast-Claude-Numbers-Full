#!/usr/bin/env python3
"""
Delay-adjusted (deconvolved) CFR among *ascertained* cases + ascertainment diagnostics.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date 2026-09-08, DRC anchor 2026-09-05.

Input  : data/processed/DRC_numerical_data_daily.csv           (combined daily series)
         data/processed/DRC_numerical_data_daily_metadata.json  (provenance + fallbacks)
Output : p_obs = the CFR that the *ascertained*-case ledger implies once the
         case -> outcome reporting delay is deconvolved.  Compared later against the
         historical Bundibugyo-virus benchmark p_bench to back out case ascertainment.

METHOD
  M1  Nishiura H. et al. (2009) PLoS ONE 4(8):e6852 delay-adjusted CFR, in the form
      implemented by the Epiverse-TRACE `cfr` package:
          u_t = sum_i sum_j c_{i-j} f_j / sum_i c_i ;   cCFR = (D_t/C_t) / u_t
      https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html
  M2  Russell T.W. et al. (2020) BMC Medicine 18:332: "The ratio of this baseline CFR to
      our estimate of the dCFR for a given country can be used to derive a crude estimate
      of the proportion of symptomatic cases that go unreported."
      https://pmc.ncbi.nlm.nih.gov/articles/PMC7577796/
  M4  NEW this run -- WINDOW-DECOMPOSED Russell identity (see section (9)).  Applying one
      cumulative cCFR to the whole ledger assumes ascertainment was constant over 16 weeks.
      Dalziel et al. (PLoS NTD 2018;12(1):e0006161) measured the opposite: "Reporting rates
      increased over the course of the epidemic in all districts."  So the identity is
      applied per 4-week window and the windows are recombined into a case-weighted
      cumulative reporting rate:
          rho_c,w = rho_d * p_bench / p_obs,w ;
          rho_c   = sum_w dC_w / sum_w (dC_w / rho_c,w)
      which is the harmonic (true-case-weighted) mean, not the arithmetic one.
  B1  Delay pmfs: WHO Ebola Response Team, NEJM 2014;371:1481-95, Table 2 --
      onset->hospitalisation 5.0 +/- 4.7 d; hospitalisation->death 4.2 +/- 6.4 d;
      hospitalisation->discharge 11.8 +/- 6.1 d.
      https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/

=============================================================================
PROVENANCE AND THE SITREP-GRID "COLUMN SLOT" PROBLEM -- LARGELY RESOLVED THIS RUN
=============================================================================
The combined CSV is built from two provenance layers, both recorded in the metadata:

  (i)  the INRB-UMIE/BDBV2026-Data GitHub per-indicator CSVs -- AUTHORITATIVE mirror of
       the INSP RDC daily SitReps.  metadata['github']['files'][*]['latest_date'] now runs
       to 2026-09-05 for confirmed cases (6604), confirmed deaths (3175), recovered (1548)
       and suspected-in-isolation (851).
  (ii) `insp_gap_fallbacks` / `insp_fallback` -- HTML SitRep-grid scrapes, used only on
       dates the mirror lacks.  A row counts as fallback-supplied ONLY if the fallback
       entry actually carries values; metadata['insp_fallback'] for 2026-09-05 has
       values == {}, so the ANCHOR ROW IS MIRROR-CARRIED and needs no repair.
  (iii) two dates (2026-08-08, 2026-08-25) where the INSP PDF parser was preferred over a
       conflicting mirror value (metadata['parser_preferred_dates']); INSP is the national
       authority, so parser-preferred is the more authoritative resolution.

VALIDATION OF THE PREVIOUS RUN'S MECHANICAL REPAIR.  Eight dates that existed last run
only as positionally-garbled grid scrapes are now carried with correct labels.  Every one
of the previous run's re-identifications is reproduced exactly, and the three values it
declared "unassignable to any cumulative series, but inside the observed isolation range"
(634 / 749 / 777 on 08-12/13/14) are now labelled as exactly that.  Section (0) prints the
comparison.  The rule is retained and re-run, because 2026-08-06/07 and 08-12/13/14 are
still fallback-supplied.

No outbreak figure in this script comes from anywhere but the repository.
"""

import csv
import datetime as dt
import json
import os

import numpy as np
from scipy.optimize import minimize, minimize_scalar
from scipy.stats import gamma as gamma_dist

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
DRC_META = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily_metadata.json")

ANCHOR = dt.date(2026, 9, 5)       # last fully AUTHORITATIVE (GitHub mirror) date
SERIES_END = dt.date(2026, 9, 5)   # last date with any information at all

COLS = {
    "C": "national_cumulative_confirmed_cases",
    "D": "national_cumulative_confirmed_deaths",
    "R": "national_cumulative_recovered_cases",
    "I": "national_suspected_cases_in_isolation",
}

# What the 2026-09-01 run's mechanical re-identification asserted for the dates that were
# grid-garbled then and are correctly labelled now.  Used ONLY to validate the rule
# (section 0); never to supply a value.
PRIOR_RUN_REIDENT = {
    "2026-08-12": {"C": 4665, "D": 2184},
    "2026-08-13": {"C": 4727, "D": 2214},
    "2026-08-14": {"C": 4843, "D": 2272},
    "2026-08-16": {"C": 5021, "R": 1061},
    "2026-08-18": {"C": 5208, "D": 2476},
    "2026-08-21": {"C": 5458, "D": 2606},
    "2026-08-23": {"D": 2680, "R": 1215},
    "2026-08-27": {"D": 2824, "R": 1318},
    "2026-08-29": {"D": 2911, "R": 1366},
    "2026-08-30": {"C": 6100},
}
PRIOR_RUN_UNASSIGNED = {"2026-08-12": 634, "2026-08-13": 749, "2026-08-14": 777,
                        "2026-08-30": 39}


# ============================================================== data + repair
def fallback_dates():
    """Dates whose row values came from an INSP SitRep-grid scrape, not the mirror.

    A fallback ENTRY with an empty `values` dict supplied nothing, so its date is NOT
    ambiguous -- that is what makes the 2026-09-05 anchor row clean.
    """
    meta = json.load(open(DRC_META))
    ds = {e["date"] for e in meta["insp_gap_fallbacks"]
          if e.get("needed") and e.get("values")}
    fb = meta.get("insp_fallback") or {}
    if fb.get("needed") and fb.get("date") and fb.get("values"):
        ds.add(fb["date"])
    gh_latest = {v["column"]: (v["latest_date"], v["latest_value"])
                 for v in meta["github"]["files"].values()}
    parser_pref = set(meta.get("parser_preferred_dates") or [])
    empty_fb = {e["date"] for e in meta["insp_gap_fallbacks"] if not e.get("values")}
    if fb.get("date") and not fb.get("values"):
        empty_fb.add(fb["date"])
    return ds, gh_latest, parser_pref, empty_fb


CUM = ("C", "D", "R")     # monotone cumulative series, eligible for re-identification
MARGIN = 2.0              # slack on the forward per-day-increment bound


def load_drc(verbose=True):
    """Read the combined CSV, re-identify fallback-row columns, return daily grids."""
    fb_dates, gh_latest, parser_pref, empty_fb = fallback_dates()
    if verbose:
        print("GitHub-mirror (authoritative) latest date / value per indicator:")
        for k, (dd, vv) in sorted(gh_latest.items()):
            print(f"    {k:48s} {dd}  {vv}")
        print(f"\nfallback-SUPPLIED dates ({len(fb_dates)}): {sorted(fb_dates)}")
        print(f"fallback entries that supplied NO values: {sorted(empty_fb)}"
              f"   <- includes the anchor, hence mirror-carried")
        print(f"INSP-parser-preferred over a conflicting mirror value: {sorted(parser_pref)}\n")

    raw, iso = {}, {}
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if not r.get("date"):
                continue
            d = dt.date.fromisoformat(r["date"])
            if d > SERIES_END:
                continue
            if r.get(COLS["I"]):
                iso[d] = float(r[COLS["I"]])
            got = {k: float(r[COLS[k]]) for k in CUM if r.get(COLS[k])}
            if not got:
                continue
            amb = r["date"] in fb_dates
            raw[d] = {"amb": amb,
                      "vals": sorted(got.values(), reverse=True) if amb else [],
                      "fix": {} if amb else got,
                      "aswritten": got}

    dates = sorted(raw)
    known = {k: {d: raw[d]["fix"][k] for d in dates if k in raw[d]["fix"]} for k in CUM}

    def bounds(k, d):
        """(lower, upper) admissible values for cumulative series k at date d."""
        prev = [(x, v) for x, v in known[k].items() if x < d]
        nxt = [v for x, v in known[k].items() if x > d]
        if not prev:
            return 0.0, (min(nxt) if nxt else float("inf"))
        dp, L = max(prev)
        if nxt:
            return L, min(nxt)
        win = sorted((x, v) for x, v in known[k].items() if x >= dp - dt.timedelta(days=21))
        incs = [(win[i + 1][1] - win[i][1]) / (win[i + 1][0] - win[i][0]).days
                for i in range(len(win) - 1)]
        mx = max(incs) if incs else max(L * 0.05, 1.0)
        return L, L + (d - dp).days * mx * MARGIN

    repairs, discards = [], []
    for d in dates:
        if not raw[d]["amb"]:
            continue
        vals = raw[d]["vals"]
        adm = {v: [k for k in CUM if bounds(k, d)[0] <= v <= bounds(k, d)[1]] for v in vals}
        assign = {}
        for v, cands in adm.items():
            if len(cands) != 1:
                discards.append((d, v, cands, "value ambiguous"))
                continue
            k = cands[0]
            rivals = [w for w in vals if w != v and k in adm[w]]
            if rivals:
                discards.append((d, v, cands, f"series {k} also admits {rivals}"))
                continue
            assign[k] = v
        raw[d]["fix"] = assign
        for k, v in assign.items():
            known[k][d] = v
        repairs.append((d, vals, assign, raw[d]["aswritten"]))
        if not assign:
            iso.pop(d, None)

    if verbose:
        print("column re-identification on the remaining fallback-supplied rows")
        print("  (mutually-unique admissibility test on the cumulative series C/D/R)")
        for d, vals, a, aw in repairs:
            shown = ", ".join(f"{k}={v:.0f}" for k, v in sorted(a.items())) or "(none)"
            same = "labels already right" if a == {k: v for k, v in aw.items() if k in a} \
                and set(a) == set(aw) else "RELABELLED / trimmed"
            print(f"    {d}  scraped {[f'{v:.0f}' for v in vals]}  ->  {shown}   [{same}]")
        if discards:
            print("\n  values left unassigned:")
            for d, v, c, why in discards:
                print(f"    {d}  value {v:>6.0f}  admissible for {c or '[]'}  ({why})")

    d0, d1 = dates[0], dates[-1]
    grid = [d0 + dt.timedelta(days=i) for i in range((d1 - d0).days + 1)]
    gx = np.array([(g - d0).days for g in grid], float)

    out = {"dates": grid, "n_reports": len(dates), "parser_pref": parser_pref,
           "fb_dates": fb_dates, "gh_latest": gh_latest}
    for k in CUM:
        obs = sorted(known[k].items())
        xs = np.array([(d - d0).days for d, _ in obs], float)
        ys = np.array([v for _, v in obs], float)
        out[k] = np.maximum.accumulate(np.interp(gx, xs, ys))
        out[k + "_obs"] = dict(obs)
    out["I_obs"] = iso
    out["I"] = np.interp(gx, np.array([(d - d0).days for d in sorted(iso)], float),
                         np.array([iso[d] for d in sorted(iso)], float))
    return out


def incidence(cum):
    return np.clip(np.diff(cum, prepend=0.0), 0.0, None)


# ================================================================ delay machinery
def disc_gamma(mean, sd, n=120):
    k = (mean / sd) ** 2
    theta = sd ** 2 / mean
    p = np.diff(gamma_dist.cdf(np.arange(n + 1), a=k, scale=theta))
    return p / p.sum()


def u_factor(inc, f):
    return np.convolve(inc, f)[: len(inc)].sum() / inc.sum()


def nishiura_cfr(C, D, inc, f):
    return (D / C) / u_factor(inc, f)


def ls_death_fit(inc, dinc, f):
    exp = np.convolve(inc, f)[: len(inc)]
    return float(exp @ dinc) / float(exp @ exp)


def joint_poisson_mle(inc, dinc, rinc, fd, fr):
    ed = np.convolve(inc, fd)[: len(inc)]
    er = np.convolve(inc, fr)[: len(inc)]

    def nll(p):
        th, ka = p
        if not (1e-4 < th < 0.999 and 1e-3 < ka < 1.5):
            return 1e12
        md = np.clip(th * ed, 1e-9, None)
        mr = np.clip(ka * (1 - th) * er, 1e-9, None)
        return float(np.sum(md - dinc * np.log(md)) + np.sum(mr - rinc * np.log(mr)))

    best = None
    for th0 in (0.35, 0.5, 0.65):
        for ka0 in (0.4, 0.7, 1.0):
            r = minimize(nll, [th0, ka0], method="Nelder-Mead",
                         options={"xatol": 1e-6, "fatol": 1e-6, "maxiter": 4000})
            if best is None or r.fun < best.fun:
                best = r
    return float(best.x[0]), float(best.x[1])


def backcalc_free_delay(ci, di, start, label):
    """Poisson back-calculation with the case->death reporting delay estimated freely."""
    n = len(ci)
    y = di[start:]

    def nll(p):
        th, lm, ls_ = p
        if not (0.05 < th < 0.98 and 0.3 < lm < 30 and 0.5 < ls_ < 30):
            return 1e12
        mu = np.clip(np.convolve(ci, disc_gamma(lm, ls_))[:n][start:] * th, 1e-9, None)
        return float(np.sum(mu - y * np.log(mu)))

    best = None
    for th0 in (0.4, 0.55, 0.7):
        for lm0 in (3.0, 7.0, 14.0):
            r = minimize(nll, [th0, lm0, 6.0], method="Nelder-Mead",
                         options={"xatol": 1e-6, "fatol": 1e-6, "maxiter": 8000})
            if best is None or r.fun < best.fun:
                best = r
    th, lm, ls_ = best.x
    print(f"    {label:36s} theta={th:.3f}  delay mean={lm:5.2f}d  sd={ls_:5.2f}d")
    return float(th)


# ========================================================================= runner
def main():
    d = load_drc()

    # ------------------------------------------------- (0) validate the prior repair
    print("(0) VALIDATION: previous run's mechanical re-identification vs the values now")
    print("    carried with their own labels (mirror / correctly-labelled scrape)")
    ok = bad = 0
    for ds, claim in sorted(PRIOR_RUN_REIDENT.items()):
        dd = dt.date.fromisoformat(ds)
        now = {k: d[k + "_obs"].get(dd) for k in CUM}
        bits = []
        for k, v in sorted(claim.items()):
            got = now.get(k)
            hit = got is not None and abs(got - v) < 0.5
            ok += hit
            bad += (not hit)
            bits.append(f"{k}: claimed {v} / now {'-' if got is None else f'{got:.0f}'}"
                        f" {'OK' if hit else 'MISMATCH'}")
        extra = sorted(k for k in CUM if now.get(k) is not None and k not in claim)
        print(f"    {ds}  " + "; ".join(bits)
              + (f"   (+ newly supplied: {', '.join(f'{k}={now[k]:.0f}' for k in extra)})"
                 if extra else ""))
    print(f"    -> {ok} re-identified values reproduced exactly, {bad} mismatched")
    print("    the three values the prior run could not assign to any cumulative series,")
    print("    and hypothesised were the isolation census, are now labelled:")
    for ds, v in sorted(PRIOR_RUN_UNASSIGNED.items()):
        dd = dt.date.fromisoformat(ds)
        got = d["I_obs"].get(dd)
        print(f"      {ds}  unassigned value {v:>4d}   isolation census now = "
              f"{'-' if got is None else f'{got:.0f}'}"
              f"   {'MATCH' if got is not None and abs(got - v) < 0.5 else ''}")

    ia = d["dates"].index(ANCHOR)
    C, D, R = d["C"][ia], d["D"][ia], d["R"][ia]

    print(f"\n{'=' * 78}\nANCHOR {ANCHOR}  C={C:.0f}  D={D:.0f}  R={R:.0f}"
          f"   ({d['n_reports']} report rows)")
    print(f"  anchor row fallback-supplied? {ANCHOR.isoformat() in d['fb_dates']}"
          f"   (False = mirror-carried, no inference)")
    print(f"  crude CFR                D/C     = {D / C:.4f}")
    print(f"  outcome-resolved share  (D+R)/C  = {(D + R) / C:.4f}")
    print(f"  naive resolved CFR      D/(D+R)  = {D / (D + R):.4f}")
    print(f"  suspected in isolation           = {d['I'][ia]:.0f}")

    ci, di, ri = incidence(d["C"]), incidence(d["D"]), incidence(d["R"])
    n = len(ci)
    cia, dia, ria = ci[: ia + 1], di[: ia + 1], ri[: ia + 1]

    f_death = disc_gamma(4.2, 6.4)
    f_disch = disc_gamma(11.8, 6.1)
    uT = u_factor(cia, f_death)

    res = {}
    res["nishiura_central"] = nishiura_cfr(C, D, cia, f_death)
    res["ls_deaths_only"] = ls_death_fit(cia, dia, f_death)
    th, ka = joint_poisson_mle(cia, dia, ria, f_death, f_disch)
    res["joint_poisson_mle"] = th

    ed = np.convolve(cia, f_death)[: ia + 1]
    er = np.convolve(cia, f_disch)[: ia + 1]
    res["joint_ls_no_kappa"] = float(
        minimize_scalar(lambda t: float(np.sum((dia - t * ed) ** 2)
                                        + np.sum((ria - (1 - t) * er) ** 2)),
                        bounds=(0.01, 0.99), method="bounded").x)

    for label, (md, sdd) in {
        "faster_conf_to_outcome_2.5/4.0": (2.5, 4.0),
        "onset_basis_7.5/6.8": (7.5, 6.8),
        "slow_9.0/5.0": (9.0, 5.0),
    }.items():
        res["nishiura_" + label] = nishiura_cfr(C, D, cia, disc_gamma(md, sdd))

    for phi in (0.2, 0.35, 0.5):
        f0 = np.zeros_like(f_death)
        f0[0] = 1.0
        res[f"nishiura_postmortem_phi{phi}"] = nishiura_cfr(
            C, D, cia, phi * f0 + (1 - phi) * f_death)

    print(f"\n  Nishiura u_T (central delays)          = {uT:.4f}")
    print(f"  recovery-column completeness kappa_hat = {ka:.3f}\n")
    for k in sorted(res):
        print(f"  {k:38s} {res[k]:.4f}")
    vals = np.array(list(res.values()))
    print(f"\n  spread: min {vals.min():.3f}  median {np.median(vals):.3f}  "
          f"max {vals.max():.3f}")

    print("\n(1) expanding-window Nishiura delay-adjusted CFR (WHO-ERT 4.2/6.4)")
    conv = np.convolve(ci, f_death)[:n]
    for t in list(range(20, ia, 7)) + [ia]:
        u = conv[: t + 1].sum() / ci[: t + 1].sum()
        tag = "  <-- ANCHOR" if t == ia else ""
        print(f"    {d['dates'][t]}  C={d['C'][t]:6.0f} D={d['D'][t]:6.0f} "
              f"crude={d['D'][t] / d['C'][t]:.3f}  u={u:.3f}  "
              f"cCFR={d['D'][t] / d['C'][t] / u:.3f}{tag}")

    print("\n(2) Poisson back-calculation, case->death delay estimated from the data")
    for start, lab in ((0, "full series (2026-05-14 ->)"),
                       (30, "mature series (2026-06-13 ->)"),
                       (57, "last 12 weeks (2026-07-10 ->)"),
                       (78, "last 9 weeks (2026-07-31 ->)"),
                       (92, "last 7 weeks (2026-08-14 ->)"),
                       (106, "last 5 weeks (2026-08-28 ->)")):
        if start < ia:
            backcalc_free_delay(cia, dia, start, lab)

    print("\n(3) joint deaths+recoveries Poisson MLE: theta vs fixed recovery completeness")
    for kap in (0.4, 0.5, 0.6, 0.8, 1.0):
        def nll1(p, kap=kap):
            if not (0.02 < p[0] < 0.98):
                return 1e12
            md = np.clip(p[0] * ed, 1e-9, None)
            mr = np.clip(kap * (1 - p[0]) * er, 1e-9, None)
            return float(np.sum(md - dia * np.log(md)) + np.sum(mr - ria * np.log(mr)))
        r = minimize(nll1, [0.5], method="Nelder-Mead",
                     options={"xatol": 1e-7, "fatol": 1e-7})
        print(f"    kappa={kap:.1f} -> theta={r.x[0]:.3f}")

    print("\n(4) reported-ledger incremental CFR (raw, no deconvolution), to the anchor")
    for lag in (7, 14, 21, 28):
        i = ia - lag
        dC, dD = d["C"][ia] - d["C"][i], d["D"][ia] - d["D"][i]
        print(f"    last {lag:2d}d: dC={dC:7.0f}  dD={dD:7.0f}  "
              f"incremental CFR={dD / dC:.3f}   ({dC / lag:6.1f} cases/day, "
              f"{dD / lag:5.1f} deaths/day)")

    print("\n(5) week-on-week growth of the reported ledger (deceleration check)")
    for k in range(6, -1, -1):
        b, a = ia - 7 * (k + 1), ia - 7 * k
        if b < 0:
            continue
        print(f"    {d['dates'][b]} -> {d['dates'][a]}:  "
              f"cases +{d['C'][a] - d['C'][b]:5.0f} ({(d['C'][a] - d['C'][b]) / 7:6.1f}/d)   "
              f"deaths +{d['D'][a] - d['D'][b]:5.0f} ({(d['D'][a] - d['D'][b]) / 7:5.1f}/d)   "
              f"incr CFR {(d['D'][a] - d['D'][b]) / (d['C'][a] - d['C'][b]):.3f}")

    print("\n(6) surveillance-pipeline indicators (observed values only)")
    print("    suspected cases in isolation (prevalence):")
    for dd, v in sorted(d["I_obs"].items())[-14:]:
        print(f"      {dd}  {v:6.0f}")
    print("    outcome-resolved share (D+R)/C over time:")
    for t in list(range(20, ia, 7)) + [ia]:
        print(f"      {d['dates'][t]}  {(d['D'][t] + d['R'][t]) / d['C'][t]:.3f}")

    print("\n(7) confirmation-funnel pressure: isolation census / confirmed-case rate")
    print("    (how many days of confirmations the suspect-isolation census is worth;")
    print("     rising = suspects accumulating faster than they are being confirmed)")
    for dd, v in sorted(d["I_obs"].items()):
        if dd < ANCHOR - dt.timedelta(days=28):
            continue
        t = d["dates"].index(dd)
        rate = (d["C"][t] - d["C"][t - 7]) / 7.0
        print(f"      {dd}  iso={v:6.0f}   7d conf rate={rate:5.1f}/d   "
              f"iso/rate={v / rate:5.2f} d")

    print("\n(8) reported daily increments, last 21 days")
    for t in range(ia - 20, ia + 1):
        tag = " <-- ANCHOR" if t == ia else ""
        print(f"    {d['dates'][t]}  C={d['C'][t]:6.0f} (+{ci[t]:5.1f})   "
              f"D={d['D'][t]:6.0f} (+{di[t]:5.1f}){tag}")

    # ---------------------------------------- (9) NEW: window-decomposed CFR identity
    print("\n(9) NEW -- window-decomposed delay-adjusted CFR (method M4)")
    print("    p_obs,w = dD_w / sum_{t in w} conv(c,f_death)_t  : the delay-adjusted CFR")
    print("    of each 4-week window on its own, rather than one number for 16 weeks.")
    conv_a = np.convolve(cia, f_death)[: ia + 1]
    wins = []
    W = 28
    lo = ia - W * ((ia + 1) // W) + 1
    edges = list(range(max(0, lo), ia + 1, W)) + [ia + 1]
    for j in range(len(edges) - 1):
        a, b = edges[j], edges[j + 1]
        if b - a < 7:
            continue
        dC = float(cia[a:b].sum())
        dD = float(dia[a:b].sum())
        exp_d = float(conv_a[a:b].sum())
        if dC <= 0 or exp_d <= 0:
            continue
        wins.append((d["dates"][a], d["dates"][b - 1], dC, dD, dD / exp_d, dD / dC))
        print(f"    {d['dates'][a]} .. {d['dates'][b - 1]}   dC={dC:6.0f}  dD={dD:6.0f}  "
              f"raw={dD / dC:.3f}   p_obs,w (delay-adj)={dD / exp_d:.3f}")
    if wins:
        tot_c = sum(w[2] for w in wins)
        # case-weighted harmonic recombination at the central p_bench used downstream
        for pb in (0.35, 0.40, 0.45):
            num = tot_c
            den = 0.0
            for _, _, dC, _, pw, _ in wins:
                rc = min(1.0, pb / pw)          # rho_d = 1 reference (Russell's own form)
                den += dC / rc
            print(f"    recombined rho_c/rho_d at p_bench={pb:.2f}: "
                  f"{num / den:.3f}   (vs cumulative-cCFR form "
                  f"{min(1.0, pb / res['nishiura_central']):.3f})")

    print("\n(10) death-side pipeline: share of resolved outcomes that are deaths")
    for t in list(range(20, ia, 14)) + [ia]:
        rs = d["D"][t] + d["R"][t]
        print(f"    {d['dates'][t]}  D/(D+R)={d['D'][t] / rs:.3f}  "
              f"resolved share={(rs) / d['C'][t]:.3f}")


if __name__ == "__main__":
    main()
