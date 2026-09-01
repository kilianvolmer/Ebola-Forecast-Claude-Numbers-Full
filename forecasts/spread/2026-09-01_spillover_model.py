#!/usr/bin/env python3
"""
Cross-border spillover (importation / local-transmission) risk model
2026 Bundibugyo virus (BDBV) outbreak, sources = DRC + Uganda.

forecast_date : 2026-09-01 (Tuesday, run context)
anchor        : 2026-08-30 (Sunday).  Newest date on which the DRC cumulative
                confirmed-case figure is determined from `data/processed/`.
                The 2026-08-30 row (INSP SitRep N.108) is column-faulted --
                the grid extractor labels it confirmed = 39, recovered = 6100 --
                and the monotone de-transposition rule fixes it UNIQUELY to
                confirmed = 6100 (V1).  Corroborated by the doubly-pathed
                2026-08-28 row (5,945 confirmed / 2,862 deaths / 1,327
                recovered / 896 in isolation), which is carried BOTH by the
                combined daily CSV and by the INRB-UMIE per-column mirror
                recorded in DRC_numerical_data_daily_metadata.json
                (github.files[...].latest_date = 2026-08-28).

Successor to forecasts/spread/2026-08-25_spillover_model.py.  The architecture
is unchanged -- pooled zero-observation calibration blended with a
Uganda-corridor extrapolation, SPAR-derived country parameters, backlog-robust
source projection, undetected-pipeline term, three-regime control mixture.
Seven revisions this week, all documented in
reasoning/2026-09-01_spread-forecast-full.md:

  V1  DE-TRANSPOSITION VALIDATED OUT-OF-SAMPLE, AND PROMOTED.  The 08-25 run
      de-transposed two faulted rows and used the result only as a check:
        08-21 -> confirmed 5,458, deaths 2,606
        08-22 -> deaths 2,642, recovered 1,200, confirmed not extracted
      This week's file carries an INTACT 08-22 row: 5,514 / 2,642 / 1,200.
      Both de-transposed values are exactly right, and 5,458 falls inside the
      bracket (5,375, 5,514) as required.  That is a genuine out-of-sample test
      of the rule, so the rule is promoted from corroborating-check to
      first-class evidence.  Newly faulted rows are de-transposed the same way
      (each assignment is forced by monotonicity of the three cumulative
      series plus deaths <= confirmed and recovered <= confirmed):
        08-23  deaths 2,680, recovered 1,215        (confirmed not extracted)
        08-27  deaths 2,824, recovered 1,318        (confirmed not extracted)
        08-29  deaths 2,911, recovered 1,366        (confirmed not extracted)
        08-30  confirmed 6,100; the value "39" is unassignable to ANY
               cumulative indicator (< deaths, < recovered, < cum. suspected)
               and is dropped
      The anchor is a SUNDAY, so all four horizon windows are exactly 7 days.

  V2  THE EPIDEMIC HAS TURNED.  Sunday-to-Sunday confirmed increments now read
      540 -> 579 -> 640 -> 564 -> 515 (weeks ending 08-02 .. 08-30): two
      consecutive declines, the first of the outbreak, -12% then -9%.  The
      log-linear fit reads -1.2%/week where last week it read +4.6%/week.
      The 2026-07-22 backlog week has aged out of the five-week fit window
      entirely, so raw and backlog-adjusted fits are IDENTICAL and W_ADJ is
      immaterial this week (it is retained only for continuity).

  V3  RETROSPECTIVE MULTIPLICATIVE BIAS CORRECTION on the source projection.
      Five completed back-tests of this model's own +1 source projections give
      a geometric-mean projected/realised ratio of 1.145 -- a persistent ~15%
      over-projection.  Applied at HALF strength, 1.145^-0.5 = 0.934.
      Warrant: Rumack, Tibshirani & Rosenfeld, PLOS Comput Biol 2022;18(12):
      e1010771 -- recalibrate a black-box forecaster from retrospective
      forecast/observation pairs; their ensemble carries a deliberate "null"
      (no-correction) component to prevent overfitting when few training
      points are available, which is the warrant for half strength rather
      than full.  The half-strength exponent is a LABELLED STRUCTURAL CHOICE.

  V4  GEOGRAPHIC PRIOR REPLACED BY SOURCED GEOGRAPHY.  WHO DON 2026-DON616
      (published 2026-08-28) names SIX affected DRC provinces and their
      affected-health-zone counts: Ituri (28), North Kivu (15), Tshopo (7),
      Haut-Uele (6), Bas-Uele (3), South Kivu (1).  Two of these were not in
      the previous "presumed Ituri / North Kivu axis" prior at all.  The C_i
      SHARES are re-cut accordingly.  Only the shares carry meaning: the C:A
      ratio is the one thing the LEVEL of C controls (kappa absorbs a uniform
      rescaling of the whole weight vector w, but not of C alone), so after
      re-cutting, C is rescaled to hold the AIR SHARE of total weight at
      11.4% -- exactly its value in every prior run, where it is justified by
      Tuite et al. (72.4% of passengers from the eastern DRC airports stay
      inside the DRC).  On that common scale the moves read directly:
        South Sudan  0.200 -> 0.222   Ituri (the dominant focus) AND Haut-Uele
                                      both abut it
        CAR          0.060 -> 0.086   Bas-Uele is newly named affected and
                                      borders CAR's Mbomou / Haut-Mbomou
        Rep. Congo   0.040 -> 0.042   Tshopo (Kisangani) is on the Congo
                                      River corridor toward Brazzaville
        Rwanda       0.150 -> 0.111   North Kivu is affected but the named
                                      health zones (Biena, Manguredjipa,
                                      Mutwanga) are the Beni/Lubero/Rwenzori
                                      belt, ~250-350 km north of Goma-Gisenyi
        Burundi      0.070 -> 0.052   South Kivu affected, but ONE health zone
        Tanzania     0.040 -> 0.031   ditto; Tanganyika province not affected
        Kenya        0.035 -> 0.029   no DRC land border; unchanged in kind
        Zambia       0.025 -> 0.017   Haut-Katanga still unaffected
        Angola       0.020 -> 0.013   Kasai / Kwango still unaffected
      Independently corroborated by the same DON naming "Uganda, the Central
      African Republic and South Sudan ... of particular concern for
      importation".  Only GEOGRAPHY is taken from the web; no case, death or
      risk figure is.

  V5  ZERO-NEIGHBOUR-CASE STATE VERIFIED, no longer framing-derived.  WHO DON
      2026-DON616 lists confirmed cases in DRC, Uganda, France (1) and Germany
      (2, diagnosed in DRC and treated in Germany) and in no other country.
      None of the nine land neighbours has a confirmed case, which is the
      constraint route (ii) rests on.  The three European cases are non-
      adjacent air/medevac cases, excluded from the neighbour set per the task
      framing -- but they are also a reason NOT to push the zero-observation
      estimate below the Jeffreys mean: this outbreak demonstrably exports
      internationally, just not (yet) across a land border.

  V6  EROSION REGIME WEIGHT 0.15 -> 0.18.  Genuinely two-sided.  Against:
      national confirmed incidence has now declined for two consecutive weeks.
      For: national_suspected_cases_in_isolation reached 896 on 2026-08-28,
      a new series maximum (previous 837 on 08-19); and WHO's 2026-08-28
      assessment rates DRC risk "very high ... due to ongoing transmission and
      the continued expansion of the outbreak into new health zones", rates
      risk in bordering countries "high", and the PHEIC declared 2026-05-17
      remains in force.  A national decline coexisting with continued
      geographic expansion IS the "new front" regime.  Mean multiplier
      1.59 -> 1.68.

  V7  MODERN PRECEDENT BASKET EXTENDED (comparators only, NOT blended into
      kappa) with the two most recent African filovirus outbreaks:
      Uganda 2025 SVD (14 cases: 12 confirmed + 2 probable; declared over
      2025-04-26; no exported cases -- WHO DON 2025-DON566) and DRC
      Kasai/Bulape 2025 EBOV (64 cases: 53 confirmed + 11 probable; declared
      over 2025-12-01; no exported cases -- WHO DON 2025-DON589).
      Pooled modern basket 3,746 -> 3,824 source cases, still ZERO detected
      importations into any of the nine countries forecast here.

FRAME NOTE (does not change this CSV; see reasoning section 2 and the
SCENARIO block printed by this script).  WHO declared the Uganda arm of this
outbreak OVER on 2026-08-26, six days before forecast_date, after a 42-day
countdown (last confirmed case 2026-06-21; last patient discharged
2026-07-16).  Every figure in that declaration matches the in-repo Uganda
files exactly (20 confirmed, 15 imported, 5 local, 18 recoveries, 2 deaths).
The task specifies source_countries = DRC;Uganda and the nine-country
neighbour set, and the repository -- the designated source of outbreak data --
carries no declaration, so the published CSV keeps the specified frame.
Uganda's forward source pressure is zero either way, so the DRC-driven hazard
is unaffected.  What the alternative frame WOULD change is the target set:
sources = DRC alone; Uganda enters as a tenth-and-highest-risk neighbour and
Kenya leaves (Kenya borders Uganda, not DRC).  That table is computed and
printed below as a scenario, and is the top item for the next round.

STRUCTURE
---------
1. Source pressure N_w = projected weekly *confirmed* incidence in DRC, from
   data/processed/.  The anchor is a Sunday, so every week is 7 days and no
   pro-rating is needed.  Uganda contributes zero forward pressure.
2. Importation-EVENT rate for neighbour i, per source confirmed case:
        rate_i = kappa * w_i ,      w_i = C_i * S_i + A_i
   C_i land-corridor connectivity to the ACTIVE zone (Uganda corridor = 1.0),
   S_i residual porosity from SPAR C11, A_i air-mediated component.
3. kappa calibrated so that sum_i rate_i * dEff_i equals the pooled
   detected-appearance rate (zero-observation posterior blended with the
   staleness-discounted Uganda-corridor extrapolation).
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

Web-sourced methods/parameters.  NO current-outbreak case, death, incidence
or risk PROBABILITY comes from the web.  V4/V5/V6 take current-outbreak
GEOGRAPHY, the international case-distribution STATE, and WHO's qualitative
RISK POSTURE from WHO DON 2026-DON616 -- all explicitly flagged, none
converted into a number by anything other than my own documented judgment.
  Althaus, Lancet Infect Dis 2015 -- NB offspring dispersion k = 0.18
  Toth et al., Emerg Infect Dis 2015;21(8) -- branching-process outbreak risk
      from a single introduction; R ~ 2.9 untreated, R_c ~ 0.3 controlled
  Gostic et al., eLife 2015;4:e05564 -- syndromic traveller screening misses
      roughly half of infected travellers for long-incubation pathogens
  Hanley & Lippman-Hand, JAMA 1983 -- rule of three for zero numerators
  WHO e-SPAR 2024 -- country capacity scores (2026-08-04_spar_capacities.json)
  Ngwa et al., Infect Dis Poverty 2022 -- WHO Priority One/Two tiering
  Mboussou et al., Epidemiologia 2022;3(1):7 -- DRC->Tanzania entry pathways
  IOM DTM Uganda -- 190,032 movements / 15 FMPs on the DRC border vs
      27,534 / 6 FMPs on the South Sudan border
  SSHAP 2019 Rwanda-DRC -- Goma-Gisenyi 20,000-50,000 crossings/day
  Nakiire et al., MMWR 2020;69(1) -- closing a crossing displaces flow
  CDC History of Ebola Outbreaks -- post-2018 outbreak sizes / exported cases
  Kramer et al., R Soc Open Sci 2016;3:160294 -- an international border
      multiplies between-location EVD transmission probability by beta3 ~ 0.17
  Gomes et al., PLoS Curr Outbreaks 2014 -- most African countries outside
      the affected region carried <5% short-term importation probability
  ECDC epidemiological update 23 Oct 2014 -- 9,936 WHO-reported West Africa
      cases as of 2014-10-19; Nigeria 20, Senegal 1, Mali first case 10-23
  Potter et al., PLOS Glob Public Health 2022;2(5):e0000428 -- Uganda's two
      2019 Kivu-era importations; PoE screening caught one of two
  Dudas et al., Nature 2017;544:309-315 -- gravity-like viral movement
  Tuite et al., J Travel Med 2019;26(7):taz063 -- 72.4% of passengers from
      Beni/Bunia/Goma stayed within the DRC; top destinations Nairobi,
      Kinshasa, Entebbe
  Brockmann & Helbing, Science 2013;342:1337-1342 -- effective distance
  WHO, Recommended criteria for declaring the end of an EVD outbreak --
      42 days = two maximal incubation periods; supplies TAU
  Djaafara et al., Am J Epidemiol 2021;190(4):642-651 -- the 42-day criterion
      corresponds to end-of-outbreak confidence well below 95%
  McGough et al., PLOS Comput Biol 2020;16(4):e1007735 -- moving-window
      weighting: very old reports stop informing the present
  WHO DON 2023-DON433 -- Uganda SVD 2022-23, 164 cases, 314,603 travellers
      screened at PoE, four suspected cases all negative, no exports
  WHO DON 2024-DON548 / CDC -- Rwanda Marburg 2024, 66 cases incl. RUBAVU
      (the Goma-facing district), no exports
  NEW Rumack, Tibshirani & Rosenfeld, PLOS Comput Biol 2022;18(12):e1010771
      -- recalibrating a black-box forecaster from retrospective
      forecast/observation pairs; "null" ensemble component guards against
      overfitting on few training points.  Warrant for V3.
  NEW Otsuki & Nishiura, PLOS ONE 2016;11(9):e0163418 -- importation hazard
      modelled as lambda_i = beta / D_eff (inverse effective distance),
      corroborating the functional form of C_i; and travel restrictions in
      2014 gave only ~20% RELATIVE (<1% absolute) risk reduction, which is
      the quantitative reason PoE / border measures are treated as a weak
      countervailing driver rather than a switch.
  NEW WHO DON 2025-DON566 -- Uganda 2025 SVD, 14 cases, over 2025-04-26, no
      exports.  NEW WHO DON 2025-DON589 -- DRC Kasai/Bulape 2025 EBOV, 64
      cases, over 2025-12-01, no exports.  Both extend the modern basket.
  NEW WHO DON 2026-DON616 (2026-08-28) -- affected-province GEOGRAPHY, the
      international case-distribution STATE, and the qualitative risk posture
      (DRC "very high"; bordering countries "high"; rest of Africa and global
      "low"; Uganda, CAR and South Sudan "of particular concern for
      importation").  No numeric figure from this source enters the model.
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

FORECAST_DATE = dt.date(2026, 9, 1)
ANCHOR = dt.date(2026, 8, 30)                    # Sunday; see V1
HORIZONS = [dt.date(2026, 9, 6), dt.date(2026, 9, 13),
            dt.date(2026, 9, 20), dt.date(2026, 9, 27)]   # Sunday week-endings
WEEK_DAYS = [(HORIZONS[0] - ANCHOR).days, 7, 7, 7]        # 7, 7, 7, 7
SOURCES = "DRC;Uganda"
OUTBREAK_START = dt.date(2026, 5, 14)

ORDER = ["Republic of the Congo", "Central African Republic", "South Sudan",
         "Rwanda", "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]
REF = "Uganda"                                   # reference corridor / capacity


# ----------------------------------------------------------------- evidence
# V1.  Rows of DRC_numerical_data_daily.csv whose INSP grid extraction assigned
# values to the wrong indicator.  Each entry is (date, {column: value}) and each
# assignment below is FORCED -- no free choice remains -- by (a) monotonicity of
# the three cumulative series, (b) deaths <= confirmed and recovered <=
# confirmed, and (c) the bracketing values on neighbouring dates.  Derivation is
# re-run and printed by scripts/spread_forecast_evidence_2026-09-01.py.
DETRANSPOSED = {
    # confirmed as labelled is correct on these four; deaths landed in the
    # recovered column and the third extracted value belongs to the
    # point-in-time isolation column, so recovered is simply not extracted
    dt.date(2026, 8, 12): {"confirmed": 4665, "deaths": 2184},
    dt.date(2026, 8, 13): {"confirmed": 4727, "deaths": 2214},
    dt.date(2026, 8, 14): {"confirmed": 4843, "deaths": 2272},
    dt.date(2026, 8, 18): {"confirmed": 5208, "deaths": 2476},
    dt.date(2026, 8, 21): {"confirmed": 5458, "deaths": 2606},
    dt.date(2026, 8, 23): {"deaths": 2680, "recovered": 1215},
    dt.date(2026, 8, 27): {"deaths": 2824, "recovered": 1318},
    dt.date(2026, 8, 29): {"deaths": 2911, "recovered": 1366},
    dt.date(2026, 8, 30): {"confirmed": 6100},   # the value "39" is unassignable
}
# Row dropped outright: 2026-08-06 (SitRep N.84 grid returned daily deltas, not
# cumulatives: confirmed "5", deaths "53", recovered "3", isolation "2").
DROP_DATES = {dt.date(2026, 8, 6)}


def drc_series():
    """Cumulative confirmed by date, after de-transposition (V1).  Any residual
    row that still breaks monotonicity is dropped and reported."""
    raw, dropped = [], []
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if not r.get("date"):
                continue
            d = dt.date.fromisoformat(r["date"])
            if d in DROP_DATES:
                dropped.append((d, r["national_cumulative_confirmed_cases"],
                                "dropped: daily deltas, not cumulatives"))
                continue
            if d in DETRANSPOSED:
                v = DETRANSPOSED[d].get("confirmed")
                if v is None:
                    dropped.append((d, r["national_cumulative_confirmed_cases"],
                                    "de-transposed: confirmed not extracted"))
                    continue
                raw.append((d, v))
                continue
            if r.get("national_cumulative_confirmed_cases"):
                raw.append((d, int(r["national_cumulative_confirmed_cases"])))
    raw.sort()
    out, running = {}, -1
    for d, v in raw:
        if v < running:
            dropped.append((d, v, "dropped: non-monotonic after hygiene"))
            continue
        out[d] = v
        running = v
    return out, dropped


def drc_other_series(col):
    """Any other numeric column of the daily CSV, blanks skipped, faulted rows
    replaced by their de-transposed value where one exists."""
    key = {"national_cumulative_confirmed_deaths": "deaths",
           "national_cumulative_recovered_cases": "recovered"}.get(col)
    out = {}
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if not r.get("date"):
                continue
            d = dt.date.fromisoformat(r["date"])
            if d in DROP_DATES:
                continue
            if key and d in DETRANSPOSED:
                if key in DETRANSPOSED[d]:
                    out[d] = DETRANSPOSED[d][key]
                continue
            if r.get(col):
                out[d] = int(r[col])
    return out


def mirror_latest():
    """The INRB-UMIE per-column mirror state recorded in the metadata -- the
    second, independent in-repo path to the corroborating 08-28 row."""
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


# Sunday reporting week-endings, verified against the in-repo dates.  The anchor
# IS a Sunday this week, so there is no partial anchor week to pro-rate.
LAST_FULL_SUNDAY = ANCHOR


def weekly_increments(series, nweeks=7):
    """Complete Sunday-to-Sunday increments ending at LAST_FULL_SUNDAY."""
    inc = []
    for i in range(nweeks, 0, -1):
        a = cum_at(series, LAST_FULL_SUNDAY - dt.timedelta(days=7 * i))
        b = cum_at(series, LAST_FULL_SUNDAY - dt.timedelta(days=7 * (i - 1)))
        inc.append(float(b - a))
    return inc


# The 2026-07-22 sitrep raised cumulative confirmed 2,536 -> 2,905 in one day
# (+369 against a ~60-80/day background); treated as a backlog reconciliation
# belonging to earlier weeks.  BACKLOG = excess above a normal day.
BACKLOG_DAY = dt.date(2026, 7, 22)
BACKLOG_EXCESS = 369 - 70


def backlog_adjusted(inc, nweeks=7):
    """Move BACKLOG_EXCESS out of the week containing BACKLOG_DAY and spread it
    over the preceding weeks in proportion to their increments."""
    starts = [LAST_FULL_SUNDAY - dt.timedelta(days=7 * i)
              for i in range(nweeks, 0, -1)]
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
    """Log-linear fit to the weekly increments -> damped geometric projection.
    `damp` pulls the weekly growth factor toward 1, so a fitted DECLINE is
    extrapolated conservatively (it flattens) rather than compounded."""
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


# V2: the 2026-07-22 backlog week has aged OUT of the five-week fit window, so
# the raw and adjusted fits are identical and this weight is immaterial this
# week.  Retained at its 08-25 value for continuity and audit.
W_ADJ = 0.80

# V3: retrospective multiplicative bias correction.  Each entry is
# (run, +1 window start, +1 window end, that run's published +1 projection).
# The windows are each run's own anchor -> its +1 horizon; the realised value is
# read from the current, de-transposed in-repo series.
BACKTESTS = [
    ("2026-07-28", dt.date(2026, 7, 25), dt.date(2026, 8, 2), 877),
    ("2026-08-04", dt.date(2026, 8, 2), dt.date(2026, 8, 9), 688),
    ("2026-08-11", dt.date(2026, 8, 8), dt.date(2026, 8, 16), 654),
    ("2026-08-18", dt.date(2026, 8, 15), dt.date(2026, 8, 23), 738),
    ("2026-08-25", dt.date(2026, 8, 20), dt.date(2026, 8, 30), 886),
]
BIAS_SHRINK = 0.5          # half strength; structural choice (see V3)


def bias_correction(series):
    rows, logsum = [], 0.0
    for run, a, b, proj in BACKTESTS:
        real = cum_at(series, b) - cum_at(series, a)
        rows.append((run, a, b, (b - a).days, proj, real, proj / real))
        logsum += math.log(proj / real)
    gmean = math.exp(logsum / len(BACKTESTS))
    return rows, gmean, gmean ** (-BIAS_SHRINK)


def source_pressure(series):
    inc = weekly_increments(series, nweeks=7)
    adj, hit = backlog_adjusted(inc, nweeks=7)
    g_raw, base_raw, proj_raw = loglin_project(inc[-5:])
    g_adj, base_adj, proj_adj = loglin_project(adj[-5:])
    proj = [W_ADJ * a + (1 - W_ADJ) * r for a, r in zip(proj_adj, proj_raw)]
    bt_rows, gmean, bias_f = bias_correction(series)
    proj_bc = [p * bias_f for p in proj]
    # every horizon week is 7 days (Sunday anchor), so scaling is the identity
    proj_scaled = [p * WEEK_DAYS[k] / 7.0 for k, p in enumerate(proj_bc)]
    # Pipeline: the two REALISED weeks immediately before the anchor.  These
    # importations, if any, already happened; nothing is projected.
    pipeline = {-1: float(inc[-1]), -2: float(inc[-2])}
    return dict(inc=inc, adj=adj, backlog_week=hit,
                g_raw=g_raw, base_raw=base_raw, proj_raw=proj_raw,
                g_adj=g_adj, base_adj=base_adj, proj_adj=proj_adj,
                proj=proj, proj_bc=proj_bc, proj_scaled=proj_scaled,
                bt_rows=bt_rows, bias_gmean=gmean, bias_f=bias_f,
                pipeline=pipeline)


# ------------------------------------------------------- country parameters
SPAR = json.load(open(SPAR_JSON))


def cap(country, i):
    return float(SPAR[country]["caps"][str(i)])


# V4.  Land-corridor connectivity to the ACTIVE-transmission zone, Uganda
# corridor = 1.0.  Defined on mobility-weighted ("effective", Brockmann &
# Helbing 2013; Otsuki & Nishiura 2016) rather than geographic distance.
#
# Until this week the location of active transmission was an unevidenced
# structural prior ("presumed Ituri / North Kivu axis").  WHO DON 2026-DON616
# (2026-08-28) names the six affected provinces and their affected-health-zone
# counts -- Ituri 28, North Kivu 15, Tshopo 7, Haut-Uele 6, Bas-Uele 3, South
# Kivu 1 -- so the SHARES below are now sourced geography rather than a guess.
# The counts are used ordinally (which provinces, which is dominant), not as
# numeric weights.  Flow evidence is unchanged and still sets the scale:
#   IOM DTM Uganda-side flow ratio (27,534/190,032 = 0.145) for South Sudan;
#   Goma-Gisenyi 20k-50k crossings/day, discounted for the ~250-350 road-km
#   between Goma and the named North Kivu health zones (Rwanda);
#   Epidemiologia 2022 DRC->Tanzania (15,000+ arrivals in 2018, Kigoma lake);
#   Kasumbalesa ~500-700 trucks/day but >1,500 km from any affected province;
#   Kinshasa-Brazzaville high volume, now one province nearer via Tshopo /
#   Kisangani on the Congo River;
#   Kenya has no DRC land border -- its land route is Uganda-mediated.
# Only the SHARES carry meaning.  kappa absorbs a uniform rescaling of the whole
# weight vector w = C*S + A, but not of C alone, so the one thing the level of C
# controls is the C:A ratio.  After re-cutting the shares, C is rescaled so that
# the air term keeps 11.4% of total weight -- its value in every prior run, and
# the split Tuite et al. justify.  Values below are already on that scale, so
# they are directly comparable with the 08-25 run's C vector.
C_LAND = {
    "South Sudan": 0.222,               # Ituri (dominant) AND Haut-Uele abut it
    "Rwanda": 0.111,                    # N Kivu affected, but not the Goma belt
    "Central African Republic": 0.086,  # Bas-Uele newly affected, borders CAR
    "Burundi": 0.052,                   # South Kivu affected: ONE health zone
    "Republic of the Congo": 0.042,     # Tshopo/Kisangani -> Congo River
    "Tanzania": 0.031,                  # South Kivu lake route only
    "Kenya": 0.029,                     # no DRC land border
    "Zambia": 0.017,                    # Haut-Katanga unaffected
    "Angola": 0.013,                    # Kasai / Kwango unaffected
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

# V6: three-regime control mixture.  Erosion weight 0.15 -> 0.18 on WHO's
# 2026-08-28 "continued expansion of the outbreak into new health zones" and
# the new in-repo isolation-load maximum (896 on 08-28), against two
# consecutive weeks of declining national confirmed incidence.
REGIMES = [("controls hold", 0.80, 1.0),
           ("partial erosion / new front", 0.18, 4.0),
           ("control collapse / major new corridor", 0.02, 8.0)]

# Staleness discount on route (i) (introduced 08-25, unchanged in form).
TAU_STALE = 42.0          # WHO EVD end-of-outbreak interval = 2 x max incubation
BLEND_BASE = 0.5          # the 50/50 weight this replaces

# Historical comparators (NOT blended into kappa; control contexts differ).
WA_IMPORTS, WA_SOURCE_CASES = 3, 9936
# V7: pooled post-2018 African filovirus outbreaks and their realised detected
# importations into the NINE countries forecast here -- zero in every case.
MODERN_OUTBREAKS = [
    ("DRC North Kivu/Ituri 2018-20 (EBOV)", 3470),
    ("Guinea 2021 (EBOV)", 23),
    ("DRC North Kivu Feb-May 2021 (EBOV)", 12),
    ("DRC Beni Oct-Dec 2021 (EBOV)", 11),
    ("Uganda 2022-23 (SUDV)", 164),
    ("Rwanda 2024 (Marburg)", 66),
    ("Uganda Jan-Apr 2025 (SUDV)", 14),          # NEW, WHO DON 2025-DON566
    ("DRC Kasai/Bulape 2025 (EBOV)", 64),        # NEW, WHO DON 2025-DON589
]
MODERN_SOURCE_CASES = sum(n for _, n in MODERN_OUTBREAKS)


def det_score(country):
    """Composite detect-an-importation capacity.  PoE screening is weighted
    least because Gostic et al. (eLife 2015) show syndromic screening misses
    ~half of infected travellers for long-incubation pathogens; because Potter
    et al. (PLOS GPH 2022) record PoE screening catching one of the two
    realised 2019 importations into Uganda; because WHO DON 2023-DON433
    records 314,603 travellers screened during the 2022 Uganda SVD outbreak
    yielding four suspected cases, all negative; and because Otsuki & Nishiura
    (PLOS ONE 2016) put the relative risk reduction from 2014's travel
    restrictions at only ~20%."""
    return 0.25 * cap(country, 11) + 0.45 * cap(country, 6) + 0.30 * cap(country, 5)


def control_index(country):
    """Capacity to isolate an introduced case before it transmits."""
    return (0.40 * cap(country, 6) + 0.30 * cap(country, 8)
            + 0.30 * cap(country, 9)) / 100.0


def q_onward(R, k=K_DISP):
    return 1.0 - (1.0 + R / k) ** (-k)


def build_params(order=None, c_land=None, a_air=None, e_ready=None):
    order = order or ORDER
    c_land = c_land or C_LAND
    a_air = a_air or A_AIR
    e_ready = e_ready or E_READY
    ref_det = det_score(REF)
    ref_ci = control_index(REF)
    p = {}
    for n in order:
        S = (100.0 - cap(n, 11)) / (100.0 - cap(REF, 11))
        d = D_REF * (det_score(n) / ref_det) ** DET_GAMMA * e_ready[n]
        d = min(DET_CAP, max(DET_FLOOR, d))
        ci = control_index(n) * e_ready[n]
        R = min(R_UNC, max(R_CTL, R_REF * (ref_ci / ci) ** R_GAMMA))
        sv = max(SV_FLOOR, (cap(n, 6) / cap(REF, 6)) * e_ready[n])
        w = c_land[n] * S + a_air[n]
        p[n] = dict(S=S, d=d, R=R, q=q_onward(R), sv=sv, w=w,
                    C=c_land[n], A=a_air[n], ci=ci)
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
def calibrate(series, params, uga, order=None):
    """Two routes to the POOLED nine-neighbour detected-appearance rate per
    source confirmed case, blended with a staleness-discounted weight on the
    frozen Uganda-corridor route.  Historical precedents reported alongside as
    comparators only."""
    order = order or ORDER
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
    sum_w_deff = sum(params[n]["w"] * d_eff(params[n]) for n in order)
    pooled_corridor = kappa_from_uganda * sum_w_deff

    # -- staleness-discounted blend -----------------------------------------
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


def run(params, kappa, sp, regimes=REGIMES, order=None):
    order = order or ORDER
    raw = {"imported_case": {}, "local_transmission": {}}
    regime = {"imported_case": {}, "local_transmission": {}}
    detail = {}
    for n in order:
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


def post_process(raw, order=None):
    order = order or ORDER
    out = {"imported_case": {}, "local_transmission": {}}
    for n in order:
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


def any_independent(raw, ev, k, order=None):
    prod = 1.0
    for n in (order or ORDER):
        prod *= (1 - raw[ev][n][k])
    return 1 - prod


def any_regime_consistent(regime, ev, k, order=None):
    """Aggregate WITHIN each control regime, then mix -- the regime-correlated
    counterpart of the independence formula (reported for comparison)."""
    tot = 0.0
    for j, (_, wt, _) in enumerate(REGIMES):
        prod = 1.0
        for n in (order or ORDER):
            prod *= (1 - regime[ev][n][j][1][k])
        tot += wt * (1 - prod)
    return tot


def any_published(final, raw, ev, k, order=None):
    order = order or ORDER
    a = any_independent(raw, ev, k, order)
    col = [final[ev][n][k] for n in order]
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


# ---------------------------------------------------------------- scenario
# Alternative frame, printed only: WHO declared the Uganda arm over on
# 2026-08-26.  Under that frame sources = DRC alone, Uganda becomes a neighbour
# (the reference corridor, C = 1.0) and Kenya LEAVES the set (Kenya borders
# Uganda, not DRC).  Uganda's readiness multiplier is set to 1.15 -- above
# Rwanda's 1.05 -- on its in-repo record (15 importations detected, 5 onward
# cases, 821/831 contacts completing 21-day follow-up) plus a completed 42-day
# countdown.  Indicative only; the published CSV uses the specified frame.
ALT_ORDER = ["Republic of the Congo", "Central African Republic", "South Sudan",
             "Uganda", "Rwanda", "Burundi", "Tanzania", "Zambia", "Angola"]
ALT_C = dict(C_LAND, Uganda=1.000)
ALT_A = dict(A_AIR, Uganda=0.025)
ALT_E = dict(E_READY, Uganda=1.15)


def main():
    series, dropped = drc_series()
    mirror, meta = mirror_latest()
    uga = uganda_evidence()
    params = build_params()
    sp = source_pressure(series)
    cal = calibrate(series, params, uga)
    iso = drc_other_series("national_suspected_cases_in_isolation")
    deaths = drc_other_series("national_cumulative_confirmed_deaths")
    recov = drc_other_series("national_cumulative_recovered_cases")

    print("== in-repo evidence ==")
    print(f"  forecast_date {FORECAST_DATE} ({FORECAST_DATE.strftime('%A')})")
    print(f"  anchor        {ANCHOR} ({ANCHOR.strftime('%A')})  "
          f"DRC cumulative confirmed {cum_at(series, ANCHOR):.0f}")
    print("  V1 de-transposed rows (each assignment forced by monotonicity):")
    for d in sorted(DETRANSPOSED):
        print(f"     {d}  {DETRANSPOSED[d]}")
    print("  rows dropped:")
    for d, v, why in dropped:
        print(f"     {d}  raw confirmed={v!r}  {why}")
    print("  corroborating 08-28 row, both in-repo paths "
          "(DRC_numerical_data_daily_metadata.json -> github.files):")
    for col in ("national_cumulative_confirmed_cases",
                "national_cumulative_confirmed_deaths",
                "national_cumulative_recovered_cases",
                "national_suspected_cases_in_isolation"):
        d, v = mirror[col]
        print(f"     {col:46s} latest {d} = {v}")
    print(f"     implied 08-28 -> 08-30 rate "
          f"{(cum_at(series, ANCHOR) - 5945) / 2:.1f}/day vs "
          f"{sp['inc'][-1] / 7:.1f}/day over the whole week ending {ANCHOR}")
    print(f"  deaths (last 5): "
          f"{[(str(d), deaths[d]) for d in sorted(deaths)[-5:]]}")
    print(f"  recovered (last 5): "
          f"{[(str(d), recov[d]) for d in sorted(recov)[-5:]]}")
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
    print("  raw weekly confirmed increments (7, Sunday-to-Sunday):",
          [round(v) for v in sp["inc"]])
    print("  backlog-adjusted increments             :",
          [round(v) for v in sp["adj"]])
    print(f"  backlog week index in window: {sp['backlog_week']} "
          f"(0 = oldest of seven); fit window is the last five, so the backlog "
          f"week is {'INSIDE' if sp['backlog_week'] is not None and sp['backlog_week'] >= 2 else 'OUTSIDE'} it")
    print(f"  raw fit      growth {sp['g_raw']:.3f} base {sp['base_raw']:.0f} "
          f"proj {[round(v) for v in sp['proj_raw']]}")
    print(f"  adjusted fit growth {sp['g_adj']:.3f} base {sp['base_adj']:.0f} "
          f"proj {[round(v) for v in sp['proj_adj']]}")
    print(f"  blended ({W_ADJ:.2f} adj) proj +1..+4 "
          f"{[round(v) for v in sp['proj']]} total {round(sum(sp['proj']))}")
    print("  V3 retrospective bias correction:")
    for rn, a, b, days, proj, real, ratio in sp["bt_rows"]:
        print(f"     {rn}  {a} -> {b} ({days:2d} d)  projected {proj:5.0f}  "
              f"realised {real:6.1f}  ratio {ratio:.2f}")
    print(f"     geometric mean proj/real = {sp['bias_gmean']:.3f}; "
          f"applied at {BIAS_SHRINK:.0%} strength -> factor {sp['bias_f']:.3f}")
    print(f"  bias-corrected proj {[round(v) for v in sp['proj_bc']]} total "
          f"{round(sum(sp['proj_bc']))} over {sum(WEEK_DAYS)} d = "
          f"{sum(sp['proj_bc'])/sum(WEEK_DAYS):.1f}/day "
          f"(realised week ending {ANCHOR}: {sp['inc'][-1]/7:.1f}/day)")
    print(f"  pipeline weeks (realised pre-anchor source cases): "
          f"{ {w: round(v) for w, v in sp['pipeline'].items()} }")

    print("\n== calibration ==")
    print(f"  route (ii) pooled zero-observation: {cal['n_src']:.0f} source "
          f"confirmed cases, 0 neighbour cases (state VERIFIED, V5)")
    print(f"     Jeffreys mean {cal['pooled_zero_mean']:.3e}/case, "
          f"95th pct {cal['pooled_zero_p95']:.3e}, "
          f"rule-of-three {cal['pooled_rot95']:.3e}")
    print(f"  route (i)  Uganda corridor: phase1 n={cal['n1']:.0f} 15 imports "
          f"-> {cal['r1']:.4f}/case; phase2 n={cal['n2']:.0f} 0 imports "
          f"-> mean {cal['r2_mean']:.3e} (95th {cal['r2_p95']:.3e})")
    print(f"     d_eff(reference) {cal['d_eff_ref']:.3f}, kappa_UG "
          f"{cal['kappa_from_uganda']:.3e}, sum w*d_eff "
          f"{cal['sum_w_deff']:.4f} -> pooled {cal['pooled_corridor']:.3e}")
    print(f"  staleness discount: Uganda observation ends "
          f"{uga['series_end']}, {cal['stale_days']} d before forecast_date; "
          f"tau {TAU_STALE:.0f} d -> route (i) weight "
          f"{cal['w_route_i']:.3f}, route (ii) {cal['w_route_ii']:.3f} "
          f"(was 0.257/0.743 at 28 d)")
    print(f"  blended pooled detected rate {cal['pooled']:.3e}/case  "
          f"(kappa = {cal['kappa']:.3e} per unit weight)")
    print("  comparators (NOT blended):")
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
    print(f"  regime mixture mean multiplier {mean_mu:.2f} (was 1.59) -> "
          f"central pooled rate {cal['pooled']*mean_mu:.3e}/case "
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
    tw = sum(params[n]["w"] for n in ORDER)
    ta = sum(params[n]["A"] for n in ORDER)
    print(f"  {'TOTAL w':26s} {tw:20.3f}   (air share {ta/tw:.1%} -- held at "
          f"the 11.4% of every prior run; sum C {sum(C_LAND.values()):.3f})")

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
            print(f"     {n:26s} " + " ".join(f"{v:.4f}" for v in raw[ev][n])
                  + f"   loc/imp {raw['local_transmission'][n][3]/raw['imported_case'][n][3]:.3f}")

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

    # ---------------------------------------------------------- scenario
    print("\n== SCENARIO (printed only, NOT the published CSV) ==")
    print("  Frame: WHO declared the Uganda arm over 2026-08-26.  sources = DRC;")
    print("  Uganda enters as a neighbour (C = 1.0), Kenya leaves (no DRC border).")
    print("  kappa is NOT re-derived over the enlarged target set -- doing so")
    print("  would spread a pooled rate calibrated on the NINE countries' zero")
    print("  count across a weight base that nearly doubles, mechanically")
    print("  diluting the other eight.  Instead the eight shared neighbours keep")
    print("  their published values, and Uganda is priced off route (i)'s OWN")
    print("  direct estimate: kappa_UG = r2_mean / d_eff(ref) = "
          f"{cal['kappa_from_uganda']:.3e}, from Uganda's realised phase-2")
    print(f"  record (0 further importations over {cal['n2']:.0f} DRC source cases)."
          )
    alt_params = build_params(ALT_ORDER, ALT_C, ALT_A, ALT_E)
    ug_only = ["Uganda"]
    ug_raw, _, ug_detail = run(alt_params, cal["kappa_from_uganda"], sp,
                               order=ug_only)
    ug_final = post_process(ug_raw, ug_only)
    alt_raw = {ev: {n: (ug_raw[ev][n] if n == "Uganda" else raw[ev][n])
                    for n in ALT_ORDER} for ev in raw}
    alt_final = {ev: {n: (ug_final[ev][n] if n == "Uganda" else final[ev][n])
                      for n in ALT_ORDER} for ev in final}
    p_ug = alt_params["Uganda"]
    print(f"  Uganda parameters: C {p_ug['C']:.2f}  S {p_ug['S']:.2f}  "
          f"A {p_ug['A']:.3f}  w {p_ug['w']:.3f}  d {p_ug['d']:.2f}  "
          f"R {p_ug['R']:.2f}  q {p_ug['q']:.2f}  dEff {d_eff(p_ug):.2f}; "
          f"expected importation events {ug_detail['Uganda']['fwd'] + ug_detail['Uganda']['pipe']:.3f}")
    for ev in ("imported_case", "local_transmission"):
        print(f"  -- {ev}")
        for n in sorted(ALT_ORDER, key=lambda x: -alt_raw[ev][x][3]):
            print(f"     {n:26s} {alt_final[ev][n]}   "
                  f"(unrounded +4 {alt_raw[ev][n][3]:.4f})")
        print(f"     ANY_NEIGHBOUR (alt frame): "
              f"{[any_published(alt_final, alt_raw, ev, k, ALT_ORDER) for k in range(4)]}")
    print(f"  (DRC-only source cases since outbreak start: "
          f"{cum_at(series, ANCHOR) - cum_at(series, OUTBREAK_START):.0f}; "
          f"Uganda's 20 would leave the source denominator)")

    out = os.path.join(SPREAD, f"{FORECAST_DATE.isoformat()}_full.csv")
    rows = write_csv(final, raw, out)
    print()
    self_check(rows, final, raw)
    print(f"wrote {len(rows)} rows -> {out}")


if __name__ == "__main__":
    main()
