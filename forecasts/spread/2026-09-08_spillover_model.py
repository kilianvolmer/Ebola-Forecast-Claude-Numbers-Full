#!/usr/bin/env python3
"""
Cross-border spillover (importation / local-transmission) risk model
2026 Bundibugyo virus (BDBV) outbreak, sources = DRC + Uganda.

forecast_date : 2026-09-08 (Tuesday, run context)
anchor        : 2026-09-05 (Saturday).  Newest DRC date in data/processed/.
                DRC cumulative confirmed 6,604 / deaths 3,175 / recovered
                1,548 / suspected-in-isolation 851, and -- new this week --
                ALL FOUR of those values are carried by BOTH in-repo paths:
                the combined daily CSV and the INRB-UMIE per-column mirror
                recorded in DRC_numerical_data_daily_metadata.json
                (github.files[...].latest_date = 2026-09-05 for confirmed
                cases, confirmed deaths, recovered cases and isolation).

Successor to forecasts/spread/2026-09-01_spillover_model.py.  Architecture
unchanged -- pooled zero-observation calibration blended with a
Uganda-corridor extrapolation, SPAR-derived country parameters, source
projection, undetected-pipeline term, three-regime control mixture.  Six
revisions this week, all documented in
reasoning/2026-09-08_spread-forecast-full.md:

  V1  THE INSP FEED IS REPAIRED; THE ANCHOR IS DOUBLY PATHED.  For six
      consecutive rounds the combined daily CSV arrived with values
      mis-assigned across indicator columns, and the 09-01 run had to
      reconstruct nine rows by a uniqueness proof in order to anchor at all.
      This week's file is CLEAN: 107 dated rows, cumulative confirmed,
      deaths and recovered all monotone non-decreasing, deaths <= confirmed
      and recovered <= confirmed on every row, and no de-transposition of any
      kind is applied by this script (DETRANSPOSED is empty).  Every one of
      last week's nine reconstructions is verified against the repaired file
      by scripts/spread_forecast_evidence_2026-09-08.py section 1 -- including
      the anchor value the 09-01 run had to infer, 2026-08-30 confirmed =
      6,100, which the repaired file now carries directly.  The mirror has
      also caught up from 2026-08-28 to 2026-09-05, so the anchor row itself
      is doubly pathed.  This retires the "the anchor is single-path" item
      that headed last week's uncertainty list.

  V2  DAY-OF-WEEK COMPLETION FACTOR FOR THE PARTIAL ANCHOR WEEK, AND THE TURN
      HAS NOT HELD.  The anchor is a SATURDAY, so the reporting week ending
      2026-09-06 is observed for six of its seven days (Mon 08-31 .. Sat
      09-05, +504 confirmed).  Pro-rating x7/6 assumes every weekday carries
      an equal share.  It does not: a Poisson log-linear fit to the daily
      increments (trend + day-of-week factors, normalised to mean 1) makes
      SUNDAY the lowest reporting day of the week, and the estimate is stable
      across three fit windows:
          window from 2026-07-13 (n=47):  Sun 0.882, Mon-Sat share 0.8741
          window from 2026-08-06 (n=30):  Sun 0.875, Mon-Sat share 0.8749
          window from 2026-08-16 (n=21):  Sun 0.863, Mon-Sat share 0.8767
      The missing day is exactly the low day, so the naive factor 6/7 =
      0.8571 understates what has already been observed.  Using the
      widest-window completion factor 0.8741 the week ending 2026-09-06
      nowcasts to 504 / 0.8741 = 577, against 588 for the naive pro-rate.
      Warrant: Buckingham-Jeffery et al., BMC Public Health 2017;17:477 --
      per-day scaling factors ("extended working day moving average"), and
      the finding that the day-of-week effect is consistent over time.
      Sunday-to-Sunday confirmed increments now read
          839* 540  579  640  563  516  577(nowcast)
      (weeks ending 07-26 .. 09-06; * = the 07-22 backlog week, outside the
      five-week fit window).  The two consecutive declines the 09-01 run
      called a turn (640 -> 563 -> 516) are followed by a REBOUND of +11.8%.
      The five-week log-linear fit reads -2.2%/week -- still negative,
      because three of its five points predate the rebound -- but the level
      is back above the anchor week.

  V3  BACK-TEST EXTENDED TO SIX POINTS; THE BIAS SHRINKS.  The 09-01 run
      projected 511 confirmed for its +1 window (2026-08-30 -> 2026-09-06);
      the V2 nowcast of that window is 577, a ratio of 0.886 -- an UNDER-
      projection, the second of six.  Geometric-mean projected/realised over
      six points falls 1.171 (five points) -> 1.118, applied at half
      strength (Rumack et al. 2022 null-component reasoning) for a factor of
      0.946, where last week's was 0.935.  Cross-check without any nowcast:
      truncating the 09-01 window to the six observed days gives projected
      438 vs realised 504, ratio 0.869 -- the same direction and a slightly
      larger under-projection, so the nowcast is not what produces the sign.

  V4  SOURCE-PRESSURE UNCERTAINTY IS PROPAGATED INTO THE PROBABILITIES.
      Every prior round pushed a single point projection of weekly incidence
      through the hazard.  P = 1 - exp(-lambda) is CONCAVE in lambda, so
      evaluating it at the mean projection overstates the mean probability
      (Jensen).  This week the fit uncertainty is propagated by parametric
      bootstrap: 4,000 replicate weekly series drawn from a negative binomial
      around the fitted values with the Pearson dispersion estimated from the
      same five points (phi = 3.6), each replicate refitted and re-projected
      through the identical damping / cap / bias-correction pipeline, and the
      probabilities averaged over the resulting ensemble x the three control
      regimes.  Warrant: Chowell & Luo, BMC Med Res Methodol 2021;21:34 --
      parametric-bootstrap ensembles that refit each replicate and propagate
      the parameter distribution into the projection.  The correction is
      small and always downward; both the point-projection and the
      ensemble-mean probabilities are printed.

  V5  TARGETED DETECTION UPLIFT FOR THE CENTRAL AFRICAN REPUBLIC (and, much
      more weakly, South Sudan and the Republic of the Congo).  The 09-01 run
      identified CAR's detection probability -- pinned at the model floor
      d = 0.15 -- as the single reason its published importation probability
      sat far below its hazard rank, and named the divergence the most
      important thing to understand about the table.  WHO AFRO news,
      2026-08-14: the Central African Republic hosted a cross-border
      consultation on BDBV risk with the DRC, the Republic of the Congo,
      South Sudan and Uganda, and "highlighted that a mobile laboratory has
      been deployed in OBO, near the borders with the Democratic Republic of
      the Congo and South Sudan".  Obo is in Haut-Mbomou -- the CAR
      prefecture facing exactly the Bas-Uele / Haut-Uele corridor that V4 of
      the 09-01 run identified as CAR's new exposure.  A deployed diagnostic
      asset at the named corridor is a detection capability that the 2024
      self-reported SPAR scores cannot contain.  The uplift is applied AFTER
      the floor clip (so it can actually move a floored country) and to d
      ONLY -- not to the chain-recognition term sv, and not to the control
      index -- so it raises the probability that an importation into CAR is
      SEEN without pretending the country's transmission control improved.
      CAR d 0.150 -> 0.188.  South Sudan and the Republic of the Congo took
      part in the same consultation and get 1.05 (0.333 -> 0.349, 0.252 ->
      0.264); participation in a coordination meeting is thin evidence and
      the small size reflects that.  THE MAGNITUDES ARE MY JUDGMENT.

  V6  EROSION REGIME WEIGHT 0.18 -> 0.17, a partial reversal of last week's
      V6.  Last week's rise rested on two specific findings: (a) a national
      decline coexisting with continued geographic expansion, and (b) a new
      series maximum in suspected cases in isolation (896 on 2026-08-28).
      Both have weakened.  (a) national incidence is no longer declining, so
      "shrinking core plus new peripheral fronts" is no longer the
      distinctive reading of the data -- it is a plateau at a high level, and
      the rebound is already priced through source pressure, where it
      belongs.  (b) isolation load has come off its maximum (896 on 08-28 ->
      851 at the anchor; 7-day mean 812).  Against that, WHO's affected-
      province geography has NOT been revised upward since 2026-08-28 (still
      six provinces / 60 health zones, WHO DON 2026-DON616), so there is no
      new expansion evidence this week; the zero-neighbour-case state has
      held through another ~500 source cases; and regional preparedness is
      demonstrably stronger (V5).  Mean multiplier 1.68 -> 1.64.

FRAME NOTE (does not change this CSV; see reasoning section 2).  The Uganda
arm of this outbreak has been declared over -- WHO on 2026-08-25/26 after a
42-day countdown (ECDC's tracker, updated 2026-09-07, records "On 25 August,
WHO declared the end of the outbreak following 42 days without a new
confirmed case").  The task specifies source_countries = DRC;Uganda and
enumerates the nine-country neighbour set, and the repository -- the
designated source of outbreak data -- carries no declaration (the Uganda
files have not moved since 2026-07-28, now 42 days), so the published CSV
keeps the specified frame.  Uganda's forward source pressure is zero either
way.  What the alternative frame WOULD change is the target set: sources =
DRC alone, Uganda enters as a neighbour and Kenya leaves (Kenya borders
Uganda, not DRC).  That table is computed and printed as a scenario.

STRUCTURE
---------
1. Source pressure N_w = projected weekly *confirmed* incidence in DRC, from
   data/processed/.  The anchor is a Saturday, so the +1 window spans 8 days
   and the current reporting week is nowcast with a day-of-week completion
   factor (V2).  Uganda contributes zero forward pressure.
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
5. Within control regime r (multiplier mu_r, weight pi_r) AND bootstrap
   replicate e (V4), summing over forecast weeks w >= 0 and pipeline weeks
   w in {-1, -2}:
     P_imported(k|r,e) = 1-exp(-sum_w m_w(e)*mu_r*F_i(w,k))
     P_local(k|r,e)    = 1-exp(-sum_w m_w(e)*mu_r*L_i(w,k))
   with L <= F by construction for both forward and pipeline weeks, so
   P_local <= P_imported and both are non-decreasing in k inside every
   (regime, replicate) cell and therefore after averaging.
6. ANY_NEIGHBOUR = 1 - prod_i (1-p_i) (approximate independence, as
   specified), clamped into [max_i p_i, sum_i p_i] of the published 2-dp
   values.  The regime-consistent (correlated) aggregate is also printed.

Web-sourced methods/parameters.  NO current-outbreak case, death or incidence
figure and NO risk PROBABILITY comes from the web.  The web supplies (a)
methods and parameters, (b) current-outbreak GEOGRAPHY, (c) the international
case-distribution STATE, (d) WHO's qualitative RISK POSTURE, and (e) named
PREPAREDNESS DEPLOYMENTS -- all flagged, none converted into a number by
anything but my own documented judgment.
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
  Rumack, Tibshirani & Rosenfeld, PLOS Comput Biol 2022;18(12):e1010771 --
      recalibrating a black-box forecaster from retrospective
      forecast/observation pairs; "null" ensemble component guards against
      overfitting on few training points.  Warrant for V3
  Otsuki & Nishiura, PLOS ONE 2016;11(9):e0163418 -- importation hazard as
      lambda_i = beta / D_eff (inverse effective distance); travel
      restrictions in 2014 gave only ~20% RELATIVE (<1% absolute) risk
      reduction, hence PoE / border measures as a WEAK countervailing driver
  WHO DON 2025-DON566 -- Uganda 2025 SVD, 14 cases, over 2025-04-26, no
      exports.  WHO DON 2025-DON589 -- DRC Kasai/Bulape 2025 EBOV, 64 cases,
      over 2025-12-01, no exports.  Both extend the modern basket
  WHO DON 2026-DON616 (2026-08-28) -- affected-province GEOGRAPHY (Ituri
      28/36, North Kivu 15/34, Tshopo 7/23, Haut-Uele 6/13, Bas-Uele 3/11,
      South Kivu 1/34), the international case-distribution STATE, and the
      qualitative risk posture (DRC "very high"; bordering countries "high";
      regional and global "low"; Uganda, CAR and South Sudan "of particular
      concern for importation").  UNCHANGED this week -- still the newest DON
  NEW Buckingham-Jeffery, Morbey, House, Elliot, Harcourt & Smith, BMC Public
      Health 2017;17:477, doi:10.1186/s12889-017-4372-y -- per-day scaling
      factors for day-of-week reporting effects, which they find "consistent
      throughout the year".  Warrant for V2's completion factor
  NEW Chowell & Luo, BMC Med Res Methodol 2021;21:34,
      doi:10.1186/s12874-021-01226-9 -- parametric-bootstrap ensemble that
      refits every replicate and propagates the parameter distribution into
      the forecast.  Warrant for V4
  NEW WHO AFRO news, 2026-08-14, "Central African Republic hosts cross-border
      consultation on the risk of Bundibugyo virus disease" -- mobile
      laboratory deployed in OBO near the DRC and South Sudan borders;
      participants CAR, DRC, Republic of the Congo, South Sudan, Uganda.
      Warrant for V5
  NEW ECDC, "Ebola disease outbreak in the Democratic Republic of the Congo
      and Uganda", updated 2026-09-07 -- the zero-neighbour-case STATE
      re-verified one day before forecast_date, from a second authority, and
      the Uganda end-of-outbreak declaration (25 August).  The "United
      States" entry in ECDC's country list is a US national infected in the
      DRC and medically evacuated to Germany (positive 2026-07-10, evacuated
      2026-07-13), not an importation onto US soil: CDC's own situation
      summary (reviewed 2026-08-28) states "no Ebola cases associated with
      this outbreak have been reported in the United States".  So the
      international export record is UNCHANGED -- France 1 travel-associated,
      2 medevacs to Germany, and no land-border export since 2026-06-21
"""
import csv
import datetime as dt
import json
import math
import os
import random

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPREAD = os.path.join(REPO, "forecasts", "spread")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
DRC_META = os.path.join(REPO, "data", "processed",
                        "DRC_numerical_data_daily_metadata.json")
UGA_CSV = os.path.join(REPO, "data", "processed", "uganda",
                       "numerical_data_uganda_cases.csv")
UGA_SNAP = os.path.join(REPO, "data", "processed", "uganda",
                        "numerical_data_uganda_numerical_values.csv")
# SPAR capacities unchanged from the 08-04 run (WHO e-SPAR 2024); reused.
SPAR_JSON = os.path.join(SPREAD, "2026-08-04_spar_capacities.json")

FORECAST_DATE = dt.date(2026, 9, 8)
ANCHOR = dt.date(2026, 9, 5)                     # Saturday; newest in-repo date
HORIZONS = [dt.date(2026, 9, 13), dt.date(2026, 9, 20),
            dt.date(2026, 9, 27), dt.date(2026, 10, 4)]   # Sunday week-endings
WEEK_DAYS = [(HORIZONS[0] - ANCHOR).days, 7, 7, 7]        # 8, 7, 7, 7
SOURCES = "DRC;Uganda"
OUTBREAK_START = dt.date(2026, 5, 14)

ORDER = ["Republic of the Congo", "Central African Republic", "South Sudan",
         "Rwanda", "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]
REF = "Uganda"                                   # reference corridor / capacity

# ----------------------------------------------------------------- evidence
# V1.  EMPTY THIS WEEK.  For six rounds the INSP grid extraction mis-assigned
# values across indicator columns and the model had to repair them.  The
# 2026-09-08 file is clean: the three cumulative series are monotone
# non-decreasing throughout, deaths <= confirmed and recovered <= confirmed on
# every row, and the mirror agrees with the combined CSV at the anchor.  No
# de-transposition is applied.  scripts/spread_forecast_evidence_2026-09-08.py
# section 1 verifies all nine of last week's reconstructions against the
# repaired file, and re-runs the monotonicity/coherence audit that would have
# detected a fault had one remained.
DETRANSPOSED = {}
# 2026-08-05 carries no confirmed-case value (blank in the file) and is simply
# skipped by the reader; 2026-08-06, dropped outright by the 09-01 run because
# its grid returned daily deltas, now reads confirmed 4,120 / deaths 1,887,
# which is monotone and consistent, so it is RETAINED.
DROP_DATES = set()


def drc_series():
    """Cumulative confirmed by date.  Any row breaking monotonicity is dropped
    and reported (none are, this week)."""
    raw, dropped = [], []
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if not r.get("date"):
                continue
            d = dt.date.fromisoformat(r["date"])
            if d in DROP_DATES:
                dropped.append((d, r["national_cumulative_confirmed_cases"],
                                "dropped by rule"))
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
            else:
                dropped.append((d, "", "blank confirmed-case cell"))
    raw.sort()
    out, running = {}, -1
    for d, v in raw:
        if v < running:
            dropped.append((d, v, "dropped: non-monotonic"))
            continue
        out[d] = v
        running = v
    return out, dropped


def drc_other_series(col):
    """Any other numeric column of the daily CSV, blanks skipped."""
    out = {}
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if not r.get("date") or dt.date.fromisoformat(r["date"]) in DROP_DATES:
                continue
            if r.get(col):
                out[dt.date.fromisoformat(r["date"])] = int(r[col])
    return out


def coherence_audit(series):
    """The audit that would have caught a column fault.  Returns violations."""
    deaths = drc_other_series("national_cumulative_confirmed_deaths")
    recov = drc_other_series("national_cumulative_recovered_cases")
    bad = []
    for name, s in (("confirmed", series), ("deaths", deaths),
                    ("recovered", recov)):
        prev = None
        for d in sorted(s):
            if prev is not None and s[d] < prev:
                bad.append(f"{name} decreases at {d} ({prev} -> {s[d]})")
            prev = s[d]
    for d in sorted(series):
        if d in deaths and deaths[d] > series[d]:
            bad.append(f"deaths > confirmed at {d}")
        if d in recov and recov[d] > series[d]:
            bad.append(f"recovered > confirmed at {d}")
    return bad, deaths, recov


def mirror_latest():
    """The INRB-UMIE per-column mirror state recorded in the metadata -- the
    second, independent in-repo path.  Caught up to the anchor this week."""
    meta = json.load(open(DRC_META))
    return ({f["column"]: (f["latest_date"], f["latest_value"])
             for f in meta["github"]["files"].values()}, meta)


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
    observations when the date itself is missing.  The series is monotone, so
    interpolation is a mild, order-preserving imputation."""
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
    return series[a] + (day - a).days / (b - a).days * (series[b] - series[a])


# Sunday reporting week-endings, verified against the in-repo dates (2026-08-09,
# 08-16, 08-23 and 08-30 are all present and all Sundays).  The anchor is a
# SATURDAY, so the week ending 2026-09-06 is six-sevenths observed.
LAST_FULL_SUNDAY = dt.date(2026, 8, 30)


# ------------------------------------- V2: day-of-week completion factor
DOW_WINDOWS = [dt.date(2026, 7, 13), dt.date(2026, 8, 6), dt.date(2026, 8, 16)]
DOW_FIT_START = DOW_WINDOWS[0]      # widest window is the published choice
DOW_SPIKE_CAP = 300                 # excludes the 2026-07-22 backlog day (+369)


def daily_increments(series):
    """Increments between consecutive calendar days that are both present."""
    out = {}
    for d in sorted(series):
        p = d - dt.timedelta(days=1)
        if p in series:
            out[d] = series[d] - series[p]
    return out


def dow_factors(series, start):
    """Poisson log-linear fit  log mu = a + b*t + dow  by Newton-Raphson on the
    canonical link (no external optimiser needed).  Returns day-of-week
    multipliers normalised to mean 1, in Mon..Sun order, plus diagnostics."""
    inc = daily_increments(series)
    ds = [d for d in sorted(inc) if d >= start and 0 < inc[d] < DOW_SPIKE_CAP]
    y = [float(inc[d]) for d in ds]
    n, k = len(ds), 8                     # intercept, trend, Mon..Sat dummies
    X = []
    for d in ds:
        row = [1.0, float((d - ds[0]).days)] + [0.0] * 6
        if d.weekday() < 6:
            row[2 + d.weekday()] = 1.0
        X.append(row)
    beta = [math.log(sum(y) / n)] + [0.0] * (k - 1)
    for _ in range(60):
        mu = [math.exp(min(20.0, max(-20.0, sum(b * x for b, x in zip(beta, row)))))
              for row in X]
        grad = [sum((y[i] - mu[i]) * X[i][j] for i in range(n)) for j in range(k)]
        hess = [[-sum(mu[i] * X[i][a] * X[i][b] for i in range(n))
                 for b in range(k)] for a in range(k)]
        step = _solve([[-h for h in row] for row in hess], grad)
        if step is None:
            break
        beta = [b + s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-10:
            break
    mult = [math.exp(b) for b in beta[2:8]] + [1.0]      # Mon..Sat, Sun
    scale = sum(mult) / 7.0
    mult = [m / scale for m in mult]
    return mult, n, beta[1]


def _solve(A, b):
    """Gaussian elimination with partial pivoting."""
    m = [row[:] + [bb] for row, bb in zip(A, b)]
    k = len(b)
    for c in range(k):
        p = max(range(c, k), key=lambda r: abs(m[r][c]))
        if abs(m[p][c]) < 1e-14:
            return None
        m[c], m[p] = m[p], m[c]
        for r in range(k):
            if r == c:
                continue
            f = m[r][c] / m[c][c]
            for j in range(c, k + 1):
                m[r][j] -= f * m[c][j]
    return [m[r][k] / m[r][r] for r in range(k)]


def completion_factor(series, start=None):
    """Share of a full Sunday-ending week's reported confirmations that falls in
    Mon..Sat -- the fraction of the current week already observed at a Saturday
    anchor.  Naive value 6/7 = 0.8571; Sunday is the LOW reporting day, so the
    true factor is higher."""
    mult, n, trend = dow_factors(series, start or DOW_FIT_START)
    return sum(mult[:6]) / 7.0, mult, n, trend


def weekly_increments(series, nweeks=6):
    """Complete Sunday-to-Sunday increments ending at LAST_FULL_SUNDAY, plus the
    partial anchor week nowcast with the V2 completion factor.  Also returns the
    REALISED (un-nowcast) partial count, which is what the pipeline consumes."""
    inc = []
    for i in range(nweeks, 0, -1):
        a = cum_at(series, LAST_FULL_SUNDAY - dt.timedelta(days=7 * i))
        b = cum_at(series, LAST_FULL_SUNDAY - dt.timedelta(days=7 * (i - 1)))
        inc.append(float(b - a))
    comp, mult, n_dow, trend = completion_factor(series)
    part_days = (ANCHOR - LAST_FULL_SUNDAY).days
    part_raw = cum_at(series, ANCHOR) - cum_at(series, LAST_FULL_SUNDAY)
    inc.append(part_raw / comp)                   # V2 nowcast, NOT part_raw*7/6
    return (inc, part_raw, part_days, comp, mult, n_dow, trend)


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
    if hit is None:
        return [max(v, 1.0) for v in adj], hit
    adj[hit] -= BACKLOG_EXCESS
    prior_tot = sum(adj[:hit])
    if prior_tot > 0:
        for j in range(hit):
            adj[j] += BACKLOG_EXCESS * adj[j] / prior_tot
    return [max(v, 1.0) for v in adj], hit


def _ols_log(inc):
    xs = list(range(len(inc)))
    ys = [math.log(max(v, 1.0)) for v in inc]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    b = (sum((x - mx) * (y - my) for x, y in zip(xs, ys))
         / sum((x - mx) ** 2 for x in xs))
    return my - b * mx, b


def loglin_project(inc, nahead=4, damp=0.93, cap=1.45):
    """Log-linear fit to the weekly increments -> damped geometric projection.
    `damp` pulls the weekly growth factor toward 1, so a fitted DECLINE flattens
    rather than compounding (the conservative direction)."""
    a, b = _ols_log(inc)
    g = min(math.exp(b), cap)
    base = math.exp(a + b * (len(inc) - 1))
    proj, cur, gg = [], base, g
    for _ in range(nahead):
        gg = 1 + (gg - 1) * damp
        cur *= gg
        proj.append(cur)
    return g, base, proj


# V2: the 2026-07-22 backlog week is the OLDEST point of the seven and lies
# OUTSIDE the five-week fit window, so the raw and adjusted fits are identical
# and this weight is immaterial (as last week).  Retained for continuity/audit.
W_ADJ = 0.80

# V3: retrospective multiplicative bias correction.  Each entry is
# (run, +1 window start, +1 window end, that run's published +1 projection).
# Realised values are read from the current in-repo series; the one window that
# extends past the anchor (the 09-01 run's, ending 2026-09-06) is closed with
# the V2 nowcast, and the evidence script also reports the nowcast-free variant.
BACKTESTS = [
    ("2026-07-28", dt.date(2026, 7, 25), dt.date(2026, 8, 2), 877),
    ("2026-08-04", dt.date(2026, 8, 2), dt.date(2026, 8, 9), 688),
    ("2026-08-11", dt.date(2026, 8, 8), dt.date(2026, 8, 16), 654),
    ("2026-08-18", dt.date(2026, 8, 15), dt.date(2026, 8, 23), 738),
    ("2026-08-25", dt.date(2026, 8, 20), dt.date(2026, 8, 30), 886),
    ("2026-09-01", dt.date(2026, 8, 30), dt.date(2026, 9, 6), 511),
]
BIAS_SHRINK = 0.5          # half strength; structural choice (see V3)


def bias_correction(series, nowcast_week):
    rows, logsum = [], 0.0
    for run, a, b, proj in BACKTESTS:
        if b <= ANCHOR:
            real = cum_at(series, b) - cum_at(series, a)
            how = "observed"
        else:
            real = nowcast_week
            how = "V2 nowcast"
        rows.append((run, a, b, (b - a).days, proj, real, proj / real, how))
        logsum += math.log(proj / real)
    gmean = math.exp(logsum / len(BACKTESTS))
    return rows, gmean, gmean ** (-BIAS_SHRINK)


# ------------------------------- V4: parametric-bootstrap source ensemble
BOOT_N = 4000
BOOT_SEED = 20260908
FIT_WEEKS = 5


def _nb_draw(rng, mean, phi):
    """Negative binomial with variance = mean * phi (phi > 1), drawn as a
    gamma-Poisson mixture.  phi <= 1 degenerates to Poisson."""
    if phi <= 1.0 + 1e-9:
        return _pois_draw(rng, mean)
    r = mean / (phi - 1.0)                 # gamma shape
    lam = rng.gammavariate(r, (phi - 1.0))
    return _pois_draw(rng, lam)


def _pois_draw(rng, lam):
    if lam > 30:                           # normal approximation, adequate here
        return max(0.0, rng.gauss(lam, math.sqrt(lam)))
    k, p = 0, math.exp(-lam)
    s, u = p, rng.random()
    while s < u and k < 10000:
        k += 1
        p *= lam / k
        s += p
    return float(k)


def dispersion(inc):
    """Pearson dispersion of the fit-window counts about the log-linear fit."""
    a, b = _ols_log(inc)
    fit = [math.exp(a + b * i) for i in range(len(inc))]
    chi = sum((v - f) ** 2 / f for v, f in zip(inc, fit))
    return max(1.0, chi / max(1, len(inc) - 2)), fit


def source_pressure(series):
    inc, part_raw, part_days, comp, mult, n_dow, trend = weekly_increments(series)
    adj, hit = backlog_adjusted(inc)
    fitw = inc[-FIT_WEEKS:]
    g_raw, base_raw, proj_raw = loglin_project(fitw)
    g_adj, base_adj, proj_adj = loglin_project(adj[-FIT_WEEKS:])
    proj = [W_ADJ * a + (1 - W_ADJ) * r for a, r in zip(proj_adj, proj_raw)]
    bt_rows, gmean, bias_f = bias_correction(series, inc[-1])
    proj_bc = [p * bias_f for p in proj]
    proj_scaled = [p * WEEK_DAYS[k] / 7.0 for k, p in enumerate(proj_bc)]

    # V4 ensemble: refit each NB replicate of the fit window, same pipeline.
    phi, fitted = dispersion(fitw)
    rng = random.Random(BOOT_SEED)
    ens = []
    for _ in range(BOOT_N):
        rep = [max(1.0, _nb_draw(rng, f, phi)) for f in fitted]
        _, _, pr = loglin_project(rep)
        ens.append([p * bias_f * WEEK_DAYS[k] / 7.0 for k, p in enumerate(pr)])
    tot = sorted(sum(e) for e in ens)
    q = lambda f: tot[min(len(tot) - 1, int(f * len(tot)))]

    # Pipeline: the two weeks immediately before the anchor at their REALISED
    # counts (these importations already happened; nothing is projected).
    # w = -1 is the six-day partial anchor week -- the realised 504, NOT the
    # nowcast, because only realised source cases can carry a pipeline event.
    pipeline = {-1: float(part_raw), -2: float(inc[-2])}
    return dict(inc=inc, adj=adj, backlog_week=hit, part_raw=part_raw,
                part_days=part_days, comp=comp, dow_mult=mult, dow_n=n_dow,
                dow_trend=trend, fitw=fitw,
                g_raw=g_raw, base_raw=base_raw, proj_raw=proj_raw,
                g_adj=g_adj, base_adj=base_adj, proj_adj=proj_adj,
                proj=proj, proj_bc=proj_bc, proj_scaled=proj_scaled,
                bt_rows=bt_rows, bias_gmean=gmean, bias_f=bias_f,
                pipeline=pipeline, phi=phi, fitted=fitted, ens=ens,
                ens_med=q(0.5), ens_lo=q(0.05), ens_hi=q(0.95),
                ens_mean=sum(tot) / len(tot), point_tot=sum(proj_scaled))


# ------------------------------------------------------- country parameters
SPAR = json.load(open(SPAR_JSON))


def cap(country, i):
    return float(SPAR[country]["caps"][str(i)])


# Land-corridor connectivity to the ACTIVE-transmission zone, Uganda corridor
# = 1.0.  Defined on mobility-weighted ("effective", Brockmann & Helbing 2013;
# Otsuki & Nishiura 2016) rather than geographic distance.  UNCHANGED from the
# 09-01 run: WHO DON 2026-DON616 (2026-08-28) is still the newest DON and its
# affected-province geography has not been revised -- Ituri 28/36 health zones,
# North Kivu 15/34, Tshopo 7/23, Haut-Uele 6/13, Bas-Uele 3/11, South Kivu
# 1/34, i.e. 60 health zones across six provinces.  Counts used ORDINALLY.
# Flow evidence sets the scale (IOM DTM 27,534/190,032 = 0.145 for South Sudan;
# Goma-Gisenyi 20k-50k/day discounted for the 250-350 road-km between Goma and
# the named North Kivu health zones; Epidemiologia 2022 for the Kigoma lake
# route; Kasumbalesa 500-700 trucks/day but >1,500 km from any affected
# province; Kisangani/Tshopo on the Congo River toward Brazzaville; Kenya has
# no DRC land border).  Only the SHARES carry meaning: kappa absorbs a uniform
# rescaling of w = C*S + A but not of C alone, so C is on the scale that holds
# the air term at 11.4% of total weight (Tuite et al.).
C_LAND = {
    "South Sudan": 0.222,               # Ituri (dominant) AND Haut-Uele abut it
    "Rwanda": 0.111,                    # N Kivu affected, but not the Goma belt
    "Central African Republic": 0.086,  # Bas-Uele affected, borders CAR
    "Burundi": 0.052,                   # South Kivu affected: ONE health zone
    "Republic of the Congo": 0.042,     # Tshopo/Kisangani -> Congo River
    "Tanzania": 0.031,                  # South Kivu lake route only
    "Kenya": 0.029,                     # no DRC land border
    "Zambia": 0.017,                    # Haut-Katanga unaffected
    "Angola": 0.013,                    # Kasai / Kwango unaffected
}

# Air-mediated hazard weight (regional hub connectivity).  STRUCTURAL PRIOR,
# unchanged; empirical ordering from Tuite et al. J Travel Med 2019.  NOT
# raised this week despite ECDC listing a fifth country: the "United States"
# entry is a US national infected in the DRC and medevaced to Germany, and CDC
# confirms no case has occurred on US soil, so the record of spontaneous air
# importation still stands at exactly one (France).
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

# V5.  Targeted detection uplift for capability deployed DURING this outbreak
# at a corridor this model has itself identified, which the 2024 self-reported
# SPAR scores cannot contain.  Applied AFTER the floor clip (so it can move a
# floored country) and to d ONLY -- not to sv, not to the control index -- so it
# raises the chance an importation is SEEN without crediting better
# transmission control.  Source: WHO AFRO news 2026-08-14 (CAR cross-border
# consultation; mobile laboratory deployed in Obo, Haut-Mbomou, facing the
# Bas-Uele / Haut-Uele corridor and South Sudan; participants CAR, DRC,
# Republic of the Congo, South Sudan, Uganda).  MAGNITUDES ARE MY JUDGMENT: a
# named, deployed physical asset at the named corridor for CAR; mere
# participation in the coordination meeting for South Sudan and the Republic of
# the Congo, hence a token 1.05.
DET_UPLIFT = {
    "Central African Republic": 1.25,
    "South Sudan": 1.05,
    "Republic of the Congo": 1.05,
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

# V6: three-regime control mixture.  Erosion weight 0.18 -> 0.17, a partial
# reversal: last week's rise rested on a national decline coexisting with
# geographic expansion and on a new isolation-load maximum, and both have
# weakened (incidence is no longer declining, isolation load is off its max,
# and the affected-province geography has not been revised since 2026-08-28).
REGIMES = [("controls hold", 0.81, 1.0),
           ("partial erosion / new front", 0.17, 4.0),
           ("control collapse / major new corridor", 0.02, 8.0)]

# Staleness discount on route (i).
TAU_STALE = 42.0          # WHO EVD end-of-outbreak interval = 2 x max incubation
BLEND_BASE = 0.5          # the 50/50 weight this replaces

# Historical comparators (NOT blended into kappa; control contexts differ).
WA_IMPORTS, WA_SOURCE_CASES = 3, 9936
MODERN_OUTBREAKS = [
    ("DRC North Kivu/Ituri 2018-20 (EBOV)", 3470),
    ("Guinea 2021 (EBOV)", 23),
    ("DRC North Kivu Feb-May 2021 (EBOV)", 12),
    ("DRC Beni Oct-Dec 2021 (EBOV)", 11),
    ("Uganda 2022-23 (SUDV)", 164),
    ("Rwanda 2024 (Marburg)", 66),
    ("Uganda Jan-Apr 2025 (SUDV)", 14),
    ("DRC Kasai/Bulape 2025 (EBOV)", 64),
]
MODERN_SOURCE_CASES = sum(n for _, n in MODERN_OUTBREAKS)


def det_score(country):
    """Composite detect-an-importation capacity.  PoE screening weighted least
    (Gostic 2015: syndromic screening misses ~half; Potter 2022: 1 of 2 caught;
    WHO DON 2023-DON433: 314,603 screened -> 4 suspected, all negative; Otsuki &
    Nishiura 2016: ~20% relative reduction from 2014's travel restrictions)."""
    return 0.25 * cap(country, 11) + 0.45 * cap(country, 6) + 0.30 * cap(country, 5)


def control_index(country):
    """Capacity to isolate an introduced case before it transmits."""
    return (0.40 * cap(country, 6) + 0.30 * cap(country, 8)
            + 0.30 * cap(country, 9)) / 100.0


def q_onward(R, k=K_DISP):
    return 1.0 - (1.0 + R / k) ** (-k)


def build_params(order=None, c_land=None, a_air=None, e_ready=None, uplift=None):
    order = order or ORDER
    c_land = c_land or C_LAND
    a_air = a_air or A_AIR
    e_ready = e_ready or E_READY
    uplift = DET_UPLIFT if uplift is None else uplift
    ref_det = det_score(REF)
    ref_ci = control_index(REF)
    p = {}
    for n in order:
        S = (100.0 - cap(n, 11)) / (100.0 - cap(REF, 11))
        d_pre = D_REF * (det_score(n) / ref_det) ** DET_GAMMA * e_ready[n]
        d_clip = min(DET_CAP, max(DET_FLOOR, d_pre))
        d = min(DET_CAP, d_clip * uplift.get(n, 1.0))       # V5, post-clip
        ci = control_index(n) * e_ready[n]
        R = min(R_UNC, max(R_CTL, R_REF * (ref_ci / ci) ** R_GAMMA))
        sv = max(SV_FLOOR, (cap(n, 6) / cap(REF, 6)) * e_ready[n])
        p[n] = dict(S=S, d=d, d_pre=d_pre, d_clip=d_clip,
                    uplift=uplift.get(n, 1.0), R=R, q=q_onward(R), sv=sv,
                    w=c_land[n] * S + a_air[n], C=c_land[n], A=a_air[n], ci=ci)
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
    frozen Uganda-corridor route.  Precedents are comparators only."""
    order = order or ORDER
    n_src = (cum_at(series, ANCHOR) - cum_at(series, OUTBREAK_START)) + uga["cum"]
    pooled_zero_mean = 0.5 / n_src                    # Jeffreys Gamma(0.5, n)
    pooled_zero_p95 = 1.9207 / n_src                  # Gamma(0.5,1) 95th pct
    pooled_rot95 = 3.0 / n_src                        # Hanley rule of three

    n1 = cum_at(series, dt.date(2026, 6, 21)) - cum_at(series, OUTBREAK_START)
    n2 = cum_at(series, uga["series_end"]) - cum_at(series, dt.date(2026, 6, 21))
    r1 = uga["imported"] / n1
    r2_mean = 0.5 / n2
    r2_p95 = 1.9207 / n2
    ref = dict(d=D_REF, q=q_onward(R_REF), sv=1.0)
    d_eff_ref = ref["d"] + (1 - ref["d"]) * ref["q"] * min(G_BASE[MAXLAG], G_CAP)
    kappa_from_uganda = r2_mean / d_eff_ref
    sum_w_deff = sum(params[n]["w"] * d_eff(params[n]) for n in order)
    pooled_corridor = kappa_from_uganda * sum_w_deff

    stale_days = (FORECAST_DATE - uga["series_end"]).days
    w_route_i = BLEND_BASE * math.exp(-stale_days / TAU_STALE)
    w_route_ii = 1.0 - w_route_i
    pooled = w_route_ii * pooled_zero_mean + w_route_i * pooled_corridor
    return dict(n_src=n_src, pooled_zero_mean=pooled_zero_mean,
                pooled_zero_p95=pooled_zero_p95, pooled_rot95=pooled_rot95,
                n1=n1, n2=n2, r1=r1, r2_mean=r2_mean, r2_p95=r2_p95,
                d_eff_ref=d_eff_ref, kappa_from_uganda=kappa_from_uganda,
                sum_w_deff=sum_w_deff, pooled_corridor=pooled_corridor,
                stale_days=stale_days, w_route_i=w_route_i,
                w_route_ii=w_route_ii, pooled=pooled,
                kappa=pooled / sum_w_deff,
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
        return 1 - (1 - p["d"] * aD) * (1 - p["q"] * gD), p["q"] * gD
    D0, D = -w - 1, k - w
    g0, a0 = g_of(p, D0), a_of(D0)
    gD, aD = g_of(p, D), a_of(D)
    surv_a0, surv_g0 = 1 - p["d"] * a0, 1 - p["q"] * g0
    A = (1 - p["d"] * aD) / surv_a0 if surv_a0 > 0 else 0.0
    B = (1 - p["q"] * gD) / surv_g0 if surv_g0 > 0 else 0.0
    return 1 - A * B, 1 - B


def _country_probs(p, weekly, kappa, regimes):
    """Mixture over control regimes for one country and one source trajectory."""
    m = {w: weekly[w] * kappa * p["w"] for w in range(4)}
    surv = {}
    for w, cases in PIPELINE.items():
        D0 = -w - 1
        s = (1 - p["d"] * a_of(D0)) * (1 - p["q"] * g_of(p, D0))
        m[w] = cases * kappa * p["w"] * s
        surv[w] = s
    pi_mix, pl_mix, pi_reg, pl_reg = [0.0] * 4, [0.0] * 4, [], []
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
    return pi_mix, pl_mix, pi_reg, pl_reg, m, surv


PIPELINE = {}


def run(params, kappa, sp, regimes=REGIMES, order=None, ensemble=True):
    """Probabilities averaged over control regimes and (V4) over the
    parametric-bootstrap source ensemble."""
    global PIPELINE
    PIPELINE = sp["pipeline"]
    order = order or ORDER
    raw = {"imported_case": {}, "local_transmission": {}}
    point = {"imported_case": {}, "local_transmission": {}}
    regime = {"imported_case": {}, "local_transmission": {}}
    detail = {}
    for n in order:
        p = params[n]
        pi_pt, pl_pt, pi_reg, pl_reg, m, surv = _country_probs(
            p, sp["proj_scaled"], kappa, regimes)
        point["imported_case"][n] = pi_pt
        point["local_transmission"][n] = pl_pt
        regime["imported_case"][n] = pi_reg
        regime["local_transmission"][n] = pl_reg
        if ensemble:
            ai, al = [0.0] * 4, [0.0] * 4
            for e in sp["ens"]:
                a, b, _, _, _, _ = _country_probs(p, e, kappa, regimes)
                for k in range(4):
                    ai[k] += a[k]
                    al[k] += b[k]
            nE = len(sp["ens"])
            raw["imported_case"][n] = [v / nE for v in ai]
            raw["local_transmission"][n] = [v / nE for v in al]
        else:
            raw["imported_case"][n] = pi_pt
            raw["local_transmission"][n] = pl_pt
        detail[n] = dict(fwd=sum(m[w] for w in range(4)),
                         pipe=sum(m[w] for w in m if w < 0), surv=surv)
    return raw, regime, detail, point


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
            if any(not (0.0 < x < 1.0) for x in v):
                bad(f"{n} {ev} not strictly interior")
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
ALT_ORDER = ["Republic of the Congo", "Central African Republic", "South Sudan",
             "Uganda", "Rwanda", "Burundi", "Tanzania", "Zambia", "Angola"]
ALT_C = dict(C_LAND, Uganda=1.000)
ALT_A = dict(A_AIR, Uganda=0.025)
ALT_E = dict(E_READY, Uganda=1.15)


def main():
    series, dropped = drc_series()
    viol, deaths, recov = coherence_audit(series)
    mirror, meta = mirror_latest()
    uga = uganda_evidence()
    params = build_params()
    sp = source_pressure(series)
    cal = calibrate(series, params, uga)
    iso = drc_other_series("national_suspected_cases_in_isolation")

    print("== in-repo evidence ==")
    print(f"  forecast_date {FORECAST_DATE} ({FORECAST_DATE.strftime('%A')})")
    print(f"  anchor        {ANCHOR} ({ANCHOR.strftime('%A')})  "
          f"DRC cumulative confirmed {cum_at(series, ANCHOR):.0f}, "
          f"deaths {deaths[ANCHOR]}, recovered {recov[ANCHOR]}, "
          f"isolation {iso[ANCHOR]}  (CFR {deaths[ANCHOR]/series[ANCHOR]:.1%})")
    print(f"  V1 de-transposition applied to {len(DETRANSPOSED)} rows "
          f"(the file is clean this week)")
    print(f"  V1 coherence audit over {len(series)} confirmed-case rows: "
          f"{'NO VIOLATIONS' if not viol else viol}")
    print("  rows skipped:", dropped if dropped else "none")
    print("  ANCHOR IS DOUBLY PATHED -- INRB-UMIE per-column mirror "
          "(DRC_numerical_data_daily_metadata.json -> github.files):")
    for col in ("national_cumulative_confirmed_cases",
                "national_cumulative_confirmed_deaths",
                "national_cumulative_recovered_cases",
                "national_suspected_cases_in_isolation"):
        d, v = mirror[col]
        flag = "== anchor" if d == ANCHOR.isoformat() else "(behind)"
        print(f"     {col:46s} latest {d} = {v:>6}  {flag}")
    print(f"  suspected cases in isolation (last 8): "
          f"{[(str(d), iso[d]) for d in sorted(iso)[-8:]]}")
    mx = max(iso.values())
    last7 = [iso[d] for d in sorted(iso)[-7:]]
    print(f"     series maximum {mx} on "
          f"{[str(d) for d in iso if iso[d] == mx]}; "
          f"7-day mean {sum(last7)/len(last7):.0f}")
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

    print("\n== V2 day-of-week completion factor ==")
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    for st in DOW_WINDOWS:
        mult, n, tr = dow_factors(series, st)
        tag = " <- published" if st == DOW_FIT_START else ""
        print(f"  window from {st} (n={n:2d}): "
              + " ".join(f"{nm} {m:.3f}" for nm, m in zip(names, mult))
              + f"  | Mon-Sat share {sum(mult[:6])/7:.4f}"
              + f"  trend {(math.exp(tr*7)-1)*100:+.1f}%/wk{tag}")
    print(f"  naive 6/7 = {6/7:.4f}; published completion factor "
          f"{sp['comp']:.4f}")
    print(f"  partial week {LAST_FULL_SUNDAY} -> {ANCHOR}: "
          f"{sp['part_raw']:.0f} confirmed over {sp['part_days']} d "
          f"-> nowcast {sp['inc'][-1]:.0f} for the week ending "
          f"{LAST_FULL_SUNDAY + dt.timedelta(days=7)} "
          f"(naive pro-rate would give {sp['part_raw']*7/sp['part_days']:.0f})")

    print("\n== source pressure ==")
    wk_end = [LAST_FULL_SUNDAY - dt.timedelta(days=7 * i) for i in range(5, -1, -1)]
    wk_end.append(LAST_FULL_SUNDAY + dt.timedelta(days=7))
    print("  weekly confirmed increments (Sunday-to-Sunday):")
    for d, v in zip(wk_end, sp["inc"]):
        star = "  <- V2 nowcast" if d > ANCHOR else ""
        print(f"     week ending {d}: {v:7.1f}  ({v/7:5.1f}/day){star}")
    print(f"  backlog week index {sp['backlog_week']} of "
          f"{len(sp['inc'])}; fit window is the last {FIT_WEEKS}, so the "
          f"backlog week is "
          f"{'INSIDE' if sp['backlog_week'] is not None and sp['backlog_week'] >= len(sp['inc'])-FIT_WEEKS else 'OUTSIDE'} it")
    print(f"  raw fit      growth {sp['g_raw']:.4f} "
          f"({(sp['g_raw']-1)*100:+.1f}%/wk) base {sp['base_raw']:.0f} "
          f"proj {[round(v) for v in sp['proj_raw']]}")
    print(f"  adjusted fit growth {sp['g_adj']:.4f} base {sp['base_adj']:.0f} "
          f"proj {[round(v) for v in sp['proj_adj']]}")
    print("  V3 retrospective bias correction (six points):")
    for rn, a, b, days, proj, real, ratio, how in sp["bt_rows"]:
        print(f"     {rn}  {a} -> {b} ({days:2d} d)  projected {proj:5.0f}  "
              f"realised {real:6.1f} [{how}]  ratio {ratio:.3f}")
    print(f"     geometric mean proj/real = {sp['bias_gmean']:.3f}; "
          f"applied at {BIAS_SHRINK:.0%} strength -> factor {sp['bias_f']:.3f}")
    print(f"  bias-corrected proj {[round(v) for v in sp['proj_bc']]}; "
          f"window-scaled (days {WEEK_DAYS}) "
          f"{[round(v) for v in sp['proj_scaled']]} total "
          f"{sp['point_tot']:.0f} over {sum(WEEK_DAYS)} d = "
          f"{sp['point_tot']/sum(WEEK_DAYS):.1f}/day")
    print(f"     for comparison: realised week ending {LAST_FULL_SUNDAY} = "
          f"{sp['inc'][-2]/7:.1f}/day; nowcast current week = "
          f"{sp['inc'][-1]/7:.1f}/day")
    print(f"  V4 bootstrap ensemble: {BOOT_N} NB replicates, "
          f"phi = {sp['phi']:.2f}, fitted {[round(v) for v in sp['fitted']]}")
    print(f"     4-week window total: point {sp['point_tot']:.0f}, ensemble "
          f"mean {sp['ens_mean']:.0f}, median {sp['ens_med']:.0f}, "
          f"90% interval [{sp['ens_lo']:.0f}, {sp['ens_hi']:.0f}]")
    print(f"  pipeline weeks (realised pre-anchor source cases, NOT nowcast): "
          f"{ {w: round(v) for w, v in sp['pipeline'].items()} }")

    print("\n== calibration ==")
    print(f"  route (ii) pooled zero-observation: {cal['n_src']:.0f} source "
          f"confirmed cases, 0 neighbour cases")
    print(f"     Jeffreys mean {cal['pooled_zero_mean']:.3e}/case, "
          f"95th pct {cal['pooled_zero_p95']:.3e}, "
          f"rule-of-three {cal['pooled_rot95']:.3e}")
    print(f"  route (i)  Uganda corridor: phase1 n={cal['n1']:.0f} 15 imports "
          f"-> {cal['r1']:.4e}/case; phase2 n={cal['n2']:.0f} 0 imports "
          f"-> mean {cal['r2_mean']:.3e} (95th {cal['r2_p95']:.3e})")
    print(f"     d_eff(reference) {cal['d_eff_ref']:.3f}, kappa_UG "
          f"{cal['kappa_from_uganda']:.3e}, sum w*d_eff "
          f"{cal['sum_w_deff']:.4f} -> pooled {cal['pooled_corridor']:.3e}")
    print(f"  staleness discount: Uganda observation ends "
          f"{uga['series_end']}, {cal['stale_days']} d before forecast_date "
          f"(= tau exactly); tau {TAU_STALE:.0f} d -> route (i) weight "
          f"{cal['w_route_i']:.4f}, route (ii) {cal['w_route_ii']:.4f}")
    print(f"  blended pooled detected rate {cal['pooled']:.3e}/case  "
          f"(kappa = {cal['kappa']:.3e} per unit weight)")
    mean_mu = sum(wt * mu for _, wt, mu in REGIMES)
    print(f"  regime mixture mean multiplier {mean_mu:.2f} (was 1.68) -> "
          f"central pooled rate {cal['pooled']*mean_mu:.3e}/case "
          f"({cal['pooled']*mean_mu/cal['wa_rate']:.2f}x the 2014 uncontrolled "
          f"rate, {cal['pooled']*mean_mu/cal['pooled_rot95']:.2f}x the "
          f"rule-of-three bound)")
    print("  comparators (NOT blended):")
    print(f"     2014-16 West Africa, realised (uncontrolled) "
          f"{cal['wa_rate']:.3e}/case = {cal['wa_rate']/cal['pooled']:.1f}x")
    print(f"     post-2018 filovirus era, zero-count on these nine: "
          f"{MODERN_SOURCE_CASES} source cases -> Jeffreys mean "
          f"{cal['modern_zero_mean']:.3e}/case = "
          f"{cal['modern_zero_mean']/cal['pooled']:.1f}x")
    print(f"     this outbreak, Uganda corridor phase 1 (pre-hardening) "
          f"{cal['r1']:.3e}/case = {cal['r1']/cal['pooled']:.0f}x")

    print("\n== per-neighbour parameters ==")
    print(f"  {'country':26s} {'C':>6} {'S':>5} {'A':>6} {'w':>6} {'d_pre':>6} "
          f"{'uplf':>5} {'d':>5} {'R':>5} {'q':>5} {'sv':>5} {'dEff':>5}")
    for n in ORDER:
        p = params[n]
        print(f"  {n:26s} {p['C']:6.3f} {p['S']:5.2f} {p['A']:6.3f} "
              f"{p['w']:6.3f} {p['d_clip']:6.3f} {p['uplift']:5.2f} "
              f"{p['d']:5.3f} {p['R']:5.2f} {p['q']:5.2f} {p['sv']:5.2f} "
              f"{d_eff(p):5.2f}")
    tw = sum(params[n]["w"] for n in ORDER)
    ta = sum(params[n]["A"] for n in ORDER)
    print(f"  {'TOTAL w':26s} {tw:20.3f}   (air share {ta/tw:.1%}; "
          f"sum C {sum(C_LAND.values()):.3f})")

    raw, regime, detail, point = run(params, cal["kappa"], sp)
    print("\n== expected importation EVENTS in window (regime 'controls hold', "
          "point projection) ==")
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

    print("\n== unrounded probabilities (4dp): V4 ensemble mean vs point "
          "projection ==")
    for ev in ("imported_case", "local_transmission"):
        print(f"  -- {ev}")
        for n in sorted(ORDER, key=lambda x: -raw[ev][x][3]):
            j = (1 - raw[ev][n][3] / point[ev][n][3]) * 100
            print(f"     {n:26s} " + " ".join(f"{v:.4f}" for v in raw[ev][n])
                  + f"   | point +4 {point[ev][n][3]:.4f} "
                    f"(Jensen {j:+.1f}%)   loc/imp "
                    f"{raw['local_transmission'][n][3]/raw['imported_case'][n][3]:.3f}")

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
                  f"{any_independent(raw, ev, k):.4f}, regime-consistent "
                  f"{any_regime_consistent(regime, ev, k):.4f}]")

    # ---------------------------------------------------------- sensitivity
    print("\n== sensitivity on ANY imported_case +4 ==")
    def any4(kappa=None, regs=None, spx=None, prm=None, ens=True):
        r, _, _, pt = run(prm or params, kappa or cal["kappa"], spx or sp,
                          regs or REGIMES, ensemble=ens)
        return any_independent(r if ens else pt, "imported_case", 3)
    print(f"  published (V4 ensemble)                       {any4():.3f}")
    print(f"  point projection, no V4 ensemble              "
          f"{any4(ens=False):.3f}   <- the Jensen correction is negligible "
          f"here because P = 1-exp(-lambda) ~ lambda at these hazards")
    for lab, regs in (("erosion 0.15 (two rounds ago)",
                       [("h", 0.83, 1.0), ("e", 0.15, 4.0), ("c", 0.02, 8.0)]),
                      ("erosion 0.18 (last week's V6)",
                       [("h", 0.80, 1.0), ("e", 0.18, 4.0), ("c", 0.02, 8.0)]),
                      ("erosion 0.25",
                       [("h", 0.73, 1.0), ("e", 0.25, 4.0), ("c", 0.02, 8.0)])):
        print(f"  {lab:45s} {any4(regs=regs):.3f}")
    print(f"  no V3 bias correction                         "
          f"{any4(kappa=cal['kappa'] / sp['bias_f']):.3f}   "
          f"(source pressure x 1/{sp['bias_f']:.3f})")
    print(f"  full-strength V3 bias correction              "
          f"{any4(kappa=cal['kappa'] * sp['bias_f']):.3f}")
    print(f"  no V5 detection uplift                        "
          f"{any4(prm=build_params(uplift={})):.3f}")

    def rescaled(f):
        s = dict(sp)
        s["proj_scaled"] = [p * f for p in sp["proj_scaled"]]
        s["ens"] = [[p * f for p in e] for e in sp["ens"]]
        return s
    naive_f = (sp["part_raw"] * 7 / sp["part_days"]) / sp["inc"][-1]
    print(f"  naive 6/7 pro-rate instead of V2              "
          f"{any4(spx=rescaled(naive_f)):.3f}   "
          f"(last fit point 577 -> 588, source pressure x {naive_f:.4f})")
    flat_f = sp["inc"][-1] * sum(WEEK_DAYS) / 7.0 / sp["point_tot"]
    print(f"  flat at the nowcast rate (82.4/day)           "
          f"{any4(spx=rescaled(flat_f)):.3f}   "
          f"(if the rebound is the trend, not a blip; x {flat_f:.3f})")
    print(f"  source pressure -25% / +25%                   "
          f"{any4(spx=rescaled(0.75)):.3f} / {any4(spx=rescaled(1.25)):.3f}")

    # ---------------------------------------------------------- scenario
    print("\n== SCENARIO (printed only, NOT the published CSV) ==")
    print("  Frame: the Uganda arm has been declared over (WHO 2026-08-25/26; "
          "ECDC tracker 2026-09-07).")
    print("  Under that frame sources = DRC alone, Uganda enters as a "
          "neighbour (C = 1.0) and")
    print("  Kenya LEAVES the set (Kenya borders Uganda, not DRC).  kappa is "
          "NOT re-derived over")
    print("  the enlarged target set; the eight shared neighbours keep their "
          "published values and")
    print("  Uganda is priced off route (i)'s OWN direct estimate "
          f"kappa_UG = {cal['kappa_from_uganda']:.3e}.")
    alt_params = build_params(ALT_ORDER, ALT_C, ALT_A, ALT_E)
    ug_raw, _, ug_detail, _ = run(alt_params, cal["kappa_from_uganda"], sp,
                                  order=["Uganda"])
    ug_final = post_process(ug_raw, ["Uganda"])
    alt_raw = {ev: {n: (ug_raw[ev][n] if n == "Uganda" else raw[ev][n])
                    for n in ALT_ORDER} for ev in raw}
    alt_final = {ev: {n: (ug_final[ev][n] if n == "Uganda" else final[ev][n])
                      for n in ALT_ORDER} for ev in final}
    p_ug = alt_params["Uganda"]
    print(f"  Uganda parameters: C {p_ug['C']:.2f}  S {p_ug['S']:.2f}  "
          f"A {p_ug['A']:.3f}  w {p_ug['w']:.3f}  d {p_ug['d']:.2f}  "
          f"R {p_ug['R']:.2f}  q {p_ug['q']:.2f}  dEff {d_eff(p_ug):.2f}; "
          f"expected events "
          f"{ug_detail['Uganda']['fwd'] + ug_detail['Uganda']['pipe']:.3f}")
    for ev in ("imported_case", "local_transmission"):
        print(f"  -- {ev}")
        for n in sorted(ALT_ORDER, key=lambda x: -alt_raw[ev][x][3]):
            print(f"     {n:26s} {alt_final[ev][n]}   "
                  f"(unrounded +4 {alt_raw[ev][n][3]:.4f})")
        print(f"     ANY_NEIGHBOUR (alt frame): "
              f"{[any_published(alt_final, alt_raw, ev, k, ALT_ORDER) for k in range(4)]}")

    out = os.path.join(SPREAD, f"{FORECAST_DATE.isoformat()}_full.csv")
    rows = write_csv(final, raw, out)
    print()
    self_check(rows, final, raw)
    print(f"wrote {len(rows)} rows -> {out}")


if __name__ == "__main__":
    main()
