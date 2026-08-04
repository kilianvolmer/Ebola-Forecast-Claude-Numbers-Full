# Four-week-ahead count forecast — 2026 Bundibugyo EVD outbreak (DRC + Uganda)

**forecast_date:** 2026-08-04 (Tuesday)
**Output CSV:** `forecasts/numbers/2026-08-04_full.csv` — 32 rows = 2 countries × 2 metrics × 2 types × 4 horizons
**Scripts:**
- `scripts/numbers_forecast_diagnostics_2026-08-04.py` — de-spiking, growth, GGM, CFR/lag, dispersion, leading indicators, and the back-test of the 2026-07-28 forecast
- `scripts/numbers_forecast_2026-08-04.py` — the 200,000-draw Monte-Carlo forecast, CSV emission and self-checks (seed 20260804)

**Target.** *Reported* **confirmed** cumulative cases and deaths, and the weekly increments, as they will
stand in the national reporting feeds at each horizon date. This is a forecast of **reported counts only**.
It is not a forecast of curve-shape change (`forecasts/turning_points/`), of cross-border spillover
(`forecasts/spread/`), or of true burden net of under-ascertainment (`forecasts/underreporting/`).

**Prior.** `reasoning/2026-07-28_numbers-forecast-full.md` + `forecasts/numbers/2026-07-28_full.csv` were read
as a prior and back-tested (§2). Its structure (damped growth + Monte-Carlo ensemble, lag-0 deaths, Jeffreys
importation hazard for Uganda) is retained; its **central growth level is materially revised downward** and
several of its stated assumptions are now falsified or superseded. Nothing was copied.

---

## 1. Sources

### 1.1 Outbreak figures — repository only

| Item | File | Provenance |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation, 2026-05-14 → **2026-08-02** (73 report days) | `data/processed/DRC_numerical_data_daily.csv` | INSP RDC daily SitReps, mirrored via `INRB-UMIE/BDBV2026-Data`. `DRC_numerical_data_daily_metadata.json` gives raw base `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`, GitHub series through **2026-08-01** (3748 / 1657), plus an `insp_fallback` for **2026-08-02** scraped from SitRep **n°80** (`https://insp.cd/sitrep-n080-mve-b_02-08-2026/`, PDF `SitRep_MVE_RDC_N_080_02-08-2026.pdf`) giving **3802 / 1707** — matching the CSV's last row exactly. |
| Uganda daily new/cumulative confirmed cases, 2026-05-15 → **2026-07-28** (66 rows) | `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda MoH dashboard |
| Uganda snapshot (deaths, recoveries, admissions, contacts, imported/local split, testing, screening) at **2026-07-21 and 2026-07-28** | `data/processed/uganda/numerical_data_uganda_numerical_values.csv`, `numerical_data_uganda_metadata.json` (`dashboard_as_of_date` 2026-07-28, `dashboard_updated_relative` "Updated 7 days ago") | Uganda MoH dashboard |
| Evidence that INSP SitReps get revised/superseded | `data/processed/outdated_INSP_reports.csv` (3 supersessions, latest logged 2026-07-28) | — |

Both feeds are **national-authority** sources (INSP RDC; Uganda MoH), so no WHO-vs-aggregator reconciliation
was required and none was performed. Anchors are kept **per country** and never mixed.
**No current-outbreak figure in this document or in the CSV comes from the web.**

*Revision check.* `git diff` of the two data syncs (`741dd33` → `a576469`) shows the DRC file gained
**six pure appended rows** (2026-07-26, -27, -30, -31, 08-01, 08-02) with **no back-revision of any earlier
value** — including the 2026-07-22 step, which stands unchanged. This **falsifies the prior's assumption 5**
("revisions have historically been upward … the anchor may already be low"); no upward anchor correction is
applied this week.

### 1.2 Method / parameter sources — web, cited, no outbreak counts taken

| # | Source (accessed 2026-08-04) | What is used |
|---|---|---|
| M1 | WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months of the Epidemic and Forward Projections*, **NEJM 2014;371:1481–95**. <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> · <https://pubmed.ncbi.nlm.nih.gov/25244186/> | Serial interval **15.3 d** (sd 9.3), incubation 11.4 d, used as the generation interval; country R₀ 1.71 / 1.83 / 2.02 as a scale check; CFR **70.8%** among cases with known outcome — the benchmark for the *resolved-case* CFR read in §4.2 |
| M2 | Wallinga J. & Lipsitch M., *How generation intervals shape the relationship between growth rates and reproductive numbers*, **Proc R Soc B 2007;274:599–604**. <https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754> | R from growth rate r with a gamma generation interval: **R = (1 + r/b)^a**, a = (μ/σ)² = 2.707, b = μ/σ² = 0.1769 d⁻¹ |
| M3 | Viboud C., Simonsen L., Chowell G., *A generalized-growth model to characterize the early ascending phase of infectious disease outbreaks*, **Epidemics 2016**. <https://www.sciencedirect.com/science/article/pii/S1755436516000037> · <https://pubmed.ncbi.nlm.nih.gov/27266847/> | GGM **C′(t) = r·C(t)^p**; West-African EVD districts gave **mean p = 0.59 (range 0.14–0.97)**, i.e. EVD growth is typically **sub-exponential**. Justifies damping the projected growth rate instead of extrapolating constant r. |
| M4 | Viboud C. *et al.*, *The RAPIDD Ebola forecasting challenge: synthesis and lessons learnt*, **Epidemics 2018**. <https://www.sciencedirect.com/science/article/pii/S1755436517301275> · <https://pubmed.ncbi.nlm.nih.gov/28958414/> | "For short-term 1–4 week ahead incidence, prediction performance did not scale with model complexity"; **top short-term models were reactive models with few parameters fitted to a short, recent part of the outbreak**; ensembles beat any individual model. Directly justifies (a) the simple damped-growth + MC-ensemble design and (b) re-fitting on the *recent* window rather than the whole curve. |
| M5 | Funk S. *et al.*, *Assessing the performance of real-time epidemic forecasts: Ebola in Western Area, Sierra Leone, 2014-15*, **PLOS Comput Biol 2019**. <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006785> · <https://pubmed.ncbi.nlm.nih.gov/30742608/> | Good probabilistic calibration achievable only 1–2 (best case 2–3) weeks ahead; the authors **only published forecasts up to 3 weeks ahead**. Supports the strong widening imposed on +3/+4. |
| M6 | **CDC, *History of Ebola Outbreaks*.** <https://www.cdc.gov/ebola/outbreaks/index.html> | The only two prior Bundibugyo-virus outbreaks: **Uganda 2007 — 131 cases / 42 deaths (32%)**; **DRC 2012 — 62 cases / 34 deaths (55%)**. Pooled **76/193 = 39.4%**. Outer CFR sanity band only. |
| M7 | CEPI, *Bundibugyo virus — what it is and what it is not*. <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | "Previous Bundibugyo outbreaks have had case fatality rates of between **30 percent and 50 percent**"; "**There are no licensed vaccines for Bundibugyo virus**" (Ervebo is Zaire-specific) — no ring-vaccination brake, so damping is imposed gently and no sharp truncation is assumed. |
| M8 | Lau M.S.Y. *et al.*, *Spatial and temporal dynamics of superspreading events in the 2014–2015 West Africa Ebola epidemic*, **PNAS 2017**. <https://www.pnas.org/doi/10.1073/pnas.1614595114> | Offspring distribution NB with variance μ(1+μ/k); EVD **k ≈ 0.37** (observational estimate 0.16), k<1 ⇒ substantial superspreading. Used for the Uganda importation-cluster size distribution. |
| M9 | Hanley J.A. & Lippman-Hand A., *If nothing goes wrong, is everything all right?*, **JAMA 1983;249:1743–5**. <https://jhanley.biostat.mcgill.ca/c607/ch08/zero_numerator.pdf> | Rule of three: with 0 events in n, the 95% upper bound is **3/n**. Cross-checks the Jeffreys posterior for Uganda's zero-importation window: 3/2754 = **1.09e-3**, vs the Jeffreys 95th of 6.97e-4 — i.e. the Jeffreys tail is the tighter of the two, so it is not an artificially fat tail. |
| M10 | WHO recommended criteria for declaring the end of an EVD outbreak. <https://www.who.int/docs/default-source/inaugural-who-partners-forum/who-recommended-criteria-for-declaring-the-end-of-the-ebola-virus-disease-outbreak.pdf> | **42 days = 2× the 21-day maximum incubation period** after the last case's second negative test/discharge. Used to date Uganda's earliest end-of-outbreak declaration. |

---

## 2. Back-test of the 2026-07-28 forecast (why the DRC path is revised down)

The prior anchored on 2026-07-25 (3,200 / 1,405) and its horizon **+1 was 2026-08-02** — now observed.

| DRC, cumulative @ 2026-08-02 | forecast median | 50% | 90% | **actual** | error | inside? |
|---|---|---|---|---|---|---|
| confirmed cases | 4,009 | 3,899–4,134 | 3,739–4,374 | **3,802** | **−207 (−5.2%)** | 50% ✗, 90% ✓ |
| confirmed deaths | 1,812 | 1,747–1,889 | 1,664–2,042 | **1,707** | **−105 (−5.8%)** | 50% ✗, 90% ✓ |

On the **increment**, which is what the model actually forecast, the miss is much larger:
realised 8-day increment **602 cases / 302 deaths** against medians of 809 / 407 →
**realised/forecast = 0.744 / 0.742**. Both landed just below the 25th percentile.

Diagnosis: the prior read growth off the 21-/28-day de-spiked windows (r₀ = +0.0257/d) and additionally
inflated the anchor level from a trailing-7 of 81.1/day to I₀ = 93/day with a growth-centring correction.
Both moves are now seen to have been wrong-signed: growth had already stopped, so the centring correction
added ~15% error on top of an over-estimated r₀. **This week the trailing-7 level is used with no upward
centring correction, and r₀ is read off the recent (7–14-day) window, per M4.**

---

## 3. Framing

**Affected countries (both included): DRC and Uganda.**

* **DRC** — active transmission, now at a plateau rather than accelerating. Included.
* **Uganda** — included as a **contained-but-not-closed** chain, not an excluded medevac/imported-only
  record: the MoH snapshot shows **15 imported and 5 locally acquired** among 20 confirmed, i.e. genuine
  autochthonous transmission occurred, with 2 deaths. Transmission is interrupted (last new confirmed case
  **2026-06-21**; 0 current admissions; 0 active contacts; 821/831 contacts completed 21-day follow-up).
  The 42-day clock (M10) expired on **2026-06-21 + 42 d = 2026-08-02** — two days *before* `forecast_date`.
  The repository contains no end-of-outbreak field, so the chain is treated as open but forecast at its
  frozen level; at +4 it will be **70 days** since the last case.
* **Excluded:** none. `data/processed/` contains no other country.

**Anchors** (latest reliable cumulative confirmed figures per country)

| Country | anchor_date | cumulative confirmed cases | cumulative confirmed deaths |
|---|---|---|---|
| DRC | **2026-08-02** (Sunday) | **3,802** | **1,707** |
| Uganda | **2026-07-28** (Tuesday) | **20** | **2** |

**Horizons.** Week-ending day verified as **Sunday** in the script: 2026-07-26 and 2026-08-02 are Sundays and
2026-08-09/16/23/30 are all Sundays; `forecast_date` 2026-08-04 is a Tuesday. Both feeds are daily
snapshots, so the Sunday week-ending is a reporting convention imposed for the forecast.

| horizon | horizon_date | days_from_anchor (DRC) | days_from_anchor (Uganda) |
|---|---|---|---|
| +1 | 2026-08-09 | **7** | **12** |
| +2 | 2026-08-16 | 14 | 19 |
| +3 | 2026-08-23 | 21 | 26 |
| +4 | 2026-08-30 | 28 | 33 |

`+0` = anchor_date, so `cumulative(+k) = anchor + Σ new(+1..+k)`. **Unlike last week, the DRC anchor falls
exactly on a Sunday**, so all four DRC windows are clean 7-day weeks — the 8-day-first-window distortion in
the 2026-07-28 file is gone. Uganda's anchor is 5 days older than DRC's, so its +1 window is 12 days and
already contains **442 DRC confirmed cases reported 2026-07-28 → 08-02** as fixed, known importation exposure.

---

## 4. DRC — evidence and arithmetic

### 4.1 The 2026-07-22 bulk reclassification (unchanged, still de-spiked)

The outlier detector (>3× the ±4-day local median and >100 excess) flags exactly one day in the whole series:

```
2026-07-21  + 63 cases  + 34 deaths
2026-07-22  +369        +236     <-- anomaly, local median 77
2026-07-23  + 68        + 40
```
* Local ±4-day mean 78.2 cases / 38.5 deaths ⇒ excess **+291 cases, +198 deaths** in one day.
* CFR *within* the step = 236/369 = **0.640**, far above the naive cumulative CFR 1707/3802 = 0.449.
* On 07-22 new confirmations (369) exceeded same-day suspected cases (318) — impossible without
  retrospective confirmation of previously banked suspects and community deaths.

**Verdict unchanged: reporting artifact, not incidence.** All growth estimation below uses the de-spiked
series; the 291/198 stay inside the 3,802/1,707 anchor because the anchor is the *reported* figure. No
second dump has appeared in the 11 days since.

### 4.2 The curve has flattened — three independent readings

**(a) Weekly de-spiked totals (week-ending Sunday, 7-day-equivalent) and week-over-week ratios**

```
wk end 06-21   240   x0.93     wk end 07-19   460   x1.357
wk end 06-28   256   x1.07     wk end 07-26   548   x1.192
wk end 07-05   320   x1.254    wk end 08-02   540   x0.985   <-- first non-growing week since June
wk end 07-12   339   x1.058
```
The last three ratios are **monotone decreasing: 1.357 → 1.192 → 0.985**. Deaths do the same:
248 → 272.5 → **270.0** (×1.253 → ×1.099 → **×0.991**). Geometric mean of the last four case ratios
**×1.168/week**; of the last four death ratios ×1.109/week.

**(b) Log-linear growth reads** (de-spiked). Two estimators are shown because they disagree, and the
disagreement is the whole story:

| window | r on *daily* incidence | ×/week | r on *trailing-7* totals | ×/week | R_WL (M1/M2) from the daily read |
|---|---|---|---|---|---|
| last 10 d | **−0.0570** (se 0.0206) | ×0.671 | — | — | 0.35 |
| last 14 d | **+0.0022** (se 0.0172) | ×1.016 | +0.0192 (se 0.0050) | ×1.144 | **1.03** |
| last 21 d | +0.0134 (se 0.0083) | ×1.098 | +0.0337 (se 0.0034) | ×1.266 | 1.22 |
| last 28 d | +0.0221 (se 0.0063) | ×1.167 | +0.0269 (se 0.0024) | ×1.207 | 1.38 |
| last 42 d | +0.0230 (se 0.0036) | ×1.175 | — | — | 1.39 |

The trailing-7 estimator reaches ~7 days further back than its label and its overlapping windows inflate
precision, so **the daily estimator is preferred** (M4: fit a short, recent window). Read on daily
incidence, growth over the last two weeks is **indistinguishable from zero** (+0.0022 ± 0.0172), and the
nested trailing means fall monotonically as the window shortens — trailing-3 **65.7**/day, trailing-5 72.1,
trailing-7 **77.14**, trailing-10 82.9, trailing-14 77.7 — the signature of a curve that has just levelled
off. R_WL at r = +0.0022 is **1.03**.

**(c) Generalized-growth model (M3)** fitted to de-spiked daily incidence — p̂ has collapsed since last week:

| window | p̂ | r̂ | last week's read |
|---|---|---|---|
| 21 d | 0.425 | 2.482 | — |
| 28 d | 0.676 | 0.326 | p̂ = 1.000 |
| 42 d | 0.726 | 0.219 | p̂ = 0.887 |
| 56 d | 0.576 | 0.698 | — |

All four are now firmly sub-exponential and straddle the West-African district mean p = 0.59 (M3).

**Independent inflow / capacity indicators** (all corroborating, none pointing to acceleration):

| indicator | last-14-day reading | direction |
|---|---|---|
| suspected cases **in isolation** (occupancy) | r = −0.0028/d, **×0.980/wk**; 773 (07-25) → **707** (08-02) | falling |
| daily **suspected-case inflow** | mean **310/day**, r = −0.0087/d, **×0.941/wk** | flat/falling |
| suspected cases **under investigation** (backlog) | r = +0.0275/d, **×1.213/wk**; 12,010 (07-25) → **14,466** (08-02) | rising fast |
| recoveries | **+18.4/day** over the last 14 d (cum 727) | — |

**The backlog is the one indicator pointing up, and it is the key to the interval shape.** Between 07-24 and
08-02 the backlog grew **+3,366 over 9 days = +374/day**, while mean reported suspected inflow was only
**294/day** — the pool is absorbing *more* per day than the reported new-suspect stream, i.e. net clearance
is about **−80/day**. Combined with flat isolation occupancy, this says reported confirmations are
**throughput-limited**, not incidence-limited. Two consequences, both priced in:

1. A throughput-limited reported series tends to *stay* near its ceiling ⇒ supports a flat median.
2. A 14,466-case backlog is a large reservoir for another 07-22-style dump ⇒ supports a fat right tail
   (batch term, §4.4). It also means the reported plateau **cannot be read as proof of a true plateau** —
   that question belongs to `forecasts/underreporting/` and `forecasts/turning_points/`, not here.

**Anchor incidence level.** De-spiked trailing-7 at the anchor = **540 cases** = **77.14/day**
(deaths 270 = 38.57/day). Because the daily growth read is ~0 and the shorter trailing means are *lower*,
**no upward centring correction is applied** (this is the specific correction that broke last week's
forecast): **I₀ = 77.14/day**, lognormal with σ_log = 0.10.

### 4.3 Deaths and CFR

De-spiked weekly deaths (7-day-equivalent) and same-week incremental CFR:

```
wk end 06-28  112.5   CFR 0.440
wk end 07-05  141.5   CFR 0.441
wk end 07-12  198.0   CFR 0.584
wk end 07-19  248.0   CFR 0.539
wk end 07-26  272.5   CFR 0.497
wk end 08-02  270.0   CFR 0.500
```

* Mean of the last six weekly incremental CFRs **0.5003** (range 0.440–0.584); the last three are
  0.497 / 0.500 with trailing-7 = **0.500** and trailing-14 = 0.499. Remarkably stable.
* **Lag structure re-estimated on 11 complete weeks:** correlation of log weekly deaths against log weekly
  cases is highest at **lag 0** (0.967, vs 0.898 at 1 week, 0.865 at 2 weeks). Pooled incremental CFR
  0.430 at lag 0, 0.507 at lag 1, 0.606 at lag 2 (the lag-0 pooled value is dragged down by the near-zero
  CFRs of the first two weeks). The textbook onset→death delay is ~9 days (M1), so a lag-0 fit is only
  possible if a large share of confirmations arrive at or after death (post-mortem swabbing of community
  deaths). Corroboration: CFR among **resolved** cases = 1707/(1707+727) = **0.701**, essentially the
  WHO West-Africa known-outcome CFR of 70.8% (M1), while recoveries accrue at only 18.4/day against
  deaths at 38.6/day. **Deaths are therefore modelled contemporaneously with reported cases.**
* **CFR adopted for transmission-derived confirmations:** level ~ N(**0.497**, 0.042) per draw, weekly drift
  ~ N(−0.002, 0.010), clipped to [0.25, 0.75]. Batch cases convert at CFR ~ N(**0.66**, 0.08) (observed
  198/291 = 0.680 within the 07-22 step).
* **Sanity band.** Historical BDBV CFR 30–55% (M6/M7, pooled 39.4%). A *confirmed-only* ledger in which
  deaths are ascertained faster than recoveries must sit **above** the true CFR, so an incremental reported
  CFR near 0.50 with a naive cumulative CFR of 0.449 is exactly what is expected.

### 4.4 Model specification (DRC)

Damped-growth daily de-spiked incidence (M3-motivated), ensemble over scenarios (M4), 200,000 draws:

```
r(t) = r_inf + (r0 - r_inf) · exp(-t / tau)
I(t) = I0 · exp( ∫_0^t r(s) ds ),      weekly mean via Simpson's rule over each window
```

| parameter | draw | rationale |
|---|---|---|
| `I0` | lognormal(log 77.14, 0.10) | de-spiked trailing-7 at the anchor, **no growth-centring correction** (§4.2) |
| `r0` | N(**+0.004**, 0.016) /d | recent-window read: 14-d daily OLS +0.0022, last weekly ratio −0.0021, 21-d daily OLS +0.0134. 90% span [−0.022, +0.030]/d = **×0.86–×1.24/wk**. Deliberately nudged slightly *above* the point estimate so the 21-d (+0.0134), 14-d trailing-7 (+0.0192) and 28-d (+0.0221) reads keep **28% / 17% / 13%** of the mass — one flat week is weak evidence (§7.1). |
| `r_inf` | N(**−0.011**, 0.022) /d | asymptotic growth; 90% span [−0.047, +0.025]/d = ×0.72–×1.19/wk. Centre implies a gentle decline, motivated by the monotone 3-week deceleration, falling isolation occupancy and flat suspect inflow; **31% of draws still have r_inf > 0** (sustained growth). |
| `tau` | lognormal(log 21 d, 0.50) | damping timescale ≈ one generation interval (15.3 d, M1); 90% ≈ 9–48 d |
| reporting-cutoff lag `L` | 0/1/2/3 d w.p. 0.70/0.18/0.08/0.04, persistent | 8 of 81 calendar days are missing from the feed; "cumulative as reported on horizon_date" is whatever the newest SitRep says |
| batch dump | per week: Bernoulli(**0.15**) × lognormal(log 250, 0.60) cases | empirical base rate is 1 detected dump in 11.5 weeks = **0.087/wk**; uplifted ~1.7× because the backlog is 26% larger than at the 07-22 dump and still growing at +374/day. Last week's 0.25 was too high — no dump occurred. |
| count noise | Gamma-Poisson (negative binomial) with the **empirical** daily dispersion, 7 days pooled: k = **9.52** (cases), **17.17** (deaths), from var/mean = **7.85** over the 23 usable consecutive-day increments inside the last 28 days | ⇒ ~13% CV on a weekly total, against a 16.4% sd of the log residual of weekly totals about a 3-week centred trend |
| reporting-regime noise | ×lognormal(0, 0.05) | small residual multiplicative noise |
| CFR | §4.3 | deaths = NB(CFR·transmission + CFR_batch·batch), capped at cases |

### 4.5 Scale check on the central path

28-day increment from the anchor (3,802 / 1,707) under alternative extrapolations, with the probability the
forecast's +4 cumulative-case predictive assigns to reaching that level:

| assumption | cum 2026-08-30 | P(forecast ≥ this) |
|---|---|---|
| hard immediate turn, r = −0.030/d | 5,263 | 0.979 |
| weekly new decaying to ~300 by week 4 | 5,442 | 0.934 |
| last observed weekly ratio 0.985 sustained | 5,898 | 0.661 |
| **flat at 77.14/day** | 5,962 | 0.612 |
| **14-d daily OLS (+0.0022)** | 6,028 | 0.561 |
| **posterior median reported (this forecast)** | **6,023** | 0.50 |
| 21-d daily OLS (+0.0134) | 6,421 | 0.290 |
| 14-d trailing-7 OLS (+0.0192) | 6,662 | 0.177 |
| 28-d daily OLS (+0.0221) | 6,792 | 0.132 |
| geometric-mean weekly ratio ×1.168 | 6,796 | 0.131 |
| GGM p̂ = 0.726 (42-d fit) | 6,826 | 0.122 |
| 28-d trailing-7 OLS (+0.0269) | 7,025 | 0.076 |
| 21-d trailing-7 OLS (+0.0337) | 7,394 | 0.029 |

The median sits on top of the "flat / 14-day-daily-OLS" pair, i.e. **a plateau, marginally lifted by dump
risk**, and roughly halfway between a hard turn and continued ×1.17/week growth. It implies the outbreak
grows **+58% in four weeks** (3,802 → 6,023) — a clear slowdown against the preceding four weeks, which
delivered **+116%** on the de-spiked ledger (1,624 at 07-05 → 3,511 at 08-02) and **+134%** on the raw
reported ledger (1,624 → 3,802). Only the trailing-7 OLS scenarios sit in the far tail, and that is the
estimator that just failed the back-test (§2).

---

## 5. Uganda — evidence and arithmetic

### 5.1 State at anchor (2026-07-28)

* Cumulative confirmed **20**, deaths **2**, recoveries **18**, **current admissions 0**,
  **active contacts under follow-up 0**, 821/831 contacts completed 21-day follow-up.
* Last new confirmed case **2026-06-21** — **37 days** before the anchor, **44 days** before `forecast_date`,
  **70 days** by +4 — **37 consecutive zero-case days** at the anchor (five full reporting weeks).
* 42-day rule (M10): 2026-06-21 + 42 d = **2026-08-02**, already passed. An end-of-outbreak declaration is
  now due at any time and would freeze the ledger at 20 / 2 by construction.
* Realised CFR **2/20 = 0.10**, far below pooled historical BDBV 39.4% (M6) — early detection and care.

**⚠ New and material: the MoH dashboard counters are frozen.** The 2026-07-21 and 2026-07-28 snapshots are
**byte-identical on every field** — cumulative cases 20, deaths 2, recoveries 18, admissions 0, active
contacts 0, alerts 604 (594 verified), persons tested 2,482, travellers screened 5,465 (2,105 in / 1,714 out)
— and `numerical_data_uganda_metadata.json` still reads "Updated 7 days ago" while `dashboard_as_of_date`
rolled from 07-21 to 07-28. **The extra week of zeros is therefore not independent evidence of active
surveillance**; it is a static snapshot rolled forward. This *reverses* the prior's §4.1 argument that "604
alerts, 2,482 tested … so the zeros are informative", and it means the frozen 5,465 travellers-screened
figure cannot be read as ongoing point-of-entry screening. Two effects, pulling opposite ways, both applied:
importation *hazard* is not allowed to fall further on the strength of these zeros, while the probability
that a real event is *visible in this feed* by a horizon date is discounted.

**Median forecast: no change. 0 new cases and 0 new deaths at every horizon; cumulative stays 20 / 2.**
The entire question is the upside.

### 5.2 Importation hazard — the upper tail

Calibrated on the in-repo record with DRC reported confirmed cases as the exposure metric:

| phase | window | DRC new confirmed | Uganda new confirmed | rate per source case |
|---|---|---|---|---|
| 1 — pre-hardening | 2026-05-14 → 06-21 | 1,040 | 20 | **0.01923** |
| 2 — hardened, PoE screening | 2026-06-21 → **08-02** | **2,754** | **0** | Jeffreys Gamma(0.5, 2754): mean **1.816e-4**, median 8.26e-5, 90th 4.91e-4, **95th 6.97e-4** |

Phase-1's rate applied to phase-2 exposure would have predicted **53** importations; **0** occurred. Zero
events over 2,754 source cases: the rule of three (M9) puts the 95% upper bound at 3/2754 = **1.09e-3**, so
the Jeffreys 95th of 6.97e-4 is the *tighter* of the two — the tail is not artificially inflated. Phase 2 has
grown by 602 source cases since last week, which is why the posterior mean fell from 2.32e-4 to 1.82e-4.

Model: `λ` = the Jeffreys phase-2 posterior ("controls hold") with an **absorbing control-erosion** scenario
(`λ` ~ Gamma(2, mean 1.4e-3) ≈ 1/14 of the phase-1 rate) of cumulative probability
**0.025 / 0.050 / 0.080 / 0.110** at +1…+4 — *reduced* from last week's 0.03/0.07/0.11/0.15 because DRC's
caseload now plateaus instead of doubling and because another 602 source cases produced no event; kept
non-zero and rising because vigilance typically relaxes after an end-of-outbreak declaration and because the
frozen screening counters are consistent with a wind-down. Exposure is the **simulated DRC reported new
cases**, correlated draw-by-draw with the DRC forecast; the +1 window additionally contains the **442** DRC
cases already reported 07-28 → 08-02. Cluster size per event = index + NegBin secondaries, mean **0.35**
(Uganda's own 15 imported → 5 local = 0.333) with dispersion **k = 0.40** (M8, EVD k ≈ 0.37). Each occurring
case becomes visible in the reported feed within its window with probability **0.85** (frozen/7-day-stale
dashboard), carrying over otherwise. New-case CFR ~ Beta(2, 6) (mean 0.25, 90% ≈ 0.06–0.52), straddling
Uganda's realised 0.10 and pooled historical BDBV 0.394.

Resulting posterior probabilities of **any** new *reported* Uganda confirmed case by horizon:
**0.145 / 0.221 / 0.285 / 0.341**; of any new death: **0.050 / 0.083 / 0.115 / 0.147**.
P(cumulative ≥ 25 cases) = 0.006 / 0.018 / 0.034 / 0.055 at +1…+4 — which is what sets `hi90` = 22/23/24/25.

*Revision from last week, stated plainly.* These are substantially **lower** than the 2026-07-28 run's
0.25/0.35/0.46/0.56. Three reasons, in order of size: (i) DRC exposure over the four windows is now ~2,200
simulated cases instead of ~3,500; (ii) the Jeffreys posterior tightened on 602 more zero-event source
cases; (iii) the visibility discount and the lower erosion ladder. The prior's own §4.2 flagged its Uganda
`hi90` as "soft" and noted the countervailing argument that DRC's confirmed-case surge was partly
ascertainment — that argument has since been vindicated by the plateau, so acting on it is consistent.

---

## 6. Results

`forecasts/numbers/2026-08-04_full.csv`

### DRC (anchor 2026-08-02: 3,802 cases / 1,707 deaths)

| metric | type | +1 (08-09) | +2 (08-16) | +3 (08-23) | +4 (08-30) |
|---|---|---|---|---|---|
| cases | new | **560** [490–650] (407–898) | **563** [479–673] (381–927) | **556** [451–694] (335–983) | **542** [414–712] (282–1054) |
| cases | cumulative | **4,362** [4292–4452] (4209–4700) | **4,925** [4786–5100] (4622–5451) | **5,481** [5257–5751] (4989–6233) | **6,023** [5694–6412] (5308–7102) |
| deaths | new | **278** [234–335] (184–502) | **278** [228–345] (173–514) | **273** [215–353] (153–535) | **265** [197–361] (128–566) |
| deaths | cumulative | **1,985** [1941–2042] (1891–2209) | **2,263** [2178–2373] (2081–2607) | **2,536** [2402–2699] (2249–3005) | **2,801** [2612–3029] (2396–3440) |

*(brackets = 50% interval, parentheses = 90% interval)*

Implied **cumulative** CFR on the median path: 0.455 → 0.459 → 0.463 → **0.465**
(per-draw 90% interval at +4: **0.435–0.508**; at +1: 0.442–0.476). Implied **incremental** CFR on the
median path: 0.496 → 0.494 → 0.491 → 0.489 (per-draw 90% at +4: 0.369–0.639). Both sit inside the
data-supported band: the observed de-spiked weekly incremental CFR was 0.440–0.584 over the last six weeks,
and the naive cumulative CFR is 0.449 at the anchor.

The **rate** at which the cumulative CFR rises is also consistent, and worth checking because it looks like a
slowdown. Observed weekly change in the naive cumulative CFR: +0.046 (07-12), +0.033 (07-19), +0.041 (07-26,
dump-inflated), **+0.008** (08-02). The forecast median path adds only ~+0.006/week. That is arithmetic, not
a new assumption: the weekly change equals `(new_deaths − CFR_cum · new_cases)/N_cum`, so it is driven by the
*gap* between the incremental and cumulative CFR. In mid-July that gap was 0.539 − 0.366 = **0.173** and
produced +0.033/week; at the anchor it is 0.49 − 0.449 = **0.04** and produces
(278 − 0.449×560)/4362 = **+0.006**/week. The cumulative CFR is simply converging on the incremental one.

### Uganda (anchor 2026-07-28: 20 cases / 2 deaths)

| metric | type | +1 (08-09) | +2 (08-16) | +3 (08-23) | +4 (08-30) |
|---|---|---|---|---|---|
| cases | new | **0** [0–0] (0–2) | **0** [0–0] (0–2) | **0** [0–0] (0–2) | **0** [0–0] (0–2) |
| cases | cumulative | **20** [20–20] (20–22) | **20** [20–20] (20–23) | **20** [20–21] (20–24) | **20** [20–21] (20–25) |
| deaths | new | **0** [0–0] (0–1) | **0** [0–0] (0–1) | **0** [0–0] (0–1) | **0** [0–0] (0–1) |
| deaths | cumulative | **2** [2–2] (2–3) | **2** [2–2] (2–3) | **2** [2–2] (2–3) | **2** [2–2] (2–3) |

The deaths `hi90` of 3 is a genuine quantile, not a floor: P(cumulative deaths ≥ 3) rises 0.050 → 0.147
across the horizons while P(≥ 4) only reaches 0.048 at +4, so the 95th percentile is exactly 3 throughout.

### Material revisions vs 2026-07-28, at the two overlapping dates

| date | metric | 2026-07-28 forecast | this forecast | change |
|---|---|---|---|---|
| 2026-08-16 | DRC cum cases | 4,849 (+2) | **4,925** (+2) | +1.6% |
| 2026-08-23 | DRC cum cases | 6,683 (+4) | **5,481** (+3) | **−18.0%** |
| 2026-08-23 | DRC cum deaths | 3,108 (+4) | **2,536** (+3) | **−18.4%** |
| 2026-08-23 | Uganda P(any new case) | 0.56 | **0.285** | halved |

+2 barely moves because the prior's level error and this week's slower growth roughly cancel over one week;
by 2026-08-23 the growth-rate revision (×1.20/wk → ×1.00/wk) compounds into an 18% cut. The 90% bands
overlap at that date (prior 5,703–8,020; now 4,989–6,233), so this is a shift in the central path, not a
contradiction of the prior's uncertainty.

---

## 7. Key assumptions, and where the data are thin

1. **One flat week is weak evidence — the median deliberately does not chase it.** The sd of the log residual
   of weekly de-spiked totals about a 3-week centred trend is 0.164, so a *ratio* of two consecutive weeks
   carries ~0.23 in log: the observed 0.985 is only ~0.75 sd from a true ×1.17/week. That is why `r0` is
   centred at +0.004/d rather than at the point estimate of ~0.000, and why 27% of the posterior still runs
   at the 21-day rate or faster. It is also why the June precedent matters: weeks ending 06-07…06-28 were a
   genuine four-week plateau (×1.037/week) that then **reaccelerated** to ×1.36/week by mid-July. A repeat
   lives in the upper tail, not the median.
2. **Reported confirmations are throughput-limited, and that is treated as part of the target.** The backlog
   grew +374/day against 294/day of reported suspect inflow, with flat isolation occupancy. Because the
   target is *reported* confirmed counts, the 14,466-case backlog is modelled as an upside (batch term), not
   netted out. A reader wanting true incidence must combine this with `forecasts/underreporting/`. The flip
   side is the largest structural risk here: **if throughput expands materially (labs, teams, beds), reported
   counts could jump well above this median without any change in true incidence.**
3. **The 07-22 step is an artifact, not incidence.** Three independent lines of evidence (§4.1). If it were
   real transmission, every DRC number here is too low. No second dump has occurred in 11 days, which is
   mild further support.
4. **Deaths modelled contemporaneously with cases (lag 0).** Data-driven (§4.3: lag-0 correlation 0.967;
   resolved-case CFR 0.701 ≈ WHO's 70.8%, M1) but unusual for EVD, whose onset→death delay is ~9 days. If
   detection is less post-mortem-driven than the resolved-case CFR suggests, the death path is too high at
   +1/+2 and should be shifted, not merely widened.
5. **Damping is imposed; a turning point is not.** `r_inf` is centred at −0.011/d (≈ ×0.93/week), so the
   central path drifts gently down without turning over inside the window, and the weekly-new median
   (560 → 542) stays within 4% of the observed 540 all the way to +4. A true peak-and-decline lives in the
   lower tail (P(cum ≤ 5,442 at 08-30) = 0.066). There is no licensed BDBV vaccine (M7), so no
   ring-vaccination mechanism to engineer a sharp truncation.
6. **Anchor freshness and revisions.** The DRC anchor is 2 days before `forecast_date` and comes from a
   scraped SitRep n°80 fallback rather than the GitHub series (which ends 08-01). INSP does republish
   SitReps (`outdated_INSP_reports.csv`), but this week's sync back-revised nothing, so — unlike last week —
   **no upward anchor correction is applied**.
7. **National aggregate only.** The DRC file has no geographic breakdown, so a national plateau can conceal
   one health zone peaking while another ignites. This limits interval calibration more than the median.
8. **Uganda's upper tail remains the thinnest part of this forecast** and is now *thinner*: it rests on a
   42-day window of zeros whose last 7 days are a **frozen dashboard snapshot** (§5.1), so surveillance
   intensity after 2026-07-21 is unobserved. The hazard is not identified from 0 events; the medians (20 / 2)
   are as well supported as any number here, the `hi90` values are soft in both directions.
9. **Uganda's feed may simply stop.** The 42-day clock expired 2026-08-02; after a declaration the reported
   figures would freeze at 20 / 2 by construction, which reinforces the median but means the zeros carry no
   information about true risk. This is modelled as the 0.85 per-window visibility factor, which is a
   judgement, not an estimate.
10. **Suspected/probable cases and deaths are excluded throughout.** The DRC `suspected` columns behave as
    point-in-time daily counts rather than cumulatives (they decrease on many consecutive pairs), and
    `national_cumulative_suspected_deaths` has been missing since 2026-07-11 (per the metadata). They are
    used only as inflow indicators, never added to the forecast basis.
11. **Calibration beyond +2 is not claimed to be good.** M5 found real-time EVD forecasts well calibrated
    only 1–2 (at best 2–3) weeks ahead, and the authors declined to publish beyond 3 weeks. The +3/+4 bands
    here are widened accordingly (90% width on cumulative cases: 491 → 829 → 1,244 → 1,794) but should be
    read as indicative rather than validated.

---

## 8. Self-check (executed by `scripts/numbers_forecast_2026-08-04.py`)

All PASS:

* header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90`
* **32 rows total, 16 per country**; `metric` ∈ {cases, deaths}; `type` ∈ {new, cumulative}; `horizon` ∈ {+1..+4}
* `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` at every row; all values non-negative integers
* 50% and 90% interval widths **non-decreasing with horizon** for every country × metric × type
* `cumulative(+k) median = anchor + Σ new(+1..+k) medians` exactly, for all four series; cumulative medians
  non-decreasing and ≥ anchor; every cumulative bound ≥ anchor
* implied DRC cumulative CFR in [0.40, 0.55] at every horizon (0.455 → 0.465), against an observed de-spiked
  weekly incremental CFR of 0.440–0.584 and a naive cumulative CFR of 0.449 at the anchor
* week-ending day asserted to be Sunday for all four horizon dates; DRC anchor asserted to be 2026-08-02
* every outbreak figure traces to `data/processed/`; every imported parameter carries a citation in §1.2

Post-processing applied, visible in the script:

* **Cumulative medians are forced onto the running sum of the weekly-new medians**, as the schema requires,
  and the other four quantiles are shifted by that same offset. The offset is not negligible and is worth
  naming: the raw Monte-Carlo cumulative medians are 4,362 / 4,950 / 5,537 / **6,107** (cases) and
  1,985 / 2,279 / 2,575 / **2,861** (deaths), i.e. **0.0% / −0.5% / −1.0% / −1.4%** (cases) and
  0.0% / −0.7% / −1.5% / −2.1% (deaths) below the raw values after forcing. The gap is structural, not
  noise: with a 15% weekly dump probability, P(at least one dump in four weeks) = 1 − 0.85⁴ = **0.48**, so
  the median of the four-week *sum* sits above the sum of the four weekly *medians*. The identity is kept
  because the schema demands it; readers who want the unconstrained cumulative predictive should add ~1–2%
  at +3/+4.
* Upper bounds are raised where discreteness would otherwise let an interval width shrink with horizon.
* `hi90` on any `new` row is floored at 1 so a zero median cannot collapse the upside. This binds only on
  Uganda and in the conservative direction; Uganda's `new` cases `hi90` of 2 is at or above the raw q95
  (2 / 1 / 1 / 2) at every horizon.
