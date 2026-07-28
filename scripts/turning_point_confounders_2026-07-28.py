#!/usr/bin/env python3
"""Confounder / leading-indicator diagnostics for the 2026-07-28 turning-point
forecast.  Source: data/processed/DRC_numerical_data_daily.csv only."""
import csv, math, datetime as dt
from pathlib import Path
import numpy as np

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
D = lambda s: dt.date.fromisoformat(s)
rows = list(csv.DictReader(open(ROOT / "data/processed/DRC_numerical_data_daily.csv")))
dates = [D(r["date"]) for r in rows]
gv = lambda r, k: (float(r[k]) if r[k] else None)
cc = [int(r["national_cumulative_confirmed_cases"]) for r in rows]
cd = [int(r["national_cumulative_confirmed_deaths"]) for r in rows]
rec = [gv(r, "national_cumulative_recovered_cases") for r in rows]
susp = [gv(r, "national_cumulative_suspected_cases") for r in rows]
iso = [gv(r, "national_suspected_cases_in_isolation") for r in rows]
inv = [gv(r, "national_suspected_cases_under_investigation") for r in rows]

print("A) Is 'national_cumulative_suspected_cases' actually cumulative?")
s = [(d, v) for d, v in zip(dates, susp) if v is not None]
dec = sum(1 for i in range(1, len(s)) if s[i][1] < s[i - 1][1])
print(f"   {dec}/{len(s)-1} consecutive pairs DECREASE -> NOT cumulative; treat as a "
      f"daily/point-in-time suspected-case count (INSP grid label is misleading).")
print("   July values (daily new/current suspected):")
jul = [(d, v) for d, v in s if d >= D("2026-07-01")]
print("   " + ", ".join(f"{d.day:02d}:{v:.0f}" for d, v in jul))
vals = np.array([v for _, v in jul]); t = np.arange(len(vals), dtype=float)
sl = np.polyfit(t, np.log(vals), 1)[0]
print(f"   mean {vals.mean():.0f}/day, sd {vals.std():.0f}; log-linear slope over July "
      f"= {sl:+.4f}/d  (weekly x{math.exp(7*sl):.2f})  -> FLAT, no acceleration in suspect inflow")
jun = [(d, v) for d, v in s if D("2026-06-01") <= d <= D("2026-06-30")]
jv = np.array([v for _, v in jun])
print(f"   June mean {jv.mean():.0f}/day vs July mean {vals.mean():.0f}/day "
      f"(ratio {vals.mean()/jv.mean():.2f})")

print("\nB) Suspected cases IN ISOLATION (occupancy / point prevalence)")
iso_j = [(d, v) for d, v in zip(dates, iso) if v is not None and d >= D("2026-06-20")]
print("   " + ", ".join(f"{d.strftime('%m-%d')}:{v:.0f}" for d, v in iso_j))
sub = [(d, v) for d, v in iso_j if d >= D("2026-07-06")]
av = np.array([v for _, v in sub]); tt = np.arange(len(av), dtype=float)
sl2 = np.polyfit(tt, np.log(av), 1)[0]
print(f"   since 2026-07-06: mean {av.mean():.0f}, range {av.min():.0f}-{av.max():.0f}, "
      f"log slope {sl2:+.4f}/d (weekly x{math.exp(7*sl2):.2f}) -> FLAT occupancy while "
      f"confirmed incidence rose")

print("\nC) Suspected cases UNDER INVESTIGATION (pending backlog)")
iv = [(d, v) for d, v in zip(dates, inv) if v is not None]
print("   " + ", ".join(f"{d.strftime('%m-%d')}:{v:.0f}" for d, v in iv))
a0, a1 = iv[0], iv[-1]
g = (a1[1] / a0[1]) ** (1 / (a1[0] - a0[0]).days) - 1
print(f"   {a0[0]} {a0[1]:.0f} -> {a1[0]} {a1[1]:.0f}: +{a1[1]/a0[1]-1:.0%} in "
      f"{(a1[0]-a0[0]).days} d = {g:+.1%}/day -> pending pipeline EXPANDING")

print("\nD) Confirmation yield proxy = daily new confirmed / same-day suspected count")
for i in range(1, len(rows)):
    if dates[i] < D("2026-07-01") or susp[i] is None:
        continue
    span = (dates[i] - dates[i - 1]).days
    print(f"   {dates[i]}  newConf/day {(cc[i]-cc[i-1])/span:6.1f}  susp {susp[i]:5.0f}"
          f"  yield {((cc[i]-cc[i-1])/span)/susp[i]:5.2f}")

print("\nE) Recoveries vs deaths (outcome ascertainment)")
r0 = [(d, v) for d, v in zip(dates, rec) if v is not None]
print(f"   recovered {r0[0][0]}={r0[0][1]:.0f} -> {r0[-1][0]}={r0[-1][1]:.0f}; "
      f"last 15 d {r0[-1][1]-[v for d,v in r0 if d==D('2026-07-10')][0]:.0f} "
      f"(~{(r0[-1][1]-[v for d,v in r0 if d==D('2026-07-10')][0])/15:.1f}/d) "
      f"vs deaths {(cd[-1]-[cd[i] for i,d in enumerate(dates) if d==D('2026-07-10')][0])/15:.1f}/d")
print(f"   outcomes accounted for at anchor: {cd[-1]}+{r0[-1][1]:.0f} = "
      f"{cd[-1]+r0[-1][1]:.0f} of {cc[-1]} confirmed ({(cd[-1]+r0[-1][1])/cc[-1]:.0%})")
print(f"   naive CFR among confirmed {cd[-1]/cc[-1]:.1%}; "
      f"CFR among resolved {cd[-1]/(cd[-1]+r0[-1][1]):.1%}")

print("\nF) Weekly (Sunday) series, RAW vs DE-SPIKED (07-22 excess removed)")
EXC_C, EXC_D = 293.0, 198.0  # excess over neighbouring-day mean, from main script


def weekly(cum, exc):
    out, prev = [], None
    d0 = dates[0]
    n = (dates[-1] - d0).days + 1
    inc = [0.0] * n
    for i in range(1, len(dates)):
        span = (dates[i] - dates[i - 1]).days
        delta = cum[i] - cum[i - 1] - (exc if dates[i] == D("2026-07-22") else 0)
        for k in range(span):
            inc[(dates[i - 1] - d0).days + 1 + k] = delta / span
    grid = [d0 + dt.timedelta(days=i) for i in range(n)]
    run = cum[0]
    cumv = {}
    for i, d in enumerate(grid):
        run = cum[0] + sum(inc[1:i + 1]); cumv[d] = run
    for d in grid:
        if d.weekday() == 6:
            out.append((d, cumv[d] - prev if prev is not None else None)); prev = cumv[d]
    out.append(("partial->" + str(grid[-1]),
                (cumv[grid[-1]] - prev) / (grid[-1] - [g for g in grid if g.weekday() == 6][-1]).days * 7))
    return out


for lbl, cum, exc in (("cases", cc, EXC_C), ("deaths", cd, EXC_D)):
    raw = weekly(cum, 0.0); des = weekly(cum, exc)
    print(f"   {lbl}: week-ending -> new (raw | de-spiked), ratio de-spiked")
    prev = None
    for (d, a), (_, b) in zip(raw, des):
        if a is None: continue
        rr = f"{b/prev:5.2f}" if prev else "   - "
        print(f"     {str(d):<22} {a:7.1f} | {b:7.1f}   ratio {rr}")
        prev = b

print("\nG) De-spiked growth summary")
for lbl, cum, exc in (("cases", cc, EXC_C), ("deaths", cd, EXC_D)):
    w = [b for (d, b) in weekly(cum, exc) if b is not None]
    last4 = w[-4:]; jun4 = w[-8:-4]
    def gm(x):
        p = 1.0
        for i in range(1, len(x)): p *= x[i] / x[i - 1]
        return p ** (1 / (len(x) - 1))
    for nm, seg in (("June plateau (wks -8..-5)", jun4), ("current (last 4 wks)", last4)):
        g = gm(seg); r = math.log(g) / 7
        R = (1 + r / (15.3 / 9.3 ** 2)) ** ((15.3 / 9.3) ** 2) if 1 + r / (15.3 / 9.3 ** 2) > 0 else float("nan")
        print(f"   {lbl:<7}{nm:<28} weekly x{g:.3f}  r {r:+.4f}/d  "
              f"Td {math.log(2)/r if r>0 else float('nan'):5.1f} d  R_WL {R:.2f}   "
              f"[{', '.join(f'{v:.0f}' for v in seg)}]")
