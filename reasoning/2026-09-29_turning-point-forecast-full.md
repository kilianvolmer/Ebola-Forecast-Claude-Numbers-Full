# Turning-point / regime-change forecast — DRC, 2026 Bundibugyo EVD outbreak

**forecast_date:** 2026-09-29 (Tuesday)
**Information cutoff:** 2026-09-29T01:00Z — nothing published after this time is used.
**Scope:** **DRC only** (`country = DRC`). Uganda is out of scope for this run.
**Output:** `forecasts/turning_points/2026-09-29_full.csv` — **40 rows** = 1 country × 2 metrics × 5 events × 4 horizons.
**Prior:** `reasoning/2026-09-22_turning-point-forecast-full.md` + `forecasts/turning_points/2026-09-22_full.csv` (no `prior_forecasts/` mount; read directly from the repository). Used as a prior, scored in §3.1, and **materially revised** — see §7.

**Code (this run):**

| file | what it does |
|---|---|
| `reasoning/code/turning_point_analysis_2026-09-29.py` | provenance/monotonicity audit, de-spiking, reconstruction-free weekly blocks, span arithmetic, OLS-on-logs **and** Poisson-GLM growth ladders with quasi-Poisson dispersion, Wallinga–Lipsitch R, Cori Rt with gamma quantiles and CDC MMWR trend classes, binary-segmentation change-point search with Bonferroni-corrected F-tests, overdispersed week/fortnight tests, run test, leave-one-out / drop-two robustness, within-week droop test, day-of-week audit, mirror-only (fallback-free) recomputation, death-deficit counterfactual, unresolved-pool and isolation/yield history, robust `d_ref` estimator |
| `reasoning/code/turning_point_forecast_2026-09-29.py` | two-hypothesis forward regime simulation (400 000 paths), 24-variant sensitivity sweep, 7 alternative-`d_ref` runs, the named mass-transfer adjustments, CSV emission, all coherence self-checks (**OVERALL: PASS**, §9) |
| `reasoning/code/_turning_point_evidence_2026-09-29.json` | machine-readable evidence blob |
| `reasoning/code/_turning_point_sim_2026-09-29.json` | machine-readable simulation / sweep / adjustment blob |

This document forecasts **P(the shape of the curve of new cases, or of new deaths, changes)**. It is not a forecast of case or death counts, of spillover, or of under-ascertainment.

---

> ### Headline
>
> **The turn this repository flagged as "thin and five days old" last week has hardened into the clearest regime change of the outbreak, and it is now corroborated from outside the repository.** DRC confirmed cases have fallen for **two consecutive trailing-7 weeks**: 85.14 → 67.43 → **56.43**/day (×0.792, ×0.837; ×0.814/week over the fortnight), and the last **complete** Sunday-aligned week fell 572 → **475** (×0.830) — last week's entire caveat (that only the incomplete, right-truncated tail was falling) has resolved against itself. Every instrument that pointed the wrong way a week ago has now flipped and hardened: the Cori case Rt is **0.783 [0.732, 0.836]**, P(R>1) = **0.000**, CDC class *Declining* for a **second consecutive week**; the **21-, 28- and 35-day** Poisson-GLM intervals now lie **entirely below 1** (×0.842 [0.767, 0.924], ×0.899 [0.845, 0.956], ×0.943 [0.901, 0.987]); the 2026-09-02 change-point, Bonferroni-insignificant last week (0.59–1.00), now survives correction at minimum-segment 14 (**p_bonf = 0.047**, raw p = 0.0031, ×0.911 → ×0.845/week); and the **fortnight** test — which *contradicted* the turn last week at ×1.026 — now reads cases 1,159 → **867 (×0.748, z = −4.99, p = 6.2 × 10⁻⁷)** and deaths 564 → **426 (×0.755, z = −3.78, p = 1.6 × 10⁻⁴)**. The fallback-free **mirror-only** series (through 2026-09-21) is *steeper* still, 84.0 → **61.14**/day (×0.728). The **right-truncation defence is negative in the right direction**: the last three days of the terminal week average 59.0/day against 54.5 for the first four (ratio **1.083**) and the final day, 2026-09-26, is the week's **highest** at 78 — the right edge is up, not drooping. And **WHO's Disease Outbreak News N°618 (25 Sep 2026), built on its own onset-based line list, independently describes "a resurgence in early September followed by a decline over the most recent reporting days"** at national level, with Ituri declining from its mid-August peak and North Kivu declining from a mid-September peak.
>
> So `continued_trend` no longer means "an ill-determined drift". It means **a sustained decline of ≈ 12 %/week (×0.878, halving time 5.3 weeks) persists**, and the salient changes are now that the decline *stalls* (`plateau`), *steepens* (`peak_decline`), or *reverses* (`reacceleration`). Because `d_ref` is already steep, there is far more room above it than below it: **`plateau` is the modal change regime for cases at every horizon** (0.22 → 0.31), driven by the structural fact that steep EVD declines decelerate (long asymmetric tails) and by the **documented geographic expansion** — WHO DON 618 records **two new health zones** since 11 September (Bulu, Sud Ubangi; Dungu, Haut-Uélé), **renewed transmission in Tshopo** after a quiet period, and 48 of 63 affected health zones reporting in the preceding 21 days.
>
> **Deaths carry their change mass differently.** The case decline (−18.6 %/week over the fortnight, −27 %/week on the mirror-only last week) is *steeper* than the death decline (−10 %/week) and has **not yet propagated** through the 7–14-day case→death lag, so the reported death curve has further to fall mechanically: `peak_decline` is the modal death *change* regime at **+1 (0.28)** and **+2 (0.24)**, giving way to `plateau` at +3/+4. It is not filed higher because **the anchor day is itself a de-spike-flagged death batch** — 2026-09-26 reports **49** deaths against a ±5-day baseline of 20, the only de-spike event in either series since July — and because §3.10 shows the death read is the one that depends on that de-spiking, while every case estimator is identical on raw data. Last week's finding that the death drop was "substantially a recording artifact" has **weakened**: the deficit against the lagged case rate has narrowed from −20…−22 % to **−12.5 %** (7-day lag), the unresolved confirmed pool has **stopped growing** (2,072 → 2,094 → 2,079 → **2,090**, i.e. +18 in five days against +126/week a week ago) and recoveries have **recovered** (21.6 → 23.6 → **25.0**/day).
>
> **Filed:** cases `any_substantial_change` **0.49 → 0.59 → 0.62 → 0.63**; deaths **0.53 → 0.58 → 0.61 → 0.63**. `reacceleration` is cut hard from last week (cases 0.22–0.24 → **0.11–0.17**) but is not collapsed, because the outbreak is still gaining ground geographically, there is no licensed Bundibugyo vaccine, and no model anticipated the February-2019 DRC resurgence.
>
> **Artifact flags carried explicitly:** five of the last six rows (2026-09-22 … 09-26) are INSP fallback scrapes beyond the GitHub mirror; **sitrep N°131 of 2026-09-22 was re-issued on 2026-09-26** — the first new supersession since July and the first ever inside a terminal window; and the sitrep grid **changed layout on ~2026-09-23** (isolation occupancy halved 885 → 453 in one day, and the `recovered` tile began carrying values of 70, 56, 43 that are *exactly* the day's new-case counts). The case and death tiles survive that layout change intact and are internally self-consistent, but a wholesale upward revision remains the single largest downside risk to this read and is priced into every `peak_decline` figure.

---

## 1. Sources

### 1.1 Current-outbreak figures — repository only

Every current-outbreak number in this document and in the CSV traces to a file under `data/processed/`. No outbreak figure is taken from the web.

| item | file | provenance |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation | `data/processed/DRC_numerical_data_daily.csv` — **128 rows, 2026-05-14 → 2026-09-26** | INSP RDC national sitreps, mirrored via `INRB-UMIE/BDBV2026-Data`; per-day provenance in the metadata JSON |
| **DRC anchor (both metrics)** | same file, row **`2026-09-26`** (a Saturday) | **8,067** cumulative confirmed cases, **3,901** cumulative confirmed deaths |
| Supporting channels at their own endpoints | same file | recovered **1,951** and isolation **885** at `2026-09-22`; isolation **474** at `2026-09-25` (see §5 on the layout break). The anchor row carries **no** recovered or isolation value |
| GitHub-mirror channel (fully parsed, repair-free) | `DRC_numerical_data_daily_metadata.json`, `github.files[*]` | `latest_date` **2026-09-21** for cases (**7,773**), deaths (**3,759**), recovered (**1,935**) and isolation (**839**) — all four match the combined CSV exactly at that date. The mirror advanced 5 days this week (2026-09-16 → 2026-09-21). Suspect channels remain frozen: `under_investigation` 13,393 and `cumulative_suspected` 270 at 2026-08-04 (**53 days** stale at the anchor); `cumulative_suspected_deaths` 91 at 2026-07-11 (**77 days**) |
| INSP fallback scrape for the anchor row | same metadata, `insp_fallback` | date `2026-09-26`, sitrep **N°135**, `https://insp.cd/sitrep-n135-mve-bdbv-26-09-2026/` (PDF `https://insp.cd/wp-content/uploads/2026/09/SitRep_MVEBDB_135_26_09_2026.pdf`), `values: {cases: 8067, deaths: 3901}`; only **2** grid indicators found |
| INSP gap fallbacks 2026-09-22 … 09-25 | same metadata, `insp_gap_fallbacks` | N°131 (09-22, `https://insp.cd/sitrep-n131-mve-bdbv-22-09-2026/`) 7,820 / 3,779 / iso 885 / recov 1,951; N°132 (09-23) 7,890 / 3,799 / iso 453 / "recov" **70**; N°133 (09-24) 7,946 / 3,833 / iso 446 / "recov" **56**; N°134 (09-25) 7,989 / 3,852 / iso 474 / "recov" **43** |
| **New supersession** | `data/processed/outdated_INSP_reports.csv` | **4 entries now (was 3)**. Added `2026-09-26T00:19:34Z`: `2026-09-22_n131_INSP_report.pdf` (`https://insp.cd/sitrep-n131-mve-bdbv-22-09-2026-2/`) superseded by `2026-09-22_INSP_report.pdf`. The first supersession inside a terminal forecast window in this repository |
| Parser/mirror conflicts | same metadata, `github_parser_conflicts` | last two are 2026-09-13 and 2026-09-15, both the old `recovered` tile-fragment error ("7"); **github_retained**. **No conflict has ever been recorded on a case or death value in the terminal window** |

**Data-quality audit this run** (`turning_point_analysis_2026-09-29.py`):

- `monotone cases: OK`, `monotone deaths: OK`, `monotone recov: OK` — all three cumulative series strictly non-decreasing as filed. **Fourth consecutive repair-free run.**
- `deaths + recovered <= cases` — **no violations**.
- Rows missing a case or death value: **`2026-08-05`** (unchanged for eight weeks) and **`2026-09-16`** (deaths only; cases 7,475 present). Both are outside every window used for the current read except through the daily-grid reconstruction, which is used only for the GLM/Rt/change-point estimators, never for a weekly block figure.
- Calendar gaps > 1 day: last is `2026-07-27 → 2026-07-30`. **From 2026-08-06 to the anchor the series is gap-free daily — 52 consecutive days.**
- **Last week's pre-registered revision check resolved cleanly on the values.** The mirror advanced to 2026-09-21 and agrees with the CSV at that date on all four live channels. The 2026-09-17 and 2026-09-18 fallback values (7,541 / 7,614 and 3,639 / 3,676) were not revised and generated no conflict.
- **But a new supersession appeared** (2026-09-22, N°131) — see §5.

**De-spiking, and a right-edge event that matters.** Symmetric ±5-day median baseline, ×2 threshold, excess redistributed over the preceding 7 days.

- **Cases:** `despike_identical_since_2026_08_02 = True`. The last case de-spike event is **2026-07-22** (excess 294.8), nine weeks before the anchor. **No case figure or estimator anywhere below depends on de-spiking** — the sensitivity run in §3.10 reproduces every case fit, Rt and change-point identically on the raw series.
- **Deaths:** `despike_identical_since_2026_08_02 = **False**`. **The de-spiker fires on the anchor day itself**: 2026-09-26 reports **49** deaths against a ±5-day median baseline of **20**, after 33, 27, 20, 20, 34, 19. The excess of 29 is pushed back over the preceding seven days (+4.14/day). This is a **right-edge intervention** and it makes the daily-resolution death estimators look steeper than the raw data do. It is quantified in **§3.10** and priced in by adjustment **§6.3(f)**.

Nothing in the weekly block tables, the span arithmetic, `d_ref` or the week/fortnight tests is affected, because all of those are differences of dated **cumulative** values and never touch the reconstructed daily grid.

### 1.2 Non-actionable forecast context from the web (all accessed 2026-09-29, all published ≤ the cutoff)

None of these supplies a number used in the CSV; they are used to interpret the in-repo series and to set structural priors.

| source | date | what it contributes |
|---|---|---|
| **WHO Disease Outbreak News N°618, Bundibugyo virus disease — DRC.** https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618 | **25 Sep 2026** (data to 23 Sep) | **The key external corroboration.** National level: *"a resurgence in early September followed by a decline over the most recent reporting days"*. Ituri: gradual decline from a mid-August peak, "transmission remains at elevated levels". North Kivu: highest reported level in mid-September, **followed by a decline**. Haut-Uélé: sustained transmission below the late-August peak. **Tshopo: "renewed transmission activity following a period of low incidence".** Bas-Uélé sporadic; South Kivu nothing since 29 May. **63 health zones in 7 provinces affected; 48 health zones in 6 provinces reported cases in the preceding 21 days**; two NEW health zones since the 11 Sep DON (Bulu, Sud Ubangi; Dungu, Haut-Uélé). Contact tracing: **83.4 %** of contacts monitored in the preceding 24 h. Response hampered by *"conflict, insecurity, displacement, and limited access to basic services"*; substantial scale-up under way. Its cumulative figures (7,890 / 3,799 at 23 Sep) **match the repository series exactly at that date**, so there is no WHO-vs-INSP reconciliation to do. |
| **ECDC, Ebola disease outbreak in the DRC and Uganda.** https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda | updated **28 Sep 2026 17:05** | Reports **8,067 confirmed cases and 3,901 deaths as of 26 September**, with "+78 new confirmed cases and 49 deaths since the previous report" — **identical to the repository anchor and to its 2026-09-26 daily increments**, an independent confirmation that the anchor row is not a scrape error. Also states that *"data reported by DRC on confirmed cases and deaths are under continuous review and harmonisation"* — the explicit basis for the revision-risk discount in §6(c). Note its "rising" phrasing describes a one-day cumulative increment, not an incidence trend, and is **not** in conflict with WHO's decline statement. |
| **epiforecasts.io, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak" (v1 analysis).** https://epiforecasts.io/BVDOutbreakSize/v1/analysis | last updated **9 Sep 2026** (data to 6 Sep) | The one standing public real-time model of this outbreak: a discrete-time renewal process fitted jointly to several surveillance streams, estimating Rt (weekly random walk after mid-May), growth rate, doubling time, ascertainment fractions and reporting delays. **Too stale to inform the current turn** (its data end three weeks before the anchor), but it independently documents that *"the situation reports stopped publishing the daily new-suspected-case count on 6 August 2026"* — which is exactly why the repository's suspect channels are frozen at 2026-08-04. |
| **CDC, "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026", MMWR.** https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm | Jun 2026 | The published scenario analysis for this outbreak: 3-month projections conditioned on the fraction of cases successfully isolated (20 % isolation → 65 % chance of >20,000 cases in 3 months; 70 % isolation → ~1-in-20 chance of ≥10,000). Establishes that the trajectory is **isolation-fraction-driven**, i.e. that a genuine regime change of the size now observed is achievable by response intensity alone and does not require a vaccine. |
| **UN News / GlobalSecurity, "Ebola vaccine trial begins in DR Congo".** https://www.globalsecurity.org/security/library/news/2026/09/sec-260921-unnews01.htm ; WHO news item 20 Aug 2026 https://www.who.int/news/item/20-08-2026-who-and-africa-cdc-welcome-the-allocation-of-ebola-vaccines-to-the-democratic-republic-of-the-congo | **21 Sep 2026** / 20 Aug 2026 | **The one intervention question in the window.** An Ervebo trial opened in **Ituri on 21 September 2026** among frontline health workers and response personnel; WHO allocated **20,000 doses for the trial and 50,000 for the broader response**. Ervebo is *Zaire*-specific; Bundibugyo-specific candidates are only in phase 1 (CEPI/Moderna). Population-level assessment: this is a **weak additional downward force late in the window**, not a curve-bending intervention, and it **cannot explain the observed turn**, which begins at the 2026-09-02 change-point, three weeks before the trial opened. It is represented only through the downward jump hazard `P_DN`. |
| **MMWR, "Evidence for Declining Numbers of Ebola Cases — Montserrado County, Liberia, June–October 2014"** https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5779509/ and **"Evidence for a Decrease in Transmission of Ebola Virus — Lofa County"** https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5779501/ | 2014/2016 | The methodological precedent for **believing a decline when several independent channels agree**: Montserrado's post-peak decline showed as **73 %** (ETU admissions), **58 %** (laboratory positives) and **53 %** (body collection). Here the independent channels are the INSP confirmed-case series, the mirror-only series, WHO's onset-based line list, isolation occupancy and the death series — all falling. Also the empirical scale: post-peak monthly declines of **53–73 %** are attainable, which bounds how much `peak_decline` room exists above a curve already falling **41 %/month**. |
| **Chowell et al., generalized-growth / sub-exponential dynamics** https://www.sciencedirect.com/science/article/pii/S1755436516000037 ; **Chowell et al., overlapping sub-epidemics** https://pmc.ncbi.nlm.nih.gov/articles/PMC9258290/ | 2016 / 2022 | West African EVD was "a composition of local asynchronous outbreaks … each displaying sub-exponential growth". The mechanism behind `plateau`: an aggregate national curve made of asynchronous local sub-epidemics **decelerates rather than decaying cleanly**, and a plateau is followed by resurgence when new sub-epidemics are triggered. WHO DON 618's two new health zones and renewed Tshopo transmission are that mechanism operating now. |

**Carried forward from earlier runs in this repository (cited there, used unchanged):**

| parameter / method | value used | source |
|---|---|---|
| EVD serial ≈ generation interval, gamma | mean **15.3 d**, SD **9.3 d** → shape a = 2.707, rate b = 0.1769/d. Chosen because it is the standard EVD estimate and because every prior run in this repository uses it, so the Rt series is comparable across runs | WHO Ebola Response Team, NEJM 2014. https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 |
| R from growth rate r: `R = (1 + r/b)^a` | applied to every fit; the simple `exp(14r)` proxy is tabulated alongside | Wallinga & Lipsitch, Proc R Soc B 274:599–604 (2007). https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754 |
| Instantaneous Rt, renewal equation, Gamma(1, 5) prior, 14-day sliding window | reported as "Cori Rt"; lags genuine turns by construction | Cori et al., AJE 2013. https://mrc-ide.github.io/EpiEstim/articles/full_EpiEstim_vignette.html |
| Trend classification from P(R>1): Growing > 0.90; Likely growing 0.75–0.90; Not changing 0.25–0.75; Likely declining 0.10–0.25; **Declining < 0.10** | applied to the Cori posteriors in §3.5 | CDC, MMWR 2024;73(46). https://www.cdc.gov/mmwr/volumes/73/wr/mm7346a3.htm |
| **Suppression is ascertained 5–10× faster than resurgence** | **Pivotal this week.** A downward signal of a given age is worth far more than an upward one of the same age; it is why the +1 stickiness adjustment §6(a) is applied to `plateau` and `reacceleration` but **not** to `peak_decline` | Parag KV, Donnelly CA, PLoS Comput Biol 2022;18(4):e1010004. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1010004 |
| **Right-truncation makes recent data look like a decline** | last week's dominant confounder; this week **tested and negative** (§5) | Johnson KE et al., Wellcome Open Res 2026;10:614. https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/ ; Höhle & an der Heiden, Biometrics 2014. https://pubmed.ncbi.nlm.nih.gov/24930473/ |
| **Change-point detection delay/false-positive trade-off**: median **17 days** at a 0.8 threshold with 1 % false detection; **28 days** at 0.99 for 0.5 % | the 2026-09-02 change-point is **24 days** old at the anchor and **27** at `forecast_date`, past the 17-day median and reaching the 28-day threshold on **2026-09-30** | Johnson P, Pedersen JL, Sci Rep 2025;15:20545. https://doi.org/10.1038/s41598-025-01944-w |
| **The DRC EVD national curve is multimodal; models do not anticipate its resurgences** ("would also have failed to predict the February 2019 resurgence") | the reason `reacceleration` is cut but never collapsed | Roosa K et al., J R Soc Interface 2020;17:20200447. https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/ |
| **Risk-averse reproduction number** `E = ΣR_j²/ΣR_j` signals resurgence 2–12 days earlier than R; a national R understates resurgence hazard under zone heterogeneity | with 48 active health zones across 6 provinces, the national Rt of 0.783 is an average over a heterogeneous set | Parag, Thompson & Donnelly, PLoS Comput Biol 2023;19(7):e1011332. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011332 |
| **Turning points are intrinsically unpredictable** | the warrant for probabilities over regimes and for never driving `continued_trend` to a corner | Castro M et al., PNAS 2020;117(42):26190. https://arxiv.org/abs/2004.08842 |
| **EVD tails are long and asymmetric** (West Africa ~10 months to peak, cases for a further ~18 months) | the prior that a post-peak EVD curve decays slowly; sets the reversion level `μ` and is the structural basis for adjustment §6(e) | Frieden TR et al., NEJM 2016. https://www.nejm.org/doi/full/10.1056/NEJMsr1513109 |
| **Conflict events reverse an otherwise declining EVD trajectory** in DRC (2018–2020 Nord-Kivu) | with WHO DON 618 recording conflict, insecurity and displacement, this is the empirical basis for `P_UP` | Wells CR et al., PNAS 2019. https://www.pnas.org/doi/10.1073/pnas.1913980116 |
| DRC EVD mature-phase Rt fluctuated **around 0.9**; reporting delay biases the newest Rt downward | the `μ` attractor for the oscillation branch (Rt 0.9 → −0.047 log/week, essentially the observed 8-week mean of −0.041) | *Assessing reporting delays and the effective reproduction number …*, Epidemics 26:128–133. https://www.sciencedirect.com/science/article/pii/S175543651830166X |
| Awareness-driven behaviour change produces plateaus, shoulders and lag-driven oscillations | the structural justification for an AR(1) growth state | Weitz JS et al., PNAS 2020. https://www.pnas.org/doi/10.1073/pnas.2009911117 |
| Rt varies substantially **between health zones** inside one DRC EVD epidemic | the "national aggregation hides geography" caveat | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6807257/ |
| Onset-to-outcome in EVD ≈ 7.5 d; case→death notification lag ~2–3 d | the 1–3-week case→death regime lag in the coupled simulation | https://pmc.ncbi.nlm.nih.gov/articles/PMC4707560/ |
| **No licensed BDBV vaccine**; Ervebo is *Zaire*-specific | no engineered truncation lever → longer shoulders, no ring-vaccination brake on a rebound | https://cepi.net/bundibugyo-virus-what-it-and-what-it-not |
| Nuisance background changes masquerade as epidemic change points | why the change-point search is confined to a clean window and Bonferroni-corrected | Juodakis & Marsland, Statistical Papers 2022. https://pmc.ncbi.nlm.nih.gov/articles/PMC8977442/ |
| Change-point detection on surveillance trends | binary segmentation on log de-spiked daily incidence, minimum segment 8/11/14 d, RSS + F-test | Eales et al. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7616874/ |

---

## 2. Framing

### 2.1 Anchor and horizons

Both DRC metrics carry a value on the same terminal date, so a single anchor is used.

| country | metric | `anchor_date` | anchor value |
|---|---|---|---|
| DRC | cases | **2026-09-26** | **8,067** cumulative confirmed cases |
| DRC | deaths | **2026-09-26** | **3,901** cumulative confirmed deaths |

Naive cumulative CFR at the anchor: 3,901 / 8,067 = **48.36 %** (WHO DON 618 quotes 48.1 % at 23 Sep; the repository gives 3,799/7,890 = 48.15 % at the same date — agreement to two decimal places).

`forecast_date` 2026-09-29 is a **Tuesday**; the week-ending day is **Sunday** (the newest Sunday row in the series is 2026-09-20, and every prior forecast in this repository uses Sunday). The first four Sundays **strictly after** `forecast_date` are:

| horizon | `horizon_date` | weekday | `days_from_anchor` |
|---|---|---|---|
| +1 | 2026-10-04 | Sunday | **8** |
| +2 | 2026-10-11 | Sunday | **15** |
| +3 | 2026-10-18 | Sunday | **22** |
| +4 | 2026-10-25 | Sunday | **29** |

Each horizon is a **point-in-time snapshot**: the regime at `horizon_date` compared with the current (anchor) trajectory. Paths that fall then bounce back, or rise then fall back, net to `plateau` or `continued_trend`. **No monotonicity is imposed across +1 → +4.** This run's `continued_trend` happens to fall monotonically and `plateau` to rise monotonically; `peak_decline` for cases is flat (0.16, 0.16, 0.16, 0.15) and for deaths **falls** (0.28 → 0.17) while its `plateau` rises — these are outcomes of the model, not constraints.

### 2.2 What the four regimes mean when the curve is already declining

This is the crucial framing change from the runs of July and August, and it must be read before any number below.

The current regime for **both** metrics is a **decline**. Therefore:

- **`continued_trend`** = *the established decline keeps running at about its present pace.* For cases that is a weekly factor within ±0.09 log of `d_ref` = −0.1296, i.e. **×0.803 to ×0.961 per week** ("still falling between 4 % and 20 % a week"). For deaths the band around `d_ref` = −0.1034 is **×0.824 to ×0.987**.
- **`plateau`** = *the decline stalls; incidence has levelled off relative to now.* On a falling curve this is an **upward** deviation from the continuation path that stops short of renewed growth. It is also where bounded transient corrections land — a one-week bump that reverts, or a bounded death-recording catch-up — because both net to "about where we are".
- **`peak_decline`** = *a clear, sustained steepening of the descent beyond the present pace* (cases: faster than ×0.803/week, ≈ −20 %/week or steeper). The peak itself is already behind the curve — the trailing-7 maximum was 93.0/day for the week ending 2026-08-15 — so "peak followed by sustained decline" describes the **present** state and is filed under `continued_trend`; `peak_decline` is reserved for a further substantial downward break.
- **`reacceleration`** = *incidence turns back up*: the reported curve is growing again at ≥ +6 %/week at the horizon endpoint **and** that is a substantial upward change against `d_ref`. No requirement is placed on the level — on a falling curve a genuine turn-up can occur well below today's level, and the task's wording is "growth rises markedly … renewed sustained transmission".

**Operationally** (`classify()` in `turning_point_forecast_2026-09-29.py`), for a simulated path the reported weekly log-growth in the week ending at horizon *k* is `g_k`, and `S_k = g_k − d_ref`:

```
S_k < −THETA                                  -> peak_decline
|S_k| <= THETA                                -> continued_trend
S_k >  THETA  and  g_k > THETA_GROWTH         -> reacceleration
S_k >  THETA  otherwise                       -> plateau
```

with `THETA = 0.09` and `THETA_GROWTH = 0.06`. Both are **definitional dials**, declared as named parameters and swept in §6.4. The regime is read from the **single reported week** ending at the horizon, identically at all four horizons (see §6.4 for why, and for what a 2-week smoother does instead).

### 2.3 How the reference trajectory has moved

`d_ref` — the robust weekly log-growth of the reported curve, the median of seven views (the 1-, 2-, 3- and 4-week backward spans and the log-linear slopes through the last 3, 4 and 5 trailing-7 block levels), a Theil–Sen-like summary used unchanged in every prior run:

| run | DRC cases `d_ref` | DRC deaths `d_ref` | what `continued_trend` meant |
|---|---|---|---|
| 2026-08-25 | ≈ ×0.96/week | ≈ ×0.96/week | "the crest holds" |
| 2026-09-01 | ×0.913/week | ×0.876/week | "the post-peak decline grinds on" |
| 2026-09-08 | ×0.995/week | — | "flat shoulder" |
| 2026-09-15 | ×1.021/week | ×0.982/week | "mild renewed growth" |
| 2026-09-22 | ×0.950/week | ×0.937/week | "a mild decline persists" |
| **2026-09-29** | **×0.8784/week** | **×0.9018/week** | **"a sustained ~12 %/week decline persists"** |

This week's move is the largest single step the reference has made, and — unlike the last four — it is **not** inside the noise: §3.4–§3.7 show four independent instruments crossing conventional significance simultaneously.

---

## 3. DRC — evidence and arithmetic

### 3.1 What the 2026-09-22 run predicted, and how it resolved

The prior filed, for `horizon_date` **2026-09-27** (its +1), cases `continued_trend` **0.45**, `plateau` 0.10, `peak_decline` **0.23**, `reacceleration` 0.22; deaths `continued_trend` 0.50, `plateau` 0.12, `peak_decline` 0.16, `reacceleration` 0.22.

**Resolution.** The week ending 2026-09-27 is not complete in the repository (the series ends 2026-09-26), but the eight days from its anchor are decisive. Its anchor week ran at **71.57 cases/day**; the trailing-7 week ending 2026-09-26 runs at **56.43/day** — a ratio of **×0.788 over eight days = ×0.816/week**, against the prior's reference `d_ref` of ×0.950/week. The deviation is **−0.15 log/week**, far outside any reasonable ±0.09–0.10 band. **The prior's +1 resolved as `peak_decline`, to which it assigned 0.23 — its modal call (`continued_trend`, 0.45) was wrong.** For deaths: 34.14 → **28.86**/day = ×0.845 over eight days = ×0.864/week against a reference of ×0.937 — a deviation of −0.081, right at the boundary, so the death +1 resolved as `continued_trend`-to-`peak_decline` borderline, and the prior's 0.50/0.16 split was closer.

Its eight pre-registered indicators:

| # | pre-registered item | outcome |
|---|---|---|
| 1 | "The Sunday block ending 2026-09-27. ≤ **66/day (≤ 462/week)** … would push `peak_decline` above 0.35; ≥ 80/day restores the shoulder." | **Effectively fired, downward.** The completed Sunday block ending **2026-09-20 was 475 (67.86/day, ×0.830)** — just above the trigger; the following six days (09-21 … 09-26) run at **55.67/day**, well below it, against **69.0/day** over the same six weekdays a week earlier (**×0.807** like-for-like). |
| 2 | "Whether the mirror catches up to 09-17/09-18 and confirms 7,541 / 7,614 and 3,639 / 3,676." | **Resolved, clean on values.** The mirror advanced to **2026-09-21** and matches the CSV exactly (7,773 / 3,759 / 1,935 / 839). No conflict, no downward revision. **But** a new supersession of the **2026-09-22** sitrep appeared on 2026-09-26. |
| 3 | "Case Rt: a second consecutive reading below 1 with P(R>1) < 0.10 (class *Declining*) is the slow confirmatory signal." | **FIRED.** 2026-09-19: Rt **0.948**, P(R>1) = **0.039**, *Declining*. 2026-09-26: Rt **0.783**, P(R>1) = **0.000**, *Declining*. Two consecutive *Declining* readings. |
| 4 | "If the 21-day Poisson-GLM interval falls entirely below 1 next week, the decline promotes from 'suggestive' to 'established'." | **FIRED.** 21 d ×0.947 [0.876, 1.024] → **×0.842 [0.767, 0.924]**, entirely below 1 — and so are the **28-day** (×0.899 [0.845, 0.956]) and **35-day** (×0.943 [0.901, 0.987]) fits. |
| 5 | "Occupancy falling back toward ~820 *with* yield recovering above ~0.095 means the drop was real; occupancy above ~900 with yield below ~0.085 means a backlog is building." | **The 'drop was real' branch, with a caveat.** 7-day-mean occupancy **912.8 → 619.4**; yield per occupied bed **0.0739 → 0.0911** (just under the 0.095 trigger). But the fall is a single-day step (885 → 453 on 2026-09-23) coinciding with a sitrep layout change — see §5. |
| 6 | "If deaths rebound toward ~42/day with incremental deaths/case above 0.55 the death drop was recording; if deaths keep falling *with* the pool shrinking below ~2,000 the decline is genuine." | **Split, leaning genuine.** Deaths kept falling to **28.86/day**; incremental deaths/case rose **0.475 → 0.511** (still below 0.55); the pool did **not** fall below 2,000 but **stopped growing**: 2,072 → 2,094 (09-19) → 2,079 (09-21) → **2,090** (09-22), i.e. **+18 in five days** against +126/week a week earlier. |
| 7 | "Reactivation of the suspect channels." | **Did not happen.** `under_investigation` still frozen at 13,393 (2026-08-04), now **53 days** stale. epiforecasts.io independently confirms the publisher stopped printing that count on 6 Aug 2026. |
| 8 | Uganda items | Out of scope this run. |

**Verdict.** The prior's *direction* was right (it made `peak_decline` its largest change probability and moved the reference down) but its *conviction* was too low: it hedged a genuine, confirmable regime change into a 0.45 modal `continued_trend`, and it put 0.22 on `reacceleration` for an outbreak whose Rt was already below 1. **The lesson carried into this run is to let a confirmed, multiply-corroborated turn move the numbers**, and specifically to cut `reacceleration`. The counter-lesson — that this repository has twice mistaken a one-week move for a regime — is respected by keeping 40 % of the simulation weight on a no-regime "oscillation" hypothesis (§6.1) and by never driving any probability to a corner.

### 3.2 The reconstruction-free weekly block series

Every figure here is a **difference of two dated cumulative values** — no interpolation, no reconstruction, no tile repair.

**Trailing-7 blocks anchored on 2026-09-26 (a Saturday):**

| week ending | cum. cases | Δ | cases/day | × prev | cum. deaths | Δ | deaths/day | × prev |
|---|---|---|---|---|---|---|---|---|
| 2026-08-01 | 3,748 | 548 | 78.29 | — | 1,657 | 252 | 36.00 | — |
| 2026-08-08 | 4,294 | 546 | 78.00 | ×0.996 | 1,960 | 303 | 43.29 | ×1.202 |
| 2026-08-15 | 4,945 | 651 | **93.00** | ×1.192 | 2,325 | 365 | **52.14** | ×1.205 |
| 2026-08-22 | 5,514 | 569 | 81.29 | ×0.874 | 2,642 | 317 | 45.29 | ×0.868 |
| 2026-08-29 | 6,041 | 527 | 75.29 | ×0.926 | 2,911 | 269 | 38.43 | ×0.849 |
| 2026-09-05 | 6,604 | 563 | 80.43 | ×1.068 | 3,175 | 264 | 37.71 | ×0.981 |
| 2026-09-12 | 7,200 | 596 | 85.14 | ×1.059 | 3,475 | 300 | 42.86 | ×1.136 |
| 2026-09-19 | 7,672 | 472 | 67.43 | **×0.792** | 3,699 | 224 | 32.00 | **×0.747** |
| **2026-09-26 (anchor)** | **8,067** | **395** | **56.43** | **×0.837** | **3,901** | **202** | **28.86** | **×0.902** |

The trailing-7 peak is **93.00 cases/day** and **52.14 deaths/day**, both for the week ending **2026-08-15**. The anchor week is **39 % below** the case peak and **45 % below** the death peak.

**Sunday-aligned weekly totals** (phase-stable; identical de-spiked and raw from 2026-08-02):

| week ending | cases | × prev | deaths | × prev |
|---|---|---|---|---|
| 2026-08-02 | 540 | — | 270 | — |
| 2026-08-09 | 579 | ×1.072 | 304 | ×1.126 |
| 2026-08-16 | 640 | ×1.105 | 367 | ×1.207 |
| 2026-08-23 | 563 | ×0.880 | 302 | ×0.823 |
| 2026-08-30 | 516 | ×0.917 | 270 | ×0.894 |
| 2026-09-06 | 586 | ×1.136 | 276 | ×1.022 |
| 2026-09-13 | 572 | ×0.976 | 284 | ×1.029 |
| **2026-09-20 (last complete)** | **475** | **×0.830** | **222** | **×0.782** |

**This is the sentence last week could not write.** The last *complete*, phase-stable Sunday week fell **17.0 %** for cases and **21.8 %** for deaths. Last week the equivalent line read ×0.976 and ×1.029 — flat and slightly *up* — and the entire downturn sat in five incomplete days. It no longer does.

**Partial current week, like-for-like (2026-09-21 … 09-26, six days, Mon–Sat):** cases **55.67/day** against **69.00/day** over the same six weekdays one week earlier → **×0.807**. Deaths **28.17/day** against **31.50/day** → **×0.894**. Daily case increments over the terminal seven days: **61, 40, 47, 70, 56, 43, 78**. Daily death increments: **33, 27, 20, 20, 34, 19, 49**.

**Span arithmetic (cases).** 1 week ×0.837. 2 weeks 56.43/85.14 = ×0.663 → **×0.814/week**. 3 weeks 56.43/80.43 = ×0.702 → ×0.889/week. 4 weeks 56.43/75.29 = ×0.750 → ×0.931/week. **All four spans are now negative** — last week the three-week span was still positive (×1.009).

**Span arithmetic (deaths).** 1 week ×0.902; 2 weeks ×0.821/week; 3 weeks ×0.915/week; 4 weeks ×0.931/week. All negative; the one-week value is the *shallowest*, the mirror image of last week.

### 3.3 The robust reference `d_ref`

Seven views of the weekly log-growth, median taken (unchanged estimator):

| metric | views (log-growth per week) | **median `d_ref`** | spread `s_d` |
|---|---|---|---|
| cases | 1 w −0.1781, 2 w −0.2057, 3 w −0.1181, 4 w −0.0721, 3-block −0.2057, 4-block −0.1296, 5-block −0.0753 | **−0.1296 (×0.8784)** | 0.0570 |
| deaths | 1 w −0.1034, 2 w −0.1978, 3 w −0.0892, 4 w −0.0716, 3-block −0.1978, 4-block −0.1095, 5-block −0.0737 | **−0.1034 (×0.9018)** | 0.0546 |

So: **cases declining 12.2 %/week** — `d_ref` = −0.1296 log/week is r = −0.01851/day, giving **R_WL = (1 + r/b)^a = 0.741** and `exp(14r)` = 0.771, halving time ln 0.5 / ln 0.8784 = **5.3 weeks** — and **deaths declining 9.8 %/week** (r = −0.01477/day, R_WL = 0.789, halving time **6.7 weeks**). **All seven case views and all seven death views are negative** — the first run in which that is true for both metrics. Last week five of seven case views were negative and two positive.

Two honest caveats that shape §6:

1. **The case `d_ref` is shallower than the recent data.** The 1-week and 2-week views (−0.178, −0.206) are steeper than the median (−0.130) because the 4-week and 5-block views still reach back into the flat shoulder of late August. Using the median is conservative — it makes `continued_trend` a shallower decline and therefore makes `plateau` *harder* and `peak_decline` *easier* to reach than the steepest reading would.
2. **The death `d_ref` is the *shallowest* of its seven views.** The median lands on the 1-week span (−0.1034) while the 2-week span and 3-block slope both say −0.1978. Anchoring `continued_trend` on the shallowest view mechanically inflates the death `peak_decline` probability. This is corrected explicitly by adjustment §6(d), sized from the alternative-`d_ref` sweep.

**Weekly growth autocorrelation — last week's central diagnostic has evaporated.** The eight weekly log-growths for cases are +(−0.0037, 0.1759, −0.1346, −0.0767, 0.0661, 0.0570, −0.2333, −0.1781), sd **0.139**, lag-1 autocorrelation **r₁ = +0.039**. For deaths: (0.1843, 0.1862, −0.1410, −0.1642, −0.0188, 0.1278, −0.2921, −0.1034), sd **0.178**, **r₁ = +0.070**. A week ago these were **−0.274** and **−0.213**, and that negative autocorrelation — "after a down week, the modal outcome is a partial bounce" — was the main quantitative argument for last week's large `plateau` mass. **Two consecutive down weeks have destroyed it.** With n = 8 and se ≈ 0.35 neither estimate is significant, but the sign has flipped and the run of alternating weeks has broken. `plateau` remains the largest case change regime in this run, but it is now justified **structurally** (a steep decline decelerates; asynchronous sub-epidemics in newly affected zones arrest an aggregate decline) rather than **empirically** (oscillation). That is a real change in the argument and it is why the adjustment that delivers it, §6(e), is horizon-growing and zero at +1.

### 3.4 The estimator ladder

Log-linear fits on de-spiked daily incidence, windows ending at the anchor; Poisson GLM by IRLS with quasi-Poisson dispersion φ, 95 % intervals from the dispersion-inflated covariance. OLS-on-logs shown for comparison.

**Cases:**

| window | Poisson-GLM weekly factor [95 %] | φ | R_WL | exp(14r) | OLS weekly |
|---|---|---|---|---|---|
| 7 d | ×1.340 [0.692, 2.594] | 3.64 | 1.776 | 1.796 | ×1.303 |
| 10 d | ×0.946 [0.667, 1.341] | 3.17 | 0.882 | 0.894 | ×0.926 |
| 14 d | ×0.894 [0.735, 1.088] | 2.86 | 0.774 | 0.800 | ×0.885 |
| **21 d** | **×0.842 [0.767, 0.924]** | 2.43 | 0.667 | 0.709 | ×0.835 |
| **28 d** | **×0.899 [0.845, 0.956]** | 2.64 | 0.784 | 0.808 | ×0.891 |
| **35 d** | **×0.943 [0.901, 0.987]** | 2.83 | 0.877 | 0.889 | ×0.935 |

**Deaths:**

| window | Poisson-GLM weekly factor [95 %] | φ | R_WL | exp(14r) | OLS weekly |
|---|---|---|---|---|---|
| 7 d | ×0.622 [0.337, 1.150] | 1.57 | 0.271 | 0.387 | ×0.608 |
| 10 d | ×0.762 [0.556, 1.046] | 1.27 | 0.512 | 0.581 | ×0.741 |
| **14 d** | **×0.833 [0.706, 0.983]** | 0.91 | 0.650 | 0.694 | ×0.813 |
| **21 d** | **×0.804 [0.738, 0.875]** | 0.73 | 0.591 | 0.646 | ×0.797 |
| **28 d** | **×0.888 [0.831, 0.948]** | 1.46 | 0.760 | 0.788 | ×0.885 |
| **35 d** | **×0.929 [0.886, 0.974]** | 1.53 | 0.847 | 0.863 | ×0.923 |

(Death fits are on the **de-spiked** series, i.e. with the 2026-09-26 batch of 49 removed to a baseline of 20; §3.10 gives the raw-series versions, which are materially weaker for deaths and identical for cases.)

**Reading.** *Every* window from 14 days out is below 1 for both metrics, and **three case windows and four death windows have intervals entirely below 1** (on the raw death series, three: the 14-day death fit loses significance, §3.10). Last week only a single case window (10 d) was significant and the 28-day fit was still **above** 1 at ×1.017 — it is now ×0.899 with an interval that excludes 1. The 7-day case fit (×1.340) is the one contrary reading and it is pure noise: φ = 3.64 on seven points whose last value (78 on 2026-09-26) is the week's maximum; its interval spans 0.69–2.59 and carries no information.

**Generation-interval justification.** Both `R_WL` and `exp(14r)` are tabulated. `R_WL = (1 + r/b)^a` uses the gamma EVD generation interval with mean 15.3 d and SD 9.3 d (WHO Ebola Response Team 2014), which is the standard EVD estimate and is used unchanged in every prior run in this repository so the Rt series stays comparable. The simpler `exp(14r)` proxy — a fixed 14-day generation time — is shown alongside and differs by at most 0.06 over the whole ladder, so no conclusion below depends on the choice.

### 3.5 Cori Rt — the lagging instrument now agrees

Renewal-equation Rt, Gamma(1, 5) prior, 14-day sliding window, same gamma GI:

| date | cases Rt [95 %] | P(R>1) | CDC class | deaths Rt [95 %] | P(R>1) | class |
|---|---|---|---|---|---|---|
| 2026-08-22 | 1.051 [0.993, 1.111] | 0.958 | Growing | 1.109 [1.027, 1.193] | 0.996 | Growing |
| 2026-08-29 | 0.924 [0.870, 0.979] | 0.004 | Declining | 0.918 [0.845, 0.994] | 0.017 | Declining |
| 2026-09-05 | 0.937 [0.883, 0.994] | 0.015 | Declining | 0.851 [0.780, 0.925] | 0.000 | Declining |
| 2026-09-12 | 1.029 [0.971, 1.089] | 0.833 | Likely growing | 0.950 [0.873, 1.030] | 0.107 | Likely declining |
| 2026-09-19 | 0.948 [0.892, 1.006] | 0.039 | **Declining** | 0.922 [0.845, 1.002] | 0.027 | **Declining** |
| **2026-09-26** | **0.783 [0.732, 0.836]** | **0.000** | **Declining** | **0.774 [0.702, 0.849]** | **0.000** | **Declining** |

Last week this document argued that "an instrument that alternates class every two readings is describing noise around R ≈ 1". That argument no longer applies: **0.783 is the lowest reading of the entire series, its 95 % interval is nowhere near 1, and it does not overlap the 2026-09-12 interval [0.971, 1.089] at all.** Two corrections pull in opposite directions and are both noted: reporting delay biases the newest Rt **downward** (Epidemics 26:128–133), so 0.783 is a floor rather than a point; while Parag et al. (2023) show a national R **understates** resurgence hazard under health-zone heterogeneity — with 48 active health zones across 6 provinces (WHO DON 618), 0.783 is an average over a set that certainly contains zones above 1. Tshopo's "renewed transmission activity" is one of them.

### 3.6 Change-point search — the downward break now survives correction

Binary segmentation on log de-spiked daily incidence, clean window 2026-08-15 → anchor (42 points), minimum segments 8, 11 and 14 days, Bonferroni-corrected over the number of splits tested:

| metric | minseg | change-point | weekly factor pre → post | F | raw p | Bonferroni p |
|---|---|---|---|---|---|---|
| cases | 8 | **2026-09-02** | ×0.911 → **×0.845** | 6.70 | 0.0031 | 0.085 (27 splits) |
| cases | 11 | **2026-09-02** | ×0.911 → **×0.845** | 6.70 | 0.0031 | 0.066 (21 splits) |
| cases | 14 | **2026-09-02** | ×0.911 → **×0.845** | 6.70 | 0.0031 | **0.047** (15 splits) |
| deaths | 8 | **2026-09-05** | ×0.879 → **×0.807** | 7.06 | 0.0024 | 0.065 (27 splits) |
| deaths | 11 | **2026-09-05** | ×0.879 → **×0.807** | 7.06 | 0.0024 | 0.051 (21 splits) |
| deaths | 14 | **2026-09-05** | ×0.879 → **×0.807** | 7.06 | 0.0024 | **0.036** (15 splits) |

**This is the first change-point in the history of this forecast series to survive Bonferroni correction.** The same date, 2026-09-02, was located last week with raw p = 0.0395 and Bonferroni 0.59–1.00; one more week of data has taken the raw p to **0.0031** and the corrected p at minseg 14 to **0.047**. The date is stable across all three minimum segment lengths for both metrics. Forcing the split one week later, at 2026-09-12, gives ×0.989 → **×0.850**/week for cases and ×0.946 → **×0.810** for deaths — the break is real wherever in that fortnight it is placed.

**Robustness to the right-edge de-spike (§3.10).** On the **raw** daily series the **case** change-point is *identical* — 2026-09-02, ×0.911 → ×0.845, raw p 0.0031, Bonferroni 0.047–0.085. The **death** change-point is **not**: it moves to 2026-09-04 with ×0.864 → ×0.832, raw p 0.0332 and Bonferroni **0.498–0.897**, i.e. not significant. **The Bonferroni-significant break is a case-series result; the death break is suggestive only.** Every statement below about "the change-point" refers to the case series.

**Detection-delay context.** Johnson & Pedersen (2025) put the median detection delay at **17 days** for a 0.8 posterior threshold with 1 % false detections, and **28 days** at 0.99 for 0.5 %. The 2026-09-02 case change-point is **24 days** old at the anchor and **27** at `forecast_date`; it reaches the 28-day / 0.5 % mark on **2026-09-30**, the day after this forecast is issued. Last week's 2026-08-22 change-point reached that mark and **failed** it, collapsing from ×1.112 to ×1.019/week. This one is on course to pass. That asymmetry — one candidate break failed its confirmation test, the next is passing — is the strongest single reason to file with more conviction this week than last.

### 3.7 Terminal significance tests

Overdispersed two-sample tests on weekly block totals, with φ estimated from daily residuals about a rolling 7-day mean over the last 28 days:

| metric | φ | week-over-week | fortnight-over-fortnight |
|---|---|---|---|
| cases | 1.69 | 472 → **395** (×0.837), z = **−2.01**, **p = 0.044** | 1,159 → **867** (×0.748), z = **−4.99**, **p = 6.2 × 10⁻⁷** |
| deaths | 1.35 | 224 → **202** (×0.902), z = −0.92, p = 0.359 | 564 → **426** (×0.755), z = **−3.78**, **p = 1.6 × 10⁻⁴** |

**The fortnight test is the calibration fact of this run, and it has reversed sign.** A week ago it read cases 1,064 → 1,092 (**×1.026**, p = 0.75) and deaths 528 → 542 (**×1.027**, p = 0.79), and this document used that to argue the one-week drop was a redistribution *inside* the fortnight. The same test now reads **×0.748** and **×0.755** at p < 10⁻³. Whatever the one-week noise, **the last fourteen days are 25 % below the fourteen before them for both metrics**, and that is not a redistribution.

**Run test.** Both metrics now show a **terminal run of 2 falling weeks** (5 of 8 weeks falling overall). Under a coin-flip null a run of 2 has p = 0.25 — weak on its own, which is why the read rests on the conjunction of the Rt fall, the significant fit ladder, the corrected change-point and the fortnight test, not on the run.

### 3.8 Robustness of the case drop

| test | result |
|---|---|
| **Leave-one-out** | Dropping any single day from the terminal week leaves **52.83–59.17** cases/day, **every value below the prior week's 67.43**. |
| **Drop the two lowest days** (40 on 09-21, 43 on 09-25) | **62.40**/day, ×**0.925** on the prior week. Even in the most favourable reconstruction the week is down 7.5 %; and because the *fortnight* comparison is the binding one (p = 6 × 10⁻⁷), this does not rescue a flat reading. |
| **Within-week droop** (the right-truncation signature) | **Negative, and in the helpful direction.** Last three days **59.0**/day vs first four **54.5**/day, ratio **1.083**. The final day, 2026-09-26, is the **week's maximum (78)**. Right-truncation would produce the opposite pattern. For deaths the ratio is 0.930, a mild droop, and the final day (49) is again the week's maximum. |
| **Mirror-only recomputation** (fallback-free, through 2026-09-21) | The fall is **steeper** without the fallback rows: cases 75.71 → 81.57 → 84.00 → **61.14**/day (×0.728 on the last week; ×0.866/week over two). Deaths 41.71 → 37.14 → 39.71 → **30.57** (×0.770). Mirror-only fortnight: cases 1,101 → **1,016** (×0.923), deaths 552 → **492** (×0.891) — **both down**, where last week the mirror-only case fortnight was ×1.077 **up**. |
| **Day-of-week composition** | Both the terminal block and its comparison block contain all seven weekdays. Day-of-week means over the last 28 days relative to the 28-day mean: Mon 0.981, Tue 0.885, Wed 1.147, Thu 1.023, Fri 1.012, Sat 1.054, Sun 0.898 — a ±15 % pattern that cancels inside any 7-day block. Cannot drive the read. |
| **De-spike mis-specification** | Only event is 2026-07-22, nine weeks out; de-spiked and raw are identical from 2026-08-02. Cannot drive the read. |
| **Internal sitrep cross-check** | On 2026-09-23, 09-24 and 09-25 the parser pulled **70, 56, 43** into the `recovered` slot. Those are *exactly* the day's cumulative case increments (7,890−7,820 = 70; 7,946−7,890 = 56; 7,989−7,946 = 43). Three consecutive exact matches means the parser was reading the sitrep's own **"new confirmed cases today"** tile. **The daily case increments are therefore internally corroborated by a second field in the same document** — a check this series has never had before. |

### 3.9 Deaths — the recording-artifact reading has weakened

Counterfactual: hold deaths-per-case at the mean of the preceding four trailing-7 blocks (**0.4893**) and let only the lagged case rate move.

| lag | lagged cases/day | implied deaths/day | observed | deficit | % |
|---|---|---|---|---|---|
| 7 d | 67.43 | 32.99 | **28.86** | −4.14 | **−12.5 %** |
| 10 d | 76.14 | 37.26 | 28.86 | −8.40 | −22.5 % |
| 14 d | 85.14 | 41.66 | 28.86 | −12.81 | −30.7 % |

A week ago the same table read **−20 % to −22 %** and this document concluded the reported death drop was "substantially a recording artifact". **That conclusion has weakened at the short lag and become mechanically expected at the long one.** At a 7-day lag — the lag most consistent with EVD onset-to-outcome ≈ 7.5 d plus 2–3 d notification — the deficit has **halved to −12.5 %**. The −22.5 % and −30.7 % figures at 10 and 14 days are largely an artifact of the *case* curve falling so fast: comparing today's deaths against case counts from two weeks ago, when incidence was 51 % higher, necessarily produces a large "deficit" during a steep decline. Three corroborating channels agree the pipeline is **not** falling further behind:

- **Unresolved confirmed pool** (cases − deaths − recovered): 2,072 (09-15, last week's figure) → 2,094 (09-19) → 2,079 (09-21) → **2,090** (09-22). **+18 in the five days to 09-22**, against +126/week a week ago. It has stopped growing.
- **Outcomes / cases**: 0.7230 (09-15) → 0.7271 → 0.7325 → **0.7327** (09-22). Rising, not falling.
- **Recoveries**: 23.57/day (week to 09-15) → **25.00**/day (week to 09-22), up from the 21.6/day trough flagged last week. Recoveries recovering while deaths keep falling is the *genuine-mortality-decline* reading, not the recording reading.
- **Incremental deaths/case**: 0.475 (week to 09-19) → **0.511** (week to 09-26), moving back toward the historical 0.489 rather than away from it.

**The counter-evidence: the anchor day is itself a batch.** 2026-09-26 reports **49** deaths after 33, 27, 20, 20, 34, 19 — 2.45× the ±5-day median baseline of 20, and the only de-spike event in either series since 2026-07-22 (§1.1). A large right-edge death day after a run of small ones is the classic **death-backfill** signature. It cuts two ways and **both point away from a steepening death decline**: if 49 is a recording batch, further batches would flatten the reported death curve toward `plateau`; if 49 is genuine, the underlying death decline is shallower than the de-spiked daily estimators say. Either way it is the single best argument against filing death `peak_decline` as high as the raw simulation does, and it is why adjustment §6.3(f) exists.

**Conclusion.** A bounded death-recording catch-up remains possible and is modelled (`CATCHUP_P = 0.40`, magnitude `U(0, 0.12)` in log level, decaying 0.45/0.30/0.17/0.08 across +1..+4), but it is **smaller than last week's** and it is no longer the dominant reading of the death series. The dominant reading is that **deaths are genuinely declining and have further to fall**, because the case decline that drives them is steeper and has not yet propagated.

### 3.10 De-spike sensitivity — the death read is the fragile one

Because the de-spiker fires on the anchor day for deaths (§1.1), every daily-resolution estimator was recomputed on the **raw** series (`DESPIKE_SENS=1 python3 reasoning/code/turning_point_analysis_2026-09-29.py`):

| estimator | cases, de-spiked | cases, **raw** | deaths, de-spiked | deaths, **raw** |
|---|---|---|---|---|
| 14-day fit | ×0.894 [0.735, 1.088] | **identical** | ×0.833 [0.706, **0.983**] | **×0.937 [0.725, 1.212]** — not significant |
| 21-day fit | ×0.842 [0.767, 0.924] | **identical** | ×0.804 [0.738, 0.875] | ×0.829 [0.737, 0.932] |
| 28-day fit | ×0.899 [0.845, 0.956] | **identical** | ×0.888 [0.831, 0.948] | ×0.899 [0.830, 0.974] |
| 35-day fit | ×0.943 [0.901, 0.987] | **identical** | ×0.929 [0.886, 0.974] | ×0.935 [0.885, 0.987] |
| Rt at anchor | 0.783 [0.732, 0.836], P(R>1) = 0.000 | **0.783 [0.732, 0.836], 0.000** | 0.774 [0.702, 0.849], 0.000 | **0.777 [0.705, 0.852], 0.000** |
| change-point | 2026-09-02, ×0.911 → ×0.845, p_bonf **0.047**–0.085 | **identical** | 2026-09-05, ×0.879 → ×0.807, p_bonf **0.036**–0.065 | 2026-09-04, ×0.864 → ×0.832, p_bonf **0.498–0.897** |

**Conclusion.** **The case read is completely robust** — every case estimator is identical on raw and de-spiked data, so the Bonferroni-significant 2026-09-02 break, the three significant fit windows and Rt = 0.783 owe nothing to the de-spiker. **The death read is partly de-spiker-dependent**: the 14-day death fit's significance and the death change-point's Bonferroni significance both disappear on raw data, while the death **Rt (0.777 vs 0.774) and the 21-, 28- and 35-day fits survive intact**. The death decline is therefore real, but its *steepness* is less certain than the de-spiked table alone implies — which is exactly what adjustment §6.3(f) encodes.

---

## 4. Intervention effects within the window

The task asks which intervention effects the evidence supports inside the four-week window. At population level:

1. **Response scale-up (supported, and already in the data).** WHO DON 618 records a "substantial scale-up … across response operations" and 83.4 % of contacts monitored in the preceding 24 hours. The CDC scenario analysis (MMWR mm7522e1) establishes that this outbreak's trajectory is **isolation-fraction-driven** and that a regime change of the observed size is achievable by response intensity alone. The observed break at 2026-09-02 predates the vaccine trial by three weeks and is most parsimoniously attributed here. This is **already embedded in `d_ref`** and is not added again.
2. **Ervebo trial, opened in Ituri on 21 September 2026 (weak, late, uncertain).** 20,000 trial doses plus 50,000 for frontline and health workers, against an outbreak with 8,067 confirmed cases across 63 health zones. Ervebo is *Zaire*-specific; no Bundibugyo-specific product is beyond phase 1. Any population-level effect would appear with an incubation-plus-reporting lag of roughly 2–4 weeks, i.e. at **+2 to +4** at the earliest. It is represented only as a modest downward jump hazard (`P_DN = 0.06`/week), not as a shift in `μ`, and it is **not** offered as an explanation of the current decline.
3. **No pharmaceutical brake on a rebound (adverse).** Because there is no licensed Bundibugyo vaccine, there is no ring-vaccination mechanism capable of truncating a resurgence quickly. This keeps `P_UP` elevated at 0.07/week and is one of the reasons `reacceleration` is not driven below 0.11 for cases (deaths bottom at 0.07 at +1, where the already-reported case decline pins the near-term death trajectory).
4. **Access and security (adverse, unquantifiable).** WHO DON 618: "conflict, insecurity, displacement, and limited access to basic services". Wells et al. (PNAS 2019) document conflict events reversing an otherwise declining EVD trajectory in this exact setting. This is the empirical warrant for the upward jump magnitude `U(0.12, 0.40)`.

---

## 5. Could the *decline* be the artifact?

This is the question last week's run got right to ask and this week must still ask, in the opposite direction.

**Arguments that the reported decline overstates the true one:**

- **Five of the last six rows are INSP fallback scrapes** (2026-09-22 … 09-26) beyond the GitHub mirror's reach at 2026-09-21. Last week there were two such rows and they were subsequently confirmed exactly; the base rate of fallback reliability in this series is therefore good but the sample is small.
- **A new supersession inside the terminal window.** `outdated_INSP_reports.csv` grew from 3 to 4 entries on 2026-09-26: the 2026-09-22 sitrep N°131 was re-issued. This is the first supersession this repository has recorded inside a forecast's terminal window, and it is direct evidence that the publisher is revising recent reports right now.
- **The sitrep grid changed layout on ~2026-09-23.** Two signatures fire on the same date: isolation occupancy steps from 885 (09-22) to **453** (09-23), a 49 % single-day fall that no real discharge process plausibly produces; and the `recovered` tile begins returning the day's **new-case count** instead of a cumulative recovery total. A parser that has demonstrably lost track of two tiles in a grid is a warning about the others.
- **ECDC states DRC case and death data are "under continuous review and harmonisation".**
- **Surveillance contraction is not excludable.** If insecurity narrowed case-finding rather than transmission falling, confirmed cases and isolation occupancy would fall together — which is what is observed. The frozen suspect channels (`under_investigation` 53 days stale) are exactly the series that would settle this, and they are unavailable.

**Arguments that the decline is real:**

- **The case and death tiles survived the layout change intact and self-consistently.** The three days on which the parser mis-read the grid are the three days on which it happened to capture the sitrep's own "new confirmed cases" figure — and that figure **matches the cumulative case increments exactly** (70, 56, 43). The case series is corroborated by a second field inside the same documents.
- **The anchor row is independently confirmed.** ECDC, updated 2026-09-28 17:05, reports 8,067 / 3,901 as of 26 September with +78 / +49 on the day — identical to the repository.
- **WHO's DON 618, built on an onset-based line list rather than on these daily cumulative tiles, independently describes a national decline** over the most recent reporting days, and locates province-level peaks (Ituri mid-August, North Kivu mid-September) consistent with the national curve.
- **The decline is present and steeper on the fallback-free mirror-only series** through 2026-09-21 (×0.728 last week; fortnight ×0.923).
- **No right-edge droop.** The last three days of the terminal week run *above* the first four (ratio 1.083) and the final day is the week's maximum — the opposite of the right-truncation signature.
- **The break is three and a half weeks old**, dated 2026-09-02, well before the 09-23 layout change and before the vaccine trial. A data artifact beginning on 09-23 cannot produce a change-point on 09-02.
- **The yield per occupied isolation bed rose** (0.0739 → 0.0911) while occupancy fell. Under a pure surveillance-contraction hypothesis confirmations would fall at least as fast as occupancy; they fell more slowly.

**Net assessment.** The decline is real. The most likely residual artifact is **magnitude, not direction**: an upward revision of the last few days would shallow the slope, which is why the reporting-artifact discount §6(c) moves probability out of `peak_decline` and into `plateau` rather than into `continued_trend`. The isolation-occupancy halving is treated as **uninterpretable** and is used for nothing.

---

## 6. From evidence to probabilities

### 6.1 The forward model

`turning_point_forecast_2026-09-29.py` simulates **400,000 paths** of the weekly log-growth state of the **reported** curve over four weeks. The central structure is a **two-hypothesis mixture**, chosen because it is exactly the question this run has to answer:

| hypothesis | weight | parameters | what it says |
|---|---|---|---|
| **H_REGIME** | **0.60** | `μ ~ N(−0.100, 0.050)`, `φ = 0.60`, `σ = 0.065` | The 2026-09-02 change-point is real; the decline is a new regime that persists and only slowly decelerates. |
| **H_OSC** | 0.40 | `μ ~ N(−0.045, 0.050)`, `φ = 0.15`, `σ = 0.100` | There is no regime, only a shoulder oscillating around Rt ≈ 0.9. The attractor is both the DRC mature-response value (Epidemics 26:128–133) **and** the observed 8-week mean of the weekly log-growths (−0.041); with lag-1 autocorrelation ≈ 0, an iid-around-the-mean process fits the eight observations. |

**Why 0.60/0.40.** In favour of H_REGIME: the change-point survives Bonferroni at minseg 14 and is 24 days old, past Johnson & Pedersen's 17-day median detection delay; three case and four death GLM windows have intervals entirely below 1; the fortnight test is at p = 6 × 10⁻⁷; Rt = 0.783 with P(R>1) = 0.000; WHO independently reports a decline. In favour of H_OSC: this repository has produced **two false turns in six weeks** (the 2026-08-22 upward change-point evaporated; the 2026-09-12 "Likely growing" Rt reversed), the series has genuinely oscillated for two months, and Roosa et al. showed no model anticipated the Feb-2019 DRC resurgence. 0.60 is a deliberate refusal to go all-in on a three-week-old break. The sweep shows the effect: `W_REGIME = 1.00` gives cases `any` 0.483 → 0.559; `W_REGIME = 0.00` gives 0.597 → 0.623 — a spread of only ~0.11, so this is **not** the dominant lever.

**Other named parameters** (all in `P` in the script):

- **Jumps.** `P_UP = 0.07`/week, magnitude `U(0.12, 0.40)`; `P_DN = 0.06`/week, `U(0.10, 0.30)`. `P_UP` is raised from the prior run's 0.06 because WHO DON 618 records two new health zones since 11 September and renewed Tshopo transmission — the sub-epidemic ignition mechanism is observably active. `P_DN` covers continued scale-up and the Ervebo trial. Turning jumps off drops cases `any` at +4 from 0.585 to 0.526; doubling them raises it to 0.631.
- **Observation noise.** Lognormal CV on reported weekly totals: **0.06** cases, **0.07** deaths. Motivated by `sqrt(φ/N)` = sqrt(2.43/395) = 0.078 and sqrt(1.35/202) = 0.082, then tuned down so the **simulated** sd of one-week reported log-growth (**0.154** cases, **0.159** deaths) matches the **observed** sd (0.139, 0.178). That calibration is printed by the script on every run.
- **Death coupling.** `g^D_k = 0.70 · g^C_{k−ℓ} + 0.30 · (own AR)`, with ℓ = 1, 2, 3 weeks at probability 0.35, 0.45, 0.20. **Before the lag bites, the source is the already-observed case growth**, drawn from `N(−0.2057, 0.090)` — the 2-week case span. This is the mechanism that makes deaths fall further: it is not a judgement bolted on afterwards but the model's own output.
- **Death-specific recording shock**, sd 0.10 per week, applied after the coupling (which would otherwise damp death-side shocks by 1 − α). Calibrated to the observed death weekly-growth sd of 0.178.
- **Death recording catch-up:** probability 0.40, magnitude `U(0, 0.12)` in log level, delivered as 0.45 / 0.30 / 0.17 / 0.08 of extra reported death growth across +1..+4 — smaller than last week's (p = 0.60, max 0.18) for the reasons in §3.9.

### 6.2 Raw simulation output

| | cases | | | | deaths | | | |
|---|---|---|---|---|---|---|---|---|
| horizon | CT | PL | PD | RE | CT | PL | PD | RE |
| +1 | 0.470 | 0.200 | 0.180 | 0.150 | 0.406 | 0.097 | 0.409 | 0.089 |
| +2 | 0.434 | 0.206 | 0.176 | 0.184 | 0.404 | 0.112 | 0.354 | 0.130 |
| +3 | 0.420 | 0.210 | 0.175 | 0.195 | 0.397 | 0.133 | 0.281 | 0.189 |
| +4 | 0.415 | 0.211 | 0.172 | 0.202 | 0.393 | 0.142 | 0.245 | 0.221 |

Mean simulated endpoint growth, by horizon: cases −0.088, −0.076, −0.072, −0.069 (against `d_ref` −0.1296); deaths −0.156, −0.129, −0.092, −0.072 (against −0.1034). The deaths line is the case→death lag doing its work: deaths are pushed **below** their own reference at +1/+2 and converge back by +4.

### 6.3 The named adjustments

These are **not** hand-typed target values. Each is a transfer of a documented **fraction** of one regime's simulated mass into another, applied in the fixed order (a)…(e) by `adjust()`; the filed numbers are whatever that pipeline produces. The per-cell transfers are printed by the script and stored in `_turning_point_sim_2026-09-29.json → adjustment_log`.

| | fraction | what moves | rationale |
|---|---|---|---|
| **(a)** `F_STICKY_PLUS1` | **0.10** | 10 % of `plateau` and 10 % of `reacceleration`, **at +1 only**, → `continued_trend` | +1 is **8 days** from the anchor, under one 15.3-day generation interval, and the metric is the sticky *reported* curve. **Deliberately not applied to `peak_decline`**: Parag & Donnelly (2022) establish that suppression is ascertained 5–10× faster than resurgence, so a downward signal of a given age deserves more credit than an upward one. |
| **(b)** `F_RE_NOISE` | **0.18** | 18 % of `reacceleration` → `plateau` | The classifier reads a single reported week, but the task's `reacceleration` is "growth rises markedly … renewed **sustained** transmission". With Rt 0.783 (P(R>1) = 0.000), three GLM windows entirely below 1, a Bonferroni-significant downward change-point and a fortnight test at p = 6 × 10⁻⁷, a share of the simulator's one-week up-excursions is reporting noise rather than a turn; a bump that reverts nets to `plateau`. |
| **(c)** `F_PD_ARTIFACT` | **0.10** | 10 % of `peak_decline` → `plateau` | The §5 revision risk: five fallback rows, the re-issued sitrep N°131, the 2026-09-23 grid change, ECDC's "continuous review and harmonisation". A wholesale upward revision converts an apparent steepening into a plateau. Note it moves to `plateau`, **not** to `continued_trend`, because a revision shallows the slope rather than restoring the old one. |
| **(d)** `F_DEATH_PD_DREF` | **0.13** (deaths only) | 13 % of `peak_decline` → `continued_trend` | The death `d_ref` (−0.1034) is the **shallowest** of its seven views; the 2-week span and 3-block slope both say −0.1978 and the post-change-point median says −0.1095. Anchoring `continued_trend` on the shallowest view mechanically inflates `peak_decline`. The size is taken from the alternative-`d_ref` sweep, where a −0.1978 anchor moves death `peak_decline` at +1 from 0.41 to roughly 0.15. |
| **(f)** `F_DEATH_BATCH` | **0.12** (deaths only) | 12 % of `peak_decline` → `plateau` | **The anchor day is itself a de-spike-flagged death batch** (2026-09-26: 49 against a ±5-day baseline of 20, after 33, 27, 20, 20, 34, 19 — §3.9). A right-edge batch is the classic death-backfill signature and points away from a steepening decline either way: a recurring batch flattens the reported curve, and a genuine 49 means the underlying decline is shallower than the de-spiked estimators say. §3.10 confirms the death read is the de-spiker-dependent one (raw 14-day fit loses significance; raw death change-point falls to Bonferroni 0.50–0.90) while every case estimator is unchanged. |
| **(e)** `F_DECEL` | **0.00, 0.05, 0.09, 0.12** at +1..+4 | that fraction of `continued_trend` → `plateau` | `d_ref` is already ×0.878/week. EVD tails are long and asymmetric (Frieden et al. 2016) and epidemic curves in this setting decelerate sub-exponentially (Chowell et al. 2016); asynchronous sub-epidemics in newly affected areas arrest an aggregate decline (Chowell et al. 2022) — and WHO DON 618 records exactly that, two new health zones and renewed Tshopo transmission. The simulator's mean reversion is weak (drift only +0.06 log/week by +4), so it under-weights this. **Zero at +1**: four weeks is the timescale on which a steep decline shallows; eight days is not. |

**Worked example — cases, +4.** Base (0.415, 0.211, 0.172, 0.202) for (CT, PL, PD, RE).
(a) not applied at +4.
(b) 0.18 × 0.202 = 0.036 moves RE → PL: (0.415, 0.247, 0.172, 0.166).
(c) 0.10 × 0.172 = 0.017 moves PD → PL: (0.415, 0.264, 0.155, 0.166).
(d), (f) cases only — not applied.
(e) 0.12 × 0.415 = 0.050 moves CT → PL: (0.365, 0.314, 0.155, 0.166).
Rounded and made coherent: **CT 0.37, PL 0.31, PD 0.15, RE 0.17; `any_substantial_change` = 0.31 + 0.15 + 0.17 = 0.63 = 1 − 0.37.** ✔

**Worked example — deaths, +1.** Base (0.406, 0.097, 0.409, 0.089).
(a) 0.10 × 0.097 = 0.010 and 0.10 × 0.089 = 0.009 move PL, RE → CT: (0.425, 0.087, 0.409, 0.080).
(b) 0.18 × 0.080 = 0.014 moves RE → PL: (0.425, 0.102, 0.409, 0.066).
(c) 0.10 × 0.409 = 0.041 moves PD → PL: (0.425, 0.143, 0.368, 0.066).
(d) 0.13 × 0.368 = 0.048 moves PD → CT: (0.473, 0.143, 0.320, 0.066).
(f) 0.12 × 0.320 = 0.038 moves PD → PL: (0.473, 0.181, 0.282, 0.066).
(e) zero at +1.
Rounded: **CT 0.47, PL 0.18, PD 0.28, RE 0.07; `any` = 0.53.** ✔

The order is fixed as (a) → (b) → (c) → (d) → (f) → (e) and is executed in that order by `adjust()`. It matters only mildly (each transfer is a fraction of the *current* value), and the full per-cell ledger is printed on every run and stored in `_turning_point_sim_2026-09-29.json → adjustment_log`.

### 6.4 Sensitivity

`any_substantial_change` (+1..+4), 80,000 paths per variant:

| variant | cases | deaths |
|---|---|---|
| **base (pre-adjustment)** | **0.530, 0.565, 0.579, 0.585** | **0.597, 0.595, 0.602, 0.609** |
| `W_REGIME` = 0.40 / 0.80 / 1.00 / 0.00 | 0.551…0.597 / 0.506…0.572 / 0.483…0.559 / 0.597…0.623 | 0.595…0.615 / 0.598…0.604 / 0.600…0.601 / 0.591…0.631 |
| `μ_REGIME` = −0.07 / −0.14 | 0.533…0.599 / 0.527…0.581 | 0.594…0.612 / 0.598…0.609 |
| `μ_OSC` = 0.00 (flat shoulder) | 0.552, 0.590, 0.606, 0.612 | 0.594, 0.598, 0.610, 0.621 |
| `φ_REGIME` = 0.30 / 0.85 | 0.530…0.563 / 0.535…0.623 | 0.596…0.604 / 0.597…0.619 |
| `σ` ×1.4 / ×0.7 | 0.579…0.631 / 0.494…0.554 | 0.598…0.630 / 0.594…0.596 |
| no jumps / jumps doubled / `P_UP` = 0.11 | 0.487…0.526 / 0.569…0.631 / 0.545…0.609 | 0.594…0.579 / 0.599…0.633 / 0.596…0.622 |
| **`THETA` = 0.12 / 0.07** | **0.407…0.470 / 0.622…0.671** | **0.479…0.496 / 0.680…0.691** |
| **`ENDPOINT_WINDOW` = 2 (2-week smoother)** | **0.530, 0.447, 0.489, 0.504** | **0.597, 0.452, 0.442, 0.458** |
| `RE needs level > today` (RE component) | RE 0.151, 0.115, 0.108, 0.103 (vs base 0.151, 0.184, 0.195, 0.202) | RE 0.088, 0.045, 0.046, 0.047 (vs 0.088, 0.131, 0.190, 0.221) |
| `THETA_GROWTH` = 0.10 (RE component) | RE 0.104, 0.130, 0.137, 0.143 | RE 0.055, 0.088, 0.135, 0.161 |
| CV ×1.5 | 0.607, 0.625, 0.637, 0.639 | 0.658, 0.658, 0.662, 0.667 |
| no death catch-up / catch-up p = 0.70 / `α_death` = 0.40 | unchanged | 0.602…0.608 / 0.587…0.610 / 0.586…0.607 |

Alternative `d_ref` (the estimator's own seven views plus a break-aware variant):

| `d_ref` view | d_case | d_death | cases `any` | deaths `any` |
|---|---|---|---|---|
| 1-week span | −0.1781 | −0.1034 | 0.561, 0.611, 0.630, 0.639 | 0.594, 0.595, 0.601, 0.607 |
| 2-week span / 3-block slope | −0.2057 | −0.1978 | 0.586, 0.642, 0.665, 0.678 | 0.580, 0.602, 0.641, 0.671 |
| 3-week span | −0.1181 | −0.0892 | 0.524, 0.560, 0.572, 0.579 | 0.603, 0.602, 0.601, 0.605 |
| 4-week span / 5-block slope | −0.0721 | −0.0716 | 0.514, 0.544, 0.556, 0.562 | 0.617, 0.612, 0.603, 0.603 |
| **post-change-point median** | −0.1781 | −0.1095 | 0.561, 0.610, 0.626, 0.637 | 0.590, 0.595, 0.601, 0.610 |

**What this shows.**

1. **`any_substantial_change` is robust to `d_ref`** — every one of seven alternative references lands within ±0.09 of the base at every horizon, and the break-aware variant is within 0.05.
2. **The dominant levers are definitional**, exactly as in every prior run: `THETA` moves cases `any` at +4 from 0.47 (θ = 0.12) to 0.67 (θ = 0.07), and the endpoint-window choice moves it from 0.585 (1 week) to 0.504 (2 weeks). Both are declared in §2.2. A 1-week endpoint read is used because it measures all four horizons identically; a 2-week smoother makes +2 artificially calmer than +1 purely because the window widens between them, which would be an artefact rather than a finding.
3. **The `plateau` / `reacceleration` split inside `any` is set by `THETA_GROWTH` and by whether `reacceleration` is required to exceed today's level.** Requiring the level condition would cut case RE at +4 from 0.202 to 0.103; raising the growth bar to +10.5 %/week would cut it to 0.143. The base uses no level condition (the task defines reacceleration by growth, and on a falling curve a turn-up can happen below today's level) and a +6 %/week bar, then removes a further 18 % as one-week noise (§6.3b). The filed 0.17 at +4 sits between the two stricter variants.

### 6.5 Filed probabilities

**Cases**

| horizon | continued_trend | plateau | peak_decline | reacceleration | **any_substantial_change** |
|---|---|---|---|---|---|
| +1 (2026-10-04) | **0.51** | 0.22 | 0.16 | 0.11 | **0.49** |
| +2 (2026-10-11) | **0.41** | 0.28 | 0.16 | 0.15 | **0.59** |
| +3 (2026-10-18) | **0.38** | 0.30 | 0.16 | 0.16 | **0.62** |
| +4 (2026-10-25) | **0.37** | 0.31 | 0.15 | 0.17 | **0.63** |

**Deaths**

| horizon | continued_trend | plateau | peak_decline | reacceleration | **any_substantial_change** |
|---|---|---|---|---|---|
| +1 (2026-10-04) | **0.47** | 0.18 | 0.28 | 0.07 | **0.53** |
| +2 (2026-10-11) | **0.42** | 0.23 | 0.24 | 0.11 | **0.58** |
| +3 (2026-10-18) | **0.39** | 0.26 | 0.19 | 0.16 | **0.61** |
| +4 (2026-10-25) | **0.37** | 0.28 | 0.17 | 0.18 | **0.63** |

### 6.6 Balance of forces

**Arguing the decline continues at about its present pace (`continued_trend`, cases 0.51 → 0.37):**

- Two consecutive falling trailing-7 weeks; the last **complete** Sunday week down 17.0 % (cases) and 21.8 % (deaths).
- Cori Rt **0.783** [0.732, 0.836], P(R>1) = 0.000, *Declining* for a second consecutive reading; deaths 0.774, same.
- **21-, 28- and 35-day case fits and 14-, 21-, 28-, 35-day death fits all have intervals entirely below 1.**
- The 2026-09-02 change-point **survives Bonferroni** (p_bonf 0.047 at minseg 14, raw p 0.0031) and is 24 days old, past the 17-day median detection delay; it reaches the 28-day / 0.5 % threshold on 2026-09-30.
- **Fortnight tests: cases ×0.748 (p = 6.2 × 10⁻⁷), deaths ×0.755 (p = 1.6 × 10⁻⁴).** A week ago both were *positive*.
- **No right-edge droop** (last 3 days / first 4 = 1.083; the anchor day is the week's maximum), so this is not right-truncation.
- **Mirror-only, fallback-free, is steeper** (×0.728 last week; fortnight ×0.923).
- **WHO DON 618 independently reports a national decline**, with Ituri declining from a mid-August peak and North Kivu from a mid-September peak.
- The response is mature and scaling up (83.4 % contact monitoring); the CDC scenario analysis shows isolation fraction alone can produce a turn of this size.
- Parag & Donnelly (2022): suppression is ascertained 5–10× faster than resurgence, so a three-week-old downward signal is much better established than a three-week-old upward one would be.

**Arguing the decline stalls (`plateau`, cases 0.22 → 0.31 — the modal change regime):**

- **`d_ref` is already ×0.878/week; there is far more room above it than below it.** Sustaining it to +4 means falling from 56.4 to ~33 cases/day, a further 41 %.
- **EVD tails are long and asymmetric** (Frieden et al. 2016) and EVD curves in this setting decelerate sub-exponentially (Chowell et al. 2016); the mature-response attractor for DRC EVD is Rt ≈ 0.9, i.e. −0.047 log/week, **two and a half times shallower than the current rate**.
- **The outbreak is still gaining ground geographically**: WHO DON 618 records two NEW health zones since 11 September and **renewed transmission in Tshopo** after a quiet period, with 48 of 63 zones active in the preceding 21 days. Asynchronous sub-epidemics are precisely the mechanism that converts a clean decline into a shoulder (Chowell et al. 2022).
- The revision risk (§5) shallows the slope if it materialises; adjustment §6(c) routes it here.
- For deaths, the bounded recording catch-up — still 12.5 % against the 7-day-lagged case rate — nets to `plateau` at a 3–4-week endpoint; adjustment §6(d)/the catch-up model route it here, and it is why death `plateau` overtakes death `peak_decline` at +3/+4.

**Arguing a steeper descent (`peak_decline`, cases 0.15–0.16, deaths 0.28 → 0.17):**

- For **deaths specifically and mechanically**: the case curve is falling at −18.6 %/week over the fortnight (−27 %/week on the mirror-only last week) while deaths fall at −9.8 %/week, and the 7–14-day case→death lag means the steeper case decline **has not yet arrived**. This is the model's own output, not an overlay, and it is why death `peak_decline` is 1.75× the case value at +1.
- Held at 0.28 rather than the simulator's 0.41 because of the four death-specific discounts in §6.3 — the shallowest-view `d_ref` (d), the 2026-09-26 death batch (f), the revision risk (c) and the +1 stickiness (a) — and because §3.10 shows the death fit ladder and change-point are the de-spiker-dependent ones.
- Historical precedent exists: Montserrado County 2014 recorded post-peak declines of **53–73 %** over roughly a month across three independent channels.
- The short-window case fits (10 d ×0.946, 14 d ×0.894) and the 7-day death fit (×0.622) all sit below the 21-day value, i.e. the very newest data are if anything steepening.
- Held at 0.15–0.16 for cases rather than higher because a further steepening to ≈ −20 %/week or faster would put this outbreak at the **top** of the documented EVD decline range, and because the revision risk (§5) cuts specifically here.

**Arguing a turn back up (`reacceleration`, cases 0.11 → 0.17, deaths 0.07 → 0.18):**

- Geographic expansion is ongoing (two new health zones; Tshopo renewed) and Chowell's sub-epidemic mechanism says a plateau is followed by resurgence when new foci ignite.
- **Roosa et al. (2020): the DRC EVD national curve is multimodal with two explicit "oscillating" phases, and the best multi-model approach "would also have failed to predict the February 2019 resurgence".** The 2018–2020 epidemic ran three spatial waves over 24 months.
- Parag et al. (2023): a national R **understates** resurgence hazard under health-zone heterogeneity; with 48 active zones the 0.783 average certainly contains zones above 1.
- **Conflict, insecurity and displacement** are explicitly recorded by WHO as hampering the response; Wells et al. (2019) document conflict reversing a declining EVD trajectory in this exact setting.
- **No licensed Bundibugyo vaccine**, so no mechanism could truncate a rebound quickly.
- Cut sharply from last week (0.22–0.24 → 0.11–0.17) because Rt = 0.783 with P(R>1) = 0.000 and a Bonferroni-significant downward break are simply incompatible with a 1-in-4 chance of renewed growth eight days out. It **rises** with horizon because ignition hazard accumulates with time.

**Why the death profile differs from the case profile.** Deaths carry more `peak_decline` at +1/+2 (0.28, 0.24 vs 0.16, 0.16) for the lag reason above, and less `reacceleration` at +1/+2 (0.07, 0.11 vs 0.11, 0.15) because deaths in the next fortnight are largely determined by cases **already reported and already falling**. By +3/+4 the two metrics converge (`any` 0.61/0.63 for deaths against 0.62/0.63 for cases) because the lag has run out and both are driven by the same forward uncertainty.

---

## 7. Material revisions versus the 2026-09-22 prior

| change | from → to | why |
|---|---|---|
| `d_ref` cases | ×0.950 → **×0.8784**/week | Two more falling weeks; all seven views now negative; the 3-week span flipped from +0.9 %/week to −11.1 %/week. |
| `d_ref` deaths | ×0.937 → **×0.9018**/week | Same, though the median lands on the shallowest view — corrected by §6(d). |
| Model structure | single AR(1) → **two-hypothesis mixture** (regime 0.60 / oscillation 0.40) | The change-point now survives Bonferroni; the question is no longer "is there a signal?" but "is the signal a regime?" The mixture states that question explicitly and sweeps it. |
| Persistence argument | lag-1 autocorrelation −0.27 (oscillation) → **+0.04** | Two consecutive down weeks destroyed the alternation. `plateau` survives as the modal case change regime but is now justified **structurally** (deceleration of a steep decline; new health zones) rather than empirically. |
| Cases `reacceleration` | 0.22, 0.22, 0.23, 0.24 → **0.11, 0.15, 0.16, 0.17** | Rt 0.783 with P(R>1) = 0.000, three GLM windows below 1, corrected change-point, WHO corroboration. The prior's 0.22 at +1 was not defensible against an Rt of 0.948 and is certainly not against 0.783. |
| Deaths `peak_decline` | 0.16, 0.20, 0.23, 0.25 → **0.28, 0.24, 0.19, 0.17** — and the *profile reversed* from rising to falling | The prior treated the death drop as "substantially a recording artifact" and therefore capped `peak_decline` **below** the case value at every horizon. That reading has weakened (deficit −20…−22 % → **−12.5 %**; pool stopped growing; recoveries recovered; incremental deaths/case rose). The lag mechanism now dominates at short horizons and decays, so the profile falls rather than rises. |
| Deaths `any` ≤ cases `any` | imposed as a rule → **not imposed** | The prior imposed this as "the task's lag rule". The current task says only that each metric's regime is determined from its own series and that a case-to-death lag may be used if justified. Here the lag argues the **opposite** at +1 (deaths 0.53 > cases 0.49), because the already-reported case decline pins the near-term death trajectory. |
| `any_substantial_change` at +4 | cases 0.78 → **0.63**; deaths 0.75 → **0.63** | `continued_trend` now names a **well-identified** decline rather than an ill-determined drift near zero. When the current regime is uncertain, almost anything counts as a change; when it is pinned by four independent significant instruments, continuation becomes a much more likely single outcome. |
| `any_substantial_change` at +1 | cases 0.55 → **0.49** | Same reason, plus: the prior's +1 resolved as `peak_decline`, i.e. the change it was hedging about **has already happened** and is now the baseline. |
| Reporting-artifact direction | right-truncation manufacturing a fake decline → **upward revision shallowing a real one** | The within-week droop test is now positive-sloped (1.083) and the anchor day is the week's maximum, so right-truncation is not operating. The live risk is the re-issued sitrep and the 09-23 grid change, which would shallow the slope — routed into `plateau`, not `continued_trend`. |

---

## 8. Leading indicators to watch (pre-registered for 2026-10-06)

1. **The Sunday block ending 2026-10-04.** Continuation at `d_ref` implies **≈ 348 cases (49.7/day)**; the `continued_trend` band is **318–380** (×0.803 to ×0.961 on 395). **≤ 317** is `peak_decline` and would push that probability above 0.25; **≥ 381 with growth resuming** is `plateau` or `reacceleration`. For deaths the band on 202 is **167–199**; **≤ 166** confirms the lag-driven steepening that this run makes the modal death change.
2. **Whether the mirror catches up to 2026-09-22 … 09-26 and confirms 7,820 / 7,890 / 7,946 / 7,989 / 8,067 and 3,779 / 3,799 / 3,833 / 3,852 / 3,901.** The mirror-only benchmark is **61.14 cases/day** and **30.57 deaths/day** for the week ending 2026-09-21. Any *upward* revision of the fallback rows shallows the slope and moves mass from `peak_decline` to `plateau`; this is the single most important check this week because five rows depend on it.
3. **`outdated_INSP_reports.csv`.** It grew to 4 entries on 2026-09-26 (sitrep N°131 re-issued). **A second supersession inside the terminal window would materially raise the revision discount** from 0.10 to something nearer 0.20.
4. **The 2026-09-02 change-point at the 28-day / 0.5 %-false-detection threshold**, which falls on **2026-09-30**. If the forced split at 2026-09-02 still returns a post-segment growth near ×0.845/week next week, the break promotes from "credible" to "established" and `W_REGIME` should move from 0.60 toward 0.80. If it collapses the way the 2026-08-22 break did, it should move toward 0.40.
5. **Case Rt.** A third consecutive *Declining* reading with P(R>1) < 0.10 confirms. A return above 0.95 within one week would mean 0.783 was a right-truncation floor and would move mass from `continued_trend` into `plateau`.
6. **The isolation series after the 2026-09-23 layout break.** If occupancy stays near 450–500 with a plausible day-to-day walk, the halving was real and is strong corroboration of a genuinely shrinking suspect pool. If it snaps back toward 850+, the 09-23 value was a parse failure and the whole isolation channel should be dropped from the read.
7. **The unresolved confirmed pool and recoveries.** The pool has stopped growing (2,090 at 09-22) and recoveries have risen to 25.0/day. If the pool now **falls** while deaths keep declining, the death decline is genuine and death `peak_decline` should stay high; if the pool resumes growing at > 100/week the recording-catch-up reading returns and mass should move to death `plateau`.
8. **Whether the 2026-09-26 death batch repeats.** 49 deaths that day against a ±5-day baseline of 20. If 2026-09-27 … 10-04 contain a second day above ~45, the death series is backfilling in batches and the reported death curve should be expected to flatten — move mass from death `peak_decline` to death `plateau` and raise `F_DEATH_BATCH` above 0.12. If daily deaths settle back to 15–25 with no further spike, 49 was an isolated report and the death `peak_decline` filing is if anything conservative.
9. **Health-zone count.** WHO DON 618 put it at 63 zones (48 active in 21 days). **A further increase, or a second province reporting "renewed transmission" like Tshopo, is the clearest available leading indicator for `reacceleration`** and would justify raising `P_UP` above 0.07.
9. **Reactivation of the suspect channels** (`under_investigation`, frozen at 13,393 since 2026-08-04, now 53 days stale). epiforecasts.io confirms the publisher stopped printing the daily new-suspected-case count on 6 Aug 2026, so this may never return; it remains the single most valuable missing series.

---

## 9. Key uncertainties

1. **Five of the last six rows are fallback scrapes and one of them has already been re-issued.** The case increments are internally corroborated by the sitrep's own new-case tile on three of those days, and the anchor is confirmed by ECDC — but the mirror has not yet reached any of them.
2. **The sitrep grid changed on ~2026-09-23.** Two of its tiles are demonstrably mis-parsed on that date. The case and death tiles appear unaffected, but the base rate of parser failure in this window is no longer negligible.
3. **`THETA` and the endpoint window are conventions, not measurements.** They move cases `any` at +4 between 0.47 and 0.67, and between 0.50 and 0.59, respectively. `any_substantial_change` and `continued_trend + plateau` are the well-determined quantities; the fine split is not.
4. **`W_REGIME = 0.60` is a judgement about a three-week-old break.** The sweep bounds its effect at ~0.11 on `any`, but it materially affects the `plateau`/`continued_trend` split at +3/+4.
5. **The death `d_ref` sits on the shallowest of seven views.** Adjustment §6.3(d) corrects for this, but if the true current death regime is the 2-week span (−0.1978) then death `peak_decline` is still overstated at +1 and death `continued_trend` understated by the same amount.
6. **The death read depends on the de-spiker; the case read does not.** The ±5-day median de-spiker fires on the anchor day for deaths (49 → 20 on 2026-09-26). On the raw series the 14-day death fit loses significance (×0.937 [0.725, 1.212]) and the death change-point falls from Bonferroni 0.036 to 0.498–0.897, while the death Rt (0.777) and the 21/28/35-day fits survive and **every case estimator is unchanged** (§3.10). Adjustment §6.3(f) prices this, but it is a judgement about how much, not a measurement.
7. **Health-zone heterogeneity is invisible.** WHO reports 48 active health zones; the repository has no sub-national breakdown. A national aggregate can decline for a month while a fresh zone ignites, which is exactly what happened in Tshopo. This is the main reason case `reacceleration` is not driven below 0.11 at any horizon.
8. **Surveillance contraction cannot be separated from transmission decline** with the suspect channels frozen. The yield-per-bed rise argues against it, but the isolation series is itself compromised from 09-23.
9. **No BDBV vaccine, and the Ervebo trial is small, late and Zaire-specific.** There is no intervention lever that could truncate a rebound inside the window, which keeps `P_UP` elevated.
10. **The 2026-09-27 Sunday block — the prior's +1 horizon — is not yet complete in the repository**, so the prior's scoring in §3.1 uses an 8-day span from its anchor rather than the exact horizon week. The direction is unambiguous but the exact classification of the prior's +1 could shift by one category when 09-27 lands.
11. **Turning points are intrinsically unpredictable** (Castro et al. 2020). No probability here is below 0.07 or above 0.63 for that reason.

---

## 10. Self-check (run by `reasoning/code/turning_point_forecast_2026-09-29.py`, OVERALL: PASS)

- header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability` — **PASS**
- **40 data rows** = 1 country × 2 metrics × 5 events × 4 horizons — **PASS**
- `country` = `DRC` on every row — **PASS**
- `continued_trend + any_substantial_change = 1` at all 8 (metric, horizon) cells (±0.01) — **PASS**
- `any_substantial_change = plateau + peak_decline + reacceleration` at all 8 cells (±0.01) — **PASS**
- all 40 probabilities in [0, 1]; minimum **0.07**, maximum **0.63**; none at 0.00 or 1.00 — **PASS**
- `days_from_anchor` equals `horizon_date − anchor_date` on every row (8, 15, 22, 29) — **PASS**
- every `horizon_date` is a Sunday strictly after `forecast_date` — **PASS**
- no monotonicity imposed across horizons: `peak_decline` for cases is flat and for deaths **falls** while `plateau` rises — **PASS (by inspection)**
- every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`, its metadata JSON, or `outdated_INSP_reports.csv`; every web input in §1.2 carries a URL and a publication date at or before the 2026-09-29T01:00Z cutoff — **PASS**
- every filed probability is reproducible as: base simulation (§6.2) → the five named fractional transfers (§6.3) → round to 2 dp → coherence repair, all executed by the script — **PASS**
