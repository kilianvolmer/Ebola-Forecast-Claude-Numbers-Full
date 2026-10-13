#!/usr/bin/env python3
"""Score this task's previous rounds against what the DRC series has since reported.

For each prior forecast row of type `new`:
  +1 window = (anchor_date, horizon_date];  +2..+4 window = (horizon_date-7, horizon_date].
If the window end is beyond the end of the series, the score is taken over the part of
the window that is reported and the prior quantiles are pro-rated by days.
Only windows whose START is an observed date are scored (otherwise the increment is not
recoverable from the cumulative series without interpolation).
"""
import csv, datetime, glob, os

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
CUTOFF = datetime.date(2026, 10, 13)

obs = {}
with open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")) as f:
    for r in csv.DictReader(f):
        if r["nom"] != "DRC":
            continue
        d = datetime.date.fromisoformat(r["date"])
        if d > CUTOFF:
            continue
        c, k = r["national_cumulative_confirmed_cases"].strip(), r["national_cumulative_confirmed_deaths"].strip()
        if c and k:
            obs[d] = (int(c), int(k))
LAST = max(obs)

QS = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
PCT = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]

print(f"series observed through {LAST}")
summary = []
for path in sorted(glob.glob(os.path.join(ROOT, "forecasts/numbers/*_full.csv"))):
    base = os.path.basename(path)
    lines = []
    with open(path) as f:
        for r in csv.DictReader(f):
            if r.get("country") != "DRC" or r["type"] != "new":
                continue
            ad = datetime.date.fromisoformat(r["anchor_date"])
            hd = datetime.date.fromisoformat(r["horizon_date"])
            ws = ad if r["horizon"] == "+1" else hd - datetime.timedelta(days=7)
            if ws not in obs:
                continue
            nfull = (hd - ws).days
            we = hd if hd in obs else max([d for d in obs if ws < d <= hd], default=None)
            if we is None:
                continue
            nobs = (we - ws).days
            idx = 0 if r["metric"] == "cases" else 1
            actual = obs[we][idx] - obs[ws][idx]
            scale = nobs / nfull
            pairs = [(q, p) for q, p in zip(QS, PCT) if r.get(q) not in (None, "")]
            vals = [float(r[q]) * scale for q, _ in pairs]
            pc = None
            for v, (_, p) in zip(vals, pairs):
                if actual >= v:
                    pc = p
            med = float(r["median"]) * scale
            tag = "COMPLETE" if we == hd else f"partial {nobs}/{nfull}d"
            lines.append((r["metric"], r["horizon"], hd, tag, actual, med, actual/med if med else float('nan'), pc))
            if tag == "COMPLETE":
                summary.append((base, r["metric"], r["horizon"], actual/med if med else float('nan'), pc))
    if lines:
        print(f"\n--- {base}")
        for m, h, hd, tag, a, med, ratio, pc in lines:
            print(f"  {m:>6} {h} {hd} [{tag:>12}] actual={a:>5} median={med:>7.1f} ratio={ratio:>5.2f} ~pctile={pc}")

print("\n=== COMPLETE-WINDOW SCORES ONLY ===")
for base, m, h, ratio, pc in summary:
    print(f"  {base} {m:>6} {h} ratio={ratio:>5.2f} pctile={pc}")
