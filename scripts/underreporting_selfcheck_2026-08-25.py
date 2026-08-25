#!/usr/bin/env python3
"""
Validity / coherence self-check for forecasts/underreporting/2026-08-25_full.csv.

Checks the schema, the domain of every quantity, cross-quantity coherence, quantile
ordering, the substantive orderings, and re-derives BOTH anchor rows straight from
data/processed/ using the same mechanical column re-identification as the deconvolution
script (including a mechanical proof that the re-identification is forced).
"""

import csv
import datetime as dt
import importlib.util
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(REPO, "forecasts", "underreporting", "2026-08-25_full.csv")
UG_CSV = os.path.join(REPO, "data", "processed", "uganda",
                      "numerical_data_uganda_numerical_values.csv")

FORECAST_DATE = "2026-08-25"
ANCHOR = {"DRC": "2026-08-20", "Uganda": "2026-07-28"}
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

for c in ("DRC", "Uganda"):
    check(sum(1 for r in rows if r["country"] == c) == 6, f"{c} does not have 6 rows")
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
check(tbl[("Uganda", "deaths", "reporting_rate")]["lo90"]
      < tbl[("Uganda", "cases", "reporting_rate")]["lo90"],
      "Uganda death left tail should be fatter than its case left tail (2-death granularity)")

# ------------------------- re-derive the anchors from data/processed/ (mechanically)
spec = importlib.util.spec_from_file_location(
    "deconv", os.path.join(REPO, "scripts", "underreporting_cfr_deconv_2026-08-25.py"))
deconv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(deconv)
d = deconv.load_drc(verbose=False)

ad = dt.date.fromisoformat(ANCHOR["DRC"])
ia = d["dates"].index(ad)
check(d["C_obs"].get(ad) == 5375.0, f"DRC anchor cases != 5375 ({d['C_obs'].get(ad)})")
check(d["D_obs"].get(ad) == 2557.0, f"DRC anchor deaths != 2557 ({d['D_obs'].get(ad)})")
check(d["R_obs"].get(ad) == 1167.0, f"DRC anchor recovered != 1167 ({d['R_obs'].get(ad)})")
check(abs(d["D"][ia] / d["C"][ia] - 0.4757) < 5e-4, "DRC crude CFR != 0.4757")

# monotonicity of every repaired cumulative series
for k in ("C", "D", "R"):
    s = [v for _, v in sorted(d[k + "_obs"].items())]
    check(all(s[i] <= s[i + 1] for i in range(len(s) - 1)),
          f"repaired series {k} is not monotone")

# the re-identification is FORCED, not chosen: on 2026-08-21 the scraped pair {5458, 2606}
# admits exactly one assignment, and the as-written CSV labels (cases=2606) would break
# monotonicity against the authoritative 2026-08-20 value 5375.
raw21 = {}
with open(os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")) as fh:
    for r in csv.DictReader(fh):
        if r.get("date") in ("2026-08-21", "2026-08-22", "2026-08-18", "2026-08-12"):
            raw21[r["date"]] = r
check(float(raw21["2026-08-21"]["national_cumulative_confirmed_cases"]) == 2606.0,
      "expected the as-written 08-21 cases label to read 2606")
check(2606.0 < 5375.0, "as-written 08-21 cases label is not below the 08-20 value")
check(d["C_obs"][dt.date(2026, 8, 21)] == 5458.0, "08-21 re-identified cases != 5458")
check(d["D_obs"][dt.date(2026, 8, 21)] == 2606.0, "08-21 re-identified deaths != 2606")
check(d["D_obs"][dt.date(2026, 8, 22)] == 2642.0, "08-22 re-identified deaths != 2642")
check(d["R_obs"][dt.date(2026, 8, 22)] == 1200.0, "08-22 re-identified recovered != 1200")
check(dt.date(2026, 8, 22) not in d["C_obs"], "08-22 should carry NO case value")
check(d["D_obs"][dt.date(2026, 8, 18)] == 2476.0,
      "08-18 value 2476 should be re-identified as deaths, not recovered")
check(dt.date(2026, 8, 6) not in d["C_obs"], "08-06 parse artefact should be discarded")
check(d["D_obs"][dt.date(2026, 8, 12)] == 2184.0, "08-12 deaths != 2184")

# the 08-15 cross-source reconciliation: the GitHub mirror now carries the date that was a
# SitRep n93 grid scrape last run, and agrees with it exactly (4945 / 2325 / 1040).
check(d["C_obs"][dt.date(2026, 8, 15)] == 4945.0, "08-15 cases != 4945")
check(d["D_obs"][dt.date(2026, 8, 15)] == 2325.0, "08-15 deaths != 2325")
check(d["R_obs"][dt.date(2026, 8, 15)] == 1040.0, "08-15 recovered != 1040")

# Uganda anchor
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

# implied corrected totals used in the reasoning file
C, D = d["C"][ia], d["D"][ia]
rc = tbl[("DRC", "cases", "reporting_rate")]["median"]
rd = tbl[("DRC", "deaths", "reporting_rate")]["median"]
check(abs(C / rc - 9034) < 60, f"DRC implied true cases {C / rc:.0f} off")
check(abs(D / rd - 3405) < 40, f"DRC implied true deaths {D / rd:.0f} off")

print(f"\n{ok} checks passed, {fail} failed")
print(f"DRC    anchor {ANCHOR['DRC']}  C={C:.0f} D={D:.0f}  crude CFR {D / C:.4f}")
print(f"       cases  rho={rc:.3f} -> factor {1 / rc:.2f}   "
      f"deaths rho={rd:.3f} -> factor {1 / rd:.2f}")
print(f"       implied true cases {C / rc:.0f}, true deaths {D / rd:.0f}, "
      f"implied true crude CFR {(D / rd) / (C / rc):.3f}")
uc = tbl[("Uganda", "cases", "reporting_rate")]["median"]
ud = tbl[("Uganda", "deaths", "reporting_rate")]["median"]
print(f"Uganda anchor {ANCHOR['Uganda']}  C=20 D=2")
print(f"       cases  rho={uc:.3f} -> factor {1 / uc:.2f}   "
      f"deaths rho={ud:.3f} -> factor {1 / ud:.2f}")
sys.exit(1 if fail else 0)
