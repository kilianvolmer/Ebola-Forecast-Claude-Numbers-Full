#!/usr/bin/env python3
"""
DRC reported-confirmed case & death count forecast, forecast_date 2026-09-29.
2026 Bundibugyo EVD outbreak.

Target: national_cumulative_confirmed_cases / national_cumulative_confirmed_deaths
as they will stand in the DRC national reporting feed at each of the next four
Sundays, plus the reported increments over the intervening windows.

Scope: this is a forecast of REPORTED population-level counts only. It is not a
forecast of curve-shape change, cross-border spillover, or true burden net of
under-ascertainment. It contains no operational biological/clinical content.

Sole source of current-outbreak figures:
    data/processed/DRC_numerical_data_daily.csv        (in-repo national series)

Every judgment call is a NAMED PARAMETER in the PARAMS block below, documented
with the evidence it rests on. All level/ratio/day-of-week inputs are DERIVED
FROM THE SERIES IN CODE, not typed in.

Outputs:
    forecasts/numbers/2026-09-29_full.csv
    (plus a diagnostics dump to stdout that the reasoning document quotes)
"""
import csv
import math
import os
import random
from datetime import date, timedelta

# --------------------------------------------------------------------------
# Paths / framing
# --------------------------------------------------------------------------
REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
SERIES = os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")
OUT_CSV = os.path.join(REPO, "forecasts/numbers/2026-09-29_full.csv")

FORECAST_DATE = date(2026, 9, 29)          # pipeline runtime contract
CUTOFF = date(2026, 9, 29)                 # information cutoff 2026-09-29T01:00Z
COUNTRY = "DRC"

# The single bulk-reclassification ("dump") step in the whole record, re-verified
# by numbers_diag_2026-09-29.py section L: 2026-07-22, +369 cases / +236 deaths
# against local median rates of 77 / ~37. Kept in the anchor (the anchor is the
# reported figure); excluded from every growth, level and ratio estimate.
DUMP_DATE = date(2026, 7, 22)

# ==========================================================================
# PARAMS -- every judgment call, named, with the evidence it rests on.
# ==========================================================================
P = {}

# --- level -------------------------------------------------------------
# LEVEL_WINDOW_DAYS: the anchor week. 2026-09-26 is a Saturday, so the exact
# 7-day window 09-19 -> 09-26 is day-of-week balanced, gap-free and dump-free.
P["LEVEL_WINDOW_DAYS"] = 7
# LEVEL_LOGSD: uncertainty about the daily level at the anchor. Cross-checks
# (diag F): fitted mu(anchor) over the 14/17/21/24/28-day windows = 55.72 /
# 52.92 / 53.88 / 54.56 / 58.48, mean 55.11, spread +-5.1%; the DOW-adjusted
# mean of the last six observed days is 55.1/day; the anchor week itself is
# 56.43/day. Weekly overdispersion about the 42-day trend is log-sd 0.1063
# (diag J). 0.090 sits between the cross-check spread and the weekly log-sd.
P["LEVEL_LOGSD"] = 0.090

# --- growth mixture -----------------------------------------------------
# Five regimes over the daily log-growth rate r. Weights are argued (not
# fitted); each is anchored on a specific table in numbers_diag_2026-09-29.py.
# Component draws are Normal(m, s) scaled by a Student-t(5) for fat tails.
#
#   steep_decline  -- the 17/21/24-day quasi-Poisson fits read -0.0269/-0.0246/
#                     -0.0229 per day (t = -2.71/-3.63/-4.46) and the 4-week
#                     weekly-total regression reads -0.1296/wk (t = -2.92).
#   moderate_decl  -- the 28-day fit -0.0152 (t = -3.39) and the 6/7/8-week
#                     weekly-total regressions -0.060/-0.062/-0.044 per week
#                     (= -0.0086/-0.0089/-0.0062 per day).
#   plateau_new    -- the drop of the last two weeks is a LEVEL SHIFT and
#                     incidence now sits flat near 395/week. Supported by the
#                     35-56 day fits (-0.0053 ... -0.0084/day) being much
#                     shallower than the short ones.
#   rapid_control  -- the shape an EVD outbreak takes once chains break;
#                     corroborated by the isolation stock halving (885 on
#                     09-22 -> 453/446/474 on 09-23..25, diag K).
#   rebound        -- low weeks have reverted before in this very series
#                     (527 -> 563 -> 596 on the Saturday grid), and the
#                     2026-08-11 round lost 40-46% by imposing a decline that
#                     did not come.
P["REGIMES"] = [
    ("steep_decline", 0.33, -0.0250, 0.0070),
    ("moderate_decline", 0.34, -0.0135, 0.0060),
    ("plateau_new_level", 0.14, -0.0020, 0.0055),
    ("rapid_control", 0.10, -0.0400, 0.0100),
    ("rebound", 0.09, +0.0130, 0.0110),
]
P["REGIME_T_DF"] = 5
# DAMP: damped-trend persistence per week (McKenzie & Gardner 2010). A growth
# rate estimated from 2-4 weekly observations should be damped, not projected.
P["DAMP"] = 0.95
# RW_SD: daily innovation sd of a random walk on log mu -- process/structural
# drift the regime mixture does not capture.
P["RW_SD"] = 0.018

# --- observation noise --------------------------------------------------
# K_DAY: negative-binomial dispersion of daily reported new cases. diag J:
# weekly overdispersion about the 42-day fitted trend is log-sd 0.1063, which
# matches k_day = 15.8 for iid daily NB draws at mu = 56.4/day. 14 is adopted
# (weekly cv 0.113) -- marginally noisier than the point estimate, because six
# weekly ratios identify a variance badly.
P["K_DAY"] = 14.0
# K_DAY_DEATHS: deaths carry their own reporting noise on top of the ratio
# noise; set to 0.9 x K_DAY, as in prior rounds.
P["K_DAY_DEATHS"] = 12.6
# DOW_SHRINK: day-of-week multipliers are estimated from 6 observations per
# weekday over the last 42 single-day steps, so they are shrunk 50% toward 1.
P["DOW_SHRINK"] = 0.50
P["DOW_FIT_DAYS"] = 42

# --- bulk reclassification ("backlog dump") -----------------------------
# One event in 128 recorded days, and 66 dump-free days since. 1/128 = 0.0078.
# 0.0070 applies a mild discount for the dump-free run; the term is kept
# because the target is REPORTED counts and ~14,700 suspected cases were under
# investigation at the last (52-day-stale) reading.
P["DUMP_HAZARD_PER_DAY"] = 0.0070
P["DUMP_SIZE_MEDIAN"] = 280.0     # the observed 2026-07-22 excess was +296
P["DUMP_SIZE_LOGSD"] = 0.55       # judgement: one observation cannot identify a spread
P["DUMP_DEATH_RATIO_MEDIAN"] = 0.60   # observed within-step ratio 236/369 = 0.640
P["DUMP_DEATH_RATIO_LOGSD"] = 0.20
P["DUMP_DEATH_RATIO_CLIP"] = (0.20, 0.90)

# --- deaths -------------------------------------------------------------
# DEATH_LAG_DAYS: matched-window scan (diag H) gives cv of the weekly
# deaths/cases ratio = 0.063 (L=0), 0.085 (L=1), 0.084 (L=2), 0.078 (L=3), then
# degrading monotonically. L=0 is nominally best; L=1 is adopted as the
# shortest lag that is also epidemiologically coherent. The choice moves the
# +1 death median by ~1.6%.
P["DEATH_LAG_DAYS"] = 1
# RHO0: level of the weekly reported deaths/cases ratio at the anchor.
# Routes (see reasoning S4.4): the 11-window linear regression fits 0.4918 at
# the anchor week; the 6-window L=0 mean is 0.5043; the anchor week's own
# observed ratio is 0.5114; the deaths series' own pooled 28+14-day fit implies
# ~0.49-0.50 over the +1 window. 0.500 is adopted.
P["RHO0"] = 0.500
# RHO_BETA: relative drift of that ratio per week. The fitted absolute slope is
# -0.00530/wk on a base of 0.4918 = -1.08% relative/wk, but at t = -1.54 it is
# not significant and the newest week bounced UP (0.4746 -> 0.5114). Half the
# fitted relative slope is used.
P["RHO_BETA"] = -0.005
P["RHO_BETA_T_SCALE"] = 0.022     # slope uncertainty, Student-t(5) scaled
P["RHO_EPS_SD"] = 0.055           # per-window residual log noise; matched L=1 cv is 0.085
P["RHO_CLIP"] = (0.20, 0.75)

# --- simulation ---------------------------------------------------------
# 60,000 draws is the pure-Python budget that keeps the run near a minute while
# leaving ~3,000 draws in each 5% tail, i.e. Monte-Carlo error on the 5th/95th
# percentiles of well under 1% of the median.
P["NDRAWS"] = 60000
P["SEED"] = 20260929

QLEVELS = [
    ("lo90", 0.05), ("lo80", 0.10), ("lo70", 0.15), ("lo60", 0.20),
    ("lo50", 0.25), ("lo40", 0.30), ("lo30", 0.35), ("lo20", 0.40),
    ("lo10", 0.45), ("median", 0.50), ("hi10", 0.55), ("hi20", 0.60),
    ("hi30", 0.65), ("hi40", 0.70), ("hi50", 0.75), ("hi60", 0.80),
    ("hi70", 0.85), ("hi80", 0.90), ("hi90", 0.95),
]
HEADER = (
    "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
    "horizon_date," + ",".join(n for n, _ in QLEVELS)
).split(",")


# --------------------------------------------------------------------------
# Data
# --------------------------------------------------------------------------
def d(s):
    y, m, dd = s.split("-")
    return date(int(y), int(m), int(dd))


def load_series():
    cases, deaths = {}, {}
    with open(SERIES) as f:
        for r in csv.DictReader(f):
            if r["nom"].strip() != "DRC":
                continue
            dt = d(r["date"])
            if dt > CUTOFF:
                continue
            c = r["national_cumulative_confirmed_cases"].strip()
            k = r["national_cumulative_confirmed_deaths"].strip()
            if c:
                cases[dt] = int(c)
            if k:
                deaths[dt] = int(k)
    return cases, deaths


def derive_anchor(cases, deaths):
    """anchor_date = latest date <= cutoff reporting either cumulative series."""
    ad = max(set(cases) | set(deaths))
    ac = cases[max(t for t in cases if t <= ad)]
    dd_ = deaths[max(t for t in deaths if t <= ad)]
    return ad, ac, dd_


def next_sundays(fd, n=4):
    out, t = [], fd + timedelta(days=1)
    while len(out) < n:
        if t.weekday() == 6:
            out.append(t)
            t += timedelta(days=7)
        else:
            t += timedelta(days=1)
    return out


# --------------------------------------------------------------------------
# Derived inputs (from the series, in code)
# --------------------------------------------------------------------------
def derive_dow(cases, anchor):
    """Shrunk, renormalised weekday multipliers from the last DOW_FIT_DAYS
    single-day steps, dump step excluded."""
    ts = sorted(cases)
    steps = []
    for i in range(1, len(ts)):
        t, p = ts[i], ts[i - 1]
        if (t - p).days != 1:
            continue
        if not (anchor - timedelta(days=P["DOW_FIT_DAYS"]) < t <= anchor):
            continue
        if t == DUMP_DATE:
            continue
        steps.append((t, cases[t] - cases[p]))
    gm = sum(s for _, s in steps) / len(steps)
    by = {}
    for t, s in steps:
        by.setdefault(t.weekday(), []).append(s)
    raw = {w: (sum(v) / len(v) / gm if v else 1.0) for w, v in
           [(w, by.get(w, [])) for w in range(7)]}
    # shrink DOW_SHRINK of the way toward 1, then renormalise to mean 1
    sh = {w: 1.0 + (1.0 - P["DOW_SHRINK"]) * (raw[w] - 1.0) for w in range(7)}
    m = sum(sh.values()) / 7.0
    return {w: sh[w] / m for w in range(7)}, raw, len(steps)


def derive_level(cases, anchor):
    t0 = anchor - timedelta(days=P["LEVEL_WINDOW_DAYS"])
    return (cases[anchor] - cases[t0]) / P["LEVEL_WINDOW_DAYS"], cases[anchor] - cases[t0]


def observed_daily_steps(cases, anchor, back=20):
    """Observed daily case increments on and before the anchor, keyed by the
    model-day offset (0 = anchor day, -1 = day before, ...)."""
    out = {}
    for j in range(0, back + 1):
        t = anchor - timedelta(days=j)
        p = t - timedelta(days=1)
        if t in cases and p in cases:
            out[-j] = cases[t] - cases[p]
    return out


# --------------------------------------------------------------------------
# RNG helpers (pure Python, reproducible)
# --------------------------------------------------------------------------
class RNG:
    def __init__(self, seed):
        self.r = random.Random(seed)

    def norm(self):
        return self.r.gauss(0.0, 1.0)

    def t(self, df):
        """Student-t(df) as Normal / sqrt(ChiSq(df)/df)."""
        return self.r.gauss(0.0, 1.0) / math.sqrt(self.r.gammavariate(df / 2.0, 2.0) / df)

    def gamma(self, shape, scale):
        return self.r.gammavariate(shape, scale)

    def poisson(self, lam):
        if lam <= 0:
            return 0
        if lam < 30:
            L, k, p = math.exp(-lam), 0, 1.0
            while True:
                p *= self.r.random()
                if p <= L:
                    return k
                k += 1
        # normal approximation, adequate for the tiny hazards used here
        return max(0, int(round(self.r.gauss(lam, math.sqrt(lam)))))

    def negbin(self, mu, k):
        """NB with mean mu, variance mu + mu^2/k, via a Gamma-Poisson mixture."""
        if mu <= 0:
            return 0
        lam = self.gamma(k, mu / k)
        return self.poisson(lam)


def quantile(sorted_vals, q):
    n = len(sorted_vals)
    if n == 1:
        return float(sorted_vals[0])
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, n - 1)
    frac = pos - lo
    return sorted_vals[lo] * (1 - frac) + sorted_vals[hi] * frac


# --------------------------------------------------------------------------
# Simulation
# --------------------------------------------------------------------------
def simulate(anchor, anchor_cases, anchor_deaths, horizons, dow, lvl0, obs_steps):
    rng = RNG(P["SEED"])
    H = len(horizons)
    ndays = (horizons[-1] - anchor).days
    # window w covers model days (bounds inclusive), day 1 = anchor+1
    bounds = []
    prev = 0
    for hd in horizons:
        k = (hd - anchor).days
        bounds.append((prev + 1, k))
        prev = k

    wts = [w for _, w, _, _ in P["REGIMES"]]
    assert abs(sum(wts) - 1.0) < 1e-9, "regime weights must sum to 1"
    cum_w = []
    s = 0.0
    for w in wts:
        s += w
        cum_w.append(s)
    cum_w[-1] = 1.0  # guard against floating-point undershoot in the selector

    day_wd = [(anchor + timedelta(days=k)).weekday() for k in range(0, ndays + 1)]

    new_c = [[0] * H for _ in range(P["NDRAWS"])]
    new_d = [[0] * H for _ in range(P["NDRAWS"])]

    L = P["DEATH_LAG_DAYS"]
    damp = P["DAMP"]
    rw_sd = P["RW_SD"]
    kday = P["K_DAY"]
    kdayD = P["K_DAY_DEATHS"]
    lo_r, hi_r = P["RHO_CLIP"]
    dclip_lo, dclip_hi = P["DUMP_DEATH_RATIO_CLIP"]

    for i in range(P["NDRAWS"]):
        # --- level
        lvl = lvl0 * math.exp(P["LEVEL_LOGSD"] * rng.norm())
        # --- regime
        u = rng.r.random()
        gi = 0
        while u > cum_w[gi]:
            gi += 1
        _, _, m, sdev = P["REGIMES"][gi]
        r = m + sdev * rng.t(P["REGIME_T_DF"])
        # --- daily case path
        drift = 0.0
        wrw = 0.0
        daily = [0.0] * (ndays + 1)
        daily[0] = float(obs_steps.get(0, lvl))   # observed anchor-day step
        for k in range(1, ndays + 1):
            drift += r * (damp ** ((k - 1) / 7.0))
            wrw += rw_sd * rng.norm()
            mu = lvl * math.exp(drift + wrw) * dow[day_wd[k]]
            daily[k] = mu
        # --- realised daily counts
        obs_c = [0] * (ndays + 1)
        for k in range(1, ndays + 1):
            obs_c[k] = rng.negbin(daily[k], kday)
        # --- bulk reclassification events
        dump_c = [0] * (ndays + 1)
        dump_d = [0] * (ndays + 1)
        for k in range(1, ndays + 1):
            if rng.poisson(P["DUMP_HAZARD_PER_DAY"]) > 0:
                sz = int(round(P["DUMP_SIZE_MEDIAN"] *
                               math.exp(P["DUMP_SIZE_LOGSD"] * rng.norm())))
                rat = P["DUMP_DEATH_RATIO_MEDIAN"] * math.exp(
                    P["DUMP_DEATH_RATIO_LOGSD"] * rng.norm())
                rat = min(max(rat, dclip_lo), dclip_hi)
                dump_c[k] += sz
                dump_d[k] += int(round(sz * rat))
        # --- deaths, per window, off the lagged case path
        beta = P["RHO_BETA"] + P["RHO_BETA_T_SCALE"] * rng.t(P["REGIME_T_DF"])
        for w, (a, b) in enumerate(bounds):
            cw = sum(obs_c[a:b + 1]) + sum(dump_c[a:b + 1])
            new_c[i][w] = cw
            rho = P["RHO0"] * math.exp(beta * w + P["RHO_EPS_SD"] * rng.norm())
            rho = min(max(rho, lo_r), hi_r)
            # deaths are drawn DAY BY DAY off the lagged mean case intensity and
            # summed, exactly as cases are, so that the window-level dispersion
            # is sqrt(1/M + 1/(n_days*k)) and not sqrt(1/M + 1/k).
            dw = 0
            for k in range(a - L, b - L + 1):
                drv_k = daily[k] if k >= 1 else float(obs_steps.get(k, lvl))
                dw += rng.negbin(rho * drv_k, kdayD)
            dw += sum(dump_d[a:b + 1])
            new_d[i][w] = dw

    return new_c, new_d


def marginals(new_c, new_d, anchor_cases, anchor_deaths):
    H = len(new_c[0])
    out = {}
    for metric, arr, anc in (("cases", new_c, anchor_cases),
                             ("deaths", new_d, anchor_deaths)):
        for h in range(H):
            col = sorted(p[h] for p in arr)
            out[(metric, "new", h)] = col
        run = [0] * len(arr)
        for h in range(H):
            for i, p in enumerate(arr):
                run[i] += p[h]
            out[(metric, "cumulative", h)] = sorted(anc + v for v in run)
    return out


def main():
    cases, deaths = load_series()
    anchor, anchor_cases, anchor_deaths = derive_anchor(cases, deaths)
    horizons = next_sundays(FORECAST_DATE, 4)
    dow, raw_dow, nsteps = derive_dow(cases, anchor)
    lvl0, wk_total = derive_level(cases, anchor)
    obs_steps = observed_daily_steps(cases, anchor)

    print("forecast_date  ", FORECAST_DATE, FORECAST_DATE.strftime("(%A)"))
    print("anchor_date    ", anchor, anchor.strftime("(%A)"),
          " cases", anchor_cases, " deaths", anchor_deaths,
          " naive CFR %.4f" % (anchor_deaths / anchor_cases))
    print("horizons       ", [(str(h), (h - anchor).days) for h in horizons])
    print("anchor week    ", wk_total, "cases ->  lvl0 = %.4f/day" % lvl0)
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    print("DOW (n=%d steps) raw  " % nsteps,
          "  ".join("%s %.3f" % (names[w], raw_dow[w]) for w in range(7)))
    print("DOW shrunk/renorm    ",
          "  ".join("%s %.3f" % (names[w], dow[w]) for w in range(7)))
    w1 = sum(dow[(anchor + timedelta(days=k)).weekday()]
             for k in range(1, (horizons[0] - anchor).days + 1))
    print("+1 window DOW weight  %.4f average-days over %d calendar days"
          % (w1, (horizons[0] - anchor).days))
    mm = sum(w * m for _, w, m, _ in P["REGIMES"])
    print("regime mixture mean r %+.5f/day = %+.2f%%/week"
          % (mm, 100 * (math.exp(7 * mm) - 1)))
    gi_shape = (15.3 / 9.3) ** 2
    gi_scale = 9.3 ** 2 / 15.3
    print("implied R at mixture mean (gamma GI mean 15.3 sd 9.3): %.3f"
          % ((1 + mm * gi_scale) ** gi_shape))
    for nm, w, m, s in P["REGIMES"]:
        print("   regime %-18s w=%.2f  r=%+.4f/day (%+.1f%%/wk)  R=%.3f"
              % (nm, w, m, 100 * (math.exp(7 * m) - 1),
                 (1 + m * gi_scale) ** gi_shape))
    print("observed daily steps used for the death lag:",
          {k: v for k, v in sorted(obs_steps.items()) if k >= -3})

    new_c, new_d = simulate(anchor, anchor_cases, anchor_deaths,
                            horizons, dow, lvl0, obs_steps)
    q = marginals(new_c, new_d, anchor_cases, anchor_deaths)

    # ---- assemble rows -------------------------------------------------
    rows = []
    new1 = {}
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            for h, hd in enumerate(horizons):
                col = q[(metric, typ, h)]
                vals = [int(round(quantile(col, p))) for _, p in QLEVELS]
                # enforce non-decreasing after rounding (ties only)
                for j in range(1, len(vals)):
                    if vals[j] < vals[j - 1]:
                        vals[j] = vals[j - 1]
                if typ == "new" and h == 0:
                    new1[metric] = list(vals)
                if typ == "cumulative" and h == 0:
                    # exact identity: cumulative(+1) = anchor + new(+1) on every path
                    anc = anchor_cases if metric == "cases" else anchor_deaths
                    vals = [anc + v for v in new1[metric]]
                rows.append(dict(
                    forecast_date=str(FORECAST_DATE),
                    anchor_date=str(anchor),
                    days_from_anchor=(hd - anchor).days,
                    country=COUNTRY,
                    metric=metric,
                    type=typ,
                    horizon="+%d" % (h + 1),
                    horizon_date=str(hd),
                    **{n: v for (n, _), v in zip(QLEVELS, vals)}
                ))

    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEADER)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    print("\nwrote", OUT_CSV, "with", len(rows), "data rows")

    # ---- readable summary ---------------------------------------------
    print("\n%-22s %10s %10s %10s %10s" % ("", *["+%d %s" % (i + 1, horizons[i])
                                                 for i in range(4)]))
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            for lbl in ("lo90", "lo50", "median", "hi50", "hi90"):
                line = "%-8s %-11s %-6s" % (metric, typ, lbl)
                for r in rows:
                    if r["metric"] == metric and r["type"] == typ:
                        line += " %9d" % r[lbl]
                print(line)
            print()

    # ---- implied quantities for the reasoning document ------------------
    med = {(r["metric"], r["type"], r["horizon"]): r["median"] for r in rows}
    print("median weekly-equivalent new cases (+1 normalised 8d->7d):")
    wk = [med[("cases", "new", "+1")] * 7 / (horizons[0] - anchor).days] + \
         [med[("cases", "new", "+%d" % i)] for i in (2, 3, 4)]
    print("   ", ["%.0f" % x for x in wk], " anchor week", wk_total)
    wkd = [med[("deaths", "new", "+1")] * 7 / (horizons[0] - anchor).days] + \
          [med[("deaths", "new", "+%d" % i)] for i in (2, 3, 4)]
    print("median weekly-equivalent new deaths:", ["%.0f" % x for x in wkd])
    print("implied marginal weekly D/C on the median path:",
          ["%.3f" % (a / b) for a, b in zip(wkd, wk)])
    print("implied cumulative CFR on the median path:",
          ["%.4f" % (med[("deaths", "cumulative", "+%d" % i)] /
                     med[("cases", "cumulative", "+%d" % i)]) for i in (1, 2, 3, 4)])
    # implied R along the median weekly path; window centres in days from anchor
    allw = [wk_total] + wk
    ctr = [-3.5]
    for i, hd in enumerate(horizons):
        a = 1 if i == 0 else (horizons[i - 1] - anchor).days + 1
        b = (hd - anchor).days
        ctr.append((a + b) / 2.0)
    Rs = []
    for i in range(1, len(allw)):
        dt = ctr[i] - ctr[i - 1]
        rr = math.log(allw[i] / allw[i - 1]) / dt
        Rs.append((1 + rr * gi_scale) ** gi_shape)
    print("implied R across the median weekly steps:", ["%.3f" % x for x in Rs])

    # joint probabilities
    n = P["NDRAWS"]
    tot4 = sorted(sum(p) for p in new_c)
    print("P(+4 weekly new cases < half the anchor week %d) = %.3f"
          % (wk_total, sum(1 for p in new_c if p[3] < wk_total / 2) / n))
    print("P(+4 weekly new cases > the anchor week)        = %.3f"
          % (sum(1 for p in new_c if p[3] > wk_total) / n))
    flat = wk_total / 7.0 * (horizons[-1] - anchor).days
    print("P(total new cases over 29 d <= flat-anchor-rate path %.0f) = %.3f"
          % (flat, sum(1 for v in tot4 if v <= flat) / n))
    # joint CFR
    jc = sorted((anchor_deaths + sum(pd_)) / (anchor_cases + sum(pc))
                for pc, pd_ in zip(new_c, new_d))
    print("joint cumulative CFR at +4: q05 %.3f  q50 %.3f  q95 %.3f"
          % (quantile(jc, .05), quantile(jc, .50), quantile(jc, .95)))


if __name__ == "__main__":
    main()
