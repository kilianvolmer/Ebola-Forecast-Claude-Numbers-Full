# 2026 Bundibugyo virus disease outbreak — DR Congo — complete forecast set

**`forecast_date` 2026-11-03 · `anchor_date` 2026-10-31 · information cutoff 2026-11-03T00:00Z ·
one shared frame across all five CSVs · `country` = DRC only**

---

## 0. Headline

**Last round's central call — "the deaths step mean-reverts" — was right almost to the unit, and
this round the story moves from deaths to composition: North Kivu has drawn level with Ituri.**
Reported confirmed cases on anchor-aligned Saturday-ending weeks have run
**434 → 477 → 509 → 503** and deaths **222 → 225 → 280 → 262**; the reported death-to-case ratio
has fallen **0.5501 → 0.5209** against a 12-week mean of 0.5073. The seven growth estimators now
average **+2.2%/week for cases** and **+3.2%/week for deaths** — the first round in this series in
which *both* metrics read as mildly growing.

1. **The anchor.** 2026-10-31: **10,467 confirmed cases / 5,103 confirmed deaths** (in-repo;
   2,824 recovered, 980 suspects in isolation). It is a **Saturday**, so the trailing 7 / 14 / 28
   days are exactly 1 / 2 / 4 complete Sun–Sat weeks and need **no day-of-week correction at all**;
   the `+1` block 2026-11-01…11-08 is **8 days long and contains two Sundays**, with
   `days_from_anchor` = **8, 15, 22, 29**.
2. **Four independent public sources reproduce the repo exactly.** US CDC (as of 2026-10-31):
   **10,467 / 5,103**, identical on both metrics. INSP **SitRep n°170 of 31-10-2026**, read through
   ebola-tracker.org and the Wikipedia provincial table, gives eight provincial pairs that sum to
   **10,467 and 5,103 to the unit**. ECDC (published 2026-10-28, data to 2026-10-26) gives eight
   provincial pairs summing to **10,141 / 4,928** — the repo's 2026-10-26 row exactly.
3. **The prior round scored very well, and nothing structural is overturned.** Its `+1` block was
   2026-10-25…11-01; 7 of those 8 days are now observed (503 cases / 262 deaths over an exposure of
   exactly one week). Scaled to the full block: **cases 573.1 against a published median of 551
   (log error +0.039, z = +0.20)**; **deaths 302.8 against 305 (log error −0.007, z = −0.03)**.
   Both inside the 50% interval. The mean-reverting death-to-case ratio introduced last round is
   **retained**, with its reversion speed re-estimated from the data it has now produced.
4. **North Kivu has drawn level with Ituri — this is the finding of the round.** Differencing
   SitRep n°170 against the 2026-10-24 provincial table gives an exact 7-day decomposition:
   **Ituri +233 (46.3%) · Nord-Kivu +228 (45.3%) · Haut-Uélé +24 · Tshopo +15 · Nord-Ubangi +3**,
   summing to the repo's 503. Bloc weekly ratios **Ituri 0.912 · Nord-Kivu 1.170**. This is the
   **second consecutive window** with the same signs, and MSF says the same thing independently
   ("North Kivu now accounts for nearly half of all newly reported cases"). The attractors are
   therefore shrunk **less hard** than in any previous round.
5. **A bulk administrative revision of the death register, new and priced.** INSP SitRep n°170
   carries a **cumulative death revision of −269** alongside its 53 daily confirmations and 45
   daily deaths; the repo's 2026-10-30 deaths cell is **blank** because the sitrep-grid value for
   that day (**5,372**) would violate monotonicity against 10-31's 5,103. A revision larger than a
   week's deaths is a genuine tail risk, so this round adds an explicit **two-sided additive
   bulk-revision mixture** to the deaths block (§4.1 step 11). Africa CDC's 5,376 and a TASS report
   of "10,414 cases with 5,372 fatalities" are both the **un-revised** figure (§3.1 disagreement 1).
6. **Interventions assessed, not assumed.** *Pharmaceutical:* the Tumaini Phase 2/3 adaptive
   ring-vaccination platform trial is now ~10 days old. Median effect on the reported curve inside
   this window: **zero** (§4.5). *Non-pharmaceutical:* the big change is at the **border**, not in
   DRC — Uganda has restricted DRC crossings to screened essential travellers, bars transit by
   anyone with recent DRC travel, screens diplomats and UN personnel (2026-10-26) and quarantines
   returning citizens for 21 days (2026-10-25); South Sudan and Rwanda have reinforced screening at
   points of entry. These enter §8 as a **posture multiplier**, not §4.
7. **Turning-point branch rule refined.** The previous rounds chose the regime branch on
   `sign(ln ĝ)` — a knife edge at ĝ = 1 that the 2026-10-27 round itself flagged. It is replaced by
   a **non-degeneracy criterion** (branch A iff `ln ĝ ≤ (ln 1.075 − 0.040)/4 = 0.00808`), which
   moves the switch to ĝ = 1.0081. Both metrics are now comfortably above it, so **both use
   branch B** (§5.2), and the choice is robust to how the weekly series is aligned.

**Published medians.** New confirmed **cases 580 / 509 / 516 / 524** (weekly-equivalent
**503.6 / 509.0 / 516.0 / 524.0**, i.e. **+5.0% over four weeks** against the current 499.1) and
**deaths 299 / 259 / 262 / 265** (weekly-equivalent **258.7 / 259.0 / 262.0 / 265.0**, **+0.7%**
against the current 263.3); cumulative **11,047 / 11,566 / 12,093 / 12,632** cases and
**5,402 / 5,666 / 5,936 / 6,210** deaths. For both metrics `peak_decline` is modal
(cases 0.33–0.39, deaths 0.40–0.44) — not because the central path declines, but because under
branch B that regime is a **fixed −7.0% bar** while `reacceleration` has to beat a bar compounding
at +11.2%/week (§5.4).

---

## 1. Sources

### 1.1 Outbreak data — in-repo (every current-outbreak national count traces to these files)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / confirmed deaths / recovered / suspects-in-isolation, 2026-05-14 … **2026-10-31** (163 rows ≤ cutoff). **Every national count in this document and in the five CSVs comes from this file.** Blanks: **2026-10-07** and **2026-10-08** (both metrics) and **2026-10-30** (deaths only). |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: the 2026-10-31 row is an **INSP sitrep-grid fallback** (`insp_fallback.date = 2026-10-31`, cases 10,467 / deaths 5,103 / recovered 2,824 / isolation 980) from **INSP SitRep n°170 of 31-10-2026** (`https://insp.cd/sitrep-n170-mve-bdbv-31-10-2026/`); the maintained per-indicator GitHub CSVs had only reached **2026-10-29** (10,351 / 5,026). The same file records the rejected **2026-10-30** grid pair (10,414 / **5,372**) that produced the blank deaths cell. |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases, 2026-05-15 … 2026-07-28 — **9 report days with ≥1 new case, the last on 2026-06-21**, cumulative 20; used only for the spillover exportation base rate |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda dashboard snapshot: 20 cases (**15 imported, 5 local**), 2 deaths, 5,465 travellers screened, as of 2026-07-28 (static since; `dashboard_updated_relative` = "Updated 98 days ago") |
| `data/processed/README_bdbv2026_mobility_data.md` | DRC→Uganda point-of-entry passenger volumes (7 PoEs, **4,357 mean daily passengers**); the **absence** of equivalent data for any other border |
| `data/processed/outdated_INSP_reports.csv` | superseded-sitrep audit; nothing newer than 2026-10-05, so no supersession affects the anchor week |
| `forecasts/all/*/2026-10-27_full.csv`, `reasoning/2026-10-27_all-forecast-full.md` | my own prior round — used for scoring (§2.4) and for parameter deltas, **not copied** |

**No current-outbreak national count here or in the five CSVs comes from the web or from memory.**
Web sources supply method parameters, qualitative response context, historical analogues and the
*provincial composition* of incidence (structure laid on the repo's own national totals, never an
alternative national count). Disagreements are recorded in §3.1.

### 1.2 Method, parameter and context sources from the web (accessed 2026-11-03; all published at or before the cutoff)

1. **Provincial composition at 2026-10-31 — the structural core of this round.**
   ebola-tracker.org, *DRC Ebola 2026 — live outbreak tracking*, "Situation as of 31 Oct 2026",
   citing **INSP SitRep n°170**, https://ebola-tracker.org/en/ :
   **Ituri 7,412 (3,483 deaths) · Nord-Kivu 2,479 (1,382) · Haut-Uélé 460 (204) · Tshopo 92 (27) ·
   Bas-Uélé 13 (4) · Nord-Ubangi 6 (1) · Sud-Kivu 3 (1) · Sud-Ubangi 2 (1)** — the eight pairs sum
   to **10,467 and 5,103 exactly**, i.e. the repo's anchor row. Also: weekly new-case totals
   28 Sep–4 Oct **487**, 5–11 Oct **462**, 12–18 Oct **487**, 19–25 Oct **508** (the repo's Mon–Sun
   weeks 487 / 463 / 486 / 508 to within one case); **contacts seen in the last 24 h 31,621, not
   seen 4,896, follow-up 87%**; **89 of 161 bulletins report attacks on response teams**.
   → the bloc shares and bloc growths (§3.5, §4.1), the corridor weights (§8.2), the contact
   signal in §6.
2. **The same provincial table, independently transcribed.** Wikipedia, *2026 Ebola epidemic*,
   provincial table "as of 30 October 2026" and country table "as of 31 October 2026",
   https://en.wikipedia.org/wiki/2026_Ebola_epidemic : identical eight provincial pairs; DRC
   **10,467 / 5,103 / 2,824 recovered**; all-country total **10,498 / 5,107**; DRC passed 10,000
   confirmed cases on **2026-10-25** and 5,000 deaths on **2026-10-29**; **67 health zones in eight
   provinces as of 2026-10-18** (Ituri 28 of 36, North Kivu 17 of 34, Haut-Uélé 7 of 13,
   Tshopo 7 of 23, Bas-Uélé 4 of 11, Nord-Ubangi 2 of 11, Sud-Ubangi 1 of 16, Sud-Kivu 1 of 3);
   Uganda 20 / 2, Kenya 9 / 2, Nigeria 1 / 0, France 1 / 0.
3. **The anchor-day national cross-check.** US CDC, *Ebola Outbreak: Current Situation*,
   **as of 2026-10-31**, https://www.cdc.gov/ebola/situation-summary/index.html :
   DRC **10,467 / 5,103**; Kenya 9 / 2; Nigeria 1 / 0; Uganda 20 / 2 (plus 1 probable, last
   confirmed case released from care 2026-07-16); France 1 / 0; total 10,498 / 5,107.
   *"Frequent population movement and cross-border travel increase the risk of spread to Uganda,
   South Sudan, Rwanda"*; response challenged by conflict and limited health infrastructure.
   → the anchor cross-check; the neighbour ordering in §8.2.
4. **The EU/EEA assessment, with a third provincial snapshot.** ECDC, *Ebola disease outbreak
   caused by Bundibugyo virus*, public-health event page published **2026-10-28**, DRC data as of
   2026-10-27 from data up to 2026-10-26,
   https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-10-28 :
   DRC **10,141 / 4,928** — the repo's 2026-10-26 row exactly — across **66 of 178 health zones**;
   provincial Ituri 7,247 / 3,388 · Nord-Kivu 2,345 / 1,314 · Haut-Uélé 442 / 192 · Tshopo 86 / 27 ·
   Bas-Uélé 13 / 4 · Nord-Ubangi 3 / 1 · Sud-Kivu 3 / 1 · Sud-Ubangi 2 / 1 (sums to 10,141 / 4,928);
   **contact tracing 84.5% of identified contacts under follow-up**; Kenya 9 / 2 as of 2026-10-26,
   all linked to the first case; Nigeria 1 case with **54 contacts**, medically evacuated to
   Switzerland on 2026-10-26; Uganda's outbreak declared over, and Uganda reported on 2026-10-25
   that **60 contacts linked to the Kenyan case completed follow-up**; WHO considers land-border
   neighbours at **high** risk; **ECDC states the DRC outbreak is "likely" larger than reported**,
   citing gaps in epidemiological information and limited contact follow-up.
   → the contact-coverage signal and the explicit under-ascertainment statement in §6; the
   intermediate provincial cross-check in §3.5.
5. **The most recent WHO situation assessment.** WHO, *Disease Outbreak News — Ebola disease caused
   by Bundibugyo virus, Democratic Republic of the Congo, Kenya and Nigeria* (**DON622**),
   published **2026-10-23**, data as of **2026-10-20**,
   https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON622 :
   9,704 / 4,687 / 2,595 recoveries, crude CFR 48.3%; **307 of 482 deaths (63.7%) in communities,
   175 (36.3%) in treatment centres**; 66 health zones in eight provinces, 50 reporting new cases
   in the past 21 days; contact follow-up 79.7% of 30,130 contacts against a 95% target, Nord-Kivu
   lowest at 73.3%; "sustained, high-level transmission"; critical funding gaps; Tumaini Phase 2/3
   trial launched with first participants in Bunia. **No newer DON existed at the cutoff.**
   → the community/ETU death split in §7 (unchanged, since nothing newer exists) and the
   contact-coverage baseline in §6.
6. **Weak contact-based detection, quantified.** Al Jazeera, *Health authorities probe two suspected
   Ebola cases in northeast Nigeria*, **2026-10-31**,
   https://aljazeera.com/news/2026/10/31/health-authorities-probe-two-suspected-ebola-cases-in-northeast-nigeria :
   **roughly 12% of confirmed DRC cases were among previously known contacts**, and many deaths
   occur in communities; authorities cite weaknesses in early detection and contact tracing as
   major obstacles; eight of 26 provinces affected, more than 10,300 confirmed cases and over
   5,000 deaths; **Nigeria has two SUSPECTED cases in its northeast, isolated, contacts being
   traced — the NCDC states they are not confirmed**; Africa CDC called for better protection of
   front-line workers after two young Congolese doctors died.
   → the main new ascertainment signal in §6; the suspected Nigerian cases are **not** counted as
   an event anywhere (§8.1).
7. **North Kivu's share of incidence and treatment capacity.** MSF, *DRC Ebola outbreaks* (page
   last updated 2026-09-30) and the 2026-10-02/05 North Kivu updates,
   https://www.msf.org/drc-ebola-outbreaks ,
   https://www.msf.org/ebola-disease-outbreak-spreads-megafire-north-kivu :
   **"North Kivu now accounts for nearly half of all newly reported cases"**; spreading "like a
   megafire" with new hotspots multiplying; MSF treatment centres in Ituri (Mongbwalu, Bunia,
   Niania, Bambu, Fataki), North Kivu (**Butembo, Beni**) and Tshopo (Kisangani), **with a facility
   in Goma on standby**; people reaching care "too late, or not at all"; armed checkpoints,
   shifting frontlines and mining-related mobility complicate contact tracing and transport; the
   response is concentrated in urban areas, leaving rural communities under-supported; the current
   response "falls short of what is needed". Also reported: **Mandima, Beni and Bunia had the
   highest numbers of cases and deaths in the preceding 21 days.**
   → independent corroboration of the 45.3% North Kivu share computed from the repo + source 1;
   the main evidence behind `g_NKivu > 1`; the Goma standby facility in the Rwanda weight (§8.2).
8. **Border posture in the neighbours — the biggest change of the round for §8.**
   Uganda Media Centre, *Health Minister Updates Public on Progress in National Ebola Preparedness
   and Response Efforts*,
   https://mediacentre.go.ug/press-room/health-minister-updates-public-on-progress-in-national-ebola-preparedness-and-response-efforts ;
   ugandaonline.net, *Uganda Enforces Strict Ebola Border Screening Amid DRC Outbreak*, 2026-10-23,
   https://www.ugandaonline.net/news/2026-10-23--uganda-enforces-strict-ebola-border-screening-amid-drc-outbreak--3fe3b5c01e48/ ;
   ghanamma.com, *Uganda Subjects Diplomats, UN Personnel Entering Country to Mandatory Screening
   Amid Ebola Concerns*, 2026-10-26,
   https://www.ghanamma.com/2026/10/26/uganda-subjects-diplomats-un-personnel-entering-country-to-mandatory-screening-amid-ebola-concerns/ :
   **movement across the DRC border limited to essential travellers (humanitarian workers, truck
   drivers), who must be screened; travellers with a recent history of visiting the DRC are barred
   from transiting Uganda; mandatory screening extended to diplomats and UN personnel**; the health
   minister stated on **2026-10-25** that Uganda remains Ebola-free; Uganda has signed an MoU with
   **South Sudan** and is working with **Rwanda** on preparedness. **South Sudan** maintains
   targeted temperature screening and health declaration forms at Juba International Airport and
   key entry points; **Rwanda's** Ministry of Health has reinforced screening and vigilance at land
   points of entry along the DRC border. (Carried from last round: Uganda's **21-day quarantine for
   returning citizens**, announced 2026-10-25.)
   → the `POSTURE` multipliers and the `q_i` cuts in §8.1/§8.3.
9. **The vaccine trial.** CEPI, *First participant vaccinated in pivotal Phase 2/3 Bundibugyo
   vaccine trial in DRC*, 2026-10-23, https://cepi.net/first-participant-vaccinated-pivotal-phase-23-bundibugyo-vaccine-trial-drc ,
   with MSF's page giving 2026-10-26 for the first participant. Tumaini is an **adaptive platform
   trial assessing candidates through ring vaccination of high-risk contacts**; there is no
   licensed vaccine for Bundibugyo virus; neither source claims the trial will change the
   outbreak's course. → the pharmaceutical-intervention assessment in §4.5. *(Used only at this
   level: no trial procedure, product or clinical detail enters this forecast.)*
10. **The 2026-10-31 sitrep's revision line.** A third-party data pipeline reading SitRep n°170
    (ArcedeDev/bdbv-2026-lovs PR #146, https://github.com/ArcedeDev/bdbv-2026-lovs/pull/146 )
    records "DRC 10,467 confirmed cases, 5,103 deaths, 2,824 recoveries" and instructs its parser
    to "keep its **53 daily confirmations and 45 daily deaths** separate from the **cumulative death
    revision (−269)**", and to "retain 493 unallocated Ituri deaths without spatial imputation".
    The 53 daily confirmations match the repo's 2026-10-31 case increment exactly. This is a
    secondary pipeline source and is used **only** to explain the blank 2026-10-30 deaths cell and
    to justify the bulk-revision mixture; **no count is taken from it**.
11. **WHO's standing risk framing.** WHO, *Rapid Risk Assessment — Ebola disease caused by
    Bundibugyo virus, DRC, v4*, published 2026-08-20 (data to 2026-08-13),
    https://www.who.int/publications/m/item/who-rapid-risk-assessment-ebola-disease-caused-by-bundibugyo-virus--democratic-republic-of-the-congo-v4 :
    risk **very high** in DRC, **high** for land-border neighbours, **low** regionally and globally;
    many transmission chains remain unidentified; insecurity, limited healthcare capacity and
    funding gaps hinder the response; no licensed vaccine. → the neighbour-set risk ordering in §8;
    the "unidentified chains" statement in §6.
12. **Method and parameter sources carried from previous rounds, unchanged.** Onset-to-death ~9.3 d
    and generation interval ~15.4 d (sd 9.3) for Ebola virus disease; the Dalziel et al. (2018)
    reporting-rate band for West Africa 2014–16 (0.27–0.68 early, ≥0.83 by month ~10); a generic
    surveillance delay benchmark of 50% of reports by ~6 days and 90% by ~13 days; the published
    whole-outbreak importation model whose relative hazards order Uganda ≫ South Sudan ≫ Rwanda ≫
    Burundi; and the documented tendency of forecast calibration to degrade roughly linearly in the
    horizon. These are parameter inputs only; they are listed in full in
    `reasoning/2026-10-20_all-forecast-full.md` §1.2 and are not re-derived here.
13. **Historical analogue for a mid-outbreak downward revision.** Reporting of the DRC's
    2026-06-02 revision, when WHO cut the **suspected**-case count from 906 to 116 after testing
    ruled cases out (e.g. https://nairametrics.com/2026/06/02/who-revises-congo-ebola-outbreak-figures-confirmed-cases-drop-to-321/ ).
    That revision was of suspected cases, not confirmed deaths, but it establishes that bulk
    reclassification is a recurring feature of this series. → `P_DEATH_REVISION` in §4.1.

### 1.3 Scripts (all reproducible; stdlib only, no numpy; run with `python3 -I`)

| script | what it does |
|---|---|
| `reasoning/code/all_forecast_evidence_2026-11-03.py` | data-quality screen, weekly series (Mon–Sun and anchor-aligned Sat-ending), day-of-week profile, level estimators, confirmation yield, resolution accounting, provincial decomposition, frame derivation, scoring of the prior `+1` |
| `reasoning/code/all_forecast_backtest_2026-11-03.py` | EWMA day-of-week profile, level-estimator blend backtest over 12 Saturday origins, ĝ on non-overlapping Sat-ending weeks, AR(1) on ln(D/C) |
| **`reasoning/code/all_forecast_full_2026-11-03.py`** | **the forecast: all five CSVs, seed 20261103, three calibration passes, 120,000 published paths** |
| `reasoning/code/all_forecast_validate_2026-11-03.py` | the self-check: re-reads the five published CSVs and re-derives the 32 turning-point boundary probabilities from the published Numbers quantiles |
| `reasoning/code/all_forecast_trace_2026-11-03.py` | the cross-deliverable coherence arithmetic quoted in §9, the spillover sensitivities, and the scoring of the 2026-10-27 round |

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

* `forecast_date` = **2026-11-03** (pipeline runtime contract; a Tuesday).
* Information cutoff = **2026-11-03T00:00Z**.
* `anchor_date` = the latest date ≤ cutoff on which the DRC series reports cumulative confirmed
  cases or deaths = **2026-10-31** (a **Saturday**; both metrics present). Verified from the file:
  163 rows ≤ cutoff, last row 2026-10-31.
* Horizons = the first four Sundays strictly after `forecast_date`:
  **+1 2026-11-08, +2 2026-11-15, +3 2026-11-22, +4 2026-11-29**, with
  `days_from_anchor` = **8, 15, 22, 29**.
* `current_week_ending` = the latest Sunday ≤ `forecast_date` = **2026-11-01**; the late-reporting
  cohort week is **2026-10-26 … 2026-11-01**, and `horizon_week_ending` = 2026-11-01 + 7k = exactly
  the four `horizon_date` values.
* **The `+1` block is 8 days (2026-11-01 … 11-08) and contains two Sundays.**

**Day-of-week profile — changed this round.** Previous rounds used a flat 70-day profile. The
Sunday multiplier has risen sharply: the last four Sundays carried 59 / 88 / 97 / 96 cases against
weekly levels of 487 / 463 / 486 / 508, i.e. shares of 12.1% / 19.0% / 20.0% / 18.9% against the
14.3% a flat week would give. A 28-day window alone is too noisy (it puts Sunday at 1.238 and
Saturday at 0.892). This round uses an **exponentially weighted profile, half-life 28 days over a
112-day window**:

| | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| cases | 1.0171 | 0.9028 | 1.0923 | 0.9616 | 0.9589 | 1.0049 | **1.0625** |
| deaths | 1.0232 | 0.9342 | 1.0554 | 0.9122 | 1.0126 | 0.9723 | **1.0899** |

| block | days | DOW exposure, cases | DOW exposure, deaths |
|---|---|---|---|
| +1 2026-11-01…11-08 | 8 | **8.0625** (1.1518 weeks) | **8.0899** (1.1557 weeks) |
| +2 2026-11-09…11-15 | 7 | 7.0000 | 7.0000 |
| +3 2026-11-16…11-22 | 7 | 7.0000 | 7.0000 |
| +4 2026-11-23…11-29 | 7 | 7.0000 | 7.0000 |

**Every `new` figure in the Numbers CSV is a block total, not a weekly rate**; the weekly-equivalent
conversion `W_k = new_k × 7 / dowsum_k` is used throughout §4–§5 and is the identity at `+2…+4`.
**Because the anchor is a Saturday, every level estimator used in §2.3 except the cross-checks is a
whole number of Sun–Sat weeks and carries no day-of-week correction at all** — the profile matters
only for the `+1` block exposure and for the two cross-check estimators.

### 2.2 Country and neighbour set

Forecast country: **DRC** only. Neighbour set for 3.3 — DRC's nine land-border neighbours:
**Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan, Tanzania,
Uganda, Zambia**. **Kenya** (9 confirmed, 2 deaths), **Nigeria** (1 confirmed, plus two *suspected*
cases on 2026-10-31), **France**, **Switzerland** and the other medevac destinations share no land
border with DRC and are **not** in the neighbour set; Kenya and Nigeria enter only as evidence on
the export hazard and on `q_i` (§8.1, §8.3).

### 2.3 Anchors

| country | metric | anchor | source row |
|---|---|---|---|
| DRC | cases | **10,467** | `DRC_numerical_data_daily.csv`, 2026-10-31 |
| DRC | deaths | **5,103** | same row |

(Same row: recovered 2,824; suspects in isolation 980.) The metadata records this row as an INSP
sitrep-grid fallback from **SitRep n°170 of 2026-10-31**. It is internally coherent, continues a
strictly monotone series (**zero violations across all observed rows for both metrics**), and the
**US CDC reproduces both numbers exactly for the same date** while INSP's own provincial table sums
to both exactly. No label repair is applied.

Intervals throughout: the median plus the central 10% … 90% intervals, `loX`/`hiX` = the
(50 − X/2)th / (50 + X/2)th percentiles, ascending everywhere.

### 2.4 Scoring the 2026-10-27 round — and what changed as a result

The prior round's `+1` horizon was **2026-11-01** over the 8-day block 2026-10-25 … 11-01, from
anchor 2026-10-24 (9,964 / 4,841). **Seven of those eight days are now observed** (10-25 … 10-31) —
and, because 10-25 is a Sunday and 10-31 a Saturday, those seven days carry an exposure of **exactly
one week** for both metrics, so the scaling to the full block is just × (block exposure ÷ 7):

| prior `+1` | published median | observed 7 days | scaled realised block | log error | published log-sd | z | 90% band |
|---|---|---|---|---|---|---|---|
| cases | 551 | **503** | **573.1** | **+0.0392** | 0.200 | **+0.20** | [398, 769] ✓ |
| deaths | 305 | **262** | **302.8** | **−0.0072** | 0.252 | **−0.03** | [201, 460] ✓ |

**The deaths restructuring of 2026-10-27 worked.** That round replaced an independently estimated
deaths level with `cases × a mean-reverting reported death-to-case ratio` and forecast
ρ₁ = 0.5457 against a measured 0.5915. The realised D/C over 10-25…10-31 was **0.5209** — the
reversion was slightly *faster* than forecast, and the deaths median landed within 0.7% of the
outcome. **The structure is retained unchanged**; only φ is re-estimated (§3.3).

**The cases level estimator is changed, and this is the one substantive methodological move.**
The realised `+1` cases log errors over the last four rounds are **+0.085, +0.142, +0.013, +0.044** —
**all four positive**, mean +0.071. A one-sided bias of that persistence has a mechanism, and the
mechanism is identifiable: those rounds put 0.35 weight on a *partial* Mon–Sat "cohort" estimator
scaled to a full week by the day-of-week profile, and that profile's Sunday multiplier (0.975 on the
flat 70-day window) is far below the ~1.3 the last four Sundays have actually run at. The cohort
estimator therefore systematically imputed a too-small missing Sunday. At this anchor the gap is
visible directly: `cohort` reads **479.8** while the DOW-correction-free trailing week reads
**503.0**. Because the anchor is a Saturday, **m7 / m14 / m28 are exactly 1 / 2 / 4 complete Sun–Sat
weeks and need no correction at all**, so the blend is rebuilt on those (§3.7). Backtested over 12
Saturday origins the two blends are statistically indistinguishable (cases RMS 0.1287 old vs 0.1265
new; bias −0.0145 vs −0.0207), so the change rests on the **structural** argument, not on the
backtest, and that is stated plainly.

**Four further changes, and nothing else changed for its own sake:**

1. **ĝ is computed on non-overlapping, anchor-aligned Saturday-ending weeks** (§3.7). The previous
   construction mixed Mon–Sun weeks with a DOW-scaled partial week, which double-counted the
   anchor-week Sunday inside the 7-on-7 ratio. On the clean alignment ĝ_cases = **1.0225** and
   ĝ_deaths = **1.0316**; on the Mon–Sun-plus-m7 alignment they are 1.0172 and 1.0276. Both
   alignments put both metrics on the same side of the branch cut, so the branch choice is robust
   (§5.2) — which it would not have been under the old partial-week reading (ĝ_cases 1.002).
2. **The turning-point branch rule is changed from `sign(ln ĝ)` to a non-degeneracy criterion**
   (§5.2), moving the switch from ĝ = 1 to ĝ = 1.0081.
3. **A bulk administrative death-revision mixture is added** (§4.1 step 11), on the −269 revision in
   SitRep n°170.
4. **Interval targets are narrowed again, gradually.** The four realised `+1` cases z-scores are
   +0.40, +0.67, +0.07, +0.20, RMS(z) = **0.41** where a calibrated model gives 1.0. With n = 4 the
   sampling sd of RMS(z) is ≈ 0.35, so this is ~1.7 sd of evidence that the bands are too wide —
   real but thin. Cases go 0.200 → **0.180** at `+1` and 0.470 → **0.420** at `+4`; deaths
   0.250 → **0.230** and 0.520 → **0.485** (the deaths cut is smaller than the resolution of the
   two-state D/C question alone would allow, because the bulk-revision risk is new).

Retained because it scored well: **α = 0** (do not extrapolate the measured growth rate — the whole
forward tilt comes from bloc composition), treating the **level itself** as uncertain, generous
bands beyond `+2`, the two-sided reporting-shock mixture, and hard shrinkage of the measured bloc
growths.

**Check on a common date.** The prior round's `+2` horizon was 2026-11-08 with median cumulative
**11,010 cases / 5,406 deaths**; this round's `+1` is the same date at **11,047 / 5,402** —
cases **+0.34%**, deaths **−0.07%**. Both paths are essentially unrevised at the common date, which
is what a well-behaved sequence of rounds should look like after a round that scored well.

**Scoring the other three deliverables.**
*Turning points.* The realised `+1` weekly-equivalents were **cases 503.0** against the prior
round's L₀ = 482.5 (c = +0.0416) and **deaths 262.0** against L₀ = 285.4 (c = −0.0855). Under that
round's published rules the realised regimes were **cases `plateau`** (assigned **0.07** — the
lowest of the four, though the outcome sat only 0.003 in log above the `continued_trend` boundary,
which had been assigned 0.26) and **deaths `peak_decline`** (assigned **0.52** — modal, and the
correct call). The cases miss is a knife-edge miss, not a direction miss; it is also an artefact of
the same under-read level that §2.4 has now fixed, since with L₀ = 499 the same outcome would have
been `continued_trend`.
*Spillover.* The prior round gave ANY_NEIGHBOUR `imported_case` by 2026-11-01 = **0.164** and Uganda
**0.102**. **No DRC land-border neighbour recorded a new confirmed BDBV case in the window** (CDC at
2026-10-31 still lists Uganda at 20/2 with its last confirmed case in July; no case in Rwanda, South
Sudan, Burundi, CAR, Republic of the Congo, Tanzania, Zambia or Angola). A non-event at p = 0.16 is
uninformative about the parameters, so **nothing is revised on it**; λ_U nevertheless falls
mechanically because 503 more DRC cases accrued with zero events (§8.1).
*Underreporting and late reporting.* **Not directly scoreable.** No onset-dated line list, serosurvey
or capture–recapture study exists in the repo or publicly at the cutoff. The only indirect read is
that the eventual Mon–Sun total for the week ending 2026-10-25 came in at **508** against the prior
round's 6-day DOW-scaled estimate of 478.7 — a 6.1% upward backfill over one further day of
reporting, which is on the fast side of, but inside, the prior round's case-delay mixture.

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen

* **Monotonicity: clean.** Zero violations in either cumulative series across all observed rows.
* **Gaps.** No calendar day is missing from the last 60 rows. **2026-10-07** and **2026-10-08** carry
  blank cases/deaths; **2026-10-30** carries a blank deaths cell (cases 10,414 are present). Every
  estimator treats an observed cumulative pair as a **block** total and allocates it evenly across
  the gap days, so the 2026-10-30/31 deaths pair enters as 38.5 + 38.5 = 77. **The weekly totals are
  unaffected by this choice**, which is why the level read is built on whole weeks.
* **Spikes: none.** No single-day increment in the last 60 days exceeds 3× its trailing-14 median,
  for either metric.
* **Disagreement 1 — the death revision, and the figures that missed it.** The metadata's rejected
  2026-10-30 grid pair is **10,414 / 5,372**: a one-day jump of +346 deaths on a running ~38/day,
  reversed on 10-31 by a **cumulative revision of −269** (source 10). The pipeline blanked the cell
  rather than publish a non-monotone series, which is the right handling: 5,026 (10-29) → 5,103
  (10-31) is **+77 over two days**, exactly in line with trend, and the 7-day total of **262** is
  unaffected (the five clean days 10-25…10-29 contribute 185 = 37/day). **Africa CDC's count of
  5,376 deaths and a TASS report of "10,414 cases with 5,372 fatalities" are both the un-revised
  figure.** The repo is used. The event is not repaired away — it is **priced**, as a two-sided
  additive tail risk on the deaths blocks (§4.1 step 11) and as a raised retrospective weight in the
  death-delay mixture (§7.1).
* **Disagreement 2, recorded and not used.** ebola-tracker.org reports **89 of 161 bulletins** with
  attacks on response teams, against **54 of 154** a week earlier — +35 bulletins reporting attacks
  out of +7 new bulletins, which is arithmetically impossible as a cumulative count of the same
  quantity. Either the counting basis changed or earlier bulletins were re-coded. It is used only
  as a **qualitative** worsening signal (§4.3, §6), never as a number.
* **Disagreement 3, recorded.** ebola-tracker gives contact follow-up at **87%** (31,621 seen /
  4,896 not seen) while ECDC (2026-10-28) gives **84.5%** under follow-up and WHO DON622
  (2026-10-20) gave **79.7%**. The denominators differ (contacts identified vs contacts under
  follow-up vs contacts seen in 24 h). All three point the same way — coverage improving — and only
  that direction is used (§6).
* **Disagreement 4, recorded.** Health-zone denominators still differ: ECDC 66 of 178, Wikipedia 67
  of 178 as of 2026-10-18. Only the numerator is used, and only qualitatively.
* **Disagreement 5, recorded and not used.** MSF's page gives 2026-10-26 for the first Tumaini
  participant and CEPI gives 2026-10-23. Immaterial: the median intervention effect inside the
  window is zero either way (§4.5).
* **Weekend reporting is erratic and this is handled by construction.** Recent Saturday/Sunday case
  pairs: (40, 97), (88, 96), (53, —). Saturday 2026-10-31 at 53 is 26% below its DOW expectation
  (~72), but that is within ordinary daily noise and these are *cumulative snapshots*, not
  onset-dated counts, so there is no right-truncation to repair. **Because every level estimator
  used is a whole number of weeks, the weekend scatter cancels inside the estimator rather than
  having to be modelled.**

### 3.2 Weekly series

**(a) Mon–Sun weeks** (comparable with every previous round, and with ebola-tracker's own table):

| w/e | new confirmed cases | ratio | new confirmed deaths | ratio | D/C |
|---|---|---|---|---|---|
| 2026-08-16 | **640** (outbreak peak) | — | **367** | — | 0.573 |
| 2026-09-20 | 475 | 0.830 | 222 | 0.782 | 0.467 |
| 2026-09-27 | **383** (trough) | 0.806 | **192** | 0.865 | 0.501 |
| 2026-10-04 | 487 | 1.272 | 224 | 1.167 | 0.460 |
| 2026-10-11 | 463 | 0.951 | 233 | 1.040 | 0.503 |
| 2026-10-18 | 486 | 1.050 | 221 | 0.948 | 0.455 |
| **2026-10-25** | **508** | **1.045** | **285** | **1.290** | **0.561** |

**(b) Anchor-aligned Saturday-ending weeks — the series the model uses** (non-overlapping, whole
weeks, no DOW correction, newest ends at the anchor):

| w/e (Sat) | cases | deaths | D/C | mean suspects in isolation | confirmations / isolation-day | recoveries | resolutions | death share of resolutions |
|---|---|---|---|---|---|---|---|---|
| 2026-10-10 | 434 | 222 | 0.5115 | 953.3 | 0.0650 | 127 | 349 | 0.636 |
| 2026-10-17 | 477 | 225 | 0.4717 | 911.1 | 0.0748 | 174 | 399 | 0.564 |
| 2026-10-24 | **509** | **280** | **0.5501** | 1,036.3 | 0.0702 | 140 | 420 | **0.667** |
| **2026-10-31** | **503** | **262** | **0.5209** | 1,011.7 | 0.0710 | 154 | 416 | 0.630 |

Full Sat-ending case series back to the peak: 651 (w/e 08-15) · 569 · 527 · 563 · 596 · 472 · 395 ·
477 · 434 · 477 · 509 · **503**. Deaths: 365 · 317 · 269 · 264 · 300 · 224 · 202 · 213 · 222 · 225 ·
280 · **262**.

**Cases: a flat curve with a modest two-week step up.** The last four Sat-weeks are 477 · 509 · 503,
preceded by 434; the four-week mean is **480.8** and the two-week mean **506.0**. The anchor week's
503 is **+27.3%** on the 395 trough and **−22.7%** on the 651 peak.
**Deaths: the step reverted, but not all the way.** 225 → 280 → 262. The D/C fell 0.5501 → 0.5209
against a 12-week mean of **0.5073** and an AR(1) long run of **0.5054**.

### 3.3 The deaths step, one week on

Last round forecast ρ₁ = 0.5457 for the block 10-25…11-01 and the realised 7-day D/C was **0.5209** —
the step decayed slightly faster than the φ = 0.50 assumption. Measured directly from 0.5501 toward
the long run 0.506: `(0.5209 − 0.506)/(0.5501 − 0.506)` = **0.34**, i.e. about two thirds of the
excess disappeared in one week. The AR(1) fitted to the 13 Sat-ending ln(D/C) values gives
**β = 0.193, long run 0.5054, residual log-sd 0.0765** — close to white noise around 0.506.

Three corroborating readings, all from the repo:
* **Resolution accounting.** The death share of resolutions (deaths ÷ (deaths + recoveries)) went
  0.564 → **0.667** (the pulse week) → **0.630**, against a four-week mean of 0.624. Resolutions
  themselves are flat (420 → 416). The pulse has passed.
* **Provincial.** Ituri's incident D/C went **0.630** (10-18…10-24, 138/219) → **0.549**
  (10-25…10-31, 128/233) while North Kivu's went 0.515 → 0.526. The national step was an Ituri
  phenomenon and it is Ituri that is normalising.
* **Lag.** With onset-to-death ≈ 9.3 d, the anchor week's 262 deaths broadly reflect cases reported
  ~1.3 weeks earlier (≈ 500–509), giving a lagged D/C of ≈ 0.515 — essentially the long run.

**Adopted:** the same mean-reverting ratio as last round, `ρ_k = 0.506 + (DC_NOW − 0.506)·φ^k`, with
**DC_NOW = 0.52749** (the blended level ratio, §3.7), **target 0.506** (the AR(1) long run 0.5054 and
the 12-week mean 0.5073 agree to within 0.002), and **φ ~ N(0.35, 0.25) clipped to [0,1]** — slower
than the AR(1) β of 0.193 and slightly slower than the 0.34 measured over the one realised week,
because φ near 1 is the state in which the death net has *permanently* widened and that state is
kept alive. This gives ρ = **0.51352 / 0.50863 / 0.50692 / 0.50632**.

### 3.4 Confirmation yield, and whether the level is testing or disease

The suspects-in-isolation census has eased from its 10-22 peak of 1,130 to **980** at the anchor
(weekly mean 1,011.7, down from 1,036.3). Confirmations per isolation-day are **0.0710**, up from
the late-September trough of 0.0650 and stable on last week's 0.0702. **The net stopped widening and
the yield stopped falling**: the previous round's reading ("a wider net finding proportionally
less") has not continued. Together with contact follow-up improving from 79.7% to 84.5–87%, the
adopted interpretation is a **mildly improving case-finding system against a roughly flat true
incidence** — which is why §6 nudges the case reporting rate up rather than down, and why
`LEVEL_LOGSD` is cut slightly from 0.075 to **0.072**.

### 3.5 Three-bloc decomposition — the structural core

Provincial cumulatives at 2026-10-24 (SitRep n°163, carried from last round) and at 2026-10-31
(SitRep n°170, sources 1–2), differenced over **exactly seven days**:

| | Ituri | Nord-Kivu | Haut-Uélé | Tshopo | N-Ubangi | national (repo) |
|---|---|---|---|---|---|---|
| cumulative 2026-10-24 | 7,179 | 2,251 | 436 | 77 | 3 | **9,964** |
| cumulative 2026-10-31 | 7,412 | 2,479 | 460 | 92 | 6 | **10,467** |
| **new cases, 10-25…10-31** | **+233** | **+228** | **+24** | **+15** | **+3** | **+503** ✓ |
| share of the week | **46.3%** | **45.3%** | 4.8% | 3.0% | 0.6% | 100% |
| new deaths | +128 | +120 | +14 | 0 | 0 | **+262** ✓ |
| incident D/C | 0.549 | 0.526 | 0.583 | — | — | 0.521 |

The bloc increments sum to the repo's own 7-day national increments **503 and 262 to the unit**, so
no residual has to be assigned — the first round in this series where that is true. ECDC's
2026-10-26 provincial table provides an independent intermediate check: it sums to 10,141 / 4,928,
the repo's 10-26 row, and the implied 10-26→10-31 increments (Ituri +165, N-Kivu +134, Haut-Uélé
+18, Tshopo +6, N-Ubangi +3 = 326) match the repo's 10,467 − 10,141 = **326** exactly.

**Measured bloc weekly ratios** against the previous window scaled to a week (Ituri 255.5,
Nord-Kivu 194.8, other 30.3): **Ituri 0.912 · Nord-Kivu 1.170 · other 1.386**.

**The measured ratios are shrunk — but less hard than in any previous round.** Last round's window
gave Ituri −3.6% and North Kivu +12.6%; this round gives −8.8% and +17.0%. **The signs agree across
two consecutive independent windows for the first time**, and three sources agree on the direction:
MSF ("North Kivu now accounts for nearly half of all newly reported cases" — against the 45.3%
computed here), UKHSA's standing read ("Ituri generally decreased, transmission persisted in North
Kivu"), and the repo-plus-INSP differencing above. Adopted attractors:
**g_Ituri = 0.955 (sd 0.080)**, **g_NKivu = 1.080 (sd 0.095)**, **g_other = 1.060 (sd 0.150)**,
AR(1) memory 0.72. Each is shrunk about half-way from the measured ratio toward 1; "other" is shrunk
much harder because its base is 42 cases.

### 3.6 Phase-split backtest, and why the forward drift is still ≈ 0 by assumption

The 2026-10-20 and 2026-10-27 rounds established, over 101 daily origins, that the measured drift
reads the phase rather than any forward rate (growth origins +12.8%/week, decline origins −7.8%,
flat origins +5.2% for cases). **α = 0 is retained**: the measured ĝ is *not* extrapolated. The
entire forward tilt comes from the bloc composition (§3.5), blended 50/50 with flat persistence
(`W_BLOC = 0.50`). The consequence is that the central path grows at **+1.22%/week** while the
measured current regime is **+2.25%/week** — i.e. the Numbers forecast is deliberately more
conservative than the trend read, and §5 reports the regimes against the trend read. That gap is
the main reason `continued_trend` is not modal for cases (§5.4).

### 3.7 Level estimators, adopted regime ĝ, Rt proxy, doubling time

**Level (the change described in §2.4).** All four blend members are whole Sun–Sat weeks:

| estimator | window | cases | deaths | weight |
|---|---|---|---|---|
| `m7` | 2026-10-25…10-31 (1 week) | **503.0** | **262.0** | 0.40 |
| `prev7` | 2026-10-18…10-24 (1 week) | **509.0** | **280.0** | 0.20 |
| `m14` | 2026-10-18…10-31 ÷ 2 | **506.0** | **271.0** | 0.15 |
| `m28` | 2026-10-04…10-31 ÷ 4 | **480.8** | **247.2** | 0.25 |
| `cohort` (cross-check only) | Mon–Sat 10-26…10-31, DOW-scaled | 479.8 | 255.8 | — |
| `monsun` (cross-check only) | Mon–Sun 10-19…10-25 | 508.0 | 285.0 | — |

0.40×503.0 + 0.20×509.0 + 0.15×506.0 + 0.25×480.8 = **L0_cases = 499.09**
0.40×262.0 + 0.20×280.0 + 0.15×271.0 + 0.25×247.2 = **L0_deaths = 263.26**
**DC_NOW = 263.26 / 499.09 = 0.52749**, and `L0_deaths = L0_cases × DC_NOW` by construction, so the
regime reference for deaths is exactly the level the Numbers deaths path starts from. It reproduces
the directly measured trailing-week deaths (262) to within **0.5%**.

**Growth.** Seven estimators per metric, each on that metric's own non-overlapping Sat-ending series:

| estimator | cases | deaths |
|---|---|---|
| 7-on-7 ratio | 0.9882 | 0.9357 |
| 2-week vs previous 2-week | 1.0540 | 1.1011 |
| 3-week vs previous 3-week | 1.0447 | 1.0639 |
| 4-week vs previous 4-week | 0.9978 | 1.0131 |
| post-peak average (from w/e 2026-08-15, 11 weeks) | 0.9768 | 0.9703 |
| log-linear regression, last 4 weekly levels | 1.0521 | 1.0742 |
| log-linear regression, last 6 weekly levels | 1.0437 | 1.0629 |
| **mean — adopted ĝ** | **1.02247** | **1.03159** |

* **Cases: ĝ = 1.0225/week (+2.25%).** Daily r = +0.00317. Rt proxy at a 15.4-day generation
  interval = 1.0225^(15.4/7) = **1.0500**. Doubling time **31.2 weeks**.
* **Deaths: ĝ = 1.0316/week (+3.16%).** Rt proxy = 1.0316^2.2 = **1.0705**; doubling time
  **22.3 weeks**.
* Both are soft: two of the seven case estimators and two of the seven death estimators are below 1,
  and dropping the two highest gives ĝ_cases = 1.0073 and ĝ_deaths = 1.0094. **These ĝ are the
  reference for the turning-point regimes only**; the Numbers central path does not extrapolate them
  (§3.6).

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-11-03_full.csv` — **16 rows** (2 metrics × 2 types × 4 horizons).

### 4.1 Construction (three passes, 120,000 published paths, seed 20261103)

1. **Level.** `L0_cases = 499.09` from the four whole-week estimators and weights in §3.7. Each path
   draws a shared level factor `LogNormal(0, 0.072)`.
2. **Bloc shares.** `s_Ituri ~ N(0.463, 0.045)`, `s_other ~ N(0.084, 0.018)`, North Kivu the
   remainder, renormalised.
3. **Bloc growth.** §3.5's attractors (0.955 / 1.080 / 1.060), AR(1) memory 0.72, per-bloc
   innovation sds 0.080 / 0.095 / 0.150.
4. **Regime shocks**, per bloc, persistent from a uniformly chosen week: up with probability
   0.06 / **0.13** / 0.11 (mean +0.28, sd 0.14), down with 0.10 / 0.08 / 0.06 (mean −0.25, sd 0.12).
   The upward asymmetry on North Kivu is sources 1, 6 and 7 (new hotspots, Mandima/Beni/Bunia the
   worst 21-day zones, attacks on teams); the slight downward tilt on Ituri is its two measured
   declining windows.
5. **Blend** toward flat persistence, geometric, `W_BLOC = 0.50` (§3.6).
6. **Structural model error:** a widening random walk on the national log level, week-k step sd
   = **0.100·√k**, so the cumulative log-sd grows *linearly* in weeks. Symmetric in log, hence
   median-neutral.
7. **Reporting artifacts:** **13%** of blocks get a multiplicative shock — half a backlog release
   (×1.12–1.50), half a reporting gap (×0.68–0.92) — with 45% of the excess borrowed back from the
   next block.
8. **Deaths** = the path's reported cases level × the mean-reverting reported death-to-case ratio:
   per path `dc_target ~ N(0.506, 0.030)` and `φ ~ N(0.35, 0.25)` clipped to [0,1], with
   `ρ_k = dc_target + (0.52749 − dc_target)·φ^k`, times `LogNormal(0, 0.055)` per block, clipped to
   [0.25, 0.85].
9. **Observation noise:** a lognormal intensity multiplier (log-sd 0.098 cases / 0.112 deaths), then
   Poisson.
10. `cumulative = anchor + cumulative sum of new` **on every path**; quantiles are read off the path
    distribution, never added.
11. **NEW — bulk administrative death revision.** With probability **0.07 per block**, the block's
    reported deaths are shifted by **±Uniform(60, 280)** (sign 50/50), then floored at 0. This is the
    −269 of SitRep n°170 (§3.1) treated as a recurring two-sided risk rather than a one-off. It is
    deliberately *additive*, not multiplicative, because a register reconciliation is a fixed number
    of records, not a proportion of the week's flow. The floor at 0 keeps every path's cumulative
    non-decreasing; the resulting small upward median bias is removed by the `align` pass.

**Three passes, and exactly what they correct.**
*Pass 1* (30,000 paths) measures the model's natural width and sets `widen`, a median-neutral extra
lognormal log-sd: `widen_c` = **0 / 0.0704 / 0.1170 / 0.1513** and, for deaths over and above the
widening the cases carry into them, `widen_d` = **0 / 0 / 0.0806 / 0.1465**. 60% of the widen
*variance* is a path-level draw and 40% is per-block (`WIDEN_RHO = 0.60`). **Where `widen` is zero
the model's intrinsic spread already exceeds the calibration target and the target is not binding;
the published width is then the model's own** — this happens at `+1` for cases (0.190 against a
0.180 target) and at `+1`/`+2` for deaths (0.252 / 0.320 against 0.230 / 0.315), the deaths case
being mostly the new bulk-revision mixture, which is exactly the uncertainty that ought not to be
calibrated away.
*Pass 2* (50,000 paths, widening applied) sets `align`, a pure multiplicative shift so the published
median equals the documented central mechanism path: `align_c` = **1.0012 / 0.9965 / 0.9833 /
0.9673**, `align_d` = **0.9995 / 0.9978 / 0.9987 / 0.9961**. The correction is needed because the
national level is a sum of three right-skewed blocs with an upward-asymmetric North Kivu shock
mixture. **Both scalars are computed by the script from the pilots, not typed in.**
*Pass 3* (120,000 paths) is published.

**The documented central mechanism path, with arithmetic.**
`R_k = 0.463·0.955^k + 0.453·1.080^k + 0.084·1.060^k` = **1.020445 / 1.045029 / 1.073960 /
1.107468**; blended at `W_BLOC = 0.50`, `R_k^0.5` = 1.010171 / 1.022266 / 1.036320 / 1.052363;
times `L0_cases = 499.09`:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| central weekly-equivalent cases | **504.16** | **510.20** | **517.21** | **525.22** |
| ρ (reported D/C) | 0.51352 | 0.50863 | 0.50692 | 0.50632 |
| central weekly-equivalent deaths | **258.90** | **259.50** | **262.19** | **265.93** |
| DOW exposure ÷ 7 | 1.1518 / 1.1557 | 1 | 1 | 1 |
| **central NEW cases** | **580.7** | **510.2** | **517.2** | **525.2** |
| **central NEW deaths** | **299.2** | **259.5** | **262.2** | **265.9** |

### 4.2 Published medians and the arithmetic behind them

| metric | type | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | **580** | **509** | **516** | **524** |
| cases | cumulative | **11,047** | **11,566** | **12,093** | **12,632** |
| deaths | new | **299** | **259** | **262** | **265** |
| deaths | cumulative | **5,402** | **5,666** | **5,936** | **6,210** |

* **Weekly-equivalent conversion.** 580 × 7/8.0625 = **503.6**; 299 × 7/8.0899 = **258.7**. Against
  `L0_cases` = 499.09 the case medians are **+0.90% / +1.99% / +3.39% / +4.99%** — **+5.0% over four
  weeks**, or +1.22%/week. Against `L0_deaths` = 263.26 the death medians are
  **−1.73% / −1.62% / −0.48% / +0.66%** — essentially flat.
* `+1` cumulative = 10,467 + 580 = **11,047** ✓; deaths 5,103 + 299 = **5,402** ✓. **The identity
  holds at all 19 quantiles for both metrics by construction** (cases lo90 10,467 + 425 = 10,892 ✓;
  hi90 10,467 + 795 = 11,262 ✓; deaths lo90 5,103 + 195 = 5,298 ✓; hi90 5,103 + 447 = 5,550 ✓) —
  enforced and verified by the validator.
* Median cumulative at `+4` = **12,632** against 10,467 + (580 + 509 + 516 + 524) = 12,596: the
  median of the sum exceeds the sum of medians by 36 cases = **1.7% of the increment**, as it must
  for a right-skewed, positively-correlated path distribution. Deaths: 6,210 against
  5,103 + 1,085 = 6,188, **+2.0% of the increment**.
* **Sanity check on the `+1` block with no model at all.** The 8 days 2026-11-01…11-08 carry 1.1518
  cases-weeks of exposure. A pure "repeat the trailing week" counterfactual gives
  503 × 1.1518 = **579.4**; the published median is **580**, 0.1% above. For deaths, "repeat" gives
  262 × 1.1557 = **302.8** against the published **299**, 1.3% below — the residual D/C reversion,
  visible in one line.
* **Cumulative robustness.** A flat 499.09/week with no tilt gives blocks 574.8 / 499.1 / 499.1 /
  499.1 → cumulative **12,539** at `+4`, within **0.74%** of the published 12,632. The cumulative
  case forecast is insensitive to the within-window shape.
* **Reported death-to-case ratio of the published medians** (on a weekly-equivalent basis): `+1`
  0.5138, `+2` 0.5088, `+3` 0.5078, `+4` 0.5057, against the current 0.5275 and the 12-week mean
  0.5073 — monotone reversion, by construction. The **cumulative reported CFR** moves from 0.48753
  at the anchor to **0.4916** at `+4`, consistent with WHO's crude 48.3%.

### 4.3 Risks to the central path, named

* **Upward.** North Kivu at 45.3% of incidence and growing (MSF: "nearly half of all newly reported
  cases"; Mandima, Beni and Bunia the heaviest 21-day zones; a facility on standby in Goma); Tshopo
  grew 77 → 92 and Nord-Ubangi 3 → 6; 67 health zones in eight provinces; only **~12% of confirmed
  cases are found among previously known contacts**, so most chains are discovered late; attacks on
  response teams reported in a rising share of bulletins; two Congolese doctors died; critical
  funding gaps (WHO DON622).
* **Downward.** Ituri — still 46% of incidence — has declined in **both** of the last two windows and
  in UKHSA's qualitative read; the isolation census has eased from its 10-22 peak; contact follow-up
  improved from 79.7% to 84.5–87%; the outbreak is eleven weeks past its peak with a post-peak
  average of 0.977/week.
* **Ambiguous in sign.** Everything that degrades access degrades *both* transmission control and
  case ascertainment: it pushes true incidence up and reported incidence down. Priced as variance
  (bloc log-sds 0.080–0.150, the 13% two-sided reporting-shock mixture), not as a signed effect.
* **Specific to deaths.** (i) whether the remaining D/C excess (0.5275 vs 0.506) is a permanently
  widened death net or residual noise — this is `φ`; (ii) whether another **bulk register revision**
  lands inside the window — this is `P_DEATH_REVISION`, and at 269 records the last one was larger
  than a week's deaths.

### 4.4 Interval width, and why it grows the way it does

Implied predictive log-sd of weekly-equivalent `new` (90% range ÷ 3.28971, on the log scale),
measured on the published ensemble, with the calibration target in brackets:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | **0.190** (0.180) | **0.261** (0.260) | **0.340** (0.340) | **0.419** (0.420) |
| deaths | **0.252** (0.230) | **0.320** (0.315) | **0.401** (0.400) | **0.490** (0.485) |

**The targets are set from the scoring record, not emergent.** The `+1` cases target 0.180 comes from
the four realised `+1` log errors (0.085, 0.142, 0.013, 0.044; RMS 0.088) inflated roughly 2× because
four observations cannot pin a predictive sd and because the `+1` block is an 8-day bridge. From `+2`
onward both grow **linearly in the number of weeks** (+0.080/week cases, +0.085/week deaths), because
forecast calibration degrades roughly linearly rather than as √horizon and because the structural
uncertainty here is about *which bloc drives the curve* — a question that does not resolve by
averaging. Where the model's intrinsic spread already exceeds the target (`+1` for both metrics,
`+2` for deaths) the larger intrinsic width is published, which is the conservative direction.

The `+4` 90% interval for new cases is **[262, 1,039]** around 524, a factor of 4.0 (last round: 4.7);
for deaths **[113, 566]** around 265, a factor of 5.0 (last round: 5.6). The deaths band remains the
wider of the two, and visibly fat-tailed on both sides, because of the bulk-revision mixture.

**Cumulative intervals widen far less in relative terms** because the anchor dominates: the `+4`
cumulative 90% range is **11,966–13,682** for cases (−5.3% / +8.3% around 12,632) and
**5,823–6,802** for deaths (−6.2% / +9.5% around 6,210).

### 4.5 Ascertainment and intervention assumptions

**These are forecasts of *reported confirmed* counts, and ascertainment is assumed stable in
expectation over 2026-11-01 … 11-29**, with deliberately two-sided uncertainty around that. Reasons
to expect a **rise**: contact follow-up up from 79.7% to 84.5–87%; the confirmation yield recovered
from 0.0650 to 0.0710 and is now stable; four treatment centres in Butembo and MSF capacity across
eight sites with Goma on standby. Reasons to expect a **fall**: only ~12% of confirmed cases are
found among previously known contacts; ECDC states the outbreak is "likely larger than reported";
attacks on response teams are reported in a rising share of bulletins and two doctors died; the
response is urban-concentrated with rural communities under-supported (MSF); people reach care "too
late, or not at all". The two are priced against each other through the 13% two-sided reporting-shock
mixture; **no net trend is imposed.** The one place ascertainment is *not* assumed flat is the
reported D/C ratio, where the model explicitly carries a state in which the death net has
permanently widened (step 8) — and §6 keeps the death reporting rate above the case rate accordingly.

**Intervention effects assessed, not assumed.**
*Pharmaceutical — assessed as present but immaterial inside the window.* The Tumaini Phase 2/3
adaptive platform trial dosed its first participant on **2026-10-23** (CEPI) or **2026-10-26** (MSF),
in Bunia. It is a **ring-vaccination** design around high-risk contacts; there is no licensed vaccine
for Bundibugyo virus; planned enrolment is in the low thousands against ~500 confirmed cases a week
nationally; and any protective effect must pass through an enrolment ramp, an immunity lag, an
~8.5-day incubation and an ~12-day onset-to-report delay before it can touch the *reported* curve.
**Median effect on all 16 published numbers: zero.** It is one reason the lower tail is left generous
rather than trimmed.
*Non-pharmaceutical — yes, and mostly at the border.* The substantive measures announced in the last
fortnight are Uganda's, South Sudan's and Rwanda's border postures (source 8); these affect §8, not
§4. Inside DRC, North Kivu's 2026-10-19 movement package was announced for one week and no report at
or before the cutoff confirms an extension; it is priced only through `g_NKivu = 1.080` (a hard
shrink from the measured +17.0%) and not as a step change. Movement restrictions also *reduce
case-finding*, which is a second reason not to treat them as an unambiguous downward force on
reported counts.

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-11-03_full.csv` — **40 rows** (2 metrics × 5 events × 4 horizons).

### 5.1 Current dynamics of *new* reported counts (each metric from its own series)

* **New confirmed cases — flat with a two-week step up.** Anchor-aligned Sat-ending weekly levels
  651 (peak, w/e 08-15) → 569 → 527 → 563 → 596 → 472 → **395 (trough, 09-26)** → 477 → 434 → 477 →
  509 → **503**. The seven estimators (§3.7) are 0.9882 · 1.0540 · 1.0447 · 0.9978 · 0.9768 · 1.0521 ·
  1.0437. **Adopted ĝ = 1.02247/week (+2.25%), daily r = +0.00317, Rt proxy 1.050, doubling time
  31.2 weeks.** Composition: Ituri ≈ 233/wk and falling, North Kivu ≈ 228/wk and rising, other
  ≈ 42/wk and rising off a tiny base.
* **New confirmed deaths — a step that two-thirds reverted.** Sat-ending weekly levels 365 (peak) →
  317 → 269 → 264 → 300 → 224 → **202 (trough, 09-26)** → 213 → 222 → 225 → **280** → **262**.
  Estimators: 0.9357 · 1.1011 · 1.0639 · 1.0131 · 0.9703 · 1.0742 · 1.0629. **Adopted ĝ =
  1.03159/week (+3.16%), Rt proxy 1.071, doubling time 22.3 weeks.** The reported D/C moved
  0.5501 → 0.5209 in one week, so deaths are now tracking cases much more closely than last round;
  §3.3 is the substance of the deaths regime read.

Both current regimes are therefore read as **mildly growing** — the first round in this series in
which that is true of both metrics. The regimes are assessed against that, and only against that.

### 5.2 Operationalisation — and the one methodological change

For each path and horizon k: `W_k = new_k × 7 / dowsum_k` (the weekly-equivalent level — **not** the
identity at `+1`, where the divisor is 8.0625 for cases and 8.0899 for deaths), `c_k = ln(W_k / L₀)`
the **net endpoint** change against the adopted current level, and `m_k = k · ln ĝ` the
current-regime projection. Constants: `P = ln 1.075 = 0.072321` (the "net near-zero change"
half-width), `b = 0.090`/week (the margin that makes a rate "materially different"), `u = 0.040`
(the fixed tolerance on the other side of the current regime). Reference levels: **L₀_cases = 499.09**
and **L₀_deaths = 263.26** (§3.7).

**Branch A — the rule used when the current regime is flat or declining:**

| regime | rule on `c_k` |
|---|---|
| `reacceleration` | `c_k > P` |
| `peak_decline` | not reaccel. and `c_k ≤ m_k − b·k` |
| `continued_trend` | not reaccel., not peak, and `c_k ≤ min(m_k + u, P)` |
| `plateau` | everything else |

**Branch B — its exact mirror, used when the current regime is growing:**

| regime | rule on `c_k` |
|---|---|
| `peak_decline` | `c_k < −P` |
| `reacceleration` | not peak and `c_k ≥ m_k + b·k` |
| `continued_trend` | not peak, not reaccel., and `c_k ≥ max(m_k − u, −P)` |
| `plateau` | everything else |

**The branch selection rule is changed this round.** Previous rounds chose on `sign(ln ĝ)`, a knife
edge at ĝ = 1 that the 2026-10-27 round flagged explicitly. The branch is now chosen by whether
**branch A is non-degenerate at all four horizons** — i.e. whether its `plateau` band
`(min(m_k + u, P), P]` is non-empty for k = 1…4, which requires

&nbsp;&nbsp;&nbsp;&nbsp;`ln ĝ ≤ (P − u)/4 = (0.072321 − 0.040)/4 = 0.008080`, i.e. **ĝ ≤ 1.00812**.

This moves the switch off ĝ = 1 and onto the point where branch A actually stops working. With
**ĝ_cases = 1.02247** and **ĝ_deaths = 1.03159**, both metrics take **branch B**, and both are far
enough above the cut that the choice does not depend on how the weekly series is aligned: on the
Mon–Sun-plus-trailing-week alignment the two ĝ are 1.0172 and 1.0276, still both branch B. Under the
*old* sign rule and the *old* partial-week level reading, ĝ_cases would have been 1.002 and cases
would have taken branch A — the sensitivity is reported in §5.4 rather than smoothed away.

**Thresholds, expressed directly as counts on the published `new` scale** (so they can be read
straight off the Numbers CSV, including the 8-day `+1` block):

| metric | | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | `peak_decline` if new < | **534.7** | **464.3** | **464.3** | **464.3** |
| cases | `plateau` / `continued_trend` boundary | **564.7** | **501.3** | **512.6** | **524.1** |
| cases | `continued_trend` / `reacceleration` boundary | **643.1** | **624.7** | **698.9** | **781.9** |
| deaths | `peak_decline` if new < | **283.0** | **244.9** | **244.9** | **244.9** |
| deaths | `plateau` / `continued_trend` boundary | **301.6** | **269.2** | **277.7** | **286.5** |
| deaths | `continued_trend` / `reacceleration` boundary | **343.4** | **335.4** | **378.6** | **427.3** |

### 5.3 Published probabilities, and how each follows from the Numbers distribution

Every probability is the **weight of Numbers paths falling in that regime** — the same 120,000 paths,
classified one by one. No path is classified from the median.

| metric | horizon | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | 0.27 | **0.73** | 0.11 | **0.33** | 0.29 |
| cases | +2 | 0.31 | 0.69 | 0.12 | **0.36** | 0.21 |
| cases | +3 | 0.32 | 0.68 | 0.11 | **0.38** | 0.19 |
| cases | +4 | 0.33 | 0.67 | 0.11 | **0.39** | 0.17 |
| deaths | +1 | 0.22 | **0.78** | 0.11 | **0.40** | 0.27 |
| deaths | +2 | 0.25 | 0.75 | 0.13 | **0.43** | 0.19 |
| deaths | +3 | 0.27 | 0.73 | 0.13 | **0.43** | 0.17 |
| deaths | +4 | 0.28 | 0.72 | 0.13 | **0.44** | 0.15 |

*(Values are path fractions rounded to 2 dp, with the largest regime absorbing the ≤0.01 rounding
residual so the four sum to exactly 1 and `any_substantial_change` = plateau + peak_decline +
reacceleration exactly.)*

**Worked trace for cases at `+1`, readable straight off the Numbers CSV.** L₀ = 499.09, exposure
factor 1.15179, ĝ = 1.02247 so `m_1 = +0.02222`; branch B.
* `peak_decline` needs `c₁ < −0.072321`, i.e. W₁ < 464.3, i.e. **new₁ < 534.7**. The CSV has
  lo40 = 527 (30th pct) and lo30 = 540 (35th), so F(534.7) ≈ 0.300 + 0.05×(534.7−527)/(540−527) =
  **0.330** → published **0.33** ✓.
* `plateau`'s upper bar is `c₁ = m_1 − u = −0.017780`, W₁ = 490.3, **new₁ = 564.7**. The CSV has
  lo10 = 567 (45th) and lo20 = 554 (40th), so F ≈ 0.441, and plateau ≈ 0.441 − 0.330 = **0.111** →
  published **0.11** ✓.
* `continued_trend`'s upper bar is `c₁ = m_1 + b = 0.112220`, W₁ = 558.4, **new₁ = 643.1**. The CSV
  has hi30 = 622 (65th) and hi40 = 638 (70th) and hi50 = 656 (75th), so F ≈ 0.714, and continued
  ≈ 0.714 − 0.441 = **0.273** → published **0.27** ✓.
* `reacceleration` = 1 − 0.714 = **0.286** → published **0.29** ✓.

**Worked trace for deaths at `+1`.** L₀ = 263.26, exposure factor 1.15570, ĝ = 1.03159 so
`m_1 = 0.031106`; branch B.
* `peak_decline` needs `c₁ < −0.072321`, W₁ < 244.9, **new₁ < 283.0**. The CSV has lo20 = 282 (40th)
  and lo10 = 290 (45th), so F(283.0) ≈ 0.400 + 0.05×(283.0−282)/(290−282) = **0.406** → published
  **0.40** ✓.
* `plateau`'s upper bar is `c₁ = m_1 − u = −0.008894`, W₁ = 260.9, **new₁ = 301.6**; F ≈ 0.515, so
  plateau ≈ 0.515 − 0.406 = **0.109** → published **0.11** ✓.
* `continued_trend`'s upper bar is `c₁ = m_1 + b = 0.121106`, W₁ = 297.2, **new₁ = 343.4**;
  F ≈ 0.732, so continued ≈ 0.732 − 0.515 = **0.217** → published **0.22** ✓.
* `reacceleration` = 1 − 0.732 = **0.268** → published **0.27** ✓.

`all_forecast_validate_2026-11-03.py` re-derives **all 32** of these boundary probabilities from the
published Numbers quantiles by linear interpolation and requires each within 0.05 of the published
value; **all 32 pass, largest gap 0.007**.

### 5.4 Why the shape is what it is

* **`peak_decline` is modal for both metrics, and the reason is the branch, not a declining central
  path.** Under branch B `peak_decline` is a **fixed absolute bar** — the path ends more than 7.0%
  below the current level — while `reacceleration` must beat a bar compounding at
  `ĝ·e^{0.090}` ≈ +11.2%/week (cases) and +12.1%/week (deaths), reaching **781.9** and **427.3**
  new per week at `+4`. The central path meanwhile sits only +0.9% to +5.0% (cases) and −1.7% to
  +0.7% (deaths) above the reference. With a predictive log-sd growing to 0.42/0.49, roughly 39% and
  44% of the mass ends below −7%, and that is `peak_decline`. This is the exact mirror of last
  round's cases picture, where branch A made `reacceleration` the fixed bar and it rose to 0.45.
* **The honest statement of the round** is therefore: *the single most likely named outcome for both
  metrics is a net fall of more than 7% by the horizon, even though the median path is flat to
  mildly rising, because the four regimes partition a wide distribution asymmetrically around a
  growing current regime.*
* **`continued_trend` rises with the horizon** (cases 0.27 → 0.33, deaths 0.22 → 0.28) because the
  `continued_trend` floor `m_k − u` and the `reacceleration` ceiling `m_k + b·k` widen the band
  faster than the distribution spreads out of it at the bottom.
* **`reacceleration` falls sharply** (cases 0.29 → 0.17, deaths 0.27 → 0.15) — the clearly
  non-monotone series in the file — because sustaining +11–12%/week for a month from an already
  elevated base is genuinely unlikely. Probabilities are point-in-time, not cumulative, and need not
  be monotone; these demonstrate it.
* **`plateau` is stable and small** (0.11–0.13). It occupies the narrow band between "more than 7%
  down" and "within 4% of the current regime", which is only 5–16% wide in log while the predictive
  sd is 0.19–0.49.
* **Branch sensitivity, reported not smoothed.** Had cases taken branch A (which the old sign rule
  plus the old partial-week level reading would have produced, ĝ = 1.002), the `+4` split would have
  been approximately peak 0.22 / plateau 0.00 / continued 0.30 / reaccel 0.48 instead of
  0.39 / 0.11 / 0.33 / 0.17. The difference is large and it is a difference about *what the current
  regime is*, not about the Numbers distribution, which is identical under both. §3.7 gives the
  reason for preferring the growing read: two independent clean weekly alignments both put ĝ_cases
  at +1.7% to +2.3%/week, and the flat read came only from a partial-week estimator whose
  day-of-week correction is demonstrably biased low (§2.4).
* **Reporting artifacts can change the regime, and they do.** The 13% two-sided multiplicative
  mixture and (for deaths) the 7% bulk-revision mixture move roughly 2–4 points of probability into
  the tails at `+1`: a ±269-record register revision on a 263-death week crosses both the −7.0% and
  the +12.1% bars on its own. With the response contested in a rising share of bulletins, this is a
  live mechanism, and it cuts both ways — which is why both mixtures are two-sided.

---

## 6. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-10-31)

`forecasts/all/underreporting/2026-11-03_full.csv` — **6 rows** (3 quantities × 2 metrics).

### 6.1 The quantity

The share of **true** cases (by symptom onset) and **true** deaths (by date of death) occurring up to
2026-10-31 that is **never** reported as confirmed. Reports that are merely pending are *not*
underreporting — they belong to §7. There are no horizons.

### 6.2 Signals triangulated

| signal | reading (with source) | direction |
|---|---|---|
| **Contact follow-up coverage — improving, and the clearest quantified move** | **84.5% of identified contacts under follow-up** (ECDC, 2026-10-28) and **87% followed up, 31,621 seen / 4,896 not seen** (ebola-tracker, 2026-10-31), against WHO DON622's **79.7%** a fortnight earlier. Denominators differ (§3.1 disagreement 3), so only the direction is used. | **up (both metrics)** |
| **Confirmation yield stabilised** | confirmations per isolation-day **0.0650 → 0.0748 → 0.0702 → 0.0710** while the isolation census eased from its 1,130 peak to 980. The "wider net finding proportionally less" reading of last round did **not** continue. | up |
| **Only ~12% of confirmed cases come from known contacts — NEW and the largest counterweight** | Al Jazeera, 2026-10-31: **roughly 12% of confirmed DRC cases were among previously known contacts**; authorities cite weak early detection and tracing as major obstacles. A contact system can be well-covered and still not be the detection route for 88% of cases. | **down (cases)** |
| **Explicit under-ascertainment statement — NEW** | ECDC, 2026-10-28: the DRC outbreak is **"likely" larger than reported**, citing gaps in epidemiological information and limited contact follow-up. WHO RRA v4: "many transmission chains remain unidentified". | down |
| **Attacks on responders** | **89 of 161 bulletins** report attacks (ebola-tracker), against 54 of 154 a week earlier — used qualitatively only (§3.1 disagreement 2); **two young Congolese doctors died** and Africa CDC called for better front-line protection | down |
| **Rural/urban response gap** | MSF: the response is concentrated in urban areas, leaving rural communities under-supported; people reach care "too late, or not at all"; armed checkpoints and shifting frontlines complicate tracing and transport | down |
| **Geographic breadth** | 66–67 of 178 health zones across eight provinces; Ituri 28 of 36 and North Kivu 17 of 34 affected; Tshopo 77 → 92 and Nord-Ubangi 3 → 6 in one week | down |
| **Suspected exportations** | **Two suspected cases in northeast Nigeria (2026-10-31, NCDC: unconfirmed)**. Not counted as evidence of a missed chain because they are not confirmed; noted as a live tail. The two *confirmed* undetected exportations (Kenya, Nigeria) are unchanged from last round. | neutral this round |
| **Community-death share** | **307 of 482 (63.7%)** of deaths occurred in communities over 2026-10-07…10-20 (WHO DON622); **no newer figure exists at the cutoff**, so the ETU share is held at 36.3% rather than extrapolated | up for deaths, unchanged |
| **The −269 death-register revision — NEW** | SitRep n°170 removed 269 previously counted confirmed deaths (§3.1). A **net removal** says the confirmed-death count had been carrying records that should not have been there, which argues against raising the death reporting rate further on the basis of the step. | **down for deaths, offsetting** |
| **Death step partly reverted** | reported D/C 0.5501 → 0.5209 with Ituri's incident D/C falling 0.630 → 0.549 — most of the "widened death net" reading of last round was a pulse, not a level shift | down for deaths, offsetting |
| **Observed vs expected CFR** | reported cumulative CFR 5,103/10,467 = **0.48753** against a BDBV historical band of 0.30–0.50 | pins the *ratio* r_C/r_D, not the level |
| **External calibration** | Dalziel 2018: 0.27–0.68 early, ≥0.83 by month ~10; this outbreak is ~5.5 months from declaration | anchors the level band |
| **Suspected cases never tested** | **could not be assessed** — `national_cumulative_suspected_cases` ends 2026-08-04 and `..._under_investigation` 2026-07-11 |  |
| **Serosurvey / capture–recapture / burial-registry comparison** | **could not be assessed** — none available in-repo or publicly at the cutoff |  |
| **Province-specific reporting rates** | **could not be assessed** — no provincial denominator of suspected cases or deaths is published |  |

### 6.3 One distribution, three monotone transforms

The case reporting rate is a logit-normal, `r_C = expit(logit(0.615) + 0.610·z)` with z ~ N(0,1); the
death reporting rate is the **comonotone** transform `r_D = expit(logit(0.615) + 0.610·z + δ)` with
`δ ~ N(0.5776, 0.285)` — the *same* z, so the two are coupled, and δ carries the evidence that deaths
are better ascertained than cases (δ_median = logit(0.740) − logit(0.615) = 1.0460 − 0.4684 =
0.5776). `underreporting_rate = 1 − r` and `underreporting_factor = 1/r` are monotone **decreasing**
transforms of the same draw, so medians map to medians and the interval bounds swap sides.
400,000 draws.

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.369 | 0.514 | **0.615** | 0.707 | 0.813 |
| cases | underreporting_rate | 0.187 | 0.293 | **0.385** | 0.486 | 0.631 |
| cases | underreporting_factor | 1.23 | 1.41 | **1.63** | 1.94 | 2.71 |
| deaths | reporting_rate | 0.485 | 0.644 | **0.740** | 0.818 | 0.896 |
| deaths | underreporting_rate | 0.104 | 0.182 | **0.260** | 0.356 | 0.515 |
| deaths | underreporting_factor | 1.12 | 1.22 | **1.35** | 1.55 | 2.06 |

Transform checks: 1 − 0.813 = 0.187 ✓; 1 − 0.369 = 0.631 ✓; 1/0.813 = 1.230 → 1.23 ✓;
1/0.369 = 2.710 → 2.71 ✓; 1/0.615 = 1.626 → 1.63 ✓; deaths 1 − 0.896 = 0.104 ✓, 1 − 0.485 = 0.515 ✓,
1/0.485 = 2.062 → 2.06 ✓, 1/0.740 = 1.351 → 1.35 ✓. The validator re-checks all **76** transform
pairs against the published 3-dp rates and all pass.

**Internal consistency on the level.** `r_C/r_D = 0.615/0.740 = 0.8311`, so the implied **true**
cumulative CFR is 0.48753 × 0.8311 = **0.4052** — comfortably inside the BDBV historical 0.30–0.50
band. Equivalently the medians imply true current flows of **499.09/0.615 = 812 cases/week** and
**263.26/0.740 = 356 deaths/week**, a flow CFR of **0.438** — at the top of the band, which is
another way of saying the current reported D/C (0.527) still sits above the cumulative CFR (0.488),
exactly what §3.3 assumes is still unwinding.

**Movement from the prior.** Cases **0.610 → 0.615**; deaths **0.741 → 0.740**. Both moves are tiny
and deliberately so. Cases up 0.5 pp: contact follow-up improved from 79.7% to 84.5–87% and the
confirmation yield recovered and stabilised — real, measured improvements — but they are almost
exactly offset by the new "only ~12% of confirmed cases come from known contacts" figure, ECDC's
explicit "likely larger than reported", the rural/urban response gap and the worsening security
picture. Deaths down 0.1 pp: last round raised the death rate on a widening death net inferred from
the step; **two thirds of that step has since reverted and the register lost 269 records in a single
reconciliation**, so the inference is withdrawn rather than extended. None of the signals is
quantified against a denominator, which is why neither median moves more than a point.

---

## 7. Deliverable 3.5 — Late reporting (cohort week 2026-10-26 … 2026-11-01)

`forecasts/all/future_underreporting/2026-11-03_full.csv` — **18 rows** (9 per metric).

### 7.1 The quantity and the construction

The cohort is cases **by symptom onset** and deaths **by date of death** in **2026-10-26 … 11-01**,
restricted to those that **will eventually be reported as confirmed** (so the delay CDF integrates to
1; never-reported events live in §6). `current_week_ending` = **2026-11-01**, one day *after*
`anchor_date` = 2026-10-31, because the anchor is a Saturday. Cohort days carry ages 6 … 0 at
2026-11-01, weighted by each metric's own trend (+0.32%/day for cases from ĝ = 1.02247, +0.44%/day
for deaths from ĝ = 1.03159), giving mean cohort ages of **2.99 days** (cases) and **2.98 days**
(deaths).

Delay distributions are three-component gamma mixtures built from the evidence:

**Cases (onset → confirmed report), mean 12.79 days:**

| weight | mean | sd | what it is |
|---|---|---|---|
| **0.58** | 7.5 d | 4.2 | live case-finding: onset → alert → sample → sitrep. Weight **cut** from 0.59: only ~12% of confirmed cases are found among known contacts, so less of the pipeline is the fast contact route than coverage figures alone would suggest |
| **0.32** | 12.3 d | 5.5 | detection at or after death: onset → death (~9.3 d) + ~3 d to confirm and publish. Unchanged: 48.8% of confirmed cases die and 63.7% of deaths are community deaths, so ≈ 0.488 × 0.637 = **31%** of confirmed cases are plausibly first detected at or after death |
| **0.10** | 45 d | 30 | retrospective case-finding and reconciliation. **Raised** from 0.09: a bulk register reconciliation of 269 records landed inside the anchor week, 67 health zones are active, and the response is urban-concentrated |

**Deaths (date of death → confirmed-death report), mean 5.92 days:**

| weight | mean | sd | what it is |
|---|---|---|---|
| **0.32** | 2.0 d | 1.3 | death in care of an already-confirmed case. **Cut** from 0.34 toward the national 36.3%-in-treatment-centre figure, because North Kivu — now 45.3% of incidence — is the province reported at the highest community-death share |
| **0.63** | 5.6 d | 3.4 | community death requiring post-mortem confirmation (63.7% nationally, WHO DON622) |
| **0.05** | 35 d | 25 | retrospective reconciliation. **Raised** from 0.04 on the −269 revision: the death register is demonstrably being reworked weeks after the fact, in both directions |

**Cross-check against the surveillance benchmark** (50% of reports by ~6 days, 90% by ~13): the case
mixture reaches 50% at day **8.9** and 90% at day **21.8**; deaths at **3.7** and **10.5**. Slower
than the European reference for cases — the expected direction for a rural, access-constrained,
partly post-mortem detection system — and marginally slower for deaths than last round (3.6 / 10.0),
which is the North Kivu community-death weighting showing up where it should.

**Uncertainty:** a shared lognormal factor on all component scales (log-sd 0.22), a per-component
factor (log-sd 0.12), and a Dirichlet (concentration 50) on the mixture weights. **120,000
scenarios.** On **every scenario** the identities hold exactly — the script records a maximum
absolute error of **1.5 × 10⁻¹⁶**, machine epsilon:

&nbsp;&nbsp;&nbsp;&nbsp;`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j`,

because all three are computed from the same mixture survival function
`still_+k = Σ_a w_a Σ_j w_j (1 − F_j(age_a + 7k))`. Quantiles are then taken across scenarios, so the
identities hold only approximately for the **medians**, while at every quantile level
`still_unreported` is non-increasing in k and ≤ `unreported_this_week` (enforced and verified at all
19 levels).

### 7.2 Published medians

| metric | unreported_this_week | late +1 | late +2 | late +3 | late +4 | still +1 | still +2 | still +3 | still +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.897** | 0.448 | 0.267 | 0.082 | 0.025 | 0.445 | 0.173 | 0.090 | **0.062** |
| deaths | **0.625** | 0.490 | 0.081 | 0.014 | 0.007 | 0.127 | 0.043 | 0.027 | **0.020** |

Median identity check: cases 0.448 + 0.267 + 0.082 + 0.025 + 0.062 = **0.884** against 0.897
(1.3 pp apart); deaths 0.490 + 0.081 + 0.014 + 0.007 + 0.020 = **0.612** against 0.625 (1.3 pp).
Both gaps are the expected difference between medians-of-sums and sums-of-medians and are far smaller
than the quantile spreads (the `+1` case late-report 90% interval alone is 0.285–0.566).

### 7.3 Reading, and the signals that could not be assessed

* **Right-truncation is large for cases and moderate for deaths.** 89.7% of the cases with onset in
  the cohort week have not yet been confirmed; 62.5% of its deaths. The difference is structural:
  the case cohort's clock starts at *symptom onset* and must run through care-seeking, alerting and
  confirmation, whereas the death cohort's clock starts at *death*, by which point 32% of events
  belong to already-confirmed cases in care and need only to be recorded.
* **Delay shape: fast catch-up with a persistent tail.** 44.8% of the case cohort's eventual reports
  arrive in the first following week and a further 26.7% in the second; **6.2% arrives after four
  weeks** (up from 5.6% last round — the retrospective component was raised on the −269 revision and
  the urban concentration of the response).
* **Metric difference, stated explicitly:** deaths backfill about **3.5× faster** than cases at `+1`
  (still_+1 0.127 vs 0.445), and the gap persists at every quantile. It narrowed slightly from last
  round's 3.7× because the in-care share of deaths was shifted down toward the national figure.
* **One indirect validation.** The prior round's cohort week (2026-10-19…10-25) was estimated at
  478.7 cases from 6 days; its eventual Mon–Sun total is **508**, i.e. **+6.1% of backfill over one
  further reporting day**. That is on the fast side of the case mixture (which puts ~10% of the
  cohort reported by the week's end) but inside it, and it is a check on the *sitrep* delay, not the
  *onset* delay, which is what this deliverable actually models.
* **Could not be assessed:** (i) the *trend* in the delay distribution — no line list with onset
  dates exists in the repo, and the confirmation-yield series confounds delay with ascertainment;
  (ii) any direct onset-to-report distribution for this outbreak — the components are assembled from
  the published onset-to-death parameter, the ETU/community death split and a generic surveillance
  benchmark; (iii) whether bulk register revisions like the −269 are net *additions* of
  previously-unconfirmed community deaths in some weeks (the rejected 2026-10-30 grid value suggests
  a +346 addition immediately before the removal), in which case the death cohort's backfill is
  lumpier than a smooth gamma mixture can represent — **this is the single largest unresolved
  question in this deliverable**; (iv) whether the North Kivu zones reached by mobile teams only in
  October retain access; (v) whether Uganda's border restrictions change DRC-side reporting at all
  (they should not, but they change who presents where).

---

## 8. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-11-03_full.csv` — **80 rows** (9 neighbours + ANY_NEIGHBOUR × 2 events ×
4 horizons).

### 8.1 Hazard model

Importations into neighbour *i* follow an inhomogeneous Poisson process whose intensity is driven by
**the same DRC reported-incidence paths used in Numbers**:

&nbsp;&nbsp;&nbsp;&nbsp;`Λ_imp,i(k) = λ_U · ξ · w_i · posture_i · X_k`, where `X_k` is that path's
cumulative new confirmed DRC cases through horizon k.

* `λ_U` = confirmed-importation hazard **per reported DRC case** on the Uganda corridor, the
  reference. Uganda recorded new confirmed cases on **9 distinct report days** over the first
  **1,048** DRC confirmed cases (to 2026-06-21, Uganda's last new case) and **zero** over the
  following **9,419** (to the anchor 10,467). The early regime — no border screening, outbreak not
  yet characterised — is down-weighted (×0.03) rather than discarded. Two corridor transits that
  produced **no confirmed Uganda case** are each counted as **half an event**: the **Kenya** index
  case, who crossed the Uganda land border by road from Beni, and the **Nigeria** case of
  2026-10-20, who flew out of Uganda on 2026-10-03. `λ_U ~ Gamma(a, rate b)` with
  `a = 0.5 + 0.03×9 + 0.5 + 0.5 = 1.77` and `b = 9,419 + 0.03×1,048 = 9,450.4`, mean
  **1.873 × 10⁻⁴ per reported DRC case** — **−5.3% on last round's 1.978 × 10⁻⁴**, entirely from
  503 more DRC cases accruing with zero events.
  **The two suspected Nigerian cases of 2026-10-31 are NOT counted.** The NCDC states they are
  unconfirmed; counting a suspected case as an event would double-count if they are ruled out and
  would in any case be a Nigeria event, not a neighbour event. They are the main reason the
  `nigeria_transit_weight` sensitivity below is published.
  **Sensitivity on Uganda's `+4` imported probability** (`all_forecast_trace_2026-11-03.py`, clean
  one-parameter sweeps against the published `+4` exposure distribution):
  `nigeria_transit_weight` **0 → 0.201 · 0.25 → 0.235 · 0.5 → 0.266 · 0.75 → 0.296 · 1.0 → 0.328`;
  `posture_Uganda` **0.70 → 0.231 · 0.85 → 0.268 · 1.00 → 0.300** (the adopted pair reproduces the
  ensemble's published **0.267** to Monte-Carlo error).
* `ξ ~ LogNormal(−½·0.35², 0.35)`, mean-preserving — a **shared** export-intensity factor.
* `posture_i` — **new this round.** A forward multiplier for border measures announced in the last
  fortnight (source 8), applied on top of the historically calibrated `λ_U · w_i`:
  **Uganda 0.85**, **South Sudan 1.05**, **Rwanda 1.05**, all others 1.00. Uganda's crossing
  *volume* falls sharply (essential travellers only, screened; transit barred for anyone with recent
  DRC travel; diplomats and UN staff screened) while *detection* of whoever does cross rises, so the
  net effect on "≥1 officially confirmed case reported in Uganda" is a **moderate cut, not an
  elimination** — and a cut of only 15% because enforcement at a 4,357-passenger-a-day land border
  with seven crossing points is assumed partial. South Sudan's airport/PoE screening and Rwanda's
  reinforced land-PoE screening raise detection without materially cutting volume, so they get a
  small net **rise**: a screening programme makes an importation *more* likely to become a
  *confirmed reported case*, which is what the event is.

**Dependence assumption for ANY_NEIGHBOUR, stated and justified.** Neighbours are *conditionally
independent given* (a) the shared DRC reported-incidence path drawn from the Numbers ensemble and
(b) the shared export-intensity factor ξ. Both are genuine common drivers — one national epidemic,
one national export environment — so the marginals are **positively dependent**, and ANY is read
directly off the joint simulation (the fraction of paths on which at least one neighbour records the
event), never from a product formula. After rounding, ANY is clamped into `[max_i p_i, min(1, Σ_i p_i)]`
of the published per-neighbour values so the stated bound holds on the file exactly as written;
**the clamp was not binding.**

### 8.2 Corridor weights, and how the DRC trajectory near each border enters

Each `w_i` combines (1) the share of **currently active** DRC transmission in provinces adjacent to
*i*, (2) movement-corridor intensity, and (3) the neighbour's ability to detect and officially
confirm a case. Current incidence shares (§3.5): **Ituri 46.3% · North Kivu 45.3% · Haut-Uélé 4.8% ·
Tshopo 3.0% · Nord-Ubangi 0.6%**.

| neighbour | adjacent DRC provinces (share of *current* incidence) | corridor | `w_i` | Δ vs last round | `posture` | `q_i` | imported by +4 |
|---|---|---|---|---|---|---|---|
| **Uganda** | Ituri (46.3%) **and** North Kivu (45.3%) — **91.6% of the entire active epidemic**; the Kasindi–Mpondwe axis carried the Kenya case from Beni, and Beni is one of the three heaviest 21-day zones | 7 PoEs, **4,357 mean daily passengers**, now restricted to screened essential travellers | **1.000** | — | **0.85** | **0.22** (was 0.26) | **0.267** |
| **South Sudan** | Ituri's Aru/Aba northern tip; **Haut-Uélé (460 cumulative, 24/wk and flat)** including Dungu on the border | substantial informal and displacement movement; no volume data in repo; screening at Juba and key PoEs; MoU with Uganda | **0.250** | 0.255 → 0.250 (Ituri declining, Haut-Uélé flat) | 1.05 | 0.55 | 0.101 |
| **Rwanda** | North Kivu (Goma–Rubavu, very high volume) and South Kivu (3 cases) | very high volume, but the active North Kivu caseload is Beni/Butembo/Mandima, ~250–350 km north of Goma; **MSF has a Goma facility on standby** | **0.170** | 0.155 → 0.170 (**North Kivu's share rose 40.5% → 45.3%**) | 1.05 | 0.26 | 0.072 |
| **Central African Republic** | Bas-Uélé (13), Sud-Ubangi (2) and **Nord-Ubangi (6, doubled from 3 in one week)** — Wapinda health zone borders CAR | Zongo–Bangui is a major crossing | **0.130** | 0.120 → 0.130 (Nord-Ubangi doubled) | 1.00 | 0.55 | 0.052 |
| **Burundi** | South Kivu (3 cases) — Uvira–Gatumba | busy crossing, negligible adjacent incidence, but North Kivu's growth feeds the Uvira axis | **0.060** | 0.058 → 0.060 | 1.00 | 0.45 | 0.025 |
| **Republic of the Congo** | Sud-Ubangi / Nord-Ubangi / Équateur river borders | river crossings; Kinshasa–Brazzaville via internal travel | **0.060** | — | 1.00 | 0.47 | 0.024 |
| **Tanzania** | Lake Tanganyika ferries from South Kivu / Tanganyika | low, far from active zones | **0.035** | — | 1.00 | 0.34 | 0.014 |
| **Zambia** | Haut-Katanga (Kasumbalesa) — no cases | very high trade volume but ~1,500 km from the epidemic | **0.028** | — | 1.00 | 0.36 | 0.012 |
| **Angola** | Kongo Central / Kwango / Lualaba — no cases | far | **0.022** | — | 1.00 | 0.38 | 0.009 |

Each weight carries a floor of ~0.02 for long-range internal mobility (a case travelling within DRC
before crossing). The ordering preserves the published whole-outbreak importation model's relative
hazards (Uganda ≫ South Sudan ≫ Rwanda ≫ Burundi) but is flatter for Rwanda and Burundi, because that
model is calibrated on **Ituri** transmission and nearly half of current incidence is now in
**North Kivu**.

**How §4 and §5 enter each neighbour's number.** The hazard is proportional to the *same* path's
cumulative reported incidence, so the spillover block inherits the Numbers distribution exactly: the
median cumulative DRC reported cases over the four blocks are **580 / 1,099 / 1,626 / 2,165**, which
is the Numbers CSV's median cumulative minus the anchor (11,047 − 10,467 = 580; 11,566 − 10,467 =
1,099; 12,093 − 10,467 = 1,626; 12,632 − 10,467 = 2,165) **to the unit**. **The composition still
points at Uganda**: Ituri and North Kivu together are 91.6% of current incidence and they are
Uganda's two border provinces. Conversely, the `reacceleration` mass in §5 is exactly what populates
the upper tail: on paths where DRC reaccelerates, four-week exposure exceeds 3,300 and Uganda's
conditional importation probability exceeds 0.40. **Rwanda is the one neighbour whose number rises on
composition alone**: its +4 probability goes 0.062 → 0.072 with the hazard per case essentially
unchanged, because North Kivu's share of the active epidemic rose by 4.8 points and the Numbers
central path rose 5.6%.

### 8.3 Local transmission, and what the border posture changed

Local transmission requires an importation, then `Bernoulli(q_i)`, then a full generation: the
secondary case is confirmed at `t_import + Gamma(mean 15.4 d, sd 9.3 d) + Gamma(mean 5 d, sd 3 d)`.
This is computed exactly, not by a first-event approximation:
`Λ_loc,i(k) = λ_U ξ w_i posture_i q_i Σ_j new_j · A_{j,k}`, with `A_{j,k}` the precomputed daily
convolution of the two gammas against block j's day-of-week profile
(A = [[0.009, 0.145, 0.442, 0.710], [0, 0.005, 0.124, 0.419], [0, 0, 0.005, 0.124], [0, 0, 0, 0.005]]).
This makes `local_transmission ≤ imported_case` true by construction and puts essentially zero
probability inside the `+1` block for every neighbour.

**`q_Uganda` is cut again, 0.26 → 0.22 — the lowest of any neighbour.** Last round priced the 21-day
quarantine for returning citizens; this round adds that **crossings are now limited to screened
essential travellers and transit is barred for anyone with recent DRC travel**. A screened essential
traveller who becomes ill is far more likely to be isolated before generating a *detected*
locally-acquired case. The same measures *raise* the chance an importation itself is confirmed, which
is carried by `posture` on the importation arm — the two effects pull in opposite directions on the
two events, and the file shows it.
**`q_South Sudan` 0.57 → 0.55 and `q_Rwanda` 0.28 → 0.26**, small cuts for the newly reinforced
screening at their points of entry. The other `q_i` are unchanged. Kenya's cluster has not grown
since 2026-10-20 and Nigeria has recorded no *confirmed* secondary case, but Nigeria's two suspected
cases eleven days after its index are a reason not to cut the non-Uganda `q_i` further.

### 8.4 Published ANY_NEIGHBOUR and the bounds

| event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| imported_case | **0.153** | **0.259** | **0.347** | **0.419** |
| local_transmission | **0.000** | **0.001** | **0.005** | **0.015** |

Bound check at `+4` for `imported_case`: `max_i p_i = 0.267` (Uganda) ≤ **0.419** ≤
`Σ_i p_i = 0.267 + 0.101 + 0.072 + 0.052 + 0.025 + 0.024 + 0.014 + 0.012 + 0.009 = 0.576` ✓.
For `local_transmission` at `+4`: 0.010 ≤ **0.015** ≤ 0.015 ✓. All 20 series are non-decreasing across
`+1…+4` and `local ≤ imported` at all 40 cells — checked by the validator on the rounded, published
values.

**Movement from last round.** ANY imported at `+4` **0.439 → 0.419**; Uganda **0.306 → 0.267**;
South Sudan 0.097 → 0.101; **Rwanda 0.062 → 0.072**; CAR 0.048 → 0.052. ANY local at `+4` **0.019 →
0.015**. The headline is **importation risk down ~5% overall but redistributed away from Uganda and
toward Rwanda, South Sudan and CAR** — Uganda falls because 503 more DRC cases produced no event and
because its border posture hardened, while Rwanda and CAR rise because the epidemic's centre of mass
moved toward their borders.

### 8.5 Drivers I could not assess

(i) Crossing volumes for any border other than Uganda's — the repo carries PoE data only for the
seven DRC→Uganda points, so the other eight corridors are weighted on geography and qualitative
reporting alone; and even the Uganda figure predates the restriction, so the 0.85 posture multiplier
is a judgment, not a measurement. (ii) Screening *coverage* or alert-system *performance* in any
neighbour — announcements exist, throughput data does not, and the Uganda dashboard has been static
since 2026-07-28. (iii) The 2026 displacement picture — the repo's IDP matrices predate this
outbreak; displacement is the driver most likely to make these numbers too low, and MSF explicitly
reports shifting frontlines and mining-related mobility in the three affected provinces.
(iv) Whether Uganda's restriction **redirects** movement to informal routes, including routes toward
Rwanda and South Sudan — plausible, unmeasurable here, and it cuts against Rwanda's weight being as
low as it is. (v) Whether enforcement matches announcement in any of the three countries — the
posture multipliers assume partial, not full, enforcement. (vi) Whether the Kenya or Nigeria clusters
generate onward exportation to a DRC neighbour; not modelled as a separate pulse, which if anything
makes the `+1` and `+2` figures conservative. (vii) Whether the two suspected Nigerian cases are
confirmed and, if so, whether they represent an unrecognised chain — if they do, λ_U is too low.

---

## 9. Cross-deliverable coherence

Every number in this section is re-derived from the **published CSVs** by
`reasoning/code/all_forecast_trace_2026-11-03.py`.

### 9.1 Numbers ↔ turning points

The regime probabilities are **not** a separate model. The same 120,000 paths that produce the
Numbers quantiles are classified one by one by §5.2's rule, and the probability is the path weight in
each regime. The link is verifiable from the published files alone: the validator reconstructs all
**32** boundary probabilities by linear interpolation of the published `new` quantiles at the §5.2
thresholds and matches every one of them to within **0.007**.

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases, published NEW median | 580 | 509 | 516 | 524 |
| → weekly-equivalent | 503.6 | 509.0 | 516.0 | 524.0 |
| → vs L₀ = 499.09 | +0.90% | +1.99% | +3.39% | +4.99% |
| deaths, published NEW median | 299 | 259 | 262 | 265 |
| → weekly-equivalent | 258.7 | 259.0 | 262.0 | 265.0 |
| → vs L₀ = 263.26 | −1.73% | −1.62% | −0.48% | +0.66% |

The median path sits inside `continued_trend` for cases at every horizon (it clears the
`plateau`/`continued` bar of 524.1 at `+4` by 0.2%) and inside `plateau` for deaths at every horizon
(it is below the 286.5 bar at `+4` by 7.5%). That the *median* is in `continued_trend` while
`peak_decline` is the *modal* regime for cases is not a contradiction: the regimes partition the
distribution asymmetrically, and `peak_decline`'s fixed −7.0% bar sits only 0.9–5.0% below the median
while `reacceleration`'s bar sits 24–49% above it (§5.4).

### 9.2 Numbers ↔ underreporting

The numbers forecast **reported** counts, so ascertainment enters them only through *changes* in
reporting over the window. **Stable ascertainment in expectation is assumed** (§4.5), with two-sided
uncertainty priced through the 13% reporting-shock mixture; the underreporting *level* in §6 therefore
does not shift the Numbers medians at all. The two are tied together through the **reported
death-to-case relationship**, which must be consistent with the different ascertainment of the two
metrics:

* median reporting rates **cases 0.615 / deaths 0.740**, ratio `r_C/r_D = 0.8311`;
* implied **true** cumulative CFR at the anchor = 0.48753 × 0.8311 = **0.4052**, inside the BDBV
  historical 0.30–0.50 band;
* implied **true** current flows = 499.09/0.615 = **812 cases/week** and 263.26/0.740 =
  **356 deaths/week**, a flow CFR of **0.438** — at the top of the band, which is the same statement
  as "the current reported D/C of 0.527 is still above the cumulative 0.488 and §3.3 forecasts it to
  revert";
* the published medians' **cumulative reported CFR** moves 0.48753 → 0.4890 → 0.4899 → 0.4909 →
  **0.4916**, a rise of 0.4 points over four weeks, driven entirely by the reported block D/C
  (0.5138 → 0.5057) exceeding the cumulative CFR. Under the assumption of stable ascertainment this
  is a pure composition effect, not an ascertainment drift, and it is small enough that it does not
  move the §6 nowcast.

### 9.3 Late reporting ↔ underreporting

The two **partition** the missing reports: §6 covers reports that never arrive, §7 the delay among
reports that do. The implied share of the cohort week's **true** events reported by `+k` is
`reporting_rate × (1 − still_unreported_+k)`, assuming the cohort's ascertainment matches §6:

| metric | by +1 | by +2 | by +3 | by +4 | eventual | never |
|---|---|---|---|---|---|---|
| cases | **0.341** | 0.509 | 0.560 | **0.577** | 0.615 | 0.385 |
| deaths | **0.646** | 0.708 | 0.720 | **0.725** | 0.740 | 0.260 |

Both are plausible and both are internally consistent: the curves are increasing, each stays strictly
below its metric's eventual reporting rate, and the gap at `+4` (3.8 pp for cases, 1.5 pp for deaths)
is exactly the `still_unreported_+4` mass (0.062 and 0.020) scaled by the reporting rate. For cases
this says that of 100 true infections with onset in 2026-10-26…11-01, about **34** are confirmed
within a week of the week's end, **58** within four weeks, **62** eventually, and **38** never — a
reading consistent with "only ~12% of confirmed cases come from known contacts" and with ECDC's
"likely larger than reported".

### 9.4 Late reporting ↔ numbers

Late reports arriving inside the horizon intervals are part of the reported counts in 3.1, and the
assumed backlog arrival is the same object in both deliverables.

* In steady state with a roughly flat onset incidence, the eventually-reported size of each cohort
  week equals the current weekly reported level, so the 2026-10-26…11-01 cohort is ≈ **499 cases**
  and ≈ **263 deaths**. Of these, 89.7% (**448 cases**) and 62.5% (**165 deaths**) are unreported at
  2026-11-01, and 44.8% (**224 cases**) and 49.0% (**129 deaths**) arrive during the week to
  2026-11-08.
* The published `+1` block median is **580 cases** (503.6/week-equivalent) and **299 deaths**
  (258.7/week-equivalent). The cohort's late arrivals are **38.6%** and **43.1%** of those blocks,
  the remainder being first reports of onsets/deaths in 11-02…11-08 and later arrivals from earlier
  cohorts. The delay mixture closes: `w₀ + Σ late_+k + still_+4` = 0.103 + 0.822 + 0.062 = **0.987**
  for cases and 0.375 + 0.592 + 0.020 = **0.987** for deaths (1.000 exactly on each individual
  scenario; the 1.3 pp shortfall is the medians-of-sums gap of §7.2).
* **Reading the recent dip in light of 3.5.** The last observed day, Saturday 2026-10-31, carries 53
  cases against a day-of-week expectation of ~72. §7 does **not** licence reading that as a backlog
  that must be repaid: the DRC series is a sequence of *cumulative sitrep snapshots*, not an
  onset-dated line list, so a low day is ordinary daily noise in the publication process, and the
  whole-week estimators used in §3.7 absorb it by construction (the 7-day total of 503 is within 1%
  of the 14-day rate of 506). The one place a genuine backlog *is* assumed is the 13% two-sided
  reporting-shock mixture, which is symmetric and therefore median-neutral.

### 9.5 Spillover ↔ the rest

* **Same anchor, same hotspot read, same paths.** The exposure driving every neighbour's hazard is
  the cumulative new confirmed DRC cases on the *same* 120,000 Numbers paths. The median exposures
  **580 / 1,099 / 1,626 / 2,165** equal the published Numbers median cumulative minus the anchor to
  the unit (§8.2).
* **How the DRC trajectory near each border enters.** Ituri (46.3% of current incidence, declining at
  −8.8%/week measured and −4.5%/week assumed) is the adjacency for **Uganda** and **South Sudan**;
  North Kivu (45.3%, +17.0% measured and +8.0% assumed) is the adjacency for **Uganda** and
  **Rwanda**; Nord-Ubangi (0.6% but doubled in a week) is the adjacency for **CAR**. The forward tilt
  in §4 is therefore *pro-Rwanda and pro-CAR and mildly anti-South-Sudan*, which is exactly the
  pattern in the published movements (Rwanda +0.010, CAR +0.004, South Sudan +0.004, Uganda −0.039
  at `+4`).
* **How §5 enters.** The `reacceleration` mass (0.17–0.29 for cases) is the part of the Numbers
  distribution that populates the spillover upper tail: conditional on a reaccelerating path,
  four-week DRC exposure exceeds 3,300 cases and Uganda's importation probability exceeds 0.40
  against an unconditional 0.267. The `peak_decline` mass (0.33–0.39) does the reverse, and is why
  ANY_NEIGHBOUR's `+4` figure (0.419) is below the sum of the per-neighbour medians' naive
  implication.
* **Consistency with §6.** §6 says reported DRC cases are ~61.5% of true cases. The spillover hazard
  is calibrated **per reported case**, not per true case, so the underreporting level cancels as long
  as ascertainment is stable — which §4.5 assumes. If ascertainment improved inside the window, the
  spillover numbers would be mildly **over**-stated (more reported cases per true case → more
  modelled exposure per unit of real export pressure); that is a stated, unpriced second-order
  effect.
* **Consistency with §7.** Late reporting shifts *when* a DRC case enters the exposure count, not
  whether. Because the hazard is driven by cumulative exposure and the delay mixture is roughly
  stationary, the effect on a 4-week cumulative probability is second-order and is not modelled
  separately.

---

## 10. Self-check summary

| deliverable | rows | checks |
|---|---|---|
| `forecasts/all/numbers/2026-11-03_full.csv` | **16** ✓ | header exact ✓; all 19 quantiles ascending in every row ✓; non-negative integers ✓; cumulative ≥ anchor and non-decreasing across horizons at every quantile ✓; `+1` cumulative = anchor + `+1` new at **all 19 quantiles**, both metrics ✓ |
| `forecasts/all/turning_points/2026-11-03_full.csv` | **40** ✓ | header exact ✓; `continued_trend + any_substantial_change = 1` at all 8 cells ✓; `any = plateau + peak_decline + reacceleration` at all 8 cells ✓; probabilities in [0,1] to exactly 2 dp ✓; all **32** boundary probabilities re-derived from the published Numbers quantiles, largest gap **0.007** ✓; regimes defined on *new* cases and *new* deaths, each from its own series ✓; non-monotonicity across horizons present and explained ✓ |
| `forecasts/all/spread/2026-11-03_full.csv` | **80** ✓ | header exact ✓; 9 neighbours + ANY_NEIGHBOUR ✓; non-decreasing across `+1…+4` in all 20 series ✓; `local ≤ imported` at all 40 cells ✓; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` at all 8 cells ✓; 3 dp ✓ |
| `forecasts/all/underreporting/2026-11-03_full.csv` | **6** ✓ | header exact ✓ (no horizon columns); ascending ✓; `reporting_rate ∈ (0,1]` ✓; **76** monotone-transform checks (`1 − r` and `1/r` with bounds swapped) ✓; rates 3 dp, factor 2 dp ✓ |
| `forecasts/all/future_underreporting/2026-11-03_full.csv` | **18** ✓ | header exact ✓; identities exact on **every scenario** (max abs error 1.5 × 10⁻¹⁶) ✓; `still_unreported` non-increasing in k and ≤ `unreported_this_week` at all 19 quantile levels ✓; fractions in [0,1] to 3 dp ✓; `horizon = 0` for `unreported_this_week` with `horizon_week_ending = current_week_ending` ✓ |

**Shared frame.** `forecast_date` = 2026-11-03, `anchor_date` = 2026-10-31, `days_from_anchor` =
8/15/22/29 and `horizon_date` = 2026-11-08/15/22/29 are **byte-identical** across numbers,
turning_points and spread; underreporting carries the same `forecast_date`/`anchor_date` with no
horizon columns; late reporting carries the same `forecast_date`/`anchor_date` plus
`current_week_ending` = 2026-11-01 and `horizon_week_ending` equal to the four `horizon_date` values.
Verified mechanically by `all_forecast_validate_2026-11-03.py`, which reports **ALL CHECKS PASS**.

**Traceability.** Every current-outbreak figure in this document and in the five CSVs comes from
`data/processed/DRC_numerical_data_daily.csv` (national counts) or
`data/processed/uganda/*.csv` (the Uganda exportation base rate). Every web input is cited in §1.2
with a URL and a date, and web sources supply only method parameters, qualitative context and the
*provincial composition* laid on the repo's own national totals. Every published value is produced by
`reasoning/code/all_forecast_full_2026-11-03.py` from the named parameters documented above; no
forecast value is typed into a script.

### What a reader should take away

Reported confirmed cases in DRC are running at about **500 a week** and are flat-to-mildly-rising;
reported confirmed deaths are at about **263 a week** after a one-week spike two thirds reverted, and
the death-to-case ratio is settling back toward its long-run 0.506. The central forecast is
**+5.0% in cases and +0.7% in deaths over four weeks**, taking cumulative reported totals to about
**12,600 cases and 6,200 deaths by 2026-11-29**. The structural story is **compositional**: North
Kivu has drawn level with Ituri at 45% of national incidence, and the national curve is now the sum
of two provinces of equal size moving in opposite directions — which is why the central path tilts up
despite Ituri's measured decline, and why the intervals stay wide. The two housekeeping facts that
matter most are that the death register absorbed a **−269 bulk revision** in the anchor week, now
priced as a recurring two-sided risk, and that the **anchor falls on a Saturday**, which for once
makes every level estimator a whole number of weeks and removes the day-of-week correction that has
been quietly biasing the last four rounds low.
