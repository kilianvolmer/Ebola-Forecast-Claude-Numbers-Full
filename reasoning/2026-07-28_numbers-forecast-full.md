# Four-week-ahead count forecast — 2026 Bundibugyo EVD outbreak (DRC + Uganda)

**forecast_date:** 2026-07-28 (Tuesday)
**Output CSV:** `forecasts/numbers/2026-07-28_full.csv` — 32 rows = 2 countries × 2 metrics × 2 types × 4 horizons
**Scripts:**
- `scripts/numbers_forecast_diagnostics_2026-07-28.py` — growth, GGM, CFR, dispersion and leading-indicator diagnostics
- `scripts/numbers_forecast_2026-07-28.py` — the 200,000-draw Monte-Carlo forecast, CSV emission and self-checks (seed 20260728)

**Target.** *Reported* **confirmed** cumulative cases and deaths, and the weekly increments, as they will
stand in the national reporting feeds at each horizon date. This is a forecast of **reported counts only**.
It is not a forecast of curve-shape change (see `forecasts/turning_points/`), of cross-border spillover
(`forecasts/spread/`), or of true burden net of under-ascertainment (`forecasts/underreporting/`).

**Prior.** There is no earlier `reasoning/*_numbers-forecast-full.md` in the repository — this is the first
count forecast. The three sibling 2026-07-28 forecasts were read as context (and one of their findings was
re-derived independently, §3.1); none of their numbers were copied.

---

## 1. Sources

### 1.1 Outbreak figures — repository only

| Item | File | Provenance |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation, 2026-05-14 → **2026-07-25** (67 report days) | `data/processed/DRC_numerical_data_daily.csv` | INSP RDC daily SitReps, mirrored via `INRB-UMIE/BDBV2026-Data`. `data/processed/DRC_numerical_data_daily_metadata.json` gives raw base `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` and the anchor SitRep **n°72, 2026-07-25** (`https://insp.cd/sitrep-n072-mvb_25-07-2026/`), with `latest_value` 3200 (cases) / 1405 (deaths) — matching the CSV exactly. |
| Uganda daily new/cumulative confirmed cases, 2026-05-15 → **2026-07-21** (59 rows) | `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda MoH dashboard |
| Uganda snapshot (deaths, recoveries, admissions, contacts, imported/local split, screening) as of **2026-07-21** | `data/processed/uganda/numerical_data_uganda_numerical_values.csv`, `numerical_data_uganda_metadata.json` | Uganda MoH dashboard (`dashboard_as_of_date` 2026-07-21, "Updated 7 days ago") |
| Evidence that INSP SitReps are revised/superseded | `data/processed/outdated_INSP_reports.csv` (3 supersessions logged 2026-07-24 / 07-28) | — |

Both feeds are **national-authority** sources (INSP RDC; Uganda MoH), so no WHO-vs-aggregator
reconciliation was required and none was performed. The two countries have different latest reliable
dates and different reporting systems, so **anchors are kept per country** and never mixed.
**No current-outbreak figure in this document or in the CSV comes from the web.**

### 1.2 Method / parameter sources — web, cited, no outbreak counts taken

| # | Source (accessed 2026-07-28) | What is used |
|---|---|---|
| M1 | WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months of the Epidemic and Forward Projections*, **NEJM 2014;371:1481–95**. <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> · <https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/> | Serial interval **15.3 ± 9.3 d** (used as the generation interval); Table 2 delays onset→hospitalisation **5.0 ± 4.7 d**, hospitalisation→death **4.2 ± 6.4 d**, hospitalisation→discharge **11.8 ± 6.1 d** (⇒ onset→death ≈ 9 d); country R₀ 1.71–2.02 and doubling times 12.8–17.5 d as a scale check |
| M2 | Wallinga J. & Lipsitch M., *How generation intervals shape the relationship between growth rates and reproductive numbers*, **Proc R Soc B 2007;274:599–604**. <https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754> | R from growth rate r with a gamma generation interval: **R = (1 + r/b)^a**, a = (μ/σ)² = 2.707, b = μ/σ² = 0.1769 d⁻¹ |
| M3 | Viboud C., Simonsen L., Chowell G., *A generalized-growth model to characterize the early ascending phase of infectious disease outbreaks*, **Epidemics 2016**. <https://pubmed.ncbi.nlm.nih.gov/27266847/> · <https://www.sciencedirect.com/science/article/pii/S1755436516000037> | Generalized-growth model **C′(t) = r·C(t)^p**; West-African Ebola districts gave **mean p = 0.59 (range 0.14–0.97)** — i.e. EVD growth is typically **sub-exponential**. Justifies damping the projected growth rate rather than extrapolating a constant r. |
| M4 | Viboud C. *et al.*, *The RAPIDD Ebola forecasting challenge: synthesis and lessons learnt*, **Epidemics 2018**. <https://www.sciencedirect.com/science/article/pii/S1755436517301275> · <https://sbfnk.github.io/pubs/viboud18_therapiddebola.pdf> | For **1–4-week-ahead incidence, forecast skill did not scale with model complexity and ensembles beat any single model**. Justifies the deliberately simple damped-growth + Monte-Carlo-ensemble design used here instead of a fitted transmission model. |
| M5 | Funk S. *et al.*, *Assessing the performance of real-time epidemic forecasts: Ebola in Western Area, Sierra Leone, 2014-15*, **PLOS Comput Biol 2019**. <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006785> | Real-time EVD forecasts are well calibrated only at short horizons and degrade sharply by 3–4 weeks — supports the strong widening imposed on +3/+4. |
| M6 | **CDC, *History of Ebola Outbreaks*.** <https://www.cdc.gov/ebola/outbreaks/index.html> | The only two prior Bundibugyo-virus outbreaks: **Uganda 2007 — 131 cases / 42 deaths (32%)**; **DRC 2012 (Orientale) — 62 cases / 34 deaths (55%)**. Pooled **76/193 = 39.4%**. Used as the outer CFR sanity band, not as the forecast CFR. |
| M7 | CEPI, *Bundibugyo virus — what it is and what it is not*. <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | "Previous Bundibugyo outbreaks have had case fatality rates of between **30 percent and 50 percent**"; **no licensed BDBV vaccine** (Ervebo is Zaire-specific) — removes the ring-vaccination brake that truncated recent DRC *Zaire* outbreaks, so growth is damped only gently. |

---

## 2. Framing

**Affected countries (both included): DRC and Uganda.**

* **DRC** — active, accelerating transmission. Included.
* **Uganda** — included as a **contained-but-not-closed** chain, not an excluded medevac/imported-only
  record: the MoH snapshot shows **15 imported and 5 locally acquired** cases among 20 confirmed, i.e.
  genuine autochthonous transmission occurred, with 2 deaths. Transmission is currently interrupted
  (last new confirmed case 2026-06-21; 0 current admissions; 0 active contacts; 821/831 contacts completed
  21-day follow-up) but the outbreak has **not** been declared over: 2026-06-21 + 42 d = **2026-08-02**,
  which is exactly horizon +1.
* **Excluded:** none. `data/processed/` contains no other country.

**Anchors**

| Country | anchor_date | cumulative confirmed cases | cumulative confirmed deaths |
|---|---|---|---|
| DRC | **2026-07-25** (Sat) | **3,200** | **1,405** |
| Uganda | **2026-07-21** (Tue) | **20** | **2** |

**Horizons.** Week-ending day verified as **Sunday**: 2026-07-19 and 2026-07-26 are Sundays, `forecast_date`
2026-07-28 is a Tuesday, and 2026-08-02/09/16/23 are all Sundays (asserted in the script). The DRC feed is
daily and the Uganda dashboard is a daily snapshot, so the Sunday week-ending is a reporting convention
imposed for the forecast, not a property of the feeds.

| horizon | horizon_date | days_from_anchor (DRC) | days_from_anchor (Uganda) |
|---|---|---|---|
| +1 | 2026-08-02 | **8** | **12** |
| +2 | 2026-08-09 | 15 | 19 |
| +3 | 2026-08-16 | 22 | 26 |
| +4 | 2026-08-23 | 29 | 33 |

`+0` = anchor_date, so `cumulative(+k) = anchor + Σ new(+1..+k)`. Note the **+1 increment is 8 days for DRC
and 12 days for Uganda**, not 7 — the anchors are not Sundays. This is why DRC's +1 median (809) is close
to its +2 median (840) despite continued growth, and why Uganda's +1 window carries the largest single-window
importation exposure.

---

## 3. DRC — evidence and arithmetic

### 3.1 The 2026-07-22 bulk reclassification (independently re-derived)

Daily increments around the anchor (from the interpolated daily series):

```
2026-07-18  +77 cases  +37 deaths
2026-07-19  +79        +37
2026-07-20  +50        +32
2026-07-21  +63        +34
2026-07-22 +369       +236   <-- anomaly
2026-07-23  +68        +40
2026-07-24 +102        +45
2026-07-25 +125        +51
```

* Mean of the 7 flanking report days (07-18…07-21, 07-23…07-25): **80.6 cases/day, 39.4 deaths/day**
  ⇒ excess ≈ **+288 cases, +197 deaths** in one day.
* CFR *within* the step = 236/369 = **0.640**, far above the naive cumulative CFR 1405/3200 = 0.439.
* On 07-22 the new-confirmed count exceeded the same-day suspected count (369 vs 318, ratio **1.16**) —
  arithmetically impossible without retrospective confirmation of previously banked suspects and community
  deaths.

**Verdict: a reporting artifact (batch retrospective confirmation + death backfill), not incidence.**
This confirms the turning-point sibling's finding from the raw file. All growth estimation below uses the
**de-spiked** series; the 288/197 remain inside the 3,200/1,405 anchor because the anchor is the *reported*
figure.

Two consequences carried into the model:
1. Raw growth reads are roughly **double** the truth (raw 14-d r = +0.0851/d, R_WL 2.90; de-spiked
   +0.0464/d, R_WL 1.88). The forecast is built on the de-spiked read.
2. The 12,010-strong investigation backlog means **more dumps are likely**, so a discrete batch term is
   added to the *forecast* (§3.5) — it inflates the upper tail and lifts the median slightly.

### 3.2 Growth (de-spiked cases)

Weekly (week-ending Sunday), 7-day-equivalent, de-spiked, with week-over-week ratio:

```
wk end 05-31   216      wk end 07-05   320   x1.250
wk end 06-07   229 x1.06 wk end 07-12   339   x1.059
wk end 06-14   258 x1.13 wk end 07-19   460   x1.357
wk end 06-21   240 x0.93 wk end 07-26   570*  x1.239     (*6 of 7 days observed, scaled 7/6)
wk end 06-28   256 x1.07
```

Log-linear slope of the trailing-7-day de-spiked case total (OLS, with standard error):

| window | r (/day) | weekly ratio | doubling | R_WL (M1/M2) |
|---|---|---|---|---|
| last 14 d | +0.0464 (se 0.0035) | ×1.384 | 14.9 d | 1.88 |
| last 21 d | +0.0257 (se 0.0037) | ×1.197 | 27.0 d | **1.44** |
| last 28 d | +0.0247 (se 0.0022) | ×1.188 | 28.1 d | 1.42 |

Geometric mean of the last four de-spiked weekly ratios = **×1.222/week**. June (wks ending 06-07…06-28)
was a genuine four-week plateau at ×1.037/week (R_WL ≈ 1.08), so this outbreak has a demonstrated
plateau regime as well as the current growth regime.

**Generalized-growth model (M3)** fitted to the de-spiked daily incidence: p̂ = **1.000** on the last 28 days,
p̂ = **0.887** (r̂ = 0.072) on the last 42 days — i.e. essentially exponential recently, mildly
sub-exponential over the longer window. The 42-day GGM projects cumulative **7,120** by 2026-08-23.

**Independent inflow indicators (ceilings on how fast true incidence can be growing):**

| indicator | reading |
|---|---|
| daily suspected-case inflow (July mean 274/day) | log slope **+0.0182/d = ×1.136/week** |
| suspected cases in isolation (occupancy, last 20 report days, mean ≈ 745) | log slope **+0.0023/d = ×1.016/week** — essentially flat for three weeks |
| suspected cases under investigation | 8,382 (07-13) → **12,010** (07-25) = **+43% in 12 d ≈ +3.0%/day** |

Confirmed cases are growing faster (×1.20/wk) than the independent inflow (×1.14/wk) and far faster than
isolation occupancy (×1.02/wk). Part of the July acceleration is therefore **confirmation throughput
catching up**, which is self-limiting; but the exploding investigation backlog guarantees continued
throughput pressure for at least 1–2 weeks. The flat occupancy is genuinely two-sided (true plateau *or*
bed saturation suppressing ascertainment) and is handled by widening, not by shifting the median.

**Anchor incidence level.** De-spiked trailing-7 at the anchor = **568 cases** (81.1/day); de-spiked
trailing-3 = **98.3/day** (68, 102, 125 on 07-23/24/25). In a growing epidemic the 7-day mean sits ~3.5 days
behind, so the instantaneous anchor-day level is 81.1 × e^{0.0257×3.5} ≈ 88.7/day on the 21-day read and
95.4/day on the 14-day read. **I₀ = 93/day** was adopted (lognormal, σ_log = 0.12).

### 3.3 Deaths and CFR

De-spiked weekly deaths (7-day-equivalent) and same-week incremental CFR:

```
wk end 06-21   75   CFR 0.312
wk end 06-28  113   CFR 0.441
wk end 07-05  141   CFR 0.441
wk end 07-12  198   CFR 0.584
wk end 07-19  248   CFR 0.539
wk end 07-26  282*  CFR 0.494     (*7-day-equivalent, de-spiked)
```

* De-spiked death growth is remarkably stable: r = +0.0298 / +0.0279 / +0.0284 /day over 14/21/28 days
  (**×1.22–1.23/week**, R_WL ≈ 1.50) — deaths have sat in one regime for eight weeks, including through
  June when cases plateaued.
* **Lag structure.** Correlation of log weekly deaths against log weekly cases is highest at **lag 0**
  (0.967, vs 0.883 at 1 week and 0.837 at 2 weeks). Pooled incremental CFR over the last six weeks:
  **0.484 at lag 0**, 0.564 at lag 1, 0.644 at lag 2. The textbook onset→death delay is ~9 days (M1), so a
  lag-0 fit is only possible if a large share of confirmations arrive **at or after death** (post-mortem
  swabbing of community deaths). That is corroborated by CFR among resolved cases =
  1405/(1405+571) = **0.711** and by recoveries accruing at only ~17.7/day against deaths at ~48.9/day.
  **Deaths are therefore modelled contemporaneously with reported cases**, not lagged — a deliberate,
  data-driven departure from the usual case→death lag.
* **CFR adopted for new reported cases:** level ~ N(**0.500**, 0.050) with a weekly drift ~ N(−0.010, 0.012),
  clipped to [0.20, 0.80]. Anchors: de-spiked trailing-7 CFR 278/568 = **0.489**; de-spiked trailing-3
  45.3/98.3 = **0.461**; mean of last four weekly CFRs **0.515**. Batch dumps carry a much higher CFR
  (197/288 = **0.684** on 07-22), so batch cases are converted at CFR ~ N(0.65, 0.08).
* **Sanity band.** Historical BDBV CFR is 32–55% (M6/M7, pooled 39.4%). A *confirmed-only* ledger in which
  deaths are ascertained faster than recoveries should sit **above** the true CFR, so an incremental
  reported CFR near 0.50 is exactly what is expected; it is also consistent with the sibling
  under-reporting nowcast's delay-adjusted CFR among ascertained cases (0.520, 90% 0.435–0.605).

### 3.4 Scale check on the central path

Cumulative reported cases at 2026-08-23 (+29 d) under alternative extrapolations from I₀ = 93/day:

| assumption | 29-day increment | cumulative 08-23 |
|---|---|---|
| flat, no growth (r = 0) | 2,697 | 5,897 |
| growth at the **suspected-inflow** rate (r = +0.0182) | 3,552 | 6,752 |
| constant de-spiked growth (r = +0.0257, ×1.20/wk) | 4,006 | 7,206 |
| constant 14-day de-spiked growth (r = +0.0464) | 5,693 | 8,893 |
| GGM p̂ = 0.887 (42-day fit) | — | 7,120 |
| **damped-growth central path used here** (before batch/noise) | 3,365 | **6,565** |
| **posterior median reported (incl. batch dumps)** | 3,483 | **6,683** |

The median sits between "flat" and "constant current growth", nearer the latter — a slowing but still
clearly growing epidemic. It implies the outbreak roughly **doubles again in four weeks**, which is a
*slowdown* relative to the last 20 days (de-spiked ×1.79 from 07-05 to 07-25).

### 3.5 Model specification (DRC)

Daily de-spiked incidence with a **damped growth rate** (M3-motivated), 200,000 draws:

```
r(t)  = r_inf + (r0 - r_inf) · exp(-t / tau)
I(t)  = I0 · exp( ∫_0^t r(s) ds )
```

| parameter | draw | rationale |
|---|---|---|
| `I0` | lognormal(log 93, 0.12) | anchor-day de-spiked incidence, §3.2 |
| `r0` | N(+0.0257, 0.0100) /d | 21-/28-day de-spiked log-linear read; 90% span [+0.009, +0.042] /d = ×1.07–×1.34/wk, covering the 14-day read (+0.046) and the suspected-inflow read (+0.018) |
| `r_inf` | N(−0.0060, 0.0160) /d | asymptotic growth; 90% span [−0.032, +0.020] /d = ×0.80–×1.15/wk — carries the plateau, the true-peak/decline and the sustained-growth tails |
| `tau` | lognormal(log 20 d, 0.45) | damping timescale ≈ one generation interval (15.3 d, M1); 90% ≈ 10–42 d |
| reporting-cutoff lag `L` | 0/1/2/3 days w.p. 0.65/0.20/0.10/0.05, persistent across horizons | the feed has already dropped 6 of 73 report days; "cumulative as reported on horizon_date" is whatever the newest SitRep says |
| batch dump | per window: Bernoulli(0.25) × lognormal(log 200, 0.55) cases | one dump of ~288 landed 3 days before the anchor; 12,010 suspects under investigation, +3.0%/day |
| admin noise | lognormal(0, 0.07) multiplicative, then Poisson | reporting-day noise; parameter uncertainty dominates at these counts |
| CFR | §3.3 | deaths = CFR_trans × transmission cases + CFR_batch × batch cases, then Poisson, capped at cases |

The **ensemble-over-scenarios** construction (M4) is deliberate: rather than one fitted transmission model,
the joint prior over (`r0`, `r_inf`, `tau`) spans continued exponential growth, damped growth, plateau and
genuine peak-and-decline, in proportions broadly consistent with the sibling turning-point probabilities
(P(continued_trend) 0.55 at +1 falling to 0.33 at +4). Realised in the posterior: **P(week-+1 reported new
cases below the current de-spiked run-rate of 649 per 8 days) = 0.16**.

---

## 4. Uganda — evidence and arithmetic

### 4.1 State at anchor (2026-07-21)

* Cumulative confirmed **20**, deaths **2**, recoveries **18**, **current admissions 0**,
  **active contacts under follow-up 0**, 821/831 contacts completed 21-day follow-up.
* Last new confirmed case **2026-06-21** — **30 days** before the anchor and **37 days** before
  `forecast_date`, i.e. well past the 21-day maximum incubation period. Five consecutive zero weeks.
* Surveillance is demonstrably live, so the zeros are informative: 604 alerts (594 verified),
  2,482 persons tested, 5,465 travellers screened (2,105 inbound / 1,714 outbound).
* 42-day rule: 2026-06-21 + 42 d = **2026-08-02** — the earliest end-of-outbreak declaration is horizon +1.
* Realised CFR **2/20 = 0.10**, far below the pooled historical BDBV 39.4% (M6) — early detection and care.

**Median forecast: no change. 0 new cases and 0 new deaths at every horizon; cumulative stays 20 / 2.**
The only question is the upside.

### 4.2 Importation hazard — the upper tail

Calibrated on the in-repo record against DRC confirmed cases as the exposure metric:

| phase | window | DRC new confirmed | Uganda new confirmed | rate per source case |
|---|---|---|---|---|
| 1 — pre-hardening | 2026-05-14 → 06-21 | 1,040 | 20 | **0.01923** |
| 2 — hardened, PoE screening | 2026-06-21 → 07-25 | 2,152 | **0** | Jeffreys Gamma(0.5, 2152): mean **2.32e-4**, median 1.06e-4, 95th **8.93e-4** |

Phase-1's rate applied to phase 2 would have predicted ~41 importations; **0** occurred. The rate collapsed
by roughly two orders of magnitude. Independent corroboration of the *post-collapse* order of magnitude:
the 2018–2020 North Kivu outbreak (~3,470 cases) produced exactly one detected Uganda importation cluster
(Kasese, June 2019), ≈ 2.9e-4 events per source case — within a factor of ~1.3 of the Jeffreys posterior mean.

Model: `λ` = Jeffreys phase-2 posterior ("controls hold") with a **rising probability of control erosion**
(Gamma(2, mean 1.5e-3), i.e. ~1/13 of the phase-1 rate) of **0.03 / 0.07 / 0.11 / 0.15** at +1…+4, absorbing
once triggered. Erosion risk is made to accumulate because DRC's caseload roughly doubles over the window,
because vigilance typically relaxes after an end-of-outbreak declaration, and because the +1 window itself
is 12 days. Exposure is the **simulated DRC reported new cases**, correlated draw-by-draw with the DRC
forecast; the +1 window additionally contains the 664 DRC cases already reported 07-22…07-25 (Uganda's
anchor is four days older than DRC's). Cluster size per event = index case + NegBin secondaries (mean 0.45),
from Uganda's own 15-imported → 5-local record. New-case CFR ~ Beta(2, 6) (mean 0.25, 90% ≈ 0.06–0.52),
straddling Uganda's realised 0.10 and the pooled historical BDBV 0.394.

Resulting posterior probabilities of **any** new Uganda confirmed case by horizon:
**0.25 / 0.35 / 0.46 / 0.56**; of any new death: **0.10 / 0.15 / 0.22 / 0.29**.

*Honest disagreement to flag.* These are **higher** than the sibling turning-point forecast implies for
Uganda (its plateau + reacceleration mass is 0.08 at +1 and 0.14 at +4). Two reasons: (i) the Jeffreys prior
on a zero-count window is deliberately diffuse and keeps real mass on rates up to ~9e-4/case, and (ii) the
exposure metric (DRC *confirmed* cases) is inflated by the confirmation-throughput surge, so the same
per-case rate now generates more expected events. The disagreement affects only the tails — every median
here is 0 — but a reader should treat Uganda's `hi90` as soft. The countervailing argument, not fully
priced in, is that DRC's confirmed-case surge is partly ascertainment rather than new infections near the
border, in which case the true exposure growth is smaller than modelled.

---

## 5. Results

`forecasts/numbers/2026-07-28_full.csv`

### DRC (anchor 2026-07-25: 3,200 cases / 1,405 deaths)

| metric | type | +1 (08-02) | +2 (08-09) | +3 (08-16) | +4 (08-23) |
|---|---|---|---|---|---|
| cases | new | **809** [699–934] (539–1174) | **840** [733–971] (608–1243) | **899** [762–1064] (599–1358) | **935** [761–1144] (558–1516) |
| cases | cumulative | **4,009** [3899–4134] (3739–4374) | **4,849** [4656–5069] (4413–5440) | **5,748** [5449–6086] (5076–6644) | **6,683** [6246–7180] (5703–8020) |
| deaths | new | **407** [342–484] (259–637) | **416** [353–495] (281–659) | **436** [359–530] (272–708) | **444** [351–558] (248–769) |
| deaths | cumulative | **1,812** [1747–1889] (1664–2042) | **2,228** [2112–2363] (1971–2594) | **2,664** [2487–2864] (2272–3199) | **3,108** [2860–3392] (2557–3877) |

*(brackets = 50% interval, parentheses = 90% interval)*

Implied **cumulative** CFR at the median: 0.452 → 0.459 → 0.463 → **0.465** (90% band at +4:
**0.422–0.515**). Implied **incremental** CFR on the median path: 0.503 → 0.499 → 0.494 → 0.489. Both sit
inside the data-supported band (observed de-spiked weekly incremental CFR 0.44–0.58 over the last four
weeks; naive cumulative 0.439 at the anchor and rising ~0.03/week).

### Uganda (anchor 2026-07-21: 20 cases / 2 deaths)

| metric | type | +1 (08-02) | +2 (08-09) | +3 (08-16) | +4 (08-23) |
|---|---|---|---|---|---|
| cases | new | **0** [0–0] (0–3) | **0** [0–0] (0–3) | **0** [0–1] (0–3) | **0** [0–1] (0–4) |
| cases | cumulative | **20** [20–20] (20–23) | **20** [20–21] (20–25) | **20** [20–22] (20–26) | **20** [20–22] (20–28) |
| deaths | new | **0** [0–0] (0–1) | **0** [0–0] (0–1) | **0** [0–0] (0–1) | **0** [0–0] (0–1) |
| deaths | cumulative | **2** [2–2] (2–3) | **2** [2–2] (2–3) | **2** [2–2] (2–4) | **2** [2–3] (2–5) |

---

## 6. Key assumptions, and where the data are thin

1. **The 07-22 step is an artifact, not incidence.** If it were real transmission the true growth rate is
   roughly double and every DRC number here is far too low. The three independent lines of evidence in
   §3.1 (64% within-step CFR, more confirmations than same-day suspects, isolated single-day spike between
   two stable runs) make this unlikely, but it is the single largest structural risk in the DRC forecast.
2. **Deaths modelled contemporaneously with cases (lag 0).** Data-driven (§3.3) but unusual for EVD. If
   detection is in fact less post-mortem-driven than the resolved-case CFR of 0.711 suggests, the death
   forecast is too high at +1/+2 and the intervals should be shifted, not just widened.
3. **Damping is imposed, a turning point is not.** `r_inf` is centred at −0.006/d (≈ ×0.96/week), so the
   *central* path decelerates without turning over inside the window; a peak lives in the lower tail, not
   the median. There is nothing in the case, death, suspect-inflow or isolation-occupancy series that
   evidences a turn, and there is no licensed BDBV vaccine (M7) to engineer one.
4. **Confirmation throughput is treated as part of the forecast target.** Because the target is *reported*
   confirmed counts, the 12,010-case investigation backlog is modelled as an upside (batch term), not
   netted out. A reader wanting true incidence must combine this with
   `forecasts/underreporting/2026-07-28_full.csv`.
5. **Anchor right-truncation.** The DRC anchor is 3 days before `forecast_date` and INSP republishes
   SitReps (`outdated_INSP_reports.csv`). Revisions have historically been upward, so the anchor 3,200/1,405
   may already be low; this is *not* corrected for, which biases the whole DRC path slightly low.
6. **National aggregate only.** The DRC file has no geographic breakdown, so a national path can conceal one
   health zone peaking while another ignites. This limits interval calibration more than it limits the median.
7. **Uganda's upper tail is the thinnest part of this forecast.** It rests on a single 30-to-34-day window
   of zero events and a diffuse prior (§4.2); it is genuinely not identified from 0 events and disagrees
   with the sibling turning-point read. Uganda's *medians* are, by contrast, about as well supported as any
   number here.
8. **Uganda's dashboard is 7 days stale** at `forecast_date`. If it simply stops updating (plausible after a
   2026-08-02 declaration), the reported figures freeze at 20/2 — which reinforces the median but means
   Uganda's zeros should not be read as evidence of surveillance intensity after +1.
9. **Suspected/probable cases and deaths are excluded throughout.** The DRC `suspected` columns behave as
   point-in-time counts rather than cumulatives (28 of 65 consecutive pairs decrease), so they were used
   only as an inflow indicator, never added to the forecast basis.

---

## 7. Self-check (executed by `scripts/numbers_forecast_2026-07-28.py`)

All PASS:

* header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90`
* **32 rows total, 16 per country**; `metric` ∈ {cases, deaths}; `type` ∈ {new, cumulative}; `horizon` ∈ {+1..+4}
* `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` at every row; all values non-negative integers
* 50% and 90% interval widths **non-decreasing with horizon** for every country × metric × type
* `cumulative(+k) median = anchor + Σ new(+1..+k) medians` exactly, for all four series
* cumulative medians non-decreasing and `≥ anchor`; cumulative lower bounds `≥ anchor`
* implied CFR in a data-supported band at every horizon (DRC cumulative 0.452–0.465, incremental
  0.489–0.503, against an observed de-spiked weekly incremental CFR of 0.44–0.58)
* every outbreak figure traces to `data/processed/`; every imported parameter carries a citation in §1.2

Two deliberate post-processing steps are applied and are visible in the script's `widen()` function:
cumulative medians are forced onto the running sum of the weekly-new medians (the raw Monte-Carlo
cumulative median differs by <1%, and the quantiles are shifted by that same small offset), and upper
bounds are raised where discreteness or the unequal 8-/12-day first window would otherwise have made an
interval width shrink with horizon. Uganda's `new` intervals are the only place where this materially
binds, and it binds in the conservative (wider) direction.
