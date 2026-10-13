#!/usr/bin/env python3
"""
Evidence arithmetic for the late-reporting (backfill) nowcast.
2026 Bundibugyo EVD outbreak, DRC.  forecast_date = 2026-10-13.

Reads ONLY in-repo files.  Prints every number quoted in
reasoning/2026-10-13_future-underreporting-full.md and writes a machine-readable
dump to reasoning/code/_late_evidence_2026-10-13.json.

No parameter is set here; this script only measures.  The parameters it feeds are
set, with their justification, in late_reporting_nowcast_2026-10-13.py.
"""
import csv
import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Full")
DAILY = ROOT / "data/processed/DRC_numerical_data_daily.csv"
META = ROOT / "data/processed/DRC_numerical_data_daily_metadata.json"
OUTDATED = ROOT / "data/processed/outdated_INSP_reports.csv"
OUT_JSON = ROOT / "reasoning/code/_late_evidence_2026-10-13.json"

FORECAST_DATE = date(2026, 10, 13)
CASES = "national_cumulative_confirmed_cases"
DEATHS = "national_cumulative_confirmed_deaths"
REC = "national_cumulative_recovered_cases"
ISO = "national_suspected_cases_in_isolation"
UNDINV = "national_suspected_cases_under_investigation"

EV = {}


def load():
    rows = list(csv.DictReader(DAILY.open()))
    d = {}
    for r in rows:
        dt = date.fromisoformat(r["date"])
        d[dt] = {k: (int(v) if v not in ("", None) else None) for k, v in r.items()
                 if k not in ("nom", "date")}
    return d


def cum_at(d, dt, col):
    """Latest value of `col` on or before dt."""
    ks = [k for k in sorted(d) if k <= dt and d[k].get(col) is not None]
    return (ks[-1], d[ks[-1]][col]) if ks else (None, None)


def sundays(d, upto):
    """Mon-Sun weeks labelled by their ending Sunday, oldest first."""
    cwe = upto - timedelta(days=(upto.weekday() + 1) % 7)
    out = []
    s = cwe
    while s >= min(d) + timedelta(days=7):
        out.append(s)
        s -= timedelta(days=7)
    return sorted(out)


def main():
    d = load()
    days = sorted(d)
    last = days[-1]

    # ---------------------------------------------------------------- frame
    anchor_date = max(k for k in days
                      if d[k].get(CASES) is not None or d[k].get(DEATHS) is not None)
    anchor_cases = cum_at(d, anchor_date, CASES)[1]
    anchor_deaths = cum_at(d, anchor_date, DEATHS)[1]
    cwe = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
    cws = cwe - timedelta(days=6)
    obs_days = [k for k in days if cws <= k <= cwe]
    horizons = {k: cwe + timedelta(days=7 * k) for k in range(5)}

    print("=" * 78)
    print("1. FRAME")
    print("=" * 78)
    print(f"  forecast_date        {FORECAST_DATE} ({FORECAST_DATE.strftime('%A')})")
    print(f"  last row in feed     {last} ({last.strftime('%A')})  "
          f"-> feed is {(FORECAST_DATE - last).days} d stale at forecast_date")
    print(f"  anchor_date          {anchor_date}   cases {anchor_cases}  deaths {anchor_deaths}")
    print(f"  current_week_ending  {cwe}  (cohort {cws} .. {cwe}, Mon-Sun)")
    print(f"  cohort observability {len(obs_days)}/7  observed {obs_days[0]} .. {obs_days[-1]}; "
          f"missing {[str(cws + timedelta(days=i)) for i in range(7) if cws + timedelta(days=i) not in obs_days]}")
    print("  horizons             " + "  ".join(f"+{k} {horizons[k]}" for k in range(1, 5)))
    EV["frame"] = dict(forecast_date=str(FORECAST_DATE), last_row=str(last),
                       anchor_date=str(anchor_date), anchor_cases=anchor_cases,
                       anchor_deaths=anchor_deaths, current_week_ending=str(cwe),
                       cohort_start=str(cws), n_observed=len(obs_days),
                       horizons={k: str(v) for k, v in horizons.items()})

    # --------------------------------------------- 2. weekly report-date totals
    print()
    print("=" * 78)
    print("2. WEEKLY REPORT-DATE TOTALS  (differences of CUMULATIVE values at the")
    print("   week boundaries, so interior missing cells never drop a day)")
    print("=" * 78)
    wk = sundays(d, cwe)[-9:]
    print(f"  {'week ending':<12}{'cases':>8}{'deaths':>8}{'d:c':>7}{'obs':>5}   boundaries")
    weekly = []
    for s in wk:
        a = s - timedelta(days=7)
        (ad_c, av_c), (bd_c, bv_c) = cum_at(d, a, CASES), cum_at(d, s, CASES)
        (ad_d, av_d), (bd_d, bv_d) = cum_at(d, a, DEATHS), cum_at(d, s, DEATHS)
        nc = bv_c - av_c if (av_c is not None and bv_c is not None) else None
        nd = bv_d - av_d if (av_d is not None and bv_d is not None) else None
        nobs = sum(1 for i in range(7) if (s - timedelta(days=6 - i)) in d)
        weekly.append(dict(week_ending=str(s), cases=nc, deaths=nd, n_obs=nobs,
                           c_bounds=[str(ad_c), str(bd_c)], d_bounds=[str(ad_d), str(bd_d)],
                           partial=(bd_c != s)))
        dc = f"{nd / nc:.3f}" if nc else "-"
        flag = "  <- PARTIAL" if bd_c != s else ""
        print(f"  {str(s):<12}{nc:>8}{nd:>8}{dc:>7}{nobs:>5}   "
              f"c:{ad_c}->{bd_c}  d:{ad_d}->{bd_d}{flag}")
    EV["weekly"] = weekly

    rc = [weekly[i]["cases"] / weekly[i - 1]["cases"] for i in range(1, len(weekly))]
    rd = [weekly[i]["deaths"] / weekly[i - 1]["deaths"] for i in range(1, len(weekly))]
    print("  week-on-week ratios, cases : " + "  ".join(f"{v:.3f}" for v in rc))
    print("  week-on-week ratios, deaths: " + "  ".join(f"{v:.3f}" for v in rd))
    EV["wow_cases_raw"], EV["wow_deaths_raw"] = rc, rd

    # ---------------------------------------- 3. day-of-week factors + completion
    print()
    print("=" * 78)
    print("3. DAY-OF-WEEK FACTORS AND COMPLETION OF THE PARTIAL COHORT WEEK")
    print("   (genuine consecutive-day increments only, 8 complete weeks before the")
    print("    cohort week)")
    print("=" * 78)
    ref_end = cwe - timedelta(days=7)
    ref_start = ref_end - timedelta(days=7 * 8 - 1)
    dow = {m: {i: [] for i in range(7)} for m in ("cases", "deaths")}
    for k in days:
        if not (ref_start <= k <= ref_end):
            continue
        p = k - timedelta(days=1)
        for m, col in (("cases", CASES), ("deaths", DEATHS)):
            if p in d and d[k].get(col) is not None and d[p].get(col) is not None:
                dow[m][k.weekday()].append(d[k][col] - d[p][col])
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    fac = {}
    for m in ("cases", "deaths"):
        means = {i: float(np.mean(dow[m][i])) for i in range(7)}
        gm = float(np.mean(list(means.values())))
        fac[m] = {i: means[i] / gm for i in range(7)}
        print(f"  {m:6s} ref window {ref_start}..{ref_end}; overall mean/day {gm:.2f}")
        print("         " + "  ".join(
            f"{names[i]} {means[i]:6.1f} ({fac[m][i]:.3f}; n={len(dow[m][i])})" for i in range(7)))
    obs_idx = sorted((k - cws).days for k in obs_days)
    completed = {}
    for m, col in (("cases", CASES), ("deaths", DEATHS)):
        s_obs = sum(fac[m][(cws + timedelta(days=i)).weekday()] for i in obs_idx)
        s_all = sum(fac[m][(cws + timedelta(days=i)).weekday()] for i in range(7))
        share = s_obs / s_all
        a = cum_at(d, cws - timedelta(days=1), col)[1]
        b = cum_at(d, cwe, col)[1]
        obs_tot = b - a
        completed[m] = dict(observed=obs_tot, dow_share=share, dow_completed=obs_tot / share,
                            flat_share=len(obs_idx) / 7, flat_completed=obs_tot * 7 / len(obs_idx))
        print(f"  {m:6s} observed {obs_tot} over {len(obs_idx)} d; DOW share of week "
              f"{share:.4f} (flat {len(obs_idx)/7:.4f}) -> completed "
              f"{obs_tot/share:.1f} (flat {obs_tot*7/len(obs_idx):.1f}, "
              f"diff {100*(obs_tot/share)/(obs_tot*7/len(obs_idx))-100:+.1f}%)")
    EV["dow_factors"] = {m: {names[i]: fac[m][i] for i in range(7)} for m in fac}
    EV["completion"] = completed

    prev_w = weekly[-2]
    print(f"  completed cohort week vs previous full week: cases "
          f"{completed['cases']['dow_completed']:.1f} / {prev_w['cases']} = "
          f"{completed['cases']['dow_completed']/prev_w['cases']:.3f};  deaths "
          f"{completed['deaths']['dow_completed']:.1f} / {prev_w['deaths']} = "
          f"{completed['deaths']['dow_completed']/prev_w['deaths']:.3f}")
    EV["wow_completed"] = dict(
        cases=completed["cases"]["dow_completed"] / prev_w["cases"],
        deaths=completed["deaths"]["dow_completed"] / prev_w["deaths"])

    # ------------------------------------------------------- 4. daily increments
    print()
    print("=" * 78)
    print("4. COHORT-WEEK DAILY INCREMENTS (genuine single-day only)")
    print("=" * 78)
    for k in obs_days:
        p = k - timedelta(days=1)
        ic = d[k][CASES] - d[p][CASES] if (p in d and d[p].get(CASES) is not None
                                           and d[k].get(CASES) is not None) else None
        idd = d[k][DEATHS] - d[p][DEATHS] if (p in d and d[p].get(DEATHS) is not None
                                              and d[k].get(DEATHS) is not None) else None
        print(f"  {k} {k.strftime('%a')}  cases +{ic}   deaths +{idd}")

    # ----------------------------------------------- 5. dispersion (raw/detrended)
    print()
    print("=" * 78)
    print("5. DISPERSION OF GENUINE DAILY INCREMENTS, BY WEEK")
    print("   detrended CV removes the within-week log-linear trend")
    print("=" * 78)
    disp = []
    for s in wk:
        row = dict(week_ending=str(s))
        for m, col in (("cases", CASES), ("deaths", DEATHS)):
            xs, ts = [], []
            for i in range(7):
                k = s - timedelta(days=6 - i)
                p = k - timedelta(days=1)
                if k in d and p in d and d[k].get(col) is not None and d[p].get(col) is not None:
                    xs.append(d[k][col] - d[p][col])
                    ts.append(i)
            xs = np.array(xs, float)
            if len(xs) >= 3 and xs.mean() > 0:
                raw = xs.std(ddof=1) / xs.mean()
                b, a = np.polyfit(np.array(ts, float), np.log(np.maximum(xs, .5)), 1)
                resid = np.log(np.maximum(xs, .5)) - (a + b * np.array(ts, float))
                det = float(np.std(np.exp(resid) * xs.mean(), ddof=1) / xs.mean())
                row[m] = dict(n=len(xs), raw_cv=float(raw), slope=float(np.exp(b)),
                              det_cv=det, mean=float(xs.mean()))
            else:
                row[m] = dict(n=len(xs))
        disp.append(row)
        c, de = row["cases"], row["deaths"]
        print(f"  {str(s):<12} cases n={c['n']} raw {c.get('raw_cv',float('nan')):.3f} "
              f"slope {c.get('slope',float('nan')):.3f}/d det {c.get('det_cv',float('nan')):.3f}"
              f"   |  deaths n={de['n']} raw {de.get('raw_cv',float('nan')):.3f} "
              f"slope {de.get('slope',float('nan')):.3f}/d det {de.get('det_cv',float('nan')):.3f}")
    EV["dispersion"] = disp

    # ------------------------------------------------------- 6. batch detector
    print()
    print("=" * 78)
    print("6. BATCH / BACKLOG-DUMP DETECTOR")
    print("   flag: increment > 2.0x trailing 7-day median AND >= 30 above it")
    print("=" * 78)
    inc = {m: {} for m in ("cases", "deaths")}
    for m, col in (("cases", CASES), ("deaths", DEATHS)):
        for k in days:
            p = k - timedelta(days=1)
            if p in d and d[k].get(col) is not None and d[p].get(col) is not None:
                inc[m][k] = d[k][col] - d[p][col]
    detect = {}
    for m in ("cases", "deaths"):
        for nwk, label in ((4, "4wk"), (8, "8wk")):
            lo = cwe - timedelta(days=7 * nwk - 1)
            tot = flagged = 0
            for k in sorted(inc[m]):
                if not (lo <= k <= cwe):
                    continue
                trail = [inc[m][k - timedelta(days=j)] for j in range(1, 8)
                         if (k - timedelta(days=j)) in inc[m]]
                tot += inc[m][k]
                if len(trail) >= 4:
                    med = float(np.median(trail))
                    if inc[m][k] > 2.0 * med and inc[m][k] - med >= 30:
                        flagged += inc[m][k] - med
            detect[f"{m}_{label}"] = dict(total=tot, flagged=flagged,
                                          share=flagged / tot if tot else 0.0)
            print(f"  {m:6s} {label}: flagged excess {flagged:.0f} / {tot} = "
                  f"{100*flagged/tot if tot else 0:.1f}%")
    # largest cohort-week day + the whole recent near-miss table
    print("  recent per-day ratio to trailing 7-day median (last 14 days):")
    nearmiss = []
    for m in ("cases", "deaths"):
        for k in sorted(inc[m]):
            if k < cwe - timedelta(days=13) or k > cwe:
                continue
            trail = [inc[m][k - timedelta(days=j)] for j in range(1, 8)
                     if (k - timedelta(days=j)) in inc[m]]
            med = float(np.median(trail)) if trail else float("nan")
            nearmiss.append(dict(metric=m, date=str(k), inc=inc[m][k], trail_med=med,
                                 ratio=inc[m][k] / med, excess=inc[m][k] - med))
    for r in nearmiss:
        inweek = "*" if date.fromisoformat(r["date"]) >= cws else " "
        print(f"   {inweek}{r['metric']:6s} {r['date']}  +{r['inc']:<4} trail med "
              f"{r['trail_med']:6.1f}  ratio {r['ratio']:.3f}  excess {r['excess']:+.1f}")
    EV["detector"] = detect
    EV["nearmiss_14d"] = nearmiss
    last_flag = None
    for m in ("cases", "deaths"):
        for k in sorted(inc[m]):
            trail = [inc[m][k - timedelta(days=j)] for j in range(1, 8)
                     if (k - timedelta(days=j)) in inc[m]]
            if len(trail) >= 4:
                med = float(np.median(trail))
                if inc[m][k] > 2.0 * med and inc[m][k] - med >= 30:
                    last_flag = k if last_flag is None else max(last_flag, k)
    print(f"  last flagged dump on either metric: {last_flag} "
          f"({(cwe - last_flag).days} days before the cohort week end)")
    EV["last_flagged_dump"] = str(last_flag)

    # ------------------------------------------------------- 7. pipeline gauge
    print()
    print("=" * 78)
    print("7. PIPELINE GAUGE  (suspected cases in isolation = pending pool)")
    print("=" * 78)
    ui_d, ui_v = cum_at(d, last, UNDINV)
    print(f"  national_suspected_cases_under_investigation last value {ui_v} at {ui_d} "
          f"-> {(last-ui_d).days} days stale (largest pipeline gauge still unreadable)")
    cong = []
    for i, s in enumerate(wk):
        vals = [d[s - timedelta(days=6 - j)][ISO] for j in range(7)
                if (s - timedelta(days=6 - j)) in d
                and d[s - timedelta(days=6 - j)].get(ISO) is not None]
        if not vals:
            continue
        mean_iso = float(np.mean(vals))
        conf = weekly[i]["cases"]
        if weekly[i]["partial"]:
            conf = completed["cases"]["dow_completed"]
        cong.append(dict(week_ending=str(s), iso_mean=mean_iso, n=len(vals),
                         confirmations=conf, ratio=mean_iso / conf))
        print(f"  {str(s):<12} isolation mean {mean_iso:7.1f} (n={len(vals)})  "
              f"confirmations {conf:7.1f}  stock/confirmations {mean_iso/conf:.3f}")
    EV["congestion"] = cong
    EV["under_investigation_stale_days"] = (last - ui_d).days

    # -------------------------------------------- 8. death-attribution signals
    print()
    print("=" * 78)
    print("8. DEATH-ATTRIBUTION SIGNALS")
    print("=" * 78)
    print("  apparent cumulative CFR at week boundaries and its drift:")
    prev = None
    cfrs = []
    for s in wk:
        kc, c = cum_at(d, s, CASES)
        kd, dd = cum_at(d, s, DEATHS)
        if c is None or dd is None:
            continue
        f = dd / c
        drift = (f - prev[1]) / (kc - prev[0]).days if prev else float("nan")
        cfrs.append(dict(date=str(kc), cfr=f, drift_per_day=drift))
        print(f"   {kc}  CFR {f:.4f}   drift {drift:+.6f}/day")
        prev = (kc, f)
    EV["apparent_cfr"] = cfrs

    print("  resolved-outcome CFR = deaths/(deaths+recovered), and unresolved share:")
    res = []
    for k in days[-16:]:
        if d[k].get(REC) is None or d[k].get(DEATHS) is None or d[k].get(CASES) is None:
            continue
        rcfr = d[k][DEATHS] / (d[k][DEATHS] + d[k][REC])
        unres = (d[k][CASES] - d[k][DEATHS] - d[k][REC]) / d[k][CASES]
        res.append(dict(date=str(k), resolved_cfr=rcfr, unresolved_share=unres))
        print(f"   {k}  resolved CFR {rcfr:.4f}   unresolved share {unres:.4f}")
    EV["resolved"] = res

    print("  weekly d:c ratio: " + "  ".join(
        f"{w['week_ending'][5:]}={w['deaths']/w['cases']:.3f}" for w in weekly[-5:]))
    full = [w for w in weekly[-5:] if not w["partial"]]
    EV["dc_pooled_4wk"] = sum(w["deaths"] for w in full) / sum(w["cases"] for w in full)
    print(f"  4-week pooled d:c (full weeks only): {EV['dc_pooled_4wk']:.4f}")

    # ------------------------------------------------ 9. cadence and re-issues
    print()
    print("=" * 78)
    print("9. PUBLICATION CADENCE, PARSER STATE AND RE-ISSUES")
    print("=" * 78)
    meta = json.load(META.open())
    gh = {v["column"]: (v["latest_date"], v["latest_value"])
          for v in meta["github"]["files"].values()}
    print("  GitHub mirror latest_date per column:")
    for col, (dt, v) in gh.items():
        print(f"    {col:<48} {dt} = {v}")
    fb = meta.get("insp_fallback", {})
    print(f"  direct INSP fallback: date {fb.get('date')} N{fb.get('report_number')} "
          f"{fb.get('post_url')}  values={fb.get('values')}")
    conflicts = meta.get("github_parser_conflicts", [])
    recent = [c for c in conflicts if c["date"] >= "2026-09-20"]
    print(f"  GitHub/parser conflicts since 2026-09-20: {len(recent)}")
    for c in recent:
        diffs = "; ".join(f"{x['column'].replace('national_','')} gh={x['github_value']} "
                          f"parser={x['parser_value']} -> {x['resolution']}"
                          for x in c["differences"])
        print(f"    {c['date']} N{c.get('report_number')} pref={c['preferred_source']}  {diffs}")
    EV["conflicts_since_0920"] = recent
    EV["github_latest"] = {k: v[0] for k, v in gh.items()}

    od = list(csv.DictReader(OUTDATED.open()))
    print(f"  outdated_INSP_reports.csv: {len(od)} entries")
    for r in od:
        print(f"    moved_at {r['moved_at'][:10]}  report_date {r['report_date']}  "
              f"N{r['report_number']}  -> {r['superseded_by_filename']}")
    EV["outdated_reports"] = od

    # ------------------------------------------- 10. vintage / revision check
    print()
    print("=" * 78)
    print("10. VINTAGE / REVISION CHECK vs the 2026-10-06 run's documented cells")
    print("=" * 78)
    prior_cells = {
        # (date, column): value as documented in
        # reasoning/2026-10-06_future-underreporting-full.md (that run's vintage)
        ("2026-09-12", CASES): 7200, ("2026-09-12", DEATHS): 3475,
        ("2026-09-18", CASES): 7614, ("2026-09-18", DEATHS): 3676,
        ("2026-09-20", CASES): 7733, ("2026-09-20", DEATHS): 3732,
        ("2026-09-26", CASES): 8067, ("2026-09-26", DEATHS): 3901,
        ("2026-09-27", CASES): 8116, ("2026-09-27", DEATHS): 3924,
        ("2026-09-28", CASES): 8171, ("2026-09-28", DEATHS): 3954,
        ("2026-09-29", CASES): 8224, ("2026-09-29", DEATHS): 3982,
        ("2026-09-30", CASES): 8300, ("2026-09-30", DEATHS): 4018,
        ("2026-10-01", CASES): 8376, ("2026-10-01", DEATHS): 4042,
        ("2026-10-02", CASES): 8442, ("2026-10-02", DEATHS): 4080,
        ("2026-10-02", REC): 2213,
        ("2026-09-23", ISO): 893, ("2026-09-24", ISO): 848, ("2026-09-25", ISO): 828,
        ("2026-09-26", ISO): 773, ("2026-09-27", ISO): 817, ("2026-09-28", ISO): 759,
        ("2026-09-29", ISO): 851, ("2026-09-30", ISO): 842, ("2026-10-01", ISO): 869,
        ("2026-10-02", ISO): 846,
    }
    restated = []
    for (ds, col), v in sorted(prior_cells.items()):
        k = date.fromisoformat(ds)
        now = d.get(k, {}).get(col)
        tag = "unchanged" if now == v else f"** RESTATED {v} -> {now} **"
        if now != v:
            restated.append(dict(date=ds, column=col, prior=v, now=now))
        print(f"  {ds} {col.replace('national_',''):<36} prior {v!s:>6}  now {now!s:>6}   {tag}")
    print(f"  => confirmed-case / confirmed-death cumulative restatements: "
          f"{len([r for r in restated if r['column'] in (CASES, DEATHS)])}")
    print(f"  => other-column restatements: "
          f"{len([r for r in restated if r['column'] not in (CASES, DEATHS)])}")
    EV["restated"] = restated

    # publication-day coverage: which calendar days since 2026-09-14 carry a usable
    # cumulative confirmed-case value, i.e. a sitrep that parsed on the headline grid
    cov_lo = date(2026, 9, 14)
    cov = [(k, d[k].get(CASES) is not None)
           for k in days if cov_lo <= k <= last]
    missing_days = [str(cov_lo + timedelta(days=i)) for i in range((last - cov_lo).days + 1)
                    if (cov_lo + timedelta(days=i)) not in d
                    or d[cov_lo + timedelta(days=i)].get(CASES) is None]
    n_cal = (last - cov_lo).days + 1
    print(f"  publication coverage {cov_lo}..{last}: "
          f"{n_cal - len(missing_days)}/{n_cal} calendar days carry a usable confirmed-case "
          f"value; days without one: {missing_days}")
    sun_cov = [(str(k), d[k].get(CASES) is not None) for k in days
               if cov_lo <= k <= last and k.weekday() == 6]
    print(f"  Sundays in that window: {sun_cov}")
    EV["publication_coverage"] = dict(window=[str(cov_lo), str(last)], n_calendar=n_cal,
                                      n_missing=len(missing_days), missing=missing_days,
                                      sundays=sun_cov)

    # the three-day block: 10-06 -> 10-09 has no interior confirmed values
    blk = {}
    for m, col in (("cases", CASES), ("deaths", DEATHS)):
        a = d[date(2026, 10, 6)][col]
        b = d[date(2026, 10, 9)][col]
        blk[m] = dict(total=b - a, per_day=(b - a) / 3.0,
                      neighbours=[d[date(2026, 10, 6)][col] - d[date(2026, 10, 5)][col],
                                  d[date(2026, 10, 10)][col] - d[date(2026, 10, 9)][col]])
        print(f"  3-day block 10-07..10-09 {m}: +{b - a} total = {(b - a)/3.0:.1f}/day; "
              f"flanking single days +{blk[m]['neighbours'][0]} (10-06) and "
              f"+{blk[m]['neighbours'][1]} (10-10)")
    EV["three_day_block"] = blk

    # ------------------------------------- 11. scoring the 2026-10-06 forecast
    print()
    print("=" * 78)
    print("11. SCORING THE 2026-10-06 RUN")
    print("=" * 78)
    # (a) its DOW completion of the week ending 2026-10-04 (it saw 5/7 days)
    pw = date(2026, 10, 4)
    a_c = cum_at(d, pw - timedelta(days=7), CASES)[1]
    b_c = cum_at(d, pw, CASES)[1]
    a_d = cum_at(d, pw - timedelta(days=7), DEATHS)[1]
    b_d = cum_at(d, pw, DEATHS)[1]
    act_c, act_d = b_c - a_c, b_d - a_d
    pred_c, pred_d = 449.2, 222.1
    print(f"  (a) week ending 2026-10-04 completed by the prior run (from 5/7 days) to "
          f"{pred_c} cases / {pred_d} deaths; now observed at {act_c} / {act_d}")
    print(f"      errors {100*(pred_c/act_c-1):+.1f}% (cases) / "
          f"{100*(pred_d/act_d-1):+.1f}% (deaths)")
    EV["prior_completion_score"] = dict(pred_cases=pred_c, pred_deaths=pred_d,
                                        act_cases=act_c, act_deaths=act_d,
                                        err_cases=pred_c / act_c - 1,
                                        err_deaths=pred_d / act_d - 1)
    # (b) its congestion call: it read the queue as CONVERTING (1.855, down from 2.194)
    #     and cut mu1 / w_slow on both metrics.  Recompute that week's ratio now that
    #     the week is fully observed, and compare with the cohort week's.
    print(f"  (b) the prior run read stock/confirmations as 2.194 -> 1.855 (a converting "
          f"queue) using its own completed denominator of {pred_c}.")
    for c_ in cong[-2:]:
        print(f"      recomputed on the current feed: week ending {c_['week_ending']} "
              f"isolation mean {c_['iso_mean']:.1f} (n={c_['n']}) / confirmations "
              f"{c_['confirmations']:.1f} = {c_['ratio']:.3f}")
    # (c) horizon-0 availability: the prior run put 0.88/0.08/0.04 on its cohort week
    #     closing with a report dated Sun 10-04 / Sat 10-03 / Fri 10-02.
    have_1004 = d.get(date(2026, 10, 4), {}).get(CASES) is not None
    have_1003 = d.get(date(2026, 10, 3), {}).get(CASES) is not None
    print(f"  (c) the prior run's horizon-0 mixture assumed a Sunday 2026-10-04 report with "
          f"p=0.88.  The feed now carries 2026-10-04 = {d.get(date(2026,10,4),{}).get(CASES)} "
          f"(present: {have_1004}); 2026-10-03 = "
          f"{d.get(date(2026,10,3),{}).get(CASES)} (present: {have_1003})")
    EV["prior_h0_check"] = dict(sunday_1004_present=have_1004, saturday_1003_present=have_1003)
    # (d) like-for-like Mon..Fri comparison -- independent of any completion
    lfl = {}
    for m, col in (("cases", CASES), ("deaths", DEATHS)):
        cur = d[date(2026, 10, 9)][col] - d[date(2026, 10, 4)][col]
        prv = d[date(2026, 10, 2)][col] - d[date(2026, 9, 27)][col]
        lfl[m] = dict(cur_mon_fri=cur, prev_mon_fri=prv, ratio=cur / prv)
        print(f"  (d) like-for-like Mon..Fri {m}: cohort week {cur} vs previous week {prv} "
              f"= {cur/prv:.3f}  (no completion assumption enters this)")
    EV["like_for_like_mon_fri"] = lfl
    # (e) forward check of the 2026-10-06 run's report-week arithmetic: its sec 7 used
    #     a completed flow of 449.2 / 222.1 carried at r = 1.00.
    for m, pred_prev, rr in (("cases", 449.2, 1.00), ("deaths", 222.1, 1.00)):
        pred = pred_prev * rr
        act = completed[m]["dow_completed"]
        print(f"  (e) prior run's implied report flow for the week ending 2026-10-11, "
              f"{m}: {pred_prev} x r={rr} = {pred:.1f};  observed(completed) {act:.1f}  "
              f"-> ratio {act/pred:.3f}")
        EV.setdefault("prior_forward_check", {})[m] = dict(pred=pred, act=act, ratio=act / pred)
    # (f) where the cohort week's dispersion sits against the 8 complete weeks before it
    print("  (f) cohort-week CV vs the median of the 8 complete weeks before it:")
    ref = disp[-9:-1]
    cur = disp[-1]
    cvref = {}
    for m in ("cases", "deaths"):
        for key in ("raw_cv", "det_cv"):
            med = float(np.median([w[m][key] for w in ref if key in w[m]]))
            cvref[f"{m}_{key}_8wk_median"] = med
            have = cur[m].get(key)
            print(f"      {m:6s} {key:7s} cohort week "
                  f"{have if have is None else f'{have:.3f}'}  vs 8-week median "
                  f"{med:.3f}   ({'BELOW' if (have is not None and have < med) else 'above/na'})"
                  f"   [n={cur[m]['n']}]")
    EV["cv_8wk_medians"] = cvref

    OUT_JSON.write_text(json.dumps(EV, indent=1, default=str))
    print(f"\nwrote {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
