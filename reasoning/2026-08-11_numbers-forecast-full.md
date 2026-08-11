# Four-week-ahead count forecast — 2026 Bundibugyo EVD outbreak (DRC + Uganda)

**forecast_date:** 2026-08-11 (Tuesday)
**Output CSV:** `forecasts/numbers/2026-08-11_full.csv` — 32 rows = 2 countries × 2 metrics × 2 types × 4 horizons
**Scripts:**
- `scripts/numbers_forecast_diagnostics_2026-08-11.py` — data-quality screen, de-spiking, weekly aggregation, growth/GGM/CFR/dispersion reads, leading indicators, back-test of the 2026-08-04 forecast
- `scripts/numbers_forecast_2026-08-11.py` — the 200,000-draw Monte-Carlo forecast and CSV emission (seed 20260811)
- `scripts/numbers_forecast_selfcheck_2026-08-11.py` — an **independent** validator that re-derives the anchors from `data/processed/` and re-checks every constraint against the emitted CSV alone

**Target.** *Reported* **confirmed** cumulative cases and deaths, and the weekly increments, as they will
stand in the national reporting feeds at each horizon date. This is a forecast of **reported counts only**.
It is not a forecast of curve-shape change (`forecasts/turning_points/`), of cross-border spillover
(`forecasts/spread/`), or of true burden net of under-ascertainment (`forecasts/underreporting/`).

**Prior.** `reasoning/2026-08-04_numbers-forecast-full.md` + `forecasts/numbers/2026-08-04_full.csv` were read
as a prior and back-tested (§3). The architecture (damped growth + Monte-Carlo ensemble; Jeffreys importation
hazard for Uganda) is retained. **The central DRC path is revised down again and now declines rather than
plateaus**, and three of the prior's parameter choices are replaced with quantities estimated from the data
this week. Nothing was copied.

---

## 1. Sources

### 1.1 Outbreak figures — repository only

| Item | File | Provenance |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation, 2026-05-14 → **2026-08-08** | `data/processed/DRC_numerical_data_daily.csv` | INSP RDC daily SitReps, mirrored via `INRB-UMIE/BDBV2026-Data`. `DRC_numerical_data_daily_metadata.json` gives raw base `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` and records the GitHub series latest as **2026-08-08 → 4209 cases / 1916 deaths / 828 recovered / 595 in isolation**, matching the CSV's last row exactly. |
| Uganda daily new/cumulative confirmed cases, 2026-05-15 → **2026-07-28** (66 rows, unchanged from last week) | `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda MoH dashboard |
| Uganda snapshot (deaths, recoveries, admissions, contacts, imported/local split, testing, screening) at **2026-07-21 and 2026-07-28** | `data/processed/uganda/numerical_data_uganda_numerical_values.csv`, `numerical_data_uganda_metadata.json` | Uganda MoH dashboard |
| Evidence that INSP SitReps get revised/superseded | `data/processed/outdated_INSP_reports.csv` (3 supersessions) | — |

Both feeds are **national-authority** sources (INSP RDC; Uganda MoH), so no WHO-vs-aggregator reconciliation was
required and none was performed. Anchors are kept **per country** and never mixed.
**No current-outbreak figure in this document or in the CSV comes from the web.**

*Revision check.* `git diff a576469 94c18cb -- data/processed/` shows six appended DRC rows and **one
back-revision**: `national_suspected_cases_under_investigation` at 2026-08-02 was changed **14,466 → 14,050**.
No confirmed-case or confirmed-death value was back-revised. So the backlog series *is* revisable (the prior
quoted the now-superseded 14,466), while the two series that matter here are append-only so far.

### 1.2 Data-quality screen — one row rejected

The diagnostics run two screens over the DRC ledger. Both flag exactly one row:

```
2026-08-04   3973 cases / 1801 deaths
2026-08-06      5 cases /   53 deaths   <-- rejected
2026-08-08   4209 cases / 1916 deaths
```

`2026-08-06` is the only non-monotone pair in the whole series **and** the only row where confirmed deaths
exceed confirmed cases. `DRC_numerical_data_daily_metadata.json` shows it came from the INSP-scraper
fallback path (`insp_gap_fallbacks`, report #84, `https://insp.cd/sitrep-n084-mvebdb-06-08-2026/`,
`downloaded_report: false`) with values `{cases: 5, deaths: 53, recovered: 3, suspected: 4, isolation: 2}` —
a grid mis-parse, not a data point. It is **excluded** from every calculation. The metadata also records that
the 2026-08-07 fallback (report #85) returned no values at all, and 2026-08-05 returned only the backlog
column. **The authoritative cases/deaths series therefore jumps 2026-08-04 → 2026-08-08.**

### 1.3 Method / parameter sources — web, cited, re-verified 2026-08-11, no outbreak counts taken

| # | Source (accessed 2026-08-11) | What is used |
|---|---|---|
| M1 | WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months of the Epidemic and Forward Projections*, **NEJM 2014;371:1481–95**. <https://pubmed.ncbi.nlm.nih.gov/25244186/> | Verified this week: mean incubation **11.4 d**, mean serial interval **15.3 d**, R₀ 1.71 (Guinea) / 1.83 (Liberia) / 2.02 (Sierra Leone), CFR among persons with known outcome **70.8% (95% CI 69–73)**. Serial interval used as the generation interval (§4.5 damping timescale, §6 R sanity check); the 70.8% is the benchmark for the resolved-case CFR read in §4.4. |
| M2 | Wallinga J. & Lipsitch M., *How generation intervals shape the relationship between growth rates and reproductive numbers*, **Proc R Soc B 2007;274:599–604**. <https://pubmed.ncbi.nlm.nih.gov/17476782/> | "The shape of the generation interval distribution determines which equation is appropriate for inferring the reproductive number from the observed growth rate." Gamma-GI form **R = (1 + r/b)^a**, with a = (μ/σ)² = 2.707 and b = μ/σ² = 0.1769 d⁻¹ from M1's 15.3 ± 9.3 d. Used only as a plausibility check on r (§6). |
| M3 | Viboud C., Simonsen L., Chowell G., *A generalized-growth model to characterize the early ascending phase of infectious disease outbreaks*, **Epidemics 2016**. <https://pubmed.ncbi.nlm.nih.gov/27266847/> | Verified this week: GGM **C′(t) = r·C(t)^p**; for West-African EVD the deceleration parameter varied by district, **mean p = 0.59, range 0.14–0.97**; "sub-exponential patterns are common". Justifies damping rather than extrapolating a constant r. |
| M4 | Viboud C. *et al.*, *The RAPIDD Ebola forecasting challenge: synthesis and lessons learnt*, **Epidemics 2018**. <https://www.sciencedirect.com/science/article/pii/S1755436517301275> · <https://sbfnk.github.io/pubs/viboud18_therapiddebola.pdf> | For 1–4-week-ahead incidence, prediction performance did not scale with model complexity; the best short-term models were **reactive models with few parameters fitted to a short and recent part of the outbreak**, and Bayesian-average **ensembles beat any individual model**. Justifies (a) the simple damped-growth + MC-ensemble design and (b) re-fitting on the recent window. |
| M5 | Funk S. *et al.*, *Assessing the performance of real-time epidemic forecasts: Ebola in Western Area, Sierra Leone, 2014-15*, **PLOS Comput Biol 2019**. <https://pubmed.ncbi.nlm.nih.gov/30742608/> | Verified this week: "Good probabilistic calibration was achievable at short time horizons of one or two weeks ahead but model predictions were increasingly unreliable at longer forecasting horizons." Supports the strong widening imposed on +3/+4 and the caveat in §8.11. |
| M6 | **CDC, *History of Ebola Outbreaks*.** <https://www.cdc.gov/ebola/outbreaks/index.html> | The prior Bundibugyo-virus outbreaks: **Uganda 2007 — 131 cases / 42 deaths (32%)**; **DRC 2012 — 62 cases / 34 deaths (55%)**. Pooled 76/193 = **39.4%**. Outer CFR sanity band only. |
| M7 | CEPI, *Bundibugyo virus — what it is and what it is not*. <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | Verified this week: "Previous Bundibugyo outbreaks have had case fatality rates of between 30 percent and 50 percent"; "There are no licensed vaccines for Bundibugyo virus, but some candidate vaccines have been looked at in preclinical testing." No ring-vaccination brake ⇒ no sharp truncation is engineered into the decline. |
| M8 | Lau M.S.Y. *et al.*, *Spatial and temporal dynamics of superspreading events in the 2014–2015 West Africa Ebola epidemic*, **PNAS 2017**. <https://www.pnas.org/doi/10.1073/pnas.1614595114> | Offspring distribution NB with EVD **k ≈ 0.37**; k < 1 ⇒ substantial superspreading. Used for the Uganda importation-cluster size distribution (k = 0.40). |
| M9 | Hanley J.A. & Lippman-Hand A., *If nothing goes wrong, is everything all right?*, **JAMA 1983;249:1743–5**. <https://jhanley.biostat.mcgill.ca/c607/ch08/zero_numerator.pdf> | Rule of three: with 0 events in n, the 95% upper bound is 3/n. Cross-checks the Jeffreys posterior for Uganda's zero-importation window (§7.2). |
| M10 | WHO recommended criteria for declaring the end of an EVD outbreak. <https://www.who.int/docs/default-source/inaugural-who-partners-forum/who-recommended-criteria-for-declaring-the-end-of-the-ebola-virus-disease-outbreak.pdf> | **42 days = 2 × the 21-day maximum incubation period** after the last case's second negative test/discharge. Used to date Uganda's end-of-outbreak clock. |

---

## 2. Framing

**Affected countries (both included): DRC and Uganda.**

* **DRC** — active transmission. Included.
* **Uganda** — included as a **contained-but-not-closed** chain, not an excluded medevac/imported-only record:
  the MoH snapshot shows **15 imported and 5 locally acquired** among 20 confirmed, i.e. genuine autochthonous
  transmission occurred, with 2 deaths. Transmission is interrupted (last new confirmed case **2026-06-21**;
  0 current admissions; 0 active contacts; 821/831 contacts completed 21-day follow-up). The 42-day clock (M10)
  expired **2026-08-02**; at `forecast_date` it is **51 days** since the last case and **77 days** by +4. The
  repository contains no end-of-outbreak field, so the chain is treated as open but forecast at its frozen level.
* **Excluded:** none. `data/processed/` contains no other country.

**Anchors** (latest reliable cumulative confirmed figures per country, re-derived independently by the
self-check script directly from `data/processed/`)

| Country | anchor_date | cumulative confirmed cases | cumulative confirmed deaths |
|---|---|---|---|
| DRC | **2026-08-08** (Saturday) | **4,209** | **1,916** |
| Uganda | **2026-07-28** (Tuesday) | **20** | **2** |

**Horizons.** Week-ending day verified as **Sunday** in both scripts; `forecast_date` 2026-08-11 is a Tuesday,
so 2026-08-09 (a Sunday) is *before* the forecast date and the first horizon is 2026-08-16.

| horizon | horizon_date | weekday | days_from_anchor (DRC) | days_from_anchor (Uganda) |
|---|---|---|---|---|
| +1 | 2026-08-16 | Sunday | **8** | **19** |
| +2 | 2026-08-23 | Sunday | 15 | 26 |
| +3 | 2026-08-30 | Sunday | 22 | 33 |
| +4 | 2026-09-06 | Sunday | 29 | 40 |

`+0` = anchor_date, so `cumulative(+k) = anchor + Σ new(+1..+k)`. The DRC anchor is a **Saturday**, so the
DRC `+1` window is **8 days** and +2/+3/+4 are clean 7-day weeks. Uganda's anchor is 14 days old, so its +1
window is 19 days and already contains **767 DRC confirmed cases reported 2026-07-28 → 08-08** as fixed,
known importation exposure (DRC cumulative at 07-28 interpolated as 3,442 between 07-27 = 3,360 and
07-30 = 3,605).

---

## 3. Back-test of the 2026-08-04 forecast (why the DRC path is revised down again)

The prior anchored on 2026-08-02 (3,802 / 1,707) and its **+1 was 2026-08-09**, which the data do not reach:
the feed ends 2026-08-08. Nowcasting one day forward at the trailing-7 de-spiked rate (65.86 cases/day,
37.00 deaths/day) gives an estimated 2026-08-09 of **≈4,275 / ≈1,953**.

| DRC, cumulative @ 2026-08-09 | forecast median | 50% | 90% | est. actual | error | inside? |
|---|---|---|---|---|---|---|
| confirmed cases | 4,362 | 4,292–4,452 | 4,209–4,700 | **≈4,275** | **−87 (−2.0%)** | 50% ✗, 90% ✓ |
| confirmed deaths | 1,985 | 1,941–2,042 | 1,891–2,209 | **≈1,953** | **−32 (−1.6%)** | 50% ✓, 90% ✓ |

On the **increment**, which is what the model actually forecast, the miss is again larger and again in the
same direction: realised 6-day increment **+407 cases / +209 deaths** = a 7-day-equivalent of **475 / 244**,
against weekly-new medians of 560 / 278 → **realised/forecast = 0.848 / 0.877**.

**Two consecutive weeks below the 25th percentile on the increment** (0.744/0.742 last week, 0.848/0.877 this
week). The pattern is a persistent *level/centring* error, not an under-dispersed predictive — both weeks
landed inside the 90% band. The response is therefore to move the centre, which this week means adopting a
declining rather than a flat central path (§4.3), while keeping the bands wide (§4.6).

---

## 4. DRC — evidence and arithmetic

### 4.1 The 2026-07-22 bulk reclassification (unchanged, still de-spiked)

The outlier detector (>3× the ±4-day local median and >100 excess) still flags exactly one day in the whole
series:

```
2026-07-21  + 63 cases  + 34 deaths
2026-07-22  +369        +236        <-- anomaly, local median 72, local mean 78.2 / 38.5
2026-07-23  + 68        + 40
```
Excess **+291 cases / +198 deaths**; within-step CFR 236/369 = **0.640** against a naive cumulative CFR of
1916/4209 = 0.455. **Verdict unchanged: reporting artifact, not incidence.** All growth estimation below uses
the de-spiked series; the 291/198 remain inside the 4,209/1,916 anchor because the anchor is the *reported*
figure. **17 days have now passed with no second dump.**

### 4.2 The curve has turned down — four independent readings

**(a) Weekly de-spiked totals (week-ending Sunday, 7-day-equivalent) and week-over-week ratios**

```
wk end 06-21   240.0   x0.930      wk end 07-19   460.0   x1.357
wk end 06-28   255.5   x1.065      wk end 07-26   548.0   x1.191
wk end 07-05   320.5   x1.254      wk end 08-02   540.0   x0.985
wk end 07-12   339.0   x1.058      wk end 08-09   474.8   x0.879   <-- 6 of 7 days observed
```
The last four ratios are **monotone decreasing: 1.357 → 1.191 → 0.985 → 0.879**, i.e. **two consecutive
sub-1 weeks**. Deaths do the same: 248 → 272 → 270 → 243.8 (×1.253 → ×1.097 → ×0.993 → **×0.903**).

**(b) The same read without any interpolation**, straight off the reported cumulative ledger:

```
07-26  3262 / 1437  ->  08-02  3802 / 1707   7 d   +540 / +270   =  77.14 / 38.57 per day
08-02  3802 / 1707  ->  08-08  4209 / 1916   6 d   +407 / +209   =  67.83 / 34.83 per day
```
Ratio on the per-day rate **×0.879 (cases) / ×0.903 (deaths)** ⇒ **r = −0.0184 / −0.0146 per day**. Both
endpoints are hard reported numbers; nothing here depends on the gap-spreading. *Day-of-week check:* the
6-day window is Mon–Sat and the missing day is a Sunday. Over the whole series the Mon–Sat mean is only
**0.25%** above the all-week mean (last 5 weeks: 1.9% above), so the 7/6 scaling overstates the weekly total
by ≲2% — if anything the true ratio is slightly *lower* than 0.879.

**(c) Log-linear growth reads** on de-spiked daily incidence (gap-spread), all windows:

| window | r on daily incidence | se | ×/week | R (M1/M2) |
|---|---|---|---|---|
| last 10 d | **−0.0277** | 0.0197 | ×0.824 | 0.63 |
| last 14 d | **−0.0234** | 0.0118 | ×0.849 | 0.68 |
| last 21 d | −0.0090 | 0.0084 | ×0.939 | 0.87 |
| last 28 d | +0.0071 | 0.0060 | ×1.051 | 1.11 |
| last 42 d | +0.0171 | 0.0038 | ×1.127 | 1.29 |

Unlike last week (where the daily and trailing-7 estimators disagreed in sign) every window out to 21 days is
now negative, and the sign flip sits between 21 and 28 days — exactly where the turn occurred. Nested trailing
means fall monotonically as the window shortens: trailing-28 **71.1**/day, trailing-21 75.0, trailing-14 72.1,
trailing-10 68.6, trailing-7 **65.9**, trailing-5 67.0, trailing-3 **59.0**.

**(d) Leading / capacity indicators over the last 21 days** — all now point the same way:

| indicator | reading | direction |
|---|---|---|
| suspected cases **in isolation** (occupancy) | r = −0.0062/d, **×0.957/wk**; 724 (07-18) → 773 (07-25) → 707 (08-02) → **595 (08-08)** | **falling hard** (−16% in 6 days) |
| **recoveries** | 727 (08-02) → **828 (08-08)** = +16.8/day, r = +0.0293/d | rising |
| suspected-case daily **inflow** | ~270/day at 08-04, r = +0.0045/d over 21 d | flat |
| suspected cases **under investigation** (backlog) | 12,010 (07-25) → 13,882 (07-27) → 14,050 (08-02) → 13,393 (08-04) → **14,673 (08-05)** | still large, no longer clearly accelerating |

The isolation-occupancy collapse is the strongest corroboration: it is a stock, not a flow, so it falls only
when discharges/deaths exceed admissions. The backlog remains the one upside indicator — 14,673 suspected
cases still under investigation against 4,209 confirmed — and is why the right tail stays fat (§4.6).

**(e) GGM (M3)** on the de-spiked series is now **uninformative and is not used**: fitted p̂ = 0.650 (42-d),
0.663 (56-d), 0.332 (28-d), −0.264 (21-d), −1.030 (14-d). The GGM is a model of the *ascending* phase; once
incidence declines while C(t) still grows, log I regressed on log C returns meaningless negative exponents.
Only the 42/56-day fits (p̂ ≈ 0.65, straddling M3's West-African district mean p = 0.59) are quoted, as
retrospective confirmation that this outbreak's ascent was sub-exponential.

### 4.3 Anchor incidence level

De-spiked trailing-7 at the anchor = **65.86 cases/day**. That window is centred ≈3 days before the anchor,
so at r ≈ −0.015/d the corresponding level *at* the anchor is 65.86 × exp(−0.015 × 3) = **62.96/day**. This is
the same centring correction the prior applied *upward* and got burned by; with growth now clearly negative it
runs the other way and is applied **downward**. It is bracketed by the independent candidates:

| estimate of the daily case rate at the anchor | value |
|---|---|
| OLS-10d fitted level at the anchor | 59.53 |
| **last observed 4-day segment (08-04 → 08-08)** | **59.00** |
| OLS-14d fitted level at the anchor | 60.77 |
| **adopted I₀** | **62.96** |
| trailing-7 mean (uncorrected) | 65.86 |
| OLS-21d fitted level at the anchor | 66.67 |
| last observed 6-day segment (08-02 → 08-08) | 67.83 |
| OLS-28d fitted level at the anchor | 75.86 |

`I₀ ~ lognormal(log 62.96, 0.12)`, whose 90% interval (51.7–76.6) covers every candidate above.

### 4.4 Deaths and CFR

De-spiked weekly incremental CFR, full weeks:

```
wk end 06-28  0.440    wk end 07-19  0.539
wk end 07-05  0.441    wk end 07-26  0.496
wk end 07-12  0.584    wk end 08-02  0.500
```
Mean of the last six **0.5002** (range 0.440–0.584, sd 0.056). Trailing-21 incremental CFR **0.5006**,
trailing-14 **0.5064**; the 6-day partial week 08-02 → 08-08 gives 209/407 = **0.514**. The trailing-7 value
(0.562) is distorted by a single day, 2026-08-02, which reported +54 cases and +50 deaths.

* **Lag structure, re-estimated on 11 complete weeks:** corr(log weekly deaths, log weekly cases) is highest
  at **lag 0** (**0.9673**, vs 0.8977 at 1 week and 0.8649 at 2 weeks). Pooled incremental CFR 0.430 (lag 0),
  0.507 (lag 1), 0.606 (lag 2). Corroboration that deaths are ascertained ahead of recoveries: CFR among
  **resolved** cases = 1916/(1916+828) = **0.6983**, essentially M1's known-outcome CFR of 70.8%, while
  recoveries accrue at 16.8/day against deaths at 34.8/day.
* **Adopted:** deaths are driven **contemporaneously** with reported cases, with a **small one-week lag
  component** — the effective case rate feeding deaths in window *k* is
  `(1−w)·rate_k + w·rate_{k−1}` with `w ~ Beta(2, 8)` (mean 0.20). This is the one structural change from the
  prior's pure lag-0 model, and it is motivated by the data: deaths fell more slowly than cases this week
  (×0.903 vs ×0.879), exactly what a small lag produces on a declining curve. On a curve declining at
  ×0.88/week, the mixture raises the implied incremental CFR by a factor of ≈1.03.
* CFR level per draw ~ N(**0.503**, 0.040), weekly drift ~ N(0, 0.010), clipped to [0.30, 0.72].
  Batch-dump cases convert at CFR ~ N(**0.66**, 0.08) (observed 198/291 = 0.680 inside the 07-22 step).
* **Sanity band.** Historical BDBV CFR 30–55% (M6/M7, pooled 39.4%). A *confirmed-only* ledger in which deaths
  are ascertained faster than recoveries must sit **above** the true infection CFR, so a reported incremental
  CFR near 0.50 against a naive cumulative CFR of 0.455 is what is expected.

### 4.5 Model specification (DRC)

Damped-growth daily de-spiked incidence (M3-motivated), ensemble over scenarios (M4), 200,000 draws, seed
20260811:

```
r(t) = r_inf + (r0 - r_inf) * exp(-t / tau)
I(t) = I0 * exp( r_inf*t + (r0 - r_inf)*tau*(1 - exp(-t/tau)) )
```
with the window totals taken as exact integrals of `I(t)` on a 0.25-day grid.

| parameter | draw | rationale |
|---|---|---|
| `I0` | lognormal(log **62.96**, 0.12) cases/day | §4.3 |
| `r0` | N(**−0.015**, **0.018**) /d | Centre sits between the segment-ratio read (−0.0184) and the 21-d OLS (−0.0090), i.e. deliberately *less* negative than the 10-/14-day OLS reads (−0.0277/−0.0234) so one steep week is not extrapolated. sd from the spread **across** estimators (sd 0.0138 over the five recent reads −0.0277/−0.0234/−0.0184/−0.0090/+0.0071) combined with their sampling se (0.008–0.020): √(0.0138²+0.012²) = 0.0183. 90% span [−0.045, +0.015]/d = **×0.73–×1.11/wk**; **20% of draws still have r0 > 0**. |
| `r_inf` | N(**−0.022**, **0.026**) /d | Asymptotic growth, essentially unidentified. Centre implies ×0.857/week, a mild *steepening* of the decline, motivated by the falling isolation stock and rising recoveries. 90% span [−0.065, +0.021]/d; **20% of draws have r_inf > 0** (decline stalls or reverses). |
| `tau` | lognormal(log 21 d, 0.50) | damping timescale ≈ one generation interval (15.3 d, M1); 90% ≈ 9–48 d |
| reporting staleness `L` | 0/1/2/3 d w.p. **0.833/0.095/0.048/0.024**, persistent per draw | **Measured, not assumed** this week: for every calendar day in the last 42, how old is the newest usable record? Mean 0.262 d. On Sundays specifically the mean is 0.083 d (11 of 12 Sundays carry a record), so this is conservative for Sunday horizons. Replaces the prior's judgement-based 0.70/0.18/0.08/0.04. |
| batch dump | per 7 days: Bernoulli(**0.12**) × lognormal(log 250, 0.60) cases, scaled to window length | empirical base rate 1 dump in 12.5 weeks = 0.080/wk; uplifted ~1.5× because the 14,673-case backlog is a large reservoir. Reduced from the prior's 0.15 after two consecutive dump-free weeks. |
| count noise | negative binomial (gamma-Poisson) with **empirically estimated daily dispersion**: cases **k = 12.80**, deaths **k = 17.17**; a window of *n* days uses k = n·k_daily | var/mean = 6.62 (cases) over the 19 usable de-spiked consecutive-day increments in the last 28 days. This week's death estimate (k = 45.44) is discarded in favour of last week's more conservative 17.17, since 19 pairs cannot distinguish them and the wider choice is the safe one. ⇒ ~11% CV on a weekly total, against a 10.4% sd of the log residual of weekly totals about a 3-week centred trend. |
| regime noise | ×lognormal(0, 0.06) | shared multiplicative reporting-regime noise, applied to cases and deaths together so they stay correlated |
| CFR | §4.4 | deaths = NB(CFR·(lag-mixed transmission rate)·window + CFR_batch·batch); cumulative deaths capped at cumulative cases |

### 4.6 Scale check on the central path

28/29-day increment from the anchor (4,209 / 1,916) under alternative extrapolations, with the probability the
forecast's +4 cumulative-case predictive assigns to reaching that level:

| assumption | cum 2026-09-06 | P(forecast ≥ this) |
|---|---|---|
| hard turn, r = −0.045/d | 5,259 | 0.935 |
| **posterior median reported (this forecast)** | **5,699** | 0.572 |
| **last observed weekly ratio ×0.879 sustained** | **5,679** | 0.592 |
| 21-d daily OLS (r = −0.0090) sustained | 5,899 | 0.388 |
| flat at the last 4-day rate (59.0/day) | 5,920 | 0.371 |
| flat at trailing-7 (65.86/day) | 6,119 | 0.234 |
| flat at the last 6-day segment (67.83/day) | 6,176 | 0.202 |
| 28-d daily OLS (r = +0.0071) sustained | 6,289 | 0.150 |

The median sits essentially **on top of "the observed weekly decline continues at its observed rate"** and
comfortably below every flat-level scenario. It implies the reported outbreak grows **+35.4% in four weeks**
(4,209 → 5,699), against **+118.5%** over the preceding four weeks on the raw reported ledger
(1,926 at 07-11 → 4,209) and **+103.4%** de-spiked. The turn is *read from the data* (§4.2), not imposed:
20% of draws still have r0 > 0 and 20% have r_inf > 0.

---

## 5. Results

`forecasts/numbers/2026-08-11_full.csv`

### DRC (anchor 2026-08-08: 4,209 cases / 1,916 deaths)

| metric | type | +1 (08-16, 8 d) | +2 (08-23) | +3 (08-30) | +4 (09-06) |
|---|---|---|---|---|---|
| cases | new | **475** [408–557] (323–793) | **379** [315–464] (245–715) | **337** [264–437] (188–683) | **299** [218–416] (139–694) |
| cases | cumulative | **4,684** [4617–4766] (4532–5002) | **5,063** [4941–5221] (4801–5549) | **5,400** [5212–5633] (5000–6065) | **5,699** [5440–6017] (5150–6594) |
| deaths | new | **246** [208–293] (161–450) | **195** [160–245] (121–410) | **174** [135–229] (94–383) | **154** [111–217] (70–386) |
| deaths | cumulative | **2,162** [2124–2209] (2077–2366) | **2,357** [2287–2448] (2209–2660) | **2,531** [2426–2666] (2309–2930) | **2,685** [2542–2864] (2384–3198) |

*(brackets = 50% interval, parentheses = 90% interval)*

The +1 window is 8 days; its 7-day-equivalent median is 475 × 7/8 = **416**, i.e. **×0.876** on the observed
474.8 — matching the observed weekly ratio of 0.879. The successive 7-day-equivalent windows then decay
×0.912 (+2/+1), ×0.889 (+3/+2) and ×0.887 (+4/+3) — a decline that is sustained but not accelerating.

Implied **cumulative** CFR on the median path: 0.4616 → 0.4655 → 0.4687 → **0.4711** (per-draw 90% interval at
+4: **0.450–0.504**). Implied **incremental** CFR: 0.518 → 0.514 → 0.516 → 0.515 (per-draw 90% at +4:
0.383–0.688). Both sit inside the data-supported band: observed de-spiked weekly incremental CFR 0.440–0.584
over the last six weeks, 0.514 in the most recent partial week, and a naive cumulative CFR of 0.455 at the
anchor.

Interval widths, all non-decreasing with horizon:

```
cases  cumulative  50%   149 -> 280 -> 421 -> 577       90%   470 -> 748 -> 1065 -> 1444
deaths cumulative  50%    85 -> 161 -> 240 -> 322       90%   289 -> 451 ->  621 ->  814
```
At +4 the 90% band is ±13% of the median on cases and ±15% on deaths.

### Uganda (anchor 2026-07-28: 20 cases / 2 deaths)

| metric | type | +1 (08-16) | +2 (08-23) | +3 (08-30) | +4 (09-06) |
|---|---|---|---|---|---|
| cases | new | **0** [0–0] (0–2) | **0** [0–0] (0–2) | **0** [0–0] (0–2) | **0** [0–0] (0–2) |
| cases | cumulative | **20** [20–20] (20–22) | **20** [20–20] (20–22) | **20** [20–20] (20–23) | **20** [20–21] (20–23) |
| deaths | new | **0** [0–0] (0–1) | **0** [0–0] (0–1) | **0** [0–0] (0–1) | **0** [0–0] (0–1) |
| deaths | cumulative | **2** [2–2] (2–3) | **2** [2–2] (2–3) | **2** [2–2] (2–3) | **2** [2–2] (2–3) |

---

## 6. R sanity check

Converting the growth reads to R with M2's gamma-GI formula and M1's 15.3 ± 9.3 d serial interval
(a = 2.707, b = 0.1769 d⁻¹): r = −0.0277 → R = 0.63; r = −0.0234 → 0.68; r = −0.0184 → 0.74;
**r = −0.015 (adopted r0) → R = 0.79**; r = −0.0090 → 0.87; r = +0.0071 → 1.11. The adopted central path
therefore corresponds to R ≈ 0.79 falling toward ≈0.70, which is an entirely ordinary controlled-EVD value and
well inside the range implied by M1's country R₀ estimates (1.71–2.02) under a partially effective response.
This is a *plausibility* check on the reported-count model, not an independent transmission estimate.

---

## 7. Uganda — evidence and arithmetic

### 7.1 State at anchor (2026-07-28) — the feed has stopped

* Cumulative confirmed **20**, deaths **2**, recoveries **18**, **current admissions 0**, **active contacts
  under follow-up 0**, 821/831 contacts completed 21-day follow-up, 604 alerts (594 verified), 2,482 persons
  tested, 5,465 travellers screened.
* Last new confirmed case **2026-06-21** — **37 consecutive zero-case reporting days** to the end of the
  series, **51 days** before `forecast_date`, **77 days** by +4.
* 42-day rule (M10): 2026-06-21 + 42 d = **2026-08-02**, now nine days past. An end-of-outbreak declaration is
  overdue and would freeze the ledger at 20 / 2 by construction.
* Realised CFR **2/20 = 0.10**, far below pooled historical BDBV 39.4% (M6) — early detection and care.

**⚠ Escalated from last week: the Uganda feed has not moved at all.** `numerical_data_uganda_cases.csv` still
has **66 rows ending 2026-07-28** — byte-identical to last week's file; the 07-21 and 07-28 dashboard
snapshots are identical on **every** field; and `numerical_data_uganda_metadata.json` has rolled
`dashboard_updated_relative` from "Updated 7 days ago" to **"Updated 10 days ago"** while
`dashboard_as_of_date` stayed at **2026-07-28**. That is the signature of a dashboard that stopped being
updated, not of a surveillance system reporting zeros. Two consequences, pulling opposite ways, both applied:
the importation *hazard* is not allowed to fall further on the strength of these zeros, while the probability
that a real event becomes *visible in this feed* by a horizon date is discounted to **0.75 per window**
(down from 0.85).

**Median forecast: no change. 0 new cases and 0 new deaths at every horizon; cumulative stays 20 / 2.**
The entire question is the upside.

### 7.2 Importation hazard — the upper tail

Calibrated on the in-repo record with DRC reported confirmed cases as the exposure metric:

| phase | window | DRC new confirmed | Uganda new confirmed | rate per source case |
|---|---|---|---|---|
| 1 — pre-hardening | 2026-05-14 → 06-21 | 1,040 | 20 | **0.01923** |
| 2 — hardened, PoE screening | 2026-06-21 → **08-08** | **3,161** | **0** | Jeffreys Gamma(0.5, 3161): mean **1.582e-4**, median 7.20e-5, 90th 4.28e-4, **95th 6.08e-4** |

Phase-1's rate applied to phase-2 exposure would have predicted **60.8** importations; **0** occurred. Rule of
three (M9): 3/3161 = **9.49e-4**, so the Jeffreys 95th (6.08e-4) is the *tighter* of the two — the tail is not
artificially inflated. Phase 2 gained 407 more zero-event source cases this week, which is why the posterior
mean fell from 1.816e-4 to 1.582e-4.

Model: `λ` = the Jeffreys phase-2 posterior ("controls hold") with an **absorbing control-erosion** scenario
(`λ ~ Gamma(2, mean 1.4e-3)`, ≈1/14 of the phase-1 rate) of cumulative probability
**0.020 / 0.040 / 0.065 / 0.090** at +1…+4 — reduced again from last week's 0.025/0.050/0.080/0.110 because
DRC's caseload is now *declining* rather than plateauing and another 407 source cases produced no event; kept
non-zero and rising because vigilance typically relaxes after an end-of-outbreak declaration. Exposure is the
**simulated DRC reported new cases**, correlated draw-by-draw with the DRC forecast; the +1 window
additionally contains the **767** DRC cases already reported 07-28 → 08-08. Cluster size per event = index +
NegBin secondaries, mean **0.35** (Uganda's own 15 imported → 5 local = 0.333) with dispersion **k = 0.40**
(M8, EVD k ≈ 0.37). New-case CFR ~ Beta(2, 6) (mean 0.25, 90% ≈ 0.06–0.52), straddling Uganda's realised 0.10
and pooled historical BDBV 0.394.

Resulting posterior probabilities of **any** new *reported* Uganda confirmed case by horizon:
**0.140 / 0.196 / 0.237 / 0.273**; of any new death: **0.043 / 0.063 / 0.080 / 0.096**.
P(cumulative cases ≥ 25) = 0.005 / 0.013 / 0.021 / 0.030, which is what sets `hi90` = 22/22/23/23.
P(cumulative deaths ≥ 3) = 0.043 / 0.063 / 0.080 / 0.096 — just under 0.05 at +1, so the raw q95 there is 2;
the reported `hi90` of 3 comes from the anti-collapse floor described in §9.

*Revision from last week.* These are again **lower** (0.145/0.221/0.285/0.341 a week ago), for three reasons in
order of size: (i) DRC exposure over the four windows is now ~1,500 simulated cases instead of ~2,200;
(ii) the Jeffreys posterior tightened on 407 more zero-event source cases; (iii) the lower erosion ladder,
partly offset by the tighter visibility discount.

---

## 8. Key assumptions, and where the data are thin

1. **The turn is read, not imposed — but it rests on 13 days of data.** Two consecutive sub-1 weekly ratios
   (0.985, 0.879), negative OLS on the 10/14/21-day windows, and a 16%-in-6-days fall in isolation occupancy.
   Against that: the sd of the log residual of weekly de-spiked totals about a 3-week centred trend is 0.104,
   so a *ratio* of two consecutive weeks carries 0.104·√2 = 0.147 in log — the observed 0.879 (ln = −0.129) is only **0.88 sd** from flat. That
   is why `r0` is centred at −0.015 rather than at the steeper −0.023/−0.028 reads, and why 20% of draws still
   grow. The June precedent matters: weeks ending 06-07…06-28 were a genuine four-week plateau (×1.037/week)
   that then **reaccelerated** to ×1.36/week by mid-July. A repeat lives in the upper tail.
2. **Reported confirmations are throughput-limited, and that is part of the target.** 14,673 suspected cases
   remain under investigation against 4,209 confirmed. Because the target is *reported* confirmed counts, that
   backlog is modelled as an upside (batch term), not netted out. **The largest structural risk here is that a
   throughput or reconciliation change lifts reported counts without any change in true incidence** — and the
   converse, that the reported decline partly reflects a lab/team drawdown rather than falling transmission.
   Readers wanting true incidence must combine this with `forecasts/underreporting/`.
3. **A three-day hole sits immediately before the anchor.** The authoritative series jumps 2026-08-04 → 08-08
   (§1.2), so the most recent 4 days are one reported increment (+236 cases / +115 deaths = 59.0/day), not
   four independent observations. The 7-/10-day OLS reads inherit four interpolated points and their standard
   errors are therefore optimistic; this is why the level and growth centres lean on the segment-level reads
   (§4.2b) rather than on the shortest OLS windows.
4. **The 2026-08-06 row is a scraper artifact and is discarded** (§1.2). If it were instead a real report of
   some sub-national quantity it carries no national cumulative information either way, so the exclusion is
   safe in both directions.
5. **The 07-22 step is an artifact, not incidence.** Three independent lines of evidence (§4.1). If it were
   real transmission, every DRC number here is too low. 17 dump-free days since is mild further support.
6. **Deaths are modelled contemporaneously with cases plus a 20% one-week-lag component** (§4.4). Data-driven
   (lag-0 correlation 0.967; resolved-case CFR 0.698 ≈ M1's 70.8%) but unusual for EVD, whose onset→death
   delay is ~9 days. If detection is less post-mortem-driven than the resolved-case CFR suggests, the death
   path is too *low* at +1/+2 on a declining curve and should be shifted up, not merely widened.
7. **Damping is imposed; the decline is not engineered to a floor.** `r_inf` is centred at −0.022/d
   (×0.857/week), so the path declines gently faster over time but never truncates. There is no licensed BDBV
   vaccine (M7), so no ring-vaccination mechanism to justify a sharp cut-off.
8. **Anchor freshness and revisions.** The DRC anchor is 3 days before `forecast_date` and comes from the
   GitHub mirror (not a scraped fallback), so it is the more reliable of the two paths. INSP does republish
   SitReps (`outdated_INSP_reports.csv`) and this week's sync back-revised the backlog column
   (14,466 → 14,050), but no confirmed case or death value has ever been back-revised, so no anchor correction
   is applied.
9. **National aggregate only.** The DRC file has no geographic breakdown, so a national decline can conceal
   one health zone burning out while another ignites. This limits interval calibration more than the median.
10. **Uganda's upper tail is the thinnest part of this forecast and is now thinner still.** It rests on a
    51-day window of zeros whose last 3 weeks are a **frozen dashboard** (§7.1), so surveillance intensity
    after 2026-07-21 is entirely unobserved. The hazard is not identified from 0 events; the medians (20 / 2)
    are as well supported as any number here, the `hi90` values are soft in both directions. **This is the one
    place where the data were too thin for a genuinely defensible interval**, and the numbers should be read
    as a structured judgement rather than an estimate.
11. **Uganda's feed may simply have ended.** The 42-day clock expired 2026-08-02 and the dashboard has not
    updated since 2026-07-28. After a declaration the reported figures freeze at 20 / 2 by construction, which
    reinforces the median but means the zeros carry no information about true risk. Modelled as the 0.75
    per-window visibility factor — a judgement, not an estimate.
12. **Suspected/probable cases and deaths are excluded throughout.** The DRC `suspected` columns behave as
    point-in-time daily counts rather than cumulatives, and `national_cumulative_suspected_deaths` has been
    missing since 2026-07-11. They are used only as inflow/capacity indicators, never added to the basis.
13. **Calibration beyond +2 is not claimed to be good.** M5 found real-time EVD forecasts well calibrated only
    one or two weeks ahead. The +3/+4 bands are widened accordingly (90% width on cumulative cases:
    470 → 748 → 1,065 → 1,444) but should be read as indicative rather than validated.

---

## 9. Self-check

Run by `scripts/numbers_forecast_selfcheck_2026-08-11.py`, which reads **only** the emitted CSV and
`data/processed/` — it does not import the generator, and it re-derives both anchors from the raw files
(rejecting the 2026-08-06 row by the independent rule "confirmed deaths ≤ confirmed cases"). **All checks
pass:**

* header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90`
* **32 rows total, 16 per country**; `metric` ∈ {cases, deaths}; `type` ∈ {new, cumulative}; `horizon` ∈ {+1..+4}; one row per combination
* all four `horizon_date`s are **Sundays** on/after `forecast_date`, and are the next four such Sundays
* `anchor_date` per country matches the newest in-repo record; `days_from_anchor = horizon_date − anchor_date` on every row
* `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` at every row; all values non-negative integers
* 50% and 90% interval widths **non-decreasing with horizon** for every country × metric × type
* `cumulative(+k) median = anchor + Σ new(+1..+k) medians` exactly for all four series; every cumulative bound ≥ anchor
* implied DRC cumulative CFR in [0.44, 0.52] (0.4616 → 0.4711) and incremental CFR in [0.42, 0.60] (0.514–0.518) at every horizon
* every `new` row has `hi90 ≥ 1`, so no zero median collapses the upside
* every outbreak figure traces to `data/processed/`; every imported parameter carries a citation in §1.3

Post-processing applied, visible in the generator:

* **Cumulative medians are forced onto the running sum of the weekly-new medians**, as the schema requires,
  and the other four quantiles are shifted by the same offset. The raw unconstrained Monte-Carlo cumulative
  medians are 4,684 / 5,081 / 5,446 / **5,773** (cases) and 2,162 / 2,370 / 2,562 / **2,736** (deaths), i.e.
  the forced values sit **0.0% / −0.35% / −0.84% / −1.28%** (cases) and 0.0% / −0.55% / −1.21% / −1.86%
  (deaths) below them. The gap is structural, not noise: with a 12% weekly dump probability,
  P(at least one dump in four weeks) = 1 − 0.88⁴ = **0.40**, so the median of the four-week *sum* exceeds the
  sum of the four weekly *medians*. Readers wanting the unconstrained cumulative predictive should add
  ~1–2% at +3/+4.
* Upper bounds are raised where integer discreteness would otherwise let an interval width shrink with
  horizon (this binds on DRC `new` rows at +2, where the 7-day window is shorter than the 8-day +1 window).
* `hi90` on any `new` row is floored at 1, and Uganda's cumulative `hi90` at anchor + 1, so a zero median
  cannot collapse the upside. This binds only on Uganda and only in the conservative direction. To be precise
  about which Uganda upper bounds are model output and which are post-processing: `new` cases `hi90` = 2 is a
  **genuine q95 at +1** (P(≥2) = 0.051) and is carried to +2…+4 by the width-monotonicity rule (raw q95 = 1
  there); `new` deaths `hi90` = 1 is the anti-collapse **floor** (raw q95 = 0 throughout); cumulative deaths
  `hi90` = 3 is a genuine q95 at +2…+4 (P(≥3) = 0.063/0.080/0.096) and the anchor+1 floor at +1
  (P(≥3) = 0.043).
