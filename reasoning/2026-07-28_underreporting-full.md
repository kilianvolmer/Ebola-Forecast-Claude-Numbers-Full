# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak

**forecast_date:** 2026-07-28
**Output CSV:** `forecasts/underreporting/2026-07-28_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Prior reasoning file:** none — this is the first run (`reasoning/` and `forecasts/` were empty).

This is a **present-state nowcast of the permanent undercount** — cases and deaths that will *never* be
captured by the confirmed-case ledger — keyed to `anchor_date`. It is **not** a late-reporting/backfill
estimate (counts that will arrive later), and **not** a +1..+4-week forecast of counts.

---

## 1. Sources

### In-repository outbreak data (the only source of outbreak figures)

| File | Content used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national daily cumulative **confirmed cases / confirmed deaths / recovered / suspected cases / suspected deaths / suspected in isolation / suspected under investigation**, 2026-05-14 → **2026-07-25** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: INRB-UMIE/BDBV2026-Data mirror of **INSP RDC** daily SitReps (SitRep n°72, 2026-07-25, `https://insp.cd/sitrep-n072-mvb_25-07-2026/`); confirms latest values 3200 / 1405 / 571 / 340 / 773 / 12010 |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda MoH dashboard snapshot as of **2026-07-21** |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new/cumulative confirmed cases, 2026-05-15 → 2026-07-21 |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | Dashboard as-of date 2026-07-21; `latest_cumulative_confirmed_cases = 20`; `latest_total_persons_tested = 2482` |

Both DRC (INSP/MoH SitRep) and Uganda (national MoH dashboard) are national-authority sources, so no
aggregator reconciliation was needed. The two countries' latest reliable dates differ, so **anchors are
per-country** (see §3). No current-outbreak figure in this document comes from the web.

### Method and benchmark sources (web — method/benchmark only, no current-outbreak counts)

| # | Source | What is taken from it |
|---|---|---|
| M1 | Nishiura H. et al. 2009, delay-adjusted CFR — formulation as implemented in the Epiverse-TRACE `cfr` package vignette, <https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html> | u_t = Σ_i Σ_j c_{i−j} f_j / Σ_i c_i ; cCFR = (D_t/C_t)/u_t |
| B1 | WHO Ebola Response Team, *NEJM* 2014;371:1481–95, Table 2 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/> | Delay pmfs: onset→hospitalisation 5.0 ± 4.7 d; **hospitalisation→death 4.2 ± 6.4 d**; **hospitalisation→discharge 11.8 ± 6.1 d**; onset→death 7.5 ± 6.8 d |
| B2 | CEPI, *Bundibugyo Virus — What it is and what it is not*, <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | "Previous Bundibugyo outbreaks have had case fatality rates of **between 30 percent and 50 percent**" |
| B3 | **CDC, *History of Ebola Outbreaks*, <https://www.cdc.gov/ebola/outbreaks/index.html>** — the two prior BDBV outbreaks: **Uganda 2007: 131 cases, 42 deaths (32%)**; **DRC 2012 Orientale: 62 cases, 34 deaths (55%)**. Pooled: (42+34)/(131+62) = **76/193 = 39.4%** | Primary BDBV CFR benchmark — the pooled historical BDBV CFR is what sets p_bench = 0.40 |
| B3b | 2012 Isiro (DRC) BDBV clinical series, Kratz et al., <https://pmc.ncbi.nlm.nih.gov/articles/PMC4479598/>: 36 confirmed / 13 confirmed deaths ≈ 36%; ETC-treated confirmed CFR 50%; **probable (untested, community) case CFR 93.8%** | Direct evidence that community/untested BDBV deaths carry near-100% CFR — they are real deaths, not misclassification |
| B4 | WHO, *Ebola outbreak 2018-2020 North Kivu–Ituri* final tally, <https://www.who.int/emergencies/situations/Ebola-2019-drc-> : 3481 cases (**3323 confirmed, 158 probable**), 2299 deaths, 1162 survivors | Probable (= died, no specimen) share of **known** deaths = 158/2299 = **6.87%** → confirmed-only capture of known deaths = **93.1%** |
| B5 | WHO EVD case definition (via ECDC, <https://www.ecdc.europa.eu/en/topics-z/ebola-disease/surveillance-and-updates/ebola-outbreak-democratic-republic-congo-and-3>) | "Probable case … any **deceased** suspected case where it has not been possible to collect specimens" — so a confirmed-only death ledger structurally excludes unswabbed community deaths |
| B6 | Dalziel B. et al., *PLoS Negl Trop Dis* 2018, "Unreported cases in the 2014-2016 Ebola epidemic", <https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0006161> | District reporting rates mid-epidemic **0.27–0.68** (Bombali 0.27, Bo 0.33, W. Area Rural 0.55, W. Area Urban 0.68), rising to **≥0.83** late; prior literature range 0.33–0.83; CDC point estimate 0.40 |
| B7 | Meltzer M. et al., *MMWR Suppl* 2014;63(3), <https://www.cdc.gov/mmwr/preview/mmwrhtml/su6303a1.htm> | Underreporting **correction factor 2.5** (reporting rate 0.40) for Liberia/Sierra Leone, Aug 2014 |
| B8 | Gignoux E. et al., *Emerg Infect Dis* 2015 (Montserrado capture–recapture), <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/> | 227 reported vs **876 (95% CI 608–1143)** estimated true → reporting rate ≈ **0.26**, factor ≈ 3.9 (worst-case early-epidemic anchor) |
| B9 | *J Infect Dis* 2022 (jiac359), <https://pmc.ncbi.nlm.nih.gov/articles/PMC10319948> | Among 1909 contacts: 107 (6%) had **unrecognised EVD**; "approximately **20% of symptomatic contacts** were identified as having had unrecognised EVD" → ≈0.80 ceiling on case ascertainment even inside a followed contact cohort |
| B10 | **WHO Disease Outbreak News, 16 May 2019 (DRC EVD)**, <https://www.who.int/emergencies/disease-outbreak-news/item/16-may-2019-ebola-drc-en> | "Of the total deaths (1147) currently listed in surveillance systems, approximately **two thirds (68%) occurred outside of ETCs**." Community death = "all EVD (confirmed and probable) cases who died outside of an ETC/TC … at home, as well as those who die within public/private hospitals and other health centres." |
| B11 | Glynn J./Bower H. seroprevalence meta-analysis, <https://pmc.ncbi.nlm.nih.gov/articles/PMC5283061/>; *Lancet Infect Dis* 2019 Guinea study | Seroprevalence in symptom-free contacts **3.3% (95% CI 2.4–4.4)** — asymptomatic infection exists but is excluded from the "true cases" target (see §6) |

---

## 2. Countries included / excluded

* **DRC — INCLUDED.** Active, rapidly growing transmission: confirmed cases rose 2073 → 3200 between
  2026-07-14 and 2026-07-25 (+1127 in 11 days ≈ **102 confirmed cases/day**).
* **Uganda — INCLUDED.** A genuine cross-border outbreak, not a medevac artefact: of 20 confirmed cases,
  **15 imported and 5 locally acquired** (`numerical_data_uganda_numerical_values.csv`), i.e. autochthonous
  transmission occurred. However transmission appears **interrupted at the anchor** — last new confirmed
  case 2026-06-21 (30 days before the anchor), `current_admissions = 0`, `active_contacts_under_follow_up = 0`,
  821/831 contacts (98.8%) completed 21-day follow-up. The estimate therefore applies to the **cumulative
  outbreak totals**, not to ongoing incidence.
* **Excluded:** none. The repository contains no other country's series — in particular no
  single imported / medevac-only case record — so no country had to be dropped on that ground.

---

## 3. Anchor

| Country | anchor_date | Anchor values (reported, confirmed) |
|---|---|---|
| DRC | **2026-07-25** | **3200 confirmed cases, 1405 confirmed deaths** (also 571 recovered; 340 suspected cases; 773 suspected in isolation; 12 010 suspected under investigation) — INSP SitRep n°72 |
| Uganda | **2026-07-21** | **20 confirmed cases, 2 confirmed deaths** (also 18 recoveries; 0 admissions; 2482 persons tested; 604 alerts / 594 verified; 831 contacts listed / 821 completed) — MoH dashboard |

Uganda's dashboard is 4 days older than the DRC SitRep, but with zero new cases in the preceding 30 days
the staleness is immaterial.

---

## 4. DRC

### 4.1 Signal D1 — delay-adjusted CFR vs BDBV benchmark (→ **cases**)

Reported crude CFR at the anchor is **1405/3200 = 0.439**; only **(1405+571)/3200 = 61.8%** of confirmed
cases have a recorded outcome, so 0.439 is biased *down*, while the naive resolved CFR
**1405/1976 = 0.711** is biased *up* (deaths resolve faster than discharges). I deconvolved the repository's
own daily series (linear interpolation across the 8 missing SitRep days, then enforced monotone
cumulative counts) against the B1 delay pmfs, fitted as gammas
(hosp→death k=0.43, θ=9.75; hosp→discharge k=3.74, θ=3.15):

| Estimator | Adjusted CFR among **ascertained** cases |
|---|---|
| Nishiura (M1), deaths-only, B1 central delays (u_T = 0.868) | **0.506** |
| Deaths-only convolution least-squares fit | 0.438 |
| Joint deaths+recoveries convolution fit | 0.556 |
| Joint Poisson MLE with a recovery-reporting-completeness nuisance κ | **0.506** (κ̂ = 0.556) |
| Nishiura with faster confirm→outcome (2.5/4.0 d) | 0.481 |
| Nishiura with slower, onset-basis delays (7.5/6.8 d) | 0.575 |
| Nishiura with DRC-2014 slowest delays (9.0/5.0 d) | 0.622 |
| Post-mortem-confirmation mixture (φ = 0.2–0.5 of confirmations occur at death) | 0.517 – 0.540 |

→ **p_obs (delay-adjusted CFR among ascertained cases) = 0.520, 90% ≈ 0.435–0.605.** The κ̂ = 0.56 is a
useful side-finding: *recoveries* in the DRC ledger are themselves reported at only ~56% completeness, which
is why the joint fit runs high; it does not affect the case/death estimates below.

Benchmark **p_bench** — CFR that would be observed if ascertainment were complete. Applied benchmark:
**pooled historical Bundibugyo-virus CFR = 76/193 = 39.4%** (CDC *History of Ebola Outbreaks*, B3:
Uganda 2007 42/131 = 32%; DRC 2012 34/62 = 55%), corroborated by CEPI's stated BDBV range 30–50% (B2) and
by the Isiro clinical series (B3b). Rounded to **p_bench = 0.400**, with a Beta(mean 0.40, sd 0.065)
uncertainty spanning **90% 0.295–0.509** — i.e. essentially the full CEPI range, which absorbs both the
upward pressure of a conflict-affected setting with partial ETC coverage and the downward pressure of
modern supportive care.

Arithmetic (ρ = reporting rate): p_obs = (ρ_d/ρ_c)·p_true ⇒
**ρ_c = ρ_d · p_bench / p_obs = ρ_d × 0.400/0.520 = 0.769·ρ_d.**
The 32% CFR excess over benchmark is the direct signature of missing *milder* cases, since a missed mild
case removes a survivor from the denominator only.

### 4.2 Signal D2 — community deaths, unsafe burials, confirmed-only ledger (→ **deaths**)

ρ_d is built as (confirmed ÷ known deaths) × (known ÷ true deaths):

* **confirmed/known.** B5: DRC's "probable" class *is* the unswabbed-death class, and the reported column
  here is `national_cumulative_confirmed_deaths` — probable deaths are excluded by construction. B4 gives
  the empirical size of that class in the last big DRC epidemic: 158/2299 = **6.87%** of known deaths were
  never lab-confirmed, i.e. capture = 0.931. The 2026 epidemic is far larger and faster than 2018–20
  (~102 confirmed cases/day here vs ~3481 cases over 22 months there), so swabbing coverage should be
  *worse*: **Beta(mean 0.905, sd 0.035)**.
* **known/true.** B10: 68% of DRC EVD deaths occurred outside an ETC; B3b shows community BDBV deaths
  that escape testing have ~94% CFR, i.e. they are real deaths. Deaths concealed by unsafe/secret burial,
  distrust, or occurring in insecure / M23-controlled zones never generate an alert at all. No direct
  in-repo measurement exists, so a deliberately wide prior: **Beta(mean 0.855, sd 0.075)**.
* Product, plus a logit-scale structural shock (sd 0.10) for model error →
  **ρ_d = 0.782, 50% [0.727, 0.829], 90% [0.635, 0.883].**

### 4.3 Signal D3 — testing / investigation backlog and the harmonisation batch (widens both)

* `national_suspected_cases_under_investigation` grew **8382 (07-13) → 12 010 (07-25)**, i.e. **3.75 pending
  investigations per confirmed case**, alongside 773 suspected cases in isolation and 340 suspected cases at
  the anchor. Most alerts are non-EVD, but a nonzero fraction of this pool will be lost permanently
  (abscondment, death and burial before sampling, loss to follow-up) rather than merely resolved late.
* The **2026-07-21 → 07-22 step** — cases 2536 → 2905 (**+369, +14.5%**) and deaths 1033 → 1269
  (**+236, +22.8%**) in a single day, an implied **batch CFR of 64%** — is a retrospective harmonisation of
  a death-heavy tranche. Most of that is *backfill* (out of scope), but a batch that death-heavy is direct
  evidence that community deaths enter the ledger late or not at all. Used only to **widen** intervals, not
  to shift the medians.

### 4.4 Signal D4 — analogue prior on EVD case reporting rate (→ **cases**)

Independent of the CFR route: B6 district reporting rates 0.27–0.68 mid-epidemic (≥0.83 late); B7 CDC 0.40;
B8 Montserrado capture–recapture 0.26 (early-epidemic worst case); B9 ≤0.80 ceiling even inside a followed
contact cohort. DRC 2026 is adjusted *upward* from the West-Africa mid-epidemic mass because DRC has a
standing EVD surveillance/laboratory architecture producing daily national SitReps and is visibly running a
large alert pipeline (12 010 investigations), but *downward* from the ≥0.83 late-epidemic values because this
epidemic is still accelerating in a conflict-affected zone. → **ρ_c^B ~ Beta(mean 0.580, sd 0.130)**.

### 4.5 Combination (DRC)

400 000 Monte-Carlo draws. ρ_d as in §4.2. For cases, signals D1 and D4 were averaged on the logit scale
with weights 0.60 (D1, the outbreak-specific signal) / 0.40 (D4, the analogue prior), plus an extra
logit-normal structural shock (sd 0.18) for benchmark/delay-pmf/model choice; result clipped to ≤0.97.

| Signal | median | 90% |
|---|---|---|
| D1 CFR-ratio ρ_c | 0.592 | 0.403 – 0.830 |
| D4 analogue ρ_c | 0.584 | 0.359 – 0.788 |
| **Combined ρ_c** | **0.594** | **0.425 – 0.777** |
| **ρ_d** | **0.782** | **0.635 – 0.883** |

The two independent case signals agree closely (0.59 vs 0.58), which is reassuring rather than circular —
D1 is driven by this outbreak's own CFR, D4 by external epidemics.

**Implied corrected totals (context only, not an output):** true cases ≈ **5400** (90% 4120–7530) vs 3200
reported; true deaths ≈ **1800** (90% 1590–2210) vs 1405 reported. Implied *true* crude CFR ≈ **0.338**
(90% 0.246–0.441) against a reported crude 0.439 — and 0.338 × (0.520/0.439) = 0.40 = p_bench, confirming
the estimate is internally coherent.

---

## 5. Uganda

### 5.1 Cases

* **CFR signal, and it points the opposite way.** All 20 confirmed cases have resolved outcomes
  (18 recoveries + 2 deaths), so no delay adjustment is needed: **p_obs = 2/20 = 0.100**
  (Clopper–Pearson 95% CI 0.012–0.317). Against p_bench = 0.40 the ratio p_bench/p_obs = 4.0 — far above 1
  even at the upper CI bound (0.40/0.317 = 1.26). The CFR route therefore provides **no evidence of case
  under-ascertainment** in Uganda; it indicates Uganda captured mild cases and/or treated early. It is
  capped rather than used as a multiplier.
* **Surveillance-performance signals (all in-repo, all strong):** 594/604 alerts verified (**98.3%**);
  821/831 contacts completed 21-day follow-up (**98.8%**); 0 active contacts; 0 current admissions;
  2482 persons tested = **124 tests per confirmed case**; 5465 travellers screened at the border.
* **Residual risk:** an entirely undetected chain would not show up in any of these metrics; B9's
  "~20% of symptomatic contacts unrecognised" applies even to well-followed cohorts; cross-border movement
  (2105 inbound / 1714 outbound travellers) leaves room for unascertained importations that self-resolved.
* → **ρ_c ~ Beta(mean 0.855, sd 0.092)** → **median 0.872, 50% [0.803, 0.925], 90% [0.679, 0.972]**.
  Not set to 1.0: near-perfect metrics constrain but do not prove complete ascertainment.

### 5.2 Deaths

Death ascertainment *among known cases* is complete (all 20 outcomes recorded). Missed deaths can only come
from entirely missed cases, and those are selected towards mild illness — a fatal VHF in a district under
declared-outbreak surveillance is very likely to generate one of the 604 alerts. Modelled explicitly:

```
missed_cases  = 20 × (1/ρ_c − 1)
CFR among missed cases      ~ Beta(mean 0.20, sd 0.08)   # selection: fatal cases get alerted
P(missed case's death still found post-mortem) ~ Beta(mean 0.55, sd 0.15)
missed_deaths = missed_cases × CFR_missed × (1 − P_found)
ρ_d = 2 / (2 + missed_deaths)
```

→ **ρ_d median 0.899, 50% [0.823, 0.948], 90% [0.666, 0.982]**. Median slightly **above** the case rate, but
with a **fatter left tail** — with only 2 reported deaths, a single missed death drops ρ_d to 0.67, which is
exactly what the 90% lower bound encodes.

**Implied corrected totals (context only):** true cases ≈ 23 (90% 21–29) vs 20 reported; true deaths ≈ 2
(90% 2–3) vs 2 reported.

---

## 6. Why cases and deaths differ, and why the countries differ

* **Deaths are better ascertained than cases in both countries** (DRC 0.78 vs 0.59; Uganda 0.90 vs 0.87).
  A death is a salient, alert-generating, burial-team-visible event actively sought by post-mortem swabbing;
  a mild or atypical case that recovers at home never enters the system (B9). The elevated delay-adjusted
  CFR in DRC (0.52 vs a 0.40 benchmark) *is* the arithmetic footprint of this asymmetry.
* **DRC is far worse ascertained than Uganda** on both metrics: ~102 confirmed cases/day into a system with
  3.75 pending investigations per confirmed case, ~68% of deaths occurring outside ETCs, unsafe burials,
  insecure/M23-affected zones, a confirmed-only death ledger that structurally omits probable deaths, and a
  visible harmonisation batch. Uganda has 20 cumulative cases, 124 tests per case, 98%+ alert verification
  and contact follow-up, and no case for 30 days.
* **Uganda's death gap is narrower than its case gap in the median but wider in the tail**, driven purely by
  small-number granularity (2 deaths).

## 7. Main uncertainties

1. **p_bench (BDBV expected CFR) is the single most influential assumption** for DRC cases. Applied benchmark:
   **pooled historical BDBV CFR 39.4% (76/193), CDC *History of Ebola Outbreaks* (B3)**, carried as
   Beta(0.40, sd 0.065) spanning CEPI's 0.30–0.50 (B2). If the true BDBV CFR under this outbreak's care
   conditions were 0.50, DRC ρ_c would rise to ~0.74; if 0.30, it would fall to ~0.45. Note the historical
   benchmark is itself a CFR among *ascertained* cases in earlier outbreaks, so if those were also
   under-ascertained the benchmark is inflated and the true DRC ρ_c is **lower** than estimated here.
2. **Delay pmfs are Zaire-ebolavirus, West-Africa 2014 parameters (B1)**, applied to a report-date (not
   onset-date) series for a different species in a different health system. The mixture and sensitivity runs
   (§4.1) bound p_obs at 0.44–0.62; that spread is propagated.
3. **The known/true death fraction for DRC has no in-repo measurement.** It rests on the qualitative
   two-thirds-community-deaths benchmark (B10) plus the probable-death share from 2018–20 (B4), with a
   deliberately wide Beta(0.855, 0.075).
4. **Backfill vs permanent undercount.** The 07-22 step (+369 cases / +236 deaths) shows the two are entangled
   in this ledger; it was used only to widen intervals, so the medians may be conservative if a similar
   unintegrated pool exists at the anchor and part of it is never recovered.
5. **Definition of "true cases".** The target is *symptomatic* BDBV disease meeting the case definition.
   Asymptomatic/paucisymptomatic infection (B11: 3.3% seroprevalence in symptom-free contacts; 6% of contacts
   in B9) is deliberately excluded; including it would push both countries' case reporting rates lower,
   towards the lower tails reported here.
6. **Uganda's 2-death denominator** makes ρ_d granular; the continuous distribution used here smooths a
   fundamentally discrete quantity.
7. **Uganda's anchor is 4 days older than DRC's**, and the DRC recovery series is itself only ~56% complete
   (κ̂, §4.1) — the latter affects CFR estimation, not the reported quantities.

## 8. Reproducibility

Scripts used (scratchpad, not committed): `cfr_deconv.py` (Nishiura + convolution fits),
`cfr_diag.py` (recovery-completeness MLE, post-mortem mixture), `ascertainment_mc.py`
(400 000-draw synthesis, seed 20260728), `write_csv.py` (coherent quantile transforms).
`underreporting_rate` and `underreporting_factor` are computed from the **rounded** `reporting_rate`
quantiles with the tails flipped (lo50 ↔ hi50, lo90 ↔ hi90), so the three rows agree exactly at the printed
precision.
