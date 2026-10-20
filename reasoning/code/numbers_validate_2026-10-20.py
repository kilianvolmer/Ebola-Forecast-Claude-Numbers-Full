#!/usr/bin/env python3.13
"""Independent self-check of forecasts/numbers/2026-10-20_full.csv.

Re-derives the anchor and the horizons FROM THE SERIES (not from the CSV) and tests every
condition in the specification.  Also runs an empirical reality check on the +1 band width
against the realised week-over-week moves of the series.
"""
import csv, math, datetime as dt
from pathlib import Path
import numpy as np

REPO = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
CSV  = REPO / "forecasts/numbers/2026-10-20_full.csv"
SER  = REPO / "data/processed/DRC_numerical_data_daily.csv"
FORECAST_DATE = dt.date(2026, 10, 20)
CUTOFF = dt.date(2026, 10, 20)
HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
          "lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QC = HEADER.split(",")[8:]
fails, checks = [], 0
def ck(cond, msg):
    global checks
    checks += 1
    if not cond: fails.append(msg)

# --- re-derive the frame from the series -----------------------------------------------------
obs = []
with open(SER) as f:
    for r in csv.DictReader(f):
        if r["nom"] != "DRC": continue
        d = dt.date.fromisoformat(r["date"])
        if d > CUTOFF: continue
        c, k = r["national_cumulative_confirmed_cases"].strip(), r["national_cumulative_confirmed_deaths"].strip()
        if c or k:
            obs.append((d, int(c) if c else None, int(k) if k else None))
obs.sort()
anchor_date = max(d for d, c, k in obs if c is not None or k is not None)
anchor_c = [c for d, c, k in obs if d == anchor_date][0]
anchor_d = [k for d, c, k in obs if d == anchor_date][0]
hs, d = [], FORECAST_DATE + dt.timedelta(days=1)
while len(hs) < 4:
    if d.weekday() == 6: hs.append(d); d += dt.timedelta(days=7)
    else: d += dt.timedelta(days=1)
dfa = [(h - anchor_date).days for h in hs]
print(f"re-derived: anchor {anchor_date} cases {anchor_c} deaths {anchor_d}")
print(f"re-derived: horizons {[h.isoformat() for h in hs]}  days_from_anchor {dfa}")
ck(anchor_date == dt.date(2026,10,18), "anchor_date")
ck((anchor_c, anchor_d) == (9552, 4602), "anchor values")
ck(dfa == [7,14,21,28], "days_from_anchor")

# --- header and shape ------------------------------------------------------------------------
raw = CSV.read_text().rstrip("\n").split("\n")
ck(raw[0] == HEADER, "header must match exactly")
rows = list(csv.DictReader(CSV.open()))
ck(len(rows) == 16, f"16 data rows (got {len(rows)})")
seen = set()
for r in rows:
    key = (r["metric"], r["type"], r["horizon"])
    ck(key not in seen, f"duplicate row {key}"); seen.add(key)
    ck(r["country"] == "DRC", "country == DRC")
    ck(r["forecast_date"] == "2026-10-20", "forecast_date")
    ck(r["anchor_date"] == anchor_date.isoformat(), "anchor_date in row")
    ck(r["metric"] in ("cases","deaths"), "metric domain")
    ck(r["type"] in ("new","cumulative"), "type domain")
    j = int(r["horizon"][1:]) - 1
    ck(r["horizon_date"] == hs[j].isoformat(), f"horizon_date {r['horizon']}")
    ck(int(r["days_from_anchor"]) == dfa[j], f"days_from_anchor {r['horizon']}")
    vals = [r[c] for c in QC]
    ck(all(v.lstrip("-").isdigit() for v in vals), "integers only")
    iv = [int(v) for v in vals]
    ck(all(v >= 0 for v in iv), "non-negative")
    ck(all(iv[i] <= iv[i+1] for i in range(len(iv)-1)), f"ascending {key}")
ck(len(seen) == 16, "one row per metric x type x horizon")
expected = {(m,t,f"+{j}") for m in ("cases","deaths") for t in ("new","cumulative") for j in (1,2,3,4)}
ck(seen == expected, "exact row set")

# --- window lengths --------------------------------------------------------------------------
# +1 covers days anchor+1 .. anchor+dfa[0]; +2..+4 cover exactly 7 days each
ck(dfa[0] == 7, "+1 bridging interval length (7 days this round: the anchor IS a Sunday)")
for j in (1,2,3):
    ck(dfa[j] - dfa[j-1] == 7, f"+{j+1} covers 7 days")

# --- cumulative identities ---------------------------------------------------------------------
def get(m, t, h):
    for r in rows:
        if r["metric"]==m and r["type"]==t and r["horizon"]==h: return [int(r[c]) for c in QC]
for m, anc in (("cases", anchor_c), ("deaths", anchor_d)):
    n1 = get(m,"new","+1"); c1 = get(m,"cumulative","+1")
    for i in range(19):
        ck(c1[i] == anc + n1[i], f"{m} +1 cumulative == anchor + new at {QC[i]}")
    prev = None
    for j in (1,2,3,4):
        cj = get(m,"cumulative",f"+{j}")
        for i in range(19):
            ck(cj[i] >= anc, f"{m} cumulative +{j} >= anchor at {QC[i]}")
            if prev is not None:
                ck(cj[i] >= prev[i], f"{m} cumulative non-decreasing +{j-1}->+{j} at {QC[i]}")
        prev = cj
    # medians: cumulative median should be close to anchor + sum of new medians (not equal)
    s = anc + sum(get(m,"new",f"+{j}")[9] for j in (1,2,3,4))
    cm = get(m,"cumulative","+4")[9]
    print(f"   {m}: anchor + sum(new medians) = {s};  published +4 cumulative median = {cm}"
          f"  (difference {cm-s:+d} -- quantiles are NOT added, they come from the joint paths)")

# --- EMPIRICAL REALITY CHECK on the +1 band ----------------------------------------------------
print("\nEMPIRICAL CHECK: realised week-over-week moves vs the published +1 `new` band")
day0 = obs[0][0]
have = {d: (c, k) for d, c, k in obs if c is not None and k is not None}
xs = sorted(have)
arr_d = np.array([(x-day0).days for x in xs], float)
cc = np.array([have[x][0] for x in xs], float); dd = np.array([have[x][1] for x in xs], float)
grid = np.arange(0, (anchor_date-day0).days+1)
ci = np.interp(grid, arr_d, cc); di = np.interp(grid, arr_d, dd)
def wk(end, a=None):
    a = ci if a is None else a
    i = (end-day0).days
    return float(a[i]-a[i-7])
rat = []
for j in range(9, 0, -1):
    e = anchor_date - dt.timedelta(days=7*(j-1))
    p = anchor_date - dt.timedelta(days=7*j)
    if (p-day0).days-7 < 0: continue
    rat.append((e, wk(p), wk(e), wk(e)/wk(p)))
n1 = get("cases","new","+1"); med = n1[9]
lo90r, hi90r = n1[0]/med, n1[18]/med
lo50r, hi50r = n1[4]/med, n1[14]/med
print(f"   published +1 band as a ratio to its median: 90% x{lo90r:.2f}..x{hi90r:.2f}   "
      f"50% x{lo50r:.2f}..x{hi50r:.2f}")
inside90 = inside50 = 0
for (e, prev, cur, r) in rat:
    i90 = lo90r <= r <= hi90r; i50 = lo50r <= r <= hi50r
    inside90 += i90; inside50 += i50
    print(f"   week ending {e}: {prev:5.0f} -> {cur:5.0f}  ratio x{r:.3f}"
          f"   in 90% band {'Y' if i90 else 'N'}   in 50% band {'Y' if i50 else 'N'}")
print(f"   -> {inside90}/{len(rat)} inside the 90% band, {inside50}/{len(rat)} inside the 50% band"
      f"   (nominal {0.9*len(rat):.1f} and {0.5*len(rat):.1f})")

print(f"\n{checks} checks, {len(fails)} failures")
for m in fails[:40]: print("  FAIL:", m)
