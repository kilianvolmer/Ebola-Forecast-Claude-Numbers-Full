#!/usr/bin/env python3
"""
SELF-CHECK for forecasts/underreporting/2026-11-10_full.csv.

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
CSV_PATH = os.path.join(REPO, "forecasts", "underreporting", "2026-11-10_full.csv")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
META = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily_metadata.json")

FORECAST_DATE = "2026-11-10"
CUTOFF_DATE = dt.date(2026, 11, 10)      # information cutoff 2026-11-10T00:00Z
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
check(ANCHOR == "2026-11-07", f"anchor_date re-derivation gave {ANCHOR}")
check(aC == 10920, f"anchor cases re-derivation gave {aC}")
check(aD == 5323, f"anchor deaths re-derivation gave {aD}")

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
check(float(fb["values"]["national_cumulative_confirmed_cases"]) == aC,
      "anchor cases do not match the metadata SitRep entry")
check(float(fb["values"]["national_cumulative_confirmed_deaths"]) == aD,
      "anchor deaths do not match the metadata SitRep entry")
print(f"anchor row traces to INSP SitRep n.{fb.get('report_number')} "
      f"({fb.get('post_url')})")

series = {"C": [], "D": [], "R": []}
prev_anchor = {}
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
                if r["date"] == "2026-10-31":
                    prev_anchor[k] = float(v)
check(prev_anchor.get("C") == 10467.0,
      f"2026-10-31 cases now {prev_anchor.get('C')}, the 2026-11-03 run published 10467")
check(prev_anchor.get("D") == 5103.0,
      f"2026-10-31 deaths now {prev_anchor.get('D')}, the 2026-11-03 run published 5103")
check(prev_anchor.get("R") == 2824.0,
      f"2026-10-31 recovered now {prev_anchor.get('R')}, prior run published 2824")
for k, xs in series.items():
    for i in range(len(xs) - 1):
        check(xs[i + 1][1] >= xs[i][1],
              f"series {k} decreases at {xs[i + 1][0]}")
print("previous run's anchor row (2026-10-31) unchanged in all three cumulative "
      "columns; all cumulative series monotone")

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
print(f"2026-10-30 resolved: mirror 5058 retained over the rejected scrape 5372; the "
      f"difference is exactly 314, matching ECDC's stated harmonisation addition")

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
check(abs(w["tail"] - 636.0) < 1e-9, f"tail segment is {w['tail']}, expected 636")
unmeas = (w["gap"] + w["tail"]) / aD
check(abs(unmeas - 0.350) < 1e-3,
      f"unmeasured share of s re-derived as {unmeas:.4f}, generator printed 35.0%")
s_pre = 0.59 + 0.03
s_gap = 0.5 * (s_pre + 264 / 372)
s_applied = (w["pre_s1"] * s_pre + w["gap"] * s_gap + w["don619"] * (264 / 372)
             + w["don622"] * (307 / 482) + w["tail"] * (307 / 482)) / aD
check(abs(s_applied - 0.6402) < 5e-4,
      f"re-derived s = {s_applied:.4f}, generator printed 0.6402")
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
C_1104 = dict((d.isoformat(), v) for d, v in series["C"]).get("2026-11-04")
check(C_1104 == 10741.0,
      f"repository C(2026-11-04) = {C_1104}, X1 states 10741")
mult = ((20186 + 24307) / 2) / 10741.0
check(abs(mult - 2.0712) < 5e-4, f"re-derived D6 multiplier {mult:.4f}, expected 2.0712")
check(abs(15508 / 10741.0 - 1.4438) < 5e-4, "D6 90% low mismatch")
check(abs(32571 / 10741.0 - 3.0324) < 5e-4, "D6 90% high mismatch")
print(f"D6 multiplier re-derived from X1's own numbers = {mult:.4f}x "
      f"(90% {15508 / 10741.0:.4f}-{32571 / 10741.0:.4f}x); denominator matches the "
      f"repository's 2026-11-04 row")

# ------------- independent re-derivation of the D5 leg-A contact-follow-up lever -------
FU_PREV, FU_NOW, F_ROUTE, RECOV, LEGA_PRIOR = 0.872, 0.698, 0.20, 0.50, 0.75
lega_mult = 1.0 - (1.0 - RECOV) * F_ROUTE * (1.0 - FU_NOW / FU_PREV)
lega = round(LEGA_PRIOR * lega_mult, 3)
check(abs(lega - 0.735) < 1e-9,
      f"re-derived D5 leg A mean = {lega}, generator used 0.735")
check(lega < LEGA_PRIOR, "the contact-follow-up lever must LOWER leg A")
check(lega > LEGA_PRIOR * (FU_NOW / FU_PREV),
      "the damped leg A must sit above the face-value scaling")
print(f"D5 leg A re-derived: 0.750 x {lega_mult:.4f} = {lega:.3f} "
      f"(face value would be {LEGA_PRIOR * FU_NOW / FU_PREV:.3f})")

# --------- the anchor row is corroborated by an independent external publication -------
# ECDC's update of 2026-11-09 states 10 920 / 5 323 / 1 010 / 2 940 "data up to 7
# November".  Those are checked against the repository here as a CONSISTENCY test only;
# no ECDC figure enters any forecast arithmetic.
ECDC = {"national_cumulative_confirmed_cases": 10920.0,
        "national_cumulative_confirmed_deaths": 5323.0,
        "national_suspected_cases_in_isolation": 1010.0,
        "national_cumulative_recovered_cases": 2940.0}
anchor_row = {}
with open(DRC_CSV) as fh:
    for r in csv.DictReader(fh):
        if r.get("date") == ANCHOR:
            anchor_row = r
for col, v in ECDC.items():
    got = (anchor_row.get(col) or "").strip()
    check(got != "" and float(got) == v,
          f"anchor row {col} = '{got}', ECDC 2026-11-09 states {v:.0f}")
print("ECDC's 2026-11-09 update matches the repository's anchor row in all four columns")

# --------------------------------------------- the previous round's CSV is untouched --
PREV = os.path.join(REPO, "forecasts", "underreporting", "2026-11-03_full.csv")
check(os.path.exists(PREV), "the 2026-11-03 CSV is missing")
with open(PREV) as fh:
    prev_rows = list(csv.reader(fh))
check(len(prev_rows) == 7, f"the 2026-11-03 CSV has {len(prev_rows)} lines, expected 7")
check(prev_rows[0] == HEADER, "the 2026-11-03 CSV's header was altered")
check(prev_rows[1][0] == "2026-11-03",
      "the 2026-11-03 CSV's forecast_date column was altered")
check(prev_rows[1][1] == "2026-10-31",
      "the 2026-11-03 CSV's anchor_date column was altered")
check(prev_rows[1][14] == "0.560",
      f"the 2026-11-03 CSV's published case median is now {prev_rows[1][14]}, "
      f"expected 0.560")
print("previous round's CSV present and unaltered (6 rows + header, case median 0.560)")

# ------------------------------------------------------------------------------ report
print(f"\n{n_checks} checks run, {len(fails)} failed")
if fails:
    for f in fails:
        print("  FAIL:", f)
    sys.exit(1)
print("ALL CHECKS PASS")
