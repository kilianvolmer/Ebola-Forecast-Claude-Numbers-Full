# 2026 Bundibugyo EVD outbreak (DR Congo + Uganda) — complete forecast set

**forecast_date: 2026-08-25** · single combined pass · all five deliverables generated from ONE
shared Monte-Carlo frame (200,000 draws, seed 20260825) so that they are mutually coherent by
construction.

Scripts (in-repo, `_all_2026-08-25` labelled so they cannot collide with the concurrent
single-target agents working in the same tree):

| script | role |
|---|---|
| `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/all_forecast_evidence_all_2026-08-25.py` | reads `data/processed/` only; runs the data-quality screen and repair, builds the de-spiked weekly series and every growth / day-of-week / CFR / surveillance / truncation diagnostic quoted below |
| `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/all_forecast_full_all_2026-08-25.py` | the shared Monte-Carlo frame; writes all five CSVs |
| `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/all_forecast_validate_all_2026-08-25.py` | self-check — **2,087 checks, 0 failures** |

Outputs:

| deliverable | path |
|---|---|
| numbers | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/numbers/2026-08-25_full.csv` |
| turning points | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/turning_points/2026-08-25_full.csv` |
| spillover | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/spread/2026-08-25_full.csv` |
| underreporting | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/underreporting/2026-08-25_full.csv` |
| late reporting | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/future_underreporting/2026-08-25_full.csv` |

**Headline: the DRC epidemic has stopped growing.** The week ending 2026-08-16 is now complete and
came in at **640** confirmed cases — a real week, exactly measured — and the current week is running
**below** it on a strict like-for-like basis. Deaths have come off harder than cases. This is the
first round in which the deceleration is visible in a *clean* window, with no sitrep outage inside it
and no reliance on scaling a gappy partial week. Every deliverable moves in the same direction: the
central path flattens, `plateau` + `peak_decline` take 0.38–0.41 of the regime mass, and spillover
falls. What the round explicitly does **not** do is declare a peak: one partial week, a documented
capacity for bulk retrospective reclassification, and the literature's warning that right-truncation
biases exactly this signal downward all argue for a plateau, not a decline.

---

## 1. Sources

### 1.1 Outbreak data — in-repo only (every outbreak figure below traces to these files)

| file | content used | latest usable row |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative **confirmed** cases / confirmed deaths / recovered, plus suspects in isolation and suspects under investigation, daily (INSP-DRC sitrep series) | cases **2026-08-21: 5,458**; deaths **2026-08-22: 2,642**; recovered 2026-08-22: 1,200 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of each DRC column; which days come from the maintained per-indicator GitHub CSVs (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`, latest_date **2026-08-20**) versus which come from PDF-grid fallbacks; INSP sitrep post/PDF URLs — n°94 (08-16), n°96 (08-18), n°99 (08-21, `https://insp.cd/sitrep-n099-mvebdb-21-08-2026/`), n°100 (08-22, `https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/`) | drives the §3.1 data-quality screen and repair |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative **confirmed** cases | **2026-07-28**: 0 new, 20 cumulative; last non-zero day **2026-06-21** |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + `numerical_data_uganda_metadata.json` | Uganda response indicators; dashboard as-of date | **2026-07-28** ("Updated 28 days ago"): 20 confirmed, 2 deaths, 18 recoveries, 15 imported / 5 local, **0** active contacts under follow-up, **0** current admissions, 831 contacts listed / 821 completed 21-day follow-up, 604 alerts / 594 verified, 3,525 persons tested, 5,465 travellers screened |
| `reasoning/2026-08-18_all-forecast-full.md`, `forecasts/all/*/2026-08-18_full.csv` | **prior** (read, scored, not copied — see §2.4) | — |

**Basis of the forecast: reported *confirmed* cases and reported *confirmed* deaths.** Suspected
cases/deaths, recoveries, isolation stock and investigation stock are used only as diagnostics.
Nothing about current counts was taken from the web; web use was restricted to *how to forecast*.

### 1.2 Method & parameter sources from the web (all accessed 2026-08-25)

1. **Bundibugyo virulence & absence of countermeasures** — CEPI, *Ebola Bundibugyo*,
   https://cepi.net/ebola-bundibugyo (fetched 2026-08-25, verbatim): *"Previous Bundibugyo outbreaks
   in 2007 and 2012 have had case fatality rates of 30 percent and 50 percent respectively"*;
   *"There are no licensed vaccines for Bundibugyo virus."* (page also lists "0 Licensed vaccines or
   treatments"). → external confirmation of the brief's no-pharmaceutical-decline assumption, and the
   historical CFR band **0.30–0.50** used in §4/§6. Any flattening in this round's central path is
   therefore attributed to isolation / safe burial / contact tracing, never to a drug or vaccine.
2. **EVD epidemiological parameters** — *Ebola virus disease mathematical models and epidemiological
   parameters: a systematic review*, Lancet Infect Dis 2024,
   https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract,
   https://pubmed.ncbi.nlm.nih.gov/39127058/ (1,280 parameters, 295 models, 522 papers): serial
   interval **15.4 d (95% CI 13.2–17.5)**, incubation **8.5 d (7.7–9.2)**, symptom-onset-to-death
   **9.3 d (8.5–10.1)**, symptom-onset-to-recovery 13.0 d (10.4–15.7). Used for (a) the
   Wallinga–Lipsitch Rt proxy, (b) the case→death lag in §4, (c) the one-generation shift in the
   local-transmission kernel in §8. The review also flags the gap this outbreak sits in: most
   parameters come from *Zaire* ebolavirus in West Africa, which is why the bands here are wide.
3. **Generation-time SD** — WHO Ebola Response Team, *NEJM* 2014,
   https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 : West Africa mean generation time 15.3 ± 9.3 d;
   outcome-based CFR benchmark **70.8% (95% CI 69–73)** among cases with a definitive outcome.
4. **Short-term EVD forecasting model choice** — RAPIDD Ebola forecasting challenge synthesis,
   *Epidemics*, https://www.sciencedirect.com/science/article/pii/S1755436517301275 /
   https://pubmed.ncbi.nlm.nih.gov/28958414/ / https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5927600/
   (re-confirmed via search index 2026-08-25 — direct fetch 403): *"the top performing models for
   short-term weekly incidence were reactive models with few parameters, fitted to a short and recent
   part of the outbreak"*; *"ensemble predictions based on a Bayesian average of the 8 participating
   models outperformed any individual model and did substantially better than a null auto-regressive
   model"*; *"There was no relationship between model complexity and prediction accuracy"*. →
   justifies (a) the deliberately simple AR(1)-on-log-growth reactive model, (b) the *ensemble* of
   trailing-window growth estimates in §3.4, (c) the wide bands.
5. **Sub-exponential growth / deceleration parameter** — Viboud, Simonsen & Chowell, *A generalized-
   growth model to characterize the early ascending phase of infectious disease outbreaks*,
   Epidemics 2016, https://arxiv.org/abs/1512.01389 (fetched 2026-08-25, verbatim): profiles range
   *"from very slow growth (p=0.14 for the Ebola outbreak in Bomi, Liberia (2014)) to near
   exponential (p>0.9"*; West African Ebola districts *"mean p=0.59, range: 0.14–0.97"*; the
   mechanisms offered are *"heterogeneity in contact structures or risk groups, reactive behavior
   changes, or the early onset of interventions strategies"*. → the warrant for a *damped* forward
   path (the drift `m` in §4), and specifically for reading the measured ĝ = 1.0278 as an
   over-estimate of forward growth rather than a floor.
6. **EVD epidemics alternate between growth, oscillation and decline — mid-outbreak resurgence after
   an apparent turn is normal** — *Multi-model forecasts of the ongoing Ebola epidemic in the
   Democratic Republic of Congo, March–October 2019*, J R Soc Interface,
   https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/ (fetched 2026-08-25, verbatim): the 2019 DRC
   resurgence decomposes into *"incline"* (11 Mar–1 Apr), *"oscillating I"* (8 Apr–10 Jun),
   *"oscillating II"* (17 Jun–22 Jul) where *"the trajectory continues on a sustained oscillating
   pattern"*, and *"decline"* (29 Jul–23 Sep); *"multiple Ebola resurgences associated with these
   instabilities have resulted in a multimodal incidence pattern"*; *"none of the models employed
   here would have anticipated the 2019 disease resurgence"*; *"The multi-model approach yields the
   most reliable forecasts on average for this application"*; *"longer term predictions may not be
   feasible, short-term predictions like those presented assist public health workers"*. → **this is
   the methodological warrant for not converting this round's flattening into a declining median**:
   an oscillating phase that looks like a turn and then resumes is a documented EVD pattern, and it
   is why §5 keeps 0.24–0.26 on `reacceleration` even while the data flatten.
7. **Right-truncation biases exactly the signal this round is reading, and biases it *downward*** —
   *Increasing situational awareness through nowcasting of the reproduction number*, Frontiers in
   Public Health 2024, https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2024.1430920/full
   (fetched 2026-08-25): the surveillance system studied took *"about 6 days (median over the study
   period; 95% quantile: 5–8 days) from symptom onset to record at least 50% of all cases, and about
   13 days (95% quantile: 7–17 days) to record at least 90%"*; *"right-truncation of incidence
   curves"* means recent dates are incomplete so estimates from unadjusted data are *"falsely low"*
   and *"The net estimate systematically underestimated the reference value"*; without nowcasting,
   *"detection lags"* for identifying sustained epidemic growth *"ranged between 13 and 30 days"*,
   and accuracy *"degraded rapidly"* at shorter lags — i.e. **data inside the most recent ~2 weeks
   should be treated as substantially unreliable for a turning-point call.** → the single most
   important caution on this round's headline, and the reason the median path is flat rather than
   declining. It also supplies the delay *shape* benchmark (50% by ~6 d, 90% by ~13 d) used in §7.
8. **Right-truncation / nowcasting formalism** — *Nowcast-It: A Practical Toolbox for Real-Time
   Adjustment of Reporting Delays in Epidemic Surveillance*, medRxiv 2025 /
   https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/ (fetched 2026-08-25, verbatim): *"This robust
   method employs survival analysis techniques and uses point estimation based on reverse-time
   hazards"*; *"The method to adjust the epidemic curve for reporting delays utiliz[es] the
   Actuaries' method suggested initially by Taylor … known as the 'claims reserving modeling'
   method"*; *"Reporting delays are not stationary in the real world … we employ a modified approach
   by selecting a variable reporting delay window"*. §7 is the same construction in closed form.
9. **Underreporting magnitude in an African EVD epidemic** — Dalziel et al., *Unreported cases in the
   2014-2016 Ebola epidemic*, PLOS NTD 2018, https://pmc.ncbi.nlm.nih.gov/articles/PMC5806896/
   (fetched 2026-08-25, verbatim): *"6491 individual burials, conducted over 25 weeks, between Oct
   17, 2014 and April 3, 2015 in four districts in Sierra Leone"*; *"Midline estimated reporting rate
   in Western Area Urban on Oct 20, 2014 was 0.68 (credible interval: {0.45, 0.73})"* with
   *"estimates for the same date in other districts … at 0.55, 0.27 and 0.33, for Western Area Rural,
   Bombali, and Bo respectively"*; *"by March 30, 2015, reporting rates in all districts were
   estimated to be at or above … 0.83"*; *"reporting rates increased over the course of the epidemic
   in all districts"*. Primary external calibration for §6 — and the *increasing-over-time* finding
   is what supports revising ρ up in a maturing response.
10. **Outcome ascertainment is itself incomplete** — *Clin Infect Dis* 2020,
    https://academic.oup.com/cid/article/70/12/2476/5536742 : in West Africa **44% of survival
    outcomes were unreported**; adjusted CFR 82.8% (95% CI 45.6–85.6). → why this outbreak's
    resolved-outcome CFR of 0.688 cannot be read at face value in either direction.
11. **Historical analogue for magnitude and post-peak shape** — North Kivu/Ituri 2018–20: CDC MMWR,
    https://www.cdc.gov/mmwr/volumes/68/wr/mm6850a3.htm (fetched 2026-08-25, verbatim): *"As of
    November 17, 2019, a total of 3,296 Ebola cases and 2,196 (67%) deaths were reported"*; exported
    to exactly **one** country (Uganda), where *"All three Ebola patients died after returning to
    Uganda, and no additional cases have been reported in Uganda since June 12, 2019."* → the base
    rate for cross-border export in §8. Note the present outbreak is already **1.66× larger in
    cases** than North Kivu's entire 16-month total, which is why §4 does not import North Kivu's
    absolute weekly magnitudes.
12. **How fast Rt falls once a response is in place** — *Rapid drop in the reproduction number during
    the Ebola outbreak in the Democratic Republic of Congo*, https://pmc.ncbi.nlm.nih.gov/articles/PMC4655090/
    (via search index, 2026-08-25): in the 2014 DRC (Boende) outbreak the net reproduction number
    *"fell below unity 28 days (95% CI [25–34] days) after the onset of symptoms in the index case"*,
    coinciding with the response being established; and in the 2018–19 North Kivu epidemic
    (*Assessing reporting delays and the effective reproduction number*, Epidemics,
    https://www.sciencedirect.com/science/article/pii/S175543651830166X) *"the trend in the mean Rt
    has exhibited a slight decline, fluctuating around 0.9"* — i.e. an EVD Rt that has come down
    tends to hover near 1 for an extended oscillating period rather than crash. → direct support for
    a **plateau-shaped** median rather than a declining one, with `peak_decline` mass rising with
    horizon rather than immediately.
13. **Cross-border risk structure** — *Cross border population movements across three East African
    states*, PLOS Global Public Health,
    https://journals.plos.org/globalpublichealth/article?id=10.1371%2Fjournal.pgph.0002983
    (fetched 2026-08-25, verbatim): *"on average, 5000 persons pass through porous borders per market
    day, and around 2000 persons on non-market days for casual work"*; *"Unofficial PoEs were
    preferred because they had less or no restrictions: like absence of health screening, immigration
    check points"*; *"missed opportunities collecting information from travellers such as travel
    history and contact information which are key for case or contact tracing investigations"*. Also
    the Tanzania EVD qualitative risk assessment, https://pmc.ncbi.nlm.nih.gov/articles/PMC9620938/
    (land crossings, including unofficial ones, are the dominant EVD introduction pathway). →
    structural basis for the corridor weights `w_i` in §8.

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

* `forecast_date` = **2026-08-25** (Tuesday, from run context).
* `anchor_date` = **2026-08-21** (Friday) — the latest date on which **both** confirmed cases and
  confirmed deaths are available after the §3.1 repair (INSP sitrep n°99). Confirmed *deaths* run one
  day further (2026-08-22, sitrep n°100 = 2,642) and confirmed *cases* stop at 08-21, because sitrep
  n°100's grid yielded only deaths and recoveries. One anchor date is used for every CSV rather than
  two; the extra death observation is spent as a free out-of-sample check in §4 instead.
* **Week-ending is Sunday — verified in the evidence script**: 2026-08-09, 08-16, 08-23, 08-30,
  09-06, 09-13 and 09-20 are all Sundays. DRC reports daily; I aggregate to Sunday week-endings
  (WHO/AFRO convention).
* Horizons = the next four Sunday week-endings **on/after** `forecast_date` (2026-08-23 is a Sunday
  but falls *before* 08-25, so it is the current week, not `+1`):

  | horizon | `horizon_date` | `days_from_anchor` | block covered | block length |
  |---|---|---|---|---|
  | `+1` | **2026-08-30** | **9** | 2026-08-22 … 08-30 | **9 days** |
  | `+2` | **2026-09-06** | **16** | 2026-08-31 … 09-06 | 7 days |
  | `+3` | **2026-09-13** | **23** | 2026-09-07 … 09-13 | 7 days |
  | `+4` | **2026-09-20** | **30** | 2026-09-14 … 09-20 | 7 days |

  `+0` ≡ `anchor_date`, so cumulative = anchor + running sum of increments.
* **The `+1` increment spans 9 days, not 7.** Forced by the requirement that the increments tile
  `[anchor_date, horizon]`. It matters when reading the CSV: the `+1` new-case median of **819 is 637
  on a 7-day-equivalent basis**. All weekly-equivalents are printed in §4.
* `current_week_ending` (late reporting) = **2026-08-23** — the most recent reporting week
  (2026-08-17 … 08-23) has ended as of `forecast_date`, but only **5 of its 7 days** are observed for
  cases and 6 of 7 for deaths, and the anchor sits **two days inside it**. Deliberately *not* set
  equal to `anchor_date`: the cohort is the week, and at the anchor it is maximally right-truncated
  (mean cohort age **1.43 days**, §7).

### 2.2 Affected countries

**DRC and Uganda.**
* **DRC**: active transmission, now **flat rather than growing** — 87.4 confirmed cases/day over the
  five clean days 2026-08-17…08-21 against 92.4/day over the matching Mon–Fri of the previous week.
* **Uganda**: chain **contained but not formally closed**. Last new confirmed case **2026-06-21**
  (65 days before `forecast_date`, 61 before the anchor), 37 consecutive *observed* zero reporting
  days to 2026-07-28, **0** active contacts under follow-up, **0** current admissions, all 20 cases
  resolved (18 recoveries + 2 deaths), 821 of 831 listed contacts completed 21-day follow-up. The
  42-day WHO threshold measured from the last case report was passed on ~2026-08-02, but the repo
  contains no end-of-outbreak declaration, so under the brief's "contained-but-not-closed still
  counts" rule Uganda stays in the affected set. The residual risk mechanism is almost entirely
  *fresh importation from DRC* — and that pressure has stopped rising this round.
* No medevac-only country qualifies.

### 2.3 Anchors

| country | metric | anchor value | source |
|---|---|---|---|
| DRC | cases | **5,458** | `DRC_numerical_data_daily.csv`, 2026-08-21 (INSP sitrep n°99, after the §3.1 label repair) |
| DRC | deaths | **2,606** | same row |
| Uganda | cases | **20** | `numerical_data_uganda_cases.csv`, 2026-07-28, carried forward 24 d |
| Uganda | deaths | **2** | `numerical_data_uganda_numerical_values.csv`, 2026-07-28, carried forward |

Carrying Uganda forward to 2026-08-21 is required to keep one `anchor_date` across all five CSVs and
is justified by 37 consecutive observed zero days, 0 active contacts and 0 admissions. It is
nonetheless an *assumption*, and it is priced: the Uganda importation hazard in §4 is set from the
**midpoint** of the full-elapsed and observed-only Jeffreys estimates, and Uganda's reporting rate in
§6 is nudged **down again** (0.849 → 0.836) because the dashboard staleness has grown 21 d → 28 d.

Neighbour set = (DRC ∪ Uganda land borders) minus the affected set: **Republic of the Congo, Central
African Republic, South Sudan, Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya** (9). Unchanged,
because the affected set is unchanged.

Intervals throughout: 50% = 25th/75th, 90% = 5th/95th, ascending everywhere.

### 2.4 Scoring the 2026-08-18 prior

The prior's `+1` horizon was 2026-08-23 over the 8-day block 2026-08-16 … 08-23; the repo now runs to
08-21 (cases) / 08-22 (deaths), i.e. 6 and 7 of that block's 8 days are observed.

| quantity | prior median [50%] (90%) | observed so far | naive completion | verdict |
|---|---|---|---|---|
| DRC cumulative confirmed cases @ +1 | 5,750 [5,604–5,926] (5,437–6,251) | **5,458** at 08-21 (6/8 d) | +2 d × 87.4 ⇒ ≈ **5,633** | lands near **lo50**; comfortably inside 90% — over-forecast |
| DRC cumulative confirmed deaths @ +1 | 2,767 [2,690–2,859] (2,601–3,038) | **2,642** at 08-22 (7/8 d) | +1 d × 45 ⇒ ≈ **2,687** | lands just **below lo50**, inside lo90 — over-forecast |
| DRC new confirmed cases, 8-d block | 805 [659–981] (492–1,306) | **513** in 6 d | ≈ **688** | near lo50 |
| DRC new confirmed deaths, 8-d block | 442 [365–534] (276–713) | **317** in 7 d | ≈ **362** | just below lo50 |
| prior's estimate of w/e 08-16 (×7/6 of 6 obs days) | 658 | **actual complete week = 640** | — | over-read by only **+2.8%** — the *scaling* was fine |

**Diagnosis.** The prior's partial-week scaling was accurate (658 estimated vs 640 actual, +2.8%).
What was wrong was the *continuation*: the prior read ĝ = 1.1024/week and projected +6.2%/week. The
epidemic instead did 579 → 640 (+10.5%) → ≈617 (−3.6%). The prior's own w/e 08-16 call was
essentially right and its w/e 08-23 call was ~6% too high on cases and ~14% too high on deaths. Both
the 08-11 round (which called a turn that was not there) and the 08-18 round (which called growth
that has since stalled) failed the same way — by extrapolating the newest single week. This round's
`ĝ` therefore leans harder on **multi-week and outage-immune** estimators (§3.4), and the forward
drift is set close to flat rather than to any single window's read.

Five material revisions follow, each documented at its point of use:

1. **Growth read: 1.1024/week → 1.0278/week** (§3.4). Rt proxy 1.229 → **1.061**. The median
   weekly-equivalent path goes from +6.2%/week to **+0.4%/week — a plateau**.
2. **Turning-point regimes re-anchored on a near-flat regime** with restated thresholds (§5):
   `continued_trend` band [1.03, 1.17) → **[0.983, 1.075)**; `peak_decline` 0.11–0.18 → **0.24–0.29**;
   `plateau` + `peak_decline` 0.30–0.36 → **0.38–0.41**.
3. **Underreporting revised UP** for DRC cases (0.593 → **0.616**), because the lag-7 reported
   death:case ratio *fell* 0.5524 → **0.5381** and outcome ascertainment improved again (§6).
4. **Spillover lowered** (ANY imported by +4: 0.293 → **0.237**), from a flat rather than rising
   simulated DRC path (ΔE₄ 2.917 → **2.525** thousand cases) *and* one more zero week banked into the
   Jeffreys hazard constant (c_ref 0.03191 → **0.02831**) (§8).
5. **Late reporting: `unreported_this_week` up** (DRC cases 0.940 → **0.965**) purely because the
   anchor now sits **two** days inside the cohort week instead of one (mean cohort age 2.14 d → 1.43 d)
   and the laboratory queue has lengthened (§7). This is truncation geometry, not deterioration.

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen and repair (the PDF-grid pipeline has degraded)

The maintained per-indicator GitHub CSVs stop at **2026-08-20**. Every day after that — and 08-12,
08-13, 08-14, 08-16, 08-18 before it — comes from a PDF-grid extraction of the INSP sitrep, and the
grid extractor assigns indicator labels **by position**, so when it finds fewer indicators than
expected it mislabels them. Four of the last seven days are affected.

**(a) The 2026-08-06 row is a parse artifact and is dropped.** It reads
`DRC,2026-08-06,5,53,3,4,,2,` — cumulative confirmed cases of 5 and deaths of 53 against 3,973 and
1,801 two days earlier (sitrep n°84, `SITREP_MVEBDB_084_060826.pdf`). Dropped by the monotonicity
screen.

**(b) Transposed indicator labels are repaired, and the repair is *forced*, not chosen.** For each
fallback day the extracted numbers are re-assigned to (cases, deaths, recovered) by the unique
assignment consistent with monotonicity against the nearest **correctly-parsed** bracketing rows. In
every case the assignment is unique:

| date | sitrep | as parsed | repaired | why it is forced |
|---|---|---|---|---|
| 08-12 | n°90 | cases 4,665; "deaths" 634; "recov" 2,184 | deaths **2,184**; recov dropped | recovered was 918 on 08-11 and 1,040 on 08-15, so it cannot be 634 or 2,184; deaths 2,128 → 2,325 brackets 2,184 |
| 08-13 | n°91 | cases 4,727; "deaths" 749; "recov" 2,214 | deaths **2,214** | same |
| 08-14 | n°92 | cases 4,843; "deaths" 777; "recov" 2,272 | deaths **2,272** | same |
| 08-16 | n°94 | cases 5,021; recov 1,061 | **unchanged** (deaths missing) | 5,021 ∈ (4,945, 5,105) and 1,061 ∈ (1,040, 1,091) — both labels already correct |
| 08-18 | n°96 | cases 5,208; "recov" 2,476 | deaths **2,476**; recov dropped | recovered was 1,091 (08-17) and 1,152 (08-19); deaths 2,420 → 2,516 brackets 2,476 |
| 08-21 | n°99 | "cases" 2,606; "recov" 5,458 | cases **5,458**; deaths **2,606** | cases ≥ 5,375 (08-20) forces 5,458; deaths ≥ 2,557 forces 2,606; recovered ∈ [1,167, 1,200] matches neither |
| 08-22 | n°100 | "cases" 2,642; "recov" 1,200 | deaths **2,642**; recov **1,200**; cases missing | cases ≥ 5,458 matches neither value; deaths ≥ 2,606 forces 2,642; recovered ≥ 1,167 forces 1,200 |

After the repair all three series are strictly monotone. The daily confirmed-case increments over
08-16…08-21 are **76, 84, 103, 82, 85, 83** — no gaps, no spikes, six consecutive clean days. This
matters: **the flattening signal does not depend on any disputed number.** Both weekly totals in play
are obs-to-obs differences between correctly-parsed or uniquely-repaired endpoints.

**(c) The 2026-07-22 batch is still de-spiked.** Daily new confirmed 2026-07-20 → 07-23: 50, 63,
**369**, 68; deaths 32, 34, **236**, 40. Against the neighbour-day baseline (70.8 cases / 37.8 deaths)
the excess is **+298 confirmed cases and +198 confirmed deaths**, implied batch CFR 236/369 =
**0.640** — a retrospective reclassification of community deaths, not a transmission event. All growth
estimation uses the de-spiked series. The batch also calibrates the forward backlog term: 298 cases
and 198 deaths over the 14.1 outbreak weeks to the anchor ⇒ ~21 cases and ~14 deaths/week of
*historic* backlog; the forward term is set ~1.4× that (0.15 × Gamma(2, 100) ⇒ 30 cases/wk;
0.15 × Gamma(2, 65) ⇒ 19.5 deaths/wk) because the sitrep pipeline is visibly under strain (see (b)).

**(d) The 2026-08-05…08-08 sitrep outage and its 08-09 catch-up are excluded from all daily fits.**
The cumulative jumps 3,973 (08-04) → 4,209 (08-08) with nothing usable in between, then **+172 on
08-09** alone. Flat-allocating that block manufactures slope in either direction depending on the
window: the naive 14-day log-linear fit ending 08-21 gives −0.0063/day and the naive 21-day fit
+0.0162/day, a spurious 16 percentage-point-per-week disagreement. Every log-linear fit and every
day-of-week statistic below is computed on a **clean** series with the whole 08-05…08-09 block and all
other flat-allocated gap days removed.

**(e) The investigations series is frozen.** `national_suspected_cases_under_investigation` has not
updated since **2026-08-05** (14,673). "Investigations per confirmed case" was a headline diagnostic
in the two previous rounds; with the numerator frozen it now falls mechanically every week regardless
of surveillance effort, so **it is retired this round** and the isolation stock (which updates to
08-20) is used instead.

### 3.2 De-spiked weekly series (week ending Sunday) — the headline finding

| week ending | new confirmed cases | wk/wk | new confirmed deaths | wk/wk | deaths ÷ same-week cases |
|---|---|---|---|---|---|
| 2026-06-28 | 255.5 | — | 112.5 | — | 0.440 |
| 2026-07-05 | 320.5 | 1.254 | 141.5 | 1.258 | 0.441 |
| 2026-07-12 | 339.0 | 1.058 | 198.0 | 1.399 | 0.584 |
| 2026-07-19 | 460.0 | 1.357 | 248.0 | 1.253 | 0.539 |
| 2026-07-26 | **540.8** (raw 839) | 1.176 | **271.8** (raw 470) | 1.096 | 0.503 |
| 2026-08-02 | 540.0 | 0.999 | 270.0 | 0.994 | 0.500 |
| 2026-08-09 | 579.0 | 1.072 | 304.0 | 1.126 | 0.525 |
| 2026-08-16 | **640.0** (exact, complete) | **1.105** | **361.5** | 1.189 | 0.565 |
| 2026-08-23 | **617.2** (5/7 obs days) | **0.964** | **311.2** (6/7 obs days) | **0.861** | 0.504 |

(w/e 06-28 and 07-05 use one interpolated endpoint each; w/e 08-16 deaths uses one interpolated
endpoint, 08-16 = ½(2,325 + 2,420) = 2,372.5, because sitrep n°94's grid returned no death figure.)

**Three things changed this week.**

1. **w/e 08-16 is now exact: 640, not the 658 the prior round scaled.** 5,021 − 4,381, both endpoints
   correctly parsed.
2. **The current week is running below it.** The strongest evidence is a **like-for-like Mon–Fri
   comparison, which is immune to day-of-week composition and to partial-week scaling entirely**:
   08-17…08-21 = **437 cases (87.4/day)** against 08-10…08-14 = **462 cases (92.4/day)**, a ratio of
   **0.946**. Deaths: 08-17…08-22 = 269.5 (44.9/day) against 08-10…08-15 = 314 (52.3/day), ratio
   **0.858**.
3. **Deaths came off harder than cases**, and the death confirmation stream (post-mortem swabbing /
   safe burial) is largely independent of the case confirmation stream, so the two are not one signal.

**Partial-week rescaling.** The missing days of w/e 08-23 are Saturday and Sunday. From the 42 days
ending 08-16, excluding the 07-22 batch and every flat-allocated gap day, the weekday indices are
Mon 0.99, Tue 1.11, Wed 0.86, Thu 0.79, Fri 1.17, Sat 1.22, Sun 0.87 — but each rests on only n = 3–6
clean days, so they are **shrunk 50% toward 1.0** before use (Mon 0.994, Tue 1.054, Wed 0.931,
Thu 0.895, Fri 1.083, Sat 1.109, Sun 0.935). The observed Mon–Fri then carry 0.7081 of the week:

```
naive  x7/5             437 x 7/5     = 611.8
raw dow-adjusted        437 / 0.7018  = 622.7
shrunk-dow-adjusted     437 / 0.7081  = 617.2   <- ADOPTED
```

All three land within ±1% of each other, so the flattening read does not depend on the adjustment.
Deaths: 269.5 / 0.8661 = **311.2** (naive ×7/6 = 314.4).

**Caveat carried forward, and it is the main one.** The w/e 08-16 death figure rests on an
interpolated 08-16. Sliding that interpolation across its plausible range (2,355–2,390) moves w/e
08-16 into 344–379 and w/e 08-23 into 294–335 — the *sign* of the death decline is robust, its
*magnitude* is not. That is why §4 does not let the sharp death drop pull the death path below what
the case path implies.

### 3.3 Is the flattening real, or an artifact? (probably real; deliberately not treated as a peak)

Evidence it is **real**:

* **The Mon–Fri like-for-like comparison (0.946) needs no scaling, no day-of-week model and no
  interpolation.** It is the cleanest statistic available and it is negative.
* **There is no outage inside the window this time.** The failure mode of the 2026-08-11 round — a
  three-day sitrep gap depressing a partial week — is absent: six consecutive clean daily increments.
* **Cases and deaths moved together**, through two different confirmation streams.
* **Surveillance capacity is catching up, not falling behind.** Isolation stock per weekly case rose
  1.15 → **1.19**; cases with no recorded outcome fell 31.95% → **30.57%**; recoveries added 160 in
  seven days (1,040 → 1,200). A flattening driven by a *collapsing* denominator would show the
  opposite.
* An EVD Rt that has come down tends to hover near 1 in an extended oscillating phase (PMC4655090;
  Epidemics 2019 "fluctuating around 0.9"), which is exactly a plateau.

Evidence it may be **overstated**:

* **Right-truncation biases the newest weeks downward** — the Frontiers 2024 result is explicit that
  unadjusted recent data make estimates *"falsely low"* and that reliable trend detection needs
  ~13–30 days of hindsight. The current week is 5/7 observed for cases and the anchor sits two days
  inside it. This is the single strongest argument against converting the flattening into a decline.
* **The two-week-block view still grows at +6.0%/week**: 08-02 + 08-09 = 1,119 (559.5/wk) versus
  08-16 + 08-23 = 1,257.2 (628.6/wk), ⇒ (1.1235)^½ = **1.0599/week**. This estimator is immune to the
  outage/catch-up split and it is *positive*.
* **This outbreak demonstrably does bulk retrospective reclassification** (+298 / +198 on 07-22). One
  such batch would erase the week's decline.
* **Mid-outbreak resurgence after an apparent turn is a documented EVD pattern**, and the 2019 DRC
  multi-model paper is explicit that *"none of the models employed here would have anticipated the
  2019 disease resurgence"*.

### 3.4 Adopted current-regime estimate ĝ = 1.0278/week (Rt proxy 1.061)

An ensemble over trailing windows combined in logs (RAPIDD: a Bayesian average of simple reactive
models beats any single one), with the outage-contaminated raw fits replaced by clean-series fits:

```
0.22 x ln(0.9643) = -0.007988   # 1-week ratio (newest, noisiest)
0.20 x ln(1.0324) = +0.006386   # 2-week ratio
0.14 x ln(1.0455) = +0.006234   # 3-week ratio
0.10 x ln(1.0336) = +0.003305   # 4-week ratio
0.16 x ln(1.0599) = +0.009315   # two-week-BLOCK ratio (outage-immune)
0.10 x ln(1.0839) = +0.008056   # 21-day clean log-linear fit
0.08 x ln(1.0268) = +0.002117   # 28-day clean log-linear fit
                            sum = +0.027424  ->  g_hat = 1.0278/wk
```

Wallinga–Lipsitch gamma proxy with the reviewed EVD generation time (mean 15.4 d, SD 9.3 d ⇒
k = 2.742, θ = 5.616 d): r = ln(1.0278)/7 = +0.00392/day ⇒ **Rt ≈ 1.061**, down from 1.229 last round
and now within a whisker of the critical threshold. The 6-week ratio (1.1050, Rt 1.235) is retained
in the diagnostics but excluded from the ensemble: it averages across the regime change.

Empirical volatility of the weekly log-ratios: **sd = 0.079** over the last 5 weeks, **0.115** over
the last 8. The simulation uses σ(x₁) = 0.092, between the two.

Death-side ensemble under the identical weights: **ĝ_d = 0.9897/week** — the death series' own
measured regime is flat-to-declining. This sets the *level* of φ in §4, not the regime bands (§5).

### 3.5 Adopted latent current weekly level L₀ = 624/week (89.2/day)

An ensemble, deliberately not the scaled partial week alone (that is the error the 08-11 round made
downward and the 08-18 round made upward):

```
0.34 x 617.2   # w/e 08-23, shrunk-dow-adjusted
0.24 x 640.0   # last COMPLETE week (w/e 08-16), taken flat with no advance
0.24 x 615.0   # trailing 7 observed days 08-15..08-21
0.18 x 628.6   # mean of the last two-week block
               -> 209.8 + 153.6 + 147.6 + 113.1 = 624.2  ->  adopted 624
```

### 3.6 CFR diagnostics (all from the repo, anchor 2026-08-21)

| estimator | value | one week ago (08-15) |
|---|---|---|
| naive cumulative, 2606/5458 | **0.4775** | 0.4702 |
| lag-adjusted, deaths(t)/cases(t−5 d) = 2606/5021 | 0.5190 | 0.5226 |
| lag-adjusted, deaths(t)/cases(t−7 d) = 2606/4843 | **0.5381** | **0.5524** |
| lag-adjusted, deaths(t)/cases(t−10 d) = 2606/4566 | 0.5707 | 0.5766 |
| lag-adjusted, deaths(t)/cases(t−14 d) = 2606/4150 | 0.6280 | 0.6203 |
| resolved outcome, D/(D+R) = 2606/3790 | **0.6877** | 0.6909 |
| cases with no recorded outcome | 1668/5458 = **30.57%** | 31.95% |
| isolation stock per weekly case | **1.19** | 1.15 |
| weekly deaths ÷ same-week cases, last five weeks | 0.503, 0.500, 0.525, 0.565, 0.504 | — |

The naive cumulative CFR keeps rising (an arithmetic consequence of deaths accruing against a case
count that has stopped growing), but **every lag-adjusted ratio at 5, 7 and 10 days has fallen**, and
the 7-day ratio — the one §6 uses — fell 0.5524 → 0.5381. Outcome ascertainment improved again.
The resolved-outcome 0.688 remains near the WHO ERT's 70.8% but with 30.6% of cases unresolved and
*Clin Infect Dis* 2020's 44%-unreported-survival result it is untrustworthy in either direction, and
it sits far above the BDBV historical band of 0.30–0.50 (CEPI) — the main quantitative lever in §6.

**φ** (the coefficient in `deaths_week = φ·(0.60·cases_week + 0.40·cases_{week−1})`) solved from the
de-spiked weekly series: 0.5345 (w/e 07-26), 0.4997 (08-02), 0.5396 (08-09), **0.5872** (08-16),
**0.4969** (08-23). The last two see-saw around the interpolated 08-16 death value, so neither is
taken alone; the four-week aggregate is 1,246.7 / 2,345.6 = **0.5315** and the two-week aggregate is
672.7 / 1,241.9 = 0.5417. Adopted **φ₀ = 0.525**, between the newest reading and the four-week
aggregate, with a −0.002/week reversion.

### 3.7 Uganda

20 confirmed, 2 deaths, 18 recoveries — every case resolved; realised CFR 2/20 = 0.10. 15 of 20 were
importations, 5 locally acquired. Last case **2026-06-21** (DRC cumulative that day: 1,048). Since
then DRC has added **4,410** confirmed cases with **zero** Uganda importations, while contact tracing
completed (821/831 finished 21-day follow-up, 0 active), 594/604 alerts verified, 5,465 travellers
screened, 3,525 persons tested.

Two Jeffreys estimates of the current weekly importation hazard from 0 events bracket the truth:
**0.5/(9.29 + 1) = 0.0486/week** over the full elapsed window since the last case, and
**0.5/(5.29 + 1) = 0.0795/week** over the window for which zero reporting is actually *observed* (the
dashboard is byte-frozen at 2026-07-28 and is now **28 days stale**). §4 adopts the midpoint
**0.0641** — unobserved time is not credited as full evidence, but the containment indicators are.

Cross-check in the per-case framing used for the neighbours in §8: exposure since the last Uganda case
is 4.410 thousand DRC cases with zero events, so the Jeffreys posterior-predictive four-week
probability at ΔE₄ ≈ 2.5k is `1 − (1 + 2.525/4.410)^(−0.5) = 0.202` against the simulation's **0.252**
— the simulation is the more conservative of the two because its weekly hazard also credits the
observed-only window.

---

## 4. Deliverable 3.1 — Numbers

**Model** (reactive, few-parameter, fitted to the recent window per the RAPIDD lesson; simulated at
*daily* resolution so the ragged 9-day `+1` window needs no fudge):

```
log weekly growth follows an AR(1) reverting to an uncertain long-run drift
  x1      ~ N(log 1.012, 0.092)        # first step, hedged DOWN from g_hat = 1.0278
  m       ~ N(log 1.000, 0.095)        # long-run drift: flat (sub-exponential damping + response)
  x_{k+1} = 0.62 x_k + 0.38 m + N(0, 0.088)
  shock (TWO-SIDED, uncertainty not a central assumption):
     with prob 0.10 an UP break   (+0.08..+0.28 in log, decay 0.72/wk) from a random week
     else with prob 0.13 a DOWN break (-0.30..-0.08 in log, decay 0.80/wk)
  L0      ~ LN(log 624, 0.100)         # latent reported weekly incidence at the anchor
  lambda(t) = (L0/7) * exp(cumsum of the per-day log growth), t = 1..30 days
observation
  A_k     = ascertainment random walk, sigma_step = 0.5 * CV(rho_DRC,cases) = 0.1070  [links to 3.4]
  backlog = 1{U < 0.15 * w_k} * Gamma(2, 100) cases     (w_k = block length / 7)
  cases_k ~ NegBin(size 20) around sum_{t in block k} lambda(t) * A_k + backlog
deaths
  phi_k   ~ N(0.525, 0.040) - 0.002k + N(0, 0.018), clipped [0.28, 0.80]
  deaths_k~ NegBin(size 24) around phi_k * sum_{t in block k}[0.60 lambda(t) + 0.40 lambda(t-7)]
            * A_k + death-backlog
```

**Why the death lag is only ~3 days.** The 0.60/0.40 blend has a mean lag of 0.40 × 7 = **2.8 days**
between a reported case and its reported death. That looks short against the Lancet ID 2024 review's
symptom-onset-to-death of 9.3 d — until one notes that *case reporting is itself delayed by about the
same amount here* (§7 puts onset→confirmed-report at ~10.2 d, consistent with an isolation stock of
~772 divided by ~89 confirmations/day ≈ 8.7 days of laboratory queue plus ~3 days
onset→presentation, discounted because the stock also contains suspects who are never confirmed).
The two delays very nearly cancel, leaving only a few days of net report-to-report lag. The empirical
φ solve in §3.6 confirms this: with this blend φ stays in 0.50–0.59 across five weeks.

**The shock is deliberately asymmetric this round (0.10 up / 0.13 down)** — a modest tilt toward the
downside because the newest, cleanest data lean that way and the response is scaling with the epidemic
no longer growing, but both branches stay live because §3.3's caveats are real.

**Central path (medians, DRC).**

| horizon | window | new cases | 7-day-equiv | new deaths | 7-day-equiv | cum cases | cum deaths | cum CFR |
|---|---|---|---|---|---|---|---|---|
| anchor | — | — | (624) | — | (311) | 5,458 | 2,606 | 0.4775 |
| +1 (08-30) | 9 d | **819** | 637 | **432** | 336 | **6,277** | **3,038** | 0.4840 |
| +2 (09-06) | 7 d | **638** | 638 | **334** | 334 | **6,915** | **3,372** | 0.4876 |
| +3 (09-13) | 7 d | **638** | 638 | **334** | 334 | **7,553** | **3,706** | 0.4907 |
| +4 (09-20) | 7 d | **634** | 634 | **332** | 332 | **8,187** | **4,038** | 0.4932 |

Arithmetic: 5458 + 819 = 6277, +638 = 6915, +638 = 7553, +634 = 8187 ✓;
2606 + 432 = 3038, +334 = 3372, +334 = 3706, +332 = 4038 ✓.
The weekly-equivalent path **624 → 637 → 638 → 638 → 634** is **+0.4%/week on average**
((634/624)^(7/30) = 1.0037) — a **plateau**. Median per-step weekly growth decays
**1.0113 → 1.0054 → 1.0008 → 0.9978**, i.e. the median path crosses from growth into a very slight
decline between +3 and +4. That is materially gentler than ĝ = 1.0278, as the generalized-growth
literature requires (mean deceleration p = 0.59 across West African Ebola districts), and gentler than
the ~+6%/week two-week-block estimate, as §3.3's downside evidence requires.

**No turning point is imposed.** The median flattens because the AR(1) drift produces that from a
near-flat starting ratio, and §5 supports it: `plateau` + `peak_decline` carry 0.38–0.41 while the
growth side still carries 0.59–0.62. A *declining* median would require committing to the newest
partial week, which is exactly what the Frontiers 2024 detection-lag result warns against.

**Free out-of-sample check.** Confirmed deaths at 2026-08-22 are observed (2,642, sitrep n°100) but
sit one day past the anchor, inside the `+1` block. The model's implied value is
2,606 + 432/9 = **2,654** against the observed **2,642** — 0.45% high on a one-day-ahead basis. Small,
and in the direction of the model being marginally too fast, consistent with §3.2's death read.

**CFR.** The implied cumulative CFR drifts 0.4775 → **0.4840 → 0.4876 → 0.4907 → 0.4932** — inside the
BDBV historical band (CEPI 0.30–0.50) at every horizon, though near its top edge, and well below both
the North Kivu naive 0.67 (CDC MMWR) and this outbreak's own resolved-outcome 0.688. The *incremental*
reported death:case ratio over the forecast window is 1,432/2,729 = **0.5247**, which sits between the
observed lag-5 (0.519) and lag-7 (0.538) ratios, not an assumption. **Corrected for the §6
ascertainment gap the implied true CFR is 0.5247 × ρ_cases/ρ_deaths = 0.5247 × 0.616/0.700 = 0.462**
— mid-band. That is the quantitative link between this deliverable and §6: the reported CFR is high
*because cases are less completely reported than deaths*, not because BDBV has become more lethal.

**Bands** are taken on the *cumulative increment* (so cumulative ≥ anchor everywhere) and the median
cumulative is re-set to anchor + Σ median weekly-new exactly. Cumulative-case 90% width widens
**829 → 1,316 → 1,963 → 2,833**; the `+4` cumulative-case 90% interval is **7,204–10,037**. New-count
90% width widens monotonically both on a **7-day-equivalent** basis (cases 645 → 793 → 953 → 1,162;
deaths 341 → 405 → 479 → 573) and in relative terms (cases 2.66 → 3.25 → 4.04 → 5.29; deaths
2.64 → 3.13 → 3.82 → 4.85). In raw absolute terms the `+1` block is *wider* than `+2` (829 vs 793)
purely because it is 9 days long, not 7 — the 7-day-equivalent column is the like-for-like one.
The `+1` case interval (498–1,327) is deliberately wide because `unreported_this_week` for DRC cases
is 0.965 (§7), because the current week is only 5/7 observed for cases, and because both shock
branches load the tails.

**Uganda.** Weekly importation hazard `1 − (1 − 0.0641)^(w_k·(Λ_k/L₀)^0.55)` — a 6.4% baseline weekly
probability of ≥1 new confirmed case (§3.7), scaled by the *simulated* DRC incidence so the two
countries move together; because DRC incidence is now flat, the scaling sits at ≈1.0 (it was above 1
last round). Onward transmission is heavily damped by demonstrated containment, but the cluster-size
tail is deliberately fat (30% of seeded blocks draw Poisson(2.2) extra cases rather than Poisson(0.25))
because a fresh importation would land in a district whose contact register is closed. Deaths use a
drawn CFR ~ Beta(2.5, 7.5) (median 0.234) spanning Uganda's realised 2/20 = 0.10 and the BDBV
historical 0.30–0.50.

Medians are 0 new cases and 0 new deaths at every horizon (cumulative stays 20 / 2), with
non-degenerate upper bounds: new-cases hi90 = **1** at every horizon; cumulative-cases hi90
21/22/22/23; cumulative-deaths hi90 2/3/3/3. **4-week P(≥1 new confirmed case in Uganda) = 0.252** —
matching 1 − continued_trend(+4) = 1 − 0.75 in §5, from the same draws. New-*deaths* hi90 is honestly
0 at every weekly horizon: the per-block probabilities of ≥1 fatal confirmed Uganda case are
**0.030 / 0.024 / 0.024 / 0.024**, all below 0.05, so 0 genuinely *is* the 95th percentile. Inflating
it would be miscalibration; the risk is instead carried where it is real — the cumulative-deaths band
from +2 onward (hi90 = 3).

---

## 5. Deliverable 3.2 — Turning points

**Design choice retained: regimes are classified on the *latent* transmission path, not on the noisy
simulated report counts.** Classifying on observed weekly counts lets one noisy week or a backlog
batch masquerade as a turn — precisely the brief's "separate reporting artifacts from real turns", and
precisely the error the 08-11 round made.

Let `a_k = (Λ_k/Λ_0)^(7/days_from_anchor)` be the realised geometric **weekly** growth of latent
incidence from the anchor to horizon k, and let `e_{k+1} = exp(x_{k+1})` be the growth ratio of the
*next* step — the "is it still falling beyond the endpoint?" test that makes `peak_decline` mean
*sustained*. Endpoint classification (net change at the end of +k vs now), mutually exclusive and
exhaustive:

| regime | rule | reading |
|---|---|---|
| `reacceleration` | `a_k ≥ 1.0751` | growth materially faster than the present ~+2.8%/week — a rebound toward the June–July pace |
| `continued_trend` | `0.9826 ≤ a_k < 1.0751` | the present near-flat, slightly-growing regime persists (±4.5% in log, symmetric about ln ĝ) |
| `peak_decline` | `a_k < 0.9826` **and** `e_{k+1} ≤ 0.98` | net decline from the anchor **and** still falling at the endpoint |
| `plateau` | `a_k < 0.9826` and not `peak_decline` | the level steps off the current path and stabilises (up-then-down → plateau, per the brief) |

**Interpretation note, stated because it drives the numbers and because it changed this round.**
Because the measured current regime is itself close to flat (ĝ = 1.0278), `continued_trend`
("the current regime persists") and `plateau` ("net near-zero change") have converged: a genuinely
flat outcome (a_k = 1.000) now falls inside the `continued_trend` band. The overlap is resolved the
same way as in every prior round — `continued_trend` owns a ±4.5% band around the measured ĝ, and
`plateau` is reserved for a *decisive* step off that path that then stabilises. The consequence,
stated so it is auditable: `plateau` is smaller than it would be under a wider reading and
`continued_trend` correspondingly larger, while the **combined non-growth mass (plateau +
peak_decline) of 0.38–0.41 is the honest measure of "the epidemic has come off its growth path"**.

Empirical support for the edges: of the eight most recent weekly ratios (1.254, 1.058, 1.357, 1.176,
0.999, 1.072, 1.105, 0.964), **four** are ≥ 1.0751 (1.254, 1.357, 1.176, 1.105), **three** fall inside
[0.9826, 1.0751) (1.058, 0.999, 1.072) and **one** is below 0.9826 (0.964) — a naive empirical split
of 0.50 / 0.375 / 0.125. That backward-looking split is dominated by the June–July growth phase; the
simulation shifts it toward the non-growth side (reacceleration 0.24–0.26, continued_trend 0.35–0.36,
plateau + peak_decline 0.38–0.41) once the measured deceleration and the downward-tilted shock are
applied. The *last four* ratios alone split 0.25 / 0.50 / 0.25, which is much closer to the simulated
profile.

**Death regimes use the SAME thresholds.** In this model the death path is a lagged 0.60/0.40 blend of
the *same* latent case path, and the φ level cancels out of the growth ratio, so the death regime is
the case regime smoothed. Sharing the band (rather than re-centring on ĝ_d = 0.9897) is both the
epidemiologically correct reading — the regime is a property of transmission, not of the death-
reporting stream — and what makes "a death regime change ≤ the case one" hold **by construction**,
since a strict smooth of a path has strictly less dispersed growth. ĝ_d is used where it belongs: to
set φ₀'s level in §4.

**DRC cases:** continued_trend **0.36 / 0.36 / 0.36 / 0.35**; reacceleration **0.26 / 0.25 / 0.24 /
0.24**; plateau 0.14 / 0.13 / 0.12 / 0.12; peak_decline **0.24 / 0.26 / 0.28 / 0.29**;
`any_substantial_change` **0.64 / 0.64 / 0.64 / 0.65**. `continued_trend` is modal at every horizon
(median `a_k` = 1.0113 / 1.0087 / 1.0063 / 1.0043, all inside the band), matching §4's flat median.
Growth-side mass (`continued_trend` + `reacceleration`) falls **0.62 → 0.59** while non-growth mass
rises **0.38 → 0.41** and `peak_decline` alone rises **0.24 → 0.29** — the correct shape for a
response with no pharmaceutical lever: it bends a curve over weeks, not days. `reacceleration` holding
at 0.24–0.26 is the direct price of four of the last eight weekly ratios exceeding 1.075 and of the
2019 DRC resurgence precedent.

Against the prior round: `peak_decline` **0.11–0.18 → 0.24–0.29**, `plateau` + `peak_decline`
**0.30–0.36 → 0.38–0.41**, `continued_trend` 0.46–0.47 → 0.35–0.36 (the band moved *and* narrowed
from 0.128 to 0.089 in log, because a ±4.5% tolerance is the right "same regime" width when the
regime is +2.8%/week rather than +10%/week).

**DRC deaths:** continued_trend 0.43 / 0.42 / 0.40 / 0.38; `any_substantial_change`
**0.57 / 0.58 / 0.60 / 0.62** — **below the case value at every horizon** (0.64 / 0.64 / 0.64 / 0.65),
and mechanically so; `reacceleration` 0.16 / 0.19 / 0.20 / 0.21 against 0.26 / 0.25 / 0.24 / 0.24 for
cases, because the lagged blend mutes near-term change.

**Uganda** (baseline regime = zero transmission, 65 days at `forecast_date`): `continued_trend` = no
new confirmed case at all through +k; `reacceleration` = ≥2 cases in the endpoint block;
`peak_decline` = a resurgence that peaked (max ≥3) and has more than halved by the endpoint;
`plateau` = a contained blip. Cases: continued_trend **0.91 / 0.85 / 0.80 / 0.75** (⇒ 4-week
P(≥1 case) = 0.25, matching §4's simulated 0.252). Deaths: 0.96 / 0.93 / 0.91 / 0.89, again ≤ cases at
each horizon. All 40 rows per country sum correctly and every value is interior (min 0.01, max 0.96).

---

## 6. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-08-21)

**Interpretation note.** The brief's "Uganda ≤ DRC" is applied to **underreporting** (Uganda's
underreporting_rate ≤ DRC's, equivalently Uganda's reporting_rate ≥ DRC's). The opposite literal
reading would contradict every indicator in the repo (Uganda: 98.8% of listed contacts completed
21-day follow-up, 98.3% of alerts verified, 100% of cases with a resolved outcome; DRC: 30.6% of
confirmed cases with no recorded outcome, a +298-case retrospective batch on 07-22, and a sitrep
pipeline that mislabelled four of the last seven days). Flagged so the choice is auditable — same
convention as prior rounds.

**Triangulation for DRC cases.** With reported deaths ÷ reported cases on a 7-day lag =
2606/4843 = **0.5381** (down from 0.5524 last week), and writing that ratio as
`(ρ_deaths · CFR_true)/ρ_cases`:

| assumed CFR_true | assumed ρ_deaths | implied ρ_cases |
|---|---|---|
| 0.45 | 0.65 | 0.544 |
| 0.50 | 0.65 | 0.604 |
| 0.50 | 0.70 | 0.650 |
| 0.55 | 0.70 | 0.715 |
| 0.55 | 0.75 | 0.767 |
| 0.60 | 0.75 | 0.836 |

CFR_true is bounded below by the BDBV historical 0.30–0.50 (CEPI) and above by the West Africa
outcome-based 0.708 (WHO ERT); the new-variant status and the 44%-unreported-outcomes result widen
rather than shift it. Taken alone this triangulation points at ρ_cases ≈ **0.54–0.72** — the whole
window has shifted **up** about 0.015 from last week purely because the observed ratio fell.

**Signals, and why the adopted median rises to 0.616 from the prior round's 0.593:**

* **The lag-7 death:case ratio fell 0.5524 → 0.5381** (and lag-5 0.5226 → 0.5190, lag-10
  0.5766 → 0.5707) while nothing suggests BDBV became less lethal. Mechanically that is a *narrowing*
  case-vs-death ascertainment gap.
* **Outcome ascertainment improved again**: cases with no recorded outcome 31.95% → **30.57%**;
  recoveries +160 in seven days.
* **The detection ceiling has loosened.** Isolation slots per weekly case rose 1.15 → **1.19**
  (stock 730–837 against a weekly incidence that stopped growing). Last round the same ratio was
  falling and was the main reason ρ was revised down; it has reversed.
* **External calibration**: PLOS NTD 2018 finds Sierra Leone district reporting rates of 0.27–0.68
  early, rising to ≥0.83 late, and explicitly that *"reporting rates increased over the course of the
  epidemic in all districts"*. A DRC epidemic at week ~15 whose response has visibly caught up with
  incidence belongs above the bottom of that range but not near the top.
* Against all of that: **the reporting pipeline itself has degraded** — the maintained per-indicator
  CSVs stop at 08-20, four of the last seven days are PDF-grid fallbacks with transposed labels, and
  the investigations series has been frozen since 08-05. That is a real argument for *not* revising ρ
  up further than ~0.02, and it is why the interval stays wide (90% span 0.429).

**Adopted (Beta distributions fitted to a target median and 5/95 percentiles, comonotone across
country × metric via one shared uniform so the transforms stay coherent draw-by-draw):**

| country | metric | Beta(a,b) | reporting_rate median [50%] (90%) | underreporting_rate median | factor median (90%) |
|---|---|---|---|---|---|
| DRC | cases | (7.91, 5.07) | **0.616** [0.521–0.705] (0.386–0.815) | 0.384 | **1.62** (1.23–2.59) |
| DRC | deaths | (9.75, 4.37) | **0.700** [0.613–0.779] (0.481–0.870) | 0.300 | **1.43** (1.15–2.08) |
| Uganda | cases | (12.66, 2.74) | **0.836** [0.765–0.893] (0.646–0.950) | 0.164 | **1.20** (1.05–1.55) |
| Uganda | deaths | (13.74, 1.89) | **0.895** [0.835–0.940] (0.726–0.978) | 0.105 | **1.12** (1.02–1.38) |

Deaths above cases in both countries: EVD deaths are found by post-mortem swabbing and safe-burial
teams even when the illness never reached the system, and the death-heavy 07-22 batch (batch CFR
0.640) is direct evidence that this stream eventually lands. The ρ_deaths/ρ_cases ratio falls
1.167 → **1.136**, which is the same statement as the lag-7 ratio falling — the two were revised
together, from one observation, not independently. Uganda is nudged **down** (0.849 → 0.836 cases,
0.904 → 0.895 deaths) despite ten clean weeks, because the dashboard is byte-frozen and now 28 days
stale — "no news" is weaker evidence than it looks, and it is one week weaker than last round. No
reporting_rate reaches 1.0 (max hi90 = 0.978). All three quantities are carried through the *same*
quantiles of the *same* distribution, so `underreporting_rate` = 1 − reversed reporting-rate quantile
and `underreporting_factor` = 1/reversed quantile exactly (verified to 2e-3 / 1e-2 in the validator).

CV(ρ_DRC,cases) is **0.214**, down marginally from 0.224; the 90% width is 0.429 against 0.435. The
distribution therefore feeds a marginally *narrower* ascertainment walk into §4 (σ_step 0.1122 →
0.1070) — see §9.2 for why the numbers intervals nonetheless do not narrow.

---

## 7. Deliverable 3.5 — Late reporting (w/e 2026-08-23 cohort)

**Cohort definition (it drives the magnitudes, so it is stated explicitly):** the true cases (resp.
deaths) *occurring* — illness onset / date of death — in **2026-08-17 … 2026-08-23**.
`unreported_this_week` is the share of that cohort not yet in the reported confirmed count **as of the
anchor, 2026-08-21**. The anchor falls **two days inside** the week, so the cohort's last two days have
not even occurred at the as-of instant: day ages are 4, 3, 2, 1, 0, 0, 0 and the mean cohort age is
**1.43 days** (against 2.14 d last round). High values are structural, not alarmist — and the increase
from 0.940 to 0.965 is almost entirely this geometry.

**Construction** (closed-form version of the *Nowcast-It* reverse-time-hazard right-truncation
formalism):

```
R(t)                 = rho * (1/7) * sum_{onset o in the week} F_Gamma(t - o ; mu, CV)   (F = 0 for t <= o)
unreported_this_week = 1 - R(anchor)
late_report_+k       = R(h_k) - R(h_{k-1})
still_unreported_+k  = 1 - R(h_k)
```

ρ is drawn from the **same §6 posterior** — this is what ties the two deliverables together. Delay
priors (Gamma, with a further lognormal ±16% on μ), each justified from the repo plus the Frontiers
2024 benchmark shape (50% of cases recorded by ~6 d, 90% by ~13 d) and the maturing-response finding
of the DRC Epidemics study:

| series | μ prior | CV | justification |
|---|---|---|---|
| DRC cases | **10.2 d** | 0.72 | isolation stock ≈ 772 (mean 08-15…08-20) ÷ ≈89 confirmations/day = **8.7 d of laboratory queue**, plus ~3 d onset→presentation, discounted because the stock also holds suspects who are never confirmed. **Lengthened from last round's 9.6 d** because the queue grew (stock 570–730 → 730–837) while confirmations fell (94 → 89/day). Still below the North Kivu-era benchmark because this response publishes a daily national sitrep |
| DRC deaths | 7.2 d | 0.85 | in-facility deaths report within a day or two; community deaths need a post-mortem swab — hence the fatter tail |
| Uganda cases | 7.0 d | 0.65 | conditional on ≥1 true case occurring; its point forecast for the week is zero |
| Uganda deaths | 5.0 d | 0.80 | same, with in-facility detection |

Headline medians:

| country / metric | unreported now | late +1 | +2 | +3 | +4 | still unreported +4 |
|---|---|---|---|---|---|---|
| DRC cases | **0.965** | 0.317 | 0.160 | 0.066 | 0.024 | **0.398** |
| DRC deaths | **0.911** | 0.428 | 0.125 | 0.040 | 0.013 | **0.305** |
| Uganda cases | 0.931 | 0.566 | 0.162 | 0.032 | 0.006 | **0.165** |
| Uganda deaths | 0.845 | 0.623 | 0.098 | 0.016 | 0.003 | **0.105** |

The identities hold **exactly per draw** (algebraically the same random variable:
Σ late + still₊₄ = (R₄ − R₀) + (1 − R₄) = 1 − R₀). Because the median of a sum is not the sum of
medians, the published `late_report_fraction` medians are re-derived from the **rounded** (u, still₊ₖ)
ladder — `late₊ₖ = still₊(k−1) − still₊k` with `still₊₀ ≡ u` — and each row's 50/90% limits rescaled by
the same factor, so every printed identity holds **exactly at 3 dp**:
DRC cases 0.317 + 0.160 + 0.066 + 0.024 = **0.567** = 0.965 − 0.398 ✓;
DRC deaths 0.428 + 0.125 + 0.040 + 0.013 = 0.606 = 0.911 − 0.305 ✓;
Uganda cases 0.566 + 0.162 + 0.032 + 0.006 = 0.766 = 0.931 − 0.165 ✓;
Uganda deaths 0.623 + 0.098 + 0.016 + 0.003 = 0.740 = 0.845 − 0.105 ✓.

**This is a statement about truncation, not about deterioration in the response**, and it is the
single most important caveat on reading this round's flattening: at the anchor, ~96.5% of the current
week's true cases are not yet in the confirmed count, which is precisely the mechanism the Frontiers
2024 study identifies as making recent trends *"falsely low"*.

---

## 8. Deliverable 3.3 — Spillover

**Hazard model.** For neighbour *i*, `P(imported by +k) = E_draws[1 − (1 + w_i·ΔE_k/E)^(−α)]`, the
posterior-predictive of a Poisson hazard whose rate constant `c` carries a **Jeffreys Gamma(α = 0.5,
rate = E)** posterior fitted to the record of **zero importations among the nine neighbours to date**.
`ΔE_k` is the **incremental** exportation pressure (in thousands of confirmed cases) between the anchor
and horizon k, built from the *simulated* DRC weekly incidence path of §4 so that the DRC epidemic's
trajectory automatically drives every neighbour's probability:

```
kernel  KER = [0.15, 0.55, 0.85, 1.00, 1.00, ...]   # share of a week's cases that have produced a
                                                    # DETECTED importation m weeks later
                                                    # (travel + ~8.5 d incubation + confirmation)
dE_k = sum_j  w_j * ( KER[k+j] - KER[j] )           # j = 0,1,2 : the anchor week and the two before
                                                    #   w/e 08-23 = 617, 08-16 = 640, 08-09 = 579
     + sum_{j=1..k} Lambda_j * KER[k-j]
```

Resulting ΔE at the median path (thousands of cases): **0.621 / 1.251 / 1.885 / 2.525** (against
0.638 / 1.355 / 2.118 / 2.917 last round — the whole decrease is the flatter simulated DRC path).
Local transmission uses `q_i · E[1 − (1 + w_i·ψ_k·ΔE_k/E)^(−α)]` with ψ = [0.15, 0.35, 0.62, 0.85] — a
shift of roughly one serial interval (15.4 d, Lancet ID 2024) so an onward generation cannot precede
the importation. `q_i = P(≥1 onward generation | importation)`.

**Absolute calibration — anchored on the realised base rate, not intuition.** A week that ended *m*
weeks before the anchor has already delivered `KER[m]` of its importation hazard, so the not-yet-
elapsed share of the three most recent weeks is subtracted from the cumulative count:
`5.458 − [617×0.85 + 640×0.45 + 579×0.15]/1000 = 5.458 − 0.899 = 4.559` thousand cases. With
Σw = 3.875 the Poisson exposure is `E = 3.875 × 4.559 = 17.664` (thousand-case × weight units), and
zero importations have been observed over it. The Jeffreys posterior mean is
`c_ref = 0.5/17.664 = 0.02831` per 1,000 confirmed cases per unit w (last round 0.03191 — the fall is
exactly "one more zero week banked", the correct Bayesian direction, and it *compounds* with the lower
ΔE this round rather than offsetting it as it did last round). The posterior-predictive retrospective
check is `1 − (1 + 3.875×4.559/17.664)^(−0.5) = 1 − 2^(−0.5) = 0.293`: we would have given a ~29%
chance that at least one of the nine had already recorded an importation, and observed the 71% branch.

**Connectivity weights w_i (relative, South Sudan = 1.00) and q_i — structural prior, evidence-based
where possible, flagged as a prior where not.** The active zone is eastern DRC / Ituri, which borders
Uganda and South Sudan; informal daily cross-border movement for trade, health care and family visits
is documented on that corridor (PLOS GPH: ~5,000 crossings per market day, ~2,000 on non-market days,
unofficial points of entry preferred precisely because they lack health screening); Rwanda, Tanzania
and Kenya are the principal onward African destinations; land crossings including unofficial ones are
the dominant EVD introduction pathway (Tanzania QRA 2022). `q_i` is lower where preparedness is
stronger (Rwanda 0.25, Kenya 0.22, Tanzania 0.28) and higher where health systems are weakest (South
Sudan 0.45, CAR 0.45). **Weights are unchanged from the prior round — nothing in this week's data
changes the corridor *ranking*; only the *level* moves, and it moves through ΔE and c_ref.**

| neighbour | w | q | imported +1 | imported +4 | local +4 |
|---|---|---|---|---|---|
| South Sudan | 1.00 | 0.45 | 0.0172 | **0.0656** | 0.0255 |
| Rwanda | 0.77 | 0.25 | 0.0133 | 0.0517 | 0.0111 |
| Tanzania | 0.50 | 0.28 | 0.0087 | 0.0345 | 0.0083 |
| Kenya | 0.45 | 0.22 | 0.0078 | 0.0312 | 0.0059 |
| Burundi | 0.34 | 0.35 | 0.0059 | 0.0239 | 0.0071 |
| Central African Republic | 0.32 | 0.45 | 0.0056 | 0.0225 | 0.0087 |
| Republic of the Congo | 0.20 | 0.35 | 0.0035 | 0.0142 | 0.0043 |
| Zambia | 0.16 | 0.28 | 0.0028 | 0.0114 | 0.0027 |
| Angola | 0.135 | 0.30 | 0.0024 | 0.0097 | 0.0025 |
| **ANY_NEIGHBOUR** | | | **0.0653** | **0.2368** | **0.0738** |

**P(ANY non-affected neighbour records an importation by +4) = 0.237** — down from 0.293, because the
DRC path no longer grows *and* because nine neighbours have now gone ~14 weeks and 5,458 cases with
zero importations. Uganda is excluded from the neighbour set (it is a source, not a neighbour), but its
realised **15 importations** are the proof that the corridor mechanism is real; they are carried in the
*relative* weights (the epicentre is adjacent to Uganda and South Sudan), not in `c_ref`, because they
occurred in May–June before border screening scaled and would otherwise contaminate a calibration whose
whole purpose is the never-affected neighbours.

Coherence at +4: max_i = 0.0656 ≤ ANY 0.2368 ≤ Σ_i = 0.2647 ✓ (local: 0.0255 ≤ 0.0738 ≤ 0.0761 ✓);
every series non-decreasing in k; local ≤ imported at every neighbour × horizon; all values interior
(min 0.0002, max 0.2368). ANY is computed from the **published, rounded** per-neighbour values, so
`ANY = 1 − ∏(1 − p_i)` is exact as printed (validator tolerance 5e-4).

---

## 9. Cross-deliverable coherence (the point of the combined pass)

Everything below is enforced by construction — the five deliverables read the same anchors and, for
four of the five, the same 200,000 simulated paths.

1. **Numbers ↔ turning points.** Both come from the *same* draws: the numbers CSV reports quantiles of
   the observed counts, the turning-point CSV reports regime frequencies of the latent paths behind
   those same counts. The **flat** median (weekly-equivalent new cases 624 → 637 → 638 → 638 → 634;
   median `a_k` = 1.0113 / 1.0087 / 1.0063 / 1.0043) sits just inside the `continued_trend` band
   [0.9826, 1.0751), which is why `continued_trend` is modal at every horizon (0.35–0.36) — checked
   mechanically by the validator. The brief's rule for a flattening median is satisfied
   quantitatively: **`plateau` + `peak_decline` = 0.38 / 0.39 / 0.40 / 0.41**, rising with horizon,
   against 0.30–0.36 last round when the median was growing; `peak_decline` alone rises 0.24 → 0.29.
   `reacceleration` of 0.24–0.26 is the same hedge that produces the fat upper tail in §4 (new-cases
   hi90 1,327 against an 819 median at +1) — the shared UP shock branch; the DOWN branch is why the
   median per-step growth decays 1.0113 → 0.9978 rather than holding at ĝ = 1.0278. Uganda's flat
   median (0 new cases) matches continued_trend 0.91 → 0.75, and its 4-week P(≥1 case) of 0.252 is
   literally 1 − continued_trend(+4).
2. **Numbers ↔ underreporting.** The §6 posterior is not a bolt-on: its coefficient of variation
   drives the ascertainment random walk inside the numbers simulation (σ_step = 0.5 · CV(ρ_DRC,cases)
   = 0.5 × 0.2140 = **0.1070**, down from 0.1122). The ρ distribution narrowed marginally this round
   (CV 0.224 → 0.214, 90% width 0.435 → 0.429), so *that channel* pushes the numbers intervals
   marginally narrower — and the CSVs show what actually happened, in two parts. **Per-block new
   counts did not narrow**: the 90% relative widths are 2.66 / 3.25 / 4.04 / 5.29 against last round's
   2.65 / 3.19 / 3.99 / 5.17, i.e. marginally *wider* at every horizon, because the enlarged two-sided
   regime break (0.20 → 0.23 total break probability) more than offsets the tighter ρ; that break is
   the explicit price of the turning-point ambiguity §3.3 documents. **Cumulative intervals are
   relatively tighter**: the `+4` cumulative-case 90% width is 0.346 of the median against 0.420 last
   round — correctly so, because cumulative uncertainty is dominated by *compounding* growth
   uncertainty and ĝ fell from 1.1024 to 1.0278, leaving far less room for the path to run away. Both
   movements are small and both are traceable to a named driver. The projected cumulative CFR path
   (0.4775 → 0.4932) is the case-vs-death ascertainment gap made explicit: deaths are better reported
   than cases (ρ 0.700 vs 0.616, ratio **1.136**, down from 1.167), which is precisely why the reported
   incremental death:case ratio of 0.5247 corresponds to a **true** BDBV CFR of
   0.5247 × 0.616/0.700 = **0.462** — mid-band on the CEPI 0.30–0.50 range. φ's *fall* in §3.6
   (0.587 → 0.497 in one week, four-week aggregate 0.5315) is the same statement as §6's upward
   revision of ρ_cases; both were revised together from the lag-7 ratio moving 0.5524 → 0.5381.
3. **Late reporting ↔ underreporting.** They share the ρ draws. `still_unreported_+4` is
   `1 − ρ·F_delay(≈33 d)`, so it converges on — and stays just above — `underreporting_rate` by
   construction: DRC cases **0.398 vs 0.384** (ratio 1.036); DRC deaths **0.305 vs 0.300** (1.017);
   Uganda cases **0.165 vs 0.164** (1.006); Uganda deaths **0.105 vs 0.105** (1.000). Backfill is
   therefore never double-counted as permanent undercount: the recoverable part is exactly Σ late
   (DRC cases 0.567 of the cohort), the permanent part is the residual. Same order of magnitude
   everywhere and ≥ in all four cases, as the brief requires.
4. **Late reporting ↔ numbers.** `unreported_this_week` of **0.965** for DRC cases (up from 0.940) is
   why (a) the `+1` 90% interval is deliberately wide (498–1,327, a 2.66× ratio), (b) `L₀` was set by
   ensemble rather than by the scaled partial week alone (§3.5), and (c) the median path **flattens
   rather than declines**. This is the round's central judgement call and it is made explicitly: the
   dip in the current week is read as evidence for a plateau, not for a decline, because right-
   truncation biases exactly that reading downward (Frontiers 2024: unadjusted recent estimates are
   *"falsely low"*, reliable detection needs 13–30 days). The 15%-per-block forward batch term inflates
   the upper tail without moving the median — the asymmetric carrier of the retrospective-
   reclassification story of §3.1(c), and the specific way a +298-case batch would show up.
5. **Spillover ↔ the rest.** Same affected set (DRC; Uganda), same anchor date and anchor values, same
   hotspot read (eastern DRC / Ituri, adjacent to Uganda and South Sudan). The importation hazard
   integrates the *simulated* DRC weekly incidence path, so the draws that §5 records as
   `reacceleration` are the same draws that produce the highest neighbour probabilities, and the draws
   §5 records as `peak_decline` are the same draws that produce the lowest. Because §4's median path
   now **flattens** rather than grows, spillover falls in step (ANY imported +4: 0.293 → **0.237**) —
   the two deliverables could not move in opposite directions. Uganda's own importation hazard in §4
   uses the identical incidence scaling, which is why Uganda's 4-week P(≥1) eased 0.271 → **0.252**:
   the baseline Jeffreys hazard fell 0.067 → 0.064 (one more zero week) and the DRC scaling stopped
   adding to it. Neighbours adjacent to the epicentre (South Sudan, Rwanda) top the ranking; distant
   DRC borders (Angola, Zambia, Republic of the Congo) sit an order of magnitude lower.

---

## 10. Self-check summary

Run `python3 scripts/all_forecast_validate_all_2026-08-25.py` → **2,087 checks, ALL PASS
(0 failures)**.

* **Shared frame**: `forecast_date` = 2026-08-25, `anchor_date` = 2026-08-21, `days_from_anchor`
  ∈ {9, 16, 23, 30} and `horizon_date` ∈ {2026-08-30, 09-06, 09-13, 09-20} verified identical in all
  four CSVs that carry them, with the horizon label matched to the date row-by-row;
  `current_week_ending` = 2026-08-23 in every late-reporting row. All five headers match the specified
  schema exactly.
* **Interval ordering** `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` verified on all 32 numbers, 12
  underreporting and 36 late-reporting rows.
* **Numbers**: 16 rows/country; every value a non-negative integer; cumulative median = anchor +
  Σ median weekly-new exactly and cumulative lo90 ≥ anchor at every horizon; cumulative 90% width
  strictly widening on all four country × metric series; new-count **7-day-equivalent** 90% width
  strictly widening (the raw absolute `+1` width is larger than `+2` only because the `+1` block is
  9 days); projected DRC cumulative CFR 0.4840–0.4932, inside the CEPI 0.30–0.50 band; Uganda
  new-case hi90 not collapsed to 0.
* **Turning points**: 40 rows/country; `continued_trend + any_substantial_change = 1.00` and
  `plateau + peak_decline + reacceleration = any_substantial_change` exactly at 2 dp everywhere;
  deaths' `any_substantial_change` ≤ cases' at all 8 country × horizon pairs; every probability
  strictly interior (0.01–0.96); `continued_trend` modal at every DRC-cases horizon, matching the flat
  median path; the profile is non-monotone-free but shallow across horizons, as a point-in-time
  quantity may be.
* **Spillover**: 8 rows per neighbour × 9 + 8 ANY_NEIGHBOUR = 80 rows; non-decreasing in k;
  local ≤ imported everywhere; max_i ≤ ANY ≤ Σ_i for both events at all four horizons and
  ANY = 1 − ∏(1 − p_i) on the published rounded values; all interior.
* **Underreporting**: 6 rows/country; the 1 − x and 1/x transforms exact on reversed quantiles;
  Uganda underreporting < DRC for both metrics; no reporting_rate hi90 = 1.0 (max 0.978); rates 3 dp,
  factor 2 dp; no horizon columns.
* **Late reporting**: 18 rows/country; all three identities hold on the published medians exactly at
  3 dp; `still_unreported` non-increasing; all fractions in [0, 1]; `still_unreported_+4` ≥
  `underreporting_rate` and within a factor of 1.04 of it for all four country × metric pairs.
* **Traceability**: every outbreak figure in this document is reproduced by
  `scripts/all_forecast_evidence_all_2026-08-25.py` from `data/processed/` only; every method or
  parameter imported from outside carries a URL and the 2026-08-25 access date in §1.2.
