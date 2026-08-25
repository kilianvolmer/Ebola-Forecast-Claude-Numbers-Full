# Turning-point / regime-change forecast — 2026 Bundibugyo EVD outbreak

**forecast_date:** 2026-08-25 (Tuesday)
**Output:** `forecasts/turning_points/2026-08-25_full.csv` (80 rows = 2 countries × 2 metrics × 5 events × 4 horizons)
**Prior:** `reasoning/2026-08-18_turning-point-forecast-full.md` + `forecasts/turning_points/2026-08-18_full.csv` — used as a prior and **updated, not copied** (§6).
**Scripts:**
- `scripts/turning_point_analysis_2026-08-25.py` — data-repair audit with a constrained monotone-bracket re-assignment, de-spiking, weekly aggregation, imputation-free block arithmetic, reconstruction-free (mirror-only) replication, log-linear fits, Wallinga–Lipsitch R, Cori Rt, GGM deceleration parameter, change-point search with F-tests, dispersion and outcome-ascertainment diagnostics, two-sided reallocation Monte-Carlo, forward regime simulation, Uganda hazard
- `scripts/write_turning_point_forecast_2026-08-25.py` — CSV emission + every coherence self-check (**OVERALL: PASS**)

This forecast estimates **P(the shape of the curve changes)** — a regime classification. It is **not** a forecast of case or death counts, of spillover, or of under-ascertainment.

> **Headline.** The DRC curve has **crested**. Four consecutive growth weeks (65.7 → 78.5 → 77.1 → 82.7 → 91.4 de-spiked cases/day) have topped out, and the week ending 2026-08-23 comes in at **87.4 cases/day** on 5 of 7 observed days — landing squarely inside the 85–95/day band that last week's run pre-registered as *"would establish the plateau"*. Critically, and unlike the false turn three weeks ago, **the deceleration replicates on GitHub-mirror endpoints alone, with no reconstructed day anywhere in the arithmetic**: ×0.901/week for cases and ×0.869/week for deaths across 2026-08-15 → 08-20. But it is **one week**, worth only ≈1 σ of this series' weekly noise, and two ascertainment-independent indicators point the other way — suspect **isolation occupancy is at its outbreak maximum** (837 on 08-19; block mean 771 vs 646 a fortnight earlier) and the daily case counts have collapsed to **exactly Poisson dispersion around ~85/day**, the signature of a confirmation-throughput ceiling rather than a transmission plateau. The modal regime is therefore `plateau`, `continued_trend` falls from 0.45 → 0.33 at the nearest horizon, and `peak_decline` rises but stays below `plateau` at every horizon except +4 for cases.

---

## 1. Sources

### Outbreak figures — repository only (no current-outbreak figures taken from the web)

| Item | File | Provenance |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation | `data/processed/DRC_numerical_data_daily.csv` — 92 rows, 2026-05-14 → **2026-08-22** | INSP RDC national sitreps, mirrored via `INRB-UMIE/BDBV2026-Data`; per-day provenance in `data/processed/DRC_numerical_data_daily_metadata.json` |
| GitHub-mirror channel (fully parsed) | same metadata, `github.files[*]` | `latest_date` **2026-08-20**, `latest_value` **5,375** cases / **2,557** deaths / **1,167** recovered / **737** in isolation — matching the CSV row for 08-20 exactly. The mirror advanced 08-11 → 08-20 this week. |
| DRC case anchor | `DRC_numerical_data_daily.csv`, row `2026-08-21` | INSP sitrep **N°99**, `https://insp.cd/sitrep-n099-mvebdb-21-08-2026/` (PDF `https://insp.cd/wp-content/uploads/2026/08/99.pdf`), recorded as `insp_gap_fallbacks` in the metadata |
| DRC death anchor | same file, row `2026-08-22` | INSP sitrep **N°100**, `https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/` (PDF `https://insp.cd/wp-content/uploads/2026/08/100.pdf`), recorded as `insp_fallback` |
| Uganda daily confirmed-case series | `data/processed/uganda/numerical_data_uganda_cases.csv` — 66 rows, 2026-05-15 → **2026-07-28** | Uganda MoH dashboard |
| Uganda snapshot (deaths, contacts, admissions, imported/local split, testing, screening) | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` — rows dated 2026-07-21 and 2026-07-28 | Uganda MoH dashboard; `numerical_data_uganda_metadata.json` gives `dashboard_as_of_date = 2026-07-28`, `dashboard_updated_relative = "Updated 28 days ago"` |
| Documented INSP sitrep supersessions (revision-risk evidence) | `data/processed/outdated_INSP_reports.csv` — still **3** superseded reports; **no new supersession this week** | — |

Both series are national-authority sources (INSP RDC; Uganda MoH), so no WHO-vs-aggregator reconciliation was required. The two countries keep **separate anchors and separate reporting cadences**; the INSP daily sitrep and the MoH dashboard are never mixed onto a common date. All week-over-week comparisons are made on a **per-day rate basis**, never on raw weekly totals, so partially-observed weeks are not mixed with complete ones.

### Data-quality repairs made this run

The DRC file's last eleven days again required repair. The mechanism is now fully understood and the repair is **forced rather than inferred**:

1. **`2026-08-06` dropped as an extraction artifact** (unchanged from the last three runs). Its values (`cases 5, deaths 53, recovered 3`) are impossible for a cumulative series standing at 3,973/1,801 two days earlier. Metadata records sitrep N°84 with a changed PDF filename convention — the scraper read the wrong table.

2. **Constrained re-assignment of fallback-scraped tiles.** The metadata shows that the `insp.cd` fallback scraper records `grid_indicators_found` as `["…confirmed_cases", "…recovered_cases"]` on **every** fallback day regardless of which tiles it actually read — so the labels carry no information. The script therefore discards the labels and assigns each stray value to the **unique cumulative series into which it fits strictly between the nearest reliable observations on either side**, resolved iteratively so each day's tiles form a bijection. Every assignment came out unique:

   | date | tiles as filed | forced assignment |
   |---|---|---|
   | 08-12 / 13 / 14 | 4665 / 634 / 2184, 4727 / 749 / 2214, 4843 / 777 / 2272 | cases 4665/4727/4843; **deaths 2184/2214/2272**; 634/749/777 fit **no** cumulative series |
   | 08-16 | 5021, 1061 | cases 5021; recovered 1061 (labels happened to be right) |
   | 08-18 | 5208, 2476 | cases 5208; **deaths 2476** (recovered would have to be ≈1,120) |
   | **08-21** | 2606, 5458 | **deaths 2606; cases 5458** — the two tiles are swapped |
   | **08-22** | 2642, 1200 | **deaths 2642**; recovered 1200 — **no case value was scraped** |

   After repair all three cumulative series are strictly monotone (script: `monotone check cases / deaths / recovered: OK`). The residual `634 / 749 / 777` values fit no cumulative series; they are consistent in level and shape with *suspects in isolation* (570 on 08-11 → 730 on 08-15), but that series is not monotone so the match is a hypothesis, not a forced assignment, and nothing below depends on it.

3. **`2026-08-05` and `08-07` remain absent** for case/death purposes (08-05 carries only the investigation backlog, 14,673).

**Sensitivity — the repair does not drive any conclusion (§3.2c2).** The four rows dated 08-15, 08-17, 08-19 and 08-20 each carry four internally coherent indicators including isolation occupancy — the GitHub-mirror signature — and the metadata's mirror `latest_value` for 08-20 matches the CSV row exactly. The block **08-15 → 08-20 uses only mirror-parsed endpoints and no reconstructed day**, and it reproduces the entire deceleration: 94.0 → 86.0 cases/day (×0.901/week) and 52.33 → 46.40 deaths/day (×0.869/week). This is the single most important methodological difference from the false turn of three weeks ago, which rested on a single cumulative reading inside a reporting gap.

### Methods / parameters — from the literature, with citations

Verified by web search this run (accessed 2026-08-25):

| Parameter / method | Value used | Source |
|---|---|---|
| **Resurgence is fundamentally harder to detect than suppression** — upward R-changes need detection delays of order one generation interval, because resurgence is associated with lower and noisier case numbers | justifies loading `continued_trend` at +1 (8–9 d < one 15.3-d GI) and not over-reading either direction at the nearest horizon | Parag KV & Donnelly CA, *Fundamental limits on inferring epidemic resurgence in real time using effective reproduction numbers*, PLoS Comput Biol 2022;18(4):e1010004. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1010004 |
| **Window-free Rt estimation is more robust than sliding windows at low incidence and between waves**; sliding-window Rt embeds a smoothing assumption that lags true turns | reason the sluggish 14-day Cori Rt (still ≈1.20) is reported *alongside* — not instead of — the short-window block estimates, and why the two are reconciled explicitly in §3.3 rather than one being preferred | Parag KV, *Improved estimation of time-varying reproduction numbers at low case incidence and between epidemic waves*, PLoS Comput Biol 2021;17(9):e1009347. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1009347 ; https://pubmed.ncbi.nlm.nih.gov/34492011/ |
| **Nuisance changes in the background level (technical artifacts, seasonal effects) masquerade as epidemic change points and generate false alarms**; they must be modelled or removed before change-point detection | reason the contaminated stretch 2026-08-05…08-09 is **excluded** from every change-point search and every log-linear fit reported as governing | Juodakis J & Marsland S, *Epidemic changepoint detection in the presence of nuisance changes*, Statistical Papers 2022 (doi 10.1007/s00362-022-01307-x). https://pmc.ncbi.nlm.nih.gov/articles/PMC8977442/ ; https://arxiv.org/pdf/2008.08240 |
| **EVD epidemics show global exponential but local polynomial (sub-exponential) growth**; district-level curves are routinely sub-exponential | supports reading GGM `p` = 0.76 (cases) as growth-but-decelerating rather than as a turn | Chowell G et al., *The Western Africa Ebola virus disease epidemic exhibits both global exponential and local polynomial growth rates*. https://arxiv.org/pdf/1411.7364 |
| **Apparent plateaus in EVD confirmations can reflect diagnostic throughput constraints rather than true incidence decline** — in Liberia, 8 of 11 Ebola testing laboratories were closed as cases fell, and enhanced surveillance then produced an abrupt surge in demand; the May–Dec 2015 capacity intervention delivered an 8-fold increase in specimens tested and enabled timely detection of two subsequent clusters | the direct literature basis for the **confirmation-ceiling hypothesis** in §3.6, which is the main reason `reacceleration` is held at 0.15–0.17 for cases and `peak_decline` is discounted at the near horizons | *Enhancing laboratory capacity during Ebola virus disease (EVD) heightened surveillance in Liberia: lessons learned and recommendations*. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6675925/ |

Carried forward from earlier runs in this repository (cited there; used unchanged):

| Parameter / method | Value used | Source |
|---|---|---|
| EVD serial ≈ generation interval, gamma | mean 15.3 d, SD 9.3 d → shape a = 2.707, rate b = 0.1769 /d | WHO Ebola Response Team, NEJM 2014. https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 |
| R from growth rate r, gamma GI: `R = (1 + r/b)^a` | applied to every r below; the task's simple ~14-day-GI proxy `R = exp(14 r)` is tabulated alongside (they differ by <3 % near R = 1) | Wallinga & Lipsitch, Proc R Soc B 274:599–604 (2007). https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754 |
| Instantaneous Rt, renewal equation, Gamma(1,5) prior, 14-day sliding window | reported as "Cori Rt" | Cori et al., AJE 2013 (EpiEstim). https://mrc-ide.github.io/EpiEstim/articles/full_EpiEstim_vignette.html |
| Generalized-growth model `C'(t) = r·C(t)^p`, deceleration parameter **p** (1 = exponential, 0 = constant incidence); West-Africa district mean p = 0.59 | Poisson-MLE profile over p on the last 21 de-spiked days | Viboud, Simonsen & Chowell, Epidemics 2016. https://www.sciencedirect.com/science/article/pii/S1755436516000037 |
| Change-point detection on surveillance trends | single-split binary segmentation on log de-spiked daily incidence, min segment 8 d, RSS criterion + F-test p-value | Eales et al. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7616874/ |
| Trend classification from P(R > 1): Growing > 0.90; Likely growing 0.75–0.90; **Not changing 0.25–0.75**; Likely declining 0.10–0.25; Declining < 0.10 | applied to the bootstrap R distribution in §3.4 | CDC, MMWR 2024;73(46). https://www.cdc.gov/mmwr/volumes/73/wr/mm7346a3.htm |
| Reporting delay biases the most recent Rt/incidence downward; DRC EVD delays were long and shrank over the response; mature-phase Rt fluctuated around 0.9 | motivates the deficit/catch-up decomposition and the two-sided reallocation Monte-Carlo | *Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019*, Epidemics 26:128–133 (2019). https://www.sciencedirect.com/science/article/pii/S175543651830166X |
| Nowcasting occurred-but-not-yet-reported counts before reading a recent downturn | applied as the bounded reallocation sweep (§3.4) | Höhle & an der Heiden, Biometrics 2014. https://pubmed.ncbi.nlm.nih.gov/24930473/ |
| Rt varies substantially **between health zones** within a single DRC EVD epidemic | basis for the "national aggregation hides geography" caveat and for keeping `reacceleration` well above zero | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6807257/ |
| Onset-to-outcome in EVD ≈ 7.5 d; case→death notification lags of ~2–3 d | supports the near-simultaneous case/death behaviour seen here | https://pmc.ncbi.nlm.nih.gov/articles/PMC4707560/ |
| EVD can re-emerge from survivor persistence months to years later | keeps Uganda's `reacceleration` strictly above zero past the 42-day mark | https://www.frontiersin.org/journals/virology/articles/10.3389/fviro.2023.1227314/full |
| WHO end-of-outbreak rule: 42 d (2 × 21-d maximum incubation) after the last case | applied to Uganda | https://academic.oup.com/aje/article/190/4/642/5922782 |
| No licensed BDBV vaccine — Ervebo/rVSV-ZEBOV is *Zaire*-specific with unproven human cross-protection; BDBV's two prior outbreaks were small (Uganda 2007–08 ≈149; DRC Isiro 2012 = 38 confirmed) | no engineered truncation lever → longer shoulders and slower declines than vaccine-controlled EVD | https://cepi.net/bundibugyo-virus-what-it-and-what-it-not ; https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3532309/ ; https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4479598/ |

---

## 2. Framing

- **Affected countries (included): DRC, Uganda.**
- **DRC** — active national transmission at the highest level of the outbreak. Included.
- **Uganda** — included as a *contained-but-not-closed* chain. It is **not** an excluded "single imported/recovered case": the MoH snapshot shows 20 cumulative confirmed with **15 imported and 5 local** plus 2 deaths, i.e. genuine onward domestic transmission occurred. The chain is quiescent (last new confirmed case 2026-06-21; 0 current admissions; 0 active contacts; 821/831 listed contacts completed 21-day follow-up). The repo contains no record of a formal end-of-outbreak declaration, so it still counts.
- **Excluded:** none. No other country appears in `data/processed/`. (Had Uganda been only a single imported, recovered case it would have been excluded; the 5 local cases and 2 deaths rule that out.)

### Anchors

The DRC scrape captured **cases on 08-21 but not on 08-22**, and **deaths on 08-22 but not on 08-16**. The anchors are therefore metric-specific — using a single country anchor would discard one day of real data from one metric:

| country | metric | anchor_date | anchor value |
|---|---|---|---|
| DRC | cases | **2026-08-21** | **5,458** cumulative confirmed cases |
| DRC | deaths | **2026-08-22** | **2,642** cumulative confirmed deaths |
| Uganda | cases | 2026-07-28 | 20 cumulative confirmed cases |
| Uganda | deaths | 2026-07-28 | 2 cumulative deaths |

Supporting DRC values at the anchor: 1,200 recovered (08-22), 737 suspects in isolation (08-20), 14,673 suspects under investigation (08-05, **20 days stale**), 270 cumulative suspected cases (08-04, **21 days stale**).

### Horizons

Week-ending day verified as **Sunday** in code (`2026-08-30`.strftime → Sunday), matching the cadence used by every previous forecast in this repository. `forecast_date` 2026-08-25 is a Tuesday, so the next four Sunday week-endings on/after it are:

| horizon | horizon_date | weekday | days_from_anchor, DRC cases (08-21) | DRC deaths (08-22) | Uganda (07-28) |
|---|---|---|---|---|---|
| +1 | 2026-08-30 | Sunday | 9 | 8 | 33 |
| +2 | 2026-09-06 | Sunday | 16 | 15 | 40 |
| +3 | 2026-09-13 | Sunday | 23 | 22 | 47 |
| +4 | 2026-09-20 | Sunday | 30 | 29 | 54 |

Each horizon is a **point-in-time snapshot**: the regime at `horizon_date` versus the anchor trajectory. Paths that rise then fall back (or vice-versa) net to `plateau`. No monotonicity is imposed across +1→+4.

### 2.1 Operational definition of the four regimes (DRC), and an honest note on a degeneracy

Classification is by the **local weekly growth factor `G_k`** of the reported de-spiked curve in the week ending at the horizon, together with the **net log level change `N_k`** from now to the horizon:

| rule | regime | plain meaning |
|---|---|---|
| `G_k > 1.20` | `reacceleration` | growth markedly above the present pace |
| `G_k < 0.93` **and** `N_k < −0.06` | `peak_decline` | the peak is behind and the level is net below now |
| `0.97 ≤ G_k ≤ 1.20` **and** `N_k > 0.02` | `continued_trend` | the growth trajectory resumes/persists |
| otherwise | `plateau` | locally flat, **or** rose-then-fell-back / fell-then-recovered, netting to about the current level |

**The degeneracy, stated openly.** When the anchor state is itself close to flat — and this week's central estimate is `G_now ≈ 0.96` for cases, `≈ 0.93` for deaths — `continued_trend` ("the current regime persists") and `plateau` ("net near-zero change relative to now") describe nearly the same event, and the split between them becomes partly a labelling convention. The well-determined quantity is their **sum**; the decision-relevant quantities are `peak_decline`, `reacceleration`, and `any_substantial_change`.

I resolve the convention by the **direction of the multi-week trajectory**, which is what a reader means by "the current regime":

> **`continued_trend` = the epidemic remains on the growth trajectory it has held since 2026-06-28** — the terminal-week dip proves transient or is revised away, and the curve at the horizon is above the current level with a local weekly factor ≥ 0.97.
> **`plateau` = the levelling is confirmed and persists** — flat at roughly the current level without a sustained decline. *That is a genuine change of shape*, because this outbreak grew in every week from late June to mid-August.

This is consistent with the task's steer that "for a still-growing epidemic the salient change is plateau/peak". It also means `plateau` may already have begun at the anchor, which is precisely why it is the modal regime at +1 and why `any_substantial_change` is materially higher than last week's.

---

## 3. DRC — evidence and arithmetic

### 3.1 What the prior run predicted, and how it resolved

The 2026-08-18 run put the reference trajectory at ~94 cases/day growing ×1.08/week, set `continued_trend` at 0.45 for cases at 2026-08-23, and pre-registered two falsifiable indicators:

1. *"Does the week ending 2026-08-23 come in above ~94 cases/day de-spiked? … A reading of 85–95/day would establish the plateau. Below ~85/day would be the first real evidence for a peak."*
2. *"Isolation occupancy (570 on 08-11, range 570–716). A sustained fall below ~500 corroborates a genuine turn; a break back above ~750 signals renewed demand consistent with `reacceleration`."*

**Observed.**

| indicator | prediction band | outcome | verdict |
|---|---|---|---|
| week ending 08-23, de-spiked cases/day | >94 → growth; **85–95 → plateau**; <85 → peak | **87.4/day** (5 of 7 days observed; per-day rate basis) | **plateau band** |
| week ending 08-16 once complete | was read at 94.0/day on 6 of 7 days | **91.43/day** with 08-16 in | mild downward revision, also toward plateau |
| isolation occupancy | <500 → turn; **>750 → renewed demand** | **782 (08-17), 837 (08-19)** — outbreak maximum | **renewed-demand band, against the turn** |

The two indicators fired in **opposite directions**. That tension is the central feature of this week's read and is why `plateau` — not `peak_decline` — carries the mass.

### 3.2 Is the deceleration real this time? The reconstruction-free test

Three weeks ago a reported decline turned out to be a reporting deficit that was backfilled the next day. The governing test is therefore whether the deceleration survives when **no reconstructed day and no repaired column** enters the arithmetic.

```
(c2) RECONSTRUCTION-FREE: endpoints the GitHub mirror itself carries
CASES   block A 2026-08-09 -> 08-15 (6d):  94.00/d   block B 2026-08-15 -> 08-20 (5d):  86.00/d
        ratio 0.915   sep 6d   r = -0.01482/d   x0.901/wk   R_WL 0.789   halving 47d
DEATHS  block A 2026-08-09 -> 08-15 (6d):  52.33/d   block B 2026-08-15 -> 08-20 (5d):  46.40/d
        ratio 0.887   sep 6d   r = -0.02006/d   x0.869/wk   R_WL 0.722   halving 35d
```

The rows for 08-15, 08-17, 08-19 and 08-20 each carry four internally coherent indicators (cases, deaths, recovered, isolation) — the mirror signature — and the metadata's mirror `latest_value` for 08-20 is 5,375 / 2,557 / 1,167, matching the CSV exactly. **The deceleration does not depend on the repair.** It also does not depend on a reporting gap: every calendar day from 08-15 to 08-22 carries a report, so there is no hole of the kind that produced the false turn.

It replicates across every clean split of the fortnight:

| split | cases | deaths |
|---|---|---|
| 6 d vs 6/7 d (08-10..15 vs 08-16..21/22) | ×0.895/wk, R 0.78 | ×0.865/wk, R 0.71 |
| mirror-only (08-10..15 vs 08-16..20) | ×0.901/wk, R 0.79 | ×0.869/wk, R 0.72 |
| 5 d vs 5 d (08-12..16 vs 08-17..21) | ×0.945/wk, R 0.88 | — |
| 3 d vs 3 d (08-16..18 vs 08-19..21) | ×0.888/wk, R 0.76 | — |
| 6 d vs 5 d (08-12..17 vs 08-18..22) | — | ×0.898/wk, R 0.78 |
| 4 d vs 3 d (08-16..19 vs 08-20..22) | — | ×0.799/wk, R 0.58 |

**But the level is still near the outbreak maximum, and over multiple weeks the epidemic is still growing.** Straddling the whole contaminated 08-05…08-09 stretch with one block on each side:

```
(a) ARTIFACT-IMMUNE
CASES   shoulder 07-27..08-04 (9d): 79.00/d   post 08-10..08-21 (12d): 89.75/d
        ratio 1.136  sep 15d  r = +0.00851/d  x1.061/wk  R_WL 1.136  doubling 81d
DEATHS  shoulder 07-27..08-04 (9d): 40.44/d   post 08-10..08-22 (13d): 48.54/d
        ratio 1.200  sep 16d  r = +0.01140/d  x1.083/wk  R_WL 1.184  doubling 61d
```

So: **the level is 14 % (cases) / 20 % (deaths) above the late-July shoulder, but the momentum that produced that rise has stopped in the last 7–10 days.** That is the definition of a crest.

### 3.3 Cases — reconciling the fast and slow estimators

De-spiked weekly **rates** (per day, week-ending Sunday). The 2026-07-22 batch is de-spiked against a **symmetric** ±5-day local baseline of 79.5 cases/day → **excess 289 cases** (identical to all four previous re-estimations; a purely backward baseline would over-state the excess in a growing epidemic).

```
wk end 2026-06-28   36.50 /d   x1.065
wk end 2026-07-05   45.79 /d   x1.254
wk end 2026-07-12   48.43 /d   x1.058
wk end 2026-07-19   65.71 /d   x1.357    <- July surge
wk end 2026-07-26   78.51 /d   x1.195
wk end 2026-08-02   77.14 /d   x0.983    <- flat week
wk end 2026-08-09   82.71 /d   x1.072
wk end 2026-08-16   91.43 /d   x1.105    <- outbreak maximum (complete; was read 94.0 on 6/7 last week)
wk end 2026-08-23   87.40 /d   x0.956    <- 5 of 7 days observed
```

Log-linear fits on de-spiked daily incidence (contaminated days 08-05…08-09 removed per Juodakis & Marsland):

| window | n | r /d | 95 % CI | ×/wk | R_WL | R (14-d GI proxy) |
|---|---|---|---|---|---|---|
| last 14 d (excl) | 12 | **−0.00254** | [−0.0369, +0.0318] | 0.982 | **0.96** | 0.97 |
| last 21 d (excl) | 16 | +0.01151 | [−0.0049, +0.0279] | 1.084 | 1.19 | 1.17 |
| last 28 d (excl) | 23 | +0.00362 | [−0.0065, +0.0138] | 1.026 | 1.06 | 1.05 |
| last 35 d (excl) | 30 | +0.00609 | [−0.0011, +0.0133] | 1.044 | 1.10 | 1.09 |

Every CI contains zero. The **14-day local slope is flat-to-slightly-negative; the 3–5-week slope is +4 to +8 %/week.**

- **De-spiked Cori Rt (14-d sliding window):** 1.527 (07-26) → 1.374 (08-02) → 1.190 (08-09) → 1.173 (08-15) → 1.173 (08-18) → **1.205 (08-21)**. It has been **pinned at ~1.17–1.21 for three weeks and has not fallen further.**

  *Reconciling this with the ×0.90 block estimate is the crux of the read.* A sliding-window Cori estimator with a 15.3-day mean generation interval integrates roughly a fortnight of history and embeds a smoothing assumption that mechanically lags a genuine turn — exactly the limitation Parag (2021) identifies and that window-free estimators are designed to avoid. A curve that grew at R ≈ 1.2 until 08-15 and has been flat for six days will still return Cori Rt ≈ 1.2, because most of its window is the growth phase. **The two estimates are not in conflict; they are measuring different time-scales.** The honest summary is: *R was ~1.2 through mid-August and is ~0.95–1.0 over the last ten days, with the second figure resting on one week of data.*

- **GGM deceleration parameter, last 21 de-spiked days: p = 0.760** (r = 0.141), profile logL flat over p ≈ 0.6–0.9. Sub-exponential but clearly growing accumulation, above the West-Africa district mean of 0.59 — consistent with Chowell et al.'s "local polynomial growth" characterisation and **not** with a curve that has already turned.

- **Change points** (binary segmentation, log de-spiked daily incidence, min segment 8 d, contaminated days removed):

  | window | best split | r before → after | R before → after | RSS red. | F | p |
  |---|---|---|---|---|---|---|
  | from 2026-07-08 | **2026-07-26** | +0.0572 → **+0.0075** | 2.13 → **1.12** | 41 % | 12.71 | **0.0001** |
  | from 2026-07-01 | 2026-07-16 | +0.0118 → +0.0062 | 1.19 → 1.10 | 20 % | 5.45 | 0.0078 |
  | from 2026-06-21 | 2026-07-16 | +0.0135 → +0.0062 | 1.22 → 1.10 | 17 % | 5.27 | 0.0082 |
  | from 2026-07-15 | 2026-07-26 | +0.0508 → +0.0075 | 1.98 → 1.12 | 15 % | 2.54 | 0.0962 |

  The late-July break is confirmed and has firmed up (p = 0.0001 vs 0.0040 last week), and the post-break slope re-estimates at **+0.0075/d (R = 1.12)** — a step down in growth, not a turn. **No change point is detected in the terminal week**, and none *can* be: an 8-day minimum segment cannot place a break after ~2026-08-13 with data ending 08-21. Absence of a detected break here is a property of the estimator, not evidence against the turn.

**Read: crested. The multi-week regime is weak growth (R ≈ 1.06–1.19); the terminal 7–10 days read flat-to-mildly-declining (R ≈ 0.79–0.98). Best single description: a plateau at ~86–91 confirmed cases/day, the outbreak maximum, that is one week old.**

### 3.4 Uncertainty in the current read (Monte-Carlo) and trend classification

Poisson counting noise on both blocks, plus a **two-sided** bounded reallocation moved between them: the positive arm is residual backfill still owed to the terminal block; the negative arm is the symmetric risk that the terminal block was itself inflated by catch-up. Both modes are directly observed in this series. 300,000 draws.

| comparison | metric | weekly growth factor G, median [80 % CI] | R_WL median [80 % CI] | P(G<0.93) | P(0.93–1.00) | P(1.00–1.20) | P(G>1.20) | **P(R>1)** | MMWR band |
|---|---|---|---|---|---|---|---|---|---|
| terminal vs prior week | cases | **0.935** [0.772, 1.132] | 0.860 [0.530, 1.295] | 0.49 | 0.17 | 0.31 | 0.04 | **0.346** | **Not changing** |
| terminal vs prior week | deaths | **0.951** [0.763, 1.192] | 0.894 [0.513, 1.433] | 0.46 | 0.14 | 0.31 | 0.09 | **0.403** | **Not changing** |
| multi-week artifact-immune | cases | **1.061** [1.002, 1.126] | 1.135 [1.004, 1.281] | 0.00 | 0.09 | 0.91 | 0.00 | **0.910** | **Growing** |
| multi-week artifact-immune | deaths | **1.083** [1.012, 1.162] | 1.184 [1.027, 1.364] | 0.00 | 0.06 | 0.92 | 0.02 | **0.942** | **Growing** |

Applying the CDC MMWR 73(46) bands, the terminal week puts both metrics squarely in **"Not changing"** — the band's own name for a plateau. Last week the same classification read *Likely growing* (cases) and *Growing* (deaths). Note that P(R>1) = 0.35 is **not** evidence of decline; it is evidence of ambiguity centred just below the threshold.

**Weekly volatility (calibration input):** innovation SD of weekly log-growth **0.115 (cases)**, **0.222 (deaths)**; lag-1 autocorrelation −0.04 (cases), −0.44 (deaths). The terminal week's ln(0.895) = −0.111 is therefore **0.97 σ for cases** and ln(0.870) = −0.139 is **0.63 σ for deaths**. *Neither is a statistically established regime change on its own.* The strongly negative death autocorrelation again signals measurement-driven over-differencing.

### 3.5 Deaths

```
wk end 2026-07-05   20.21 /d   x1.258
wk end 2026-07-12   28.29 /d   x1.399
wk end 2026-07-19   35.43 /d   x1.253
wk end 2026-07-26   39.01 /d   x1.101
wk end 2026-08-02   38.57 /d   x0.989
wk end 2026-08-09   43.43 /d   x1.126
wk end 2026-08-16   51.64 /d   x1.189    <- outbreak maximum
wk end 2026-08-23   44.92 /d   x0.870    <- 6 of 7 days observed
```

- **Reconstruction-free block:** 52.33 → 46.40/day, ×0.869/wk, R_WL 0.72.
- **Artifact-immune multi-week:** 40.44 → 48.54/day, ×1.083/wk, R_WL 1.184, doubling 61 d.
- **Log-linear (excl contaminated):** last 14 d r = −0.0225 (×0.854, R 0.69); last 21 d ×0.950; last 28 d ×1.069; last 35 d ×1.059 (the only fit in the whole run whose CI excludes zero, and it is *positive*).
- **Cori Rt (14-d):** 1.555 (07-26) → 1.324 → 1.208 → 1.295 (08-15) → 1.252 (08-18) → 1.273 (08-21) → **1.266 (08-22)**. Pinned at ~1.25–1.30 and, like cases, lagging by construction.
- **GGM p = 0.210** (was 0.850 last week) — accumulation has fallen close to the constant-incidence boundary. This is the single strongest *within-metric* signal that the death curve has flattened.
- **Change points:** from 2026-07-08 the best split is **2026-08-13**, r +0.0218 → **−0.0071** (R 1.37 → 0.89), F = 4.76, **p = 0.0145**; from 07-15 the split is 08-02, +0.0048 → −0.0073, p = 0.042. A statistically supported downward break — but *evaluated at the end of the series*, which this repository demonstrated last week is optimistically biased (a −0.0346/d post-break slope re-estimated to +0.0136/d on the same segment with eleven more days).
- **Banked mortality at 2026-08-21:** 5,458 cases, 2,606 deaths, ~1,184 recovered → **1,668 unresolved (30.6 %)** at a **68.8 % CFR among resolved** outcomes; naive CFR 47.7 % (46.6 % on 08-11).

**The decisive death-specific confounder: outcome ascertainment slowed in the terminal week, in *both* directions.**

| block | deaths/d | recoveries/d | **resolved/d** | cases/d | unresolved pool growth |
|---|---|---|---|---|---|
| 08-05 → 08-11 | 46.7 | 20.3 | **67.0** | 84.7 | +17.7/d |
| 08-10 → 08-15 | 52.3 | 28.5 | **80.8** | 94.0 | +13.2/d |
| 08-16 → 08-22 | 45.3 | 22.9 | **68.1** | 85.5 | **+17.4/d** |

Deaths **and** recoveries fell together, from 80.8 to 68.1 resolved outcomes per day — back to exactly the 67.0/day that prevailed before. That pattern is a **registration-throughput signature, not a mortality signal**: the 08-09…08-15 window contains the catch-up bulge that inflated its own denominator, so part of the apparent ×0.87 death drop is the *previous* week being too high rather than this week being too low. Correcting for it, the honest death weekly factor is closer to **×0.93–0.95** than to ×0.87. Meanwhile the unresolved pool has grown every week (1,396 → 1,520 → 1,580 → 1,668) at a 68.8 % resolved-CFR, so **death backfill remains a live upside artifact**.

**Read: flattened, probably more than cases, but on noisier data and with a measured registration confound working in the same direction as the apparent decline.** The mandated "deaths regime-change ≤ cases regime-change" ordering is applied as a coherence constraint; here it is also independently justified — deaths carry twice the weekly noise (σ 0.222 vs 0.115), their terminal block is directly exposed to the registration slowdown quantified above, and their Cori Rt (1.27) sits *above* the case Rt (1.21).

Note again the persistent **lag anomaly**: the death change point (08-13 / 08-02) does not sit 1–3 weeks after the case change point (07-26). That is consistent with death-driven detection (post-mortem and community-death swabbing) and EVD's short ≈7.5-day onset-to-outcome interval.

### 3.6 Confounders and leading indicators (anchors 2026-08-21 / 08-22)

| Indicator | Reading | Direction |
|---|---|---|
| **Reconstruction-free replication of the deceleration** | ×0.901/wk (cases), ×0.869/wk (deaths) on mirror-only endpoints, 08-15 → 08-20; every calendar day 08-15…08-22 carries a report, so there is no gap of the kind that produced the false turn on 08-08 | **The strongest single force in this run, and the reason `plateau` overtakes `continued_trend`.** |
| **Suspects in isolation (occupancy) — at an OUTBREAK MAXIMUM** | 730 (08-15), 782 (08-17), **837 (08-19, outbreak record)**, 737 (08-20). Block means 697.0 (08-01…04) → 646.2 (08-08…11) → **771.5 (08-15…20)**, +19 % on a fortnight | **The strongest counter-signal.** Occupancy is ascertainment-independent of the lab pipeline: it measures how many suspects the response is physically isolating. It broke above the 750 threshold the prior run pre-registered as signalling renewed demand. A genuine transmission turn should show falling, not record, occupancy. |
| **Poisson-dispersion collapse in the terminal week** | daily case increments 08-16…08-21 = 76, 84, 103, 82, 85, 83 → mean 85.5, **index of dispersion 0.98** (exactly Poisson). Preceding blocks: 5.96 (08-10…15) and 4.58 (08-01…04) | **Suggests a confirmation-throughput ceiling.** An epidemiological process observed through a lumpy reporting system is normally over-dispersed; a sudden collapse to a tight Poisson band around ~85/day, *while suspect isolation hits a record*, is the signature of a saturated pipeline (the mechanism documented for Liberia, PMC6675925). If so, the "plateau" is partly a measurement ceiling and confirmations could break upward when capacity is relieved. Principal reason `reacceleration` is held at 0.15–0.17 for cases. |
| **Suspects under investigation (backlog)** | **14,673 on 2026-08-05 — 20 days stale.** Prior 21-d slope ×1.196/week | **The main unmeasurable upside.** A ~14,700-strong pipeline that was still growing at ×1.20/week when last observed keeps mechanical confirmation pressure on and makes another 07-22-style batch dump plausible in any given week. |
| **Suspected-case inflow** | **series ENDS 2026-08-04 at 270 — 21 days stale** | Corroboration still unavailable, for a fourth consecutive run. |
| **Outcome ascertainment** | resolved outcomes 80.8/d → 68.1/d; unresolved 1,580 → 1,668 (30.6 %); CFR among resolved 68.8 %; naive CFR 47.7 % | Registration slowdown works in the same direction as the apparent death decline → discount `peak_decline` for deaths, hold `reacceleration` for deaths above cases'. |
| **Scraper fragility remains chronic** | of sitreps N°94–N°100 (08-16 → 08-22), **four returned only 2 of 7 tiles with unusable labels** (08-16, 08-18, 08-21, 08-22), including a straight tile swap on 08-21 and a missing case value on 08-22 | **Persistent artifact risk in both directions.** Mitigated this week by the mirror advancing 08-11 → 08-20, which restored a fully-parsed channel over most of the anchor fortnight. |
| **Right-truncation** | the week ending 08-23 is 5 of 7 days (cases) and 6 of 7 (deaths), compared on a per-day rate basis | Mild. The prior week ending 08-16 was read at 94.0/d on 6 of 7 days and completed at 91.43/d — a −2.7 % revision, i.e. this series' partial weeks have recently run *slightly high*, not low. |
| **Series-specific precedent for a false turn** | the week ending 2026-08-09 was read at ×0.879 on 6 of 7 days and completed at **×1.072** | Direct base rate for over-reading a partial terminal week. It applies with less force here because that episode's mechanism was a mid-week reporting hole; this week has no gap. |
| **No formal supersession** | `outdated_INSP_reports.csv` unchanged at 3 rows | INSP corrects by same-week backfill more often than by republication, so supersession-watching is a weak early-warning channel. |
| **Missing report days** 05-15, 05-16, 06-12, 06-26, 06-28, 07-16, 07-28, 07-29, 08-05, 08-06, 08-07 | increments spread evenly across each gap span | daily noise only; the last 14 days are gap-free |
| **Regime-duration base rate in this outbreak** | June: 4 flat weeks (geo-mean ×1.04). Late June–mid Aug: 7 growth weeks. Current flat stretch: **1 week old** | Regimes here run ~4 weeks; a 1-week-old plateau is young and readily reversible in either direction |
| **No licensed BDBV vaccine or therapeutic** | Ervebo is *Zaire*-specific | The ring-vaccination lever that truncated recent DRC *Zaire* outbreaks is absent → **long shoulders are the realistic default**, which is a structural argument for `plateau` over `peak_decline` |

### 3.7 Two calibration anchors, and the forward simulation

**(a) Empirical within-outbreak base rate.** De-spiked weekly rate ratios for the 11 most recent weeks, classified with **this run's** bands:

| metric | ratios | `peak_decline` | `plateau` | `continued_trend` | `reacceleration` |
|---|---|---|---|---|---|
| cases | 1.127, 0.930, 1.065, 1.254, 1.058, 1.357, 1.195, 0.983, 1.072, 1.105, 0.956 | 0/11 = 0.00 | 2/11 = 0.18 | 7/11 = **0.64** | 2/11 = 0.18 |
| deaths | 1.717, 0.824, 1.500, 1.258, 1.399, 1.253, 1.101, 0.989, 1.126, 1.189, 0.870 | 2/11 = 0.18 | 0/11 = 0.00 | 4/11 = 0.36 | 5/11 = **0.45** |

This window is dominated by the growth phase, so it **overstates** `continued_trend` (cases) and `reacceleration` (deaths) for a cresting outbreak. It is nevertheless the right anchor for the *shortest* horizon, where little genuinely new transmission information can land. The death row is the empirical basis for keeping death `reacceleration` above case `reacceleration` at every horizon.

**(b) Forward regime simulation** (400,000 paths): `g_{t+1} = μ + 0.6(g_t − μ) + ε`, ε ~ N(0, σ²) with σ = 0.125 (cases) / 0.190 (deaths) from the measured innovation volatility; `g_0` ~ N(log 0.98, 0.070) for cases and N(log 0.95, 0.095) for deaths from §3.4; `μ` ~ N(log 0.97, 0.13–0.14) per week — centred just below flat, wide enough to span sustained growth and sustained decline. Reporting overlay on the weekly level and on the local factor: iid N(0, 0.05²), plus a **batch dump** (p = 0.08/week, ×1.20–1.60) and a **reporting deficit** (p = 0.10/week, ×0.72–0.88) — both modes directly observed in this series (07-22 and 08-08). Endpoint classification uses the §2.1 rules.

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases: continued / plateau / peak_decline / reaccel | 0.24 / 0.30 / 0.33 / 0.14 | 0.21 / 0.27 / 0.36 / 0.16 | 0.20 / 0.27 / 0.36 / 0.17 | 0.19 / 0.28 / 0.36 / 0.18 |
| deaths | 0.20 / 0.22 / 0.40 / 0.18 | 0.16 / 0.23 / 0.40 / 0.21 | 0.15 / 0.24 / 0.38 / 0.23 | 0.14 / 0.25 / 0.37 / 0.24 |

**Three deliberate departures from the simulation in the final numbers.**

1. **`continued_trend` is raised at every horizon**, most at +1 (0.33 vs 0.24 for cases). The +1 horizon is 8–9 days from the anchor — **under one EVD generation interval (15.3 d)** — and Parag & Donnelly (2022) show that inferring a change in direction requires delays of order one generation interval, so genuinely little new transmission information can land by +1 and the empirical base rate (0.64) deserves real weight there. Two evidential forces push the same way: the record isolation occupancy, and the ceiling hypothesis, under which the flat top is a measurement artifact that could break upward. At +4 (29–30 d ≈ 2 GI) the simulation deserves more weight, so the gap narrows (0.24 vs 0.19).

2. **`peak_decline` is cut hard at the near horizons** (0.21 vs the simulation's 0.33 at +1). The simulation's `g_0` and `μ` are both centred below 1, which mechanically manufactures sustained declines; but `peak_decline` requires a **sustained** decline, the evidence for a decline is one week at ≈1 σ, the sluggish Rt is still 1.20, the multi-week estimate is +6 %/week with P(R>1) = 0.91, occupancy is at a record, and the absence of a BDBV vaccine means declines here should be slow. It is allowed to rise steeply with horizon (to 0.32 at +4) because an epidemic at R ≈ 0.95–1.0 genuinely can establish a decline within a month.

3. **`plateau` is raised to be the modal or co-modal regime at +1 through +3.** Cori Rt has descended to ~1.2 and stalled there for three weeks; the MMWR band for the terminal week is literally *"Not changing"*; this outbreak already ran a 4-week flat regime in June; national aggregation across health zones with heterogeneous Rt is itself a plateau-generating mechanism; and there is no vaccine lever to truncate the shoulder. `plateau` is deliberately **non-monotone** (cases 0.29 → 0.30 → 0.30 → 0.29): it rises as the levelling consolidates, then eases at +4 as more paths resolve out of flatness into an established decline.

### 3.8 Balance of forces, DRC

**Toward `plateau`**
- The deceleration replicates on mirror-only endpoints with no reconstructed day (×0.901 cases, ×0.869 deaths) and across all six clean splits of the fortnight.
- No reporting gap anywhere in 08-15…08-22, so the mechanism that produced the false turn on 08-08 is absent.
- The prior run's own pre-registered plateau band (85–95 cases/day) fired at 87.4/day.
- MMWR trend band for the terminal week: **"Not changing"** for both metrics.
- Death GGM p collapsed from 0.85 to 0.21 — near-constant-incidence accumulation.
- No licensed BDBV vaccine → no engineered truncation → long shoulders are the structural default.
- The outbreak already demonstrated a 4-week flat regime in June.

**Toward `continued_trend` (growth resumes / the dip is revised away)**
- Isolation occupancy at an **outbreak maximum** (837 on 08-19; block mean 771 vs 646 a fortnight earlier) — the response is isolating more suspects than ever.
- The multi-week artifact-immune estimate is still ×1.06 (cases) / ×1.08 (deaths) with P(R>1) = 0.91 / 0.94.
- Cori Rt has been pinned at 1.17–1.21 (cases) and 1.25–1.30 (deaths) for three weeks.
- Case GGM p = 0.76 — sub-exponential but unambiguously growing accumulation.
- Every change-point window returns a **positive** post-break slope for cases (R ≈ 1.10–1.12).
- The terminal week is 0.97 σ (cases) / 0.63 σ (deaths) of weekly noise — not an established regime change.
- Series precedent: a partial week already read ×0.879 once and completed at ×1.072.
- Empirical base rate: 7 of the last 11 case weeks landed in the `continued_trend` band.

**Toward `reacceleration`**
- The confirmation-ceiling signature (index of dispersion 0.98 around a tight ~85/day band while occupancy hits a record) — if capacity is the binding constraint, relieving it produces a step up with no transmission change.
- The ~14,700 investigation backlog, last seen growing at ×1.20/week and now 20 days unobserved; the 07-22 batch-dump precedent (+289 excess cases in one day).
- Chronic scraper fragility (4 of the last 7 sitreps returned 2 usable tiles) can manufacture an apparent surge as easily as an apparent dip.
- National aggregation hides between-health-zone Rt heterogeneity; a national plateau can coexist with an igniting zone.
- Death-specific: 1,668 unresolved confirmations at a 68.8 % resolved-CFR with outcome registration running 17.4/day behind case confirmation → live backfill risk.

**Toward `peak_decline`**
- Both metrics' terminal-week point estimates are below 1 (R_WL 0.79 / 0.72) and agree across every split.
- The death change point at 2026-08-13 is significant at p = 0.0145 with a negative post-break slope.
- The response is over three months old; DRC EVD Rt has historically settled near 0.9 once a response matures.
- Deaths + recoveries together are now resolving 1,668 banked cases, mechanically eroding the active pool.

**Net.** `plateau` is the modal single state at +1 through +3 for cases and at +2/+3 for deaths; `continued_trend` remains the largest single regime for deaths at +1. By +4 the mass is spread almost evenly across a persisting plateau, an established decline, and a resumed climb — the honest description of an epidemic at the top of its curve with a fragile reporting pipeline and no vaccine lever.

**DRC probabilities**

| metric | horizon | horizon_date | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|---|---|
| cases | +1 | 2026-08-30 | 0.33 | **0.29** | 0.21 | 0.17 | **0.67** |
| cases | +2 | 2026-09-06 | 0.28 | **0.30** | 0.26 | 0.16 | **0.72** |
| cases | +3 | 2026-09-13 | 0.25 | **0.30** | 0.30 | 0.15 | **0.75** |
| cases | +4 | 2026-09-20 | 0.24 | 0.29 | **0.32** | 0.15 | **0.76** |
| deaths | +1 | 2026-08-30 | **0.36** | 0.25 | 0.19 | 0.20 | **0.64** |
| deaths | +2 | 2026-09-06 | 0.30 | 0.27 | 0.24 | 0.19 | **0.70** |
| deaths | +3 | 2026-09-13 | 0.27 | **0.28** | 0.27 | 0.18 | **0.73** |
| deaths | +4 | 2026-09-20 | 0.26 | 0.27 | **0.29** | 0.18 | **0.74** |

Deaths carry lower `any_substantial_change` than cases at every horizon (lag constraint, honoured exactly) but a **higher `reacceleration`** component at every horizon (0.20/0.19/0.18/0.18 vs 0.17/0.16/0.15/0.15), justified by the measured outcome-registration slowdown, the 1,668 unresolved confirmations at a 68.8 % resolved-CFR, the Monte-Carlo P(G>1.20) of 0.09 for deaths versus 0.04 for cases, and the empirical death base rate of 5/11 weeks in the `reacceleration` band.

---

## 4. Uganda — evidence and arithmetic

### 4.1 State at anchor (2026-07-28) — unchanged for a fourth consecutive run

- Cumulative confirmed **20**; deaths **2**; recoveries **18**; **current admissions 0**; **active contacts under follow-up 0**; **821 of 831** listed contacts completed 21-day follow-up.
- Days with new confirmed cases: 05-15 (1), 05-24 (3), 05-25 (2), 05-26 (1), 05-29 (2), 06-02 (6), 06-04 (1), 06-05 (3), **06-21 (1)**. Nothing since.
- **37 days of observed zero incidence to the anchor; 65 days from the last case to `forecast_date`.**
- **06-21 + 42 d = 2026-08-02** — the WHO end-of-outbreak threshold was crossed **23 days before `forecast_date`**.
- Split **15 imported / 5 local** — importation from DRC is the dominant mechanism, not sustained domestic transmission.
- Surveillance at the last update: 604 alerts (594 verified), 3,525 persons tested, 5,465 travellers screened.
- **The dashboard has still not advanced.** `dashboard_as_of_date` remains 2026-07-28; `dashboard_updated_relative` has moved 7 → 10 → 21 → **28 days ago** across four runs. The 07-21 and 07-28 snapshot rows carry identical values for every field except `total_persons_tested` (2,482 → 3,525). This is now a **28-day blind gap**.

**Read: quiescent, well past the formal closure threshold, with a widening information gap.** For a chain in this state the salient regime change is `reacceleration` (renewed sustained transmission), not plateau or peak.

### 4.2 Importation / renewal hazard arithmetic

- Overall: 15 imported cases over the 74-day series = 0.203/day, but importation is entirely front-loaded (nothing since 06-21).
- Quiescent-period estimate, Jeffreys posterior given **0 events in the 37 observed zero days**: λ = 0.5/37 = **0.01351/day**.

| horizon | days from forecast_date | P(≥1 new case) from forecast_date | days from anchor | P(≥1) from anchor | P(chain still transmitting at horizon) |
|---|---|---|---|---|---|
| +1 (08-30) | 5 | 0.065 | 33 | 0.360 | 0.090 |
| +2 (09-06) | 12 | 0.150 | 40 | 0.418 | 0.104 |
| +3 (09-13) | 19 | 0.226 | 47 | 0.470 | 0.118 |
| +4 (09-20) | 26 | 0.296 | 54 | 0.518 | 0.129 |

The from-anchor column includes the 28-day blind gap, allowing for a case that has already occurred but is not yet in the repository. The 0.25 conversion to "a chain still transmitting" is anchored on Uganda's realised 5-local : 15-imported split and on 821/831 contacts having completed follow-up with 0 active contacts.

**Two adjustments in opposite directions this week.** (i) DRC's cross-border pressure remains **high in level** (~86–88 confirmed/day, the outbreak maximum) but is **no longer compounding** — last week it was read as growing again, this week as crested. That is a modest downward revision to importation pressure relative to last week. (ii) Against it, the blind gap has widened from 21 to 28 days.

Crucially, **P(≥1 case) ≠ P(reacceleration)**. Each horizon is an endpoint snapshot: a single imported case detected and ring-fenced inside the window nets to `plateau` (a low non-zero level) or reverts to `continued_trend` (back at zero); a blip knocked down nets to `peak_decline`. Only a *sustained* renewed chain still transmitting at the horizon counts as `reacceleration`, so the final `reacceleration` values sit at ≈0.6× the "chain still transmitting" column.

### 4.3 Balance of forces, Uganda

**Toward `reacceleration`**
- DRC incidence is at its outbreak maximum in level (~86–88 confirmed/day) and the epidemic next door has already exported 15 cases to Uganda.
- 15 of Uganda's 20 cases were imported; travel volumes are substantial (5,465 screened).
- 18 survivors — EVD persistence in immune-privileged sites has seeded flare-ups months to years after apparent control.
- No licensed BDBV vaccine to protect responders or rings.
- **The dashboard is 28 days stale** — a recent event would not appear in the repo. This is the main reason +1 is not lower.

**Toward continued quiescence**
- 65 days > the 42-day WHO threshold with zero known cases; the known chain is closed by the formal criterion, 23 days ago.
- Zero active contacts, zero admissions, 821/831 follow-ups completed — no known live chain anywhere.
- Testing rose between the two snapshots (2,482 → 3,525 persons tested) while cases stayed at 20, so the zeros are informative rather than a reporting vacuum.
- DRC's growth has stalled, so importation pressure is no longer compounding.

**Net:** `continued_trend` (stay at zero, plausibly with a formal closure inside the window) dominates and is set **slightly stronger at matched calendar dates** than last week — 0.90 vs 0.88 at 2026-08-30, 0.88 vs 0.86 at 09-06, 0.86 vs 0.84 at 09-13 — because seven further days have elapsed with zero cases (65 total, 23 past the threshold) and DRC is no longer accelerating. That gain is deliberately kept to +0.02, not more, because the blind gap widened to 28 days. Nothing is set to 0.00: the epidemic next door is large and at its maximum level.

**Uganda probabilities**

| metric | horizon | horizon_date | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|---|---|
| cases | +1 | 2026-08-30 | **0.90** | 0.04 | 0.01 | 0.05 | **0.10** |
| cases | +2 | 2026-09-06 | 0.88 | 0.05 | 0.01 | 0.06 | **0.12** |
| cases | +3 | 2026-09-13 | 0.86 | 0.05 | 0.02 | 0.07 | **0.14** |
| cases | +4 | 2026-09-20 | 0.85 | 0.05 | 0.02 | 0.08 | **0.15** |
| deaths | +1 | 2026-08-30 | **0.97** | 0.01 | 0.01 | 0.01 | **0.03** |
| deaths | +2 | 2026-09-06 | 0.96 | 0.02 | 0.01 | 0.01 | **0.04** |
| deaths | +3 | 2026-09-13 | 0.94 | 0.02 | 0.01 | 0.03 | **0.06** |
| deaths | +4 | 2026-09-20 | 0.93 | 0.02 | 0.01 | 0.04 | **0.07** |

Uganda deaths are held well below Uganda cases: a death requires a new case first plus time to a fatal outcome, and Uganda's realised CFR is 2/20 = 10 % (18 recoveries) versus DRC's 47.7 % — reflecting early detection and supportive care in a chain under active management throughout.

---

## 5. Confounder assessment — could the *plateau* read itself be an artifact?

Applying the same scepticism to this week's plateau read that the growth read got last week:

| candidate artifact | assessment |
|---|---|
| **A reporting deficit in the terminal week (the 08-08 failure mode repeating)** | **Largely excluded.** That episode required a multi-day reporting gap; here every calendar day 08-15…08-22 carries a report, and the deceleration replicates on mirror-only endpoints (08-15 → 08-20) that need no repair at all. Residual risk is priced by the negative arm of the two-sided reallocation. |
| **A confirmation-throughput ceiling masquerading as a plateau** | **Live and unresolved — the largest confounder this week.** Index of dispersion 0.98 across 08-16…08-21 (exactly Poisson around 85.5/day) versus 5.96 and 4.58 in the two preceding blocks, *while* isolation occupancy hits an outbreak record of 837. This is the Liberia mechanism (PMC6675925). It cannot be tested because the backlog series stops on 08-05. Weighted into `reacceleration` (0.15–0.17 for cases) and into the raised `continued_trend`, not into `plateau`. |
| **The prior week being too high rather than this week too low** | **Partly true, and it argues the same way.** The 08-09…08-15 block contains the residual of the 08-09 catch-up: its outcome-registration rate (80.8/day) is 20 % above the 67–68/day that prevailed both before and after. Correcting for it puts the death weekly factor nearer ×0.93–0.95 than ×0.87 — i.e. a shallower turn, favouring `plateau` over `peak_decline`. |
| **The column repair fabricating the deceleration** | **Excluded.** The mirror-only block 08-15 → 08-20 uses no repaired value and gives ×0.901 (cases) / ×0.869 (deaths). |
| **Right-truncation of the terminal week** | Mild, and recently biased the *other* way: the week ending 08-16 read 94.0/day on 6 of 7 days and completed at 91.43/day. All comparisons are on a per-day rate basis. The missing 08-22 case value is the one genuine hole; if it comes in high the case weekly factor moves toward 1.0. |
| **A batch dump inside 08-16…08-21** | None. Daily increments 76, 84, 103, 82, 85, 83 — the flattest stretch of the outbreak. |
| **De-spiking mis-specification** | The 07-22 excess (289 cases / 197 deaths) is stable across five independent re-estimations and now uses a symmetric baseline; it sits four weeks before the anchor and cannot drive the current read. |
| **Change-point over-fitting at the series end** | Explicitly discounted. The death break at 08-13 (p = 0.0145) is reported but not treated as a reliable estimate of the current slope, following last week's concrete demonstration that end-of-series post-break slopes flip sign with more data. |

**Conclusion.** The plateau read rests on two independent, fully-parsed cumulative endpoints (the GitHub mirror at 08-15 and 08-20), a gap-free anchor fortnight, and agreement across every clean split and both metrics. It is materially more robust than the decline read of three weeks ago. **The residual risk is concentrated in confirmation capacity, not in arithmetic** — and confirmation capacity is exactly what the repository can no longer measure, because the suspect-inflow and backlog series have been stale for three weeks.

---

## 6. Material revisions versus the 2026-08-18 prior

Comparing at **matched calendar dates** (the prior's +2/+3/+4 are this run's +1/+2/+3):

| date | metric | prior `continued` | now | prior `plateau` | now | prior `peak_decline` | now | prior `any` | now |
|---|---|---|---|---|---|---|---|---|---|
| 2026-08-30 | DRC cases | 0.35 | **0.33** | 0.25 | **0.29** | 0.23 | **0.21** | 0.65 | **0.67** |
| 2026-09-06 | DRC cases | 0.30 | **0.28** | 0.28 | **0.30** | 0.26 | 0.26 | 0.70 | **0.72** |
| 2026-09-13 | DRC cases | 0.27 | **0.25** | 0.27 | **0.30** | 0.31 | **0.30** | 0.73 | **0.75** |
| 2026-08-30 | DRC deaths | 0.40 | **0.36** | 0.21 | **0.25** | 0.17 | **0.19** | 0.60 | **0.64** |
| 2026-09-06 | DRC deaths | 0.34 | **0.30** | 0.24 | **0.27** | 0.22 | **0.24** | 0.66 | **0.70** |
| 2026-09-13 | DRC deaths | 0.30 | **0.27** | 0.25 | **0.28** | 0.26 | **0.27** | 0.70 | **0.73** |
| 2026-08-30 | Uganda cases | 0.88 | **0.90** | 0.05 | 0.04 | 0.01 | 0.01 | 0.12 | **0.10** |
| 2026-09-13 | Uganda cases | 0.84 | **0.86** | 0.06 | 0.05 | 0.02 | 0.02 | 0.16 | **0.14** |

**This is a continuity-preserving update, not a reversal.** `any_substantial_change` rises 2–4 points for DRC and the composition shifts into `plateau` (+0.03 to +0.04 at every matched date and both metrics), out of `continued_trend`. `peak_decline` is left almost unmoved for cases and raised only ~2 points for deaths, despite terminal-week point estimates well below 1 — because the reference trajectory moved with the evidence: last week "growth" was the baseline and flat was the change; this week "flat" is the baseline and the salient remaining question is whether flat becomes decline.

What actually changed in the evidence:

| | prior run (anchors 08-15) | this run (anchors 08-21 / 08-22) |
|---|---|---|
| de-spiked weekly rate ratio, cases | ×1.136 (6 of 7 days) | **×0.956** (5 of 7 days); the 08-16 week completed at ×1.105, revised down from ×1.136 |
| governing growth estimate, cases | R_WL 1.18 (artifact-immune block) | **R_WL 0.79 terminal week / 1.14 multi-week** |
| 14-day log-linear r, cases (excl contaminated) | +0.0392/d | **−0.0025/d** |
| MMWR trend band, cases | *Likely growing* (P(R>1) = 0.895) | **Not changing** (P(R>1) = 0.346) |
| MMWR trend band, deaths | *Growing* (P(R>1) = 0.962) | **Not changing** (P(R>1) = 0.403) |
| GGM p, deaths | 0.850 (near-exponential) | **0.210** (near-constant incidence) |
| death change point | 07-28, post-break **+0.0266/d** (R 1.46) | **08-13, post-break −0.0071/d (R 0.89)**, p = 0.0145 |
| isolation occupancy | "block mean ×0.927, mildly down" | **771.5 block mean, 837 outbreak record — up 19 %** |
| outcome ascertainment | recoveries 30.5/d vs deaths 49.2/d, converging | **resolved outcomes fell 80.8 → 68.1/day; unresolved pool +17.4/day** |
| repair status | deaths/recovered swap **inferred** on 3 days | assignment **forced** by unique monotone bracketing on 7 days; the mirror advanced 08-11 → **08-20**, restoring a repair-free channel |

**Lesson carried forward and applied.** The 08-11 run over-read a partial terminal week that sat astride a reporting gap. This run therefore (i) required the terminal-week result to replicate on endpoints that need no repair, (ii) verified there is no reporting gap in the anchor fortnight, (iii) removed the contaminated stretch before every change-point search, and (iv) still discounted the result to a *plateau* rather than a *decline*, because one week is ≈1 σ of this series' weekly noise and two ascertainment-independent indicators point the other way.

---

## 7. Leading indicators to watch

1. **Does the week ending 2026-08-30 come in below ~85 cases/day de-spiked?** Two consecutive sub-85 weeks would be the first genuine evidence for a peak and would push `peak_decline` above `plateau` at +2 and +3. A reading of 85–95/day confirms the plateau and would raise `plateau` toward 0.35. Above ~95/day means the terminal dip was noise or a ceiling effect, and `continued_trend` returns above 0.45. **Check first whether the case tile is scraped at all** — it was missed on 08-22.
2. **Isolation occupancy (730–837 over 08-15…08-19, an outbreak record).** This is the single cleanest ascertainment-independent discriminator available. A fall back below ~700 corroborates a genuine turn; sustained readings above 800 while confirmations stay at ~85/day would confirm the **confirmation-ceiling** hypothesis and make a step-up in reported cases likely without any transmission change.
3. **The suspected-case inflow and investigation-backlog series (stale since 2026-08-04 / 08-05, now 20–21 days).** Their return is the most valuable new information available anywhere in this system: a falling backlog with flat confirmations means the pipeline is clearing (mechanical decline ahead, no transmission change); a backlog still growing at ×1.20/week keeps a batch dump likely and directly tests the ceiling hypothesis.
4. **Daily-increment dispersion.** If the index of dispersion stays near 1.0 with a mean pinned at ~85/day for another week, the ceiling reading strengthens sharply. If dispersion returns to 3–6 while the mean falls, the decline is real.
5. **Outcome ascertainment (resolved outcomes 68.1/day vs cases 85.5/day; 1,668 unresolved, 30.6 %).** A rebound in registered deaths + recoveries would show the terminal death dip was backfill lag; continued divergence keeps death `reacceleration` justified at 0.18–0.20.
6. **Cori Rt crossing below 1.05 for cases.** It has been pinned at 1.17–1.21 for three weeks. Because it lags by construction, it should fall through 1.1 within ~2 weeks *if* the terminal-week deceleration is real; if it does not, the deceleration was an artifact.
7. **Sitrep parse integrity.** Four of sitreps N°94–N°100 returned only 2 usable tiles, including a straight tile swap (08-21) and a missing case value (08-22). Watch whether the GitHub mirror (`INRB-UMIE/BDBV2026-Data`, now advanced to 2026-08-20) keeps pace — it is the only channel that needs no repair.
8. **Uganda:** any single new confirmed case; any non-zero "active contacts under follow-up"; **whether the dashboard resumes updating at all** (28 days stale); and whether a formal end-of-outbreak declaration (eligible since 2026-08-02) is issued — which would remove Uganda from the affected-country list in a future run.

## 8. Key uncertainties

- **Is the plateau a transmission plateau or a confirmation ceiling?** This is the dominant uncertainty. Exactly-Poisson daily counts pinned at ~85/day, coinciding with record isolation occupancy, is the classic signature of a saturated diagnostic pipeline (Liberia, PMC6675925), and the two series that would settle it — suspect inflow and the 14,673-strong investigation backlog — have been stale for three weeks. If it is a ceiling, the true incidence may still be rising and reported cases will step up when capacity is relieved. This is why `reacceleration` is held at 0.15–0.17 (cases) and `continued_trend` is raised above the simulation at every horizon.
- **One week is not a regime.** The terminal-week deceleration is 0.97 σ (cases) and 0.63 σ (deaths) of this series' measured weekly volatility. It replicates across splits and on repair-free endpoints, but replication across overlapping splits of the *same* week is not independent confirmation. A single further week resolves this.
- **The `plateau` / `continued_trend` boundary is a convention, not a measurement.** With `G_now ≈ 0.96`, these two labels describe nearly the same event; §2.1 states the convention used (direction of the multi-week trajectory) and the reader should treat their **sum** (0.62 at +1 for cases, falling to 0.53 at +4) as the well-determined quantity.
- **Fast and slow estimators disagree by construction.** Cori Rt says 1.21; the terminal-week block says 0.79. Both are correct for their time-scale. Anyone quoting a single "current Rt" for this outbreak should say which window they mean.
- **Change-point tests at the end of a series are optimistically biased** — demonstrated concretely in this repository last week, where a post-break slope flipped from −0.0346/d to +0.0136/d on the same segment with eleven more days. The death break at 2026-08-13 (p = 0.0145) is reported for completeness and deliberately not treated as a current-slope estimate.
- **The tile re-assignment is forced but not documented by the source.** Every value's placement is the unique one consistent with monotone bracketing, and no conclusion depends on any repaired day (§3.2 c2), but the residual `634 / 749 / 777` values on 08-12…08-14 remain officially unexplained.
- **Case→death lag appears near zero here** (change points 07-26 vs 08-13/08-02 is a 2-to-3-week lag for the first pairing but the death Rt sits *above* the case Rt; 68.8 % CFR among resolved; death-driven confirmation; EVD onset-to-outcome ≈ 7.5 d). The mandated "deaths ≤ cases" ordering is applied as a coherence constraint and is independently justified this week by the death series' higher noise and its measured registration confound.
- **National aggregation hides geography.** Published DRC EVD analyses show substantial between-health-zone variation in Rt; a national plateau can conceal an igniting zone. Nothing in `data/processed/` resolves health-zone detail — a principal reason `reacceleration` is never below 0.15 for DRC.
- **No licensed Bundibugyo vaccine or therapeutic**, so the ring-vaccination lever that truncated recent DRC *Zaire* outbreaks is unavailable. Declines here should be expected to be slower and plateaus longer than in vaccine-controlled EVD outbreaks — a structural argument for `plateau` over `peak_decline` throughout.
- **Uganda's zeros are almost certainly real** (3,525 persons tested, 594 verified alerts, 821 completed follow-ups at the last update, and testing rose between the two snapshots while cases did not), but the dashboard has been static for 28 days, so a very recent event would not appear in the repository. Conversely, a static dashboard is itself only weak evidence that nothing has happened.
- **Uganda may already be formally closed.** It became eligible for an end-of-outbreak declaration on 2026-08-02; the repo shows no declaration, so it is retained as affected. If one has been issued, the Uganda rows should be read as the probability of a *post-declaration flare-up*.
- Two-decimal rounding is applied after the coherence constraints, so all identities hold exactly at the ±0.01 tolerance.

## 9. Self-check (run by `scripts/write_turning_point_forecast_2026-08-25.py`, OVERALL: PASS)

- `continued_trend + any_substantial_change = 1` at every (country, metric, horizon) — **PASS** (16/16)
- `any_substantial_change = plateau + peak_decline + reacceleration` (±0.01) — **PASS** (16/16)
- all probabilities in [0,1] and strictly interior (min 0.01, max 0.97; no 0.00 / 1.00) — **PASS**
- deaths `any_substantial_change` ≤ cases `any_substantial_change` at every horizon, per country — **PASS** (DRC 0.64/0.70/0.73/0.74 ≤ 0.67/0.72/0.75/0.76; Uganda 0.03/0.04/0.06/0.07 ≤ 0.10/0.12/0.14/0.15)
- 40 rows per country, 80 total; header matches the required schema — **PASS**
- horizon dates are the four consecutive Sundays on/after `forecast_date` (2026-08-30, 09-06, 09-13, 09-20); `days_from_anchor` = 9/16/23/30 (DRC cases, anchor 08-21), 8/15/22/29 (DRC deaths, anchor 08-22), 33/40/47/54 (Uganda, anchor 07-28) — **PASS**
- no monotonicity imposed across horizons — DRC `plateau` deliberately peaks in the middle and eases at +4 for both metrics (cases 0.29 → 0.30 → 0.30 → 0.29; deaths 0.25 → 0.27 → 0.28 → 0.27); `reacceleration` decays with horizon for DRC while rising for Uganda; each value is an endpoint comparison against the anchor trajectory
- every outbreak figure traces to `data/processed/`; the 2026-08-06 row is excluded as a documented extraction artifact and the seven fallback-scraped days are re-assigned by a forced, sensitivity-tested monotone-bracket procedure whose result is reproduced without any repaired value; every imported method/parameter carries a URL in §1
