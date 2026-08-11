# 2026 Bundibugyo EVD outbreak (DR Congo + Uganda) — complete forecast set

**forecast_date: 2026-08-11** · single combined pass · all five deliverables generated from ONE
shared Monte-Carlo frame (200,000 draws, seed 20260811) so that they are mutually coherent by
construction.

Scripts (in-repo, `2026-08-11` + `all` labelled so they cannot collide with the concurrent
single-target agents):

| script | role |
|---|---|
| `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/all_forecast_evidence_2026-08-11.py` | reads `data/processed/` only; builds the artifact screen, the de-spiked weekly series and every growth / CFR / surveillance diagnostic quoted below |
| `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/all_forecast_full_2026-08-11.py` | the shared Monte-Carlo frame; writes all five CSVs |
| `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/all_forecast_validate_2026-08-11.py` | self-check (0 failures) |

Outputs:

| deliverable | path |
|---|---|
| numbers | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/numbers/2026-08-11_full.csv` |
| turning points | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/turning_points/2026-08-11_full.csv` |
| spillover | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/spread/2026-08-11_full.csv` |
| underreporting | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/underreporting/2026-08-11_full.csv` |
| late reporting | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/future_underreporting/2026-08-11_full.csv` |

---

## 1. Sources

### 1.1 Outbreak data — in-repo only (every outbreak figure below traces to these files)

| file | content used | latest usable row |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative **confirmed** cases / confirmed deaths / recovered, plus suspects in isolation and suspects under investigation, daily (INSP-DRC sitrep series) | **2026-08-08**: 4,209 confirmed cases · 1,916 confirmed deaths · 828 recovered · 595 suspects in isolation |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of each DRC column; INSP sitrep post/PDF URLs; the list of PDF-grid fallback days | see §3.1 — records sitreps n°83 (2026-08-05, `https://insp.cd/sitrep-n083-mve-b_05-08-2026/`), n°84 (2026-08-06, `https://insp.cd/sitrep-n084-mvebdb-06-08-2026/`) and n°85 (2026-08-07, `https://insp.cd/sitrep-n085-mvebdb-07-08-2026/`) |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative **confirmed** cases | **2026-07-28**: 0 new, 20 cumulative; last non-zero day **2026-06-21** |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda response indicators | **2026-07-28**, byte-identical to the 2026-07-21 snapshot (dashboard frozen): 20 confirmed, 2 deaths, 18 recoveries, 15 imported / 5 local, **0** active contacts under follow-up, **0** current admissions, 831 contacts listed / 821 completed 21-day follow-up, 604 alerts / 594 verified, 2,482 persons tested, 5,465 travellers screened |
| `reasoning/2026-08-04_all-forecast-full.md`, `forecasts/all/*/2026-08-04_full.csv` | **prior** (read, scored, not copied — see §2.4) | — |

**Basis of the forecast: reported *confirmed* cases and reported *confirmed* deaths.** Suspected
cases/deaths, recoveries, isolation stock and investigation stock are used only as diagnostics.
Nothing about current counts was taken from the web. Web searches during this run surfaced
current-outbreak items (a WHO Disease Outbreak News entry, news coverage, a Lancet ID modelling
paper); no figure from any of them entered any CSV, and the Lancet paper is used only for the
*relative* ranking of cross-border corridors (§8).

### 1.2 Method & parameter sources from the web (all accessed 2026-08-11)

1. **Bundibugyo virulence & absence of countermeasures** — CEPI, *Ebola Bundibugyo*,
   https://cepi.net/ebola-bundibugyo (fetched 2026-08-11, verbatim): *"Previous Bundibugyo outbreaks
   in 2007 and 2012 have had case fatality rates of 30 percent and 50 percent respectively"*; *"There
   are no licensed vaccines for Bundibugyo virus."* → external confirmation of the brief's
   no-pharmaceutical-decline assumption, and the historical CFR band **0.30–0.50** used in §4/§6.
2. **Sub-exponential growth / deceleration parameter** — Viboud, Simonsen & Chowell, *A
   generalized-growth model to characterize the early ascending phase of infectious disease
   outbreaks*, Epidemics 2016, https://arxiv.org/abs/1512.01389 and
   https://www.sciencedirect.com/science/article/pii/S1755436516000037 : across 20 outbreaks the
   deceleration parameter ranged from **p = 0.14 (Ebola, Bomi, Liberia 2014)** to p > 0.9; West
   African Ebola districts averaged **p = 0.59 (range 0.14–0.97)**; sub-exponential growth "may result
   from … reactive behaviour changes, or the early onset of intervention strategies". → the
   methodological warrant for reading the observed deceleration as plausibly *real* and for a damped
   rather than exponential path.
3. **Short-term EVD forecasting model choice** — RAPIDD Ebola forecasting challenge synthesis,
   https://www.sciencedirect.com/science/article/pii/S1755436517301275 (also
   https://pubmed.ncbi.nlm.nih.gov/28958414/): *"the top performing models for short-term weekly
   incidence were reactive models with few parameters, fitted to a short and recent part of the
   outbreak"*; *"ensemble predictions based on a Bayesian average of the 8 participating models
   outperformed any individual model"*; and the uncontrolled, noisy-reporting scenario "was poorly
   predicted by all modeling teams". → justifies (a) the deliberately simple AR(1)-on-log-growth
   reactive model, (b) the *ensemble* of trailing-window growth estimates in §3.3, and (c) the wide
   bands given this outbreak's reporting noise.
4. **Reporting delay in a DRC EVD outbreak** — *Assessing reporting delays and the effective
   reproduction number: the Ebola epidemic in DRC, May 2018–January 2019*, Epidemics,
   https://www.sciencedirect.com/science/article/pii/S175543651830166X (direct fetch returned HTTP
   403; the figures below are quoted from the indexed abstract): mean onset→report delay **11.6 days
   (95% CI 11.3–11.9)**, SD falling **8.5 → 6.0** as the response matured; delay-adjusted nowcasts
   "mostly contained future observed values within the 95% CI, but there were failures when the
   reported incidence abruptly changed over time". → prior for the delay distribution in §7, and an
   explicit warning that abrupt changes — exactly this week's situation — are where nowcasts break.
5. **Right-truncation / nowcasting formalism** — *Nowcast-It: A Practical Toolbox for Real-Time
   Adjustment of Reporting Delays in Epidemic Surveillance*,
   https://www.medrxiv.org/content/10.1101/2025.08.19.25333998.full.pdf and
   https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12737790/ (survival / reverse-time-hazard treatment of
   reporting delay; demonstrated on DRC Ebola data). §7 is the same construction in closed form.
6. **Serial interval / generation time** — EVD systematic review, *Lancet Infect Dis* 2024,
   https://pubmed.ncbi.nlm.nih.gov/39127058/ : serial interval **15.4 d (95% CI 13.2–17.5)**; West
   Africa mean generation time 15.3 ± 9.3 d (WHO Ebola Response Team, *NEJM* 2014,
   https://www.nejm.org/doi/full/10.1056/NEJMoa1411100). Used for the Wallinga–Lipsitch Rt proxy and
   the one-generation shift in the local-transmission kernel.
7. **Outcome-based CFR benchmark** — WHO Ebola Response Team, *NEJM* 2014 (as above): CFR **70.8%
   (95% CI 69–73)** among cases with a definitive outcome.
8. **Outcome ascertainment is itself incomplete** — *Clin Infect Dis* 2020,
   https://academic.oup.com/cid/article/70/12/2476/5536742 : in West Africa **44% of survival outcomes
   were unreported**; adjusted CFR 82.8% (95% CI 45.6–85.6). → why the repo's resolved-outcome CFR of
   0.698 cannot be read at face value in either direction; it widens the CFR_true band in §6 rather
   than pinning it.
9. **Underreporting magnitude in an African EVD epidemic** — Dalziel et al., *Unreported cases in the
   2014-2016 Ebola epidemic*, PLOS NTD 2018,
   https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0006161 : reporting rates
   estimated from 6,491 community burials across four Sierra Leone districts over 25 weeks, ranging
   from **≈0.27–0.68 mid-epidemic** and rising to **≥0.83 late**. Primary external calibration for §6.
10. **Historical analogue for post-peak dynamics** — North Kivu/Ituri 2018–20: CDC MMWR,
    https://www.cdc.gov/mmwr/volumes/68/wr/mm6850a3.htm and
    https://www.who.int/emergencies/situations/Ebola-2019-drc- : 3,296 cases / 2,196 deaths (naive CFR
    67%) to 2019-11-17; **peak ~126 cases in a week (April 2019)**, then early-June-to-August 2019
    "averaged between 75 and 100 each week; it then started slowly declining for the rest of the
    year"; exported to exactly **one** country (Uganda) over ~22 months. → the key shape lesson: after
    an EVD peak the decline is *slow and plateau-prone*, not a crash. This is why §4's median declines
    at only ~5%/week and why §5 keeps a substantial `plateau` mass.
11. **Cross-border risk structure** — *Cross border population movements across three East African
    states: Implications for disease surveillance and response*, PLOS Global Public Health,
    https://journals.plos.org/globalpublichealth/article?id=10.1371%2Fjournal.pgph.0002983 (fetched
    2026-08-11): *"on average, 5,000 persons pass through porous borders per market day, and around
    2,000 persons on non-market days"*; unofficial points of entry preferred because of *"absence of
    health screening, immigration check points"*; over 20 porous routes on the Uganda–Kenya border and
    multiple unofficial Uganda–Rwanda crossings. Also the Tanzania EVD qualitative risk assessment,
    https://pmc.ncbi.nlm.nih.gov/articles/PMC9620938/ (land crossings, including unofficial ones, are
    the dominant EVD introduction pathway). → structural basis for the corridor weights `w_i` in §8.
12. **Relative corridor ranking / epicentre** — Lancet Infect Dis 2026 recalibrated stochastic
    modelling study of BDBV cross-border spillover from **Ituri Province**,
    https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext (direct fetch
    HTTP 403; title and framing from the search index). Used **only** to confirm the epicentre and the
    *relative* ranking of corridors — every absolute probability in §8 is recalibrated to in-repo
    anchors.

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

* `forecast_date` = **2026-08-11** (Tuesday, from run context).
* `anchor_date` = **2026-08-08** (Saturday) — the latest *reliable* DRC sitrep row in the repo. The
  2026-08-09 Sunday row does not exist; the 2026-08-06 row exists but is a parse artifact (§3.1); the
  2026-08-05 row carries no confirmed counts. No value is invented to force a Sunday anchor.
* **Week-ending is Sunday — verified** (`date`, reproduced in the evidence script): 2026-08-02,
  08-09, 08-16, 08-23, 08-30 and 09-06 are all Sundays. DRC reports daily; I aggregate to Sunday
  week-endings (WHO/AFRO convention).
* Horizons = the next four Sunday week-endings on/after `forecast_date`: `+1` **2026-08-16**
  (`days_from_anchor` **8**), `+2` **2026-08-23** (**15**), `+3` **2026-08-30** (**22**), `+4`
  **2026-09-06** (**29**). `+0` ≡ `anchor_date`, so cumulative = anchor + running sum of the
  increments.
* **The `+1` increment therefore spans 8 days, not 7** (2026-08-09 … 2026-08-16); `+2`…`+4` span 7
  days each. This is forced by the requirement that the increments tile `[anchor_date, horizon]` so
  that `cumulative = anchor + Σ new`. It matters for reading the CSV: the `+1` new-case median of
  **535 is 468 on a 7-day-equivalent basis**, i.e. *below* the current week's 475, not above it. All
  weekly-equivalents are printed in §4.
* `current_week_ending` (late reporting) = **2026-08-09** — the most recent reporting week
  (2026-08-03 … 2026-08-09) has ended as of `forecast_date`, but only **6 of its 7 days** are
  observed and the anchor sits one day inside it. This is deliberately *not* set equal to
  `anchor_date`: the cohort is the week, and at the anchor it is maximally right-truncated (§7).

### 2.2 Affected countries

**DRC and Uganda.**
* **DRC**: active transmission throughout, ~68 confirmed cases/day over the last observed week.
* **Uganda**: chain **contained but not formally closed**. Last new confirmed case **2026-06-21**
  (51 days before `forecast_date`, 48 before the anchor), 37 consecutive observed zero reporting days
  to 2026-07-28, **0** active contacts under follow-up, **0** current admissions, all 20 cases
  resolved (18 recoveries + 2 deaths), 821 of 831 listed contacts completed 21-day follow-up. The
  42-day WHO threshold measured from the last case *report* was passed on ~2026-08-02, but the repo
  contains no end-of-outbreak declaration, so under the brief's "contained-but-not-closed still
  counts" rule Uganda stays in the affected set. The residual risk mechanism is now almost entirely
  *fresh importation from DRC*, not a surviving local chain (§4, §5).
* No medevac-only country qualifies.

### 2.3 Anchors

| country | metric | anchor value | source |
|---|---|---|---|
| DRC | cases | **4,209** | `DRC_numerical_data_daily.csv`, 2026-08-08 |
| DRC | deaths | **1,916** | same row |
| Uganda | cases | **20** | `numerical_data_uganda_cases.csv`, 2026-07-28, carried forward 11 d |
| Uganda | deaths | **2** | `numerical_data_uganda_numerical_values.csv`, 2026-07-28, carried forward |

Carrying Uganda forward to 2026-08-08 is required to keep one `anchor_date` across all five CSVs and
is justified by 37 consecutive observed zero days, 0 active contacts and 0 admissions. It is
nonetheless an *assumption*, and it is priced: the Uganda importation hazard in §4 is set from the
**observed** zero-reporting window rather than the full elapsed window (§4, Uganda), and Uganda's
reporting rate in §6 is nudged down rather than up.

Neighbour set = (DRC ∪ Uganda land borders) minus the affected set: **Republic of the Congo, Central
African Republic, South Sudan, Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya** (9). Unchanged,
because the affected set is unchanged.

Intervals throughout: 50% = 25th/75th, 90% = 5th/95th, ascending everywhere.

### 2.4 Scoring the prior

The 2026-08-04 run's `+1` horizon was 2026-08-09, one day after this run's anchor. Like-for-like
(comparing the prior's 08-09 median with the *observed* 08-08 cumulative, i.e. one day short, so the
prior is flattered by ~60 cases / ~30 deaths):

| quantity | prior median [50%] (90%) | observed 2026-08-08 | verdict |
|---|---|---|---|
| DRC cumulative confirmed cases | 4,358 [4,257–4,481] (4,142–4,719) | **4,209** | inside 90%, just below lo50; ≈ inside 50% once the missing day is allowed for |
| DRC cumulative confirmed deaths | 1,981 [1,933–2,042] (1,877–2,171) | **1,916** | inside 90%, just below lo50; ≈ inside 50% with the missing day |
| DRC new confirmed cases, w/e 08-09 | 556 [455–679] (340–917) | **407 over 6 days (≈475 scaled to 7)** | inside 50% |
| DRC new confirmed deaths, w/e 08-09 | 274 [226–335] (170–464) | **209 over 6 days (≈244 scaled)** | inside 50% |

The prior's flat-median revision was directionally right and is now **well calibrated** (a large
improvement on the 2026-07-28 run, which was 20–25% high). It remains mildly high because the
realised regime turned out to be *declining*, not flat. Four material revisions follow, each
documented at its point of use:

1. **Growth read: ~1.00/week plateau → ~0.93/week decline** (§3.3). The central path now declines.
2. **Turning-point regimes re-anchored** on a declining current regime, with the thresholds restated
   (§5); `peak_decline` rises 0.13–0.15 → **0.18–0.20**.
3. **Underreporting nudged up and re-widened** for DRC (cases 0.605 → **0.625**), because the falling
   isolation stock and the stalled investigation queue are the opposite of a detection ceiling (§6).
4. **Spillover cut** (ANY imported by +4: 0.313 → **0.234**), from a lower simulated DRC path *and*
   one more zero week in the neighbour record, which lowers the Jeffreys-calibrated hazard constant
   from 0.0440 to **0.0371** (§8).

---

## 3. Epidemiological read of the data

### 3.1 Two reporting artifacts must be handled first

**(a) The 2026-08-06 row is a parse artifact and is dropped.** The row reads
`DRC,2026-08-06,5,53,3,4,,2,` — cumulative confirmed cases of 5 and deaths of 53, against 3,973 and
1,801 two days earlier. `DRC_numerical_data_daily_metadata.json` shows this row came from an
`insp_gap_fallbacks` PDF-grid extraction of sitrep **n°84** (`SITREP_MVEBDB_084_060826.pdf`), i.e.
not from the maintained per-indicator CSVs. The evidence script's monotonicity screen drops it
automatically; it is the only dropped row.

**(b) The reporting pipeline was disrupted for three consecutive days.** No confirmed counts exist
for 2026-08-05 (sitrep n°83 yielded only the investigation stock), 08-06 (n°84, misparsed) or 08-07
(n°85, `grid_indicators_found: []` — nothing extracted). The sitrep filename convention also changed
mid-week (`SitRep_MVE_RDC_N_083` → `SITREP_MVEBDB_084/085`), which is a classic template change. The
2026-08-08 row *is* from the maintained CSVs (`downloaded_this_run: True`, `latest_value: 4209`) and
is cumulative, so the 08-04 → 08-08 increment captures all four days with no interpolation. But the
possibility that the 08-08 sitrep is itself provisional is a live risk and is priced throughout
(wider `+1` bands, a 12% upside regime-break branch, a 15%/week backlog term, and a longer assumed
reporting delay in §7).

**(c) The 2026-07-22 batch is still de-spiked.** Daily new confirmed 2026-07-20 → 07-23: 50, 63,
**369**, 68; deaths 32, 34, **236**, 40. The 07-22 value is 5–7× its neighbours on *both* metrics and
its implied batch CFR is 236/369 = 0.64 — a retrospective reclassification of community deaths, not a
transmission event. Against the neighbour-day baseline (65.5 cases / 37.0 deaths) the excess is
**+304 confirmed cases and +199 confirmed deaths**. All growth estimation uses the de-spiked series.
The batch also calibrates the forward backlog term: 304 cases and 199 deaths over ~12 outbreak weeks
⇒ ~25 cases and ~17 deaths per week of expected backlog, which is what the forward term delivers
(0.15 × Gamma(2, 92), mean 184 ⇒ 27.6/wk; 0.15 × Gamma(2, 60), mean 120 ⇒ 18/wk).

Two further DRC reporting days are missing (2026-07-28, 07-29; the 07-30 sitrep covers three days).
Neither crosses a Sunday boundary, so the weekly totals for w/e 07-26 and w/e 08-02 are exact
obs-to-obs differences.

### 3.2 De-spiked weekly series (week ending Sunday) — the headline finding

| week ending | new confirmed cases | wk/wk | new confirmed deaths | wk/wk | deaths ÷ same-week cases |
|---|---|---|---|---|---|
| 2026-06-21 | 240.0 | 0.930 | 75.0 | 0.824 | 0.312 |
| 2026-06-28 | 255.5 | 1.065 | 112.5 | 1.500 | 0.440 |
| 2026-07-05 | 320.5 | 1.254 | 141.5 | 1.258 | 0.441 |
| 2026-07-12 | 339.0 | 1.058 | 198.0 | 1.399 | 0.584 |
| 2026-07-19 | 460.0 | 1.357 | 248.0 | 1.253 | 0.539 |
| 2026-07-26 | **535.5** (raw 839) | 1.164 | **271.0** (raw 470) | 1.093 | 0.506 |
| 2026-08-02 | **540.0** | 1.008 | **270.0** | 0.996 | 0.500 |
| 2026-08-09 | **407.0 over 6 obs. days → 475 scaled ×7/6** | **0.879** | **209.0 → 244 scaled** | **0.903** | 0.514 |

(w/e 06-28 and 07-05 use one interpolated day each; every later week is exact except the scaling of
the final partial week.)

**The series has turned.** After two flat weeks the third week is down ~12% on cases and ~10% on
deaths, on two metrics independently. Growth diagnostics (Wallinga–Lipsitch gamma Rt proxy,
`Rt = (1 + rθ)^k` with the reviewed EVD generation time mean 15.4 d, SD 9.3 d ⇒ k = 2.742,
θ = 5.616 d):

| window | geometric weekly growth (cases) | Rt proxy | deaths wk growth |
|---|---|---|---|
| 1 week | **0.8793** | **0.742** | 0.9031 |
| 2 weeks | 0.9417 | 0.873 | 0.9486 |
| 3 weeks | 1.0106 | 1.023 | 0.9944 |
| 4 weeks | 1.0879 | 1.196 | 1.0534 |
| 6 weeks | 1.1088 | 1.244 | 1.1376 |

Log-linear fits to the de-spiked daily series ending 2026-08-08: last 14 d **r = −0.0234/day (weekly
×0.849)**, level 60.8/day; last 21 d r = −0.0074 (×0.950); last 28 d r = +0.0075 (×1.054). Trailing
means: 7-day **65.9/day**, 14-day 72.1/day. The 08-04 → 08-08 block ran at **59.0 cases/day** and
**28.8 deaths/day**.

### 3.3 Is the turn real, or a reporting artifact? (mostly real, hedged)

Evidence that it is **real** — and note that the strongest pieces come from *different sitreps* than
the 08-08 one, so they are not contaminated by a possible single-report undercount:

* **The isolation stock is draining.** Suspects in isolation: 780 (07-09) → 773 (07-25) → 733 (07-27)
  → 707 (08-02) → 674 (08-04) → **595** (08-08), i.e. **−23% from the 07-25 level** after four weeks
  pinned in a 690–780 band. A capacity ceiling produces a *full* ward, not an emptying one. This
  single indicator overturns last week's leading "detection ceiling" argument.
* **The alert/investigation queue has stopped growing.** Suspects under investigation (a stock, not a
  cumulative — it decreases on several days, e.g. 14,300 → 13,393): +4,259 over 7 days to 07-27
  (**+608/day**), then 13,882 (07-27) → **14,673 (08-05)**, +791 over 9 days (**+88/day**), an 86%
  collapse in net inflow. The 08-05 figure comes from sitrep n°83, independent of the 08-08 report.
* **Recoveries are still accelerating**: 482 (07-20) → 597 (07-27) → **828 (08-08)**, i.e. 16.4/day
  then **19.3/day**. Bed turnover is rising, which is the mechanism by which the isolation stock can
  fall without incidence falling — but combined with falling *confirmations* it points the same way.
* Three weeks of monotone deceleration in the growth ratio (1.357 → 1.164 → 1.008 → 0.879) rather than
  a snap.
* Sub-exponential growth with reactive intervention onset is the common pattern (Chowell/Viboud: mean
  p = 0.59 across West African Ebola districts). There is no pharmaceutical mechanism available (CEPI:
  no licensed BDBV vaccine), so the turn must be isolation / safe-burial / contact-tracing driven —
  exactly the mechanism that paper attributes sub-exponential profiles to.

Evidence that it is at least partly **artifact**:

* **Three consecutive failed sitrep extractions plus a filename-template change** immediately before
  the anchor (§3.1b). Every field in the 08-08 report is below trend — cases, deaths *and* the
  isolation stock — which is exactly what a provisional or partial report looks like.
* Only **6 of 7 days** of the current week are observed; the scaled figure assumes 2026-08-09 matched
  the week's mean.
* This outbreak demonstrably does bulk retrospective reclassification (the +304/+199 batch of 07-22).
* The Epidemics 2019 DRC paper explicitly warns delay-adjusted nowcasts fail "when the reported
  incidence abruptly changed over time".

**Resolution used throughout.** The turn is taken as largely real but the *first* step is hedged
toward zero and the uncertainty carries the artifact story asymmetrically upward.

**Adopted current-regime estimate ĝ = 0.9265/week** — an ensemble over trailing windows (RAPIDD:
Bayesian model averaging beats any single window), combined in logs:

```
0.30 x ln(0.8793)  = 0.30 x (-0.12862) = -0.038586    # 1-week ratio
0.20 x ln(0.8488)  = 0.20 x (-0.16391) = -0.032782    # 14-day log-linear fit
0.25 x ln(0.9417)  = 0.25 x (-0.06006) = -0.015015    # 2-week ratio
0.15 x ln(1.0106)  = 0.15 x (+0.01054) = +0.001581    # 3-week ratio
0.10 x ln(1.0879)  = 0.10 x (+0.08424) = +0.008424    # 4-week ratio
                                   sum = -0.076378 -> g_hat = 0.9265  (Rt proxy 0.841)
```

**Adopted latent current weekly level L₀ = 475/week (67.9/day)** — the scaled current week. Not the
59.0/day of the final 4-day block (that block is the one most exposed to the reporting disruption),
and not the 14-day mean of 72.1/day (that would ignore the turn).

### 3.4 CFR diagnostics (all from the repo, anchor 2026-08-08)

| estimator | value |
|---|---|
| naive cumulative, 1916/4209 | **0.4552** |
| lag-adjusted, deaths(t)/cases(t−5 d) = 1916/3874 | 0.4946 |
| lag-adjusted, deaths(t)/cases(t−7 d) = 1916/3748 | **0.5112** |
| lag-adjusted, deaths(t)/cases(t−10 d) = 1916/3523 | 0.5438 |
| lag-adjusted, deaths(t)/cases(t−14 d) = 1916/3200 | 0.5988 |
| resolved outcome, D/(D+R) = 1916/2744 | **0.6983** |
| weekly deaths ÷ same-week cases, last four weeks | 0.539, 0.506, 0.500, 0.514 |

Naive CFR has risen 0.449 → 0.4552 in a week. The resolved-outcome 0.698 is almost exactly the WHO
ERT's 70.8% — but **1,465 of 4,209 confirmed cases (34.8%) have no recorded outcome** (improved from
36% last week), and *Clin Infect Dis* 2020 found 44% of survival outcomes unreported in West Africa,
so this estimator is not trustworthy in either direction. It sits far above the BDBV historical band
of 0.30–0.50 (CEPI), which is the main quantitative lever in §6.

### 3.5 Uganda

20 confirmed, 2 deaths, 18 recoveries — every case resolved; realised CFR **2/20 = 0.10**. 15 of 20
were importations, 5 locally acquired: the DRC→Uganda corridor delivered many independent
introductions in May–June, then stopped. **Seven consecutive zero weeks** (last case 2026-06-21) while
DRC added ~3,150 confirmed cases. Contact tracing is complete (821/831 finished 21-day follow-up, 0
active), alert verification 594/604, 5,465 travellers screened, 2,482 persons tested.

Two Jeffreys estimates of the current weekly importation hazard from 0 events bracket the truth:
**0.5/(6.86 + 1) = 0.0636/week** over the full elapsed window since the last case, and
**0.5/(5.29 + 1) = 0.0795/week** over the window for which zero reporting is actually *observed* (the
dashboard is byte-frozen at 2026-07-28 and is now 14 days stale). §4 adopts the midpoint **0.072** —
unobserved time is not credited as full evidence, but the containment indicators are.

---

## 4. Deliverable 3.1 — Numbers

**Model** (reactive, few-parameter, fitted to the recent window per the RAPIDD lesson; simulated at
*daily* resolution so the ragged 8-day `+1` window needs no fudge):

```
log weekly growth follows an AR(1) reverting to an uncertain long-run drift
  x1      ~ N(log 0.945, 0.105)         # first step hedged UP from g_hat = 0.9265
  m       ~ N(log 0.925, 0.090)         # long-run drift: response scale-up, no vaccine
  x_{k+1} = 0.62 x_k + 0.38 m + N(0, 0.085)
  shock:  with prob 0.12 a regime break (+0.10..+0.32 in log, decaying 0.72/wk) starts in a
          uniformly chosen week  -> backlog release / provisional-sitrep catch-up / spread upside
  L0      ~ LN(log 475, 0.090)          # latent reported weekly incidence at the anchor
  lambda(t) = (L0/7) * exp(cumsum of the per-day log growth), t = 1..29 days
observation
  A_k     = ascertainment random walk, sigma_step = 0.5 * CV(rho_DRC,cases) = 0.101   [links to §6]
  backlog = 1{U < 0.15 * w_k} * Gamma(2, 92)  cases      (w_k = window length / 7)
  cases_k ~ NegBin(size 20) around sum_{t in block k} lambda(t) * A_k + backlog
deaths
  phi_k   ~ N(0.492 - 0.004k, 0.045) clipped [0.25, 0.78]
  deaths_k~ NegBin(size 24) around phi_k * sum_{t in block k}[0.60 lambda(t) + 0.40 lambda(t-7)]
            * A_k + death-batch
```

φ is estimated from the data. Solving `deaths_week = φ·(0.6·λ_week + 0.4·λ_{week−1})` on the last
three de-spiked weeks gives φ = 0.536 (w/e 07-26), 0.502 (w/e 08-02), 0.484 (w/e 08-09) — declining,
which is the improving case-vs-death ascertainment gap of §3.4. φ₀ = 0.492 is the mean of the last
two. Sanity: the model's implied deaths in the anchor week are
0.488 × (0.6 × 65.9 + 0.4 × 78.3) × 7 = **242**, against the observed 244 scaled — a 0.8% match.
The lagged 0.60/0.40 blend is what makes deaths fall *more slowly* than cases in a decline, which is
correct.

**No turning point is imposed**: the median declines because the AR(1) drift produces that from a
declining starting ratio, and §5 supports it. The shock branch is *uncertainty*, not a central
assumption.

**Central path (medians, DRC).**

| horizon | window | new cases | 7-day-equiv | new deaths | 7-day-equiv | cum cases | cum deaths | cum CFR |
|---|---|---|---|---|---|---|---|---|
| anchor | — | — | (475) | — | (244) | 4,209 | 1,916 | 0.4552 |
| +1 (08-16) | 8 d | **535** | 468 | **263** | 230 | **4,744** | **2,179** | 0.4593 |
| +2 (08-23) | 7 d | **440** | 440 | **219** | 219 | **5,184** | **2,398** | 0.4626 |
| +3 (08-30) | 7 d | **416** | 416 | **206** | 206 | **5,600** | **2,604** | 0.4650 |
| +4 (09-06) | 7 d | **393** | 393 | **193** | 193 | **5,993** | **2,797** | 0.4667 |

Arithmetic: 4209+535 = 4744, +440 = 5184, +416 = 5600, +393 = 5993 ✓;
1916+263 = 2179, +219 = 2398, +206 = 2604, +193 = 2797 ✓.
Weekly-equivalent path 475 → 468 → 440 → 416 → 393 is a **−5%/week median decline**, materially
gentler than the ĝ = 0.9265 point estimate: the North Kivu analogue (peak ~126/week in April 2019,
then 75–100/week for three months before a slow decline) says post-peak EVD is plateau-prone, and the
provisional-sitrep risk cuts the same way.

Implied cumulative CFR drifts 0.4552 → **0.4593 → 0.4626 → 0.4650 → 0.4667** — inside the BDBV
historical band (CEPI 0.30–0.50), below the North Kivu naive 0.67 and below the observed
resolved-outcome 0.698, i.e. in band and consistent with §3.4 and with the §6 ascertainment gap.

**Bands** are taken on the *cumulative increment* (so cumulative ≥ anchor everywhere) and the median
cumulative is re-set to anchor + Σ median weekly-new exactly. Cumulative-case 90% width widens
**560 → 897 → 1,306 → 1,810**; the `+4` cumulative-case 90% interval is 5,382–7,192. New-count
*relative* 90% width widens monotonically **1.05 → 1.27 → 1.52 → 1.83** (cases) and
**1.09 → 1.30 → 1.52 → 1.82** (deaths). The *absolute* new-count width dips trivially at +1→+2
(560 → 559 cases) purely because the +1 window is 8 days long and +2 is 7; on any per-day or relative
basis the widening is strictly monotone. The `+1` case interval (327–887, a 2.7× ratio) is
deliberately wide because `unreported_this_week` for DRC cases is 0.938 (§7), because three sitreps
failed to publish confirmed counts in the anchor week, and because the shock branch loads the upper
tail.

**Uganda.** Weekly importation hazard `1 − (1 − 0.072)^(w_k·(Λ_k/L₀)^0.55)` — a 7.2% baseline weekly
probability of ≥1 new confirmed case (§3.5), scaled by the *simulated* DRC incidence so the two
countries move together; because DRC incidence is now falling, the scaling is now slightly **below**
1. Onward transmission is heavily damped by demonstrated containment, but the cluster-size tail is
deliberately fat (30% of seeded weeks draw Poisson(2.2) extra cases rather than Poisson(0.25))
because a fresh importation would land in a district whose contact register is closed. Deaths use a
drawn CFR ~ Beta(2.5, 7.5) (median 0.234, 5–95% 0.052–0.508) spanning Uganda's realised 2/20 = 0.10
(Jeffreys Beta(2.5, 18.5), mean 0.12) and the BDBV historical 0.30–0.50.

Medians are 0 new cases and 0 new deaths at every horizon (cumulative stays 20 / 2), with
non-degenerate upper bounds: new-cases hi90 = 1 at every horizon; cumulative-cases hi90 21/22/22/23;
cumulative-deaths hi90 2/2/3/3. **4-week P(≥1 new confirmed case in Uganda) = 0.254** — matching
1 − continued_trend(+4) = 1 − 0.75 in §5, from the same draws. New-*deaths* hi90 is honestly 0 at
every weekly horizon and cumulative-deaths hi90 sits on the anchor at +1 and +2: with
P(≥1 case in a single week) ≈ 0.07 and a median CFR of 0.23, P(≥1 fatal confirmed Uganda case in one
week) ≈ 0.017 and P(≥1 by +2) ≈ 0.04, both below 0.05, so 0 *is* the 95th percentile. The risk is
carried where it is real — the cumulative band at +3/+4 — rather than manufactured into weekly rows.

---

## 5. Deliverable 3.2 — Turning points

**Design choice retained: regimes are classified on the *latent* transmission path, not on the noisy
simulated report counts.** Classifying on observed weekly counts lets one noisy week or a backlog
batch masquerade as a turn — precisely the brief's "separate reporting artifacts from real turns".

Let `a_k = (Λ_k/Λ_0)^(1/k)` be the realised geometric **weekly** growth of latent incidence from the
anchor to horizon k (each block carries exactly one week of log growth, so no window correction is
needed), and let `e_{k+1}` be the growth ratio of the *next* step — the "is it still falling beyond
the endpoint?" test that makes `peak_decline` mean *sustained*.

**Interpretation note, stated because it drives the numbers.** The current regime is *itself a
decline* (ĝ = 0.9265). `continued_trend` is therefore anchored on that measured regime, and the other
three regimes are departures from it. Endpoint classification, mutually exclusive and exhaustive:

| regime | rule | reading |
|---|---|---|
| `reacceleration` | `a_k ≥ 1.05` | the decline reverses into net growth |
| `plateau` | `1.005 ≤ a_k < 1.05`, **or** `a_k < 0.875` with `e_{k+1} > 0.96` | the decline stalls flat, or a steeper dip that has already stopped falling |
| `peak_decline` | `a_k < 0.875` **and** `e_{k+1} ≤ 0.96` | the decline *steepens* decisively and is still falling (≥12.5%/wk net, halving in ~5 wk) |
| `continued_trend` | everything else, i.e. `0.875 ≤ a_k < 1.005` | the present ~5–7%/week decline persists |

Empirical support for the edges: of the ten completed de-spiked weekly ratios, four were ≥1.12 and
two were below 0.94, so both tails are historically populated rather than invented.

**DRC cases:** continued_trend **0.48 / 0.51 / 0.52 / 0.52**; peak_decline **0.19 / 0.18 / 0.18 /
0.20**; plateau 0.15 / 0.15 / 0.15 / 0.13; reacceleration 0.18 / 0.16 / 0.15 / 0.15;
`any_substantial_change` **0.52 / 0.49 / 0.48 / 0.48** (deliberately **non-monotone** — at +1 the
single-week ratio spread dominates, at +3/+4 the drift takes over). Persistence of the measured
declining regime is the modal outcome at every horizon, matching §4's declining median. The
decline-side mass (`continued_trend` + `peak_decline`) is **0.67 → 0.72**, and the "no more decline"
mass (`plateau` + `reacceleration`) falls **0.33 → 0.28** — the quantitative statement of "a
flattening/declining median implies meaningful plateau/peak_decline". `peak_decline` is up from the
prior run's 0.13–0.15 because the turn is now observed rather than anticipated; `reacceleration` at
0.15–0.18 is the explicit price of the provisional-sitrep risk of §3.3.

**DRC deaths:** continued_trend 0.66 / 0.61 / 0.61 / 0.60; `any_substantial_change`
**0.34 / 0.39 / 0.39 / 0.40** — **below the case value at every horizon** (0.52 / 0.49 / 0.48 / 0.48),
and mechanically so: the death path is a lagged 0.60/0.40 blend of the case path, which mutes
near-term change (hence reacceleration of only 0.05 at +1 against 0.18 for cases).

**Uganda** (baseline regime = zero transmission, 48 days at the anchor): `continued_trend` = no new
confirmed case at all through +k; `reacceleration` = ≥2 cases in the endpoint week; `peak_decline` = a
resurgence that peaked (max ≥3) and has more than halved by the endpoint; `plateau` = a contained blip
(up-then-down → plateau, per the brief). Cases: continued_trend **0.91 / 0.86 / 0.80 / 0.75**
(⇒ 4-week P(≥1 case) = 0.25, matching §4's simulated 0.254). Deaths: 0.96 / 0.93 / 0.91 / 0.89, again
≤ cases at each horizon. All 40 rows per country sum correctly and every value is interior (min 0.01,
max 0.96).

---

## 6. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-08-08)

**Interpretation note.** The brief's "Uganda ≤ DRC" is applied to **underreporting** (Uganda's
underreporting_rate ≤ DRC's, equivalently Uganda's reporting_rate ≥ DRC's). The opposite literal
reading would contradict every indicator in the repo (Uganda: 98.8% of listed contacts completed
21-day follow-up, 98.3% of alerts verified, 100% of cases with a resolved outcome; DRC: 3.40
investigations per confirmed case, 34.8% of confirmed cases with no recorded outcome, and a
+304-case retrospective batch on 07-22). Flagged so the choice is auditable — same convention as the
prior runs.

**Triangulation for DRC cases.** With reported deaths ÷ reported cases on a 7-day lag =
1916/3748 = **0.5112**, and writing that ratio as `(ρ_deaths · CFR_true)/ρ_cases`:

| assumed CFR_true | assumed ρ_deaths | implied ρ_cases |
|---|---|---|
| 0.45 | 0.65 | 0.572 |
| 0.50 | 0.70 | 0.685 |
| 0.55 | 0.70 | 0.753 |
| 0.60 | 0.75 | 0.880 |

CFR_true is bounded below by the BDBV historical 0.30–0.50 (CEPI) and above by the West Africa
outcome-based 0.708 (WHO ERT); the new-variant status and the 44%-unreported-outcomes result widen
rather than shift it. Taken alone this triangulation points at ρ_cases ≈ 0.62–0.75.

**Signals, and why the adopted median rises to 0.625 from the prior run's 0.605:**

* **The detection-ceiling story has weakened materially** (§3.3). Last week's case for shading DRC
  ascertainment *down* rested on a pinned isolation stock and a growing investigation backlog. Both
  have reversed: isolation 773 → **595** (−23%) and net investigation-queue growth +608/day → +88/day.
  A response that is emptying its wards while its alert queue stops growing is detecting *more* of a
  shrinking epidemic, not less of a growing one.
* **Outcome ascertainment improved**: cases with no recorded outcome 36% → **34.8%**; recoveries
  accelerating from 16.4/day to 19.3/day.
* Against that: **surveillance intensity per case fell**, 14,300 investigations ÷ 4,209 confirmed =
  **3.40 per case** (3.70 a week ago on the repo's revised figures), versus Uganda's 831 contacts
  listed for 20 cases = 41.6 per case (different indicators, so a soft comparison — but an
  order-of-magnitude gap).
* The **community-death channel is demonstrably retrospective** (the 07-22 batch was death-heavy,
  batch CFR 0.64, and was 11.6% of the pre-batch cumulative case count).
* **External calibration**: PLOS NTD 2018 Sierra Leone district reporting rates of 0.27–0.68
  mid-epidemic, rising to ≥0.83 late. DRC at week 12 of an epidemic that has only just turned, in an
  access-constrained province, belongs in the upper-middle of that range, not at the top.
* The three failed sitrep extractions are a **timeliness** failure, not a permanent-undercount one, so
  they are priced in §7 (a longer assumed delay) rather than here.

**Adopted (Beta distributions fitted to a target median and 5/95 percentiles, comonotone across
country × metric via one shared uniform so the transforms stay coherent draw-by-draw):**

| country | metric | Beta(a,b) | reporting_rate median [50%] (90%) | underreporting_rate median | factor median (90%) |
|---|---|---|---|---|---|
| DRC | cases | (8.80, 5.40) | **0.625** [0.535–0.710] (0.404–0.815) | 0.375 | **1.60** (1.23–2.47) |
| DRC | deaths | (10.04, 4.46) | **0.701** [0.615–0.779] (0.484–0.870) | 0.299 | **1.43** (1.15–2.07) |
| Uganda | cases | (13.88, 2.49) | **0.862** [0.798–0.913] (0.685–0.962) | 0.138 | **1.16** (1.04–1.46) |
| Uganda | deaths | (14.24, 1.66) | **0.912** [0.856–0.952] (0.750–0.985) | 0.088 | **1.10** (1.02–1.33) |

Deaths above cases in both countries: EVD deaths are found by post-mortem swabbing and safe-burial
teams even when the illness never reached the system, and the death-heavy 07-22 batch is direct
evidence that this stream eventually lands. Uganda is held essentially flat rather than raised despite
seven clean weeks, because the dashboard is byte-frozen and 14 days stale — "no news" is weaker
evidence than it looks. No reporting_rate reaches 1.0 (max hi90 = 0.985). All three quantities are
carried through the *same* quantiles of the *same* distribution, so `underreporting_rate` =
1 − reversed reporting_rate quantile and `underreporting_factor` = 1/reversed quantile exactly
(verified to 2e-3 / 8e-3 in the validator).

---

## 7. Deliverable 3.5 — Late reporting (w/e 2026-08-09 cohort)

**Cohort definition (it drives the magnitudes, so it is stated explicitly):** the true cases (resp.
deaths) *occurring* — illness onset / date of death — in **2026-08-03 … 2026-08-09**.
`unreported_this_week` is the share of that cohort not yet in the reported confirmed count **as of the
anchor, 2026-08-08**. Because the anchor falls one day *inside* the week, the cohort's last day has
not even occurred at the as-of instant and its mean age is ~2.5 days. High values are structural, not
alarmist.

**Construction** (closed-form version of the *Nowcast-It* right-truncation formalism):

```
R(t)                 = rho * (1/7) * sum_{onset o in the week} F_Gamma(t - o ; mu, CV)   (F = 0 for t <= o)
unreported_this_week = 1 - R(anchor)
late_report_+k       = R(h_k) - R(h_{k-1})
still_unreported_+k  = 1 - R(h_k)
```

ρ is drawn from the **same §6 posterior** — this is what ties the two deliverables together. Delay
priors (Gamma; the North Kivu mean of 11.6 d is shortened because this response publishes a daily
national sitrep with 595 suspects already in isolation awaiting confirmation, but lengthened versus
last run's 9.5 d because three consecutive sitreps failed to publish confirmed counts): DRC cases
μ ~ N(**9.8**, 2.6) d, CV 0.72; DRC deaths μ ~ N(6.8, 2.1), CV 0.85 (in-facility deaths report within
a day or two, community deaths need a post-mortem swab — hence the fatter tail); Uganda cases
μ ~ N(7.0, 2.5) CV 0.65; Uganda deaths μ ~ N(5.0, 2.0) CV 0.80. Uganda's figures are conditional on
≥1 true case occurring in the week (its point forecast for the week is zero).

Headline medians:

| country / metric | unreported now | late +1 | +2 | +3 | +4 | still unreported +4 |
|---|---|---|---|---|---|---|
| DRC cases | **0.938** | 0.305 | 0.157 | 0.063 | 0.024 | **0.389** |
| DRC deaths | **0.859** | 0.386 | 0.118 | 0.037 | 0.012 | **0.305** |
| Uganda cases | 0.883 | 0.529 | 0.161 | 0.040 | 0.011 | **0.141** |
| Uganda deaths | 0.767 | 0.547 | 0.101 | 0.023 | 0.006 | **0.090** |

The identities hold **exactly per draw** (algebraically the same random variable:
Σ late + still₊₄ = (R₄ − R₀) + (1 − R₄) = 1 − R₀). Because the median of a sum is not the sum of
medians, the published `late_report_fraction` medians are re-derived from the (u, still₊ₖ) ladder —
`late₊ₖ = still₊(k−1) − still₊k` with `still₊₀ ≡ u` — and each row's 50/90% limits rescaled by the
same factor, so the printed medians satisfy every identity to 3 dp. Check for DRC cases:
0.305 + 0.157 + 0.063 + 0.024 = 0.549 and 0.938 − 0.389 = 0.549 ✓; 0.938 − 0.305 = 0.633 ≈ still₊₁
0.634 (3-dp rounding) ✓. DRC deaths: 0.386 + 0.118 + 0.037 + 0.012 = 0.553, 0.859 − 0.305 = 0.554 ✓.

DRC's `unreported_this_week` rises 0.906 → **0.938** versus the prior run for two compounding reasons:
the anchor now sits one day *before* the week-ending instead of on it (so the cohort is younger), and
the assumed delay is slightly longer after the sitrep disruption. This is a statement about
truncation, not about deterioration in the response.

---

## 8. Deliverable 3.3 — Spillover

**Hazard model.** For neighbour *i*, `P(imported by +k) = E_draws[1 − (1 + w_i·ΔE_k/E)^(−α)]`, the
posterior-predictive of a Poisson hazard whose rate constant `c` carries a **Jeffreys Gamma(α = 0.5,
rate = E)** posterior fitted to the record of **zero importations among the nine neighbours to date**.
`ΔE_k` is the **incremental** exportation pressure (in thousands of confirmed cases) between the
anchor and horizon k, built from the *simulated* DRC weekly incidence path of §4 so that a
faster-growing DRC epidemic automatically raises every neighbour's probability:

```
kernel  KER = [0.15, 0.55, 0.85, 1.00, 1.00, ...]   # share of a week's cases that have produced a
                                                    # DETECTED importation m weeks later
                                                    # (travel + ~9 d incubation + confirmation)
dE_k = sum_j  w_j * ( KER[k-j] - KER[-j] )          # j <= 0: pre-anchor weeks
                                                    #   w/e 07-26 = 535.5, w/e 08-02 = 540,
                                                    #   anchor week w/e 08-09 = 475
     + sum_{j=1..k} Lambda_j * KER[k-j]
```

Subtracting `KER[-j]` removes the part of each pre-anchor week's hazard that had **already elapsed**
by the anchor. Resulting ΔE at the median path (thousands of cases): **0.511 / 1.010 / 1.474 /
1.906**; ΔE₄ = 1.906 slightly exceeds the four-week median added latent incidence (1,754) because it
also collects the elapsed tail of the three pre-anchor weeks, as it must. Local transmission uses
`q_i · E[1 − (1 + w_i·ψ_k·ΔE_k/E)^(−α)]` with ψ = [0.15, 0.35, 0.62, 0.85] — a shift of roughly one
generation time (15.4 d) so an onward generation cannot precede the importation. `q_i = P(≥1 onward
generation | importation)`.

**Absolute calibration — anchored on the realised base rate, not intuition.** Elapsed exportation
pressure at the anchor is `4.209 − [475×0.85 + 540×0.45 + 535.5×0.15]/1000 = 4.209 − 0.727 = 3.482`
thousand cases. With Σw = 3.875 the Poisson exposure is `E = 3.875 × 3.482 = 13.4925`
(thousand-case × weight units), and zero importations have been observed over it. The Jeffreys
posterior mean is `c_ref = 0.5/13.4925 = 0.03706` per 1,000 confirmed cases per unit w (last week's
equivalent was 0.0427; the prior run used 0.0440 — the fall is exactly "one more zero week banked",
which is the correct Bayesian direction). The posterior-predictive retrospective check is
`1 − (1 + 3.875×3.482/13.4925)^(−0.5) = 1 − 2^(−0.5) = 0.293`: we would have given a ~29% chance that
at least one of the nine had already recorded an importation, and observed the 71% branch.

**Connectivity weights w_i (relative, South Sudan = 1.00) and q_i — structural prior, evidence-based
where possible, flagged as a prior where not.** The active zone is eastern DRC / Ituri (Lancet ID
2026), which borders Uganda and South Sudan; informal daily cross-border movement for trade, health
care and family visits is documented on that corridor (PLOS GPH: ~5,000 crossings per market day,
unofficial points of entry preferred precisely because they lack health screening); Rwanda, Tanzania
and Kenya are the principal onward African destinations; land crossings including unofficial ones are
the dominant EVD introduction pathway (Tanzania QRA 2022). `q_i` is lower where preparedness is
stronger (Rwanda 0.25, Kenya 0.22, Tanzania 0.28) and higher where health systems are weakest (South
Sudan 0.45, CAR 0.45). Weights are unchanged from the prior run — nothing in this week's data changes
the corridor ranking.

| neighbour | w | q | imported +1 | imported +4 | local +4 |
|---|---|---|---|---|---|
| South Sudan | 1.00 | 0.45 | 0.0184 | **0.0647** | 0.0251 |
| Rwanda | 0.77 | 0.25 | 0.0143 | 0.0509 | 0.0109 |
| Tanzania | 0.50 | 0.28 | 0.0093 | 0.0340 | 0.0081 |
| Kenya | 0.45 | 0.22 | 0.0084 | 0.0307 | 0.0058 |
| Burundi | 0.34 | 0.35 | 0.0064 | 0.0235 | 0.0070 |
| Central African Republic | 0.32 | 0.45 | 0.0060 | 0.0221 | 0.0085 |
| Republic of the Congo | 0.20 | 0.35 | 0.0038 | 0.0140 | 0.0042 |
| Zambia | 0.16 | 0.28 | 0.0030 | 0.0113 | 0.0027 |
| Angola | 0.135 | 0.30 | 0.0026 | 0.0095 | 0.0024 |
| **ANY_NEIGHBOUR** | | | **0.0700** | **0.2336** | **0.0724** |

**P(ANY non-affected neighbour records an importation by +4) = 0.234** — meaningful but clearly less
likely than not, because nine neighbours have now gone twelve weeks and 4,209 cases with zero
importations, several have imposed screening, and DRC incidence has turned down. Uganda is excluded
from the neighbour set (it is a source, not a neighbour), but its realised **15 importations** are the
proof that the corridor mechanism is real; they are carried in the *relative* weights (the epicentre
is adjacent to Uganda and South Sudan), not in `c_ref`, because they occurred in May–June before
border screening scaled and would otherwise contaminate a calibration whose whole purpose is the
never-affected neighbours.

Revision vs the prior run: ANY imported +4 falls 0.313 → 0.234, decomposing as ~40% from the lower
simulated DRC path (ΔE₄ 2.157 → 1.906) and ~60% from the updated hazard constant
(c_ref 0.0440 → 0.0371).

Coherence at +4: max_i = 0.0647 ≤ ANY 0.2336 ≤ Σ_i = 0.2607 ✓ (local: 0.0251 ≤ 0.0724 ≤ 0.0747 ✓);
every series non-decreasing in k; local ≤ imported at every neighbour × horizon; all values interior
(min 0.0001, max 0.2336). ANY is computed from the **published, rounded** per-neighbour values, so
`ANY = 1 − ∏(1 − p_i)` is exact as printed (validator tolerance 5e-4).

---

## 9. Cross-deliverable coherence (the point of the combined pass)

Everything below is enforced by construction — the five deliverables read the same anchors and, for
four of the five, the same 200,000 simulated paths.

1. **Numbers ↔ turning points.** Both come from the *same* draws: the numbers CSV reports quantiles of
   the observed counts, the turning-point CSV reports regime frequencies of the latent paths behind
   those same counts. The declining median (weekly-equivalent new cases 475 → 468 → 440 → 416 → 393;
   median `a₄` = 0.945) sits squarely inside the `continued_trend` band [0.875, 1.005), which is why
   `continued_trend` is modal (0.48–0.52) without being dominant. Decline-side mass
   (`continued_trend` + `peak_decline`) rises **0.67 → 0.72** while "no more decline" mass
   (`plateau` + `reacceleration`) falls **0.33 → 0.28**, mirroring the fact that the median new-case
   path falls at every step. `reacceleration` of 0.15–0.18 is the same hedge that produces the fat
   upper tail in §4 (new-cases hi90 887 at +1 against a 535 median) — the shared 12% shock branch.
   Uganda's flat median (0 new cases) matches continued_trend 0.91 → 0.75, and its 4-week
   P(≥1 case) of 0.254 is literally 1 − continued_trend(+4) from the same draws.
2. **Numbers ↔ underreporting.** The §6 posterior is not a bolt-on: its coefficient of variation
   drives the ascertainment random walk inside the numbers simulation
   (σ_step = 0.5 · CV(ρ_DRC,cases) = 0.5 × 0.2012 = **0.1006**), so the underreporting distribution's
   width mechanically sets part of the numbers intervals. The projected cumulative CFR path
   (0.4552 → 0.4667) is the case-vs-death ascertainment gap made explicit: deaths are assumed better
   reported than cases (ρ 0.701 vs 0.625, ratio **1.12**), which is precisely why the reported
   death:case ratio (0.50–0.51) can sit above a plausible true BDBV CFR of ~0.45–0.55 without the
   model implying an implausible true CFR. Conversely, φ's mild downward drift in §4 is the same
   statement as §3.4's observation that case ascertainment is improving relative to deaths — and both
   are the reason §6 nudged ρ_cases *up* this week.
3. **Late reporting ↔ underreporting.** They share the ρ draws. `still_unreported_+4` is
   `1 − ρ·F_delay(≈32 d)`, so it converges on — and stays just above — `underreporting_rate` by
   construction: DRC cases **0.389 vs 0.375** (ratio 1.04); DRC deaths **0.305 vs 0.299** (1.02);
   Uganda cases **0.141 vs 0.138** (1.02); Uganda deaths **0.090 vs 0.088** (1.02). Backfill is
   therefore never double-counted as permanent undercount: the recoverable part is exactly Σ late
   (DRC cases 0.549 of the cohort), the permanent part is the residual. Same order of magnitude
   everywhere, and ≥ in all four cases, as the brief requires.
4. **Late reporting ↔ numbers.** `unreported_this_week` of 0.938 for DRC cases is why (a) the +1 90%
   interval is deliberately wide (327–887, a 2.7× ratio) and (b) L₀ was set to 475/week rather than
   the 59.0/day (413/week) implied by the final observed 4-day block: with three failed sitrep
   extractions inside the anchor week, the very recent dip is read cautiously and is **not**
   extrapolated at face value. The same evidence supplies the 15%-per-week forward batch term, which
   inflates the upper tail without moving the median — the asymmetric carrier of the
   "provisional-report" story of §3.3. Symmetrically, the *reason* the median still declines is that
   the corroborating signals (isolation stock, investigation queue) come from *different* sitreps than
   the one at risk.
5. **Spillover ↔ the rest.** Same affected set (DRC; Uganda), same anchor date and anchor values, same
   hotspot read (eastern DRC / Ituri, adjacent to Uganda and South Sudan). The importation hazard
   integrates the *simulated* DRC weekly incidence path, so the draws that §5 records as
   `reacceleration` are the same draws that produce the highest neighbour probabilities; Uganda's own
   importation hazard in §4 uses the identical incidence scaling. Because §4's median path now
   *declines* rather than being flat, spillover probabilities fall in step (ANY +4: 0.313 → 0.234) —
   the two deliverables could not move in opposite directions. Neighbours adjacent to the epicentre
   (South Sudan, Rwanda) top the ranking; distant DRC borders (Angola, Zambia, Republic of the Congo)
   sit an order of magnitude lower. Uganda's realised 15 importations anchor the corridor as real; its
   seven subsequent zero weeks with 0 active contacts are why all nine neighbour probabilities stay
   low in absolute terms — the same fact that sets Uganda's own 0.072/week hazard in §4.

---

## 10. Self-check summary

Run `python3 scripts/all_forecast_validate_2026-08-11.py` → **ALL CHECKS PASS (0 failures)**.

* **Shared frame**: `forecast_date` = 2026-08-11, `anchor_date` = 2026-08-08, `days_from_anchor`
  ∈ {8, 15, 22, 29} and `horizon_date` ∈ {2026-08-16, 08-23, 08-30, 09-06} verified identical in all
  four CSVs that carry them; `current_week_ending` = 2026-08-09 in the late-reporting CSV. All five
  headers match the specified schema exactly.
* **Interval ordering** `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` verified on all 32 numbers, 12
  underreporting and 36 late-reporting rows.
* **Numbers**: 16 rows/country; every value a non-negative integer; cumulative median = anchor +
  Σ median weekly-new exactly and cumulative lo90 ≥ anchor at every horizon; cumulative 90% width
  strictly widening on all four country × metric series; new-count *relative* 90% width strictly
  widening (absolute width dips 560 → 559 at +1→+2 only because the +1 window is 8 days — logged as a
  NOTE by the validator, not a failure); projected DRC cumulative CFR 0.4593–0.4667, inside the
  evidence band; Uganda new-case hi90 not collapsed to 0.
* **Turning points**: 40 rows/country; `continued_trend + any_substantial_change = 1.00` and
  `plateau + peak_decline + reacceleration = any_substantial_change` to 2 dp everywhere; deaths'
  `any_substantial_change` ≤ cases' at all 8 country × horizon pairs; profiles non-monotone where the
  dynamics warrant; every probability strictly interior (0.01–0.96).
* **Spillover**: 8 rows per neighbour × 9 + 8 ANY_NEIGHBOUR = 80 rows; non-decreasing in k;
  local ≤ imported everywhere; max_i ≤ ANY ≤ Σ_i for both events at all four horizons and
  ANY = 1 − ∏(1 − p_i) on the published rounded values; all interior.
* **Underreporting**: 6 rows/country; the 1 − x and 1/x transforms exact on reversed quantiles;
  Uganda underreporting < DRC for both metrics; no reporting_rate hi90 = 1.0 (max 0.985); rates 3 dp,
  factor 2 dp; no horizon columns.
* **Late reporting**: 18 rows/country; all three identities hold on the published medians to 3 dp;
  `still_unreported` non-increasing; all fractions in [0, 1]; `still_unreported_+4` ≥
  `underreporting_rate` and within a factor of 1.04 of it for all four country × metric pairs.
* **Traceability**: every outbreak figure in this document is reproduced by
  `scripts/all_forecast_evidence_2026-08-11.py` from `data/processed/` only; every method or parameter
  imported from outside carries a URL and the 2026-08-11 access date in §1.2.
