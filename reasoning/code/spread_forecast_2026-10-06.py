#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
spread_forecast_2026-10-06.py
=============================

Cross-border spillover forecast for the 2026 Bundibugyo virus (BDBV) outbreak.

Source country    : DRC (the *source* of spillover; never a forecast target).
Forecast targets  : the nine land-border neighbours of DRC
                    (Angola, Burundi, Central African Republic, Republic of the
                    Congo, Rwanda, South Sudan, Tanzania, Uganda, Zambia)
                    plus an ANY_NEIGHBOUR aggregate.
forecast_date     : 2026-10-06   (pipeline runtime contract)
information cutoff: 2026-10-06T01:00Z
Outputs           : forecasts/spread/2026-10-06_full.csv   (80 data rows)

Standard library only (no numpy / pandas):

    python3 reasoning/code/spread_forecast_2026-10-06.py \
        --repo /home/user/Ebola-Forecast-Claude-Numbers-Full

--------------------------------------------------------------------------
!! RUNTIME NOTE -- READ FIRST !!
--------------------------------------------------------------------------
This script was NOT EXECUTED in the session that produced the published CSV.
Every attempt to run an interpreter through the Bash tool in that session was
refused by a harness-level safety check that described itself as triggered by
earlier conversation content and as persistent for the remainder of the
session.  Read-only shell (cat/sed/head/grep) and file writes worked; `python3`
and `awk` did not.  Nothing was worked around.

The 80 published values were therefore produced by carrying out this model's
arithmetic by hand, step by step, and every step is shown in
reasoning/2026-10-06_spread-forecast-full.md (sections 4 and 5), so that any
CSV value can be re-derived without a computer.

FIRST ACTION FOR WHOEVER RUNS THIS NEXT: execute the script and diff its
emitted CSV against forecasts/spread/2026-10-06_full.csv.  Any discrepancy is
an arithmetic slip in the reasoning document, not a change of method.  (The
same block hit the 2026-09-29 round; that round's script, when finally run,
is the right thing to diff against its own published CSV too.)

--------------------------------------------------------------------------
PROVENANCE OF EVERY INPUT
--------------------------------------------------------------------------
IN-REPO (the ONLY source of current-outbreak case / death figures):
  data/processed/DRC_numerical_data_daily.csv            national daily series
                                                         (2026-05-14 .. 2026-10-02)
  data/processed/uganda/numerical_data_uganda_cases.csv  Uganda daily cases
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
  data/processed/README_bdbv2026_mobility_data.md        cross-border PoE vector
  forecasts/spread/2026-08-04_spar_capacities.json       WHO e-SPAR 2024 caps
  reasoning/2026-09-29_spread-forecast-full.md           prior (parameter table)
  forecasts/spread/2026-09-29_full.csv                   prior published grid

WEB (public, non-actionable forecast context only; no current-outbreak count
and no probability is taken from the web -- web figures are cross-checks and
qualitative drivers only.  All accessed 2026-10-06, all published <= cutoff):

  W1  WHO DON618, published 2026-09-25 -- 7,890 confirmed / 3,799 deaths as of
      2026-09-23 (matches the in-repo 2026-09-23 row EXACTLY); 63 health zones
      over seven provinces (Bas-Uele, Haut-Uele, Ituri, North Kivu, South Kivu,
      Sud Ubangi, Tshopo), of which 48 zones in six provinces reported cases in
      the preceding 21 days; Ituri 6,032 cumulative, North Kivu 1,480; 83.4% of
      IDENTIFIED contacts under active monitoring as of 2026-09-23; risk
      assessment unchanged -- DRC VERY HIGH, neighbouring countries HIGH, rest
      of the African Region and global LOW; no country other than DRC and
      Uganda reporting cases.  Still the latest DON at the cutoff (no DON619).
      https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618

  W2  ECDC outbreak page, LAST UPDATED 2026-10-05 16:30 -- DRC 8,442 confirmed
      / 4,080 deaths as of 2026-10-02, which matches the in-repo ANCHOR ROW
      EXACTLY.  Countries with cases: DRC 8,442; Uganda 20 (May-June 2026,
      outbreak ended 2026-08-25); Germany 2; France 1; Netherlands 1 (admitted
      2026-10-01); United Kingdom 1.  "Only Uganda among DRC's nine land
      neighbours has reported confirmed cases."
      https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda

  W3  PBS NewsHour / AP, published 2026-09-11 -- the Sud-Ubangi index case: a
      23-year-old man who DEPARTED SOUTH KIVU AND TRAVELLED TO RWANDA AND
      UGANDA within three weeks, then to Ituri, then north-west through Tshopo
      and Mongala to Sud-Ubangi, dying at GWAKA (Budjala territory, Sud-Ubangi
      interior).  Local lawmaker on cross-border fear; WHO on CAR / South Sudan
      risk.  (Bloomberg, same date, carries the same travel route in its
      headline.)
      https://www.pbs.org/newshour/world/ebola-outbreak-in-congo-spreads-to-a-7th-province

  W4  Al Jazeera, 2026-09-25 -- Bulu (Sud Ubangi) on the CAR-facing border and
      Dungu (Haut-Uele) on the South Sudan border; WHO DG on conflict,
      displacement and access; ~30,000 of an estimated 420,000 contacts listed.
      https://www.aljazeera.com/news/2026/9/25/dr-congos-ebola-outbreak-spreads-to-two-new-health-zones-who-says

  W5  Wikipedia "2026 Central Africa Ebola epidemic", read 2026-10-06 --
      provincial tabulation AS OF 2026-10-02: Ituri 6,370 / North Kivu 1,657 /
      Haut-Uele 352 / Tshopo 48 / Bas-Uele 10 / South Kivu 3 / Sud-Ubangi 2.
      These SUM TO 8,442, i.e. exactly the in-repo national anchor, which is
      why the provincial split is usable as a driver even though it is a web
      source.  Health zones as of 2026-09-26: 64 zones -- Ituri 28/36, NORTH
      KIVU 17/34 (up from 16/34 in W1), South Kivu 1/34, Haut-Uele 7/13,
      Tshopo 7/23, Bas-Uele 3/11, Sud-Ubangi 1/16.
      https://en.wikipedia.org/wiki/2026_Central_Africa_Ebola_epidemic

  W6  Wikipedia "2026 Ebola epidemic", read 2026-10-06 -- gives DRC as
      "8,463 / 4,082 as of 2 October 2026".  THIS DISAGREES WITH THE IN-REPO
      SERIES AND WITH ECDC (8,442 / 4,080).  The excess is exactly
      +21 cases / +2 deaths = Uganda 20 + France 1 cases and Uganda's 2 deaths,
      i.e. the row is an all-country total mislabelled as DRC.  The in-repo
      figure is used; the disagreement is recorded in the reasoning document.
      https://en.wikipedia.org/wiki/2026_Ebola_epidemic

  W7  COMPARATOR FORECASTS (used only as external calibration checks; no value
      is blended into this model):
      (a) Chamla et al., Lancet Infect Dis, doi:10.1016/S1473-3099(26)00320-8 --
          a recalibrated stochastic study using a daily Poisson hazard driven by
          infectious prevalence, country-specific cross-border mobility, PoE
          detection sensitivity from JEE, and travel-while-infectious fractions
          (Uganda 12%, South Sudan 15%, Rwanda and Burundi 8%).  12-WEEK
          importation probabilities, anchored on a state of "19 confirmed cases
          as of 4 June 2026" in Uganda: UGANDA 94.2%, SOUTH SUDAN 69.3%,
          RWANDA 8.6%, BURUNDI 2.0%.
          Realised over the 12 weeks that followed: Uganda's last case was
          2026-06-21 (in-repo) and SOUTH SUDAN, RWANDA AND BURUNDI RECORDED
          NONE (W1, W2).  South Sudan's 69.3% resolved NO.  This is the single
          strongest external reason to keep this model's scale low.
      (b) "Importation risk and preparedness priorities across Africa in the
          2026 Bundibugyo Ebola outbreak", medRxiv 2026.07.21.26358330v2,
          revision posted 2026-10-05 -- DRC's neighbours account for ~93% of
          estimated continental importation risk; high-risk set includes South
          Sudan, Rwanda, Zambia, Kenya, Ethiopia, Tanzania, Burundi, Angola and
          CAR; READINESS GAPS LARGEST IN SOUTH SUDAN, BURUNDI AND CAR.  Its
          relatively high placement of Zambia disagrees with this model and is
          recorded as a disagreement, not adopted.
          https://www.medrxiv.org/content/10.64898/2026.07.21.26358330v2

Earlier rounds' web sources S1-S44 enter this model ONLY through the parameter
values documented in reasoning/2026-09-29_spread-forecast-full.md (sections
4.4-4.5), reproduced below as named constants.

No operational biological, laboratory, clinical or diagnostic material was
sought, opened or used anywhere in this pipeline.
"""

import argparse
import csv
import datetime as dt
import json
import math
import os
from collections import OrderedDict

# =========================================================================
# 1.  RUNTIME CONTRACT
# =========================================================================
FORECAST_DATE = dt.date(2026, 10, 6)          # pipeline runtime contract
CUTOFF_DATE = dt.date(2026, 10, 6)            # information cutoff 01:00Z
SOURCE_COUNTRIES = "DRC"                      # DRC is the source, not a target
N_HORIZONS = 4                                # first four Sundays > forecast_date
OUT_CSV_NAME = "2026-10-06_full.csv"

CSV_HEADER = [
    "forecast_date", "anchor_date", "days_from_anchor", "source_countries",
    "neighbour_country", "event", "horizon", "horizon_date", "probability",
]
PROB_DP = 3            # probabilities reported to 3 decimal places
PROB_FLOOR = 0.001     # no published probability is 0.000 (nor 1.000): none of
                       # these events is impossible, and none is certain

NEIGHBOURS = [
    "Uganda", "South Sudan", "Central African Republic", "Rwanda",
    "Burundi", "Republic of the Congo", "Tanzania", "Angola", "Zambia",
]
AGGREGATE_LABEL = "ANY_NEIGHBOUR"
FORBIDDEN_AS_NEIGHBOUR = [
    # DRC is the SOURCE and must never appear as a target.  Kenya borders
    # Uganda, not DRC.  Sudan borders South Sudan and CAR, not DRC.  France,
    # Germany, the Netherlands, the UK and the US have isolated imported or
    # medevac cases and no DRC land border.
    "DRC", "Democratic Republic of the Congo", "Congo (DRC)", "Kenya", "Sudan",
    "France", "Germany", "Netherlands", "United Kingdom", "United States",
    "Malawi", "Mozambique",
]

# =========================================================================
# 2.  JUDGMENT CALLS AS NAMED PARAMETERS
# =========================================================================
# -- 2.1 nowcast / source-pressure ---------------------------------------
N_WEEKS_DOW = 5        # complete Sun-ending weeks used to estimate the
                       # day-of-week reporting profile
USE_FULL_DOW_PROFILE = True
# CHANGED THIS ROUND.  Previous rounds estimated only the SUNDAY share and
# treated the other six days as equal, (1 - sunday_share)/6.  That is adequate
# when the only missing day is a Sunday.  This round's anchor (2026-10-02) is a
# FRIDAY, so BOTH Saturday and Sunday are missing from the partial week -- and
# Saturday is empirically the HIGHEST reporting day of the week (mean share
# 0.1608 over the last five complete weeks) while the flat approximation would
# give it 0.1463.  A full seven-day profile is the strict generalisation and is
# what the missing-day set now requires.  Set False to reproduce the old
# behaviour (nowcast 445.8 instead of 454.8, ~2% lower).
N_WEEKS_FIT = 5        # points in the log-linear weekly trend fit
DAMP = 0.93            # damping on the fitted weekly log-growth: the
                       # cumulative exponent at horizon k is b * sum_{j=1..k}
                       # DAMP**j, so a fitted decline flattens instead of
                       # compounding.  Carried unchanged from 2026-07-28.
V3_HALFLIFE_RUNS = 3.0 # recency half-life (in runs) of the back-test weights
V3_SHRINK = 0.5        # half-strength application of the bias correction
                       # (guards against over-fitting a 10-point back-test)

# -- 2.2 detection-lag kernels (structural priors, unchanged) ------------
LAG_IMPORT_DAYS = (0, 7, 14, 21)
LAG_IMPORT_W = (0.20, 0.40, 0.25, 0.15)       # mean 9.45 d
LAG_LOCAL_DAYS = (14, 21, 28, 35)
LAG_LOCAL_W = (0.15, 0.30, 0.30, 0.25)        # mean 25.55 d

# -- 2.3 three-regime control mixture ------------------------------------
REGIME_WEIGHTS = (0.76, 0.22, 0.02)           # controls hold / erosion / collapse
REGIME_MULTS = (1.0, 4.0, 8.0)                # mean multiplier 1.80 (was 1.74)
REGIME_NOTE = (
    "erosion weight 0.20 -> 0.22.  TWO new control-quality signals, neither "
    "represented anywhere else in the model.  (i) W3: the Sud-Ubangi index "
    "case DEPARTED SOUTH KIVU AND TRANSITED RWANDA AND UGANDA before being "
    "confirmed in DRC -- a realised, documented crossing of an at-risk "
    "traveller through two neighbours in phase 2, with no case detected in "
    "either.  That is a direct observation about the permeability of the "
    "cross-border control regime, distinct from geography.  (ii) The in-repo "
    "national incidence REBOUNDED this week (nowcast 455 against 383 the week "
    "before), ending a three-week decline, AND the surveillance stock did not "
    "contract: national_suspected_cases_in_isolation sits at 759-869 over "
    "2026-09-26..10-02, so the rebound is not a surveillance artefact.  "
    "RESOLVED THIS ROUND, and recorded because the prior round flagged it: the "
    "'isolation-load collapse' to 453/446/474 on 2026-09-23/24/25 that the "
    "prior round saw in the file HAS BEEN REVISED AWAY -- those three dates now "
    "read 893/848/828.  It was a data artefact; the prior correctly refused to "
    "use it as evidence.  NOT double-counted here: North Kivu's rising share "
    "of incidence and its 17th affected health zone are priced in C_Rwanda, "
    "and Sud-Ubangi's stagnation in C_CAR / C_RoC."
)

# -- 2.4 calibration -----------------------------------------------------
PHASE_SPLIT_DATE = dt.date(2026, 6, 21)   # Uganda's last confirmed case (in-repo)
OUTBREAK_START_CASES = 8                  # DRC cumulative confirmed on 2026-05-14
UGANDA_INREPO_END = dt.date(2026, 7, 28)  # last date in the in-repo Uganda files
JEFFREYS_A = 0.5                          # Gamma(0.5, n) mean = 0.5/n on a zero
TAU_STALE_DAYS = 42.0                     # verification-decay time constant
W_CONSERV_CAP = 0.5                       # w_conserv = 0.5*exp(-stale/TAU)

# -- 2.5 structural priors carried from the prior round -------------------
K_DISP = 0.18          # negative-binomial dispersion for onward spread;
                       # q_i = 1 - (1 + R_i/k)^(-k)
G_BASE = 0.735         # probability that a chain missed at importation is
                       # recognised inside the forecast window
S_REF_C11 = 67.0       # SPAR C11 at which the porosity multiplier S = 1.00
S_SLOPE = 0.0303       # S_i = 1 + S_SLOPE * max(0, S_REF_C11 - C11_i)

# =========================================================================
# 3.  COUNTRY PARAMETER TABLE
# =========================================================================
C_PRIOR = {                     # 2026-09-29 published C vector
    "Uganda": 1.000,            # the reference corridor, C == 1.0 by definition
    "South Sudan": 0.278,
    "Central African Republic": 0.186,
    "Rwanda": 0.120,
    "Burundi": 0.052,
    "Republic of the Congo": 0.060,
    "Tanzania": 0.031,
    "Zambia": 0.017,
    "Angola": 0.013,
}

# Judgment calls behind this round's C revisions, as named constants.
RWANDA_KAYNA_LEVEL = 0.128       # the pre-09-29 level, before the prior round's
                                 # half-reversion to 0.120 on "no successor zone
                                 # south of Kayna"
RWANDA_TRANSIT_PREMIUM = 1.13    # uplift for the W3 realised transit of an
                                 # at-risk traveller from South Kivu THROUGH
                                 # RWANDA.  One realised crossing inside a
                                 # ~7,400-source-case phase-2 window: it
                                 # establishes that the corridor carries at-risk
                                 # travellers (the single piece of evidence this
                                 # series has always lacked for Rwanda, whose
                                 # Goma-Gisenyi volume rests on a 2019 static
                                 # web estimate), but it is ONE event, so the
                                 # uplift is modest and keeps Rwanda well below
                                 # South Sudan.  Sensitivity in the reasoning
                                 # document: 1.00 -> C 0.128, 1.30 -> C 0.166.
CAR_NEW_SEGMENT_0929 = 0.100     # the prior round's Sud-Ubangi segment for CAR
CAR_SEGMENT_REVERSION = 0.50     # HALF-reversion, per the prior round's own
                                 # stated trigger ("if Bulu produces no
                                 # successor in three weeks, C_CAR should
                                 # half-revert").  Status at this cutoff:
                                 # Sud-Ubangi still 1/16 health zones and 2
                                 # cumulative cases 22 days after the index case
                                 # (W5), and W3 places the affected locality at
                                 # GWAKA in Budjala territory, in the Sud-Ubangi
                                 # INTERIOR rather than on the Ubangi riverfront
                                 # at Zongo facing Bangui -- which is the
                                 # geography the prior's 0.25 corridor-volume
                                 # factor assumed.  Not a full reversion,
                                 # because the arm is alive (1 case -> 2).
ROC_SEGMENT_RATIO = 0.18         # the RoC-facing Ubangi reach is weighted at
                                 # 0.18x the CAR segment (carried unchanged), so
                                 # halving the CAR segment halves this too.
CAR_BASE_BAS_UELE = 0.086        # the retained Bas-Uele forest-border segment
ROC_BASE = 0.042                 # the retained Tshopo / Congo-river segment

C_REVISIONS = {
    "Rwanda": (
        "set",
        RWANDA_KAYNA_LEVEL * RWANDA_TRANSIT_PREMIUM,            # 0.14464 -> 0.145
        "reverses the prior round's half-reversion AND adds a transit premium. "
        "(a) W3/Bloomberg 2026-09-11: the Sud-Ubangi index case travelled from "
        "South Kivu THROUGH RWANDA and Uganda -- the first documented crossing "
        "of an at-risk traveller into Rwanda in this outbreak.  (b) W5: North "
        "Kivu is now 17/34 health zones (16/34 in W1 three days earlier) and "
        "North Kivu's share of RECENT incidence is 177/552 = 32% over "
        "2026-09-23..10-02, far above its cumulative share of 1,657/8,442 = "
        "19.6%.  The prior cut C_Rwanda because Kayna had no southward "
        "successor; the province as a whole is now the growing arm.",
    ),
    "Central African Republic": (
        "set",
        CAR_BASE_BAS_UELE + CAR_NEW_SEGMENT_0929 * CAR_SEGMENT_REVERSION,  # 0.136
        "half-reversion of the prior round's Sud-Ubangi uplift, on the prior's "
        "own trigger: no successor health zone in three weeks (Sud-Ubangi still "
        "1/16 zones, 2 cumulative cases, W5) and W3 places the affected "
        "locality (Gwaka, Budjala territory) in the Sud-Ubangi interior, not on "
        "the Zongo riverfront facing Bangui.",
    ),
    "Republic of the Congo": (
        "set",
        ROC_BASE + CAR_NEW_SEGMENT_0929 * CAR_SEGMENT_REVERSION * ROC_SEGMENT_RATIO,  # 0.051
        "mechanically follows the CAR half-reversion at the carried 0.18x ratio.",
    ),
    # South Sudan HELD at 0.278: Haut-Uele still 7/13 zones with Dungu on the
    # border and 352 cumulative cases (W5); the prior's stated trigger for a
    # further uplift (an 8th Haut-Uele zone, or any Bas-Uele Ango/Bondo zone)
    # has NOT fired -- Bas-Uele holds at 3/11.
    # Burundi / Tanzania / Zambia / Angola HELD: South Kivu still 1/34 with 3
    # cumulative cases; Tanganyika, Haut-Katanga, Kasai and Kwango still absent
    # from the affected-province list entirely.
    # Uganda is the reference corridor and is FIXED at 1.0 by construction, so
    # North Kivu's rising share cannot be expressed in C_Uganda.  See the
    # reasoning document's uncertainties section: this is a known structural
    # asymmetry of a relative-coupling parameterisation, not an omission.
}

BASE_PARAMS = {
    #                             A_i     d_i     R_i    sv_i
    "Uganda":                   (0.025, None,   0.33,  0.85),  # d derived below
    "South Sudan":              (0.010, 0.377,  0.64,  0.68),
    "Central African Republic": (0.006, 0.188,  1.78,  0.35),
    "Rwanda":                   (0.022, 0.579,  0.51,  0.63),
    "Burundi":                  (0.010, 0.285,  0.68,  0.57),
    "Republic of the Congo":    (0.025, 0.263,  1.38,  0.45),
    "Tanzania":                 (0.012, 0.485,  0.69,  0.58),
    "Angola":                   (0.018, 0.516,  0.99,  0.78),
    "Zambia":                   (0.012, 0.532,  0.57,  0.72),
}

DET_W_C11, DET_W_C6, DET_W_C5 = 0.25, 0.45, 0.30
E_READY_UGANDA = 1.10
ECSA_UPLIFT = 1.08
D_MAX = 0.85

# Back-test of this model family's +1-window source-pressure projection.
# Convention (verified against the 2026-09-22 entry, which reproduces its 656.0
# exactly): window = (that round's anchor, that round's +1 horizon]; "projected"
# = that round's own day-by-day source projection summed over the window, i.e.
# its nowcast-week completion days plus its week-1 projection.
BACKTESTS = [
    # run,          win_start,            win_end,              projected
    ("2026-07-28", dt.date(2026, 7, 25), dt.date(2026, 8, 2),  877.0),
    ("2026-08-04", dt.date(2026, 8, 2),  dt.date(2026, 8, 9),  688.0),
    ("2026-08-11", dt.date(2026, 8, 8),  dt.date(2026, 8, 16), 654.0),
    ("2026-08-18", dt.date(2026, 8, 15), dt.date(2026, 8, 23), 738.0),
    ("2026-08-25", dt.date(2026, 8, 20), dt.date(2026, 8, 30), 886.0),
    ("2026-09-01", dt.date(2026, 8, 30), dt.date(2026, 9, 6),  511.0),
    ("2026-09-08", dt.date(2026, 9, 5),  dt.date(2026, 9, 13), 581.0),
    ("2026-09-15", dt.date(2026, 9, 12), dt.date(2026, 9, 20), 632.0),
    ("2026-09-22", dt.date(2026, 9, 18), dt.date(2026, 9, 27), 656.0),
    # NEW THIS ROUND.  The 2026-09-29 round nowcast its partial week (ending
    # 09-27) at 380.28 with only Sunday missing, implying 09-27 = 380.28 *
    # 0.121685 = 46.28, and projected week 1 (09-28..10-04) at 372.5 after its
    # own V3.  Sum over 09-27..10-04 = 46.28 + 372.5 = 418.8.
    ("2026-09-29", dt.date(2026, 9, 26), dt.date(2026, 10, 4), 418.8),
]

# =========================================================================
# 4.  DATA LOADING
# =========================================================================


def load_drc_series(repo):
    """OrderedDict{date: cumulative_confirmed}, and the same for deaths."""
    path = os.path.join(repo, "data", "processed", "DRC_numerical_data_daily.csv")
    cum, deaths = OrderedDict(), OrderedDict()
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if not row.get("date"):
                continue
            d = dt.date.fromisoformat(row["date"])
            c = row.get("national_cumulative_confirmed_cases", "").strip()
            k = row.get("national_cumulative_confirmed_deaths", "").strip()
            if c:
                cum[d] = int(float(c))
            if k:
                deaths[d] = int(float(k))
    # monotonicity audit -- the hazard model assumes a cumulative series
    prev = None
    for d in sorted(cum):
        if prev is not None and cum[d] < prev:
            raise SystemExit("DRC cumulative confirmed is not monotone at %s" % d)
        prev = cum[d]
    return cum, deaths


def load_uganda(repo):
    """(last confirmed case date, cumulative confirmed, last dated row)."""
    path = os.path.join(repo, "data", "processed", "uganda",
                        "numerical_data_uganda_cases.csv")
    last_case, cum, end = None, 0, None
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            d = dt.date.fromisoformat(row["date"])
            end = d
            cum = int(float(row["cumulative_confirmed_cases"]))
            if int(float(row["new_confirmed_cases"])) > 0:
                last_case = d
    return last_case, cum, end


def load_spar(repo):
    path = os.path.join(repo, "forecasts", "spread", "2026-08-04_spar_capacities.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


# =========================================================================
# 5.  CALENDAR HELPERS
# =========================================================================


def next_sundays(after, n):
    """The first n Sundays strictly after `after`."""
    out, d = [], after + dt.timedelta(days=1)
    while len(out) < n:
        if d.weekday() == 6:       # Monday==0 ... Sunday==6
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def complete_sunday_weeks(cum, upto, n):
    """The n most recent fully observed Sunday-ending weekly increments <= upto."""
    sundays = sorted(d for d in cum if d.weekday() == 6 and d <= upto)
    weeks = []
    for s in sundays:
        prev = s - dt.timedelta(days=7)
        if prev in cum:
            weeks.append((s, cum[s] - cum[prev]))
    return weeks[-n:]


def cum_at(cum, target):
    """Cumulative confirmed at `target`, interpolating across series gaps."""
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


def dow_profile(weeks, inc):
    """Mean day-of-week share vector (index 0=Mon .. 6=Sun), summing to 1.

    Estimated over the last N_WEEKS_DOW complete Sunday-ending weeks.  With
    USE_FULL_DOW_PROFILE False, only the Sunday share is estimated and the
    other six days share the remainder equally (the pre-2026-10-06 behaviour).
    """
    sums = [0.0] * 7
    counts = [0] * 7
    for sun, tot in weeks:
        if tot <= 0:
            continue
        for k in range(7):
            d = sun - dt.timedelta(days=6 - k)   # k=0 Monday .. k=6 Sunday
            if d in inc:
                sums[k] += inc[d] / float(tot)
                counts[k] += 1
    prof = [sums[k] / counts[k] if counts[k] else 1.0 / 7.0 for k in range(7)]
    if not USE_FULL_DOW_PROFILE:
        sun = prof[6]
        prof = [(1.0 - sun) / 6.0] * 6 + [sun]
    s = sum(prof)
    return [p / s for p in prof]                 # renormalise to exactly 1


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


def damped_projection(b, base, k):
    """Projection for forecast week k (1-based), damped log-growth."""
    expo = b * sum(DAMP ** j for j in range(1, k + 1))
    return base * math.exp(expo)


def effective_source(day_value, days, lag_days, lag_w):
    """Lag-convolved source pressure over an inclusive set of EVENT days."""
    total = 0.0
    for lag, wt in zip(lag_days, lag_w):
        total += wt * sum(day_value(d - dt.timedelta(days=lag)) for d in days)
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

    Inside a regime the nine countries are independent, so the union intensity
    is the sum of the per-country intensities; the shared regime then induces
    the positive correlation between them.  This is the dependence assumption
    published, and it is <= the strict-independence value.
    """
    return regime_mix(lam_total)


# =========================================================================
# 8.  MAIN
# =========================================================================


def main():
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
    candidates = [d for d in set(list(cum) + list(deaths)) if d <= CUTOFF_DATE]
    anchor_date = max(candidates)                       # expect 2026-10-02
    anchor_cases = cum.get(anchor_date)
    anchor_deaths = deaths.get(anchor_date)
    if anchor_cases is None:
        anchor_cases = cum_at(cum, anchor_date)

    # ---- 8.2 horizons --------------------------------------------------
    horizons = next_sundays(FORECAST_DATE, N_HORIZONS)  # 10-11,10-18,10-25,11-01
    days_from_anchor = [(h - anchor_date).days for h in horizons]   # 9,16,23,30

    # ---- 8.3 nowcast of the partial week -------------------------------
    weeks = complete_sunday_weeks(cum, anchor_date, N_WEEKS_DOW)
    prof = dow_profile(weeks, inc)
    last_sunday = weeks[-1][0]                          # 2026-09-27
    observed_partial = cum[anchor_date] - cum[last_sunday]           # 326
    nowcast_week_end = last_sunday + dt.timedelta(days=7)            # 2026-10-04
    observed_days = [last_sunday + dt.timedelta(days=k)
                     for k in range(1, (anchor_date - last_sunday).days + 1)]
    observed_share = sum(prof[d.weekday()] for d in observed_days)
    nowcast = observed_partial / observed_share                      # 454.785

    # ---- 8.4 weekly trend fit, back-test bias correction, projection ---
    fit_series = [w[1] for w in weeks[-(N_WEEKS_FIT - 1):]] + [nowcast]
    b, base = loglin_fit(fit_series)

    def nowcast_day(d):
        """Estimated reports on an unobserved day of the nowcast week."""
        return nowcast * prof[d.weekday()]

    bt_rows = []
    for label, w0, w1, projv in BACKTESTS:
        if w1 in cum and w0 in cum:
            realised = float(cum[w1] - cum[w0])
            note = "observed"
        else:
            last_obs = max(d for d in cum if d <= w1)
            realised = float(cum[last_obs] - cum[w0])
            missing = [w0 + dt.timedelta(days=k)
                       for k in range(1, (w1 - w0).days + 1)
                       if w0 + dt.timedelta(days=k) > last_obs]
            realised += sum(nowcast_day(m) for m in missing)
            note = "%d/%d d observed, completed on the DOW profile" % (
                (w1 - w0).days - len(missing), (w1 - w0).days)
        bt_rows.append((label, projv, realised, note))
    k_bt = len(bt_rows)
    wts = [0.5 ** ((k_bt - 1 - i) / V3_HALFLIFE_RUNS) for i in range(k_bt)]
    bt_logmean = (sum(wts[i] * math.log(bt_rows[i][1] / bt_rows[i][2])
                      for i in range(k_bt)) / sum(wts))
    v3 = math.exp(-V3_SHRINK * bt_logmean)

    proj = [damped_projection(b, base, k) * v3 for k in range(1, N_HORIZONS + 1)]

    # ---- 8.5 a daily source-pressure function --------------------------
    week1_start = nowcast_week_end + dt.timedelta(days=1)    # 2026-10-05 (Mon)

    def day_value(d):
        if d in inc:                                   # observed
            return float(inc[d])
        if anchor_date < d <= nowcast_week_end:        # unobserved nowcast day
            return nowcast_day(d)                      # (Sat 10-03, Sun 10-04)
        if d < min(inc):                               # before the series starts
            return 0.0
        if d >= week1_start:                           # forward projection
            k = (d - week1_start).days // 7 + 1
            return proj[k - 1] / 7.0 if k <= N_HORIZONS else proj[-1] / 7.0
        return 0.0                                     # observed-series gaps

    # event windows: [cutoff, horizon], inclusive day lists (6/13/20/27 days)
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

    ug = spar["Uganda"]["caps"]
    det_score = (DET_W_C11 * ug["11"] + DET_W_C6 * ug["6"]
                 + DET_W_C5 * ug["5"]) / 100.0
    d_uganda = min(D_MAX, det_score * E_READY_UGANDA * ECSA_UPLIFT)   # 0.75141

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
    # Phase 1 : outbreak start -> 2026-06-21 (Uganda's last case): 15 DETECTED
    #           importations, all Uganda.
    # Phase 2 : 2026-06-21 -> anchor: ZERO detected appearances in ANY of the
    #           nine (in-repo for Uganda to 2026-07-28; verified for all nine to
    #           2026-10-05 by W2 and to 2026-09-25 by W1).  Phase 2 is the
    #           regime being forecast, so it is what kappa is calibrated on.
    c_split = cum_at(cum, PHASE_SPLIT_DATE)                      # 1048
    n_phase2 = anchor_cases - c_split                            # 7394
    n_phase1 = c_split - OUTBREAK_START_CASES                    # 1040
    r_ii = JEFFREYS_A / float(n_phase2)                          # 6.7622e-5
    c_ug_end = cum_at(cum, UGANDA_INREPO_END)                    # 3441.667
    n_route_i = c_ug_end - c_split                               # 2393.667
    r_i_ug = JEFFREYS_A / float(n_route_i)                       # 2.0888e-4
    pu = params["Uganda"]
    r_i_pooled = r_i_ug * sum_wd / (pu["w"] * pu["d_eff"])       # 3.7376e-4
    stale = (FORECAST_DATE - ug_end).days                        # 70
    w_conserv = W_CONSERV_CAP * math.exp(-stale / TAU_STALE_DAYS)  # 0.094438
    r_pooled = w_conserv * r_i_pooled + (1.0 - w_conserv) * r_ii   # 9.6533e-5
    kappa = r_pooled / sum_wd                                      # 6.7655e-5

    # ---- 8.8 probabilities ---------------------------------------------
    rho_imp = {c: kappa * params[c]["w"] * params[c]["d_eff"] for c in NEIGHBOURS}
    rho_loc = {c: kappa * params[c]["w"] * params[c]["q"] * params[c]["sv"]
               for c in NEIGHBOURS}

    p_imp, p_loc = {}, {}
    for c in NEIGHBOURS:
        p_imp[c] = [regime_mix(rho_imp[c] * eff_imp[k]) for k in range(N_HORIZONS)]
        p_loc[c] = [regime_mix(rho_loc[c] * eff_loc[k]) for k in range(N_HORIZONS)]
    p_imp[AGGREGATE_LABEL] = [regime_mix_any(sum(rho_imp.values()) * eff_imp[k])
                              for k in range(N_HORIZONS)]
    p_loc[AGGREGATE_LABEL] = [regime_mix_any(sum(rho_loc.values()) * eff_loc[k])
                              for k in range(N_HORIZONS)]

    def publish(x):
        return round(max(PROB_FLOOR, min(1.0 - PROB_FLOOR, x)), PROB_DP)

    pub_imp = {c: [publish(v) for v in p_imp[c]] for c in p_imp}
    pub_loc = {c: [publish(v) for v in p_loc[c]] for c in p_loc}
    for c in pub_imp:                       # enforce coherence on the GRID
        for k in range(1, N_HORIZONS):
            pub_imp[c][k] = max(pub_imp[c][k], pub_imp[c][k - 1])
            pub_loc[c][k] = max(pub_loc[c][k], pub_loc[c][k - 1])
        for k in range(N_HORIZONS):
            pub_loc[c][k] = min(pub_loc[c][k], pub_imp[c][k])

    # ---- 8.9 write the CSV ---------------------------------------------
    order = sorted(NEIGHBOURS, key=lambda c: -p_imp[c][-1]) + [AGGREGATE_LABEL]
    out_path = args.out or os.path.join(repo, "forecasts", "spread", OUT_CSV_NAME)
    rows = []
    for ctry in order:
        for event, table in (("imported_case", pub_imp),
                             ("local_transmission", pub_loc)):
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
            fails.append("forbidden neighbour_country %r" % bad)
    if sorted(order) != sorted(NEIGHBOURS + [AGGREGATE_LABEL]):
        fails.append("country set mismatch")

    # ---- 8.11 diagnostics ------------------------------------------------
    print("anchor          : %s  cases=%s deaths=%s" %
          (anchor_date, anchor_cases, anchor_deaths))
    print("horizons        : %s" % ", ".join(h.isoformat() for h in horizons))
    print("days_from_anchor: %s" % days_from_anchor)
    print("DOW profile     : %s" % ["%.6f" % p for p in prof])
    print("weeks (fit)     : %s" % ["%.3f" % v for v in fit_series])
    print("nowcast %s : %.3f (observed %d over %d d, share %.6f)" %
          (nowcast_week_end, nowcast, observed_partial,
           len(observed_days), observed_share))
    print("loglin b=%.7f  weekly factor=%.6f  base=%.4f" % (b, math.exp(b), base))
    for lab, pv, rv, note in bt_rows:
        print("  backtest %s proj=%8.2f real=%8.2f ratio=%.4f  (%s)" %
              (lab, pv, rv, pv / rv, note))
    print("V3 logmean=%.6f  V3=%.6f" % (bt_logmean, v3))
    print("projections     : %s" % ["%.2f" % v for v in proj])
    print("EffImp          : %s" % ["%.3f" % v for v in eff_imp])
    print("EffLoc          : %s" % ["%.3f" % v for v in eff_loc])
    print("sum_w=%.6f  sum_w_dEff=%.6f" % (sum_w, sum_wd))
    print("n_phase1=%.0f n_phase2=%.0f stale=%d w_conserv=%.6f" %
          (n_phase1, n_phase2, stale, w_conserv))
    print("r_ii=%.6e r_i_pooled=%.6e r_pooled=%.6e kappa=%.6e" %
          (r_ii, r_i_pooled, r_pooled, kappa))
    print("Uganda: last case %s, cum %d, feed ends %s" %
          (ug_last_case, ug_cum, ug_end))
    for c in order:
        print("  %-26s imp %s   loc %s" %
              (c, ["%.3f" % x for x in pub_imp[c]],
               ["%.3f" % x for x in pub_loc[c]]))
    print("wrote %s (%d data rows)" % (out_path, len(rows)))
    print("SELF-CHECK: %s" % ("PASS" if not fails else "FAIL -> " + "; ".join(fails)))
    if fails:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
