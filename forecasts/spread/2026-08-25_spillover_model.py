#!/usr/bin/env python3
"""
Cross-border spillover (importation / local-transmission) risk model
2026 Bundibugyo virus (BDBV) outbreak, sources = DRC + Uganda.

forecast_date : 2026-08-25
anchor        : 2026-08-20 (Thursday).  Newest date on which the DRC cumulative
                confirmed-case figure is corroborated by BOTH in-repo paths --
                the combined daily CSV row and the INRB-UMIE per-column mirror
                recorded in DRC_numerical_data_daily_metadata.json
                (github.files[...].latest_date = 2026-08-20,
                 latest_value = 5375 confirmed / 2557 deaths / 1167 recovered).

Successor to forecasts/spread/2026-08-18_spillover_model.py.  The architecture
is unchanged -- pooled zero-observation calibration blended with a
Uganda-corridor extrapolation, SPAR-derived country parameters, backlog-robust
source projection, undetected-pipeline term, three-regime control mixture.
Five revisions this week, all documented in
reasoning/2026-08-25_spread-forecast-full.md:

  V1  ANCHOR + COLUMN-TRANSPOSITION HYGIENE.  The two newest rows of
      DRC_numerical_data_daily.csv (2026-08-21 sitrep N.99, 2026-08-22 N.100)
      carry the same column-mapping fault seen on 08-12/13/14: the grid
      extractor labels them confirmed = 2606 / 2642, below the 08-20 value of
      5375.  Monotonicity of the three cumulative series de-transposes them
      UNIQUELY:
        08-21  confirmed 5458, deaths 2606, recovered not extracted
               (5458 is the only value >= 5375; 2606 cannot be recovered
                because recovered is 1200 on 08-22)
        08-22  deaths 2642, recovered 1200, confirmed not extracted
               (neither value clears the 08-21 confirmed level)
      The de-transposed 08-21 value is used only as a CORROBORATING CHECK on
      the anchor-week trajectory (87.4/day vs 88.5/day through 08-20) and in
      the sensitivity block; the anchor itself stays on the doubly-corroborated
      08-20 row.  The anchor is a Thursday, so week +1 spans 10 days.

  V2  W_ADJ 0.65 -> 0.80.  The 2026-07-22 backlog week (week ending 07-26,
      raw +839) is now the OLDEST point in the five-week fit window, where it
      exerts maximum leverage on the fitted slope.  The raw fit therefore reads
      a DECLINE (weekly growth 0.957) purely from a reporting artefact, while
      the backlog-adjusted fit reads +4.6%/week -- which is what the realised
      series 540 -> 579 -> 640 shows.  Last week the two readings had converged
      (5% apart) and the weight was immaterial; this week they disagree about
      the SIGN of the trend, so the weight matters and belongs on the reading
      that removes a known artefact.

  V3  ROUTE (i) STALENESS DISCOUNT (replaces the fixed 50/50 blend).  The
      Uganda files are byte-identical for a fourth week (observation end
      2026-07-28, now 28 days stale), so route (i) has gained no information
      since the 08-04 run, while route (ii)'s denominator has grown by a
      further 1,933 source confirmed cases (DRC cumulative 3,442 on 07-28 ->
      5,375 at the anchor).  Blend weight on route (i) becomes
          w_i = 0.5 * exp(-Delta / TAU),  Delta = 28 d, TAU = 42 d
      TAU is WHO's two-maximal-incubation-period EVD interval (the 42-day
      end-of-outbreak criterion), i.e. the epidemiological timescale on which
      an unrefreshed EVD observation stops describing the present.
      Methodological warrant: McGough et al. PLOS Comput Biol 2020 -- a moving
      window reflects "the belief that the delay distribution of very old
      reports is no longer relevant to inform current reports".  The
      exponential form and TAU are a LABELLED STRUCTURAL PRIOR.
      w_i = 0.257, w_ii = 0.743.

  V4  EROSION REGIME WEIGHT HELD AT 0.15 on new in-repo evidence.  Confirmed
      incidence has stopped accelerating (540 -> 579 -> 640, then ~620 on the
      four observed days of the anchor week), which on its own would argue for
      cutting the weight.  Against that,
      national_suspected_cases_in_isolation has risen 570 (08-11) -> 730
      (08-15) -> 782 (08-17) -> 837 (08-19), the HIGHEST value in the entire
      series, before easing to 737 (08-20).  A record suspected-case isolation
      load alongside flat confirmed incidence is what a stretched response
      looks like.  The two readings offset; the weight is held.

  V5  PRECEDENT BASKET EXTENDED (comparators only, NOT blended into kappa).
      Post-2018 African filovirus outbreaks and their realised international
      spread now enter as a pooled modern-era comparator: DRC N.Kivu/Ituri
      2018-20 (3,470 cases; 2 detected importation events into Uganda, 4
      cases), Guinea 2021 (23), DRC N.Kivu Feb-May 2021 (12), DRC Beni Oct-Dec
      2021 (11), Uganda SVD 2022-23 (164, including Kampala transmission and
      314,603 travellers screened at PoE with 4 suspected cases all negative),
      Rwanda Marburg 2024 (66, including Rubavu -- the Goma border district).
      3,746 source cases; ZERO detected importations into any of the nine
      countries forecast here.

STRUCTURE
---------
1. Source pressure N_w = projected weekly *confirmed* incidence in DRC, from
   data/processed/.  Week +1 is 10 days long (Thursday anchor -> Sunday
   horizon) and is scaled accordingly.  Uganda contributes zero forward
   pressure (65 days case-free, 0 contacts under follow-up, 0 admissions).
2. Importation-EVENT rate for neighbour i, per source confirmed case:
        rate_i = kappa * w_i ,      w_i = C_i * S_i + A_i
   C_i land-corridor connectivity to the active zone (Uganda corridor = 1.0),
   S_i residual porosity from SPAR C11, A_i air-mediated component.
3. kappa calibrated so that sum_i rate_i * dEff_i equals the pooled
   detected-appearance rate (zero-observation posterior blended with the
   staleness-discounted Uganda-corridor extrapolation, V3).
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
  Mboussou et al., Epidemiologia 2022;3(1):7 -- DRC->Tanzania entry pathways
  IOM DTM Uganda -- 190,032 movements / 15 FMPs on the DRC border vs
      27,534 / 6 FMPs on the South Sudan border
  SSHAP 2019 Rwanda-DRC -- Goma-Gisenyi 20,000-50,000 crossings/day
  Nakiire et al., MMWR 2020;69(1) -- closing a crossing displaces flow
  CDC History of Ebola Outbreaks -- post-2018 outbreak sizes and which
      outbreaks had exported cases (Kivu 2018-20 -> Uganda 4 cases; Guinea
      2021, DRC 2021 x2, Uganda SVD 2022-23 -> none)
  Kramer et al., R Soc Open Sci 2016;3:160294 -- an international border
      multiplies between-location EVD transmission probability by beta3 ~ 0.17
  Gomes et al., PLoS Curr Outbreaks 2014 (PMC4169359) -- most African
      countries outside the affected region carried <5% short-term
      importation probability in 2014
  ECDC epidemiological update 23 Oct 2014 -- 9,936 WHO-reported West Africa
      cases as of 2014-10-19; Nigeria 20, Senegal 1, Mali first case 10-23
  Potter et al., PLOS Glob Public Health 2022;2(5):e0000428 -- Uganda's two
      2019 Kivu-era importations; PoE screening caught one of two; no
      sustained in-country transmission followed either
  Dudas et al., Nature 2017;544:309-315 -- gravity-like viral movement;
      neighbouring countries "susceptible to substantial outbreaks but at
      lower risk of introductions"
  Tuite et al., J Travel Med 2019;26(7):taz063 -- 72.4% of passengers from
      Beni/Bunia/Goma stayed within the DRC; top destinations Nairobi,
      Kinshasa, Entebbe
  Brockmann & Helbing, Science 2013;342:1337-1342 -- effective distance
  NEW WHO, Recommended criteria for declaring the end of an EVD outbreak --
      42 days = two maximal incubation periods.  Supplies TAU in V3 and the
      benchmark against which Uganda's 65 case-free days are read.
  NEW Djaafara et al., Am J Epidemiol 2021;190(4):642-651 (doi
      10.1093/aje/kwaa212) -- the 42-day criterion corresponds to
      end-of-outbreak confidence WELL BELOW 95% in most scenarios, and
      incomplete ascertainment lengthens the required wait.  Reason not to
      reclassify Uganda out of the source set on day count alone.
  NEW McGough et al., PLOS Comput Biol 2020;16(4):e1007735 -- moving-window
      weighting reflects "the belief that the delay distribution of very old
      reports is no longer relevant to inform current reports".  Warrant for
      the V3 staleness discount.
  NEW WHO DON 2023-DON433 / Lancet Glob Health 2024 -- Uganda SVD 2022-23:
      164 cases (142 confirmed, 22 probable), 77 deaths, nine districts
      including Kampala, declared over 2023-01-11; 314,603 travellers
      screened at international PoE, four suspected SUDV cases all NEGATIVE;
      no cases exported.  WHO ran preparedness in 11 regional countries.
  NEW WHO DON 2024-DON548 / CDC Marburg Rwanda 2024 -- 66 confirmed cases,
      15 deaths, declared over 2024-12-20, districts including RUBAVU (the
      Goma border district); WHO assessed the risk "low at the national,
      regional and global levels"; no exported cases.  Direct bidirectional
      evidence on the Goma-Gisenyi corridor.
"""
import csv
import datetime as dt
import json
import math
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPREAD = os.path.join(REPO, "forecasts", "spread")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
DRC_META = os.path.join(REPO, "data", "processed",
                        "DRC_numerical_data_daily_metadata.json")
UGA_CSV = os.path.join(REPO, "data", "processed", "uganda",
                       "numerical_data_uganda_cases.csv")
UGA_SNAP = os.path.join(REPO, "data", "processed", "uganda",
                        "numerical_data_uganda_numerical_values.csv")
# SPAR capacities are unchanged from the 08-04 run (WHO e-SPAR 2024); reused.
SPAR_JSON = os.path.join(SPREAD, "2026-08-04_spar_capacities.json")

FORECAST_DATE = dt.date(2026, 8, 25)
ANCHOR = dt.date(2026, 8, 20)                    # Thursday; see V1
HORIZONS = [dt.date(2026, 8, 30), dt.date(2026, 9, 6),
            dt.date(2026, 9, 13), dt.date(2026, 9, 20)]   # Sunday week-endings
WEEK_DAYS = [(HORIZONS[0] - ANCHOR).days, 7, 7, 7]        # 10, 7, 7, 7
SOURCES = "DRC;Uganda"
OUTBREAK_START = dt.date(2026, 5, 14)

# V1: uniquely-determined de-transposition of the two newest (faulted) rows.
# Used ONLY as a corroborating check and in the sensitivity block.
RECON_0821_CONFIRMED = 5458

ORDER = ["Republic of the Congo", "Central African Republic", "South Sudan",
         "Rwanda", "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]
REF = "Uganda"                                   # reference corridor / capacity


# ----------------------------------------------------------------- evidence
def drc_series():
    """Cumulative confirmed by date.  Drop rows that break monotonicity of the
    cumulative series: 2026-08-06 (corrupt "5") and 2026-08-21 / 2026-08-22
    (column-mapping fault, V1)."""
    raw, dropped = [], []
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if r.get("date") and r.get("national_cumulative_confirmed_cases"):
                raw.append((dt.date.fromisoformat(r["date"]),
                            int(r["national_cumulative_confirmed_cases"])))
    raw.sort()
    out, running = {}, -1
    for d, v in raw:
        if v < running:
            dropped.append((d, v))
            continue
        out[d] = v
        running = v
    return out, dropped


def drc_other_series(col):
    """Any other numeric column of the daily CSV, blanks skipped, no filter."""
    out = {}
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if r.get("date") and r.get(col):
                out[dt.date.fromisoformat(r["date"])] = int(r[col])
    return out


def mirror_latest():
    """The INRB-UMIE per-column mirror state recorded in the metadata -- the
    second, independent in-repo path to the anchor value."""
    meta = json.load(open(DRC_META))
    out = {}
    for f in meta["github"]["files"].values():
        out[f["column"]] = (f["latest_date"], f["latest_value"])
    return out, meta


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
    """Cumulative confirmed at `day`, linearly interpolated between bracketing
    observations when the date itself is missing.  The series is monotone
    non-decreasing after the hygiene filter, so interpolation is a mild,
    order-preserving imputation."""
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
# (2026-08-09 and 2026-08-16 are both present and both Sundays).
LAST_FULL_SUNDAY = dt.date(2026, 8, 16)


def weekly_increments(series, nweeks=6):
    """Complete Sunday-to-Sunday increments ending at LAST_FULL_SUNDAY, plus
    the partial anchor week (LAST_FULL_SUNDAY -> ANCHOR) pro-rated to seven
    days.  Also returns the *realised* (un-pro-rated) partial count, which is
    what the pipeline term consumes."""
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


# V2: the 2026-07-22 backlog week is now the OLDEST point in the five-week fit
# window, where it has maximum leverage on the slope.  The raw fit consequently
# reads a decline (growth 0.957) that is a pure reporting artefact, while the
# adjusted fit reads +4.6%/week -- consistent with the realised 540 -> 579 ->
# 640.  The two readings now disagree about the SIGN of the trend, so the
# weight is material again and belongs on the artefact-corrected reading.
W_ADJ = 0.80


def source_pressure(series):
    inc, part_raw, part_days = weekly_increments(series, nweeks=6)
    adj, hit = backlog_adjusted(inc, nweeks=6)
    g_raw, base_raw, proj_raw = loglin_project(inc[-5:])
    g_adj, base_adj, proj_adj = loglin_project(adj[-5:])
    proj = [W_ADJ * a + (1 - W_ADJ) * r for a, r in zip(proj_adj, proj_raw)]
    # week +1 spans 10 days (Thursday anchor -> Sunday horizon)
    proj_scaled = [p * WEEK_DAYS[k] / 7.0 for k, p in enumerate(proj)]
    # Pipeline: the two weeks immediately before the anchor, at their REALISED
    # counts (these importations already happened; nothing is projected).
    # w = -1 is the four-day partial anchor week, w = -2 the full week ending
    # at LAST_FULL_SUNDAY.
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
#   route is dormant (Uganda 65 days case-free, 0 contacts, in-repo).
# NEW corroboration this week (NOT a reason to move the value -- that would be
# double-counting): the 2024 Rwanda Marburg outbreak included RUBAVU, the
# district facing Goma, and produced zero detected cross-border cases into the
# DRC.  The busiest corridor in the region has now failed to carry a filovirus
# in BOTH directions within two years.
C_LAND = {
    "South Sudan": 0.20, "Rwanda": 0.15, "Burundi": 0.07,
    "Central African Republic": 0.06, "Republic of the Congo": 0.04,
    "Tanzania": 0.04, "Kenya": 0.035, "Zambia": 0.025, "Angola": 0.02,
}

# Air-mediated hazard weight (regional hub connectivity).  STRUCTURAL PRIOR,
# unchanged; empirical ordering from Tuite et al. J Travel Med 2019 (top
# destinations from Beni/Bunia/Goma/Kigali = Nairobi, Kinshasa, Entebbe; 72.4%
# of passengers from the three DRC airports stayed within the DRC, hence the
# air term is kept to ~11% of total weight).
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
R_REF = 5.0 / 15.0
R_GAMMA = 2.0
R_UNC, R_CTL = 2.0, 0.30
G_BASE = {0: 0.03, 1: 0.22, 2: 0.55, 3: 0.75}   # chain recognised within D wks
A_DET = {0: 0.55, 1: 1.0, 2: 1.0, 3: 1.0}       # importation confirmed by D wks
MAXLAG = 3
G_CAP = 0.92

# V4: three-regime control mixture, weights HELD.  Confirmed incidence has
# stopped accelerating (which argues for cutting the erosion weight) but
# national_suspected_cases_in_isolation reached 837 on 2026-08-19, the highest
# value in the whole series (which argues for raising it).  The two offset.
REGIMES = [("controls hold", 0.83, 1.0),
           ("partial erosion / new front", 0.15, 4.0),
           ("control collapse / major new corridor", 0.02, 8.0)]

# V3: staleness discount on route (i).
TAU_STALE = 42.0          # WHO EVD end-of-outbreak interval = 2 x max incubation
BLEND_BASE = 0.5          # the 50/50 weight this replaces

# Historical comparators (NOT blended into kappa; control contexts differ).
# ECDC 2014-10-23 update / WHO counts as of 2014-10-19: 3 detected neighbour
# importations (Nigeria 2014-07-20, Senegal 2014-08-29, Mali 2014-10-23) per
# 9,936 reported source cases in the uncontrolled 2014-16 West Africa epoch.
WA_IMPORTS, WA_SOURCE_CASES = 3, 9936
# V5: pooled post-2018 African filovirus outbreaks (CDC History of Ebola
# Outbreaks; WHO DON 2023-DON433; WHO DON 2024-DON548 / CDC Marburg Rwanda
# 2024) and their realised detected importations into the NINE countries
# forecast here -- zero in every case.  Uganda, the one country an importation
# was ever detected in, is a SOURCE here rather than a target.
MODERN_OUTBREAKS = [
    ("DRC North Kivu/Ituri 2018-20 (EBOV)", 3470),
    ("Guinea 2021 (EBOV)", 23),
    ("DRC North Kivu Feb-May 2021 (EBOV)", 12),
    ("DRC Beni Oct-Dec 2021 (EBOV)", 11),
    ("Uganda 2022-23 (SUDV)", 164),
    ("Rwanda 2024 (Marburg)", 66),
]
MODERN_SOURCE_CASES = sum(n for _, n in MODERN_OUTBREAKS)


def det_score(country):
    """Composite detect-an-importation capacity.  PoE screening is weighted
    least because Gostic et al. (eLife 2015) show syndromic screening misses
    ~half of infected travellers for long-incubation pathogens, and because
    Potter et al. (PLOS GPH 2022) record PoE screening catching one of the two
    realised 2019 importations into Uganda.  Corroborated again this week by
    WHO DON 2023-DON433: 314,603 travellers screened during the 2022 Uganda
    SVD outbreak yielded four suspected cases, all negative."""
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
    source confirmed case, blended with a staleness-discounted weight on the
    frozen route (V3).  Historical precedents reported alongside as
    comparators only."""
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

    # -- V3 staleness-discounted blend --------------------------------------
    stale_days = (FORECAST_DATE - uga["series_end"]).days
    w_route_i = BLEND_BASE * math.exp(-stale_days / TAU_STALE)
    w_route_ii = 1.0 - w_route_i
    pooled = w_route_ii * pooled_zero_mean + w_route_i * pooled_corridor
    kappa = pooled / sum_w_deff
    return dict(n_src=n_src, pooled_zero_mean=pooled_zero_mean,
                pooled_zero_p95=pooled_zero_p95, pooled_rot95=pooled_rot95,
                n1=n1, n2=n2, r1=r1, r2_mean=r2_mean, r2_p95=r2_p95,
                d_eff_ref=d_eff_ref, kappa_from_uganda=kappa_from_uganda,
                sum_w_deff=sum_w_deff, pooled_corridor=pooled_corridor,
                stale_days=stale_days, w_route_i=w_route_i,
                w_route_ii=w_route_ii,
                pooled=pooled, kappa=kappa,
                wa_rate=WA_IMPORTS / WA_SOURCE_CASES,
                modern_zero_mean=0.5 / MODERN_SOURCE_CASES,
                modern_rot95=3.0 / MODERN_SOURCE_CASES)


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


def run(params, kappa, sp, regimes=REGIMES):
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
        for _, wt, mu in regimes:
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
    mirror, meta = mirror_latest()
    uga = uganda_evidence()
    params = build_params()
    sp = source_pressure(series)
    cal = calibrate(series, params, uga)
    iso = drc_other_series("national_suspected_cases_in_isolation")

    print("== in-repo evidence ==")
    print(f"  dropped corrupt/faulted rows (non-monotonic cumulative): {dropped}")
    print(f"  DRC anchor {ANCHOR} ({ANCHOR.strftime('%A')}) cumulative "
          f"confirmed {cum_at(series, ANCHOR):.0f}")
    print("  mirror corroboration (DRC_numerical_data_daily_metadata.json"
          " -> github.files):")
    for col in ("national_cumulative_confirmed_cases",
                "national_cumulative_confirmed_deaths",
                "national_cumulative_recovered_cases",
                "national_suspected_cases_in_isolation"):
        d, v = mirror[col]
        print(f"     {col:46s} latest {d} = {v}")
    print(f"  V1 de-transposition check: 08-21 reconstructed confirmed "
          f"{RECON_0821_CONFIRMED} -> "
          f"{(RECON_0821_CONFIRMED - cum_at(series, LAST_FULL_SUNDAY)) / 5:.1f}"
          f"/day over 5 d, vs "
          f"{sp['part_raw'] / sp['part_days']:.1f}/day over "
          f"{sp['part_days']} d to the anchor")
    print(f"  suspected cases in isolation (last 6): "
          f"{[(str(d), iso[d]) for d in sorted(iso)[-6:]]}")
    print(f"     series maximum {max(iso.values())} on "
          f"{[str(d) for d in iso if iso[d] == max(iso.values())]}")
    print(f"  Uganda: cum {uga['cum']} ({uga['imported']} imported / "
          f"{uga['local']} local), last case {uga['last_case']} "
          f"({(FORECAST_DATE - uga['last_case']).days} d before forecast_date), "
          f"snapshot {uga['snap_date']} ("
          f"{(FORECAST_DATE - dt.date.fromisoformat(uga['snap_date'])).days} d "
          f"stale), active contacts {uga['contacts_active']}, admissions "
          f"{uga['admissions']}, travellers screened {uga['screened']}")
    print(f"     case-free days verifiable in-repo: "
          f"{(uga['series_end'] - uga['last_case']).days} "
          f"(series ends {uga['series_end']})")

    print("\n== source pressure ==")
    print(f"  partial anchor week {LAST_FULL_SUNDAY} -> {ANCHOR}: "
          f"+{sp['part_raw']:.0f} over {sp['part_days']} d "
          f"-> {sp['inc'][-1]:.0f} pro-rated")
    print("  raw weekly confirmed increments (7):",
          [round(v) for v in sp["inc"]])
    print("  backlog-adjusted increments        :",
          [round(v) for v in sp["adj"]])
    print(f"  backlog week index in window: {sp['backlog_week']} "
          f"(0 = oldest of six)")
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
          f"{round(sum(sp['proj_scaled']))} over "
          f"{sum(WEEK_DAYS)} d = {sum(sp['proj_scaled'])/sum(WEEK_DAYS):.1f}/day")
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
    print(f"  V3 staleness discount: Uganda observation ends "
          f"{uga['series_end']}, {cal['stale_days']} d before forecast_date; "
          f"tau {TAU_STALE:.0f} d -> route (i) weight "
          f"{cal['w_route_i']:.3f}, route (ii) {cal['w_route_ii']:.3f} "
          f"(was 0.500/0.500)")
    print(f"  blended pooled detected rate {cal['pooled']:.3e}/case  "
          f"(kappa = {cal['kappa']:.3e} per unit weight)")
    print(f"  comparators (NOT blended):")
    print(f"     2014-16 West Africa, realised (uncontrolled) "
          f"{cal['wa_rate']:.3e}/case = {cal['wa_rate']/cal['pooled']:.1f}x")
    print(f"     post-2018 filovirus era, zero-count on these nine: "
          f"{MODERN_SOURCE_CASES} source cases -> Jeffreys mean "
          f"{cal['modern_zero_mean']:.3e}/case = "
          f"{cal['modern_zero_mean']/cal['pooled']:.1f}x, "
          f"rule-of-three {cal['modern_rot95']:.3e}")
    for nm, nc in MODERN_OUTBREAKS:
        print(f"        {nm:38s} {nc:6d} cases, 0 detected into the nine")
    print(f"     this outbreak, Uganda corridor phase 1 (pre-hardening) "
          f"{cal['r1']:.3e}/case = {cal['r1']/cal['pooled']:.0f}x")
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
