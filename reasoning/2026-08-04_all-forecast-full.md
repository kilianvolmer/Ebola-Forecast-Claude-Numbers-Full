# 2026 Bundibugyo EVD outbreak (DR Congo + Uganda) — complete forecast set

**forecast_date: 2026-08-04** · single combined pass · all five deliverables generated from ONE
shared Monte-Carlo frame (200,000 draws, seed 20260804) so that they are mutually coherent by
construction.

Scripts (in-repo, `2026-08-04` + `all` labelled so they cannot collide with the concurrent
single-target agents):

| script | role |
|---|---|
| `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/all_forecast_evidence_2026-08-04.py` | reads `data/processed/`, builds the de-spiked weekly series and all growth / CFR / surveillance diagnostics quoted below |
| `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/all_forecast_full_2026-08-04.py` | the shared Monte-Carlo frame; writes all five CSVs |
| `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/all_forecast_validate_2026-08-04.py` | self-check (0 failures) |

Outputs:

| deliverable | path |
|---|---|
| numbers | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/numbers/2026-08-04_full.csv` |
| turning points | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/turning_points/2026-08-04_full.csv` |
| spillover | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/spread/2026-08-04_full.csv` |
| underreporting | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/underreporting/2026-08-04_full.csv` |
| late reporting | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/future_underreporting/2026-08-04_full.csv` |

---

## 1. Sources

### 1.1 Outbreak data — in-repo only (every outbreak figure below traces to these files)

| file | content used | latest row |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative **confirmed** cases / confirmed deaths / recovered / suspected-in-isolation / suspected-under-investigation, daily (INSP-DRC sitrep series; `..._metadata.json` records the upstream sitrep `https://insp.cd/sitrep-n080-mve-b_02-08-2026/`, PDF `SitRep_MVE_RDC_N_080_02-08-2026.pdf`, report no. 80) | **2026-08-02**: 3,802 confirmed cases · 1,707 confirmed deaths · 727 recovered · 275 cumulative suspected · 707 suspects in isolation · 14,466 suspects under investigation |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative **confirmed** cases | **2026-07-28**: 0 new, 20 cumulative; last non-zero day **2026-06-21** |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda response indicators | **2026-07-28** (identical to the 2026-07-21 snapshot — the dashboard is frozen): 20 confirmed, 2 deaths, 18 recoveries, 15 imported / 5 local, **0** active contacts under follow-up, **0** current admissions, 831 contacts listed / 821 completed 21-day follow-up, 604 alerts / 594 verified, 2,482 persons tested, 5,465 travellers screened |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of each DRC column, INSP sitrep URLs, and the list of gap-fill days | as above |
| `reasoning/2026-07-28_all-forecast-full.md`, `forecasts/all/*/2026-07-28_full.csv` | **prior** (read, scored, not copied — see §2.4) | — |

**Basis of the forecast: reported *confirmed* cases and reported *confirmed* deaths.** Suspected
cases/deaths, recoveries, isolation stock and investigation volume are used only as diagnostics.
Nothing about current counts was taken from the web (several searches surfaced current-outbreak
news figures; they were deliberately not used).

### 1.2 Method & parameter sources from the web

1. **Bundibugyo virulence & countermeasures** — CEPI, *Ebola Bundibugyo*,
   https://cepi.net/ebola-bundibugyo (accessed 2026-08-04, verbatim): *"Previous Bundibugyo
   outbreaks in 2007 and 2012 have had case fatality rates of 30 percent and 50 percent
   respectively"*; *"There are no licensed vaccines for Bundibugyo virus."* → confirms the brief's
   no-pharmaceutical-decline assumption from an external source, and supplies the historical CFR
   band 0.30–0.50.
2. **Sub-exponential growth / deceleration parameter** — Viboud, Simonsen & Chowell,
   *A generalized-growth model to characterize the early ascending phase of infectious disease
   outbreaks*, Epidemics 2016; preprint https://arxiv.org/abs/1512.01389 (accessed 2026-08-04):
   across 20 outbreaks the deceleration parameter ranged from **p = 0.14 (Ebola, Bomi, Liberia
   2014)** to **p > 0.9**, with West African Ebola districts averaging **p = 0.59 (range
   0.14–0.97)**. Sub-exponential growth "may result from … reactive behaviour changes, or the early
   onset of intervention strategies". → the primary methodological warrant for reading the current
   flattening as a plausible *real* deceleration rather than pure noise, and for a damped rather
   than exponential central path.
3. **Short-term EVD forecasting model choice** — RAPIDD Ebola forecasting challenge synthesis,
   https://www.sciencedirect.com/science/article/pii/S1755436517301275 : top-performing models for
   short-term weekly incidence were *reactive models with few parameters fitted to a short and
   recent part of the outbreak*. → justifies the deliberately simple AR(1)-on-log-growth reactive
   model instead of a compartmental model.
4. **Reporting delay in a DRC EVD outbreak** — *Assessing reporting delays and the effective
   reproduction number: the Ebola epidemic in DRC, May 2018–January 2019*, Epidemics,
   https://www.sciencedirect.com/science/article/pii/S175543651830166X (accessed 2026-08-04): mean
   onset→report delay **11.6 days (95% CI 11.3–11.9)**, SD falling **8.5 → 6.0** as the response
   matured; nowcasting "mostly contained future observed values within the 95% CI, but there were
   failures when the reported incidence abruptly changed over time". → prior for the delay
   distribution in §7, and an explicit warning that abrupt changes (exactly our situation) are where
   nowcasts break, hence the wide bands.
5. **Right-truncation / nowcasting formalism** — *Nowcast-It*,
   https://www.medrxiv.org/content/10.1101/2025.08.19.25333998.full.pdf and
   https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/ (survival / reverse-time-hazard treatment of
   reporting delay). §7 is the same construction in closed form.
6. **Serial interval / generation time** — EVD systematic review, *Lancet Infect Dis* 2024,
   https://pubmed.ncbi.nlm.nih.gov/39127058/ : serial interval **15.4 d (95% CI 13.2–17.5)**;
   West Africa mean generation time 15.3 ± 9.3 d (WHO ERT, NEJM 2014). Used for the Wallinga–Lipsitch
   Rt proxy and for the one-generation shift in the local-transmission kernel.
7. **Outcome-based CFR benchmark** — WHO Ebola Response Team, *NEJM* 2014,
   https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 : CFR **70.8% (95% CI 69–73)** among cases
   with a definitive outcome.
8. **Outcome ascertainment is itself incomplete** — Garske et al. / Dalziel-style imputation work,
   *Clin Infect Dis* 2020, https://academic.oup.com/cid/article/70/12/2476/5536742 (accessed
   2026-08-04): in West Africa **44% of survival outcomes were unreported** (18,644 of 33,338 cases
   had a known outcome); adjusted CFR **82.8% (95% CI 45.6–85.6)** overall, Guinea 65.6%. → this is
   why the repo's resolved-outcome CFR of 0.701 (with 1,368 of 3,802 cases carrying **no** recorded
   outcome, 36%) cannot be read at face value in either direction; it widens the CFR_true band used
   in §6 rather than pinning it.
9. **Underreporting magnitude in an African EVD epidemic** — Dalziel et al., *PLOS NTD* 2018,
   https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0006161 : Sierra Leone
   district reporting rates on 2014-10-20 of **0.68 / 0.55 / 0.33 / 0.27**, rising to **≈0.83+ in
   all districts by 2015-03-30**. Primary external calibration for §6.
10. **Historical analogue for scale, duration and exportation base rate** — North Kivu/Ituri
    2018–20, WHO https://www.who.int/emergencies/situations/Ebola-2019-drc- and CDC
    https://www.cdc.gov/ebola/outbreaks/index.html : 3,481 cases (3,323 confirmed), 2,299 deaths
    (naive CFR 66%) over ~22 months; exported to exactly **one** country (Uganda).
11. **Cross-border risk structure** — Tanzania qualitative risk assessment (2022),
    https://pmc.ncbi.nlm.nih.gov/articles/PMC9620938/ : land crossings, including unofficial ones,
    are the most likely EVD introduction pathway. Epistorm BDBV-2026 international dissemination
    assessment https://epistorm.github.io/EBV2026/report_03_international.html and
    https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext (spillover
    from **Ituri Province**) — used **only** for the *relative* ranking of corridors. Absolute
    probabilities are re-calibrated to my own in-repo anchors (§8).
12. **BDBV-2026 is a new variant** — https://www.thelancet.com/journals/lancet/article/PIIS0140-6736(26)01079-2/fulltext
    → intrinsic CFR and transmissibility are genuinely uncertain; used to widen bands, not to shift them.

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

* `forecast_date` = **2026-08-04** (Tuesday, from run context).
* `anchor_date` = **2026-08-02** — the latest DRC INSP sitrep row in the repo. Conveniently this is
  a **Sunday**, i.e. a clean week-ending, so unlike the previous run there is no ragged first step.
* **Week-ending is Sunday — verified**: 2026-08-02, 08-09, 08-16, 08-23 and 08-30 are all Sundays
  (`date -d`, and the whole de-spiked weekly grid below is built on them). DRC reports daily; I
  aggregate to Sunday week-endings (WHO/AFRO convention).
* Horizons: `+1` 2026-08-09 (`days_from_anchor` **7**), `+2` 2026-08-16 (**14**), `+3` 2026-08-23
  (**21**), `+4` 2026-08-30 (**28**). `+0` ≡ anchor_date, so cumulative = anchor + running sum of
  weekly-new. **All four steps are exactly 7 days**, so no window-length artifacts this run.
* `current_week_ending` (late reporting) = **2026-08-02** — the most recent *complete* reporting
  week (2026-07-27 … 2026-08-02), which is also the anchor. The week ending 2026-08-09 has zero
  observed days in the repo and is therefore the `+1` horizon, not the current week.

### 2.2 Affected countries

**DRC and Uganda.**
* DRC: intense active transmission, ~77 confirmed cases/day.
* Uganda: chain **contained but not formally closed**. Last new confirmed case **2026-06-21**
  (44 days before forecast_date), 37 consecutive zero reporting-days to 2026-07-28, **0** active
  contacts under follow-up, **0** current admissions, all 20 cases resolved (18 recoveries + 2
  deaths), 821 of 831 listed contacts completed 21-day follow-up. The 42-day WHO threshold measured
  from the *last case report* was passed on ~2026-08-02, but the countdown properly starts from the
  last case's second negative test / safe burial, and the repo contains no end-of-outbreak
  declaration — so under the brief's "contained-but-not-closed still counts" rule Uganda stays in
  the affected set. What changes materially is the *mechanism* of residual risk: it is now almost
  entirely fresh importation from DRC, not a surviving local chain (§4, §5).
* No medevac-only country qualifies.

### 2.3 Anchors

| country | metric | anchor value | source |
|---|---|---|---|
| DRC | cases | **3,802** | `DRC_numerical_data_daily.csv`, 2026-08-02 |
| DRC | deaths | **1,707** | same row |
| Uganda | cases | **20** | `numerical_data_uganda_cases.csv`, 2026-07-28, carried forward 5 d |
| Uganda | deaths | **2** | `numerical_data_uganda_numerical_values.csv`, 2026-07-28, carried forward |

Carrying Uganda forward to 2026-08-02 is required to keep one `anchor_date` across all five CSVs
and is justified by 37 consecutive zero days, 0 active contacts and 0 admissions.

Neighbour set (DRC ∪ Uganda land borders minus the affected set): **Republic of the Congo, Central
African Republic, South Sudan, Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya** (9). Unchanged
from the prior run because the affected set is unchanged.

Intervals throughout: 50% = 25th/75th, 90% = 5th/95th, ascending everywhere.

### 2.4 Scoring the prior, and the material revisions it forces

The 2026-07-28 run's `+1` horizon was **exactly 2026-08-02**, which is now observed. Like-for-like:

| quantity (07-26 → 08-02) | prior median [50%] (90%) | realized | verdict |
|---|---|---|---|
| DRC cumulative confirmed cases | 3,968 [3,826–4,140] (3,665–4,455) | **3,802** | below lo50, inside lo90 |
| DRC cumulative confirmed deaths | 1,795 [1,717–1,892] (1,633–2,077) | **1,707** | below lo50, inside lo90 |
| DRC new confirmed cases (8-d window) | 768 [626–940] (465–1,255) | **602** | below lo50, inside lo90 |
| DRC new confirmed deaths (8-d window) | 390 [312–487] (228–672) | **302** | below lo50, inside lo90 |

The prior was ~20–25% **too high on both metrics simultaneously** — it extrapolated the 1.16/week
growth regime that had held for six weeks. The realized de-spiked weekly growth ratio was **0.991**,
which fell in the prior's `plateau` band, to which it had assigned only 0.20. Five material
revisions follow, all documented at their point of use:

1. **Growth read: 1.16/week growth → ~1.00/week plateau** (§3.2). Central path is flat-to-gently
   declining instead of rising.
2. **Turning points recentred** on a near-flat current regime; `peak_decline` roughly doubles
   (0.08→0.13 at +1, 0.11→0.15 at +4) and `plateau` rises (§5).
3. **Underreporting nudged down and widened** for DRC (cases 0.624 → 0.605) because a flat reported
   series against a still-growing suspect backlog is partly a detection story (§6).
4. **Uganda residual risk cut**: 4-week P(≥1 new confirmed case) 0.40 → **0.27** (§4, §5).
5. **Spillover trimmed**: ANY_NEIGHBOUR imported by +4, 0.354 → **0.313** (§8).

---

## 3. Epidemiological read of the data

### 3.1 The 2026-07-22 batch is still the only artifact that must be removed

Daily new confirmed, 2026-07-20 → 07-27: **50, 63, 369, 68, 102, 125, 62, 98**; deaths
**32, 34, 236, 40, 45, 51, 32, 50**. The 07-22 value is 5–7× its neighbours on *both* metrics
simultaneously and its implied batch CFR is 236/369 = 0.64 — the signature of a retrospective
reclassification of community deaths, not a transmission event. Taking the neighbour-day baseline
(75 cases / 35 deaths) as the counterfactual, the batch carried an excess of **+294 confirmed cases
and +201 confirmed deaths**. All growth estimation below uses the de-spiked series. The batch is
retained as evidence in §6/§7 and as the empirical calibration of the forward backlog term in §4:
294 cases and 201 deaths of batch over ~11 outbreak weeks ⇒ ~27 cases and ~18 deaths per week of
expected backlog, which is exactly what the forward term delivers (0.14 × Gamma(2, 95) mean 190 ≈
27/wk; 0.14 × Gamma(2, 65) mean 130 ≈ 18/wk).

Two DRC reporting days are missing (2026-07-28, 07-29; the 07-30 sitrep covers three days) and
2026-08-03 is not yet published. Neither crosses a Sunday boundary, so the weekly totals for
w/e 07-26 and w/e 08-02 are **exact obs-to-obs differences**, no interpolation needed.

### 3.2 De-spiked weekly series (week-ending Sunday) — the headline finding

| week ending | new confirmed cases | wk/wk | new confirmed deaths | wk/wk | deaths ÷ same-week cases |
|---|---|---|---|---|---|
| 2026-06-14 | 258.0 | — | 91.0 | — | 0.353 |
| 2026-06-21 | 240.0 | 0.930 | 75.0 | 0.824 | 0.312 |
| 2026-06-28 | 255.5 | 1.065 | 112.5 | 1.500 | 0.440 |
| 2026-07-05 | 320.5 | 1.254 | 141.5 | 1.258 | 0.441 |
| 2026-07-12 | 339.0 | 1.058 | 198.0 | 1.399 | 0.584 |
| 2026-07-19 | 460.0 | 1.357 | 248.0 | 1.253 | 0.539 |
| 2026-07-26 | **545.0** (raw 839) | 1.185 | **269.0** (raw 470) | 1.085 | 0.494 |
| 2026-08-02 | **540.0** | **0.991** | **270.0** | **1.004** | 0.500 |

(w/e 06-28 and 07-05 use one interpolated day each — 06-28 and 06-26 are missing from the sitrep
series; every later week is exact.)

**Two consecutive flat weeks, on both metrics independently.** Growth diagnostics:

| window | geometric weekly growth (cases) | doubling time | Rt proxy |
|---|---|---|---|
| 1 week | **0.991** | — | **0.98** |
| 2 weeks | 1.0835 | 60.5 d | 1.19 |
| 3 weeks | 1.1679 | 31.3 d | 1.38 |
| 4 weeks | 1.1393 | 37.2 d | 1.31 |
| 6 weeks | 1.1447 | 35.9 d | 1.32 |

Deaths: 1-week 1.004, 2-week 1.043, 3-week 1.109, 4-week 1.175 — the same monotone deceleration.

Log-linear fits to the de-spiked daily series: last 14 d **r = +0.0030/day (weekly ×1.021)**, level
76.7/day; last 21 d r = +0.0135 (×1.099); last 28 d r = +0.0221 (×1.167). Trailing means: 7-day
**77.1/day**, 14-day **77.5/day**, last 3 days 65.7/day.

Rt proxy uses the Wallinga–Lipsitch gamma relation Rt = (1 + rθ)^k with the reviewed EVD generation
time (mean 15.4 d, SD 9.3 d → k = 2.742, θ = 5.616 d). **Rt now straddles 1** (0.98 on the last
week, 1.19 on the last two) where a week ago every window sat comfortably above 1. There is no
pharmaceutical mechanism available (CEPI: no licensed BDBV vaccine), so any real turn must be
isolation / safe-burial / contact-tracing driven — which is consistent with the Chowell
"reactive behaviour change / early intervention onset" reading of sub-exponential growth.

**Adopted current-regime estimate ĝ = 1.035/week** — weights 0.40 on the 1-week ratio (0.991), 0.30
on the 14-day log-linear fit (1.021), 0.20 on the 2-week ratio (1.0835), 0.10 on the 3-week ratio
(1.1679), combined in logs: 0.40(−0.0091) + 0.30(0.0208) + 0.20(0.0802) + 0.10(0.1552) = **0.0342**
→ ĝ = 1.035. Adopted latent current weekly level **L₀ = 545** (mean of the two flat de-spiked weeks,
545 and 540; equivalently 77.9 and 77.1 per day).

### 3.3 Is the plateau real, or a detection ceiling? (both, weighted)

Arguments that it is at least partly an **artifact**, i.e. reported counts are capacity-limited
while true incidence is still growing:

* **Suspects in isolation have not grown for four weeks**: 680 (07-06) → 780 (07-09) → 753 → 738 →
  773 (07-25) → 690 (08-01) → **707** (08-02). The stock is pinned in a 690–780 band while weekly
  incidence rose 339 → 460 → 545. If isolation beds bind, confirmations bind.
* **The suspect backlog keeps growing**: cumulative suspects under investigation 8,382 (07-13) →
  9,623 (07-20) → 12,010 (07-25) → 13,882 (07-27) → **14,466** (08-02). Investigation throughput
  slowed from ~477/day (07-20→07-25) to ~307/day (07-25→08-02) while confirmations stayed flat, so
  the *ratio* of confirmations to fresh investigations rose — the signature of a lab/investigation
  bottleneck rather than falling infection pressure.
* Both confirmed cases **and** confirmed deaths require the same laboratory confirmation, so a lab
  ceiling flattens both together — which removes most of the independence of the "deaths are flat
  too" argument.
* The Epidemics 2019 DRC nowcasting paper explicitly warns that delay-adjusted nowcasts fail
  "when the reported incidence abruptly changed over time".

Arguments that it is at least partly **real**:

* Two flat weeks on two metrics, with the growth ratio decelerating monotonically for three weeks
  (1.357 → 1.185 → 0.991) rather than snapping flat.
* Recoveries accelerating: 482 (07-20) → 571 (07-25) → **727** (08-02), +51% in 13 days. Bed
  turnover is rising, so a flat isolation *stock* is at least as consistent with faster throughput
  as with a hard ceiling.
* The deaths-÷-same-week-cases ratio fell 0.584 → 0.539 → 0.494 → 0.500, i.e. case ascertainment is
  improving *relative* to deaths — the opposite of what a pure detection collapse would produce.
* Sub-exponential growth with reactive intervention onset is the common, not the exceptional,
  pattern (Chowell: mean p = 0.59 for West African Ebola districts).

**Resolution used throughout:** the central path takes the plateau at close to face value (median
weekly growth ≈ 1.00 at +1, drifting to ≈ 0.97 by +4), while the *uncertainty* carries the artifact
story asymmetrically — a 10% regime-break shock branch, a 14%/week backlog-batch term, and an
ascertainment random walk whose volatility is inherited from the §6 underreporting posterior. This
is also why §6 shades DRC case reporting slightly **down** versus the prior run.

### 3.4 CFR diagnostics (all from the repo, anchor 2026-08-02)

| estimator | value |
|---|---|
| naive cumulative, 1707/3802 | **0.449** |
| lag-adjusted, deaths(t)/cases(t−5 d) = 1707/3442 | 0.496 |
| lag-adjusted, deaths(t)/cases(t−7 d) = 1707/3262 | 0.523 |
| lag-adjusted, deaths(t)/cases(t−10 d) = 1707/2973 | 0.574 |
| resolved outcome, D/(D+R) = 1707/2434 | **0.701** |
| weekly deaths ÷ same-week cases, last two (flat) weeks | **0.494, 0.500** |

Naive CFR has risen 0.439 → 0.449 in one week (it was 0.18 eight weeks ago). The resolved-outcome
0.701 is almost exactly the WHO ERT's 70.8% for West Africa — but **1,368 of 3,802 confirmed cases
(36%) have no recorded outcome**, and *Clin Infect Dis* 2020 found 44% of survival outcomes
unreported in West Africa, so this estimator is not trustworthy in either direction. It sits far
above the BDBV historical band of 0.30–0.50 (CEPI), which is the main quantitative lever in §6.

### 3.5 Uganda

20 confirmed, 2 deaths, 18 recoveries — every case resolved. 15 of 20 were importations, 5 locally
acquired: the DRC→Uganda corridor delivered many independent introductions in May–June, then
stopped. **Six and a half consecutive zero weeks** (last case 2026-06-21) while DRC added ~2,750
confirmed cases. Contact tracing is complete (821/831 finished 21-day follow-up, 0 active), alert
verification 594/604, 5,465 travellers screened, 2,482 persons tested. Read: importation pressure is
strongly suppressed by border/screening measures but not to zero. A simple Jeffreys estimate of the
current weekly hazard from 0 events in 6.5 weeks is (0 + 0.5)/(6.5 + 1) = **0.067/week**, which is
what §4 adopts (0.076 after DRC-incidence scaling). Caveat recorded: the Uganda dashboard snapshot
is byte-identical on 2026-07-21 and 2026-07-28, i.e. frozen, so "no news" is weaker evidence than it
looks — this is one reason Uganda's reporting rate is not pushed higher in §6.

---

## 4. Deliverable 3.1 — Numbers

**Model** (reactive, few-parameter, fitted to the recent window per the RAPIDD lesson):

```
log weekly growth follows an AR(1) reverting to an uncertain long-run drift
  x1      ~ N(log 1.000, 0.110)          # empirical sd of log weekly ratio = 0.117
  m       ~ N(log 0.955, 0.100)          # long-run drift: response scale-up, no vaccine
  x_{k+1} = 0.65 x_k + 0.35 m + N(0, 0.085)
  shock:  with prob 0.10 a regime break (+0.10..+0.30 in log, decaying 0.75/wk) starts in a
          uniformly chosen week  -> the geographic-spread / backlog-release upside
  L0      ~ LN(log 545, 0.080)           # latent current weekly incidence
  Lambda_k = L0 * exp(cumsum(x))
observation
  A_k     = ascertainment random walk, sigma_step = 0.5 * CV(rho_DRC,cases) = 0.104   [links to §6]
  backlog = 1{U<0.14} * Gamma(2, 95)     cases  (mean 190; 0.14*190 = 27/wk = the realised rate)
  cases_k ~ NegBin(size 22) around Lambda_k * A_k + backlog
deaths
  phi_k   ~ N(0.497 - 0.005k, 0.050) clipped [0.25, 0.78]        # 0.497 = mean of 0.494, 0.500
  deaths_k~ NegBin(size 26) around phi_k * (0.60 cases_k + 0.40 cases_{k-1}) * A_k + death-batch
```

φ is estimated from the data (the two flat weeks) with a mild downward drift for the improving
case-vs-death ascertainment gap documented in §3.3. **No turning point is imposed**: the median path
is flat-to-gently-declining because that is what the AR(1) drift produces from a near-flat starting
ratio, and §5 supports it. The 10% shock branch is *uncertainty*, not a central assumption.

**Central path (medians, DRC).** New cases **556 / 552 / 545 / 537**; new deaths **274 / 272 / 267 /
261**. Cumulative cases 3,802 → **4,358 → 4,910 → 5,455 → 5,992**; cumulative deaths 1,707 →
**1,981 → 2,253 → 2,520 → 2,781**.
Arithmetic: 3802+556 = 4358, +552 = 4910, +545 = 5455, +537 = 5992 ✓;
1707+274 = 1981, +272 = 2253, +267 = 2520, +261 = 2781 ✓.
Implied cumulative CFR drifts 0.449 → **0.4546 → 0.4589 → 0.4620 → 0.4641** — above the BDBV
historical band (CEPI 0.30–0.50 upper edge), below the North Kivu naive 0.66 and the observed
resolved-outcome 0.701, i.e. in band and consistent with §3.4.

**Bands** are taken on the *cumulative increment* (so cumulative ≥ anchor everywhere) and the median
cumulative is re-set to anchor + Σ median weekly-new exactly. New-case 90% width widens
**577 → 702 → 853 → 1,027**; the +1 90% interval is 340–917 (2.7×), deliberately wide because
`unreported_this_week` for DRC cases is 0.906 (§7) and because two of the anchor week's days are
sitrep gaps. Cumulative-case 90% band at +4: 5,164–7,640.

**Uganda.** Weekly importation hazard `1 − (1 − 0.076)^((Λ_k/L₀)^0.55)`, i.e. a 7.6% baseline weekly
probability of ≥1 new confirmed case (§3.5 Jeffreys estimate), scaled by the *simulated* DRC
incidence so the two countries move together. Because DRC incidence is now flat the scaling is ≈1.
Onward transmission is heavily damped by Uganda's demonstrated containment, but the cluster-size
tail is deliberately fat (30% of seeded weeks draw Poisson(2.2) extra cases rather than
Poisson(0.25)) because a fresh importation would now land in a district whose contact register is
closed. Medians are 0 new cases and 0 new deaths at every horizon (cumulative stays 20 / 2), with
non-degenerate upper bounds: new-cases hi90 1/1/1/1; cumulative-cases hi50 → 21 at +4 and hi90
21/22/23/23; cumulative-deaths hi90 2/3/3/4. **4-week P(≥1 new confirmed case in Uganda) = 0.271** —
identical to 1 − continued_trend(+4) in §5, from the same draws. New-*deaths* hi90 is honestly 0 at
+1 and +2 (P(≥1 fatal confirmed case in Uganda in a single one of those weeks) ≈ 0.03 < 0.05); the
risk is carried in the non-degenerate cumulative band rather than being manufactured into the
weekly rows.

---

## 5. Deliverable 3.2 — Turning points

**Design choice retained from the prior run: regimes are classified on the *latent* transmission
path, not on the noisy simulated report counts.** Classifying on observed weekly counts lets a
single noisy week or a backlog batch masquerade as a peak-and-decline. This is exactly the brief's
"separate reporting artifacts from real turns".

Let `a_k = (Λ_k/Λ_0)^(1/k)` be the realised geometric **weekly** growth of latent incidence from the
anchor to horizon k (all steps are 7 days this run, so no window correction is needed), and let
`e_{k+1} = exp(x_{k+1})` be the growth ratio of the *next* step — the "is it still falling beyond the
endpoint?" test that makes `peak_decline` mean *sustained* decline rather than one dip. Endpoint
classification, mutually exclusive:

| regime | rule | rationale for the threshold |
|---|---|---|
| `reacceleration` | `a_k ≥ 1.12` | a net return towards the pre-plateau regime (6-week growth was 1.145/wk) |
| `continued_trend` | `0.97 ≤ a_k < 1.12` | the *current* near-flat / very-slow-growth regime (ĝ = 1.035) persists |
| `peak_decline` | `a_k < 0.90` **and** `e_{k+1} ≤ 0.97` | ≥10%/wk net decline that is still falling at the endpoint (halving in ~7 wk) |
| `plateau` | everything else | `0.90 ≤ a_k < 0.97`, or a sub-0.90 dip that has stopped falling — a net step down that is *not* a sustained turn |

**Interpretation note, stated because it drives the numbers.** The current regime is itself
near-flat, so `continued_trend` and `plateau` would collapse into the same event under a naive
reading. I anchor `continued_trend` on the measured current regime ĝ = 1.035 (§3.2) and reserve
`plateau` for a net mild-negative endpoint that falls short of a sustained decline. This is a
substantive revision from the 2026-07-28 run, whose bands were centred on a 1.16/week growth regime
— and the change is itself the substantial regime shift that run assigned ~45% probability to.
Empirical support for the edges: of the nine completed de-spiked weekly ratios, four were ≥1.12
(during the growth phase) and two were below 0.97, so both tails are historically populated rather
than invented.

**DRC cases:** continued_trend **0.45 / 0.47 / 0.46 / 0.46**; reacceleration 0.17 / 0.14 / 0.13 /
0.12; plateau 0.25 / 0.26 / 0.27 / 0.27; peak_decline 0.13 / 0.13 / 0.14 / 0.15;
`any_substantial_change` **0.55 / 0.53 / 0.54 / 0.54** (deliberately **non-monotone** — at +1 the
single-week ratio spread dominates, at +4 the drift does). Persistence of the current near-flat
regime is the modal single outcome at every horizon, matching a flat median in §4; the
growth-side mass (continued + reacceleration) falls 0.62 → 0.58 while the turn-side mass
(plateau + peak_decline) rises **0.38 → 0.42**, which is the "flattening median implies meaningful
plateau/peak_decline" requirement. peak_decline is roughly double the prior run's 0.08–0.11.

**DRC deaths:** continued_trend 0.63 / 0.54 / 0.52 / 0.49; `any_substantial_change`
**0.37 / 0.46 / 0.48 / 0.51** — **below the case value at every horizon** (0.55 / 0.53 / 0.54 /
0.54), and mechanically so: the death path is a lagged 0.60/0.40 blend of the case path, which mutes
near-term change (hence a higher plateau and much lower near-term peak_decline, 0.04 at +1).

**Uganda** (baseline regime = zero transmission, 44 days): `continued_trend` = no new confirmed case
at all through +k; `reacceleration` = ≥2 cases in the endpoint week; `peak_decline` = a resurgence
that peaked (max ≥3) and has more than halved by the endpoint; `plateau` = a contained blip
(up-then-down → plateau, per the brief). Cases: continued_trend **0.92 / 0.85 / 0.79 / 0.73**
(⇒ 4-week P(≥1 case) = 0.27, exactly §4's simulated 0.271). Deaths: 0.96 / 0.92 / 0.88 / 0.84, again
≤ cases at each horizon. All 40 rows per country sum correctly and every value is interior
(min 0.01, max 0.96).

---

## 6. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-08-02)

**Interpretation note.** The brief's constraint "Uganda ≤ DRC" is applied to **underreporting**
(Uganda's underreporting_rate ≤ DRC's, equivalently Uganda's reporting_rate ≥ DRC's). The opposite
literal reading would contradict every indicator in the repo (Uganda: 98.8% of listed contacts
completed 21-day follow-up, 98.3% of alerts verified, 100% of cases with a resolved outcome; DRC:
3.80 investigations per confirmed case, 36% of confirmed cases with no recorded outcome, and a
294-case retrospective batch on 07-22). Flagged so the choice is auditable — same convention as the
prior run.

**Triangulation for DRC cases.** With reported deaths ÷ reported cases on a 7-day lag = 1707/3262 =
**0.523**, and writing that ratio as (ρ_deaths · CFR_true)/ρ_cases:

| assumed CFR_true | assumed ρ_deaths | implied ρ_cases |
|---|---|---|
| 0.45 | 0.65 | 0.559 |
| 0.50 | 0.70 | 0.669 |
| 0.55 | 0.70 | 0.736 |
| 0.60 | 0.75 | 0.860 |

CFR_true is bounded below by the BDBV historical 0.30–0.50 (CEPI) and above by the West Africa
outcome-based 0.708 (WHO ERT); the new-variant finding (Lancet 2026) and the 44%-unreported-outcomes
result (CID 2020) widen rather than shift it. Taken alone this triangulation would point at
ρ_cases ≈ 0.62–0.74.

**Signals pulling the other way (and why the adopted median is 0.605, slightly *below* the prior
run's 0.624):**

* **Detection ceiling** (§3.3): reported confirmations flat for two weeks while the cumulative
  suspect backlog grew 12,010 → 14,466 (+20% in 8 days) and investigation throughput fell
  ~477/day → ~307/day. If part of the plateau is a throughput bottleneck, the reporting rate is
  *falling*, and a present-state nowcast must sit below last week's.
* **Isolation stock pinned** at 690–780 for four weeks across a 60% rise in weekly incidence.
* **Surveillance intensity per case is static**: 14,466 investigations for 3,802 confirmed = **3.80
  per case** (3.75 a week ago) versus Uganda's 831 contacts listed for 20 cases = **41.6 per case**
  (different indicators, so a soft comparison — but an order-of-magnitude gap).
* **Community-death channel is demonstrably retrospective**: the 07-22 batch was death-heavy
  (batch CFR 0.64) and represented 11.6% of the pre-batch cumulative case count.
* **Outcome ascertainment incomplete**: 1,368 of 3,802 confirmed cases (36%) with no recorded
  outcome, against the CID-2020 West-Africa benchmark of 44% of survival outcomes unreported.
* **External calibration**: PLOS NTD 2018 Sierra Leone district reporting rates of 0.27–0.68
  mid-epidemic, rising to ≥0.83 late. DRC at week 11 of a still-uncontrolled epidemic in an
  access-constrained province belongs in the middle of that range, not at the top.

**Adopted (Beta distributions, comonotone across country × metric via one shared uniform so the
transforms stay coherent draw-by-draw):**

| country | metric | reporting_rate median [50%] (90%) | underreporting_rate median | factor median (90%) |
|---|---|---|---|---|
| DRC | cases | **0.605** [0.515–0.690] (0.388–0.797) | 0.395 | **1.65** (1.25–2.58) |
| DRC | deaths | **0.683** [0.597–0.762] (0.467–0.856) | 0.317 | **1.46** (1.17–2.14) |
| Uganda | cases | **0.869** [0.807–0.919] (0.696–0.966) | 0.131 | **1.15** (1.04–1.44) |
| Uganda | deaths | **0.917** [0.862–0.955] (0.758–0.986) | 0.083 | **1.09** (1.01–1.32) |

Deaths above cases in both countries: EVD deaths are found by post-mortem swabbing and safe-burial
teams even when the illness never reached the system, and the death-heavy 07-22 batch is direct
evidence that this stream eventually lands. No reporting_rate reaches 1.0 (max hi90 = 0.986). All
three quantities are carried through the *same* quantiles of the *same* distribution, so
`underreporting_rate` = 1 − reversed reporting_rate quantile and `underreporting_factor` = 1/reversed
quantile exactly (verified numerically to 1.5e-3 / 6e-3 in the validator). Bands are ~5% wider than
the prior run's, per revision (3).

---

## 7. Deliverable 3.5 — Late reporting (w/e 2026-08-02 cohort)

**Cohort definition (it drives the magnitudes, so it is stated explicitly):** the true cases (resp.
deaths) *occurring* — illness onset / date of death — in **2026-07-27 … 2026-08-02**.
`unreported_this_week` is the share of that cohort not yet in the reported confirmed count **as of
the anchor, 2026-08-02**, i.e. at the instant the week closes, when the youngest members of the
cohort are 0 days old. High values are structural, not alarmist. Because the anchor now coincides
with the week-ending (last run it fell one day earlier), the cohort has had a mean of 3 days to be
reported.

**Construction** (closed-form version of the *Nowcast-It* right-truncation formalism):

```
R(t)                 = rho * (1/7) * sum_{onset o in the week} F_Gamma(t - o ; mu, CV)
unreported_this_week = 1 - R(anchor)
late_report_+k       = R(h_k) - R(h_{k-1})
still_unreported_+k  = 1 - R(h_k)
```

ρ is drawn from the **same §6 posterior** — this is what ties the two deliverables together. Delay
priors (Gamma; the North Kivu mean of 11.6 d is shortened because this response publishes a daily
national sitrep with 707 suspects already in isolation awaiting confirmation, but less than in the
prior run because of the growing investigation backlog): DRC cases μ ~ N(9.5, 2.5) d, CV 0.72;
DRC deaths μ ~ N(6.5, 2.0), CV 0.85 (in-facility deaths report within a day or two, community deaths
need a post-mortem swab — hence the fatter tail); Uganda cases μ ~ N(7.0, 2.5) CV 0.65; Uganda deaths
μ ~ N(5.0, 2.0) CV 0.80. Uganda's figures are conditional on ≥1 true case occurring in the week (its
point forecast for the week is zero).

Headline medians:

| country / metric | unreported now | late +1 | +2 | +3 | +4 | still unreported +4 |
|---|---|---|---|---|---|---|
| DRC cases | **0.906** | 0.270 | 0.150 | 0.058 | 0.021 | **0.407** |
| DRC deaths | **0.800** | 0.326 | 0.109 | 0.033 | 0.010 | **0.322** |
| Uganda cases | 0.821 | 0.472 | 0.164 | 0.040 | 0.011 | **0.134** |
| Uganda deaths | 0.677 | 0.462 | 0.101 | 0.023 | 0.006 | **0.085** |

The identities hold **exactly per draw** (they are algebraically the same random variable:
Σ late + still₊₄ = (R₄ − R₀) + (1 − R₄) = 1 − R₀). Because the median of a sum is not the sum of
medians, the published `late_report_fraction` medians are re-derived from the (u, still₊ₖ) ladder —
`late₊ₖ = still₊(k−1) − still₊k` with `still₊₀ ≡ u` — and each row's 50/90% limits rescaled by the
same factor, so the printed medians satisfy every identity to 3 dp. Check for DRC cases:
0.270 + 0.150 + 0.058 + 0.021 = 0.499 and 0.906 − 0.407 = 0.499 ✓; 0.906 − 0.270 = 0.636 = still₊₁ ✓.
DRC deaths: 0.326 + 0.109 + 0.033 + 0.010 = 0.478, 0.800 − 0.322 = 0.478 ✓.

DRC's `unreported_this_week` falls 0.931 → 0.906 versus the prior run purely because the anchor now
sits at the week-ending rather than one day inside it; the delay shape is slightly *slower*, not
faster.

---

## 8. Deliverable 3.3 — Spillover

**Hazard model.** For neighbour *i*, `P(imported by +k) = E_draws[1 − exp(−c_ref · w_i · ΔE_k)]`,
where `ΔE_k` is the **incremental** exportation pressure (in thousands of confirmed cases) between
the anchor and horizon k, built from the *simulated* DRC weekly incidence path of §4 so that a
faster-growing DRC epidemic automatically raises every neighbour's probability:

```
kernel  KER = [0.15, 0.55, 0.85, 1.00, 1.00, ...]   # share of a week's cases that have produced a
                                                    # DETECTED importation m weeks later
                                                    # (travel + ~9 d incubation + confirmation)
dE_k = sum_j  w_j * ( KER[k-j] - KER[-j] )          # j <= 0: pre-anchor weeks (w/e 07-19 = 460,
                                                    # w/e 07-26 = 545, anchor week = 545)
     + sum_{j=1..k} Lambda_j * KER[k-j]
```

Subtracting `KER[-j]` removes the part of each pre-anchor week's hazard that had **already elapsed**
by the anchor — without that correction the +1 probability is double-counted. Resulting ΔE at the
median path (thousands of cases): **0.533 / 1.078 / 1.620 / 2.157**; ΔE₄ = 2.157 essentially equals
the 4-week median added *latent* incidence (2,144), as it must. Local transmission uses `q_i · (1 − exp(−c_ref · w_i · ψ_k · ΔE_k))` with
ψ = [0.15, 0.35, 0.62, 0.85] — a shift of roughly one generation time (15.4 d) so that an onward
generation cannot precede the importation. `q_i = P(≥1 onward generation | importation)`.

**Connectivity weights w_i (relative, South Sudan = 1.00) and q_i — structural prior, evidence-based
where possible, flagged as a prior where not.** The active zone is eastern DRC / Ituri (Lancet ID
2026 spillover study), which borders Uganda and South Sudan; informal daily cross-border movement
for trade, health care and family visits is documented on the eastern-DRC / Uganda / South Sudan
corridor; Rwanda, Tanzania and Kenya are the principal African destinations of conditional
international risk (Epistorm); land crossings, including unofficial ones, are the dominant EVD
introduction pathway (Tanzania QRA 2022). `q_i` is lower where preparedness is stronger (Rwanda 0.25,
Kenya 0.22, Tanzania 0.28) and higher where health systems are weakest (South Sudan 0.45, CAR 0.45).
Weights are unchanged from the prior run — nothing in this week's data changes the corridor ranking.

| neighbour | w | q | imported +1 | +4 | local +4 |
|---|---|---|---|---|---|
| South Sudan | 1.00 | 0.45 | 0.0232 | **0.0923** | 0.0356 |
| Rwanda | 0.77 | 0.25 | 0.0179 | 0.0718 | 0.0154 |
| Tanzania | 0.50 | 0.28 | 0.0117 | 0.0473 | 0.0113 |
| Kenya | 0.45 | 0.22 | 0.0105 | 0.0427 | 0.0080 |
| Burundi | 0.34 | 0.35 | 0.0079 | 0.0324 | 0.0097 |
| Central African Republic | 0.32 | 0.45 | 0.0075 | 0.0305 | 0.0117 |
| Republic of the Congo | 0.20 | 0.35 | 0.0047 | 0.0192 | 0.0057 |
| Zambia | 0.16 | 0.28 | 0.0037 | 0.0154 | 0.0037 |
| Angola | 0.135 | 0.30 | 0.0032 | 0.0130 | 0.0033 |
| **ANY_NEIGHBOUR** | | | **0.0869** | **0.3129** | **0.1000** |

**Absolute calibration (c_ref = 0.0440 per 1,000 confirmed cases per unit w).** Anchored on realised
base rates, not intuition. Σw = 3.875. Retrospectively, the outbreak's effective *elapsed* pressure
at the anchor is 3.802 − 0.7775 = **3.0245** thousand cases (total minus the not-yet-elapsed kernel
of the last three weeks: 545×0.85 + 545×0.45 + 460×0.15 = 777.5), so the model's implied probability
that **at least one** of the nine non-affected neighbours would already have recorded an importation
is 1 − exp(−0.0440 × 3.875 × 3.0245) = **0.40** — and we observed **zero**, i.e. the realised 60%
branch. That is a comfortable fit, neither over- nor under-calibrated. Forward, the model adds a
median 2,190 reported confirmed cases in four weeks (§4) with the epicentre adjacent to Uganda and
South Sudan, giving
P(ANY non-affected neighbour records an importation by +4) = **0.313**: meaningful but still less
likely than not, because nine neighbours have gone eleven weeks and 3,802 cases with zero
importations and several have imposed screening. Uganda is excluded from the neighbour set (it is a
source, not a neighbour) but its realised **15 importations** are the proof that the corridor is real
and are what keeps c_ref off the floor.

Revision vs the prior run: ANY imported +4 falls 0.354 → 0.313, driven entirely by the shared frame
— the simulated four-week DRC increment fell from 3,227 to 2,190 reported cases, and every neighbour has
banked one more zero week.

Coherence at +4: max_i = 0.0923 ≤ ANY 0.3129 ≤ Σ_i = 0.3646 ✓ (local: 0.0356 ≤ 0.1000 ≤ 0.1044 ✓);
every series non-decreasing in k; local ≤ imported at every neighbour × horizon; all values interior
(min 0.0001, max 0.3129). ANY is computed from the **published, rounded** per-neighbour values, so
`ANY = 1 − ∏(1 − p_i)` is exact as printed (validator tolerance 5e-4).

---

## 9. Cross-deliverable coherence (the point of the combined pass)

Everything below is enforced by construction — the five deliverables read the same anchors and, for
four of the five, the same 200,000 simulated paths.

1. **Numbers ↔ turning points.** Both come from the *same* draws: the numbers CSV reports quantiles
   of the observed counts, the turning-point CSV reports regime frequencies of the latent paths
   behind those same counts. The flat-to-gently-declining median (weekly new cases 556 → 537,
   a₄ median 0.987) sits exactly at the lower edge of the `continued_trend` band, which is why
   `continued_trend` is modal (0.45–0.47) but not dominant, and why the turn-side mass
   (plateau + peak_decline) is a substantial **0.38 at +1 rising to 0.42 at +4** rather than the
   prior run's 0.28 → 0.41 with far less peak_decline. `reacceleration` falls 0.17 → 0.12 as the
   AR(1) drift takes over from the initial-ratio spread — mirroring the fact that the median new-case
   path declines rather than rises. Uganda's flat median (0 new cases) matches
   continued_trend 0.92 → 0.73, and its 4-week P(≥1 case) of 0.271 is literally
   1 − continued_trend(+4) = 1 − 0.73 from the same draws.
2. **Numbers ↔ underreporting.** The §6 posterior is not a bolt-on: its coefficient of variation
   drives the ascertainment random walk inside the numbers simulation
   (σ_step = 0.5 · CV(ρ_DRC,cases) = 0.5 × 0.207 = **0.104**), so the ~5% wider underreporting
   distribution adopted this week mechanically widens the numbers intervals. The projected cumulative
   CFR path (0.449 → 0.464) is the case-vs-death ascertainment gap made explicit: deaths are assumed
   better reported than cases (ρ 0.683 vs 0.605, ratio **1.13**), which is precisely why the reported
   death:case ratio (≈0.50–0.52) can sit above a plausible true BDBV CFR of ~0.45–0.55 without the
   model implying an implausible true CFR. Conversely, φ's mild downward drift in §4 is the same
   statement as §3.3's observation that case ascertainment is improving relative to deaths.
3. **Late reporting ↔ underreporting.** They share the ρ draws. `still_unreported_+4` is
   `1 − ρ·F_delay(≈31 d)`, so it converges on — and stays just above — `underreporting_rate` by
   construction: DRC cases **0.407 vs 0.395**; DRC deaths **0.322 vs 0.317**; Uganda cases
   **0.134 vs 0.131**; Uganda deaths **0.085 vs 0.083**. Backfill is therefore never double-counted
   as permanent undercount: the recoverable part is exactly Σ late_report (DRC cases 0.499 of the
   cohort), the permanent part is the residual. Same order of magnitude everywhere, and ≥ in all four
   cases, as the brief requires.
4. **Late reporting ↔ numbers.** `unreported_this_week` of 0.906 for DRC cases is why (a) the +1 90%
   interval is deliberately wide (340–917, a 2.7× ratio) and (b) L₀ was set to 545/week rather than
   the 65.7/day (460/week) implied by the last three observed days: with two sitrep gap days in the
   anchor week and a 294-case batch ten days before the anchor, the very recent dip is read as
   truncation/weekend noise and is **not** extrapolated. The same evidence supplies the 14%-per-week
   forward batch term, which inflates the upper tail (new-cases hi90 917 → 1,254) without moving the
   median — the asymmetric carrier of the "detection ceiling" story of §3.3.
5. **Spillover ↔ the rest.** Same affected set (DRC; Uganda), same anchor date and anchor values,
   same hotspot read (eastern DRC / Ituri). The importation hazard integrates the *simulated* DRC
   weekly incidence, so the draws that §5 records as `reacceleration` are the same draws that produce
   the highest neighbour probabilities; Uganda's own importation hazard in §4 uses the identical
   incidence scaling with the same exponent-style construction. Because §4's median path is now flat
   instead of rising, spillover probabilities fall in step (ANY +4: 0.354 → 0.313) — the two
   deliverables could not move in opposite directions. Uganda's realised 15 importations anchor the
   corridor as real; its 6.5 subsequent zero weeks with 0 active contacts are the reason all nine
   neighbour probabilities stay low in absolute terms. Neighbours adjacent to the epicentre (South
   Sudan, Rwanda) top the ranking; distant DRC borders (Angola, Zambia, Republic of the Congo) sit an
   order of magnitude lower.

---

## 10. Self-check summary

Run `python3 scripts/all_forecast_validate_2026-08-04.py` → **ALL CHECKS PASS (0 failures)**.

* **Shared frame**: `forecast_date` = 2026-08-04, `anchor_date` = 2026-08-02, `days_from_anchor`
  ∈ {7, 14, 21, 28} and `horizon_date` ∈ {2026-08-09, 08-16, 08-23, 08-30} verified byte-identical
  in all four CSVs that carry them; `current_week_ending` = 2026-08-02 in the late-reporting CSV.
  All five headers match the specified schema exactly.
* **Interval ordering** `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` verified on all 32 numbers, 12
  underreporting and 36 late-reporting rows.
* **Numbers**: 16 rows/country; every value a non-negative integer; cumulative median = anchor +
  Σ median weekly-new exactly and cumulative lo90 ≥ anchor; new-count 90% width monotonically
  widening on all four country × metric series; no cumulative hi90 collapsed onto the anchor at +4
  where the median is flat; projected DRC cumulative CFR 0.4546–0.4641, inside the evidence band.
* **Turning points**: 40 rows/country; `continued_trend + any_substantial_change = 1.00` and
  `plateau + peak_decline + reacceleration = any_substantial_change` to 2 dp everywhere; deaths'
  `any_substantial_change` ≤ cases' at all 8 country × horizon pairs; profiles non-monotone where the
  dynamics warrant; every probability strictly interior (0.01–0.96).
* **Spillover**: 8 rows per neighbour × 9 + 8 ANY_NEIGHBOUR = 80 rows; non-decreasing in k;
  local ≤ imported everywhere; max_i ≤ ANY ≤ Σ_i for both events at all four horizons and
  ANY = 1 − ∏(1 − p_i) on the published rounded values; all interior.
* **Underreporting**: 6 rows/country; the 1 − x and 1/x transforms exact on reversed quantiles;
  Uganda underreporting < DRC for both metrics; no reporting_rate hi90 = 1.0 (max 0.986); rates 3 dp,
  factor 2 dp.
* **Late reporting**: 18 rows/country; all three identities hold on the published medians to 3 dp;
  `still_unreported` non-increasing; all fractions in [0, 1]; `still_unreported_+4` ≥
  `underreporting_rate` and within a factor of 1.03 of it for all four country × metric pairs.
* **Traceability**: every outbreak figure in this document is reproduced by
  `scripts/all_forecast_evidence_2026-08-04.py` from `data/processed/` only; every method or
  parameter imported from outside carries a URL and access date in §1.2.
