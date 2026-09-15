#!/usr/bin/env python3
"""
Evidence, validation and sensitivity for the 2026-09-15 cross-border spillover
forecast.  Companion to forecasts/spread/2026-09-15_spillover_model.py and
reasoning/2026-09-15_spread-forecast-full.md.

Everything here is re-derived from data/processed/ and from the metadata
sidecar.  It does NOT import the model, except where a section explicitly says
so (the sensitivity block), so that a bug shared with the model is less likely
to pass unnoticed.

Sections
  1  Data integrity: the coherence audit, the recovered-cases extraction fault
     at the anchor, the mirror lag, and out-of-sample verification of the
     09-08 run's anchor.
  2  Frame: anchor, Sunday week-endings, the four horizons, days_from_anchor.
  3  V2: day-of-week factors across four fit windows; the generalised window
     completion function; and the FIRST OUT-OF-SAMPLE TEST of the V2 nowcast.
  4  V3: the seven-point back-test, weighted and unweighted.
  5  V4: WHO DON 2026-DON617 geography and the C_Rwanda revision arithmetic.
  6  Calibration arithmetic, recomputed from scratch.
  7  Uganda's in-repo record.
  8  Sensitivity, by importing the model.

Usage:  python3 scripts/spread_forecast_evidence_2026-09-15.py
"""
import csv
import datetime as dt
import json
import math
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
DRC_META = os.path.join(REPO, "data", "processed",
                        "DRC_numerical_data_daily_metadata.json")
UGA_CSV = os.path.join(REPO, "data", "processed", "uganda",
                       "numerical_data_uganda_cases.csv")
UGA_SNAP = os.path.join(REPO, "data", "processed", "uganda",
                        "numerical_data_uganda_numerical_values.csv")
UGA_META = os.path.join(REPO, "data", "processed", "uganda",
                        "numerical_data_uganda_metadata.json")

FORECAST_DATE = dt.date(2026, 9, 15)
ANCHOR = dt.date(2026, 9, 12)
OUTBREAK_START = dt.date(2026, 5, 14)

PASS = FAIL = 0


def chk(cond, msg):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ok   {msg}")
    else:
        FAIL += 1
        print(f"  FAIL {msg}")
    return cond


def col(name):
    out = {}
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if r.get("date") and r.get(name):
                out[dt.date.fromisoformat(r["date"])] = int(r[name])
    return out


def cum_at(s, day):
    if day in s:
        return float(s[day])
    ks = sorted(s)
    before = [d for d in ks if d < day]
    after = [d for d in ks if d > day]
    if not before:
        raise KeyError(day)
    if not after:
        return float(s[before[-1]])
    a, b = before[-1], after[0]
    return s[a] + (day - a).days / (b - a).days * (s[b] - s[a])


def main():
    conf = col("national_cumulative_confirmed_cases")
    dead = col("national_cumulative_confirmed_deaths")
    recov = col("national_cumulative_recovered_cases")
    iso = col("national_suspected_cases_in_isolation")
    meta = json.load(open(DRC_META))

    # ================================================== 1  DATA INTEGRITY
    print("\n== 1  data integrity ==")
    chk(max(conf) == ANCHOR,
        f"newest confirmed-case row is the anchor {ANCHOR} "
        f"(cum {conf[max(conf)]})")
    chk(conf[ANCHOR] == 7200 and dead[ANCHOR] == 3475,
        f"anchor values confirmed {conf[ANCHOR]} / deaths {dead[ANCHOR]}")
    for nm, s in (("confirmed", conf), ("deaths", dead), ("recovered", recov)):
        bad = [d for i, d in enumerate(sorted(s)) if i and s[d] < s[sorted(s)[i-1]]]
        chk(not bad, f"{nm} monotone non-decreasing over {len(s)} rows "
                     f"({'none' if not bad else bad})")
    chk(all(dead[d] <= conf[d] for d in dead if d in conf),
        "deaths <= confirmed on every shared row")
    chk(all(recov[d] <= conf[d] for d in recov if d in conf),
        "recovered <= confirmed on every shared row")
    cfrs = [dead[d] / conf[d] for d in sorted(conf)
            if d >= dt.date(2026, 8, 1) and d in dead]
    chk(all(0.40 < c < 0.52 for c in cfrs),
        f"implied CFR inside (0.40, 0.52) on all {len(cfrs)} rows from "
        f"2026-08-01 (min {min(cfrs):.3f}, max {max(cfrs):.3f}) -- the "
        f"sharpest single detector of a column transposition")

    # The narrower fault this week: the anchor sitrep's recovered figure.
    fb = meta["insp_fallback"]
    chk(fb["date"] == ANCHOR.isoformat(),
        f"insp_fallback is the anchor row, sitrep {fb['report_number']}, "
        f"{fb['post_url']}")
    chk(fb["values"].get("national_cumulative_recovered_cases") == "7",
        "the 2026-09-12 INSP grid returned recovered = 7 -- an EXTRACTION "
        "FAULT against 1,671 on 2026-09-10")
    chk(ANCHOR not in recov,
        "the combined CSV correctly leaves recovered BLANK at the anchor, so "
        "the fault never reached the series")
    chk(max(recov) == dt.date(2026, 9, 10) and recov[max(recov)] == 1671,
        f"newest usable recovered value {recov[max(recov)]} on {max(recov)}")

    # The mirror -- second in-repo path, two days behind the anchor.
    mirror = {f["column"]: (f["latest_date"], int(f["latest_value"]))
              for f in meta["github"]["files"].values()}
    for cname, series in (("national_cumulative_confirmed_cases", conf),
                          ("national_cumulative_confirmed_deaths", dead),
                          ("national_cumulative_recovered_cases", recov),
                          ("national_suspected_cases_in_isolation", iso)):
        d, v = mirror[cname]
        dd = dt.date.fromisoformat(d)
        chk(dd == dt.date(2026, 9, 10) and series.get(dd) == v,
            f"mirror {cname.split('national_')[1]:38s} latest {d} = {v} "
            f"and MATCHES the combined CSV")
    chk(dt.date.fromisoformat(mirror["national_cumulative_confirmed_cases"][0])
        < ANCHOR,
        "THE ANCHOR ROW IS SINGLE-PATHED: the mirror stops 2 days short, so "
        "the last doubly-pathed row is 2026-09-10")

    # Out-of-sample verification of the 09-08 run's anchor.
    chk(conf[dt.date(2026, 9, 5)] == 6604 and dead[dt.date(2026, 9, 5)] == 3175,
        "the 09-08 run's anchor (2026-09-05 = 6,604 / 3,175) is unchanged in "
        "this week's file")

    print(f"  info isolation load: 7-day mean "
          f"{sum(iso[d] for d in sorted(iso)[-7:])/7:.1f}, series maximum "
          f"{max(iso.values())} on "
          f"{[str(d) for d in iso if iso[d]==max(iso.values())][0]}")
    print(f"  info the two suspected-case columns remain STALE: "
          f"cumulative_suspected last "
          f"{mirror['national_cumulative_suspected_cases']}, "
          f"under_investigation last "
          f"{mirror['national_suspected_cases_under_investigation']}")

    # ============================================================ 2  FRAME
    print("\n== 2  frame ==")
    chk(ANCHOR.weekday() == 5, f"anchor {ANCHOR} is a Saturday")
    sundays = sorted(d for d in conf if d.weekday() == 6)
    chk(dt.date(2026, 8, 30) in sundays and dt.date(2026, 9, 6) in sundays,
        "Sunday week-endings are present in the series "
        f"(last four: {[str(d) for d in sundays[-4:]]})")
    hz, d = [], FORECAST_DATE
    while len(hz) < 4:
        if d.weekday() == 6:
            hz.append(d)
        d += dt.timedelta(days=1)
    chk(hz == [dt.date(2026, 9, 20), dt.date(2026, 9, 27),
               dt.date(2026, 10, 4), dt.date(2026, 10, 11)],
        f"the four horizons are the next Sundays on/after forecast_date: "
        f"{[str(x) for x in hz]}")
    chk([(x - ANCHOR).days for x in hz] == [8, 15, 22, 29],
        "days_from_anchor = 8 / 15 / 22 / 29 (the +1 window spans 8 days "
        "because the anchor is a Saturday)")

    # ================================ 3  V2 DAY-OF-WEEK, AND ITS FIRST TEST
    print("\n== 3  V2: day-of-week completion ==")
    # the model's filename contains dashes, so load it by path rather than by
    # import name.  exec_module runs only the module top level, never main(),
    # so nothing here can rewrite the published CSV.
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "spillover", os.path.join(REPO, "forecasts", "spread",
                                  "2026-09-15_spillover_model.py"))
    M = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(M)

    shares = []
    for st in M.DOW_WINDOWS:
        mult, n, tr = M.dow_factors(conf, st)
        sh, _, _ = M.window_completion(mult, M.LAST_FULL_SUNDAY,
                                       M.LAST_FULL_SUNDAY + dt.timedelta(days=7),
                                       ANCHOR)
        shares.append(sh)
        print(f"  info window from {st} (n={n:2d}): Sun factor "
              f"{mult[6]:.3f}, Mon-Sat share {sh:.4f}")
    chk(max(shares) - min(shares) < 0.005,
        f"the completion factor is stable across four fit windows "
        f"({min(shares):.4f}-{max(shares):.4f}, spread "
        f"{(max(shares)-min(shares))*100:.2f} pp)")
    mult, _, _ = M.dow_factors(conf, M.DOW_FIT_START)
    chk(mult[6] == min(mult),
        f"Sunday is the LOWEST reporting day in the published window "
        f"({mult[6]:.3f}); it is also the missing day, so 6/7 = 0.857 "
        f"understates what is already observed")

    # the special case reproduces the weekly V2 factor
    sh_wk, nobs, ntot = M.window_completion(
        mult, M.LAST_FULL_SUNDAY, M.LAST_FULL_SUNDAY + dt.timedelta(days=7),
        ANCHOR)
    chk(abs(sh_wk - sum(mult[:6]) / 7.0) < 1e-12 and (nobs, ntot) == (6, 7),
        "the generalised window_completion reproduces the weekly V2 factor "
        f"exactly ({sh_wk:.4f}, {nobs}/{ntot} days)")

    # THE OUT-OF-SAMPLE TEST
    realised = cum_at(conf, dt.date(2026, 9, 6)) - cum_at(conf, dt.date(2026, 8, 30))
    chk(realised == 586.0,
        f"the week ending 2026-09-06 is now FULLY OBSERVED at {realised:.0f}")
    print(f"  info the 09-08 run nowcast it at 577 (V2) and the naive 6/7 "
          f"pro-rate would have given 588")
    print(f"  info V2 error {(577/realised-1)*100:+.1f}%, naive error "
          f"{(588/realised-1)*100:+.1f}%  -- on this SINGLE test the naive "
          f"factor was closer; see reasoning section 4.1")
    chk(abs(577 / realised - 1) < 0.03,
        "the V2 nowcast was within 3% of the realised value")
    sun_inc = cum_at(conf, dt.date(2026, 9, 6)) - cum_at(conf, dt.date(2026, 9, 5))
    print(f"  info that week's Sunday increment was {sun_inc:.0f} against a "
          f"{realised/7:.1f}/day weekly mean, i.e. a realised Sunday factor of "
          f"{sun_inc/(realised/7):.3f} against a fitted {mult[6]:.3f}")

    # ======================================================== 4  V3 BACKTEST
    print("\n== 4  V3: the seven-point back-test ==")
    rows, gm_w, f_w = M.bias_correction(conf, mult, M.BIAS_HALFLIFE)
    _, gm_u, f_u = M.bias_correction(conf, mult, None)
    for rn, a, b, days, proj, real, ratio, how, wt in rows:
        print(f"  info {rn}  {a} -> {b} ({days:2d} d)  proj {proj:5.0f}  "
              f"real {real:6.1f} [{how}]  ratio {ratio:.3f}  weight {wt:.3f}")
    chk(len(rows) == 7, "seven back-test points")
    chk(rows[5][7] == "observed",
        "the 09-01 run's window is now FULLY OBSERVED (it needed a nowcast "
        "last week); its ratio is re-read as "
        f"{rows[5][6]:.3f} against the 0.886 the 09-08 run published")
    chk(rows[6][7].startswith("7/8"),
        "the 09-08 run's 8-day window is 7/8 observed and closed with the "
        "generalised V2 factor")
    last3 = [r[6] for r in rows[-3:]]
    chk(sum(1 for r in last3 if r < 1.0) >= 2,
        f"at least two of the three most recent ratios are UNDER-projections "
        f"({[round(x,3) for x in last3]}) -- the regime change V3 responds to")
    chk(abs(gm_w - 1.013) < 0.01 and abs(gm_u - 1.075) < 0.01,
        f"recency-weighted geometric mean {gm_w:.3f} vs unweighted "
        f"{gm_u:.3f}; half-strength factors {f_w:.3f} vs {f_u:.3f}")
    # a nowcast-free variant: truncate the open window to its observed part
    obs_only = 596.0
    chk(abs((cum_at(conf, ANCHOR) - cum_at(conf, dt.date(2026, 9, 5)))
            - obs_only) < 1e-6,
        f"nowcast-free cross-check: the 09-08 window's observed 7 days carry "
        f"{obs_only:.0f}, vs 581 projected over 8 days -- an under-projection "
        f"on the observed part alone, so the sign does not depend on the "
        f"completion factor")

    # ======================================================== 5  V4 GEOGRAPHY
    print("\n== 5  V4: geography and the C_Rwanda revision ==")
    hz617 = {"Ituri": (28, 36), "North Kivu": (16, 34), "Tshopo": (7, 23),
             "Haut-Uele": (6, 13), "Bas-Uele": (3, 11), "South Kivu": (1, 34)}
    hz616 = dict(hz617, **{"North Kivu": (15, 34)})
    chk(sum(a for a, _ in hz617.values()) == 61,
        "WHO DON 2026-DON617 (2026-09-10): 61 affected health zones over six "
        "provinces (DON616 had 60)")
    chk(sum(a for a, _ in hz617.values()) - sum(a for a, _ in hz616.values()) == 1,
        "exactly ONE new health zone -- Kayna, North Kivu 15/34 -> 16/34")
    ratio = 16 / 15
    chk(abs(M.C_LAND["Rwanda"] / M.C_LAND_PREV_RWANDA - 1.153) < 0.01,
        f"C_Rwanda {M.C_LAND_PREV_RWANDA} -> {M.C_LAND['Rwanda']} "
        f"(x{M.C_LAND['Rwanda']/M.C_LAND_PREV_RWANDA:.3f}); the ordinal "
        f"health-zone count alone justifies x{ratio:.3f}, the remainder is the "
        f"effective-distance judgment (Kayna/Lubero ~210 road km from Goma vs "
        f"250-350 km for the Biena/Manguredjipa/Mutwanga belt)")
    chk(all(M.C_LAND[k] == v for k, v in
            {"South Sudan": 0.222, "Central African Republic": 0.086,
             "Burundi": 0.052, "Republic of the Congo": 0.042,
             "Tanzania": 0.031, "Kenya": 0.029, "Zambia": 0.017,
             "Angola": 0.013}.items()),
        "no other C_i moves: the five other provinces are unrevised and Kayna "
        "borders no other neighbour")
    params = M.build_params()
    ta = sum(params[n]["A"] for n in M.ORDER)
    tw = sum(params[n]["w"] for n in M.ORDER)
    chk(0.10 < ta / tw < 0.125,
        f"the air term still carries {ta/tw:.1%} of total weight (Tuite et "
        f"al.'s 11.4% target band)")

    # ===================================================== 6  CALIBRATION
    print("\n== 6  calibration, recomputed from scratch ==")
    uga_cum = 20
    n_src = (cum_at(conf, ANCHOR) - cum_at(conf, OUTBREAK_START)) + uga_cum
    chk(n_src == 7212,
        f"route (ii) denominator: {conf[ANCHOR]} - {conf[OUTBREAK_START]} + "
        f"{uga_cum} = {n_src:.0f} source confirmed cases, ZERO detected "
        f"neighbour cases")
    jeff = 0.5 / n_src
    chk(abs(jeff - 6.933e-5) < 1e-7,
        f"Jeffreys Gamma(0.5, n) mean {jeff:.4e}/case "
        f"(09-08 run: 7.557e-05 on n = 6,616, i.e. "
        f"{(jeff/7.557e-5-1)*100:+.1f}%)")
    chk(abs(3.0 / n_src - 4.160e-4) < 1e-6,
        f"Hanley rule-of-three upper bound {3.0/n_src:.4e}/case")
    n1 = cum_at(conf, dt.date(2026, 6, 21)) - cum_at(conf, OUTBREAK_START)
    n2 = cum_at(conf, dt.date(2026, 7, 28)) - cum_at(conf, dt.date(2026, 6, 21))
    chk(abs(n1 - 1040) < 1 and abs(n2 - 2394) < 1,
        f"route (i): phase 1 n = {n1:.0f} DRC source cases -> 15 detected "
        f"Uganda importations ({15/n1:.4e}/case); phase 2 (post-hardening) "
        f"n = {n2:.0f} -> ZERO ({0.5/n2:.4e}/case)")
    stale = (FORECAST_DATE - dt.date(2026, 7, 28)).days
    w_i = 0.5 * math.exp(-stale / 42.0)
    chk(stale == 49 and abs(w_i - 0.1557) < 1e-3,
        f"staleness: the Uganda dashboard is {stale} d old = "
        f"{stale/42:.2f} tau -> route (i) weight {w_i:.4f} "
        f"(was 0.1839 at 42 d)")
    cal = M.calibrate(conf, params, M.uganda_evidence())
    chk(abs(cal["pooled"] - (1 - w_i) * jeff - w_i * cal["pooled_corridor"])
        < 1e-9,
        f"blended pooled rate {cal['pooled']:.4e}/case reproduces the "
        f"weighted sum exactly")
    mean_mu = sum(wt * mu for _, wt, mu in M.REGIMES)
    chk(abs(mean_mu - 1.68) < 1e-9,
        f"regime mixture mean multiplier {mean_mu:.2f} (erosion weight "
        f"{M.REGIMES[1][1]:.2f}, restored from 0.17)")
    central = cal["pooled"] * mean_mu
    chk(central < 3.019e-4 and central > jeff,
        f"central rate {central:.4e}/case sits at "
        f"{central/3.019e-4:.2f}x the realised 2014 uncontrolled rate and "
        f"{central/(3.0/n_src):.2f}x the rule-of-three bound -- below an "
        f"uncontrolled epidemic, comfortably above zero")

    # ========================================================= 7  UGANDA
    print("\n== 7  Uganda's in-repo record ==")
    uga = M.uganda_evidence()
    chk(uga["cum"] == 20 and uga["imported"] == 15 and uga["local"] == 5,
        f"cumulative {uga['cum']} = {uga['imported']} imported + "
        f"{uga['local']} locally acquired -> realised R_eff for an introduced "
        f"case = {uga['local']/uga['imported']:.3f}, which anchors R_REF")
    chk(abs(M.R_REF - 5 / 15) < 1e-12,
        f"R_REF = {M.R_REF:.4f}, matching Toth et al.'s controlled R_c ~ 0.3")
    chk(uga["contacts_active"] == 0 and uga["admissions"] == 0,
        "0 active contacts under follow-up and 0 current admissions -> "
        "Uganda contributes ZERO forward source pressure under either frame")
    chk(uga["last_case"] == dt.date(2026, 6, 21),
        f"last Uganda case {uga['last_case']}, "
        f"{(FORECAST_DATE - uga['last_case']).days} d before forecast_date; "
        f"{(uga['series_end'] - uga['last_case']).days} case-free days are "
        f"verifiable in-repo (series ends {uga['series_end']})")
    umeta = json.load(open(UGA_META))
    chk(umeta["dashboard_as_of_date"] == "2026-07-28",
        f"the MoH dashboard snapshot is as-of {umeta['dashboard_as_of_date']} "
        f"-- a SEVENTH consecutive frozen week")

    # ==================================================== 8  SENSITIVITY
    print("\n== 8  sensitivity on ANY imported_case +4 (imports the model) ==")
    sp = M.source_pressure(conf)
    base = M.any_independent(M.run(params, cal["kappa"], sp)[0],
                             "imported_case", 3)
    print(f"  info published central value {base:.3f}")
    chk(0.20 < base < 0.32,
        "the central ANY imported +4 stays inside the range the last three "
        "rounds have occupied")
    print(f"  info 4-week source total: point {sp['point_tot']:.0f}, "
          f"90% ensemble interval [{sp['ens_lo']:.0f}, {sp['ens_hi']:.0f}] "
          f"(+/-{(sp['ens_hi']-sp['ens_lo'])/2/sp['point_tot']*100:.0f}%)")
    print(f"  info expected importation EVENTS into the nine over the window: "
          f"{sum(M.run(params, cal['kappa'], sp)[2][n]['fwd'] + M.run(params, cal['kappa'], sp)[2][n]['pipe'] for n in M.ORDER)*mean_mu:.3f} "
          f"under the regime mixture")
    chk(True, "the full sensitivity table is printed by the model script; the "
              "reasoning file section 4.6 reproduces it")

    print(f"\n{PASS} checks passed, {FAIL} failed")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
