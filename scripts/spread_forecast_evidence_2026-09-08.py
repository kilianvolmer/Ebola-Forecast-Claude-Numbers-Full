#!/usr/bin/env python3
"""
Evidence, validation and sensitivity for the 2026-09-08 cross-border spillover
forecast.  Written to be readable and re-runnable WITHOUT importing the model,
so that a bug in the model cannot hide here.

Sections
  1  V1 -- the INSP feed is repaired.  Coherence audit of the whole file, and an
        out-of-sample verification of every one of the nine rows the 2026-09-01
        run had to reconstruct by its de-transposition uniqueness proof.
  2  Frame -- anchor, horizon dates and days_from_anchor re-derived from the
        specification (next four Sunday week-endings on/after forecast_date).
  3  V2 -- day-of-week completion factor for the partial anchor week, fitted on
        three windows, plus the resulting weekly incidence series.
  4  V3 -- six-point back-test of this model's own +1 source projections, with
        and without the nowcast-closed sixth point.
  5  V4 -- parametric-bootstrap ensemble of the source projection, and the size
        of the Jensen (concavity) correction in this probability regime.
  6  Calibration inputs -- both routes, the staleness discount and comparators.
  7  Uganda evidence, entirely in-repo.

Usage:  python3 scripts/spread_forecast_evidence_2026-09-08.py
"""
import csv
import datetime as dt
import json
import math
import os
import random

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
DRC_META = os.path.join(REPO, "data", "processed",
                        "DRC_numerical_data_daily_metadata.json")
UGA_CSV = os.path.join(REPO, "data", "processed", "uganda",
                       "numerical_data_uganda_cases.csv")
UGA_SNAP = os.path.join(REPO, "data", "processed", "uganda",
                        "numerical_data_uganda_numerical_values.csv")

FORECAST_DATE = dt.date(2026, 9, 8)
COL = {"confirmed": "national_cumulative_confirmed_cases",
       "deaths": "national_cumulative_confirmed_deaths",
       "recovered": "national_cumulative_recovered_cases",
       "isolation": "national_suspected_cases_in_isolation"}

PASS = FAIL = 0


def chk(cond, msg):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"    ok   {msg}")
    else:
        FAIL += 1
        print(f"    FAIL {msg}")


def load():
    out = {k: {} for k in COL}
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if not r.get("date"):
                continue
            d = dt.date.fromisoformat(r["date"])
            for k, c in COL.items():
                if r.get(c):
                    out[k][d] = int(r[c])
    return out


def cum_at(s, day):
    if day in s:
        return float(s[day])
    ks = sorted(s)
    b = [x for x in ks if x < day]
    a = [x for x in ks if x > day]
    if not b:
        raise KeyError(day)
    if not a:
        return float(s[b[-1]])
    x, y = b[-1], a[0]
    return s[x] + (day - x).days / (y - x).days * (s[y] - s[x])


# ============================================================ 1. V1
def section1(S):
    print("\n== 1. V1 -- the INSP feed is repaired ==")
    conf, dea, rec = S["confirmed"], S["deaths"], S["recovered"]
    print(f"  file spans {min(conf)} -> {max(conf)}; "
          f"{len(conf)} confirmed / {len(dea)} deaths / {len(rec)} recovered rows")

    print("\n  1a. coherence audit -- the test that catches a column fault")
    for nm, s in (("confirmed", conf), ("deaths", dea), ("recovered", rec)):
        drops = [(d, p, s[d]) for d, p in
                 zip(sorted(s)[1:], [s[x] for x in sorted(s)[:-1]]) if s[d] < p]
        chk(not drops, f"cumulative {nm} monotone non-decreasing ({drops})")
    chk(all(dea[d] <= conf[d] for d in dea if d in conf),
        "deaths <= confirmed on every shared row")
    chk(all(rec[d] <= conf[d] for d in rec if d in conf),
        "recovered <= confirmed on every shared row")
    # The implied CFR is only a useful fault detector once deaths have caught
    # up with cases; in the first weeks it is legitimately low (4/51 on
    # 2026-05-19).  Restrict to the settled period.
    SETTLED = dt.date(2026, 8, 1)
    ratios = [(d, dea[d] / conf[d]) for d in sorted(dea)
              if d in conf and d >= SETTLED]
    lo, hi = min(r for _, r in ratios), max(r for _, r in ratios)
    chk(0.40 < lo and hi < 0.52,
        f"implied CFR stays in (0.40, 0.52) on all {len(ratios)} rows from "
        f"{SETTLED} [min {lo:.3f}, max {hi:.3f}] -- a value transposed between "
        f"the confirmed and deaths columns would break this")
    early = [(d, dea[d] / conf[d]) for d in sorted(dea)
             if d in conf and d < SETTLED]
    print(f"    note the pre-August CFR range is "
          f"{min(r for _, r in early):.3f}-{max(r for _, r in early):.3f}: "
          f"deaths lag cases early in an outbreak, so the ratio is only a "
          f"fault detector once it has settled")

    print("\n  1b. out-of-sample verification of the 2026-09-01 run's nine "
          "de-transposed rows")
    print("      (each was FORCED by that run's bracket + ratio + rate-cap "
          "uniqueness proof;")
    print("       the repaired file now carries the truth directly)")
    recon = {                                   # from 2026-09-01_spillover_model.py
        dt.date(2026, 8, 12): {"confirmed": 4665, "deaths": 2184},
        dt.date(2026, 8, 13): {"confirmed": 4727, "deaths": 2214},
        dt.date(2026, 8, 14): {"confirmed": 4843, "deaths": 2272},
        dt.date(2026, 8, 18): {"confirmed": 5208, "deaths": 2476},
        dt.date(2026, 8, 21): {"confirmed": 5458, "deaths": 2606},
        dt.date(2026, 8, 23): {"deaths": 2680, "recovered": 1215},
        dt.date(2026, 8, 27): {"deaths": 2824, "recovered": 1318},
        dt.date(2026, 8, 29): {"deaths": 2911, "recovered": 1366},
        dt.date(2026, 8, 30): {"confirmed": 6100},
    }
    n_val = 0
    for d in sorted(recon):
        for key, v in recon[d].items():
            n_val += 1
            now = S[key].get(d)
            chk(now == v, f"{d} {key}: reconstructed {v}, repaired file "
                          f"carries {now}")
    print(f"      {n_val} reconstructed values checked; the anchor value the "
          f"09-01 run had to INFER (2026-08-30 confirmed = 6,100) is among them")

    print("\n  1c. the anchor is doubly pathed")
    meta = json.load(open(DRC_META))
    mir = {f["column"]: (f["latest_date"], f["latest_value"])
           for f in meta["github"]["files"].values()}
    anchor = max(conf)
    for k in ("confirmed", "deaths", "recovered", "isolation"):
        d, v = mir[COL[k]]
        chk(d == anchor.isoformat() and int(v) == S[k][anchor],
            f"mirror {k}: latest_date {d} = {v}; combined CSV {anchor} = "
            f"{S[k][anchor]}")
    print("      mirror = https://github.com/INRB-UMIE/BDBV2026-Data "
          "(per-column daily CSVs), recorded in the metadata")
    return anchor


# ============================================================ 2. frame
def section2(anchor):
    print("\n== 2. Frame -- anchor and horizons re-derived from the spec ==")
    chk(anchor < FORECAST_DATE,
        f"anchor {anchor} ({anchor.strftime('%A')}) precedes forecast_date "
        f"{FORECAST_DATE} ({FORECAST_DATE.strftime('%A')})")
    hz, d = [], FORECAST_DATE
    while len(hz) < 4:
        if d.weekday() == 6:
            hz.append(d)
        d += dt.timedelta(days=1)
    chk(hz == [dt.date(2026, 9, 13), dt.date(2026, 9, 20),
               dt.date(2026, 9, 27), dt.date(2026, 10, 4)],
        f"next four Sunday week-endings on/after forecast_date: "
        f"{[x.isoformat() for x in hz]}")
    dfa = [(x - anchor).days for x in hz]
    chk(dfa == [8, 15, 22, 29], f"days_from_anchor {dfa}")
    print("      +1 spans 8 days (Saturday anchor), then 7, 7, 7")
    print("      neighbour set (union of DRC's and Uganda's land neighbours "
          "minus the affected countries):")
    print("        Republic of the Congo, Central African Republic, South "
          "Sudan, Rwanda, Burundi,")
    print("        Tanzania, Zambia, Angola, Kenya      [9 countries]")
    print("      excluded: DRC, Uganda (sources); France, Germany, the US "
          "national medevaced to")
    print("        Germany (imported/medevac, no border adjacency); Sudan "
          "(borders South Sudan and")
    print("        CAR, not DRC or Uganda)")
    return hz, dfa


# ============================================================ 3. V2 DOW
def dow_fit(inc, start, spike=300):
    ds = [d for d in sorted(inc) if d >= start and 0 < inc[d] < spike]
    y = [float(inc[d]) for d in ds]
    n, k = len(ds), 8
    X = []
    for d in ds:
        row = [1.0, float((d - ds[0]).days)] + [0.0] * 6
        if d.weekday() < 6:
            row[2 + d.weekday()] = 1.0
        X.append(row)
    beta = [math.log(sum(y) / n)] + [0.0] * (k - 1)
    for _ in range(80):
        mu = [math.exp(min(20.0, max(-20.0, sum(b * x for b, x in zip(beta, r)))))
              for r in X]
        g = [sum((y[i] - mu[i]) * X[i][j] for i in range(n)) for j in range(k)]
        H = [[sum(mu[i] * X[i][a] * X[i][b] for i in range(n))
              for b in range(k)] for a in range(k)]
        m = [r[:] + [gg] for r, gg in zip(H, g)]
        ok = True
        for c in range(k):
            p = max(range(c, k), key=lambda r: abs(m[r][c]))
            if abs(m[p][c]) < 1e-14:
                ok = False
                break
            m[c], m[p] = m[p], m[c]
            for r in range(k):
                if r != c:
                    f = m[r][c] / m[c][c]
                    for j in range(c, k + 1):
                        m[r][j] -= f * m[c][j]
        if not ok:
            break
        step = [m[r][k] / m[r][r] for r in range(k)]
        beta = [b + s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-11:
            break
    mult = [math.exp(b) for b in beta[2:8]] + [1.0]
    sc = sum(mult) / 7.0
    return [x / sc for x in mult], n, beta[1]


def section3(S, anchor):
    print("\n== 3. V2 -- day-of-week completion factor for the partial week ==")
    conf = S["confirmed"]
    inc = {d: conf[d] - conf[d - dt.timedelta(days=1)] for d in sorted(conf)
           if d - dt.timedelta(days=1) in conf}
    nm = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    comps = []
    for st in (dt.date(2026, 7, 13), dt.date(2026, 8, 6), dt.date(2026, 8, 16)):
        mult, n, tr = dow_fit(inc, st)
        c = sum(mult[:6]) / 7.0
        comps.append(c)
        print(f"  window from {st} (n={n:2d}): "
              + " ".join(f"{a} {b:.3f}" for a, b in zip(nm, mult))
              + f" | Mon-Sat {c:.4f}  trend {(math.exp(tr*7)-1)*100:+.1f}%/wk")
    chk(all(m := True for _ in [0]) and max(comps) - min(comps) < 0.01,
        f"completion factor stable across the three windows "
        f"({min(comps):.4f}-{max(comps):.4f}); naive 6/7 = {6/7:.4f}")
    chk(all(dow_fit(inc, st)[0][6] < 0.95 for st in
            (dt.date(2026, 7, 13), dt.date(2026, 8, 6), dt.date(2026, 8, 16))),
        "Sunday is the LOW reporting day in all three windows, so the missing "
        "day is the small one and 6/7 understates what is observed")
    LFS = dt.date(2026, 8, 30)
    chk(LFS.weekday() == 6 and all(
        d.weekday() == 6 for d in (dt.date(2026, 8, 9), dt.date(2026, 8, 16),
                                   dt.date(2026, 8, 23), LFS)
        ) and all(d in conf for d in (dt.date(2026, 8, 9), dt.date(2026, 8, 16),
                                      dt.date(2026, 8, 23), LFS)),
        "week-endings are Sundays: 08-09, 08-16, 08-23, 08-30 all present and "
        "all Sundays")
    comp = comps[0]
    part = cum_at(conf, anchor) - cum_at(conf, LFS)
    days = (anchor - LFS).days
    nowcast = part / comp
    print(f"\n  partial week {LFS} -> {anchor}: {part:.0f} confirmed over "
          f"{days} d")
    print(f"    V2 nowcast for the week ending 2026-09-06: {part:.0f} / "
          f"{comp:.4f} = {nowcast:.1f}   (naive x7/6 = {part*7/days:.1f})")
    weeks = []
    for i in range(6, 0, -1):
        a = cum_at(conf, LFS - dt.timedelta(days=7 * i))
        b = cum_at(conf, LFS - dt.timedelta(days=7 * (i - 1)))
        weeks.append((LFS - dt.timedelta(days=7 * (i - 1)), b - a, "observed"))
    weeks.append((dt.date(2026, 9, 6), nowcast, "V2 nowcast"))
    print("\n  weekly confirmed incidence (Sunday-to-Sunday):")
    for d, v, how in weeks:
        print(f"    week ending {d}: {v:7.1f} ({v/7:5.1f}/day)  [{how}]")
    print(f"    the 09-01 run called 640 -> 563 -> 516 a turn; the nowcast "
          f"week rebounds +{(nowcast/weeks[-2][1]-1)*100:.1f}%")
    return [v for _, v, _ in weeks], nowcast


# ============================================================ 4/5
def ols_log(v):
    xs = list(range(len(v)))
    ys = [math.log(max(x, 1.0)) for x in v]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / \
        sum((x - mx) ** 2 for x in xs)
    return my - b * mx, b


def project(v, nahead=4, damp=0.93, cap=1.45):
    a, b = ols_log(v)
    g = min(math.exp(b), cap)
    cur, gg, out = math.exp(a + b * (len(v) - 1)), g, []
    for _ in range(nahead):
        gg = 1 + (gg - 1) * damp
        cur *= gg
        out.append(cur)
    return g, out


def section4(S, anchor, nowcast):
    print("\n== 4. V3 -- six-point back-test of the +1 source projection ==")
    conf = S["confirmed"]
    BT = [("2026-07-28", dt.date(2026, 7, 25), dt.date(2026, 8, 2), 877),
          ("2026-08-04", dt.date(2026, 8, 2), dt.date(2026, 8, 9), 688),
          ("2026-08-11", dt.date(2026, 8, 8), dt.date(2026, 8, 16), 654),
          ("2026-08-18", dt.date(2026, 8, 15), dt.date(2026, 8, 23), 738),
          ("2026-08-25", dt.date(2026, 8, 20), dt.date(2026, 8, 30), 886),
          ("2026-09-01", dt.date(2026, 8, 30), dt.date(2026, 9, 6), 511)]
    ls = []
    for run, a, b, proj in BT:
        if b <= anchor:
            real, how = cum_at(conf, b) - cum_at(conf, a), "observed"
        else:
            real, how = nowcast, "V2 nowcast"
        ls.append(math.log(proj / real))
        print(f"  {run}  {a} -> {b} ({(b-a).days:2d} d)  proj {proj:5.0f}  "
              f"real {real:6.1f} [{how:11s}]  ratio {proj/real:.3f}")
    g6 = math.exp(sum(ls) / 6)
    g5 = math.exp(sum(ls[:5]) / 5)
    print(f"  geometric mean: six points {g6:.3f}, five points {g5:.3f}")
    print(f"  half-strength factor: six points {g6**-0.5:.3f}, five points "
          f"{g5**-0.5:.3f}")
    print(f"    (the 09-01 run published 0.935 from a five-point mean of "
          f"1.145; re-reading the same five")
    print(f"     windows off the REPAIRED series gives {g5:.3f} -- the small "
          f"difference is the repair, not a")
    print(f"     change of method.  The published factor this week is "
          f"{g6**-0.5:.3f}, from six points.)")
    part = cum_at(conf, anchor) - cum_at(conf, dt.date(2026, 8, 30))
    alt = 511 * 6 / 7 / part
    print(f"  nowcast-free cross-check: truncate the 09-01 window to its six "
          f"observed days")
    print(f"    proj {511*6/7:.0f} vs real {part:.0f} -> ratio {alt:.3f}; "
          f"geometric mean over six {math.exp((sum(ls[:5])+math.log(alt))/6):.3f}")
    chk(g6 < g5, "adding the sixth (under-projected) point shrinks the "
                 "estimated over-projection bias")
    chk(0.85 < alt < 0.95, "the sign of the sixth point does not depend on "
                           "the nowcast")
    return g6 ** -0.5


def section5(weeks, bias_f):
    print("\n== 5. V4 -- parametric-bootstrap ensemble and the Jensen term ==")
    fitw = weeks[-5:]
    a, b = ols_log(fitw)
    fitted = [math.exp(a + b * i) for i in range(5)]
    chi = sum((v - f) ** 2 / f for v, f in zip(fitw, fitted))
    phi = max(1.0, chi / 3)
    g, proj = project(fitw)
    WD = [8, 7, 7, 7]
    pt = [p * bias_f * WD[k] / 7.0 for k, p in enumerate(proj)]
    print(f"  fit window {[round(v) for v in fitw]}  growth {g:.4f} "
          f"({(g-1)*100:+.1f}%/wk)")
    print(f"  fitted {[round(v) for v in fitted]}  Pearson dispersion "
          f"phi = {phi:.2f} (overdispersed vs Poisson)")
    print(f"  point projection, bias-corrected and window-scaled: "
          f"{[round(v) for v in pt]}  total {sum(pt):.0f} over {sum(WD)} d "
          f"= {sum(pt)/sum(WD):.1f}/day")
    rng = random.Random(20260908)
    tot = []
    for _ in range(4000):
        rep = []
        for f in fitted:
            r = f / (phi - 1.0)
            lam = rng.gammavariate(r, phi - 1.0)
            rep.append(max(1.0, rng.gauss(lam, math.sqrt(lam)) if lam > 30
                           else lam))
        _, pr = project(rep)
        tot.append(sum(p * bias_f * WD[k] / 7.0 for k, p in enumerate(pr)))
    tot.sort()
    q = lambda f: tot[int(f * len(tot))]
    print(f"  4,000 NB replicates: mean {sum(tot)/len(tot):.0f}, median "
          f"{q(0.5):.0f}, 90% interval [{q(0.05):.0f}, {q(0.95):.0f}]")
    chk(q(0.05) < sum(pt) < q(0.95),
        "the point projection lies inside the ensemble's 90% interval")
    # size of the concavity correction at a representative hazard
    for lam0 in (0.005, 0.05, 0.5):
        e = sum(1 - math.exp(-lam0 * t / (sum(tot) / len(tot))) for t in tot) \
            / len(tot)
        print(f"    at a mean hazard lambda = {lam0:.3f}: E[1-exp(-lambda)] = "
              f"{e:.6f} vs 1-exp(-E[lambda]) = {1-math.exp(-lam0):.6f}  "
              f"(Jensen {-(1-e/(1-math.exp(-lam0)))*100:+.2f}%)")
    print("  => in THIS probability regime the Jensen correction is a fraction "
          "of a percent, because")
    print("     1-exp(-lambda) ~ lambda for lambda << 1.  The ensemble's value "
          "is the 90% interval it")
    print("     puts on source pressure, not a shift in the central estimate.")


# ============================================================ 6/7
def section6(S, uga):
    print("\n== 6. Calibration inputs ==")
    conf = S["confirmed"]
    anchor = max(conf)
    n_src = cum_at(conf, anchor) - cum_at(conf, dt.date(2026, 5, 14)) + uga["cum"]
    print(f"  route (ii): {n_src:.0f} source confirmed cases "
          f"(DRC {cum_at(conf, anchor):.0f} - 8 at outbreak start + Uganda "
          f"{uga['cum']}), ZERO detected")
    print(f"              neighbour cases.  Jeffreys Gamma(0.5,n) mean "
          f"{0.5/n_src:.3e}/case; 95th pct {1.9207/n_src:.3e};")
    print(f"              Hanley rule-of-three {3/n_src:.3e}")
    print(f"              (last week's denominator was 6,112 -> the mean falls "
          f"{(1-(0.5/n_src)/(0.5/6112))*100:.1f}%)")
    n1 = cum_at(conf, dt.date(2026, 6, 21)) - cum_at(conf, dt.date(2026, 5, 14))
    n2 = cum_at(conf, uga["series_end"]) - cum_at(conf, dt.date(2026, 6, 21))
    print(f"  route (i):  phase 1 (to Uganda's last case 2026-06-21) "
          f"{n1:.0f} DRC source cases -> {uga['imported']} detected")
    print(f"              importations = {uga['imported']/n1:.4e}/case")
    print(f"              phase 2 (2026-06-21 -> {uga['series_end']}, "
          f"post-hardening) {n2:.0f} source cases -> 0 importations,")
    print(f"              Jeffreys mean {0.5/n2:.3e}/case")
    st = (FORECAST_DATE - uga["series_end"]).days
    print(f"  staleness:  the Uganda observation window has been frozen for "
          f"{st} d = tau exactly (tau = 42 d,")
    print(f"              WHO's end-of-outbreak interval).  w_route_i = "
          f"0.5*exp(-{st}/42) = {0.5*math.exp(-st/42):.4f} "
          f"(was 0.217 at 35 d)")
    chk(st == 42, "the staleness discount has reached exactly one tau")
    print("  comparators, NOT blended into kappa:")
    print(f"    2014-16 West Africa realised (uncontrolled): 3/9,936 = "
          f"{3/9936:.3e}/case")
    modern = 3470 + 23 + 12 + 11 + 164 + 66 + 14 + 64
    print(f"    post-2018 African filovirus basket: {modern} source cases "
          f"across eight outbreaks, ZERO detected")
    print(f"    importations into these nine -> Jeffreys mean "
          f"{0.5/modern:.3e}/case")
    chk(modern == 3824, f"modern basket totals 3,824 source cases ({modern})")


def section7():
    print("\n== 7. Uganda evidence (entirely in-repo) ==")
    last, cum, end = None, 0, None
    with open(UGA_CSV) as fh:
        for r in csv.DictReader(fh):
            if int(r["new_confirmed_cases"]) > 0:
                last = dt.date.fromisoformat(r["date"])
            cum = int(r["cumulative_confirmed_cases"])
            end = dt.date.fromisoformat(r["date"])
    snap = list(csv.DictReader(open(UGA_SNAP)))[-1]
    print(f"  cumulative confirmed {cum}; imported {snap['imported_cases']}, "
          f"locally acquired {snap['local_cases']}; deaths "
          f"{snap['cumulative_deaths']}; recoveries {snap['recoveries']}")
    print(f"  last confirmed case {last} -> "
          f"{(FORECAST_DATE-last).days} d before forecast_date; case-free days "
          f"verifiable in-repo {(end-last).days}")
    print(f"  active contacts under follow-up "
          f"{snap['active_contacts_under_follow_up']}; "
          f"{snap['contacts_completed_21_day_follow_up']} of "
          f"{snap['contacts_listed_all_time']} contacts completed 21-day "
          f"follow-up;")
    print(f"  current admissions {snap['current_admissions']}; travellers "
          f"screened {snap['travellers_screened']}; persons tested "
          f"{snap['total_persons_tested']}")
    print(f"  dashboard as-of {snap['date']} -- unchanged for a SIXTH round")
    chk(int(snap["active_contacts_under_follow_up"]) == 0
        and int(snap["current_admissions"]) == 0,
        "zero active contacts and zero admissions -> Uganda contributes no "
        "forward source pressure under either frame")
    R = int(snap["local_cases"]) / int(snap["imported_cases"])
    chk(abs(R - 1 / 3) < 0.01,
        f"realised R_eff for an introduced case under an activated response = "
        f"{snap['local_cases']}/{snap['imported_cases']} = {R:.3f}, which is "
        f"what anchors R in the model (cf. Toth et al. R_c ~ 0.3)")
    return dict(cum=cum, imported=int(snap["imported_cases"]),
                local=int(snap["local_cases"]), series_end=end, last_case=last)


def main():
    S = load()
    anchor = section1(S)
    section2(anchor)
    weeks, nowcast = section3(S, anchor)
    bias_f = section4(S, anchor, nowcast)
    section5(weeks, bias_f)
    uga = section7()
    section6(S, uga)
    print(f"\n== {PASS} checks passed, {FAIL} failed ==")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
