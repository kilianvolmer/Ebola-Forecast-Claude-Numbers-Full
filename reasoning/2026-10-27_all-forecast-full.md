# 2026 Bundibugyo virus disease outbreak — DR Congo — complete forecast set

**`forecast_date` 2026-10-27 · `anchor_date` 2026-10-24 · information cutoff 2026-10-27T00:00Z ·
one shared frame across all five CSVs · `country` = DRC only**

---

## 0. Headline

**Cases are flat for a fifth week; deaths jumped 28% in one week and this round splits the
difference on how much of that jump survives.** Reported confirmed cases have run
**487 → 463 → 486 → 479** (the last being the Mon–Sat 2026-10-19…10-24 block scaled to a full
week by its day-of-week exposure) and deaths **224 → 233 → 221 → 283**. The seven growth
estimators average **−0.13%/week for cases** and **+6.7%/week for deaths**. The reported
death-to-case ratio in the week to the anchor is **0.5915**, the highest single week since
2026-07-12 and far above the 12-week geometric mean of **0.507**.

1. **The anchor.** 2026-10-24: **9,964 confirmed cases / 4,841 confirmed deaths** (in-repo;
   2,670 recovered, 1,008 suspects in isolation). It is a **Saturday**, so the `+1` block
   2026-10-25…2026-11-01 is **8 days long and contains two Sundays**; `days_from_anchor` =
   **8, 15, 22, 29** and `new` at `+1` is **1.1393 weekly-equivalents for cases** and
   **1.1558 for deaths** (the day-of-week exposure sums are 7.9749 and 8.0906, §2.1).
   This is the first round since 2026-10-06 in which the anchor is not a Sunday.
2. **Three independent public sources reproduce the repo.** US CDC (as of 2026-10-24):
   **9,964 / 4,841**, identical to the anchor row on both metrics. WHO DON622 (published
   2026-10-23, as of 2026-10-20): **9,704 / 4,687**, which is the repo's 2026-10-20 row exactly,
   with **"976 new confirmed cases and 482 deaths since the 8 October update"** = the repo's
   9,704 − 8,728 and 4,687 − 4,205 to the unit. ebola-tracker.org's INSP-sourced provincial
   table for 2026-10-24 sums to **9,964 and 4,841 exactly**.
3. **The deaths step is the finding of this round, and it is not a single-day spike.** Daily
   confirmed deaths 2026-10-18…10-24 were 41 · 44 · 41 · 40 · 30 · 46 · 38 against 45 · 29 · 31 ·
   37 · 32 · 26 · 25 the week before. No day exceeds 3× its trailing-14 median. Recoveries rose
   with it (102 → 140/week) and the suspects-in-isolation census rose 917 → 1,053, so this is a
   **resolution surge in a larger admitted cohort**, not an isolated reporting artifact.
   The published `+1` median of **305 new confirmed deaths** (263.9 weekly-equivalent) sits
   between full persistence (283/week) and a full snap-back to the long-run ratio (242/week).
4. **North Kivu is now ~40% of national incidence, and MSF says so independently.** The
   provincial increments over 2026-10-18 → 10-24 are Ituri **+219**, Nord-Kivu **+167**,
   Haut-Uélé **+21**, other **+5** — shares **53.1% / 40.5% / 5.1% / 1.2%**. MSF (2026-10-02/05):
   *"North Kivu now accounts for nearly 40% of newly confirmed cases nationwide, up from 24% at
   the end of August."* Ituri is declining (265 → ~256/week) and North Kivu growing
   (173 → ~195/week); the national curve is the **sum of two blocs moving in opposite
   directions**, which is why the central path is flat with a slight upward tilt rather than
   falling.
5. **Interventions assessed, not assumed.** *Pharmaceutical:* the **Tumaini Phase 2/3 adaptive
   ring-vaccination platform trial dosed its first participant in Bunia on 2026-10-23** — inside
   the window. It cannot move the reported curve by 2026-11-22 (enrolment ramp, immunity lag,
   ~8.5-day incubation, ~12-day onset-to-report delay, and the first candidate, Ervebo, has not
   been shown to protect against Bundibugyo virus). Median effect **zero**; it is one of the
   reasons the downside tail is not trimmed. *Non-pharmaceutical:* North Kivu's 2026-10-19
   package (one-week entry ban from Ituri, transport limits, gathering suspension, 20-person
   burial cap) is priced through g_NK; **Uganda announced a 21-day quarantine for citizens
   returning from the DRC on 2026-10-25**, which is priced in §8 by **cutting q_Uganda from 0.32
   to 0.26** while leaving the importation hazard up.
6. **Two further undetected exportations, one new in-country attack.** Kenya's cluster reached
   **9 cases / 2 deaths** (last case 2026-10-20, all contacts traced, no transmission outside it).
   **Nigeria confirmed a case in Abuja on 2026-10-20** in a traveller who flew from Uganda on
   2026-10-03 with onset 2026-10-07 — a second corridor transit that produced no confirmed case
   in Uganda. On **2026-10-24 a nurse was killed and a health worker severely injured responding
   to an Ebola alert in Bafwasende, Tshopo** (WHO, reported 2026-10-26).

**Published medians.** New confirmed **cases 551 / 485 / 487 / 490** (weekly-equivalent
**483.6 / 485.0 / 487.0 / 490.0**, i.e. **+1.6% over four weeks**) and **deaths 305 / 253 / 249 /
249** (weekly-equivalent **263.9 / 253.0 / 249.0 / 249.0**, **−12.8%** against the current 285.4);
cumulative **10,515 / 11,010 / 11,509 / 12,015** cases and **5,146 / 5,406 / 5,665 / 5,925**
deaths. For cases `continued_trend` is 0.26–0.31 with `reacceleration` modal (0.36–0.45); for
deaths **`peak_decline` is modal at 0.52–0.56**, which is the direct consequence of forecasting
the one-week jump to revert.

---

## 1. Sources

### 1.1 Outbreak data — in-repo (every current-outbreak national count traces to these files)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / confirmed deaths / recovered / suspects-in-isolation, 2026-05-14 … **2026-10-24** (156 rows ≤ cutoff; 154 carry cases and deaths — only **2026-10-07** and **2026-10-08** are blank). **Every national count in this document and in the five CSVs comes from this file.** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: the 2026-10-24 row is an **INSP sitrep-grid fallback** (`insp_fallback.needed = true`, `date = 2026-10-24`, cases 9,964 / deaths 4,841 / recovered 2,670 / isolation 1,008) from **INSP SitRep n°163 of 24-10-2026** (`https://insp.cd/sitrep-n163-mve-bdbv-24-10-2026/`, PDF `SitRep_MVEBDB_163_24_10_2026.pdf`); the maintained per-indicator GitHub CSVs had only reached **2026-10-21** (9,765 / 4,727) |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases, 2026-05-15 … 2026-07-28 — **9 report days with ≥1 new case, the last on 2026-06-21**, cumulative 20; used only for the spillover exportation base rate |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda dashboard snapshot: 20 cases (**15 imported, 5 local**), 2 deaths, 5,465 travellers screened, as of 2026-07-28 (static since) |
| `data/processed/README_bdbv2026_mobility_data.md` | DRC→Uganda point-of-entry passenger volumes (7 PoEs, **4,357 mean daily passengers**); the **absence** of equivalent data for any other border |
| `data/processed/outdated_INSP_reports.csv` | superseded-sitrep audit; nothing newer than 2026-10-05, so no supersession affects the anchor week |
| `forecasts/all/*/2026-10-20_full.csv`, `reasoning/2026-10-20_all-forecast-full.md` | my own prior round — used for scoring (§2.4) and for parameter deltas, not copied |

**No current-outbreak national count here or in the five CSVs comes from the web or from memory.**
Web sources supply method parameters, qualitative response context, historical analogues and the
*provincial composition* of incidence (structure laid on the repo's own national totals, never an
alternative national count). Disagreements are recorded in §3.1.

### 1.2 Method, parameter and context sources from the web (accessed 2026-10-27; all published at or before the cutoff)

1. **Provincial composition at 2026-10-24 — the structural core of this round.**
   ebola-tracker.org, *DRC Ebola 2026 — live outbreak tracking*, "Situation as of 24 Oct 2026",
   citing **INSP SitRep n°163**, https://ebola-tracker.org/en/ :
   **Ituri 7,179 (3,355 deaths) · Nord-Kivu 2,251 (1,262) · Haut-Uélé 436 (190) · Tshopo 77 (27) ·
   Bas-Uélé 13 (4) · Sud-Kivu 3 (1) · Nord-Ubangi 3 (1) · Sud-Ubangi 2 (1)** — the eight figures
   sum to **9,964 and 4,841 exactly**, i.e. the repo's anchor row. Also: weekly totals
   28 Sep–4 Oct **487**, 5–11 Oct **462**, 12–18 Oct **487** (the repo's 487 / 463 / 486 to within
   one case); **4,855 contacts not seen in the last 24 hours**; **54 of 154 bulletins reporting
   attacks on teams**.
   → the bloc shares and bloc growths (§3.5, §4.1), the corridor weights (§8.2).
2. **The 2026-10-18 provincial snapshot and the national cross-check.** UK Health Security Agency,
   *Outbreaks under monitoring: week 42 (week ending 16 October 2026)*, data as of 2026-10-20,
   https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-42-week-ending-16-october-2026 :
   DRC **9,552 / 4,602 as of 2026-10-18** (the repo's 10-18 row exactly); **Ituri 6,960 / 3,217 ·
   North Kivu 2,084 / 1,176 · Haut-Uele 415 / 177**; **66 health zones in 8 provinces**; newest
   area **Wapinda health zone, North-Ubangi, bordering CAR**, "concern about possible cross-border
   spread"; *"Newly reported cases in Ituri have generally decreased, while transmission has
   persisted in North Kivu and Haut-Uele. Incidence remains high and fluctuating nationally."*;
   PHEIC determined **2026-05-17**, maintained at the Emergency Committee of 2026-08-18; WHO risk
   **very high** DRC, **high** for land-border neighbours, **low** elsewhere; Uganda declared over
   2026-08-27 (20 cases, 2 deaths, 15 imported); Kenya 9 confirmed as of 2026-10-20, all linked to
   the imported case, 134 of 135 contacts traced; Nigeria first case 2026-10-20, 44 contacts.
   **A week-43 report does not exist at the cutoff** (gov.uk returns 404).
   → the 2026-10-18 provincial baseline used to difference the 10-24 table; the qualitative
   direction check behind shrinking the measured bloc growths.
3. **The most recent WHO situation assessment.** WHO, *Disease Outbreak News — Ebola disease
   caused by Bundibugyo virus, Democratic Republic of the Congo, Kenya and Nigeria* (**DON622**),
   published **2026-10-23**, data as of **2026-10-20**,
   https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON622 :
   **9,704 confirmed cases / 4,687 deaths / 2,595 recoveries**, crude CFR **48.3%**; **976 new
   cases and 482 deaths since the 8 October update**; most recent 24 hours **67 new cases
   (Ituri 37, Nord-Kivu 29, Tshopo 1)** — the repo's 2026-10-20 increment of 67 exactly;
   **307 of the 482 deaths (63.7%) occurred in communities, 175 (36.3%) in treatment centres**;
   **66 health zones in eight provinces, 50 reporting new cases in the past 21 days**;
   **contact follow-up 79.7% of 30,130 contacts, against a 95% target, Nord-Kivu lowest at 73.3%**;
   "sustained, high-level transmission"; substantial scale-up across all pillars with critical
   funding gaps; **Tumaini Phase 2/3 trial launched 2026-10-23 with first participants in Bunia**;
   Kenya 9 cases (8 secondary: 4 family, 4 health/care workers), 135 contacts all traced,
   709,093 travellers screened to 2026-10-22; Nigeria 1 imported case in Abuja, 44 contacts.
   → the community/ETU death split in §7, the contact-follow-up signal in §6, the pharmaceutical
   assessment in §4.5.
4. **The anchor-day national cross-check.** US CDC, *Ebola Outbreak: Current Situation*,
   **as of 2026-10-24**, https://www.cdc.gov/ebola/situation-summary/index.html :
   DRC **9,964 confirmed cases / 4,841 confirmed deaths** — the repo's anchor row on both metrics;
   Uganda 20 + 1 probable, no active cases; Kenya 9 / 2 as of 2026-10-23; Nigeria 1 / 0;
   France 1 / 0; "spreading substantially faster than previous Ebola outbreaks… second-largest
   Ebola outbreak on record"; "frequent population movement and cross-border travel increase the
   risk of spread to Uganda, South Sudan, Rwanda, and other areas."
5. **The EU/EEA assessment and the Nigeria event.** ECDC, *Ebola disease: Multi-country outbreak
   2026*, page updated **2026-10-26 16:30**, DRC data as of 2026-10-25 from data up to 2026-10-24,
   https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda :
   DRC **9,964 / 4,851**; eight provinces; Kenya **9 cases / 2 deaths** as of 2026-10-25, last case
   2026-10-20, second death 2026-10-23; **Nigeria one case reported 2026-10-20 in a person with
   travel history to Uganda, 53 contacts identified**; EU/EEA likelihood of infection low for
   travellers, very low for residents. (Its **4,851** deaths differs from the repo's 4,841 — see
   §3.1 disagreement 1.)
6. **North Kivu's share of incidence, and treatment capacity.** MSF, *Ebola disease outbreak
   spreads like a megafire in North Kivu* (2026-10-05) and *Ebola outbreak spreading like
   "wildfire" across North Kivu* (2026-10-02),
   https://www.msf.org/ebola-disease-outbreak-spreads-megafire-north-kivu ,
   https://www.doctorswithoutborders.org/latest/ebola-outbreak-spreading-wildfire-across-north-kivu :
   **North Kivu ~40% of newly confirmed cases nationwide, up from 24% at the end of August**;
   escalation from early September with new hotspots weekly; **as of 2026-09-28, 34% of confirmed
   patients were treated in non-specialised facilities** because of limited beds and delays;
   Butembo declining slightly, **Beni rising**; "more than 60% of Ebola-related deaths continue to
   occur in the community"; capacity "stretched to its limit for weeks". Also MSF,
   *New Ebola hotspot in AFC/M23-governed area of North Kivu*: an MSF mobile team reached
   **Kayna and Alimbongo** on **2026-10-06**.
   → independent corroboration of the 40.5% North Kivu share computed from the repo + sources 1–2;
   the main evidence behind g_NK > 1.
7. **Community trust and care-seeking.** International Rescue Committee, press release from
   **Butembo, 2026-10-21**,
   https://www.rescue.org/press-release/drc-irc-finds-85-people-surveyed-say-mistrust-responders-would-keep-them-seeking-care :
   a **targeted (not representative) survey of 80 people across three health zones**: ~100% know
   about the disease, **85% say mistrust of responding teams would keep them from seeking care**,
   half say trust has declined, burials are the largest source of tension (45%); the IRC states
   **cases are likely undercounted because insecurity and seasonal flooding have disrupted routine
   monitoring**; cites WHO that **86% of Ebola deaths in North Kivu occur in communities**, and
   UNICEF that children under 5 are 23% of North Kivu cases with 70% mortality.
   → the main new downward signal on the case reporting rate (§6), and the reason the death delay
   mixture is not shifted far toward fast in-facility reporting (§7).
8. **Attacks on responders.** Al Jazeera, *Attackers kill nurse, injure health worker responding to
   DRC Ebola case*, **2026-10-26**,
   https://www.aljazeera.com/news/2026/10/26/attackers-kill-nurse-injure-health-worker-responding-to-drc-ebola-case :
   a nurse killed and a health worker severely injured on **Saturday 2026-10-24** in **Bafwasende,
   Tshopo**, reported by WHO; responders report community scepticism, team members held captive or
   threatened; **Uganda announced on 2026-10-25 a 21-day quarantine for citizens returning from the
   DRC with recent travel history**; WHO's 2026-10-23 update urged stronger monitoring and
   cross-border cooperation and advised against travel or trade restrictions.
   → the Uganda `q_i` cut and the detection uplift in §8; an ascertainment-down signal in §6.
9. **The vaccine trial.** CEPI, *First participant vaccinated in pivotal Phase 2/3 Bundibugyo
   vaccine trial in DRC*, **2026-10-23**,
   https://cepi.net/first-participant-vaccinated-pivotal-phase-23-bundibugyo-vaccine-trial-drc :
   first participant vaccinated **2026-10-23 in Bunia**; Tumaini is an **adaptive platform trial
   assessing candidates through ring vaccination of high-risk contacts**; **Ervebo** is the first
   candidate to enter, with CEPI-funded Bundibugyo-specific candidates from Moderna and
   Oxford/Serum Institute of India expected shortly; CEPI makes no claim that the trial will change
   the outbreak's course. Reported planned enrolment elsewhere: **3,620 participants**.
   → the pharmaceutical-intervention assessment in §4.5. *(Used only at this level: no trial
   procedure, product or clinical detail enters this forecast.)*
10. **The Nigeria case and its disputed exposure.** PBS NewsHour, *Nigeria confirms Ebola case in
    its capital as woman who arrived from Uganda tests positive*, and follow-up reporting
    (medicaldaily, Time News), 2026-10-20…2026-10-24:
    confirmed **2026-10-20** in Abuja; the patient **flew from Uganda on 2026-10-03**, developed
    symptoms **2026-10-07**, was admitted **2026-10-11**; **44 then 54 contacts** traced; medical
    evacuation to Switzerland approved. **Accounts conflict**: Uganda's Health Ministry says she
    only transited Uganda after a business trip to eastern Congo; Swiss officials describe her as a
    Swiss national who did not travel to the DRC. The exposure location is officially under
    investigation.
    → `nigeria_transit_weight = 0.5` in §8.1, with a published one-parameter sensitivity.
11. **North Kivu's non-pharmaceutical package.** Reporting of the provincial measures effective
    **2026-10-19**: a one-week ban on entry to North Kivu from Ituri, no more than two people per
    motorcycle, four per car, suspension of large gatherings, and a 20-person cap on burials.
    No report at or before the cutoff confirms whether the entry ban was extended; durations are
    reported inconsistently.
    → priced only through the g_NK attractor; not treated as a step change (§4.5).
12. **Method and parameter sources carried from previous rounds, unchanged.** Onset-to-death ~9.3 d
    and generation interval ~15.4 d (sd 9.3) for Ebola virus disease; the Dalziel et al. (2018)
    reporting-rate band for West Africa 2014–16 (0.27–0.68 early, ≥0.83 by month ~10); a generic
    surveillance delay benchmark of 50% of reports by ~6 days and 90% by ~13 days; the published
    whole-outbreak importation model whose relative hazards order Uganda ≫ South Sudan ≫ Rwanda ≫
    Burundi; and the documented tendency of forecast calibration to degrade roughly linearly in
    the horizon. These are parameter inputs only; they are listed in full in
    `reasoning/2026-10-20_all-forecast-full.md` §1.2 and are not re-derived here.

### 1.3 Scripts (all reproducible; stdlib only, no numpy; run with `python3 -I`)

| script | what it does |
|---|---|
| `reasoning/code/all_forecast_evidence_2026-10-27.py` | data-quality screen, weekly series, day-of-week profile, trailing-window levels, confirmation yield, outcome accounting, Uganda read, frame derivation |
| `reasoning/code/all_forecast_backtest_2026-10-27.py` | estimator backtest over 101 origins, blend-weight grid, D/C AR(1), scoring of the 2026-10-20 round |
| `reasoning/code/all_forecast_backtest2_2026-10-27.py` | phase-split drift backtest (growth / decline / flat), weekly-ratio series, AR(1) level fits, block exposures |
| **`reasoning/code/all_forecast_full_2026-10-27.py`** | **the forecast: all five CSVs, seed 20261027, three calibration passes, 120,000 published paths** |
| `reasoning/code/all_forecast_validate_2026-10-27.py` | the self-check: re-reads the five published CSVs and re-derives the 32 turning-point boundary probabilities from the published Numbers quantiles |
| `reasoning/code/all_forecast_trace_2026-10-27.py` | the cross-deliverable coherence arithmetic quoted in §9, plus the spillover sensitivity |

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

* `forecast_date` = **2026-10-27** (pipeline runtime contract; a Tuesday).
* Information cutoff = **2026-10-27T00:00Z**.
* `anchor_date` = the latest date ≤ cutoff on which the DRC series reports cumulative confirmed
  cases or deaths = **2026-10-24** (a **Saturday**; both metrics present). Verified from the file:
  156 rows ≤ cutoff, last row 2026-10-24.
* Horizons = the first four Sundays strictly after `forecast_date`:
  **+1 2026-11-01, +2 2026-11-08, +3 2026-11-15, +4 2026-11-22**, with
  `days_from_anchor` = **8, 15, 22, 29**.
* `current_week_ending` = the latest Sunday ≤ `forecast_date` = **2026-10-25**; the late-reporting
  cohort week is **2026-10-19 … 2026-10-25**, and `horizon_week_ending` = 2026-10-25 + 7k = exactly
  the four `horizon_date` values.
* **The `+1` block is 8 days (2026-10-25 … 2026-11-01) and contains two Sundays.** Day-of-week
  exposure sums, from the 70-day profile below:

  | block | days | DOW exposure, cases | DOW exposure, deaths |
  |---|---|---|---|
  | +1 2026-10-25…11-01 | 8 | **7.9749** (1.1393 weeks) | **8.0906** (1.1558 weeks) |
  | +2 2026-11-02…11-08 | 7 | 7.0000 | 7.0000 |
  | +3 2026-11-09…11-15 | 7 | 7.0000 | 7.0000 |
  | +4 2026-11-16…11-22 | 7 | 7.0000 | 7.0000 |

  Day-of-week multipliers (70 days to the anchor, mean 1):
  cases Mon 1.0042 · Tue 0.9303 · Wed 1.0586 · Thu 0.9902 · Fri 0.9944 · Sat 1.0474 · Sun 0.9749;
  deaths Mon 1.0294 · Tue 0.9432 · Wed 0.9784 · Thu 0.9506 · Fri 1.0229 · Sat 0.9849 · **Sun 1.0906**.
  Sunday is the deaths peak, which is why the deaths `+1` exposure (8.0906) exceeds the cases one.
  **Every `new` figure in the Numbers CSV is a block total, not a weekly rate**; the
  weekly-equivalent conversion `W_k = new_k × 7 / dowsum_k` is used throughout §4–§5 and is the
  identity at `+2…+4`.

### 2.2 Country and neighbour set

Forecast country: **DRC** only. Neighbour set for 3.3 — DRC's nine land-border neighbours:
**Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan,
Tanzania, Uganda, Zambia**. **Kenya** (9 confirmed cases, 2 deaths), **Nigeria** (1 case),
**France**, **Germany**, the **Netherlands** and the **UK** (medical evacuations / imported cases)
share no land border with DRC and are **not** in the neighbour set; Kenya and Nigeria enter only
as evidence on the export hazard and on `q_i` (§8.1, §8.3).

### 2.3 Anchors

| country | metric | anchor | source row |
|---|---|---|---|
| DRC | cases | **9,964** | `DRC_numerical_data_daily.csv`, 2026-10-24 |
| DRC | deaths | **4,841** | same row |

(Same row: recovered 2,670; suspects in isolation 1,008.) The metadata records this row as an INSP
sitrep-grid fallback from **SitRep n°163 of 2026-10-24**. It is internally coherent, continues a
strictly monotone series (zero violations across all 154 observed rows), and the **US CDC
reproduces both numbers exactly for the same date**. No label repair is applied.

Intervals throughout: the median plus the central 10% … 90% intervals, `loX`/`hiX` = the
(50 − X/2)th / (50 + X/2)th percentiles, ascending everywhere.

### 2.4 Scoring the 2026-10-20 round — and what changed as a result

The prior round's `+1` horizon was **2026-10-25** over the 7-day block 2026-10-19 … 10-25, from
anchor 2026-10-18 (9,552 / 4,602). **Six of those seven days are now observed** (10-19 … 10-24);
the seventh (Sunday 10-25) is not yet in the series. The observed part is scaled to a full week by
its day-of-week exposure (Mon–Sat = 6.0251/7 for cases, 5.9094/7 for deaths):

| prior `+1` | published median | observed 6 days | DOW-scaled realised | log error | published log-sd | σ miss | 90% band |
|---|---|---|---|---|---|---|---|
| cases | 485 | 412 | **478.7** | **+0.0132** | 0.213 | **+0.06** | [342, 689] |
| deaths | 224 | 239 | **283.1** | **−0.2342** | 0.225 | **−1.04** | [154, 323] |

**The cases correction of 2026-10-20 worked.** That round diagnosed a one-sided bias (two
consecutive rounds under-predicting by 0.085 then 0.142 in log) caused by carrying forward a drift
fitted only over origins inside the September decline, and replaced it with level persistence and a
two-sided drift estimate. The realised cases log error is **+0.013**, the best of the series. The
cases machinery is therefore **retained unchanged in structure**.

**The deaths miss is new and has a different cause.** It is not a level-estimation error — the
cases level was right — it is that the reported **death-to-case ratio** jumped from 0.455 to 0.592
in a single week while the prior round's deaths path was built from a deaths level estimator that
had no mechanism to couple it to cases. **Four changes follow, and nothing else changed for its own
sake:**

1. **Deaths are now modelled as cases × a mean-reverting reported death-to-case ratio**
   (§4.1 step 8), not as an independently estimated deaths level. This forces the reported D/C
   relationship to be explicit and keeps Numbers, turning points and underreporting consistent
   about it.
2. **The deaths interval targets widen** from 0.225 → **0.250** at `+1` (and 0.500 → 0.520 at `+4`),
   because a genuine two-state question ("does the step persist?") has been added to the ordinary
   predictive uncertainty: the two states are 283 and ~242/week, a log half-separation of 0.078,
   and √(0.225² + 0.078²) = 0.238, rounded up to 0.250 for the 8-day bridging block.
3. **The cases interval targets narrow slightly** from 0.213 → **0.200** at `+1` (and 0.485 → 0.470
   at `+4`). The three realised `+1` cases log errors (0.085, 0.142, 0.013) have an RMS of 0.098
   against published log-sds of 0.21–0.23, i.e. the cases bands have been consistently a little
   wider than they needed to be. The narrowing is deliberately small: three observations is thin.
4. **The turning-point rule is extended with a mirror branch for ĝ > 1** (§5.2). The 2026-10-20
   rule is well defined only for ĝ ≤ 1; with ĝ_deaths = 1.0668 it degenerates (the `plateau`
   region becomes empty). The mirror is the exact reflection and is used for deaths only.

Retained because it scored well: **α = 0** (do not extrapolate the measured growth rate), treating
the **level itself** as uncertain, generous bands beyond `+2`, the two-sided reporting-shock
mixture, and the bloc decomposition with hard shrinkage of the measured bloc growths.

**Check on a common date.** The prior round's `+2` horizon was 2026-11-01 with median cumulative
**10,529 cases / 5,051 deaths**; this round's `+1` is the same date at **10,515 / 5,146** —
cases **−0.14%**, deaths **+1.88%**. The case path is essentially unrevised; the whole revision is
in deaths, which is where the new information is.

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen

* **Monotonicity: clean.** Zero violations in either cumulative series across all 154 observed rows.
* **Gaps.** No calendar day is missing from the last 60 rows. Only **2026-10-07** and **2026-10-08**
  carry blank cases/deaths (the rows exist with recovered and isolation). Every estimator treats an
  observed cumulative pair as a **block** total and allocates it evenly across the gap days, so no
  gap is filled with a trend line.
* **Spikes: none.** No single-day increment in the last 60 days exceeds 3× its trailing-14 median.
  The largest daily deaths figure in the anchor week is 46 against a trailing-14 median near 36.
  The 2026-07-22 outlier (+369 / +236) is 94 days before the anchor and outside every estimation
  window used (longest 28 days); it informs the `p_report_shock` mixture rather than being repaired.
* **One within-week reporting shift, carried over and handled.** The *previous* week's daily case
  increments were Mon 78 · Tue 68 · Wed 65 · Thu 71 · Fri 67 · **Sat 40 · Sun 97**. Saturday is
  normally the strongest reporting day (1.0474) and Sunday among the weakest (0.9749), so the
  weekend pair is shifted by one day; the pair total 137 matches the DOW expectation
  (1.0474 + 0.9749)/7 × 486 = **140.4**, i.e. the *weekly* total is undisturbed. **This is why the
  trailing-7 window ending at the anchor (2026-10-18 … 10-24) is excluded from the level read:**
  it contains that inflated Sunday without its depleted Saturday, and reads **509.0** against the
  Mon–Sat cohort-week scaling of **478.7**. The ~30-case gap is exactly the shift
  (97 ÷ 0.9749 = 99.5 against an expected 486/7 = 69.4).
* **Disagreement 1, recorded.** ECDC (page updated 2026-10-26) gives **9,964 / 4,851** for data up
  to 2026-10-24: the same case count as the repo, **10 deaths more**. The US CDC gives
  **9,964 / 4,841** for the same date, identical to the repo. The repo is used; the 10-death gap is
  0.2% and does not move any published figure by a unit.
* **Disagreement 2, recorded.** UKHSA week 42 states "+468 cases and +221 deaths since the week 41
  report". The deaths figure matches the repo's week to 2026-10-18 exactly (**221**); the cases
  figure is 18 below the repo's **486** (9,552 − 9,066). Since UKHSA's own endpoint totals
  (9,066 at 10-11 and 9,552 at 10-18) *do* differ by 486, this is an internal inconsistency in the
  narrative text, not a conflict in the counts. The repo is used.
* **Disagreement 3, recorded and not used.** The IRC (2026-10-21) cites WHO that **86% of Ebola
  deaths in North Kivu occur in communities**, against WHO DON622's **63.7% nationally** for
  2026-10-07…10-20. These are a province-level and a national figure over different windows; both
  can be true with Ituri's community share near 50%. The national figure is used in §7, and the
  North Kivu figure is the stated reason the death-delay mixture is **not** shifted far toward fast
  in-facility reporting even though the national ETU share rose.
* **Disagreement 4, recorded.** Health-zone denominators still differ across sources (UKHSA/WHO
  66 of 178 vs IRC 66 of 167). Only the numerator is used, and only qualitatively.

### 3.2 Weekly series (week ending Sunday), from the in-repo cumulative series

| w/e | new confirmed cases | ratio | new confirmed deaths | ratio | D/C |
|---|---|---|---|---|---|
| 2026-08-02 | 540 | — | 270 | — | 0.500 |
| 2026-08-09 | 579 | 1.072 | 304 | 1.126 | 0.525 |
| **2026-08-16** | **640** (outbreak peak) | 1.105 | **367** | 1.207 | 0.573 |
| 2026-08-23 | 563 | 0.880 | 302 | 0.823 | 0.536 |
| 2026-08-30 | 516 | 0.917 | 270 | 0.894 | 0.523 |
| 2026-09-06 | 586 | 1.136 | 276 | 1.022 | 0.471 |
| 2026-09-13 | 572 | 0.976 | 284 | 1.029 | 0.497 |
| 2026-09-20 | 475 | 0.830 | 222 | 0.782 | 0.467 |
| 2026-09-27 | **383** (trough) | 0.806 | **192** | 0.865 | 0.501 |
| 2026-10-04 | 487 | 1.272 | 224 | 1.167 | 0.460 |
| 2026-10-11 | 463 | 0.951 | 233 | 1.040 | 0.503 |
| 2026-10-18 | 486 | 1.050 | 221 | 0.948 | 0.455 |
| **2026-10-25 (6 of 7 days, DOW-scaled)** | **478.7** | **0.985** | **283.1** | **1.281** | **0.5915** |

**Cases: four flat weeks.** 487 · 463 · 486 · 478.7, mean **478.7**, sd 10.9 (2.3%). The anchor
week's level is **+25.0%** on the trough (383) and **−25.2%** on the peak (640).

**Deaths: three flat weeks then a step.** 224 · 233 · 221 · **283.1**. The 1.281 weekly ratio is
the largest since 2026-07-26 (which contained the 07-22 outlier). The D/C ratio of **0.5915** is
the highest since 2026-07-12 (0.584); the 12-week geometric mean is **0.507** and the five weeks
before the step averaged **0.477**.

### 3.3 Is the deaths step real, and will it persist?

The question this round turns on. Five readings, all computed in
`all_forecast_backtest*_2026-10-27.py`:

| reading | `+1` deaths, weekly-equivalent | what it rests on |
|---|---|---|
| naive persistence | **283.1** | the level just reported |
| AR(1) on ln(weekly deaths), β = 0.627, long run 262.6 | **275.3** | 12 weekly levels including the partial week |
| 4-estimator level blend (0.35 cohort / 0.25 last full week / 0.20 14-day / 0.20 28-day) | **251.8** | averages the step away |
| resolution decomposition: resolutions 382 → 419/week (+9.7%), death share of resolutions 0.578 → 0.666 reverting to the 12-week 0.61 | **≈ 256** | deaths + recoveries from the repo |
| D/C white noise: AR(1) on ln(D/C) including the partial week gives **β = 0.005**, long-run **0.507**, residual log-sd 0.081 → the current 0.5915 is a **1.9σ** draw with full reversion | **≈ 245** | 12 weekly ratios |

**Adopted:** a mean-reverting D/C ratio, `ρ_k = 0.500 + (0.5915 − 0.500)·0.50^k`, applied to the
case path. That gives ρ = **0.5457 / 0.5229 / 0.5114 / 0.5057** and `+1` deaths of
**483.5 × 0.5457 = 263.9** weekly-equivalent — almost exactly the mean of the five readings
(262.3). Reversion target **0.500** sits between the 12-week mean 0.507 and the pre-step five-week
mean 0.477, nudged up for the rising in-facility share; the weekly AR coefficient **0.50** means
half the step survives one week and 6% survives four.

**Why not full persistence.** No week in this outbreak has sustained D/C above 0.57 for two
consecutive weeks: 0.584 (07-12) → 0.539; 0.573 (08-16) → 0.536 → 0.523. **Why not full
reversion.** Three mechanisms argue the step is partly real and partly a permanent widening of the
death net: the suspects-in-isolation census rose **917 → 1,053** (+15%), recoveries rose
**102 → 140/week**, and WHO DON622 records the in-treatment-centre share of deaths rising from
**29% (264 of 372, previous window) to 36.3% (175 of 482)** — a larger admitted cohort resolving,
with more of it dying in care where it is certainly counted.

### 3.4 Confirmation yield, and whether the level is testing or disease

| 7 days ending | new confirmed cases | mean suspects in isolation | confirmations per isolation-day |
|---|---|---|---|
| 2026-09-20 | 475 | 902.7 | 0.0752 |
| 2026-09-27 | 383 | 840.4 | **0.0651** |
| 2026-10-04 | 487 | 841.0 | 0.0827 |
| 2026-10-11 | 463 | 953.1 | 0.0694 |
| 2026-10-18 | 486 | 917.1 | 0.0757 |
| **2026-10-25 (DOW-scaled)** | **478.7** | **1,052.8** | **0.0650** |

The census is **up 14.8%** on the week while confirmations are **flat**, so the yield has fallen
back to its late-September trough. Read with source 7's care-seeking collapse and source 8's attack
in Tshopo, the adopted interpretation is: **the net has widened (more suspects under investigation)
without finding proportionally more confirmed cases**, which is consistent with a flat true
incidence plus a wider but slower case-finding system — not with a throughput expansion driving the
reported count up. `LEVEL_LOGSD = 0.075` prices the remaining ambiguity (median level 482.5,
90% range 426–547).

### 3.5 Three-bloc decomposition

Provincial cumulative figures from sources 1 and 2, differenced, with the residual assigned to
"other" so the blocs sum to the repo's national increments exactly:

| block | Ituri | Nord-Kivu | Haut-Uélé | other | national (repo) |
|---|---|---|---|---|---|
| 2026-10-11 → 10-18 (7 d) | +265 | +173 | +32 | +16 | **486** |
| 2026-10-18 → 10-24 (6 d) | +219 | +167 | +21 | +5 | **412** |
| weekly-equivalent, anchor week | **255.5** | **194.8** | 24.5 | 5.8 | **478.7** (DOW-scaled) |
| share of the anchor week | **53.1%** | **40.5%** | 5.1% | 1.2% | 100% |
| measured weekly ratio | **0.964** | **1.126** | 0.766 | 0.36 | 0.985 |

Deaths over the same two blocks: Ituri +118 → +138 (weekly-equivalent ≈ 163), Nord-Kivu +84 → +86
(≈ 102), Haut-Uélé +15 → +13 (≈ 15). **Ituri's incident D/C went 0.445 → 0.640 while its cases
fell** — the national deaths step is mostly an Ituri phenomenon, which is why §6 raises the death
reporting rate rather than treating the step as pure noise.

**The measured bloc ratios are shrunk hard, as in every previous round.** Last round's window pair
gave Ituri +19.9%/week and North Kivu −21.7%/week; this round's gives Ituri −3.6% and North Kivu
+12.6% — the signs have flipped again. Adopted attractors, with the widest dispersions of any
round: **g_Ituri = 0.970 (sd 0.085)**, **g_NKivu = 1.055 (sd 0.100)**, **g_other = 0.970 (sd 0.130)**,
AR(1) memory 0.72. The directions (Ituri down, North Kivu up) are the only part of the provincial
signal that **three independent sources agree on** — UKHSA ("Ituri generally decreased, transmission
persisted in North Kivu"), MSF ("North Kivu ~40%, up from 24%"), and the repo-plus-INSP differencing
above — so the signs are kept and the magnitudes are not.

### 3.6 Phase-split backtest, and why the forward drift is ≈ 0

101 daily origins, estimator = 0.5·(7-day DOW-equivalent) + 0.5·(14-day), realised = the
DOW-equivalent level of each forward week:

| origin phase | cases, drift/week at k=1 | deaths, drift/week at k=1 |
|---|---|---|
| growth, ≤ 2026-08-16 (n=60) | **+12.8%** | **+19.1%** |
| decline, 08-17 … 09-27 (n=42) | **−7.8%** | **−10.0%** |
| flat, 09-28 … (n=20, heavily overlapping) | **+5.2%** | **+6.8%** |

The three bracket zero and are plainly reading the phase, not a forward rate; the "flat" set is
contaminated because its early origins sit at the 09-27 trough and the realised weeks are the
rebound. **A lag-free read is the weekly-ratio series itself** (§3.2): the last three completed
case ratios are 0.951 · 1.050 · 0.985, geometric mean **0.9945** (−0.55%/week); the last eight
average −1.8%/week; the last four +5.6%/week. **α = 0 is retained** — the measured growth rate is
not extrapolated — and the entire forward tilt comes from the bloc composition (§3.5), blended
50/50 with flat persistence.

### 3.7 Adopted current regime ĝ, Rt proxy, doubling/halving time

Seven estimators per metric, each from that metric's own weekly series (the last entry being the
DOW-scaled partial week):

| estimator | cases | deaths |
|---|---|---|
| 7-on-7 ratio | 0.9849 | **1.2810** |
| 2-week vs previous 2-week | 1.0077 | 1.0503 |
| 3-week vs previous 3-week | 1.0201 | 1.0493 |
| 4-week vs previous 4-week | 0.9872 | 0.9967 |
| post-peak average (from w/e 08-16, 10 weeks) | 0.9714 | 0.9744 |
| log-linear regression, last 4 weekly levels | 0.9997 | 1.0671 |
| log-linear regression, last 6 weekly levels | 1.0203 | 1.0491 |
| **mean — adopted ĝ** | **0.99874** | **1.06684** |

* **Cases: ĝ = 0.9987/week (−0.13%).** Daily r = −0.00018. Rt proxy at a 15.4-day generation
  interval = 0.9987^(15.4/7) = **0.9972**. Halving time 547 weeks — i.e. **flat**.
* **Deaths: ĝ = 1.0668/week (+6.7%).** Rt proxy = 1.0668^2.2 = **1.152**; doubling time
  **10.7 weeks**. The untrimmed mean is dominated by the single 1.281 ratio; dropping it gives
  1.0727, and dropping the two highest gives 1.0400 — so the growth read is real but soft.
  This ĝ is the **reference for the turning-point regimes only**; the Numbers central path does
  **not** extrapolate it (§3.3).

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-10-27_full.csv` — **16 rows** (2 metrics × 2 types × 4 horizons).

### 4.1 Construction (three passes, 120,000 published paths, seed 20261027)

1. **Level.** `L0_cases = 482.5` from four in-repo estimators with named weights:
   cohort week Mon–Sat DOW-scaled **478.7** (0.35), last complete Mon–Sun week **486.0** (0.25),
   14-day DOW-equivalent **493.0** (0.20), 28-day DOW-equivalent **474.3** (0.20):
   0.35×478.7 + 0.25×486.0 + 0.20×493.0 + 0.20×474.3 = **482.5**.
   The trailing-7 estimator (509.0) is **excluded** for the reason in §3.1.
   Each path draws a shared level factor `LogNormal(0, 0.075)`.
2. **Bloc shares.** `s_Ituri ~ N(0.531, 0.045)`, `s_other ~ N(0.064, 0.015)`, North Kivu the
   remainder, renormalised.
3. **Bloc growth.** §3.5's attractors, AR(1) memory 0.72, per-bloc innovation sds.
4. **Regime shocks**, per bloc, persistent from a uniformly chosen week: up with probability
   0.06 / **0.13** / 0.10 (mean +0.28, sd 0.14), down with 0.10 / 0.08 / 0.06 (mean −0.25,
   sd 0.12). The upward asymmetry on North Kivu is sources 6 and 8 (new hotspots weekly, attacks
   on responders, 73.3% follow-up); the slight downward tilt on Ituri is its measured decline plus
   the burial/bed scale-up there.
5. **Blend** toward flat persistence, geometric, `W_BLOC = 0.50` (§3.6).
6. **Structural model error:** a widening random walk on the national log level, week-k step sd
   = **0.105·√k**, so the cumulative log-sd grows *linearly* in weeks. Symmetric in log, hence
   median-neutral.
7. **Reporting artifacts:** **13%** of blocks get a shock — half a backlog release (×1.12–1.50),
   half a reporting gap (×0.68–0.92) — with 45% of the excess borrowed back from the next block.
8. **Deaths** = the path's reported cases level × a **mean-reverting reported death-to-case
   ratio**: per path `dc_target ~ N(0.500, 0.030)` and `φ ~ N(0.50, 0.28)` clipped to [0,1], with
   `ρ_k = dc_target + (0.5915 − dc_target)·φ^k`, times `LogNormal(0, 0.055)` per block, clipped to
   [0.25, 0.85]. **φ near 1 is the "the step is a permanent ascertainment change" state; φ near 0
   is "it was noise".** This is the single structural change from the prior round (§2.4).
9. **Observation noise:** a lognormal intensity multiplier (log-sd 0.098 cases / 0.112 deaths),
   then Poisson, giving the published non-negative integers.
10. `cumulative = anchor + cumulative sum of new` **on every path**; quantiles are read off the
    path distribution, never added.

**Three passes, and exactly what they correct.**
*Pass 1* (30,000 paths) measures the model's natural width and sets `widen`, median-neutral extra
lognormal log-sd: `widen_c` = **0.0454 / 0.1267 / 0.1909 / 0.2409** and, for deaths **over and above
the widening the cases carry into them**, `widen_d` = **0.1099 / 0.1424 / 0.1660 / 0.1931**
(computed as √(target² − pilot² − widen_c²); the previous round's formula omitted the last term and
overshot the deaths targets by ~2%). 60% of the widen *variance* is a path-level draw and 40% is
per-block (`WIDEN_RHO = 0.60`), because the extra uncertainty is mostly about the level and regime,
which do not re-draw weekly; this preserves the marginal widths and raises the cumulative ones.
*Pass 2* (50,000 paths, widening applied) sets `align`, a pure multiplicative shift so the published
median equals the documented central mechanism path: `align_c` = **1.0016 / 1.0001 / 0.9897 /
0.9767**, `align_d` = **1.0017 / 0.9906 / 0.9868 / 0.9859**. The correction is needed because the
national level is a sum of three right-skewed blocs and North Kivu's shock mixture is deliberately
upward-asymmetric, so the simulated median sits 0–2.4% above the mechanism path. **Both scalars are
computed by the script from the pilots, not typed in.**
*Pass 3* (120,000 paths) is published.

**The documented central mechanism path, with arithmetic.**
`R_k = 0.531·0.970^k + 0.405·1.055^k + 0.064·0.970^k` = **1.004425 / 1.010611 / 1.018608 /
1.028473**; blended at `W_BLOC = 0.50`, `R_k^0.5` = 1.00221 / 1.00529 / 1.00926 / 1.01414; times
`L0_cases = 482.5`:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| central weekly-equivalent cases | **483.5** | **485.0** | **487.0** | **489.3** |
| ρ (reported D/C) | 0.5457 | 0.5229 | 0.5114 | 0.5057 |
| central weekly-equivalent deaths | **263.9** | **253.6** | **249.0** | **247.4** |
| DOW exposure ÷ 7 | 1.1393 / 1.1558 | 1 | 1 | 1 |
| **central NEW cases** | **550.9** | **485.0** | **487.0** | **489.3** |
| **central NEW deaths** | **305.0** | **253.6** | **249.0** | **247.4** |

### 4.2 Published medians and the arithmetic behind them

| metric | type | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | **551** | **485** | **487** | **490** |
| cases | cumulative | **10,515** | **11,010** | **11,509** | **12,015** |
| deaths | new | **305** | **253** | **249** | **249** |
| deaths | cumulative | **5,146** | **5,406** | **5,665** | **5,925** |

* **Weekly-equivalent conversion.** 551 × 7/7.9749 = **483.6**; 305 × 7/8.0906 = **263.9**. Against
  `L0_cases` = 482.5 the case medians are **1.0024 / 1.0052 / 1.0093 / 1.0155** — **+1.6% over four
  weeks**, or +0.39%/week. Against the current deaths level 285.4 the death medians are
  **0.925 / 0.886 / 0.873 / 0.873** — **−12.8%** over four weeks.
* `+1` cumulative = 9,964 + 551 = **10,515** ✓; deaths 4,841 + 305 = **5,146** ✓. **The identity
  holds at all 19 quantiles for both metrics by construction** (cases lo90 9,964 + 398 = 10,362 ✓;
  hi90 9,964 + 769 = 10,733 ✓) — enforced and verified by the validator.
* Median cumulative at `+4` = **12,015** against 9,964 + (551 + 485 + 487 + 490) = 11,977: the
  median of the sum exceeds the sum of medians by 38 cases = **1.85% of the increment**, as it must
  for a right-skewed, positively-correlated path distribution. Deaths: 5,925 against 4,841 + 1,056
  = 5,897, **+2.58% of the increment**.
* **Sanity check on the `+1` block with no model at all.** The 8 days 2026-10-25 … 11-01 carry 1.1393
  cases-weeks of exposure. A pure "repeat the cohort week" counterfactual gives
  478.7 × 1.1393 = **545.4**; the published median is **551**, 1.0% above. For deaths, "repeat"
  gives 283.1 × 1.1558 = **327.2** against the published **305**, 6.8% below — the whole of the
  deaths revision, visible in one line.
* **Cumulative robustness.** A flat 482.5/week with no tilt gives blocks 549.6 / 482.5 / 482.5 /
  482.5 → cumulative **11,961** at `+4`, within **0.45%** of the published 12,015. The cumulative
  case forecast is insensitive to the within-window shape; only the split moves.
* **Reported death-to-case ratio of the published medians:** `+1` 0.5456, `+2` 0.5216, `+3` 0.5113,
  `+4` 0.5082, against the current 0.5915 and the 12-week mean 0.507 — monotone reversion, by
  construction. The **cumulative reported CFR** moves from 0.4858 at the anchor to **0.4931** at
  `+4`, consistent with WHO's crude CFR of 48.3%.

### 4.3 Risks to the central path, named

* **Upward.** North Kivu at 40.5% of incidence and growing (MSF: "megafire", "new hotspots weekly",
  Beni rising, Alimbongo/Kayna newly reached in an AFC/M23-controlled area); 50 of 66 health zones
  reported cases in the last 21 days; contact follow-up 79.7% nationally and **73.3% in North
  Kivu**; 4,855 contacts not seen in 24 hours; attacks on responders in 54 of 154 bulletins and a
  nurse killed in Tshopo on the anchor date itself; critical funding gaps (WHO DON622).
* **Downward.** Ituri — still 53% of incidence — is measurably declining in both of the last two
  windows and in UKHSA's qualitative read; the North Kivu movement package from 2026-10-19; the
  outbreak is ten weeks past its peak with a post-peak average of 0.971/week.
* **Ambiguous in sign.** Everything that degrades access degrades *both* transmission control and
  case ascertainment: it pushes true incidence up and reported incidence down. Priced as variance
  (bloc log-sds 0.085–0.130, the 13% two-sided reporting-shock mixture), not as a signed effect.
* **Specific to deaths.** Whether the in-facility death share keeps rising (persistent ρ) or the
  week was a resolution pulse (reverting ρ). This is `φ`, and it is the widest single driver of the
  deaths intervals.

### 4.4 Interval width, and why it grows the way it does

Implied predictive log-sd of weekly-equivalent `new` (90% range ÷ 3.28971, on the log scale),
measured on the published ensemble:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases (target) | **0.200** (0.200) | **0.288** (0.290) | **0.382** (0.380) | **0.470** (0.470) |
| deaths (target) | **0.252** (0.250) | **0.342** (0.340) | **0.431** (0.430) | **0.522** (0.520) |

**The targets are set, not emergent.** At `+1` the cases target 0.200 comes from the three realised
`+1` log errors (0.085, 0.142, 0.013; RMS 0.098) inflated roughly 2× because three observations
cannot pin a predictive sd and because the `+1` block this round is an 8-day bridge rather than a
clean week. The deaths target 0.250 adds the two-state question in quadrature (§2.4 change 2). From
`+2` onward both grow **linearly in the number of weeks** (≈ +0.090/week for both), because
forecast calibration degrades roughly linearly rather than as √horizon and because the structural
uncertainty here is about *which bloc drives the curve* — a question that does not resolve by
averaging.

The `+4` 90% interval for new cases is **[226, 1,062]** around 490, a factor of 4.7; for deaths
**[105, 585]** around 249, a factor of 5.6. That is wide and it should be: a month out, with the
two largest blocs measured moving in opposite directions in consecutive windows and the deaths
series having just stepped 28% in one week, nothing narrower is honest.

**Cumulative intervals widen far less in relative terms** because the anchor dominates: the `+4`
cumulative 90% range is **11,326–13,182** for cases (−5.7% / +9.7% around 12,015) and
**5,515–6,638** for deaths (−6.9% / +12.0% around 5,925).

### 4.5 Ascertainment and intervention assumptions

**These are forecasts of *reported confirmed* counts, and ascertainment is assumed stable in
expectation over 2026-10-25 … 11-22**, with deliberately two-sided uncertainty around that.
Reasons to expect a **rise**: the suspects-in-isolation census is at an outbreak high (1,053);
four Ebola treatment centres now in Butembo; the in-treatment-centre share of deaths rose 29% → 36%;
a ring-vaccination trial brings extra contact engagement in Bunia. Reasons to expect a **fall**:
contact follow-up stuck at 79.7% against a 95% target and 73.3% in North Kivu; 4,855 contacts not
seen in 24 hours; attacks on responders, including a nurse killed in Tshopo on the anchor date;
85% of surveyed residents in Butembo say mistrust would stop them seeking care; 34% of confirmed
patients treated in non-specialised facilities; seasonal flooding disrupting routine monitoring.
The two are priced against each other through the 13% two-sided reporting-shock mixture; **no net
trend is imposed.** The one place ascertainment is *not* assumed flat is the reported D/C ratio,
where the model explicitly carries a state in which the death net has permanently widened (§4.1
step 8) — and §6 raises the death reporting rate accordingly.

**Intervention effects assessed, not assumed.**
*Pharmaceutical — assessed as present but immaterial inside the window.* The Tumaini Phase 2/3
adaptive platform trial dosed its first participant **on 2026-10-23 in Bunia**, four days before the
forecast date. It is a **ring-vaccination** design around high-risk contacts, the first candidate
(Ervebo) has not been shown to protect against Bundibugyo virus, planned enrolment is in the low
thousands against ~480 confirmed cases a week nationally, and any protective effect must pass
through an enrolment ramp, an immunity lag, an ~8.5-day incubation and an ~12-day onset-to-report
delay before it can touch the *reported* curve. **Median effect on all 16 published numbers: zero.**
It is one reason the lower tail is left generous rather than trimmed.
*Non-pharmaceutical — yes, and partially inside the window.* North Kivu's 2026-10-19 package is
real but was announced for one week, is of the same family already imposed in Ituri, and is
separated from the reported curve by ~20 days of incubation plus reporting delay, so its earliest
visible effect is around `+2`/`+3`; it is priced only through `g_NKivu = 1.055` (a hard shrink from
the measured +12.6%) and not as a step change. Movement restrictions also *reduce case-finding*,
which is a second reason not to treat them as an unambiguous downward force on reported counts.
Uganda's 21-day quarantine for returning citizens (2026-10-25) affects §8, not §4.

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-10-27_full.csv` — **40 rows** (2 metrics × 5 events × 4 horizons).

### 5.1 Current dynamics of *new* reported counts (each metric from its own series)

* **New confirmed cases — flat for five weeks.** Weekly Sunday levels 640 (peak, 08-16) → 563 →
  516 → 586 → 572 → 475 → **383 (trough, 09-27)** → 487 → 463 → 486 → **478.7**. The DOW-adjusted
  rolling-7 has held **464–510** since 2026-10-11. The seven estimators (§3.7) straddle 1:
  0.9849 · 1.0077 · 1.0201 · 0.9872 · 0.9714 · 0.9997 · 1.0203. **Adopted ĝ = 0.99874/week
  (−0.13%), daily r = −0.00018, Rt proxy 0.997, halving time 547 weeks** — flat. Composition:
  Ituri ≈ 256/wk and falling, North Kivu ≈ 195/wk and rising, other ≈ 30/wk.
* **New confirmed deaths — three flat weeks then a 28% step.** Weekly levels 367 (peak, 08-16) →
  302 → 270 → 276 → 284 → 222 → **192 (trough, 09-27)** → 224 → 233 → 221 → **283.1**. The
  DOW-adjusted rolling-7 ran 221 at 10-18 and **280 at the anchor**. Estimators: 1.2810 · 1.0503 ·
  1.0493 · 0.9967 · 0.9744 · 1.0671 · 1.0491. **Adopted ĝ = 1.06684/week (+6.7%), Rt proxy 1.152,
  doubling time 10.7 weeks.** The reported D/C ratio moved from 0.455 to 0.5915 in one week, so
  deaths are **not** simply tracking cases this round; §3.3 is the whole substance of the deaths
  regime read.

The two current regimes therefore differ for the first time in this forecast series: **cases flat,
deaths growing.** The regimes are assessed against that, and only against that.

### 5.2 Operationalisation — and the one methodological change

For each path and horizon k: `W_k = new_k × 7 / dowsum_k` (the weekly-equivalent level —
**not** the identity at `+1` this round, where the divisor is 7.9749 for cases and 8.0906 for
deaths), `c_k = ln(W_k / L₀)` the **net endpoint** change against the adopted current level, and
`m_k = k · ln ĝ` the current-regime projection. Constants: `P = ln 1.075 = 0.07232` (the
"net near-zero change" half-width), `b = 0.090`/week (the margin that makes a rate "materially
different"), `u = 0.040` (the fixed tolerance on the other side of the current regime).

Reference levels: **L₀_cases = 482.5** (§4.1 step 1) and **L₀_deaths = 482.5 × 0.5915 = 285.4** —
the model's own "now" for deaths, since deaths are built as cases × ratio. It reproduces the
directly measured cohort-week level **283.1** to within 0.8%. (The four-estimator deaths blend,
251.8, averages the step away and is **not** used here; using it would make the regime reference
disagree with the level the Numbers path starts from.)

**Branch A — ĝ ≤ 1 (used for cases). Exactly the 2026-10-20 rule, unchanged:**

| regime | rule on `c_k` |
|---|---|
| `reacceleration` | `c_k > P` |
| `peak_decline` | not reaccel. and `c_k ≤ m_k − b·k` |
| `continued_trend` | not reaccel., not peak, and `c_k ≤ min(m_k + u, P)` |
| `plateau` | everything else |

**Branch B — ĝ > 1 (used for deaths). Its exact mirror, new this round:**

| regime | rule on `c_k` |
|---|---|
| `peak_decline` | `c_k < −P` |
| `reacceleration` | not peak and `c_k ≥ m_k + b·k` |
| `continued_trend` | not peak, not reaccel., and `c_k ≥ max(m_k − u, −P)` |
| `plateau` | everything else |

**Why the mirror is needed.** With ĝ_deaths = 1.0668, branch A gives `m_1 + u = 0.1047 > P`, so the
`continued_trend` upper bar is clipped to `P` and the `plateau` band between them becomes **empty**:
the rule would be forced to call a path that simply continues the current +6.7%/week growth
"reacceleration". Branch B keeps all four regimes non-degenerate for any ĝ, reads correctly
("peaked and declined" = ended net down >7.5%; "reaccelerated" = grew materially faster than now;
"plateau" = the growth stopped without a big net fall), and reduces to branch A under reflection.
**The branch is chosen by the sign of ln ĝ, which is a knife edge at ĝ = 1.** ĝ_cases = 0.99874 sits
0.13% below it; under branch B the cases `+1` thresholds would be 448.9 / 463.0 / 527.4 against
branch A's 440.4 / 501.5 / 518.7 — close at `+1`, materially different at `+4` (448.9 vs 334.9 for
the peak bar). The branch is chosen, stated, and the sensitivity recorded rather than smoothed.

**Thresholds, expressed directly as counts on the published `new` scale** (so they can be read
straight off the Numbers CSV, including the 8-day `+1` block):

| metric | | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | `peak_decline` if new ≤ | **502** | **402** | **367** | **335** |
| cases | `continued_trend` if new ≤ | **571** | **501** | **500** | **500** |
| cases | `plateau` / `reacceleration` boundary | **591** | **519** | **519** | **519** |
| deaths | `peak_decline` if new < | **307** | **265** | **265** | **265** |
| deaths | `plateau` / `continued_trend` boundary | **338** | **312** | **333** | **355** |
| deaths | `continued_trend` / `reacceleration` boundary | **385** | **389** | **454** | **530** |

### 5.3 Published probabilities, and how each follows from the Numbers distribution

Every probability is the **weight of Numbers paths falling in that regime** — the same 120,000
paths, classified one by one. No path is classified from the median.

| metric | horizon | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | 0.26 | **0.74** | 0.07 | 0.31 | **0.36** |
| cases | +2 | 0.29 | 0.71 | 0.05 | 0.26 | **0.40** |
| cases | +3 | 0.30 | 0.70 | 0.04 | 0.23 | **0.43** |
| cases | +4 | 0.31 | 0.69 | 0.03 | 0.21 | **0.45** |
| deaths | +1 | 0.16 | **0.84** | 0.15 | **0.52** | 0.17 |
| deaths | +2 | 0.16 | 0.84 | 0.18 | **0.56** | 0.10 |
| deaths | +3 | 0.17 | 0.83 | 0.19 | **0.56** | 0.08 |
| deaths | +4 | 0.17 | 0.83 | 0.21 | **0.55** | 0.07 |

*(Values are path fractions rounded to 2 dp, with the largest regime absorbing the ≤0.01 rounding
residual so the four sum to exactly 1 and `any_substantial_change` = plateau + peak_decline +
reacceleration exactly.)*

**Worked trace for cases at `+1`, readable straight off the Numbers CSV.** L₀ = 482.5, exposure
factor 1.1393, ĝ = 0.99874 so `m_1 = −0.00126`.
* `peak_decline` needs `c₁ ≤ −0.00126 − 0.090 = −0.09126`, i.e. W₁ ≤ 440.4, i.e.
  **new₁ ≤ 501.7**. The CSV has lo40 = 498 (30th pct) and lo30 = 511 (35th), so
  F(501.7) ≈ 0.300 + 0.05×(501.7−498)/(511−498) = **0.314** → published **0.31** ✓.
* `continued_trend` needs `c₁ ≤ min(−0.00126 + 0.040, 0.07232) = 0.03874`, W₁ ≤ 501.5,
  **new₁ ≤ 571.3**. The CSV has hi10 = 564 (55th) and hi20 = 578 (60th), so F ≈ 0.576, and
  P ≈ 0.576 − 0.314 = **0.262** → published **0.26** ✓.
* `plateau` needs `new₁ ≤ 482.5 × 1.075 × 1.1393 = 590.9`; hi30 = 593 (65th), hi20 = 578 (60th),
  so F ≈ 0.646 and P ≈ 0.646 − 0.576 = **0.070** → published **0.07** ✓.
* `reacceleration` = 1 − 0.646 = **0.354** → published **0.36** (to Monte-Carlo and rounding) ✓.

**Worked trace for deaths at `+1`.** L₀ = 285.4, exposure factor 1.1558, ĝ = 1.06684 so
`m_1 = 0.06470`; branch B.
* `peak_decline` needs `c₁ < −0.07232`, W₁ < 265.4, **new₁ < 306.8**. The CSV has median = 305
  (50th) and hi10 = 314 (55th), so F(306.8) ≈ 0.50 + 0.05×(306.8−305)/(314−305) = **0.510** →
  published **0.52** ✓.
* `plateau`'s upper bar is `c₁ = m_1 − u = 0.02470`, W₁ = 292.5, **new₁ = 338.1**; F ≈ 0.663, so
  plateau ≈ 0.663 − 0.510 = **0.153** → published **0.15** ✓.
* `continued_trend`'s upper bar is `c₁ = m_1 + b = 0.15470`, W₁ = 333.1, **new₁ = 385.0**;
  F ≈ 0.826, so continued ≈ 0.826 − 0.663 = **0.163** → published **0.16** ✓.
* `reacceleration` = 1 − 0.826 = **0.174** → published **0.17** ✓.

`all_forecast_validate_2026-10-27.py` re-derives **all 32** of these boundary probabilities from the
published Numbers quantiles by linear interpolation and requires each within 0.05 of the published
value; **all 32 pass, largest gap 0.010**.

### 5.4 Why the shape is what it is

* **Cases look like last round, and should.** `continued_trend` rises 0.26 → 0.31 because the
  `peak_decline` boundary is defined on the *average* rate to the endpoint: sustaining ≤ −9.1%/week
  for four weeks is much harder than for one, so paths migrate out of `peak_decline` (0.31 → 0.21).
  `plateau` is small and falls (0.07 → 0.03) — **when the curve is already flat, a plateau is not a
  change**, and the band between "the current regime continues" (500) and "+7.5%" (519) is only 4%
  wide against a predictive log-sd growing from 0.20 to 0.47. `reacceleration` rises 0.36 → 0.45
  because it is a *fixed* level bar against a distribution whose spread more than doubles while its
  median moves +1.6%, and because North Kivu's upward-asymmetric shocks act late. It is modal at
  every cases cell — the honest reading of a flat curve with a wide band and a growing bloc.
* **Deaths are the opposite shape, and that is the point.** `peak_decline` is modal at **0.52–0.56**
  because the regime reference is the single highest deaths week of the last twelve (285.4) and the
  Numbers distribution says that week mean-reverts: the median lands 7.5–12.8% below it, right at
  and then below the fixed −7.5% bar. `reacceleration` **falls** 0.17 → 0.07 — the one clearly
  non-monotone series in the file — because under branch B the reaccel bar grows as
  `ĝ^k · e^{0.090k}`, reaching 530/week at `+4`: sustaining +15.7%/week for a month from an already
  elevated base is genuinely unlikely. `plateau` rises 0.15 → 0.21: as the horizon lengthens, more
  of the distribution lands in "the growth stopped but deaths did not fall far".
* **The `+1` deaths split is a knife edge, and it is reported as one.** The published median of 305
  new deaths sits **0.6% below** the `peak_decline` threshold of 306.8, so `peak_decline` at `+1` is
  0.52 almost by arithmetic. That is not a defect; it is the exact statement of this round's central
  judgment — the deaths step reverts by about the amount that defines a turn.
* **Probabilities are point-in-time, not cumulative, and need not be monotone**; deaths
  `reacceleration` and `peak_decline` both demonstrate that.
* **Reporting artifacts can change the regime, and they do.** The 13% two-sided shock mixture moves
  roughly 2–3 points of probability into `plateau`/`reacceleration` at `+1` for cases: a backlog
  release of ×1.12–1.50 on a 482-case week clears the +7.5% bar on its own. With a responder killed
  in Tshopo on the anchor date, team access contested in 54 of 154 bulletins and seasonal flooding
  disrupting monitoring, this is a live mechanism, and it cuts both ways — which is why the mixture
  is two-sided.

---

## 6. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-10-24)

`forecasts/all/underreporting/2026-10-27_full.csv` — **6 rows** (3 quantities × 2 metrics).

### 6.1 The quantity

The share of **true** cases (by symptom onset) and **true** deaths (by date of death) occurring up
to 2026-10-24 that is **never** reported as confirmed. Reports that are merely pending are *not*
underreporting — they belong to §7. There are no horizons.

### 6.2 Signals triangulated

| signal | reading (with source) | direction |
|---|---|---|
| **Care-seeking barrier — NEW and the largest single move** | IRC, Butembo, 2026-10-21: **85% of 80 surveyed say mistrust of responders would keep them from seeking care**; half say trust has declined; burials the largest source of tension (45%). Targeted, not representative. | **strongly down (cases)** |
| **Explicit undercount statement — NEW** | IRC: cases are **"likely undercounted because insecurity and seasonal flooding have disrupted routine monitoring"** | down |
| **Attacks on responders — NEW and quantified** | a nurse **killed** and a health worker severely injured in **Bafwasende, Tshopo, 2026-10-24** (WHO via Al Jazeera 2026-10-26); team members held captive or threatened; INSP: **54 of 154 bulletins report attacks on teams** | **down** |
| **Contact follow-up coverage** | **79.7% of 30,130 contacts seen in 24 h** against a 95% target, **Nord-Kivu 73.3%** (WHO DON622, 2026-10-23); **4,855 contacts not seen in 24 h** (INSP). Effectively flat on last round's 80%, but now with the province carrying 40% of incidence at 73% | neutral-to-down |
| **A second documented missed chain — NEW** | **Nigeria**, confirmed 2026-10-20: onset 2026-10-07 after flying from Uganda on 10-03, admitted 10-11, confirmed 10-20 — undetected at every border crossed. Kenya's chain (9 cases, 2 deaths) began the same way. **Two undetected exportations in three weeks.** | **down** |
| **Geographic breadth** | **50 of 66 health zones reported new cases in the last 21 days**; eight provinces; Alimbongo/Kayna in an AFC/M23-controlled area first reached by a mobile team on 2026-10-06 | down |
| **Confirmation yield per isolation-day** | fell **0.0757 → 0.0650** while the census rose 917 → 1,053: a wider net finding proportionally less | ambiguous; read as a wider net, mildly **up** for ascertainment |
| **Community-death share** | **307 of 482 (63.7%)** of deaths in 2026-10-07…10-20 occurred in communities, against **71%** in the previous DON window — i.e. the **in-treatment-centre share rose 29% → 36.3%** | **up for deaths** |
| **The deaths step itself** | reported deaths +28% in a week while cases were flat, with **Ituri's incident D/C moving 0.445 → 0.640** — direct evidence that the post-mortem and in-facility death net widened | **up for deaths** |
| **Detection capacity** | four treatment centres now in Butembo (two newly opened); scale-up across all response pillars (WHO DON622) — but **34% of confirmed patients still treated in non-specialised facilities** (MSF, as of 2026-09-28) and critical funding gaps | mixed |
| **Observed vs expected CFR** | reported cumulative CFR 4,841/9,964 = **0.4858** (WHO's crude 48.3%) against a BDBV historical band of 0.30–0.50 | pins the *ratio* r_C/r_D, not the level |
| **External calibration** | Dalziel 2018: 0.27–0.68 early, ≥0.83 by month ~10; this outbreak is ~5.5 months from declaration | anchors the level band |
| **Suspected cases never tested** | **could not be assessed** — `national_cumulative_suspected_cases` ends 2026-08-04 and `..._under_investigation` 2026-07-11 | — |
| **Serosurvey / capture–recapture / burial-registry comparison** | **could not be assessed** — none available in-repo or publicly at the cutoff | — |
| **Province-specific reporting rates** | **could not be assessed** — no provincial denominator of suspected cases or deaths is published. The IRC's "86% of North Kivu deaths occur in communities" is suggestive but undated and single-sourced | — |

### 6.3 One distribution, three monotone transforms

The case reporting rate is a logit-normal, `r_C = expit(logit(0.610) + 0.610·z)` with z ~ N(0,1);
the death reporting rate is the **comonotone** transform
`r_D = expit(logit(0.610) + 0.610·z + δ)` with `δ ~ N(0.603, 0.285)` — the *same* z, so the two are
coupled, and δ carries the evidence that deaths are better ascertained than cases
(δ_median = logit(0.741) − logit(0.610) = 1.0506 − 0.4473 = 0.603). `underreporting_rate = 1 − r`
and `underreporting_factor = 1/r` are monotone **decreasing** transforms of the same draw, so
medians map to medians and the interval bounds swap sides. 400,000 draws.

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.364 | 0.509 | **0.610** | 0.703 | 0.810 |
| cases | underreporting_rate | 0.190 | 0.297 | **0.390** | 0.491 | 0.636 |
| cases | underreporting_factor | 1.23 | 1.42 | **1.64** | 1.96 | 2.75 |
| deaths | reporting_rate | 0.485 | 0.645 | **0.741** | 0.818 | 0.896 |
| deaths | underreporting_rate | 0.104 | 0.182 | **0.259** | 0.355 | 0.515 |
| deaths | underreporting_factor | 1.12 | 1.22 | **1.35** | 1.55 | 2.06 |

Transform checks: 1 − 0.810 = 0.190 ✓; 1 − 0.364 = 0.636 ✓; 1/0.810 = 1.235 → 1.23 ✓;
1/0.364 = 2.747 → 2.75 ✓; 1/0.610 = 1.639 → 1.64 ✓; deaths 1 − 0.896 = 0.104 ✓, 1 − 0.485 = 0.515 ✓,
1/0.485 = 2.062 → 2.06 ✓, 1/0.741 = 1.349 → 1.35 ✓. (The published factor uses the unrounded
percentile, so a check against the 3-dp rate can differ by ≤0.01 in the last place; the validator
allows exactly that and all 114 transform checks pass.)

**Internal consistency on the level.** `r_C/r_D = 0.610/0.741 = 0.8232`, so the implied **true** CFR
is 0.4858 × 0.8232 = **0.400** on the cumulative reported CFR and 0.4955 × 0.8232 = **0.408** on the
trailing 28 days — both inside the BDBV historical **0.30–0.50** band. (On the single anchor week it
is 0.5915 × 0.8232 = 0.487, at the very top of the band; that is another way of saying the anchor
week's D/C is an outlier, which is exactly what §3.3 assumes.) Equivalently the medians imply true
incidence at the anchor of **482.5/0.610 = 791 cases/week** and **285.4/0.741 = 385 deaths/week**.

**Movement from the prior.** Cases **0.620 → 0.610**; deaths **0.732 → 0.741**. The two move in
*opposite* directions for the first time, and for specific reasons. Cases down: a second undetected
exportation (Nigeria) three weeks after the first (Kenya), the IRC's 85% care-seeking barrier and
explicit undercount statement, a responder killed on the anchor date, and follow-up stuck at 79.7%
with North Kivu at 73.3% while North Kivu grew to 40% of incidence. Deaths up: the in-treatment-centre
share of deaths rose from 29% to 36.3%, and the reported deaths themselves stepped up 28% in a week
with Ituri's incident D/C going 0.445 → 0.640 — a widening of the death net that is visible directly
in the series. Both moves are deliberately small (±1 point): none of the signals is quantified
against a denominator.

---

## 7. Deliverable 3.5 — Late reporting (cohort week 2026-10-19 … 2026-10-25)

`forecasts/all/future_underreporting/2026-10-27_full.csv` — **18 rows** (9 per metric).

### 7.1 The quantity and the construction

The cohort is cases **by symptom onset** and deaths **by date of death** in **2026-10-19 … 10-25**,
restricted to those that **will eventually be reported as confirmed** (so the delay CDF integrates
to 1; never-reported events live in §6). `current_week_ending` = **2026-10-25**, one day *after*
`anchor_date` = 2026-10-24 — the first round in this series where they differ, because the anchor is
a Saturday. Cohort days carry ages 6 … 0 at 2026-10-25, weighted by each metric's own trend
(−0.018%/day for cases from ĝ = 0.99874, +0.92%/day for deaths from ĝ = 1.06684), giving mean cohort
ages of **3.00 days** (cases) and **2.96 days** (deaths).

Delay distributions are three-component gamma mixtures built from the evidence:

**Cases (onset → confirmed report), mean 12.41 days:**

| weight | mean | sd | what it is |
|---|---|---|---|
| **0.59** | **7.5 d** | 4.2 | live case-finding: onset → alert → sample → sitrep. Weight **raised** from 0.57 and mean raised from 7.4, because the in-facility share of resolution rose while access deteriorated — more of the pipeline runs through care, but slower |
| **0.32** | 12.3 d | 5.5 | detection at or after death: onset → death (~9.3 d) + ~3 d to confirm and publish. Weight **cut** from 0.35: 48.6% of confirmed cases die and 63.7% of deaths are community deaths (down from 71%), so ≈ 0.486 × 0.637 = **31%** of confirmed cases are plausibly first detected at or after death |
| **0.09** | 45 d | 30 | retrospective case-finding and reconciliation in newly affected and access-constrained zones. **Raised** from 0.08: 50 of 66 zones active, a responder killed in Tshopo, flooding disrupting routine monitoring |

**Deaths (date of death → confirmed-death report), mean 5.55 days:**

| weight | mean | sd | what it is |
|---|---|---|---|
| **0.34** | 2.0 d | 1.3 | death in a treatment centre of an already-confirmed case. **Raised** from 0.30 on WHO DON622's **175 of 482 = 36.3%** in treatment centres |
| **0.62** | 5.6 d | 3.4 | community death requiring post-mortem confirmation (**307 of 482 = 63.7%**) |
| 0.04 | 35 d | 25 | retrospective reconciliation |

The ETU/community split is set at **0.34 / 0.62** rather than the national 0.363 / 0.637, because
North Kivu — now 40.5% of incidence and growing — is reported at **86% community deaths** (§3.1
disagreement 3), so the national split will drift back toward community as North Kivu's weight rises
inside the window. **This is the direct §3.3 link: the faster, better-captured death pipeline is why
reported deaths stepped up, and it is priced here and in §6 at the same time.**

**Cross-check against the surveillance benchmark** (50% of reports by ~6 days, 90% by ~13): the case
mixture reaches 50% at day **8.8** and 90% at day **20.9**; deaths at **3.6** and **10.0**. Slower
than the European reference for cases — the expected direction for a rural, access-constrained,
partly post-mortem detection system — and this round slightly **faster for deaths** than last round
(3.8 / 10.2), which is the ETU-share rise showing up where it should.

**Uncertainty:** a shared lognormal factor on all component scales (log-sd 0.22), a per-component
factor (log-sd 0.12), and a Dirichlet (concentration 50) on the mixture weights. **120,000
scenarios.** On **every scenario** the identities hold exactly — the script records a maximum
absolute error of **2.2 × 10⁻¹⁶**, machine epsilon:

&nbsp;&nbsp;&nbsp;&nbsp;`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j`,

because all three are computed from the same mixture survival function
`still_+k = Σ_a w_a Σ_j w_j (1 − F_j(age_a + 7k))`. Quantiles are then taken across scenarios, so
the identities hold only approximately for the **medians**, while at every quantile level
`still_unreported` is non-increasing in k and ≤ `unreported_this_week` (enforced and verified at all
19 levels).

### 7.2 Published medians

| metric | unreported_this_week | late +1 | late +2 | late +3 | late +4 | still +1 | still +2 | still +3 | still +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.894** | 0.455 | 0.267 | 0.080 | 0.024 | 0.436 | 0.164 | 0.082 | **0.056** |
| deaths | **0.618** | 0.493 | 0.079 | 0.013 | 0.005 | 0.117 | 0.035 | 0.021 | **0.015** |

Median identity check: cases 0.455 + 0.267 + 0.080 + 0.024 + 0.056 = **0.882** against 0.894
(1.2 pp apart); deaths 0.493 + 0.079 + 0.013 + 0.005 + 0.015 = **0.605** against 0.618 (1.3 pp).
Both gaps are the expected difference between medians-of-sums and sums-of-medians and are far
smaller than the quantile spreads.

### 7.3 Reading, and the signals that could not be assessed

* **Right-truncation is large for cases and moderate for deaths.** 89.4% of the cases with onset in
  the cohort week have not yet been confirmed; 61.8% of its deaths. The difference is structural:
  the case cohort's clock starts at *symptom onset* and must run through care-seeking, alerting and
  confirmation, whereas the death cohort's clock starts at *death*, by which point 34% of events
  belong to already-confirmed cases in care and need only to be recorded.
* **Delay shape: fast catch-up with a persistent tail.** 45.5% of the case cohort's eventual reports
  arrive in the first following week and a further 26.7% in the second; **5.6% arrives after four
  weeks** (up from 5.0% last round — the retrospective component was raised on the Tshopo attack and
  the flooding).
* **Metric difference, stated explicitly:** deaths backfill about **3.7× faster** than cases at `+1`
  (still_+1 0.117 vs 0.436), and the gap persists at every quantile. It widened slightly from last
  round's 3.6× because the in-facility death share rose.
* **Could not be assessed:** (i) the *trend* in the delay distribution — no line list with onset
  dates exists in the repo, and the confirmation-yield series confounds delay with ascertainment;
  (ii) any direct onset-to-report distribution for this outbreak — the components are assembled from
  the published onset-to-death parameter, the ETU/community death split and a generic surveillance
  benchmark; (iii) whether the deaths step of the cohort week is itself a **backlog release** of
  previously unconfirmed community deaths rather than a widened steady-state net — if it is a
  release, `unreported_this_week` for deaths is overstated here, and this is the single largest
  unresolved question in this deliverable; (iv) whether access to the North Kivu zones reached by
  mobile teams only in October will persist; (v) whether Uganda's 21-day quarantine of returning
  citizens changes DRC-side reporting at all (it should not, but it changes who presents where).

---

## 8. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-10-27_full.csv` — **80 rows** (9 neighbours + ANY_NEIGHBOUR × 2 events ×
4 horizons).

### 8.1 Hazard model

Importations into neighbour *i* follow an inhomogeneous Poisson process whose intensity is driven by
**the same DRC reported-incidence paths used in Numbers**:

&nbsp;&nbsp;&nbsp;&nbsp;`Λ_imp,i(k) = λ_U · ξ · w_i · X_k`, where `X_k` is that path's cumulative new
confirmed DRC cases through horizon k.

* `λ_U` = confirmed-importation hazard **per reported DRC case** on the Uganda corridor, the
  reference, calibrated from the repo plus two named external events. Uganda recorded new confirmed
  cases on **9 distinct report days** over the first **1,048** DRC confirmed cases (to 2026-06-21,
  Uganda's last new case) and **zero** over the following **8,916** (to the anchor 9,964). The early
  regime — no border screening, outbreak not yet characterised — is down-weighted (×0.03) rather
  than discarded. Two corridor transits that produced **no confirmed Uganda case** are each counted
  as **half an event**: the **Kenya** index case, who crossed the Uganda land border by road from
  Beni (`kenya_transit_weight = 0.5`, carried from last round), and the **Nigeria** case of
  2026-10-20, who flew out of Uganda on 2026-10-03 (`nigeria_transit_weight = 0.5`, new).
  `λ_U ~ Gamma(a, rate b)` with `a = 0.5 + 0.03×9 + 0.5 + 0.5 = 1.77` and
  `b = 8,916 + 0.03×1,048 = 8,947.4`, mean **1.978 × 10⁻⁴ per reported DRC case** — **+33% on last
  round's 1.488 × 10⁻⁴**, entirely from the Nigeria event.
  **Why Nigeria counts as half an event in either reading.** If she was infected in eastern DRC and
  transited Uganda (Uganda's Health Ministry's account), it is a DRC→Uganda corridor event that
  Uganda did not confirm — the Kenya case exactly. If she was infected in Uganda (which the Swiss
  account implies, since it denies any DRC travel), that is unrecognised transmission *inside*
  Uganda, which raises the chance of a confirmed Uganda case by more, not less. The accounts
  conflict and the exposure location is officially under investigation, so half an event is the
  conservative common ground.
  **Sensitivity, on Uganda's `+4` imported probability** (`all_forecast_trace_2026-10-27.py`, a clean
  one-parameter sweep against the published `+4` exposure distribution):
  weight **0 → 0.229 · 0.25 → 0.266 · 0.5 → 0.303 · 0.75 → 0.336 · 1.0 → 0.369**
  (the 0.5 sweep reproduces the ensemble's published **0.306** to Monte-Carlo error).
* `ξ ~ LogNormal(−½·0.35², 0.35)`, mean-preserving — a **shared** export-intensity factor.
* `w_i` = corridor weight relative to Uganda = 1.0.

**Dependence assumption for ANY_NEIGHBOUR, stated and justified.** Neighbours are *conditionally
independent given* (a) the shared DRC reported-incidence path drawn from the Numbers ensemble and
(b) the shared export-intensity factor ξ. Both are genuine common drivers — one national epidemic,
one national export environment — so the marginals are **positively dependent**, and ANY is read
directly off the joint simulation (the fraction of paths on which at least one neighbour records the
event), never from a product formula. After rounding, ANY is clamped into
`[max_i p_i, min(1, Σ_i p_i)]` of the published per-neighbour values so the stated bound holds on the
file exactly as written; **the clamp was not binding.**

### 8.2 Corridor weights, and how the DRC trajectory near each border enters

Each `w_i` combines (1) the share of **currently active** DRC transmission in provinces adjacent to
*i*, (2) movement-corridor intensity, and (3) the neighbour's ability to detect and officially
confirm a case. Current incidence shares (§3.5): **Ituri 53.1% · North Kivu 40.5% · Haut-Uélé 5.1% ·
other 1.2%**.

| neighbour | adjacent DRC provinces (share of *current* incidence) | corridor | `w_i` | Δ vs last round | `q_i` | imported by +4 |
|---|---|---|---|---|---|---|
| **Uganda** | Ituri (53.1%) **and** North Kivu (40.5%) — **93.6% of the entire active epidemic**; the Kasindi–Mpondwe axis carried the Kenya case from Beni, and Beni is the North Kivu zone MSF reports rising | 7 PoEs, **4,357 mean daily passengers**; Kamango/Busunga 1,308/d, Mutwanga/Mpondwe 1,047/d | **1.000** | — | **0.26** (was 0.32) | **0.306** |
| **South Sudan** | Ituri's Aru/Aba northern tip; **Haut-Uélé (436 cumulative, ≈ 24/wk)** including Dungu on the border | substantial informal and displacement movement; no volume data in repo | **0.255** | 0.265 → 0.255 (Haut-Uélé's share fell 6.6% → 5.1% and its weekly ratio was 0.77) | 0.57 | 0.097 |
| **Rwanda** | North Kivu (Goma–Rubavu, very high volume) and South Kivu (3 cases) | very high volume, but the North Kivu caseload is Beni/Butembo/Katwa/Alimbongo, ~250–350 km north of Goma | **0.155** | 0.140 → 0.155 (**North Kivu's share rose 32% → 40.5%**) | 0.28 | 0.062 |
| **Central African Republic** | Bas-Uélé (13), Sud-Ubangi (2) and **Nord-Ubangi (3, up from 2)** — Wapinda health zone borders CAR, and UKHSA flags cross-border concern | Zongo–Bangui is a major crossing | **0.120** | 0.115 → 0.120 | 0.55 | 0.048 |
| **Republic of the Congo** | Sud-Ubangi / Nord-Ubangi / Équateur river borders | river crossings; Kinshasa–Brazzaville via internal travel | **0.060** | — | 0.47 | 0.024 |
| **Burundi** | South Kivu (3 cases) — Uvira–Gatumba | busy crossing, negligible adjacent incidence | **0.058** | 0.056 → 0.058 | 0.45 | 0.024 |
| **Tanzania** | Lake Tanganyika ferries from South Kivu / Tanganyika | low, far from active zones | **0.035** | — | 0.34 | 0.014 |
| **Zambia** | Haut-Katanga (Kasumbalesa) — no cases | very high trade volume but ~1,500 km from the epidemic | **0.028** | — | 0.36 | 0.012 |
| **Angola** | Kongo Central / Kwango / Lualaba — no cases | far | **0.022** | — | 0.38 | 0.009 |

Each weight carries a floor of ~0.02 for long-range internal mobility (a case travelling within DRC
before crossing). The ordering preserves the published whole-outbreak importation model's relative
hazards (Uganda ≫ South Sudan ≫ Rwanda ≫ Burundi) but is flatter for Rwanda and Burundi, because
that model is calibrated on **Ituri** transmission and two-fifths of current incidence is now in
**North Kivu**.

**How §4 and §5 enter each neighbour's number.** The hazard is proportional to the *same* path's
cumulative reported incidence, so the spillover block inherits the Numbers distribution exactly: the
median cumulative DRC reported cases over the four blocks are **551 / 1,046 / 1,545 / 2,051**, which
is the Numbers CSV's median cumulative minus the anchor (10,515 − 9,964 = 551; 11,010 − 9,964 =
1,046; 11,509 − 9,964 = 1,545; 12,015 − 9,964 = 2,051) **to the unit**. **The composition points at
Uganda**: Ituri and North Kivu together are 93.6% of current incidence and they are Uganda's two
border provinces — a higher concentration than last round's 90.6%. Conversely, the `reacceleration`
mass in §5 is exactly what populates the upper tail: on paths where DRC reaccelerates, four-week
exposure exceeds 3,100 and Uganda's conditional importation probability exceeds 0.42. The flat DRC
path with a slight upward tilt raises four-week exposure from last round's 1,965 to **2,051 (+4.4%)**,
which contributes about a fifth of Uganda's rise from 0.232 to 0.306; **the other four-fifths is
λ_U**.

### 8.3 Local transmission, and what Uganda's quarantine changed

Local transmission requires an importation, then `Bernoulli(q_i)`, then a full generation: the
secondary case is confirmed at `t_import + Gamma(mean 15.4 d, sd 9.3 d) + Gamma(mean 5 d, sd 3 d)`.
This is computed exactly, not by a first-event approximation:
`Λ_loc,i(k) = λ_U ξ w_i q_i Σ_j new_j · A_{j,k}`, with `A_{j,k}` the precomputed daily convolution of
the two gammas against block j's day-of-week profile
(A = [[0.008, 0.143, 0.442, 0.709], [0, 0.005, 0.124, 0.421], [0, 0, 0.005, 0.124], [0, 0, 0, 0.005]]).
This makes `local_transmission ≤ imported_case` true by construction and puts essentially zero
probability inside the `+1` block for every neighbour.

**`q_Uganda` is cut from 0.32 to 0.26 — the lowest of any neighbour.** **Uganda announced on
2026-10-25 that citizens returning from the DRC with recent travel history will be quarantined for
21 days** (reported 2026-10-26). Twenty-one days exceeds the incubation period, so a quarantined
returnee who becomes ill is isolated before generating a detected locally-acquired case. The same
measure *raises* the chance the importation itself is confirmed in Uganda, which is already carried
by λ_U. The two effects therefore pull in opposite directions on the two events, and the file shows
it: Uganda's `imported_case` at `+4` rises to **0.306** while its `local_transmission` at `+4` falls
to **0.015** (from 0.052 last round).

The other `q_i` are unchanged. Kenya's cluster grew only 8 → 9 and stopped (last case 2026-10-20, all
135 contacts traced, no transmission outside it), and Nigeria has recorded no secondary case within
seven days of its index — but seven days is less than half a generation interval, so neither is yet
evidence against the uplift the Kenya cluster forced last round.

### 8.4 Published ANY_NEIGHBOUR and the bounds

| event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| imported_case | **0.164** | **0.274** | **0.365** | **0.439** |
| local_transmission | **0.000** | **0.001** | **0.007** | **0.019** |

Bound check at `+4` for `imported_case`: `max_i p_i = 0.306` (Uganda) ≤ **0.439** ≤
`Σ_i p_i = 0.306 + 0.097 + 0.062 + 0.048 + 0.024 + 0.024 + 0.014 + 0.012 + 0.009 = 0.596` ✓.
For `local_transmission` at `+4`: 0.015 ≤ **0.019** ≤ 0.020 ✓ (the sum nearly equals ANY because
these probabilities are small enough that the inclusion–exclusion correction is negligible).
All 20 series are non-decreasing across `+1…+4` and `local ≤ imported` at all 40 cells — checked by
the validator on the rounded, published values.

**Movement from last round.** ANY imported at `+4` **0.341 → 0.439**; Uganda **0.232 → 0.306**;
South Sudan 0.074 → 0.097; Rwanda 0.041 → 0.062; CAR 0.034 → 0.048. ANY local at `+4`
**0.058 → 0.019** — down, almost entirely from the Uganda quarantine. The headline is therefore
**importation risk up by a third, onward-transmission risk down by two thirds**: what changed is not
the epidemic's export pressure alone but the border posture that meets it.

### 8.5 Drivers I could not assess

(i) Crossing volumes for any border other than Uganda's — the repo carries PoE data only for the
seven DRC→Uganda points, so the other eight corridors are weighted on geography and qualitative
reporting alone. (ii) Screening coverage or alert-system performance in any neighbour other than
Uganda's new quarantine order — no in-repo indicator, and the Uganda dashboard has been static since
2026-07-28. (iii) The 2026 displacement picture — the repo's IDP matrices predate this outbreak;
displacement is the driver most likely to make these numbers too low. (iv) Whether North Kivu's
entry ban from Ituri was extended past 2026-10-26 and whether it **redirects** movement toward
informal routes, including cross-border ones — plausible, unmeasurable here, and it cuts against the
Rwanda weight being as low as it is. (v) Whether enforcement of Uganda's 21-day quarantine will
match its announcement — the `q_Uganda` cut assumes partial, not full, enforcement (0.26 is a cut of
19%, not to zero). (vi) Whether the Kenya or Nigeria clusters generate onward exportation to a DRC
neighbour; not modelled as a separate pulse, which if anything makes Uganda's `+1` and `+2`
conservative.

---

## 9. Cross-deliverable coherence

Every number in this section is re-derived from the **published CSVs** by
`reasoning/code/all_forecast_trace_2026-10-27.py`.

### 9.1 Numbers ↔ turning points

The regime probabilities are **not** a separate model. The same 120,000 paths that produce the
Numbers quantiles are classified one at a time by §5.2's rule, and the regime weights are the path
fractions. The validator closes the loop in the other direction: it reads the **published Numbers
quantiles** for `new`, interpolates the CDF at each regime boundary expressed on the published
`new` scale, and reproduces all **32** boundary probabilities to within **0.010**. Two worked traces
are in §5.3.

The qualitative consistency is the part that matters. The cases median is +1.6% over four weeks
against a `continued_trend` band that runs to +3.6%, so the median path sits inside
`continued_trend` at all four cases cells, with `reacceleration` modal because the band is narrow in
level terms against a log-sd that reaches 0.47. The deaths median is **−12.8%** against a
`peak_decline` bar at −7.5%, so the median path sits inside `peak_decline` at `+2…+4` and on its
boundary at `+1` — and `peak_decline` is duly 0.52–0.56. **A reader who disagrees with §3.3's
reversion assumption should disagree with both deliverables at once; they cannot move apart.**

### 9.2 Numbers ↔ underreporting

The Numbers CSV forecasts **reported confirmed** counts. Ascertainment enters it only through
*changes* in reporting over 2026-10-25 … 11-22, and **§4.5 assumes it is stable in expectation**,
with a 13% two-sided reporting-shock mixture and no net trend. §6's reporting rates are therefore a
*level* statement about the present, not a driver of the path.

The two are tied together by the **reported death-to-case relationship**, and this round that tie is
explicit. §6 gives `r_C = 0.610` and `r_D = 0.741`, a ratio of **0.8232**: deaths are better
ascertained than cases, so the *reported* CFR overstates the true one by 1/0.8232 = 1.215×.
Applying that to the published medians:

| | reported D/C | × r_C/r_D | implied true CFR |
|---|---|---|---|
| anchor week | 0.5915 | 0.8232 | 0.487 |
| trailing 28 days | 0.4955 | 0.8232 | **0.408** |
| cumulative at the anchor | 0.4858 | 0.8232 | **0.400** |
| published `+4` medians | 0.5082 | 0.8232 | **0.418** |

All but the single anchor week sit inside the BDBV historical 0.30–0.50 band, and the `+4` value
(0.418) sits between the 28-day and anchor-week readings — i.e. the Numbers path's partial reversion
of the D/C ratio lands the implied true CFR back in the middle of the plausible range rather than at
its ceiling. **That is the main quantitative reason to prefer partial reversion over persistence:
full persistence of D/C = 0.5915 would imply a true CFR of 0.487 sustained for a month, at the very
top of everything ever recorded for this virus, with no corresponding change in clinical reporting.**

Implied true weekly incidence at the anchor: **791 cases/week** and **385 deaths/week** against
reported 482.5 and 285.4.

### 9.3 Late reporting ↔ underreporting

The two partition the missing reports: §6 covers reports that **never** arrive, §7 the delay among
reports that **do**. Assuming the cohort week's ascertainment matches §6, the share of the cohort's
**true** events reported by `+k` is `r × (1 − still_unreported_+k)`:

| metric | at the cohort week | +1 | +2 | +3 | +4 | ceiling (= r) |
|---|---|---|---|---|---|---|
| cases | 0.065 | **0.344** | **0.510** | **0.560** | **0.576** | 0.610 |
| deaths | 0.283 | **0.654** | **0.715** | **0.725** | **0.730** | 0.741 |

**Plausibility.** For cases: at the moment the cohort week closes, only 6.5% of its true cases have
been confirmed; a month later 57.6%, i.e. **94% of everything that will ever be confirmed from that
week has arrived by `+4`**, and the remaining 3.4 points of the 61.0-point ceiling are the
retrospective tail. For deaths: 28.3% at the week's close, 73.0% a month later, **98.5% of the
eventual total**. Both curves are monotone, both respect their ceiling, and neither crosses it — the
arithmetic guarantee of the partition. The deaths curve rising much faster is the same structural
fact as §7.3: a death cohort's clock starts at death, by which point a third of the events are
already-confirmed cases in care.

### 9.4 Late reporting ↔ numbers

Late reports arriving inside the horizon blocks **are** part of the reported counts in 3.1, and the
two deliverables use the same backlog assumption. Under the stationary-delay reading that both
assume — a stationary reported level plus a stationary delay distribution — a cohort week's eventual
confirmed reports equal the weekly reported level, so the cohort week 2026-10-19…10-25 will
eventually yield ≈ **482 confirmed cases** and ≈ **285 confirmed deaths**. Of those, §7 says
**45.5% (220 cases)** and **49.3% (141 deaths)** arrive inside the `+1` block, and **26.7% (129
cases)** and **7.9% (23 deaths)** inside `+2`. The `+1` block simultaneously receives the tails of
earlier cohorts and the head of the 2026-10-26…11-01 cohort; stationarity makes the three streams
sum back to the level, and the published `+1` medians are exactly that level scaled by exposure:
551 × 7/7.9749 = **483.6** against L₀ = 482.5, and 305 × 7/8.0906 = **263.9** against the
ρ-adjusted deaths level.

**The one place the two are not automatically consistent is a non-stationary backlog**, and it is
handled in exactly one place: the 13% two-sided reporting-shock mixture in §4.1 step 7, whose median
effect is zero and whose upper half (×1.12–1.50) is the Numbers forecast's representation of a
release. §7's retrospective components (9% of cases at mean 45 days, 4% of deaths at mean 35 days)
are the *steady-state* version of the same thing and are already inside the stationary level.

**Reading the recent dip in light of 3.5.** There is no case dip this round — 478.7 against 486 is
1.5%, well inside noise — but there *is* a deaths step **up**, and §7 is where the mechanism lives:
the in-treatment-centre share of deaths rose 29% → 36.3%, which shortened the death delay mixture's
mean from 5.7 to 5.55 days and raised its 34% fast component. A faster delay distribution pulls
reports forward and raises the *reported* count for one or two weeks even with constant true
incidence — which is precisely the share of the deaths step that §3.3's `φ ~ N(0.50, 0.28)` lets
revert.

### 9.5 Spillover ↔ the rest

Same anchor (2026-10-24, 9,964 / 4,841), same horizons, same hotspot read. The exposure driving
every spillover probability is the **per-path** cumulative new DRC confirmed cases from the Numbers
ensemble; its medians, 551 / 1,046 / 1,545 / 2,051, equal the published Numbers cumulative medians
minus the anchor to the unit (§8.2). The link runs province by province:

* **Uganda** borders Ituri and North Kivu, which are **93.6%** of current incidence (up from 90.6%
  last round because North Kivu grew). The `reacceleration` mass in §5 (0.36–0.45 for cases) is what
  populates the upper tail of Uganda's probability; the `peak_decline` mass (0.21–0.31) is what
  populates the lower. Uganda's 0.306 at `+4` is the *expectation over that whole distribution*, not
  a reading off the median path — a median-only calculation gives 0.334.
* **Rwanda** rose 0.041 → 0.062 **because** North Kivu's share of DRC incidence rose 32% → 40.5% in
  §3.5, even though the North Kivu caseload is still 250–350 km north of Goma.
* **South Sudan** fell slightly in weight **because** Haut-Uélé, its adjacent province, had the one
  clearly declining weekly ratio in §3.5 (0.77), and rose in probability anyway because λ_U and the
  exposure both rose.
* **CAR** rose 0.034 → 0.048 **because** Nord-Ubangi — the province whose Wapinda health zone borders
  CAR — went from 2 to 3 cases and UKHSA flagged cross-border concern.
* Angola, Zambia and Tanzania move only with the national exposure, because no part of the §3.5
  decomposition is near their borders.

---

## 10. Self-check summary

`reasoning/code/all_forecast_validate_2026-10-27.py` re-reads the five published CSVs and asserts
every item below. **All checks pass.**

| check | result |
|---|---|
| headers match the specification exactly, all five files | ✓ |
| row counts 16 / 40 / 80 / 6 / 18 | ✓ |
| `forecast_date` = 2026-10-27, `anchor_date` = 2026-10-24, `country`/`source_countries` = DRC on every row | ✓ |
| `days_from_anchor` = 8/15/22/29 and `horizon_date` = 11-01/11-08/11-15/11-22 identical across numbers, turning points and spread | ✓ |
| `current_week_ending` = 2026-10-25 and `horizon_week_ending` = the four horizon dates | ✓ |
| **Numbers:** 19 quantiles ascending on all 16 rows; all non-negative integers | ✓ |
| **Numbers:** every cumulative quantile ≥ anchor and non-decreasing across +1…+4 | ✓ |
| **Numbers:** `+1` cumulative = anchor + `+1` new at all 19 quantiles, both metrics (38 checks) | ✓ |
| **Turning points:** `continued_trend + any_substantial_change = 1` and `any = plateau + peak_decline + reacceleration` at all 8 cells, exactly | ✓ |
| **Turning points:** all 32 boundary probabilities re-derived from the published Numbers quantiles, max gap **0.010** (tolerance 0.05) | ✓ |
| **Turning points:** 2 dp everywhere; deaths `reacceleration` is non-monotone, as permitted | ✓ |
| **Spillover:** 9 neighbours + ANY_NEIGHBOUR; non-decreasing across +1…+4 on all 20 series | ✓ |
| **Spillover:** `local_transmission ≤ imported_case` at all 40 cells | ✓ |
| **Spillover:** `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` at all 8 cells; 3 dp everywhere | ✓ |
| **Underreporting:** 6 rows; rates ascending and in (0,1]; `underreporting_rate` = 1 − reversed `reporting_rate` and `underreporting_factor` = 1/reversed, all 114 transform checks within rounding | ✓ |
| **Late reporting:** 18 rows; fractions in [0,1], 3 dp; `still_unreported` non-increasing in k and ≤ `unreported_this_week` at all 19 quantile levels | ✓ |
| **Late reporting:** the two identities hold on **every** scenario to 2.2 × 10⁻¹⁶; median gaps 0.012 (cases) and 0.013 (deaths) | ✓ |
| every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv` | ✓ |
| every web input carries a URL and a date, all published ≤ 2026-10-27T00:00Z | ✓ |

### What a reader should take away

The case curve has now been flat for five weeks at **480 ± 11** confirmed cases a week, and this
round forecasts it to stay there with a **+1.6%** four-week tilt that comes entirely from North Kivu
(40.5% of incidence and growing) outweighing Ituri (53.1% and falling). The deaths curve did
something different: it stepped up **28% in one week** to 283, pushing the reported death-to-case
ratio to 0.5915 against a twelve-week mean of 0.507. Three mechanisms say part of that step is real
— a 15% larger admitted cohort, recoveries up 37%, and the in-treatment-centre share of deaths up
from 29% to 36% — and the outbreak's own history says no week above 0.57 has ever had a successor
above 0.57, so the forecast reverts half of it per week and lands at **305 / 253 / 249 / 249** new
confirmed deaths. That single judgment propagates everywhere it should: it makes `peak_decline` the
modal deaths regime at **0.52–0.56**, it raises the death reporting rate to **0.741** while the case
rate falls to **0.610**, and it shortens the death-reporting delay in the late-reporting block. On
the borders, two undetected exportations in three weeks raised the Uganda corridor hazard by a third
— `imported_case` for **ANY_NEIGHBOUR** reaches **0.439** by 2026-11-22 — while Uganda's 21-day
quarantine for returning citizens cut `local_transmission` for ANY_NEIGHBOUR to **0.019**. If one
thing in this document is wrong, it is most likely the reversion speed `φ` in §3.3; everything about
deaths in all five files moves together with it, and §4.4's intervals are sized so that full
persistence (327 new deaths at `+1`) sits at the 38th percentile from the top rather than outside
the band.
