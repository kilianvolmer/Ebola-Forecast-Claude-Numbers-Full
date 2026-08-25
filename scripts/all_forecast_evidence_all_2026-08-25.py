#!/usr/bin/env python3
"""
Evidence / diagnostics for the COMBINED (all-five-deliverable) forecast pass.

forecast_date = 2026-08-25.

Reads ONLY data/processed/ (plus the DRC metadata JSON for provenance of the
PDF-grid fallback days).  Produces every outbreak figure quoted in
reasoning/2026-08-25_all-forecast-full.md.

Uniquely named (`_all_2026-08-25`) so it cannot collide with the concurrent
single-target agents working in the same tree.
"""

import csv
import json
import math
import datetime as dt
from collections import OrderedDict

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
DRC_CSV = f"{ROOT}/data/processed/DRC_numerical_data_daily.csv"
DRC_META = f"{ROOT}/data/processed/DRC_numerical_data_daily_metadata.json"
UG_CASES = f"{ROOT}/data/processed/uganda/numerical_data_uganda_cases.csv"
UG_VALS = f"{ROOT}/data/processed/uganda/numerical_data_uganda_numerical_values.csv"
UG_META = f"{ROOT}/data/processed/uganda/numerical_data_uganda_metadata.json"

FORECAST_DATE = dt.date(2026, 8, 25)


def D(s):
    return dt.date.fromisoformat(s)


def num(x):
    x = (x or "").strip()
    if x == "":
        return None
    try:
        return int(x)
    except ValueError:
        return float(x)


# ----------------------------------------------------------------------------
# 1. Load raw DRC daily rows
# ----------------------------------------------------------------------------
raw = OrderedDict()
with open(DRC_CSV) as fh:
    for r in csv.DictReader(fh):
        if not r.get("date"):
            continue
        raw[D(r["date"])] = {
            "cases": num(r["national_cumulative_confirmed_cases"]),
            "deaths": num(r["national_cumulative_confirmed_deaths"]),
            "recov": num(r["national_cumulative_recovered_cases"]),
            "susp": num(r["national_cumulative_suspected_cases"]),
            "isol": num(r["national_suspected_cases_in_isolation"]),
            "invest": num(r["national_suspected_cases_under_investigation"]),
        }

meta = json.load(open(DRC_META))
fallback_dates = {D(e["date"]): e for e in meta.get("insp_gap_fallbacks", [])}
if meta.get("insp_fallback", {}).get("date"):
    fallback_dates[D(meta["insp_fallback"]["date"])] = meta["insp_fallback"]

print("=" * 78)
print("SECTION 1 — raw tail of the DRC daily series (as parsed in the repo)")
print("=" * 78)
for d in sorted(raw)[-14:]:
    v = raw[d]
    tag = "  [PDF-grid fallback, sitrep n%s]" % fallback_dates[d].get("report_number") if d in fallback_dates else ""
    print(f"  {d}  cases={v['cases']}  deaths={v['deaths']}  recov={v['recov']}  isol={v['isol']}{tag}")

# ----------------------------------------------------------------------------
# 2. Data-quality repair
#    (a) drop the 2026-08-06 parse artifact
#    (b) repair transposed PDF-grid indicator labels by forcing monotonicity
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("SECTION 2 — data-quality screen and repair")
print("=" * 78)

DROP = [dt.date(2026, 8, 6)]
for d in DROP:
    if d in raw:
        print(f"  (a) DROP {d}: {raw[d]} — cumulative confirmed cases of 5 / deaths of 53 against "
              f"3973 / 1801 two days earlier; metadata shows it is a PDF-grid extraction of sitrep "
              f"n{fallback_dates[d].get('report_number')}. Fails monotonicity.")
        del raw[d]

# Repair: for each fallback day whose grid produced <=3 indicators, re-assign the
# numbers to (cases, deaths, recov) by the unique assignment that respects
# monotonicity against the nearest CLEAN bracketing rows.
clean = {d: v for d, v in raw.items() if d not in fallback_dates}


def bracket(d, key):
    """nearest clean value before / after d for `key`"""
    before = after = None
    for dd in sorted(clean):
        if clean[dd].get(key) is None:
            continue
        if dd < d:
            before = (dd, clean[dd][key])
        elif dd > d and after is None:
            after = (dd, clean[dd][key])
    return before, after


repairs = {}
for d in sorted(fallback_dates):
    if d not in raw:
        continue
    vals = [v for v in (raw[d]["cases"], raw[d]["deaths"], raw[d]["recov"]) if v is not None]
    if not vals:
        continue
    assign = {}
    for key in ("cases", "deaths", "recov"):
        b, a = bracket(d, key)
        lo = b[1] if b else -1
        hi = a[1] if a else float("inf")
        cand = [v for v in vals if lo <= v <= hi]
        assign[key] = cand
    # unique assignment: pick keys with exactly one candidate first
    final = {"cases": None, "deaths": None, "recov": None}
    used = set()
    for _ in range(3):
        for key in ("cases", "deaths", "recov"):
            if final[key] is not None:
                continue
            cand = [v for v in assign[key] if v not in used]
            if len(cand) == 1:
                final[key] = cand[0]
                used.add(cand[0])
    changed = {k: (raw[d][k], final[k]) for k in final if raw[d][k] != final[k]}
    if changed:
        repairs[d] = changed
    raw[d]["cases"], raw[d]["deaths"], raw[d]["recov"] = final["cases"], final["deaths"], final["recov"]

print("  (b) transposed-label repairs forced by monotonicity against clean bracketing rows:")
for d in sorted(repairs):
    r = fallback_dates[d].get("report_number")
    print(f"      {d} (sitrep n{r}): " + "; ".join(
        f"{k}: as-parsed {a} -> repaired {b}" for k, (a, b) in repairs[d].items()))

print()
print("  repaired tail:")
for d in sorted(raw)[-12:]:
    v = raw[d]
    print(f"      {d}  cases={v['cases']}  deaths={v['deaths']}  recov={v['recov']}  isol={v['isol']}")

cases = {d: v["cases"] for d, v in raw.items() if v["cases"] is not None}
deaths = {d: v["deaths"] for d, v in raw.items() if v["deaths"] is not None}
recov = {d: v["recov"] for d, v in raw.items() if v["recov"] is not None}
isol = {d: v["isol"] for d, v in raw.items() if v["isol"] is not None}
invest = {d: v["invest"] for d, v in raw.items() if v["invest"] is not None}

for name, s in (("cases", cases), ("deaths", deaths), ("recov", recov)):
    prev = None
    bad = []
    for d in sorted(s):
        if prev is not None and s[d] < prev:
            bad.append(d)
        prev = s[d]
    print(f"  monotonicity check {name:7s}: {'OK' if not bad else 'VIOLATIONS ' + str(bad)}  "
          f"latest {max(s)} = {s[max(s)]}")

# ----------------------------------------------------------------------------
# 3. Shared frame
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("SECTION 3 — shared frame")
print("=" * 78)
ANCHOR = max(d for d in cases if d in deaths)          # latest date with BOTH
print(f"  forecast_date            = {FORECAST_DATE} ({FORECAST_DATE.strftime('%A')})")
print(f"  latest confirmed CASES   = {max(cases)} : {cases[max(cases)]}")
print(f"  latest confirmed DEATHS  = {max(deaths)} : {deaths[max(deaths)]}")
print(f"  anchor_date (both)       = {ANCHOR} ({ANCHOR.strftime('%A')})  "
      f"cases={cases[ANCHOR]} deaths={deaths[ANCHOR]}")

# week endings = Sundays
def sundays_after(d, n):
    out = []
    x = d
    while len(out) < n:
        if x.weekday() == 6:
            out.append(x)
        x += dt.timedelta(days=1)
    return out


HORIZ = sundays_after(FORECAST_DATE, 4)
print("  horizons (next four Sunday week-endings on/after forecast_date):")
for k, h in enumerate(HORIZ, 1):
    print(f"      +{k}  {h} ({h.strftime('%A')})  days_from_anchor = {(h - ANCHOR).days}")
CUR_WE = HORIZ[0] - dt.timedelta(days=7)
print(f"  current_week_ending      = {CUR_WE} ({CUR_WE.strftime('%A')}) — most recent reporting "
      f"week ({CUR_WE - dt.timedelta(days=6)} .. {CUR_WE}), ended before forecast_date")
print(f"  anchor sits {(CUR_WE - ANCHOR).days} day(s) before the end of that week")

# ----------------------------------------------------------------------------
# 4. Weekly (Sunday) series
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("SECTION 4 — weekly series (week ending Sunday)")
print("=" * 78)


def val_at(series, d):
    """exact value, or linear interpolation between the two nearest observed days"""
    if d in series:
        return float(series[d]), "obs"
    ks = sorted(series)
    before = [k for k in ks if k < d]
    after = [k for k in ks if k > d]
    if not before or not after:
        return None, "none"
    b, a = before[-1], after[0]
    w = (d - b).days / (a - b).days
    return series[b] + w * (series[a] - series[b]), f"interp({b},{a})"


WEEK_ENDS = []
x = dt.date(2026, 6, 21)
while x <= CUR_WE:
    WEEK_ENDS.append(x)
    x += dt.timedelta(days=7)

# the 07-22 retrospective batch: de-spike
def daily_new(series, gapmark=None):
    ks = sorted(series)
    out = {}
    for i in range(1, len(ks)):
        gap = (ks[i] - ks[i - 1]).days
        inc = series[ks[i]] - series[ks[i - 1]]
        for j in range(gap):
            d = ks[i - 1] + dt.timedelta(days=j + 1)
            out[d] = inc / gap
            if gapmark is not None and gap > 1:
                gapmark.add(d)
    return out


GAPDAYS_C, GAPDAYS_D = set(), set()
dnc = daily_new(cases, GAPDAYS_C)
dnd = daily_new(deaths, GAPDAYS_D)
print("  flat-allocated (multi-day gap) case days:", sorted(str(d) for d in GAPDAYS_C if d >= dt.date(2026, 7, 1)))
print("  daily new confirmed cases 2026-07-19..07-25 :",
      [round(dnc.get(dt.date(2026, 7, d), float('nan')), 1) for d in range(19, 26)])
print("  daily new confirmed deaths 2026-07-19..07-25:",
      [round(dnd.get(dt.date(2026, 7, d), float('nan')), 1) for d in range(19, 26)])
nb_c = [dnc[dt.date(2026, 7, d)] for d in (20, 21, 23, 24)]
nb_d = [dnd[dt.date(2026, 7, d)] for d in (20, 21, 23, 24)]
base_c, base_d = sum(nb_c) / 4, sum(nb_d) / 4
sp_c = dnc[dt.date(2026, 7, 22)] - base_c
sp_d = dnd[dt.date(2026, 7, 22)] - base_d
print(f"  2026-07-22 batch: cases {dnc[dt.date(2026,7,22)]:.0f} vs neighbour-day baseline "
      f"{base_c:.1f} -> excess {sp_c:.0f}; deaths {dnd[dt.date(2026,7,22)]:.0f} vs {base_d:.1f} "
      f"-> excess {sp_d:.0f}; implied batch CFR "
      f"{dnd[dt.date(2026,7,22)]/dnc[dt.date(2026,7,22)]:.3f}")

rows = []
for i in range(1, len(WEEK_ENDS)):
    we = WEEK_ENDS[i]
    c1, t1 = val_at(cases, WEEK_ENDS[i - 1])
    c2, t2 = val_at(cases, we)
    d1, u1 = val_at(deaths, WEEK_ENDS[i - 1])
    d2, u2 = val_at(deaths, we)
    partial_c = partial_d = None
    if c2 is None:                      # week not yet complete for cases
        last = max(k for k in cases if k <= we)
        obs = (last - WEEK_ENDS[i - 1]).days
        c2 = c1 + (cases[last] - c1) * 7.0 / obs
        partial_c = (last, obs)
        t2 = f"partial x7/{obs} to {last}"
    if d2 is None:
        last = max(k for k in deaths if k <= we)
        obs = (last - WEEK_ENDS[i - 1]).days
        d2 = d1 + (deaths[last] - d1) * 7.0 / obs
        partial_d = (last, obs)
        u2 = f"partial x7/{obs} to {last}"
    nc, nd = c2 - c1, d2 - d1
    # de-spike the w/e 2026-07-26 week
    ncd, ndd = nc, nd
    if we == dt.date(2026, 7, 26):
        ncd, ndd = nc - sp_c, nd - sp_d
    rows.append(dict(we=we, nc=nc, nd=nd, ncd=ncd, ndd=ndd, t=t2, u=u2,
                     pc=partial_c, pd=partial_d))

print()
print("  week ending | new cases (de-spiked) | wk/wk | new deaths (de-spiked) | wk/wk | d/c | note")
prev_c = prev_d = None
for r in rows:
    rc = f"{r['ncd']/prev_c:.3f}" if prev_c else "  -  "
    rd = f"{r['ndd']/prev_d:.3f}" if prev_d else "  -  "
    note = ""
    if r["we"] == dt.date(2026, 7, 26):
        note = f"raw {r['nc']:.0f}/{r['nd']:.0f}, de-spiked"
    if "partial" in r["t"] or "partial" in r["u"]:
        note = f"cases {r['t']}; deaths {r['u']}"
    elif "interp" in r["t"] or "interp" in r["u"]:
        note = f"cases {r['t']}; deaths {r['u']}"
    print(f"  {r['we']}  | {r['ncd']:8.1f}            | {rc} | {r['ndd']:8.1f}             | {rd} "
          f"| {r['ndd']/r['ncd']:.3f} | {note}")
    prev_c, prev_d = r["ncd"], r["ndd"]

# ----------------------------------------------------------------------------
# 5. Day-of-week diagnostic + truncation-aware rescaling of the partial week
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("SECTION 5 — day-of-week profile and partial-week rescaling")
print("=" * 78)
NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
# use the 28 days ending at the last COMPLETE week-ending (avoids the partial week)
last_complete_we = max(w for w in WEEK_ENDS if all(
    (w - dt.timedelta(days=j)) in cases for j in range(7)))
print(f"  last fully-observed (daily) case week ending: {last_complete_we}")
win_end = last_complete_we
# CLEAN daily series: drop the 07-22 retrospective batch and every flat-allocated
# gap day (the 08-05..08-08 sitrep outage and its 08-09 catch-up are a reporting
# artifact pair, so the whole 08-05..08-09 block is excluded from the dow profile)
BLOCK = {dt.date(2026, 7, 22)} | GAPDAYS_C | {dt.date(2026, 8, 9)}
BLOCK_D = {dt.date(2026, 7, 22)} | GAPDAYS_D | {dt.date(2026, 8, 9)}
dow = {i: [] for i in range(7)}
for j in range(42):
    d = win_end - dt.timedelta(days=j)
    if d in dnc and d not in BLOCK:
        dow[d.weekday()].append(dnc[d])
means = {i: (sum(v) / len(v) if v else float("nan")) for i, v in dow.items()}
gm = sum(means.values()) / 7
print("  mean daily new confirmed cases by weekday over the 42 d ending "
      f"{win_end}, EXCLUDING the 07-22 batch and all flat-allocated gap days "
      f"(overall {gm:.1f}/day):")
for i in range(7):
    print(f"      {NAMES[i]}  {means[i]:6.1f}  (n={len(dow[i])})   index {means[i]/gm:.3f}")

SHRINK = 0.5   # the dow indices rest on n=3..6 clean days each -> shrink 50% to 1.0
print(f"\n  dow indices are estimated from n=3..6 clean days each, so they are shrunk "
      f"{SHRINK:.0%} toward 1.0 before use:")
idx = {i: 1.0 + (1 - SHRINK) * (means[i] / gm - 1.0) for i in range(7)}
print("      " + "  ".join(f"{NAMES[i]} {idx[i]:.3f}" for i in range(7)))

partial = rows[-1]
last_c = max(k for k in cases if k <= partial["we"])
obs_days_c = [(partial["we"] - dt.timedelta(days=6) + dt.timedelta(days=j)) for j in range(7)]
obs_c = [d for d in obs_days_c if d <= last_c]
mis_c = [d for d in obs_days_c if d > last_c]
share_obs = sum(idx[d.weekday()] for d in obs_c) / sum(idx[d.weekday()] for d in obs_days_c)
raw_obs_c = cases[last_c] - val_at(cases, partial["we"] - dt.timedelta(days=7))[0]
print(f"\n  partial week {partial['we']}: cases observed {obs_c[0]}..{last_c} "
      f"({len(obs_c)}/7 days) = {raw_obs_c:.0f} new")
print(f"      missing weekdays {[NAMES[d.weekday()] for d in mis_c]}, shrunk dow index "
      f"{[round(idx[d.weekday()],3) for d in mis_c]}")
print(f"      naive x7/{len(obs_c)}            -> {raw_obs_c*7/len(obs_c):8.1f}")
print(f"      raw dow-adjusted             -> "
      f"{raw_obs_c/(sum(means[d.weekday()] for d in obs_c)/sum(means[d.weekday()] for d in obs_days_c)):8.1f}")
print(f"      shrunk-dow-adjusted /{share_obs:.4f} -> {raw_obs_c/share_obs:8.1f}   <-- ADOPTED")

last_d = max(k for k in deaths if k <= partial["we"])
obs_d = [d for d in obs_days_c if d <= last_d]
mis_d = [d for d in obs_days_c if d > last_d]
dowd = {i: [] for i in range(7)}
for j in range(42):
    d = win_end - dt.timedelta(days=j)
    if d in dnd and d not in BLOCK_D:
        dowd[d.weekday()].append(dnd[d])
meansd = {i: (sum(v) / len(v) if v else float("nan")) for i, v in dowd.items()}
gmd = sum(meansd.values()) / 7
idxd = {i: 1.0 + (1 - SHRINK) * (meansd[i] / gmd - 1.0) for i in range(7)}
share_obs_d = sum(idxd[d.weekday()] for d in obs_d) / sum(idxd[d.weekday()] for d in obs_days_c)
raw_obs_d = deaths[last_d] - val_at(deaths, partial["we"] - dt.timedelta(days=7))[0]
print(f"  partial week {partial['we']}: deaths observed .. {last_d} ({len(obs_d)}/7 days) = "
      f"{raw_obs_d:.1f} new; naive x7/{len(obs_d)} -> {raw_obs_d*7/len(obs_d):.1f}; "
      f"shrunk-dow-adjusted /{share_obs_d:.4f} -> {raw_obs_d/share_obs_d:.1f}   <-- ADOPTED")

W_C = raw_obs_c / share_obs
W_D = raw_obs_d / share_obs_d

# ----------------------------------------------------------------------------
# 6. Growth diagnostics
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("SECTION 6 — growth diagnostics")
print("=" * 78)
series_c = [(r["we"], r["ncd"]) for r in rows]
series_c[-1] = (series_c[-1][0], W_C)
series_d = [(r["we"], r["ndd"]) for r in rows]
series_d[-1] = (series_d[-1][0], W_D)
print("  adopted de-spiked weekly series (cases):",
      [(str(w), round(v, 1)) for w, v in series_c])
print("  adopted de-spiked weekly series (deaths):",
      [(str(w), round(v, 1)) for w, v in series_d])

# Wallinga-Lipsitch gamma Rt proxy, generation time mean 15.4 d SD 9.3 d
GT_MEAN, GT_SD = 15.4, 9.3
k_shape = (GT_MEAN / GT_SD) ** 2
theta = GT_SD ** 2 / GT_MEAN
print(f"\n  Wallinga-Lipsitch gamma proxy: Rt = (1 + r*theta)^k with k={k_shape:.3f}, theta={theta:.3f} d")
print("  window (weeks) | geo weekly growth cases | Rt proxy | geo weekly growth deaths")
gcs = {}
for w in (1, 2, 3, 4, 6):
    if len(series_c) <= w:
        continue
    g = (series_c[-1][1] / series_c[-1 - w][1]) ** (1.0 / w)
    gd = (series_d[-1][1] / series_d[-1 - w][1]) ** (1.0 / w)
    r = math.log(g) / 7.0
    rt = (1 + r * theta) ** k_shape
    gcs[w] = g
    print(f"       {w:2d}         |        {g:.4f}           |  {rt:.3f}   |        {gd:.4f}")

# log-linear fits on the de-spiked daily case series
def loglin(daily, end, ndays):
    xs, ys = [], []
    for j in range(ndays):
        d = end - dt.timedelta(days=j)
        v = daily.get(d)
        if v is None or v <= 0:
            continue
        xs.append(-j)
        ys.append(math.log(v))
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sxy / sxx
    a = my - b * mx
    return b, math.exp(a), n


dnc_ds = {d: v for d, v in dnc.items() if d not in BLOCK}
dnc_ds[dt.date(2026, 7, 22)] = base_c
dnd_ds = {d: v for d, v in dnd.items() if d not in BLOCK_D}
dnd_ds[dt.date(2026, 7, 22)] = base_d
print()
print("  log-linear fits on the CLEAN daily series (07-22 batch replaced by the")
print("  neighbour-day baseline; 08-05..08-09 outage+catch-up block and all other")
print("  flat-allocated gap days excluded):")
fits = {}
for nd in (14, 21, 28, 35):
    b, lv, n = loglin(dnc_ds, last_c, nd)
    fits[nd] = math.exp(7 * b)
    print(f"      last {nd} d ending {last_c}: r = {b:+.5f}/day "
          f"(x{math.exp(7*b):.4f}/wk), level {lv:.1f}/day, n={n} clean days")
for nd in (21, 28):
    b, lv, n = loglin(dnd_ds, last_d, nd)
    print(f"      DEATHS last {nd} d ending {last_d}: r = {b:+.5f}/day "
          f"(x{math.exp(7*b):.4f}/wk), level {lv:.1f}/day, n={n}")

print("\n  two-week-BLOCK growth (immune to the outage/catch-up split across "
      "w/e 08-02 and w/e 08-09):")
b1 = series_c[-4][1] + series_c[-3][1]
b2 = series_c[-2][1] + W_C
print(f"      {series_c[-4][0]}+{series_c[-3][0]} = {b1:.1f}  -> {b1/2:.1f}/wk")
print(f"      {series_c[-2][0]}+{series_c[-1][0]} = {b2:.1f}  -> {b2/2:.1f}/wk")
print(f"      per-week growth over the two blocks = ({b2/b1:.4f})^(1/2) = {(b2/b1)**0.5:.4f}/wk")
bd1 = series_d[-4][1] + series_d[-3][1]
bd2 = series_d[-2][1] + W_D
print(f"      DEATHS {bd1:.1f} -> {bd2:.1f}: ({bd2/bd1:.4f})^(1/2) = {(bd2/bd1)**0.5:.4f}/wk")

tail = [dnc[last_c - dt.timedelta(days=j)] for j in range(7)]
print(f"\n  trailing 7 daily new cases to {last_c}: {[round(t,1) for t in tail]} "
      f"mean {sum(tail)/7:.1f}/day")
tail5 = [dnc[last_c - dt.timedelta(days=j)] for j in range(5)]
print(f"  trailing 5 (the partial week) : {[round(t,1) for t in tail5]} mean {sum(tail5)/5:.1f}/day")
prevweek = [dnc[last_complete_we - dt.timedelta(days=j)] for j in range(7)]
print(f"  previous complete week daily  : {[round(t,1) for t in prevweek]} mean {sum(prevweek)/7:.1f}/day")
mon_fri_prev = [dnc[last_complete_we - dt.timedelta(days=j)] for j in (2, 3, 4, 5, 6)]
print(f"  LIKE-FOR-LIKE Mon-Fri: this week {sum(tail5)/5:.1f}/day vs previous week "
      f"{sum(mon_fri_prev)/5:.1f}/day -> ratio {(sum(tail5)/5)/(sum(mon_fri_prev)/5):.4f}")

# ---- empirical volatility of the weekly log-ratios --------------------------
lr = [math.log(series_c[i][1] / series_c[i - 1][1]) for i in range(1, len(series_c))]
for n in (5, 8):
    s = lr[-n:]
    mu = sum(s) / len(s)
    sd = math.sqrt(sum((v - mu) ** 2 for v in s) / (len(s) - 1))
    print(f"\n  last {n} weekly log-ratios (cases): {[round(v,4) for v in s]}")
    print(f"      mean {mu:+.4f} (x{math.exp(mu):.4f}/wk)  sd {sd:.4f}")
SD_LOG = math.sqrt(sum((v - sum(lr[-8:]) / 8) ** 2 for v in lr[-8:]) / 7)

# ---- adopted growth ensemble ------------------------------------------------
print("\n  ADOPTED current-regime growth estimate g_hat — ensemble in logs")
print("  (RAPIDD: a Bayesian average of simple reactive models beats any single one)")
ENS = [
    (0.22, gcs[1], "1-week ratio (newest, noisiest)"),
    (0.20, gcs[2], "2-week ratio"),
    (0.14, gcs[3], "3-week ratio"),
    (0.10, gcs[4], "4-week ratio"),
    (0.16, (b2 / b1) ** 0.5, "two-week-block ratio (outage-immune)"),
    (0.10, fits[21], "21-day clean log-linear fit"),
    (0.08, fits[28], "28-day clean log-linear fit"),
]
tot = 0.0
for w, g, lab in ENS:
    tot += w * math.log(g)
    print(f"      {w:.2f} x ln({g:.4f}) = {w*math.log(g):+.6f}   # {lab}")
G_HAT = math.exp(tot)
r_hat = math.log(G_HAT) / 7.0
print(f"      sum weights {sum(w for w,_,_ in ENS):.2f}  sum = {tot:+.6f}  ->  "
      f"g_hat = {G_HAT:.4f}/wk   Rt proxy = {(1+r_hat*theta)**k_shape:.3f}")

# ---- adopted latent weekly level L0 ----------------------------------------
print("\n  ADOPTED latent current weekly reported level L0 — ensemble")
L0ENS = [
    (0.34, W_C, "w/e 2026-08-23 dow-adjusted partial-week estimate"),
    (0.24, series_c[-2][1], "last COMPLETE week (w/e 2026-08-16), no advance"),
    (0.24, sum(dnc[last_c - dt.timedelta(days=j)] for j in range(7)), "trailing 7 observed days x1"),
    (0.18, b2 / 2, "mean of the last two-week block"),
]
L0 = sum(w * v for w, v, _ in L0ENS)
for w, v, lab in L0ENS:
    print(f"      {w:.2f} x {v:7.1f} = {w*v:7.1f}   # {lab}")
print(f"      -> L0 = {L0:.1f} per week  ({L0/7:.1f}/day)")

taild = [dnd[last_d - dt.timedelta(days=j)] for j in range(6)]
print(f"\n  trailing 6 daily new deaths to {last_d}: {[round(t,1) for t in taild]} "
      f"mean {sum(taild)/6:.1f}/day")
prevweekd = [dnd[last_complete_we - dt.timedelta(days=j)] for j in range(7)]
print(f"  previous complete week deaths : {[round(t,1) for t in prevweekd]} mean {sum(prevweekd)/7:.1f}/day")

# ----------------------------------------------------------------------------
# 7. CFR diagnostics
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("SECTION 7 — CFR / ascertainment diagnostics at the anchor")
print("=" * 78)
Ca, Da = cases[ANCHOR], deaths[ANCHOR]
print(f"  naive cumulative                 : {Da}/{Ca} = {Da/Ca:.4f}")
for lag in (5, 7, 10, 14):
    v, t = val_at(cases, ANCHOR - dt.timedelta(days=lag))
    print(f"  lag-{lag:2d} deaths(t)/cases(t-{lag:2d})   : {Da}/{v:.0f} = {Da/v:.4f}   [{t}]")
Ra, _ = val_at(recov, ANCHOR)
print(f"  resolved outcome D/(D+R)         : {Da}/({Da}+{Ra:.0f}) = {Da/(Da+Ra):.4f}")
print(f"  cases with no recorded outcome   : {Ca-Da-Ra:.0f}/{Ca} = {(Ca-Da-Ra)/Ca:.4f}")
last_inv = max(invest)
print(f"  investigations (LAST UPDATE {last_inv}, {(ANCHOR-last_inv).days} d stale): {invest[last_inv]}"
      f"  -> ratio to anchor cases {invest[last_inv]/Ca:.2f} (numerator frozen; not informative)")
last_is = max(isol)
print(f"  suspects in isolation, last obs {last_is}: {isol[last_is]}; recent stock: "
      + ", ".join(f"{d}:{isol[d]}" for d in sorted(isol)[-8:]))
print(f"  isolation stock per weekly case  : {isol[last_is]/W_C:.3f} "
      f"(vs {isol[last_is]/series_c[-2][1]:.3f} against the previous complete week)")
print("  weekly deaths / same-week cases (last 5 weeks): "
      + ", ".join(f"{d/c:.3f}" for (_, c), (_, d) in zip(series_c[-5:], series_d[-5:])))

# phi in deaths_week = phi * (0.60*cases_week + 0.40*cases_{week-1})
print("\n  phi solves deaths_wk = phi*(0.60*cases_wk + 0.40*cases_{wk-1}):")
phis = []
for i in range(1, len(series_c)):
    blend = 0.60 * series_c[i][1] + 0.40 * series_c[i - 1][1]
    phi = series_d[i][1] / blend
    phis.append((series_c[i][0], phi))
for w, p in phis[-5:]:
    print(f"      {w}: {p:.4f}")

# recovery rate
rec_days = sorted(recov)[-6:]
print("\n  recoveries: " + ", ".join(f"{d}:{recov[d]}" for d in rec_days))

# ----------------------------------------------------------------------------
# 8. Uganda
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("SECTION 8 — Uganda")
print("=" * 78)
ug = []
with open(UG_CASES) as fh:
    for r in csv.DictReader(fh):
        ug.append((D(r["date"]), int(r["new_confirmed_cases"]), int(r["cumulative_confirmed_cases"])))
ug_meta = json.load(open(UG_META))
ug_vals = list(csv.DictReader(open(UG_VALS)))
last_row = ug_vals[-1]
last_case_day = max(d for d, n, c in ug if n > 0)
last_obs = max(d for d, n, c in ug)
print(f"  dashboard as-of        : {ug_meta['dashboard_as_of_date']} "
      f"({ug_meta['dashboard_updated_relative']}) -> {(FORECAST_DATE - D(ug_meta['dashboard_as_of_date'])).days} d stale at forecast_date")
print(f"  case series ends       : {last_obs}, cumulative {ug[-1][2]}")
print(f"  last NEW confirmed case: {last_case_day}  "
      f"({(FORECAST_DATE - last_case_day).days} d before forecast_date; "
      f"{(ANCHOR - last_case_day).days} d before anchor)")
zeros = sum(1 for d, n, c in ug if d > last_case_day and n == 0)
print(f"  observed consecutive zero reporting days after the last case: {zeros}")
print("  snapshot indicators (2026-07-28): " + ", ".join(
    f"{k}={v}" for k, v in last_row.items() if k != "date"))
drc_at_last_ug = val_at(cases, last_case_day)[0]
print(f"  DRC cumulative confirmed on {last_case_day}: {drc_at_last_ug:.0f}; at anchor {Ca} "
      f"-> {Ca-drc_at_last_ug:.0f} DRC cases with ZERO Uganda importations")

wk_full = (FORECAST_DATE - last_case_day).days / 7.0
wk_obs = (last_obs - last_case_day).days / 7.0
j_full = 0.5 / (wk_full + 1)
j_obs = 0.5 / (wk_obs + 1)
print(f"  Jeffreys weekly importation hazard from 0 events:")
print(f"      full elapsed window {wk_full:.2f} wk -> 0.5/({wk_full:.2f}+1) = {j_full:.4f}/wk")
print(f"      observed-zero window {wk_obs:.2f} wk -> 0.5/({wk_obs:.2f}+1) = {j_obs:.4f}/wk")
print(f"      midpoint adopted                      = {(j_full+j_obs)/2:.4f}/wk")
E_ug = (Ca - drc_at_last_ug) / 1000.0
print(f"  per-DRC-case framing: exposure {E_ug:.3f} thousand cases, 0 events; "
      f"Jeffreys posterior-predictive 4-wk P(>=1) with dE4~3.4k: "
      f"{1-(1+3.4/E_ug)**-0.5:.3f}")

# ----------------------------------------------------------------------------
# 9. Spillover exposure bookkeeping
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("SECTION 9 — spillover exposure bookkeeping")
print("=" * 78)
KER = [0.15, 0.55, 0.85, 1.00]
pre = [(series_c[-1][0], W_C), (series_c[-2][0], series_c[-2][1]), (series_c[-3][0], series_c[-3][1])]
elapsed = Ca / 1000.0 - sum(w * k for (_, w), k in zip(pre, [0.85, 0.45, 0.15])) / 1000.0
print(f"  anchor week {pre[0][0]} = {pre[0][1]:.0f}, previous {pre[1][0]} = {pre[1][1]:.0f}, "
      f"{pre[2][0]} = {pre[2][1]:.0f}")
print(f"  elapsed exportation pressure at anchor = {Ca}/1000 - "
      f"[{pre[0][1]:.0f}x0.85 + {pre[1][1]:.0f}x0.45 + {pre[2][1]:.0f}x0.15]/1000 = {elapsed:.3f} k cases")
SUMW = 3.875
E = SUMW * elapsed
print(f"  Sum w_i = {SUMW}  ->  Poisson exposure E = {E:.3f}; Jeffreys c_ref = 0.5/E = {0.5/E:.5f}")
print(f"  retrospective posterior-predictive P(any of the 9 already imported) = "
      f"1-(1+{SUMW}x{elapsed:.3f}/{E:.3f})^-0.5 = {1-(1+SUMW*elapsed/E)**-0.5:.3f}")

# ----------------------------------------------------------------------------
# 10. Scoring the 2026-08-18 prior
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("SECTION 10 — scoring the 2026-08-18 prior")
print("=" * 78)
prior = list(csv.DictReader(open(f"{ROOT}/forecasts/all/numbers/2026-08-18_full.csv")))
for r in prior:
    if r["country"] == "DRC" and r["horizon"] in ("+1", "+2") and r["type"] == "cumulative":
        hd = D(r["horizon_date"])
        obs_series = cases if r["metric"] == "cases" else deaths
        last = max(k for k in obs_series if k <= hd)
        print(f"  {r['metric']:6s} cum @ {r['horizon']} ({r['horizon_date']}): prior median "
              f"{r['median']} [{r['lo50']}-{r['hi50']}] ({r['lo90']}-{r['hi90']}); "
              f"observed {obs_series[last]} at {last}")
for r in prior:
    if r["country"] == "DRC" and r["horizon"] == "+1" and r["type"] == "new":
        print(f"  {r['metric']:6s} new @ +1 (8-d block 2026-08-16..08-23): prior median "
              f"{r['median']} [{r['lo50']}-{r['hi50']}] ({r['lo90']}-{r['hi90']})")
obs_816_823_c = cases[last_c] - cases[dt.date(2026, 8, 15)]
obs_816_823_d = deaths[last_d] - deaths[dt.date(2026, 8, 15)]
print(f"      observed cases 2026-08-16..{last_c} ({(last_c-dt.date(2026,8,15)).days} of 8 days) = {obs_816_823_c}")
print(f"      observed deaths 2026-08-16..{last_d} ({(last_d-dt.date(2026,8,15)).days} of 8 days) = {obs_816_823_d}")
print(f"      prior estimated w/e 08-16 at 658 (x7/6 of 6 obs days); ACTUAL complete week = "
      f"{series_c[-2][1]:.0f} -> prior over-read by {658/series_c[-2][1]-1:+.1%}")

print()
print("=" * 78)
print("SUMMARY CONSTANTS FOR THE FORECAST SCRIPT")
print("=" * 78)
print(json.dumps({
    "forecast_date": str(FORECAST_DATE),
    "anchor_date": str(ANCHOR),
    "anchor_cases_DRC": Ca,
    "anchor_deaths_DRC": Da,
    "horizons": [str(h) for h in HORIZ],
    "days_from_anchor": [(h - ANCHOR).days for h in HORIZ],
    "current_week_ending": str(CUR_WE),
    "weekly_cases_despiked": [[str(w), round(v, 1)] for w, v in series_c],
    "weekly_deaths_despiked": [[str(w), round(v, 1)] for w, v in series_d],
    "partial_week_cases_dow_adj": round(W_C, 1),
    "partial_week_deaths_dow_adj": round(W_D, 1),
    "naive_cfr": round(Da / Ca, 4),
    "lag7_cfr": round(Da / val_at(cases, ANCHOR - dt.timedelta(days=7))[0], 4),
    "resolved_cfr": round(Da / (Da + Ra), 4),
    "no_outcome_share": round((Ca - Da - Ra) / Ca, 4),
    "phi_recent": [[str(w), round(p, 4)] for w, p in phis[-4:]],
    "uganda_last_case": str(last_case_day),
    "uganda_hazard_midpoint": round((j_full + j_obs) / 2, 4),
    "g_hat": round(G_HAT, 4),
    "L0": round(L0, 1),
    "sd_log_weekly_ratio_8wk": round(SD_LOG, 4),
    "spillover_c_ref": round(0.5 / E, 5),
    "spillover_elapsed_k": round(elapsed, 3),
}, indent=1))
