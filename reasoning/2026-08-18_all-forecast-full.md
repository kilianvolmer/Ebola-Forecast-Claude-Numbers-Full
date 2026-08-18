# 2026 Bundibugyo EVD outbreak (DR Congo + Uganda) — complete forecast set

**forecast_date: 2026-08-18** · single combined pass · all five deliverables generated from ONE
shared Monte-Carlo frame (200,000 draws, seed 20260818) so that they are mutually coherent by
construction.

Scripts (in-repo, `2026-08-18` + `all` labelled so they cannot collide with the concurrent
single-target agents):

| script | role |
|---|---|
| `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/all_forecast_evidence_2026-08-18.py` | reads `data/processed/` only; runs the data-quality screen, builds the de-spiked weekly series and every growth / CFR / surveillance / truncation diagnostic quoted below |
| `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/all_forecast_full_2026-08-18.py` | the shared Monte-Carlo frame; writes all five CSVs |
| `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/all_forecast_validate_2026-08-18.py` | self-check (0 failures) |

Outputs:

| deliverable | path |
|---|---|
| numbers | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/numbers/2026-08-18_full.csv` |
| turning points | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/turning_points/2026-08-18_full.csv` |
| spillover | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/spread/2026-08-18_full.csv` |
| underreporting | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/underreporting/2026-08-18_full.csv` |
| late reporting | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/future_underreporting/2026-08-18_full.csv` |

**Headline: the previous round's "the epidemic has turned" read was wrong, and the data now say so
unambiguously.** It rested on a partial week that was depressed by a three-day sitrep outage. The
completed week is up, the next (partial) week is up again, and the death series has accelerated
faster than the case series. Every deliverable is revised in the same direction.

---

## 1. Sources

### 1.1 Outbreak data — in-repo only (every outbreak figure below traces to these files)

| file | content used | latest usable row |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative **confirmed** cases / confirmed deaths / recovered, plus suspects in isolation and suspects under investigation, daily (INSP-DRC sitrep series) | **2026-08-15**: 4,945 confirmed cases · 2,325 confirmed deaths · 1,040 recovered |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of each DRC column; INSP sitrep post/PDF URLs; the list of PDF-grid fallback days. Records sitrep **n°93** for 2026-08-15 (`https://insp.cd/sitrep-n093-mvebdb-15-08-2026/`), n°90 (08-12), n°91 (08-13), n°92 (08-14), n°84 (08-06) | used for the §3.1 data-quality screen |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative **confirmed** cases | **2026-07-28**: 0 new, 20 cumulative; last non-zero day **2026-06-21** |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + `numerical_data_uganda_metadata.json` | Uganda response indicators; dashboard as-of date | **2026-07-28** ("Updated 21 days ago"): 20 confirmed, 2 deaths, 18 recoveries, 15 imported / 5 local, **0** active contacts under follow-up, **0** current admissions, 831 contacts listed / 821 completed 21-day follow-up, 604 alerts / 594 verified, 2,482 persons tested, 5,465 travellers screened |
| `reasoning/2026-08-11_all-forecast-full.md`, `forecasts/all/*/2026-08-11_full.csv` | **prior** (read, scored, not copied — see §2.4) | — |

**Basis of the forecast: reported *confirmed* cases and reported *confirmed* deaths.** Suspected
cases/deaths, recoveries, isolation stock and investigation stock are used only as diagnostics.
Nothing about current counts was taken from the web; web use was restricted to *how to forecast*.

### 1.2 Method & parameter sources from the web (all accessed 2026-08-18)

1. **Bundibugyo virulence & absence of countermeasures** — CEPI, *Ebola Bundibugyo*,
   https://cepi.net/ebola-bundibugyo (fetched 2026-08-18, verbatim): *"Previous Bundibugyo outbreaks
   in 2007 and 2012 have had case fatality rates of 30 percent and 50 percent respectively"*;
   *"There are no licensed vaccines for Bundibugyo virus."* → external confirmation of the brief's
   no-pharmaceutical-decline assumption, and the historical CFR band **0.30–0.50** used in §4/§6.
2. **EVD epidemiological parameters** — *Ebola virus disease mathematical models and epidemiological
   parameters: a systematic review*, Lancet Infect Dis 2024,
   https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract and
   https://pubmed.ncbi.nlm.nih.gov/39127058/ (1,280 parameters, 295 models, 522 papers): serial
   interval **15.4 d (95% CI 13.2–17.5)**, incubation **8.5 d (7.7–9.2)**, **symptom-onset-to-death
   9.3 d (8.5–10.1)**, symptom-onset-to-recovery 13.0 d (10.4–15.7). Used for (a) the
   Wallinga–Lipsitch Rt proxy, (b) the case→death lag in §4 (see the box there — this is a **new**
   parameter this round, and it is what justifies the short report-to-report death lag), and (c) the
   one-generation shift in the local-transmission kernel in §8.
3. **Generation-time SD** — WHO Ebola Response Team, *NEJM* 2014,
   https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 : West Africa mean generation time 15.3 ± 9.3 d.
   Same source gives the outcome-based CFR benchmark **70.8% (95% CI 69–73)** among cases with a
   definitive outcome (confirmed by search index, 2026-08-18).
4. **Short-term EVD forecasting model choice** — RAPIDD Ebola forecasting challenge synthesis,
   Epidemics, https://www.sciencedirect.com/science/article/pii/S1755436517301275 /
   https://pubmed.ncbi.nlm.nih.gov/28958414/ : *"The top performing models for short-term weekly
   incidence were reactive models with few parameters, fitted to a short and recent part of the
   outbreak"*; *"ensemble predictions based on a Bayesian average of the 8 participating models
   outperformed any individual model"*; *"There was no relationship between model complexity and
   prediction accuracy"*. → justifies (a) the deliberately simple AR(1)-on-log-growth reactive model,
   (b) the *ensemble* of trailing-window growth estimates in §3.3, (c) the wide bands.
5. **Sub-exponential growth / deceleration parameter** — Viboud, Simonsen & Chowell, *A
   generalized-growth model to characterize the early ascending phase of infectious disease
   outbreaks*, Epidemics 2016, https://arxiv.org/abs/1512.01389 /
   https://www.sciencedirect.com/science/article/pii/S1755436516000037 : across 20 outbreaks the
   deceleration parameter ranged from **p = 0.14 (Ebola, Bomi, Liberia 2014)** to near-exponential;
   West African Ebola districts averaged **p = 0.59 (range 0.14–0.97)**; sub-exponential growth "may
   result from heterogeneity in contact structures or risk groups, reactive behaviour changes, or the
   early onset of intervention strategies". → the warrant for a *damped* rather than exponential
   forward path (the drift `m` in §4), even while the measured regime is growth.
6. **EVD epidemics alternate between growth, oscillation and decline — and mid-outbreak resurgence is
   normal** — *Multi-model forecasts of the ongoing Ebola epidemic in the Democratic Republic of
   Congo, March–October 2019*, J R Soc Interface, https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/
   (fetched 2026-08-18): the 2019 DRC resurgence is decomposed into four phases — *"incline,
   oscillating I, oscillating II and decline"* — with the oscillating phases corresponding to
   *"continued violent attacks and increasing community resistance"*; *"The multi-model approach
   provides the most consistent forecasts … throughout our study period"*. Companion: Chowell et al.,
   *A novel sub-epidemic modeling framework for short-term forecasting epidemic waves*, BMC Medicine
   2019, https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6704534/ — coarse-scale incidence decomposes
   into overlapping sub-epidemics, which "can characterize complex epidemic patterns, including
   plateaus, epidemic resurgences, and epidemic waves characterized by multiple peaks of different
   sizes". → **this is the methodological warrant for this round's central revision**: an apparent
   turn followed by renewed growth is a documented EVD pattern, not an anomaly, and it is why §5
   keeps large mass on both `reacceleration` and `plateau`/`peak_decline` rather than committing.
7. **Reporting delay in a DRC EVD outbreak** — *Assessing reporting delays and the effective
   reproduction number: the Ebola epidemic in DRC, May 2018–January 2019*, Epidemics,
   https://www.sciencedirect.com/science/article/pii/S175543651830166X (direct fetch 403; figures from
   the indexed abstract, re-checked 2026-08-18): mean onset→report delay **11.6 days (95% CI
   11.3–11.9)**, SD falling **8.5 → 6.0** as the response matured; delay-adjusted nowcasts "mostly
   contained future observed values within the 95% CI, but there were failures when the reported
   incidence abruptly changed over time". → prior for the delay distribution in §7, and — with
   hindsight on the 2026-08-11 round — a warning that was correct.
8. **Right-truncation / nowcasting formalism** — *Nowcast-It: A Practical Toolbox for Real-Time
   Adjustment of Reporting Delays in Epidemic Surveillance*, medRxiv 2025 /
   https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/ (fetched 2026-08-18): a frequentist survival /
   actuarial construction estimating delay-adjusted incidence via **reverse-time hazards**, allowing
   non-stationary delay distributions via a moving window (Taylor 1985; Lawless 1994). §7 is the same
   construction in closed form.
9. **Underreporting magnitude in an African EVD epidemic** — Dalziel et al., *Unreported cases in the
   2014-2016 Ebola epidemic*, PLOS NTD 2018,
   https://pmc.ncbi.nlm.nih.gov/articles/PMC5806896/ (fetched 2026-08-18): **6,491 individual
   community burials over 25 weeks** in four Sierra Leone districts; district reporting rates at
   2014-10-20 of **0.68 (CI 0.45–0.73) Western Area Urban, 0.55 Western Area Rural, 0.33 Bo, 0.27
   Bombali**, rising to ≥**0.83** in all districts by 2015-03-30. Primary external calibration for §6.
10. **Outcome ascertainment is itself incomplete** — *Clin Infect Dis* 2020,
    https://academic.oup.com/cid/article/70/12/2476/5536742 : in West Africa **44% of survival
    outcomes were unreported**; adjusted CFR 82.8% (95% CI 45.6–85.6). → why the repo's
    resolved-outcome CFR of 0.691 cannot be read at face value in either direction.
11. **Historical analogue for magnitude and post-peak shape** — North Kivu/Ituri 2018–20: CDC MMWR,
    https://www.cdc.gov/mmwr/volumes/68/wr/mm6850a3.htm (fetched 2026-08-18, verbatim): *"As of
    November 17, 2019, a total of 3,296 Ebola cases and 2,196 (67%) deaths were reported"*; exported
    to exactly **one** country (Uganda) over ~22 months. → the base rate for cross-border export in
    §8; note that the present outbreak is already **1.5× larger in cases** than North Kivu's entire
    16-month total, which is why §4 does **not** import North Kivu's absolute weekly magnitudes.
12. **Cross-border risk structure** — *Cross border population movements across three East African
    states*, PLOS Global Public Health,
    https://journals.plos.org/globalpublichealth/article?id=10.1371%2Fjournal.pgph.0002983 (fetched
    2026-08-18, verbatim): *"on average, 5000 persons pass through porous borders per market day"* and
    *"around 2000 persons on non-market days for casual work"*; *"Unofficial PoEs were preferred
    because they had less or no restrictions: like absence of health screening, immigration check
    points"*; *"There are missed opportunities collecting information from travellers such as travel
    history and contact information which are key for case or contact tracing investigations."*
    Also the Tanzania EVD qualitative risk assessment,
    https://pmc.ncbi.nlm.nih.gov/articles/PMC9620938/ (land crossings, including unofficial ones, are
    the dominant EVD introduction pathway). → structural basis for the corridor weights `w_i` in §8.

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

* `forecast_date` = **2026-08-18** (Tuesday, from run context).
* `anchor_date` = **2026-08-15** (Saturday) — the latest reliable DRC sitrep row in the repo (INSP
  sitrep n°93). No 2026-08-16 row exists; no value is invented to force a Sunday anchor.
* **Week-ending is Sunday — verified in the evidence script**: 2026-07-19, 08-02, 08-09, 08-16 and
  08-23 are all Sundays. DRC reports daily; I aggregate to Sunday week-endings (WHO/AFRO convention).
* Horizons = the next four Sunday week-endings on/after `forecast_date`: `+1` **2026-08-23**
  (`days_from_anchor` **8**), `+2` **2026-08-30** (**15**), `+3` **2026-09-06** (**22**), `+4`
  **2026-09-13** (**29**). `+0` ≡ `anchor_date`, so cumulative = anchor + running sum of increments.
* **The `+1` increment spans 8 days, not 7** (2026-08-16 … 2026-08-23); `+2`…`+4` span 7 days each.
  Forced by the requirement that the increments tile `[anchor_date, horizon]` so that
  `cumulative = anchor + Σ new`. It matters when reading the CSV: the `+1` new-case median of **805 is
  704 on a 7-day-equivalent basis**. All weekly-equivalents are printed in §4.
* `current_week_ending` (late reporting) = **2026-08-16** — the most recent reporting week
  (2026-08-10 … 2026-08-16) has ended as of `forecast_date`, but only **6 of its 7 days** are observed
  and the anchor sits one day inside it. Deliberately *not* set equal to `anchor_date`: the cohort is
  the week, and at the anchor it is maximally right-truncated (mean cohort age **2.00 days**, §7).

### 2.2 Affected countries

**DRC and Uganda.**
* **DRC**: active, *growing* transmission — ~94 confirmed cases/day over the last six observed days.
* **Uganda**: chain **contained but not formally closed**. Last new confirmed case **2026-06-21**
  (58 days before `forecast_date`), 37 consecutive *observed* zero reporting days to 2026-07-28,
  **0** active contacts under follow-up, **0** current admissions, all 20 cases resolved (18
  recoveries + 2 deaths), 821 of 831 listed contacts completed 21-day follow-up. The 42-day WHO
  threshold measured from the last case report was passed on ~2026-08-02, but the repo contains no
  end-of-outbreak declaration, so under the brief's "contained-but-not-closed still counts" rule
  Uganda stays in the affected set. The residual risk mechanism is now almost entirely *fresh
  importation from DRC* — and that pressure has risen this round, not fallen.
* No medevac-only country qualifies.

### 2.3 Anchors

| country | metric | anchor value | source |
|---|---|---|---|
| DRC | cases | **4,945** | `DRC_numerical_data_daily.csv`, 2026-08-15 (INSP sitrep n°93) |
| DRC | deaths | **2,325** | same row |
| Uganda | cases | **20** | `numerical_data_uganda_cases.csv`, 2026-07-28, carried forward 18 d |
| Uganda | deaths | **2** | `numerical_data_uganda_numerical_values.csv`, 2026-07-28, carried forward |

Carrying Uganda forward to 2026-08-15 is required to keep one `anchor_date` across all five CSVs and
is justified by 37 consecutive observed zero days, 0 active contacts and 0 admissions. It is
nonetheless an *assumption*, and it is priced: the Uganda importation hazard in §4 is set from the
**midpoint** of the full-elapsed and observed-only Jeffreys estimates, and Uganda's reporting rate in
§6 is nudged **down** (0.862 → 0.849) because the dashboard staleness has grown 14 d → 21 d.

Neighbour set = (DRC ∪ Uganda land borders) minus the affected set: **Republic of the Congo, Central
African Republic, South Sudan, Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya** (9). Unchanged,
because the affected set is unchanged.

Intervals throughout: 50% = 25th/75th, 90% = 5th/95th, ascending everywhere.

### 2.4 Scoring the prior — the reason everything moves this week

The 2026-08-11 run's `+1` horizon was 2026-08-16; the repo now runs to 2026-08-15, i.e. **7 of that
window's 8 days are observed**. Two columns below: what is observed at 08-15, and the naive ×8/7
extrapolation to the full window.

| quantity | prior median [50%] (90%) | observed to 2026-08-15 | ×8/7 to 08-16 | verdict |
|---|---|---|---|---|
| DRC cumulative confirmed cases @ +1 | 4,744 [4,646–4,862] (4,536–5,096) | **4,945** | — | **above hi50 already, one day early**; inside 90% |
| DRC cumulative confirmed deaths @ +1 | 2,179 [2,132–2,237] (2,079–2,365) | **2,325** | — | **above hi50 already**; barely inside 90% |
| DRC new confirmed cases, 8-d block | 535 [437–653] (327–887) | **736 in 7 days** | 841 | **above hi50**, near hi90 |
| DRC new confirmed deaths, 8-d block | 263 [216–321] (163–449) | **409 in 7 days** | 467 | **already ≈ hi90 with a day to run — a miss** |

**Diagnosis (reproduced by the evidence script).** The prior's central claim was that the epidemic had
turned, built on w/e 2026-08-09 read as "407 cases over 6 observed days → 475 scaled ×7/6". The week
is now complete: **579**. The ×7/6 scaling under-read the completed week by **+21.9%** on cases and
**+24.7%** on deaths, because the six observed days contained a three-day sitrep outage (08-05, 08-06,
08-07 published no usable confirmed counts) and the seventh day, 2026-08-09, delivered the catch-up
(+172 cases, +95 deaths in one day against a 59/day four-day block before it). Once the catch-up is
inside the week, w/e 08-09 is a clean obs-to-obs difference and the "turn" disappears.

Four material revisions follow, each documented at its point of use:

1. **Growth read: 0.9265/week decline → 1.1024/week growth** (§3.3). Rt proxy 0.84 → **1.23**. The
   central path now grows.
2. **Turning-point regimes re-anchored on a growing regime** with restated thresholds (§5);
   `reacceleration` 0.15–0.18 → **0.18–0.24**, `peak_decline` 0.18–0.20 → **0.11–0.18**.
3. **Underreporting revised down and widened** for DRC cases (0.625 → **0.593**), because the lag-7
   reported death:case ratio rose 0.5112 → **0.5524** and investigations per confirmed case fell
   3.40 → **2.97** while weekly incidence rose ~22% (§6).
4. **Spillover raised** (ANY imported by +4: 0.234 → **0.293**), from a much higher simulated DRC path
   (ΔE₄ 1.906 → **2.917** thousand cases) partly offset by one more zero week banked into the Jeffreys
   hazard constant (c_ref 0.0371 → **0.0319**) (§8).

**Method lesson applied symmetrically.** The failure mode was over-trusting a scaled *partial* week.
This round's `L₀` is *not* set to the scaled partial week alone; it is an ensemble that also carries
the last complete week (§3.4), and the numbers intervals carry a **two-sided** regime-break branch
(the prior's was upward-only) so that the downside of over-reading the new partial week is priced too.

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen (three artifacts, all handled explicitly)

**(a) The 2026-08-06 row is a parse artifact and is dropped.** It reads
`DRC,2026-08-06,5,53,3,4,,2,` — cumulative confirmed cases of 5 and deaths of 53 against 3,973 and
1,801 two days earlier. `DRC_numerical_data_daily_metadata.json` shows it came from an
`insp_gap_fallbacks` PDF-grid extraction of sitrep n°84 (`SITREP_MVEBDB_084_060826.pdf`). Dropped by
the monotonicity screen.

**(b) The 2026-08-12 / 08-13 / 08-14 rows have two indicator labels transposed, and are repaired.**
The metadata stores, for those three PDF-grid fallback days (sitreps n°90, n°91, n°92):

| date | cases | filed as "recovered" | filed as "deaths" |
|---|---|---|---|
| 2026-08-12 | 4,665 | 2,184 | 634 |
| 2026-08-13 | 4,727 | 2,214 | 749 |
| 2026-08-14 | 4,843 | 2,272 | 777 |

The bracketing rows are correctly parsed: 2026-08-11 (from the maintained per-indicator CSVs) has
deaths 2,128 and recovered 918; 2026-08-15 (sitrep n°93) has deaths 2,325 and recovered 1,040.
Cumulative recovered cannot fall from 918 to 634, and cannot jump to 2,184 and back down to 1,040.
The column filed as "recovered" is therefore **cumulative confirmed deaths** (2,128 → 2,184 → 2,214 →
2,272 → 2,325, daily increments +56 / +30 / +58 / +53, entirely in line with +95 / +50 / +67 on
08-09…08-11), and the column filed as "deaths" is a third indicator (634 / 749 / 777 is the shape of
the suspects-in-isolation stock, which was 570 on 08-11). The repair sets deaths from the transposed
column and drops recovered for those three days.

**Robustness (§8 of the evidence script): the repair changes nothing that matters.** Both weekly
totals used for growth estimation are obs-to-obs differences between *correctly parsed* endpoints —
w/e 08-09 uses 08-02 → 08-09, and the partial w/e 08-16 uses 08-09 → 08-15. The repair only affects
the intra-week daily shape, i.e. the log-linear fits, not the weekly series or the anchor.

**(c) The 2026-07-22 batch is still de-spiked.** Daily new confirmed 2026-07-20 → 07-23: 50, 63,
**369**, 68; deaths 32, 34, **236**, 40. Against the neighbour-day baseline (60.3 cases / 35.3 deaths)
the excess is **+309 confirmed cases and +201 confirmed deaths**, with an implied batch CFR of
236/369 = 0.640 — a retrospective reclassification of community deaths, not a transmission event. All
growth estimation uses the de-spiked series. The batch also calibrates the forward backlog term: 309
cases and 201 deaths over ~13 outbreak weeks ⇒ ~24 cases and ~15 deaths/week of *historic* backlog;
the forward term is set ~30% above that (0.15 × Gamma(2, 105) ⇒ 31.5 cases/wk; 0.15 × Gamma(2, 68) ⇒
20.4 deaths/wk) because the epidemic is now ~22% larger per week than when the batch occurred.

### 3.2 De-spiked weekly series (week ending Sunday) — the headline finding

| week ending | new confirmed cases | wk/wk | new confirmed deaths | wk/wk | deaths ÷ same-week cases |
|---|---|---|---|---|---|
| 2026-06-28 | 255.5 | — | 112.5 | — | 0.440 |
| 2026-07-05 | 320.5 | 1.254 | 141.5 | 1.258 | 0.441 |
| 2026-07-12 | 339.0 | 1.058 | 198.0 | 1.399 | 0.584 |
| 2026-07-19 | 460.0 | 1.357 | 248.0 | 1.253 | 0.539 |
| 2026-07-26 | **530.3** (raw 839) | 1.153 | **269.3** (raw 470) | 1.086 | 0.508 |
| 2026-08-02 | **540.0** | 1.018 | **270.0** | 1.002 | 0.500 |
| 2026-08-09 | **579.0** | **1.072** | **304.0** | **1.126** | 0.525 |
| 2026-08-16 | **658.0** (564 over 6 obs. days ×7/6) | **1.136** | **366.3** (raw 314) | **1.205** | 0.557 |

(w/e 06-28 and 07-05 use one interpolated endpoint each; every later week is an exact obs-to-obs
difference except the ×7/6 scaling of the final partial week.)

**The series never turned.** Six consecutive weeks of growth, geometric mean
(658/320.5)^(1/6) = **1.1274/week** — a doubling time of ln2/ln(1.1274) = **5.8 weeks** — with no
deceleration trend in the ratios. Deaths have grown *faster* than cases for two consecutive weeks
(1.126, 1.205 against 1.072, 1.136).

Growth diagnostics (Wallinga–Lipsitch gamma Rt proxy, `Rt = (1 + rθ)^k` with the reviewed EVD
generation time mean 15.4 d, SD 9.3 d ⇒ k = 2.742, θ = 5.616 d):

| window | geometric weekly growth (cases) | Rt proxy | deaths wk growth |
|---|---|---|---|
| 1 week | **1.1364** | **1.307** | 1.2050 |
| 2 weeks | 1.1039 | 1.233 | 1.1648 |
| 3 weeks | 1.0745 | 1.166 | 1.1080 |
| 4 weeks | 1.0936 | 1.209 | 1.1024 |
| 6 weeks | 1.1274 | 1.286 | 1.1718 |

Log-linear fits to the de-spiked daily series ending 2026-08-15: last 14 d r = +0.0392/day (×1.316/wk,
level 103.6/day) — **discarded**, because the 14-day window straddles the flat-allocated 08-05…08-08
outage block followed by the 08-09 catch-up, which manufactures slope; last 21 d **r = +0.0136/day
(×1.100/wk)**; last 28 d **r = +0.0097/day (×1.070/wk)**. Trailing means: 7-day 105.1/day
(contaminated upward by the 08-09 catch-up), 6-day 08-10…08-15 **94.0/day**.

### 3.3 Is the acceleration real, or an artifact? (real, with one residual caveat)

Evidence it is **real**:

* **Both weekly totals bracketing the outage are clean obs-to-obs differences.** w/e 08-02 (540) and
  w/e 08-09 (579) each use two correctly-parsed cumulative endpoints; the outage and its catch-up both
  fall *inside* w/e 08-09, so intra-week redistribution cannot move the weekly total. The +7.2% step
  is not an artifact.
* **The six observed days of w/e 08-16 are complete and clean** — 68, 117, 99, 62, 116, 102, no gaps,
  no spikes, mean 94.0/day against 82.7/day for the completed previous week (+13.7% on a per-day
  basis, which is the same signal as the ×7/6 weekly number and does not depend on the scaling).
* **The isolation stock did not drain after all.** The prior read 780 → 595 as an emptying ward. With
  three more days: 595 (08-08) → 704 → 716 → **570** (08-11). It is noisy in a 570–716 band against
  690–780 in late July, i.e. roughly flat *while weekly incidence rose 22%* — isolation capacity per
  weekly case has fallen from ~1.3 to ~0.95. That is a capacity constraint, not a receding epidemic.
* **Deaths accelerated independently of cases** (1.126, 1.205), and death confirmation runs through a
  different stream (post-mortem swabbing / safe burial) than case confirmation.
* Mid-outbreak resurgence after an apparent decline is a documented EVD pattern, not an anomaly
  (J R Soc Interface 2020's "incline / oscillating I / oscillating II / decline" decomposition of the
  2019 DRC resurgence; Chowell's sub-epidemic framework exists precisely to represent it).

Residual caveat that keeps the bands wide:

* w/e 08-16 is still a **6-of-7-day** week, scaled ×7/6. The day-of-week diagnostic (28-day means:
  Mon 72.0, Tue 90.2, Wed 75.0, Thu 67.7, Fri 86.5, Sat 90.0, Sun 91.8) says the missing Sunday is if
  anything an *above*-average day, so ×7/6 is mildly conservative rather than optimistic — but the
  diagnostic itself is built partly on flat-allocated block days and is not strong.
* This outbreak demonstrably does bulk retrospective reclassification (+309/+201 on 07-22).
* The Epidemics 2019 DRC paper's warning stands in both directions: delay-adjusted nowcasts fail
  "when the reported incidence abruptly changed over time".

**Adopted current-regime estimate ĝ = 1.1024/week** — an ensemble over trailing windows (RAPIDD:
Bayesian model averaging beats any single window), combined in logs, with the artifact-contaminated
14-day fit excluded:

```
0.25 x ln(1.1364) = 0.25 x 0.127860 = +0.031965    # 1-week ratio
0.25 x ln(1.1039) = 0.25 x 0.098860 = +0.024715    # 2-week ratio
0.15 x ln(1.0745) = 0.15 x 0.071862 = +0.010779    # 3-week ratio
0.10 x ln(1.0936) = 0.10 x 0.089475 = +0.008948    # 4-week ratio
0.15 x ln(1.1000) = 0.15 x 0.095310 = +0.014297    # 21-day log-linear fit
0.10 x ln(1.0700) = 0.10 x 0.067659 = +0.006766    # 28-day log-linear fit
                                sum  = +0.097470 -> g_hat = 1.1024  (Rt proxy 1.229)
```

### 3.4 Adopted latent current weekly level L₀ = 660/week (94.3/day)

An ensemble, deliberately *not* the scaled partial week alone (that is exactly the error the prior
made in the other direction):

```
0.30 x 676   # w/e 08-16 scaled (658) advanced 2 d to the anchor at g_hat: 658 x 1.10^(2/7)
0.30 x 658   # w/e 08-16 scaled, taken at face value with no advance
0.30 x 637   # last COMPLETE week (579) advanced one week at ~1.10
0.10 x 736   # trailing 7 days 08-09..08-15 (contaminated upward by the 08-09 catch-up)
             -> 202.8 + 197.4 + 191.1 + 73.6 = 664.9  ->  adopted 660
```

### 3.5 CFR diagnostics (all from the repo, anchor 2026-08-15)

| estimator | value | one week ago |
|---|---|---|
| naive cumulative, 2325/4945 | **0.4702** | 0.4552 |
| lag-adjusted, deaths(t)/cases(t−5 d) = 2325/4449 | 0.5226 | 0.4946 |
| lag-adjusted, deaths(t)/cases(t−7 d) = 2325/4209 | **0.5524** | **0.5112** |
| lag-adjusted, deaths(t)/cases(t−10 d) = 2325/4032 | 0.5766 | 0.5438 |
| lag-adjusted, deaths(t)/cases(t−14 d) = 2325/3748 | 0.6203 | 0.5988 |
| resolved outcome, D/(D+R) = 2325/3365 | **0.6909** | 0.6983 |
| cases with no recorded outcome | 1580/4945 = **31.95%** | 34.8% |
| investigations per confirmed case | 14673/4945 = **2.97** | 3.40 |
| weekly deaths ÷ same-week cases, last four weeks | 0.508, 0.500, 0.525, 0.557 | — |

Naive CFR has risen 0.4552 → 0.4702 in a week and the 7-day-lagged ratio 0.5112 → 0.5524. Outcome
ascertainment has *improved* (34.8% → 31.95% with no recorded outcome; recoveries 30.5/day). The
resolved-outcome 0.691 remains close to the WHO ERT's 70.8%, but with 32% of cases unresolved and
*Clin Infect Dis* 2020's 44%-unreported-survival result it is not trustworthy in either direction.
It sits far above the BDBV historical band of 0.30–0.50 (CEPI), which is the main quantitative lever
in §6.

**φ** (the coefficient in `deaths_week = φ·(0.60·cases_week + 0.40·cases_{week−1})`) solved from the
de-spiked weekly series: **0.5363** (w/e 07-26), **0.5036** (08-02), **0.5396** (08-09), **0.5848**
(08-16). Mean of the last two = 0.562; adopted **φ₀ = 0.560** with a −0.002/week reversion toward the
four-week mean of 0.541.

### 3.6 Uganda

20 confirmed, 2 deaths, 18 recoveries — every case resolved; realised CFR 2/20 = 0.10. 15 of 20 were
importations, 5 locally acquired. Last case **2026-06-21** (DRC cumulative that day: 1,048). Since
then DRC has added **3,897** confirmed cases with **zero** Uganda importations, while contact tracing
completed (821/831 finished 21-day follow-up, 0 active), 594/604 alerts verified, 5,465 travellers
screened, 2,482 persons tested.

Two Jeffreys estimates of the current weekly importation hazard from 0 events bracket the truth:
**0.5/(8.29 + 1) = 0.0538/week** over the full elapsed window since the last case, and
**0.5/(5.29 + 1) = 0.0795/week** over the window for which zero reporting is actually *observed* (the
dashboard is byte-frozen at 2026-07-28 and is now **21 days stale**). §4 adopts the midpoint
**0.067** — unobserved time is not credited as full evidence, but the containment indicators are.

Cross-check in the per-case framing used for the neighbours in §8: exposure since the last Uganda case
is 3.897 thousand DRC cases with zero events, so the Jeffreys posterior-predictive four-week
probability is `1 − (1 + 3.20/3.897)^(−0.5) = 0.259` against the simulation's **0.271** — the two
constructions agree to ~1 percentage point.

---

## 4. Deliverable 3.1 — Numbers

**Model** (reactive, few-parameter, fitted to the recent window per the RAPIDD lesson; simulated at
*daily* resolution so the ragged 8-day `+1` window needs no fudge):

```
log weekly growth follows an AR(1) reverting to an uncertain long-run drift
  x1      ~ N(log 1.090, 0.100)        # first step hedged DOWN from g_hat = 1.1024
  m       ~ N(log 1.035, 0.095)        # long-run drift: sub-exponential damping + response
  x_{k+1} = 0.62 x_k + 0.38 m + N(0, 0.090)
  shock (TWO-SIDED, uncertainty not a central assumption):
     with prob 0.10 an UP break   (+0.08..+0.28 in log, decay 0.72/wk) from a random week
     else with prob 0.10 a DOWN break (-0.26..-0.07 in log, decay 0.80/wk)
  L0      ~ LN(log 660, 0.095)         # latent reported weekly incidence at the anchor
  lambda(t) = (L0/7) * exp(cumsum of the per-day log growth), t = 1..29 days
observation
  A_k     = ascertainment random walk, sigma_step = 0.5 * CV(rho_DRC,cases) = 0.1122  [links to 3.4]
  backlog = 1{U < 0.15 * w_k} * Gamma(2, 105) cases     (w_k = window length / 7)
  cases_k ~ NegBin(size 20) around sum_{t in block k} lambda(t) * A_k + backlog
deaths
  phi_k   ~ N(0.560, 0.048) - 0.002k, clipped [0.28, 0.80]
  deaths_k~ NegBin(size 24) around phi_k * sum_{t in block k}[0.60 lambda(t) + 0.40 lambda(t-7)]
            * A_k + death-batch
```

**Why the death lag is only ~3 days (new this round).** The 0.60/0.40 blend has a mean lag of
0.40 × 7 = **2.8 days** between a reported case and its reported death. That looks short against the
Lancet ID 2024 review's **symptom-onset-to-death of 9.3 d** — until one notes that *case reporting is
itself delayed by about the same amount here* (§7 puts onset→confirmed-report at ~9.6 d, consistent
with an isolation stock of ~640 divided by ~94 confirmations/day ≈ 6.8 days of laboratory queue plus
~3 days onset→presentation). The two delays very nearly cancel, leaving only a few days of net
report-to-report lag. The empirical φ solve in §3.5 confirms this: with this blend, φ is stable in
0.50–0.58 across four weeks, which a badly-specified lag would not produce.

Sanity check on the anchor week: `0.560 × (0.60 × 660 + 0.40 × 579) = 0.560 × 627.6 = 351` deaths per
week against the observed **366** scaled — a 4% under-read, deliberately, because the observed number
rests on the scaled partial week.

**No turning point is imposed**: the median grows because the AR(1) drift produces that from a growing
starting ratio, and §5 supports it. Both shock branches are *uncertainty*, not central assumptions.

**Central path (medians, DRC).**

| horizon | window | new cases | 7-day-equiv | new deaths | 7-day-equiv | cum cases | cum deaths | cum CFR |
|---|---|---|---|---|---|---|---|---|
| anchor | — | — | (660) | — | (366) | 4,945 | 2,325 | 0.4702 |
| +1 (08-23) | 8 d | **805** | 704 | **442** | 387 | **5,750** | **2,767** | 0.4812 |
| +2 (08-30) | 7 d | **757** | 757 | **410** | 410 | **6,507** | **3,177** | 0.4882 |
| +3 (09-06) | 7 d | **801** | 801 | **435** | 435 | **7,308** | **3,612** | 0.4943 |
| +4 (09-13) | 7 d | **839** | 839 | **456** | 456 | **8,147** | **4,068** | 0.4993 |

Arithmetic: 4945 + 805 = 5750, +757 = 6507, +801 = 7308, +839 = 8147 ✓;
2325 + 442 = 2767, +410 = 3177, +435 = 3612, +456 = 4068 ✓.
Weekly-equivalent path 660 → 704 → 757 → 801 → 839 is **+6.2%/week on average** (median `a₄` =
1.0666), materially *gentler* than the ĝ = 1.1024 point estimate: the generalized-growth literature
(mean deceleration p = 0.59 across West African Ebola districts) says forward growth should be damped,
and the response is scaling with no pharmaceutical lever available (CEPI: no licensed BDBV vaccine).

**CFR.** The implied cumulative CFR drifts 0.4702 → **0.4812 → 0.4882 → 0.4943 → 0.4993** — inside the
BDBV historical band (CEPI 0.30–0.50) at every horizon, though now near its top edge, and well below
both the North Kivu naive 0.67 (CDC MMWR) and this outbreak's own resolved-outcome 0.691. The
*incremental* reported death:case ratio over the forecast window is 1743/3202 = **0.544**, which is the
observed lag-7 ratio, not an assumption. **Corrected for the §6 ascertainment gap the implied true CFR
is 0.544 × ρ_cases/ρ_deaths = 0.544 × 0.593/0.692 = 0.466** — comfortably mid-band. That is the
quantitative link between this deliverable and §6: the reported CFR is high *because cases are less
completely reported than deaths*, not because BDBV has become more lethal.

**Bands** are taken on the *cumulative increment* (so cumulative ≥ anchor everywhere) and the median
cumulative is re-set to anchor + Σ median weekly-new exactly. Cumulative-case 90% width widens
**814 → 1,411 → 2,247 → 3,424**; the `+4` cumulative-case 90% interval is **6,974–10,398**. New-count
90% width widens monotonically in both absolute (814 → 924 → 1,187 → 1,519 cases) and relative terms
(2.65 → 3.19 → 3.99 → 5.17), and likewise for deaths (2.58 → 3.06 → 3.70 → 4.74) — no dip this round,
because the two-sided shock makes the +2 block genuinely wider than +1 despite +1 being 8 days long.
The `+1` case interval (492–1,306) is deliberately wide because `unreported_this_week` for DRC cases
is 0.940 (§7), because the current week is again only 6/7 observed, and because both shock branches
load the tails.

**Uganda.** Weekly importation hazard `1 − (1 − 0.067)^(w_k·(Λ_k/L₀)^0.55)` — a 6.7% baseline weekly
probability of ≥1 new confirmed case (§3.6), scaled by the *simulated* DRC incidence so the two
countries move together; because DRC incidence is now rising, the scaling is now slightly **above** 1
(the opposite of last round). Onward transmission is heavily damped by demonstrated containment, but
the cluster-size tail is deliberately fat (30% of seeded weeks draw Poisson(2.2) extra cases rather
than Poisson(0.25)) because a fresh importation would land in a district whose contact register is
closed. Deaths use a drawn CFR ~ Beta(2.5, 7.5) (median 0.234, 5–95% 0.052–0.508) spanning Uganda's
realised 2/20 = 0.10 (Jeffreys Beta(2.5, 18.5), mean 0.12) and the BDBV historical 0.30–0.50.

Medians are 0 new cases and 0 new deaths at every horizon (cumulative stays 20 / 2), with
non-degenerate upper bounds: new-cases hi90 = 1 at every horizon; cumulative-cases hi90 21/22/23/23;
cumulative-deaths hi90 2/3/3/3. **4-week P(≥1 new confirmed case in Uganda) = 0.271** — matching
1 − continued_trend(+4) = 1 − 0.73 in §5, from the same draws. New-*deaths* hi90 is honestly 0 at every
weekly horizon: with P(≥1 case in a single week) ≈ 0.07 and a median CFR of 0.23,
P(≥1 fatal confirmed Uganda case in one week) ≈ 0.017, well below 0.05, so 0 *is* the 95th percentile.
The risk is carried where it is real — the cumulative band from +2 onward.

---

## 5. Deliverable 3.2 — Turning points

**Design choice retained: regimes are classified on the *latent* transmission path, not on the noisy
simulated report counts.** Classifying on observed weekly counts lets one noisy week or a backlog
batch masquerade as a turn — precisely the brief's "separate reporting artifacts from real turns", and
precisely the error the prior round made.

Let `a_k = (Λ_k/Λ_0)^(1/k)` be the realised geometric **weekly** growth of latent incidence from the
anchor to horizon k (each block carries exactly one week of log growth, so no window correction is
needed), and let `e_{k+1}` be the growth ratio of the *next* step — the "is it still falling beyond the
endpoint?" test that makes `peak_decline` mean *sustained*.

**Interpretation note, stated because it drives the numbers.** The current regime is *growth at
ĝ = 1.1024/week*. `continued_trend` is therefore anchored on that measured regime, and the other three
regimes are departures from it. Endpoint classification (net change at the end of +k vs now), mutually
exclusive and exhaustive:

| regime | rule | reading |
|---|---|---|
| `reacceleration` | `a_k ≥ 1.17` | growth is materially faster than the present ~+10%/week |
| `continued_trend` | `1.03 ≤ a_k < 1.17` | the present growth regime persists (band ≈ ±6.4% in log, symmetric about ln ĝ) |
| `peak_decline` | `a_k < 1.00` **and** `e_{k+1} ≤ 0.98` | net decline from the anchor **and** still falling at the endpoint |
| `plateau` | everything else, i.e. `a_k < 1.03` and not `peak_decline` | growth stalls to near-flat, or a dip that has already stopped falling (up-then-down → plateau, per the brief) |

Empirical support for the edges: of the seven most recent completed weekly ratios (1.254, 1.058, 1.357,
1.153, 1.018, 1.072, 1.136), **four** fall inside [1.03, 1.17), **two** are ≥ 1.17 and **one** is below
1.03 — a naive empirical split of 0.57 / 0.29 / 0.14, which the simulation reproduces after the
downward hedge on `x1` and the two-sided shock. The empirical sd of the log weekly ratios is **0.1014**,
which is why `σ(x1) = 0.100`.

**DRC cases:** continued_trend **0.46 / 0.47 / 0.47 / 0.46**; reacceleration **0.24 / 0.21 / 0.19 /
0.18**; plateau 0.19 / 0.19 / 0.19 / 0.18; peak_decline **0.11 / 0.13 / 0.15 / 0.18**;
`any_substantial_change` **0.54 / 0.53 / 0.53 / 0.54**. Persistence of the measured *growing* regime is
the modal outcome at every horizon, matching §4's growing median (median `a_k` = 1.090 / 1.080 / 1.072 /
1.067, all inside [1.03, 1.17)). Growth-side mass (`continued_trend` + `reacceleration`) is **0.70 at
+1 falling to 0.64 at +4**, and `peak_decline` rises **0.11 → 0.18** as the horizon lengthens — the
correct shape: a response with no vaccine bends a curve over weeks, not days. `reacceleration` at 0.24
at +1 is the direct price of two of the last seven weekly ratios exceeding 1.17. The profile is
deliberately **non-monotone-free but shallow** (continued_trend 0.46 → 0.47 → 0.47 → 0.46): at +1 the
single-week ratio spread dominates, at +3/+4 the drift takes over, and the two roughly cancel.

**DRC deaths:** continued_trend 0.59 / 0.56 / 0.55 / 0.53; `any_substantial_change`
**0.41 / 0.44 / 0.45 / 0.47** — **below the case value at every horizon** (0.54 / 0.53 / 0.53 / 0.54),
and mechanically so: the death path is a lagged 0.60/0.40 blend of the case path, which mutes near-term
change (reacceleration 0.18 at +1 against 0.24 for cases).

**Uganda** (baseline regime = zero transmission, 58 days at `forecast_date`): `continued_trend` = no new
confirmed case at all through +k; `reacceleration` = ≥2 cases in the endpoint week; `peak_decline` = a
resurgence that peaked (max ≥3) and has more than halved by the endpoint; `plateau` = a contained blip.
Cases: continued_trend **0.91 / 0.85 / 0.79 / 0.73** (⇒ 4-week P(≥1 case) = 0.27, matching §4's
simulated 0.271). Deaths: 0.96 / 0.93 / 0.91 / 0.89, again ≤ cases at each horizon. All 40 rows per
country sum correctly and every value is interior (min 0.01, max 0.96).

---

## 6. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-08-15)

**Interpretation note.** The brief's "Uganda ≤ DRC" is applied to **underreporting** (Uganda's
underreporting_rate ≤ DRC's, equivalently Uganda's reporting_rate ≥ DRC's). The opposite literal
reading would contradict every indicator in the repo (Uganda: 98.8% of listed contacts completed
21-day follow-up, 98.3% of alerts verified, 100% of cases with a resolved outcome; DRC: 2.97
investigations per confirmed case, 32.0% of confirmed cases with no recorded outcome, and a +309-case
retrospective batch on 07-22). Flagged so the choice is auditable — same convention as prior runs.

**Triangulation for DRC cases.** With reported deaths ÷ reported cases on a 7-day lag =
2325/4209 = **0.5524** (up from 0.5112 last week), and writing that ratio as
`(ρ_deaths · CFR_true)/ρ_cases`:

| assumed CFR_true | assumed ρ_deaths | implied ρ_cases |
|---|---|---|
| 0.45 | 0.65 | 0.530 |
| 0.50 | 0.65 | 0.588 |
| 0.50 | 0.70 | 0.634 |
| 0.55 | 0.70 | 0.697 |
| 0.55 | 0.75 | 0.747 |
| 0.60 | 0.75 | 0.815 |

CFR_true is bounded below by the BDBV historical 0.30–0.50 (CEPI) and above by the West Africa
outcome-based 0.708 (WHO ERT); the new-variant status and the 44%-unreported-outcomes result widen
rather than shift it. Taken alone this triangulation points at ρ_cases ≈ **0.53–0.70** — the whole
window has shifted down about 0.05 from last week purely because the observed ratio rose.

**Signals, and why the adopted median falls to 0.593 from the prior run's 0.625:**

* **The lag-7 death:case ratio rose 0.5112 → 0.5524** while nothing suggests BDBV became more lethal.
  Mechanically that is a widening case-vs-death ascertainment gap.
* **The detection-ceiling story is back.** Last week's case for revising ρ *up* rested on a draining
  isolation stock and a stalled investigation queue. With three more days the isolation stock is flat
  in a 570–716 band **while weekly incidence rose 22%** — isolation slots per weekly case fell ~1.3 →
  ~0.95. And **investigations per confirmed case fell 3.40 → 2.97** (14,673 ÷ 4,945): surveillance
  effort is not keeping pace with the epidemic.
* Against that: **outcome ascertainment improved** (cases with no recorded outcome 34.8% → **31.95%**;
  recoveries 30.5/day). This is why ρ is revised down only ~0.03 rather than sharply.
* The **community-death channel is demonstrably retrospective** (the 07-22 batch was death-heavy,
  batch CFR 0.640).
* **External calibration**: PLOS NTD 2018 Sierra Leone district reporting rates of **0.27–0.68** early,
  rising to ≥0.83 late. A DRC epidemic at week ~14 that is *still growing*, in an access-constrained
  province, belongs in the middle of that range, not the top.

**Adopted (Beta distributions fitted to a target median and 5/95 percentiles, comonotone across
country × metric via one shared uniform so the transforms stay coherent draw-by-draw):**

| country | metric | Beta(a,b) | reporting_rate median [50%] (90%) | underreporting_rate median | factor median (90%) |
|---|---|---|---|---|---|
| DRC | cases | (7.61, 5.32) | **0.593** [0.498–0.684] (0.363–0.798) | 0.407 | **1.69** (1.25–2.76) |
| DRC | deaths | (9.41, 4.36) | **0.692** [0.603–0.772] (0.469–0.866) | 0.308 | **1.45** (1.15–2.13) |
| Uganda | cases | (12.58, 2.49) | **0.849** [0.780–0.905] (0.660–0.958) | 0.151 | **1.18** (1.04–1.52) |
| Uganda | deaths | (13.50, 1.71) | **0.904** [0.845–0.947] (0.735–0.983) | 0.096 | **1.11** (1.02–1.36) |

Deaths above cases in both countries: EVD deaths are found by post-mortem swabbing and safe-burial
teams even when the illness never reached the system, and the death-heavy 07-22 batch is direct
evidence that this stream eventually lands. Uganda is nudged **down** (0.862 → 0.849 cases,
0.912 → 0.904 deaths) despite eight clean weeks, because the dashboard is byte-frozen and now 21 days
stale — "no news" is weaker evidence than it looks, and it is one week weaker than last round. No
reporting_rate reaches 1.0 (max hi90 = 0.983). All three quantities are carried through the *same*
quantiles of the *same* distribution, so `underreporting_rate` = 1 − reversed reporting-rate quantile
and `underreporting_factor` = 1/reversed quantile exactly (verified to 2e-3 / 1e-2 in the validator).

DRC's case interval also **widened**: CV(ρ_DRC,cases) 0.201 → **0.224**, 90% width 0.411 → **0.435**.
That widening is not cosmetic — it feeds directly into the numbers intervals (§9.2).

---

## 7. Deliverable 3.5 — Late reporting (w/e 2026-08-16 cohort)

**Cohort definition (it drives the magnitudes, so it is stated explicitly):** the true cases (resp.
deaths) *occurring* — illness onset / date of death — in **2026-08-10 … 2026-08-16**.
`unreported_this_week` is the share of that cohort not yet in the reported confirmed count **as of the
anchor, 2026-08-15**. Because the anchor falls one day *inside* the week, the cohort's last day has not
even occurred at the as-of instant and its mean age is **2.00 days**. High values are structural, not
alarmist.

**Construction** (closed-form version of the *Nowcast-It* reverse-time-hazard right-truncation
formalism):

```
R(t)                 = rho * (1/7) * sum_{onset o in the week} F_Gamma(t - o ; mu, CV)   (F = 0 for t <= o)
unreported_this_week = 1 - R(anchor)
late_report_+k       = R(h_k) - R(h_{k-1})
still_unreported_+k  = 1 - R(h_k)
```

ρ is drawn from the **same §6 posterior** — this is what ties the two deliverables together. Delay
priors (Gamma), each justified from the repo plus the North Kivu benchmark of 11.6 d:

| series | μ prior | CV | justification |
|---|---|---|---|
| DRC cases | N(**9.6**, 2.6) d | 0.72 | isolation stock ≈ 640 ÷ ≈94 confirmations/day = **6.8 d of laboratory queue**, plus ~3 d onset→presentation. Shortened from last round's 9.8 because the daily sitrep pipeline ran without a gap 08-08…08-15; still below the North Kivu 11.6 d because this response publishes a daily national sitrep |
| DRC deaths | N(6.9, 2.1) d | 0.85 | in-facility deaths report within a day or two; community deaths need a post-mortem swab — hence the fatter tail |
| Uganda cases | N(7.0, 2.5) d | 0.65 | conditional on ≥1 true case occurring; its point forecast for the week is zero |
| Uganda deaths | N(5.0, 2.0) d | 0.80 | same, with in-facility detection |

Headline medians:

| country / metric | unreported now | late +1 | +2 | +3 | +4 | still unreported +4 |
|---|---|---|---|---|---|---|
| DRC cases | **0.940** | 0.293 | 0.147 | 0.058 | 0.021 | **0.420** |
| DRC deaths | **0.863** | 0.380 | 0.118 | 0.038 | 0.013 | **0.315** |
| Uganda cases | 0.885 | 0.520 | 0.160 | 0.041 | 0.010 | **0.154** |
| Uganda deaths | 0.769 | 0.543 | 0.100 | 0.023 | 0.006 | **0.097** |

The identities hold **exactly per draw** (algebraically the same random variable:
Σ late + still₊₄ = (R₄ − R₀) + (1 − R₄) = 1 − R₀). Because the median of a sum is not the sum of
medians, the published `late_report_fraction` medians are re-derived from the (u, still₊ₖ) ladder —
`late₊ₖ = still₊(k−1) − still₊k` with `still₊₀ ≡ u` — and each row's 50/90% limits rescaled by the same
factor, so the printed medians satisfy every identity to 3 dp. Checks:
DRC cases 0.293 + 0.147 + 0.058 + 0.021 = **0.519** and 0.940 − 0.420 = **0.520** ✓ (3-dp rounding);
DRC deaths 0.380 + 0.118 + 0.038 + 0.013 = 0.549 and 0.863 − 0.315 = 0.548 ✓;
Uganda cases 0.520 + 0.160 + 0.041 + 0.010 = 0.731 = 0.885 − 0.154 ✓;
Uganda deaths 0.543 + 0.100 + 0.023 + 0.006 = 0.672 = 0.769 − 0.097 ✓.

DRC's `unreported_this_week` is essentially unchanged (0.938 → 0.940): the truncation geometry is the
same (anchor one day inside the week, mean cohort age 2.0 d), the delay is slightly shorter, and ρ is
slightly lower — the two nearly cancel. **This is a statement about truncation, not about deterioration
in the response**, and it is the single most important caveat on reading the recent weekly numbers.

---

## 8. Deliverable 3.3 — Spillover

**Hazard model.** For neighbour *i*, `P(imported by +k) = E_draws[1 − (1 + w_i·ΔE_k/E)^(−α)]`, the
posterior-predictive of a Poisson hazard whose rate constant `c` carries a **Jeffreys Gamma(α = 0.5,
rate = E)** posterior fitted to the record of **zero importations among the nine neighbours to date**.
`ΔE_k` is the **incremental** exportation pressure (in thousands of confirmed cases) between the anchor
and horizon k, built from the *simulated* DRC weekly incidence path of §4 so that a faster-growing DRC
epidemic automatically raises every neighbour's probability:

```
kernel  KER = [0.15, 0.55, 0.85, 1.00, 1.00, ...]   # share of a week's cases that have produced a
                                                    # DETECTED importation m weeks later
                                                    # (travel + ~8.5 d incubation + confirmation)
dE_k = sum_j  w_j * ( KER[k-j] - KER[-j] )          # j <= 0: pre-anchor weeks
                                                    #   w/e 08-02 = 540, w/e 08-09 = 579,
                                                    #   anchor week w/e 08-16 = 658
     + sum_{j=1..k} Lambda_j * KER[k-j]
```

Subtracting `KER[-j]` removes the part of each pre-anchor week's hazard that had **already elapsed** by
the anchor. Resulting ΔE at the median path (thousands of cases): **0.638 / 1.355 / 2.118 / 2.917**
(against 0.511 / 1.010 / 1.474 / 1.906 last round — the whole increase is the higher simulated DRC
path). Local transmission uses `q_i · E[1 − (1 + w_i·ψ_k·ΔE_k/E)^(−α)]` with ψ = [0.15, 0.35, 0.62,
0.85] — a shift of roughly one serial interval (15.4 d, Lancet ID 2024) so an onward generation cannot
precede the importation. `q_i = P(≥1 onward generation | importation)`.

**Absolute calibration — anchored on the realised base rate, not intuition.** Elapsed exportation
pressure at the anchor is
`4.945 − [658×0.85 + 579×0.45 + 540×0.15]/1000 = 4.945 − 0.901 = 4.044` thousand cases. With
Σw = 3.875 the Poisson exposure is `E = 3.875 × 4.044 = 15.671` (thousand-case × weight units), and
zero importations have been observed over it. The Jeffreys posterior mean is
`c_ref = 0.5/15.671 = 0.03191` per 1,000 confirmed cases per unit w (last round 0.03706 — the fall is
exactly "one more zero week banked", the correct Bayesian direction, and it *partly offsets* the rise
in ΔE). The posterior-predictive retrospective check is
`1 − (1 + 3.875×4.044/15.671)^(−0.5) = 1 − 2^(−0.5) = 0.293`: we would have given a ~29% chance that at
least one of the nine had already recorded an importation, and observed the 71% branch.

**Connectivity weights w_i (relative, South Sudan = 1.00) and q_i — structural prior, evidence-based
where possible, flagged as a prior where not.** The active zone is eastern DRC / Ituri, which borders
Uganda and South Sudan; informal daily cross-border movement for trade, health care and family visits
is documented on that corridor (PLOS GPH: ~5,000 crossings per market day, ~2,000 on non-market days,
unofficial points of entry preferred precisely because they lack health screening); Rwanda, Tanzania
and Kenya are the principal onward African destinations; land crossings including unofficial ones are
the dominant EVD introduction pathway (Tanzania QRA 2022). `q_i` is lower where preparedness is
stronger (Rwanda 0.25, Kenya 0.22, Tanzania 0.28) and higher where health systems are weakest (South
Sudan 0.45, CAR 0.45). **Weights are unchanged from the prior round — nothing in this week's data
changes the corridor *ranking*; only the *level* moves, and it moves through ΔE.**

| neighbour | w | q | imported +1 | imported +4 | local +4 |
|---|---|---|---|---|---|
| South Sudan | 1.00 | 0.45 | 0.0198 | **0.0827** | 0.0322 |
| Rwanda | 0.77 | 0.25 | 0.0153 | 0.0656 | 0.0141 |
| Tanzania | 0.50 | 0.28 | 0.0100 | 0.0441 | 0.0106 |
| Kenya | 0.45 | 0.22 | 0.0090 | 0.0399 | 0.0075 |
| Burundi | 0.34 | 0.35 | 0.0069 | 0.0306 | 0.0092 |
| Central African Republic | 0.32 | 0.45 | 0.0065 | 0.0289 | 0.0111 |
| Republic of the Congo | 0.20 | 0.35 | 0.0040 | 0.0184 | 0.0055 |
| Zambia | 0.16 | 0.28 | 0.0032 | 0.0148 | 0.0035 |
| Angola | 0.135 | 0.30 | 0.0027 | 0.0125 | 0.0032 |
| **ANY_NEIGHBOUR** | | | **0.0749** | **0.2928** | **0.0931** |

**P(ANY non-affected neighbour records an importation by +4) = 0.293** — up from 0.234, but still
clearly less likely than not, because nine neighbours have now gone ~13 weeks and 4,945 cases with
zero importations and several have imposed screening. Uganda is excluded from the neighbour set (it is
a source, not a neighbour), but its realised **15 importations** are the proof that the corridor
mechanism is real; they are carried in the *relative* weights (the epicentre is adjacent to Uganda and
South Sudan), not in `c_ref`, because they occurred in May–June before border screening scaled and
would otherwise contaminate a calibration whose whole purpose is the never-affected neighbours.

Coherence at +4: max_i = 0.0827 ≤ ANY 0.2928 ≤ Σ_i = 0.3375 ✓ (local: 0.0322 ≤ 0.0931 ≤ 0.0969 ✓);
every series non-decreasing in k; local ≤ imported at every neighbour × horizon; all values interior
(min 0.0002, max 0.2928). ANY is computed from the **published, rounded** per-neighbour values, so
`ANY = 1 − ∏(1 − p_i)` is exact as printed (validator tolerance 5e-4).

---

## 9. Cross-deliverable coherence (the point of the combined pass)

Everything below is enforced by construction — the five deliverables read the same anchors and, for
four of the five, the same 200,000 simulated paths.

1. **Numbers ↔ turning points.** Both come from the *same* draws: the numbers CSV reports quantiles of
   the observed counts, the turning-point CSV reports regime frequencies of the latent paths behind
   those same counts. The growing median (weekly-equivalent new cases 660 → 704 → 757 → 801 → 839;
   median `a_k` = 1.090 / 1.080 / 1.072 / 1.067) sits squarely inside the `continued_trend` band
   [1.03, 1.17), which is why `continued_trend` is **modal at every horizon** (0.46–0.47) — checked
   mechanically by the validator. Growth-side mass (`continued_trend` + `reacceleration`) is
   **0.70 / 0.68 / 0.66 / 0.64**, i.e. always ≥ 3.5× `peak_decline`, which is the quantitative form of
   "a growing median implies high continued_trend/reacceleration and little peak_decline".
   `reacceleration` of 0.24 at +1 is the same hedge that produces the fat upper tail in §4 (new-cases
   hi90 1,306 against an 805 median) — the shared UP shock branch; `peak_decline` rising to 0.18 at +4
   is the shared DOWN branch, and it is why the median per-step weekly growth decelerates
   **1.0903 → 1.0695 → 1.0573 → 1.0487** rather than compounding at ĝ = 1.1024. Uganda's flat median
   (0 new cases) matches continued_trend
   0.91 → 0.73, and its 4-week P(≥1 case) of 0.271 is literally 1 − continued_trend(+4).
2. **Numbers ↔ underreporting.** The §6 posterior is not a bolt-on: its coefficient of variation drives
   the ascertainment random walk inside the numbers simulation
   (σ_step = 0.5 · CV(ρ_DRC,cases) = 0.5 × 0.2244 = **0.1122**, up from 0.1006 last round), so this
   round's *wider* underreporting distribution mechanically *widens* the numbers intervals — exactly
   the direction the brief requires. The projected cumulative CFR path (0.4702 → 0.4993) is the
   case-vs-death ascertainment gap made explicit: deaths are assumed better reported than cases
   (ρ 0.692 vs 0.593, ratio **1.167**, up from 1.12 last round), which is precisely why the reported
   incremental death:case ratio of 0.544 corresponds to a **true** BDBV CFR of 0.544 × 0.593/0.692 =
   **0.466** — mid-band on the CEPI 0.30–0.50 range. Conversely, φ's *rise* in §3.5 (0.504 → 0.585 over
   three weeks) is the same statement as §6's downward revision of ρ_cases; the two were revised
   together, from the same observation (the lag-7 ratio 0.5112 → 0.5524), not independently.
3. **Late reporting ↔ underreporting.** They share the ρ draws. `still_unreported_+4` is
   `1 − ρ·F_delay(≈32 d)`, so it converges on — and stays just above — `underreporting_rate` by
   construction: DRC cases **0.420 vs 0.407** (ratio 1.03); DRC deaths **0.315 vs 0.308** (1.02);
   Uganda cases **0.154 vs 0.151** (1.02); Uganda deaths **0.097 vs 0.096** (1.01). Backfill is
   therefore never double-counted as permanent undercount: the recoverable part is exactly Σ late
   (DRC cases 0.519 of the cohort), the permanent part is the residual. Same order of magnitude
   everywhere and ≥ in all four cases, as the brief requires.
4. **Late reporting ↔ numbers.** `unreported_this_week` of 0.940 for DRC cases is why (a) the +1 90%
   interval is deliberately wide (492–1,306, a 2.65× ratio) and (b) `L₀` was set by ensemble rather
   than by the scaled partial week alone (§3.4). The prior round is the cautionary tale in both
   directions: it read a truncated dip as a turn; this round refuses to read a truncated rise at face
   value, hedging `x1` down from ĝ = 1.1024 to a median 1.090 and carrying a 10% downward regime break.
   The 15%-per-week forward batch term inflates the upper tail without moving the median — the
   asymmetric carrier of the retrospective-reclassification story of §3.1(c).
5. **Spillover ↔ the rest.** Same affected set (DRC; Uganda), same anchor date and anchor values, same
   hotspot read (eastern DRC / Ituri, adjacent to Uganda and South Sudan). The importation hazard
   integrates the *simulated* DRC weekly incidence path, so the draws that §5 records as
   `reacceleration` are the same draws that produce the highest neighbour probabilities; Uganda's own
   importation hazard in §4 uses the identical incidence scaling, which is why Uganda's 4-week P(≥1)
   held at ~0.27 even though its baseline Jeffreys hazard fell 0.072 → 0.067 (one more zero week) — the
   rising DRC path made up the difference. Because §4's median path now *grows* rather than declines,
   spillover probabilities rise in step (ANY imported +4: 0.234 → **0.293**) — the two deliverables
   could not move in opposite directions. Neighbours adjacent to the epicentre (South Sudan, Rwanda)
   top the ranking; distant DRC borders (Angola, Zambia, Republic of the Congo) sit an order of
   magnitude lower.

---

## 10. Self-check summary

Run `python3 scripts/all_forecast_validate_2026-08-18.py` → **ALL CHECKS PASS (0 failures)**.

* **Shared frame**: `forecast_date` = 2026-08-18, `anchor_date` = 2026-08-15, `days_from_anchor`
  ∈ {8, 15, 22, 29} and `horizon_date` ∈ {2026-08-23, 08-30, 09-06, 09-13} verified identical in all
  four CSVs that carry them; `current_week_ending` = 2026-08-16 in the late-reporting CSV. All five
  headers match the specified schema exactly.
* **Interval ordering** `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` verified on all 32 numbers, 12
  underreporting and 36 late-reporting rows.
* **Numbers**: 16 rows/country; every value a non-negative integer; cumulative median = anchor +
  Σ median weekly-new exactly and cumulative lo90 ≥ anchor at every horizon; cumulative 90% width
  strictly widening on all four country × metric series; new-count relative 90% width strictly
  widening; projected DRC cumulative CFR 0.4812–0.4993, inside the CEPI 0.30–0.50 band; Uganda
  new-case hi90 not collapsed to 0.
* **Turning points**: 40 rows/country; `continued_trend + any_substantial_change = 1.00` and
  `plateau + peak_decline + reacceleration = any_substantial_change` to 2 dp everywhere; deaths'
  `any_substantial_change` ≤ cases' at all 8 country × horizon pairs; every probability strictly
  interior (0.01–0.96); `continued_trend` modal at every DRC-cases horizon, matching the growing
  median path.
* **Spillover**: 8 rows per neighbour × 9 + 8 ANY_NEIGHBOUR = 80 rows; non-decreasing in k;
  local ≤ imported everywhere; max_i ≤ ANY ≤ Σ_i for both events at all four horizons and
  ANY = 1 − ∏(1 − p_i) on the published rounded values; all interior.
* **Underreporting**: 6 rows/country; the 1 − x and 1/x transforms exact on reversed quantiles;
  Uganda underreporting < DRC for both metrics; no reporting_rate hi90 = 1.0 (max 0.983); rates 3 dp,
  factor 2 dp; no horizon columns.
* **Late reporting**: 18 rows/country; all three identities hold on the published medians to 3 dp;
  `still_unreported` non-increasing; all fractions in [0, 1]; `still_unreported_+4` ≥
  `underreporting_rate` and within a factor of 1.03 of it for all four country × metric pairs.
* **Traceability**: every outbreak figure in this document is reproduced by
  `scripts/all_forecast_evidence_2026-08-18.py` from `data/processed/` only; every method or parameter
  imported from outside carries a URL and the 2026-08-18 access date in §1.2.
