#!/usr/bin/env python3
"""
Cross-border spillover (importation / local-transmission) risk model
2026 Bundibugyo virus (BDBV) outbreak, sources = DRC + Uganda.

forecast_date : 2026-08-18
anchor        : 2026-08-15 (latest reliable DRC INSP sitrep figure in
                data/processed/; 4,945 confirmed / 2,325 confirmed deaths,
                INSP SitRep N.93, per DRC_numerical_data_daily_metadata.json)

Successor to forecasts/spread/2026-08-11_spillover_model.py.  The architecture
is retained unchanged -- pooled zero-observation calibration blended with a
Uganda-corridor extrapolation, SPAR-derived country parameters, backlog-robust
source projection, undetected-pipeline term, three-regime control mixture.
Five revisions this week, all documented in
reasoning/2026-08-18_spread-forecast-full.md:

  V1  WEEK-ENDING INTERPOLATION (data hygiene).  The cumulative confirmed
      series is monotone but not gapless.  The 08-11 model's `cum_on` walked
      BACKWARD to the last observed value when a Sunday week-ending was
      missing, which mis-attributes an increment to the wrong week (2026-06-28
      has no row; 06-27 = 1,274 and 06-29 = 1,333).  Week-ending values are now
      linearly interpolated between the bracketing observations.  The corrupt
      2026-08-06 row (cumulative confirmed "5" between 3,973 and 4,209) is
      still dropped by the monotonicity filter.

  V2  THE DECLINE DID NOT HAPPEN -- SOURCE PRESSURE REVISED UP.  The 08-11 run
      read the anchor week as ~475 new confirmed and called a downturn
      (540 -> 540 -> 475).  With 2026-08-09 now observed (4,381) the realised
      week ending 08-09 is 579, and the six observed days of the anchor week
      (08-09 -> 08-15, +564, ~94/day) pro-rate to 658.  Backlog-adjusted the
      series reads 540 -> 540 -> 579 -> 658: incidence resumed growth rather
      than turning down.  The 4-week source projection rises 2,504 -> 2,781
      (+11%).  W_ADJ moves 0.70 -> 0.65: the 2026-07-22 backlog week has now
      aged to the edge of the five-week fit window, so the raw and adjusted
      fits no longer encode different views (2,785 vs 2,637 over four weeks, a
      5% spread against last week's 30%) and the weight is nearly immaterial.

  V3  PIPELINE USES REALISED, NOT PRO-RATED, CASE COUNTS.  The undetected
      pipeline represents importations that ALREADY happened, so the pre-anchor
      weeks now enter at their observed counts (564 over the six days
      08-09 -> 08-15, and 579 for 08-02 -> 08-09) rather than at the pro-rated
      weekly figure used for forward projection.

  V4  EROSION REGIME WEIGHT 0.14 -> 0.15.  Incidence resuming growth after a
      three-week plateau is the signal a control mixture exists to price: a
      re-expanding epidemic reaches new territory and stretches the response.
      Collapse weight held at 0.02 and its multiplier at x8 (bounded by the
      2014-16 West Africa precedent, see the 08-11 run); controls-hold
      0.84 -> 0.83.  Mean multiplier 1.56 -> 1.59.

  V5  CALIBRATION REFRESHED.  736 further source confirmed cases with still
      zero detected neighbour cases: pooled zero-observation Jeffreys mean
      1.185e-4 -> 1.009e-4 per source case.  Route (i) is re-evaluated on the
      interpolated 2026-07-28 endpoint (n2 2,312 -> 2,394).  Blended pooled
      detected-appearance rate 1.338e-4 -> ~1.22e-4.

STRUCTURE
---------
1. Source pressure N_w = projected weekly *confirmed* incidence in DRC, from
   data/processed/.  Week +1 is 8 days long (anchor Saturday, horizon Sunday)
   and is scaled accordingly.  Uganda contributes zero forward pressure.
2. Importation-EVENT rate for neighbour i, per source confirmed case:
        rate_i = kappa * w_i ,      w_i = C_i * S_i + A_i
   C_i land-corridor connectivity to the active zone (Uganda corridor = 1.0),
   S_i residual porosity from SPAR C11, A_i air-mediated component.
3. kappa calibrated so that sum_i rate_i * dEff_i equals the pooled
   detected-appearance rate (zero-observation posterior blended 50/50 with the
   Uganda-corridor extrapolation).
4. Per importation event: prompt detection+confirmation with prob d_i; sparks
   >=1 onward generation with prob q_i = 1-(1+R_i/k)^(-k), k=0.18 (Althaus
   2015); a sparked chain is recognised within D weeks with prob g_i(D).
5. Within control regime r (multiplier mu_r, weight pi_r), summing over
   forecast weeks w >= 0 and pipeline weeks w in {-1,-2}:
     P_imported(k|r) = 1-exp(-sum_w m_w*mu_r*F_i(w,k))
     P_local(k|r)    = 1-exp(-sum_w m_w*mu_r*L_i(w,k))
   with L <= F by construction for both forward and pipeline weeks, so
   P_local <= P_imported and both are non-decreasing in k, regime-wise and
   therefore after mixing.
6. ANY_NEIGHBOUR = 1 - prod_i (1-p_i) (approximate independence, as
   specified), clamped into [max_i p_i, sum_i p_i] of the published 2-dp
   values.  The regime-consistent (correlated) aggregate is also printed.

Web-sourced methods/parameters (NO current-outbreak figure comes from the web):
  Althaus, Lancet Infect Dis 2015 -- NB offspring dispersion k = 0.18
  Toth et al., Emerg Infect Dis 2015;21(8) -- branching-process outbreak risk
      from a single introduction; R ~ 2.9 untreated, R_c ~ 0.3 controlled
  Gostic et al., eLife 2015;4:e05564 -- syndromic traveller screening misses
      roughly half of infected travellers for long-incubation pathogens
  Hanley & Lippman-Hand, JAMA 1983 -- rule of three for zero numerators
  WHO e-SPAR 2024 -- country capacity scores (2026-08-04_spar_capacities.json)
  Ngwa et al., Infect Dis Poverty 2022 (PMC9716502) -- WHO Priority One/Two
      tiering of the nine DRC neighbours during the 2018-20 outbreak
  Mboussou et al., Epidemiologia 2022;3(1):7 -- DRC->Tanzania entry pathways;
      low PoE detection capacity, 12/20 Kigoma PoEs unofficial
  IOM DTM Uganda -- 190,032 movements / 15 FMPs on the DRC border vs
      27,534 / 6 FMPs on the South Sudan border
  SSHAP 2019 Rwanda-DRC -- Goma-Gisenyi 20,000-50,000 crossings/day
  Nakiire et al., MMWR 2020;69(1) -- closing a crossing displaces flow
  CDC History of Ebola Outbreaks -- 2018-20 Kivu comparator
  Kramer et al., R Soc Open Sci 2016;3:160294 -- gravity model of West African
      spread; an international border multiplies between-location transmission
      probability by beta3 ~ 0.17 (a ~6-fold reduction)
  Gomes et al., PLoS Curr Outbreaks 2014 (PMC4169359) -- GLEAM international
      spreading risk; most African countries outside the affected region
      carried <5% short-term importation probability in 2014
  ECDC epidemiological update 23 Oct 2014 -- 9,936 WHO-reported West Africa
      cases as of 2014-10-19; Nigeria 20, Senegal 1, Mali first case 10-23
  NEW Potter C, Mullen L, Ssendagire S, et al. PLOS Glob Public Health
      2022;2(5):e0000428 -- Uganda's 2019 importations from the Kivu outbreak:
      TWO importation events (June and August 2019); point-of-entry screening
      detected ONE OF TWO; NO sustained in-country transmission followed
      either.  Empirically corroborates (a) the low weight on PoE in the
      detection composite and (b) the low q anchored on Uganda's realised
      record rather than on the 2014 West Africa precedent.
  NEW Dudas et al., Nature 2017;544:309-315 -- 1,610 EBOV genomes; viral
      movement follows a classic gravity model ("intense dispersal between
      larger and closer populations"); border closures attenuated
      international dispersal only after cross-border transmission had already
      occurred; and, decisively for this model's structure, the neighbouring
      countries "were susceptible to substantial outbreaks but at LOWER RISK
      OF INTRODUCTIONS".  Supports separating a low importation hazard from a
      non-negligible conditional onward-transmission probability.
  NEW Tuite AR, Watts AG, Khan K, Bogoch II. J Travel Med 2019;26(7):taz063 --
      IATA itinerary data from Beni/Bunia/Goma (+Kigali): 72.4% of passengers
      from the three DRC airports had final destinations WITHIN the DRC, and
      the most frequent destinations from the four airports were Nairobi,
      Kinshasa and Entebbe.  Empirical anchor for the A_i ordering
      (Kenya > Republic of the Congo ~ Rwanda) and for keeping the air term a
      small minority of total weight.
  NEW Brockmann & Helbing, Science 2013;342(6164):1337-1342 -- effective
      distance: mobility-weighted rather than geographic distance predicts
      contagion arrival times.  Methodological justification for defining C_i
      on corridor flow volume discounted by travel distance to the active
      zone, rather than on border length or adjacency.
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
# SPAR capacities are unchanged from the 08-04 run (WHO e-SPAR 2024); reused.
SPAR_JSON = os.path.join(SPREAD, "2026-08-04_spar_capacities.json")

FORECAST_DATE = dt.date(2026, 8, 18)
ANCHOR = dt.date(2026, 8, 15)                    # Saturday; latest reliable DRC row
HORIZONS = [dt.date(2026, 8, 23), dt.date(2026, 8, 30),
            dt.date(2026, 9, 6), dt.date(2026, 9, 13)]  # Sunday week-endings
WEEK_DAYS = [(HORIZONS[0] - ANCHOR).days, 7, 7, 7]      # 8, 7, 7, 7
SOURCES = "DRC;Uganda"
OUTBREAK_START = dt.date(2026, 5, 14)

ORDER = ["Republic of the Congo", "Central African Republic", "South Sudan",
         "Rwanda", "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]
REF = "Uganda"                                   # reference corridor / capacity


# ----------------------------------------------------------------- evidence
def drc_series():
    """Cumulative confirmed by date.  Drop rows that break monotonicity of the
    cumulative series -- 2026-08-06 carries a corrupt extraction ("5")."""
    raw, dropped = [], []
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if r.get("date") and r.get("national_cumulative_confirmed_cases"):
                raw.append((dt.date.fromisoformat(r["date"]),
                            int(r["national_cumulative_confirmed_cases"])))
    raw.sort()
    out, running, = {}, -1
    for d, v in raw:
        if v < running:
            dropped.append((d, v))
            continue
        out[d] = v
        running = v
    return out, dropped


def uganda_evidence():
    """Uganda case series + dashboard snapshot, both in-repo."""
    last_case, cum, series_end = None, 0, None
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


def cum_at(series, day):
    """V1: cumulative confirmed at `day`, linearly interpolated between the
    bracketing observations when the date itself is missing.  The series is
    monotone non-decreasing after the hygiene filter, so interpolation is a
    mild, order-preserving imputation.  Falls back to the last observation
    when `day` is beyond the end of the series."""
    if day in series:
        return float(series[day])
    keys = sorted(series)
    before = [d for d in keys if d < day]
    after = [d for d in keys if d > day]
    if not before:
        raise KeyError(day)
    if not after:
        return float(series[before[-1]])
    a, b = before[-1], after[0]
    frac = (day - a).days / (b - a).days
    return series[a] + frac * (series[b] - series[a])


# Sunday reporting week-endings, verified against the newest in-repo dates
# (2026-08-02 and 2026-08-09 are both present and both Sundays).
LAST_FULL_SUNDAY = dt.date(2026, 8, 9)


def weekly_increments(series, nweeks=6):
    """Complete Sunday-to-Sunday increments ending at LAST_FULL_SUNDAY, plus the
    partial anchor week (LAST_FULL_SUNDAY -> ANCHOR) pro-rated to seven days.
    Also returns the *realised* (un-pro-rated) counts for the two pre-anchor
    weeks, which is what the V3 pipeline term consumes."""
    inc = []
    for i in range(nweeks, 0, -1):
        a = cum_at(series, LAST_FULL_SUNDAY - dt.timedelta(days=7 * i))
        b = cum_at(series, LAST_FULL_SUNDAY - dt.timedelta(days=7 * (i - 1)))
        inc.append(float(b - a))
    part_days = (ANCHOR - LAST_FULL_SUNDAY).days
    part_raw = cum_at(series, ANCHOR) - cum_at(series, LAST_FULL_SUNDAY)
    inc.append(part_raw * 7.0 / part_days)
    return inc, part_raw, part_days


# The 2026-07-22 sitrep raised cumulative confirmed 2,536 -> 2,905 in one day
# (+369 against a ~60-80/day background); treated as a backlog reconciliation
# belonging to earlier weeks.  BACKLOG = excess above a normal day.
BACKLOG_DAY = dt.date(2026, 7, 22)
BACKLOG_EXCESS = 369 - 70


def backlog_adjusted(inc, nweeks=6):
    """Move BACKLOG_EXCESS out of the week containing BACKLOG_DAY and spread it
    over the preceding weeks in proportion to their increments."""
    starts = [LAST_FULL_SUNDAY - dt.timedelta(days=7 * i)
              for i in range(nweeks, 0, -1)] + [LAST_FULL_SUNDAY]
    ends = [s + dt.timedelta(days=7) for s in starts]
    hit = next((j for j, (s, e) in enumerate(zip(starts, ends))
                if s < BACKLOG_DAY <= e), None)
    adj = list(map(float, inc))
    if hit is None:                      # backlog week has aged out entirely
        return [max(v, 1.0) for v in adj], hit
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


# V2: the 2026-07-22 backlog week has aged out of the five-week fit window, so
# the raw and backlog-adjusted readings no longer encode different views of the
# trajectory (four-week totals 2,785 vs 2,637, a 5% spread).  W_ADJ steps back
# toward balance, 0.70 -> 0.65; the projection is now nearly insensitive to it.
W_ADJ = 0.65


def source_pressure(series):
    inc, part_raw, part_days = weekly_increments(series, nweeks=6)
    adj, hit = backlog_adjusted(inc, nweeks=6)
    g_raw, base_raw, proj_raw = loglin_project(inc[-5:])
    g_adj, base_adj, proj_adj = loglin_project(adj[-5:])
    proj = [W_ADJ * a + (1 - W_ADJ) * r for a, r in zip(proj_adj, proj_raw)]
    # week +1 spans 8 days (Saturday anchor -> Sunday horizon)
    proj_scaled = [p * WEEK_DAYS[k] / 7.0 for k, p in enumerate(proj)]
    # V3 pipeline: the two weeks immediately before the anchor, at their
    # REALISED counts (these importations already happened; nothing is
    # projected).  w = -1 is the six-day anchor week, w = -2 the full week
    # ending at LAST_FULL_SUNDAY.
    pipeline = {-1: float(part_raw), -2: float(adj[-2])}
    return dict(inc=inc, adj=adj, backlog_week=hit, part_raw=part_raw,
                part_days=part_days,
                g_raw=g_raw, base_raw=base_raw, proj_raw=proj_raw,
                g_adj=g_adj, base_adj=base_adj, proj_adj=proj_adj,
                proj=proj, proj_scaled=proj_scaled, pipeline=pipeline)


# ------------------------------------------------------- country parameters
SPAR = json.load(open(SPAR_JSON))


def cap(country, i):
    return float(SPAR[country]["caps"][str(i)])


# Land-corridor connectivity to the presumed active-transmission zone,
# Uganda corridor = 1.0.  STRUCTURAL PRIOR, unchanged since the 08-04 run.
# Defined on mobility-weighted ("effective", Brockmann & Helbing 2013) rather
# than geographic distance, and anchored on:
#   IOM DTM Uganda-side flow ratio (27,534/190,032 = 0.145) for South Sudan;
#   Goma-Gisenyi 20k-50k crossings/day discounted for ~250-500 road-km from the
#   presumed Ituri / North Kivu axis (Rwanda) and further for South Kivu (Burundi);
#   Epidemiologia 2022 DRC->Tanzania (15,000+ arrivals in 2018, Kigoma lake route);
#   Kasumbalesa ~500-700 trucks/day but >1,500 km from the active zone (Zambia);
#   Kinshasa-Brazzaville high volume but requires the epidemic to reach Kinshasa
#   first (Republic of the Congo);
#   Kenya has no DRC land border -- its land route is Uganda-mediated and that
#   route is dormant (Uganda 58 days case-free, 0 contacts, in-repo).
C_LAND = {
    "South Sudan": 0.20, "Rwanda": 0.15, "Burundi": 0.07,
    "Central African Republic": 0.06, "Republic of the Congo": 0.04,
    "Tanzania": 0.04, "Kenya": 0.035, "Zambia": 0.025, "Angola": 0.02,
}

# Air-mediated hazard weight (regional hub connectivity).  STRUCTURAL PRIOR,
# unchanged, but now with an empirical anchor: Tuite et al. J Travel Med 2019
# found the most frequent destinations from Beni/Bunia/Goma/Kigali were
# Nairobi, Kinshasa and Entebbe, and that 72.4% of passengers from the three
# DRC airports stayed within the DRC -- hence Kenya highest, and the air term
# kept to ~11% of total weight so land routes remain dominant.  This term is
# what keeps the most remote neighbours interior rather than at zero.
A_AIR = {
    "Kenya": 0.030, "Republic of the Congo": 0.025, "Rwanda": 0.022,
    "Angola": 0.018, "Tanzania": 0.012, "Zambia": 0.012,
    "South Sudan": 0.010, "Burundi": 0.010, "Central African Republic": 0.006,
}

# EVD-specific readiness multiplier tempering the SELF-REPORTED SPAR scores,
# from Ngwa et al. Infect Dis Poverty 2022 and Mboussou et al. Epidemiologia 2022.
E_READY = {
    "Rwanda": 1.05, "Kenya": 1.00, "Burundi": 0.95, "Zambia": 0.90,
    "South Sudan": 0.85, "Republic of the Congo": 0.75, "Tanzania": 0.72,
    "Central African Republic": 0.70, "Angola": 0.65,
}

K_DISP = 0.18                       # NB dispersion, Althaus 2015
D_REF = 0.75                        # Uganda reference prompt-detection prob
DET_GAMMA = 2.5                     # stretch on compressed SPAR scores
DET_FLOOR, DET_CAP = 0.15, 0.80
SV_FLOOR = 0.35

# Effective reproduction number acting on an INTRODUCED case, anchored on
# Uganda's realised in-repo record (15 imported -> 5 locally acquired).
# Corroborated externally by Potter et al. PLOS GPH 2022: both 2019 Kivu-era
# importations into Uganda were contained with NO sustained transmission.
R_REF = 5.0 / 15.0
R_GAMMA = 2.0
R_UNC, R_CTL = 2.0, 0.30
G_BASE = {0: 0.03, 1: 0.22, 2: 0.55, 3: 0.75}   # chain recognised within D wks
A_DET = {0: 0.55, 1: 1.0, 2: 1.0, 3: 1.0}       # importation confirmed by D wks
MAXLAG = 3
G_CAP = 0.92

# V4: three-regime control mixture.  Erosion weight 0.14 -> 0.15 because DRC
# incidence resumed growth after a three-week plateau (540 -> 540 -> 579 -> 658
# backlog-adjusted); a re-expanding epidemic reaches new territory and stretches
# the response.  Collapse weight held at 0.02 and its multiplier at x8, bounded
# by the 2014-16 West Africa precedent (~3.0e-4 detected neighbour importations
# per reported source case in an essentially uncontrolled epoch).
REGIMES = [("controls hold", 0.83, 1.0),
           ("partial erosion / new front", 0.15, 4.0),
           ("control collapse / major new corridor", 0.02, 8.0)]

# Historical comparators (NOT blended into kappa; control contexts differ).
# ECDC 2014-10-23 update / WHO counts as of 2014-10-19: 3 detected neighbour
# importations (Nigeria 2014-07-20, Senegal 2014-08-29, Mali 2014-10-23) per
# 9,936 reported source cases in the uncontrolled 2014-16 West Africa epoch.
WA_IMPORTS, WA_SOURCE_CASES = 3, 9936
# CDC History of Ebola Outbreaks: 2018-20 Kivu, 3,470 cases, and zero detected
# importations into any of the NINE countries forecast here (Uganda, the one
# country importation was detected in, is a source rather than a target here).
KIVU_SOURCE_CASES = 3470


def det_score(country):
    """Composite detect-an-importation capacity.  PoE screening is weighted
    least because Gostic et al. (eLife 2015) show syndromic screening misses
    ~half of infected travellers for long-incubation pathogens -- and because
    Potter et al. (PLOS GPH 2022) record PoE screening catching one of the two
    realised 2019 importations into Uganda."""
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
    return min(G_BASE[min(D, MAXLAG)] * p["sv"], G_CAP)


def a_of(D):
    return A_DET[min(D, MAXLAG)]


def d_eff(p):
    """Eventual (long-window) probability that an importation event surfaces as
    a confirmed case, by prompt detection or by later chain recognition."""
    return p["d"] + (1 - p["d"]) * p["q"] * g_of(p, MAXLAG)


# -------------------------------------------------------------- calibration
def calibrate(series, params, uga):
    """Two routes to the POOLED nine-neighbour detected-appearance rate per
    source confirmed case; blended 50/50.  Historical precedents reported
    alongside as comparators only."""
    # -- route (ii): direct zero-observation over the whole outbreak ---------
    n_src = (cum_at(series, ANCHOR) - cum_at(series, OUTBREAK_START)) + uga["cum"]
    pooled_zero_mean = 0.5 / n_src                    # Jeffreys Gamma(0.5, n)
    pooled_zero_p95 = 1.9207 / n_src                  # Gamma(0.5,1) 95th pct
    pooled_rot95 = 3.0 / n_src                        # Hanley rule of three

    # -- route (i): Uganda-corridor extrapolation ---------------------------
    # Phase 2 ends at the Uganda observation end (2026-07-28), not the anchor:
    # the repo carries no Uganda observation after that date.
    n1 = (cum_at(series, dt.date(2026, 6, 21)) - cum_at(series, OUTBREAK_START))
    n2 = cum_at(series, uga["series_end"]) - cum_at(series, dt.date(2026, 6, 21))
    r1 = uga["imported"] / n1                          # phase 1, 15 imports
    r2_mean = 0.5 / n2                                 # phase 2, 0 imports
    r2_p95 = 1.9207 / n2
    ref = dict(d=D_REF, q=q_onward(R_REF), sv=1.0)
    d_eff_ref = ref["d"] + (1 - ref["d"]) * ref["q"] * min(G_BASE[MAXLAG], G_CAP)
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
                pooled=pooled, kappa=kappa,
                wa_rate=WA_IMPORTS / WA_SOURCE_CASES,
                kivu_rate=0.5 / KIVU_SOURCE_CASES)


# ------------------------------------------------------------------- model
def surface_probs(p, w, k):
    """(F, L) = probability that an importation EVENT occurring in week w has
    surfaced as (a confirmed case, recognised local transmission) by horizon k.

    w >= 0  : forecast weeks, lag D = k - w, no conditioning.
    w  < 0  : pipeline weeks.  The event already happened; it is carried
              forward only if it escaped surfacing by the anchor, so the
              probabilities are conditioned on that survival.  L <= F holds in
              both branches (pipeline branch: F = 1 - A*B, L = 1 - B, A,B <= 1).
    """
    if w >= 0:
        D = k - w
        gD, aD = g_of(p, D), a_of(D)
        F = 1 - (1 - p["d"] * aD) * (1 - p["q"] * gD)
        L = p["q"] * gD
        return F, L
    D0 = -w - 1                       # lag already elapsed at the anchor
    D = k - w                         # lag at horizon k
    g0, a0 = g_of(p, D0), a_of(D0)
    gD, aD = g_of(p, D), a_of(D)
    surv_a0, surv_g0 = 1 - p["d"] * a0, 1 - p["q"] * g0
    A = (1 - p["d"] * aD) / surv_a0 if surv_a0 > 0 else 0.0
    B = (1 - p["q"] * gD) / surv_g0 if surv_g0 > 0 else 0.0
    return 1 - A * B, 1 - B


def run(params, kappa, sp):
    raw = {"imported_case": {}, "local_transmission": {}}
    regime = {"imported_case": {}, "local_transmission": {}}
    detail = {}
    for n in ORDER:
        p = params[n]
        m = {w: sp["proj_scaled"][w] * kappa * p["w"] for w in range(4)}
        # pipeline events, thinned by the probability they escaped surfacing
        surv = {}
        for w, cases in sp["pipeline"].items():
            D0 = -w - 1
            s = (1 - p["d"] * a_of(D0)) * (1 - p["q"] * g_of(p, D0))
            m[w] = cases * kappa * p["w"] * s
            surv[w] = s
        pi_mix, pl_mix = [0.0] * 4, [0.0] * 4
        pi_reg, pl_reg = [], []
        for _, wt, mu in REGIMES:
            pi_r, pl_r = [], []
            for k in range(4):
                hi = hl = 0.0
                for w in sorted(m):
                    if w > k:
                        continue
                    F, L = surface_probs(p, w, k)
                    hi += m[w] * mu * F
                    hl += m[w] * mu * L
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
        detail[n] = dict(fwd=sum(m[w] for w in range(4)),
                         pipe=sum(m[w] for w in m if w < 0), surv=surv)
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
    series, dropped = drc_series()
    uga = uganda_evidence()
    params = build_params()
    sp = source_pressure(series)
    cal = calibrate(series, params, uga)

    print("== in-repo evidence ==")
    print(f"  dropped corrupt rows (non-monotonic cumulative): {dropped}")
    print(f"  DRC anchor {ANCHOR} ({ANCHOR.strftime('%A')}) cumulative "
          f"confirmed {cum_at(series, ANCHOR):.0f}")
    print(f"  Uganda: cum {uga['cum']} ({uga['imported']} imported / "
          f"{uga['local']} local), last case {uga['last_case']} "
          f"({(FORECAST_DATE - uga['last_case']).days} d before forecast_date), "
          f"snapshot {uga['snap_date']} ("
          f"{(FORECAST_DATE - dt.date.fromisoformat(uga['snap_date'])).days} d "
          f"stale), active contacts {uga['contacts_active']}, admissions "
          f"{uga['admissions']}, travellers screened {uga['screened']}")

    print("\n== source pressure ==")
    print(f"  partial anchor week {LAST_FULL_SUNDAY} -> {ANCHOR}: "
          f"+{sp['part_raw']:.0f} over {sp['part_days']} d "
          f"-> {sp['inc'][-1]:.0f} pro-rated")
    print("  raw weekly confirmed increments (7):",
          [round(v) for v in sp["inc"]])
    print("  backlog-adjusted increments        :",
          [round(v) for v in sp["adj"]])
    print(f"  raw fit      growth {sp['g_raw']:.3f} base {sp['base_raw']:.0f} "
          f"proj {[round(v) for v in sp['proj_raw']]} "
          f"tot {round(sum(sp['proj_raw']))}")
    print(f"  adjusted fit growth {sp['g_adj']:.3f} base {sp['base_adj']:.0f} "
          f"proj {[round(v) for v in sp['proj_adj']]} "
          f"tot {round(sum(sp['proj_adj']))}")
    print(f"  blended ({W_ADJ:.2f} adj) proj +1..+4 "
          f"{[round(v) for v in sp['proj']]} total {round(sum(sp['proj']))}")
    print(f"  week-length scaled ({WEEK_DAYS}) "
          f"{[round(v) for v in sp['proj_scaled']]} total "
          f"{round(sum(sp['proj_scaled']))}")
    print(f"  pipeline weeks (realised pre-anchor source cases): "
          f"{ {w: round(v) for w, v in sp['pipeline'].items()} }")

    print("\n== calibration ==")
    print(f"  route (ii) pooled zero-observation: {cal['n_src']:.0f} source "
          f"confirmed cases, 0 neighbour cases")
    print(f"     Jeffreys mean {cal['pooled_zero_mean']:.3e}/case, "
          f"95th pct {cal['pooled_zero_p95']:.3e}, "
          f"rule-of-three {cal['pooled_rot95']:.3e}")
    print(f"  route (i)  Uganda corridor: phase1 n={cal['n1']:.0f} 15 imports "
          f"-> {cal['r1']:.4f}/case; phase2 n={cal['n2']:.0f} 0 imports "
          f"-> mean {cal['r2_mean']:.3e} (95th {cal['r2_p95']:.3e})")
    print(f"     d_eff(reference) {cal['d_eff_ref']:.3f}, kappa_UG "
          f"{cal['kappa_from_uganda']:.3e}, sum w*d_eff "
          f"{cal['sum_w_deff']:.4f} -> pooled {cal['pooled_corridor']:.3e}")
    print(f"  blended pooled detected rate {cal['pooled']:.3e}/case  "
          f"(kappa = {cal['kappa']:.3e} per unit weight)")
    print(f"  comparators: 2014-16 West Africa (uncontrolled) "
          f"{cal['wa_rate']:.3e}/case = {cal['wa_rate']/cal['pooled']:.1f}x; "
          f"2018-20 Kivu zero-count {cal['kivu_rate']:.3e}/case = "
          f"{cal['kivu_rate']/cal['pooled']:.1f}x; "
          f"phase-1 Uganda corridor {cal['r1']/cal['pooled']:.0f}x")
    mean_mu = sum(wt * mu for _, wt, mu in REGIMES)
    print(f"  regime mixture mean multiplier {mean_mu:.2f} -> central pooled "
          f"rate {cal['pooled']*mean_mu:.3e}/case "
          f"({cal['pooled']*mean_mu/cal['wa_rate']:.2f}x the 2014 uncontrolled "
          f"rate, {cal['pooled']*mean_mu/cal['pooled_rot95']:.2f}x the "
          f"rule-of-three bound)")
    for name, wt, mu in REGIMES:
        print(f"     {name:38s} w={wt:.2f} mu={mu:>4.1f} -> "
              f"{cal['pooled']*mu:.3e}/case "
              f"({cal['pooled']*mu/cal['wa_rate']:.2f}x 2014)")

    print("\n== per-neighbour parameters ==")
    print(f"  {'country':26s} {'C':>6} {'S':>5} {'A':>6} {'w':>6} {'d':>5} "
          f"{'R':>5} {'q':>5} {'sv':>5} {'dEff':>5}")
    for n in ORDER:
        p = params[n]
        print(f"  {n:26s} {p['C']:6.3f} {p['S']:5.2f} {p['A']:6.3f} "
              f"{p['w']:6.3f} {p['d']:5.2f} {p['R']:5.2f} {p['q']:5.2f} "
              f"{p['sv']:5.2f} {d_eff(p):5.2f}")
    print(f"  {'TOTAL w':26s} {sum(params[n]['w'] for n in ORDER):20.3f}")

    raw, regime, detail = run(params, cal["kappa"], sp)
    print("\n== expected importation EVENTS in window (regime 'controls hold') ==")
    print(f"  {'country':26s} {'forecast':>9} {'pipeline':>9} {'total':>9}")
    tf = tp = 0.0
    for n in ORDER:
        tf += detail[n]["fwd"]
        tp += detail[n]["pipe"]
        print(f"  {n:26s} {detail[n]['fwd']:9.4f} {detail[n]['pipe']:9.4f} "
              f"{detail[n]['fwd']+detail[n]['pipe']:9.4f}")
    print(f"  {'TOTAL':26s} {tf:9.4f} {tp:9.4f} {tf+tp:9.4f}")
    print(f"  under the regime mixture: {(tf+tp)*mean_mu:.3f} expected "
          f"importation events into the nine neighbours")

    print("\n== unrounded mixture probabilities (4dp) ==")
    for ev in ("imported_case", "local_transmission"):
        print(f"  -- {ev}")
        for n in sorted(ORDER, key=lambda x: -raw[ev][x][3]):
            print(f"     {n:26s} " + " ".join(f"{v:.4f}" for v in raw[ev][n]))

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
