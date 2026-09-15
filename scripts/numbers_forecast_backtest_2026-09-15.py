#!/usr/bin/env python3
"""Back-test every prior forecasts/numbers/*_full.csv against the realised
DRC series now in data/processed/ (linear interpolation of the reported
cumulative ledger onto the horizon date; horizons beyond the data head skipped).
"""
import csv, glob, os, datetime as dt
ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
D = lambda s: dt.date.fromisoformat(s)

def load(col):
    out = []
    with open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")) as f:
        for r in csv.DictReader(f):
            v = (r.get(col) or "").strip()
            if r.get("date") and v:
                out.append((D(r["date"]), int(v)))
    return sorted(out)

sC = load("national_cumulative_confirmed_cases")
sD = load("national_cumulative_confirmed_deaths")

def interp(s, t):
    if t < s[0][0] or t > s[-1][0]:
        return None
    for (d0,v0),(d1,v1) in zip(s, s[1:]):
        if d0 <= t <= d1:
            return v0 if d1==d0 else v0 + (v1-v0)*((t-d0).days/(d1-d0).days)
    return None

print(f"{'fdate':>10} {'metric':>6} {'h':>3} {'hdate':>10} {'median':>8} {'actual':>8} {'err%':>8} {'in50':>5} {'in90':>5}")
tot = {}
for p in sorted(glob.glob(os.path.join(ROOT, "forecasts/numbers/*_full.csv"))):
    with open(p) as f:
        for r in csv.DictReader(f):
            if r["country"] != "DRC" or r["type"] != "cumulative":
                continue
            s = sC if r["metric"]=="cases" else sD
            a = interp(s, D(r["horizon_date"]))
            if a is None: continue
            m = float(r["median"]); lo50=float(r["lo50"]); hi50=float(r["hi50"]); lo90=float(r["lo90"]); hi90=float(r["hi90"])
            # score the INCREMENT (anchor-relative), which is what the model actually predicts
            anc = interp(s, D(r["anchor_date"]))
            im = m-anc; ia = a-anc
            err = (im-ia)/ia*100 if ia else float('nan')
            i50 = lo50<=a<=hi50; i90 = lo90<=a<=hi90
            print(f"{r['forecast_date']:>10} {r['metric']:>6} {r['horizon']:>3} {r['horizon_date']:>10} "
                  f"{m:>8.0f} {a:>8.1f} {err:>+8.1f} {str(i50):>5} {str(i90):>5}")
            k=(r['metric'], r['horizon'])
            tot.setdefault(k, []).append((err, i50, i90))

print("\n--- by metric x horizon: mean signed increment error %, 50%/90% coverage ---")
for k in sorted(tot):
    v = tot[k]
    me = sum(x[0] for x in v)/len(v)
    print(f"  {k}: n={len(v):2d} mean_err={me:+7.1f}%  cov50={sum(x[1] for x in v)/len(v):.2f} cov90={sum(x[2] for x in v)/len(v):.2f}")
print("\n--- overall ---")
allv=[x for v in tot.values() for x in v]
print(f"  n={len(allv)} mean_err={sum(x[0] for x in allv)/len(allv):+.1f}%  cov50={sum(x[1] for x in allv)/len(allv):.2f} cov90={sum(x[2] for x in allv)/len(allv):.2f}")

# --- partial-window score of the most recent round, whose +1 horizon is past the ledger head ---
print("\n--- partial-window check of rounds whose +1 horizon post-dates the ledger head ---")
head = sC[-1][0]
for p in sorted(glob.glob(os.path.join(ROOT, "forecasts/numbers/*_full.csv"))):
    with open(p) as f:
        rr = [r for r in csv.DictReader(f)
              if r["country"] == "DRC" and r["type"] == "cumulative" and r["horizon"] == "+1"]
    for r in rr:
        hd = D(r["horizon_date"])
        if hd <= head:
            continue
        s = sC if r["metric"] == "cases" else sD
        anc = interp(s, D(r["anchor_date"]))
        if anc is None:
            continue
        nfull = (hd - D(r["anchor_date"])).days
        npart = (head - D(r["anchor_date"])).days
        if npart <= 0:                            # this round's own anchor is the ledger head
            continue
        realised = dict(s)[head] - anc
        pred = float(r["median"]) - anc
        pred_part = pred * npart / nfull          # flat pro-rata over the window
        print(f"  {r['forecast_date']} {r['metric']:>6} +1 ({hd}, {nfull} d): median increment {pred:.0f}; "
              f"realised {npart}/{nfull} days = {realised:.0f} vs pro-rata {pred_part:.0f} "
              f"({(realised-pred_part)/pred_part*100:+.1f}%)  "
              f"[50% {r['lo50']}-{r['hi50']}, 90% {r['lo90']}-{r['hi90']} on the cumulative]")
