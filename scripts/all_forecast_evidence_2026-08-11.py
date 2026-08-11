#!/usr/bin/env python3
"""Evidence / diagnostics for the 2026-08-11 combined Bundibugyo EVD forecast set.

Reads ONLY data/processed/ (in-repo).  Prints every outbreak figure quoted in
reasoning/2026-08-11_all-forecast-full.md so each is reproducible.

Usage: python3 scripts/all_forecast_evidence_2026-08-11.py
"""
from __future__ import annotations

import csv
import math
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRC = ROOT / "data" / "processed" / "DRC_numerical_data_daily.csv"
UGA_CASES = ROOT / "data" / "processed" / "uganda" / "numerical_data_uganda_cases.csv"
UGA_VALS = ROOT / "data" / "processed" / "uganda" / "numerical_data_uganda_numerical_values.csv"

FORECAST_DATE = date(2026, 8, 11)


def d(s: str) -> date:
    y, m, dd = s.split("-")
    return date(int(y), int(m), int(dd))


def load_drc():
    rows = []
    with DRC.open() as fh:
        for r in csv.DictReader(fh):
            if not r.get("date"):
                continue
            rows.append(r)
    return rows


def num(x):
    if x is None or x == "":
        return None
    return float(x)


def main() -> None:
    rows = load_drc()
    print("=" * 78)
    print("DRC raw rows (last 20)")
    print("=" * 78)
    for r in rows[-20:]:
        print(
            f"  {r['date']}  cases={r['national_cumulative_confirmed_cases'] or '-':>6}"
            f"  deaths={r['national_cumulative_confirmed_deaths'] or '-':>6}"
            f"  recov={r['national_cumulative_recovered_cases'] or '-':>5}"
            f"  isol={r['national_suspected_cases_in_isolation'] or '-':>5}"
            f"  invest={r['national_suspected_cases_under_investigation'] or '-':>6}"
        )

    # ---- artifact screen: rows whose cumulative counts go BACKWARDS -------------
    print()
    print("=" * 78)
    print("ARTIFACT SCREEN: non-monotone cumulative rows (dropped from all analysis)")
    print("=" * 78)
    series = []  # (date, cases, deaths, recov, isol, invest)
    bad = []
    last_c = last_d = -1
    for r in rows:
        c = num(r["national_cumulative_confirmed_cases"])
        de = num(r["national_cumulative_confirmed_deaths"])
        if c is None and de is None:
            continue
        if (c is not None and c < last_c) or (de is not None and de < last_d):
            bad.append((r["date"], c, de))
            continue
        if c is not None:
            last_c = c
        if de is not None:
            last_d = de
        series.append(
            (
                d(r["date"]),
                c,
                de,
                num(r["national_cumulative_recovered_cases"]),
                num(r["national_suspected_cases_in_isolation"]),
                num(r["national_suspected_cases_under_investigation"]),
            )
        )
    for b in bad:
        print(f"  DROPPED {b[0]}: cases={b[1]}, deaths={b[2]}  <-- cumulative goes backwards")
    if not bad:
        print("  (none)")

    dates = [s[0] for s in series]
    cases = {s[0]: s[1] for s in series if s[1] is not None}
    deaths = {s[0]: s[2] for s in series if s[2] is not None}
    recov = {s[0]: s[3] for s in series if s[3] is not None}
    isol = {s[0]: s[4] for s in series if s[4] is not None}
    invest = {s[0]: s[5] for s in series if s[5] is not None}

    anchor_date = max(cases)
    print()
    print(f"  latest reliable DRC row: {anchor_date}  cases={cases[anchor_date]:.0f} "
          f"deaths={deaths[anchor_date]:.0f} recov={recov[anchor_date]:.0f} isol={isol[anchor_date]:.0f}")

    # ---- daily increments -------------------------------------------------------
    print()
    print("=" * 78)
    print("DRC obs-to-obs increments (per-day rate over the gap)")
    print("=" * 78)
    cd = sorted(cases)
    for i in range(1, len(cd)):
        if cd[i] < date(2026, 7, 5):
            continue
        gap = (cd[i] - cd[i - 1]).days
        dc = cases[cd[i]] - cases[cd[i - 1]]
        dd_ = deaths[cd[i]] - deaths[cd[i - 1]]
        print(f"  {cd[i-1]} -> {cd[i]}  ({gap}d)  cases +{dc:6.0f} ({dc/gap:6.1f}/d)   "
              f"deaths +{dd_:5.0f} ({dd_/gap:5.1f}/d)")

    # ---- de-spiked daily series (linear interpolation across gaps) --------------
    def daily_interp(cum: dict) -> dict:
        ks = sorted(cum)
        out = {}
        for i in range(1, len(ks)):
            gap = (ks[i] - ks[i - 1]).days
            inc = (cum[ks[i]] - cum[ks[i - 1]]) / gap
            for j in range(gap):
                out[ks[i - 1] + timedelta(days=j + 1)] = inc
        return out

    dcase = daily_interp(cases)
    ddeath = daily_interp(deaths)

    # 2026-07-22 batch: de-spike using neighbouring-day baseline
    SPIKE = date(2026, 7, 22)
    nb_c = (dcase[SPIKE - timedelta(days=1)] + dcase[SPIKE + timedelta(days=1)]) / 2
    nb_d = (ddeath[SPIKE - timedelta(days=1)] + ddeath[SPIKE + timedelta(days=1)]) / 2
    print()
    print("=" * 78)
    print("2026-07-22 retrospective batch")
    print("=" * 78)
    print(f"  raw 07-22: cases {dcase[SPIKE]:.0f}, deaths {ddeath[SPIKE]:.0f} "
          f"(batch CFR {ddeath[SPIKE]/dcase[SPIKE]:.3f})")
    print(f"  neighbour-day baseline: cases {nb_c:.1f}, deaths {nb_d:.1f}")
    print(f"  excess: +{dcase[SPIKE]-nb_c:.0f} cases, +{ddeath[SPIKE]-nb_d:.0f} deaths")
    ds_case = dict(dcase)
    ds_death = dict(ddeath)
    ds_case[SPIKE] = nb_c
    ds_death[SPIKE] = nb_d

    # ---- weekly (Sunday week-ending) --------------------------------------------
    def week_end(x: date) -> date:
        # Sunday = weekday 6
        return x + timedelta(days=(6 - x.weekday()) % 7)

    print()
    print("=" * 78)
    print("Week-ending check (Sunday, weekday==6)")
    print("=" * 78)
    for s in ["2026-08-02", "2026-08-09", "2026-08-16", "2026-08-23", "2026-08-30", "2026-09-06"]:
        print(f"  {s}: {d(s).strftime('%A')}")

    weeks: dict[date, list] = {}
    for k, v in ds_case.items():
        w = week_end(k)
        weeks.setdefault(w, [0.0, 0.0, 0])
        weeks[w][0] += v
        weeks[w][1] += ds_death.get(k, 0.0)
        weeks[w][2] += 1
    raw_weeks: dict[date, list] = {}
    for k, v in dcase.items():
        w = week_end(k)
        raw_weeks.setdefault(w, [0.0, 0.0])
        raw_weeks[w][0] += v
        raw_weeks[w][1] += ddeath.get(k, 0.0)

    print()
    print("=" * 78)
    print("DRC de-spiked weekly series (week ending Sunday)")
    print("=" * 78)
    print(f"  {'w/e':<12}{'ndays':>6}{'cases':>9}{'wk/wk':>8}{'deaths':>9}{'wk/wk':>8}{'D/C':>8}   raw")
    wk = sorted(weeks)
    weekly_cases, weekly_deaths = [], []
    for i, w in enumerate(wk):
        c, de, n = weeks[w]
        rc = raw_weeks[w][0]
        gc = f"{c/weeks[wk[i-1]][0]:.3f}" if i and weeks[wk[i-1]][0] else "  -  "
        gd = f"{de/weeks[wk[i-1]][1]:.3f}" if i and weeks[wk[i-1]][1] else "  -  "
        tag = "  (PARTIAL)" if n < 7 else ""
        print(f"  {str(w):<12}{n:>6}{c:>9.1f}{gc:>8}{de:>9.1f}{gd:>8}{de/c if c else 0:>8.3f}   {rc:.0f}{tag}")
        weekly_cases.append((w, c, n))
        weekly_deaths.append((w, de, n))

    # partial-week scale-up for the current (08-09) week
    last_w, last_c, last_n = weekly_cases[-1]
    _, last_d_, _ = weekly_deaths[-1]
    print()
    print(f"  current week w/e {last_w}: {last_n} observed days, "
          f"{last_c:.0f} cases ({last_c/last_n:.1f}/d), {last_d_:.0f} deaths ({last_d_/last_n:.1f}/d)")
    print(f"  scaled to 7 days: cases {last_c*7/last_n:.0f}, deaths {last_d_*7/last_n:.0f}")

    full = [(w, c) for (w, c, n) in weekly_cases if n == 7]
    fulld = [(w, c) for (w, c, n) in weekly_deaths if n == 7]
    print()
    print("=" * 78)
    print("Growth diagnostics (cases; geometric weekly ratio over trailing windows)")
    print("=" * 78)
    # include the scaled current week as the 'latest'
    scaled_latest_c = last_c * 7 / last_n
    scaled_latest_d = last_d_ * 7 / last_n
    ser = [c for (_, c) in full] + [scaled_latest_c]
    serd = [c for (_, c) in fulld] + [scaled_latest_d]
    labels = [str(w) for (w, _) in full] + [str(last_w) + "*"]
    print("  series:", ", ".join(f"{l}={v:.0f}" for l, v in zip(labels[-8:], ser[-8:])))
    # generation-time parameters (Lancet ID 2024 SI 15.4 d; WHO ERT sd 9.3 d)
    GT_MEAN, GT_SD = 15.4, 9.3
    k_shape = (GT_MEAN / GT_SD) ** 2
    theta = GT_SD ** 2 / GT_MEAN
    print(f"  Wallinga-Lipsitch gamma GT: mean {GT_MEAN} d, sd {GT_SD} d -> k={k_shape:.3f}, theta={theta:.3f} d")
    for wnd in (1, 2, 3, 4, 6):
        if len(ser) > wnd:
            g = (ser[-1] / ser[-1 - wnd]) ** (1 / wnd)
            r = math.log(g) / 7.0
            rt = (1 + r * theta) ** k_shape if 1 + r * theta > 0 else float("nan")
            dt = math.log(2) / r if r > 0 else float("inf")
            print(f"   cases  {wnd}-week: g={g:.4f}  r={r:+.5f}/d  doubling={dt:7.1f} d  Rt~{rt:.3f}")
    for wnd in (1, 2, 3, 4, 6):
        if len(serd) > wnd:
            g = (serd[-1] / serd[-1 - wnd]) ** (1 / wnd)
            print(f"   deaths {wnd}-week: g={g:.4f}")

    # log-linear fits on the de-spiked daily series
    print()
    print("  log-linear fits on de-spiked daily new cases ending", max(ds_case))
    end = max(ds_case)
    for win in (14, 21, 28):
        xs, ys = [], []
        for j in range(win):
            dt_ = end - timedelta(days=j)
            v = ds_case.get(dt_)
            if v and v > 0:
                xs.append(-j)
                ys.append(math.log(v))
        n = len(xs)
        mx = sum(xs) / n
        my = sum(ys) / n
        sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        sxx = sum((x - mx) ** 2 for x in xs)
        b = sxy / sxx
        a = my - b * mx
        print(f"   last {win:2d} d: r={b:+.5f}/day  weekly x{math.exp(7*b):.4f}  level(end)={math.exp(a):.1f}/day  n={n}")
    for win in (7, 14):
        vals = [ds_case[end - timedelta(days=j)] for j in range(win) if (end - timedelta(days=j)) in ds_case]
        vd = [ds_death[end - timedelta(days=j)] for j in range(win) if (end - timedelta(days=j)) in ds_death]
        print(f"   trailing {win:2d}-day mean: cases {sum(vals)/len(vals):.1f}/d  deaths {sum(vd)/len(vd):.1f}/d")

    # ---- CFR diagnostics ---------------------------------------------------------
    print()
    print("=" * 78)
    print(f"CFR diagnostics at anchor {anchor_date}")
    print("=" * 78)
    C = cases[anchor_date]
    D = deaths[anchor_date]
    R = recov[anchor_date]
    print(f"  naive cumulative      {D:.0f}/{C:.0f} = {D/C:.4f}")
    for lag in (5, 7, 10, 14):
        # interpolate cumulative cases at anchor - lag
        t = anchor_date - timedelta(days=lag)
        ks = sorted(cases)
        prev = max([k for k in ks if k <= t])
        nxt = min([k for k in ks if k >= t])
        if prev == nxt:
            cl = cases[prev]
        else:
            f = (t - prev).days / (nxt - prev).days
            cl = cases[prev] + f * (cases[nxt] - cases[prev])
        print(f"  lag-adjusted  {lag:2d} d   {D:.0f}/{cl:.0f} = {D/cl:.4f}")
    print(f"  resolved outcome      {D:.0f}/({D:.0f}+{R:.0f}) = {D/(D+R):.4f}")
    print(f"  cases with NO recorded outcome: {C-D-R:.0f} of {C:.0f} = {(C-D-R)/C:.3f}")
    print(f"  weekly deaths / same-week cases, last 4 weeks: "
          + ", ".join(f"{de/c:.3f}" for (_, c, _), (_, de, _) in zip(weekly_cases[-4:], weekly_deaths[-4:])))

    # ---- surveillance diagnostics ------------------------------------------------
    print()
    print("=" * 78)
    print("Surveillance / capacity diagnostics")
    print("=" * 78)
    print("  suspects in isolation (stock):")
    for k in sorted(isol):
        if k >= date(2026, 7, 5):
            print(f"    {k}: {isol[k]:.0f}")
    print("  cumulative suspects under investigation:")
    for k in sorted(invest):
        if k >= date(2026, 7, 13):
            print(f"    {k}: {invest[k]:.0f}")
    ik = sorted(invest)
    for i in range(1, len(ik)):
        if ik[i] >= date(2026, 7, 20):
            g = (ik[i] - ik[i - 1]).days
            print(f"    throughput {ik[i-1]} -> {ik[i]}: {(invest[ik[i]]-invest[ik[i-1]])/g:+.0f}/day")
    print(f"  investigations per confirmed case at anchor: "
          f"{max(invest.values()):.0f} / {C:.0f} = {max(invest.values())/C:.2f}")
    print("  recoveries:")
    for k in sorted(recov):
        if k >= date(2026, 7, 20):
            print(f"    {k}: {recov[k]:.0f}")

    # ---- Uganda -------------------------------------------------------------------
    print()
    print("=" * 78)
    print("Uganda")
    print("=" * 78)
    urows = list(csv.DictReader(UGA_CASES.open()))
    last = urows[-1]
    nz = [r for r in urows if float(r["new_confirmed_cases"]) > 0]
    last_case = d(nz[-1]["date"])
    print(f"  last Uganda case row: {last['date']}  new={last['new_confirmed_cases']} cum={last['cumulative_confirmed_cases']}")
    print(f"  last non-zero day: {last_case}")
    zero_days = sum(1 for r in urows if d(r["date"]) > last_case)
    print(f"  consecutive observed zero reporting days after last case: {zero_days}")
    print(f"  days last case -> forecast_date {FORECAST_DATE}: {(FORECAST_DATE-last_case).days}")
    print(f"  days last case -> anchor {anchor_date}: {(anchor_date-last_case).days}")
    print(f"  days data-stale (last Uganda row -> forecast_date): {(FORECAST_DATE-d(last['date'])).days}")
    vrows = list(csv.DictReader(UGA_VALS.open()))
    for r in vrows:
        print("  indicators", r["date"], {k: v for k, v in r.items() if k != "date"})
    frozen = len({tuple(sorted((k, v) for k, v in r.items() if k != "date")) for r in vrows}) == 1
    print(f"  dashboard snapshots byte-identical across all {len(vrows)} weeks: {frozen}")
    wks_since = (anchor_date - last_case).days / 7
    print(f"  weeks since last case (to anchor): {wks_since:.2f}")
    print(f"  Jeffreys weekly hazard 0 events / {wks_since:.2f} wk = 0.5/({wks_since:.2f}+1) = "
          f"{0.5/(wks_since+1):.4f}/week")
    obs_wks = (d(last['date']) - last_case).days / 7
    print(f"  weeks of OBSERVED zero reporting: {obs_wks:.2f} -> Jeffreys {0.5/(obs_wks+1):.4f}/week")

    # ---- frame -------------------------------------------------------------------
    print()
    print("=" * 78)
    print("SHARED FRAME")
    print("=" * 78)
    h = []
    x = FORECAST_DATE
    while x.weekday() != 6:
        x += timedelta(days=1)
    for i in range(4):
        h.append(x + timedelta(days=7 * i))
    print(f"  forecast_date       = {FORECAST_DATE} ({FORECAST_DATE.strftime('%A')})")
    print(f"  anchor_date         = {anchor_date} ({anchor_date.strftime('%A')})")
    print(f"  anchor cases/deaths = {C:.0f} / {D:.0f}")
    for i, hd in enumerate(h, 1):
        print(f"  +{i}: {hd} ({hd.strftime('%A')})  days_from_anchor={(hd-anchor_date).days}")
    cw = week_end(anchor_date)
    print(f"  current_week_ending = {cw} ({cw.strftime('%A')})  "
          f"[observed days in it: {last_n}]")


if __name__ == "__main__":
    main()
