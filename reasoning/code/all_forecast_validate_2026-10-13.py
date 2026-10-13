#!/usr/bin/env python3
"""Validator for the 2026-10-13 complete forecast set.  Stdlib only."""
import csv, json, math, os
from datetime import date as D, timedelta as TD

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = os.path.dirname(os.path.abspath(__file__))
FC = json.load(open(os.path.join(CODE, "_forecast_2026-10-13.json")))
EV = json.load(open(os.path.join(CODE, "_evidence_2026-10-13.json")))
TAG = "2026-10-13_full.csv"

FD, AD = "2026-10-13", "2026-10-10"
ANCH = {"cases": 8978, "deaths": 4336}
HOR = ["2026-10-18", "2026-10-25", "2026-11-01", "2026-11-08"]
DFA = [8, 15, 22, 29]
CWE = "2026-10-11"
NB = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
      "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]
Q = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
     "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
QP = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]

NPASS, FAIL = 0, []


def ck(cond, msg):
    global NPASS
    if cond:
        NPASS += 1
    else:
        FAIL.append(msg)


def load(sub):
    p = os.path.join(ROOT, "forecasts", "all", sub, TAG)
    with open(p) as f:
        hdr = f.readline().rstrip("\n")
    return hdr, list(csv.DictReader(open(p))), p


# ----------------------------------------------------------------- headers
H = {
 "numbers": "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date," + ",".join(Q),
 "turning_points": "forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability",
 "spread": "forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability",
 "underreporting": "forecast_date,anchor_date,country,metric,quantity," + ",".join(Q),
 "future_underreporting": "forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending," + ",".join(Q),
}
R = {}
for sub, h in H.items():
    hdr, rows, p = load(sub)
    ck(hdr == h, f"{sub}: header mismatch\n got {hdr}\n exp {h}")
    R[sub] = rows
ck(len(R["numbers"]) == 16, "numbers rows != 16")
ck(len(R["turning_points"]) == 40, "tp rows != 40")
ck(len(R["spread"]) == 80, "spread rows != 80")
ck(len(R["underreporting"]) == 6, "ur rows != 6")
ck(len(R["future_underreporting"]) == 18, "lr rows != 18")

# ------------------------------------------------- shared frame identical
for sub, rows in R.items():
    for r in rows:
        ck(r["forecast_date"] == FD, f"{sub}: forecast_date")
        ck(r["anchor_date"] == AD, f"{sub}: anchor_date")
        if "days_from_anchor" in r:
            k = int(r["horizon"].replace("+", "")) - 1
            ck(int(r["days_from_anchor"]) == DFA[k], f"{sub}: days_from_anchor {r}")
            ck(r["horizon_date"] == HOR[k], f"{sub}: horizon_date {r}")
        if "current_week_ending" in r:
            ck(r["current_week_ending"] == CWE, "lr: current_week_ending")
            h = r["horizon"]
            kk = 0 if h == "0" else int(h.replace("+", ""))
            exp = (D.fromisoformat(CWE) + TD(days=7 * kk)).isoformat()
            ck(r["horizon_week_ending"] == exp, f"lr: horizon_week_ending {r}")
            if kk > 0:
                ck(r["horizon_week_ending"] == HOR[kk - 1],
                   "lr: horizon_week_ending != horizon_date at same +k")
for r in R["numbers"] + R["turning_points"] + R["underreporting"] + R["future_underreporting"]:
    ck(r["country"] == "DRC", "country != DRC")
for r in R["spread"]:
    ck(r["source_countries"] == "DRC", "source_countries != DRC")

# ----------------------------------------------------- interval ordering
def asc(r, cast=float, dec=None):
    v = [cast(r[c]) for c in Q]
    for i in range(1, len(v)):
        ck(v[i] >= v[i - 1], f"not ascending at {Q[i]}: {r}")
    if dec is not None:
        for c in Q:
            s = r[c]
            ck("." in s and len(s.split(".")[1]) == dec, f"decimals {c}={s} in {r}")
    return v


num = {}
for r in R["numbers"]:
    v = asc(r, int)
    for c in Q:
        ck(int(r[c]) >= 0, "negative count")
        ck(str(int(r[c])) == r[c], "not an integer literal")
    num[(r["metric"], r["type"], r["horizon"])] = v

# numbers identities
for m in ("cases", "deaths"):
    for i, c in enumerate(Q):
        ck(num[(m, "cumulative", "+1")][i] == ANCH[m] + num[(m, "new", "+1")][i],
           f"+1 cumulative != anchor + new at {c} ({m})")
    for k in range(4):
        for i in range(19):
            ck(num[(m, "cumulative", f"+{k+1}")][i] >= ANCH[m], "cumulative < anchor")
            if k:
                ck(num[(m, "cumulative", f"+{k+1}")][i] >= num[(m, "cumulative", f"+{k}")][i],
                   "cumulative not non-decreasing across horizons")
    s = ANCH[m] + sum(num[(m, "new", f"+{k+1}")][9] for k in range(4))
    ck(num[(m, "cumulative", "+4")][9] >= s * 0.99,
       "median cumulative far below anchor + sum of median new")
    ck(num[(m, "cumulative", "+4")][9] <= s * 1.03,
       "median cumulative far above anchor + sum of median new")

# ------------------------------------------------------- turning points
tp = {}
for r in R["turning_points"]:
    p = r["probability"]
    ck(len(p.split(".")[1]) == 2, f"tp not 2dp: {p}")
    v = float(p)
    ck(0.0 <= v <= 1.0, "tp prob out of range")
    tp[(r["metric"], r["event"], r["horizon"])] = v
EVTS = ["continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"]
for m in ("cases", "deaths"):
    for k in range(1, 5):
        h = f"+{k}"
        for e in EVTS:
            ck((m, e, h) in tp, f"missing tp row {m} {e} {h}")
        ck(abs(tp[(m, "continued_trend", h)] + tp[(m, "any_substantial_change", h)] - 1.0) < 1e-9,
           f"cont + any != 1 ({m}{h})")
        ck(abs(tp[(m, "any_substantial_change", h)]
               - (tp[(m, "plateau", h)] + tp[(m, "peak_decline", h)]
                  + tp[(m, "reacceleration", h)])) < 1e-9, f"any != sum of 3 ({m}{h})")

# turning points must be re-derivable from the published Numbers quantiles
for m in ("cases", "deaths"):
    for k in range(4):
        h = f"+{k+1}"
        s = FC["turning_points"][f"{m}|{h}"]
        qs = num[(m, "new", h)]

        def F(x):                       # empirical CDF from the published quantiles
            if x <= qs[0]:
                return 0.05 * x / max(qs[0], 1)
            if x >= qs[-1]:
                return 0.95 + 0.05 * min(1.0, (x - qs[-1]) / max(qs[-1], 1))
            for i in range(1, 19):
                if x <= qs[i]:
                    lo, hi = qs[i - 1], qs[i]
                    f = 0.0 if hi == lo else (x - lo) / (hi - lo)
                    return (QP[i - 1] + f * (QP[i] - QP[i - 1])) / 100.0
            return 1.0

        p_re = 1.0 - F(s["new_threshold_reaccel"])
        p_pk = F(s["new_threshold_peak"])
        p_pl = max(0.0, F(s["new_threshold_reaccel"]) - F(s["new_threshold_plateau"]))
        ck(abs(p_re - tp[(m, "reacceleration", h)]) < 0.045,
           f"reaccel not reproducible from Numbers CSV {m}{h}: {p_re:.3f} vs {tp[(m,'reacceleration',h)]}")
        ck(abs(p_pk - tp[(m, "peak_decline", h)]) < 0.045,
           f"peak not reproducible {m}{h}: {p_pk:.3f} vs {tp[(m,'peak_decline',h)]}")
        ck(abs(p_pl - tp[(m, "plateau", h)]) < 0.045,
           f"plateau not reproducible {m}{h}: {p_pl:.3f} vs {tp[(m,'plateau',h)]}")

# ------------------------------------------------------------- spillover
sp = {}
for r in R["spread"]:
    p = r["probability"]
    ck(len(p.split(".")[1]) == 3, f"spread not 3dp: {p}")
    sp[(r["neighbour_country"], r["event"], r["horizon"])] = float(p)
ck(sorted({r["neighbour_country"] for r in R["spread"]}) == sorted(NB + ["ANY_NEIGHBOUR"]),
   "neighbour set mismatch")
for nb in NB + ["ANY_NEIGHBOUR"]:
    for e in ("imported_case", "local_transmission"):
        prev = -1.0
        for k in range(1, 5):
            v = sp[(nb, e, f"+{k}")]
            ck(0.0 <= v <= 1.0, "spread prob out of range")
            ck(v >= prev, f"{nb} {e} not non-decreasing")
            prev = v
    for k in range(1, 5):
        ck(sp[(nb, "local_transmission", f"+{k}")] <= sp[(nb, "imported_case", f"+{k}")],
           f"{nb} local > imported at +{k}")
for e in ("imported_case", "local_transmission"):
    for k in range(1, 5):
        vs = [sp[(nb, e, f"+{k}")] for nb in NB]
        a = sp[("ANY_NEIGHBOUR", e, f"+{k}")]
        ck(a >= max(vs) - 1e-9, f"ANY < max_i p_i ({e} +{k})")
        ck(a <= min(1.0, round(sum(vs), 3)) + 1e-9, f"ANY > sum_i p_i ({e} +{k})")

# --------------------------------------------------------- underreporting
ur = {}
for r in R["underreporting"]:
    dec = 2 if r["quantity"] == "underreporting_factor" else 3
    ur[(r["metric"], r["quantity"])] = asc(r, float, dec)
for m in ("cases", "deaths"):
    rr = ur[(m, "reporting_rate")]
    uu = ur[(m, "underreporting_rate")]
    ff = ur[(m, "underreporting_factor")]
    for i in range(19):
        ck(0.0 < rr[i] <= 1.0, "reporting_rate out of (0,1]")
        ck(abs(uu[i] - round(1.0 - rr[18 - i], 3)) <= 0.0011,
           f"underreporting_rate != 1 - reporting_rate (mirrored) {m} i={i}")
        ck(abs(ff[i] - round(1.0 / rr[18 - i], 2)) <= 0.011,
           f"underreporting_factor != 1/reporting_rate (mirrored) {m} i={i}")

# --------------------------------------------------------- late reporting
lr = {}
for r in R["future_underreporting"]:
    v = asc(r, float, 3)
    for x in v:
        ck(0.0 <= x <= 1.0, "fraction out of [0,1]")
    lr[(r["metric"], r["quantity"], r["horizon"])] = v
for m in ("cases", "deaths"):
    ck((m, "unreported_this_week", "0") in lr, "missing unreported_this_week")
    u = lr[(m, "unreported_this_week", "0")]
    prev = u
    for k in range(1, 5):
        s = lr[(m, "still_unreported_fraction", f"+{k}")]
        ck((m, "late_report_fraction", f"+{k}") in lr, "missing late_report_fraction")
        for i in range(19):
            ck(s[i] <= prev[i] + 1e-9, f"still not non-increasing {m} +{k} i={i}")
            ck(s[i] <= u[i] + 1e-9, f"still > unreported {m} +{k} i={i}")
        prev = s
    # identity on the medians (approximate, as specified)
    med_id = sum(lr[(m, "late_report_fraction", f"+{k}")][9] for k in range(1, 5)) \
        + lr[(m, "still_unreported_fraction", "+4")][9]
    ck(abs(med_id - u[9]) < 0.03, f"median identity off by {med_id - u[9]:.4f} ({m})")
    ck(FC["late_reporting"][m]["scenario_identity_max_abs_error"] < 1e-9,
       "scenario identity not exact")

# ---------------------------------------------- cross-deliverable coherence
for m, rk in (("cases", "reporting_rate"), ("deaths", "reporting_rate")):
    r50 = ur[(m, rk)][9]
    ceil_ = r50
    prev = -1
    for k in range(1, 5):
        share = r50 * (1 - lr[(m, "still_unreported_fraction", f"+{k}")][9])
        ck(share <= ceil_ + 1e-9, "cohort reported share exceeds reporting_rate")
        ck(share >= prev, "cohort reported share not rising in k")
        prev = share

# spillover exposure must track the Numbers cumulative
for k in range(4):
    expo = FC["spillover"]["median_cum_exposure"][k]
    numc = num[("cases", "cumulative", f"+{k+1}")][9] - ANCH["cases"]
    ck(abs(expo - numc) / numc < 0.06,
       f"spillover exposure {expo:.0f} vs Numbers {numc} at +{k+1}")

# anchor traces to the repo file
rows = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))))
last = [r for r in rows if r["national_cumulative_confirmed_cases"]][-1]
ck(last["date"] == AD, "anchor_date is not the last reported date in the repo series")
ck(int(last["national_cumulative_confirmed_cases"]) == ANCH["cases"], "anchor cases mismatch")
ck(int(last["national_cumulative_confirmed_deaths"]) == ANCH["deaths"], "anchor deaths mismatch")
ck(EV["anchor_date"] == AD and EV["anchor_cases"] == ANCH["cases"], "evidence anchor mismatch")

print(f"{NPASS + len(FAIL)} assertions, {NPASS} passed, {len(FAIL)} failed")
for f in FAIL[:40]:
    print("  FAIL:", f)
