#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
spread_forecast_2026-09-29.py
=============================

Cross-border spillover forecast for the 2026 Bundibugyo virus (BDBV) outbreak.

Source country    : DRC (the *source* of spillover; never a forecast target).
Forecast targets  : the nine land-border neighbours of DRC
                    (Angola, Burundi, Central African Republic, Republic of the
                    Congo, Rwanda, South Sudan, Tanzania, Uganda, Zambia)
                    plus an ANY_NEIGHBOUR aggregate.
forecast_date     : 2026-09-29   (pipeline runtime contract)
information cutoff: 2026-09-29T01:00Z
Outputs           : forecasts/spread/2026-09-29_full.csv   (80 data rows)

Runs on the Python standard library only (no numpy / pandas), so it is
reproducible anywhere:

    python3 reasoning/code/spread_forecast_2026-09-29.py \
        --repo /home/user/Ebola-Forecast-Claude-Numbers-Full

--------------------------------------------------------------------------
PROVENANCE OF EVERY INPUT
--------------------------------------------------------------------------
IN-REPO (the only source of current-outbreak case / death figures):
  data/processed/DRC_numerical_data_daily.csv            national daily series
  data/processed/uganda/numerical_data_uganda_cases.csv  Uganda daily cases
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
  data/processed/README_bdbv2026_mobility_data.md        cross-border PoE vector
  forecasts/spread/2026-08-04_spar_capacities.json       WHO e-SPAR 2024 caps
  reasoning/2026-09-22_spread-forecast-full.md           prior (parameter table)

WEB (public, non-actionable forecast context only; no outbreak count is taken
from the web except as a cross-check, and no probability is taken from anyone):
  W1  WHO DON618, published 2026-09-25 — 63 health zones over 7 provinces
      (Bas-Uele, Haut-Uele, Ituri, North Kivu, South Kivu, Sud Ubangi, Tshopo);
      two NEW zones, Dungu (Haut-Uele, on the South Sudan border) and Bulu
      (Sud Ubangi, on the CAR border); 7,890 confirmed / 3,799 deaths as of
      2026-09-23, CFR 48.1%; the expansion "increases the risk of cross-border
      transmission"; WHO risk assessment (as of 2026-08-14) DRC very high,
      BORDERING COUNTRIES HIGH, rest of the African Region and global LOW;
      Uganda's outbreak ended after its 42-day countdown.
      https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618
      [re-verified 2026-09-29; the 7,890 / 3,799 figures agree EXACTLY with the
       in-repo series row for 2026-09-23 — an independent check on the feed,
       not a substitute for it]
  W2  ECDC outbreak page, last updated 2026-09-28 17:05 — DRC 8,067 confirmed /
      3,901 deaths as of 2026-09-26; Uganda 20 cases (May-June 2026), outbreak
      DECLARED ENDED 2026-08-25 after 42 days with no new confirmed case; the
      only other countries with cases are Germany 2 and France 1 (imported /
      medically evacuated) and US evacuees — i.e. NO DRC land-border neighbour
      other than Uganda has reported a confirmed case.
      https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda
      [re-verified 2026-09-29; 8,067 / 3,901 agree EXACTLY with the in-repo
       anchor row for 2026-09-26]
  W3  Al Jazeera, 2026-09-25 — Bulu (Sud Ubangi) on the CAR border, Dungu
      (Haut-Uele) on the South Sudan border; WHO DG on conflict, displacement
      and access; ~30,000 of an estimated 420,000 contacts listed.
      https://www.aljazeera.com/news/2026/9/25/dr-congos-ebola-outbreak-spreads-to-two-new-health-zones
  W4  Wikipedia, "Zongo, Sud-Ubangi (DR Congo)" — Zongo lies on the south bank
      of the Ubangi, directly across from Bangui (CAR capital).
      https://en.wikipedia.org/wiki/Zongo,_Sud-Ubangi_(DR_Congo)
  W5  Al Jazeera, 2026-08-26 — WHO says the Uganda outbreak is over; declared
      2026-08-25 after 42 days without a new confirmed case; 20 cases total.
      https://www.aljazeera.com/news/2026/8/26/world-health-organization-says-ebola-outbreak-in-uganda-is-over
  (all accessed 2026-09-29, i.e. at/before the information cutoff)

NOTE ON W1/W2 AND UGANDA.  The in-repo Uganda files stop at 2026-07-28, so the
question "has any neighbour reported a case since?" cannot be answered in-repo.
W1 and W2 answer it: Uganda's outbreak was declared over on 2026-08-25 and no
other land-border neighbour has reported a confirmed case up to 2026-09-28.
That is a NEGATIVE observation and it enters the model only through the
calibration of kappa (section 8.7), never as a case count.

Earlier rounds' web sources S1-S44 are carried through this model only via the
parameter values documented in reasoning/2026-09-22_spread-forecast-full.md
(sections 4.2-4.5); they are reproduced below as named constants.

--------------------------------------------------------------------------
SAFETY BOUNDARY
--------------------------------------------------------------------------
Population-level importation / spillover risk only.  No laboratory, diagnostic,
sample-handling, clinical-management, dosing or other operational protocol
content is used, stored or produced anywhere in this script or its sources.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import os
import sys
from collections import OrderedDict

# =========================================================================
# 0.  RUN CONFIGURATION  (the only block that is re-dated between rounds)
# =========================================================================

FORECAST_DATE = dt.date(2026, 9, 29)          # pipeline runtime contract
CUTOFF_DATE = dt.date(2026, 9, 29)            # information cutoff 01:00Z
SOURCE_COUNTRIES = "DRC"                      # DRC is the source, not a target
N_HORIZONS = 4                                # first four Sundays > forecast_date
OUT_CSV_NAME = "2026-09-29_full.csv"

CSV_HEADER = [
    "forecast_date", "anchor_date", "days_from_anchor", "source_countries",
    "neighbour_country", "event", "horizon", "horizon_date", "probability",
]

PROB_DP = 3            # probabilities reported to 3 decimal places
PROB_FLOOR = 0.001     # no published probability is 0.000 (nor 1.000):
                       # these events are rare, not impossible.

# =========================================================================
# 1.  NEIGHBOUR SET
# =========================================================================
# DRC's nine land-border neighbours.  Countries with only isolated imported or
# medevac cases and no DRC land border (France, Germany, United States) are NOT
# neighbours and are excluded, as are Sudan, Kenya, Malawi and Mozambique,
# none of which borders DRC.  Uganda IS a land neighbour and IS a target: the
# event is a NEW confirmed case reported after the cutoff, so Uganda's 20
# May-June cases do not satisfy it.
NEIGHBOURS = [
    "Uganda", "South Sudan", "Central African Republic", "Rwanda",
    "Republic of the Congo", "Burundi", "Angola", "Tanzania", "Zambia",
]
AGGREGATE_LABEL = "ANY_NEIGHBOUR"
FORBIDDEN_AS_NEIGHBOUR = [
    "DRC", "Democratic Republic of the Congo", "Congo (DRC)",
    "France", "Germany", "United States", "Kenya", "Sudan",
    "Malawi", "Mozambique",
]

# =========================================================================
# 2.  JUDGMENT CALLS AS NAMED PARAMETERS
# =========================================================================
# -- 2.1 nowcast / source-pressure ---------------------------------------
N_WEEKS_DOW = 5        # complete Sun-ending weeks used to estimate the Sunday
                       # reporting share (day-of-week completion factor)
N_WEEKS_FIT = 5        # points in the log-linear weekly trend fit
DAMP = 0.93            # damping on the fitted weekly log-growth: the
                       # cumulative exponent at horizon k is b * sum_{j=1..k}
                       # DAMP**j, so a fitted decline flattens instead of
                       # compounding.  Carried unchanged from 2026-07-28.
V3_HALFLIFE_RUNS = 3.0 # recency half-life (in runs) of the back-test weights
V3_SHRINK = 0.5        # half-strength application of the bias correction
                       # (guards against over-fitting a 9-point back-test)

# -- 2.2 detection-lag kernels -------------------------------------------
# Lag from a DRC confirmed case being REPORTED to a linked neighbour case being
# REPORTED: travel + incubation (BDBV ~6-8 d) + care-seeking + confirmation.
LAG_IMPORT_DAYS = (0, 7, 14, 21)
LAG_IMPORT_W = (0.20, 0.40, 0.25, 0.15)       # mean 9.45 d
# Same, plus one onward generation (serial interval ~14 d) and its detection.
LAG_LOCAL_DAYS = (14, 21, 28, 35)
LAG_LOCAL_W = (0.15, 0.30, 0.30, 0.25)        # mean 25.55 d
# These kernels replace the prior rounds' "forward window + additive pipeline"
# construction.  A convolution conserves probability mass (each source case
# contributes exactly once, at some lag); the additive pipeline did not.

# -- 2.3 three-regime control mixture ------------------------------------
# Scenario mixture over DRC-side control, applied multiplicatively to the
# hazard.  Weights revised this round: see REGIME_NOTE.
REGIME_WEIGHTS = (0.78, 0.20, 0.02)           # controls hold / erosion / collapse
REGIME_MULTS = (1.0, 4.0, 8.0)
REGIME_NOTE = (
    "erosion weight 0.18 -> 0.20.  Up: WHO DON618 (W1, published 2026-09-25) "
    "records two NEW affected health zones in one week, BOTH on international "
    "borders, and a brand-new seventh province (Sud Ubangi) far from the "
    "epicentre -- 63 health zones over seven provinces; W3 records only ~30,000 "
    "of an estimated 420,000 contacts listed (~7%) and the WHO DG citing "
    "conflict, displacement and access problems.  Down: confirmed incidence has "
    "fallen three weeks running in the in-repo series.  The geographic expansion "
    "is priced explicitly in C_i (below) so it is NOT double-counted here; the "
    "+0.02 is for the contact-tracing shortfall alone, which is a control-quality "
    "signal independent of geography.  "
    "NOT used as evidence either way: the fall in "
    "national_suspected_cases_in_isolation from 885 (2026-09-22) to 453 "
    "(2026-09-23), which persists at ~450-475 thereafter.  A ~49% single-day drop "
    "in a stock variable with no corresponding movement in confirmed cases, deaths "
    "or recoveries is far more consistent with a sitrep column/extraction change "
    "than with epidemiology, so this channel is treated as ENDING 2026-09-22 and "
    "enters no parameter.  It is in any case not an input to the hazard: the model "
    "reads only cumulative confirmed cases and deaths."
)

# -- 2.4 calibration -----------------------------------------------------
PHASE_SPLIT_DATE = dt.date(2026, 6, 21)   # Uganda's last confirmed case (in-repo)
OUTBREAK_START_CASES = 8                  # DRC cumulative confirmed on 2026-05-14
UGANDA_INREPO_END = dt.date(2026, 7, 28)  # last date in the in-repo Uganda files
JEFFREYS_A = 0.5                          # Gamma(0.5, n) mean = 0.5/n on a zero
TAU_STALE_DAYS = 42.0                     # verification-decay time constant
W_CONSERV_CAP = 0.5                       # w_conserv = 0.5*exp(-stale/TAU)

# -- 2.5 structural priors carried from the prior round -------------------
K_DISP = 0.18          # negative-binomial dispersion for onward spread (S1);
                       # q_i = 1 - (1 + R_i/k)^(-k)
G_BASE = 0.735         # probability that a chain missed at importation is
                       # recognised inside the forecast window.  Reproduces the
                       # prior round's published dEff column exactly to 2 dp for
                       # all eight carried-over countries (see docstring of
                       # reasoning/2026-09-29_spread-forecast-full.md, sec. 4.3).
S_REF_C11 = 67.0       # SPAR C11 at which the porosity multiplier S = 1.00
S_SLOPE = 0.0303       # S_i = 1 + S_SLOPE * max(0, S_REF_C11 - C11_i)
                       # Reproduces the prior's S column exactly (20->2.42,
                       # 27->2.21, 33->2.03, 47->1.61, 67->1.00).

# =========================================================================
# 3.  COUNTRY PARAMETER TABLE
# =========================================================================
# C_i : corridor coupling to active DRC transmission, Uganda corridor == 1.0
# A_i : air-travel term (structural prior; ~11% of total weight)
# d_i : detection probability for an imported case (SPAR composite x readiness
#       x preparedness uplifts), post-uplift, as published in the prior round
# R_i : effective reproduction number of an introduced case under the national
#       response; anchored on Uganda's REALISED 5 local / 15 imported = 0.33
# sv_i: chain-recognition factor (probability a sparked chain is recognised and
#       officially confirmed as locally acquired)
#
# All d_i, R_i, sv_i and A_i for the eight non-Uganda neighbours are carried
# UNCHANGED from reasoning/2026-09-22_spread-forecast-full.md sec. 4.3.
# C_i is revised this round for South Sudan, CAR, Republic of the Congo and
# Rwanda (see C_REVISIONS).

C_PRIOR = {                     # 2026-09-22 published C vector
    "Uganda": 1.000,            # reference corridor (was outside the target set)
    "South Sudan": 0.222,
    "Central African Republic": 0.086,
    "Rwanda": 0.128,
    "Burundi": 0.052,
    "Republic of the Congo": 0.042,
    "Tanzania": 0.031,
    "Zambia": 0.017,
    "Angola": 0.013,
}

C_REVISIONS = {
    # South Sudan: Dungu health zone (Haut-Uele) newly affected and ON the
    # South Sudan border (W1, W3); Haut-Uele 6/13 -> 7/13 health zones.  The
    # segment was already counted, so the uplift is the density increase
    # (+17%) plus a border-proximity premium for a border rather than an
    # interior zone.
    "South Sudan": ("mult", 1.25, "Dungu (Haut-Uele) newly affected, on the SS border"),
    # CAR: a NEW province, Sud Ubangi, with Bulu health zone on the CAR border
    # (W1, W3).  Sud Ubangi's river frontier includes Zongo, directly opposite
    # Bangui, CAR's capital (W4).  This is a second, independent and far
    # higher-volume border segment than the existing Bas-Uele forest border.
    # New segment = 0.25 (Zongo-Bangui corridor volume relative to the Uganda
    # reference) x 0.40 (one newly affected border zone of 16 in the province;
    # activity discount) = 0.100, ADDED to the existing 0.086.
    "Central African Republic": ("add", 0.100, "Bulu (Sud Ubangi) on the CAR border, facing Bangui"),
    # Republic of the Congo: Sud Ubangi also faces RoC (Likouala) downstream on
    # the Ubangi, but Bulu is reported on the CAR-facing border and the
    # RoC-facing reach is far less populated and less trafficked: the new
    # segment is weighted at 0.18x the CAR segment.
    "Republic of the Congo": ("add", 0.018, "Sud Ubangi's RoC-facing Ubangi reach (Likouala)"),
    # Rwanda: HALF-reversion of the 2026-09-15 Kayna uplift (0.111 -> 0.128).
    # Three DONs and three weeks have passed with NO successor health zone
    # south of Kayna; North Kivu holds at 16/34 and South Kivu at 1/34 (W1).
    # The prior round set exactly this trigger.
    "Rwanda": ("set", 0.120, "half-reversion of the Kayna uplift; no successor zone in 3 weeks"),
}

BASE_PARAMS = {
    #                          A_i     d_i     R_i    sv_i
    "Uganda":                 (0.025, None,   0.33,  0.85),  # d derived below
    "South Sudan":            (0.010, 0.377,  0.64,  0.68),
    "Central African Republic": (0.006, 0.188, 1.78,  0.35),
    "Rwanda":                 (0.022, 0.579,  0.51,  0.63),
    "Burundi":                (0.010, 0.285,  0.68,  0.57),
    "Republic of the Congo":  (0.025, 0.263,  1.38,  0.45),
    "Tanzania":               (0.012, 0.485,  0.69,  0.58),
    "Angola":                 (0.018, 0.516,  0.99,  0.78),
    "Zambia":                 (0.012, 0.532,  0.57,  0.72),
}

# Uganda's detection is DERIVED rather than carried, because Uganda was the
# reference corridor (not a target) in every previous round:
#   det_score = 0.25*C11 + 0.45*C6 + 0.30*C5   (weights from the prior round;
#     C11 is down-weighted because four independent sources find PoE screening
#     under-performs)
#   d = det_score * E_READY_UGANDA * ECSA_UPLIFT, clipped to D_MAX
DET_W_C11, DET_W_C6, DET_W_C5 = 0.25, 0.45, 0.30
E_READY_UGANDA = 1.10   # highest readiness multiplier in the set, justified by
                        # REALISED performance in this outbreak: Uganda detected
                        # 15 importations, listed 831 contacts of which 821
                        # completed 21-day follow-up, and screened 5,465
                        # travellers (all in-repo).  Kenya's was 1.014.
ECSA_UPLIFT = 1.08      # ECSA-HC preparedness programme (prior round, S37)
D_MAX = 0.85

# Back-test of this model family's +1-window source-pressure projection.
# (run label, window, projected, realised, realised-source note)
# Realised values are re-read from the current in-repo series at run time where
# the window is fully observed; the 2026-09-22 entry is 8/9 days observed and is
# completed with the same Sunday share used for the nowcast.
BACKTESTS = [
    # run,          win_start,          win_end,            projected
    ("2026-07-28", dt.date(2026, 7, 25), dt.date(2026, 8, 2), 877.0),
    ("2026-08-04", dt.date(2026, 8, 2),  dt.date(2026, 8, 9), 688.0),
    ("2026-08-11", dt.date(2026, 8, 8),  dt.date(2026, 8, 16), 654.0),
    ("2026-08-18", dt.date(2026, 8, 15), dt.date(2026, 8, 23), 738.0),
    ("2026-08-25", dt.date(2026, 8, 20), dt.date(2026, 8, 30), 886.0),
    ("2026-09-01", dt.date(2026, 8, 30), dt.date(2026, 9, 6), 511.0),
    ("2026-09-08", dt.date(2026, 9, 5),  dt.date(2026, 9, 13), 581.0),
    ("2026-09-15", dt.date(2026, 9, 12), dt.date(2026, 9, 20), 632.0),
    ("2026-09-22", dt.date(2026, 9, 18), dt.date(2026, 9, 27), 656.0),
]
# Realised totals for the first seven are re-derived from the series; the
# published realised values in the prior rounds were 602, 579, 727, 639, 725,
# 586, 654 respectively.

# =========================================================================
# 4.  DATA LOADING
# =========================================================================


def load_drc_series(repo: str):
    """Return OrderedDict{date: cumulative_confirmed} from the in-repo series."""
    path = os.path.join(repo, "data", "processed", "DRC_numerical_data_daily.csv")
    out = OrderedDict()
    deaths = OrderedDict()
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            d = dt.date.fromisoformat(row["date"])
            v = row["national_cumulative_confirmed_cases"].strip()
            if v:
                out[d] = int(float(v))
            dv = row["national_cumulative_confirmed_deaths"].strip()
            if dv:
                deaths[d] = int(float(dv))
    if not out:
        raise SystemExit("no confirmed-case rows found in the DRC series")
    # coherence: cumulative series must be non-decreasing
    prev = None
    for d in sorted(out):
        if prev is not None and out[d] < prev:
            raise SystemExit("DRC cumulative confirmed series is not monotone at %s" % d)
        prev = out[d]
    return out, deaths


def load_uganda(repo: str):
    """Return (last_case_date, cumulative_cases, series_end_date)."""
    path = os.path.join(repo, "data", "processed", "uganda",
                        "numerical_data_uganda_cases.csv")
    last_case, cum, end = None, 0, None
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            d = dt.date.fromisoformat(row["date"])
            end = d
            cum = int(row["cumulative_confirmed_cases"])
            if int(row["new_confirmed_cases"]) > 0:
                last_case = d
    return last_case, cum, end


def load_spar(repo: str):
    path = os.path.join(repo, "forecasts", "spread", "2026-08-04_spar_capacities.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


# =========================================================================
# 5.  CALENDAR
# =========================================================================


def next_sundays(after: dt.date, n: int):
    """The first n Sundays strictly after `after`."""
    out, d = [], after + dt.timedelta(days=1)
    while len(out) < n:
        if d.weekday() == 6:       # Monday==0 ... Sunday==6
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def complete_sunday_weeks(cum, upto: dt.date, n: int):
    """The n most recent fully observed Sunday-ending weekly increments <= upto.

    Returns [(week_end_sunday, increment), ...] oldest first.
    """
    sundays = sorted(d for d in cum if d.weekday() == 6 and d <= upto)
    weeks = []
    for s in sundays:
        prev = s - dt.timedelta(days=7)
        if prev in cum:
            weeks.append((s, cum[s] - cum[prev]))
    return weeks[-n:]


def cum_at(cum, target: dt.date) -> float:
    """Cumulative confirmed cases at `target`, interpolating across series gaps.

    The in-repo DRC series is not gap-free, so an exact look-up can fail on a
    date the calibration needs (the phase split, the Uganda feed end).  Linear
    interpolation between the bracketing observed dates keeps the calibration
    well defined without inventing a reporting day.
    """
    if target in cum:
        return float(cum[target])
    before = [d for d in cum if d < target]
    after = [d for d in cum if d > target]
    if not before:
        return float(cum[min(cum)])
    if not after:
        return float(cum[max(cum)])
    b, a = max(before), min(after)
    frac = (target - b).days / float((a - b).days)
    return cum[b] + frac * (cum[a] - cum[b])


def daily_increments(cum):
    """{date: new confirmed on that date} for consecutive observed days."""
    inc = {}
    days = sorted(cum)
    for i in range(1, len(days)):
        if (days[i] - days[i - 1]).days == 1:
            inc[days[i]] = cum[days[i]] - cum[days[i - 1]]
    return inc


# =========================================================================
# 6.  SOURCE PRESSURE
# =========================================================================


def sunday_share(weeks, inc):
    """Mean Sunday share of the weekly total over the last N_WEEKS_DOW weeks."""
    shares = []
    for sun, tot in weeks:
        if sun in inc and tot > 0:
            shares.append(inc[sun] / float(tot))
    if not shares:
        raise SystemExit("cannot estimate the Sunday reporting share")
    return sum(shares) / len(shares)


def loglin_fit(values):
    """OLS on log(values) against 0..n-1.  Returns (slope_b, fitted_last)."""
    n = len(values)
    xs = list(range(n))
    ys = [math.log(v) for v in values]
    xbar = sum(xs) / float(n)
    ybar = sum(ys) / float(n)
    sxx = sum((x - xbar) ** 2 for x in xs)
    sxy = sum((xs[i] - xbar) * (ys[i] - ybar) for i in range(n))
    b = sxy / sxx
    a = ybar - b * xbar
    return b, math.exp(a + b * xs[-1])


def v3_factor(cum, inc, sun_share):
    """Recency-weighted, half-strength bias correction from the back-test."""
    rows = []
    for label, w0, w1, proj in BACKTESTS:
        if w0 in cum and w1 in cum:
            realised = float(cum[w1] - cum[w0])
            note = "observed"
        else:
            # window not fully observed: sum observed days and add the Sunday
            # share estimate for each missing Sunday.
            anchor = max(d for d in cum if d <= w1)
            realised = float(cum[anchor] - cum[w0])
            missing = [w0 + dt.timedelta(days=k)
                       for k in range(1, (w1 - w0).days + 1)
                       if w0 + dt.timedelta(days=k) > anchor]
            # each missing day is estimated at its day-of-week share of the
            # nowcast week; only Sundays occur here in practice.
            for m in missing:
                realised += NOWCAST_WEEK_TOTAL * (
                    sun_share if m.weekday() == 6 else (1.0 - sun_share) / 6.0)
            note = "%d/%d d completed" % ((w1 - w0).days - len(missing),
                                          (w1 - w0).days)
        rows.append((label, proj, realised, note))
    # recency weights, newest = 1.0
    k = len(rows)
    wts = [0.5 ** ((k - 1 - i) / V3_HALFLIFE_RUNS) for i in range(k)]
    num = sum(wts[i] * math.log(rows[i][1] / rows[i][2]) for i in range(k))
    den = sum(wts)
    logmean = num / den
    return math.exp(-V3_SHRINK * logmean), rows, logmean


def damped_projection(b, base, k):
    """Projection for forecast week k (1-based), damped log-growth."""
    expo = b * sum(DAMP ** j for j in range(1, k + 1))
    return base * math.exp(expo)


def effective_source(day_value, days, lag_days, lag_w):
    """Lag-convolved source pressure over an inclusive set of EVENT days.

    day_value(d) -> projected/observed DRC confirmed cases reported on day d.
    """
    total = 0.0
    for lag, wt in zip(lag_days, lag_w):
        s = sum(day_value(d - dt.timedelta(days=lag)) for d in days)
        total += wt * s
    return total


# =========================================================================
# 7.  HAZARD MODEL
# =========================================================================


def q_from_R(R):
    """P(>=1 onward generation) for a negative-binomial offspring law."""
    return 1.0 - (1.0 + R / K_DISP) ** (-K_DISP)


def regime_mix(lam):
    """Scenario-mixed P(>=1 event) for base intensity lam."""
    return sum(w * (1.0 - math.exp(-m * lam))
               for w, m in zip(REGIME_WEIGHTS, REGIME_MULTS))


def regime_mix_any(lam_total):
    """ANY_NEIGHBOUR under conditional independence GIVEN the control regime.

    Inside a regime the countries are independent, so the union intensity is
    the sum of the per-country intensities; the shared regime then induces the
    positive correlation between countries.  This is the dependence assumption
    published (it is <= the strict-independence value).
    """
    return regime_mix(lam_total)


# =========================================================================
# 8.  MAIN
# =========================================================================

NOWCAST_WEEK_TOTAL = None   # set in main(), used by v3_factor


def main():
    global NOWCAST_WEEK_TOTAL
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__)))))
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    repo = args.repo

    cum, deaths = load_drc_series(repo)
    inc = daily_increments(cum)
    ug_last_case, ug_cum, ug_end = load_uganda(repo)
    spar = load_spar(repo)

    # ---- 8.1 anchor ----------------------------------------------------
    # latest date on or before the cutoff reporting cumulative confirmed OR
    # cumulative deaths
    candidates = [d for d in set(list(cum) + list(deaths)) if d <= CUTOFF_DATE]
    anchor_date = max(candidates)
    anchor_cases = cum.get(anchor_date)
    anchor_deaths = deaths.get(anchor_date)
    # The anchor rule admits a date that reports deaths but not confirmed cases.
    # Source pressure is a case quantity, so fall back to the interpolated
    # cumulative-case value there rather than propagating None.
    if anchor_cases is None:
        anchor_cases = cum_at(cum, anchor_date)

    # ---- 8.2 horizons --------------------------------------------------
    horizons = next_sundays(FORECAST_DATE, N_HORIZONS)
    days_from_anchor = [(h - anchor_date).days for h in horizons]

    # ---- 8.3 nowcast of the partial week -------------------------------
    weeks = complete_sunday_weeks(cum, anchor_date, N_WEEKS_DOW)
    sun_share = sunday_share(weeks, inc)
    last_sunday = weeks[-1][0]
    observed_partial = cum[anchor_date] - cum[last_sunday]
    partial_days = (anchor_date - last_sunday).days
    nowcast_week_end = last_sunday + dt.timedelta(days=7)
    # fraction of the week observed, by day-of-week weight
    missing = [last_sunday + dt.timedelta(days=k)
               for k in range(partial_days + 1, 8)]
    missing_share = sum(sun_share if m.weekday() == 6 else (1.0 - sun_share) / 6.0
                        for m in missing)
    nowcast = observed_partial / (1.0 - missing_share)
    NOWCAST_WEEK_TOTAL = nowcast

    # ---- 8.4 weekly trend fit and projection ---------------------------
    fit_series = [w[1] for w in weeks[-(N_WEEKS_FIT - 1):]] + [nowcast]
    b, base = loglin_fit(fit_series)
    v3, bt_rows, bt_logmean = v3_factor(cum, inc, sun_share)
    proj = [damped_projection(b, base, k) * v3 for k in range(1, N_HORIZONS + 1)]

    # ---- 8.5 a daily source-pressure function --------------------------
    week1_start = nowcast_week_end + dt.timedelta(days=1)

    def day_value(d):
        if d in inc:                       # observed
            return float(inc[d])
        if d == nowcast_week_end:          # the one nowcast day of week 0
            return nowcast * sun_share
        if d < min(inc):                   # before the series starts
            return 0.0
        if d > anchor_date:                # forward projection
            k = (d - week1_start).days // 7 + 1
            if 1 <= k <= N_HORIZONS:
                return proj[k - 1] / 7.0
            if k > N_HORIZONS:
                return proj[-1] / 7.0
        return 0.0                         # observed-series gaps (rare)

    # event windows: (cutoff, horizon], inclusive day lists
    event_days = []
    for h in horizons:
        n = (h - CUTOFF_DATE).days + 1
        event_days.append([CUTOFF_DATE + dt.timedelta(days=i) for i in range(n)])

    eff_imp = [effective_source(day_value, dd, LAG_IMPORT_DAYS, LAG_IMPORT_W)
               for dd in event_days]
    eff_loc = [effective_source(day_value, dd, LAG_LOCAL_DAYS, LAG_LOCAL_W)
               for dd in event_days]

    # ---- 8.6 country parameters ----------------------------------------
    C = dict(C_PRIOR)
    for ctry, (kind, val, _why) in C_REVISIONS.items():
        if kind == "mult":
            C[ctry] = C[ctry] * val
        elif kind == "add":
            C[ctry] = C[ctry] + val
        else:
            C[ctry] = val

    # Uganda's detection, derived
    ug = spar["Uganda"]["caps"]
    det_score = (DET_W_C11 * ug["11"] + DET_W_C6 * ug["6"] + DET_W_C5 * ug["5"]) / 100.0
    d_uganda = min(D_MAX, det_score * E_READY_UGANDA * ECSA_UPLIFT)

    params = {}
    for ctry in NEIGHBOURS:
        A, d, R, sv = BASE_PARAMS[ctry]
        if d is None:
            d = d_uganda
        c11 = spar[ctry]["caps"]["11"]
        S = 1.0 + S_SLOPE * max(0.0, S_REF_C11 - c11)
        w = C[ctry] * S + A
        q = q_from_R(R)
        d_eff = d + (1.0 - d) * q * sv * G_BASE
        params[ctry] = dict(C=C[ctry], S=S, A=A, w=w, d=d, R=R, q=q, sv=sv,
                            d_eff=d_eff, c11=c11)

    sum_w = sum(p["w"] for p in params.values())
    sum_wd = sum(p["w"] * p["d_eff"] for p in params.values())

    # ---- 8.7 calibration of kappa --------------------------------------
    # Phase 1 : outbreak start -> 2026-06-21 (Uganda's last case).  DRC source
    #           cases produced 15 DETECTED importations, all into Uganda.
    # Phase 2 : 2026-06-21 -> anchor.  ZERO detected appearances in ANY of the
    #           nine (in-repo for Uganda to 2026-07-28; web-verified to
    #           2026-09-28 by W1 and W2).  We calibrate on phase 2, the regime
    #           we are forecasting.
    # The in-repo series has calendar gaps (e.g. 2026-06-26, 06-28, 07-16,
    # 07-28/29, and a blank confirmed cell on 08-05), so every cumulative
    # look-up goes through cum_at(), which linearly interpolates rather than
    # raising KeyError on a missing date.
    c_split = cum_at(cum, PHASE_SPLIT_DATE)
    n_phase2 = anchor_cases - c_split
    n_phase1 = c_split - OUTBREAK_START_CASES
    # Route ii - pooled zero over the WHOLE nine-country weight base.
    r_ii = JEFFREYS_A / float(n_phase2)
    # Route i  - the conservative reading: trust only the IN-REPO Uganda zero
    #            (2026-06-21 -> 2026-07-28) and scale it to the pooled base.
    c_ug_end = cum_at(cum, UGANDA_INREPO_END)
    n_route_i = c_ug_end - c_split
    r_i_ug = JEFFREYS_A / float(n_route_i)
    pu = params["Uganda"]
    r_i_pooled = r_i_ug * sum_wd / (pu["w"] * pu["d_eff"])
    # Blend: the weight on the conservative in-repo-only reading decays as the
    # in-repo Uganda feed ages and the independently verified zero accumulates.
    stale = (FORECAST_DATE - ug_end).days
    w_conserv = W_CONSERV_CAP * math.exp(-stale / TAU_STALE_DAYS)
    r_pooled = w_conserv * r_i_pooled + (1.0 - w_conserv) * r_ii
    kappa = r_pooled / sum_wd

    # ---- 8.8 probabilities ---------------------------------------------
    rho_imp = {c: kappa * params[c]["w"] * params[c]["d_eff"] for c in NEIGHBOURS}
    rho_loc = {c: kappa * params[c]["w"] * params[c]["q"] * params[c]["sv"]
               for c in NEIGHBOURS}

    p_imp, p_loc = {}, {}
    for c in NEIGHBOURS:
        p_imp[c] = [regime_mix(rho_imp[c] * eff_imp[k]) for k in range(N_HORIZONS)]
        p_loc[c] = [regime_mix(rho_loc[c] * eff_loc[k]) for k in range(N_HORIZONS)]

    tot_imp = sum(rho_imp.values())
    tot_loc = sum(rho_loc.values())
    p_imp[AGGREGATE_LABEL] = [regime_mix_any(tot_imp * eff_imp[k])
                              for k in range(N_HORIZONS)]
    p_loc[AGGREGATE_LABEL] = [regime_mix_any(tot_loc * eff_loc[k])
                              for k in range(N_HORIZONS)]

    def publish(x):
        return round(max(PROB_FLOOR, min(1.0 - PROB_FLOOR, x)), PROB_DP)

    pub_imp = {c: [publish(v) for v in p_imp[c]] for c in p_imp}
    pub_loc = {c: [publish(v) for v in p_loc[c]] for c in p_loc}

    # enforce monotonicity and local <= imported on the PUBLISHED grid
    for c in pub_imp:
        for k in range(1, N_HORIZONS):
            pub_imp[c][k] = max(pub_imp[c][k], pub_imp[c][k - 1])
            pub_loc[c][k] = max(pub_loc[c][k], pub_loc[c][k - 1])
        for k in range(N_HORIZONS):
            pub_loc[c][k] = min(pub_loc[c][k], pub_imp[c][k])

    # ---- 8.9 write the CSV ---------------------------------------------
    order = sorted(NEIGHBOURS, key=lambda c: -p_imp[c][-1]) + [AGGREGATE_LABEL]
    # The pipeline requires exactly ONE spillover CSV for this round at the
    # canonical path, so an existing file is OVERWRITTEN rather than sidestepped
    # with a _v2 suffix.  (The earlier version of this script auto-incremented to
    # _full_v2.csv whenever the target existed, which silently violated that
    # contract because an untrusted draft already occupied the canonical path.)
    out_path = args.out or os.path.join(repo, "forecasts", "spread", OUT_CSV_NAME)
    rows = []
    for ctry in order:
        for event, table in (("imported_case", pub_imp), ("local_transmission", pub_loc)):
            for k in range(N_HORIZONS):
                rows.append([
                    FORECAST_DATE.isoformat(), anchor_date.isoformat(),
                    days_from_anchor[k], SOURCE_COUNTRIES, ctry, event,
                    "+%d" % (k + 1), horizons[k].isoformat(),
                    "%.3f" % table[ctry][k],
                ])
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        wtr = csv.writer(fh)
        wtr.writerow(CSV_HEADER)
        wtr.writerows(rows)

    # ---- 8.10 self-check ------------------------------------------------
    fails = []
    if len(rows) != 80:
        fails.append("row count %d != 80" % len(rows))
    for c in order:
        for tbl in (pub_imp, pub_loc):
            v = tbl[c]
            if any(not (0.0 <= x <= 1.0) for x in v):
                fails.append("%s out of [0,1]" % c)
            if any(v[i] < v[i - 1] for i in range(1, N_HORIZONS)):
                fails.append("%s not non-decreasing" % c)
        if any(pub_loc[c][k] > pub_imp[c][k] for k in range(N_HORIZONS)):
            fails.append("%s local > imported" % c)
    for k in range(N_HORIZONS):
        for tbl in (pub_imp, pub_loc):
            per = [tbl[c][k] for c in NEIGHBOURS]
            if not (max(per) - 1e-12 <= tbl[AGGREGATE_LABEL][k]
                    <= min(1.0, sum(per)) + 1e-12):
                fails.append("ANY out of bounds at +%d" % (k + 1))
    for bad in FORBIDDEN_AS_NEIGHBOUR:
        if bad in order:
            fails.append("forbidden neighbour %s present" % bad)

    # ---- 8.11 report ----------------------------------------------------
    out = sys.stdout.write
    out("CSV                : %s  (%d rows)\n" % (out_path, len(rows)))
    out("anchor             : %s  cases=%s deaths=%s\n"
        % (anchor_date, anchor_cases, anchor_deaths))
    out("horizons           : %s\n" % ", ".join(
        "%s(+%d, %dd)" % (h, i + 1, days_from_anchor[i])
        for i, h in enumerate(horizons)))
    out("weekly (complete)  : %s\n" % ", ".join("%s=%d" % (s, v) for s, v in weeks))
    out("sunday share       : %.5f   nowcast wk %s = %.1f (obs %d over %d d)\n"
        % (sun_share, nowcast_week_end, nowcast, observed_partial, partial_days))
    out("fit series         : %s\n" % ["%.1f" % v for v in fit_series])
    out("log-growth b       : %.6f  (=%.4f/week)  base=%.2f\n"
        % (b, math.exp(b), base))
    out("V3 backtest logmean: %.6f  -> factor %.6f\n" % (bt_logmean, v3))
    for lbl, pr, re_, note in bt_rows:
        out("   %s  proj %.0f  real %.1f  ratio %.3f  (%s)\n"
            % (lbl, pr, re_, pr / re_, note))
    out("projections (7d)   : %s\n" % ["%.1f" % p for p in proj])
    out("eff source imported: %s\n" % ["%.1f" % e for e in eff_imp])
    out("eff source local   : %s\n" % ["%.1f" % e for e in eff_loc])
    out("phase1 / phase2 n  : %d / %d  (split %s)\n"
        % (n_phase1, n_phase2, PHASE_SPLIT_DATE))
    out("route ii rate      : %.6e   route i (Uganda, n=%.0f) -> pooled %.6e\n"
        % (r_ii, n_route_i, r_i_pooled))
    out("stale / w_conserv  : %d d / %.6f\n" % (stale, w_conserv))
    out("pooled rate        : %.6e    kappa = %.6e\n" % (r_pooled, kappa))
    out("sum w / sum w*dEff : %.5f / %.5f\n" % (sum_w, sum_wd))
    out("regime mean mult   : %.3f\n"
        % sum(w * m for w, m in zip(REGIME_WEIGHTS, REGIME_MULTS)))
    out("\n%-27s %6s %6s %6s %6s | %6s %6s %6s %6s\n"
        % ("country", "imp+1", "+2", "+3", "+4", "loc+1", "+2", "+3", "+4"))
    for c in order:
        out("%-27s %6.3f %6.3f %6.3f %6.3f | %6.3f %6.3f %6.3f %6.3f\n"
            % (c, pub_imp[c][0], pub_imp[c][1], pub_imp[c][2], pub_imp[c][3],
               pub_loc[c][0], pub_loc[c][1], pub_loc[c][2], pub_loc[c][3]))
    out("\nunrounded +4: %s\n" % ", ".join(
        "%s=%.4f" % (c, p_imp[c][-1]) for c in order))
    out("SELF-CHECK: %s\n" % ("PASS" if not fails else "FAIL -> " + "; ".join(fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
