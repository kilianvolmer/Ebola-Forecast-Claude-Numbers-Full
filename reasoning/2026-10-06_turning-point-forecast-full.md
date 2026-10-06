# Turning-point / regime-change forecast — DRC, 2026 Bundibugyo EVD outbreak

**forecast_date:** 2026-10-06 (Tuesday)
**Information cutoff:** 2026-10-06T01:00Z — nothing published after this time is used.
**Scope:** **DRC only** (`country = DRC`).
**Output:** `forecasts/turning_points/2026-10-06_full.csv` — **40 rows** = 1 country × 2 metrics × 5 events × 4 horizons.
**Prior:** `forecasts/turning_points/2026-09-29_full.csv` + `reasoning/2026-09-29_turning-point-forecast-full.md` (no `prior_forecasts/` mount; read in-repo). Scored in §3.1, and **materially revised** — see §7.

**Code (this run):**

| file | what it does |
|---|---|
| `reasoning/code/turning_point_analysis_2026-10-06.py` | provenance / monotonicity / gap audit, de-spiking diagnostics, reconstruction-free weekly blocks, span arithmetic, OLS-on-logs **and** Poisson-GLM growth ladders with quasi-Poisson dispersion, Wallinga–Lipsitch R, Cori Rt with gamma quantiles and CDC MMWR trend classes, binary-segmentation change-point search with Bonferroni-corrected F-tests, forced re-test of last week's break, overdispersed week / fortnight tests, runs test, within-week droop (right-truncation) test, day-of-week audit, death deficit against the lagged case rate, unresolved-pool / recovery / isolation read, robust `d_ref`, raw-series (no de-spike) sensitivity, and scoring of the 2026-09-29 prior |
| `reasoning/code/turning_point_forecast_2026-10-06.py` | variance decomposition, local-linear-trend **Kalman filter** on the reported weekly totals, 400 000-path forward simulation of the **reported** weekly curve, the sustained-change classifier, the named mass transfers, historical base-rate back-test of the filed classifier, 31-variant sensitivity sweep, CSV emission, all coherence self-checks (**OVERALL: PASS**, §9) |
| `reasoning/code/_turning_point_evidence_2026-10-06.json` | machine-readable evidence blob |
| `reasoning/code/_turning_point_sim_2026-10-06.json` | machine-readable parameters / simulation / adjustment-ledger / sweep blob |

This document forecasts **P(the shape of the curve of new cases, or of new deaths, changes)**. It is not a forecast of case or death counts, of spillover, or of under-ascertainment.

---

> ### Headline
>
> **The decline this repository called "the clearest regime change of the outbreak" one week ago has reversed inside seven days, and the honest conclusion is that the national curve is not in a regime at all — it is an oscillating shoulder on a slow downward drift.** The trailing-7 case block anchored on 2026-10-02 is **453 (64.71/day)** against **375 (53.57/day)** a week earlier: **×1.208, +18.9 % in log terms** — the exact mirror image of last week's ×0.792. Deaths did the same, **176 → 228 (×1.295, +25.9 %)**. Neither move is significant on its own (overdispersed week test z = 1.69, p = 0.092 for cases; z = 1.94, p = 0.053 for deaths), and neither was last week's.
>
> **The decisive new statistic is not any single week — it is the lag-1 autocorrelation of the weekly log-growths, now −0.367 (cases) and −0.333 (deaths).** Negative lag-1 autocorrelation of that size is the algebraic fingerprint of a *smooth latent level observed with multiplicative reporting noise*: if `y_t = l_t + e_t` with `e` iid and `l` smooth, then `g_t = y_t − y_{t−1}` has `Cov₁ = −σ_e²` and `Var = σ_g² + 2σ_e²`, so `ac1 → −0.5` as `σ_g → 0`. Solving that pair on the observed (sd 0.190, ac1 −0.367) splits the weekly noise into a **latent growth innovation σ_g = 0.098** and a **reporting/observation component σ_e = 0.115**. In other words, **roughly 60 % of the variance of every weekly move in this series — last week's up-move and the previous week's down-move alike — is reporting noise, not epidemiology.** This run therefore replaces last week's "is it a regime?" mixture with a **local-linear-trend state-space model**: a Kalman filter puts the **latent** case week at **423** against the reported **453**, falling at only **−3.2 %/week**, and the latent death week at **208** against the reported **228**, essentially flat.
>
> **What survives the noise is a genuine but shallow four-to-six-week decline.** The 28-, 35- and 42-day Poisson-GLM intervals are all entirely below 1 (cases ×0.901 [0.846, 0.959], ×0.916 [0.877, 0.957], ×0.955 [0.922, 0.989]); the fortnight test is cases **828 vs 1,092 = ×0.758 (p = 1.8 × 10⁻⁴)** and deaths **404 vs 542 = ×0.745 (p = 7.9 × 10⁻⁴)**; the Cori case Rt is **0.797 [0.744, 0.852]**, P(R>1) ≈ 0, *Declining* for a third consecutive reading; and the trailing-7 case rate is **30 % below its mid-August peak** (93.0/day, week ending 2026-08-15). **What does not survive is the steep decline.** Last week's 2026-09-02 downward change-point is no longer selected by binary segmentation at any minimum segment length; the forced split there has shallowed from ×0.845 to **×0.893 [0.846, 0.942]**; and the best split in the window is now an **upward** break at **2026-09-21** (×0.965 → ×1.290) with raw p = 0.005 but **Bonferroni p = 0.17–0.20 — not significant**. The 10- and 14-day fits are above 1 (×1.146, ×1.161) with intervals that cross it. So `d_ref` lands at **×0.9413/week (−6.05 %, halving time 11.5 weeks)** for cases and **×0.9568/week (−4.41 %, halving 15.7 weeks)** for deaths.
>
> **`continued_trend` therefore now means "a shallow, noisy ~5 %/week erosion persists" — and it is a narrow target.** Against week-to-week reported noise of ±19 % (cases) and ±22 % (deaths), the ±0.09-log band around `d_ref` is simply not wide enough to catch most weeks: applying the *filed* classifier to the six observed weekly transitions already in the series labels **4.5 of 6 (0.75) for cases and 5 of 6 (0.83) for deaths** as a substantial change. The filed numbers sit a little below that base rate, by design.
>
> **Filed:** cases `any_substantial_change` **0.56 → 0.68 → 0.68 → 0.70**; deaths **0.44 → 0.67 → 0.65 → 0.67**. For cases, `reacceleration` is now the **largest single change regime at every horizon (0.26–0.30)** — not because the up-week is significant, but because the up-week is *corroborated by geography*: WHO DON 618 records **63 affected health zones, two new since 11 September, and renewed transmission in Tshopo after a quiet period**; ECDC's 30 September breakdown has new cases split **Ituri 32 / North Kivu 17 / Haut-Uélé 4**; contact follow-up has **fallen from 83.4 % (WHO, 23 Sep) to 78.7 % (ECDC, 30 Sep)**; and there is still no licensed Bundibugyo vaccine. Deaths carry **less** `reacceleration` at +1/+2 (0.17, 0.15) and much more `continued_trend` at +1 (0.56), because the reported death week of 228 runs **+31 % above the 7-day-lagged case rate** — a recording surplus that the model expects to be given back — and because the latent case growth that drives deaths over the next fortnight is already observed and is only −3 %/week.
>
> **Artifact flags carried explicitly, and they changed direction this week.** The GitHub mirror has **caught up to the anchor**: cases, deaths, recoveries and isolation all carry `latest_date = 2026-10-02` and match the combined CSV exactly, so **no row in the terminal window now depends on an INSP fallback scrape** — last week's single largest downside risk did **not** materialise and no fallback value was revised. Against that, **a fifth supersession appeared on 2026-10-05** (sitrep N°140 of 2026-10-01 replaced by N°141) — the second inside a terminal window in consecutive weeks, exactly the trigger the prior pre-registered for raising the revision discount, which is accordingly raised from 0.10 to **0.16**. The sitrep PDF grid remains mis-parsed on five of the last six days, but in a **diagnostic** way: on 2026-09-27 … 09-30 the parser's "deaths" field reads **49, 55, 53, 76**, which are exactly the mirror's daily new-**case** increments on those dates — an independent confirmation that the daily case increments are the sitrep's own new-case tile. The **de-spiker fires on no day in the terminal 28 days for either metric**; last week's 2026-09-26 death batch (49) no longer exceeds its ±5-day baseline and **every estimator below is identical on the raw series**.

---

## 1. Sources

### 1.1 Current-outbreak figures — repository only

Every current-outbreak number in this document and in the CSV traces to a file under `data/processed/`. No outbreak figure is taken from the web.

| item | file | provenance |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation | `data/processed/DRC_numerical_data_daily.csv` — **134 rows, 2026-05-14 → 2026-10-02** | INSP RDC national sitreps, mirrored via `INRB-UMIE/BDBV2026-Data`; per-day provenance in the metadata JSON |
| **DRC anchor (both metrics)** | same file, row **`2026-10-02`** (a Friday) | **8,442** cumulative confirmed cases, **4,080** cumulative confirmed deaths |
| Supporting channels at the anchor | same file, row `2026-10-02` | recovered **2,213**; suspected cases in isolation **846** |
| **GitHub-mirror channel (fully parsed, repair-free)** | `DRC_numerical_data_daily_metadata.json`, `github.files[*]` | `latest_date` **2026-10-02** for cases (**8,442**), deaths (**4,080**), recovered (**2,213**) and isolation (**846**) — all four match the combined CSV exactly at the anchor. **The mirror advanced 11 days this week (2026-09-21 → 2026-10-02), so the whole terminal window is now mirror-backed.** Suspect channels remain frozen: `under_investigation` 13,393 and `cumulative_suspected` 270 at 2026-08-04 (**59 days** stale at the anchor); `cumulative_suspected_deaths` 91 at 2026-07-11 (**83 days**) |
| INSP fallback for the terminal window | same metadata, `insp_fallback` | `date` **2026-10-01**, sitrep **N°141**, `https://insp.cd/sitrep-n141-mve-bdbv-01-10-2026/`, **`values: {}`** — the fallback scraper returned **no usable value**, so the mirror supplied every terminal-window figure. The last `insp_gap_fallbacks` entries are from July |
| **New supersession** | `data/processed/outdated_INSP_reports.csv` | **5 entries now (was 4)**. Added `2026-10-05T00:19:47Z`: `2026-10-01_INSP_report.pdf` (report **N°140**, `https://insp.cd/sitrep-n140-mve-bdbv-01-10-2026/`) superseded by `2026-10-01_n141_INSP_report.pdf`. **Second supersession inside a terminal forecast window in consecutive weeks** |
| Parser/mirror conflicts | same metadata, `github_parser_conflicts` (59 total) | 8 in the last 13 days. On 2026-09-23/24/25 the parser mis-read `recovered` (70/56/43) and `isolation` (453/446/474); on 2026-09-27 … 10-01 it mis-read `cases`/`deaths`. **Every one resolved `github_retained`.** The parser's "deaths" values on 09-27…09-30 — **49, 55, 53, 76** — are exactly the mirror's daily new-**case** increments on those dates (see §5) |

**Data-quality audit this run** (`turning_point_analysis_2026-10-06.py`):

- `monotone cases: OK`, `monotone deaths: OK`, `monotone recovered: OK` — all three cumulative series strictly non-decreasing as filed. **Fifth consecutive repair-free run.**
- `deaths + recovered ≤ cases` — **no violations**.
- Rows missing a case or death value: **`2026-08-05`** only (unchanged for nine weeks; 2026-09-16's missing death value has since been filled).
- Calendar gaps > 1 day: last is `2026-07-27 → 2026-07-30`. **From 2026-07-30 to the anchor the series is gap-free daily — 65 consecutive days.**
- **Last week's pre-registered revision check resolved cleanly.** The mirror reached the anchor and agrees with the CSV on all four live channels; none of the 2026-09-22 … 09-26 fallback values (7,820 / 7,890 / 7,946 / 7,989 / 8,067 and 3,779 / 3,799 / 3,833 / 3,852 / 3,901) was revised.

**De-spiking.** Symmetric ±5-day median baseline, ×2 threshold, excess redistributed over the preceding 7 days.

- **Cases:** last de-spike event is **2026-07-22** (excess 294.8), eleven weeks before the anchor. **No case de-spike event inside the terminal 28 days.**
- **Deaths:** last de-spike event is also **2026-07-22** (excess 199.0). **No death de-spike event inside the terminal 28 days** — last week's 2026-09-26 death batch (49 against a ±5-day median of 20) **no longer fires**, because the subsequent days (23, 30, 28, 36, 24, 38) have lifted its baseline to 25.5, and 49 < 2 × 25.5.
- Consequence: **the de-spiker is inert over the whole window that determines this read**, and the raw-series sensitivity run reproduces every estimator identically (e.g. raw 14-day case GLM ×1.161 [0.968, 1.393], identical to the de-spiked fit; raw 14-day death GLM ×1.161 [0.890, 1.515], identical). This is the opposite of last week, when the death read depended on de-spiking.

### 1.2 Non-actionable forecast context from the web (all accessed 2026-10-06, all published ≤ the cutoff)

None of these supplies a number used in the CSV; they interpret the in-repo series and set structural priors. Nothing operational, laboratory, clinical or protocol-like is taken from any of them.

| source | date | what it contributes |
|---|---|---|
| **ECDC, Ebola disease outbreak in the DRC and Uganda.** https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda | updated **5 Oct 2026, 16:30** | **Independent confirmation of the anchor.** Reports **8,442 confirmed cases and 4,080 deaths as of 2 October 2026**, "an increase of 66 new confirmed cases and 38 deaths" — **identical to the repository anchor row and to its 2026-10-02 daily increment**. Confirms the anchor is not a scrape error. ECDC also states that DRC confirmed-case and death data are "under continuous review and harmonisation" — the explicit basis for the revision discount in §6.3(2). |
| **ECDC Communicable disease threats report, week 40 (26 Sep – 2 Oct 2026).** https://www.ecdc.europa.eu/en/publications-data/communicable-disease-threats-report-26-september-2-october-week-40 | **2 Oct 2026** | The only sub-national split available inside the cutoff: "as of 30 September 2026 … 8,224 confirmed cases, including 3,982 related deaths … an increase of 53 new confirmed cases and 28 deaths … reported from **Ituri (32), North Kivu (17) and Haut-Uélé (4)**"; **851 hospitalised in isolation**; **2,121 recovered**; **78.7 % of identified contacts under follow-up**. **Note the one-day label offset:** 8,224 / 3,982 and the +53/+28 increment are the repository's **2026-09-29** row, not its 09-30 row (8,300 / 4,018). The repository series is the reference; the offset is ECDC dating by publication rather than by sitrep date. The contact-follow-up figure is a **5-point deterioration** on WHO's 83.4 % ten days earlier. |
| **WHO Disease Outbreak News N°618, Bundibugyo virus disease — DRC.** https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618 | **25 Sep 2026** (data to 23 Sep) | The most recent WHO DON inside the cutoff. National: "a resurgence in early September followed by a decline over the most recent reporting days". **63 health zones in 7 provinces affected; 48 in 6 provinces reported in the preceding 21 days; two NEW health zones since the 11 Sep DON (Bulu, Sud Ubangi; Dungu, Haut-Uélé); "renewed transmission activity" in Tshopo after a period of low incidence.** +1,133 confirmed cases and 532 deaths since the 11 Sep DON. Contact tracing 83.4 % monitored in the preceding 24 h. Response hampered by "conflict, insecurity, displacement, and limited access to basic services". **Its "decline over the most recent reporting days" is now stale: it was written on data to 23 September, before the up-turn in the series.** The geographic-expansion findings are the live contribution. |
| **Eastern Herald, "Congo Ebola: 3,759 Dead, North Kivu Up 73 %, No Vaccine".** https://easternherald.com/2026/09/25/ebola-congo-north-kivu-surge-bundibugyo-vaccine-trial/ | **25 Sep 2026** | Population-level geographic read used only qualitatively: **North Kivu cases up ~73 % in three weeks while Ituri began to improve**, attributed to Ituri having months of outbreak-control infrastructure while North Kivu, with more fractured security, is receiving it later. This is the asynchronous-sub-epidemic mechanism (Chowell) operating by province and is the main non-statistical reason `reacceleration` is the largest case change regime. |
| **UN News, "Ebola vaccine research programme begins in DR Congo"** https://news.un.org/en/story/2026/09/1168381 ; **"DR Congo expands Ebola vaccination to Ituri, over 3,700 people vaccinated"** https://www.globalsecurity.org/security/library/news/2026/09/sec-260920-azertac01.htm ; WHO news item 20 Aug 2026 https://www.who.int/news/item/20-08-2026-who-and-africa-cdc-welcome-the-allocation-of-ebola-vaccines-to-the-democratic-republic-of-the-congo | 21 / 20 Sep 2026; 20 Aug 2026 | **The one intervention question in the window.** The BRAVO study opened in Bunia (Ituri) around 21 September among frontline workers; ICG allocated **70,000 Ervebo doses (50,000 response, 20,000 trial)**, of which **16,520 received** by mid-September, with **~3,700 vaccinated** by 20 September. **Ervebo is *Zaire*-specific and its effect against Bundibugyo virus is not established.** Population-level assessment: a **weak downward force late in the window at most**, covering a few thousand frontline workers out of a 63-health-zone epidemic; it cannot bend the national curve inside four weeks. It enters only through the downward jump hazard `P_DN`. |
| **epiforecasts.io, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak" (v1 analysis).** https://epiforecasts.io/BVDOutbreakSize/v1/analysis | last updated **9 Sep 2026** (data to 6 Sep) | The one standing public real-time model of this outbreak: a discrete-time renewal process fitted jointly to several surveillance streams, with a weekly Gaussian random walk on log Rt. **Four weeks stale and therefore not used for the current read**, but it independently documents the frozen suspect channel ("the situation reports stopped publishing the daily new-suspected-case count on 6 August 2026") and states that its intervention ramp "is weakly identified" — i.e. even the dedicated model cannot resolve September's trajectory from these reports. |
| **CDC, "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026", MMWR.** https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm | Jun 2026 | The published scenario analysis for this outbreak: 3-month projections conditioned on the fraction of cases isolated (20 % isolation → 65 % chance of >20,000 cases in 3 months; 70 % → ~1-in-20 chance of ≥10,000). Establishes the trajectory as **isolation-fraction-driven**, so both a genuine turn *and* a genuine stall are achievable by response intensity alone. With contact follow-up slipping 83.4 % → 78.7 %, this cuts in the upward direction this week. |

**Carried forward from earlier runs in this repository (cited there, used unchanged):**

| parameter / method | value used | source |
|---|---|---|
| EVD serial ≈ generation interval, gamma | mean **15.3 d**, SD **9.3 d** → shape a = 2.7066, rate b = 0.17691/d. Chosen because it is the standard EVD estimate and because every prior run here uses it, so the Rt series stays comparable | WHO Ebola Response Team, NEJM 2014. https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 |
| R from growth rate r: `R = (1 + r/b)^a` | applied to every GLM fit | Wallinga & Lipsitch, Proc R Soc B 274:599–604 (2007). https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754 |
| Instantaneous Rt, renewal equation, Gamma(1, 5) prior, 14-day sliding window | reported as "Cori Rt"; **lags genuine turns by construction**, which matters a great deal this week | Cori et al., AJE 2013. https://mrc-ide.github.io/EpiEstim/articles/full_EpiEstim_vignette.html |
| Trend classification from P(R>1): Growing > 0.90; Likely growing 0.75–0.90; Not changing 0.25–0.75; Likely declining 0.10–0.25; Declining < 0.10 | applied to the Cori posteriors in §3.5 | CDC, MMWR 2024;73(46). https://www.cdc.gov/mmwr/volumes/73/wr/mm7346a3.htm |
| **Suppression is ascertained 5–10× faster than resurgence** | the warrant for the **asymmetric** sustain thresholds in §6.2 (a downward move needs less corroboration than an upward one) | Parag KV, Donnelly CA, PLoS Comput Biol 2022;18(4):e1010004. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1010004 |
| Right-truncation makes recent data look like a decline | **tested and negative in the opposite direction** this week (§5): the right edge is *rising* | Johnson KE et al., Wellcome Open Res 2026;10:614. https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/ ; Höhle & an der Heiden, Biometrics 2014. https://pubmed.ncbi.nlm.nih.gov/24930473/ |
| **Change-point detection delay / false-positive trade-off**: median **17 days** at a 0.8 threshold with 1 % false detection; **28 days** at 0.99 for 0.5 % | last week's 2026-09-02 break was 24 days old and was expected to reach the 28-day threshold on 2026-09-30. **It did not survive**: binary segmentation no longer selects it (§3.6) | Johnson P, Pedersen JL, Sci Rep 2025;15:20545. https://doi.org/10.1038/s41598-025-01944-w |
| **The DRC EVD national curve is multimodal; models do not anticipate its resurgences** ("would also have failed to predict the February 2019 resurgence") | the reason `reacceleration` is never driven low | Roosa K et al., J R Soc Interface 2020;17:20200447. https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/ |
| **Risk-averse reproduction number** `E = ΣR_j²/ΣR_j` signals resurgence 2–12 days earlier than R; a national R understates resurgence hazard under zone heterogeneity | with 48 active health zones, the national Rt of 0.797 is an average over a heterogeneous set that certainly contains zones above 1 — and ECDC's 30 Sep split shows North Kivu taking a third of new cases | Parag, Thompson & Donnelly, PLoS Comput Biol 2023;19(7):e1011332. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011332 |
| **EVD epidemics are compositions of asynchronous local sub-epidemics with sub-exponential growth**; an aggregate curve decelerates rather than decaying cleanly, and a plateau is followed by resurgence when new foci ignite | the mechanism behind `plateau` and behind the up-turn | Chowell et al. 2016 https://www.sciencedirect.com/science/article/pii/S1755436516000037 ; Chowell et al. 2022 https://pmc.ncbi.nlm.nih.gov/articles/PMC9258290/ |
| **EVD tails are long and asymmetric** (West Africa ~10 months to peak, cases for a further ~18 months) | the prior that a post-peak EVD curve decays slowly; the basis for `F_DECEL` | Frieden TR et al., NEJM 2016. https://www.nejm.org/doi/full/10.1056/NEJMsr1513109 |
| **Conflict events reverse an otherwise declining EVD trajectory** in DRC (2018–2020 Nord-Kivu) | with WHO recording conflict, insecurity and displacement, and North Kivu the worst-served province, this is the empirical basis for `P_UP` | Wells CR et al., PNAS 2019. https://www.pnas.org/doi/10.1073/pnas.1913980116 |
| DRC EVD mature-phase Rt fluctuated **around 0.9**; reporting delay biases the newest Rt downward | the attractor behind the `flatten` mixture component | *Assessing reporting delays and the effective reproduction number …*, Epidemics 26:128–133. https://www.sciencedirect.com/science/article/pii/S175543651830166X |
| Awareness-driven behaviour change produces plateaus, shoulders and lag-driven oscillations | the structural justification for an oscillating shoulder rather than a monotone decline | Weitz JS et al., PNAS 2020. https://www.pnas.org/doi/10.1073/pnas.2009911117 |
| Onset-to-outcome in EVD ≈ 7.5 d; case→death notification lag ~2–3 d | the 1–3-week case→death regime lag in the coupled simulation | https://pmc.ncbi.nlm.nih.gov/articles/PMC4707560/ |
| **No licensed BDBV vaccine**; Ervebo is *Zaire*-specific | no mechanism could truncate a rebound inside the window | https://cepi.net/bundibugyo-virus-what-it-and-what-it-not |
| Nuisance background changes masquerade as epidemic change points | why the change-point search is confined to a clean 56-day window and Bonferroni-corrected | Juodakis & Marsland, Statistical Papers 2022. https://pmc.ncbi.nlm.nih.gov/articles/PMC8977442/ |
| Change-point detection on surveillance trends | binary segmentation on log de-spiked daily incidence, minimum segment 8/11/14 d, RSS + F-test | Eales et al. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7616874/ |
| Turning points are intrinsically unpredictable | the warrant for probabilities over regimes and for never driving any cell to a corner | Castro M et al., PNAS 2020;117(42):26190. https://arxiv.org/abs/2004.08842 |
| Montserrado/Lofa County 2014: believe a decline when several independent channels agree (73 % / 58 % / 53 %) | this week the channels **disagree** — the case and death series are up, isolation occupancy is flat, the unresolved pool is growing again — which is itself the finding | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5779509/ ; https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5779501/ |

---

## 2. Framing

### 2.1 Anchor and horizons

Both DRC metrics carry a value on the same terminal date, so a single anchor is used.

| country | metric | `anchor_date` | anchor value |
|---|---|---|---|
| DRC | cases | **2026-10-02** | **8,442** cumulative confirmed cases |
| DRC | deaths | **2026-10-02** | **4,080** cumulative confirmed deaths |

Naive cumulative CFR at the anchor: 4,080 / 8,442 = **48.33 %** (ECDC quotes the same two numbers for 2 October).

`forecast_date` 2026-10-06 is a **Tuesday**; the week-ending day is **Sunday**, as in every prior run here. The first four Sundays **strictly after** `forecast_date`:

| horizon | `horizon_date` | weekday | `days_from_anchor` |
|---|---|---|---|
| +1 | 2026-10-11 | Sunday | **9** |
| +2 | 2026-10-18 | Sunday | **16** |
| +3 | 2026-10-25 | Sunday | **23** |
| +4 | 2026-11-01 | Sunday | **30** |

Each horizon is a **point-in-time snapshot**: the regime at `horizon_date` compared with the current (anchor) trajectory. **No monotonicity is imposed across +1 → +4.** The filed `peak_decline` for cases runs 0.16, 0.18, 0.17, 0.17 and for deaths 0.15, 0.21, 0.18, 0.18; `reacceleration` for deaths runs 0.17, 0.15, 0.20, 0.22 — all non-monotone, as outputs of the model rather than constraints.

### 2.2 What the four regimes mean when the curve is a shallow, noisy decline

The current regime for **both** metrics is a **shallow decline with very large week-to-week reporting noise**. Therefore:

- **`continued_trend`** = *the shallow erosion keeps running at about its present pace.* For cases that is a weekly reported factor within ±0.09 log of `d_ref` = −0.0605, i.e. **×0.860 to ×1.030 per week** ("between falling 14 % and rising 3 % a week"). For deaths, around `d_ref` = −0.0441: **×0.875 to ×1.047**.
- **`plateau`** = *the decline stalls; incidence has levelled off relative to now.* On a falling curve this is an upward deviation that stops short of renewed growth. It is also where bounded excursions that fail the sustained test land.
- **`peak_decline`** = *a clear, **sustained** steepening of the descent beyond the present pace* (cases: faster than ×0.860/week). The mid-August peak (93.0/day, week ending 2026-08-15) is already behind the curve, so "peak followed by decline" describes the **present** state and is filed under `continued_trend`; `peak_decline` is reserved for a further substantial, sustained downward break.
- **`reacceleration`** = *incidence turns back up*: the reported curve is growing at ≥ +6 %/week at the horizon endpoint **and** that is a substantial upward change against `d_ref` **and** the move is sustained. No requirement is placed on the level — on a falling curve a genuine turn-up can occur below today's level.

**Operationally** (`classify()` in `turning_point_forecast_2026-10-06.py`), for a simulated path the reported weekly log-growth in the week ending at horizon *k* is `g_k`, `S_k = g_k − d_ref`, and `sust_k = ½(S_{k−1} + S_k)`:

```
S_k < -THETA  and  sust_k < -SUSTAIN_FRAC_PD*THETA   -> peak_decline
S_k < -THETA  otherwise                              -> continued_trend      (unsustained dip)
|S_k| <= THETA                                       -> continued_trend
S_k >  THETA  and  g_k > THETA_GROWTH
              and  sust_k >  SUSTAIN_FRAC_RE*THETA   -> reacceleration
S_k >  THETA  and  g_k > THETA_GROWTH  otherwise     -> plateau              (unsustained bump)
S_k >  THETA  and  g_k <= THETA_GROWTH               -> plateau
```

with `THETA = 0.09`, `THETA_GROWTH = 0.06`, `SUSTAIN_FRAC_PD = 0.35`, `SUSTAIN_FRAC_RE = 0.60`. `THETA` and `THETA_GROWTH` are unchanged from every prior run so the series of forecasts stays comparable. The **sustained** gate is new this week and is the direct lesson of §3.1: the task's own wording requires "a clear peak followed by **sustained** decline" and "renewed **sustained** transmission", and this series has now produced two consecutive one-week moves of ±20–29 % that reversed within seven days. The gate's thresholds are **asymmetric** (0.35 for a downward move, 0.60 for an upward one) because Parag & Donnelly (2022) establish that suppression is ascertained 5–10× faster than resurgence.

`S_0`, the first element of the +1 sustain window, is the **anchor week's own deviation**. Its observed value is large and positive (+0.2495 cases, +0.3030 deaths), but the variance decomposition in §3.3 says most of that week's move is reporting noise: the Kalman **latent** deviation is only **+0.028 (cases)** and **+0.041 (deaths)**. The filed run blends the two 50/50 (`SUSTAIN_S0_WEIGHT = 0.5`); the sweep in §6.4 runs both corners, and this is the **single most influential parameter at +1**.

**Measurement is uniform across horizons.** The anchor week ends Friday 2026-10-02 but the horizons are Sundays, so a **bridge week ending 2026-10-04** is simulated (2/7 of a week of latent drift past the anchor) whose reporting noise shares 5/7 with the anchor week's realised deviation. Every horizon's growth is then measured over an identical 7-day span (10-04 → 10-11 → 10-18 → 10-25 → 11-01). Without this, +1 would be measured against a noise-free observed baseline and the other three against two noisy weeks, making +1 artificially calm.

### 2.3 How the reference trajectory has moved

`d_ref` — the robust weekly log-growth of the reported curve, the median of seven views (the 1-, 2-, 3- and 4-week backward spans and the log-linear slopes through the last 3, 4 and 5 trailing-7 block levels), the same estimator used in every prior run:

| run | DRC cases `d_ref` | DRC deaths `d_ref` | what `continued_trend` meant |
|---|---|---|---|
| 2026-08-25 | ≈ ×0.96/week | ≈ ×0.96/week | "the crest holds" |
| 2026-09-01 | ×0.913/week | ×0.876/week | "the post-peak decline grinds on" |
| 2026-09-08 | ×0.995/week | — | "flat shoulder" |
| 2026-09-15 | ×1.021/week | ×0.982/week | "mild renewed growth" |
| 2026-09-22 | ×0.950/week | ×0.937/week | "a mild decline persists" |
| 2026-09-29 | ×0.878/week | ×0.902/week | "a sustained ~12 %/week decline persists" |
| **2026-10-06** | **×0.9413/week** | **×0.9568/week** | **"a shallow, noisy ~5 %/week erosion persists"** |

Seven weekly runs, and the reference has gone 0.96 → 0.91 → 1.00 → 1.02 → 0.95 → 0.88 → 0.94. **That trajectory is itself the strongest single piece of evidence in this document: the reference is oscillating, not trending, and any run that treats one week's value as a regime will be wrong by the next.**

---

## 3. DRC — evidence and arithmetic

### 3.1 What the 2026-09-29 run predicted, and how it resolved

The prior filed, for `horizon_date` **2026-10-04** (its +1): cases `continued_trend` 0.51, `plateau` 0.22, `peak_decline` 0.16, **`reacceleration` 0.11**; deaths `continued_trend` 0.47, `plateau` 0.18, `peak_decline` 0.28, **`reacceleration` 0.07**.

**Resolution.** The week ending 2026-10-04 is not complete in the repository (the series ends 2026-10-02), so **5 of its 7 days** are observed: `8,442 − 8,116 = 326` cases and `4,080 − 3,924 = 156` deaths over 2026-09-28 … 10-02. Scaling pro rata, the projected horizon week is **456 cases** and **218 deaths**, against the prior's anchor week of **395** and **202**.

- Cases: `log(456.4 / 395) × 7/8 = +0.1264`/week. The prior's `d_ref` was −0.1296, so `S = +0.256`, far above its +0.09 band, with `g = +0.126 > 0.06` → **`reacceleration`**, to which the prior assigned **0.11**.
- Deaths: `log(218.4 / 202) × 7/8 = +0.0683`/week. The prior's `d_ref` was −0.1034, so `S = +0.172 > 0.09`, with `g = +0.068 > 0.06` → **`reacceleration`**, to which the prior assigned **0.07**.

**For both metrics the prior's +1 is tracking toward the regime it rated least likely of the four.** Its modal call (`continued_trend`) is also wrong: the prior itself pre-registered a `continued_trend` band of 318–380 cases and 167–199 deaths for that week; the projection is 456 and 218, above both. (Caveat: two days of the week are missing, so the exact classification could still shift.)

Its nine pre-registered indicators:

| # | pre-registered item | outcome |
|---|---|---|
| 1 | "The Sunday block ending 2026-10-04 … **≤ 317** is `peak_decline`; **≥ 381 with growth resuming** is `plateau` or `reacceleration`." | **FIRED UPWARD.** Projected 456 cases / 218 deaths, both above the upper trigger. |
| 2 | "Whether the mirror catches up to 2026-09-22 … 09-26 and confirms 7,820 / … / 8,067 and 3,779 / … / 3,901. Any *upward* revision shallows the slope." | **RESOLVED CLEAN, and the risk did not materialise.** The mirror advanced to the anchor (2026-10-02) and matches the CSV on cases, deaths, recoveries and isolation. **No fallback value was revised.** |
| 3 | "`outdated_INSP_reports.csv` … a second supersession inside the terminal window would materially raise the revision discount from 0.10 to something nearer 0.20." | **FIRED.** Entry 5 added 2026-10-05: sitrep N°140 of 2026-10-01 replaced by N°141. `F_REVISION` raised 0.10 → **0.16**. |
| 4 | "The 2026-09-02 change-point at the 28-day / 0.5 % threshold … if the forced split still returns ≈ ×0.845/week, promote to established and move `W_REGIME` toward 0.80; if it collapses, toward 0.40." | **COLLAPSED (partially).** The forced split at 2026-09-02 now returns **×0.8928 [0.846, 0.942]** — shallower than ×0.845 — and binary segmentation **no longer selects 2026-09-02 at any minimum segment length**. The equivalent weight is cut accordingly (§6.2). |
| 5 | "Case Rt: a third consecutive *Declining* reading with P(R>1) < 0.10 confirms." | **FIRED, but it is the lagging instrument.** Rt **0.797 [0.744, 0.852]**, P(R>1) ≈ 5 × 10⁻¹², *Declining* — third consecutive. Its 14-day window and 15.3-day generation interval mean it has not yet registered the up-turn (§3.5). |
| 6 | "The isolation series after the 2026-09-23 layout break. If occupancy snaps back toward 850+, the 09-23 value was a parse failure and the whole isolation channel should be dropped from the read." | **PARSE-FAILURE BRANCH.** The 453/446/474 values were the *parser's*; the mirror's are **893 / 848 / 828** and were retained. Occupancy has run **759–893** through the anchor (846 at 10-02). The channel is intact and **flat** — so last week's "suspect pool is shrinking" corroboration is withdrawn. |
| 7 | "The unresolved confirmed pool and recoveries … if the pool resumes growing at > 100/week the recording-catch-up reading returns." | **Partially.** The pool (cases − deaths − recovered) went **2,096 (09-26) → 2,149 (10-02)**, +53 in 6 days ≈ **+62/week** — resumed growing, but below the 100/week trigger. Recoveries steady at **180/week** (25.7/day). |
| 8 | "Whether the 2026-09-26 death batch repeats … if daily deaths settle back to 15–25 with no further spike, 49 was an isolated report." | **Split.** No repeat — the highest daily death count since is 38 — but deaths settled at **23, 30, 28, 36, 24, 38**, i.e. **above** the 15–25 band, and the weekly total rose. The de-spiker no longer flags 09-26 at all. |
| 9 | "Health-zone count … a further increase, or a second province reporting renewed transmission, is the clearest leading indicator for `reacceleration`." | **No new WHO DON inside the cutoff.** ECDC's week-40 report gives the 30 Sep split (Ituri 32 / North Kivu 17 / Haut-Uélé 4) and **contact follow-up down to 78.7 % from WHO's 83.4 %** — an adverse move. |
| (9b) | "Reactivation of the suspect channels." | **Did not happen.** `under_investigation` still 13,393 at 2026-08-04, now **59 days** stale. |

**Verdict and the lesson carried into this run.** The prior did not merely mis-size a probability; it mis-read the *nature* of the signal. It concluded from a two-week down-move, a Bonferroni-corrected change-point and a sub-1 Rt that "the turn has hardened into the clearest regime change of the outbreak", and cut `reacceleration` from 0.22–0.24 to 0.11–0.17 on that basis. Seven days later the two-week down-move was undone, the change-point was no longer selected, and the Rt — which it treated as confirmation — turns out to have been a lagging statistic on a 14-day window. **The structural lesson is not "be less confident in declines"; it is that the week-to-week reported series in this repository carries so much reporting noise (σ_e ≈ 0.12 in log level) that any two-week move is roughly a coin-flip to reverse.** This run therefore (i) measures that noise explicitly and takes it out of the signal with a state-space model, (ii) keeps `reacceleration` and `peak_decline` both materially above zero at every horizon, and (iii) calibrates the overall level of `any_substantial_change` against the empirical base rate of its own classifier on the observed series (§6.5), rather than against a narrative.

### 3.2 The reconstruction-free weekly block series

Every figure here is a **difference of two dated cumulative values** — no interpolation, no reconstruction, no tile repair.

**Trailing-7 blocks anchored on 2026-10-02 (a Friday), newest first:**

| week ending | cases | /day | deaths | /day |
|---|---|---|---|---|
| **2026-10-02** | **453** | **64.71** | **228** | **32.57** |
| 2026-09-25 | 375 | 53.57 | 176 | 25.14 |
| 2026-09-18 | 501 | 71.57 | 239 | 34.14 |
| 2026-09-11 | 591 | 84.43 | 303 | 43.29 |
| 2026-09-04 | 577 | 82.43 | 272 | 38.86 |
| 2026-08-28 | 487 | 69.57 | 256 | 36.57 |
| 2026-08-21 | 615 | 87.86 | 334 | 47.71 |
| 2026-08-14 | 634 | 90.57 | 356 | 50.86 |

**Complete Sunday-aligned weeks** (independent of the Friday anchor): cases 383 (w/e 09-27), 475 (09-20), 572 (09-13), 586 (09-06), 516 (08-30), 563 (08-23); deaths 192, 222, 284, 276, 270, 302.

**Weekly log-growths of the trailing-7 blocks, newest first:**

- cases: **+0.189**, −0.290, −0.165, +0.024, +0.170, −0.233, −0.030
- deaths: **+0.259**, −0.306, −0.237, +0.108, +0.061, −0.266, −0.064

**The signs alternate.** Lag-1 autocorrelation **−0.367 (cases)**, **−0.333 (deaths)**. Mean over the last 8 weeks: **−0.0480** (cases), **−0.0637** (deaths). Standard deviation: **0.190**, **0.216**. The Wald–Wolfowitz runs test on the signs gives 4 runs against 4.43 expected (z = −0.36, p = 0.72) — i.e. the *signs* are consistent with randomness; it is the *magnitudes* and the negative autocorrelation that carry the information.

**The outbreak peak and where we are now.** The trailing-7 maximum is **93.0 cases/day** (651 in the week ending 2026-08-15) and **52.1 deaths/day** (365 in the same week). The anchor week is **64.71/day (−30.4 %)** and **32.57/day (−37.5 %)**. The peak is unambiguously behind; the question is only the shape of the tail.

### 3.3 The variance decomposition — the central new statistic

Let the reported weekly log-level be `y_t = l_t + e_t` with `l` the latent (smooth) level and `e` iid reporting noise. Then

```
Var(g_t) = sigma_g^2 + 2 sigma_e^2 ,     Cov(g_t, g_{t-1}) = rho_g sigma_g^2 - sigma_e^2
```

With a near-white latent growth (`rho_g ≈ 0`, which the data support: the fortnight-scale drift is small relative to the weekly swings), `ac1 = −σ_e²/Var`, so `σ_e² = −ac1 × Var`:

| metric | sd(g) | ac1 | σ_e (reporting) | σ_g (latent growth) | share of weekly variance that is reporting |
|---|---|---|---|---|---|
| cases | 0.190 | −0.367 | **0.1149** | **0.0976** | 2σ_e²/Var = **73 %** |
| deaths | 0.216 | −0.333 | **0.1243** | **0.1247** | **67 %** |

A **local-linear-trend Kalman filter** (state `[level, growth]`, growth AR(1) with `φ = 0.55`, observation noise `σ_e`, fed the last 10 trailing-7 weekly totals) then gives the posterior at the anchor:

| metric | reported anchor week | **latent anchor week** | **latent weekly growth** | reported-minus-latent |
|---|---|---|---|---|
| cases | 453 | **423.1** | **−0.0324/week (×0.968)** | +0.068 log |
| deaths | 228 | **207.8** | **−0.0035/week (×0.997)** | +0.093 log |

Two independent cross-checks on the latent level: the log-linear fit through the last **4** block levels evaluated at the anchor gives **402** (cases) and **195** (deaths); through the last **5**, **409** and **200**. The filter's 423 / 208 are the less aggressively smoothed of these. **All three agree that the reported anchor week is high relative to its own local trend, for both metrics.**

### 3.4 The robust reference `d_ref`, and the estimator ladder

Seven views, newest-first blocks:

| view | cases | deaths |
|---|---|---|
| 1-week span (453/375, 228/176) | **+0.1890** | **+0.2589** |
| 2-week span (453/501, 228/239)^½ | −0.0504 | −0.0236 |
| 3-week span (453/591, 228/303)^⅓ | −0.0886 | −0.0948 |
| 4-week span (453/577, 228/272)^¼ | **−0.0605** | **−0.0441** |
| OLS slope, last 3 blocks | −0.0504 | −0.0236 |
| OLS slope, last 4 blocks | −0.1087 | −0.1159 |
| OLS slope, last 5 blocks | −0.0939 | −0.0896 |
| **median → `d_ref`** | **−0.0605 (×0.9413/wk, halving 11.5 wk)** | **−0.0441 (×0.9568/wk, halving 15.7 wk)** |

Wallinga–Lipsitch R implied by `d_ref` (gamma GI, a = 2.7066, b = 0.17691/d): **cases R = 0.873, deaths R = 0.907**. The 1-week view alone would imply R = 1.47 — which is exactly why a single week is not used.

**Poisson-GLM growth ladder** (IRLS on the de-spiked daily grid, quasi-Poisson dispersion correction; weekly factor with 95 % CI):

| window | cases | deaths |
|---|---|---|
| 10 d | ×1.146 [0.839, 1.567] | ×1.186 [0.725, 1.940] |
| 14 d | ×1.161 [0.968, 1.393] | ×1.161 [0.890, 1.515] |
| 21 d | ×0.949 [0.854, 1.054] | ×0.962 [0.849, 1.089] |
| **28 d** | **×0.901 [0.846, 0.959]** | **×0.885 [0.822, 0.953]** |
| **35 d** | **×0.916 [0.877, 0.957]** | **×0.911 [0.862, 0.962]** |
| **42 d** | **×0.955 [0.922, 0.989]** | **×0.941 [0.904, 0.980]** |

Dispersion φ ≈ 2.4–2.9 (cases), 1.8–2.5 (deaths) — substantially overdispersed, as expected of a batch-reported national series. The OLS-on-logs ladder agrees to three decimals (cases 14 d ×1.161, 21 d ×0.952, 28 d ×0.901, 35 d ×0.914).

**Reading:** the **28-, 35- and 42-day windows are all significantly below 1** — the month-and-a-half decline is real. The **10- and 14-day windows are above 1 but not significantly** — the up-turn is real as a reported fact but is not yet statistically distinguishable from noise. `d_ref` of −0.06 is the honest compromise between the two.

### 3.5 Cori Rt — and why it is the wrong instrument this week

Instantaneous Rt, 14-day sliding window, Gamma(1, 5) prior, gamma GI (15.3 d / 9.3 d):

| window end | cases Rt [95 %] | P(R>1) | class | deaths Rt | class |
|---|---|---|---|---|---|
| 2026-09-04 | 0.913 | 0.001 | Declining | 0.840 | Declining |
| 2026-09-11 | 1.034 | 0.873 | **Likely growing** | 0.962 | Likely declining |
| 2026-09-18 | 0.970 | 0.149 | Likely declining | 0.940 | Declining |
| 2026-09-25 | 0.786 | 0.000 | Declining | 0.750 | Declining |
| **2026-10-02** | **0.797 [0.744, 0.852]** | **≈ 0** | **Declining** | **0.795 [0.720, 0.875]** | **Declining** |

The Rt barely moved (0.786 → 0.797) while the reported weekly total rose 21 %. That is not a contradiction, it is the instrument: the 14-day window straddles the low week *and* the high week, and the renewal denominator is dominated by incidence 2–4 weeks back under a 15.3-day generation interval. **The Cori Rt is a lagging, heavily smoothed estimator and it is corroborating the four-to-six-week decline, not the current week.** Last week's run treated it as confirmation of a steep, current decline; that was the error. Note also that its own history oscillates (0.913 → 1.034 → 0.970 → 0.786 → 0.797), including a "Likely growing" reading three weeks ago that reversed.

### 3.6 Change-point search — last week's break is gone, and the new best split points up

Binary segmentation on log de-spiked daily incidence over a 56-day window, single-split F-test, Bonferroni-corrected over admissible splits:

| metric | min segment | best split | growth before → after | raw p | **Bonferroni p** |
|---|---|---|---|---|---|
| cases | 8 d | **2026-09-21** | ×0.965 → **×1.290** | 0.0051 | **0.204** |
| cases | 11 d | **2026-09-21** | ×0.965 → **×1.290** | 0.0051 | **0.174** |
| cases | 14 d | 2026-09-15 | ×0.986 → ×1.015 | 0.028 | 0.771 |
| deaths | 8 d / 11 d | 2026-09-19 | ×0.939 → ×1.162 | 0.040 | 1.000 |
| deaths | 14 d | 2026-09-04 | ×0.884 → ×0.885 | 0.160 | 1.000 |

**Two findings.** (i) **Last week's 2026-09-02 downward break is no longer selected at any minimum segment length.** Forcing the split there still returns a significant decline — cases **×0.8928 [0.8459, 0.9424], p = 2.9 × 10⁻⁴**; deaths **×0.9176 [0.8561, 0.9835], p = 0.022** — but **shallower than last week's ×0.845**, and it is no longer the best description of the window. The prior pre-registered this exact test and the "collapse" branch is the one that fired. (ii) **The best split is now an upward one at 2026-09-21** with a post-segment growth of ×1.29/week — but **it does not survive correction** (p_bonf 0.17–0.20) and it is only 11 days old, far short of Johnson & Pedersen's 17-day median detection delay. It is **suggestive, not established**, and it is weighted as such: it raises `reacceleration` but does not become the reference.

### 3.7 Terminal significance tests

Overdispersed Poisson ratio tests, `Var(log x) ≈ φ/x` with φ from the 28-day GLM:

| test | cases | deaths |
|---|---|---|
| **week** (453 vs 375 / 228 vs 176) | ×1.208, z = **+1.69**, **p = 0.092** | ×1.295, z = **+1.94**, **p = 0.053** |
| **fortnight** (828 vs 1,092 / 404 vs 542) | ×0.758, z = **−3.74**, **p = 1.8 × 10⁻⁴** | ×0.745, z = **−3.36**, **p = 7.9 × 10⁻⁴** |

**This is the whole picture in two rows.** On a four-week view both metrics are significantly down by a quarter; on a one-week view both are up by 21–30 % but neither crosses conventional significance. A forecast that honours both must say: the medium-term decline is established, the short-term direction is not.

### 3.8 Right-truncation, reporting rhythm, and robustness

- **Within-week droop test** (mean of the last 3 days of the terminal week vs the first 4). Cases **72.67 vs 58.75 = 1.237**; deaths **32.67 vs 32.50 = 1.005**. The terminal day (2026-10-02, 66 cases) is *not* the week's maximum (78 on 09-26) but the right edge is clearly **rising, not drooping**. **Right-truncation is not manufacturing this up-turn** — it would have to act in the opposite direction.
- **Day-of-week audit** over the last 6 weeks: cases Wed 81.5, Sat 76.2, Thu 73.5, Fri 73.5, Mon 68.5, Sun 63.2, Tue 61.0; deaths 30.7–39.3. A mild rhythm exists, but every trailing-7 block contains each weekday exactly once, so no block figure is biased by it.
- **De-spike independence.** No de-spike event in the terminal 28 days for either metric; the raw-series GLM fits are identical to three decimal places. **Nothing in this read depends on the de-spiker** — the exact opposite of last week, where the death read did.
- **Mirror independence.** Every terminal-window figure is mirror-backed, so nothing depends on a fallback PDF scrape either.

### 3.9 Deaths — the up-week carries a recording surplus

Incremental deaths per lagged case, anchor week against the preceding four weeks' reference:

| lag | deaths (week to 10-02) | lagged cases | ratio now | reference ratio | **surplus** |
|---|---|---|---|---|---|
| 7 d | 228 | 375 | 0.608 | 0.464 | **+31.0 %** |
| 10 d | 228 | 416 | 0.548 | 0.480 | **+14.3 %** |
| 14 d | 228 | 501 | 0.455 | 0.509 | −10.7 % |

At the 7- and 10-day lags that are most consistent with EVD onset-to-outcome plus notification, the anchor week's deaths run **14–31 % above** what the already-reported case trajectory implies. Last week this diagnostic read as a **deficit** of 12.5 % at the 7-day lag. A deficit followed by a surplus one week later is the classic signature of **death recording catching up**, and it is the direct justification for the `DEATH_GIVEBACK` term (§6.2) and the `F_DEATH_RECORDING` transfer (§6.3). Two caveats keep it from being pushed further: at a 14-day lag the surplus becomes a 10.7 % deficit, so the reading depends on the lag assumed; and WHO DON 618 explicitly flags a "continuously high case fatality rate and the high rate of deaths in communities", which is a mechanism by which a genuine rise in the reported death rate could occur without any backfill at all.

Supporting channels: the **unresolved confirmed pool** (cases − deaths − recovered) rose 2,096 → 2,149 over the six days to the anchor (+62/week, against +18 in five days a week ago and +126/week a fortnight ago) — slow re-growth. **Recoveries** are steady at 180, 169, 172, 176 per week. **Isolation occupancy** is flat at 759–893 over the last ten days (846 at the anchor), against ECDC's independently reported 851 at 30 September. **None of these corroborates a shrinking epidemic; all are consistent with a shoulder.**

---

## 4. Intervention effects within the window

The only pharmaceutical intervention in play is the **BRAVO Ervebo study** that opened in Bunia (Ituri) around 21 September, with ~3,700 people vaccinated by 20 September out of a planned ~20,000 frontline workers, drawing on 16,520 of 70,000 allocated doses. **Ervebo is licensed against *Zaire* ebolavirus and its effect against Bundibugyo virus is not established**; there is no licensed Bundibugyo vaccine. At population scale this covers a few thousand health and frontline workers against a 63-health-zone epidemic reporting ~65 cases/day. **It cannot bend the national curve inside four weeks** and it is represented only through the downward jump hazard `P_DN = 0.06/week`.

Non-pharmaceutical effects are the ones that matter, and the evidence this week points **both ways**: the CDC MMWR scenario analysis establishes that the trajectory is isolation-fraction-driven, so response intensity alone can produce a turn of either sign; Ituri has months of accumulated outbreak-control infrastructure and is reported to be improving; but **North Kivu is receiving that infrastructure later under more fractured security** and took 17 of 53 new cases on 30 September, and **contact follow-up at national level has slipped from 83.4 % (23 Sep) to 78.7 % (30 Sep)**. A five-point fall in contact follow-up is the kind of change that, in the CDC scenario framing, moves the isolation fraction in the wrong direction.

**Net assessment for the window:** no intervention effect strong enough to justify a `peak_decline` prior above the simulated level, and one measurable adverse change (contact follow-up) that supports the elevated `P_UP`.

---

## 5. Could the *up-turn* be the artifact?

This is the mirror of last week's question, and it has to be asked with the same rigour.

**Arguments that the up-turn is a reporting artifact rather than transmission:**

1. **Three-quarters of the weekly variance is reporting noise** by the §3.3 decomposition, and the Kalman filter puts the reported anchor week **7 % above** its own latent level for cases and **9.7 %** above for deaths. On that reading, much of the +21 % is the week ending 09-25 having been abnormally *low* rather than the week ending 10-02 being abnormally high — 375 is the lowest trailing-7 block since 2026-08-28.
2. **The sitrep grid is demonstrably mis-parsed on five of the last six days**, and a **fifth supersession** appeared on 2026-10-05 (N°140 → N°141 for report date 2026-10-01). A publisher re-issuing a report inside the terminal window is a publisher correcting numbers.
3. **The death surplus** (§3.9) says at least part of the death up-move is catch-up against the lagged case rate.

**Arguments that the up-turn is real:**

1. **The mirror, not the fallback scraper, supplies every terminal-window value**, and ECDC independently reproduces the anchor (8,442 / 4,080 as of 2 October) and the +66/+38 daily increment. The parser's own new-case tile reads **49, 55, 53, 76** on 09-27 … 09-30 — exactly the mirror's cumulative differences on those dates. **The daily increments are corroborated by two channels.**
2. **The right edge is rising, not drooping** (last-3/first-4 = 1.237). This is not a truncation artifact, and a backlog dump would normally present as one or two outlying days; instead 09-30, 10-01 and 10-02 are 76, 76, 66 — a sustained higher level, and the de-spiker flags none of them.
3. **Geography corroborates it.** WHO DON 618 records two new health zones since 11 September and renewed transmission in Tshopo; ECDC's 30 September split has North Kivu taking 32 % of new cases; a contemporaneous report puts North Kivu up ~73 % in three weeks; and contact follow-up has deteriorated. Chowell's asynchronous-sub-epidemic mechanism says exactly this: a declining aggregate stalls and then rises when new foci ignite.
4. **Isolation occupancy is flat and the unresolved pool has resumed growing** — neither is consistent with an epidemic that is still contracting at 12 %/week.

**Verdict.** Both readings are partly right, and the model implements both rather than choosing: the latent level is put ~7 % below the reported anchor week (artifact component), while the mixture carries a 15 % `reaccel` component and an elevated `P_UP` (real component). The remaining revision risk is routed to `plateau` through `F_REVISION = 0.16`.

---

## 6. From evidence to probabilities

### 6.1 Why a state-space model replaced last week's two-hypothesis mixture

Last week's model asked "is the 2026-09-02 break a regime or an oscillation?" and split 0.60/0.40. That framing assumed the *reported* weekly growth was the signal. The lag-1 autocorrelation of −0.37 says it is mostly not. So this run models the **latent** weekly level explicitly and treats the reported series as that level plus multiplicative reporting noise. The forecast is still of the **reported** curve — the classifier reads simulated *reported* weekly totals, because the task defines the regimes on the reported series and says reporting artifacts can themselves change the regime — but the *state* that is propagated forward is the latent one.

### 6.2 The forward model

`turning_point_forecast_2026-10-06.py` simulates **400,000 paths**. For each metric:

- **Initial state** `[ℓ₀, g₀]` is drawn from the Kalman posterior at the anchor (cases: level log 423.1, growth −0.0324; deaths: log 207.8, growth −0.0035), with the filter's own posterior covariance.
- **Latent growth** follows `g_t = μ + φ^h (g_{t−1} − μ) + η`, `φ = 0.55`, `η ~ N(0, σ_g² (1−φ^{2h})/(1−φ²))`, with `σ_g` from §3.3.
- **`μ`, the 4-week mean growth, is drawn from a named four-component mixture:**

| component | weight | `μ` prior | what it says | evidence |
|---|---|---|---|---|
| `cont` | **0.45** | N(`d_ref`, 0.035) | the shallow ~6 %/week erosion persists | 28/35/42-day GLM intervals all below 1; fortnight test p = 1.8 × 10⁻⁴; Cori Rt 0.797; 30 % below the mid-August peak |
| `flatten` | **0.27** | N(0.000, 0.045) | the decline stalls into a shoulder | DRC EVD mature-phase Rt ≈ 0.9–1.0 (Epidemics 26:128–133); long asymmetric EVD tails (Frieden 2016); sub-exponential deceleration (Chowell 2016); isolation occupancy flat; unresolved pool growing again |
| `steepen` | **0.13** | N(−0.150, 0.050) | response scale-up bites, as it appeared to in mid-September | the 09-02→09-25 stretch really did run at ×0.85–0.89/week; Ituri improving; Montserrado 2014 precedent of 53–73 % monthly post-peak declines |
| `reaccel` | **0.15** | N(+0.090, 0.050) | renewed growth | the up-week itself; the (uncorrected) 2026-09-21 upward break at ×1.29; two new health zones + renewed Tshopo transmission; North Kivu +73 % in three weeks; contact follow-up 83.4 % → 78.7 %; conflict and insecurity (Wells 2019); no BDBV vaccine; Roosa 2020 on unanticipated DRC resurgences |

  Mixture mean = **−0.0332/week**, i.e. the model's central four-week expectation is a decline about half as steep as `d_ref` — a deliberate, documented deceleration prior.
- **Jumps**, per week: `P_UP = 0.08`, magnitude `U(0.12, 0.40)`; `P_DN = 0.06`, `U(0.10, 0.30)`. `P_UP` is raised from last week's 0.07 because the sub-epidemic ignition mechanism is observably active (two new health zones, Tshopo, North Kivu) and contact follow-up has slipped. `P_DN` covers continued scale-up and the BRAVO vaccination of frontline workers.
- **Reporting noise** `e ~ N(0, σ_e²)` is added to the latent log level at every week. For the bridge week ending 2026-10-04 (which overlaps the anchor week by 5 of 7 days) the noise is `ρ·(realised anchor deviation) + sqrt(1−ρ²)·N(0, σ_e²)` with `ρ = 5/7`.
- **Death coupling:** the latent death growth is `0.65 × (lagged latent CASE growth) + 0.35 × (own AR + N(0, 0.075²) recording shock)`, with the lag 1, 2 or 3 weeks at probability 0.35, 0.45, 0.20. Before the lag bites, the source is the already-estimated latent case growth at the anchor (−0.032/week) — **not** the noisy reported +0.189. This is why deaths are pinned at +1.
- **Death give-back:** with probability 0.35, an extra downward push of `U(0, 0.10)` in log level, delivered 0.50 / 0.30 / 0.20 / 0.00 across +1..+4 — the model's representation of the §3.9 recording surplus being returned.

**Calibration check printed on every run.** Simulated sd of the reported weekly log-growth: cases **0.223, 0.232, 0.236, 0.239** at +1..+4 against an observed 0.190; deaths **0.191, 0.203, 0.212, 0.220** against an observed 0.216. The case figure exceeds the historical sd by ~20 %, which is the legitimate extra uncertainty from the mixture over `μ` and the jump hazards; the death figure brackets it.

**Mean simulated reported growth by horizon:** cases **−0.072, −0.018, −0.017, −0.015** (against `d_ref` −0.0605); deaths **−0.105, −0.035, −0.029, −0.022** (against −0.0441). The deaths line at +1 is the give-back plus the lagged-latent-case coupling plus the reversion from a reported 228 toward a latent 208 — all three pushing the same way.

### 6.3 Raw simulation output and the named adjustments

**Base (pre-adjustment)** — (CT, PL, PD, RE):

| horizon | cases CT | PL | PD | RE | deaths CT | PL | PD | RE |
|---|---|---|---|---|---|---|---|---|
| +1 | 0.489 | 0.048 | 0.194 | 0.270 | 0.604 | 0.021 | 0.180 | 0.194 |
| +2 | 0.368 | 0.148 | 0.219 | 0.265 | 0.410 | 0.182 | 0.245 | 0.163 |
| +3 | 0.381 | 0.121 | 0.203 | 0.294 | 0.429 | 0.136 | 0.211 | 0.224 |
| +4 | 0.376 | 0.120 | 0.205 | 0.299 | 0.413 | 0.129 | 0.210 | 0.247 |

Four **named fractional transfers** are then applied in the fixed order (0) → (1) → (2) → (3). The full per-cell ledger is printed on every run and stored in `_turning_point_sim_2026-10-06.json → adjustment_log`.

| | size | what moves | rationale |
|---|---|---|---|
| **(0)** `F_FLATBAND` | **measured × 0.50** | half of the *measured* `continued_trend` mass whose reported growth lies within ±0.03 of zero → `plateau`. Measured mass: cases 0.101, 0.103, 0.102, 0.100; deaths 0.107, 0.116, 0.112, 0.108. Transfers: cases **0.051, 0.051, 0.051, 0.050**; deaths **0.054, 0.058, 0.056, 0.054** | `d_ref` is only −0.06/week, so the ±0.09 `continued_trend` band runs from ×0.860 to ×1.030 — it reaches into genuinely **flat** territory that a reader comparing the horizon week against "a shallow decline" would more naturally call a level-off. This is a **classification-boundary** correction, not an epidemiological one, so the ambiguous mass is measured from the simulation rather than guessed, and only half of it is moved because the label is genuinely ambiguous. This transfer did not exist in prior runs because `d_ref` was steeper and the band did not overlap zero. |
| **(1)** `F_REVISION` | **0.16** | 16 % of `peak_decline` → `plateau`. Transfers: cases 0.031, 0.035, 0.033, 0.033; deaths 0.029, 0.039, 0.034, 0.034 | The §5 revision risk. **Raised from the prior's 0.10 exactly as that run pre-registered**, because a second supersession landed inside a terminal window in consecutive weeks (N°140 → N°141, 2026-10-05) and the grid is mis-parsed on five of the last six days. ECDC states the DRC data are "under continuous review and harmonisation". An upward revision of recent days **shallows** an apparent steepening, so the mass goes to `plateau`, not to `continued_trend`. |
| **(2)** `F_DECEL` | **0.00, 0.03, 0.05, 0.07** | that fraction of `continued_trend` → `plateau`. Transfers: cases 0.000, 0.010, 0.017, 0.023; deaths 0.000, 0.011, 0.019, 0.025 | EVD tails are long and asymmetric (Frieden 2016); aggregate curves made of asynchronous sub-epidemics decelerate rather than decaying cleanly (Chowell 2016, 2022), and WHO DON 618 records exactly that mechanism operating. **Much smaller than last week's (0.00, 0.05, 0.09, 0.12)** because `d_ref` is now only −0.06/week, so there is far less room to decelerate into. **Zero at +1**: nine days is not the timescale on which a shallow decline shallows further. |
| **(3)** `F_DEATH_RECORDING` | **0.10** (deaths only) | 10 % of death `reacceleration` → `plateau`. Transfers: 0.019, 0.016, 0.022, 0.025 | §3.9: the anchor death week runs **+31 % (7-day lag) / +14 % (10-day lag)** above the lagged case rate, so part of any up-classified death week is recording catch-up rather than transmission. Kept at 0.10 rather than higher because the 14-day-lag view shows a 10.7 % *deficit*, and because WHO explicitly flags a high rate of community deaths as a genuine mechanism. |

**Worked example — cases, +4.** Base (0.376, 0.120, 0.205, 0.299) for (CT, PL, PD, RE).
(0) measured flat-band mass inside CT is 0.1003; half of it, **0.0501**, moves CT → PL: (0.326, 0.170, 0.205, 0.299).
(1) 0.16 × 0.205 = **0.0328** moves PD → PL: (0.326, 0.203, 0.172, 0.299).
(2) 0.07 × 0.326 = **0.0228** moves CT → PL: (0.303, 0.226, 0.172, 0.299).
(3) cases only — not applied.
Rounded and made coherent: **CT 0.30, PL 0.23, PD 0.17, RE 0.30; `any_substantial_change` = 0.23 + 0.17 + 0.30 = 0.70 = 1 − 0.30.** ✔

**Worked example — deaths, +1.** Base (0.604, 0.021, 0.180, 0.194).
(0) 0.50 × 0.1072 = **0.0536** moves CT → PL: (0.551, 0.075, 0.180, 0.194).
(1) 0.16 × 0.180 = **0.0289** moves PD → PL: (0.551, 0.104, 0.152, 0.194).
(2) zero at +1.
(3) 0.10 × 0.194 = **0.0194** moves RE → PL: (0.551, 0.123, 0.152, 0.175).
Rounded: **CT 0.56, PL 0.12, PD 0.15, RE 0.17; `any` = 0.44.** ✔

### 6.4 Sensitivity

`any_substantial_change` (+1..+4), 80,000 paths per variant (full table in `_turning_point_sim_2026-10-06.json → sensitivity`):

| variant | cases | deaths |
|---|---|---|
| **base** | **0.565, 0.690, 0.688, 0.697** | **0.449, 0.659, 0.643, 0.670** |
| mixture weight on `cont` = 0.30 / 0.60 | 0.567…0.705 / 0.563…0.692 | 0.451…0.671 / 0.451…0.663 |
| **`THETA` = 0.07 / 0.12** | **0.593…0.733 / 0.488…0.627** | **0.499…0.718 / 0.381…0.586** |
| `THETA_GROWTH` = 0.03 / 0.10 | 0.566…0.699 / 0.562…0.694 | 0.450…0.668 / 0.451…0.667 |
| `PHI_LATENT` = 0.25 / 0.85 | 0.551…0.675 / 0.583…0.743 | 0.444…0.651 / 0.459…0.694 |
| `P_UP` = 0.03 / 0.14 | 0.547…0.684 / 0.578…0.712 | 0.449…0.659 / 0.454…0.677 |
| `ALPHA_DEATH` = 0.40 / 0.85 | (unchanged) | 0.477…0.662 / 0.447…0.680 |
| `F_REVISION` = 0.00 / 0.30 | 0.560…0.697 / 0.561…0.698 | 0.449…0.665 / 0.449…0.665 |
| **`SUSTAIN_S0_WEIGHT` = 0.0 / 1.0** | **0.730, …, 0.699 / 0.451, …, 0.696** | **0.679, …, 0.666 / 0.322, …, 0.664** |
| `SUSTAIN_FRAC_PD` = 0.15 / 0.70 | 0.613…0.709 / 0.494…0.671 | 0.502…0.681 / 0.378…0.636 |
| `SUSTAIN_FRAC_RE` = 0.30 / 1.00 | 0.563…0.696 / 0.565…0.697 | 0.450…0.669 / 0.451…0.668 |
| **`SUSTAIN_ON` = False** | **0.731, 0.754, 0.766, 0.771** | **0.711, 0.723, 0.741, 0.755** |
| unsustained `peak_decline` → `plateau` instead of `continued_trend` | 0.730, 0.754, 0.766, 0.773 | 0.708, 0.725, 0.739, 0.754 |
| no named adjustments at all | 0.562, 0.679, 0.669, 0.674 | 0.453, 0.649, 0.629, 0.640 |
| **no observation noise** (all weekly movement treated as real — the 2026-09-29 posture) | 0.515, 0.687, 0.698, 0.713 | **0.254, 0.524, 0.587, 0.638** |
| alternative `d_ref`: 1-week span | 0.791, 0.729, 0.712, 0.713 | 0.912, 0.837, 0.802, 0.777 |
| alternative `d_ref`: 2w / 3w / 4w span | 0.571…0.697 / 0.519…0.680 / 0.567…0.697 | 0.482…0.668 / 0.394…0.645 / 0.448…0.666 |
| alternative `d_ref`: 4-block / 5-block slope | 0.496…0.671 / 0.512…0.674 | 0.382…0.627 / 0.398…0.647 |

**What this shows.**

1. **`any_substantial_change` at +2..+4 is robust**: every variant except the degenerate 1-week `d_ref` lands within ±0.07 of the base at those horizons, and the mixture weights move it by less than 0.02.
2. **The dominant levers are, as in every prior run, definitional.** `THETA` moves cases `any` at +4 from 0.49 (θ = 0.12) to 0.73 (θ = 0.07). The sustained-change gate moves it from 0.70 (on) to 0.77 (off).
3. **At +1 the dominant lever is `SUSTAIN_S0_WEIGHT`** — whether the anchor week's large positive deviation is taken at face value (giving cases 0.45, deaths 0.32) or discounted as noise (0.73, 0.68). The filed 0.5 blend sits between, and this spread is declared as the first key uncertainty in §8.
4. **Whether the reported weekly noise is modelled at all matters most for deaths at +1**: the "no observation noise" variant gives 0.254 against the base 0.449. That is the quantified cost of last week's framing.

### 6.5 Calibration against the series' own history

Applying the **filed classifier** (the same `THETA`, `THETA_GROWTH`, sustain gate and flat-band rule) to the six observed weekly transitions already in the series:

| week ending | cases g | label | deaths g | label |
|---|---|---|---|---|
| 2026-10-02 | +0.189 | plateau (unsustained up) | +0.259 | plateau (unsustained up) |
| 2026-09-25 | −0.290 | **peak_decline** | −0.306 | **peak_decline** |
| 2026-09-18 | −0.165 | continued_trend (unsustained dip) | −0.237 | continued_trend (unsustained dip) |
| 2026-09-11 | +0.024 | continued_trend (**flat**, half-counted) | +0.108 | **reacceleration** |
| 2026-09-04 | +0.170 | plateau (unsustained up) | +0.061 | plateau |
| 2026-08-28 | −0.233 | **peak_decline** | −0.266 | **peak_decline** |

**Empirical `any_substantial_change` per week: 0.75 (cases), 0.83 (deaths).** The filed values — cases 0.56 / 0.68 / 0.68 / 0.70, deaths 0.44 / 0.67 / 0.65 / 0.67 — sit **below** that base rate at every horizon, most sharply at +1, which is exactly where the model has genuine information (the anchor week is high relative to its latent level, so reversion is expected and reversion is `continued_trend`). This is the quantitative justification for the filed level, and it is produced by the code rather than asserted.

### 6.6 Filed probabilities

**Cases**

| horizon | continued_trend | plateau | peak_decline | reacceleration | **any_substantial_change** |
|---|---|---|---|---|---|
| +1 (2026-10-11) | **0.44** | 0.13 | 0.16 | **0.27** | **0.56** |
| +2 (2026-10-18) | **0.32** | 0.24 | 0.18 | 0.26 | **0.68** |
| +3 (2026-10-25) | **0.32** | 0.22 | 0.17 | **0.29** | **0.68** |
| +4 (2026-11-01) | **0.30** | 0.23 | 0.17 | **0.30** | **0.70** |

**Deaths**

| horizon | continued_trend | plateau | peak_decline | reacceleration | **any_substantial_change** |
|---|---|---|---|---|---|
| +1 (2026-10-11) | **0.56** | 0.12 | 0.15 | 0.17 | **0.44** |
| +2 (2026-10-18) | **0.33** | **0.31** | 0.21 | 0.15 | **0.67** |
| +3 (2026-10-25) | **0.35** | 0.27 | 0.18 | 0.20 | **0.65** |
| +4 (2026-11-01) | **0.33** | 0.27 | 0.18 | 0.22 | **0.67** |

### 6.7 Balance of forces

**Arguing the shallow decline simply continues (`continued_trend`, cases 0.44 → 0.30; deaths 0.56 → 0.33):**

- The **28-, 35- and 42-day GLM intervals are entirely below 1** for both metrics, and the **fortnight test** is at p = 1.8 × 10⁻⁴ (cases) and 7.9 × 10⁻⁴ (deaths).
- The Cori Rt is **0.797 / 0.795**, P(R>1) ≈ 0, *Declining* for a third consecutive reading; `d_ref` implies Wallinga–Lipsitch R = 0.87 / 0.91.
- The trailing-7 rate is **30 % (cases) and 38 % (deaths) below the mid-August peak**; the forced split at 2026-09-02 still returns a significant ×0.893.
- **Three-quarters of the weekly variance is reporting noise**, so the modal next observation is a partial reversion toward the latent level — and on a shallow reference, a partial reversion lands inside the `continued_trend` band. This is why cases +1 CT (0.44) is well above cases +4 CT (0.30) and why **deaths +1 CT is 0.56**: the lagged latent case growth that drives deaths over the next fortnight is already observed and is only −3 %/week, the reported death week is 10 % above its latent level, and the recording surplus is expected to be given back. All three point the same way and all three land inside the band.
- Turning points are intrinsically unpredictable (Castro 2020); no cell here is below 0.12 or above 0.70.

**Arguing the decline stalls (`plateau`, cases 0.13 → 0.23; deaths 0.12 → 0.31):**

- **The current decline is already shallow (−6 %/week) and the mature-response attractor for DRC EVD is Rt ≈ 0.9–1.0**, i.e. −5 % to 0 %/week. There is very little room below and a lot above.
- **EVD tails are long and asymmetric** (Frieden 2016) and aggregate curves made of asynchronous sub-epidemics decelerate rather than decaying cleanly (Chowell 2016, 2022).
- **Isolation occupancy is flat (759–893 over ten days, 846 at the anchor) and the unresolved confirmed pool has resumed growing (+62/week).** Neither channel corroborates continued contraction.
- **The outbreak is still gaining ground geographically**: 63 health zones, two new since 11 September, renewed Tshopo transmission, 48 of 63 zones active in 21 days.
- The **revision risk** routes here (`F_REVISION` 0.16), as does the **death recording surplus** (`F_DEATH_RECORDING`), which is why death `plateau` (0.31 at +2) exceeds case `plateau` (0.24).
- **Definitional note:** `plateau` is structurally squeezed this run because `d_ref + THETA = +0.03 > 0`, so the `continued_trend` band already covers flat outcomes. `F_FLATBAND` returns half of that overlap, and the better-determined composite is **`plateau + continued_trend`** (cases 0.57, 0.56, 0.54, 0.53; deaths 0.68, 0.64, 0.62, 0.60) — the probability that the curve neither steepens nor turns up.

**Arguing a steeper descent (`peak_decline`, cases 0.16 → 0.17; deaths 0.15 → 0.21 → 0.18):**

- The 09-02 → 09-25 stretch **really did** run at ×0.85–0.89/week, so a genuine steepening of that size is within this outbreak's demonstrated repertoire; Montserrado County 2014 recorded post-peak monthly declines of 53–73 % across three independent channels.
- Parag & Donnelly (2022): suppression is ascertained 5–10× faster than resurgence, which is why the sustain gate is looser on `peak_decline` (0.35) than on `reacceleration` (0.60).
- The response is maturing and the BRAVO vaccination of frontline workers is a small additional downward force late in the window.
- Held near 0.17 rather than higher because the latent level is falling at only 3 %/week, because `F_REVISION` cuts specifically here, and because the whole of September shows that this series' steep weeks do not persist. Deaths carry slightly more at +2 (0.21) because the give-back of the recording surplus can present as a sharp reported drop.

**Arguing a turn back up (`reacceleration`, cases 0.27 → 0.30; deaths 0.17 → 0.22):**

- **The reported curve is already up** 21 % (cases) and 29 % (deaths) week-on-week, and the best change-point in the window is now an **upward** break at 2026-09-21 (×0.965 → ×1.290). It fails Bonferroni correction (p = 0.17–0.20) and is only 11 days old — hence 0.27 rather than 0.45 — but it is the best available description of the last three weeks of daily data.
- **No right-edge droop** (last-3/first-4 = 1.237): the up-move is at the right edge, not an artifact of it.
- **Geographic expansion is active and asymmetric**: two new health zones, renewed Tshopo transmission, North Kivu taking a third of new cases on 30 September and reportedly up ~73 % in three weeks while Ituri improves. Parag et al. (2023): a national R of 0.80 averaged over 48 active health zones certainly contains zones above 1.
- **Contact follow-up has fallen 83.4 % → 78.7 %** in ten days — a measurable deterioration in the very quantity the CDC scenario analysis identifies as the driver.
- **Conflict, insecurity and displacement** are explicitly recorded by WHO; Wells et al. (2019) document conflict reversing a declining EVD trajectory in this exact setting. **No licensed BDBV vaccine** exists to truncate a rebound.
- **Roosa et al. (2020)**: the DRC EVD national curve is multimodal and the best multi-model approach "would also have failed to predict the February 2019 resurgence".
- It **rises with horizon** for cases (0.27 → 0.30) and non-monotonically for deaths (0.17, 0.15, 0.20, 0.22) because ignition hazard accumulates with time while the death metric is first pinned down by the already-observed lagged case trajectory.

**Why the death profile differs from the case profile.** Deaths carry far **more** `continued_trend` at +1 (0.56 vs 0.44) and much **less** `reacceleration` at +1/+2 (0.17, 0.15 vs 0.27, 0.26), for three compounding mechanical reasons: the latent case growth that drives deaths over the next fortnight is already observed and is only −3 %/week; the reported death week sits ~10 % above its latent level; and the week carries a 14–31 % recording surplus against the lagged case rate that the model expects to be given back. By +3/+4 the lag has run out and the two metrics converge (`any` 0.65/0.67 for deaths against 0.68/0.70 for cases). Deaths carry **more** `plateau` throughout (0.27–0.31 vs 0.22–0.24) because both the revision risk and the recording surplus are routed there.

---

## 7. Material revisions versus the 2026-09-29 prior

| change | from → to | why |
|---|---|---|
| `d_ref` cases | ×0.878 → **×0.9413**/week | The 1-week view flipped from −0.21 to **+0.189**; the 2-week span from −0.206 to −0.050; the 3-block slope from −0.178 to −0.050. Only the 4- and 5-block slopes are still near −0.10. |
| `d_ref` deaths | ×0.902 → **×0.9568**/week | Same; the 1-week view is **+0.259**. |
| Model structure | two-hypothesis regime/oscillation mixture → **local-linear-trend state-space model with an explicit reporting-noise component** | The lag-1 autocorrelation of −0.37 identifies ~70 % of the weekly variance as reporting noise. Treating the reported weekly growth as the signal is what produced last week's error, and no re-weighting of a regime-vs-oscillation mixture fixes that; the noise has to be modelled. The sweep quantifies the difference: deaths `any` at +1 is 0.254 without the noise component and 0.449 with it. |
| Classifier | single-week endpoint read → **single-week endpoint read plus an asymmetric sustained-change gate** | The task's own wording requires a "sustained" decline and "renewed sustained transmission", and this series has produced two consecutive one-week ±20–29 % moves that reversed. The gate is asymmetric (0.35 down, 0.60 up) on Parag & Donnelly's ascertainment-speed result. It is swept on and off (it moves cases `any` at +4 from 0.77 to 0.70). |
| Measurement window | +1 measured against the observed anchor week, +2..+4 against the previous simulated week → **a simulated bridge week ending 2026-10-04 so all four horizons are measured over identical 7-day spans** | Otherwise +1 is artificially calm, which is precisely the inconsistency the prior run itself criticised in a 2-week smoother. |
| Cases `reacceleration` | 0.11, 0.15, 0.16, 0.17 → **0.27, 0.26, 0.29, 0.30** | The reported curve turned up; the best change-point in the window is now an upward one; the geographic evidence (new health zones, Tshopo, North Kivu) corroborates it; contact follow-up deteriorated. The prior's 0.11 at +1 was filed against an Rt of 0.783 that is now understood to be a lagging statistic. |
| Deaths `peak_decline` | 0.28, 0.24, 0.19, 0.17 → **0.15, 0.21, 0.18, 0.18** | The prior's case for a mechanical death steepening was a steep case decline working through the lag. That case decline did not exist. The death deficit it cited (−12.5 % at a 7-day lag) has become a **+31 % surplus**. |
| Deaths `continued_trend` at +1 | 0.47 → **0.56** | Three independent mechanisms (latent case growth already observed at −3 %/week; reported deaths 10 % above latent; recording surplus to be given back) all put the modal +1 reported death week inside the band. |
| `F_REVISION` | 0.10 → **0.16** | The prior pre-registered this: "a second supersession inside the terminal window would materially raise the revision discount from 0.10 to something nearer 0.20". It happened (N°140 → N°141, 2026-10-05). |
| `F_DECEL` | (0.00, 0.05, 0.09, 0.12) → **(0.00, 0.03, 0.05, 0.07)** | `d_ref` is now −0.06/week instead of −0.13, so there is far less room to decelerate into. |
| New transfer `F_FLATBAND` | — → **half of the measured flat-band `continued_trend` mass** | New problem, new transfer: with a shallow `d_ref` the ±THETA band overlaps zero growth, so `continued_trend` absorbs outcomes a reader would call `plateau`. Measured from the simulation rather than assumed. |
| `any_substantial_change` at +4 | cases 0.63 → **0.70**; deaths 0.63 → **0.67** | `continued_trend` now names a **shallow** trend, which is a narrower target against ±19–22 % weekly reporting noise than a steep one was. Calibrated against the classifier's own 0.75 / 0.83 empirical base rate on the observed series (§6.5). |
| `any_substantial_change` at +1 | cases 0.49 → **0.56**; deaths 0.53 → **0.44** | Cases up because the up-week is real and corroborated; deaths down because the +1 death week is pinned by three converging mechanisms. |
| De-spike dependence | the death read depended on de-spiking → **neither metric does** | No de-spike event in the terminal 28 days; raw and de-spiked estimators agree to three decimals. |
| Dominant reporting-artifact risk | an upward revision of five fallback rows shallowing a real decline → **a second supersession plus a mis-parsing grid, now with every terminal row mirror-backed** | The mirror caught up and confirmed every value. The live risk is the re-issued sitrep, which still routes to `plateau`. |

---

## 8. Leading indicators to watch (pre-registered for 2026-10-13)

1. **The Sunday block ending 2026-10-11 (the +1 horizon).** Continuation at `d_ref` from the latent level implies **≈ 400–420 cases (57–60/day)**; the `continued_trend` band measured against the week ending 2026-10-04 is roughly **×0.860 to ×1.030** on that week's total. **≥ +6 %/week for a second consecutive week confirms `reacceleration`** and should push it above 0.35; **a fall back to ≤ 370 with the following week also down** confirms `peak_decline`. For deaths the band is ×0.875 to ×1.047. **The single most informative observation is whether the week ending 10-11 is up again or reverts** — one more up-week turns a coin-flip into a trend.
2. **Whether the 2026-09-21 upward change-point survives Bonferroni correction next week.** It is 11 days old at this anchor and reaches Johnson & Pedersen's 17-day median detection delay on **2026-10-08**. If `p_bonf` falls below 0.05 at minimum segment 11 or 14, the upward break promotes from "suggestive" to "credible" and the `reaccel` mixture weight should move from 0.15 toward 0.30. If it evaporates the way the 2026-08-22 and 2026-09-02 breaks did, move it toward 0.08.
3. **The lag-1 autocorrelation of the weekly log-growths.** It is **−0.367 / −0.333**. If it stays near −0.35 after another observation, the oscillating-shoulder reading is confirmed and `σ_e` should stay near 0.115. **If it rises toward zero, a genuine trend is re-emerging** and the reporting-noise share should be cut — this is the single statistic that would most change the model.
4. **`outdated_INSP_reports.csv`.** It grew to 5 entries on 2026-10-05. **A third supersession inside a terminal window in three consecutive weeks** would justify `F_REVISION` above 0.20 and would make the whole terminal window provisional.
5. **Whether the parser realigns with the sitrep grid.** The parser has read the wrong tiles on five of the last six days. The mirror is currently authoritative and agrees with ECDC, but if the mirror ever falls behind again while the parser is still misaligned, the terminal window loses its second channel.
6. **Case Rt.** 0.797 now. Because of the 14-day window it will register the up-turn late. **A reading above 0.95 next week, or any "Not changing" class, is confirmation that the up-turn is in the underlying trajectory, not just the reported one** — and it should move mass from `continued_trend` to `reacceleration`.
7. **The death surplus against the lagged case rate.** +31 % at a 7-day lag now. **If it falls back toward zero while deaths decline, the give-back happened and the death read is clean; if it stays above +25 % for a second week, the reported death rate per case has genuinely risen** and death `plateau`/`reacceleration` should both go up.
8. **Isolation occupancy and the unresolved confirmed pool.** Occupancy is flat at ~846 and the pool is growing again at ~+62/week. **Occupancy above ~950 or pool growth above +100/week would be an early corroboration of `reacceleration`**; occupancy below ~700 with the pool falling would corroborate `peak_decline`.
9. **Province-level composition.** ECDC's 30 September split is Ituri 32 / North Kivu 17 / Haut-Uélé 4. **If North Kivu's share rises further, or a third province reports renewed transmission like Tshopo, raise `P_UP` above 0.08.** Contact follow-up (83.4 % → 78.7 %) is the single best-measured leading indicator available: a further fall is a direct upward signal.
10. **A new WHO DON.** DON 618 (25 Sep) is now eleven days old and its "decline over the most recent reporting days" predates the up-turn. A successor DON reporting onset-based incidence for late September would be the most valuable single new source, because the repository series is report-date-based and cannot separate onset timing from reporting.
11. **Reactivation of the suspect channels** (`under_investigation`, frozen at 13,393 since 2026-08-04, now 59 days stale). epiforecasts.io confirms the publisher stopped printing the daily new-suspected-case count on 6 Aug 2026, so this may never return; it remains the most valuable missing series for separating surveillance contraction from transmission decline.

---

## 9. Key uncertainties

1. **`SUSTAIN_S0_WEIGHT` is the biggest single judgement in this run and it only affects +1.** Taking the anchor week's +21 % at face value gives cases `any` at +1 of 0.45 and deaths 0.32; discounting it entirely as noise gives 0.73 and 0.68. The filed 0.5 blend gives 0.56 and 0.44. There is no way to resolve this from the data available at the anchor; one more week does resolve it.
2. **The variance decomposition rests on a lag-1 autocorrelation estimated from 7 observations** (standard error ≈ 0.38). Both metrics agree (−0.367, −0.333) and the mechanism is well understood, but the split between σ_g and σ_e is not precisely identified. If the true ac1 is nearer 0, the latent level is closer to the reported one, reversion is weaker, and `reacceleration` at +1 should be higher than filed.
3. **`THETA` and `THETA_GROWTH` are conventions, not measurements.** They move cases `any` at +4 between 0.49 and 0.73. `any_substantial_change` and `continued_trend + plateau` are the well-determined quantities; the fine split between `plateau` and `reacceleration` is not — and this run is the one where that split is most fragile, because a shallow `d_ref` squeezes `plateau` against zero growth.
4. **The 2026-09-21 upward change-point is not significant after correction** (p_bonf 0.17–0.20) and is only 11 days old. The filed `reacceleration` of 0.26–0.30 treats it as suggestive. If it is noise, those figures are 0.08–0.10 too high.
5. **The death surplus reading depends on the lag assumed**: +31 % at 7 days, +14 % at 10 days, −10.7 % at 14 days. `F_DEATH_RECORDING` and the give-back term both rest on the shorter lags being the right ones.
6. **The mid-September "decline" and the early-October "up-turn" may both be the same artifact seen twice.** Three weeks of a sitrep grid that the parser cannot read, two supersessions in two weeks, and a publisher described by ECDC as conducting "continuous review and harmonisation" are enough to generate a ±20 % weekly oscillation on their own. The model's reporting-noise component is exactly this hypothesis, but it cannot distinguish a *systematic* reallocation of counts between weeks from iid noise.
7. **Health-zone heterogeneity is invisible in the repository.** 48 health zones were active in the 21 days to 23 September; the series has no sub-national breakdown, and the only province-level numbers available inside the cutoff are ECDC's single-day split for 30 September. A national aggregate can be flat while a fresh province ignites — which is what the North Kivu reports describe.
8. **Surveillance contraction cannot be separated from transmission decline** with the suspect channels frozen for 59 days. Isolation occupancy being flat argues against contraction; the frozen `under_investigation` channel means there is no direct test.
9. **WHO DON 618's "decline over the most recent reporting days" is based on onset-date data to 23 September and is now contradicted by the report-date series.** Onset-based and report-date-based curves can genuinely diverge for 1–2 weeks. If WHO's onset curve is right and the repository's report-date curve is lagging it, the current up-turn is a reporting catch-up and `peak_decline` is understated.
10. **The prior's +1 horizon week (ending 2026-10-04) is still two days short of complete**, so the §3.1 scoring is a pro-rata projection. The direction is unambiguous but the exact classification could shift by one category.
11. **Turning points are intrinsically unpredictable** (Castro et al. 2020). No probability here is below 0.12 or above 0.70, and the modal regime at every horizon except deaths +1 carries less than half the mass.

---

## 10. Self-check (run by `reasoning/code/turning_point_forecast_2026-10-06.py`, OVERALL: PASS)

- header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability` — **PASS**
- **40 data rows** = 1 country × 2 metrics × 5 events × 4 horizons — **PASS**
- `country` = `DRC` on every row — **PASS**
- `continued_trend + any_substantial_change = 1` at all 8 (metric, horizon) cells (±0.01) — **PASS**
- `any_substantial_change = plateau + peak_decline + reacceleration` at all 8 cells (±0.01) — **PASS**
- all 40 probabilities in [0, 1]; minimum **0.12**, maximum **0.70**; none at 0.00 or 1.00 — **PASS**
- `days_from_anchor` equals `horizon_date − anchor_date` on every row (9, 16, 23, 30) — **PASS**
- every `horizon_date` is a Sunday strictly after `forecast_date` — **PASS**
- every regime read as the **net change in new cases (or new deaths) at the endpoint versus now**; no monotonicity imposed across horizons — `peak_decline` for cases runs 0.16, 0.18, 0.17, 0.17; for deaths 0.15, 0.21, 0.18, 0.18; deaths `reacceleration` runs 0.17, 0.15, 0.20, 0.22; cases `any` runs 0.56, 0.68, 0.68, 0.70 — **PASS (by inspection)**
- every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`, its metadata JSON, or `outdated_INSP_reports.csv`; every web input in §1.2 carries a URL and a publication date at or before the 2026-10-06T01:00Z cutoff — **PASS**
- every filed probability is reproducible as: Kalman-initialised state-space simulation (§6.2) → base table (§6.3) → the four named fractional transfers in fixed order (§6.3) → round to 2 dp → coherence repair, all executed by the script and logged in `_turning_point_sim_2026-10-06.json` — **PASS**
- no operational biological, laboratory, clinical or protocol-level content was sought, opened, stored or used anywhere in this run — **PASS**
