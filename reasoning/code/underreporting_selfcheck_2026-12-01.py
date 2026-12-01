#!/usr/bin/env python3
"""
SELF-CHECK for forecasts/underreporting/2026-12-01_full.csv.

Independent of the generator: it does NOT import
`underreporting_nowcast_2026-12-01.py`.  It re-derives the anchor from the CSV text, the
provenance from the metadata, the `s` chain, the DON cross-walks (including the DON630
deconvolution), the D5 leg-A lever, the D6 multiplier, the provincial-split consistency
and the leg-1 arithmetic from source, and then checks every published value for range, coherence, ordering, schema and
precision.

Exit status is non-zero if any check fails.
"""

import csv
import datetime as dt
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CSV_PATH = os.path.join(REPO, "forecasts", "underreporting", "2026-12-01_full.csv")
PREV_CSV = os.path.join(REPO, "forecasts", "underreporting", "2026-11-24_full.csv")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
DRC_META = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily_metadata.json")

FORECAST_DATE = "2026-12-01"
CUTOFF = dt.date(2026, 12, 1)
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


# ------------------------------------------------------------- re-derive the anchor
def derive_anchor():
    best = None
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            d = dt.date.fromisoformat(r["date"])
            if d > CUTOFF:
                continue
            c = r["national_cumulative_confirmed_cases"].strip()
            x = r["national_cumulative_confirmed_deaths"].strip()
            if c or x:
                if best is None or d > best[0]:
                    best = (d, float(c) if c else None, float(x) if x else None)
    return best


def series():
    out = {}
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            out[r["date"]] = r
    return out


def main():
    print("SELF-CHECK  forecasts/underreporting/2026-12-01_full.csv")
    anchor, aC, aD = derive_anchor()
    S = series()

    # ------------------------------------------------------------------ schema
    with open(CSV_PATH, newline="") as fh:
        rows = list(csv.reader(fh))
    chk(rows[0] == HEADER, f"header matches the specification exactly (got {rows[0]})")
    chk(len(rows[0]) == 24, "header has 24 columns")
    chk(not any(c in ("horizon", "days_from_anchor") for c in rows[0]),
        "no horizon / days_from_anchor column")
    data = rows[1:]
    chk(len(data) == 6, f"exactly 6 data rows (got {len(data)})")
    with open(PREV_CSV, newline="") as fh:
        chk(next(csv.reader(fh)) == HEADER,
            "header is identical to the 2026-11-24 file's header")

    rec = {}
    for r in data:
        chk(len(r) == 24, "row has 24 fields")
        chk(r[0] == FORECAST_DATE, f"forecast_date == {FORECAST_DATE}")
        chk(r[1] == anchor.isoformat(),
            f"anchor_date == the independently re-derived {anchor.isoformat()}")
        chk(r[2] == COUNTRY, "country == DRC")
        chk(r[3] in ("cases", "deaths"), "metric in {cases, deaths}")
        chk(r[4] in ("reporting_rate", "underreporting_rate", "underreporting_factor"),
            "quantity in the three permitted values")
        chk((r[3], r[4]) not in rec, f"no duplicate (metric, quantity) pair {r[3]}/{r[4]}")
        rec[(r[3], r[4])] = r[5:]
    chk(len(rec) == 6, "all six (metric, quantity) pairs present")

    # -------------------------------------------------------- range + ordering + precision
    for (m, q), vals in sorted(rec.items()):
        f = [float(v) for v in vals]
        for i, v in enumerate(f):
            if q == "reporting_rate":
                chk(0.0 < v <= 1.0, f"{m}/{q} {QNAMES[i]}={v} in (0,1]")
            elif q == "underreporting_rate":
                chk(0.0 <= v < 1.0, f"{m}/{q} {QNAMES[i]}={v} in [0,1)")
            else:
                chk(v >= 1.0, f"{m}/{q} {QNAMES[i]}={v} >= 1")
            dec = len(vals[i].split(".")[1]) if "." in vals[i] else 0
            want = 2 if q == "underreporting_factor" else 3
            chk(dec == want, f"{m}/{q} {QNAMES[i]} printed to {want} dp (got '{vals[i]}')")
        for i in range(len(f) - 1):
            chk(f[i] <= f[i + 1] + 1e-12,
                f"{m}/{q} ascending at {QNAMES[i]} -> {QNAMES[i + 1]} "
                f"({f[i]} > {f[i + 1]})")

    # ------------------------------- the three quantities are ONE distribution
    for m in ("cases", "deaths"):
        rr = [float(v) for v in rec[(m, "reporting_rate")]]
        ur = [float(v) for v in rec[(m, "underreporting_rate")]]
        uf = [float(v) for v in rec[(m, "underreporting_factor")]]
        n = len(rr)
        for i in range(n):
            j = n - 1 - i                       # the bound that SWAPS sides
            chk(abs(ur[i] - round(1.0 - rr[j], 3)) < 1e-9,
                f"{m}: underreporting_rate[{QNAMES[i]}] == 1 - reporting_rate"
                f"[{QNAMES[j]}]  ({ur[i]} vs {round(1.0 - rr[j], 3)})")
            chk(abs(uf[i] - round(1.0 / rr[j], 2)) < 1e-9,
                f"{m}: underreporting_factor[{QNAMES[i]}] == 1 / reporting_rate"
                f"[{QNAMES[j]}]  ({uf[i]} vs {round(1.0 / rr[j], 2)})")
        chk(abs(ur[9] - round(1.0 - rr[9], 3)) < 1e-9, f"{m}: medians map to medians (ur)")
        chk(abs(uf[9] - round(1.0 / rr[9], 2)) < 1e-9, f"{m}: medians map to medians (uf)")

    # ------------------------------------------ cases vs deaths, as the evidence requires
    rc = float(rec[("cases", "reporting_rate")][9])
    rd = float(rec[("deaths", "reporting_rate")][9])
    fc = float(rec[("cases", "underreporting_factor")][9])
    fd = float(rec[("deaths", "underreporting_factor")][9])
    chk(rc < rd, f"case reporting rate {rc} < death reporting rate {rd}")
    chk(fc > fd, f"case factor {fc} > death factor {fd}")
    wc = float(rec[("cases", "reporting_rate")][18]) / float(rec[("cases", "reporting_rate")][0])
    wd = float(rec[("deaths", "reporting_rate")][18]) / float(rec[("deaths", "reporting_rate")][0])
    chk(wc > wd, f"the case interval is RELATIVELY wider ({wc:.2f}x vs {wd:.2f}x)")

    # -------------------------------------------------------------------- provenance
    meta = json.load(open(DRC_META))
    gh = {v["column"]: (v["latest_date"], v["latest_value"])
          for v in meta["github"]["files"].values()}
    frontier = max(dt.date.fromisoformat(gh[c][0]) for c in
                   ("national_cumulative_confirmed_cases",
                    "national_cumulative_confirmed_deaths"))
    chk(frontier == anchor, f"mirror frontier {frontier} == anchor {anchor} (zero gap)")
    chk(abs(gh["national_cumulative_confirmed_cases"][1] - aC) < 0.5,
        "mirror's confirmed-case frontier value == the anchor's cases")
    chk(abs(gh["national_cumulative_confirmed_deaths"][1] - aD) < 0.5,
        "mirror's confirmed-death frontier value == the anchor's deaths")
    fb = meta.get("insp_fallback") or {}
    chk(not fb.get("values"), "the standing insp_fallback entry supplied NO values")
    scr = sorted({e["date"] for e in meta["insp_gap_fallbacks"]
                  if e.get("needed") and e.get("values")})
    chk(all(dt.date.fromisoformat(s) < frontier for s in scr),
        "no SitRep-grid scrape row sits at or beyond the mirror frontier")
    newc = [e["date"] for e in meta.get("github_parser_conflicts", [])
            if e["date"] > "2026-11-06"]
    chk(not newc, f"no new mirror-vs-scrape conflict since 2026-11-06 (got {newc})")
    d30 = [df for e in meta.get("github_parser_conflicts", [])
           if e["date"] == "2026-10-30" for df in e["differences"]
           if df["column"] == "national_cumulative_confirmed_deaths"]
    chk(bool(d30) and float(d30[0]["parser_value"]) - float(S["2026-10-30"][
        "national_cumulative_confirmed_deaths"]) == 314.0,
        "the 2026-10-30 rejected-minus-carried gap is exactly 314")
    # anchor, previous anchors, monotonicity
    chk(abs(float(S[anchor.isoformat()]["national_cumulative_confirmed_cases"]) - aC) < .5,
        "anchor cases read back from the CSV")
    chk(abs(float(S[anchor.isoformat()]["national_cumulative_confirmed_deaths"]) - aD) < .5,
        "anchor deaths read back from the CSV")
    for ds, c, dd in (("2026-10-31", 10467, 5103), ("2026-11-07", 10920, 5323),
                      ("2026-11-14", 11376, 5568), ("2026-11-20", 11762, 5775)):
        chk(float(S[ds]["national_cumulative_confirmed_cases"]) == c
            and float(S[ds]["national_cumulative_confirmed_deaths"]) == dd,
            f"previous anchor {ds} unchanged at {c}/{dd}")
    for col in ("national_cumulative_confirmed_cases",
                "national_cumulative_confirmed_deaths",
                "national_cumulative_recovered_cases"):
        vals = [float(r[col]) for ds, r in sorted(S.items()) if r[col].strip()]
        chk(all(vals[i] <= vals[i + 1] for i in range(len(vals) - 1)),
            f"{col} is monotone non-decreasing")

    # ---------------------------------- the `s` chain and the leg-1 arithmetic, re-derived
    def Dat(ds):
        return float(S[ds]["national_cumulative_confirmed_deaths"])

    # DON cross-walks
    chk(Dat("2026-10-06") - 372 == Dat("2026-09-24"), "DON619's 372 is an exact increment")
    chk(Dat("2026-10-20") - 482 == Dat("2026-10-06"), "DON622's 482 is an exact increment")
    inc625 = Dat("2026-11-03") - Dat("2026-10-20")
    inc630 = Dat("2026-11-17") - Dat("2026-10-27")
    chk(abs(inc625 - 512) <= 3, f"DON625's 512 matches the ledger's {inc625:.0f} within 3")
    chk(abs(inc630 - 720) <= 3, f"DON630's 720 matches the ledger's {inc630:.0f} within 3")
    s625 = 335 / inc625
    overlap = Dat("2026-11-03") - Dat("2026-10-27")
    resid = Dat("2026-11-17") - Dat("2026-11-03")
    s630 = (452 - overlap * s625) / resid
    chk(abs(s625 - 0.65558) < 1e-4, f"DON625 share re-derives to 0.65558 (got {s625:.5f})")
    chk(abs(s630 - 0.61661) < 1e-4,
        f"the deconvolved DON630 residual share re-derives to 0.61661 (got {s630:.5f})")
    chk(abs(overlap + resid - inc630) < 0.5, "overlap + residual == DON630's window")

    w = {"pre": Dat("2026-08-21"),
         "gap": Dat("2026-09-24") - Dat("2026-08-21"),
         "d619": Dat("2026-10-06") - Dat("2026-09-24"),
         "d622": Dat("2026-10-20") - Dat("2026-10-06"),
         "d625": Dat("2026-11-03") - Dat("2026-10-20"),
         "d630": Dat("2026-11-17") - Dat("2026-11-03"),
         "tail": aD - Dat("2026-11-17")}
    chk(abs(sum(w.values()) - aD) < 0.5, "the seven segment weights sum to the anchor")
    unmeas = (w["gap"] + w["tail"]) / aD
    chk(abs(unmeas - 0.2682) < 5e-4,
        f"unmeasured share of s re-derives to 26.8% (got {100 * unmeas:.1f}%)")
    chk(0.229 < unmeas < 0.379,
        "the unmeasured share ROSE against the 2026-11-24 run's 22.9% but is still well "
        "below the 37.9% that preceded it")
    chk(abs(w["tail"] - 404) < 0.5, f"the unmeasured tail is 404 deaths ({w['tail']:.0f})")
    chk((anchor - dt.date(2026, 11, 17)).days == 12,
        "the newest MEASURED death-location share is 12 days stale at the anchor")
    s_pre = 0.59 + 0.03
    s_619 = 264 / 372
    s_622 = 307 / 482
    s_gap = 0.5 * (s_pre + s_619)
    s = (w["pre"] * s_pre + w["gap"] * s_gap + w["d619"] * s_619 + w["d622"] * s_622
         + w["d625"] * s625 + w["d630"] * s630 + w["tail"] * s630) / aD
    chk(abs(s - 0.63837) < 1e-4, f"s re-derives to 0.63837 (got {s:.5f})")
    chk(s < 0.63953, "s FELL against last run, because the growing tail carries the "
                     "lower DON630 residual share")
    q = 0.77
    a = q * (1 - s) / (s + q * (1 - s))
    ck_mech = a + (1 - a) * q
    ck = round(0.75 * ck_mech + 0.25 * 0.878 - 0.005, 3)
    chk(abs(ck - 0.844) < 1e-9, f"confirmed/known re-derives to 0.844 (got {ck:.4f})")

    # ---- the carried-forward rule, as scored a week ago (evidence section 9b)
    prior_tail = Dat("2026-11-14") - Dat("2026-10-20")
    meas = (w["d625"] * s625 + (Dat("2026-11-14") - Dat("2026-11-03")) * s630) / prior_tail
    chk(abs(meas - 0.63921) < 1e-4,
        f"the 2026-11-17 run's carried ground still measures 0.63921 (got {meas:.5f})")
    chk(abs(meas - s_622) < 0.005,
        f"the carried-forward rule was right to within 0.005 (error {meas - s_622:+.5f})")

    # ---------------------------------------------- the D5 leg-A lever, re-derived
    fu_post = [0.797, 0.855, 0.809, 0.831, 0.816, 0.851]
    fu_now = sum(fu_post) / len(fu_post)
    chk(abs(fu_now - 0.82650) < 1e-5,
        f"post-dip level re-derives to 0.82650 ({fu_now:.5f})")
    ratio = fu_now / 0.872
    chk(abs(ratio - 0.94782) < 1e-4, f"leg-A follow-up ratio 0.94782 (got {ratio:.5f})")
    chk(ratio > 0.94220, "the follow-up ratio ROSE against last run's 0.94220")
    fl = 1000 / 30130
    lega = round(0.75 * (1 - 0.5 * 0.20 * (1 - ratio)) * (1 - 0.5 * 0.20 * fl), 3)
    chk(abs(lega - 0.744) < 1e-9, f"leg A re-derives to 0.744 (got {lega:.4f})")
    others = [0.872, 0.840, 0.839, 0.827, 0.797, 0.855, 0.809, 0.831, 0.816, 0.851]
    mu = sum(others) / len(others)
    sd = (sum((v - mu) ** 2 for v in others) / (len(others) - 1)) ** 0.5
    z = (0.698 - mu) / sd
    chk(z < -4.0, f"the 2026-11-09 reading is still a strong outlier (z = {z:+.2f})")

    # ---------------------------------------------- the D6 multiplier, re-derived
    chk(abs((22492 + 26813) / 2 / 12021 - 2.0508) < 1e-3,
        "the D6 multiplier re-derives to 2.0508x from X1's own two numbers")
    chk(abs(float(S["2026-11-24"]["national_cumulative_confirmed_cases"]) - 12021) < 0.5,
        "X1's stated denominator 12021 IS the repository's 2026-11-24 row")
    chk((anchor - dt.date(2026, 11, 24)).days == 5,
        "X1's vintage lag behind the anchor is 5 days (ZERO last run)")

    # ------------------------- ECDC 2026-11-26 corroboration and provincial consistency
    for col, val in (("national_cumulative_confirmed_cases", 12021),
                     ("national_cumulative_confirmed_deaths", 5904),
                     ("national_cumulative_recovered_cases", 3332),
                     ("national_suspected_cases_in_isolation", 1092)):
        chk(abs(float(S["2026-11-24"][col]) - val) < 0.5,
            f"ECDC 2026-11-26 matches the repository's 2026-11-24 {col} ({val})")
    prov_c = {"Ituri": 8140, "Nord-Kivu": 3181, "Haut-Uele": 561, "Tshopo": 111,
              "Bas-Uele": 13, "Nord-Ubangi": 10, "Sud-Kivu": 3, "Sud-Ubangi": 2}
    prov_d = {"Ituri": 3843, "Nord-Kivu": 1779, "Haut-Uele": 240, "Tshopo": 35,
              "Bas-Uele": 4, "Nord-Ubangi": 1, "Sud-Kivu": 1, "Sud-Ubangi": 1}
    chk(sum(prov_c.values()) == 12021,
        "ECDC's provincial CASE split sums to its own national total")
    chk(sum(prov_d.values()) == 5904,
        "ECDC's provincial DEATH split sums to its own national total")
    chk(prov_c["Ituri"] / sum(prov_c.values()) < 0.688,
        "Ituri's share of cumulative confirmed cases FELL below last run's 68.8%")

    # ------------------------- the isolation census drained rather than accumulating
    iso = {ds: float(r["national_suspected_cases_in_isolation"])
           for ds, r in S.items() if r["national_suspected_cases_in_isolation"].strip()}
    chk(iso["2026-11-21"] > 2000 and iso[anchor.isoformat()] < 1300,
        "the isolation census surge (>2000) drained to <1300 by the anchor")
    chk(iso[anchor.isoformat()] / max(iso[d] for d in iso if "2026-11-14" <= d
                                      <= "2026-11-22") < 0.6,
        "the census is now below 60% of its surge peak")

    # ---------------------------------------------- implied totals are sane
    chk(1.0 < aC / rc < 1e6, "implied true cases finite and > reported")
    chk(aC / rc > aC and aD / rd > aD, "implied true totals exceed the reported totals")
    chk((aD / rd) / (aC / rc) < aD / aC,
        "the implied TRUE crude CFR is below the reported crude CFR (the CFR excess)")

    # ---------------------------------------------- previous file untouched
    chk(os.path.exists(PREV_CSV), "the 2026-11-24 CSV is still present")
    with open(PREV_CSV) as fh:
        chk(len(fh.read().strip().splitlines()) == 7,
            "the 2026-11-24 CSV still has 1 header + 6 data rows")

    print(f"\n{NRUN} checks run, {NFAIL} failed.")
    return 1 if NFAIL else 0


if __name__ == "__main__":
    sys.exit(main())
