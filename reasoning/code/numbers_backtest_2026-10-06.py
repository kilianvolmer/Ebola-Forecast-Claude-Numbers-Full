#!/usr/bin/env python3
"""
Rolling-origin backtest for the 2026-10-06 numbers forecast.

PART A -- deterministic sweep: scores the CENTRAL path (median) of candidate
          level / growth / damping specifications at historical anchors.
PART B -- full simulation: scores bias, 50%/90% coverage and PIT of the
          shipped predictive distribution at the same anchors.

Replay rule (identical to the live round): for each pseudo forecast_date FD,
the series is truncated at FD, anchor = latest reported date <= FD, horizons =
the first four Sundays strictly after FD, `new` at +1 spans anchor->+1 and at
+2..+4 spans 7 days.  Only horizons whose outcome is in the series are scored.
"""
import importlib.util, json, math, os, sys
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "nf", os.path.join(HERE, "numbers_forecast_2026-10-06.py"))
nf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nf)

FULL_C, FULL_D = nf.load_series(date(2026, 12, 31))
LAST = max(FULL_C)

# pseudo forecast dates: every Tuesday of the outbreak with enough history
FDS = []
t = date(2026, 6, 30)
while t <= date(2026, 9, 29):
    FDS.append(t)
    t += timedelta(days=7)


def truncate(fd):
    c = {k: v for k, v in FULL_C.items() if k <= fd}
    d = {k: v for k, v in FULL_D.items() if k <= fd}
    return c, d


def observed(series, anchor, horizons):
    """(new, cumulative) actuals per horizon, or None where not yet reported."""
    out = []
    prev = anchor
    for h in horizons:
        if h in series and prev in series:
            out.append((series[h] - series[prev], series[h]))
        else:
            out.append(None)
        prev = h
    return out


# ---------------------------------------------------------------- PART A --
def central_path(cases, deaths, anchor, horizons, P):
    """Deterministic median path: window sums of the damped-trend intensity."""
    L0, r0 = nf.central(cases, anchor, P)
    rho = nf.central_rho(cases, deaths, anchor, P)
    H = (horizons[-1] - anchor).days
    mu, logm = [0.0] * (H + 1), math.log(L0)
    for t in range(1, H + 1):
        logm += r0 * P["DAMP"] ** ((t - 1) / 7.0)
        mu[t] = math.exp(logm)
    mu0 = L0
    lag = P["DEATH_LAG_DAYS"]
    out, prev = [], 0
    for h in horizons:
        k = (h - anchor).days
        S = sum(mu[t] for t in range(prev + 1, k + 1))
        Sl = sum((mu0 if t - lag <= 0 else mu[t - lag])
                 for t in range(prev + 1, k + 1))
        out.append((S, rho * Sl))
        prev = k
    return out, L0, r0, rho


def sweep():
    LEVELS = {
        "L_naive7": [(7, 1.00)],
        "L_recent": [(7, 0.60), (10, 0.25), (14, 0.15)],
        "L_base":   [(7, 0.40), (10, 0.25), (14, 0.20), (21, 0.15)],
        "L_broad":  [(7, 0.30), (10, 0.20), (14, 0.25), (21, 0.25)],
    }
    GROWTHS = {
        "G_flat":   [(28, 0.0001)],          # r0 ~ fit but weight irrelevant
        "G_short":  [(14, 0.35), (21, 0.30), (28, 0.20), (42, 0.15)],
        "G_base":   [(14, 0.20), (21, 0.25), (28, 0.30), (56, 0.25)],
        "G_long":   [(21, 0.30), (28, 0.35), (56, 0.35)],
    }
    DAMPS = [0.80, 0.90, 1.00]
    print("=" * 96)
    print("PART A -- deterministic central-path sweep "
          "(mean log(obs/pred), mean |log|, by metric)")
    print("=" * 96)
    print(f"{'level':>9} {'growth':>9} {'damp':>5} | "
          f"{'nC':>3} {'biasC':>7} {'maeC':>6} | {'nD':>3} {'biasD':>7} {'maeD':>6} "
          f"| {'bias+34C':>8}")
    best = []
    for ln, lw in LEVELS.items():
        for gn, gw in GROWTHS.items():
            for dmp in DAMPS:
                if gn == "G_flat" and dmp != 1.00:
                    continue
                P = dict(nf.P)
                P["LEVEL_WINDOW_WEIGHTS"] = lw
                P["DAMP"] = dmp
                if gn == "G_flat":
                    P["GROWTH_WINDOW_WEIGHTS"] = [(28, 1.0)]
                    P["_FLAT"] = True
                else:
                    P["GROWTH_WINDOW_WEIGHTS"] = gw
                lc, ld, late = [], [], []
                for fd in FDS:
                    c, d = truncate(fd)
                    a, _, _ = nf.derive_anchor(c, d)
                    hs = nf.next_sundays(fd, 4)
                    if gn == "G_flat":
                        Pz = dict(P)
                        Pz["GROWTH_WINDOW_WEIGHTS"] = [(28, 1.0)]
                        pred, L0, r0, rho = central_path(c, d, a, hs, Pz)
                        # force r0 = 0 (pure persistence of the level)
                        pred = []
                        prev = 0
                        for h in hs:
                            k = (h - a).days
                            pred.append((L0 * (k - prev), rho * L0 * (k - prev)))
                            prev = k
                    else:
                        pred, L0, r0, rho = central_path(c, d, a, hs, P)
                    oc = observed(FULL_C, a, hs)
                    od = observed(FULL_D, a, hs)
                    for i in range(4):
                        if oc[i] and oc[i][0] > 0 and pred[i][0] > 0:
                            lr = math.log(oc[i][0] / pred[i][0])
                            lc.append(lr)
                            if i >= 2:
                                late.append(lr)
                        if od[i] and od[i][0] > 0 and pred[i][1] > 0:
                            ld.append(math.log(od[i][0] / pred[i][1]))
                bc = sum(lc) / len(lc); mc = sum(abs(x) for x in lc) / len(lc)
                bd = sum(ld) / len(ld); md = sum(abs(x) for x in ld) / len(ld)
                bl = sum(late) / len(late)
                print(f"{ln:>9} {gn:>9} {dmp:>5.2f} | {len(lc):>3} {bc:>+7.4f} "
                      f"{mc:>6.4f} | {len(ld):>3} {bd:>+7.4f} {md:>6.4f} | {bl:>+8.4f}")
                best.append((mc + md, ln, gn, dmp, bc, bd, mc, md))
    best.sort()
    print("\nbest 8 by maeC+maeD:")
    for b in best[:8]:
        print(f"  {b[1]:>9} {b[2]:>9} damp {b[3]:.2f}  maeC {b[6]:.4f} maeD {b[7]:.4f} "
              f"biasC {b[4]:+.4f} biasD {b[5]:+.4f}")
    return best


# ---------------------------------------------------------------- PART B --
QS = [q for _, q in nf.QLEVELS]


def score_sim(P, ndraws=20000, label="", verbose=True):
    rowsC, rowsD = [], []
    per_h = {m: {i: [] for i in range(4)} for m in ("c", "d")}
    for fd in FDS:
        c, d = truncate(fd)
        a, ac, ad = nf.derive_anchor(c, d)
        hs = nf.next_sundays(fd, 4)
        nc, nd, cc, cd, _ = nf.simulate(c, d, a, hs, P, ndraws=ndraws,
                                        seed=20261006 + fd.toordinal())
        oc = observed(FULL_C, a, hs)
        od = observed(FULL_D, a, hs)
        for i in range(4):
            for obs, samp, bag, key in ((oc[i], nc[i], rowsC, "c"),
                                        (od[i], nd[i], rowsD, "d")):
                if obs is None or obs[0] <= 0:
                    continue
                q = nf.quantiles(samp, QS)
                med = q[9]
                if med <= 0:
                    continue
                s = sorted(samp)
                pit = sum(1 for v in s if v < obs[0]) / len(s)
                rec = dict(fd=str(fd), h=i + 1, obs=obs[0], med=med,
                           lr=math.log(obs[0] / med),
                           c50=q[4] <= obs[0] <= q[14],
                           c90=q[0] <= obs[0] <= q[18], pit=pit)
                bag.append(rec)
                per_h[key][i].append(rec)
    def summ(rows):
        n = len(rows)
        if n == 0:
            return "n=0"
        b = sum(r["lr"] for r in rows) / n
        m = sum(abs(r["lr"]) for r in rows) / n
        c50 = sum(r["c50"] for r in rows) / n
        c90 = sum(r["c90"] for r in rows) / n
        return (f"n={n:>3} bias {b:+.4f} mae {m:.4f} cov50 {c50:.2f} cov90 {c90:.2f}")
    if verbose:
        print(f"--- {label} ---")
        print(f"  cases  all: {summ(rowsC)}")
        print(f"  deaths all: {summ(rowsD)}")
        for i in range(4):
            print(f"    +{i+1} cases  {summ(per_h['c'][i])}")
        for i in range(4):
            print(f"    +{i+1} deaths {summ(per_h['d'][i])}")
        # recent regime only (daily reporting since 2026-08-06)
        rc = [r for r in rowsC if r["fd"] >= "2026-08-11"]
        rd = [r for r in rowsD if r["fd"] >= "2026-08-11"]
        print(f"  cases  2026-08-11+: {summ(rc)}")
        print(f"  deaths 2026-08-11+: {summ(rd)}")
        pits = [0] * 10
        for r in rowsC:
            pits[min(9, int(r["pit"] * 10))] += 1
        print(f"  cases PIT deciles {pits}")
        pits = [0] * 10
        for r in rowsD:
            pits[min(9, int(r["pit"] * 10))] += 1
        print(f"  deaths PIT deciles {pits}")
    return rowsC, rowsD


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "A"
    if mode == "A":
        sweep()
    else:
        import copy
        base = dict(nf.P)
        variants = []
        if mode == "B":
            variants = [("shipped", {})]
        elif mode == "C":
            for gsd in (0.009, 0.012, 0.015):
                for rw in (0.010, 0.0145, 0.019):
                    variants.append((f"gsd{gsd} rw{rw}",
                                     {"GROWTH_SD": gsd, "RW_SD": rw}))
        elif mode == "H":
            variants = [
                ("A gsd.017 wsh.100 lsd.075 kc36 kd120", {"GROWTH_SD": 0.017, "WIN_SHOCK_SD": 0.100,
                                                          "LEVEL_LOGSD": 0.075}),
                ("B gsd.017 wsh.100 lsd.075 kc36 kd60", {"GROWTH_SD": 0.017, "WIN_SHOCK_SD": 0.100,
                                                         "LEVEL_LOGSD": 0.075, "K_DAY_DEATHS": 60.0}),
                ("C gsd.017 wsh.100 lsd.075 kc36 kd40", {"GROWTH_SD": 0.017, "WIN_SHOCK_SD": 0.100,
                                                         "LEVEL_LOGSD": 0.075, "K_DAY_DEATHS": 40.0}),
                ("D gsd.020 wsh.100 lsd.075 kc36 kd60", {"GROWTH_SD": 0.020, "WIN_SHOCK_SD": 0.100,
                                                         "LEVEL_LOGSD": 0.075, "K_DAY_DEATHS": 60.0}),
            ]
        elif mode == "G":
            variants = [
                ("cand1 gsd.015 wsh.090 lsd.062", {"GROWTH_SD": 0.015, "WIN_SHOCK_SD": 0.090}),
                ("cand2 gsd.015 wsh.090 lsd.080", {"GROWTH_SD": 0.015, "WIN_SHOCK_SD": 0.090,
                                                   "LEVEL_LOGSD": 0.080}),
                ("cand3 gsd.017 wsh.075 lsd.075 kc18", {"GROWTH_SD": 0.017, "WIN_SHOCK_SD": 0.075,
                                                        "LEVEL_LOGSD": 0.075, "K_DAY_CASES": 18.0,
                                                        "K_DAY_DEATHS": 60.0}),
                ("cand4 gsd.015 wsh.110 lsd.075", {"GROWTH_SD": 0.015, "WIN_SHOCK_SD": 0.110,
                                                   "LEVEL_LOGSD": 0.075}),
            ]
        elif mode == "E":
            for gsd in (0.015, 0.019, 0.023):
                for wsh in (0.055, 0.090, 0.130):
                    variants.append((f"gsd{gsd} wsh{wsh}",
                                     {"GROWTH_SD": gsd, "WIN_SHOCK_SD": wsh}))
        elif mode == "F":
            for gsd in (0.019, 0.023):
                for lsd in (0.075, 0.095):
                    for kc in (36.0, 18.0):
                        variants.append((f"gsd{gsd} lsd{lsd} kc{kc}",
                                         {"GROWTH_SD": gsd, "LEVEL_LOGSD": lsd,
                                          "WIN_SHOCK_SD": 0.090, "K_DAY_CASES": kc}))
        elif mode == "D":
            for lsd in (0.045, 0.062, 0.080):
                for rsd in (0.035, 0.050, 0.070):
                    variants.append((f"lsd{lsd} rsd{rsd}",
                                     {"LEVEL_LOGSD": lsd, "REGIME_SHIFT_SD": rsd}))
        for name, over in variants:
            P = dict(base)
            P.update(over)
            score_sim(P, ndraws=int(os.environ.get("ND", "15000")), label=name)
