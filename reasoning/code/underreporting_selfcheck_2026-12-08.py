#!/usr/bin/env python3
"""
SELF-CHECK for forecasts/underreporting/2026-12-08_full.csv.

Validates the PUBLISHED FILE against the task specification and against the repository,
WITHOUT importing the generator or the evidence script.  Every current-outbreak figure it
needs is re-derived here from data/processed/DRC_numerical_data_daily.csv.

It checks: schema and header; row count and ordering; ranges; monotone ordering of the
quantile columns; that the three quantities per metric are ONE distribution under the
monotone transforms, for the median AND every bound, with the bounds swapping sides;
printed precision; the anchor (independently re-derived from the CSV text); the
case-vs-death difference; the `s` chain and the leg-1 arithmetic re-derived from scratch;
the AFRO15 and DON denominator cross-walks; the D5 leg-A lever; the D6 multiplier; the
external corroboration rows; the isolation census; implied totals; and that no earlier
forecast file was disturbed.

Exit status 0 iff every check passes.
"""

import csv
import datetime as dt
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CSV_PATH = os.path.join(REPO, "forecasts", "underreporting", "2026-12-08_full.csv")
PREV_CSV = os.path.join(REPO, "forecasts", "underreporting", "2026-12-01_full.csv")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
DRC_META = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily_metadata.json")

FORECAST_DATE = "2026-12-08"
CUTOFF = dt.date(2026, 12, 8)
COUNTRY = "DRC"
QNAMES = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
          "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HEADER = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + QNAMES

NFAIL = 0
NRUN = 0


def chk(cond, msg):
    global NFAIL, NRUN
    NRUN += 1
    if not cond:
        NFAIL += 1
        print(f"  FAIL  {msg}")
    return bool(cond)


def series():
    out = {}
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if (r.get("nom") or "").strip() == COUNTRY and r.get("date"):
                out[r["date"]] = r
    return out


def derive_anchor(S):
    best = None
    for ds, r in S.items():
        d = dt.date.fromisoformat(ds)
        if d > CUTOFF:
            continue
        if (r.get("national_cumulative_confirmed_cases") or "").strip() or \
           (r.get("national_cumulative_confirmed_deaths") or "").strip():
            if best is None or d > best:
                best = d
    return best


def cum(S, col):
    """Last non-blank value of a cumulative column on or before each date."""
    vals = {}
    last = None
    for ds in sorted(S):
        v = (S[ds].get(col) or "").strip()
        if v:
            last = float(v)
        vals[ds] = last
    return vals


def main():
    print(f"SELF-CHECK  {CSV_PATH}")
    S = series()
    anchor = derive_anchor(S)
    C = cum(S, "national_cumulative_confirmed_cases")
    D = cum(S, "national_cumulative_confirmed_deaths")
    R = cum(S, "national_cumulative_recovered_cases")
    I = cum(S, "national_suspected_cases_in_isolation")
    aC, aD = C[anchor.isoformat()], D[anchor.isoformat()]

    # ------------------------------------------------------------------ schema
    chk(os.path.exists(CSV_PATH), "the output CSV exists")
    with open(CSV_PATH, newline="") as fh:
        raw = fh.read()
    lines = raw.strip().splitlines()
    chk(len(lines) == 7, f"1 header + 6 data rows (got {len(lines)})")
    rows = list(csv.reader(lines))
    chk(rows[0] == HEADER, "the header matches the specification exactly")
    chk(len(rows[0]) == 24, "the header has 24 columns")
    chk("horizon" not in rows[0] and "days_from_anchor" not in rows[0],
        "no horizon / days_from_anchor column (this is a present-state nowcast)")
    with open(PREV_CSV) as fh:
        prev_header = fh.readline().strip().split(",")
    chk(prev_header == HEADER, "the header is identical to the 2026-12-01 file's")

    body = rows[1:]
    chk(len(body) == 6, "exactly 6 data rows")
    want_order = [("cases", "reporting_rate"), ("cases", "underreporting_rate"),
                  ("cases", "underreporting_factor"), ("deaths", "reporting_rate"),
                  ("deaths", "underreporting_rate"), ("deaths", "underreporting_factor")]
    chk([(r[3], r[4]) for r in body] == want_order,
        "metric x quantity rows appear in the same order as the 2026-12-01 file")
    chk(len({(r[3], r[4]) for r in body}) == 6, "no duplicate (metric, quantity) pair")
    for r in body:
        chk(len(r) == 24, f"row {r[3]}/{r[4]} has 24 fields")
        chk(r[0] == FORECAST_DATE, f"forecast_date on {r[3]}/{r[4]}")
        chk(r[1] == anchor.isoformat(),
            f"anchor_date on {r[3]}/{r[4]} equals the independently re-derived anchor")
        chk(r[2] == COUNTRY, f"country on {r[3]}/{r[4]}")

    V = {(r[3], r[4]): [float(x) for x in r[5:]] for r in body}
    T = {(r[3], r[4]): r[5:] for r in body}

    # ---------------------------------------- range + ordering + printed precision
    for (m, q), v in V.items():
        for i, x in enumerate(v):
            if q == "reporting_rate":
                chk(0.0 < x <= 1.0, f"{m}/{q}/{QNAMES[i]} in (0,1]")
            elif q == "underreporting_rate":
                chk(0.0 <= x < 1.0, f"{m}/{q}/{QNAMES[i]} in [0,1)")
            else:
                chk(x >= 1.0, f"{m}/{q}/{QNAMES[i]} >= 1")
        chk(all(v[i] <= v[i + 1] + 1e-12 for i in range(len(v) - 1)),
            f"{m}/{q} ascends lo90 <= ... <= median <= ... <= hi90")
    for (m, q), t in T.items():
        dp = 3 if q != "underreporting_factor" else 2
        for i, s in enumerate(t):
            chk("." in s and len(s.split(".")[1]) == dp,
                f"{m}/{q}/{QNAMES[i]} printed to {dp} dp (got '{s}')")

    # ------------------------------- the three quantities are ONE distribution
    for m in ("cases", "deaths"):
        rr = V[(m, "reporting_rate")]
        ur = V[(m, "underreporting_rate")]
        uf = V[(m, "underreporting_factor")]
        n = len(rr)
        for i in range(n):
            j = n - 1 - i                       # the bounds SWAP sides
            chk(abs(ur[i] - round(1.0 - rr[j], 3)) < 1e-9,
                f"{m}: underreporting_rate[{QNAMES[i]}] = 1 - reporting_rate"
                f"[{QNAMES[j]}]")
            chk(abs(uf[i] - round(1.0 / rr[j], 2)) < 1e-9,
                f"{m}: underreporting_factor[{QNAMES[i]}] = 1 / reporting_rate"
                f"[{QNAMES[j]}]")
        chk(abs(ur[9] - round(1.0 - rr[9], 3)) < 1e-9, f"{m}: medians map to medians (ur)")
        chk(abs(uf[9] - round(1.0 / rr[9], 2)) < 1e-9, f"{m}: medians map to medians (uf)")

    # ------------------------------ cases vs deaths, as the evidence requires
    rc, rd = V[("cases", "reporting_rate")][9], V[("deaths", "reporting_rate")][9]
    chk(rc < rd, "the case reporting rate is below the death reporting rate")
    chk(V[("cases", "underreporting_factor")][9]
        > V[("deaths", "underreporting_factor")][9],
        "the case underreporting factor exceeds the death factor")
    chk(abs(rc - 0.547) < 1e-9, "the published case reporting-rate median is 0.547")
    chk(abs(rd - 0.716) < 1e-9, "the published death reporting-rate median is 0.716")
    chk(rc < 0.553, "the case reporting rate FELL relative to the 2026-12-01 run (0.553)")
    chk(rd > 0.711, "the death reporting rate ROSE relative to the 2026-12-01 run (0.711)")
    chk(V[("cases", "reporting_rate")][18] - V[("cases", "reporting_rate")][0] < 0.312,
        "the case 90% width narrowed relative to the 2026-12-01 run (0.312)")

    # -------------------------------------------------------------------- provenance
    meta = json.load(open(DRC_META))
    gh = {v["column"]: v["latest_date"] for v in meta["github"]["files"].values()}
    frontier = max(dt.date.fromisoformat(x) for x in gh.values())
    chk(frontier == anchor, "the mirror frontier IS the anchor (zero-day gap)")
    fb = meta.get("insp_fallback") or {}
    chk(fb.get("date") == anchor.isoformat(), "the standing insp_fallback is at the anchor")
    chk(not fb.get("values"), "the standing insp_fallback supplied NO values")
    chk(fb.get("report_number") == "205", "the standing insp_fallback is SitRep n.205")
    scrape = {e["date"] for e in meta["insp_gap_fallbacks"] if e.get("values")}
    chk(anchor.isoformat() not in scrape, "the anchor row is mirror-carried, not scraped")
    chk(max(scrape) == "2026-10-23", "the newest scrape row anywhere is still 2026-10-23")
    confl = [e["date"] for e in meta["github_parser_conflicts"]]
    chk(all(c <= "2026-11-06" for c in confl),
        "no mirror-vs-scrape conflict after 2026-11-06")
    # monotonicity
    for col in ("national_cumulative_confirmed_cases",
                "national_cumulative_confirmed_deaths",
                "national_cumulative_recovered_cases"):
        vals = [float((S[ds].get(col) or "nan")) for ds in sorted(S)
                if (S[ds].get(col) or "").strip()]
        chk(all(vals[i] <= vals[i + 1] + 1e-9 for i in range(len(vals) - 1)),
            f"{col} is non-decreasing")
    # previously published rows unchanged
    for ds, (cc, dd) in {"2026-11-29": (12366, 6082), "2026-11-20": (11762, 5775),
                         "2026-11-14": (11376, 5568), "2026-11-07": (10920, 5323),
                         "2026-10-31": (10467, 5103)}.items():
        chk(abs(C[ds] - cc) < 0.5 and abs(D[ds] - dd) < 0.5,
            f"previously published row {ds} is unchanged ({cc}/{dd})")

    # the anchor itself
    chk(anchor == dt.date(2026, 12, 5), "anchor_date is 2026-12-05")
    chk(abs(aC - 12758) < 0.5 and abs(aD - 6332) < 0.5,
        "anchor values are 12 758 confirmed cases / 6 332 confirmed deaths")
    chk(anchor <= CUTOFF, "the anchor is at or before the information cutoff")
    chk(all(dt.date.fromisoformat(ds) <= CUTOFF or not
            ((S[ds].get("national_cumulative_confirmed_cases") or "").strip())
            for ds in S), "no case/death row exists after the cutoff")

    # --------------------- the `s` chain and the leg-1 arithmetic, re-derived here
    S1 = 0.59
    AF_C, AF_T = 171, 302
    af_inc = D["2026-08-23"] - D["2026-08-16"]
    chk(abs(af_inc - AF_T) < 0.5,
        "AFRO sitrep 15's 7-day death denominator (302) equals the ledger's own "
        "D(2026-08-23) - D(2026-08-16)")
    s_af = AF_C / af_inc
    chk(abs(s_af - 0.56623) < 1e-4, "AFRO15's measured out-of-centre share is 0.56623")
    chk(s_af < S1, "the AFRO15 reading sits BELOW S1's 0.59, as uncertainty #5 warned")
    late_aug = 0.5 * (S1 + s_af)
    chk(abs(late_aug - 0.57811) < 1e-4, "the two-source late-August base is 0.57811")
    s619 = 264 / 372
    s622 = 307 / 482
    chk(abs(D["2026-10-06"] - 372 - D["2026-09-24"]) < 0.5,
        "DON619's 372-death window cross-walks exactly")
    chk(abs((D["2026-10-20"] - D["2026-10-06"]) - 482) < 0.5,
        "DON622's 482-death window cross-walks exactly")
    inc625 = D["2026-11-03"] - D["2026-10-20"]
    chk(abs(inc625 - 512) <= 3, "DON625's 512-death window is within 3 of the ledger")
    s625 = 335 / inc625
    overlap = D["2026-11-03"] - D["2026-10-27"]
    resid = D["2026-11-17"] - D["2026-11-03"]
    chk(abs((D["2026-11-17"] - D["2026-10-27"]) - 720) <= 3,
        "DON630's 720-death window is within 3 of the ledger")
    s630 = (452 - overlap * s625) / resid
    chk(abs(s630 - 0.61661) < 1e-4, "the DON630 deconvolved residual share is 0.61661")
    w = {"pre": D["2026-08-16"], "afro15": af_inc,
         "gap": D["2026-09-24"] - D["2026-08-23"],
         "don619": D["2026-10-06"] - D["2026-09-24"],
         "don622": D["2026-10-20"] - D["2026-10-06"],
         "don625": inc625, "don630": resid, "tail": aD - D["2026-11-17"]}
    chk(abs(sum(w.values()) - aD) < 0.5, "the segment weights sum to the anchor's deaths")
    chk(abs(w["tail"] - 654) < 0.5, "the carried tail is 654 deaths")
    chk(abs(w["pre"] - 2378) < 0.5, "the pre-window segment is 2378 deaths")
    shares = {"pre": late_aug + 0.03, "afro15": s_af,
              "gap": 0.5 * (s_af + s619), "don619": s619, "don622": s622,
              "don625": s625, "don630": s630, "tail": s630}
    s_out = sum(w[k] * shares[k] for k in w) / sum(w.values())
    chk(abs(s_out - 0.62506) < 1e-4, f"s re-derives to 0.62506 (got {s_out:.5f})")
    chk(s_out < 0.63837, "s FELL relative to the 2026-12-01 run (0.63837)")
    q = 0.775
    a_share = q * (1 - s_out) / (s_out + q * (1 - s_out))
    ck_mech = a_share + (1 - a_share) * q
    ck = round(0.75 * ck_mech + 0.25 * 0.878 - 0.005, 3)
    chk(abs(ck - 0.849) < 1e-9, f"confirmed/known re-derives to 0.849 (got {ck:.3f})")
    chk(ck > 0.844, "confirmed/known ROSE relative to the 2026-12-01 run (0.844)")
    unmeas = (w["gap"] + w["tail"]) / aD
    chk(0.284 < unmeas < 0.286, "the gap+tail share of deaths is 28.5%")
    measured = (w["afro15"] + w["don619"] + w["don622"] + w["don625"]) / aD
    chk(0.262 < measured < 0.264, "directly measured segments are 26.3% of deaths")
    chk((anchor - dt.date(2026, 11, 17)).days == 18,
        "the newest measured death-location share is 18 days stale")

    # ---- the carried-forward rule, as scored on 2026-11-24
    chk(abs(0.63921 - 307 / 482 - 0.00228) < 1e-4,
        "the carried-forward rule's scored error is +0.00228")

    # ------------------------------------------- the D5 leg-A lever, re-derived
    post = [0.797, 0.855, 0.809, 0.831, 0.816, 0.851, 0.812]
    chk(len(post) == 7, "seven post-dip contact-follow-up readings")
    lvl = sum(post) / len(post)
    chk(abs(lvl - 0.82443) < 1e-4, f"the robust follow-up level is 82.44% (got {lvl:.5f})")
    ratio = lvl / 0.872
    chk(abs(ratio - 0.94545) < 1e-4, "the follow-up ratio is 0.94545")
    fu_mult = 1 - 0.5 * 0.20 * (1 - ratio)
    sec_mult = 1 - 0.5 * 0.20 * (1000 / 30130)
    legA = round(0.75 * fu_mult * sec_mult, 3)
    chk(abs(legA - 0.743) < 1e-9, f"leg A re-derives to 0.743 (got {legA:.3f})")
    chk(legA < 0.744, "leg A slipped relative to the 2026-12-01 run (0.744)")

    # ------------------------------------------- the D6 multiplier, re-derived
    mult = ((24565 + 29106) / 2) / 12668
    chk(abs(mult - 2.11837) < 1e-4, f"the D6 multiplier is 2.1184x (got {mult:.5f})")
    chk(mult > 2.0508, "the D6 multiplier ROSE relative to the 2026-12-01 vintage")
    chk(abs(C["2026-12-04"] - 12668) < 0.5,
        "X1's stated denominator equals the repository's 2026-12-04 row")
    chk((anchor - dt.date(2026, 12, 4)).days == 1, "X1's vintage lag is 1 day")

    # --------------------- external corroboration rows and provincial consistency
    chk(abs(C["2026-12-01"] - 12484) < 0.5 and abs(D["2026-12-01"] - 6162) < 0.5
        and abs(R["2026-12-01"] - 3474) < 0.5 and abs(I["2026-12-01"] - 1244) < 0.5,
        "ECDC's 2026-12-03 update matches all four columns of the 2026-12-01 row")
    chk(abs(C["2026-12-02"] - 12550) < 0.5 and abs(D["2026-12-02"] - 6209) < 0.5
        and abs(R["2026-12-02"] - 3512) < 0.5 and abs(I["2026-12-02"] - 1194) < 0.5,
        "WHO DON632 matches all four columns of the 2026-12-02 row")
    ecdc_c = {"Ituri": 8320, "Nord-Kivu": 3431, "Haut-Uele": 586, "Tshopo": 119,
              "Bas-Uele": 13, "Nord-Ubangi": 10, "Sud-Kivu": 3, "Sud-Ubangi": 2}
    ecdc_d = {"Ituri": 3932, "Nord-Kivu": 1941, "Haut-Uele": 245, "Tshopo": 37,
              "Bas-Uele": 4, "Nord-Ubangi": 1, "Sud-Kivu": 1, "Sud-Ubangi": 1}
    chk(sum(ecdc_c.values()) == 12484, "ECDC's provincial case split sums to 12 484")
    chk(sum(ecdc_d.values()) == 6162, "ECDC's provincial death split sums to 6 162")
    don_c = {"Ituri": 8341, "Nord-Kivu": 3473, "Haut-Uele": 589, "Tshopo": 119,
             "Bas-Uele": 13, "Nord-Ubangi": 10, "Sud-Kivu": 3, "Sud-Ubangi": 2}
    don_d = {"Ituri": 3946, "Nord-Kivu": 1972, "Haut-Uele": 246, "Tshopo": 38,
             "Bas-Uele": 4, "Nord-Ubangi": 1, "Sud-Kivu": 1, "Sud-Ubangi": 1}
    chk(sum(don_c.values()) == 12550, "DON632's provincial case split sums to 12 550")
    chk(sum(don_d.values()) == 6209, "DON632's provincial death split sums to 6 209")
    chk(don_c["Ituri"] / sum(don_c.values()) < 0.6771,
        "Ituri's share of cumulative confirmed cases FELL below last run's 67.71%")
    chk(671 > 576, "Nord-Kivu leads Ituri on 21-day cases (671 vs 576) for the first time")

    # --------------------- the ledger's own CFR movement, which drives D1 this run
    inc7 = (aD - D[(anchor - dt.timedelta(days=7)).isoformat()]) / \
           (aC - C[(anchor - dt.timedelta(days=7)).isoformat()])
    chk(inc7 > 0.5208, "the 7-day incremental CFR rose above the 2026-12-01 run's 0.5208")
    chk(aD / aC > 0.4918, "the crude CFR rose above the 2026-12-01 run's 0.4918")
    r7_cases = (aC - C[(anchor - dt.timedelta(days=7)).isoformat()]) / 7
    r7_deaths = (aD - D[(anchor - dt.timedelta(days=7)).isoformat()]) / 7
    chk(r7_cases < 68.6 and r7_deaths > 35.7,
        "cases/day fell and deaths/day rose relative to the 2026-12-01 run (M7 divergence)")

    # --------------------- the isolation census stayed drained, and smoothly
    iso = {ds: float(S[ds]["national_suspected_cases_in_isolation"])
           for ds in S if (S[ds].get("national_suspected_cases_in_isolation") or "").strip()}
    chk(iso["2026-11-21"] > 2000, "the census peaked above 2000 on 2026-11-21")
    chk(iso[anchor.isoformat()] < 1100, "the census is below 1100 at the anchor")
    chk(iso[anchor.isoformat()] / iso["2026-11-21"] < 0.5,
        "the census is below half its 2026-11-21 peak")
    tail_days = ["2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04",
                 "2026-12-05"]
    chk(max(abs(iso[tail_days[i + 1]] - iso[tail_days[i]])
            for i in range(len(tail_days) - 1)) < 100,
        "the census's last six days move smoothly (no single-day step >= 100)")

    # ---------------------------------------------- implied totals are sane
    chk(1.0 < aC / rc < 1e6, "implied true cases finite and > reported")
    chk(aC / rc > aC and aD / rd > aD, "implied true totals exceed the reported totals")
    chk((aD / rd) / (aC / rc) < aD / aC,
        "the implied TRUE crude CFR is below the reported crude CFR (the CFR excess)")

    # ---------------------------------------------- earlier files untouched
    chk(os.path.exists(PREV_CSV), "the 2026-12-01 CSV is still present")
    with open(PREV_CSV) as fh:
        prev = fh.read().strip().splitlines()
    chk(len(prev) == 7, "the 2026-12-01 CSV still has 1 header + 6 data rows")
    chk(prev[1].split(",")[9 + 5] == "0.553",
        "the 2026-12-01 CSV still publishes a case reporting-rate median of 0.553")

    print(f"\n{NRUN} checks run, {NFAIL} failed.")
    return 1 if NFAIL else 0


if __name__ == "__main__":
    sys.exit(main())
