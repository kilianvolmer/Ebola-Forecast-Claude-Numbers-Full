# Turning-point / regime-change forecast — 2026 Bundibugyo EVD outbreak

**forecast_date:** 2026-09-22 (Tuesday)
**Output:** `forecasts/turning_points/2026-09-22_full.csv` (80 rows = 2 countries × 2 metrics × 5 events × 4 horizons)
**Prior:** `reasoning/2026-09-15_turning-point-forecast-full.md` + `forecasts/turning_points/2026-09-15_full.csv` — used as a prior and **materially revised, not copied** (§6).
**Scripts.** This run was asked not to modify any repository file other than the two outputs, so the analysis code lives in the session scratchpad rather than in `scripts/`. It reproduces the estimator stack of `scripts/turning_point_analysis_2026-09-15.py` unchanged (same de-spiker, same Poisson-GLM/OLS fits, same Cori implementation, same binary segmentation, same simulator), re-anchored on 2026-09-18:

- `/tmp/claude-0/-home-user-Ebola-Forecast-Claude-Numbers-Full/d5441aaf-d502-5970-9473-d4933140fc7b/scratchpad/tp_analysis_2026-09-22.py` — provenance/monotonicity audit, de-spiking, reconstruction-free weekly blocks, OLS-on-logs **and** Poisson-GLM growth fits with quasi-Poisson dispersion, Wallinga–Lipsitch R, Cori Rt with gamma quantiles and CDC MMWR trend classes, binary-segmentation change-point search with Bonferroni-corrected F-tests, 7-day and 14-day overdispersed terminal tests, run test, leave-one-out / drop-two robustness, day-of-week audit, reporting-artifact diagnostics, robust reference-growth estimator, horizon construction
- `.../tp_confounders_2026-09-22.py` — like-for-like partial-week comparison, within-week right-edge droop test, weekly growth-state autocorrelation, isolation-occupancy/yield history, outcome-channel deficit, three-lag death counterfactual, mirror-only (fallback-free) recomputation, forced re-test of last week's 2026-08-22 change-point, mirror-vs-CSV revision check
- `.../tp_sim_2026-09-22.py` — forward regime simulation with a 22-way sensitivity sweep and an evidence-weighted combined variant
- `.../write_tp_2026-09-22.py` — CSV emission + every coherence self-check (**OVERALL: PASS**, §9)
- `.../_turning_point_evidence_2026-09-22.json`, `.../_sim_2026-09-22.json` — machine-readable evidence blobs

This forecast estimates **P(the shape of the curve changes)** — a regime classification at each horizon endpoint. It is **not** a forecast of case or death counts, of spillover, or of under-ascertainment.

> **Headline.** **Last week's upward break did not hold; the curve has swung back down, and the swing is five days old.** The DRC case series fell in the terminal week — trailing-7 84.43 → **71.57**/day (×0.848) — and deaths fell harder, 43.29 → **34.14**/day (×0.789). Every one of last week's four upward instruments has reversed: the Cori case Rt went 1.030 → **0.969** [0.913, 1.027], P(R>1) 0.837 → **0.147**, CDC MMWR class *Likely growing* → **Likely declining**; the 21-day Poisson GLM went ×1.088 [1.018, 1.162] → **×0.947 [0.876, 1.024]**, its interval no longer above 1; and the 2026-08-22 change-point **evaporated** — forced at the same date on the extended sample its post-segment growth collapses from ×1.112 to **×1.019**/week, and the best split in the clean window is now 2026-09-02 pointing *down* (×0.925 → ×0.878, raw p = 0.0395, Bonferroni 0.59–1.00). The robust reference has accordingly moved from ×1.021 to **×0.950/week** for cases and ×0.982 → **×0.937/week** for deaths, so `continued_trend` now means *a mild decline persists* and the salient changes are a steeper, sustained descent (`peak_decline`) or a rebound (`reacceleration`). **But the turn is thin and is explicitly flagged.** The Sunday-aligned week ending 09-13 — the last *complete* phase-stable week — came in at 572 cases (×0.976) and 284 deaths (**×1.029, still up**); the entire downturn sits in the five days **2026-09-14 … 09-18**, the most right-truncated, most revision-prone part of the series, two of whose rows are INSP fallback scrapes the mirror has not yet reached. The fortnight tests **contradict** the week: cases 1,064 → 1,092 (**×1.026**), deaths 528 → 542 (**×1.027**), and on the fallback-free mirror-only series the fortnight is ×1.077. An identical downswing (90.57 → 69.57/day, −23 %) occurred four weeks ago and reverted within two; the lag-1 autocorrelation of weekly log-growth is **−0.27** for cases and **−0.21** for deaths, i.e. this shoulder oscillates rather than persists. Two artifact signatures fired: isolation occupancy jumped to a series-high 7-day mean of **903** (+11 %) while confirmations per occupied bed fell to **0.0843** — last week's pre-registered surveillance-expansion / confirmation-throughput branch — and the death series is now running **≈ 20–22 % below** what the lagged case rate implies at the historical deaths/case ratio (34.14 observed vs 42.8–43.7/day), with the unresolved confirmed pool up to **2,072** (+126/week) and outcomes/cases at 0.764. DRC cases are filed `continued_trend` 0.45 → 0.22 with `peak_decline` **0.23 → 0.27** now marginally the largest change probability and `plateau` climbing to **0.27** at +4 as the oscillation prior asserts itself; `any_substantial_change` is **0.55 → 0.78** for cases and **0.50 → 0.75** for deaths. **The reported death drop is flagged as substantially a recording artifact**, so the death filing carries its change mass in `plateau` (a bounded catch-up that reverts nets there by rule) rather than in `peak_decline`. Uganda is quiescent for an eighth consecutive run (93 days since the last case, 0 active contacts, dashboard 56 days stale) and stays overwhelmingly `continued_trend` (0.94 → 0.87); its hazard is nudged *down* from last week (ANY 0.07–0.16 → **0.06–0.13**) because seven more days of zero have passed **and** DRC's importation pressure is now falling rather than rising.

---

## 1. Sources

### Outbreak figures — repository only (no current-outbreak figures taken from the web)

| Item | File | Provenance |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation | `data/processed/DRC_numerical_data_daily.csv` — **120 rows, 2026-05-14 → 2026-09-18** | INSP RDC national sitreps, mirrored via `INRB-UMIE/BDBV2026-Data`; per-day provenance in `data/processed/DRC_numerical_data_daily_metadata.json` |
| **DRC anchor (both metrics)** | same file, row **`2026-09-18`** (a Friday) | **7,614** cumulative confirmed cases, **3,676** cumulative confirmed deaths |
| DRC outcome channels at their own endpoint | same file, row `2026-09-16` | **1,798** recovered, **905** suspects in isolation — the anchor row carries **no** recovered/isolation value |
| GitHub-mirror channel (fully parsed, repair-free) | `DRC_numerical_data_daily_metadata.json`, `github.files[*]` | `latest_date` **2026-09-16** for cases (**7,475**), deaths (**3,605**), recovered (**1,798**) and isolation (**905**) — the mirror advanced six days this week. Suspect channels remain frozen: `under_investigation` at 2026-08-04 (13,393), `cumulative_suspected` at 2026-08-04 (270), `cumulative_suspected_deaths` at 2026-07-11 (91) — **45 days** and **69 days** stale at the anchor. |
| INSP fallback scrape this run (the anchor row) | same metadata, `insp_fallback` | date `2026-09-18`, sitrep **N°127**, `https://insp.cd/sitrep-n127-mvebdb-18-09-2026/` (PDF `https://insp.cd/wp-content/uploads/2026/09/SitRep_MVEBDB_127_18_09_2026.pdf`) — `values: {cases: 7614, deaths: 3676}`; **only two grid indicators were found**, so recovered/isolation are absent rather than garbled. |
| INSP gap fallbacks, 2026-09-14 and 2026-09-17 | same metadata, `insp_gap_fallbacks` | 09-14 sitrep **N°123** `https://insp.cd/sitrep-n123-mvebdb-14-09-2026/` — cases 7,345, deaths 3,545, isolation 938, recovered 1,753. 09-17 sitrep **N°126** `https://insp.cd/sitrep-n126-mvebdb-17-09-2026/` — cases 7,541, deaths 3,639, recovered **"7"** (a tile fragment, correctly rejected by the pipeline). |
| Parser/mirror conflicts in the terminal window | same metadata, `github_parser_conflicts` | 2026-09-13 and 2026-09-15, both the same `recovered` tile-fragment error ("7" vs 1,726 / 1,776); **github_retained** in both cases. No conflict on any case or death value. |
| Uganda daily confirmed-case series | `data/processed/uganda/numerical_data_uganda_cases.csv` — 66 rows, 2026-05-15 → **2026-07-28** | Uganda MoH dashboard |
| **Uganda anchor (both metrics)** | same file + snapshot | **20** cumulative confirmed cases, **2** cumulative deaths (2026-07-28) |
| Uganda snapshot (deaths, contacts, admissions, imported/local split, testing, screening) | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` — rows 2026-07-21 and 2026-07-28 | 15 imported / 5 local, 18 recoveries, 0 current admissions, 0 active contacts, 821/831 contacts completed 21-day follow-up, 3,525 persons tested, 5,465 travellers screened |
| Uganda dashboard staleness | `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date = 2026-07-28`, `dashboard_updated_relative = "Updated 56 days ago"` |
| Documented INSP sitrep supersessions (revision-risk evidence) | `data/processed/outdated_INSP_reports.csv` | still **3** superseded reports (2026-06-01 N°18, 2026-07-02 N°49, 2026-05-19); **no new supersession this week** |

Both series are national-authority sources (INSP RDC; Uganda MoH), so no WHO-vs-aggregator reconciliation was required. The two countries keep **separate anchors and separate reporting cadences**; the INSP daily sitrep and the MoH dashboard are never mixed onto a common date. All week-over-week comparisons are on a **per-day rate basis** computed as differences of the cumulative series between two dated rows — never on raw weekly totals and never on reconstructed daily values.

Web searches run this session (§1, methods table) returned current-outbreak figures from news and encyclopaedia pages. **None of those numbers is used anywhere in this document or in the CSV.** Every outbreak figure below traces to a file under `data/processed/`.

### Data quality this run — clean, with the caveat now at the *last five days* rather than at a single tile

- `monotone cases: OK`, `monotone deaths: OK`, `monotone recov: OK` — all three cumulative series are strictly non-decreasing **as filed**. **Third consecutive repair-free run.**
- `deaths+recov<=cases violations: none`.
- `rows missing case or death value: ['2026-08-05']` — one row only, unchanged for seven weeks. The 08-04 → 08-06 increment (3,973 → 4,120) is spread evenly at 73.5/day; it sits outside every window used for the current read.
- `calendar gaps >1d:` last gap is `2026-07-27` (3 days). **From 2026-08-06 to the anchor the series is gap-free daily — 44 consecutive days.**
- **Last week's pre-registered revision check resolved cleanly.** The mirror advanced from 2026-09-10 to **2026-09-16** and matches the combined CSV exactly at that date (cases 7,475, deaths 3,605, recovered 1,798). No downward revision of the 09-11/09-12 fallback values was recorded, and `outdated_INSP_reports.csv` is unchanged at 3 entries.
- **The caveat.** Rows **2026-09-17** and **2026-09-18** are INSP fallback scrapes beyond the mirror's reach, and 09-17's `recovered` tile parsed as "7" (rejected). The same tile-fragment error appears at 09-13 and 09-15, where the mirror overrode it — so the INSP grid parser is demonstrably unreliable on the *recovered* tile in this period. Case and death tiles are internally plausible (+66, +73 cases and +34, +37 deaths) and monotone against the mirror's 09-16 values. §3.6 and §5 recompute the terminal read **with both fallback rows removed**.

**De-spiking.** A symmetric ±5-day median baseline with a ×2 threshold, excess redistributed over the preceding 7 days. The only event of consequence is **2026-07-22: excess 294.8 cases / 199.0 deaths**, identical to the last five runs. It sits **eight weeks before the anchor and inside no window used for the current read**. Because the terminal period has no spikes, **the de-spiked and raw Sunday weekly totals from 2026-08-02 onward are identical** (540, 579, 640, 563, 516, 586, 572), so nothing below depends on the de-spiking.

### Methods / parameters — from the literature, with citations

**Verified by web search/fetch this run (accessed 2026-09-22):**

| Parameter / method | How it is used here | Source |
|---|---|---|
| **Suppression is detected 5–10× faster than resurgence.** "Inherent latencies in pathogen transmission, coupled with smaller and intrinsically noisier case incidence across periods of subcritical spread, mean that resurgence cannot be reliably detected without significant delays of the order of the generation time of the disease, even when case reporting is perfect", whereas "lags in detecting resurgence can be at least **5–10 times longer** than for detecting control" — "often an order of magnitude longer". | **The central asymmetry of this run, and it cuts the opposite way from last week.** Last week this paper was used to discount an *upturn* at +1 (8 days ≈ half a generation interval). This week the terminal signal is a *downturn*, and the same result says a suppression signal is credible on a much shorter timescale. It is why `continued_trend` at +1 is raised only to 0.45 (versus 0.46 for a weaker-but-upward signal last week) and why `peak_decline` is allowed to become the largest single change probability rather than being capped as hard as last week's `reacceleration` was. | Parag KV, Donnelly CA. *Fundamental limits on inferring epidemic resurgence in real time using effective reproduction numbers.* PLoS Comput Biol 2022;18(4):e1010004. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1010004 ; https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9022826/ |
| **Right-truncation makes the most recent data look like a decline.** "Reporting delays can create a misleading impression of declining trends in recent data … This bias is due to 'right-truncation' of primary events …, where recent events are systematically under-represented because reporting delays cause some portion of these events to not yet be present in the real-time surveillance data." The degree of underestimation scales with the maximum reporting delay. | **The dominant confounder this week**, because the entire downturn is carried by the last five days. Tested directly in §3.6 (within-week droop test, mirror-only recomputation, leave-one-out) and it is the reason `continued_trend` and `plateau` are not squeezed further and `peak_decline` is held at 0.23–0.27 rather than pushed above 0.30. | Johnson KE, Tang ML, Tyszka E, et al. *Baseline nowcasting methods for handling delays in epidemiological data.* Wellcome Open Res 2026;10:614. doi:10.12688/wellcomeopenres.25027.2 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/ |
| **The DRC EVD national incidence curve is multimodal and oscillatory, and models do not anticipate its resurgences.** "The multiple Ebola resurgences associated with these instabilities have resulted in a **multimodal incidence pattern**"; the authors split the epidemic into an "incline phase … **oscillating I** … **oscillating II** … decline phase". On the February 2019 resurgence: their best multi-model approach "would also have failed to predict the February 2019 resurgence, like the other early projections". Best decline-phase 95 % PI coverage 80.6 %. | The direct precedent for treating a one-week downswing in a DRC EVD curve as weak evidence of a true peak, and the reason `reacceleration` is held at 0.22–0.24 rather than collapsed after the reversal. | Roosa K, Tariq A, Yan P, Hyman JM, Chowell G. *Multi-model forecasts of the ongoing Ebola epidemic in the Democratic Republic of Congo, March–October 2019.* J R Soc Interface 2020;17(169):20200447. https://royalsocietypublishing.org/doi/10.1098/rsif.2020.0447 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/ |
| **The 2018–2020 DRC EVD epidemic ran >24 months over three distinct spatial/temporal waves**, moving Beni/Mandima/Mabalako → Katwa/Butembo → back to Beni/Mandima/Mabalako before extinction around week 60. | Empirical scale of the oscillation: a national EVD curve in this setting rises and falls repeatedly over months. Supports the elevated upward jump hazard and the large `plateau` mass at +3/+4. | Analysis of individual-level data from the 2018–2020 Ebola outbreak in DRC, *Sci Rep* 2022;12:5534. https://www.nature.com/articles/s41598-022-09564-4 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/ |
| **EVD confirmation is throughput- and transit-limited.** Liberia's mobile laboratory raised daily capacity from **180 to 250 specimens** "at a time when the surveillance system was threatened by insufficient diagnostic capacity"; time from sample collection to laboratory receipt ranged **1–32 days** (mean 2.1 d). | The quantitative basis for the confirmation-throughput hypothesis tested in §3.6: isolation occupancy jumped 11 % to a series high while confirmations per occupied bed fell to 0.0843, i.e. suspects are accumulating faster than they are being confirmed. | Enhancing laboratory capacity during EVD heightened surveillance in Liberia, *Pan Afr Med J* (PMC6675925). https://pmc.ncbi.nlm.nih.gov/articles/PMC6675925/ ; GeneXpert mobile-laboratory experience, *PLoS Negl Trop Dis* 2017 (PMC5755746). https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5755746/ |

**Carried forward from earlier runs in this repository (cited there; used unchanged):**

| Parameter / method | Value used | Source |
|---|---|---|
| EVD serial ≈ generation interval, gamma | mean **15.3 d**, SD **9.3 d** → shape a = 2.707, rate b = 0.1769/d | WHO Ebola Response Team, NEJM 2014. https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 |
| R from growth rate r with gamma GI: `R = (1 + r/b)^a` | applied to every r below; the task's simple ~14-day-GI proxy `exp(14r)` is tabulated alongside | Wallinga & Lipsitch, Proc R Soc B 274:599–604 (2007). https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754 |
| Instantaneous Rt, renewal equation, Gamma(1,5) prior, 14-day sliding window | reported as "Cori Rt"; **known to lag genuine turns by construction** | Cori et al., AJE 2013 (EpiEstim). https://mrc-ide.github.io/EpiEstim/articles/full_EpiEstim_vignette.html ; window-free critique: Parag KV, PLoS Comput Biol 2021;17(9):e1009347. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1009347 |
| **Risk-averse reproduction number** `E = ΣR_j²/ΣR_j`; E signalled resurgence **2–12 days earlier than R** | a national R **understates** resurgence hazard under health-zone heterogeneity — this week it is the reason `reacceleration` is not driven below ~0.22 even after the downturn | Parag KV, Thompson RN, Donnelly CA, PLoS Comput Biol 2023;19(7):e1011332. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011332 |
| **Turning points are intrinsically unpredictable**: "the time at which the growth in the number of infected individuals halts and starts decreasing cannot be calculated with certainty before the turning point is actually attained" — attributed to inherent mathematical properties rather than data limitations | the formal warrant for probabilities over regimes, for `continued_trend` never being driven below ~0.20, and for `peak_decline` being capped rather than allowed to run | Castro M, Ares S, Cuesta JA, Manrubia S, PNAS 2020;117(42):26190–26196. doi:10.1073/pnas.2007868117. https://arxiv.org/abs/2004.08842 |
| **Overlapping sub-epidemics generate plateaus followed by resurgence**; a plateau is followed by resurgence when new sub-epidemics are triggered once cumulative cases exceed a threshold; ensemble(4) beat ARIMA in 69.4 % of 30-day forecasts | the mechanism by which this shoulder keeps producing up-and-down weeks; the main structural argument for a large `plateau` mass | Chowell G, Dahal S, Tariq A, Roosa K, Hyman JM, Luo R, PLoS Comput Biol 2022; medRxiv 2022.06.19.22276608. https://pmc.ncbi.nlm.nih.gov/articles/PMC9258290/ |
| **Change-point detection has a quantified delay/false-positive trade-off**: median detection delay **17 days** at a 0.8 posterior threshold with 1 % false detection; **28 days** at 0.99 for 0.5 % | last week's 2026-08-22 change-point reached the 28-day/0.5 % threshold on 2026-09-19 — and **failed it**, collapsing to ×1.019/week on the extended sample (§3.5) | Johnson P, Pedersen JL, *Sci Rep* 2025;15:20545. https://doi.org/10.1038/s41598-025-01944-w |
| **An EVD curve that has passed its inflection point can reverse** — a Richards turning point is where accumulation changes "from increasing to decreasing, **or vice versa**" | direct precedent for the bidirectional treatment of turning points | Wang X-S, Zhong L, *Math Biosci Eng* 2015;12(5):1055–1063. https://www.aimsciences.org/article/doi/10.3934/mbe.2015.12.1055 |
| **Awareness-driven behaviour change bends epidemics toward plateaus, shoulders and lag-driven oscillations** | the structural justification for an AR(1) growth-state model, and — this week — for **lowering** its persistence, since the observed lag-1 autocorrelation of weekly growth is negative | Weitz JS, Park SW, Eksin C, Dushoff J, PNAS 2020. https://www.pnas.org/doi/10.1073/pnas.2009911117 |
| **EVD tails are long and asymmetric**: West Africa ~10 months to peak but cases for a further ~18 months | the prior that a post-peak EVD curve decays slowly; sets the reversion level `μ` and caps `peak_decline` | Frieden TR et al., NEJM 2016. https://www.nejm.org/doi/full/10.1056/NEJMsr1513109 |
| **The 42-day rule is not a 95 % criterion**: **63 days** for preliminary cessation plus **90 days** enhanced surveillance; >95 % confidence only at **42 + 90 = 132 days**. Documented flare-ups **51, 68, 78 and 80 days** after end-of-outbreak declarations | the Uganda hazard schedule: 93 days elapsed at `forecast_date`, 98–119 days at the four horizons | *A Quantitative Framework for Defining the End of an Infectious Disease Outbreak*, Am J Epidemiol. https://pmc.ncbi.nlm.nih.gov/articles/PMC8024054/ |
| **Conflict events reverse an otherwise declining EVD trajectory** in DRC (2018–2020 Nord-Kivu) | empirical basis for the upward jump hazard `p_up` | Wells CR et al., PNAS 2019. https://www.pnas.org/doi/10.1073/pnas.1913980116 |
| Nuisance background changes masquerade as epidemic change points | reason the change-point search is confined to a clean window and Bonferroni-corrected | Juodakis & Marsland, *Statistical Papers* 2022. https://pmc.ncbi.nlm.nih.gov/articles/PMC8977442/ |
| Change-point detection on surveillance trends | binary segmentation on log de-spiked daily incidence, min segment 8, 11, 14 d, RSS + F-test | Eales et al. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7616874/ |
| Trend classification from P(R > 1): Growing > 0.90; Likely growing 0.75–0.90; Not changing 0.25–0.75; **Likely declining 0.10–0.25**; Declining < 0.10 | applied to the Cori posteriors in §3.4 — cases are **"Likely declining"**, deaths **"Declining"** | CDC, MMWR 2024;73(46). https://www.cdc.gov/mmwr/volumes/73/wr/mm7346a3.htm |
| Reporting delay biases the most recent Rt/incidence **downward**; DRC EVD mature-phase Rt fluctuated **around 0.9** | the reason a terminal downturn is the *expected* artifact, and the basis for the `μ` attractor — which the data now agree with rather than contradict | *Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019*, Epidemics 26:128–133. https://www.sciencedirect.com/science/article/pii/S175543651830166X |
| Nowcasting occurred-but-not-yet-reported counts before reading a recent downturn | the right-truncation argument in §3.6 | Höhle & an der Heiden, Biometrics 2014. https://pubmed.ncbi.nlm.nih.gov/24930473/ |
| Rt varies substantially **between health zones** within one DRC EVD epidemic | the "national aggregation hides geography" caveat | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6807257/ |
| Onset-to-outcome in EVD ≈ **7.5 d**; case→death notification lags ~2–3 d | the 1–3 week case→death regime lag in the coupled simulation | https://pmc.ncbi.nlm.nih.gov/articles/PMC4707560/ |
| EVD can re-emerge from survivor persistence months to years later | keeps Uganda `reacceleration` strictly above zero past the 42-day mark | https://www.frontiersin.org/journals/virology/articles/10.3389/fviro.2023.1227314/full |
| **No licensed BDBV vaccine** — Ervebo/rVSV-ZEBOV is *Zaire*-specific | no engineered truncation lever → longer shoulders, slower declines, no ring-vaccination brake on a rebound | https://cepi.net/bundibugyo-virus-what-it-and-what-it-not |

---

## 2. Framing

### Countries included and excluded

- **DRC — included.** Active national transmission, ~72 confirmed cases/day at the anchor, 905 suspects in isolation and 2,072 unresolved confirmed cases on the last fully-populated row. Not remotely closed.
- **Uganda — included** as a *contained-but-not-closed* chain. It is **not** an excluded "single imported/recovered case": the MoH snapshot records 20 cumulative confirmed with **15 imported and 5 local** plus **2 deaths**, i.e. genuine onward domestic transmission occurred. The chain is quiescent (last new confirmed case **2026-06-21**; 0 current admissions; 0 active contacts; 821/831 listed contacts completed 21-day follow-up; 18 of 20 recovered). The repository contains **no record of a formal end-of-outbreak declaration**, so it still counts.
- **Excluded: none.** No third country appears anywhere in `data/processed/`. Had Uganda been only a single imported, recovered case it would have been excluded under the task's rule; the 5 local cases and 2 deaths rule that out. (Recorded explicitly because the exclusion rule requires it.)

### Anchors

Both DRC metrics have a value on the same terminal date, so a single DRC anchor is used.

| country | metric | anchor_date | anchor value |
|---|---|---|---|
| DRC | cases | **2026-09-18** | **7,614** cumulative confirmed cases |
| DRC | deaths | **2026-09-18** | **3,676** cumulative confirmed deaths |
| Uganda | cases | 2026-07-28 | 20 cumulative confirmed cases |
| Uganda | deaths | 2026-07-28 | 2 cumulative deaths |

Supporting DRC values, taken at **2026-09-16**, the last row on which they exist: **1,798** recovered, **905** suspects in isolation. Frozen channels: 13,393 suspects under investigation and 270 cumulative suspected cases (both 2026-08-04, **45 days stale at the anchor**), 91 cumulative suspected deaths (2026-07-11, **69 days**). Naive cumulative CFR at the anchor **48.28 %** (3,676/7,614).

### Horizons

Week-ending day verified as **Sunday** in code (the newest Sunday row in `data/processed/DRC_numerical_data_daily.csv` is 2026-09-13; every prior forecast in this repository uses Sunday). `forecast_date` 2026-09-22 is a Tuesday, so the next four Sunday week-endings on/after it are:

| horizon | horizon_date | weekday | days_from_anchor, DRC (2026-09-18) | days_from_anchor, Uganda (2026-07-28) |
|---|---|---|---|---|
| +1 | 2026-09-27 | Sunday | **9** | **61** |
| +2 | 2026-10-04 | Sunday | **16** | **68** |
| +3 | 2026-10-11 | Sunday | **23** | **75** |
| +4 | 2026-10-18 | Sunday | **30** | **82** |

Each horizon is a **point-in-time snapshot**: the regime at `horizon_date` versus the anchor trajectory. Paths that fall then recover (or rise then fall back) net to `plateau`. **No monotonicity is imposed across +1→+4**; this run happens to produce monotone series on all 20 event tracks (§9), which is an outcome, not a constraint.

### 2.1 Operational definition of the four regimes — and how the reference trajectory moved *back*

The regimes are endpoint comparisons on two quantities computed from the **reported** curve:

- `g_k` — the **local weekly log-growth** of the reported de-spiked curve in the week ending at horizon *k*;
- `N_k` — the **net log level change** from the anchor week to the week ending at horizon *k*; `E_k = k·d_ref` is what pure continuation would deliver.

**The reference drift `d_ref` has now moved four times in four weeks, and for cases it has crossed back into negative territory:**

| run | DRC cases `d_ref` | DRC deaths `d_ref` | what `continued_trend` meant |
|---|---|---|---|
| 2026-08-25 | ≈ ×0.96/week (a crest) | ≈ ×0.96/week | "the crest holds" |
| 2026-09-01 | ×0.913/week | ×0.876/week | "the post-peak decline grinds on" |
| 2026-09-08 | ×0.995/week | ×0.913/week | "the shoulder persists at ~80 cases/day" |
| 2026-09-15 | ×1.021/week | ×0.982/week | "mild renewed growth persists at ~85 cases/day" |
| **2026-09-22** | **×0.950/week** | **×0.937/week** | **"a mild decline persists from ~72 cases/day; deaths ease ~6 %/week"** |

**That the reference has flipped sign twice in three weeks is itself the single most important qualitative finding of this run**, and it is why the filing leans heavily on `plateau` at the longer horizons: an estimator that keeps changing sign is describing an oscillation, not a trend.

The bands must be set so that **the current state falls inside `continued_trend`** — otherwise "no substantial change" would be assigned zero probability by construction. The gates are **unchanged from 2026-09-08 and 2026-09-15** so the three filings are directly comparable:

| gate | value | justification |
|---|---|---|
| `TAU_G` (half-width of the same-drift band on `g_k`) | **0.09** | ≈ 0.9 σ of the *pure sampling* week/week log-ratio and ≈ **0.54 σ** of the **observed** week/week log-ratio scatter (which is 0.167 for cases this run) |
| `TAU_N0` (net-level tolerance at +1, scaling `√k`) | **0.12** | ≈ 1.7 × the weekly reported-count CV; grows as independent weekly noise accumulates → 0.12, 0.17, 0.21, 0.24 |
| `THETA_UP` (a rise must reach this local growth) | **+0.05/week** | Rt-anchored: with the gamma GI this is **R_WL = 1.113**, genuinely supercritical rather than a wobble across R = 1 |
| `THETA_DN` (a clear descent must reach this) | **−0.07/week** | **R_WL = 0.854**; combined with a level ≥12 % below the anchor week, a decisive descent rather than a shallow drift |
| level gates | `N_k ≥ +0.15` forces `reacceleration`; `N_k ≤ −0.12` required for `peak_decline` | prevents a large level shift with flat local growth from being mis-filed as "no change" |

Classification, in order (mutually exclusive and exhaustive):

1. **`continued_trend`** — `|g_k − d_ref| ≤ 0.09` **and** `|N_k − E_k| ≤ 0.12√k`. Verified in code: `cases: continuation g=-0.0513 sits inside [-0.1413,+0.0387]` (weekly ×0.868…×1.040); `deaths: continuation g=-0.0647 sits inside [-0.1547,+0.0253]` (weekly ×0.857…×1.026). The status quo is "no substantial change", as required.
2. an **upward** departure (`N_k − E_k > 0.12√k`, or `g_k − d_ref > 0.09` with the level not collapsing) → **`reacceleration`** if `g_k ≥ +0.05` with `N_k ≥ 0`, or `N_k ≥ +0.15`; otherwise **`plateau`**.
3. a **downward** departure → **`peak_decline`** if `N_k ≤ −0.12` **and** `g_k ≤ −0.07`; otherwise **`plateau`**.

**Stated openly: with `d_ref` negative, "the decline stops and the curve bounces back to where it was a fortnight ago" scores as `reacceleration`, not as `plateau`.** A rebound from 71.6 to ~80 cases/day is `N ≈ +0.11` with `g ≈ +0.11`, which clears `THETA_UP` — and that is the *right* reading, because relative to a −5 %/week reference a return to +11 %/week genuinely is a marked upward change in growth. Symmetrically, `peak_decline` is **not** simply "the decline continues": continuing at exactly −5.1 %/week for four weeks gives `N_4 = −0.205` but `g = −0.0513`, which fails the `g ≤ −0.07` gate and is therefore **`continued_trend`**. `peak_decline` requires descending *faster* than the current reference **and** clearing both gates. Both conventions are the mirror image of last week's and are disclosed so a reader can re-cut them.

### 2.2 What each regime would look like on the reported curve at +4 (2026-10-18)

DRC cases, anchor week **71.57/day**, `E_4` = 4 × (−0.0513) = −0.205:

| regime | reported week ending 2026-10-18 |
|---|---|
| `continued_trend` | roughly **46–74 cases/day** (level within `exp(E_4 ± 0.24)` of the anchor week; central expectation ≈ **58/day**) **and** that week's growth between **×0.868 and ×1.040** |
| `reacceleration` | ≥ ~**72/day and rising ≥5 %/week** (R_WL ≳ 1.11), or ≥ ~**83/day** on level alone |
| `peak_decline` | ≤ ~**63/day** *and* still falling at ≥7 %/week (R_WL ≲ 0.85) |
| `plateau` | anything else — e.g. ~65–80/day reached by a path that broke the current drift, or a dip that recovered, or a slide that halted |

---

## 3. DRC — evidence and arithmetic

### 3.1 What the prior run predicted, and how it resolved

The 2026-09-15 run pre-registered eight indicators. Six were resolvable, and **five of the six resolved against last week's upward read**:

| pre-registered item | outcome |
|---|---|
| #1 "The next Sunday block (week ending 2026-09-20). ≥ 91/day (≥ 637/week) makes three consecutive rising weeks and would push `reacceleration` above 0.35; ≤ 78/day (≤ 546/week) breaks the run." | **Partially resolvable and pointing down.** The week ending 09-20 is not yet complete in the repository; the week ending **2026-09-13** came in at **572 (81.71/day), ×0.976** — neither trigger fired numerically, but the **run of rising weeks broke**. The five days after it (09-14…09-18) are running at **71.20/day**, well below the 78/day trigger. |
| #2 "Whether the GitHub mirror catches up to 09-11/09-12 and confirms 7,113 / 7,200 and 3,437 / 3,475." | **Resolved, clean.** The mirror advanced to **2026-09-16** and matches the CSV exactly (7,475 / 3,605 / 1,798). No downward revision, no new supersession. The fallback rows were sound. |
| #3 "Case Rt: a second consecutive reading above 1 (P(R>1) > 0.90) confirms; a fall back below 0.96 reclassifies the turn as a wobble." | **Reversed.** Rt fell 1.030 → **0.969**, P(R>1) 0.837 → **0.147**, class *Likely growing* → **Likely declining**. The numeric trigger (0.96) was missed by 0.009; the class change is unambiguous. |
| #4 "The 21-day Poisson-GLM interval. If it stays entirely above 1 next week the change-point promotes to 'established' under the 28-day / 0.5 % threshold, which 2026-08-22 reaches on 2026-09-19." | **Failed.** ×1.088 [1.018, 1.162] → **×0.947 [0.876, 1.024]**. The 28-day threshold date arrived with the change-point gone (§3.5). |
| #5 "Isolation occupancy above ~870 *with* yield above ~0.10 confirms genuine pressure; occupancy up with yield below ~0.09 reclassifies the rise as surveillance expansion." | **The surveillance-expansion branch fired.** Occupancy 813.4 → **903.0** (above 870); yield 0.1054 → **0.0843** (below 0.09). |
| #6 "Incremental deaths/case ≥ 0.55 with a shrinking pool means the backfill is completing; ~0.50 with the pool growing +100/week means deaths remain under-recorded at the right edge." | **The under-recording branch fired.** Incremental deaths/case 0.517 → **0.477**; unresolved pool 1,953 → **2,072** (+126/week). |
| #7 "Reactivation of the suspect channels." | **Did not happen.** `under_investigation` still frozen at 13,393 (2026-08-04). |
| #8 "Uganda: any non-zero row, or any advance of `dashboard_as_of_date`." | **Neither.** Still 2026-07-28; staleness 49 → 56 days. |

**Verdict on the prior run.** Its direction was wrong: it moved the reference into mild growth and made `reacceleration` the largest change probability at +2/+3/+4. Its *hedging* was right — it kept `any_substantial_change` at 0.54–0.80 and never declared growth, and it explicitly warned that "no terminal move is statistically significant". The lesson carried into this run is **not** to make the mirror-image error: the evidence for a downturn now is *weaker* than the evidence for an upturn was last week (one falling week, not two; Rt inside its CI of 1; no change-point at all), and this document is built so that a third reversal in three weeks would be an in-sample outcome, not a surprise.

### 3.2 The reconstruction-free weekly block series

Every figure below is a **difference of two dated cumulative values** — no interpolation, no reconstruction, no tile repair. Trailing-7 blocks anchored on 2026-09-18 (a **Friday**; last week's anchor was a Saturday, so the block *phase* has shifted by one day and the block levels are not row-for-row comparable with last week's — the Sunday-aligned series below is the phase-stable comparison):

| week ending | cum. cases | Δ | cases/day | ×prev | cum. deaths | Δ | deaths/day | ×prev |
|---|---|---|---|---|---|---|---|---|
| 2026-08-07 | 4,209 | 535 | 76.43 | — | 1,916 | 295 | 42.14 | — |
| 2026-08-14 | 4,843 | 634 | **90.57** | ×1.185 | 2,272 | 356 | **50.86** | ×1.207 |
| 2026-08-21 | 5,458 | 615 | 87.86 | ×0.970 | 2,606 | 334 | 47.71 | ×0.938 |
| 2026-08-28 | 5,945 | 487 | **69.57** | ×0.792 | 2,862 | 256 | **36.57** | ×0.766 |
| 2026-09-04 | 6,522 | 577 | 82.43 | ×1.185 | 3,134 | 272 | 38.86 | ×1.062 |
| 2026-09-11 | 7,113 | 591 | 84.43 | ×1.024 | 3,437 | 303 | 43.29 | ×1.114 |
| **2026-09-18 (anchor)** | **7,614** | **501** | **71.57** | **×0.848** | **3,676** | **239** | **34.14** | **×0.789** |

Sunday-aligned weekly totals (identical de-spiked and raw from 08-02 onward): cases 540 → 579 → 640 → 563 → 516 → 586 → **572**; deaths 270 → 304 → 367 → 302 → 270 → 276 → **284**. Week-over-week: cases ×1.072, ×1.105, ×0.880, ×0.917, ×1.136, **×0.976**; deaths ×1.126, ×1.207, ×0.823, ×0.894, ×1.022, **×1.029**.

**Read that carefully. On the last *complete*, phase-stable week the case curve fell only 2.4 % and the death curve actually *rose* 2.9 %.** The entire downturn lives in the partial week:

**Partial current week (2026-09-14 … 09-18, five days, Mon–Fri):** cases **71.20/day** against **85.40/day** over the *same five weekdays* one week earlier → **×0.834**; deaths **33.20/day** against **42.20/day** → **×0.787**. The daily case increments over the terminal seven days are **87, 58, 87, 59, 71, 66, 73** and the death increments **38, 35, 35, 32, 28, 34, 37**.

**Span arithmetic (cases).** One week ×0.848. Two weeks 71.57/82.43 = ×0.868 → ×0.932/week. Three weeks 71.57/69.57 = ×1.029 → **×1.009/week**. Four weeks 71.57/87.86 = ×0.815 → ×0.950/week. **The three-week span is still positive** — because three weeks ago the curve was at its late-August trough of 69.57/day, which the current 71.57/day has only just undercut on the way back down.

**Span arithmetic (deaths).** One week ×0.789; two weeks ×0.937/week; three weeks ×0.977/week; four weeks ×0.920/week. All negative, but the one-week value is an outlier against the other three.

### 3.3 The estimator ladder — cases split by window, deaths coherently down

Log-linear fits on de-spiked daily incidence, windows ending at the anchor; OLS-on-logs and a Poisson GLM with quasi-Poisson dispersion φ:

| window | cases, Poisson GLM weekly factor [95 % CI] | φ | R_WL | deaths, Poisson GLM weekly factor [95 % CI] | φ | R_WL |
|---|---|---|---|---|---|---|
| 7 d | ×0.864 [0.551, 1.353] | 2.14 | 0.711 | ×0.916 [0.588, 1.428] | 0.36 | 0.819 |
| 10 d | **×0.764 [0.614, 0.952]** | 1.62 | 0.516 | ×0.796 [0.620, 1.023] | 0.52 | 0.577 |
| 14 d | ×0.886 [0.778, 1.010] | 1.61 | 0.757 | **×0.821 [0.709, 0.950]** | 0.49 | 0.625 |
| 21 d | ×0.947 [0.876, 1.024] | 1.99 | 0.885 | ×0.923 [0.839, 1.016] | 1.45 | 0.835 |
| 28 d | **×1.017 [0.963, 1.074]** | 2.20 | 1.037 | ×0.983 [0.925, 1.045] | 1.38 | 0.964 |
| 35 d | ×0.981 [0.945, 1.019] | 2.14 | 0.959 | **×0.946 [0.907, 0.986]** | 1.34 | 0.883 |

Reading: **for cases the ladder is split by window length.** The short windows (7–21 d) are all below 1, and the **10-day fit's interval excludes 1 from above** (×0.764 [0.614, 0.952]) — the mirror image of last week's significantly-supercritical 21-day fit. But the **28-day fit is ×1.017, still above 1**, and the 35-day is ×0.981. So: the last one to three weeks are down, the last month is flat. Dispersion has risen back to φ ≈ 1.6–2.2 on the short windows (from 0.8–1.4 last week), i.e. the daily series is noisier again, which widens the intervals legitimately.

**For deaths the ladder is coherently negative**: every window is below 1, and **two windows have intervals entirely below 1** (14 d ×0.821 [0.709, 0.950]; 35 d ×0.946 [0.907, 0.986]). This is the first run in which the death side is unambiguously declining on its own estimators — which is exactly why §3.6's finding that the death series is running 20 % *light* relative to the case rate matters so much.

**Robust reference (`d_ref`).** As in every prior run, the reference trend is taken at **weekly resolution** as the **median of seven views** (the 1-, 2-, 3- and 4-week backward spans and the log-linear slopes through the last 3, 4 and 5 trailing-7 block levels) — a Theil–Sen-like robust summary:

| metric | views (log-growth per week) | **median `d_ref`** | s_d (spread) |
|---|---|---|---|
| cases | −0.1652, −0.0706, +0.0094, −0.0513, −0.0706, +0.0109, −0.0216 | **−0.0513 (×0.950)** | 0.0608 |
| deaths | −0.2373, −0.0647, −0.0229, −0.0837, −0.0647, −0.0098, −0.0501 | **−0.0647 (×0.937)** | 0.0755 |

So: **cases declining 5.0 %/week (R_WL = 0.892, `exp(14r)` = 0.903, halving time 13.5 weeks), deaths declining 6.3 %/week (R_WL = 0.865, `exp(14r)` = 0.879, halving time 10.7 weeks).** Five of seven case views are negative but **two are positive** and the spread (0.061) is larger than the median's magnitude — the case reference is not well determined. All seven death views are negative, but the spread (0.076) is larger still because of the −0.2373 one-week outlier.

**Weekly growth-state autocorrelation — the diagnostic that reframes the whole run.** The six weekly log-growths for cases are +0.1698, −0.0304, −0.2334, +0.1696, +0.0240, −0.1652 (sd **0.167**), giving a lag-1 autocorrelation of **r₁ = −0.274**. For deaths: +0.1880, −0.0638, −0.2660, +0.0606, +0.1079, −0.2373 (sd 0.187), **r₁ = −0.213**. With only six observations the standard error is ≈ 0.41 so neither is significant — but **both are negative, and the sign matches the visible alternation of the block series**. A negative autocorrelation means the modal behaviour after a down week is a partial bounce, not continuation. This is the quantitative form of the sub-epidemic/oscillation mechanism (Chowell et al. 2022; Roosa et al. 2020), and it is why the simulation's persistence parameter is pushed down (§3.7) and why `plateau` takes the largest share at +4.

### 3.4 Cori Rt — the lagging instrument has turned back down

| date | cases Rt [95 %] | P(R>1) | CDC MMWR class | deaths Rt [95 %] | P(R>1) | class |
|---|---|---|---|---|---|---|
| 2026-08-15 | 1.055 [0.996, 1.115] | 0.966 | Growing | 1.128 [1.044, 1.215] | 0.999 | Growing |
| 2026-08-22 | 1.054 [0.995, 1.114] | 0.964 | Growing | 1.111 [1.029, 1.195] | 0.996 | Growing |
| 2026-08-29 | 0.927 [0.873, 0.983] | 0.006 | Declining | 0.921 [0.848, 0.997] | 0.021 | Declining |
| 2026-09-05 | 0.942 [0.887, 0.999] | 0.022 | Declining | 0.856 [0.784, 0.930] | 0.000 | Declining |
| 2026-09-12 | 1.030 [0.971, 1.090] | 0.837 | Likely growing | 0.952 [0.875, 1.032] | 0.117 | Likely declining |
| **2026-09-18** | **0.969** [0.913, 1.027] | **0.147** | **Likely declining** | **0.943** [0.865, 1.024] | **0.080** | **Declining** |

The case Rt has now printed *Growing, Growing, Declining, Declining, Likely growing, Likely declining* in six readings. **An instrument that alternates class every two readings on a 14-day window is describing noise around R ≈ 1, not a sequence of turns.** Both the current mean (0.969) and last week's (1.030) sit inside each other's 95 % intervals. The correct summary is that DRC transmission has been hovering at or just below criticality for six weeks. Two corrections apply and they pull in opposite directions: reporting delay biases the newest Rt **downward** (Epidemics 26:128–133), so 0.969 is if anything a floor; while Parag et al. (2023) show a national R **understates** resurgence hazard under health-zone heterogeneity, which also argues 0.969 understates the upside. Neither supports reading 0.969 as a confirmed decline.

### 3.5 Change-point search — last week's change-point has evaporated

Binary segmentation on log de-spiked daily incidence, clean window 2026-08-08 → anchor (42 points), minimum segment 8, 11 and 14 days:

| metric | minseg | change-point | weekly factor pre → post | F | raw p | Bonferroni p |
|---|---|---|---|---|---|---|
| cases | 8 | 2026-09-02 | ×0.925 → ×0.878 | 3.52 | 0.0395 | 1.000 (27 splits) |
| cases | 11 | 2026-09-02 | ×0.925 → ×0.878 | 3.52 | 0.0395 | 0.829 (21 splits) |
| cases | 14 | 2026-09-02 | ×0.925 → ×0.878 | 3.52 | 0.0395 | 0.592 (15 splits) |
| deaths | 8 | 2026-09-05 | ×0.892 → ×0.820 | 3.75 | 0.0328 | 0.884 |
| deaths | 11 | 2026-09-05 | ×0.892 → ×0.820 | 3.75 | 0.0328 | 0.688 |
| deaths | 14 | 2026-09-05 | ×0.892 → ×0.820 | 3.75 | 0.0328 | 0.491 |

**The decisive test.** Last week's change-point was at **2026-08-22** with a post-segment growth of **×1.112/week** (raw p = 0.0062, Bonferroni 0.056–0.131), stable across all three minimum segment lengths, and it was promoted to "the reference trend" because 21 days had elapsed — past Johnson & Pedersen's 17-day median detection delay. Forcing the split at that same date on this week's extended sample gives **×0.998 → ×1.019/week**. The post-change-point growth has collapsed from +11.2 %/week to **+1.9 %/week**. Johnson & Pedersen's 28-day / 0.5 %-false-detection threshold for 2026-08-22 fell on **2026-09-19**, three days before this forecast date — and the change-point did not survive to meet it. **The 2026-08-22 change-point is now best read as a false detection, exactly the failure mode that paper quantifies.**

The best split in the current window, 2026-09-02, points *down* but is far from significant after correction (Bonferroni 0.59–1.00). Searching a shorter window (2026-08-15 → anchor) returns 2026-08-26 with ×0.733 → ×0.968 at minseg 8/11 — i.e. it locates the late-August *trough*, not a trend break. **There is no statistically credible change-point in this series right now, in either direction.**

**Overdispersed terminal tests.** Cases 591 → 501 (×0.848), dispersion φ = 3.47 estimated from daily residuals about a local 7-day mean over the last 28 days → z = **−1.46**, p = **0.144**. Deaths 303 → 239 (×0.789), φ = 2.46 → z = **−1.75**, p = **0.080**. Extending to a fortnight for more power: cases 1,064 → **1,092 (×1.026)**, z = +0.32, p = **0.75**; deaths 528 → **542 (×1.027)**, z = +0.27, p = **0.79**.

**This is the calibration fact of the run.** (i) Neither terminal drop reaches conventional significance, though the death drop at p = 0.080 is the closest any terminal move has come in this forecast series. (ii) **Both fortnight tests are positive.** The one-week drops are, at fortnight resolution, redistributions *inside* the fortnight — precisely the argument this repository used last week to dismiss the one-week death *rise*, applied now symmetrically to a one-week fall.

**Run test.** The trailing-7 block series has **1 falling week** for both metrics (P = 0.50 under a coin-flip null). One week is no evidence at all on its own; the read rests on the conjunction with the Rt fall, the short-window fits, and the death-side coherence.

### 3.6 Confounders — is the drop real?

| candidate artifact | direction | assessment |
|---|---|---|
| **Right-truncation / reporting delay** | makes the terminal week look **too low** — i.e. manufactures exactly this drop | **The dominant confounder this run.** Johnson et al. (2026): "reporting delays can create a misleading impression of declining trends in recent data … recent events are systematically under-represented". The entire signal sits in the five days 09-14…09-18. Two partial defences: (a) the **within-week droop test** is negative — the last three days average 70.0/day against 72.75/day for the first four (ratio **0.962**), and the two lowest days (58 on 09-13 and 59 on 09-15) are *not* at the right edge; (b) the **mirror-only series**, which ends 09-16 and excludes both fallback rows, still shows the fall (85.71 → **76.14**/day, ×0.888). Neither defence rules out a *uniform* upward revision of the whole recent period, which is the form revision has taken in this series before (3 superseded sitreps on file). **This is the single largest reason `peak_decline` is not filed above 0.27.** |
| **Backlog dump** | could manufacture a rise, not a fall | Not applicable in this direction; noted for completeness. The de-spiker flagged nothing after 2026-08-01. |
| **Leave-one-out / drop-two robustness** | tests whether one or two bad days carry the drop | **The drop survives.** Dropping *any* single day from the terminal week leaves 69.00–73.83/day, **every value below the prior week's 84.43**. Dropping the **two lowest** days (58, 59) still leaves **76.80/day**, ×0.910 on the prior week — so even in the most favourable reconstruction the week is down 9 %. Deaths: leave-one-out 33.50–35.17/day, all below 43.29; dropping the two lowest leaves 35.80/day (×0.827). **The drop is not one or two bad days.** |
| **The two INSP-fallback rows (09-17, 09-18)** | could manufacture either direction | Tested by recomputing on the **mirror-only** series ending 2026-09-16: trailing-7 blocks 72.00 → 78.29 → 85.71 → **76.14**/day for cases (×0.888) and 38.57 → 40.86 → 39.57 → **36.57** for deaths (×0.924). **The fall is present without the fallback rows, but it is shallower**: the two rows deepen the case drop from −11.2 % to −15.2 % and the death drop from −7.6 % to −21.1 %. Roughly a quarter of the case drop and about two thirds of the death drop therefore depend on rows the mirror has not yet reached. Note also that the **mirror-only fortnight is ×1.077 for cases** — up, not down. |
| **Day-of-week composition** | could manufacture a fall if the anchor shifted weekday | The anchor moved from a Saturday (09-12) to a **Friday** (09-18), but both the terminal block and the comparison block contain **all seven distinct weekdays**, so composition is balanced. Day-of-week means over the last 28 days relative to the 28-day mean of 77.0/day: Mon 1.026, **Tue 0.864**, Wed 1.114, Thu 1.003, Fri 1.078, Sat 1.042, **Sun 0.873** — a ±14 % pattern that cancels within any 7-day block. **Cannot drive the read.** |
| **Confirmation-capacity constraint / surveillance expansion** | could manufacture a fall in *confirmed* cases with no change in transmission | **This signature fired, and it is the week's second big warning.** Isolation-occupancy 7-day means (ending 2026-09-16): **799.1 → 799.0 → 813.4 → 903.0**, an 11 % jump to a series high (the single-day maximum, 938, is 2026-09-14). Confirmations per occupied bed: 0.0901 → 0.0980 → 0.1054 → **0.0843**. Occupancy up sharply **with yield falling below 0.09** is precisely the branch last week pre-registered as "reclassifies the move as surveillance expansion". Two readings are consistent with it: (a) the response is casting a wider net and genuinely finding a lower positive fraction — supports a real decline; (b) suspects are accumulating faster than the laboratory can confirm them, so confirmations are throughput-limited and a backlog will later clear — implies the drop partly reverses. The Liberia experience (PMC6675925; PMC5755746) documents both mechanisms, including 1–32-day sample-collection-to-laboratory transit. The repository cannot separate them because the suspect channels are frozen. **Caveat on the number itself:** the 903.0 mean uses the five days on which isolation is populated (09-10, 09-13…09-16); 09-11, 09-12, 09-17 and 09-18 carry no isolation value. |
| **Death under-recording / outcome-recording lag** | makes a death fall look like declining mortality when it is recording | **This is the dominant death-side confounder and it is now large.** Outcome-aligned counterfactual: holding deaths-per-case at its preceding 4-block mean and letting only the (lagged) case rate act, the terminal death block *should* be **42.78/day at a 7-day lag, 43.73/day at 10 days, 43.12/day at 14 days** — against an observed **34.14/day**, a deficit of **−8.6 to −9.6/day, i.e. −20 % to −22 %**. Last week the same calculation gave a deficit of only −1.86/day. Corroborating: the unresolved confirmed pool (cases − deaths − recovered) has grown 1,715 → 1,795 → 1,946 → **2,072** (+126 in the last week); outcomes/cases has fallen 0.815 → 0.854 → 0.748 → **0.764**; and **recoveries have slowed in step with deaths** (26.0 → 24.6 → **21.6**/day). Both outcome channels decelerating together while cases decelerate less is the signature of the outcome-recording pipeline running behind, not of improving survival. **The reported death drop is therefore substantially a recording artifact, and the filing treats it as one.** |
| **Genuine CFR improvement** | competing benign explanation for the death fall | Would predict recoveries *rising* as deaths fall. They are falling instead. The naive cumulative CFR is essentially static, 48.26 % → **48.28 %**. Not supported, though not excluded. |
| **Revision risk** | either | No new supersession (`outdated_INSP_reports.csv` still 3 entries), and the mirror confirmed the previous two fallback rows exactly. But two fresh fallback rows are again beyond the mirror, and the INSP grid parser has produced the "7" tile fragment on four dates in the last six days (09-13, 09-15, 09-17 and, last week, 09-12) — a parser that fails on one tile of a grid is a warning about the others. |
| **De-spike mis-specification** | either | The only de-spike event is 2026-07-22, eight weeks before the anchor and outside every window. De-spiked and raw weekly totals are **identical from 2026-08-02**. **Cannot drive the read.** |
| **National aggregation hiding geography** | hides both directions | No health-zone breakdown in the repository. PMC6807257 shows Rt varying substantially between zones; Parag et al. (2023) quantify how a national R understates resurgence hazard under that heterogeneity; the 2018–2020 DRC epidemic ran through **three** distinct spatial waves (Sci Rep 2022). **The main argument for keeping `reacceleration` at 0.22–0.24 after a downturn.** |
| **Suspect-channel blindness** | hides both directions | `under_investigation` (13,393) and `cumulative_suspected` (270) frozen at 2026-08-04, now **45 days** stale; `suspected_deaths` at 2026-07-11, **69 days**. With isolation occupancy at a series high and yield collapsing, this is the week the frozen channels would have mattered most. |

**Conclusion on artifacts.** The *case* drop is robust to removing any single day, to removing the two lowest days, and to removing both fallback rows (though it shrinks to −11 % when they go). It is not a day-of-week effect and not a de-spiking effect. But it is **contradicted by the fortnight test (×1.026), contradicted by the mirror-only fortnight (×1.077), contradicted by the 28-day fit (×1.017), confined to five right-truncated days, and accompanied by a confirmation-yield collapse that would produce the same appearance without any change in transmission.** The honest reading is *a real but modest deceleration superimposed on an oscillating shoulder, with a material probability that a third or more of the apparent drop is reporting*. The *death* drop is **substantially a recording artifact** — a 20 % deficit against the lagged case rate, with a growing unresolved pool and recoveries slowing in lockstep.

### 3.7 Forward simulation and the departures from it

An AR(1) model of the weekly log-growth state with parameter uncertainty and jump risk, classified by the §2.1 gates on the **reported** (observation-noised) curve. Base parameters, unchanged from 2026-09-15 for comparability: `g_0 ~ N(d_ref, s_d)`; reversion `μ ~ N(−0.045, 0.050)` per path (Rt ≈ 0.9 mature-response attractor, Epidemics 26:128–133); persistence `φ = 0.55`; innovation `σ = 0.09`; upward jump hazard `p_up = 0.06`/week with magnitude U(0.12, 0.40) (Wells et al. 2019); downward jump `p_dn = 0.07`/week, U(0.10, 0.30); reported-count noise CV 0.07 (0.08 for deaths). Deaths are **coupled** to cases: `g^D_k = 0.70 · g^C_{k−ℓ} + 0.30 · (own AR term)` with `ℓ` = 1, 2, 3 weeks at probability 0.35, 0.45, 0.20. 300,000 paths.

| | DRC cases | | | | DRC deaths | | | |
|---|---|---|---|---|---|---|---|---|
| horizon | CT | PL | PD | RE | CT | PL | PD | RE |
| +1 | 0.444 | 0.023 | 0.272 | 0.261 | 0.418 | 0.066 | 0.145 | 0.371 |
| +2 | 0.339 | 0.099 | 0.299 | 0.263 | 0.354 | 0.163 | 0.188 | 0.295 |
| +3 | 0.267 | 0.160 | 0.307 | 0.265 | 0.293 | 0.214 | 0.222 | 0.271 |
| +4 | 0.224 | 0.196 | 0.308 | 0.272 | 0.254 | 0.234 | 0.245 | 0.267 |

**Sensitivity sweep on `any_substantial_change`** (22 variants, 80,000 paths each):

| variant | cases +1..+4 | deaths +1..+4 |
|---|---|---|
| **base** | **0.556, 0.661, 0.733, 0.776** | **0.582, 0.646, 0.707, 0.746** |
| `d_ref` = 1-week span (the drop) | 0.582, 0.704, 0.790, 0.836 | 0.765, 0.861, 0.920, 0.947 |
| `d_ref` = 2-week span | 0.560, 0.662, 0.735, 0.779 | 0.584, 0.645, 0.705, 0.739 |
| `d_ref` = 3-week span (flattest) | 0.564, 0.675, 0.749, 0.793 | 0.554, 0.614, 0.679, 0.723 |
| `d_ref` = 4-week span | 0.557, 0.660, 0.733, 0.777 | 0.604, 0.672, 0.741, 0.777 |
| `d_ref` = 4-block / 5-block slope | 0.564…0.793 / 0.558…0.779 | 0.547…0.714 / 0.573…0.742 |
| `μ` = 0.00 / −0.02 / −0.08 | 0.563…0.788 / 0.560…0.781 / 0.559…0.781 | 0.591…0.771 / 0.587…0.760 / 0.580…0.738 |
| **`φ` = 0.00 / −0.25 (observed oscillation)** | **0.566…0.720 / 0.579…0.713** | 0.586…0.724 / 0.590…0.724 |
| `σ` = 0.13 / 0.167 (observed wk/wk sd) | 0.619…0.845 / 0.668…0.886 | 0.620…0.813 / 0.652…0.858 |
| no jumps / jumps doubled / `p_up` = 0.09 | 0.520…0.713 / 0.590…0.822 / 0.566…0.793 | 0.584…0.723 / 0.584…0.769 / 0.584…0.757 |
| obs noise 0.10 | 0.628, 0.710, 0.770, 0.810 | 0.654, 0.712, 0.759, 0.788 |
| tolerance bands +50 % / −33 % | 0.383…0.593 / 0.695…0.889 | 0.411…0.538 / 0.716…0.876 |
| `s_d` halved | 0.550…0.775 | 0.578…0.741 |
| death coupling `α` = 0.4 | 0.557…0.777 | 0.546…0.697 |
| death recording catch-up, p = 0.60 | 0.557…0.777 | 0.619…0.781 |

**`any_substantial_change` is again almost insensitive to `d_ref`** (every alternative reference lands within ±0.03 of the base at +1 and ±0.06 at +4) and sensitive mainly to the **tolerance bands** (0.38 → 0.70 at +1), a definitional dial disclosed in §2.1. What *does* move the fine split is the persistence parameter: **`φ` = −0.25 cuts cases `any` at +4 from 0.776 to 0.713** and moves ~0.04 from `peak_decline` into `plateau`, because an oscillating state is more likely to end up back where it started.

**Three structural variants** were run because the base parameters conflict with this week's diagnostics:

*(a) Persistence.* The observed lag-1 autocorrelation of weekly log-growth is **−0.274** (cases) and **−0.213** (deaths), not +0.55. Split detail at `φ` = −0.25 (cases): +1 CT 0.425 / PL 0.024 / PD 0.270 / RE 0.281; +4 CT 0.289 / PL 0.230 / PD 0.269 / RE 0.212. The effect is to raise `plateau` and `continued_trend` at the longer horizons at the expense of `peak_decline` and `reacceleration` — exactly what an oscillation should do to endpoint classifications.

*(b) The attractor.* `μ` = −0.045 was contradicted by three consecutive weeks up to 2026-09-15; this week `d_ref` = −0.051 sits essentially on top of it, so the attractor is no longer contested. A flat-shoulder attractor (`μ` = 0.00) is the relevant alternative and gives, for cases, +4 CT 0.214 / PL 0.193 / PD 0.217 / **RE 0.376** — i.e. if the true long-run state is a flat shoulder rather than a mild decline, `reacceleration` becomes the modal change.

*(c) An explicit death-recording catch-up.* A total log-level correction `C ~ U(0, 0.18)` with probability 0.60, delivered as 0.45C / 0.30C / 0.17C / 0.08C of extra *reported* death growth in weeks +1..+4. It raises deaths `any` from 0.582…0.746 to **0.619…0.781**.

The **combined evidence-weighted variant** (`φ` = −0.15, `μ` = −0.025 with s = 0.060, `σ` = 0.12, `p_up` = 0.08, catch-up on; 400,000 paths) gives cases CT 0.367 / 0.256 / 0.226 / 0.206, PL 0.023 / 0.185 / 0.212 / 0.229, PD 0.252 / 0.230 / 0.228 / 0.226, RE 0.358 / 0.329 / 0.334 / 0.338; deaths CT 0.351 / 0.261 / 0.207 / 0.182, PL 0.059 / 0.199 / 0.232 / 0.247, PD 0.121 / 0.155 / 0.174 / 0.184, RE 0.469 / 0.385 / 0.388 / 0.388.

**Judgement adjustments applied** (the filed numbers differ from every table above):

1. **`continued_trend` raised at +1 for both metrics** (cases 0.444 → **0.45**; deaths 0.418 → **0.50**). +1 is **9 days from the anchor**, well under one 15.3-day generation interval, and the metric is the sticky *reported* curve. The uplift is **smaller than last week's** (which went 0.434 → 0.46 on an upward signal) because Parag & Donnelly (2022) establish that suppression is ascertained **5–10× faster** than resurgence: a downward signal at +1 deserves less benefit of the doubt than an upward one did. The deaths uplift is larger because the death drop is the one most contaminated by recording (§3.6).
2. **Cases `plateau` at +1 raised from 0.023 to 0.10.** The simulation's +1 value is a **gate-geometry artifact**: at k = 1 the level and growth gates coincide, so nearly every departure also clears `THETA_UP`/`THETA_DN` and `plateau` is squeezed to nothing. Substantively, "the slide stops and the level holds near 72/day" is a perfectly ordinary +1 outcome for a curve with r₁ = −0.27, and it must carry real probability. The mass is taken from `peak_decline`, which at a 9-day horizon cannot establish the word "sustained" in its own definition. The identical correction was applied to deaths last week.
3. **Cases `peak_decline` shaded down** (0.272 / 0.299 / 0.307 / 0.308 → **0.23 / 0.26 / 0.27 / 0.27**). Three reasons: the fortnight tests are *positive* (×1.026 observed, ×1.077 mirror-only); the 28-day fit is still above 1; and the whole signal sits in five right-truncated days with a collapsing confirmation yield. It remains **the largest single change probability at +2 and +3** because the drop survived every robustness test that could be run on it, deaths agree in direction, and suppression is the more detectable of the two turns.
4. **Cases `reacceleration` held at 0.22–0.24**, below the base (0.26–0.27) and well below the combined variant (0.33–0.36). It is *not* collapsed, because: the same-sized downswing four weeks ago reverted within two weeks; r₁ = −0.27; the `μ` = 0 variant makes `reacceleration` modal at 0.376; the 2018–2020 DRC epidemic ran three spatial waves and every model in Roosa et al. (2020) failed to anticipate its February 2019 resurgence; and there is no BDBV vaccine to truncate a rebound.
5. **Cases `plateau` raised at +2..+4** (0.099 / 0.160 / 0.196 → **0.20 / 0.24 / 0.27**) so that it ties `peak_decline` as the largest change probability at +4. This is the direct consequence of the negative autocorrelation and of the run's central finding that `d_ref` has changed sign twice in three weeks: the best single description of this curve is a shoulder oscillating around ~77 cases/day (the 28-day mean), and "net near-zero change relative to now" is where an oscillation lands by construction.
6. **Deaths `peak_decline` cut hard** (0.145 / 0.188 / 0.222 / 0.245 → **0.16 / 0.20 / 0.23 / 0.25** and, crucially, held **below** the corresponding case value at every horizon). The death series is running **20–22 % below** what the lagged case rate implies, with a growing unresolved pool and recoveries slowing in step. A recording deficit is not a peak.
7. **Deaths `reacceleration` capped at 0.22** at every horizon, far below the combined variant's 0.39–0.47. The catch-up mechanism is real and bounded, but it is explicitly a **reporting artifact**, and the task asks for such turns to be flagged rather than filed as transmission signals. Deaths `reacceleration` is held at or below the case value at every horizon.
8. **Deaths `plateau` raised** (0.066 / 0.163 / 0.214 / 0.234 → **0.12 / 0.22 / 0.26 / 0.28**) and made the **largest** death change probability at +2, +3 and +4. This is where the catch-up mass belongs by the classification rule: a bounded level correction delivered as a transient growth boost that decays is, at a 3–4-week endpoint, a path that "rises then falls back" and therefore **nets to `plateau`**.
9. **Deaths `any_substantial_change` capped below the case value at every horizon** (0.50 ≤ 0.55; 0.64 ≤ 0.68; 0.71 ≤ 0.74; 0.75 ≤ 0.78), as the task's lag rule requires and as the 1–3 week case→death lag independently justifies. Every death *component* also sits at or below its case counterpart except `plateau`, which is deliberately higher because the recording catch-up is a death-specific plateau generator.
10. Rounding to 2 dp then forced to satisfy both coherence identities exactly.

### 3.8 Balance of forces, DRC

**Arguing the decline continues or steepens (`peak_decline`, 0.23–0.27 cases):**
- Terminal week **84.43 → 71.57**/day (×0.848), robust to dropping *any* single day (69.00–73.83, all below the prior week) and to dropping the **two lowest** days (76.80/day, still ×0.910).
- Deaths fell harder and coherently: 43.29 → **34.14**/day (×0.789), z = −1.75, p = 0.080 — the closest any terminal move in this series has come to significance.
- Cori case Rt fell to **0.969**, P(R>1) = 0.147, CDC class **Likely declining**; death Rt 0.943, **Declining**.
- Short-window fits all below 1, with the **10-day case fit significantly so** (×0.764 [0.614, 0.952]) and **two death windows significant** (14 d ×0.821 [0.709, 0.950]; 35 d ×0.946 [0.907, 0.986]).
- Last week's upward change-point **failed its own confirmation test** on the date it was due (2026-09-19), collapsing from ×1.112 to ×1.019/week.
- **Parag & Donnelly (2022): suppression is ascertained 5–10× faster than resurgence** — a downturn signal of a given age is worth more than an upturn signal of the same age.
- The response is mature: 7,614 cumulative cases, isolation occupancy at a series high, recoveries still running ~22/day, and the mature-response attractor (Rt ≈ 0.9, Epidemics 26:128–133) is now *consistent* with the data rather than contradicted by them.

**Arguing the decline stalls or reverses (`plateau` 0.10–0.27, `reacceleration` 0.22–0.24):**
- **Both fortnight tests are positive**: cases 1,064 → 1,092 (×1.026, p = 0.75), deaths 528 → 542 (×1.027, p = 0.79); on the fallback-free mirror-only series the case fortnight is **×1.077**.
- The last **complete** Sunday-aligned week fell only 2.4 % for cases and **rose** 2.9 % for deaths; the whole signal is five days old.
- **The identical move already happened and reverted**: 90.57 → 69.57/day (−23 %) over 08-14 → 08-28, then back to 84.43 within two weeks. The current 71.57 is barely below that prior trough.
- **Lag-1 autocorrelation of weekly log-growth is −0.27 (cases) and −0.21 (deaths)** — after a down week, a partial bounce is the modal outcome.
- The **28-day case fit is ×1.017**, above 1; the three-week span is ×1.009/week.
- **Isolation occupancy jumped 11 % to a series-high 903 while yield fell to 0.0843** — a confirmation-throughput or surveillance-widening signature that can produce this drop with no change in transmission, and whose backlog would later clear.
- **Right-truncation** (Johnson et al. 2026; Höhle & an der Heiden 2014) biases precisely the last five days downward.
- Roosa et al. (2020): the DRC EVD national curve is **multimodal with two explicit "oscillating" phases**, and no model anticipated its February 2019 resurgence; the 2018–2020 epidemic ran **three spatial waves** over 24 months.
- Health-zone heterogeneity is invisible; Parag et al. (2023) show the national R then **understates** resurgence hazard. No licensed BDBV vaccine means no ring-vaccination brake.

**Arguing nothing much changes (`continued_trend`, 0.45 → 0.22 cases):**
- The `continued_trend` band spans weekly **×0.868 to ×1.040**, which contains the two-week (×0.932/wk), three-week (×1.009/wk) and four-week (×0.950/wk) spans. Continuing to do roughly what it is doing is the single easiest outcome to hit.
- Only 9–30 days of lead time, and the metric is the **reported** curve, which is sticky.
- Castro et al. (2020): turning points cannot be precisely forecast in either direction; the honest posterior stays wide, and `continued_trend` is never driven below 0.20.

**Why `plateau` differs between metrics.** Cases: 0.10 → 0.27, rising with horizon because a wobble has more time to revert and net to zero. Deaths: 0.12 → 0.28, *higher* than the case value at every horizon, because the death series carries a specific, bounded, upward correction (the 20 % recording deficit) that by the classification rule nets to `plateau` once its transient growth boost decays.

---

## 4. Uganda — evidence and arithmetic

### 4.1 State at anchor (2026-07-28) — unchanged for an eighth consecutive run

- **20** cumulative confirmed cases (**15 imported / 5 local**), **2** deaths, **18** recoveries, **0** current admissions.
- **0** active contacts under follow-up; **821 of 831** listed contacts completed 21-day follow-up.
- 3,525 persons tested, 5,465 travellers screened, 2,105 inbound / 1,714 outbound travellers recorded, 594 alerts verified of 604 total.
- Last new confirmed case **2026-06-21**. **37 days of observed zero incidence to the anchor; 93 days from the last case to `forecast_date`;** 98, 105, 112 and 119 days at the four horizons.
- Dashboard staleness: **"Updated 56 days ago"** — the series has not advanced in eight weeks. This is a **blind gap**, not evidence of zero.

### 4.2 Importation / flare hazard arithmetic

Two independent routes to the same order of magnitude:

1. **Jeffreys posterior on observed zeros.** 0 new confirmed cases over 93 days = **13.29 exposure weeks** → rate **0.5/13.29 = 0.0376/week** (down from 0.0407 last week).
2. **Attenuation of the observed importation flow.** Uganda accumulated 15 imported cases over the 5.29 weeks from 2026-05-15 to 2026-06-21 (≈ **2.84/week**), then **zero** over the following 13.29 weeks with 5,465 travellers screened — a ≈ **75-fold** attenuation, implying ≈ 0.04/week now.

Applied with a **visibility factor of 0.75** (a genuine new EVD case in Uganda is a major event and would very likely surface, but this series is 56 days stale, so appearance *in the repository* by the horizon is not certain), and with one week of pre-horizon lead-in so that "sustained transmission visible at the horizon" requires the introduction to have already occurred:

| horizon | date | days from anchor | days since last case | P(introduction by horizon) | model `reacceleration` | model `plateau` | model `peak_decline` | model ANY |
|---|---|---|---|---|---|---|---|---|
| +1 | 2026-09-27 | 61 | 98 | 0.0625 | 0.029 | 0.014 | 0.010 | 0.053 |
| +2 | 2026-10-04 | 68 | 105 | 0.0971 | 0.045 | 0.022 | 0.013 | 0.080 |
| +3 | 2026-10-11 | 75 | 112 | 0.1305 | 0.061 | 0.029 | 0.016 | 0.106 |
| +4 | 2026-10-18 | 82 | 119 | 0.1626 | 0.076 | 0.037 | 0.019 | 0.131 |

The split of an introduction into `reacceleration` (0.62) versus `plateau` (0.30) is anchored on Uganda's realised **5-local : 15-imported** ratio and on 821/831 contacts having completed follow-up with 0 active contacts: a fresh introduction into a system with functioning contact tracing more often produces a short off-zero bump than renewed sustained transmission. `peak_decline` is near-vacuous for a chain already at zero — it is held at a small floor (0.010 → 0.019) for the case where a revision reveals a bump that then resolves.

**Why the filed hazard is *lower* than last week.** Last week Uganda's filed `any_substantial_change` rose (0.07 → 0.16) despite seven more days of quiescence, because DRC's epidemic had "stopped being flat and started growing again", raising cross-border pressure. **That premise has now reversed.** DRC is at ~72 confirmed cases/day and falling ×0.85 on the week, so importation pressure is flat-to-falling rather than rising; and the endogenous hazard fell again (93 days versus 86, λ 0.0407 → 0.0376). The two movements now point the same way, so the filing goes to **0.06, 0.08, 0.11, 0.13** — essentially the raw hazard model, rounded up at +1 so that all three components stay strictly positive. The AJE framework remains the binding constraint: at 98–119 days since the last case, Uganda is **past 42 days and past the 63-day preliminary threshold but short of the 132 days** required for >95 % end-of-outbreak confidence. Documented flare-ups occurred **51, 68, 78 and 80 days after formal declarations**, i.e. roughly 93–122 days post-last-case — a window the four horizons now sit inside but are beginning to pass through at +4 (119 days). Survivor-mediated re-emergence (Frontiers in Virology 2023) keeps the floor strictly above zero.

### 4.3 Balance of forces, Uganda

**Filed:** cases `continued_trend` **0.94, 0.92, 0.89, 0.87**; `reacceleration` 0.03, 0.05, 0.07, 0.09; `plateau` 0.02, 0.02, 0.03, 0.03; `peak_decline` 0.01, 0.01, 0.01, 0.01. Deaths `continued_trend` **0.97, 0.97, 0.96, 0.94**; `any` 0.03, 0.03, 0.04, 0.06.

- **Up:** the dashboard's 56-day silence could be hiding an event; 119 days at +4 is still short of 132; the four documented flare-up intervals fall inside this window; DRC still has ~2,072 unresolved confirmed cases and 905 suspects in isolation just across the border; no BDBV vaccine for ring control.
- **Down:** 93 days of zero; 0 active contacts and 0 admissions; 821/831 contacts closed out; 18 of 20 cases resolved to recovery; the empirical importation rate has attenuated ~75-fold; DRC's incidence is now *falling*; and — decisively for a forecast about the *reported* series — a frozen dashboard mechanically favours "no change".
- The filing is rounded slightly **above** the raw hazard model at +1 (0.06 versus 0.053) so that `peak_decline` retains a non-zero floor rather than rounding to 0.00, per the calibration instruction.

**Uganda deaths.** A new death requires a new case first, then onset-to-outcome ≈ 7.5 days plus notification. `any_substantial_change` for deaths is the case value times P(a death is recorded by the horizon) = 0.25, 0.35, 0.42, 0.46 → 0.013, 0.028, 0.045, 0.060, filed as **0.03, 0.03, 0.04, 0.06** (the +1 and +2 values floored at 0.03 so all three components stay strictly positive). This is ≤ the case value at every horizon by a wide margin.

---

## 5. Could the *turn* itself be the artifact?

Taken seriously, item by item:

| challenge | verdict |
|---|---|
| Is the drop carried by the two INSP-fallback rows (09-17, 09-18)? | **Partly.** On the mirror-only series ending 2026-09-16, which contains neither row, cases still fall 85.71 → **76.14**/day (×0.888) and deaths 39.57 → **36.57** (×0.924). But the full-series figures are ×0.848 and ×0.789, so the fallback rows account for roughly a quarter of the case drop and about two thirds of the death drop. The fallback values themselves are plausible and monotone, and the mirror confirmed last week's equivalent rows exactly. |
| Is it one or two bad days? | **No.** Leave-one-day-out leaves 69.00–73.83/day, **every value below the prior week's 84.43**; dropping the two lowest days still leaves 76.80/day (×0.910). |
| Is it right-truncation? | **This is the strongest single challenge and it cannot be fully dismissed.** The whole signal is in the last five days, which is exactly where Johnson et al. (2026) say reporting delay "create[s] a misleading impression of declining trends". Two partial defences: the within-week droop test is negative (last three days 70.0/day vs first four 72.75/day, ratio 0.962) and the two lowest days are mid-week, not at the edge; and the mirror-only series already shows the fall. Neither excludes a uniform upward revision of the recent period. |
| Is it a day-of-week composition artifact from the anchor moving Saturday → Friday? | **No.** Both the terminal block and its comparison block contain all seven distinct weekdays, so the ±14 % pattern (Tue 0.864 … Wed 1.114) cancels exactly. |
| Is it statistically significant? | **No, and that is stated plainly.** Cases 591 → 501: z = −1.46, p = 0.144. Deaths 303 → 239: z = −1.75, p = 0.080. There is **no credible change-point in either direction** (the best Bonferroni-corrected p over all six searches is 0.49). The one falling week is P = 0.50 under a coin-flip null. |
| Do the fortnight tests agree? | **No — they disagree, in both metrics.** Cases 1,064 → 1,092 (×1.026); deaths 528 → 542 (×1.027); mirror-only cases ×1.077. At fortnight resolution this epidemic is **flat**. That is the single most important reason `continued_trend + plateau` (0.55 at +1, 0.49 at +4 for cases) is kept high. |
| Is the confirmation-yield collapse the real explanation? | **Possibly, in part.** Isolation occupancy rose 11 % to a series high (7-day mean 903, single-day max 938 on 09-14) while confirmations per occupied bed fell 0.1054 → 0.0843. Either the net has widened and the positive fraction has genuinely fallen (a real decline), or confirmations are throughput-limited and suspects are accumulating unconfirmed (an artifact that will partly reverse). The frozen suspect channels — 45 and 69 days stale — are exactly the data that would arbitrate, and they are unavailable. |
| Is the *death* drop real? | **Largely not.** Flagged explicitly: 34.14/day observed against **42.8–43.7/day implied** by the lagged case rate at the historical deaths/case ratio — a **20–22 % deficit**, up from 4 % last week. The unresolved pool grew to 2,072 (+126/week), outcomes/cases is 0.764, and recoveries fell in lockstep (24.6 → 21.6/day). Two outcome channels slowing together while cases slow less is recording, not mortality. **This is a reporting-artifact turn and the filing treats it as one** (deaths `peak_decline` held below the case value; the catch-up mass filed as `plateau`, which becomes the largest death change probability at +2/+3/+4). |
| Could this be the *third* reversal in three weeks, i.e. is the "turn" just the shoulder oscillating? | **Quite possibly, and the filing says so.** `d_ref` has gone ×0.995 → ×1.021 → ×0.950 in three weeks. The lag-1 autocorrelation of weekly growth is −0.27. The 28-day mean is 77.0/day and the current block is 71.6/day — 7 % below a month's average. The largest single change probability at +4 is a tie between `plateau` and `peak_decline` at 0.27 precisely because "this is an oscillation" and "this is the peak" are, on the available evidence, about equally likely. |

**Conclusion.** The case turn rests on a gap-free 44-day daily series, agreement across the 7-, 10-, 14- and 21-day fits, an Rt fall into "Likely declining", a coherent death-side fall, and robustness to removing any one day or the two lowest days. It is **not statistically significant**, it is **contradicted at fortnight resolution**, it is **five days old**, and it coincides with a confirmation-yield collapse. The honest summary is a **reference that has moved back to a mild decline, with `peak_decline` and `plateau` as co-leading change probabilities and `reacceleration` still worth 0.22–0.24** — not a declaration that this outbreak has peaked. The death turn is a different thing entirely and is flagged as principally a recording deficit.

---

## 6. Material revisions versus the 2026-09-15 prior

| | prior run (anchor 2026-09-12) | this run (anchor 2026-09-18) |
|---|---|---|
| data quality | anchor and preceding row were INSP fallbacks; one garbled `recovered` tile; mirror two days short | mirror advanced to **2026-09-16 and confirmed the prior fallback rows exactly**; anchor and 09-17 are fresh fallbacks; the "7" tile fragment recurred on 09-13, 09-15, 09-17 |
| DRC cases reference | ×1.021/week (mild growth) | **×0.950/week (mild decline)** |
| DRC deaths reference | ×0.982/week | **×0.937/week** |
| case Rt | **1.030**, P(R>1) = 0.837, "Likely growing" | **0.969**, P(R>1) = **0.147**, **"Likely declining"** |
| 21-day case fit | ×1.088 [1.018, 1.162] — interval entirely above 1 | **×0.947 [0.876, 1.024]** — straddles 1; the **10-day** fit is now the significant one, ×0.764 [0.614, 0.952] |
| change-point | 2026-08-22, ×1.112/wk post, raw p = 0.0062, stable across minseg 8/11/14 | **evaporated** — forced at 2026-08-22 the post-segment is **×1.019**; best split is 2026-09-02 pointing down, Bonferroni 0.59–1.00 |
| terminal week | cases ×1.059, deaths ×1.136 | **cases ×0.848, deaths ×0.789** |
| fortnight | cases ×1.057, deaths ×0.962 | **cases ×1.026, deaths ×1.027** — both positive, both contradicting the week |
| isolation / yield | 827.6 and 0.1012 (neither artifact signature) | **903.0 and 0.0843** — the pre-registered surveillance-expansion branch **fired** |
| death counterfactual deficit | −1.86/day (−4 %) | **−8.6 to −9.6/day (−20 to −22 %)** |
| growth autocorrelation | not computed | **r₁ = −0.274 (cases), −0.213 (deaths)** — oscillatory, not persistent |
| DRC cases `continued_trend` | 0.46, 0.33, 0.25, 0.20 | **0.45, 0.32, 0.26, 0.22** |
| DRC cases `plateau` | 0.11, 0.17, 0.21, 0.26 | **0.10, 0.20, 0.24, 0.27** |
| DRC cases `peak_decline` | 0.17, 0.21, 0.24, 0.25 | **0.23, 0.26, 0.27, 0.27** (up ~25 %; largest change probability at +2/+3) |
| DRC cases `reacceleration` | 0.26, 0.29, 0.30, 0.29 (largest) | **0.22, 0.22, 0.23, 0.24** (down ~20 %) |
| DRC deaths `plateau` | 0.11, 0.16, 0.19, 0.22 | **0.12, 0.22, 0.26, 0.28** — now the largest death change probability |
| DRC deaths `peak_decline` | 0.18, 0.21, 0.23, 0.25 | **0.16, 0.20, 0.23, 0.25** (held below the case value) |
| DRC deaths `reacceleration` | 0.21, 0.26, 0.28, 0.28 | **0.22 at every horizon** |
| DRC `any_substantial_change` (cases / deaths) | 0.54–0.80 / 0.50–0.75 | **0.55–0.78 / 0.50–0.75** |
| Uganda | ANY 0.07 → 0.16 (raised: DRC pressure rising) | **ANY 0.06 → 0.13** (lowered: 93 days of zero **and** DRC pressure now falling) |

The substantive revisions: (i) the case reference crosses back from mild growth into **mild decline**, re-inverting the meaning of `plateau` and `peak_decline` for the second time in three weeks; (ii) `peak_decline` replaces `reacceleration` as the largest single change probability, but by a much narrower margin than last week's inversion, and `plateau` catches it at +4; (iii) last week's change-point is **withdrawn** as a false detection that failed its own 28-day confirmation test; (iv) the death side is again **de-weighted as a transmission signal** — last week because an apparent rise was a backfill, this week because an apparent fall is a 20 % recording deficit; (v) Uganda's hazard is revised **down** for the first time in four runs.

---

## 7. Leading indicators to watch (pre-registered)

1. **The Sunday block ending 2026-09-27.** ≤ **66/day (≤ 462/week)** makes two consecutive falling weeks with an accelerating slope and would push `peak_decline` above 0.35; ≥ **80/day (≥ 560/week)** restores the shoulder and would make `plateau` or `reacceleration` modal. The band between is the oscillation continuing.
2. **Whether the mirror catches up to 09-17/09-18 and confirms 7,541 / 7,614 and 3,639 / 3,676.** The mirror-only benchmark is **76.14/day** (cases) and **36.57/day** (deaths) for the week ending 09-16. An upward revision of either fallback row would shrink the drop toward the mirror-only figure and would be the clearest evidence that the turn was right-truncation.
3. **Case Rt.** A second consecutive reading below 1 with P(R>1) < 0.10 (CDC class *Declining*) is the slow confirmatory signal; a return above 1.00 would make this the second false turn in three weeks and should collapse confidence in weekly Rt readings on this series altogether.
4. **The 10-day and 21-day Poisson-GLM intervals** (×0.764 [0.614, 0.952] and ×0.947 [0.876, 1.024]). If the 21-day interval falls entirely below 1 next week, the decline promotes from "suggestive" to "established"; if the 10-day interval re-crosses 1, the drop was a five-day artifact.
5. **Isolation occupancy and yield per bed** (903.0 and 0.0843 at 2026-09-16, with only five of seven days populated). Occupancy falling back toward ~820 *with* yield recovering above ~0.095 means the drop was real and the net simply widened briefly; occupancy staying above ~900 with yield below ~0.085 means confirmations are throughput-limited and a backlog is building that will later clear — the single most important discriminator this week.
6. **The death deficit.** Implied-minus-observed is currently **−8.6 to −9.6/day**. If deaths rebound toward ~42/day while cases stay near 72/day (incremental deaths/case back above 0.55) the death drop was recording and the reported death curve will register a `plateau` or `reacceleration`; if deaths keep falling *with* the unresolved pool finally shrinking below ~2,000, the mortality decline is genuine.
7. **Recoveries** (21.6/day, down from 26.0 two weeks ago) and the **unresolved pool** (2,072, +126/week). Recoveries recovering while deaths stay low is the genuine-survival reading; both staying low with the pool growing is the recording reading.
8. **Reactivation of the suspect channels** (`under_investigation`, frozen at 13,393 since 2026-08-04, now 45 days stale). With occupancy at a series high and yield collapsing, this is the single most valuable missing indicator.
9. **Uganda:** any non-zero row after 2026-06-21, or any advance of `dashboard_as_of_date` past 2026-07-28. Either would immediately move Uganda's probabilities; a formal end-of-outbreak declaration would remove Uganda from scope entirely. At +4 Uganda reaches **119 days** since its last case, near the upper edge of the 93–122-day band in which the four documented post-declaration flare-ups occurred.

---

## 8. Key uncertainties

1. **The reference has changed sign twice in three weeks.** ×0.995 → ×1.021 → ×0.950. Any filing built on `d_ref` inherits that instability, which is why `any_substantial_change` (well determined, ±0.03 across seven alternative references) is reported alongside the fine split (not well determined).
2. **The whole turn is five days old and right-truncated.** Johnson et al. (2026) describe exactly this failure mode. The within-week droop test and the mirror-only recomputation are partial defences, not proofs.
3. **Two of the last two rows are fallback scrapes**, and the INSP grid parser demonstrably mis-read the `recovered` tile on four dates in six days. Case and death tiles have never yet been contradicted by the mirror, but the base rate of parser failure in this window is no longer negligible.
4. **Cases and deaths agree in direction but the death agreement is not independent evidence.** The 20 % deficit against the lagged case rate means the reported death curve is not currently measuring mortality faithfully, so its corroboration of the case drop is weak.
5. **Confirmation capacity is unmeasurable and the one diagnostic available has turned adverse.** Occupancy at a series high with yield below 0.09 is consistent with both a genuine decline and a throughput bottleneck; the frozen suspect channels would settle it.
6. **The persistence parameter is now contested in the opposite direction from the attractor.** The observed lag-1 autocorrelation is −0.27, not +0.55, but it is estimated from six observations (se ≈ 0.41). Moving `φ` from +0.55 to −0.25 shifts `any_substantial_change` at +4 from 0.776 to 0.713 and moves ~0.04 from `peak_decline` into `plateau` — the largest single lever on the split after the tolerance bands.
7. **The `plateau`/`continued_trend` boundary is a threshold convention.** The `continued_trend` band spans weekly ×0.868 to ×1.040 and therefore contains both "flat" and "mild decline". §2.1 and §2.2 state the convention numerically so a reader can re-cut it; `any_substantial_change` and `continued_trend + plateau` are the well-determined quantities.
8. **Health-zone heterogeneity is invisible.** The 2018–2020 DRC epidemic ran three spatial waves; a national aggregate can decline while a fresh zone ignites. No repository data can resolve this, and it is the main reason `reacceleration` is not driven below 0.22.
9. **Uganda's series is 56 days stale.** All Uganda probabilities are statements about a series that may simply not update. A single dashboard refresh could move them sharply in either direction.
10. **No BDBV vaccine.** There is no intervention lever capable of truncating a rebound quickly, which is why `p_up` is kept elevated and `peak_decline` is capped around 0.27.

---

## 9. Self-check (run by `.../scratchpad/write_tp_2026-09-22.py`, OVERALL: PASS)

- header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability`, and **identical to the header of `forecasts/turning_points/2026-09-15_full.csv`** — **PASS**
- 80 data rows = 2 countries × 2 metrics × 5 events × 4 horizons; **40 rows per country** (DRC 40, Uganda 40) — **PASS**
- `(country, metric, event, horizon)` row order **identical to the 2026-09-15 file**, checked row by row — **PASS**
- `continued_trend + any_substantial_change = 1` at all 16 (country, metric, horizon) cells (±0.01) — **PASS**
- `any_substantial_change = plateau + peak_decline + reacceleration` at all 16 cells (±0.01) — **PASS**
- all 80 probabilities in [0, 1]; **none equal to 0.00 or 1.00** (minimum 0.01, maximum 0.97) — **PASS**
- death `any_substantial_change` ≤ case `any_substantial_change` at every horizon: DRC 0.50 ≤ 0.55, 0.64 ≤ 0.68, 0.71 ≤ 0.74, 0.75 ≤ 0.78; Uganda 0.03 ≤ 0.06, 0.03 ≤ 0.08, 0.04 ≤ 0.11, 0.06 ≤ 0.13 — **PASS**
- horizon dates are the four consecutive Sundays on/after `forecast_date` (2026-09-27, 10-04, 10-11, 10-18), and +1 is the *first* such Sunday; `days_from_anchor` = 9/16/23/30 for DRC (anchor 2026-09-18, both metrics) and 61/68/75/82 for Uganda (anchor 2026-07-28) — **PASS**
- no monotonicity imposed across horizons; each value is an endpoint comparison against the anchor trajectory. **This run happens to produce 0 non-monotone series of 20** — an outcome of the evidence (a fresh downturn whose reversion probability grows smoothly with horizon), not a constraint — **PASS**
- every outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`, `data/processed/DRC_numerical_data_daily_metadata.json`, `data/processed/uganda/numerical_data_uganda_cases.csv`, `data/processed/uganda/numerical_data_uganda_numerical_values.csv`, `data/processed/uganda/numerical_data_uganda_metadata.json` or `data/processed/outdated_INSP_reports.csv`; **no current-outbreak figure comes from the web**, including from the web searches run this session, whose numbers are deliberately unused; every method and parameter imported from the literature is cited with a URL in §1 — **PASS**
- this is a **regime classification** — P(the shape of the curve changes) — not a forecast of counts, spillover or under-ascertainment; the case turn is flagged in §3.5–§3.6 and §5 as **not statistically significant, contradicted at fortnight resolution, five days old and coincident with a confirmation-yield collapse**, and the death turn is flagged as **principally a reporting artifact** (a 20–22 % outcome-recording deficit), with the filed death probabilities adjusted accordingly — **PASS**
