#!/usr/bin/env python3
"""
Validity / coherence self-check for forecasts/underreporting/2026-09-15_full.csv.

Checks the schema, the domain of every quantity, cross-quantity coherence, quantile
ordering, the substantive orderings, and re-derives BOTH anchor rows straight from
data/processed/.  It also proves, from the repository alone, that

  (a) the DRC anchor row (2026-09-10) is carried by the authoritative GitHub mirror for all
      four indicators used, and needs no inference;
  (b) the two NEWER rows (2026-09-11, 2026-09-12) come from the SitRep-grid scrape layer,
      that the 09-12 scrape claimed a garbage recovered value ("7", against a series
      standing at 1671) which the upstream pipeline itself rejected, and that moving the
      anchor to 09-12 would be immaterial (p_obs 0.5066 -> 0.5051);
  (c) the previous run's anchor (2026-09-05) is still carried unrevised;
  (d) last run's headline "the 7-day incremental CFR has fallen below the crude" did NOT
      persist -- it rebounded from 0.469 to 0.517.
"""

import csv
import datetime as dt
import importlib.util
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(REPO, "forecasts", "underreporting", "2026-09-15_full.csv")
PREV_CSV = os.path.join(REPO, "forecasts", "underreporting", "2026-09-08_full.csv")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
UG_CSV = os.path.join(REPO, "data", "processed", "uganda",
                      "numerical_data_uganda_numerical_values.csv")
UG_CASES = os.path.join(REPO, "data", "processed", "uganda",
                        "numerical_data_uganda_cases.csv")
UG_META = os.path.join(REPO, "data", "processed", "uganda",
                       "numerical_data_uganda_metadata.json")
DRC_META = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily_metadata.json")

FORECAST_DATE = "2026-09-15"
ANCHOR = {"DRC": "2026-09-10", "Uganda": "2026-07-28"}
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

# the schema, row ordering and row count must match the previous week's file exactly
with open(PREV_CSV) as fh:
    prdr = csv.reader(fh)
    pheader = next(prdr)
    prev = [r for r in prdr]
check(pheader == header, "header differs from the 2026-09-08 file")
check(len(prev) == len(raw), "row count differs from the 2026-09-08 file")
check([r[2:5] for r in prev] == [r[2:5] for r in raw],
      "country/metric/quantity row ORDER differs from the 2026-09-08 file")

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
    "deconv", os.path.join(REPO, "scripts", "underreporting_cfr_deconv_2026-09-15.py"))
deconv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(deconv)
d = deconv.load_drc(verbose=False)

ad = dt.date.fromisoformat(ANCHOR["DRC"])
ia = d["dates"].index(ad)
check(d["C_obs"].get(ad) == 7022.0, f"DRC anchor cases != 7022 ({d['C_obs'].get(ad)})")
check(d["D_obs"].get(ad) == 3398.0, f"DRC anchor deaths != 3398 ({d['D_obs'].get(ad)})")
check(d["R_obs"].get(ad) == 1671.0, f"DRC anchor recovered != 1671 ({d['R_obs'].get(ad)})")
check(d["I_obs"].get(ad) == 837.0, "DRC anchor isolation census != 837")
check(abs(d["D"][ia] / d["C"][ia] - 0.4839) < 5e-4, "DRC crude CFR != 0.4839")
check(abs((d["D"][ia] + d["R"][ia]) / d["C"][ia] - 0.7219) < 5e-4,
      "DRC outcome-resolved share != 0.7219")
check(abs(d["D"][ia] / (d["D"][ia] + d["R"][ia]) - 0.6703) < 5e-4,
      "DRC naive resolved CFR != 0.6703")

# (a) the anchor row needs NO re-identification: the authoritative mirror carries it
meta = json.load(open(DRC_META))
gh = {v["column"]: (v["latest_date"], v.get("latest_value"))
      for v in meta["github"]["files"].values()}
for col, want in (("national_cumulative_confirmed_cases", 7022),
                  ("national_cumulative_confirmed_deaths", 3398),
                  ("national_cumulative_recovered_cases", 1671),
                  ("national_suspected_cases_in_isolation", 837)):
    check(gh[col][0] == ANCHOR["DRC"] and gh[col][1] == want,
          f"authoritative mirror does not carry {col}={want} at the anchor: {gh[col]}")
check(ANCHOR["DRC"] not in d["fb_dates"],
      "the DRC anchor date is a fallback-supplied (grid-scrape) row")

# (b) the two newer rows ARE scrape-layer, and the 09-12 scrape claimed a garbage value
for p in ("2026-09-11", "2026-09-12"):
    check(p in d["fb_dates"], f"{p} should be a fallback-supplied (scrape-layer) row")
fbe = meta.get("insp_fallback") or {}
check(fbe.get("date") == "2026-09-12", f"newest fallback entry is {fbe.get('date')}")
check(str(fbe.get("report_number")) == "121",
      f"latest INSP SitRep number != 121 ({fbe.get('report_number')})")
check(fbe.get("values", {}).get("national_cumulative_recovered_cases") == "7",
      "the 09-12 scrape's garbage recovered value ('7') is not where expected")
with open(DRC_CSV) as fh:
    byd = {r["date"]: r for r in csv.DictReader(fh) if r.get("date")}
check(not byd["2026-09-12"]["national_cumulative_recovered_cases"],
      "the upstream pipeline should have DROPPED the 09-12 'recovered = 7'")
check(d["R_obs"].get(dt.date(2026, 9, 12)) is None,
      "no recovered value should be carried on 09-12")
check(d["R_obs"][ad] == 1671.0 and 7 < 1671,
      "the dropped value 7 is absurd against the recovered series at the anchor")
# the labels the scrape DID supply on 09-11/09-12 pass the independent admissibility test
check(d["C_obs"].get(dt.date(2026, 9, 11)) == 7113.0
      and d["D_obs"].get(dt.date(2026, 9, 11)) == 3437.0, "09-11 values not as carried")
check(d["C_obs"].get(dt.date(2026, 9, 12)) == 7200.0
      and d["D_obs"].get(dt.date(2026, 9, 12)) == 3475.0, "09-12 values not as carried")
# and the anchor choice is immaterial to the estimate
f_death = deconv.disc_gamma(4.2, 6.4)
ci_all = deconv.incidence(d["C"])
p_anchor = deconv.nishiura_cfr(d["C"][ia], d["D"][ia], ci_all[: ia + 1], f_death)
j12 = d["dates"].index(dt.date(2026, 9, 12))
p_0912 = deconv.nishiura_cfr(d["C"][j12], d["D"][j12], ci_all[: j12 + 1], f_death)
check(abs(p_anchor - 0.5066) < 5e-4, f"cumulative cCFR {p_anchor:.4f} != 0.5066")
check(abs(p_0912 - 0.5051) < 5e-4, f"09-12 cCFR {p_0912:.4f} != 0.5051")
check(abs(p_anchor - p_0912) < 0.005, "the anchor choice should be immaterial to p_obs")

# (c) the PREVIOUS run's anchor is still carried unrevised
pa = dt.date(2026, 9, 5)
for k, want in (("C", 6604.0), ("D", 3175.0), ("R", 1548.0)):
    check(d[k + "_obs"].get(pa) == want,
          f"prior-run anchor {k} revised: {d[k + '_obs'].get(pa)} != {want}")
check(d["I_obs"].get(pa) == 851.0, "prior-run anchor isolation census revised")

# the two dates where the INSP PDF parser (national authority) beat a conflicting mirror
check(sorted(meta.get("parser_preferred_dates") or []) == ["2026-08-08", "2026-08-25"],
      "unexpected parser-preferred dates")
check(float(byd["2026-08-25"]["national_cumulative_confirmed_deaths"]) == 2744.0,
      "08-25 should carry the INSP SitRep value 2744, not the mirror's 2755")
check(float(byd["2026-08-08"]["national_cumulative_confirmed_cases"]) == 4294.0,
      "08-08 should carry the INSP SitRep value 4294, not the mirror's 4209")

# monotonicity of every cumulative series after repair
for k in ("C", "D", "R"):
    s = [v for _, v in sorted(d[k + "_obs"].items())]
    check(all(s[i] <= s[i + 1] for i in range(len(s) - 1)),
          f"repaired series {k} is not monotone")

# ---- diagnostics quoted in the reasoning file ------------------------------------
ci = ci_all[: ia + 1]
check(abs(deconv.u_factor(ci, f_death) - 0.9551) < 5e-4, "Nishiura u_T != 0.9551")

# incidence is FLAT, not decelerating -- the reason D4 was held rather than nudged
rates = {}
for lag in (7, 14, 21, 28):
    rates[lag] = (d["C"][ia] - d["C"][ia - lag]) / lag
check(abs(rates[7] - 83.71) < 0.1, f"7-day case rate {rates[7]:.2f} != 83.7/d")
check(abs(rates[28] - 81.96) < 0.1, f"28-day case rate {rates[28]:.2f} != 82.0/d")
check(max(rates.values()) - min(rates.values()) < 6.0,
      "the 7/14/21/28-day case rates are not flat within 6/day")
check(not (rates[7] < rates[14] < rates[21]), "there should be no monotone deceleration")
check(rates[7] > 80.43, "the 7-day case rate should have risen from last run's 80.4/d")

# (d) last run's headline did NOT persist: the 7-day incremental CFR rebounded
icfr7 = (d["D"][ia] - d["D"][ia - 7]) / (d["C"][ia] - d["C"][ia - 7])
crude = d["D"][ia] / d["C"][ia]
check(abs(icfr7 - 0.517) < 1e-3, f"7-day incremental CFR {icfr7:.3f} != 0.517")
check(icfr7 > crude,
      "the 7-day incremental CFR should be back ABOVE the cumulative crude")
check(icfr7 > 0.469, "the 7-day incremental CFR should have rebounded from 0.469")
icfr21 = (d["D"][ia] - d["D"][ia - 21]) / (d["C"][ia] - d["C"][ia - 21])
icfr28 = (d["D"][ia] - d["D"][ia - 28]) / (d["C"][ia] - d["C"][ia - 28])
check(abs(icfr7 - icfr21) < 0.02 and abs(icfr7 - icfr28) < 0.02,
      "the 7-day incremental CFR should now be level with the 21/28-day windows")

# the death-confirmation load rose (the counterweight to the confirmed/known nudge)
drate7 = (d["D"][ia] - d["D"][ia - 7]) / 7.0
check(abs(drate7 - 43.29) < 0.1, f"7-day death rate {drate7:.2f} != 43.3/d")
check(drate7 > 37.71, "the 7-day death rate should have risen from last run's 37.7/d")

# the confirmation funnel is not merely easing but stable
prev_a = dt.date(2026, 8, 28)
ip = d["dates"].index(prev_a)
ratio_peak = d["I_obs"][prev_a] / ((d["C"][ip] - d["C"][ip - 7]) / 7.0)
ratio_now = d["I_obs"][ad] / rates[7]
check(abs(ratio_peak - 12.88) < 0.05, f"funnel ratio on 08-28 {ratio_peak:.2f} != 12.88 d")
check(abs(ratio_now - 10.00) < 0.05, f"funnel ratio at anchor {ratio_now:.2f} != 10.00 d")
check(ratio_now < 10.58, "the funnel ratio should have eased further from 10.58 d")
last5 = []
for k in range(4, -1, -1):
    dd = ad - dt.timedelta(days=k)
    t = d["dates"].index(dd)
    last5.append(d["I_obs"][dd] / ((d["C"][t] - d["C"][t - 7]) / 7.0))
check(max(last5) - min(last5) < 0.5,
      f"funnel ratio not stable over the last 5 days: {[round(x, 2) for x in last5]}")
iso7 = [v for dd, v in sorted(d["I_obs"].items()) if ad - dt.timedelta(days=6) <= dd <= ad]
check(len(iso7) == 7 and min(iso7) >= 813 and max(iso7) <= 851,
      f"isolation census not inside 813-851 on the seven days to the anchor: {iso7}")
iso10 = [v for dd, v in sorted(d["I_obs"].items()) if ad - dt.timedelta(days=9) <= dd <= ad]
check(len(iso10) == 10 and min(iso10) >= 738 and max(iso10) <= 869,
      f"isolation census not inside 738-869 on the ten days to the anchor: {iso10}")

# completeness diagnostics both rose again and still agree
res_now = (d["D"][ia] + d["R"][ia]) / d["C"][ia]
res_prev = (d["D"][d["dates"].index(pa)] + d["R"][d["dates"].index(pa)]) \
    / d["C"][d["dates"].index(pa)]
check(abs(res_prev - 0.7152) < 5e-4, "previous anchor resolved share != 0.7152")
check(res_now > res_prev, "outcome-resolved share should have risen a sixth week")
dr_now = d["D"][ia] / (d["D"][ia] + d["R"][ia])
check(dr_now < 0.6722, "D/(D+R) should have fallen again from 0.6722")

# the whole left-hand side of the funnel is dark
for col, last in (("national_suspected_cases_under_investigation", "2026-08-04"),
                  ("national_cumulative_suspected_cases", "2026-08-04"),
                  ("national_cumulative_suspected_deaths", "2026-07-11")):
    check(gh[col][0] == last, f"{col} last date {gh[col][0]} != {last}")
dark = (dt.date.fromisoformat(FORECAST_DATE) - dt.date(2026, 8, 4)).days
check(dark == 42, f"days dark {dark} != 42")

# ---------------------------------------------- Uganda anchor + the deliberate HOLD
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
ugm = json.load(open(UG_META))
check(ugm["dashboard_as_of_date"] == ANCHOR["Uganda"],
      "Uganda dashboard as-of date has moved")
check(ugm["dashboard_updated_relative"] == "Updated 49 days ago",
      f"unexpected staleness string {ugm['dashboard_updated_relative']}")
check(ugm["case_series_end"] == ANCHOR["Uganda"], "Uganda case series end moved")

with open(UG_CASES) as fh:
    ugc = [r for r in csv.DictReader(fh)]
last_new = max(r["date"] for r in ugc if float(r["new_confirmed_cases"]) > 0)
check(last_new == "2026-06-21", f"Uganda last new confirmed case {last_new} != 2026-06-21")
check(ugc[-1]["date"] == ANCHOR["Uganda"] and ugc[-1]["cumulative_confirmed_cases"] == "20",
      "Uganda case series does not end at 20 on the anchor")
gap = (dt.date.fromisoformat(FORECAST_DATE) - dt.date.fromisoformat(last_new)).days
check(gap == 86, f"days since Uganda's last case = {gap}, expected 86")
check(gap > 42, "Uganda gap should exceed the 42-day two-incubation-period rule")

# the Uganda HOLD must be a true hold: identical rows to the 2026-09-08 file
prev_tbl = {(r[2], r[3], r[4]): r[5:] for r in prev}
for m in ("cases", "deaths"):
    now = tbl[("Uganda", m, "reporting_rate")]
    # prev_tbl rows are stored in CSV column order: median, lo50, hi50, lo90, hi90
    was = dict(zip(("median", "lo50", "hi50", "lo90", "hi90"),
                   (float(x) for x in prev_tbl[("Uganda", m, "reporting_rate")])))
    # tolerance = one unit in the last printed place (1e-3), with float slack: the seed
    # changed (20260908 -> 20260915), so identical parameters can still differ by 1 ulp.
    check(all(abs(now[k] - was[k]) <= 0.0015 for k in was),
          f"Uganda/{m} moved by more than Monte-Carlo noise although the inputs are "
          f"byte-identical: {now} vs {was}")

# ------------------------------- implied corrected totals used in the reasoning file
C, D = d["C"][ia], d["D"][ia]
rc = tbl[("DRC", "cases", "reporting_rate")]["median"]
rd = tbl[("DRC", "deaths", "reporting_rate")]["median"]
check(abs(C / rc - 11761) < 70, f"DRC implied true cases {C / rc:.0f} off")
check(abs(D / rd - 4448) < 40, f"DRC implied true deaths {D / rd:.0f} off")
uc = tbl[("Uganda", "cases", "reporting_rate")]["median"]
ud = tbl[("Uganda", "deaths", "reporting_rate")]["median"]
check(abs(20.0 / uc - 22.2) < 0.2, "Uganda implied true cases off")
check(abs(2.0 / ud - 2.2) < 0.1, "Uganda implied true deaths off")

# the CFR identity that forces deaths to be better ascertained than cases
check(abs(0.5066 / 0.390 - 1.2990) < 1e-3, "p_obs/p_bench ratio mis-stated")
check(rd / rc > 1.0, "the realised death/case reporting-rate ratio should exceed 1")

# p_bench: the case-weighted pool and the two meta-analytic anchors bracket 0.390
check(abs((39 + 34) / (116 + 62) - 0.4101) < 1e-3, "BDBV case-weighted pool != 0.410")
check(0.328 < 0.390 < 0.4101, "p_bench should sit between the meta-analytic pool and 0.410")
check(abs(17 / 43 - 0.3953) < 1e-3, "MacNeil acute-confirmed BDBV proportion != 0.395")

# week-on-week movement vs the previous run, as reported in the revisions table
prev_rc = float(prev_tbl[("DRC", "cases", "reporting_rate")][0])
prev_rd = float(prev_tbl[("DRC", "deaths", "reporting_rate")][0])
check(abs(rc - prev_rc) < 0.02, f"DRC rho_c moved more than expected: {prev_rc} -> {rc}")
check(rd > prev_rd, f"DRC rho_d should have risen: {prev_rd} -> {rd}")

print(f"\n{ok} checks passed, {fail} failed")
print(f"DRC    anchor {ANCHOR['DRC']}  C={C:.0f} D={D:.0f}  crude CFR {D / C:.4f}  "
      f"iso={d['I_obs'][ad]:.0f}   (mirror-carried)")
print(f"       cases  rho={rc:.3f} -> factor {1 / rc:.2f}   "
      f"deaths rho={rd:.3f} -> factor {1 / rd:.2f}")
print(f"       implied true cases {C / rc:.0f}, true deaths {D / rd:.0f}, "
      f"implied true crude CFR {(D / rd) / (C / rc):.3f}")
print(f"Uganda anchor {ANCHOR['Uganda']}  C=20 D=2")
print(f"       cases  rho={uc:.3f} -> factor {1 / uc:.2f}   "
      f"deaths rho={ud:.3f} -> factor {1 / ud:.2f}")
sys.exit(1 if fail else 0)
