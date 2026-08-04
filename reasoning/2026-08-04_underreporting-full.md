# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak

**forecast_date:** 2026-08-04
**Output CSV:** `forecasts/underreporting/2026-08-04_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Prior run:** `reasoning/2026-07-28_underreporting-full.md` / `forecasts/underreporting/2026-07-28_full.csv`
— used as a prior and explicitly revised (see §8), not copied.

This is a **present-state nowcast of the permanent undercount** — cases and deaths that will *never* be
captured by the confirmed-case ledger — keyed to `anchor_date`. It is **not** a late-reporting/backfill
estimate (counts that will arrive later), and **not** a +1..+4-week forecast of counts, regime, or spillover.

---

## 1. Sources

### In-repository outbreak data (the only source of outbreak figures)

| File | Content used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national daily cumulative **confirmed cases / confirmed deaths / recovered / suspected cases / suspected deaths / suspected in isolation / suspected under investigation**, 2026-05-14 → **2026-08-02** (74 rows) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: `INRB-UMIE/BDBV2026-Data` mirror of **INSP RDC** daily SitReps. Anchor row comes from **SitRep n°080, 2026-08-02** (`https://insp.cd/sitrep-n080-mve-b_02-08-2026/`), confirming 3802 / 1707 / 727 / 275 / 707 / 14466 |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda MoH dashboard snapshot, rows for 2026-07-21 and **2026-07-28** (values identical) |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new/cumulative confirmed cases, 2026-05-15 → **2026-07-28** (66 rows) |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date = 2026-07-28`; `latest_cumulative_confirmed_cases = 20`; `latest_total_persons_tested = 2482` |

Both DRC (INSP/MoH SitRep) and Uganda (national MoH dashboard) are **national-authority** sources, so no
aggregator reconciliation was required; where the repository metadata and the combined CSV differ in latest
date (metadata GitHub mirror stops at 2026-08-01, the INSP-fallback row extends to 2026-08-02), the
**INSP SitRep n°080 row for 2026-08-02 is taken as authoritative**, since it is the primary national source
and the GitHub mirror is a downstream copy. The two countries' latest reliable dates differ, so **anchors are
per-country** (§3). **No current-outbreak figure in this document comes from the web.**

### Method and benchmark sources (web — methods/benchmarks only, never current-outbreak counts)

| # | Source | What is taken from it |
|---|---|---|
| M1 | Nishiura H. et al. 2009, *PLoS ONE* 4(8):e6852, delay-adjusted CFR, in the form implemented by the Epiverse-TRACE `cfr` package — <https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html> | u_t = Σ_i Σ_j c_{i−j} f_j / Σ_i c_i ; cCFR = (D_t/C_t)/u_t ; binomial likelihood on u_t·C_t |
| B1 | WHO Ebola Response Team, *NEJM* 2014;371:1481–95, Table 2 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/> | Delay means ± SD: onset→hospitalisation **5.0 ± 4.7 d**; **hospitalisation→death 4.2 ± 6.4 d**; **hospitalisation→discharge 11.8 ± 6.1 d**; onset→death 7.5 ± 6.8 d |
| B2 | CEPI, *Bundibugyo Virus — What it is and what it is not* — <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | "Previous Bundibugyo outbreaks have had case fatality rates of **between 30 percent and 50 percent**" |
| B3 | **CDC, *History of Ebola Outbreaks* — <https://www.cdc.gov/ebola/outbreaks/index.html>** — the two prior BDBV outbreaks: **Uganda 2007: 131 cases, 42 deaths (32%)**; **DRC 2012: 62 cases, 34 deaths (55%)**. Pooled **(42+34)/(131+62) = 76/193 = 39.4%**. Page also states BDBV "causes death in about 30% of people who contract it" | **Applied benchmark**: pooled historical BDBV CFR sets p_bench = 0.400 |
| B3b | **MacNeil A. et al., *Emerg Infect Dis* 2010;16(12) (Uganda 2007 BDBV) — <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article>**: "Fifty-six confirmed cases of EHF were identified; 43 of these were diagnosed on the basis of positive test results from **acute-phase** specimens"; "Of the 43 cases confirmed from acute-phase samples, **17 deaths** occurred, for a proportion of **40%**"; 26 further patients confirmed only by **convalescent** IgG (i.e. survivors) | **NEW this run.** A *confirmed-only* BDBV ledger captured **56/131 = 42.7%** of counted cases and **17/42 = 40.5%** of counted deaths |
| B3c | Kratz T. et al. (2012 Isiro, DRC BDBV clinical series) — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4479598/>: end of epidemic "**36 confirmed, 21 probable and 5 suspect cases, including 34 fatalities (CFR 54,8%)**"; ETC confirmed 9/18 died (50%), community confirmed 4/18 died (22%), **probable community cases 15/16 died (93.8%)**; "Probable community cases included those who died and had been buried, preventing further laboratory testing" | Confirmed-only death capture ≈ **13/34 = 38%** (≈46% in the 52-case analysed subset); community BDBV deaths that escape testing are **real deaths**, not misclassification |
| B4 | WHO, *Ebola 2018-2020 North Kivu–Ituri* final tally — <https://www.who.int/emergencies/situations/Ebola-2019-drc-> : **3481 cases (3323 confirmed, 158 probable), 2299 deaths, 1162 survivors** | Modern well-resourced DRC response: probable share of **known** deaths = 158/2299 = **6.9%** → confirmed-only capture of known deaths = **93.1%** |
| B5 | WHO EVD case definition (via ECDC) — <https://www.ecdc.europa.eu/en/topics-z/ebola-disease/surveillance-and-updates/ebola-outbreak-democratic-republic-congo-and-3> | "Probable case … any **deceased** suspected case where it has not been possible to collect specimens" — a confirmed-only death ledger *structurally* excludes unswabbed community deaths |
| B6 | Dalziel B. et al., *PLoS NTD* 2018 — <https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0006161> | District reporting rates mid-epidemic **W. Area Urban 0.68, W. Area Rural 0.55, Bo 0.33, Bombali 0.27**, rising to **0.96** in W. Area Urban by 2015-01-05; prior literature: Gignoux 0.33, Meltzer 0.40, Scarpino 0.83 |
| B7 | Meltzer M. et al., *MMWR Suppl* 2014;63(3) — <https://www.cdc.gov/mmwr/preview/mmwrhtml/su6303a1.htm> | "A potential underreporting **correction factor of 2.5** also was calculated" → reporting rate 0.40 |
| B8 | Gignoux E. et al., *Emerg Infect Dis* 2015 (Montserrado capture–recapture) — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/> | 227 MOHSW + 99 ETU records, 25 overlapping; Chapman estimate **876 (95% CI 608–1143)** → reporting rate ≈ **0.26** (0.20–0.37); "at least 3-fold higher than reported" |
| B9 | *J Infect Dis* 2022 (PREVAIL, Liberia) — <https://pmc.ncbi.nlm.nih.gov/articles/PMC10319948/> | Of **1909** household contacts, **107 (6%)** had **unrecognised EVD**; among 623 symptomatic contacts ≈ **17%** had unrecognised EVD → ≈0.83 ascertainment ceiling even inside a followed cohort |
| B10 | WHO Disease Outbreak News, 16 May 2019 (DRC EVD) — <https://www.who.int/emergencies/disease-outbreak-news/item/16-may-2019-ebola-drc-en> | "Of the total deaths (1147) … approximately **two thirds (68%) occurred outside of ETCs**"; community death = "all EVD (confirmed and probable) cases who died outside of an ETC/TC … at home, as well as those who die within public/private hospitals and other health centres" |
| B11 | Bower H./Glynn J. seroprevalence meta-analysis — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5283061/> | Pooled seroprevalence in symptom-free contacts **3.3% (95% CI 2.4–4.4)** over 8 study populations — asymptomatic infection is **excluded** from the "true cases" target (§7.5) |
| B12 | **PLOS NTD 2019, DRC North Kivu vaccination-impact projections — <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0007512>** | **NEW this run.** Assumed reporting rate range for **DRC 2018-19** of **68%–96%**, adapted from a Sierra Leone 2013–16 study — the closest modern DRC-specific analogue |

### Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `scripts/underreporting_cfr_deconv_2026-08-04.py` | Nishiura (M1) + convolution LS + joint Poisson MLE with a recovery-completeness nuisance; delay and post-mortem-mixture sensitivity |
| `scripts/underreporting_cfr_diag_2026-08-04.py` | Expanding-window cCFR drift; **back-calculation with the delay distribution estimated from the data**; κ sensitivity |
| `scripts/underreporting_mc_2026-08-04.py` | 400 000-draw Monte-Carlo synthesis (seed 20260804) and CSV writer |
| `scripts/underreporting_selfcheck_2026-08-04.py` | 63 automated validity/coherence checks on the output CSV |

---

## 2. Countries included / excluded

* **DRC — INCLUDED.** Active, ongoing transmission. Confirmed cases rose **3360 → 3802** between 2026-07-27
  and 2026-08-02 (**+442 in 6 days ≈ 74 confirmed cases/day**); deaths **1487 → 1707** (+220 ≈ 37/day).
  Growth is decelerating (98.5 cases/day over the last 14 days vs 77.1/day over the last 7) but transmission
  is unambiguously ongoing.
* **Uganda — INCLUDED**, with a caveat stated plainly. It is a genuine cross-border outbreak, **not** a
  medevac artefact: of 20 confirmed cases, **15 imported and 5 locally acquired**
  (`numerical_data_uganda_numerical_values.csv`), i.e. autochthonous transmission did occur. But at the
  anchor transmission appears **interrupted**: last new confirmed case **2026-06-21**, i.e. **37 days**
  before the Uganda anchor and 44 days before `forecast_date` — more than two 21-day incubation cycles —
  with `current_admissions = 0`, `active_contacts_under_follow_up = 0`, and 821/831 contacts (98.8%)
  having completed 21-day follow-up. The estimate therefore applies to Uganda's **cumulative outbreak
  totals**, not to ongoing incidence.
* **Excluded:** none. The repository contains no other country's series — in particular **no
  single-imported / medevac-only case record** — so no country had to be dropped on that ground.

---

## 3. Anchor

| Country | anchor_date | Anchor values (reported, **confirmed**) |
|---|---|---|
| **DRC** | **2026-08-02** | **3802 confirmed cases, 1707 confirmed deaths** (also 727 recovered; 275 suspected cases; 707 suspected in isolation; **14 466** suspected under investigation) — INSP SitRep n°080 |
| **Uganda** | **2026-07-28** | **20 confirmed cases, 2 confirmed deaths** (also 18 recoveries; 0 admissions; 0 active contacts; 2482 persons tested; 604 alerts / 594 verified; 831 contacts listed / 821 completed; 5465 travellers screened) — MoH dashboard |

Uganda's dashboard is 5 days older than the DRC SitRep and its values are byte-identical to the 2026-07-21
snapshot; with zero new cases for 37 days the staleness is immaterial to the *level*, though a frozen
dashboard is itself weak evidence of reduced reporting cadence and is reflected in the interval width.

Derived anchor quantities (DRC): crude CFR **1707/3802 = 0.449**; outcome-resolved share
**(1707+727)/3802 = 0.640**; naive resolved CFR **1707/2434 = 0.701**; pending investigations per confirmed
case **14466/3802 = 3.81**.

---

## 4. DRC

### 4.1 Signal D1 — delay-adjusted CFR vs the BDBV benchmark (→ **cases**)

The reported crude CFR (0.449) is biased **down** because only 64.0% of confirmed cases have a recorded
outcome; the naive resolved CFR (0.701) is biased **up** because deaths resolve faster than discharges.
I deconvolved the repository's own daily series (linear interpolation across the missing SitRep days, then
monotone-enforced cumulatives) against the B1 delay pmfs discretised as gammas:

| Estimator | Adjusted CFR among **ascertained** cases |
|---|---|
| Nishiura (M1), deaths-only, B1 central delays (u_T = **0.920**) | **0.488** |
| Poisson back-calculation, delay **estimated from the data**, full series | 0.485 |
| Poisson back-calculation, mature series (from 2026-06-13) | **0.512** |
| Poisson back-calculation, last 4 weeks (from 2026-07-02) | **0.536** |
| Joint deaths+recoveries Poisson MLE at κ̂ = 0.504 | 0.487 |
| … same, with κ fixed at 0.6 / 0.8 / 1.0 | 0.516 / 0.576 / 0.637 |
| Convolution LS, deaths only | 0.586 |
| Nishiura, faster confirm→outcome (2.5/4.0 d) | 0.469 |
| Nishiura, onset-basis delays (7.5/6.8 d) | 0.529 |
| Nishiura, slow delays (9.0/5.0 d) | 0.554 |
| Post-mortem-confirmation mixture (φ = 0.2 / 0.35 / 0.5) | 0.480 / 0.474 / 0.468 |

Two diagnostics matter. First, the **expanding-window** cCFR rises monotonically and then plateaus:
0.215 (06-03) → 0.299 (06-17) → 0.386 (07-08) → 0.426 (07-15) → 0.508 (07-22) → 0.489 (07-29) →
**0.488 (08-02)**. That rise-then-plateau is the signature of a ledger in which deaths are ascertained with a
long, heavy tail (backfill), under-corrected by a 4.2-day pmf; the plateau over the last three weeks is what
licenses treating ~0.5 as the mature value. Second, the **free-delay back-calculation drives the delay SD to
its upper bound (30 d)** on every window — the data want a far more dispersed case→death reporting delay
than B1 supplies, again pointing at a long backfill tail rather than a clinical delay.

→ **p_obs (delay-adjusted CFR among ascertained cases) = 0.510, 90% ≈ 0.435–0.615** (logit-normal,
sd 0.222), covering the Nishiura plateau (0.488), the mature/late back-calculations (0.512/0.536), the κ
sensitivity band, the post-mortem-mixture floor (0.468) and the slow-delay ceiling (0.554).

Side finding, carried only as uncertainty: **κ̂ = 0.504** — the *recoveries* column is only ~50% complete,
which is why the κ = 1 fits run as high as 0.64. It affects CFR estimation, not the reported quantities.

**Benchmark p_bench** — the CFR that would be observed under complete ascertainment. Applied benchmark:
**pooled historical Bundibugyo-virus CFR = 76/193 = 39.4%** (B3: Uganda 2007 42/131 = 32%; DRC 2012
34/62 = 55%), corroborated by CEPI's 30–50% range (B2), CDC's "about 30%" (B3), MacNeil's 40% among
acute-confirmed 2007 cases (B3b) and Isiro's 54.8% (B3c). Rounded to **p_bench = 0.400**, carried as
Beta(mean 0.400, sd 0.065) → 90% **0.295–0.509**, i.e. essentially the full CEPI range. This absorbs both
the upward pressure of a conflict-affected setting with partial ETC coverage and the downward pressure of
modern supportive care.

**Arithmetic.** With ρ the reporting rate, p_obs = (ρ_d/ρ_c)·p_true, so

> **ρ_c = ρ_d × p_bench / p_obs = ρ_d × 0.400/0.510 = 0.784 · ρ_d.**

The ~28% CFR excess over benchmark is the direct arithmetic signature of missing **milder** cases: a missed
mild case removes a survivor from the denominator only, inflating the apparent CFR.
→ **D1 ρ_c = 0.569, 50% [0.484, 0.665], 90% [0.376, 0.820].**

### 4.2 Signal D2 — community deaths, unsafe burials, confirmed-only ledger (→ **deaths**)

ρ_d is built as (confirmed ÷ known deaths) × (known ÷ true deaths):

* **confirmed/known — Beta(mean 0.860, sd 0.070).** The reported column is
  `national_cumulative_confirmed_deaths`, and by B5 the "probable" class *is* the unswabbed-death class, so
  probable deaths are excluded by construction. Two very different empirical anchors bracket the fraction:
  a modern, mature DRC response captured **93.1%** of known deaths as confirmed (B4: 158 probable of 2299),
  whereas the only two prior **BDBV** outbreaks captured far less — **17/42 = 40.5%** in Uganda 2007
  (B3b; the 26 convalescent-IgG confirmations are survivors by construction, so all 42 deaths fall among the
  43 acute-confirmed plus the probable/suspect group) and **≈13/34 = 38%** in Isiro 2012 (B3c). DRC 2026 is
  placed nearer the modern anchor — it has a standing INRB/INSP laboratory network, daily national SitReps,
  routine post-mortem swabbing, and a visibly active pipeline (14 466 investigations) that is demonstrably
  finding death-heavy tranches — but pulled down and widened relative to B4 because the daily case load is
  roughly **15× that of 2018-20** (3802 confirmed in 80 days ≈ 48/day, currently 74/day, versus 3481 cases
  over ~23 months ≈ 5/day) and the affected area includes insecure/M23-affected zones.
* **known/true — Beta(mean 0.850, sd 0.075).** Deaths that never generate any alert at all: concealed or
  unsafe burials, distrust-driven avoidance, and deaths in insecure zones. B10 shows **68%** of DRC EVD
  deaths occur outside ETCs, i.e. in exactly the setting where an alert is optional; B3c shows that community
  BDBV deaths escaping testing carry a **93.8%** CFR, so they are real deaths rather than misclassification.
  There is **no in-repo measurement** of this quantity, so the prior is deliberately wide.
* Product (mean ≈ 0.731) plus a logit-scale structural shock (sd 0.10) for model error →
  **ρ_d = 0.738, 50% [0.673, 0.796], 90% [0.571, 0.866].**

### 4.3 Signal D3 — testing/investigation backlog and harmonisation batches (widens both)

* `national_suspected_cases_under_investigation` grew **8382 (07-13) → 12 010 (07-25) → 14 466 (08-02)**,
  i.e. **3.81 pending investigations per confirmed case**, alongside 707 suspected cases in isolation and
  275 suspected cases at the anchor. Most alerts are non-EVD, but a nonzero fraction of this pool is lost
  **permanently** (abscondment, death and burial before sampling, loss to follow-up) rather than merely
  resolved late.
* The **2026-07-21 → 07-22 step** — cases 2536 → 2905 (**+369, +14.5%**) with deaths 1033 → 1269
  (**+236, +22.8%**), an implied **batch CFR of 64%** — is a retrospective harmonisation of a death-heavy
  tranche. Most of that is *backfill* (out of scope here), but a batch that death-heavy is direct evidence
  that community deaths enter the ledger late, and that some never enter at all.
* Recent incremental CFR from the raw ledger runs **0.500 (7 d) / 0.537 (14 d) / 0.537 (21 d)**, well above
  the cumulative crude 0.449 — the same signal, still active at the anchor.
* Used **only to widen** intervals (the logit shocks in §4.5), not to shift medians.

### 4.4 Signal D4 — analogue prior on EVD case reporting rate (→ **cases**)

Independent of the CFR route. Anchors: B8 capture–recapture 0.26 (0.20–0.37, early-epidemic worst case);
B7 CDC 0.40; B6 districts 0.27–0.68 mid-epidemic rising to 0.96; Scarpino 0.83; B9 ≈0.83 ceiling even inside
a followed contact cohort; and — new this run — **B12's DRC-specific 0.68–0.96** for North Kivu 2018-19.
DRC 2026 is adjusted **upward** from the West-Africa mid-epidemic mass (standing EVD surveillance and
laboratory architecture, daily national SitReps, a large visible alert pipeline) but **downward** from B12's
DRC-2018-19 range, because the 2026 case load is ~15× the 2018-20 daily average, the epidemic is still
growing, and the zone is insecure. → **ρ_c^D4 ~ Beta(mean 0.585, sd 0.135)** →
**0.590, 50% [0.492, 0.683], 90% [0.354, 0.799]**.

### 4.5 Combination (DRC)

400 000 Monte-Carlo draws, seed 20260804. ρ_d as in §4.2. For cases, D1 and D4 were averaged on the logit
scale with weights **0.60 (D1, the outbreak-specific signal) / 0.40 (D4, the analogue prior)**, plus a
logit-normal structural shock (sd 0.18) for benchmark/delay-pmf/model choice and the D3 widening; clipped
at ≤0.97.

| Signal | median | 50% | 90% |
|---|---|---|---|
| D1 CFR-ratio ρ_c | 0.569 | 0.484 – 0.665 | 0.376 – 0.820 |
| D4 analogue ρ_c | 0.590 | 0.492 – 0.683 | 0.354 – 0.799 |
| **Combined ρ_c** | **0.583** | **0.510 – 0.658** | **0.410 – 0.772** |
| **ρ_d** | **0.738** | **0.673 – 0.796** | **0.571 – 0.866** |

**Non-circular cross-check.** Inverting the CFR identity through the *analogue* prior gives an independent
read on deaths: ρ_d = ρ_c^D4 × p_obs/p_bench → median **0.745**, against the D2 mechanistic build of
**0.738**. Two routes built from disjoint evidence (D2 from probable-death shares and community-death
benchmarks; D4 from external reporting-rate studies, propagated through this outbreak's own CFR) agree to
within 0.007. ρ_d in the CSV comes from D2 alone, so the primary path is not circular.

**Implied corrected totals (context only, not an output):** true cases ≈ **6530**
(90% 4930–9280) vs 3802 reported; true deaths ≈ **2310** (90% 1970–2990) vs 1707 reported. Implied *true*
crude CFR ≈ **0.360** against a reported crude 0.449 — and 0.360 × (0.510/0.449) = 0.409 ≈ p_bench,
confirming internal coherence.

---

## 5. Uganda

### 5.1 Cases

* **The CFR route points the opposite way and is therefore not used as a multiplier.** All 20 confirmed
  cases have resolved outcomes (18 recoveries + 2 deaths), so no delay adjustment is needed:
  **p_obs = 2/20 = 0.100** (Clopper–Pearson 95% CI 0.012–0.317). Against p_bench = 0.400 the ratio
  p_bench/p_obs = 4.0, above 1 even at the upper CI bound (0.400/0.317 = 1.26). Uganda's CFR is also far
  below the 40% seen among acute-confirmed BDBV cases in Uganda 2007 (B3b). The CFR therefore provides
  **no evidence of case under-ascertainment**; it indicates Uganda captured mild cases and/or treated early.
* **Surveillance-performance signals (all in-repo, all strong):** 594/604 alerts verified (**98.3%**);
  821/831 contacts completed 21-day follow-up (**98.8%**); 0 active contacts; 0 current admissions;
  2482 persons tested = **124 tests per confirmed case**; 5465 travellers screened at the border; and
  **37 days with zero new confirmed cases** at the anchor — one week longer than at the previous run, with
  no metric having moved.
* **Residual risk:** an entirely undetected chain would not show up in any of these metrics; B9's ~17% of
  symptomatic contacts with unrecognised EVD applies even to well-followed cohorts, implying an ≈0.83
  ceiling; and cross-border movement (2105 inbound / 1714 outbound travellers) leaves room for
  unascertained importations that self-resolved — 15 of the 20 cases were imported from a setting whose own
  case ascertainment is only ~0.58.
* → **ρ_c ~ Beta(mean 0.865, sd 0.088)** → **median 0.882, 50% [0.816, 0.932], 90% [0.696, 0.975]**.
  Deliberately **not** 1.0: near-perfect metrics constrain but do not prove complete ascertainment, and a
  frozen dashboard is not the same as an actively confirmed zero.

### 5.2 Deaths

Death ascertainment *among known cases* is complete (all 20 outcomes recorded). Missed deaths can therefore
only come from entirely missed cases, and those are selected towards mild illness — a fatal VHF in a district
under declared-outbreak surveillance is very likely to generate one of the 604 alerts. Modelled explicitly:

```
missed_cases  = 20 × (1/ρ_c − 1)
CFR among missed cases                         ~ Beta(mean 0.20, sd 0.08)   # below the 0.40 BDBV benchmark: fatal cases alert
P(missed case's death still found post mortem) ~ Beta(mean 0.55, sd 0.15)
missed_deaths = missed_cases × CFR_missed × (1 − P_found)
ρ_d           = 2 / (2 + missed_deaths)
```

→ **ρ_d median 0.907, 50% [0.835, 0.953], 90% [0.684, 0.985]**. The median sits **above** the case rate but
with a **fatter left tail**: with only 2 reported deaths, a single missed death drops ρ_d to 0.67, which is
what the 90% lower bound encodes.

**Implied corrected totals (context only):** true cases ≈ **22.7** (90% 20.5–28.7) vs 20 reported;
true deaths ≈ **2.2** (90% 2.0–2.9) vs 2 reported.

---

## 6. Why cases and deaths differ, and why the countries differ

* **Deaths are better ascertained than cases in both countries** (DRC 0.738 vs 0.583; Uganda 0.907 vs 0.882).
  A death is a salient, alert-generating, burial-team-visible event actively sought by post-mortem swabbing;
  a mild or atypical case that recovers at home never enters the system (B9). The elevated delay-adjusted
  CFR in DRC (0.510 against a 0.400 benchmark) **is** the arithmetic footprint of that asymmetry: the ratio
  ρ_d/ρ_c = 0.510/0.400 = 1.27 is not an assumption but a measurement from this outbreak's own ledger.
* **DRC is far worse ascertained than Uganda** on both metrics: ~74 confirmed cases/day into a system with
  3.81 pending investigations per confirmed case, ~68% of EVD deaths occurring outside ETCs, unsafe burials,
  insecure/M23-affected zones, a confirmed-only death ledger that structurally omits probable deaths (B5),
  and visible harmonisation batches. Uganda has 20 cumulative cases, 124 tests per case, 98%+ alert
  verification and contact follow-up, and no case for 37 days.
* **Uganda's death gap is narrower than its case gap at the median but wider in the tail**, driven purely by
  small-number granularity (2 deaths).

---

## 7. Main uncertainties

1. **p_bench (BDBV expected CFR) remains the single most influential assumption** for DRC cases. Applied
   benchmark: **pooled historical BDBV CFR 39.4% (76/193), CDC *History of Ebola Outbreaks* (B3)**, carried
   as Beta(0.400, sd 0.065) spanning CEPI's 0.30–0.50 (B2). Fixing p_bench and re-running the synthesis:
   p_bench = 0.50 → combined DRC ρ_c **0.677** (D1 route alone 0.720); p_bench = 0.30 → combined **0.496**
   (D1 alone 0.432) — i.e. the whole CEPI range moves the case reporting rate by roughly ±0.09 around the
   0.585 central value, the D4 analogue prior damping the swing. Note the historical
   benchmark is itself a CFR among *ascertained* cases in earlier outbreaks; B3b now shows those ledgers were
   themselves heavily incomplete (56/131 lab-confirmed in Uganda 2007), so if their probable/suspect cases
   were skewed towards fatal community cases the benchmark is **inflated** and the true DRC ρ_c is **lower**
   than estimated here.
2. **Delay pmfs are Zaire-ebolavirus, West-Africa 2014 parameters (B1)** applied to a report-date (not
   onset-date) series for a different species in a different health system. The free-delay back-calculation
   pushed the delay SD to its bound, i.e. the assumed pmf is genuinely misspecified; the mixture and
   sensitivity runs bound p_obs at 0.47–0.64 and that spread is propagated.
3. **The known/true death fraction for DRC has no in-repo measurement.** It rests on the qualitative
   two-thirds-community-deaths benchmark (B10) plus the probable-death shares from B4/B3b/B3c, with a
   deliberately wide Beta(0.850, 0.075).
4. **Backfill vs permanent undercount are entangled in this ledger.** The 07-22 step (+369 cases/+236 deaths),
   the monotone rise of the expanding-window cCFR, and the recent incremental CFR of 0.50–0.54 all show the
   system is still integrating death-heavy tranches. D3 was used only to widen intervals, so the medians may
   be conservative if a similar unintegrated pool exists at the anchor and part of it is never recovered.
5. **Definition of "true cases".** The target is *symptomatic* BDBV disease meeting the case definition.
   Asymptomatic/paucisymptomatic infection (B11: 3.3% seroprevalence in symptom-free contacts; 6% of contacts
   in B9) is deliberately excluded; including it would push both countries' case reporting rates lower.
6. **Uganda's 2-death denominator** makes ρ_d fundamentally discrete; the continuous distribution used here
   smooths it.
7. **Uganda's snapshot is byte-identical across 2026-07-21 and 2026-07-28.** Interpreted as a genuine
   plateau, but a stalled dashboard would look the same; this is reflected in the interval width, not the
   median.
8. **The DRC recovery column is only ~50% complete (κ̂ = 0.504)**, which affects CFR estimation (and hence
   D1) but not the reported quantities directly.

---

## 8. Material revisions vs the 2026-07-28 run

| Quantity | 2026-07-28 | 2026-08-04 | Why |
|---|---|---|---|
| DRC anchor | 2026-07-25 (3200 / 1405) | **2026-08-02 (3802 / 1707)** | New INSP SitRep n°080 |
| Uganda anchor | 2026-07-21 (20 / 2) | **2026-07-28 (20 / 2)** | Newer dashboard snapshot; values unchanged |
| DRC p_obs | 0.520 | **0.510** | Growth decelerated, so Nishiura u_T rose from **0.881** at the old 07-25 anchor to **0.920** at 08-02 (both recomputed on the current series; the previous run reported 0.868 on its then-shorter series) while crude CFR only rose 0.439 → 0.449; the expanding-window cCFR has now **plateaued** (0.508 → 0.489 → 0.488), which the previous run could not yet observe |
| DRC ρ_d | 0.782 | **0.738** (−0.044) | **Main substantive revision.** New BDBV-specific evidence (B3b Uganda 2007: confirmed-only ledgers captured 17/42 = 40.5% of deaths; B3c Isiro 2012: ≈38%) shows a *confirmed-only* death ledger has historically missed far more BDBV deaths than the 93.1% Zaire-era DRC figure (B4) implies. confirmed/known lowered and widened from Beta(0.905, 0.035) to **Beta(0.860, 0.070)** |
| DRC ρ_c | 0.594 | **0.583** (−0.011) | Net of a slightly lower p_obs (raises ρ_c) and a lower ρ_d (lowers it); D4 essentially unchanged at Beta(0.585, 0.135), where B12's DRC-specific 0.68–0.96 pulls up but the ~15× case-load argument pulls back down |
| Uganda ρ_c | 0.872 | **0.882** (+0.010) | Seven further days of zero cases with completed contact follow-up; B9 ceiling corrected from 20% to the paper's **17%** of symptomatic contacts |
| Uganda ρ_d | 0.899 | **0.907** (+0.008) | Follows mechanically from ρ_c through the missed-death model |
| Method | Nishiura + convolution fits | **+ free-delay Poisson back-calculation and expanding-window drift diagnostic** | Resolved the previous run's unexplained gap between the Nishiura estimate and the LS fit: the ledger's case→death reporting delay is far more dispersed than B1 assumes |

Direction of travel: DRC's estimated death undercount **worsened** (factor 1.28 → 1.36) on new
BDBV-specific benchmark evidence, not on new outbreak data; DRC's case undercount is essentially unchanged
(1.68 → 1.72); Uganda improved marginally on both.

---

## 9. Self-check

`scripts/underreporting_selfcheck_2026-08-04.py` — **63/63 checks pass**:
header matches the schema exactly and contains no `horizon`/`days_from_anchor` column; 12 rows, 6 per
country, 4 per quantity; `reporting_rate ∈ (0,1]` with no median at 1.0; `underreporting_rate ∈ [0,1)`;
`underreporting_factor ≥ 1`; `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 12 rows; cross-quantity coherence
(`underreporting_rate = 1 − reporting_rate` to ≤5e-4 and `underreporting_factor = 1/reporting_rate` to
≤5e-3, with tails flipped) for all four country × metric pairs; rates to 3 dp and factors to 2 dp; and the
substantive orderings (deaths better ascertained than cases within each country; DRC worse than Uganda on
both metrics).

`underreporting_rate` and `underreporting_factor` are computed from the **rounded** `reporting_rate`
quantiles with the tails flipped (lo50 ↔ hi50, lo90 ↔ hi90), so the three rows agree exactly at the printed
precision.
