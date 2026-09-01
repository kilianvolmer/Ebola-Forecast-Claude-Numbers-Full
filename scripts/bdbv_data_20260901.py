"""
Shared in-repo data loader for the 2026-09-01 combined BDBV forecast set.

Implements the same data-quality screen and forced label repair as
scripts/all_forecast_evidence_all_2026-09-01.py, so that the evidence run, the
forecast run and the validator all see one identical series.

Nothing here reaches the network.  Every value traces to:
  data/processed/DRC_numerical_data_daily.csv          (+ its metadata .json)
  data/processed/uganda/*.csv                          (+ its metadata .json)
"""
from __future__ import annotations

import csv
import json
import os
from datetime import date, timedelta
from itertools import permutations

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
SLOTS = ["cases", "deaths", "recovered"]


def _d(s):
    y, m, dd = (int(x) for x in s.split("-"))
    return date(y, m, dd)


def _n(s):
    s = (s or "").strip()
    return None if s == "" else int(float(s))


def load():
    raw, extra = {}, {}
    with open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            dt = _d(r["date"])
            raw[dt] = {"cases": _n(r["national_cumulative_confirmed_cases"]),
                       "deaths": _n(r["national_cumulative_confirmed_deaths"]),
                       "recovered": _n(r["national_cumulative_recovered_cases"])}
            extra[dt] = {"isolation": _n(r["national_suspected_cases_in_isolation"]),
                         "investig": _n(r["national_suspected_cases_under_investigation"]),
                         "susp_cases": _n(r["national_cumulative_suspected_cases"])}

    meta = json.load(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily_metadata.json")))
    fallback = {_d(f["date"]) for f in meta.get("insp_gap_fallbacks", []) if f.get("needed")}

    trusted, last = {}, {s: 0 for s in SLOTS}
    for dt in sorted(raw):
        if dt in fallback:
            continue
        row = raw[dt]
        ok = all(row[s] is None or row[s] >= last[s] for s in SLOTS)
        if row["cases"] is not None and row["deaths"] is not None and row["cases"] < row["deaths"]:
            ok = False
        if ok:
            trusted[dt] = dict(row)
            for s in SLOTS:
                if row[s] is not None:
                    last[s] = row[s]

    def bracket(dt, slot):
        lo, hi, pd_, pv = 0, 10 ** 9, None, None
        for t in sorted(trusted):
            v = trusted[t][slot]
            if v is None:
                continue
            if t < dt and v >= lo:
                lo, pd_, pv = v, t, v
            elif t > dt:
                hi = min(hi, v)
                break
        return lo, hi, pd_, pv

    def rate(slot, end=date(2026, 8, 28), win=21):
        ks = [k for k in sorted(trusted)
              if trusted[k][slot] is not None and end - timedelta(days=win) <= k <= end]
        return None if len(ks) < 2 else (trusted[ks[-1]][slot] - trusted[ks[0]][slot]) / (ks[-1] - ks[0]).days

    RATE = {s: rate(s) for s in SLOTS}
    repaired, repair_log = {}, {}
    for dt in sorted(fallback):
        if dt not in raw:
            continue
        vals = [v for v in raw[dt].values() if v is not None]
        if not vals:
            continue
        bounds = {s: bracket(dt, s) for s in SLOTS}

        def ok(slot, v):
            lo, hi, pd_, pv = bounds[slot]
            if not (lo <= v <= hi):
                return False
            if pd_ is not None and RATE[slot] and (v - pv) / (dt - pd_).days > 8.0 * RATE[slot]:
                return False
            return True

        feas = []
        for k in range(min(len(vals), 3), 0, -1):
            cand = set()
            for perm in permutations(SLOTS, k):
                for combo in permutations(vals, k):
                    a = dict(zip(perm, combo))
                    if not all(ok(s, v) for s, v in a.items()):
                        continue
                    cv = a.get("cases", bounds["cases"][0])
                    dv = a.get("deaths", bounds["deaths"][0])
                    rv = a.get("recovered", bounds["recovered"][0])
                    if dv + rv > cv:
                        continue
                    cand.add(tuple(sorted(a.items())))
            if cand:
                feas = [dict(c) for c in cand]
                break
        repair_log[dt] = (vals, len(feas))
        repaired[dt] = feas[0] if len(feas) == 1 else {}

    series = {}
    for dt in sorted(set(list(trusted) + list(repaired))):
        row = {}
        if dt in trusted:
            row.update({s: v for s, v in trusted[dt].items() if v is not None})
        row.update(repaired.get(dt, {}))
        if row:
            series[dt] = row

    CASES = {k: v["cases"] for k, v in series.items() if "cases" in v}
    DEATHS = {k: v["deaths"] for k, v in series.items() if "deaths" in v}
    RECOV = {k: v["recovered"] for k, v in series.items() if "recovered" in v}

    # ---- guard rails: the anchors this round's reasoning is written against ----
    assert CASES[date(2026, 8, 28)] == 5945, CASES.get(date(2026, 8, 28))
    assert DEATHS[date(2026, 8, 28)] == 2862, DEATHS.get(date(2026, 8, 28))
    assert RECOV[date(2026, 8, 28)] == 1327
    assert CASES[date(2026, 8, 30)] == 6100          # forced repair of the garbled 08-30 grid row
    assert DEATHS[date(2026, 8, 29)] == 2911
    assert date(2026, 8, 6) not in CASES             # parse artifact, no feasible assignment
    for name, ser in (("cases", CASES), ("deaths", DEATHS), ("recovered", RECOV)):
        ks = sorted(ser)
        assert all(ser[b] >= ser[a] for a, b in zip(ks, ks[1:])), name

    ug_cases = [(_d(r["date"]), int(r["new_confirmed_cases"]), int(r["cumulative_confirmed_cases"]))
                for r in csv.DictReader(open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_cases.csv"), newline=""))]
    ug_vals = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_numerical_values.csv"), newline="")))
    ug_meta = json.load(open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_metadata.json")))

    return dict(CASES=CASES, DEATHS=DEATHS, RECOV=RECOV, extra=extra, meta=meta,
                fallback=fallback, repair_log=repair_log,
                ug_cases=ug_cases, ug_vals=ug_vals, ug_meta=ug_meta)


def interp(ser, dt):
    if dt in ser:
        return float(ser[dt])
    lo = max([k for k in ser if k < dt], default=None)
    hi = min([k for k in ser if k > dt], default=None)
    if lo is None or hi is None:
        return None
    return ser[lo] + (dt - lo).days / (hi - lo).days * (ser[hi] - ser[lo])
