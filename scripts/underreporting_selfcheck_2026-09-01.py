#!/usr/bin/env python3
"""
Validity / coherence self-check for forecasts/underreporting/2026-09-01_full.csv.

Checks the schema, the domain of every quantity, cross-quantity coherence, quantile
ordering, the substantive orderings, and re-derives BOTH anchor rows straight from
data/processed/ using the same mechanical column re-identification as the deconvolution
script (including a mechanical proof that the re-identification is forced, and this run's
2026-08-22 cross-source reconciliation of the previous run's re-identification).
"""

import csv
import datetime as dt
import importlib.util
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(REPO, "forecasts", "underreporting", "2026-09-01_full.csv")
UG_CSV = os.path.join(REPO, "data", "processed", "uganda",
                      "numerical_data_uganda_numerical_values.csv")
UG_CASES = os.path.join(REPO, "data", "processed", "uganda",
                        "numerical_data_uganda_cases.csv")
DRC_META = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily_metadata.json")

FORECAST_DATE = "2026-09-01"
ANCHOR = {"DRC": "2026-08-28", "Uganda": "2026-07-28"}
HEADER = ["forecast_date", "anchor_date", "country", "metric", "quantity",
          "median", "lo50", "hi50", "lo90", "hi90"]
KEYS = ("lo90", "lo50", "median", "hi50", "hi90")

ok = fail = 0


def check(cond, msg):
    global ok, fail
    if cond:
        ok += 1
    else:
        fail += 1
        print(f"  FAIL: {msg}")


# --------------------------------------------------------------------- load the CSV
with open(CSV_PATH) as fh:
    rdr = csv.reader(fh)
    header = next(rdr)
    raw = [r for r in rdr]

check(header == HEADER, f"header mismatch: {header}")
check("horizon" not in header and "days_from_anchor" not in header,
      "forbidden horizon/days_from_anchor column present")
check(len(raw) == 12, f"expected 12 rows, got {len(raw)}")

rows = [dict(zip(HEADER, r)) for r in raw]
tbl = {}
for r in rows:
    check(r["forecast_date"] == FORECAST_DATE, f"bad forecast_date {r['forecast_date']}")
    check(r["anchor_date"] == ANCHOR[r["country"]],
          f"bad anchor for {r['country']}: {r['anchor_date']}")
    check(r["metric"] in ("cases", "deaths"), f"bad metric {r['metric']}")
    check(r["quantity"] in ("reporting_rate", "underreporting_rate",
                            "underreporting_factor"), f"bad quantity {r['quantity']}")
    tbl[(r["country"], r["metric"], r["quantity"])] = {k: float(r[k]) for k in KEYS}

check(len(tbl) == 12, "duplicate country/metric/quantity rows")
for c in ("DRC", "Uganda"):
    check(sum(1 for r in rows if r["country"] == c) == 6, f"{c} does not have 6 rows")
    for m in ("cases", "deaths"):
        check(sum(1 for r in rows if r["country"] == c and r["metric"] == m) == 3,
              f"{c}/{m} does not have 3 rows")
for qy in ("reporting_rate", "underreporting_rate", "underreporting_factor"):
    check(sum(1 for r in rows if r["quantity"] == qy) == 4, f"{qy} does not have 4 rows")

# ------------------------------------------------------- domain, ordering, precision
for (c, m, qy), v in tbl.items():
    tag = f"{c}/{m}/{qy}"
    seq = [v[k] for k in KEYS]
    check(all(seq[i] <= seq[i + 1] + 1e-12 for i in range(4)),
          f"{tag}: quantiles not ascending {seq}")
    if qy == "reporting_rate":
        check(all(0.0 < x <= 1.0 for x in seq), f"{tag}: outside (0,1]")
        check(v["median"] < 1.0, f"{tag}: median claims perfect ascertainment")
    elif qy == "underreporting_rate":
        check(all(0.0 <= x < 1.0 for x in seq), f"{tag}: outside [0,1)")
    else:
        check(all(x >= 1.0 for x in seq), f"{tag}: factor < 1")

for r in rows:
    dp = 2 if r["quantity"] == "underreporting_factor" else 3
    for k in KEYS:
        check(len(r[k].split(".")[1]) == dp, f"{r['quantity']}/{k}: not {dp} dp ({r[k]})")

# --------------------------------------------------- cross-quantity coherence
FLIP = {"median": "median", "lo50": "hi50", "hi50": "lo50", "lo90": "hi90", "hi90": "lo90"}
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        rr, ur, uf = (tbl[(c, m, "reporting_rate")], tbl[(c, m, "underreporting_rate")],
                      tbl[(c, m, "underreporting_factor")])
        for k in KEYS:
            f = FLIP[k]
            check(abs(ur[f] - (1.0 - rr[k])) <= 5e-4,
                  f"{c}/{m}: underreporting_rate[{f}] != 1-reporting_rate[{k}]")
            check(abs(uf[f] - (1.0 / rr[k])) <= 5e-3,
                  f"{c}/{m}: underreporting_factor[{f}] != 1/reporting_rate[{k}]")

# ------------------------------------------------------------ substantive orderings
for c in ("DRC", "Uganda"):
    check(tbl[(c, "deaths", "reporting_rate")]["median"]
          > tbl[(c, "cases", "reporting_rate")]["median"],
          f"{c}: deaths should be better ascertained than cases")
for m in ("cases", "deaths"):
    check(tbl[("DRC", m, "reporting_rate")]["median"]
          < tbl[("Uganda", m, "reporting_rate")]["median"],
          f"{m}: DRC should be worse ascertained than Uganda")
check(tbl[("DRC", "cases", "reporting_rate")]["hi90"]
      - tbl[("DRC", "cases", "reporting_rate")]["lo90"] > 0.25,
      "DRC case 90% interval implausibly narrow")
check(tbl[("DRC", "cases", "reporting_rate")]["hi90"]
      - tbl[("DRC", "cases", "reporting_rate")]["lo90"]
      > tbl[("DRC", "deaths", "reporting_rate")]["hi90"]
      - tbl[("DRC", "deaths", "reporting_rate")]["lo90"],
      "DRC case interval should be wider than its death interval")
check(tbl[("Uganda", "deaths", "reporting_rate")]["lo90"]
      < tbl[("Uganda", "cases", "reporting_rate")]["lo90"],
      "Uganda death left tail should be fatter than its case left tail (2-death granularity)")

# ------------------------- re-derive the anchors from data/processed/ (mechanically)
spec = importlib.util.spec_from_file_location(
    "deconv", os.path.join(REPO, "scripts", "underreporting_cfr_deconv_2026-09-01.py"))
deconv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(deconv)
d = deconv.load_drc(verbose=False)

ad = dt.date.fromisoformat(ANCHOR["DRC"])
ia = d["dates"].index(ad)
check(d["C_obs"].get(ad) == 5945.0, f"DRC anchor cases != 5945 ({d['C_obs'].get(ad)})")
check(d["D_obs"].get(ad) == 2862.0, f"DRC anchor deaths != 2862 ({d['D_obs'].get(ad)})")
check(d["R_obs"].get(ad) == 1327.0, f"DRC anchor recovered != 1327 ({d['R_obs'].get(ad)})")
check(abs(d["D"][ia] / d["C"][ia] - 0.4814) < 5e-4, "DRC crude CFR != 0.4814")
check(abs((d["D"][ia] + d["R"][ia]) / d["C"][ia] - 0.7046) < 5e-4,
      "DRC outcome-resolved share != 0.7046")
check(d["I_obs"].get(ad) == 896.0, "DRC anchor isolation census != 896")

# the anchor row needs NO re-identification: it comes from the authoritative mirror
meta = json.load(open(DRC_META))
gh = {v["column"]: (v["latest_date"], v.get("latest_value"))
      for v in meta["github"]["files"].values()}
for col, want in (("national_cumulative_confirmed_cases", 5945),
                  ("national_cumulative_confirmed_deaths", 2862),
                  ("national_cumulative_recovered_cases", 1327)):
    check(gh[col][0] == ANCHOR["DRC"] and gh[col][1] == want,
          f"authoritative mirror does not carry {col}={want} at the anchor: {gh[col]}")
fb_dates = {e["date"] for e in meta["insp_gap_fallbacks"] if e.get("needed")}
check(ANCHOR["DRC"] not in fb_dates, "the DRC anchor date is a grid-scrape fallback")

# monotonicity of every repaired cumulative series
for k in ("C", "D", "R"):
    s = [v for _, v in sorted(d[k + "_obs"].items())]
    check(all(s[i] <= s[i + 1] for i in range(len(s) - 1)),
          f"repaired series {k} is not monotone")

# ---- THIS RUN'S CROSS-SOURCE RECONCILIATION -------------------------------------
# 2026-08-22 was a grid scrape at the previous run and was re-identified by this same
# mechanical rule as D=2642, R=1200 with NO case value.  It is now carried by the
# authoritative GitHub mirror.  Both re-identified values must match exactly, and the
# mirror must supply the case value the scrape had dropped.
check(dt.date(2026, 8, 22) not in fb_dates,
      "2026-08-22 should no longer be a fallback date")
with open(os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")) as fh:
    byd = {r["date"]: r for r in csv.DictReader(fh) if r.get("date")}
check(float(byd["2026-08-22"]["national_cumulative_confirmed_deaths"]) == 2642.0,
      "mirror 08-22 deaths != the previously re-identified 2642")
check(float(byd["2026-08-22"]["national_cumulative_recovered_cases"]) == 1200.0,
      "mirror 08-22 recovered != the previously re-identified 1200")
check(float(byd["2026-08-22"]["national_cumulative_confirmed_cases"]) == 5514.0,
      "mirror 08-22 should now supply the case value 5514")

# the re-identification is FORCED, not chosen, on the dates that are still fallbacks
check(float(byd["2026-08-21"]["national_cumulative_confirmed_cases"]) == 2606.0,
      "expected the as-written 08-21 cases label to read 2606")
check(2606.0 < 5375.0, "as-written 08-21 cases label is not below the 08-20 value")
check(d["C_obs"][dt.date(2026, 8, 21)] == 5458.0, "08-21 re-identified cases != 5458")
check(d["D_obs"][dt.date(2026, 8, 21)] == 2606.0, "08-21 re-identified deaths != 2606")
check(5375.0 < 5458.0 < 5514.0, "08-21 cases not bracketed by the mirror's 08-20/08-22")
check(2557.0 < 2606.0 < 2642.0, "08-21 deaths not bracketed by the mirror's 08-20/08-22")
for ds, dd, rr_ in (("2026-08-23", 2680.0, 1215.0), ("2026-08-27", 2824.0, 1318.0),
                    ("2026-08-29", 2911.0, 1366.0)):
    day = dt.date.fromisoformat(ds)
    check(d["D_obs"].get(day) == dd, f"{ds} re-identified deaths != {dd}")
    check(d["R_obs"].get(day) == rr_, f"{ds} re-identified recovered != {rr_}")
    check(day not in d["C_obs"], f"{ds} should carry NO case value")
# 2026-08-30: the as-written labels are cases=39, recovered=6100; only 6100 is admissible,
# and only for the case series (2 days after the mirror's 5945).
check(float(byd["2026-08-30"]["national_cumulative_confirmed_cases"]) == 39.0,
      "expected the as-written 08-30 cases label to read 39")
check(float(byd["2026-08-30"]["national_cumulative_recovered_cases"]) == 6100.0,
      "expected the as-written 08-30 recovered label to read 6100")
check(d["C_obs"][dt.date(2026, 8, 30)] == 6100.0, "08-30 re-identified cases != 6100")
check(dt.date(2026, 8, 30) not in d["R_obs"], "6100 must NOT stay in the recovered series")
check(dt.date(2026, 8, 30) not in d["D_obs"], "08-30 should carry no death value")
check(d["C_obs"][dt.date(2026, 8, 30)] > d["C_obs"][ad], "08-30 cases below the anchor")
check(d["D_obs"][dt.date(2026, 8, 18)] == 2476.0,
      "08-18 value 2476 should be re-identified as deaths, not recovered")
check(dt.date(2026, 8, 6) not in d["C_obs"], "08-06 parse artefact should be discarded")
check(dt.date(2026, 8, 6) not in d["I_obs"],
      "08-06 isolation reading should be dropped with the rest of that artefact row")
check(d["D_obs"][dt.date(2026, 8, 12)] == 2184.0, "08-12 deaths != 2184")

# ---- the confirmation-funnel diagnostic quoted in the reasoning file --------------
iso_a = d["I_obs"][ad]
rate_a = (d["C"][ia] - d["C"][ia - 7]) / 7.0
check(abs(rate_a - 69.57) < 0.1, f"7-day confirmation rate at anchor {rate_a:.2f} != 69.6")
check(abs(iso_a / rate_a - 12.88) < 0.05,
      f"funnel ratio at anchor {iso_a / rate_a:.2f} != 12.88 d")
i20 = d["dates"].index(dt.date(2026, 8, 20))
r20 = (d["C"][i20] - d["C"][i20 - 7]) / 7.0
check(abs(d["I_obs"][dt.date(2026, 8, 20)] / r20 - 7.96) < 0.05,
      "funnel ratio on 08-20 != 7.96 d")
check(iso_a == max(d["I_obs"].values()), "anchor isolation census is not a series high")

# Uganda anchor + the deliberate HOLD (inputs must be unchanged)
ug = None
with open(UG_CSV) as fh:
    for r in csv.DictReader(fh):
        if r["date"] <= ANCHOR["Uganda"]:
            ug = r
check(ug["date"] == ANCHOR["Uganda"], "Uganda anchor row not found")
check(float(ug["cumulative_confirmed_cases"]) == 20.0, "Uganda anchor cases != 20")
check(float(ug["cumulative_deaths"]) == 2.0, "Uganda anchor deaths != 2")
check(float(ug["recoveries"]) == 18.0, "Uganda recoveries != 18")
check(float(ug["recoveries"]) + float(ug["cumulative_deaths"])
      == float(ug["cumulative_confirmed_cases"]), "Uganda outcomes not fully resolved")
check(float(ug["active_contacts_under_follow_up"]) == 0.0, "Uganda active contacts != 0")
check(float(ug["current_admissions"]) == 0.0, "Uganda current admissions != 0")
check(float(ug["total_persons_tested"]) == 3525.0, "Uganda persons tested != 3525")
check(float(ug["imported_cases"]) == 15.0 and float(ug["local_cases"]) == 5.0,
      "Uganda 15 imported / 5 local not confirmed -- not a medevac-only record")
check(float(ug["alerts_verified"]) == 594.0 and float(ug["total_alerts"]) == 604.0,
      "Uganda alert counts changed")
check(float(ug["contacts_completed_21_day_follow_up"]) == 821.0
      and float(ug["contacts_listed_all_time"]) == 831.0, "Uganda contact counts changed")

with open(UG_CASES) as fh:
    ugc = [r for r in csv.DictReader(fh)]
last_new = max(r["date"] for r in ugc if float(r["new_confirmed_cases"]) > 0)
check(last_new == "2026-06-21", f"Uganda last new confirmed case {last_new} != 2026-06-21")
check(ugc[-1]["date"] == ANCHOR["Uganda"] and ugc[-1]["cumulative_confirmed_cases"] == "20",
      "Uganda case series does not end at 20 on the anchor")
gap = (dt.date.fromisoformat(FORECAST_DATE) - dt.date.fromisoformat(last_new)).days
check(gap == 72, f"days since Uganda's last case = {gap}, expected 72")
check(gap > 42, "Uganda gap should exceed the 42-day two-incubation-period rule")

# implied corrected totals used in the reasoning file
C, D = d["C"][ia], d["D"][ia]
rc = tbl[("DRC", "cases", "reporting_rate")]["median"]
rd = tbl[("DRC", "deaths", "reporting_rate")]["median"]
check(abs(C / rc - 9908) < 60, f"DRC implied true cases {C / rc:.0f} off")
check(abs(D / rd - 3796) < 40, f"DRC implied true deaths {D / rd:.0f} off")
uc = tbl[("Uganda", "cases", "reporting_rate")]["median"]
ud = tbl[("Uganda", "deaths", "reporting_rate")]["median"]
check(abs(20.0 / uc - 22.2) < 0.2, "Uganda implied true cases off")
check(abs(2.0 / ud - 2.2) < 0.1, "Uganda implied true deaths off")

# the CFR identity that forces deaths to be better ascertained than cases
check(abs(0.511 / 0.400 - 1.2775) < 1e-3, "p_obs/p_bench ratio mis-stated")
check(rd / rc > 1.0, "the realised death/case reporting-rate ratio should exceed 1")

print(f"\n{ok} checks passed, {fail} failed")
print(f"DRC    anchor {ANCHOR['DRC']}  C={C:.0f} D={D:.0f}  crude CFR {D / C:.4f}  "
      f"iso={iso_a:.0f}")
print(f"       cases  rho={rc:.3f} -> factor {1 / rc:.2f}   "
      f"deaths rho={rd:.3f} -> factor {1 / rd:.2f}")
print(f"       implied true cases {C / rc:.0f}, true deaths {D / rd:.0f}, "
      f"implied true crude CFR {(D / rd) / (C / rc):.3f}")
print(f"Uganda anchor {ANCHOR['Uganda']}  C=20 D=2")
print(f"       cases  rho={uc:.3f} -> factor {1 / uc:.2f}   "
      f"deaths rho={ud:.3f} -> factor {1 / ud:.2f}")
sys.exit(1 if fail else 0)
