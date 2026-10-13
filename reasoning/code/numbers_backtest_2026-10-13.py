#!/usr/bin/env python3
"""Rolling-origin backtest of the SHIPPED generator, round 2026-10-13.

Replays numbers_model_2026-10-13.estimate() + .simulate() at a sequence of historical
pseudo forecast dates, each time seeing only the series truncated at that date and
re-deriving the anchor and the four Sunday horizons by the shipped rules, then scores
whatever the series has since reported.

PART A  central-path accuracy vs GROWTH_PERSISTENCE_WEIGHT (deterministic, cheap)
PART B  full predictive distribution under the shipped parameters
PART C  sweep of the width parameters (GROWTH_SD x WIN_SHOCK_SD)
PART D  sweep of LEVEL_LOGSD x REGIME_SHIFT_SD
PART E  RHO_ADJ sweep (death bias)
"""
from __future__ import annotations
import datetime, importlib.util, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("nm", os.path.join(HERE, "numbers_model_2026-10-13.py"))
nm = importlib.util.module_from_spec(spec); spec.loader.exec_module(nm)

CUTOFF = datetime.date(2026, 10, 13)
FULL = nm.load_series(CUTOFF)
FULL_MAP = {d: (c, k) for d, c, k in FULL}
LAST = FULL[-1][0]

ORIGIN_START = datetime.date(2026, 6, 30)   # first Tuesday with >=6 weeks of history
ORIGINS = []
d = ORIGIN_START
while d <= datetime.date(2026, 10, 6):
    ORIGINS.append(d)
    d += datetime.timedelta(days=7)

N_BT = int(os.environ.get("N_BT", "20000"))


def targets(origin):
    """(anchor_date, horizons, list of (i, metric_idx, window_start, window_end, actual))."""
    obs = [r for r in FULL if r[0] <= origin]
    if len(obs) < 30:
        return None
    ad, ac, adh, h = nm.frame(obs, origin)
    tg = []
    for i, hd in enumerate(h):
        ws = ad if i == 0 else h[i - 1]
        if ws not in FULL_MAP or hd not in FULL_MAP:
            continue
        for mi in (0, 1):
            actual = FULL_MAP[hd][mi] - FULL_MAP[ws][mi]
            tg.append((i, mi, ws, hd, actual))
    return obs, ad, h, tg


def central_path(est, ad, h, P):
    """Deterministic central new-case / new-death path (no noise)."""
    T = (h[-1] - ad).days
    mu = []
    s = 0.0
    for k in range(1, T + 1):
        s += P["DAMP"] ** ((k - 1) / 7.0)
        mu.append(est["L0"] * math.exp(est["r0"] * s))
    lag = int(P["DEATH_LAG_DAYS"])
    mu_d = [est["L0"]] * lag + mu[:T - lag] if lag else list(mu)
    b = [(x - ad).days for x in h]
    out = []
    prev = 0
    for bb in b:
        out.append((sum(mu[prev:bb]), est["rho"] * sum(mu_d[prev:bb])))
        prev = bb
    return out


def part_a():
    print("=" * 78)
    print("PART A -- central-path accuracy vs GROWTH_PERSISTENCE_WEIGHT")
    print("=" * 78)
    print(f"{'w':>5} {'n_c':>4} {'bias_c':>8} {'MAE_c':>7} {'b+3/4_c':>8} | "
          f"{'n_d':>4} {'bias_d':>8} {'MAE_d':>7} {'b+3/4_d':>8}")
    rows = {}
    for w in (0.0, 0.15, 0.30, 0.45, 0.60, 0.75, 1.0):
        P = dict(nm.PARAMS); P["GROWTH_PERSISTENCE_WEIGHT"] = w
        acc = {0: [], 1: []}; late = {0: [], 1: []}
        for o in ORIGINS:
            t = targets(o)
            if not t:
                continue
            obs, ad, h, tg = t
            est = nm.estimate(obs, ad, P)
            cp = central_path(est, ad, h, P)
            for i, mi, ws, hd, actual in tg:
                pred = cp[i][mi]
                if pred <= 0 or actual <= 0:
                    continue
                e = math.log(actual / pred)
                acc[mi].append(e)
                if i >= 2:
                    late[mi].append(e)
        rows[w] = (float(np.mean(acc[0])), float(np.mean(acc[1])))
        print(f"{w:>5.2f} {len(acc[0]):>4} {np.mean(acc[0]):>+8.3f} {np.mean(np.abs(acc[0])):>7.3f} "
              f"{np.mean(late[0]):>+8.3f} | {len(acc[1]):>4} {np.mean(acc[1]):>+8.3f} "
              f"{np.mean(np.abs(acc[1])):>7.3f} {np.mean(late[1]):>+8.3f}")
    return rows


def score_dist(P, n=None, label="", verbose=True, seed_base=7000):
    n = n or N_BT
    rec = {0: [], 1: []}
    per = {(i, mi): [] for i in range(4) for mi in (0, 1)}
    for oi, o in enumerate(ORIGINS):
        t = targets(o)
        if not t:
            continue
        obs, ad, h, tg = t
        est = nm.estimate(obs, ad, P)
        sim = nm.simulate(est, ad, h, P, n_paths=n, seed=seed_base + oi)
        arr = {0: sim["new_c"], 1: sim["new_d"]}
        for i, mi, ws, hd, actual in tg:
            x = arr[mi][:, i]
            med = float(np.median(x))
            if med <= 0 or actual <= 0:
                continue
            pit = float(np.mean(x < actual) + 0.5 * np.mean(x == actual))
            lo50, hi50 = np.percentile(x, [25, 75])
            lo90, hi90 = np.percentile(x, [5, 95])
            r = dict(err=math.log(actual / med), pit=pit,
                     c50=int(lo50 <= actual <= hi50), c90=int(lo90 <= actual <= hi90))
            rec[mi].append(r); per[(i, mi)].append(r)
    out = {}
    for mi, lab in ((0, "cases"), (1, "deaths")):
        R = rec[mi]
        out[lab] = dict(n=len(R), bias=float(np.mean([r["err"] for r in R])),
                        mae=float(np.mean([abs(r["err"]) for r in R])),
                        cov50=float(np.mean([r["c50"] for r in R])),
                        cov90=float(np.mean([r["c90"] for r in R])))
    if verbose:
        print(f"\n{label}")
        for lab in ("cases", "deaths"):
            s = out[lab]
            print(f"  {lab:>6}: n={s['n']:>3} bias={s['bias']:+.3f} MAE={s['mae']:.3f} "
                  f"cov50={s['cov50']:.2f} cov90={s['cov90']:.2f}")
        for mi, lab in ((0, "cases"), (1, "deaths")):
            parts = []
            for i in range(4):
                R = per[(i, mi)]
                if R:
                    parts.append(f"+{i+1}:n={len(R)},b={np.mean([r['err'] for r in R]):+.2f},"
                                 f"c50={np.mean([r['c50'] for r in R]):.2f},"
                                 f"c90={np.mean([r['c90'] for r in R]):.2f}")
            print(f"    {lab:>6} per-horizon: " + " | ".join(parts))
        for mi, lab in ((0, "cases"), (1, "deaths")):
            pits = [r["pit"] for r in rec[mi]]
            dec = np.histogram(pits, bins=np.linspace(0, 1, 11))[0]
            print(f"    {lab:>6} PIT deciles: {list(dec)}")
    return out, rec, per


if __name__ == "__main__":
    print(f"origins: {len(ORIGINS)}  {ORIGINS[0]} .. {ORIGINS[-1]}   series through {LAST}")
    part_a()

    print()
    print("=" * 78)
    print("PART B -- shipped parameters, full predictive distribution")
    print("=" * 78)
    score_dist(dict(nm.PARAMS), label="SHIPPED")

    print()
    print("=" * 78)
    print("PART C -- width sweep: GROWTH_SD x WIN_SHOCK_SD")
    print("=" * 78)
    print(f"{'gSD':>7} {'wSD':>6} | {'c_bias':>7} {'c50':>5} {'c90':>5} | {'d_bias':>7} {'d50':>5} {'d90':>5}")
    for g in (0.012, 0.017, 0.022):
        for w in (0.070, 0.100, 0.130):
            P = dict(nm.PARAMS); P["GROWTH_SD"] = g; P["WIN_SHOCK_SD"] = w
            o, _, _ = score_dist(P, n=8000, verbose=False)
            print(f"{g:>7.3f} {w:>6.3f} | {o['cases']['bias']:>+7.3f} {o['cases']['cov50']:>5.2f} "
                  f"{o['cases']['cov90']:>5.2f} | {o['deaths']['bias']:>+7.3f} "
                  f"{o['deaths']['cov50']:>5.2f} {o['deaths']['cov90']:>5.2f}")

    print()
    print("=" * 78)
    print("PART D -- LEVEL_LOGSD x REGIME_SHIFT_SD")
    print("=" * 78)
    print(f"{'lSD':>7} {'rSD':>6} | {'c50':>5} {'c90':>5} | {'d50':>5} {'d90':>5}")
    for l in (0.050, 0.075, 0.100):
        for rr in (0.030, 0.050, 0.070):
            P = dict(nm.PARAMS); P["LEVEL_LOGSD"] = l; P["REGIME_SHIFT_SD"] = rr
            o, _, _ = score_dist(P, n=8000, verbose=False)
            print(f"{l:>7.3f} {rr:>6.3f} | {o['cases']['cov50']:>5.2f} {o['cases']['cov90']:>5.2f} "
                  f"| {o['deaths']['cov50']:>5.2f} {o['deaths']['cov90']:>5.2f}")

    print()
    print("=" * 78)
    print("PART E -- RHO_ADJ sweep (death bias only)")
    print("=" * 78)
    for ra in (0.96, 0.98, 0.995, 1.01):
        P = dict(nm.PARAMS); P["RHO_ADJ"] = ra
        o, _, _ = score_dist(P, n=8000, verbose=False)
        print(f"  RHO_ADJ={ra:.3f}  death bias={o['deaths']['bias']:+.3f}  "
              f"cov50={o['deaths']['cov50']:.2f} cov90={o['deaths']['cov90']:.2f}  "
              f"(case bias {o['cases']['bias']:+.3f})")
