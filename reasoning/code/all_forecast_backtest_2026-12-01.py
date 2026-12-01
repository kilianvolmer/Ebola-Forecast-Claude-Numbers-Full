#!/usr/bin/env python3
"""
Backtest / diagnostics pass for the combined DRC BDBV forecast of 2026-12-01.

Scores the 2026-11-24 round's +1 block (now fully observed), classifies the outturn
into that round's OWN turning-point regimes, prints the full published +1 record,
and runs this round's extra robustness checks (alternative weekly alignments,
extra level-blend candidates, flat-bin phase behaviour, isolation-pool dynamics,
spillover non-event).

Reads only in-repo files.  Pure stdlib.
Run:  python3 -I reasoning/code/all_forecast_backtest_2026-12-01.py
"""
import csv, json, math, os, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
CUTOFF = dt.date(2026, 12, 1)
D = lambda s: dt.date(*map(int, s.split("-")))

cum = {"cases": {}, "deaths": {}, "iso": {}, "rec": {}}
with open(SERIES) as fh:
    for r in csv.DictReader(fh):
        d = D(r["date"])
        if d > CUTOFF:
            continue
        for key, col in (("cases", "national_cumulative_confirmed_cases"),
                         ("deaths", "national_cumulative_confirmed_deaths"),
                         ("iso", "national_suspected_cases_in_isolation"),
                         ("rec", "national_cumulative_recovered_cases")):
            v = r.get(col, "")
            if v not in (None, ""):
                cum[key][d] = int(v)

anchor_date = max(set(cum["cases"]) | set(cum["deaths"]))
anchor = {"cases": cum["cases"][anchor_date], "deaths": cum["deaths"][anchor_date]}

def interp(metric, d):
    s = cum[metric]
    if d in s:
        return float(s[d])
    b = [x for x in s if x < d]; a = [x for x in s if x > d]
    if not b or not a:
        return None
    lo, hi = max(b), min(a)
    return s[lo] + (d - lo).days / (hi - lo).days * (s[hi] - s[lo])

def wk(metric, end, n=7):
    hi, lo = interp(metric, end), interp(metric, end - dt.timedelta(days=n))
    return None if hi is None or lo is None else hi - lo

def growth(vals):
    g, n = {}, len(vals)
    g["r7_7"] = vals[-1] / vals[-2]
    g["r14_14"] = math.sqrt((vals[-1] + vals[-2]) / (vals[-3] + vals[-4]))
    g["r21_21"] = (sum(vals[-3:]) / sum(vals[-6:-3])) ** (1 / 3)
    g["r28_28"] = (sum(vals[-4:]) / sum(vals[-8:-4])) ** (1 / 4)
    pi = max(range(n), key=lambda i: vals[i])
    if n - 1 - pi >= 2:
        g["postpeak"] = (vals[-1] / vals[pi]) ** (1 / (n - 1 - pi))
    for w in (4, 6):
        ys = [math.log(v) for v in vals[-w:]]; xs = list(range(w))
        mx, my = sum(xs) / w, sum(ys) / w
        g[f"reg{w}"] = math.exp(sum((x - mx) * (y - my) for x, y in zip(xs, ys))
                                / sum((x - mx) ** 2 for x in xs))
    vs = list(g.values())
    g["mean"] = sum(vs) / len(vs); g["n_above_1"] = sum(1 for v in vs if v > 1)
    return g

print("=" * 78)
print(f"anchor {anchor_date} ({anchor_date.strftime('%A')})  cases {anchor['cases']}  deaths {anchor['deaths']}")

# ---------------------------------------------------------------- (1) score 2026-11-24 round
print("\n(1) 2026-11-24 round, +1 block 2026-11-21..2026-11-29 (9 days), NOW FULLY OBSERVED")
P_ANCHOR, P_H1 = dt.date(2026, 11, 20), dt.date(2026, 11, 29)
prior = {}
with open(os.path.join(ROOT, "forecasts/all/numbers/2026-11-24_full.csv")) as fh:
    for r in csv.DictReader(fh):
        if r["type"] == "new" and r["horizon"] == "+1":
            prior[r["metric"]] = r
for m in ("cases", "deaths"):
    obs = interp(m, P_H1) - interp(m, P_ANCHOR)
    med, lo, hi = (float(prior[m][k]) for k in ("median", "lo90", "hi90"))
    sd = (math.log(hi) - math.log(lo)) / 3.28971
    print(f"  {m:6s} observed {obs:6.0f}  median {med:6.0f}  log-err {math.log(obs/med):+.4f}"
          f"  log-sd {sd:.4f}  z {math.log(obs/med)/sd:+.3f}  inside90 {lo<=obs<=hi}"
          f"  [{lo:.0f},{hi:.0f}]")

# that round's OWN turning-point bars (branch A, its published constants)
print("\n  realised regime under the 2026-11-24 round's own branch-A rules:")
PRIOR_L0 = {"cases": 449.58, "deaths": 240.53}
PRIOR_G = {"cases": 0.97322, "deaths": 0.99660}
PRIOR_EXP = {"cases": 1.28468, "deaths": 1.27846}     # 9-day DOW exposure, that round's profile
P_, b_, u_ = math.log(1.075), 0.090, 0.040
for m in ("cases", "deaths"):
    obs = interp(m, P_H1) - interp(m, P_ANCHOR)
    W = obs / PRIOR_EXP[m]
    c = math.log(W / PRIOR_L0[m]); mk = math.log(PRIOR_G[m])
    reg = ("reacceleration" if c > P_ else
           "peak_decline" if c <= mk - b_ else
           "continued_trend" if c <= min(mk + u_, P_) else "plateau")
    tp = {}
    with open(os.path.join(ROOT, "forecasts/all/turning_points/2026-11-24_full.csv")) as fh:
        for r in csv.DictReader(fh):
            if r["metric"] == m and r["horizon"] == "+1":
                tp[r["event"]] = float(r["probability"])
    print(f"  {m:6s} W={W:7.2f}  c={c:+.5f}  m={mk:+.5f}  -> {reg:16s}"
          f"  (that round published p={tp[reg]:.2f}; ranks: "
          + ", ".join(f"{k}={v:.2f}" for k, v in sorted(
              ((k, v) for k, v in tp.items() if k != 'any_substantial_change'),
              key=lambda x: -x[1])) + ")")

# ---------------------------------------------------------------- (2) full published +1 record
print("\n(2) full published +1 record (all rounds whose +1 horizon is observed)")
rec = []
ndir = os.path.join(ROOT, "forecasts/all/numbers")
for fn in sorted(os.listdir(ndir)):
    if not fn.endswith("_full.csv"):
        continue
    rr = {}
    with open(os.path.join(ndir, fn)) as fh:
        for r in csv.DictReader(fh):
            if r.get("country", "DRC") == "DRC" and r["type"] == "new" and r["horizon"] == "+1":
                rr[r["metric"]] = r
    if not rr:
        continue
    a, h = D(list(rr.values())[0]["anchor_date"]), D(list(rr.values())[0]["horizon_date"])
    if h > anchor_date:
        continue
    row = {"round": fn.split("_")[0], "anchor": str(a), "h1": str(h)}
    for m, r in rr.items():
        obs = interp(m, h) - interp(m, a)
        med, lo, hi = float(r["median"]), float(r["lo90"]), float(r["hi90"])
        sd = (math.log(hi) - math.log(lo)) / 3.28971
        row[m] = dict(obs=obs, med=med, e=math.log(obs / med), sd=sd,
                      z=math.log(obs / med) / sd, inside=lo <= obs <= hi)
    rec.append(row)
print(f"  {'round':11s} {'cases obs/med':>16s} {'e':>8s} {'z':>7s}   {'deaths obs/med':>16s} {'e':>8s} {'z':>7s}")
for r in rec:
    print(f"  {r['round']:11s} {r['cases']['obs']:7.0f}/{r['cases']['med']:<7.0f}"
          f" {r['cases']['e']:+8.4f} {r['cases']['z']:+7.3f}   "
          f"{r['deaths']['obs']:7.0f}/{r['deaths']['med']:<7.0f}"
          f" {r['deaths']['e']:+8.4f} {r['deaths']['z']:+7.3f}")
for m in ("cases", "deaths"):
    zs = [r[m]["z"] for r in rec]; es = [r[m]["e"] for r in rec]
    cov = sum(1 for r in rec if r[m]["inside"])
    print(f"  {m:6s}: n={len(zs)}  mean e={sum(es)/len(es):+.4f}  RMS e={math.sqrt(sum(e*e for e in es)/len(es)):.4f}"
          f"  RMS z={math.sqrt(sum(z*z for z in zs)/len(zs)):.4f}  cov90={cov}/{len(zs)}"
          f"  RMSz(last8)={math.sqrt(sum(z*z for z in zs[-8:])/8):.4f}"
          f"  RMSz(last5)={math.sqrt(sum(z*z for z in zs[-5:])/5):.4f}"
          f"  mean e(last5)={sum(es[-5:])/5:+.4f}")

# ---------------------------------------------------------------- (3) alignment robustness
print("\n(3) alignment robustness: the anchor is a Sunday, so the model alignment IS Mon-Sun.")
for name, end in (("Mon-Sun (= model)", anchor_date),
                  ("Sun-Sat (end Sat 11-28)", anchor_date - dt.timedelta(days=1)),
                  ("Sat-Fri (end Fri 11-27)", anchor_date - dt.timedelta(days=2)),
                  ("Thu-Wed (end Wed 11-25)", anchor_date - dt.timedelta(days=4))):
    out = {}
    for m in ("cases", "deaths"):
        vals = [wk(m, end - dt.timedelta(days=7 * i)) for i in range(14)][::-1]
        if any(v is None for v in vals):
            continue
        g = growth(vals)
        out[m] = (g["mean"], g["n_above_1"], vals[-1])
    print(f"  {name:26s} cases g={out['cases'][0]:.5f} (n>1 {out['cases'][1]}/7, last wk {out['cases'][2]:.1f})"
          f"   deaths g={out['deaths'][0]:.5f} (n>1 {out['deaths'][1]}/7, last wk {out['deaths'][2]:.1f})")

# ---------------------------------------------------------------- (4) extra level-blend candidates
print("\n(4) level-blend candidates, post-peak origins only (bias / RMS of log error)")
PEAK = dt.date(2026, 8, 16)
def blend_err(metric, w, k):
    errs = []
    o = min(cum["cases"]) + dt.timedelta(days=40)
    while o + dt.timedelta(days=7 * k) <= anchor_date:
        if o >= PEAK:
            m7, p7 = wk(metric, o), wk(metric, o - dt.timedelta(days=7))
            c0 = interp(metric, o); c14 = interp(metric, o - dt.timedelta(days=14))
            c28 = interp(metric, o - dt.timedelta(days=28)); fut = wk(metric, o + dt.timedelta(days=7 * k))
            if None not in (m7, p7, c0, c14, c28, fut) and fut > 0:
                b0 = w[0]*m7 + w[1]*p7 + w[2]*(c0-c14)/2 + w[3]*(c0-c28)/4
                if b0 > 0:
                    errs.append(math.log(fut / b0))
        o += dt.timedelta(days=1)
    return sum(errs)/len(errs), math.sqrt(sum(e*e for e in errs)/len(errs)), len(errs)
CANDS = {"0.50/0.15/0.13/0.22": (.50,.15,.13,.22), "0.55/0.13/0.12/0.20": (.55,.13,.12,.20),
         "0.58/0.13/0.11/0.18": (.58,.13,.11,.18), "0.60/0.13/0.10/0.17": (.60,.13,.10,.17),
         "0.70/0.10/0.05/0.15": (.70,.10,.05,.15), "m7 only": (1,0,0,0), "m28 only": (0,0,0,1)}
for nm, w in CANDS.items():
    s = []
    for m in ("cases", "deaths"):
        for k in (1, 4):
            b, r, n = blend_err(m, w, k)
            s.append(f"{m[0]}k{k} {b:+.4f}/{r:.4f}")
    print(f"  {nm:21s} " + "  ".join(s))

# ---------------------------------------------------------------- (5) isolation pool dynamics
print("\n(5) suspect-isolation pool: level, weekly mean, confirmations per isolation-day")
for i in range(7, -1, -1):
    e = anchor_date - dt.timedelta(days=7 * i)
    vals = [cum["iso"][e - dt.timedelta(days=j)] for j in range(7) if e - dt.timedelta(days=j) in cum["iso"]]
    c = wk("cases", e); d = wk("deaths", e); rc = wk("rec", e)
    mn = sum(vals)/len(vals) if vals else float("nan")
    print(f"  w/e {e}  cases {c:5.0f}  deaths {d:5.0f}  D/C {d/c:.4f}  iso_mean {mn:7.1f} (n={len(vals)})"
          f"  conf/iso-day {c/(mn*7):.4f}  rec {rc:4.0f}  res {d+rc:4.0f}  dshare {d/(d+rc):.3f}")
print("  daily isolation census, last 21 days:")
ds = sorted(x for x in cum["iso"] if x > anchor_date - dt.timedelta(days=21))
print("   " + "  ".join(f"{d.strftime('%m-%d')}:{cum['iso'][d]}" for d in ds))

# ---------------------------------------------------------------- (6) daily increments, last 3 weeks
print("\n(6) daily confirmed increments, last 21 days (cases / deaths)")
ds = sorted(cum["cases"])
for d in ds:
    if d > anchor_date - dt.timedelta(days=21) and d - dt.timedelta(days=1) in cum["cases"]:
        print(f"   {d} ({d.strftime('%a')})  +{cum['cases'][d]-cum['cases'][d-dt.timedelta(days=1)]:3d}"
              f"  +{cum['deaths'][d]-cum['deaths'][d-dt.timedelta(days=1)]:3d}")

# ---------------------------------------------------------------- (7) spillover non-event
print("\n(7) spillover: Uganda series")
ug = []
with open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_cases.csv")) as fh:
    for r in csv.DictReader(fh):
        ug.append((D(r["date"]), int(r["new_confirmed_cases"]), int(r["cumulative_confirmed_cases"])))
last_new = max(d for d, n, _ in ug if n > 0)
print(f"  event days {sum(1 for _,n,_ in ug if n>0)}  last new case {last_new}  cumulative {ug[-1][2]}"
      f"  series ends {ug[-1][0]}")
print(f"  DRC confirmed cases at {last_new}: {interp('cases', last_new):.0f};"
      f"  since then: {anchor['cases'] - interp('cases', last_new):.0f} with ZERO neighbour events")
prev = os.path.join(ROOT, "forecasts/all/spread/2026-11-24_full.csv")
with open(prev) as fh:
    for r in csv.DictReader(fh):
        if r["neighbour_country"] == "ANY_NEIGHBOUR" and r["event"] == "imported_case" and r["horizon"] == "+1":
            print(f"  2026-11-24 round put P(ANY imported by 2026-11-29) = {r['probability']}; outcome: no event")

print("\n" + "=" * 78)
