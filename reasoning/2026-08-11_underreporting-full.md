# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak

**forecast_date:** 2026-08-11
**Output CSV:** `forecasts/underreporting/2026-08-11_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Prior run:** `reasoning/2026-08-04_underreporting-full.md` / `forecasts/underreporting/2026-08-04_full.csv`
— used as a prior and explicitly revised (see §8), not copied.

This is a **present-state nowcast of the permanent undercount** — cases and deaths that will *never*
be captured by the confirmed-case ledger — keyed to `anchor_date`. It is **not** a late-reporting/backfill
estimate (counts that will arrive later), and **not** a +1..+4-week forecast of counts, regime, or spillover.

---

## 1. Sources

### In-repository outbreak data (the only source of outbreak figures)

| File | Content used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national daily cumulative **confirmed cases / confirmed deaths / recovered / suspected cases / suspected deaths / suspected in isolation / suspected under investigation**, 2026-05-14 → **2026-08-08** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: `INRB-UMIE/BDBV2026-Data` mirror of **INSP RDC** daily SitReps; `latest_date 2026-08-08`, `latest_value` 4209 cases / 1916 deaths / 828 recovered / 595 suspected in isolation. Also documents the SitRep-fallback rows, including the defective n°84 row for 2026-08-06 |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda MoH dashboard snapshot, rows for 2026-07-21 and **2026-07-28** (values identical) |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new/cumulative confirmed cases, 2026-05-15 → 2026-07-28; **last new case 2026-06-21** |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date = 2026-07-28`; `dashboard_updated_relative = "Updated 10 days ago"`; `latest_cumulative_confirmed_cases = 20`; `latest_total_persons_tested = 2482` |

Both DRC (INSP/MoH SitRep) and Uganda (national MoH dashboard) are **national-authority** sources, so no
aggregator reconciliation was needed; the DRC GitHub mirror and the INSP fallback rows agree on the anchor
date (2026-08-08) and its values. The two countries' latest reliable dates differ, so **anchors are
per-country** (§3). **No current-outbreak figure in this document comes from the web.**

**Data-quality exclusion.** The 2026-08-06 row of the combined CSV reads `5 / 53 / 3 / 4 / 2`. Those are
new-in-24h style numbers mis-parsed out of the SitRep n°84 grid (the metadata's `insp_gap_fallbacks` entry
for 2026-08-06 confirms this row came from a grid-scrape fallback), and they break the cumulative series by
~3 900 cases. The loaders in this run drop any row whose cumulative confirmed cases fall more than 5% below
the running maximum and interpolate the gap linearly instead; the 2026-08-06 row is the only one dropped.
It is a parse artefact, not evidence of a count revision.

### Method and benchmark sources (web — methods/benchmarks only, never current-outbreak counts)

Every benchmark below was **re-fetched and re-verified this run** unless marked otherwise.

| # | Source | What is taken from it |
|---|---|---|
| M1 | Nishiura H. et al. 2009, *PLoS ONE* 4(8):e6852, delay-adjusted CFR, in the form implemented by the Epiverse-TRACE `cfr` package — <https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html> | Verified: `u_t = Σ_{i=0..t} Σ_{j=0..∞} c_{i−j} f_j / Σ_i c_i`; cCFR = (D_t/C_t)/u_t; binomial likelihood `log C(u_t·C_t, D_t) + D_t log θ + (u_t C_t − D_t) log(1−θ)` |
| B1 | WHO Ebola Response Team, *NEJM* 2014;371:1481–95, Table 2 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/> | Verified: onset→hospitalisation **5.0 ± 4.7 d**; **hospitalisation→death 4.2 ± 6.4 d**; **hospitalisation→discharge 11.8 ± 6.1 d**. (The 7.5 ± 6.8 d "onset-basis" delay used in §4.1 is a *sensitivity* variant, not a quoted Table-2 value) |
| B2 | CEPI, *Bundibugyo Virus — What it is and what it is not* — <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | Verified quote: "Previous Bundibugyo outbreaks have had case fatality rates of **between 30 percent and 50 percent**"; BDBV "has around the same lethality as the Zaire ebolavirus strain" |
| **B3a** | **Wamala J.F. et al., *Emerg Infect Dis* 2010;16(7) (Uganda 2007 BDBV outbreak investigation) — <https://wwwnc.cdc.gov/eid/article/16/7/09-1525_article>** | **NEW this run, and it replaces the CDC history-table row used previously.** "**192 suspected cases**, of which **42 (22%) were laboratory positive** for the novel species; **74 (38%) were probable**, and 77 (40%) were negative"; "Overall, **39 of the 116 persons with confirmed and probable EHF died (CFR 34%)**" |
| B3b | MacNeil A. et al., *Emerg Infect Dis* 2010;16(12) (Uganda 2007 BDBV) — <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article> | Verified: "**Fifty-six confirmed cases** … **43** of these were diagnosed on the basis of positive test results from **acute-phase** specimens"; "Of the 43 cases confirmed from acute-phase samples, **17 deaths** occurred, for a proportion of **40%**"; 26 patients positive only on **convalescent** IgG (survivors by construction) |
| B3c | Kratz T. et al., *PLOS One* 2015 (2012 Isiro, DRC BDBV) — <https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0129333> | Verified: end of epidemic "**36 confirmed, 21 probable and 5 suspect cases, including 34 fatalities (CFR 54,8%)**"; ETC (all confirmed) CFR **50.0%**; confirmed community cases **22.2%**; "The CFR for community cases was 55.9%, i.e. **93.8% for probable** and 22.2% for confirmed"; "**Probable community cases included those who died and had been buried, preventing further laboratory testing**" |
| B4 | WHO, *Ebola 2018-2020 North Kivu–Ituri* final tally — <https://www.who.int/emergencies/situations/Ebola-2019-drc-> | Verified: "Total of **3481 cases (3323 confirmed, 158 probable)**. Of these, **2299 people died** and **1162 survived**" → confirmed share of known deaths ≈ **93.1%** |
| B5 | WHO EVD case definition (via ECDC) — <https://www.ecdc.europa.eu/en/topics-z/ebola-disease/surveillance-and-updates/ebola-outbreak-democratic-republic-congo-and-3> | "Probable case … any **deceased** suspected case where it has not been possible to collect specimens" — a confirmed-only death ledger *structurally* excludes unswabbed community deaths (carried from the prior run; not re-fetched) |
| B6 | Dalziel B. et al., *PLoS NTD* 2018 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5806896/> | Verified: Oct-2014 district reporting rates **W. Area Urban 0.68 (CI 0.45–0.73), W. Area Rural 0.55, Bo 0.33, Bombali 0.27**; prior literature **Gignoux 0.33, Meltzer/CDC 0.40, Scarpino 0.83**; "Reporting rates **increased over the course of the epidemic in all districts** … by March 30, 2015, reporting rates in all districts were estimated to be **at or above** … 0.83" |
| B7 | Meltzer M. et al., *MMWR Suppl* 2014;63(3) — <https://www.cdc.gov/mmwr/preview/mmwrhtml/su6303a1.htm> | Underreporting **correction factor 2.5** → reporting rate 0.40 (corroborated inside B6 this run) |
| B8 | Gignoux E. et al., *Emerg Infect Dis* 2015 (Montserrado capture–recapture) — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/> | Verified: **227** MOHSW + **99** ETU records, **25** overlapping; Chapman estimate **876 (95% CI 608–1143)** → reporting rate ≈ **0.26**; "the number of cases … was **at least 3-fold higher** than that reported" |
| **B8b** | **Bulterys P. et al. (unilist capture–recapture of contact tracing), *Emerg Infect Dis* 2021;27(12) — <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>** | **NEW this run.** DRC 2018–2020, Beni Health Zone: 913 confirmed + 10 probable case-patients, 74 181 contacts traced. "contact tracing efforts identified **almost all (n = 792, 99%) of case-patients with any contacts** but **only half (n = 207, 48%) of case-patients with infected contacts**" (sensitivity 207/(207+227)) |
| B9 | *J Infect Dis* 2022 (PREVAIL, Liberia) — <https://pmc.ncbi.nlm.nih.gov/articles/PMC10319948/> | Verified: of **1909** household contacts, 222 (12%) infected and **107 (6%) had unrecognised EVD**; 107/623 ≈ **17%** of symptomatic contacts → ≈0.83 ascertainment ceiling even inside a followed cohort |
| B10 | WHO Disease Outbreak News, 16 May 2019 (DRC EVD) — <https://www.who.int/emergencies/disease-outbreak-news/item/16-may-2019-ebola-drc-en> | Verified: "Of the total deaths (1147) currently listed in surveillance systems, approximately **two-thirds (68%) occurred outside of ETCs**"; community death = "all EVD (confirmed and probable) cases who died outside of an ETC/TC … at home, as well as those who die within public/private hospitals and other health centres" |
| B11 | Bower H./Glynn J. seroprevalence meta-analysis — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5283061/> | Pooled seroprevalence in symptom-free contacts **3.3% (95% CI 2.4–4.4)** — asymptomatic infection is **excluded** from the "true cases" target (§7.5) (carried from the prior run; not re-fetched) |
| B12 | *PLOS NTD* 2019, DRC North Kivu vaccination-impact projections — <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0007512> | Verified: "Based on a Sierra Leonean study from the 2013–2016 outbreak, we estimated the proportion of reported cases (out of all known cases) in DRC to range from a low of **68%** to a high of **96%**" |

The CDC *History of Ebola Outbreaks* page (the previous run's B3, source of the "Uganda 2007: 131/42" and
"DRC 2012: 62/34" rows) returned HTTP 503 on every attempt this run and its Wayback copy is not fetchable
from this environment. It has therefore been **replaced by the primary outbreak-investigation literature**
(B3a Wamala, B3b MacNeil, B3c Kratz), which is a strictly better source and changes the pooled benchmark
only marginally (§4.1).

### Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `scripts/underreporting_cfr_deconv_2026-08-11.py` | Nishiura (M1) delay-adjusted CFR + convolution LS + joint deaths/recoveries Poisson MLE with a recovery-completeness nuisance; free-delay Poisson **back-calculation**; expanding-window drift; delay/post-mortem/κ sensitivity; parse-artefact filter |
| `scripts/underreporting_mc_2026-08-11.py` | 400 000-draw Monte-Carlo synthesis (seed 20260811), anchor values read back from `data/processed/`, CSV writer |
| `scripts/underreporting_selfcheck_2026-08-11.py` | 66 automated validity/coherence checks on the output CSV, including re-derivation of both anchors from the repository |

---

## 2. Countries included / excluded

* **DRC — INCLUDED.** Active, ongoing transmission. Confirmed cases rose **3748 → 4209** between 2026-08-01
  and 2026-08-08 (**+461 in 7 days ≈ 65.9 confirmed cases/day**); deaths **1657 → 1916** (+259 ≈ 37.0/day).
  Growth continues to decelerate (88.8 cases/day over the last 21 days → 72.1 over 14 → 65.9 over 7) but
  transmission is unambiguously ongoing.
* **Uganda — INCLUDED**, with the caveat stated plainly. It is a genuine cross-border outbreak, **not** a
  medevac artefact: of 20 confirmed cases, **15 imported and 5 locally acquired**
  (`numerical_data_uganda_numerical_values.csv`), i.e. autochthonous transmission did occur. But at
  `forecast_date` transmission is almost certainly **interrupted**: last new confirmed case **2026-06-21**,
  i.e. **37 days** before the Uganda anchor and **51 days** before `forecast_date` — past the 42-day
  (two-incubation-period) mark — with `current_admissions = 0`, `active_contacts_under_follow_up = 0`, and
  821/831 contacts (98.8%) having completed 21-day follow-up. The estimate therefore applies to Uganda's
  **cumulative outbreak totals**, not to ongoing incidence. No end-of-outbreak declaration appears in the
  repository, so Uganda is retained rather than dropped.
* **Excluded:** none. The repository contains no other country's series — in particular **no
  single-imported / medevac-only case record** — so no country had to be dropped on that ground.

---

## 3. Anchor

| Country | anchor_date | Anchor values (reported, **confirmed**) |
|---|---|---|
| **DRC** | **2026-08-08** | **4209 confirmed cases, 1916 confirmed deaths** (also 828 recovered; 595 suspected cases in isolation; 14 673 suspected under investigation at the last populated date, 2026-08-05) — INSP SitRep series |
| **Uganda** | **2026-07-28** | **20 confirmed cases, 2 confirmed deaths** (also 18 recoveries; 0 admissions; 0 active contacts; 2482 persons tested; 604 alerts / 594 verified; 831 contacts listed / 821 completed; 5465 travellers screened; 15 imported / 5 local) — MoH dashboard |

Uganda's dashboard is 11 days older than the DRC SitRep and byte-identical to the 2026-07-21 snapshot; the
metadata's `"Updated 10 days ago"` implies the dashboard itself has not moved since 2026-07-28. With zero
new cases for 37 days at the anchor the staleness is immaterial to the *level*, but a frozen dashboard is
weak evidence of reduced reporting cadence and is reflected in the interval width, not the median.

Derived anchor quantities (DRC): crude CFR **1916/4209 = 0.455**; outcome-resolved share
**(1916+828)/4209 = 0.652**; naive resolved CFR **1916/2744 = 0.698**; pending investigations per confirmed
case **14 673/4032 ≈ 3.6** (using the 2026-08-05 investigation count against the interpolated case count for
the same day).

---

## 4. DRC

### 4.1 Signal D1 — delay-adjusted CFR vs the BDBV benchmark (→ **cases**)

The reported crude CFR (0.455) is biased **down** because only 65.2% of confirmed cases have a recorded
outcome; the naive resolved CFR (0.698) is biased **up** because deaths resolve faster than discharges.
I deconvolved the repository's own daily series (parse-artefact row dropped, linear interpolation across the
missing SitRep days, then monotone-enforced cumulatives) against the B1 delay pmfs discretised as gammas:

| Estimator | Adjusted CFR among **ascertained** cases |
|---|---|
| Nishiura (M1), deaths-only, B1 central delays (u_T = **0.935**) | **0.487** |
| Poisson back-calculation, delay **estimated from the data**, full series | 0.492 |
| Poisson back-calculation, mature series (from 2026-06-13) | **0.512** |
| Poisson back-calculation, last 5 weeks (from 2026-07-02) | **0.533** |
| Joint deaths+recoveries Poisson MLE at κ̂ = 0.480 | 0.487 |
| … same, with κ fixed at 0.6 / 0.8 / 1.0 | 0.524 / 0.588 / 0.650 |
| Convolution LS, deaths only | 0.573 |
| Nishiura, faster confirm→outcome (2.5/4.0 d) | 0.472 |
| Nishiura, longer onset-basis delays (7.5/6.8 d) | 0.518 |
| Nishiura, slow delays (9.0/5.0 d) | 0.532 |
| Post-mortem-confirmation mixture (φ = 0.2 / 0.35 / 0.5) | 0.480 / 0.475 / 0.470 |

Two diagnostics matter. First, the **expanding-window** cCFR rose monotonically through July and has now
firmly **plateaued**: 0.215 (06-03) → 0.299 (06-17) → 0.386 (07-08) → 0.426 (07-15) → 0.508 (07-22) →
0.489 (07-29) → 0.490 (08-05) → **0.487 (08-08)**. Four consecutive weekly readings within 0.021 of each
other is a stronger plateau than the previous run could observe, and it is what licenses treating ≈0.49–0.51
as the mature value. Second, the **free-delay back-calculation again drives the delay SD to its upper bound
(30 d)** on every window — the data want a far more dispersed case→death reporting delay than B1 supplies,
i.e. a long backfill tail rather than a clinical delay.

→ **p_obs (delay-adjusted CFR among ascertained cases) = 0.508, 90% ≈ 0.418–0.598** (logit-normal,
sd 0.222), covering the Nishiura plateau (0.487), the mature/late back-calculations (0.512/0.533), the κ
sensitivity band, the post-mortem-mixture floor (0.470) and the slow-delay ceiling (0.532).

Side finding, carried only as uncertainty: **κ̂ = 0.480** — the *recoveries* column is only ~48% complete,
which is why the κ = 1 fits run as high as 0.65. It affects CFR estimation, not the reported quantities.

**Benchmark p_bench** — the CFR that would be observed under complete ascertainment. **Applied benchmark:
pooled CFR of the two prior Bundibugyo-virus outbreaks from their primary investigations:**

> Uganda 2007 (B3a Wamala, *EID* 2010;16(7)): **39 deaths / 116 confirmed+probable = 33.6%**
> DRC 2012 Isiro (B3c Kratz, *PLOS One* 2015): **34 deaths / 62 cases (36 confirmed + 21 probable + 5 suspect) = 54.8%**
> Pooled: **(39+34)/(116+62) = 73/178 = 0.410**

Corroborated by CEPI's 30–50% range (B2) and MacNeil's 40% among acute-confirmed 2007 cases (B3b). Carried
as **Beta(mean 0.400, sd 0.065)** → 90% **0.295–0.509**, i.e. essentially the full CEPI range. The mean is
shaded slightly *below* the pooled 0.410 because those historical ledgers were themselves incomplete and
their probable class was dominated by fatal community cases (B3c: probable community CFR 93.8%), so the
pooled figure leans high as an estimate of the CFR under *complete* ascertainment. The width absorbs both
the upward pressure of a conflict-affected setting with partial ETC coverage and the downward pressure of
modern supportive care.

**Arithmetic.** With ρ the reporting rate, p_obs = (ρ_d/ρ_c)·p_true, so

> **ρ_c = ρ_d × p_bench / p_obs = ρ_d × 0.400/0.508 = 0.787 · ρ_d.**

The ~27% CFR excess over benchmark is the direct arithmetic signature of missing **milder** cases: a missed
mild case removes a survivor from the denominator only, inflating the apparent CFR.
→ **D1 ρ_c = 0.582, 50% [0.496, 0.678], 90% [0.387, 0.836].**

### 4.2 Signal D2 — community deaths, unsafe burials, confirmed-only ledger (→ **deaths**)

ρ_d is built as (confirmed ÷ known deaths) × (known ÷ true deaths):

* **confirmed/known — Beta(mean 0.870, sd 0.068).** The reported column is
  `national_cumulative_confirmed_deaths`, and by B5 the "probable" class *is* the unswabbed-death class, so
  probable deaths are excluded by construction. Three empirical anchors bracket the fraction:
  a modern, mature DRC response captured **93.1%** of known deaths as confirmed (B4: 158 probable of 2299),
  whereas the only two prior **BDBV** outbreaks captured far less — **17/39 = 43.6%** in Uganda 2007
  (B3b's 17 deaths among the 43 acute-confirmed, over B3a's 39 confirmed+probable deaths; the 26
  convalescent-IgG confirmations are survivors by construction) and **13/34 = 38.2%** in Isiro 2012
  (B3c: ETC-confirmed 9 of 18 died + community-confirmed 4 of 18 died, against 34 total fatalities).
  DRC 2026 is placed nearer the modern anchor — standing INRB/INSP laboratory network, daily national
  SitReps, routine post-mortem swabbing, and a visibly active pipeline (14 673 investigations) that keeps
  finding death-heavy tranches — but pulled down and widened relative to B4 because the daily case load is
  roughly **13× that of 2018-20** (4209 confirmed in 86 days ≈ 49/day, 65.9/day currently, versus 3481 cases
  over ~23 months ≈ 5/day) and the affected area includes insecure/M23-affected zones.
  **Nudged up from 0.860 last run** because incidence is decelerating (65.9/day over 7 d vs 88.8/day over
  21 d) and the isolation pipeline is decompressing (suspected cases in isolation 773 on 07-25 → 674 on
  08-04 → **595 on 08-08**), both of which relieve the capacity constraint on post-mortem swabbing.
* **known/true — Beta(mean 0.855, sd 0.073).** Deaths that never generate any alert at all: concealed or
  unsafe burials, distrust-driven avoidance, and deaths in insecure zones. B10 shows **68%** of DRC EVD
  deaths occur outside ETCs, i.e. in exactly the setting where an alert is optional; B3c shows that community
  BDBV deaths escaping testing carry a **93.8%** CFR, so they are real deaths rather than misclassification.
  There is **no in-repo measurement** of this quantity, so the prior stays deliberately wide.
* Product (mean ≈ 0.744) plus a logit-scale structural shock (sd 0.10) for model error →
  **ρ_d = 0.751, 50% [0.687, 0.808], 90% [0.587, 0.875].**

### 4.3 Signal D3 — testing/investigation backlog, harmonisation batches, contact-tracing gaps (widens both)

* `national_suspected_cases_under_investigation` grew **8382 (07-13) → 12 010 (07-25) → 14 673 (08-05)**,
  i.e. **≈3.6 pending investigations per confirmed case**, alongside 595 suspected cases in isolation at the
  anchor. Most alerts are non-EVD, but a nonzero fraction of this pool is lost **permanently**
  (abscondment, death and burial before sampling, loss to follow-up) rather than merely resolved late.
  The *fall* in suspects held in isolation (773 → 595 over two weeks) while incidence decelerates is the
  first clear sign of the pipeline decompressing, which is why D3's net contribution this run is slightly
  less pessimistic than last run.
* **Contact-follow-up gap (new, B8b).** The best DRC-specific measurement of this mechanism is a unilist
  capture–recapture on the 2018–2020 outbreak: contact tracing detected **99%** of case-patients with any
  contacts but only **48%** (207 of an estimated 434) of case-patients whose contacts became infected. Even
  in an outbreak whose *overall* ascertainment was good, the contact-tracing arm alone missed roughly half
  of the transmission-relevant cases; those had to be recovered by alerts, ETC presentation or death
  investigation. In DRC 2026 the case load per tracer is far higher, so this bounds how much credit the
  contact-tracing arm can be given and is a key reason ρ_c's 90% interval extends down to 0.42.
* The **2026-07-21 → 07-22 step** — cases 2536 → 2905 (+369, +14.5%) with deaths 1033 → 1269 (+236, +22.8%),
  an implied **batch CFR of 64%** — was a retrospective harmonisation of a death-heavy tranche. Most of that
  is *backfill* (out of scope here), but a batch that death-heavy is direct evidence that community deaths
  enter the ledger late, and that some never enter at all.
* Recent incremental CFR from the raw ledger runs **0.562 (7 d) / 0.506 (14 d) / 0.529 (21 d) / 0.532
  (28 d)**, all well above the cumulative crude 0.455 — the same signal, still active at the anchor. The
  7-day figure being the highest of the four is genuinely ambiguous: it is consistent both with the ledger
  catching up on community deaths (good for ρ_d) and with mild cases being missed at an increasing rate
  (bad for ρ_c). Because it points both ways it was used to **widen**, not to shift.
* D3/B8b are used **only to widen** intervals (the logit shocks in §4.5), never to move medians.

### 4.4 Signal D4 — analogue prior on EVD case reporting rate (→ **cases**)

Independent of the CFR route. Anchors: B8 capture–recapture 0.26 (227/876; cited as 0.33 by B6, early-epidemic
worst case); B7 CDC 0.40; B6 districts 0.27–0.68 in Oct-2014 rising to **≥0.83 in all districts by
March 2015**; Scarpino 0.83; B9's ≈0.83 ceiling even inside a followed contact cohort; and B12's
DRC-specific **0.68–0.96** for North Kivu 2018-19.

DRC 2026 is adjusted **upward** from the West-Africa early-epidemic mass (standing EVD surveillance and
laboratory architecture, daily national SitReps, a large visible alert pipeline) but **downward** from B12's
DRC-2018-19 range, because the 2026 case load is ~13× the 2018-20 daily average and the zone is insecure.
**Nudged up from 0.585 to 0.600 this run** on B6's explicit maturation finding — reporting rates rose in
*every* district as the response matured — now that this response is ~12 weeks old, incidence is falling and
the isolation backlog is shrinking. → **ρ_c^D4 ~ Beta(mean 0.600, sd 0.132)** →
**0.605, 50% [0.510, 0.696], 90% [0.374, 0.808]**.

### 4.5 Combination (DRC)

400 000 Monte-Carlo draws, seed 20260811. ρ_d as in §4.2. For cases, D1 and D4 were averaged on the logit
scale with weights **0.60 (D1, the outbreak-specific signal) / 0.40 (D4, the analogue prior)**, plus a
logit-normal structural shock (sd 0.18) for benchmark/delay-pmf/model choice and the D3+B8b widening;
clipped at ≤0.97.

| Signal | median | 50% | 90% |
|---|---|---|---|
| D1 CFR-ratio ρ_c | 0.582 | 0.496 – 0.678 | 0.387 – 0.836 |
| D4 analogue ρ_c | 0.605 | 0.510 – 0.696 | 0.374 – 0.808 |
| **Combined ρ_c** | **0.597** | **0.524 – 0.672** | **0.423 – 0.787** |
| **ρ_d** | **0.751** | **0.687 – 0.808** | **0.587 – 0.875** |

**Non-circular cross-check.** Inverting the CFR identity through the *analogue* prior gives an independent
read on deaths: ρ_d = ρ_c^D4 × p_obs/p_bench → median **0.760**, against the D2 mechanistic build of
**0.751**. Two routes built from disjoint evidence (D2 from probable-death shares and community-death
benchmarks; D4 from external reporting-rate studies, propagated through this outbreak's own CFR) agree to
within 0.009. ρ_d in the CSV comes from D2 alone, so the primary path is not circular.

**Implied corrected totals (context only, not an output):** true cases ≈ **7050**
(90% 5350–9940) vs 4209 reported; true deaths ≈ **2550** (90% 2190–3260) vs 1916 reported. Implied *true*
crude CFR ≈ **0.367** against a reported crude 0.455 — and 0.367 × (0.508/0.455) = 0.410 ≈ p_bench,
confirming internal coherence.

---

## 5. Uganda

### 5.1 Cases

* **The CFR route points the opposite way and is therefore not used as a multiplier.** All 20 confirmed
  cases have resolved outcomes (18 recoveries + 2 deaths), so no delay adjustment is needed:
  **p_obs = 2/20 = 0.100** (Clopper–Pearson 95% CI 0.012–0.317). Against p_bench = 0.400 the ratio
  p_bench/p_obs = 4.0, above 1 even at the upper CI bound (0.400/0.317 = 1.26). Uganda's CFR is also far
  below the 40% seen among acute-confirmed BDBV cases in Uganda 2007 (B3b) and the 33.6% for the whole
  2007 outbreak (B3a). The CFR therefore provides **no evidence of case under-ascertainment**; it indicates
  Uganda captured mild cases and/or treated early.
* **Surveillance-performance signals (all in-repo, all strong):** 594/604 alerts verified (**98.3%**);
  821/831 contacts completed 21-day follow-up (**98.8%**); 0 active contacts; 0 current admissions;
  2482 persons tested = **124 tests per confirmed case**; 5465 travellers screened at the border.
* **New evidence this run: the 42-day mark has passed with no resurgence.** The last confirmed case was
  2026-06-21, now **51 days** before `forecast_date` — roughly three serial intervals. A substantial
  undetected chain running alongside the detected one would, with high probability, have produced a detected
  case by now. This does not retroactively find the mild cases that were missed, but it materially reduces
  the probability of the one mechanism that could have produced a *large* undercount, so ρ_c is nudged up.
* **Residual risk:** mild/self-resolving cases that never presented would not show up in any of these
  metrics; B9's ~17% of symptomatic contacts with unrecognised EVD applies even to well-followed cohorts,
  implying an ≈0.83 ceiling; and cross-border movement (2105 inbound / 1714 outbound travellers) leaves room
  for unascertained importations that self-resolved — 15 of the 20 cases were imported from a setting whose
  own case ascertainment is only ~0.60.
* → **ρ_c ~ Beta(mean 0.875, sd 0.085)** → **median 0.893, 50% [0.829, 0.940], 90% [0.710, 0.979]**.
  Deliberately **not** 1.0: near-perfect metrics constrain but do not prove complete ascertainment, and a
  dashboard frozen since 2026-07-21 is not the same as an actively confirmed zero.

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

→ **ρ_d median 0.916, 50% [0.848, 0.958], 90% [0.701, 0.988]**. The median sits **above** the case rate but
with a **fatter left tail**: with only 2 reported deaths, a single missed death drops ρ_d to 0.67, which is
what the 90% lower bound encodes.

**Implied corrected totals (context only):** true cases ≈ **22.4** (90% 20.4–28.2) vs 20 reported;
true deaths ≈ **2.2** (90% 2.0–2.9) vs 2 reported.

---

## 6. Why cases and deaths differ, and why the countries differ

* **Deaths are better ascertained than cases in both countries** (DRC 0.751 vs 0.597; Uganda 0.916 vs 0.893).
  A death is a salient, alert-generating, burial-team-visible event actively sought by post-mortem swabbing;
  a mild or atypical case that recovers at home never enters the system (B9). The elevated delay-adjusted
  CFR in DRC (0.508 against a 0.400 benchmark) **is** the arithmetic footprint of that asymmetry: the ratio
  ρ_d/ρ_c = 0.508/0.400 = 1.27 is not an assumption but a measurement from this outbreak's own ledger.
  The two mechanisms are genuinely different: cases are lost mainly to **non-presentation** (mild illness,
  distrust, access), deaths mainly to **non-swabbing** (community death, burial before sampling, the
  confirmed-only ledger definition).
* **DRC is far worse ascertained than Uganda** on both metrics: ~66 confirmed cases/day into a system with
  ~3.6 pending investigations per confirmed case, ~68% of EVD deaths occurring outside ETCs, unsafe burials,
  insecure/M23-affected zones, a confirmed-only death ledger that structurally omits probable deaths (B5),
  a contact-tracing arm that even in a better-resourced DRC outbreak found only ~48% of transmission-relevant
  cases (B8b), and visible harmonisation batches. Uganda has 20 cumulative cases, 124 tests per case, 98%+
  alert verification and contact follow-up, and no case for 51 days.
* **Uganda's death gap is narrower than its case gap at the median but wider in the tail**, driven purely by
  small-number granularity (2 deaths).

---

## 7. Main uncertainties

1. **p_bench (BDBV expected CFR) remains the single most influential assumption** for DRC cases. Applied
   benchmark: **pooled primary-literature BDBV CFR 73/178 = 41.0%** (B3a Uganda 2007 39/116 = 33.6%;
   B3c Isiro 2012 34/62 = 54.8%), carried as Beta(0.400, sd 0.065) spanning CEPI's 0.30–0.50 (B2). Fixing
   p_bench and re-running the synthesis: p_bench = 0.30 → combined DRC ρ_c **0.509** (D1 route alone 0.442);
   0.35 → **0.554**; 0.45 → **0.645**; 0.50 → **0.693** (D1 alone 0.735). The whole CEPI range therefore
   moves the case reporting rate by roughly ±0.09 around the central 0.597, the D4 analogue prior damping the
   swing. Note the historical benchmark is itself a CFR among *ascertained* cases in earlier outbreaks, and
   B3a now shows those ledgers were heavily incomplete (only 42 of 192 suspected cases were lab-positive in
   Uganda 2007); if their probable cases were skewed towards fatal community cases — B3c says exactly that,
   probable community CFR 93.8% — the benchmark is **inflated** and the true DRC ρ_c is **lower** than
   estimated here.
2. **Delay pmfs are Zaire-ebolavirus, West-Africa 2014 parameters (B1)** applied to a report-date (not
   onset-date) series for a different species in a different health system. The free-delay back-calculation
   again pushed the delay SD to its bound (30 d), i.e. the assumed pmf is genuinely misspecified; the mixture
   and sensitivity runs bound p_obs at 0.47–0.65 and that spread is propagated. Sensitivity: p_obs = 0.47 →
   ρ_c **0.626**; p_obs = 0.55 → **0.569**; p_obs = 0.60 → **0.541**.
3. **The known/true death fraction for DRC has no in-repo measurement.** It rests on the qualitative
   two-thirds-community-deaths benchmark (B10) plus the probable-death shares from B4/B3a+b/B3c, with a
   deliberately wide Beta(0.855, 0.073).
4. **Backfill vs permanent undercount are entangled in this ledger.** The 07-22 step (+369 cases/+236 deaths),
   the monotone rise then plateau of the expanding-window cCFR, and the recent incremental CFR of 0.51–0.56
   all show the system is still integrating death-heavy tranches. D3 was used only to widen intervals, so the
   medians may be conservative if a similar unintegrated pool exists at the anchor and part of it is never
   recovered.
5. **Definition of "true cases".** The target is *symptomatic* BDBV disease meeting the case definition.
   Asymptomatic/paucisymptomatic infection (B11: 3.3% seroprevalence in symptom-free contacts; 6% of contacts
   in B9) is deliberately excluded; including it would push both countries' case reporting rates lower.
6. **The D4 analogue prior mean (0.600) is a judgement call** anchored on studies from other outbreaks and
   other species. Sensitivity: D4 mean 0.50 → combined ρ_c **0.553**; D4 mean 0.70 → **0.643**.
7. **Uganda's 2-death denominator** makes ρ_d fundamentally discrete; the continuous distribution used here
   smooths it. Uganda's `cfr_missed` (0.20) and `p_found` (0.55) priors are assumptions with no in-repo
   evidence.
8. **Uganda's snapshot has not moved since 2026-07-21** and its metadata says the dashboard itself was last
   updated 10 days before the scrape. Interpreted as a genuine plateau (consistent with 0 active contacts and
   0 admissions), but a stalled dashboard would look the same; reflected in interval width, not the median.
9. **The DRC recovery column is only ~48% complete (κ̂ = 0.480)**, which affects CFR estimation (and hence
   D1) but not the reported quantities directly.
10. **The 2026-08-06 row is a parse artefact** that had to be excluded by judgement (§1). If it were instead a
    genuine restatement, the entire DRC series would need re-basing — but the metadata's own fallback record
    and the 2026-08-08 SitRep both contradict that reading.

---

## 8. Material revisions vs the 2026-08-04 run

| Quantity | 2026-08-04 | 2026-08-11 | Why |
|---|---|---|---|
| DRC anchor | 2026-08-02 (3802 / 1707) | **2026-08-08 (4209 / 1916)** | Newer INSP SitRep rows; 2026-08-06 parse artefact excluded |
| Uganda anchor | 2026-07-28 (20 / 2) | **2026-07-28 (20 / 2)** | Dashboard unchanged; no newer snapshot exists in the repository |
| BDBV benchmark source | CDC *History of Ebola Outbreaks* table (Uganda 2007 131/42; DRC 2012 62/34; pooled 39.4%) | **Primary literature: B3a Wamala 39/116 + B3c Kratz 34/62; pooled 41.0%** | CDC page returned 503 all run; primary outbreak investigations are a better source and shift the pooled value by only +1.6 pp. Applied p_bench unchanged at Beta(0.400, 0.065) |
| DRC p_obs | 0.510 | **0.508** | Nishiura u_T rose 0.920 → **0.935** as growth decelerated while crude CFR rose only 0.449 → 0.455; expanding-window cCFR now has four consecutive readings in 0.487–0.508, a firmer plateau |
| DRC ρ_d | 0.738 | **0.751** (+0.013) | confirmed/known raised 0.860 → **0.870**: incidence decelerating (65.9/day vs 88.8/day three weeks ago) and the isolation pipeline decompressing (773 → 674 → **595** suspects in isolation), both relieving the capacity constraint on post-mortem swabbing. Uganda-2007 confirmed-death capture also revised slightly upward (40.5% → **43.6%**) on the better B3a denominator |
| DRC ρ_c | 0.583 | **0.597** (+0.014) | Follows from a higher ρ_d (D1 route) plus D4 raised 0.585 → **0.600** on B6's explicit finding that reporting rates rose in every district as the response matured — this response is now ~12 weeks old with falling incidence |
| Uganda ρ_c | 0.882 | **0.893** (+0.011) | The 42-day (two-incubation-period) mark has now passed since the last case with no resurgence — positive evidence against a smouldering undetected chain |
| Uganda ρ_d | 0.907 | **0.916** (+0.009) | Follows mechanically from ρ_c through the missed-death model |
| Method | Nishiura + back-calculation + κ sensitivity | **+ explicit parse-artefact filter; + B8b unilist capture–recapture as the contact-follow-up-gap signal; + p_bench/p_obs/D4 sensitivity grid** | The 2026-08-06 row would otherwise have corrupted the incidence series; B8b supplies the first DRC-specific quantification of the contact-tracing gap |

Direction of travel: **all four estimates improved modestly this week**, and none by more than 0.014 in
reporting-rate units. The improvements are driven by real signals of a decompressing response (falling
incidence, shrinking isolation backlog, a plateaued delay-adjusted CFR, and for Uganda the passing of the
42-day mark) rather than by any change of method. DRC's case undercount factor is essentially unchanged
(1.72 → 1.68) and its death undercount factor improved from 1.36 → 1.33.

---

## 9. Self-check

`scripts/underreporting_selfcheck_2026-08-11.py` — **66/66 checks pass**:
header matches the schema exactly and contains no `horizon`/`days_from_anchor` column; 12 rows, 6 per
country, 4 per quantity; `forecast_date = 2026-08-11` and the per-country anchors on every row;
`reporting_rate ∈ (0,1]` with no median at 1.0; `underreporting_rate ∈ [0,1)`; `underreporting_factor ≥ 1`;
`lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 12 rows; cross-quantity coherence
(`underreporting_rate = 1 − reporting_rate` to ≤5e-4 and `underreporting_factor = 1/reporting_rate` to
≤5e-3, with tails flipped) for all four country × metric pairs; rates to 3 dp and factors to 2 dp; the
substantive orderings (deaths better ascertained than cases within each country; DRC worse than Uganda on
both metrics; DRC's case interval genuinely wide); and a re-derivation of **both anchor rows straight from
`data/processed/`** (DRC 2026-08-08 = 4209/1916 after the artefact filter; Uganda 2026-07-28 = 20/2).

`underreporting_rate` and `underreporting_factor` are computed from the **rounded** `reporting_rate`
quantiles with the tails flipped (lo50 ↔ hi50, lo90 ↔ hi90), so the three rows agree exactly at the printed
precision.
