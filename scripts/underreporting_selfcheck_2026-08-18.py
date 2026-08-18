#!/usr/bin/env python3
"""Self-check for forecasts/underreporting/2026-08-18_full.csv."""
import csv
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(REPO, "forecasts", "underreporting", "2026-08-18_full.csv")
HEADER = ["forecast_date", "anchor_date", "country", "metric", "quantity",
          "median", "lo50", "hi50", "lo90", "hi90"]
COLS = ["median", "lo50", "hi50", "lo90", "hi90"]
QUANTS = ["reporting_rate", "underreporting_rate", "underreporting_factor"]
SWAPPED_DR = {"2026-08-12", "2026-08-13", "2026-08-14"}
fails = []


def chk(ok, msg):
    print(("  PASS  " if ok else "  FAIL  ") + msg)
    if not ok:
        fails.append(msg)


with open(PATH) as fh:
    rdr = csv.reader(fh)
    hdr = next(rdr)
    rows = list(rdr)

print("header / shape")
chk(hdr == HEADER, f"header matches schema exactly: {hdr}")
chk(len(rows) == 12, f"row count = {len(rows)} (2 countries x 2 metrics x 3 quantities)")
chk(all(len(r) == 10 for r in rows), "every row has 10 fields")
chk("horizon" not in hdr and "days_from_anchor" not in hdr,
    "no horizon / days_from_anchor column (present-state nowcast)")

d = {}
for r in rows:
    d[(r[2], r[3], r[4])] = dict(zip(COLS, [float(x) for x in r[5:]]))

countries = sorted({r[2] for r in rows})
for c in countries:
    chk(sum(1 for r in rows if r[2] == c) == 6, f"{c}: 6 rows")
chk(sorted({r[3] for r in rows}) == ["cases", "deaths"], "metric values in {cases,deaths}")
chk(sorted({r[4] for r in rows}) == sorted(QUANTS), "quantity values as specified")
chk(all(sum(1 for r in rows if r[4] == qn) == 4 for qn in QUANTS),
    "each quantity appears exactly 4 times (2 countries x 2 metrics)")
chk({r[0] for r in rows} == {"2026-08-18"}, "forecast_date = 2026-08-18 on every row")
chk({(r[2], r[1]) for r in rows} == {("DRC", "2026-08-15"), ("Uganda", "2026-07-28")},
    "anchor_date per country: DRC 2026-08-15, Uganda 2026-07-28")

print("\nranges")
for (c, m, qy), v in sorted(d.items()):
    if qy == "reporting_rate":
        chk(all(0 < x <= 1 for x in v.values()), f"{c}/{m} reporting_rate in (0,1]")
        chk(v["median"] < 1.0, f"{c}/{m} reporting_rate median != 1.0")
    elif qy == "underreporting_rate":
        chk(all(0 <= x < 1 for x in v.values()), f"{c}/{m} underreporting_rate in [0,1)")
    else:
        chk(all(x >= 1 for x in v.values()), f"{c}/{m} underreporting_factor >= 1")

print("\nordering lo90 <= lo50 <= median <= hi50 <= hi90")
for (c, m, qy), v in sorted(d.items()):
    o = [v["lo90"], v["lo50"], v["median"], v["hi50"], v["hi90"]]
    chk(all(o[i] <= o[i + 1] for i in range(4)), f"{c}/{m}/{qy}: {o}")

print("\ncross-quantity coherence (within rounding)")
for c in countries:
    for m in ("cases", "deaths"):
        rr = d[(c, m, "reporting_rate")]
        ur = d[(c, m, "underreporting_rate")]
        uf = d[(c, m, "underreporting_factor")]
        pairs = [("median", "median"), ("lo50", "hi50"), ("hi50", "lo50"),
                 ("lo90", "hi90"), ("hi90", "lo90")]
        chk(all(abs((1 - rr[a]) - ur[b]) <= 5e-4 for a, b in pairs),
            f"{c}/{m}: underreporting_rate = 1 - reporting_rate (tails flipped)")
        chk(all(abs((1 / rr[a]) - uf[b]) <= 5e-3 for a, b in pairs),
            f"{c}/{m}: underreporting_factor = 1 / reporting_rate (tails flipped)")

print("\nprecision")
for r in rows:
    n = 2 if r[4] == "underreporting_factor" else 3
    chk(all(len(x.split(".")[1]) == n for x in r[5:]),
        f"{r[2]}/{r[3]}/{r[4]}: all values to {n} dp")

print("\nsubstantive ordering")
for c in countries:
    chk(d[(c, "deaths", "reporting_rate")]["median"]
        > d[(c, "cases", "reporting_rate")]["median"],
        f"{c}: deaths better ascertained than cases (median)")
for m in ("cases", "deaths"):
    chk(d[("DRC", m, "reporting_rate")]["median"]
        < d[("Uganda", m, "reporting_rate")]["median"],
        f"DRC {m} worse ascertained than Uganda {m}")
chk(d[("DRC", "cases", "reporting_rate")]["hi90"]
    - d[("DRC", "cases", "reporting_rate")]["lo90"] > 0.20,
    "DRC cases 90% interval is genuinely wide (>0.20 in reporting-rate units)")
chk(d[("Uganda", "deaths", "reporting_rate")]["lo90"]
    < d[("Uganda", "cases", "reporting_rate")]["lo90"],
    "Uganda deaths have the fatter LEFT tail (2-death granularity) despite a higher median")

print("\nanchor values still trace to the repository")
run_max, drc = 0.0, None
with open(os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")) as fh:
    for r in csv.DictReader(fh):
        if not r.get("date") or not r["national_cumulative_confirmed_cases"]:
            continue
        if r["date"] > "2026-08-15":
            continue
        c = float(r["national_cumulative_confirmed_cases"])
        if c < 0.95 * run_max:          # 2026-08-06 parse artefact
            continue
        run_max = max(run_max, c)
        D = float(r["national_cumulative_confirmed_deaths"] or "nan")
        if r["date"] in SWAPPED_DR:     # deaths/recovered transposed on n90/n91/n92
            D = float(r["national_cumulative_recovered_cases"])
        drc = (r["date"], c, D)
chk(drc == ("2026-08-15", 4945.0, 2325.0), f"DRC anchor row from repo CSV: {drc}")

# the transposition repair must itself be justified: with D and R swapped back, the
# cumulative death series must be monotone across 08-11 -> 08-15, and the AS-WRITTEN
# deaths column must NOT be.
ser = {}
with open(os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")) as fh:
    for r in csv.DictReader(fh):
        if r.get("date", "") >= "2026-08-08" and r["national_cumulative_confirmed_deaths"]:
            ser[r["date"]] = (float(r["national_cumulative_confirmed_deaths"]),
                              float(r["national_cumulative_recovered_cases"] or "nan"))
dates = sorted(ser)
as_written = [ser[k][0] for k in dates]
repaired = [ser[k][1] if k in SWAPPED_DR else ser[k][0] for k in dates]
chk(not all(as_written[i] <= as_written[i + 1] for i in range(len(as_written) - 1)),
    f"as-written deaths column is NON-monotone (so it cannot be right): {as_written}")
chk(all(repaired[i] <= repaired[i + 1] for i in range(len(repaired) - 1)),
    f"deaths column after the D/R transposition repair IS monotone: {repaired}")

ugrow = None
with open(os.path.join(REPO, "data", "processed", "uganda",
                       "numerical_data_uganda_numerical_values.csv")) as fh:
    for r in csv.DictReader(fh):
        if r["date"] <= "2026-07-28":
            ugrow = r
chk((ugrow["date"], ugrow["cumulative_confirmed_cases"], ugrow["cumulative_deaths"])
    == ("2026-07-28", "20", "2"), f"Uganda anchor row from repo CSV: {ugrow['date']} "
    f"{ugrow['cumulative_confirmed_cases']}/{ugrow['cumulative_deaths']}")

print("\n" + ("ALL CHECKS PASSED" if not fails else f"{len(fails)} FAILURES"))
for f in fails:
    print("   - " + f)
raise SystemExit(1 if fails else 0)
