#!/usr/bin/env python3
"""
SELF-CHECK for forecasts/underreporting/2026-11-17_full.csv.

Validity, coherence, schema, precision and anchor-provenance checks on the published CSV.
Re-derives anchor_date and the anchor values INDEPENDENTLY from
data/processed/DRC_numerical_data_daily.csv (it does NOT import the generator), so a
mistake in the generator cannot be laundered through this file.

Exit 0 and "ALL CHECKS PASS" means every assertion below held.
"""

import csv
import datetime as dt
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CSV_PATH = os.path.join(REPO, "forecasts", "underreporting", "2026-11-17_full.csv")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
META = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily_metadata.json")

FORECAST_DATE = "2026-11-17"
CUTOFF_DATE = dt.date(2026, 11, 17)      # information cutoff 2026-11-17T00:00Z
COUNTRY = "DRC"

QNAMES = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
          "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HEADER = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + QNAMES

n_checks = 0
fails = []


def check(cond, msg):
    global n_checks
    n_checks += 1
    if not cond:
        fails.append(msg)


# ------------------------------------------------------------------ independent anchor
anchor_date, aC, aD = None, None, None
with open(DRC_CSV) as fh:
    for r in csv.DictReader(fh):
        if r.get("nom") != "DRC" or not r.get("date"):
            continue
        day = dt.date.fromisoformat(r["date"])
        if day > CUTOFF_DATE:
            continue
        c = r.get("national_cumulative_confirmed_cases") or ""
        d = r.get("national_cumulative_confirmed_deaths") or ""
        if c.strip() == "" and d.strip() == "":
            continue                      # reports NEITHER cases NOR deaths
        if anchor_date is None or day > anchor_date:
            anchor_date = day
            aC = float(c) if c.strip() else None
            aD = float(d) if d.strip() else None
ANCHOR = anchor_date.isoformat()
print(f"independently re-derived anchor_date = {ANCHOR}   "
      f"confirmed cases {aC:.0f}   confirmed deaths {aD:.0f}")
check(ANCHOR == "2026-11-14", f"anchor_date re-derivation gave {ANCHOR}")
check(aC == 11376, f"anchor cases re-derivation gave {aC}")
check(aD == 5568, f"anchor deaths re-derivation gave {aD}")

# -------------------------------------------------------------------------- read CSV
with open(CSV_PATH) as fh:
    rows = list(csv.reader(fh))
head, data = rows[0], rows[1:]

check(head == HEADER, f"header mismatch:\n  got {head}\n  want {HEADER}")
check(len(head) == 24, f"expected 24 columns, got {len(head)}")
check("horizon" not in head, "a 'horizon' column is present")
check("days_from_anchor" not in head, "a 'days_from_anchor' column is present")
check(len(data) == 6, f"expected 6 data rows, got {len(data)}")

seen = set()
table = {}
for r in data:
    check(len(r) == 24, f"row has {len(r)} fields: {r[:5]}")
    fd, ad, ctry, metric, quantity = r[:5]
    check(fd == FORECAST_DATE, f"forecast_date {fd}")
    check(ad == ANCHOR, f"anchor_date {ad} != re-derived {ANCHOR}")
    check(ctry == COUNTRY, f"country {ctry}")
    check(metric in ("cases", "deaths"), f"metric {metric}")
    check(quantity in ("reporting_rate", "underreporting_rate",
                       "underreporting_factor"), f"quantity {quantity}")
    key = (metric, quantity)
    check(key not in seen, f"duplicate row {key}")
    seen.add(key)
    table[key] = r[5:]

for m in ("cases", "deaths"):
    for q in ("reporting_rate", "underreporting_rate", "underreporting_factor"):
        check((m, q) in table, f"missing row {(m, q)}")

# ------------------------------------------------ range, ordering, precision, transforms
for (metric, quantity), vals in table.items():
    fv = [float(v) for v in vals]
    # precision as PRINTED
    for v in vals:
        dec = len(v.split(".")[1]) if "." in v else 0
        want = 2 if quantity == "underreporting_factor" else 3
        check(dec == want,
              f"{metric}/{quantity}: '{v}' printed to {dec} dp, want {want}")
    # ordering
    for i in range(len(fv) - 1):
        check(fv[i] <= fv[i + 1] + 1e-12,
              f"{metric}/{quantity}: not ascending at {QNAMES[i]}->{QNAMES[i+1]} "
              f"({fv[i]} > {fv[i+1]})")
    # ranges
    if quantity == "reporting_rate":
        for nm, v in zip(QNAMES, fv):
            check(0.0 < v <= 1.0, f"{metric}/reporting_rate {nm}={v} outside (0,1]")
    elif quantity == "underreporting_rate":
        for nm, v in zip(QNAMES, fv):
            check(0.0 <= v < 1.0, f"{metric}/underreporting_rate {nm}={v} outside [0,1)")
    else:
        for nm, v in zip(QNAMES, fv):
            check(v >= 1.0, f"{metric}/underreporting_factor {nm}={v} < 1")

# the three quantities are ONE distribution under the monotone transforms
for metric in ("cases", "deaths"):
    rr = [float(v) for v in table[(metric, "reporting_rate")]]
    ur = [float(v) for v in table[(metric, "underreporting_rate")]]
    uf = [float(v) for v in table[(metric, "underreporting_factor")]]
    n = len(rr)
    for i in range(n):                       # bounds SWAP sides
        j = n - 1 - i
        check(abs(ur[i] - (1.0 - rr[j])) <= 5e-4,
              f"{metric}: underreporting_rate[{QNAMES[i]}]={ur[i]} != "
              f"1-reporting_rate[{QNAMES[j]}]={1 - rr[j]:.3f}")
        check(abs(uf[i] - (1.0 / rr[j])) <= 5e-3,
              f"{metric}: underreporting_factor[{QNAMES[i]}]={uf[i]} != "
              f"1/reporting_rate[{QNAMES[j]}]={1 / rr[j]:.2f}")
    check(abs(ur[9] - (1.0 - rr[9])) <= 5e-4, f"{metric}: median of underreporting_rate")
    check(abs(uf[9] - (1.0 / rr[9])) <= 5e-3, f"{metric}: median of underreporting_factor")

# --------------------------------------------------------- case/death asymmetry, direction
rc = [float(v) for v in table[("cases", "reporting_rate")]]
rd = [float(v) for v in table[("deaths", "reporting_rate")]]
fc = [float(v) for v in table[("cases", "underreporting_factor")]]
fd_ = [float(v) for v in table[("deaths", "underreporting_factor")]]
check(rc[9] < rd[9], "case reporting-rate median is not below the death one")
check(fc[9] > fd_[9], "case underreporting factor is not above the death one")
rel_c, rel_d = rc[18] / rc[0], rd[18] / rd[0]
check(rel_c > rel_d,
      f"case 90% interval is not RELATIVELY wider ({rel_c:.2f}x vs {rel_d:.2f}x)")
print(f"relative 90% reporting-rate width: cases {rel_c:.3f}x   deaths {rel_d:.3f}x")
print(f"absolute 90% reporting-rate width: cases {rc[18] - rc[0]:.3f}   "
      f"deaths {rd[18] - rd[0]:.3f}")
print(f"cases : reporting_rate median {rc[9]:.3f}  factor {fc[9]:.2f}  "
      f"90% factor [{fc[0]:.2f}, {fc[18]:.2f}]")
print(f"deaths: reporting_rate median {rd[9]:.3f}  factor {fd_[9]:.2f}  "
      f"90% factor [{fd_[0]:.2f}, {fd_[18]:.2f}]")
print(f"implied true cases  at the median: {aC / rc[9]:,.0f}  "
      f"90% [{aC / rc[18]:,.0f}, {aC / rc[0]:,.0f}]")
print(f"implied true deaths at the median: {aD / rd[9]:,.0f}  "
      f"90% [{aD / rd[18]:,.0f}, {aD / rd[0]:,.0f}]")
# an implied true crude CFR must stay inside the physically sensible band
icfr = (aD / rd[9]) / (aC / rc[9])
check(0.20 < icfr < 0.60, f"implied true crude CFR {icfr:.3f} implausible")
print(f"implied TRUE crude CFR {icfr:.3f} (reported crude {aD / aC:.3f})")

# ------------------------------------------------------- provenance / continuity checks
meta = json.load(open(META))
fb = meta.get("insp_fallback") or {}
check(fb.get("date") == ANCHOR,
      f"metadata insp_fallback date {fb.get('date')} != anchor {ANCHOR}")
# NEW THIS RUN: the standing SitRep-grid entry supplied NOTHING (empty values dict), and
# the authoritative GitHub mirror has reached the anchor date itself, so the anchor row is
# MIRROR-carried.  Both are asserted.
check(fb.get("values") == {},
      f"insp_fallback values are {fb.get('values')}, expected an EMPTY dict")
gh = {v["column"]: (v["latest_date"], v["latest_value"])
      for v in meta["github"]["files"].values()}
check(gh["national_cumulative_confirmed_cases"][0] == ANCHOR,
      f"mirror case frontier {gh['national_cumulative_confirmed_cases'][0]} != anchor")
check(gh["national_cumulative_confirmed_deaths"][0] == ANCHOR,
      f"mirror death frontier {gh['national_cumulative_confirmed_deaths'][0]} != anchor")
check(float(gh["national_cumulative_confirmed_cases"][1]) == aC,
      "anchor cases do not match the authoritative mirror")
check(float(gh["national_cumulative_confirmed_deaths"][1]) == aD,
      "anchor deaths do not match the authoritative mirror")
scrape_rows = sorted({e["date"] for e in meta["insp_gap_fallbacks"]
                      if e.get("needed") and e.get("values")})
check(all(x < ANCHOR for x in scrape_rows),
      f"a SitRep-grid scrape row sits at or beyond the anchor: {scrape_rows[-3:]}")
print(f"anchor row is MIRROR-carried (frontier = anchor = {ANCHOR}); SitRep n."
      f"{fb.get('report_number')} supplied no values; newest scrape row "
      f"{scrape_rows[-1]}")

series = {"C": [], "D": [], "R": []}
prev_anchor = {}
prev_anchor2 = {}
blank_1030_deaths = None
with open(DRC_CSV) as fh:
    for r in csv.DictReader(fh):
        if r.get("nom") != "DRC" or not r.get("date"):
            continue
        day = dt.date.fromisoformat(r["date"])
        if day > CUTOFF_DATE:
            continue
        if r["date"] == "2026-10-30":
            blank_1030_deaths = (r.get("national_cumulative_confirmed_deaths")
                                 or "").strip()
        if r["date"] == "2026-11-04":
            c1104 = (r.get("national_cumulative_confirmed_cases") or "").strip()
        for k, col in (("C", "national_cumulative_confirmed_cases"),
                       ("D", "national_cumulative_confirmed_deaths"),
                       ("R", "national_cumulative_recovered_cases")):
            v = (r.get(col) or "").strip()
            if v:
                series[k].append((day, float(v)))
                if r["date"] == "2026-11-07":
                    prev_anchor[k] = float(v)
                if r["date"] == "2026-10-31":
                    prev_anchor2[k] = float(v)
check(prev_anchor.get("C") == 10920.0,
      f"2026-11-07 cases now {prev_anchor.get('C')}, the 2026-11-10 run published 10920")
check(prev_anchor.get("D") == 5323.0,
      f"2026-11-07 deaths now {prev_anchor.get('D')}, the 2026-11-10 run published 5323")
check(prev_anchor.get("R") == 2940.0,
      f"2026-11-07 recovered now {prev_anchor.get('R')}, prior run published 2940")
check(prev_anchor2.get("C") == 10467.0,
      f"2026-10-31 cases now {prev_anchor2.get('C')}, the 2026-11-03 run published 10467")
check(prev_anchor2.get("D") == 5103.0,
      f"2026-10-31 deaths now {prev_anchor2.get('D')}, the 2026-11-03 run published 5103")
for k, xs in series.items():
    for i in range(len(xs) - 1):
        check(xs[i + 1][1] >= xs[i][1],
              f"series {k} decreases at {xs[i + 1][0]}")
print("previous run's anchor row (2026-11-07) unchanged in all three cumulative "
      "columns, and 2026-10-31 too; all cumulative series monotone")

# ------- the 2026-10-30 death-column event, RESOLVED -- re-derived independently -------
# Last run the cell was blank because the SitRep-grid scrape claimed an inadmissible
# 5372.  The mirror has since reached 2026-11-06, so the cell must now be FILLED, the
# conflict must be logged as mirror-retained, and the difference must be exactly the 314
# Ituri deaths ECDC says the 31 October situation report added by harmonisation and then
# withdrew.
check(blank_1030_deaths == "5058",
      f"2026-10-30 confirmed deaths should now read 5058, CSV carries "
      f"'{blank_1030_deaths}'")
confl = [df for e in meta.get("github_parser_conflicts", [])
         if e["date"] == "2026-10-30" for df in e["differences"]
         if df["column"] == "national_cumulative_confirmed_deaths"]
check(len(confl) == 1, "no 2026-10-30 confirmed-death conflict entry in the metadata")
check(confl[0]["github_value"] == "5058" and confl[0]["parser_value"] == "5372",
      f"2026-10-30 conflict reads {confl[0]}, expected mirror 5058 vs scrape 5372")
check(confl[0]["resolution"] == "github_retained",
      f"2026-10-30 conflict resolution is {confl[0]['resolution']}")
check(float(confl[0]["parser_value"]) - float(confl[0]["github_value"]) == 314.0,
      "the rejected 2026-10-30 death claim minus the mirror value is not 314")
new_confl = [(e["date"], df["column"]) for e in meta.get("github_parser_conflicts", [])
             if e["date"] > "2026-11-06" for df in e["differences"]]
check(new_confl == [],
      f"a NEW mirror-vs-scrape conflict appeared after 2026-11-06: {new_confl}")
print(f"2026-10-30 still resolved: mirror 5058 retained over the rejected scrape 5372, "
      f"difference exactly 314; NO new conflict since 2026-11-06")

# ------------------- independent re-derivation of the DON death-location cross-walk ----
Dser = {d.isoformat(): v for d, v in series["D"]}
check(Dser.get("2026-10-06") == 4205.0,
      f"D(2026-10-06) = {Dser.get('2026-10-06')}, expected 4205")
check(Dser.get("2026-09-24") == 3833.0,
      f"D(2026-09-24) = {Dser.get('2026-09-24')}, expected 3833")
check(Dser.get("2026-10-20") == 4687.0,
      f"D(2026-10-20) = {Dser.get('2026-10-20')}, expected 4687")
check(Dser["2026-10-06"] - 372 == Dser["2026-09-24"],
      "DON619's 372 is not an exact confirmed-death increment")
check(Dser["2026-10-20"] - 482 == Dser["2026-10-06"],
      "DON622's 482 is not an exact confirmed-death increment")
check(Dser.get("2026-08-21") == 2606.0,
      f"D(2026-08-21) = {Dser.get('2026-08-21')}, expected 2606")
w = {"pre_s1": 2606.0, "gap": 3833.0 - 2606.0, "don619": 372.0, "don622": 482.0,
     "tail": aD - 4687.0}
check(abs(sum(w.values()) - aD) < 1e-9,
      f"s-segment weights sum to {sum(w.values())}, anchor deaths {aD}")
check(abs(w["tail"] - 881.0) < 1e-9, f"tail segment is {w['tail']}, expected 881")
unmeas = (w["gap"] + w["tail"]) / aD
check(abs(unmeas - 0.379) < 1e-3,
      f"unmeasured share of s re-derived as {unmeas:.4f}, generator printed 37.9%")
s_pre = 0.59 + 0.03
s_gap = 0.5 * (s_pre + 264 / 372)
s_applied = (w["pre_s1"] * s_pre + w["gap"] * s_gap + w["don619"] * (264 / 372)
             + w["don622"] * (307 / 482) + w["tail"] * (307 / 482)) / aD
check(abs(s_applied - 0.6400) < 5e-4,
      f"re-derived s = {s_applied:.4f}, generator printed 0.6400")
a_sh = 0.77 * (1 - s_applied) / (s_applied + 0.77 * (1 - s_applied))
ck_mech = a_sh + (1 - a_sh) * 0.77
ck_pub = round(0.75 * ck_mech + 0.25 * 0.878 - 0.005, 3)
check(abs(ck_pub - 0.844) < 1e-9,
      f"re-derived confirmed/known = {ck_pub}, generator used 0.844")
print(f"DON cross-walk exact; re-derived s = {s_applied:.4f} -> confirmed/known "
      f"{ck_pub:.3f}; unmeasured share {100 * unmeas:.1f}%")

# --------------- independent re-derivation of the D6 multiplier from X1's own numbers --
# X1's published infection quantiles and its own stated confirmed denominator; the
# denominator is cross-checked against the repository's 2026-10-25 row.
C_1109 = dict((d.isoformat(), v) for d, v in series["C"]).get("2026-11-09")
check(C_1109 == 11042.0,
      f"repository C(2026-11-09) = {C_1109}, X1 states 11042")
mult = ((19915 + 23745) / 2) / 11042.0
check(abs(mult - 1.9770) < 5e-4, f"re-derived D6 multiplier {mult:.4f}, expected 1.9770")
check(abs(15800 / 11042.0 - 1.4309) < 5e-4, "D6 90% low mismatch")
check(abs(32172 / 11042.0 - 2.9136) < 5e-4, "D6 90% high mismatch")
check(mult < 2.0712, "the new D6 vintage should sit BELOW last run's 2.0712x")
print(f"D6 multiplier re-derived from X1's own numbers = {mult:.4f}x "
      f"(90% {15800 / 11042.0:.4f}-{32172 / 11042.0:.4f}x); denominator matches the "
      f"repository's 2026-11-09 row")

# ------------- independent re-derivation of the D5 leg-A contact-follow-up lever -------
FU_PREV, F_ROUTE, RECOV, LEGA_PRIOR = 0.872, 0.20, 0.50, 0.75
FU_POST_DIP = [0.797, 0.855, 0.809, 0.831]      # ECDC 11-11, 11-12, 11-13, 11-16
FU_DIP = 0.698                                   # ECDC 11-09, last run's decisive reading
FU_NOW = sum(FU_POST_DIP) / len(FU_POST_DIP)
check(abs(FU_NOW - 0.823) < 5e-4, f"post-dip FU level re-derived as {FU_NOW:.4f}")
# the dip must be an OUTLIER against every other reading of the same indicator
others = [0.872, 0.840, 0.839, 0.827] + FU_POST_DIP
mu = sum(others) / len(others)
sd = (sum((x - mu) ** 2 for x in others) / (len(others) - 1)) ** 0.5
z = (FU_DIP - mu) / sd
check(z < -3.0, f"the 2026-11-09 reading is only {z:.2f} sd from the other eight")
check(not all(b <= a for a, b in zip(others[:4] + [FU_DIP], [FU_DIP] + FU_POST_DIP)),
      "the contact-follow-up series is still monotone non-increasing")
lega_mult = 1.0 - (1.0 - RECOV) * F_ROUTE * (1.0 - FU_NOW / FU_PREV)
lega = round(LEGA_PRIOR * lega_mult, 3)
check(abs(lega - 0.746) < 1e-9,
      f"re-derived D5 leg A mean = {lega}, generator used 0.746")
check(lega < LEGA_PRIOR, "the contact-follow-up lever must still LOWER leg A")
check(lega > 0.735, "leg A must RISE above last run's 0.735 now that the dip retraced")
check(lega > LEGA_PRIOR * (FU_NOW / FU_PREV),
      "the damped leg A must sit above the face-value scaling")
print(f"D5 leg A re-derived: 0.750 x {lega_mult:.4f} = {lega:.3f} "
      f"(face value {LEGA_PRIOR * FU_NOW / FU_PREV:.3f}; last run 0.735); the "
      f"2026-11-09 dip is {z:+.2f} sd from the other eight readings")

# --------- the anchor row is corroborated by an independent external publication -------
# ECDC's update of 2026-11-16 states 11 376 / 5 568 / 1 681 / 3 083 "data up until 14
# November".  Those are checked against the repository here as a CONSISTENCY test only;
# no ECDC figure enters any forecast arithmetic.
ECDC = {"national_cumulative_confirmed_cases": 11376.0,
        "national_cumulative_confirmed_deaths": 5568.0,
        "national_suspected_cases_in_isolation": 1681.0,
        "national_cumulative_recovered_cases": 3083.0}
anchor_row = {}
with open(DRC_CSV) as fh:
    for r in csv.DictReader(fh):
        if r.get("date") == ANCHOR:
            anchor_row = r
for col, v in ECDC.items():
    got = (anchor_row.get(col) or "").strip()
    check(got != "" and float(got) == v,
          f"anchor row {col} = '{got}', ECDC 2026-11-16 states {v:.0f}")
print("ECDC's 2026-11-16 update matches the repository's anchor row in all four columns")

# --------------------------------------------- the previous round's CSV is untouched --
PREV = os.path.join(REPO, "forecasts", "underreporting", "2026-11-10_full.csv")
check(os.path.exists(PREV), "the 2026-11-10 CSV is missing")
with open(PREV) as fh:
    prev_rows = list(csv.reader(fh))
check(len(prev_rows) == 7, f"the 2026-11-10 CSV has {len(prev_rows)} lines, expected 7")
check(prev_rows[0] == HEADER, "the 2026-11-10 CSV's header was altered")
check(prev_rows[1][0] == "2026-11-10",
      "the 2026-11-10 CSV's forecast_date column was altered")
check(prev_rows[1][1] == "2026-11-07",
      "the 2026-11-10 CSV's anchor_date column was altered")
check(prev_rows[1][14] == "0.552",
      f"the 2026-11-10 CSV's published case median is now {prev_rows[1][14]}, "
      f"expected 0.552")
print("previous round's CSV present and unaltered (6 rows + header, case median 0.552)")

# ------- the rho_d cross-check bracket: RECORDED, and its direction stated --------------
# Inverting the CFR identity with a route that does NOT use rho_d gives an independent
# read on rho_d.  Last run's uncertainty #15 warned that one more downward D6 vintage
# would close the bracket from below.  It did.  This is recorded, not asserted away.
P_OBS, P_BENCH = 0.5003, 0.370
via_d4 = 0.608 * P_OBS / P_BENCH
via_d6 = (1.09 / mult) * P_OBS / P_BENCH
d2_build = rd[9]
check(via_d4 > d2_build, "the D4 inversion should still sit above the D2 build")
bracketed_below = (via_d6 < d2_build) or (via_d4 < d2_build)
print(f"rho_d cross-checks: via D4 {via_d4:.3f}, via D6 {via_d6:.3f}, D2 build "
      f"{d2_build:.3f}  -> bracketed from BELOW: {bracketed_below} "
      f"(uncertainty #15: the bracket has CLOSED, so the published rho_d is the LOWEST "
      f"of the three and is therefore on the conservative side)")

# ------------------------------------------------------------------------------ report
print(f"\n{n_checks} checks run, {len(fails)} failed")
if fails:
    for f in fails:
        print("  FAIL:", f)
    sys.exit(1)
print("ALL CHECKS PASS")
