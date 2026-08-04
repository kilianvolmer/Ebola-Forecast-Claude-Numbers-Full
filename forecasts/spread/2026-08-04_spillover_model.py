#!/usr/bin/env python3
"""
Cross-border spillover (importation / local-transmission) risk model
2026 Bundibugyo virus (BDBV) outbreak, sources = DRC + Uganda.

forecast_date : 2026-08-04
anchor        : 2026-08-02 (latest DRC INSP sitrep figure in data/processed/)

Successor to forecasts/spread/2026-07-28_spillover_model.py.  Four structural
changes vs that run (all documented in reasoning/2026-08-04_spread-forecast-full.md):

  R1  POOLED ZERO-OBSERVATION CALIBRATION.  The dominant piece of evidence is
      that across the whole outbreak to date (2026-05-14 .. 2026-08-02,
      ~3,814 source confirmed cases) *zero* confirmed BDBV cases have appeared
      in any of the nine neighbours.  The 07-28 run calibrated only on the
      Uganda corridor and then extrapolated; this run calibrates the pooled
      neighbour hazard directly on that zero count (Jeffreys Gamma(0.5, n)),
      blended 50/50 with the Uganda-corridor extrapolation, and uses the
      corridor model only to ALLOCATE the pooled hazard between neighbours.
  R2  SPAR-DERIVED COUNTRY PARAMETERS.  Porosity S_i, detection d_i, control
      R_i and surveillance sv_i are now derived from WHO e-SPAR 2024 capacity
      scores (C5 laboratory, C6 surveillance, C8 emergency framework,
      C9 health-service provision, C11 points of entry) instead of being
      hand-set, tempered by a documented EVD-specific readiness multiplier.
  R3  BACKLOG-ROBUST SOURCE PROJECTION.  Two treatments of the 2026-07-22
      +369 single-day reconciliation are fitted and blended, because the
      07-28 run's projection (877 confirmed for the week ending 08-02)
      over-shot the realised 540 by ~60%.
  R4  THREE-REGIME CONTROL MIXTURE replaces a single point rate with an
      explicit "controls hold / partial erosion / collapse" mixture, so the
      probabilities are a proper mixture rather than being evaluated at an
      inflated mean rate.

STRUCTURE
---------
1. Source pressure N_w = projected weekly *confirmed* incidence in DRC
   (Uganda's forward contribution is ~0: 44 days case-free, 0 contacts under
   follow-up, 0 admissions in-repo), from data/processed/.
2. Importation-EVENT rate for neighbour i, per source confirmed case:
        rate_i = kappa * w_i ,      w_i = C_i * S_i + A_i
   C_i land-corridor connectivity to the active zone (Uganda corridor = 1.0),
   S_i residual porosity from SPAR C11, A_i air-mediated component.
3. kappa calibrated so that  sum_i rate_i * dEff_i  equals the pooled
   detected-appearance rate estimated in step R1.
4. Per importation event: prompt detection+confirmation with prob d_i; sparks
   >=1 onward generation with prob q_i = 1-(1+R_i/k)^(-k), k=0.18 (Althaus
   2015); a sparked chain is recognised within D weeks with prob g_i(D).
5. Within control regime r (multiplier mu_r, weight pi_r):
     P_imported(k|r) = 1-exp(-sum_w m_w*mu_r*[1-(1-d a(k-w))(1-q g(k-w))])
     P_local(k|r)    = 1-exp(-sum_w m_w*mu_r*q*g(k-w))
   and P(k) = sum_r pi_r * P(k|r).  P_local <= P_imported by construction and
   both are non-decreasing in k, regime-wise and hence after mixing.
6. ANY_NEIGHBOUR = 1 - prod_i (1-p_i) (approximate independence, as specified),
   clamped into [max_i p_i, sum_i p_i] of the published 2-dp values.  The
   regime-consistent (correlated) aggregate is also printed for comparison.

Web-sourced methods/parameters (no current-outbreak figure comes from the web):
  Althaus, Lancet Infect Dis 2015 -- NB offspring dispersion k = 0.18
  Toth et al., Emerg Infect Dis 2015;21(8) -- branching-process outbreak risk
      from a single introduction; R ~ 2.9 untreated traveller, R_c ~ 0.3 controlled
  Gostic et al., eLife 2015;4:e05564 -- syndromic traveller screening misses
      roughly half of infected travellers for long-incubation pathogens
  Hanley & Lippman-Hand, JAMA 1983 -- rule of three for zero numerators
  WHO e-SPAR 2024 -- country capacity scores (2026-08-04_spar_capacities.json)
  Ngwa et al., Infect Dis Poverty 2022 (PMC9716502) -- WHO Priority One/Two
      tiering of the nine DRC neighbours during the 2018-20 outbreak
  Mboussou et al., Epidemiologia 2022;3(1):7 (MDPI) -- DRC->Tanzania entry
      pathways; low PoE detection capacity, 12/20 Kigoma PoEs unofficial
  IOM DTM Uganda -- 190,032 movements / 15 FMPs on the DRC border vs
      27,534 / 6 FMPs on the South Sudan border
  SSHAP 2019 Rwanda-DRC -- Goma-Gisenyi 20,000-50,000 crossings/day
  Nakiire et al., MMWR 2020;69(1) -- closing a crossing displaces flow
  CDC History of Ebola Outbreaks -- 2018-20 Kivu comparator
"""
import csv
import datetime as dt
import json
import math
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPREAD = os.path.join(REPO, "forecasts", "spread")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
UGA_CSV = os.path.join(REPO, "data", "processed", "uganda",
                       "numerical_data_uganda_cases.csv")
UGA_SNAP = os.path.join(REPO, "data", "processed", "uganda",
                        "numerical_data_uganda_numerical_values.csv")
SPAR_JSON = os.path.join(SPREAD, "2026-08-04_spar_capacities.json")

FORECAST_DATE = dt.date(2026, 8, 4)
ANCHOR = dt.date(2026, 8, 2)                     # Sunday; reporting week-ending
HORIZONS = [dt.date(2026, 8, 9), dt.date(2026, 8, 16),
            dt.date(2026, 8, 23), dt.date(2026, 8, 30)]
SOURCES = "DRC;Uganda"

ORDER = ["Republic of the Congo", "Central African Republic", "South Sudan",
         "Rwanda", "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]
REF = "Uganda"                                   # reference corridor / capacity


# ----------------------------------------------------------------- evidence
def drc_series():
    out = {}
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if r.get("date") and r.get("national_cumulative_confirmed_cases"):
                out[dt.date.fromisoformat(r["date"])] = int(
                    r["national_cumulative_confirmed_cases"])
    return out


def uganda_evidence():
    """Uganda case series + dashboard snapshot, both in-repo."""
    last_case, cum = None, 0
    with open(UGA_CSV) as fh:
        for r in csv.DictReader(fh):
            if int(r["new_confirmed_cases"]) > 0:
                last_case = dt.date.fromisoformat(r["date"])
            cum = int(r["cumulative_confirmed_cases"])
            series_end = dt.date.fromisoformat(r["date"])
    snap = {}
    with open(UGA_SNAP) as fh:
        for r in csv.DictReader(fh):
            snap = r
    return dict(last_case=last_case, cum=cum, series_end=series_end,
                imported=int(snap["imported_cases"]),
                local=int(snap["local_cases"]),
                contacts_active=int(snap["active_contacts_under_follow_up"]),
                admissions=int(snap["current_admissions"]),
                screened=int(snap["travellers_screened"]),
                snap_date=snap["date"])


def cum_on(series, day):
    """Latest cumulative value at or before `day` (within a week)."""
    for back in range(0, 8):
        d = day - dt.timedelta(days=back)
        if d in series:
            return series[d]
    raise KeyError(day)


def weekly_increments(series, anchor, nweeks=6):
    inc = []
    for i in range(nweeks, 0, -1):
        a = cum_on(series, anchor - dt.timedelta(days=7 * i))
        b = cum_on(series, anchor - dt.timedelta(days=7 * (i - 1)))
        inc.append(b - a)
    return inc


# The 2026-07-22 sitrep raised cumulative confirmed 2,536 -> 2,905 in one day
# (+369 against a ~60-80/day background); treated as a backlog reconciliation
# belonging to earlier weeks.  BACKLOG = excess above a normal day.
BACKLOG_DAY = dt.date(2026, 7, 22)
BACKLOG_EXCESS = 369 - 70


def backlog_adjusted(inc, anchor, nweeks=6):
    """Move BACKLOG_EXCESS out of the week containing BACKLOG_DAY and spread it
    over the preceding weeks in proportion to their increments."""
    starts = [anchor - dt.timedelta(days=7 * i) for i in range(nweeks, 0, -1)]
    ends = [s + dt.timedelta(days=7) for s in starts]
    hit = next(j for j, (s, e) in enumerate(zip(starts, ends))
               if s < BACKLOG_DAY <= e)
    adj = list(map(float, inc))
    adj[hit] -= BACKLOG_EXCESS
    prior_tot = sum(adj[:hit])
    if prior_tot > 0:
        for j in range(hit):
            adj[j] += BACKLOG_EXCESS * adj[j] / prior_tot
    return [max(v, 1.0) for v in adj], hit


def loglin_project(inc, nahead=4, damp=0.93, cap=1.45):
    """Log-linear fit to the weekly increments -> damped geometric projection."""
    xs = list(range(len(inc)))
    ys = [math.log(max(v, 1.0)) for v in inc]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    b = (sum((x - mx) * (y - my) for x, y in zip(xs, ys))
         / sum((x - mx) ** 2 for x in xs))
    a = my - b * mx
    g = min(math.exp(b), cap)
    base = math.exp(a + b * (n - 1))
    proj, cur, gg = [], base, g
    for _ in range(nahead):
        gg = 1 + (gg - 1) * damp
        cur *= gg
        proj.append(cur)
    return g, base, proj


W_ADJ = 0.60      # weight on the backlog-adjusted fit (the raw fit gets 0.40)


def source_pressure(series):
    inc6 = weekly_increments(series, ANCHOR, nweeks=6)
    adj6, hit = backlog_adjusted(inc6, ANCHOR, nweeks=6)
    g_raw, base_raw, proj_raw = loglin_project(inc6[-5:])
    g_adj, base_adj, proj_adj = loglin_project(adj6[-5:])
    proj = [W_ADJ * a + (1 - W_ADJ) * r for a, r in zip(proj_adj, proj_raw)]
    return dict(inc=inc6, adj=adj6, backlog_week=hit,
                g_raw=g_raw, base_raw=base_raw, proj_raw=proj_raw,
                g_adj=g_adj, base_adj=base_adj, proj_adj=proj_adj,
                proj=proj)


# ------------------------------------------------------- country parameters
SPAR = json.load(open(SPAR_JSON))


def cap(country, i):
    return float(SPAR[country]["caps"][str(i)])


# Land-corridor connectivity to the presumed active-transmission zone,
# Uganda corridor = 1.0.  STRUCTURAL PRIOR anchored on:
#   IOM DTM Uganda-side flow ratio (27,534/190,032 = 0.145) for South Sudan;
#   Goma-Gisenyi 20k-50k crossings/day discounted for ~250-500 road-km from the
#   presumed Ituri / North Kivu axis (Rwanda) and further for South Kivu (Burundi);
#   Epidemiologia 2022 DRC->Tanzania (15,000+ arrivals in 2018, Kigoma lake route);
#   Kasumbalesa ~500-700 trucks/day but >1,500 km from the active zone (Zambia);
#   Kinshasa-Brazzaville is high volume but requires the epidemic to reach
#   Kinshasa first (Republic of the Congo);
#   Kenya has no DRC land border -- its land route is Uganda-mediated and that
#   route is now near-dormant (Uganda 44 days case-free, 0 contacts in-repo),
#   so C is cut from the 07-28 run's 0.05 to 0.035.
C_LAND = {
    "South Sudan": 0.20, "Rwanda": 0.15, "Burundi": 0.07,
    "Central African Republic": 0.06, "Republic of the Congo": 0.04,
    "Tanzania": 0.04, "Kenya": 0.035, "Zambia": 0.025, "Angola": 0.02,
}

# Air-mediated hazard weight (regional hub connectivity to Kinshasa/Goma/
# Entebbe).  STRUCTURAL PRIOR; motivated by Fanelli et al. medRxiv 2026 finding
# that both air and land pathways shape regional dissemination and that
# neighbours carry ~85% of continental importation risk.  Sums to ~11% of the
# total weight, i.e. land routes remain dominant.  This term is what keeps the
# most remote neighbours interior rather than at zero.
A_AIR = {
    "Kenya": 0.030, "Republic of the Congo": 0.025, "Rwanda": 0.022,
    "Angola": 0.018, "Tanzania": 0.012, "Zambia": 0.012,
    "South Sudan": 0.010, "Burundi": 0.010, "Central African Republic": 0.006,
}

# EVD-specific readiness multiplier tempering the SELF-REPORTED SPAR scores,
# from Ngwa et al. Infect Dis Poverty 2022 (WHO Priority One = Burundi, Rwanda,
# South Sudan, Uganda; Priority Two = Angola, CAR, Republic of Congo, Tanzania,
# Zambia; "negligible" preparedness funding to Republic of Congo and CAR;
# South Sudan and CAR conflict-affected with "highly fragile health systems";
# Rwanda strong cross-border MoUs and surveillance meetings) and from
# Epidemiologia 2022 documenting LOW PoE detection capacity in Kigoma/Mwanza/
# Dar es Salaam with 12 of 20 Kigoma PoEs unofficial (Tanzania).
E_READY = {
    "Rwanda": 1.05, "Kenya": 1.00, "Burundi": 0.95, "Zambia": 0.90,
    "South Sudan": 0.85, "Republic of the Congo": 0.75, "Tanzania": 0.72,
    "Central African Republic": 0.70, "Angola": 0.65,
}

K_DISP = 0.18                       # NB dispersion, Althaus 2015
D_REF = 0.75                        # Uganda reference prompt-detection prob
DET_GAMMA = 2.5                     # stretch on compressed SPAR scores
# Floors guard against over-extrapolating self-reported SPAR scores: even the
# weakest-scoring country in the set (CAR, SPAR C6 = 20, C11 = 20) has a
# national reference laboratory (SPAR C5 = 60), so neither prompt detection nor
# eventual cluster recognition can be pushed arbitrarily close to zero.
DET_FLOOR, DET_CAP = 0.15, 0.80
SV_FLOOR = 0.35

# Effective reproduction number acting on an INTRODUCED case.
# R_REF is anchored on Uganda's realised in-repo record: 15 imported cases
# produced 5 locally-acquired cases (numerical_data_uganda_numerical_values.csv)
# => crude R_eff ~ 5/15 = 0.33, which independently matches Toth et al.'s
# controlled-transmission value R_c ~ 0.3.  Other countries are scaled off that
# by their control capacity relative to Uganda's:
#     R_i = R_REF * (ci_REF / ci_i) ** R_GAMMA,   clipped to [R_CTL, R_UNC]
# SPAR self-reported scores are compressed, hence the stretch exponent.
R_REF = 5.0 / 15.0
R_GAMMA = 2.0
R_UNC, R_CTL = 2.0, 0.30            # Toth et al. bracket, scaled for BDBV
G_BASE = {0: 0.03, 1: 0.22, 2: 0.55, 3: 0.75}   # chain recognised within D wks
A_DET = {0: 0.55, 1: 1.0, 2: 1.0, 3: 1.0}       # importation confirmed by D wks
G_CAP = 0.92

# Three-regime control mixture (STRUCTURAL PRIOR on the multiplier applied to
# the calibrated rate over the forecast window).  Implied mean multiplier 1.75,
# which places the central pooled rate near the ~70th percentile of the
# zero-observation posterior -- above a constant-rate point estimate (the
# epidemic is larger and the investigation backlog is growing) but well inside
# the rule-of-three upper bound.
REGIMES = [("controls hold", 0.83, 1.0),
           ("partial erosion / new front", 0.14, 4.0),
           ("control collapse / major new corridor", 0.03, 12.0)]


def det_score(country):
    """Composite detect-an-importation capacity.  PoE screening is weighted
    least because Gostic et al. (eLife 2015) show syndromic screening misses
    ~half of infected travellers for long-incubation pathogens: most detections
    come from health-facility surveillance plus laboratory confirmation."""
    return 0.25 * cap(country, 11) + 0.45 * cap(country, 6) + 0.30 * cap(country, 5)


def control_index(country):
    """Capacity to isolate an introduced case before it transmits."""
    return (0.40 * cap(country, 6) + 0.30 * cap(country, 8)
            + 0.30 * cap(country, 9)) / 100.0


def q_onward(R, k=K_DISP):
    return 1.0 - (1.0 + R / k) ** (-k)


def build_params():
    ref_det = det_score(REF)
    ref_ci = control_index(REF)
    p = {}
    for n in ORDER:
        # porosity from SPAR C11 (points of entry), relative to the reference
        S = (100.0 - cap(n, 11)) / (100.0 - cap(REF, 11))
        d = D_REF * (det_score(n) / ref_det) ** DET_GAMMA * E_READY[n]
        d = min(DET_CAP, max(DET_FLOOR, d))
        ci = control_index(n) * E_READY[n]
        R = min(R_UNC, max(R_CTL, R_REF * (ref_ci / ci) ** R_GAMMA))
        sv = max(SV_FLOOR, (cap(n, 6) / cap(REF, 6)) * E_READY[n])
        w = C_LAND[n] * S + A_AIR[n]
        p[n] = dict(S=S, d=d, R=R, q=q_onward(R), sv=sv, w=w,
                    C=C_LAND[n], A=A_AIR[n], ci=ci)
    return p


def g_of(p, D):
    return min(G_BASE[D] * p["sv"], G_CAP)


def d_eff(p):
    """Eventual (long-window) probability that an importation event surfaces as
    a confirmed case, by prompt detection or by later chain recognition."""
    return p["d"] + (1 - p["d"]) * p["q"] * g_of(p, 3)


# -------------------------------------------------------------- calibration
def calibrate(series, params, uga):
    """Two routes to the POOLED nine-neighbour detected-appearance rate per
    source confirmed case; blended 50/50."""
    # -- route (ii): direct zero-observation over the whole outbreak ---------
    n_src = (cum_on(series, ANCHOR) - cum_on(series, dt.date(2026, 5, 14))
             + uga["cum"])
    pooled_zero_mean = 0.5 / n_src                    # Jeffreys Gamma(0.5, n)
    pooled_zero_p95 = 1.9207 / n_src                  # Gamma(0.5,1) 95th pct
    pooled_rot95 = 3.0 / n_src                        # Hanley rule of three

    # -- route (i): Uganda-corridor extrapolation ---------------------------
    n1 = (cum_on(series, dt.date(2026, 6, 21))
          - cum_on(series, dt.date(2026, 5, 14)))
    n2 = cum_on(series, uga["series_end"]) - cum_on(series, dt.date(2026, 6, 21))
    r1 = uga["imported"] / n1                          # phase 1, 15 imports
    r2_mean = 0.5 / n2                                 # phase 2, 0 imports
    r2_p95 = 1.9207 / n2
    # Uganda reference: strong control (realised R_eff ~ 0.33), high detection
    ref = dict(d=D_REF, q=q_onward(R_REF), sv=cap(REF, 6) / cap(REF, 6))
    d_eff_ref = ref["d"] + (1 - ref["d"]) * ref["q"] * min(G_BASE[3] * ref["sv"],
                                                           G_CAP)
    kappa_from_uganda = r2_mean / d_eff_ref             # per unit weight (w=1)
    sum_w_deff = sum(params[n]["w"] * d_eff(params[n]) for n in ORDER)
    pooled_corridor = kappa_from_uganda * sum_w_deff

    pooled = 0.5 * pooled_zero_mean + 0.5 * pooled_corridor
    kappa = pooled / sum_w_deff
    return dict(n_src=n_src, pooled_zero_mean=pooled_zero_mean,
                pooled_zero_p95=pooled_zero_p95, pooled_rot95=pooled_rot95,
                n1=n1, n2=n2, r1=r1, r2_mean=r2_mean, r2_p95=r2_p95,
                d_eff_ref=d_eff_ref, kappa_from_uganda=kappa_from_uganda,
                sum_w_deff=sum_w_deff, pooled_corridor=pooled_corridor,
                pooled=pooled, kappa=kappa)


# ------------------------------------------------------------------- model
def run(params, kappa, proj):
    raw = {"imported_case": {}, "local_transmission": {}}
    regime = {"imported_case": {}, "local_transmission": {}}
    detail = {}
    for n in ORDER:
        p = params[n]
        m = [proj[w] * kappa * p["w"] for w in range(4)]     # events / week
        pi_mix, pl_mix = [0.0] * 4, [0.0] * 4
        pi_reg, pl_reg = [], []
        for _, wt, mu in REGIMES:
            pi_r, pl_r = [], []
            for k in range(4):
                hi = hl = 0.0
                for w in range(k + 1):
                    D = k - w
                    gD, aD = g_of(p, D), A_DET[D]
                    hi += m[w] * mu * (1 - (1 - p["d"] * aD) * (1 - p["q"] * gD))
                    hl += m[w] * mu * p["q"] * gD
                pi_r.append(1 - math.exp(-hi))
                pl_r.append(1 - math.exp(-hl))
            pi_reg.append((wt, pi_r))
            pl_reg.append((wt, pl_r))
            for k in range(4):
                pi_mix[k] += wt * pi_r[k]
                pl_mix[k] += wt * pl_r[k]
        raw["imported_case"][n] = pi_mix
        raw["local_transmission"][n] = pl_mix
        regime["imported_case"][n] = pi_reg
        regime["local_transmission"][n] = pl_reg
        detail[n] = dict(m=m, events=sum(m))
    return raw, regime, detail


MIN_P = 0.01      # rare-event floor: keep values interior, never 0.00


def post_process(raw):
    out = {"imported_case": {}, "local_transmission": {}}
    for n in ORDER:
        imp = [max(MIN_P, round(v + 1e-9, 2)) for v in raw["imported_case"][n]]
        loc = [max(MIN_P, round(v + 1e-9, 2)) for v in raw["local_transmission"][n]]
        for k in range(1, 4):
            imp[k] = max(imp[k], imp[k - 1])
            loc[k] = max(loc[k], loc[k - 1])
        for k in range(4):
            loc[k] = min(loc[k], imp[k])
        out["imported_case"][n] = imp
        out["local_transmission"][n] = loc
    return out


def any_independent(raw, ev, k):
    prod = 1.0
    for n in ORDER:
        prod *= (1 - raw[ev][n][k])
    return 1 - prod


def any_regime_consistent(regime, ev, k):
    """Aggregate WITHIN each control regime, then mix -- the regime-correlated
    counterpart of the independence formula (reported for comparison)."""
    tot = 0.0
    for j, (_, wt, _) in enumerate(REGIMES):
        prod = 1.0
        for n in ORDER:
            prod *= (1 - regime[ev][n][j][1][k])
        tot += wt * (1 - prod)
    return tot


def any_published(final, raw, ev, k):
    a = any_independent(raw, ev, k)
    col = [final[ev][n][k] for n in ORDER]
    return round(min(max(a, max(col)), sum(col)) + 1e-9, 2)


HDR = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
       "neighbour_country", "event", "horizon", "horizon_date", "probability"]


def write_csv(final, raw, path):
    rows = []
    for n in ORDER + ["ANY_NEIGHBOUR"]:
        for ev in ("imported_case", "local_transmission"):
            for k, hd in enumerate(HORIZONS):
                p = (any_published(final, raw, ev, k) if n == "ANY_NEIGHBOUR"
                     else final[ev][n][k])
                rows.append([FORECAST_DATE.isoformat(), ANCHOR.isoformat(),
                             (hd - ANCHOR).days, SOURCES, n, ev,
                             f"+{k+1}", hd.isoformat(), f"{p:.2f}"])
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(HDR)
        w.writerows(rows)
    return rows


def self_check(rows, final, raw):
    ok = True

    def bad(msg):
        nonlocal ok
        ok = False
        print("  FAIL:", msg)

    if len(rows) != 80:
        bad(f"row count {len(rows)} != 80")
    for n in ORDER:
        for ev in ("imported_case", "local_transmission"):
            v = final[ev][n]
            if any(not (0.0 <= x <= 1.0) for x in v):
                bad(f"{n} {ev} out of [0,1]")
            if any(v[k] < v[k - 1] for k in range(1, 4)):
                bad(f"{n} {ev} not non-decreasing")
        for k in range(4):
            if final["local_transmission"][n][k] > final["imported_case"][n][k]:
                bad(f"{n} local > imported at +{k+1}")
    for ev in ("imported_case", "local_transmission"):
        for k in range(4):
            col = [final[ev][n][k] for n in ORDER]
            a = any_published(final, raw, ev, k)
            if not (max(col) - 1e-9 <= a <= sum(col) + 1e-9):
                bad(f"ANY {ev} +{k+1}: {a} outside [{max(col)}, {sum(col)}]")
        av = [any_published(final, raw, ev, k) for k in range(4)]
        if any(av[k] < av[k - 1] for k in range(1, 4)):
            bad(f"ANY {ev} not non-decreasing")
    per = {}
    for r in rows:
        per[r[4]] = per.get(r[4], 0) + 1
    if any(v != 8 for v in per.values()):
        bad(f"not 8 rows per country: {per}")
    print("  self-check:", "PASS" if ok else "FAIL")
    return ok


def main():
    series = drc_series()
    uga = uganda_evidence()
    params = build_params()
    sp = source_pressure(series)
    cal = calibrate(series, params, uga)

    print("== in-repo evidence ==")
    print(f"  DRC anchor {ANCHOR} cumulative confirmed "
          f"{cum_on(series, ANCHOR)}")
    print(f"  Uganda: cum {uga['cum']} ({uga['imported']} imported / "
          f"{uga['local']} local), last case {uga['last_case']} "
          f"({(FORECAST_DATE - uga['last_case']).days} d before forecast_date), "
          f"snapshot {uga['snap_date']}, active contacts "
          f"{uga['contacts_active']}, admissions {uga['admissions']}, "
          f"travellers screened {uga['screened']}")

    print("\n== source pressure ==")
    print("  raw weekly confirmed increments (6):", sp["inc"])
    print("  backlog-adjusted increments        :",
          [round(v) for v in sp["adj"]])
    print(f"  raw fit      growth {sp['g_raw']:.3f} base {sp['base_raw']:.0f} "
          f"proj {[round(v) for v in sp['proj_raw']]}")
    print(f"  adjusted fit growth {sp['g_adj']:.3f} base {sp['base_adj']:.0f} "
          f"proj {[round(v) for v in sp['proj_adj']]}")
    print(f"  blended ({W_ADJ:.2f} adj) proj +1..+4 "
          f"{[round(v) for v in sp['proj']]} total {round(sum(sp['proj']))}")

    print("\n== calibration ==")
    print(f"  route (ii) pooled zero-observation: {cal['n_src']} source "
          f"confirmed cases, 0 neighbour cases")
    print(f"     Jeffreys mean {cal['pooled_zero_mean']:.3e}/case, "
          f"95th pct {cal['pooled_zero_p95']:.3e}, "
          f"rule-of-three {cal['pooled_rot95']:.3e}")
    print(f"  route (i)  Uganda corridor: phase1 n={cal['n1']} 15 imports "
          f"-> {cal['r1']:.4f}/case; phase2 n={cal['n2']} 0 imports "
          f"-> mean {cal['r2_mean']:.3e} (95th {cal['r2_p95']:.3e})")
    print(f"     d_eff(reference) {cal['d_eff_ref']:.3f}, kappa_UG "
          f"{cal['kappa_from_uganda']:.3e}, sum w*d_eff "
          f"{cal['sum_w_deff']:.4f} -> pooled {cal['pooled_corridor']:.3e}")
    print(f"  blended pooled detected rate {cal['pooled']:.3e}/case  "
          f"(kappa = {cal['kappa']:.3e} per unit weight)")
    print(f"  phase-1 Uganda rate is {cal['r1']/cal['pooled']:.0f}x the "
          f"blended pooled rate")

    print("\n== per-neighbour parameters ==")
    print(f"  {'country':26s} {'C':>6} {'S':>5} {'A':>6} {'w':>6} {'d':>5} "
          f"{'R':>5} {'q':>5} {'sv':>5} {'dEff':>5}")
    for n in ORDER:
        p = params[n]
        print(f"  {n:26s} {p['C']:6.3f} {p['S']:5.2f} {p['A']:6.3f} "
              f"{p['w']:6.3f} {p['d']:5.2f} {p['R']:5.2f} {p['q']:5.2f} "
              f"{p['sv']:5.2f} {d_eff(p):5.2f}")

    raw, regime, detail = run(params, cal["kappa"], sp["proj"])
    print("\n== expected importation EVENTS over 4 weeks (regime 'controls hold') ==")
    for n in ORDER:
        print(f"  {n:26s} {detail[n]['events']:.3f}")
    print(f"  {'TOTAL':26s} {sum(detail[n]['events'] for n in ORDER):.3f}")

    print("\n== unrounded mixture probabilities (4dp; ordering behind ties "
          "created by 2-dp rounding) ==")
    for ev in ("imported_case", "local_transmission"):
        print(f"  -- {ev}")
        for n in sorted(ORDER, key=lambda x: -raw[ev][x][3]):
            print(f"     {n:26s} "
                  + " ".join(f"{v:.4f}" for v in raw[ev][n]))

    final = post_process(raw)
    print("\n== final probabilities (cumulative, 2dp) ==")
    for ev in ("imported_case", "local_transmission"):
        print(f"  -- {ev}")
        for n in sorted(ORDER, key=lambda x: -final[ev][x][3]):
            print(f"     {n:26s} {final[ev][n]}")
        for k in range(4):
            col = [final[ev][n][k] for n in ORDER]
            print(f"     ANY +{k+1}: max {max(col):.2f} <= published "
                  f"{any_published(final, raw, ev, k):.2f} <= sum "
                  f"{sum(col):.2f}   [independence "
                  f"{any_independent(raw, ev, k):.3f}, regime-consistent "
                  f"{any_regime_consistent(regime, ev, k):.3f}]")

    out = os.path.join(SPREAD, f"{FORECAST_DATE.isoformat()}_full.csv")
    rows = write_csv(final, raw, out)
    print()
    self_check(rows, final, raw)
    print(f"wrote {len(rows)} rows -> {out}")


if __name__ == "__main__":
    main()
